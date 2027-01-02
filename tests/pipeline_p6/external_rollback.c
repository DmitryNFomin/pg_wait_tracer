/* Slice T observation support. Standalone at macro unset/0/1; generated
 * wrappers redirect only call boundaries, never product implementations. */
#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#endif
#define _POSIX_C_SOURCE 200809L
#ifdef T_LIFE_SOURCE
#include T_LIFE_SOURCE
int t_waits_project(const pgwt_life *life, const pgwt_waits_sink *sink, pgwt_waits_result *result)
{ return pgwt_waits_machine_project(life->waits, sink, result); }
const char *t_logical_path(const pgwt_life *life,const char *path)
{
    const pgwt_life *o=life->origin ? life->origin : life;
    const pgwt_waits_machine *m=life->waits->origin ? life->waits->origin : life->waits;
    const life_file *files[]={&m->raw,&m->sequence,&m->ordinals,&m->hook4,&m->nodes,
        &m->source_roots,&m->future_observations,&m->future_raw,&m->generations,
        &m->observations.data,&m->observations.sources,&m->observations.indexes,
        &m->observations.cow,&m->observations.updates,&o->accounting.data,
        &o->accounting.sources,&o->accounting.indexes,&o->accounting.cow,
        &o->accounting.updates,&o->numerical};
    static const char *const names[]={"raw","sequence","ordinals","hook4","nodes",
        "source_roots","future_observations","future_raw","generations","waits.data",
        "waits.sources","waits.indexes","waits.cow","waits.updates","accounting.data",
        "accounting.sources","accounting.indexes","accounting.cow","accounting.updates","numerical"};
    for (size_t i=0;i<sizeof(files)/sizeof(files[0]);++i) {
        if (!files[i]->path) continue;
        const char *base=strrchr(files[i]->path,'/');base=base ? base+1 : files[i]->path;
        if (!strcmp(base,path)) return names[i];
    }
    return NULL;
}

/* Test-only entry into the real static cleanup functions. Setup and teardown
 * execute with the injection observer disarmed. Boundary hooks are supplied
 * by the separately compiled driver, never by product code. */
void t_order_arm(void);
void t_order_disarm(void);
int t_order_probe(unsigned site,const pgwt_life_config *config)
{
    life_file f;memset(&f,0,sizeof(f));life_call call;
    if (site==295) life_call_begin(&call);
    int setup=file_open(&f,config);if (setup) return setup;
    t_order_arm();int rc;
    if (site==237) rc=file_release(&f);
    else if (site==269) rc=file_close(&f);
    else { int primary=t_order_hook(295,0,file_flush(&f));rc=life_call_end(&call,primary); }
    t_order_disarm();int closed=file_close(&f);
    return rc ? rc : closed;
}

#else
#include "pure_life_build.h"
#include "pure_waits_external.h"
#include "pure_accounting_external.h"
#include "pure_sort.h"
#include <stdio.h>
#include <stdlib.h>
#include <inttypes.h>

#ifdef T_DRIVER
static int t_observe_pgwt_accounting_retained_region(pgwt_a_cursor * a0,pgwt_a_window a1,uint32_t a2,const pgwt_accounting_memory * a3,const pgwt_a_sink * a4);
static int t_observe_pgwt_accounting_live_build(pgwt_a_cursor * a0,pgwt_a_window a1,const pgwt_accounting_memory * a2,void ** a3);
static int t_observe_pgwt_accounting_live_adjust(void * a0,pgwt_a_cursor * a1,pgwt_a_window a2,bool a3);
static int t_observe_pgwt_accounting_live_adjust_pair(void * a0,void * a1,pgwt_a_cursor * a2,pgwt_a_window a3,pgwt_a_window a4,bool a5);
static int t_observe_pgwt_accounting_live_catalog(void * a0,pgwt_a_cursor * a1);
static int t_observe_pgwt_accounting_live_reclip(void * a0,pgwt_a_cursor * a1,pgwt_a_window a2,pgwt_a_window a3);
static int t_observe_pgwt_accounting_live_render(void * a0,const pgwt_a_wake * a1,const pgwt_a_json * a2);
static int t_observe_pgwt_accounting_live_checkpoint(void * a0,const pgwt_a_json * a1);
static int t_observe_pgwt_accounting_live_segments(pgwt_a_cursor * a0,pgwt_a_window a1,const pgwt_a_wake * a2,const pgwt_accounting_memory * a3,const pgwt_a_json * a4);
#define T_HELPER_CALL(n) t_observe_##n
#else
#define T_HELPER_CALL(n) n
#endif

static uint64_t t_helpers[17];
static const char *const t_helper_names[]={"pgwt_waits_retained_call","pgwt_waits_retained_candidate","pgwt_accounting_retained_region","pgwt_accounting_retained_observation","pgwt_accounting_live_build","pgwt_accounting_live_clone","pgwt_accounting_live_adjust","pgwt_accounting_live_adjust_pair","pgwt_accounting_live_catalog","pgwt_accounting_live_arithmetic","pgwt_accounting_live_context","pgwt_accounting_live_retain","pgwt_accounting_live_reclip","pgwt_accounting_live_render","pgwt_accounting_live_checkpoint","pgwt_accounting_live_segments","pgwt_accounting_live_close"};
extern int pgwt_waits_retained_call(const pgwt_stream_record *,const pgwt_stream_record *,uint64_t,pgwt_waits_observation *,const char **,size_t);
int t_helper_pgwt_waits_retained_call(const pgwt_stream_record * a0,const pgwt_stream_record * a1,uint64_t a2,pgwt_waits_observation * a3,const char ** a4,size_t a5)
{ ++t_helpers[0];return pgwt_waits_retained_call(a0,a1,a2,a3,a4,a5); }
extern bool pgwt_waits_retained_candidate(const pgwt_stream_record *,const pgwt_stream_record *);
bool t_helper_pgwt_waits_retained_candidate(const pgwt_stream_record * a0,const pgwt_stream_record * a1)
{ ++t_helpers[1];return pgwt_waits_retained_candidate(a0,a1); }
extern int pgwt_accounting_retained_region(pgwt_a_cursor *,pgwt_a_window,uint32_t,const pgwt_accounting_memory *,const pgwt_a_sink *);
int t_helper_pgwt_accounting_retained_region(pgwt_a_cursor * a0,pgwt_a_window a1,uint32_t a2,const pgwt_accounting_memory * a3,const pgwt_a_sink * a4)
{ ++t_helpers[2];return T_HELPER_CALL(pgwt_accounting_retained_region)(a0,a1,a2,a3,a4); }
extern int pgwt_accounting_retained_observation(const pgwt_waits_input *,const pgwt_waits_observation *,pgwt_waits_optional,const pgwt_accounting_memory *,pgwt_a_item *,pgwt_a_item *,bool *);
int t_helper_pgwt_accounting_retained_observation(const pgwt_waits_input * a0,const pgwt_waits_observation * a1,pgwt_waits_optional a2,const pgwt_accounting_memory * a3,pgwt_a_item * a4,pgwt_a_item * a5,bool * a6)
{ ++t_helpers[3];return pgwt_accounting_retained_observation(a0,a1,a2,a3,a4,a5,a6); }
extern int pgwt_accounting_live_build(pgwt_a_cursor *,pgwt_a_window,const pgwt_accounting_memory *,void **);
int t_helper_pgwt_accounting_live_build(pgwt_a_cursor * a0,pgwt_a_window a1,const pgwt_accounting_memory * a2,void ** a3)
{ ++t_helpers[4];return T_HELPER_CALL(pgwt_accounting_live_build)(a0,a1,a2,a3); }
extern int pgwt_accounting_live_clone(void *,pgwt_a_window,const pgwt_accounting_memory *,void **);
int t_helper_pgwt_accounting_live_clone(void * a0,pgwt_a_window a1,const pgwt_accounting_memory * a2,void ** a3)
{ ++t_helpers[5];return pgwt_accounting_live_clone(a0,a1,a2,a3); }
extern int pgwt_accounting_live_adjust(void *,pgwt_a_cursor *,pgwt_a_window,bool);
int t_helper_pgwt_accounting_live_adjust(void * a0,pgwt_a_cursor * a1,pgwt_a_window a2,bool a3)
{ ++t_helpers[6];return T_HELPER_CALL(pgwt_accounting_live_adjust)(a0,a1,a2,a3); }
extern int pgwt_accounting_live_adjust_pair(void *,void *,pgwt_a_cursor *,pgwt_a_window,pgwt_a_window,bool);
int t_helper_pgwt_accounting_live_adjust_pair(void * a0,void * a1,pgwt_a_cursor * a2,pgwt_a_window a3,pgwt_a_window a4,bool a5)
{ ++t_helpers[7];return T_HELPER_CALL(pgwt_accounting_live_adjust_pair)(a0,a1,a2,a3,a4,a5); }
extern int pgwt_accounting_live_catalog(void *,pgwt_a_cursor *);
int t_helper_pgwt_accounting_live_catalog(void * a0,pgwt_a_cursor * a1)
{ ++t_helpers[8];return T_HELPER_CALL(pgwt_accounting_live_catalog)(a0,a1); }
extern uint32_t pgwt_accounting_live_arithmetic(bool,bool,uint64_t,uint64_t,bool,bool,uint64_t,uint64_t,uint64_t,uint64_t *,uint64_t *,uint64_t *);
uint32_t t_helper_pgwt_accounting_live_arithmetic(bool a0,bool a1,uint64_t a2,uint64_t a3,bool a4,bool a5,uint64_t a6,uint64_t a7,uint64_t a8,uint64_t * a9,uint64_t * a10,uint64_t * a11)
{ ++t_helpers[9];return pgwt_accounting_live_arithmetic(a0,a1,a2,a3,a4,a5,a6,a7,a8,a9,a10,a11); }
extern int pgwt_accounting_live_context(void *,const pgwt_a_item *);
int t_helper_pgwt_accounting_live_context(void * a0,const pgwt_a_item * a1)
{ ++t_helpers[10];return pgwt_accounting_live_context(a0,a1); }
extern int pgwt_accounting_live_retain(void *);
int t_helper_pgwt_accounting_live_retain(void * a0)
{ ++t_helpers[11];return pgwt_accounting_live_retain(a0); }
extern int pgwt_accounting_live_reclip(void *,pgwt_a_cursor *,pgwt_a_window,pgwt_a_window);
int t_helper_pgwt_accounting_live_reclip(void * a0,pgwt_a_cursor * a1,pgwt_a_window a2,pgwt_a_window a3)
{ ++t_helpers[12];return T_HELPER_CALL(pgwt_accounting_live_reclip)(a0,a1,a2,a3); }
extern int pgwt_accounting_live_render(void *,const pgwt_a_wake *,const pgwt_a_json *);
int t_helper_pgwt_accounting_live_render(void * a0,const pgwt_a_wake * a1,const pgwt_a_json * a2)
{ ++t_helpers[13];return T_HELPER_CALL(pgwt_accounting_live_render)(a0,a1,a2); }
extern int pgwt_accounting_live_checkpoint(void *,const pgwt_a_json *);
int t_helper_pgwt_accounting_live_checkpoint(void * a0,const pgwt_a_json * a1)
{ ++t_helpers[14];return T_HELPER_CALL(pgwt_accounting_live_checkpoint)(a0,a1); }
extern int pgwt_accounting_live_segments(pgwt_a_cursor *,pgwt_a_window,const pgwt_a_wake *,const pgwt_accounting_memory *,const pgwt_a_json *);
int t_helper_pgwt_accounting_live_segments(pgwt_a_cursor * a0,pgwt_a_window a1,const pgwt_a_wake * a2,const pgwt_accounting_memory * a3,const pgwt_a_json * a4)
{ ++t_helpers[15];return T_HELPER_CALL(pgwt_accounting_live_segments)(a0,a1,a2,a3,a4); }
extern void pgwt_accounting_live_close(void *);
void t_helper_pgwt_accounting_live_close(void * a0)
{ ++t_helpers[16];pgwt_accounting_live_close(a0); }

static uint64_t t_entries[6];
static uint64_t t_public_entries[3][6], t_public_calls[3];
static void t_reach_finish(void)
{
    const char *path = getenv("T_REACH_FILE");
    if (!path) return;
    FILE *f = fopen(path, "w");
    if (!f) exit(91);
    int n = fprintf(f, "T_REACH waits=%" PRIu64 " accounting=%" PRIu64
                    " ordinals=%" PRIu64 " indexes=%" PRIu64
                    " cow=%" PRIu64 " sorter=%" PRIu64 "\n",
                    t_entries[0], t_entries[1], t_entries[2],
                    t_entries[3], t_entries[4], t_entries[5]);
    for (unsigned j=0;j<3;++j) {
        static const char *const scopes[]={"open","rebuild","resume"};
        fprintf(f,"T_REACH_SCOPE operation=%s calls=%" PRIu64,scopes[j],t_public_calls[j]);
        static const char *const names[]={"waits","accounting","ordinals","indexes","cow","sorter"};
        for (unsigned k=0;k<6;++k) fprintf(f," %s=%" PRIu64,names[k],t_public_entries[j][k]);
        fputc('\n',f);
    }
    for (size_t j=0;j<sizeof(t_helpers)/sizeof(t_helpers[0]);++j)
        fprintf(f,"T_HELPER name=%s count=%" PRIu64 "\n",t_helper_names[j],t_helpers[j]);
    int bad=ferror(f);int rc = fclose(f);
    if (n < 0 || bad || rc) exit(92);
}
#ifdef T_DRIVER
static int t_proxy_waits(const pgwt_b_env *,const pgwt_waits_input *,pgwt_waits_cursor *,const pgwt_waits_sink *,pgwt_waits_result *,bool *);
static int t_proxy_accounting(const pgwt_b_env *,const pgwt_waits_input *,pgwt_waits_cursor *,const pgwt_a_waits *,const pgwt_a_sink *,pgwt_waits_result *);
static int t_proxy_ordinals(const pgwt_b_env *,pgwt_waits_cursor *,const pgwt_lb_sink *,uint64_t *);
static int t_proxy_indexes(const pgwt_b_env *,const pgwt_lb_items *,bool,uint64_t,const pgwt_lb_sink *,pgwt_lb_layout *);
static int t_proxy_cow(const pgwt_b_env *,const pgwt_lb_items *,pgwt_waits_cursor *,uint64_t,const pgwt_lb_sink *,pgwt_lb_layout *);
#define T_PROXY(n) t_proxy_##n
#else
#define T_PROXY(n) t_real_##n
#define t_real_waits pgwt_waits_evaluate_external
#define t_real_accounting pgwt_accounting_prepare_external
#define t_real_ordinals pgwt_life_build_ordinals
#define t_real_indexes pgwt_life_build_indexes
#define t_real_cow pgwt_life_build_cow
#endif

void t_reach_start(void)
{ if (atexit(t_reach_finish)) exit(93); }
int t_entry_waits(const pgwt_b_env *e, const pgwt_waits_input *i,
                  pgwt_waits_cursor *c, const pgwt_waits_sink *s,
                  pgwt_waits_result *r, bool *z)
{ ++t_entries[0];return T_PROXY(waits)(e,i,c,s,r,z); }
int t_entry_accounting(const pgwt_b_env *e, const pgwt_waits_input *i,
                       pgwt_waits_cursor *c, const pgwt_a_waits *w,
                       const pgwt_a_sink *s, pgwt_waits_result *r)
{ ++t_entries[1];return T_PROXY(accounting)(e,i,c,w,s,r); }
int t_entry_ordinals(const pgwt_b_env *e, pgwt_waits_cursor *c,
                     const pgwt_lb_sink *s, uint64_t *n)
{ ++t_entries[2];return T_PROXY(ordinals)(e,c,s,n); }
int t_entry_indexes(const pgwt_b_env *e, const pgwt_lb_items *i, bool a,
                    uint64_t b, const pgwt_lb_sink *s, pgwt_lb_layout *l)
{ ++t_entries[3];return T_PROXY(indexes)(e,i,a,b,s,l); }
int t_entry_cow(const pgwt_b_env *e, const pgwt_lb_items *i,
                pgwt_waits_cursor *c, uint64_t b, const pgwt_lb_sink *s,
                pgwt_lb_layout *l)
{ ++t_entries[4];return T_PROXY(cow)(e,i,c,b,s,l); }
int t_entry_sort(const pgwt_sort_config *c, pgwt_sort **s)
{ ++t_entries[5];return pgwt_sort_open(c,s); }

#ifdef T_DRIVER
static void t_heap_perturb(void);
#else
static void t_heap_perturb(void) {}
#endif
static void t_public_end(unsigned scope,const uint64_t *before)
{ t_heap_perturb();++t_public_calls[scope];for (unsigned i=0;i<6;++i) t_public_entries[scope][i]+=t_entries[i]-before[i]; }
int t_call_open(const pgwt_life_config *c,const pgwt_waits_input *in,pgwt_life **out)
{ t_heap_perturb();uint64_t before[6];for (unsigned i=0;i<6;++i) before[i]=t_entries[i];int rc=pgwt_life_open(c,in,out);t_public_end(0,before);return rc; }
int t_call_rebuild(const pgwt_life *p,pgwt_waits_cursor *c,const pgwt_life_cut *cut,pgwt_life **out)
{ t_heap_perturb();uint64_t before[6];for (unsigned i=0;i<6;++i) before[i]=t_entries[i];int rc=pgwt_life_rebuild(p,c,cut,out);t_public_end(1,before);return rc; }
int t_call_resume(const pgwt_life *p,pgwt_waits_cursor *c,const pgwt_life_cut *cut,pgwt_life **out,pgwt_life_step *step)
{ t_heap_perturb();uint64_t before[6];for (unsigned i=0;i<6;++i) before[i]=t_entries[i];int rc=pgwt_life_resume(p,c,cut,out,step);t_public_end(2,before);return rc; }

