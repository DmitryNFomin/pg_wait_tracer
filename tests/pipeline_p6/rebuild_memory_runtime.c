#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#endif
#define _POSIX_C_SOURCE 200809L
#include "rebuild_memory_runtime.h"
#include "rebuild_memory_hooks.h"
#include <dirent.h>
#include <errno.h>
#include <inttypes.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

/* Bounded observation metadata, owned by the test. Nothing scales with input n.
 * Overflow or an unmatched event invalidates the measurement, never truncates. */
#define PHASES 128u
#define SORTS 512u
#define EXTERNAL_SORTS 16u
#define FILES 128u
#define PATH_BYTES 4096u
static void check(bool ok)
{ if (!ok) { fputs("MEMORY_SEAM_ERROR\n", stderr);abort(); } }
typedef struct {
    const char *name;
    unsigned detail;
    uint64_t entry, peak, largest;
} phase;
typedef struct {
    const char *name;
    unsigned phase_id, passes;
    size_t width;
    uint64_t records, runs, calls;
} sort_sample;
typedef struct {
    const void *handle;
    uint64_t id, rebuild_id, runs;
    unsigned phase_id, passes;
    size_t width;
} external_sort;
static phase phases[PHASES];
static unsigned phase_count, stack[PHASES], depth;
static sort_sample sorts[SORTS];
static unsigned sort_count;
static external_sort external[EXTERNAL_SORTS];
static uint64_t external_id, rebuild_id;
static uint64_t external_started, external_completed, external_retired;
static p6_account *active;
static uint64_t libc_calls[4], disk_used, disk_peak, disk_entry;
static bool seam_bad;

static external_sort *free_external_slot(void)
{
    for (unsigned i=0;i<EXTERNAL_SORTS;++i) if (!external[i].handle) return &external[i];
    return NULL;
}

typedef struct { char path[PATH_BYTES];int fd;uint64_t size;bool live; } disk_file;
static disk_file files[FILES];
static disk_file *file_fd(int fd)
{
    for (unsigned i=0;i<FILES;++i) if (files[i].live && files[i].fd==fd) return &files[i];
    check(false);return NULL;
}
static void disk_size(disk_file *f, uint64_t size)
{
    check(disk_used>=f->size);
    disk_used-=f->size;f->size=size;disk_used+=size;
    if (active && disk_used>disk_peak) disk_peak=disk_used;
}
int p6_disk_mkstemp(char *path)
{
    int fd=mkstemp(path);
    if (fd<0) return fd;
    /* A closed descriptor can be reused while its old path is still live. */
    for (unsigned i=0;i<FILES;++i) if (files[i].live && files[i].fd==fd) files[i].fd=-1;
    for (unsigned i=0;i<FILES;++i) if (!files[i].live) {
        check(strlen(path)<PATH_BYTES);
        strcpy(files[i].path,path);files[i].fd=fd;files[i].size=0;files[i].live=true;
        return fd;
    }
    check(false);return -1;
}
static int disk_unlink(const char *path)
{
    int rc=unlink(path);
    if (!rc) {
        bool found=false;
        for (unsigned i=0;i<FILES;++i) if (files[i].live && !strcmp(path,files[i].path)) {
            disk_size(&files[i],0);files[i].live=false;found=true;break;
        }
        check(found);
    }
    return rc;
}
int p6_disk_remove(const char *path) { return disk_unlink(path); }
size_t p6_disk_fwrite(const void *p,size_t size,size_t n,FILE *f)
{
    size_t rc=fwrite(p,size,n,f);
    if (rc && size) {
        /* Life reopens existing files under a fresh descriptor. Match the
         * descriptor's inode to the bounded live-path registry. */
        int fd=fileno(f);struct stat st;
        check(!fstat(fd,&st));
        disk_file *found=NULL;
        for (unsigned i=0;i<FILES;++i) if (files[i].live) {
            struct stat path_st;
            if (!stat(files[i].path,&path_st) && path_st.st_ino==st.st_ino && path_st.st_dev==st.st_dev) {
                found=&files[i];break;
            }
        }
        check(found!=NULL);
        uint64_t end=(uint64_t)ftello(f);
        if (end>found->size) disk_size(found,end);
    }
    return rc;
}
uint64_t p6_disk_current(void) { return disk_used; }
int p6_disk_verify(const char *path)
{
    DIR *d=opendir(path);if (!d) return -3;
    uint64_t total=0;struct dirent *entry;int rc=0;
    while ((entry=readdir(d))!=NULL) {
        if (!strcmp(entry->d_name,".") || !strcmp(entry->d_name,"..")) continue;
        char name[PATH_BYTES];struct stat st;
        int n=snprintf(name,sizeof(name),"%s/%s",path,entry->d_name);
        if (n<0 || (size_t)n>=sizeof(name) || stat(name,&st) || !S_ISREG(st.st_mode)) { rc=-3;break; }
        total+=(uint64_t)st.st_size;
    }
    if (closedir(d)) rc=-3;
    if (total!=disk_used) rc=-4;
    return rc;
}

