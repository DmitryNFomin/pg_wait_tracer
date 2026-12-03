"""Independent, bounded receipt certificates; never loads product code.

The frozen reference supplies only wire/schema/evidence primitives and its local
S grammar (compiled once without the whole-stream loops). Capture bytes enter
in one forward pass; fixed-width queues bound record/state work. Lifetimes compact after a
valid CLEAN: later observations cannot split them without a late-record fault.
No candidate rewalks an accumulated stream. The DATA suffix minimum makes strict
lateness independent of the number of earlier checkpoint candidates.
"""
import ast
import bisect
import io
import os
from pathlib import Path
import struct
import time
import zlib


class Incomplete(RuntimeError):
    pass


def work_bound(container_bytes, queries):
    """Pre-scan bound; B//64 conservatively bounds all DATA records.

    See README round 6 for the counted-operation derivation. No scan-derived
    observation or elapsed measurement chooses the allowance.
    """
    return 2*container_bytes+256*(container_bytes//64)+128*queries+2**20+1024


def input_extent(source):
    if not hasattr(source,'read'):
        return len(source)
    # Preserve the caller's position. No container bytes are read to size it.
    try:
        return os.fstat(source.fileno()).st_size
    except (AttributeError,io.UnsupportedOperation):
        at=source.tell()
        size=source.seek(0,io.SEEK_END)
        source.seek(at)
        return size


class Work:
    def __init__(self, deadline, limit, pending_limit=1_000_000):
        self.deadline, self.limit, self.pending_limit = deadline, limit, pending_limit
        self.bytes = self.records = self.states = 0

    def tick(self, name='states', n=1):
        setattr(self, name, getattr(self, name)+n)
        visits=self.bytes+self.records+self.states
        if visits > self.limit:
            raise Incomplete(f'INCOMPLETE receipt validation work-bound exhausted visits={visits} limit={self.limit}')
        if time.monotonic() >= self.deadline:
            raise Incomplete('INCOMPLETE receipt validation deadline exhausted')

    def counts(self):
        return dict(byte_visits=self.bytes, record_visits=self.records, state_visits=self.states)


class RadixQueue:
    """Monotone unsigned-64 queue: each observation moves at most 64 times.

    Cached bucket minima avoid rescanning future observations at every CLEAN.
    No comparison heap's log(capture size) work is hidden in the visit counts.
    """
    def __init__(self,work):
        self.work=work
        self.last=0
        self.buckets=[[] for _ in range(65)]
        self.minima=[None]*65
        self.size=0

    def __len__(self):
        return self.size

    def add(self,item):
        self.work.tick()
        key=item[0]
        if key<self.last:
            raise AssertionError('observation queue regressed')
        bucket=(key^self.last).bit_length()
        self.buckets[bucket].append(item)
        old=self.minima[bucket]
        self.minima[bucket]=key if old is None else min(old,key)
        self.size+=1

    def pop_before(self,w):
        for i,minimum in enumerate(self.minima):
            self.work.tick()
            if minimum is not None:
                break
        else:
            return None
        if minimum>=w:
            return None
        if i:
            self.last=minimum
            items=self.buckets[i]
            self.buckets[i]=[]
            self.minima[i]=None
            self.size-=len(items)
            for item in items:
                self.add(item)
        self.size-=1
        item=self.buckets[0].pop()
        if not self.buckets[0]:
            self.minima[0]=None
        return item


def sort_stamps(values,work):
    # Fixed-width radix sorting keeps even adversarial exit histories linear.
    if len(values)<=32:
        work.tick(n=32*len(values))
        return sorted(values)
    for shift in range(0,64,8):
        bins=[[] for _ in range(256)]
        for value in values:
            work.tick()
            bins[(value>>shift)&255].append(value)
        values=[value for bucket in bins for value in bucket]
    return values


def local_grammar(ref):
    """Reuse exactly the frozen S local predicates, not S's quadratic reader.

    The hash-checked source is parsed structurally: helpers + the first record
    loop, ending before text assembly. This retains ALL local faults, including
    FIRST_FLAG, without invoking sys.settrace or caching capture records.
    """
    tree=ast.parse(Path(ref.S.__file__).read_text())
    original=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='validate_bytes')
    helpers=[n for n in original.body if isinstance(n,ast.FunctionDef)]
    loop=next(n for n in original.body if isinstance(n,ast.For))
    f=ast.FunctionDef(name='check',args=ast.arguments(posonlyargs=[],args=[ast.arg(arg='record')],
        kwonlyargs=[],kw_defaults=[],defaults=[]),decorator_list=[],body=[
        ast.parse('faults=set()').body[0],*helpers,
        ast.Assign(targets=[ast.Name(id='records',ctx=ast.Store())],
                   value=ast.List(elts=[ast.Name(id='record',ctx=ast.Load())],ctx=ast.Load())),
        loop,ast.Return(value=ast.UnaryOp(op=ast.Not(),operand=ast.Name(id='faults',ctx=ast.Load())))])
    module=ast.fix_missing_locations(ast.Module(body=[f],type_ignores=[]))
    namespace=dict(vars(ref.S))
    exec(compile(module,'<frozen-S-local-grammar>','exec'),namespace)
    return namespace['check']


