#ifndef PGWT_PURE_SORT_H
#define PGWT_PURE_SORT_H
#include <stddef.h>
#include <stdbool.h>

typedef struct pgwt_sort pgwt_sort;
typedef struct {
    void *ctx;
    int (*alloc)(void *, size_t, void **);
    void (*release)(void *, void *, size_t);
} pgwt_sort_memory;
typedef struct {
    size_t width, buffer_bytes;
    unsigned fan_in;
    const char *scratch_dir;
    pgwt_sort_memory memory;
    int (*compare)(const void *, const void *, void *);
    void *compare_ctx;
} pgwt_sort_config;

/* 0 success; -1 LIMIT, -2 OOM, -3 IO, -4 ARGUMENT/OVERFLOW,
 * -5 CANCELLED (propagated from the accountant). Any failure poisons an
 * existing handle: only close is allowed. No output is committed on failure.
 * Accountants charge requested capacity plus their own alignment/overhead
 * before allocating. A refused open always leaves *out NULL.
 * Comparator receives byte-aligned payloads and must not retain pointers.
 * Config and scratch_dir are copied; comparator/context/accountant are borrowed.
 * Callers normally use buffer_bytes=8388608 and fan_in=16. */
int pgwt_sort_open(const pgwt_sort_config *, pgwt_sort **);
int pgwt_sort_push(pgwt_sort *, const void *record);
int pgwt_sort_finish(pgwt_sort *);
int pgwt_sort_rewind(pgwt_sort *);
int pgwt_sort_next(pgwt_sort *, void *record, bool *eof);
int pgwt_sort_close(pgwt_sort *);
#endif
