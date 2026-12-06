"""Logical fixture boundary for pure-stream-v1 section 11 (no grammar checks)."""
import struct

FIELDS = ('ts', 'end', 'pre0', 'pre1', 'slp0', 'slp1',
          'pid', 'val', 'seq', 'kind', 'flags')
BITS = (64, 64, 64, 64, 64, 64, 32, 32, 32, 16, 16)
WIRE = struct.Struct('<6Q3I2H')
PAYLOAD = ('pre0', 'pre1', 'slp0', 'slp1')
MALFORMED = {'status': 'INVALID', 'reason': 'MALFORMED_INPUT'}


class Malformed(ValueError):
    def __init__(self, message, answer=None):
        super().__init__(message)
        self.answer = dict(MALFORMED if answer is None else answer)


def uint(value, bits):
    return type(value) is int and 0 <= value < 2**bits


def encode(scenario):
    """Return (record bytes, close status, final count), or raise Malformed.

    Never turn a logically unrepresentable fixture into altered wire evidence.
    Caller returns MALFORMED_INPUT without invoking the byte decoder.
    """
    if (not isinstance(scenario, dict)
            or not {'id', 'description', 'inputs', 'records'} <= scenario.keys()):
        raise Malformed('missing scenario member')
    inputs = scenario['inputs']
    if (not isinstance(inputs, dict)
            or not {'writer_close_status', 'writer_write_errors'} <= inputs.keys()):
        raise Malformed('missing writer evidence')
    close, errors = inputs['writer_close_status'], inputs['writer_write_errors']
    if (type(close) is not str or close not in ('OK', 'ERROR', 'UNKNOWN')
            or (errors is not None and not uint(errors, 64))):
        raise Malformed('invalid writer evidence')
    records = scenario['records']
    if not isinstance(records, list):
        raise Malformed('records must be a list')
    stream = bytearray()
    for given in records:
        if (not isinstance(given, dict) or 'kind' not in given
                or set(given) - set(FIELDS) - {'text'}):
            raise Malformed('invalid record fields')
        values = []
        for name, bits in zip(FIELDS, BITS):
            value = given.get(name, 0)
            if not uint(value, bits):
                raise Malformed('invalid unsigned field: ' + name)
            values.append(value)
        if 'text' in given:
            if (given['kind'] not in (70, 71, 72) or set(given) & set(PAYLOAD)
                    or type(given['text']) is not str):
                raise Malformed('invalid text shorthand')
            try:
                text = given['text'].encode('ascii')
            except UnicodeEncodeError as error:
                raise Malformed('text must be ASCII') from error
            if len(text) > 31 or b'\0' in text:
                raise Malformed('text must be short and NUL-free')
            values[2:6] = struct.unpack('<4Q', (text + b'\0').ljust(32, b'\0'))
        stream.extend(WIRE.pack(*values))
    return bytes(stream), close, errors


def fixture(records, close='OK', errors=0, name='generated'):
    return dict(id=name, description=name, inputs=dict(writer_close_status=close,
                writer_write_errors=errors), records=records)


def text(kind, category, phase, value):
    value = value.encode('ascii') if isinstance(value, str) else value
    value += b'\0'
    value += bytes((-len(value)) % 32)
    return [dict(kind=kind, val=category, flags=16|phase, end=i,
                 **dict(zip(PAYLOAD, struct.unpack('<4Q', value[i:i+32]))))
            for i in range(0, len(value), 32)]


