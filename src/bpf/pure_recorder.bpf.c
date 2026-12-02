// F8 PR0-J3: hash state; mandatory clock gating, compact records, clock-first admission, read status and pointer tracking.
#include "vmlinux.h"
#include <bpf/bpf_helpers.h>
#include <bpf/bpf_core_read.h>
#include <bpf/bpf_tracing.h>
#include "stretch.h"
#ifndef K21_NO_DELAYED_DEQUEUE

// CO-RE flavours keep this source buildable with pre-6.12 vmlinux.h.
struct sched_entity___pgwt_sd { unsigned int sched_delayed : 1; } __attribute__((preserve_access_index));
struct task_struct___pgwt_sd { struct sched_entity___pgwt_sd se; } __attribute__((preserve_access_index));
#endif

// F1 (after Neon's review, killtest15/review-neon.md): kernel-call hooks accept only their own wait class; the wait-word
// pointer is cached once it is no longer the process-local one (cfg.local) and then costs ONE user read; accounting
// keeps TWO off-CPU totals on one clock (left the CPU still runnable = run-queue; left it asleep = sleep incl. the
// wake-to-run tail) next to the kernel's run_delay; 80-byte records; return address only in diagnostic mode 16.
// F3 (PostgreSQL 18 / Ubuntu builds): mode 128 = the retry probes read rbx instead of r15 (register the compiler
// chose for the timeout in WaitEventSetWait); pwrite64/pwritev hooks (attached by the loader only in mode 256) for
// builds where reads and writes share one end store; mode 64 = oracle: the loader attaches NO kernel-call hooks and
// a store probe at every site.
// K20 lifecycle: retained call starts at process exit have unobserved ends (kind66, TERMINATED).
// Kinds53/54 at coverage stop have an unknown end: their end field is the coverage boundary,
// never a return observation, end upper bound, or wait duration. Exit record50 retains store state.
// F2 (owner 2026-11-26 "run it"; Neon's review): (a) ONE ring buffer per CPU, taken from an array of maps the loader
// fills for every possible CPU (four fixed rings collided above 4 CPUs); (b) mode 32 = exact wake accounting: a SILENT
// sched_wakeup hook stamps the moment a sleeping backend becomes runnable, so the off-CPU stretch is split on one
// clock into blocked (t_out..t_wake) and run-queue (t_wake..switch-in). Records then carry flag bit4 (16) and the
// reader uses run_q = d_pre, blocked = d_slp, with no use of the kernel's run_delay.
const volatile struct { __u32 pm; __u32 mode; __u64 mwei; __u64 local; __u64 ra1, ra2; __u32 ring_bytes, reader, inject_hook, inject_every, inject_stage, inject_end; __u64 tick_ns; } cfg = {};
// F5 (run 20; Fable and Astra 2026-11-27): (1) every store record carries the probe address in its end field;
// (2) store probes re-read the wait-word pointer every time (the cached one dangles after ProcKill); (3) sites whose
// after-store address is a jump target are probed ON the store instruction and take their value from a table
// filled by the loader (atv: runtime address -> value), flag 64; (4) validation only: a witness probe on the
// after-store address emits kind 2 with the word it reads, sequence number 0, and changes no state.
// F4 gate (run 11, L2): attaching and detaching ~200 probes takes over a second on 4.18, and for that long only PART
// of the producers existed, so the stream was inconsistent. Every producer now returns at once unless gate == 1; the
// loader opens the gate after the LAST attach and closes it BEFORE the first detach, so coverage starts and ends
// for all producers together.
// The loader invokes this private uprobe synchronously. Close first, then stamp,
// within one non-preemptible BPF invocation. Every producer stamps BEFORE reading
// gate, so any admitted event is no later than stop_ns, even if it finishes later.
volatile struct { __u32 gate, bookkeeping, tracking, sync_owner; __u64 stop_ns; } coverage = {};
SEC("uprobe/coverage_control") int p_coverage_control(struct pt_regs *ctx) {
    if(ctx->di==1) { coverage.bookkeeping=1; coverage.gate=1; }
    else if(ctx->di==2) {
        // Atomic close also orders visibility on other CPUs before the stamp.
        __sync_val_compare_and_swap(&coverage.gate,1,0);
        coverage.stop_ns=bpf_ktime_get_ns();
    }
    else if(ctx->di==3) coverage.bookkeeping=0;
    else if(ctx->di==4) { coverage.sync_owner=bpf_get_current_pid_tgid()>>32; coverage.tracking=1; }
    return 0;
}
// Mandatory pid-filtered synchronisation audit, including production runs.
struct { __uint(type,BPF_MAP_TYPE_ARRAY); __uint(max_entries,1); __type(key,__u32); __type(value,__u64); } sync_calls SEC(".maps");
SEC("kprobe/synchronize_rcu") int s_sync_audit(struct pt_regs *ctx) {
    if((bpf_get_current_pid_tgid()>>32)!=coverage.sync_owner) return 0;
    __u32 k=0; __u64 *n=bpf_map_lookup_elem(&sync_calls,&k); if(n) (*n)++;
    return 0;
}
static __always_inline __u64 accounting_time(void) {
    __u64 now=bpf_ktime_get_ns(), stop=coverage.stop_ns;
    return stop && now>stop ? stop : now;
}
#define PID_MAX (1 << 22)
struct { __uint(type, BPF_MAP_TYPE_ARRAY); __uint(max_entries, PID_MAX); __type(key, __u32); __type(value, __u8); } pcls SEC(".maps");
struct bst {
    __u64 wptr, l_start, k_start, pre0, slp0, pre_cum, slp_cum, t_out, mut, t_wake;
    __u32 l_val, k_val, seq, inprobe, first, out_rq, kflag;
    __u32 l_pending, k_pending;
    // Baseline hook census is maintained for EVERY mask, not by read-status success bookkeeping.
    __u64 events[5], nonwait[2], waits[2];
    __u64 gap_start, gap_hooks, gap_waits, gap_stores, last_failure_ts;
    __u32 syscall, call_open;
    __u64 address_gap;
};
struct { __uint(type, BPF_MAP_TYPE_HASH); __uint(max_entries, 8192); __type(key, __u32); __type(value, struct bst); } bstate SEC(".maps");
struct pointer_key { __u32 pid, pad; __u64 birth; };
struct pointer_state { __u64 birth, address; __u32 state, source; }; // 0 unknown, 1 local, 2 PGPROC
struct { __uint(type,BPF_MAP_TYPE_HASH); __uint(max_entries,8192); __type(key,struct pointer_key); __type(value,struct pointer_state); } pointers SEC(".maps");
struct { __uint(type,BPF_MAP_TYPE_PERCPU_ARRAY); __uint(max_entries,5); __type(key,__u32); __type(value,__u64); } pointer_counts SEC(".maps");
struct task_struct___h { __u64 start_boottime, real_start_time; } __attribute__((preserve_access_index));
static __always_inline __u64 task_birth(struct task_struct___h *task) {
    __u64 ns=bpf_core_field_exists(task->start_boottime) ? BPF_CORE_READ(task,start_boottime) : BPF_CORE_READ(task,real_start_time);
    return ns / cfg.tick_ns;
}
static __always_inline __u64 birth(void) { return task_birth((void *)bpf_get_current_task()); }
static __always_inline void pc(__u32 key) { __u64 *n=bpf_map_lookup_elem(&pointer_counts,&key); if(n) (*n)++; }
// Linux fork copies the postmaster pointer, whose actual local target the loader
// reads before attach. Capture that inheritance BEFORE a child can run; otherwise
// pre-authentication epoll calls precede InitProcess and have an unknown address.
SEC("raw_tp/sched_process_fork") int s_fork(struct bpf_raw_tracepoint_args *ctx) {
    if(!coverage.tracking) return 0;
    struct task_struct *parent=(void *)ctx->args[0], *child=(void *)ctx->args[1];
    if(BPF_CORE_READ(parent,tgid)!=cfg.pm) return 0;
    __u32 pid=BPF_CORE_READ(child,pid);
    if(BPF_CORE_READ(child,tgid)!=pid) return 0; // Thread clones own no process pointer entry.
    struct pointer_key key={.pid=pid,.birth=task_birth((void *)child)};
    struct pointer_state v={.birth=key.birth,.address=cfg.local,.state=1,.source=3};
    if(bpf_map_update_elem(&pointers,&key,&v,BPF_ANY)) { bpf_map_delete_elem(&pointers,&key); pc(4); }
    return 0;
}
#define AT_EXIT 128
#define UNKNOWN_WORD 256 // kernel call, word unknown: NEVER a known wait
#define STORE_UNKNOWN 512 // valid word, but store ownership unknown: NEVER an exact wait
#define TERMINATED 1024 // kind66: process terminated; end field bounds return or abandonment
// Hook IDs: epoll entry, I/O entry, latch point, store, witness, diagnostic RA,
// epoll exit retry, I/O exit retry. Read stages below are part of the record ABI.
struct read_stat { __u64 events,calls,ptr_calls,word_calls,ptr_fail,word_fail,failed_events,injected,markers,recovered,unknown,eligible,nonwait,waits,gaps,gap_ns,gap_hooks,gap_waits,gap_stores,addr_unknown; };
struct { __uint(type,BPF_MAP_TYPE_PERCPU_ARRAY); __uint(max_entries,9); __type(key,__u32); __type(value,struct read_stat); } readstats SEC(".maps");
struct { __uint(type,BPF_MAP_TYPE_ARRAY); __uint(max_entries,1); __type(key,__u32); __type(value,__u64); } inject_seq SEC(".maps");
struct ring { __uint(type, BPF_MAP_TYPE_RINGBUF); __uint(max_entries, 1 << 25); };
struct { __uint(type, BPF_MAP_TYPE_ARRAY_OF_MAPS); __uint(max_entries, 256); __type(key, __u32); __array(values, struct ring); } rbs SEC(".maps");
// counters: 0 drops, 1 refused state lifetimes, 2 user-read failures, 3 wake stamp missing, 4 on-store table miss, 5 state creation attempts,
// Asleep stretches without a wake stamp are counted at index 3 (mode 32).
struct { __uint(type, BPF_MAP_TYPE_PERCPU_ARRAY); __uint(max_entries, 6); __type(key, __u32); __type(value, __u64); } cnt SEC(".maps");
struct { __uint(type, BPF_MAP_TYPE_HASH); __uint(max_entries, 256); __type(key, __u64); __type(value, __u32); } atv SEC(".maps");   // counter 4 = on-store probe hit with no table entry

