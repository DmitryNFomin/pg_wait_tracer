#!/usr/bin/env python3
"""P5 checkpoint reader: exact prefix differential and round-2 qualification.

Exit 0 satisfied, 1 assertion/survivor, 2 infrastructure/build/crash.
All builds, expected-answer caches and mutation copies are outside the checkout.
"""
import argparse
import concurrent.futures
import copy
import hashlib
import functools
import importlib.util
import json
import math
import os
from pathlib import Path
import random
import re
import shlex
import shutil
import struct
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode=True
# Hang detector only, not a budget: allow severe machine contention.
HANG_TIMEOUT = 1800
from pipeline_modes import execute_products, verify_modes, finish_mode, shard_result, collect_shard, mutation_count

ROOT=Path(__file__).resolve().parents[1]
CONTRACT=ROOT/'contracts/pure-checkpoint-v1'
MAX=2**64-1
CHECKS=dict(input_unchanged=True,source_identity_preserved=True,refusal_has_no_payload=True)

class Infrastructure(RuntimeError): pass

def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result);return result

CASES=module(ROOT/'tests/pipeline_p5/cases.py','p5_cases')
STREAM=module(ROOT/'tests/pipeline_p4/cases.py','p5_stream_cases')
FEATURES=module(ROOT/'tests/pipeline_p5/features.py','p5_features')
PROPERTIES=module(ROOT/'tests/pipeline_p5/properties.py','p5_properties')

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)

def require(value,message):
    if not value: raise AssertionError(message)

def reference_load(directory):
    if not directory.is_dir() or not (directory/'reader.py').is_file(): raise Infrastructure('missing checkpoint reference '+str(directory))
    for filename,digest in {'reader.py':'a711f3a4272c6143622574783bd1800dce3369bf0381634fd7c108b2b0e2f06e','stream_validate.py':'02229107c22a310ac04591457aa507c8038ec9882bc93ed1595a527b1c04470e'}.items():
        if hashlib.sha256((directory/filename).read_bytes()).hexdigest()!=digest: raise Infrastructure('reference hash differs '+filename)
    sys.path.insert(0,str(directory))
    try: result=module(directory/'reader.py','p5_oracle')
    finally: sys.path.pop(0)
    return result

@functools.lru_cache(maxsize=16384)
def reference_cached(identity,raw,reader):
    return reader(raw)


def reference(raw,oracle):
    # Stateless logical evaluation. Caches are pure functions of exact bytes;
    # no candidate result or previous-prefix state is passed to the reference.
    return reference_cached(('a711f3a4272c6143622574783bd1800dce3369bf0381634fd7c108b2b0e2f06e','02229107c22a310ac04591457aa507c8038ec9882bc93ed1595a527b1c04470e'),raw,oracle.read_bytes)

def sources(directory):
    directory.mkdir()
    for name in ('pure_checkpoint','pure_normalize','pure_sort','pure_stream'):
        for suffix in ('.h','.c'): shutil.copyfile(ROOT/'src/core'/ (name+suffix),directory/(name+suffix))
    shutil.copyfile(ROOT/'src/core/pure_waits.h',directory/'pure_waits.h')
    for name in ('driver.c','adapter.c','cases.py'): shutil.copyfile(ROOT/'tests/pipeline_p5'/name,directory/name)
    (directory/'scratch').mkdir()

def build(directory):
    compiler=shlex.split(os.environ.get('CC') or 'cc')
    flags=['-std=c11','-O1','-g','-Wall','-Wextra','-Werror','-pedantic','-DPGWT_CHECKPOINT_TEST','-DPGWT_NORMALIZE_TEST','-DPGWT_SORT_TEST']+shlex.split(os.environ.get('CFLAGS',''))
    # Each build uses this machine's compiler. Shared unchanged dependency
    # objects are build products only; expected answers have a separate cache.
    cache=directory.parent/'objects';cache.mkdir(exist_ok=True)
    headers=b''.join(p.name.encode()+p.read_bytes() for p in sorted(directory.glob('*.h')))
    objects=[]
    for name in ('driver.c','pure_checkpoint.c','pure_normalize.c','pure_sort.c','pure_stream.c'):
        content=(directory/name).read_bytes()+headers+canonical(compiler+flags).encode()
        if name=='driver.c': content+=(directory/'adapter.c').read_bytes()
        obj=cache/(hashlib.sha256(content).hexdigest()+'.o')
        if not obj.exists():
            proc=subprocess.run(compiler+flags+['-I'+str(directory),'-c',str(directory/name),'-o',str(obj)],capture_output=True,text=True,timeout=HANG_TIMEOUT)
            if proc.returncode: raise Infrastructure('BUILD_ERROR (not a kill): '+proc.stdout+proc.stderr)
        objects.append(str(obj))
    proc=subprocess.run(compiler+flags+objects+['-o',str(directory/'driver')],capture_output=True,text=True,timeout=HANG_TIMEOUT)
    if proc.returncode: raise Infrastructure('BUILD_ERROR (not a kill): '+proc.stdout+proc.stderr)
    return directory/'driver'

def validate(answer,inspect=True):
    keys={'exec','result','checks','used','peak','allocations','cleanup','triggered','mutant_reached','counters','normalizer','calls','record_count','attempt_count'}
    if type(answer) is not dict or set(answer)!=keys: raise Infrastructure('MALFORMED_OUTPUT envelope')
    if answer['exec'] not in {'OK','LIMIT','OOM','IO','ARGUMENT','CANCELLED'}: raise Infrastructure('MALFORMED_OUTPUT execution')
    for key in ('used','peak','allocations','record_count','attempt_count'):
        if type(answer[key]) is not int or answer[key]<0: raise Infrastructure('MALFORMED_OUTPUT '+key)
    for key in ('cleanup','triggered','mutant_reached'):
        if type(answer[key]) is not bool: raise Infrastructure('MALFORMED_OUTPUT '+key)
    for key,length in (('counters',7),('normalizer',3),('calls',24)):
        if type(answer[key]) is not list or len(answer[key])!=length or any(type(n) is not int or n<0 for n in answer[key]):
            raise Infrastructure('MALFORMED_OUTPUT '+key)
    if type(answer['checks']) is not dict or set(answer['checks'])!=set(CHECKS) or any(type(n) is not bool for n in answer['checks'].values()):
        raise Infrastructure('MALFORMED_OUTPUT checks')
    if inspect: require(canonical(answer['checks'])==canonical(CHECKS),'IDENTITY/nonmutation/refusal checks '+canonical(answer))
    require(answer['used']==0 and answer['cleanup'] is True,'RESOURCE cleanup/accounting '+canonical({k:v for k,v in answer.items() if k!='result'}))
    require(answer['exec']=='OK' or answer['result'] is None,'partial output on failure')
    if answer['exec']=='OK' and type(answer['result']) is not list: raise Infrastructure('MALFORMED_OUTPUT result')
    return answer

def run(binary,inputs,*,limit=1073741824,fail_at=MAX,alloc_code=2,chunk=0,mode=0,io_kind=0,io_index=1,io_mode=0,buffer=8388608,fan_in=16,inspect=False,held=False,lists=None,scale=False,check=True,rendered=False,projects=0):
    wire=bytearray()
    for i,data in enumerate(inputs):
        chunks=[] if lists is None else lists[i]
        h=[len(data),limit,fail_at,alloc_code,chunk,io_kind,io_index,io_mode,mode,buffer,fan_in,inspect,held,len(chunks),scale,projects]
        wire+=struct.pack('<16Q',*h)+struct.pack('<'+'Q'*len(chunks),*chunks)+data
    with tempfile.TemporaryDirectory(prefix='call-',dir=binary.parent/'scratch') as scratch:
        proc=subprocess.run([str(binary),scratch],input=wire,capture_output=True,timeout=HANG_TIMEOUT)
    if proc.returncode: raise Infrastructure(f'CRASH/PROTOCOL exit={proc.returncode} (not a kill): '+proc.stderr.decode(errors='replace'))
    stderr=proc.stderr.decode(errors='replace')
    if any(not x.startswith('RESOURCE_LIMIT limit=') for x in stderr.splitlines()): raise Infrastructure('driver stderr '+stderr)
    try: answers=[json.loads(line) for line in proc.stdout.splitlines()]
    except (ValueError,UnicodeError) as error: raise Infrastructure('MALFORMED_OUTPUT JSON') from error
    if len(answers)!=len(inputs): raise Infrastructure('MALFORMED_OUTPUT count')
    for answer in answers:
        validate(answer,check)
        if answer['exec']=='LIMIT': require('RESOURCE_LIMIT limit=' in stderr,'missing loud resource refusal')
    if rendered:
        # Preserve the literal rendered objects for migration evidence, after
        # the ordinary complete JSON/envelope/resource validation above.
        for answer,line in zip(answers,proc.stdout.splitlines()):
            start=line.index(b'"result":')+len(b'"result":')
            end=line.index(b',"checks":',start)
            answer['_rendered']=line[start:end]
    return answers