def generated(seed, total):
    """Independent small-grid interleavings, not rescaled frozen fixtures.

    Generate grammar-valid records of every kind, resolve sequence order before
    shuffling physical delivery, then deliberately compose faults in half the
    histories. Raw starts and observation stamps vary independently for spans.
    No production/reference call or output is used to construct these inputs.
    """
    import random
    rng = random.Random(seed)
    kinds = (1, 20, 22, 30, 31, 32, 60, 61, 62, 63, 66, 67, 68)
    for number in range(total):
        rows = []
        stop = 5000
        for pid in rng.sample(range(1, 100000), rng.randint(1, 4)):
            lives = rng.randint(1, 3)
            for life in range(lives):
                base = 100*life+1
                has_exit = life < lives-1 or rng.choice((True, False))
                end_life = base+80
                positive = []
                for _ in range(rng.randint(0, 16)):
                    k = rng.choice(kinds)
                    at = base+rng.randint(1, 20)
                    start = rng.randint(base, at)
                    r = dict(kind=k, pid=pid, flags=16, ts=at, end=at)
                    if k == 1:
                        r.update(end=rng.getrandbits(64), val=rng.getrandbits(32))
                        r['flags'] |= rng.choice((0, 64))
                    elif k in (20, 22):
                        quality = rng.choice((0, 128, 256))
                        r.update(ts=start, val=0 if quality == 256 else
                                 rng.randint(1, 2**32-1) if k == 20 else 0x0a000000+rng.randrange(256))
                        r['flags'] |= quality | rng.choice((0, 512)) | (rng.choice((0, 4)) if k == 22 else 0)
                    elif k == 32:
                        r['val'] = rng.getrandbits(32)
                    elif k == 60:
                        hook = rng.randint(1, 6)
                        call = 232 if hook == 1 else rng.choice((17,18,295,296,426)) if hook in (2,6) else rng.choice((0,17,232))
                        injected = hook == 4 and rng.choice((True, False))
                        birth = not injected and rng.choice((True, False))
                        address = rng.randint(1, 1000)
                        r.update(end=address, slp1=address if hook != 6 else rng.getrandbits(64),
                                 pre0=2**64-14 if injected else 2**64-rng.randint(1, 4095),
                                 pre1=rng.getrandbits(64) if birth else rng.randint(1, 1000),
                                 slp0=rng.randrange(3)|(call<<8)|((rng.getrandbits(44)<<20) if hook in (1,2) else 0),
                                 val=hook|((2 if hook<=3 else 4 if hook<=5 else 6)<<8)|
                                     (0x20000 if injected else 0)|(0x80000 if birth else 0))
                        if injected:
                            r['val'] |= rng.choice((0,0x40000))
                    elif k == 61:
                        r.update(ts=start,val=1,pre0=rng.getrandbits(64),pre1=rng.randrange(100),slp0=rng.randrange(100))
                    elif k in (62,63):
                        r.update(ts=start,val=0 if k==62 else rng.randrange(0x0a000000))
                    elif k == 66:
                        r.update(ts=start,val=rng.randint(1,2**32-1),flags=48)
                        if rng.choice((True,False)):
                            r.update(val=0,flags=48|256)
                    elif k == 67:
                        r['val'] = rng.choice((17,18,232,295,296,426))
                    elif k == 68:
                        r.update(ts=start,val=1)
                    positive.append(r)
                if has_exit:
                    positive.append(dict(kind=50,pid=pid,ts=end_life,end=end_life,flags=16,val=rng.randrange(3)))
                    if positive and rng.choice((True,False)):
                        bound = dict(kind=rng.choice((61,66,68)),pid=pid,ts=base+1,end=end_life,flags=16)
                        if bound['kind'] == 66:
                            bound.update(flags=16|32|1024,val=1)
                        else:
                            bound['val'] = 2
                        positive.insert(0,bound)
                elif rng.choice((True,False)):
                    k = rng.choice((53,54,61,68))
                    positive.append(dict(kind=k,pid=pid,ts=base+1,end=stop,
                                         flags=16|32|2048 if k in (53,54) else 16,
                                         val=(1 if k==53 else 0x0a000001) if k in (53,54) else 3))
                positive.sort(key=lambda r:r['end'] if r['kind'] in (20,22,53,54,61,62,63,66,68) else r['ts'])
                for seq,r in enumerate(positive,1):
                    r['seq'] = seq
                    if seq == 1:
                        r['flags'] |= 8
                rows.extend(positive)
                for _ in range(rng.randint(0,10)):
                    k = rng.choice((2,40,41,42,64))
                    at = base+rng.randint(0,20)
                    r = dict(kind=k,pid=pid,ts=at,end=at,flags=0)
                    if k==2:
                        r.update(end=rng.getrandbits(64),val=rng.getrandbits(32))
                    elif k==40:
                        r['flags'] = rng.randrange(2)
                    elif k==64:
                        r.update(flags=16,val=rng.randrange(3),end=rng.getrandbits(64),
                                 pre0=rng.getrandbits(64),pre1=rng.getrandbits(64))
                    rows.append(r)
                    if rng.randrange(8)==0:
                        rows.append(dict(r))
        # Independent text streams are interleaved chunk by chunk with process
        # records and with one another; order within each key is preserved.
        streams = [rows]
        rng.shuffle(rows)
        for category,value in ((1,'1'),(3,rng.choice(('none','voluntary')))):
            for phase in rng.sample((1,2),rng.randint(1,2)):
                streams.append(text(71,category,phase,value))
                if rng.randrange(4)==0:
                    streams[-1] += text(71,category,phase,value)
        streams.append(text(71,2,1,bytes(rng.choice(b'abCD09') for _ in range(rng.choice((31,32,33,96,257))))))
        streams.append([dict(kind=70,flags=16,text='skip counter unavailable'),
                        dict(kind=73,flags=16,end=rng.getrandbits(64)),
                        dict(kind=77,flags=16,ts=stop,val=rng.randrange(13),end=rng.randrange(100)),
                        dict(kind=79,flags=16,ts=stop,end=stop)])
        mixed = []
        while streams:
            i = rng.randrange(len(streams))
            if streams[i]:
                mixed.append(streams[i].pop(0))
            else:
                del streams[i]
        if rng.randrange(3)==0:
            mixed.insert(0,dict(kind=71,val=4,flags=17,text='nice=-10;optin=1'))
        mixed.append(dict(kind=78,flags=16,ts=stop,end=stop,pre1=stop+1))
        close,errors = 'OK',0
        if number % 2:
            # Faults compose; no generator labels are accepted as coverage.
            for _ in range(rng.randint(1,4)):
                op = rng.randrange(12)
                i = rng.randrange(len(mixed))
                if op==0:
                    mixed[i]['flags'] = mixed[i].get('flags',0) | rng.choice((4,8,4096,32768))
                elif op==1:
                    mixed[i]['seq'] = rng.choice((0,1,2,2**32-1))
                elif op==2:
                    mixed.insert(rng.randrange(len(mixed)+1),dict(mixed[i]))
                elif op==3:
                    del mixed[i]
                elif op==4:
                    mixed[i]['ts'] = rng.choice((0,1,100,101,5000,2**64-1))
                elif op==5:
                    mixed[i]['end'] = rng.choice((0,32,100,101,5000,2**64-1))
                elif op==6:
                    mixed.append(dict(kind=72,flags=17,text='invalid '+str(number)))
                elif op==7:
                    mixed.insert(0,dict(kind=65,pid=rng.randint(1,100000),seq=1,flags=24,ts=1,val=1))
                elif op==8:
                    mixed.insert(0,dict(kind=69,flags=16,end=1,pre1=1))
                elif op==9:
                    close,errors = rng.choice(('OK','ERROR','UNKNOWN')),rng.choice((None,0,1,2**64-1))
                elif op==10:
                    mixed.insert(0,dict(kind=rng.choice((0,51,52,74,81,65535))))
                else:
                    mixed.insert(0,dict(kind=71,flags=17,val=1,text=rng.choice(('01','+1','-1','a',''))))
        yield fixture(mixed,close,errors,'random-'+str(number))


