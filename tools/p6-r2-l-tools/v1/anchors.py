#!/usr/bin/env python3
"""L_ANCHORS: every frozen lifetime anchor occurs exactly once in a candidate pure_life.c.

usage: anchors.py --candidate C --receipts patch-receipts.json [--controls]
                  [--expect-lifetime 74] [--expect-unique 74]
Selection (specification C): target src/core/pure_life.c, kind in
{patch, whole-source-substitution}, baseline_occurrences == 1 (integer);
the base64 'before' bytes are decoded and deduplicated; each must occur
exactly once (overlapping occurrences counted) in the candidate bytes.
success: last line  L_ANCHORS lifetime=<n> unique=<m>  (n = distinct anchors, m = those occurring once)
failure: one line   L_ANCHORS FAIL assertion=<NAME> detail=<...>  (exit 1; unreadable input exit 2)
No git, no compiler, no network. Python 3.11, standard library only.
"""
import argparse
import base64
import binascii
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

TARGET = 'src/core/pure_life.c'
KINDS = ('patch', 'whole-source-substitution')


class Fail(Exception):
    def __init__(self, assertion, detail):
        super().__init__(assertion)
        self.assertion = assertion
        self.detail = detail


def count_overlapping(hay, needle):
    n, i = 0, hay.find(needle)
    while i != -1:
        n += 1
        i = hay.find(needle, i + 1)
    return n


def select(receipts):
    """Return (selected_receipt_count, sorted list of distinct before-bytes)."""
    if not isinstance(receipts, list):
        raise Fail('RECEIPTS_FORMAT', 'receipts file is not a JSON list')
    chosen = []
    for k, r in enumerate(receipts):
        if not isinstance(r, dict):
            raise Fail('RECEIPTS_FORMAT', 'receipt %d is not an object' % k)
        if r.get('target') != TARGET or r.get('kind') not in KINDS:
            continue
        occ = r.get('baseline_occurrences')
        if type(occ) is not int or occ != 1:
            continue
        b = r.get('before')
        if not isinstance(b, str):
            raise Fail('RECEIPTS_FORMAT', 'receipt id=%s has no string before' % r.get('id'))
        try:
            raw = base64.b64decode(b, validate=True)
        except (binascii.Error, ValueError):
            raise Fail('RECEIPTS_FORMAT', 'receipt id=%s before is not base64' % r.get('id'))
        if not raw:
            raise Fail('RECEIPTS_FORMAT', 'receipt id=%s has an empty before' % r.get('id'))
        chosen.append(raw)
    return len(chosen), sorted(set(chosen))


def evaluate(cand, anchors):
    """Return list of (anchor_bytes, occurrences) for anchors that do not occur exactly once."""
    bad = []
    for a in anchors:
        c = count_overlapping(cand, a)
        if c != 1:
            bad.append((a, c))
    return bad


def describe(a):
    return 'anchor sha256=%s len=%d starts %r' % (hashlib.sha256(a).hexdigest()[:12], len(a), a[:48])


def check(cand, receipts, expect_lifetime, expect_unique):
    nsel, anchors = select(receipts)
    if not anchors:
        raise Fail('NO_ANCHORS', 'no receipt selected: anchor set is empty')
    bad = evaluate(cand, anchors)
    lifetime, unique = len(anchors), len(anchors) - len(bad)
    if bad:
        a, c = bad[0]
        name = 'ANCHOR_MISSING' if c == 0 else 'ANCHOR_DUPLICATE'
        raise Fail(name, '%d of %d anchors not exactly once; first: %s occurs %d times'
                   % (len(bad), lifetime, describe(a), c))
    if (expect_lifetime is not None and lifetime != expect_lifetime) or \
       (expect_unique is not None and unique != expect_unique):
        raise Fail('COUNT_MISMATCH', 'measured lifetime=%d unique=%d, expected lifetime=%s unique=%s'
                   % (lifetime, unique, expect_lifetime, expect_unique))
    return nsel, lifetime, unique


def fail_line(f):
    return 'L_ANCHORS FAIL assertion=%s detail=%s' % (f.assertion, f.detail.replace('\n', ' '))