/* The runtime and observers are deliberately not compiled with the product's
 * interception header: their OS reads and descriptor census are independent. */
#ifdef T_DRIVER
#include <errno.h>
#include <fcntl.h>
#include <dirent.h>
#include <limits.h>
#include <stdarg.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <sys/resource.h>
#include <unistd.h>

#define T_SITE_CAP 4096u
#define T_TRACE_CAP (2u * 1024u * 1024u)
typedef struct {
    const char *file, *op, *phase, *call;
    unsigned line, role;
    uint64_t count, first, last;
    bool injectable;
} t_site_record;
static t_site_record t_sites[T_SITE_CAP];
static size_t t_site_count;
static uint64_t t_ordinal, t_fail_second, t_hits, t_releases;
static uint64_t t_faults[32];
static size_t t_fault_count;
static int t_error = -5;
static bool t_active, t_record_events;
static FILE *t_events_file;
static const char *t_events_path;
static const char *t_fired_operation;
static int t_expected_error, t_kernel_errno;
static const char *t_call = "setup", *t_phase = "outside";
static const char *t_route_reason;
void t_route_event(const char *reason) { t_route_reason=reason; }
static const char *t_phases[128];
static unsigned t_depth;
static uint64_t t_phase_begins, t_phase_ends;
static size_t t_used, t_peak;
/* Addresses are lookup handles only, never identities. Retired addresses
 * receive a fresh ordinal on their next lifetime, in a separate namespace
 * for product file objects, streams and allocations. */
static struct { const void *pointer;unsigned kind,ordinal; } t_roles[512];
static unsigned t_role_count;
static void t_role_retire(const void *p,unsigned kind)
{
    for (unsigned i=0;i<512;++i)
        if (t_roles[i].pointer==p && t_roles[i].kind==kind) t_roles[i].pointer=NULL;
}
void t_mutant_reached(void);

static void t_check(bool ok, const char *id)
{ if (!ok) { int flushed=fflush(stdout);fprintf(stderr,"T_ORACLE FAIL id=%s ordinal=%" PRIu64 " hits=%" PRIu64 " stdout_flushed=%u\n",id,t_ordinal,t_hits,(unsigned)(flushed==0));exit(1); } }
static void t_events_begin(void)
{
    t_events_path=getenv("T_EVENTS_FILE");t_record_events=t_events_path!=NULL;
    if (t_events_path) { t_events_file=fopen(t_events_path,"wb");t_check(t_events_file!=NULL,"T.INVENTORY event file open"); }
}
static void t_events_end(void)
{
    if (t_events_file) { int bad=ferror(t_events_file);int rc=fclose(t_events_file);t_check(!bad && !rc,"T.INVENTORY event file close");t_events_file=NULL; }
}
static void t_faults_configure(uint64_t first)
{
    const char *text=getenv("T_FAILPOINTS");t_fault_count=0;
    if (text && *text) {
        while (*text) {
            char *end=NULL;uint64_t value=strtoull(text,&end,10);
            t_check(t_fault_count<sizeof(t_faults)/sizeof(t_faults[0]) && end!=text && value &&
                    (!t_fault_count || value>t_faults[t_fault_count-1]),"T.INVENTORY bounded ordered failure chain");
            t_faults[t_fault_count++]=value;
            t_check(!*end || *end==',',"T.INVENTORY failure-chain separator");
            text=*end ? end+1 : end;
        }
        t_check(t_faults[0]==first,"T.INVENTORY primary failure-chain ordinal");
    } else if (first) {
        t_faults[t_fault_count++]=first;
        if (t_fail_second) t_faults[t_fault_count++]=t_fail_second;
    }
}
static void t_heap_perturb(void)
{
    static void *held[64];static FILE *streams[8];static unsigned turn;
    const char *setting=getenv("T_HEAP_PERTURB");
    unsigned mode=setting ? (unsigned)strtoul(setting,NULL,10) : 0;
    if (!mode) return;
    int saved=errno;
    for (unsigned i=0;i<64;++i) {
        unsigned slot=(turn+i)%64;
        free(held[slot]);
        size_t bytes=16u*(1u+((turn*17u+i*mode*13u)%256u));
        held[slot]=malloc(bytes);
        t_check(held[slot]!=NULL,"T.QUALIFICATION heap perturbation allocation");
        memset(held[slot],(int)mode,bytes);
    }
    /* Darwin stdio allocates FILE objects from its own pool. Exercise that
     * pool too, keeping the descriptor count constant across public calls. */
    for (unsigned i=0;i<8;++i) {
        unsigned slot=(i+turn*mode)%8;
        FILE *fresh=fopen("/dev/null","rb");
        t_check(fresh!=NULL,"T.QUALIFICATION stream heap perturbation");
        if (streams[slot]) {
            int closed=fclose(streams[slot]);
            t_check(!closed,"T.QUALIFICATION stream perturbation release");
        }
        streams[slot]=fresh;
    }
    ++turn;errno=saved;
}
/* Occupy the size class just released by a product allocator callback.
 * These are independent harness allocations; charged product ownership and
 * all actual product allocation/free calls retain their normal semantics. */
static void t_heap_size_perturb(size_t bytes)
{
    static void *held[32];static unsigned turn;
    const char *setting=getenv("T_HEAP_PERTURB");
    unsigned mode=setting ? (unsigned)strtoul(setting,NULL,10) : 0;
    if (!mode || !bytes || bytes>262144) return;
    int saved=errno;
    for (unsigned i=0;i<mode && i<32;++i) {
        unsigned slot=turn++%32;
        free(held[slot]);held[slot]=malloc(bytes);
        t_check(held[slot]!=NULL,"T.QUALIFICATION sized heap perturbation");
        memset(held[slot],(int)mode,bytes);
    }
    errno=saved;
}
static unsigned t_role(const void *p,const char *op)
{
    if (!p) return 0;
    unsigned kind=!strncmp(op,"hook.",5) ? 1u :
        (!strcmp(op,"free") || !strcmp(op,"realloc")) ? 3u : 2u;
    if (!strcmp(op,"hook.create")) t_role_retire(p,kind);
    unsigned i=0;
    while (i<512 && !(t_roles[i].pointer==p && t_roles[i].kind==kind)) ++i;
    if (i==512) {
        i=0;
        while (i<512 && t_roles[i].pointer) ++i;
        t_check(i<512,"T.INVENTORY live roles");
        t_roles[i].pointer=p;t_roles[i].kind=kind;t_roles[i].ordinal=++t_role_count;
    }
    unsigned ordinal=t_roles[i].ordinal;
    if (!strcmp(op,"hook.remove") || !strcmp(op,"fclose") || !strcmp(op,"free") || !strcmp(op,"realloc"))
        t_role_retire(p,kind);
    return ordinal;
}

typedef struct { const char *file;unsigned line;uint64_t count; } t_order_residue_entry;
static t_order_residue_entry t_order_residues[4096];
static size_t t_order_residue_count;
void t_order_residue(const char *file,unsigned line)
{
    if (!t_active) return;
    size_t i=0;while (i<t_order_residue_count && (t_order_residues[i].line!=line || strcmp(t_order_residues[i].file,file))) ++i;
    t_check(i<sizeof(t_order_residues)/sizeof(t_order_residues[0]),"T.INVENTORY ordering residue capacity");
    if (i==t_order_residue_count) { t_order_residues[i]=(t_order_residue_entry){file,line,0};++t_order_residue_count; }
    ++t_order_residues[i].count;
}
int t_event(const char *file, unsigned line, const char *op, const void *role, bool injectable)
{
    if (!t_active) {
        if (!strcmp(op,"hook.create") || !strcmp(op,"hook.remove")) t_role_retire(role,1);
        if (!strcmp(op,"fclose")) t_role_retire(role,2);
        if (!strcmp(op,"free") || !strcmp(op,"realloc")) t_role_retire(role,3);
        return 0;
    }
    unsigned r=t_role(role,op);
    if (!injectable) ++t_releases;
    else ++t_ordinal;
    size_t i=0;
    while (i<t_site_count && (t_sites[i].line!=line || t_sites[i].role!=r ||
           strcmp(t_sites[i].file,file) || strcmp(t_sites[i].op,op) ||
           strcmp(t_sites[i].phase,t_phase) || strcmp(t_sites[i].call,t_call))) ++i;
    t_check(i<T_SITE_CAP,"T.INVENTORY site capacity");
    if (i==t_site_count) {
        t_sites[i]=(t_site_record){file,op,t_phase,t_call,line,r,0,injectable ? t_ordinal : 0,injectable ? t_ordinal : 0,injectable};++t_site_count;
    }
    ++t_sites[i].count;t_sites[i].last=injectable ? t_ordinal : 0;
    if (!injectable) return 0;
    if (t_record_events) {
        unsigned char record[4]={(unsigned char)i,(unsigned char)(i>>8),(unsigned char)(i>>16),(unsigned char)(i>>24)};
        t_check(t_events_file && fwrite(record,1,sizeof(record),t_events_file)==sizeof(record),"T.INVENTORY event record");
    }
    size_t fault_index=0;
    while (fault_index<t_fault_count && t_faults[fault_index]!=t_ordinal) ++fault_index;
    if (fault_index<t_fault_count) { ++t_hits;errno=EIO;
        int code=fault_index ? -6 : t_error;
        t_fired_operation=op;
        bool callback=!strcmp(op,"alloc") || !strcmp(op,"next") || !strcmp(op,"rewind") || strchr(op,'.')!=NULL;
        if (!fault_index) t_expected_error=callback ? t_error : (!strcmp(op,"malloc") || !strcmp(op,"calloc") || !strcmp(op,"realloc")) ? -2 : -3;
        printf("T_INJECT ordinal=%" PRIu64 " operation=%s callback=%u injected_code=%d expected_from_code=%d\n",t_ordinal,op,(unsigned)callback,code,t_expected_error);errno=EIO;return code; }
    return 0;
}
void t_phase_event(const char *name, unsigned detail, int begin)
{
    (void)detail;
    if (begin) {
        t_check(t_depth<128,"T.PHASES stack");t_phases[t_depth++]=name;
        if (t_active) ++t_phase_begins;
    } else {
        t_check(t_depth && !strcmp(t_phases[t_depth-1],name),"T.PHASES nesting");--t_depth;
        if (t_active) ++t_phase_ends;
    }
    t_phase=t_depth ? t_phases[t_depth-1] : "outside";
}
extern void pgwt_life_build_disk_scope(void *,pgwt_b_disk_report,void **,pgwt_b_disk_report *);
static int t_life_scope_cookie,t_sort_scope_cookie;
static void *t_old_life_owner,*t_old_sort_owner;
static pgwt_b_disk_report t_old_life_report,t_old_sort_report;
static void t_life_disk_report(void *ctx,const char *op,int code)
{
    int saved=errno;t_check(ctx==&t_life_scope_cookie,"T.PHASES lifetime report owner");
    if (t_active) printf("T_DISK_REPORT scope=lifetime operation=%s errno=%d phase=%s\n",op,code,t_phase);
    errno=saved;
}
static void t_sort_disk_report(void *ctx,const char *op,int code)
{
    int saved=errno;t_check(ctx==&t_sort_scope_cookie,"T.PHASES sorter report owner");
    if (t_active) {
        printf("T_DISK_REPORT scope=outer-sorter operation=%s errno=%d phase=%s\n",op,code,t_phase);
        t_check(!strcmp(t_phase,"outside"),"T.PHASES scoped sorter attribution");
    }
    errno=saved;
}
static void t_scope_begin(void)
{
    pgwt_life_build_disk_scope(&t_life_scope_cookie,t_life_disk_report,&t_old_life_owner,&t_old_life_report);
    pgwt_sort_build_disk_scope(&t_sort_scope_cookie,t_sort_disk_report,&t_old_sort_owner,&t_old_sort_report);
}
static void t_scope_check(void)
{
    void *owner=NULL,*discard=NULL;pgwt_b_disk_report report=NULL,discard_report=NULL;
    pgwt_life_build_disk_scope(NULL,NULL,&owner,&report);
    t_check(owner==&t_life_scope_cookie && report==t_life_disk_report,"T.PHASES lifetime reporter scope restored");
    pgwt_life_build_disk_scope(owner,report,&discard,&discard_report);
    pgwt_sort_build_disk_scope(NULL,NULL,&owner,&report);
    t_check(owner==&t_sort_scope_cookie && report==t_sort_disk_report,"T.PHASES sorter reporter scope restored");
    pgwt_sort_build_disk_scope(owner,report,&discard,&discard_report);
    puts("T_SCOPE lifetime_restored=1 sorter_restored=1 distinct_owners=1");
}
static void t_scope_end(void)
{
    t_scope_check();void *discard=NULL;pgwt_b_disk_report report=NULL;
    pgwt_life_build_disk_scope(t_old_life_owner,t_old_life_report,&discard,&report);
    pgwt_sort_build_disk_scope(t_old_sort_owner,t_old_sort_report,&discard,&report);
}

int t_life_io(unsigned kind, const char *file, unsigned line, const void *role)
{
    static const char *const names[]={"hook.create","hook.open","hook.seek","hook.read","hook.write","hook.flush","hook.close","hook.remove"};
    t_check(kind<8,"T.INVENTORY hook kind");return t_event(file,line,names[kind],role,true);
}
typedef struct { char *path;unsigned failures,forced;bool pending,existed; } t_remove_record;
static t_remove_record t_removals[64];
static size_t t_removal_count;
static void t_remove_observe(const char *path,int rc,bool forced)
{
    int observed_errno=errno;
    const char *name=strrchr(path,'/');name=name ? name+1 : path;
    size_t i=0;while (i<t_removal_count && strcmp(t_removals[i].path,name)) ++i;
    if (!rc) { if (i<t_removal_count) t_removals[i].pending=false;return; }
    if (!t_active) return;
    t_check(i<64,"T.RESOURCES removal recorder capacity");
    if (i==t_removal_count) {
        struct stat st;bool existed=stat(path,&st)==0;
        t_removals[i]=(t_remove_record){strdup(name),0,0,false,existed};
        t_check(t_removals[i].path!=NULL,"T.RESOURCES removal recorder allocation");++t_removal_count;
    }
    ++t_removals[i].failures;if (forced) ++t_removals[i].forced;t_removals[i].pending=true;
    printf("T_REMOVE_REPORT path=%s failures=%u errno=%d\n",name,t_removals[i].failures,observed_errno);
}
static void t_final_residuals(void)
{
    DIR *d=opendir(".");t_check(d!=NULL,"T.RESOURCES residual observer");
    size_t actual=0,expected=0;struct dirent *e;
    for (size_t i=0;i<t_removal_count;++i)
        if (t_removals[i].pending && t_removals[i].forced>=2 && t_removals[i].existed) ++expected;
    while ((e=readdir(d))) {
        if (!strcmp(e->d_name,".") || !strcmp(e->d_name,"..")) continue;
        ++actual;size_t i=0;
        while (i<t_removal_count && strcmp(e->d_name,t_removals[i].path)) ++i;
        printf("T_RESIDUAL_OS path=%s explained=%u\n",e->d_name,(unsigned)(i<t_removal_count && t_removals[i].pending && t_removals[i].forced>=2 && t_removals[i].existed));
        t_check(i<t_removal_count && t_removals[i].pending && t_removals[i].forced>=2 && t_removals[i].existed,"T.RESOURCES unexplained final residual");
    }
    t_check(!closedir(d) && actual==expected,"T.RESOURCES exact persistent residuals");
    for (size_t i=0;i<t_removal_count;++i) {
        if (t_removals[i].pending && t_removals[i].forced>=2 && t_removals[i].existed)
            t_check(!unlink(t_removals[i].path),"T.RESOURCES deliberate persistent cleanup");
        free(t_removals[i].path);
    }
    printf("T_RESIDUAL_SET observed=%zu reported=%zu equal=1\n",actual,expected);
}

