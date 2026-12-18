#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#endif
#define _POSIX_C_SOURCE 200809L
#include "rebuild_memory_runtime.h"
#include "rebuild_memory_hooks.h"
#include "pure_sort.h"
#include <stdlib.h>
#include <string.h>

#define ASSERT(ok, name) do { if (!(ok)) { \
    fprintf(stderr,"ASSERT %s\n",name);return 1; } } while (0)

#ifdef P6_RUNTIME_UNIT
/* Inspect initialized slots before a revived defect can reach strcmp(NULL).
 * Scratch-only runtime variants are selected by the standalone Python runner. */
#ifndef P6_RUNTIME_SOURCE
#define P6_RUNTIME_SOURCE "rebuild_memory_runtime.c"
#endif
#include P6_RUNTIME_SOURCE
static unsigned live_handles(void)
{
    unsigned n=0;
    for (unsigned i=0;i<EXTERNAL_SORTS;++i) n+=external[i].handle!=NULL;
    return n;
}
int main(int argc,char **argv)
{
    p6_account a={0,0,1048576};
    unsigned handles[40]={0};
    if (argc==2 && !strcmp(argv[1],"overflow")) {
        for (unsigned i=0;i<=EXTERNAL_SORTS;++i) p6_memory_sort_event(0,&handles[i],0,8);
        return 1;
    }
    ASSERT(argc==2,"unit_arguments");
    p6_memory_begin(&a);
    if (!strcmp(argv[1],"slots")) {
        for (unsigned i=0;i<40;++i) {
            ASSERT(free_external_slot()!=NULL,"free_slot_reuse");
            p6_memory_sort_event(0,&handles[i],0,8);
            ASSERT(live_handles()==1,"free_slot_reuse");
            p6_memory_sort_event(3,&handles[i],1,8);
        }
        for (unsigned i=0;i<40;++i) {
            p6_memory_sort_event(0,&handles[0],0,8);
            p6_memory_sort_event(1,&handles[0],1,8);
            for (unsigned j=0;j<EXTERNAL_SORTS;++j) if (external[j].handle==&handles[0])
                ASSERT(external[j].runs==1,"repeated_address_retirement");
            p6_memory_sort_event(3,&handles[0],1,8);
            ASSERT(live_handles()==0,"repeated_address_retirement");
        }
    } else if (!strcmp(argv[1],"retire")) {
        for (unsigned i=0;i<40;++i) {
            void *object=NULL;
            ASSERT(!p6_memory_alloc(&a,8,&object),"retire_allocate");
            p6_memory_sort_event(0,object,0,8);
            p6_memory_release(&a,object,8);
            ASSERT(live_handles()==0,"unfinished_close_retirement");
        }
    } else if (!strcmp(argv[1],"inventory")) {
        p6_memory_sort("resident.first",2,8,1,0);
        p6_memory_sort_event(0,&handles[0],0,8);
        p6_memory_sort_event(3,&handles[0],1,8);
        ASSERT(sort_count==1 && sorts[0].name && !strcmp(sorts[0].name,"resident.first"),
               "interleaved_exact_inventory");
        p6_memory_sort("resident.last",3,8,1,0);
        ASSERT(sort_count==2 && sorts[1].calls==1,"interleaved_exact_inventory");
        ASSERT(!p6_memory_end("first",100000,7,0),"inventory_end");
        p6_memory_begin(&a);
        ASSERT(sort_count==0,"consecutive_rebuild_inventory");
        p6_memory_sort_event(0,&handles[0],0,8);
        p6_memory_sort_event(3,&handles[0],1,8);
        ASSERT(sort_count==0,"consecutive_rebuild_inventory");
    } else return 1;
    ASSERT(!p6_memory_end(argv[1],1000000,7,0),"unit_end");
    ASSERT(!a.used,"unit_cleanup");
    puts("UNIT_GREEN");
    return 0;
}
#else
/* Defined only by the additional product TU supplied to build(). The driver
 * cannot link if that TU is silently omitted. */
extern int p6_added_product(unsigned, const char *);
static int compare(const void *a,const void *b,void *ctx)
{
    uint64_t x,y;(void)ctx;memcpy(&x,a,8);memcpy(&y,b,8);
    return (x>y)-(x<y);
}
static int sort_once(p6_account *a,const char *scratch,unsigned mode)
{
    pgwt_sort_config c={8,4096,2,scratch,{a,p6_memory_alloc,p6_memory_release},compare,NULL};
    pgwt_sort *s=NULL;
    ASSERT(!pgwt_sort_open(&c,&s),"real_sort_open");
    if (mode==1) {
        ASSERT(pgwt_sort_push(s,NULL)==-4,"failed_sort_reached");
    } else if (mode==2) {
        for (uint64_t i=4096;i;--i) ASSERT(!pgwt_sort_push(s,&i),"real_sort_push");
        /* Finish in a nested phase: ownership must remain the opening phase. */
        p6_memory_phase("sort_finish",0,1);
        ASSERT(!pgwt_sort_finish(s),"real_sort_finish");
        p6_memory_phase("sort_finish",0,0);
        for (uint64_t i=1;i<=4096;++i) {
            uint64_t value=0;bool eof=false;
            ASSERT(!pgwt_sort_next(s,&value,&eof) && !eof && value==i,"real_sort_order");
        }
    }
    ASSERT(!pgwt_sort_close(s),"real_sort_close");
    return 0;
}
int main(int argc,char **argv)
{
    ASSERT(argc==3,"integration_arguments");
    ASSERT(P6_U1R_REQUIRED_FLAG==73,"build_extra_flags");
    unsigned allocation=(unsigned)strtoul(argv[1],NULL,10);
    p6_account a={0,0,1048576};
    ASSERT(!sort_once(&a,argv[2],2),"normalizer_before");
    for (unsigned rebuild=0;rebuild<2;++rebuild) {
        p6_memory_begin(&a);
        p6_memory_phase("external_test",9,1);
        for (unsigned i=0;i<20;++i) {
            ASSERT(!sort_once(&a,argv[2],0),"unfinished_sort_close");
            ASSERT(!sort_once(&a,argv[2],1),"failed_sort_close");
        }
        p6_memory_sort("resident.first",2,8,1,0);
        ASSERT(!sort_once(&a,argv[2],2),"real_external_rebuild");
        p6_memory_sort("resident.last",3,8,1,0);
        ASSERT(p6_added_product(allocation,argv[2])==73,"added_product_symbol");
        p6_memory_phase("external_test",9,0);
        ASSERT(!p6_memory_end("external",rebuild ? 1000000:100000,7,0),"real_rebuild_end");
        ASSERT(!sort_once(&a,argv[2],2),"normalizer_between");
    }
    ASSERT(!a.used && !p6_disk_current() && !p6_disk_verify(argv[2]),"integration_cleanup");
    puts("MEMORY_DONE execution=0 residual_charged=0 residual_scratch=0");
    return 0;
}
#endif