class Stream:
    def __init__(self, ref, work):
        self.ref,self.work=ref,work
        self.local=local_grammar(ref)
        self.bad=False
        self.pending=RadixQueue(work)
        self.serial=0
        self.active={}
        self.messages={}
        self.optin=0
        self.process_seen=False
        self.terminals=[]
        self.last_selected=-1
        self.bound_min=self.bound_max=None
        self.groups={}
        self.watermark=0

    def add(self, row):
        self.work.tick('records')
        f=dict(zip(self.ref.S.FIELDS,row))
        good=self.local(f)
        self.bad |= not good
        k=f['kind']
        stamp=self.ref.S.observation_stamp(f)
        uid=self.serial
        self.serial+=1
        if k in self.ref.S.PROCESS:
            self.process_seen=True
            # A late record invalidates an earlier certificate separately. No
            # later candidate can then survive; lifetime compaction stays sound.
            if stamp>=max(self.watermark,self.pending.last):
                self.pending.add((stamp,uid,f))
            if len(self.pending)>self.work.pending_limit:
                raise Incomplete('INCOMPLETE pending observation memory exhausted')
        elif k in self.ref.S.RUN:
            self.selected(uid,f)
        return good,stamp,k,f['ts']

    def selected(self,uid,f):
        self.work.tick()
        self.last_selected=max(self.last_selected,uid)
        k=f['kind']
        if k in (53,54,77,79) or k in (61,68) and f['val']==3:
            stamp=f['ts'] if k in (77,79) else f['end']
            self.bound_min=stamp if self.bound_min is None else min(self.bound_min,stamp)
            self.bound_max=stamp if self.bound_max is None else max(self.bound_max,stamp)
        if k==78:
            self.terminals.append((uid,f['ts']))
            self.bad |= bool(f['pre0'] or f['val'])
        if k in (65,69,72):
            self.bad=True
        if k==79:
            self.process_seen=True
        if k not in (71,72):
            return
        raw=self.ref.S.payload(f)
        key=(k,f['val'],f['flags']&3)
        expected,chunks=self.active.get(key,(0,[]))
        self.bad |= f['end']!=expected
        nul=raw.find(b'\0')
        if nul<0:
            if expected>1048576:
                raise Incomplete('INCOMPLETE metadata memory exhausted')
            chunks.append(raw)
            self.active[key]=(expected+32,chunks)
        else:
            self.bad |= any(raw[nul:])
            value=b''.join(chunks)+raw[:nul]
            self.active.pop(key,None)
            if k==71 and f['val'] in (1,3):
                allowed={b'1'} if f['val']==1 else {b'none',b'voluntary'}
                self.bad |= value not in allowed
                old=self.messages.setdefault(f['val'],value)
                self.bad |= old!=value
        if k==71 and f['val']==4:
            self.optin+=1
            self.bad |= (self.optin>1 or f['end']!=0 or f['flags']!=17 or
                         raw!=b'nice=-10;optin=1'.ljust(32,b'\0') or self.process_seen)
    def valid(self,w):
        batches={}
        while True:
            item=self.pending.pop_before(w)
            if item is None:
                break
            _,uid,f=item
            self.selected(uid,f)
            if f['kind'] in self.ref.S.PROCESS:
                batches.setdefault(f['pid'],[]).append(f)
        # Only the records newly selected since the last valid candidate are
        # visited. Sequence summaries persist; closed lifetimes need no records.
        for pid,rows in batches.items():
            self.work.tick(n=len(rows))
            old=self.groups.get(pid,dict(exit=-1,n=0,stamp=0,exact=None,mixed=False))
            exits=sort_stamps([f['ts'] for f in rows if f['kind']==50],self.work)
            exit_set=set(exits)
            if len(exit_set)!=len(exits) or exits and exits[0]<=old['exit']:
                return False
            buckets=[[] for _ in range(len(exits)+1)]
            for f in rows:
                if f['kind'] not in self.ref.S.SEQUENCED:
                    continue
                if f['ts']<=old['exit']:
                    return False
                if f['kind']!=50 and f['seq']==1 and f['ts'] in exit_set:
                    return False
                buckets[bisect.bisect_left(exits,f['ts'])].append(f)
            state=old
            for i,batch in enumerate(buckets):
                self.work.tick(n=len(batch)+1)
                seqs={f['seq']:f for f in batch}
                if len(seqs)!=len(batch):
                    return False
                if batch:
                    if min(seqs)!=state['n']+1 or max(seqs)!=state['n']+len(batch):
                        return False
                    for seq in range(state['n']+1,state['n']+len(batch)+1):
                        f=seqs.get(seq)
                        if f is None:
                            return False
                        stamp=self.ref.S.observation_stamp(f)
                        if stamp<state['stamp']:
                            return False
                        state['stamp']=stamp
                        if f['kind']==50 and seq!=max(seqs):
                            return False
                        exact=(f['kind']==66 and f['flags']&1024 or f['kind'] in (61,68) and f['val']==2)
                        if exact:
                            # An open lifetime may have different exact ends.
                            # Keep the first plus a mixed bit; only an existing
                            # exit makes their agreement a validity condition.
                            if state['exact'] is None:
                                state['exact']=f['end']
                            else:
                                state['mixed'] |= state['exact']!=f['end']
                    state['n']+=len(batch)
                if i<len(exits):
                    end=exits[i]
                    if state['stamp']>end or state['mixed'] or state['exact'] is not None and state['exact']!=end:
                        return False
                    state=dict(exit=end,n=0,stamp=0,exact=None,mixed=False)
            self.groups[pid]=state
            if len(self.groups)>self.work.pending_limit:
                raise Incomplete('INCOMPLETE lifetime summary memory exhausted')
        self.watermark=w
        if self.bad or self.active or len(self.terminals)>1:
            return False
        if self.terminals:
            uid,ts=self.terminals[0]
            if uid!=self.last_selected or self.bound_min is not None and (self.bound_min!=ts or self.bound_max!=ts):
                return False
        return True


