#!/usr/bin/env python3
"""Local Linux checkpoint-v1 qualification, using L's owned-cluster lifecycle.

No SSH, provisioning, package installation, machine creation or lock override.
All identities, local commands and failed evidence are retained. The self-test
uses synthetic bytes, operation traces and owned ordinary subprocesses.
"""
import argparse
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shlex
import signal
import statistics
import struct
import subprocess
import sys
import tempfile
import time
import zlib

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import cases
import receipt_checks
import receipt_validator
import children
import child_launch
import child_launch_checks
import signal_regression
import reference_budget

subprocess=children.Launches()

ROOT=Path(__file__).resolve().parents[2]
KERNELS={'el8-4.18':('4.18.','el8'),'ubuntu-6.8':('6.8.','ubuntu'),'uek-6.12':('6.12.','el9')}
RECEIPT=re.compile(r'^CP_SYNCED checkpoint=(\d+) B=(\d+) E=(\d+) W=(\d+)$',re.M)
COST=re.compile(r'^CP_COST barrier_ns=(\d+) fsync_ns=(\d+) directory_ns=(\d+) whole_ns=(\d+) drain_wait_ns=(\d+) target_drain_ns=(\d+) evidence_ns=(\d+) encode_write_ns=(\d+)$',re.M)


def require(value,message):
    if not value:
        raise AssertionError(message)


def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):
            h.update(block)
    return h.hexdigest()


def dump(path,value):
    Path(path).write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')


def plan():
    rows=[]
    # Historical object labels come from the approved artifact manifest. They
    # are printed separately from regression names Test A/Test B and barrier.
    for obj in ('widened','unmodified'):
        for barrier in (False,True):
            for load in ('select1','tpcb-like'):
                for repetition in range(5):
                    rows.append(dict(name=f'{obj}-{int(barrier)}-{load}-{repetition}',kind='matrix',
                                     object=obj,barrier=barrier,load=load,seconds=120,sessions=32,ms=100))
    for obj in ('widened','unmodified'):
        for load in ('select1','tpcb-like'):
            for repetition in range(3):
                rows.append(dict(name=f'small-{obj}-{load}-{repetition}',kind='small',
                                 object=obj,barrier=True,load=load,seconds=10,sessions=8,ms=100,
                                 max_attempts=reference_budget.SMALL_STOP_ATTEMPTS))
    rows.append(dict(name='audit-30s',kind='audit',object='unmodified',barrier=True,
                     load='select1',seconds=30,sessions=8,ms=100))
    for load in ('select1','tpcb-like'):
        for repetition in range(3):
            rows.append(dict(name=f'cost-{load}-{repetition}',kind='cost',object='unmodified',
                             barrier=True,load=load,seconds=60,sessions=32,ms=1000))
    return rows


