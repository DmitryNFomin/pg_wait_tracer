/* Included by driver.c: mocks of precisely the production callback interface.
 * Events are emitted at callback entry AND return, independently of the writer.
 * The driver input is test-owned; no expected result enters these callbacks. */
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "pure_capture_checkpoint.h"
static uint64_t counts[3];
void pgwt_cp_test_count(unsigned k, uint64_t n) { counts[k]+=n; }
typedef struct { unsigned kind,id,component,present,rc; uint64_t value; } override;
typedef struct {
    FILE *file;
    unsigned char *descriptor, *pending, *during_sync, *reserved;
    size_t descriptor_size,pending_size,sync_size,reserved_size,used,peak,allocation_calls;
    unsigned request_id,nc,nr,np,inventory,write_calls,write_fail,write_cap,fail_operation,fail_nth;
    unsigned operation_calls[11], override_count,busy,alloc_fail,trace,comma;
    unsigned syncs,receipts,locked,closed,broken_calls,drain_failure,short_writes;
    uint64_t clock,audit,positions[256],producers[256],bytes;
    override overrides[512];
    pgwt_cp_writer *writer;
} mock;
static uint64_t u64(const unsigned char *p, unsigned n)
{
    uint64_t v=0;
    for (unsigned i=0;i<n;++i) v|=(uint64_t)p[i]<<(8*i);
    return v;
}
static void event(mock *m,const char *name,uint64_t a,uint64_t b,int rc)
{
    if (!m->trace) return;
    printf("%s[\"%s\",%" PRIu64 ",%" PRIu64 ",%d]",m->comma ? ",":"",name,a,b,rc);
    m->comma=1;
}
static mock *active_mock;
void pgwt_cp_test_reach(unsigned id) { event(active_mock,"reach",id,active_mock->request_id,0); }
static int allocate(void *ctx,size_t n,void **out)
{
    mock *m=ctx;
    ++m->allocation_calls;
    *out=NULL;
    if (m->alloc_fail==m->allocation_calls) return -2;
    *out=malloc(n);
    if (!*out) return -2;
    m->used+=n;
    if (m->used>m->peak) m->peak=m->used;
    return 0;
}
static void release(void *ctx,void *p,size_t n)
{
    mock *m=ctx;
    m->used-=n;
    free(p);
}
static int sampled(void *ctx,pgwt_cp_sample_kind k,uint32_t id,unsigned component,pgwt_waits_optional *out)
{
    mock *m=ctx;
    event(m,"sample.begin",k,((uint64_t)id<<32)|component,0);
    *out=(pgwt_waits_optional){true,0};
    if (k==PGWT_CP_CLOCK) out->value=++m->clock;
    else if (k==PGWT_CP_AUDIT) out->value=m->audit;
    else if (k==PGWT_CP_SETTING) {
        const unsigned char *p=m->descriptor+265+9*component;
        *out=(pgwt_waits_optional){p[0]!=0,u64(p+1,8)};
    } else if (k==PGWT_CP_CPU) {
        /* Input descriptors use sorted sparse CPU ids too. */
        for (unsigned i=0;i<m->nc;++i) {
            pgwt_cp_test_count(0,1);
            const unsigned char *p=m->descriptor+304+86*i;
            if (u64(p,4)==id) {
                p+=5+9*component;
                *out=(pgwt_waits_optional){p[0]!=0,u64(p+1,8)};
                break;
            }
        }
    } else if (k==PGWT_CP_SKIP) {
        unsigned lo=0,hi=m->np;
        while (lo<hi) {
            pgwt_cp_test_count(0,1);
            unsigned mid=lo+(hi-lo)/2;
            const unsigned char *p=m->descriptor+304+86*m->nc+32*m->nr+45*mid;
            if (u64(p,4)<id) lo=mid+1;
            else hi=mid;
        }
        if (lo<m->np) {
            const unsigned char *p=m->descriptor+304+86*m->nc+32*m->nr+45*lo+36;
            *out=(pgwt_waits_optional){p[0]!=0,u64(p+1,8)};
        }
    } else if (k==PGWT_CP_PRODUCER || k==PGWT_CP_REACHED) out->value=k==PGWT_CP_PRODUCER ? m->producers[id-1]:m->positions[id-1];
    int rc=0;
    for (unsigned i=0;i<m->override_count;++i) {
        pgwt_cp_test_count(0,1);
        override *o=&m->overrides[i];
        if (o->kind==(unsigned)k && o->id==id && o->component==component) {
            *out=(pgwt_waits_optional){o->present!=0,o->value};
            rc=o->rc==256 ? -3:o->rc==257 ? 0:(int)o->rc;
            if (o->rc==256 || o->rc==257) o->kind=UINT32_MAX;
        }
    }
    event(m,"sample.end",k,out->present ? out->value:UINT64_MAX,rc);
    return rc;
}
static int operated(void *ctx,pgwt_cp_operation op)
{
    mock *m=ctx;
    event(m,"op.begin",op,m->locked,0);
    ++m->operation_calls[op];
    int rc=m->fail_operation==(unsigned)op+1 && m->operation_calls[op]==m->fail_nth ? -3:0;
    if (op==PGWT_CP_BARRIER && !rc) ++m->audit;
    if (op==PGWT_CP_DRAIN_LOCK && !rc) m->locked=1;
    if (op==PGWT_CP_DRAIN_UNLOCK && !rc) m->locked=0;
    if (op==PGWT_CP_WAIT_WRITES && !rc && m->pending_size) {
        event(m,"pending.write",m->pending_size,0,0);
        rc=pgwt_cp_writer_data(m->writer,m->pending,m->pending_size/64);
        m->pending_size=0;
    }
    if (op==PGWT_CP_SYNC_CHECKPOINT) {
        ++m->syncs;
        if (m->sync_size) {
            event(m,"concurrent.drain",m->sync_size,m->locked,0);
            int data_rc=pgwt_cp_writer_data(m->writer,m->during_sync,m->sync_size/64);
            if (data_rc) rc=data_rc;
            m->sync_size=0;
        }
    }
    if (op==PGWT_CP_CLOSE_STREAM) m->closed=1;
    event(m,"op.end",op,m->locked,rc);
    return rc;
}
static int inventoried(void *ctx,unsigned *status)
{
    mock *m=ctx;
    *status=m->inventory;
    event(m,"inventory",*status,0,m->inventory>2 ? -3:0);
    return m->inventory>2 ? -3:0;
}
static int written(void *ctx,const unsigned char *p,size_t n,size_t *done)
{
    mock *m=ctx;
    ++m->write_calls;
    if (n>=44 && u64(p,4)==n) {
        unsigned type=(unsigned)u64(p+4,2);
        event(m,"frame",type,m->bytes,0);
        if ((type==2 || type==3) && n>=324) event(m,"checkpoint.class",p[132],u64(p+40,8),0);
        if (type==4 && n==92) event(m,"final.close",p[40],m->closed,0);
    }
    event(m,"write.begin",n,m->bytes,0);
    size_t take=m->write_cap && n>m->write_cap ? m->write_cap:n;
    if (m->write_fail==m->write_calls) take=0;
    pgwt_cp_test_count(2,1);
    *done=fwrite(p,1,take,m->file);
    int rc=*done!=take || !take ? -3:0;
    if (*done<n) ++m->short_writes;
    pgwt_cp_test_count(0,*done);
    m->bytes+=*done;
    event(m,"write.end",*done,m->bytes,rc);
    return rc;
}
static int drained(void *ctx,const pgwt_waits_optional *targets,size_t n,pgwt_cp_writer *w)
{
    mock *m=ctx;
    (void)targets;
    (void)w;
    event(m,"drain.begin",n,m->locked,0);
    while (m->busy) {
        pgwt_cp_test_count(0,1);
        pgwt_cp_test_count(2,1);
        event(m,"busy.retry",m->busy,m->locked,0);
        --m->busy;
    }
    if (!m->drain_failure && m->reserved_size) {
        int rc=pgwt_cp_writer_data(w,m->reserved,m->reserved_size/64);
        if (rc) return rc;
        m->reserved_size=0;
        for (unsigned i=0;i<256;++i) {
            pgwt_cp_test_count(0,1);
            m->positions[i]=m->producers[i];
        }
    }
    event(m,"drain.end",n,m->locked,m->drain_failure ? -3:0);
    return m->drain_failure ? -3:0;
}
static int synced(void *ctx,uint64_t ordinal,uint64_t B,uint64_t E,uint64_t W)
{
    mock *m=ctx;
    ++m->receipts;
    event(m,"synced",ordinal,W,0);
    event(m,"synced.range",B,E,0);
    return 0;
}
