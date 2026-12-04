#!/usr/bin/env python3
"""Plain reference evaluator for the supplied sites-v1 synthetic instruction graphs.

This consumes instruction listings, not executable files. Operand semantics below
are limited to the operations present in those listings. No external evidence is
consulted. Each rule cites the corresponding CONTRACT.md section.
"""
import argparse
import copy
import json
from pathlib import Path
import re
import sys
import hashlib
from collections import deque


# §§4.2–4.3: closed vocabularies and ordered refusal precedence.
HOOKS = ('epoll', 'pread', 'pwrite', 'uring')
REASONS = {
    'wait': ['DECODE_CONFLICT', 'DESTINATION_UNPROVEN', 'UNSUPPORTED_WAIT_WIDTH',
             'UNSUPPORTED_WAIT_INSTRUCTION', 'VALUE_UNPROVEN', 'UNSUPPORTED_ONSTORE_REGISTER'],
    'pointer': ['DECODE_CONFLICT', 'POINTER_VALUE_UNPROVEN', 'UNSUPPORTED_POINTER_WIDTH',
                'UNSUPPORTED_POINTER_INSTRUCTION', 'UNSUPPORTED_POINTER_REGISTER',
                'UNSAFE_POINTER_CONTINUATION'],
    'direct-word': ['DECODE_CONFLICT', 'DIRECT_OVERLAP_UNPROVEN', 'DIRECT_WRITER_UNPROVEN', 'UNSUPPORTED_WAIT_WIDTH',
                    'UNSUPPORTED_WAIT_INSTRUCTION', 'VALUE_UNPROVEN', 'UNSUPPORTED_ONSTORE_REGISTER'],
    'latch': ['DECODE_CONFLICT', 'LATCH_CONTROL_UNPROVEN', 'LATCH_REGISTER_UNPROVEN',
              'UNSUPPORTED_LATCH_REGISTER'],
}
UNKNOWN = ('unknown', None)
WAIT = ('wait', 0)
MAYBE_WAIT = ('maybe-wait', None)
CALLER_SAVED = ('rax', 'rcx', 'rdx', 'rsi', 'rdi', 'r8', 'r9', 'r10', 'r11')
ALIASES = {}
for full, dword, word, byte in [
    ('rax', 'eax', 'ax', 'al'), ('rbx', 'ebx', 'bx', 'bl'),
    ('rcx', 'ecx', 'cx', 'cl'), ('rdx', 'edx', 'dx', 'dl'),
    ('rsi', 'esi', 'si', 'sil'), ('rdi', 'edi', 'di', 'dil'),
    ('rbp', 'ebp', 'bp', 'bpl'), ('rsp', 'esp', 'sp', 'spl'),
]:
    for name, width in [(full, 8), (dword, 4), (word, 2), (byte, 1)]:
        ALIASES[name] = (full, width, 0)
for i in range(8, 16):
    for suffix, width in [('', 8), ('d', 4), ('w', 2), ('b', 1)]:
        ALIASES['r' + str(i) + suffix] = ('r' + str(i), width, 0)
for name, full in [('ah', 'rax'), ('bh', 'rbx'), ('ch', 'rcx'), ('dh', 'rdx')]:
    ALIASES[name] = (full, 1, 8)


def hx(n):
    return format(n, 'x')


def va(s):
    return int(str(s), 16)


def literal(s):
    s = s.lstrip('$')
    return int(s, 16) if '0x' in s.lower() else int(s, 10)


def operands(s):
    # §6: AT&T operand order; commas inside addressing expressions are not separators.
    result, start, depth = [], 0, 0
    for i, c in enumerate(s):
        depth += (c == '(') - (c == ')')
        if c == ',' and depth == 0:
            result.append(s[start:i].strip())
            start = i + 1
    if s[start:].strip():
        result.append(s[start:].strip())
    return result


def reg(s):
    return ALIASES.get(s.lstrip('%'))


def unknown_like(v):
    # §1.2: destroying equality does not erase the possible-writer obligation.
    return MAYBE_WAIT if v[0] in ('wait', 'maybe-wait') else UNKNOWN


def join_value(a, b):
    if a == b:
        return a
    if a[0] in ('wait', 'maybe-wait') or b[0] in ('wait', 'maybe-wait'):
        return MAYBE_WAIT
    return UNKNOWN


def merge(a, b):
    if a is None:
        return dict(b)
    result = {}
    for key in a.keys() | b.keys():
        value = join_value(a.get(key, UNKNOWN), b.get(key, UNKNOWN))
        if value != UNKNOWN:
            result[key] = value
    return result


def changed_graph(base, changes):
    # §6: defaults precede independent, noncumulative dot-path replacements.
    g = copy.deepcopy(base)
    g.setdefault('local_word_symbol', '4000')
    if not isinstance(changes, dict):
        raise ValueError('changes must be an object')
    for path, value in changes.items():
        if not isinstance(path, str) or not path or any(not p for p in path.split('.')):
            raise ValueError('bad variant patch path')
        parts = path.split('.')
        obj = g
        for i, part in enumerate(parts[:-1]):
            if i == 1 and parts[0] == 'instructions':
                obj = instruction_at(obj, part)
            else:
                obj = patch_child(obj, part)
        key = parts[-1]
        if len(parts) == 2 and parts[0] == 'instructions':
            selected = instruction_at(obj, key)
            index = obj.index(selected)
            obj[index] = copy.deepcopy(value)
        elif isinstance(obj, list):
            patch_child(obj, key)
            obj[int(key)] = copy.deepcopy(value)
        else:
            if not isinstance(obj, dict) or (key not in obj and len(parts) != 1):
                raise ValueError('bad variant patch path: ' + path)
            if len(parts) == 1 and key not in GRAPH_KEYS:
                raise ValueError('unknown graph patch key: ' + key)
            obj[key] = copy.deepcopy(value)
    return g


class Ambiguity(Exception):
    """TASK.md: do not choose between contract-permitted requested outcomes."""
    def __init__(self, sentences, first, second):
        super().__init__('AMBIGUOUS: ' + json.dumps(sentences) +
                         '\nReading 1: ' + first + '\nReading 2: ' + second)


# CONTRACT §6; PREMISES §§1–3: strict input grammar, without coercions.
GRAPH_KEYS = set('id description functions entries instructions transfers entry_facts '
                 'call_summaries source_facts jump_tables data debug requested_hooks '
                 'indirect_targets cold_ranges elf relocations identity binding_input '
                 'local_word_symbol requested_assessment requested_header requested_checks '
                 'variants census_input watchpoint_input'.split())
REGS = set(CALLER_SAVED) | {'rbx', 'rbp', 'rsp', 'r12', 'r13', 'r14', 'r15'}
PHASES = set('startup installation waits reset teardown backend_creation backend_exit prepare completion activity_clear'.split())
LIFECYCLE_PHASES = {'before_install', 'prepared_slot', 'new_allocation', 'after_reset', 'active'}
OPERATIONS = {'memset', 'memcpy', 'memmove', 'checked_memset', 'checked_memcpy', 'checked_memmove'}
CLASSES = ('POINTER_WRITE', 'WAIT_POINTER_WRITE', 'ACTIVE_WORD', 'OTHER_WORD_ONLY',
           'PROVEN_UNRELATED', 'ASSUMED_IN_BOUNDS', 'ASSUMED_UNTYPED', 'UNRESOLVED')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def record(value, keys):
    require(type(value) is dict and set(value) == set(keys.split()),
            'record keys must be exactly: ' + keys)


def array(value):
    require(type(value) is list, 'expected array')
    return value


def integer(value, minimum=None, maximum=None):
    require(type(value) is int and (minimum is None or value >= minimum) and
            (maximum is None or value < maximum), 'invalid integer')


def string(value, pattern=None):
    require(type(value) is str and bool(value), 'expected nonempty string')
    if pattern:
        require(re.fullmatch(pattern, value) is not None, 'invalid string: ' + value)


def address(value):
    string(value, r'[0-9a-fA-F]+')
    require(int(value, 16) < 2**64, 'address overflow')
    return int(value, 16)


def ident(value):
    string(value, r'[A-Za-z_][A-Za-z0-9_.-]*')


def enum(value, choices):
    require(type(value) is str and value in choices, 'unknown tag: ' + repr(value))


def byte_string(value, empty=False):
    require(type(value) is str and (empty or bool(value)) and len(value) % 2 == 0 and
            re.fullmatch(r'[0-9a-fA-F]*', value) is not None, 'invalid bytes')


def hash_string(value):
    string(value, r'[0-9a-f]{64}')


def build_id(value):
    string(value, r'(?:[0-9a-f]{2})+')


def path_string(value):
    string(value)
    require(not value.startswith('/') and '\\' not in value and
            all(p not in ('', '.', '..') for p in value.split('/')), 'invalid relative path')


def interval(value, time=False):
    require(type(value) is list and len(value) == 2, 'invalid range')
    if time:
        for x in value:
            integer(x, 0)
        lo, hi = value
    else:
        lo, hi = map(address, value)
    require(lo < hi, 'range must increase')
    return lo, hi


def unique(values, key=lambda x: json.dumps(x, sort_keys=True)):
    seen = set()
    for value in array(values):
        try:
            identity = key(value)
            hash(identity)
        except (AttributeError, TypeError, KeyError):
            raise ValueError('invalid identity record')
        require(identity not in seen, 'duplicate identity: ' + str(identity))
        seen.add(identity)
    return seen


def citation(value):
    if value is None:
        return
    record(value, 'package_sha256 path line_start line_end')
    hash_string(value['package_sha256'])
    path_string(value['path'])
    integer(value['line_start'], 1)
    integer(value['line_end'], value['line_start'])


def citation_resolves(value):
    # PREMISES §2: only this permitted fixture, exact hash/path/lines; no prose interpretation.
    if value is None or value['path'] != 'fixtures/premise-source-r5.txt':
        return False
    data = (Path(__file__).resolve().parent.parent / 'fixtures/premise-source-r5.txt').read_bytes()
    return (hashlib.sha256(data).hexdigest() == value['package_sha256'] and
            value['line_end'] <= len(data.decode('utf-8').splitlines()))


def instruction_at(instructions, key):
    target = address(key)
    found = [i for i in instructions if address(i[0]) == target]
    require(len(found) == 1, 'bad instruction patch identity')
    return found[0]


def patch_child(obj, key):
    if type(obj) is list:
        require(re.fullmatch(r'0|[1-9][0-9]*', key) is not None and int(key) < len(obj),
                'bad variant list index')
        return obj[int(key)]
    require(type(obj) is dict and key in obj, 'bad variant patch path component: ' + key)
    return obj[key]


def json_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'duplicate JSON key: ' + key)
        result[key] = value
    return result