def terminal(failed=False):
    return dict(kind=78,flags=48 if failed else 16,ts=100,end=100,pre1=101,val=int(failed))


def point(pid=1, seq=1, stamp=1, first=True):
    return dict(kind=32,pid=pid,seq=seq,ts=stamp,end=stamp,flags=16|(8 if first else 0))


def priority_pairs():
    """Separating paired features for all adjacent S refusal priorities.

    Missing/duplicate terminal counts and duplicate/single-terminal position
    are mutually exclusive predicates; their pairs exercise count transitions.
    Other pairs retain the lower-priority fault when the higher one is removed.
    """
    reasons = ('MALFORMED_INPUT UNKNOWN_KIND RESERVED_FLAG FIELD_COMBINATION UNFINISHED '
               'TERMINAL_DUPLICATE TERMINAL_NOT_LAST WRITER_STATUS_UNKNOWN WRITER_CLOSE_FAILED '
               'WRITE_ERROR RUN_INVALID_RECORD ADMISSION_REFUSED PROGRAM_SKIPPED SETTINGS_CHANGED '
               'SETTING_UNSAFE TERMINAL_FAILED LIFETIME_AMBIGUOUS LIFETIME_STRUCTURE SEQUENCE_DUPLICATE '
               'SEQUENCE_REGRESSION SEQUENCE_GAP FIRST_FLAG').split()
    fault = {
        'UNKNOWN_KIND':[dict(kind=81)],
        'RESERVED_FLAG':[dict(kind=2,pid=10,flags=16,ts=1,end=1)],
        'FIELD_COMBINATION':[dict(kind=30,pid=11,seq=1,flags=24,ts=1,end=2)],
        'RUN_INVALID_RECORD':[dict(kind=72,flags=17,text='invalid')],
        'ADMISSION_REFUSED':[dict(kind=65,pid=12,seq=1,flags=24,ts=1,val=1)],
        'PROGRAM_SKIPPED':[dict(kind=69,flags=16,end=1,pre1=1)],
        'SETTINGS_CHANGED':text(71,3,1,'none')+text(71,3,2,'voluntary'),
        'SETTING_UNSAFE':text(71,3,1,'full'),
        'LIFETIME_AMBIGUOUS':[dict(kind=50,pid=20,seq=1,flags=24,ts=10,end=10)]*2,
        'LIFETIME_STRUCTURE':[dict(kind=66,pid=21,seq=1,flags=16|8|32|1024,ts=1,end=2,val=1),
                              dict(kind=50,pid=21,seq=2,flags=16,ts=3,end=3)],
        'SEQUENCE_DUPLICATE':[point(22)]*2,
        'SEQUENCE_REGRESSION':[point(23,1,2),point(23,2,1,False)],
        'SEQUENCE_GAP':[point(24,2,1,False)],
        'FIRST_FLAG':[point(25,1,1,False)],
    }
    def make(names):
        rows=[];close='OK';errors=0;failed='TERMINAL_FAILED' in names
        for name in names:
            rows += fault.get(name,[])
        if 'WRITER_STATUS_UNKNOWN' in names:
            errors=None
        if 'WRITER_CLOSE_FAILED' in names:
            close='ERROR'
        if 'WRITE_ERROR' in names:
            errors=1
        if 'UNFINISHED' not in names:
            rows.append(terminal(failed))
        if 'TERMINAL_DUPLICATE' in names:
            rows.append(terminal(failed))
        if 'TERMINAL_NOT_LAST' in names:
            rows.append(dict(kind=73,flags=16))
        return fixture(rows,close,errors)
    for high,low in zip(reasons,reasons[1:]):
        if high=='MALFORMED_INPUT':
            good=encode(make([low]))
            yield high,low,(good[0]+b'x',good[1],good[2]),good
        elif high=='UNFINISHED':
            yield high,low,encode(make([high])),encode(make([low]))
        else:
            yield high,low,encode(make([high,low])),encode(make([low]))


