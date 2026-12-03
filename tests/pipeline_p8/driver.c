#include "mock.c"
/* Private binary transport: u64 descriptor length, u64 action count, u64 trace,
 * u64 buffer size, u64 allocation-fault; descriptor; then (u32 action,u32 bytes,
 * payload). Actions: 1 DATA, 2 attempt, 3 finish, 4 sample override (6 u64),
 * 5 reset overrides, 6 operation fault (op+1,nth), 7 inventory, 8 short-write
 * cap, 9 zero-progress write call, 10 copied batch, 11 drain failure, 12 BUSY,
 * 13 DATA during sync, 14 bulk DATA repeat count + one raw record.
 * One response per request, every output file retained outside the checkout. */
static int bytes(void *p,size_t n) { return fread(p,1,n,stdin)==n ? 0:-1; }
int main(int argc,char **argv)
{
    if (argc!=2) return 2;
    unsigned request=0;
    for (;;) {
        unsigned char header[40];
        size_t got=fread(header,1,sizeof header,stdin);
        if (!got && feof(stdin)) return 0;
        if (got!=sizeof header) return 2;
        size_t nd=(size_t)u64(header,8), actions=(size_t)u64(header+8,8);
        if (nd>1048576 || actions>1000000) return 2;
        mock m={0};
        m.request_id=request;
        m.trace=(unsigned)u64(header+16,8);
        m.alloc_fail=(unsigned)u64(header+32,8);
        m.write_fail=(unsigned)(u64(header+32,8)>>32);
        m.clock=100;
        m.descriptor=malloc(nd);
        if (!m.descriptor || bytes(m.descriptor,nd)) return 2;
        m.descriptor_size=nd;
        if (nd>=304) {
            m.nc=(unsigned)u64(m.descriptor+292,4);
            m.nr=(unsigned)u64(m.descriptor+296,4);
            m.np=(unsigned)u64(m.descriptor+300,4);
        }
        char path[4096];
        int len=snprintf(path,sizeof path,"%s/%u.bin",argv[1],request++);
        if (len<0 || (size_t)len>=sizeof path) return 2;
        m.file=fopen(path,"wb");
        if (!m.file) return 2;
        active_mock=&m;
        memset(counts,0,sizeof counts);
        printf("{\"trace\":[");
        pgwt_cp_config cfg={{&m,allocate,release},m.descriptor,nd,(size_t)u64(header+24,8),
            {&m,sampled,operated,inventoried,written,drained,synced}};
        int rc=pgwt_cp_writer_open(&cfg,&m.writer);
        int last=rc;
        if (!rc) {
            for (unsigned i=0;i<m.nr;++i) {
                const unsigned char *ring=m.descriptor+304+86*m.nc+32*i;
                unsigned cpu=(unsigned)u64(ring+4,4);
                m.positions[cpu]=m.producers[cpu]=u64(ring+16,8);
            }
        }
        for (size_t i=0;i<actions;++i) {
            unsigned char ah[8];
            if (bytes(ah,8)) return 2;
            unsigned code=(unsigned)u64(ah,4);
            size_t n=(size_t)u64(ah+4,4);
            if (n>67108864) return 2;
            unsigned char *p=malloc(n+1);
            if (!p || bytes(p,n)) return 2;
            if (code==1 && m.writer) last=pgwt_cp_writer_data(m.writer,p,n/64);
            else if (code==2 && m.writer) last=pgwt_cp_writer_attempt(m.writer);
            else if (code==3 && m.writer) last=pgwt_cp_writer_finish(m.writer);
            else if (code==4 && n==48 && m.override_count<512) {
                override *o=&m.overrides[m.override_count++];
                *o=(override){(unsigned)u64(p,8),(unsigned)u64(p+8,8),(unsigned)u64(p+16,8),
                    (unsigned)u64(p+24,8),(unsigned)u64(p+40,8),u64(p+32,8)};
            } else if (code==5) m.override_count=0;
            else if (code==6 && n==16) {
                m.fail_operation=(unsigned)u64(p,8);
                m.fail_nth=(unsigned)u64(p+8,8);
            } else if (code==7 && n==8) m.inventory=(unsigned)u64(p,8);
            else if (code==8 && n==8) m.write_cap=(unsigned)u64(p,8);
            else if (code==9 && n==8) m.write_fail=(unsigned)u64(p,8);
            else if (code==10) {
                free(m.pending);
                m.pending=p;
                m.pending_size=n;
                p=NULL;
            } else if (code==11 && n==8) m.drain_failure=(unsigned)u64(p,8);
            else if (code==12 && n==8) m.busy=(unsigned)u64(p,8);
            else if (code==13) {
                free(m.during_sync);
                m.during_sync=p;
                m.sync_size=n;
                p=NULL;
            } else if (code==14 && n==72 && m.writer) {
                size_t total=(size_t)u64(p,8), batch=4096;
                unsigned char *data=malloc(batch*64);
                if (!data) return 2;
                for (size_t j=0;j<batch;++j) memcpy(data+64*j,p+8,64);
                for (size_t j=0;j<total && !last;j+=batch) {
                    size_t take=total-j<batch ? total-j:batch;
                    last=pgwt_cp_writer_data(m.writer,data,take);
                }
                free(data);
            }
            if (code==15 && n==16 && u64(p,8)<m.nc) {
                m.descriptor[304+86*u64(p,8)+4]=(unsigned char)u64(p+8,8);
                event(&m,"hotplug",u64(p,8),u64(p+8,8),0);
            }
            if (code==10 || code==17) {
                const unsigned char *records=code==10 ? m.pending:p;
                (void)records;
                for (size_t j=0;j<n/64;++j) {
                    unsigned cpu=(unsigned)u64(m.descriptor+304+86*m.nc+32*(j%m.nr)+4,4);
                    m.producers[cpu]+=72;
                    if (code==10) m.positions[cpu]+=72;
                }
                if (code==17) {
                    free(m.reserved);
                    m.reserved=p;
                    m.reserved_size=n;
                    p=NULL;
                }
            }
            if (code==16 && n==8) {
                m.inventory=2;
                event(&m,"identity.change",u64(p,8),2,0);
            }
            event(&m,"action.end",code,i,last);
            free(p);
        }
        pgwt_cp_writer_close(m.writer);
        int close_rc=fclose(m.file);
        printf("],\"request\":%u,\"open\":%d,\"exec\":%d,\"file\":\"%s\",\"used\":%zu,\"peak\":%zu,\"allocations\":%zu,\"receipts\":%u,\"syncs\":%u,\"write_calls\":%u,\"short_writes\":%u,\"bytes\":%" PRIu64 ",\"close\":%d,\"counters\":[%" PRIu64 ",%" PRIu64 ",%" PRIu64 "]}\n",
            m.request_id,rc,last,path,m.used,m.peak,m.allocation_calls,m.receipts,m.syncs,m.write_calls,m.short_writes,m.bytes,close_rc,counts[0],counts[1],counts[2]);
        fflush(stdout);
        free(m.pending);
        free(m.reserved);
        free(m.during_sync);
        free(m.descriptor);
    }
}
