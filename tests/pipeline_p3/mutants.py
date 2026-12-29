"""All AM alternatives and eleven product faults, with unique text anchors.

Each alternative is a separate build, an independently named witness, a hit
on the changed production path and a targeted complete-object assertion.
Only temporary computational copies are edited. No expected side is changed.
"""
HIT = 'pgwt_a_mutant_reached();'
MUTANTS = []
PRODUCT = []


def patch(name, witness, field, before, after, filename='pure_accounting.c', product=False):
    (PRODUCT if product else MUTANTS).append(dict(name=name, witness=witness, field=field,
                                                  before=before, after=after, filename=filename))


OBS = '    observation_state state=observation_read(access),*p=&state;'
# The shared reducer appends the support, then its row and count, in S's order.
# A support change edits a copy of the stored support descriptor only, so the
# row and count are still derived from the unchanged support, as in S, where
# the fault rewrote the stored support after the row and count were built.
SUPPORT = ('    TRY(raw_output_append(access,&s,NULL));\n'
           '    if (s.word.known) {')
COUNT = '    if (has_count) TRY(count_append(access,&c));'
# Typed arrival-order raw scan, the shared equivalent of the resident array loop.
RAW_SCAN = ('for (uint64_t z=0;z<raw_count(access,RAW_ARRIVAL);++z) { raw witness;'
            'TRY(raw_read(access,RAW_ARRIVAL,z,&witness));const pgwt_stream_record *r=&witness.r;')
POST_MASK = '    TRY(output_supports(access,union_ready));'


def reinterpret(name, witness, field, condition, change):
    patch(name, witness, field, OBS,
          OBS + '\n    pgwt_waits_observation wrong=*o;\n    if (' + condition + ') { ' + HIT + ' ' + change + ' } o=&wrong;')


def support_change(name, witness, condition, change):
    patch(name, witness, 'classes', SUPPORT,
          '    support stored=s;if (' + condition + ') { ' + HIT + ' support *wrong=&stored; ' + change + ' }\n'
          '    TRY(raw_output_append(access,&stored,NULL));\n    if (s.word.known) {')


def count_change(name, witness, condition, change):
    patch(name, witness, 'counts', COUNT,
          '    if (' + condition + ') { ' + HIT + ' ' + change + ' }\n' + COUNT)


def raw_counts(name, witness, condition, category=1):
    patch(name, witness, 'counts', POST_MASK,
          '    TRY(output_supports(access,union_ready));\n    for (uint64_t z=0;z<raw_count(access,RAW_ARRIVAL);++z) { raw witness;TRY(raw_read(access,RAW_ARRIVAL,z,&witness));const pgwt_stream_record *r=&witness.r;if (@condition@) { pgwt_a_mutant_reached();count extra={0};extra.t=@stamp@;extra.observation=r->seq;extra.word=(pgwt_a_word){true,r->val};extra.category=@category@;TRY(count_append(access,&extra));pgwt_a_row row={classes[0],NULL,extra.word};if (access.backend!=A_RESIDENT) { TRY(row_append(access,&row)); } else { prepare *p=access.resident;TRY(push(p->m,&p->rows,&row)); } } }'.replace('@condition@', condition).replace('@stamp@', 'r->end' if category == 0 else 'r->ts').replace('@category@', str(category)))


# AM: all alternatives are enumerated explicitly, including alternatives for
# which the frozen numeric words cannot separate lexical ordering.
patch('M01.fields', 1, 'schema',
      ['        invalid ? "INVALID_STREAM":bad_window ? "INVALID_WINDOW":"OK"));',
       '    TRY(string(q,invalid ? pgwt_stream_reason_name(reason):bad_window ? "INVALID_WINDOW":NULL));',
       '    TRY(formatted(q,",\\"window_index\\":%" PRIu64 ",\\"status\\":\\"%s\\",\\"reason\\":",index,'],
      ['        invalid ? "INVALID_STREAM":bad_window ? "INVALID_WINDOW":"OK"));',
       '    pgwt_a_mutant_reached();',
       '    TRY(formatted(q,",\\"window_index\\":%" PRIu64 ",\\"status\\":\\"%s\\"",index,'])
patch('M01.no-answer', 1, 'schema',
      '    TRY(text(q,"{\\"scenario\\":"));TRY(string(q,scenario));',
      '    if (!q->lives.n && !invalid && !bad_window) { ' + HIT + ' return 0; }\n'
      '    TRY(text(q,"{\\"scenario\\":"));TRY(string(q,scenario));')
SELECT = 'if (t<q->window.l || t>=q->window.r || t>life->b) continue;'
patch('M02.right-inclusive', 2, 'counts', SELECT,
      'if ((pgwt_a_mutant_reached(),t<q->window.l) || t>q->window.r || t>life->b) continue;')
patch('M02.left-exclusive', 2, 'counts', SELECT,
      'if ((pgwt_a_mutant_reached(),t<=q->window.l) || t>=q->window.r || t>life->b) continue;')
patch('M02.apportion', 2, 'scheduler',
      ['            if (length<e-s) bits|=1u<<9;',
       'TRY(add(&f->cpu,num(item->value.segment.cpu)));',
       'TRY(add(&f->rq,num(item->value.segment.rq)));TRY(add(&f->asleep,num(item->value.segment.asleep)));'],
      ['            if (length<e-s) pgwt_a_mutant_reached();',
       'TRY(add(&f->cpu,num(item->value.segment.cpu*length/(item->value.segment.e-item->value.segment.s))));',
       'TRY(add(&f->rq,num(item->value.segment.rq*length/(item->value.segment.e-item->value.segment.s))));'
       'TRY(add(&f->asleep,num(item->value.segment.asleep*length/(item->value.segment.e-item->value.segment.s))));'])
patch('M03.closing-values', 3, 'scheduler', '    uint64_t dp=b->p-a->p,ds=b->s-a->s;',
      '    pgwt_a_mutant_reached();uint64_t dp=b->p,ds=b->s;')
patch('M04.bridge-gap', 4, 'classes', '            } else s.row.class_name=unclassified ? classes[1]:classes[3];', '            } else { s.row.class_name=unclassified ? classes[1]:classes[3];if (!unclassified) for (uint64_t z=0;z<support_count(access);++z) { support wrong;TRY(support_read(access,z,&wrong));if (wrong.named) { pgwt_a_mutant_reached();s.row.class_name=classes[0];s.row.word=wrong.word;break; } } }')
patch('M04.omit-outside', 4, 'classes', '            TRY(contribution(&row->f,length,bits,item));',
      '            if (eq(key.class_name,classes[3])) { ' + HIT + ' } else TRY(contribution(&row->f,length,bits,item));')
patch('M05.earlier-zero', 5, 'classes',
      '    if (store || eq(o->timing_source,"point")) s.s=o->observed_at;',
      '    if (store || eq(o->timing_source,"point")) { s.s=o->observed_at;'
      'if (store) ' + RAW_SCAN +
      'if (r->kind==1 && !r->val && r->ts<s.s) { ' + HIT + ' s.s=r->ts; } } }')
reinterpret('M06.invent-start', 6, 'classes', 'eq(o->timing_source,"store_probe") && !o->start.present',
            'wrong.start=opt(o->observed_at);wrong.start_status="observed";wrong.ownership="store";'
            'if (o->end.present) wrong.duration_ns=opt(o->end.value-o->observed_at);')
support_change('M06.drop-subrow-word', 6, 'store && !o->start.present', 'wrong->word.known=false;')
patch('M07.lexical', 'lexical', 'classes',
      '    return wordcmp(x->word,y->word);',
      '    if (x->word.known && y->word.known) { char a[16],b[16];'
      'snprintf(a,sizeof(a),"%" PRIu32,x->word.value);snprintf(b,sizeof(b),"%" PRIu32,y->word.value);'
      + HIT + ' return strcmp(a,b); } return wordcmp(x->word,y->word);')
patch('M07.merge-counts', 7, 'counts',
      'query_row *row=find_row(q,life,key);\n                if (!row) return -4;\n                TRY(add(&row->counts[category],num(1)));',
      'query_row *row=find_row(q,life,key);\n                if (row) { ' + HIT + ' row=&((query_row *)q->rows.p)[life->begin]; }'
      '\n                if (!row) return -4;\n                TRY(add(&row->counts[category],num(1)));')
