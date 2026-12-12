#!/usr/bin/env python3
"""P8 writer: independent encoding, operation traces, faults, executable edits.

All scratch and executable copies live in TemporaryDirectory outside the tree.
Exit 0 satisfied, 1 contract assertion/survivor, 2 build/crash/infrastructure.
No Linux/BPF action occurs in this Mac qualification entry point.
"""
import argparse
import concurrent.futures
import copy
import hashlib
import functools
import importlib.util
import inspect
import json
import math
import os
from pathlib import Path
import shlex
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import zlib

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tests/pipeline_p8'))
import cases
import mutants
import loader_checks


class Infrastructure(RuntimeError):
    pass


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def build(directory, source=None):
    directory.mkdir(parents=True, exist_ok=True)
    code = source if source is not None else (ROOT/'src/pure_capture_checkpoint.c').read_text()
    (directory/'writer.c').write_text(code)
    compiler = shlex.split(os.environ.get('CC', 'clang'))
    flags = ['-std=c11', '-O1', '-g', '-Wall', '-Wextra', '-Werror', '-pedantic', '-DPGWT_CP_TEST']+shlex.split(os.environ.get('CFLAGS', ''))
    command = compiler+flags+['-I'+str(ROOT/'src'), str(ROOT/'tests/pipeline_p8/driver.c'), str(directory/'writer.c'), '-o', str(directory/'driver')]
    proc = subprocess.run(command, capture_output=True, text=True, timeout=90)
    if proc.returncode or proc.stderr:
        raise Infrastructure('BUILD_ERROR (not a kill): '+shlex.join(command)+'\n'+proc.stdout+proc.stderr)
    return directory/'driver'


def run(binary, inputs, ref, directory):
    directory.mkdir(parents=True, exist_ok=True)
    wire = b''.join(cases.request(c, ref) for c in inputs)
    proc = subprocess.run([str(binary), str(directory)], input=wire, capture_output=True, timeout=240)
    if proc.returncode or proc.stderr:
        raise Infrastructure(f'CRASH/PROTOCOL exit={proc.returncode} (not a kill): '+proc.stderr.decode(errors='replace'))
    try:
        answers = [json.loads(line) for line in proc.stdout.splitlines()]
    except (ValueError, UnicodeError) as error:
        raise Infrastructure('MALFORMED_OUTPUT') from error
    if len(answers)!=len(inputs):
        raise Infrastructure('response count')
    for answer in answers:
        if set(answer)!={'trace','request','open','exec','file','used','peak','allocations','receipts','syncs','write_calls','short_writes','bytes','close','counters'}:
            raise Infrastructure('response schema')
        require(answer['used']==0 and answer['close']==0, 'cleanup/accounting')
        answer['raw'] = Path(answer['file']).read_bytes()
        require(len(answer['raw'])==answer['bytes'], 'output length')
    return answers


def units(raw):
    if len(raw)<24:
        return []
    at = int.from_bytes(raw[12:16], 'little')
    result = []
    while at+44<=len(raw):
        length = int.from_bytes(raw[at:at+4], 'little')
        if length<44 or at+length>len(raw):
            break
        result.append((at, raw[at+4], raw[at+40:at+length-4]))
        at += length
    return result


def trace_check(answer, expected, raw_mode=False):
    trace = answer['trace']
    if any(e[0]=='attach.begin' for e in trace):
        # Loader traces include EVERY syscall from the actual callbacks. Check
        # the narrow audit window first so an incidental synchronizing lookup
        # is killed at attribution, rather than a byte or generic order check.
        start=None
        recording=False
        for i,e in enumerate(trace):
            if e[0]=='quiescence.begin':
                start=i
            elif e[0]=='quiescence.end':
                require(start is not None,'quiescence trace start')
                part=trace[start+1:i]
                if e[1]:
                    require(not part,'negative-omits-quiescence: post-W syscall in negative arm')
                else:
                    reads=[j for j,v in enumerate(part) if v[0]=='audit.read']
                    require(len(reads)==2,'audit-update-only: expected two audit reads')
                    require([v[0] for v in part[reads[0]+1:reads[1]]]==['outer.update'],
                            'audit-update-only: syscall other than the one outer update')
                start=None
        for e in trace:
            if e[0]=='attach.end':
                recording=True
            elif e[0]=='final.stop':
                recording=False
            require(not (recording and e[0]=='outer.lookup'),
                    'no-outer-lookup-recording: outer lookup between attach and final stop')
        require(start is None,'quiescence trace end')
        return
    # Each attempt is delimited by real CLOCK W acquisition and action return.
    start = 0
    directory_ok = False
    last_sync_ok = False
    current_frame = None
    frame_errors = False
    write_requested = 0
    actual_checkpoints = {at: (kind, p, at+len(p)+44)
                          for at, kind, p in units(answer['raw']) if kind in (2, 3)}
    for i, e in enumerate(trace):
        if e[0]=='frame' and e[1] in (2, 3):
            current_frame = (e[1], e[2])
            frame_errors = False
            last_sync_ok = False
        if e[0]=='write.begin':
            write_requested = e[1]
        if current_frame is not None:
            if e[0]=='write.end' and (e[3]!=0 or e[1]<write_requested):
                frame_errors = True
            if e[0]=='op.end' and e[3]!=0:
                frame_errors = True
        if e[0]=='op.end' and e[1]==6 and e[3]==0:
            directory_ok = True
        if e[0]=='op.end' and e[1]==5:
            last_sync_ok = e[3]==0
        if e[0]=='synced':
            require(last_sync_ok, 'publish-after-successful-sync')
            require(directory_ok, 'directory-before-publish')
            require(current_frame is not None and current_frame[0]==2,
                    'publication-clean-frame: receipt must name CLEAN in this attempt')
            cp = actual_checkpoints.get(current_frame[1])
            require(cp is not None and cp[0]==2 and
                    int.from_bytes(cp[1][0:8], 'little')==e[1] and
                    int.from_bytes(cp[1][8:16], 'little')==e[2] and
                    i+1<len(trace) and trace[i+1]==['synced.range', current_frame[1], cp[2], 0],
                    'publication-same-attempt: receipt identity/range')
            require(not frame_errors,
                    'publication-no-errors: write/flush/operation error since checkpoint frame')
        if e[0]=='action.end':
            if e[1]==2 and not raw_mode:
                part = trace[start:i]
                frames = [j for j, v in enumerate(part) if v[0]=='frame' and v[1] in (2, 3)]
                require(len(frames)==1, 'attempt-represented')
                cp = frames[0]
                syncs = [j for j, v in enumerate(part) if v[0]=='op.begin' and v[1]==5]
                require(len(syncs)==1 and syncs[0]>cp, 'one-sync: file sync before checkpoint or wrong count')
                wreads = [j for j, v in enumerate(part) if v[0]=='sample.begin' and v[1]==0 and v[2]==0]
                barriers = [j for j, v in enumerate(part) if v[0]=='op.begin' and v[1]==0]
                require(len(wreads)==1 and (not barriers or wreads[0]<barriers[0]), 'W-before-barrier')
                before = [v for v in part if v[0]=='sample.end' and v[1]==1]
                if before and before[0][2]!=2**64-1:
                    require(len(barriers)==1, 'barrier missing')
                locks = [v for v in part if v[0]=='op.end' and v[1]==1]
                unlocks = [j for j, v in enumerate(part) if v[0]=='op.end' and v[1]==3]
                if locks and locks[0][3]==0:
                    require(unlocks and unlocks[0]<cp, 'release-before-checkpoint')
                    waits = [v for v in part if v[0]=='op.begin' and v[1]==2]
                    require(len(waits)==1, 'dependencies: copied writes not waited')
                    waits_done = [v for v in part if v[0]=='op.end' and v[1]==2]
                    if waits_done[0][3]==0:
                        require(any(v[0]=='drain.end' for v in part), 'BUSY target drain missing')
                require(part[syncs[0]][2]==0, 'release-before-sync')
                require(all(j>syncs[0] for j, v in enumerate(part) if v[0]=='synced'), 'publish-after-sync')
                require(not any(v[0]=='sample.begin' and v[1]==2 and (v[2]&0xffffffff) in (5,6) for v in part), 'ordinary-assignment-predicate')
            start = i+1
            current_frame = None
            last_sync_ok = False
    expected_frames = [kind for _, kind, _ in units(expected)]
    actual_frames = [e[1] for e in trace if e[0]=='frame']
    require(actual_frames==expected_frames, 'frame-order/classes: '+str((actual_frames, expected_frames)))
    expected_classes = [p[92] for _, kind, p in units(expected) if kind in (2, 3)]
    actual_classes = [e[1] for e in trace if e[0]=='checkpoint.class']
    require(actual_classes==expected_classes, 'evidence-class: '+str((actual_classes, expected_classes)))
    closes = [e for e in trace if e[0]=='op.end' and e[1]==7]
    finals = [e for e in trace if e[0]=='final.close']
    if finals:
        require(len(closes)==1 and finals[0][2]==1, 'FINAL-before-actual-close')
        require(finals[0][1]==(2 if closes[0][3] else 1), 'actual-close')
    for e in trace:
        if e[0]=='concurrent.drain':
            require(e[2]==0, 'slow-sync-concurrent-drain')


