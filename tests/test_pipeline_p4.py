#!/usr/bin/env python3
"""P4 round 3: bounded external normalization, complete objects and real mutants.

Return 0 satisfied, 1 assertion/survivor, 2 infrastructure/build/crash.
All builds, mutation copies and scratch files are outside the checkout.
"""
import argparse
import copy
import concurrent.futures
import hashlib
import importlib.util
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

sys.dont_write_bytecode = True
# Hang detector only, not a budget: allow severe machine contention.
HANG_TIMEOUT = 1800
from pipeline_modes import execute_products, verify_modes, finish_mode, shard_result, collect_shard, mutation_count

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / 'contracts/pure-stream-v1'
MAX = 2**64-1
CHECKS = dict(input_unchanged=True,source_identity_preserved=True,refusal_has_no_payload=True)


class Infrastructure(RuntimeError):
    pass


def module(path, name):
    spec = importlib.util.spec_from_file_location(name,path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


CASES = module(ROOT/'tests/pipeline_p4/cases.py','p4_cases')


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def reference(fixture, oracle):
    try:
        return oracle.validate_bytes(*oracle.fixture_bytes(fixture))
    except oracle.Malformed:
        return oracle.invalid('MALFORMED_INPUT')


def sources(directory):
    directory.mkdir()
    for file in ('src/core/pure_stream.c','src/core/pure_stream.h','src/core/pure_sort.c',
                 'src/core/pure_sort.h','src/core/pure_waits.h','src/core/pure_normalize.c',
                 'src/core/pure_normalize.h','tests/pipeline_p4/driver.c',
                 'tests/pipeline_p4/adapter.c','tests/pipeline_p4/cases.py'):
        shutil.copyfile(ROOT/file,directory/Path(file).name)


def build(directory, *, sanitize=True):
    compiler=shlex.split(os.environ.get('CC') or 'cc')
    flags=['-std=c11','-O1','-g','-Wall','-Wextra','-Werror','-DPGWT_NORMALIZE_TEST','-DPGWT_SORT_TEST']+shlex.split(os.environ.get('CFLAGS',''))
    if not sanitize:
        flags=[f for f in flags if not f.startswith('-fsanitize=')]
    cache=directory.parent/'objects';cache.mkdir(exist_ok=True)
    headers=b''.join(p.name.encode()+p.read_bytes() for p in sorted(directory.glob('*.h')))
    objects=[]
    for name in ('driver.c','pure_stream.c','pure_sort.c','pure_normalize.c'):
        content=(directory/name).read_bytes()+headers+canonical(compiler+flags).encode()
        if name=='driver.c':
            content+=(directory/'adapter.c').read_bytes()
        obj=cache/(hashlib.sha256(content).hexdigest()+'.o')
        if not obj.exists():
            temporary=directory/(name+'.o')
            command=compiler+flags+['-I'+str(directory),'-c',str(directory/name),'-o',str(temporary)]
            result=subprocess.run(command,capture_output=True,text=True,timeout=HANG_TIMEOUT)
            if result.returncode:
                raise Infrastructure('BUILD_ERROR (not a kill): '+result.stdout+result.stderr)
            os.replace(temporary,obj)  # Atomic immutable-cache publication across workers.
        objects.append(str(obj))
    result=subprocess.run(compiler+flags+objects+['-o',str(directory/'driver')],capture_output=True,text=True,timeout=HANG_TIMEOUT)
    if result.returncode:
        raise Infrastructure('BUILD_ERROR (not a kill): '+result.stdout+result.stderr)
    return directory/'driver'


def validate(answer, *, inspect_checks=True):
    keys = {'exec','result','secondary','checks','used','peak','allocations','cleanup','triggered',
            'mutant_reached','visits','comparisons','sorted','sort_calls','calls','phase_opens','final_calls'}
    if type(answer) is not dict or set(answer)!=keys:
        raise Infrastructure('MALFORMED_OUTPUT envelope keys')
    if answer['exec'] not in {'OK','LIMIT','OOM','IO','ARGUMENT','CANCELLED'}:
        raise Infrastructure('MALFORMED_OUTPUT execution')
    if inspect_checks:
        require(canonical(answer['checks'])==canonical(CHECKS),'IDENTITY/nonmutation/refusal checks: '+canonical(answer))
    require(answer['used']==0 and answer['cleanup'] is True,'RESOURCE cleanup/accounting: '+canonical(answer))
    require(answer['exec']=='OK' or answer['result'] is None,'partial output on failure')
    if answer['exec']=='OK' and type(answer['result']) is not dict:
        raise Infrastructure('MALFORMED_OUTPUT missing result')
    return answer


def run_bytes(binary, inputs, *, limit=1073741824, fail_at=MAX, alloc_code=2,
              buffer=8388608, fan_in=16, mode=0, W=0, short=0, origin=0, offset=0,
              io_kind=0, io_index=1, io_mode=0, secondary=True, inspect_checks=True, diagnostics=False, outputs=None):
    request = bytearray()
    for request_index,(data,close,errors) in enumerate(inputs):
        water=W[request_index] if isinstance(W,list) else W
        header = [('OK','ERROR','UNKNOWN').index(close),errors is not None,errors or 0,len(data),
                  limit,fail_at,alloc_code,buffer,fan_in,mode,water,0,0,short,origin,offset,
                  io_kind,io_index,io_mode,not secondary,0,0,0,0]
        request += struct.pack('<24Q',*header)+data
    result = subprocess.run([str(binary),str(binary.parent/'scratch')],input=request,
                            capture_output=True,timeout=HANG_TIMEOUT,cwd=binary.parent)
    if result.returncode:
        raise Infrastructure(f'CRASH/PROTOCOL exit={result.returncode} (not a kill): '+result.stderr.decode(errors='replace'))
    stderr = result.stderr.decode(errors='replace')
    if diagnostics and stderr:
        sys.stderr.write(stderr)
    if any(not line.startswith('RESOURCE_LIMIT limit=') for line in stderr.splitlines()):
        raise Infrastructure('unexpected driver stderr: '+stderr)
    try:
        answers = [json.loads(line) for line in result.stdout.splitlines()]
    except (ValueError,UnicodeError) as error:
        raise Infrastructure('MALFORMED_OUTPUT JSON') from error
    if len(answers)!=len(inputs):
        raise Infrastructure('MALFORMED_OUTPUT response count')
    if outputs is not None:
        # Preserve the C adapter's exact bytes for the complete semantic
        # response; engine-cost instrumentation follows used and is separate.
        outputs.extend(line.split(b',"used":',1)[0]+b'}' for line in result.stdout.splitlines())
    for answer in answers:
        validate(answer,inspect_checks=inspect_checks)
        if answer['exec']=='LIMIT':
            require('RESOURCE_LIMIT limit=' in stderr,'missing loud resource refusal')
    return answers


def run(binary, fixtures, *, adapter=CASES, **kwargs):
    logical,slots,inputs = {},[],[]
    for i,fixture in enumerate(fixtures):
        saved = canonical(fixture)
        try:
            inputs.append(adapter.encode(fixture));slots.append(i)
        except adapter.Malformed as error:
            logical[i] = dict(exec='OK',result=dict(error.answer),secondary=dict(error.answer),checks=CHECKS,
                              used=0,peak=0,allocations=0,cleanup=True,triggered=False,
                              mutant_reached=getattr(adapter,'MUTANT_REACHED',False),visits=0,
                              comparisons=0,sorted=0,sort_calls=0,calls=[0]*24,phase_opens=[0]*5,final_calls=[0]*24)
        require(canonical(fixture)==saved,'logical adapter nonmutation')
    combined = dict(zip(slots,run_bytes(binary,inputs,**kwargs)))
    combined.update(logical)
    return [combined[i] for i in range(len(fixtures))]


def load(oracle, scenario_dir=None, expected_path=None):
    expected = json.loads((expected_path or CONTRACT/'expected.json').read_text())
    fixtures = {p.stem:json.loads(p.read_text()) for p in sorted((scenario_dir or CONTRACT/'scenarios').glob('*.json'))}
    require(len(fixtures)==178 and fixtures.keys()==expected.keys(),'empty corpus rejected: mismatched frozen corpus')
    for name,fixture in fixtures.items():
        answer = reference(fixture,oracle)
        require(canonical(answer)==canonical(expected[name]),'STOP frozen/reference disagreement '+name+
                ' expected='+canonical(expected[name])+' reference='+canonical(answer))
    return fixtures,expected


def compare(actual, expected, assertion, *, secondary=True):
    require(actual['exec']=='OK',assertion+' operational refusal '+canonical(actual))
    require(canonical(actual['result'])==canonical(expected),assertion+' expected='+canonical(expected)+' actual='+canonical(actual))
    if secondary:
        require(canonical(actual['secondary'])==canonical(expected),assertion+' A1 secondary difference')


def frozen(binary, fixtures, expected):
    answers = run(binary,list(fixtures.values()))
    for name,answer in zip(fixtures,answers):
        compare(answer,expected[name],'NORMALIZE '+name)
    print('NORMALIZE expected=178/178 reference=178/178',flush=True)
    return dict(zip(fixtures,answers))


def differential(binary, seed, total, oracle):
    require(total>0,'empty generated corpus')
    seen=set()
    generator = iter(CASES.generated(seed,total))
    for start in range(0,total,64):
        group = [next(generator) for _ in range(min(64,total-start))]
        answers = run(binary,group,buffer=4096 if start%128==0 else 8388608,fan_in=3 if start%128==0 else 16)
        for i,(fixture,answer) in enumerate(zip(group,answers)):
            expected=reference(fixture,oracle)
            compare(answer,expected,f'GENERATED[{start+i}] input='+canonical(fixture))
            data,close,errors=CASES.encode(fixture)
            key=(hashlib.sha256(data).digest(),close,errors)
            require(key not in seen,'duplicate generated history')
            seen.add(key)
    print(f'GENERATED total={total} differences=0',flush=True)



def loaded_blocks(binary, oracle):
    fixtures=list(CASES.loaded_block_cases())
    for buffer,fan in ((224,2),(4096,3),(8388608,16)):
        for fixture,actual in zip(fixtures,run(binary,fixtures,buffer=buffer,fan_in=fan)):
            expected=reference(fixture,oracle)
            compare(actual,expected,'LOADED_BLOCK '+fixture['id'])
            require(expected.get('reason')=='SEQUENCE_DUPLICATE','loaded-block witness admission')
            print('LOADED_BLOCK case='+fixture['id']+' buffer='+str(buffer)+' reason='+expected['reason']+' PASS',flush=True)
    print(f'LOADED_BLOCK cases={len(fixtures)} configurations=3 differences=0',flush=True)


def round2_coverage(binary, oracle, seed):
    counters=dict(prefix_category_1=0,prefix_category_3=0,wide_valid=0,wide_exits=0,wide_exceptional=0)
    prefixes=list(CASES.prefix_settings(seed))
    for (category,fixture),answer in zip(prefixes,run(binary,[f for _,f in prefixes],buffer=224,fan_in=2)):
        compare(answer,reference(fixture,oracle),'GENERATED strict-prefix '+fixture['id'])
        if answer['result'].get('reason')=='SETTINGS_CHANGED':
            counters['prefix_category_'+str(category)]+=1
    wide=list(CASES.wide_stamps(seed))
    for fixture,answer in zip(wide,run(binary,wide,buffer=224,fan_in=2)):
        compare(answer,reference(fixture,oracle),'GENERATED wide-stamps '+fixture['id'])
        result=answer['result']
        if result['status']=='VALID':
            for life in result['lifetimes']:
                stamps=[oracle.observation_stamp(r) for r in life['observations']]
                counters['wide_valid']+=max(stamps)-min(stamps)>=2**63
            exits=[life['exit_stamp'] for life in result['lifetimes'] if life['exit_stamp'] is not None]
            counters['wide_exits']+=bool(exits) and max(exits)-min(exits)>=2**63
        elif result.get('reason')=='SEQUENCE_DUPLICATE' and answer['sorted']>2*(len(fixture['records'])-1):
            counters['wide_exceptional']+=1
    require(all(counters.values()),'COVERAGE round2 missing: '+canonical(counters))
    print('GENERATED_ROUND2 '+ ' '.join(f'{k}={v}' for k,v in counters.items())+' differences=0',flush=True)


def observed_reference(data, oracle, writer=('OK',0)):
    """Observe the unchanged S oracle's fault sets and prepared projection.

    K's reader oracle uses this same tracing technique. No reference source or
    return value is edited, and no completion record is synthesized. Source
    hash/unique-line anchors are qualified before this is used.
    """
    lines=(CONTRACT/'reference/validate.py').read_text().splitlines()
    checkpoints={}
    for key,anchor in (('local','    active = {}'),('text','    terminals = [')):
        found=[i for i,line in enumerate(lines,1) if line.startswith(anchor)]
        if len(found)!=1:
            raise Infrastructure('reference observation anchor '+key)
        checkpoints[found[0]]=key
    observed={}
    def trace(frame,event,arg):
        if frame.f_code is not oracle.validate_bytes.__code__:
            return None
        if event=='line' and frame.f_lineno in checkpoints:
            observed[checkpoints[frame.f_lineno]]=set(frame.f_locals['faults'])
        if event=='return':
            observed['all']=set(frame.f_locals.get('faults',{'MALFORMED_INPUT'}))
            observed['locals']=dict(frame.f_locals)
        return trace
    previous=sys.gettrace();sys.settrace(trace)
    try:
        oracle.validate_bytes(data,*writer)
    finally:
        sys.settrace(previous)
    return observed


def prefix_reference(data, W, writer, oracle):
    if len(data)%64:
        return oracle.invalid('MALFORMED_INPUT')
    all_facts=observed_reference(data,oracle)
    faults=set(all_facts['text'])
    chosen=[]
    for offset in range(0,len(data),64):
        raw=data[offset:offset+64]
        fields=dict(zip(oracle.FIELDS,oracle.WIRE.unpack(raw)))
        if fields['kind'] in oracle.RUN or (fields['kind'] in oracle.PROCESS and oracle.observation_stamp(fields)<W):
            chosen.append(raw)
    selected=observed_reference(b''.join(chosen),oracle)
    faults |= selected['all']-{'UNFINISHED','WRITER_STATUS_UNKNOWN','WRITER_CLOSE_FAILED'}
    for reason in oracle.REASONS:
        if reason in faults:
            return oracle.invalid(reason)
    state=selected['locals'];records=state['records']
    return dict(status='VALID',lifetimes=state['lifetimes'],run=dict(
        writer_close_status=writer[0],writer_write_errors=writer[1],nice_opt_in=bool(state['opt_ins']),
        test_only_kinds_present=any(r['kind'] in oracle.DIAGNOSTICS for r in records),
        records=[r for r in records if r['kind'] in oracle.RUN]))


def text_exit_coverage(binary, oracle, seed):
    counters=dict(multichunk_keys=0,interleaved_phases=0,repeated_messages=0,text_multipass=0,
                  late_exits=0,early_exits=0,exit_only_lifetimes=0,reuse_chain_64=0,
                  doubled_exit_refusals=0,repeated_invalidations=0,unterminated_invalidations=0)
    fixtures=list(CASES.text_exit_stress(seed));previous=None
    answers=run(binary,[f for _,f in fixtures],buffer=224,fan_in=2)
    for (feature,fixture),answer in zip(fixtures,answers):
        compare(answer,reference(fixture,oracle),'TEXT_EXIT_STRESS '+fixture['id'])
        result=answer['result']
        if result['status']=='INVALID':
            if feature=='double-exit' and result['reason']=='LIFETIME_AMBIGUOUS' and previous=='VALID':
                counters['doubled_exit_refusals']+=1
            if feature=='invalid-text' and result['reason']=='RUN_INVALID_RECORD':
                counters['repeated_invalidations']+=1
            if feature=='unterminated' and result['reason']=='FIELD_COMBINATION' and previous=='RUN_INVALID_RECORD':
                counters['unterminated_invalidations']+=1
            previous=result['reason'];continue
        previous='VALID'
        data=CASES.encode(fixture)[0]
        physical=[dict(zip(CASES.FIELDS,CASES.WIRE.unpack(data[i:i+64]))) for i in range(0,len(data),64)]
        positions={canonical(r):i for i,r in enumerate(physical)}
        by_pid={}
        for life in result['lifetimes']:
            by_pid.setdefault(life['pid'],[]).append(life)
            rows=life['observations'];exit_rows=[r for r in rows if r['kind']==50]
            other=[r for r in rows if r['kind']!=50]
            counters['exit_only_lifetimes']+=bool(exit_rows) and not other
            if exit_rows and other:
                counters['early_exits']+=positions[canonical(exit_rows[0])]<min(positions[canonical(r)] for r in other)
        for lives in by_pid.values():
            counters['reuse_chain_64']+=len(lives)>=64 and [l['lifetime_index'] for l in lives]==list(range(len(lives)))
            for life,next_life in zip(lives,lives[1:]):
                end=[r for r in life['observations'] if r['kind']==50]
                first=[r for r in next_life['observations'] if r['kind']!=50]
                if end and first:
                    counters['late_exits']+=positions[canonical(end[0])]>min(positions[canonical(r)] for r in first)
        # Count complete messages assembled from returned bytes, per actual key.
        messages={};active={}
        for r in result['run']['records']:
            if r['kind']!=71:
                continue
            key=(r['kind'],r['val'],r['flags']&3)
            raw=struct.pack('<4Q',*(r[f] for f in CASES.PAYLOAD))
            value=active.get(key,b'')+raw.split(b'\0',1)[0]
            if b'\0' in raw:
                messages.setdefault(key,[]).append(value);active.pop(key,None)
            else:
                active[key]=value
        require(not active,'TEXT_EXIT_STRESS output has incomplete message')
        counters['multichunk_keys']+=sum(any(len(v)>=32 for v in values) for values in messages.values())
        counters['repeated_messages']+=sum(len(values)>1 for values in messages.values())
        counters['interleaved_phases']+=all((71,2,phase) in messages for phase in (1,2))
        counters['text_multipass']+=answer['phase_opens'][1]>=4 and any(len(v)>=32 for values in messages.values() for v in values)
    require(all(counters.values()),'COVERAGE text/exit missing: '+canonical(counters))
    print('TEXT_EXIT_STRESS streams='+str(len(fixtures))+' '+ ' '.join(f'{k}={v}' for k,v in counters.items())+' differences=0',flush=True)


def priorities(binary, oracle):
    counts={2:0,3:0};infeasible=0;streams=0;records=0
    lines=(CONTRACT/'CONTRACT.md').read_text().splitlines()
    group=[];wanted=[]
    def flush():
        for actual,(names,order,expected) in zip(run_bytes(binary,group,buffer=224,fan_in=2),wanted):
            compare(actual,expected,'PRIORITY '+','.join(names)+' order='+str(order))
        group.clear();wanted.clear()
    for names,impossible in CASES.priority_combinations(oracle.REASONS):
        if impossible:
            citations=[]
            for clause in impossible[0]:
                matches=[(i,line) for i,line in enumerate(lines,1) if clause in line]
                require(len(matches)==1,'priority exclusion contract anchor '+clause)
                i,line=matches[0];citations.append(f'CONTRACT.md:{i} '+line.strip())
            print('PRIORITY_INFEASIBLE '+','.join(names)+' :: '+' ; '.join(citations),flush=True)
            infeasible+=1;continue
        counts[len(names)]+=1
        for order in (False,True):
            data,close,errors=CASES.priority_stream(names,order)
            expected=oracle.validate_bytes(data,close,errors)
            # Establish co-occurrence from the unchanged reference's collected
            # faults, including masked lower-priority reasons. Framing returns
            # immediately, so check the underlying complete records separately.
            complete=data[:-1] if 'MALFORMED_INPUT' in names else data
            observed=observed_reference(complete,oracle,(close,errors))['all']
            if 'MALFORMED_INPUT' in names:
                observed.add('MALFORMED_INPUT')
            require(set(names)<=observed,'PRIORITY missing co-occurring faults '+canonical([names,sorted(observed)]))
            require(expected.get('reason')==names[0],'PRIORITY unexpected reference winner '+canonical([names,expected]))
            group.append((data,close,errors));wanted.append((names,order,expected))
            streams+=1;records+=len(data)//64
            if len(group)==64:
                flush()
    if group:
        flush()
    require(counts=={2:227,3:1464} and infeasible==80,'PRIORITY incomplete enumeration')
    print(f'PRIORITY pairs={counts[2]} triples={counts[3]} infeasible={infeasible} differences=0',flush=True)
    print(f'PRIORITY_STREAMS streams={streams} records={records} orders=2',flush=True)


CHECKPOINT_HASHES = {
    'reader.py':'a711f3a4272c6143622574783bd1800dce3369bf0381634fd7c108b2b0e2f06e',
    'stream_validate.py':'02229107c22a310ac04591457aa507c8038ec9882bc93ed1595a527b1c04470e',
}


def checkpoint_reference(directory):
    if directory is None:
        directory=ROOT/'contracts/pure-checkpoint-v1/reference'
    for name,digest in CHECKPOINT_HASHES.items():
        path=directory/name
        if not path.is_file():
            raise Infrastructure('missing checkpoint reference '+str(path)+'; --checkpoint-reference <dir> is mandatory')
        actual=hashlib.sha256(path.read_bytes()).hexdigest()
        require(actual==digest,'checkpoint reference hash differs '+name)
        print('CHECKPOINT_REFERENCE file='+name+' sha256='+actual,flush=True)
    # reader.py imports its sibling by its upstream name. Bind that exact
    # pinned module for the import, without searching arbitrary sys.path entries.
    previous=sys.modules.get('stream_validate')
    sys.modules['stream_validate']=module(directory/'stream_validate.py','p4_checkpoint_stream')
    try:
        return module(directory/'reader.py','p4_checkpoint_reader')
    finally:
        if previous is None:
            del sys.modules['stream_validate']
        else:
            sys.modules['stream_validate']=previous


def local_masks(binary, raws):
    proc=subprocess.run([str(binary),'--local-masks'],input=b''.join(raws),capture_output=True,timeout=HANG_TIMEOUT)
    if proc.returncode or proc.stderr:
        raise Infrastructure('LOCAL_MASKS protocol/crash '+str(proc.returncode))
    try:
        masks=[int(line) for line in proc.stdout.splitlines()]
    except ValueError as error:
        raise Infrastructure('LOCAL_MASKS malformed output') from error
    require(len(masks)==len(raws),'LOCAL_MASKS missing records')
    return masks


def checkpoint_prefixes(binary, reader, seed, total=8192):
    cases=list(CASES.checkpoint_prefixes(seed,total))
    pairs=list(CASES.checkpoint_pairs())
    for name,feature,control in pairs:
        cases.extend([(name,*feature),(name+'-removed',*control)])
    counters=dict.fromkeys(('excluded_flag8_seq_not1','excluded_seq1_no_flag8',
                           'inside_flag8_seq_not1','inside_seq1_no_flag8',
                           'excluded_kind','excluded_field','excluded_reserved'),0)
    masks_checked=0;verdicts=[]
    for start in range(0,len(cases),64):
        group=cases[start:start+64]
        answers=run_bytes(binary,[(data,close,errors) for _,data,close,errors,_ in group],
                          mode=1,W=[W for *_,W in group],secondary=False)
        for (name,data,close,errors,W),actual in zip(group,answers):
            expected=reader.prefix_valid(data,W)
            valid=actual['result']['status']=='VALID'
            require(valid==expected,'PREFIX_REFERENCE verdict '+name+' W='+str(W))
            verdicts.append(actual['result'])
        raws=[data[i:i+64] for _,data,_,_,_ in group for i in range(0,len(data),64)]
        masks=local_masks(binary,raws)
        repairs=[];metadata=[];index=0
        for name,data,close,errors,W in group:
            for i in range(0,len(data),64):
                raw=data[i:i+64];mask=masks[index];index+=1;masks_checked+=1
                faults=reader.stream_faults(raw)[0]
                expected_mask=sum(1<<(reader.S.REASONS.index(f)+1) for f in faults)
                require(mask==expected_mask and (mask==0)==reader.locally_valid(raw),
                        'PREFIX_REFERENCE local mask '+name+' ordinal='+str(i//64)+
                        ' expected='+str(expected_mask)+' actual='+str(mask))
                r=dict(zip(reader.S.FIELDS,reader.S.WIRE.unpack(raw)))
                inside=r['kind'] in reader.S.PROCESS and reader.S.observation_stamp(r)<W
                key=None
                fixed=dict(r)
                if 'FIRST_FLAG' in faults:
                    fixed['flags']=(r['flags']&~8)|(8 if r['seq']==1 else 0)
                    key=('inside' if inside else 'excluded')+('_seq1_no_flag8' if r['seq']==1 else '_flag8_seq_not1')
                elif not inside and r['ts']>=W:
                    if 'UNKNOWN_KIND' in faults:
                        key='excluded_kind';fixed=dict(zip(CASES.FIELDS,CASES.WIRE.unpack(CASES.encode(CASES.fixture([CASES.point(7,1,r['ts'])]))[0])))
                    elif 'RESERVED_FLAG' in faults and r['kind'] in reader.S.PROCESS:
                        key='excluded_reserved';fixed['flags'] &= reader.S.MASKS[r['kind']]
                    elif 'FIELD_COMBINATION' in faults and r['kind']==32:
                        key='excluded_field';fixed['end']=fixed['ts']
                if key:
                    repaired=CASES.WIRE.pack(*(fixed[f] for f in CASES.FIELDS))
                    repairs.append(repaired);metadata.append((key,reader.locally_valid(repaired),name.startswith('random-prefix-')))
        for (key,trusted,random_case),mask in zip(metadata,local_masks(binary,repairs)):
            # Coverage requires the product mask to separate the feature from
            # its removal, and the checkpoint reference to trust that removal.
            if random_case:
                counters[key]+=trusted and mask==0
    require(total>=8192 and all(counters.values()),'PREFIX_REFERENCE missing coverage '+canonical(counters))
    offset=total
    named={}
    for name,feature,control in pairs:
        a,b=verdicts[offset:offset+2];offset+=2
        av=a['status']=='VALID';bv=b['status']=='VALID'
        if name.startswith(('excluded','inside')) or name=='R08_2_text_cut_by_B':
            reached=not av and bv
        elif name=='R08_3_strict_end_selection':
            reached=av and bv and len(a['lifetimes'])==0 and len(b['lifetimes'])==1
        elif name=='R08_5_terminal_absent':
            reached=av and bv and not a['run']['records'] and any(r['kind']==78 for r in b['run']['records'])
        elif name=='R08_5_terminal_present':
            reached=av and bv and any(r['kind']==78 for r in a['run']['records']) and not b['run']['records']
        else:
            reached=av and not bv
        named[name]=int(reached)
        require(reached,'PREFIX_REFERENCE feature-removal control '+name)
        label='R08_1_'+name if name.startswith(('excluded','inside')) else name
        print('PREFIX_RULE name='+label+' feature='+a['status']+' control='+b['status']+' PASS',flush=True)
    print('PREFIX_COVERAGE '+' '.join(f'{k}={v}' for k,v in counters.items())+
          ' text_complete='+str(named['R08_2_text_complete_before_B'])+
          ' text_cut='+str(named['R08_2_text_cut_by_B'])+
          ' terminal_present='+str(named['R08_5_terminal_present'])+
          ' terminal_absent='+str(named['R08_5_terminal_absent'])+
          ' feature_removal_controls='+str(sum(named.values()))+' masks='+str(masks_checked),flush=True)
    print(f'PREFIX_REFERENCE cases={len(cases)} verdict_differences=0 mask_differences=0',flush=True)


def prefixes(binary, fixtures, oracle):
    cases=[]
    for fixture in fixtures.values():
        try:
            data,close,errors=CASES.encode(fixture)
        except CASES.Malformed:
            continue
        for W in (0,1,15,2**64-1):
            cases.append((data,close,errors,W))
    # Every preceding record is subject to local grammar, including FIRST_FLAG.
    extra=[CASES.fixture([CASES.point(first=False)],'ERROR',None),
           CASES.fixture([dict(kind=20,pid=1,seq=1,flags=24,ts=1,end=100,val=1)]),
           CASES.fixture([dict(kind=2,pid=1,ts=2,flags=16)]),
           CASES.fixture([dict(kind=2,pid=1,ts=100),dict(kind=71,val=4,flags=17,text='nice=-10;optin=1')]),
           CASES.fixture([dict(kind=53,pid=1,seq=1,flags=16|8|32|2048,ts=1,end=100,val=1)],'UNKNOWN',None)]
    for fixture in extra:
        for W in (0,1,2,100,101):
            cases.append((*CASES.encode(fixture),W))
    for start in range(0,len(cases),64):
        group=cases[start:start+64]
        answers=run_bytes(binary,[(data,close,errors) for data,close,errors,_ in group],
                          mode=1,W=[W for *_,W in group],secondary=False,short=7)
        for (data,close,errors,W),answer in zip(group,answers):
            compare(answer,prefix_reference(data,W,(close,errors),oracle),'PREFIX W='+str(W),secondary=False)
    print(f'PREFIX checks={len(cases)} strict_selection=PASS dependencies=PASS all_pre_B_grammar=PASS',flush=True)
    print('PREFIX_MODE PASS',flush=True)


def coverage(binary, fixtures, baseline, oracle):
    counters={reason:0 for reason in oracle.REASONS}
    counters.update(dict.fromkeys(('VALID','diagnostics_only','reused_pid','duplicate_diagnostics','opt_in','tie_order'),0))
    for kind in (70,71,73,77,78,79):
        counters['run_'+str(kind)]=0
    for name,answer in baseline.items():
        result=answer['result']
        if result['status']=='INVALID':
            counters[result['reason']]+=1;continue
        counters['VALID']+=1
        counters['opt_in']+=result['run']['nice_opt_in']
        for r in result['run']['records']:
            counters['run_'+str(r['kind'])]+=1
        pids=[life['pid'] for life in result['lifetimes']]
        counters['reused_pid']+=len(pids)-len(set(pids))
        data=CASES.encode(fixtures[name])[0]
        physical=[dict(zip(CASES.FIELDS,CASES.WIRE.unpack(data[i:i+64]))) for i in range(0,len(data),64)]
        for life in result['lifetimes']:
            rows=life['observations']
            counters['diagnostics_only']+=not any(r['seq'] for r in rows)
            diag=[canonical(r) for r in rows if r['kind'] in oracle.DIAGNOSTICS]
            counters['duplicate_diagnostics']+=len(diag)-len(set(diag))
            for left,right in zip(rows,rows[1:]):
                if (left['seq'] and right['seq'] and oracle.observation_stamp(left)==oracle.observation_stamp(right)
                        and physical.index(left)>physical.index(right)):
                    counters['tie_order']+=1
    # The frozen tied-order scenario has a separate supplemental witness where
    # physically reversed positive sequences share a stamp.
    tie=CASES.fixture([CASES.point(7,2,3,False),CASES.point(7,1,3),CASES.terminal()])
    actual=run(binary,[tie])[0];expected=reference(tie,oracle);compare(actual,expected,'COVERAGE tie')
    require([r['seq'] for r in actual['result']['lifetimes'][0]['observations']]==[1,2],'tie not reached')
    counters['tie_order']+=1
    # A raw-only lifetime must be present in the returned object.
    diag=CASES.fixture([dict(kind=2,pid=7,ts=1,end=123,val=456)]*2+[CASES.terminal()])
    answer=run(binary,[diag])[0];compare(answer,reference(diag,oracle),'COVERAGE diagnostics')
    rows=answer['result']['lifetimes'][0]['observations']
    require(len(rows)==2 and rows[0]==rows[1],'duplicate diagnostics not retained')
    counters['diagnostics_only']+=1;counters['duplicate_diagnostics']+=1
    require(all(counters.values()),'COVERAGE missing: '+canonical(counters))
    pairs=list(CASES.priority_pairs());require(len(pairs)==21,'priority pair count')
    for high,low,before,after in pairs:
        expected=[oracle.validate_bytes(*given) for given in (before,after)]
        require([e.get('reason') for e in expected]==[high,low],f'priority witness {high}/{low}: '+canonical(expected))
        for answer,wanted in zip(run_bytes(binary,[before,after]),expected):
            compare(answer,wanted,'PRIORITY '+high+'/'+low)
    # Removing a full-message terminator must expose the assembly field fault;
    # changing a setting while retaining legal bytes must expose change logic.
    for rows in (CASES.text(72,0,1,b'x'*32),
                 CASES.text(71,3,1,'none')+CASES.text(71,3,2,'voluntary')):
        before=CASES.fixture(rows+[CASES.terminal()])
        after=CASES.fixture(rows[:-1]+[CASES.terminal()])
        wanted=[reference(f,oracle) for f in (before,after)]
        require(canonical(wanted[0])!=canonical(wanted[1]),'feature-removal witness did not separate')
        for actual,expected in zip(run(binary,[before,after]),wanted):
            compare(actual,expected,'TEXT feature removal')
    print('COVERAGE '+ ' '.join(f'{key}={value}' for key,value in counters.items())+' priority_pairs=21 text_pairs=2',flush=True)
    print('COVERAGE required_zero=0',flush=True)


def scale_one(binary, shape, count):
    proc=subprocess.run([str(binary),'--scale',shape,str(count),str(binary.parent/'scratch')],
                        capture_output=True,text=True,timeout=HANG_TIMEOUT,cwd=binary.parent)
    if proc.returncode or proc.stderr:
        raise Infrastructure(f'SCALE {shape}/{count} exit={proc.returncode}: '+proc.stdout+proc.stderr)
    stats=json.loads(proc.stdout);N=stats['records'];log=math.ceil(math.log2(N+2))
    require(N==count+1 and stats['payloads']==(0 if shape in ('duplicate_regression','regressing_lifetimes_3','regressing_lifetimes_10') else count),
            'SCALE full payload/multiplicity')
    require(0<stats['visits']<=16*N+32,'SCALE ordinary visit bound')
    require(0<stats['comparisons']<=64*N*log,'SCALE sorter comparison bound')
    require(0<stats['sorted']<=4*N,'SCALE sorted record bound')
    require(stats['own_calls']>0 and stats['sort_calls']>0 and
            stats['descriptor_calls']==stats['own_calls']+stats['sort_calls'],'SCALE descriptor instrumentation')
    if shape.startswith('regressing_lifetimes_'):
        require(stats['exceptional_lifetimes']==count//int(shape.rsplit('_',1)[1]) and stats['exceptional_lifetimes']>0,
                'SCALE exceptional pass not entered for every regressing lifetime')
    print('SCALE shape='+shape+' '+ ' '.join(f'{key}={value}' for key,value in stats.items())+
          f' bounds_visits={16*N+32} bounds_comparisons={64*N*log} bounds_descriptor_calls={0.1*N+256:.1f}'+
          f' bounds_sorted={4*N} bounds_peak=10000000'+
          f' load_average={os.getloadavg()[0]:.6f} sorted_per_input={stats["sorted"]/N:.6f} descriptor_calls_per_input={stats["descriptor_calls"]/N:.6f}',flush=True)
    require(stats['descriptor_calls']<=0.1*N+256,
            f'SCALE_COUNTERS descriptor-call bound: own={stats["own_calls"]} sorter={stats["sort_calls"]} '+
            f'total={stats["descriptor_calls"]} bound={0.1*N+256:.1f}')
    require(0<stats['peak']<10000000,'SCALE bounded charged bytes')
    return stats


def scales(binary, *, long=False):
    for shape in ('reverse','diagnostics','dense','late_exit','duplicate_regression','regressing_lifetimes_3','regressing_lifetimes_10'):
        for count in ((100000,1000000,200000,400000) if long else (100000,1000000)):
            if shape=='regressing_lifetimes_3':
                count=count//3*3
            scale_one(binary,shape,count)
    # Tiny buffers force spill boundaries through complete ties and text keys.
    rows=[CASES.point(7,seq,1,seq==1) for seq in range(257,0,-1)]
    texts=CASES.text(71,2,1,b'x'*8192)
    mixed=[]
    for a,b in zip(rows,texts):
        mixed.extend((a,b))
    fixture=CASES.fixture(mixed+[CASES.terminal()])
    oracle=module(CONTRACT/'reference/validate.py','p4_scale_oracle')
    answer=run(binary,[fixture],buffer=224,fan_in=2)[0]
    compare(answer,reference(fixture,oracle),'MULTIPASS long interleaved text')
    require(all(answer['phase_opens'][p]>=4 for p in (1,2,3)),
            'MULTIPASS three merge passes missing: '+canonical(answer['phase_opens']))
    print('MULTIPASS phase_opens='+canonical(answer['phase_opens'])+' full_objects=PASS text_bytes=8192',flush=True)
    a=CASES.text(71,1,1,b'1'*131072)
    same=CASES.text(71,1,2,b'1'*131072)
    changed=CASES.text(71,1,2,b'1'*131071+b'2')
    for label,b in (('equal',same),('late-change',changed)):
        fixture=CASES.fixture([r for pair in zip(a,b) for r in pair]+[CASES.terminal()])
        answer=run(binary,[fixture],buffer=4096,fan_in=3)[0]
        compare(answer,reference(fixture,oracle),'LONG_SETTINGS '+label)
    print('LONG_SETTINGS bytes=131072 exact_blocks=PASS late_byte_conflict=PASS',flush=True)
    print('SCALE_COUNTERS PASS',flush=True)


def resources(binary):
    api=subprocess.run([str(binary),'--api-test'],capture_output=True,text=True,timeout=HANG_TIMEOUT)
    require(api.returncode==0 and api.stdout=='API PASS\n' and not api.stderr,'API sentinel checks')
    fixture=CASES.fixture([CASES.point(7,i,1,i==1) for i in range(8,0,-1)]+
                         CASES.text(71,2,1,b'x'*64)+[CASES.terminal()])
    options=dict(buffer=224,fan_in=2)
    baseline=run(binary,[fixture],**options)[0]
    require(baseline['exec']=='OK' and baseline['result']['status']=='VALID','resource baseline')
    peak=baseline['peak']
    require(run(binary,[fixture],limit=peak,**options)[0]['exec']=='OK','exact-fit allowance')
    require(run(binary,[fixture],limit=peak-1,**options)[0]['exec']=='LIMIT','one-byte-under allowance')
    allocation_checks=0
    for code,name in ((1,'LIMIT'),(2,'OOM'),(5,'CANCELLED')):
        for index in range(baseline['allocations']):
            answer=run(binary,[fixture],fail_at=index,alloc_code=code,**options)[0]
            require(answer['exec']==name,f'allocation {index} expected {name}: '+canonical(answer))
            allocation_checks+=1
    io_checks=0
    for kind in range(1,15):
        # Every operation of this multipass witness, including result replay.
        for index in range(1,baseline['final_calls'][kind]+1):
            answer=run(binary,[fixture],io_kind=kind,io_index=index,**options)[0]
            require(answer['triggered'] and answer['exec']==('CANCELLED' if kind==13 else 'IO'),
                    f'IO injection {kind}/{index}: '+canonical(answer))
            io_checks+=1
        if kind in (2,3,8,9):
            for mode in (1,2,3):
                answer=run(binary,[fixture],io_kind=kind,io_mode=mode,**options)[0]
                require(answer['triggered'],'short/EINTR injection not reached')
                if mode==3:
                    require(answer['exec']=='IO','zero transfer treated as success')
                else:
                    compare(answer,baseline['result'],'short/EINTR retry')
    for short in (1,3,7,63):
        compare(run(binary,[fixture],short=short,**options)[0],baseline['result'],'short source read')
    for base in (2**32-2,2**32+4096):
        compare(run(binary,[fixture],origin=base,offset=base+64,**options)[0],baseline['result'],'wide ordinal/offset')
    answer=run(binary,[fixture],io_kind=20,**options)[0]
    require(answer['triggered'] and answer['exec']=='IO','cursor I/O failure publication')
    # Exceptional sequence-sort allocations and I/O must use the same path.
    bad=CASES.fixture([CASES.point(7,1,1),CASES.point(7,2,2,False),CASES.point(7,1,3),CASES.terminal()])
    exceptional=run(binary,[bad],**options)[0]
    require(exceptional['result'].get('reason')=='SEQUENCE_DUPLICATE' and exceptional['sorted']>6,'exceptional sort not reached')
    for index in range(exceptional['allocations']):
        require(run(binary,[bad],fail_at=index,**options)[0]['exec']=='OOM','exceptional allocation injection')
    print(f'RESOURCE allocations={allocation_checks} io_calls={io_checks} exceptional_allocations={exceptional["allocations"]} exact_fit={peak} wide_origins=PASS',flush=True)
    print('RESOURCE PASS',flush=True)


def product_fixtures():
    end=CASES.terminal()
    return {
        **{f['id']: f for f in CASES.loaded_block_cases()},
        'excluded-first-flag':CASES.fixture([dict(kind=50,pid=7,seq=4,flags=24,ts=181,end=181)]),
        'setting-prefix':next(CASES.prefix_settings(202612024))[1],
        'wide-stamp':next(CASES.wide_stamps(202612024)),
        'raw-start':CASES.fixture([CASES.point(7,1,1),dict(kind=50,pid=7,seq=2,flags=16,ts=10,end=10),
                                 dict(kind=20,pid=7,seq=3,flags=16,ts=2,end=11,val=1),end]),
        'tie-tail':CASES.fixture([CASES.point(7,i,1,i==1) for i in range(129,0,-1)]+[end]),
        'ordinal':CASES.fixture([dict(kind=2,pid=7,ts=1,end=i,val=i) for i in range(129)]+[end]),
        'spill-dedup':CASES.fixture([dict(kind=2,pid=7,ts=1,end=123,val=456)]*129+[end]),
        'nonadjacent-duplicate':CASES.fixture([CASES.point(7,1,1),CASES.point(7,3,2,False),
                                             CASES.point(7,2,3,False),CASES.point(7,1,4),end]),
        'lost-fault':CASES.fixture([dict(kind=2,pid=7,ts=1,flags=16),end]),
        'text-key':CASES.fixture([r for pair in zip(CASES.text(71,2,1,b'x'*32),
                                                  CASES.text(71,2,2,b'y'*32)) for r in pair]+[end]),
        'setting-normalized':CASES.fixture(CASES.text(71,1,1,'+1')+[end]),
        'run-order':CASES.fixture([dict(kind=70,flags=16,text='skip counter unavailable'),
                                  dict(kind=73,flags=16,end=5),dict(kind=77,flags=16,ts=100,end=2,val=1),end]),
    }


def mutation_definitions():
    definitions=module(ROOT/'tests/pipeline_p4/mutants.py','p4_mutants')
    names=[m['name'] for m in definitions.MUTANTS]
    require(len(names)==len(set(names)),'duplicate mutation name')
    require({n.split('.')[0] for n in names}=={f'M{i:02}' for i in range(1,192)},'contract mutant IDs differ')
    required={f'M{i:02}':1 for i in range(1,192)}
    required.update(M32=2,M38=3,M56=7,M70=5,M131=4,M139=2,M145=5,M147=2,M160=3)
    for key,count in required.items():
        require(sum(n.split('.')[0]==key for n in names)==count,'missing mutation alternative '+key)
    require(len(definitions.PRODUCT)==15 and
            {m['name'].split('.')[0] for m in definitions.PRODUCT}=={f'P{i:02}' for i in range(1,16)},
            'product mutant count')
    return definitions


def statement_lines(source):
    """Keep generated C statements on separate lines, including mutant bodies.

    This is lexical whitespace only; strings/comments/macros and for headers
    are preserved. GCC checks every temporary computational copy with the same warning flags.
    """
    import re
    tokens = re.findall(r"""^[ \t]*\#(?:[^\n]*\\\n)*[^\n]*|/\*[\s\S]*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|.""",
                        source, re.MULTILINE | re.DOTALL)
    depth = 0
    out = []
    line_start = True
    for token in tokens:
        if line_start and token in (' ', '\t'):
            continue
        if token == '(':
            depth += 1
        elif token == ')':
            depth -= 1
        out.append(token)
        line_start = token.endswith('\n')
        if token == ';' and depth == 0:
            out.append('\n')
            line_start = True
    return ''.join(out)



def mutate(directory, definition):
    sources(directory);(directory/'scratch').mkdir()
    for filename in ('pure_normalize.c','pure_sort.c','adapter.c'):
        path=directory/filename
        path.write_text('void pgwt_p4_mutant_reached(void);\n'+path.read_text())
    path=directory/definition['filename'];text=path.read_text()
    before,after=definition['before'],definition['after']
    edits=list(zip(before,after)) if isinstance(before,list) else [(before,after)]
    for anchor,replacement in edits:
        if text.count(anchor)!=1:
            raise Infrastructure(definition['name']+f' BAD_ANCHOR count={text.count(anchor)}')
        text=text.replace(anchor,replacement,1)
    path.write_text(statement_lines(text) if path.suffix=='.c' else text)
    return build(directory,sanitize=False)


def projection(value, assertion):
    if assertion=='reason':
        return value.get('reason',value.get('status'))
    if assertion=='run':
        return value.get('run')
    if assertion=='nice_opt_in':
        return value.get('run',{}).get('nice_opt_in')
    if assertion=='exit_stamp':
        return [(l['pid'],l['lifetime_index'],l['exit_stamp']) for l in value.get('lifetimes',[])]
    if assertion=='multiplicity':
        return [(l['pid'],l['lifetime_index'],len(l['observations'])) for l in value.get('lifetimes',[])]
    if assertion=='lifetimes':
        return value.get('lifetimes')
    if assertion in ('raw','identity','observations'):
        return value
    raise Infrastructure('unknown intended assertion '+assertion)


def mutant_decision(definition, actual, expected):
    """The sole production kill decision, also exercised by --self-test."""
    name=definition['name'];assertion=definition['assertion']
    if actual['exec']!='OK':
        raise Infrastructure(name+' unrelated execution refusal (not a kill): '+canonical(actual))
    if actual['mutant_reached'] is not True:
        raise Infrastructure(name+' UNREACHED (not a kill)')
    if assertion=='refusal':
        require(actual['checks']['refusal_has_no_payload'] is False,name+' SURVIVED intended=refusal_has_no_payload')
        return
    allowed=set()
    if assertion in ('raw','identity') or name=='M05':
        allowed.add('source_identity_preserved')
    unexpected=[key for key,want in CHECKS.items() if actual['checks'][key]!=want and key not in allowed]
    if unexpected:
        raise Infrastructure(name+' unrelated interface failure '+','.join(unexpected))
    difference=canonical(actual['result'])!=canonical(expected)
    intended=canonical(projection(actual['result'],assertion))!=canonical(projection(expected,assertion))
    if difference and not intended:
        raise Infrastructure(name+' UNRELATED difference (not a kill) intended='+assertion)
    require(difference and intended,name+' SURVIVED intended='+assertion+' expected='+canonical(expected)+' actual='+canonical(actual['result']))


def mutant_run(work, definitions, fixtures, expected, baseline, *, workers=4):
    def evaluate(definition):
        name=definition['name'];witness=definition['witness']
        if witness not in fixtures:
            raise Infrastructure(name+' missing witness '+witness)
        compare(baseline[witness],expected[witness],name+' baseline',secondary=baseline[witness]['secondary'] is not None)
        candidate=mutate(work/name,definition)
        adapter=module(candidate.parent/'cases.py',name+'_adapter')
        # Only the named raw/identity mutant may violate that interface check.
        actual=run(candidate,[fixtures[witness]],adapter=adapter,buffer=224,fan_in=2,
                   inspect_checks=False,**definition.get('options',{}))[0]
        if definition['filename']=='cases.py':
            actual['mutant_reached']=getattr(adapter,'MUTANT_REACHED',False)
        mutant_decision(definition,actual,expected[witness])
        return name+' KILLED witness='+witness+' assertion='+definition['assertion']
    # Each candidate has isolated sources, adapter state and scratch. Publishing
    # shared immutable objects is atomic; output/decisions stay in manifest order.
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        for line in pool.map(evaluate,definitions):
            print(line,flush=True)
    return len(definitions)


def supplemental_checks(binary, oracle, reader):
    supplemental=product_fixtures()
    wanted={name:reference(f,oracle) for name,f in supplemental.items()}
    actual=dict(zip(supplemental,run(binary,list(supplemental.values()),buffer=224,fan_in=2)))
    first=supplemental['excluded-first-flag']
    raw=CASES.encode(first)[0]
    require(not reader.prefix_valid(raw,15) and reader.stream_faults(raw)[1]=={'FIRST_FLAG'},
            'P13 checkpoint-reference witness changed')
    wanted['excluded-first-flag']=oracle.invalid('FIRST_FLAG')
    actual['excluded-first-flag']=run(binary,[first],mode=1,W=15,secondary=False)[0]
    for name in supplemental:
        compare(actual[name],wanted[name],'PRODUCT baseline '+name,secondary=actual[name]['secondary'] is not None)
    print(f'WITNESSES supplemental={len(supplemental)} PASS',flush=True)
    return supplemental,wanted,actual


def mutants(work, binary, fixtures, expected, baseline, oracle, reader, workers=4):
    definitions=mutation_definitions()
    mutant_run(work,definitions.MUTANTS,fixtures,expected,baseline,workers=workers)
    supplemental,wanted,actual=supplemental_checks(binary,oracle,reader)
    mutant_run(work,definitions.PRODUCT,supplemental,wanted,actual,workers=workers)
    print(f'MUTATION_VARIANTS contract={len(definitions.MUTANTS)} product={len(definitions.PRODUCT)}',flush=True)
    print('MUTANTS ids=191 alternatives=ALL product=15 survived=0 invalid=0',flush=True)
    return len(definitions.MUTANTS)+len(definitions.PRODUCT)


def control(work, name, fixtures, expected, baseline, oracle, binary):
    definitions=mutation_definitions()
    base=copy.deepcopy(next(m for m in definitions.MUTANTS if m['name']=='M14'))
    base['name']='CONTROL'
    base['after']='pgwt_p4_mutant_reached();'+base['before']
    if name=='random-prefix-coverage':
        reader=checkpoint_reference(None)
        # Keep every named pair while removing the random generator's faults.
        CASES.checkpoint_prefixes=lambda seed,total: (
            (f'random-prefix-{i}',b'','OK',0,0) for i in range(total))
        checkpoint_prefixes(binary,reader,202612024)
        raise Infrastructure('random prefix coverage control escaped')
    if name in ('skip-position','skip-loaded-bound'):
        prefix='P14.' if name=='skip-position' else 'P15.'
        definition=next(m for m in definitions.PRODUCT if m['name'].startswith(prefix))
        candidate=mutate(work/name,definition)
        loaded_blocks(candidate,oracle)
        raise Infrastructure(name+' control escaped')
    if name=='clean':
        return
    if name=='wrong-expected':
        changed=copy.deepcopy(expected)
        changed['01-two-lifetimes']['lifetimes'][0]['observations'][0]['end']+=1
        frozen(binary,fixtures,changed)
        raise Infrastructure('wrong expected field escaped')
    if name=='empty':
        empty=work/'empty';empty.mkdir();load(oracle,scenario_dir=empty)
        raise Infrastructure('empty loader escaped')
    if name=='bad-anchor':
        base['before']='ABSENT MUTATION ANCHOR'
    elif name=='duplicate-anchor':
        base['before']='return'
    elif name=='build':
        base['after']='THIS IS NOT VALID C;'
    elif name=='crash':
        base['after']='abort();'+base['before']
    elif name=='unreachable':
        base['after']='if (false) pgwt_p4_mutant_reached();'+base['before']
    elif name=='unrelated':
        base.update(filename='adapter.c',witness='20-nice-opt-in-and-diagnostics',assertion='exit_stamp',
                    before='nice ? "true" : "false",test_only ? "true" : "false");',
                    after='(pgwt_p4_mutant_reached(),false) ? "true" : "false",test_only ? "true" : "false");(void)nice;')
    elif name=='block-size':
        base.update(before='#define BLOCK_BYTES 65536u',after='#define BLOCK_BYTES 128u')
        candidate=mutate(work/'block-size',base)
        scale_one(candidate,'reverse',100000)
        raise Infrastructure('small-block descriptor control escaped')
    elif name=='charging':
        base.update(before='void *block=NULL;int rc=config->memory.alloc(config->memory.ctx,charge,&block);',
                    after='void *block=malloc(charge);int rc=0;pgwt_p4_mutant_reached();')
        candidate=mutate(work/'charging',base)
        run(candidate,[fixtures['01-two-lifetimes']])
        raise Infrastructure('disabled charging escaped resource checks')
    elif name=='partial-output':
        base.update(filename='driver.c',before='if (!rc) fputs(text,stdout);else fputs("null",stdout);',
                    after='if (!rc) fputs(text,stdout);else fputs("{\\\"private_staged\\\":true}",stdout);')
        candidate=mutate(work/'partial-output',base)
        run(candidate,[fixtures['01-two-lifetimes']],fail_at=0)
        raise Infrastructure('partial publication escaped')
    elif name!='noop':
        raise Infrastructure('unknown control '+name)
    mutant_run(work,[base],fixtures,expected,baseline)


def self_test():
    controls=[('random-prefix-coverage',1,'PREFIX_REFERENCE missing coverage'),
              ('skip-position',1,'LOADED_BLOCK loaded-skip-3-5-400-10'),
              ('skip-loaded-bound',1,'LOADED_BLOCK loaded-skip-600-10-400-10'),
              ('clean',0,'NORMALIZE expected=178/178'),('noop',1,'SURVIVED'),
              ('wrong-expected',1,'NORMALIZE 01-'),('empty',1,'empty corpus rejected'),
              ('bad-anchor',2,'BAD_ANCHOR'),('duplicate-anchor',2,'BAD_ANCHOR'),
              ('build',2,'BUILD_ERROR'),('crash',2,'CRASH/PROTOCOL'),
              ('unreachable',2,'UNREACHED'),('unrelated',2,'UNRELATED'),
              ('charging',1,'RESOURCE cleanup/accounting'),('partial-output',1,'partial output on failure'),
              ('block-size',1,'SCALE_COUNTERS descriptor-call bound')]
    def evaluate_control(item):
        name,wanted,marker=item
        proc=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),'--control',name],
                            capture_output=True,text=True,timeout=HANG_TIMEOUT,cwd=ROOT)
        require(proc.returncode==wanted and marker in proc.stdout and ' KILLED ' not in proc.stdout,
                f'SELF_TEST {name} wanted={wanted} actual={proc.returncode}: '+proc.stdout+proc.stderr)
        lines=[]
        if name in ('random-prefix-coverage','skip-position','skip-loaded-bound'):
            for line in proc.stdout.splitlines():
                if line.startswith('FAIL '):
                    if ' actual=' not in line:
                        lines.append('CONTROL '+name+' '+line)
                        continue
                    label,actual=line.split(' actual=',1)
                    answer=json.loads(actual)
                    lines.append('CONTROL '+name+' '+label+' actual='+canonical(answer['result'])+
                                 ' exec='+answer['exec']+' reached='+str(answer['mutant_reached']))
        lines.append(f'CONTROL {name} exit={proc.returncode} PASS')
        return lines
    # Each control owns its compiler inputs and scratch. Decisions and output
    # stay in manifest order while independent child builds use four workers.
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for lines in pool.map(evaluate_control,controls):
            for line in lines:
                print(line,flush=True)
    print('SELF_TEST PASS',flush=True)