def validate_instructions(instructions):
    sites = set()
    for ins in array(instructions):
        require(type(ins) is list and len(ins) == 4, 'invalid instruction tuple')
        a = address(ins[0])
        require(a not in sites, 'duplicate instruction identity')
        sites.add(a)
        byte_string(ins[1])
        string(ins[2])
        require(type(ins[3]) is str, 'invalid operands')
        require(a + len(ins[1]) // 2 <= 2**64, 'instruction range overflow')
    return sites


class PremiseValidator:
    """PREMISES §§1–9: structural rejection is separate from evidence conflicts."""
    def __init__(self, graph):
        self.g = graph
        self.sites = validate_instructions(graph['instructions'])
        self.ins = {address(i[0]): i for i in graph['instructions']}
        self.types, self.objects = {}, {}
        self.variables = set()

    def site(self, value, writer=False, transfer=False):
        a = address(value)
        require(a in self.sites, 'dangling instruction reference')
        ins = self.ins[a]
        if transfer:
            require(ins[2] in ('call', 'jmp'), 'transfer site must be CALL or tail JMP')
        if writer:
            require(data_writer(ins[2], operands(ins[3])), 'site must be data writer')
        return a

    def object_ref(self, value):
        string(value)
        if value in ('pointer', 'local') or value in self.objects:
            return
        require(any(value == o + '.' + m['id'] for o, obj in self.objects.items()
                    for m in self.types[obj['type']]['members']), 'dangling object/member reference')

    def expr(self, value, entry_ok=True, frame_ok=True):
        require(type(value) is list and bool(value), 'invalid expression')
        tag = value[0]
        sizes = {'const': 2, 'reg': 2, 'object': 2, 'add': 3, 'mul': 3, 'load': 3,
                 'entry': 2, 'cfa': 1, 'frame_base': 1, 'piece': 4, 'unknown': 1}
        require(type(tag) is str and tag in sizes and len(value) == sizes[tag], 'unknown expression tag/arity')
        if tag == 'const':
            integer(value[1])
        elif tag == 'reg':
            enum(value[1], REGS)
        elif tag == 'object':
            self.object_ref(value[1])
        elif tag in ('add', 'mul'):
            self.expr(value[1], entry_ok, frame_ok)
            self.expr(value[2], entry_ok, frame_ok)
        elif tag == 'load':
            self.expr(value[1], entry_ok, frame_ok)
            require(type(value[2]) is int and value[2] in (1, 2, 4, 8, 16, 32, 64), 'invalid width')
        elif tag == 'entry':
            ident(value[1])
            require(entry_ok and value[1] in self.variables, 'dangling entry variable')
        elif tag == 'frame_base':
            require(frame_ok, 'recursive frame_base')
        elif tag == 'piece':
            self.expr(value[1], entry_ok, frame_ok)
            integer(value[2], 0)
            integer(value[3], 1)

    def optional_expr(self, value, **kwargs):
        if value is not None:
            self.expr(value, **kwargs)

    def sites_set(self, values, writer=False):
        return unique(values, lambda x: self.site(x, writer=writer))

    def parameter(self, value):
        record(value, 'register expr')
        enum(value['register'], REGS)
        self.expr(value['expr'])

    def function_range(self, value, function):
        lo, hi = interval(value)
        require(any(address(a) <= lo < hi <= address(b)
                    for a, b in function['ranges'] + function.get('cold_ranges', [])),
                'PC range outside function')

    def census(self, value):
        if value is None:
            return
        record(value, 'schema scope types objects seeds frames locations transfers extents lifecycle reconciliation')
        require(type(value['schema']) is int and value['schema'] == 1, 'unknown census schema')
        record(value['scope'], 'ranges entries')
        ranges = sorted(interval(r) for r in array(value['scope']['ranges']))
        require(all(a[1] <= b[0] for a, b in zip(ranges, ranges[1:])), 'overlapping scope ranges')
        entries = self.sites_set(value['scope']['entries'])
        require(entries == set(map(address, self.g['entries'])), 'scope entries disagree')
        for a, ins in self.ins.items():
            require(any(lo <= a and a + len(ins[1]) // 2 <= hi for lo, hi in ranges), 'instruction outside scope')
        unique(value['types'], lambda t: t.get('id'))
        for t in value['types']:
            record(t, 'id size members')
            ident(t['id']); integer(t['size'], 1)
            unique(t['members'], lambda m: m.get('id'))
            for m in t['members']:
                record(m, 'id offset size kind')
                ident(m['id']); integer(m['offset'], 0); integer(m['size'], 1)
                enum(m['kind'], {'scalar', 'array', 'aggregate'})
                require(m['offset'] + m['size'] <= t['size'], 'member exceeds type bounds')
                if t['id'] == 'PGPROC' and m['id'] == 'wait_event_info':
                    require(m['size'] == 4, 'PGPROC wait word must be four bytes')
            self.types[t['id']] = t
        unique(value['objects'], lambda o: o.get('id'))
        for o in value['objects']:
            record(o, 'id type base size storage')
            ident(o['id']); integer(o['size'], 1)
            require(o['id'] not in ('pointer', 'local'), 'reserved object identity')
            enum(o['type'], set(self.types))
            enum(o['storage'], {'static', 'stack', 'heap', 'shared'})
            self.objects[o['id']] = o
        for o in self.objects.values():
            self.optional_expr(o['base'], entry_ok=False)
        array(value['locations'])
        self.variables = {l['variable'] for l in value['locations']}
        function_entries = {address(f['ranges'][0][0]): f for f in self.g['functions'] if f['ranges']}
        unique(value['locations'], lambda l: (l.get('variable'), address(l.get('function_entry')),
                                             interval(l.get('pc_range'))))
        type_names = set(self.types) | {t + '*' for t in self.types} | {
            t + '.' + m['id'] + '*' for t, ty in self.types.items() for m in ty['members']}
        for l in value['locations']:
            record(l, 'variable type function_entry pc_range semantics expr const_value source')
            ident(l['variable']); enum(l['type'], type_names)
            entry = self.site(l['function_entry'])
            require(entry in function_entries, 'location function_entry is not function entry')
            self.function_range(l['pc_range'], function_entries[entry])
            enum(l['semantics'], {'location', 'value'})
            self.optional_expr(l['expr'])
            if l['const_value'] is not None:
                integer(l['const_value'])
            citation(l['source'])
        unique(value['seeds'], lambda s: (address(s.get('pc')), json.dumps(s.get('expr'), sort_keys=True), s.get('object'), s.get('kind')))
        for s in value['seeds']:
            record(s, 'pc expr object kind source')
            self.site(s['pc']); self.expr(s['expr']); self.object_ref(s['object'])
            enum(s['kind'], {'pointer_variable', 'pointer_load', 'typed_variable', 'typed_member', 'allocation'})
            citation(s['source'])
        unique(value['frames'], lambda f: (f.get('function'), interval(f.get('pc_range'))))
        for f in value['frames']:
            record(f, 'function pc_range base lo hi')
            matches = [fn for fn in self.g['functions'] if fn['name'] == f['function']]
            require(len(matches) == 1, 'dangling frame function')
            self.function_range(f['pc_range'], matches[0])
            self.expr(f['base'], frame_ok=False)
            integer(f['lo']); integer(f['hi'])
            require(f['lo'] < f['hi'], 'invalid frame extent')
        unique(value['transfers'], lambda t: self.site(t['site'], transfer=True))
        for t in value['transfers']:
            record(t, 'site targets operation destination length tracked_parameters tracked_return')
            if t['targets'] is not None:
                require(bool(array(t['targets'])), 'empty transfer targets')
                unique(t['targets'], address)
            enum(t['operation'], OPERATIONS | {'wrapper', 'none', 'unknown'})
            self.optional_expr(t['destination']); self.optional_expr(t['length'])
            unique(t['tracked_parameters'], lambda p: p.get('register'))
            for p in t['tracked_parameters']:
                self.parameter(p)
            if t['tracked_return'] is not None:
                self.parameter(t['tracked_return'])
        unique(value['extents'], lambda e: self.site(e['site'], writer=True))
        for e in value['extents']:
            record(e, 'site destination width count stride witness_sites')
            self.optional_expr(e['destination']); self.optional_expr(e['count'])
            if e['width'] is not None:
                require(type(e['width']) is int and e['width'] in (1, 2, 4, 8, 16, 32, 64), 'invalid extent width')
            if e['stride'] is not None:
                integer(e['stride'])
            self.sites_set(e['witness_sites'])
        unique(value['lifecycle'], lambda l: self.site(l['site']))
        for l in value['lifecycle']:
            record(l, 'site object phase basis designated_objects source')
            a = self.site(l['site'])
            require(data_writer(self.ins[a][2], operands(self.ins[a][3])) or self.ins[a][2] in ('call', 'jmp'), 'lifecycle needs writer')
            self.object_ref(l['object']); enum(l['phase'], LIFECYCLE_PHASES)
            enum(l['basis'], {'machine', 'declared'})
            if l['designated_objects'] is not None:
                unique(l['designated_objects'])
                for o in l['designated_objects']:
                    self.object_ref(o)
            citation(l['source'])
        unique(value['reconciliation'], lambda r: r.get('variable'))
        for r in value['reconciliation']:
            record(r, 'variable source sites kind')
            require(r['variable'] in self.variables, 'dangling reconciliation variable')
            citation(r['source']); self.sites_set(r['sites'])
            enum(r['kind'], {'machine_access', 'optimized_away', 'location_absent'})

    def watchpoint(self, value):
        # PREMISES §9: validate all syntax and references, never assess a runtime verdict.
        if value is None:
            return
        record(value, 'schema required_kernels required_phases required_lifecycle_sites runs')
        require(type(value['schema']) is int and value['schema'] == 1, 'unknown watchpoint schema')
        def kernel_identity(k):
            record(k, 'distributor release_line mechanism')
            for v in k.values():
                string(v); require(v.isascii(), 'kernel identity must be ASCII')
        require(bool(array(value['required_kernels'])), 'empty required kernels')
        unique(value['required_kernels'])
        for k in value['required_kernels']:
            kernel_identity(k)
        require(bool(array(value['required_phases'])), 'empty required phases')
        unique(value['required_phases'])
        for p in value['required_phases']:
            enum(p, PHASES)
        self.sites_set(value['required_lifecycle_sites'])
        for site in value['required_lifecycle_sites']:
            ins = self.ins[va(site)]
            require(data_writer(ins[2], operands(ins[3])) or ins[2] in ('call', 'jmp'),
                    'runtime lifecycle reference must be writer')
        unique(value['runs'], lambda r: r.get('id'))
        for r in value['runs']:
            record(r, 'id kernel build machine learning images processes watches windows samples branches controls lost throttled')
            ident(r['id']); integer(r['lost'], 0); integer(r['throttled'], 0)
            record(r['kernel'], 'identity build_id sha256 config_sha256')
            kernel_identity(r['kernel']['identity']); build_id(r['kernel']['build_id'])
            hash_string(r['kernel']['sha256']); hash_string(r['kernel']['config_sha256'])
            b = r['build']
            record(b, 'executable_build_id executable_sha256 debug_sha256 source_sha256 table_sha256 analysis_revision writer_set_sha256 postgres_major')
            build_id(b['executable_build_id']); integer(b['postgres_major'], 1)
            string(b['analysis_revision']); require(b['analysis_revision'].isascii(), 'analysis revision must be ASCII')
            for k in b:
                if k.endswith('_sha256'):
                    hash_string(b[k])
            m = r['machine']
            record(m, 'id cpu perf_version debug_registers')
            ident(m['id']); string(m['cpu']); string(m['perf_version'])
            if m['debug_registers'] is not None:
                integer(m['debug_registers'], 0, 5)
            l = r['learning']
            record(l, 'aslr_disabled source addresses mappings')
            require(type(l['aslr_disabled']) is bool, 'ASLR flag must be boolean'); citation(l['source'])
            for key in ('addresses', 'mappings'):
                unique(l[key], lambda a: a.get('object'))
                for a in l[key]:
                    record(a, 'object address size')
                    ident(a['object']); address(a['address']); integer(a['size'], 1)
            image_ids = unique(r['images'], lambda i: i.get('id'))
            for i in r['images']:
                record(i, 'id build_id sha256 bias instructions')
                ident(i['id']); build_id(i['build_id']); hash_string(i['sha256']); address(i['bias'])
                validate_instructions(i['instructions'])
            require(all(a['object'] in image_ids for a in l['mappings']), 'dangling mapped image')
            process_ids = unique(r['processes'], lambda p: p.get('id'))
            for p in r['processes']:
                record(p, 'id pid tid parent start end initial_pointer')
                ident(p['id']); integer(p['pid'], 1); integer(p['tid'], 1); integer(p['start'], 0)
                if p['end'] is not None:
                    integer(p['end'], p['start'] + 1)
                require(p['parent'] is None or p['parent'] in process_ids, 'dangling parent process')
                if p['initial_pointer'] is not None:
                    address(p['initial_pointer'])
            watch_ids = unique(r['watches'], lambda w: w.get('id'))
            objects = {a['object'] for a in l['addresses']}
            for w in r['watches']:
                record(w, 'id address width object slot_lifetime armed disarmed')
                ident(w['id']); address(w['address'])
                require(type(w['width']) is int and w['width'] in (4, 8), 'invalid watch width')
                require(w['object'] in objects, 'dangling watched object')
                interval(w['slot_lifetime'], time=True)
                integer(w['armed'], 0); integer(w['disarmed'], w['armed'] + 1)
            for w in array(r['windows']):
                record(w, 'start end processes phase')
                integer(w['start'], 0); integer(w['end'], w['start'] + 1)
                require(unique(w['processes']) <= process_ids, 'dangling window process')
                enum(w['phase'], PHASES)
            for s in array(r['samples']):
                record(s, 'time process watch pc registers stack_address stack_bytes')
                integer(s['time'], 0); address(s['pc'])
                require(s['process'] in process_ids and s['watch'] in watch_ids, 'dangling sample reference')
                require(type(s['registers']) is dict, 'invalid sample registers')
                for k, v in s['registers'].items():
                    enum(k, REGS | {'rip', 'rflags'}); integer(v, 0, 2**64)
                if s['stack_address'] is not None:
                    address(s['stack_address'])
                byte_string(s['stack_bytes'], empty=True)
            for b in array(r['branches']):
                record(b, 'time process from to')
                integer(b['time'], 0); address(b['from']); address(b['to'])
                require(b['process'] in process_ids, 'dangling branch process')
            unique(r['controls'], lambda c: c.get('kind'))
            for c in r['controls']:
                record(c, 'kind expected_writes observed_samples')
                enum(c['kind'], {'same_value', 'inheritance', 'register_smoke'})
                integer(c['expected_writes'], 1); unique(c['observed_samples'])
                for i in c['observed_samples']:
                    integer(i, 0, len(r['samples']))


def data_writer(name, args):
    # CONTRACT §§1.1,1.8: supplied instruction semantics only, no binary decoder.
    return ('stos' in name or 'movs' in name and name.startswith('rep') or
            name.startswith(('mov', 'add', 'sub', 'xor', 'and', 'or', 'xchg', 'cmpxchg', 'inc', 'dec')) and
            bool(args) and not args[-1].startswith('%') and
            not name.startswith(('movsbl', 'movswl', 'movslq', 'movz')))


def validate_graph(graph):
    # PREMISES §1: new records are checked even when not requested.
    require(type(graph) is dict and set(graph) <= GRAPH_KEYS, 'unknown graph key')
    checks = graph.get('requested_checks', [])
    unique(checks)
    for c in checks:
        enum(c, {'local-word', 'identity', 'debug-coverage', 'mapping', 'binding', 'census', 'watchpoint'})
    validator = PremiseValidator(graph)
    unique(graph['entries'], validator.site)
    validator.census(graph.get('census_input'))
    validator.watchpoint(graph.get('watchpoint_input'))


# CONTRACT §1.8; PREMISES §§3–5: a small finite may-value domain. Equality
# can be lost while rooted aliases remain. Integers carry no root provenance.
UATOM = ('unknown', None, None, None)
UVALUE = frozenset({UATOM})
MASK64 = 2**64 - 1


def av(kind, identity=None, offset=0, member=None):
    return frozenset({(kind, identity, offset, member)})


def number(n):
    return av('number', offset=n & MASK64)


def numeric(value):
    if len(value) == 1:
        kind, _, offset, _ = next(iter(value))
        if kind == 'number':
            return offset
    return None


def rooted(value):
    return any(a[0] in ('root', 'wait') for a in value)


def may_join(a, b):
    values = a | b
    groups = {}
    for kind, identity, offset, member in values:
        groups.setdefault((kind, identity, member), set()).add(offset)
    result = set()
    for (kind, identity, member), offsets in groups.items():
        if kind == 'number' and len(offsets) > 1:
            result.add(UATOM)
        elif len(offsets) > 1:
            result.add((kind, identity, None, member))
        else:
            result.add((kind, identity, next(iter(offsets)), member))
    return frozenset(result)


def may_merge(a, b):
    if a is None:
        return dict(b)
    return {k: may_join(a.get(k, UVALUE), b.get(k, UVALUE)) for k in a.keys() | b.keys()}


def shifted(value, delta):
    result = set()
    for kind, identity, offset, member in value:
        if kind == 'unknown':
            result.add(UATOM)
        else:
            new = None if offset is None or delta is None else offset + delta
            if kind == 'number' and new is not None:
                new &= MASK64
            result.add((kind, identity, new, member))
    return frozenset(result)


class Census:
    """Plain separate census analysis; never consults descriptions or prose facts."""
    def __init__(self, evaluation):
        self.e = evaluation
        self.g = evaluation.g
        self.input = self.g.get('census_input')
        self.c = self.input or {k: [] for k in ('types', 'objects', 'seeds', 'frames',
                                               'locations', 'transfers', 'extents', 'lifecycle', 'reconciliation')}
        self.types = {t['id']: t for t in self.c['types']}
        self.objects = {o['id']: o for o in self.c['objects']}
        self.base_numbers = {}
        self.states = {}
        self.population = {}
        self.obligations = set() if self.input else {'input:census'}
        self.frame_sites, self.a3, self.root_copies = set(), set(), set()
        self.absent, self.reconciled, self.retained = set(), set(), set()
        self.transfers = {va(t['site']): t for t in self.c['transfers']}
        self.extents = {va(t['site']): t for t in self.c['extents']}
        self.iterations = {}
        self.lifecycle = {va(t['site']): t for t in self.c['lifecycle']}
        self.entry_values = {}
        self.location_roots = {}
        # PREMISES §4: Object bases establish identity, not register assignments.
        for _ in range(len(self.objects) + 1):
            for identity, obj in self.objects.items():
                value = self.expr(obj['base'], {}, 0)
                n = self.absolute(next(iter(value))) if len(value) == 1 else None
                if n is not None:
                    self.base_numbers[identity] = n
        self.prepare_locations()

    def obligation(self, kind, site):
        self.obligations.add(kind + ':' + hx(site))

    def member(self, identity, name):
        obj = self.objects.get(identity)
        if obj:
            return next((m for m in self.types[obj['type']]['members'] if m['id'] == name), None)
        return None

    def object_value(self, ref):
        if ref in ('pointer', 'local') or ref in self.objects:
            return av('root', ref)
        for identity in self.objects:
            for m in self.types[self.objects[identity]['type']]['members']:
                if ref == identity + '.' + m['id']:
                    return av('root', identity, m['offset'], m['id'])
        return UVALUE

    def absolute(self, atom):
        kind, identity, offset, _ = atom
        if offset is None:
            return None
        if kind == 'number':
            return offset
        if kind != 'root':
            return None
        base = {'pointer': 0x3000, 'local': 0x4000}.get(identity, self.base_numbers.get(identity))
        return None if base is None else (base + offset) & MASK64

    def address_roots(self, value):
        # CONTRACT §1.8: only actual address uses/storage match independently known objects.
        result = set()
        for atom in value:
            n = self.absolute(atom)
            if atom[0] != 'number' or n is None:
                result.add(atom)
                continue
            if 0x3000 <= n < 0x3008:
                result.add(('root', 'pointer', n - 0x3000, None))
            elif 0x4000 <= n < 0x4004:
                result.add(('root', 'local', n - 0x4000, None))
            else:
                matches = [(o, base) for o, base in self.base_numbers.items()
                           if base <= n < base + self.objects[o]['size']]
                if matches:
                    result.update(('root', o, n - base, None) for o, base in matches)
                else:
                    result.add(atom)
        return frozenset(result)

    def load(self, location, width, state):
        location = self.address_roots(location)
        if location == av('root', 'pointer') and width == 8:
            return av('wait')
        result = None
        for atom in location:
            value = state.get(('memory', atom, width))
            if value is None:
                n = self.absolute(atom)
                if n is not None and all(n+i in self.e.memory for i in range(width)):
                    value = number(int.from_bytes(bytes(self.e.memory[n+i] for i in range(width)), 'little'))
                else:
                    value = UVALUE
            result = value if result is None else may_join(result, value)
        return result or UVALUE

    def expr(self, expression, state, pc, seen=()):
        # PREMISES §3: expression evaluation; no English string has semantics here.
        if expression is None:
            return UVALUE
        tag, *args = expression
        if tag == 'const':
            return number(args[0])
        if tag == 'reg':
            return state.get(args[0], UVALUE)
        if tag == 'object':
            value = self.object_value(args[0])
            # Object bases can depend on already resolved object identities.
            if state is None:
                return value
            return value
        if tag == 'add':
            a, b = (self.expr(x, state, pc, seen) for x in args)
            an, bn = numeric(a), numeric(b)
            if bn is not None:
                return shifted(a, bn)
            if an is not None:
                return shifted(b, an)
            roots = a | b
            return shifted(frozenset(x for x in roots if x[0] in ('root', 'wait', 'stack')) or UVALUE, None)
        if tag == 'mul':
            a, b = (numeric(self.expr(x, state, pc, seen)) for x in args)
            return number(a * b) if a is not None and b is not None else UVALUE
        if tag == 'load':
            return self.load(self.expr(args[0], state, pc, seen), args[1], state)
        if tag == 'piece':
            return self.expr(args[0], state, pc, seen) if args[1:] == [0, 8] else UVALUE
        if tag == 'entry':
            return self.entry_values.get((self.e.owner(pc), args[0]), UVALUE)
        if tag == 'cfa':
            return av('stack', self.e.owner(pc), 8)
        if tag == 'frame_base':
            for frame in self.c['frames']:
                lo, hi = map(va, frame['pc_range'])
                if lo <= pc < hi and frame['function'] == self.g['functions'][self.e.owner(pc)]['name']:
                    return self.expr(frame['base'], state, pc, seen)
        return UVALUE

    def evaluable_entry(self, loc, seen=()):
        if loc['const_value'] is not None:
            return True
        expr = loc['expr']
        if expr is None or expr == ['unknown']:
            return False
        def good(x):
            if x[0] == 'entry':
                key = (loc['function_entry'], x[1])
                if key in seen:
                    return False
                return any(other is not loc and other['variable'] == x[1] and
                           other['function_entry'] == loc['function_entry'] and
                           va(other['pc_range'][0]) <= va(loc['function_entry']) < va(other['pc_range'][1]) and
                           self.evaluable_entry(other, seen + (key,)) for other in self.c['locations'])
            return all(good(y) for y in x[1:] if isinstance(y, list))
        return good(expr)

    def prepare_locations(self):
        # PREMISES §§5,7: retain residuals; a missing interval is not a missing record.
        for loc in self.c['locations']:
            lo, hi = map(va, loc['pc_range'])
            lid = loc['variable'] + '@' + hx(lo) + '-' + hx(hi)
            if not self.evaluable_entry(loc):
                self.absent.add(lid)
                continue
            type_id = loc['type'].rstrip('*')
            if '.' in type_id:
                # A bare member-pointer location has no containing-object identity.
                continue
            identity = '@' + loc['function_entry'] + ':' + loc['variable']
            self.objects[identity] = {'type': type_id, 'size': self.types[type_id]['size'], 'storage': 'unknown', 'base': None}
            self.location_roots[id(loc)] = av('root', identity)
        accepted = set()
        for rec in self.c['reconciliation']:
            related = [l for l in self.c['locations'] if l['variable'] == rec['variable']]
            sites = set(map(va, rec['sites']))
            writes = all(data_writer(self.e.ins[a][1], self.e.ins[a][2]) for a in sites)
            valid = citation_resolves(rec['source'])
            if rec['kind'] == 'optimized_away':
                valid &= not sites and all(not self.evaluable_entry(l) for l in related)
            elif rec['kind'] == 'location_absent':
                valid &= writes and any(not self.evaluable_entry(l) for l in related)
            else:
                valid &= bool(sites) and writes and all(any(va(l['pc_range'][0]) <= a < va(l['pc_range'][1])
                                                                       for l in related) for a in sites)
                valid &= any(self.evaluable_entry(l) for l in related)
            if valid:
                accepted.add(rec['variable'])
                if rec['kind'] == 'location_absent':
                    self.retained.update(sites)
            else:
                self.obligations.add('reconciliation:' + rec['variable'])
        for lid in self.absent:
            if lid.split('@')[0] in accepted:
                self.reconciled.add(lid)
            else:
                self.obligations.add('location:' + lid)

    def impose(self, expression, value, state, pc):
        # PREMISES §5: reverse a location expression to its register or storage.
        if expression is None:
            return
        tag = expression[0]
        if tag == 'reg':
            old = state.get(expression[1], UVALUE)
            if numeric(old) is not None and numeric(old) == 0:
                return
            state[expression[1]] = value
        elif tag == 'add':
            for left, right in ((expression[1], expression[2]), (expression[2], expression[1])):
                delta = numeric(self.expr(right, state, pc))
                if delta is not None:
                    self.impose(left, shifted(value, -delta), state, pc)
                    break
        elif tag == 'piece' and expression[2:] == [0, 8]:
            self.impose(expression[1], value, state, pc)
        elif tag == 'load':
            for atom in self.expr(expression[1], state, pc):
                state[('memory', atom, expression[2])] = value

    def initialize_pc(self, pc, before):
        state = dict(before)
        for seed in self.c['seeds']:
            if va(seed['pc']) != pc:
                continue
            value = av('wait') if seed['kind'] == 'pointer_load' else self.object_value(seed['object'])
            old = self.expr(seed['expr'], state, pc)
            old_n = numeric(old)
            absolutes = {self.absolute(a) for a in value}
            if old_n is not None and None not in absolutes and old_n not in absolutes:
                self.e.conflicts.add('EVIDENCE_CONFLICT')
                # PREMISES §1: evidence expressions never override machine facts.
                continue
            self.impose(seed['expr'], value, state, pc)
        for loc in self.c['locations']:
            if pc != va(loc['pc_range'][0]) or id(loc) not in self.location_roots:
                continue
            value = self.location_roots[id(loc)]
            n = loc['const_value']
            if n is None and loc['expr'] and loc['expr'][0] == 'const':
                n = loc['expr'][1]
            if n == 0:
                continue
            if n is not None:
                self.base_numbers[next(iter(value))[1]] = n & MASK64
                if loc['expr'] is not None:
                    supplied = numeric(self.expr(loc['expr'], state, pc))
                    if supplied is not None and supplied != (n & MASK64):
                        self.e.conflicts.add('EVIDENCE_CONFLICT')
            if loc['semantics'] == 'location' and loc['expr'] is not None and loc['expr'][0] != 'reg':
                for atom in self.expr(loc['expr'], state, pc):
                    state[('memory', atom, 8 if loc['type'].endswith('*') else self.types[loc['type']]['size'])] = value
            elif loc['expr'] is not None and loc['expr'][0] != 'entry':
                self.impose(loc['expr'], value, state, pc)
            if va(loc['pc_range'][0]) <= va(loc['function_entry']) < va(loc['pc_range'][1]):
                key = (self.e.owner(pc), loc['variable'])
                self.entry_values[key] = value
        return state

    def read_register(self, operand, state):
        alias = reg(operand)
        if alias is None:
            return UVALUE
        full, width, shift = alias
        value = state.get(full, UVALUE)
        n = numeric(value)
        if n is not None:
            return number((n >> shift) & ((1 << (8 * width)) - 1))
        if width != 8:
            return shifted(value, None)
        return value

    def location(self, operand, pc, state):
        # CONTRACT §6; PREMISES §3: AT&T listing address arithmetic, including indexes.
        operand = operand[4:] if operand.startswith('%es:') else operand
        if '(' not in operand:
            return self.address_roots(number(va(operand)))
        match = re.fullmatch(r'([^()]*)\(([^()]*)\)', operand)
        if not match:
            return UVALUE
        disp = literal(match[1]) if match[1] else 0
        parts = match[2].split(',')
        if parts[0] == '%rip':
            return self.address_roots(number(self.e.next(pc) + disp))
        base = self.read_register(parts[0], state) if parts[0] else number(0)
        if len(parts) > 1 and parts[1]:
            index = numeric(self.read_register(parts[1], state))
            scale = int(parts[2]) if len(parts) > 2 and parts[2] else 1
            base = shifted(base, None if index is None else index * scale)
        return self.address_roots(shifted(base, disp))

    def source(self, operand, pc, state, width):
        if operand.startswith('$'):
            return number(literal(operand) & ((1 << (width * 8)) - 1))
        if operand.startswith('%') and reg(operand):
            return self.read_register(operand, state)
        if operand.startswith('%') and '(' not in operand:
            return UVALUE
        return self.load(self.location(operand, pc, state), width, state)

    def write_register(self, operand, value, state):
        full, width, shift = reg(operand)
        old = state.get(full, UVALUE)
        if width == 8:
            state[full] = value
        elif numeric(value) is not None and (width == 4 or numeric(old) is not None):
            n = numeric(value)
            if width < 4:
                mask = ((1 << (8 * width)) - 1) << shift
                n = (numeric(old) & ~mask) | ((n << shift) & mask)
            state[full] = number(n & (0xffffffff if width == 4 else MASK64))
        else:
            # §1.8: keep possible aliases after unsupported partial modification.
            state[full] = shifted(may_join(old, value), None)

    def store(self, location, width, value, state):
        for atom in location:
            kind, identity, offset, member = atom
            for key in list(state):
                if isinstance(key, tuple) and key[0] == 'memory':
                    previous, size = key[1:]
                    if previous[:2] == atom[:2] and (offset is None or previous[2] is None or
                            previous[2] < offset + width and offset < previous[2] + size):
                        state[key] = shifted(state[key], None) | UVALUE
            if len(location) == 1 and offset is not None:
                state[('memory', atom, width)] = value

    def ultimate_targets(self, pc, seen=()):
        # CONTRACT §1.8; PREMISES §6: compose PLT dispatch without duplicating writer sites.
        if pc in seen:
            return set()
        targets = set(self.e.indirect.get(pc, []))
        if pc in self.e.targets:
            targets.add(self.e.targets[pc])
        result = set()
        for target in targets:
            if target in self.e.ins and self.e.ins[target][1] == 'jmp':
                result.update(self.ultimate_targets(target, seen + (pc,)))
            else:
                result.add(target)
        return result

    def effective_transfer(self, pc, seen=()):
        record_ = self.transfers.get(pc)
        if record_ is None:
            return None
        actual = self.ultimate_targets(pc)
        supplied = set(map(va, record_['targets'] or []))
        if actual and supplied and actual != supplied:
            self.e.conflicts.add('EVIDENCE_CONFLICT')
        if record_['operation'] != 'wrapper':
            return record_
        if pc in seen:
            return dict(record_, operation='unknown')
        targets = actual or supplied
        body = [a for a in self.transfers if any(self.e.owner(a) == self.e.owner(t) for t in targets if t in self.e.ins)]
        effects = [self.effective_transfer(a, seen + (pc,)) for a in body]
        effects = [t for t in effects if t]
        if len(effects) == 1:
            return dict(effects[0], site=hx(pc))
        if effects and all(t['operation'] == 'none' for t in effects):
            return dict(record_, operation='none')
        return dict(record_, operation='unknown')

    def step(self, pc, before):
        state = dict(before)
        _, name, args = self.e.ins[pc]
        width = self.e.width(name) or (16 if name.startswith(('movdqu', 'movups', 'movaps')) else 0)
        if name.startswith('mov') and len(args) == 2 and 'stos' not in name:
            value = self.source(args[0], pc, before, width)
            if reg(args[1]):
                self.write_register(args[1], value, state)
            elif not args[1].startswith('%'):
                destination = self.location(args[1], pc, before)
                self.store(destination, width, value, state)
                if destination == av('root', 'pointer'):
                    data = self.e.ins[pc][0]
                    source_reg = reg(args[0])
                    continuation = self.e.next(pc)
                    safe = (width == 8 and source_reg is not None and source_reg[0] in {'rdi','rax','rcx','rsi','rdx'} and
                            len(data) <= 8 and continuation in self.e.ins and
                            self.e.fragment(continuation) == self.e.fragment(pc) and continuation not in self.e.independent and
                            not self.e.trap(continuation) and self.e.owner(pc) not in self.e.unresolved_owners and
                            not self.continuation_barrier(continuation, state))
                    state['designation'] = self.address_roots(value) if safe else UVALUE
        elif name.startswith('lea') and len(args) == 2:
            self.write_register(args[1], self.location(args[0], pc, before), state)
        elif name.startswith('xor') and len(args) == 2 and args[0] == args[1] and reg(args[1]):
            self.write_register(args[1], number(0), state)
        elif name.startswith(('add', 'sub', 'inc', 'dec')) and args and reg(args[-1]):
            delta = None
            if name.startswith(('inc', 'dec')):
                delta = -1 if name.startswith('dec') else 1
            elif args[0].startswith('$'):
                delta = literal(args[0]) * (-1 if name.startswith('sub') else 1)
            self.write_register(args[-1], shifted(self.read_register(args[-1], before), delta), state)
        elif name.startswith('push'):
            state['rsp'] = shifted(state.get('rsp', UVALUE), -8)
        elif name.startswith('pop'):
            state['rsp'] = shifted(state.get('rsp', UVALUE), 8)
            if args and reg(args[0]):
                self.write_register(args[0], UVALUE, state)
        elif name == 'cld':
            state['direction'] = number(1)
        elif name == 'std':
            state['direction'] = number(MASK64)
        elif 'stos' in name:
            count = numeric(before.get('rcx', UVALUE)) if name.startswith('rep') else 1
            direction = numeric(before.get('direction', UVALUE))
            delta = count * self.e.width(name) * (-1 if direction == MASK64 else 1) if count is not None and direction is not None else None
            state['rdi'] = shifted(before.get('rdi', UVALUE), delta)
            if name.startswith('rep'):
                state['rcx'] = number(0)
        elif name == 'call':
            for register in CALLER_SAVED:
                state[register] = UVALUE
            t = self.effective_transfer(pc)
            if t and t['tracked_return']:
                p = t['tracked_return']
                state[p['register']] = self.expr(p['expr'], before, pc)
        return state

    def continuation_barrier(self, pc, state):
        # CONTRACT §§1.3,2.1: ordinary calls/jumps can carry completed assignments;
        # modeled transfers and assumed/unresolved effects cannot.
        _, name, args = self.e.ins[pc]
        if name in ('call', 'jmp'):
            t = self.effective_transfer(pc)
            if t is not None:
                return t['operation'] != 'none'
            targets = self.ultimate_targets(pc)
            return (any(a not in self.e.ins for a in targets) or
                    name == 'call' and args and args[0].startswith('*'))
        if not data_writer(name, args):
            return False
        width = self.e.width(name)
        destination = self.location(args[-1], pc, state)
        if self.own_frame_with_state(pc, destination, width, state):
            return False
        if self.fixed_disjoint(destination, width):
            return False
        for kind, identity, offset, _ in destination:
            if kind != 'root' or identity in ('pointer', 'local') or offset is None:
                return True
            m = self.member(identity, 'wait_event_info')
            if m and offset < m['offset']+4 and offset+width > m['offset']:
                return True
        return False

    def run(self):
        # CONTRACT §1.8; PREMISES §6: all regions and all incoming caller facts.
        work = deque()
        incoming = {t for a in self.e.ins for t in self.ultimate_targets(a) if t in self.e.ins}
        starts = set(self.e.entries)
        starts.update(va(f['ranges'][0][0]) for f in self.g['functions'] if f['ranges'] and
                      va(f['ranges'][0][0]) not in incoming)
        starts.update(va(s['pc']) for s in self.c['seeds'])
        returns_to = {}
        for pc, (_, name, _) in self.e.ins.items():
            if name == 'call':
                for target in self.ultimate_targets(pc):
                    if target in self.e.ins:
                        returns_to.setdefault(self.e.owner(target), set()).add(self.e.next(pc))
        while starts:
            for pc in sorted(starts):
                if pc in self.e.ins and pc not in self.states:
                    # §1.8 ROOT_COPIES_STORED: symbolic untyped addresses allow
                    # recoverable stores/reloads without inventing root provenance.
                    self.states[pc] = {r: av('untyped', str(pc) + ':' + r) for r in REGS}
                    self.states[pc]['rsp'] = av('stack', self.e.owner(pc))
                    work.append(pc)
            while work:
                pc = work.popleft()
                before = self.initialize_pc(pc, self.states[pc])
                after = self.step(pc, before)
                name = self.e.ins[pc][1]
                targets = self.ultimate_targets(pc) if name in ('call', 'jmp') else set()
                internal_call = name == 'call' and targets and all(t in self.e.ins for t in targets)
                edges = [] if internal_call else [(target, after) for target in self.e.successors[pc]]
                if name in ('call', 'jmp'):
                    for target in targets:
                        if target in self.e.ins:
                            callee = dict(before)
                            if name == 'call':
                                callee['rsp'] = shifted(callee.get('rsp', UVALUE), -8)
                            edges.append((target, callee))
                if name.startswith('ret'):
                    returned = dict(after)
                    returned['rsp'] = shifted(returned.get('rsp', UVALUE), 8)
                    edges.extend((target, returned) for target in returns_to.get(self.e.owner(pc), ()) if target in self.e.ins)
                for target, values in edges:
                    joined = may_merge(self.states.get(target), values)
                    if self.states.get(target) != joined:
                        self.states[target] = joined
                        work.append(target)
            # §1.8: search remaining unreachable/cold/linker regions as graphs too.
            remaining = set(self.e.ins) - set(self.states)
            starts = {min(remaining)} if remaining else set()
        for pc in self.e.addresses:
            self.states[pc] = self.initialize_pc(pc, self.states[pc])

    def legacy_value(self, value):
        n = numeric(value)
        if n is not None:
            return ('constant', n)
        if value == av('wait'):
            return WAIT
        if any(a[0] == 'wait' for a in value):
            return MAYBE_WAIT
        if len(value) == 1:
            atom = next(iter(value))
            if atom[0] == 'root':
                _, identity, offset, _ = atom
                if identity == 'local' and offset is not None:
                    return ('address', 0x4000 + offset)
                m = self.member(identity, 'wait_event_info')
                if m and offset == m['offset']:
                    return ('shared', (self.base_numbers.get(identity), 0))
        return UNKNOWN

    def legacy_states(self):
        return {pc: {k: self.legacy_value(v) for k, v in state.items() if isinstance(k, str)}
                for pc, state in self.states.items()}

    def own_frame(self, pc, destination, width):
        return self.own_frame_with_state(pc, destination, width, self.states[pc])

    def own_frame_with_state(self, pc, destination, width, state):
        # CONTRACT §1.8 FRAME_STACK; PREMISES §5: bounded own-frame proof.
        if len(destination) != 1:
            return False
        atom = next(iter(destination))
        if atom[0] != 'stack' or atom[2] is None:
            return False
        for frame in self.c['frames']:
            lo, hi = map(va, frame['pc_range'])
            if not lo <= pc < hi:
                continue
            base = self.expr(frame['base'], state, pc)
            if len(base) != 1:
                continue
            b = next(iter(base))
            if b[:2] == atom[:2] and b[2] is not None and b[2]+frame['lo'] <= atom[2] and atom[2]+width <= b[2]+frame['hi']:
                return True
        return False

    def full_extent(self, pc, destination, width):
        # CONTRACT §1.7; PREMISES §6: validate count, stride, direction and full union.
        ext = self.extents.get(pc)
        name = self.e.ins[pc][1]
        repeated = name.startswith('rep') or ext is not None
        if not repeated:
            return destination, width, True
        if ext is None:
            return destination, width, False
        state = self.states[pc]
        supplied = self.expr(ext['destination'], state, pc)
        count = numeric(self.expr(ext['count'], state, pc))
        stride = ext['stride']
        known = count is not None and stride is not None and ext['width'] == width
        if ext['width'] is not None and ext['width'] != width:
            self.e.conflicts.add('EVIDENCE_CONFLICT')
        if rooted(supplied):
            supplied_roots = {(a[0], a[1]) for a in supplied if a[0] in ('root', 'wait')}
            actual_roots = {(a[0], a[1]) for a in destination if a[0] in ('root', 'wait')}
            if supplied_roots != actual_roots:
                self.e.conflicts.add('EVIDENCE_CONFLICT')
                known = False
        else:
            known = False
        witnesses = set(map(va, ext['witness_sites']))
        if name.startswith('rep'):
            actual_count = numeric(state.get('rcx', UVALUE))
            direction = numeric(state.get('direction', UVALUE))
            actual_stride = -width if direction == MASK64 else width if direction == 1 else None
            if count is not None and actual_count is not None and count != actual_count or stride is not None and actual_stride is not None and stride != actual_stride:
                self.e.conflicts.add('EVIDENCE_CONFLICT')
            known &= actual_count == count and actual_stride == stride and pc in witnesses
        else:
            counts, strides, decrements, backedges = [], [], [], []
            for a in witnesses:
                _, mn, args = self.e.ins[a]
                if mn.startswith('mov') and len(args) == 2 and args[0].startswith('$') and reg(args[1]) and reg(args[1])[0] == 'rcx':
                    counts.append(literal(args[0]))
                if mn.startswith('add') and len(args) == 2 and args[0].startswith('$'):
                    strides.append(literal(args[0]))
                if mn.startswith('dec') and args and reg(args[0]) and reg(args[0])[0] == 'rcx':
                    decrements.append(a)
                if mn in ('jne', 'jnz') and self.e.targets.get(a) == pc:
                    backedges.append(a)
            known &= count in counts and stride in strides and bool(decrements) and bool(backedges)
        if not known:
            return supplied if rooted(supplied) else destination, width, False
        if count == 0:
            self.iterations[pc] = (0, 0, width)
            return supplied, 0, True
        first, last = 0, (count - 1) * stride
        lo, hi = min(first, last), max(first, last) + width
        for atom in supplied:
            absolute = self.absolute(atom)
            if absolute is not None and (absolute + lo < 0 or absolute + hi > 2**64):
                return supplied, width, False
        self.iterations[pc] = (count, abs(stride), width)
        return shifted(supplied, lo), hi-lo, True

    def effect_overlaps(self, pc, offset, width, lo, hi):
        # CONTRACT §1.7: test the entire iteration union, preserving stride holes.
        count, stride, operand_width = self.iterations.get(pc, (1, 0, width))
        if count == 0 or width == 0:
            return False
        if stride == 0:
            return offset < hi and lo < offset + operand_width
        first = max(0, (lo - offset - operand_width) // stride + 1)
        last = min(count - 1, (hi - offset - 1) // stride)
        return first <= last

    def designation(self, pc, owner, full_known):
        # CONTRACT §§1.7–1.8; PREMISES §7: machine evidence or admissible A3.
        state = self.states[pc]
        value = state.get('designation', UVALUE)
        designated = set()
        machine_known = UATOM not in value
        for atom in value:
            kind, identity, offset, _ = atom
            if kind != 'root':
                machine_known = False
            elif identity == 'local' and offset == 0:
                designated.add('local')
            elif self.member(identity, 'wait_event_info') and offset == self.member(identity, 'wait_event_info')['offset']:
                designated.add(identity)
            else:
                machine_known = False
        record_ = self.lifecycle.get(pc)
        if record_:
            object_ = record_['object'].split('.')[0]
            if object_ != owner:
                self.e.conflicts.add('EVIDENCE_CONFLICT')
            claimed = record_['designated_objects']
            if machine_known and claimed is not None and designated != set(claimed):
                self.e.conflicts.add('EVIDENCE_CONFLICT')
            if (record_['basis'] == 'declared' and full_known and pc not in self.e.bad_decode and object_ == owner and
                    claimed is not None and owner not in claimed and citation_resolves(record_['source'])):
                if machine_known and owner in designated:
                    self.e.blockers.add('ASSUMPTION_FALSIFIED')
                else:
                    self.a3.add(pc)
                    return 'OTHER_WORD_ONLY'
        if machine_known:
            return 'ACTIVE_WORD' if owner in designated else 'OTHER_WORD_ONLY'
        return 'UNRESOLVED'

    def fixed_disjoint(self, destination, width, pc=None):
        # CONTRACT §1.8: synthetic complete-object fixed-range rule.
        supplied = {o['id']: o for o in self.c['objects']}
        if not all(o in self.base_numbers for o in supplied):
            return False
        intervals = [(0x3000, 8), (0x4000, 4)] + [(self.base_numbers[o], supplied[o]['size']) for o in supplied]
        for atom in destination:
            n = self.absolute(atom)
            if n is None or n+width > 2**64 or any(self.effect_overlaps(pc, n, width, base, base+size) for base, size in intervals):
                return False
        return True

    def destination_class(self, pc, destination, width, full_known):
        if full_known and width == 0:
            return 'PROVEN_UNRELATED', False
        classes, owners = set(), set()
        rooted_unknown, direct_overlap = False, False
        for kind, identity, offset, member in destination:
            if kind == 'wait':
                if offset is None or not full_known:
                    rooted_unknown = True
                elif self.effect_overlaps(pc, offset, width, 0, 4):
                    classes.add('WAIT_POINTER_WRITE')
                else:
                    classes.add('PROVEN_UNRELATED')
            elif kind == 'root':
                if identity == 'pointer':
                    if offset is None or not full_known:
                        rooted_unknown = True
                    elif self.effect_overlaps(pc, offset, width, 0, 8):
                        classes.add('POINTER_WRITE')
                    else:
                        classes.add('PROVEN_UNRELATED')
                else:
                    if identity == 'local':
                        start, end = 0, 4
                    else:
                        wait_member = self.member(identity, 'wait_event_info')
                        if wait_member is None:
                            classes.add('PROVEN_UNRELATED')
                            continue
                        start, end = wait_member['offset'], wait_member['offset'] + wait_member['size']
                    if offset is None:
                        m = self.member(identity, member)
                        if m and m['kind'] == 'array' and (m['offset']+m['size'] <= start or m['offset'] >= end):
                            classes.add('ASSUMED_IN_BOUNDS')
                        else:
                            rooted_unknown = True
                    else:
                        # Allocations can contain multiple elements of the supplied Type.
                        size = self.types[self.objects[identity]['type']]['size'] if identity in self.objects else 4
                        allocation = self.objects[identity]['size'] if identity in self.objects else 4
                        overlap = any(self.effect_overlaps(pc, offset, width, element+start, element+end)
                                      for element in range(0, allocation, size))
                        if overlap:
                            direct_overlap = True
                            owners.add(identity)
                        elif full_known:
                            classes.add('PROVEN_UNRELATED')
                        if not full_known:
                            rooted_unknown = True
            else:
                classes.add('PROVEN_UNRELATED' if full_known and self.fixed_disjoint(frozenset({(kind, identity, offset, member)}), width, pc) else 'ASSUMED_UNTYPED')
        if direct_overlap:
            for owner in owners:
                classes.add(self.designation(pc, owner, full_known))
            if 'UNRESOLVED' in classes:
                self.obligation('lifecycle', pc)
        if rooted_unknown:
            if not full_known:
                self.obligation('extent', pc)
            if any(a[0] in ('root', 'wait') and a[2] is None for a in destination):
                self.obligation('root', pc)
            return 'UNRESOLVED', direct_overlap
        if len(classes) != 1:
            self.obligation('root', pc)
            return 'UNRESOLVED', direct_overlap
        return next(iter(classes)), direct_overlap

    def classify(self):
        # CONTRACT §§1.1,1.7–1.8; PREMISES §§4,6,10: enumerate D independently.
        e = self.e
        dispatch = {target for a in e.ins if e.ins[a][1] in ('call', 'jmp')
                    for target in ([e.targets[a]] if a in e.targets else e.indirect.get(a, []))
                    if target in e.ins and e.ins[target][1] == 'jmp' and target not in e.entries and e.indirect.get(target)}
        implicit = {a for a, (_, name, _) in e.ins.items() if name == 'call' or name.startswith('push')}
        self.implicit = implicit
        self.frame_sites.update(implicit)
        for a in implicit:
            if e.ins[a][1].startswith('push'):
                e.note(a, 'unrelated', 'PROVEN_UNRELATED_WRITE')
        for pc in e.addresses:
            data, name, args = e.ins[pc]
            state = self.states[pc]
            transfer = name in ('call', 'jmp')
            t = self.effective_transfer(pc) if transfer else None
            targets = self.ultimate_targets(pc) if transfer else set()
            external = transfer and (any(target not in e.ins for target in targets) or
                                      name == 'call' and args and args[0].startswith('*'))
            unresolved_jump = name == 'jmp' and pc in e.unresolved
            writer = data_writer(name, args)
            if pc in dispatch:
                continue
            if not writer and not (transfer and (external or t is not None or unresolved_jump)):
                continue
            bulk = t is not None and t['operation'] in OPERATIONS
            width = e.width(name) or (16 if name.startswith(('movdqu', 'movups', 'movaps')) else 0)
            source = 'NOT_APPLICABLE' if transfer or name.startswith('rep') or 'stos' in name else 'IMMEDIATE' if args[0].startswith('$') else 'REGISTER'
            value = UNKNOWN
            if source != 'NOT_APPLICABLE':
                value = self.legacy_value(self.source(args[0], pc, state, width))
            supported = name.startswith('mov') and not transfer and source != 'NOT_APPLICABLE' and (source == 'IMMEDIATE' or reg(args[0]) is not None)
            if transfer:
                if bulk:
                    e.note(pc, 'call', 'BULK_WRITE_EFFECT')
                    destination = self.address_roots(self.expr(t['destination'], state, pc))
                    length = numeric(self.expr(t['length'], state, pc))
                    actual_dest = self.address_roots(state.get('rdi', UVALUE))
                    actual_len = numeric(state.get('rdx', UVALUE))
                    if destination != actual_dest and rooted(actual_dest) or length is not None and actual_len is not None and length != actual_len:
                        e.conflicts.add('EVIDENCE_CONFLICT')
                    full_known = length is not None
                    if t['operation'].startswith('checked_'):
                        bound = numeric(state.get('rcx', UVALUE))
                        full_known &= bound is not None and length is not None and length <= bound
                    width = length if length is not None else 0
                    if any(self.absolute(atom) is not None and self.absolute(atom) + width > 2**64 for atom in destination):
                        full_known = False
                elif t and t['operation'] == 'none':
                    self.population[pc] = 'PROVEN_UNRELATED'
                    continue
                else:
                    e.note(pc, 'call', 'WAIT_EFFECTS_UNPROVEN')
                    params = [state.get(r, UVALUE) for r in ('rdi', 'rsi', 'rdx', 'rcx', 'r8', 'r9')]
                    if t:
                        params.extend(self.expr(p['expr'], state, pc) for p in t['tracked_parameters'])
                    if any(rooted(p) for p in params):
                        self.population[pc] = 'UNRESOLVED'
                        self.obligation('effect', pc); self.obligation('escape', pc)
                    else:
                        self.population[pc] = 'ASSUMED_UNTYPED'
                    continue
            else:
                destination = self.location(args[-1], pc, state)
                if 'stos' in name:
                    destination = state.get('rdi', UVALUE)
                destination, extent_width, full_known = self.full_extent(pc, destination, width)
                if self.own_frame(pc, destination, extent_width) and full_known:
                    self.population[pc] = 'PROVEN_UNRELATED'
                    self.frame_sites.add(pc)
                    e.note(pc, 'unrelated', 'PROVEN_UNRELATED_WRITE')
                    continue
                width_for_range = extent_width
                stored = self.source(args[0], pc, state, width) if source != 'NOT_APPLICABLE' else UVALUE
                if rooted(stored) and destination != av('root', 'pointer') and not all(x[0] == 'stack' for x in destination):
                    self.root_copies.add(pc)
            if transfer:
                width_for_range = width
            cls, overlap = self.destination_class(pc, destination, width_for_range, full_known)
            if pc in self.retained:
                cls = 'UNRESOLVED'
                self.obligation('root', pc)
            if pc in e.bad_decode and rooted(destination):
                cls = 'UNRESOLVED'
                self.obligation('root', pc)
            self.population[pc] = cls
            if cls == 'PROVEN_UNRELATED':
                if not transfer:
                    e.note(pc, 'unrelated', 'PROVEN_UNRELATED_WRITE')
                continue
            if cls in ('ASSUMED_UNTYPED', 'ASSUMED_IN_BOUNDS'):
                continue
            kind = 'pointer' if cls == 'POINTER_WRITE' or any(a[0:2] == ('root', 'pointer') for a in destination) else 'wait' if any(a[0] == 'wait' for a in destination) else 'direct-word'
            site = dict(cls=kind, width=width, source=source, value=value,
                        supported=supported, excluded=cls == 'OTHER_WORD_ONLY',
                        destination=False, role='UNRESOLVED', overlap=overlap,
                        bulk=bulk or name.startswith('rep') or 'stos' in name)
            if kind == 'pointer':
                site['destination'] = destination == av('root', 'pointer')
                if site['destination'] and width == 8:
                    v = self.address_roots(self.source(args[0], pc, state, width))
                    if v == av('root', 'local'):
                        site['role'] = 'POINTER_RESET'
                    elif v and UATOM not in v and all(atom[0] == 'root' and self.member(atom[1], 'wait_event_info') and
                            atom[2] == self.member(atom[1], 'wait_event_info')['offset'] for atom in v):
                        site['role'] = 'POINTER_SET'
            elif kind == 'wait':
                site['destination'] = destination == av('wait') and full_known
            else:
                site['destination'] = cls == 'ACTIVE_WORD'
                if cls in ('ACTIVE_WORD', 'OTHER_WORD_ONLY'):
                    e.note(pc, 'direct-word', cls)
            if kind != 'pointer' and width == 4 and supported and (site['destination'] or site['excluded']):
                site['role'] = e.value_role(value)
            if pc in e.bad_decode:
                site['role'] = 'UNRESOLVED'
            e.sites[pc] = site
        # PREMISES §§4,10: maximal undecoded intervals; data/binding fill is not code.
        for lo, hi in (self.input or {}).get('scope', {}).get('ranges', []):
            cursor = va(lo)
            for pc in e.addresses:
                if not va(lo) <= pc < va(hi) or pc in e.bad_decode:
                    continue
                if cursor < pc:
                    self.obligations.add('code:' + hx(cursor) + '-' + hx(pc))
                cursor = max(cursor, e.next(pc))
            if cursor < va(hi):
                self.obligations.add('code:' + hx(cursor) + '-' + hx(va(hi)))

    def barrier(self, pc):
        # CONTRACT §2.1: assumptions/unresolved/A3 and bulk effects cannot carry probes.
        cls = self.population.get(pc)
        return (pc in self.a3 or cls not in (None, 'PROVEN_UNRELATED', 'OTHER_WORD_ONLY') or
                pc in self.population and self.e.ins[pc][1] in ('call', 'jmp') and
                (self.effective_transfer(pc) or {}).get('operation') in OPERATIONS)

    def projection(self):
        # PREMISES §10; CONTRACT §§7.1,7.3–7.4: exact closed projection and ledger.
        texts = (
            ('A1_NO_STRAY_OR_TYPE_PUNNED_WRITE', 'Assume that the eight bytes of the pointer variable, an identified local wait word, and the four bytes of the wait_event_info member of any PGPROC are written only through addresses the census derives from R1-R3: no wild, stale, out-of-bounds, corrupted-stack, integer-reconstructed or type-punned address, and no pointer whose declared type designates another object or another PGPROC member, reaches those bytes.'),
            ('A2_MEMBER_ARRAY_BOUNDS', "Assume an access established to address an array member of a particular PGPROC stays within that member's matching DWARF byte bounds when machine evidence does not establish its index bound."))
        def premise(identity, text, sites):
            return dict(id=identity, text=text, count=len(sites), sites=[hx(a) for a in sorted(sites)])
        assumptions = []
        for (identity, text), cls in zip(texts, ('ASSUMED_UNTYPED', 'ASSUMED_IN_BOUNDS')):
            sites = {a for a, c in self.population.items() if c == cls}
            assumptions.append(premise(identity, text, sites))
            for a in sites:
                self.e.note(a, 'assumption', identity)
        for a in sorted(self.a3):
            assumptions.append(premise('A3_DECLARED_LIFECYCLE@' + hx(a), "During this writer's entire effect, no live backend's wait-event pointer and no recorder designate any wait word in its destination range.", {a}))
            self.e.note(a, 'assumption', 'A3_DECLARED_LIFECYCLE')
        counts = {c: sum(v == c for v in self.population.values()) for c in CLASSES}
        counts['decoded_total'] = len(self.population)
        valid = sum(counts[c] for c in CLASSES) == counts['decoded_total']
        if not valid:
            self.e.blockers.add('CENSUS_PARTITION_INVALID')
        complete = valid and not self.obligations and not self.e.conflicts and 'ASSUMPTION_FALSIFIED' not in self.e.blockers
        if not complete:
            self.e.blockers.add('CENSUS_INCOMPLETE')
        return dict(population=[dict(site=hx(a), **{'class': c}) for a, c in sorted(self.population.items())],
                    counts=counts, implicit_stack_sites=[hx(a) for a in sorted(self.implicit)],
                    assumptions=assumptions,
                    frame=premise('FRAME_STACK', "Assume RSP designates the current thread's stack, disjoint from the pointer variable and wait-word storage.", self.frame_sites),
                    locations=dict(absent=sorted(self.absent), reconciled=sorted(self.reconciled)),
                    unresolved=sorted(self.obligations), complete_under_model=complete)


class Evaluation:
    def __init__(self, graph):
        self.g = graph
        self.ins = {va(i[0]): (bytes.fromhex(i[1]), i[2], operands(i[3]))
                    for i in graph['instructions']}
        # §§1.1,4.3,7.1: duplicate physical identities are errors, never deduplicated.
        if len(self.ins) != len(graph['instructions']):
            raise ValueError('duplicate instruction identity')
        self.addresses = sorted(self.ins)
        self.conflicts, self.blockers, self.sidecar = set(), set(), set()
        self.bad_decode, self.unresolved = set(), set()
        self.rows, self.sites, self.states = {}, {}, {}
        self.memory = {}
        # §6: synthetic defaults; explicit data overlays replace default bytes.
        for start, data in [(0x3000, bytes.fromhex('0040000000000000')),
                            (0x4000, bytes(4))]:
            self.memory.update({start + i: b for i, b in enumerate(data)})
        for item in graph.get('data', []) or []:
            self.memory.update({va(item['address']) + i: b
                                for i, b in enumerate(bytes.fromhex(item['bytes']))})
        self.code_bytes = {}
        for address, (data, _, _) in self.ins.items():
            for i, byte in enumerate(data):
                if address + i in self.code_bytes and self.code_bytes[address + i] != byte:
                    self.conflicts.add('INSTRUCTION_ENCODING_MISMATCH')
                    self.bad_decode.add(address)
                self.code_bytes[address + i] = byte
        self.memory.update(self.code_bytes)
        self.ranges = []
        for f, function in enumerate(graph['functions']):
            ranges = list(function['ranges'])
            for cold in function.get('cold_ranges', []):
                if cold not in ranges:
                    ranges.append(cold)
            self.ranges.extend((va(lo), va(hi), f) for lo, hi in ranges)
        self.entries = {va(x) for x in graph.get('entries', [])}
        self.independent = set(self.entries)
        for function in graph['functions']:
            if function['ranges']:
                self.independent.add(va(function['ranges'][0][0]))
        self.summaries = {va(s['target']): s for s in graph.get('call_summaries', []) or []}
        self.targets = {}
        self.indirect = {}
        self.read_control_flow()
        self.successors = {a: self.edges(a) for a in self.ins}
        # CONTRACT §6; PREMISES §1: census is activated only by the explicit check.
        self.census = None
        if 'census' in graph.get('requested_checks', []):
            self.census = Census(self)
            self.census.run()
            self.states = self.census.legacy_states()
            self.census.classify()
        else:
            self.run_dataflow()
            self.classify_writes()
        self.latches, self.latch_register = self.find_latches()
        self.kernel = self.coverage()

    def note(self, address, cls, reason):
        self.sidecar.add((address, cls, reason))

    def fragment(self, address):
        return next(((lo, hi, f) for lo, hi, f in self.ranges if lo <= address < hi), None)

    def owner(self, address):
        fragment = self.fragment(address)
        return fragment[2] if fragment else None

    def next(self, address):
        return address + len(self.ins[address][0])

    def prev(self, address):
        return next((a for a in self.addresses if self.next(a) == address), None)

    def trap(self, address):
        return self.ins[address][1] in ('ud2', 'int3', 'hlt', 'int')

    def boundary(self, address):
        name = self.ins[address][1]
        return name.startswith('j') or name.startswith('ret') or name == 'call' or self.trap(address)

    def binding(self, address):
        # §§4.3,6: eight exact bytes, with fixture-only zero filling for unlisted data.
        return bytes(self.memory.get(address + i, 0) for i in range(8)).hex()

    def read_control_flow(self):
        # §§2.1,6,7.5: supplied listings plus byte-backed direct relative targets.
        transfers = {}
        for source, target in self.g.get('transfers', []):
            transfers.setdefault(va(source), set()).add(va(target))
        for address, (data, name, args) in self.ins.items():
            fragment = self.fragment(address)
            if fragment is None or self.next(address) > fragment[1]:
                self.conflicts.add('FUNCTION_RANGE_CONFLICT')
                self.bad_decode.add(address)
            target = None
            if name == 'call' or name.startswith('j'):
                if args and not args[0].startswith('*'):
                    if data[0] in (0xe8, 0xe9) and len(data) == 5:
                        target = self.next(address) + int.from_bytes(data[1:], 'little', signed=True)
                    elif (data[0] == 0xeb or 0x70 <= data[0] <= 0x7f) and len(data) == 2:
                        target = self.next(address) + int.from_bytes(data[1:], 'little', signed=True)
                    elif len(data) == 6 and data[0] == 0x0f and 0x80 <= data[1] <= 0x8f:
                        target = self.next(address) + int.from_bytes(data[2:], 'little', signed=True)
                    else:
                        self.conflicts.add('INSTRUCTION_ENCODING_MISMATCH')
                        self.bad_decode.add(address)
                    if target is not None:
                        self.targets[address] = target
                        self.independent.add(target)
                        if va(args[0]) != target or any(t != target for t in transfers.get(address, ())):
                            self.conflicts.add('ENCODED_TARGET_MISMATCH')
                            self.bad_decode.add(address)
        # §§2.1,6: readable table entries are targets even without a complete bound.
        for table in self.g.get('jump_tables', []) or []:
            address = va(table['dispatch'])
            extent = table.get('extent') or table.get('readable_prefix')
            targets = []
            if extent:
                width = table['entry_bytes']
                for pos in range(va(extent[0]), va(extent[1]), width):
                    if all(pos + i in self.memory for i in range(width)):
                        targets.append(int.from_bytes(bytes(self.memory[pos+i] for i in range(width)), 'little'))
            self.indirect[address] = targets
            self.independent.update(targets)
            bounded = False
            if table.get('extent') and table.get('guard'):
                compare, branch = (va(x) for x in table['guard'])
                if compare in self.ins and branch in self.ins:
                    _, cmn, cargs = self.ins[compare]
                    _, bmn, _ = self.ins[branch]
                    if cmn == 'cmpl' and cargs[0].startswith('$') and bmn == 'ja':
                        count = (va(table['extent'][1]) - va(table['extent'][0])) // table['entry_bytes']
                        index = reg(cargs[1])[0]
                        facts = self.g.get('entry_facts', {}) or {}
                        proven_index = any(k.split(':')[-1] in (index, cargs[1].lstrip('%')) and
                                           'zero-extended unsigned 32-bit index' in v
                                           for k, v in facts.items())
                        bounded = proven_index and literal(cargs[0]) + 1 == count and len(targets) == count
            if not bounded:
                self.unresolved.add(address)
        for item in self.g.get('indirect_targets', []) or []:
            address = va(item['instruction'])
            if item.get('targets') is None:
                self.unresolved.add(address)
            else:
                targets = [va(t) for t in item['targets']]
                self.indirect[address] = targets
                self.independent.update(targets)
        for address, (_, name, args) in self.ins.items():
            if name == 'jmp' and args and args[0].startswith('*') and address not in self.indirect:
                self.unresolved.add(address)
        for target in self.independent:
            for address in self.ins:
                if address < target < self.next(address):
                    self.conflicts.add('INTERIOR_INSTRUCTION_TARGET')
                    self.bad_decode.add(address)
        for address in self.unresolved:
            self.note(address, 'control', 'UNRESOLVED_INDIRECT_JUMP')
        self.unresolved_owners = {self.owner(a) for a in self.unresolved}

    def edges(self, address):
        # §6: calls return using their summary/ABI; listed bodies are analyzed at entries.
        _, name, _ = self.ins[address]
        result = []
        if name.startswith('j'):
            if address in self.targets:
                result.append(self.targets[address])
            result.extend(self.indirect.get(address, []))
        fallthrough = not (name == 'jmp' or name.startswith('ret') or self.trap(address))
        if name == 'call' and self.summaries.get(self.targets.get(address), {}).get('returns') is False:
            fallthrough = False
        if fallthrough:
            result.append(self.next(address))
        return [a for a in result if a in self.ins]

    def fact_value(self, text, entry, name):
        # §§1.2–1.4,6: interpret the explicitly supplied evidence, never helper names.
        if 'PGPROC.wait_event_info' in text and 'address' in text:
            numeric = re.search(r'address ([0-9a-f]+) of', text)
            return ('shared', (va(numeric[1]) if numeric else None, 0))
        if text == 'exactly zero':
            return ('constant', 0)
        if text.startswith('exactly '):
            return ('constant', literal(text[8:]))
        if 'wait-start argument' in text or 'wait-event argument' in text:
            return ('dynamic', text)
        if 'private' in text and ('frame' in text or 'stack' in text):
            return ('private', (str(entry) + ':' + name, 0))
        if 'signed 64-bit timeout' in text:
            return ('timeout', name)
        if 'address of latch is_set byte' in text:
            return ('latch-address', None)
        return UNKNOWN

    def entry_state(self, address):
        state = {}
        for key, text in (self.g.get('entry_facts', {}) or {}).items():
            if ':' in key:
                entry, name = key.split(':', 1)
                if va(entry) != address:
                    continue
            else:
                name = key
            if name == 'pointer_state':
                match = re.search(r'designate (?:local word )?([0-9a-f]+)', text)
                if match:
                    state['pointer-state'] = ('address', va(match[1]))
                continue
            if reg(name):
                state[reg(name)[0]] = self.fact_value(text, address, reg(name)[0])
        return {k: v for k, v in state.items() if v != UNKNOWN}

    def read_reg(self, operand, state):
        full, width, shift = reg(operand)
        value = state.get(full, UNKNOWN)
        if value[0] == 'constant':
            return ('constant', (value[1] >> shift) & ((1 << (width * 8)) - 1))
        if width < 8 and value[0] in ('wait', 'maybe-wait', 'shared', 'address', 'private'):
            return unknown_like(value)
        return value

    def location(self, operand, address, state):
        # §§1.2,6: address computations are from the listing, not decoded anew.
        if '(' not in operand:
            return ('address', va(operand))
        match = re.fullmatch(r'([^()]*)\(([^()]*)\)', operand)
        if not match:
            return UNKNOWN
        displacement = literal(match[1]) if match[1] else 0
        registers = match[2].split(',')
        if registers[0] == '%rip':
            return ('address', self.next(address) + displacement)
        if len(registers) != 1 or not reg(registers[0]):
            return UNKNOWN
        value = self.read_reg(registers[0], state)
        kind, data = value
        if kind in ('address', 'constant'):
            return ('address', data + displacement)
        if kind == 'wait':
            return ('wait', data + displacement)
        if kind == 'latch-address' and displacement == 0:
            return value
        if kind in ('shared', 'private'):
            return (kind, (data[0], data[1] + displacement))
        return unknown_like(value)

    def width(self, name):
        return {'b': 1, 'w': 2, 'l': 4, 'q': 8}.get(name[-1:], 0)

    def source(self, operand, address, state, width):
        if operand.startswith('$'):
            return ('constant', literal(operand) & ((1 << (width * 8)) - 1))
        if operand.startswith('%'):
            return self.read_reg(operand, state)
        location = self.location(operand, address, state)
        if location == ('address', 0x3000) and width == 8:
            # §§1.2,6: the mutable pointer load is W, never its static initializer.
            return WAIT
        if location[0] == 'private':
            base, offset = location[1]
            return state.get(('slot', base, offset, width), UNKNOWN)
        return UNKNOWN

    def write_reg(self, operand, value, state):
        # §1.2: exact constants may survive partial writes; pointer equality may not.
        full, width, shift = reg(operand)
        old = state.get(full, UNKNOWN)
        if width == 8:
            state[full] = value
        elif width == 4:
            state[full] = ('constant', value[1] & 0xffffffff) if value[0] == 'constant' else value
        elif value[0] == 'constant' and old[0] == 'constant':
            mask = ((1 << (width * 8)) - 1) << shift
            state[full] = ('constant', (old[1] & ~mask) | ((value[1] << shift) & mask))
        else:
            state[full] = unknown_like(old)

    def write_memory(self, location, width, value, state):
        # §1.2: overlapping private-frame writes invalidate the entire saved fact.
        if location[0] == 'private':
            base, offset = location[1]
            for key in list(state):
                if isinstance(key, tuple) and key[:2] == ('slot', base):
                    _, _, start, size = key
                    if start < offset + width and offset < start + size:
                        state[key] = unknown_like(state[key])
            state[('slot', base, offset, width)] = value
        if location == ('address', 0x3000):
            state['pointer-state'] = value if width == 8 else UNKNOWN

    def transfer(self, address, before):
        state = dict(before)
        _, name, args = self.ins[address]
        width = self.width(name)
        if name.startswith('mov') and len(args) == 2:
            value = self.source(args[0], address, before, width)
            if args[1].startswith('%'):
                self.write_reg(args[1], value, state)
            else:
                self.write_memory(self.location(args[1], address, before), width, value, state)
        elif name.startswith('lea') and len(args) == 2:
            self.write_reg(args[1], self.location(args[0], address, before), state)
        elif name.startswith('xor') and len(args) == 2 and args[0] == args[1] and reg(args[1]):
            self.write_reg(args[1], ('constant', 0), state)
        elif name.startswith(('add', 'sub')) and len(args) == 2 and reg(args[1]):
            old = self.read_reg(args[1], before)
            delta = literal(args[0]) * (-1 if name.startswith('sub') else 1) if args[0].startswith('$') else None
            if delta is not None and old[0] in ('constant', 'address'):
                value = (old[0], old[1] + delta)
            elif delta is not None and old[0] == 'private':
                value = ('private', (old[1][0], old[1][1] + delta))
            elif delta is not None and old[0] == 'timeout':
                value = old
            elif delta == 0:
                value = old
            else:
                value = unknown_like(old)
            self.write_reg(args[1], value, state)
        elif name == 'call':
            # §§1.2,6: ABI clobbers apply even if the return value is unconstrained.
            for full in CALLER_SAVED:
                state[full] = unknown_like(before.get(full, UNKNOWN))
        elif name.startswith('pop') and args and reg(args[0]):
            self.write_reg(args[0], UNKNOWN, state)
        return {k: v for k, v in state.items() if v != UNKNOWN}

    def run_dataflow(self):
        # §§1.2,6: a fixed point over reachable predecessors, excluding padding.
        work = deque()
        for address in sorted(self.entries):
            if address in self.ins:
                self.states[address] = merge(self.states.get(address), self.entry_state(address))
                work.append(address)
        while work:
            address = work.popleft()
            after = self.transfer(address, self.states[address])
            for target in self.successors[address]:
                joined = merge(self.states.get(target), after)
                if target not in self.states or joined != self.states[target]:
                    self.states[target] = joined
                    work.append(target)

    def local_storage(self, address):
        # §§3.2,6: default local object persists independently of debug/symbol removal.
        if address == 0x4000:
            return True
        for item in self.g.get('data', []) or []:
            if va(item['address']) == address and item.get('writable') and 'process-local' in item.get('storage', ''):
                return len(bytes.fromhex(item['bytes'])) >= 4
        return False

    def value_role(self, value):
        # §1.2: a register's provenance is distinct from its value and semantic role.
        if value == ('constant', 0):
            return 'WAIT_END'
        if value[0] == 'constant' and value[1] != 0 or value[0] == 'dynamic':
            return 'WAIT_START'
        return 'WAIT_UNKNOWN'

    def classify_writes(self):
        # §§1.1–1.3,1.7: enumerate physical writes, including unresolved candidates.
        for address in self.addresses:
            _, name, args = self.ins[address]
            state = self.states.get(address, {})
            if name.startswith('push'):
                if state.get('rsp', UNKNOWN)[0] == 'private':
                    self.note(address, 'unrelated', 'PROVEN_UNRELATED_WRITE')
                else:
                    self.sites[address] = dict(cls='wait', width=8, source='REGISTER',
                                               value=UNKNOWN, role='UNRESOLVED', destination=False,
                                               supported=False, excluded=False)
                continue
            writes_memory = (name.startswith(('mov', 'add', 'sub', 'xor', 'and', 'or', 'xchg')) and
                             len(args) == 2 and not args[1].startswith('%'))
            if not writes_memory:
                continue
            width = self.width(name)
            loc = self.location(args[1], address, state)
            if loc[0] == 'private':
                self.note(address, 'unrelated', 'PROVEN_UNRELATED_WRITE')
                continue
            value = self.source(args[0], address, state, width)
            source = 'IMMEDIATE' if args[0].startswith('$') else 'REGISTER'
            supported = name.startswith('mov') and (source == 'IMMEDIATE' or reg(args[0]) is not None)
            site = dict(width=width, source=source, value=value, supported=supported,
                        destination=False, role='UNRESOLVED', excluded=False)
            if loc[0] == 'address' and loc[1] < 0x3008 and loc[1] + width > 0x3000:
                site.update(cls='pointer', destination=loc == ('address', 0x3000))
                if width == 8 and site['destination']:
                    if value[0] == 'shared' and value[1][1] == 0:
                        site['role'] = 'POINTER_SET'
                    if value[0] == 'address' and self.local_storage(value[1]):
                        site['role'] = 'POINTER_RESET'
            elif loc[0] == 'shared' or (loc[0] == 'address' and
                                       loc[1] < 0x4004 and loc[1] + width > 0x4000):
                site['cls'] = 'direct-word'
                if loc[0] == 'shared':
                    base, offset = loc[1]
                    if not (offset < 4 and offset + width > 0):
                        self.note(address, 'unrelated', 'PROVEN_UNRELATED_WRITE')
                        continue
                    target = base
                else:
                    target = 0x4000
                pointer = state.get('pointer-state', UNKNOWN)
                if target is not None and pointer[0] == 'address':
                    site['destination'] = pointer[1] == target
                    site['excluded'] = pointer[1] != target
                if site['excluded']:
                    self.note(address, 'direct-word', 'OTHER_WORD_ONLY')
                elif site['destination']:
                    self.note(address, 'direct-word', 'ACTIVE_WORD')
                if width == 4 and supported:
                    site['role'] = self.value_role(value) if site['destination'] or site['excluded'] else 'UNRESOLVED'
            elif loc[0] == 'address':
                self.note(address, 'unrelated', 'PROVEN_UNRELATED_WRITE')
                continue
            else:
                site['cls'] = 'wait'
                site['destination'] = loc == WAIT
                if width == 4 and supported and site['destination']:
                    site['role'] = self.value_role(value)
            if address in self.bad_decode:
                site['role'] = 'UNRESOLVED'
            self.sites[address] = site

    def reaches(self, start, goal, forbidden=()):
        seen, work = set(), [start]
        while work:
            address = work.pop()
            if address == goal:
                return True
            if address in seen or address in forbidden:
                continue
            seen.add(address)
            work.extend(self.successors.get(address, []))
        return False

    def call_summary(self, address):
        return self.summaries.get(self.targets.get(address), {})

    def find_latches(self):
        # §1.4: connect retry dataflow, recomputation, epoll attempt, latch path, end.
        controls, registers = {}, set()
        self.latch_owners = set()
        for owner in range(len(self.g['functions'])):
            members = [a for a, s in self.sites.items() if self.owner(a) == owner]
            starts = [a for a in members if self.sites[a]['role'] == 'WAIT_START']
            ends = [a for a in members if self.sites[a]['role'] == 'WAIT_END']
            calls = [a for a in self.ins if self.owner(a) == owner and
                     '__x64_sys_epoll_wait' in self.call_summary(a).get('kernel_calls', [])]
            if not starts or not ends or not calls:
                continue
            retry = {}
            for address, (_, name, _) in self.ins.items():
                if self.owner(address) != owner or name not in ('js', 'jg'):
                    continue
                previous = self.prev(address)
                if previous is None:
                    continue
                _, test, args = self.ins[previous]
                if test != 'testq' or len(args) != 2 or args[0] != args[1] or not reg(args[0]):
                    continue
                register = reg(args[0])[0]
                if self.states.get(previous, {}).get(register, UNKNOWN)[0] != 'timeout':
                    continue
                target = self.targets.get(address)
                if target is not None and any(self.reaches(target, c) and self.reaches(c, address) for c in calls):
                    retry[name] = (address, register, target)
            if 'js' not in retry or 'jg' not in retry:
                continue
            negative, positive = retry['js'], retry['jg']
            recomputations = [a for a, (_, name, args) in self.ins.items()
                              if name == 'subq' and len(args) == 2 and reg(args[1]) and
                              reg(args[1])[0] == positive[1] and
                              self.reaches(self.next(negative[0]), a) and self.reaches(a, positive[0])]
            if negative[2] != positive[2] or not recomputations:
                continue
            if not any(self.reaches(self.next(positive[0]), end) for end in ends):
                continue
            controls[negative[0]] = ('WES1', negative[1])
            controls[positive[0]] = ('WES2', positive[1])
            registers.update((negative[1], positive[1]))
            for branch, (_, name, _) in self.ins.items():
                if self.owner(branch) != owner or name not in ('jne', 'jnz'):
                    continue
                compare = self.prev(branch)
                if compare is None:
                    continue
                _, cmn, cargs = self.ins[compare]
                if cmn != 'cmpb' or len(cargs) != 2 or cargs[0] not in ('$0', '$0x0'):
                    continue
                if self.location(cargs[1], compare, self.states.get(compare, {}))[0] != 'latch-address':
                    continue
                target = self.targets.get(branch)
                for jump, (_, jname, _) in self.ins.items():
                    if self.owner(jump) == owner and jname == 'jmp' and jump in self.targets:
                        if (target is not None and self.reaches(target, jump, calls) and
                                any(self.reaches(self.targets[jump], end, calls) for end in ends)):
                            controls[jump] = ('WES3', None)
            self.latch_owners.add(owner)
        # §7.4: this blocker concerns incompatible supported selections; an
        # unsupported register has its own site refusal under §1.4.
        if {'r15', 'rbx'} <= registers:
            self.blockers.add('LATCH_REGISTER_CONFLICT')
        selected = next(iter(registers)) if len(registers) == 1 and registers <= {'r15', 'rbx'} else None
        # §7.3(6): explicit unrelated sign/positive branches in separate functions.
        if self.latch_owners and self.g.get('requested_hooks') is not None:
            for address, (_, name, _) in self.ins.items():
                if name in ('js', 'jg') and self.owner(address) not in self.latch_owners:
                    self.note(address, 'unrelated', 'NOT_LATCH_CONTROL')
        return controls, selected

    def syscall_routes(self, summary):
        # §1.5: syscall alternatives determine required hook families.
        routes = set()
        for call in summary.get('kernel_calls', []):
            if call == '__x64_sys_epoll_wait':
                routes.add('epoll')
            elif call in ('__x64_sys_pread64', '__x64_sys_preadv'):
                routes.add('pread')
            elif call in ('__x64_sys_pwrite64', '__x64_sys_pwritev'):
                routes.add('pwrite')
            elif call == '__x64_sys_io_uring_enter':
                routes.add('uring')
        return routes

    def coverage(self):
        # §1.5: build connected start/end families, then choose one mode per family.
        if 'requested_hooks' not in self.g or self.g['requested_hooks'] is None:
            return {}
        hooks = set(self.g['requested_hooks'])
        links, evidence = {}, []
        for start, site in self.sites.items():
            if site['excluded'] or site['role'] != 'WAIT_START':
                continue
            queue = deque((n, frozenset(), False, False) for n in self.successors[start])
            seen = set()
            while queue:
                address, routes, no_syscall_return, point = queue.popleft()
                key = (address, routes, no_syscall_return, point)
                if key in seen:
                    continue
                seen.add(key)
                if address in self.sites and not self.sites[address]['excluded']:
                    if self.sites[address]['role'] == 'WAIT_END':
                        links.setdefault(start, set()).add(address)
                        links.setdefault(address, set()).add(start)
                        evidence.append((start, address, routes, no_syscall_return, point))
                    continue
                if address in self.latches and self.latches[address][0] == 'WES3':
                    point = True
                if self.ins[address][1] == 'call':
                    summary = self.call_summary(address)
                    call_routes = self.syscall_routes(summary)
                    routes = routes | call_routes
                    if not call_routes or 'without any syscall' in summary.get('path', ''):
                        no_syscall_return = True
                for target in self.successors[address]:
                    queue.append((target, frozenset(routes), no_syscall_return, point))
        remaining, result = set(links), {}
        while remaining:
            family, work = set(), [min(remaining)]
            while work:
                address = work.pop()
                if address not in family:
                    family.add(address)
                    work.extend(links.get(address, []))
            remaining -= family
            causes, required = set(), {a: set() for a in family}
            paths = [p for p in evidence if p[0] in family]
            latch_family = any('epoll' in p[2] for p in paths)
            for start, end, routes, uncovered, point in paths:
                if routes - hooks:
                    causes.add('KERNEL_HOOKS_MISSING')
                if uncovered or (not routes and not (point and latch_family)):
                    causes.add('KERNEL_NORMAL_PATH_UNCOVERED')
                if routes & {'pread', 'pwrite', 'uring'}:
                    value = self.sites[start]['value']
                    if value[0] != 'constant' or value[1] >> 24 != 0x0a:
                        causes.add('KERNEL_EVENT_CLASS_UNSUPPORTED')
                if latch_family:
                    owner = self.owner(start)
                    roles = {role for a, (role, _) in self.latches.items() if self.owner(a) == owner}
                    if roles != {'WES1', 'WES2', 'WES3'} or self.latch_register is None:
                        causes.add('KERNEL_LATCH_CONTROLS_UNPROVEN')
                    routes = routes | {'epoll', 'latch'}
                required[start].update(routes)
                required[end].update(routes)
            if causes:
                for address in family:
                    for cause in causes:
                        self.note(address, 'route', cause)
            else:
                for address in family:
                    result[address] = (required[address], 'LATCH_PATHS' if latch_family else 'IO_PATHS')
        return result

    def emulated(self, address):
        # §2.1: frozen byte-sensitive emulation classes, not mnemonic resemblance.
        data = self.ins[address][0]
        return (data == b'\x90' or
                len(data) == 1 and 0x50 <= data[0] <= 0x57 or
                len(data) == 2 and data[0] == 0x41 and 0x50 <= data[1] <= 0x57 or
                len(data) == 5 and data[0] in (0xe8, 0xe9) or
                len(data) == 2 and (data[0] == 0xeb or 0x70 <= data[0] <= 0x7f) or
                len(data) == 6 and data[0] == 0x0f and 0x80 <= data[1] <= 0x8f)

    def after_allowed(self, store, candidate):
        # §§2.1–2.2: boundaries, independent entries and inventory barriers.
        return (candidate in self.ins and self.fragment(candidate) == self.fragment(store) and
                candidate not in self.independent and candidate not in self.bad_decode and
                not (self.census.barrier(candidate) if self.census else
                     candidate in self.sites and not self.sites[candidate]['excluded']) and
                not self.trap(candidate))

    def placement(self, store):
        # §2: ordered same-block emulation, immediate-next fallback, on-store.
        if self.owner(store) not in self.unresolved_owners:
            candidate = self.next(store)
            while self.after_allowed(store, candidate):
                if self.emulated(candidate):
                    return candidate, 'emulated'
                if self.boundary(candidate):
                    break
                candidate = self.next(candidate)
            candidate = self.next(store)
            if self.after_allowed(store, candidate):
                return candidate, 'singlestep'
        return store, 'atstore'

    def pointer_continuation_safe(self, store):
        # §1.3: completed assignment observed at the immediately following instruction.
        continuation = self.next(store)
        return (self.owner(store) not in self.unresolved_owners and
                self.after_allowed(store, continuation))

    def hrow(self, site, probe, kind, value=None):
        # §§4.2–4.3: canonical hexadecimal fields and exact executable binding.
        text = 'H ' + hx(site) + ' ' + hx(probe) + ' ' + kind
        if kind == 'atstore':
            text += ' ' + hx(value)
        return text + ' B ' + self.binding(probe)

    def emit_rows(self):
        for address, site in sorted(self.sites.items()):
            cls = site['cls']
            self.note(address, 'role', site['role'])
            self.note(address, 'source', site['source'])
            if site['excluded']:
                continue
            reasons = set()
            if address in self.bad_decode:
                reasons.add('DECODE_CONFLICT')
            if cls == 'pointer':
                # §§1.3,4.3: applicability first, then ordered primary refusal.
                if site['role'] not in ('POINTER_SET', 'POINTER_RESET'):
                    reasons.add('POINTER_VALUE_UNPROVEN')
                if site['width'] != 8:
                    reasons.add('UNSUPPORTED_POINTER_WIDTH')
                data, name, args = self.ins[address]
                source_reg = reg(args[0]) if args else None
                if not name.startswith('mov') or source_reg is None or len(data) > 8:
                    reasons.add('UNSUPPORTED_POINTER_INSTRUCTION')
                extractor = {'rdi': 'di', 'rax': 'ax', 'rcx': 'cx', 'rsi': 'si', 'rdx': 'dx'}
                if source_reg and source_reg[0] not in extractor:
                    reasons.add('UNSUPPORTED_POINTER_REGISTER')
                if not self.pointer_continuation_safe(address):
                    reasons.add('UNSAFE_POINTER_CONTINUATION')
                if not reasons:
                    self.rows[address] = 'P {} {} {} {} {}'.format(
                        hx(address), len(data), data.hex(), extractor[source_reg[0]],
                        int(site['role'] == 'POINTER_RESET'))
            else:
                # §§1.2,1.7: unsupported width/instruction does not invent VALUE_UNPROVEN.
                direct_unknown = cls == 'direct-word' and not site['destination']
                if direct_unknown:
                    # §1.7: overlap/designation gates ordinary support/value refusals.
                    reasons.add('DIRECT_WRITER_UNPROVEN' if site.get('overlap', True)
                                else 'DIRECT_OVERLAP_UNPROVEN')
                elif not site['destination']:
                    reasons.add('DIRECT_WRITER_UNPROVEN' if cls == 'direct-word' else 'DESTINATION_UNPROVEN')
                if not direct_unknown and site['width'] != 4 and not site.get('bulk'):
                    reasons.add('UNSUPPORTED_WAIT_WIDTH')
                if not direct_unknown and not site['supported']:
                    reasons.add('UNSUPPORTED_WAIT_INSTRUCTION')
                if not direct_unknown and site['width'] == 4 and site['supported'] and self.value_role(site['value']) == 'WAIT_UNKNOWN':
                    reasons.add('VALUE_UNPROVEN')
                if address in self.kernel:
                    # §§1.5,4.3: unused on-store extraction is not an applicable defect.
                    routes, reason = self.kernel[address]
                    order = ('epoll', 'latch', 'pread', 'pwrite', 'uring')
                    if not reasons:
                        self.rows[address] = 'C {} {} {}'.format(
                            hx(address), '+'.join(r for r in order if r in routes), reason)
                else:
                    probe, kind = self.placement(address)
                    if not direct_unknown and kind == 'atstore' and site['source'] == 'REGISTER' and site['width'] == 4 and site['supported']:
                        reasons.add('UNSUPPORTED_ONSTORE_REGISTER')
                    if not reasons:
                        self.rows[address] = self.hrow(address, probe, kind, site['value'][1])
                        if kind == 'atstore':
                            self.note(address, 'execution', 'STORE_AUTHENTICITY_REQUIRED')
            if reasons:
                ordered = [r for r in REASONS[cls] if r in reasons]
                self.rows[address] = 'R {} {} {}'.format(hx(address), cls, ordered[0])
                for reason in ordered:
                    self.note(address, cls, reason)
                self.blockers.add('REQUIRED_SITE_REFUSED')
        # §1.4: latch controls are branch probes, additional to family store rows.
        for address, (role, register) in self.latches.items():
            self.note(address, 'role', role if address not in self.bad_decode else 'UNRESOLVED')
            self.note(address, 'source', 'NOT_APPLICABLE')
            reasons = []
            if address in self.bad_decode:
                reasons.append('DECODE_CONFLICT')
            if register is not None and register not in ('r15', 'rbx'):
                reasons.append('UNSUPPORTED_LATCH_REGISTER')
            if reasons:
                self.rows[address] = 'R {} latch {}'.format(hx(address), reasons[0])
                for reason in reasons:
                    self.note(address, 'latch', reason)
                self.blockers.add('REQUIRED_SITE_REFUSED')
            else:
                self.rows[address] = self.hrow(address, address, role.lower())
        # §§1.3,7.3: helper calls are relationships, not assignment probes.
        pointer_owners = {self.owner(a) for a, s in self.sites.items() if s['cls'] == 'pointer'}
        for address, (_, name, _) in self.ins.items():
            if name != 'call':
                continue
            target = self.targets.get(address)
            if target in self.ins and self.owner(target) in pointer_owners:
                self.note(address, 'call', 'POINTER_HELPER_CALL')
            if self.census:
                continue
            summary = self.call_summary(address)
            known = target in self.ins or summary.get('wait_word_writes') is False or bool(summary.get('kernel_calls'))
            if summary.get('wait_effects') == 'unknown' or not known:
                self.note(address, 'call', 'WAIT_EFFECTS_UNPROVEN')

    def segment(self, address, size, file_backed):
        # §3.2: validate an entire range, not just its first address.
        for segment in (self.g.get('elf') or {}).get('segments', []) or []:
            start = va(segment['vaddr'])
            extent = va(segment['filesz' if file_backed else 'memsz'])
            if start <= address and address + size <= start + extent:
                return segment
        return None

    def file_offset(self, address, size):
        segment = self.segment(address, size, True)
        return hx(va(segment['offset']) + address - va(segment['vaddr'])) if segment else None

    def storage_kind(self, address):
        if address is None:
            return 'unknown'
        if not (self.g.get('elf') or {}).get('segments'):
            return 'unknown'
        if self.segment(address, 4, True):
            return 'file'
        if self.segment(address, 4, False):
            return 'zero-fill'
        return 'unmapped'

    def initializer_identities(self, image, segments):
        # §§3.2,6: no image default; bytes alone have no initializer interpretation.
        available = all(0x3000 + i in self.memory for i in range(8))
        backed = not segments or self.segment(0x3000, 8, True) is not None
        if not available or not backed:
            return set(), False
        records = [r for r in self.g.get('relocations', []) or []
                   if va(r['offset']) == 0x3000]
        if image == 'ET_EXEC' and not records:
            # §3.2: fixed-image raw interpretation is unavailable with any record at P.
            raw = bytes(self.memory[0x3000 + i] for i in range(8))
            return {int.from_bytes(raw, 'little')}, False
        if image == 'ET_DYN' and records and all(
                r['type'] == 'R_X86_64_RELATIVE' and r.get('addend') is not None
                for r in records):
            # §3.2: explicit addends replace raw bytes; mixed types invalidate all records.
            # Different supported addends remain conflicting usable identities.
            return {va(r['addend']) for r in records}, True
        return set(), False

    def referenced_code_ranges(self):
        # §3.2: all listed instructions count, including unselected/unreachable sites.
        ranges = {(a, len(data)) for a, (data, _, _) in self.ins.items()}
        for row in self.rows.values():
            fields = row.split()
            if fields[0] in ('H', 'O'):
                # §§3.2,7.4: emitted eight-byte bindings extend mapping/check scope.
                ranges.add((va(fields[2]), 8))
            elif fields[0] == 'P':
                assignment = va(fields[1])
                continuation = self.next(assignment)
                ranges.add((assignment, len(self.ins[assignment][0])))
                ranges.add((continuation, len(self.ins[continuation][0])))
        supplied = self.g.get('binding_input')
        if supplied:
            ranges.add((va(supplied['probe']), 8))
        return ranges

    def binding_ranges(self):
        # §7.4: only H/O rows have eight-byte bindings; P uses its exact recipe ranges.
        ranges = {(va(row.split()[2]), 8) for row in self.rows.values()
                  if row.split()[0] in ('H', 'O')}
        supplied = self.g.get('binding_input')
        if supplied:
            ranges.add((va(supplied['probe']), 8))
        return ranges

    def header_facts(self):
        # §§3.1–3.2,7.2–7.5: independently derive identities, local word and mappings.
        identity = self.g.get('identity') or {}
        executable = identity.get('executable_build_id')
        table_id = identity.get('table_build_id')
        debug_id = identity.get('debug_build_id')
        debug = self.g.get('debug')
        checks = set(self.g.get('requested_checks', []))
        requested = self.g.get('requested_header', []) or []
        if 'identity' in checks and executable is None:
            self.blockers.add('EXECUTABLE_ID_UNPROVEN')
        for supplied, conflict, blocker in [
            (table_id, 'TABLE_EXECUTABLE_ID_MISMATCH', 'TABLE_ID_MISMATCH'),
            (debug_id, 'DEBUG_EXECUTABLE_ID_MISMATCH', 'DEBUG_ID_MISMATCH'),
        ]:
            if supplied is not None and executable is not None and supplied != executable:
                self.conflicts.add(conflict)
                self.blockers.add(blocker)
        status = (debug or {}).get('status')
        if debug_id is not None and executable is not None and status in ('matching', 'mismatching'):
            if (status == 'matching') != (debug_id == executable):
                self.conflicts.add('DEBUG_STATUS_ID_CONFLICT')
        if debug is None and debug_id is not None:
            self.conflicts.add('DEBUG_STATUS_PRESENCE_CONFLICT')
        # §3.1: explicit identities decide usability even if descriptive status disagrees.
        if executable is not None and debug_id is not None:
            usable_debug = debug is not None and debug_id == executable
        else:
            usable_debug = debug is not None and status != 'mismatching'
        if 'debug-coverage' in checks:
            if debug is None:
                self.blockers.add('DEBUG_MISSING')
            elif usable_debug:
                instances = debug.get('inline_instances', [])
                for address, site in self.sites.items():
                    if site['excluded']:
                        continue
                    matching = any(any(va(lo) <= address < va(hi) for lo, hi in instance.get('ranges', []))
                                   for instance in instances)
                    if not matching:
                        self.blockers.add('SOURCE_ORIGIN_UNRECONCILED')
        elf = self.g.get('elf') or {}
        image = elf.get('type')
        segments = elf.get('segments', []) or []
        symbol = self.g.get('local_word_symbol', '4000')
        if isinstance(symbol, dict):
            # §6: the address-only object and hexadecimal string are the closed shapes.
            if set(symbol) != {'address'} or not isinstance(symbol['address'], str):
                raise ValueError('invalid local_word_symbol object')
            symbol = symbol['address']
        if symbol is not None and (not isinstance(symbol, str) or
                                   re.fullmatch(r'[0-9a-fA-F]+', symbol) is None):
            raise ValueError('invalid local_word_symbol address')
        symbol = va(symbol) if symbol is not None else None
        resets = {s['value'][1] for s in self.sites.values() if s['role'] == 'POINTER_RESET'}
        initializers, relocated = self.initializer_identities(image, segments)
        initializer = next(iter(initializers)) if len(initializers) == 1 else None
        initializer_backed = not segments or self.segment(0x3000, 8, True) is not None
        # §3.2: candidate precedence is symbol, proven local reset, usable local initializer.
        if symbol is not None:
            candidate = symbol
        elif len(resets) == 1:
            candidate = next(iter(resets))
        elif len(resets) > 1:
            candidate = None
        elif initializer is not None and self.local_storage(initializer):
            candidate = initializer
        else:
            candidate = None
        storage = candidate is not None and self.local_storage(candidate)
        storage_kind = self.storage_kind(candidate)
        evidence = []
        if symbol is not None:
            evidence.append('SYMBOL')
        if initializers:
            evidence.append('INITIALIZER')
        if relocated:
            evidence.append('RELOCATION')
        if resets:
            evidence.append('RESET')
        if storage and storage_kind != 'unmapped':
            evidence.append('STORAGE')
        identities = resets | initializers
        if symbol is not None:
            identities.add(symbol)
        # §§3.2,7.2: unmapped contradicts storage; unknown mapping does not erase
        # independently supplied synthetic local-object evidence.
        local_conflict = len(identities) > 1 or candidate is not None and storage_kind == 'unmapped'
        established = (candidate is not None and (symbol is not None or
                       initializer == candidate and candidate in resets and storage))
        local_status = 'conflicting' if local_conflict else 'established' if established else 'unproven'
        if local_conflict:
            self.conflicts.add('LOCAL_WORD_EVIDENCE_CONFLICT')
        if 'local-word' in checks and local_status != 'established':
            self.blockers.add('LOCAL_WORD_CONFLICT' if local_conflict else 'LOCAL_WORD_UNPROVEN')
        # §3.2: a single code delta must also select the correct image model.
        deltas, all_code_backed = set(), True
        for address, size in self.referenced_code_ranges():
            segment = self.segment(address, size, True)
            if segment:
                deltas.add(va(segment['vaddr']) - va(segment['offset']))
            else:
                all_code_backed = False
        binding_input = self.g.get('binding_input') or {}
        if binding_input:
            probe = va(binding_input['probe'])
            if binding_input.get('bytes') != self.binding(probe):
                self.conflicts.add('BINDING_BYTES_CONFLICT')
                self.blockers.add('BINDING_MISMATCH')
        load, load_status = None, 'unproven'
        impossible = len(deltas) > 1 or (image == 'ET_DYN' and any(d != 0 for d in deltas)) or (
            image == 'ET_EXEC' and 0 in deltas)
        if impossible:
            load_status = 'unrepresentable'
        elif image == 'ET_DYN':
            load = 0
            load_status = 'established' if segments and all_code_backed else 'image-only'
        elif image == 'ET_EXEC' and segments and all_code_backed and len(deltas) == 1:
            # §§3.2,7.2: a partial fixed-image mapping cannot expose a load value.
            load = next(iter(deltas))
            load_status = 'established'
        supplied_load = va(elf['table_load']) if elf.get('table_load') is not None else None
        if supplied_load is not None:
            if any(d != supplied_load for d in deltas):
                self.conflicts.add('LOAD_OFFSET_CONFLICT')
                self.blockers.add('LOAD_OFFSET_MISMATCH')
            if image == 'ET_DYN' and supplied_load != 0 or image == 'ET_EXEC' and supplied_load == 0:
                self.conflicts.add('LOAD_IMAGE_CONFLICT')
                self.blockers.add('LOAD_IMAGE_MISMATCH')
        if 'mapping' in checks:
            if impossible:
                self.blockers.add('CODE_MAPPING_UNREPRESENTABLE')
            elif not segments or image is None:
                self.blockers.add('CODE_MAPPING_UNPROVEN')
            if segments and not all_code_backed:
                self.blockers.add('FILE_RANGE_UNBACKED')
            if segments and not initializer_backed:
                self.blockers.add('FILE_RANGE_UNBACKED')
        if 'binding' in checks and segments and any(
                not self.segment(address, size, True) for address, size in self.binding_ranges()):
            self.blockers.add('FILE_RANGE_UNBACKED')
        # §7.4: frozen production hook families; absent hooks impose no whole-table gate.
        hooks = self.g.get('requested_hooks')
        if hooks is not None and tuple(h for h in HOOKS if h in hooks) not in (
                (), ('epoll', 'pread'), ('epoll', 'pread', 'pwrite'), HOOKS):
            self.blockers.add('HOOK_SET_UNREPRESENTABLE')
        if hooks is not None and any(h not in HOOKS for h in hooks):
            self.blockers.add('HOOK_SET_UNREPRESENTABLE')
        bias = va(elf['runtime_bias']) if elf.get('runtime_bias') is not None else None
        def runtime(address):
            if address is None:
                return None
            if image == 'ET_EXEC':
                return hx(address)
            if image == 'ET_DYN' and bias is not None:
                return hx(address + bias)
            return None
        pointer_proven = any(self.location(args[0], address, self.states.get(address, {})) == ('address', 0x3000)
                             for address, (_, name, args) in self.ins.items()
                             if name.startswith(('mov', 'lea')) and args and not args[0].startswith(('$', '%')))
        pointer_proven = pointer_proven or any(s['cls'] == 'pointer' for s in self.sites.values())
        facts = {
            'build_id': executable,
            'pointer_variable': '3000' if pointer_proven else None,
            'local_word': {'candidate': hx(candidate) if candidate is not None else None,
                           'status': local_status, 'evidence': evidence},
            'load': {'value': hx(load) if load is not None else None, 'status': load_status},
            'latch': self.latch_register,
            'hooks': [h for h in HOOKS if h in hooks] if hooks is not None else None,
            'runtime_pointer': runtime(0x3000) if pointer_proven else None,
            'runtime_local_word': runtime(candidate),
            'probe_file_offset': self.file_offset(va(binding_input['probe']), 8) if binding_input else None,
            'pointer_file_offset': self.file_offset(0x3000, 8),
            'local_word_storage': storage_kind,
        }
        return {key: facts[key] for key in requested} if requested else None

    def result(self):
        self.emit_rows()
        header = self.header_facts()
        census = self.census.projection() if self.census else None
        # §§7.4–7.5: conflicts already explained by a specific blocker or R need no generic one.
        explained = {
            'INTERIOR_INSTRUCTION_TARGET': 'REQUIRED_SITE_REFUSED',
            'ENCODED_TARGET_MISMATCH': 'REQUIRED_SITE_REFUSED',
            'INSTRUCTION_ENCODING_MISMATCH': 'REQUIRED_SITE_REFUSED',
            'FUNCTION_RANGE_CONFLICT': 'REQUIRED_SITE_REFUSED',
            'LOCAL_WORD_EVIDENCE_CONFLICT': 'LOCAL_WORD_CONFLICT',
            'TABLE_EXECUTABLE_ID_MISMATCH': 'TABLE_ID_MISMATCH',
            'DEBUG_EXECUTABLE_ID_MISMATCH': 'DEBUG_ID_MISMATCH',
            'BINDING_BYTES_CONFLICT': 'BINDING_MISMATCH',
            'LOAD_OFFSET_CONFLICT': 'LOAD_OFFSET_MISMATCH',
            'LOAD_IMAGE_CONFLICT': 'LOAD_IMAGE_MISMATCH',
        }
        for conflict in self.conflicts:
            if explained.get(conflict) not in self.blockers:
                self.blockers.add('INPUT_INCONSISTENT')
        # §§7.1,7.6: closed six-key projection and mandatory numeric/ASCII ordering.
        result = {
            'rows': [self.rows[a] for a in sorted(self.rows)],
            'header': header,
            'sidecar': [{'site': hx(a), 'class': cls, 'reason': reason}
                        for a, cls, reason in sorted(self.sidecar)],
            'blockers': sorted(self.blockers),
            'input_conflicts': sorted(self.conflicts),
            'ambiguous': False,
        }
        if self.census:
            result['census'] = census
        return result


def evaluate_scenario(path):
    base = json.loads(path.read_text(), object_pairs_hook=json_object,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError('invalid JSON constant')))
    # PREMISES §1: validate both supplied base evidence and each patched graph.
    validate_graph(base)
    # §§6,7.1: every named variant starts again from the same defaulted graph.
    variants = base.get('variants')
    evaluations = {}
    for variant in variants if variants else [{'name': 'base', 'changes': {}}]:
        record(variant, 'name changes')
        name = variant['name']
        string(name)
        if name in evaluations:
            raise ValueError('duplicate evaluation identity: ' + name)
        graph = changed_graph(base, variant['changes'])
        validate_graph(graph)
        if 'watchpoint' in graph.get('requested_checks', []):
            raise ValueError('UNSUPPORTED_ASSESSMENT: requested RUNTIME (watchpoint) verdict is deferred')
        evaluations[name] = Evaluation(graph).result()
    return base['id'], evaluations


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--scenario', type=Path)
    group.add_argument('--all', type=Path, dest='all_scenarios')
    args = parser.parse_args()
    try:
        if args.scenario:
            _, evaluations = evaluate_scenario(args.scenario)
            print(json.dumps(evaluations, sort_keys=True, indent=2))
        else:
            # TASK.md: filename order, results/<id>.json; no scenario identity decisions.
            results = Path('results')
            results.mkdir(exist_ok=True)
            for path in sorted(args.all_scenarios.glob('*.json')):
                scenario_id, evaluations = evaluate_scenario(path)
                (results / (scenario_id + '.json')).write_text(
                    json.dumps(evaluations, sort_keys=True, indent=2) + '\n')
    except Ambiguity as error:
        print(str(error), file=sys.stderr)
        return 3
    except (ValueError, KeyError, TypeError, IndexError, StopIteration) as error:
        print('ERROR: ' + str(error), file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
