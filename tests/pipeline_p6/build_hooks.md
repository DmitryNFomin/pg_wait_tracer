# P7 hooks qualified at P1/P4/P6 level

The production delta is the four-file diff from `1df07957` to `db761cdf`:
124 insertions and 18 deletions. The existing U1 rebuild markers are retained.
The header and normalizer match `db761cdf` exactly; the lifetime and sorter
comparison below consists of the U1 instrumentation only.

## Tests

`tests/pipeline_build_hooks.py` builds private source copies outside the checkout.
The P1 and P4 product manifests and P6 default suite run the clean regressions.
The extra named mutation controls run with `--unit 1`, `--unit 4`, or `--unit 6`.
Their successful builds, reached markers and exact assertion names are required
for a kill; crashes, sanitizer diagnostics, unrelated assertions and surviving
mutants fail qualification. Existing mutation inventories and mode totals retain
their original meaning.

| Unit | Reporter cases | Injection |
| --- | --- | --- |
| P1 | `P1.mkstemp`, `P1.write`, `P1.read`, `P1.lseek`, `P1.close`, `P1.unlink`, plus the large-offset helper's second `P1.lseek` call | Existing `pgwt_sort_test_*` functions |
| P4 | `P4.mkstemp`, `P4.pwrite`, `P4.pread`, `P4.ftruncate`, `P4.close`, `P4.unlink` | Existing `pgwt_normalize_test_*` functions |
| P6 | `P6.mkstemp`, `P6.fdopen`, `P6.fclose`, `P6.remove`, `P6.fseeko`, `P6.fwrite`, `P6.fopen`, `P6.fread` | One-shot libc wrappers in `build_hooks_disk.c` |

Every named site is exercised with a reporter (one callback with the exact name
and errno) and without a scope (the original IO result and zero callbacks).
P1/P4 inject `EIO`; P6 injects `ENOSPC`. Nested scope tests check the saved owner
and callback and both restoration steps. The normal P6 `PGWT_LIFE_IO` hooks return
before libc; they cannot reach these errno reporters, hence the additional libc
wrappers. Those wrappers consume close failures and retry remove failures through
the original cleanup code, so tests also verify resource cleanup.

Unreached P7 reporter sites: none among the calls in the four-file delta.
Existing unnamed IO refusals (such as zero progress and P6 `setvbuf`) have no
reporter call in that delta and are outside the reporter-site assertion.

P1/P4 paired close+unlink injections execute both failures and verify reporter
order and the production `-3`. Since both production errors are `-3`, a second
test build changes only `build_disk_error`'s close/unlink returns to `-31`/`-32`.
This makes last-error-wins observable without changing any cleanup branch or
production file. The last-error-wins mutants must return the wrong tagged value.

P6 reaches the flush overflow check with a private `life_file` fixture:
`dirty=true`, `page=UINT64_MAX`, `valid=1`. It must return `-4` before touching a
file handle or buffer; the clean-page control succeeds. This does not claim that
a public caller can materialize a file at that offset.

Record-width tests use the private types' `sizeof`: P6's raw record plus ordinal,
and P4's four record tapes, catalog, 32 text bytes, and two decorated sort tapes
including 16-byte worst-case one-record headers. Width mutants subtract one byte.

The observation tests build an initial lifetime and then append into a real COW
generation. In each, a full observation page and concatenated three-item pages
must equal canonical full replay, including every field, note and source sequence
copied during the callback. Each callback checks strict ascending IDs and the
exclusive lower bound. Zero-limit probes check `more` without emitting;
`UINT64_MAX` yields an empty page. Early/late sink errors, all invalid pointer
arguments and a checked-call close failure verify `{false,0}`/`false` outputs.
The error-page mutant removes public rollback on descriptor-release failure;
changing only the inner sink error would be masked by that public rollback.

Existing mutant patch literals changed: none. The new controls use their own
unique anchors. The existing P1/P2/P3 `--all` runs retain their frozen inventories.

## Production comparison

Before the dispatch wrapper commits, `HEAD` is still `cd7bd736`; thus the literal
`git diff db761cdf HEAD -- src/core/pure_accounting.h src/core/pure_life.c src/core/pure_normalize.c src/core/pure_sort.c`
shows the pre-task HEAD (P7 additions reversed, together with U1 markers).
The reviewable post-task comparison is the same command with `HEAD` omitted:

```diff
diff --git a/src/core/pure_life.c b/src/core/pure_life.c
index 02bdaee6..cba5015d 100644
--- a/src/core/pure_life.c
+++ b/src/core/pure_life.c
@@ -72,6 +72,12 @@ static int build_disk_error(const char *operation,int error)
     return -3;
 }
 
+#ifndef PGWT_REBUILD_PHASE
+#define PGWT_REBUILD_PHASE(name, detail, begin) ((void)0)
+#endif
+#ifndef PGWT_REBUILD_SORT
+#define PGWT_REBUILD_SORT(name, count, width, runs, passes) ((void)0)
+#endif
 #ifndef PGWT_LIFE_WORK
 #define PGWT_LIFE_WORK(kind, n) ((void)0)
 #endif
@@ -1006,6 +1012,7 @@ static void index_sift(life_index *v, size_t root, size_t n)
 }
 static void index_sort(life_index *v, size_t n)
 {
+    PGWT_REBUILD_SORT("life.index", n, sizeof(*v), n ? 1 : 0, 0);
     if (n < 2) return;
     bool ordered = true;
     for (size_t i = 1; i < n; ++i) {
@@ -1043,6 +1050,7 @@ static uint64_t index_maxima(life_index *v, size_t begin, size_t end)
  * Resume will replace changed ranges rather than retain these build arrays. */
 static int tape_build_indexes(life_tape *t)
 {
+    PGWT_REBUILD_PHASE("tape_build_indexes", t->waits != NULL, 1);
     for (unsigned tag = PGWT_A_OBSERVATION; tag <= PGWT_A_COUNT; ++tag) {
         PGWT_LIFE_WORK(L_CONTROL, 1);
         uint64_t count = t->manifest.counts[tag];
@@ -1169,6 +1177,7 @@ static int tape_build_indexes(life_tape *t)
         t->data.memory.release(t->data.memory.ctx, v, (size_t)count * sizeof(*v));
         if (rc) return rc;
     }
+    PGWT_REBUILD_PHASE("tape_build_indexes", t->waits != NULL, 0);
     return 0;
 }
 static int tape_sources(void *ctx, uint64_t index, uint32_t *out, size_t capacity, size_t *got)
@@ -1837,6 +1846,7 @@ static int raw_ordinal_index(pgwt_waits_machine *m)
     if (!m->raw_count) return 0;
     if (m->raw_count > SIZE_MAX / sizeof(life_raw)) return -4;
     size_t n = (size_t)m->raw_count;
+    PGWT_REBUILD_SORT("life.raw_ordinal", n, sizeof(life_raw), n ? 1 : 0, 0);
     life_raw *v = NULL;
     LTRY(lalloc(m->config.memory, n * sizeof(*v), (void **)&v));
     int rc = file_seek(&m->raw, sizeof(life_raw_manifest));
@@ -2098,10 +2108,14 @@ int pgwt_waits_machine_rebuild(const pgwt_life_config *c, const pgwt_waits_input
     pgwt_waits_cursor cursor = {m, raw_rewind, raw_next};
     pgwt_waits_sink sink = {m, waits_emit};
     pgwt_waits_result result;
+    PGWT_REBUILD_PHASE("W_evaluate", 0, 1);
     if (!rc) rc = pgwt_waits_evaluate_retained(&m->input, &cursor, &m->config.memory, &sink, &result, &m->store_zero);
+    PGWT_REBUILD_PHASE("W_evaluate", 0, 0);
     if (!rc && (result.verdict != in->upstream || result.source_token != in->source_token)) rc = -4;
     if (!rc) rc = tape_seal(&m->observations);
+    PGWT_REBUILD_PHASE("raw_ordinal_index", 0, 1);
     if (!rc) rc = raw_ordinal_index(m);
+    PGWT_REBUILD_PHASE("raw_ordinal_index", 0, 0);
     if (!rc) m->observation_count = m->observations.manifest.counts[PGWT_A_OBSERVATION];
     if (!rc && !m->first_store_seen) rc = rebuild_read_group(m, &m->latest_read);
     if (!rc && !m->first_store_seen) rc = rebuild_read_group(m, &m->previous_read);
@@ -3575,6 +3589,7 @@ static void cow_sift(cow_node *v, size_t root, size_t count)
 }
 static void cow_sort(cow_node *v, size_t count)
 {
+    PGWT_REBUILD_SORT("life.cow", count, sizeof(*v), count ? 1 : 0, 0);
     bool ordered = true;
     for (size_t i = 1; i < count; ++i) {
         PGWT_LIFE_WORK(L_CONTROL, 1);
@@ -3660,7 +3675,11 @@ static int cow_build(life_tape *t)
         PGWT_LIFE_WORK(L_CONTROL, 1);
         unsigned tag = cow_tag(tree);
         uint64_t count = t->manifest.counts[tag];
-        if (!count) continue;
+        PGWT_REBUILD_PHASE("cow_build", tree, 1);
+        if (!count) {
+            PGWT_REBUILD_PHASE("cow_build", tree, 0);
+            continue;
+        }
         if (count > SIZE_MAX / sizeof(cow_node)) return -4;
         cow_node *nodes = NULL;
         LTRY(lalloc(t->data.memory, (size_t)count * sizeof(*nodes), (void **)&nodes));
@@ -3697,6 +3716,7 @@ static int cow_build(life_tape *t)
             if (!rc) rc = file_write(&t->cow, nodes, (size_t)count * sizeof(*nodes));
         }
         t->data.memory.release(t->data.memory.ctx, nodes, (size_t)count * sizeof(*nodes));
+        PGWT_REBUILD_PHASE("cow_build", tree, 0);
         if (rc) return rc;
     }
     return file_flush(&t->cow);
diff --git a/src/core/pure_sort.c b/src/core/pure_sort.c
index a9efbcad..96a79ba7 100644
--- a/src/core/pure_sort.c
+++ b/src/core/pure_sort.c
@@ -12,6 +12,9 @@
 #include <sys/types.h>
 #include <unistd.h>
 
+#ifndef PGWT_REBUILD_SORT_EVENT
+#define PGWT_REBUILD_SORT_EVENT(event, sorter, count, width) ((void)0)
+#endif
 /* No stdio, qsort, mappings or per-run allocations. A tape is a disk manifest:
  * [uint64 count, count * (uint64 ordinal, width payload bytes)] repeated.
  * Two tapes alternate; at most fan_in cursors/heads are resident. Host-endian
@@ -233,6 +236,7 @@ static int spill(pgwt_sort *s)
     if ((rc = write_full(s->fd[s->current], &count, sizeof(count)))) return rc;
     if ((rc = write_full(s->fd[s->current], s->buffer, s->count*s->stride))) return rc;
     ++s->runs;
+    PGWT_REBUILD_SORT_EVENT(1, s, s->count, s->config.width);
     s->count = 0;
     return 0;
 }
@@ -330,6 +334,7 @@ static int merge_pass(pgwt_sort *s)
     if ((rc = discard_tape(s, s->current))) return rc;
     s->current = destination;
     s->runs = new_runs;
+    PGWT_REBUILD_SORT_EVENT(2, s, s->runs, s->config.width);
     return 0;
 }
 int pgwt_sort_open(const pgwt_sort_config *c, pgwt_sort **out)
@@ -374,6 +379,7 @@ int pgwt_sort_open(const pgwt_sort_config *c, pgwt_sort **out)
     s->heads = (unsigned char *)(s->path[1]+paths);
     s->temporary = s->heads+heads;
     *out = s;
+    PGWT_REBUILD_SORT_EVENT(0, s, 0, s->config.width);
     return 0;
 }
 int pgwt_sort_push(pgwt_sort *s, const void *record)
@@ -400,6 +406,7 @@ int pgwt_sort_finish(pgwt_sort *s)
         while (s->runs > 1) if ((rc = merge_pass(s))) return fail(s, rc);
     } else sort_buffer(s);
     s->finished = true;
+    PGWT_REBUILD_SORT_EVENT(3, s, s->output_count, s->config.width);
     s->position = 0;
     s->output_position = 0;
     if (s->runs) s->count = 0;
```