def prefix_settings(seed):
    """Later complete messages strictly shorter than their category's first."""
    import random
    rng = random.Random(seed)
    for category, first, later in ((1, b'11', b'1'), (3, b'voluntary', b'vol'),
                                    (1, b'1'*65, b'1'*32), (3, b'v'*97, b'v'*64)):
        for phase in (1, 2):
            for repeated_phase in (True, False):
                key_phase = phase if repeated_phase else 3-phase
                # The sort's start phase precedes stop. Keep the first message
                # longer in that order, independently of physical delivery.
                a = text(71, category, min(phase, key_phase), first)
                b = text(71, category, max(phase, key_phase), later)
                if key_phase == phase:
                    rows = a+b
                else:
                    rows = a+b if rng.randrange(2) else b+a
                # Start/stop category-2 chunks interleave without sharing keys.
                noise = text(71, 2, 1, bytes([65+category])*96)
                mixed = []
                for i in range(max(len(rows), len(noise))):
                    if i < len(rows):
                        mixed.append(rows[i])
                    if i < len(noise):
                        mixed.append(noise[i])
                yield category, fixture(mixed+[terminal()], name=f'prefix-{category}-{phase}-{repeated_phase}-{len(first)}')


def wide_stamps(seed):
    """Exercise uint64 stamp order in exit, raw-start, canonical and fallback keys."""
    import random
    rng = random.Random(seed)
    top = 2**64-1
    for number in range(12):
        pid = rng.randrange(1, 2**32)
        low = 1+number
        high = top-number
        rows = [point(pid, 1, low), point(pid, 2, high, False),
                dict(kind=2, pid=pid, ts=2**63, end=17, val=number)]
        if number % 3 == 1:
            # Exit extraction and lifetime assignment span the unsigned range.
            rows = [point(pid, 1, low),
                    dict(kind=50, pid=pid, seq=2, flags=16, ts=low+1, end=low+1),
                    point(pid, 1, high-1),
                    dict(kind=50, pid=pid, seq=2, flags=16, ts=high, end=high)]
        elif number % 3 == 2:
            # This requires the exceptional sequence pass, including duplicate
            # stamps far apart in the same seq key.
            rows = [point(pid, 1, low), point(pid, 2, low+1, False), point(pid, 1, high)]
        rng.shuffle(rows)
        yield fixture(rows+[dict(kind=78, flags=16, ts=top, end=top, pre1=top)], name='wide-'+str(number))


