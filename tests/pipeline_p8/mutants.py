"""Executable text edits: reach belongs to this request and intended assertion.

Contract trace edits and product byte edits are separate obligations. Every edit
is applied uniquely to a temporary source copy, compiled with the normal flags,
and executed. A build/transport/crash failure is INVALID, never a kill.
"""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Edit:
    name: str
    number: int
    witness: str
    assertion: str
    before: str
    after: str


def edit(name, number, witness, assertion, before, after):
    return Edit(name, number, witness, assertion, before,
                'pgwt_cp_test_reach('+str(number)+'); '+after)


def contract():
    return [
        edit('M13', 13, 'pending', 'dependencies',
             'bool writes_ready=held && operation(w,PGWT_CP_WAIT_WRITES)==0;', 'bool writes_ready=held;'),
        edit('M14', 14, 'prefix-gap', 'writer-does-not-parse',
             'int rc=0;\n    if (w->finished || atomic_load(&w->broken) || count>UINT64_MAX-w->records) rc=-3;',
             'int rc=0;\n    if (count && records[56]==2) w->persistent=true;\n    if (w->finished || atomic_load(&w->broken) || count>UINT64_MAX-w->records) rc=-3;'),
        edit('M16', 16, 'assignment', 'assignment-ignored',
             'reason(reasons,1,w->baseline_invalid);',
             'reason(reasons,1,w->baseline_invalid || observe(w,PGWT_CP_CPU,0,5).value>0 || observe(w,PGWT_CP_CPU,0,6).value>0);'),
        edit('M27', 27, 'inventory-changed', 'inventory',
             'reason(reasons,5,inventory==2);', 'reason(reasons,5,false);'),
        edit('M41', 41, 'clean', 'W-before-barrier',
             'int sync_rc=operation(w,PGWT_CP_SYNC_CHECKPOINT);',
             'int sync_rc=operation(w,PGWT_CP_SYNC_CHECKPOINT);'),
        edit('M42', 42, 'clean', 'barrier',
             'operation(w,PGWT_CP_BARRIER)', '0'),
        edit('M43', 43, 'busy', 'BUSY',
             'drain_rc=w->cfg.io.drain(w->cfg.io.ctx,w->targets,w->nr,w);', 'drain_rc=0;'),
        edit('M44', 44, 'slow-sync', 'release-before-sync',
             'int sync_rc=operation(w,PGWT_CP_SYNC_CHECKPOINT);',
             '(void)operation(w,PGWT_CP_DRAIN_LOCK);\n    int sync_rc=operation(w,PGWT_CP_SYNC_CHECKPOINT);\n    (void)operation(w,PGWT_CP_DRAIN_UNLOCK);'),
        edit('M45', 45, 'clean', 'publish-after-sync',
             'int sync_rc=operation(w,PGWT_CP_SYNC_CHECKPOINT);',
             '(void)w->cfg.io.synced(w->cfg.io.ctx,w->ordinal,B,E,times[0]);\n    int sync_rc=operation(w,PGWT_CP_SYNC_CHECKPOINT);'),
        edit('M46', 46, 'close-error', 'actual-close', 'p[0]=close_rc ? 2:1;', 'p[0]=1;'),
        edit('M47', 47, 'clean', 'directory-before-publish',
             'int directory_rc=operation(w,PGWT_CP_SYNC_DIRECTORY);',
             '(void)w->cfg.io.synced(w->cfg.io.ctx,w->ordinal,B,E,times[0]);\n        int directory_rc=operation(w,PGWT_CP_SYNC_DIRECTORY);'),
        edit('M52', 52, 'audit-transient-after', 'audit-retry',
             'if (clock_stamp(w,2,&times[2])) goto bad_clock;',
             'if (audit==1) {\n        before=observe(w,PGWT_CP_AUDIT,0,0);\n        if (before.present && operation(w,PGWT_CP_BARRIER)==0) {\n            update=0;\n            after=observe(w,PGWT_CP_AUDIT,0,1);\n            audit=after.present && after.value>before.value ? 0:1;\n            barrier=audit ? 1:0;\n        }\n    }\n    if (clock_stamp(w,2,&times[2])) goto bad_clock;'),
        edit('M54', 54, 'counter-recovery', 'attempt-represented',
             'lock(w);\n    uint64_t B=w->offset;',
             'if (class_id==1) goto done;\n    lock(w);\n    uint64_t B=w->offset;'),
        edit('M58', 58, 'hotplug', 'hotplug',
             'reason(reasons,5,inventory==2);', 'reason(reasons,5,inventory==2 || w->ordinal>0);'),
    ]