def compare(actual,expected,label):
    require(actual['exec']=='OK',label+' execution '+canonical(actual))
    if canonical(actual['result'])!=canonical(expected):
        got=actual['result']
        if type(got) is list and type(expected) is list:
            if len(got)!=len(expected): raise AssertionError(label+f' count expected={len(expected)} actual={len(got)}')
            for i,(a,b) in enumerate(zip(got,expected)):
                if canonical(a)!=canonical(b): raise AssertionError(label+f' result_index={i} expected='+canonical(b)+' actual='+canonical(a))
        raise AssertionError(label+' expected='+canonical(expected)+' actual='+canonical(got))

def load(args,oracle):
    for path in (args.checkpoint_contract,args.checkpoint_reference,args.checkpoint_answers):
        if not path.is_dir(): raise Infrastructure('missing checkpoint location '+str(path))
    for filename in ('CONTRACT.md','MUTANTS.md','expected.json'):
        if not (args.checkpoint_contract/filename).is_file(): raise Infrastructure('missing checkpoint contract file '+filename)
    expected=json.loads((args.checkpoint_contract/'expected.json').read_text())
    paths=sorted((args.checkpoint_contract/'scenarios').glob('*.json'))
    require(paths,'empty corpus rejected')
    require(len(paths)==137 and set(expected)=={p.stem for p in paths},'frozen corpus count/keys')
    fixtures={p.stem:json.loads(p.read_text()) for p in paths};encoded={}
    for name,f in fixtures.items():
        try: encoded[name]=CASES.encode(f,oracle);answer=reference(encoded[name],oracle)
        except oracle.Malformed: answer=oracle.initial_result('MALFORMED_FIXTURE')
        require(canonical(answer)==canonical(expected[name]),'REFERENCE/FROZEN DISAGREE '+name+' input='+canonical(f)+' expected='+canonical(expected[name])+' reference='+canonical(answer))
        for directory in ('answers-sol','answers-sonnet'):
            path=args.checkpoint_answers/directory/(name+'.json')
            if not path.is_file(): raise Infrastructure('missing independent answer '+str(path))
            require(canonical(json.loads(path.read_text()))==canonical(answer),'INDEPENDENT/REFERENCE DISAGREE '+str(path))
    require(len(encoded)==136,'encodable fixture count')
    return fixtures,expected,encoded

def frozen(binary,expected,encoded):
    answers=run(binary,list(encoded.values()),inspect=True)
    baseline=dict(zip(encoded,answers))
    for name in encoded: compare(baseline[name],[expected[name]],'CHECKPOINT '+name)
    # Fixture 76 is intentionally adapter-only: its bool cannot become a wire integer.
    print('CHECKPOINT expected=137/137 reference=137/137',flush=True)
    return baseline

def prefixes(binary,encoded,oracle,workers,properties=None):
    def one(item):
        name,data=item
        actual=run(binary,[data],chunk=1,mode=1,held=True)[0]
        wanted=[reference(data[:i],oracle) for i in range(len(data)+1)]
        compare(actual,wanted,'PREFIX '+name)
        if properties: properties.observe(name,data,range(len(data)+1),actual['result'],wanted)
        compact=[];previous=None
        for result in actual['result']:
            key=canonical(result)
            if key!=previous: compact.append(result);previous=key
        return len(wanted),compact
    # The reference installs a Python trace function per interpreter thread;
    # each thread's sys.settrace is independent. Results are ordered by input.
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        counts=list(pool.map(one,encoded.items()))
    print(f'PREFIX fixtures=136 coverage=EVERY_BYTE differences=0 prefixes={sum(n for n,_ in counts)}',flush=True)
    rng=random.Random(202612025);random_count=0
    for name,data in encoded.items():
        points=[0]
        while points[-1]<len(data): points.append(min(len(data),points[-1]+rng.randint(1,97)))
        chunks=[b-a for a,b in zip(points,points[1:])]
        actual=run(binary,[data],mode=3,lists=[chunks],held=True)[0]
        compare(actual,[reference(data[:i],oracle) for i in points],'CHUNKS '+name)
        random_count+=len(points)
    print(f'CHUNKS fixtures=136 random_snapshots={random_count} empty_projects=PASS held_views=PASS',flush=True)
    return [history for _,history in counts]

GENERATED_FEATURES=('firstflag-excluded','local-excluded','firstflag-post','local-post')


def generated_coverage_assert(counts):
    for key in GENERATED_FEATURES:
        require(counts.get(key,0)>0,'COVERAGE zero=generated:'+key)


def targeted(binary,inputs,oracle):
    names=[*CASES.review_cases(),'trailing-one-byte'];count=0
    for name in names:
        raw=inputs[name];wanted=[reference(raw[:i],oracle) for i in range(len(raw)+1)]
        actual=run(binary,[raw],mode=1,chunk=1,held=True)[0]
        compare(actual,wanted,'TARGETED '+name);count+=len(wanted)
        print(f'TARGETED {name} prefixes={len(wanted)} differences=0',flush=True)
    print(f'TARGETED cases={len(names)} coverage=EVERY_BYTE prefixes={count} differences=0',flush=True)


def differential(binary,seed,total,oracle,workers,long=False,remove_feature=None,properties=None):
    fixtures=list(CASES.generated(seed,total,STREAM));encoded=[CASES.encode(f,oracle) for f in fixtures]
    if remove_feature:
        for i in range(total):
            label,probe=CASES.fault_probe(i,remove_feature)
            if label==remove_feature: encoded[i]=CASES.encode(probe,oracle)
    def one(item):
        index,data=item
        points=list(range(len(data)+1)) if long else CASES.boundaries(data)
        # Sparse boundary checks still feed every byte once; snapshots occur
        # exactly at the independently calculated boundary/CRC/adjacent points.
        chunks=[b-a for a,b in zip(points,points[1:])]
        answer=run(binary,[data],mode=2,lists=[chunks],held=True)[0]
        wanted=[reference(data[:i],oracle) for i in points]
        compare(answer,wanted,f'GENERATED {index} input={data.hex()}')
        if properties:
            properties.observe('generated-'+str(index),data,points,answer['result'],wanted)
            properties.remember('generated-'+str(index),fixtures[index],data,answer['result'][-1],wanted[-1])
        compact=[];previous=None
        for result in answer['result']:
            key=canonical(result)
            if key!=previous: compact.append(result);previous=key
        label,_=CASES.fault_probe(index)
        counts={key:0 for key in GENERATED_FEATURES}
        if label:
            result=answer['result'][-1]
            intended=(result['certificate']['reason']=='STREAM_PREFIX_INVALID' and result['cut']['checkpoint']==1
                      if label.endswith('excluded') else
                      result['certificate']['status']=='CHECKED' and result['cut']['checkpoint']==1)
            counts[label]+=bool(intended)
        return compact,counts
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        results=[]
        for i,result in enumerate(pool.map(one,enumerate(encoded)),1):
            results.append(result)
            if long and i%1024==0: print(f'GENERATED_PROGRESS completed={i}/{total}',flush=True)
    print(f'GENERATED total={total} differences=0',flush=True)
    if long: print(f'GENERATED_PREFIX coverage=EVERY_BYTE differences=0 prefixes={sum(len(raw)+1 for raw in encoded)}',flush=True)
    counts={key:sum(c[key] for _,c in results) for key in GENERATED_FEATURES}
    generated_coverage_assert(counts)
    for key,n in counts.items(): print(f'COVERAGE generated:{key}={n}',flush=True)
    return [history for history,_ in results],{'generated:'+key:n for key,n in counts.items()}