# Conditions are excluded only by these literal clauses in the closed table.
# Other lifetime faults can coexist on distinct pids, even when ambiguity makes
# one pid uninterpretable. Writer-status absence can coexist with close ERROR.
PRIORITY_EXCLUSIONS = (
    (frozenset(('UNFINISHED','TERMINAL_DUPLICATE')), ('No kind 78','More than one kind 78')),
    (frozenset(('UNFINISHED','TERMINAL_NOT_LAST')), ('No kind 78','The single kind 78 is not the last physical record')),
    (frozenset(('UNFINISHED','TERMINAL_FAILED')), ('No kind 78',"Terminal `val` is nonzero")),
    (frozenset(('TERMINAL_DUPLICATE','TERMINAL_NOT_LAST')), ('More than one kind 78','The single kind 78 is not the last physical record')),
)


def priority_stream(names, reverse=False):
    """Independent fault blocks, with two physical orders of movable evidence.

    Keep order inside a text key and the required single-terminal position.
    Writer inputs have no physical position. NOT_LAST and duplicate terminals
    themselves get opposite placements around the other blocks.
    """
    names=set(names)
    blocks = {
        'UNKNOWN_KIND':[dict(kind=81)],
        'RESERVED_FLAG':[dict(kind=2,pid=10,flags=16,ts=1,end=1)],
        'FIELD_COMBINATION':[dict(kind=40,pid=11,ts=1,end=2)],
        'RUN_INVALID_RECORD':text(72,0,1,'invalid'),
        'ADMISSION_REFUSED':[dict(kind=65,pid=12,seq=1,flags=24,ts=1,val=1)],
        'PROGRAM_SKIPPED':[dict(kind=69,flags=16,end=1,pre1=1)],
        'SETTINGS_CHANGED':text(71,3,1,'none')+text(71,3,2,'voluntary'),
        'SETTING_UNSAFE':text(71,1,1,'+1'),
        'LIFETIME_AMBIGUOUS':[dict(kind=50,pid=20,seq=1,flags=24,ts=10,end=10)]*2,
        'LIFETIME_STRUCTURE':[dict(kind=66,pid=21,seq=1,flags=16|8|32|1024,ts=1,end=2,val=1),
                              dict(kind=50,pid=21,seq=2,flags=16,ts=3,end=3)],
        'SEQUENCE_DUPLICATE':[point(22)]*2,
        'SEQUENCE_REGRESSION':[point(23,1,2),point(23,2,1,False)],
        'SEQUENCE_GAP':[point(24,2,1,False)],
        'FIRST_FLAG':[point(25,1,1,False)],
    }
    chunks=[blocks[name] for name in sorted(names) if name in blocks]
    if reverse:
        chunks.reverse()
        chunks=[list(reversed(c)) if all(r['kind'] not in (71,72) for r in c) else c for c in chunks]
    # Distinct diagnostic positions also distinguish delivery orders for pairs
    # made entirely of external or terminal facts.
    noise=[dict(kind=2,pid=90,ts=1,end=17),dict(kind=2,pid=90,ts=2,end=19)]
    rows=([noise[1]] if reverse else [noise[0]])+[r for c in chunks for r in c]+([noise[0]] if reverse else [noise[1]])
    unknown='WRITER_STATUS_UNKNOWN' in names
    close='ERROR' if 'WRITER_CLOSE_FAILED' in names else 'UNKNOWN' if unknown else 'OK'
    errors=None if unknown and close=='ERROR' else int('WRITE_ERROR' in names)
    end=terminal('TERMINAL_FAILED' in names)
    if 'WRITE_ERROR' in names:
        end['pre0']=1  # independent of an unavailable external count
    if 'UNFINISHED' not in names:
        if 'TERMINAL_DUPLICATE' in names:
            rows=([end]+rows+[dict(end)]) if reverse else rows+[end,dict(end)]
        elif 'TERMINAL_NOT_LAST' in names:
            rows=([end]+rows) if reverse else rows+[end,dict(kind=73,flags=16)]
        else:
            rows.append(end)
    data,close,errors=encode(fixture(rows,close,errors))
    if 'MALFORMED_INPUT' in names:
        data+=b'x'
    return data,close,errors


