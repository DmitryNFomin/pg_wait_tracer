# pg_wait_tracer
# Requires: clang, llvm-strip, bpftool, libbpf-dev, libelf-dev, zlib1g-dev, liblz4-dev

.DEFAULT_GOAL := all

CLANG      ?= clang
LLVM_STRIP ?= llvm-strip
BPFTOOL    ?= bpftool
CC         ?= gcc

SRC_DIR    = src
BPF_DIR    = src/bpf
INC_DIR    = include
BUILD_DIR  = build
TARGET     = pg_wait_tracer

ARCH       := $(shell uname -m | sed 's/x86_64/x86/' | sed 's/aarch64/arm64/')

# ---------------------------------------------------------------------------
# Build version (T7 / TST-11): every binary embeds the exact commit it was
# built from. pgwt-server reports it in the `info` response; the daemon in
# the control-socket `status`; the Go client (pgwt-client target) compares it
# against the server and warns on skew. Overridable for reproducible builds.
# ---------------------------------------------------------------------------
PGWT_BUILD_VERSION ?= $(shell git describe --tags --always --dirty 2>/dev/null || echo unknown)

# Build wrappers must use this value -- including an override and the fallback
# -- rather than deriving a second version independently. demos/build-server-local.sh
# used to default to `git rev-parse HEAD`, which disagrees with `git describe`
# for the same commit and made the walk recorder refuse with a false "version
# skew" (#572).
.PHONY: print-build-version
print-build-version:
	@printf '%s\n' '$(PGWT_BUILD_VERSION)'

# ---------------------------------------------------------------------------
# libbpf selection (Rocky 8 / RHEL 8 support)
#
# The BPF program and daemon use USDT support: the BPF-side header
# <bpf/usdt.bpf.h> and the userspace function bpf_program__attach_usdt(),
# both of which require libbpf >= 0.8. Ubuntu (CI), Rocky 9 / RHEL 9 (CRB)
# supply USDT. Coverage additionally requires the 1.3+ position APIs. The
# selection probe requires both in the system headers AND linked library.
#
# Rocky 8 / RHEL 8 ships libbpf 0.5.0, which predates USDT entirely (no
# usdt.bpf.h, no attach_usdt symbol). When the system libbpf is too old we
# build a pinned libbpf from source into build/libbpf and link it statically.
# This is detection-driven, so it is a no-op on every distro that already has
# USDT and reservation-position APIs. The bundled build is checked loudly
# if it unexpectedly lacks the required position APIs.
# ---------------------------------------------------------------------------
LIBBPF_VERSION  ?= v1.4.7
BPFTOOL_VERSION ?= v7.4.0

# Probe USDT (header + symbol) AND all three ring-position APIs.
# Historical variable name retained for existing build/test overrides.
# Delegated to a script so make's $(shell ...) never has to parse C source
# (parentheses in main(void) confuse make's paren matching).
SYSTEM_LIBBPF_HAS_USDT := $(shell CC='$(CC)' sh scripts/detect_libbpf_usdt.sh)

ifeq ($(SYSTEM_LIBBPF_HAS_USDT),yes)
  # System headers/library passed both USDT and coverage API probes.
  BPF_LIBBPF_INC =
  LIBBPF_INC     =
  LIBBPF_LIB     = -lbpf
  LIBBPF_DEP     =
  # System bpftool is fine when its libbpf matches the build's libbpf.
  BPFTOOL_DEP    =