def mutation_definitions():
    definitions=module(ROOT/'tests/pipeline_p5/mutants.py','p5_mutants')
    names=[m['name'] for m in definitions.MUTANTS]
    require(len(names)==len(set(names)),'duplicate mutation name')
    require({n.split('.')[0] for n in names}=={f'M{i:02}' for i in range(1,65) if i not in (13,41,42,43,44,45,46,47,54)},'reader mutant IDs differ')
    require(len(definitions.PRODUCT)==10 and set(definitions.REMOVED_PRODUCT)=={'P01','P06','P07'},'product mutant count/removals')
    return definitions


def mutate(directory,definition):
    sources(directory)
    path=directory/definition['filename'];content=path.read_text()
    adapter=path.suffix=='.py'
    content=('MUTANT_REACHED=False\n' if adapter else 'void pgwt_p5_mutant_reached(void);\n')+content
    before,after=definition['before'],definition['after']
    edits=list(zip(before,after)) if isinstance(before,list) else [(before,after)]
    for anchor,replacement in edits:
        count=content.count(anchor)
        if count!=1: raise Infrastructure(definition['name']+f' BAD_ANCHOR count={count} anchor={anchor!r}')
        content=content.replace(anchor,replacement,1)
    path.write_text(content)
    if adapter: return module(path,'p5_adapter_'+definition['name'].replace('.','_'))
    return build(directory)


def projection(value,path):
    for key in path.split('.'):
        if type(value) is not dict or key not in value: return ('ABSENT',key)
        value=value[key]
    return value


def mutant_decision(definition,actual,expected):
    """The only kill decision: reached successful execution and intended diff."""
    name=definition['name'];path=definition['assertion']
    if actual['exec']!='OK': raise Infrastructure(name+' unrelated execution refusal (not a kill): '+actual['exec'])
    if actual['mutant_reached'] is not True: raise Infrastructure(name+' UNREACHED (not a kill)')
    if definition.get('kind')=='interface':
        require(actual['checks']['source_identity_preserved'] is False,name+' SURVIVED intended='+path)
        if any(actual['checks'][k]!=v for k,v in CHECKS.items() if k!='source_identity_preserved'):
            raise Infrastructure(name+' UNRELATED interface difference (not a kill)')
        return
    wanted=expected if type(expected) is list else [expected]
    difference=canonical(actual['result'])!=canonical(wanted)
    intended=len(actual['result'])!=len(wanted) or any(canonical(projection(a,path))!=canonical(projection(b,path)) for a,b in zip(actual['result'],wanted))
    if difference and not intended: raise Infrastructure(name+' UNRELATED difference (not a kill) intended='+path)
    require(difference and intended,name+' SURVIVED intended='+path)


def mutation_inputs(fixtures,encoded,oracle):
    inputs={name.split('-')[0]:data for name,data in encoded.items()}
    extra=CASES.supplemental()
    extra.update(CASES.review_cases())
    for number in ('15','22','25','27','29','35','37','120'):
        f=copy.deepcopy(next(value for name,value in fixtures.items() if name.split('-')[0]==number))
        for block in f['blocks']:
            if block['type']=='FAILED':
                block['type']='CLEAN';block.pop('reasons');block.pop('class',None)
        extra['clean-'+number]=f
    # Append recovery probes use original complete bytes, not a frozen torn tail.
    extra['append-truncation']=CASES.fixture([CASES.clean(10),CASES.clean(20)])
    extra['rebatch-multi']=CASES.fixture([CASES.data([CASES.point(1)]),CASES.data([CASES.point(2,2)]),CASES.clean(20)])
    extra['fault-priority']=CASES.fixture([CASES.data([dict(kind=99,flags=16)]),CASES.clean(20),CASES.data([CASES.point(10)])])
    extra['streak-reasons']=CASES.fixture([dict(type='FAILED',W=10,**{'class':'NOT_COMPLETED'},reasons=['COUNTER_UNAVAILABLE','SETTINGS_UNAVAILABLE'],set={'/loss/0':None,'/settings/0':None})])
    extra['streak-semantic']=CASES.fixture([dict(type='FAILED',W=10,**{'class':'NOT_COMPLETED'},reasons=['COUNTER_UNAVAILABLE'],set={'/loss/0':None}),CASES.clean(20,**{'/checkpoint':999})])
    extra['semantic-writer-final']=CASES.fixture([CASES.clean(10,**{'/writer_errors':77}),CASES.data([CASES.terminal()]),CASES.final()])
    extra['audit-before-null']=CASES.fixture([CASES.clean(10,**{'/audit_before':None})])
    extra['audit-after-null']=CASES.fixture([CASES.clean(10,**{'/audit_after':None})])
    for name,value in extra.items(): inputs[name]=CASES.encode(value,oracle)
    inputs['trailing-one-byte']=CASES.encode(CASES.fixture([CASES.clean(5),CASES.data([CASES.terminal()]),CASES.final()]),oracle)+b'\0'
    head=CASES.encode(CASES.fixture([]),oracle)
    payload,_,_=oracle.S.fixture_bytes(dict(id='',description='',records=[CASES.point()],inputs=dict(writer_close_status='OK',writer_write_errors=0)))
    inputs['combined-frame']=head+CASES.frame(payload,99,9,len(head),0,oracle.crc(head[:-4]))
    inputs['append-fault']=inputs['71']
    reopen=copy.deepcopy(next(value for name,value in fixtures.items() if name.startswith('32-')))
    reopen['blocks'].append(CASES.clean(400));inputs['split-reopen']=CASES.encode(reopen,oracle)
    return inputs


def adapter_answer(adapter,fixture,binary,oracle):
    original=canonical(fixture)
    try: raw=adapter.encode(fixture,oracle)
    except oracle.Malformed:
        answer=dict(exec='OK',result=[oracle.initial_result('MALFORMED_FIXTURE')])
    else: answer=run(binary,[raw],inspect=True)[0]
    require(canonical(fixture)==original,'adapter modified caller input')
    answer['mutant_reached']=getattr(adapter,'MUTANT_REACHED',False)
    return answer


def witness_checks(binary,inputs,oracle,fixtures,round_):
    definitions=mutation_definitions()
    selected=[d for d in definitions.MUTANTS if round_==2 or int(d['name'][1:3])<=32]
    for definition in selected+definitions.PRODUCT:
        name=definition['name']
        if definition.get('kind')=='adapter':
            fixture=next(f for key,f in fixtures.items() if key.split('-')[0]==definition['witness'])
            try: wanted=[reference(oracle.fixture_bytes(fixture),oracle)]
            except oracle.Malformed: wanted=[oracle.initial_result('MALFORMED_FIXTURE')]
            compare(adapter_answer(CASES,fixture,binary,oracle),wanted,name+' baseline')
        else:
            raw=inputs[definition['witness']];options=definition.get('options',{})
            wanted=([reference(raw[:i],oracle) for i in range(len(raw)+1)]
                    if options.get('mode',0)==1 else [reference(raw,oracle)])
            compare(run(binary,[raw],**options)[0],wanted,name+' baseline')
    # The generated-feature negative control compares these clean-product
    # inputs before rejecting missing coverage. Preserve those comparisons in
    # unit mode too, including the four repaired first-flag probe containers.
    generated=list(CASES.generated(202612025,32,STREAM))
    for index,fixture in enumerate(generated):
        label,probe=CASES.fault_probe(index,'firstflag-excluded')
        raw=CASES.encode(probe if label=='firstflag-excluded' else fixture,oracle)
        points=CASES.boundaries(raw)
        chunks=[b-a for a,b in zip(points,points[1:])]
        actual=run(binary,[raw],mode=2,lists=[chunks],held=True)[0]
        compare(actual,[reference(raw[:i],oracle) for i in points],'GENERATED_FEATURE baseline '+str(index))
    print(f'WITNESSES configurations={len(selected)+len(definitions.PRODUCT)} generated_feature_cases=32 PASS',flush=True)