def compare(c, answer, ref):
    require(answer['open']==0 and answer['exec']==0, c['name']+' execution')
    expected = cases.expected(c, ref)
    trace_check(answer, expected, raw_mode=not (c['descriptor'] or ref.descriptor_defaults())['qualified'])
    if answer['raw']!=expected:
        at = next((i for i, (a, b) in enumerate(zip(answer['raw'], expected)) if a!=b), min(len(expected), len(answer['raw'])))
        raise AssertionError(c['name']+f' independent bytes differ offset={at} actual={answer["raw"][at:at+24].hex()} expected={expected[at:at+24].hex()}')
    actual = ref.read_bytes(answer['raw'])
    want = ref.read_bytes(expected)
    require(cases.canonical(actual)==cases.canonical(want), c['name']+' complete independent object')
    require(actual['certificate']['reason'] not in ('CHECKPOINT_SCHEMA', 'CHECKPOINT_EVIDENCE'), c['name']+' writer produced invalid checkpoint evidence')
    return actual


def kill(item, answer, expected, check):
    """Only successful execution + same-request reach + intended difference kills."""
    if answer.get('open')!=0 or answer.get('exec')!=0:
        return 'INVALID'
    if not any(e[0]=='reach' and e[1]==item.number and e[2]==answer['request'] for e in answer['trace']):
        return 'INVALID'
    return 'KILLED' if check(item, answer, expected) else 'SURVIVED'


def intended(item, answer, expected):
    t = answer['trace']
    if item.assertion=='audit-retry':
        return sum(e[0]=='sample.begin' and e[1]==1 and e[2]==0 for e in t)>sum(e[0]=='action.end' and e[1]==2 for e in t)
    if item.assertion in ('W-before-barrier', 'barrier', 'dependencies', 'BUSY', 'release-before-sync',
                           'publish-after-sync', 'directory-before-publish', 'actual-close', 'attempt-represented',
                           'assignment-ignored', 'writer-does-not-parse', 'inventory', 'audit-persistent', 'hotplug', 'one-sync', 'publication-clean-frame', 'publication-no-errors'):
        try:
            trace_check(answer, expected)
        except AssertionError as error:
            message = str(error)
            allowed = {
                'W-before-barrier': ('W-before-barrier',), 'barrier': ('barrier missing',),
                'dependencies': ('frame-order', 'dependencies'), 'BUSY': ('BUSY target drain',),
                'release-before-sync': ('release-before-sync',), 'publish-after-sync': ('publish-after-sync','publish-after-successful-sync'),
                'directory-before-publish': ('directory-before-publish',), 'actual-close': ('actual-close',),
                'attempt-represented': ('frame-order','attempt-represented'),
                'assignment-ignored': ('frame-order','ordinary-assignment'),
                'writer-does-not-parse': ('frame-order','evidence-class'),
                'inventory': ('frame-order','evidence-class'), 'audit-persistent': ('evidence-class','frame-order'),
                'hotplug': ('frame-order','evidence-class'), 'one-sync': ('one-sync',),
                'publication-clean-frame': ('publication-clean-frame',),
                'publication-no-errors': ('publication-no-errors',),
            }[item.assertion]
            return any(message.startswith(prefix) for prefix in allowed)
        return False
    a, b = answer['raw'], expected
    # Project only the intended byte evidence, after successful execution.
    if item.assertion=='descriptor':
        return a[24:40]!=b[24:40]
    af, bf = units(a), units(b)
    if item.assertion=='data':
        return [p for _, k, p in af if k==1]!=[p for _, k, p in bf if k==1]
    if item.assertion=='wide-sum':
        return [p[156:173] for _, k, p in af if k in (2,3)]!=[p[156:173] for _, k, p in bf if k in (2,3)]
    if item.assertion=='baseline':
        return [p[156:173]+p[276:] for _, k, p in af if k in (2,3)]!=[p[156:173]+p[276:] for _, k, p in bf if k in (2,3)]
    if item.assertion=='all-reasons':
        return [p[276:] for _, k, p in af if k in (2,3)]!=[p[276:] for _, k, p in bf if k in (2,3)]
    if item.assertion=='prior-receipt':
        return [p[258:276] for _, k, p in af if k in (2,3)]!=[p[258:276] for _, k, p in bf if k in (2,3)]
    if item.assertion=='failed-sync':
        return answer['receipts']!=0 or [p[258:276] for _, k, p in af if k in (2,3)]!=[p[258:276] for _, k, p in bf if k in (2,3)]
    if item.assertion=='torn-chain':
        failed=next((i for i,e in enumerate(t) if e[0]=='write.end' and e[1]==0),None)
        return (a.startswith(expected) and len(a)>len(expected) and failed is not None and
                any(e[0]=='write.begin' for e in t[failed+1:]))
    raise Infrastructure('unknown intended assertion '+item.assertion)


