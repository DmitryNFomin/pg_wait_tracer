"""M01-M96: 141 variants, with explicit boundary exclusions and reached assertions.

Every patch changes a temporary candidate C computation/adapter, never an
oracle or frozen object. Hit calls are test-only instrumentation inserted with
the fault. Each anchor must occur exactly once. Numbers select frozen witnesses.
"""

EMIT = '        int rc=sink->emit(sink->ctx,PGWT_WAITS_UPSERT,&o);'
HIT = 'pgwt_p2_mutant_reached();'
MUTANTS = []


def patch(name, witness, field, before, after, filename='pure_waits.c'):
    MUTANTS.append(dict(name=name, witness=witness, field=field, filename=filename,
                        before=before, after=after))


def outgoing(name, witness, field, condition, change):
    patch(name, witness, field, EMIT,
          f'        if ({condition}) {{ {HIT} {change} }}\n' + EMIT)


def omit_note(name, witness, label, condition='true'):
    outgoing(name, witness, 'notes', condition,
             f'for (size_t z=0;z<o.note_count;++z) if (!strcmp(o.notes[z],"{label}")) {{ '
             'for (size_t y=z+1;y<o.note_count;++y) w->notes[y-1]=w->notes[y]; --o.note_count;break; }')


patch('M01', 1, 'lifetimes',
      '    if (!stream->lifetime_count) TRY(evaluate_one(a,stream,NULL,stop));',
      '    if (!stream->lifetime_count) { pgwt_p2_mutant_reached(); '
      'TRY(write_text(a,"{\\"pid\\":0,\\"lifetime_index\\":0,\\"exit_stamp\\":null,\\"observations\\":[]}")); '
      'TRY(evaluate_one(a,stream,NULL,stop)); }', 'adapter.c')
outgoing('M02', 2, 'duration_ns', 'o.duration_ns.present', 'o.duration_ns.value++;')
outgoing('M03', 3, 'syscall', 'e->r.kind==22', 'o.syscall=some(17);')
outgoing('M04', 4, 'kind', 'e->r.kind==20 && e->r.ts==e->r.end',
         'o.kind="point";o.no_kernel_wait=true;o.duration_ns.present=false;')
# Alter only the output traversal; the episode/store scans still see proper order.
patch('M05', 5, 'id', '        size_t i=ordered_id(access,WAIT_SEQUENCE,k);entry current=entry_read(access,i);entry *e=&current;',
      '        size_t i=ordered_id(access,WAIT_SEQUENCE,k);\n'
      '        for (size_t x=0;x<ordered_count(access,WAIT_SEQUENCE);++x) { size_t rank=0,p=ordered_id(access,WAIT_SEQUENCE,x); '
      'for (size_t y=0;y<ordered_count(access,WAIT_SEQUENCE);++y) { size_t q=ordered_id(access,WAIT_SEQUENCE,y); '
      'if (entry_read(access,q).r.val<entry_read(access,p).r.val || '
      '(entry_read(access,q).r.val==entry_read(access,p).r.val && q<p)) ++rank; } '
      'if (rank==k) { i=p;break; } } pgwt_p2_mutant_reached();entry current=entry_read(access,i);entry *e=&current;')
patch('M06', 6, 'episode', '            if (pending!=NONE && armed) {',
      '            if (pending!=NONE && (armed || (pgwt_p2_mutant_reached(),true))) {')
outgoing('M07.1', 7, 'id', 'e->r.kind==20 && e->episode!=e->r.seq', 'clear_sources(access);continue;')
MUTANTS[-1]['before'] = [MUTANTS[-1]['before']]
MUTANTS[-1]['after'] = [MUTANTS[-1]['after'].replace(
    EMIT,
    '        if (e->r.kind==20 && e->episode==e->r.seq) for (size_t z=k+1;z<ordered_count(access,WAIT_SEQUENCE);++z) { '
    'entry next_entry=entry_read(access,ordered_id(access,WAIT_SEQUENCE,z));entry *next=&next_entry;if (next->r.kind==20 && next->episode==e->episode) { '
    'pgwt_p2_mutant_reached();o.end=some(next->r.end);o.duration_ns=some(next->r.end-e->r.ts); } }\n' + EMIT)]
patch('M07.2', 7, 'end', '            if (s->kind==31) note(w,"timeout_completion");',
      '            if (s->kind==31) { note(w,"timeout_completion"); pgwt_p2_mutant_reached(); '
      'o->end=some(s->ts);o->duration_ns=some(s->ts-r->ts); }')
patch('M08', 8, 'kind', '            e->point=e->owner==NONE && r->val!=0;',
      '            if (e->owner!=NONE) pgwt_p2_mutant_reached();\n            e->point=r->val!=0;')
patch('M09', 9, 'notes', '            e->point=e->owner==NONE && r->val!=0;',
      '            if (e->owner==NONE && pending!=NONE && previous!=NONE && entry_read(access,previous).r.kind!=30) { e->owner=pending;pgwt_p2_mutant_reached(); }\n'
      '            e->point=e->owner==NONE && r->val!=0;')
outgoing('M10', 10, 'duration_ns', 'e->point', 'o.duration_ns=some(0);')
patch('M11', 11, 'kind', '            e->point=e->owner==NONE && r->val!=0;',
      '            if (!r->val && e->owner==NONE) pgwt_p2_mutant_reached();\n'
      '            e->point=e->owner==NONE;')
patch('M12', 12, 'kind', '        if (!call(&e->r) && !e->fragment && !e->point) continue;',
      '        if (e->r.kind==30 || e->r.kind==31) { e->r.kind=20;entry_write(access,i,e);pgwt_p2_mutant_reached(); }\n'
      '        if (!call(&e->r) && !e->fragment && !e->point) continue;')
