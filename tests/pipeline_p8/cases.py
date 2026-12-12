"""Operation inputs and independent contract encoder; no candidate expectations.

The model observes test inputs, never the C trace. The frozen reference supplies
wire encoders and the R09 predicate; production bytes are always from the C writer.
"""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import struct
import sys
import zlib

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT / 'contracts/pure-checkpoint-v1/reference'
REFERENCE_HASH = 'a711f3a4272c6143622574783bd1800dce3369bf0381634fd7c108b2b0e2f06e'


def oracle():
    hashes={'reader.py':REFERENCE_HASH,'stream_validate.py':'02229107c22a310ac04591457aa507c8038ec9882bc93ed1595a527b1c04470e'}
    for name,want in hashes.items():
        if hashlib.sha256((REF/name).read_bytes()).hexdigest()!=want:
            raise RuntimeError('independent reference identity changed '+name)
    sys.path.insert(0, str(REF))
    try:
        spec = importlib.util.spec_from_file_location('p8_independent', REF/'reader.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        sys.path.pop(0)


def q(*values):
    return struct.pack('<'+'Q'*len(values), *values)


def action(code, payload=b''):
    if isinstance(payload, int):
        payload = q(payload)
    return code, payload


def override(kind, ident, component, value, rc=0):
    return action(4, q(kind, ident, component, value is not None, value or 0, rc))


def fault(op, nth=1):
    return action(6, q(op+1, nth))


def record(stamp=1, seq=1, kind=32, pid=7):
    return struct.pack('<6Q3I2H', stamp, stamp, 0, 0, 0, 0, pid, 0, seq, kind, 24 if seq==1 else 16)


def case(name, actions, d=None, **kw):
    return dict(name=name, actions=actions, descriptor=d, **kw)


def request(c, ref):
    d = c['descriptor'] or ref.descriptor_defaults()
    descriptor = c.get('raw_descriptor', ref.encode_descriptor(d))
    steps = c['actions']
    return q(len(descriptor), len(steps), c.get('trace', 1), c.get('buffer', 65536), c.get('alloc_fail', 0)+(c.get('open_write_fail',0)<<32))+descriptor+b''.join(
        struct.pack('<II', code, len(payload))+payload for code, payload in steps)


def fixed(ref):
    A = action
    normal = [A(1, record()), A(2), A(3)]
    terminal=struct.pack('<6Q3I2H',200,200,0,201,0,0,0,0,0,78,16)
    long_records=b''.join(record(i+1,i+1) for i in range(128))
    chunks=[long_records[:64],long_records[64:8*64],long_records[8*64:72*64],long_records[72*64:]]
    rows = [case('clean', normal),
            case('chunked-128',[A(1,long_records),A(2),A(1,terminal),A(3)]),
            case('chunked-128-batches',[*[A(1,p) for p in chunks],A(2),A(1,terminal),A(3)]), case('finished',[A(1,record(10,kind=1)),A(2),A(1,terminal),A(3)]), case('empty', [A(2), A(2), A(3)]),
            case('equal-before',[A(1,record(101)),A(2),A(3)]),
            case('equal-after',[A(2),A(1,record(101)),A(3)]),
            case('late',[A(2),A(1,record()),A(2),A(3)]),
            case('earlier-retained',[A(2),A(2),A(1,record(105)),A(3)]),
            case('pending', [A(1,record(2,2)), A(10, record()), A(12, 4), A(2), A(3)]),
            case('busy', [A(17,record()), A(12, 8), A(2), A(3)]),
            case('slow-sync', [A(13, record(1000)), A(2), A(3)]),
            case('prefix-gap', [A(1, record(seq=2)), A(2), A(3)]),
            case('assignment-5',[override(2,0,5,99),A(2),A(3)]),
            case('assignment-6',[override(2,0,6,99),A(2),A(3)]),
            case('assignment', [override(2, 0, 5, 99), override(2, 0, 6, 99), A(2), A(3)]),
            case('hotplug', [A(2), A(15,q(0,0)), A(2), A(3)]),
            case('call-recovery', [fault(0), A(2), A(2), A(3)]),
            case('drain-recovery', [A(11, 1), A(2), A(11, 0), A(2), A(3)]),
            case('audit-transient-after',[override(1,0,1,None,256),A(2),A(2),A(3)]),
            case('audit-transient-before',[override(1,0,0,None,256),A(2),A(2),A(3)]),
            case('audit-transient-rise',[override(1,0,1,0,257),A(2),A(2),A(3)]),
            case('audit-failure', [override(1, 0, 1, None), A(2), A(5), A(2), A(3)]),
            case('audit-before', [override(1, 0, 0, None), A(2), A(5), A(2), A(3)]),
            case('audit-not-rising', [override(1, 0, 1, 0), A(2), A(5), A(2), A(3)]),
            case('incomplete-tail',[override(2,0,0,None),A(2)]),
            case('persistent-tail',[override(2,0,0,1),A(2)]),
            case('counter-recovery', [override(2, 0, 0, None), A(2), A(5), A(2), A(3)]),
            case('setting-recovery', [override(4, 0, 0, None, 3), A(2), A(5), A(2), A(3)]),
            case('inventory-recovery', [A(7, 1), A(2), A(7, 0), A(2), A(3)]),
            case('inventory-changed', [A(7, 2), A(2), A(7, 0), A(2), A(3)]),
            case('reader-unavailable', [override(5, 0, 0, None), A(2), A(5), A(2), A(3)]),
            case('reader-error', [override(5, 0, 0, 1), A(2), A(5), A(2), A(3)]),
            case('unsafe', [override(4, 0, 1, 2), A(2), A(5), A(2), A(3)]),
            case('short-write', [A(8, 41), A(1, record()), A(8, 0), A(2), A(3)]),
            case('sync-error', [fault(5), A(2), A(2), A(3)]),
            case('directory-error', [fault(6), A(2), A(2), A(3)]),
            case('flush-error', [fault(4), A(2), A(2), A(3)]),
            case('checkpoint-short-write', [A(8,41), A(2), A(8,0), A(3)]),
            case('directory-second-call', [fault(6,2), A(2), A(2), A(3)]),
            case('close-error', [fault(7), A(1, record()), A(2), A(3)]),
            case('wide', [override(2, 0, 0, 2**63), override(2, 1, 0, 2**63), A(2), A(3)]),
            case('missing-wake', [A(2), override(2, 0, 2, 1), A(2), A(5), A(2), A(3)]),
            case('ring-regression', [override(6, 1, 0, 16), override(7, 1, 0, 16), A(2), A(5), A(2), A(3)]),
            case('unaligned', [override(6, 1, 0, 1), A(2), A(3)])]
    for identity in range(4):
        rows.append(case('identity-change-'+str(identity), [A(16,identity), A(2), A(3)]))
    for component in (0, 1, 3, 4, 7, 8):
        rows.append(case('loss-'+str(component), [override(2, 0, component, 1), A(2), A(5), A(2), A(3)]))
    for op in (1, 2):
        rows.append(case('exclusion-'+str(op), [fault(op), A(2), A(2), A(3)]))
    for kind in (6, 7):
        rows.append(case('position-null-'+str(kind), [override(kind, 1, 0, None), A(2), A(5), A(2), A(3)]))
    d=ref.descriptor_defaults()
    d['cpus'][0]['counters'][2]=d['cpus'][1]['counters'][2]=5
    rows.append(case('missing-cancellation',[A(2),override(2,0,2,4),override(2,1,2,6),A(2),A(5),A(2),A(3)],d))
    d = ref.descriptor_defaults()
    d['programs'][0]['skip'] = d['programs'][1]['skip'] = 5
    rows.append(case('skip-cancellation', [override(3, 10, 0, 4), override(3, 11, 0, 6), A(2), A(3)], d))
    rows.append(case('skip-last-known', [override(3, 10, 0, 8), A(2), override(3, 10, 0, None), A(2), override(3, 10, 0, 6), A(2), A(3)], d))
    d=ref.descriptor_defaults()
    d['cpus']=[dict(id=255,online=1,counters=[0]*9)]
    d['rings']=[dict(id=256,cpu=255,capacity=2**63,producer=2**64-8,consumer=2**64-8)]
    d['programs'][-1]['id']=2**32-1
    rows.append(case('sparse-extreme',[A(1,record()),*[override(0,0,i,2**64-1) for i in range(10)],A(2),A(3)],d))
    d = ref.descriptor_defaults()
    d.update(qualified=0, mechanism='NONE', kernel='00'*32, qualification='00'*32)
    rows.append(case('raw', normal, d))
    d = ref.descriptor_defaults()
    d['cpus'][0]['counters'][0] = 1
    rows.append(case('invalid-baseline', [A(2), A(3)], d))
    for baseline in (None,5):
        d=ref.descriptor_defaults()
        d['writer_baseline']=baseline
        rows.append(case('writer-baseline-'+str(baseline),[A(2),A(3)],d))
    d = ref.descriptor_defaults()
    d['tracing_applicable'] = 0
    d['settings'][2] = None
    rows.append(case('tracing-inapplicable', [A(2), A(3)], d))
    return rows


def generated(ref, seed, n):
    rng = random.Random(seed)
    # Large callback-batch fixtures are exercised once, at every byte prefix.
    # Seeded operation histories vary faults/order; multiplying the same large
    # payload adds no operation witness and needlessly repeats reader work.
    pool = [c for c in fixed(ref) if not c['name'].startswith('chunked-128')]
    for i in range(n):
        c = copy.deepcopy(pool[rng.randrange(len(pool))])
        c['name'] = 'history-'+str(i)+'-'+c['name']
        # Distinct positive stamps preserve stream grammar, including the
        # intentional prefix-gap case. Random callback batching is orthogonal.
        for j, (code, payload) in enumerate(c['actions']):
            if code in (1, 10):
                value = bytearray(payload)
                stamp = rng.randrange(1, 80)
                struct.pack_into('<QQ', value, 0, stamp, stamp)
                c['actions'][j] = code, bytes(value)
        yield c


def expected(c, ref):
    """Independent input simulator. R09/encoding come from the frozen contract.

    This is not a second candidate; it never consults output bytes or callbacks.
    Faults preventing a complete frame are tested separately below the oracle.
    """
    d = c['descriptor'] or ref.descriptor_defaults()
    desc = ref.encode_descriptor(d)
    raw = ref.checked(ref.MAGIC+struct.pack('<HHIII', 1, 1, len(desc)+28, len(desc), 0)+desc)
    prev, prev_crc, sequence, ordinal, previous_cp = 0, zlib.crc32(raw[:-4]), 0, 0, 0
    clock, audit, errors, write_cap = 100, 0, d['writer_baseline'] or 0, 0
    operation_calls, op_fault, overrides = [0]*11, (0, 0), {}
    inventory, pending, during, drain_fail = 0, b'', b'', False
    directory_synced = False
    reserved=b''
    producers=[r['producer'] for r in d['rings']]
    consumers=[r['consumer'] for r in d['rings']]
    stream, writer_failed = b'', False
    receipt_status, receipt_duration = 0, 0
    history = dict(counters=ref.loss_baselines(d)+[p['skip'] for p in d['programs']],
                   rings=[dict(target=r['producer'], reached=r['consumer']) for r in d['rings']])

    def op(code):
        operation_calls[code] += 1
        return op_fault == (code+1, operation_calls[code])

    def obs(kind, ident, component, default):
        present, value, rc = overrides.get((kind, ident, component), (default is not None, default or 0, 0))
        if rc in (256,257):
            overrides.pop((kind,ident,component),None)
        return value if present and rc in (0,257) else None

    def append(kind, payload):
        nonlocal raw, prev, prev_crc, sequence, errors
        frame = ref.encode_frame(payload, kind, sequence+1, len(raw), prev, prev_crc)
        if write_cap:
            errors += (len(frame)-1)//write_cap
        prev = len(raw)
        prev_crc = zlib.crc32(frame[:-4])
        sequence += 1
        raw += frame

    def data(payload):
        nonlocal stream
        capacity = max(c.get('buffer', 65536) or 65536, 44+280+9*len(d['cpus'])+9*len(d['programs'])+18*len(d['rings'])+56)
        batch = min(65536, (capacity-44)//64)*64
        for at in range(0, len(payload), batch):
            part = payload[at:at+batch]
            append(1, part)
            stream += part

    for code, payload in c['actions']:
        values = struct.unpack('<'+'Q'*(len(payload)//8), payload) if len(payload)%8==0 else ()
        if code==4:
            kind, ident, component, present, value, fail = values
            overrides[kind, ident, component] = present, value, fail
        elif code==5:
            overrides = {}
        elif code==6:
            op_fault = values
        elif code==7:
            inventory = values[0]
        elif code==16:
            inventory = 2
        elif code==8:
            write_cap = values[0]
        elif code in (10,17):
            if code==10:
                pending=payload
            else:
                reserved=payload
            for i in range(len(payload)//64):
                producers[i%len(producers)]+=72
                if code==10:
                    consumers[i%len(consumers)]+=72
        elif code==11:
            drain_fail = bool(values[0])
        elif code==13:
            during = payload
        elif code==1:
            data(payload)
        elif code==2 and d['qualified']:
            ordinal += 1
            w = obs(0,0,0,clock+1)
            cp = ref.checkpoint_defaults(d, dict(type='CLEAN', W=w), ordinal, 0, previous_cp, 0)
            cp.update(zip(ref.TIMES, [obs(0,0,i,clock+1+i) for i in range(1,8)]))
            cp['audit_before'] = obs(1, 0, 0, audit)
            cp['audit_after'] = None
            cp.update(barrier=1, update=2, audit=1)
            if cp['audit_before'] is not None:
                if op(0):
                    cp.update(update=1, audit=2)
                else:
                    audit += 1
                    cp['audit_after'] = obs(1, 0, 1, audit)
                    cp.update(update=0, audit=0 if cp['audit_after'] is not None and cp['audit_after']>cp['audit_before'] else 1)
                    cp['barrier'] = 0 if cp['audit']==0 else 1
            locked = not op(1)
            ready = locked and not op(2)
            if ready and pending:
                data(pending)
                pending = b''
            if ready and not drain_fail and reserved:
                data(reserved)
                reserved=b''
                consumers=list(producers)
            for i, r in enumerate(d['rings']):
                cp['rings'][i] = dict(target=obs(6, r['id'], 0, producers[i]) if ready else None,
                                     reached=obs(7, r['id'], 0, consumers[i]) if ready and not drain_fail else None)
            if locked:
                op(3)
            cp['inventory'] = inventory if inventory<=2 else 1
            cp['reader_errors'] = obs(5, 0, 0, 0)
            cp['writer_errors'] = errors
            cp['settings'] = [obs(4, 0, i, v) if i<3 and (i<2 or d['tracing_applicable']) else None for i, v in enumerate(d['settings'])]
            cp['loss'] = []
            for family in ref.LOSS_FAMILIES:
                samples = [obs(2, cpu['id'], family, cpu['counters'][family]) for cpu in d['cpus']]
                cp['loss'].append(None if None in samples else sum(samples))
            cp['missing_wake'] = [obs(2, cpu['id'], 2, cpu['counters'][2]) for cpu in d['cpus']]
            cp['skips'] = [obs(3, p['id'], 0, p['skip']) for p in d['programs']]
            cp['prior_sync'] = dict(checkpoint=previous_cp, status=receipt_status, duration_ns=receipt_duration if previous_cp else None)
            reasons, cls = ref.writer_reasons(d, cp, history, writer_failed)
            cp.update(reasons=reasons, **{'class': cls})
            writer_failed |= cls==2
            for i, v in enumerate(cp['loss']+cp['skips']):
                if v is not None:
                    history['counters'][i] = v
            for i, r in enumerate(cp['rings']):
                for key, value in r.items():
                    if value is not None:
                        history['rings'][i][key] = value
            cp['B'] = len(raw)
            append(3 if reasons else 2, ref.encode_checkpoint(cp))
            errors += op(4)
            sync_fail = op(5)
            errors += sync_fail
            previous_cp = cp['B']
            receipt_status, receipt_duration = 2 if sync_fail else 1, obs(0,0,9,clock+10)-obs(0,0,8,clock+9)
            if during:
                data(during)
                during = b''
            # Retry a failed directory sync; never repeat a successful one.
            if not sync_fail and not directory_synced:
                directory_error = op(6)
                errors += directory_error
                directory_synced = not directory_error
            clock += 10
        elif code==3:
            errors += op(4)
            close_error = op(7)
            errors += close_error
            op(8)
            final = dict(close_status=2 if close_error else 1, write_errors=errors, data_end=len(raw),
                         record_count=len(stream)//64, stream_crc=zlib.crc32(stream),
                         prior_sync=dict(checkpoint=previous_cp, status=receipt_status,
                                         duration_ns=receipt_duration if previous_cp else None))
            append(4, ref.encode_final(final))
    return raw


def canonical(value):
    # Retain exact type identity, including bool/int and absent/null.
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def fixture_from_bytes(raw, ref):
    """Lossless R19 input representation for independent property transforms.

    Callers pass the input model's independent encoding, after exact comparison
    with writer bytes. This representation never repairs a candidate or oracle.
    """
    result=ref.read_bytes(raw)
    header,d,frames=ref.accepted_frames(raw,result)
    if header is None:
        raise ValueError('property input has no descriptor')
    d=copy.deepcopy(d)
    for key in ('capture_id','boot_id',*ref.DIGESTS):
        d[key]=d[key].hex()
    for program in d['programs']:
        program['digest']=program['digest'].hex()
    blocks=[]
    for frame in frames:
        kind,payload=frame['kind'],frame['payload']
        if kind==1:
            block=dict(type='DATA',records=[dict(zip(ref.S.FIELDS,row)) for row in ref.S.WIRE.iter_unpack(payload)])
        elif kind in (2,3):
            c=frame['cp']
            block=dict(type='CLEAN' if kind==2 else 'FAILED',W=c['W'],set={'/'+key:copy.deepcopy(value) for key,value in c.items()})
            if kind==3:
                block['reasons']=c['reasons']
                block['class']=('CLEAN','NOT_COMPLETED','PERSISTENT')[c['class']]
        else:
            cursor=ref.Cursor(payload)
            close=cursor.u(8)
            errors=cursor.sample()
            values=dict(data_end=cursor.u(64),record_count=cursor.u(64),stream_crc=cursor.u(32),prior_sync=ref.decode_receipt(cursor))
            block=dict(type='FINAL',close_status=('UNKNOWN','OK','ERROR')[close],write_errors=errors,set={'/'+k:v for k,v in values.items()})
        if 'set' in block:
            for key in ('B','previous_checkpoint','checkpoint','data_end','record_count','stream_crc'):
                block['set'].pop('/'+key,None)
            if '/prior_sync' in block['set']:
                value=block['set']['/prior_sync']
                default=dict(checkpoint=value['checkpoint'],status=1 if value['checkpoint'] else 0,duration_ns=1 if value['checkpoint'] else None)
                if value==default:
                    del block['set']['/prior_sync']
        blocks.append(block)
    f=dict(id='writer-property',description='independently encoded callback history',descriptor={'set':{'/'+k:v for k,v in d.items()}},blocks=blocks)
    if ref.fixture_bytes(f)!=raw:
        raise ValueError('property input is not lossless')
    return f
