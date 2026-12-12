// F8 PR0-J3 test candidate. Fixed hash state, 64-byte records and tracked addresses.
// P8 adaptation uses R1 with K16_THREADS workers (K16_READER=1).
// Mutants, injection, capacity overrides and diagnostic modes require K16G_TEST=1.
#define _GNU_SOURCE
#include <bpf/libbpf.h>
#include <bpf/bpf.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/syscall.h>
#include <linux/bpf.h>
#include <time.h>
#include <pthread.h>
#include <sched.h>
#include <sys/mman.h>
#include <sys/epoll.h>
#include <errno.h>
#include <dirent.h>
#include <stdint.h>
#include <fcntl.h>
#include <sys/stat.h>
#include <limits.h>
#include <gelf.h>
#include <sys/utsname.h>
#include <stddef.h>
/* P8 integration derived from frozen F8 PR0-J3 k22.c, whose attribution and
 * capture/attachment/terminal logic are retained below. Container operations
 * implement pure-checkpoint-v1 r4; the original loader remains frozen. */
#include "pure_capture_checkpoint.h"
#include <zlib.h>
static pgwt_cp_writer *p8_writer;
static pthread_mutex_t p8_drain_mutex=PTHREAD_MUTEX_INITIALIZER;
static unsigned char p8_pending[65536];
static size_t p8_pending_bytes;
static int p8_emit(const void *,size_t);
static int p8_open(struct bpf_object *,int,unsigned,const char *,const char *);
static int p8_tick(void);
static void p8_destroy(void);
static int p8_barrier_outer=-1;
static int p8_object_fd=-1,p8_table_fd=-1;
static unsigned p8_ncpu,p8_nprograms;
static unsigned p8_cpu_ids[256],p8_cpu_rank[256];
static unsigned p8_identity_status,p8_identity_checked,p8_barrier_inventory_status;
static unsigned long p8_interval_ms=1000;
static unsigned p8_no_barrier;
/* Private outer map: this loader is its only writer. Held inner FDs keep these
 * identities alive; never read ARRAY_OF_MAPS while recording (EL8 lookup RCU). */
static unsigned p8_installed_ring[256],p8_barrier_ring;
static const char *p8_path;
static int p8_dir=-1;
static struct stat p8_identity;
static uint64_t p8_written;
static uLong p8_written_crc;
static unsigned long p8_barrier_ns,p8_fsync_ns,p8_directory_ns;
/* Main-thread attempt instrumentation only; no new writer operation or clock
 * evidence. Intervals 6/7/8 are the writer's existing evidence/encode boundaries. */
static unsigned long p8_drain_wait_ns,p8_target_drain_ns;
static unsigned long p8_evidence_ns,p8_encode_write_ns;
static uint64_t p8_phase_stamp;
static struct bpf_program *p8_attached[4096];
static unsigned p8_nattached;
static void p8_note_program(struct bpf_program *bp,struct bpf_link *link)
{
    if (!link || libbpf_get_error(link)) return;
    for (unsigned i=0;i<p8_nattached;++i) {
        if (p8_attached[i]==bp) return;
    }
    if (p8_nattached<4096) p8_attached[p8_nattached++]=bp;
}
static struct bpf_link *p8_attach(struct bpf_program *bp)
{
    struct bpf_link *link=bpf_program__attach(bp);
    p8_note_program(bp,link);
    return link;
}
static struct bpf_link *p8_uprobe(struct bpf_program *bp,bool ret,pid_t pid,const char *path,size_t offset)
{
    struct bpf_link *link=bpf_program__attach_uprobe(bp,ret,pid,path,offset);
    p8_note_program(bp,link);
    return link;
}
#define bpf_program__attach p8_attach
#define bpf_program__attach_uprobe p8_uprobe
/* mirror of struct bst in k15.bpf.c (state of one backend) */
struct bst {
    unsigned long wptr, l_start, k_start, pre0, slp0, pre_cum, slp_cum, t_out, mut, t_wake;
    unsigned l_val, k_val, seq, inprobe, first, out_rq, kflag;
    unsigned l_pending,k_pending;
    unsigned long events[5],nonwait[2],waits[2],gap_start,gap_hooks,gap_waits,gap_stores,last_failure_ts;
    unsigned syscall,call_open;
    unsigned long address_gap;
};
static int ring_create(unsigned size) {
    /* raw syscall: the libbpf call for this was renamed between 0.5 and 1.x */
    union bpf_attr a;
    memset(&a, 0, sizeof a);
    a.map_type = BPF_MAP_TYPE_RINGBUF;
    a.max_entries = size;
    return (int)syscall(__NR_bpf, BPF_MAP_CREATE, &a, sizeof a);
}
static int sync_audit_fd=-1;
static int audit_observable=1;
static int quiesce(int outer,int inner) {
    /* x86 possible CPUs include 0: the first ring key also addresses the
     * single-entry sync_calls audit map at key 0. */
    unsigned key=p8_cpu_ids[0];
    unsigned long before=0,after=0;
    if(sync_audit_fd>=0 && bpf_map_lookup_elem(sync_audit_fd,&key,&before)) return -1;
    // BPF_MAP_UPDATE_ELEM on a map-in-map waits in synchronize_rcu (EL8
    // backport and upstream 5.14/6.8/6.12). Reuse the SAME live ring.
    if(bpf_map_update_elem(outer,&key,&inner,BPF_ANY)) {
        perror("DETACH_RCU");
        return -1;
    }
    if(sync_audit_fd>=0 && !audit_observable) {
        puts("DETACH_RCU_AUDIT UNOBSERVABLE function_tracing_off");
    }
    if(sync_audit_fd>=0 && audit_observable) {
        if(bpf_map_lookup_elem(sync_audit_fd,&key,&after) || after<=before) {
            fprintf(stderr,"DETACH_RCU_AUDIT FAIL before=%lu after=%lu\n",before,after);
            return -1;
        }
        printf("DETACH_RCU_AUDIT PASS synchronize_rcu_calls=%lu\n",after-before);
    }
    puts("DETACH_RCU PASS mechanism=map-in-map-update");
    return 0;
}
static volatile int stop;
static void on_int(int s) {
    (void)s;
    stop = 1;
}
static int gate_fd = -1;
struct coverage_state {
    unsigned gate, bookkeeping, tracking, pad;
    unsigned long stop_ns;
};
// The uprobe is restricted to this loader PID and this executable's marker.
__attribute__((noinline)) void coverage_control(unsigned action) {
    __asm__ volatile("" : : "r"(action) : "memory");
}
static unsigned long control_offset(void) {
    if(elf_version(EV_CURRENT)==EV_NONE) return 0;
    int fd=open("/proc/self/exe",O_RDONLY);
    if(fd<0) return 0;
    Elf *elf=elf_begin(fd,ELF_C_READ,NULL);
    Elf_Scn *scn=NULL;
    unsigned long off=0;
    if(elf) while((scn=elf_nextscn(elf,scn))) {
        GElf_Shdr sh;
        if(!gelf_getshdr(scn,&sh) || sh.sh_type!=SHT_SYMTAB) continue;
        Elf_Data *data=elf_getdata(scn,NULL);
        for(size_t i=0;data && i<sh.sh_size/sh.sh_entsize;i++) {
            GElf_Sym sym;
            if(!gelf_getsym(data,i,&sym)) continue;
            const char *name=elf_strptr(elf,sh.sh_link,sym.st_name);
            if(name && !strcmp(name,"coverage_control")) {
                GElf_Shdr sec;
                if(gelf_getshdr(elf_getscn(elf,sym.st_shndx),&sec)) off=sym.st_value-sec.sh_addr+sec.sh_offset;
            }
        }
    }
    if(elf) elf_end(elf);
    close(fd);
    return off;
}
static int gate_set(unsigned action, struct coverage_state *state) {
    unsigned key=0;
    coverage_control(action);
    if(gate_fd<0 || bpf_map_lookup_elem(gate_fd,&key,state)) return -1;
    return action==1 ? state->gate!=1 : action==2 ? state->gate || !state->stop_ns : action==3 ? state->bookkeeping!=0 : state->tracking!=1;
}
static unsigned drop_failure;
static FILE *o;
static unsigned long cnt[64];
static _Atomic unsigned long werr;
static pthread_mutex_t output_lock=PTHREAD_MUTEX_INITIALIZER;
static int output_opened,stop_evidence_written;
static unsigned test_enabled,nstarted_readers;
static unsigned long final_stop;
static const char *failure_reason="initialization failed";
static struct bpf_object *owned_ob;
static struct bpf_link *owned_control,*owned_sync;
struct rec {
    unsigned long ts, end, pre0, pre1, slp0, slp1;
    unsigned pid, val, seq;
    unsigned short kind, flags;
};
_Static_assert(sizeof(struct rec)==64,"F7 record ABI");
static int on_ev(void *c, void *d, size_t sz) {
    (void)c;
    unsigned short kind;
    memcpy(&kind,(char *)d+sz-4,2);
    if(kind==60 && drop_failure) return 0;
    pthread_mutex_lock(&output_lock);
    if (kind < 64) cnt[kind]++;
    if (p8_emit(d,sz)) werr++;
    pthread_mutex_unlock(&output_lock);
    return 0;
}
static unsigned run_invalid;
struct kernel_state {
    char version[256],model[64];
    int ftrace;
};
static void kernel_state(struct kernel_state *s) {
    memset(s,0,sizeof *s);
    s->ftrace=-1;
    strcpy(s->model,"unreadable");
    struct utsname u;
    if(uname(&u)) return;
    snprintf(s->version,sizeof s->version,"%s",u.version);
    FILE *f=fopen("/proc/sys/kernel/ftrace_enabled","r");
    if(f) {
        if(fscanf(f,"%d",&s->ftrace)!=1) s->ftrace=-1;
        fclose(f);
    }
    char line[512];
    f=fopen("/sys/kernel/debug/sched/preempt","r");
    if(f) {
        if(fgets(line,sizeof line,f)) {
            char *a=strchr(line,'('),*b=a ? strchr(a,')') : NULL;
            if(a && b && b-a>1 && b-a<(int)sizeof s->model) {
                memcpy(s->model,a+1,b-a-1);
                s->model[b-a-1]=0;
            }
        }
        fclose(f);
    }
    else {
        char path[512];
        snprintf(path,sizeof path,"/boot/config-%s",u.release);
        f=fopen(path,"r");
        if(f) {
            while(fgets(line,sizeof line,f)) {
                if(!strcmp(line,"CONFIG_PREEMPT_NONE=y\n")) strcpy(s->model,"none");
                if(!strcmp(line,"CONFIG_PREEMPT_VOLUNTARY=y\n")) strcpy(s->model,"voluntary");
                if(!strcmp(line,"CONFIG_PREEMPT=y\n")) strcpy(s->model,"full");
                if(!strcmp(line,"CONFIG_PREEMPT_RT=y\n")) strcpy(s->model,"RT");
            }
            fclose(f);
        }
        // A dynamic kernel's build-time default does not establish its live mode.
        if(strstr(u.version,"PREEMPT_DYNAMIC")) strcpy(s->model,"unreadable");
    }
    if(strstr(u.version,"PREEMPT_RT")) strcpy(s->model,"RT");
}
static void run_text(unsigned kind,unsigned category,unsigned phase,const char *text) {
    size_t n=strlen(text);
    for(size_t off=0;off<=n;off+=32) {
        struct rec r={
            .end=off,.val=category,.kind=kind,.flags=16|phase
        };
        size_t len=n-off<32 ? n-off : 32;
        memcpy(&r.pre0,text+off,len);
        on_ev(NULL,&r,sizeof r);
    }
}
static void record_kernel(const struct kernel_state *s,unsigned phase) {
    char ftrace[32];
    snprintf(ftrace,sizeof ftrace,"%d",s->ftrace);
    run_text(71,1,phase,ftrace);
    run_text(71,2,phase,s->version);
    run_text(71,3,phase,s->model);
    printf("K19_KERNEL phase=%u ftrace_enabled=%d model=%s uname_v=%s\n",phase,s->ftrace,s->model,s->version);
}
static unsigned long mono_ns(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC,&t);
    return t.tv_sec*1000000000UL+t.tv_nsec;
}
static struct kernel_state initial_kernel;
static void stop_evidence(unsigned long stamp) {
    final_stop=stamp;
    if(stop_evidence_written) return;
    stop_evidence_written=1;
    if(test_enabled && getenv("K21_NO_EARLY_SETTINGS")) return;
    struct rec pending={
        .ts=stamp,.end=stamp,.kind=79,.flags=16
    };
    on_ev(NULL,&pending,sizeof pending);
    struct kernel_state state;
    kernel_state(&state);
    record_kernel(&state,2);
    audit_observable=state.ftrace==1;
    if(state.ftrace!=1 || strcmp(initial_kernel.model,state.model)) {
        run_text(72,0,2,"ftrace disabled or model changed");
        run_invalid=1;
    }
    pthread_mutex_lock(&output_lock);
    /* The container writer owns all stream flush/error accounting. */
    pthread_mutex_unlock(&output_lock);
}
struct program_counter {
    struct bpf_program *program;
    unsigned long long before;
    int available;
};
static struct program_counter program_counters[4096];
static unsigned nprograms;
static int program_baseline(struct bpf_object *ob) {
    struct bpf_program *bp;
    bpf_object__for_each_program(bp,ob) {
        int fd=bpf_program__fd(bp);
        if(fd<0) continue;
        if(nprograms==4096) return -1;
        struct bpf_prog_info pi={
            0
        };
        unsigned len=sizeof pi;
        if(bpf_obj_get_info_by_fd(fd,&pi,&len)) return -1;
        struct program_counter *p=&program_counters[nprograms++];
        p->program=bp;
        p->before=pi.recursion_misses;
        p->available=len>=offsetof(struct bpf_prog_info,recursion_misses)+sizeof pi.recursion_misses;
    }
    return nprograms ? 0 : -1;
}
static void program_final(void) {
    unsigned unavailable_reported=0;
    for(unsigned i=0;i<nprograms;i++) {
        struct program_counter *p=&program_counters[i];
        struct bpf_prog_info pi={
            0
        };
        unsigned len=sizeof pi;
        const char *name=bpf_program__name(p->program);
        if(bpf_obj_get_info_by_fd(bpf_program__fd(p->program),&pi,&len)) {
            run_text(72,0,2,"program info read failed");
            run_invalid=1;
            continue;
        }
        int available=p->available && len>=offsetof(struct bpf_prog_info,recursion_misses)+sizeof pi.recursion_misses;
        unsigned long long delta=pi.recursion_misses-p->before;
        printf("K19_SKIP name=%s available=%d before=%llu after=%llu delta=%llu\n",name,available,p->before,(unsigned long long)pi.recursion_misses,delta);
        if(!available) {
            if(!unavailable_reported++) run_text(70,0,0,"skip counter unavailable");
            continue;
        }
        if(delta) {
            struct rec r={
                .end=delta,.pre0=p->before,.pre1=pi.recursion_misses,.kind=69,.flags=16
            };
            // Kernel program names are NUL-terminated within BPF_OBJ_NAME_LEN.
            memcpy(&r.slp0,pi.name,sizeof pi.name);
            on_ev(NULL,&r,sizeof r);
            run_invalid=1;
        }
    }
}
/* R1 owns each ring on exactly one NORMAL-priority thread. Kernel ring ABI:
 * mmap consumer RW at offset 0; producer RO then double-mapped data at PAGE_SIZE.
 * acquire producer/header, stop at BUSY, skip DISCARD, align header+payload to 8;
 * release consumer only after payload was copied to the output batch. */