outgoing('M13.1', 13, 'end', 'e->r.kind==66', 'o.end=some(e->r.end);o.end_status="observed";')
# A faulty coalescer folds the bounded record into its following delivered call.
patch('M13.2', 13, 'id', '        pgwt_waits_observation o=initial(e);',
      '        if (e->r.kind==20 && k && entry_read(access,ordered_id(access,WAIT_SEQUENCE,k-1)).r.kind==66) continue;\n'
      '        pgwt_waits_observation o=initial(e);')
MUTANTS[-1]['before'] = [MUTANTS[-1]['before'], EMIT]
MUTANTS[-1]['after'] = [MUTANTS[-1]['after'],
                       '        if (e->r.kind==66 && k+1<ordered_count(access,WAIT_SEQUENCE)) { '
                       'entry next_entry=entry_read(access,ordered_id(access,WAIT_SEQUENCE,k+1));entry *next=&next_entry;pgwt_p2_mutant_reached();'
                       'o.kind="completed_kernel_call";o.end=some(next->r.end);'
                       'o.duration_ns=some(next->r.end-e->r.ts); }\n' + EMIT]
outgoing('M14', 14, 'duration_ns', 'e->r.kind==66 && e->r.ts==e->r.end',
         'o.end=some(e->r.end);o.end_status="observed";o.duration_ns=some(0);')
outgoing('M15.1', 15, 'end', 'e->r.kind==66 && (e->r.flags&1024)',
         'o.end=some(e->r.end);o.end_status="observed";o.duration_ns=some(e->r.end-e->r.ts);')
outgoing('M15.2', 15, 'syscall', 'e->r.kind==66 && (e->r.flags&4)', 'o.syscall=some(17);')
outgoing('M16.1', 16, 'end_upper', 'e->r.kind==53', 'o.end_upper=some(e->r.end);')
patch('M16.2', 16, 'exit_stamp',
      '        TRY(optional(a,(pgwt_waits_optional){life->has_exit,life->exit_stamp}));',
      '        if (!life->has_exit) pgwt_p2_mutant_reached();\n'
      '        TRY(optional(a,(pgwt_waits_optional){true,life->has_exit ? life->exit_stamp : stop}));', 'adapter.c')
outgoing('M16.3', 16, 'word_status', 'e->r.kind==53', 'o.word_unknown=true;o.word_status="unknown";')
outgoing('M17.1', 17, 'duration_ns', 'e->r.kind==54', 'o.duration_ns=some(e->r.end-e->r.ts);')
outgoing('M17.2', 17, 'word_status', 'e->r.kind==54', 'o.word_unknown=true;o.word_status="unknown";')
patch('M18', 18, 'source_seqs', '    unsigned cls=r->val>>24;',
      '    unsigned cls=r->val>>24;\n'
      '    if (ld.ordinal!=td.ordinal+1) { pgwt_p2_mutant_reached();return false; }')
patch('M19.1', 19, 'source_seqs', 'l->flags==16 && l->val==r->val && l->ts==l->end',
      'l->flags==16 && (l->val==r->val || (pgwt_p2_mutant_reached(),true)) && l->ts==l->end')
outgoing('M19.2', 19, 'no_kernel_wait', 'e->point && e->predecessor!=NONE', 'o.no_kernel_wait=true;')
patch('M20', 20, 'source_seqs', 't->ts==t->end && t->ts==r->end &&',
      't->ts==t->end && (t->ts==r->end || (t->ts>r->end && t->ts-r->end<=1 && '
      '(pgwt_p2_mutant_reached(),true))) &&')
patch('M21.1', 21, 'source_seqs', '(r->flags&32) && !(r->flags&~(8|16|32)) &&',
      '(r->flags&32) && !(r->flags&~(8|16|32|512)) && (pgwt_p2_mutant_reached(),true) &&')
outgoing('M21.2', 21, 'no_kernel_wait', 'e->point && e->predecessor!=NONE', 'o.no_kernel_wait=true;')
outgoing('M22.1', 22, 'word', 'o.word_unknown', 'o.word_unknown=false;o.word=0;')
patch('M22.2', 22, 'source_seqs', 'o->syscall=some((f->slp0>>8)&4095);select_source(access,m);',
      'o->syscall=some((f->slp0>>8)&4095);pgwt_p2_mutant_reached();')
outgoing('M23', 23, 'syscall', 'o.syscall.present && o.syscall.value==17', 'o.syscall.present=false;')
outgoing('M24', 24, 'syscall', 'o.syscall.present && o.syscall.value==295', 'o.syscall=some(17);')
outgoing('M25', 25, 'syscall', 'o.syscall.present && o.syscall.value==18', 'o.syscall=some(17);')
outgoing('M26', 26, 'syscall', 'o.syscall.present && o.syscall.value==296', 'o.syscall=some(295);')
outgoing('M27', 27, 'syscall', 'o.syscall.present && o.syscall.value==426', 'o.syscall=some(17);')
patch('M28', 28, 'source_seqs', 'o->syscall=some((f->slp0>>8)&4095);select_source(access,m);',
      'o->syscall=some((f->slp0>>8)&4095);if (r->flags&128) pgwt_p2_mutant_reached();else select_source(access,m);')
outgoing('M29', 29, 'word_status', '(e->r.flags&128)!=0', 'o.word_status="entry";')
# Raw-only outcomes wrongly admitted to the call constructor.
patch('M30', 30, 'kind',
      'return r->kind==20 || r->kind==22 || r->kind==53 || r->kind==54 || r->kind==66;',
      'return r->kind==62 ? (pgwt_p2_mutant_reached(),true) : '
      'r->kind==20 || r->kind==22 || r->kind==53 || r->kind==54 || r->kind==66;')