The differences are the pre-existing `PGWT_REBUILD_PHASE`, `PGWT_REBUILD_SORT`,
and `PGWT_REBUILD_SORT_EVENT` definitions/calls. The COW empty-tree `continue`
retains its paired phase-end event. These changes belong to U1 and are required
by its memory gate; the P7 additions themselves retain their original bytes.

## Commands and results

Each command is serialized through `scripts/check-lock.sh`, with
`/Users/dmitryfomin/.pyenv/versions/3.11.7/bin` first on `PATH` and that exact
`python3 -B` executable. Both the default CFLAGS and
`-fsanitize=address,undefined -fno-omit-frame-pointer` configurations are run.
The product memory gate is expected to return 1 (RED); its controls must pass.

### New mutant qualification

#### default

```console
scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/pipeline_build_hooks.py --unit 1
BUILD_HOOKS P1 PASS
BUILD_HOOKS KILLED drop-P1.write assertion=P1.write-report reached=1
BUILD_HOOKS KILLED swap-P1.write assertion=P1.write-report reached=1
BUILD_HOOKS KILLED drop-P1.read assertion=P1.read-report reached=1
BUILD_HOOKS KILLED swap-P1.read assertion=P1.read-report reached=1
BUILD_HOOKS KILLED drop-P1.lseek assertion=P1.lseek-report reached=1
BUILD_HOOKS KILLED swap-P1.lseek assertion=P1.lseek-report reached=1
BUILD_HOOKS KILLED drop-P1.mkstemp assertion=P1.mkstemp-report reached=1
BUILD_HOOKS KILLED swap-P1.mkstemp assertion=P1.mkstemp-report reached=1
BUILD_HOOKS KILLED drop-P1.close assertion=P1.close-report reached=1
BUILD_HOOKS KILLED swap-P1.close assertion=P1.close-report reached=1
BUILD_HOOKS KILLED drop-P1.unlink assertion=P1.unlink-report reached=1
BUILD_HOOKS KILLED swap-P1.unlink assertion=P1.unlink-report reached=1
BUILD_HOOKS KILLED drop-P1.lseek-offset assertion=P1.offset-lseek-report reached=1
BUILD_HOOKS KILLED swap-P1.lseek-offset assertion=P1.offset-lseek-report reached=1
BUILD_HOOKS KILLED scope-owner-P1 assertion=scope-nested reached=1
BUILD_HOOKS KILLED scope-reporter-P1 assertion=scope-nested reached=1
BUILD_HOOKS KILLED last-error-wins-P1 assertion=P1.first-error-wins reached=1
BUILD_HOOKS P1 mutants=17/17 PASS
scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/pipeline_build_hooks.py --unit 4
BUILD_HOOKS P4 PASS
BUILD_HOOKS KILLED drop-P4.pwrite assertion=P4.pwrite-report reached=1
BUILD_HOOKS KILLED swap-P4.pwrite assertion=P4.pwrite-report reached=1
BUILD_HOOKS KILLED swap-P4.pread assertion=P4.pread-report reached=1
BUILD_HOOKS KILLED drop-P4.ftruncate assertion=P4.ftruncate-report reached=1
BUILD_HOOKS KILLED swap-P4.ftruncate assertion=P4.ftruncate-report reached=1
BUILD_HOOKS KILLED drop-P4.mkstemp assertion=P4.mkstemp-report reached=1
BUILD_HOOKS KILLED swap-P4.mkstemp assertion=P4.mkstemp-report reached=1
BUILD_HOOKS KILLED drop-P4.close assertion=P4.close-report reached=1
BUILD_HOOKS KILLED swap-P4.close assertion=P4.close-report reached=1
BUILD_HOOKS KILLED drop-P4.unlink assertion=P4.unlink-report reached=1
BUILD_HOOKS KILLED swap-P4.unlink assertion=P4.unlink-report reached=1
BUILD_HOOKS KILLED scope-owner-P4 assertion=scope-nested reached=1
BUILD_HOOKS KILLED scope-reporter-P4 assertion=scope-nested reached=1
BUILD_HOOKS KILLED last-error-wins-P4 assertion=P4.first-error-wins reached=1
BUILD_HOOKS KILLED record-bytes-P4 assertion=P4.record-bytes reached=1
BUILD_HOOKS P4 mutants=15/15 PASS
scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/pipeline_build_hooks.py --unit 6
BUILD_HOOKS P6 PASS initial_and_COW_pages=equal_full_replay
BUILD_HOOKS KILLED drop-P6.mkstemp assertion=P6.mkstemp-report reached=1
BUILD_HOOKS KILLED swap-P6.mkstemp assertion=P6.mkstemp-report reached=1
BUILD_HOOKS KILLED drop-P6.fdopen assertion=P6.fdopen-report reached=1
BUILD_HOOKS KILLED swap-P6.fdopen assertion=P6.fdopen-report reached=1
BUILD_HOOKS KILLED drop-P6.fclose assertion=P6.fclose-report reached=1
BUILD_HOOKS KILLED swap-P6.fclose assertion=P6.fclose-report reached=1
BUILD_HOOKS KILLED drop-P6.remove assertion=P6.remove-report reached=1
BUILD_HOOKS KILLED swap-P6.remove assertion=P6.remove-report reached=1
BUILD_HOOKS KILLED drop-P6.fseeko assertion=P6.fseeko-report reached=1
BUILD_HOOKS KILLED swap-P6.fseeko assertion=P6.fseeko-report reached=1
BUILD_HOOKS KILLED drop-P6.fwrite assertion=P6.fwrite-report reached=1
BUILD_HOOKS KILLED swap-P6.fwrite assertion=P6.fwrite-report reached=1
BUILD_HOOKS KILLED drop-P6.fopen assertion=P6.fopen-report reached=1
BUILD_HOOKS KILLED swap-P6.fopen assertion=P6.fopen-report reached=1
BUILD_HOOKS KILLED drop-P6.fread assertion=P6.fread-report reached=1
BUILD_HOOKS KILLED swap-P6.fread assertion=P6.fread-report reached=1
BUILD_HOOKS KILLED scope-owner-P6 assertion=scope-nested reached=1
BUILD_HOOKS KILLED scope-reporter-P6 assertion=scope-nested reached=1
BUILD_HOOKS KILLED flush-overflow-P6 assertion=P6.flush-overflow reached=1
BUILD_HOOKS KILLED record-bytes-P6 assertion=P6.record-bytes reached=1
BUILD_HOOKS KILLED inclusive-lower-bound-P6 assertion=P6.page-exclusive reached=1
BUILD_HOOKS KILLED error-page-commit-P6 assertion=P6.page-release-error-reset reached=1
BUILD_HOOKS P6 mutants=22/22 PASS
```

