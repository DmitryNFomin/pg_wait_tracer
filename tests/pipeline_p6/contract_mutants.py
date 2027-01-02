"""Requalify immutable contract alternatives through stored P6 output.

The P2/P3 manifests, witnesses, independent references and production mutation
decisions are imported read-only. Temporary candidate copies alone are edited.
Upstream composition and documented non-expressible alternatives remain
separate from admitted lifetime numerical depth.
"""
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import time

ROOT = Path(__file__).resolve().parents[2]


def generated_c(source, p3):
    # Generated temporary copies have one statement per line. A uniform zero
    # indentation avoids mixing the original indentation with inserted lines;
    # all compiler warnings remain enabled and string tokens are preserved.
    # C translation phase 2 joins escaped physical lines before tokenization.
    # Keep continued wrapper macros inside the formatter's preprocessor token.
    source = source.replace('\\\n', '')
    return '\n'.join(line.lstrip() for line in p3.statement_lines(source).splitlines())+'\n'


def waits_build(directory, compiler, p3, definition=None, *, extra_sources=(), extra_flags=()):
    for name in ('pure_accounting.c', 'pure_accounting.h', 'pure_life.c'):
        shutil.copyfile(ROOT/'src/core'/name, directory/name)
    shutil.copyfile(Path(__file__).with_name('contract_waits.c'), directory/'p6_contract_waits.c')
    if definition and definition['name'] == 'M89.4':
        # Zero is the native source-index sentinel. Inject the same prohibited
        # zero anchor at the projection boundary, after valid retention, so a
        # codec refusal cannot be mistaken for this source-membership kill.
        helper = directory/'p6_contract_waits.c'
        source = helper.read_text()
        declarations = '''
#include <string.h>
void pgwt_p2_mutant_reached(void);
typedef struct { const pgwt_waits_sink *sink;bool has_zero_anchor; } p6_wrong_zero_sink;
static int p6_wrong_zero_read(void *ctx,uint64_t index,uint32_t *out,size_t cap,size_t *got)
{
    const pgwt_waits_sources *original=ctx;
    if (index>original->count+1 || (cap && !out)) return -4;
    *got=0;
    if (!cap) return 0;
    if (!index) { out[(*got)++]=0;++index;--cap; }
    size_t tail=0;
    int rc=original->read(original->ctx,index-1,out+*got,cap,&tail);
    *got+=tail;
    return rc;
}
static int p6_wrong_zero_emit(void *ctx,pgwt_waits_action action,const pgwt_waits_observation *o)
{
    p6_wrong_zero_sink *wrapped=ctx;
    pgwt_waits_observation wrong=*o;
    pgwt_waits_sources original=o->source_seqs;
    if (wrapped->has_zero_anchor && !strcmp(o->timing_source,"store_probe") && o->start.present) {
        if (original.count==UINT64_MAX) return -4;
        pgwt_p2_mutant_reached();
        wrong.source_seqs=(pgwt_waits_sources){original.count+1,&original,p6_wrong_zero_read};
    }
    return wrapped->sink->emit(wrapped->sink->ctx,action,&wrong);
}
'''
        source = source.replace('#include "pure_accounting.h"', '#include "pure_accounting.h"\n'+declarations)
        anchor = '    if (!rc) rc = pgwt_waits_machine_project(shared, sink, result);'
        p3.equal(1, source.count(anchor), 'WM zero-anchor projection fault anchor')
        source = source.replace(anchor, '''    p6_wrong_zero_sink wrapped={sink,false};
    if (!rc) rc=complete->rewind(complete->ctx);
    while (!rc) {
        pgwt_stream_record r;uint64_t ordinal;bool eof;
        rc=complete->next(complete->ctx,&r,&ordinal,&eof);
        if (rc || eof) break;
        if (r.kind==2 && !r.seq) wrapped.has_zero_anchor=true;
    }
    pgwt_waits_sink wrong={&wrapped,p6_wrong_zero_emit};
    if (!rc) rc=pgwt_waits_machine_project(shared,sink ? &wrong:NULL,result);''')
        helper.write_text(source)
    adapter = directory/'adapter.c'
    source = adapter.read_text()
    anchor = 'int rc=pgwt_waits_evaluate(&in,&cursor,&a->memory,&sink,&out);'
    if source.count(anchor) != 1:
        raise p3.Infrastructure('WM retained transport missing/ambiguous evaluator call')
    source = '#include "p6_contract_waits.c"\n' + source.replace(anchor,
        'int rc=p6_contract_waits_evaluate(&in,&cursor,&a->memory,&sink,&out);')
    adapter.write_text(source)
    for name in ('pure_waits.c', 'adapter.c', 'driver.c'):
        path = directory/name
        path.write_text(generated_c(path.read_text(), p3))
    command = shlex.split(compiler) + ['-std=c11', '-O2', '-g', '-Wall', '-Wextra', '-Werror', '-pedantic']
    command += shlex.split(os.environ.get('CFLAGS', ''))
    command += ['-I'+str(directory)] + [str(directory/name) for name in
        ('driver.c', 'pure_stream.c', 'pure_waits.c', 'pure_accounting.c', 'pure_life.c')]
    command += list(map(str, extra_sources)) + list(extra_flags)
    command += ['-o', str(directory/'driver')]
    run = subprocess.run(command, capture_output=True, text=True, timeout=300)
    if run.returncode:
        raise p3.Infrastructure('WM retained BUILD_ERROR (not a kill): '+run.stdout+run.stderr)
    return directory/'driver'