def qualify_mutants(work, binary, fixed, ref):
    by_name = {c['name']: c for c in fixed}
    source = (ROOT/'src/pure_capture_checkpoint.c').read_text()
    totals = []
    for group in (mutants.contract(), mutants.product()):
        results = []
        for definition in group:
            alternatives=[]
            for index,item in enumerate(mutants.variants(definition)):
                c = copy.deepcopy(by_name.get(item.witness))
                if item.witness=='torn-write':
                    c = cases.case('torn-write', [cases.action(8, 41), cases.action(9, 5), cases.action(1, cases.record()), cases.action(8, 0), cases.action(1, cases.record(2,2))])
                    baseline = run(binary, [c], ref, work/('torn-baseline'))[0]
                    expected = baseline['raw']
                else:
                    expected = cases.expected(c, ref)
                changed = mutants.materialize(source, item)
                suffix=item.name+'-'+str(index)
                mutant = build(work/suffix, changed)
                answer = run(mutant, [c], ref, work/(suffix+'-output'))[0]
                result = kill(item, answer, expected, intended)
                if item.name in ('extra-sync','P11','P12','M42','M43'):
                    try:
                        trace_check(answer,expected)
                    except AssertionError as error:
                        label='CONTROL added-file-sync' if item.name=='extra-sync' else 'MUTANT_TRACE '+item.name+'/'+str(index)
                        print(label+' FAIL '+str(error),flush=True)
                print(f'MUTANT {item.name}/{index} {result} assertion={item.assertion} request={c["name"]}', flush=True)
                alternatives.append(result)
            result='INVALID' if 'INVALID' in alternatives else 'SURVIVED' if 'SURVIVED' in alternatives else 'KILLED'
            results.append(result)
        totals.append(results)
    totals[1].extend(loader_checks.gate(work,trace_check,Infrastructure))
    for label, results in zip(('TRACE ids=14', 'PRODUCT_MUTANTS'), totals):
        print(f'{label} killed={results.count("KILLED")} survived={results.count("SURVIVED")} invalid={results.count("INVALID")}', flush=True)
        require(all(r=='KILLED' for r in results), label+' mutants not killed')


def features(c, answer, result):
    names = set()
    cps = [(k,p) for _,k,p in units(answer['raw']) if k in (2,3)]
    for _, p in cps:
        names.add(('CLEAN','NOT_COMPLETED','PERSISTENT')[p[92]])
        at = 280+9*int.from_bytes(answer['raw'][24+292:24+296], 'little')+9*int.from_bytes(answer['raw'][24+300:24+304], 'little')+18*int.from_bytes(answer['raw'][24+296:24+300], 'little')
        names.update('reason-'+str(int.from_bytes(p[i:i+2], 'little')) for i in range(at,len(p),2))
    if any(p[92]==1 for _,p in cps) and cps[-1][1][92]==0:
        names.add('incomplete-recovery')
    if any(p[92]==2 for _,p in cps) and len(cps)>1 and cps[-1][1][92]==2:
        names.add('persistent-nonrecovery')
    if result['last_clean'] and result['split_checked_through'] is not None and result['split_checked_through']<result['last_clean']['W']:
        names.add('split-stopped')
        if c['name']=='missing-cancellation':
            names.add('missing-cancellation')
    if answer['receipts']>0:
        names.add('receipt')
    if not cps and result['prefix']['end']>0:
        names.add('raw')
    for e in answer['trace']:
        if e[0]=='op.end' and e[3]!=0:
            names.add('operation-failure-'+str(e[1]))
        if e[0]=='concurrent.drain' and e[2]==0:
            names.add('sync-concurrent-drain')
        if e[0]=='identity.change':
            names.add('identity-'+str(e[1]))
        if e[0]=='busy.retry' and e[1]>0:
            names.add('BUSY')
        if e[0]=='pending.write' and e[1]>0:
            names.add('copied-batch')
        if e[0]=='final.close' and e[1]==2:
            names.add('actual-close-failure')
    if any(e[0]=='hotplug' for e in answer['trace']) and len(cps)==2 and all(k==2 for k,_ in cps):
        names.add('hotplug')
    return names


def coverage(rows, answers, results):
    reached = [features(c,a,r) for c,a,r in zip(rows,answers,results)]
    required = {'CLEAN','NOT_COMPLETED','PERSISTENT','incomplete-recovery','persistent-nonrecovery','raw','receipt',
                'operation-failure-5','operation-failure-6','actual-close-failure','sync-concurrent-drain','BUSY','copied-batch','hotplug','split-stopped','missing-cancellation'}|{'identity-'+str(i) for i in range(4)}
    # 2 is excluded in raw mode; 22..24 are reader-only; 28 cannot be derived
    # because the writer owns and can always read its internal error counter.
    required |= {'reason-'+str(i) for i in range(1,28) if i not in (2,22,23,24)}
    def counts(selected):
        return {key: sum(key in features for features in selected) for key in required}
    original = counts(reached)
    require(all(original.values()), 'coverage missing '+str([k for k,v in original.items() if not v]))
    for feature in sorted(required):
        # Actual input-removal control: remove all histories reaching this
        # feature, recompute the production result coverage, demand gate failure.
        changed = counts([r for r in reached if feature not in r])
        try:
            require(all(changed.values()),'coverage gate '+feature)
        except AssertionError:
            pass
        else:
            raise AssertionError('coverage input-removal control survived '+feature)
    print('COVERAGE required_zero=0 counters='+cases.canonical(original), flush=True)


