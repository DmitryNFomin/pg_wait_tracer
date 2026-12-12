"""Frozen-reader equivalence and supervised receipt worker protocol."""
import json
import os
from pathlib import Path
import random
import resource
import types
import sys
import time

import cases
import receipt_validator as validator
import reference_budget
import receipt_witnesses

# Fixed before qualification, from the retained reference measurements: receipt
# 4 costs 14-16 s, receipt 8 costs 62-64 s, receipt 16 costs 249-259 s.
REFERENCE_K=4
CLEAN_KEYS=('checkpoint','offset','end','W')


class EquivalenceError(AssertionError):
    pass


def clean_tuple(answer):
    c=answer['last_clean']
    return None if c is None else tuple(c[k] for k in CLEAN_KEYS)


def equivalent(raw,ends,ref,implementation=validator.validate,expected=None):
    got,counts=implementation(raw,ends,ref,deadline=time.monotonic()+120)
    if len(got)!=len(ends):
        raise EquivalenceError('validator-equivalence omitted prefix answers')
    expected=expected if expected is not None else [clean_tuple(ref.read_bytes(raw[:end])) for end in ends]
    if len(expected)!=len(ends):
        raise AssertionError('incomplete frozen-reference prefix corpus')
    for end,actual,wanted in zip(ends,got,expected):
        if actual!=wanted:
            raise EquivalenceError(f'validator-equivalence prefix={end} got={actual} reference={wanted}')
    return counts


def adversaries(ref):
    rng=random.Random(202612038)
    def data(rows):
        return dict(type='DATA',records=rows)
    def point(ts,seq,pid=7,kind=32):
        return dict(kind=kind,ts=ts,end=ts,seq=seq,pid=pid,flags=24 if seq==1 else 16)
    for i in range(256):
        # Out-of-order physical records, sequence holes/repairs, duplicate exits,
        # reused PIDs, selected versus excluded spans, terminals and address gaps.
        rows=[point(rng.randrange(1,80),rng.randrange(1,5),rng.randrange(7,10)) for _ in range(rng.randrange(0,7))]
        if i%4==0:
            rows=[point(3,1),point(5,2,kind=50),point(6,1),point(8,2,kind=50)]
        if i%7==0:
            rows.append(dict(kind=68,ts=2,end=90,pid=7,seq=1,flags=24,val=1))
        blocks=[data(rows)] if rows else []
        blocks += [dict(type='CLEAN',W=10),data([point(rng.choice((9,10,11,50)),1,pid=11)]),dict(type='CLEAN',W=60)]
        if i%5==0:
            blocks.insert(1,data([dict(kind=71,val=4,flags=17,text='nice=-10;optin=1')]))
        if i%6==0:
            blocks.append(data([dict(kind=78,ts=100,end=100,pre1=100,flags=16)]))
        yield ref.fixture_bytes(dict(id=f'adversary-{i}',description='generated independent wire history',blocks=blocks))

    # Positive histories cross several valid checkpoints before compaction,
    # with physical reordering, pid reuse and spans deferred by strict W.
    for mode in range(128):
        blocks=[]
        seq=0
        stamp=1
        for checkpoint in range(5):
            rows=[]
            for i in range(1+mode%7):
                seq+=1
                stamp+=2
                rows.append(dict(kind=32,ts=stamp,end=stamp,pid=7,seq=seq,flags=24 if seq==1 else 16))
            if mode%3==0:
                seq+=1
                stamp+=2
                rows.append(dict(kind=50,ts=stamp,end=stamp,pid=7,seq=seq,flags=16))
                seq=0
            if mode%5==0:
                rows.reverse()
            blocks += [data(rows),dict(type='CLEAN',W=stamp+1)]
        yield ref.fixture_bytes(dict(id=f'compacted-{mode}',description='valid histories across candidates',blocks=blocks))
    for closed in (False,True):
        rows=[point(1,1)]
        if closed:
            rows.append(point(5,2,kind=50))
        rows.append(dict(kind=20,ts=2,end=30,pid=7,seq=3 if closed else 2,flags=16,val=1))
        yield ref.fixture_bytes(dict(id='deferred-span',description='deferred span across a valid candidate',blocks=[
            data(rows),dict(type='CLEAN',W=10),dict(type='CLEAN',W=40)]))