#### sanitizer

```console
scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/pipeline_build_hooks.py --unit 1
BUILD_HOOKS P1 PASS
BUILD_HOOKS KILLED drop-P1.write assertion=P1.write-report reached=1
BUILD_HOOKS KILLED swap-P1.write assertion=P1.write-report reached=1
BUILD_HOOKS KILLED drop-P1.read assertion=P1.read-report reached=1
BUILD_HOOKS KILLED swap-P1.read assertion=P1.read-report reached=1
BUILD_HOOKS KILLED drop-P1.lseek assertion=P1.lseek-report reached=1
BUILD_HOOKS KILLED swap-P1.lseek assertion=P1.lseek-report reached=1
BUILD_HOOKS KILLED drop-P1.mkstemp assertion=P1.mkstemp-report reached=1
BUILD_HOOKS KILLED swap-P1.mkstemp assertion=P1.mkstemp-report reached=1
BUILD_HOOKS KILLED drop-P1.close assertion=P1.close-report reached=1
BUILD_HOOKS KILLED swap-P1.close assertion=P1.close-report reached=1
BUILD_HOOKS KILLED drop-P1.unlink assertion=P1.unlink-report reached=1
BUILD_HOOKS KILLED swap-P1.unlink assertion=P1.unlink-report reached=1
BUILD_HOOKS KILLED drop-P1.lseek-offset assertion=P1.offset-lseek-report reached=1
BUILD_HOOKS KILLED swap-P1.lseek-offset assertion=P1.offset-lseek-report reached=1
BUILD_HOOKS KILLED scope-owner-P1 assertion=scope-nested reached=1
BUILD_HOOKS KILLED scope-reporter-P1 assertion=scope-nested reached=1
BUILD_HOOKS KILLED last-error-wins-P1 assertion=P1.first-error-wins reached=1
BUILD_HOOKS P1 mutants=17/17 PASS
scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/pipeline_build_hooks.py --unit 4
BUILD_HOOKS P4 PASS
BUILD_HOOKS KILLED drop-P4.pwrite assertion=P4.pwrite-report reached=1
BUILD_HOOKS KILLED swap-P4.pwrite assertion=P4.pwrite-report reached=1
BUILD_HOOKS KILLED swap-P4.pread assertion=P4.pread-report reached=1
BUILD_HOOKS KILLED drop-P4.ftruncate assertion=P4.ftruncate-report reached=1
BUILD_HOOKS KILLED swap-P4.ftruncate assertion=P4.ftruncate-report reached=1
BUILD_HOOKS KILLED drop-P4.mkstemp assertion=P4.mkstemp-report reached=1
BUILD_HOOKS KILLED swap-P4.mkstemp assertion=P4.mkstemp-report reached=1
BUILD_HOOKS KILLED drop-P4.close assertion=P4.close-report reached=1
BUILD_HOOKS KILLED swap-P4.close assertion=P4.close-report reached=1
BUILD_HOOKS KILLED drop-P4.unlink assertion=P4.unlink-report reached=1
BUILD_HOOKS KILLED swap-P4.unlink assertion=P4.unlink-report reached=1
BUILD_HOOKS KILLED scope-owner-P4 assertion=scope-nested reached=1
BUILD_HOOKS KILLED scope-reporter-P4 assertion=scope-nested reached=1
BUILD_HOOKS KILLED last-error-wins-P4 assertion=P4.first-error-wins reached=1
BUILD_HOOKS KILLED record-bytes-P4 assertion=P4.record-bytes reached=1
BUILD_HOOKS P4 mutants=15/15 PASS
scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/pipeline_build_hooks.py --unit 6
BUILD_HOOKS P6 PASS initial_and_COW_pages=equal_full_replay
BUILD_HOOKS KILLED drop-P6.mkstemp assertion=P6.mkstemp-report reached=1
BUILD_HOOKS KILLED swap-P6.mkstemp assertion=P6.mkstemp-report reached=1
BUILD_HOOKS KILLED drop-P6.fdopen assertion=P6.fdopen-report reached=1
BUILD_HOOKS KILLED swap-P6.fdopen assertion=P6.fdopen-report reached=1
BUILD_HOOKS KILLED drop-P6.fclose assertion=P6.fclose-report reached=1
BUILD_HOOKS KILLED swap-P6.fclose assertion=P6.fclose-report reached=1
BUILD_HOOKS KILLED drop-P6.remove assertion=P6.remove-report reached=1
BUILD_HOOKS KILLED swap-P6.remove assertion=P6.remove-report reached=1
BUILD_HOOKS KILLED drop-P6.fseeko assertion=P6.fseeko-report reached=1
BUILD_HOOKS KILLED swap-P6.fseeko assertion=P6.fseeko-report reached=1
BUILD_HOOKS KILLED drop-P6.fwrite assertion=P6.fwrite-report reached=1
BUILD_HOOKS KILLED swap-P6.fwrite assertion=P6.fwrite-report reached=1
BUILD_HOOKS KILLED drop-P6.fopen assertion=P6.fopen-report reached=1
BUILD_HOOKS KILLED swap-P6.fopen assertion=P6.fopen-report reached=1
BUILD_HOOKS KILLED drop-P6.fread assertion=P6.fread-report reached=1
BUILD_HOOKS KILLED swap-P6.fread assertion=P6.fread-report reached=1
BUILD_HOOKS KILLED scope-owner-P6 assertion=scope-nested reached=1
BUILD_HOOKS KILLED scope-reporter-P6 assertion=scope-nested reached=1
BUILD_HOOKS KILLED flush-overflow-P6 assertion=P6.flush-overflow reached=1
BUILD_HOOKS KILLED record-bytes-P6 assertion=P6.record-bytes reached=1
BUILD_HOOKS KILLED inclusive-lower-bound-P6 assertion=P6.page-exclusive reached=1
BUILD_HOOKS KILLED error-page-commit-P6 assertion=P6.page-release-error-reset reached=1
BUILD_HOOKS P6 mutants=22/22 PASS
```