def product():
    return [
        edit('identity', 101, 'clean', 'descriptor',
             'w->cfg.descriptor=w->descriptor;', 'w->descriptor[0]^=1;\n    w->cfg.descriptor=w->descriptor;'),
        edit('data', 102, 'clean', 'data',
             'rc=frame(w,1,w->frame+40,take*64,false);', 'w->frame[40]^=1;\n        rc=frame(w,1,w->frame+40,take*64,false);'),
        edit('torn-continuation', 103, 'torn-write', 'torn-chain',
             'if (w->finished || atomic_load(&w->broken) || count>UINT64_MAX-w->records) rc=-3;',
             'atomic_store(&w->broken,false);\n    if (w->finished || count>UINT64_MAX-w->records) rc=-3;'),
        edit('rebase', 104, 'loss-0', 'baseline',
             'reason(reasons,8+j,sums[j].present && w->baseline[j].present && compare(sums[j],w->baseline[j])>0);',
             'w->baseline[j]=sums[j];\n        reason(reasons,8+j,false);'),
        edit('u64', 105, 'wide', 'wide-sum',
             'a.hi+=a.lo<old;', '(void)old; a.hi=0;'),
        edit('reason', 106, 'unsafe', 'all-reasons',
             'reason(reasons,17,s.present && !safe(i,s));', 'reason(reasons,17,false);'),
        edit('self-receipt', 107, 'empty', 'prior-receipt',
             'put_receipt(w,p+258);', 'put_receipt(w,p+258);\n    put(p+258,w->offset,8);'),
        edit('extra-sync', 108, 'clean', 'one-sync',
             'lock(w);\n    uint64_t B=w->offset;',
             '(void)operation(w,PGWT_CP_SYNC_CHECKPOINT);\n    lock(w);\n    uint64_t B=w->offset;'),
        edit('ignore-sync', 109, 'sync-error', 'failed-sync',
             'int sync_rc=operation(w,PGWT_CP_SYNC_CHECKPOINT);',
             'int sync_rc=operation(w,PGWT_CP_SYNC_CHECKPOINT);\n    sync_rc=0;'),
        edit('predicted-close', 110, 'close-error', 'actual-close',
             'p[0]=close_rc ? 2:1;', 'p[0]=1;'),
        edit('P11', 111, 'counter-recovery', 'publication-clean-frame',
             'if (!sync_rc && w->directory_synced && !class_id && atomic_load(&w->errors)==writer.value) {',
             'if (!sync_rc && w->directory_synced && atomic_load(&w->errors)==writer.value) {'),
        edit('P12', 112, 'flush-error', 'publication-no-errors',
             'if (!sync_rc && w->directory_synced && !class_id && atomic_load(&w->errors)==writer.value) {',
             'if (!sync_rc && w->directory_synced && !class_id) {'),
    ]


def materialize(source, item):
    before, after = item.before, item.after
    if item.name=='M41':
        # Read W a second time only after the barrier and use it as W. The
        # interval fields remain ordered so unrelated schema rejection cannot kill.
        before = 'if (clock_stamp(w,2,&times[2])) goto bad_clock;'
        after = 'pgwt_cp_test_reach(41);\n    if (clock_stamp(w,0,&times[0])) goto bad_clock;\n    times[1]=times[0];\n    if (clock_stamp(w,2,&times[2])) goto bad_clock;'
    if item.name=='M42':
        # The edit is inside an expression. Keep a valid int expression.
        after = '(pgwt_cp_test_reach(42),0)'
    if source.count(before)!=1:
        raise RuntimeError(f'{item.name}: edit is not unique ({source.count(before)})')
    return source.replace(before, after)


def variants(item):
    if item.name=='P12':
        return [item, replace(item, witness='checkpoint-short-write')]
    if item.name=='M16':
        return [replace(item,witness='assignment-5'),replace(item,witness='assignment-6')]
    if item.name=='M27':
        return [replace(item,witness='identity-change-'+str(i)) for i in range(4)]
    if item.name=='M43':
        copied=edit('M43',43,'pending','dependencies','bool writes_ready=held && operation(w,PGWT_CP_WAIT_WRITES)==0;','bool writes_ready=held;')
        return [item,copied]
    if item.name=='M52':
        return [replace(item,witness=name) for name in ('audit-transient-after','audit-transient-before','audit-transient-rise')]
    if item.name=='M54':
        return [replace(item,witness=name) for name in ('counter-recovery','setting-recovery','call-recovery','drain-recovery')]
    return [item]