def validate(source, ends, ref, *, deadline, limit=None):
    """Return reference-equivalent last_clean tuples at ordered byte prefixes.

    A malformed/torn suffix stops frame acceptance, retaining earlier evidence,
    just as the reference does. Each query is evaluated at its own prefix, never
    against contradictions in a later prefix. FINAL cannot change last_clean.
    """
    size=input_extent(source)
    queries=list(ends)
    if (any(type(e) is not int or not 0<=e<=size for e in queries) or
            any(a>b for a,b in zip(queries,queries[1:]))):
        raise ValueError('ordered prefix offsets within input extent required')
    derived=work_bound(size,len(queries))
    # A caller may tighten the bound for a control, never enlarge it.
    work=Work(deadline,derived if limit is None else min(limit,derived))
    work.tick()
    stream=source if hasattr(source,'read') else io.BytesIO(source)
    answers=[]
    candidates=[]
    first_bad=float('inf')
    writer_failed=reader_failed=False
    previous_cp=max_w=ordinal=sequence=previous=0
    gap_min=float('inf')
    stopped=False
    at=0
    def current():
        return candidates[-1] if candidates else None

    def contradict(minimum):
        # W increases with candidates. Every candidate is pushed once and
        # popped at most once; no candidate-by-record scan or query search.
        nonlocal first_bad
        while candidates and candidates[-1][3]>minimum:
            work.tick()
            first_bad=min(first_bad,candidates.pop()[0])
    def read(n):
        work.tick('bytes',n)
        return stream.read(n)
    try:
        header=read(24)
        ref.require(len(header)==24 and header[:8]==ref.MAGIC)
        major,minor,H,D,reserved=struct.unpack_from('<HHIII',header,8)
        ref.require((major,minor,reserved)==(1,1,0) and H==D+28 and 28<=H<=1048576)
        tail=read(H-24)
        ref.require(len(tail)==H-24)
        header+=tail
        previous_crc=int.from_bytes(header[-4:],'little')
        ref.require(zlib.crc32(header[:-4])==previous_crc)
        d=ref.decode_descriptor(header[24:-4])
        history=dict(counters=ref.loss_baselines(d)+[p['skip'] for p in d['programs']],
            rings=[dict(target=r['producer'],reached=r['consumer']) for r in d['rings']])
        S=Stream(ref,work)
        at=H
    except ref.Schema:
        stopped=True
    frame=None
    final=False
    for end in queries:
        work.tick()
        while not stopped:
            if frame is None:
                if at+40>end or final:
                    break
                head=read(40)
                if len(head)!=40:
                    stopped=True
                    break
                L,kind,version,seq,self_off,prev,prev_crc,reserved=struct.unpack('<IHHQQQII',head)
                if not 44<=L<=16777216:
                    stopped=True
                    break
                frame=(head,L,kind,version,seq,self_off,prev,prev_crc,reserved)
            head,L,kind,version,seq,self_off,prev,prev_crc,reserved=frame
            if at+L>end:
                break
            tail=read(L-40)
            if len(tail)!=L-40:
                stopped=True
                break
            checksum=int.from_bytes(tail[-4:],'little')
            payload=tail[:-4]
            if (zlib.crc32(head+payload)!=checksum or kind not in (1,2,3,4) or
                version!=(2 if kind in (2,3) else 1) or reserved or
                kind==1 and (len(payload)%64 or not 1<=len(payload)//64<=65536) or
                seq!=sequence+1 or (self_off,prev,prev_crc)!=(at,previous,previous_crc)):
                stopped=True
                break
            B,E=at,at+L
            if kind==1:
                trusted=[]
                for row in ref.S.WIRE.iter_unpack(payload):
                    good,stamp,k,ts=S.add(row)
                    if good and k in ref.S.PROCESS:
                        trusted.append(stamp)
                        if k==68:
                            gap_min=min(gap_min,ts)
                # One backward suffix-minimum pass. All candidates before this
                # DATA precede every record in it; only its first suffix minimum
                # is needed to invalidate the earliest affected candidate.
                suffix=float('inf')
                for stamp in reversed(trusted):
                    work.tick('records')
                    suffix=min(suffix,stamp)
                contradict(min(suffix,gap_min))
            elif kind in (2,3):
                ordinal+=1
                cp=None
                try:
                    cp=ref.decode_checkpoint(payload,d,kind,ordinal,B,previous_cp,max_w)
                except ref.Schema:
                    pass
                previous_cp=B
                if cp is not None:
                    max_w=cp['W']
                    work.tick(n=len(d['cpus'])+len(d['rings'])+len(d['programs'])+1)
                    reasons,cls=ref.writer_reasons(d,cp,history,writer_failed)
                    if not ref.barrier_consistent(cp) or cp['class']!=cls or (kind==2 and reasons) or (kind==3 and cp['reasons']!=reasons):
                        cp=None
                if cp is None:
                    reader_failed=True
                    first_bad=min(first_bad,ordinal)
                else:
                    for i,value in enumerate(cp['loss']+cp['skips']):
                        if value is not None:
                            history['counters'][i]=value
                    for old,new in zip(history['rings'],cp['rings']):
                        for key,value in new.items():
                            if value is not None:
                                old[key]=value
                    if cp['class']==2:
                        writer_failed=True
                    elif kind==2:
                        if not writer_failed and not reader_failed and first_bad>ordinal:
                            if len(candidates)>=200000:
                                raise Incomplete('INCOMPLETE checkpoint memory exhausted')
                            if gap_min<max_w or not S.valid(max_w):
                                first_bad=ordinal
                            else:
                                candidates.append((ordinal,B,E,max_w))
            else:
                # A FINAL supplies no certification and prevents later frames
                # from being accepted whether its body is valid or malformed.
                final=True
            at,previous,sequence,previous_crc=E,B,seq,checksum
            frame=None
        answers.append(current())
    return answers,work.counts()
