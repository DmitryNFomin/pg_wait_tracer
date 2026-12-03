"""Independent wire inputs from the round-3 reviewer, plus rule witnesses.

Expected answers always come from the frozen reference. The review supplied
20 encodable witnesses, including M1, and one malformed fixture definition.
Keep the original wire fields, including deliberately malformed local grammar.
"""


def data(*rows):
    return dict(type='DATA',records=list(rows))


def clean(w,**kw):
    return dict(type='CLEAN',W=w,**kw)


def point(ts,seq,pid=7,kind=32,**kw):
    return dict(kind=kind,ts=ts,end=ts,seq=seq,pid=pid,flags=24 if seq==1 else 16,**kw)


def terminal(ts,**kw):
    return dict(kind=78,ts=ts,end=ts,pre1=ts,flags=16,**kw)


def inputs():
    exact=[dict(kind=61,val=2,ts=2,end=5,pid=7,seq=1,flags=24),
           dict(kind=61,val=2,ts=6,end=8,pid=7,seq=2,flags=16)]
    reviewer={
        'terminal_write_error':[data(point(1,1),terminal(5,pre0=1)),clean(10)],
        'terminal_not_last':[data(terminal(5),point(1,1)),clean(10)],
        'terminal_dup':[data(terminal(5),terminal(5)),clean(10)],
        'terminal_bound':[data(point(1,1),dict(kind=79,ts=4,end=4,flags=16),terminal(5)),clean(10)],
        'run_invalid_72':[data(dict(kind=72,val=0,flags=17,text='x')),clean(10)],
        'admission_65':[data(dict(kind=65,ts=2,seq=1,pid=7,flags=24,val=1)),clean(10)],
        'meta_offset':[data(dict(kind=71,val=2,flags=17,end=32,text='abc')),clean(10)],
        'meta_unterminated':[data(dict(kind=71,val=2,flags=17,pre0=0x4141414141414141,
             pre1=0x4141414141414141,slp0=0x4141414141414141,slp1=0x4141414141414141)),clean(10)],
        'setting_unsafe':[data(dict(kind=71,val=1,flags=17,text='0')),clean(10)],
        'settings_changed':[data(dict(kind=71,val=3,flags=17,text='none'),
                                 dict(kind=71,val=3,flags=18,text='voluntary')),clean(10)],
        'span_end_gt_exit':[data(point(1,1),dict(kind=20,ts=2,end=8,seq=2,pid=7,flags=16,val=1),point(5,3,kind=50)),clean(10)],
        'exact_ne_exit':[data(point(1,1),dict(kind=61,val=2,ts=2,end=4,seq=2,pid=7,flags=16),point(5,3,kind=50)),clean(10)],
        'exit_seq_not_max':[data(point(1,1),point(5,2,kind=50),point(5,3)),clean(10)],
        'seq1_at_exit_ts':[data(point(5,1),point(5,2,kind=50)),clean(10)],
        'reader_fault_then_clean':[data(point(1,1)),clean(10),clean(20,set={'/audit_after':0}),data(point(25,2)),clean(30)],
        'final_then_clean':[data(point(1,1)),clean(10),dict(type='FINAL',close_status='OK',write_errors=0),clean(20)],
        'untrusted_late':[data(point(1,1)),clean(10),data(dict(kind=32,ts=3,end=3,seq=2,pid=7,flags=24)),clean(20)],
        'counter_discontinuity_vs_last':[clean(10),clean(20,set={'/skips/0':5},reasons=[]),clean(30,set={'/skips/0':3})],
        'ring_regress_vs_last':[data(point(1,1),point(2,2)),clean(10),clean(20,set={'/rings/0/target':0,'/rings/0/reached':0})],
        'meta_trailing':[data(dict(kind=71,val=2,flags=17,pre0=0x41,pre1=0,slp0=1,slp1=0)),clean(10)],
        'exact_open_lifetime':[data(*exact),clean(20)],
    }
    assert len(reviewer)==21
    extra={
        'exact_across_candidates':[data(exact[0]),clean(6),data(exact[1]),clean(20)],
        'mixed_closed_lifetime':[data(*exact,point(8,3,kind=50)),clean(20)],
        'mixed_closed_across_candidates':[data(exact[0]),clean(6),data(exact[1],point(8,3,kind=50)),clean(20)],
        # A span with a future observation stamp can arrive before an early
        # valid candidate, yet belong to its already closed lifetime by ts.
        'closed_lifetime':[data(point(1,1),point(5,2,kind=50),
            dict(kind=20,ts=2,end=30,seq=1,pid=7,flags=24,val=1)),clean(10),clean(40)],
        # Valid FAILED evidence with an actual history decrease. Both readers
        # retain checkpoint 1: the earlier raised skip already latched failure.
        'counter_history':[clean(10),dict(type='FAILED',W=20,set={'/skips/0':5},reasons=[14]),
            dict(type='FAILED',W=30,set={'/skips/0':3},reasons=[7,14,25]),clean(40)],
        'duplicate_sequence':[data(point(1,1),point(2,2),point(2,2)),clean(10)],
        'span_after_exit':[data(point(1,1),point(5,2,kind=50),
            dict(kind=20,ts=2,end=8,seq=3,pid=7,flags=16,val=1)),clean(10)],
        'duplicate_exit':[data(point(1,1),point(5,2,kind=50),point(5,3,kind=50)),clean(10)],
        'sequence_gap':[data(point(1,1),point(3,3)),clean(10)],
    }
    return reviewer,extra


def corpus(ref):
    reviewer,extra=inputs()
    for name,blocks in (reviewer|extra).items():
        try:
            raw=ref.fixture_bytes(dict(id=name,description='receipt rule witness',blocks=blocks))
        except ref.Malformed:
            # witness.py's counter_discontinuity_vs_last gives CLEAN a
            # forbidden reasons field: it never emitted bytes in the review.
            # Preserve that refusal, and test actual history bytes separately.
            if name!='counter_discontinuity_vs_last':
                raise
            raw=None
        yield name,raw
