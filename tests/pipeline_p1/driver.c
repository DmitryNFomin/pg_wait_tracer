#define _POSIX_C_SOURCE 200809L
#include "pure_sort.h"
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/types.h>
#include <time.h>
#include <unistd.h>

/* Repeated 13*u64le headers followed by count*width bytes. All protocol,
 * immutable input, staged output and accountant bookkeeping are caller-owned.
 * Scratch and compiled sources are provided by the Python runner outside Git. */
static uint64_t get64(const unsigned char *p)
{
    uint64_t n = 0;
    for (unsigned i = 0; i < 8; ++i) n |= (uint64_t)p[i] << (8*i);
    return n;
}
static int number_order(uint64_t a, uint64_t b)
{
    return (a > b) - (a < b); /* unsigned test key */
}
static int compare(const void *left, const void *right, void *ctx)
{
    const unsigned char *a = left, *b = right;
    unsigned mode = *(unsigned *)ctx;
    if (!mode) return (a[0] > b[0]) - (a[0] < b[0]);
    int rc = number_order(get64(a), get64(b));
    if (rc || mode == 1) return rc;
    return number_order(get64(a+8), get64(b+8));
}

typedef struct {
    size_t limit, used, peak, requested, refused_used, count, fail_at;
    int refusal, okay;
    void *pointers[8];
    size_t sizes[8];
} accountant;
/* Include max_align_t-sized bookkeeping/alignment overhead in every charge,
 * including temporary simultaneous old/new capacity if an engine grows. */