def fault_tests(work, binary, ref):
    A = cases.action
    rows = [cases.case('allocation', [], alloc_fail=1),
            cases.case('zero-write', [A(9,4), A(1,cases.record()), A(2)]),
            cases.case('torn-write', [A(8,41), A(9,5), A(1,cases.record()), A(8,0), A(1,cases.record(2,2)), A(2)]),
            cases.case('clock', [cases.override(0,0,0,None), A(2)]),
            cases.case('clock-regression', [A(2), cases.override(0,0,0,1), A(2)]),
            *[cases.case('clock-after-W-'+str(i),[A(1,cases.record()),cases.override(0,0,i,None),A(2),A(3)]) for i in (1,7,8,9)],
            cases.case('reopen', [cases.fault(8), A(3)]),
            cases.case('final-sync', [cases.fault(9), A(3)]),
            cases.case('final-close', [cases.fault(10), A(3)]),
            cases.case('final-partial', [A(9,4), A(3)]),
            cases.case('final-short-retry',[A(8,17),A(3)])]
    answers = run(binary, rows, ref, work/'faults')
    for c, a in zip(rows, answers):
        require(a['open']!=0 or a['exec']!=0, 'fault not propagated '+c['name'])
        if c['name'].startswith('clock-after-W-'):
            result=ref.read_bytes(a['raw'])
            require(result['disposition']=='NO_FINAL_EVIDENCE' and result['prefix']['stop']=='EOF','clock failure emitted invalid FINAL')
            if c['name'] in ('clock-after-W-8','clock-after-W-9'):
                require(a['syncs']==1 and a['receipts']==0,'post-frame clock failure skipped/repeated sync or published')
        if c['name'] in ('torn-write','zero-write'):
            require(a['receipts']==0 and a['syncs']==0, 'publish/append after broken chain')
            events = [e for e in a['trace'] if e[0]=='write.begin']
            require(len(events)==(5 if c['name']=='torn-write' else 4), 'torn continuation')
    # Fail every header write and each append write in a complete one-DATA,
    # one-checkpoint, FINAL history. Check-only failures are separately encoded.
    extra=[cases.case('header-write-'+str(i),[],open_write_fail=i) for i in (1,2,3)]
    extra += [cases.case('append-write-'+str(i),[A(9,i),A(1,cases.record()),A(2),A(3)]) for i in (4,5,6)]
    for c,a in zip(extra,run(binary,extra,ref,work/'write-faults')):
        require(a['open']!=0 or a['exec']!=0,'write fault did not fail '+c['name'])
    clean=cases.fixed(ref)[0]
    baseline=run(binary,[clean],ref,work/'callback-baseline')[0]
    callbacks=[]
    seen=set()
    for e in baseline['trace']:
        if e[0]!='sample.begin' or e[1]==0:
            continue
        key=(e[1],e[2]>>32,e[2]&0xffffffff)
        if key in seen:
            continue
        seen.add(key)
        callbacks.append(cases.case('sample-failure-'+str(key),[cases.override(*key,None,3),A(2),A(3)]))
    callbacks.append(cases.case('inventory-call-failure',[A(7,3),A(2),A(3)]))
    for c,a in zip(callbacks,run(binary,callbacks,ref,work/'callback-faults')):
        compare(c,a,ref)
        for _,kind,p in units(a['raw']):
            if kind in (2,3):
                require(p[93]==0 or int.from_bytes(p[94:102],'little')==0,'check-only read counted as data-path error')
    for nth in (2,3):
        c=cases.case('flush-phase-'+str(nth),[cases.fault(4,nth),A(1,cases.record()),A(2),A(3)])
        a=run(binary,[c],ref,work/('flush-'+str(nth)))[0]
        if nth==2:
            compare(c,a,ref)
        else:
            require(a['exec']==-3,'receipt flush failure was not operational')
    # Descriptor maxima, sparse ids, invalid primitive encoding, and identity
    # rejection happen before any header write.
    d = ref.descriptor_defaults()
    d['cpus'] = [dict(id=i,online=i%2,counters=[0]*9) for i in range(256)]
    d['rings'] = [dict(id=i+1,cpu=i,capacity=4096,producer=0,consumer=0) for i in range(256)]
    d['programs'] = [dict(id=i+1,digest='09'*32,skip=0) for i in range(4096)]
    maximum = cases.case('maxima', [A(2),A(3)], d)
    a = run(binary,[maximum],ref,work/'maximum')[0]
    compare(maximum,a,ref)
    maximum_wide=cases.case('maxima-wide',[*[cases.override(2,i,0,2**64-1) for i in range(256)],A(2),A(3)],d)
    a=run(binary,[maximum_wide],ref,work/'maximum-wide')[0]
    compare(maximum_wide,a,ref)
    payload=next(p for _,k,p in units(a['raw']) if k==3)
    require(int.from_bytes(payload[157:173],'little')==256*(2**64-1),'maximum exact loss sum')
    bad = []
    for offset in (0,16,32,160,192):
        desc = bytearray(ref.encode_descriptor(ref.descriptor_defaults()))
        desc[offset:offset+(16 if offset<32 else 32)] = bytes(16 if offset<32 else 32)
        bad.append(cases.case('bad-identity',[],raw_descriptor=bytes(desc)))
    desc = bytearray(ref.encode_descriptor(ref.descriptor_defaults()))
    desc[256] = 2
    bad.append(cases.case('bad-sample',[],raw_descriptor=bytes(desc)))
    for a in run(binary,bad,ref,work/'bad-descriptors'):
        require(a['open']==-4 and not a['raw'], 'descriptor accepted')
    print('FAULTS PASS allocation clock counter setting inventory barrier drain short partial flush sync directory close reopen FINAL maxima', flush=True)


def scale_gate(a, nrecords, attempts, D):
    byte_count = a['bytes']
    work, crc, calls = a['counters']
    work_bound = 64*(byte_count+nrecords+attempts*(D+1))+1024
    call_bound = 32*attempts*(D+1)+8*math.ceil(byte_count/65536)+128
    crc_bound = 2*byte_count+64
    require(work>0 and work+crc+calls<=work_bound, f'work {work+crc+calls}>{work_bound}')
    require(crc>0 and crc<=crc_bound, f'crc {crc}>{crc_bound}')
    require(calls>0 and calls<=call_bound, f'descriptor calls {calls}>{call_bound}')
    return work_bound,crc_bound,call_bound


