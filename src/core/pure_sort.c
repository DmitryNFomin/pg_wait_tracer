#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#endif
#define _POSIX_C_SOURCE 200809L
#include "pure_sort.h"
#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <sys/types.h>
#include <unistd.h>

#ifndef PGWT_REBUILD_SORT_EVENT
#define PGWT_REBUILD_SORT_EVENT(event, sorter, count, width) ((void)0)
#endif
/* No stdio, qsort, mappings or per-run allocations. A tape is a disk manifest:
 * [uint64 count, count * (uint64 ordinal, width payload bytes)] repeated.
 * Two tapes alternate; at most fan_in cursors/heads are resident. Host-endian
 * private scratch is never persisted as a public interface.
 * All dynamic capacity is charged through memory. The control allocation also
 * reserves 2048 bytes for block positions and scalar stack workspace (no
 * recursion). Block positions consume 1024 of the former stack reservation,
 * keeping the total open-time charge identical to the unbuffered sorter.
 * OS file cache, caller-owned input and accountant metadata belong to callers.
 * File operations use POSIX descriptors; the algorithm uses portable C11. */
#define STACK_CHARGE 1024u
#define NAME_EXTRA 32u
/* Large sequential requests, capped by both POSIX ssize_t and a bounded I/O
 * size. This also handles implementations whose SSIZE_MAX is only 32767. */
#define IO_CHUNK (SSIZE_MAX < 1048576 ? (size_t)SSIZE_MAX : (size_t)1048576)
#ifdef PGWT_SORT_TEST
extern int pgwt_sort_test_mkstemp(char *);
extern ssize_t pgwt_sort_test_read(int, void *, size_t);
extern ssize_t pgwt_sort_test_write(int, const void *, size_t);
extern int pgwt_sort_test_close(int);
extern int pgwt_sort_test_unlink(const char *);
extern off_t pgwt_sort_test_seek(int, off_t, int);
#define sort_mkstemp pgwt_sort_test_mkstemp
#define sort_read pgwt_sort_test_read
#define sort_write pgwt_sort_test_write
#define sort_close pgwt_sort_test_close
#define sort_unlink pgwt_sort_test_unlink
#define sort_seek pgwt_sort_test_seek
#else
#define sort_mkstemp mkstemp
#define sort_read read
#define sort_write write
#define sort_close close
#define sort_unlink unlink
#define sort_seek lseek
#endif

/* Optional historical-build diagnostics. Standalone callers have no scope.
 * Kept in this unit so isolated P1/P4/P6 builds need no extra dependency. */
typedef void (*pgwt_build_disk_report)(void *,const char *,int);
static _Thread_local void *build_disk_owner;
static _Thread_local pgwt_build_disk_report build_disk_reporter;
void pgwt_sort_build_disk_scope(void *owner,pgwt_build_disk_report report,
                           void **previous_owner,pgwt_build_disk_report *previous_report)
{
    *previous_owner=build_disk_owner;*previous_report=build_disk_reporter;
    build_disk_owner=owner;build_disk_reporter=report;
}
static int build_disk_error(const char *operation,int error)
{
    if (build_disk_reporter) build_disk_reporter(build_disk_owner,operation,error);
    return -3;
}

typedef struct {
    uint64_t offset, remaining;
    size_t position, loaded;
} sort_cursor;
struct pgwt_sort {
    pgwt_sort_config config;
    size_t charge, stride, capacity, count, position, path_bytes;
    uint64_t ordinal, runs, output_count, output_position;
    int fd[2], current;
    bool owned[2], failed, finished;
    char *directory, *path[2];
    unsigned char *buffer, *heads, *temporary;
    sort_cursor cursor[64];
};

