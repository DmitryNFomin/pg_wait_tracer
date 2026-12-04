"""Independent F R04 byte selection over K-accepted framing.

No K selector, F builder, F Snapshot, or F preprocessing is used here. K has
already decided frame acceptance. Its descriptor/checkpoint decoding primitives
are used only to expose accepted checkpoint metadata, never to choose records.
"""

import struct


WIRE = struct.Struct('<6Q3I2H')
FIELDS = ('ts', 'end', 'pre0', 'pre1', 'slp0', 'slp1',
          'pid', 'val', 'seq', 'kind', 'flags')
PROCESS = {1, 2, 20, 22, 30, 31, 32, 40, 41, 42, 50, 53, 54,
           60, 61, 62, 63, 64, 65, 66, 67, 68}
RUN = {69, 70, 71, 72, 73, 77, 78, 79}
SPANS = {20, 22, 53, 54, 61, 62, 63, 66, 68}


def stamp(record):
    return record['end'] if record['kind'] in SPANS else record['ts']


def walk(data, accepted, decoder):
    """Retain absolute byte positions and global ordinals, including duplicates."""
    if data is None or accepted['stream'] is None:
        return [], [], ('UNKNOWN', None)
    end = accepted['prefix']['end']
    position = int.from_bytes(data[12:16], 'little')
    descriptor = decoder.decode_descriptor(data[24:position - 4])
    records, checkpoints = [], []
    ordinal = previous = max_w = 0
    writer = ('UNKNOWN', None)
    while position < end:
        length, kind = struct.unpack_from('<IH', data, position)
        frame_end = position + length
        assert frame_end <= end
        payload = data[position + 40:frame_end - 4]
        if kind == 1:
            for offset in range(0, len(payload), 64):
                raw = payload[offset:offset + 64]
                records.append(dict(raw=raw, ordinal=len(records),
                                    position=position + 40 + offset,
                                    fields=dict(zip(FIELDS, WIRE.unpack(raw)))))
        elif kind in (2, 3):
            ordinal += 1
            checkpoint = None
            try:
                checkpoint = decoder.decode_checkpoint(payload, descriptor, kind,
                            ordinal, position, previous, max_w)
                max_w = checkpoint['W']
            except decoder.Schema:
                pass
            checkpoints.append(dict(ordinal=ordinal, kind=kind, b=position,
                                    end=frame_end, cp=checkpoint))
            previous = position
        elif kind == 4:
            cursor = decoder.Cursor(payload)
            close = cursor.u(8)
            errors = cursor.sample()
            writer = ({0: 'UNKNOWN', 1: 'OK', 2: 'ERROR'}[close], errors)
        position = frame_end
    assert position == end
    return records, checkpoints, writer


def terminal(kind, boundary=0):
    fields = [0] * 11
    fields[9], fields[10] = kind, 16
    if kind == 78:
        fields[0] = fields[1] = fields[3] = boundary
    return WIRE.pack(*fields)


def build(records, checkpoint=None, writer=('UNKNOWN', None)):
    """Return exact raw bytes and ordinal selection for a checkpoint or finish."""
    process, run, chosen = [], [], []
    for record in records:
        f = record['fields']
        if checkpoint is not None:
            if record['position'] + WIRE.size > checkpoint['b']:
                continue
            if f['kind'] in PROCESS and stamp(f) >= checkpoint['cp']['W']:
                continue
            if f['kind'] not in PROCESS | RUN:
                continue
        chosen.append(record)
        if f['kind'] in PROCESS:
            process.append(record['ordinal'])
        if f['kind'] in RUN:
            run.append(record['ordinal'])
    raw = b''.join(r['raw'] for r in chosen
                   if checkpoint is None or r['fields']['kind'] != 73)
    if checkpoint is not None:
        raw += terminal(73) + terminal(78, checkpoint['cp']['W'])
        writer = ('OK', 0)
    return dict(raw=raw, process=process, run=run, writer=writer)


def evaluate(selection, stream_evaluator, waits_evaluator, accounting_evaluator):
    """S precedes the point-pair guard; admitted W/A objects stay complete."""
    stream = stream_evaluator.validate_bytes(selection['raw'], *selection['writer'])
    out = dict(stream=stream, admission_reason=stream.get('reason'), waits=None,
               prepared=[])
    if stream['status'] != 'VALID':
        return out
    points = {1, 30, 31, 32, 50, 67}
    for lifetime in stream['lifetimes']:
        for r in lifetime['observations']:
            if (r['kind'] in points or r['kind'] == 68 and r['val'] in (1, 2)):
                if r['pre0'] != r['pre1'] or r['slp0'] != r['slp1']:
                    out['admission_reason'] = 'FIELD_COMBINATION'
                    return out
    waits = waits_evaluator.reconstruct(stream)
    out['waits'] = waits
    stop = next(r['ts'] for r in stream['run']['records'] if r['kind'] == 78)
    for lifetime, wait_lifetime in zip(stream['lifetimes'], waits['lifetimes']):
        prepared = accounting_evaluator.prepare_lifetime(lifetime, wait_lifetime, stop)
        out['prepared'].append(prepared)
    return out


def portable(value):
    """Lossless JSON view of internal reference objects, including tuple/sets."""
    if isinstance(value, bytes):
        return {'bytes_hex': value.hex()}
    if isinstance(value, dict):
        return {key: portable(item) for key, item in value.items()}
    if isinstance(value, set):
        return [portable(v) for v in sorted(value, key=repr)]
    if isinstance(value, (tuple, list)):
        return [portable(v) for v in value]
    return value