patch('M08.redundant-completion', 8, 'counts', COUNT,
      COUNT + '\n    if (store && s.named && has_count) ' + RAW_SCAN +
      'if (r->kind==1 && r->val==o->word && r->ts>o->observed_at && r->ts<s.e) { '
      + HIT + ' count extra=c;extra.t=r->ts;TRY(count_append(access,&extra)); } }')
patch('M08.discard-boundary', 8, 'scheduler',
      '        } else if (k==1 || k==30 || k==31 || k==32 || k==50 || k==67)\n'
      '            TRY(add_snapshot(access,r->ts,r->pre0,r->slp0));',
      '        } else if (k==1 || k==30 || k==31 || k==32 || k==50 || k==67)\n'
      '            { bool skip=false;if (k==1 && r->seq>1) { raw_position previous;'
      'if (!raw_source(access,r->seq-1,&previous) && previous.value.r.kind==1 && previous.value.r.val==r->val) '
      '{ skip=true;' + HIT + ' } }'
      'if (!skip) TRY(add_snapshot(access,r->ts,r->pre0,r->slp0)); }')
reinterpret('M09.exit-as-close', 9, 'counts', 'eq(o->timing_source,"store_probe") && eq(o->end_status,"unobserved_bounded")',
            'wrong.kind="store_wait";wrong.end=o->end_upper;wrong.end_status="observed";wrong.ownership="store";'
            'wrong.duration_ns=opt(o->end_upper.value-o->start.value);')
patch('M09.publish-bounded', 9, 'scheduler',
      '            if (eq(s.row.class_name,classes[2])) s.reasons|=1u<<1;',
      '            if (eq(s.row.class_name,classes[2])) pgwt_a_mutant_reached();')
reinterpret('M10.complete-at-stop', 10, 'counts', 'eq(o->timing_source,"store_probe") && eq(o->kind,"open_at_stop")',
            'wrong.kind="store_wait";wrong.end=opt(p->in->stop);wrong.end_status="observed";wrong.ownership="store";'
            'wrong.duration_ns=opt(p->in->stop-o->start.value);')
count_change('M11.bound-as-return', 11, 'eq(o->kind,"end_not_observed")', 'c.category=0;')
support_change('M11.named-bound', 11, 'eq(o->kind,"end_not_observed")', 'wrong->named=true;wrong->uncertain=false;')
patch('M12.double-disposition', 12, 'counts', COUNT,
      COUNT + '\n    if (eq(o->kind,"end_not_observed") && note(o,"terminated")) { ' + HIT +
      ' count extra=c;extra.category=0;TRY(count_append(access,&extra)); }')
patch('M13.require-predecessor', 13, 'coverage',
      '    TRY(read_raw(access,cursor));',
      '    TRY(read_raw(access,cursor));if (raw_count(access,RAW_ARRIVAL)==1) { raw sole;TRY(raw_read(access,RAW_ARRIVAL,0,&sole));if (sole.r.kind==53) { pgwt_a_mutant_reached();raw_input_state wrong=raw_state_read(access);wrong.a.present=false;raw_state_write(access,&wrong); } }')
reinterpret('M13.erase-known-word', 13, 'classes', 'eq(o->kind,"open_at_stop") && eq(o->timing_source,"kernel_call")',
            'wrong.word_unknown=true;wrong.word_status="unknown";')
support_change('M14.named-file-endpoints', 14, 'eq(o->call_family,"file") && eq(o->kind,"open_at_stop")',
               'wrong->named=true;wrong->uncertain=false;')
support_change('M15.ignore-ownership-occupation', 15, 'eq(o->kind,"completed_kernel_call") && eq(o->ownership,"unknown")',
               'wrong->named=true;wrong->uncertain=false;')
count_change('M15.ignore-ownership-count', 15, 'eq(o->kind,"completed_kernel_call") && eq(o->ownership,"unknown")',
             'c.category=0;')
reinterpret('M16.word-zero', 16, 'classes', 'eq(o->kind,"unclassified_call")',
            'wrong.kind="completed_kernel_call";wrong.word_unknown=false;wrong.word=0;wrong.word_status="entry";')
support_change('M16.outside', 16, 'eq(o->kind,"unclassified_call")', 'wrong->unclassified=false;')
support_change('M17.exclude-uncertainty', 17, 'eq(o->kind,"unclassified_call")', 'wrong->uncertain=false;')
count_change('M17.drop-unclassified-count', 17, 'eq(o->kind,"unclassified_call")', 'has_count=false;')
reinterpret('M18.unknown-exit-word', 18, 'classes', 'eq(o->word_status,"exit")',
            'wrong.word_unknown=true;wrong.word_status="unknown";wrong.kind="unclassified_call";')
count_change('M18.entry-stamp', 'exit-stamp', 'eq(o->kind,"completed_kernel_call") && eq(o->word_status,"exit")',
             'c.t=o->start.value;')
raw_counts('M19.raw62-count', 19, 'r->kind==62', category=0)
patch('M19.ignore-endpoints', 19, 'scheduler',
      'k==20 || k==22 || k==53 || k==54 || k==62 || k==63 || k==66',
      'k==20 || k==22 || k==53 || k==54 || (k==62 ? (pgwt_a_mutant_reached(),false):false) || k==63 || k==66')
patch('M20.raw63-named', 20, 'classes',
      '        s.uncertain=v.conflict;s.cause=s.uncertain ? 0:-1;',
      '        s.uncertain=v.conflict;s.cause=s.uncertain ? 0:-1;'
      'if (v.r.kind==63) { ' + HIT + ' s.named=true;s.word=(pgwt_a_word){true,v.r.val};'
      'pgwt_a_row row={classes[0],NULL,s.word};TRY(raw_output_append(access,NULL,&row)); }')
support_change('M21.point-duration', 21, 'eq(o->kind,"point")', 'wrong->e=wrong->s+1;wrong->named=true;')
count_change('M21.point-at-exit', 21, 'eq(o->kind,"point")', 'c.t=p->b;')
count_change('M21.omit-row-point', 21, 'eq(o->kind,"point")', 'has_count=false;')
raw_counts('M22.every-raw32', 22, 'r->kind==32')
count_change('M23.per-episode', 23, 'eq(o->kind,"completed_kernel_call") && o->episode!=o->id', 'has_count=false;')
raw_counts('M24.attached-latch-point', 24, 'r->kind==32 && r->val')
reinterpret('M24.substitute-latch-word', 24, 'classes', 'eq(o->kind,"completed_kernel_call")',
            RAW_SCAN + 'if (r->kind==32 && r->val) wrong.word=r->val; }')
count_change('M25.drop-orphan-point', 25, 'eq(o->kind,"point") && !o->no_kernel_wait', 'has_count=false;')
count_change('M26.complete-bound', 26, 'eq(o->kind,"end_not_observed")', 'c.category=0;')
raw_counts('M26.consumed-marker', 26, 'r->kind==32 && r->val')
SEGMENT_PUSH = '            TRY(push(p->m,&p->segments,&s));'
patch('M27.sum-supports', 27, 'classes', '            TRY(segment_append(access,&s));', '            { size_t total=0;for (unsigned z=0;z<5;++z) total+=active_causes[z];if (!active_masks && total>1) { pgwt_a_mutant_reached();TRY(segment_append(access,&s)); } }\n            TRY(segment_append(access,&s));')
WORD_SELECT = '                uint64_t value=distinct==1 ? ((uint64_t *)p->words.p)[word_xor]:0;'
patch('M27.choose-conflicting-word', 27, 'classes', '                uint64_t value=0;if (distinct==1) TRY(word_read(access,word_xor,&value));', '                uint64_t value=0;if (distinct==1) TRY(word_read(access,word_xor,&value));\n                if (distinct>1) for (uint64_t z=0;z<support_count(access);++z) { support wrong;TRY(support_read(access,z,&wrong));if (wrong.active && wrong.uncertain) { pgwt_a_mutant_reached();value=wrong.word.known ? (uint64_t)wrong.word.value+1:0;break; } }')
support_change('M28.store-priority', 28, 'store || kernel',
               'wrong->uncertain=false;wrong->named=store && !o->word_unknown;')
