"""M01–M48: one concrete source edit and contract-listed witness per fault.

Edits apply only to a disposable copy. The harness first proves the unmodified
witness, builds the changed C even for M45, and compares the entire returned
object. Every anchor must occur exactly once; crashes/build errors never kill.
"""


def c(number, before, after, witness):
    return (f'M{number:02}', 'pure_stream.c', before, after, witness)


MUTANTS = [
    c(1, 'r.pid=(uint32_t)little(p+48,4);', 'r.pid=(uint32_t)little(p+52,4);', '01-two-lifetimes'),
    c(2, 'r.pre0=little(p+16,8);', 'r.pre0=(uint32_t)little(p+16,8);', '23-raw-field-roles'),
    c(3, 'all[i].lifetime=boundary-first;', 'all[i].lifetime=0*(boundary-first);', '01-two-lifetimes'),
    c(4, 'all[i].lifetime=boundary-first;',
      '''all[i].lifetime=0*(boundary-first);
        for (size_t j=0;j<i;++j)
            if (all[j].raw.pid==r->pid && all[j].raw.kind==50) ++all[i].lifetime;''',
      '02-reuse-delayed-exit'),
    c(5, 'uint32_t max_seq=0,previous_seq=0;',
      '''uint32_t renumbered=0;
        for (size_t i=begin;i<end;++i)
            if (sequenced(obs[i].raw.kind)) obs[i].raw.seq=++renumbered;
        uint32_t max_seq=0,previous_seq=0;''', '03-sequence-gap'),
    c(6, 'if (!process(r->kind)) continue;',
      '''if (!process(r->kind)) continue;
        if (sequenced(r->kind) && i && !memcmp(r,&all[i-1].raw,sizeof(*r))) continue;''',
      '04-sequence-duplicate'),
    c(7, 'REQUIRE((r->seq!=1 || (f&8)), FIRST_FLAG);', '(void)0;', '05-first-flag-missing'),
    c(8, 'REQUIRE((r->seq==1 || !(f&8)), FIRST_FLAG);', '(void)0;', '06-first-flag-misplaced'),
    c(9, 'FIELD((f&(32|2048))==(32|2048));',
      'FIELD((f&(32|2048))==(32|2048));FIELD(r->seq!=1);', '07-only-stop-observation'),
    c(10, 'life->has_exit=obs[begin].has_exit;life->exit_stamp=obs[begin].exit_stamp;',
      '''life->has_exit=obs[begin].has_exit;life->exit_stamp=obs[begin].exit_stamp;
        if (!life->has_exit) { life->has_exit=true;life->exit_stamp=terminal.ts; }''',
      '07-only-stop-observation'),
    c(11, 'REQUIRE(terminals>0, UNFINISHED);',
      '''bool pending=false;
    for (size_t i=0;i<n;++i) if (all[i].raw.kind==79) pending=true;
    REQUIRE(terminals>0 || pending, UNFINISHED);''', '08-terminal-missing'),
    c(12, 'REQUIRE(terminal_pos==n-1, TERMINAL_NOT_LAST);',
      '(void)terminal_pos;', '09-terminal-not-last'),
    c(13, '++terminals;terminal=*r;terminal_pos=i;',
      'if (!terminals || memcmp(&terminal,r,sizeof(*r))) ++terminals;terminal=*r;terminal_pos=i;',
      '10-terminal-duplicated'),
    c(14, 'REQUIRE(!r->val, TERMINAL_FAILED);', '(void)0;', '11-terminal-nonzero'),
    c(15, 'REQUIRE(writer.close_status!=PGWT_STREAM_CLOSE_ERROR, WRITER_CLOSE_FAILED);',
      '(void)0;', '12-writer-close-failure'),
    c(16, 'REQUIRE(!writer.write_errors || !writer.errors_known, WRITE_ERROR);',
      '(void)0;', '25-post-terminal-write-error'),
    c(17, 'if (!process(k) && !run_kind(k))',
      'if (k==81) return;\n    if (!process(k) && !run_kind(k))', '13-unknown-kind'),
    c(18, 'REQUIRE(!(f & ~mask(k)), RESERVED_FLAG);',
      'REQUIRE(!(f & ~(process(k) ? 4095u : mask(k))), RESERVED_FLAG);',
      '14-kind-scoped-reserved-flag'),
    c(19, 'REQUIRE(!(f & ~mask(k)), RESERVED_FLAG);',
      'REQUIRE(!(f & ~(mask(k)|61440u)), RESERVED_FLAG);', '15-high-flag-bit'),
    c(20, 'if (r->kind==72) fault(faults,PGWT_STREAM_RUN_INVALID_RECORD);',
      '(void)0;', '16-refusal-and-failed-run'),
    c(21, 'if (r->kind==65) fault(faults,PGWT_STREAM_ADMISSION_REFUSED);',
      '(void)0;', '17-refusal-and-success-terminal'),
    c(22, 'if (r->kind==69) fault(faults,PGWT_STREAM_PROGRAM_SKIPPED);',
      '(void)0;', '18-positive-skip-counter'),
    c(23, 'REQUIRE(previous_size==used && !memcmp(previous,message,used), SETTINGS_CHANGED);',
      '(void)previous_size;', '19-settings-changed'),
    c(24, 'out->nice_opt_in=opt_ins!=0;', 'out->nice_opt_in=false;', '20-nice-opt-in-and-diagnostics'),
    c(25, 'out->run_records[out->run_record_count++]=all[i].raw;',
      '''{
            pgwt_stream_record r=all[i].raw;
            if (r.kind==70) { r=(pgwt_stream_record){0};r.kind=69;r.flags=16; }
            out->run_records[out->run_record_count++]=r;
        }''', '20-nice-opt-in-and-diagnostics'),
    c(26, 'case 73: FIELD(!t && !v && no_accounting(r));break;',
      'case 73: FIELD(!t && !v && no_accounting(r));FIELD(!e);break;',
      '20-nice-opt-in-and-diagnostics'),
    c(27, 'return sequenced(k) || diagnostic(k);', 'return k==77 || sequenced(k) || diagnostic(k);',
      '21-thread-counters'),
    c(28, 'if (run_kind(all[i].raw.kind))',
      'if (run_kind(all[i].raw.kind) && !(all[i].raw.kind==77 && all[i].raw.val>=13))',
      '21-thread-counters'),
    c(29, 'FIELD(k==40 ? f<=1 : k==64 ? f==16 : f==0);',
      'FIELD(k==40 ? f<=1 : k==64 ? f==16 : f==0);FIELD(f&16);', '22-test-only-kinds'),
    c(30, 'if (!process(r->kind)) continue;',
      'if (!process(r->kind) || diagnostic(r->kind)) continue;', '22-test-only-kinds'),
    c(31, 'if (!process(r->kind)) continue;',
      '''if (!process(r->kind)) continue;
        if (r->kind==2 && i && !memcmp(r,&all[i-1].raw,sizeof(*r))) continue;''', '22-test-only-kinds'),
    c(32, 'return span(r->kind) ? r->end : r->ts;',
      'return span(r->kind) || r->kind==1 ? r->end : r->ts;', '01-two-lifetimes'),
    c(33, 'life->observations[i-begin]=obs[i].raw;',
      '''{
            life->observations[i-begin]=obs[i].raw;
            life->observations[i-begin].flags &= (uint16_t)~(128|256|512|1024|2048);
        }''', '07-only-stop-observation'),
    c(34, 'life->observations[i-begin]=obs[i].raw;',
      '''{
            life->observations[i-begin]=obs[i].raw;
            if (obs[i].raw.kind==62 || obs[i].raw.kind==63) life->observations[i-begin].flags|=128;
        }''', '23-raw-field-roles'),
    c(35, 'life->observations[i-begin]=obs[i].raw;',
      '''{
            life->observations[i-begin]=obs[i].raw;
            if (obs[i].raw.flags&256)
                for (size_t j=begin;j<i;++j)
                    if (obs[j].raw.kind==1) life->observations[i-begin].val=obs[j].raw.val;
        }''', '35-known-before-unknown-word'),
    c(36, 'REQUIRE(!have_earlier || earlier_max<=s, SEQUENCE_REGRESSION);',
      '(void)have_earlier;(void)earlier_max;', '24-sequence-regression'),
    c(37, 'sequences(obs,obs_count,faults);',
      '''for (size_t i=0;i<obs_count;++i)
        for (size_t j=0;j<i;++j)
            if (!group_cmp(&obs[i],&obs[j]) && sequenced(obs[i].raw.kind) && sequenced(obs[j].raw.kind))
                REQUIRE(obs[j].raw.seq<obs[i].raw.seq, SEQUENCE_REGRESSION);
    sequences(obs,obs_count,faults);''', '28-reordered-within-lifetime'),
    ('M38', 'driver.c',
        '''        free(bytes);
        if (rc) return 2;
        result(&out);pgwt_stream_result_free(&out);''',
        r'''        if (rc) { free(bytes);return 2; }
            if (out.reason && size>=64) {
                pgwt_stream_record first={
                    .ts=get64(bytes),.end=get64(bytes+8),
                    .pre0=get64(bytes+16),.pre1=get64(bytes+24),
                    .slp0=get64(bytes+32),.slp1=get64(bytes+40),
                    .pid=(uint32_t)get64(bytes+48),.val=(uint32_t)get64(bytes+52),
                    .seq=(uint32_t)get64(bytes+56),
                    .kind=(uint16_t)(bytes[60]|((unsigned)bytes[61]<<8)),
                    .flags=(uint16_t)(bytes[62]|((unsigned)bytes[63]<<8))};
                printf("{\"status\":\"INVALID\",\"reason\":\"%s\",\"lifetimes\":[{\"pid\":%" PRIu32
                       ",\"lifetime_index\":0,\"exit_stamp\":null,\"observations\":[",
                       pgwt_stream_reason_name(out.reason),first.pid);
                record(&first);printf("]}]}\n");
            } else result(&out);
            free(bytes);pgwt_stream_result_free(&out);''',
        '03-sequence-gap'),
    ('M39', 'driver.c', 'printf("]}}\\n");',
     'printf("],\\\"continuous_tracing\\\":true}}\\n");', '20-nice-opt-in-and-diagnostics'),
    c(40, 'REQUIRE(exit_cmp(&exits[i-1],&exits[i])!=0, LIFETIME_AMBIGUOUS);',
      '(void)0;', '26-equal-exit-stamps'),
    c(41, 'REQUIRE(r->ts!=exits[boundary].stamp, LIFETIME_AMBIGUOUS);',
      '''if (r->ts==exits[boundary].stamp) { ++boundary;has_exit=boundary<exit_count && exits[boundary].pid==r->pid; }''',
      '27-first-on-exit-stamp'),
    c(42, 'if (f&256) FIELD(v==0);', 'if ((f&256) && k!=20) FIELD(v==0);', '29-unknown-word-nonzero'),
    c(43, '(r->kind==66 && (r->flags&1024))', '(false && r->kind==66 && (r->flags&1024))',
      '30-termination-bound-mismatch'),
    c(44, 'writer.close_status!=PGWT_STREAM_CLOSE_UNKNOWN && writer.errors_known',
      'writer.close_status!=PGWT_STREAM_CLOSE_UNKNOWN', '31-writer-status-unknown'),
    ('M45', 'cases.py', 'type(value) is int and 0 <= value < 2**bits',
     'isinstance(value, int) and 0 <= value < 2**bits', '32-malformed-sequence-boolean'),
    c(46, 'for (size_t j=length;j<32;++j) FIELD(b[j]==0);',
      'FIELD(length!=0 || used==0);for (size_t j=length;j<32;++j) FIELD(b[j]==0);',
      '33-exact-chunk-invalid-text'),
    c(47, 'REQUIRE(safe, SETTING_UNSAFE);',
      'REQUIRE(safe || chunks[i].category==3, SETTING_UNSAFE);', '34-unsafe-preemption'),
]
# Publish an empty successor after the last real exit, retaining the genuine
# preceding lifetimes so the witness specifically checks the extra entry.
MUTANTS.append(c(48,
    '''        begin=end;
    }
    for (size_t i=0;i<n;++i) if (run_kind(all[i].raw.kind))''',
    '''        begin=end;
    }
    if (out->lifetime_count && out->lifetimes[out->lifetime_count-1].has_exit) {
        pgwt_stream_lifetime *grown=realloc(out->lifetimes,(out->lifetime_count+1)*sizeof(*grown));
        if (!grown) { rc=-1;goto finish; }
        out->lifetimes=grown;
        pgwt_stream_lifetime *last=&grown[out->lifetime_count-1];
        grown[out->lifetime_count++]=(pgwt_stream_lifetime){.pid=last->pid,.lifetime_index=last->lifetime_index+1};
    }
    for (size_t i=0;i<n;++i) if (run_kind(all[i].raw.kind))''',
    '01-two-lifetimes'))