def run_controls(cand_path, rec_path, cand, receipts, el, eu):
    ok_all, results = True, []
    nsel, anchors = select(receipts)

    def red(name, reason, trials):
        print('L_CONTROL anchors %s RED reason=%s trials=%d' % (name, reason, trials))

    def notred(name, why):
        nonlocal ok_all
        ok_all = False
        print('L_CONTROL anchors %s NOT_RED %s' % (name, why))

    # per-anchor in-process controls
    for name, reason in (('DELETE_EACH', 'ANCHOR_MISSING'), ('DUPLICATE_EACH', 'ANCHOR_DUPLICATE')):
        good = 0
        for a in anchors:
            if name == 'DELETE_EACH':
                i = cand.find(a)
                m = cand[:i] + cand[i + len(a):]
            else:
                m = cand + b'\n' + a + b'\n'
            hit = [(x, c) for x, c in evaluate(m, anchors) if x == a]
            want = 0 if name == 'DELETE_EACH' else None
            if hit and ((want == 0 and hit[0][1] == 0) or (want is None and hit[0][1] >= 2)):
                try:
                    check(m, receipts, el, eu)
                except Fail as f:
                    if f.assertion == reason:
                        good += 1
        if good == len(anchors):
            red(name, reason, good)
        else:
            notred(name, 'only %d of %d trials failed for the intended reason' % (good, len(anchors)))
    # empty candidate
    try:
        check(b'', receipts, el, eu)
        notred('EMPTY_CANDIDATE', 'passed')
    except Fail as f:
        red('EMPTY_CANDIDATE', f.assertion, 1) if f.assertion == 'ANCHOR_MISSING' else notred('EMPTY_CANDIDATE', 'reason=' + f.assertion)
    # receipt-set controls: dropping all receipts of one anchor / changing their occurrence field
    tgt = anchors[0]
    def ids(r):
        return r.get('target') == TARGET and r.get('kind') in KINDS and r.get('baseline_occurrences') == 1 and \
            base64.b64decode(r['before']) == tgt
    for name, mut in (('RECEIPT_DROPPED', lambda rs: [r for r in rs if not ids(r)]),
                      ('RECEIPT_OCCURRENCE_CHANGED', lambda rs: [dict(r, baseline_occurrences=18) if ids(r) else r for r in rs]),
                      ('RECEIPT_KIND_CHANGED', lambda rs: [dict(r, kind='concatenate') if ids(r) else r for r in rs]),
                      ('RECEIPT_TARGET_CHANGED', lambda rs: [dict(r, target='src/core/pure_waits.c') if ids(r) else r for r in rs])):
        try:
            check(cand, mut(receipts), el, eu)
            notred(name, 'passed')
        except Fail as f:
            red(name, f.assertion, 1) if f.assertion == 'COUNT_MISMATCH' else notred(name, 'reason=' + f.assertion)
    try:
        check(cand, [], el, eu)
        notred('NO_RECEIPTS', 'passed')
    except Fail as f:
        red('NO_RECEIPTS', f.assertion, 1) if f.assertion == 'NO_ANCHORS' else notred('NO_RECEIPTS', 'reason=' + f.assertion)
    # end-to-end: the real tool as a subprocess on files, exit code and last line
    tmp = tempfile.mkdtemp(prefix='anchors-controls-')
    try:
        for name, reason, m in (
                ('E2E_DELETE', 'ANCHOR_MISSING', cand[:cand.find(anchors[0])] + cand[cand.find(anchors[0]) + len(anchors[0]):]),
                ('E2E_DUPLICATE', 'ANCHOR_DUPLICATE', cand + b'\n' + anchors[-1] + b'\n')):
            p = os.path.join(tmp, name + '.c')
            with open(p, 'wb') as fh:
                fh.write(m)
            r = subprocess.run([sys.executable, '-B', os.path.abspath(__file__), '--candidate', p, '--receipts', rec_path]
                               + (['--expect-lifetime', str(el)] if el is not None else [])
                               + (['--expect-unique', str(eu)] if eu is not None else []),
                               capture_output=True, text=True)
            last = (r.stdout.strip().split('\n') or [''])[-1]
            if r.returncode == 1 and last.startswith('L_ANCHORS FAIL assertion=' + reason + ' '):
                red(name, reason, 1)
            else:
                notred(name, 'exit=%d last=%s' % (r.returncode, last))
        r = subprocess.run([sys.executable, '-B', os.path.abspath(__file__), '--candidate', os.path.join(tmp, 'absent.c'),
                            '--receipts', rec_path], capture_output=True, text=True)
        last = (r.stdout.strip().split('\n') or [''])[-1]
        if r.returncode == 2 and last.startswith('L_ANCHORS FAIL assertion=INPUT '):
            red('E2E_ABSENT_CANDIDATE', 'INPUT', 1)
        else:
            notred('E2E_ABSENT_CANDIDATE', 'exit=%d last=%s' % (r.returncode, last))
    finally:
        for fn in os.listdir(tmp):
            os.unlink(os.path.join(tmp, fn))
        os.rmdir(tmp)
    return ok_all


def main(argv):
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument('--candidate')
    ap.add_argument('--receipts')
    ap.add_argument('--controls', action='store_true')
    ap.add_argument('--expect-lifetime', type=int, default=74)
    ap.add_argument('--expect-unique', type=int, default=74)
    try:
        a, extra = ap.parse_known_args(argv)
    except SystemExit:
        a, extra = None, ['x']
    if a is None or extra or not a.candidate or not a.receipts:
        print('L_ANCHORS FAIL assertion=USAGE detail=usage: anchors.py --candidate C --receipts R [--controls]')
        return 2
    try:
        with open(a.candidate, 'rb') as fh:
            cand = fh.read()
        with open(a.receipts, 'rb') as fh:
            rbytes = fh.read()
        receipts = json.loads(rbytes)
    except (OSError, ValueError) as e:
        print('L_ANCHORS FAIL assertion=INPUT detail=cannot read or parse input: %s' % str(e).replace('\n', ' '))
        return 2
    try:
        nsel, lifetime, unique = check(cand, receipts, a.expect_lifetime, a.expect_unique)
    except Fail as f:
        print(fail_line(f))
        return 1
    print('L_ANCHORS_DETAIL receipts_selected=%d candidate_sha256=%s receipts_sha256=%s'
          % (nsel, hashlib.sha256(cand).hexdigest(), hashlib.sha256(rbytes).hexdigest()))
    if a.controls:
        if not run_controls(a.candidate, a.receipts, cand, receipts, a.expect_lifetime, a.expect_unique):
            print('L_ANCHORS FAIL assertion=CONTROLS detail=a control was not RED for its intended reason')
            return 1
    print('L_ANCHORS lifetime=%d unique=%d' % (lifetime, unique))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
