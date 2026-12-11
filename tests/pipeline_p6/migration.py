"""Capture the clean qualification's numerical inputs for the original APIs.

The capture is external to the checkout. It records whole protocol requests,
and whole selected S byte streams from every local-history packet, before the
candidate executes. It never uses candidate output to choose the corpus.
"""
import hashlib
from contextlib import closing
import json
import os
from pathlib import Path
import shlex
import sqlite3
import struct
import subprocess
import threading
import time
from pipeline_p0.protocol import equal

MAX=2**64-1
ACTIVE=None

# Frozen from the complete serial round-1 input inventory (seed 202612026).
# Counts are distinct normalized request packets within each protocol family,
# not the union size: a packet can belong to more than one family.
# --p6-live 1753 -> 1758: pure-asof-v1 r4 scenarios 84-88 (README, inventory).
CAPTURE_COUNTS={
    '--p6-append-history':27895,'--p6-compare':21,'--p6-life-history':10158,
    '--p6-live':1758,'--p6-range-evidence':8,'--p6-w-resume':729,
    'candidate':23637,'generated':4096,'original':28111,
}
# The counts are valid only for these input files. Each identity is the sha256
# of name NUL bytes over the set's sorted files (name relative to the set). A
# run with other inputs refuses before anything is captured, naming the input,
# rather than failing the count gate hours later. Request-generating code is
# not in this identity: a code change still meets the exact count gate.
# Re-derive both tables together from one complete run, never one alone.
INPUT_IDENTITIES={
    'asof-reference':'f4e430553b9edee5dd15635f904b7fd34a98a3cc992a4acd495a24f71d488a25',
    'asof-scenarios':'881c683e9e9d24891a62280d4050f8b5e17f3de8c0889ad919de08c325466e25',
    'checkpoint-reference':'f780c3682f30ca156a400f330b3f9b910b8e91ed516a0cd33e223b992df64a7a',
    'checkpoint-scenarios':'3dde58588f1fc4e4cace7248a540c87e55bbaeaf77b380554238b43567cb6e8f',
    'contract-scenarios':'84bc4535852065ba34ab13f35d40a86ef31e9aa0bddd2629ed53bc4b0f562853',
    'p0-witnesses':'2da23ab80fe59b282e18f00a1284f3c1f6641cb8809cbdf1dd45b1605c9b30cf',
    'p6-repros':'5226a7aee79336396071cc7d7b6638f56991e47b2a8be8dd5c06434d3a115f84',
    'p6-rulings':'1e8eaa994dd63ade427b96930ffd73a97a6c65bd482e863d1bb3168c41ce2940',
}
# The long input generator adds 292,916 distinct append packets and 417,280
# original packets (including its full-window B requests). Other fixed rigs
# and the 600-history corpus do not change between the two profiles.
LONG_CAPTURE_COUNTS=dict(CAPTURE_COUNTS,**{
    '--p6-append-history':320811,'generated':65536,'original':445391,
})
ROOT=Path(__file__).resolve().parents[2]
ASOF_MODULES=('accounting.py','asof.py','checkpoint_reader.py','stream_validate.py','waits.py')


def input_sets(args):
    """Every data input that selects OLD_NEW requests: name -> [(label, path)]."""
    def files(directory):
        return [(p.name,p) for p in sorted(Path(directory).glob('*.json'))]
    contracts=[]
    for name in ('pure-stream-v1','pure-waits-v1','pure-accounting-v1'):
        contracts+=[(name+'/'+label,path) for label,path in files(ROOT/'contracts'/name/'scenarios')]
    return {
        'asof-reference':[(name,Path(args.asof_reference)/name) for name in ASOF_MODULES],
        'asof-scenarios':files(args.asof_scenarios),
        'checkpoint-reference':[('reader.py',Path(args.checkpoint_reference)/'reader.py')],
        'checkpoint-scenarios':files(args.checkpoint_scenarios),
        'contract-scenarios':contracts,
        'p0-witnesses':files(ROOT/'tests/pipeline_p0/witnesses'),
        'p6-repros':files(ROOT/'tests/pipeline_p6/repros'),
        'p6-rulings':files(ROOT/'tests/pipeline_p6/rulings'),
    }