void *t_malloc(const char *f,unsigned l,size_t n)
{ if (t_event(f,l,"malloc",NULL,true)) { errno=ENOMEM;return NULL; }return malloc(n); }
void *t_calloc(const char *f,unsigned l,size_t n,size_t z)
{ if (t_event(f,l,"calloc",NULL,true)) { errno=ENOMEM;return NULL; }return calloc(n,z); }
void *t_realloc(const char *f,unsigned l,void *p,size_t n)
{ if (t_event(f,l,"realloc",p,true)) { errno=ENOMEM;return NULL; }return realloc(p,n); }
void t_free(const char *f,unsigned l,void *p)
{ int rc=t_event(f,l,"free",p,false);t_check(!rc,"T.RESOURCES void free");free(p);t_heap_perturb(); }
int t_mkstemp(const char *f,unsigned l,char *p)
{
    if (t_event(f,l,"mkstemp",NULL,true)) {
        const char *mode=getenv("T_MKSTEMP_MODE");
        if (mode && !strcmp(mode,"altered")) {
            size_t n=strlen(p);t_check(n>=6,"T.QUALIFICATION mkstemp template");
            memcpy(p+n-6,"t00000",6);struct stat st;
            t_check(lstat(p,&st)<0 && errno==ENOENT,"T.QUALIFICATION altered template has no file");
        }
        errno=EIO;return -1;
    }
    int fd=mkstemp(p);
    if (fd<0 && t_active) { t_kernel_errno=errno;printf("T_REAL_FAILURE function=mkstemp errno=%d\n",errno); }
    return fd;
}
FILE *t_fdopen(const char *f,unsigned l,int fd,const char *m)
{ if (t_event(f,l,"fdopen",NULL,true)) return NULL;return fdopen(fd,m); }
FILE *t_fopen(const char *f,unsigned l,const char *p,const char *m)
{ if (t_event(f,l,"fopen",NULL,true)) return NULL;return fopen(p,m); }
int t_setvbuf(const char *f,unsigned l,FILE *s,char *b,int m,size_t n)
{ if (t_event(f,l,"setvbuf",s,true)) return -1;return setvbuf(s,b,m,n); }
int t_fseeko(const char *f,unsigned l,FILE *s,off_t o,int w)
{ if (t_event(f,l,"fseeko",s,true)) return -1;return fseeko(s,o,w); }
size_t t_fread(const char *f,unsigned l,void *p,size_t z,size_t n,FILE *s)
{ if (t_event(f,l,"fread",s,true)) return 0;return fread(p,z,n,s); }
size_t t_fwrite(const char *f,unsigned l,const void *p,size_t z,size_t n,FILE *s)
{ if (t_event(f,l,"fwrite",s,true)) return 0;return fwrite(p,z,n,s); }
int t_fflush(const char *f,unsigned l,FILE *s)
{ int fail=t_event(f,l,"fflush",s,true);int rc=fflush(s);if (fail) { errno=EIO;return EOF; }return rc; }
int t_close(const char *f,unsigned l,int fd)
{ int fail=t_event(f,l,"close",NULL,true);int rc=close(fd);if (fail) { errno=EIO;return -1; }return rc; }
int t_fclose(const char *f,unsigned l,FILE *s)
{ int fail=t_event(f,l,"fclose",s,true);int rc=fclose(s);t_heap_perturb();if (fail) { errno=EIO;return EOF; }return rc; }
int t_remove(const char *f,unsigned l,const char *p)
{ int fail=t_event(f,l,"remove",NULL,true);int rc=fail ? -1 : remove(p);int saved=errno;t_remove_observe(p,rc,fail!=0);errno=saved;return rc; }

ssize_t t_read(const char *f,unsigned l,int fd,void *p,size_t n)
{ if (t_event(f,l,"read",NULL,true)) return -1;return read(fd,p,n); }
ssize_t t_write(const char *f,unsigned l,int fd,const void *p,size_t n)
{ if (t_event(f,l,"write",NULL,true)) return -1;return write(fd,p,n); }
off_t t_lseek(const char *f,unsigned l,int fd,off_t at,int whence)
{ if (t_event(f,l,"lseek",NULL,true)) return -1;return lseek(fd,at,whence); }
int t_unlink(const char *f,unsigned l,const char *p)
{ int fail=t_event(f,l,"unlink",NULL,true);int rc=fail ? -1 : unlink(p);int saved=errno;t_remove_observe(p,rc,fail!=0);errno=saved;return rc; }

/* Checked call-boundary proxies retain no callback-scoped pointer. */
typedef struct { const pgwt_waits_cursor *value; } t_raw_proxy;
static int t_proxy_rewind(void *ctx)
{ t_raw_proxy *p=ctx;int rc=t_event(__FILE__,__LINE__,"cursor.rewind",NULL,true);return rc ? rc : p->value->rewind(p->value->ctx); }
static int t_proxy_next(void *ctx,pgwt_stream_record *r,uint64_t *ordinal,bool *eof)
{ t_raw_proxy *p=ctx;int rc=t_event(__FILE__,__LINE__,"cursor.next",NULL,true);return rc ? rc : p->value->next(p->value->ctx,r,ordinal,eof); }
typedef struct { const pgwt_waits_sources *value; } t_source_proxy;
static int t_proxy_source(void *ctx,uint64_t at,uint32_t *out,size_t cap,size_t *count)
{ t_source_proxy *p=ctx;int rc=t_event(__FILE__,__LINE__,"provenance.read",NULL,true);return rc ? rc : p->value->read(p->value->ctx,at,out,cap,count); }
typedef struct { const pgwt_waits_sink *value;bool failed; } t_wait_sink_proxy;
static int t_proxy_wait_emit(void *ctx,pgwt_waits_action a,const pgwt_waits_observation *o)
{
    t_wait_sink_proxy *p=ctx;t_check(!p->failed,"T.ERROR emission after sink failure");
    int rc=t_event(__FILE__,__LINE__,"waits.emit",NULL,true);
    if (!rc) {
        pgwt_waits_observation copy=*o;t_source_proxy sources={&o->source_seqs};
        if (copy.source_seqs.read) copy.source_seqs=(pgwt_waits_sources){o->source_seqs.count,&sources,t_proxy_source};
        rc=p->value->emit(p->value->ctx,a,&copy);
    }
    if (rc) p->failed=true;
    return rc;
}
typedef struct { const pgwt_a_sink *value;bool failed; } t_a_sink_proxy;
static int t_proxy_a_emit(void *ctx,const pgwt_a_item *item)
{
    t_a_sink_proxy *p=ctx;t_check(!p->failed,"T.ERROR accounting emission after sink failure");
    int rc=t_event(__FILE__,__LINE__,"accounting.emit",NULL,true);
    if (!rc) {
        pgwt_a_item copy=*item;
        if (copy.tag==PGWT_A_OBSERVATION && copy.value.observation.source_seqs.read) {
            t_source_proxy sources={&item->value.observation.source_seqs};
            copy.value.observation.source_seqs=(pgwt_waits_sources){item->value.observation.source_seqs.count,&sources,t_proxy_source};
            rc=p->value->emit(p->value->ctx,&copy);
        } else rc=p->value->emit(p->value->ctx,&copy);
    }
    if (rc) p->failed=true;
    return rc;
}
typedef struct { const pgwt_a_waits *value; } t_feed_proxy;
static int t_proxy_feed(void *ctx,const pgwt_waits_sink *s,pgwt_waits_result *r)
{
    t_feed_proxy *p=ctx;int rc=t_event(__FILE__,__LINE__,"feed.replay",NULL,true);if (rc) return rc;
    t_wait_sink_proxy proxy={s,false};pgwt_waits_sink sink={&proxy,t_proxy_wait_emit};
    return p->value->replay(p->value->ctx,s ? &sink : NULL,r);
}
typedef struct { const pgwt_lb_items *value; } t_items_proxy;
static int t_proxy_item_read(void *ctx,pgwt_a_tag tag,uint64_t rank,pgwt_a_item *item)
{ t_items_proxy *p=ctx;int rc=t_event(__FILE__,__LINE__,"adapter.read",NULL,true);return rc ? rc : p->value->read(p->value->ctx,tag,rank,item); }
static int t_proxy_word(void *ctx,const char *word,uint32_t *out)
{ t_items_proxy *p=ctx;int rc=t_event(__FILE__,__LINE__,"adapter.word_code",NULL,true);return rc ? rc : p->value->word_code(p->value->ctx,word,out); }
static int t_proxy_key(void *ctx,unsigned tree,const pgwt_a_item *item,const pgwt_lb_raw *raw,uint64_t out[4])
{ t_items_proxy *p=ctx;int rc=t_event(__FILE__,__LINE__,"adapter.cow_key",NULL,true);return rc ? rc : p->value->cow_key(p->value->ctx,tree,item,raw,out); }
typedef struct { const pgwt_lb_sink *value;bool failed; } t_lb_sink_proxy;
static int t_proxy_raw(void *ctx,const pgwt_lb_raw *raw)
{ t_lb_sink_proxy *p=ctx;t_check(!p->failed,"T.ERROR raw emission after failure");int rc=t_event(__FILE__,__LINE__,"adapter.raw",NULL,true);if (!rc) rc=p->value->raw(p->value->ctx,raw);if (rc) p->failed=true;return rc; }
static int t_proxy_index(void *ctx,unsigned stream,uint64_t offset,const pgwt_lb_index *item)
{ t_lb_sink_proxy *p=ctx;t_check(!p->failed,"T.ERROR index emission after failure");int rc=t_event(__FILE__,__LINE__,"adapter.index",NULL,true);if (!rc) rc=p->value->index(p->value->ctx,stream,offset,item);if (rc) p->failed=true;return rc; }
static int t_proxy_node(void *ctx,unsigned stream,uint64_t offset,const pgwt_lb_node *item)
{ t_lb_sink_proxy *p=ctx;t_check(!p->failed,"T.ERROR node emission after failure");int rc=t_event(__FILE__,__LINE__,"adapter.node",NULL,true);if (!rc) rc=p->value->node(p->value->ctx,stream,offset,item);if (rc) p->failed=true;return rc; }
static pgwt_lb_items t_items(const pgwt_lb_items *i,t_items_proxy *p)
{
    pgwt_lb_items copy=*i;p->value=i;copy.ctx=p;
    if (copy.read) copy.read=t_proxy_item_read;
    if (copy.word_code) copy.word_code=t_proxy_word;
    if (copy.cow_key) copy.cow_key=t_proxy_key;
    return copy;
}
static pgwt_lb_sink t_lb_sink(const pgwt_lb_sink *s,t_lb_sink_proxy *p)
{
    pgwt_lb_sink copy=*s;p->value=s;p->failed=false;copy.ctx=p;
    if (copy.raw) copy.raw=t_proxy_raw;
    if (copy.index) copy.index=t_proxy_index;
    if (copy.node) copy.node=t_proxy_node;
    return copy;
}
static int t_proxy_waits(const pgwt_b_env *e,const pgwt_waits_input *i,pgwt_waits_cursor *c,const pgwt_waits_sink *s,pgwt_waits_result *r,bool *z)
{
    t_raw_proxy raw={c};pgwt_waits_cursor cursor={&raw,t_proxy_rewind,t_proxy_next};
    t_wait_sink_proxy out={s,false};pgwt_waits_sink sink={&out,t_proxy_wait_emit};
    return pgwt_waits_evaluate_external(e,i,&cursor,&sink,r,z);
}
static int t_proxy_accounting(const pgwt_b_env *e,const pgwt_waits_input *i,pgwt_waits_cursor *c,const pgwt_a_waits *w,const pgwt_a_sink *s,pgwt_waits_result *r)
{
    t_raw_proxy raw={c};pgwt_waits_cursor cursor={&raw,t_proxy_rewind,t_proxy_next};
    t_feed_proxy input={w};pgwt_a_waits feed={&input,t_proxy_feed};
    t_a_sink_proxy output={s,false};pgwt_a_sink sink={&output,t_proxy_a_emit};
    return pgwt_accounting_prepare_external(e,i,&cursor,&feed,&sink,r);
}
static int t_proxy_ordinals(const pgwt_b_env *e,pgwt_waits_cursor *c,const pgwt_lb_sink *s,uint64_t *n)
{
    t_raw_proxy raw={c};pgwt_waits_cursor cursor={&raw,t_proxy_rewind,t_proxy_next};
    t_lb_sink_proxy output;pgwt_lb_sink sink=t_lb_sink(s,&output);
    return pgwt_life_build_ordinals(e,&cursor,&sink,n);
}
static int t_proxy_indexes(const pgwt_b_env *e,const pgwt_lb_items *i,bool a,uint64_t b,const pgwt_lb_sink *s,pgwt_lb_layout *l)
{
    t_items_proxy input;pgwt_lb_items items=t_items(i,&input);
    t_lb_sink_proxy output;pgwt_lb_sink sink=t_lb_sink(s,&output);
    return pgwt_life_build_indexes(e,&items,a,b,&sink,l);
}
static int t_proxy_cow(const pgwt_b_env *e,const pgwt_lb_items *i,pgwt_waits_cursor *c,uint64_t b,const pgwt_lb_sink *s,pgwt_lb_layout *l)
{
    t_items_proxy input;pgwt_lb_items items=t_items(i,&input);
    t_raw_proxy raw={c};pgwt_waits_cursor cursor={&raw,t_proxy_rewind,t_proxy_next};
    t_lb_sink_proxy output;pgwt_lb_sink sink=t_lb_sink(s,&output);
    return pgwt_life_build_cow(e,&items,&cursor,b,&sink,l);
}

typedef struct { pgwt_a_cursor *value;pgwt_waits_sources saved;t_source_proxy source; } t_a_cursor_proxy;
static int t_proxy_a_rewind(void *ctx)
{ t_a_cursor_proxy *p=ctx;int rc=t_event(__FILE__,__LINE__,"accounting.cursor.rewind",NULL,true);return rc ? rc : p->value->rewind(p->value->ctx); }
static int t_proxy_a_next(void *ctx,pgwt_a_item *item,bool *eof)
{
    t_a_cursor_proxy *p=ctx;int rc=t_event(__FILE__,__LINE__,"accounting.cursor.next",NULL,true);
    if (!rc) rc=p->value->next(p->value->ctx,item,eof);
    if (!rc && !*eof && item->tag==PGWT_A_OBSERVATION && item->value.observation.source_seqs.read) {
        p->saved=item->value.observation.source_seqs;p->source.value=&p->saved;
        item->value.observation.source_seqs.ctx=&p->source;item->value.observation.source_seqs.read=t_proxy_source;
    }
    return rc;
}
static pgwt_a_cursor t_a_cursor(pgwt_a_cursor *c,t_a_cursor_proxy *p)
{ memset(p,0,sizeof(*p));p->value=c;return (pgwt_a_cursor){p,t_proxy_a_rewind,t_proxy_a_next}; }
typedef struct { const pgwt_a_json *value;bool failed; } t_json_proxy;
static int t_proxy_json(void *ctx,const unsigned char *p,size_t n)
{
    t_json_proxy *proxy=ctx;t_check(!proxy->failed,"T.ERROR JSON emission after failure");
    int rc=t_event(__FILE__,__LINE__,"json.write",NULL,true);
    if (!rc) rc=proxy->value->write(proxy->value->ctx,p,n);
    if (rc) proxy->failed=true;
    return rc;
}
static int t_observe_pgwt_accounting_retained_region(pgwt_a_cursor *c,pgwt_a_window w,uint32_t k,const pgwt_accounting_memory *m,const pgwt_a_sink *s)
{
    t_a_cursor_proxy input;pgwt_a_cursor cursor=t_a_cursor(c,&input);
    t_a_sink_proxy output={s,false};pgwt_a_sink sink={&output,t_proxy_a_emit};
    return pgwt_accounting_retained_region(&cursor,w,k,m,&sink);
}
static int t_observe_pgwt_accounting_live_build(pgwt_a_cursor *c,pgwt_a_window w,const pgwt_accounting_memory *m,void **out)
{ t_a_cursor_proxy input;pgwt_a_cursor cursor=t_a_cursor(c,&input);return pgwt_accounting_live_build(&cursor,w,m,out); }
static int t_observe_pgwt_accounting_live_adjust(void *p,pgwt_a_cursor *c,pgwt_a_window w,bool insert)
{ t_a_cursor_proxy input;pgwt_a_cursor cursor=t_a_cursor(c,&input);return pgwt_accounting_live_adjust(p,&cursor,w,insert); }
static int t_observe_pgwt_accounting_live_adjust_pair(void *a,void *b,pgwt_a_cursor *c,pgwt_a_window x,pgwt_a_window y,bool insert)
{ t_a_cursor_proxy input;pgwt_a_cursor cursor=t_a_cursor(c,&input);return pgwt_accounting_live_adjust_pair(a,b,&cursor,x,y,insert); }
static int t_observe_pgwt_accounting_live_catalog(void *p,pgwt_a_cursor *c)
{ t_a_cursor_proxy input;pgwt_a_cursor cursor=t_a_cursor(c,&input);return pgwt_accounting_live_catalog(p,&cursor); }
static int t_observe_pgwt_accounting_live_reclip(void *p,pgwt_a_cursor *c,pgwt_a_window a,pgwt_a_window b)
{ t_a_cursor_proxy input;pgwt_a_cursor cursor=t_a_cursor(c,&input);return pgwt_accounting_live_reclip(p,&cursor,a,b); }
static int t_observe_pgwt_accounting_live_render(void *p,const pgwt_a_wake *w,const pgwt_a_json *j)
{ t_json_proxy output={j,false};pgwt_a_json json={&output,t_proxy_json};return pgwt_accounting_live_render(p,w,&json); }
static int t_observe_pgwt_accounting_live_checkpoint(void *p,const pgwt_a_json *j)
{ t_json_proxy output={j,false};pgwt_a_json json={&output,t_proxy_json};return pgwt_accounting_live_checkpoint(p,&json); }
static int t_observe_pgwt_accounting_live_segments(pgwt_a_cursor *c,pgwt_a_window w,const pgwt_a_wake *a,const pgwt_accounting_memory *m,const pgwt_a_json *j)
{
    t_a_cursor_proxy input;pgwt_a_cursor cursor=t_a_cursor(c,&input);
    t_json_proxy output={j,false};pgwt_a_json json={&output,t_proxy_json};
    return pgwt_accounting_live_segments(&cursor,w,a,m,&json);
}

