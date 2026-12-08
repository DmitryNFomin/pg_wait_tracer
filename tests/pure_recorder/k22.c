// F8 PR0-J3 test candidate. Fixed hash state, 64-byte records and tracked addresses.
// K16_READER=0: K15_POLL_US polling; =1: R1 with K16_THREADS workers.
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
/* mirror of struct bst in k15.bpf.c (state of one backend) */
struct bst { unsigned long wptr, l_start, k_start, pre0, slp0, pre_cum, slp_cum, t_out, mut, t_wake; unsigned l_val, k_val, seq, inprobe, first, out_rq, kflag; unsigned l_pending,k_pending; unsigned long events[5],nonwait[2],waits[2],gap_start,gap_hooks,gap_waits,gap_stores,last_failure_ts; unsigned syscall,call_open; unsigned long address_gap; };
static int ring_create(unsigned size) {   /* raw syscall: the libbpf call for this was renamed between 0.5 and 1.x */
    union bpf_attr a; memset(&a, 0, sizeof a); a.map_type = BPF_MAP_TYPE_RINGBUF; a.max_entries = size;
    return (int)syscall(__NR_bpf, BPF_MAP_CREATE, &a, sizeof a);
}
static int sync_audit_fd=-1;
static int audit_observable=1;
static int quiesce(int outer,int inner) {
    unsigned key=0; unsigned long before=0,after=0;
    if(sync_audit_fd>=0 && bpf_map_lookup_elem(sync_audit_fd,&key,&before)) return -1;
    // BPF_MAP_UPDATE_ELEM on a map-in-map waits in synchronize_rcu (EL8
    // backport and upstream 5.14/6.8/6.12). Reuse the SAME live ring.
    if(bpf_map_update_elem(outer,&key,&inner,BPF_ANY)) { perror("DETACH_RCU"); return -1; }
    if(sync_audit_fd>=0 && !audit_observable) {
        puts("DETACH_RCU_AUDIT UNOBSERVABLE function_tracing_off");
    }
    if(sync_audit_fd>=0 && audit_observable) {
        if(bpf_map_lookup_elem(sync_audit_fd,&key,&after) || after<=before) { fprintf(stderr,"DETACH_RCU_AUDIT FAIL before=%lu after=%lu\n",before,after); return -1; }
        printf("DETACH_RCU_AUDIT PASS synchronize_rcu_calls=%lu\n",after-before);
    }
    puts("DETACH_RCU PASS mechanism=map-in-map-update"); return 0;
}
static volatile int stop; static void on_int(int s) { stop = 1; }
static int gate_fd = -1;
struct coverage_state { unsigned gate, bookkeeping, tracking, pad; unsigned long stop_ns; };
// The uprobe is restricted to this loader PID and this executable's marker.
__attribute__((noinline)) void coverage_control(unsigned action) {
    __asm__ volatile("" : : "r"(action) : "memory");
}
static unsigned long control_offset(void) {
    if(elf_version(EV_CURRENT)==EV_NONE) return 0;
    int fd=open("/proc/self/exe",O_RDONLY); if(fd<0) return 0;
    Elf *elf=elf_begin(fd,ELF_C_READ,NULL); Elf_Scn *scn=NULL; unsigned long off=0;
    if(elf) while((scn=elf_nextscn(elf,scn))) {
        GElf_Shdr sh; if(!gelf_getshdr(scn,&sh) || sh.sh_type!=SHT_SYMTAB) continue;
        Elf_Data *data=elf_getdata(scn,NULL);
        for(size_t i=0;data && i<sh.sh_size/sh.sh_entsize;i++) {
            GElf_Sym sym; if(!gelf_getsym(data,i,&sym)) continue;
            const char *name=elf_strptr(elf,sh.sh_link,sym.st_name);
            if(name && !strcmp(name,"coverage_control")) {
                GElf_Shdr sec; if(gelf_getshdr(elf_getscn(elf,sym.st_shndx),&sec)) off=sym.st_value-sec.sh_addr+sec.sh_offset;
            }
        }
    }
    if(elf) elf_end(elf); close(fd); return off;
}
static int gate_set(unsigned action, struct coverage_state *state) {
    unsigned key=0;
    coverage_control(action);
    if(gate_fd<0 || bpf_map_lookup_elem(gate_fd,&key,state)) return -1;
    return action==1 ? state->gate!=1 : action==2 ? state->gate || !state->stop_ns : action==3 ? state->bookkeeping!=0 : state->tracking!=1;
}
static unsigned drop_failure;
static FILE *o; static unsigned long cnt[64], werr;
static pthread_mutex_t output_lock=PTHREAD_MUTEX_INITIALIZER;
static int output_opened,stop_evidence_written;
static unsigned test_enabled,nstarted_readers;
static unsigned long final_stop;
static const char *failure_reason="initialization failed";
static struct bpf_object *owned_ob;
static struct bpf_link *owned_control,*owned_sync;
struct rec { unsigned long ts, end, pre0, pre1, slp0, slp1; unsigned pid, val, seq; unsigned short kind, flags; };
_Static_assert(sizeof(struct rec)==64,"F7 record ABI");
static int on_ev(void *c, void *d, size_t sz) {
    unsigned short kind; memcpy(&kind,(char *)d+sz-4,2); if(kind==60 && drop_failure) return 0;
    pthread_mutex_lock(&output_lock);
    if (kind < 64) cnt[kind]++;
    if (o && fwrite(d, sz, 1, o) != 1) werr++;
    pthread_mutex_unlock(&output_lock);
    return 0;
}
static unsigned run_invalid;
struct kernel_state { char version[256],model[64]; int ftrace; };
static void kernel_state(struct kernel_state *s) {
    memset(s,0,sizeof *s); s->ftrace=-1; strcpy(s->model,"unreadable");
    struct utsname u;
    if(uname(&u)) return;
    snprintf(s->version,sizeof s->version,"%s",u.version);
    FILE *f=fopen("/proc/sys/kernel/ftrace_enabled","r");
    if(f) { if(fscanf(f,"%d",&s->ftrace)!=1) s->ftrace=-1; fclose(f); }
    char line[512]; f=fopen("/sys/kernel/debug/sched/preempt","r");
    if(f) {
        if(fgets(line,sizeof line,f)) {
            char *a=strchr(line,'('),*b=a ? strchr(a,')') : NULL;
            if(a && b && b-a>1 && b-a<(int)sizeof s->model) {
                memcpy(s->model,a+1,b-a-1); s->model[b-a-1]=0;
            }
        }
        fclose(f);
    } else {
        char path[512]; snprintf(path,sizeof path,"/boot/config-%s",u.release);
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
        struct rec r={.end=off,.val=category,.kind=kind,.flags=16|phase};
        size_t len=n-off<32 ? n-off : 32; memcpy(&r.pre0,text+off,len);
        on_ev(NULL,&r,sizeof r);
    }
}
static void record_kernel(const struct kernel_state *s,unsigned phase) {
    char ftrace[32]; snprintf(ftrace,sizeof ftrace,"%d",s->ftrace);
    run_text(71,1,phase,ftrace); run_text(71,2,phase,s->version); run_text(71,3,phase,s->model);
    printf("K19_KERNEL phase=%u ftrace_enabled=%d model=%s uname_v=%s\n",phase,s->ftrace,s->model,s->version);
}
static unsigned long mono_ns(void) {
    struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1000000000UL+t.tv_nsec;
}
static struct kernel_state initial_kernel;
static void stop_evidence(unsigned long stamp) {
    final_stop=stamp;
    if(stop_evidence_written) return;
    stop_evidence_written=1;
    if(test_enabled && getenv("K21_NO_EARLY_SETTINGS")) return;
    struct rec pending={.ts=stamp,.end=stamp,.kind=79,.flags=16};on_ev(NULL,&pending,sizeof pending);
    struct kernel_state state;kernel_state(&state);record_kernel(&state,2);
    audit_observable=state.ftrace==1;
    if(state.ftrace!=1 || strcmp(initial_kernel.model,state.model)) {
        run_text(72,0,2,"ftrace disabled or model changed");run_invalid=1;
    }
    pthread_mutex_lock(&output_lock);
    if(o && fflush(o)) werr++;
    pthread_mutex_unlock(&output_lock);
}
struct program_counter { struct bpf_program *program; unsigned long long before; int available; };
static struct program_counter program_counters[4096]; static unsigned nprograms;
static int program_baseline(struct bpf_object *ob) {
    struct bpf_program *bp;
    bpf_object__for_each_program(bp,ob) {
        int fd=bpf_program__fd(bp); if(fd<0) continue;
        if(nprograms==4096) return -1;
        struct bpf_prog_info pi={0}; unsigned len=sizeof pi;
        if(bpf_obj_get_info_by_fd(fd,&pi,&len)) return -1;
        struct program_counter *p=&program_counters[nprograms++];
        p->program=bp; p->before=pi.recursion_misses;
        p->available=len>=offsetof(struct bpf_prog_info,recursion_misses)+sizeof pi.recursion_misses;
    }
    return nprograms ? 0 : -1;
}
static void program_final(void) {
    unsigned unavailable_reported=0;
    for(unsigned i=0;i<nprograms;i++) {
        struct program_counter *p=&program_counters[i];
        struct bpf_prog_info pi={0}; unsigned len=sizeof pi;
        const char *name=bpf_program__name(p->program);
        if(bpf_obj_get_info_by_fd(bpf_program__fd(p->program),&pi,&len)) {
            run_text(72,0,2,"program info read failed"); run_invalid=1; continue;
        }
        int available=p->available && len>=offsetof(struct bpf_prog_info,recursion_misses)+sizeof pi.recursion_misses;
        unsigned long long delta=pi.recursion_misses-p->before;
        printf("K19_SKIP name=%s available=%d before=%llu after=%llu delta=%llu\n",name,available,p->before,(unsigned long long)pi.recursion_misses,delta);
        if(!available) {
            if(!unavailable_reported++) run_text(70,0,0,"skip counter unavailable");
            continue;
        }
        if(delta) {
            struct rec r={.end=delta,.pre0=p->before,.pre1=pi.recursion_misses,.kind=69,.flags=16};
            // Kernel program names are NUL-terminated within BPF_OBJ_NAME_LEN.
            memcpy(&r.slp0,pi.name,sizeof pi.name); on_ev(NULL,&r,sizeof r);
            run_invalid=1;
        }
    }
}
/* R1 owns each ring on exactly one NORMAL-priority thread. Kernel ring ABI:
 * mmap consumer RW at offset 0; producer RO then double-mapped data at PAGE_SIZE.
 * acquire producer/header, stop at BUSY, skip DISCARD, align header+payload to 8;
 * release consumer only after payload was copied to the output batch. */