support_change('M28.call-priority', 28, 'store || kernel',
               'wrong->uncertain=false;wrong->named=kernel && !o->word_unknown;')
patch('M28.restore-remainders', 28, 'classes', '                TRY(row_append(access,&s.row));', '                TRY(row_append(access,&s.row));{ size_t total=0;for (unsigned z=0;z<5;++z) total+=active_causes[z];if (total==1 && s.row.word.known) { pgwt_a_mutant_reached();s.row.class_name=classes[0];s.row.cause=NULL; } }')
patch('M29.exclude-raw-remainder', 29, 'classes',
      '        s.uncertain=v.conflict;s.cause=s.uncertain ? 0:-1;',
      '        if (v.conflict) pgwt_a_mutant_reached();s.uncertain=false;s.cause=-1;')
SNAP_SPAN = 'if (k==20 || k==22 || k==53 || k==54 || k==62 || k==63 || k==66) {'
patch('M30.counter-snapshots', 30, 'scheduler', SNAP_SPAN,
      'if (k==20 || k==22 || k==53 || k==54 || k==62 || k==63 || k==66 || (k==61 && (pgwt_a_mutant_reached(),true))) {')
patch('M30.loss-overlay', 30, 'classes', ['            if (active_masks) s.row.class_name=classes[4];', '            TRY(segment_append(access,&s));'], ['            if (active_masks && (pgwt_a_mutant_reached(),false)) s.row.class_name=classes[4];', '            TRY(segment_append(access,&s));\n            if (active_masks) { segment overlay=s;overlay.row=(pgwt_a_row){classes[4],NULL,{false,0}};overlay.reasons|=1;TRY(segment_append(access,&overlay)); }'])
ADDRESS_SNAPSHOT = '        else if (k==68 && (r->val==1 || r->val==2)) TRY(add_snapshot(access,r->end,r->pre0,r->slp0));'
patch('M31.also-at-start', 31, 'scheduler', ADDRESS_SNAPSHOT,
      '        else if (k==68 && (r->val==1 || r->val==2)) { TRY(add_snapshot(access,r->end,r->pre0,r->slp0));'
      'if (r->val==1) { ' + HIT + ' TRY(add_snapshot(access,r->ts,r->pre0,r->slp0)); } }')
patch('M32.reason3-snapshot', 'reason3-end', 'scheduler', ADDRESS_SNAPSHOT,
      '        else if (k==68 && (r->val==1 || r->val==2 || (r->val==3 && (pgwt_a_mutant_reached(),true)))) '
      'TRY(add_snapshot(access,r->end,r->pre0,r->slp0));')
patch('M33.sum-mask-lengths', 33, 'classes', '            TRY(segment_append(access,&s));', '            if (active_masks>1) { pgwt_a_mutant_reached();TRY(segment_append(access,&s)); }\n            TRY(segment_append(access,&s));')
support_change('M34.restore-before-loss', 34, 'eq(o->kind,"completed_kernel_call") && eq(o->ownership,"unknown")',
               'wrong->uncertain=false;wrong->named=true;')
MASK_COUNT = '        TRY(masked(union_masks,v.s,v.e,&intersects));\n        if (intersects) { c[i].category=5;TRY(count_write(access,rank,&c[i])); }'
patch('M35.keep-named', 35, 'counts', MASK_COUNT,
      '        TRY(masked(union_masks,v.s,v.e,&intersects));\n        if (intersects) { pgwt_a_mutant_reached();TRY(count_write(access,rank,&c[i])); }')
patch('M35.erase-completion', 35, 'counts', MASK_COUNT,
      '        TRY(masked(union_masks,v.s,v.e,&intersects));\n        if (intersects) { pgwt_a_mutant_reached();c[i].t=UINT64_MAX;TRY(count_write(access,rank,&c[i])); }')
patch('M35.query-clipped-mask', 35, 'counts',
      '            if (category<0) return -4;',
      '            if (category<0) return -4;'
      'if (category==5 && q->window.l>=t && item->value.count.word.known) { ' + HIT + ' category=0; }')
# These two AM alternatives govern W interpretation before accounting. The
# mutants change temporary copies of the real dependency, and exercise the
# real chain. Their baseline dependency files remain byte-identical.
patch('M36.reconstruct-in-loss', 36, 'counts',
      '        if (!eligible(access,r)) continue;',
      '        if (!eligible(access,r)) pgwt_a_mutant_reached();', filename='pure_waits.c')
patch('M36.omit-qualification', 36, 'qualifications',
      '            if (address && !(r->flags&64)) p->quals|=1u<<0;',
      '            if (address && !(r->flags&64)) pgwt_a_mutant_reached();')
patch('M37.discard-empty-before-W', 37, 'counts',
      '{ return extent(r) || (r->kind==60 && hook(r)==4); }',
      '{ return (extent(r) && (r->ts<r->end || (pgwt_a_mutant_reached(),false))) || (r->kind==60 && hook(r)==4); }',
      filename='pure_waits.c')
patch('M37.positive-empty-mask', 37, 'classes',
      '            interval m={v.r.ts,v.r.end,v.ordinal};',
      '            interval m={v.r.ts,v.r.end,v.ordinal};if (m.s==m.e) { ' + HIT + ' ++m.e; }')
patch('M38.ignore-hook4-mask', 38, 'classes',
      '        if (r->kind!=60 || (r->val&255)!=4) continue;',
      '        if (r->kind!=60 || (r->val&255)!=4) continue;pgwt_a_mutant_reached();continue;')
for payload, p, s in (('errno', 'r->pre0', '0'), ('syscall', '0', 'r->slp0')):
    patch('M39.' + payload + '-snapshot', 39, 'scheduler', ADDRESS_SNAPSHOT,
          ADDRESS_SNAPSHOT + '\n        else if (k==60) { ' + HIT +
          ' TRY(add_snapshot(access,r->ts,' + p + ',' + s + ')); }')
EVIDENCE_CASE = '    switch(k) { case 1:case 20:case 22:case 30:case 31:case 32:case 50:case 53:'
patch('M40.witness-envelope', 40, 'coverage', EVIDENCE_CASE,
      '    if (k==2) { ' + HIT + ' return true; }\n' + EVIDENCE_CASE)
patch('M40.scheduler-envelope', 40, 'coverage', EVIDENCE_CASE,
      '    if (k==40 || k==41 || k==42) { ' + HIT + ' return true; }\n' + EVIDENCE_CASE)
patch('M41.diagnostic-split', 41, 'scheduler', ADDRESS_SNAPSHOT,
      ADDRESS_SNAPSHOT + '\n        else if (k==40 || k==41 || k==42) { ' + HIT + ' TRY(add_snapshot(access,r->ts,0,0)); }')
patch('M42.carry-forward', 42, 'scheduler', '    raw_visit(access);*found=l<pair_count(access) && out->t==t;return 0;', '    raw_visit(access);*found=l<pair_count(access) && out->t==t;if (!*found && l) { pgwt_a_mutant_reached();TRY(pair_read(access,l-1,out));*found=true; }return 0;')
patch('M42.terminal-pre1', 42, 'scheduler',
      ['static const char *const classes[]={"named_wait","unclassified_kernel_call",',
       '        if (r->kind==73) { if (count<2) ++count;value=r->end;positive|=r->end>0; }',
       'static int collect_snapshots(accounting_access access)\n{\n    raw_input_state state=raw_state_read(access),*p=&state;'],
      ['static uint64_t wrong_terminal_pre1;static bool wrong_terminal_known;\n'
       'static const char *const classes[]={"named_wait","unclassified_kernel_call",',
       '        if (r->kind==78) { wrong_terminal_pre1=r->pre1;wrong_terminal_known=true; }\n'
       '        if (r->kind==73) { if (count<2) ++count;value=r->end;positive|=r->end>0; }',
       'static int collect_snapshots(accounting_access access)\n{\n    raw_input_state state=raw_state_read(access),*p=&state;\n'
       '    if (wrong_terminal_known) { ' + HIT + ' TRY(add_snapshot(access,p->in->stop,wrong_terminal_pre1,0)); }'])
