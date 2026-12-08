"""M01–M191 (including separately built alternative faults): one concrete source edit and contract-listed witness per fault.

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
      'if (!terminals || memcmp(&terminal,r,sizeof(*r))) {++terminals;}terminal=*r;terminal_pos=i;',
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
    # Only M38 treats the driver's INVALID-projection guard as the intended
    # assertion. Build and reach each of the contract's three witnesses.
    ('M38.03', 'pure_stream.c',
     '''if (bits&(UINT32_C(1)<<reason)) { out->reason=(pgwt_stream_reason)reason;goto finish; }''',
     '''if (bits&(UINT32_C(1)<<reason)) { out->reason=(pgwt_stream_reason)reason;break; }''', '03-sequence-gap'),
    ('M38.08', 'pure_stream.c',
     '''if (bits&(UINT32_C(1)<<reason)) { out->reason=(pgwt_stream_reason)reason;goto finish; }''',
     '''if (bits&(UINT32_C(1)<<reason)) { out->reason=(pgwt_stream_reason)reason;break; }''', '08-terminal-missing'),
    ('M38.17', 'pure_stream.c',
     '''if (bits&(UINT32_C(1)<<reason)) { out->reason=(pgwt_stream_reason)reason;goto finish; }''',
     '''if (bits&(UINT32_C(1)<<reason)) { out->reason=(pgwt_stream_reason)reason;break; }''', '17-refusal-and-success-terminal'),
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


# r3 witnesses are looked up by their frozen numeric prefix. Each variant is
# built independently; a claim requires every listed variant, never just one.
def r(number, before, after, scenario, variant=''):
    from pathlib import Path
    matches = sorted((Path(__file__).resolve().parents[2] /
                      'contracts/pure-stream-v1/scenarios').glob(f'{scenario:02}-*.json'))
    if len(matches) != 1:
        raise ValueError(f'M{number} witness prefix {scenario} is not unique')
    name = f'M{number:02}' + ('.' + variant if variant else '')
    return (name, 'pure_stream.c', before, after, matches[0].stem)


def omit(number, before, scenario, variant=''):
    return r(number, before, '(void)0;', scenario, variant)


MUTANTS += [
    r(49, "for (;d<used;++d) FIELD(message[d]>='0' && message[d]<='9');",
      "for (;d<used;++d) REQUIRE(message[d]>='0' && message[d]<='9', SETTING_UNSAFE);", 36),
    omit(50, 'FIELD(d<used);', 37),
    r(51, 'case 20: case 22:\n', 'case 20: case 22:\n        if (k==22) FIELD(f&(128|256));\n', 38),
    r(52, 'REQUIRE(!(f & ~mask(k)), RESERVED_FLAG);',
      'REQUIRE(k==2 || !(f & ~mask(k)), RESERVED_FLAG);', 39),
    r(53, 'REQUIRE(!(f & ~mask(k)), RESERVED_FLAG);',
      'REQUIRE(k==41 || !(f & ~mask(k)), RESERVED_FLAG);', 40),
    r(54, 'REQUIRE(!(f & ~mask(k)), RESERVED_FLAG);',
      'REQUIRE(!(f & ~(k==2 ? (65535u^16u) : mask(k))), RESERVED_FLAG);', 41),
    r(55, 'REQUIRE(!(f & ~mask(k)), RESERVED_FLAG);',
      'if (k==41 && (f&8)) { fault(faults,PGWT_STREAM_FIRST_FLAG);return; }\n    REQUIRE(!(f & ~mask(k)), RESERVED_FLAG);', 42),
]

MUTANTS += [
    r(56, 'FIELD(hook>=1 && hook<=6 && stage==(hook<=3 ? 2u : hook<=5 ? 4u : 6u));', 'FIELD(hook>=1 && hook<=6 && stage==(hook<=3 ? 2u : hook<=5 ? 4u : 6u));FIELD(hook!=3);', 43, 'hook3'),
    r(56, 'FIELD(hook>=1 && hook<=6 && stage==(hook<=3 ? 2u : hook<=5 ? 4u : 6u));', 'FIELD(hook>=1 && hook<=6 && stage==(hook<=3 ? 2u : hook<=5 ? 4u : 6u));FIELD(hook!=5);', 43, 'hook5'),
    r(56, 'FIELD(hook>=1 && hook<=6 && stage==(hook<=3 ? 2u : hook<=5 ? 4u : 6u));', 'FIELD(hook>=1 && hook<=6 && stage==(hook<=3 ? 2u : hook<=5 ? 4u : 6u));FIELD(hook!=6);', 43, 'hook6'),
    r(56, 'FIELD(hook>=1 && hook<=6 && stage==(hook<=3 ? 2u : hook<=5 ? 4u : 6u));', 'FIELD(hook>=1 && hook<=6 && stage==(hook<=3 ? 2u : hook<=5 ? 4u : 6u));FIELD(!injected);', 43, 'injection'),
    r(56, 'if (!birth) FIELD(r->pre1>0);', 'if (!birth) { FIELD(r->pre1>0);FIELD(injected); }', 43, 'natural'),
    r(56, 'if (hook!=1 && hook!=2) FIELD((r->slp0>>20)==0);', 'if (hook!=1 && hook!=2) { FIELD((r->slp0>>20)==0);FIELD(call==0); }', 43, 'retained-syscall'),
    r(56, 'if (hook>=1 && hook<=5) FIELD(e && e==r->slp1);', 'if (hook>=1 && hook<=6) FIELD(e && e==r->slp1);', 43, 'stack-address'),
    r(57, 'FIELD(hook>=1 && hook<=6 && stage==(hook<=3 ? 2u : hook<=5 ? 4u : 6u));', 'FIELD(hook>=1 && hook<=6 && (hook==1 || stage==(hook<=3 ? 2u : hook<=5 ? 4u : 6u)));', 44, ''),
    r(58, 'FIELD(injected && hook==4 && stage==4);', 'FIELD(injected && (hook==4 || hook==5) && stage==4);', 45, ''),
    r(59, 'FIELD(injected && hook==4 && stage==4);', 'FIELD(hook==4 && stage==4);', 46, ''),
    r(60, 'FIELD(!(v&UINT32_C(0xfff10000)));', '(void)0;', 47, ''),
    r(61, 'FIELD(r->pre0>=(UINT64_C(1)<<63));', '(void)0;', 48, ''),
    r(62, 'FIELD((r->slp0&255)<=2);', 'FIELD((r->slp0&255)<=3);', 49, ''),
    r(63, 'FIELD(!call || syscall_number(call));', '(void)0;', 50, ''),
    r(64, 'if (hook==1) FIELD(call==232);', '(void)0;', 51, ''),
    r(65, 'if (hook!=1 && hook!=2) FIELD((r->slp0>>20)==0);', '(void)0;', 52, ''),
    r(66, 'if (hook>=1 && hook<=5) FIELD(e && e==r->slp1);', '(void)0;', 53, ''),
    r(67, 'if (!birth) FIELD(r->pre1>0);', '(void)0;', 54, ''),
    r(68, 'FIELD(r->pre0==UINT64_C(18446744073709551602));', '(void)0;', 55, ''),
    r(69, 'FIELD(!birth && r->pre1>0);', 'FIELD(r->pre1>0);', 56, ''),
    r(70, 'switch (k) {\n    case 1: FIELD(point(r));', 'if ((k==61 || k==68) && v==2) FIELD(false);\n    switch (k) {\n    case 1: FIELD(point(r));', 57, 'exit-extents'),
    r(70, 'switch (k) {\n    case 1: FIELD(point(r));', 'if ((k==61 || k==68) && v==3) FIELD(false);\n    switch (k) {\n    case 1: FIELD(point(r));', 57, 'stop-extents'),
    r(70, 'case 64: FIELD(v<=2 && !r->slp0 && !r->slp1);', 'case 64: FIELD(v<=2 && v!=0 && !r->slp0 && !r->slp1);', 57, 'pointer0'),
    r(70, 'case 64: FIELD(v<=2 && !r->slp0 && !r->slp1);', 'case 64: FIELD(v<=2 && v!=2 && !r->slp0 && !r->slp1);', 57, 'pointer2'),
    r(70, 'life->observations[i-begin]=obs[i].raw;', '{ life->observations[i-begin]=obs[i].raw;\n            if (obs[i].raw.kind==64) life->observations[i-begin].pre1*=1000000; }', 57, 'birth-conversion'),
    r(71, 'case 61: FIELD(v>=1 && v<=3);', 'case 61: FIELD(v>=1 && v<=4);', 58, ''),
    r(72, 'FIELD(!r->slp1);', '(void)0;', 59, ''),
    r(73, 'case 68:\n        FIELD(v>=1 && v<=3);', 'case 68:\n        FIELD(v>=1 && v<=4);', 60, ''),
    r(74, 'if (v==1 || v==2) FIELD(point(r));', '(void)0;', 61, ''),
    r(75, 'if (v==3) FIELD(no_accounting(r));', '(void)0;', 62, ''),
    r(76, 'case 64: FIELD(v<=2 && !r->slp0 && !r->slp1);', 'case 64: FIELD(v<=3 && !r->slp0 && !r->slp1);', 63, ''),
    r(77, 'case 64: FIELD(v<=2 && !r->slp0 && !r->slp1);', 'case 64: FIELD(v<=2);', 64, ''),
    r(78, 'e>0 && e==r->pre1-r->pre0', 'e==r->pre1-r->pre0', 65, ''),
    r(79, 'e>0 && e==r->pre1-r->pre0', 'e>0 && r->pre1>=r->pre0 && e==r->pre1-r->pre0', 66, ''),
    r(80, 'e>0 && e==r->pre1-r->pre0', 'e>0', 67, ''),
    r(81, 'FIELD(memchr(b+16,0,16)!=NULL);', '(void)0;', 68, ''),
    r(82, 'FIELD(payload_literal(r,"skip counter unavailable"));', '(void)0;', 69, ''),
    r(83, 'FIELD(v<=15 && (v<13 || !e));', 'FIELD(v<=15);', 70, ''),
    r(84, 'FIELD(v<=15 && (v<13 || !e));', 'FIELD(v>15 || v<13 || !e);', 71, ''),
    r(85, 'FIELD(!t && v>=1 && v<=4);', 'FIELD(!t && v>=1);', 72, ''),
    r(86, 'FIELD(opt_ins<=1);', '(void)0;', 73, ''),
    r(87, 'FIELD(r->pid>0);', 'FIELD(r->pid<=UINT32_MAX);', 74, ''),
    r(88, 'FIELD(r->seq>0);', '(void)0;', 75, ''),
    r(89, 'FIELD(r->seq==0);', '(void)0;', 76, ''),
    r(90, 'FIELD(!r->pid && !r->seq);', 'FIELD(!r->seq);', 77, ''),
    r(91, 'FIELD(!r->pid && !r->seq);', 'FIELD(!r->pid);', 78, ''),
    r(92, 'FIELD(f&16);', '(void)0;', 79, ''),
    r(93, 'return r->pre0==r->pre1 && r->slp0==r->slp1;', 'return r->slp0==r->slp1;', 80, ''),
    r(94, 'return r->pre0==r->pre1 && r->slp0==r->slp1;', 'return r->pre0==r->pre1;', 81, ''),
    r(95, 'FIELD(point(r));FIELD(t==e);', 'FIELD(point(r));', 82, ''),
    r(96, 'if (k==30 || k==31) FIELD(v==0);', '(void)0;', 83, ''),
    r(97, 'if (k==50) FIELD(v<=2);', 'if (k==50) FIELD(v<=3);', 84, ''),
    r(98, 'if (span(k)) FIELD(t>0 && t<=e);', 'if (span(k)) FIELD(t<=e);', 85, ''),
    r(99, 'if (span(k)) FIELD(t>0 && t<=e);', 'if (span(k)) FIELD(t>0);', 86, ''),
    r(100, 'FIELD(k==20 ? v!=0 : v>>24==10);', 'FIELD(k==20 || v>>24==10);', 87, ''),
    r(101, 'FIELD(k==20 ? v!=0 : v>>24==10);', 'FIELD(k==22 || v!=0);', 88, ''),
    r(102, 'FIELD(!((f&128) && (f&256)));', '(void)0;', 89, ''),
    r(103, 'FIELD((f&(32|2048))==(32|2048));', 'FIELD(f&2048);', 90, ''),
    r(104, 'FIELD((f&(32|2048))==(32|2048));', 'FIELD(f&32);', 91, ''),
    r(105, 'FIELD(f&32);', '(void)0;', 92, ''),
    r(106, 'if ((f&4) && !(f&256)) FIELD(v>>24==10);', '(void)0;', 93, ''),
    r(107, 'case 62: FIELD(v==0);break;', 'case 62: break;', 94, ''),
    r(108, 'case 63: FIELD(v>>24!=10);break;', 'case 63: break;', 95, ''),
    r(109, 'if (k==67) FIELD(syscall_number(v));', '(void)0;', 96, ''),
    r(110, 'FIELD(r->seq==1 && v>=1 && v<=2);', 'FIELD(v>=1 && v<=2);', 97, ''),
    r(111, 'FIELD(r->seq==1 && v>=1 && v<=2);', 'FIELD(r->seq==1);', 98, ''),
    r(112, 'FIELD(!e && no_accounting(r));', '(void)0;', 99, ''),
    r(113, 'case 2: FIELD(no_accounting(r));break;', 'case 2: break;', 100, ''),
    r(114, 'FIELD(t==e && !v);', 'FIELD(t==e);', 101, ''),
    r(115, 'FIELD(t==e && !v);', 'FIELD(!v);', 102, ''),
    r(116, 'if (r->kind==53 || r->kind==54 || ((r->kind==61 || r->kind==68) && r->val==3))', 'if (r->kind!=53 && (r->kind==53 || r->kind==54 || ((r->kind==61 || r->kind==68) && r->val==3)))', 103, ''),
    r(117, 'if (r->kind==53 || r->kind==54 || ((r->kind==61 || r->kind==68) && r->val==3))', 'if (r->kind!=54 && (r->kind==53 || r->kind==54 || ((r->kind==61 || r->kind==68) && r->val==3)))', 104, ''),
    r(118, 'if (r->kind==53 || r->kind==54 || ((r->kind==61 || r->kind==68) && r->val==3))', 'if (r->kind!=61 && (r->kind==53 || r->kind==54 || ((r->kind==61 || r->kind==68) && r->val==3)))', 105, ''),
    r(119, 'if (r->kind==53 || r->kind==54 || ((r->kind==61 || r->kind==68) && r->val==3))', 'if (r->kind!=68 && (r->kind==53 || r->kind==54 || ((r->kind==61 || r->kind==68) && r->val==3)))', 106, ''),
    r(120, 'if ((r->kind==66 && (r->flags&1024)) || ((r->kind==61 || r->kind==68) && r->val==2))', 'if (r->kind!=61 && ((r->kind==66 && (r->flags&1024)) || ((r->kind==61 || r->kind==68) && r->val==2)))', 107, ''),
    r(121, 'if ((r->kind==66 && (r->flags&1024)) || ((r->kind==61 || r->kind==68) && r->val==2))', 'if (r->kind!=68 && ((r->kind==66 && (r->flags&1024)) || ((r->kind==61 || r->kind==68) && r->val==2)))', 108, ''),
    r(122, 'if (r->kind==77 || r->kind==79) FIELD(r->ts==terminal.ts);', 'if (r->kind==79) FIELD(r->ts==terminal.ts);', 109, ''),
    r(123, 'if (r->kind==77 || r->kind==79) FIELD(r->ts==terminal.ts);', 'if (r->kind==77) FIELD(r->ts==terminal.ts);', 110, ''),
    r(124, 'case 73: FIELD(!t && !v && no_accounting(r));break;', 'case 73: FIELD(!t && !v);break;', 111, ''),
    r(125, 'FIELD(t==e && r->pre1>=t && v<=2);', 'FIELD(r->pre1>=t && v<=2);', 112, ''),
    r(126, 'FIELD(t==e && r->pre1>=t && v<=2);', 'FIELD(t==e && v<=2);', 113, ''),
    r(127, 'FIELD(t==e && r->pre1>=t && v<=2);', 'FIELD(t==e && r->pre1>=t);', 114, ''),
    r(128, 'k==78 ? f==(v ? 48u : 16u) : f==16', 'k==78 ? (f==16 || f==48) : f==16', 115, ''),
    r(129, 'REQUIRE(!r->pre0, WRITE_ERROR);', '(void)0;', 116, ''),
    r(130, 'writer.close_status!=PGWT_STREAM_CLOSE_UNKNOWN && writer.errors_known', 'writer.errors_known', 117, ''),
    r(131, ['if (!i || !same_key(&chunks[i-1],&chunks[i])) { FIELD(!active);active=false;used=0; }',
            'qsort(chunks,n,sizeof(*chunks),text_cmp);'],
      ['(void)same_key;\n        if (!i) { FIELD(!active);active=false;used=0; }',
       '(void)text_cmp; /* one cursor in physical order, regardless of key */'], 118, 'global-cursor'),
    r(131, 'active=false;used=0;\n    }', 'active=false;used=0;\n        if (i+1<n && same_key(&chunks[i],&chunks[i+1])) FIELD(chunks[i+1].record->raw.end!=0);\n    }', 118, 'repeated-message'),
    r(131, ['chunks[i].category==1 || chunks[i].category==3', 'REQUIRE(safe, SETTING_UNSAFE);'],
      ['chunks[i].category==1 || chunks[i].category==2 || chunks[i].category==3', 'REQUIRE(chunks[i].category==2 || safe, SETTING_UNSAFE);'], 118, 'uname-compare'),
    r(131, 'FIELD(!active);\n    free(message);', 'FIELD(!active);\n    for (size_t j=0;j<n;++j) if (chunks[j].kind==71) {\n        bool opposite=false;\n        for (size_t k=0;k<n;++k) if (chunks[k].kind==71 && chunks[k].category==chunks[j].category && chunks[k].phase!=chunks[j].phase) opposite=true;\n        FIELD(opposite);\n    }\n    free(message);', 118, 'both-phases'),
    r(132, 'FIELD(r->end==used);', 'FIELD(used==0 || r->end==used);', 119, ''),
    r(133, 'FIELD(r->end==used);', 'FIELD(r->end>=used);', 120, ''),
    r(134, 'FIELD(r->end==used);', 'if (!r->end) used=0;\n        FIELD(r->end==used);', 121, ''),
    r(135, 'FIELD(!active);\n    free(message);', 'free(message);', 122, ''),
    r(136, 'for (size_t j=length;j<32;++j) FIELD(b[j]==0);', '(void)0;', 123, ''),
    r(137, 'f==17 || f==18 : k==78', 'f==17 || f==18 || f==19 : k==78', 124, ''),
    r(138, 'REQUIRE(safe, SETTING_UNSAFE);', 'REQUIRE(safe || (used==2 && !memcmp(message,"-1",2)), SETTING_UNSAFE);', 125, ''),
    r(139, 'REQUIRE(previous_size==used && !memcmp(previous,message,used), SETTINGS_CHANGED);', '(void)previous_size;', 126, 'safety-only'),
    r(140, 'if (have_previous)\n                REQUIRE', 'if (have_previous && chunks[i].phase!=chunks[i-1].phase)\n                REQUIRE', 127, ''),
    r(141, 'if (process(r->kind) || r->kind==79) seen_process=true;', 'if (sequenced(r->kind) || r->kind==79) seen_process=true;', 128, ''),
    r(142, 'if (process(r->kind) || r->kind==79) seen_process=true;', 'if (process(r->kind)) seen_process=true;', 129, ''),
    r(143, 'r->flags==17 && payload_literal(r,"nice=-10;optin=1")', '(r->flags==17 || r->flags==18) && payload_literal(r,"nice=-10;optin=1")', 130, ''),
    r(144, 'payload_literal(r,"nice=-10;optin=1")', '(payload_literal(r,"nice=-10;optin=1") || payload_literal(r,"nice=-5;optin=1"))', 131, ''),
    r(145, 'exit_cmp(&exits[mid],&key)<0', 'exit_cmp(&exits[mid],&key)<=0', 132, 'boundary'),
    r(145, ['int c=compare_u64(x->pid,y->pid);', 'bool has_exit=boundary<exit_count && exits[boundary].pid==r->pid;'], ['int c=0;', 'bool has_exit=boundary<exit_count;'], 132, 'global-exits'),
    r(145, 'if (!c) c=compare_u64(x->raw.seq,y->raw.seq);\n    return c ? c : compare_u64(x->position,y->position);\n}\nstatic void sequences', '/* physical position breaks sequence ties */\n    return c ? c : compare_u64(x->position,y->position);\n}\nstatic void sequences', 132, 'physical-ties'),
    r(145, 'if (!c) c=compare_u64(x->raw.seq,y->raw.seq);\n    return c ? c : compare_u64(x->position,y->position);\n}\nstatic void sequences', 'if (!c) c=compare_u64(x->raw.seq,y->raw.seq);\n    if (!c && x->raw.kind==2 && y->raw.kind==2) c=compare_u64(x->raw.end,y->raw.end);\n    return c ? c : compare_u64(x->position,y->position);\n}\nstatic void sequences', 132, 'witness-address'),
    r(145, 'life->observations[i-begin]=obs[i].raw;', '{ life->observations[i-begin]=obs[i].raw;\n            if (diagnostic(obs[i].raw.kind)) life->observations[i-begin].seq=1; }', 132, 'diagnostic-sequence'),
    r(146, 'if (r->kind==50) REQUIRE(r->seq==max_seq, LIFETIME_STRUCTURE);', '(void)0;', 133, ''),
    r(147, 'size_t boundary=exit_lower(exits,exit_count,r->pid,r->ts);', 'size_t boundary=exit_lower(exits,exit_count,r->pid,span(r->kind) ? r->end : r->ts);', 134, 'assign-by-end'),
    r(147, 'if (span(r->kind)) REQUIRE(r->end<=obs[i].exit_stamp, LIFETIME_STRUCTURE);', '(void)0;', 134, 'omit-bound'),
    r(148, 'uint64_t s=stamp(r);', 'uint64_t s=r->ts;', 135, ''),
    r(149, 'REQUIRE((r->seq!=1 || (f&8)), FIRST_FLAG);', 'FIELD((r->seq!=1 || (f&8)));', 136, ''),
    r(150, 'if (terminals==1) {', 'if (terminals<=1) {', 137, ''),
    r(151, 'FIELD(!(v&UINT32_C(0xfff10000)));', 'FIELD(!(v&UINT32_C(0x00010000)));', 138, ''),
    r(152, 'if (hook==2 || hook==6) FIELD(call!=232 && syscall_number(call));', 'if (hook==2 || hook==6) FIELD(syscall_number(call));', 139, ''),
    r(153, 'if (hook>=1 && hook<=5) FIELD(e && e==r->slp1);', 'if (hook>=1 && hook<=5) FIELD(e==r->slp1);', 140, ''),
    r(154, 'k==64 ? f==16 : f==0', 'k==64 ? (f==16 || f==0) : f==0', 141, ''),
    r(155, 'if (!process(k) && !run_kind(k))', 'if (k==51 || k==52) return;\n    if (!process(k) && !run_kind(k))', 142, ''),
    r(156, 'if (!process(k) && !run_kind(k))', 'if (k==74 || k==75 || k==76 || k==80) return;\n    if (!process(k) && !run_kind(k))', 143, ''),
    r(157, 'case 71: FIELD(!t && v>=1 && v<=4);', 'case 71: FIELD(v>=1 && v<=4);', 144, ''),
    r(158, 'case 72: FIELD(!t && !v);', 'case 72: FIELD(!t);', 145, ''),
    r(159, 'case 79: FIELD(t==e && !v && no_accounting(r));', 'case 79: FIELD(t==e && !v);', 146, ''),
    r(160, 'REQUIRE(terminals>0, UNFINISHED);', 'REQUIRE(terminals>0, UNFINISHED);FIELD(seen_process);', 147, 'observations'),
    r(160, 'REQUIRE(terminals>0, UNFINISHED);', 'REQUIRE(terminals>0, UNFINISHED);FIELD(chunk_count>0);', 147, 'settings'),
    r(160, 'REQUIRE(terminals>0, UNFINISHED);', 'REQUIRE(terminals>0, UNFINISHED);FIELD(terminal.ts>0);', 147, 'coverage'),
    r(139, 'for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 'if ((bits&(UINT32_C(1)<<PGWT_STREAM_SETTINGS_CHANGED)) && (bits&(UINT32_C(1)<<PGWT_STREAM_SETTING_UNSAFE))) bits&=~(UINT32_C(1)<<PGWT_STREAM_SETTINGS_CHANGED);\n    for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 126, 'unsafe-first'),
    r(162, 'for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 'if ((bits&(UINT32_C(1)<<PGWT_STREAM_UNKNOWN_KIND)) && (bits&(UINT32_C(1)<<PGWT_STREAM_RESERVED_FLAG))) bits&=~(UINT32_C(1)<<PGWT_STREAM_UNKNOWN_KIND);\n    for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 149, ''),
    r(163, 'for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 'if ((bits&(UINT32_C(1)<<PGWT_STREAM_RESERVED_FLAG)) && (bits&(UINT32_C(1)<<PGWT_STREAM_FIELD_COMBINATION))) bits&=~(UINT32_C(1)<<PGWT_STREAM_RESERVED_FLAG);\n    for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 150, ''),
    r(164, 'for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 'if ((bits&(UINT32_C(1)<<PGWT_STREAM_FIELD_COMBINATION)) && (bits&(UINT32_C(1)<<PGWT_STREAM_UNFINISHED))) bits&=~(UINT32_C(1)<<PGWT_STREAM_FIELD_COMBINATION);\n    for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 151, ''),
    r(165, 'for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 'if ((bits&(UINT32_C(1)<<PGWT_STREAM_TERMINAL_DUPLICATE)) && (bits&(UINT32_C(1)<<PGWT_STREAM_WRITER_STATUS_UNKNOWN))) bits&=~(UINT32_C(1)<<PGWT_STREAM_TERMINAL_DUPLICATE);\n    for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 152, ''),
    r(166, 'for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 'if ((bits&(UINT32_C(1)<<PGWT_STREAM_TERMINAL_NOT_LAST)) && (bits&(UINT32_C(1)<<PGWT_STREAM_WRITER_STATUS_UNKNOWN))) bits&=~(UINT32_C(1)<<PGWT_STREAM_TERMINAL_NOT_LAST);\n    for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 153, ''),
    r(167, 'for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 'if ((bits&(UINT32_C(1)<<PGWT_STREAM_WRITER_STATUS_UNKNOWN)) && (bits&(UINT32_C(1)<<PGWT_STREAM_WRITER_CLOSE_FAILED))) bits&=~(UINT32_C(1)<<PGWT_STREAM_WRITER_STATUS_UNKNOWN);\n    for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 154, ''),
    r(168, 'for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 'if ((bits&(UINT32_C(1)<<PGWT_STREAM_WRITER_CLOSE_FAILED)) && (bits&(UINT32_C(1)<<PGWT_STREAM_WRITE_ERROR))) bits&=~(UINT32_C(1)<<PGWT_STREAM_WRITER_CLOSE_FAILED);\n    for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 155, ''),
    r(169, 'for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 'if ((bits&(UINT32_C(1)<<PGWT_STREAM_WRITE_ERROR)) && (bits&(UINT32_C(1)<<PGWT_STREAM_RUN_INVALID_RECORD))) bits&=~(UINT32_C(1)<<PGWT_STREAM_WRITE_ERROR);\n    for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 156, ''),
    r(170, 'for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 'if ((bits&(UINT32_C(1)<<PGWT_STREAM_ADMISSION_REFUSED)) && (bits&(UINT32_C(1)<<PGWT_STREAM_PROGRAM_SKIPPED))) bits&=~(UINT32_C(1)<<PGWT_STREAM_ADMISSION_REFUSED);\n    for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 157, ''),
    r(171, 'for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 'if ((bits&(UINT32_C(1)<<PGWT_STREAM_PROGRAM_SKIPPED)) && (bits&(UINT32_C(1)<<PGWT_STREAM_SETTINGS_CHANGED))) bits&=~(UINT32_C(1)<<PGWT_STREAM_PROGRAM_SKIPPED);\n    for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 158, ''),
    r(172, 'for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 'if ((bits&(UINT32_C(1)<<PGWT_STREAM_SETTING_UNSAFE)) && (bits&(UINT32_C(1)<<PGWT_STREAM_TERMINAL_FAILED))) bits&=~(UINT32_C(1)<<PGWT_STREAM_SETTING_UNSAFE);\n    for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 159, ''),
    r(173, 'for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 'if ((bits&(UINT32_C(1)<<PGWT_STREAM_TERMINAL_FAILED)) && (bits&(UINT32_C(1)<<PGWT_STREAM_LIFETIME_AMBIGUOUS))) bits&=~(UINT32_C(1)<<PGWT_STREAM_TERMINAL_FAILED);\n    for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 160, ''),
    r(174, 'for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 'if ((bits&(UINT32_C(1)<<PGWT_STREAM_LIFETIME_AMBIGUOUS)) && (bits&(UINT32_C(1)<<PGWT_STREAM_LIFETIME_STRUCTURE))) bits&=~(UINT32_C(1)<<PGWT_STREAM_LIFETIME_AMBIGUOUS);\n    for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 161, ''),
    r(175, 'for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 'if ((bits&(UINT32_C(1)<<PGWT_STREAM_LIFETIME_STRUCTURE)) && (bits&(UINT32_C(1)<<PGWT_STREAM_SEQUENCE_DUPLICATE))) bits&=~(UINT32_C(1)<<PGWT_STREAM_LIFETIME_STRUCTURE);\n    for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 162, ''),
    r(176, 'for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 'if ((bits&(UINT32_C(1)<<PGWT_STREAM_SEQUENCE_DUPLICATE)) && (bits&(UINT32_C(1)<<PGWT_STREAM_SEQUENCE_REGRESSION))) bits&=~(UINT32_C(1)<<PGWT_STREAM_SEQUENCE_DUPLICATE);\n    for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 163, ''),
    r(177, 'for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 'if ((bits&(UINT32_C(1)<<PGWT_STREAM_SEQUENCE_REGRESSION)) && (bits&(UINT32_C(1)<<PGWT_STREAM_SEQUENCE_GAP))) bits&=~(UINT32_C(1)<<PGWT_STREAM_SEQUENCE_REGRESSION);\n    for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 164, ''),
    r(178, 'for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 'if ((bits&(UINT32_C(1)<<PGWT_STREAM_SEQUENCE_GAP)) && (bits&(UINT32_C(1)<<PGWT_STREAM_FIRST_FLAG))) bits&=~(UINT32_C(1)<<PGWT_STREAM_SEQUENCE_GAP);\n    for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 165, ''),
    r(179, 'case 53: case 54: return 24|32|2048|256|512;', 'case 53: case 54: return 24|32|2048|256|512|4;', 166, ''),
    r(180, 'case 20: return 24|128|256|512;', 'case 62: return 24|128;\n    case 20: return 24|128|256|512;', 167, ''),
    r(181, 'case 20: return 24|128|256|512;', 'case 63: return 24|128|512|4;\n    case 20: return 24|128|256|512;', 168, ''),
    r(182, 'case 66: return 24|32|4|256|512|1024;', 'case 66: return 24|32|4|256|512|1024|128;', 169, ''),
    r(183, 'FIELD(hook>=1 && hook<=6 && stage==(hook<=3 ? 2u : hook<=5 ? 4u : 6u));', 'FIELD((hook==7 && stage==2) || (hook>=1 && hook<=6 && stage==(hook<=3 ? 2u : hook<=5 ? 4u : 6u)));', 170, ''),
    r(184, 'FIELD(r->end==used);', 'FIELD(r->end==used || (used>=32 && r->end==used-32));', 171, ''),
    r(185, ['a->category==b->category && a->phase==b->phase',
            'if (!c) c=compare_u64(x->phase,y->phase);'],
      ['a->category==b->category', '/* start and stop share assembly state */'], 172),
    r(186, 'active=false;used=0;\n    }', 'active=false;used=0;\n        if (chunks[i].kind==72 && i+1<n && same_key(&chunks[i],&chunks[i+1])) FIELD(chunks[i+1].record->raw.end!=0);\n    }', 173, ''),
    r(187, "used==1 && message[0]=='1'", "(used==1 && message[0]=='1') || (used==2 && message[0]=='+' && message[1]=='1')", 174, ''),
    r(188, 'for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 'if ((bits&(UINT32_C(1)<<PGWT_STREAM_UNFINISHED)) && (bits&(UINT32_C(1)<<PGWT_STREAM_WRITER_STATUS_UNKNOWN))) bits&=~(UINT32_C(1)<<PGWT_STREAM_UNFINISHED);\n    for (unsigned reason=PGWT_STREAM_MALFORMED_INPUT;reason<=PGWT_STREAM_FIRST_FLAG;++reason)', 175, ''),
    r(189, '++terminals;terminal=*r;terminal_pos=i;', '++terminals;if (terminals==1) terminal=*r;terminal_pos=i;', 176, ''),
    r(190, 'REQUIRE(!r->val, TERMINAL_FAILED);', 'REQUIRE(r->val!=1, TERMINAL_FAILED);', 177, ''),
    r(191, 'REQUIRE((r->seq!=1 || (f&8)), FIRST_FLAG);', '/* deferred until lifetime resolution */', 178, ''),
]

# A small number of faults require two distinct edits. Each anchor is still
# required exactly once and both edits are applied before compilation.
def extra_patch(number, before, after):
    for i, row in enumerate(MUTANTS):
        if row[0] == f'M{number:02}':
            name, filename, old, new, witness = row
            MUTANTS[i] = (name, filename, [old, before], [new, after], witness)
            return
    raise ValueError(number)

extra_patch(86, 'out->run_records[out->run_record_count++]=all[i].raw;',
    'if (!(all[i].raw.kind==71 && all[i].raw.val==4 && i && all[i-1].raw.kind==71 && all[i-1].raw.val==4)) out->run_records[out->run_record_count++]=all[i].raw;')
extra_patch(189, 'if (terminals==1) {', 'if (terminals>=1) {')
extra_patch(191, 'all[i].lifetime=boundary-first;',
    'all[i].lifetime=boundary-first;\n        if (all[i].lifetime==0 && sequenced(r->kind)) REQUIRE((r->seq!=1 || (r->flags&8)), FIRST_FLAG);')

# M161 reorders the logical adapter boundary: unknown kind wins before any
# malformed-input check. The boolean-only M45 witness has no unknown kind.
MUTANTS.append(('M161', 'cases.py',
    '    if (not isinstance(scenario, dict)',
    '''    if isinstance(scenario, dict) and isinstance(scenario.get('records'), list):
        kinds = (1, 2, 20, 22, 30, 31, 32, 40, 41, 42, 50, 53, 54,
                 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 77, 78, 79)
        if any(isinstance(record, dict) and type(record.get('kind')) is int
               and record['kind'] not in kinds for record in scenario['records']):
            raise Malformed('unknown kind before malformed input',
                            {'status': 'INVALID', 'reason': 'UNKNOWN_KIND'})
    if (not isinstance(scenario, dict)''',
    '148-priority-malformed-kind'))
MUTANTS.sort(key=lambda row: (int(row[0].split('.')[0][1:]), row[0]))