patch('M31', 31, 'kind',
      'return r->kind==20 || r->kind==22 || r->kind==53 || r->kind==54 || r->kind==66;',
      'return r->kind==63 ? (pgwt_p2_mutant_reached(),true) : '
      'r->kind==20 || r->kind==22 || r->kind==53 || r->kind==54 || r->kind==66;')
outgoing('M32.1', 32, 'syscall', 'e->r.kind==20', 'o.syscall.present=false;')
omit_note('M32.2', 32, 'missing_entry_failure', 'e->r.kind==20')
patch('M33.1', 33, 'syscall', '    if (*degree!=1) return NONE;',
      '    if (*degree>1) { pgwt_p2_mutant_reached();return found; }\n    if (*degree!=1) return NONE;')
patch('M33.2', 33, 'source_seqs',
      '        if (exceptional(r)) note(w,degree ? "ambiguous_entry_failure" : "missing_entry_failure");',
      '        if (exceptional(r)) note(w,degree ? "ambiguous_entry_failure" : "missing_entry_failure");\n'
      '        if (degree>1) { pgwt_p2_mutant_reached();for (size_t z=0;access_ok(access) && z<entry_count(access);++z) '
      ' { entry source=entry_read(access,z);if (candidate(&source.r,r)) select_source(access,z); } }')
patch('M34.1', 34, 'syscall', '    return users==1 ? found : NONE;',
      '    if (failure.r.seq+1!=outcome.r.seq) { pgwt_p2_mutant_reached();return NONE; }\n'
      '    return users==1 ? found : NONE;')
patch('M34.2', 34, 'source_seqs',
      'if (o->kind==22 || o->kind==54 || o->kind==63 || (o->flags&4)) return hook(f)==2;',
      'if (o->kind==22 || o->kind==54 || o->kind==63 || (o->flags&4)) { '
      'pgwt_p2_mutant_reached();return hook(f)==6; }')
# The fault must also admit hook 6 to the candidate pool and its stage.
MUTANTS[-1]['before'] = [MUTANTS[-1]['before'],
                        '((f->val>>8)&255)!=2 ||\n        (hook(f)!=1 && hook(f)!=2)']
MUTANTS[-1]['after'] = [MUTANTS[-1]['after'],
                       '(((f->val>>8)&255)!=2 && hook(f)!=6) ||\n        (hook(f)!=1 && hook(f)!=2 && hook(f)!=6)']
patch('M35', 35, 'source_seqs', 'f->ts!=o->ts || f->seq>=o->seq',
      '(f->ts!=o->ts && !(f->ts<o->ts && (pgwt_p2_mutant_reached(),true))) || f->seq>=o->seq')
patch('M36', 36, 'kind', '        if (!call(&e->r) && !e->fragment && !e->point) continue;',
      '        if (e->r.kind==60) { e->point=true;pgwt_p2_mutant_reached(); }\n'
      '        if (!call(&e->r) && !e->fragment && !e->point) continue;')
outgoing('M37', 37, 'kind', '(e->r.kind==53 || e->r.kind==54) && (e->r.flags&256)', 'o.kind="unclassified_call";')
outgoing('M38.1', 38, 'kind', 'e->r.kind==66 && (e->r.flags&256)', 'o.kind="unclassified_call";')
outgoing('M38.2', 38, 'syscall', 'e->r.kind==66 && o.syscall.present', 'o.syscall.present=false;')
patch('M39', 39, 'ownership', '        if (call(r) && (r->flags&512)) e->conflict=true;',
      '        if (call(r) && (r->flags&512)) pgwt_p2_mutant_reached();')
patch('M40', 40, 'ownership', '        if (call(r) && (r->flags&512)) e->conflict=true;',
      '        if (call(r) && (r->flags&512)) { if (r->flags&256) pgwt_p2_mutant_reached();else e->conflict=true; }')
outgoing('M41', 41, 'end', 'e->fragment==FR_CLOSED && e->closing!=NONE',
         'o.end=some(entry_read(access,e->closing).r.end);')
patch('M42', 42, 'word', '            if (a->r.val==r->val) continue; /* same-word provenance, no restart */',
      '            if (r->val) { if (a->r.val!=r->val) pgwt_p2_mutant_reached();continue; }')
patch('M43', 43, 'id', '            if (a->r.val==r->val) continue; /* same-word provenance, no restart */',
      '            if (a->r.val==r->val) { active=i;e->start_known=true;entry_write(access,i,e);'
      'pgwt_p2_mutant_reached();continue; }')
patch('M44', 44, 'start', '        e->start_known=zero;',
      '        e->start_known=true;if (!zero) pgwt_p2_mutant_reached();')
patch('M45', 45, 'kind', '        if (!call(&e->r) && !e->fragment && !e->point) continue;',
      '        if (e->r.kind==1 && !e->r.val && e->r.seq==1) { e->point=true;pgwt_p2_mutant_reached(); }\n'
      '        if (!call(&e->r) && !e->fragment && !e->point) continue;')
MUTANTS[-1]['before'] = [MUTANTS[-1]['before'], EMIT]
MUTANTS[-1]['after'] = [MUTANTS[-1]['after'],
                       '        if (e->r.kind==1 && !e->r.val && e->r.seq==1) { '
                       'o.kind="store_wait";o.word=1;o.word_status="store";o.timing_source="store_probe";'
                       'o.start=some(0);o.end=some(e->r.ts);o.duration_ns=some(e->r.ts);'
                       'o.ownership="store";o.no_kernel_wait=false; }\n' + EMIT]
