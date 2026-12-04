# P1 stable external sorter

This standalone unit depends on neither the stream validator nor P0/P2. It sorts
fixed-width opaque bytes using the caller's total preorder. It preserves all
payloads and multiplicities; a private checked uint64 insertion ordinal makes
equal keys stable. No stream, lifetime, checkpoint or accounting semantics are
inferred. The interface is `src/core/pure_sort.h`.

`open` copies the configuration and scratch directory. The accountant and
comparator contexts stay borrowed through `close`. `push` copies a record;
`finish` seals input; `next` copies a record and reports exact successful EOF;
`rewind` permits repeated replay. Reads before finish, invalid arguments,
repeated finish, and pushes after finish return -4. Any failure poisons the
handle: only close is allowed. Codes are 0 success, -1 LIMIT, -2 OOM, -3 IO,
-4 ARGUMENT/OVERFLOW, -5 CANCELLED. Allocator errors propagate unchanged.
Open failures leave the output handle null. Close consumes the handle even
when cleanup returns IO and attempts both tapes. Callers stage candidate output
until the entire operation, including cleanup, succeeds.

Normal caller defaults are an 8-MiB record buffer, fan-in 16 and a shared
1,073,741,824-byte allowance. Configuration accepts fan-in 2 through 64 and
record-buffer capacity of at least two `(8 + width)`-byte decorated records.
Workspace is charged separately; a buffer size alone is not the total allowance.
The algorithm uses C11; scratch files use POSIX mkstemp/read/write/lseek/close/
unlink. No stdio buffer, qsort workspace, mmap or library sorting allocation is
hidden in the engine.

## Runner modes and qualification

Without arguments, the runner builds the clean product and driver with the caller's
CC/CFLAGS and `-Werror`, qualifies the independent reference/frozen answers, and
runs every product check at the registered seed and counts: differential and hostile
corpora, coverage, prefixes/properties/protocol where applicable, resources/failure
injection, cleanup/nonpublication, clean witness configurations, and deterministic
scale shapes with their original counters and bounds. `PRODUCT_STAGES` lists the
shared product manifest; the setup build/reference/frozen checks precede it in both
modes. `--test-mode-completeness` probes the actual dispatcher with spies in both
modes. Unit mode runs no mutants or harness self-test controls and finishes with
`MODE=unit MUTANTS=NOT_RUN SELF_TEST=NOT_RUN`.
Historical command/output records below predate this split; use `--all` with
those commands when mutation and self-test qualification is intended.

`--all` adds every contract/product mutant and every harness self-test control,
then finishes with `MODE=all MUTANTS=<killed>/<total> SELF_TEST=PASS`. Steps 26–30
assert that exact final line (including the expected counts), and run self-test
once inside `--all`. Mutation and harness qualification is gated by these check
steps and the hosted Linux full-check, not by the unit tier. The lead records a
full `--all` qualification per unit on EL8 gcc 8.5 and Ubuntu gcc 13, with normal
and supported sanitizer flags, per revision of the unit, its tests, consumed
references/witnesses or compiler/runtime image. This is a qualification record,
not a gate. Linux qualification is owed to the lead; Mac results cannot replace it.

All subprocess timeouts are 1,800-second hang detectors, not performance budgets.
No deadline counts as a mutant kill or a complexity assertion. No runner schedules
more than four busy child processes at once, including nested shards and controls.

The clean witness stage preserves all fourteen configurations and assertions
previously reached through `mutant_run`, including exact injected refusals.
Product and qualification stages run sequentially.


## Memory and scratch ownership

Two allocations pass through the caller's vtable:

1. Control structure (including 64 fixed cursor slots), copied directory, two
   name capacities, `fan_in * (width + 8)` head bytes, one decorated swap/read
   record, and a 2,048-byte reservation shared between block positions (1,024
   bytes, embedded in those cursors) and bounded scalar stack workspace (1,024
   bytes, including the 64-entry merge heap). Total charge is unchanged from
   round 1, including for minimum buffers.
2. Exactly the configured `buffer_bytes`, including any unused capacity remainder.

All size sums/products are checked before allocation. The caller must charge
requested bytes and its allocation alignment/bookkeeping overhead before
allocating, release the original charge, and preserve old charges during any
growth. This implementation never grows its allocations. The test accountant
charges `sizeof(max_align_t)` overhead per allocation and verifies matching
pointer/size releases. Its own bookkeeping is caller-owned. This is a working
allocation bound, not an RSS or OS-cache bound. Source bytes and privately
staged test output belong to the caller.