REQUEST_FIELDS=set('id stage op source_id input_hex writer selector windows disposition allowance chunk_sizes'.split())


def response_check(value, identifier):
    if type(value) is not dict or set(value)!={'id','exec','result','checks'} or value['id']!=identifier:
        raise Infrastructure('JSONL malformed response')
    require(canonical(value['checks'])==canonical(CHECKS),'JSONL mandatory checks')
    require(value['exec']=='OK' or value['result'] is None,'JSONL partial publication')


def run_candidate(command, requests):
    """P0's unchanged byte-only JSONL S boundary; no named fields bypass C."""
    wire=''.join(canonical(item)+'\n' for item in requests)
    proc=subprocess.run(command,input=wire,capture_output=True,text=True,timeout=HANG_TIMEOUT,cwd=ROOT)
    if proc.returncode:
        raise Infrastructure(f'JSONL candidate exit={proc.returncode}: '+proc.stderr)
    try:
        answers=[json.loads(line) for line in proc.stdout.splitlines()]
    except ValueError as error:
        raise Infrastructure('JSONL malformed output') from error
    if len(answers)!=len(requests):
        raise Infrastructure('JSONL response count')
    for request,answer in zip(requests,answers):
        response_check(answer,request['id'])
    return answers


def candidate_jsonl(binary):
    seen=set()
    for line in sys.stdin:
        value=json.loads(line)
        if (type(value) is not dict or set(value)!=REQUEST_FIELDS or type(value['id']) is not str
                or not value['id'] or value['id'] in seen or type(value['source_id']) is not str
                or not value['source_id'] or value['stage']!='S'
                or value['op'] not in {'evaluate','reset','append','project','close'}
                or any(value[key] is not None for key in ('selector','windows','disposition'))):
            raise Infrastructure('JSONL malformed S request')
        seen.add(value['id']);raw=value['input_hex']
        if type(raw) is not str or len(raw)%2 or any(c not in '0123456789abcdef' for c in raw):
            raise Infrastructure('JSONL malformed bytes')
        data=bytes.fromhex(raw);writer=value['writer'];limit=value['allowance']
        if limit is not None and (type(limit) is not int or limit<=0 or limit>MAX):
            raise Infrastructure('JSONL invalid allowance')
        chunks=value['chunk_sizes']
        if chunks is not None and (type(chunks) is not list or any(type(n) is not int or n<=0 for n in chunks) or sum(chunks)!=len(data)):
            raise Infrastructure('JSONL invalid chunk sizes')
        if value['op']!='evaluate':
            answer=dict(exec='ARGUMENT',result=None,checks=CHECKS)
        elif (type(writer) is not dict or set(writer)!={'writer_close_status','writer_write_errors'} or
              type(writer['writer_close_status']) is not str or writer['writer_close_status'] not in ('OK','ERROR','UNKNOWN') or
              (writer['writer_write_errors'] is not None and not CASES.uint(writer['writer_write_errors'],64))):
            answer=dict(exec='OK',result=dict(CASES.MALFORMED),checks=CHECKS)
        else:
            actual=run_bytes(binary,[(data,writer['writer_close_status'],writer['writer_write_errors'])],
                             limit=1073741824 if limit is None else limit,diagnostics=True)[0]
            answer={key:actual[key] for key in ('exec','result','checks')}
        response=dict(id=value['id'],**answer);response_check(response,value['id'])
        print(canonical(response),flush=True)