def score(path,ref,*,validate=False):
    """Bounded frame scanner, strict observation-stamp scoring, exact CP tuples.

    Memory is one bounded frame plus descriptor/attempt history, independent of
    total DATA bytes. All 12 small streams additionally use the complete frozen
    independent byte/stream reader. Large matrix runs do not claim a new S parser.
    """
    with Path(path).open('rb') as f:
        prefix=f.read(24)
        require(len(prefix)==24 and prefix[:8]==ref.MAGIC,'container header')
        major,minor,H,D,reserved=struct.unpack_from('<HHIII',prefix,8)
        require((major,minor,reserved)==(1,1,0) and H==D+28 and 28<=H<=1048576,'header schema')
        rest=f.read(H-24)
        require(len(rest)==H-24 and zlib.crc32(prefix+rest[:-4])==int.from_bytes(rest[-4:],'little'),'header checksum')
        d=ref.decode_descriptor(rest[:-4])
        previous_crc=int.from_bytes(rest[-4:],'little')
        previous=0
        at=H
        sequence=ordinal=previous_cp=max_w=records=process_records=late=equal=0
        history=dict(counters=ref.loss_baselines(d)+[p['skip'] for p in d['programs']],
                     rings=[dict(target=r['producer'],reached=r['consumer']) for r in d['rings']])
        writer_failed=False
        Ws=set()
        checkpoints=[]
        audits=[]
        stream_crc=0
        final=None
        while True:
            head=f.read(40)
            if not head:
                break
            require(final is None,'bytes after FINAL')
            require(len(head)==40,'torn frame header')
            L,kind,version,seq,self_off,prev,prev_crc,reserved=struct.unpack('<IHHQQQII',head)
            require(44<=L<=16777216,'frame bound')
            tail=f.read(L-40)
            require(len(tail)==L-40,'torn frame')
            require(zlib.crc32(head+tail[:-4])==int.from_bytes(tail[-4:],'little'),'frame CRC')
            require(seq==sequence+1 and self_off==at and prev==previous and prev_crc==previous_crc and not reserved,'frame chain')
            require(kind in (1,2,3,4) and version==(2 if kind in (2,3) else 1),'frame schema')
            payload=tail[:-4]
            if kind==1:
                require(payload and len(payload)%64==0 and len(payload)//64<=65536,'DATA size')
                stream_crc=zlib.crc32(payload,stream_crc)
                for row in ref.S.WIRE.iter_unpack(payload):
                    records+=1
                    k=row[9]
                    if k in ref.S.PROCESS:
                        process_records+=1
                        stamp=row[1] if k in (20,22,53,54,61,62,63,66,68) else row[0]
                        late+=bool(max_w and stamp<max_w)
                        equal+=stamp in Ws
            elif kind in (2,3):
                ordinal+=1
                c=ref.decode_checkpoint(payload,d,kind,ordinal,at,previous_cp,max_w)
                require(ref.barrier_consistent(c),'barrier tuple')
                reasons,cls=ref.writer_reasons(d,c,history,writer_failed)
                require(c['reasons']==reasons and c['class']==cls and (kind==2)==(not reasons),'R09 evidence')
                writer_failed|=cls==2
                for i,v in enumerate(c['loss']+c['skips']):
                    if v is not None:
                        history['counters'][i]=v
                for i,r in enumerate(c['rings']):
                    for key,v in r.items():
                        if v is not None:
                            history['rings'][i][key]=v
                max_w=c['W']
                Ws.add(max_w)
                previous_cp=at
                if c['barrier']==0:
                    audits.append(c['audit_after']-c['audit_before'])
                checkpoints.append(dict(ordinal=ordinal,B=at,E=at+L,W=max_w,class_id=cls,
                                        reasons=reasons,barrier=c['barrier'],audit=c['audit'],update=c['update'],
                                        audit_before=c['audit_before'],audit_after=c['audit_after']))
            else:
                require(len(payload)==48,'FINAL size')
                close=payload[0]
                require(close in (0,1,2) and payload[1] in (0,1),'FINAL primitives')
                require(int.from_bytes(payload[10:18],'little')==at and int.from_bytes(payload[18:26],'little')==records and
                        int.from_bytes(payload[26:30],'little')==stream_crc,'FINAL stream identity')
                require(ref.valid_receipt(ref.decode_receipt(ref.Cursor(payload[30:])),previous_cp),'FINAL receipt')
                final=dict(close=close,errors=int.from_bytes(payload[2:10],'little') if payload[1] else None)
            previous,at,sequence,previous_crc=at,at+L,seq,int.from_bytes(tail[-4:],'little')
    require(final is not None and final==dict(close=1,errors=0),'missing/failed actual close or write errors')
    require(checkpoints,'no attempts')
    result=dict(checkpoints=len(checkpoints),records=records,process_records=process_records,late_records=late,equal_records=equal,
                audit_min=min(audits) if audits else None,audit_successes=len(audits),attempts=checkpoints,
                qualified=d['qualified'],descriptor=d,stream_validated=False)
    if validate:
        answer=ref.read_bytes(Path(path).read_bytes())
        require(answer['prefix']['stop']=='EOF' and answer['disposition']=='FINAL_EVIDENCE_PRESENT' and
                answer['stream']==dict(status='VALID',reason=None) and answer['certificate']['status']=='CHECKED',
                'independent small-stream validation: '+cases.canonical(answer))
        result['stream_validated']=True
    return result


def validate_loader_configuration(log,mode,interval,barrier):
    expected=f'F7 verifier PASS mode={mode} capacity=2048 reader=1 record_bytes=64 ring_bytes=33554432'
    require(expected in log,'effective loader mode/capacity/ring/reader configuration')
    require('F7 R1 threads=2 policy=SCHED_OTHER' in log,'effective reader thread configuration')
    selectors=re.findall(r'^K16G_TEST_SETTINGS test=(\d+) hook=(\d+) every=(\d+) stage=(\d+) store_end=(\d+) drop_failure=(\d+) skip_every=(\d+) mode_mutant=(\d+)$',log,re.M)
    require(selectors==[('1','0','0','0','0','0','0','0')],'unexpected test selectors')
    policy=re.findall(r'^CP_POLICY qualified=(\d+) interval_ms=(\d+) no_barrier=(\d+)$',log,re.M)
    require(policy==[('1',str(interval),str(int(not barrier)))],'actual checkpoint/barrier policy')


def verify_reader_policy(pid):
    tids=[int(p.name) for p in Path('/proc',str(pid),'task').iterdir()]
    require(len(tids)==3,'reader thread population')
    require(all(os.getpriority(os.PRIO_PROCESS,tid)==-10 and os.sched_getscheduler(tid)==os.SCHED_OTHER for tid in tids),'actual reader nice/scheduler policy')


def validate_audit_owner(log,pid):
    matches=re.findall(r'^CP_AUDIT_OWNER loader_pid=(\d+) observed_owner=(\d+)$',log,re.M)
    require(matches==[(str(pid),str(pid))],'loader-pid audit attribution')


def validate_receipts(summary,log,barrier):
    receipts=[tuple(map(int,m)) for m in RECEIPT.findall(log)]
    attempts={a['ordinal']:a for a in summary['attempts']}
    previous=0
    for ordinal,B,E,W in receipts:
        require(ordinal>previous,'duplicate/out-of-order receipt')
        previous=ordinal
        require(ordinal in attempts,'receipt for omitted attempt')
        cp=attempts[ordinal]
        require((B,E,W)==(cp['B'],cp['E'],cp['W']) and cp['class_id']==0,'receipt identity/class')
    if barrier:
        require(len(receipts)==summary['checkpoints'],'omitted failed attempt or absent sync receipt')
        require(summary['audit_successes']==summary['checkpoints'] and summary['audit_min']>=1,'missing/non-rising audit')
        require(summary['late_records']==0,'strict late record with barrier')
    else:
        require(all(a['barrier']==1 and a['update']==0 and a['audit']==1 and
                    a['audit_before'] is not None and a['audit_after']==a['audit_before'] and
                    {3,26}<=set(a['reasons'])<={3,25,26} for a in summary['attempts']),
                'negative barrier arm has an unrelated failure or unavailable audit')
    return len(receipts)


CLEANUP_RESERVE=120


def confirm_receipts(path,log,ref,*,deadline=None,small=False,reference_coefficient=None):
    """Supervise independent validation, preserving cleanup/report time.

    k=4 is fixed from the measured frozen-reader cost, never reduced to fit a
    run. All small-stream receipts use both validators. Timeout is INCOMPLETE.
    """
    del ref  # the worker imports and hash-checks the frozen oracle itself
    deadline=deadline if deadline is not None else time.monotonic()+300
    until=deadline-CLEANUP_RESERVE
    remaining=until-time.monotonic()
    if remaining<=0:
        raise receipt_validator.Incomplete('INCOMPLETE receipt worker cleanup reserve')
    receipts=[tuple(map(int,m)) for m in RECEIPT.findall(log)]
    if small:
        require(reference_coefficient is not None,'small-stream cost preflight required')
        reference_budget.calls(receipts,Path(path).stat().st_size,len(receipts),reference_coefficient)
    request=dict(path=str(Path(path).resolve()),receipts=receipts,deadline=until,small=small)
    if reference_coefficient is not None:
        request['reference_coefficient']=reference_coefficient
    try:
        process=subprocess.Popen([sys.executable,'-B',str(Path(__file__).with_name('receipt_checks.py'))],
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True,launch_deadline=until)
    except subprocess.TimeoutExpired:
        raise receipt_validator.Incomplete('INCOMPLETE receipt worker deadline exhausted during startup') from None
    try:
        output,error=process.communicate(json.dumps(request),timeout=max(0,until-time.monotonic()))
    except BaseException as error:
        try: os.killpg(process.pid,signal.SIGKILL)
        except ProcessLookupError: pass
        process.communicate()
        if isinstance(error,subprocess.TimeoutExpired):
            raise receipt_validator.Incomplete('INCOMPLETE receipt worker deadline exhausted during supervision') from None
        raise
    result=json.loads(output)
    if process.returncode:
        if result.get('error')=='Incomplete':
            raise receipt_validator.Incomplete(result['message'])
        raise AssertionError(result.get('message',error))
    require(result['validator']==len(receipts),'incomplete receipt validation')
    require(result['receipts']==len(receipts),'receipt worker input count')
    expected_reference=len(receipts) if small else min(receipt_checks.REFERENCE_K,len(receipts))
    require(result['reference']==expected_reference,'incomplete frozen-reference confirmation')
    return result


def finish_small_streams(h,rows,ref):
    small=[row for row in rows if row['kind']=='small']
    require(len(small)==12,'unexercised small-stream phase')
    samples=[sample for row in rows if row['kind']=='matrix'
             for sample in row['receipt_validation']['reference_samples']]
    streams=[]
    for row in small:
        directory=h.evidence/row['name']
        receipts=[tuple(map(int,m)) for m in RECEIPT.findall((directory/'recorder.log').read_text())]
        streams.append(dict(name=row['name'],receipts=receipts,attempts=row['checkpoints'],
                            size=(directory/'capture.container').stat().st_size))
    coefficient,projections=reference_budget.preflight(samples,streams,h.deadline-CLEANUP_RESERVE-time.monotonic())
    for row in small:
        h.current=row
        h.directory=h.evidence/row['name']
        h.guard()
        for call in projections[row['name']]:
            print('REFERENCE_PROJECTION '+cases.canonical(dict(run=row['name'],**call,load_average=os.getloadavg())),flush=True)
        row['receipt_validation']=confirm_receipts(h.directory/'capture.container',
            (h.directory/'recorder.log').read_text(),ref,deadline=h.deadline,small=True,reference_coefficient=coefficient)
        row['stream_validated']=True
        dump(h.directory/'result.json',row)
        print(receipt_line(h.p8_kernel,row['name'],row['receipts'],row['receipt_validation']['validator'],row['receipt_validation']['reference']),flush=True)
        print('RECEIPT_WORK '+cases.canonical(dict(run=row['name'],**row['receipt_validation'])),flush=True)


def receipt_line(kernel,run,receipts,validated,reference):
    require(receipts==validated and 0<=reference<=receipts,'incomplete receipt checks')
    return f'RECEIPTS kernel={kernel} run={run} receipts={receipts} validator={validated} reference={reference}'


def matrix_verdict(rows):
    matrix=[r for r in rows if r['kind']=='matrix']
    A=[r for r in matrix if r['barrier']]
    B=[r for r in matrix if not r['barrier'] and r['object']=='widened']
    require(len(A)==20 and len(B)==10 and len(matrix)==40,'unexercised 2x2 matrix')
    require(all(r['checkpoints']>=500 for r in matrix),'fewer than 500 checkpoints/run')
    require(all(r['process_records']>=r['checkpoints'] for r in A),'Test A: empty/insufficient process capture')
    require(all(r['process_records']>=r['checkpoints'] for r in B),'Test B: empty/insufficient process capture')
    require(all(r['late_records']==0 and r['audit_min'] is not None and r['audit_min']>=1 and r['receipts']==r['checkpoints'] for r in A),'Test A')
    require(all(r['late_records']>=1 for r in B),'Test B: widened no-barrier control unexercised')
    small=[r for r in rows if r['kind']=='small']
    require(len(small)==12 and all(r['stream_validated'] for r in small),'small streams')
    require(all(1<=r['checkpoints']<=reference_budget.SMALL_MAX_ATTEMPTS for r in small),'small streams exceed twelve attempts')
    audit=[r for r in rows if r['kind']=='audit']
    require(len(audit)==1 and audit[0]['audit_min']>=1 and audit[0]['audit_successes']==audit[0]['checkpoints'],'30-second audit')
    return ['TEST_A runs=20 passed=20 late_records=0 audit_min>=1',
            'TEST_B widened_runs=10 late_runs=10','SMALL_STREAMS valid=12/12']


def cost_lines(rows,kernel):
    lines=[]
    for load in ('select1','tpcb-like'):
        cells=[r for r in rows if r['kind']=='cost' and r['load']==load]
        require(len(cells)==3,'cost repetitions')
        samples=[sample for cell in cells for sample in cell['costs']]
        require(samples and all(len(sample)==8 and min(sample)>=0 for sample in samples),'cost samples')
        fields=[]
        for i,name in ((0,'barrier'),(1,'fsync'),(3,'whole'),(4,'drain_wait'),(5,'target_drain'),(6,'evidence'),(7,'encode_write')):
            values=[s[i] for s in samples]
            fields += [f'{name}_median_ns={int(statistics.median(values))}',f'{name}_max_ns={max(values)}']
        lines.append(f'CHECKPOINT_COST kernel={kernel} load={load} n={len(samples)} '+' '.join(fields)+f' load_average={os.getloadavg()}')
        directory=[s[2] for s in samples if s[2]>0]
        require(directory,'directory cost missing')
        lines.append(f'DIRECTORY_COST kernel={kernel} load={load} n={len(directory)} median_ns={int(statistics.median(directory))} max_ns={max(directory)} load_average={os.getloadavg()}')
    return lines


def persistence_model(raw,trace,ref):
    """Enumerate crash prefixes under successful file+directory sync guarantees.

    No claim about actual power loss or a storage device violating fsync is made.
    Receipt plus the independent reader is the only modeled publication rule.
    """
    written=durable=published=0
    directory=False
    checks=0
    for e in trace:
        name,a,b,rc=e
        if name=='write.end':
            written=b
        elif name=='op.end' and a==5 and rc==0:
            durable=written
        elif name=='op.end' and a==6 and rc==0:
            directory=True
        elif name=='synced':
            answer=ref.read_bytes(raw[:written])
            clean=answer['last_clean']
            if clean and clean['checkpoint']==a:
                require(directory and durable>=clean['end'],'publication precedes persistence')
                published=max(published,b)
        # At each callback return, every crash suffix permitted by the model
        # must retain the last *published* boundary, including torn later frames.
        if published:
            for k in range(durable,written+1):
                result=ref.read_bytes(raw[:k])
                current=result['last_clean']['W'] if result['last_clean'] else 0
                require(directory and current>=published,'lost previously published boundary')
                checks+=1
    return checks


def lock_parser_self_test():
    """fdinfo parsing for machine_lock_holder: only an exclusive flock on the inode."""
    st=os.stat(__file__)
    dev=f'{os.major(st.st_dev):02x}:{os.minor(st.st_dev):02x}:{st.st_ino}'
    held=f'pos:\t0\nflags:\t0100001\nmnt_id:\t29\nino:\t{st.st_ino}\nlock:\t1: FLOCK  ADVISORY  WRITE 4242 {dev} 0 EOF\n'
    require(fdinfo_holds_exclusive_flock(held,st),'lock parser: exclusive flock not recognised')
    for name,text in (('shared',held.replace('WRITE','READ ')),('posix',held.replace('FLOCK','POSIX')),
                      ('other-inode',held.replace(f':{st.st_ino} ',f':{st.st_ino+1} ')),('no-lock',held.split('lock:')[0])):
        require(not fdinfo_holds_exclusive_flock(text,st),'lock parser control survived '+name)
    print('LOCK_PARSER PASS exclusive=HELD shared/posix/other-inode/no-lock=REFUSED',flush=True)


def self_test():
    lock_parser_self_test()
    identity_controls()
    live_stage_controls()
    child_launch_checks.self_test()
    ref=cases.oracle()
    receipt_checks.self_test(ref)
    reference_budget.self_test()
    matrix=plan()[:40]
    require(all(row['seconds']==120 for row in matrix),'matrix duration')
    require(all(row['object']=='widened' and not row['barrier'] for row in matrix[:10]),'negative controls must run first')
    require(all(row['max_attempts']==8 and row['sessions']==8 and row['ms']==100
                for row in plan() if row['kind']=='small'),'small stream workload/cap')
    signal_regression.regression(subprocess,Path(__file__).resolve())
    small_phase_self_test(ref)
    with tempfile.TemporaryDirectory(prefix='p8-qualify-self-') as tmp:
        raw=cases.expected(cases.fixed(ref)[0],ref)
        path=Path(tmp)/'container'
        path.write_bytes(raw)
        s=score(path,ref)
        cp=s['attempts'][0]
        log=f"CP_SYNCED checkpoint={cp['ordinal']} B={cp['B']} E={cp['E']} W={cp['W']}"
        require(confirm_receipts(path,log,ref)['validator']==1,'real-prefix receipt confirmation')
        for extra in (-1,.001):
            try:
                confirm_receipts(path,log,ref,deadline=time.monotonic()+CLEANUP_RESERVE+extra)
            except receipt_validator.Incomplete:
                print('RECEIPT_WORKER INCOMPLETE exhausted=CAUGHT mode='+('reserve' if extra<0 else 'supervised'))
            else:
                raise AssertionError('exhausted receipt worker passed')
        require(s['late_records']==0 and s['checkpoints']==1 and s['audit_min']==1,'scorer clean')
        descriptor=s['descriptor']
        expected={k:descriptor[k].hex() for k in ref.DIGESTS}
        boot=descriptor['boot_id'].hex()
        descriptor_identity(descriptor,expected,boot)
        for field in ('loader','boot_id','capture_id'):
            changed=dict(descriptor)
            changed[field]=bytes(16 if field.endswith('_id') else 32)
            try:
                descriptor_identity(changed,expected,boot)
            except AssertionError:
                pass
            else:
                raise AssertionError('identity control survived '+field)
        # Strict equality is not lateness; actual moved byte fixtures qualify
        # only the scorer, never the live Test B workload.
        terminal=dict(kind=78,flags=16,ts=100,end=100,pre1=100)
        for stamp,wanted in ((9,1),(10,0),(11,0)):
            f=dict(id='scorer',description='strict observation stamp',blocks=[dict(type='CLEAN',W=10),
                dict(type='DATA',records=[dict(kind=32,pid=7,seq=1,flags=24,ts=stamp,end=stamp),terminal]),
                dict(type='FINAL',close_status='OK',write_errors=0)])
            path.write_bytes(ref.fixture_bytes(f))
            got=score(path,ref)
            require(got['late_records']==wanted and got['equal_records']==int(stamp==10),'strict scorer')
            require(got['process_records']==1 and got['records']==2,'process population excludes run records')
        # A schema-valid CLEAN claim over a sequence gap is unusable to the
        # independent reader, even though its receipt agrees with its frame.
        unconfirmed=cases.expected(next(c for c in cases.fixed(ref) if c['name']=='prefix-gap'),ref)
        path.write_bytes(unconfirmed)
        bad_summary=score(path,ref)
        cp=bad_summary['attempts'][0]
        bad_log=f"CP_SYNCED checkpoint={cp['ordinal']} B={cp['B']} E={cp['E']} W={cp['W']}"
        validate_receipts(bad_summary,bad_log,True)
        try:
            confirm_receipts(path,bad_log,ref)
        except AssertionError as error:
            require(str(error).startswith('receipt-reader-confirmation:'),'wrong confirmation failure')
        else:
            raise AssertionError('unconfirmed receipt survived')
        print('SELF_TEST_CONTROL unconfirmed-receipt CAUGHT receipt-reader-confirmation')
        empty=cases.expected(next(c for c in cases.fixed(ref) if c['name']=='empty'),ref)
        path.write_bytes(empty)
        empty_summary=score(path,ref)
        require(empty_summary['process_records']==0,'empty capture control population')
        negative=dict(checkpoints=1,attempts=[dict(ordinal=1,B=658,E=1054,W=10,class_id=2,
                      reasons=[3,26],barrier=1,update=0,audit=1,audit_before=0,audit_after=0)])
        validate_receipts(negative,'',False)
        changed=copy.deepcopy(negative)
        changed['attempts'][0]['reasons'].append(5)
        try:
            validate_receipts(changed,'',False)
        except AssertionError:
            pass
        else:
            raise AssertionError('unrelated negative-arm failure survived')
        fake=[]
        for p in plan():
            count=8 if p['kind']=='small' else 550
            fake.append(dict(p,checkpoints=count,process_records=count,late_records=int(p['kind']=='matrix' and not p['barrier'] and p['object']=='widened'),
                             audit_min=1,audit_successes=count,receipts=count,stream_validated=True,costs=[[10,20,5,40,1,1,1,2],[11,22,0,45,2,1,1,2]]))
        small=[row for row in fake if row['kind']=='small']
        small[0].update(checkpoints=9,receipts=9)
        small[1].update(checkpoints=12,receipts=12)
        config_log='F7 verifier PASS mode=160 capacity=2048 reader=1 record_bytes=64 ring_bytes=33554432\nF7 R1 threads=2 policy=SCHED_OTHER\nK16G_TEST_SETTINGS test=1 hook=0 every=0 stage=0 store_end=0 drop_failure=0 skip_every=0 mode_mutant=0\nCP_POLICY qualified=1 interval_ms=100 no_barrier=0'
        validate_loader_configuration(config_log,160,100,True)
        for before,after in (('interval_ms=100','interval_ms=1'),('no_barrier=0','no_barrier=1'),('capacity=2048','capacity=2')):
            try:
                validate_loader_configuration(config_log.replace(before,after),160,100,True)
            except AssertionError:
                pass
            else:
                raise AssertionError('effective configuration control survived')
        validate_audit_owner('CP_AUDIT_OWNER loader_pid=101 observed_owner=101',101)
        try:
            validate_audit_owner('CP_AUDIT_OWNER loader_pid=101 observed_owner=102',101)
        except AssertionError:
            pass
        else:
            raise AssertionError('audit attribution control survived')
        matrix_verdict(fake)
        cost_lines(fake,'self-test')
        for change in ('late','audit','control','validation','omission','empty-A','empty-B','count-A','count-B','small-count'):
            bad=copy.deepcopy(fake)
            if change=='late': next(r for r in bad if r['barrier'])['late_records']=1
            elif change=='audit': next(r for r in bad if r['barrier'])['audit_min']=0
            elif change=='control': next(r for r in bad if not r['barrier'] and r['object']=='widened')['late_records']=0
            elif change=='validation': next(r for r in bad if r['kind']=='small')['stream_validated']=False
            elif change=='count-A': next(r for r in bad if r['barrier'])['checkpoints']=499
            elif change=='count-B': next(r for r in bad if not r['barrier'] and r['object']=='widened')['checkpoints']=499
            elif change=='small-count': next(r for r in bad if r['kind']=='small')['checkpoints']=13
            elif change=='empty-A': next(r for r in bad if r['barrier'])['process_records']=empty_summary['process_records']
            elif change=='empty-B': next(r for r in bad if not r['barrier'] and r['object']=='widened')['process_records']=0
            else: bad.pop(0)
            try:
                matrix_verdict(bad)
            except AssertionError as error:
                if change.startswith('count-'):
                    require(str(error)=='fewer than 500 checkpoints/run','wrong checkpoint floor failure')
                    print('SELF_TEST_CONTROL '+change+' CAUGHT '+str(error))
                if change.startswith('empty-'):
                    require(str(error).startswith('Test '+change[-1]+': empty/insufficient process capture'),'wrong empty-capture failure')
                    print('SELF_TEST_CONTROL '+change+' CAUGHT '+str(error))
                if change=='small-count':
                    require(str(error)=='small streams exceed twelve attempts','wrong small-stream cap failure')
                    print('SELF_TEST_CONTROL '+change+' CAUGHT '+str(error))
            else:
                raise AssertionError('qualification corruption survived '+change)
        trace=[['write.end',len(raw),len(raw),0],['op.end',5,0,0],['op.end',6,0,0],['synced',1,101,0]]
        require(persistence_model(raw,trace,ref)>0,'persistence reach')
        for missing in (5,6):
            changed=[e for e in trace if not(e[0]=='op.end' and e[1]==missing)]
            try:
                persistence_model(raw,changed,ref)
            except AssertionError:
                pass
            else:
                raise AssertionError('persistence ordering control survived')
    print('PERSISTENCE_MODEL PASS missing-file-sync=CAUGHT missing-directory-sync=CAUGHT')
    print('SELF_TEST PASS strict/equal stamps matrix audit controls validation omission identity cost persistence empty-capture receipt-confirmation')


def small_phase_self_test(ref):
    """Exercise the production phase boundary, including refusal before launch."""
    from types import SimpleNamespace
    def fixture(attempts):
        blocks=[dict(type='DATA',records=[dict(kind=32,ts=1,end=1,pid=7,seq=1,flags=24)])]
        blocks += [dict(type='CLEAN',W=w) for w in range(10,10*attempts+1,10)]
        blocks += [dict(type='DATA',records=[dict(kind=78,ts=200,end=200,pre1=200,flags=16)]),
                   dict(type='FINAL',close_status='OK',write_errors=0)]
        return ref.fixture_bytes(dict(id='bounded-small',description=f'{attempts} attempts and FINAL',blocks=blocks))
    raw=fixture(8)
    with tempfile.TemporaryDirectory(prefix='p8-small-phase-') as tmp:
        root=Path(tmp)
        path=root/'container'
        path.write_bytes(raw)
        summary=score(path,ref)
        log='\n'.join(f"CP_SYNCED checkpoint={cp['ordinal']} B={cp['B']} E={cp['E']} W={cp['W']}" for cp in summary['attempts'])
        # A real timed reader call supplies the same model input shape as a
        # matrix worker. The oracle is never replaced in the passing control.
        start=time.monotonic()
        first=summary['attempts'][0]
        ref.read_bytes(raw[:first['E']])
        sample=dict(ordinal=1,bytes=first['E'],seconds=time.monotonic()-start,load_average=os.getloadavg())
        rows=[dict(kind='matrix',receipt_validation=dict(reference_samples=[sample]))]
        for i in range(12):
            name=f'small-self-{i}'
            directory=root/name
            directory.mkdir()
            (directory/'capture.container').write_bytes(raw)
            (directory/'recorder.log').write_text(log)
            rows.append(dict(name=name,kind='small',checkpoints=8,receipts=8,stream_validated=False))
        h=SimpleNamespace(evidence=root,p8_kernel='self-test',deadline=time.monotonic()+CLEANUP_RESERVE,
                          guard=lambda:None)
        launches=0
        original=globals()['confirm_receipts']
        def unexpected(*args,**kw):
            nonlocal launches
            launches+=1
            raise AssertionError('reference worker launched before small-stream preflight')
        try:
            globals()['confirm_receipts']=unexpected
            try:
                finish_small_streams(h,rows,ref)
            except receipt_validator.Incomplete:
                require(launches==0,'small-stream refusal launched reference')
                require(not any(row.get('stream_validated') for row in rows),'refusal marked a stream valid')
                print('SMALL_STREAM_PHASE_REFUSAL PARTIAL reference_workers=0 reference_calls=0 exhausted=CAUGHT')
            else:
                raise AssertionError('production small-stream phase refusal survived')
        finally:
            globals()['confirm_receipts']=original
        h.deadline=time.monotonic()+CLEANUP_RESERVE+3600
        finish_small_streams(h,rows,ref)
        small=rows[1:]
        require(all(row['stream_validated'] and row['receipt_validation']['validator']==8 and
                    row['receipt_validation']['reference']==8 for row in small),'eight-receipt small-stream confirmation')
        print('SMALL_STREAM_PHASE PASS streams=12 receipts=96 validator=96 reference=96 final_validations=12')
        # A late stop must pass the same production phase, with every receipt
        # and the full FINAL checked. Thirteen must refuse before any worker.
        row=small[0]
        for attempts in (9,12,13):
            path=root/row['name']/'capture.container'
            path.write_bytes(fixture(attempts))
            summary=score(path,ref)
            log='\n'.join(f"CP_SYNCED checkpoint={cp['ordinal']} B={cp['B']} E={cp['E']} W={cp['W']}" for cp in summary['attempts'])
            (path.parent/'recorder.log').write_text(log)
            row.update(checkpoints=attempts,receipts=attempts,stream_validated=False)
            if attempts<=reference_budget.SMALL_MAX_ATTEMPTS:
                finish_small_streams(h,rows,ref)
                checked=row['receipt_validation']
                require(row['stream_validated'] and checked['validator']==attempts and
                        checked['reference']==attempts,'late-stop receipt confirmation')
                print(f'SMALL_STREAM_LATE_STOP PASS attempts={attempts} validator={attempts} reference={attempts} final_validations=1')
            else:
                try:
                    globals()['confirm_receipts']=unexpected
                    try:
                        finish_small_streams(h,rows,ref)
                    except receipt_validator.Incomplete as error:
                        require('exceeds twelve attempts' in str(error),'wrong small-stream refusal')
                        require(launches==0 and not row['stream_validated'],'oversized stream launched reference')
                        print('SMALL_STREAM_PHASE_CAP PARTIAL attempts=13 max=12 reference_workers=0 reference_calls=0 exhausted=CAUGHT')
                    else:
                        raise AssertionError('oversized small-stream phase passed')
                finally:
                    globals()['confirm_receipts']=original


def load_lifecycle(config):
    directory=Path(config['lifecycle_dir']).resolve()
    expected=config['lifecycle_sha256']
    require(set(expected)=={'run.py','scan.py','controls.py','workloads.py'},'complete L lifecycle identity required')
    for name,want in expected.items():
        require(digest(directory/name)==want,'L lifecycle identity '+name)
    sys.path.insert(0,str(directory))
    spec=importlib.util.spec_from_file_location('p8_existing_lifecycle',directory/'run.py')
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def safe_external(path):
    p=Path(path).resolve()
    require(p.is_absolute() and p!=Path('/') and p!=ROOT and ROOT not in p.parents,'external non-root path required: '+str(p))
    return p


def stop_owned(process):
    if process.poll() is not None:
        return
    os.killpg(process.pid,signal.SIGINT)
    try:
        process.wait(timeout=30)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid,signal.SIGKILL)
        process.wait(timeout=10)
        raise RuntimeError('unsafe cleanup: owned process stop timeout')


