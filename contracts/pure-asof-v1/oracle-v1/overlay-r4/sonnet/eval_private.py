#!/usr/bin/env python3
# Private evaluator, revision 1, written from the supplied contracts only (stdlib).
# Supports record kinds 1, 20, 22, 60, 61, 73, 78 (and generic stamps/pairs of others).
import json, os, sys, copy

HERE = os.path.dirname(os.path.abspath(__file__))
PROC = {1,2,20,22,30,31,32,40,41,42,50,53,54,60,61,62,63,64,65,66,67,68}
ENDSTAMP = {20,22,53,54,61,62,63,66,68}
EVID = {1,20,22,30,31,32,50,53,54,61,62,63,66,67,68}
FIELDS = ['ts','end','pre0','pre1','slp0','slp1','pid','val','seq','kind','flags']

def obs_stamp(r):
    return r['end'] if r['kind'] in ENDSTAMP else r['ts']

def expand(rec):
    r = {f: 0 for f in FIELDS}
    r.update(rec)
    return r

# ---------------- parsing ----------------
def parse(scn, n):
    blocks = scn['container']['blocks'][:n]
    recs = []; frames = []; ck = 0
    for i, b in enumerate(blocks):
        if b['type'] == 'DATA':
            for x in b['records']:
                r = expand(x); r['ord'] = len(recs); recs.append(r)
        elif b['type'] in ('CLEAN', 'FAILED'):
            ck += 1
            assert b['type'] == 'CLEAN'
            frames.append({'type': 'CLEAN', 'ordinal': ck, 'W': b['W'], 'nrec': len(recs)})
        elif b['type'] == 'FINAL':
            frames.append({'type': 'FINAL', 'close': b['close_status'], 'errors': b['write_errors'], 'nrec': len(recs)})
    return recs, [f for f in frames if f['type'] == 'CLEAN'], [f for f in frames if f['type'] == 'FINAL']

# ---------------- S (subset) ----------------
def lifetimes_of(recs):
    exits = {}
    for r in recs:
        if r['kind'] == 50: exits.setdefault(r['pid'], []).append(r['ts'])
    for p in exits: exits[p].sort()
    lt = {}
    for r in recs:
        if r['kind'] in PROC:
            idx = sum(1 for e in exits.get(r['pid'], []) if e < r['ts'])
            lt.setdefault((r['pid'], idx), []).append(r)
    return lt, exits

def s_validate(recs, close, errors, skip_final=False):
    """recs: list in physical order. returns None if VALID else reason."""
    for r in recs:
        k = r['kind']
        if k in PROC and r['pid'] <= 0: return 'FIELD_COMBINATION'
        if k in (20,22,61,66,68) and not (0 < r['ts'] <= r['end']): return 'FIELD_COMBINATION'
    t = [r for r in recs if r['kind'] == 78]
    if not skip_final:
        if not t: return 'UNFINISHED'
        if len(t) > 1: return 'TERMINAL_DUPLICATE'
        if recs[-1]['kind'] != 78: return 'TERMINAL_NOT_LAST'
        if close == 'UNKNOWN' or errors is None: return 'WRITER_STATUS_UNKNOWN'
        if close == 'ERROR': return 'WRITER_CLOSE_FAILED'
        if errors > 0 or t[0]['pre0'] > 0: return 'WRITE_ERROR'
        if t[0]['val'] != 0: return 'TERMINAL_FAILED'
    lt, exits = lifetimes_of(recs)
    for (pid, idx), rs in lt.items():
        seqd = [r for r in rs if r['seq'] > 0]
        seqs = [r['seq'] for r in seqd]
        if len(set(seqs)) != len(seqs): return 'SEQUENCE_DUPLICATE'
        for a in seqd:
            for b in seqd:
                if a['seq'] < b['seq'] and obs_stamp(a) > obs_stamp(b): return 'SEQUENCE_REGRESSION'
        if seqs and sorted(seqs) != list(range(1, len(seqs) + 1)): return 'SEQUENCE_GAP'
        for r in seqd:
            if (r['seq'] == 1) != bool(r['flags'] & 8): return 'FIRST_FLAG'
    return None

PAIR_KINDS_GUARD = {1,30,31,32,50,67}
def guard_ok(recs):
    for r in recs:
        if r['kind'] in PAIR_KINDS_GUARD or (r['kind'] == 68 and r['val'] in (1,2)):
            if r['pre0'] != r['pre1'] or r['slp0'] != r['slp1']: return False
    return True