static int t_alloc(void *ctx,size_t n,void **out)
{
    (void)ctx;*out=NULL;int rc=t_event(__FILE__,__LINE__,"alloc",NULL,true);
    if (rc) return rc;
    *out=malloc(n);if (!*out) return -2;
    t_used+=n;if (t_used>t_peak) t_peak=t_used;return 0;
}
static void t_release(void *ctx,void *p,size_t n)
{
    (void)ctx;int rc=t_event(__FILE__,__LINE__,"release",NULL,false);
    t_check(!rc && t_used>=n,"T.RESOURCES release balance");t_used-=n;free(p);t_heap_size_perturb(n);t_heap_perturb();
}
static size_t t_fds(void)
{
    DIR *d=opendir("/dev/fd");if (!d) d=opendir("/proc/self/fd");
    t_check(d!=NULL,"T.RESOURCES descriptor observer");size_t count=0;
    struct dirent *e;
    while ((e=readdir(d))) {
        char *end=NULL;long fd=strtol(e->d_name,&end,10);
        if (!*e->d_name || !end || *end || fd<0 || fd>INT_MAX || fd==dirfd(d)) continue;
        if (fcntl((int)fd,F_GETFD)!=-1) ++count;
        else t_check(errno==EBADF,"T.RESOURCES descriptor query");
    }
    t_check(!closedir(d),"T.RESOURCES descriptor close");return count;
}
static bool t_empty(void)
{
    DIR *d=opendir(".");t_check(d!=NULL,"T.RESOURCES directory observer");
    bool empty=true;struct dirent *e;
    while ((e=readdir(d))) if (strcmp(e->d_name,".") && strcmp(e->d_name,"..")) {
        fprintf(stderr,"T_RESIDUAL path=%s\n",e->d_name);empty=false;
    }
    t_check(!closedir(d),"T.RESOURCES directory close");return empty;
}
typedef struct { char *name;unsigned char *bytes;size_t length;dev_t device;ino_t inode; } t_prefix;
static t_prefix t_prefixes[512];
static size_t t_prefix_count;
static void t_prefix_capture(void)
{
    DIR *d=opendir(".");t_check(d!=NULL,"T.TRUSTED_BYTES prefix directory");struct dirent *e;
    while ((e=readdir(d))) {
        if (!strcmp(e->d_name,".") || !strcmp(e->d_name,"..")) continue;
        t_check(t_prefix_count<512,"T.TRUSTED_BYTES prefix capacity");
        int fd=open(e->d_name,O_RDONLY);struct stat st;
        t_check(fd>=0 && !fstat(fd,&st) && S_ISREG(st.st_mode) && st.st_size>=0 && st.st_size<=67108864,"T.TRUSTED_BYTES entry stat");
        t_prefix *p=&t_prefixes[t_prefix_count++];p->name=strdup(e->d_name);p->length=(size_t)st.st_size;
        p->device=st.st_dev;p->inode=st.st_ino;p->bytes=malloc(p->length ? p->length : 1);
        t_check(p->name && p->bytes,"T.TRUSTED_BYTES observer allocation");
        size_t at=0;while (at<p->length) { ssize_t n=read(fd,p->bytes+at,p->length-at);t_check(n>0,"T.TRUSTED_BYTES entry read");at+=(size_t)n; }
        t_check(!close(fd),"T.TRUSTED_BYTES entry close");
    }
    t_check(!closedir(d),"T.TRUSTED_BYTES prefix directory close");
}
static void t_prefix_check(bool rebuild)
{
    for (size_t i=0;i<t_prefix_count;++i) {
        t_prefix *p=&t_prefixes[i];int fd=open(p->name,O_RDONLY);struct stat st;
        t_check(fd>=0 && !fstat(fd,&st) && st.st_dev==p->device && st.st_ino==p->inode && st.st_size>=(off_t)p->length,"T.TRUSTED_BYTES preserved file");
        size_t at=0;unsigned char b[65536];
        while (at<p->length) {
            size_t want=p->length-at;if (want>sizeof(b)) want=sizeof(b);
            ssize_t n=read(fd,b,want);t_check(n>0,"T.TRUSTED_BYTES prefix read");
            t_check(!memcmp(b,p->bytes+at,(size_t)n),"T.TRUSTED_BYTES entry prefix");at+=(size_t)n;
        }
        t_check(!close(fd),"T.TRUSTED_BYTES prefix close");
        printf("T_PREFIX file=%s entry=%zu after=%" PRIu64 " added=%" PRIu64 " equal=1\n",p->name,p->length,(uint64_t)st.st_size,(uint64_t)st.st_size-p->length);
        if (rebuild) t_check(st.st_size==(off_t)p->length,"T.APPEND failed rebuild grew entry");
    }
}
static void t_prefix_clear(void)
{ for (size_t i=0;i<t_prefix_count;++i) { free(t_prefixes[i].name);free(t_prefixes[i].bytes); }t_prefix_count=0; }


void t_mutant_reached(void)
{ puts("T_MUTATED_OPERATION reached=1");t_check(!fflush(stdout),"T.QUALIFICATION control receipt flush"); }
void t_mutant_corrupt_trusted(void)
{
    if (!t_active || !t_prefix_count) return;
    size_t i=0;while (i<t_prefix_count && !t_prefixes[i].length) ++i;
    t_check(i<t_prefix_count,"T.QUALIFICATION byte mutation precondition");
    int fd=open(t_prefixes[i].name,O_WRONLY);t_check(fd>=0,"T.QUALIFICATION byte mutation open");
    unsigned char byte=(unsigned char)(t_prefixes[i].bytes[0]^1u);
    ssize_t n=write(fd,&byte,1);t_check(n==1 && !close(fd),"T.QUALIFICATION byte mutation write");
    t_mutant_reached();printf("T_MUTATED_BYTE path=%s offset=0\n",t_prefixes[i].name);
}
static const void *t_token;
void t_value(FILE *f, const char *name, uint64_t value)
{ fprintf(f, "%s=%" PRIu64 "\n", name, value); }
void t_optional(FILE *f, pgwt_waits_optional v)
{ fprintf(f, "OPTION %u %" PRIu64 "\n", (unsigned)v.present, v.value); }
void t_record(FILE *f, const pgwt_stream_record *r)
{
    fprintf(f, "RECORD %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64
            " %" PRIu32 " %" PRIu32 " %" PRIu32 " %u %u\n", r->ts, r->end, r->pre0, r->pre1,
            r->slp0, r->slp1, r->pid, r->val, r->seq, (unsigned)r->kind, (unsigned)r->flags);
}
static void t_string(FILE *f, const char *s)
{ fprintf(f, "STRING %s\n", s ? s : "<null>"); }
void t_input(FILE *f, const pgwt_waits_input *i)
{
    t_check(!i->source_token || i->source_token == t_token, "SOURCE_TOKEN_IDENTITY");
    fprintf(f, "INPUT %u %u %u %" PRIu32 " %" PRIu64 " %" PRIu64 "\n",
            (unsigned)i->upstream, (unsigned)(i->source_token != NULL), (unsigned)i->has_lifetime,
            i->pid, i->lifetime_index, i->stop);t_optional(f, i->exit_stamp);
}
void t_cut(FILE *f, const pgwt_life_cut *c)
{
    fprintf(f, "CUT %" PRIu64 " %" PRIu64 " %u\n", c->W, c->b, (unsigned)c->finished);
    t_optional(f, c->h);t_optional(f, c->Sc);t_optional(f, c->exit_stamp);
}
void t_observation(FILE *f, const pgwt_waits_observation *o)
{
    fprintf(f, "OBS %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu32 " %u %u\n",
            o->id, o->observed_at, o->episode, o->word, (unsigned)o->word_unknown, (unsigned)o->no_kernel_wait);
    const char *str[] = {o->kind, o->word_status, o->timing_source, o->call_family, o->start_status, o->end_status, o->ownership};
    for (unsigned i = 0; i < 7; ++i) { t_string(f, str[i]); }
    pgwt_waits_optional values[] = {o->syscall, o->start, o->end, o->end_upper, o->duration_ns, o->call_seq};
    for (unsigned i = 0; i < 6; ++i) { t_optional(f, values[i]); }
    fprintf(f, "SOURCES %" PRIu64 "\n", o->source_seqs.count);
    for (uint64_t at = 0; at < o->source_seqs.count;) {
        uint32_t seq[64];size_t got = 0;
        t_check(o->source_seqs.read && !o->source_seqs.read(o->source_seqs.ctx, at, seq, 64, &got), "SOURCE_READ");
        t_check(got && got <= 64 && got <= o->source_seqs.count - at, "SOURCE_COUNT");
        for (size_t j = 0; j < got; ++j) { fprintf(f, "SEQ %" PRIu32 "\n", seq[j]); }
        at += got;
    }
    fprintf(f, "NOTES %zu\n", o->note_count);
    for (size_t i = 0; i < o->note_count; ++i) { t_string(f, o->notes[i]); }
    fputs("END_OBS\n", f);
}
static void t_word(FILE *f, pgwt_a_word w)
{ fprintf(f, "A_WORD %u %" PRIu32 "\n", (unsigned)w.known, w.value); }
static void t_row(FILE *f, pgwt_a_row row)
{ t_string(f, row.class_name);t_string(f, row.cause);t_word(f, row.word); }
int t_item(void *ctx, const pgwt_a_item *item)
{
    FILE *f = ctx;fprintf(f, "ITEM %u %" PRIu64 "\n", (unsigned)item->tag, item->id);
    t_optional(f, item->observation_id);t_optional(f, item->raw_ordinal);
    switch (item->tag) {
    case PGWT_A_LIFE:t_input(f, &item->value.life.input);t_optional(f, item->value.life.a);
        fprintf(f, "LIFE %" PRIu64 " %u\n", item->value.life.b, (unsigned)item->value.life.ends_at_exit);break;
    case PGWT_A_OBSERVATION:t_observation(f, &item->value.observation);break;
    case PGWT_A_SUPPORT:
        fprintf(f, "SUPPORT %" PRIu64 " %" PRIu64 " %u %u %u\n", item->value.support.s, item->value.support.e,
                (unsigned)item->value.support.named, (unsigned)item->value.support.uncertain, (unsigned)item->value.support.unclassified);
        t_word(f, item->value.support.word);t_string(f, item->value.support.cause);break;
    case PGWT_A_MASK:fprintf(f, "MASK %" PRIu64 " %" PRIu64 "\n", item->value.mask.s, item->value.mask.e);break;
    case PGWT_A_BOUNDARY:fprintf(f, "BOUNDARY %" PRIu64 " %" PRIu32 "\n", item->value.boundary.stamp, item->value.boundary.roles);break;
    case PGWT_A_SNAPSHOT:fprintf(f, "SNAPSHOT %" PRIu64 " %" PRIu64 " %" PRIu64 "\n", item->value.snapshot.stamp, item->value.snapshot.p, item->value.snapshot.s);break;
    case PGWT_A_SEGMENT:
        fprintf(f, "SEGMENT %" PRIu64 " %" PRIu64 " %" PRIu32 " %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",
                item->value.segment.s, item->value.segment.e, item->value.segment.reasons,
                item->value.segment.cpu, item->value.segment.rq, item->value.segment.asleep);
        t_row(f, item->value.segment.row);break;
    case PGWT_A_COUNT:fprintf(f, "COUNT %" PRIu64 "\n", item->value.count.stamp);t_string(f, item->value.count.category);t_word(f, item->value.count.word);break;
    case PGWT_A_ROW:t_row(f, item->value.row);break;
    case PGWT_A_QUALIFICATION:t_string(f, item->value.qualification);break;
    }
    fputs("END_ITEM\n", f);return ferror(f) ? -3 : 0;
}

int t_waits_project(const pgwt_life *,const pgwt_waits_sink *,pgwt_waits_result *);
static int t_w_emit(void *ctx,pgwt_waits_action action,const pgwt_waits_observation *o)
{ fprintf(ctx,"ACTION %u\n",(unsigned)action);t_observation(ctx,o);return ferror(ctx) ? -3 : 0; }
static int t_json(void *ctx,const unsigned char *p,size_t n)
{ size_t written=fwrite(p,1,n,ctx);return written==n ? 0 : -3; }
static int t_catalog(void *ctx,const pgwt_a_item *item)
{ return item->tag==PGWT_A_ROW || item->tag==PGWT_A_QUALIFICATION ? t_item(ctx,item) : 0; }
static void t_transcript(const pgwt_life *life,const char *path,bool live_enabled)
{
    FILE *f=fopen(path,"wb");t_check(f!=NULL,"T.TRUSTED_BYTES transcript open");
    pgwt_waits_sink waits={f,t_w_emit};pgwt_waits_result result;
    fputs("CALL waits-project\n",f);t_check(!t_waits_project(life,&waits,&result),"T.TRUSTED_BYTES waits");
    fprintf(f,"RESULT verdict=%u source_token_identity=%u\n",(unsigned)result.verdict,(unsigned)(result.source_token==t_token));
    t_check(result.source_token==t_token,"T.TRUSTED_BYTES source token identity");
    pgwt_a_sink all={f,t_item};fputs("CALL full-accounting-replay\n",f);
    t_check(!pgwt_life_replay(life,&all),"T.TRUSTED_BYTES replay");
    const pgwt_a_window windows[]={{true,0,20},{true,4,12}};
    pgwt_a_json json={f,t_json};
    for (size_t i=0;i<sizeof(windows)/sizeof(windows[0]);++i) {
        pgwt_life_query q={windows[i],{"absent",{false,0},false},"rollback",i};
        fprintf(f,"CALL project window=%zu\n",i);t_check(!pgwt_life_project(life,&q,&waits,&json),"T.TRUSTED_BYTES project");fputc('\n',f);
        fprintf(f,"CALL replay-range window=%zu\n",i);t_check(!pgwt_life_replay_range(life,windows[i],&all),"T.TRUSTED_BYTES range");
    }
    pgwt_a_sink catalog={f,t_catalog};fputs("CALL catalog\n",f);
    t_check(!pgwt_life_replay_range(life,(pgwt_a_window){true,0,UINT64_MAX},&catalog),"T.TRUSTED_BYTES catalog");
    pgwt_life_query live={{true,0,20},{"absent",{false,0},false},"rollback",0};
    fputs("CALL live-project summary-and-segments\n",f);
    int live_rc=pgwt_life_live_project(life,&live,&json,&json);
    fprintf(f,"\nLIVE_RETURN %d\n",live_rc);
    t_check(live_rc==(live_enabled ? 0 : -4),"T.TRUSTED_BYTES live");
    uint64_t after=0;bool more=true;unsigned pages=0;
    while (more) {
        pgwt_waits_optional last={false,0};
        fprintf(f,"CALL observations after=%" PRIu64 " limit=1\n",after);
        t_check(!pgwt_life_observations(life,after,1,&waits,&last,&more),"T.TRUSTED_BYTES pages");
        t_optional(f,last);fprintf(f,"MORE %u\n",(unsigned)more);
        t_check(++pages<64 && (!more || (last.present && last.value>after)),"T.TRUSTED_BYTES page progress");
        if (last.present) after=last.value;
    }
    int bad=ferror(f);int rc=fclose(f);t_check(!bad && !rc,"T.TRUSTED_BYTES transcript close");
}
static bool t_same_file(const char *a,const char *b)
{
    int x=open(a,O_RDONLY),y=open(b,O_RDONLY);t_check(x>=0 && y>=0,"T.TRUSTED_BYTES transcript OS open");
    bool equal=true;unsigned char p[65536],q[65536];
    for (;;) {
        ssize_t nx=read(x,p,sizeof(p)),ny=read(y,q,sizeof(q));
        t_check(nx>=0 && ny>=0,"T.TRUSTED_BYTES transcript OS read");
        if (nx!=ny || (nx>0 && memcmp(p,q,(size_t)nx))) { equal=false;break; }
        if (!nx) break;
    }
    t_check(!close(x) && !close(y),"T.TRUSTED_BYTES transcript OS close");return equal;
}
typedef struct { pgwt_stream_record records[512];size_t n,at;uint64_t ordinal_base; } t_cursor;
static int t_rewind(void *ctx)
{
    t_cursor *c=ctx;int rc=t_event(__FILE__,__LINE__,"rewind",NULL,true);if (rc) return rc;c->at=0;return 0;
}
static int t_next(void *ctx,pgwt_stream_record *out,uint64_t *ordinal,bool *eof)
{
    t_cursor *c=ctx;int rc=t_event(__FILE__,__LINE__,"next",NULL,true);if (rc) return rc;
    *eof=c->at==c->n;if (!*eof) { *out=c->records[c->at];*ordinal=c->ordinal_base+c->at;++c->at; }return 0;
}
static void t_fixture(t_cursor *c)
{
    memset(c,0,sizeof(*c));c->n=3;
    for (size_t i=0;i<sizeof(c->records)/sizeof(c->records[0]);++i) {
        pgwt_stream_record *r=&c->records[i];r->kind=20;r->pid=7;r->seq=(uint32_t)(i+1);
        r->flags=i ? 16 : 24;r->ts=3*i+2;r->end=r->ts+1;r->val=UINT32_C(0x05000001);
    }
}
static void t_assert(const char *,uint64_t);
static void t_census_print(void);