An iterative heapsort orders decorated records in place. Initial sorted runs
spill to a uniquely created tape with inline uint64 run-count headers: this is
the disk-resident manifest. A pass scans at most `fan_in` headers/cursors at a
time, merging through a bounded head heap into the second tape. Tapes alternate until one
run remains. RAM does not grow with run count. At most two descriptors and two
owned names exist at once; no per-run file or in-memory manifest is allocated.
The scratch format is host-local, private and provisional, without persistence
or durability guarantees. Exact read/write loops retry EINTR, handle partial
transfers and reject zero-progress writes or truncated records. EOF is reported
only after the known output count was consumed. Each scratch byte is read into
charged storage. Descriptor requests are bounded to the smaller of 1 MiB and
`SSIZE_MAX` per syscall.

Run formation writes the sorted buffer sequentially. During merging the buffer
is divided into `fan_in` input blocks and one output block, with whole-record
capacities. If that would leave less than one record per block, the existing
workspace heads serve as single-record input blocks and the buffer serves as
the output block. No formerly accepted configuration is refused. Refill seeks
occur once per input block; output is sequential. Replay uses the whole buffer,
seeking only at its start or after rewind, and handles partial-block rewind.
On Darwin, buffers of at least 8 MiB request the optional `F_NOCACHE` policy for
temporary files to avoid dirty-cache writeback cliffs during large sorts.
An unsupported cache hint leaves the ordinary POSIX path in place; other
platforms use that path directly. Tiny-block sorts retain normal OS caching.

Cleanup reports the original close/removal error even if a best-effort retry of
removal succeeds. It retries removal once for transient errors; persistent file
system refusal can leave a named file and is reported as IO. Close is not
retried because POSIX leaves descriptor state after some close errors
unspecified. Test close injection models a delayed close error after descriptor
consumption, and removal injection is a one-shot failure; neither injection
leaks its own resource. No test claim extends to permanent filesystem denial.

## Runner and oracle

Run from the repository root:

```
env CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p1.py --all --seed 202612021 --generated 4096
python3 -B tests/test_pipeline_p1.py --all --seed 202612021 --generated 4096
python3 -B tests/test_pipeline_p1.py --self-test
python3 -B tests/test_pipeline_p1.py --scale-test
python3 -B tests/test_pipeline_p1.py --scale-test --long
```

The Python standard-library runner compiles temporary copies outside the checkout
with `${CC:-cc} -std=c11` and the supplied CFLAGS. Source, executables, scratch,
mutants and controls are automatically removed. It writes nothing under
`tests/results/` and needs no remote machine. Production compilation has no
fault hooks or ordinal/offset-boundary setters. The runner's exit codes are 0 success,
1 failed assertion/surviving mutant, 2 build/import/runtime/infrastructure error,
crash, timeout, malformed output, or invalid/unreachable mutation. Expected
operational refusals pass only with the exact code, no committed payload, input
nonmutation, untouched next/EOF outputs, poisoned-state checks, baseline memory
usage and scratch/descriptor cleanup.

Python stable `sorted` is the independent order oracle; comparisons include every
payload byte, every occurrence, and every replay. The driver comparator decodes
unsigned little-endian numeric keys byte by byte, including unaligned records.
All inputs and next destinations are deliberately unaligned. Configuration/path
mutation after open, reuse/overwrite of one push buffer for every record, and
output-buffer overwrites between next calls exercise ownership. Partial reads
followed by rewind are checked both in memory and after spilling. Counts are 512 per class at the binding seed: empty/singleton, sorted,
reverse, all-equal, duplicate-heavy, alternating extremes, random composite keys,
long equal-key groups. Widths are 1/8/64/96/257. Additional 515-record witnesses
force at least three merge passes at each width with fan-ins 2, 3 and 16. Fan-in
64, in-memory ties, exact duplicates, unsigned extremes and repeated EOF/rewind
also have explicit witnesses.

Resource tests compare fixed configuration peaks at 33 and 1,025 records, test
exact-fit and one-byte-under allowances, inject LIMIT/OOM/CANCELLED at both
allocation sites, and sweep every open/read/write/close/remove/seek call in a
complete spilling run with two replays, separately for minimum buffers,
multi-record input/output blocks, and transfers crossing the 1-MiB request cap.
Every read/write receives injected zero progress, a short transfer and EINTR
at each reached call; global one-byte transfers must still succeed. All owned
charges must return to baseline. The
caller emits `RESOURCE_LIMIT limit=<bytes> used=<bytes> requested=<bytes>` in
its diagnostic field. API tests additionally reach null/state errors, invalid
fan-ins/buffers, size arithmetic overflow and the otherwise impractical uint64
insertion-ordinal boundary using a test-only setter.