def mutants(work,binary,inputs,oracle,fixtures,round_=2):
    definitions=mutation_definitions()
    selected=[d for d in definitions.MUTANTS if round_==2 or int(d['name'][1:3])<=32]
    for group in (selected,definitions.PRODUCT):
        for definition in group:
            if definition.get('kind')=='adapter':
                name=definition['name']
                fixture=next(f for key,f in fixtures.items() if key.split('-')[0]==definition['witness'])
                try: wanted=[reference(oracle.fixture_bytes(fixture),oracle)]
                except oracle.Malformed: wanted=[oracle.initial_result('MALFORMED_FIXTURE')]
                compare(adapter_answer(CASES,fixture,binary,oracle),wanted,name+' baseline')
                actual=adapter_answer(mutate(work/name,definition),fixture,binary,oracle)
                mutant_decision(definition,actual,wanted)
                print(name+' KILLED witness='+definition['witness']+' assertion='+definition['assertion'],flush=True)
                continue
            name=definition['name'];raw=inputs[definition['witness']];options=definition.get('options',{})
            mode=options.get('mode',0)
            wanted=[reference(raw[:i],oracle) for i in range(len(raw)+1)] if mode==1 else [reference(raw,oracle)]
            clean=run(binary,[raw],**options)[0];compare(clean,wanted,name+' baseline')
            candidate=mutate(work/name,definition)
            actual=run(candidate,[raw],check=definition.get('kind')!='interface',**options)[0]
            mutant_decision(definition,actual,wanted)
            print(name+' KILLED witness='+definition['witness']+' assertion='+definition['assertion'],flush=True)
    print(f'MUTATION_VARIANTS contract={len(selected)} product={len(definitions.PRODUCT)}',flush=True)
    print(f'MUTANTS ids={len({d["name"].split(".")[0] for d in selected})} alternatives=ALL product={len(definitions.PRODUCT)} survived=0 invalid=0',flush=True)
    return len(selected)+len(definitions.PRODUCT)


WRITER_NAMES=('BASELINE_INVALID','BARRIER_UNQUALIFIED','BARRIER_FAILED','INVENTORY_UNAVAILABLE','INVENTORY_CHANGED','COUNTER_UNAVAILABLE','COUNTER_DISCONTINUITY','RECORD_LOSS','ADMISSION_REFUSED','STORE_SITE_MISSING','POINTER_COVERAGE_UNKNOWN','POINTER_ZERO_GUARD','POINTER_TRACKING_FAILED','PROGRAM_SKIPPED','SETTINGS_UNAVAILABLE','SETTINGS_CHANGED','SETTING_UNSAFE','READER_ERROR','WRITE_ERROR','DRAIN_INCOMPLETE','SYNC_FAILED','STREAM_PREFIX_INVALID','ADDRESS_GAP','MISSING_WAKE','PREVIOUS_FAILURE','BARRIER_AUDIT_FAILED','READER_EVIDENCE_UNAVAILABLE','WRITER_EVIDENCE_UNAVAILABLE')


def result_features(result):
    features={'stop:'+result['prefix']['stop'],'certificate:'+result['certificate']['status']}
    reader_reason=result['certificate']['reason']
    if reader_reason: features.add('reader:'+reader_reason)
    failure=result['failure'];streak=result['not_completed'];last=result['last_clean'];split=result['split_checked_through']
    if failure:
        features.add('persistent')
        for reason in failure['reasons']:
            if reason in WRITER_NAMES: features.add('writer:'+str(WRITER_NAMES.index(reason)+1))
        if result['disposition']=='FINAL_EVIDENCE_PRESENT' and failure['reasons'][0] in ('CHECKPOINT_SCHEMA','CHECKPOINT_EVIDENCE'):
            features.add('semantic-final')
    if streak['count']:
        features.add('recoverable')
        if streak['reason'] in WRITER_NAMES: features.add('writer:'+str(WRITER_NAMES.index(streak['reason'])+1))
    if streak['count']>=2: features.add('streak-increment')
    if last and reader_reason: features.add('surviving-cut')
    if last and (split is None or split<last['W']): features.add('split-stopped')
    return features


STOPS=('EOF','HEADER_TRUNCATED','HEADER_MAGIC','HEADER_VERSION','HEADER_SCHEMA','HEADER_CRC','TRAILING_BYTES','BLOCK_TRUNCATED','BLOCK_LENGTH','BLOCK_CRC','BLOCK_SCHEMA','BLOCK_SEQUENCE','BLOCK_LINK','FINAL_SCHEMA','MALFORMED_FIXTURE')
READERS=('CHECKPOINT_SCHEMA','CHECKPOINT_EVIDENCE','LATE_RECORD','ADDRESS_GAP','STREAM_PREFIX_INVALID')
REQUIRED={*(f'stop:{x}' for x in STOPS),*(f'reader:{x}' for x in READERS),*(f'certificate:{x}' for x in ('CHECKED','NOT_CHECKED','CERTIFICATE_INVALID')),
          'persistent','recoverable','semantic-final','streak-increment','streak-reset','surviving-cut','split-stopped','split-restored'}
REQUIRED |= {'writer:'+str(code) for code in (*range(1,22),25,26,27,28)}
REQUIRED |= {'generated:'+key for key in GENERATED_FEATURES}
REQUIRED |= {'input:'+name for name in FEATURES.NAMES}


def coverage_count(histories,extra):
    counts={key:0 for key in REQUIRED}
    for history in histories:
        previous=None
        for result in history:
            for key in result_features(result): counts[key]=counts.get(key,0)+1
            if previous and previous['not_completed']['count'] and not result['not_completed']['count']:
                counts['streak-reset']+=1
            old=previous['split_checked_through'] if previous else None
            now=result['split_checked_through']
            if old and now and now<old and result['certificate']['status']=='CERTIFICATE_INVALID':
                counts['split-restored']+=1
            previous=result
    for key,n in extra.items(): counts[key]=counts.get(key,0)+n
    return counts


def coverage_assert(counts):
    missing=sorted(key for key,n in counts.items() if n==0)
    require(not missing,'COVERAGE zero='+','.join(missing))


def coverage(histories,extra):
    counts=coverage_count(histories,extra);coverage_assert(counts)
    for key,n in sorted(counts.items()): print(f'COVERAGE {key}={n}',flush=True)
    print('COVERAGE required_zero=0',flush=True)


def input_controls(binary,oracle,disabled=None):
    recipes=FEATURES.removals(CASES)
    require(len(recipes)==len(FEATURES.NAMES) and {r['name'] for r in recipes}==FEATURES.NAMES,'INPUT_REMOVAL missing/duplicate generator')
    counts={}
    for recipe in recipes:
        name=recipe['name'];path=recipe['path']
        raw=[CASES.encode(recipe[key],oracle) for key in ('on','off')]
        expected=[reference(data,oracle) for data in raw]
        require(canonical(projection(expected[0],path))!=canonical(projection(expected[1],path)),f'INPUT_REMOVAL {name} reference has no separating result')
        if name in ('late','address'):
            require(expected[0]['certificate']['reason']==('LATE_RECORD' if name=='late' else 'ADDRESS_GAP'),'INPUT_REMOVAL unrelated refusal '+name)
        actual=run(binary,[raw[0],raw[0] if disabled==name else raw[1]])
        compare(actual[0],[expected[0]],'INPUT_REMOVAL '+name+' on')
        a,b=[value['result'][0] for value in actual]
        require(canonical(projection(a,path))!=canonical(projection(b,path)),f'INPUT_REMOVAL {name} named result did not change: {path}')
        compare(actual[1],[expected[1]],'INPUT_REMOVAL '+name+' off')
        for key in recipe['unchanged']:
            require(canonical(a[key])==canonical(b[key]),f'INPUT_REMOVAL {name} unrelated change: {key}')
        counts['input:'+name]=1
        if name=='previous-failure':
            # R16 retains the FIRST persistent failure, so it cannot print 25.
            # Omitting that later required reason must instead be observable
            # as CHECKPOINT_EVIDENCE in the rendered certificate.
            require(a['certificate']['reason'] is None and b['certificate']['reason']=='CHECKPOINT_EVIDENCE','PREVIOUS_FAILURE rendered evidence')
            counts['writer:25']=1
        print(f'INPUT_REMOVAL {name} assertion={path} result_changed=PASS',flush=True)
    print(f'INPUT_REMOVAL controls={len(recipes)} PASS',flush=True)
    return counts


