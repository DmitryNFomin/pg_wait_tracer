"""Checkpoint R19 input adapter and seeded container generation.

This adapter uses the immutable contract's fixture encoder for input construction
only. The candidate byte reader is C; no reference result enters the candidate.
The S input-only generator is the reviewed sibling's unchanged generator.
"""
import copy
import random
import struct
import zlib
from pathlib import Path

MAX = 2**64-1


def encode(fixture, oracle):
    return oracle.fixture_bytes(fixture)


def fixture(blocks, **kw):
    return dict(id='generated', description='small-grid generated container', blocks=blocks, **kw)


def point(stamp=1, seq=1, kind=32, **kw):
    return dict(kind=kind, pid=7, seq=seq, flags=24 if seq==1 else 16, ts=stamp, end=stamp, **kw)


def terminal(stamp=100):
    return dict(kind=78, flags=16, ts=stamp, end=stamp, pre1=stamp)


def data(records):
    return dict(type='DATA', records=records)


def clean(W, **changes):
    return dict(type='CLEAN', W=W, set=changes)


def final():
    return dict(type='FINAL', close_status='OK', write_errors=0)


def supplemental():
    return {
        'run-physical': fixture([data([dict(kind=79, flags=16, ts=999, end=999)]), clean(10),
                                 data([dict(kind=79, flags=16, ts=0, end=0)])]),
        'minimum-witness': fixture([clean(10), data([point(1), point(0,2)])]),
        'address-pre': fixture([data([dict(kind=68,pid=7,seq=1,flags=24,ts=1,end=99,val=1)]),clean(10)]),
        'late-two': fixture([clean(10),clean(20),data([point(15),point(1,2)])]),
        'gap-forgotten': fixture([clean(10),clean(20),data([point(1)])]),
        'cut-ordinal': fixture([data([dict(kind=2,pid=7,ts=10,end=0),dict(kind=73,flags=16,end=0),point(2)]),clean(5)]),
        'semantic-final': fixture([clean(10, **{'/checkpoint':2}),data([terminal()]),final()]),
        'bad-history': fixture([clean(10,**{'/loss/0':1}),dict(type='FAILED',W=20,reasons=['COUNTER_UNAVAILABLE'],**{'class':'NOT_COMPLETED'},set={'/loss/1':None})]),
        'null-skip': fixture([clean(10,**{'/skips/0':None})]),
        'prefix-gap': fixture([data([point(2,2)]),clean(10)]),
        'torn-terminal': fixture([clean(10),data([terminal(),point(200)])],truncate={'block':1,'at':'PAYLOAD','delta':65}),
        'unsafe-omitted': fixture([dict(type='FAILED',W=10,reasons=['SETTINGS_CHANGED'],set={'/settings/0':0})]),
    }


def review_cases():
    """Independent constructions of the review's separating input shapes.

    These are inputs, never expected answers. Every answer comes from read_bytes.
    FIRST_FLAG is local grammar, even outside W or after the last candidate.
    """
    def row(stamp=30, seq=4, flags=24, kind=30, **changes):
        value=point(stamp,seq,kind)
        value.update(flags=flags,**changes)
        return value
    def before(value):
        return fixture([clean(5),data([value]),clean(20)])
    selected=[row(10+i,i+1,24 if i in (0,3) else 16) for i in range(4)]
    return {
        'D3a':before(row()),
        'D3b':before(row(seq=1,flags=16)),
        'D3c':before(row(seq=1,flags=16,kind=65,end=0,val=1)),
        'D3d':fixture([clean(5),data(selected),clean(20)]),
        'T1':fixture([clean(20),data([row(10)])]),
        'T1b':fixture([clean(20),data([row(10,kind=68,end=12,val=1)])]),
        'T2':before(row(10,kind=68,end=30,val=3)),
        'T2b':before(row(10,kind=68,end=12,val=1)),
        'local-excluded':before(row(seq=1,flags=24|4096)),
        'local-post':fixture([clean(20),data([row(10,seq=1,pid=0)])]),
        'maxw-streak':fixture([clean(9,**{'/inventory':'UNAVAILABLE'}),
            dict(type='FAILED',W=9,reasons=['INVENTORY_UNAVAILABLE'],
                 **{'class':'NOT_COMPLETED'},set={'/inventory':'UNAVAILABLE'})]),
        'gap-witness-min':fixture([data([row(3,1,24,68,end=9,val=1),
            row(1,1,24,68,pid=8,end=9,val=1)]),clean(5)]),
        'u128-baseline-carry':fixture([clean(5,**{'/loss/0':0})],
            descriptor={'set':{'/cpus/0/counters/0':2**63,'/cpus/1/counters/0':2**63}}),
        'split-restore':fixture([clean(5),clean(10),data([dict(kind=73,flags=16,end=1)]),
            clean(20),data([point(15)]),data([point(7,2)])]),
        'regression-1759':before(row(181,kind=50)),
    }