def input_identity(entries):
    if not entries:
        return 'empty'
    digest=hashlib.sha256()
    for label,path in entries:
        try:
            digest.update(label.encode()+b'\0'+path.read_bytes())
        except OSError:
            return 'missing:'+str(path)
    return digest.hexdigest()


def require_inputs(args,p3,pinned=None):
    """Refuse inputs other than those CAPTURE_COUNTS was derived from."""
    pinned=INPUT_IDENTITIES if pinned is None else pinned
    missing=[name for name in ('asof_reference','asof_scenarios','checkpoint_reference','checkpoint_scenarios')
             if getattr(args,name,None) is None]
    if missing:
        raise p3.Infrastructure('OLD_NEW capture inventory inputs not given: '+', '.join(missing))
    actual={key:input_identity(entries) for key,entries in input_sets(args).items()}
    changed=sorted(key for key in set(pinned)|set(actual) if pinned.get(key)!=actual.get(key))
    if changed:
        raise p3.Infrastructure('OLD_NEW capture inventory input changed: '+'; '.join(
            key+' pinned='+str(pinned.get(key))+' actual='+str(actual.get(key)) for key in changed)+
            ' (re-derive CAPTURE_COUNTS and INPUT_IDENTITIES together from one complete run)')
    return actual


def expected_inventory(args,p3):
    p3.require(args.seed==202612026 and args.random_histories==600 and
        args.generated in (4096,65536),
        'OLD_NEW exact capture inventory requires a frozen corpus profile')
    expected=dict(CAPTURE_COUNTS if args.generated==4096 else LONG_CAPTURE_COUNTS)
    # --old-new-all also remains a scoped migration entry point. Its clean
    # corpus has the same local protocols; these two optional checks add only
    # original requests. Freeze their distinct contributions as well, rather
    # than learning a smaller population from the captured packets.
    if not args.b_access:
        expected['original']-={4096:23814,65536:379654}[args.generated]
    if not args.resource_foundation:
        expected['original']-=16
    return expected


def store(path,packets,kind='original'):
    with closing(sqlite3.connect(path,timeout=60)) as connection, connection:
        connection.execute('CREATE TABLE IF NOT EXISTS inputs (key BLOB PRIMARY KEY, packet BLOB NOT NULL)')
        connection.execute('CREATE TABLE IF NOT EXISTS coverage (kind TEXT, key BLOB, PRIMARY KEY(kind,key))')
        for packet in packets:
            key=hashlib.sha256(packet).digest()
            connection.execute('INSERT OR IGNORE INTO inputs VALUES (?,?)',(key,packet))
            connection.execute('INSERT OR IGNORE INTO coverage VALUES (?,?)',(kind,key))


def original_packets(payload):
    at=0
    while at<len(payload):
        if len(payload)-at<114:
            raise ValueError('migration truncated original request')
        fields=list(struct.unpack_from('<14Q',payload,at+2))
        end=at+114+fields[13]+17*fields[12]+fields[1]
        if end>len(payload):
            raise ValueError('migration original request length')
        # Capture numerical input with a full inspection and ordinary resources.
        # Retained-layout failure points are qualified separately; they are not
        # allocation-number identities of the unchanged original four APIs.
        fields[2]=1073741824
        fields[3:10]=[MAX]*7
        fields[11]=1
        yield payload[at:at+2]+struct.pack('<14Q',*fields)+payload[at+114:end]
        at=end