struct mapped_ring { int fd; unsigned long *consumer, *producer; unsigned char *data; void *prod_map; unsigned long size, visited; };
static struct mapped_ring mr[256];

static _Atomic int reader_stop, reader_error;
static unsigned record_bytes=64, reader_threads, mutant_every;
struct worker { pthread_t thread; unsigned first,last; int epfd; };
static struct worker workers[256];
static void batch_write(unsigned char *buf,size_t n,unsigned long *counts) {
    if (!n) return;
    pthread_mutex_lock(&output_lock);
    for(unsigned i=0;i<64;i++) cnt[i]+=counts[i];
    if (o && fwrite(buf,1,n,o)!=n) werr++;
    pthread_mutex_unlock(&output_lock);
    memset(counts,0,64*sizeof(*counts));
}
static void drain_bulk(struct worker *w,unsigned char *buf) {
    size_t n=0; unsigned long counts[64]={0};
    for(unsigned i=w->first;i<w->last;i++) {
        struct mapped_ring *r=&mr[i];
        unsigned long pos=__atomic_load_n(r->consumer,__ATOMIC_RELAXED);
        unsigned long prod=__atomic_load_n(r->producer,__ATOMIC_ACQUIRE);
        while(pos<prod) {
            unsigned *hdr=(unsigned *)(r->data+(pos&(r->size-1)));
            unsigned len=__atomic_load_n(hdr,__ATOMIC_ACQUIRE);
            if(len&(1u<<31)) break;
            unsigned payload=len&((1u<<30)-1), step=(payload+8+7)&~7u;
            if(step>r->size || prod-pos<step || !step) { reader_error=1; break; }
            if(!(len&(1u<<30))) {
                if(payload!=record_bytes) { reader_error=1; break; }
                r->visited++;
                if(!mutant_every || r->visited%mutant_every) {
                    if(n+payload>(1u<<20)) { batch_write(buf,n,counts); n=0; }
                    memcpy(buf+n,(unsigned char *)hdr+8,payload);
                    unsigned short kind; memcpy(&kind,buf+n+record_bytes-4,2);
                    if(kind==60 && drop_failure) { /* test-only deliberate loss */ }
                    else { if(kind<64) counts[kind]++; n+=payload; }
                }
            }
            pos+=step;
            // This release is independent of file IO: copied bytes belong to this worker.
            __atomic_store_n(r->consumer,pos,__ATOMIC_RELEASE);
        }
    }
    batch_write(buf,n,counts);
}
static void *bulk_worker(void *arg) {
    struct worker *w=arg; unsigned char *buf=malloc(1u<<20);
    struct sched_param sp={0};
    if(!buf || pthread_setschedparam(pthread_self(),SCHED_OTHER,&sp)) { reader_error=1; free(buf); return NULL; }
    struct epoll_event ev[256];
    while(!reader_stop && !reader_error) {
        int rc=epoll_wait(w->epfd,ev,256,20);
        if(rc<0 && errno!=EINTR) { reader_error=1; break; }
        drain_bulk(w,buf);
    }
    drain_bulk(w,buf); free(buf); return NULL;
}
static int map_ring(unsigned c,int fd,unsigned size) {
    long page=sysconf(_SC_PAGESIZE); struct mapped_ring *r=&mr[c];
    r->fd=fd; r->size=size;
    r->consumer=mmap(NULL,page,PROT_READ|PROT_WRITE,MAP_SHARED,fd,0);
    r->prod_map=mmap(NULL,page+2ul*size,PROT_READ,MAP_SHARED,fd,page);
    if(r->consumer==MAP_FAILED || r->prod_map==MAP_FAILED) return -1;
    r->producer=r->prod_map; r->data=(unsigned char *)r->prod_map+page; return 0;
}
static int start_readers(unsigned rings) {
    for(unsigned t=0;t<reader_threads;t++) {
        struct worker *w=&workers[t]; w->first=t*rings/reader_threads; w->last=(t+1)*rings/reader_threads;
        if((w->epfd=epoll_create1(EPOLL_CLOEXEC))<0) return -1;
        for(unsigned c=w->first;c<w->last;c++) {
            struct epoll_event ev={.events=EPOLLIN|EPOLLET,.data.u32=c};
            if(epoll_ctl(w->epfd,EPOLL_CTL_ADD,mr[c].fd,&ev)) return -1;
        }
        if(pthread_create(&w->thread,NULL,bulk_worker,w)) return -1;
        nstarted_readers++;
    }
    return 0;
}
static struct bpf_link *links[4096]; static int nlinks;
static unsigned link_limit=sizeof links/sizeof *links;
static void drop_link(int i) { if(links[i]) { bpf_link__destroy(links[i]);links[i]=NULL; } }
static int keep_link(struct bpf_link *l) {
    if((unsigned)nlinks >= link_limit) {
        bpf_link__destroy(l); fprintf(stderr,"LINK_CAPACITY REFUSED\n"); return 0;
    }
    links[nlinks++]=l; return 1;
}
static int att(struct bpf_object *ob, const char *n) {
    struct bpf_link *l = bpf_program__attach(bpf_object__find_program_by_name(ob, n));
    if (!l || libbpf_get_error(l)) { fprintf(stderr, "attach fail %s\n", n); return 0; }
    return keep_link(l);
}
// The process-local wait word every backend starts with: the postmaster's own pointer still aims at it.
static unsigned long read_local(unsigned pm, unsigned long mwei) {
    char p[64]; unsigned long v = 0; snprintf(p, sizeof p, "/proc/%u/mem", pm);
    FILE *f = fopen(p, "rb"); if (!f) return 0;
    if (fseek(f, (long)mwei, SEEK_SET) || fread(&v, 8, 1, f) != 1) v = 0;
    fclose(f); return v;
}

