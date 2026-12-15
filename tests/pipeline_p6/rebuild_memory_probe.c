/* Built with the same product-only allocation interposition as core objects.
 * Every family has its own gate-sensitivity cell. */
#define _POSIX_C_SOURCE 200809L
#include "rebuild_memory_product.h"
void p6_libc_probe(unsigned kind)
{
    void *p=NULL;
    switch (kind) {
    case 0: p=malloc(8);break;
    case 1: p=calloc(1,8);break;
    case 2: p=realloc(NULL,8);break;
    case 3: if (posix_memalign(&p,sizeof(void *),8)) abort();break;
    default: abort();
    }
    if (!p) abort();
    free(p);
}
