"""Preflight the complete small-stream oracle phase from measured prefix calls.

The reference revalidates the accumulated DATA for each candidate. Fit a
one-parameter upper envelope t = c * checkpoints * bytes, retaining the slowest
observed coefficient rather than a mean that underprices measured calls.
Capture all small streams first, so their actual sizes, not an assumed record
rate, determine the projection. No oracle is called by this module.
"""
import math
import os

from receipt_validator import Incomplete

SMALL_MAX_ATTEMPTS=8
SMALL_BUDGET_SHARE=0.25
BOX_LIVE_FLOOR=50
BOX_LIVE_SECONDS=10
BOX_LIVE_BUDGET=600


def fit(samples):
    if not samples or any(s['ordinal']<=0 or s['bytes']<=0 or
                          not math.isfinite(s['seconds']) or s['seconds']<=0 for s in samples):
        raise Incomplete('INCOMPLETE no usable measured reference cost model')
    return max(s['seconds']/(s['ordinal']*s['bytes']) for s in samples)


def calls(receipts,size,attempts,coefficient):
    if not 1<=attempts<=SMALL_MAX_ATTEMPTS or len(receipts)!=attempts:
        raise Incomplete('INCOMPLETE small stream exceeds eight attempts or omits receipts')
    return [dict(ordinal=r[0],bytes=r[2],projected_seconds=coefficient*r[0]*r[2]) for r in receipts]+[
        dict(ordinal=attempts,bytes=size,projected_seconds=coefficient*attempts*size,final=True)]


def estimate_streams(samples,names):
    # Before capture, use the largest measured matrix bytes/attempt without
    # discounting its 32-session rate to the prescribed eight small sessions.
    # One extra interval prices terminal/drain bytes. The exact-byte preflight
    # after capture replaces this planning estimate before any oracle call.
    fit(samples)
    per_attempt=math.ceil(max(s['bytes']/s['ordinal'] for s in samples))
    receipts=[(i,max(1,per_attempt*i-1),per_attempt*i,i) for i in range(1,SMALL_MAX_ATTEMPTS+1)]
    return [dict(name=name,receipts=receipts,size=per_attempt*(SMALL_MAX_ATTEMPTS+1),
                 attempts=SMALL_MAX_ATTEMPTS) for name in names]


def preflight(samples,streams,remaining,emit=print):
    coefficient=fit(samples)
    projections={s['name']:calls(s['receipts'],s['size'],s['attempts'],coefficient) for s in streams}
    projected=sum(c['projected_seconds'] for group in projections.values() for c in group)
    allowed=max(0,remaining)*SMALL_BUDGET_SHARE
    decision='START' if projected<=allowed and remaining>0 else 'PARTIAL'
    emit(f'SMALL_STREAM_COST model=upper-envelope-checkpoints-times-bytes samples={len(samples)} '
         f'coefficient={coefficient:.12g} streams={len(streams)} max_attempts={SMALL_MAX_ATTEMPTS} '
         f'projected_seconds={projected:.6f} remaining_seconds={remaining:.6f} '
         f'share={SMALL_BUDGET_SHARE} allowed_seconds={allowed:.6f} decision={decision} '
         f'load_average={os.getloadavg()}',flush=True)
    if decision!='START':
        raise Incomplete('INCOMPLETE small-stream reference projection exceeds one quarter of remaining budget')
    return coefficient,projections


def self_test():
    # Measured-input model controls: the slowest call, the full-file validation
    # call and every receipt must contribute. Refusal occurs before any caller
    # can enter the reference phase.
    samples=[dict(ordinal=1,bytes=100,seconds=1),dict(ordinal=2,bytes=200,seconds=8)]
    receipts=[(i,100*i-1,100*i,i) for i in range(1,9)]
    streams=[dict(name=f'small-{i}',receipts=receipts,size=900,attempts=8) for i in range(12)]
    coefficient,projections=preflight(samples,streams,100000)
    assert coefficient==0.02 and len(projections)==12
    assert all(len(group)==9 and group[-1]['final'] for group in projections.values())
    assert sum(c['projected_seconds'] for group in projections.values() for c in group)==6624
    try:
        preflight(samples,streams,100)
    except Incomplete:
        print('SMALL_STREAM_COST_REFUSAL PARTIAL reference_calls=0 exhausted=CAUGHT')
    else:
        raise AssertionError('small-stream cost refusal survived')
    try:
        calls(receipts+[(9,899,900,9)],1000,9,coefficient)
    except Incomplete:
        print('SMALL_STREAM_CAP PARTIAL attempts=9 max=8 exhausted=CAUGHT')
    else:
        raise AssertionError('small-stream attempt cap survived')