/* T_HISTORY_BEGIN: shared verbatim by the candidate and frozen drivers. */
typedef struct {
    t_cursor data;
    pgwt_life_cut cut;
    pgwt_life *opened,*current,*handles[24];
    size_t count;
} t_history;
static void t_transition(t_history *h,const char *label)
{
    /* Clean composition rows compare every transition against S and a fresh
     * external complete rebuild. Fault trials retain the same public history
     * and run their independent entry/return observers without repeating those
     * uninjected comparison builds at every setup step. */
    if (!getenv("T_COMPOSITION")) return;
    const char *directory=getenv("T_HISTORY_DIR");if (!directory) directory="..";
    char path[PATH_MAX];int n=snprintf(path,sizeof(path),"%s/history-%s.transcript",directory,label);
    t_check(n>0 && (size_t)n<sizeof(path),"T.CONTINUATION transition path");
    t_transcript(h->current,path,h->current!=h->opened && !h->cut.finished);
    if (h->current!=h->opened) {
        pgwt_waits_cursor full={&h->data,t_rewind,t_next};pgwt_life *batch=NULL;
        t_check(!t_call_rebuild(h->opened,&full,&h->cut,&batch) && batch,"T.EXTERNAL_REACH complete rebuild");
        pgwt_life_comparison comparison;
        t_check(!pgwt_life_compare(h->current,batch,&comparison),"T.CONTINUATION compare return");
        printf("T_COMPOSITION transition=%s W=%" PRIu64 " identity=%u preserved=%u direct_present=%u\n",
            label,h->cut.W,(unsigned)comparison.identity_equal,(unsigned)comparison.preserved,
            (unsigned)comparison.first_direct_ordinal.present);
        t_check(comparison.identity_equal && comparison.preserved && !comparison.first_direct_ordinal.present,
                "T.CONTINUATION complete-history identity");
        t_check(!pgwt_life_close(batch),"T.RESOURCES complete rebuild close");
    }
}
static void t_history_rebuild(t_history *h,const char *label)
{
    pgwt_waits_cursor full={&h->data,t_rewind,t_next};pgwt_life *next=NULL;
    t_check(h->count<24 && !t_call_rebuild(h->current,&full,&h->cut,&next) && next,"T.CONTINUATION history rebuild");
    h->handles[h->count++]=next;h->current=next;t_transition(h,label);
}
static void t_history_resume(t_history *h,t_cursor *delta,const pgwt_life_cut *cut,const char *label)
{
    pgwt_waits_cursor cursor={delta,t_rewind,t_next};pgwt_life *next=(pgwt_life *)(uintptr_t)1;
    pgwt_life_step step=PGWT_LIFE_NEEDS_BATCH;
    int rc=t_call_resume(h->current,&cursor,cut,&next,&step);
    printf("T_HISTORY call=resume transition=%s delta=%zu rc=%d step=%u published=%u\n",
        label,delta->n,rc,(unsigned)step,(unsigned)(next!=NULL));
    t_check(!rc && next && step==PGWT_LIFE_READY && h->count<24,"T.CONTINUATION genuine READY");
    h->handles[h->count++]=next;h->current=next;h->cut=*cut;t_transition(h,label);
}
static void t_delta(t_cursor *delta,const t_history *h,uint64_t stamp)
{
    memset(delta,0,sizeof(*delta));delta->n=1;delta->ordinal_base=h->data.n;
    delta->records[0]=h->data.records[h->data.n-1];
    delta->records[0].seq=(uint32_t)(h->data.n+1);delta->records[0].flags=16;
    delta->records[0].kind=20;delta->records[0].val=UINT32_C(0x05000003);
    delta->records[0].ts=stamp;delta->records[0].end=stamp+1;
}

static void t_chain_fallback(const t_history *source,t_cursor *delta,pgwt_life_cut cut,const char *reason,const char *label)
{
    t_history h=*source;h.count=0;
    pgwt_waits_cursor cursor={delta,t_rewind,t_next};pgwt_life *candidate=(pgwt_life *)(uintptr_t)1;
    pgwt_life_step step=PGWT_LIFE_READY;t_route_reason=NULL;
    int rc=t_call_resume(h.current,&cursor,&cut,&candidate,&step);
    printf("T_FALLBACK label=%s reason=%s rc=%d step=%u candidate_absent=%u W=%" PRIu64 "\n",
        label,t_route_reason ? t_route_reason : "none",rc,(unsigned)step,(unsigned)(candidate==NULL),cut.W);
    t_check(!rc && !candidate && step==PGWT_LIFE_NEEDS_BATCH && t_route_reason && !strcmp(t_route_reason,reason),"T.CONTINUATION fallback reason");
    for (size_t i=0;i<delta->n;++i) h.data.records[h.data.n++]=delta->records[i];
    h.cut=cut;
#ifndef T_HISTORY_REFERENCE
    uint64_t before[6];for (unsigned i=0;i<6;++i) before[i]=t_entries[i];
#endif
    t_history_rebuild(&h,label);
#ifndef T_HISTORY_REFERENCE
    for (unsigned i=0;i<6;++i) t_check(t_entries[i]>before[i],"T.EXTERNAL_REACH fallback rebuild");
    printf("T_FALLBACK_REBUILD label=%s waits=%" PRIu64 " accounting=%" PRIu64 " ordinals=%" PRIu64 " indexes=%" PRIu64 " cow=%" PRIu64 " sorter=%" PRIu64 "\n",
        label,t_entries[0]-before[0],t_entries[1]-before[1],t_entries[2]-before[2],t_entries[3]-before[3],t_entries[4]-before[4],t_entries[5]-before[5]);
#endif
    t_check(!pgwt_life_close(h.current),"T.RESOURCES fallback rebuild close");
}
static void t_chain_fallbacks(const t_history *main_history)
{
    t_history base=*main_history;base.data.n=3;base.current=main_history->handles[0];
    base.cut=(pgwt_life_cut){20,20,{true,9},{true,10},{false,0},false};
    t_cursor empty;memset(&empty,0,sizeof(empty));
    pgwt_life_cut cut=base.cut;cut.W=cut.b=30;cut.finished=true;
    t_chain_fallback(&base,&empty,cut,"actual_finish","fallback-finish");
    cut=base.cut;cut.W=cut.b=19;t_chain_fallback(&base,&empty,cut,"backwards_W","fallback-backwards-W");
    cut=base.cut;cut.W=cut.b=30;cut.Sc.value=9;t_chain_fallback(&base,&empty,cut,"backwards_Sc","fallback-backwards-Sc");
    cut=base.cut;cut.W=cut.b=30;cut.h.present=false;t_chain_fallback(&base,&empty,cut,"old_h_removal","fallback-h-removal");
    t_cursor delta;t_delta(&delta,&base,10);cut=base.cut;cut.W=cut.b=30;cut.h.value=11;
    t_chain_fallback(&base,&delta,cut,"outside_append_cut","fallback-outside-cut");
    t_delta(&delta,&base,22);delta.n=2;delta.records[0].kind=30;delta.records[0].end=22;delta.records[0].val=0;
    delta.records[1]=delta.records[0];delta.records[1].seq++;delta.records[1].kind=31;delta.records[1].ts=delta.records[1].end=21;
    cut=base.cut;cut.W=cut.b=30;t_chain_fallback(&base,&delta,cut,"raw_start_disorder","fallback-disorder");
    t_delta(&delta,&base,22);delta.n=2;delta.records[0].end=25;delta.records[1]=delta.records[0];
    delta.records[1].seq++;delta.records[1].ts=24;delta.records[1].end=27;
    cut=base.cut;cut.W=cut.b=30;cut.h.value=27;t_chain_fallback(&base,&delta,cut,"strict_support_overlap","fallback-strict-overlap");
    t_history finite=base;finite.count=0;finite.cut.h.value=20;t_history_rebuild(&finite,"finite-stop-prefix");
    cut=finite.cut;cut.W=cut.b=30;t_chain_fallback(&finite,&empty,cut,"finite_stop_dependency","fallback-finite-stop");
    t_check(!pgwt_life_close(finite.current),"T.RESOURCES finite-stop prefix close");
    t_history null_h=base;null_h.count=0;null_h.cut.h.present=false;t_history_rebuild(&null_h,"null-h-prefix");
    t_delta(&delta,&null_h,22);cut=null_h.cut;cut.W=cut.b=30;cut.h=(pgwt_waits_optional){true,23};
    t_chain_fallback(&null_h,&delta,cut,"null_h_initialization","fallback-null-h");
    t_check(!pgwt_life_close(null_h.current),"T.RESOURCES null-h prefix close");
    t_delta(&delta,&base,22);delta.records[0].pid=8;
    pgwt_waits_cursor bad={&delta,t_rewind,t_next};pgwt_life *candidate=(pgwt_life *)(uintptr_t)1;pgwt_life_step step=PGWT_LIFE_READY;
    cut=base.cut;cut.W=cut.b=30;t_route_reason=NULL;
    int rc=t_call_resume(base.current,&bad,&cut,&candidate,&step);
    printf("T_FALLBACK label=invalid-pid reason=%s rc=%d candidate_absent=%u step=%u\n",t_route_reason ? t_route_reason : "none",rc,(unsigned)(candidate==NULL),(unsigned)step);
    t_check(rc==-4 && !candidate && step==PGWT_LIFE_NEEDS_BATCH && !t_route_reason,"T.CONTINUATION invalid argument distinct");
    t_history invalid=base;invalid.count=0;t_history_rebuild(&invalid,"invalid-pid-rebuild");
    t_check(!pgwt_life_close(invalid.current),"T.RESOURCES invalid-pid rebuild close");
}
static void t_chain_close_orders(const t_history *source)
{
    for (unsigned order=0;order<2;++order) {
        t_history h=*source;h.count=0;pgwt_waits_cursor full={&h.data,t_rewind,t_next};pgwt_life *origin=NULL,*siblings[2]={NULL,NULL},*descendant=NULL;
        t_check(!t_call_rebuild(h.opened,&full,&h.cut,&origin),"T.CONTINUATION close-order origin");
        t_cursor empty;memset(&empty,0,sizeof(empty));pgwt_waits_cursor cursor={&empty,t_rewind,t_next};pgwt_life_step step;
        for (unsigned i=0;i<2;++i) t_check(!t_call_resume(origin,&cursor,&h.cut,&siblings[i],&step) && siblings[i] && step==PGWT_LIFE_READY,"T.CONTINUATION sibling READY");
        t_check(!t_call_resume(siblings[0],&cursor,&h.cut,&descendant,&step) && descendant && step==PGWT_LIFE_READY,"T.CONTINUATION descendant READY");
        char label[80];h.current=descendant;
        int n=snprintf(label,sizeof(label),"close-order-%u-descendant",order);t_check(n>0 && (size_t)n<sizeof(label),"T.CONTINUATION close label");t_transition(&h,label);
        if (!order) {
            t_check(!pgwt_life_close(origin) && !pgwt_life_close(siblings[0]),"T.RESOURCES ancestor-first close");
            h.current=descendant;t_transition(&h,"ancestor-first-descendant-survives");
            h.current=siblings[1];t_transition(&h,"ancestor-first-sibling-survives");
            t_check(!pgwt_life_close(descendant) && !pgwt_life_close(siblings[1]),"T.RESOURCES ancestor-first survivor close");
        } else {
            t_check(!pgwt_life_close(descendant) && !pgwt_life_close(origin),"T.RESOURCES descendant-first close");
            h.current=siblings[0];t_transition(&h,"descendant-first-parent-survives");
            h.current=siblings[1];t_transition(&h,"descendant-first-sibling-survives");
            t_check(!pgwt_life_close(siblings[0]) && !pgwt_life_close(siblings[1]),"T.RESOURCES descendant-first survivor close");
        }
        printf("T_CLOSE_ORDER order=%s siblings=2 descendant=1 survivor_queries=PASS\n",order ? "descendant-first":"ancestor-first");
    }
}

static void t_history_start(t_history *h,const char *witness,const pgwt_life_config *config,const pgwt_waits_input *input)
{
    memset(h,0,sizeof(*h));t_fixture(&h->data);
    if (!strcmp(witness,"page")) {
        /* Sequential raw records with scheduler records between calls produce
         * real gaps in the observation IDs without changing sequence validity. */
        pgwt_stream_record calls[3];memcpy(calls,h->data.records,sizeof(calls));
        h->data.n=5;
        for (size_t i=0;i<3;++i) {
            h->data.records[2*i]=calls[i];h->data.records[2*i].seq=(uint32_t)(2*i+1);
            if (i<2) {
                pgwt_stream_record scheduler=calls[i];scheduler.seq=(uint32_t)(2*i+2);
                scheduler.kind=30;scheduler.ts=scheduler.end;scheduler.val=0;scheduler.flags=16;
                h->data.records[2*i+1]=scheduler;
            }
        }
    }
    h->cut=(pgwt_life_cut){20,20,{true,9},{true,10},{false,0},false};
    if (!strcmp(witness,"replace")) {
        h->data.records[2].kind=1;h->data.records[2].end=4096;
        h->cut.h.value=h->data.records[2].ts;
    }
    t_check(!t_call_open(config,input,&h->opened),"T.CONFIG history open");
    h->current=h->opened;t_transition(h,"open");t_history_rebuild(h,"prefix");
    t_cursor original=h->data;pgwt_life_cut prefix_cut=h->cut;
    if (!strcmp(witness,"replace")) {
        h->data.records[1].val=UINT32_C(0x05000002);
        t_history_rebuild(h,"corrected");
        t_history old=*h;old.current=h->handles[0];old.data=original;old.cut=prefix_cut;
        t_transition(&old,"original-after-correction");
    }
    t_cursor delta;
    if (!strcmp(witness,"chain")) {
        memset(&delta,0,sizeof(delta));t_history_resume(h,&delta,&h->cut,"empty-same-cut");
        pgwt_life_cut next={25,25,{true,9},{true,20},{false,0},false};
        t_history_resume(h,&delta,&next,"empty-moving-cut");
        t_delta(&delta,h,32);delta.n=3;delta.records[0].kind=60;delta.records[0].end=32;delta.records[0].val=1u | (2u<<8);
        delta.records[1]=delta.records[0];delta.records[1].seq++;delta.records[1].kind=20;delta.records[1].end=33;
        delta.records[1].flags=144;delta.records[1].val=UINT32_C(0x05000002);
        delta.records[2]=delta.records[1];delta.records[2].seq++;delta.records[2].kind=30;delta.records[2].flags=16;
        delta.records[2].ts=delta.records[2].end=34;delta.records[2].val=0;
        for (size_t i=0;i<delta.n;++i) h->data.records[h->data.n++]=delta.records[i];
        next=(pgwt_life_cut){40,40,{true,33},{true,40},{false,0},false};
        t_history_resume(h,&delta,&next,"nonempty-ready-one");
        t_delta(&delta,h,42);delta.n=2;delta.records[0].kind=32;delta.records[0].end=42;delta.records[0].val=0;
        delta.records[1]=delta.records[0];delta.records[1].seq++;delta.records[1].kind=20;
        delta.records[1].ts=45;delta.records[1].end=46;delta.records[1].val=UINT32_C(0x05000003);
        for (size_t i=0;i<delta.n;++i) h->data.records[h->data.n++]=delta.records[i];
        next=(pgwt_life_cut){50,50,{true,46},{true,50},{false,0},false};
        t_history_resume(h,&delta,&next,"nonempty-ready-two");
        memset(&delta,0,sizeof(delta));next.W=next.b=UINT64_C(60000000050);
        t_history_resume(h,&delta,&next,"trailing-edge-moves");
        next.Sc.value=55;t_history_resume(h,&delta,&next,"split-moves");
        if (getenv("T_HISTORY_AUX")) { t_chain_fallbacks(h);t_chain_close_orders(h); }
    } else {
        t_delta(&delta,h,22);
        pgwt_life_cut next={30,30,{true,23},{true,30},{false,0},false};
        if (!strcmp(witness,"replace")) {
            delta.records[0].kind=1;delta.records[0].val=0;delta.records[0].end=4096;next.h.value=22;
        }
        h->data.records[h->data.n++]=delta.records[0];
        t_history_resume(h,&delta,&next,"nonempty-ready");
        if (!strcmp(witness,"replace")) {
            t_history old=*h;old.current=h->handles[0];old.data=original;old.cut=prefix_cut;
            t_transition(&old,"original-after-resume");
            old.current=h->handles[1];old.data=h->data;old.data.n=3;old.cut=prefix_cut;
            t_transition(&old,"corrected-after-resume");
        }
    }
}
static void t_history_close(t_history *h)
{
    for (size_t i=h->count;i>0;--i) t_check(!pgwt_life_close(h->handles[i-1]),"T.RESOURCES history close");
    t_check(!pgwt_life_close(h->opened),"T.RESOURCES history open close");
}
/* T_HISTORY_END */