def self_test(ref):
    frozen=malformed=prefixes=histories=0
    small=[]
    corpus=[]
    def check(name,raw,ends):
        expected=[clean_tuple(ref.read_bytes(raw[:end])) for end in ends]
        equivalent(raw,ends,ref,expected=expected)
        corpus.append((name,raw,ends,expected))
    witnesses=list(receipt_witnesses.corpus(ref))
    witness_prefixes=0
    for name,raw in witnesses:
        if raw is None:
            print('VALIDATOR_REVIEWER_FIXTURE counter_discontinuity_vs_last MALFORMED expected=CAUGHT replacement=counter_history')
            continue
        ends=list(range(len(raw)+1))
        check(name,raw,ends)
        witness_prefixes+=len(ends)
        if name=='exact_open_lifetime':
            expected=clean_tuple(ref.read_bytes(raw))
            if expected!=(1,830,1226,20):
                raise AssertionError('M1 reproduction changed')
            print('VALIDATOR_M1 PASS exact_open_lifetime reference=(1,830,1226,20)')
    for path in sorted((cases.REF.parent/'scenarios').glob('*.json')):
        _,raw,answer=ref.read_scenario(path)
        if raw is None:
            # A malformed fixture emits no bytes. Its initial last_clean is
            # exactly the empty-byte answer; keep it in frozen coverage.
            empty,_=validator.validate(b'',[0],ref,deadline=time.monotonic()+1)
            if empty!=[clean_tuple(answer)]:
                raise AssertionError('malformed fixture supplied a certificate')
            frozen+=1
            malformed+=1
            continue
        check(path.stem,raw,[len(raw)])
        frozen+=1
        if len(small)<12 and len(raw)<4096:
            small.append(raw)
    for raw in small:
        ends=list(range(len(raw)+1))
        check('frozen-byte-prefixes',raw,ends)
        prefixes+=len(ends)
    for c in cases.fixed(ref)+list(cases.generated(ref,202612038,256)):
        raw=cases.expected(c,ref)
        check(c['name'],raw,list(range(0,len(raw)+1,37))+[len(raw)])
        histories+=1
    for raw in adversaries(ref):
        check('adversary',raw,list(range(0,len(raw)+1,71))+[len(raw)])
        histories+=1
    # Deliberately disable selected-prefix validation. The gate must reject the
    # existing receipt control for the intended oracle mismatch.
    raw=cases.expected(next(c for c in cases.fixed(ref) if c['name']=='prefix-gap'),ref)
    original=validator.Stream.valid
    try:
        validator.Stream.valid=lambda self,w: True
        try:
            equivalent(raw,[len(raw)],ref)
        except AssertionError as error:
            if not str(error).startswith('validator-equivalence'):
                raise
            print('VALIDATOR_BYPASS CAUGHT validator-equivalence selected-prefix')
        else:
            raise AssertionError('validator bypass survived')
    finally:
        validator.Stream.valid=original
    try:
        validator.validate(raw,[len(raw)],ref,deadline=time.monotonic()-1)
    except validator.Incomplete as error:
        if 'deadline exhausted' not in str(error):
            raise
        print('VALIDATOR_DEADLINE INCOMPLETE exhausted=CAUGHT')
    else:
        raise AssertionError('exhausted validator budget passed')
    _,visits=validator.validate(raw,[len(raw)],ref,deadline=time.monotonic()+1)
    try:
        validator.validate(raw,[len(raw)],ref,deadline=time.monotonic()+1,limit=sum(visits.values())-1)
    except validator.Incomplete as error:
        if 'work-bound exhausted' not in str(error):
            raise
        print('VALIDATOR_WORK_BOUND INCOMPLETE exhausted=CAUGHT')
    else:
        raise AssertionError('exhausted visit bound passed')
    bound_controls(ref)
    import validator_mutants
    validator_mutants.gate(ref,corpus,equivalent,EquivalenceError)
    print(f'VALIDATOR_EQUIVALENCE frozen={frozen} malformed_no_bytes={malformed} small_streams={len(small)} byte_prefixes={prefixes} adversarial_histories={histories} reviewer_witnesses=20 malformed_reviewer=1 rule_witnesses={len(witnesses)-21} witness_byte_prefixes={witness_prefixes} differences=0 reference_k={REFERENCE_K}')