The P4 transfer reporter is shared by pread/pwrite: its dropped-call mutant
uses the write witness, and separate swapped-name mutants hit both arms.

A read-only source comparison used `git merge-file -p <working-file> <HEAD-file> <1df07957-file>`
in temporary files to subtract U1. Each result was byte-equal to
`git show db761cdf:<path>` for all four product files.

Read-only AST inspection compared existing string constants (at least 12
characters) that matched exactly once in the old four files against the
current files. Paths: `tests/test_pipeline_p*.py` and
`tests/pipeline_p{1,2,3,4,6}/*.py`.

```text
EXISTING_UNIQUE_LITERAL_SCAN checked=492 changed=0
```

### Required suite final lines

#### default: p1

```console
PATH=/Users/dmitryfomin/.pyenv/versions/3.11.7/bin:$PATH CFLAGS='' scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/test_pipeline_p1.py --all
SELF_TEST control=unreachable exit=2 expected=2 PASS
SELF_TEST PASS
ELAPSED seconds=38.304 load_average=(3.38037109375, 3.72021484375, 3.74267578125)
MODE=all MUTANTS=14/14 SELF_TEST=PASS
exit=0
```

#### default: p2

```console
PATH=/Users/dmitryfomin/.pyenv/versions/3.11.7/bin:$PATH CFLAGS='' scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/test_pipeline_p2.py --all
SELF_TEST PASS
IDENTITY nonmutation=PASS refusal_nonleakage=PASS
ELAPSED seconds=92.518 load_average=4.38
MODE=all MUTANTS=143/143 SELF_TEST=PASS
exit=0
```