def fault_probe(number, remove=None):
    labels=('firstflag-excluded',)*3+('local-excluded',)+('firstflag-post',)*2+('local-post','firstflag-excluded')
    names=('D3a','D3b','D3c','local-excluded','T1','T1b','local-post','T2')
    index=number%32
    if index>=len(names): return None,None
    label=labels[index];value=copy.deepcopy(review_cases()[names[index]])
    if remove==label:
        for block in value['blocks']:
            for record in block.get('records',[]):
                if label.startswith('firstflag'): record['flags'] ^= 8
                elif label=='local-excluded': record['flags'] &= ~4096
                else: record['pid']=7
    return label,value


def generated(seed,total,stream_cases):
    """Independent RNG choices, every S kind, inventory/audit/counter histories.

    Complete objects at frame boundaries and CRC/adjacent cuts are compared, so
    a framing refusal cannot supply the only coverage for a semantic feature.
    """
    rng=random.Random(seed)
    for number,stream in enumerate(stream_cases.generated(seed ^ 0x5858,total)):
        rows=copy.deepcopy(stream['records'])
        # Small time grid, large values also retained by the S generator.
        rows=rows[:rng.randint(0,min(16,len(rows)))]
        blocks=[]
        if rows:
            split=rng.randrange(len(rows)+1)
            if split: blocks.append(data(rows[:split]))
        else: split=0
        W=rng.choice((1,5,10,20,100,2**63,MAX-10))
        kind=number%24
        changes={}
        failure=None
        # All writer families and components are generated directly, rather
        # than scaling named contract fixtures or consulting a candidate.
        if kind<6:
            changes['/loss/'+str(kind)]=rng.choice((1,2,2**64))
        elif kind==6: changes['/loss/0']=None
        elif kind==7: changes['/missing_wake/0']=rng.choice((None,1,7))
        elif kind==8: changes['/skips/0']=1
        elif kind==9: changes['/settings/0']=0
        elif kind==10: changes['/inventory']='CHANGED'
        elif kind==11: changes['/inventory']='UNAVAILABLE'
        elif kind==12: changes.update({'/barrier':'ERROR','/update':'OK','/audit':'ERROR','/audit_after':None})
        elif kind==13: changes['/rings/0/reached']=None
        elif kind==14: changes['/reader_errors']=None
        elif kind==15: changes['/writer_errors']=None
        elif kind==16: changes['/reader_errors']=2
        elif kind==17: changes['/writer_errors']=1
        elif kind==18: changes['/checkpoint']=3
        elif kind==19: changes['/settings/1']=4
        # Complete CLEAN relabelings are deliberate false claims; other cases
        # produce exact honest FAILED reason combinations on empty streams.
        if number%3==0 and kind in (6,11,14,15):
            failure={6:'COUNTER_UNAVAILABLE',11:'INVENTORY_UNAVAILABLE',14:'READER_EVIDENCE_UNAVAILABLE',15:'WRITER_EVIDENCE_UNAVAILABLE'}[kind]
        if failure:
            blocks.append(dict(type='FAILED',W=W,**{'class':'NOT_COMPLETED'},reasons=[failure],set=changes))
        else: blocks.append(clean(W,**changes))
        if len(rows)>split: blocks.append(data(rows[split:]))
        if W<MAX-20 and rng.randrange(2): blocks.append(clean(W+10))
        if number%5==0: blocks.append(data([terminal(MAX-1)]));blocks.append(final())
        f=fixture(blocks)
        if number%7==0:
            f['descriptor']={'set':{'/cpus/0/counters/2':5,'/cpus/1/counters/2':5}}
            # Nonzero missing-wake components with cancellation are represented.
            f['blocks'][0 if not rows or not split else 1].setdefault('set',{}).update({'/missing_wake/0':4,'/missing_wake/1':6})
        if number%11==0:
            f['corrupt']={'target':{'block':rng.randrange(len(blocks)),'at':'CRC','delta':0},'bytes':f'{rng.randrange(256):02x}','repair':'NONE'}
        elif number%11==1:
            f['truncate']={'block':rng.randrange(len(blocks)),'at':'END','delta':-rng.randint(1,8)}
        elif number%11==2:
            f['corrupt']={'target':{'block':rng.randrange(len(blocks)),'at':'START','delta':24},'bytes':'0000000000000000','repair':'SELF'}
        if number%19==0:
            f.setdefault('descriptor',{'set':{}})['set']['/cpus/0/counters/0']=None
        elif number%19==1:
            f.setdefault('descriptor',{'set':{}})['set']['/programs/0/skip']=None
        elif number%19==2:
            f.setdefault('descriptor',{'set':{}})['set']['/writer_baseline']=None
        if kind==21:
            f['descriptor']={'set':{'/qualified':0,'/mechanism':'NONE','/kernel':'00'*32,'/qualification':'00'*32}}
            cp=next(block for block in blocks if block['type'] in ('CLEAN','FAILED'))
            cp.update(type='FAILED',reasons=['BARRIER_UNQUALIFIED'],**{'class':'PERSISTENT'})
        # Reserve a quarter of the grid for trustworthy separating probes.
        # All original RNG draws still happen, preserving the other seed cases
        # (including the original failure at container 1759).
        _,probe=fault_probe(number)
        yield f if probe is None else probe