def bound_controls(ref):
    # Mid-size, valid history: future observations remain pending through many
    # CLEANs. A repeated pending scan reaches the same real CLEAN acceptance
    # path as the baseline, and must fail its computed work invariant.
    n,q=8192,1200
    rows=[dict(kind=32,ts=10000+i,end=10000+i,pid=7,seq=i+1,
               flags=24 if i==0 else 16) for i in range(n)]
    raw=ref.fixture_bytes(dict(id='work-bound-pending',description='deferred pending queue',blocks=[
        dict(type='DATA',records=rows),*[dict(type='CLEAN',W=i+1) for i in range(q)]]))
    ends=[len(raw)]
    baseline,counts=validator.validate(raw,ends,ref,deadline=time.monotonic()+120)
    bound=validator.work_bound(len(raw),len(ends))
    visits=sum(counts.values())
    if baseline[0] is None or baseline[0][0]!=q or visits>bound:
        raise AssertionError('linear work-bound fixture did not qualify')
    source=Path(validator.__file__).read_text()
    old='    def valid(self,w):\n        batches={}'
    new='    def valid(self,w):\n        global rescan_reaches\n        rescan_reaches+=1\n        for bucket in self.pending.buckets:\n            for item in bucket:\n                self.work.tick()\n        batches={}'
    if source.count(old)!=1:
        raise AssertionError('INVALID superlinear edit')
    mutant=types.ModuleType('superlinear_validator')
    mutant.__file__=validator.__file__
    mutant.rescan_reaches=0
    exec(compile(source.replace(old,new),mutant.__file__,'exec'),vars(mutant))
    try:
        mutant.validate(raw,ends,ref,deadline=time.monotonic()+120)
    except mutant.Incomplete as error:
        if not mutant.rescan_reaches or 'work-bound exhausted' not in str(error):
            raise AssertionError('INVALID superlinear control '+str(error)) from error
        print(f'VALIDATOR_SUPERLINEAR KILLED records={n} checkpoints={q} bytes={len(raw)} baseline_visits={visits} L={bound} reaches={mutant.rescan_reaches} '+str(error))
    else:
        raise AssertionError('superlinear validator survived size-derived bound')
    for ends in ([-1],[len(raw)+1],[1,0],[False]):
        try:
            validator.validate(raw,ends,ref,deadline=time.monotonic()+1)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid prefix range accepted')
    # Exercise the actual observation memory guard, independently of work/time.
    stream=validator.Stream(ref,validator.Work(time.monotonic()+1,bound,pending_limit=0))
    try:
        stream.add(ref.S.WIRE.unpack(raw[int.from_bytes(raw[12:16],'little')+40:int.from_bytes(raw[12:16],'little')+104]))
    except validator.Incomplete as error:
        if 'memory exhausted' not in str(error):
            raise
        print('VALIDATOR_MEMORY INCOMPLETE exhausted=CAUGHT')
    else:
        raise AssertionError('memory guard survived')
    print(f'VALIDATOR_SIZE_BOUND PASS B={len(raw)} N={len(raw)//64} Q=1 visits={visits} L={bound} prefix_ranges=4')