Equal keys starting at ordinal `2^32-2` cross that boundary both in memory and
across spills. A test-only origin places every tape above `2^32` using sparse
files and verifies complete multipass output and rewinds without writing the
hole. A separate sparse byte round-trip reaches the internal offset conversion:
low bytes are zeros, high bytes contain a marker. A truncated offset therefore
fails its intended byte assertion with a successful execution, rather than
being counted as a kill through a malformed run, build failure or crash.

`--scale-test` builds a separate `-O2` driver without CFLAGS/sanitizers; `--all`
also runs it. It generates 4/8/16 million 64-byte records in C with full-width
pseudorandom 8-byte keys (paired keys deliberately exercise stable ties). It
regenerates every payload, checks order/stability, checks a serial bitset for
duplicates and every missing serial, then checks exact EOF and cleanup. Input,
verification bitset and staged output are caller-owned, outside engine charges.
Timing includes generation, push, finish, complete replay/verification and close.
Read/write/seek counters cover that whole execution. The default gate requires at most
0.05 such syscalls/record and identical peak charges at all sizes
with exactly two allocations and no charge growth after open. Each case prints
`SCALE records=... seconds=... syscalls=... charged_bytes=...`, followed by
`SCALE PASS`. Temporary builds and scratch stay outside the checkout and are
removed afterwards. Timings include load averages and are printed only in the
default run. Explicit `--long` additionally requires each doubling at most
2.4 times the prior wall time and 16 million records under 60 seconds; failures
are reported without retries or tolerance. The no-argument unit-list invocation runs every clean-product check;
`--all` adds mutant and harness qualification.

## Mutants and controls

Every mutation is a unique text-anchor edit on a temporary candidate copy,
successfully builds, and first passes its named witness on the clean engine.
A build error, crash, sanitizer abort, missing/duplicate anchor, unreachable
witness or unrelated refusal is infrastructure failure, never a kill. Semantic
mutants must return success before their exact payload assertion can kill them.

| ID | Deliberate defect | Witness | Intended assertion |
|---|---|---|---|
| M01 | Reversed comparison | unsigned-keys | complete stable sorted payload |
| M02 | Signed numeric caller comparator | unsigned-keys | unsigned-key payload order |
| M03 | Reversed insertion-ordinal ties | stable-ties | equal-key payload stability across spills |
| M04 | Dropped duplicate | duplicates | exact payload multiplicity |
| M05 | Dropped last partial run | final-run | complete output including the final run |
| M06 | Stale head in the final merge tail | merge-tail | exact merged payload |
| M07 | Zero/short-write success | zero-write | immediate IO at failing push, no payload |
| M08 | Truncated read treated as success/EOF | truncated-read | IO at replay read, no payload |
| M09 | Raw allocation after allocator refusal | allocator-refusal | exact LIMIT, no payload |
| M10 | Uncharged sort buffer | accounted-buffer | all allocations charged/released, correct peak |
| M11 | Scratch removal omitted | final-run | no owned file leak |
| M12 | Rewind leaves old output position | multipass | identical second and third replay |
| M13 | Ordinal compared as 32 bits | ordinal-32-boundary | stable payload order across `2^32` |
| M14 | Scratch offset truncated to 32 bits | offset-32-probe | high-offset marker round-trip |

Self-test child controls prove clean success, a surviving no-op (exit 1), wrong
expected ordering (1), compiler failure (2), crash (2), empty generation (1),
disabled allocation charging (1), missing anchor (2), duplicate anchor (2), and
unreachable mutation (2). The parent succeeds only when each child has its exact
exit and intended marker; controls may not claim mutant kills.

## Integration round 2 measurements (2026-12-03)

Ten-core Mac; Python 3.11.7. Unit commands used CFLAGS unset, with CC unset
(`cc`, Apple clang 17) and then `CC=/opt/homebrew/bin/gcc-16`. The full
qualification used CC unset and
`CFLAGS=' -fsanitize=address,undefined -fno-omit-frame-pointer'`.
Load is the one-minute average at command completion; these are loaded timings,
not idle estimates. Every row exited 0.

| Command | Seconds | Load average |
|---|---:|---:|
| `PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p1.py` (cc unit) | 63.182 | 9.579 |
| `PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p1.py` (gcc-16 unit) | 95.757 | 22.840 |
| `PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p1.py --all --seed 202612021 --generated 4096` (core_cflags) | 83.134 | 7.020 |

Both unit runs ended with `MODE=unit MUTANTS=NOT_RUN SELF_TEST=NOT_RUN`.
The full run ended with `MODE=all MUTANTS=14/14 SELF_TEST=PASS`.
Mutant kills before/current: 14/14; self-test controls before/current:
10/10. Mutation recipes are byte-identical to `5a85fa3e`.