def boundaries(raw):
    points={0,len(raw)}
    if len(raw)<24: return sorted(points)
    h=struct.unpack_from('<I',raw,12)[0]
    if h>len(raw): return sorted(points)
    ends=[h];offset=h
    while offset+40<=len(raw):
        length=struct.unpack_from('<I',raw,offset)[0]
        if length<44 or offset+length>len(raw): break
        ends.extend((offset+40,offset+length-4,offset+length));offset+=length
    for end in ends:
        points.update(x for x in (end-1,end,end+1) if 0<=x<=len(raw))
    return sorted(points)


def frame(payload,kind,seq,offset,previous,previous_crc):
    raw=struct.pack('<IHHQQQII',len(payload)+44,kind,2 if kind in (2,3) else 1,seq,offset,previous,previous_crc,0)+payload
    return raw+struct.pack('<I',zlib.crc32(raw))


def scale(shape,n,oracle):
    """Stream generation cost is outside candidate counters; no scale oracle."""
    head=oracle.fixture_bytes(fixture([]))
    blocks=[head];offset=len(head);previous=0;crc=zlib.crc32(head[:-4]);seq=0
    rows=[]
    for i in range(n):
        number=i+1
        stamp=1 if shape=='ties' else number
        if shape=='spans':
            row=(number,n+number+10,0,0,0,0,7,1,number,20,24 if number==1 else 16)
        elif shape=='disjoint':
            row=(number*2,number*2+1,0,0,0,0,7,1,number,20,24 if number==1 else 16)
        else:
            row=(stamp,stamp,0,0,0,0,7,0,number,32,24 if number==1 else 16)
        rows.append(struct.pack('<6Q3I2H',*row))
        if len(rows)==65536 or i==n-1:
            seq+=1;raw=frame(b''.join(rows),1,seq,offset,previous,crc);rows=[]
            blocks.append(raw);previous=offset;offset+=len(raw);crc=zlib.crc32(raw[:-4])
    # Add a real checkpoint with B and ring targets regenerated, then demand
    # both the K prefix and actual whole-stream paths on the same accepted DATA.
    d=oracle.descriptor_defaults()
    cp=oracle.checkpoint_defaults(d,dict(type='CLEAN',W=n+1 if shape=='spans' else n*2+100),1,offset,0,n)
    seq+=1;raw=frame(oracle.encode_checkpoint(cp),2,seq,offset,previous,crc)
    blocks.append(raw)
    return b''.join(blocks)


def empty_attempts(n,oracle):
    head=oracle.fixture_bytes(fixture([]));parts=[head];offset=len(head);previous=0;cp_previous=0;crc=zlib.crc32(head[:-4])
    d=oracle.descriptor_defaults()
    for i in range(n):
        cp=oracle.checkpoint_defaults(d,dict(type='CLEAN',W=i+1),i+1,offset,cp_previous,0)
        raw=frame(oracle.encode_checkpoint(cp),2,i+1,offset,previous,crc)
        parts.append(raw);cp_previous=previous=offset;offset+=len(raw);crc=zlib.crc32(raw[:-4])
    return b''.join(parts)


def interleaved(n,oracle):
    """C=N: each candidate precedes a later trusted, W-excluded record.

    The contradiction search must visit its actual index on every DATA record.
    Repeated prefix validation deliberately pays for 0+1+...+(N-1) raw records.
    """
    head=oracle.fixture_bytes(fixture([]));parts=[head]
    offset=len(head);previous=cp_previous=sequence=0;crc=zlib.crc32(head[:-4])
    descriptor=oracle.descriptor_defaults()
    for i in range(n):
        cp=oracle.checkpoint_defaults(descriptor,dict(type='CLEAN',W=i+1),i+1,offset,cp_previous,i)
        for kind,payload in ((2,oracle.encode_checkpoint(cp)),
                             (1,struct.pack('<6Q3I2H',10*n+i+1,10*n+i+1,0,0,0,0,7,0,i+1,32,24 if i==0 else 16))):
            sequence+=1;raw=frame(payload,kind,sequence,offset,previous,crc)
            parts.append(raw)
            if kind==2: cp_previous=offset
            previous=offset;offset+=len(raw);crc=zlib.crc32(raw[:-4])
    return b''.join(parts)



def contradiction_heavy(n, oracle):
    """All C=N candidates precede N trusted records contradicting candidate 1."""
    head = empty_attempts(n, oracle)
    previous = len(head)-396
    payload = b''.join(struct.pack('<6Q3I2H',0,0,0,0,0,0,7,0,i+1,30,
                                   24 if i==0 else 16) for i in range(n))
    return head + frame(payload,1,n+1,len(head),previous,zlib.crc32(head[previous:-4]))