POINT_SNAP = '        } else if (k==1 || k==30 || k==31 || k==32 || k==50 || k==67)'
patch('M43.omit-retry', 43, 'scheduler', POINT_SNAP,
      '        } else if (k==1 || (k==30 ? (pgwt_a_mutant_reached(),false):false) || k==31 || k==32 || k==50 || k==67)')
patch('M43.omit-timeout', 43, 'scheduler', POINT_SNAP,
      '        } else if (k==1 || k==30 || (k==31 ? (pgwt_a_mutant_reached(),false):false) || k==32 || k==50 || k==67)')
patch('M44.zero-is-null', 44, 'scheduler',
      ['if (available) TRY(integer(q,f->cpu));else TRY(text(q,"null"));',
       'if (available) TRY(integer(q,f->rq));else TRY(text(q,"null"));',
       'if (available) TRY(integer(q,f->asleep));else TRY(text(q,"null"));'],
      ['if (available && !zero(f->cpu)) TRY(integer(q,f->cpu));else { ' + HIT + ' TRY(text(q,"null")); }',
       'if (available && !zero(f->rq)) TRY(integer(q,f->rq));else { ' + HIT + ' TRY(text(q,"null")); }',
       'if (available && !zero(f->asleep)) TRY(integer(q,f->asleep));else { ' + HIT + ' TRY(text(q,"null")); }'])
patch('M44.force-asleep', 44, 'scheduler',
      'TRY(add(&f->asleep,num(item->value.segment.asleep)));',
      'TRY(add(&f->asleep,num(item->value.segment.asleep ? item->value.segment.asleep : (pgwt_a_mutant_reached(),1))));')
REGRESSION = '    if (b->p<a->p || b->s<a->s) return 1u<<4;'
DELTAS = '    uint64_t dp=b->p-a->p,ds=b->s-a->s;'
patch('M45.wrap-negative-P', 45, 'scheduler', REGRESSION,
      '    if (b->p<a->p) pgwt_a_mutant_reached();if (b->s<a->s) return 1u<<4;')
patch('M45.clamp-negative-P', 45, 'scheduler', [REGRESSION, DELTAS],
      ['    if (b->p<a->p) pgwt_a_mutant_reached();if (b->s<a->s) return 1u<<4;',
       '    uint64_t dp=b->p<a->p ? 0:b->p-a->p,ds=b->s-a->s;'])
patch('M45.remove-completion', 45, 'counts',
      '            uint64_t t=item->value.count.stamp;if (t<q->window.l || t>=q->window.r || t>life->b) continue;',
      '            if (life->quals&(1u<<6)) { ' + HIT + ' continue; }\n'
      '            uint64_t t=item->value.count.stamp;if (t<q->window.l || t>=q->window.r || t>life->b) continue;')
patch('M46.only-P-monotone', 46, 'scheduler', REGRESSION,
      '    if (b->s<a->s) pgwt_a_mutant_reached();if (b->p<a->p) return 1u<<4;')
patch('M47.clamp-CPU', 47, 'scheduler',
      ['    number sum=num(dp);if (add(&sum,num(ds)) || ncmp(sum,num(length))>0) return 1u<<5;',
       '                s.cpu=s.e-s.s-s.rq-s.asleep;'],
      ['    number sum=num(dp);if (add(&sum,num(ds)) || ncmp(sum,num(length))>0) { ' + HIT +
       ' if (rq) *rq=dp;if (asleep) *asleep=ds;return 0; }',
       '                s.cpu=s.rq>s.e-s.s || s.asleep>s.e-s.s-s.rq ? 0:s.e-s.s-s.rq-s.asleep;'])
PAIR = '        pair v={first.t,first.p,first.s,j-i>1};TRY(pair_append(access,&v));'
SNAPSHOT_NEW = '    snapshot s={0};s.t=t;s.p=rq;s.s=asleep;return snapshot_append(access,&s);'
for choice in ('first', 'last', 'minimum', 'maximum'):
    before = [PAIR]
    if choice in ('first', 'last'):
        before += ['typedef struct { uint64_t t,p,s; } snapshot;', SNAPSHOT_NEW]
        after = ['        snapshot chosen=first;for (uint64_t z=i+1;z<j;++z) { snapshot w;TRY(snapshot_read(access,z,&w));'
                 'if (w.order' + ('<' if choice == 'first' else '>') + 'chosen.order) chosen=w; }'
                 'if (j-i>1) pgwt_a_mutant_reached();pair v={first.t,chosen.p,chosen.s,false};'
                 'TRY(pair_append(access,&v));',
                 'typedef struct { uint64_t t,p,s,order; } snapshot;',
                 '    snapshot s={0};s.t=t;s.p=rq;s.s=asleep;s.order=snapshot_count(access);return snapshot_append(access,&s);']
    elif choice == 'minimum':
        after = ['        if (j-i>1) pgwt_a_mutant_reached();pair v={first.t,first.p,first.s,false};TRY(pair_append(access,&v));']
    else:
        after = ['        if (j-i>1) pgwt_a_mutant_reached();snapshot z;TRY(snapshot_read(access,j-1,&z));'
                 'pair v={first.t,z.p,z.s,false};TRY(pair_append(access,&v));']
    patch('M48.' + choice, 48, 'scheduler', before, after)

# M42.terminal-pre1 deliberately introduces a wrong run-to-process cache in
# the temporary product copy. This reaches the literal terminal-counter misuse
# despite the clean interface withholding that field from prepare. No header
# or oracle changes, and no fabricated output-field mutation, are involved.
NOT_EXPRESSED = []

patch('X01.lost-endpoint', 4, 'classes',
      '        TRY(add_event(access,lo(e,b),idx,end,e<=b ? role:0));',
      '        TRY(add_event(access,lo(e,b),idx,end==1 ? (pgwt_a_mutant_reached(),0):end,e<=b ? role:0));', product=True)
patch('X02.word-multiplicity', 89, 'classes', '                    uint64_t index;size_t count;TRY(word_index_read(access,&s,&index));TRY(word_count_read(access,index,&count));bool was=count!=0;TRY(multiplicity(&count,insert));', '                    uint64_t index;size_t count;TRY(word_index_read(access,&s,&index));TRY(word_count_read(access,index,&count));bool was=count!=0;pgwt_a_mutant_reached();count=insert ? 1:0;', product=True)
patch('X03.stale-heap-end', 7, 'classes', '                support s;TRY(support_read(access,ev.index,&s));bool insert=type==2;s.active=insert;', '                support s;TRY(support_read(access,ev.index,&s));bool insert=type==2;if (!insert && s.named) pgwt_a_mutant_reached();s.active=insert || s.named;', product=True)
# The membership conflict is the assignment together with its re-read and
# explicit write-back; the fault restricts both to an overlapping anchor.
CONFLICT_MARK = ('                raw current;TRY(raw_read(access,RAW_ARRIVAL,source.rank,&current));\n'
                 '                current.conflict=true;TRY(raw_arrival_write(access,source.rank,&current));\n'
                 '            }')
patch('X04.excluded-anchor-membership', 'anchor', 'classes',
      '                (r->r.kind==62 || r->r.kind==63)) {\n' + CONFLICT_MARK,
      '                (r->r.kind==62 || r->r.kind==63)) { pgwt_a_mutant_reached();'
      'uint64_t end=o->end.present ? o->end.value:o->end_upper.present ? o->end_upper.value:p->in->stop;'
      'if (r->r.end>o->observed_at && r->r.ts<end) {\n' + CONFLICT_MARK + ' }', product=True)
# The shared adjacency loop reads typed pair copies; one anchor serves M75 and X05.
ADJACENT = ('        pair before,after;TRY(pair_read(access,i-1,&before));TRY(pair_read(access,i,&after));\n'
            '        unsigned bits=arithmetic(&before,&after,after.t-before.t,NULL,NULL);')
patch('X05.bridge-conflicting-snapshots', 75, 'qualifications',
      ADJACENT,
      '        pair before,after;TRY(pair_read(access,i,&after));if (after.conflict) continue;uint64_t previous=i-1;'
      'TRY(pair_read(access,previous,&before));'
      'while (previous && before.conflict) { pgwt_a_mutant_reached();--previous;TRY(pair_read(access,previous,&before)); }\n'
      '        unsigned bits=arithmetic(&before,&after,after.t-before.t,NULL,NULL);', product=True)
