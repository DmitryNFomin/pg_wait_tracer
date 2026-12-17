#ifndef P6_REBUILD_MEMORY_RUNTIME_H
#define P6_REBUILD_MEMORY_RUNTIME_H
#include "pure_waits.h"
#include <stdio.h>
#include <sys/types.h>

typedef struct { uint64_t used, peak, limit; } p6_account;
int p6_memory_alloc(void *, size_t, void **);
void p6_memory_release(void *, void *, size_t);
/* One active rebuild; begin assigns a process-local nonzero identity. Sort
 * events capture that identity and the opening phase (zero owner outside a
 * rebuild). Release retires an unfinished sorter whose charged object is p. */
void p6_memory_begin(p6_account *);
int p6_memory_end(const char *, uint64_t, unsigned, int);
void p6_memory_sort_report(const char *, size_t, unsigned);
uint64_t p6_disk_current(void);
int p6_disk_verify(const char *);
void p6_libc_probe(unsigned);
#endif
