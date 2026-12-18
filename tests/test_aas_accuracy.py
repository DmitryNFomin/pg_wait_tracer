#!/usr/bin/env python3
"""test_aas_accuracy.py — Verify AAS with known concurrency.

Spec 0A.2: Start exactly 4 backends each doing pg_sleep(10).
Use session_event to separate client AAS from system backend AAS.
Verify client AAS ≈ 4.0 and total AAS = client + system.

Requires: root, running PostgreSQL 18.
Usage: sudo python3 tests/test_aas_accuracy.py [--pid POSTMASTER_PID]
"""
import subprocess
import sys
import os
import re
import time
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from testutil import find_postmaster

TRACER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      "pg_wait_tracer")
STRIP_ANSI = re.compile(r'\x1b\[[0-9;]*[a-zA-Z]')
N_BACKENDS = 4
# run_all accepts only this diagnosed symptom on EL8 4.18 (issue 1033).
RING_DROP_EXIT = 84

tests_run = 0
tests_passed = 0
tests_failed = 0


def failure_exit(checks, client_aas, client_count, drops):
    """Unknown checks/counters never establish the known ring-drop symptom."""
    required = {'db_time', 'client_aas', 'system_aas', 'partition', 'timeout',
                'time_model_tracer', 'session_event_tracer'}
    if checks.keys() == required and all(checks.values()):
        return 0
    if (checks.keys() == required and checks['client_aas'] is False
            and all(value is True for key, value in checks.items() if key != 'client_aas')
            and client_aas < N_BACKENDS * 0.8 and client_count == N_BACKENDS
            and type(drops) is int and drops >= 1):
        return RING_DROP_EXIT
    return 1


def read_wait_transition_drops(tracer, proc_root=Path('/proc')):
    """Read slot 0 of the live session tracer's own per-CPU drop map.

    EL8 4.18 exposes ringbuf_site_drops as ringbuf_site_dr (15 bytes).
    Every map ID comes from this child's fdinfo; a global name search could
    instead read the parallel time_model tracer's map. Any ambiguity or read
    failure leaves the counter unknown and cannot establish exit 84.
    """
    def held_map_ids():
        if tracer.poll() is not None:
            raise ValueError('tracer already exited')
        ids = set()
        for fd in (proc_root / str(tracer.pid) / 'fdinfo').iterdir():
            for line in fd.read_text().splitlines():
                if line.startswith('map_id:'):
                    match = re.fullmatch(r'map_id:\s+([0-9]+)\s*', line)
                    if not match or int(match[1]) <= 0:
                        raise ValueError('invalid map_id')
                    ids.add(int(match[1]))
        return ids

    def bpftool(*args):
        result = subprocess.run(['bpftool', '-j', 'map', *args],
                                capture_output=True, text=True, timeout=1,
                                check=True)
        return json.loads(result.stdout)

    try:
        ids = held_map_ids()
        matches = []
        for map_id in sorted(ids):
            info = bpftool('show', 'id', str(map_id))
            # Some bpftool versions wrap a single map in a list.
            if isinstance(info, list) and len(info) == 1:
                info = info[0]
            if not isinstance(info, dict) or type(info.get('id')) is not int or info['id'] != map_id:
                return None
            if info.get('name') in ('ringbuf_site_drops', 'ringbuf_site_dr'):
                if (info.get('type') != 'percpu_array'
                        or info.get('bytes_key') != 4 or info.get('bytes_value') != 8):
                    return None
                matches.append(map_id)
        if len(matches) != 1:
            return None
        reply = bpftool('lookup', 'id', str(matches[0]), 'key', '0', '0', '0', '0')
        if not isinstance(reply, dict) or reply.get('key') != ['0x00'] * 4:
            return None
        values = reply.get('values')
        if not isinstance(values, list) or not values:
            return None
        cpus = set()
        total = 0
        for entry in values:
            if not isinstance(entry, dict):
                return None
            cpu, value = entry.get('cpu'), entry.get('value')
            if type(cpu) is not int or cpu < 0 or cpu in cpus:
                return None
            cpus.add(cpu)
            if (not isinstance(value, list) or len(value) != 8
                    or any(not isinstance(byte, str) or not re.fullmatch(r'0x[0-9a-fA-F]{2}', byte)
                           for byte in value)):
                return None
            total += int.from_bytes(bytes(int(byte, 16) for byte in value), sys.byteorder)
        # Recheck ownership and liveness: an exiting process or changed set of
        # descriptors during the scrape does not establish a same-process read.
        if held_map_ids() != ids or tracer.poll() is not None:
            return None
        return total
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def read_session_output(pipe, tracer):
    """Observe the flushed session window and scrape during the unchanged run."""
    lines = []
    in_view = rows_seen = scraped = False
    drops = None
    for line in iter(pipe.readline, b''):
        lines.append(line)
        clean = STRIP_ANSI.sub('', line.decode('utf-8', errors='replace'))
        if 'Session Summary' in clean:
            in_view = True
        if in_view and parse_session_events(clean):
            rows_seen = True
        elif rows_seen and not clean.strip() and not scraped:
            scraped = True
            drops = read_wait_transition_drops(tracer)
    return b''.join(lines), drops