patch('X06.coalesced-boundaries', 68, 'scheduler', '            TRY(segment_append(access,&s));', '            { uint64_t n=segment_count(access);segment previous={0};if (n) TRY(segment_transfer(access,n-1,&previous,NULL));if (n && !rowcmp(&previous.row,&s.row,NULL)) { pgwt_a_mutant_reached();previous.e=s.e;previous.cpu+=s.cpu;previous.rq+=s.rq;previous.asleep+=s.asleep;previous.reasons|=s.reasons;TRY(segment_transfer(access,n-1,NULL,&previous)); } else TRY(segment_append(access,&s)); }', product=True)
patch('X07.truncated-sums', 'wide', 'scheduler', '    *a=out; return 0;',
      '    if (out.v[1] || out.v[2] || out.v[3]) pgwt_a_mutant_reached();'
      'out.v[1]=out.v[2]=out.v[3]=0;*a=out;return 0;', product=True)
patch('X08.nullable-subtotal', 89, 'scheduler',
      ['    char format[512],digits[40];unsigned char frame_reservation[4096];',
       'TRY(scheduler(q,&row->f));TRY(text(q,",\\"counts\\":"));',
       'TRY(triple(q,f,!zero(f->split) || zero(f->length)));',
       'TRY(triple(q,f,ncmp(f->length,f->split)==0));'],
      ['    char format[512],digits[40];bool nullable_parent;unsigned char frame_reservation[4096];',
       'q->nullable_parent=eq(row->key.class_name,classes[2]);if (q->nullable_parent) pgwt_a_mutant_reached();'
       'TRY(scheduler(q,&row->f));q->nullable_parent=false;TRY(text(q,",\\"counts\\":"));',
       'TRY(triple(q,f,q->nullable_parent || !zero(f->split) || zero(f->length)));',
       'TRY(triple(q,f,q->nullable_parent || ncmp(f->length,f->split)==0));'], product=True)
patch('X09.query-local-catalog', 7, 'classes',
      '        query_row *row=&rows[i];if (row->key.cause) continue;',
      '        query_row *row=&rows[i];if (zero(row->f.length)) { pgwt_a_mutant_reached();continue; }'
      'if (row->key.cause) continue;', product=True)
patch('X10.duplicate-lifetime-count', 2, 'counts',
      '                if (!row) return -4;\n                TRY(add(&row->counts[category],num(1)));',
      '                if (!row) return -4;pgwt_a_mutant_reached();'
      'TRY(add(&life->counts[category],num(1)));TRY(add(&row->counts[category],num(1)));', product=True)

VARIANT_COUNTS = {1: 2, 2: 3, 3: 1, 4: 2, 5: 1, 6: 2, 7: 2, 8: 2, 9: 2, 10: 1,
                  11: 2, 12: 1, 13: 2, 14: 1, 15: 2, 16: 2, 17: 2, 18: 2, 19: 2, 20: 1,
                  21: 3, 22: 1, 23: 1, 24: 2, 25: 1, 26: 2, 27: 2, 28: 3, 29: 1, 30: 2,
                  31: 1, 32: 1, 33: 1, 34: 1, 35: 3, 36: 2, 37: 2, 38: 1, 39: 2, 40: 2,
                  41: 1, 42: 2, 43: 2, 44: 2, 45: 3, 46: 1, 47: 1, 48: 4}

patch('X11.wrapping-delta-sum', 'overflow', 'scheduler',
      '    number sum=num(dp);if (add(&sum,num(ds)) || ncmp(sum,num(length))>0) return 1u<<5;',
      '    pgwt_a_mutant_reached();if (dp+ds>length) return 1u<<5;', product=True)

# Round two. These operate on decision/index/adapter paths, never the oracle.
SNAP_DEDUP = ('    for (uint64_t i=0;i<snapshot_count(access);++i) { snapshot v;raw_visit(access);TRY(snapshot_read(access,i,&v));'
              'if (!n || snapcmp(&v,&kept,NULL)) { if (n!=i) TRY(snapshot_write(access,n,&v));++n;kept=v; } }')
patch('M49.agreement-is-conflict', 49, 'scheduler', SNAP_DEDUP,
      '    for (uint64_t i=0;i<snapshot_count(access);++i) { snapshot v;raw_visit(access);TRY(snapshot_read(access,i,&v));'
      'if (n && !snapcmp(&v,&kept,NULL)) pgwt_a_mutant_reached();if (n!=i) TRY(snapshot_write(access,n,&v));++n;kept=v; }')
patch('M50.outer-endpoints-only', 50, 'qualifications',
      POINT_SNAP+'\n            TRY(add_snapshot(access,r->ts,r->pre0,r->slp0));',
      POINT_SNAP+'\n            { bool interior=false;for (uint64_t z=0;;++z) { support w;\n'
      '#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD\n'
      '            if (access.backend==A_EXTERNAL) { if (z==access.external->tapes[AE_SUPPORT].count) break;'
      'TRY(ae_read(access.external,AE_SUPPORT,z,&w)); } else\n'
      '#endif\n'
      '            { if (z==access.resident->supports.n) break;w=((support *)access.resident->supports.p)[z]; }\n'
      '            if (w.from_w && w.s<r->ts && r->ts<w.e) interior=true; }'
      'if (interior) pgwt_a_mutant_reached();else TRY(add_snapshot(access,r->ts,r->pre0,r->slp0)); }')
WAKE_STATE = 'out->state=count==0 ? "absent":count>1 ? "multiple":value ? "positive":"zero";'
patch('M51.absent-is-zero', 51, 'scheduler', WAKE_STATE,
      'if (!count) pgwt_a_mutant_reached();out->state=count==0 ? "zero":count>1 ? "multiple":value ? "positive":"zero";')
patch('M51.empty-is-unavailable', 51, 'scheduler',
      'TRY(triple(q,f,!zero(f->split) || zero(f->length)));',
      'if (zero(f->length)) pgwt_a_mutant_reached();TRY(triple(q,f,!zero(f->split)));')
WAKE_BIT = '            if (wake->downward_bias) bits|=1u<<8;'
for suffix, target, condition in [('one-pid', 52, 'life->pid==7'),
                                  ('one-segment', 'wake-local', 's==life->a.value'),
                                  ('one-window', 52, 'q->window.l==0')]:
    patch('M52.'+suffix, target, 'scheduler', WAKE_BIT,
          '            if (wake->downward_bias) { '+HIT+' if ('+condition+') bits|=1u<<8; }')
WAKE_SCAN = '        if (r->kind==73) { if (count<2) ++count;value=r->end;positive|=r->end>0; }'
WAKE_VALUE = 'out->value=(pgwt_waits_optional){count==1,value};out->downward_bias=positive;return 0;'
patch('M53.sum-counters', 53, 'missing_wake', [WAKE_SCAN, WAKE_STATE, WAKE_VALUE],
      ['        if (r->kind==73) { '+HIT+' if (count<2) ++count;value+=r->end;positive|=r->end>0; }',
       'out->state=count==0 ? "absent":value ? "positive":"zero";',
       'out->value=(pgwt_waits_optional){count>0,value};out->downward_bias=positive;return 0;'])
for choice in ('first','last'):
    update = 'if (!count) { value=r->end;positive=r->end>0; }' if choice=='first' else 'value=r->end;positive=r->end>0;'
    patch('M53.select-'+choice, 53, 'missing_wake', WAKE_SCAN,
          '        if (r->kind==73) { '+HIT+' '+update+' count=1; }')
patch('M53.drop-second-reason', 53, 'scheduler', WAKE_BIT,
      '            if (wake->downward_bias) { '+HIT+' bits=1u<<8; }')
patch('M54.accept-no-flag16', 54, 'status', 'FIELD(r->seq>0);FIELD(f&16);',
      'FIELD(r->seq>0);if (!(f&16)) pgwt_a_mutant_reached();', filename='pure_stream.c')
BAD_WINDOW = '    bool invalid=reason!=PGWT_STREAM_VALID,bad_window=!q->window.valid || q->window.l>=q->window.r;'
for ident in (54,55):
    patch(f'M{ident}.query-before-refusal', ident, 'status', BAD_WINDOW,
          BAD_WINDOW+'\n    if (invalid && bad_window) { '+HIT+' invalid=false; }')