def waits_suite(work, compiler, p2, p3, only=None):
    started, load = time.monotonic(), os.getloadavg()
    stream, waits = p2.oracle_modules()
    fixtures, expected = p2.load(stream, waits)
    directory = work/'wm-retained';directory.mkdir()
    p2.sources(directory/'clean')
    binary = waits_build(directory/'clean', compiler, p3)
    baseline = p2.frozen(binary, fixtures, expected)
    original_mutate = p2.mutate
    original_baseline = p2.baseline_binary

    def mutate(destination, definition):
        p2.sources(destination)
        for name in ('pure_waits.c', 'adapter.c'):
            path = destination/name
            path.write_text('void pgwt_p2_mutant_reached(void);\n'+path.read_text())
        path = destination/definition['filename']
        source = path.read_text()
        before, after = definition['before'], definition['after']
        if definition['name'] == 'M54.1':
            # The legacy adapter numbers invented calls by delivery position,
            # including unsequenced witnesses. P6's raw index correctly rejects
            # that gap before projection. Keep the same diagnostic-to-call
            # fault, with a dense invented sequence and its required first bit;
            # the intended kind assertion must still catch the phantom waits.
            after = before + '''
    if (r->kind==40 || r->kind==41 || r->kind==42 || r->kind==64) {
        pgwt_p2_mutant_reached();
        uint32_t invented=1;
        for (size_t z=0;z+1<a->position;++z) {
            const pgwt_stream_record *previous=&a->life->observations[z];
            if (previous->seq || previous->kind==40 || previous->kind==41 ||
                previous->kind==42 || previous->kind==64) ++invented;
        }
        r->kind=20;r->seq=invented;r->flags=16u | (invented==1 ? 8u:0u);
        r->end=r->ts;r->val=0x05000001;
    }'''
        pairs = zip(before, after) if isinstance(before, list) else [(before, after)]
        if definition['name'] == 'M89.4':
            pairs = []
        for anchor, replacement in pairs:
            if source.count(anchor) != 1:
                raise p3.Infrastructure(definition['name']+' WM retained BAD_ANCHOR')
            source = source.replace(anchor, replacement, 1)
        path.write_text(source)
        for name, anchor, replacement in definition.get('patches', []):
            path = destination/name;source = path.read_text()
            if source.count(anchor) != 1:
                raise p3.Infrastructure(definition['name']+' WM retained BAD_ANCHOR extra')
            path.write_text(source.replace(anchor, replacement, 1))
        return waits_build(destination, compiler, p3, definition)

    try:
        p2.mutate = mutate
        p2.baseline_binary = lambda ignored: binary
        if only:
            manifest = p2.module(ROOT/'tests/pipeline_p2/mutants.py', 'p6_wm_selected')
            selected = [d for d in manifest.MUTANTS if d['name'] == only]
            p3.equal(1, len(selected), 'WM selected alternative')
            for fixture in (p2.CASES.exit_stamp_witness(), p2.CASES.barrier_tie_witness()):
                fixtures[fixture['id']] = fixture
                expected[fixture['id']] = p2.reference(fixture, stream, waits)[1]
                baseline[fixture['id']] = p2.run(binary, [fixture])[0]
            p2.mutant_run(directory, selected, fixtures, expected, baseline, stream, waits)
            print('WM_RETAINED_PARTIAL selected='+only+' full_inventory=NOT_RUN', flush=True)
        else:
            p2.mutants(directory, fixtures, expected, baseline, stream, waits)
    finally:
        p2.mutate = original_mutate
        p2.baseline_binary = original_baseline
    if only:
        return
    print('WM_RETAINED ids=96 variants=141 stored_rebuild_resume_project=PASS '
          'upstream_composition=separate elapsed_seconds='+str(round(time.monotonic()-started, 3))+
          ' load_start='+str(load)+' load_end='+str(os.getloadavg()), flush=True)