else
  # System libbpf lacks USDT or reservation positions. Build a pinned
  # libbpf from source and link it statically.
  BUNDLED_LIBBPF_DIR  = $(BUILD_DIR)/libbpf
  BUNDLED_LIBBPF_SRC  = $(BUNDLED_LIBBPF_DIR)/src
  BUNDLED_LIBBPF_INC  = $(BUNDLED_LIBBPF_DIR)/root/usr/include
  BUNDLED_LIBBPF_A    = $(BUNDLED_LIBBPF_DIR)/root/usr/lib64/libbpf.a
  # -I the bundled headers FIRST so usdt.bpf.h and the newer libbpf.h win.
  BPF_LIBBPF_INC = -I$(BUNDLED_LIBBPF_INC)
  LIBBPF_INC     = -I$(BUNDLED_LIBBPF_INC)
  # Static libbpf pulls in libelf and zlib explicitly.
  LIBBPF_LIB     = $(BUNDLED_LIBBPF_A) -lelf -lz
  LIBBPF_DEP     = $(BUNDLED_LIBBPF_A)

  # The BPF object is now compiled against the newer libbpf headers, so the
  # system bpftool (RHEL 8 ships v4.18, libbpf 0.5.0) cannot finalize its BTF
  # when generating the skeleton ("Error finalizing .BTF: -2"). Build a pinned
  # bpftool from source and use it for all bpftool operations. (Same fallback
  # CI already uses when the runner lacks a working bpftool.)
  BUNDLED_BPFTOOL_DIR = $(BUILD_DIR)/bpftool
  BUNDLED_BPFTOOL     = $(BUNDLED_BPFTOOL_DIR)/src/bpftool
  BPFTOOL             = $(BUNDLED_BPFTOOL)
  BPFTOOL_DEP         = $(BUNDLED_BPFTOOL)
endif

BPF_CFLAGS = -g -O2 -target bpf -D__TARGET_ARCH_$(ARCH) \
             $(BPF_LIBBPF_INC) \
             -I$(INC_DIR) -I$(SRC_DIR) \
             -I/usr/include/$(shell uname -m)-linux-gnu

# Missing includes in src/ built by this Makefile must fail on older GCC too,
# where implicit function declarations would otherwise only produce warnings.
CFLAGS     = -g -O2 -Wall -Wextra -Wno-unused-parameter -Werror=implicit-function-declaration \
             -DPGWT_BUILD_VERSION='"$(PGWT_BUILD_VERSION)"' \
             $(LIBBPF_INC) \
             -I$(INC_DIR) -I$(SRC_DIR)
DEPFLAGS   = -MMD -MP
LDFLAGS    = $(LIBBPF_LIB) -lelf -lz -llz4 -pthread

USER_SRCS  = $(SRC_DIR)/pg_wait_tracer.c \
             $(SRC_DIR)/daemon.c \
             $(SRC_DIR)/control.c \
             $(SRC_DIR)/effective_cores.c \
             $(SRC_DIR)/cpu_group.c \
             $(SRC_DIR)/provider_full.c \
             $(SRC_DIR)/provider_coop.c \
             $(SRC_DIR)/sampler.c \
             $(SRC_DIR)/exact_probe.c \
             $(SRC_DIR)/phase_probe.c \
             $(SRC_DIR)/phase_capability.c \
             $(SRC_DIR)/escalation.c \
             $(SRC_DIR)/escalation_budget.c \
             $(SRC_DIR)/anomaly.c \
             $(SRC_DIR)/backend.c \
             $(SRC_DIR)/backend_init.c \
             $(SRC_DIR)/discovery.c \
             $(SRC_DIR)/backend_status_layout.c \
             $(SRC_DIR)/synthetic_query.c \
             $(SRC_DIR)/map_reader.c \
             $(SRC_DIR)/counter_vector.c \
             $(SRC_DIR)/capture_counters.c \
             $(SRC_DIR)/evidence_capture.c \
             $(SRC_DIR)/core/evidence_codec.c \
             $(SRC_DIR)/core/evidence_replay.c \
             $(SRC_DIR)/core/wait_metrics.c \
             $(SRC_DIR)/percpu_transport.c \
             $(SRC_DIR)/merge_capture.c \
             $(SRC_DIR)/core/merge.c \
             $(SRC_DIR)/core/merge_adapter.c \
             $(SRC_DIR)/open_snapshot.c \
             $(SRC_DIR)/event_stream.c \
             $(SRC_DIR)/output.c \
             $(SRC_DIR)/wait_event.c \
             $(SRC_DIR)/idle_rule.c \
             $(SRC_DIR)/spawn.c \
             $(SRC_DIR)/perf_event.c \
             $(SRC_DIR)/cmdline.c \
             $(SRC_DIR)/snapshot.c \
             $(SRC_DIR)/event_writer.c \
             $(SRC_DIR)/event_reader.c \
             $(SRC_DIR)/replay.c \
             $(SRC_DIR)/replay_accum.c \
             $(SRC_DIR)/summary_writer.c \
             $(SRC_DIR)/query_text.c \
             $(SRC_DIR)/pgss_resolver.c \
             $(SRC_DIR)/backend_meta.c \
             $(SRC_DIR)/cJSON.c