def local_packets(mode,payload):
    at=0
    while at<len(payload):
        if mode=='--p6-compare':
            at+=16;count=2;windows=[]
        elif mode in ('--p6-w-resume','--p6-life-history','--p6-append-history'):
            _,_,count=struct.unpack_from('<3Q',payload,at);at+=24;windows=[]
            if mode=='--p6-append-history':
                nw,=struct.unpack_from('<Q',payload,at);at+=8
                windows=[struct.unpack_from('<2Q',payload,at+16*i) for i in range(nw)];at+=16*nw
        elif mode in ('--p6-live','--p6-range-evidence'):
            _,_,nq=struct.unpack_from('<3Q',payload,at);at+=24;count=1;windows=[]
        else:
            raise ValueError('migration unknown local protocol '+mode)
        for _ in range(count):
            W,_,_,_,_,_,size=struct.unpack_from('<7Q',payload,at);at+=56
            raw=payload[at:at+size];at+=size+(size//64)*8
            if len(raw)!=size or size%64 or at>len(payload):
                raise ValueError('migration local request length')
            if mode in ('--p6-live','--p6-range-evidence'):
                windows=[struct.unpack_from('<4Q',payload,at+32*i)[:2] for i in range(nq)]
                at+=32*nq
            selected=list(dict.fromkeys([(0,MAX),(0,W),(max(0,W-60000000000),W)]+windows))
            name=b'migration:selected-input'
            fields=[0,len(raw),1073741824,MAX,MAX,MAX,MAX,MAX,MAX,MAX,5,1,len(selected),len(name)]
            yield struct.pack('<BB14Q',0,1,*fields)+name+b''.join(
                struct.pack('<B2Q',1,l,r) for l,r in selected)+raw
    if at!=len(payload):
        raise ValueError('migration local trailing input')


class Capture:
    def __init__(self,path,binary):
        self.path=Path(path);self.binary=str(binary);self.original=subprocess.run
        self.lock=threading.Lock()
        store(self.path,[])

    def __enter__(self):
        global ACTIVE
        ACTIVE=self
        def run(command,*args,**kwargs):
            if isinstance(command,(list,tuple)) and command and str(command[0])==self.binary:
                payload=kwargs.get('input')
                if payload is not None:
                    mode=str(command[1]) if len(command)>1 else ''
                    if mode in ('','--p6-fast'):
                        packets=original_packets(payload)
                    else:
                        packets=local_packets(mode,payload)
                    with self.lock:
                        store(self.path,packets,mode or 'original')
            return self.original(command,*args,**kwargs)
        subprocess.run=run
        return self

    def __exit__(self,*_):
        global ACTIVE
        ACTIVE=None
        subprocess.run=self.original


def worker_capture():
    return (str(ACTIVE.path),ACTIVE.binary) if ACTIVE is not None else None


def initialize_worker(configuration):
    # fork inherits the parent's patch and lock, spawn inherits neither.
    # Always discard inherited state before installing a fresh local lock and
    # patch. Only the SQLite path and binary name cross the process boundary.
    if ACTIVE is not None:
        ACTIVE.__exit__()
    if configuration is not None:
        Capture(*configuration).__enter__()


def capture_probe(task):
    binary,packet=task
    run=subprocess.run([binary],input=packet,capture_output=True,check=True)
    if run.stdout!=packet or run.stderr:
        raise AssertionError('capture probe execution')
    return hashlib.sha256(packet).hexdigest()


def capture_fixtures(binary,fixtures,p3):
    if ACTIVE is not None and str(binary)==ACTIVE.binary:
        with ACTIVE.lock:
            store(ACTIVE.path,(bytes(p3.request_bytes(f,1073741824,{},True)) for f in fixtures),'generated')


def candidate_command(command,binary):
    # P0 deliberately sanitizes the candidate environment. Pass the external
    # input-only capture explicitly, through its unchanged isolation checks.
    if ACTIVE is not None and str(binary)==ACTIVE.binary:
        return command+['--migration-capture',str(ACTIVE.path)]
    return command


def capture_candidate(packet,path):
    if path is not None:
        store(path,original_packets(packet),'candidate')


def build_native(work,compiler,p3,build,root,accounting_source=None):
    work.mkdir()
    names=('pure_stream.h','pure_waits.h','pure_accounting.h','pure_waits.c','pure_accounting.c')
    for name in names:
        (work/name).write_bytes(subprocess.check_output(['git','show','a9514d30:src/core/'+name],cwd=root))
    symbols=('pgwt_waits_evaluate','pgwt_accounting_wake','pgwt_accounting_prepare','pgwt_accounting_query')
    renames=['-D'+s+'='+s.replace('pgwt_','pgwt_previous_',1) for s in symbols]
    objects=[]
    for name in ('pure_waits','pure_accounting'):
        obj=work/(name+'.o')
        command=shlex.split(compiler)+['-std=c11','-O2','-Wall','-Wextra','-Werror','-pedantic']+\
            shlex.split(os.environ.get('CFLAGS',''))+renames+['-I'+str(work),'-c',str(work/(name+'.c')),'-o',str(obj)]
        run=subprocess.run(command,capture_output=True,text=True,timeout=300)
        if run.returncode: raise p3.Infrastructure('OLD_NEW native build '+run.stderr)
        objects.append(obj)
    return build(work,compiler,extra='-DPGWT_P6_MIGRATION',objects=objects,accounting_source=accounting_source)


def native_control(work,compiler,p3,build,root):
    from pipeline_p6 import mutants
    baseline=build_native(work/'migration-control-baseline',compiler,p3,build,root)
    baseline_path=work/'migration-control-baseline.jsonl'
    baseline_run=subprocess.run([str(baseline),'--p6-old-new-scale','calls','100',str(baseline_path)],
        cwd=work,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True,timeout=120)
    baseline_values=[json.loads(line) for line in baseline_path.read_text().splitlines()]
    baseline_equal=baseline_run.returncode==0 and not baseline_run.stderr and \
        [v['N'] for v in baseline_values]==[100,101] and all(v['old_exec']==v['new_exec']==0 and
            v['equal'] and v['cleanup'] and v['bytes']>0 for v in baseline_values)
    Path(str(baseline_path)+'.bytes').unlink()
    source=(root/'src/core/pure_accounting.c').read_text()
    before='int rc=query_inner(q,reason,wake,cursor,scenario,window_index);'
    p3.require(source.count(before)==1,'OLD_NEW control unique public-query anchor')
    path=work/'migration-query-control.c'
    path.write_text(source.replace(before,'pgwt_p6_migration_control_reached();\n    '+
        'int rc=query_inner(q,reason,wake,cursor,scenario,window_index+1);'))
    binary=build_native(work/'migration-native-control',compiler,p3,build,root,accounting_source=path)
    metrics=work/'migration-control.jsonl';start=time.monotonic();load=os.getloadavg()
    run=subprocess.run([str(binary),'--p6-old-new-scale','calls','100',str(metrics)],
        cwd=work,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True,timeout=120)
    values=[json.loads(line) for line in metrics.read_text().splitlines()]
    if not values: raise p3.Infrastructure('OLD_NEW control missing comparison result')
    value=values[0]
    # The append transport quietly returns 2 when the initial rebuild's test
    # comparator returns -4. Actual numerical API executions must both succeed
    # and both private files must close cleanly. Any diagnostic (including a
    # sanitizer report), execution/cleanup failure or wrong witness is invalid.
    diagnostic=run.returncode in (0,2) and not run.stderr
    decision=mutants.semantic_decision('CONTROL-OLD-NEW-query-index','OLD_NEW_JSON_INDEX',
        executed=diagnostic and value['old_exec']==value['new_exec']==0 and value['cleanup'] and value['bytes']>0,
        reached=value['control_reached'],expected_witness=100,actual_witness=value['N'],
        baseline_equal=baseline_equal,different=not value['equal'],intended_difference=not value['equal'])
    Path(str(metrics)+'.bytes').unlink()
    print(decision+' original_API_execution=0,0 reached=true complete_byte_comparison=different baseline=equal cleanup=true'+
        ' elapsed_seconds='+str(round(time.monotonic()-start,3))+' load_start='+str(load)+' load_end='+str(os.getloadavg()),flush=True)


def native_suite(work,compiler,p3,build,root):
    binary=build_native(work/'migration-native',compiler,p3,build,root)
    digest=hashlib.sha256();count=0
    for shape in ('calls','touching','masks','failures','closure','catalog','horizon','loss','exit','context','stores'):
        for n in (100000,1000000):
            path=work/('migration-'+shape+'-'+str(n)+'.jsonl')
            start=time.monotonic();load=os.getloadavg()
            run=subprocess.run([str(binary),'--p6-old-new-scale',shape,str(n),str(path)],
                cwd=work,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True,timeout=1200)
            if run.returncode: raise p3.Infrastructure('OLD_NEW native execution '+shape+' '+run.stderr)
            values=[json.loads(line) for line in path.read_text().splitlines()]
            capture=Path(str(path)+'.bytes');stream_hash=hashlib.sha256()
            with capture.open('rb') as stream:
                for chunk in iter(lambda:stream.read(1048576),b''): stream_hash.update(chunk)
            capture.unlink()
            sizes=([n,n+1,n+1] if shape=='horizon' else
                [n,n+1,n+2,n+3,n+3] if shape=='loss' else [n,n+1])
            p3.require([v['N'] for v in values]==sizes,'OLD_NEW native complete input inventory '+shape)
            for value in values:
                p3.require(value['old_exec']==value['new_exec']==0 and value['equal'] and value['bytes']>0,
                    'OLD_NEW native complete typed bytes '+shape)
                digest.update(p3.canonical([shape,n,value]).encode());count+=1
            digest.update(stream_hash.digest())
            print('OLD_NEW_NATIVE shape='+shape+' N='+str(n)+' builds='+str(len(values))+
                ' complete_typed_W_A_sources_JSON=equal hash='+stream_hash.hexdigest()+
                ' elapsed_seconds='+str(round(time.monotonic()-start,3))+
                ' load_start='+str(load)+' load_end='+str(os.getloadavg()),flush=True)
    p3.require(count==52,'OLD_NEW native total inventory')
    native_control(work,compiler,p3,build,root)
    print('OLD_NEW union=NATIVE_SCALE builds='+str(count)+' differences=0 hash='+digest.hexdigest(),flush=True)
    return digest.hexdigest()


def compare_group(task):
    old,now,packets=task
    answers=[]
    for binary in (old,now):
        run=subprocess.run([binary],input=b''.join(packets),capture_output=True,timeout=300)
        if run.returncode or run.stderr:
            raise RuntimeError('OLD_NEW original protocol execution '+run.stderr.decode(errors='replace'))
        answers.append([json.loads(line) for line in run.stdout.splitlines()])
    if len(answers[0])!=len(packets) or len(answers[1])!=len(packets):
        raise AssertionError('OLD_NEW original response inventory')
    result=[]
    for packet,before,after in zip(packets,*answers):
        a=[before[k] for k in ('exec','result','prepared')]
        b=[after[k] for k in ('exec','result','prepared')]
        equal(a,b,'OLD_NEW original complete numerical difference input_sha256='+hashlib.sha256(packet).hexdigest())
        for value in (before,after):
            if not all(value['checks'].values()) or value['stats']['used']:
                raise AssertionError('OLD_NEW original identity/nonmutation/cleanup')
        result.append(json.dumps(a,sort_keys=True,separators=(',',':')).encode())
    return result


def inventory(path):
    with closing(sqlite3.connect(path)) as connection:
        return dict(connection.execute('SELECT kind,count(*) FROM coverage GROUP BY kind'))


def require_inventory(coverage,expected,p3):
    p3.require(coverage==expected,'OLD_NEW capture inventory mismatch expected='+
        json.dumps(expected,sort_keys=True)+' actual='+json.dumps(coverage,sort_keys=True))


def capture_inventory(path,args,p3,complete):
    coverage=inventory(path)
    if complete:
        require_inventory(coverage,expected_inventory(args,p3),p3)
    return coverage


def captured_suite(work,path,args,p3,ordered_groups,root,complete=False):
    if complete:
        require_inputs(args,p3)
    coverage=capture_inventory(path,args,p3,complete)
    print('OLD_NEW_CAPTURE_INVENTORY '+json.dumps(coverage,sort_keys=True),flush=True)
    binaries=[]
    for label in ('previous','current'):
        directory=work/('migration-original-'+label);p3.sources(directory)
        if label=='previous':
            for name in ('pure_stream.c','pure_stream.h','pure_waits.c','pure_waits.h','pure_accounting.c','pure_accounting.h'):
                (directory/name).write_bytes(subprocess.check_output(['git','show','a9514d30:src/core/'+name],cwd=root))
        binaries.append(p3.build(directory))
    digest=hashlib.sha256();inputs=hashlib.sha256();count=0
    with closing(sqlite3.connect(path)) as connection:
        cursor=iter(connection.execute('SELECT key,packet FROM inputs ORDER BY key'))
        def tasks():
            import itertools
            while True:
                rows=list(itertools.islice(cursor,16))
                if not rows: break
                for key,_ in rows: inputs.update(key)
                yield str(binaries[0]),str(binaries[1]),[packet for _,packet in rows]
        for parts in ordered_groups(compare_group,tasks(),args.jobs):
            for part in parts: digest.update(part);count+=1
            if count%512==0: print('OLD_NEW_CAPTURE_PROGRESS fixtures='+str(count),flush=True)
    p3.require(count>0,'OLD_NEW captured corpus empty')
    print('OLD_NEW union=CAPTURED fixtures='+str(count)+' differences=0 input_hash='+inputs.hexdigest()+
        ' hash='+digest.hexdigest(),flush=True)
    return count,inputs.hexdigest(),digest.hexdigest()