patch('M46', 46, 'kind', '        if (!eligible(access,r)) continue;',
      '        if (r->flags&64) { pgwt_p2_mutant_reached();continue; }\n        if (!eligible(access,r)) continue;')
outgoing('M47.1', 47, 'end_upper', 'e->fragment==FR_EXIT', 'o.end_upper.present=false;')
outgoing('M47.2', 47, 'end', 'e->fragment==FR_EXIT',
         'o.end=some(e->boundary);o.end_status="observed";o.kind="store_wait";')
outgoing('M47.3', 47, 'timing_source', 'e->fragment==FR_EXIT',
         'pgwt_waits_observation invented=o;invented.id=e->r.seq+1;'
         'invented.kind="end_not_observed";invented.timing_source="kernel_call";'
         'invented.call_seq=some(invented.id);invented.call_family="epoll";invented.syscall=some(232);'
         'int failure=sink->emit(sink->ctx,PGWT_WAITS_UPSERT,&invented);if (failure) return failure;')
outgoing('M48', 48, 'duration_ns', 'e->fragment==FR_STOP', 'o.duration_ns=some(e->boundary-e->r.ts);')

assert len(MUTANTS) == 63
assert {m['name'].split('.')[0] for m in MUTANTS} == {f'M{i:02}' for i in range(1, 49)}

# Extra product faults from the independent round-one review. These alter the
# indexed computations, not outgoing objects. Witnesses must come from the new
# randomized class, whose complete baseline objects come from the S/W oracles.
EXTRA_MUTANTS = []


def extra(name, field, before, after):
    EXTRA_MUTANTS.append(dict(name=name, field=field, filename='pure_waits.c', before=before, after=after))


extra('X01', 'source_seqs',
      '        if (candidate(&failure.r,&other.r)) ++users;',
      '        if (other.r.kind==62 || other.r.kind==63) { '
      'if (candidate(&failure.r,&other.r)) pgwt_p2_mutant_reached(); }\n'
      '        else if (candidate(&failure.r,&other.r)) ++users;')
extra('X02', 'start', 'r->end>=*stamp',
      '(r->end>*stamp || (r->end==*stamp && (pgwt_p2_mutant_reached(),false)))')
extra('X03', 'start', '(call(r) && (r->flags&(128|256|512)))',
      '(call(r) && ((r->flags&128 ? (pgwt_p2_mutant_reached(),0) : 0) | (r->flags&(256|512))))')
extra('X04', 'kind', '    return e->kind==61 || !(flags&64);',
      '    if (e->kind==61 && (flags&64)) pgwt_p2_mutant_reached();\n'
      '    return !(flags&64);')
extra('X05', 'episode', '!p->conflict && !e->conflict',
      '(!p->conflict || (pgwt_p2_mutant_reached(),true)) && !e->conflict')

# M35 must widen the timestamp index as well as the candidate predicate: the
# intended fault is accepting an earlier-stamped failure, not a dead predicate.
m35 = next(m for m in MUTANTS if m['name'] == 'M35')
m35['before'] = [m35['before'], 'size_t begin=lower_stamp(a,WAIT_FAILURES,stamp);']
m35['after'] = [m35['after'], 'size_t begin=0;']

# Round 2: decisions absent from this unit are explicitly recorded, rather
# than replaced by an unrelated field edit. They remain unqualified here.
UNEXPRESSIBLE = {
    'M59.1': 'equivalent at this boundary; covered upstream by pure-stream M37',
    'M61': 'Scenario id/description is absent from both the wire and the C evaluator interface; 02 and 61 are byte-identical.',
    'M74': 'Missing writer count has no wire representation; the reviewed logical adapter rejects it before C.',
}


def drop_source(name, witness, condition, index):
    outgoing(name, witness, 'source_seqs', condition,
             f'if (o.source_seqs.count>{index}) {{ '
             f'source_erase(access,{index},{index}+1); '
             '--o.source_seqs.count; }')


def raw_point(name, witness, condition):
    patch(name, witness, 'kind',
          '        if (!call(&e->r) && !e->fragment && !e->point) continue;',
          f'        if ({condition}) {{ e->point=true;{HIT} }}\n'
          '        if (!call(&e->r) && !e->fragment && !e->point) continue;')


outgoing('M49.1', 49, 'ownership', 'call(&e->r) && e->conflict', 'o.ownership="kernel";')
outgoing('M49.2', 49, 'duration_ns', 'e->fragment==FR_CLOSED && e->conflict',
         'o.duration_ns=some(e->boundary-e->r.ts);')
drop_source('M49.3', 49, 'call(&e->r) && e->conflict', 0)
outgoing('M50.1', 50, 'end', 'e->fragment==FR_EXIT && e->conflict',
         'for (size_t z=0;z<entry_count(access);++z) { entry source=entry_read(access,z);if (call(&source.r)) { '
         'o.end=some(source.r.ts);o.end_upper.present=false;o.kind="store_wait";break; } }')
outgoing('M50.2', 50, 'ownership', 'e->fragment==FR_EXIT && e->conflict', 'o.ownership="none";')
patch('M51.1', 51, 'end', '        if (barrier(r)) {',
      '        if (barrier(r)) { pgwt_p2_mutant_reached();continue; }\n        if (barrier(r)) {')