/* Existing normalizer/sorter syscall seams. Exact live logical file lengths
 * are updated at every successful write/truncate/unlink, including between
 * phase boundaries. This excludes filesystem block rounding and OS cache. */
int pgwt_normalize_test_mkstemp(char *p) { return p6_disk_mkstemp(p); }
ssize_t pgwt_normalize_test_pread(int fd,void *p,size_t n,off_t o) { return pread(fd,p,n,o); }
ssize_t pgwt_normalize_test_pwrite(int fd,const void *p,size_t n,off_t o)
{
    ssize_t rc=pwrite(fd,p,n,o);
    if (rc>0) { disk_file *f=file_fd(fd);uint64_t end=(uint64_t)o+(uint64_t)rc;
        if (end>f->size) disk_size(f,end); }
    return rc;
}
int pgwt_normalize_test_close(int fd) { return close(fd); }
int pgwt_normalize_test_unlink(const char *p) { return disk_unlink(p); }
int pgwt_normalize_test_truncate(int fd,off_t n)
{ int rc=ftruncate(fd,n);if (!rc) disk_size(file_fd(fd),(uint64_t)n);return rc; }
void pgwt_normalize_test_visit(void) { }
void pgwt_normalize_test_compare(void) { }
void pgwt_normalize_test_sorted(void) { }
void pgwt_normalize_test_phase(unsigned p) { (void)p; }
int pgwt_sort_test_mkstemp(char *p) { return p6_disk_mkstemp(p); }
ssize_t pgwt_sort_test_read(int fd,void *p,size_t n) { return read(fd,p,n); }
ssize_t pgwt_sort_test_write(int fd,const void *p,size_t n)
{
    ssize_t rc=write(fd,p,n);
    if (rc>0) { off_t end=lseek(fd,0,SEEK_CUR);check(end>=0);disk_file *f=file_fd(fd);
        if ((uint64_t)end>f->size) disk_size(f,(uint64_t)end); }
    return rc;
}
int pgwt_sort_test_close(int fd) { return close(fd); }
int pgwt_sort_test_unlink(const char *p) { return disk_unlink(p); }
off_t pgwt_sort_test_seek(int fd,off_t o,int w) { return lseek(fd,o,w); }

void *p6_product_malloc(size_t n) { if (active) ++libc_calls[0];return malloc(n); }
void *p6_product_calloc(size_t n,size_t w) { if (active) ++libc_calls[1];return calloc(n,w); }
void *p6_product_realloc(void *p,size_t n) { if (active) ++libc_calls[2];return realloc(p,n); }
int p6_product_posix_memalign(void **p,size_t a,size_t n)
{ if (active) ++libc_calls[3];return posix_memalign(p,a,n); }

