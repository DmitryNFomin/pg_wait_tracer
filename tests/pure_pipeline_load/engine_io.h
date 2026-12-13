/* Driver-only wrappers for the normalizer/sorter syscall seams. Keep the
 * first failure: cleanup may issue more syscalls and overwrite errno. */
static const char *failed_operation;
static int failed_errno;
static unsigned normalize_phase, failed_normalize_phase;
static uint64_t disk_free_at_error, io_since_sample;
static bool disk_free_at_error_known;

static void io_failure(const char *operation, int error)
{
    if (failed_operation) return;
    failed_operation = operation;
    failed_errno = error;
    failed_normalize_phase = normalize_phase;
    if (disk_dir) sample_disk(disk_dir);
    disk_free_at_error = disk_free_end;
    disk_free_at_error_known = disk_free_end_known;
}
static int engine_call(const char *operation, int rc)
{
    if (rc) io_failure(operation, 0);
    return rc;
}
#define ENGINE_CALL(name, ...) engine_call(#name, name(__VA_ARGS__))

static ssize_t io_result(const char *operation, ssize_t rc, size_t requested, bool writing)
{
    int saved = errno;
    if (rc < 0 && saved != EINTR) io_failure(operation, saved);
    else if (!rc && requested) io_failure(operation, 0);
    if (writing && rc > 0) {
        io_since_sample += (uint64_t)rc;
        if (io_since_sample >= (UINT64_C(64) << 20)) {
            sample_disk(disk_dir);
            io_since_sample = 0;
        }
    }
    errno = saved;
    return rc;
}
static int io_status(const char *operation, int rc)
{
    int saved = errno;
    if (rc < 0) io_failure(operation, saved);
    errno = saved;
    return rc;
}
/* Session stdio is unbuffered by pure_life.c. Clear errno before each call
 * so a short result without errno cannot inherit an unrelated old error. */
int engine_life_mkstemp(char *path)
{ errno = 0;return io_status("life.mkstemp", mkstemp(path)); }
FILE *engine_life_fopen(const char *path, const char *mode)
{
    errno = 0;FILE *file = fopen(path, mode);
    if (!file) io_status("life.fopen", -1);
    return file;
}
FILE *engine_life_fdopen(int fd, const char *mode)
{
    errno = 0;FILE *file = fdopen(fd, mode);
    if (!file) io_status("life.fdopen", -1);
    return file;
}
size_t engine_life_fwrite(const void *p, size_t size, size_t n, FILE *file)
{
    errno = 0;size_t rc = fwrite(p, size, n, file);
    if (rc != n) io_status("life.fwrite", -1);
    return rc;
}
size_t engine_life_fread(void *p, size_t size, size_t n, FILE *file)
{
    errno = 0;size_t rc = fread(p, size, n, file);
    if (rc != n) io_status("life.fread", -1);
    return rc;
}
int engine_life_fseeko(FILE *file, off_t offset, int whence)
{ errno = 0;return io_status("life.fseeko", fseeko(file, offset, whence)); }
int engine_life_fclose(FILE *file)
{ errno = 0;return io_status("life.fclose", fclose(file)); }
int engine_life_remove(const char *path)
{ errno = 0;return io_status("life.remove", remove(path)); }
int engine_life_close(int fd)
{ errno = 0;return io_status("life.close", close(fd)); }
int engine_life_setvbuf(FILE *file, char *buffer, int mode, size_t size)
{
    errno = 0;int rc = setvbuf(file, buffer, mode, size);
    if (rc) io_status("life.setvbuf", -1);
    return rc;
}
int pgwt_normalize_test_mkstemp(char *path)
{ return io_status("normalize.mkstemp", mkstemp(path)); }
ssize_t pgwt_normalize_test_pread(int fd, void *p, size_t n, off_t offset)
{ return io_result("normalize.pread", pread(fd, p, n, offset), n, false); }
ssize_t pgwt_normalize_test_pwrite(int fd, const void *p, size_t n, off_t offset)
{ return io_result("normalize.pwrite", pwrite(fd, p, n, offset), n, true); }
int pgwt_normalize_test_close(int fd)
{ sample_disk(disk_dir);return io_status("normalize.close", close(fd)); }
int pgwt_normalize_test_unlink(const char *path)
{ sample_disk(disk_dir);return io_status("normalize.unlink", unlink(path)); }
int pgwt_normalize_test_truncate(int fd, off_t length)
{ sample_disk(disk_dir);return io_status("normalize.ftruncate", ftruncate(fd, length)); }
void pgwt_normalize_test_phase(unsigned phase) { normalize_phase = phase; }
int pgwt_sort_test_mkstemp(char *path)
{ return io_status("sort.mkstemp", mkstemp(path)); }
ssize_t pgwt_sort_test_read(int fd, void *p, size_t n)
{ return io_result("sort.read", read(fd, p, n), n, false); }
ssize_t pgwt_sort_test_write(int fd, const void *p, size_t n)
{
    return io_result("sort.write", write(fd, p, n), n, true);
}
int pgwt_sort_test_close(int fd)
{ sample_disk(disk_dir);return io_status("sort.close", close(fd)); }
int pgwt_sort_test_unlink(const char *path)
{ sample_disk(disk_dir);return io_status("sort.unlink", unlink(path)); }
off_t pgwt_sort_test_seek(int fd, off_t offset, int whence)
{
    off_t rc = lseek(fd, offset, whence);
    int saved = errno;
    if (rc < 0) io_failure("sort.lseek", saved);
    errno = saved;
    return rc;
}
static const char *io_error_name(int error)
{
    switch (error) {
    case 0: return "none";
    case ENOSPC: return "ENOSPC";
    case EFBIG: return "EFBIG";
    case EMFILE: return "EMFILE";
    case ENFILE: return "ENFILE";
    case EDQUOT: return "EDQUOT";
    case EIO: return "EIO";
    case ENOENT: return "ENOENT";
    case EACCES: return "EACCES";
    case EROFS: return "EROFS";
    case ENOTDIR: return "ENOTDIR";
    case EOVERFLOW: return "EOVERFLOW";
    case ENOMEM: return "ENOMEM";
    case EBADF: return "EBADF";
    case EINVAL: return "EINVAL";
    case EPIPE: return "EPIPE";
    case EINTR: return "EINTR";
    default: return "OTHER";
    }
}