patch('M55.salvage-no-terminal', 55, 'status', '    REQUIRE(terminals>0, UNFINISHED);',
      '    if (!terminals) pgwt_a_mutant_reached();', filename='pure_stream.c')
patch('M56.trust-terminal-close', 56, 'status',
      '    REQUIRE(writer.close_status!=PGWT_STREAM_CLOSE_ERROR, WRITER_CLOSE_FAILED);',
      '    if (writer.close_status==PGWT_STREAM_CLOSE_ERROR) pgwt_a_mutant_reached();', filename='pure_stream.c')
patch('M57.default-writer-errors', 57, 'status',
      '    try:\n        data, close, errors = WIRE.encode(fixture)',
      '    global MUTANT_REACHED\n    if "writer_write_errors" not in fixture["inputs"]:\n'
      '        MUTANT_REACHED = True\n        fixture = copy.deepcopy(fixture)\n'
      '        fixture["inputs"]["writer_write_errors"] = 0\n'
      '    try:\n        data, close, errors = WIRE.encode(fixture)', filename='request_adapter.py')

WINDOW_FIELDS = '    return (True, w[0], w[1]) if valid_window(w) else (False, 0, 0)'
def logical_window(name, condition, change):
    patch(name, 58, 'status', WINDOW_FIELDS,
          '    global MUTANT_REACHED\n    if '+condition+':\n        MUTANT_REACHED = True\n        '+change+'\n'+WINDOW_FIELDS,
          filename='request_adapter.py')
logical_window('M58.boolean', 'type(w) is list and len(w)==2 and type(w[0]) is bool',
               'return True, int(w[0]), w[1]')
logical_window('M58.string', 'type(w) is list and len(w)==2 and type(w[1]) is str',
               'return True, w[0], int(w[1])')
logical_window('M58.fraction', 'type(w) is list and len(w)==2 and type(w[1]) is float',
               'return True, w[0], int(w[1])')
logical_window('M58.oversized', 'type(w) is list and len(w)==2 and type(w[1]) is int and w[1]>MAX',
               'return True, w[0], w[1] & MAX')
logical_window('M58.shape', 'type(w) is list and len(w)>2', 'return True, w[0], w[1]')
# The frozen 2^64 bound truncates to zero and remains invalid. A separate
# generated bound 2^64+10 wraps to a positive bound and separates this fault.
next(m for m in MUTANTS if m['name']=='M58.oversized')['witness']='oversized-window'
patch('M59.equal-edges', 59, 'status', BAD_WINDOW,
      '    bool invalid=reason!=PGWT_STREAM_VALID,bad_window=!q->window.valid || q->window.l>q->window.r;'
      '\n    if (q->window.valid && q->window.l==q->window.r) pgwt_a_mutant_reached();')
MUTANTS[-1]['extra'] = [dict(filename='request_adapter.py', before=WINDOW_FIELDS,
    after='    if type(w) is list and len(w)==2 and all(type(n) is int for n in w) and 0<=w[0]==w[1]<=MAX:\n'
          '        return True, w[0], w[1]\n'+WINDOW_FIELDS)]
patch('M60.swap-reversed', 60, 'status', WINDOW_FIELDS,
      '    global MUTANT_REACHED\n    if type(w) is list and len(w)==2 and all(type(n) is int for n in w) and 0<=w[1]<w[0]<=MAX:\n'
      '        MUTANT_REACHED = True\n        return True, w[1], w[0]\n'+WINDOW_FIELDS, filename='request_adapter.py')

patch('M61.combine-cumulative-lifetimes', 61, 'scheduler',
      ['static const char *const classes[]={"named_wait","unclassified_kernel_call",', '    snapshot s={0};s.t=t;s.p=rq;s.s=asleep;return snapshot_append(access,&s);', '    TRY(prepare_release(access,2));\n    return output_tail(access,stream_rows);'],
      ['static uint64_t wrong_previous_p,wrong_previous_s;\nstatic bool wrong_previous_known;\nstatic const char *const classes[]={"named_wait","unclassified_kernel_call",', '    if (wrong_previous_known && p->in->lifetime_index && t==p->a.value) { pgwt_a_mutant_reached(); rq=wrong_previous_p;asleep=wrong_previous_s; }\n    snapshot s={0};s.t=t;s.p=rq;s.s=asleep;return snapshot_append(access,&s);', '    bool wrong_save=pair_count(access)!=0;pair wrong_last={0};if (wrong_save) TRY(pair_read(access,pair_count(access)-1,&wrong_last));\n    TRY(prepare_release(access,2));\n    if (wrong_save) { wrong_previous_known=true;wrong_previous_p=wrong_last.p;wrong_previous_s=wrong_last.s; }\n    return output_tail(access,stream_rows);'])
patch('M62.carry-zero-store', 62, 'counts',
      ['    size_t active=NONE,first=NONE; bool zero=false;',
       '    }\n}\n/* Provenance queries must not revisit ineligible stores'],
      ['    static uint32_t wrong_pid;static bool wrong_zero;\n'
       '    size_t active=NONE,first=NONE; bool zero=wrong_pid==in->pid && wrong_zero;'
       'if (zero) pgwt_a_mutant_reached();wrong_pid=in->pid;',
       '    }\n    wrong_zero=zero;\n}\n/* Provenance queries must not revisit ineligible stores'], filename='pure_waits.c')
patch('M62.allocate-reuse-gap', 62, 'coverage',
      ['static const char *const classes[]={"named_wait","unclassified_kernel_call",', '    TRY(read_raw(access,cursor));'],
      ['static uint64_t wrong_previous_b;\nstatic const char *const classes[]={"named_wait","unclassified_kernel_call",', '    TRY(read_raw(access,cursor));{ raw_input_state wrong_state=raw_state_read(access),*p=&wrong_state;if (p->in->lifetime_index && p->a.present && wrong_previous_b<p->a.value) { pgwt_a_mutant_reached(); p->a=opt(wrong_previous_b); }wrong_previous_b=p->b;raw_state_write(access,p); }'])
patch('M63.binary64-totals', 63, 'scheduler', DELTAS,
      '    pgwt_a_mutant_reached();uint64_t dp=(uint64_t)((double)b->p-(double)a->p),ds=(uint64_t)((double)b->s-(double)a->s);')
CLIP = '            uint64_t left=hi(s,q->window.l),right=lo(e,q->window.r);if (left>=right) continue;'
patch('M64.binary64-stamps', 64, 'classes',
      ['static uint64_t lo(uint64_t a,uint64_t b) { return a<b ? a:b; }', CLIP],
      ['static uint64_t lo(uint64_t a,uint64_t b) { return a<b ? a:b; }\n'
       'static uint64_t wrong_round_stamp(uint64_t t) { double d=(double)t;return d>=18446744073709551616.0 ? UINT64_MAX:(uint64_t)d; }',
       '            pgwt_a_mutant_reached();uint64_t left=hi(wrong_round_stamp(s),wrong_round_stamp(q->window.l)),right=lo(wrong_round_stamp(e),wrong_round_stamp(q->window.r));if (left>=right) continue;'])
patch('M64.boundary-overflow', 64, 'classes', CLIP,
      '            pgwt_a_mutant_reached();uint64_t left=hi(s,q->window.l),right=lo(e+1,q->window.r+1)-1;if (left>=right) continue;')
patch('M65.exit-from-zero', 65, 'coverage', '    TRY(read_raw(access,cursor));',
      '    TRY(read_raw(access,cursor));if (raw_count(access,RAW_ARRIVAL)==1) { raw sole;TRY(raw_read(access,RAW_ARRIVAL,0,&sole));if (sole.r.kind==50) { pgwt_a_mutant_reached();raw_input_state wrong=raw_state_read(access);wrong.a=opt(0);raw_state_write(access,&wrong); } }')
patch('M66.extend-boundary', 66, 'coverage',
      '        if (evidence(v.r.kind)) {',
      '        if (evidence(v.r.kind)) { if (v.r.ts>p->b) { '+HIT+' p->b=v.r.ts; }')
patch('M66.post-boundary-count', 'post-boundary', 'counts', SELECT,
      'if ((pgwt_a_mutant_reached(),t<q->window.l) || t>=q->window.r) continue;')