drop_source('M51.2', 51, 'e->fragment==FR_LOSS && o.source_seqs.count>2', 1)
patch('M51.3', 51, 'source_seqs', '    } else if (f->closing!=NONE) select_source(access,f->closing);',
      '    } else if (f->closing!=NONE) select_source(access,f->closing);\n'
      '    for (size_t z=0;access_ok(access) && z<entry_count(access);++z) { entry source=entry_read(access,z);if (barrier(&source.r) && '
      'source.r.ts<f->r.ts) { pgwt_p2_mutant_reached();select_source(access,z); } }')
patch('M52', 52, 'id', '    return e->kind==61 || !(flags&64);',
      '    if (e->kind==68 && !(flags&64)) { pgwt_p2_mutant_reached();return false; }\n'
      '    return e->kind==61 || !(flags&64);')
raw_point('M53', 53, 'e->r.kind==61 || e->r.kind==68')
patch('M54.1', 54, 'kind', '    *r=a->life->observations[a->position];*ordinal=a->position++;',
      '    *r=a->life->observations[a->position];*ordinal=a->position++;\n'
      '    if (r->kind==40 || r->kind==41 || r->kind==42 || r->kind==64) { '
      'pgwt_p2_mutant_reached();r->kind=20;r->seq=(uint32_t)a->position;r->end=r->ts;r->val=0x05000001; }', 'adapter.c')
patch('M54.2', 54, 'lifetimes', '        const pgwt_stream_lifetime *life=&stream->lifetimes[i];',
      '        const pgwt_stream_lifetime *life=&stream->lifetimes[i];\n'
      '        if (life->observation_count && !life->observations[0].seq) { pgwt_p2_mutant_reached();continue; }', 'adapter.c')
patch('M55', 55, 'kind',
      'return r->kind==20 || r->kind==22 || r->kind==53 || r->kind==54 || r->kind==66;',
      'return r->kind==67 ? (pgwt_p2_mutant_reached(),true) : '
      'r->kind==20 || r->kind==22 || r->kind==53 || r->kind==54 || r->kind==66;')
# Run facts are deliberately visible only to the adapter; these are boundary
# mutants, never changes to pure_stream.c or the immutable references.
def run_dependent(name, witness, absent=False):
    patch(name, witness, 'end',
          ['    bool first_observation, identity;',
           '    pgwt_waits_input original=in;',
           '    *r=a->life->observations[a->position];*ordinal=a->position++;'],
          ['    bool first_observation, identity;uint64_t mutant_adjust;',
           ('    a->mutant_adjust=0;\n'
            '    for (size_t z=0;z<stream->run_record_count;++z) '
            'if (stream->run_records[z].kind==77) a->mutant_adjust+=stream->run_records[z].end;\n'
            '    pgwt_waits_input original=in;' if not absent else
            '    a->mutant_adjust=1;\n'
            '    for (size_t z=0;z<stream->run_record_count;++z) '
            'if (stream->run_records[z].kind==70 || stream->run_records[z].kind==71 || '
            'stream->run_records[z].kind==73 || stream->run_records[z].kind==77) a->mutant_adjust=0;\n'
            '    pgwt_waits_input original=in;'),
           '    *r=a->life->observations[a->position];*ordinal=a->position++;\n'
           '    if (r->kind==20 && a->mutant_adjust) { pgwt_p2_mutant_reached();r->end+=a->mutant_adjust; }'],
          'adapter.c')


run_dependent('M56.1', 56)
patch('M56.2', 56, 'schema', '    TRY(write_text(a,"]}"));return 0;\n}\n#undef TRY',
      '    pgwt_p2_mutant_reached();TRY(write_text(a,"],\\\"run\\\":["));\n'
      '    for (size_t z=0;z<stream->run_record_count;++z) {\n'
      '        const pgwt_stream_record *r=&stream->run_records[z];\n'
      '        TRY(formatted(a,"%s{\\\"kind\\\":%u,\\\"ts\\\":%" PRIu64 '
      '",\\\"end\\\":%" PRIu64 ",\\\"val\\\":%u}",z ? "," : "",r->kind,r->ts,r->end,r->val));\n'
      '    }\n    TRY(write_text(a,"]}"));return 0;\n}\n#undef TRY', 'adapter.c')
run_dependent('M57', 57, absent=True)
patch('M58', 58, 'lifetimes', '        const pgwt_stream_lifetime *life=&stream->lifetimes[i];',
      '        const pgwt_stream_lifetime *life=&stream->lifetimes[i];\n'
      '        if (i && stream->lifetimes[i-1].pid==life->pid) { pgwt_p2_mutant_reached();continue; }', 'adapter.c')
patch('M59.2', 59, 'id', '        if (!call(&e->r) && !e->fragment && !e->point) continue;',
      '        if (k && entry_read(access,ordered_id(access,WAIT_SEQUENCE,k-1)).r.end==e->r.end) { pgwt_p2_mutant_reached();continue; }\n'
      '        if (!call(&e->r) && !e->fragment && !e->point) continue;')
patch('M60', 60, 'lifetimes', '    if (!stream->lifetime_count) TRY(evaluate_one(a,stream,NULL,stop));',
      '    if (!stream->lifetime_count) {\n'
      '        for (size_t z=0;z<stream->run_record_count;++z) if (stream->run_records[z].kind==77 && '
      'stream->run_records[z].end) {\n'
      '            pgwt_p2_mutant_reached();pgwt_stream_record r={0};r.kind=20;r.pid=7;r.seq=1;'
      'r.flags=24;r.val=0x05000001;r.end=stream->run_records[z].end;\n'
      '            pgwt_stream_lifetime invented={7,0,false,0,&r,1};\n'
      '            TRY(write_text(a,"{\\"pid\\":7,\\"lifetime_index\\":0,\\"exit_stamp\\":null,\\"observations\\":["));'
      'a->first_observation=true;TRY(evaluate_one(a,stream,&invented,stop));TRY(write_text(a,"]}"));break;\n'
      '        }\n'
      '        TRY(evaluate_one(a,stream,NULL,stop));\n'
      '    }', 'adapter.c')