struct mapped_ring {
    int fd;
    unsigned long *consumer, *producer;
    unsigned char *data;
    void *prod_map;
    unsigned long size, visited;
};
static struct mapped_ring mr[256];
static _Atomic int reader_stop, reader_error;
static _Atomic uint64_t p8_reader_errors;
static void p8_reader_failed(void)
{
    /* The stopping flag bounds observations to the active/final drain passes;
     * this cumulative count is never reset or substituted by that boolean. */
    p8_reader_errors++;
    reader_error=1;
}
static unsigned record_bytes=64, reader_threads, mutant_every;
struct worker {
    pthread_t thread;
    unsigned first,last;
    int epfd;
};
static struct worker workers[256];
static void batch_write(unsigned char *buf,size_t n,unsigned long *counts) {
    if (!n) return;
    pthread_mutex_lock(&output_lock);
    for(unsigned i=0;i<64;i++) cnt[i]+=counts[i];
    if (p8_emit(buf,n)) werr++;
    pthread_mutex_unlock(&output_lock);
    memset(counts,0,64*sizeof(*counts));
}
static void drain_bulk_unlocked(struct worker *w,unsigned char *buf) {
    size_t n=0;
    unsigned long counts[64]={
        0
    };
    for(unsigned i=w->first;i<w->last;i++) {
        struct mapped_ring *r=&mr[i];
        unsigned long pos=__atomic_load_n(r->consumer,__ATOMIC_RELAXED);
        unsigned long prod=__atomic_load_n(r->producer,__ATOMIC_ACQUIRE);
        while(pos<prod) {
            unsigned *hdr=(unsigned *)(r->data+(pos&(r->size-1)));
            unsigned len=__atomic_load_n(hdr,__ATOMIC_ACQUIRE);
            if(len&(1u<<31)) break;
            unsigned payload=len&((1u<<30)-1), step=(payload+8+7)&~7u;
            if(step>r->size || prod-pos<step || !step) {
                p8_reader_failed();
                break;
            }
            if(!(len&(1u<<30))) {
                if(payload!=record_bytes) {
                    p8_reader_failed();
                    break;
                }
                r->visited++;
                if(!mutant_every || r->visited%mutant_every) {
                    if(n+payload>(1u<<20)) {
                        batch_write(buf,n,counts);
                        n=0;
                    }
                    memcpy(buf+n,(unsigned char *)hdr+8,payload);
                    unsigned short kind;
                    memcpy(&kind,buf+n+record_bytes-4,2);
                    if(kind==60 && drop_failure) {
                        /* test-only deliberate loss */
                    }
                    else {
                        if(kind<64) counts[kind]++;
                        n+=payload;
                    }
                }
            }
            pos+=step;
            // This release is independent of file IO: copied bytes belong to this worker.
            __atomic_store_n(r->consumer,pos,__ATOMIC_RELEASE);
        }
    }
    batch_write(buf,n,counts);
}
static void drain_bulk(struct worker *w,unsigned char *buf) {
    pthread_mutex_lock(&p8_drain_mutex);
    drain_bulk_unlocked(w,buf);
    pthread_mutex_unlock(&p8_drain_mutex);
}
static void *bulk_worker(void *arg) {
    struct worker *w=arg;
    unsigned char *buf=malloc(1u<<20);
    struct sched_param sp={
        0
    };
    if(!buf || pthread_setschedparam(pthread_self(),SCHED_OTHER,&sp)) {
        p8_reader_failed();
        free(buf);
        return NULL;
    }
    struct epoll_event ev[256];
    while(!reader_stop && !reader_error) {
        int rc=epoll_wait(w->epfd,ev,256,20);
        if(rc<0 && errno!=EINTR) {
            p8_reader_failed();
            break;
        }
        drain_bulk(w,buf);
    }
    drain_bulk(w,buf);
    free(buf);
    return NULL;
}
static int map_ring(unsigned c,int fd,unsigned size) {
    long page=sysconf(_SC_PAGESIZE);
    struct mapped_ring *r=&mr[c];
    r->fd=fd;
    r->size=size;
    r->consumer=mmap(NULL,page,PROT_READ|PROT_WRITE,MAP_SHARED,fd,0);
    r->prod_map=mmap(NULL,page+2ul*size,PROT_READ,MAP_SHARED,fd,page);
    if(r->consumer==MAP_FAILED || r->prod_map==MAP_FAILED) return -1;
    r->producer=r->prod_map;
    r->data=(unsigned char *)r->prod_map+page;
    return 0;
}
static int start_readers(unsigned rings) {
    for(unsigned t=0;t<reader_threads;t++) {
        struct worker *w=&workers[t];
        w->first=t*rings/reader_threads;
        w->last=(t+1)*rings/reader_threads;
        if((w->epfd=epoll_create1(EPOLL_CLOEXEC))<0) return -1;
        for(unsigned c=w->first;c<w->last;c++) {
            struct epoll_event ev={
                .events=EPOLLIN|EPOLLET,.data.u32=c
            };
            if(epoll_ctl(w->epfd,EPOLL_CTL_ADD,mr[c].fd,&ev)) return -1;
        }
        if(pthread_create(&w->thread,NULL,bulk_worker,w)) return -1;
        nstarted_readers++;
    }
    return 0;
}
static struct bpf_link *links[4096];
static int nlinks;
static unsigned link_limit=sizeof links/sizeof *links;
static void drop_link(int i) {
    if(links[i]) {
        bpf_link__destroy(links[i]);
        links[i]=NULL;
    }
}
static int keep_link(struct bpf_link *l) {
    if((unsigned)nlinks >= link_limit) {
        bpf_link__destroy(l);
        fprintf(stderr,"LINK_CAPACITY REFUSED\n");
        return 0;
    }
    links[nlinks++]=l;
    return 1;
}
static int att(struct bpf_object *ob, const char *n) {
    struct bpf_link *l = bpf_program__attach(bpf_object__find_program_by_name(ob, n));
    if (!l || libbpf_get_error(l)) {
        fprintf(stderr, "attach fail %s\n", n);
        return 0;
    }
    return keep_link(l);
}
// The process-local wait word every backend starts with: the postmaster's own pointer still aims at it.
static unsigned long read_local(unsigned pm, unsigned long mwei) {
    char p[64];
    unsigned long v = 0;
    snprintf(p, sizeof p, "/proc/%u/mem", pm);
    FILE *f = fopen(p, "rb");
    if (!f) return 0;
    if (fseek(f, (long)mwei, SEEK_SET) || fread(&v, 8, 1, f) != 1) v = 0;
    fclose(f);
    return v;
}
struct pointer_key {
    unsigned pid,pad;
    unsigned long birth;
};
struct pointer_state {
    unsigned long birth,address;
    unsigned state,source;
};
struct pointer_site {
    unsigned long site;
    unsigned len;
    const char *bytes,*reg;
    unsigned reset;
};
// Every build recipe is loaded from ONE identified table, including registers,
// local word, pointer variable and both hybrid/oracle store-probe lists.
struct pointer_build {
    char id[129];
    unsigned long load,mwei,local;
    unsigned mode,count;
    struct pointer_site sites[16];
    unsigned nrows;
    char rows[4096][512];
};
static struct pointer_build recipe;
static int binary_fd=-1;
static int same_binary(unsigned pm,const char *bin,unsigned long *bias) {
    char proc[64],exe[PATH_MAX],path[PATH_MAX];
    struct stat st,other;
    snprintf(proc,sizeof proc,"/proc/%u/exe",pm);
    ssize_t n=readlink(proc,exe,sizeof exe-1);
    if(n<0 || n>=(ssize_t)sizeof exe-1 || !realpath(bin,path)) return -1;
    exe[n]=0;
    if(strcmp(exe,path) || fstat(binary_fd,&st) || stat(bin,&other) || st.st_dev!=other.st_dev || st.st_ino!=other.st_ino) {
        fprintf(stderr,"BINARY_PATH REFUSED binary=%s exe=%s\n",path,exe);
        return -1;
    }
    snprintf(proc,sizeof proc,"/proc/%u/maps",pm);
    FILE *f=fopen(proc,"r");
    if(!f) return -1;
    char line[PATH_MAX+256],mapped[4096],perms[8];
    unsigned long start,end,off;
    unsigned maj,min;
    unsigned long ino;
    int found=0;
    while(fgets(line,sizeof line,f)) {
        if(sscanf(line,"%lx-%lx %7s %lx %x:%x %lu %4095s",&start,&end,perms,&off,&maj,&min,&ino,mapped)==8 && !off && !strcmp(mapped,path)) {
            *bias=start;
            found=1;
            break;
        }
    }
    fclose(f);
    if(!found) return -1;
    printf("BINARY_PATH PASS binary=%s exe=%s mapping=%lx\n",path,exe,*bias);
    return 0;
}
static int load_recipe(const char *table) {
    FILE *f=fopen(table,"r");
    if(!f) {
        perror("BUILD_TABLE");
        return -1;
    }
    char line[512];
    unsigned version=0;
    if(!fgets(line,sizeof line,f) || sscanf(line,"PGWT_TABLE %u %128s %lx %lx %lx %u",&version,recipe.id,&recipe.load,&recipe.mwei,&recipe.local,&recipe.mode)!=6 || version!=1) goto fail;
    while(fgets(line,sizeof line,f)) {
        if(line[0]=='H' || line[0]=='O') {
            if(recipe.nrows==4096 || !strchr(line,'\n')) goto fail;
            strcpy(recipe.rows[recipe.nrows++],line);
            continue;
        }
        if(strncmp(line,"P ",2)) continue;
        if(recipe.count==16) goto fail;
        struct pointer_site *s=&recipe.sites[recipe.count];
        char hex[17],reg[8];
        if(sscanf(line,"P %lx %u %16s %7s %u",&s->site,&s->len,hex,reg,&s->reset)!=5 || !s->len || s->len>8 || strlen(hex)!=2*s->len || s->reset>1 ||
        (strcmp(reg,"di") && strcmp(reg,"ax") && strcmp(reg,"cx") && strcmp(reg,"si") && strcmp(reg,"dx"))) goto fail;
        unsigned char *bytes=calloc(8,1);
        if(!bytes) goto fail;
        for(unsigned j=0;j<s->len;j++) {
            unsigned v;
            if(sscanf(hex+2*j,"%2x",&v)!=1) {
                free(bytes);
                goto fail;
            }
            bytes[j]=v;
        }
        s->bytes=(char *)bytes;
        s->reg=strdup(reg);
        recipe.count++;
    }
    fclose(f);
    return recipe.count ? 0 : -1;
    fail:
    fclose(f);
    fprintf(stderr,"BUILD_TABLE REFUSED invalid recipe %s\n",table);
    return -1;
}
static const struct pointer_build *pointer_build(const char *bin,unsigned long load,const char *table) {
    (void)bin;
    if(load_recipe(table)) return NULL;
    char id[129]={
        0
    };
    int fd=binary_fd;
    Elf *elf=NULL;
    if(fd<0 || elf_version(EV_CURRENT)==EV_NONE || !(elf=elf_begin(fd,ELF_C_READ,NULL))) goto done;
    GElf_Ehdr eh;
    if(!gelf_getehdr(elf,&eh) || eh.e_machine!=EM_X86_64 || eh.e_ident[EI_DATA]!=ELFDATA2LSB) goto done;
    Elf_Scn *sec=NULL;
    while((sec=elf_nextscn(elf,sec))) {
        GElf_Shdr sh;
        if(!gelf_getshdr(sec,&sh) || sh.sh_type!=SHT_NOTE) continue;
        Elf_Data *data=elf_getdata(sec,NULL);
        if(!data) continue;
        size_t off=0,next,name,desc;
        GElf_Nhdr nh;
        while((next=gelf_getnote(data,off,&nh,&name,&desc))) {
            off=next;
            if(nh.n_type!=NT_GNU_BUILD_ID || nh.n_namesz!=4 || nh.n_descsz==0 || nh.n_descsz>64 ||
            name>data->d_size || 4>data->d_size-name || desc>data->d_size || nh.n_descsz>data->d_size-desc ||
            memcmp((char *)data->d_buf+name,"GNU",4)) continue;
            for(unsigned j=0;j<nh.n_descsz;j++) sprintf(id+2*j,"%02x",((unsigned char *)data->d_buf)[desc+j]);
            goto done;
        }
    }
    done:
    if(elf) elf_end(elf);
    if(!strcmp(id,recipe.id) && load==recipe.load) {
        printf("POINTER_BUILD_ID PASS id=%s load=%lx table=%s\n",id,load,table);
        return &recipe;
    }
    fprintf(stderr,"POINTER_BUILD_ID REFUSED id=%s table_id=%s load=%lx\n",*id ? id : "unavailable",recipe.id,load);
    return NULL;
}
// Bind every recipe to the binary bytes BEFORE attachment. Trap immediately after
// the pointer MOV: its source register is intact and the assignment has completed.
static int attach_pointers(struct bpf_object *ob,const char *bin,const struct pointer_build *build,unsigned skip_reset) {
    const struct pointer_site *sites=build->sites;
    unsigned n=build->count;
    unsigned long load=build->load;
    for(unsigned i=0;i<n;i++) {
        const struct pointer_site *s=&sites[i];
        unsigned char bytes[8]={
            0
        };
        if(pread(binary_fd,bytes,s->len,s->site-load)!=(ssize_t)s->len || memcmp(bytes,s->bytes,s->len)) {
            fprintf(stderr,"POINTER_BYTES FAIL site=%lx\n",s->site);
            return -1;
        }
        printf("POINTER_BYTES PASS store=%lx probe=%lx register=%s reset=%u bytes=",s->site,s->site+s->len,s->reg,s->reset);
        for(unsigned j=0;j<s->len;j++) printf("%02x",bytes[j]);
        puts("");
    }
    for(unsigned i=0;i<n;i++) {
        const struct pointer_site *s=&sites[i];
        if(skip_reset && s->reset) continue;
        char name[32];
        snprintf(name,sizeof name,"p_ptr_%s",s->reg);
        struct bpf_link *l=bpf_program__attach_uprobe(bpf_object__find_program_by_name(ob,name),false,-1,bin,s->site+s->len-load);
        if(!l || libbpf_get_error(l)) {
            fprintf(stderr,"POINTER_ATTACH FAIL %lx\n",s->site);
            return -1;
        }
        if(!keep_link(l)) return -1;
    }
    return 0;
}
static int attach_reset_checks(struct bpf_object *ob,const char *bin,unsigned long load) {
    if(load!=0x400000) {
        fprintf(stderr,"reset caller witness is EL8-only\n");
        return -1;
    }
    const unsigned long sites[]={
        0x8641c4,0x864000
    };
    const unsigned char bytes[][7]={
        {
            0xb8,0xff,0xff,0xff,0xff
        },{
            0x48,0x8b,0x1d,0x21,0xd5,0x6d,0x00
        }
    };
    const unsigned lens[]={
        5,7
    };
    for(unsigned i=0;i<2;i++) {
        unsigned char actual[7];
        if(pread(binary_fd,actual,lens[i],sites[i]-load)!=(ssize_t)lens[i] || memcmp(actual,bytes[i],lens[i])) return -1;
        struct bpf_link *l=bpf_program__attach_uprobe(bpf_object__find_program_by_name(ob,"p_reset_check"),false,-1,bin,sites[i]-load);
        if(!l || libbpf_get_error(l)) return -1;
        if(!keep_link(l)) return -1;
        printf("RESET_WITNESS_BYTES PASS continuation=%lx\n",sites[i]);
    }
    return 0;
}
static int proc_identity(unsigned pid,unsigned *ppid,unsigned long *birth) {
    char path[80],line[4096];
    snprintf(path,sizeof path,"/proc/%u/stat",pid);
    FILE *f=fopen(path,"r");
    if(!f) return -1;
    char *r=fgets(line,sizeof line,f);
    fclose(f);
    if(!r) return -1;
    char *tail=strrchr(line,')');
    if(!tail || tail[2]=='Z' || tail[2]=='X') return -1;
    char *save=NULL,*part=strtok_r(tail+2," ",&save);
    for(unsigned i=0;part;i++,part=strtok_r(NULL," ",&save)) {
        if(i==1) *ppid=strtoul(part,NULL,10);
        if(i==19) {
            *birth=strtoul(part,NULL,10);
            return 0;
        }
    }
    return -1;
}
static int seed_pointers(struct bpf_object *ob,unsigned pm,unsigned long mwei,unsigned long local,unsigned skip) {
    int fd=bpf_map__fd(bpf_object__find_map_by_name(ob,"pointers"));
    DIR *d=opendir("/proc");
    if(!d) return -1;
    struct dirent *ent;
    unsigned inserted=0,raced=0,failed=0;
    while((ent=readdir(d))) {
        char *end;
        unsigned pid=strtoul(ent->d_name,&end,10),parent=0,parent2=0;
        unsigned long born=0,born2=0;
        if(!pid || *end || proc_identity(pid,&parent,&born) || parent!=pm) continue;
        if(skip) {
            printf("POINTER_SEED SKIPPED pid=%u birth=%lu\n",pid,born);
            continue;
        }
        // Tracking is enabled once, after ALL lifecycle probes attach. The
        // map has no partial-attachment history; a live assignment may win NOEXIST.
        struct pointer_key key={
            pid,0,born
        };
        unsigned long address=getenv("K16G_SEED_FAIL") ? 0 : read_local(pid,mwei);
        if(proc_identity(pid,&parent2,&born2) || parent2!=pm || born2!=born) {
            raced++;
            continue;
        }
        struct pointer_state v={
            born,address,address==local ? 1u : address ? 2u : 0u,2
        };
        if(!address) {
            failed++;
            continue;
        }
        if(!bpf_map_update_elem(fd,&key,&v,BPF_NOEXIST)) {
            // Exit before insert: reject a zombie or vanished identity and
            // delete this lifetime only. Exit after insert deletes in s_exit.
            if(proc_identity(pid,&parent2,&born2) || parent2!=pm || born2!=born) {
                if(bpf_map_delete_elem(fd,&key) && errno!=ENOENT) {
                    perror("POINTER_SEED reap");
                    closedir(d);
                    return -1;
                }
                raced++;
                continue;
            }
            inserted++;
            printf("POINTER_SEED pid=%u birth=%lu address=%lx state=%u\n",pid,born,address,v.state);
        }
        else if(errno==EEXIST) raced++;
        else {
            perror("POINTER_SEED");
            closedir(d);
            return -1;
        }
    }
    closedir(d);
    printf("POINTER_SEED_DONE inserted=%u probe_won_or_exited=%u unavailable=%u skip=%u\n",inserted,raced,failed,skip);
    return 0;
}
/* Compact streaming SHA-256, FIPS 180-4. No shell command, artifact pathname
 * substitution, libcrypto dependency or fixture identity enters the descriptor. */