int p6_memory_alloc(void *ctx,size_t n,void **out)
{
    p6_account *a=ctx;*out=NULL;
    if (active) {
        check(a==active);
        for (unsigned i=0;i<depth;++i) if (n>phases[stack[i]].largest) phases[stack[i]].largest=n;
    }
    if (n>a->limit-a->used) return -1;
    void *p=malloc(n ? n:1);if (!p) return -2;
    a->used+=n;if (a->used>a->peak) a->peak=a->used;
    if (active) for (unsigned i=0;i<depth;++i)
        if (a->used>phases[stack[i]].peak) phases[stack[i]].peak=a->used;
    *out=p;return 0;
}
void p6_memory_release(void *ctx,void *p,size_t n)
{
    p6_account *a=ctx;
    if (p) {
        /* Close has no marker. The sorter itself is the charged object. */
        for (unsigned i=0;i<EXTERNAL_SORTS;++i) if (external[i].handle==p) {
            external_sort *s=&external[i];
            printf("EXTERNAL_SORT_RETIRED {\"id\":%" PRIu64 ",\"rebuild_id\":%" PRIu64
                   ",\"phase_id\":%u}\n",s->id,s->rebuild_id,s->phase_id);
            if (active && s->rebuild_id==rebuild_id) ++external_retired;
            memset(s,0,sizeof(*s));
        }
        check(a->used>=n);a->used-=n;free(p);
    }
}
void p6_memory_phase(const char *name,unsigned detail,int begin)
{
    if (!active) return;
    if (begin) {
        check(phase_count<PHASES && depth<PHASES);
        phases[phase_count]=(phase){name,detail,active->used,active->used,0};
        stack[depth++]=phase_count++;
    } else {
        if (!depth || strcmp(phases[stack[depth-1]].name,name) || phases[stack[depth-1]].detail!=detail) {
            seam_bad=true;return;
        }
        --depth;
    }
}
void p6_memory_begin(p6_account *a)
{
    check(active==NULL);active=a;phase_count=depth=sort_count=0;seam_bad=false;
    check(rebuild_id<UINT64_MAX);++rebuild_id;
    external_started=external_completed=external_retired=0;
    memset(libc_calls,0,sizeof(libc_calls));disk_entry=disk_peak=disk_used;
    p6_memory_phase("rebuild",0,1);
}
void p6_memory_sort(const char *name,uint64_t count,size_t width,uint64_t runs,unsigned passes)
{
    if (!active) return;
    unsigned phase_id=depth ? stack[depth-1]:0;
    /* Identical tiny source-list sorts may repeat n times. Preserve their
     * invocation count; aggregate only identical phase/name/length cells. */
    for (unsigned i=0;i<sort_count;++i) {
        sort_sample *s=&sorts[i];
        if (s->phase_id==phase_id && !strcmp(s->name,name) && s->records==count && s->width==width &&
            s->runs==runs && s->passes==passes) { ++s->calls;return; }
    }
    check(sort_count<SORTS);
    sorts[sort_count++]=(sort_sample){name,phase_id,passes,width,count,runs,1};
}
void p6_memory_sort_event(unsigned event,const void *handle,uint64_t count,size_t width)
{
    external_sort *s=NULL;
    check(handle!=NULL);
    for (unsigned i=0;i<EXTERNAL_SORTS;++i) if (external[i].handle==handle) s=&external[i];
    if (!event) {
        check(s==NULL);
        s=free_external_slot();
        check(s!=NULL && external_id<UINT64_MAX);
        *s=(external_sort){handle,++external_id,active ? rebuild_id:0,0,depth ? stack[depth-1]:0,0,width};
        if (active) ++external_started;
        printf("EXTERNAL_SORT_BEGIN {\"id\":%" PRIu64 ",\"rebuild_id\":%" PRIu64
               ",\"phase_id\":%u,\"width\":%zu}\n",s->id,s->rebuild_id,s->phase_id,width);
        return;
    }
    check(s!=NULL && s->width==width);
    if (event==1) ++s->runs;
    else if (event==2) ++s->passes;
    else if (event==3) {
        printf("EXTERNAL_SORT {\"id\":%" PRIu64 ",\"rebuild_id\":%" PRIu64 ",\"phase_id\":%u,"
               "\"records\":%" PRIu64 ",\"width\":%zu,\"runs\":%" PRIu64
               ",\"passes\":%u}\n",s->id,s->rebuild_id,s->phase_id,count,width,s->runs ? s->runs:(count ? 1:0),s->passes);
        if (active && s->rebuild_id==rebuild_id) ++external_completed;
        memset(s,0,sizeof(*s));
    } else check(false);
}
void p6_memory_sort_report(const char *label,size_t buffer,unsigned fan_in)
{
    printf("SORT_CONFIG label=%s buffer_bytes=%zu fan_in=%u scope=normalizer_before_rebuild\n",label,buffer,fan_in);
}
int p6_memory_end(const char *label,uint64_t records,unsigned pid,int execution)
{
    check(active!=NULL);
    p6_memory_phase("rebuild",0,0);
    bool valid=!seam_bad && depth==0 && !execution;
    for (unsigned i=0;i<EXTERNAL_SORTS;++i)
        if (external[i].handle && external[i].rebuild_id==rebuild_id) valid=false;
    phase total=phases[0];uint64_t return_used=active->used;active=NULL;
    printf("REBUILD_MEMORY {\"rebuild_id\":%" PRIu64 ",\"external_started\":%" PRIu64 ",\"external_completed\":%" PRIu64 ","
           "\"external_retired\":%" PRIu64 ",\"label\":\"%s\",\"records\":%" PRIu64 ",\"pid\":%u,\"execution\":%d,"
           "\"valid\":%s,\"entry\":%" PRIu64 ",\"return_used\":%" PRIu64 ",\"peak_delta\":%" PRIu64 ",\"largest_request\":%" PRIu64
           ",\"libc\":[%" PRIu64 ",%" PRIu64 ",%" PRIu64 ",%" PRIu64 "],\"scratch_entry\":%" PRIu64
           ",\"scratch_peak\":%" PRIu64 ",\"scratch_delta\":%" PRIu64 "}\n",
           rebuild_id,external_started,external_completed,external_retired,label,records,pid,execution,
           valid ? "true":"false",total.entry,return_used,total.peak-total.entry,total.largest,
           libc_calls[0],libc_calls[1],libc_calls[2],libc_calls[3],disk_entry,disk_peak,disk_peak-disk_entry);
    for (unsigned i=1;i<phase_count;++i) {
        phase *p=&phases[i];
        printf("REBUILD_PHASE {\"rebuild_id\":%" PRIu64 ",\"id\":%u,\"phase\":\"%s\",\"detail\":%u,\"entry\":%" PRIu64
               ",\"peak_delta\":%" PRIu64 ",\"peak_above_rebuild_entry\":%" PRIu64 ",\"largest_request\":%" PRIu64 "}\n",
               rebuild_id,i,p->name,p->detail,p->entry,p->peak-p->entry,p->peak>total.entry ? p->peak-total.entry:0,p->largest);
    }
    for (unsigned i=0;i<sort_count;++i) {
        sort_sample *s=&sorts[i];
        printf("REBUILD_SORT {\"rebuild_id\":%" PRIu64 ",\"name\":\"%s\",\"phase_id\":%u,\"records\":%" PRIu64
               ",\"width\":%zu,\"runs\":%" PRIu64 ",\"passes\":%u,\"calls\":%" PRIu64 "}\n",
               rebuild_id,s->name,s->phase_id,s->records,s->width,s->runs,s->passes,s->calls);
    }
    return valid ? 0:2;
}