# ---------------- K (subset) ----------------
def k_eval(recs, frames):
    """returns dict(inval:{ord}, diag:(reason, attempt, witness) or None)"""
    faults = []  # (attempt, prio, witness, reason)
    for c in frames:
        cut_before = [r for r in recs if r['ord'] < c['nrec']]
        for r in recs:
            if r['kind'] in PROC and r['ord'] >= c['nrec']:
                if obs_stamp(r) < c['W']:
                    faults.append((c['ordinal'], 2, r['ord'], 'LATE_RECORD'))
                if r['kind'] == 68 and r['ts'] < c['W']:
                    faults.append((c['ordinal'], 2, r['ord'], 'ADDRESS_GAP'))
        for r in recs:
            if r['kind'] == 68 and r['ord'] < c['nrec'] and r['ts'] < c['W']:
                faults.append((c['ordinal'], 2, r['ord'], 'ADDRESS_GAP'))
        sel = k_cut(recs, c)[0]
        if s_validate_cut(sel): faults.append((c['ordinal'], 3, None, 'STREAM_PREFIX_INVALID'))
    if not faults: return {'inval': set(), 'diag': None}
    low = min(f[0] for f in faults)
    cand = [f for f in faults if f[0] == low]
    cand.sort(key=lambda f: (f[1], f[2] if f[2] is not None else -1, 0 if f[3] == 'LATE_RECORD' else 1))
    f = cand[0]
    inval = {c['ordinal'] for c in frames if c['ordinal'] >= low}
    return {'inval': inval, 'diag': (f[3], f[0], f[2])}

def k_cut(recs, c):
    sel = []
    for r in recs:
        if r['ord'] >= c['nrec']: continue
        if r['kind'] in PROC:
            if obs_stamp(r) < c['W']: sel.append(r)
        else:
            sel.append(r)
    return sel, None

def s_validate_cut(sel):
    return s_validate([r for r in sel], None, None, skip_final=True)

# ---------------- derived stream ----------------
def derive(recs, c):
    sel, _ = k_cut(recs, c)
    sel = [r for r in sel if r['kind'] != 73]
    sel = sel + [expand({'kind': 73, 'flags': 16}), expand({'kind': 78, 'flags': 16, 'ts': c['W'], 'end': c['W'], 'pre1': c['W']})]
    for i, r in enumerate(sel): r.setdefault('ord', None)
    return sel

# ---------------- W + A projection (kinds 1, 61 only) ----------------
class Unsupported(Exception): pass

def pair_of(r):
    return (r['pre0'], r['slp0'])

LENIENT = False
def project(sel, mode, Wc=None, Sc=None, has_ckpt_attempts=False, final_latch_stopped=False, restore=None):
    """sel: list of records incl. run records. mode 'ckpt' or 'fin'."""
    term = [r for r in sel if r['kind'] == 78][-1]
    T = term['ts']
    wake = [r for r in sel if r['kind'] == 73]
    if len(wake) == 0: wstate = 'absent'
    elif len(wake) > 1: wstate = 'multiple' if True else None
    else: wstate = 'zero' if wake[0]['end'] == 0 else 'positive'
    if any(w['end'] > 0 for w in wake): wpos = True
    else: wpos = False
    lt, exits = lifetimes_of([r for r in sel if r['kind'] in PROC])
    out = []
    for key in sorted(lt):
        try:
            out.append(proj_life(key, lt[key], exits, mode, Wc, Sc, T, wstate, wpos, has_ckpt_attempts, final_latch_stopped))
        except Unsupported:
            if not LENIENT: raise
            return {'lives': [], 'mode': mode, 'Wc': Wc, 'Sc': Sc, 'T': T}
    return {'lives': out, 'mode': mode, 'Wc': Wc, 'Sc': Sc, 'T': T}