def priority_combinations(reasons):
    from itertools import combinations
    for size in (2,3):
        for names in combinations(reasons,size):
            impossible=[clauses for pair,clauses in PRIORITY_EXCLUSIONS if pair<=set(names)]
            yield names,impossible


def text_exit_stress(seed):
    """Wide interleaved text and long reuse chains; no expected answers here."""
    import random
    rng = random.Random(seed)
    for number in range(12):
        pid = rng.randrange(100, 100000)
        lives = 64 if number % 2 == 0 else 96
        points = [point(pid,1,10*i+1) for i in range(lives)]
        exits = [dict(kind=50,pid=pid,seq=2,flags=16,ts=10*i+4,end=10*i+4) for i in range(lives)]
        if number % 3 == 0:
            # Every exit arrives after its successor's first record.
            process = points+list(reversed(exits))
        elif number % 3 == 1:
            # Exits arrive before the first observation of their own lifetime.
            process = list(reversed(exits))+points
        else:
            process = points+exits
            rng.shuffle(process)
        # An exit with no prior record still creates a nonempty lifetime.
        process.insert(number,dict(kind=50,pid=pid+100000,seq=1,flags=24,ts=5,end=5))
        size = (31,32,33,4096)[number % 4]
        keys = [text(71,2,1,b'A'*size)+text(71,2,1,b'B'*(size+1)),
                text(71,2,2,b'C'*(size+2)),
                text(71,1,1,'1')+text(71,1,2,'1'),
                text(71,3,1,'voluntary')+text(71,3,2,'voluntary')]
        streams=[process]+keys;rows=[]
        while streams:
            i=rng.randrange(len(streams))
            rows.append(streams[i].pop(0))
            if not streams[i]:
                del streams[i]
        end=dict(kind=78,flags=16,ts=5000,end=5000,pre1=5001)
        valid=fixture(rows+[end],name='text-exit-stress-'+str(number))
        # Keep every valid chain as well as a duplicated-exit refusal and its
        # repair, so coverage cannot be supplied by a generator label alone.
        yield 'valid',valid
        duplicate=fixture(rows+[dict(exits[number % lives]),end],name='double-exit-'+str(number))
        yield 'double-exit',duplicate
    # Simultaneously open messages across kind, category and phase, including
    # repeated completed invalidations. Corrupt only the final terminator.
    for size in (32,33,4096):
        keys=[text(72,0,1,b'X'*size)+text(72,0,1,b'Y'*(size+1)),
              text(72,0,2,b'Z'*(size+2)),text(71,2,1,b'D'*(size+3)),text(71,2,2,b'E'*size)]
        rows=[]
        while any(keys):
            for key in keys:
                if key:
                    rows.append(key.pop(0))
        valid=fixture(rows+[terminal()],name='repeated-invalidations-'+str(size))
        yield 'invalid-text',valid
        # The last kind-72 chunk is a terminator. Dropping it leaves that
        # message open, which must beat the lower run-invalid refusal.
        broken=[dict(r) for r in rows]
        index=max(i for i,r in enumerate(broken) if r['kind']==72)
        del broken[index]
        yield 'unterminated',fixture(broken+[terminal()],name='open-invalidation-'+str(size))


