"""One executable deletion for each of the reviewer's 33 validator rules.

Each edit is compiled in a fresh namespace and run through the same equivalence
corpus. Oracle prefix answers are cached immutable bytes/tuples from the frozen
reader, never a validator result. Exceptions, unexecuted edits and unrelated
assertions are INVALID, not kills. No implementation switch disables rules.
"""
from pathlib import Path
import types

import receipt_validator


def disabled(predicate):
    return predicate,'(_rule_visit() and False)'


RULES={
    'span_end_le_exit':[disabled("state['stamp']>end")],
    'exact_eq_exit':[disabled("state['exact'] is not None and state['exact']!=end")],
    # Replaces the review's incorrect exact_open_extra rule after M1: mixed
    # exact ends are remembered while open and tested only on lifetime close.
    'exact_mixed_closed':[('or state[\'mixed\'] or','or (_rule_visit() and False) or')],
    'seq_regression':[disabled("stamp<state['stamp']")],
    'seq_duplicate':[disabled('len(seqs)!=len(batch)')],
    'seq_gap':[disabled("min(seqs)!=state['n']+1 or max(seqs)!=state['n']+len(batch)"),
        # The missing-key guard also enforces contiguity. Remove that part of
        # the same rule, safely skipping a hole rather than crashing a mutant.
        ('if f is None:\n                            return False','if f is None:\n                            continue')],
    'exit_seq_max':[disabled("f['kind']==50 and seq!=max(seqs)")],
    'ambig_dup_exit':[disabled("len(exit_set)!=len(exits) or exits and exits[0]<=old['exit']")],
    'ambig_seq1':[disabled("f['kind']!=50 and f['seq']==1 and f['ts'] in exit_set")],
    'closed_lifetime':[disabled("f['ts']<=old['exit']")],
    'local_grammar':[('self.bad |= not good','_rule_visit()')],
    'terminal_last':[disabled('uid!=self.last_selected')],
    'terminal_bound':[disabled('self.bound_min is not None and (self.bound_min!=ts or self.bound_max!=ts)')],
    'terminal_dup':[('or len(self.terminals)>1','or (_rule_visit() and False)')],
    'terminal_flags':[("self.bad |= bool(f['pre0'] or f['val'])",'_rule_visit()')],
    'run_invalid_kinds':[disabled('k in (65,69,72)')],
    'meta_offset':[("self.bad |= f['end']!=expected",'_rule_visit()')],
    'meta_trailing':[('self.bad |= any(raw[nul:])','_rule_visit()')],
    'setting_unsafe':[('self.bad |= value not in allowed','_rule_visit()')],
    'settings_changed':[('self.bad |= old!=value','_rule_visit()')],
    'optin':[('self.bad |= (self.optin>1 or','self.bad |= (_rule_visit() and False) and (self.optin>1 or')],
    'meta_unterminated':[('if self.bad or self.active or','if self.bad or (_rule_visit() and False) or')],
    'gap_before_candidate':[disabled('gap_min<max_w')],
    'late_records':[('contradict(min(suffix,gap_min))','_rule_visit(); contradict(gap_min)')],
    'reader_failed':[('reader_failed=True\n                    first_bad=min(first_bad,ordinal)','_rule_visit()')],
    'barrier_tuple':[disabled('not ref.barrier_consistent(cp)')],
    'history_counters':[("history['counters'][i]=value",'_rule_visit()')],
    'history_rings':[('old[key]=value','_rule_visit()')],
    'frame_link':[disabled('seq!=sequence+1 or (self_off,prev,prev_crc)!=(at,previous,previous_crc)')],
    'frame_crc':[disabled('zlib.crc32(head+payload)!=checksum')],
    'final_stops':[('final=True','_rule_visit()')],
    'strict_selection':[('if minimum>=w:','if _rule_visit() and minimum>w:')],
    'local_untrusted':[('if good and k in ref.S.PROCESS:','if _rule_visit() and k in ref.S.PROCESS:')],
}

# These are implications of other retained rules for last_clean, not waivers.
# Every single deletion must equal the reference on the ENTIRE corpus. Tests
# below also remove the deciding rule and demand a successful divergent run.
REDUNDANT={
    'span_end_le_exit':('exit_seq_max','span_after_exit',
        'exit_seq_max places the exit last; seq_regression forces every earlier span end <= its exit stamp'),
    'exact_mixed_closed':('exact_eq_exit','mixed_closed_lifetime',
        'the first exact end must equal exit; any different later end either regresses or exceeds the last exit stamp'),
    'seq_duplicate':('seq_gap','duplicate_sequence',
        'contiguous min/max and every required key in a len(batch) domain imply len(batch) distinct sequences'),
    'ambig_dup_exit':('exit_seq_max','duplicate_exit',
        'equal exits share a bucket: duplicate sequences fail seq_duplicate; distinct exit sequences fail exit_seq_max'),
    'terminal_dup':('terminal_last','terminal_dup',
        'with two distinct terminal positions the first cannot be the last selected record'),
    'history_counters':(None,'counter_history',
        'a changed loss/skip sample is below baseline (reason 7) or above (reasons 8..14); '
        'these are persistent, so writer_failed or reader_failed already forbids any later CLEAN; '
        'before failure every available sample equals its baseline'),
}


