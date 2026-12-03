"""Frozen, hand-derived r4 witness fields over immutable historical answers.

See WITNESS-r4.md. This module never evaluates a reference or candidate.
"""
import copy
import hashlib
from pathlib import Path

from .protocol import equal, loads

ROOT = Path(__file__).parent
OVERLAY_PIN = 'a04a15057c2a15684092ecd40c8a39d8770fa8d1401066f40668c9f48a964b14'
BASE_PIN = 'ac1d5c0afc56c04d0a9efdf6112ac5669c0e4e8496b1273b431ee357f104f7e3'
# R06 gives one snapshot-wide diagnostic, including on earlier OK selectors.
PERMITTED = {'w1': 2, 'w1d': 2, 'w15': 2, 'w16': 3, 'w6': 3, 'w7': 2}


def load():
    paths = sorted((ROOT / 'witnesses').glob('*.answers.json'))
    digest = hashlib.sha256()
    for path in paths:
        digest.update(path.name.encode() + b'\0' + path.read_bytes())
    equal(19, len(paths), 'historical answer inventory')
    equal(BASE_PIN, digest.hexdigest(), 'historical answers immutable')
    payload = (ROOT / 'witness-r4.json').read_bytes()
    equal(OVERLAY_PIN, hashlib.sha256(payload).hexdigest(), 'independent r4 witness overlay')
    rows = loads(payload)
    expected = {(short, f'0/{i}') for short, count in PERMITTED.items() for i in range(1, count + 1)}
    seen = set()
    for row in rows:
        equal(['key', 'scenario', 'witness_record'], sorted(row), 'closed witness overlay row')
        token = row['scenario'].split('-')[0], row['key']
        equal(True, token in expected and token not in seen, 'exact permitted witness identity')
        equal(True, row['witness_record'] is None or type(row['witness_record']) is int,
              'typed witness overlay')
        seen.add(token)
    equal(expected, seen, 'complete independent witness overlay')
    return rows


def compose(fixture, historical):
    composed = copy.deepcopy(historical)
    for row in load():
        if row['scenario'] == fixture['id']:
            obj = composed[row['key']]
            equal(fixture['id'], obj['scenario'], 'overlay scenario identity')
            equal(row['key'], obj['key'], 'overlay object identity')
            equal(True, 'witness_record' in obj, 'overlay cannot introduce a field')
            obj['witness_record'] = row['witness_record']
    return composed
