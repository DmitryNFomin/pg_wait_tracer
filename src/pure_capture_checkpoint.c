#include "pure_capture_checkpoint.h"
#include <stdatomic.h>
#include <string.h>

#ifdef PGWT_CP_TEST
extern void pgwt_cp_test_count(unsigned, uint64_t);
extern void pgwt_cp_test_reach(unsigned);
#define COUNT(k,n) pgwt_cp_test_count((k),(uint64_t)(n))
#else
#define COUNT(k,n) ((void)0)
#endif
/* Work, CRC byte visits, callback/descriptor calls. Test hooks observe the
 * production loops; they do not supply a result or a writer decision. */
typedef pgwt_waits_optional sample;
typedef struct { bool present; uint64_t lo, hi; } wide;
typedef struct { uint32_t id; sample missing; } cpu;
typedef struct { uint32_t id; sample baseline, last; } program;
typedef struct { uint32_t id; sample initial, target, reached; } ring;
struct pgwt_cp_writer {
    pgwt_cp_config cfg;
    size_t allocation, frame_capacity, checkpoint_capacity;
    unsigned char *descriptor, *frame, *checkpoint;
    cpu *cpus;
    ring *rings;
    program *programs;
    sample *targets;
    unsigned nc, nr, np, settings_count;
    bool qualified, baseline_invalid, persistent, directory_synced;
    bool finished, scheduling_stopped;
    atomic_bool broken;
    atomic_flag append_lock, attempt_lock;
    atomic_uint_fast64_t errors;
    uint64_t offset, previous, sequence, records, ordinal, previous_cp, last_w;
    uint32_t previous_crc, stream_crc, crc_table[256];
    wide baseline[6], last[6];
    sample settings[3], writer_baseline;
    unsigned receipt_status;
    uint64_t receipt_duration;
};
static uint64_t get(const unsigned char *p, unsigned n)
{
    uint64_t v=0;
    for (unsigned i=0;i<n;++i) {
        COUNT(0,1);
        v|=(uint64_t)p[i]<<(8*i);
    }
    return v;
}
static void put(unsigned char *p, uint64_t v, unsigned n)
{
    for (unsigned i=0;i<n;++i) {
        COUNT(0,1);
        p[i]=(unsigned char)(v>>(8*i));
    }
}
static sample read_sample(const unsigned char *p)
{
    return (sample){p[0]==1,get(p+1,8)};
}
static bool valid_sample(const unsigned char *p)
{
    return p[0]<=1 && (p[0] || get(p+1,8)==0);
}
static void put_sample(unsigned char *p, sample v)
{
    p[0]=(unsigned char)v.present;
    put(p+1,v.present ? v.value:0,8);
}
static bool any(const unsigned char *p, size_t n)
{
    unsigned v=0;
    for (size_t i=0;i<n;++i) {
        COUNT(0,1);
        v|=p[i];
    }
    return v!=0;
}
static wide add(wide a, sample b)
{
    COUNT(0,1);
    if (!b.present) a.present=false;
    uint64_t old=a.lo;
    a.lo+=b.value;
    a.hi+=a.lo<old;
    return a;
}
static int compare(wide a, wide b)
{
    COUNT(0,1);
    if (a.hi!=b.hi) return a.hi>b.hi ? 1:-1;
    return a.lo==b.lo ? 0:a.lo>b.lo ? 1:-1;
}
static uint32_t crc(pgwt_cp_writer *w, uint32_t c, const unsigned char *p, size_t n)
{
    COUNT(1,n);
    for (size_t i=0;i<n;++i) {
        c=w->crc_table[(c^p[i])&255]^(c>>8);
    }
    return c;
}
static void lock(pgwt_cp_writer *w)
{
    while (atomic_flag_test_and_set_explicit(&w->append_lock,memory_order_acquire)) {
        COUNT(0,1);
    }
}
static void unlock(pgwt_cp_writer *w)
{
    atomic_flag_clear_explicit(&w->append_lock,memory_order_release);
}
static int operation(pgwt_cp_writer *w, pgwt_cp_operation op)
{
    COUNT(2,1);
    return w->cfg.io.operation(w->cfg.io.ctx,op);
}
static void error(pgwt_cp_writer *w)
{
    uint_fast64_t old=atomic_fetch_add_explicit(&w->errors,1,memory_order_relaxed);
    if (old==UINT64_MAX) atomic_store(&w->broken,true);
}
static sample observe(pgwt_cp_writer *w, pgwt_cp_sample_kind kind, uint32_t id, unsigned component)
{
    sample out={false,0};
    COUNT(2,1);
    int rc=w->cfg.io.sample(w->cfg.io.ctx,kind,id,component,&out);
    if (rc || !out.present) return (sample){false,0};
    return out;
}
static int clock_stamp(pgwt_cp_writer *w, unsigned component, uint64_t *value)
{
    sample s=observe(w,PGWT_CP_CLOCK,0,component);
    if (!s.present || !s.value) return -3;
    *value=s.value;
    return 0;
}
/* Count every observed short/error operation, even when a later retry succeeds.
 * A zero-progress/error return stops the chain, never resumes at a new frame. */