# R01 mutants use the actual INVALID projection and successful no-lifetime
# evaluator call. Returning VALID (even with no payload) is the intended fault.
for name, witness in [('M62', 62), ('M63', 63), ('M64', 64), ('M65', 65)]:
    patch(name, witness, 'status',
          '        return formatted(a,"{\\"status\\":\\"INVALID\\",\\"reason\\":\\"%s\\"}",pgwt_stream_reason_name(stream->reason));',
          '        pgwt_p2_mutant_reached();return write_text(a,"{\\"status\\":\\"VALID\\",\\"lifetimes\\":[]}");', 'adapter.c')
    MUTANTS[-1]['invalid_witness'] = True
patch('M66', 66, 'reason',
      '        return formatted(a,"{\\"status\\":\\"INVALID\\",\\"reason\\":\\"%s\\"}",pgwt_stream_reason_name(stream->reason));',
      '        pgwt_p2_mutant_reached();return write_text(a,"{\\"status\\":\\"INVALID\\",\\"reason\\":\\"ADMISSION_REFUSED\\"}");', 'adapter.c')
MUTANTS[-1]['invalid_witness'] = True
outgoing('M67.1', 67, 'ownership', 'call(&e->r) && e->conflict', 'o.ownership="kernel";')
outgoing('M67.2', 67, 'duration_ns', 'call(&e->r) && e->conflict', 'o.duration_ns.present=false;')
omit_note('M68', 68, 'store_coverage_lost', '(e->r.flags&512)!=0')
patch('M69', 69, 'kind',
      'return r->kind==20 || r->kind==22 || r->kind==53 || r->kind==54 || r->kind==66;',
      'return r->kind==60 && (r->val&255)==1 ? (pgwt_p2_mutant_reached(),true) : '
      'r->kind==20 || r->kind==22 || r->kind==53 || r->kind==54 || r->kind==66;')
outgoing('M70.1', 70, 'id', 'e->r.kind==53 && e->episode!=e->r.seq', 'clear_sources(access);continue;')
outgoing('M70.2', 70, 'episode', 'e->r.kind==53 && e->episode!=e->r.seq', 'o.episode=o.id;')
patch('M71.1', 71, 'id', '        if (barrier(r)) {',
      '        if (extent(r) && r->ts==r->end) { pgwt_p2_mutant_reached();continue; }\n'
      '        if (barrier(r)) {')
patch('M71.2', 71, 'source_seqs', '    } else if (f->closing!=NONE) select_source(access,f->closing);',
      '    } else if (f->closing!=NONE) select_source(access,f->closing);\n'
      '    for (size_t z=0;access_ok(access) && z<entry_count(access);++z) { entry source=entry_read(access,z);if (extent(&source.r) && '
      'source.r.ts==f->r.ts && source.r.ts==source.r.end) '
      '{ pgwt_p2_mutant_reached();select_source(access,z); } }')
patch('M72', 72, 'episode', 'p->r.val==r->val &&', '(p->r.val==r->val || (pgwt_p2_mutant_reached(),true)) &&')
outgoing('M73', 73, 'ownership', '(e->r.flags&128) && e->conflict', 'o.ownership="kernel";')
outgoing('M75.1', 75, 'ownership', 'e->fragment==FR_BEFORE && !e->conflict', 'o.ownership="unknown";')
outgoing('M75.2', 75, 'end', 'e->fragment==FR_BEFORE', 'o.end=some(e->boundary);')
outgoing('M76.1', 76, 'no_kernel_wait', 'e->point && e->predecessor!=NONE', 'o.no_kernel_wait=true;')
drop_source('M76.2', 76, 'e->point && e->predecessor!=NONE', 0)
patch('M76.3', 76, 'start', '        if (i==first && anchor(access,i,&e->anchor)) { e->anchored=true;e->start_known=true; }',
      '        if (i==first && anchor(access,i,&e->anchor)) { pgwt_p2_mutant_reached(); }')
patch('M77.1', 77, 'kind', '            e->point=e->owner==NONE && r->val!=0;',
      '            if (e->owner!=NONE && (entry_read(access,e->owner).r.flags&256)) { pgwt_p2_mutant_reached();e->owner=NONE; }\n'
      '            e->point=e->owner==NONE && r->val!=0;')
patch('M77.2', 77, 'word', '            e->point=e->owner==NONE && r->val!=0;',
      '            if (e->owner!=NONE && (entry_read(access,e->owner).r.flags&256)) { pgwt_p2_mutant_reached();entry owner=entry_read(access,e->owner);owner.r.flags&=~256;owner.r.val=r->val;entry_write(access,e->owner,&owner); }\n'
      '            e->point=e->owner==NONE && r->val!=0;')
patch('M78', 78, 'kind',
      ['            pending=r->kind==20 ? i : NONE;armed=false;',
       '            if (previous!=NONE) {\n'
      '                entry prior=entry_read(access,previous);\n'
      '                if (prior.r.kind==30) { e->predecessor=previous;e->owner=prior.owner; }\n'
      '            }'],
      ['            if (pending!=NONE && armed && e->episode==e->r.seq) { pgwt_p2_mutant_reached(); }\n'
      '            else armed=false;\n'
      '            pending=r->kind==20 ? i : NONE;',
       '            if (pending!=NONE && armed) { e->predecessor=previous;e->owner=pending; }\n'
      '            else if (previous!=NONE) {\n'
      '                entry prior=entry_read(access,previous);\n'
      '                if (prior.r.kind==30) { e->predecessor=previous;e->owner=prior.owner; }\n'
      '            }'])
