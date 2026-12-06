/* Test-only output adapter. The reader owns no JSON buffer; this caller
 * stages a complete response under the same accountant before publication. */
#include "pure_checkpoint.h"
#include <inttypes.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    size_t limit,used,peak,requested,refused_used,calls,fail_at;
    int fail_code;
    bool bad_release;
    void *pointers[128];size_t sizes[128];
} accountant;
static int allocate(void *ctx, size_t size, void **out)
{
    accountant *a=ctx;*out=NULL;
    if (size>SIZE_MAX-sizeof(max_align_t)) return -4;
    size_t charge=size+sizeof(max_align_t);a->requested=charge;
    size_t call=a->calls++;
    if (a->used>a->limit || charge>a->limit-a->used || call==a->fail_at) {
        a->refused_used=a->used;return call==a->fail_at ? a->fail_code : -1;
    }
    void *p=malloc(size);if (!p) return -2;
    for (unsigned i=0;i<128;++i) if (!a->pointers[i]) {
        a->pointers[i]=p;a->sizes[i]=size;a->used+=charge;
        if (a->used>a->peak) a->peak=a->used;
        *out=p;return 0;
    }
    free(p);return -2;
}
static void release(void *ctx, void *p, size_t size)
{
    accountant *a=ctx;
    for (unsigned i=0;i<128;++i) if (a->pointers[i]==p && p) {
        if (a->sizes[i]!=size) a->bad_release=true;
        a->used-=a->sizes[i]+sizeof(max_align_t);a->pointers[i]=NULL;free(p);return;
    }
    a->bad_release=true;free(p);
}
typedef struct {
    pgwt_normalize_memory memory;
    char *text;
    size_t size,capacity;
    char format[512];
    bool identity,ordinals,offsets;
    uint64_t origin_base,offset_base;
} adapter;
static int output_write(void *ctx,const unsigned char *p,size_t n)
{
    adapter *a=ctx;
    if (n>SIZE_MAX-a->size-1) return -4;
    size_t need=a->size+n+1;
    if (need>a->capacity) {
        size_t cap=a->capacity ? a->capacity:256;
        while (cap<need) { if (cap>SIZE_MAX/2) return -4;cap*=2; }
        void *block=NULL;int rc=a->memory.alloc(a->memory.ctx,cap,&block);if (rc) return rc;
        if (a->size) memcpy(block,a->text,a->size);
        if (a->text) a->memory.release(a->memory.ctx,a->text,a->capacity);
        a->text=block;a->capacity=cap;
    }
    memcpy(a->text+a->size,p,n);a->size+=n;a->text[a->size]=0;return 0;
}

static void output_free(adapter *a) { if (a->text) a->memory.release(a->memory.ctx,a->text,a->capacity);a->text=NULL;a->size=a->capacity=0; }