def checkpoint_prefixes(seed, total):
    """Small independent histories with random W and physical DATA cut B."""
    import random
    rng = random.Random(seed)
    for number in range(total):
        rows = []
        for pid in rng.sample(range(1, 100000), rng.randint(1, 3)):
            count = rng.randint(1, 6)
            points = [point(pid, i+1, rng.randint(1, 40), i==0) for i in range(count)]
            if rng.randrange(3)==0:
                points[-1].update(kind=50, val=0)
            rng.shuffle(points)
            rows += points
        if rng.randrange(2):
            rows += text(71, 2, 1, bytes([65+number%26])*rng.choice((0,31,32,33,64)))
        if rng.randrange(2):
            rows.append(dict(kind=2,pid=100001,ts=rng.randint(1,40)))
        # Independent local faults, including each polarity of the first flag.
        if number%2:
            row = rng.choice(rows)
            op = rng.randrange(6)
            if op==0:
                row['flags'] = row.get('flags',0)^8
            elif op==1:
                row['kind'] = rng.choice((51,81,65535))
            elif op==2:
                row['flags'] = row.get('flags',0)|rng.choice((4096,32768))
            elif op==3:
                row['pid'] = 0
            elif op==4:
                row['seq'] = rng.choice((0,1,4))
            else:
                row['end'] = rng.randint(41,80)
        if rng.randrange(2):
            end = terminal(rng.randrange(8)==0)
            if rng.randrange(8)==0:
                end['pre0'] = 1
            rows.append(end)
        data,close,errors = encode(fixture(rows,rng.choice(('OK','ERROR','UNKNOWN')),rng.choice((0,1,None))))
        W = rng.choice((0,1,15,40,41,2**64-1,rng.randint(1,101)))
        cut = rng.randrange(len(rows)+1)
        yield f'random-prefix-{number}',data[:cut*64],close,errors,W