USER_OBJS  = $(patsubst $(SRC_DIR)/%.c,$(BUILD_DIR)/%.o,$(USER_SRCS))

# pgwt-server: lightweight replay server (no BPF dependencies)
SERVER_SRCS = $(SRC_DIR)/server.c \
              $(SRC_DIR)/core/evidence_query.c \
              $(SRC_DIR)/core/evidence_codec.c \
              $(SRC_DIR)/core/evidence_replay.c \
              $(SRC_DIR)/core/wait_metrics.c \
              $(SRC_DIR)/phase_capability.c \
              $(SRC_DIR)/compute.c \
              $(SRC_DIR)/backend_span.c \
              $(SRC_DIR)/open_overlay.c \
              $(SRC_DIR)/block_agg.c \
              $(SRC_DIR)/event_reader.c \
              $(SRC_DIR)/event_writer.c \
              $(SRC_DIR)/summary_writer.c \
              $(SRC_DIR)/summary_reader.c \
              $(SRC_DIR)/wait_event.c \
              $(SRC_DIR)/idle_rule.c \
              $(SRC_DIR)/spawn.c \
              $(SRC_DIR)/cmdline.c \
              $(SRC_DIR)/backend_meta.c \
              $(SRC_DIR)/cJSON.c
SERVER_OBJS = $(patsubst $(SRC_DIR)/%.c,$(BUILD_DIR)/server_%.o,$(SERVER_SRCS))
SERVER_LDFLAGS = -lz -llz4 -lm

# Keep incremental builds ABI-safe when a transitive header changes. Stage 3
# adds exact-probe ownership to struct pgwt_daemon, which is embedded across
# several translation units and therefore must never be rebuilt partially.
-include $(USER_OBJS:.o=.d) $(SERVER_OBJS:.o=.d)

.PHONY: all clean build-tests check-tests test-asan test-valgrind bench pgwt-client

all: $(TARGET) pgwt-server

# Opt-in frozen proof-step recorder. Stage the original filenames so these
# compile/link commands stay literal copies of j15/build.sh lines 7 and 8.
# This deliberately uses system libbpf and none of the product build flags.
PURE_RECORDER_DIR = $(BUILD_DIR)/pure_recorder
.PHONY: pure-recorder
pure-recorder: $(PURE_RECORDER_DIR)/k22.bpf.o $(PURE_RECORDER_DIR)/k22

$(PURE_RECORDER_DIR):
	mkdir -p $@

$(PURE_RECORDER_DIR)/k22.bpf.c: src/bpf/pure_recorder.bpf.c | $(PURE_RECORDER_DIR)
	cp $< $@

$(PURE_RECORDER_DIR)/stretch.h: src/bpf/stretch.h | $(PURE_RECORDER_DIR)
	cp $< $@

$(PURE_RECORDER_DIR)/k22.c: tests/pure_recorder/k22.c | $(PURE_RECORDER_DIR)
	cp $< $@

# As in the frozen build's BTF arm. A box without kernel BTF must supply its
# qualified vmlinux.h here before invoking this opt-in target.
$(PURE_RECORDER_DIR)/vmlinux.h: | $(PURE_RECORDER_DIR)
	bpftool btf dump file /sys/kernel/btf/vmlinux format c > $@.tmp
	mv $@.tmp $@

$(PURE_RECORDER_DIR)/k22.bpf.o: $(PURE_RECORDER_DIR)/k22.bpf.c \
                             $(PURE_RECORDER_DIR)/stretch.h $(PURE_RECORDER_DIR)/vmlinux.h
	cd $(PURE_RECORDER_DIR) && clang -O2 -g -target bpf -mcpu=v3 -D__TARGET_ARCH_x86 -c k22.bpf.c -o k22.bpf.o