struct p8_sha {
    uint32_t h[8];
    uint64_t bytes;
    size_t used;
    unsigned char block[64];
};
static uint32_t p8_rotr(uint32_t x,unsigned n) {
    return (x>>n)|(x<<(32-n));
}
static void p8_sha_block(struct p8_sha *s)
{
    static const uint32_t k[64]={
        0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
        0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
        0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
        0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
        0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
        0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
        0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
        0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2
    };
    uint32_t w[64];
    for (unsigned i=0;i<16;++i) {
        w[i]=0;
        for (unsigned j=0;j<4;++j) w[i]=(w[i]<<8)|s->block[4*i+j];
    }
    for (unsigned i=16;i<64;++i) {
        uint32_t x=w[i-15],y=w[i-2];
        w[i]=w[i-16]+(p8_rotr(x,7)^p8_rotr(x,18)^(x>>3))+w[i-7]+(p8_rotr(y,17)^p8_rotr(y,19)^(y>>10));
    }
    uint32_t a=s->h[0],b=s->h[1],c=s->h[2],d=s->h[3],e=s->h[4],f=s->h[5],g=s->h[6],h=s->h[7];
    for (unsigned i=0;i<64;++i) {
        uint32_t t=h+(p8_rotr(e,6)^p8_rotr(e,11)^p8_rotr(e,25))+((e&f)^(~e&g))+k[i]+w[i];
        h=g;
        g=f;
        f=e;
        e=d+t;
        t+=(p8_rotr(a,2)^p8_rotr(a,13)^p8_rotr(a,22))+((a&b)^(a&c)^(b&c));
        d=c;
        c=b;
        b=a;
        a=t;
    }
    s->h[0]+=a;
    s->h[1]+=b;
    s->h[2]+=c;
    s->h[3]+=d;
    s->h[4]+=e;
    s->h[5]+=f;
    s->h[6]+=g;
    s->h[7]+=h;
}
static void p8_sha_init(struct p8_sha *s)
{
    *s=(struct p8_sha){
        {
            0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19
        },0,0,{
            0
        }
    };
}
static void p8_sha_add(struct p8_sha *s,const void *ptr,size_t n)
{
    const unsigned char *p=ptr;
    s->bytes+=n;
    for (size_t i=0;i<n;++i) {
        s->block[s->used++]=p[i];
        if (s->used==64) {
            p8_sha_block(s);
            s->used=0;
        }
    }
}
static void p8_sha_end(struct p8_sha *s,unsigned char *out)
{
    uint64_t bits=s->bytes*8;
    unsigned char one=128,zero=0;
    p8_sha_add(s,&one,1);
    while (s->used!=56) p8_sha_add(s,&zero,1);
    unsigned char n[8];
    for (unsigned i=0;i<8;++i) n[i]=(unsigned char)(bits>>(56-8*i));
    p8_sha_add(s,n,8);
    for (unsigned i=0;i<8;++i) {
        for (unsigned j=0;j<4;++j) out[4*i+j]=(unsigned char)(s->h[i]>>(24-8*j));
    }
}
static int p8_hash_file(const char *path,unsigned char *out)
{
    int fd=open(path,O_RDONLY|O_CLOEXEC);
    if (fd<0) return -1;
    struct p8_sha s;
    p8_sha_init(&s);
    unsigned char buf[65536];
    ssize_t n;
    while ((n=read(fd,buf,sizeof buf))>0) p8_sha_add(&s,buf,(size_t)n);
    int rc=n<0 ? -1:0;
    if (close(fd)) rc=-1;
    if (!rc) p8_sha_end(&s,out);
    return rc;
}
static void p8_put(unsigned char *p,uint64_t v,unsigned n)
{
    for (unsigned i=0;i<n;++i) p[i]=(unsigned char)(v>>(8*i));
}
static uint64_t p8_get(const unsigned char *p,unsigned n)
{
    uint64_t v=0;
    for (unsigned i=0;i<n;++i) v|=(uint64_t)p[i]<<(8*i);
    return v;
}
struct p8_program {
    struct bpf_program *bp;
    uint32_t id;
    unsigned char digest[32];
    pgwt_waits_optional skip;
};
static struct p8_program p8_programs[4096];
static unsigned long p8_counter_values[9][256];
static int p8_counter_available[9],p8_counter_loaded[9];
static unsigned char p8_recorder_hash[32];
static unsigned p8_tracing_applicable;
static pgwt_waits_optional p8_setting(unsigned i)
{
    struct kernel_state state;
    if (i<2) {
        kernel_state(&state);
        if (i==0) return (pgwt_waits_optional){
            state.ftrace>=0,state.ftrace>=0 ? (uint64_t)state.ftrace:0
        };
        if (!strcmp(state.model,"none")) return (pgwt_waits_optional){
            true,0
        };
        if (!strcmp(state.model,"voluntary")) return (pgwt_waits_optional){
            true,1
        };
        if (!strcmp(state.model,"full")) return (pgwt_waits_optional){
            true,2
        };
        return (pgwt_waits_optional){
            strcmp(state.model,"unreadable")!=0,strcmp(state.model,"unreadable") ? 3:0
        };
    }
    if (!p8_tracing_applicable) return (pgwt_waits_optional){
        false,0
    };
    FILE *f=fopen("/sys/kernel/tracing/tracing_on","r");
    if (!f) f=fopen("/sys/kernel/debug/tracing/tracing_on","r");
    unsigned value=0;
    int ok=f && fscanf(f,"%u",&value)==1;
    if (f && fclose(f)) ok=0;
    return (pgwt_waits_optional){
        ok!=0,ok ? value:0
    };
}
/* A CPU-list parser independent of libbpf: actual IDs, not inferred 0..N-1.
 * -2 is a syntactically valid set outside the contract's CPU-id limit; -1 is
 * unavailable/malformed evidence. Online/offline state is not read here. */