extern const char *t_logical_path(const pgwt_life *,const char *);
typedef struct { char *path;char logical[80];uint64_t size,added; } t_sizes_entry;
typedef struct { t_sizes_entry files[64];size_t n;uint64_t total; } t_sizes;
static bool t_owned_logical(const t_history *history,const char *path,char *label,size_t capacity)
{
    for (size_t i=0;i<=history->count;++i) {
        const pgwt_life *life=i ? history->handles[i-1] : history->opened;
        const char *logical=t_logical_path(life,path);
        if (logical) {
            int n=snprintf(label,capacity,"owner-%zu.%s",i,logical);
            t_check(n>0 && (size_t)n<capacity,"T.APPEND logical path capacity");return true;
        }
    }
    return false;
}
static void t_sizes_capture(t_sizes *sizes,const t_history *history)
{
    memset(sizes,0,sizeof(*sizes));DIR *d=opendir(".");t_check(d!=NULL,"T.APPEND sizes directory");
    struct dirent *e;
    while ((e=readdir(d))) {
        if (!strcmp(e->d_name,".") || !strcmp(e->d_name,"..")) continue;
        char logical[80];
        /* Name every physical file owned by the equivalent public histories,
         * including unchanged opened and replaced ancestor generations. */
        if (!t_owned_logical(history,e->d_name,logical,sizeof(logical))) continue;
        struct stat st;t_check(sizes->n<64 && !stat(e->d_name,&st) && S_ISREG(st.st_mode),"T.APPEND independent stat");
        t_sizes_entry *p=&sizes->files[sizes->n++];p->path=strdup(e->d_name);memcpy(p->logical,logical,strlen(logical)+1);p->size=(uint64_t)st.st_size;
        t_check(p->path!=NULL,"T.APPEND observer path");
    }
    t_check(!closedir(d) && sizes->n>0,"T.APPEND nonempty ownership");
}
static void t_sizes_equivalent(const t_sizes *a,const t_sizes *b)
{
    t_check(a->n==b->n,"T.APPEND equivalent file set");
    for (size_t i=0;i<a->n;++i) {
        size_t j=0;while (j<b->n && strcmp(a->files[i].logical,b->files[j].logical)) ++j;
        t_check(j<b->n && a->files[i].size==b->files[j].size,"T.APPEND equivalent entry sizes");
    }
    printf("T_APPEND_EQUIVALENCE transcript=equal logical_files=%zu entry_sizes=equal\n",a->n);
}
static void t_sizes_measure(t_sizes *sizes,const char *label)
{
    sizes->total=0;
    for (size_t i=0;i<sizes->n;++i) {
        t_sizes_entry *p=&sizes->files[i];struct stat st;
        t_check(!stat(p->path,&st) && st.st_size>=(off_t)p->size,"T.APPEND file preserved");
        p->added=(uint64_t)st.st_size-p->size;sizes->total+=p->added;
        printf("T_APPEND_BYTES sample=%s logical=%s entry=%" PRIu64 " after=%" PRIu64 " added=%" PRIu64 "\n",
            label,p->logical,p->size,(uint64_t)st.st_size,p->added);
    }
    printf("T_APPEND_TOTAL sample=%s added=%" PRIu64 " files=%zu\n",label,sizes->total,sizes->n);
}
static void t_sizes_clear(t_sizes *sizes)
{ for (size_t i=0;i<sizes->n;++i) free(sizes->files[i].path); }
static bool t_append_within(const t_sizes *failed,const t_sizes *successful)
{
    bool ok=failed->n==successful->n && failed->total<=successful->total;
    for (size_t i=0;i<failed->n;++i) {
        size_t j=0;while (j<successful->n && strcmp(failed->files[i].logical,successful->files[j].logical)) ++j;
        bool bounded=j<successful->n && failed->files[i].added<=successful->files[j].added;
        printf("T_APPEND_BOUND logical=%s failed=%" PRIu64 " successful=%" PRIu64 " bounded=%u\n",
            failed->files[i].logical,failed->files[i].added,j<successful->n ? successful->files[j].added : 0,(unsigned)bounded);
        if (!bounded) ok=false;
    }
    return ok;
}

static const t_sizes *t_mutation_successful,*t_mutation_failed;
static void t_mutant_append_repeat(const t_sizes *previous)
{
    t_check(t_mutation_successful && previous,"T.QUALIFICATION repeated tail precondition");
    for (size_t i=0;i<t_mutation_successful->n;++i) {
        const t_sizes_entry *good=&t_mutation_successful->files[i];
        if (!good->added) continue;
        for (size_t j=0;j<previous->n;++j) {
            const t_sizes_entry *bad=&previous->files[j];
            if (strcmp(bad->logical,good->logical)) continue;
            struct stat st;
            t_check(!stat(bad->path,&st) && st.st_size>=0,"T.QUALIFICATION repeated tail stat");
            uint64_t end=(uint64_t)st.st_size+good->added+1;
            int fd=open(bad->path,O_WRONLY);
            t_check(fd>=0 && end<=INT64_MAX,"T.QUALIFICATION repeated tail open");
            off_t at=lseek(fd,(off_t)(end-1),SEEK_SET);const unsigned char byte=7;
            ssize_t n=write(fd,&byte,1);int closed=close(fd);
            t_check(at==(off_t)(end-1) && n==1 && !closed,"T.QUALIFICATION repeated tail write");
            t_mutant_reached();return;
        }
    }
    t_check(false,"T.QUALIFICATION repeated tail growth precondition");
}
void t_mutant_append(void)
{
    if (!t_active || !t_mutation_successful || !t_mutation_failed) return;
    const t_sizes_entry *good=NULL,*bad=NULL;
    for (size_t i=0;i<t_mutation_successful->n && !good;++i) {
        if (!t_mutation_successful->files[i].added) continue;
        for (size_t j=0;j<t_mutation_failed->n;++j)
            if (!strcmp(t_mutation_successful->files[i].logical,t_mutation_failed->files[j].logical)) {
                good=&t_mutation_successful->files[i];bad=&t_mutation_failed->files[j];break;
            }
    }
    t_check(good && bad,"T.QUALIFICATION tail mutation successful twin precondition");
    uint64_t end=bad->size+good->added+1;
    int fd=open(bad->path,O_WRONLY);t_check(fd>=0 && end<=INT64_MAX,"T.QUALIFICATION tail mutation open");
    off_t at=lseek(fd,(off_t)(end-1),SEEK_SET);const unsigned char byte=7;ssize_t n=write(fd,&byte,1);
    t_check(at==(off_t)(end-1) && n==1 && !close(fd),"T.QUALIFICATION tail mutation write");
    t_mutant_reached();printf("T_MUTATED_TAIL logical=%s successful_growth=%" PRIu64 " end=%" PRIu64 "\n",good->logical,good->added,end);
}
static int t_continuation_trial(const char *witness,uint64_t fault,int error,const char *operation)
{
    t_check(t_empty(),"T.RESOURCES continuation entry");size_t entry_fds=t_fds();
    t_reach_start();t_events_begin();t_scope_begin();int token=0;t_token=&token;
    pgwt_waits_memory memory={NULL,t_alloc,t_release};pgwt_life_config config={memory,".",65536,8};
    pgwt_waits_input input={PGWT_STREAM_VALID,t_token,true,7,0,20,{false,0}};
    t_history h;t_history_start(&h,witness,&config,&input);
    t_cursor delta;t_delta(&delta,&h,h.cut.W+2);pgwt_waits_cursor cursor={&delta,t_rewind,t_next};
    pgwt_life_cut cut={h.cut.W+10,h.cut.W+10,{true,h.cut.W+3},{true,h.cut.W+10},{false,0},false};
    t_cursor complete=h.data;complete.records[complete.n++]=delta.records[0];
    pgwt_waits_cursor full={&complete,t_rewind,t_next};
    bool resuming=!strcmp(operation,"resume");
    t_history twin;memset(&twin,0,sizeof(twin));t_sizes successful,failed;memset(&successful,0,sizeof(successful));memset(&failed,0,sizeof(failed));
    pgwt_life *twin_child=NULL;
    if (resuming) {
        t_history_start(&twin,witness,&config,&input);
        t_transcript(h.current,"../primary-trusted.transcript",true);t_transcript(twin.current,"../twin-trusted.transcript",true);
        t_check(t_same_file("../primary-trusted.transcript","../twin-trusted.transcript"),"T.APPEND equivalent trusted transcript");
        t_sizes_capture(&successful,&twin);t_sizes_capture(&failed,&h);t_sizes_equivalent(&failed,&successful);
        pgwt_life_step step=PGWT_LIFE_NEEDS_BATCH;
        t_check(!t_call_resume(twin.current,&cursor,&cut,&twin_child,&step) && twin_child && step==PGWT_LIFE_READY,"T.APPEND successful twin READY");
        t_sizes_measure(&successful,"successful-twin");
        t_mutation_successful=&successful;t_mutation_failed=&failed;
        t_transcript(twin_child,"../successful-twin.transcript",true);
    }
    t_transcript(h.current,"../before.transcript",true);t_prefix_capture();
    size_t before=t_used,fds=t_fds();pgwt_life *candidate=(pgwt_life *)(uintptr_t)1;pgwt_life_step step=PGWT_LIFE_READY;
    t_error=error;const char *second=getenv("T_SECOND_FAULT");t_fail_second=second ? strtoull(second,NULL,10) : 0;t_faults_configure(fault);
    t_call=resuming ? "resume-nonempty":"rebuild-from-resumed";t_active=true;
    int rc=resuming ? t_call_resume(h.current,&cursor,&cut,&candidate,&step) : t_call_rebuild(h.current,&full,&cut,&candidate);
    t_active=false;t_scope_check();
    printf("T_CALL witness=%s call=%s observed_rc=%d published=%u step=%u fault=%" PRIu64 " hits=%" PRIu64 " charges_entry=%zu charges_after=%zu fds_entry=%zu fds_after=%zu\n",
        witness,t_call,rc,(unsigned)(candidate!=NULL),(unsigned)step,fault,t_hits,before,t_used,fds,t_fds());
    t_census_print();t_check(!t_depth && t_phase_begins==t_phase_ends,"T.PHASES continuation restored");
    if (fault) t_check(t_hits==t_fault_count,"T.INVENTORY continuation intended opportunity");
    bool append_ok=true;
    (void)t_mutant_append_repeat;
    if (rc) {
        t_check(!candidate && (!resuming || step==PGWT_LIFE_NEEDS_BATCH),"T.CANDIDATE_NULL continuation");
        t_check(t_used==before && t_fds()==fds,"T.RESOURCES continuation failed restored");
        if (fault) t_check(t_fired_operation && rc==t_expected_error,"T.ERROR continuation propagation");
        t_prefix_check(!resuming);t_transcript(h.current,"../after.transcript",true);
        t_check(t_same_file("../before.transcript","../after.transcript"),"T.TRUSTED_BYTES continuation transcript");
        if (resuming) { t_sizes_measure(&failed,"failed-attempt");append_ok=t_append_within(&failed,&successful);
            printf("T_APPEND_ATTEMPT attempt=1 added=%" PRIu64 " successful=%" PRIu64 " bounded=%u\n",failed.total,successful.total,(unsigned)append_ok); }
        t_assert("T.CANDIDATE_NULL",1);t_assert("T.COMMIT",1);t_assert("T.TRUSTED_BYTES",1);t_assert("T.RESOURCES",1);t_assert("T.ERROR",1);
        const char *repetitions=getenv("T_REPEAT_FAILURES");
        unsigned repeat_n=repetitions ? (unsigned)strtoul(repetitions,NULL,10) : 1;
        t_check(repeat_n>=1 && repeat_n<=16,"T.APPEND bounded repeated trials");
        if (resuming && repeat_n>1) {
            size_t failures=t_fault_count;t_record_events=false;
            for (unsigned attempt=2;attempt<=repeat_n;++attempt) {
                uint64_t previous[64];for (size_t i=0;i<failed.n;++i) previous[i]=failed.files[i].added;
                size_t used=t_used,open_fds=t_fds();t_ordinal=0;t_hits=0;t_active=true;
                candidate=(pgwt_life *)(uintptr_t)1;step=PGWT_LIFE_READY;
                int again=t_call_resume(h.current,&cursor,&cut,&candidate,&step);t_active=false;t_scope_check();
                printf("T_APPEND_REPEAT attempt=%u rc=%d hits=%" PRIu64 " candidate_absent=%u needs_batch=%u\n",
                    attempt,again,t_hits,(unsigned)(candidate==NULL),(unsigned)(step==PGWT_LIFE_NEEDS_BATCH));
                t_check(again==rc && t_hits==failures && !candidate && step==PGWT_LIFE_NEEDS_BATCH,"T.CANDIDATE_NULL repeated resume");
                t_check(t_used==used && t_fds()==open_fds,"T.RESOURCES repeated resume");
                t_prefix_check(false);t_transcript(h.current,"../after.transcript",true);
                t_check(t_same_file("../before.transcript","../after.transcript"),"T.TRUSTED_BYTES repeated resume");
                t_sizes_measure(&failed,"repeated-total");t_sizes increment=failed;increment.total=0;
                for (size_t i=0;i<failed.n;++i) {
                    t_check(failed.files[i].added>=previous[i],"T.APPEND repeated monotonic sizes");
                    increment.files[i].added-=previous[i];increment.total+=increment.files[i].added;
                }
                bool bounded=t_append_within(&increment,&successful);
                printf("T_APPEND_ATTEMPT attempt=%u added=%" PRIu64 " successful=%" PRIu64 " bounded=%u\n",attempt,increment.total,successful.total,(unsigned)bounded);
                if (!bounded) append_ok=false;
            }
            printf("T_APPEND_GROWTH N=%u added=%" PRIu64 "\n",repeat_n,failed.total);
        }
        t_fault_count=0;int retry=resuming ? t_call_resume(h.current,&cursor,&cut,&candidate,&step) : t_call_rebuild(h.current,&full,&cut,&candidate);
        printf("T_RETRY observed_rc=%d published=%u\n",retry,(unsigned)(candidate!=NULL));
        t_check(!retry && candidate && (!resuming || step==PGWT_LIFE_READY),"T.ERROR continuation retry");
        if (resuming) {
            t_transcript(candidate,"../retry.transcript",true);
            t_check(t_same_file("../successful-twin.transcript","../retry.transcript"),"T.CONTINUATION retry equals twin");
        }
        if (append_ok) t_assert("T.APPEND",1);else puts("T_APPEND_RESULT FAIL bound=exceeded");
    } else t_check(!fault && candidate && (!resuming || step==PGWT_LIFE_READY),"T.COMMIT continuation success");
    h.current=candidate;h.data=complete;h.cut=cut;
    t_transition(&h,resuming ? "target-resume":"target-rebuild");
    t_prefix_clear();
    if (candidate) t_check(!pgwt_life_close(candidate),"T.RESOURCES continuation candidate close");
    if (twin_child) { t_check(!pgwt_life_close(twin_child),"T.RESOURCES twin close");t_history_close(&twin); }
    t_sizes_clear(&successful);t_sizes_clear(&failed);t_history_close(&h);
    t_scope_end();t_events_end();t_final_residuals();t_check(!t_used && t_fds()==entry_fds && t_empty(),"T.RESOURCES continuation final ownership");
    t_assert("T.CONTINUATION",1);if (!strcmp(witness,"replace")) t_assert("T.REPLACEMENT",1);
    if (t_phase_begins) t_assert("T.PHASES",t_phase_begins);
    t_check(append_ok,"T.APPEND successful twin bound");
    printf("T_DRIVER PASS witness=%s operation=%s append_bound=PASS scratch=empty\n",witness,operation);return 0;
}

