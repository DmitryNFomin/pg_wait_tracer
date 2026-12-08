"""R18 properties exercised on C results, with immutable reference answers.

No product state supplies an expected answer. Metamorphic relations compare
product results only after each complete object has passed its reference check.
The reference's codecs below construct inputs; its property runner is not used.
"""
import copy
import math
import os
import struct
import threading
import time
import zlib


def comparable(value):
    result=dict(value)
    result['prefix']={k:v for k,v in value['prefix'].items() if k not in ('stop','error_offset')}
    return result


class Suite:
    def __init__(self,oracle,canonical,require,reference):
        self.o=oracle;self.canonical=canonical;self.require=require;self.reference=reference
        self.lock=threading.Lock();self.corpus={}
        self.stats={f'P{i:02}':dict(containers=0,prefixes=0,violations=0) for i in range(1,21)}

    def merge(self,counts):
        with self.lock:
            for name,count in counts.items():
                self.stats[name]['containers']+=bool(count)
                self.stats[name]['prefixes']+=count

    def add(self,name,label,condition):
        self.require(condition,name+' '+label)
        self.merge({name:1})

    def remember(self,label,fixture,raw,actual,expected):
        with self.lock: self.corpus[label]=(fixture,raw,actual,expected)

    def stream(self,raw,end):
        if not end: return None
        pos=int.from_bytes(raw[12:16],'little');data=bytearray();close='UNKNOWN';errors=None
        while pos<end:
            length,kind=struct.unpack_from('<IH',raw,pos);payload=raw[pos+40:pos+length-4]
            if kind==1: data.extend(payload)
            elif kind==4:
                close=('UNKNOWN','OK','ERROR')[payload[0]]
                errors=int.from_bytes(payload[2:10],'little') if payload[1] else None
            pos+=length
        verdict=self.o.S.validate_bytes(bytes(data),close,errors)
        return dict(status=verdict['status'],reason=verdict.get('reason'))

    def observe(self,label,raw,points,actual,expected):
        counts={};by_point=dict(zip(points,actual));stream_cache={};before=None
        fixed=None;claims=[];candidates=[];records=[];ordinal=0
        def check(name,condition,point):
            self.require(condition,f'{name} {label} prefix={point}')
            counts[name]=counts.get(name,0)+1
        for point,got,wanted in zip(points,actual,expected):
            # The caller has compared the COMPLETE typed arrays, including
            # every P01 result, before counting that comparison here.
            check('P01',len(actual)==len(expected),point)
            end=wanted['prefix']['end']
            if end not in stream_cache: stream_cache[end]=self.stream(raw,end)
            check('P05',self.canonical(got['stream'])==self.canonical(stream_cache[end]),point)
            self.require(end in by_point,'P15 missing accepted-boundary snapshot '+label)
            check('P15',self.canonical(comparable(got))==self.canonical(comparable(by_point[end])),point)
            if before and got['certificate']['status']!='CERTIFICATE_INVALID':
                old=before['last_clean']['W'] if before['last_clean'] else 0
                now=got['last_clean']['W'] if got['last_clean'] else 0
                ok=now>=old and all(set(before['cut'][k])<=set(got['cut'][k]) for k in ('process_records','run_records'))
                if before['failure']: ok=ok and now==old and got['cut']==before['cut']
                check('P02',ok,point)
            if fixed is not None: check('P06',got==fixed,point)
            elif got['prefix']['stop'] not in ('EOF','HEADER_TRUNCATED','BLOCK_TRUNCATED'):
                fixed=got;check('P06',True,point)
            prior_end=before['prefix']['end'] if before else 0
            if before and end>prior_end and prior_end:
                length,kind=struct.unpack_from('<IH',raw,prior_end)
                self.require(end==prior_end+length,'property snapshot skipped accepted unit '+label)
                payload=raw[prior_end+40:end-4]
                if kind in (2,3):
                    ordinal+=1
                    if kind==2: claims.append(ordinal)
                    if got['last_clean'] and got['last_clean']['checkpoint']==ordinal:
                        candidates.append((got['last_clean'],got['cut']['process_records']))
                    if kind==3 and wanted['certificate']['status']!='CERTIFICATE_INVALID':
                        check('P03',all(got[k]==before[k] for k in ('last_clean','split_checked_through','cut')),point)
                    if wanted['not_completed']['count']:
                        W=int.from_bytes(payload[8:16],'little');old=before['not_completed']
                        count=int.from_bytes(payload[276:280],'little')
                        first=int.from_bytes(payload[len(payload)-2*count:len(payload)-2*count+2],'little')
                        streak=dict(count=old['count']+1,since=old['since'] if old['count'] else W,reason=self.o.REASONS[first])
                        check('P18',got['not_completed']==streak,point)
                    else: check('P18',got['not_completed']==dict(count=0,since=None,reason=None),point)
                    failure=wanted['failure']
                    if failure and failure['reasons'][0] in ('CHECKPOINT_SCHEMA','CHECKPOINT_EVIDENCE'):
                        check('P16',got['prefix']['blocks']==before['prefix']['blocks']+1 and
                              (got['cut']['checkpoint'] is None or got['cut']['checkpoint']<failure['checkpoint']),point)
                elif kind in (1,4):
                    check('P18',got['not_completed']==before['not_completed'],point)
                if kind==1:
                    for start in range(0,len(payload),64):
                        row=payload[start:start+64];fields=dict(zip(self.o.S.FIELDS,self.o.S.WIRE.unpack(row)))
                        record=(fields,len(records),prior_end+40+start,row);records.append(record)
                        if fields['kind'] not in self.o.S.PROCESS or not self.o.locally_valid(row): continue
                        stamp=self.o.S.observation_stamp(fields)
                        for candidate,cut in candidates:
                            if stamp==candidate['W']: check('P10',record[1] not in cut,point)
                            if record[2]>=candidate['end'] and stamp<candidate['W']:
                                check('P11',all(n in got['certificate']['invalidated_checkpoints'] for n in claims if n>=candidate['checkpoint']) and
                                      (got['cut']['checkpoint'] is None or got['cut']['checkpoint']<candidate['checkpoint']),point)
            before=got
        self.merge(counts)

    def qualify(self,binary,cases,stream_cases,run,compare,seed,long=False):
        o=self.o;plans=[]
        def plan(prop,label,raw,predicate):
            if type(raw) is dict: raw=cases.encode(raw,o)
            plans.append((prop,label,raw,self.reference(raw,o),predicate))
        stable=('certificate','failure','last_clean','cut','split_checked_through')
        for label,(fixture,raw,base,expected) in sorted(self.corpus.items()):
            variant=o.rebatched_fixture(fixture)
            if variant is not None:
                projection=lambda r:(r['cut'],r['last_clean']['W'] if r['last_clean'] else None,r['split_checked_through'],r['stream'])
                plan('P04',label+' rebatch',variant,lambda r,b=base:projection(r)==projection(b))
            header,d,frames=o.accepted_frames(raw,expected)
            if header is None: continue
            # Transform the independently accepted immutable prefix. P15 has
            # separately established its equivalence to the torn/faulted input.
            modified=bytearray(header)
            for cpu in range(len(d['cpus'])):
                for family in (5,6):
                    pos=24+304+86*cpu+5+9*family
                    value=d['cpus'][cpu]['counters'][family]
                    modified[pos:pos+9]=o.sample(0 if value is None else (value+1)%(1<<64))
            changed=o.checked(bytes(modified[:-4]))
            plan('P08',label+' ordinary assignments',o.rebuild(changed,frames),lambda r,b=base:all(r[k]==b[k] for k in stable))
            cp_indices=[i for i,f in enumerate(frames) if f['cp'] is not None]
            if cp_indices:
                changed=copy.deepcopy(frames);baseline=[cpu['counters'][2] for cpu in d['cpus']]
                for sequence,index in enumerate(cp_indices):
                    values=list(baseline)
                    if sequence==0: values[0]=None if baseline[0] is not None else 0
                    samples=b''.join(o.sample(v) for v in values);p=changed[index]['payload']
                    changed[index]['payload']=p[:280]+samples+p[280+len(samples):]
                plan('P09',label+' wake change/restore',o.rebuild(header,changed),
                    lambda r,b=base:all(r[k]==b[k] for k in stable if k!='split_checked_through') and r['split_checked_through'] is None)
            for index,frame in enumerate(frames):
                if frame['kind']==4:
                    plan('P13',label+' no FINAL',raw[:frame['b']],lambda r,b=base:r['disposition']=='NO_FINAL_EVIDENCE' and r['last_clean']==b['last_clean'])
                    changed=copy.deepcopy(frames);p=changed[index]['payload'];changed[index]['payload']=b'\2'+p[1:]
                    plan('P13',label+' close ERROR',o.rebuild(header,changed),lambda r,b=base:r['disposition']=='FINAL_EVIDENCE_PRESENT' and r['last_clean']==b['last_clean'])
                for offsets,reason in (((8,),'BLOCK_SEQUENCE'),((16,),'BLOCK_LINK'),((24,),'BLOCK_LINK'),((32,),'BLOCK_LINK'),((8,16),'BLOCK_SEQUENCE')):
                    unit=bytearray(raw[frame['b']:frame['end']])
                    for offset in offsets: unit[offset]^=1
                    unit[-4:]=struct.pack('<I',zlib.crc32(unit[:-4]))
                    changed=raw[:frame['b']]+bytes(unit)+raw[frame['end']:]
                    plan('P14',label+' frame '+str(index)+' fields '+str(offsets),bytes(changed),
                        lambda r,b=frame['b'],why=reason:r['prefix']['end']==b and r['prefix']['stop']==why)

        # P07/P12/P19: predicates are isolated by false CLEAN claims, rather
        # than accepting an unrelated inconsistent FAILED reason list as proof.
        skips={'set':{'/programs/0/skip':5,'/programs/1/skip':5}}
        plan('P07','individual skips',cases.fixture([cases.clean(5),cases.clean(20,**{'/skips/0':4,'/skips/1':6})],descriptor=skips),lambda r:r['cut']['checkpoint']==1)
        for family in (0,3,5):
            for value in (1,2**64,2*(2**64-1)):
                plan('P12',f'positive loss {family}/{value}',cases.fixture([cases.clean(5),cases.clean(20,**{f'/loss/{family}':value})]),
                    lambda r:r['cut']['checkpoint']==1 and r['certificate']['reason']=='CHECKPOINT_EVIDENCE')
        for family,index in enumerate((0,1,3,4,7,8)):
            descriptor={'set':{f'/cpus/{cpu}/counters/{index}':2**63 for cpu in range(2)}}
            plan('P19',f'descriptor carry family {family}',cases.fixture([cases.clean(20,**{f'/loss/{family}':0})],descriptor=descriptor),lambda r:r['last_clean'] is None)
            plan('P19',f'wide current family {family}',cases.fixture([cases.clean(20,**{f'/loss/{family}':2**64})]),lambda r:r['last_clean'] is None)

        # Every locally valid PROCESS kind, with all unrelated fields retained.
        templates={}
        sources=[f for f,_,_,_ in self.corpus.values()]
        sources += [dict(blocks=[cases.data(s['records'])]) for s in stream_cases.generated(seed^0x5010,512)]
        for fixture in sources:
            for block in fixture['blocks']:
                for given in block.get('records',[]):
                    kind=given.get('kind')
                    if kind not in o.S.PROCESS or kind in templates: continue
                    row=copy.deepcopy(given);row['pid']=7;row['ts']=12
                    if kind in o.S.SEQUENCED: row['seq']=1;row['flags']=row.get('flags',0)|8
                    if kind not in (1,2,60,64,65): row['end']=12
                    try:
                        wire,_,_=o.S.fixture_bytes(dict(id='',description='',records=[row],inputs=dict(writer_close_status='OK',writer_write_errors=0)))
                    except o.S.Malformed: continue
                    if o.locally_valid(wire): templates[kind]=row
        self.require(set(templates)==o.S.PROCESS,'P10 missing local process kinds '+str(sorted(o.S.PROCESS-set(templates))))
        for kind,row in sorted(templates.items()):
            for side,blocks in (('before',[cases.data([row]),cases.clean(12)]),('after',[cases.clean(12),cases.data([row])])):
                plan('P10',f'kind={kind} side={side}',cases.fixture(blocks),lambda r:r['certificate']['status']=='CHECKED' and r['cut']['process_records']==[] and r['cut']['checkpoint']==1)

        def failed(W,reasons,changes,cls='NOT_COMPLETED'):
            return dict(type='FAILED',W=W,reasons=reasons,**{'class':cls},set=changes)
        recovery=[(['COUNTER_UNAVAILABLE'],{'/loss/0':None},{}),(['INVENTORY_UNAVAILABLE'],{'/inventory':'UNAVAILABLE'},{}),
                  (['SETTINGS_UNAVAILABLE'],{'/settings/0':None},{}),(['READER_EVIDENCE_UNAVAILABLE'],{'/reader_errors':None},{}),
                  (['WRITER_EVIDENCE_UNAVAILABLE'],{'/writer_errors':None},{}),
                  (['BARRIER_FAILED'],{'/barrier':'ERROR','/update':'ERROR','/audit':'NOT_RUN','/audit_after':None},{}),
                  (['DRAIN_INCOMPLETE'],{'/rings/0/target':72},{'/rings/0/target':72,'/rings/0/reached':72})]
        for reasons,changes,repaired in recovery:
            prefix=[cases.clean(5),failed(10,reasons,changes)]
            plan('P03','failed no advance '+reasons[0],cases.fixture(prefix),lambda r:r['cut']['checkpoint']==1 and r['split_checked_through']==5)
            plan('P17','recovery '+reasons[0],cases.fixture(prefix+[cases.clean(20,**repaired)]),lambda r:r['cut']['checkpoint']==3 and r['failure'] is None)
        persistent=[cases.clean(5),failed(10,['RECORD_LOSS'],{'/loss/0':1},'PERSISTENT'),cases.clean(20)]
        plan('P17','persistent cannot resume',cases.fixture(persistent),lambda r:r['cut']['checkpoint']==1)
        streak=[cases.clean(5),failed(10,['INVENTORY_UNAVAILABLE'],{'/inventory':'UNAVAILABLE'}),
                failed(15,['COUNTER_UNAVAILABLE','SETTINGS_UNAVAILABLE'],{'/loss/0':None,'/settings/0':None})]
        plan('P18','latest reason and retained first W',cases.fixture(streak+[cases.data([cases.terminal()]),cases.final()]),
            lambda r:r['not_completed']==dict(count=2,since=10,reason='COUNTER_UNAVAILABLE'))
        for name,tail in (('clean',cases.clean(20)),('persistent',failed(20,['RECORD_LOSS'],{'/loss/0':1},'PERSISTENT')),
                          ('schema',cases.clean(20,**{'/checkpoint':999})),('evidence',cases.clean(20,**{'/inventory':'UNAVAILABLE'}))):
            plan('P18','reset '+name,cases.fixture(streak+[tail]),lambda r:r['not_completed']==dict(count=0,since=None,reason=None))
        for reason,changes in (('CHECKPOINT_SCHEMA',{'/checkpoint':999}),('CHECKPOINT_EVIDENCE',{'/inventory':'UNAVAILABLE'})):
            plan('P16',reason+' continued frames',cases.fixture([cases.clean(5),cases.clean(10,**changes),cases.clean(20),cases.data([cases.terminal()]),cases.final()]),
                lambda r,why=reason:r['prefix']['blocks']==5 and r['disposition']=='FINAL_EVIDENCE_PRESENT' and r['stream']['status']=='VALID' and r['certificate']['reason']==why and r['cut']['checkpoint']==1)
        raw_descriptor={'set':{'/qualified':0,'/mechanism':'NONE','/kernel':'00'*32,'/qualification':'00'*32}}
        for blocks in ([],[cases.data([cases.terminal()]),cases.final()]):
            plan('P20','raw identity '+str(len(blocks)),cases.fixture(blocks,descriptor=raw_descriptor),lambda r:r['prefix']['stop']=='EOF' and r['stream'] is not None and r['last_clean'] is None)

        # Complete object answers for all transformed bytes are already frozen
        # above by the reference, before any transformed input reaches C.
        for start in range(0,len(plans),64):
            batch=plans[start:start+64];answers=run(binary,[row[2] for row in batch],inspect=True)
            for (prop,label,raw,expected,predicate),answer in zip(batch,answers):
                compare(answer,[expected],prop+' '+label)
                self.add(prop,label,predicate(answer['result'][0]))
        print(f'PROPERTY_TRANSFORMS containers={len(self.corpus)} evaluations={len(plans)} differences=0',flush=True)

    def stress(self,binary,cases,run,compare,long=False):
        o=self.o;maximum=2**64-1
        cpus=[dict(id=i,online=i%2,counters=[0,0,maximum,0,0,0,0,0,0]) for i in range(256)]
        rings=[dict(id=i+1,cpu=i,capacity=2**63,producer=maximum-7,consumer=maximum-7) for i in range(256)]
        programs=[dict(id=i+1 if i<4095 else 2**32-1,digest='0b'*32,skip=maximum) for i in range(4096)]
        descriptor={'set':{'/cpus':cpus,'/rings':rings,'/programs':programs}}
        clean=cases.fixture([cases.clean(maximum-6),cases.final()],descriptor=descriptor)
        wide=cases.fixture([dict(type='FAILED',W=1,reasons=['RECORD_LOSS'],set={'/loss/0':256*maximum})],descriptor=descriptor)
        above=copy.deepcopy(wide);above['blocks'][0]['set']['/loss/0']+=1
        too_many_cpus=copy.deepcopy(clean)
        too_many_cpus['descriptor']['set']['/cpus'].append(dict(id=256,online=1,counters=[0]*9))
        too_many_cpus['descriptor']['set']['/rings'].append(dict(id=257,cpu=256,capacity=4096,producer=0,consumer=0))
        too_many_programs=copy.deepcopy(clean)
        too_many_programs['descriptor']['set']['/programs'].insert(-1,dict(id=4096,digest='0c'*32,skip=0))
        missing_ring=copy.deepcopy(clean);missing_ring['descriptor']['set']['/rings'].pop()
        variants=[clean,wide,above,too_many_cpus,too_many_programs,missing_ring]
        start=time.monotonic()
        for i,fixture in enumerate(variants):
            raw=cases.encode(fixture,o);points=cases.boundaries(raw)
            wanted=[self.reference(raw[:p],o) for p in points]
            chunks=[b-a for a,b in zip(points,points[1:])]
            actual=run(binary,[raw],mode=2,lists=[chunks],held=True,inspect=True)[0]
            compare(actual,wanted,'DESCRIPTOR_MAXIMA '+str(i))
            final=actual['result'][-1]
            if i==0: self.add('P19','descriptor maxima clean',final['last_clean']['W']==maximum-6 and final['split_checked_through']==maximum-6)
            elif i==1: self.add('P19','wide bound maximum',final['failure']['reasons']==['RECORD_LOSS'])
            elif i==2: self.add('P19','wide above bound',final['certificate']['reason']=='CHECKPOINT_SCHEMA')
            else: self.require(final['prefix']['stop']=='HEADER_SCHEMA','descriptor maxima over-limit accepted')
        print(f'DESCRIPTOR_MAXIMA cpus=256 rings=256 programs=4096 cases={len(variants)} differences=0 seconds={time.monotonic()-start:.3f} load_average={os.getloadavg()}',flush=True)
        C,N=(8192,128) if long else (2048,32)
        blocks=[cases.clean(10*(i+1)) for i in range(C)]
        for i in range(N):
            stamp=10*(C-(i+1)*C//(N+1))+5
            blocks.append(cases.data([cases.point(stamp,i+1)]))
        blocks.append(cases.data([cases.point(5,N+1)]))
        raw=cases.encode(cases.fixture(blocks),o)
        points=[0,658,1054,658+396*C]+[658+396*C+108*(i+1) for i in range(N+1)]
        start=time.monotonic();wanted=[self.reference(raw[:p],o) for p in points]
        chunks=[b-a for a,b in zip(points,points[1:])]
        actual=run(binary,[raw],mode=2,lists=[chunks],held=True)[0]
        compare(actual,wanted,'LONG_HISTORY')
        results=actual['result'];history=results[3:]
        stamps=[r['last_clean']['W'] if r['last_clean'] else 0 for r in history]
        self.add('P11','long historical retraction',all(b<a for a,b in zip(stamps,stamps[1:])) and stamps[-1]==0 and results[-1]['failure'] is None)
        index=actual['counters'][2];bound=64*(N+1+C+1)*math.ceil(math.log2(C+2))
        self.require(0<index<=bound,'long history index bound')
        print(f'LONG_HISTORY candidates={C} retractions={N+1} snapshots={len(points)} held_view=PASS differences=0 index={index}<={bound} seconds={time.monotonic()-start:.3f} load_average={os.getloadavg()}',flush=True)

    def report(self):
        for name,counts in self.stats.items():
            self.require(counts['containers']>0 and counts['prefixes']>0,name+' has no product witness')
            print(name+' '+' '.join(f'{key}={value}' for key,value in counts.items()),flush=True)
        print('PROPERTIES P01-P20 violations=0',flush=True)