patch('M67.require-duration', 67, 'counts', MASK_COUNT,
      '        if (v.s==v.e) { pgwt_a_mutant_reached();c[i].t=UINT64_MAX;TRY(count_write(access,rank,&c[i])); }\n        TRY(masked(union_masks,v.s,v.e,&intersects));\n        if (intersects) { c[i].category=5;TRY(count_write(access,rank,&c[i])); }')
patch('M67.require-envelope-occupation', 67, 'counts', SELECT,
      'if ((pgwt_a_mutant_reached(),!life->a.present || life->a.value>=life->b) || t<q->window.l || t>=q->window.r || t>life->b) continue;')
patch('M68.drop-interior-snapshot', 68, 'scheduler', POINT_SNAP,
      '        } else if (k==1 || (k==30 ? (pgwt_a_mutant_reached(),false):false) || k==31 || k==32 || k==50 || k==67)')
def clone(name, original, witness, field=None):
    entry=next(m for m in MUTANTS+PRODUCT if m['name']==original).copy()
    entry.update(name=name,witness=witness)
    if field: entry['field']=field
    MUTANTS.append(entry)
clone('M68.invent-query-snapshot', 'M02.apportion', 68)
patch('M69.uncertainty-before-loss', 69, 'classes',
      '            if (active_masks) s.row.class_name=classes[4];',
      '            if (active_masks && distinct) pgwt_a_mutant_reached();'
      'if (active_masks && !distinct) s.row.class_name=classes[4];')
patch('M69.discard-secondary-reasons', 69, 'scheduler',
      '            TRY(contribution(&row->f,length,bits,item));',
      '            if (bits) { '+HIT+' bits&=0u-bits; }\n            TRY(contribution(&row->f,length,bits,item));')
patch('M69.double-clipped-length', 69, 'classes',
      '            uint64_t length=right-left;uint32_t bits=item->value.segment.reasons;',
      '            uint64_t length=right-left;if (length<e-s) { '+HIT+' length*=2; }'
      'uint32_t bits=item->value.segment.reasons;')
PREDECESSOR = '            if (i) { const pgwt_stream_record *prev=&previous.r;s.s=span(prev->kind) ? prev->end:prev->ts; }'
patch('M70.first67-from-zero', 'first67-earlier-span', 'classes', PREDECESSOR,
      PREDECESSOR+'\n        else { '+HIT+' s.s=0; }')
for category in (0,2):
    raw_counts('M70.invent-'+('completion' if category==0 else 'unclassified'), 70, 'r->kind==67', category)

patch('M71.thread-hits-as-waits', 71, 'counts',
      ['static const char *const classes[]={"named_wait","unclassified_kernel_call",', WAKE_SCAN, COUNT],
      ['static uint64_t wrong_thread_hits;\nstatic const char *const classes[]={"named_wait","unclassified_kernel_call",',
       WAKE_SCAN+'\n        if (r->kind==77) wrong_thread_hits+=r->end;',
       COUNT+'\n    if (wrong_thread_hits && s.word.known && has_count) { '+HIT+' count extra=c;extra.t=p->in->stop;extra.category=0;'
       'for (uint64_t z=0;z<wrong_thread_hits;++z) TRY(count_append(access,&extra));wrong_thread_hits=0; }'])
patch('M71.fabricate-thread-lifetimes', 71, 'lifetimes',
      '    for (size_t i=0;i<stream->lifetime_count;++i) {\n        const pgwt_stream_lifetime *life=&stream->lifetimes[i];',
      '    size_t wrong_threads=0;for (size_t z=0;z<stream->run_record_count;++z) if (stream->run_records[z].kind==77) ++wrong_threads;'
      '\n    for (size_t i=0;i<stream->lifetime_count+wrong_threads;++i) {\n'
      '        pgwt_stream_record fake_record={0};pgwt_stream_lifetime fake_life={0};'
      'const pgwt_stream_lifetime *life;'
      'if (i<stream->lifetime_count) life=&stream->lifetimes[i];else { '+HIT+
      ' fake_record.pid=UINT32_MAX-(uint32_t)wrong_threads+(uint32_t)(i-stream->lifetime_count);'
      'fake_record.kind=20;fake_record.seq=1;fake_record.flags=24;fake_record.ts=fake_record.end=stop;fake_record.val=83886081;'
      'fake_life.pid=fake_record.pid;fake_life.observations=&fake_record;fake_life.observation_count=1;life=&fake_life; }', filename='adapter.c')
patch('M71.post-stop-diagnostic-evidence', 71, 'qualifications', EVIDENCE_CASE,
      '    if (k==41) { '+HIT+' return true; }\n'+EVIDENCE_CASE)
patch('M72.label-infers-missing-call', 72, 'counts',
      '    if (!invalid && !bad_window) { TRY(catalogs(q,cursor));TRY(accumulate(q,cursor,wake)); }',
      '    if (!invalid && !bad_window) { TRY(catalogs(q,cursor));TRY(accumulate(q,cursor,wake));'
      'if (eq(scenario,"72") && q->rows.n) { '+HIT+' TRY(add(&((query_row *)q->rows.p)[0].counts[0],num(1))); } }')
patch('M72.unsupported-correction', 72, 'scheduler', '    if (rq) *rq=dp;',
      '    if (rq) { '+HIT+' *rq=dp+1; }')
patch('M73.barrier-end-for-support', 73, 'counts',
      '(!interrupted.present || r->r.ts<interrupted.value)) interrupted=opt(r->r.ts);',
      '(!interrupted.present || r->r.ts<interrupted.value)) { '+HIT+' interrupted=opt(r->r.end); }')
patch('M73.barrier-end-for-disposition', 73, 'counts',
      '    else if (loss_end) { c.t=s.e;c.category=3; }',
      '    else if (loss_end) { c.t=s.e;c.category=3;'
      + RAW_SCAN + 'if (barrier(r) && r->ts==s.e) { '+HIT+' c.t=r->end;break; } } }')
patch('M74.closed-address-edge', 74, 'qualifications',
      'if (current.e<=t) l=mid+1;else r=mid;',
      'pgwt_a_mutant_reached();if (current.e<t) l=mid+1;else r=mid;')
# Skip conflicted entries in an adjacency iterator. X05 instead bridges with
# a backward index scan; keep the two computational recipes distinct.
patch('M75.skip-conflicted-adjacency', 75, 'qualifications',
      ['    uint64_t pairs=pair_count(access);',
       '    for (uint64_t i=1;i<pairs;++i) {\n        raw_visit(access);',
       ADJACENT],
      ['    uint64_t pairs=pair_count(access);uint64_t previous=UINT64_MAX;',
       '    for (uint64_t i=0;i<pairs;++i) {\n        raw_visit(access);'
       'pair current;TRY(pair_read(access,i,&current));if (current.conflict) { '+HIT+' continue; }'
       'if (previous==UINT64_MAX) { previous=i;continue; }',
       '        pair before,after;TRY(pair_read(access,previous,&before));TRY(pair_read(access,i,&after));\n'
       '        unsigned bits=arithmetic(&before,&after,after.t-before.t,NULL,NULL);previous=i;'])
patch('M76.query-local-qualifications', 76, 'qualifications',
      ['                life->quals|=1u<<(unsigned)found;',
       '            uint64_t length=right-left;uint32_t bits=item->value.segment.reasons;'],
      ['                pgwt_a_mutant_reached();',
       '            uint64_t length=right-left;uint32_t bits=item->value.segment.reasons;'
       'if (bits&(1u<<4)) life->quals|=1u<<6;if (bits&(1u<<5)) life->quals|=1u<<3;'
       'if (bits&(1u<<3)) life->quals|=1u<<4;'])
patch('M76.lifetime-failure-poisons-local-split', 76, 'scheduler',
      '            if (length<e-s) bits|=1u<<9;',
      '            if (life->quals&(1u<<6)) { '+HIT+' bits|=1u<<4; }\n            if (length<e-s) bits|=1u<<9;')
patch('M77.omit-reason2-end', 'reason2-conflict', 'qualifications', ADDRESS_SNAPSHOT,
      '        else if (k==68 && (r->val==1 || (r->val==2 && (pgwt_a_mutant_reached(),false)))) TRY(add_snapshot(access,r->end,r->pre0,r->slp0));')