#### default: p3

```console
PATH=/Users/dmitryfomin/.pyenv/versions/3.11.7/bin:$PATH CFLAGS='' scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/test_pipeline_p3.py --all
CONTROL join-reset exit=1 PASS
SELF_TEST PASS
WALL_CLOCK seconds=108.787 load_average=3.95 4.01 3.87
MODE=all MUTANTS=180/180 SELF_TEST=PASS
exit=0
```

#### default: p4

```console
PATH=/Users/dmitryfomin/.pyenv/versions/3.11.7/bin:$PATH CFLAGS='' scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/test_pipeline_p4.py
PRODUCT_STAGES differential,loaded-blocks,round2-coverage,protocol,prefixes,checkpoint-prefixes,coverage,priorities,text-exit,resources,build-hooks,witnesses,scales PASS
WALL_CLOCK seconds=30.311 load_average=4.130371
LOAD_AVERAGE end=4.130371
MODE=unit MUTANTS=NOT_RUN SELF_TEST=NOT_RUN
exit=0
```

#### default: p6

```console
PATH=/Users/dmitryfomin/.pyenv/versions/3.11.7/bin:$PATH CFLAGS='' scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/test_pipeline_p6.py
LIFE_REBUILD histories=4096 differences=0 hash=84f22e4b318b51e9c7d17f03c853a0c78ac625ae98a7e2e3485fdc42d72b8286
OLD_NEW union=STEP1 NOT_RUN mode=default (run --step1 for the git-history baseline)
RANGE_EQUIVALENCE anchors_and_generated=PASS
TIMING elapsed_seconds=124.446 load_start=(4.13037109375, 4.05419921875, 3.89404296875) load_end=(8.0263671875, 5.4443359375, 4.45654296875)
exit=0
```