$(PURE_RECORDER_DIR)/k22: $(PURE_RECORDER_DIR)/k22.c
	cd $(PURE_RECORDER_DIR) && gcc -O2 -Wall -Wextra -pthread -o k22 k22.c -lbpf -lelf -lz

# Keep tests on the daemon's resolved toolchain (#615). Bundled paths are
# relative to the repo root; adjust them for the sub-make's tests/ directory.
# Preserve the tests' own CFLAGS and include directories. check-tests must
# forward the same flags: tests/check depends on all and can relink binaries.
build-tests check-tests: all
	$(MAKE) -C tests CC="$(CC)" \
		LIBBPF_LIB="$(patsubst $(BUILD_DIR)/%,../$(BUILD_DIR)/%,$(LIBBPF_LIB))" \
		LIBBPF_INC="$(patsubst -I$(BUILD_DIR)/%,-I../$(BUILD_DIR)/%,$(LIBBPF_INC))" \
		$(if $(filter check-tests,$@),check,all)

# ASan build: recompile server with address sanitizer
test-asan:
	$(MAKE) clean
	$(MAKE) pgwt-server CFLAGS="$(CFLAGS) -fsanitize=address -fno-omit-frame-pointer" \
		LDFLAGS="-fsanitize=address"
	$(MAKE) -C tests
	@echo "=== Running tests under ASan ==="
	cd tests && for t in test_wait_event test_cmdline test_bucket; do ./$$t || exit 1; done
	@echo "=== ASan: all tests passed ==="

# Valgrind: run server under valgrind with synthetic data
test-valgrind:
	$(MAKE) -C tests
	@echo "=== Running pgwt-server under Valgrind ==="
	rm -rf /tmp/pgwt-valgrind-test && mkdir -p /tmp/pgwt-valgrind-test
	tests/gen_bench_traces -o /tmp/pgwt-valgrind-test -n 10000
	echo '{"cmd":"time_model","from_ns":0,"to_ns":999999999999999}' | \
		valgrind --leak-check=full --error-exitcode=1 ./pgwt-server /tmp/pgwt-valgrind-test > /dev/null
	rm -rf /tmp/pgwt-valgrind-test
	@echo "=== Valgrind: clean ==="

# Performance benchmark
bench:
	$(MAKE) -C tests
	python3 tests/bench_server.py

$(BUILD_DIR):
	@mkdir -p $(BUILD_DIR)

# Step 0: build pinned libbpf + bpftool when the system library lacks
# USDT or ring-position APIs. Only referenced when *_DEP is non-empty.
ifneq ($(LIBBPF_DEP),)
$(BUNDLED_LIBBPF_A): | $(BUILD_DIR)
	@echo "  LIBBPF   system libbpf lacks USDT or ring-position APIs — building $(LIBBPF_VERSION) from source"
	@rm -rf $(BUNDLED_LIBBPF_DIR)
	@git clone -q --depth 1 --branch $(LIBBPF_VERSION) \
		https://github.com/libbpf/libbpf.git $(BUNDLED_LIBBPF_DIR)
	@$(MAKE) -s -C $(BUNDLED_LIBBPF_SRC) BUILD_STATIC_ONLY=1 \
		PREFIX=/usr DESTDIR=$(abspath $(BUNDLED_LIBBPF_DIR))/root install install_uapi_headers
	@echo "  LIBBPF   built $@"
endif

ifneq ($(BPFTOOL_DEP),)
$(BUNDLED_BPFTOOL): | $(BUILD_DIR)
	@echo "  BPFTOOL  system bpftool too old for this BPF object — building $(BPFTOOL_VERSION) from source"
	@rm -rf $(BUNDLED_BPFTOOL_DIR)
	@git clone -q --depth 1 --branch $(BPFTOOL_VERSION) --recurse-submodules \
		https://github.com/libbpf/bpftool.git $(BUNDLED_BPFTOOL_DIR)
	@$(MAKE) -s -C $(BUNDLED_BPFTOOL_DIR)/src
	@echo "  BPFTOOL  built $@"
endif

