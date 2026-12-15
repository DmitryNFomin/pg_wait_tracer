/* Include before product source, after its feature macros. Only direct calls
 * from these translation units are interposed. Accountant/driver allocations
 * and libc's internal FILE allocations are outside this counter. */
#include <stdio.h>
#include <stdlib.h>
#include <sys/types.h>
#include <unistd.h>
void *p6_product_malloc(size_t);
void *p6_product_calloc(size_t, size_t);
void *p6_product_realloc(void *, size_t);
int p6_product_posix_memalign(void **, size_t, size_t);
int p6_disk_mkstemp(char *);
size_t p6_disk_fwrite(const void *, size_t, size_t, FILE *);
int p6_disk_remove(const char *);
#define malloc p6_product_malloc
#define calloc p6_product_calloc
#define realloc p6_product_realloc
#define posix_memalign p6_product_posix_memalign
#define mkstemp p6_disk_mkstemp
#define fwrite p6_disk_fwrite
#define remove p6_disk_remove