static int write_all(pgwt_cp_writer *w, const unsigned char *p, size_t n)
{
    size_t pos=0;
    while (pos<n) {
        size_t done=0, take=n-pos;
        COUNT(2,1);
        int rc=w->cfg.io.write(w->cfg.io.ctx,p+pos,take,&done);
        COUNT(0,1);
        if (rc || done!=take) error(w);
        if (done>take || !done) {
            atomic_store(&w->broken,true);
            return -3;
        }
        pos+=done;
    }
    return 0;
}
/* append_lock is held through complete write and optional fflush only. It is
 * deliberately released before fsync. A frame's checksum visits each byte once. */
static int frame(pgwt_cp_writer *w, unsigned type, unsigned char *payload, size_t bytes, bool flush)
{
    if (atomic_load(&w->broken) || bytes>w->frame_capacity-44 ||
        w->offset>UINT64_MAX-bytes-44 || w->sequence==UINT64_MAX) return -3;
    unsigned char *p=w->frame;
    size_t n=bytes+44;
    put(p,n,4);
    put(p+4,type,2);
    put(p+6,type==2 || type==3 ? 2:1,2);
    put(p+8,w->sequence+1,8);
    put(p+16,w->offset,8);
    put(p+24,w->previous,8);
    put(p+32,w->previous_crc,4);
    put(p+36,0,4);
    if (type==2 || type==3) put(payload+16,w->offset,8);
    if (type==4) put(payload+10,w->offset,8);
    if (payload!=p+40) {
        COUNT(0,bytes);
        memcpy(p+40,payload,bytes);
    }
    uint32_t checksum=crc(w,UINT32_MAX,p,n-4)^UINT32_MAX;
    put(p+n-4,checksum,4);
    int rc=write_all(w,p,n);
    if (rc) return rc;
    w->previous=w->offset;
    w->offset+=n;
    w->previous_crc=checksum;
    ++w->sequence;
    if (type==1) {
        w->stream_crc=crc(w,w->stream_crc,p+40,bytes);
        w->records+=bytes/64;
    }
    if (flush && operation(w,PGWT_CP_FLUSH)) error(w);
    return 0;
}
static bool safe(unsigned i, sample s)
{
    return s.present && (i==1 ? s.value<=1:s.value==1);
}
static int validate(const unsigned char *d, size_t n)
{
    if (!d || n<304 || n>1048576-28) return -4;
    unsigned nc=(unsigned)get(d+292,4), nr=(unsigned)get(d+296,4), np=(unsigned)get(d+300,4);
    if (!nc || nc>256 || nr!=nc || !np || np>4096 || n!=304+86*nc+32*nr+45*np) return -4;
    if (!any(d,16) || !any(d+16,16) || get(d+224,4)!=1 ||
        d[244]>1 || d[246]>1 || d[247]>1) return -4;
    for (unsigned i=0;i<6;++i) {
        COUNT(0,1);
        bool nonzero=any(d+32+32*i,32);
        if (i<4 || d[244]) {
            if (!nonzero) return -4;
        } else if (nonzero) return -4;
    }
    if (d[245]!=(d[244] ? 1:0) || !valid_sample(d+256)) return -4;
    for (unsigned i=0;i<3;++i) {
        COUNT(0,1);
        if (!valid_sample(d+265+9*i)) return -4;
    }
    if ((d[274] && get(d+275,8)>3) || (!d[246] && d[283])) return -4;
    size_t at=304;
    uint32_t previous=0;
    for (unsigned i=0;i<nc;++i,at+=86) {
        COUNT(0,1);
        uint32_t id=(uint32_t)get(d+at,4);
        if (id>255 || (i && id<=previous) || d[at+4]>1) return -4;
        previous=id;
        for (unsigned j=0;j<9;++j) {
            COUNT(0,1);
            if (!valid_sample(d+at+5+9*j)) return -4;
        }
    }
    for (unsigned i=0;i<nr;++i,at+=32) {
        COUNT(0,1);
        uint64_t capacity=get(d+at+8,8), producer=get(d+at+16,8);
        if (get(d+at,4)!=get(d+304+86*i,4)+1 ||
            get(d+at+4,4)+1!=get(d+at,4) || capacity<4096 ||
            (capacity&(capacity-1)) || producer%8 || producer!=get(d+at+24,8)) return -4;
    }
    previous=0;
    for (unsigned i=0;i<np;++i,at+=45) {
        COUNT(0,1);
        uint32_t id=(uint32_t)get(d+at,4);
        if (!id || id<=previous || !valid_sample(d+at+36)) return -4;
        previous=id;
    }
    return 0;
}
int pgwt_cp_writer_open(const pgwt_cp_config *config, pgwt_cp_writer **out)
{
    if (!out) return -4;
    *out=NULL;
    if (!config || !config->memory.alloc || !config->memory.release ||
        !config->io.sample || !config->io.operation || !config->io.inventory ||
        !config->io.write || !config->io.drain || !config->io.synced) return -4;
    int rc=validate(config->descriptor,config->descriptor_bytes);
    if (rc) return rc;
    const unsigned char *d=config->descriptor;
    unsigned nc=(unsigned)get(d+292,4), nr=(unsigned)get(d+296,4), np=(unsigned)get(d+300,4);
    size_t cp=44+280+9*nc+9*np+18*nr+56;
    size_t buffer=config->buffer_bytes ? config->buffer_bytes:65536;
    if (buffer<108 || buffer>4194348) return -4;
    if (buffer<cp) buffer=cp;
    /* The largest input is bounded above, so these additions cannot overflow. */
    size_t arrays=nc*sizeof(cpu)+nr*sizeof(ring)+np*sizeof(program)+nr*sizeof(sample);
    size_t n=sizeof(pgwt_cp_writer)+arrays+config->descriptor_bytes+buffer+cp;
    void *allocation=NULL;
    COUNT(2,1);
    rc=config->memory.alloc(config->memory.ctx,n,&allocation);
    if (rc) return rc;
    if (!allocation) return -2;
    COUNT(0,sizeof(pgwt_cp_writer));
    memset(allocation,0,sizeof(pgwt_cp_writer));
    pgwt_cp_writer *w=allocation;
    w->cfg=*config;
    w->allocation=n;
    w->nc=nc;
    w->nr=nr;
    w->np=np;
    w->frame_capacity=buffer;
    w->checkpoint_capacity=cp;
    w->cpus=(cpu *)(w+1);
    w->rings=(ring *)(w->cpus+nc);
    w->programs=(program *)(w->rings+nr);
    w->targets=(sample *)(w->programs+np);
    w->descriptor=(unsigned char *)(w->targets+nr);
    w->frame=w->descriptor+config->descriptor_bytes;
    w->checkpoint=w->frame+buffer;
    COUNT(0,config->descriptor_bytes);
    memcpy(w->descriptor,d,config->descriptor_bytes);
    w->cfg.descriptor=w->descriptor;
    atomic_init(&w->broken,false);
    atomic_init(&w->errors,d[256] ? get(d+257,8):0);
    atomic_flag_clear(&w->append_lock);
    atomic_flag_clear(&w->attempt_lock);
    w->qualified=d[244]!=0;
    w->settings_count=d[246] ? 3:2;
    w->writer_baseline=read_sample(d+256);
    w->baseline_invalid=!d[247] || get(d+248,8)!=0 ||
        !w->writer_baseline.present || w->writer_baseline.value!=0;
    for (unsigned i=0;i<3;++i) {
        COUNT(0,1);
        w->settings[i]=read_sample(d+265+9*i);
        if (i<w->settings_count && !safe(i,w->settings[i])) w->baseline_invalid=true;
    }
    const unsigned families[6]={0,1,3,4,7,8};
    for (unsigned j=0;j<6;++j) {
        COUNT(0,1);
        w->baseline[j]=(wide){true,0,0};
    }
    for (unsigned i=0;i<nc;++i) {
        COUNT(0,1);
        size_t at=304+86*i;
        w->cpus[i]=(cpu){(uint32_t)get(d+at,4),read_sample(d+at+23)};
        for (unsigned j=0;j<6;++j) {
            COUNT(0,1);
            w->baseline[j]=add(w->baseline[j],read_sample(d+at+5+9*families[j]));
        }
    }
    for (unsigned j=0;j<6;++j) {
        COUNT(0,1);
        w->last[j]=w->baseline[j];
        if (!w->baseline[j].present || w->baseline[j].lo || w->baseline[j].hi) w->baseline_invalid=true;
    }
    for (unsigned i=0;i<nr;++i) {
        COUNT(0,1);
        size_t at=304+86*nc+32*i;
        sample initial={true,get(d+at+16,8)};
        w->rings[i]=(ring){(uint32_t)get(d+at,4),initial,initial,initial};
    }
    for (unsigned i=0;i<np;++i) {
        COUNT(0,1);
        size_t at=304+86*nc+32*nr+45*i;
        sample baseline=read_sample(d+at+36);
        w->programs[i]=(program){(uint32_t)get(d+at,4),baseline,baseline};
        if (!baseline.present) w->baseline_invalid=true;
    }
    for (unsigned i=0;i<256;++i) {
        COUNT(0,1);
        uint32_t c=i;
        for (unsigned j=0;j<8;++j) {
            COUNT(0,1);
            c=(c>>1)^((c&1) ? UINT32_C(0xedb88320):0);
        }
        w->crc_table[i]=c;
    }
    w->stream_crc=UINT32_MAX;
    /* Header may exceed the frame buffer. Stream its fixed prefix, validated
     * copied descriptor and checksum without a second descriptor allocation. */
    unsigned char h[24]={'P','G','W','T','C','P','1','\n'};
    put(h+8,1,2);
    put(h+10,1,2);
    put(h+12,config->descriptor_bytes+28,4);
    put(h+16,config->descriptor_bytes,4);
    put(h+20,0,4);
    uint32_t c=crc(w,UINT32_MAX,h,24);
    c=crc(w,c,w->descriptor,config->descriptor_bytes)^UINT32_MAX;
    unsigned char tail[4];
    put(tail,c,4);
    rc=write_all(w,h,24);
    if (!rc) rc=write_all(w,w->descriptor,config->descriptor_bytes);
    if (!rc) rc=write_all(w,tail,4);
    if (rc) {
        config->memory.release(config->memory.ctx,w,n);
        return rc;
    }
    w->offset=config->descriptor_bytes+28;
    w->previous_crc=c;
    *out=w;
    return 0;
}
int pgwt_cp_writer_data(pgwt_cp_writer *w, const unsigned char *records, size_t count)
{
    if (!w || (!records && count) || count>SIZE_MAX/64) return -4;
    lock(w);
    int rc=0;
    if (w->finished || atomic_load(&w->broken) || count>UINT64_MAX-w->records) rc=-3;
    size_t pos=0;
    while (!rc && pos<count) {
        COUNT(0,1);
        size_t take=(w->frame_capacity-44)/64;
        if (take>65536) take=65536;
        if (take>count-pos) take=count-pos;
        COUNT(0,take*64+take);
        memcpy(w->frame+40,records+pos*64,take*64);
        rc=frame(w,1,w->frame+40,take*64,false);
        pos+=take;
    }
    unlock(w);
    return rc;
}
static void reason(bool *reasons, unsigned code, bool condition)
{
    COUNT(0,1);
    if (condition) reasons[code]=true;
}
static void put_receipt(pgwt_cp_writer *w, unsigned char *p)
{
    put(p,w->previous_cp,8);
    p[8]=(unsigned char)w->receipt_status;
    put_sample(p+9,(sample){w->previous_cp!=0,w->receipt_duration});
}
int pgwt_cp_writer_attempt(pgwt_cp_writer *w)
{
    if (!w) return -4;
    if (atomic_flag_test_and_set(&w->attempt_lock)) return -4;
    int rc=0;
    bool held=false;
    if (w->finished || w->scheduling_stopped || atomic_load(&w->broken)) {
        rc=-3;
        goto done;
    }
    if (!w->qualified) goto done;
    uint64_t times[8];
    if (clock_stamp(w,0,&times[0]) || times[0]<=w->last_w || w->ordinal==UINT64_MAX) {
        w->scheduling_stopped=true;
        rc=-3;
        goto done;
    }
    w->last_w=times[0];
    unsigned barrier=0, update=2, audit=2;
    if (clock_stamp(w,1,&times[1])) goto bad_clock;
    sample before=observe(w,PGWT_CP_AUDIT,0,0), after={false,0};
    if (!before.present) {
        barrier=1;
        audit=1;
    } else if (operation(w,PGWT_CP_BARRIER)) {
        barrier=1;
        update=1;
    } else {
        update=0;
        after=observe(w,PGWT_CP_AUDIT,0,1);
        audit=after.present && after.value>before.value ? 0:1;
        if (audit) barrier=1;
    }
    if (clock_stamp(w,2,&times[2])) goto bad_clock;
    held=operation(w,PGWT_CP_DRAIN_LOCK)==0;
    bool writes_ready=held && operation(w,PGWT_CP_WAIT_WRITES)==0;
    if (clock_stamp(w,3,&times[3])) goto bad_clock;
    for (unsigned i=0;i<w->nr;++i) {
        COUNT(0,1);
        w->targets[i]=writes_ready ? observe(w,PGWT_CP_PRODUCER,w->rings[i].id,0):(sample){false,0};
    }
    if (clock_stamp(w,4,&times[4])) goto bad_clock;
    int drain_rc=-3;
    if (writes_ready) {
        COUNT(2,1);
        drain_rc=w->cfg.io.drain(w->cfg.io.ctx,w->targets,w->nr,w);
    }
    for (unsigned i=0;i<w->nr;++i) {
        COUNT(0,1);
        sample reached=drain_rc ? (sample){false,0}:observe(w,PGWT_CP_REACHED,w->rings[i].id,0);
        put_sample(w->checkpoint+40+280+9*w->nc+9*w->np+18*i,w->targets[i]);
        put_sample(w->checkpoint+40+280+9*w->nc+9*w->np+18*i+9,reached);
    }
    if (held) {
        int failed=operation(w,PGWT_CP_DRAIN_UNLOCK);
        held=false;
        if (failed) {
            /* An exclusion-release error is a reader-path failure. */
            atomic_store(&w->broken,true);
            rc=-3;
            goto done;
        }
    }
    if (clock_stamp(w,5,&times[5]) || clock_stamp(w,6,&times[6])) goto bad_clock;
    bool reasons[29]={false};
    wide sums[6];
    for (unsigned j=0;j<6;++j) sums[j]=(wide){true,0,0};
    unsigned char *p=w->checkpoint+40;
    const unsigned families[6]={0,1,3,4,7,8};
    for (unsigned i=0;i<w->nc;++i) {
        COUNT(0,1);
        for (unsigned j=0;j<6;++j) {
            COUNT(0,1);
            sums[j]=add(sums[j],observe(w,PGWT_CP_CPU,w->cpus[i].id,families[j]));
        }
        put_sample(p+280+9*i,observe(w,PGWT_CP_CPU,w->cpus[i].id,2));
    }
    for (unsigned j=0;j<6;++j) {
        COUNT(0,1);
        reason(reasons,6,!sums[j].present);
        reason(reasons,7,sums[j].present && ((w->last[j].present && compare(sums[j],w->last[j])<0) ||
            (w->baseline[j].present && compare(sums[j],w->baseline[j])<0)));
        reason(reasons,8+j,sums[j].present && w->baseline[j].present && compare(sums[j],w->baseline[j])>0);
        if (sums[j].present) w->last[j]=sums[j];
        p[156+17*j]=(unsigned char)sums[j].present;
        put(p+157+17*j,sums[j].present ? sums[j].lo:0,8);
        put(p+165+17*j,sums[j].present ? sums[j].hi:0,8);
    }
    for (unsigned i=0;i<w->np;++i) {
        COUNT(0,1);
        program *pr=&w->programs[i];
        sample s=observe(w,PGWT_CP_SKIP,pr->id,0);
        put_sample(p+280+9*w->nc+9*i,s);
        reason(reasons,6,!s.present);
        reason(reasons,7,s.present && ((pr->baseline.present && s.value<pr->baseline.value) ||
            (pr->last.present && s.value<pr->last.value)));
        reason(reasons,14,s.present && pr->baseline.present && s.value>pr->baseline.value);
        if (s.present) pr->last=s;
    }
    for (unsigned i=0;i<w->nr;++i) {
        COUNT(0,1);
        ring *r=&w->rings[i];
        sample target=read_sample(p+280+9*w->nc+9*w->np+18*i);
        sample reached=read_sample(p+289+9*w->nc+9*w->np+18*i);
        reason(reasons,20,!target.present || !reached.present || target.value%8 ||
            reached.value%8 || reached.value<target.value);
        reason(reasons,7,(target.present && (target.value<r->initial.value || (r->target.present && target.value<r->target.value))) ||
            (reached.present && (reached.value<r->initial.value || (r->reached.present && reached.value<r->reached.value))));
        if (target.present) r->target=target;
        if (reached.present) r->reached=reached;
    }
    for (unsigned i=0;i<3;++i) {
        COUNT(0,1);
        sample s=i<w->settings_count ? observe(w,PGWT_CP_SETTING,0,i):(sample){false,0};
        if (i==1 && s.present && s.value>3) s=(sample){false,0};
        put_sample(p+111+9*i,s);
        if (i>=w->settings_count) continue;
        reason(reasons,15,!s.present);
        reason(reasons,16,s.present && w->settings[i].present && s.value!=w->settings[i].value);
        reason(reasons,17,s.present && !safe(i,s));
    }
    unsigned inventory=1;
    COUNT(2,1);
    if (w->cfg.io.inventory(w->cfg.io.ctx,&inventory) || inventory>2) inventory=1;
    sample reader=observe(w,PGWT_CP_READER_ERRORS,0,0);
    sample writer={true,atomic_load(&w->errors)};
    put_sample(p+93,reader);
    put_sample(p+102,writer);
    reason(reasons,1,w->baseline_invalid);
    reason(reasons,3,barrier!=0);
    reason(reasons,4,inventory==1);
    reason(reasons,5,inventory==2);
    reason(reasons,18,reader.present && reader.value>0);
    reason(reasons,19,w->writer_baseline.present && writer.value!=w->writer_baseline.value);
    reason(reasons,21,w->receipt_status==2);
    reason(reasons,25,w->persistent);
    reason(reasons,26,audit==1);
    reason(reasons,27,!reader.present);
    if (clock_stamp(w,7,&times[7])) goto bad_clock;
    for (unsigned i=1;i<8;++i) {
        COUNT(0,1);
        if (times[i]<times[i-1]) goto bad_clock;
    }
    unsigned nreason=0, class_id=0;
    for (unsigned i=1;i<=28;++i) {
        COUNT(0,1);
        if (reasons[i]) {
            ++nreason;
        }
    }
    /* R09 persistent codes are explicit to make the wire vocabulary auditable. */
    if (reasons[1] || reasons[2] || reasons[5] || reasons[7] || reasons[8] || reasons[9] ||
        reasons[10] || reasons[11] || reasons[12] || reasons[13] || reasons[14] || reasons[16] ||
        reasons[17] || reasons[18] || reasons[19] || reasons[21] || reasons[25] || reasons[26]) class_id=2;
    else if (nreason) class_id=1;
    else class_id=0;
    if (class_id==2) w->persistent=true;
    put(p,++w->ordinal,8);
    put(p+8,times[0],8);
    put(p+24,w->previous_cp,8);
    for (unsigned i=1;i<8;++i) {
        COUNT(0,1);
        put(p+24+8*i,times[i],8);
    }
    p[88]=(unsigned char)barrier;
    p[89]=(unsigned char)update;
    p[90]=(unsigned char)audit;
    p[91]=(unsigned char)inventory;
    p[92]=(unsigned char)class_id;
    put_sample(p+138,before);
    put_sample(p+147,after);
    put_receipt(w,p+258);
    put(p+276,nreason,4);
    size_t bytes=280+9*w->nc+9*w->np+18*w->nr;
    for (unsigned i=1;i<=28;++i) {
        COUNT(0,1);
        if (reasons[i]) {
            put(p+bytes,i,2);
            bytes+=2;
        }
    }
    lock(w);
    uint64_t B=w->offset;
    rc=frame(w,class_id ? 3:2,p,bytes,true);
    uint64_t E=w->offset;
    unlock(w);
    if (rc) goto done;
    /* Exactly one file sync, after the checkpoint write and flush. */
    uint64_t begin=0, end=0;
    bool begin_known=clock_stamp(w,8,&begin)==0;
    int sync_rc=operation(w,PGWT_CP_SYNC_CHECKPOINT);
    if (sync_rc) error(w);
    bool end_known=clock_stamp(w,9,&end)==0;
    if (!begin_known || !end_known || end<begin) goto bad_clock;
    w->previous_cp=B;
    w->receipt_status=sync_rc ? 2:1;
    w->receipt_duration=end-begin;
    if (!w->directory_synced && !sync_rc) {
        int directory_rc=operation(w,PGWT_CP_SYNC_DIRECTORY);
        if (directory_rc) error(w);
        else w->directory_synced=true;
    }
    if (!sync_rc && w->directory_synced && !class_id && atomic_load(&w->errors)==writer.value) {
        COUNT(2,1);
        rc=w->cfg.io.synced(w->cfg.io.ctx,w->ordinal,B,E,times[0]);
    }
    goto done;
bad_clock:
    /* W already started this attempt, but mandatory timing/receipt evidence
     * cannot be encoded. End incomplete; never append a misleading FINAL. */
    w->scheduling_stopped=true;
    atomic_store(&w->broken,true);
    rc=-3;
done:
    if (held) (void)operation(w,PGWT_CP_DRAIN_UNLOCK);
    atomic_flag_clear(&w->attempt_lock);
    return rc;
}
int pgwt_cp_writer_finish(pgwt_cp_writer *w)
{
    if (!w) return -4;
    if (atomic_flag_test_and_set(&w->attempt_lock)) return -4;
    lock(w);
    int rc=0;
    if (w->finished || atomic_load(&w->broken)) {
        rc=-3;
        goto done;
    }
    w->finished=true;
    if (operation(w,PGWT_CP_FLUSH)) error(w);
    int close_rc=operation(w,PGWT_CP_CLOSE_STREAM);
    if (close_rc) error(w);
    if (operation(w,PGWT_CP_REOPEN_VERIFY)) {
        rc=-3;
        goto done;
    }
    unsigned char p[48]={0};
    p[0]=close_rc ? 2:1;
    put_sample(p+1,(sample){true,atomic_load(&w->errors)});
    put(p+18,w->records,8);
    put(p+26,w->stream_crc^UINT32_MAX,4);
    put_receipt(w,p+30);
    uint64_t before_receipt=atomic_load(&w->errors);
    rc=frame(w,4,p,sizeof p,false);
    if (atomic_load(&w->errors)!=before_receipt) rc=-3;
    if (operation(w,PGWT_CP_FLUSH)) rc=-3;
    /* Receipt-storage failures are operational and cannot alter FINAL's
     * already serialized stream-handle evidence. Always close the appender. */
    if (operation(w,PGWT_CP_SYNC_FINAL)) rc=-3;
    if (operation(w,PGWT_CP_CLOSE_FINAL)) rc=-3;
    if (!w->directory_synced) {
        if (operation(w,PGWT_CP_SYNC_DIRECTORY)) rc=-3;
        else w->directory_synced=true;
    }
done:
    unlock(w);
    atomic_flag_clear(&w->attempt_lock);
    return rc;
}
int pgwt_cp_writer_close(pgwt_cp_writer *w)
{
    if (!w) return 0;
    pgwt_waits_memory m=w->cfg.memory;
    size_t n=w->allocation;
    COUNT(2,1);
    m.release(m.ctx,w,n);
    return 0;
}