// Fixed 64-byte wire record. Running totals split off-CPU time into runnable and asleep.
struct rec { __u64 ts, end, pre0, pre1, slp0, slp1; __u32 pid, val, seq; __u16 kind, flags; };
_Static_assert(sizeof(struct rec)==64,"F7 record ABI");
static __always_inline void bump(__u32 k) { __u64 *d = bpf_map_lookup_elem(&cnt, &k); if (d) (*d)++; }
static __always_inline void out(struct rec *r) {
    __u32 cpu=bpf_get_smp_processor_id(); void *rb=bpf_map_lookup_elem(&rbs,&cpu);
    if(!rb) { bump(0); return; }
    __u64 wake=BPF_RB_NO_WAKEUP;
    if(cfg.reader) {
        __u64 avail=bpf_ringbuf_query(rb,BPF_RB_AVAIL_DATA);
        if(avail<cfg.ring_bytes/4 && avail+72>=cfg.ring_bytes/4) wake=BPF_RB_FORCE_WAKEUP;
    }
    struct rec *p=bpf_ringbuf_reserve(rb,sizeof *r,0);
    if(!p) { bump(0); return; }
    *p=*r; bpf_ringbuf_submit(p,wake);
}
// Rejected non-leader producer hits, indexed by producer (see LAYOUT.txt).
// Lookup occurs ONLY on the exceptional thread path; leader work is ALU only.
struct { __uint(type,BPF_MAP_TYPE_PERCPU_ARRAY); __uint(max_entries,16); __type(key,__u32); __type(value,__u64); } thread_counts SEC(".maps");
static __always_inline int thread_ignored(__u64 id,__u32 producer) {
#ifndef K21_MUTANT_THREADS
    if((__u32)id != id>>32) {
        __u64 *n=bpf_map_lookup_elem(&thread_counts,&producer); if(n) (*n)++;
        return 1;
    }
#endif
    return 0;
}
// State of the CURRENT process if it is a backend of the traced postmaster, else NULL.
static __always_inline struct bst *cur_created(__u32 pid, int *created) {
    __u32 idx = pid & (PID_MAX - 1); __u8 *c = bpf_map_lookup_elem(&pcls, &idx);
    if (!c) return 0;
    if (*c == 2) return 0;
    if (*c == 3) return 0; // refused for this lifetime; no creation retry
    if (*c == 0) {
        struct task_struct *t = (struct task_struct *)bpf_get_current_task();
        if (BPF_CORE_READ(t, real_parent, tgid) != cfg.pm) { *c = 2; return 0; }
        struct bst z = {}; z.first = 1;
        // Creation only: fork/assignment producers and the loader seed this map.
        // The owning task cannot run an assignment concurrently with cur().
        struct pointer_key key={.pid=pid,.birth=birth()};
        struct pointer_state *ps=bpf_map_lookup_elem(&pointers,&key);
        bump(5); // creation only, never on an admitted/refused hot call
        if(!ps || ps->birth!=key.birth || (ps->state!=1 && ps->state!=2) || !ps->address) {
            *c=3; bump(1);
            struct rec r={.ts=accounting_time(),.pid=pid,.val=2,.seq=1,.kind=65,.flags=(__u16)(8|((cfg.mode&32) ? 16 : 0))};
            out(&r); return 0;
        }
        z.wptr=ps->address;
        if (bpf_map_update_elem(&bstate, &pid, &z, BPF_NOEXIST)) {
            *c=3; bump(1);
            // Kind 65 is a terminal refusal for this lifetime. It owns sequence 1
            // and the first flag even though no bst could be allocated.
            struct rec r={.ts=accounting_time(),.pid=pid,.val=1,.seq=1,.kind=65,.flags=(__u16)(8|((cfg.mode&32) ? 16 : 0))};
            out(&r); return 0;
        }
        *c = 1;
        if(created) *created=1;
    }
    return bpf_map_lookup_elem(&bstate, &pid);
}
#define cur(pid) cur_created(pid,0)
static __always_inline void close_address_gap(struct bst *e,__u32 pid,__u64 now,__u32 reason);
static __always_inline int assigned(__u64 address) {
    if(!coverage.tracking) return 0;
    struct task_struct *task=(struct task_struct *)bpf_get_current_task();
    if(BPF_CORE_READ(task,real_parent,tgid)!=cfg.pm) return 0;
    __u64 id=bpf_get_current_pid_tgid(); if(thread_ignored(id,10)) return 0; __u32 pid=id>>32;
    struct pointer_key key={.pid=pid,.birth=birth()};
    struct pointer_state v={.birth=key.birth,.address=address,.state=address==cfg.local ? 1 : address ? 2 : 0,.source=1};
    if(bpf_map_update_elem(&pointers,&key,&v,BPF_ANY)) {
        bpf_map_delete_elem(&pointers,&key); address=0; pc(4);
    } else pc(v.state);
    // Lifecycle only: refresh state already acquired by the ordinary hooks.
    // No state is created here; cur() imports the lifecycle map on creation.
    struct bst *e=bpf_map_lookup_elem(&bstate,&pid);
    if(e) {
        if(!address && !e->address_gap) e->address_gap=accounting_time();
        else if(address && e->address_gap) close_address_gap(e,pid,accounting_time(),1);
        e->wptr=address;
    }
    return 0;
}
SEC("uprobe/ptr_di") int p_ptr_di(struct pt_regs *ctx) { return assigned(ctx->di); }
SEC("uprobe/ptr_ax") int p_ptr_ax(struct pt_regs *ctx) { return assigned(ctx->ax); }
SEC("uprobe/ptr_cx") int p_ptr_cx(struct pt_regs *ctx) { return assigned(ctx->cx); }
SEC("uprobe/ptr_si") int p_ptr_si(struct pt_regs *ctx) { return assigned(ctx->si); }
SEC("uprobe/ptr_dx") int p_ptr_dx(struct pt_regs *ctx) { return assigned(ctx->dx); }
// Accounting snapshot; always taken right next to the clock read it belongs to.
struct acct { __u64 pre, slp; };
static __always_inline void snap(struct bst *e, struct acct *a) {
    a->pre = e->pre_cum; a->slp = e->slp_cum;
}
static __always_inline void emit(struct bst *e, __u32 pid, __u16 kind, __u32 val, __u64 ts, __u64 end,
                                 __u64 pre0, __u64 slp0, struct acct *a1, __u16 xflags) {
    struct rec r = {ts, end, pre0, a1->pre, slp0, a1->slp, pid, val, ++e->seq, kind, (__u16)(xflags | (e->first ? 8 : 0) | ((cfg.mode & 32) ? 16 : 0))};
    e->first = 0;
    out(&r);
}
static __always_inline void point(struct bst *e, __u32 pid, __u16 kind, __u32 val, __u64 now) {
    struct acct a; snap(e, &a);
    emit(e, pid, kind, val, now, now, a.pre, a.slp, &a, 0);
}
// 66: end unobserved; end is an upper bound, never an observed return.
// 67: entry unobserved; val identifies the exiting syscall.
static __always_inline void close_unobserved(struct bst *e,__u32 pid,__u64 now,__u16 reason) {
    struct acct a; snap(e,&a);
    __u16 lf=0,kf=0;
#ifndef K20_MUTANT_FLAGS
    lf=(e->inprobe==2 ? STORE_UNKNOWN : 0);
    kf=e->kflag | (e->inprobe==2 ? STORE_UNKNOWN : 0);
#endif
    if(e->l_start) emit(e,pid,66,e->l_val,e->l_start,now,e->pre0,e->slp0,&a,32|reason|lf|(e->l_pending ? UNKNOWN_WORD : 0));
    if(e->k_start) emit(e,pid,66,e->k_val,e->k_start,now,e->pre0,e->slp0,&a,32|reason|kf|(e->k_pending ? UNKNOWN_WORD : 0));
    e->l_start=0; e->k_start=0; e->l_pending=0; e->k_pending=0; e->call_open=0;
}
static __always_inline void call_entry(struct bst *e,__u32 pid,__u32 call,__u64 now) {
#ifndef K19_MUTANT_MERGE
    if(e->call_open) close_unobserved(e,pid,now,0);
#endif
    e->call_open=1; e->syscall=call;
}
static __always_inline void call_exit(struct bst *e,__u32 pid,__u32 call,__u64 now,int created) {
#ifndef K20_MUTANT_MISMATCH
    if(e->call_open && e->syscall!=call) {
        close_unobserved(e,pid,now,0);
        point(e,pid,67,call,now);
    } else
#endif
    if(!e->call_open && !created) point(e,pid,67,call,now);
    e->call_open=0;
}
// Same-task user-mode execution proves the earlier kernel invocation ended.
// Use each probe's existing admitted state and timestamp, before ANY point/read.
static __always_inline void user_hit(struct bst *e,__u32 pid,__u64 now) {
#ifndef K20_MUTANT_PROBE
    if(e->call_open) close_unobserved(e,pid,now,0);
#endif
}
static __always_inline void end_at_process_exit(struct bst *e,__u32 pid,__u64 now) {
#ifndef K20_MUTANT_EXIT
    close_unobserved(e,pid,now,TERMINATED);
#else
    struct acct a; snap(e,&a);
    if(e->l_start) emit(e,pid,51,e->l_val,e->l_start,now,e->pre0,e->slp0,&a,0);
    if(e->k_start) emit(e,pid,52,e->k_val,e->k_start,now,e->pre0,e->slp0,&a,0);
#endif
}
// 68: one lost-address extent. No per-call failure or invented word.
static __always_inline void close_address_gap(struct bst *e,__u32 pid,__u64 now,__u32 reason) {
    if(!e->address_gap) return;
    struct acct a; snap(e,&a);
    emit(e,pid,68,reason,e->address_gap,now,a.pre,a.slp,&a,0);
    e->address_gap=0;
}

