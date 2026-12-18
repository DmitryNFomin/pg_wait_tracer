# P6 rebuild memory seam

This standalone runner is opt-in. It is not selected by P6 `--all`, the default
suite, check step 31, `run_all.sh`, or `unit_tests.list`.

```sh
scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B \
  tests/pipeline_p6/rebuild_memory.py --gate
scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B \
  tests/pipeline_p6/rebuild_memory_runtime_test.py
CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' \
  scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B \
  tests/pipeline_p6/rebuild_memory_runtime_test.py
scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B \
  tests/pipeline_p6/rebuild_memory.py --controls --reach --object-identity
scripts/check-lock.sh /Users/dmitryfomin/.pyenv/versions/3.11.7/bin/python3 -B \
  tests/pipeline_p6/rebuild_memory.py --measure --short-recordings \
  /Users/dmitryfomin/pgwt-cache/long-recording-20261202/a1
```

`--gate` returns 0 only when both the rebuild peak delta and largest allocation
request are exactly equal at 100,000 and 1,000,000 records, and both rebuilds
make zero direct libc allocation calls from product translation units. It
returns 1 for RED, including the current capped rebuild at baseline `1df07957`.
An execution, build, phase-tracking or input-identity failure returns 2 rather
than satisfying a RED control. The synthetic cursor creates one disjoint call
at a time: one PID, five catalog rows and at most one active support at either
scale. Both scales reuse the same scratch-directory path and configuration.

`--controls` measures a flat rebuild double with a 4,096-byte workspace. Its
1-byte-per-record control allocates through the same accountant and releases
the temporary before return; the runner checks the returned charge is the
entry charge. The baseline must be GREEN and the temporary control RED.
Separate executing controls exercise all four libc shims; isolated assertion
controls check that each equality clause can independently reject a mismatch.

The caller's shared accountant observes every requested capacity before
admission and every successful charge before the allocation is returned. The
outer interval is exactly one public `pgwt_life_rebuild` call, including its
entry/exit file-page work. Per-phase records cover W evaluation, raw ordinal
indexing, A preparation before the sweep, A sweep, A tail/cleanup, tape index
construction, and every COW tree (including empty trees). A phase's
`peak_delta` is `max(used during phase) - used at phase entry`;
`peak_above_rebuild_entry` uses the public rebuild's entry charge instead.
The CSV includes both bases and a phase invocation ID. Peaks of successive
phases must not be added. Tape-index detail 0 denotes W, 1 denotes A; COW detail
is the existing tree number, with tags 0–9 and the support/mask/count secondary
trees 10–12. A failed operation invalidates the phase table.

The product-only include shims count direct `malloc`, `calloc`, `realloc`, and
`posix_memalign` calls. They exclude the caller's accountant, test transport,
observation metadata, and allocations internal to libc's FILE implementation.
The accountant charges requested capacities, matching the existing replay
accountant; this is charged memory, not RSS or allocator usable size. The
observer uses fixed-capacity metadata and fails on overflow.

`build(work, *, product_tus=DEFAULT_PRODUCT_TUS, driver=None, extra_flags=())`
wraps every supplied product source with marker hooks and allocation/disk
interposition. The defaults retain the six original core translation units and
the original driver. Driver, runtime and probe allocations remain outside the
product libc counter. Additional flags follow `CFLAGS`.

Scratch high-water values are exact sums of live **logical file lengths**:
the existing normalizer/sorter syscall seams and test-only session fwrite/remove
shims observe every successful extension, truncation and unlink. They are not
filesystem block usage or OS-cache size. Each rebuild reports its entry total,
peak total, delta above entry, and both peak/record and delta/record ratios.
Thus the total includes already-owned normalizer/seed files. Directory stats
check the observer at call boundaries; every cell must close with zero charges,
zero scratch bytes and an empty scratch directory.

The current rebuild's heapsort markers report one resident run for nonempty
input and zero merge passes. Repeated identical resident sort cells retain an
invocation count. `--reach` also validates and prints actual external rebuild
sorts when present, separately from normalizer sorts. It streams the same
4,096-call source at 8 MiB/fan-in 16 and 4 KiB/fan-in 2. Every nontrivial tiny
normalizer sort must reach runs > 1 and passes > 1. The capped product currently
uses the external sorter only before the rebuild.

Every rebuild summary, phase and resident sort carries `rebuild_id`; zero is
reserved for external sorts opened outside measurement. Each external open
emits `EXTERNAL_SORT_BEGIN` with a separate process-wide invocation `id`, its
opening rebuild and phase, and record width. Completion emits `EXTERNAL_SORT`
with that identity and observed runs/passes. Releasing an unfinished or failed
sorter's charged object emits `EXTERNAL_SORT_RETIRED`. Completion and retirement
reuse the slot; at most 16 unfinished external handles may coexist. Overflow,
duplicate opens and unmatched events fail loudly. External IDs never index the
resident inventory. Rebuild summaries count starts, completions and retirements,
and an unfinished owned handle makes the measurement invalid at end.

The parser joins events by explicit identity even when they precede the summary
or follow another rebuild's summary. It checks matching open/completion owners,
phase membership and exact summary counts, rejecting dropped, duplicate and
misattributed events. The standalone test exercises 40 distinct sequential
handles, repeated addresses, unfinished/failed closes, interleaved inventories
and two consecutive rebuilds. It compiles scratch-only defects and requires
named assertions before a crash can count as a kill. A real sorter supplies
multi-run/multi-pass rebuild events. An additional product TU must link, emit
markers, account for scratch writes and turn the libc gate RED when its direct
allocation is enabled; its disabled baseline must be GREEN.

The optional short-recording run reads only 03, 04, 05, 06 and 10. It reuses the
replay runner's archive/framing/writer identity checks, rehashes the bytes fed
to the child, and preserves original ordinals across legacy kind-90 containers.
It hashes a sorted listing of the complete a1 tree (relative names, file types,
sizes and nanosecond mtimes) before and after the reads and requires equality.
Every lifetime gets its own rebuild and phase records; the CSV is printed
between `PHASE_TABLE_BEGIN` and `PHASE_TABLE_END`.

The only production additions are optional marker macros. `--object-identity`
compiles the pinned baseline and current versions of each affected source
without test macros, at the same temporary source/object paths with `-O2`, and
requires byte-for-byte identical `objdump -d` output. This comparison checks
instructions, not debug line tables. It is a one-shot historical measurement,
not an ongoing gate after product changes. All build/session scratch is temporary
and outside the checkout; evidence is stdout. `CC` and `CFLAGS` select the
measurement compiler and instrumentation, including ASan/UBSan.