# Every hard-coded port below rewrites a fixed text. A port whose text is
# absent is an infrastructure error naming the mutant and that text, never a
# silent no-op that would let an unported recipe report a verdict.
RAW_COUNT_PORTS = ('M19.raw62-count', 'M22.every-raw32', 'M24.attached-latch-point',
                   'M26.consumed-marker', 'M70.invent-completion', 'M70.invent-unclassified')


def port(p3, mutant, text, old, new):
    if old not in text:
        raise p3.Infrastructure('AM retained PORT_TEXT_MISSING mutant=' + mutant + ' text=' + repr(old))
    return text.replace(old, new)


def accounting_build(directory, compiler, p3, definition=None, *, extra_sources=(), extra_flags=()):
    mutant = definition['name'] if definition else 'clean'
    p6_adapter = port(p3, mutant, (Path(__file__).with_name('adapter.c')).read_text(),
        '#include "../pipeline_p3/driver.c"', '#include "p3_driver.c"')
    # This route qualifies the stored representation and the complete A query.
    # The ordinary P6 rig separately checks full/range/project consistency. A
    # deliberate query-boundary fault must reach the independent complete JSON
    # assertion here, rather than become an execution refusal in that test-only
    # differential before any answer is returned.
    anchor = '    int rc = p6_prepare(a, stream, windows, nw, name);'
    p3.equal(1, p6_adapter.count(anchor), 'AM stored full-query transport anchor')
    p6_adapter = p6_adapter.replace(anchor, '    int rc = p6_prepare(a, stream, windows, 0, name);')
    p6_driver = Path(__file__).with_name('driver.c').read_text()
    if definition and definition['filename'] == 'driver.c':
        # M91's integration mutation belongs after the actual retained
        # evaluation, rather than in the unused imported batch entry point.
        anchor = '    if (!rc) rc = literal(&a->output, "]");\n    return rc;\n}\n\n/* Sum retained work'
        replacement = '''    if (!rc && stream->lifetime_count && stream->lifetimes[0].observation_count) {
        pgwt_a_mutant_reached();stream->lifetimes[0].observations[0].val^=1;
    }
''' + anchor
        p3.equal(1, p6_adapter.count(anchor), 'AM native nonmutation anchor')
        p6_adapter = p6_adapter.replace(anchor, replacement)
    if definition and definition['filename'] == 'adapter.c':
        # M71's fake thread lifetime must enter the retained lifetime loop.
        anchor = '''    for (size_t i = 0; i < stream->lifetime_count; ++i) {
        const pgwt_stream_lifetime *sl = &stream->lifetimes[i];'''
        replacement = '''    size_t wrong_threads=0;
    for (size_t z=0;z<stream->run_record_count;++z)
        if (stream->run_records[z].kind==77) ++wrong_threads;
    for (size_t i=0;i<stream->lifetime_count+wrong_threads;++i) {
        pgwt_stream_record fake_record={0};pgwt_stream_lifetime fake_life={0};
        const pgwt_stream_lifetime *sl;
        if (i<stream->lifetime_count) sl=&stream->lifetimes[i];
        else {
            pgwt_a_mutant_reached();
            fake_record.pid=UINT32_MAX-(uint32_t)wrong_threads+(uint32_t)(i-stream->lifetime_count);
            fake_record.kind=20;fake_record.seq=1;fake_record.flags=24;
            fake_record.ts=fake_record.end=stop;fake_record.val=83886081;
            fake_life.pid=fake_record.pid;fake_life.observations=&fake_record;
            fake_life.observation_count=1;sl=&fake_life;
        }'''
        p3.require(p6_adapter.count(anchor) >= 1, 'AM native thread-lifetime anchor')
        p6_adapter = p6_adapter.replace(anchor, replacement, 1)
    # Observe the borrowed W callback object over its complete live scope.
    # This makes M91's write detectable even when the caller supplied a
    # session-backed temporary descriptor instead of a resident object.
    p6_adapter = '''#include "pure_accounting.h"
#include <string.h>
static bool p6_contract_mutated_input;
void pgwt_p6_contract_observation(const pgwt_waits_observation *before,
                                   const pgwt_waits_observation *after)
{
    if (memcmp(before,after,sizeof(*before))) p6_contract_mutated_input=true;
}
''' + p6_adapter
    p6_driver = port(p3, mutant, p6_driver, '        reached = false;',
        '        reached = false;p6_contract_mutated_input=false;')
    p6_driver = port(p3, mutant, p6_driver, 'saved == stream_hash(&stream) && (!a || a->raw.w_unchanged);',
        'saved == stream_hash(&stream) && (!a || a->raw.w_unchanged) && !p6_contract_mutated_input;')
    shutil.copyfile(directory/'driver.c', directory/'p3_driver.c')
    shutil.copyfile(directory/'adapter.c', directory/'p3_adapter.c')
    path = directory/'p3_driver.c'
    path.write_text(port(p3, mutant, path.read_text(), '#include "adapter.c"', '#include "p3_adapter.c"'))
    (directory/'driver.c').write_text(p6_driver)
    (directory/'adapter.c').write_text(p6_adapter)
    for helper in ('concurrency.c', 'io_retry.c'):
        shutil.copyfile(Path(__file__).with_name(helper), directory/helper)
    life = (ROOT/'src/core/pure_life.c').read_text()
    life = port(p3, mutant, life, '#include "pure_accounting.h"', '''#include "pure_accounting.h"
void pgwt_p6_contract_observation(const pgwt_waits_observation *,const pgwt_waits_observation *);''')
    anchor = '            LTRY(sink->emit(sink->ctx, PGWT_WAITS_UPSERT, &item.value.observation));'
    p3.equal(1, life.count(anchor), 'AM borrowed W observation scope anchor')
    life = life.replace(anchor, '''            pgwt_waits_observation checked;
            memcpy(&checked,&item.value.observation,sizeof(checked));
''' + anchor + '''
            pgwt_p6_contract_observation(&checked,&item.value.observation);''')
    if definition and definition['name'] == 'M66.extend-boundary':
        # Put the improper extension at retained LIFE projection, keeping W's
        # original stop and the valid internal catalog/cut untouched.
        prototype = 'static int p6_wrong_envelope(life_tape *,pgwt_a_item *);\n'
        anchor = 'static int tape_item(life_tape *t, unsigned tag, uint64_t index, pgwt_a_item *item)\n{'
        p3.equal(1, life.count(anchor), 'AM native envelope prototype anchor')
        life = life.replace(anchor, prototype+anchor)
        helper = r'''static int p6_wrong_envelope(life_tape *t,pgwt_a_item *item)
{
    if (item->value.life.ends_at_exit) return 0;
    pgwt_waits_machine *origin=machine_origin(t->waits);
    pgwt_waits_cursor cursor={origin,raw_rewind,raw_next};
    LTRY(cursor.rewind(cursor.ctx));
    for (;;) {
        PGWT_LIFE_WORK(L_CONTROL,1);
        pgwt_stream_record r;uint64_t ordinal;bool eof;
        LTRY(cursor.next(cursor.ctx,&r,&ordinal,&eof));
        if (eof) break;
        bool evidence=false;
        switch (r.kind) {
        case 1:case 20:case 22:case 30:case 31:case 32:case 50:case 53:
        case 54:case 61:case 62:case 63:case 66:case 67:case 68:evidence=true;break;
        default:break;
        }
        if (evidence && r.ts>item->value.life.b) {
            pgwt_a_mutant_reached();item->value.life.b=r.ts;
            if (!item->value.life.a.present) item->value.life.a=(pgwt_waits_optional){true,r.ts};
        }
    }
    return 0;
}
'''
        anchor = 'static int cow_item(life_tape *t, unsigned tag, uint64_t index, pgwt_a_item *item)\n{'
        p3.equal(1, life.count(anchor), 'AM native envelope helper anchor')
        life = life.replace(anchor, helper+anchor)
        for anchor in (
                '            item->value.life.b = t->view_cut.b;',
                '        item->value.life.input.source_token = t->token;',
                '        item->value.life.b = t->waits->cut.b;item->value.life.ends_at_exit = life_closed(t->waits);'):
            p3.equal(1, life.count(anchor), 'AM native envelope projection anchor')
            life = life.replace(anchor, anchor+'\n        LTRY(p6_wrong_envelope(t,item));')
    (directory/'pure_life.c').write_text(life)
    for path in directory.glob('*.c'):
        path.write_text(generated_c(path.read_text(), p3))
    # Forced before each unit's own feature macros: no system header here
    # (see build() in tests/test_pipeline_p6.py).
    (directory/'life_counter.h').write_text('''void pgwt_life_test_work(unsigned,__UINT64_TYPE__);
#define PGWT_LIFE_WORK(k,n) pgwt_life_test_work(k,n)
int pgwt_life_test_io(unsigned);
#define PGWT_LIFE_IO(k) pgwt_life_test_io(k)
void pgwt_a_mutant_reached(void);
void pgwt_life_test_batch_work(__UINT64_TYPE__);
#define PGWT_WAITS_WORK(n) pgwt_life_test_batch_work(n)
void pgwt_life_test_route(const char *);
#define PGWT_LIFE_ROUTE(s) pgwt_life_test_route(s)
void pgwt_life_test_row(unsigned);
#define PGWT_LIFE_ROW(r) pgwt_life_test_row(r)
''')
    command = shlex.split(compiler) + ['-std=c11', '-O2', '-g', '-Wall', '-Wextra', '-Werror', '-pedantic',
        '-DPGWT_ACCOUNTING_TEST'] + shlex.split(os.environ.get('CFLAGS', ''))
    command += ['-include', str(directory/'life_counter.h'), '-I'+str(directory)]
    command += [str(directory/name) for name in
        ('driver.c', 'pure_stream.c', 'pure_waits.c', 'pure_accounting.c', 'pure_life.c')]
    command += list(map(str, extra_sources)) + list(extra_flags)
    command += ['-o', str(directory/'driver')]
    run = subprocess.run(command, capture_output=True, text=True, timeout=300)
    if run.returncode:
        raise p3.Infrastructure('AM retained BUILD_ERROR (not a kill): '+run.stdout+run.stderr)
    return directory/'driver'