// Kind 60: failure only. No PF_EXITING bit: these hooks precede do_exit.
// val=hook | stage<<8 | injected<<17; ts=failure ns, end=failed address;
// pre0=signed errno, pre1=test ordinal or task birth,
// slp0=store state in bits 0..7 | syscall<<8 | hook ordinal<<20; slp1=cached pointer.
// Calls in READSTAT count FAILED helper calls only; success has no stats-map lookup/update.
static __always_inline struct read_stat *rs(__u32 hook) { return bpf_map_lookup_elem(&readstats,&hook); }
static __always_inline int read_one(struct bst *e,__u32 pid,__u32 hook,__u32 stage,
                                   void *dst,__u32 size,__u64 address,__u64 event_ts) {
    int pointer=(stage==1 || stage==3), injected=0, read_done=0, rc=0; __u64 ordinal=0;
    if(stage==7) { rc=-61; goto failed; } // address unknown; no user read attempted
    // Test-only: identify an ACTUAL zero-valued end store before forcing its status
    // to fail. A merely stale prior inprobe=1 is insufficient to select wait ends.
    if(cfg.inject_end && cfg.inject_hook==hook && stage==4) {
        rc=bpf_probe_read_user(dst,size,(void *)address);
        if(rc) goto failed;
        read_done=1;
        if(e->inprobe!=1 || *(__u32 *)dst!=0) return 0;
    }
    if(cfg.inject_every && cfg.inject_hook==hook && (!cfg.inject_stage || cfg.inject_stage==stage)
       && (!cfg.inject_end || e->inprobe==1)) {
        __u32 key=0; __u64 *n=bpf_map_lookup_elem(&inject_seq,&key);
        if(n) { ordinal=__sync_fetch_and_add(n,1)+1; injected=(ordinal % cfg.inject_every)==0; }
        struct read_stat *st=rs(hook); if(st) st->eligible++;
    }
    rc=injected ? -14 : read_done ? 0 : bpf_probe_read_user(dst,size,(void *)address);
    if(!rc) return 0; // only additional operation on a successful, non-test read
failed:
    bump(2);
    struct read_stat *st=rs(hook);
    if(st) {
        if(stage==7) st->addr_unknown++; else { st->calls++; if(pointer) { st->ptr_calls++; st->ptr_fail++; } else { st->word_calls++; st->word_fail++; } }
        if(injected) st->injected++;
        if(hook<7) { st->failed_events++; st->markers++; }
    }
    if(hook>=7) return rc; // continuation of the entry event, not a second marker
    __u64 now=event_ts; e->last_failure_ts=now;
    // Keep task birth on REAL failures, in the compact record. It distinguishes a first
    // observed read after late attachment from a first read of a newly forked backend.
    __u64 detail=ordinal ? ordinal : BPF_CORE_READ((struct task_struct *)bpf_get_current_task(),start_time);
    struct rec r={.ts=now,.end=address,.pre0=(__u64)(__s64)rc,.pre1=detail,
        .slp0=e->inprobe|((__u64)e->syscall<<8)|((hook<=2 ? e->events[hook-1] : 0)<<20),.slp1=e->wptr,
        .pid=pid,.val=hook|(stage<<8)|(injected<<17)|((injected && cfg.inject_end) ? 1<<18 : 0)|(!ordinal ? 1<<19 : 0),.seq=++e->seq,.kind=60,
        .flags=(__u16)((e->first ? 8 : 0)|((cfg.mode&32) ? 16 : 0))};
    e->first=0; out(&r); return rc;
}
static __always_inline int read_word(struct bst *e,__u32 pid,__u32 hook,int fresh,__u32 *value,__u64 event_ts) {
    // Cached at creation and refreshed only by lifecycle probes.
    if(!e->wptr) { if(!e->address_gap) e->address_gap=event_ts; return -61; }
    close_address_gap(e,pid,event_ts,1);
    return read_one(e,pid,hook,fresh ? 4 : 2,value,4,e->wptr,event_ts);
}
// Validation only: a distinct caller-continuation probe observes the cache
// AFTER reset has returned, including when the reset tracker is deliberately absent.
// Kind 64 has no wait sequence; end=actual cached address, pre0=expected local.
SEC("uprobe/reset_check") int p_reset_check(struct pt_regs *ctx) {
    __u64 entry_ts=bpf_ktime_get_ns();
    if(!coverage.gate) return 0;
    struct task_struct *task=(struct task_struct *)bpf_get_current_task();
    if(BPF_CORE_READ(task,real_parent,tgid)!=cfg.pm) return 0;
    __u64 id=bpf_get_current_pid_tgid(); if(thread_ignored(id,11)) return 0; __u32 pid=id>>32;
    struct pointer_key key={.pid=pid,.birth=birth()};
    struct pointer_state *ps=bpf_map_lookup_elem(&pointers,&key);
    __u64 now=entry_ts;
    struct rec r={.ts=now,.end=ps ? ps->address : 0,.pre0=cfg.local,.pre1=birth(),
        .pid=pid,.val=ps && ps->birth==birth() ? ps->state : 0,.kind=64,.flags=(cfg.mode&32) ? 16 : 0};
    out(&r); return 0;
}
// Failure extents are durable even on exit/detach. Exact lost wait count is unavailable;
// record observed hooks/uncertain intervals and failed stores instead of inventing it.
static __always_inline void close_gap(struct bst *e,__u32 pid,__u32 reason,__u64 now) {
    if(!e->gap_start) return;
    struct rec r={.ts=e->gap_start,.end=now,.pre0=e->gap_hooks,.pre1=e->gap_waits,.slp0=e->gap_stores,
        .pid=pid,.val=reason,.seq=++e->seq,.kind=61,.flags=(__u16)((e->first ? 8 : 0)|((cfg.mode&32) ? 16 : 0))};
    struct read_stat *st=rs(4);
    if(st) { st->gaps++; st->gap_ns+=now-e->gap_start; st->gap_hooks+=e->gap_hooks; st->gap_waits+=e->gap_waits; st->gap_stores+=e->gap_stores; }
    e->first=0; out(&r); e->gap_start=0; e->gap_hooks=0; e->gap_waits=0; e->gap_stores=0;
}
// Fold the ordinary baseline census only at process exit; loader folds survivors at detach.
static __always_inline void census(struct bst *e) {
#pragma unroll
    for(int i=0;i<5;i++) {
        struct read_stat *st=rs(i+1);
        if(st) { st->events+=e->events[i]; if(i<2) { st->nonwait+=e->nonwait[i]; st->waits+=e->waits[i]; } }
    }
}