static bool add_size(size_t a, size_t b, size_t *out)
{
    if (b > SIZE_MAX-a) return false;
    *out = a+b;
    return true;
}
static bool multiply_size(size_t a, size_t b, size_t *out)
{
    if (a && b > SIZE_MAX/a) return false;
    *out = a*b;
    return true;
}
static int fail(pgwt_sort *s, int rc)
{
    if (s) s->failed = true;
    return rc;
}
static uint64_t ordinal_of(const unsigned char *p)
{
    uint64_t value;
    memcpy(&value, p, sizeof(value));
    return value;
}
static int order(pgwt_sort *s, const unsigned char *a, const unsigned char *b)
{
    int cmp = s->config.compare(a+8, b+8, s->config.compare_ctx);
    if (cmp) return cmp > 0 ? 1 : -1; /* comparator sign */
    uint64_t x = ordinal_of(a), y = ordinal_of(b);
    return (x > y) - (x < y); /* stable ordinal */
}
static void exchange(pgwt_sort *s, size_t a, size_t b)
{
    unsigned char *x = s->buffer+a*s->stride, *y = s->buffer+b*s->stride;
    memcpy(s->temporary, x, s->stride);
    memcpy(x, y, s->stride);
    memcpy(y, s->temporary, s->stride);
}
static void sift(pgwt_sort *s, size_t root, size_t count)
{
    while (root < count/2) {
        size_t child = root*2+1;
        if (child+1 < count && order(s, s->buffer+child*s->stride,
                                      s->buffer+(child+1)*s->stride) < 0) ++child;
        if (order(s, s->buffer+root*s->stride, s->buffer+child*s->stride) >= 0) break;
        exchange(s, root, child);
        root = child;
    }
}
static void sort_buffer(pgwt_sort *s)
{
    for (size_t i = s->count/2; i > 0; --i) sift(s, i-1, s->count);
    for (size_t i = s->count; i > 1; --i) {
        exchange(s, 0, i-1);
        sift(s, 0, i-1);
    }
}
static int write_full(int fd, const void *data, size_t length)
{
    const unsigned char *p = data;
    size_t done = 0;
    while (done < length) {
        size_t chunk = length-done > IO_CHUNK ? IO_CHUNK : length-done;
        ssize_t n = sort_write(fd, p+done, chunk);
        if (n < 0) { if (errno == EINTR) continue; return build_disk_error("P1.write", errno); }
        if (n == 0) return -3; /* zero write */
        done += (size_t)n;
    }
    return 0;
}
static int read_full(int fd, void *data, size_t length)
{
    unsigned char *p = data;
    size_t done = 0;
    while (done < length) {
        size_t chunk = length-done > IO_CHUNK ? IO_CHUNK : length-done;
        ssize_t n = sort_read(fd, p+done, chunk);
        if (n < 0) { if (errno == EINTR) continue; return build_disk_error("P1.read", errno); }
        if (n == 0) return -3; /* truncated record, never exact EOF */
        done += (size_t)n;
    }
    return 0;
}
static int seek_to(int fd, uint64_t offset)
{
    off_t value = (off_t)offset;
    if (value < 0 || (uint64_t)value != offset) return -4;
    return sort_seek(fd, value, SEEK_SET) == value ? 0 : build_disk_error("P1.lseek", errno);
}
#ifdef PGWT_SORT_TEST
static uint64_t test_origin;
static uint64_t tape_origin(void) { return test_origin; }
#else
static uint64_t tape_origin(void) { return 0; }
#endif
static int advance(uint64_t offset, uint64_t count, size_t stride, uint64_t *next)
{
    if (stride > UINT64_MAX || count > (UINT64_MAX-offset)/stride) return -4;
    uint64_t end = offset+count*stride;
    off_t value = (off_t)end;
    if (value < 0 || (uint64_t)value != end) return -4;
    *next = end;
    return 0;
}
static int create_tape(pgwt_sort *s, int slot)
{
    size_t n = strlen(s->directory);
    memcpy(s->path[slot], s->directory, n);
    memcpy(s->path[slot]+n, "/pgwt-sort-XXXXXX", 18);
    s->fd[slot] = sort_mkstemp(s->path[slot]);
    if (s->fd[slot] < 0) return build_disk_error("P1.mkstemp", errno);
    s->owned[slot] = true;
#ifdef F_NOCACHE
    /* Large, temporary sequential transfers should not compete with the host's
     * dirty-file cache. Darwin otherwise has a sharp writeback cliff near a
     * GiB on a busy machine. This optional cache-policy hint owns no memory;
     * unsupported filesystems retain the ordinary POSIX path. Tiny-block sorts
     * keep caching, since bypassing it would turn each small transfer into I/O. */
    if (s->config.buffer_bytes >= 8388608) (void)fcntl(s->fd[slot], F_NOCACHE, 1);
#endif
    if (tape_origin()) return seek_to(s->fd[slot], tape_origin());
    return 0;
}
static int discard_tape(pgwt_sort *s, int slot)
{
    int rc = 0;
    if (s->fd[slot] >= 0) {
        if (sort_close(s->fd[slot])) rc = build_disk_error("P1.close", errno);
        /* POSIX close failure can leave descriptor state unspecified. Do not
         * retry close and risk closing a descriptor reused by another thread. */
        s->fd[slot] = -1;
    }
    if (s->owned[slot]) {
        if (sort_unlink(s->path[slot])) {
            int removed = build_disk_error("P1.unlink", errno);
            if (!rc) rc = removed;
            /* Still report the original error; retry transient removal once. */
            if (sort_unlink(s->path[slot]) == 0 || errno == ENOENT) s->owned[slot] = false;
        } else s->owned[slot] = false; /* remove ownership */
    }
    return rc;
}
static int spill(pgwt_sort *s)
{
    if (!s->count) return 0;
    int rc;
    if (s->fd[s->current] < 0 && (rc = create_tape(s, s->current))) return rc;
    sort_buffer(s);
    uint64_t count = (uint64_t)s->count;
    if ((size_t)count != s->count || s->runs == UINT64_MAX) return -4;
    if ((rc = write_full(s->fd[s->current], &count, sizeof(count)))) return rc;
    if ((rc = write_full(s->fd[s->current], s->buffer, s->count*s->stride))) return rc;
    ++s->runs;
    PGWT_REBUILD_SORT_EVENT(1, s, s->count, s->config.width);
    s->count = 0;
    return 0;
}
static int load_head(pgwt_sort *s, unsigned i)
{
    sort_cursor *c = &s->cursor[i];
    size_t records = s->capacity/(s->config.fan_in+1);
    unsigned char *block = records ? s->buffer+i*records*s->stride : s->heads+i*s->stride;
    if (!records) records = 1; /* tiny buffers retain workspace heads as blocks */
    if (c->position == c->loaded) {
        size_t n = c->remaining < records ? (size_t)c->remaining : records;
        int rc = seek_to(s->fd[s->current], c->offset);
        if (rc) return rc;
        if ((rc = read_full(s->fd[s->current], block, n*s->stride))) return rc;
        if ((rc = advance(c->offset, n, s->stride, &c->offset))) return rc;
        c->position = 0;
        c->loaded = n;
    }
    unsigned char *head = s->heads+i*s->stride;
    if (head != block) memcpy(head, block+c->position*s->stride, s->stride);
    ++c->position;
    return 0;
}
static void sift_heads(pgwt_sort *s, unsigned *heap, unsigned count)
{
    unsigned root = 0, best = heap[0];
    while (root < count/2) {
        unsigned child = root*2+1;
        if (child+1 < count && order(s, s->heads+heap[child+1]*s->stride,
                                       s->heads+heap[child]*s->stride) < 0) ++child;
        if (order(s, s->heads+best*s->stride, s->heads+heap[child]*s->stride) <= 0) break;
        heap[root] = heap[child];
        root = child;
    }
    heap[root] = best;
}
static int merge_pass(pgwt_sort *s)
{
    int destination = 1-s->current;
    int rc = create_tape(s, destination);
    if (rc) return rc;
    uint64_t offset = tape_origin(), seen = 0, new_runs = 0;
    size_t records = s->capacity/(s->config.fan_in+1);
    unsigned char *output = records ? s->buffer+s->config.fan_in*records*s->stride : s->buffer;
    size_t output_capacity = records ? records : s->capacity;
    while (seen < s->runs) {
        unsigned group = 0;
        uint64_t total = 0;
        while (group < s->config.fan_in && seen < s->runs) {
            uint64_t count;
            if ((rc = seek_to(s->fd[s->current], offset))) return rc;
            if ((rc = read_full(s->fd[s->current], &count, sizeof(count)))) return rc;
            if (!count || count > UINT64_MAX-total) return -4;
            if ((rc = advance(offset, 1, sizeof(count), &offset))) return rc;
            s->cursor[group].offset = offset;
            s->cursor[group].remaining = count;
            s->cursor[group].position = s->cursor[group].loaded = 0;
            if ((rc = load_head(s, group))) return rc;
            if ((rc = advance(offset, count, s->stride, &offset))) return rc;
            total += count;
            ++seen;
            ++group;
        }
        if ((rc = write_full(s->fd[destination], &total, sizeof(total)))) return rc;
        s->count = 0;
        /* Fixed scalar workspace, covered by STACK_CHARGE; no run-count-sized
         * manifest. Inserting heads here costs at most fan_in * log(fan_in). */
        unsigned heap[64], heap_count = group;
        for (unsigned i = 0; i < group; ++i) {
            unsigned child = i;
            while (child && order(s, s->heads+i*s->stride,
                                    s->heads+heap[(child-1)/2]*s->stride) < 0) {
                heap[child] = heap[(child-1)/2];
                child = (child-1)/2;
            }
            heap[child] = i;
        }
        for (uint64_t emitted = 0; emitted < total; ++emitted) {
            if (!heap_count) return -3;
            unsigned best = heap[0];
            memcpy(output+s->count*s->stride, s->heads+best*s->stride, s->stride);
            if (++s->count == output_capacity) {
                if ((rc = write_full(s->fd[destination], output, s->count*s->stride))) return rc;
                s->count = 0;
            }
            --s->cursor[best].remaining; /* merge tail */
            if (s->cursor[best].remaining && (rc = load_head(s, best))) return rc;
            if (!s->cursor[best].remaining) heap[0] = heap[--heap_count];
            if (heap_count) sift_heads(s, heap, heap_count);
        }
        if (s->count && (rc = write_full(s->fd[destination], output, s->count*s->stride))) return rc;
        s->count = 0;
        ++new_runs;
    }
    if ((rc = discard_tape(s, s->current))) return rc;
    s->current = destination;
    s->runs = new_runs;
    PGWT_REBUILD_SORT_EVENT(2, s, s->runs, s->config.width);
    return 0;
}
int pgwt_sort_open(const pgwt_sort_config *c, pgwt_sort **out)
{
    if (!out) return -4;
    *out = NULL;
    if (!c || !c->width || !c->scratch_dir || !*c->scratch_dir ||
        !c->memory.alloc || !c->memory.release || !c->compare ||
        c->fan_in < 2 || c->fan_in > 64) return -4;
    size_t stride, minimum, heads, paths, total, directory;
    if (!add_size(c->width, 8, &stride) || !multiply_size(stride, 2, &minimum) ||
        c->buffer_bytes < minimum || !multiply_size(stride, c->fan_in, &heads) ||
        !add_size(strlen(c->scratch_dir), 1, &directory) ||
        !add_size(directory, NAME_EXTRA, &paths) ||
        !multiply_size(paths, 2, &total) || !add_size(total, directory, &total) ||
        !add_size(total, sizeof(pgwt_sort), &total) ||
        !add_size(total, heads, &total) || !add_size(total, stride, &total) ||
        !add_size(total, STACK_CHARGE, &total)) return -4;
    void *block = NULL, *buffer = NULL;
    int rc = c->memory.alloc(c->memory.ctx, total, &block);
    if (rc) return rc; /* allocator refusal */
    if (!block) return -2;
    rc = c->memory.alloc(c->memory.ctx, c->buffer_bytes, &buffer); /* charged buffer */
    if (rc || !buffer) {
        c->memory.release(c->memory.ctx, block, total);
        return rc ? rc : -2;
    }
    pgwt_sort *s = block;
    memset(s, 0, sizeof(*s));
    s->config = *c;
    s->charge = total;
    s->stride = stride;
    s->capacity = c->buffer_bytes/stride;
    s->buffer = buffer;
    s->fd[0] = s->fd[1] = -1;
    s->directory = (char *)(s+1);
    memcpy(s->directory, c->scratch_dir, directory);
    s->config.scratch_dir = s->directory;
    s->path_bytes = paths;
    s->path[0] = s->directory+directory;
    s->path[1] = s->path[0]+paths;
    s->heads = (unsigned char *)(s->path[1]+paths);
    s->temporary = s->heads+heads;
    *out = s;
    PGWT_REBUILD_SORT_EVENT(0, s, 0, s->config.width);
    return 0;
}
int pgwt_sort_push(pgwt_sort *s, const void *record)
{
    if (!s || s->failed) return -4;
    if (!record || s->finished || s->ordinal == UINT64_MAX) return fail(s, -4);
    int rc;
    if (s->count == s->capacity && (rc = spill(s))) return fail(s, rc);
    unsigned char *p = s->buffer+s->count*s->stride;
    memcpy(p, &s->ordinal, 8);
    memcpy(p+8, record, s->config.width); /* preserve duplicate payload */
    ++s->ordinal;
    ++s->output_count;
    ++s->count;
    return 0;
}
int pgwt_sort_finish(pgwt_sort *s)
{
    if (!s || s->failed) return -4;
    if (s->finished) return fail(s, -4);
    int rc;
    if (s->runs) {
        if ((rc = spill(s))) return fail(s, rc); /* final run */
        while (s->runs > 1) if ((rc = merge_pass(s))) return fail(s, rc);
    } else sort_buffer(s);
    s->finished = true;
    PGWT_REBUILD_SORT_EVENT(3, s, s->output_count, s->config.width);
    s->position = 0;
    s->output_position = 0;
    if (s->runs) s->count = 0;
    return 0;
}
int pgwt_sort_rewind(pgwt_sort *s)
{
    if (!s || s->failed) return -4;
    if (!s->finished) return fail(s, -4);
    s->position = 0;
    s->output_position = 0; /* rewind cursor */
    if (s->runs) s->count = 0;
    return 0;
}
int pgwt_sort_next(pgwt_sort *s, void *record, bool *eof)
{
    if (!s || s->failed) return -4;
    if (!record || !eof || !s->finished) return fail(s, -4);
    if (s->output_position == s->output_count) { *eof = true; return 0; }
    const unsigned char *p;
    int rc;
    if (s->runs) {
        if (s->position == s->count) {
            uint64_t remaining = s->output_count-s->output_position;
            size_t n = remaining < s->capacity ? (size_t)remaining : s->capacity;
            if (!s->output_position) {
                uint64_t offset;
                if ((rc = advance(tape_origin(), 1, 8, &offset)) ||
                    (rc = seek_to(s->fd[s->current], offset))) return fail(s, rc);
            }
            if ((rc = read_full(s->fd[s->current], s->buffer, n*s->stride))) return fail(s, rc);
            s->count = n;
            s->position = 0;
        }
        p = s->buffer+s->position++*s->stride;
    } else p = s->buffer+s->position++*s->stride;
    memcpy(record, p+8, s->config.width);
    ++s->output_position;
    *eof = false;
    return 0;
}
int pgwt_sort_close(pgwt_sort *s)
{
    if (!s) return -4;
    int a = discard_tape(s, 0), b = discard_tape(s, 1);
    pgwt_sort_memory memory = s->config.memory;
    size_t charge = s->charge, buffer_bytes = s->config.buffer_bytes;
    memory.release(memory.ctx, s->buffer, buffer_bytes);
    memory.release(memory.ctx, s, charge);
    return a || b ? -3 : 0;
}
#ifdef PGWT_SORT_TEST
/* Test builds alone can reach the otherwise impractical uint64 boundary. */
void pgwt_sort_test_ordinal(pgwt_sort *s) { s->ordinal = UINT64_MAX; }
void pgwt_sort_test_ordinal32(pgwt_sort *s) { s->ordinal = (UINT64_C(1)<<32)-2; }
void pgwt_sort_test_origin(bool high) { test_origin = high ? (UINT64_C(1)<<32)+4096 : 0; }
/* A sparse round-trip isolates seek conversion from the sorting algorithm.
 * Distinct low/high bytes make a truncated seek fail the byte assertion,
 * rather than crash or reject a malformed run header. */
int pgwt_sort_test_offset(pgwt_sort *s, bool *correct)
{
    int rc = create_tape(s, s->current);
    uint64_t offset, marker = UINT64_C(0x0123456789abcdef), actual = 0;
    if (rc) return rc;
    if ((rc = advance(UINT64_C(1)<<32, 1, 4096, &offset))) return rc;
    if (sort_seek(s->fd[s->current], (off_t)offset, SEEK_SET) != (off_t)offset) return build_disk_error("P1.lseek", errno);
    if ((rc = write_full(s->fd[s->current], &marker, sizeof(marker))) ||
        (rc = seek_to(s->fd[s->current], offset)) ||
        (rc = read_full(s->fd[s->current], &actual, sizeof(actual)))) return rc;
    *correct = actual == marker;
    return 0;
}
#endif
