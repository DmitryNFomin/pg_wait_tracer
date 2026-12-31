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

/* Only an in-stage operation on a material-bearing scratch file can credit a live
 * sample. Buffered logical material also qualifies while its path exists.
 * Boundary/global walks never do. Preserve errno on observation. */
static void sample_material(int fd, const char *path, bool first_only, bool buffered)
{
    bool active = false;
    for (unsigned i = 0; i < 8; ++i)
        if (stage_depth[i] && (!first_only || (engine_sample_pending & (1u << i)))) active = true;
    if (!active) return;
    int saved = errno;
    struct stat st;
    if ((path ? stat(path, &st) : fstat(fd, &st)) == 0 && S_ISREG(st.st_mode) && (st.st_size > 0 || buffered)) {
        live_material = true;
        sample_disk(disk_dir);
        live_material = false;
    }
    errno = saved;
}

int engine_stage_file(const char *path)
{
    if (path) sample_material(-1, path, true, true);
    return 0;
}

static void sample_written(int fd, uint64_t elements, uint64_t width)
{
    uint64_t bytes;
    if (!scratch_mul(elements, width, &bytes) || !scratch_add(io_since_sample, bytes, &io_since_sample)) {
        measurement_valid = false;
        if (!measurement_errno) measurement_errno = EOVERFLOW;
        return;
    }
    sample_material(fd, NULL, true, false);
    if (io_since_sample >= (UINT64_C(64) << 20)) {
        sample_disk(disk_dir);
        sample_material(fd, NULL, false, false);
        io_since_sample = 0;
    }
}
static ssize_t io_result(const char *operation, int fd, ssize_t rc, size_t requested, bool writing)
{
    int saved = errno;
    if (rc < 0 && saved != EINTR) io_failure(operation, saved);
    else if (!rc && requested) io_failure(operation, 0);
    if (writing && rc > 0) sample_written(fd, (uint64_t)rc, 1);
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
{
    engine_stage_operation(0);
    errno = 0;return io_status("life.mkstemp", mkstemp(path));
}
FILE *engine_life_fopen(const char *path, const char *mode)
{
    engine_stage_operation(1);
    errno = 0;FILE *file = fopen(path, mode);
    if (!file) io_status("life.fopen", -1);
    return file;
}
FILE *engine_life_fdopen(int fd, const char *mode)
{
    engine_stage_operation(1);
    errno = 0;FILE *file = fdopen(fd, mode);
    if (!file) io_status("life.fdopen", -1);
    return file;
}
size_t engine_life_fwrite(const void *p, size_t size, size_t n, FILE *file)
{
    engine_stage_operation(4);
    errno = 0;size_t rc = fwrite(p, size, n, file);
    if (rc != n) io_status("life.fwrite", -1);
    if (rc && size) sample_written(fileno(file), (uint64_t)rc, (uint64_t)size);
    return rc;
}
size_t engine_life_fread(void *p, size_t size, size_t n, FILE *file)
{
    engine_stage_operation(3);
    errno = 0;size_t rc = fread(p, size, n, file);
    if (rc != n) io_status("life.fread", -1);
    if (rc && size) sample_material(fileno(file), NULL, true, false);
    return rc;
}
int engine_life_fseeko(FILE *file, off_t offset, int whence)
{
    engine_stage_operation(2);
    errno = 0;return io_status("life.fseeko", fseeko(file, offset, whence));
}
int engine_life_fclose(FILE *file)
{
    engine_stage_operation(6);
    sample_material(fileno(file), NULL, false, false);
    sample_disk(disk_dir);errno = 0;
    int rc = io_status("life.fclose", fclose(file));
    sample_disk(disk_dir);return rc;
}
int engine_life_remove(const char *path)
{
    engine_stage_operation(7);
    sample_material(-1, path, false, false);sample_disk(disk_dir);errno = 0;return io_status("life.remove", remove(path));
}
int engine_life_close(int fd)
{
    engine_stage_operation(6);
    sample_material(fd, NULL, false, false);sample_disk(disk_dir);errno = 0;return io_status("life.close", close(fd));
}
int engine_life_setvbuf(FILE *file, char *buffer, int mode, size_t size)
{
    engine_stage_operation(8);
    errno = 0;int rc = setvbuf(file, buffer, mode, size);
    if (rc) io_status("life.setvbuf", -1);
    return rc;
}
int pgwt_normalize_test_mkstemp(char *path)
{
    engine_stage_operation(0);
    return io_status("normalize.mkstemp", mkstemp(path));
}
ssize_t pgwt_normalize_test_pread(int fd, void *p, size_t n, off_t offset)
{
    engine_stage_operation(3);
    return io_result("normalize.pread", fd, pread(fd, p, n, offset), n, false);
}
ssize_t pgwt_normalize_test_pwrite(int fd, const void *p, size_t n, off_t offset)
{
    engine_stage_operation(4);
    return io_result("normalize.pwrite", fd, pwrite(fd, p, n, offset), n, true);
}
int pgwt_normalize_test_close(int fd)
{
    engine_stage_operation(6);
    sample_material(fd, NULL, false, false);sample_disk(disk_dir);return io_status("normalize.close", close(fd));
}
int pgwt_normalize_test_unlink(const char *path)
{
    engine_stage_operation(7);
    sample_material(-1, path, false, false);sample_disk(disk_dir);return io_status("normalize.unlink", unlink(path));
}
int pgwt_normalize_test_truncate(int fd, off_t length)
{
    engine_stage_operation(4);
    sample_material(fd, NULL, false, false);sample_disk(disk_dir);return io_status("normalize.ftruncate", ftruncate(fd, length));
}
void pgwt_normalize_test_phase(unsigned phase) { normalize_phase = phase;if (disk_dir) sample_disk(disk_dir); }
int pgwt_sort_test_mkstemp(char *path)
{
    engine_stage_operation(0);
    return io_status("sort.mkstemp", mkstemp(path));
}
ssize_t pgwt_sort_test_read(int fd, void *p, size_t n)
{
    engine_stage_operation(3);
    return io_result("sort.read", fd, read(fd, p, n), n, false);
}
ssize_t pgwt_sort_test_write(int fd, const void *p, size_t n)
{
    engine_stage_operation(4);
    return io_result("sort.write", fd, write(fd, p, n), n, true);
}
int pgwt_sort_test_close(int fd)
{
    engine_stage_operation(6);
    sample_material(fd, NULL, false, false);sample_disk(disk_dir);return io_status("sort.close", close(fd));
}
int pgwt_sort_test_unlink(const char *path)
{
    engine_stage_operation(7);
    sample_material(-1, path, false, false);sample_disk(disk_dir);return io_status("sort.unlink", unlink(path));
}
off_t pgwt_sort_test_seek(int fd, off_t offset, int whence)
{
    engine_stage_operation(2);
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