def proj_life(key, rs, exits, mode, Wc, Sc, T, wstate, wpos, has_ck, latch_stopped):
    pid, idx = key
    for r in rs:
        if r['kind'] not in (1, 61, 20):
            raise Unsupported(r['kind'])
    ex = exits.get(pid, [])
    exit_ns = ex[idx] if idx < len(ex) else None
    bound = Wc if mode == 'ckpt' else T
    b = bound if exit_ns is None else min(bound, exit_ns)
    seqd = [r for r in rs if r['seq'] > 0]
    h = obs_stamp(max(seqd, key=lambda r: r['seq'])) if seqd else None
    ev = [r['ts'] for r in rs if r['kind'] in EVID and r['ts'] <= b]
    a = min(ev) if ev else None
    closed = exit_ns is not None and mode == 'ckpt' and exit_ns <= (Wc if Wc else 0)
    L = {'pid': pid, 'idx': idx, 'h': h, 'a': a, 'b': b, 'exit': exit_ns, 'closed': closed}
    # W observations
    for r in rs:
        if r['kind'] == 20: raise Unsupported('call projection')
    k1 = sorted([r for r in rs if r['kind'] == 1], key=lambda r: (r['ts'], r['seq']))
    k61 = [r for r in rs if r['kind'] == 61]
    barriers = {}
    for r in k61: barriers.setdefault(r['ts'], []).append(r)
    events = []
    for ts, bl in barriers.items(): events.append((ts, 0, 0, 'B', bl))
    first = k1[0] if k1 else None
    for r in k1:
        if any(x['ts'] <= r['ts'] < x['end'] for x in k61): continue
        events.append((r['ts'], 1, r['seq'], 'S', r))
    events.sort(key=lambda e: e[:3])
    state = 'unknown'; frag = None; obs = []
    def mk_closed(f, c, closing):
        s = f['start']
        return {'id': f['id'], 'kind': 'store_wait', 'word': f['word'], 'word_status': 'store', 'timing_source': 'store_probe',
                'ownership': 'store', 'call_family': 'none', 'syscall': None, 'observed_at': f['t'], 'start': s, 'end': c,
                'end_upper': None, 'duration': c - s if s is not None else None, 'end_status': 'observed',
                'episode': f['id'], 'sources': sorted(set(f['src'] + [closing])), 'notes': [] if s is not None else ['first_store_start_unknown'],
                'support': (f['t'], c)}
    for ts, _, _, typ, x in events:
        if typ == 'B':
            if frag:
                seqs = [y['seq'] for y in x]
                obs.append({'id': frag['id'], 'kind': 'diagnostic', 'word': frag['word'], 'word_status': 'store',
                            'timing_source': 'store_probe', 'ownership': 'unknown', 'call_family': 'none', 'syscall': None,
                            'observed_at': frag['t'], 'start': frag['start'], 'end': None, 'end_upper': None, 'duration': None,
                            'end_status': 'unobserved', 'episode': frag['id'], 'sources': sorted(set(frag['src'] + seqs)),
                            'notes': (['first_store_start_unknown'] if frag['start'] is None else []) + ['store_coverage_lost'],
                            'support': (frag['t'], ts), 'barrier_ts': ts})
            frag = None; state = 'unknown'
        else:
            r = x
            if r['val'] == 0:
                if frag:
                    obs.append(mk_closed(frag, r['ts'], r['seq']))
                    frag = None
                state = 'zero'
            else:
                if frag and frag['word'] == r['val']:
                    frag['src'].append(r['seq'])
                else:
                    if frag:
                        obs.append(mk_closed(frag, r['ts'], r['seq']))
                        frag = {'id': r['seq'], 'word': r['val'], 't': r['ts'], 'start': r['ts'], 'src': [frag['src'][0] * 0 + r['seq'], 0]}
                        frag['src'] = [r['seq']]
                        # changed word closing store belongs to both fragments' sources
                        obs[-1]['sources'] = sorted(set(obs[-1]['sources']))
                        frag['src'] = [r['seq']]
                        frag['src'].append(r['seq'])
                        frag['src'] = sorted(set(frag['src']))
                        state = 'frag'
                    elif state == 'zero':
                        frag = {'id': r['seq'], 'word': r['val'], 't': r['ts'], 'start': r['ts'], 'src': [r['seq']]}
                        state = 'frag'
                    else:
                        raise Unsupported('nonzero from unknown state')
    if frag:
        raise Unsupported('trailing fragment')
    L['obs'] = sorted(obs, key=lambda o: o['id'])
    # supports
    masks_orig = [(r['ts'], r['end']) for r in k61]
    L['masks'] = masks_orig
    unc = []
    for o in L['obs']:
        if o['kind'] == 'diagnostic':
            unc.append((o['support'][0], o['support'][1], 'end_unobserved', o['word']))
        elif not (o['kind'] == 'store_wait' and o['ownership'] == 'store' and o['duration'] is not None):
            raise Unsupported('uncertainty kind')
    named = [(o['support'][0], o['support'][1], o['word']) for o in L['obs'] if o['kind'] == 'store_wait']
    # snapshots
    snaps = {}
    for r in rs:
        if r['kind'] == 1:
            snaps.setdefault(r['ts'], set()).add((r['pre0'], r['slp0']))
    if a is None:
        L['envelope'] = None; L['segs'] = []
    else:
        snaps = {s: p for s, p in snaps.items() if a <= s <= b}
        bset = {a, b}
        for (s, e, _, _) in unc:
            for v in (s, e):
                if a <= v <= b: bset.add(v)
        for (s, e, _) in named:
            for v in (s, e):
                if a <= v <= b: bset.add(v)
        for (s, e) in masks_orig:
            for v in (s, e):
                if a <= v <= b: bset.add(v)
        for o in L['obs']:
            if 'barrier_ts' in o and a <= o['barrier_ts'] <= b: bset.add(o['barrier_ts'])
        for s in snaps: bset.add(s)
        if mode == 'ckpt' and not closed and h is not None and a <= h <= b: bset.add(h)
        bl = sorted(bset)
        segs = []
        for s, e in zip(bl, bl[1:]):
            # A class
            if any(ms < e and s < me for ms, me in masks_orig if True) and any(ms <= s and e <= me for ms, me in masks_orig):
                cls, word, cause = 'uncovered', None, None
            else:
                cov = [u for u in unc if u[0] <= s and e <= u[1]]
                if cov:
                    cls = 'ownership_not_established'
                    prio = ['ownership_conflict', 'end_unobserved', 'start_unknown', 'end_bounded', 'open_at_stop']
                    cause = min((u[2] for u in cov), key=prio.index)
                    ws = {u[3] for u in cov}
                    word = ws.pop() if len(ws) == 1 else None
                else:
                    nm = [n for n in named if n[0] <= s and e <= n[1] and n[1] > n[0]]
                    if nm:
                        cls, word, cause = 'named_wait', nm[0][2], None
                    else:
                        cls, word, cause = 'outside_wait', None, None
            seg = {'start': s, 'end': e, 'aclass': cls, 'class': cls, 'word': word, 'cause': cause, 'final': True}
            # snapshot reasons
            reasons = set()
            if cls == 'uncovered': reasons.add('UNCOVERED')
            if cls == 'ownership_not_established': reasons.add('OWNERSHIP_NOT_ESTABLISHED')
            ps, pe = snaps.get(s), snaps.get(e)
            if ps is None or pe is None: reasons.add('MISSING_SNAPSHOT')
            if (ps is not None and len(ps) > 1) or (pe is not None and len(pe) > 1): reasons.add('SNAPSHOT_CONFLICT')
            trip = None
            if ps is not None and pe is not None and len(ps) == 1 and len(pe) == 1:
                (P0, S0), (P1, S1) = list(ps)[0], list(pe)[0]
                if P1 < P0 or S1 < S0: reasons.add('TOTAL_REGRESSION')
                else:
                    dP, dS = P1 - P0, S1 - S0
                    if dP + dS > e - s: reasons.add('OFFCPU_EXCEEDS_SEGMENT')
                    else: trip = (e - s - dP - dS, dP, dS)
            if wstate == 'absent': reasons.add('MISSING_WAKE_COUNTER')
            if wstate == 'multiple': reasons.add('MULTIPLE_WAKE_COUNTERS')
            if wpos: reasons.add('MISSING_WAKE')
            seg['areasons'] = reasons; seg['trip'] = trip
            segs.append(seg)
        # O1 / O2 / O6
        for seg in segs:
            R = set(seg['areasons'])
            if mode == 'ckpt':
                if (not closed and (h is None or seg['start'] >= h)):
                    seg['class'] = 'pending' if seg['aclass'] != 'uncovered' else 'uncovered'
                    if seg['class'] == 'pending':
                        seg['word'] = None; seg['cause'] = 'NO_RECORD_SINCE_H'
                seg['final'] = (seg['class'] != 'pending') and (h is not None or closed) and (closed or seg['end'] <= h)
                if seg['class'] == 'pending': R.add('ASOF_PENDING')
                if not closed and (h is None or seg['end'] >= h): R.add('ASOF_HORIZON')
                if Sc is None or seg['end'] >= Sc: R.add('ASOF_SPLIT_NOT_CHECKED')
            else:
                seg['final'] = True
                if has_ck and latch_stopped: R.add('ASOF_SPLIT_NOT_CHECKED')
            seg['reasons'] = R
        L['segs'] = segs
        L['envelope'] = (a, b)
    # counts candidates
    cands = []
    for o in L['obs']:
        if o['kind'] == 'store_wait':
            sup = o['support']
            inter = any(max(sup[0], ms) < min(sup[1], me) for ms, me in masks_orig)
            if o['ownership'] == 'store' and o['duration'] is not None and not inter:
                cands.append(('completed', o['word'], o['end'], o['id']))
            else:
                cands.append(('unattributed', None, o['end'], o['id']))
        elif o['kind'] == 'diagnostic':
            cands.append(('ends_not_observed', None, o['barrier_ts'], o['id']))
    L['cands'] = cands
    L['quals'] = []
    return L