def protocol_check(fixtures, expected):
    requests=[];wanted=[]
    for name in ('01-two-lifetimes','03-sequence-gap'):
        data,close,errors=CASES.encode(fixtures[name])
        requests.append(dict(id=name,stage='S',op='evaluate',source_id='source-'+name,input_hex=data.hex(),
                             writer=dict(writer_close_status=close,writer_write_errors=errors),
                             selector=None,windows=None,disposition=None,allowance=None,chunk_sizes=[len(data)]))
        wanted.append(expected[name])
    limited=copy.deepcopy(requests[0]);limited.update(id='limit',allowance=1);requests.append(limited)
    command=[sys.executable,'-B',str(Path(__file__).resolve()),'--candidate']
    answers=run_candidate(command,requests)
    for actual,expect in zip(answers,wanted):
        require(actual['exec']=='OK' and canonical(actual['result'])==canonical(expect),'JSONL S complete comparison')
    require(answers[-1]['exec']=='LIMIT' and answers[-1]['result'] is None,'JSONL allowance')
    print('PROTOCOL stage=S complete_objects=PASS mandatory_checks=PASS',flush=True)

def old_against_new(work, binary, fixtures, seed, total, oracle, reader):
    directory=work/'old';sources(directory);(directory/'scratch').mkdir()
    proc=subprocess.run(['git','show','26935f2b:src/core/pure_normalize.c'],cwd=ROOT,
                        capture_output=True,timeout=HANG_TIMEOUT)
    if proc.returncode:
        raise Infrastructure('old source git show failed: '+proc.stderr.decode(errors='replace'))
    (directory/'pure_normalize.c').write_bytes(proc.stdout)
    old=build(directory)
    counts=dict(streams=0,records=0,frozen=0,round1=0,round2=0,priority=0,prefix_generated=0,semantic_bytes=0)
    def compare_group(label,group,*,raw=False):
        run_group=run_bytes if raw else run
        before_wire=[];after_wire=[]
        before=run_group(old,group,buffer=224,fan_in=2,outputs=before_wire)
        after=run_group(binary,group,buffer=224,fan_in=2,outputs=after_wire)
        require(before_wire==after_wire,'OLD_NEW WHOLE byte difference '+label)
        counts['semantic_bytes']+=sum(map(len,before_wire))
        for fixture,a,b in zip(group,before,after):
            require(a['exec']==b['exec'] and canonical(a['result'])==canonical(b['result']),
                    'OLD_NEW '+label+' execution/result difference')
            counts['streams']+=1;counts[label]+=1
            try:
                data=fixture[0] if raw else CASES.encode(fixture)[0]
                counts['records']+=len(data)//64
            except CASES.Malformed:
                pass  # Logical refusals have no faithfully serialized records.
    compare_group('frozen',list(fixtures.values()))
    pending=[]
    for fixture in CASES.generated(seed,total):
        pending.append(fixture)
        if len(pending)==64:
            compare_group('round1',pending);pending=[]
    if pending:
        compare_group('round1',pending)
    extra=[f for _,f in CASES.prefix_settings(seed)]+list(CASES.wide_stamps(seed))+[f for _,f in CASES.text_exit_stress(seed)]
    for start in range(0,len(extra),64):
        compare_group('round2',extra[start:start+64])
    pending=[]
    for names,impossible in CASES.priority_combinations(oracle.REASONS):
        if impossible:
            continue
        for reverse in (False,True):
            pending.append(CASES.priority_stream(names,reverse))
            if len(pending)==64:
                compare_group('priority',pending,raw=True);pending=[]
    if pending:
        compare_group('priority',pending,raw=True)
    prefix_cases=list(CASES.checkpoint_prefixes(seed,8192))
    for name,feature,control in CASES.checkpoint_pairs():
        prefix_cases.extend([(name,*feature),(name+'-removed',*control)])
    for start in range(0,len(prefix_cases),64):
        compare_group('prefix_generated',[(data,close,errors) for _,data,close,errors,_ in prefix_cases[start:start+64]],raw=True)
    print('OLD_NEW base=26935f2b mode=WHOLE '+ ' '.join(f'{k}={v}' for k,v in counts.items())+' byte_differences=0',flush=True)
    differences=0;fault_counts={}
    for group_start in range(0,len(prefix_cases),64):
        group=prefix_cases[group_start:group_start+64]
        inputs=[(data,close,errors) for _,data,close,errors,_ in group]
        waters=[W for *_,W in group]
        before=run_bytes(old,inputs,mode=1,W=waters,secondary=False)
        after=run_bytes(binary,inputs,mode=1,W=waters,secondary=False)
        for (name,data,close,errors,W),a,b in zip(group,before,after):
            require((b['result']['status']=='VALID')==reader.prefix_valid(data,W),'OLD_NEW new prefix/reference '+name)
            if canonical(a['result'])==canonical(b['result']):
                continue
            chosen=[]
            for start in range(0,len(data),64):
                raw=data[start:start+64];r=dict(zip(reader.S.FIELDS,reader.S.WIRE.unpack(raw)))
                if r['kind'] in reader.S.RUN or (r['kind'] in reader.S.PROCESS and reader.S.observation_stamp(r)<W):
                    chosen.append(raw)
            faults=reader.stream_faults(data)[1] | (reader.stream_faults(b''.join(chosen))[2]-
                    {'UNFINISHED','WRITER_STATUS_UNKNOWN','WRITER_CLOSE_FAILED'})
            require('FIRST_FLAG' in faults,'OLD_NEW unexpected prefix difference '+name+' faults='+canonical(sorted(faults)))
            differences+=1;key=canonical(sorted(faults));fault_counts[key]=fault_counts.get(key,0)+1
            print('OLD_NEW_PREFIX_DIFFERENCE case='+name+' W='+str(W)+' faults='+key,flush=True)
    require(differences>0,'OLD_NEW prefix correction not exercised')
    print('OLD_NEW mode=K_PREFIX cases='+str(len(prefix_cases))+' differences='+str(differences)+
          ' without_first_flag=0 fault_sets='+canonical(fault_counts),flush=True)