patch('M79.1', 79, 'episode', '        } else if (r->kind==66) {\n            pending=NONE;armed=false;',
      '        } else if (r->kind==66) {\n            pgwt_p2_mutant_reached();')
# The recognized triple's consumed markers no longer clear the preserved P;
# its following epoll call therefore spuriously joins P's earlier episode.
patch('M79.2', 79, 'source_seqs', '        if (e->consumed) { previous=i;continue; }',
      '        if (e->consumed) { pgwt_p2_mutant_reached();e->owner=NONE; }')
patch('M80', 80, 'kind', '    return e->kind==61 || !(flags&64);',
      '    if (e->kind==68 && (flags&64)) { pgwt_p2_mutant_reached();return true; }\n'
      '    return e->kind==61 || !(flags&64);')
patch('M81', 81, 'ownership', 'return (a>c?a:c) < (b<d?b:d);',
      'return (a>c?a:c) <= (b<d?b:d) ? (pgwt_p2_mutant_reached(),true) : false;')
# Widen the index pruning and sweep too: a predicate-only edit cannot reach
# the touching endpoints intentionally pruned by these paths.
MUTANTS[-1]['before'] = [MUTANTS[-1]['before'], 'if (interval_maximum(v,mid)<=a) return false;',
                        'point ? e->r.ts>b : e->r.ts>=b', 'previous_end>e->r.ts ||',
                        'entry_read(access,ordered_id(access,WAIT_SUPPORTS,next)).r.ts<e->r.end)']
# W3a owns the complete fault: both backends now use the same sweep and query.
MUTANTS[-1]['after'] = [MUTANTS[-1]['after'],
                       'if (interval_maximum(v,mid)<a) return false;',
                       'point ? e->r.ts>b : e->r.ts>b', '(previous_end>=e->r.ts && (pgwt_p2_mutant_reached(),true)) ||',
                       '(entry_read(access,ordered_id(access,WAIT_SUPPORTS,next)).r.ts<=e->r.end && (pgwt_p2_mutant_reached(),true)))']
patch('M82', 82, 'start', '    size_t active=NONE,first=NONE; bool zero=false;',
      '    size_t active=NONE,first=NONE; bool zero=in->lifetime_index>0;\n'
      '    if (zero) pgwt_p2_mutant_reached();')
patch('M83', 83, 'episode', 'hook(r)==1 || hook(r)==2 || hook(r)==5 || hook(r)==6',
      'hook(r)==1 || hook(r)==2 || (hook(r)==3 && (pgwt_p2_mutant_reached(),true)) || hook(r)==5 || hook(r)==6')
patch('M84', 84, 'episode', 'hook(r)==1 || hook(r)==2 || hook(r)==5 || hook(r)==6',
      '(hook(r)==1 && (pgwt_p2_mutant_reached(),false)) || hook(r)==2 || hook(r)==5 || hook(r)==6')
patch('M85', 85, 'episode', '        if (transparent(r)) continue;',
      '        if (r->kind==1 && !r->val) { pgwt_p2_mutant_reached();continue; }\n'
      '        if (transparent(r)) continue;')
patch('M86.1', 86, 'source_seqs', '            e->point=e->owner==NONE && r->val!=0;',
      '            if (e->owner!=NONE && entry_read(access,e->owner).r.val!=r->val) { pgwt_p2_mutant_reached();e->owner=NONE; }\n'
      '            e->point=e->owner==NONE && r->val!=0;')
patch('M86.2', 86, 'word', '            e->point=e->owner==NONE && r->val!=0;',
      '            if (e->owner!=NONE) { pgwt_p2_mutant_reached();entry owner=entry_read(access,e->owner);owner.r.val=r->val;entry_write(access,e->owner,&owner); }\n'
      '            e->point=e->owner==NONE && r->val!=0;')
patch('M87', 87, 'source_seqs', '            e->point=e->owner==NONE && r->val!=0;',
      '            if (!r->val && e->owner!=NONE) { pgwt_p2_mutant_reached();e->owner=NONE; }\n'
      '            e->point=e->owner==NONE && r->val!=0;')
patch('M88.1', 88, 'source_seqs', 'point ? e->r.ts<=a && a<endpoint(e)',
      'point ? (e->r.ts<a || (e->r.ts==a && (pgwt_p2_mutant_reached(),false))) && a<endpoint(e)')
patch('M88.2', 'barrier-tie', 'source_seqs', 'if (mode==1 && barrier(x)!=barrier(y)) return barrier(x);',
      'if (mode==1 && barrier(x)!=barrier(y)) { pgwt_p2_mutant_reached();return !barrier(x); }')
patch('M89.1', 89, 'start', '    if (!found || !agree || word==s->val || !s->val) return false;',
      '    if (found) pgwt_p2_mutant_reached();\n    return false;')
# Avoid unreachable-variable compiler diagnostics while skipping the old scan's
# decision via a reached, runtime condition.
MUTANTS[-1]['after'] = '    if (found && (pgwt_p2_mutant_reached(),true)) return false;\n' + MUTANTS[-1]['before']
patch('M89.2', 89, 'start', '    if (!found || !agree || word==s->val || !s->val) return false;',
      '    if (found && !word) { pgwt_p2_mutant_reached();return false; }\n' +
      '    if (!found || !agree || word==s->val || !s->val) return false;')
patch('M89.3', 'exit-stamp', 'start', '*stamp=(r->flags&128) ? r->end : r->ts;',
      '*stamp=(r->flags&128) ? (pgwt_p2_mutant_reached(),r->ts) : r->ts;')