# ---------------- figures ----------------
ZERO = {'on_cpu_ns': 0, 'run_queue_ns': 0, 'asleep_ns': 0}
NULL3 = {'on_cpu_ns': None, 'run_queue_ns': None, 'asleep_ns': None}
def tr(t): return {'on_cpu_ns': t[0], 'run_queue_ns': t[1], 'asleep_ns': t[2]}

def sched(items):
    """items: list of (clipped, whole, trip or None, reasons)"""
    Ltot = sum(i[0] for i in items)
    sp = [i for i in items if i[2] is not None]
    split_ns = sum(i[1] for i in sp)
    ns = Ltot - split_ns
    if split_ns > 0:
        meas = tr((sum(i[2][0] for i in sp), sum(i[2][1] for i in sp), sum(i[2][2] for i in sp)))
    elif Ltot > 0: meas = dict(NULL3)
    else: meas = dict(ZERO)
    tot = dict(meas) if ns == 0 else dict(NULL3)
    reasons = sorted(set().union(*[i[3] for i in items if i[2] is None and i[0] > 0])) if items else []
    return {'split_ns': split_ns, 'not_split_ns': ns, 'measured': meas, 'total': tot, 'reasons': reasons}

def figure_life(L, win, mode, restore_info=None):
    l, r = win
    a = L['a']; b = L['b']
    if a is None: wn = 0
    else: wn = max(0, min(r, b) - max(l, a))
    cov = {'start_ns': a, 'end_ns': b, 'end_kind': ('checkpoint' if mode == 'ckpt' and not (L['exit'] is not None and L['exit'] <= b and L['closed']) else ('exit' if L['exit'] is not None and L['exit'] <= b else ('stop' if mode == 'fin' else 'checkpoint'))),
           'window_ns': wn, 'outside_envelope_ns': (r - l) - wn, 'reason': None if a is not None else 'NO_ACCOUNTING_EVIDENCE'}
    segs_out = []; contrib = []
    for sg in L['segs']:
        cs, ce = max(sg['start'], l), min(sg['end'], r)
        if ce <= cs: continue
        R = set(sg['reasons'])
        trip = sg['trip']
        if (ce - cs) < (sg['end'] - sg['start']): R.add('WINDOW_CUT')
        if mode == 'fin' and restore_info is not None:
            pass
        split = trip if not R else None
        so = {'start_ns': sg['start'], 'end_ns': sg['end'], 'clipped_start_ns': cs, 'clipped_end_ns': ce, 'class': sg['class'],
              'word': sg['word'], 'cause': sg['cause'], 'final': sg['final'], 'split': tr(split) if split else None,
              'split_reasons': sorted(R) if not split else []}
        segs_out.append(so)
        contrib.append({'class': sg['class'], 'word': sg['word'], 'clip': ce - cs, 'whole': sg['end'] - sg['start'], 'trip': split,
                        'reasons': R if not split else set(), 'final': sg['final']})
    return cov, segs_out, contrib