# Coverage must not degrade to an emptiness heuristic on older system libbpf.
# Order-only PHONY prerequisite: validate every daemon build, without forcing
# recompilation. It is intentionally absent from the BPF-free server build.
.PHONY: check-libbpf-positions
check-libbpf-positions: $(LIBBPF_DEP)
	@CC='$(CC)' CFLAGS='$(CFLAGS)' LIBBPF_LIB='$(LIBBPF_LIB)' \
		sh scripts/check-libbpf-positions.sh

# Step 1: Generate vmlinux.h from kernel BTF
$(INC_DIR)/vmlinux.h: $(BPFTOOL_DEP)
	@echo "  VMLINUX  $@"
	@mkdir -p $(INC_DIR)
	@$(BPFTOOL) btf dump file /sys/kernel/btf/vmlinux format c > $@

# Step 2: Compile BPF program
$(BUILD_DIR)/pg_wait_tracer.bpf.o: $(BPF_DIR)/pg_wait_tracer.bpf.c \
                                    $(INC_DIR)/vmlinux.h \
                                    $(LIBBPF_DEP) \
                                    $(SRC_DIR)/pgwt_transport_wire.h \
                                    $(SRC_DIR)/pg_wait_tracer.h | $(BUILD_DIR) check-libbpf-positions
	@echo "  BPF      $@"
	@$(CLANG) $(BPF_CFLAGS) -c $< -o $@
	@$(LLVM_STRIP) -g $@

# Step 3: Generate BPF skeleton
$(INC_DIR)/pg_wait_tracer.skel.h: $(BUILD_DIR)/pg_wait_tracer.bpf.o
	@echo "  SKEL     $@"
	@$(BPFTOOL) gen skeleton $< > $@

# Step 4: Compile userspace C (all depend on skeleton + shared header)
$(BUILD_DIR)/%.o: $(SRC_DIR)/%.c $(INC_DIR)/pg_wait_tracer.skel.h \
                  $(LIBBPF_DEP) \
                  $(SRC_DIR)/pg_wait_tracer.h | $(BUILD_DIR) check-libbpf-positions
	@echo "  CC       $@"
	@mkdir -p $(dir $@)
	@$(CC) $(CFLAGS) $(DEPFLAGS) -c $< -o $@

# Step 5: Link
$(TARGET): $(USER_OBJS) | check-libbpf-positions
	@echo "  LINK     $@"
	@$(CC) $(CFLAGS) $^ -o $@ $(LDFLAGS)
	@echo "  DONE     $@"

# pgwt-server: compile WITHOUT skeleton dependency, with -DPGWT_SERVER
$(BUILD_DIR)/server_%.o: $(SRC_DIR)/%.c $(SRC_DIR)/pg_wait_tracer.h | $(BUILD_DIR)
	@mkdir -p $(@D)
	@echo "  CC       $@ (server)"
	@$(CC) $(CFLAGS) $(DEPFLAGS) -DPGWT_SERVER -c $< -o $@

pgwt-server: $(SERVER_OBJS)
	@echo "  LINK     $@"
	@$(CC) $(CFLAGS) $^ -o $@ $(SERVER_LDFLAGS)
	@echo "  DONE     $@"

# Go investigation client (runs on the operator's laptop). The -X flag embeds
# the same git-describe version the C binaries carry, so the client/server
# version handshake (T7 / TST-11) compares like with like. Cross-compile with
# e.g. GOOS=darwin GOARCH=arm64 make pgwt-client CLIENT_OUT=pgwt-darwin-arm64
CLIENT_OUT ?= web/pgwt
pgwt-client:
	@echo "  GO       $(CLIENT_OUT) (version $(PGWT_BUILD_VERSION))"
	@cd web && go build -ldflags "-X main.buildVersion=$(PGWT_BUILD_VERSION)" \
		-o $(abspath $(CLIENT_OUT)) .
	@echo "  DONE     $(CLIENT_OUT)"

clean:
	rm -rf $(BUILD_DIR) $(TARGET) pgwt-server
	rm -f $(INC_DIR)/vmlinux.h $(INC_DIR)/pg_wait_tracer.skel.h

