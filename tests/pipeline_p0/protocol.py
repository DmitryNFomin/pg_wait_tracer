"""Byte-only JSONL candidate boundary and exact, typed object comparisons."""

import json
import os
from pathlib import Path
import subprocess
import threading
import queue
from collections.abc import Iterable


class InfrastructureError(Exception):
    """Exit 2: this cannot establish a semantic difference or a mutant kill."""


class Difference(AssertionError):
    """Exit 1: a reached, named assertion differs."""


REQUEST_FIELDS = set('id stage op source_id input_hex writer selector windows '
                     'disposition allowance chunk_sizes'.split())
RESPONSE_FIELDS = {'id', 'exec', 'result', 'checks'}
CHECKS = {'input_unchanged', 'source_identity_preserved', 'refusal_has_no_payload'}
EXPECTED_ROOT = None
EXECUTIONS = {'OK', 'LIMIT', 'OOM', 'IO', 'ARGUMENT', 'CANCELLED'}


def dumps(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def loads(value):
    def unique(pairs):
        obj = {}
        for key, item in pairs:
            if key in obj:
                raise ValueError('duplicate JSON key: ' + key)
            obj[key] = item
        return obj
    return json.loads(value, object_pairs_hook=unique,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def first_difference(expected, actual, path='$'):
    """Python == alone conflates bool/int; tuples never cross the JSON boundary."""
    if type(expected) is not type(actual):
        return path + ': type ' + type(expected).__name__ + ' != ' + type(actual).__name__
    if type(expected) is dict:
        if expected.keys() != actual.keys():
            return path + ': keys ' + repr(sorted(expected.keys() ^ actual.keys()))
        for key in sorted(expected):
            found = first_difference(expected[key], actual[key], path + '.' + str(key))
            if found:
                return found
    elif type(expected) is list:
        if len(expected) != len(actual):
            return path + f': length {len(expected)} != {len(actual)}'
        for index, (left, right) in enumerate(zip(expected, actual)):
            found = first_difference(left, right, path + f'[{index}]')
            if found:
                return found
    elif expected != actual:
        return path + ': ' + repr(expected)[:160] + ' != ' + repr(actual)[:160]
    return None


def equal(expected, actual, assertion):
    detail = first_difference(expected, actual)
    if detail:
        raise Difference(assertion + ' ' + detail)


def _is_wire_value(value):
    pending = [value]
    scalars = {str, int, float, bool, type(None)}
    while pending:
        item = pending.pop()
        kind = type(item)
        if kind in scalars:
            continue
        if kind is dict:
            if any(type(key) is not str for key in item):
                return False
            pending.extend(item.values())
        elif kind is list:
            pending.extend(item)
        else:
            return False
    return True


def equal_wire(expected, actual, assertion, actual_wire=None):
    """Exact typed comparison with reuse of a canonical JSONL response.

    actual still passes the strict decoder and closed response validation.
    Equal canonical bytes are an additional fast path, never a relaxation of
    builtin expected types. Noncanonical writers use the same normalized JSON
    comparison; every mismatch retains the precise typed diagnostic fallback.
    Return each side's canonical bytes for transcript auditing without encoding
    these large objects again after comparison.
    """
    if _is_wire_value(expected) and expected == actual:
        try:
            expected_wire = dumps(expected)
            if expected_wire == actual_wire:
                return expected_wire, actual_wire
            normalized = dumps(actual)
            if expected_wire == normalized:
                return expected_wire, normalized
        except (TypeError, ValueError):
            pass
    equal(expected, actual, assertion)
    return dumps(expected), dumps(actual)


def request(identifier, stage, data=b'', *, op='evaluate', source_id=None,
            writer=None, selector=None, windows=None, disposition=None,
            allowance=None, chunk_sizes=None):
    value = dict(id=identifier, stage=stage, op=op,
                 source_id=source_id or identifier, input_hex=data.hex(),
                 writer=writer, selector=selector, windows=windows,
                 disposition=disposition, allowance=allowance, chunk_sizes=chunk_sizes)
    validate_request(value)
    return value


def validate_request(value):
    if type(value) is not dict or set(value) != REQUEST_FIELDS:
        raise InfrastructureError('malformed request fields')
    if (type(value['id']) is not str or not value['id']
            or type(value['source_id']) is not str or not value['source_id']
            or value['stage'] not in {'S', 'W', 'A', 'K', 'F'}
            or value['op'] not in {'evaluate', 'reset', 'append', 'project', 'close'}):
        raise InfrastructureError('malformed request identity/stage/operation')
    raw = value['input_hex']
    if type(raw) is not str or len(raw) % 2 or any(c not in '0123456789abcdef' for c in raw):
        raise InfrastructureError('malformed input_hex')
    stage = value['stage']
    irrelevant = ({'selector', 'disposition'} if stage == 'A' else
                  {'writer', 'windows', 'selector', 'disposition'} if stage == 'K' else
                  {'writer'} if stage == 'F' else {'selector', 'windows', 'disposition'})
    if any(value[key] is not None for key in irrelevant):
        raise InfrastructureError('irrelevant request field must be null')
    if stage in {'S', 'W', 'A'} and (type(value['writer']) is not dict
            or set(value['writer']) != {'writer_close_status', 'writer_write_errors'}):
        raise InfrastructureError('missing writer evidence')
    if stage in {'A', 'F'} and (type(value['windows']) is not list or not value['windows']):
        raise InfrastructureError('windows must be a nonempty array')
    if stage == 'F':
        def valid_selector(selector):
            return (selector is None or type(selector) is int and selector > 0
                    or type(selector) is str and selector in ('current', 'finished'))
        selector = value['selector']
        valid = (bool(selector) and all(valid_selector(s) for s in selector)
                 if type(selector) is list else valid_selector(selector))
        if not valid or value['disposition'] not in ('live', 'closed', 'unknown'):
            raise InfrastructureError('invalid selector/disposition')
    if value['allowance'] is not None and (type(value['allowance']) is not int or value['allowance'] <= 0):
        raise InfrastructureError('invalid allowance')
    sizes = value['chunk_sizes']
    if sizes is not None and (type(sizes) is not list
            or any(type(n) is not int or n <= 0 for n in sizes)
            or sum(sizes) != len(raw) // 2):
        raise InfrastructureError('chunk_sizes do not describe the supplied bytes')


def validate_response(value, identifier):
    if type(value) is not dict or set(value) != RESPONSE_FIELDS:
        raise InfrastructureError('malformed response fields')
    if value['id'] != identifier or value['exec'] not in EXECUTIONS:
        raise InfrastructureError('response identity/execution mismatch')
    checks = value['checks']
    if type(checks) is not dict or set(checks) != CHECKS or any(type(v) is not bool for v in checks.values()):
        raise InfrastructureError('malformed mandatory checks')
    for key in sorted(CHECKS):
        if not checks[key]:
            raise Difference(identifier + ': ' + key)
    if value['exec'] != 'OK' and value['result'] is not None:
        raise Difference(identifier + ': refusal_has_no_payload')
    if value['exec'] == 'OK' and type(value['result']) not in (dict, list):
        raise InfrastructureError('OK response lacks contract object')


def run_candidate(command: list[str], requests: Iterable[dict], wire_observer=None) -> Iterable[dict]:
    """Yield one response per request, with bounded time to the next response.

    A writer thread avoids pipe deadlock for large JSON lines. No candidate
    stdout is accepted as diagnostics. Every unexpected exit, extra/missing
    response, invalid JSON, crash or timeout is infrastructure failure.
    """
    environment = {k: v for k, v in os.environ.items()
                   if k in ('LANG', 'LC_ALL', 'SYSTEMROOT')}
    environment['PATH'] = os.defpath
    if EXPECTED_ROOT is not None:
        root = Path(EXPECTED_ROOT).resolve()
        for value in [*command, *environment.values(), os.getcwd()]:
            if str(root) in value:
                raise InfrastructureError('candidate arguments/environment name expected root')
        path_values = [*command, os.getcwd(), *environment['PATH'].split(os.pathsep)]
        path_values += [v for k, v in environment.items() if k != 'PATH']
        for value in path_values:
            if value.startswith('/'):
                path = Path(value).resolve()
                if path == root or path in root.parents or root in path.parents or path.parent == root.parent:
                    raise InfrastructureError('expected root is related to candidate path')
    try:
        proc = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True, bufsize=1, env=environment)
    except OSError as error:
        raise InfrastructureError('candidate launch: ' + str(error)) from error
    pending = queue.Queue(maxsize=64)
    output = queue.Queue(maxsize=64)
    errors = []
    stderr = []

    def write():
        try:
            seen = set()
            for item in requests:
                validate_request(item)
                if item['id'] in seen:
                    raise InfrastructureError('duplicate request id: ' + item['id'])
                seen.add(item['id'])
                pending.put(item['id'])
                proc.stdin.write(dumps(item) + '\n')
                proc.stdin.flush()
        except Exception as error:
            errors.append(error)
        finally:
            try:
                proc.stdin.close()
            except OSError:
                pass
            pending.put(None)

    def read():
        try:
            for line in proc.stdout:
                output.put(line)
        finally:
            output.put(None)

    def diagnostics():
        for line in proc.stderr:
            # Drain all stderr but bound retained diagnostic memory.
            if sum(map(len, stderr)) < 8192:
                stderr.append(line)

    threads = [threading.Thread(target=f, daemon=True) for f in (write, read, diagnostics)]
    for thread in threads:
        thread.start()
    try:
        while True:
            try:
                identifier = pending.get(timeout=1800)
            except queue.Empty as error:
                raise InfrastructureError('oracle/request production timeout') from error
            try:
                line = output.get(timeout=1800)
            except queue.Empty as error:
                raise InfrastructureError('candidate response timeout: ' + str(identifier)) from error
            if identifier is None:
                if line is not None:
                    raise InfrastructureError('extra candidate response')
                break
            if line is None:
                try:
                    code = proc.wait(timeout=1800)
                except subprocess.TimeoutExpired as error:
                    raise InfrastructureError('candidate closed stdout without exiting') from error
                threads[2].join(timeout=1)
                raise InfrastructureError('missing candidate response: ' + identifier
                    + f'; exit={code}; ' + ''.join(stderr)[-2048:])
            try:
                value = loads(line)
            except (ValueError, TypeError) as error:
                raise InfrastructureError('malformed candidate JSON: ' + str(error)) from error
            validate_response(value, identifier)
            if wire_observer is not None:
                wire_observer(line.rstrip('\r\n'))
            yield value
        try:
            code = proc.wait(timeout=1800)
        except subprocess.TimeoutExpired as error:
            raise InfrastructureError('candidate failed to exit') from error
        if errors:
            if isinstance(errors[0], (Difference, InfrastructureError)):
                raise errors[0]
            raise InfrastructureError('candidate request transport: ' + type(errors[0]).__name__ + ': ' + str(errors[0]))
        if code:
            raise InfrastructureError(f'candidate exit {code}: ' + ''.join(stderr)[-2048:])
    finally:
        if proc.poll() is None:
            proc.kill()
        proc.wait()
        proc.stdout.close()
        proc.stderr.close()