def zero6(): return {'completed_waits': 0, 'point_events': 0, 'unclassified_calls': 0, 'ends_not_observed': 0, 'open_at_stop': 0, 'unattributed_completions': 0}

def count_life(L, win, mode, h):
    l, r = win; b = L['b']
    words = sorted({o['word'] for o in L['obs'] if isinstance(o['word'], int)})
    named = {w: {'observed': {'completed_waits': 0, 'point_events': 0}, 'final': {'completed_waits': 0, 'point_events': 0}} for w in words}
    six = {'observed': zero6(), 'final': zero6()}
    for (cat, w, t, oid) in L['cands']:
        if not (l <= t < r and t <= b): continue
        if mode == 'fin' or L['closed']: fin = True
        else: fin = (h is not None and t < h)
        for which in (['observed', 'final'] if fin else ['observed']):
            if cat == 'completed':
                named[w][which]['completed_waits'] += 1
            elif cat == 'unattributed': six[which]['unattributed_completions'] += 1
            elif cat == 'ends_not_observed': six[which]['ends_not_observed'] += 1
    for which in ('observed', 'final'):
        six[which]['completed_waits'] = sum(named[w][which]['completed_waits'] for w in words)
        six[which]['point_events'] = sum(named[w][which]['point_events'] for w in words)
    return words, named, six

STRUCT = ['unclassified_kernel_call', 'ownership_not_established', 'outside_wait', 'uncovered', 'pending']

def rows_from(contrib, words, named_counts):
    rows = []
    def mk(cls, w):
        cs = [c for c in contrib if c['class'] == cls and (cls != 'named_wait' or c['word'] == w)]
        ns = sum(c['clip'] for c in cs); fin = sum(c['clip'] for c in cs if c['final'])
        sc = sched([(c['clip'], c['whole'], c['trip'], c['reasons']) for c in cs])
        return {'class': cls, 'word': w if cls == 'named_wait' else None, 'ns': ns, 'final_ns': fin, 'scheduler': sc,
                'counts': copy.deepcopy(named_counts[w]) if cls == 'named_wait' else None}
    for w in words: rows.append(mk('named_wait', w))
    for c in STRUCT: rows.append(mk(c, None))
    return rows

# ---------------- observation lifetime ----------------
def obs_life(L, mode):
    h = L['h']
    ann_pending = (mode == 'ckpt' and not L['closed'])
    def fact(v, strict_below=None):
        if v is None: return {'value': None, 'state': 'UNAVAILABLE'}
        if mode == 'fin' or L['closed']: return {'value': v, 'state': 'FINAL'}
        return {'value': v, 'state': 'FINAL' if (h is not None and v < h) else 'PENDING'}
    obs = []
    for o in L['obs']:
        if o['duration'] is None: dur = {'value': None, 'state': 'UNAVAILABLE'}
        elif mode == 'fin' or L['closed']: dur = {'value': o['duration'], 'state': 'FINAL'}
        else:
            dur = {'value': o['duration'], 'state': 'FINAL' if (h is not None and o['start'] < h and o['end'] < h) else 'PENDING'}
        lab = []
        if ann_pending: lab.append('ANNOTATION_PENDING')
        if o['word'] is None: lab.append('WORD_UNKNOWN')
        if o['kind'] == 'store_wait' or o['kind'] == 'diagnostic':
            if o['start'] is None: lab.append('START_NOT_OBSERVED')
        obs.append({'id': o['id'], 'kind': o['kind'], 'word': o['word'], 'word_status': o['word_status'],
                    'timing_source': o['timing_source'], 'ownership': o['ownership'], 'call_family': o['call_family'],
                    'syscall': o['syscall'], 'observed_at_ns': o['observed_at'], 'start': fact(o['start']), 'end': fact(o['end']),
                    'end_upper': fact(o['end_upper']), 'duration': dur, 'end_status': o['end_status'],
                    'annotation': {'episode': o['episode'], 'source_seqs': o['sources'], 'notes': o['notes']},
                    'labels': sorted(lab)})
    return {'pid': L['pid'], 'lifetime_index': L['idx'], 'horizon_ns': h, 'exit_ns': L['exit'], 'qualifications': sorted(L['quals']),
            'annotation_state': 'PENDING' if ann_pending else 'FINAL', 'observations': obs}