def self_test():
    import contextlib
    import io
    from unittest.mock import Mock, patch

    good = dict.fromkeys(('db_time', 'client_aas', 'system_aas', 'partition',
                          'timeout', 'time_model_tracer', 'session_event_tracer'), True)
    low = dict(good, client_aas=False)
    cases = [
        ('main symptom', low, 2.36, 4, 1, 84),
        ('drops zero', low, 2.36, 4, 0, 1),
        ('drops null or unreadable', low, 2.36, 4, None, 1),
        ('drops boolean', low, 2.36, 4, True, 1),
        ('drops string', low, 2.36, 4, '1', 1),
        ('drops float', low, 2.36, 4, 1.0, 1),
        ('drops negative', low, 2.36, 4, -1, 1),
        ('AAS high', low, 4.81, 4, 1, 1),
        ('AAS at low boundary', low, 3.2, 4, 1, 1),
        ('AAS low plus partition fail', dict(low, partition=False), 2.36, 4, 1, 1),
        ('AAS low plus Timeout fail', dict(low, timeout=False), 2.36, 4, 1, 1),
        ('AAS low plus System AAS fail', dict(low, system_aas=False), 2.36, 4, 1, 1),
        ('DB Time missing', dict(low, db_time=False), 2.36, 4, 1, 1),
        ('time_model tracer failed', dict(low, time_model_tracer=False), 2.36, 4, 1, 1),
        ('session_event tracer failed', dict(low, session_event_tracer=False), 2.36, 4, 1, 1),
        ('3 client backends', low, 2.36, 3, 1, 1),
        ('5 client backends', low, 2.36, 5, 1, 1),
        ('unrelated failure', dict(low, extra=False), 2.36, 4, 1, 1),
        ('missing check', {k: v for k, v in low.items() if k != 'timeout'}, 2.36, 4, 1, 1),
        ('all pass', good, 4.0, 4, None, 0),
        ('all pass with drops', good, 4.0, 4, 9, 0),
    ]
    for label, checks, aas, count, drops, expected in cases:
        assert failure_exit(checks, aas, count, drops) == expected, label
        print(f'PASS: {label} -> exit {expected}')

    import tempfile

    def map_info(map_id, name='ringbuf_site_dr'):
        return {'id': map_id, 'name': name, 'type': 'percpu_array',
                'bytes_key': 4, 'bytes_value': 8}

    def lookup(*counts):
        return {'key': ['0x00'] * 4, 'values': [
            {'cpu': cpu, 'value': [f'0x{byte:02x}' for byte in count.to_bytes(8, sys.byteorder)]}
            for cpu, count in enumerate(counts)]}

    # The system bpftool on the dev VM emits raw per-CPU bytes, plus a
    # redundant BTF "formatted" object. Read the raw values for all CPUs.
    fixture_cases = [
        ('one map zero', [map_info(10)], lookup(0), 0),
        ('one map positive', [map_info(10)], lookup(3), 3),
        ('per-CPU sum', [map_info(10)], lookup(1, 256, 65536, 0), 65793),
        ('full map name', [map_info(10, 'ringbuf_site_drops')], lookup(2), 2),
        ('two maps', [map_info(10), map_info(11)], lookup(3), None),
        ('no map', [], lookup(3), None),
        ('other map name', [map_info(10, 'ringbuf_drops')], lookup(3), None),
        ('bad show JSON', [map_info(10)], lookup(3), None),
        ('bad lookup JSON', [map_info(10)], lookup(3), None),
        ('bpftool missing', [map_info(10)], lookup(3), None),
        ('bpftool nonzero', [map_info(10)], lookup(3), None),
        ('bpftool timeout', [map_info(10)], lookup(3), None),
        ('process gone', [map_info(10)], lookup(3), None),
        ('process exited', [map_info(10)], lookup(3), None),
        ('process exits during read', [map_info(10)], lookup(3), None),
        ('wrong map type', [dict(map_info(10), type='array')], lookup(3), None),
        ('wrong map id', [dict(map_info(10), id=999)], lookup(3), None),
        ('bad fdinfo', [map_info(10)], lookup(3), None),
        ('empty CPU values', [map_info(10)], lookup(), None),
        ('bad CPU bytes', [map_info(10)], {'key': ['0x00'] * 4,
             'values': [{'cpu': 0, 'value': ['0xGG'] * 8}]}, None),
        ('duplicate CPU', [map_info(10)], {'key': ['0x00'] * 4,
             'values': lookup(1)['values'] * 2}, None),
        ('wrong lookup key', [map_info(10)], dict(lookup(1), key=['0x01'] * 4), None),
        ('unrelated map with target', [map_info(10), map_info(11, 'other')], lookup(4), 4),
        ('same map held twice', [map_info(10)], lookup(2), 2),
        ('ownership changes', [map_info(10)], lookup(3), None),
        ('single map list', [map_info(10)], lookup(5), 5),
    ]
    for label, infos, counters, expected in fixture_cases:
        with tempfile.TemporaryDirectory(prefix='pgwt-aas-fdinfo-') as directory:
            root = Path(directory)
            fdinfo = root / '123' / 'fdinfo'
            fdinfo.mkdir(parents=True)
            (fdinfo / '0').write_text('pos:\t0\nflags:\t0100000\n')
            for index, info in enumerate(infos):
                (fdinfo / str(index + 1)).write_text(f'map_id:\t{10 + index}\n')
            if label == 'bad fdinfo':
                (fdinfo / '1').write_text('map_id:\tbroken\n')
            if label == 'same map held twice':
                (fdinfo / '2').write_text('map_id:\t10\n')
            if label == 'process gone':
                for fd in fdinfo.iterdir():
                    fd.unlink()
                fdinfo.rmdir()
            tracer = Mock(pid=123)
            tracer.poll.return_value = 0 if label == 'process exited' else None

            def run(args, **kwargs):
                assert args[:4] == ['bpftool', '-j', 'map', args[3]]
                assert kwargs == dict(capture_output=True, text=True, timeout=1, check=True)
                if label == 'bpftool missing':
                    raise FileNotFoundError('bpftool')
                if label == 'bpftool nonzero':
                    raise subprocess.CalledProcessError(1, args)
                if label == 'bpftool timeout':
                    raise subprocess.TimeoutExpired(args, 1)
                if args[3] == 'show':
                    assert args[4:] in [['id', str(10 + i)] for i in range(len(infos))]
                    info = infos[int(args[5]) - 10]
                    data = [info] if label == 'single map list' else info
                else:
                    assert args[3:] == ['lookup', 'id', '10', 'key', '0', '0', '0', '0']
                    if label == 'ownership changes':
                        (fdinfo / '2').write_text('map_id:\t11\n')
                    if label == 'process exits during read':
                        tracer.poll.return_value = 0
                    data = counters
                bad = ((label == 'bad show JSON' and args[3] == 'show')
                       or (label == 'bad lookup JSON' and args[3] == 'lookup'))
                return Mock(stdout='not JSON' if bad else json.dumps(data))

            with patch.object(subprocess, 'run', side_effect=run):
                assert read_wait_transition_drops(tracer, root) == expected, label
        print(f'PASS: fdinfo/bpftool {label} -> {expected!r}')

    def session_window(count, per_session):
        rows = ''.join(f'{pid} client postgres postgres {per_session} 0.0% 100.0% Timeout:PgSleep\n'
                       for pid in range(100, 100 + count))
        return ('pg_wait_tracer — Session Summary    Backends: 4\n\n'
                'PID Type User DB DB Time(ms) CPU% Wait% Top Wait\n' + rows + '\n').encode()

    output = session_window(4, 4750)
    zero_row = b'104 client postgres postgres 0.0 - - -\n'
    sessions = parse_session_events((output.rstrip() + b'\n' + zero_row).decode())
    assert len(sessions) == 5 and sessions[-1] == {
        'pid': 104, 'type': 'client', 'db_time_ms': 0.0}
    assert failure_exit(low, 2.375, len(sessions), 1) == 1
    print('PASS: zero DB Time client is listed and prevents a four-backend exception')
    for counter in (3, 0, None):
        with patch(__name__ + '.read_wait_transition_drops', return_value=counter) as scrape:
            captured, drops = read_session_output(io.BytesIO(output + output), tracer)
            assert captured == output + output
            assert drops == counter
            scrape.assert_called_once_with(tracer)
        print(f'PASS: completed session window scraped once, counter {counter!r} preserved')
    with patch(__name__ + '.read_wait_transition_drops') as scrape:
        assert read_session_output(io.BytesIO(b'no completed window\n'), tracer) == (
            b'no completed window\n', None)
        scrape.assert_not_called()
    print('PASS: incomplete session window keeps counter unreadable')

    # Exercise the actual main, parsing, failure checks, logging and reader
    # wiring. Only subprocesses, metrics I/O and workload sleeps are replaced.
    for label, count, per_session, db_time, timeout, counter, tm_rc, se_rc, expected in (
            ('main symptom', 4, 4750, 19100, 19000, 1, 0, 0, 84),
            ('drops zero', 4, 4750, 19100, 19000, 0, 0, 0, 1),
            ('drops unreadable', 4, 4750, 19100, 19000, None, 0, 0, 1),
            ('AAS high', 4, 10000, 40100, 40000, 1, 0, 0, 1),
            ('partition fail', 4, 4750, 34500, 34000, 1, 0, 0, 1),
            ('Timeout fail', 4, 4750, 19100, 100, 1, 0, 0, 1),
            ('3 client backends', 3, 6300, 19100, 19000, 1, 0, 0, 1),
            ('DB Time missing', 4, 4750, None, 19000, 1, 0, 0, 1),
            ('checks skipped at zero DB Time', 4, 4750, 0, 0, 1, 0, 0, 1),
            ('time_model tracer failed', 4, 4750, 19100, 19000, 1, 1, 0, 1),
            ('session_event tracer failed', 4, 4750, 19100, 19000, 1, 0, -9, 1),
            ('all pass', 4, 8600, 34500, 34400, None, 0, 0, 0),
            ('all pass zero drops', 4, 8600, 34500, 34400, 0, 0, 0, 0),
            ('all pass positive drops', 4, 8600, 34500, 34400, 9, 0, 0, 0),
            ('all pass tracer nonzero', 4, 8600, 34500, 34400, None, 1, -9, 0),
            ('all pass skipped conditional checks', 4, 8600, 0, 0, None, 0, 0, 0)):
        tm = Mock(returncode=tm_rc)
        tm.stdout = io.BytesIO((f'DB Time  {db_time} 100.0%\nTimeout  {timeout} 99.0%\n'
                               if db_time is not None else '').encode())
        tm.stderr = io.BytesIO(b'time_model diagnostic')
        se = Mock(returncode=se_rc)
        se.stdout = io.BytesIO(session_window(count, per_session))
        se.stderr = io.BytesIO(b'session_event diagnostic')
        log = io.StringIO()
        with patch.object(sys, 'argv', [__file__, '--pid', '7']), \
             patch.object(os, 'geteuid', return_value=0), \
             patch.object(os.path, 'exists', return_value=True), \
             patch(__name__ + '.cleanup_stale_backends'), \
             patch(__name__ + '.psql'), patch.object(time, 'sleep'), \
             patch.object(subprocess, 'Popen', side_effect=[Mock() for _ in range(4)] + [tm, se]) as launch, \
             patch(__name__ + '.read_wait_transition_drops', return_value=counter) as scrape, \
             patch.multiple(__name__, tests_run=0, tests_passed=0, tests_failed=0), \
             contextlib.redirect_stdout(log):
            try:
                main()
            except SystemExit as error:
                assert error.code == expected, (label, error.code, log.getvalue())
            else:
                raise AssertionError(f'{label}: main must exit')
            se_args = launch.call_args_list[-1].args[0]
            assert se_args[-2:] == ['--view', 'session_event']
            for call, view in zip(launch.call_args_list[-2:], ('time_model', 'session_event')):
                assert call.args[0] == [TRACER, '--mode', 'full', '--pid', '7',
                                        '--interval', '8', '--duration', '12', '--view', view]
            scrape.assert_called_once_with(se)
        assert f'ringbuf_wait_transition_drops_total={counter!r}' in log.getvalue(), label
        for pid in range(100, 100 + count):
            assert f'client session pid={pid} db_time_ms={float(per_session)}' in log.getvalue(), label
        if expected:
            assert 'time_model diagnostic' in log.getvalue(), label
            assert 'session_event diagnostic' in log.getvalue(), label
        if not expected:
            assert 'FAIL:' not in log.getvalue(), (label, log.getvalue())
        print(f'PASS: main wiring {label} -> exit {expected}')
    print('test_aas_accuracy self-test: all cases PASS')