def checkpoint_pairs():
    """Named R08 distinctions and feature removals; inputs only, no oracle."""
    def given(rows, W=15, close='OK', errors=0):
        return (*encode(fixture(rows,close,errors)),W)
    # Four first-flag cases, including the reviewer's exact excluded exit.
    for inside in (False,True):
        at = 4 if inside else 181
        rows = [point(7,i,i, i==1) for i in range(1,4)] if inside else []
        good = dict(kind=50,pid=7,seq=4,flags=16,ts=at,end=at)
        bad = dict(good,flags=24)
        yield ('inside' if inside else 'excluded')+'_flag8_seq_not1',given(rows+[bad]),given(rows+[good])
        good = point(7,1,at)
        yield ('inside' if inside else 'excluded')+'_seq1_no_flag8',given([dict(good,flags=16)]),given([good])
    for label,bad,good in (
        ('excluded_kind',dict(kind=81,pid=7,ts=181),point(7,1,181)),
        ('excluded_field',dict(kind=32,pid=7,seq=1,flags=24,ts=181,end=182),point(7,1,181)),
        ('excluded_reserved',dict(point(7,1,181),flags=24|4096),point(7,1,181))):
        yield label,given([bad]),given([good])
    chunks = text(71,2,1,b'x'*32)
    yield 'R08_2_text_cut_by_B',given(chunks[:-1]),given(chunks)
    yield 'R08_2_text_complete_before_B',given(chunks),given(chunks[:-1])
    span = dict(kind=20,pid=7,seq=1,flags=24,ts=1,end=15,val=1)
    yield 'R08_3_strict_end_selection',given([span]),given([span],16)
    rows = [point(7,1,1),point(7,3,20,False)]
    yield 'R08_4_selection_only_sequence',given(rows),given(rows,21)
    yield 'R08_5_terminal_absent',given([],close='UNKNOWN',errors=None),given([terminal()],close='UNKNOWN',errors=None)
    yield 'R08_5_terminal_present',given([terminal()]),given([])
    yield 'R08_5_ignore_external_writer',given([terminal()],close='ERROR',errors=9),given([dict(terminal(),pre0=1)],close='ERROR',errors=9)
    stop = dict(kind=53,pid=7,seq=1,flags=24|32|2048,ts=1,end=20,val=1)
    yield 'R08_6_optional_terminal_dependency',given([stop],21),given([stop,terminal()],21)
    stop = dict(kind=66,pid=7,seq=1,flags=24|32|1024,ts=1,end=20,val=1)
    exit_record = dict(kind=50,pid=7,seq=2,flags=16,ts=21,end=21)
    yield 'R08_6_optional_exit_dependency',given([stop],22),given([stop,exit_record],22)


def loaded_block_cases():
    """Exceptional lifetimes separated by ordinary ranges in the records tape.

    Inputs only: expected verdicts are obtained from the stream reference.
    The first named case has 463 entries (48,152 bytes), within one 64-KiB
    block. The boundary cases also exhaust a partially consumed block.
    """
    for first, gap, tail, width in ((3,5,400,10), (3,1,400,12), (3,2,400,16),
                                    (3,5,0,10), (600,10,400,10), (620,5,400,10)):
        rows = []
        pid = 1
        def life(sequences):
            nonlocal pid
            rows.extend(point(pid, seq, at+1, seq == 1) for at, seq in enumerate(sequences))
            pid += 1
        life([1,3,2] + list(range(4,first+1)))
        for _ in range(gap):
            life(range(1,width+1))
        life([1,3,2,4,5,6,7,8,9,1])
        for _ in range(tail):
            life([1])
        name = f'loaded-skip-{first}-{gap}-{tail}-{width}'
        yield fixture(rows + [terminal()], name=name)