def worker(request):
    # Bound the frozen reader's caches as well as our own incremental state.
    # This applies only to the supervised worker, never the recorder or host.
    if sys.platform.startswith('linux'):
        soft,hard=resource.getrlimit(resource.RLIMIT_AS)
        ceiling=4*1024**3
        finite=[v for v in (soft,hard,ceiling) if v!=resource.RLIM_INFINITY]
        resource.setrlimit(resource.RLIMIT_AS,(min(finite),hard))
    ref=cases.oracle()
    path=Path(request['path'])
    receipts=[tuple(r) for r in request['receipts']]
    deadline=request['deadline']
    size=path.stat().st_size
    if any(not 0<B<E<=size for _,B,E,W in receipts):
        raise AssertionError('receipt prefix range')
    if any(a[0]>=b[0] or a[2]>=b[2] for a,b in zip(receipts,receipts[1:])):
        raise AssertionError('receipt ordering')
    if request.get('small'):
        reference_budget.calls(receipts,size,len(receipts),request['reference_coefficient'])
    start=time.monotonic()
    with path.open('rb') as source:
        actual,counts=validator.validate(source,[r[2] for r in receipts],ref,deadline=deadline)
    if actual!=receipts:
        raise AssertionError('receipt-reader-confirmation: checkpoint is not last_clean at receipt E')
    validator_elapsed=time.monotonic()-start
    validator_memory=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024)
    validated=len(actual)
    reference=0
    samples=[]
    k=len(receipts) if request.get('small') else min(REFERENCE_K,len(receipts))
    with path.open('rb') as source:
        for receipt in receipts[:k]:
            if time.monotonic()>=deadline:
                raise validator.Incomplete('INCOMPLETE reference deadline exhausted')
            projected=request.get('reference_coefficient',0)*receipt[0]*receipt[2]
            if projected>deadline-time.monotonic():
                raise validator.Incomplete('INCOMPLETE projected reference call exceeds remaining budget')
            source.seek(0)
            call_start=time.monotonic()
            if clean_tuple(ref.read_bytes(source.read(receipt[2])))!=receipt:
                raise AssertionError('receipt-reader-confirmation: frozen reference disagrees')
            samples.append(dict(ordinal=receipt[0],bytes=receipt[2],seconds=time.monotonic()-call_start,
                                load_average=os.getloadavg()))
            reference+=1
    if request.get('small'):
        projected=request['reference_coefficient']*len(receipts)*size
        if projected>deadline-time.monotonic():
            raise validator.Incomplete('INCOMPLETE projected final reference call exceeds remaining budget')
        answer=ref.read_bytes(path.read_bytes())
        if not (answer['prefix']['stop']=='EOF' and answer['disposition']=='FINAL_EVIDENCE_PRESENT' and
                answer['stream']==dict(status='VALID',reason=None) and answer['certificate']['status']=='CHECKED'):
            raise AssertionError('independent small-stream validation')
    return dict(receipts=len(receipts),validator=validated,reference=reference,reference_k=REFERENCE_K,reference_samples=samples,**counts,
                work_bound=validator.work_bound(size,len(receipts)),validator_memory_peak_bytes=validator_memory,
                memory_peak_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024),
                validator_elapsed_seconds=validator_elapsed,reference_elapsed_seconds=time.monotonic()-start-validator_elapsed,
                elapsed_seconds=time.monotonic()-start,load_average=os.getloadavg())


if __name__=='__main__':
    try:
        print(json.dumps(worker(json.load(sys.stdin))))
    except MemoryError:
        print(json.dumps(dict(error='Incomplete',message='INCOMPLETE receipt worker memory exhausted')))
        sys.exit(1)
    except Exception as error:
        print(json.dumps(dict(error=type(error).__name__,message=str(error))))
        sys.exit(1)