static int p8_parse_possible(const char *text,unsigned ids[256],unsigned *count)
{
    bool present[256]={
        false
    },outside=false,first=true;
    uint64_t previous=0;
    const unsigned char *p=(const unsigned char *)text;
    unsigned entries=0;
    for (;;) {
        uint64_t bounds[2]={
            0,0
        };
        for (unsigned side=0;side<2;++side) {
            if (*p<'0' || *p>'9') return -1;
            while (*p>='0' && *p<='9') {
                bounds[side]=bounds[side]*10+(*p++-'0');
                if (bounds[side]>UINT32_MAX) return -1;
            }
            if (!side && *p=='-') {
                ++p;
                continue;
            }
            if (!side) bounds[1]=bounds[0];
            break;
        }
        if (bounds[1]<bounds[0] || (!first && bounds[0]<=previous)) return -1;
        previous=bounds[1];
        first=false;
        if (bounds[1]>255) outside=true;
        unsigned end=bounds[1]<256 ? (unsigned)bounds[1]:255;
        if (bounds[0]<256) {
            for (unsigned id=(unsigned)bounds[0];id<=end;++id) {
                if (present[id]) return -1;
                present[id]=true;
                ++entries;
            }
        }
        if (*p==',') {
            ++p;
            continue;
        }
        while (*p==' ' || *p=='\t' || *p=='\r' || *p=='\n') ++p;
        if (*p) return -1;
        break;
    }
    if (outside) return -2;
    if (!entries) return -1;
    unsigned n=0;
    for (unsigned id=0;id<256;++id) {
        if (present[id]) ids[n++]=id;
    }
    *count=n;
    return 0;
}
static int p8_read_possible(unsigned ids[256],unsigned *count)
{
    FILE *f=fopen("/sys/devices/system/cpu/possible","r");
    if (!f) return -1;
    char line[4096];
    int rc=-1;
    if (fgets(line,sizeof line,f) && fgetc(f)==EOF && !ferror(f)) rc=p8_parse_possible(line,ids,count);
    if (fclose(f)) rc=-1;
    return rc;
}
static unsigned p8_possible_identity(void)
{
    unsigned ids[256],count=0;
    int rc=p8_read_possible(ids,&count);
    if (rc==-2) return 2;
    if (rc) return 1;
    if (count!=p8_ncpu) return 2;
    for (unsigned i=0;i<count;++i) {
        if (ids[i]!=p8_cpu_ids[i]) return 2;
    }
    return 0;
}
static pgwt_waits_optional p8_counter(unsigned cpu,unsigned component)
{
    if (cpu>=256 || p8_cpu_rank[cpu]>=p8_ncpu || component>=9) return (pgwt_waits_optional){
        false,0
    };
    if (!p8_identity_checked) {
        p8_identity_status=p8_possible_identity();
        p8_identity_checked=1;
    }
    if (p8_identity_status) return (pgwt_waits_optional){
        false,0
    };
    if (!p8_counter_loaded[component]) {
        const unsigned keys[9]={
            0,1,3,4,0,1,2,3,4
        };
        const char *map=component<4 ? "cnt":"pointer_counts";
        unsigned key=keys[component];
        int fd=bpf_map__fd(bpf_object__find_map_by_name(owned_ob,map));
        p8_counter_available[component]=bpf_map_lookup_elem(fd,&key,p8_counter_values[component])==0;
        p8_counter_loaded[component]=1;
    }
    return (pgwt_waits_optional){
        p8_counter_available[component]!=0,
        p8_counter_available[component] ? p8_counter_values[component][p8_cpu_rank[cpu]]:0
    };
}
static void p8_sample_wire(unsigned char *p,pgwt_waits_optional s)
{
    p[0]=(unsigned char)s.present;
    p8_put(p+1,s.present ? s.value:0,8);
}
static int p8_allocate(void *ctx,size_t n,void **out)
{
    (void)ctx;
    *out=malloc(n);
    return *out ? 0:-2;
}
static void p8_release(void *ctx,void *ptr,size_t n)
{
    (void)ctx;
    (void)n;
    free(ptr);
}
static int p8_now(clockid_t clock_id,uint64_t *value)
{
    struct timespec stamp;
    if (clock_gettime(clock_id,&stamp) || stamp.tv_sec<0 || stamp.tv_nsec<0 || stamp.tv_nsec>=1000000000L) return -3;
    uint64_t seconds=(uint64_t)stamp.tv_sec,nanos=(uint64_t)stamp.tv_nsec;
    if (seconds>(UINT64_MAX-nanos)/1000000000) return -4;
    *value=seconds*1000000000+nanos;
    return 0;
}
/* Verify held FDs against the loader-owned bindings. Outer lookups occur only
 * when establishing the attach snapshot or checking it after final stop. */
static unsigned p8_ring_identity(bool attach,bool final_stop)
{
    struct bpf_map_info outer={0};
    unsigned outer_size=sizeof outer;
    if (bpf_obj_get_info_by_fd(p8_barrier_outer,&outer,&outer_size)) return 1;
    if (outer.max_entries<p8_ncpu) return 2;
    for (unsigned i=0;i<p8_ncpu;++i) {
        unsigned key=p8_cpu_ids[i],id=p8_installed_ring[i];
        struct bpf_map_info info={0};
        unsigned size=sizeof info;
        if (bpf_obj_get_info_by_fd(mr[i].fd,&info,&size)) return 1;
        if (attach || final_stop) {
            if (bpf_map_lookup_elem(p8_barrier_outer,&key,&id)) return errno==ENOENT ? 2:1;
        }
        if (id!=info.id || info.max_entries!=mr[i].size || info.type!=BPF_MAP_TYPE_RINGBUF) return 2;
        if (attach) p8_installed_ring[i]=id;
    }
    return 0;
}
static int p8_quiescence_audit(unsigned component,pgwt_waits_optional *out)
{
    *out=(pgwt_waits_optional){false,0};
    /* Qualification-only negative intervention: skip the WHOLE post-W step,
     * including identity and audit syscalls, as in the accepted race gate. */
    if (p8_no_barrier) {
        *out=(pgwt_waits_optional){true,0};
        return 0;
    }
    if (!component) {
        p8_barrier_inventory_status=p8_ring_identity(false,false);
        if (p8_barrier_inventory_status) return 0;
        p8_barrier_ring=p8_installed_ring[0];
    }
    unsigned key=0;
    unsigned long value=0;
    if (!bpf_map_lookup_elem(sync_audit_fd,&key,&value)) *out=(pgwt_waits_optional){true,value};
    return 0;
}
static int p8_quiescence_update(void)
{
    if (p8_no_barrier) return 0;
    unsigned key=p8_cpu_ids[0];
    int inner=mr[0].fd;
    /* Between audit reads: ONLY this syscall. Identity checks precede the
     * first read. A successful same-FD update preserves the installed ID. */
    int rc=bpf_map_update_elem(p8_barrier_outer,&key,&inner,BPF_ANY);
    if (!rc) p8_installed_ring[0]=p8_barrier_ring;
    return rc;
}
static int p8_sample(void *ctx,pgwt_cp_sample_kind kind,uint32_t id,unsigned component,pgwt_waits_optional *out)
{
    (void)ctx;
    *out=(pgwt_waits_optional){
        false,0
    };
    if (kind==PGWT_CP_CLOCK) {
        if (component==0) p8_barrier_inventory_status=0;
        if (component==6) {
            memset(p8_counter_loaded,0,sizeof p8_counter_loaded);
            p8_identity_checked=0;
            p8_identity_status=0;
        }
        uint64_t stamp=0;
        if (p8_now(CLOCK_MONOTONIC,&stamp)) return -3;
        if (component==1) p8_phase_stamp=stamp;
        else if (component==2) p8_barrier_ns=(unsigned long)(stamp-p8_phase_stamp);
        else if (component==6) p8_phase_stamp=stamp;
        else if (component==7) {
            p8_evidence_ns=(unsigned long)(stamp-p8_phase_stamp);
            p8_phase_stamp=stamp;
        } else if (component==8) p8_encode_write_ns=(unsigned long)(stamp-p8_phase_stamp);
        *out=(pgwt_waits_optional){
            true,stamp
        };
    }
    else if (kind==PGWT_CP_AUDIT) return p8_quiescence_audit(component,out);
    else if (kind==PGWT_CP_CPU) *out=p8_counter(id,component);
    else if (kind==PGWT_CP_SETTING) *out=p8_setting(component);
    else if (kind==PGWT_CP_READER_ERRORS) *out=(pgwt_waits_optional){
        true,p8_reader_errors
    };
    else if (kind==PGWT_CP_PRODUCER || kind==PGWT_CP_REACHED) {
        if (id && id<=256 && p8_cpu_rank[id-1]<p8_ncpu) {
            unsigned rank=p8_cpu_rank[id-1];
            unsigned long *p=kind==PGWT_CP_PRODUCER ? mr[rank].producer:mr[rank].consumer;
            *out=(pgwt_waits_optional){
                true,__atomic_load_n(p,__ATOMIC_ACQUIRE)
            };
        }
    }
    else if (kind==PGWT_CP_SKIP) {
        unsigned lo=0,hi=p8_nprograms;
        while (lo<hi) {
            unsigned mid=lo+(hi-lo)/2;
            if (p8_programs[mid].id<id) lo=mid+1;
            else hi=mid;
        }
        if (lo<p8_nprograms && p8_programs[lo].id==id) {
            struct bpf_prog_info info={
                0
            };
            unsigned size=sizeof info;
            if (!bpf_obj_get_info_by_fd(bpf_program__fd(p8_programs[lo].bp),&info,&size) &&
            size>=offsetof(struct bpf_prog_info,recursion_misses)+sizeof info.recursion_misses) {
                *out=(pgwt_waits_optional){
                    true,info.recursion_misses
                };
            }
        }
    }
    return 0;
}
static int p8_inventory(void *ctx,unsigned *status)
{
    (void)ctx;
    *status=0;
    unsigned possible=p8_possible_identity();
    if (possible==2 || p8_identity_status==2 || p8_barrier_inventory_status==2) {
        *status=2;
        return 0;
    }
    if (possible || p8_identity_status || p8_barrier_inventory_status) {
        *status=1;
        return 0;
    }
    *status=p8_ring_identity(false,false);
    if (*status) return 0;
    for (unsigned i=0;i<p8_nprograms;++i) {
        struct bpf_prog_info info={
            0
        };
        unsigned size=sizeof info;
        if (bpf_obj_get_info_by_fd(bpf_program__fd(p8_programs[i].bp),&info,&size)) {
            *status=1;
            return 0;
        }
        if (info.id!=p8_programs[i].id) {
            *status=2;
            return 0;
        }
    }
    return 0;
}
static int p8_write(void *ctx,const unsigned char *p,size_t n,size_t *written)
{
    (void)ctx;
    ssize_t count=o ? write(fileno(o),p,n):-1;
    *written=count>0 ? (size_t)count:0;
    p8_written+=*written;
    p8_written_crc=crc32(p8_written_crc,p,(uInt)*written);
    if (*written!=n || count<0) werr++;
    if (count<0) return -3;
    return 0;
}
/* Verify the reopened complete chain against the exact bytes accepted by the
 * write callback, using bounded buffers. No replacement chain after torn IO. */