def figure_all(proj, win):
    mode = proj['mode']
    lives = []; allcontrib = []; allwords = set(); totnamed = {}; tsix = {'observed': zero6(), 'final': zero6()}
    per = []
    for L in proj['lives']:
        cov, segs, contrib = figure_life(L, win, mode)
        words, named, six = count_life(L, win, mode, L['h'])
        per.append((L, cov, segs, contrib, words, named, six))
        allcontrib += contrib; allwords |= set(words)
    allwords = sorted(allwords)
    for (L, cov, segs, contrib, words, named, six) in per:
        pend = [c for c in contrib if c['class'] == 'pending' and c['clip'] > 0]
        labels = sorted({s['cause'] for s in segs if s['class'] == 'pending' and s['cause'] in ('NO_RECORD_SINCE_H', 'OPEN_STORE_FRAGMENT')})
        nc = {w: named[w] for w in words}
        rows = rows_from(contrib, words, nc)
        lives.append({'pid': L['pid'], 'lifetime_index': L['idx'], 'coverage': cov, 'labels': labels, 'rows': rows, 'segments': segs,
                      'counts': {'observed': six['observed'], 'final': six['final']}})
        for w in words:
            t = totnamed.setdefault(w, {'observed': {'completed_waits': 0, 'point_events': 0}, 'final': {'completed_waits': 0, 'point_events': 0}})
            for which in ('observed', 'final'):
                for k in ('completed_waits', 'point_events'): t[which][k] += named[w][which][k]
        for which in ('observed', 'final'):
            for k in tsix[which]:
                tsix[which][k] += six[which][k]
    # totals count: completed/points are sums of named rows (already summed per life)
    totrows = rows_from(allcontrib, allwords, totnamed)
    return lives, {'state': 'SO_FAR' if mode == 'ckpt' else 'FINISHED_RECORDED', 'rows': totrows, 'counts': tsix}

# ---------------- R06 ----------------
def direct_tests(prev_sel, new_sel):
    """returns lowest failing ordinal or None. sel lists of records incl ord."""
    lt0, ex0 = lifetimes_of([r for r in prev_sel if r['kind'] in PROC])
    lt1, ex1 = lifetimes_of([r for r in new_sel if r['kind'] in PROC])
    prev_ords = {r['ord'] for r in prev_sel if r['ord'] is not None}
    fails = []
    for key, rs in lt1.items():
        if key not in lt0: continue
        p = lt0[key]
        seqd = [r for r in p if r['seq'] > 0]
        if not seqd: continue
        h1 = obs_stamp(max(seqd, key=lambda r: r['seq']))
        H = set()
        for r in p:
            for st, pr in snap_roles(r):
                if st == h1: H.add(pr)
        hook4 = {r['ts'] for r in p if r['kind'] == 60 and (r['val'] & 255) == 4}
        hook4 |= {r['ts'] for r in rs if r['ord'] in prev_ords and r['kind'] == 60 and (r['val'] & 255) == 4}
        for r in rs:
            if r['ord'] in prev_ords: continue
            if r['ts'] < h1 and not (r['kind'] == 61 and r['ts'] in hook4):
                fails.append(r['ord']); continue
            if H:
                for st, pr in snap_roles(r):
                    if st == h1 and pr not in H:
                        fails.append(r['ord']); break
    return min(fails) if fails else None

def snap_roles(r):
    k = r['kind']
    if k in (20,22,53,54,62,63,66): return [(r['ts'], (r['pre0'], r['slp0'])), (r['end'], (r['pre1'], r['slp1']))]
    if k in (1,30,31,32,50,67): return [(r['ts'], (r['pre0'], r['slp0']))]
    if k == 68 and r['val'] in (1, 2): return [(r['end'], (r['pre0'], r['slp0']))]
    return []

def preserved(prev, new):
    pl = {(L['pid'], L['idx']): L for L in prev['lives']}
    nl = {(L['pid'], L['idx']): L for L in new['lives']}
    for key, P in pl.items():
        if key not in nl: return False
        N = nl[key]
        for s in P['segs']:
            if s['final']:
                bl = sorted({s['start'], s['end']} | {x for ns in N['segs'] for x in (ns['start'], ns['end'])})
                bl = [x for x in bl if s['start'] <= x <= s['end']]
                for u, v in zip(bl, bl[1:]):
                    cov = [ns for ns in N['segs'] if ns['start'] <= u and v <= ns['end']]
                    if not cov: return False
                    c = cov[0]
                    if c['class'] != s['class']: return False
                    if s['class'] == 'named_wait' and c['word'] != s['word']: return False
        # counted final observations
        for (cat, w, t, oid) in P['cands']:
            fin = P['closed'] or (P['h'] is not None and t < P['h'])
            if fin and (cat, w, t, oid) not in N['cands']: return False
        # facts
        no = {o['id']: o for o in N['obs']}
        for o in P['obs']:
            n = no.get(o['id'])
            for f in ('start', 'end', 'duration'):
                v = o[f]
                if v is None: continue
                fin = P['closed'] or (P['h'] is not None and (v < P['h'] if f != 'duration' else (o['start'] < P['h'] and o['end'] < P['h'])))
                if fin and (n is None or n[f] != v): return False
        # published scheduler segments
        for s in P['segs']:
            if s['trip'] is not None and not (s['reasons']):
                m = [ns for ns in N['segs'] if ns['start'] == s['start'] and ns['end'] == s['end']]
                if not m: return False
                m = m[0]
                if m['class'] != s['class'] or m['word'] != s['word'] or m['trip'] != s['trip']: return False
    return True

