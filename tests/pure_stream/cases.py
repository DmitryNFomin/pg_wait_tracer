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