// ---- latch waits: epoll_wait
SEC("fentry/__x64_sys_epoll_wait") int BPF_PROG(f_epoll_in, struct pt_regs *regs) {
    __u64 entry_ts=bpf_ktime_get_ns();
    if (!coverage.gate) return 0;
    __u64 id=bpf_get_current_pid_tgid(); if(thread_ignored(id,0)) return 0; __u32 pid=id>>32; struct bst *e = cur(pid);
    if (!e) return 0;
    e->events[0]++; call_entry(e,pid,232,entry_ts);
    if(e->l_start || e->inprobe==1) { e->nonwait[0]++; return 0; } if(e->gap_start) e->gap_hooks++;
    struct acct a={};
    __u32 v=0; int rc=read_word(e,pid,1,0,&v,entry_ts);
    if(rc==-61) { e->nonwait[0]++; return 0; }
    if(!rc && !v) { e->nonwait[0]++; return 0; }
    if(!rc) e->waits[0]++;
    if(e->gap_start) e->gap_waits++;
    snap(e,&a);
    e->l_pending=!!rc;
    e->l_val = rc ? 0 : v; e->pre0 = a.pre; e->slp0 = a.slp; e->l_start = entry_ts;
    return 0;
}
SEC("fexit/__x64_sys_epoll_wait") int BPF_PROG(f_epoll_out, struct pt_regs *regs, long ret) {
    __u64 entry_ts=bpf_ktime_get_ns();
    if (!coverage.gate) return 0;
    __u64 now = entry_ts; __u64 id=bpf_get_current_pid_tgid(); if(thread_ignored(id,1)) return 0; __u32 pid=id>>32; int created=0; struct bst *e = cur_created(pid,&created);
    if(!e) return 0;
    call_exit(e,pid,232,now,created);
    if (!e->l_start) { return 0; }
    struct acct a; snap(e, &a);
    __u16 flags=(e->inprobe==2 ? STORE_UNKNOWN : 0);
    if(e->l_pending) {
        __u32 v=0; int rc=read_word(e,pid,7,0,&v,entry_ts); struct read_stat *st=rs(7);
        if(rc) { flags|=UNKNOWN_WORD; if(st) st->unknown++; }
        else { e->l_val=v; flags|=AT_EXIT; if(st) { if(v) st->recovered++; else st->nonwait++; } }
        e->l_pending=0;
        if(!rc && !v) { emit(e,pid,62,v,e->l_start,now,e->pre0,e->slp0,&a,0); e->l_start=0; return 0; }
    }
    emit(e, pid, 20, e->l_val, e->l_start, now, e->pre0, e->slp0, &a, flags); e->l_start = 0;
    return 0;
}
// ---- kernel-call waits recognised by the wait word at entry (file reads here: pread64, preadv)
static __always_inline int k_in(struct pt_regs *regs, __u32 call) {
    __u64 entry_ts=bpf_ktime_get_ns();
    if (!coverage.gate) return 0;
    __u64 id=bpf_get_current_pid_tgid(); if(thread_ignored(id,2)) return 0; __u32 pid=id>>32; struct bst *e = cur(pid);
    if (!e) return 0;
    e->events[1]++; call_entry(e,pid,call,entry_ts);
    if(e->inprobe==1) { e->nonwait[1]++; return 0; } if(e->gap_start) e->gap_hooks++;
    struct acct a={};
    __u32 v=0; int rc=read_word(e,pid,2,0,&v,entry_ts);
    if(rc==-61) { e->nonwait[1]++; return 0; }
    e->k_pending=!!rc;
    if (!rc && (v >> 24) != 0x0a) { e->nonwait[1]++; return 0; }
    if(!rc) e->waits[1]++;
    if(e->gap_start) e->gap_waits++;        // only a wait of the I/O class belongs to a file read (Neon, review item 1)
    e->kflag = (e->inprobe==2 ? STORE_UNKNOWN : 0);
    if (cfg.mode & 16) {
        __u64 sp=0,ra=0;
        int kr=bpf_probe_read_kernel(&sp,8,&regs->sp);
        if(!kr) {
            int rr;
            rr=read_one(e,pid,6,6,&ra,8,sp,entry_ts);
            if(!rr) e->kflag|=(ra==cfg.ra1 || ra==cfg.ra2) ? 4 : 0;
        }
    }
    snap(e,&a);
    e->k_val = rc ? 0 : v; e->pre0 = a.pre; e->slp0 = a.slp; e->k_start = entry_ts;
    return 0;
}
static __always_inline int k_out(__u32 call) {
    __u64 entry_ts=bpf_ktime_get_ns();
    if (!coverage.gate) return 0;
    __u64 now = entry_ts; __u64 id=bpf_get_current_pid_tgid(); if(thread_ignored(id,3)) return 0; __u32 pid=id>>32; int created=0; struct bst *e = cur_created(pid,&created);
    if(!e) return 0;
    call_exit(e,pid,call,now,created);
    if (!e->k_start) { return 0; }
    struct acct a; snap(e, &a);
    if(e->k_pending) {
        __u32 v=0; int rc=read_word(e,pid,8,0,&v,entry_ts); struct read_stat *st=rs(8);
        if(rc) { e->kflag|=UNKNOWN_WORD; if(st) st->unknown++; }
        else { e->k_val=v; e->kflag|=AT_EXIT; if(st) { if((v>>24)==0x0a) st->recovered++; else st->nonwait++; } }
        e->k_pending=0;
        if(!rc && (v>>24)!=0x0a) { emit(e,pid,63,v,e->k_start,now,e->pre0,e->slp0,&a,0); e->k_start=0; return 0; }
    }
    emit(e, pid, 22, e->k_val, e->k_start, now, e->pre0, e->slp0, &a, (__u16)e->kflag); e->k_start = 0;
    return 0;
}
SEC("fentry/__x64_sys_pread64") int BPF_PROG(f_pread_in, struct pt_regs *regs) { return k_in(regs,17); }
SEC("fexit/__x64_sys_pread64") int BPF_PROG(f_pread_out, struct pt_regs *regs, long ret) { return k_out(17); }
SEC("fentry/__x64_sys_preadv") int BPF_PROG(f_preadv_in, struct pt_regs *regs) { return k_in(regs,295); }
SEC("fexit/__x64_sys_preadv") int BPF_PROG(f_preadv_out, struct pt_regs *regs, long ret) { return k_out(295); }
SEC("fentry/__x64_sys_pwrite64") int BPF_PROG(f_pwrite_in, struct pt_regs *regs) { return k_in(regs,18); }
SEC("fexit/__x64_sys_pwrite64") int BPF_PROG(f_pwrite_out, struct pt_regs *regs, long ret) { return k_out(18); }
SEC("fentry/__x64_sys_pwritev") int BPF_PROG(f_pwritev_in, struct pt_regs *regs) { return k_in(regs,296); }
SEC("fexit/__x64_sys_pwritev") int BPF_PROG(f_pwritev_out, struct pt_regs *regs, long ret) { return k_out(296); }
// PostgreSQL 18 io_method=io_uring: every submit is one io_uring_enter call inside an I/O-class wait (mode 512)
SEC("fentry/__x64_sys_io_uring_enter") int BPF_PROG(f_uring_in, struct pt_regs *regs) { return k_in(regs,426); }
SEC("fexit/__x64_sys_io_uring_enter") int BPF_PROG(f_uring_out, struct pt_regs *regs, long ret) { return k_out(426); }
// ---- cold latch paths and the remaining store sites
SEC("uprobe/c1") int p_retry1(struct pt_regs *ctx) {
    __u64 entry_ts=bpf_ktime_get_ns();
    if (!coverage.gate) return 0;
    __u64 id=bpf_get_current_pid_tgid(); if(thread_ignored(id,4)) return 0; __u32 pid=id>>32; struct bst *e = cur(pid);
    if(e) user_hit(e,pid,entry_ts);
    volatile long t15 = (long)ctx->r15, tbx = (long)ctx->bx; long t = (cfg.mode & 128) ? tbx : t15;   // both read at fixed offsets (verifier)
    if (e && t < 0) point(e, pid, 30, 0, entry_ts);
    return 0;
}
SEC("uprobe/c2") int p_retry2(struct pt_regs *ctx) {
    __u64 entry_ts=bpf_ktime_get_ns();
    if (!coverage.gate) return 0;
    __u64 id=bpf_get_current_pid_tgid(); if(thread_ignored(id,5)) return 0; __u32 pid=id>>32; struct bst *e = cur(pid);
    if(e) user_hit(e,pid,entry_ts);
    volatile long t15 = (long)ctx->r15, tbx = (long)ctx->bx; long t = (cfg.mode & 128) ? tbx : t15;   // both read at fixed offsets (verifier)
    if (e) point(e, pid, t > 0 ? 30 : 31, 0, entry_ts);
    return 0;
}
SEC("uprobe/c3") int p_latch(struct pt_regs *ctx) {
    __u64 entry_ts=bpf_ktime_get_ns();
    if (!coverage.gate) return 0;
    __u64 id=bpf_get_current_pid_tgid(); if(thread_ignored(id,6)) return 0; __u32 pid=id>>32; struct bst *e = cur(pid);
    if(e) user_hit(e,pid,entry_ts);
    if (e) { e->events[2]++; __u32 v=0; if(!read_word(e,pid,3,0,&v,entry_ts)) point(e,pid,32,v,entry_ts); }
    return 0;
}
SEC("uprobe/s") int p_store(struct pt_regs *ctx) {
    __u64 entry_ts=bpf_ktime_get_ns();
    if (!coverage.gate) return 0;
    __u64 id=bpf_get_current_pid_tgid(); if(thread_ignored(id,7)) return 0; __u32 pid=id>>32; struct bst *e = cur(pid);
    if(e) user_hit(e,pid,entry_ts);
    if (!e) return 0;
    e->events[3]++;
    __u32 v=0; int rc=read_word(e,pid,4,1,&v,entry_ts);
    if(rc==-61) { e->inprobe=2; return 0; }
    if(rc) {
        if(!e->gap_start) e->gap_start=e->last_failure_ts;
        e->gap_stores++; e->inprobe=2; return 0;
    }
    close_gap(e,pid,1,entry_ts); e->inprobe = v ? 1 : 0;
    { struct acct a; __u64 now = entry_ts; snap(e, &a); emit(e, pid, 1, v, now, PT_REGS_IP(ctx), a.pre, a.slp, &a, 0); }
    return 0;
}
SEC("uprobe/a") int p_store_at(struct pt_regs *ctx) {       // ON the store instruction: fires just before it executes
    __u64 entry_ts=bpf_ktime_get_ns();
    if (!coverage.gate) return 0;
    __u64 id=bpf_get_current_pid_tgid(); if(thread_ignored(id,8)) return 0; __u32 pid=id>>32; struct bst *e = cur(pid);
    if(e) user_hit(e,pid,entry_ts);
    if (!e) return 0;
    __u64 ip = PT_REGS_IP(ctx); __u32 *tv = bpf_map_lookup_elem(&atv, &ip);
    if (!tv) { bump(4); return 0; }
    __u32 v = *tv; close_gap(e,pid,1,entry_ts); e->inprobe = v ? 1 : 0;
    struct acct a; __u64 now = entry_ts; snap(e, &a); emit(e, pid, 1, v, now, ip, a.pre, a.slp, &a, 64);
    return 0;
}
SEC("uprobe/w") int p_wit(struct pt_regs *ctx) {            // validation only: the after-store address of such a site
    __u64 entry_ts=bpf_ktime_get_ns();
    if (!coverage.gate) return 0;
    __u64 id=bpf_get_current_pid_tgid(); if(thread_ignored(id,9)) return 0; __u32 pid=id>>32; struct bst *e = cur(pid);
    if(e) user_hit(e,pid,entry_ts);
    if (!e) return 0;
    e->events[4]++;
    __u32 v=0; __u64 now=entry_ts;
    if(read_word(e,pid,5,1,&v,entry_ts)) return 0;
    struct rec r={.ts=now,.end=PT_REGS_IP(ctx),.pid=pid,.val=v,.kind=2}; out(&r);
    return 0;
}
// ---- scheduler: silent accumulator (always), full evidence when cfg.mode & 1
static __always_inline struct bst *known(__u32 pid) {
    __u32 idx = pid & (PID_MAX - 1); __u8 *c = bpf_map_lookup_elem(&pcls, &idx);
    return (c && *c==1) ? bpf_map_lookup_elem(&bstate,&pid) : 0;
}
SEC("raw_tp/sched_switch") int s_switch(struct bpf_raw_tracepoint_args *ctx) {
    if (!coverage.bookkeeping) return 0;
    struct task_struct *prev = (struct task_struct *)ctx->args[1], *next = (struct task_struct *)ctx->args[2];
    __u32 pp = BPF_CORE_READ(prev, pid), np = BPF_CORE_READ(next, pid);
    __u64 now=0; // Read the clock only after finding a tracked backend.
    struct bst *ep = known(pp), *en = known(np);
    if (ep) {
        if (!now) now = accounting_time();
        ep->t_out = now; ep->t_wake = 0; ep->out_rq = BPF_CORE_READ(prev, on_rq) ? 1 : 0;
#ifndef K21_NO_DELAYED_DEQUEUE
        struct task_struct___pgwt_sd *sd = (void *)prev;
        if (bpf_core_field_exists(sd->se.sched_delayed) &&
            BPF_CORE_READ_BITFIELD_PROBED(sd, se.sched_delayed)) ep->out_rq = 0;
#endif
        if (cfg.mode & 1) { struct rec r = {now, now, 0, 0, 0, 0, pp, 0, 0, 40, (__u16)ep->out_rq}; out(&r); }
    }
    if (en) {
        if (!now) now = accounting_time();
        if (en->t_out) {
            __u64 duration=stretch_ns(now,en->t_out);
            if (duration && !((cfg.mode & 2) && (++en->mut % 50) == 0)) {
                __u64 tw = en->t_wake;
                if (en->out_rq) en->pre_cum += duration;
                else if ((cfg.mode & 32) && tw >= en->t_out && tw <= now) { en->slp_cum += tw - en->t_out; en->pre_cum += now - tw; }
                else { en->slp_cum += duration; if ((cfg.mode & 32) && !tw) bump(3); }
            }
            en->t_out = 0; en->t_wake = 0;
        }
        if (cfg.mode & 1) { struct rec r = {now, now, 0, 0, 0, 0, np, 0, 0, 41, 0}; out(&r); }
    }
    return 0;
}
SEC("raw_tp/sched_wakeup") int s_wakeup(struct bpf_raw_tracepoint_args *ctx) {
    if (!coverage.bookkeeping || !(cfg.mode & 33)) return 0;
    __u64 now;
    struct task_struct *p = (struct task_struct *)ctx->args[0]; __u32 pid = BPF_CORE_READ(p, pid);
    struct bst *e = known(pid);
    if (!e) return 0;
    now=accounting_time();
    // Only the FIRST wakeup of a backend that left the CPU asleep counts; the kernel fires this under the run-queue
    // lock after the task is fully switched out, so it cannot overtake the switch-out stamp or the switch-in.
    if ((cfg.mode & 32) && e->t_out && !e->out_rq && !e->t_wake) e->t_wake = now;
    if (cfg.mode & 1) { struct rec r = {now, now, 0, 0, 0, 0, pid, 0, 0, 42, 0}; out(&r); }
    return 0;
}
// ---- lifecycle: a process exit clears the class byte and, for a backend, emits a final record and frees its state
SEC("raw_tp/sched_process_exit") int s_exit(struct bpf_raw_tracepoint_args *ctx) {
    __u64 entry_ts=bpf_ktime_get_ns();
    __u64 id=bpf_get_current_pid_tgid();
    if((__u32)id != id>>32) { thread_ignored(id,12); return 0; }
    __u32 pid=id>>32;
    struct pointer_key key={.pid=pid,.birth=birth()};
    bpf_map_delete_elem(&pointers,&key);
    // Once coverage is closed, retain state for the loader's census/open-at-stop
    // snapshot. Deleting/retiring it here loses a successful hook's terminal record.
    if (!coverage.gate) return 0;
    __u32 idx = pid & (PID_MAX - 1); __u8 *c = bpf_map_lookup_elem(&pcls, &idx);
    if (!c) return 0;
    if (*c == 1) {
        struct bst *e=bpf_map_lookup_elem(&bstate,&pid);
        if (e) {   // A retained start supplies no return observation.
            if (e->l_start || e->k_start) end_at_process_exit(e,pid,entry_ts);
            close_address_gap(e,pid,entry_ts,2); close_gap(e,pid,2,entry_ts); census(e);
            point(e, pid, 50, e->inprobe,entry_ts); bpf_map_delete_elem(&bstate, &pid);
        }


    }
    *c = 0;
    return 0;
}
char LICENSE[] SEC("license") = "GPL";