def accounting_suite(work, compiler, p3, only=None):
    started, load = time.monotonic(), os.getloadavg()
    refs = p3.references()
    fixtures, expected = p3.load(refs)
    directory = work/'am-retained';directory.mkdir()
    p3.sources(directory/'clean')
    binary = accounting_build(directory/'clean', compiler, p3)
    p3.compare(binary, list(fixtures.values()), list(expected.values()), 'AM RETAINED ANCHORS')
    definitions = p3.module(ROOT/'tests/pipeline_p3/mutants.py', 'p6_am_contract_manifest')
    names = [m['name'] for m in definitions.MUTANTS+definitions.NOT_EXPRESSED]
    p3.require(len(names) == len(set(names)) and
        {n.split('.')[0] for n in names} == {f'M{i:02}' for i in range(1, 92)}, 'AM retained variant inventory')
    for number, total in definitions.VARIANT_COUNTS.items():
        p3.equal(total, sum(n.startswith(f'M{number:02}.') for n in names), 'AM retained alternative count')
    original_mutate = p3.mutate

    def mutate(destination, definition, shared):
        del shared
        p3.sources(destination)
        for edit in [definition]+definition.get('extra', []):
            target = destination/edit.get('filename', 'pure_accounting.c')
            if target.name == 'request_adapter.py':
                source = (ROOT/'tests/test_pipeline_p3.py').read_text()
                if 'ROOT = Path(__file__).resolve().parents[1]' not in source:
                    raise p3.Infrastructure('AM retained PORT_TEXT_MISSING mutant=' + definition['name'] +
                                            ' text=' + repr('ROOT = Path(__file__).resolve().parents[1]'))
                source = source.replace(
                    'ROOT = Path(__file__).resolve().parents[1]', 'ROOT = Path('+repr(str(ROOT))+')', 1)
            else:
                source = target.read_text()
            before, after = edit['before'], edit['after']
            null_subrow = {'M06.drop-subrow-word':'start_unknown',
                           'M79.erase-open-word':'open_at_stop',
                           'M89.erase-unanimous-word':'ownership_conflict'}
            if definition['name'] in null_subrow and edit is definition:
                # Erase only the subrow's word at the real numerical render
                # decision. Changing a support after catalog insertion leaves
                # an orphan native catalog edge and is correctly refused by B.
                before = '                TRY(word_json(q,child->key.word));'
                cause = null_subrow[definition['name']]
                after = '''                pgwt_a_word wrong_word=child->key.word;
                if (wrong_word.known && eq(child->key.cause,"''' + cause + '''")) {
                    pgwt_a_mutant_reached();wrong_word=(pgwt_a_word){false,0};
                }
                TRY(word_json(q,wrong_word));'''
            if definition['name'] == 'M07.lexical' and edit is definition:
                # The retained index remains numerically ordered. Exercise
                # the prohibited lexical presentation at the actual query
                # ordering decision, after accumulation has consumed that
                # valid index, rather than corrupting its construction order.
                before = 'static int render_life(query *q,query_life *life)\n{'
                after = before + '''
    query_row *wrong_rows=q->rows.p;
    for (size_t i=life->begin;i<life->end;++i) {
        if (!eq(wrong_rows[i].key.class_name,classes[0]) || !wrong_rows[i].key.word.known) continue;
        for (size_t j=i+1;j<life->end;++j) {
            if (!eq(wrong_rows[j].key.class_name,classes[0]) || !wrong_rows[j].key.word.known) continue;
            char left[16],right[16];
            snprintf(left,sizeof(left),"%" PRIu32,wrong_rows[i].key.word.value);
            snprintf(right,sizeof(right),"%" PRIu32,wrong_rows[j].key.word.value);
            pgwt_a_mutant_reached();
            if (strcmp(left,right)>0) {
                query_row swap=wrong_rows[i];wrong_rows[i]=wrong_rows[j];wrong_rows[j]=swap;
            }
        }
    }'''
            if definition['name'] == 'M20.raw63-named' and edit is definition:
                # The same erroneous raw-to-wait classification must retain
                # the named catalog's support reference in the indexed view.
                after = port(p3, definition['name'], after, 's.named=true;',
                    's.named=true;s.from_w=true;s.observation=v.r.seq;')
            if definition['name'] == 'M28.restore-remainders' and edit is definition:
                # Retain the same wrong remainder classification, but insert
                # its catalog row after that decision. An orphan catalog from
                # the superseded class is a structural rejection, not this
                # semantic mutant's intended assertion.
                p3.require(after.startswith(before), 'AM remainder classification port')
                after = after[len(before):]+before
            if definition['name'] == 'M62.allocate-reuse-gap' and edit is definition:
                # Empty opened generations are not predecessor lifetimes.
                # Carry this deliberate gap-allocation fault only between
                # nonempty lifetime evaluations, as in its contract witness.
                if not isinstance(after, list) or sum(part.count('wrong_previous_b=p->b;') for part in after) != 1:
                    raise p3.Infrastructure('AM retained PORT_TEXT_MISSING mutant=' + definition['name'] +
                                            ' text=' + repr('wrong_previous_b=p->b;'))
                after = [part.replace('wrong_previous_b=p->b;',
                    'if (p->a.present) wrong_previous_b=p->b;') for part in after]
            pairs = zip(before, after) if isinstance(before, list) else [(before, after)]
            if definition['name'] == 'M66.extend-boundary' and edit is definition:
                pairs = []
            for anchor, replacement in pairs:
                p3.equal(1, source.count(anchor), definition['name']+' AM retained unique anchor')
                # The batch structs tolerate an ignored payload behind an
                # unknown word; the stored codec requires its canonical zero.
                # Preserve the same null-word fault without manufacturing a
                # codec rejection in place of its intended result difference.
                replacement = re.sub(
                    r'([A-Za-z_][A-Za-z_0-9]*(?:(?:->|\.)[A-Za-z_][A-Za-z_0-9]*)*)\.known\s*=\s*false;',
                    r'\1=(pgwt_a_word){false,0};', replacement)
                if definition['name'] in RAW_COUNT_PORTS:
                    for text in ('count extra={0};', 'extra.observation=r->seq;'):
                        if text not in replacement:
                            raise p3.Infrastructure('AM retained PORT_TEXT_MISSING mutant=' +
                                                    definition['name'] + ' text=' + repr(text))
                    # A fabricated raw completion also needs the zero-duration
                    # support its invented named catalog entry refers to. The
                    # native catalog guard stays intact; no W object changes.
                    row_anchor = ('if (access.backend!=A_RESIDENT) { TRY(row_append(access,&row)); } '
                                  'else { prepare *p=access.resident;TRY(push(p->m,&p->rows,&row)); }')
                    if row_anchor in replacement:
                        p3.equal(1, replacement.count(row_anchor), 'AM fabricated raw-count catalog anchor')
                    replacement = port(p3, definition['name'], replacement, row_anchor, row_anchor+'''
    bool has_word=false;
    for (uint64_t z=0;z<support_count(access);++z) {
        support prior;TRY(support_read(access,z,&prior));
        if (prior.from_w && prior.word.known && prior.word.value==extra.word.value) has_word=true;
    }
    if (!has_word) {
        support fabricated={0};fabricated.s=fabricated.e=extra.t;
        fabricated.observation=extra.observation;fabricated.word=extra.word;
        fabricated.cause=-1;fabricated.named=fabricated.from_w=true;
        TRY(raw_output_append(access,&fabricated,NULL));
        pgwt_a_item view={0};view.tag=PGWT_A_SUPPORT;view.id=support_count(access)-1;
        view.observation_id=opt(extra.observation);view.value.support.s=view.value.support.e=extra.t;
        view.value.support.word=extra.word;view.value.support.named=true;
        TRY(item_emit(access,&view));
    }
''')
                source = source.replace(anchor, replacement, 1)
            if target.suffix == '.py':
                compile(source, str(target), 'exec')
            else:
                source = 'extern void pgwt_a_mutant_reached(void);\n'+source
            target.write_text(source)
        return accounting_build(destination, compiler, p3, definition)

    # Fail-closed port control: remove one port's expected text from a copy
    # of its real recipe. The suite must report the infrastructure error that
    # names the mutant and text, before any build or verdict.
    probe = dict(next(d for d in definitions.MUTANTS if d['name'] == 'M62.allocate-reuse-gap'))
    probe['after'] = [part.replace('wrong_previous_b=p->b;', 'wrong_previous_b=p->b+0;') for part in probe['after']]
    try:
        mutate(directory/'port-control', probe, None)
    except p3.Infrastructure as error:
        p3.require('PORT_TEXT_MISSING mutant=M62.allocate-reuse-gap' in str(error) and
                   'wrong_previous_b=p->b;' in str(error), 'AM retained port control assertion: ' + str(error))
        print('AM_RETAINED_CONTROL RED name=port-text-absent mutant=M62.allocate-reuse-gap'
              ' assertion=PORT_TEXT_MISSING verdict=none', flush=True)
    else:
        raise p3.Infrastructure('AM retained port control survived: absent port text produced a build')
    for name in RAW_COUNT_PORTS:
        probe = dict(next(d for d in definitions.MUTANTS if d['name'] == name))
        text = ('if (access.backend!=A_RESIDENT) { TRY(row_append(access,&row)); } '
                'else { prepare *p=access.resident;TRY(push(p->m,&p->rows,&row)); }')
        p3.equal(1, probe['after'].count(text), 'AM raw-count port control recipe anchor')
        probe['after'] = probe['after'].replace(text, text.replace('!=A_RESIDENT', '!= A_RESIDENT'))
        try:
            mutate(directory/('port-control-'+name), probe, None)
        except p3.Infrastructure as error:
            p3.require('PORT_TEXT_MISSING mutant='+name in str(error) and repr(text) in str(error),
                       'AM retained raw-count port control assertion: ' + str(error))
            print('AM_RAW_COUNT_PORT_CONTROL RED name=port-text-absent mutant='+name+
                  ' assertion='+str(error)+' verdict=none', flush=True)
        else:
            raise p3.Infrastructure('AM retained raw-count port control survived: absent text produced a build')
    try:
        p3.mutate = mutate
        selected = [d for d in definitions.MUTANTS if not only or d['name'] == only]
        if only:
            p3.equal(1, len(selected), 'AM selected alternative')
        killed = p3.mutant_run(directory, binary, selected, fixtures, refs)
    finally:
        p3.mutate = original_mutate
    if only:
        print('AM_RETAINED_PARTIAL selected='+only+' full_inventory=NOT_RUN', flush=True)
        return
    for definition in definitions.NOT_EXPRESSED:
        print(definition['name']+' NOT_EXPRESSED: '+definition['reason'], flush=True)
    print('AM_RETAINED ids=91 alternatives='+str(len(names))+' semantic_kills='+str(killed)+
          ' not_expressed='+str(len(definitions.NOT_EXPRESSED))+' survived=0 invalid=0 '+
          'stored_rebuild_resume_replay_query=PASS elapsed_seconds='+str(round(time.monotonic()-started, 3))+
          ' load_start='+str(load)+' load_end='+str(os.getloadavg()), flush=True)
