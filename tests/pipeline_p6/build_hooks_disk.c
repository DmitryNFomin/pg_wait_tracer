/* PGWT_LIFE_IO returns before libc and cannot exercise errno reporters. These
 * one-shot libc interposers are confined to this test translation unit. */
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <unistd.h>
#undef remove
static unsigned disk_fault, disk_hits;
static int disk_hit(unsigned site)
{
    if (disk_fault != site) return 0;
    disk_fault = 0;++disk_hits;errno = ENOSPC;return 1;
}
static int disk_mkstemp(char *p) { return disk_hit(1) ? -1 : mkstemp(p); }
static FILE *disk_fdopen(int fd, const char *m) { return disk_hit(2) ? NULL : fdopen(fd, m); }
static int disk_fclose(FILE *f)
{
    int hit = disk_hit(3), rc = fclose(f);
    if (hit) errno = ENOSPC;
    return hit ? EOF : rc;
}
static int disk_remove(const char *p) { return disk_hit(4) ? -1 : remove(p); }
static int disk_fseeko(FILE *f, off_t o, int w) { return disk_hit(5) ? -1 : fseeko(f, o, w); }
static size_t disk_fwrite(const void *p, size_t s, size_t n, FILE *f)
{ return disk_hit(6) ? 0 : fwrite(p, s, n, f); }
static FILE *disk_fopen(const char *p, const char *m) { return disk_hit(7) ? NULL : fopen(p, m); }
static size_t disk_fread(void *p, size_t s, size_t n, FILE *f)
{ return disk_hit(8) ? 0 : fread(p, s, n, f); }
#define mkstemp disk_mkstemp
#define fdopen disk_fdopen
#define fclose disk_fclose
#define remove disk_remove
#define fseeko disk_fseeko
#define fwrite disk_fwrite
#define fopen disk_fopen
#define fread disk_fread
#include PGWT_HOOKS_SOURCE
#undef mkstemp
#undef fdopen
#undef fclose
#undef remove
#undef fseeko
#undef fwrite
#undef fopen
#undef fread
#include "../pipeline_build_hooks.h"

static size_t disk_allocated;
static int disk_alloc(void *ctx, size_t n, void **out)
{
    (void)ctx;*out = malloc(n);
    if (!*out) return -2;
    disk_allocated += n;return 0;
}
static void disk_free(void *ctx, void *p, size_t n)
{ (void)ctx;disk_allocated -= n;free(p); }
static void disk_inject(unsigned site) { disk_fault = site;disk_hits = 0; }
static int disk_sites(const char *directory, unsigned scoped)
{
    hooks_log log = {0};void *owner;hooks_reporter report;
    pgwt_life_build_disk_scope(scoped ? &log : NULL, scoped ? hooks_report : NULL, &owner, &report);
    pgwt_life_config config = {{NULL, disk_alloc, disk_free}, directory, 64, 8};
    const char *names[] = {"", "P6.mkstemp", "P6.fdopen", "P6.fclose", "P6.remove",
                           "P6.fseeko", "P6.fwrite", "P6.fopen", "P6.fread"};
    for (unsigned site = 1; site <= 8; ++site) {
        life_file f;log.count = 0;
        int rc;
        if (site <= 2) {
            disk_inject(site);rc = file_open(&f, &config);
        } else {
            disk_fault = 0;
            if (file_open(&f, &config)) return 2;
            if (site == 3 || site == 4) {
                disk_inject(site);rc = file_close(&f);
            } else if (site == 5) {
                disk_inject(site);rc = file_position(&f, 1);
            } else if (site == 6) {
                if (file_page(&f)) return 2;
                f.valid = 1;f.buffer[0] = 7;f.dirty = true;
                disk_inject(site);rc = file_flush(&f);
            } else {
                unsigned char byte = 7;
                if (file_write(&f, &byte, 1) || file_release(&f)) return 2;
                f.position = 0;
                disk_inject(site);rc = file_page(&f);
            }
        }
        HOOK_REQUIRE(rc == -3 && disk_hits == 1 && !disk_fault, "P6.disk-site-reached");
        /* A separate label per site prevents a different failure counting as
         * the intended mutant kill. All normal cleanup follows the assertion. */
        if (!hooks_event(&log, scoped, names[site], ENOSPC)) {
            printf("HOOK_ASSERT %s-report reached=%d\n", names[site], pgwt_build_hooks_mutant_seen);
            hooks_failed = 1;
        }
        disk_fault = 0;
        if (file_close(&f)) return 2;
        HOOK_REQUIRE(!disk_allocated, "P6.disk-cleanup");
    }
    /* White-box scalar boundary, before any seek or buffer access. */
    life_file overflow = {0};
    overflow.dirty = true;overflow.page = UINT64_MAX;overflow.valid = 1;
    HOOK_REQUIRE(file_flush(&overflow) == -4, "P6.flush-overflow");
    overflow.dirty = false;
    HOOK_REQUIRE(!file_flush(&overflow), "P6.flush-clean-boundary");
    HOOK_REQUIRE(pgwt_life_build_stage_record_bytes() == sizeof(life_raw) &&
                 sizeof(life_raw) == sizeof(pgwt_stream_record) + sizeof(uint64_t), "P6.record-bytes");
    pgwt_life_build_disk_scope(owner, report, &owner, &report);
    return 0;
}
int pgwt_p6_build_hooks_disk(const char *directory)
{
    int rc = hooks_scopes(pgwt_life_build_disk_scope);
    if (!rc) rc = disk_sites(directory, 0);
    if (!rc) rc = disk_sites(directory, 1);
    return rc ? rc : hooks_failed;
}