def resources(binary,inputs,oracle):
    raw=inputs['04'];options=dict(buffer=224,fan_in=2,inspect=True)
    baseline=run(binary,[raw],**options)[0];compare(baseline,[reference(raw,oracle)],'RESOURCE baseline')
    allocation_checks=0
    for code in (1,2,5):
        for at in range(baseline['allocations']):
            answer=run(binary,[raw],fail_at=at,alloc_code=code,**options)[0]
            require(answer['exec']=={1:'LIMIT',2:'OOM',5:'CANCELLED'}[code],f'allocation injection {code}/{at}')
            allocation_checks+=1
    peak=baseline['peak']
    compare(run(binary,[raw],limit=peak,**options)[0],baseline['result'],'exact-fit allowance')
    require(run(binary,[raw],limit=peak-1,**options)[0]['exec']=='LIMIT','one-byte-under allowance')
    io_checks=0
    for kind in (*range(1,13),*range(15,22)):
        for index in range(1,baseline['calls'][kind]+1):
            answer=run(binary,[raw],io_kind=kind,io_index=index,**options)[0]
            require(answer['triggered'] and answer['exec']==('CANCELLED' if kind==21 else 'IO'),f'IO injection {kind}/{index} '+canonical(answer))
            io_checks+=1
        if baseline['calls'][kind] and kind in (2,3,8,9,16,17):
            for mode in (1,2,3):
                answer=run(binary,[raw],io_kind=kind,io_mode=mode,**options)[0]
                require(answer['triggered'],'short/EINTR not reached')
                if mode==3: require(answer['exec']=='IO','zero transfer treated as success')
                else: compare(answer,baseline['result'],'short/EINTR retry')
    # Reach gap-index and larger ledger growth allocations separately; a
    # semantic fault's continued DATA/FINAL framing is covered in the corpus.
    for name in ('address-pre','bad-history','semantic-final'):
        data=inputs[name];base=run(binary,[data],inspect=True)[0]
        for index in range(base['allocations']):
            require(run(binary,[data],fail_at=index,inspect=True)[0]['exec']=='OOM',name+' allocation injection')
            allocation_checks+=1
    print(f'RESOURCE allocations={allocation_checks} io_calls={io_checks} exact_fit={peak}',flush=True)
    print('RESOURCE PASS',flush=True)


def scale_assert(answer,N,C,fed,label):
    require(answer['exec']=='OK',label+' scale execution')
    crc,decoded,index,samples,normalizations,replay,output=answer['counters']
    bounds=(2*fed+64,4*N,64*(N+C+1)*math.ceil(math.log2(C+2)),8*C*6)
    calls=answer['calls'];own=sum(calls[15:21]);normalizer=sum(calls[1:7]);sorter=sum(calls[7:13]);system=own+normalizer+sorter
    # This unit counts ALL three descriptor users, including read/write,
    # create/close/remove/truncate. Output callback calls are separately shown.
    interleaved=label=='interleaved'
    prefix_records=N*(N-1)//2 if interleaved else 0
    syscall_bound=0.1*(N+C+prefix_records)+256
    print(f'SCALE {label} N={N} C={C} crc={crc}<={bounds[0]} decodes={decoded}<={bounds[1]} index={index}<={bounds[2]} samples={samples}<={bounds[3]} own_calls={own} normalize_calls={normalizer} sort_calls={sorter} total_calls={system}<={syscall_bound:g} normalizations={normalizations} replay={replay} output={output} p4_visits={answer["normalizer"][0]} p4_comparisons={answer["normalizer"][1]} p4_sorted={answer["normalizer"][2]} peak={answer["peak"]}',flush=True)
    require(crc>0 and crc<=bounds[0] and decoded==N and decoded<=bounds[1] and samples>0 and samples<=bounds[3],label+' SCALE_COUNTERS framing/sample bound')
    require(index>0 and index<=bounds[2],label+' SCALE_COUNTERS contradiction index bound')
    require(system>0 and system<=syscall_bound,label+' SCALE_COUNTERS descriptor bound')
    require(answer['record_count']==N and answer['attempt_count']==C,label+' scale acceptance count')
    require(normalizations==(C+1 if interleaved else 2),label+' normalization cache count')
    require(replay<=8*(N+prefix_records)+64*(C if interleaved else 1),label+' own replay bound')
    require(output<=2*N+2*C+64,label+' output traversal bound')
    require((N==0 or answer['normalizer'][0]>0) and answer['normalizer'][0]<=32*(N+prefix_records)+64,label+' normalizer visit bound')
    require((N<2 or answer['normalizer'][1]>0) and answer['normalizer'][1]<=128*N*math.ceil(math.log2(N+2)),label+' normalizer comparison bound')
    require((N==0 or answer['normalizer'][2]>0) and answer['normalizer'][2]<=8*N,label+' normalizer sorting bound')
    if interleaved:
        print(f'NORMALIZER_COST shape={label} pre_B_records_sum={prefix_records} calls={normalizations} visits={answer["normalizer"][0]} comparisons={answer["normalizer"][1]} sorted={answer["normalizer"][2]} source_replay={replay} normalizer_io={normalizer} sort_io={sorter}',flush=True)


def scale_expected(N,C,shape):
    if shape=='interleaved':
        result=scale_expected(0,C,'empty');end=658+504*C
        result['prefix'].update(end=end,blocks=2*C)
        result['last_clean'].update(block=2*C-1,offset=end-504,end=end-108)
        return result
    data_frames=(N+65535)//65536;end=658+64*N+44*data_frames+396*C
    W=C if not N else N+1 if shape=='spans' else N*2+100
    return dict(prefix=dict(end=end,blocks=data_frames+C,stop='EOF',error_offset=None),
        last_clean=dict(checkpoint=C,block=data_frames+C,offset=end-396,end=end,W=W),split_checked_through=W,
        certificate=dict(status='CHECKED',reason=None,witness_record=None,invalidated_checkpoints=[]),failure=None,
        not_completed=dict(count=0,since=None,reason=None),cut=dict(checkpoint=C,process_records=[] if shape=='spans' else list(range(N)),run_records=[]),
        disposition='NO_FINAL_EVIDENCE',activity='UNKNOWN',durability='UNOBSERVABLE',stream=dict(status='INVALID',reason='UNFINISHED'))


def scales(binary,oracle,*,control=False,long=False):
    sizes=(10000,) if control else (100000,1000000)
    for n in sizes:
        for shape in (('disjoint',) if control else ('disjoint','ties','spans')):
            start=time.monotonic();raw=CASES.scale(shape,n,oracle);answer=run(binary,[raw])[0]
            compare(answer,[scale_expected(n,1,shape)],'SCALE '+shape)
            scale_assert(answer,n,1,len(raw),shape)
            print(f'SCALE_TIME shape={shape} N={n} seconds={time.monotonic()-start:.3f} load_average={os.getloadavg()}',flush=True)
    if not control:
        n=100000;start=time.monotonic();raw=CASES.empty_attempts(n,oracle);answer=run(binary,[raw])[0]
        compare(answer,[scale_expected(0,n,'empty')],'SCALE empty checkpoints')
        scale_assert(answer,0,n,len(raw),'empty-checkpoints')
        print(f'SCALE_TIME shape=empty-checkpoints C={n} seconds={time.monotonic()-start:.3f} load_average={os.getloadavg()}',flush=True)
        interleaved_scales(binary,oracle)
        contradiction_scales(binary,oracle)
    print('SCALE_COUNTERS PASS',flush=True)


def interleaved_scales(binary,oracle,sizes=(1000,10000)):
    # Qualify the independently calculated large-shape object on small bytes.
    require(canonical(reference(CASES.interleaved(4,oracle),oracle))==canonical(scale_expected(4,4,'interleaved')),'interleaved expected shape/reference')
    for n in sizes:
        start=time.monotonic();raw=CASES.interleaved(n,oracle);answer=run(binary,[raw])[0]
        compare(answer,[scale_expected(n,n,'interleaved')],'SCALE interleaved')
        scale_assert(answer,n,n,len(raw),'interleaved')
        print(f'SCALE_TIME shape=interleaved N={n} C={n} seconds={time.monotonic()-start:.3f} load_average={os.getloadavg()}',flush=True)


def contradiction_expected(n):
    result=scale_expected(0,n,'empty')
    result['prefix'].update(end=658+396*n+44+64*n,blocks=n+1)
    result.update(last_clean=None,split_checked_through=None)
    result['certificate']=dict(status='CERTIFICATE_INVALID',reason='LATE_RECORD',
                               witness_record=0,invalidated_checkpoints=list(range(1,n+1)))
    result['cut']=dict(checkpoint=None,process_records=[],run_records=[])
    return result