static void t_census_print(void)
{
    for (size_t i=0;i<t_order_residue_count;++i)
        printf("T_ORDER_RESIDUE file=%s line=%u operation=guarded-error-assignment reached=%" PRIu64 "\n",t_order_residues[i].file,t_order_residues[i].line,t_order_residues[i].count);
    if (t_events_path) printf("T_EVENT_FILE path=%s records=%" PRIu64 "\n",t_events_path,t_ordinal);
    printf("T_CENSUS opportunities=%" PRIu64 " keys=%zu releases=%" PRIu64 " phases_begin=%" PRIu64 " phases_end=%" PRIu64 "\n",t_ordinal,t_site_count,t_releases,t_phase_begins,t_phase_ends);
    for (size_t i=0;i<t_site_count;++i) {
        t_site_record *s=&t_sites[i];
        const char *tu=strrchr(s->file,'/');tu=tu ? tu+1 : s->file;
        printf("T_SITE id=%zu tu=%s file=%s line=%u operation=%s call=%s phase=%s role=%u injectable=%u count=%" PRIu64 " first=%" PRIu64 " last=%" PRIu64 "\n",i,tu,s->file,s->line,s->op,s->call,s->phase,s->role,(unsigned)s->injectable,s->count,s->first,s->last);
    }
}
static void t_assert(const char *id,uint64_t n)
{ t_check(n>0,"T.INVENTORY nonvacuous assertion");printf("T_ASSERT id=%s reached=%" PRIu64 " checked=%" PRIu64 " PASS\n",id,n,n); }
static int t_observer_selftest(const char *mode)
{
    t_check(t_empty(),"T.RESOURCES selftest entry");size_t before=t_fds();
    int fd=open("sentinel",O_CREAT|O_EXCL|O_RDWR,0600);t_check(fd>=0,"T.QUALIFICATION selftest file");
    const unsigned char original[]={1,2,3};ssize_t n=write(fd,original,sizeof(original));
    t_check(n==(ssize_t)sizeof(original) && !close(fd),"T.QUALIFICATION selftest seed");
    t_prefix_capture();t_prefix_check(false);
    if (!strcmp(mode,"observer-append-clean") || !strcmp(mode,"observer-append-bad")) {
        t_sizes successful={0},failed={0};successful.n=failed.n=1;
        successful.files[0]=(t_sizes_entry){strdup("sentinel"),"sentinel",sizeof(original),0};
        failed.files[0]=(t_sizes_entry){strdup("sentinel"),"sentinel",sizeof(original),0};
        t_check(successful.files[0].path && failed.files[0].path,"T.APPEND selftest paths");
        fd=open("sentinel",O_WRONLY|O_APPEND);t_check(fd>=0,"T.APPEND selftest append open");
        const unsigned char tail=7;n=write(fd,&tail,1);t_check(n==1 && !close(fd),"T.APPEND selftest append");
        t_sizes_measure(&successful,"control-success");t_sizes_measure(&failed,"control-failed");
        t_check(t_append_within(&failed,&successful),"T.APPEND clean successful twin bound");
        if (!strcmp(mode,"observer-append-bad")) {
            fd=open("sentinel",O_WRONLY|O_APPEND);t_check(fd>=0,"T.APPEND selftest extra open");
            n=write(fd,&tail,1);t_check(n==1 && !close(fd),"T.APPEND selftest extra byte");
            t_sizes_measure(&failed,"control-extra-tail");
            t_check(t_append_within(&failed,&successful),"T.APPEND successful twin bound");
        }
        t_sizes_clear(&successful);t_sizes_clear(&failed);t_prefix_clear();
        t_check(!remove("sentinel") && t_empty() && t_fds()==before,"T.RESOURCES append control cleanup");
        puts("T_OBSERVERS PASS append=1");return 0;
    } else if (!strcmp(mode,"observer-prefix-bad")) {
        fd=open("sentinel",O_WRONLY);t_check(fd>=0,"T.QUALIFICATION selftest reopen");
        const unsigned char changed=9;n=write(fd,&changed,1);
        t_check(n==1 && !close(fd),"T.QUALIFICATION selftest alter");t_prefix_check(false);
    } else if (!strcmp(mode,"observer-fd-bad")) {
        fd=open("sentinel",O_RDONLY);t_check(fd>=0,"T.QUALIFICATION selftest fd");
        t_check(t_fds()==before,"T.RESOURCES failed call restored");
    } else if (!strcmp(mode,"observer-charge-bad")) {
        t_used=1;t_check(t_used==0,"T.RESOURCES failed call restored");
    } else if (!strcmp(mode,"observer-directory-bad")) {
        t_check(t_empty(),"T.RESOURCES final ownership");
    } else if (!strcmp(mode,"observer-transcript-bad")) {
        fd=open("twin",O_CREAT|O_EXCL|O_WRONLY,0600);t_check(fd>=0,"T.QUALIFICATION selftest twin");
        n=write(fd,original,sizeof(original));t_check(n==(ssize_t)sizeof(original) && !close(fd),"T.QUALIFICATION selftest twin write");
        t_check(t_same_file("sentinel","twin"),"T.TRUSTED_BYTES clean transcript");
        fd=open("twin",O_WRONLY);t_check(fd>=0,"T.QUALIFICATION selftest twin reopen");
        const unsigned char changed=9;n=write(fd,&changed,1);t_check(n==1 && !close(fd),"T.QUALIFICATION selftest twin alter");
        t_check(t_same_file("sentinel","twin"),"T.TRUSTED_BYTES transcript");
    } else if (!strcmp(mode,"observer-clean")) {
        t_prefix_clear();t_check(!remove("sentinel"),"T.QUALIFICATION selftest remove");
        t_check(!t_used && t_fds()==before && t_empty(),"T.RESOURCES clean selftest");
        puts("T_OBSERVERS PASS clean=1");return 0;
    } else return 2;
    puts("T_OBSERVERS SURVIVED");return 1;
}

static int t_refused_config(size_t buffer,uint64_t fault,int error)
{
    size_t entry_fds=t_fds();t_reach_start();t_events_begin();t_scope_begin();int token=0;t_token=&token;
    pgwt_waits_memory memory={NULL,t_alloc,t_release};pgwt_life_config good={memory,".",65536,8};
    pgwt_waits_input input={PGWT_STREAM_VALID,t_token,true,7,0,20,{false,0}};
    pgwt_life_cut cut={20,20,{false,0},{true,20},{false,0},false};
    t_cursor data;t_fixture(&data);pgwt_waits_cursor cursor={&data,t_rewind,t_next};
    pgwt_life *opened=NULL,*trusted=NULL,*probe=NULL,*candidate=(pgwt_life *)(uintptr_t)1;
    t_check(!t_call_open(&good,&input,&opened),"T.CONFIG refused trusted open");
    t_check(!t_call_rebuild(opened,&cursor,&cut,&trusted),"T.CONFIG refused trusted build");
    t_transcript(trusted,"../before.transcript",true);t_prefix_capture();
    size_t baseline=t_used,baseline_fds=t_fds();
    pgwt_life_config config=good;config.buffer_bytes=buffer;
    t_error=error;t_active=true;t_call="refused-config.open";
    const char *second=getenv("T_SECOND_FAULT");t_fail_second=second ? strtoull(second,NULL,10) : 0;
    t_faults_configure(fault);
    uint64_t config_events=t_ordinal, config_checks=0;
    int rc=t_call_open(&config,&input,&candidate);
    printf("T_CONFIG_RESULT buffer=%zu call=pgwt_life_open observed_rc=%d candidate_absent=%u\n",buffer,rc,(unsigned)(candidate==NULL));
    if (!fault && buffer == 0) { t_check(!rc && candidate,"T.CONFIG zero open success");++config_checks; }
    if (!fault && buffer == 256) {
        t_check(rc == -4 && !candidate && t_used == baseline && t_fds() == baseline_fds && t_ordinal == config_events,
                "T.CONFIG small open refusal");
        t_prefix_check(true);
        ++config_checks;
    }
    if (!rc) {
        probe=candidate;candidate=(pgwt_life *)(uintptr_t)1;
        size_t used=t_used,fds=t_fds();t_call="refused-config.rebuild";
        rc=t_call_rebuild(probe,&cursor,&cut,&candidate);
        printf("T_CONFIG_RESULT buffer=%zu call=pgwt_life_rebuild observed_rc=%d candidate_absent=%u charges_entry=%zu charges_after=%zu fds_entry=%zu fds_after=%zu\n",buffer,rc,(unsigned)(candidate==NULL),used,t_used,fds,t_fds());
        if (!fault && buffer == 0) { t_check(!rc && candidate,"T.CONFIG zero rebuild success");++config_checks; }
        if (rc) t_check(!candidate && t_used==used && t_fds()==fds,"T.RESOURCES refused rebuild immediate rollback");
    } else t_check(!candidate && t_used==baseline && t_fds()==baseline_fds,"T.RESOURCES refused open immediate rollback");
    t_active=false;t_scope_check();
    t_check(!t_depth && t_phase_begins==t_phase_ends,"T.PHASES refused scope");
    if (fault) t_check(t_hits==t_fault_count,"T.INVENTORY refused fault reach");
    t_census_print();
    t_prefix_check(true);t_transcript(trusted,"../after.transcript",true);
    t_check(t_same_file("../before.transcript","../after.transcript"),"T.TRUSTED_BYTES refused transcript");
    t_prefix_clear();
    if (candidate) t_check(!pgwt_life_close(candidate),"T.RESOURCES refused accepted close");
    if (probe) t_check(!pgwt_life_close(probe),"T.RESOURCES refused probe close");
    t_check(t_used==baseline && t_fds()==baseline_fds,"T.RESOURCES refused measured restoration");
    printf("T_CONFIG_ROLLBACK buffer=%zu charges_entry=%zu charges_after=%zu fds_entry=%zu fds_after=%zu transcript_equal=1 prefix_equal=1\n",buffer,baseline,t_used,baseline_fds,t_fds());
    t_check(!pgwt_life_close(trusted) && !pgwt_life_close(opened),"T.RESOURCES refused trusted close");
    t_scope_end();t_events_end();t_final_residuals();t_check(!t_used && t_fds()==entry_fds && t_empty(),"T.RESOURCES refused final cleanup");
    if (rc) { t_assert("T.CANDIDATE_NULL",1);t_assert("T.COMMIT",1); }t_assert("T.TRUSTED_BYTES",1);t_assert("T.RESOURCES",1);t_assert("T.APPEND",1);
    if (t_phase_begins) t_assert("T.PHASES",t_phase_begins);
    if (config_checks) t_assert("T.CONFIG",config_checks);
    else puts("T_CONFIG_CHECKS reached=0 checked=0 skipped=fault");
    printf("T_DRIVER PASS witness=refused-config buffer=%zu observed_rc=%d scratch=empty\n",buffer,rc);return 0;
}

static int t_real_anchor(const char *name)
{
    t_check(t_empty(),"T.RESOURCES anchor entry");size_t entry_fds=t_fds();
    if (!strcmp(name,"anchor-permission")) {
        printf("T_ANCHOR_PRECONDITION name=%s uid=%" PRIu64 " nonroot=%u\n",name,(uint64_t)geteuid(),(unsigned)(geteuid()!=0));
        if (geteuid()==0) {
            puts("T_ANCHOR SKIP name=anchor-permission reason=effective-root scratch=empty");
            return 0;
        }
    }
    int token=0;t_token=&token;t_reach_start();t_scope_begin();
    pgwt_waits_memory memory={NULL,t_alloc,t_release};pgwt_life_config good={memory,".",65536,8};
    pgwt_waits_input input={PGWT_STREAM_VALID,t_token,true,7,0,20,{false,0}};
    pgwt_life_cut cut={20,20,{false,0},{true,20},{false,0},false};
    t_cursor data;t_fixture(&data);pgwt_waits_cursor cursor={&data,t_rewind,t_next};
    pgwt_life *opened=NULL,*trusted=NULL,*candidate=(pgwt_life *)(uintptr_t)1;
    t_check(!t_call_open(&good,&input,&opened),"T.CONFIG anchor open");
    t_check(!t_call_rebuild(opened,&cursor,&cut,&trusted),"T.CONFIG anchor trusted");
    t_transcript(trusted,"../before.transcript",true);t_prefix_capture();
    size_t before=t_used,fds=t_fds();pgwt_life_config config=good;
    struct rlimit original={0,0};bool limited=false,permission=false;
    if (!strcmp(name,"anchor-nonexistent")) config.scratch_dir="./missing";
    else if (!strcmp(name,"anchor-permission")) {
        permission=true;
        t_check(!mkdir("read-only",0700) && !chmod("read-only",0500),"T.QUALIFICATION readonly directory");
        config.scratch_dir="./read-only";
    } else if (!strcmp(name,"anchor-descriptors")) {
        t_check(!getrlimit(RLIMIT_NOFILE,&original),"T.QUALIFICATION descriptor limit read");
        struct rlimit cap=original;cap.rlim_cur=0;
        t_check(!setrlimit(RLIMIT_NOFILE,&cap),"T.QUALIFICATION descriptor limit install");limited=true;
    } else return 2;
    t_call=name;t_active=true;int rc=t_call_open(&config,&input,&candidate);t_active=false;t_scope_check();
    if (limited) t_check(!setrlimit(RLIMIT_NOFILE,&original),"T.QUALIFICATION descriptor limit restore");
    printf("T_REAL_ANCHOR name=%s observed_rc=%d candidate_absent=%u charges_entry=%zu charges_after=%zu fds_entry=%zu fds_after=%zu errno_observed=%d\n",name,rc,(unsigned)(candidate==NULL),before,t_used,fds,t_fds(),t_kernel_errno);
    t_check(rc==-3 && !candidate,"T.ERROR real libc mapping");
    t_check(t_used==before && t_fds()==fds,"T.RESOURCES real anchor restored");
    t_prefix_check(true);t_transcript(trusted,"../after.transcript",true);
    t_check(t_same_file("../before.transcript","../after.transcript"),"T.TRUSTED_BYTES real anchor transcript");
    t_prefix_clear();if (permission) t_check(!chmod("read-only",0700) && !rmdir("read-only"),"T.RESOURCES anchor directory cleanup");
    t_check(!pgwt_life_close(trusted) && !pgwt_life_close(opened),"T.RESOURCES anchor handles close");
    t_scope_end();t_events_end();t_final_residuals();t_check(!t_used && t_fds()==entry_fds && t_empty(),"T.RESOURCES real anchor final");
    t_assert("T.ERROR",1);t_assert("T.CANDIDATE_NULL",1);t_assert("T.TRUSTED_BYTES",1);t_assert("T.RESOURCES",1);
    puts("T_ANCHOR PASS scratch=empty");return 0;
}

typedef struct { bool failed;uint64_t emitted,source_reads; } t_read_sink;
static int t_read_emit(void *ctx,const pgwt_a_item *item)
{
    t_read_sink *s=ctx;t_check(!s->failed,"T.ERROR read emission after sink failure");
    int rc=t_event(__FILE__,__LINE__,"read.emit",NULL,true);
    if (!rc && item->tag==PGWT_A_OBSERVATION) {
        const pgwt_waits_sources *sources=&item->value.observation.source_seqs;
        for (uint64_t at=0;at<sources->count && !rc;) {
            uint32_t values[32];size_t got=0;
            rc=t_event(__FILE__,__LINE__,"read.provenance",NULL,true);
            if (!rc) rc=sources->read(sources->ctx,at,values,sizeof(values)/sizeof(values[0]),&got);
            if (!rc) { t_check(got && got<=sizeof(values)/sizeof(values[0]) && got<=sources->count-at,"T.INVENTORY read provenance progress");at+=got;++s->source_reads; }
        }
    }
    if (rc) s->failed=true;else ++s->emitted;
    return rc;
}


/* Paging expectations are collected from full accounting replay, independently
 * of the indexed paging route. No identifier/population is an expected constant. */