# Admit the raw kind-2 anchor to the source selection, retain its actual zero
# sequence, and let the serializer report that deliberately wrong set. Without
# the serializer allowance this would be a protocol failure, never a kill.
patch('M89.4', 89, 'source_seqs',
      ['    } else if (f->closing!=NONE) select_source(access,f->closing);',
       '        o.source_seqs=finish_sources(access,false);'],
      ['    } else if (f->closing!=NONE) select_source(access,f->closing);\n'
       '    if (f->anchored && !anchor_count(access)) for (size_t z=0;access_ok(access) && z<entry_count(access);++z) { entry source=entry_read(access,z); '
       'if (source.r.kind==2 && source.r.ts==f->anchor) '
       '{ pgwt_p2_mutant_reached();source_insert(access,z); } }',
       '        o.source_seqs=finish_sources(access,true);'])
MUTANTS[-1]['patches'] = [('adapter.c', 'if (a->chunk[j]<=last) return -4;',
                         'if ((i+j || a->chunk[j]) && a->chunk[j]<=last) return -4;')]
patch('M90.1', 90, 'start', '(call(r) && (r->flags&(128|256|512)))',
      '(call(r) && (r->flags&256 ? (pgwt_p2_mutant_reached(),false) : (r->flags&(128|512))))')
for suffix, kind in [('2', 61), ('4', 68)]:
    patch('M90.'+suffix, 90, 'start', 'if (extent(r) && r->ts<=s->ts && r->end>=*stamp) return false;',
          f'if (extent(r) && r->ts<=s->ts && r->end>=*stamp) {{ '
          f'if (r->kind=={kind}) pgwt_p2_mutant_reached();else return false; }}')
patch('M90.3', 90, 'start', '(r->kind==60 && hook(r)>=1 && hook(r)<=5)',
      '(r->kind==60 && hook(r)>=1 && hook(r)<=5 && (pgwt_p2_mutant_reached(),false))')
patch('M91', 91, 'start', '        if (!found || t>*stamp) { found=true;*stamp=t;word=r->val;agree=true; }',
      '        if (r->val==s->val) { pgwt_p2_mutant_reached();continue; }\n'
      '        if (!found || t>*stamp) { found=true;*stamp=t;word=r->val;agree=true; }')
outgoing('M92.1', 92, 'call_family', 'e->r.kind==66 && e->r.val>>24==10', 'o.call_family="file";')
outgoing('M92.2', 92, 'call_family', 'e->r.kind==66 && e->r.val>>24!=10 && !(e->r.flags&256)',
         'o.call_family="unknown";o.syscall.present=false;')
outgoing('M92.3', 92, 'syscall', 'e->r.kind==53 && o.syscall.present', 'o.syscall.present=false;')
patch('M93.1', 93, 'start', '        e->store_eligible=true;',
      '        e->store_eligible=true;\n'
      '        if ((r->flags&64) && ordered_count(access,WAIT_EXTENTS)) { pgwt_p2_mutant_reached();active=NONE;zero=false; }')
patch('M93.2', 93, 'start', '        if (!r->val) { zero=true;continue; }',
      '        if (!r->val) { if (r->flags&64) { pgwt_p2_mutant_reached();zero=false; }else zero=true;continue; }')
drop_source('M94.1', 94, 'call(&e->r) && o.source_seqs.count>3', 2)
patch('M94.2', 94, 'episode', '            if (pending!=NONE) { e->owner=pending;armed=true; }',
      '            if (pending!=NONE) { e->owner=pending;\n'
      '                if (armed) { pgwt_p2_mutant_reached();entry prior=entry_read(access,pending);prior.episode=r->seq;entry_write(access,pending,&prior); }\n'
      '                armed=true; }')
patch('M95.1', 95, 'source_seqs', '    return users==1 ? found : NONE;',
      '    if (users>1) pgwt_p2_mutant_reached();\n    return found;')
patch('M95.2', 95, 'source_seqs',
      '        if (exceptional(r)) note(w,degree ? "ambiguous_entry_failure" : "missing_entry_failure");',
      '        if (exceptional(r)) note(w,degree ? "ambiguous_entry_failure" : "missing_entry_failure");\n'
      '        if (degree==1) for (size_t z=0;access_ok(access) && z<entry_count(access);++z) { entry source=entry_read(access,z);if (candidate(&source.r,r)) '
      '{ pgwt_p2_mutant_reached();select_source(access,z); } }')
patch('M96.1', 54, 'identity', '    pgwt_waits_input original=in;',
      '    pgwt_stream_result clone=*stream;pgwt_p2_mutant_reached();in.source_token=&clone;\n'
      '    pgwt_waits_input original=in;', 'adapter.c')
patch('M96.2', 56, 'nonmutation', '            rc=evaluate_stream(a,&stream);identity=a->identity;emits=a->emits;',
      '            rc=evaluate_stream(a,&stream);identity=a->identity;emits=a->emits;\n'
      '            if (!rc && stream.run_record_count) { pgwt_p2_mutant_reached();stream.run_records[0].val^=1; }', 'driver.c')

# M35's earlier-stamp fault must widen BOTH sides of the relation, including
# all competing later-stamped outcomes for the selected earlier failure.
m35['before'].append('begin=lower_stamp(a,WAIT_SUPPORTS,stamp);')
m35['after'].append('begin=0;')
m35['before'].append('if (other.r.ts>stamp) break;\n        if (candidate(&failure.r,&other.r)) ++users;')
m35['after'].append('if (candidate(&failure.r,&other.r)) ++users;')