static int p8_verify(int fd)
{
    struct stat identity;
    if (fstat(fd,&identity) || identity.st_dev!=p8_identity.st_dev || identity.st_ino!=p8_identity.st_ino ||
    identity.st_size<0 || (uint64_t)identity.st_size!=p8_written) return -1;
    unsigned char buf[65536],header[40];
    uLong whole=crc32(0L,Z_NULL,0);
    for (uint64_t at=0;at<p8_written;) {
        size_t n=p8_written-at<sizeof buf ? (size_t)(p8_written-at):sizeof buf;
        if (pread(fd,buf,n,(off_t)at)!=(ssize_t)n) return -1;
        whole=crc32(whole,buf,(uInt)n);
        at+=n;
    }
    if (whole!=p8_written_crc || pread(fd,header,24,0)!=24 || memcmp(header,"PGWTCP1\n",8)) return -1;
    uint64_t at=0,previous=0,sequence=0;
    uint32_t previous_crc=0;
    while (at<p8_written) {
        size_t fixed=at ? 40:24;
        if (pread(fd,header,fixed,(off_t)at)!=(ssize_t)fixed) return -1;
        uint64_t length=p8_get(header+(at ? 0:12),4);
        if (length<(at ? 44u:28u) || length>p8_written-at || length>(at ? 16777216u:1048576u)) return -1;
        if (at && (p8_get(header+8,8)!=sequence+1 || p8_get(header+16,8)!=at ||
        p8_get(header+24,8)!=previous || p8_get(header+32,4)!=previous_crc)) return -1;
        uLong c=crc32(0L,Z_NULL,0);
        for (uint64_t pos=0;pos<length-4;) {
            size_t take=length-4-pos<sizeof buf ? (size_t)(length-4-pos):sizeof buf;
            if (pread(fd,buf,take,(off_t)(at+pos))!=(ssize_t)take) return -1;
            c=crc32(c,buf,(uInt)take);
            pos+=take;
        }
        if (pread(fd,buf,4,(off_t)(at+length-4))!=4 || p8_get(buf,4)!=c) return -1;
        previous_crc=(uint32_t)c;
        if (at) ++sequence;
        previous=at;
        at+=length;
    }
    return at==p8_written ? 0:-1;
}
static int p8_operation(void *ctx,pgwt_cp_operation op)
{
    (void)ctx;
    if (op==PGWT_CP_BARRIER) return p8_quiescence_update();
    unsigned long start=mono_ns();
    int rc=0;
    if (op==PGWT_CP_DRAIN_LOCK) {
        rc=pthread_mutex_lock(&p8_drain_mutex);
        p8_drain_wait_ns=mono_ns()-start;
    }
    else if (op==PGWT_CP_WAIT_WRITES) {
        /* workers flush copied batches under the exclusion mutex */
    }
    else if (op==PGWT_CP_DRAIN_UNLOCK) rc=pthread_mutex_unlock(&p8_drain_mutex);
    else if (op==PGWT_CP_FLUSH) rc=o ? fflush(o):-1;
    else if (op==PGWT_CP_SYNC_CHECKPOINT || op==PGWT_CP_SYNC_FINAL) {
        rc=o ? fsync(fileno(o)):-1;
        p8_fsync_ns=mono_ns()-start;
    }
    else if (op==PGWT_CP_SYNC_DIRECTORY) {
        rc=p8_dir>=0 ? fsync(p8_dir):-1;
        p8_directory_ns=mono_ns()-start;
    }
    else if (op==PGWT_CP_CLOSE_STREAM || op==PGWT_CP_CLOSE_FINAL) {
        rc=o ? fclose(o):-1;
        o=NULL;
    }
    else if (op==PGWT_CP_REOPEN_VERIFY) {
        int fd=open(p8_path,O_RDWR|O_APPEND|O_CLOEXEC|O_NOFOLLOW);
        if (fd<0) return -1;
        if (p8_verify(fd)) {
            close(fd);
            return -1;
        }
        o=fdopen(fd,"ab");
        if (!o) {
            close(fd);
            return -1;
        }
    }
    if (rc && (op==PGWT_CP_FLUSH || op==PGWT_CP_SYNC_CHECKPOINT || op==PGWT_CP_SYNC_DIRECTORY ||
    op==PGWT_CP_CLOSE_STREAM || op==PGWT_CP_SYNC_FINAL || op==PGWT_CP_CLOSE_FINAL)) werr++;
    return rc ? -3:0;
}
static int p8_drain(void *ctx,const pgwt_waits_optional *targets,size_t n,pgwt_cp_writer *writer)
{
    (void)ctx;
    (void)writer;
    unsigned long start=mono_ns();
    unsigned char *buf=malloc(1u<<20);
    if (!buf) {
        p8_target_drain_ns=mono_ns()-start;
        p8_reader_failed();
        return -3;
    }
    unsigned long deadline=mono_ns()+5000000000UL;
    int rc=0;
    for (;;) {
        struct worker all={
            .first=0,.last=p8_ncpu
        };
        drain_bulk_unlocked(&all,buf);
        bool reached=true;
        for (size_t i=0;i<n;++i) {
            if (!targets[i].present || __atomic_load_n(mr[i].consumer,__ATOMIC_ACQUIRE)<targets[i].value) reached=false;
        }
        if (reader_error) {
            rc=-3;
            break;
        }
        if (reached) break;
        if (mono_ns()>=deadline) {
            rc=-3;
            break;
        }
        usleep(100);
        /* BUSY below target is retried, never accepted as empty. */
    }
    free(buf);
    p8_target_drain_ns=mono_ns()-start;
    return rc;
}
static int p8_synced(void *ctx,uint64_t ordinal,uint64_t B,uint64_t E,uint64_t W)
{
    (void)ctx;
    printf("CP_SYNCED checkpoint=%llu B=%llu E=%llu W=%llu\n",
    (unsigned long long)ordinal,(unsigned long long)B,(unsigned long long)E,(unsigned long long)W);
    fflush(stdout);
    return 0;
}
static int p8_emit(const void *p,size_t n)
{
    if (n%64) return -1;
    if (p8_writer) return pgwt_cp_writer_data(p8_writer,p,n/64);
    if (n>sizeof p8_pending-p8_pending_bytes) return -1;
    memcpy(p8_pending+p8_pending_bytes,p,n);
    p8_pending_bytes+=n;
    return 0;
}
static int p8_uuid(unsigned char *out,const char *path)
{
    FILE *f=fopen(path,"r");
    if (!f) return -1;
    char text[64];
    int ok=fgets(text,sizeof text,f)!=NULL;
    if (ok && (fgetc(f)!=EOF || ferror(f))) ok=0;
    if (fclose(f)) ok=0;
    if (!ok) return -1;
    size_t length=strlen(text);
    if (length==37 && text[36]=='\n') text[36]=0;
    else if (length!=36) return -1;
    unsigned at=0;
    for (unsigned i=0;i<36;) {
        if (i==8 || i==13 || i==18 || i==23) {
            if (text[i++]!='-') return -1;
            continue;
        }
        unsigned v=0;
        for (unsigned j=0;j<2;++j) {
            unsigned char c=(unsigned char)text[i+j];
            unsigned digit;
            if (c>='0' && c<='9') digit=c-'0';
            else if (c>='a' && c<='f') digit=c-'a'+10;
            else if (c>='A' && c<='F') digit=c-'A'+10;
            else return -1;
            v=(v<<4)|digit;
        }
        if (at>=16) return -1;
        out[at++]=(unsigned char)v;
        i+=2;
    }
    return at==16 ? 0:-1;
}
static int p8_open(struct bpf_object *ob,int outer,unsigned cpus,const char *path,const char *table)
{
    p8_ncpu=cpus;
    p8_barrier_outer=outer;
    p8_path=path;
    unsigned char *initial=malloc(1u<<20);
    if (!initial) return -1;
    struct worker all={
        .first=0,.last=cpus
    };
    drain_bulk_unlocked(&all,initial);
    free(initial);
    if (reader_error) return -1;
    if (!o || !cpus || cpus>256 || !p8_nattached || p8_nattached>4096 || fstat(fileno(o),&p8_identity)) return -1;
    if (p8_ring_identity(true,false)) return -1;
    const char *manifest=getenv("PGWT_CP_KERNEL_MANIFEST"),*dossier=getenv("PGWT_CP_QUALIFICATION");
    bool qualified=manifest && dossier;
    if ((manifest!=NULL)!=(dossier!=NULL)) return -1;
    if (getenv("PGWT_CP_TRACING_APPLICABLE")) {
        if (strcmp(getenv("PGWT_CP_TRACING_APPLICABLE"),"0") && strcmp(getenv("PGWT_CP_TRACING_APPLICABLE"),"1")) return -1;
        p8_tracing_applicable=(unsigned)atoi(getenv("PGWT_CP_TRACING_APPLICABLE"));
    }
    else if (qualified) return -1;
    else p8_tracing_applicable=1;
    if ((getenv("PGWT_CP_NO_BARRIER") || getenv("PGWT_CP_INTERVAL_MS")) && !test_enabled) return -1;
    p8_no_barrier=test_enabled && getenv("PGWT_CP_NO_BARRIER");
    if (test_enabled && getenv("PGWT_CP_INTERVAL_MS")) {
        char *end=NULL;
        const char *text=getenv("PGWT_CP_INTERVAL_MS");
        errno=0;
        unsigned long interval=strtoul(text,&end,10);
        if (errno || end==text || *end || !interval || interval>60000) return -1;
        p8_interval_ms=interval;
    }
    char object[64];
    snprintf(object,sizeof object,"/proc/self/fd/%d",p8_object_fd);
    if (p8_hash_file(object,p8_recorder_hash)) return -1;
    for (unsigned i=0;i<p8_nattached;++i) {
        struct bpf_prog_info info={
            0
        };
        unsigned size=sizeof info;
        if (bpf_obj_get_info_by_fd(bpf_program__fd(p8_attached[i]),&info,&size)) return -1;
        struct p8_program pr={
            .bp=p8_attached[i],.id=info.id
        };
        pr.skip=(pgwt_waits_optional){
            size>=offsetof(struct bpf_prog_info,recursion_misses)+sizeof info.recursion_misses,info.recursion_misses
        };
        struct p8_sha sha;
        p8_sha_init(&sha);
        p8_sha_add(&sha,"PGWT-PROGRAM-v1",sizeof("PGWT-PROGRAM-v1"));
        p8_sha_add(&sha,p8_recorder_hash,32);
        const char *names[2]={
            bpf_program__section_name(pr.bp),bpf_program__name(pr.bp)
        };
        for (unsigned j=0;j<2;++j) {
            if (!names[j] || strlen(names[j])>UINT32_MAX) return -1;
            unsigned char length[4];
            p8_put(length,strlen(names[j]),4);
            p8_sha_add(&sha,length,4);
            p8_sha_add(&sha,names[j],strlen(names[j]));
        }
        p8_sha_end(&sha,pr.digest);
        unsigned at=p8_nprograms;
        while (at && p8_programs[at-1].id>pr.id) {
            p8_programs[at]=p8_programs[at-1];
            --at;
        }
        p8_programs[at]=pr;
        ++p8_nprograms;
    }
    size_t size=304+86*cpus+32*cpus+45*p8_nprograms;
    unsigned char *d=calloc(1,size);
    if (!d) return -1;
    int rc=-1;
    int random=open("/dev/urandom",O_RDONLY|O_CLOEXEC);
    if (random<0) goto done;
    ssize_t count=read(random,d,16);
    int random_close=close(random);
    if (count!=16 || random_close || p8_uuid(d+16,"/proc/sys/kernel/random/boot_id")) goto done;
    d[6]=(unsigned char)((d[6]&15)|64);
    d[8]=(unsigned char)((d[8]&63)|128);
    memcpy(d+32,p8_recorder_hash,32);
    char binary[64];
    snprintf(binary,sizeof binary,"/proc/self/fd/%d",binary_fd);
    if (p8_hash_file("/proc/self/exe",d+64) || p8_hash_file(binary,d+96) || p8_hash_file(table,d+128)) goto done;
    if (qualified && (p8_hash_file(manifest,d+160) || p8_hash_file(dossier,d+192))) goto done;
    p8_put(d+224,1,4);
    uint64_t mono=0,real=0;
    if (p8_now(CLOCK_MONOTONIC,&mono) || p8_now(CLOCK_REALTIME,&real)) goto done;
    p8_put(d+228,mono,8);
    p8_put(d+236,real,8);
    d[244]=(unsigned char)qualified;
    d[245]=(unsigned char)qualified;
    d[246]=(unsigned char)p8_tracing_applicable;
    d[247]=1;
    p8_put(d+248,p8_reader_errors,8);
    p8_sample_wire(d+256,(pgwt_waits_optional){
        true,werr
    });
    for (unsigned i=0;i<3;++i) p8_sample_wire(d+265+9*i,p8_setting(i));
    p8_put(d+292,cpus,4);
    p8_put(d+296,cpus,4);
    p8_put(d+300,p8_nprograms,4);
    memset(p8_counter_loaded,0,sizeof p8_counter_loaded);
    for (unsigned i=0;i<cpus;++i) {
        size_t at=304+86*i;
        p8_put(d+at,p8_cpu_ids[i],4);
        char online[128];
        snprintf(online,sizeof online,"/sys/devices/system/cpu/cpu%u/online",p8_cpu_ids[i]);
        FILE *f=fopen(online,"r");
        unsigned on=p8_cpu_ids[i]==0 ? 1:0;
        if (f) {
            if (fscanf(f,"%u",&on)!=1) on=0;
            fclose(f);
        }
        d[at+4]=(unsigned char)(on!=0);
        for (unsigned j=0;j<9;++j) p8_sample_wire(d+at+5+9*j,p8_counter(p8_cpu_ids[i],j));
        at=304+86*cpus+32*i;
        p8_put(d+at,p8_cpu_ids[i]+1,4);
        p8_put(d+at+4,p8_cpu_ids[i],4);
        p8_put(d+at+8,mr[i].size,8);
        p8_put(d+at+16,__atomic_load_n(mr[i].producer,__ATOMIC_ACQUIRE),8);
        p8_put(d+at+24,__atomic_load_n(mr[i].consumer,__ATOMIC_ACQUIRE),8);
    }
    for (unsigned i=0;i<p8_nprograms;++i) {
        size_t at=304+118*cpus+45*i;
        p8_put(d+at,p8_programs[i].id,4);
        memcpy(d+at+4,p8_programs[i].digest,32);
        p8_sample_wire(d+at+36,p8_programs[i].skip);
    }
    char directory[PATH_MAX];
    if (strlen(path)>=sizeof directory) goto done;
    strcpy(directory,path);
    char *slash=strrchr(directory,'/');
    if (!slash) strcpy(directory,".");
    else if (slash==directory) slash[1]=0;
    else *slash=0;
    p8_dir=open(directory,O_RDONLY|O_DIRECTORY|O_CLOEXEC);
    if (p8_dir<0) goto done;
    pgwt_cp_config cfg={
        {
            NULL,p8_allocate,p8_release
        },d,size,65536,
        {
            NULL,p8_sample,p8_operation,p8_inventory,p8_write,p8_drain,p8_synced
        }
    };
    rc=pgwt_cp_writer_open(&cfg,&p8_writer);
    if (!rc && p8_pending_bytes) rc=pgwt_cp_writer_data(p8_writer,p8_pending,p8_pending_bytes/64);
    p8_pending_bytes=0;
    if (!rc) printf("CP_POLICY qualified=%u interval_ms=%lu no_barrier=%u\n",(unsigned)qualified,p8_interval_ms,p8_no_barrier);
    (void)ob;
    done:
    free(d);
    return rc;
}
static int p8_tick(void)
{
    static unsigned long next;
    unsigned long now=mono_ns();
    unsigned long ms=p8_interval_ms;
    if (!next) next=now+ms*1000000UL;
    if (now<next) return 0;
    unsigned long start=mono_ns();
    p8_barrier_ns=p8_fsync_ns=p8_directory_ns=0;
    p8_drain_wait_ns=p8_target_drain_ns=0;
    p8_evidence_ns=p8_encode_write_ns=0;
    p8_phase_stamp=0;
    int rc=pgwt_cp_writer_attempt(p8_writer);
    unsigned long end=mono_ns();
    next=end+ms*1000000UL;
    /* no fabricated W or catch-up attempts */
    printf("CP_COST barrier_ns=%lu fsync_ns=%lu directory_ns=%lu whole_ns=%lu "
    "drain_wait_ns=%lu target_drain_ns=%lu evidence_ns=%lu encode_write_ns=%lu\n",
    p8_barrier_ns,p8_fsync_ns,p8_directory_ns,end-start,p8_drain_wait_ns,
    p8_target_drain_ns,p8_evidence_ns,p8_encode_write_ns);
    fflush(stdout);
    return rc;
}
static void p8_destroy(void)
{
    if (p8_object_fd>=0) close(p8_object_fd);
    if (p8_table_fd>=0) close(p8_table_fd);
    pgwt_cp_writer_close(p8_writer);
    p8_writer=NULL;
    if (o) {
        fclose(o);
        o=NULL;
    }
    if (p8_dir>=0) {
        close(p8_dir);
        p8_dir=-1;
    }
    long page=sysconf(_SC_PAGESIZE);
    for (unsigned i=0;i<p8_ncpu;++i) {
        if (mr[i].consumer && mr[i].consumer!=MAP_FAILED) munmap(mr[i].consumer,(size_t)page);
        if (mr[i].prod_map && mr[i].prod_map!=MAP_FAILED) munmap(mr[i].prod_map,(size_t)page+2*mr[i].size);
        if (mr[i].fd>=0) close(mr[i].fd);
    }
    for (unsigned i=0;i<reader_threads;++i) {
        if (workers[i].epfd>=0) close(workers[i].epfd);
    }
}
static int capture_main(int argc, char **argv) {
    if (argc < 8) {
        fprintf(stderr, "usage\n");
        return 2;
    }
    unsigned mode = atoi(argv[1]), pm = atoi(argv[2]);
    const char *bin = argv[3];
    unsigned long load = strtoul(argv[5], 0, 16), mwei = strtoul(argv[6], 0, 16);
    if(getenv("K16_SWITCHES")) {
        fprintf(stderr,"F7 has no optimisation switches\n");
        return 2;
    }
    unsigned r1=1;
    if (getenv("K16_READER") && strcmp(getenv("K16_READER"),"1")) return 2;
    if (!strcmp(argv[7],"-")) return 2;
    unsigned capacity=1, ring_bytes=getenv("K15_RING_BYTES") ? strtoul(getenv("K15_RING_BYTES"),0,0) : 1u<<25;
    // Refuse test settings before any query, open, load or attach.
    unsigned test=getenv("K16G_TEST") && !strcmp(getenv("K16G_TEST"),"1");
    test_enabled=test;
    extern char **environ;
    for(char **ep=environ;*ep;ep++) if(!strncmp(*ep,"K16G_",sizeof("K16G_")-1) && strncmp(*ep,"K16G_TEST=",sizeof("K16G_TEST=")-1) && !test) {
        fprintf(stderr,"K16G test settings require K16G_TEST=1: %.*s\n",(int)(strchr(*ep,'=')-*ep),*ep);
        return 2;
    }
    const char *test_envs[]={
        "K18_STATE_CAPACITY","K19_POINTER_CAPACITY","K16_CAPACITY","K16_LOAD_ONLY","K15_NOGATE","K15_RA1","K15_RA2","K16_MUTANT_SKIP_EVERY","K21_NO_EARLY_SETTINGS","K21_NO_TERMINAL","PGWT_CP_NO_BARRIER","PGWT_CP_INTERVAL_MS"
    };
    for(unsigned i=0;i<sizeof(test_envs)/sizeof(*test_envs);i++) if(getenv(test_envs[i]) && !test) {
        fprintf(stderr,"%s requires K16G_TEST=1\n",test_envs[i]);
        return 2;
    }
    if(test && getenv("K16G_LINK_LIMIT")) {
        link_limit=strtoul(getenv("K16G_LINK_LIMIT"),0,0);
        if(!link_limit || link_limit>sizeof links/sizeof *links) return 2;
    }
    if(!(mode&32) || (!test && mode!=32)) {
        fprintf(stderr,"F7 exact wake split required; diagnostic modes require K16G_TEST=1\n");
        return 2;
    }
    unsigned skip_reset=getenv("K16H_MUTANT_SKIP_RESET") ? atoi(getenv("K16H_MUTANT_SKIP_RESET")) : 0;
    unsigned skip_seed=getenv("K16H_MUTANT_SKIP_SEED") ? atoi(getenv("K16H_MUTANT_SKIP_SEED")) : 0;
    unsigned validate_reset=getenv("K16H_VALIDATE_RESET") ? atoi(getenv("K16H_VALIDATE_RESET")) : 0;
    if((skip_reset || skip_seed || validate_reset) && !test) {
        fprintf(stderr,"H mutants require K16G_TEST=1\n");
        return 2;
    }
    printf("K16H_TEST_SETTINGS skip_reset=%u skip_seed=%u\n",skip_reset,skip_seed);
    unsigned ih=getenv("K16G_INJECT_HOOK") ? strtoul(getenv("K16G_INJECT_HOOK"),0,0) : 0;
    unsigned ie=getenv("K16G_INJECT_EVERY") ? strtoul(getenv("K16G_INJECT_EVERY"),0,0) : 0;
    unsigned is=getenv("K16G_INJECT_STAGE") ? strtoul(getenv("K16G_INJECT_STAGE"),0,0) : 0;
    unsigned iend=getenv("K16G_INJECT_END") ? strtoul(getenv("K16G_INJECT_END"),0,0) : 0;
    drop_failure=getenv("K16G_MUTANT_DROP_FAILURE") ? strtoul(getenv("K16G_MUTANT_DROP_FAILURE"),0,0) : 0;
    mutant_every=getenv("K16_MUTANT_SKIP_EVERY") ? strtoul(getenv("K16_MUTANT_SKIP_EVERY"),0,0) : 0;
    if((mutant_every || (mode&2)) && !test) {
        fprintf(stderr,"mutants require K16G_TEST=1\n");
        return 2;
    }
    if(ih>6 || is>6 || iend>1 || (iend && (ih!=4 || is!=4)) || (ie && !ih)) {
        fprintf(stderr,"invalid K16G injection selector\n");
        return 2;
    }
    printf("K16G_TEST_SETTINGS test=%u hook=%u every=%u stage=%u store_end=%u drop_failure=%u skip_every=%u mode_mutant=%u\n",test,ih,ie,is,iend,drop_failure,mutant_every,!!(mode&2));
    fflush(stdout);
    unsigned long mapping=0;
    char proc_exe[64],attach_bin[64];
    snprintf(proc_exe,sizeof proc_exe,"/proc/%u/exe",pm);
    binary_fd=open(proc_exe,O_RDONLY|O_CLOEXEC);
    if(binary_fd<0 || same_binary(pm,bin,&mapping)) return 2;
    snprintf(attach_bin,sizeof attach_bin,"/proc/self/fd/%d",binary_fd);
    p8_table_fd=open(argv[4],O_RDONLY|O_CLOEXEC);
    if (p8_table_fd<0) return 2;
    char table_artifact[64];
    snprintf(table_artifact,sizeof table_artifact,"/proc/self/fd/%d",p8_table_fd);
    const struct pointer_build *build=pointer_build(bin,load,table_artifact);
    if(!build) return 2;
    unsigned long bias=load ? 0 : mapping;
    unsigned long local=read_local(pm,build->mwei+bias);
    if(mwei!=build->mwei+bias || !local || local!=build->local+bias) {
        fprintf(stderr,"POINTER_LOCAL REFUSED mwei=%lx expected_mwei=%lx local=%lx expected_local=%lx\n",mwei,build->mwei+bias,local,build->local+bias);
        return 2;
    }
    if(!test && (build->mode & ~0x380u)) {
        fprintf(stderr,"BUILD_TABLE REFUSED diagnostic mode=%u\n",build->mode);
        return 2;
    }
    mode|=build->mode;
    {
        if(getenv("K16_CAPACITY")) capacity=strtoul(getenv("K16_CAPACITY"),0,0);
        else {
            // argv config is passed through environment; refuse a missing/failed query.
            const char *psql=getenv("K16_PSQL"), *port=getenv("K16_PORT");
            if(!psql || !port) {
                fprintf(stderr,"POINTER_CAPACITY requires K16_PSQL and K16_PORT or K16_CAPACITY\n");
                return 2;
            }
            for(const char *q=psql;*q;q++) if(!strchr("/abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-",*q)) return 2;
            for(const char *q=port;*q;q++) if(*q<'0'||*q>'9') return 2;
            char cmd[1024];
            snprintf(cmd,sizeof cmd,"%s -U postgres -h 127.0.0.1 -p %s -qAtc \"select 2 * (current_setting('max_connections')::int + coalesce(current_setting('autovacuum_worker_slots',true),current_setting('autovacuum_max_workers'))::int + current_setting('max_worker_processes')::int + current_setting('max_wal_senders')::int + 1) + 1024 + 64\" postgres",psql,port);
            FILE *f=popen(cmd,"r");
            unsigned cap=0;
            int nr=f ? fscanf(f,"%u",&cap) : 0;
            int rc=f ? pclose(f) : -1;
            if(nr!=1 || rc || !cap) {
                fprintf(stderr,"POINTER_CAPACITY process-limit query failed\n");
                return 2;
            }
            capacity=cap;
        }
        if(!capacity || capacity>(1u<<22)) {
            fprintf(stderr,"POINTER_CAPACITY invalid capacity\n");
            return 2;
        }
    }
    int output_fd=open(argv[7],O_WRONLY|O_CREAT|O_EXCL|O_CLOEXEC|O_NOFOLLOW,0600);
    o=output_fd>=0 ? fdopen(output_fd,"wb"):NULL;
    if (!o && output_fd>=0) close(output_fd);
    output_opened=!!o;
    failure_reason="container output open failed";
    if (!o) {
        perror("output file");
        return 1;
    }
    struct kernel_state kernel_start;
    failure_reason="kernel settings refused";
    kernel_state(&kernel_start);
    initial_kernel=kernel_start;
    record_kernel(&kernel_start,1);
    if(kernel_start.ftrace!=1) {
        run_text(72,0,1,"ftrace unavailable or disabled");
        return 1;
    }
    if(strcmp(kernel_start.model,"none") && strcmp(kernel_start.model,"voluntary") &&
    !(test && getenv("K16G_ALLOW_PREEMPT"))) {
        run_text(72,0,1,"preemption model refused");
        return 2;
    }
    record_bytes=64;
    mutant_every=getenv("K16_MUTANT_SKIP_EVERY") ? strtoul(getenv("K16_MUTANT_SKIP_EVERY"),0,0) : 0;
    failure_reason="recorder object load failed";
    p8_object_fd=open(test && getenv("K16G_OBJECT") ? getenv("K16G_OBJECT") : "k22.bpf.o",O_RDONLY|O_CLOEXEC);
    if (p8_object_fd<0) return 1;
    char object_artifact[64];
    snprintf(object_artifact,sizeof object_artifact,"/proc/self/fd/%d",p8_object_fd);
    struct bpf_object *ob = bpf_object__open_file(object_artifact, NULL);
    if(ob && !libbpf_get_error(ob)) {
        // Both maps refuse overflow; capacity describes this server, not pid_max.
        bpf_map__set_max_entries(bpf_object__find_map_by_name(ob,"bstate"),getenv("K18_STATE_CAPACITY") ? strtoul(getenv("K18_STATE_CAPACITY"),0,0) : capacity);
        bpf_map__set_max_entries(bpf_object__find_map_by_name(ob,"pointers"),getenv("K19_POINTER_CAPACITY") ? strtoul(getenv("K19_POINTER_CAPACITY"),0,0) : capacity);
    }
    if (!ob || libbpf_get_error(ob)) {
        printf("K15 open FAIL\n");
        return 1;
    }
    owned_ob=ob;
    struct bpf_map *m;
    int set = 0;
    bpf_object__for_each_map(m, ob) {
        const char *n = bpf_map__name(m);
        size_t l = strlen(n);
        if (l >= 7 && !strcmp(n + l - 7, ".rodata")) {
            struct {
                unsigned pm, mode;
                unsigned long mwei, local, ra1, ra2;
                unsigned ring_bytes,reader,inject_hook,inject_every,inject_stage,inject_end;
                unsigned long tick_ns;
            }
            rd = {
                pm, mode & 0x3f3, mwei, local,
                getenv("K15_RA1") ? strtoul(getenv("K15_RA1"), 0, 16) : 0x842070UL, getenv("K15_RA2") ? strtoul(getenv("K15_RA2"), 0, 16) : 0x8420b0UL, ring_bytes,r1,
                ih,ie,is,iend,1000000000UL/(unsigned long)sysconf(_SC_CLK_TCK)
            };
            set = !bpf_map__set_initial_value(m, &rd, sizeof rd);
        }
    }
    {
        struct bpf_program *bp;
        bpf_object__for_each_program(bp, ob) {
            /* kernels without io_uring (EL8 4.18): do not load its hooks */
            const char *n = bpf_program__name(bp);
            if (!(mode & 512) && !strncmp(n, "f_uring", 7)) bpf_program__set_autoload(bp, false);
            if (!(mode & (256 | 512)) && !strncmp(n, "f_pwrite", 8)) bpf_program__set_autoload(bp, false);
        }
    }
    struct bpf_map *p8_outer=bpf_object__find_map_by_name(ob,"rbs");
    struct bpf_map *p8_inner=p8_outer ? bpf_map__inner_map(p8_outer):NULL;
    if (!p8_inner || bpf_map__max_entries(p8_inner)!=ring_bytes) {
        fprintf(stderr,"INNER_TEMPLATE REFUSED capacity differs from frozen object\n");
        return 2;
    }
    if (!set || bpf_object__load(ob)) {
        printf("K15 load FAIL set=%d\n", set);
        return 1;
    }
    if(program_baseline(ob)) {
        perror("PROGRAM_BASELINE");
        return 1;
    }
    printf("F7 verifier PASS mode=%u capacity=%u reader=%u record_bytes=%u ring_bytes=%u\n",mode,capacity,r1,record_bytes,ring_bytes);
    if(getenv("K16_LOAD_ONLY")) {
        failure_reason="load only";
        return 0;
    }
    /* one ring per possible CPU, placed in the array of maps BEFORE anything is attached */
    int ring0_fd=-1;
    struct ring_buffer *rb = NULL;
    int ncpu = libbpf_num_possible_cpus(), rings = 0, ofd = bpf_map__fd(bpf_object__find_map_by_name(ob, "rbs"));
    unsigned possible_count=0;
    if (ncpu<1 || ncpu>256 || p8_read_possible(p8_cpu_ids,&possible_count) || possible_count!=(unsigned)ncpu) return 1;
    for (unsigned i=0;i<256;++i) p8_cpu_rank[i]=256;
    for (unsigned i=0;i<possible_count;++i) p8_cpu_rank[p8_cpu_ids[i]]=i;
    for (unsigned c = 0; c < (unsigned)ncpu && c < 256; c++) {
        int fd = ring_create(ring_bytes);
        unsigned cpu=p8_cpu_ids[c];
        if (fd < 0 || bpf_map_update_elem(ofd, &cpu, &fd, 0)) {
            printf("K15 ring FAIL cpu=%u\n", c);
            return 1;
        }
        if(!c) ring0_fd=fd;
        if(r1) {
            if(map_ring(c,fd,ring_bytes)) {
                perror("F7 mmap");
                return 1;
            }
        }
        else {
            if (!rb) rb = ring_buffer__new(fd, on_ev, NULL, NULL);
            else if (ring_buffer__add(rb, fd, on_ev, NULL)) {
                printf("K15 ring add FAIL cpu=%u\n", c);
                return 1;
            }
        }
        rings++;
    }
    if ((!r1 && !rb) || rings != ncpu) {
        printf("K15 ring FAIL rings=%d cpus=%d\n", rings, ncpu);
        return 1;
    }
    failure_reason="recorder attachment failed";
    struct bpf_link *sync_link=NULL;
    int nl = 0, nf = 0, n_sys = 0, n_sched = 0, natstore = 0;
    const char *hooks[] = {
        "f_epoll_in", "f_epoll_out", "f_pread_in", "f_pread_out", "f_preadv_in", "f_preadv_out", "f_pwrite_in", "f_pwrite_out", "f_pwritev_in", "f_pwritev_out", "f_uring_in", "f_uring_out"
    };
    int nh = (mode & 64) ? 0 : (mode & 512) ? 12 : (mode & 256) ? 10 : 6;
    /* 64 = oracle: no kernel-call hooks; 256 = also the write calls; 512 = also io_uring_enter */
    for (int i = 0; i < nh; i++) {
        if (att(ob, hooks[i])) nl++;
        else nf++;
    }
    n_sys = nlinks;
    /* links[0..n_sys) = kernel-call hooks; then s_exit and the scheduler hooks */
    if (att(ob, "s_exit")) nl++;
    else nf++;
    if (!(mode & 8)) {
        if (att(ob, "s_switch")) nl++;
        else nf++;
    }
    if (mode & 33) {
        if (att(ob, "s_wakeup")) nl++;
        else nf++;
    }
    /* wakeup hook: validation (1) or exact wake accounting (32) */
    n_sched = nlinks - n_sys;
    /* s_exit, s_switch, s_wakeup: detached LAST */
    if (!(mode & 4)) {
        unsigned long site,probe,tval;
        char kind[32];
        int afd = bpf_map__fd(bpf_object__find_map_by_name(ob, "atv"));
        for(unsigned row=0;row<build->nrows;row++) {
            const char *line=build->rows[row];
            tval=0;
            int nf4;
            char fields[512];
            if(line[0]!=((mode&64) ? 'O' : 'H') || line[1]!=' ') continue;
            const char *binding=strstr(line," B ");
            if(!binding) {
                fprintf(stderr,"STORE_BYTES REFUSED missing binding\n");
                return 2;
            }
            size_t fields_len=binding-line;
            memcpy(fields,line,fields_len);
            fields[fields_len]=0;
            nf4=sscanf(fields+2,"%lx %lx %31s %lx",&site,&probe,kind,&tval);
            if(nf4<3) {
                nf++;
                continue;
            }
            if(!strcmp(kind,"atstore") && nf4<4) {
                fprintf(stderr,"BUILD_TABLE REFUSED missing atstore value\n");
                return 2;
            }
            unsigned char actual[8],expected[8];
            char hex[17];
            int bytes_ok=binding && sscanf(binding," B %16s",hex)==1 && strlen(hex)==16;
            for(unsigned j=0;bytes_ok && j<8;j++) {
                unsigned v;
                if(sscanf(hex+2*j,"%2x",&v)!=1) bytes_ok=0;
                else expected[j]=v;
            }
            if(!bytes_ok || pread(binary_fd,actual,8,probe-load)!=8 || memcmp(actual,expected,8)) {
                fprintf(stderr,"STORE_BYTES REFUSED probe=%lx\n",probe);
                return 2;
            }
            printf("STORE_BYTES PASS probe=%lx\n",probe);
            const char *pn = !strcmp(kind, "wes1") ? "p_retry1" : !strcmp(kind, "wes2") ? "p_retry2" : !strcmp(kind, "wes3") ? "p_latch" : !strcmp(kind, "atstore") ? "p_store_at" : !strcmp(kind, "witness") ? "p_wit" : "p_store";
            if (!strcmp(kind, "atstore")) {
                /* value of this store from the site table, keyed by its run-time address */
                unsigned long ip = probe + bias;
                unsigned tv = (unsigned)tval;
                if (nf4 < 4 || bpf_map_update_elem(afd, &ip, &tv, 0)) {
                    nf++;
                    fprintf(stderr, "atstore table fail %lx\n", probe);
                    continue;
                }
                natstore++;
            }
            struct bpf_link *l = bpf_program__attach_uprobe(bpf_object__find_program_by_name(ob, pn), false, -1, attach_bin, probe - load);
            if (!l || libbpf_get_error(l)) {
                nf++;
                fprintf(stderr, "attach fail %lx\n", probe);
            }
            else {
                if(keep_link(l)) nl++;
                else nf++;
            }
        }
    }
    {
        if(attach_pointers(ob,attach_bin,build,skip_reset)) return 1;
        if(validate_reset && attach_reset_checks(ob,attach_bin,load)) return 1;
        if(!att(ob,"s_fork")) return 1;
        {
            sync_link=bpf_program__attach(bpf_object__find_program_by_name(ob,"s_sync_audit"));
            if(!sync_link || libbpf_get_error(sync_link)) return 1;
            owned_sync=sync_link;
            sync_audit_fd=bpf_map__fd(bpf_object__find_map_by_name(ob,"sync_calls"));
        }
    }
    {
        struct bpf_map *bm;
        bpf_object__for_each_map(bm, ob) {
            const char *n = bpf_map__name(bm);
            size_t l = strlen(n);
            if (l >= 4 && !strcmp(n + l - 4, ".bss")) gate_fd = bpf_map__fd(bm);
        }
    }
    unsigned long marker=control_offset();
    struct bpf_link *control_link=marker ? bpf_program__attach_uprobe(bpf_object__find_program_by_name(ob,"p_coverage_control"),false,getpid(),"/proc/self/exe",marker) : NULL;
    if(!control_link || libbpf_get_error(control_link)) {
        fprintf(stderr,"coverage control attach FAIL\n");
        return 1;
    }
    owned_control=control_link;
    struct coverage_state coverage={
        0
    };
    if(gate_set(4,&coverage) || seed_pointers(ob,pm,mwei,local,skip_seed)) return 1;
    if (coverage.pad!=(unsigned)getpid()) {
        fprintf(stderr,"CP_AUDIT_OWNER REFUSED owner=%u loader=%u\n",coverage.pad,(unsigned)getpid());
        return 1;
    }
    printf("CP_AUDIT_OWNER loader_pid=%u observed_owner=%u\n",(unsigned)getpid(),coverage.pad);
    if (p8_open(ob,ofd,(unsigned)ncpu,argv[7],table_artifact)) return 1;
    int gate_ok = !nf && (getenv("K15_NOGATE") ? 1 : !gate_set(1,&coverage));
    /* coverage starts HERE for every producer at once; K15_NOGATE = diagnostic: everything attached, gate never opened */
    struct timespec tg;
    clock_gettime(CLOCK_MONOTONIC, &tg);
    unsigned long t_open = tg.tv_sec * 1000000000UL + tg.tv_nsec;
    /* taken AFTER the gate is open */
    printf("K15 mode=%u attached=%d failed=%d rings=%d local=%lx atstore=%d gate=%s gate_open=%lu %s\n", mode, nl, nf, rings, read_local(pm, mwei), natstore, gate_ok ? "open" : "FAIL", t_open, (nf || !gate_ok) ? "FAIL" : "ok");
    fflush(stdout);
    if (!gate_ok) return 1;
    if (nf) return 1;
    signal(SIGINT, on_int);
    signal(SIGTERM, on_int);
    if(r1) {
        reader_threads=getenv("K16_THREADS") ? strtoul(getenv("K16_THREADS"),0,0) : ((unsigned long)ncpu+7)/8;
        if(!reader_threads || reader_threads>(unsigned)ncpu || reader_threads>256 || start_readers(rings)) {
            fprintf(stderr,"F7 reader start failed\n");
            return 1;
        }
        printf("F7 R1 threads=%u policy=SCHED_OTHER timeout_ms=20 watermark=25%% mutant_every=%u\n",reader_threads,mutant_every);
        fflush(stdout);
    }
    unsigned poll_us = getenv("K15_POLL_US") ? (unsigned)atoi(getenv("K15_POLL_US")) : 1000;
    failure_reason="recording or finalization failed";
    while (!stop && !reader_error) {
        if (p8_tick()) {
            reader_error=1;
            break;
        }
        usleep(poll_us);
    }
    // One synchronous BPF action closes admission, then records the boundary.
    // Admitted producers timestamp before testing the gate; detach synchronizes
    // with any producer that was already running when the action closed it.
    if(gate_set(2,&coverage)) {
        fprintf(stderr,"gate close FAIL\n");
        return 1;
    }
    unsigned long t_stop=coverage.stop_ns;
    if (p8_ring_identity(false,true)) {
        fprintf(stderr,"FINAL_RING_IDENTITY REFUSED\n");
        return 1;
    }
    stop_evidence(t_stop);
    for (int i = 0; i < n_sys; i++) drop_link(i);
    for (int i = n_sys + n_sched; i < nlinks; i++) drop_link(i);
    if(quiesce(ofd,r1 ? mr[0].fd : ring0_fd)) return 1;
    if(gate_set(3,&coverage)) {
        fprintf(stderr,"bookkeeping close FAIL\n");
        return 1;
    }
    for(int i=n_sys;i<n_sys+n_sched;i++) drop_link(i);
    if(quiesce(ofd,r1 ? mr[0].fd : ring0_fd)) return 1;
    printf("DETACH_BOOKKEEPING_QUIESCENT stop_ns=%lu\n",t_stop);
    if(r1) {
        reader_stop=1;
        for(unsigned t=0;t<reader_threads;t++) pthread_join(workers[t].thread,NULL);
        nstarted_readers=0;
    }
    else ring_buffer__consume(rb);
    unsigned long live_entries=0;
    unsigned long live_events[5]={
        0
    }, live_nonwait[2]={
        0
    }, live_waits[2]={
        0
    }, live_gap[5]={
        0
    };
    /* K20: observed start, no end recorded before coverage closed. The call may still be open.
     * Kinds53/54 end is a COVERAGE boundary, never a return or an end upper bound.
     * Flag2048 makes that field role explicit; subtraction is not a wait duration. */
    {
        unsigned long now = t_stop;
        int bfd = bpf_map__fd(bpf_object__find_map_by_name(ob, "bstate"));
        unsigned key, next, *kp = NULL;
        struct bst b;
        while (!bpf_map_get_next_key(bfd, kp, &next)) {
            key = next;
            kp = &key;
            unsigned pid=key;
            if(bpf_map_lookup_elem(bfd,&key,&b)) continue;
            live_entries++;
            {
                for(int i=0;i<5;i++) live_events[i]+=b.events[i];
                for(int i=0;i<2;i++) {
                    live_nonwait[i]+=b.nonwait[i];
                    live_waits[i]+=b.waits[i];
                }
            }
            // Finish a still-off-CPU stretch only to the boundary, on the snapshot
            // copy. All scheduler hooks have been destroyed and the map is stable.
            if(b.t_out && b.t_out<t_stop) {
                unsigned long tw=b.t_wake;
                if(b.out_rq) b.pre_cum+=t_stop-b.t_out;
                else if((mode&32) && tw>=b.t_out && tw<=t_stop) {
                    b.slp_cum+=tw-b.t_out;
                    b.pre_cum+=t_stop-tw;
                }
                else b.slp_cum+=t_stop-b.t_out;
            }
            for (int w = 0; w < 2; w++) {
                unsigned long st = w ? b.k_start : b.l_start;
                if (!st) continue;
                if(st>t_stop) {
                    fprintf(stderr,"DETACH_START_AFTER_STOP pid=%u start=%lu stop=%lu\n",pid,st,t_stop);
                    p8_reader_failed();
                    continue;
                }
                struct rec r;
                memset(&r, 0, sizeof r);
                r.ts = st;
                r.end = now;
                r.pre0 = b.pre0;
                r.slp0 = b.slp0;
                r.pre1 = b.pre_cum;
                r.slp1 = b.slp_cum;
                r.flags = 32 | ((mode & 32) ? 16 : 0);
#ifndef K20_MUTANT_STOP
                r.flags |= 2048;
                /* end field is coverage boundary; actual end is unknown */
#endif
                r.pid = pid;
                r.val = w ? b.k_val : b.l_val;
                r.seq = ++b.seq;
                if (r.seq == 1) r.flags |= 8;
                /* lead 2026-11-28: first-record flag when the open wait is the pid's only record (handover 2.3 item 2) */ r.kind = w ? 54 : 53;
                if(w ? b.k_pending : b.l_pending) r.flags |= 256;
                if(b.inprobe==2) r.flags|=512;
                on_ev(NULL,&r,sizeof r);
            }
            if(b.address_gap) {
                struct rec r={
                    .ts=b.address_gap,.end=now,.pid=pid,.val=3,.seq=++b.seq,.kind=68,.flags=(mode&32) ? 16 : 0
                };
                if(r.seq==1) r.flags|=8;
                on_ev(NULL,&r,sizeof r);
            }
            if(b.gap_start>t_stop) {
                fprintf(stderr,"DETACH_GAP_AFTER_STOP pid=%u start=%lu stop=%lu\n",pid,b.gap_start,t_stop);
                p8_reader_failed();
                continue;
            }
            if(b.gap_start) {
                struct rec r={
                    .ts=b.gap_start,.end=now,.pre0=b.gap_hooks,.pre1=b.gap_waits,.slp0=b.gap_stores,.pid=pid,.val=3,.seq=++b.seq,.kind=61,.flags=(mode&32) ? 16 : 0
                };
                if(r.seq==1) r.flags|=8;
                live_gap[0]++;
                live_gap[1]+=now-b.gap_start;
                live_gap[2]+=b.gap_hooks;
                live_gap[3]+=b.gap_waits;
                live_gap[4]+=b.gap_stores;
                on_ev(NULL,&r,sizeof r);
            }
        }
    }
    if(r1) {
        // Bookkeeping can still emit diagnostic records after workers stopped.
        // Its links are now quiescent: drain each ring once more before fclose.
        unsigned char *tail=malloc(1u<<20);
        if(!tail) p8_reader_failed();
        else {
            for(unsigned t=0;t<reader_threads;t++) drain_bulk(&workers[t],tail);
            free(tail);
        }
    }
    else ring_buffer__consume(rb);
    if(sync_link) bpf_link__destroy(sync_link);
    owned_sync=NULL;
    bpf_link__destroy(control_link);
    owned_control=NULL;
    program_final();
    unsigned long c[6] = {
        0
    };
    {
        int nc = libbpf_num_possible_cpus();
        unsigned long v[nc];
        for (unsigned k = 0; k < 6; k++) if (!bpf_map_lookup_elem(bpf_map__fd(bpf_object__find_map_by_name(ob, "cnt")), &k, v)) for (int i = 0; i < nc; i++) c[k] += v[i];
    }
    struct rec nowake={
        .end=c[3],.kind=73,.flags=16
    };
    on_ev(NULL,&nowake,sizeof nowake);
    /* The outer single finalizer owns the output, including early returns. */
    printf("F7 reader_error=%d\n",reader_error);
    printf("CP_READER_ERRORS count=%llu\n",(unsigned long long)p8_reader_errors);
    {
        struct bpf_program *bp;
        bpf_object__for_each_program(bp, ob) {
            struct bpf_prog_info pi;
            unsigned len = sizeof pi;
            memset(&pi, 0, sizeof pi);
            if (!bpf_obj_get_info_by_fd(bpf_program__fd(bp), &pi, &len) && pi.run_cnt)
            printf("BPFSTAT %s run_cnt=%llu run_time_ns=%llu avg_ns=%.0f\n", bpf_program__name(bp), (unsigned long long)pi.run_cnt, (unsigned long long)pi.run_time_ns, (double)pi.run_time_ns / pi.run_cnt);
        }
    }
    printf("K15 gate_close=%lu\n", t_stop);
    /* same BPF action as gate close; producers cannot admit a later start */
    printf("K15 atstore_no_table=%lu witness=%lu\n", c[4], cnt[2]);
    printf("K15 drops=%lu table_full=%lu read_fail=%lu nowake=%lu write_err=%lu drained latch=%lu kcall=%lu store=%lu retry=%lu toend=%lu latchexit=%lu exit=%lu swout=%lu swin=%lu wakeup=%lu openexit=%lu opendetach=%lu\n",
    c[0], c[1], c[2], c[3], werr, cnt[20], cnt[22], cnt[1], cnt[30], cnt[31], cnt[32], cnt[50], cnt[40], cnt[41], cnt[42], cnt[51] + cnt[52], cnt[53] + cnt[54]);
    {
        struct read_stat {
            unsigned long events,calls,ptr_calls,word_calls,ptr_fail,word_fail,failed_events,injected,markers,recovered,unknown,eligible,nonwait,waits,gaps,gap_ns,gap_hooks,gap_waits,gap_stores,addr_unknown;
        };
        int nc=libbpf_num_possible_cpus(), fd=bpf_map__fd(bpf_object__find_map_by_name(ob,"readstats"));
        struct read_stat v[nc];
        for(unsigned h=1;h<=8;h++) {
            unsigned long sum[20]={
                0
            };
            if(bpf_map_lookup_elem(fd,&h,v)) {
                perror("readstats");
                return 1;
            }
            for(int c=0;c<nc;c++) for(int j=0;j<20;j++) sum[j]+=((unsigned long *)&v[c])[j];
            if(h<=5) sum[0]+=live_events[h-1];
            if(h<=2) {
                sum[12]+=live_nonwait[h-1];
                sum[13]+=live_waits[h-1];
            }
            if(h==4) for(int i=0;i<5;i++) sum[14+i]+=live_gap[i];
            printf("READSTAT hook=%u events=%lu calls=%lu pointer_calls=%lu word_calls=%lu pointer_fail=%lu word_fail=%lu failed_events=%lu injected=%lu markers=%lu recovered=%lu unknown=%lu eligible=%lu nonwait=%lu waits=%lu gaps=%lu gap_ns=%lu gap_hooks=%lu gap_waits=%lu gap_stores=%lu address_unknown=%lu\n",h,sum[0],sum[1],sum[2],sum[3],sum[4],sum[5],sum[6],sum[7],sum[8],sum[9],sum[10],sum[11],sum[12],sum[13],sum[14],sum[15],sum[16],sum[17],sum[18],sum[19]);
        }
        printf("READFAIL drained=%lu\n",cnt[60]);
    }
    {
        int nc=libbpf_num_possible_cpus(),fd=bpf_map__fd(bpf_object__find_map_by_name(ob,"pointer_counts"));
        unsigned long vals[nc],sums[5]={
            0
        };
        for(unsigned key=0;key<5;key++) if(!bpf_map_lookup_elem(fd,&key,vals)) for(int c=0;c<nc;c++) sums[key]+=vals[c];
        printf("POINTER_TRACK unknown_assign=%lu local_assign=%lu shared_assign=%lu unknown_reads=%lu map_fail=%lu\n",sums[0],sums[1],sums[2],sums[3],sums[4]);
        if(sums[4]) reader_error=1;
    }
    {
        int nc=libbpf_num_possible_cpus(),fd=bpf_map__fd(bpf_object__find_map_by_name(ob,"thread_counts"));
        unsigned long values[nc];
        for(unsigned key=0;key<16;key++) {
            unsigned long sum=0;
            if(bpf_map_lookup_elem(fd,&key,values)) {
                reader_error=1;
                continue;
            }
            for(int cpu=0;cpu<nc;cpu++) sum+=values[cpu];
            struct rec r={
                .ts=t_stop,.end=sum,.val=key,.kind=77,.flags=16
            };
            on_ev(NULL,&r,sizeof r);
            printf("K21_THREAD_IGNORED producer=%u count=%lu\n",key,sum);
        }
    }
    printf("STATE_CREATION attempts=%lu refused=%lu admitted_live=%lu admitted_exited=%lu\n",c[5],c[1],live_entries,cnt[50]);
    printf("F8_EXIT_STATUS code=%u\n",!!(reader_error || run_invalid || werr || c[0] || c[1] || c[4]));
    failure_reason=reader_error ? "reader or boundary validation failed" : run_invalid ? "coverage invalid" : werr ? "output write failed" : c[0] ? "records dropped" : c[1] ? "state refused" : c[4] ? "store table missing" : "capture complete";
    return (reader_error || run_invalid || werr || c[0] || c[1] || c[4]) ? 1 : 0;
}
// Single exit path for every return after opening output, including load/attach failures.
int main(int argc,char **argv) {
    int rc=capture_main(argc,argv);
    if(owned_control && gate_fd>=0) {
        struct coverage_state c={
            0
        };
        unsigned key=0;
        if(bpf_map_lookup_elem(gate_fd,&key,&c)) {
            run_text(72,0,2,"coverage state unreadable at cleanup");
            run_invalid=1;
        }
        else {
            if(c.gate && gate_set(2,&c)) {
                run_text(72,0,2,"gate close failed at cleanup");
                run_invalid=1;
            }
            if(c.stop_ns && !stop_evidence_written) stop_evidence(c.stop_ns);
            if(c.bookkeeping && gate_set(3,&c)) {
                run_text(72,0,2,"bookkeeping close failed at cleanup");
                run_invalid=1;
            }
        }
    }
    for(int i=0;i<nlinks;i++) drop_link(i);
    reader_stop=1;
    for(unsigned t=0;t<nstarted_readers;t++) pthread_join(workers[t].thread,NULL);
    nstarted_readers=0;
    if(owned_sync) bpf_link__destroy(owned_sync);
    if(owned_control) bpf_link__destroy(owned_control);
    if(owned_ob)bpf_object__close(owned_ob);
    if(binary_fd>=0)close(binary_fd);
    if(output_opened) {
        /* The container writer owns all stream flush/error accounting. */
        if(run_invalid || reader_error || werr) rc=rc ? rc : 1;
        if(rc) run_text(72,0,2,failure_reason);
        if(!(test_enabled && getenv("K21_NO_TERMINAL"))) {
            struct rec terminal={
                .ts=final_stop,.end=final_stop,.pre0=werr,.pre1=mono_ns(),.val=rc,.kind=78,.flags=(unsigned short)(16|(rc?32:0))
            };
            on_ev(NULL,&terminal,sizeof terminal);
        }
        /* The container writer owns all stream flush/error accounting. */
        if (!p8_writer || pgwt_cp_writer_finish(p8_writer)) werr++;
        if (o) {
            if (fclose(o)) werr++;
            o=NULL;
        }
        if(werr && !rc)rc=1;
        printf("K21_TERMINAL status=%d reason=%s write_errors=%lu\n",rc,failure_reason,werr);
    }
    p8_destroy();
    return rc;
}