def contradiction_scales(binary,oracle,n=10000):
    # The small shape qualifies the arithmetic expected construction against
    # the independent reader before it is used for the expensive scale shape.
    raw=CASES.contradiction_heavy(4,oracle)
    require(canonical(reference(raw,oracle))==canonical(contradiction_expected(4)),
            'contradiction-heavy expected shape/reference')
    start=time.monotonic();raw=CASES.contradiction_heavy(n,oracle)
    answer=run(binary,[raw],projects=n)[0]
    compare(answer,[contradiction_expected(n)],'SCALE contradiction-heavy')
    scale_assert(answer,n,n,len(raw),'contradiction-heavy')
    print(f'SCALE_TIME shape=contradiction-heavy N={n} C={n} projects={n} '
          f'seconds={time.monotonic()-start:.3f} load_average={os.getloadavg()}',flush=True)


def old_new(work,binary,encoded,oracle,args):
    directory=work/'old';sources(directory)
    old=subprocess.check_output(['git','show',args.compare_old+':src/core/pure_checkpoint.c'],cwd=ROOT)
    header=subprocess.check_output(['git','show',args.compare_old+':src/core/pure_checkpoint.h'],cwd=ROOT)
    require(header==(ROOT/'src/core/pure_checkpoint.h').read_bytes(),'OLD_NEW public header changed')
    current=(ROOT/'src/core/pure_checkpoint.c').read_bytes()
    tokens=re.compile(rb'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|/\*.*?\*/|//[^\n]*|\w+|[^\s]',re.S)
    require(tokens.findall(old)==tokens.findall(current),'OLD_NEW reader statement tokens changed')
    (directory/'pure_checkpoint.c').write_bytes(old);previous=build(directory)
    generated=[CASES.encode(f,oracle) for f in CASES.generated(args.seed,args.generated,STREAM)]
    for label,inputs in (('frozen',list(encoded.values())),('generated',generated)):
        start=time.monotonic()
        def one(raw):
            before=run(previous,[raw],mode=1,chunk=1,held=True,rendered=True)[0]
            after=run(binary,[raw],mode=1,chunk=1,held=True,rendered=True)[0]
            require(before['exec']==after['exec']=='OK','OLD_NEW execution difference')
            require(before['_rendered']==after['_rendered'],'OLD_NEW rendered bytes differ')
            require(len(before['result'])==len(raw)+1,'OLD_NEW prefix count')
            return len(before['result']),len(before['_rendered'])
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            counts=list(pool.map(one,inputs))
        print(f'OLD_NEW {label} containers={len(inputs)} prefixes={sum(n for n,_ in counts)} rendered_bytes={sum(n for _,n in counts)} differences=0 execution_differences=0 seconds={time.monotonic()-start:.3f} load_average={os.getloadavg()}',flush=True)
    print('OLD_NEW reader_statement_token_changes=0 public_header_bytes=IDENTICAL normalizer=CORRECTED driver=CURRENT PASS',flush=True)


def control(work,name,fixtures,expected,encoded,oracle,binary,args):
    definitions=mutation_definitions()
    base=copy.deepcopy(next(m for m in definitions.MUTANTS if m['name']=='M17'));base['name']='CONTROL'
    base['after']=REACHED+base['before']
    if name=='clean': return
    if name=='wrong-expected':
        changed=copy.deepcopy(expected);changed[next(iter(changed))]['activity']='RUNNING';frozen(binary,changed,encoded)
        raise Infrastructure('wrong expected field escaped')
    if name=='empty':
        empty=work/'empty';empty.mkdir();(empty/'scenarios').mkdir();(empty/'expected.json').write_text('{}')
        for filename in ('CONTRACT.md','MUTANTS.md'): shutil.copyfile(args.checkpoint_contract/filename,empty/filename)
        changed=copy.copy(args);changed.checkpoint_contract=empty;load(changed,oracle)
        raise Infrastructure('empty loader escaped')
    if name=='bad-anchor': base['before']='ABSENT MUTATION ANCHOR'
    elif name=='duplicate-anchor': base['before']='return'
    elif name=='build': base['after']='THIS IS NOT VALID C;'
    elif name=='crash': base['after']='abort();'+base['before']
    elif name=='unreachable': base['after']='if (false) { pgwt_p5_mutant_reached(); }'+base['before']
    elif name=='unrelated':
        base=copy.deepcopy(next(m for m in definitions.MUTANTS if m['name']=='M08.RUNNING'));base.update(name='CONTROL',witness='82',assertion='cut')
    elif name=='charging':
        base.update(before='void *mem=NULL;TRY(config->memory.alloc(config->memory.ctx,charge,&mem));',after='void *mem=malloc(charge);'+REACHED)
        candidate=mutate(work/name,base);run(candidate,[encoded[next(iter(encoded))]])
        raise Infrastructure('disabled charging escaped resource checks')
    elif name=='bad-metadata':
        anchor='account.used==0 && !account.bad_release && files(directory)==before && live_fds==fds ? "true":"false"'
        base.update(filename='driver.c',before=anchor,after='((void)(account.used==0 && !account.bad_release && files(directory)==before && live_fds==fds),"\\\"bad\\\"")')
        candidate=mutate(work/name,base);run(candidate,[inputs_for_control(encoded)])
        raise Infrastructure('malformed metadata escaped')
    elif name=='partial-output':
        base.update(filename='driver.c',before='if (!rc) fputs(output.text,stdout);else fputs("null",stdout);',after='if (!rc) fputs(output.text,stdout);else fputs("{\\"private_staged\\":true}",stdout);')
        candidate=mutate(work/name,base);run(candidate,[inputs_for_control(encoded)],fail_at=0)
        raise Infrastructure('partial publication escaped')
    elif name in ('crc','chain'):
        if name=='crc':
            base.update(before='if ((s->crc^UINT32_MAX)!=crc) {',after='if ((pgwt_p5_mutant_reached(),false)) {')
        else:
            base.update(before='if (little(p+16,8)!=b || little(p+24,8)!=s->previous || little(p+32,4)!=s->previous_crc) {',after='if ((pgwt_p5_mutant_reached(),false)) {')
        candidate=mutate(work/name,base);frozen(candidate,expected,encoded)
        raise Infrastructure('integrity control escaped')
    elif name=='scale':
        base.update(before='#define BLOCK_BYTES 65536u',after='#define BLOCK_BYTES 128u')
        candidate=mutate(work/name,base);scales(candidate,oracle,control=True)
        raise Infrastructure('scale control escaped')
    elif name=='linear-index':
        base.update(before='uint64_t i=first_candidate(s,stamp);',
            after='(void)first_candidate;uint64_t i=0;\n    while (i<s->ncandidates && s->attempts[s->candidates[i]].a.W.value<=stamp) { '+REACHED+'COUNT(2,1);++i; }')
        candidate=mutate(work/name,base);interleaved_scales(candidate,oracle,(10000,))
        raise Infrastructure('linear index control escaped')
    elif name in ('retraction-all-later','surviving-linear'):
        if name=='retraction-all-later':
            before='if (i<s->ncandidates) set_fault(s,s->attempts[s->candidates[i]].a.checkpoint,2,ordinal,sub,reason);'
            after=('if (i<s->ncandidates) { '
                   'for (uint64_t j=i;j<s->ncandidates;++j) { COUNT(2,1); (void)s->attempts[s->candidates[j]]; } '
                   'set_fault(s,s->attempts[s->candidates[i]].a.checkpoint,2,ordinal,sub,reason); }')
        else:
            before='    uint64_t lo=0,hi=s->ncandidates;\n    while (lo<hi) { COUNT(2,1);uint64_t mid=lo+(hi-lo)/2;uint64_t ordinal=s->candidates[mid]+1;'
            after=before.replace('    while (lo<hi)',
                '    for (uint64_t q=0;q<s->ncandidates;++q) COUNT(2,1);\n    while (lo<hi)',1)
        base.update(before=before,after=after)
        candidate=mutate(work/name,base);contradiction_scales(candidate,oracle)
        raise Infrastructure(name+' control escaped')
    elif name=='removal-late':
        input_controls(binary,oracle,disabled='late')
        raise Infrastructure('input removal control escaped')
    elif name=='generated-feature':
        differential(binary,args.seed,32,oracle,args.workers,remove_feature='firstflag-excluded')
        raise Infrastructure('generated feature control escaped')
    elif name!='noop': raise Infrastructure('unknown control '+name)
    candidate=mutate(work/name,base);raw=next(data for key,data in encoded.items() if key.startswith(base['witness']+'-'))
    actual=run(candidate,[raw])[0];mutant_decision(base,actual,[reference(raw,oracle)])