typedef struct { uint64_t ids[64];size_t n; } t_page_ids;
static int t_page_collect(void *ctx,const pgwt_a_item *item)
{
    t_page_ids *p=ctx;
    if (item->tag==PGWT_A_OBSERVATION) {
        t_check(p->n<64 && (!p->n || item->value.observation.id>p->ids[p->n-1]),"T.PAGING replay order");
        p->ids[p->n++]=item->value.observation.id;
    }
    return 0;
}
typedef struct {
    const t_page_ids *all;size_t start,emitted,limit;
    pgwt_waits_optional *last;bool *more;bool failed;
} t_page_sink;
static int t_page_emit(void *ctx,pgwt_waits_action action,const pgwt_waits_observation *o)
{
    t_page_sink *s=ctx;
    t_check(!s->failed,"T.ERROR page emission after sink failure");
    t_check(!s->last->present && !s->last->value && !*s->more,"T.PAGING callback metadata staged");
    t_check(action==PGWT_WAITS_UPSERT && s->emitted<s->limit && s->start+s->emitted<s->all->n &&
            o->id==s->all->ids[s->start+s->emitted],"T.PAGING strict transcript IDs");
    int rc=t_event(__FILE__,__LINE__,"page.emit",NULL,true);
    if (!rc) {
        for (uint64_t at=0;at<o->source_seqs.count && !rc;) {
            uint32_t values[32];size_t got=0;
            rc=t_event(__FILE__,__LINE__,"page.provenance",NULL,true);
            if (!rc) rc=o->source_seqs.read(o->source_seqs.ctx,at,values,32,&got);
            if (!rc) { t_check(got && got<=32 && got<=o->source_seqs.count-at,"T.PAGING provenance progress");at+=got; }
        }
    }
    if (rc) s->failed=true;
    else ++s->emitted;
    return rc;
}
static int t_page_call(const pgwt_life *life,const t_page_ids *ids,uint64_t after,size_t limit)
{
    size_t start=0;while (start<ids->n && ids->ids[start]<=after) ++start;
    pgwt_waits_optional last={true,UINT64_MAX};bool more=true;
    t_page_sink state={ids,start,0,limit,&last,&more,false};pgwt_waits_sink sink={&state,t_page_emit};
    int rc=pgwt_life_observations(life,after,limit,&sink,&last,&more);
    if (rc) {
        printf("T_PAGE_FAILURE generation=%s operation=%s emitted=%zu population=%zu last_present=%u last=%" PRIu64 " more=%u\n",t_call,t_fired_operation ? t_fired_operation : "none",state.emitted,ids->n,(unsigned)last.present,last.value,(unsigned)more);
        t_check(!last.present && !last.value && !more,"T.PAGING failed public metadata reset");
    }
    else {
        size_t expected=ids->n-start;if (expected>limit) expected=limit;
        t_check(state.emitted==expected && last.present==(expected!=0) &&
                last.value==(expected ? ids->ids[start+expected-1] : 0) && more==(start+expected<ids->n),"T.PAGING public metadata and population");
    }
    printf("T_PAGE after=%" PRIu64 " limit=%zu population=%zu emitted=%zu rc=%d last_present=%u last=%" PRIu64 " more=%u\n",
        after,limit,ids->n,state.emitted,rc,(unsigned)last.present,last.value,(unsigned)more);
    return rc;
}
static void t_page_matrix(const pgwt_life *life,const t_page_ids *ids,const char *generation)
{
    uint64_t after[132]={0,UINT64_MAX};size_t n=2;bool gap=false,interior_gap=false;
    for (size_t i=0;i<ids->n;++i) {
        after[n++]=ids->ids[i];
        if (ids->ids[i] && (!i || ids->ids[i]>ids->ids[i-1]+1)) { after[n++]=ids->ids[i]-1;gap=true;if (i) interior_gap=true; }
    }
    t_check(!ids->n || interior_gap,"T.PAGING interior gap precondition");
    size_t cases=0;
    for (size_t i=0;i<n;++i) {
        size_t remaining=0;for (size_t j=0;j<ids->n;++j) if (ids->ids[j]>after[i]) ++remaining;
        size_t limits[]={0,1,remaining,remaining ? remaining-1 : 0,remaining+1};
        for (size_t j=0;j<sizeof(limits)/sizeof(limits[0]);++j) {
            t_check(!t_page_call(life,ids,after[i],limits[j]),"T.PAGING clean matrix");++cases;
        }
    }
    /* Every one-item continuation is checked against the same full transcript. */
    uint64_t previous=0;
    for (size_t i=0;i<ids->n;++i) { t_check(!t_page_call(life,ids,previous,1),"T.PAGING stitched pages");previous=ids->ids[i]; }
    printf("T_PAGE_CASES generation=%s cases=%zu transcript_population=%zu gap_request=%u stitched=%zu\n",generation,cases,ids->n,(unsigned)gap,ids->n);
    t_assert("T.PAGING",cases+ids->n);
}
static int t_page_trial(uint64_t fault,int error,const char *operation)
{
    t_check(t_empty(),"T.RESOURCES page entry");size_t entry_fds=t_fds();
    t_reach_start();t_events_begin();t_scope_begin();int token=0;t_token=&token;
    pgwt_waits_memory memory={NULL,t_alloc,t_release};pgwt_life_config config={memory,".",65536,8};
    pgwt_waits_input input={PGWT_STREAM_VALID,t_token,true,7,0,20,{false,0}};
    t_history h;t_history_start(&h,"page",&config,&input);
    const pgwt_life *life=!strcmp(operation,"page-empty") ? h.opened : !strcmp(operation,"page-initial") ? h.handles[0] : h.current;
    t_page_ids ids={{0},0};pgwt_a_sink collect={&ids,t_page_collect};
    t_check(!pgwt_life_replay(life,&collect),"T.PAGING complete transcript");
    printf("T_PAGE_ORACLE generation=%s source=full-accounting-replay population=%zu ids=",operation,ids.n);
    for (size_t i=0;i<ids.n;++i) printf("%s%" PRIu64,i ? ",":"",ids.ids[i]);
    putchar('\n');
    if (life!=h.opened) t_check(ids.n>1,"T.PAGING available later emission");
    t_page_matrix(life,&ids,operation);
    t_transcript(life,"../before.transcript",life!=h.opened);t_prefix_capture();
    size_t used=t_used,fds=t_fds();t_error=error;t_faults_configure(fault);
    t_call=operation;t_active=true;int rc=t_page_call(life,&ids,0,ids.n+1);t_active=false;t_scope_check();
    printf("T_CALL witness=page call=%s observed_rc=%d fault=%" PRIu64 " hits=%" PRIu64 "\n",operation,rc,fault,t_hits);
    t_census_print();
    if (fault) {
        t_check(t_hits==t_fault_count,"T.INVENTORY page intended opportunity");
        t_check(rc==t_expected_error,"T.ERROR page propagation");t_assert("T.ERROR",1);
        t_check(t_used==used && t_fds()==fds,"T.RESOURCES page failed restored");
        t_prefix_check(true);t_transcript(life,"../after.transcript",life!=h.opened);
        t_check(t_same_file("../before.transcript","../after.transcript"),"T.TRUSTED_BYTES page transcript");
        t_assert("T.TRUSTED_BYTES",1);t_assert("T.RESOURCES",1);t_assert("T.COMMIT",1);t_assert("T.APPEND",1);
        t_fault_count=0;t_check(!t_page_call(life,&ids,0,ids.n+1),"T.PAGING same-page retry");
        t_check(!t_page_call(life,&ids,ids.n ? ids.ids[0] : 0,1),"T.PAGING next-page retry");
    } else t_check(!rc,"T.PAGING clean target");
    t_assert("T.PAGING",1);t_prefix_clear();t_history_close(&h);t_scope_end();t_events_end();t_final_residuals();
    t_check(!t_used && t_fds()==entry_fds && t_empty(),"T.RESOURCES page final ownership");
    puts("T_DRIVER PASS witness=page scratch=empty");return 0;
}


static unsigned t_order_site;
static bool t_order_inject;
static uint64_t t_order_hits[2],t_order_checks;
int t_order_hook(unsigned site,unsigned role,int actual)
{
    if (!t_active || site!=t_order_site) return actual;
    t_check(role<2,"T.FIRST_ERROR role");++t_order_hits[role];
    int code=t_order_inject && t_order_hits[role]==1 ? (role ? -6 : -5) : actual;
    printf("T_ORDER_HOOK site=%u role=%s actual=%d returned=%d reached=%" PRIu64 "\n",site,role ? "later":"primary",actual,code,t_order_hits[role]);
    return code;
}
void t_order_seen(unsigned site,int primary,int later,int returned)
{
    if (!t_active || site!=t_order_site) return;
    if (t_order_inject && (primary!=-5 || later!=-6)) return;
    printf("T_ORDER_RESULT site=%u primary=%d later=%d both_reached=%u returned=%d\n",site,primary,later,(unsigned)(t_order_hits[0]>0 && t_order_hits[1]>0),returned);
    t_check(t_order_hits[0] && t_order_hits[1] && returned==(primary ? primary : later),"T.FIRST_ERROR named cleanup assignment");
    ++t_order_checks;
}
void t_order_arm(void) { t_active=true;t_call="ordering-cleanup"; }
void t_order_disarm(void) { t_active=false; }
int t_order_probe(unsigned,const pgwt_life_config *);
static int t_order_trial(unsigned site,bool inject)
{
    t_check(t_empty(),"T.RESOURCES ordering entry");size_t fds=t_fds();
    t_reach_start();t_scope_begin();int token=0;t_token=&token;t_order_site=site;t_order_inject=inject;
    pgwt_waits_memory memory={NULL,t_alloc,t_release};pgwt_life_config config={memory,".",65536,8};int rc;
    if (site==237 || site==269 || site==295) rc=t_order_probe(site,&config);
    else {
        pgwt_waits_input input={PGWT_STREAM_VALID,t_token,true,7,0,20,{false,0}};
        t_history h;t_history_start(&h,"resumed",&config,&input);
        /* 2334 belongs to a COW child; the other two belong to the origin.
         * Real cleanup completes before the boundary hook supplies its code. */
        if (site==2334) {
            pgwt_life *child=h.current;--h.count;
            t_order_arm();rc=pgwt_life_close(child);t_order_disarm();
        } else {
            while (h.count>1) { t_check(!pgwt_life_close(h.handles[--h.count]),"T.RESOURCES ordering child close"); }
            pgwt_life *root=h.handles[0];h.count=0;
            t_order_arm();rc=pgwt_life_close(root);t_order_disarm();
        }
        t_history_close(&h);
    }
    t_census_print();
    t_check(t_order_checks>0 && t_order_hits[0]>0 && t_order_hits[1]>0,"T.FIRST_ERROR mandatory site reached");
    t_check(rc==(inject ? -5 : 0),"T.FIRST_ERROR public return");
    t_scope_end();t_final_residuals();t_check(!t_used && t_fds()==fds && t_empty(),"T.RESOURCES ordering final ownership");
    t_assert("T.FIRST_ERROR",t_order_checks);t_assert("T.RESOURCES",1);
    printf("T_ORDERING PASS site=%u injected=%u primary_hooks=%" PRIu64 " later_hooks=%" PRIu64 " checks=%" PRIu64 " returned=%d scratch=empty\n",site,(unsigned)inject,t_order_hits[0],t_order_hits[1],t_order_checks,rc);return 0;
}


static int t_removal_trial(uint64_t first,uint64_t second)
{
    t_check(t_empty(),"T.RESOURCES removal entry");size_t entry_fds=t_fds();
    t_reach_start();t_events_begin();t_scope_begin();t_fail_second=second;t_error=-5;t_faults_configure(first);
    size_t fds=t_fds();
    pgwt_waits_memory memory={NULL,t_alloc,t_release};pgwt_life_config config={memory,".",65536,8};
    int rc=t_order_probe(269,&config);t_census_print();
    t_check(rc==(first ? -3 : 0) && t_hits==t_fault_count,"T.ERROR removal libc mapping");
    t_check(!t_used && t_fds()==fds,"T.RESOURCES removal charges and descriptors");
    t_scope_end();t_events_end();t_final_residuals();t_check(t_empty() && t_fds()==entry_fds,"T.RESOURCES exact removal cleanup");
    t_assert("T.RESOURCES",1);if (first) t_assert("T.ERROR",1);
    printf("T_REMOVAL PASS failures=%" PRIu64 " returned=%d scratch=empty\n",t_hits,rc);return 0;
}

int main(int argc,char **argv)
{
    t_heap_perturb();
    if (argc==4 && !strcmp(argv[1],"ordering-remove")) return t_removal_trial(strtoull(argv[2],NULL,10),strtoull(argv[3],NULL,10));
    if (argc==4 && !strcmp(argv[1],"ordering")) return t_order_trial((unsigned)strtoul(argv[2],NULL,10),strtoul(argv[3],NULL,10)!=0);
    if (argc==2 && !strncmp(argv[1],"anchor-",7)) return t_real_anchor(argv[1]);
    if (argc==2) return t_observer_selftest(argv[1]);
    if (argc!=6 && argc!=7) { fprintf(stderr,"usage: driver witness target-count fault-ordinal error buffer [rebuild|replay]\n");return 2; }
    if (argc==7 && strcmp(argv[6],"replay") && strcmp(argv[6],"rebuild") && strcmp(argv[6],"resume") && strncmp(argv[6],"page-",5)) { fputs("invalid internal operation\n",stderr);return 2; }
    bool reading=argc==7 && !strcmp(argv[6],"replay");
    t_check(t_empty(),"T.RESOURCES empty entry");size_t entry_fds=t_fds();
    const char *witness=argv[1];size_t target_count=(size_t)strtoull(argv[2],NULL,10);
    uint64_t fault=strtoull(argv[3],NULL,10);t_error=(int)strtol(argv[4],NULL,10);
    size_t buffer=(size_t)strtoull(argv[5],NULL,10);
    if (!strcmp(witness,"page")) return t_page_trial(fault,t_error,argv[6]);
    if (!strcmp(witness,"refused-config")) return t_refused_config(buffer,fault,t_error);
    if (!strcmp(witness,"resumed") || !strcmp(witness,"replace") || !strcmp(witness,"chain"))
        return t_continuation_trial(witness,fault,t_error,argc==7 ? argv[6] : "resume");
    t_reach_start();t_events_begin();t_scope_begin();int token=0;t_token=&token;
    pgwt_waits_memory memory={NULL,t_alloc,t_release};pgwt_life_config config={memory,".",buffer,8};
    pgwt_waits_input input={PGWT_STREAM_VALID,t_token,true,7,0,4096,{false,0}};
    t_cursor data;t_fixture(&data);pgwt_waits_cursor cursor={&data,t_rewind,t_next};
    pgwt_life_cut cut={4096,4096,{false,0},{true,4096},{false,0},false};
    pgwt_life *opened=NULL,*trusted=NULL,*candidate=(pgwt_life *)(uintptr_t)1;
    int rc=t_call_open(&config,&input,&opened);
    printf("T_CALL witness=%s call=open buffer=%zu observed_rc=%d published=%u\n",witness,buffer,rc,(unsigned)(opened!=NULL));
    if (rc) {
        t_check(!opened && !t_used && t_fds()==entry_fds && t_empty(),"T.RESOURCES refused open rollback");
        t_check(!strcmp(witness,"refused-config"),"T.CONFIG open failed");
        t_assert("T.CANDIDATE_NULL",1);t_assert("T.RESOURCES",1);
        puts("T_DRIVER PASS refused_at=open");return 0;
    }
    trusted=opened;
    if (!strcmp(witness,"populated") || !strcmp(witness,"ordering")) {
        rc=t_call_rebuild(opened,&cursor,&cut,&trusted);t_check(!rc && trusted,"T.CONFIG populated setup");
        data.records[1].val=UINT32_C(0x05000002);
    }
    t_transcript(trusted,"../before.transcript",trusted!=opened);t_prefix_capture();
    size_t before_used=t_used,before_fds=t_fds();
    data.n=target_count;data.at=0;
    const char *second=getenv("T_SECOND_FAULT");t_fail_second=second ? strtoull(second,NULL,10) : 0;
    t_faults_configure(fault);
    t_read_sink read_state={false,0,0};pgwt_a_sink read_sink={&read_state,t_read_emit};
    t_active=true;t_call=reading ? "replay" : target_count ? "rebuild-populated" : "rebuild-empty";
    if (reading) { candidate=NULL;rc=pgwt_life_replay(trusted,&read_sink); }
    else rc=t_call_rebuild(trusted,&cursor,&cut,&candidate);
    t_active=false;t_scope_check();
    printf("T_CALL witness=%s call=%s buffer=%zu observed_rc=%d published=%u fault=%" PRIu64 " hits=%" PRIu64 " charges_entry=%zu charges_after=%zu fds_entry=%zu fds_after=%zu\n",witness,t_call,buffer,rc,(unsigned)(candidate!=NULL),fault,t_hits,before_used,t_used,before_fds,t_fds());
    t_census_print();
    t_check(!t_depth && t_phase_begins==t_phase_ends,"T.PHASES restored");
    if (fault) t_check(t_hits==t_fault_count,"T.INVENTORY intended opportunity reached");
    if (rc) {
        if (fault) { t_check(t_fired_operation && rc==t_expected_error,"T.ERROR propagation");t_assert("T.ERROR",1); }
        if (!reading) t_check(!candidate,"T.CANDIDATE_NULL");
        t_check(t_used==before_used && t_fds()==before_fds,"T.RESOURCES failed call restored");
        t_prefix_check(true);t_transcript(trusted,"../after.transcript",trusted!=opened);
        t_check(t_same_file("../before.transcript","../after.transcript"),"T.TRUSTED_BYTES transcript");
        if (!reading) t_assert("T.CANDIDATE_NULL",1);
        t_assert("T.COMMIT",1);t_assert("T.TRUSTED_BYTES",1);t_assert("T.RESOURCES",1);t_assert("T.APPEND",1);
        t_fault_count=0;data.at=0;read_state=(t_read_sink){false,0,0};
        int retry=reading ? pgwt_life_replay(trusted,&read_sink) : t_call_rebuild(trusted,&cursor,&cut,&candidate);
        printf("T_RETRY observed_rc=%d published=%u\n",retry,(unsigned)(candidate!=NULL));
        if (strcmp(witness,"refused-config")) t_check(!retry && (reading || candidate),"T.ERROR retry");
    } else {
        t_check(reading || candidate!=NULL,"T.COMMIT success publication");
        if (fault) t_check(false,"T.ERROR injected failure ignored");
    }
    t_prefix_clear();
    if (candidate) t_check(!pgwt_life_close(candidate),"T.RESOURCES candidate close");
    if (trusted!=opened) t_check(!pgwt_life_close(trusted),"T.RESOURCES trusted close");
    t_check(!pgwt_life_close(opened),"T.RESOURCES opened close");
    t_scope_end();t_events_end();t_final_residuals();
    t_check(!t_used && t_fds()==entry_fds && t_empty(),"T.RESOURCES final ownership");
    if (t_phase_begins) t_assert("T.PHASES",t_phase_begins);
    printf("T_DRIVER PASS witness=%s target=%zu peak=%zu\n",witness,target_count,t_peak);return 0;
}

#endif /* T_DRIVER */
#endif /* !T_LIFE_SOURCE */