#### default: p6self

```console
PATH=/Users/dmitryfomin/.pyenv/versions/3.11.7/bin:$PATH CFLAGS='' scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/test_pipeline_p6.py --self-test
REMOVE_CLEANUP PASS scenario=3 mode=persistent prior=remove_hook rc=-5 wanted=-5 calls=2 failures=2 residual=1 used=0
REMOVE_CLEANUP PASS scenario=4 mode=transient prior=write rc=-5 wanted=-5 calls=2 failures=1 residual=0 used=0
SELF_TEST PASS scope=production_counter_decisions_typed_comparator_and_migration_inventory
TIMING elapsed_seconds=3.852 load_start=(8.0263671875, 5.4443359375, 4.45654296875) load_end=(7.78369140625, 5.4365234375, 4.45947265625)
exit=0
```

#### default: memory

```console
PATH=/Users/dmitryfomin/.pyenv/versions/3.11.7/bin:$PATH CFLAGS='' scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/pipeline_p6/rebuild_memory.py --gate --controls
REBUILD_MEMORY_CONTROLS PASS temporary=released_before_return libc_families=4
REBUILD_FLAT RED scope=product peak_delta_100k=74357561 peak_delta_1M=573479737 largest_request_100k=24000120 largest_request_1M=240000120 libc_100k=0 libc_1M=0
exit=1
```

#### sanitizer: p1

```console
PATH=/Users/dmitryfomin/.pyenv/versions/3.11.7/bin:$PATH CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/test_pipeline_p1.py --all
SELF_TEST control=unreachable exit=2 expected=2 PASS
SELF_TEST PASS
ELAPSED seconds=57.015 load_average=(6.5712890625, 5.40478515625, 4.63427734375)
MODE=all MUTANTS=14/14 SELF_TEST=PASS
exit=0
```

#### sanitizer: p2

```console
PATH=/Users/dmitryfomin/.pyenv/versions/3.11.7/bin:$PATH CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/test_pipeline_p2.py --all
SELF_TEST PASS
IDENTITY nonmutation=PASS refusal_nonleakage=PASS
ELAPSED seconds=116.326 load_average=6.77
MODE=all MUTANTS=143/143 SELF_TEST=PASS
exit=0
```

#### sanitizer: p3

```console
PATH=/Users/dmitryfomin/.pyenv/versions/3.11.7/bin:$PATH CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/test_pipeline_p3.py --all
CONTROL join-reset exit=1 PASS
SELF_TEST PASS
WALL_CLOCK seconds=226.447 load_average=5.03 5.44 4.94
MODE=all MUTANTS=180/180 SELF_TEST=PASS
exit=0
```

#### sanitizer: p4