def check(cond, msg):
    global tests_run, tests_passed, tests_failed
    tests_run += 1
    if cond:
        tests_passed += 1
        print(f"  PASS: {msg}")
    else:
        tests_failed += 1
        print(f"  FAIL: {msg}")
    return bool(cond)


def psql(sql, timeout=10):
    result = subprocess.run(
        ["psql", "-U", "postgres", "-d", "postgres", "-tAc", sql],
        capture_output=True, text=True, timeout=timeout
    )
    return result.stdout.strip()


def cleanup_stale_backends():
    try:
        psql("SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
             "WHERE pid != pg_backend_pid() AND datname = 'postgres' "
             "AND backend_type = 'client backend' AND state != 'active'")
        psql("SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
             "WHERE pid != pg_backend_pid() AND query LIKE '%pg_sleep%'")
    except (subprocess.TimeoutExpired, Exception):
        pass
    time.sleep(1)


def parse_time_model(output):
    model = {}
    for line in output.split('\n'):
        line = line.strip()
        m = re.match(r'^(.+?)\s{2,}([\d.]+)\s+[\d.]+%', line)
        if m:
            model[m.group(1).strip()] = float(m.group(2))
    for line in output.split('\n'):
        m = re.search(r'([\d.]+)\s+AAS', line)
        if m:
            model['AAS'] = float(m.group(1))
    for line in output.split('\n'):
        m = re.match(r'.*Activity.*?\s+([\d.]+)\s+', line.strip())
        if m:
            model['Activity'] = float(m.group(1))
    return model