# A different source tree may have left NEWER outputs on a persistent box.
# Extend the normal clean targets to cover every build-artifact rsync exclude,
# including objects/libraries outside build/ and binaries from older runners.
.PHONY: clean-box
clean-box: clean
	$(MAKE) -C tests clean
	rm -f pg_wait_tracer-asan pgwt-server-asan $(CLIENT_OUT)
	find . -name .git -prune -o \( -type f -o -type l \) \( -name '*.o' -o -name '*.a' -o -name '*.so' \) -exec rm -f {} +

# ---------------------------------------------------------------------------
# Developer loop (CLAUDE.md). None of these need the BPF build.
#   check          deterministic tier on this machine (node/go/python/Playwright),
#                  serialized machine-wide by scripts/check-lock.sh so that
#                  concurrent agent worktrees on this Mac queue for it
#                  instead of competing (issue: raising the in-flight-agent
#                  limit to three). Escape hatch for a human, never agents:
#                  PGWT_SKIP_CHECK_LOCK=1 (mirrors PGWT_SKIP_PUSH_GUARD).
#   check-fast     cheap guards + slow suites covering branch changes; not locked
#   box-check      live tier on an x86 Linux box: OS=ubuntu|el8|el9 PG=<major>
#                  EPHEMERAL=1: throwaway Hetzner VM from the gate-box
#                  snapshot, created/run/rsynced/deleted for this one run
#                  (issue #141) — KEEP=1 leaves it up and prints the delete
#                  command instead of deleting it.
#   hetzner-sweep  delete stale (>6h, MAX_AGE_HOURS= to override) pgwt=ephemeral
#                  Hetzner VMs; runs automatically at the start of every
#                  box-check too. MAX_AGE_HOURS below 1h is REFUSED (issue
#                  #162) unless FORCE_ALL=1 is also passed. To remove YOUR
#                  OWN VM use `tests/hetzner-vm.sh delete <id>`, not this —
#                  a sweep cutoff is a janitor for stale VMs, not a way to
#                  delete one specific machine.
#   ui-gallery     before/after screenshot sheet -> tests/results/ui_gallery/
#   demo-rehearsal issue #157: a single long (DURATION_MIN=, default 35)
#                  real-PG capture under pgbench load, walked repeatedly,
#                  on its own throwaway Hetzner VM by default (never gating
#                  CI) -> tests/results/demo_rehearsal/. issue #176: the
#                  capture runs DETACHED on the target, not from this Mac
#                  -- a killed launcher does not lose the run or leak the
#                  machine, see demo-rehearsal-collect below. PGWT_BOX=
#                  targets a PERSISTENT box instead (owner rule
#                  2026-09-28: persistent boxes first) -- required for a
#                  COUNTED attempt, per docs/DEMO_REHEARSAL_CRITERIA.md.
#                  PG= pins the PostgreSQL major version (default 18, the
#                  criteria doc's pin); the run refuses loudly if that
#                  version is not actually running on the target.
#   demo-rehearsal-collect  issue #176: finish a demo-rehearsal run whose
#                  launcher was killed before it could collect results and
#                  delete the VM -- reattaches via
#                  tests/results/.demo-rehearsal-state.sh.
# ---------------------------------------------------------------------------
.PHONY: check check-fast box-check hetzner-sweep ui-gallery demo-rehearsal demo-rehearsal-collect
check:
	@bash tests/test_check_lock.sh
	@scripts/check-lock.sh scripts/check.sh
check-fast:
	@scripts/check.sh --fast
box-check:
	@OS=$(OS) PG=$(PG) EPHEMERAL=$(EPHEMERAL) KEEP=$(KEEP) scripts/box-check.sh
hetzner-sweep:
	@tests/hetzner-sweep.sh $(if $(MAX_AGE_HOURS),--max-age-hours $(MAX_AGE_HOURS),) $(if $(DRY_RUN),--dry-run,) $(if $(FORCE_ALL),--force-all,)
ui-gallery:
	@tests/ui_gallery.sh $(BASE)
demo-rehearsal:
	@DURATION_MIN=$(DURATION_MIN) KEEP=$(KEEP) PG=$(PG) PGWT_BOX=$(PGWT_BOX) scripts/demo-rehearsal.sh
demo-rehearsal-collect:
	@KEEP=$(KEEP) scripts/demo-rehearsal.sh --collect