def build(names):
    source=Path(receipt_validator.__file__).read_text()
    for name in names:
        for old,new in RULES[name]:
            if source.count(old)!=1:
                raise AssertionError(f'INVALID validator rule edit {name}: match count {source.count(old)}')
            source=source.replace(old,new)
    module=types.ModuleType('p8_rule_mutant_'+'_'.join(names))
    module.__file__=receipt_validator.__file__
    module.reaches=0
    def visit():
        module.reaches+=1
        return True
    module._rule_visit=visit
    exec(compile(source,module.__file__,'exec'),vars(module))
    return module


def counter_proof(ref):
    # Exhaust the order categories (below/equal/above/unavailable), independently
    # for all six summed-loss counters and each program skip. Nonzero loss
    # baselines already cause persistent reason 1. Available skip baselines may
    # be nonzero; their increases/decreases are persistent 14/7 respectively.
    import copy
    checked=0
    for base in (0,5):
        d=ref.descriptor_defaults()
        for program in d['programs']:
            program['skip']=base
        baseline=ref.loss_baselines(d)+[p['skip'] for p in d['programs']]
        for i,b in enumerate(baseline):
            for value in (None,max(0,b-1),b,b+1):
                cp=ref.checkpoint_defaults(d,dict(type='CLEAN',W=10),1,658,0,0)
                (cp['loss'] if i<6 else cp['skips'])[i if i<6 else i-6]=value
                cp=ref.decode_checkpoint(ref.encode_checkpoint(cp),d,2,1,658,0,0)
                history=dict(counters=copy.copy(baseline),rings=[dict(target=r['producer'],reached=r['consumer']) for r in d['rings']])
                reasons,cls=ref.writer_reasons(d,cp,history,False)
                if value is not None and value!=b:
                    assert cls==2 and set(reasons)&ref.PERSISTENT
                checked+=1
    # A decrease from a last available skip can change reason 7, but both
    # histories already forbid certification through the same persistent latch.
    d=ref.descriptor_defaults()
    cp=ref.checkpoint_defaults(d,dict(type='FAILED',W=30,reasons=[7,14,25]),3,1450,1054,0)
    cp['skips'][0]=3
    cp=ref.decode_checkpoint(ref.encode_checkpoint(cp),d,3,3,1450,1054,20)
    baseline=ref.loss_baselines(d)+[p['skip'] for p in d['programs']]
    history=dict(counters=baseline[:],rings=[dict(target=r['producer'],reached=r['consumer']) for r in d['rings']])
    without_history,cls=ref.writer_reasons(d,cp,history,True)
    history['counters'][6]=5
    with_history,cls_history=ref.writer_reasons(d,cp,history,True)
    assert 7 not in without_history and 7 in with_history and cls==cls_history==2
    return checked


def gate(ref,corpus,equivalent,mismatch):
    assert len(RULES)==33
    killed=redundant=0
    by_name={name:(raw,ends,expected) for name,raw,ends,expected in corpus}
    for name in RULES:
        mutant=build([name])
        difference=None
        for case,raw,ends,expected in corpus:
            before=mutant.reaches
            try:
                equivalent(raw,ends,ref,implementation=mutant.validate,expected=expected)
            except mismatch as error:
                if mutant.reaches==before:
                    raise AssertionError('INVALID unreached rule '+name) from error
                difference=(case,str(error))
                break
        if difference:
            if name in REDUNDANT:
                raise AssertionError(f'false redundancy argument {name}: {difference}')
            killed+=1
            print(f'VALIDATOR_RULE_MUTANT {name} KILLED case={difference[0]} {difference[1]}')
        else:
            if name not in REDUNDANT or not mutant.reaches:
                raise AssertionError('surviving validator rule mutant '+name)
            covering,witness,argument=REDUNDANT[name]
            if covering:
                combined=build([name,covering])
                raw,ends,expected=by_name[witness]
                # Either guard alone must still refuse this same witness;
                # only deleting both may produce the successful mismatch.
                covering_only=build([covering])
                equivalent(raw,ends,ref,implementation=covering_only.validate,expected=expected)
                try:
                    equivalent(raw,ends,ref,implementation=combined.validate,expected=expected)
                except mismatch:
                    pass
                else:
                    raise AssertionError('unproved redundancy '+name)
            else:
                assert counter_proof(ref)>0
                raw,_,expected=by_name[witness]
                assert expected[-1] is not None and expected[-1][0]==1
            redundant+=1
            print(f'VALIDATOR_RULE_REDUNDANT {name} checked=PASS argument={argument}')
    print(f'VALIDATOR_RULE_MUTANTS killed={killed} survived=0 redundant={redundant}')