def product_checks(work,binary,fixtures,expected,baseline,oracle,reader,args,scale_check):
    return [
        ('differential', lambda: differential(binary,args.seed,args.generated,oracle)),
        ('loaded-blocks', lambda: loaded_blocks(binary,oracle)),
        ('round2-coverage', lambda: round2_coverage(binary,oracle,args.seed)),
        ('protocol', lambda: protocol_check(fixtures,expected)),
        ('prefixes', lambda: prefixes(binary,fixtures,oracle)),
        ('checkpoint-prefixes', lambda: checkpoint_prefixes(binary,reader,args.seed)),
        ('coverage', lambda: coverage(binary,fixtures,baseline,oracle)),
        ('priorities', lambda: priorities(binary,oracle)),
        ('text-exit', lambda: text_exit_coverage(binary,oracle,args.seed)),
        ('resources', lambda: resources(binary)),
        ('build-hooks', lambda: __import__('pipeline_build_hooks').suite(work, 4)),
        ('witnesses', lambda: supplemental_checks(binary,oracle,reader)),
        ('scales', scale_check),
    ]


def full_qualification(work,binary,fixtures,expected,baseline,oracle,reader,args):
    def arm(flag):
        command=[sys.executable,'-B',str(Path(__file__).resolve()),flag,
                 '--round',str(args.round),'--seed',str(args.seed),'--generated',str(args.generated),
                 '--workers',str(args.workers)]
        if args.checkpoint_reference is not None:
            command += ['--checkpoint-reference',str(args.checkpoint_reference)]
        if args.long: command.append('--long')
        return shard_result(flag,command,ROOT)
    # Foreground product (one), scale shard (one), mutant shard (two).
    # Run self-test only after all shards join: never nest four control workers
    # inside concurrent qualification arms.
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        scale_future=pool.submit(arm,'--scales-only')
        mutant_future=pool.submit(arm,'--mutants-only') if args.all else None
        execute_products(product_checks(work,binary,fixtures,expected,baseline,oracle,reader,args,
                                        lambda: collect_shard(scale_future)),args.all,dispatch_product)
        killed=mutation_count(collect_shard(mutant_future),230) if mutant_future else 0
    if args.all: self_test()
    return killed