def scales(work,binary,ref):
    A=cases.action
    shapes=[]
    for n in (100000,1000000):
        shapes.append((cases.case('DATA-'+str(n),[A(14,cases.q(n)+cases.record(kind=2,pid=0))],trace=0),n,0,6))
    for n in (1000,10000):
        shapes.append((cases.case('idle-'+str(n),[A(2)]*n,trace=0),0,n,6))
    for nc,np in ((1,1),(256,4096)):
        d=ref.descriptor_defaults()
        d['cpus']=[dict(id=i,online=1,counters=[0]*9) for i in range(nc)]
        d['rings']=[dict(id=i+1,cpu=i,capacity=4096,producer=0,consumer=0) for i in range(nc)]
        d['programs']=[dict(id=i+1,digest='09'*32,skip=0) for i in range(np)]
        shapes.append((cases.case(f'inventory-{nc}-{np}',[A(2)]*4,d,trace=0),0,4,2*nc+np))
    shapes.append((cases.case('slow-drain-queue',[A(17,cases.record()*100000),A(12,128),A(2)],trace=0),100000,1,6))
    shapes.append((cases.case('short-fragmentation',[A(8,128),A(1,cases.record()*256),A(2),A(3)],trace=0),256,1,6))
    answers=run(binary,[s[0] for s in shapes],ref,work/'scale')
    for (c,n,a,D),answer in zip(shapes,answers):
        require(answer['exec']==0,'scale execution')
        output=units(answer['raw'])
        require(sum(len(p)//64 for _,k,p in output if k==1)==n,'scale record count '+c['name'])
        require(sum(k in (2,3) for _,k,p in output)==a and answer['syncs']==a,'scale attempt count '+c['name'])
        for offset,kind,payload in output:
            length=len(payload)+44
            require(zlib.crc32(answer['raw'][offset:offset+length-4])==int.from_bytes(answer['raw'][offset+length-4:offset+length],'little'),'scale framing checksum')
        bounds=scale_gate(answer,n,a,D)
        print(f'SCALE {c["name"]} total_work={sum(answer["counters"])}<={bounds[0]} crc={answer["counters"][1]}<={bounds[1]} descriptor_calls={answer["counters"][2]}<={bounds[2]} bytes={answer["bytes"]} write_calls={answer["write_calls"]} short_writes={answer["short_writes"]}',flush=True)
    source=(ROOT/'src/pure_capture_checkpoint.c').read_text()
    # Actual text edits, normal production counter gates. One repeated scan is
    # intentionally quadratic in descriptor entries; the shrinking-buffer edit
    # increases callback calls per output byte by a factor exceeding the bound.
    anchor='for (unsigned i=0;i<w->np;++i) {\n        COUNT(0,1);'
    require(source.count(anchor)==1,'counter control anchor')
    repeated=source.replace(anchor,'for (unsigned i=0;i<w->np;++i) {\n        for (unsigned repeat=0;repeat<2;++repeat) {\n            for (unsigned k=0;k<w->np;++k) { COUNT(0,1); }\n        }\n        COUNT(0,1);')
    edited=build(work/'scale-repeat',repeated)
    c,n,a,D=shapes[5]
    response=run(edited,[c],ref,work/'scale-repeat-output')[0]
    try:
        scale_gate(response,n,a,D)
    except AssertionError:
        pass
    else:
        raise AssertionError('repeated descriptor control survived')
    anchor='if (take>65536) take=65536;'
    small=source.replace(anchor,'if (take>1) take=1;')
    edited=build(work/'scale-buffer',small)
    c,n,a,D=shapes[0]
    response=run(edited,[c],ref,work/'scale-buffer-output')[0]
    try:
        scale_gate(response,n,a,D)
    except AssertionError:
        pass
    else:
        raise AssertionError('shrinking buffer control survived')
    extra_crc=source.replace('COUNT(1,n);','COUNT(1,3*n);')
    require(extra_crc!=source,'CRC control anchor')
    edited=build(work/'scale-crc',extra_crc)
    c,n,a,D=shapes[0]
    response=run(edited,[c],ref,work/'scale-crc-output')[0]
    try:
        scale_gate(response,n,a,D)
    except AssertionError:
        pass
    else:
        raise AssertionError('repeated CRC control survived')
    print('SCALE_COUNTERS PASS repeated-descriptor=CAUGHT buffer-shrink=CAUGHT CRC-repeat=CAUGHT',flush=True)


def self_test():
    item=mutants.product()[0]
    actual=bytes(24)+b'a'*16+bytes(40)
    expected=bytes(24)+b'b'*16+bytes(40)
    good=dict(open=0,exec=0,request=0,trace=[['reach',item.number,0,0]],raw=actual)
    require(kill(item,good,expected,intended)=='KILLED','real kill decision')
    survivor=dict(good,raw=expected)
    require(kill(item,survivor,expected,intended)=='SURVIVED','survivor-as-kill')
    crash=dict(good,exec=-3)
    require(kill(item,crash,expected,intended)=='INVALID','runtime-crash-as-kill')
    unrelated=dict(good,raw=expected[:-1]+b'x')
    require(kill(item,unrelated,expected,intended)=='SURVIVED','unrelated-difference-as-kill')
    wrong=dict(good,trace=[['reach',item.number,1,0]])
    require(kill(item,wrong,expected,intended)=='INVALID','other-request reach')
    require(cases.canonical({'a':True})!=cases.canonical({'a':1}),'typed comparator')
    require(cases.canonical({'a':None})!=cases.canonical({}),'null/absent comparator')
    print('SELF_TEST PASS survivor crash unrelated wrong-request controls=4',flush=True)


def writer_properties(work,rows,answers,ref):
    directory=work/'property-inputs'
    directory.mkdir()
    fixtures=[]
    for c,a in zip(rows,answers):
        fixture=cases.fixture_from_bytes(cases.expected(c,ref),ref)
        fixture['id']=c['name']
        fixtures.append(fixture)
    # Corrupted/truncated copies retain original writer output and exercise
    # semantic schema, framing-stop and torn-frame recovery without changing
    # any contract or independent answer.
    clean=copy.deepcopy(fixtures[0])
    cp=next(b for b in clean['blocks'] if b['type']=='CLEAN')
    cp['set']['/checkpoint']=999
    clean['id']='semantic-copy'
    fixtures.append(clean)
    corrupt=copy.deepcopy(fixtures[0])
    corrupt.update(id='corrupt-copy',corrupt=dict(target=dict(block=0,at='CRC',delta=0),bytes='00000000',repair='NONE'))
    fixtures.append(corrupt)
    torn=copy.deepcopy(fixtures[0])
    torn.update(id='torn-copy',truncate=dict(block=1,at='END',delta=-1))
    fixtures.append(torn)
    for i,f in enumerate(fixtures):
        (directory/f'{i:03}.json').write_text(json.dumps(f))
    stats=ref.properties(directory)
    require(set(stats)=={f'P{i:02}' for i in range(1,21)},'property inventory')
    require(all(v['containers']>0 and v['prefixes']>0 and v['violations']==0 for v in stats.values()),'property coverage')
    print('PROPERTIES writer_bytes/corrupt/truncate P01-P20 violations=0',flush=True)


def harness_controls():
    function=inspect.getsource(kill)
    controls={
        'survivor-as-kill': ("return 'KILLED' if check(item, answer, expected) else 'SURVIVED'", "return 'KILLED'"),
        'runtime-crash-as-kill': ("if answer.get('open')!=0 or answer.get('exec')!=0:", "if answer.get('open')!=0:"),
        'unrelated-difference-as-kill': ("check(item, answer, expected)", "answer['raw']!=expected"),
        'other-request-reach': ("if not any(e[0]=='reach' and e[1]==item.number and e[2]==answer['request'] for e in answer['trace']):", "if False:"),
    }
    for name,(before,after) in controls.items():
        require(function.count(before)==1,'harness control anchor '+name)
        changed=function.replace(before,after)
        spec=importlib.util.spec_from_file_location('p8_control',Path(__file__))
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        exec(changed,module.__dict__)
        try:
            module.self_test()
        except AssertionError:
            pass
        else:
            raise AssertionError('harness corruption survived '+name)
    print('HARNESS_CONTROLS corruptions=4 rejected=4',flush=True)


def loader_syntax():
    """Compile the entire adapter; stubs establish syntax/warnings, not behavior."""
    compilers = [shlex.split(os.environ.get('CC', 'clang'))]
    if sys.platform == 'darwin':
        compilers = [['clang'], [shutil.which('gcc-16') or '/opt/homebrew/bin/gcc-16']]
    stubs = ROOT/'tests/pipeline_p8/stubs'
    for compiler in compilers:
        for standard in ('c11', 'gnu11'):
            # build.sh's exact host flags, plus syntax-only and stub includes.
            command = compiler+['-fsyntax-only', '-std='+standard, '-O2', '-g',
                                '-Wall', '-Wextra', '-Werror', '-pedantic', '-pthread',
                                '-I'+str(stubs), '-include', str(stubs/'platform.h'),
                                '-I'+str(ROOT/'src'), str(ROOT/'src/pure_capture_loader.c')]
            proc = subprocess.run(command, capture_output=True, text=True, timeout=90)
            if proc.returncode or proc.stderr:
                raise Infrastructure('LOADER_SYNTAX '+shlex.join(command)+'\n'+proc.stdout+proc.stderr)
            print('LOADER_SYNTAX compiler='+shlex.join(compiler)+' std='+standard+
                  ' PASS stubs=syntax-and-warnings-only behavior=UNRUN', flush=True)


def loader_hash_helpers(work):
    source=(ROOT/'src/pure_capture_loader.c').read_text()
    start=source.index('struct p8_sha {')
    end=source.index('static int p8_hash_file(',start)
    helper=source[start:end]
    program='#include <stdint.h>\n#include <stddef.h>\n#include <stdio.h>\n'+helper+'''
int main(void) {
        struct p8_sha s;
        p8_sha_init(&s);
        unsigned char input[65536],out[32];
        size_t n;
        while ((n=fread(input,1,sizeof input,stdin))>0) p8_sha_add(&s,input,n);
        p8_sha_end(&s,out);
        for (unsigned i=0;i<32;++i) printf("%02x",out[i]);
        return ferror(stdin) ? 2:0;
    }'''
    path=work/'hash.c'
    path.write_text(program+"\n")
    command=shlex.split(os.environ.get('CC','clang'))+['-std=c11','-Wall','-Wextra','-Werror','-pedantic']+shlex.split(os.environ.get('CFLAGS',''))+[str(path),'-o',str(work/'hash')]
    proc=subprocess.run(command,capture_output=True,timeout=90)
    if proc.returncode or proc.stderr:
        raise Infrastructure('portable SHA helper build '+proc.stderr.decode())
    for n in (0,1,3,55,56,63,64,65,100000):
        data=bytes(i%251 for i in range(n))
        proc=subprocess.run([str(work/'hash')],input=data,capture_output=True,timeout=30)
        require(proc.returncode==0 and proc.stdout.decode()==hashlib.sha256(data).hexdigest(),'loader SHA-256 helper '+str(n))
    print('LOADER_HASH_HELPER SHA256 vectors=9 differences=0 Linux-build=UNRUN',flush=True)


def loader_inventory_helpers(work):
    source=(ROOT/'src/pure_capture_loader.c').read_text()
    parse=source[source.index('static int p8_parse_possible('):source.index('static int p8_read_possible(')]
    identity=source[source.index('static unsigned p8_possible_identity('):source.index('static pgwt_waits_optional p8_counter(')]
    failure=source[source.index('static void p8_reader_failed('):source.index('static unsigned record_bytes=')]
    uuid_start=source.index('static int p8_uuid(')
    uuid=source[uuid_start:source.index('static int p8_open(',uuid_start)]
    program='#include <stdint.h>\n#include <stdbool.h>\n#include <stdio.h>\n#include <string.h>\n'+parse+'''
static unsigned p8_ncpu,p8_cpu_ids[256];
static const char *current;
static int p8_read_possible(unsigned ids[256],unsigned *n) { return p8_parse_possible(current,ids,n); }
static _Atomic int reader_error;
static _Atomic uint64_t p8_reader_errors;
'''+identity+failure+uuid+'''
int main(int argc,char **argv) {
        if (argc!=3) return 2;
        if (!strcmp(argv[1],"uuid")) {
            unsigned char id[16];
            int rc=p8_uuid(id,argv[2]);
            printf("%d",rc);
            if (!rc) {
                for (unsigned i=0;i<16;++i) printf("%02x",id[i]);
            }
            return 0;
        }
        unsigned ids[256],n=0;
        int rc=p8_parse_possible(argv[1],ids,&n);
        printf("%d %u",rc,n);
        if (!rc) {
            for (unsigned i=0;i<n;++i) printf(" %u",ids[i]);
        }
        if (strcmp(argv[2],"parse")) {
            p8_ncpu=n;
            for (unsigned i=0;i<n;++i) p8_cpu_ids[i]=ids[i];
            current=argv[2];
            printf(" identity=%u",p8_possible_identity());
        }
        for (unsigned i=0;i<17;++i) p8_reader_failed();
        printf(" reader=%d errors=%llu",reader_error,(unsigned long long)p8_reader_errors);
        return 0;
    }'''
    path=work/'inventory-helper.c'
    path.write_text(program+'\n')
    command=shlex.split(os.environ.get('CC','clang'))+['-std=c11','-Wall','-Wextra','-Werror','-pedantic']+shlex.split(os.environ.get('CFLAGS',''))+[str(path),'-o',str(work/'inventory-helper')]
    proc=subprocess.run(command,capture_output=True,timeout=90)
    if proc.returncode or proc.stderr:
        raise Infrastructure('portable CPU helper build '+proc.stderr.decode())
    inputs=[('0',[0]),('0-3\n',list(range(4))),('0,2-3,255',[0,2,3,255]),('255',[255]),('0-255',list(range(256))),
            ('0,256',-2),('256',-2),('0-256',-2),('4294967295',-2),('4294967296',-1),('1,1',-1),
            ('1-3,2-4',-1),('3-1',-1),('',-1),('0,',-1),('0X',-1),('0-3 extra',-1),('0-3\njunk',-1)]
    for text,expected in inputs:
        proc=subprocess.run([str(work/'inventory-helper'),text,'parse'],capture_output=True,timeout=30)
        require(proc.returncode==0 and not proc.stderr,'CPU helper execution')
        prefix=proc.stdout.decode().split(' reader=')[0]
        if isinstance(expected,list):
            require(prefix=='0 '+str(len(expected))+''.join(' '+str(i) for i in expected),'CPU IDs '+text)
        else:
            require(prefix==str(expected)+' 0','CPU invalid input '+text)
        require(proc.stdout.decode().endswith(' reader=1 errors=17'),'cumulative reader error count')
    identities=[('0-3','0-3',0),('0-3','0,2-4',2),('0-3','0-4',2),('0-3','0-2',2),
                ('0-3','0-2,256',2),('0-3','unreadable',1),('0,255','0,255',0),('0,255','0,254',2),('0','255',2)]
    for baseline,current,want in identities:
        proc=subprocess.run([str(work/'inventory-helper'),baseline,current],capture_output=True,timeout=30)
        require(proc.returncode==0 and not proc.stderr and f' identity={want} ' in proc.stdout.decode(),'possible-set identity')
    uuid_text='00112233-4455-6677-8899-aabbccddeeff'
    uuid_inputs=[(uuid_text,True),(uuid_text+'\n',True),(uuid_text.upper(),True),
                 (uuid_text[:-1],False),('0z'+uuid_text[2:],False),(uuid_text+'extra',False),
                 (uuid_text+'\nextra',False),(uuid_text.replace('-',''),False)]
    for i,(text,valid) in enumerate(uuid_inputs):
        path=work/('uuid-'+str(i))
        path.write_text(text)
        proc=subprocess.run([str(work/'inventory-helper'),'uuid',str(path)],capture_output=True,timeout=30)
        want='0'+uuid_text.replace('-','') if valid else '-1'
        require(proc.returncode==0 and not proc.stderr and proc.stdout.decode()==want,'UUID parser')
    print(f'LOADER_UUID cases={len(uuid_inputs)} PASS',flush=True)
    print(f'LOADER_CPU_INVENTORY parser_cases={len(inputs)} identity_cases={len(identities)} reader_errors=17 PASS Linux-build=UNRUN',flush=True)


def c_reader(work,rows,answers,ref,command,jobs):
    # Use P5's reviewed driver and binary protocol without changing a sibling.
    spec=importlib.util.spec_from_file_location('p8_p5_bridge',ROOT/'tests/test_pipeline_p5.py')
    p5=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(p5)
    if command=='auto':
        directory=work/'c-reader'
        p5.sources(directory)
        binary=p5.build(directory)
    else:
        binary=Path(command).resolve()
        if not binary.is_file():
            raise Infrastructure('missing --reader-command '+command)
        (binary.parent/'scratch').mkdir(exist_ok=True)
    print('C_READER command='+shlex.join([str(binary),'<external-scratch>']),flush=True)
    # Cache only the exact reference identity and immutable input bytes.
    # Persistent transport reuses the reviewed driver process, never reader
    # state or candidate results between requests. Every request starts a new
    # byte reader and snapshots precisely the supplied schedule.
    @functools.lru_cache(maxsize=16384)
    def expected_prefix(identity,raw):
        require(identity==cases.REFERENCE_HASH,'oracle identity')
        return ref.read_bytes(raw)
    occurrences=sum(len(a['raw'])+1 for a in answers)
    unique={}
    for c,a in zip(rows,answers):
        unique.setdefault(a['raw'],(c,a))
    pairs=list(unique.values())
    groups=[pairs[i::jobs] for i in range(jobs)]
    def worker(group):
        total=0
        with tempfile.TemporaryDirectory(prefix='p8-reader-transport-',dir=work) as scratch:
            proc=subprocess.Popen([str(binary),scratch],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            try:
                for c,answer in group:
                    raw=answer['raw']
                    for size in (1,7,64,4096,'frames'):
                        chunks=[]
                        if size=='frames':
                            stops=[0,int.from_bytes(raw[12:16],'little')]
                            stops += [at+len(payload)+44 for at,kind,payload in units(raw)]
                            chunks=[b-a for a,b in zip(stops,stops[1:])]
                        else:
                            stops=list(range(0,len(raw),size))+[len(raw)]
                        header=[len(raw),1073741824,2**64-1,2,0 if chunks else size,0,1,0,1,8388608,16,0,0,len(chunks),0,0]
                        proc.stdin.write(struct.pack('<16Q',*header)+struct.pack('<'+'Q'*len(chunks),*chunks)+raw)
                        proc.stdin.flush()
                        line=proc.stdout.readline()
                        if not line:
                            raise Infrastructure('C reader transport/crash '+proc.stderr.read().decode(errors='replace'))
                        actual=json.loads(line)
                        p5.validate(actual)
                        wanted=[expected_prefix(cases.REFERENCE_HASH,raw[:k]) for k in stops]
                        p5.compare(actual,wanted,c['name']+f' chunks={size}')
                        if size==1:
                            total+=len(stops)
                proc.stdin.close()
                code=proc.wait(timeout=30)
                stderr=proc.stderr.read()
                if code or stderr:
                    raise Infrastructure('C reader exit '+str(code)+' '+stderr.decode(errors='replace'))
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    proc.wait(timeout=30)
                for stream in (proc.stdin,proc.stdout,proc.stderr):
                    if stream and not stream.closed:
                        stream.close()
        return total
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        total=sum(pool.map(worker,groups))
    print(f'C_READER prefixes=ALL differences=0 checked={total} occurrences={occurrences} unique_containers={len(pairs)} schedules=1/7/64/4096/frames',flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--all',action='store_true')
    parser.add_argument('--seed',type=int,default=202612028)
    parser.add_argument('--generated',type=int,default=1024)
    parser.add_argument('--jobs',type=int,choices=(1,4),default=4)
    parser.add_argument('--reader-command',default='auto')
    parser.add_argument('--self-test',action='store_true')
    parser.add_argument('--encoding-only',action='store_true')
    args=parser.parse_args()
    start=time.monotonic()
    try:
        if args.self_test:
            self_test()
            return 0
        ref=cases.oracle()
        # Qualify the pinned independent reader against all frozen answers,
        # before its encoder or generated answers are used by this run.
        expected=json.loads((ROOT/'contracts/pure-checkpoint-v1/expected.json').read_text())
        for path in sorted((ROOT/'contracts/pure-checkpoint-v1/scenarios').glob('*.json')):
            result=ref.read_scenario(path)[2]
            require(cases.canonical(result)==cases.canonical(expected[path.stem]),'reference frozen '+path.name)
        print('REFERENCE scenarios=137 matched=137',flush=True)
        with tempfile.TemporaryDirectory(prefix='pgwt-p8-') as scratch:
            work=Path(scratch)
            binary=build(work/'baseline')
            rows=cases.fixed(ref)
            generated=list(cases.generated(ref,args.seed,args.generated))
            all_rows=rows+generated
            answers=run(binary,all_rows,ref,work/'writer')
            results=[]
            for c,a in zip(all_rows,answers):
                results.append(compare(c,a,ref))
            indexed={c['name']:i for i,c in enumerate(rows)}
            unbatched=results[indexed['chunked-128']]
            batched=results[indexed['chunked-128-batches']]
            require(ref.rebatch_projection(unbatched)==ref.rebatch_projection(batched),'callback batching changed semantic object')
            print('BATCHING records=128 independent_full_objects=PASS semantic_projection=IDENTICAL',flush=True)
            # Execute the real C writer again in four disjoint shards. Only
            # exact bytes plus complete independent reader objects enter the
            # canonical result hashes, never an expected-only dispatch proxy.
            shards=[generated[i::4] for i in range(4)]
            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
                sharded=list(pool.map(lambda item:run(binary,item[1],ref,work/('writer-shard-'+str(item[0]))),enumerate(shards)))
            reordered=[None]*len(generated)
            for i,group in enumerate(sharded):
                for j,a in enumerate(group):
                    reordered[i+4*j]=a
            serial=[]
            parallel=[]
            for c,first,second in zip(generated,answers[len(rows):],reordered):
                require(first['raw']==second['raw'],'jobs 1/4 writer bytes '+c['name'])
                first_result=ref.read_bytes(first['raw'])
                second_result=ref.read_bytes(second['raw'])
                require(cases.canonical(first_result)==cases.canonical(second_result),'jobs 1/4 complete object')
                serial.append(hashlib.sha256(cases.request(c,ref)+first['raw']+cases.canonical(first_result).encode()).digest())
                parallel.append(hashlib.sha256(cases.request(c,ref)+second['raw']+cases.canonical(second_result).encode()).digest())
            require(serial==parallel,'jobs 1/4 corpus/result identity')
            print(f'WRITER histories={args.generated} differences=0 corpus_sha256={hashlib.sha256(b"".join(serial)).hexdigest()} jobs=1/4',flush=True)
            print('CONTAINER reference=PASS',flush=True)
            if not args.encoding_only:
                coverage(rows,answers[:len(rows)],results[:len(rows)])
                writer_properties(work,rows,answers[:len(rows)],ref)
                fault_tests(work,binary,ref)
                qualify_mutants(work,binary,rows,ref)
                scales(work,binary,ref)
                self_test()
                harness_controls()
                loader_syntax()
                loader_hash_helpers(work)
                loader_inventory_helpers(work)
                spec=importlib.util.spec_from_file_location('p8_qualification',ROOT/'tests/pipeline_p8/qualify.py')
                qualification=importlib.util.module_from_spec(spec)
                spec.loader.exec_module(qualification)
                # Machine-lock fdinfo parser and the qualified-build table:
                # a hand-written configuration and a one-byte source edit refuse.
                qualification.lock_parser_self_test()
                qualification.identity_controls()
                # An incomplete stage (no object-ids helper) refuses before capture.
                qualification.live_stage_controls()
                model_checks=0
                contradiction_controls=0
                for c,a in zip(rows,answers):
                    if c['name'] in ('late','earlier-retained'):
                        try:
                            qualification.persistence_model(a['raw'],a['trace'],ref)
                        except AssertionError:
                            contradiction_controls+=1
                        else:
                            raise AssertionError('late-delivery qualification control survived')
                    else:
                        model_checks+=qualification.persistence_model(a['raw'],a['trace'],ref)
                require(model_checks>0 and contradiction_controls==2,'persistence model not reached')
                print(f'PERSISTENCE_MODEL PASS crash_prefixes={model_checks} late_delivery_controls={contradiction_controls}',flush=True)
            if args.reader_command:
                c_reader(work,all_rows,answers,ref,args.reader_command,args.jobs)
            # A reviewable clean trace and the forbidden extra-sync control.
            clean=answers[0]
            names=('BARRIER','DRAIN_LOCK','WAIT_WRITES','DRAIN_UNLOCK','FLUSH','SYNC_CHECKPOINT','SYNC_DIRECTORY','CLOSE_STREAM','REOPEN_VERIFY','SYNC_FINAL','CLOSE_FINAL')
            ordered=[]
            for e in clean['trace']:
                if e[0]=='action.end' and e[1]==2:
                    break
                if e[0]=='sample.begin' and e[1]==0 and e[2]==0:
                    ordered.append('W')
                elif e[0]=='sample.begin' and e[1]==1:
                    ordered.append('AUDIT_BEFORE' if e[2]==0 else 'AUDIT_AFTER')
                elif e[0]=='frame':
                    ordered.append(('','DATA','CHECKPOINT_CLEAN','CHECKPOINT_FAILED','FINAL')[e[1]])
                elif e[0]=='op.begin':
                    ordered.append(names[e[1]])
                elif e[0]=='op.end' and e[1] in (5,6):
                    ordered.append(names[e[1]]+'.return='+str(e[3]))
                elif e[0]=='drain.begin':
                    ordered.append('DRAIN_TARGETS')
                elif e[0]=='sample.begin' and e[1]==6:
                    ordered.append('PRODUCER('+str(e[2]>>32)+')')
                elif e[0]=='synced':
                    ordered.append('SYNC_RECEIPT')
            print('CLEAN_TRACE '+' -> '.join(ordered),flush=True)
        return 0
    except AssertionError as error:
        print('FAIL '+str(error),file=sys.stderr,flush=True)
        return 1
    except (Infrastructure,OSError,RuntimeError,ValueError,subprocess.SubprocessError) as error:
        print('INVALID '+str(error),file=sys.stderr,flush=True)
        return 2
    finally:
        print(f'TIMING elapsed_seconds={time.monotonic()-start:.3f} load_average={os.getloadavg()}',flush=True)


if __name__=='__main__':
    sys.exit(main())