struct pointer_key { unsigned pid,pad; unsigned long birth; };
struct pointer_state { unsigned long birth,address; unsigned state,source; };
struct pointer_site { unsigned long site; unsigned len; const char *bytes,*reg; unsigned reset; };
// Every build recipe is loaded from ONE identified table, including registers,
// local word, pointer variable and both hybrid/oracle store-probe lists.
struct pointer_build {
    char id[129]; unsigned long load,mwei,local; unsigned mode,count;
    struct pointer_site sites[16];
    unsigned nrows;
    char rows[4096][512];
};
static struct pointer_build recipe;
static int binary_fd=-1;
static int same_binary(unsigned pm,const char *bin,unsigned long *bias) {
    char proc[64],exe[PATH_MAX],path[PATH_MAX]; struct stat st,other;
    snprintf(proc,sizeof proc,"/proc/%u/exe",pm);
    ssize_t n=readlink(proc,exe,sizeof exe-1);
    if(n<0 || n>=(ssize_t)sizeof exe-1 || !realpath(bin,path)) return -1;
    exe[n]=0;
    if(strcmp(exe,path) || fstat(binary_fd,&st) || stat(bin,&other) || st.st_dev!=other.st_dev || st.st_ino!=other.st_ino) {
        fprintf(stderr,"BINARY_PATH REFUSED binary=%s exe=%s\n",path,exe); return -1;
    }
    snprintf(proc,sizeof proc,"/proc/%u/maps",pm); FILE *f=fopen(proc,"r"); if(!f) return -1;
    char line[PATH_MAX+256],mapped[PATH_MAX],perms[8]; unsigned long start,end,off; unsigned maj,min; unsigned long ino;
    int found=0;
    while(fgets(line,sizeof line,f)) {
        if(sscanf(line,"%lx-%lx %7s %lx %x:%x %lu %4095s",&start,&end,perms,&off,&maj,&min,&ino,mapped)==8 && !off && !strcmp(mapped,path)) {
            *bias=start; found=1; break;
        }
    }
    fclose(f); if(!found) return -1;
    printf("BINARY_PATH PASS binary=%s exe=%s mapping=%lx\n",path,exe,*bias); return 0;
}
static int load_recipe(const char *table) {
    FILE *f=fopen(table,"r"); if(!f) { perror("BUILD_TABLE"); return -1; }
    char line[512]; unsigned version=0;
    if(!fgets(line,sizeof line,f) || sscanf(line,"PGWT_TABLE %u %128s %lx %lx %lx %u",&version,recipe.id,&recipe.load,&recipe.mwei,&recipe.local,&recipe.mode)!=6 || version!=1) goto fail;
    while(fgets(line,sizeof line,f)) {
        if(line[0]=='H' || line[0]=='O') {
            if(recipe.nrows==4096 || !strchr(line,'\n')) goto fail;
            strcpy(recipe.rows[recipe.nrows++],line); continue;
        }
        if(strncmp(line,"P ",2)) continue;
        if(recipe.count==16) goto fail;
        struct pointer_site *s=&recipe.sites[recipe.count]; char hex[17],reg[8];
        if(sscanf(line,"P %lx %u %16s %7s %u",&s->site,&s->len,hex,reg,&s->reset)!=5 || !s->len || s->len>8 || strlen(hex)!=2*s->len || s->reset>1 ||
           (strcmp(reg,"di") && strcmp(reg,"ax") && strcmp(reg,"cx") && strcmp(reg,"si") && strcmp(reg,"dx"))) goto fail;
        unsigned char *bytes=calloc(8,1); if(!bytes) goto fail;
        for(unsigned j=0;j<s->len;j++) { unsigned v; if(sscanf(hex+2*j,"%2x",&v)!=1) { free(bytes); goto fail; } bytes[j]=v; }
        s->bytes=(char *)bytes; s->reg=strdup(reg); recipe.count++;
    }
    fclose(f); return recipe.count ? 0 : -1;
fail:
    fclose(f); fprintf(stderr,"BUILD_TABLE REFUSED invalid recipe %s\n",table); return -1;
}
static const struct pointer_build *pointer_build(const char *bin,unsigned long load,const char *table) {
    if(load_recipe(table)) return NULL;
    char id[129]={0}; int fd=binary_fd; Elf *elf=NULL;
    if(fd<0 || elf_version(EV_CURRENT)==EV_NONE || !(elf=elf_begin(fd,ELF_C_READ,NULL))) goto done;
    GElf_Ehdr eh;
    if(!gelf_getehdr(elf,&eh) || eh.e_machine!=EM_X86_64 || eh.e_ident[EI_DATA]!=ELFDATA2LSB) goto done;
    Elf_Scn *sec=NULL;
    while((sec=elf_nextscn(elf,sec))) {
        GElf_Shdr sh; if(!gelf_getshdr(sec,&sh) || sh.sh_type!=SHT_NOTE) continue;
        Elf_Data *data=elf_getdata(sec,NULL); if(!data) continue;
        size_t off=0,next,name,desc; GElf_Nhdr nh;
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
        printf("POINTER_BUILD_ID PASS id=%s load=%lx table=%s\n",id,load,table); return &recipe;
    }
    fprintf(stderr,"POINTER_BUILD_ID REFUSED id=%s table_id=%s load=%lx\n",*id ? id : "unavailable",recipe.id,load); return NULL;
}
// Bind every recipe to the binary bytes BEFORE attachment. Trap immediately after
// the pointer MOV: its source register is intact and the assignment has completed.
static int attach_pointers(struct bpf_object *ob,const char *bin,const struct pointer_build *build,unsigned skip_reset) {
    const struct pointer_site *sites=build->sites;
    unsigned n=build->count; unsigned long load=build->load;
    for(unsigned i=0;i<n;i++) {
        const struct pointer_site *s=&sites[i]; unsigned char bytes[8]={0};
        if(pread(binary_fd,bytes,s->len,s->site-load)!=(ssize_t)s->len || memcmp(bytes,s->bytes,s->len)) {
            fprintf(stderr,"POINTER_BYTES FAIL site=%lx\n",s->site); return -1;
        }
        printf("POINTER_BYTES PASS store=%lx probe=%lx register=%s reset=%u bytes=",s->site,s->site+s->len,s->reg,s->reset);
        for(unsigned j=0;j<s->len;j++) printf("%02x",bytes[j]); puts("");
    }
    for(unsigned i=0;i<n;i++) {
        const struct pointer_site *s=&sites[i]; if(skip_reset && s->reset) continue;
        char name[32]; snprintf(name,sizeof name,"p_ptr_%s",s->reg);
        struct bpf_link *l=bpf_program__attach_uprobe(bpf_object__find_program_by_name(ob,name),false,-1,bin,s->site+s->len-load);
        if(!l || libbpf_get_error(l)) { fprintf(stderr,"POINTER_ATTACH FAIL %lx\n",s->site); return -1; }
        if(!keep_link(l)) return -1;
    }
    return 0;
}
static int attach_reset_checks(struct bpf_object *ob,const char *bin,unsigned long load) {
    if(load!=0x400000) { fprintf(stderr,"reset caller witness is EL8-only\n"); return -1; }
    const unsigned long sites[]={0x8641c4,0x864000};
    const unsigned char bytes[][7]={{0xb8,0xff,0xff,0xff,0xff},{0x48,0x8b,0x1d,0x21,0xd5,0x6d,0x00}};
    const unsigned lens[]={5,7};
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
    char path[80],line[4096]; snprintf(path,sizeof path,"/proc/%u/stat",pid);
    FILE *f=fopen(path,"r"); if(!f) return -1;
    char *r=fgets(line,sizeof line,f); fclose(f); if(!r) return -1;
    char *tail=strrchr(line,')'); if(!tail || tail[2]=='Z' || tail[2]=='X') return -1;
    char *save=NULL,*part=strtok_r(tail+2," ",&save);
    for(unsigned i=0;part;i++,part=strtok_r(NULL," ",&save)) {
        if(i==1) *ppid=strtoul(part,NULL,10);
        if(i==19) { *birth=strtoul(part,NULL,10); return 0; }
    }
    return -1;
}
static int seed_pointers(struct bpf_object *ob,unsigned pm,unsigned long mwei,unsigned long local,unsigned skip) {
    int fd=bpf_map__fd(bpf_object__find_map_by_name(ob,"pointers"));
    DIR *d=opendir("/proc"); if(!d) return -1; struct dirent *ent;
    unsigned inserted=0,raced=0,failed=0;
    while((ent=readdir(d))) {
        char *end; unsigned pid=strtoul(ent->d_name,&end,10),parent=0,parent2=0;
        unsigned long born=0,born2=0;
        if(!pid || *end || proc_identity(pid,&parent,&born) || parent!=pm) continue;
        if(skip) { printf("POINTER_SEED SKIPPED pid=%u birth=%lu\n",pid,born); continue; }
        // Tracking is enabled once, after ALL lifecycle probes attach. The
        // map has no partial-attachment history; a live assignment may win NOEXIST.
        struct pointer_key key={pid,0,born};
        unsigned long address=getenv("K16G_SEED_FAIL") ? 0 : read_local(pid,mwei);
        if(proc_identity(pid,&parent2,&born2) || parent2!=pm || born2!=born) { raced++; continue; }
        struct pointer_state v={born,address,address==local ? 1u : address ? 2u : 0u,2};
        if(!address) { failed++; continue; }
        if(!bpf_map_update_elem(fd,&key,&v,BPF_NOEXIST)) {
            // Exit before insert: reject a zombie or vanished identity and
            // delete this lifetime only. Exit after insert deletes in s_exit.
            if(proc_identity(pid,&parent2,&born2) || parent2!=pm || born2!=born) {
                if(bpf_map_delete_elem(fd,&key) && errno!=ENOENT) { perror("POINTER_SEED reap"); closedir(d); return -1; }
                raced++; continue;
            }
            inserted++; printf("POINTER_SEED pid=%u birth=%lu address=%lx state=%u\n",pid,born,address,v.state);
        } else if(errno==EEXIST) raced++;
        else { perror("POINTER_SEED"); closedir(d); return -1; }
    }
    closedir(d);
    printf("POINTER_SEED_DONE inserted=%u probe_won_or_exited=%u unavailable=%u skip=%u\n",inserted,raced,failed,skip);
    return 0;
}
static int capture_main(int argc, char **argv) {
    if (argc < 8) { fprintf(stderr, "usage\n"); return 2; }
    unsigned mode = atoi(argv[1]), pm = atoi(argv[2]); const char *bin = argv[3];
    unsigned long load = strtoul(argv[5], 0, 16), mwei = strtoul(argv[6], 0, 16);
    if(getenv("K16_SWITCHES")) { fprintf(stderr,"F7 has no optimisation switches\n"); return 2; }
    unsigned r1=getenv("K16_READER") ? atoi(getenv("K16_READER")) : 0;
    unsigned capacity=1, ring_bytes=getenv("K15_RING_BYTES") ? strtoul(getenv("K15_RING_BYTES"),0,0) : 1u<<25;
    // Refuse test settings before any query, open, load or attach.
    unsigned test=getenv("K16G_TEST") && !strcmp(getenv("K16G_TEST"),"1");
    test_enabled=test;
    extern char **environ;
    for(char **ep=environ;*ep;ep++) if(!strncmp(*ep,"K16G_",sizeof("K16G_")-1) && strncmp(*ep,"K16G_TEST=",sizeof("K16G_TEST=")-1) && !test) {
        fprintf(stderr,"K16G test settings require K16G_TEST=1: %.*s\n",(int)(strchr(*ep,'=')-*ep),*ep); return 2;
    }
    const char *test_envs[]={"K18_STATE_CAPACITY","K19_POINTER_CAPACITY","K16_CAPACITY","K16_LOAD_ONLY","K15_NOGATE","K15_RA1","K15_RA2","K16_MUTANT_SKIP_EVERY","K21_NO_EARLY_SETTINGS","K21_NO_TERMINAL"};
    for(unsigned i=0;i<sizeof(test_envs)/sizeof(*test_envs);i++) if(getenv(test_envs[i]) && !test) {
        fprintf(stderr,"%s requires K16G_TEST=1\n",test_envs[i]); return 2;
    }
    if(test && getenv("K16G_LINK_LIMIT")) {
        link_limit=strtoul(getenv("K16G_LINK_LIMIT"),0,0);
        if(!link_limit || link_limit>sizeof links/sizeof *links) return 2;
    }
    if(!(mode&32) || (!test && mode!=32)) { fprintf(stderr,"F7 exact wake split required; diagnostic modes require K16G_TEST=1\n"); return 2; }
    unsigned skip_reset=getenv("K16H_MUTANT_SKIP_RESET") ? atoi(getenv("K16H_MUTANT_SKIP_RESET")) : 0;
    unsigned skip_seed=getenv("K16H_MUTANT_SKIP_SEED") ? atoi(getenv("K16H_MUTANT_SKIP_SEED")) : 0;
    unsigned validate_reset=getenv("K16H_VALIDATE_RESET") ? atoi(getenv("K16H_VALIDATE_RESET")) : 0;
    if((skip_reset || skip_seed || validate_reset) && !test) { fprintf(stderr,"H mutants require K16G_TEST=1\n"); return 2; }
    printf("K16H_TEST_SETTINGS skip_reset=%u skip_seed=%u\n",skip_reset,skip_seed);
    unsigned ih=getenv("K16G_INJECT_HOOK") ? strtoul(getenv("K16G_INJECT_HOOK"),0,0) : 0;
    unsigned ie=getenv("K16G_INJECT_EVERY") ? strtoul(getenv("K16G_INJECT_EVERY"),0,0) : 0;
    unsigned is=getenv("K16G_INJECT_STAGE") ? strtoul(getenv("K16G_INJECT_STAGE"),0,0) : 0;
    unsigned iend=getenv("K16G_INJECT_END") ? strtoul(getenv("K16G_INJECT_END"),0,0) : 0;
    drop_failure=getenv("K16G_MUTANT_DROP_FAILURE") ? strtoul(getenv("K16G_MUTANT_DROP_FAILURE"),0,0) : 0;
    mutant_every=getenv("K16_MUTANT_SKIP_EVERY") ? strtoul(getenv("K16_MUTANT_SKIP_EVERY"),0,0) : 0;
    if((mutant_every || (mode&2)) && !test) { fprintf(stderr,"mutants require K16G_TEST=1\n"); return 2; }
    if(ih>6 || is>6 || iend>1 || (iend && (ih!=4 || is!=4)) || (ie && !ih)) {
        fprintf(stderr,"invalid K16G injection selector\n"); return 2;
    }
    printf("K16G_TEST_SETTINGS test=%u hook=%u every=%u stage=%u store_end=%u drop_failure=%u skip_every=%u mode_mutant=%u\n",test,ih,ie,is,iend,drop_failure,mutant_every,!!(mode&2)); fflush(stdout);
    unsigned long mapping=0;
    char proc_exe[64],attach_bin[64];
    snprintf(proc_exe,sizeof proc_exe,"/proc/%u/exe",pm);
    binary_fd=open(proc_exe,O_RDONLY|O_CLOEXEC);
    if(binary_fd<0 || same_binary(pm,bin,&mapping)) return 2;
    snprintf(attach_bin,sizeof attach_bin,"/proc/self/fd/%d",binary_fd);
    const struct pointer_build *build=pointer_build(bin,load,argv[4]);
    if(!build) return 2;
    unsigned long bias=load ? 0 : mapping;
    unsigned long local=read_local(pm,build->mwei+bias);
    if(mwei!=build->mwei+bias || !local || local!=build->local+bias) {
        fprintf(stderr,"POINTER_LOCAL REFUSED mwei=%lx expected_mwei=%lx local=%lx expected_local=%lx\n",mwei,build->mwei+bias,local,build->local+bias); return 2;
    }
    if(!test && (build->mode & ~0x380u)) { fprintf(stderr,"BUILD_TABLE REFUSED diagnostic mode=%u\n",build->mode); return 2; }
    mode|=build->mode;
    {
        if(getenv("K16_CAPACITY")) capacity=strtoul(getenv("K16_CAPACITY"),0,0);
        else {
            // argv config is passed through environment; refuse a missing/failed query.
            const char *psql=getenv("K16_PSQL"), *port=getenv("K16_PORT");
            if(!psql || !port) { fprintf(stderr,"POINTER_CAPACITY requires K16_PSQL and K16_PORT or K16_CAPACITY\n"); return 2; }
            for(const char *q=psql;*q;q++) if(!strchr("/abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-",*q)) return 2;
            for(const char *q=port;*q;q++) if(*q<'0'||*q>'9') return 2;
            char cmd[1024]; snprintf(cmd,sizeof cmd,"%s -U postgres -h 127.0.0.1 -p %s -qAtc \"select 2 * (current_setting('max_connections')::int + coalesce(current_setting('autovacuum_worker_slots',true),current_setting('autovacuum_max_workers'))::int + current_setting('max_worker_processes')::int + current_setting('max_wal_senders')::int + 1) + 1024 + 64\" postgres",psql,port);
            FILE *f=popen(cmd,"r"); unsigned cap=0; int nr=f ? fscanf(f,"%u",&cap) : 0; int rc=f ? pclose(f) : -1;
            if(nr!=1 || rc || !cap) { fprintf(stderr,"POINTER_CAPACITY process-limit query failed\n"); return 2; } capacity=cap;
        }
        if(!capacity || capacity>(1u<<22)) { fprintf(stderr,"POINTER_CAPACITY invalid capacity\n"); return 2; }
    }
    o = strcmp(argv[7], "-") ? fopen(argv[7], "wb") : NULL;
    output_opened=!!o;failure_reason="format sidecar failed";
    if(strcmp(argv[7],"-")) {
        if(!o) { perror("output file"); return 1; }
        char *side=malloc(strlen(argv[7])+8); sprintf(side,"%s.format",argv[7]);
        FILE *f=fopen(side,"w"); if(!f) { perror("format file"); return 1; } fprintf(f,"%u\n",record_bytes); fclose(f); free(side);
    }
    struct kernel_state kernel_start;
    failure_reason="kernel settings refused";
    kernel_state(&kernel_start);initial_kernel=kernel_start;record_kernel(&kernel_start,1);
    if(kernel_start.ftrace!=1) { run_text(72,0,1,"ftrace unavailable or disabled"); return 1; }
    if(strcmp(kernel_start.model,"none") && strcmp(kernel_start.model,"voluntary") &&
       !(test && getenv("K16G_ALLOW_PREEMPT"))) {
        run_text(72,0,1,"preemption model refused"); return 2;
    }
    record_bytes=64;
    mutant_every=getenv("K16_MUTANT_SKIP_EVERY") ? strtoul(getenv("K16_MUTANT_SKIP_EVERY"),0,0) : 0;
    failure_reason="recorder object load failed";
    struct bpf_object *ob = bpf_object__open_file(test && getenv("K16G_OBJECT") ? getenv("K16G_OBJECT") : "k22.bpf.o", NULL);
    if(ob && !libbpf_get_error(ob)) {
        // Both maps refuse overflow; capacity describes this server, not pid_max.
        bpf_map__set_max_entries(bpf_object__find_map_by_name(ob,"bstate"),getenv("K18_STATE_CAPACITY") ? strtoul(getenv("K18_STATE_CAPACITY"),0,0) : capacity);
        bpf_map__set_max_entries(bpf_object__find_map_by_name(ob,"pointers"),getenv("K19_POINTER_CAPACITY") ? strtoul(getenv("K19_POINTER_CAPACITY"),0,0) : capacity);
    }
    if (!ob || libbpf_get_error(ob)) { printf("K15 open FAIL\n"); return 1; }
    owned_ob=ob;
    struct bpf_map *m; int set = 0;
    bpf_object__for_each_map(m, ob) {
        const char *n = bpf_map__name(m); size_t l = strlen(n);
        if (l >= 7 && !strcmp(n + l - 7, ".rodata")) {
            struct { unsigned pm, mode; unsigned long mwei, local, ra1, ra2; unsigned ring_bytes,reader,inject_hook,inject_every,inject_stage,inject_end; unsigned long tick_ns; } rd = {pm, mode & 0x3f3, mwei, local,
                getenv("K15_RA1") ? strtoul(getenv("K15_RA1"), 0, 16) : 0x842070UL, getenv("K15_RA2") ? strtoul(getenv("K15_RA2"), 0, 16) : 0x8420b0UL, ring_bytes,r1,
                ih,ie,is,iend,1000000000UL/(unsigned long)sysconf(_SC_CLK_TCK)};
            set = !bpf_map__set_initial_value(m, &rd, sizeof rd);
        }
    }
    { struct bpf_program *bp; bpf_object__for_each_program(bp, ob) {      /* kernels without io_uring (EL8 4.18): do not load its hooks */
        const char *n = bpf_program__name(bp);
        if (!(mode & 512) && !strncmp(n, "f_uring", 7)) bpf_program__set_autoload(bp, false);
        if (!(mode & (256 | 512)) && !strncmp(n, "f_pwrite", 8)) bpf_program__set_autoload(bp, false); } }
    if (!set || bpf_object__load(ob)) { printf("K15 load FAIL set=%d\n", set); return 1; }
    if(program_baseline(ob)) { perror("PROGRAM_BASELINE"); return 1; }
    printf("F7 verifier PASS mode=%u capacity=%u reader=%u record_bytes=%u ring_bytes=%u\n",mode,capacity,r1,record_bytes,ring_bytes);
    if(getenv("K16_LOAD_ONLY")) { failure_reason="load only";return 0; }
    /* one ring per possible CPU, placed in the array of maps BEFORE anything is attached */
    int ring0_fd=-1;
    struct ring_buffer *rb = NULL; int ncpu = libbpf_num_possible_cpus(), rings = 0, ofd = bpf_map__fd(bpf_object__find_map_by_name(ob, "rbs"));
    for (unsigned c = 0; c < (unsigned)ncpu && c < 256; c++) {
        int fd = ring_create(ring_bytes);
        if (fd < 0 || bpf_map_update_elem(ofd, &c, &fd, 0)) { printf("K15 ring FAIL cpu=%u\n", c); return 1; }
        if(!c) ring0_fd=fd;
        if(r1) { if(map_ring(c,fd,ring_bytes)) { perror("F7 mmap"); return 1; } }
        else { if (!rb) rb = ring_buffer__new(fd, on_ev, NULL, NULL); else if (ring_buffer__add(rb, fd, on_ev, NULL)) { printf("K15 ring add FAIL cpu=%u\n", c); return 1; } }
        rings++;
    }
    if ((!r1 && !rb) || rings != ncpu) { printf("K15 ring FAIL rings=%d cpus=%d\n", rings, ncpu); return 1; }
    failure_reason="recorder attachment failed";
    struct bpf_link *sync_link=NULL;
    int nl = 0, nf = 0, n_sys = 0, n_sched = 0, natstore = 0;
    const char *hooks[] = {"f_epoll_in", "f_epoll_out", "f_pread_in", "f_pread_out", "f_preadv_in", "f_preadv_out", "f_pwrite_in", "f_pwrite_out", "f_pwritev_in", "f_pwritev_out", "f_uring_in", "f_uring_out"};
    int nh = (mode & 64) ? 0 : (mode & 512) ? 12 : (mode & 256) ? 10 : 6;   /* 64 = oracle: no kernel-call hooks; 256 = also the write calls; 512 = also io_uring_enter */
    for (int i = 0; i < nh; i++) { if (att(ob, hooks[i])) nl++; else nf++; }
    n_sys = nlinks;                           /* links[0..n_sys) = kernel-call hooks; then s_exit and the scheduler hooks */
    if (att(ob, "s_exit")) nl++; else nf++;
    if (!(mode & 8)) { if (att(ob, "s_switch")) nl++; else nf++; }
    if (mode & 33) { if (att(ob, "s_wakeup")) nl++; else nf++; }      /* wakeup hook: validation (1) or exact wake accounting (32) */
    n_sched = nlinks - n_sys;                 /* s_exit, s_switch, s_wakeup: detached LAST */
    if (!(mode & 4)) {
        unsigned long site,probe,tval; char kind[32];
        int afd = bpf_map__fd(bpf_object__find_map_by_name(ob, "atv"));
        for(unsigned row=0;row<build->nrows;row++) {
            const char *line=build->rows[row];
            tval=0; int nf4; char fields[512];
            if(line[0]!=((mode&64) ? 'O' : 'H') || line[1]!=' ') continue;
            const char *binding=strstr(line," B ");
            if(!binding) { fprintf(stderr,"STORE_BYTES REFUSED missing binding\n"); return 2; }
            size_t fields_len=binding-line;
            memcpy(fields,line,fields_len); fields[fields_len]=0;
            nf4=sscanf(fields+2,"%lx %lx %31s %lx",&site,&probe,kind,&tval);
            if(nf4<3) { nf++; continue; }
            if(!strcmp(kind,"atstore") && nf4<4) { fprintf(stderr,"BUILD_TABLE REFUSED missing atstore value\n"); return 2; }
            unsigned char actual[8],expected[8]; char hex[17];
            int bytes_ok=binding && sscanf(binding," B %16s",hex)==1 && strlen(hex)==16;
            for(unsigned j=0;bytes_ok && j<8;j++) { unsigned v; if(sscanf(hex+2*j,"%2x",&v)!=1) bytes_ok=0; else expected[j]=v; }
            if(!bytes_ok || pread(binary_fd,actual,8,probe-load)!=8 || memcmp(actual,expected,8)) {
                fprintf(stderr,"STORE_BYTES REFUSED probe=%lx\n",probe); return 2;
            }
            printf("STORE_BYTES PASS probe=%lx\n",probe);
            const char *pn = !strcmp(kind, "wes1") ? "p_retry1" : !strcmp(kind, "wes2") ? "p_retry2" : !strcmp(kind, "wes3") ? "p_latch" : !strcmp(kind, "atstore") ? "p_store_at" : !strcmp(kind, "witness") ? "p_wit" : "p_store";
            if (!strcmp(kind, "atstore")) {       /* value of this store from the site table, keyed by its run-time address */
                unsigned long ip = probe + bias; unsigned tv = (unsigned)tval;
                if (nf4 < 4 || bpf_map_update_elem(afd, &ip, &tv, 0)) { nf++; fprintf(stderr, "atstore table fail %lx\n", probe); continue; }
                natstore++;
            }
            struct bpf_link *l = bpf_program__attach_uprobe(bpf_object__find_program_by_name(ob, pn), false, -1, attach_bin, probe - load);
            if (!l || libbpf_get_error(l)) { nf++; fprintf(stderr, "attach fail %lx\n", probe); } else { if(keep_link(l)) nl++; else nf++; }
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
    { struct bpf_map *bm; bpf_object__for_each_map(bm, ob) { const char *n = bpf_map__name(bm); size_t l = strlen(n); if (l >= 4 && !strcmp(n + l - 4, ".bss")) gate_fd = bpf_map__fd(bm); } }
    unsigned long marker=control_offset();
    struct bpf_link *control_link=marker ? bpf_program__attach_uprobe(bpf_object__find_program_by_name(ob,"p_coverage_control"),false,getpid(),"/proc/self/exe",marker) : NULL;
    if(!control_link || libbpf_get_error(control_link)) { fprintf(stderr,"coverage control attach FAIL\n"); return 1; }
    owned_control=control_link;
    struct coverage_state coverage={0};
    if(gate_set(4,&coverage) || seed_pointers(ob,pm,mwei,local,skip_seed)) return 1;
    int gate_ok = !nf && (getenv("K15_NOGATE") ? 1 : !gate_set(1,&coverage));   /* coverage starts HERE for every producer at once; K15_NOGATE = diagnostic: everything attached, gate never opened */
    struct timespec tg; clock_gettime(CLOCK_MONOTONIC, &tg); unsigned long t_open = tg.tv_sec * 1000000000UL + tg.tv_nsec;   /* taken AFTER the gate is open */
    printf("K15 mode=%u attached=%d failed=%d rings=%d local=%lx atstore=%d gate=%s gate_open=%lu %s\n", mode, nl, nf, rings, read_local(pm, mwei), natstore, gate_ok ? "open" : "FAIL", t_open, (nf || !gate_ok) ? "FAIL" : "ok"); fflush(stdout);
    if (!gate_ok) return 1;
    if (nf) return 1;
    signal(SIGINT, on_int); signal(SIGTERM, on_int);
    if(r1) {
        reader_threads=getenv("K16_THREADS") ? strtoul(getenv("K16_THREADS"),0,0) : (ncpu+7)/8;
        if(!reader_threads || reader_threads>(unsigned)ncpu || reader_threads>256 || start_readers(rings)) { fprintf(stderr,"F7 reader start failed\n"); return 1; }
        printf("F7 R1 threads=%u policy=SCHED_OTHER timeout_ms=20 watermark=25%% mutant_every=%u\n",reader_threads,mutant_every); fflush(stdout);
    }
    unsigned poll_us = getenv("K15_POLL_US") ? (unsigned)atoi(getenv("K15_POLL_US")) : 1000;
    failure_reason="recording or finalization failed";
    while (!stop && !reader_error) { if(!r1 && ring_buffer__consume(rb)<0) reader_error=1;usleep(poll_us); }
    // One synchronous BPF action closes admission, then records the boundary.
    // Admitted producers timestamp before testing the gate; detach synchronizes
    // with any producer that was already running when the action closed it.
    if(gate_set(2,&coverage)) { fprintf(stderr,"gate close FAIL\n"); return 1; }
    unsigned long t_stop=coverage.stop_ns;
    stop_evidence(t_stop);
    for (int i = 0; i < n_sys; i++) drop_link(i);
    for (int i = n_sys + n_sched; i < nlinks; i++) drop_link(i);
    if(quiesce(ofd,r1 ? mr[0].fd : ring0_fd)) return 1;
    if(gate_set(3,&coverage)) { fprintf(stderr,"bookkeeping close FAIL\n"); return 1; }
    for(int i=n_sys;i<n_sys+n_sched;i++) drop_link(i);
    if(quiesce(ofd,r1 ? mr[0].fd : ring0_fd)) return 1;
    printf("DETACH_BOOKKEEPING_QUIESCENT stop_ns=%lu\n",t_stop);
    if(r1) { reader_stop=1; for(unsigned t=0;t<reader_threads;t++) pthread_join(workers[t].thread,NULL); nstarted_readers=0; }
    else ring_buffer__consume(rb);
    unsigned long live_entries=0;
    unsigned long live_events[5]={0}, live_nonwait[2]={0}, live_waits[2]={0}, live_gap[5]={0};
    /* K20: observed start, no end recorded before coverage closed. The call may still be open.
     * Kinds53/54 end is a COVERAGE boundary, never a return or an end upper bound.
     * Flag2048 makes that field role explicit; subtraction is not a wait duration. */
    { unsigned long now = t_stop;
      int bfd = bpf_map__fd(bpf_object__find_map_by_name(ob, "bstate")); unsigned key, next, *kp = NULL; struct bst b;
      while (!bpf_map_get_next_key(bfd, kp, &next)) { key = next; kp = &key;
        unsigned pid=key;
        if(bpf_map_lookup_elem(bfd,&key,&b)) continue;
        live_entries++;
        {
          for(int i=0;i<5;i++) live_events[i]+=b.events[i];
          for(int i=0;i<2;i++) { live_nonwait[i]+=b.nonwait[i]; live_waits[i]+=b.waits[i]; }
        }
        // Finish a still-off-CPU stretch only to the boundary, on the snapshot
        // copy. All scheduler hooks have been destroyed and the map is stable.
        if(b.t_out && b.t_out<t_stop) {
          unsigned long tw=b.t_wake;
          if(b.out_rq) b.pre_cum+=t_stop-b.t_out;
          else if((mode&32) && tw>=b.t_out && tw<=t_stop) { b.slp_cum+=tw-b.t_out; b.pre_cum+=t_stop-tw; }
          else b.slp_cum+=t_stop-b.t_out;
        }
        for (int w = 0; w < 2; w++) { unsigned long st = w ? b.k_start : b.l_start; if (!st) continue;
          if(st>t_stop) { fprintf(stderr,"DETACH_START_AFTER_STOP pid=%u start=%lu stop=%lu\n",pid,st,t_stop); reader_error=1; continue; }
          struct rec r; memset(&r, 0, sizeof r); r.ts = st; r.end = now; r.pre0 = b.pre0; r.slp0 = b.slp0; r.pre1 = b.pre_cum; r.slp1 = b.slp_cum; r.flags = 32 | ((mode & 32) ? 16 : 0);
#ifndef K20_MUTANT_STOP
          r.flags |= 2048; /* end field is coverage boundary; actual end is unknown */
#endif
           r.pid = pid; r.val = w ? b.k_val : b.l_val; r.seq = ++b.seq; if (r.seq == 1) r.flags |= 8; /* lead 2026-11-28: first-record flag when the open wait is the pid's only record (handover 2.3 item 2) */ r.kind = w ? 54 : 53; if(w ? b.k_pending : b.l_pending) r.flags |= 256; if(b.inprobe==2) r.flags|=512;
          on_ev(NULL,&r,sizeof r); }
        if(b.address_gap) {
          struct rec r={.ts=b.address_gap,.end=now,.pid=pid,.val=3,.seq=++b.seq,.kind=68,.flags=(mode&32) ? 16 : 0};
          if(r.seq==1) r.flags|=8;
          on_ev(NULL,&r,sizeof r);
        }
        if(b.gap_start>t_stop) { fprintf(stderr,"DETACH_GAP_AFTER_STOP pid=%u start=%lu stop=%lu\n",pid,b.gap_start,t_stop); reader_error=1; continue; }
        if(b.gap_start) {
          struct rec r={.ts=b.gap_start,.end=now,.pre0=b.gap_hooks,.pre1=b.gap_waits,.slp0=b.gap_stores,.pid=pid,.val=3,.seq=++b.seq,.kind=61,.flags=(mode&32) ? 16 : 0};
          if(r.seq==1) r.flags|=8;
          live_gap[0]++; live_gap[1]+=now-b.gap_start; live_gap[2]+=b.gap_hooks; live_gap[3]+=b.gap_waits; live_gap[4]+=b.gap_stores;
          on_ev(NULL,&r,sizeof r);
        }
      } }
    if(r1) {
        // Bookkeeping can still emit diagnostic records after workers stopped.
        // Its links are now quiescent: drain each ring once more before fclose.
        unsigned char *tail=malloc(1u<<20);
        if(!tail) reader_error=1;
        else { for(unsigned t=0;t<reader_threads;t++) drain_bulk(&workers[t],tail); free(tail); }
    } else ring_buffer__consume(rb);
    if(sync_link) bpf_link__destroy(sync_link);owned_sync=NULL;
    bpf_link__destroy(control_link);owned_control=NULL;
    program_final();
    unsigned long c[6] = {0}; { int nc = libbpf_num_possible_cpus(); unsigned long v[nc];
      for (unsigned k = 0; k < 6; k++) if (!bpf_map_lookup_elem(bpf_map__fd(bpf_object__find_map_by_name(ob, "cnt")), &k, v)) for (int i = 0; i < nc; i++) c[k] += v[i]; }
    struct rec nowake={.end=c[3],.kind=73,.flags=16}; on_ev(NULL,&nowake,sizeof nowake);
    /* The outer single finalizer owns the output, including early returns. */
    printf("F7 reader_error=%d\n",reader_error);
    { struct bpf_program *bp; bpf_object__for_each_program(bp, ob) { struct bpf_prog_info pi; unsigned len = sizeof pi; memset(&pi, 0, sizeof pi);
        if (!bpf_obj_get_info_by_fd(bpf_program__fd(bp), &pi, &len) && pi.run_cnt)
            printf("BPFSTAT %s run_cnt=%llu run_time_ns=%llu avg_ns=%.0f\n", bpf_program__name(bp), (unsigned long long)pi.run_cnt, (unsigned long long)pi.run_time_ns, (double)pi.run_time_ns / pi.run_cnt); } }
    printf("K15 gate_close=%lu\n", t_stop);       /* same BPF action as gate close; producers cannot admit a later start */
    printf("K15 atstore_no_table=%lu witness=%lu\n", c[4], cnt[2]);
    printf("K15 drops=%lu table_full=%lu read_fail=%lu nowake=%lu write_err=%lu drained latch=%lu kcall=%lu store=%lu retry=%lu toend=%lu latchexit=%lu exit=%lu swout=%lu swin=%lu wakeup=%lu openexit=%lu opendetach=%lu\n",
           c[0], c[1], c[2], c[3], werr, cnt[20], cnt[22], cnt[1], cnt[30], cnt[31], cnt[32], cnt[50], cnt[40], cnt[41], cnt[42], cnt[51] + cnt[52], cnt[53] + cnt[54]);
    {
        struct read_stat { unsigned long events,calls,ptr_calls,word_calls,ptr_fail,word_fail,failed_events,injected,markers,recovered,unknown,eligible,nonwait,waits,gaps,gap_ns,gap_hooks,gap_waits,gap_stores,addr_unknown; };
        int nc=libbpf_num_possible_cpus(), fd=bpf_map__fd(bpf_object__find_map_by_name(ob,"readstats"));
        struct read_stat v[nc];
        for(unsigned h=1;h<=8;h++) {
            unsigned long sum[20]={0};
            if(bpf_map_lookup_elem(fd,&h,v)) { perror("readstats"); return 1; }
            for(int c=0;c<nc;c++) for(int j=0;j<20;j++) sum[j]+=((unsigned long *)&v[c])[j];
            if(h<=5) sum[0]+=live_events[h-1];
            if(h<=2) { sum[12]+=live_nonwait[h-1]; sum[13]+=live_waits[h-1]; }
            if(h==4) for(int i=0;i<5;i++) sum[14+i]+=live_gap[i];
            printf("READSTAT hook=%u events=%lu calls=%lu pointer_calls=%lu word_calls=%lu pointer_fail=%lu word_fail=%lu failed_events=%lu injected=%lu markers=%lu recovered=%lu unknown=%lu eligible=%lu nonwait=%lu waits=%lu gaps=%lu gap_ns=%lu gap_hooks=%lu gap_waits=%lu gap_stores=%lu address_unknown=%lu\n",h,sum[0],sum[1],sum[2],sum[3],sum[4],sum[5],sum[6],sum[7],sum[8],sum[9],sum[10],sum[11],sum[12],sum[13],sum[14],sum[15],sum[16],sum[17],sum[18],sum[19]);
        }
        printf("READFAIL drained=%lu\n",cnt[60]);
    }
    {
        int nc=libbpf_num_possible_cpus(),fd=bpf_map__fd(bpf_object__find_map_by_name(ob,"pointer_counts"));
        unsigned long vals[nc],sums[5]={0};
        for(unsigned key=0;key<5;key++) if(!bpf_map_lookup_elem(fd,&key,vals)) for(int c=0;c<nc;c++) sums[key]+=vals[c];
        printf("POINTER_TRACK unknown_assign=%lu local_assign=%lu shared_assign=%lu unknown_reads=%lu map_fail=%lu\n",sums[0],sums[1],sums[2],sums[3],sums[4]);
        if(sums[4]) reader_error=1;
    }
    {
        int nc=libbpf_num_possible_cpus(),fd=bpf_map__fd(bpf_object__find_map_by_name(ob,"thread_counts"));
        unsigned long values[nc];
        for(unsigned key=0;key<16;key++) {
            unsigned long sum=0;
            if(bpf_map_lookup_elem(fd,&key,values)) {reader_error=1;continue;}
            for(int cpu=0;cpu<nc;cpu++) sum+=values[cpu];
            struct rec r={.ts=t_stop,.end=sum,.val=key,.kind=77,.flags=16};on_ev(NULL,&r,sizeof r);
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
        struct coverage_state c={0};unsigned key=0;
        if(bpf_map_lookup_elem(gate_fd,&key,&c)) {run_text(72,0,2,"coverage state unreadable at cleanup");run_invalid=1;}
        else {
            if(c.gate && gate_set(2,&c)) {run_text(72,0,2,"gate close failed at cleanup");run_invalid=1;}
            if(c.stop_ns && !stop_evidence_written) stop_evidence(c.stop_ns);
            if(c.bookkeeping && gate_set(3,&c)) {run_text(72,0,2,"bookkeeping close failed at cleanup");run_invalid=1;}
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
        if(o && fflush(o)) werr++;
        if(run_invalid || reader_error || werr) rc=rc ? rc : 1;
        if(rc) run_text(72,0,2,failure_reason);
        if(!(test_enabled && getenv("K21_NO_TERMINAL"))) {
            struct rec terminal={.ts=final_stop,.end=final_stop,.pre0=werr,.pre1=mono_ns(),.val=rc,.kind=78,.flags=(unsigned short)(16|(rc?32:0))};
            on_ev(NULL,&terminal,sizeof terminal);
        }
        if(o && fflush(o)) werr++;
        if(o && fclose(o))werr++;
        o=NULL;
        if(werr && !rc)rc=1;
        printf("K21_TERMINAL status=%d reason=%s write_errors=%lu\n",rc,failure_reason,werr);
    }
    return rc;
}