def dispatch_product(stages, all_mode, invoke):
    # Both modes walk this one product manifest; qualification is added outside it.
    for name, check in stages:
        invoke(name, check)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--checkpoint-reference',type=Path,metavar='DIR')
    parser.add_argument('--prefix-only',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--all',action='store_true')
    parser.add_argument('--workers',type=int,choices=(1,2),default=2,help=argparse.SUPPRESS)
    parser.add_argument('--round',type=int,choices=(1,2,3),default=3)
    parser.add_argument('--seed',type=int,default=202612024)
    parser.add_argument('--generated',type=int)
    parser.add_argument('--long',action='store_true')
    parser.add_argument('--old-against-new',action='store_true',help='migration evidence only, outside the gate')
    parser.add_argument('--self-test',action='store_true')
    parser.add_argument('--fixtures',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--mutants-only',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--scales-only',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--control',help=argparse.SUPPRESS)
    parser.add_argument('--candidate',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--test-mode-completeness',action='store_true',help=argparse.SUPPRESS)
    args=parser.parse_args(argv);started=time.monotonic()
    print_load=not args.candidate
    if print_load:
        print(f'LOAD_AVERAGE start={os.getloadavg()[0]:.6f}',flush=True)
    if args.generated is None:
        args.generated=65536 if args.long else 4096
    mode_complete=False
    try:
        if args.test_mode_completeness:
            verify_modes(product_checks(None,None,None,None,None,None,None,args,lambda: None),dispatch_product)
            return 0
        reader=None
        if not (args.candidate or args.control or args.self_test or args.fixtures):
            reader=checkpoint_reference(args.checkpoint_reference)
        with tempfile.TemporaryDirectory(prefix='pgwt-pipeline-p4-') as tmp:
            work=Path(tmp);oracle=module(CONTRACT/'reference/validate.py','p4_oracle')
            require(hashlib.sha256((CONTRACT/'reference/validate.py').read_bytes()).hexdigest()=='02229107c22a310ac04591457aa507c8038ec9882bc93ed1595a527b1c04470e','reference hash differs')
            fixtures,expected=load(oracle)
            directory=work/'clean';sources(directory);(directory/'scratch').mkdir()
            binary=build(directory)
            if args.candidate:
                candidate_jsonl(binary);return 0
            baseline=frozen(binary,fixtures,expected)
            if args.old_against_new:
                old_against_new(work,binary,fixtures,args.seed,args.generated,oracle,reader)
            elif args.prefix_only:
                checkpoint_prefixes(binary,reader,args.seed)
            elif args.control:
                control(work,args.control,fixtures,expected,baseline,oracle,binary)
            elif args.self_test:
                self_test()
            elif args.scales_only:
                scales(binary,long=args.long)
            elif args.mutants_only:
                mutants(work,binary,fixtures,expected,baseline,oracle,reader,workers=args.workers)
            elif not args.fixtures:
                require(args.generated==(65536 if args.long else 4096),'generated count must match the qualification mode')
                killed=full_qualification(work,binary,fixtures,expected,baseline,oracle,reader,args)
                mode_complete=True
            print(f'WALL_CLOCK seconds={time.monotonic()-started:.3f} load_average={os.getloadavg()[0]:.6f}',flush=True)
            if print_load:
                print(f'LOAD_AVERAGE end={os.getloadavg()[0]:.6f}',flush=True)
        if mode_complete: finish_mode(args.all,killed,230)
        return 0
    except AssertionError as error:
        print('FAIL '+str(error),flush=True);return 1
    except (OSError,ValueError,ImportError,RuntimeError,subprocess.SubprocessError) as error:
        print('INFRASTRUCTURE '+str(error),flush=True);return 2


if __name__=='__main__':
    sys.exit(main())