REACHED='pgwt_p5_mutant_reached();'

def inputs_for_control(encoded): return next(iter(encoded.values()))


def self_test(args):
    controls=[('clean',0,'CHECKPOINT expected=137/137'),('noop',1,'SURVIVED'),('wrong-expected',1,'CHECKPOINT '),('empty',1,'empty corpus rejected'),
        ('bad-anchor',2,'BAD_ANCHOR'),('duplicate-anchor',2,'BAD_ANCHOR'),('build',2,'BUILD_ERROR'),('crash',2,'CRASH/PROTOCOL'),
        ('unreachable',2,'UNREACHED'),('unrelated',2,'UNRELATED'),('charging',1,'RESOURCE cleanup/accounting'),('partial-output',1,'partial output on failure'),
        ('bad-metadata',2,'MALFORMED_OUTPUT cleanup'),('crc',1,'CHECKPOINT '),('chain',1,'CHECKPOINT '),('scale',1,'SCALE_COUNTERS descriptor bound'),
        ('linear-index',1,'SCALE_COUNTERS contradiction index bound'),
        ('retraction-all-later',1,'contradiction-heavy SCALE_COUNTERS contradiction index bound'),
        ('surviving-linear',1,'contradiction-heavy SCALE_COUNTERS contradiction index bound'),
        ('removal-late',1,'INPUT_REMOVAL late named result did not change'),('generated-feature',1,'COVERAGE zero=generated:firstflag-excluded')]
    def evaluate_control(item):
        name,want,marker=item
        command=[sys.executable,'-B',str(Path(__file__).resolve()),'--control',name,'--workers','1']
        for flag in ('checkpoint-contract','checkpoint-reference','checkpoint-answers'): command += ['--'+flag,str(getattr(args,flag.replace('-','_')))]
        proc=subprocess.run(command,capture_output=True,text=True,timeout=HANG_TIMEOUT,cwd=ROOT)
        require(proc.returncode==want and marker in proc.stdout and ' KILLED ' not in proc.stdout,
            f'SELF_TEST {name} wanted={want} actual={proc.returncode}: '+proc.stdout+proc.stderr)
        lines=[]
        if name in ('scale','linear-index','retraction-all-later','surviving-linear','removal-late','generated-feature'):
            for line in proc.stdout.splitlines():
                if line.startswith(('SCALE ','FAIL ')): lines.append('CONTROL '+name+' '+line)
        lines.append(f'CONTROL {name} exit={proc.returncode} PASS')
        return lines
    # No other shards are active here. Expensive index/coverage controls use
    # two slots; the remaining independent compiler controls use at most four.
    expensive={'linear-index','generated-feature','retraction-all-later','surviving-linear'}
    results={}
    for workers,selected in ((2,[item for item in controls if item[0] in expensive]),
                             (4,[item for item in controls if item[0] not in expensive])):
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            for item,lines in zip(selected,pool.map(evaluate_control,selected)):
                results[item[0]]=lines
    for item in controls:
        for line in results[item[0]]: print(line,flush=True)
    print('SELF_TEST PASS',flush=True)


REQUEST_FIELDS=set('id stage op source_id input_hex writer selector windows disposition allowance chunk_sizes'.split())


def response_check(value,identifier):
    if type(value) is not dict or set(value)!={'id','exec','result','checks'} or value['id']!=identifier:
        raise Infrastructure('JSONL malformed response')
    require(canonical(value['checks'])==canonical(CHECKS),'JSONL mandatory checks')
    require(value['exec']=='OK' or value['result'] is None,'JSONL partial publication')


def candidate_jsonl(binary):
    """K JSONL operations use one persistent C reader per source_id."""
    seen=set();sessions={}
    def start(identifier,limit):
        scratch=tempfile.TemporaryDirectory(prefix='jsonl-',dir=binary.parent/'scratch')
        errors=tempfile.TemporaryFile()
        proc=subprocess.Popen([str(binary),'--session',scratch.name],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=errors)
        state=dict(proc=proc,scratch=scratch,errors=errors,limit=limit)
        sessions[identifier]=state;return state
    def stop(identifier):
        state=sessions.pop(identifier);proc=state['proc'];proc.stdin.close();proc.stdout.close()
        code=proc.wait(timeout=HANG_TIMEOUT)
        state['errors'].seek(0);errors=state['errors'].read().decode(errors='replace');state['errors'].close();state['scratch'].cleanup()
        if code: raise Infrastructure(f'JSONL C session exit={code}: '+errors)
    def call(state,op,data,chunks):
        h=[len(data),state['limit'],MAX,2,0,0,1,0,0,8388608,16,0,0,len(chunks),0,op]
        state['proc'].stdin.write(struct.pack('<16Q',*h)+struct.pack('<'+'Q'*len(chunks),*chunks)+data);state['proc'].stdin.flush()
        line=state['proc'].stdout.readline()
        if not line: raise Infrastructure('JSONL C session crashed')
        try: answer=json.loads(line)
        except ValueError as error: raise Infrastructure('JSONL C session malformed output') from error
        if type(answer) is not dict or set(answer)!={'exec','result','checks'}: raise Infrastructure('JSONL C envelope')
        return answer
    try:
        for line in sys.stdin:
            value=json.loads(line)
            if (type(value) is not dict or set(value)!=REQUEST_FIELDS or type(value['id']) is not str or not value['id'] or value['id'] in seen
                or type(value['source_id']) is not str or not value['source_id'] or value['stage']!='K'
                or value['op'] not in {'evaluate','reset','append','project','close'}
                or any(value[key] is not None for key in ('writer','selector','windows','disposition'))):
                raise Infrastructure('JSONL malformed K request')
            seen.add(value['id']);identifier=value['source_id'];op=value['op'];raw=value['input_hex']
            if type(raw) is not str or len(raw)%2 or any(c not in '0123456789abcdef' for c in raw): raise Infrastructure('JSONL malformed bytes')
            data=bytes.fromhex(raw);allowance=value['allowance'];chunks=value['chunk_sizes']
            if allowance is not None and (type(allowance) is not int or allowance<=0 or allowance>MAX): raise Infrastructure('JSONL invalid allowance')
            if chunks is not None and (type(chunks) is not list or any(type(n) is not int or n<=0 for n in chunks) or sum(chunks)!=len(data)): raise Infrastructure('JSONL invalid chunks')
            chunks=[] if chunks is None else chunks
            state=sessions.get(identifier)
            if op in ('evaluate','reset'):
                if state: stop(identifier)
                state=start(identifier,1073741824 if allowance is None else allowance)
                answer=call(state,1,data,chunks)
                if op=='evaluate': stop(identifier)
            elif state is None or (allowance is not None and allowance!=state['limit']): answer=dict(exec='ARGUMENT',result=None,checks=CHECKS)
            elif op in ('project','close') and data: answer=dict(exec='ARGUMENT',result=None,checks=CHECKS)
            else:
                answer=call(state,{'append':2,'project':3,'close':4}[op],data,chunks)
                if op=='close': stop(identifier)
            response=dict(id=value['id'],**answer);response_check(response,value['id']);print(canonical(response),flush=True)
    finally:
        for identifier in list(sessions): stop(identifier)