patch('M77.also-at-start', 77, 'scheduler', ADDRESS_SNAPSHOT,
      '        else if (k==68 && (r->val==1 || r->val==2)) { TRY(add_snapshot(access,r->end,r->pre0,r->slp0));'
      'if (r->val==2) { '+HIT+' TRY(add_snapshot(access,r->ts,r->pre0,r->slp0)); } }')
clone('M78.masked-named-completion', 'M35.keep-named', 78)
clone('M78.erase-unattributed-completion', 'M35.erase-completion', 78)
support_change('M79.erase-open-word', 79, 'kernel && eq(o->kind,"open_at_stop")', 'wrong->word.known=false;')
support_change('M79.open-is-named', 79, 'kernel && eq(o->kind,"open_at_stop")', 'wrong->uncertain=false;wrong->named=true;')
clone('M79.publish-open-split', 'M09.publish-bounded', 79)
count_change('M79.complete-open', 79, 'kernel && eq(o->kind,"open_at_stop")', 'c.category=0;')
patch('M80.publish-CPU-alone', 80, 'scheduler',
      ['    vector lives,rows;pgwt_a_item item;pgwt_a_window window;',
       '    bool invalid=reason!=PGWT_STREAM_VALID,bad_window=!q->window.valid || q->window.l>=q->window.r;',
       '            TRY(contribution(&row->f,length,bits,item));',
       'if (available) TRY(integer(q,f->cpu));else TRY(text(q,"null"));'],
      ['    vector lives,rows;pgwt_a_item item;pgwt_a_window window;bool wrong_CPU;',
       '    q->wrong_CPU=wake && wake->downward_bias;\n'+BAD_WINDOW,
       '            TRY(contribution(&row->f,length,bits,item));'
       'if (wake->downward_bias && bits==(1u<<8)) { '+HIT+' TRY(add(&row->f.cpu,num(item->value.segment.cpu))); }',
       'if (available || q->wrong_CPU) TRY(integer(q,f->cpu));else TRY(text(q,"null"));'])
patch('M81.omit-pre67-support', 81, 'classes', PREDECESSOR,
      PREDECESSOR+'\n        pgwt_a_mutant_reached();s.s=s.e;')
patch('M81.use-unsequenced-witness', 81, 'classes', PREDECESSOR,
      PREDECESSOR+'\n            for (uint64_t z=0;z<raw_count(access,RAW_ARRIVAL);++z) { raw witness;'
      'TRY(raw_read(access,RAW_ARRIVAL,z,&witness));'
      'if (!witness.r.seq && witness.r.ts>s.s && witness.r.ts<s.e) { '
      +HIT+' s.s=witness.r.ts; } }')
patch('M82.store-before-barrier', 82, 'counts',
      '        if (mode==1 && barrier(x)!=barrier(y)) return barrier(x);',
      '        if (mode==1 && barrier(x)!=barrier(y)) { '+HIT+' return !barrier(x); }', filename='pure_waits.c')
patch('M82.discard-empty-hook4', 82, 'counts',
      '{ return extent(r) || (r->kind==60 && hook(r)==4); }',
      '{ return extent(r) || (r->kind==60 && hook(r)==4 && (pgwt_a_mutant_reached(),false)); }', filename='pure_waits.c')
reinterpret('M83.guess-flag256-word', 83, 'classes', 'eq(o->timing_source,"kernel_call") && o->word_unknown', 'wrong.word_unknown=false;wrong.word=83886081;')
support_change('M83.open-over-conflict', 83, 'kernel && eq(o->ownership,"unknown") && eq(o->kind,"open_at_stop")', 'wrong->cause=4;')
support_change('M84.open-over-start-unknown', 84, 'store && !o->start.present && eq(o->kind,"open_at_stop")', 'wrong->cause=4;')
count_change('M84.omit-open-disposition', 84, 'store && !o->start.present && eq(o->kind,"open_at_stop")', 'has_count=false;')
ROW_COUNT_ADD = '                TRY(add(&row->counts[category],num(1)));'
patch('M85.independent-lifetime-only', 85, 'counts', ROW_COUNT_ADD,
      '                pgwt_a_mutant_reached();TRY(add(&life->counts[category],num(1)));')
clone('M85.all-on-one-word', 'M07.merge-counts', 85)
patch('M85.one-completion-per-word', 85, 'counts', ROW_COUNT_ADD,
      '                if (category==0 && !zero(row->counts[0])) pgwt_a_mutant_reached();else TRY(add(&row->counts[category],num(1)));')
patch('M86.zero-support-inside-mask', 86, 'counts', '    *out=false;if (s>=e) return 0;',
      '    *out=false;if (s==e) { pgwt_a_mutant_reached();++e; }if (s>e) return 0;')
patch('M87.require-W-for-raw-conflict', 87, 'classes',
      '            r->conflict=true;p->quals|=1u<<1;\n'
      '            TRY(raw_arrival_write(access,current.rank,r));',
      '            pgwt_a_mutant_reached();(void)&raw_arrival_write;')
patch('M88.preceding-span-start', 88, 'classes', PREDECESSOR,
      '            if (i) { const pgwt_stream_record *prev=&previous.r;'+HIT+' s.s=prev->ts; }')
support_change('M89.bounded-over-conflict', 89, 'kernel && eq(o->ownership,"unknown") && eq(o->end_status,"unobserved_bounded")', 'wrong->cause=3;')
support_change('M89.erase-unanimous-word', 89, 'kernel && eq(o->ownership,"unknown")', 'wrong->word.known=false;')
clone('M89.sum-overlapping-supports', 'M27.sum-supports', 89)
support_change('M90.start-unknown-over-loss', 90, 'loss_end && store && !o->start.present', 'wrong->cause=2;')
reinterpret('M90.loss-is-end-bound', 90, 'classes',
            'eq(o->timing_source,"store_probe") && eq(o->end_status,"unobserved")',
            # The bound comes from the original barrier record. The raw-free
            # retained descriptor has no raw record and is left unchanged.
            'if (raw_count(access,RAW_ARRIVAL)) { wrong.end_status="unobserved_bounded";'
            + RAW_SCAN + 'if (barrier(r) && r->ts>=o->observed_at) { wrong.end_upper=opt(r->end);break; } } }')
patch('M91.mutate-stream-runtime', 2, 'input_unchanged',
      '    if (!rc) rc=literal(&a->output,"]");',
      '    if (!rc && stream->lifetime_count && stream->lifetimes[0].observation_count) { '+HIT+
      'stream->lifetimes[0].observations[0].val^=1; }\n    if (!rc) rc=literal(&a->output,"]");', filename='driver.c')
patch('M91.mutate-waits-runtime', 2, 'input_unchanged',
      '    ++p->observations;observation_write(access,p);',
      '    ++p->observations;observation_write(access,p);pgwt_a_mutant_reached();((pgwt_waits_observation *)(void *)o)->episode^=1;')

NOT_EXPRESSED.append(dict(name='M61.delivery-order', witness=61,
    reason='The adapter supplies S-resolved lifetime records and W observations. '
           'It has no physical delivery positions; its cursor ordinals are canonical within a lifetime. '
           'P3 does not assign raw records across lifetime groups. '
           'A delivery-order assignment mutant belongs to S; an upstream admission failure '
           'would not be an accounting kill. '
           'M61.combine-cumulative-lifetimes separately tests P3 isolation.'))
VARIANT_COUNTS.update({49:1,50:1,51:2,52:3,53:4,54:2,55:2,56:1,57:1,58:5,59:1,60:1,
    61:2,62:2,63:1,64:2,65:1,66:2,67:2,68:2,69:3,70:3,71:3,72:2,73:2,74:1,75:1,76:2,
    77:2,78:2,79:4,80:1,81:2,82:2,83:2,84:2,85:3,86:1,87:1,88:1,89:3,90:2,91:2})

# These witnesses are intentionally INVALID streams; their intended assertion
# is refusal/precedence. Rejection of an otherwise valid target still fails.
for definition in MUTANTS:
    if definition['name'].split('.')[0] in ('M54','M55','M56','M57'):
        definition['upstream_invalid'] = True