```console
PATH=/Users/dmitryfomin/.pyenv/versions/3.11.7/bin:$PATH CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/test_pipeline_p4.py
PRODUCT_STAGES differential,loaded-blocks,round2-coverage,protocol,prefixes,checkpoint-prefixes,coverage,priorities,text-exit,resources,build-hooks,witnesses,scales PASS
WALL_CLOCK seconds=77.638 load_average=5.429688
LOAD_AVERAGE end=5.429688
MODE=unit MUTANTS=NOT_RUN SELF_TEST=NOT_RUN
exit=0
```

#### sanitizer: p6

```console
PATH=/Users/dmitryfomin/.pyenv/versions/3.11.7/bin:$PATH CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/test_pipeline_p6.py
LIFE_REBUILD histories=4096 differences=0 hash=84f22e4b318b51e9c7d17f03c853a0c78ac625ae98a7e2e3485fdc42d72b8286
OLD_NEW union=STEP1 NOT_RUN mode=default (run --step1 for the git-history baseline)
RANGE_EQUIVALENCE anchors_and_generated=PASS
TIMING elapsed_seconds=170.837 load_start=(5.4296875, 5.45654296875, 4.9853515625) load_end=(10.97998046875, 8.29931640625, 6.2744140625)
exit=0
```

#### sanitizer: p6self

```console
PATH=/Users/dmitryfomin/.pyenv/versions/3.11.7/bin:$PATH CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/test_pipeline_p6.py --self-test
REMOVE_CLEANUP PASS scenario=3 mode=persistent prior=remove_hook rc=-5 wanted=-5 calls=2 failures=2 residual=1 used=0
REMOVE_CLEANUP PASS scenario=4 mode=transient prior=write rc=-5 wanted=-5 calls=2 failures=1 residual=0 used=0
SELF_TEST PASS scope=production_counter_decisions_typed_comparator_and_migration_inventory
TIMING elapsed_seconds=7.654 load_start=(10.97998046875, 8.29931640625, 6.2744140625) load_end=(10.2333984375, 8.2236328125, 6.2705078125)
exit=0
```

#### sanitizer: memory

```console
PATH=/Users/dmitryfomin/.pyenv/versions/3.11.7/bin:$PATH CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B tests/pipeline_p6/rebuild_memory.py --gate --controls
REBUILD_MEMORY_CONTROLS PASS temporary=released_before_return libc_families=4
REBUILD_FLAT RED scope=product peak_delta_100k=74357561 peak_delta_1M=573479737 largest_request_100k=24000120 largest_request_1M=240000120 libc_100k=0 libc_1M=0
exit=1
```

Both memory product lines are byte-identical to U1’s recorded product line
in `P6-r2u1-evidence/measure-final.log` (the owner’s implementation evidence):

```text
REBUILD_FLAT RED scope=product peak_delta_100k=74357561 peak_delta_1M=573479737 largest_request_100k=24000120 largest_request_1M=240000120 libc_100k=0 libc_1M=0
```

### Registration and scope

```console
PATH=/Users/dmitryfomin/.pyenv/versions/3.11.7/bin:$PATH scripts/check-lock.sh scripts/check-test-registration.sh
OK: test-registration guard (base cd7bd736e4bd90f8b332fe00d2ab06f012b413a0) — append-only invariant holds
PATH=/Users/dmitryfomin/.pyenv/versions/3.11.7/bin:$PATH scripts/check-lock.sh scripts/check-runner-registration.sh
OK: runner-registration guard -- every tests/ci_smoke.sh invocation (5) is also invoked by tests/run_all.sh (254 invocations total, including tests/unit_tests.list entries); every candidate test file on disk (234 scanned: tests/test_*.{py,sh} plus tests/web_unit/*.test.mjs) is invoked by a runner or covered by a glob; or is a documented exemption (2 listed, 2 currently invoke no runner).
PATH=/Users/dmitryfomin/.pyenv/versions/3.11.7/bin:$PATH scripts/check-lock.sh git diff --check
exit=0
```

Cost at evidence collection: one implementation round; 34.3 minutes
since the wrapper’s checked brief timestamp; gate-box hours 0. Tokens: UNVERIFIED.

### Report audit limitation

```console
scripts/lead/audit-report.sh /tmp/p7hooks-final-report.txt
AUDIT INCONCLUSIVE (auditor exit 1)
WARNING: proceeding, even though we could not create PATH aliases: Operation not permitted (os error 1)
Reading additional input from stdin...
Error: failed to initialize in-process app-server client: Operation not permitted (os error 1)
```

The required auditor did not initialize, so it did not produce SEND.
The command outputs above are the direct qualification evidence.