def endpoint_ok_for_split(seg): return seg['trip'] is not None

# ---------------- driver ----------------
def evaluate(scn):
    sid = scn['id']; disp = scn.get('source_disposition', 'unknown')
    O = []; Q = []
    for si, n in enumerate(scn['snapshots']):
        recs, frames, finals = parse(scn, n)
        K = k_eval(recs, frames)
        usable = [c for c in frames if c['ordinal'] not in K['inval']]
        term_present = any(r['kind'] == 78 for r in recs)
        final_present = bool(finals)
        close, errs = ('UNKNOWN', None)
        if finals: close, errs = finals[0]['close'], finals[0]['errors']
        s_actual = s_validate(recs, close, errs)
        # history
        trusted = []; retro_stop = None; elig_stop = None; projs = {}
        prev = None
        for c in usable:
            der = derive(recs, c)
            sr = s_validate(der, 'OK', 0)
            if sr is None and not guard_ok(der): sr = 'FIELD_COMBINATION'
            if sr is not None:
                elig_stop = (c['ordinal'], sr); break
            sel_c = k_cut(recs, c)[0]
            if prev is not None:
                w = direct_tests(k_cut(recs, prev[0])[0], sel_c)
                bad = w is not None
                if not bad:
                    pp = project(derive(recs, prev[0]), 'ckpt', prev[0]['W'], prev[0]['W'])
                    pn = project(der, 'ckpt', c['W'], c['W'])
                    bad = not preserved(pp, pn)
                if bad:
                    retro_stop = (c['ordinal'], w); break
            trusted.append(c); prev = (c, None)
        # selector enumeration
        sels = [c['ordinal'] for c in frames]
        has_fin_sel = term_present or final_present
        if has_fin_sel: sels.append('finished')
        if not sels: sels = [None]
        # finished evaluation
        fin_status = None; fin_reason = None; tail_diag = None; fin_proj = None
        if has_fin_sel:
            if s_actual is not None: fin_status, fin_reason = 'FINISHED_INVALID', s_actual
            elif not guard_ok(recs): fin_status, fin_reason = 'FINISHED_INVALID', 'FIELD_COMBINATION'
            else:
                fin_status = 'FINISHED_OK'
                if final_present and retro_stop is None and trusted:
                    last = trusted[-1]
                    w = direct_tests(k_cut(recs, last)[0], recs)
                    bad = w is not None
                    if not bad:
                        pfin = project(recs, 'fin', None, None, bool(frames), False)
                        pp = project(derive(recs, last), 'ckpt', last['W'], last['W'])
                        bad = not preserved(pp, pfin)
                    if bad: tail_diag = (last['ordinal'], w)
        # status of ordinals
        def status_of(sel):
            if sel is None: return ('NO_CHECKPOINT', 'NO_USABLE_CHECKPOINT', None)
            if sel == 'finished': return (fin_status, fin_reason, None)
            if sel in K['inval']: return ('CERTIFICATE_INVALID', K['diag'][0], K['diag'][1])
            if retro_stop and sel >= retro_stop[0]: return ('CERTIFICATE_INVALID', 'RETROACTIVE_EVIDENCE', retro_stop[0])
            if elig_stop and sel >= elig_stop[0]: return ('ASOF_INELIGIBLE', elig_stop[1], elig_stop[0])
            return ('OK', None, None)
        # combined diagnostic
        diag = None  # (reason, checkpoint, witness, warn_ckpt)
        cands = []
        if K['diag']: cands.append((K['diag'][1], 0, K['diag'][0], K['diag'][1], K['diag'][2]))
        if retro_stop: cands.append((retro_stop[0], 1, 'RETROACTIVE_EVIDENCE', retro_stop[0], retro_stop[1]))
        if cands:
            cands.sort(key=lambda x: (x[0], x[1])); c0 = cands[0]
            diag = (c0[2], c0[3], c0[4], c0[3])
        elif tail_diag:
            diag = ('RETROACTIVE_EVIDENCE', None, tail_diag[1], tail_diag[0])
        # current
        cur = None
        if has_fin_sel and fin_status == 'FINISHED_OK': cur = 'finished'
        else:
            oks = [c['ordinal'] for c in frames if status_of(c['ordinal'])[0] == 'OK']
            cur = max(oks) if oks else None
        # cursor
        def sc_for(ordn):
            return next(c['W'] for c in frames if c['ordinal'] == ordn)
        for sel in sels:
            st, rs, rc = status_of(sel)
            key0 = f"{si}/{'null' if sel is None else sel}"
            o = {'key': key0, 'scenario': sid, 'snapshot_index': si, 'checkpoint': sel, 'current_checkpoint': cur,
                 'status': st, 'reason': rs, 'refusal_checkpoint': rc, 'boundary_ns': None, 'split_checked_ns': None,
                 'source_disposition': disp, 'terminal_present': term_present, 'final_writer_evidence_present': final_present,
                 'stream_status': 'VALID' if s_actual is None else 'INVALID', 'stream_reason': s_actual, 'scan_stop': 'EOF',
                 'certificate_reason': diag[0] if diag else None, 'certificate_checkpoint': diag[1] if diag else None,
                 'witness_record': diag[2] if diag else None, 'failure_checkpoint': None, 'failure_reasons': [],
                 'incomplete_count': 0, 'incomplete_since_ns': None, 'incomplete_reason': None}
            proj = None
            if st == 'OK':
                c = next(c for c in frames if c['ordinal'] == sel)
                o['boundary_ns'] = c['W']; o['split_checked_ns'] = c['W']
                proj = project(derive(recs, c), 'ckpt', c['W'], c['W'])
            elif st == 'FINISHED_OK':
                o['boundary_ns'] = [r for r in recs if r['kind'] == 78][0]['ts']
                o['split_checked_ns'] = trusted[-1]['W'] if trusted else None
                proj = project(recs, 'fin', None, None, bool(frames), False)
            labels = set()
            if st == 'OK': labels |= {'CHECKED', 'SO_FAR'}
            if not usable: labels.add('NO_CHECKPOINT')
            if diag: labels.add('CHECKPOINT_EVIDENCE_INVALID')
            if st == 'FINISHED_OK' and diag: labels.add('LIVE_CHECKPOINT_CONTRADICTED')
            if st == 'ASOF_INELIGIBLE': labels.add('ASOF_INELIGIBLE')
            if final_present: labels.add('RECORDING_COMPLETE' if s_actual is None else 'RECORDING_FAILED')
            elif term_present: labels.add('FINAL_WRITER_EVIDENCE_NOT_PRESENT')
            else: labels.add({'live': 'PENDING_TAIL', 'closed': 'ENDED_WITHOUT_TERMINAL', 'unknown': 'TERMINAL_EVIDENCE_NOT_PRESENT'}[disp])
            o['labels'] = sorted(labels)
            if st == 'FINISHED_OK' and diag:
                wc = next(c for c in frames if c['ordinal'] == diag[3])
                o['live_checkpoint_warning'] = {'checkpoint': diag[3], 'W_ns': wc['W'], 'W_state': 'VALIDATED', 'reason': diag[0]}
            o['lifetimes'] = [obs_life(L, proj['mode']) for L in proj['lives']] if proj else []
            O.append(o)
            for wi, win in enumerate(scn['windows']):
                q = {'key': f"{key0}/{wi}", 'observation_key': key0, 'scenario': sid, 'snapshot_index': si, 'checkpoint': sel,
                     'window_index': wi, 'window': win, 'status': st, 'reason': rs, 'refusal_checkpoint': rc,
                     'boundary_ns': o['boundary_ns'], 'split_checked_ns': o['split_checked_ns'],
                     'checked_window_ns': None, 'unchecked_window_ns': None, 'labels': [], 'lifetimes': [], 'totals': None}
                if proj:
                    l, r = win; B = o['boundary_ns']
                    cw = max(0, min(r, B) - l)
                    q['checked_window_ns'] = cw; q['unchecked_window_ns'] = (r - l) - cw
                    lab = set()
                    if q['unchecked_window_ns'] > 0: lab.add('UNCHECKED_WINDOW')
                    if 'live_checkpoint_warning' in o: lab.add('LIVE_CHECKPOINT_CONTRADICTED')
                    q['labels'] = sorted(lab)
                    q['lifetimes'], q['totals'] = figure_all(proj, win)
                Q.append(q)
    return O, Q

def main():
    sid = sys.argv[1]
    scn = json.load(open(os.path.join(HERE, 'scenarios', sid + '.json')))
    O, Q = evaluate(scn)
    os.makedirs(os.path.join(HERE, 'observations'), exist_ok=True)
    os.makedirs(os.path.join(HERE, 'answers'), exist_ok=True)
    with open(os.path.join(HERE, 'observations', scn['id'] + '.jsonl'), 'w') as f:
        for o in O: f.write(json.dumps(o, separators=(',', ':')) + '\n')
    with open(os.path.join(HERE, 'answers', scn['id'] + '.jsonl'), 'w') as f:
        for q in Q: f.write(json.dumps(q, separators=(',', ':')) + '\n')
    print(sid, len(O), len(Q))

if __name__ == '__main__':
    main()