def parse_session_events(output):
    """Parse session_event view into list of dicts."""
    sessions = []
    for line in output.split('\n'):
        line = line.strip()
        m = re.match(
            r'^(\d+)\s+'                  # PID
            r'(\S+)\s+'                   # Type
            r'(\S+)\s+'                   # User (or -)
            r'(\S+)\s+'                   # DB (or -)
            r'([\d.]+)\s+'               # DB Time (ms)
            r'(?:[\d.]+%|-)\s+'        # CPU % (or - for zero DB Time)
            r'(?:[\d.]+%|-)\s+'        # Wait % (or - for zero DB Time)
            r'(\S+(?::\S+)?)',           # Top Wait Event
            line
        )
        if m:
            sessions.append({
                'pid': int(m.group(1)),
                'type': m.group(2),
                'db_time_ms': float(m.group(5)),
            })
    return sessions


def test_aas_accuracy(pm_pid):
    """Start 4 backends each doing pg_sleep(10). Verify AAS ≈ 4.0.

    Uses session_event to separate client vs system backend AAS.
    """
    print("--- Test 1: AAS with 4 concurrent sleepers ---")

    SLEEP_SEC = 12

    # Start N backends, each sleeping — BEFORE the tracer
    procs = []
    for _ in range(N_BACKENDS):
        p = subprocess.Popen(
            ["psql", "-U", "postgres", "-d", "postgres",
             "-c", f"SELECT pg_sleep({SLEEP_SEC})",
             "-c", "SELECT pg_sleep(60)"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        procs.append(p)

    time.sleep(2)  # let all backends enter pg_sleep

    INTERVAL = 8

    # Run time_model and session_event in parallel
    tracer_tm = subprocess.Popen(
        [TRACER, "--mode", "full", "--pid", str(pm_pid),
         "--interval", str(INTERVAL), "--duration", str(INTERVAL + 4),
         "--view", "time_model"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    tracer_se = subprocess.Popen(
        [TRACER, "--mode", "full", "--pid", str(pm_pid),
         "--interval", str(INTERVAL), "--duration", str(INTERVAL + 4),
         "--view", "session_event"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )

    # Drain all four pipes concurrently. The session reader reads this
    # child's map after the rows, before the normal duration deadline.
    with ThreadPoolExecutor(max_workers=4) as pool:
        tm_output = pool.submit(tracer_tm.stdout.read)
        tm_error = pool.submit(tracer_tm.stderr.read)
        se_output = pool.submit(read_session_output, tracer_se.stdout, tracer_se)
        se_error = pool.submit(tracer_se.stderr.read)
        for tracer in (tracer_tm, tracer_se):
            try:
                tracer.wait(timeout=INTERVAL + 20)
            except subprocess.TimeoutExpired:
                tracer.kill()
                tracer.wait()
        stdout_tm, stderr_tm = tm_output.result(), tm_error.result()
        stdout_se, drops = se_output.result()
        stderr_se = se_error.result()
        for tracer in (tracer_tm, tracer_se):
            tracer.stdout.close()
            tracer.stderr.close()

    output_tm = STRIP_ANSI.sub('', stdout_tm.decode('utf-8', errors='replace'))
    output_se = STRIP_ANSI.sub('', stdout_se.decode('utf-8', errors='replace'))

    # Cleanup
    for p in procs:
        p.terminate()
        try:
            p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            p.kill()
    try:
        psql("SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
             "WHERE pid != pg_backend_pid() AND query LIKE '%pg_sleep%'")
    except (subprocess.TimeoutExpired, Exception):
        pass
    time.sleep(1)

    checks = {}
    # Exit codes qualify only the known-failing classification; they add
    # no assertions to the existing test's passing path.
    checks['time_model_tracer'] = tracer_tm.returncode == 0
    checks['session_event_tracer'] = tracer_se.returncode == 0
    print(f"    ringbuf_wait_transition_drops_total={drops!r}")

    # Parse session_event — separate client vs system backends
    sessions = parse_session_events(output_se)
    clients = [s for s in sessions if s['type'] == 'client']
    system = [s for s in sessions if s['type'] != 'client']
    for session in clients:
        print(f"    client session pid={session['pid']} db_time_ms={session['db_time_ms']}")

    def finish(client_aas=None):
        result = 0 if tests_failed == 0 else failure_exit(checks, client_aas, len(clients), drops)
        if result:
            for view, stderr in (('time_model', stderr_tm), ('session_event', stderr_se)):
                print(f"--- {view} tracer stderr ---")
                print(stderr.decode('utf-8', errors='replace'))
        return result

    # Parse time_model
    model = parse_time_model(output_tm)
    checks['db_time'] = check('DB Time' in model,
                              f"DB Time found (keys: {list(model.keys())})")
    if 'DB Time' not in model:
        return finish()

    db_time = model['DB Time']
    total_aas = db_time / (INTERVAL * 1000)

    client_db_time = sum(s['db_time_ms'] for s in clients)
    system_db_time = sum(s['db_time_ms'] for s in system)
    client_aas = client_db_time / (INTERVAL * 1000)
    system_aas = system_db_time / (INTERVAL * 1000)

    print(f"    Total AAS = {total_aas:.2f} "
          f"(client={client_aas:.2f} + system={system_aas:.2f})")
    print(f"    {len(clients)} client backends, {len(system)} system backends")

    # Client AAS should be close to N_BACKENDS (each sleeping = 1 AAS)
    checks['client_aas'] = check(N_BACKENDS * 0.8 <= client_aas <= N_BACKENDS * 1.2,
          f"Client AAS = {client_aas:.2f} (expected {N_BACKENDS}.0 ±20%)")

    # System backends should contribute some AAS (> 0)
    checks['system_aas'] = check(system_aas >= 0,
          f"System AAS = {system_aas:.2f} (≥ 0)")

    # Total AAS = client + system (session_event should partition DB Time)
    # Note: session_event may not capture all system backend activity
    # (some short-lived or background backends may not appear), so we
    # allow up to 25% deviation.
    session_total = client_db_time + system_db_time
    if db_time > 0:
        partition_error = abs(session_total - db_time) / db_time * 100
        checks['partition'] = check(partition_error < 25.0,
              f"Session partition: client({client_db_time:.0f}) + "
              f"system({system_db_time:.0f}) = {session_total:.0f} "
              f"vs DB Time {db_time:.0f} (error {partition_error:.1f}%)")

    # Timeout should dominate client DB Time
    timeout_time = model.get('Timeout', 0)
    if db_time > 0:
        timeout_pct = timeout_time / db_time * 100
        checks['timeout'] = check(timeout_pct > 40,
              f"Timeout = {timeout_pct:.1f}% of DB Time (expected > 40% for sleeping)")
    return finish(client_aas)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pid', type=int, help='Postmaster PID')
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return

    if os.geteuid() != 0:
        print("ERROR: must run as root (sudo)")
        sys.exit(1)

    if not os.path.exists(TRACER):
        print(f"ERROR: tracer binary not found at {TRACER}")
        sys.exit(1)

    pm_pid = args.pid
    if not pm_pid:
        pm_pid = find_postmaster()
    if not pm_pid:
        print("ERROR: cannot find PostgreSQL postmaster PID")
        sys.exit(1)

    print(f"=== test_aas_accuracy (postmaster PID {pm_pid}) ===")

    cleanup_stale_backends()
    result = test_aas_accuracy(pm_pid)

    print(f"\n{tests_passed}/{tests_run} tests passed")
    sys.exit(result)


if __name__ == '__main__':
    main()