def capture(h,life,step,config,ref):
    h.current=step
    h.directory=h.evidence/step['name']
    h.directory.mkdir()
    h.guard()
    h.ensure_server()
    pm,identity,mwei,mapping=h.pie_parameters()
    obj=config['objects'][step['object']]
    require(digest(obj['path'])==obj['sha256'],'BPF object identity')
    build=Path(config['build_dir']).resolve()
    loader=build/'pure_capture_loader'
    require(digest(loader)==config['loader_sha256'],'loader identity')
    env=life.clean_env(build)
    env.update(K16G_TEST='1',K16_READER='1',K16_THREADS='2',K16_CAPACITY='2048',
               K15_RING_BYTES='33554432',K15_POLL_US='1000',K16_PSQL=str(h.pg('psql')),
               K16_PORT=str(config['port']),K16G_OBJECT=str(Path(obj['path']).resolve()),
               PGWT_CP_KERNEL_MANIFEST=str(Path(config['kernel_manifest']).resolve()),
               PGWT_CP_QUALIFICATION=str(Path(config['barrier_dossier']).resolve()),
               PGWT_CP_TRACING_APPLICABLE=str(config['tracing_applicable']),PGWT_CP_INTERVAL_MS=str(step['ms']))
    if not step['barrier']:
        env['PGWT_CP_NO_BARRIER']='1'
    raw=h.directory/'capture.container'
    command=['nice','-n','-10',str(loader),'32',str(pm),str(h.pg('postgres').resolve()),identity['table_path'],identity['load'],mwei,str(raw)]
    pgbench=['sudo','-u',config['pg_user'],str(h.pg('pgbench')),'-h',config['socket_dir'],'-p',str(config['port']),
             '-U',config['pg_user'],'-c',str(step['sessions']),'-j',str(min(step['sessions'],32)),'-T',str(step['seconds']+90),config['database']]
    if step['load']=='select1':
        script=h.directory/'select.sql'
        script.write_text('SELECT 1;\n')
        pgbench[-1:-1]=['-f',str(script)]
    else:
        pgbench[-1:-1]=['-b','tpcb-like']
    hogs=[]
    processes=[]
    started=time.monotonic_ns()
    metadata=dict(step=step,command=command,environment=env,identity=identity,mapping=mapping,
                  loader_sha256=digest(loader),bpf_sha256=digest(obj['path']),kernel=os.uname().release,
                  boot_id=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),historical_object_label=obj['historical_label'])
    dump(h.directory/'capture-input.json',metadata)
    h.event(dict(event='p8_capture_start',step=step['name'],command=command,environment=env))
    try:
        if step['object']=='unmodified':
            for _ in range(2*os.cpu_count()):
                process=subprocess.Popen([sys.executable,'-c','import os; os.setpriority(os.PRIO_PROCESS,0,0)\nwhile True: pass'],
                                         env=env,start_new_session=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
                processes.append(process)
                hogs.append(process)
                life.record_process(h.directory,process.pid,'nice0-hog')
        with (h.directory/'pgbench.log').open('w') as loadlog, (h.directory/'recorder.log').open('w') as log:
            load=subprocess.Popen(pgbench,env=env,stdout=loadlog,stderr=subprocess.STDOUT,start_new_session=True)
            processes.append(load)
            life.record_process(h.directory,load.pid,'pgbench')
            # Readiness is an actual session count, before recorder attachment.
            ready=time.monotonic()+60
            while int(h.sql("SELECT count(*) FROM pg_stat_activity WHERE application_name='pgbench'").strip())<step['sessions']:
                require(load.poll() is None and time.monotonic()<ready,'workload readiness')
                h.guard()
                time.sleep(.05)
            rec=subprocess.Popen(command,cwd=build,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            processes.append(rec)
            life.record_process(h.directory,rec.pid,'recorder')
            attach=time.monotonic()+60
            opened=None
            while time.monotonic()<attach:
                text=(h.directory/'recorder.log').read_text()
                match=re.search(r'gate_open=(\d+) ok',text)
                if match and 'F7 R1 threads=2 policy=SCHED_OTHER' in text:
                    opened=int(match[1])
                    break
                require(rec.poll() is None,'loader attachment failed')
                h.guard()
                time.sleep(.05)
            require(opened is not None,'gate/reader attachment timeout')
            validate_loader_configuration(text,32|identity['table_mode'],step['ms'],step['barrier'])
            verify_reader_policy(rec.pid)
            for process in processes:
                life.record_process(h.directory,process.pid,'capture-ready')
            until=opened/1e9+step['seconds']
            next_monitor=0
            while time.monotonic()<until:
                h.guard()
                require(rec.poll() is None and load.poll() is None and all(p.poll() is None for p in hogs),'owned capture child exited')
                if step['kind']=='small':
                    # CP_COST is flushed after an attempt ends. Request graceful
                    # Stop at eight during the existing 100-ms delay. From six
                    # onwards, only poll: a monitor round can outlast the delay.
                    attempts=len(COST.findall((h.directory/'recorder.log').read_text()))
                    if attempts>=step['max_attempts']:
                        break
                # Preserve the existing half-second population/ownership checks.
                # Small streams poll the flushed attempt count every 5 ms, not
                # a new SQL command and /proc tree walk every 5 ms.
                if (step['kind']!='small' or attempts<6) and time.monotonic()>=next_monitor:
                    h.record_cluster()
                    verify_reader_policy(rec.pid)
                    require(int(h.sql("SELECT count(*) FROM pg_stat_activity WHERE application_name='pgbench'").strip())>=step['sessions'],'workload population')
                    next_monitor=time.monotonic()+.5
                    if step['kind']=='small' and len(COST.findall((h.directory/'recorder.log').read_text()))>=step['max_attempts']:
                        break
                time.sleep(min(.005 if step['kind']=='small' else .5,max(0,until-time.monotonic())))
            stop_owned(rec)
            require(rec.returncode==0,'loader exit '+str(rec.returncode))
    finally:
        failures=[]
        for process in reversed(processes):
            try:
                stop_owned(process)
            except Exception as error:
                failures.append(str(error))
        dump(h.directory/'cleanup.json',dict(failures=failures,processes=[dict(pid=p.pid,exit=p.returncode) for p in processes]))
        require(not failures,'unsafe cleanup: '+str(failures))
    h.kernel_guard(started)
    _,new=h.cleanup_objects()
    require(not any(new.values()),'unsafe cleanup: BPF remnants')
    text=(h.directory/'recorder.log').read_text()
    validate_audit_owner(text,rec.pid)
    result=score(raw,ref)
    require(result['qualified']==1,'unqualified descriptor')
    descriptor=result.pop('descriptor')
    expected_digests=dict(recorder=obj['sha256'],loader=config['loader_sha256'],postgres=identity['postgres'],sites=identity['table'],
                          kernel=digest(config['kernel_manifest']),qualification=digest(config['barrier_dossier']))
    descriptor_identity(descriptor,expected_digests,metadata['boot_id'])
    result['receipts']=validate_receipts(result,text,step['barrier'])
    if step['kind']=='small':
        print(f"SMALL_STREAM_ATTEMPTS run={step['name']} attempts={result['checkpoints']} "
              f"stop_target={step['max_attempts']} max={reference_budget.SMALL_MAX_ATTEMPTS}",flush=True)
        require(1<=result['checkpoints']<=reference_budget.SMALL_MAX_ATTEMPTS,'small-stream maximum twelve attempts exceeded')
    else:
        result['receipt_validation']=confirm_receipts(raw,text,ref,deadline=h.deadline)
    result['costs']=[list(map(int,m)) for m in COST.findall(text)]
    require(len(result['costs'])==result['checkpoints'],'attempt cost count')
    result.update(step,historical_object_label=obj['historical_label'])
    dump(h.directory/'result.json',result)
    h.event(dict(event='p8_capture_end',step=step['name'],result=result))
    if step['kind']!='small':
        print(receipt_line(h.p8_kernel,step['name'],result['receipts'],result['receipt_validation']['validator'],result['receipt_validation']['reference']),flush=True)
        print('RECEIPT_WORK '+cases.canonical(dict(run=step['name'],**result['receipt_validation'])),flush=True)
    if step['kind']=='matrix' and step['object']=='widened' and not step['barrier']:
        require(result['checkpoints']>=500 and result['process_records']>=result['checkpoints'] and result['late_records']>0,'Test B: widened no-barrier control unexercised')
        print(f"NEGATIVE_CONTROL run={step['name']} scoring=RED late_records={result['late_records']}",flush=True)
    print(('ARM ' if step['kind']=='matrix' else 'CAPTURE ')+cases.canonical({k:result[k] for k in ('name','object','historical_object_label','barrier','checkpoints','records','process_records','late_records','equal_records','audit_min')}),flush=True)
    return result


def descriptor_identity(descriptor,expected,boot):
    require(all(descriptor[k].hex()==v for k,v in expected.items()),'actual descriptor artifact identity')
    require(descriptor['boot_id'].hex()==boot.replace('-',''),'actual boot identity')
    require(descriptor['capture_id']!=bytes(16),'actual capture identity')


MACHINE_LOCK='/tmp/pgwt-box-check.lock'
QUALIFIED_BUILDS=Path(__file__).resolve().with_name('qualified_builds.json')
STAGED_MACHINE_CONFIG='/srv/p8/machine.json'
IDENTITY_FIELDS=('kernel','kernel_release','vmlinux_sha256','kernel_manifest_sha256','dossier_sha256','loader_sha256',
                 'objects','widened_source_sha256','widened_build_dir','tracing_applicable','lifecycle_sha256',
                 'kernel_manifest_document','dossier_document')


class NotQualified(Exception):
    """The running kernel release is not in the in-tree list of qualified builds."""


def fdinfo_holds_exclusive_flock(text,st):
    """True when a /proc/PID/fdinfo text lists an exclusive flock on st's inode.

    The kernel lists in fdinfo only the locks owned by that open file
    description, so a match means this descriptor holds the lock itself.
    """
    for line in text.splitlines():
        match=re.match(r'^lock:\s+\d+:\s+FLOCK\s+ADVISORY\s+WRITE\s+-?\d+\s+([0-9a-f]+):([0-9a-f]+):(\d+)\s',line+' ')
        if (match and int(match[1],16)==os.major(st.st_dev) and int(match[2],16)==os.minor(st.st_dev)
                and int(match[3])==st.st_ino):
            return True
    return False


def machine_lock_holder(lock=MACHINE_LOCK):
    """Prove this process runs under box-check's machine-wide lock.

    sudo closes inherited descriptors >= 3, so fd 9 never reaches this
    process. Instead an ancestor (box-check's or CI's shell, which ran
    `exec 9>LOCK; flock 9`) must own, through one of its own descriptors,
    the exclusive flock on the lock file's inode, and the kernel must refuse
    a fresh non-blocking exclusive flock on the same file. Outside the lock
    no ancestor owns it (or nobody does), so the check cannot pass there.
    """
    import fcntl
    st=os.stat(lock)
    pid=os.getpid()
    chain=[]
    holder=None
    while pid>0 and holder is None:
        chain.append(pid)
        fds=Path('/proc',str(pid),'fd')
        for fd in sorted(os.listdir(fds),key=int):
            try:
                target=os.stat(fds/fd)
                info=Path('/proc',str(pid),'fdinfo',fd).read_text()
            except OSError:
                continue
            if (target.st_dev,target.st_ino)==(st.st_dev,st.st_ino) and fdinfo_holds_exclusive_flock(info,st):
                holder=(pid,int(fd),Path('/proc',str(pid),'comm').read_text().strip())
                break
        pid=int(re.search(r'^PPid:\s*(\d+)$',Path('/proc',str(pid),'status').read_text(),re.M)[1])
    require(holder is not None,f'not under the box-check machine lock: no ancestor of pid {os.getpid()} '
            f'(ancestors {chain}) owns an exclusive flock on {lock}')
    probe=os.open(lock,os.O_RDONLY|os.O_CLOEXEC)
    try:
        fcntl.flock(probe,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:
        pass
    else:
        raise AssertionError('machine lock '+lock+' is free: a fresh exclusive flock succeeded')
    finally:
        os.close(probe)
    return holder


def document_bytes(value):
    return (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()


def qualified_builds(path=QUALIFIED_BUILDS):
    """Load the in-tree table and refuse one that disagrees with itself."""
    table=json.loads(Path(path).read_text())
    require(table.get('schema')=='p8-qualified-builds-v1','qualified builds schema')
    require(set(table['product_sources'])==set(table['product_sources_cite']) and table['product_sources'],'product source citations')
    builds={}
    for entry in table['builds']:
        require(set(entry)==set(IDENTITY_FIELDS)|{'cite'} and set(entry['cite'])==set(IDENTITY_FIELDS),
                'qualified build fields and citations '+str(entry.get('kernel_release')))
        require(entry['kernel_release'] not in builds,'duplicate qualified release')
        manifest,dossier=entry['kernel_manifest_document'],entry['dossier_document']
        require(hashlib.sha256(document_bytes(manifest)).hexdigest()==entry['kernel_manifest_sha256'] and
                hashlib.sha256(document_bytes(dossier)).hexdigest()==entry['dossier_sha256'],'qualified document bytes')
        require(manifest['release']==entry['kernel_release'] and manifest['vmlinux_sha256']==entry['vmlinux_sha256'] and
                dossier['kernel_manifest_sha256']==entry['kernel_manifest_sha256'] and
                dossier['loader_sha256']==entry['loader_sha256'] and dossier['objects']==entry['objects'] and
                dossier['tracing_applicable']==entry['tracing_applicable'] and
                dossier['widened_source']['sha256']==entry['widened_source_sha256'] and
                entry['widened_build_dir'] in dossier['widened_source']['provenance'],'qualified entry agrees with its documents')
        require(entry['kernel'] in KERNELS and entry['kernel_release'].startswith(KERNELS[entry['kernel']][0]),'qualified kernel label')
        builds[entry['kernel_release']]=entry
    return table,builds


def qualified_entry(release,builds):
    if release not in builds:
        raise NotQualified(f'running kernel {release} is not a qualified P8 build '
                           f'(tests/pipeline_p8/qualified_builds.json lists {", ".join(sorted(builds))})')
    return builds[release]


def product_source_identity(root,table):
    for name,want in sorted(table['product_sources'].items()):
        path=Path(root)/name
        require(path.is_file() and digest(path)==want,'tree product source differs from the qualified source: '+name)


def staged_identity(config,entry):
    """Staged machine configuration must equal the table entry, file for file."""
    require(config.get('kernel_release')==entry['kernel_release'],'staged config release differs from the qualified entry')
    require(config.get('loader_sha256')==entry['loader_sha256'],'staged loader identity differs from the qualified entry')
    require({k:v.get('sha256') for k,v in config.get('objects',{}).items()}==entry['objects'],'staged object identities differ from the qualified entry')
    require(config.get('lifecycle_sha256')==entry['lifecycle_sha256'],'staged lifecycle identity differs from the qualified entry')
    require(config.get('tracing_applicable')==entry['tracing_applicable'],'staged tracing applicability differs from the qualified entry')
    for key,want in (('kernel_manifest','kernel_manifest_sha256'),('barrier_dossier','dossier_sha256')):
        path=Path(config.get(key) or '/nonexistent')
        require(path.is_file() and digest(path)==entry[want],'staged '+key+' differs from the qualified entry')


def box_live_preflight():
    """Runner preflight: exit 77 only for a release outside the qualified list."""
    try:
        _,builds=qualified_builds()
        entry=qualified_entry(os.uname().release,builds)
    except NotQualified as error:
        print(str(error),flush=True)
        return 77
    except Exception as error:
        print('P8 qualified-build table unusable: '+repr(error),flush=True)
        return 1
    print(f"QUALIFIED_BUILD kernel={entry['kernel']} release={entry['kernel_release']}",flush=True)
    return 0


def identity_controls():
    """Mac/Linux controls for the qualified-build identity checks."""
    table,builds=qualified_builds()
    product_source_identity(ROOT,table)
    entry=builds['6.8.0-151-generic']
    with tempfile.TemporaryDirectory(prefix='p8-identity-') as tmp:
        tmp=Path(tmp)
        # A hand-written, self-consistent staging for 6.8.0-139: the former
        # staged-files-only comparison accepts it; the table refuses it.
        build=tmp/'build'
        build.mkdir()
        (build/'vmlinux.h').write_text('/* hand-written header */\n')
        (build/'pure_capture_loader').write_bytes(b'hand-written loader\n')
        for name,source in (('k22.bpf.c','src/bpf/pure_recorder.bpf.c'),('stretch.h','src/bpf/stretch.h')):
            (build/name).write_bytes((ROOT/source).read_bytes())
        (build/'k22.bpf.o').write_bytes(b'hand-written object\n')
        (tmp/'widened.o').write_bytes(b'hand-written widened object\n')
        release='6.8.0-139-generic'
        manifest=dict(release=release,vmlinux_sha256=digest(build/'vmlinux.h'))
        (tmp/'kernel-manifest.json').write_bytes(document_bytes(manifest))
        objects=dict(unmodified=dict(path=str(build/'k22.bpf.o'),sha256=digest(build/'k22.bpf.o'),historical_label='B'),
                     widened=dict(path=str(tmp/'widened.o'),sha256=digest(tmp/'widened.o'),historical_label='A'))
        dossier=dict(kernel_manifest_sha256=digest(tmp/'kernel-manifest.json'),loader_sha256=digest(build/'pure_capture_loader'),
                     objects={k:v['sha256'] for k,v in objects.items()},tracing_applicable=1)
        (tmp/'p8-dossier.json').write_bytes(document_bytes(dossier))
        config=dict(kernel_release=release,kernel_manifest=str(tmp/'kernel-manifest.json'),barrier_dossier=str(tmp/'p8-dossier.json'),
                    build_dir=str(build),loader_sha256=dossier['loader_sha256'],objects=objects,
                    lifecycle_sha256=entry['lifecycle_sha256'],tracing_applicable=1)
        kernel_build_identity(config,release=release,external=False)
        print('IDENTITY_CONTROL hand-written-6.8.0-139 former_staged_only_check=ACCEPTED',flush=True)
        try:
            qualified_entry(release,builds)
        except NotQualified as error:
            print('IDENTITY_CONTROL hand-written-6.8.0-139 REFUSED '+str(error),flush=True)
        else:
            raise AssertionError('hand-written 6.8.0-139 configuration accepted')
        # The same hand-written files relabelled as the qualified 6.8.0-151.
        config['kernel_release']='6.8.0-151-generic'
        try:
            staged_identity(config,entry)
        except AssertionError as error:
            print('IDENTITY_CONTROL hand-written-as-6.8.0-151 REFUSED '+str(error),flush=True)
        else:
            raise AssertionError('hand-written configuration accepted as a qualified build')
        # The qualified documents themselves pass; one changed byte refuses.
        (tmp/'kernel-manifest.json').write_bytes(document_bytes(entry['kernel_manifest_document']))
        (tmp/'p8-dossier.json').write_bytes(document_bytes(entry['dossier_document']))
        good=dict(config,loader_sha256=entry['loader_sha256'],tracing_applicable=entry['tracing_applicable'],
                  objects={k:dict(objects[k],sha256=v) for k,v in entry['objects'].items()})
        staged_identity(good,entry)
        raw=bytearray((tmp/'p8-dossier.json').read_bytes())
        raw[-2]^=1
        (tmp/'p8-dossier.json').write_bytes(bytes(raw))
        try:
            staged_identity(good,entry)
        except AssertionError as error:
            print('IDENTITY_CONTROL dossier-one-byte REFUSED '+str(error),flush=True)
        else:
            raise AssertionError('one-byte dossier change accepted')
        # A disposable copy of the product sources: identical passes, a
        # one-byte loader edit refuses.
        copy_root=tmp/'tree'
        for name in table['product_sources']:
            (copy_root/name).parent.mkdir(parents=True,exist_ok=True)
            (copy_root/name).write_bytes((ROOT/name).read_bytes())
        product_source_identity(copy_root,table)
        loader=copy_root/'src/pure_capture_loader.c'
        raw=bytearray(loader.read_bytes())
        raw[0]^=1
        loader.write_bytes(bytes(raw))
        try:
            product_source_identity(copy_root,table)
        except AssertionError as error:
            print('IDENTITY_CONTROL loader-one-byte REFUSED '+str(error),flush=True)
        else:
            raise AssertionError('one-byte loader source edit accepted')
    print(f'IDENTITY_CONTROLS PASS qualified_builds={len(builds)} product_sources={len(table["product_sources"])} refused=4',flush=True)


def live_stage_inputs(config,life):
    """Every staged file box_live, L's identities() or L's postflight reads.

    stage_live.py writes all of them. object-ids is L's postflight BPF-ID
    probe (run.py Harness.postflight/cleanup_objects); without it the
    postflight records new_objects UNKNOWN and the run ends PARTIAL after a
    full capture, so its absence must refuse before the capture instead.
    """
    build,source,lifecycle=Path(config['build_dir']),Path(config['source_dir']),Path(config['lifecycle_dir'])
    qualification=Path(config['qualification_file'])
    paths=[Path(config['kernel_manifest']),Path(config['barrier_dossier']),qualification,
           *(build/n for n in ('pure_capture_loader','vmlinux.h','k22.bpf.c','stretch.h','k22.bpf.o')),
           Path(config['objects']['unmodified']['path']),
           *(lifecycle/n for n in sorted(config['lifecycle_sha256'])),
           *(source/n for n in sorted(life.EXPECTED_SOURCES)),
           source/'object-ids']
    if qualification.is_file():
        paths.append(Path(json.loads(qualification.read_text())['table_path']))
    return list(dict.fromkeys(paths))


def require_live_stage(config,life):
    missing=[str(p) for p in live_stage_inputs(config,life) if not p.is_file()]
    require(not missing,'incomplete P8 stage, refused before capture; missing: '+', '.join(missing)+
            '; stage it with tests/pipeline_p8/stage_live.py')
    helper=Path(config['source_dir'])/'object-ids'
    require(os.access(helper,os.X_OK),'incomplete P8 stage, refused before capture; not executable: '+str(helper))


def live_stage_controls():
    """Mac/Linux controls: box_live refuses an incomplete stage before capture.

    A self-consistent hand-written stage drives box_live with the platform,
    lock and identity checks stubbed (identity_controls covers those) and the
    evidence directory's creation, the first step of the capture, replaced
    by a sentinel. The complete stage reaches the sentinel; a stage without
    the postflight's object-ids helper (live run 1, 31c1f7bb) must be refused
    before it, naming the path, as must one without any other listed input.
    """
    import contextlib
    import io
    from unittest import mock

    class CaptureReached(Exception):
        pass

    _,builds=qualified_builds()
    entry=builds['6.8.0-151-generic']
    life=argparse.Namespace(EXPECTED_SOURCES={'k22.c':'','k22c.c':'','object-ids.c':''})
    with tempfile.TemporaryDirectory(prefix='p8-stage-') as tmp:
        tmp=Path(tmp)
        stage,build,source,lifecycle=tmp/'srv',tmp/'srv/build',tmp/'srv/j25',tmp/'srv/L'
        for directory in (build,source,lifecycle,tmp/'srv/tables',tmp/'evidence'):
            directory.mkdir(parents=True)
        for path in [build/n for n in ('pure_capture_loader','vmlinux.h','k22.bpf.c','stretch.h','k22.bpf.o')]+\
                    [source/n for n in life.EXPECTED_SOURCES]+[lifecycle/n for n in entry['lifecycle_sha256']]:
            path.write_text('hand-written '+path.name+'\n')
        helper=source/'object-ids'
        helper.write_text('#!/bin/sh\n')
        helper.chmod(0o755)
        table=tmp/'srv/tables/site.table'
        table.write_text('PGWT_TABLE 1 hand-written\n')
        dump(stage/'pg-table-qualification.json',dict(table_path=str(table)))
        manifest=stage/'kernel-manifest.json'
        manifest.write_text('{}\n')
        objects=dict(unmodified=dict(path=str(build/'k22.bpf.o'),sha256=digest(build/'k22.bpf.o'),historical_label='B'),
                     widened=dict(path=str(stage/'widened/k22d.bpf.o'),sha256='0'*64,historical_label='A'))
        dump(stage/'p8-dossier.json',dict(loader_sha256=digest(build/'pure_capture_loader'),kernel_manifest_sha256=digest(manifest),
                                          objects={k:v['sha256'] for k,v in objects.items()}))
        config=dict(source_dir=str(source),build_dir=str(build),lifecycle_dir=str(lifecycle),
                    lifecycle_sha256=entry['lifecycle_sha256'],kernel_manifest=str(manifest),
                    barrier_dossier=str(stage/'p8-dossier.json'),loader_sha256=digest(build/'pure_capture_loader'),
                    objects=objects,qualification_file=str(stage/'pg-table-qualification.json'),tracing_applicable=1)
        config_path=stage/'machine.json'
        dump(config_path,config)

        def attempt():
            args=argparse.Namespace(machine_config=config_path,pid=None,origin=time.monotonic())
            with mock.patch.object(sys,'platform','linux'),mock.patch.object(os,'geteuid',return_value=0),\
                 mock.patch.dict(os.environ,PGWT_P8_LIVE_EVIDENCE_ROOT=str(tmp/'evidence')),\
                 mock.patch.dict(globals(),machine_lock_holder=lambda:(1,9,'control'),
                                 qualified_entry=lambda release,table:entry,
                                 staged_identity=lambda config,entry:None,
                                 kernel_build_identity=lambda config:None,
                                 load_lifecycle=lambda config:life),\
                 mock.patch.object(tempfile,'mkdtemp',side_effect=CaptureReached),\
                 contextlib.redirect_stdout(io.StringIO()):
                try:
                    box_live(args)
                except CaptureReached:
                    return 'CAPTURE'
                except (AssertionError,OSError) as error:
                    return str(error)
            raise AssertionError('box_live returned without reaching capture setup')

        require(attempt()=='CAPTURE','complete hand-written stage did not reach capture setup')
        # Live run 1: object-ids was never built and was first noticed at postflight.
        helper.rename(tmp/'held')
        outcome=attempt()
        require(outcome!='CAPTURE','stage without '+str(helper)+' reached capture setup; only the postflight would notice')
        require(str(helper) in outcome,'stage without object-ids refused without naming '+str(helper)+': '+outcome)
        print('LIVE_STAGE_CONTROL missing-object-ids REFUSED '+outcome,flush=True)
        (tmp/'held').rename(helper)
        helper.chmod(0o644)
        outcome=attempt()
        require(outcome!='CAPTURE' and str(helper) in outcome,'non-executable object-ids accepted: '+outcome)
        helper.chmod(0o755)
        inputs=live_stage_inputs(config,life)
        require({helper,table,lifecycle/'run.py',source/'object-ids.c',build/'k22.bpf.o'}<=set(inputs),'live stage input list incomplete')
        for path in inputs:
            path.rename(tmp/'held')
            outcome=attempt()
            (tmp/'held').rename(path)
            require(outcome!='CAPTURE' and str(path) in outcome,'stage without '+str(path)+' not refused by name: '+outcome)
        require(attempt()=='CAPTURE','restored stage did not reach capture setup')
    print(f'LIVE_STAGE_CONTROLS PASS complete=CAPTURE missing_inputs={len(inputs)} refused={len(inputs)} non_executable_helper=REFUSED',flush=True)


def box_live(args):
    """Small live test under box-check's machine lock, on its PG17 server.

    Reuse B1's server/connection checks and L's process registry/postflight;
    never stop or claim ownership of box-check's PostgreSQL cluster.
    """
    require(sys.platform.startswith('linux') and os.geteuid()==0,'Linux/root required')
    pid_,fd_,comm_=machine_lock_holder()
    print(f'BOX_LIVE_LOCK held_by_ancestor pid={pid_} comm={comm_} fd={fd_} lock={MACHINE_LOCK} fresh_flock=REFUSED',flush=True)
    table,builds=qualified_builds()
    release=os.uname().release
    try:
        entry=qualified_entry(release,builds)
    except NotQualified as error:
        raise AssertionError(str(error)+'; only the runner preflight may exclude it') from None
    product_source_identity(ROOT,table)
    config_path=args.machine_config or Path(os.environ.get('PGWT_P8_MACHINE_CONFIG',''))
    require(config_path.is_file(),f'staged machine config {config_path} missing on qualified build {release}; '
            'stage it with tests/pipeline_p8/stage_live.py')
    config=json.loads(config_path.read_text())
    staged_identity(config,entry)
    kernel_build_identity(config)
    print(f"BOX_LIVE_IDENTITY kernel={entry['kernel']} release={release} staged=QUALIFIED sources=QUALIFIED",flush=True)
    require(digest(Path(config['build_dir'])/'pure_capture_loader')==config['loader_sha256'],'loader artifact')
    obj=config['objects']['unmodified']
    require(digest(obj['path'])==obj['sha256'],'frozen object identity')
    dossier=json.loads(Path(config['barrier_dossier']).read_text())
    require(dossier['loader_sha256']==config['loader_sha256'] and dossier['objects']['unmodified']==obj['sha256'] and
            dossier['kernel_manifest_sha256']==digest(config['kernel_manifest']),'approved exact qualification identities')
    life=load_lifecycle(config)
    # Fail closed before the capture: every file the run or L's postflight reads.
    require_live_stage(config,life)
    parent=safe_external(os.environ.get('PGWT_P8_LIVE_EVIDENCE_ROOT','/tmp'))
    evidence=Path(tempfile.mkdtemp(prefix='pgwt-p8-live-',dir=parent))
    preflight=evidence/'preflight'
    preflight.mkdir()
    subprocess.directory=preflight
    sys.path.insert(0,str(ROOT/'tests'))
    spec=importlib.util.spec_from_file_location('p8_b1_live',ROOT/'tests/test_pure_recorder_live.py')
    b1=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b1)
    b1.subprocess=subprocess
    server=b1.supported_server(args.pid)
    env,pgbench=b1.connection(server)
    require(server[1].parent.resolve()==Path(config['pg_bin_dir']).resolve(),'box server binary differs from qualified binary')
    owned_config=dict(config,data_dir=str(evidence/'unowned-cluster-placeholder'))
    h=life.Harness(argparse.Namespace(source_dir=Path(config['source_dir']),evidence_dir=evidence),owned_config)
    h.origin=args.origin
    h.deadline=args.origin+reference_budget.BOX_LIVE_BUDGET
    h.reserve=False
    h.current=dict(name='box-live')
    h.directory=evidence/'box-live'
    h.directory.mkdir()
    children.attach(life,h,subprocess)
    h.identities()
    dump(evidence/'preflight.json',h.bpf_snapshot())
    script=h.directory/'workload.sql'
    script.write_text('SELECT pg_sleep(0.005);\n')
    env={k:v for k,v in env.items() if not k.startswith('PGWT_CP_')}
    env.update(K16G_TEST='1',K16_CAPACITY='2048',K16_READER='1',K16_THREADS='2',K15_POLL_US='1000',
               K15_RING_BYTES='33554432',K16G_OBJECT=str(Path(obj['path']).resolve()),
               PGWT_CP_KERNEL_MANIFEST=str(Path(config['kernel_manifest']).resolve()),
               PGWT_CP_QUALIFICATION=str(Path(config['barrier_dossier']).resolve()),
               PGWT_CP_TRACING_APPLICABLE=str(config['tracing_applicable']),PGWT_CP_INTERVAL_MS='100')
    raw=h.directory/'capture.container'
    pid,binary,table,load,mwei=server
    loader=Path(config['build_dir'])/'pure_capture_loader'
    command=['nice','-n','-10',str(loader),'32',str(pid),str(binary),str(table),f'{load:x}',f'{mwei:x}',str(raw)]
    processes=[]
    started=time.monotonic_ns()
    failed=None
    ref=cases.oracle()
    try:
        with (h.directory/'recorder.log').open('w') as log,(h.directory/'pgbench.log').open('w') as worklog:
            rec=subprocess.Popen(command,cwd=config['build_dir'],env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            processes.append(rec)
            life.record_process(h.directory,rec.pid,'recorder')
            deadline=time.monotonic()+120
            while 'gate=open' not in (h.directory/'recorder.log').read_text():
                require(rec.poll() is None and time.monotonic()<deadline,'live attachment')
                h.guard()
                time.sleep(.05)
            while 'F7 R1 threads=2 policy=SCHED_OTHER' not in (h.directory/'recorder.log').read_text():
                require(rec.poll() is None and time.monotonic()<deadline,'live reader startup')
                h.guard()
                time.sleep(.01)
            table_mode=int(table.read_text().splitlines()[0].split()[6])
            validate_loader_configuration((h.directory/'recorder.log').read_text(),32|table_mode,100,True)
            verify_reader_policy(rec.pid)
            work=subprocess.Popen([str(pgbench),'-n','-c','8','-j','8','-T','12','-f',str(script)],env=env,
                                  stdout=worklog,stderr=subprocess.STDOUT,start_new_session=True)
            processes.append(work)
            life.record_process(h.directory,work.pid,'pgbench')
            deadline=time.monotonic()+reference_budget.BOX_LIVE_SECONDS
            while time.monotonic()<deadline:
                require(rec.poll() is None and work.poll() is None,'live child exited')
                verify_reader_policy(rec.pid)
                h.guard()
                time.sleep(.05)
            stop_owned(rec)
            require(rec.returncode==0,'live loader exit')
        validate_audit_owner((h.directory/'recorder.log').read_text(),rec.pid)
        summary=score(raw,ref)
        require(summary['checkpoints']>=reference_budget.BOX_LIVE_FLOOR,'live checkpoint count')
        receipts=validate_receipts(summary,(h.directory/'recorder.log').read_text(),True)
        checked=confirm_receipts(raw,(h.directory/'recorder.log').read_text(),ref,deadline=h.deadline)
        print(receipt_line(os.uname().release,'box-live',receipts,checked['validator'],checked['reference']),flush=True)
        print('RECEIPT_WORK '+cases.canonical(dict(run='box-live',**checked)),flush=True)
        descriptor_identity(summary.pop('descriptor'),dict(recorder=obj['sha256'],loader=config['loader_sha256'],postgres=digest(binary),
                            sites=digest(table),kernel=digest(config['kernel_manifest']),qualification=digest(config['barrier_dossier'])),
                            Path('/proc/sys/kernel/random/boot_id').read_text().strip())
        dump(h.directory/'result.json',dict(summary,receipts=receipts,receipt_validation=checked))
    except BaseException as error:
        failed=error
    finally:
        for process in reversed(processes):
            try:
                stop_owned(process)
            except BaseException as error:
                failed=failed or error
        try:
            h.kernel_guard(started)
            h.postflight()
        except BaseException as error:
            failed=failed or error
    print('LIVE_EVIDENCE '+str(evidence),flush=True)
    if failed:
        raise failed
    machine_lock_holder()
    print('PASS: test_pipeline_p8_live',flush=True)
    return 0


def kernel_build_identity(config,*,release=None,external=True):
    release=release or os.uname().release
    manifest=json.loads(Path(config['kernel_manifest']).read_text())
    dossier=json.loads(Path(config['barrier_dossier']).read_text())
    build=safe_external(config['build_dir']) if external else Path(config['build_dir'])
    require(manifest['release']==release==config['kernel_release'],'actual kernel manifest identity')
    require(digest(build/'vmlinux.h')==manifest['vmlinux_sha256'],'qualified vmlinux header identity')
    require(digest(build/'pure_capture_loader')==config['loader_sha256']==dossier['loader_sha256'],'approved loader identity')
    require(digest(build/'k22.bpf.c')=='9593516deda457403b3feec5ab8c732056252da884225ddf91a268e36bce4d10','frozen producer source')
    require(digest(build/'stretch.h')=='d658fd4721c1eef0ad983cc25245336028a27c5df4978018a3789061d5ae7ac6','frozen stretch source')
    require(config['objects']['unmodified']['sha256']==digest(build/'k22.bpf.o'),'unmodified arm is not the frozen build')
    require(config['objects']['unmodified']['sha256']!=config['objects']['widened']['sha256'],'widened control is identical to unmodified object')
    require(dossier['kernel_manifest_sha256']==digest(config['kernel_manifest']) and
            dossier['objects']=={k:v['sha256'] for k,v in config['objects'].items()},'approved kernel/object dossier identity')
    return manifest,dossier


def linux_run(args):
    require(sys.platform.startswith('linux') and os.geteuid()==0,'Linux root qualification required')
    config=json.loads(args.machine_config.read_text())
    for key in ('source_dir','build_dir','data_dir','socket_dir','lifecycle_dir','kernel_manifest','barrier_dossier'):
        safe_external(config[key])
    evidence=safe_external(args.evidence_dir)
    require(not evidence.exists(),'evidence directory exists; failed runs are retained, never retried into PASS')
    require(config['lock_file']=='/tmp/pgwt-box-check.lock','ordinary machine-wide check lock required')
    release=os.uname().release
    require(release.startswith(KERNELS[args.kernel][0]),'wrong actual kernel: '+release)
    require(config['kernel_release']==release,'kernel manifest release assertion')
    require(config['tracing_applicable'] in (0,1),'qualified tracing applicability')
    require(set(config['objects'])=={'widened','unmodified'} and
            {x['historical_label'] for x in config['objects'].values()}=={'A','B'},'identified historical object matrix')
    manifest,dossier=kernel_build_identity(config)
    require(manifest['release']==release and dossier['kernel_manifest_sha256']==digest(config['kernel_manifest']) and
            dossier['tracing_applicable']==config['tracing_applicable'],'approved kernel/dossier identity')
    require(dossier['loader_sha256']==config['loader_sha256'] and
            dossier['objects']=={k:v['sha256'] for k,v in config['objects'].items()},'approved exact loader/object identities')
    life=load_lifecycle(config)
    import fcntl
    lock=open(config['lock_file'],'a+')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    evidence.mkdir(parents=True)
    namespace=argparse.Namespace(source_dir=Path(config['source_dir']),evidence_dir=evidence)
    h=life.Harness(namespace,config)
    h.p8_kernel=args.kernel
    h.origin=args.origin
    h.deadline=args.origin+args.budget_seconds
    h.reserve=False
    h.current=dict(name='preflight')
    h.directory=evidence/'preflight'
    h.directory.mkdir()
    children.attach(life,h,subprocess)
    rows=[]
    failed=None
    ref=cases.oracle()
    try:
        h.guard()
        h.identities()
        dump(evidence/'preflight.json',h.bpf_snapshot())
        dump(evidence/'provenance.json',dict(kernel_release=release,config=config,
             kernel_manifest_sha256=digest(config['kernel_manifest']),dossier_sha256=digest(config['barrier_dossier']),
             lifecycle_sha256=config['lifecycle_sha256'],loader_pid_filter='coverage.sync_owner set by action 4',
             python=sys.version,clock_origin=args.origin))
        h.setup()
        for step in plan():
            h.guard()
            if step['kind']=='audit':
                finish_small_streams(h,rows,ref)
            rows.append(capture(h,life,step,config,ref))
        receipts=sum(r['receipts'] for r in rows)
        validated=sum(r['receipt_validation']['validator'] for r in rows)
        reference=sum(r['receipt_validation']['reference'] for r in rows)
        require(receipts>0 and receipts==validated and reference>0,'kernel receipt validation not exercised')
        print(receipt_line(args.kernel,'ALL',receipts,validated,reference)+f' runs={len(rows)}',flush=True)
        for line in matrix_verdict(rows)+cost_lines(rows,args.kernel):
            print(line,flush=True)
    except BaseException as error:
        failed=error
        dump(evidence/'matrix-result.json',dict(rows=rows,verdict='PARTIAL',error=repr(error)))
    finally:
        h.current=dict(name='postflight')
        h.directory=evidence/'postflight'
        h.directory.mkdir(exist_ok=True)
        try:
            h.postflight()
        except BaseException as error:
            failed=failed or error
        fcntl.flock(lock,fcntl.LOCK_UN)
        lock.close()
    if failed:
        dump(evidence/'matrix-result.json',dict(rows=rows,verdict='PARTIAL',error=repr(failed)))
        raise failed
    # Cleanup is part of qualification: a postflight failure or exhausted
    # cleanup budget must never leave a successful matrix artifact behind.
    dump(evidence/'matrix-result.json',dict(rows=rows,verdict='PASS'))
    print('BOX_CHECK_REQUIRED '+shlex.join(['make','box-check','OS='+KERNELS[args.kernel][1],'PG=17'])+'; P8 live invocation must be registered and passed',flush=True)
    return 0


def main():
    start=time.monotonic()
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--self-test',action='store_true')
    parser.add_argument('--signal-probe',type=Path,help=argparse.SUPPRESS)
    parser.add_argument('--matrix',choices=('checkpoint-v1',))
    parser.add_argument('--box-live',action='store_true')
    parser.add_argument('--box-live-preflight',action='store_true',
                        help='runner preflight: exit 77 when the running kernel is not a qualified build')
    parser.add_argument('--pid',type=int)
    parser.add_argument('--kernel',choices=tuple(KERNELS))
    parser.add_argument('--machine-config',type=Path)
    parser.add_argument('--evidence-dir',type=Path)
    parser.add_argument('--budget-seconds',type=int,default=28800)
    args=parser.parse_args()
    args.origin=start
    if args.box_live_preflight:
        # Its output is the runner's exclusion reason: no TIMING line.
        return box_live_preflight()
    try:
        def cancel(sig,frame):
            raise KeyboardInterrupt('signal '+str(sig))
        inherited=child_launch.state() if args.signal_probe else None
        child_launch.normalize_self(cancel)
        signal.signal(signal.SIGHUP,cancel)
        if args.signal_probe:
            return signal_regression.probe(args.signal_probe,subprocess,stop_owned,inherited)
        if args.self_test:
            self_test()
            return 0
        if args.box_live:
            return box_live(args)
        require(args.matrix and args.kernel and args.machine_config and args.evidence_dir,'matrix/kernel/config/evidence required')
        require(args.budget_seconds>0,'positive budget required')
        return linux_run(args)
    except (Exception,KeyboardInterrupt) as error:
        print('PARTIAL '+repr(error),file=sys.stderr,flush=True)
        return 1
    finally:
        print(f'TIMING elapsed_seconds={time.monotonic()-start:.3f} load_average={os.getloadavg()}',flush=True)


if __name__=='__main__':
    sys.exit(main())