def protocol_check(encoded,oracle):
    raw=next(data for name,data in encoded.items() if name.startswith('07-'));split=1054
    requests=[];wanted=[]
    for i,(op,data,current) in enumerate((('reset',raw[:split],raw[:split]),('append',raw[split:],raw),('project',b'',raw),('close',b'',None),('evaluate',raw,raw))):
        requests.append(dict(id=str(i),stage='K',op=op,source_id='stable-source',input_hex=data.hex(),writer=None,selector=None,windows=None,disposition=None,allowance=None,chunk_sizes=[1]*len(data)))
        wanted.append(None if current is None else reference(current,oracle))
    limited=copy.deepcopy(requests[-1]);limited.update(id='limit',source_id='limited-source',allowance=1);requests.append(limited)
    command=[sys.executable,'-B',str(Path(__file__).resolve()),'--candidate']
    proc=subprocess.run(command,input=''.join(canonical(r)+'\n' for r in requests),capture_output=True,text=True,timeout=HANG_TIMEOUT,cwd=ROOT)
    if proc.returncode: raise Infrastructure('JSONL candidate failed '+proc.stdout+proc.stderr)
    answers=[json.loads(line) for line in proc.stdout.splitlines()]
    require(len(answers)==len(requests),'JSONL response count')
    for request,answer,expect in zip(requests,answers,wanted):
        response_check(answer,request['id']);require(answer['exec']=='OK' and canonical(answer['result'])==canonical(expect),'JSONL complete K comparison')
    require(answers[-1]['exec']=='LIMIT' and answers[-1]['result'] is None,'JSONL allowance')
    print('PROTOCOL stage=K evaluate/reset/append/project/close=PASS mandatory_checks=PASS',flush=True)


def product_checks(work,binary,inputs,oracle,fixtures,encoded,properties,args,scale_check):
    state={}
    def prefix_check():
        state['histories']=prefixes(binary,encoded,oracle,args.workers,properties)
    def generated_check():
        generated,counts=differential(binary,args.seed,args.generated,oracle,args.workers,args.long,properties=properties)
        state['histories']+=generated
        state['histories'].append([oracle.initial_result('MALFORMED_FIXTURE')])
        state['counts']=counts
    def input_check():
        state['counts'].update(input_controls(binary,oracle))
    def property_check():
        if properties:
            properties.qualify(binary,CASES,STREAM,run,compare,args.seed,args.long)
            properties.stress(binary,CASES,run,compare,args.long)
            properties.report()
    return [
        ('targeted', lambda: targeted(binary,inputs,oracle)),
        ('prefixes', prefix_check),
        ('differential', generated_check),
        ('input-features', input_check),
        ('coverage', lambda: coverage(state['histories'],state['counts'])),
        ('properties', property_check),
        ('protocol', lambda: protocol_check(encoded,oracle)),
        ('resources', lambda: resources(binary,inputs,oracle)),
        ('witnesses', lambda: witness_checks(binary,inputs,oracle,fixtures,args.round)),
        ('scales', scale_check),
    ]


def full_qualification(work,binary,inputs,oracle,fixtures,encoded,properties,args):
    def arm(flag):
        command=[sys.executable,'-B',str(Path(__file__).resolve()),flag,
                 '--round',str(args.round),'--seed',str(args.seed),'--generated',str(args.generated),
                 '--workers','1']
        for name in ('checkpoint-contract','checkpoint-reference','checkpoint-answers'):
            command += ['--'+name,str(getattr(args,name.replace('-','_')))]
        if args.long: command.append('--long')
        return shard_result(flag,command,ROOT)
    # Two foreground driver workers + one scale + one serial mutant = four.
    # Join both shards before any controls; their own worker limit is separate.
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        scale_future=pool.submit(arm,'--scales-only')
        mutant_future=pool.submit(arm,'--mutants-only') if args.all else None
        execute_products(product_checks(work,binary,inputs,oracle,fixtures,encoded,properties,args,
                                        lambda: collect_shard(scale_future)),args.all,dispatch_product)
        definitions=mutation_definitions()
        total=sum(args.round==2 or int(d['name'][1:3])<=32 for d in definitions.MUTANTS)+len(definitions.PRODUCT)
        killed=mutation_count(collect_shard(mutant_future),total) if mutant_future else 0
    if args.all: self_test(args)
    return killed


def dispatch_product(stages, all_mode, invoke):
    # Both modes walk this one product manifest; qualification is added outside it.
    for name, check in stages:
        invoke(name, check)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--all',action='store_true');parser.add_argument('--round',type=int,choices=(1,2),default=2)
    parser.add_argument('--seed',type=int,default=202612025);parser.add_argument('--generated',type=int)
    parser.add_argument('--long',action='store_true');parser.add_argument('--self-test',action='store_true')
    parser.add_argument('--fixtures',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--targeted-only',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--generated-only',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--properties-only',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--compare-old',help=argparse.SUPPRESS)
    parser.add_argument('--candidate',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--coverage-only',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--protocol-only',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--control',help=argparse.SUPPRESS)
    parser.add_argument('--mutants-only',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--resources-only',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--scales-only',action='store_true',help=argparse.SUPPRESS)
    parser.add_argument('--workers',type=int,choices=(1,2),default=min(2,os.cpu_count() or 1))
    parser.add_argument('--checkpoint-contract',type=Path,default=CONTRACT)
    parser.add_argument('--checkpoint-reference',type=Path,default=CONTRACT/'reference')
    parser.add_argument('--checkpoint-answers',type=Path,default=CONTRACT/'oracle-v1')
    parser.add_argument('--test-mode-completeness',action='store_true',help=argparse.SUPPRESS)
    args=parser.parse_args(argv);start=time.monotonic()
    if args.generated is None: args.generated=16384 if args.long else 1024
    mode_complete=False
    try:
        if args.test_mode_completeness:
            verify_modes(product_checks(None,None,None,None,None,None,None,args,lambda: None),dispatch_product)
            return 0
        oracle=reference_load(args.checkpoint_reference)
        fixtures,expected,encoded=load(args,oracle)
        with tempfile.TemporaryDirectory(prefix='pgwt-pipeline-p5-') as tmp:
            work=Path(tmp);directory=work/'clean';sources(directory);binary=build(directory)
            if args.candidate: candidate_jsonl(binary);return 0
            baseline=frozen(binary,expected,encoded)
            properties=PROPERTIES.Suite(oracle,canonical,require,reference) if args.round==2 else None
            if properties:
                for name,raw in encoded.items(): properties.remember(name,fixtures[name],raw,baseline[name]['result'][0],expected[name])
            inputs=mutation_inputs(fixtures,encoded,oracle)
            if args.control: control(work,args.control,fixtures,expected,encoded,oracle,binary,args)
            elif args.compare_old: old_new(work,binary,encoded,oracle,args)
            elif args.targeted_only: targeted(binary,inputs,oracle)
            elif args.generated_only: differential(binary,args.seed,args.generated,oracle,args.workers,args.long)
            elif args.properties_only:
                require(properties is not None,'properties require round 2')
                prefixes(binary,encoded,oracle,args.workers,properties)
                differential(binary,args.seed,args.generated,oracle,args.workers,args.long,properties=properties)
                properties.qualify(binary,CASES,STREAM,run,compare,args.seed,args.long)
                properties.stress(binary,CASES,run,compare,args.long)
                properties.report()
            elif args.self_test: self_test(args)
            elif args.coverage_only:
                histories=prefixes(binary,encoded,oracle,args.workers)
                results,counts=differential(binary,args.seed,args.generated,oracle,args.workers)
                counts.update(input_controls(binary,oracle))
                coverage(histories+results+[[oracle.initial_result('MALFORMED_FIXTURE')]],counts)
            elif args.protocol_only: protocol_check(encoded,oracle)
            elif args.mutants_only: mutants(work,binary,inputs,oracle,fixtures,args.round)
            elif args.resources_only: resources(binary,inputs,oracle)
            elif args.scales_only: scales(binary,oracle,long=args.long)
            elif not args.fixtures:
                require(args.generated==(16384 if args.long else 1024),'generated count must match qualification mode')
                killed=full_qualification(work,binary,inputs,oracle,fixtures,encoded,properties,args)
                mode_complete=True
        print(f'WALL_CLOCK seconds={time.monotonic()-start:.3f} load_average={os.getloadavg()}',flush=True)
        if mode_complete:
            definitions=mutation_definitions()
            total=sum(args.round==2 or int(d['name'][1:3])<=32 for d in definitions.MUTANTS)+len(definitions.PRODUCT)
            finish_mode(args.all,killed,total)
        return 0
    except AssertionError as error: print('FAIL '+str(error),flush=True);return 1
    except (OSError,ValueError,TypeError,SyntaxError,ImportError,RuntimeError,subprocess.SubprocessError) as error:
        print('INFRASTRUCTURE '+str(error),flush=True);return 2

if __name__=='__main__': sys.exit(main())
