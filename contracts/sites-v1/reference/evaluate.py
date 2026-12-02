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
from collections import deque


# §§4.2–4.3: closed vocabularies and ordered refusal precedence.
HOOKS = ('epoll', 'pread', 'pwrite', 'uring')
REASONS = {
    'wait': ['DECODE_CONFLICT', 'DESTINATION_UNPROVEN', 'UNSUPPORTED_WAIT_WIDTH',
             'UNSUPPORTED_WAIT_INSTRUCTION', 'VALUE_UNPROVEN', 'UNSUPPORTED_ONSTORE_REGISTER'],
    'pointer': ['DECODE_CONFLICT', 'POINTER_VALUE_UNPROVEN', 'UNSUPPORTED_POINTER_WIDTH',
                'UNSUPPORTED_POINTER_INSTRUCTION', 'UNSUPPORTED_POINTER_REGISTER',
                'UNSAFE_POINTER_CONTINUATION'],
    'direct-word': ['DECODE_CONFLICT', 'DIRECT_WRITER_UNPROVEN', 'UNSUPPORTED_WAIT_WIDTH',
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
    for path, value in changes.items():
        parts = path.split('.')
        obj = g
        for i, part in enumerate(parts[:-1]):
            if i == 1 and parts[0] == 'instructions':
                obj = next(ins for ins in obj if va(ins[0]) == va(part))
            else:
                obj = obj[int(part)] if isinstance(obj, list) else obj[part]
        key = parts[-1]
        if len(parts) == 2 and parts[0] == 'instructions':
            index = next(i for i, ins in enumerate(obj) if va(ins[0]) == va(key))
            obj[index] = copy.deepcopy(value)
        elif isinstance(obj, list):
            obj[int(key)] = copy.deepcopy(value)
        else:
            obj[key] = copy.deepcopy(value)
    return g


class Ambiguity(Exception):
    """TASK.md: do not choose between contract-permitted requested outcomes."""
    def __init__(self, sentences, first, second):
        super().__init__('AMBIGUOUS: ' + json.dumps(sentences) +
                         '\nReading 1: ' + first + '\nReading 2: ' + second)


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
                not (candidate in self.sites and not self.sites[candidate]['excluded']) and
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
                if not site['destination']:
                    reasons.add('DIRECT_WRITER_UNPROVEN' if cls == 'direct-word' else 'DESTINATION_UNPROVEN')
                if site['width'] != 4:
                    reasons.add('UNSUPPORTED_WAIT_WIDTH')
                if not site['supported']:
                    reasons.add('UNSUPPORTED_WAIT_INSTRUCTION')
                if site['width'] == 4 and site['supported'] and self.value_role(site['value']) == 'WAIT_UNKNOWN':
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
                    if kind == 'atstore' and site['source'] == 'REGISTER' and site['width'] == 4 and site['supported']:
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
        return {
            'rows': [self.rows[a] for a in sorted(self.rows)],
            'header': header,
            'sidecar': [{'site': hx(a), 'class': cls, 'reason': reason}
                        for a, cls, reason in sorted(self.sidecar)],
            'blockers': sorted(self.blockers),
            'input_conflicts': sorted(self.conflicts),
            'ambiguous': False,
        }


def evaluate_scenario(path):
    base = json.loads(path.read_text())
    # §§6,7.1: every named variant starts again from the same defaulted graph.
    variants = base.get('variants')
    evaluations = {}
    for variant in variants if variants else [{'name': 'base', 'changes': {}}]:
        name = variant['name']
        if name in evaluations:
            raise ValueError('duplicate evaluation identity: ' + name)
        graph = changed_graph(base, variant['changes'])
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
    return 0


if __name__ == '__main__':
    sys.exit(main())