static int allocate(void *ctx, size_t n, void **out)
{
    accountant *a = ctx;
    *out = NULL;
    ++a->count;
    size_t overhead = sizeof(max_align_t);
    if (n > SIZE_MAX-overhead) return -4;
    size_t charge = n+overhead;
    a->requested = charge;
    if (a->used > a->limit || charge > a->limit-a->used || a->count == a->fail_at) {
        a->refused_used = a->used;
        return a->count == a->fail_at ? a->refusal : -1;
    }
    a->used += charge;
    if (a->used > a->peak) a->peak = a->used;
    void *p = malloc(n);
    if (!p) { a->used -= charge; return -2; }
    for (unsigned i = 0; i < 8; ++i) if (!a->pointers[i]) {
        a->pointers[i] = p; a->sizes[i] = n; *out = p; return 0;
    }
    free(p); a->used -= charge; return -2;
}
static void release(void *ctx, void *p, size_t n)
{
    accountant *a = ctx;
    for (unsigned i = 0; i < 8; ++i) if (a->pointers[i] == p && p) {
        if (a->sizes[i] != n) a->okay = 0;
        a->used -= a->sizes[i]+sizeof(max_align_t);
        a->pointers[i] = NULL; free(p); return;
    }
    /* Raw-malloc product mutants are safe to inspect: flag the uncharged
     * release without a sanitizer abort or accounting subtraction wrap. */
    a->okay = 0; free(p);
}
static unsigned fault_kind, fault_mode, stage;
static uint64_t fault_index, calls[7];
static bool triggered;
static unsigned live_fds;
static bool trigger(unsigned kind)
{
    ++calls[kind];
    if (fault_kind == 7 && kind == 2 && stage != 3) return false;
    if ((fault_kind == kind || (fault_kind == 7 && kind == 2) ||
         (fault_kind == 8 && (kind == 4 || kind == 5))) &&
        (!fault_index || calls[kind] == fault_index)) {
        triggered = true;
        return true;
    }
    return false;
}
int pgwt_sort_test_mkstemp(char *path)
{
    if (trigger(1)) { errno = EIO; return -1; }
    int fd = mkstemp(path);
    if (fd >= 0) ++live_fds;
    return fd;
}
ssize_t pgwt_sort_test_read(int fd, void *p, size_t n)
{
    if (trigger(2)) {
        if (fault_mode == 1) n = 1;
        else if (fault_mode == 3) return 0;
        else { errno = fault_mode == 2 ? EINTR : EIO; return -1; }
    }
    return read(fd, p, n);
}
ssize_t pgwt_sort_test_write(int fd, const void *p, size_t n)
{
    if (trigger(3)) {
        if (fault_mode == 1) n = 1;
        else if (fault_mode == 3) return 0;
        else { errno = fault_mode == 2 ? EINTR : EIO; return -1; }
    }
    return write(fd, p, n);
}
int pgwt_sort_test_close(int fd)
{
    bool hit = trigger(4);
    int rc = close(fd);
    if (!rc) --live_fds;
    /* Deterministic delayed close error: the descriptor was consumed, as on
     * the target platforms. Never make an injected error leak a test fd. */
    if (hit) { errno = EIO; return -1; }
    return rc;
}
int pgwt_sort_test_unlink(const char *path)
{
    if (trigger(5)) { errno = EIO; return -1; }
    return unlink(path);
}
off_t pgwt_sort_test_seek(int fd, off_t n, int whence)
{
    if (trigger(6)) { errno = EIO; return -1; }
    return lseek(fd, n, whence);
}
extern void pgwt_sort_test_ordinal(pgwt_sort *);
extern void pgwt_sort_test_ordinal32(pgwt_sort *);
extern void pgwt_sort_test_origin(bool);
extern int pgwt_sort_test_offset(pgwt_sort *, bool *);
static size_t file_count(const char *path)
{
    DIR *d = opendir(path);
    if (!d) return SIZE_MAX;
    size_t n = 0;
    struct dirent *entry;
    while ((entry = readdir(d))) if (strcmp(entry->d_name, ".") && strcmp(entry->d_name, "..")) ++n;
    if (closedir(d)) return SIZE_MAX;
    return n;
}
static int request(const unsigned char *header, const char *directory)
{
    uint64_t h[13];
    for (unsigned i = 0; i < 13; ++i) h[i] = get64(header+8*i);
    size_t width = (size_t)h[0], count = (size_t)h[4];
    if ((uint64_t)width != h[0] || (uint64_t)count != h[4] ||
        count > 10000 || (count && width > 4096) || h[12] > 4) return 2;
    size_t length = width*count, output_size = length*(size_t)h[12];
    unsigned char *input = malloc(length+2), *saved = malloc(length+1);
    unsigned char *output = malloc(output_size+1), *record = malloc((count ? width : 1)+2);
    char *path = strdup(directory);
    if (!input || !saved || !output || !record || !path) return 2;
    if (fread(input+1, 1, length, stdin) != length) return 2;
    memcpy(saved, input+1, length);
    accountant a = {.limit=(size_t)h[5], .fail_at=(size_t)h[6], .refusal=-(int)h[7], .okay=1};
    unsigned mode = (unsigned)h[3], api = (unsigned)h[11];
    pgwt_sort_test_origin(api == 22);
    if ((mode == 1 && width < 8) || (mode == 2 && width < 16)) return 2;
    fault_kind = (unsigned)h[8]; fault_index = h[9]; fault_mode = (unsigned)h[10];
    triggered = false; memset(calls, 0, sizeof(calls)); stage = 0;
    size_t before = file_count(directory), written[4] = {0};
    unsigned initial_fds = live_fds;
    pgwt_sort_config c = {width,(size_t)h[1],(unsigned)h[2],path,
                          {&a,allocate,release},compare,&mode};
    pgwt_sort *s = NULL;
    if (api == 13) c.scratch_dir = "";
    if (api == 14) c.scratch_dir = NULL;
    if (api == 15) c.memory.alloc = NULL;
    if (api == 16) c.memory.release = NULL;
    if (api == 17) c.compare = NULL;
    int rc = api == 20 ? pgwt_sort_close(NULL) :
             pgwt_sort_open(api == 18 ? NULL : &c, api == 12 ? NULL : &s);
    int close_rc = 0;
    const char *phase = "open";
    bool poisoned = rc ? s == NULL : true, untouched = true, eof = false, offset_ok = true;
    if (!rc) {
        /* The config and directory are borrowed only during open. */
        memset(path, '!', strlen(path)); c.width = 0; c.compare = NULL;
        stage = 1;
        if (api == 1) { phase = "next-before-finish"; rc = pgwt_sort_next(s, record+1, &eof); }
        if (api == 2) { phase = "rewind-before-finish"; rc = pgwt_sort_rewind(s); }
        if (api == 5) { phase = "null-push"; rc = pgwt_sort_push(s, NULL); }
        if (api == 9) { phase = "ordinal-overflow"; pgwt_sort_test_ordinal(s); rc = pgwt_sort_push(s, input+1); }
        if (api == 23) { phase = "offset-probe"; rc = pgwt_sort_test_offset(s, &offset_ok); }
        if (api == 24) pgwt_sort_test_ordinal32(s);
        for (size_t i = 0; !rc && i < count; ++i) {
            /* Reuse and overwrite the same unaligned caller buffer on every
             * push: retaining it instead of copying cannot pass the oracle. */
            memcpy(record+1, input+1+i*width, width);
            phase = "push"; rc = pgwt_sort_push(s, record+1);
            memset(record+1, 0x5a, width);
        }
        if (!rc && api != 10) { phase = "finish"; stage = 2; rc = pgwt_sort_finish(s); }
        if (!rc && api == 3) { phase = "push-after-finish"; rc = pgwt_sort_push(s, input+1); }
        if (!rc && api == 4) { phase = "double-finish"; rc = pgwt_sort_finish(s); }
        if (!rc && api == 6) { phase = "null-next"; rc = pgwt_sort_next(s, NULL, &eof); }
        if (!rc && api == 7) { phase = "null-eof"; rc = pgwt_sort_next(s, record+1, NULL); }
        stage = 3;
        /* Replay-only read faults use their own index starting at zero. */
        if (fault_kind == 7) calls[2] = 0;
        if (!rc && api == 21) {
            phase = "partial-next"; rc = pgwt_sort_next(s, record+1, &eof);
            if (!rc) { phase = "partial-rewind"; rc = pgwt_sort_rewind(s); }
        }
        for (unsigned replay = 0; !rc && replay < h[12]; ++replay) {
            if (replay) { phase = "rewind"; rc = pgwt_sort_rewind(s); }
            for (size_t i = 0; !rc && i <= count; ++i) {
                phase = "next";
                memset(record, 0xa5, (count ? width : 1)+2); eof = false;
                rc = pgwt_sort_next(s, record+1, &eof);
                if (rc || eof) {
                    if (rc && eof) untouched = false;
                    for (size_t j = 0; j < (count ? width : 1)+2; ++j)
                        if (record[j] != 0xa5) untouched = false;
                    break;
                }
                if (i == count || written[replay] >= length) return 2;
                memcpy(output+replay*length+written[replay], record+1, width);
                written[replay] += width;
                if (record[0] != 0xa5 || record[width+1] != 0xa5) untouched = false;
                memset(record+1, 0x5a, width); /* next returns a copy */
            }
        }
        if (rc) poisoned = pgwt_sort_push(s, input+1) == -4 && pgwt_sort_finish(s) == -4 &&
                           pgwt_sort_rewind(s) == -4 && pgwt_sort_next(s, record+1, &eof) == -4;
        stage = 4; close_rc = pgwt_sort_close(s);
    }
    bool clean = before != SIZE_MAX && file_count(directory) == before && live_fds == initial_fds;
    bool same = memcmp(saved, input+1, length) == 0;
    printf("{\"rc\":%d,\"phase\":\"%s\",\"close_rc\":%d,\"peak\":%zu,\"used\":%zu,"
           "\"allocations\":%zu,\"accounting\":%s,\"clean\":%s,\"unchanged\":%s,"
           "\"poisoned\":%s,\"untouched\":%s,\"offset_ok\":%s,\"triggered\":%s,\"calls\":[",
           rc,phase,close_rc,a.peak,a.used,a.count,a.okay?"true":"false",clean?"true":"false",
           same?"true":"false",poisoned?"true":"false",untouched?"true":"false",
           offset_ok?"true":"false",triggered?"true":"false");
    for (unsigned i = 1; i < 7; ++i) printf("%s%" PRIu64, i==1?"":",", calls[i]);
    printf("],\"diagnostic\":");
    if (rc == -1) printf("\"RESOURCE_LIMIT limit=%zu used=%zu requested=%zu\"",a.limit,a.refused_used,a.requested);
    else printf("null");
    printf(",\"output\":");
    if (rc || close_rc) printf("null");
    else {
        printf("[");
        for (unsigned r = 0; r < h[12]; ++r) {
            printf("%s\"",r?",":"");
            for (size_t i = 0; i < written[r]; ++i) printf("%02x",output[r*length+i]);
            printf("\"");
        }
        printf("]");
    }
    printf("}\n");
    /* A real leak is an assertion, not a harness crash. Release remaining
     * caller-accounted allocations after recording the failed property. */
    for (unsigned i = 0; i < 8; ++i) free(a.pointers[i]);
    free(path); free(record); free(output); free(saved); free(input);
    return ferror(stdout) ? 2 : 0;
}
static uint64_t mix(uint64_t n)
{
    n += UINT64_C(0x9e3779b97f4a7c15);
    n = (n^(n>>30))*UINT64_C(0xbf58476d1ce4e5b9);
    n = (n^(n>>27))*UINT64_C(0x94d049bb133111eb);
    return n^(n>>31);
}
static void put64(unsigned char *p, uint64_t n)
{
    for (unsigned j = 0; j < 8; ++j) p[j] = (unsigned char)(n>>(8*j));
}
static void scale_record(unsigned char *record, uint64_t serial)
{
    /* Full-width pseudorandom keys, with equal-key pairs to exercise stability. */
    put64(record, mix((serial/2)^UINT64_C(202612021)));
    put64(record+8, serial);
    for (unsigned j = 2; j < 8; ++j) put64(record+8*j, mix(serial+UINT64_C(1000000007)*j));
}
static double seconds(void)
{
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t)) return -1;
    return (double)t.tv_sec+(double)t.tv_nsec/1e9;
}
static int scale(const char *directory, uint64_t count)
{
    if (count != 4000000 && count != 8000000 && count != 16000000) return 2;
    unsigned char *seen = calloc((size_t)((count+7)/8), 1);
    if (!seen) return 2;
    accountant a = {.limit=1073741824, .okay=1};
    unsigned mode = 1;
    pgwt_sort_config c = {64,8388608,16,directory,{&a,allocate,release},compare,&mode};
    pgwt_sort *s = NULL;
    fault_kind = 0; memset(calls, 0, sizeof(calls)); pgwt_sort_test_origin(false);
    size_t before = file_count(directory);
    unsigned initial_fds = live_fds;
    double start = seconds();
    if (start < 0) { free(seen); return 2; }
    int rc = pgwt_sort_open(&c, &s);
    size_t peak = a.peak;
    unsigned char record[64], expected[64];
    for (uint64_t i = 0; !rc && i < count; ++i) {
        scale_record(record, i);
        rc = pgwt_sort_push(s, record);
    }
    if (!rc) rc = pgwt_sort_finish(s);
    bool valid = true, eof = false;
    uint64_t previous_key = 0, previous_serial = 0;
    for (uint64_t i = 0; !rc && i < count; ++i) {
        rc = pgwt_sort_next(s, record, &eof);
        if (rc) break;
        uint64_t key = get64(record), serial = get64(record+8);
        if (eof || serial >= count) { valid = false; break; }
        scale_record(expected, serial);
        if (memcmp(record, expected, sizeof(record)) ||
            (i && (key < previous_key || (key == previous_key && serial <= previous_serial))) ||
            (seen[serial/8] & (1u<<(serial%8)))) { valid = false; break; }
        seen[serial/8] |= (unsigned char)(1u<<(serial%8));
        previous_key = key; previous_serial = serial;
    }
    if (!rc && valid) { rc = pgwt_sort_next(s, record, &eof); valid = !rc && eof; }
    /* Check every serial explicitly, independently of the output count. */
    for (uint64_t i = 0; i < count; ++i) if (!(seen[i/8] & (1u<<(i%8)))) valid = false;
    int close_rc = s ? pgwt_sort_close(s) : 0;
    double elapsed = seconds()-start;
    valid = valid && !rc && !close_rc && a.okay && !a.used && a.count == 2 &&
            a.peak == peak && file_count(directory) == before && live_fds == initial_fds;
    printf("{\"valid\":%s,\"records\":%" PRIu64 ",\"seconds\":%.6f,"
           "\"syscalls\":%" PRIu64 ",\"charged_bytes\":%zu}\n",
           valid?"true":"false",count,elapsed,calls[2]+calls[3]+calls[6],a.peak);
    free(seen);
    return ferror(stdout) ? 2 : 0;
}
int main(int argc, char **argv)
{
    if (argc == 4 && !strcmp(argv[2], "--scale")) {
        char *end;
        uint64_t count = strtoull(argv[3], &end, 10);
        if (*end) return 2;
        return scale(argv[1], count);
    }
    if (argc != 2) return 2;
    unsigned char header[104];
    for (;;) {
        size_t n = fread(header, 1, sizeof(header), stdin);
        if (!n && feof(stdin)) return ferror(stdin) || ferror(stdout) ? 2 : 0;
        if (n != sizeof(header)) return 2;
        int rc = request(header, argv[1]);
        if (rc) return rc;
    }
}
