/* cmdline.h — /proc/pid/cmdline parser for backend metadata */
#ifndef PGWT_CMDLINE_H
#define PGWT_CMDLINE_H

#include <sys/types.h>
#include <stdint.h>
#include <stdbool.h>

enum pgwt_backend_type {
    PGWT_BT_CLIENT = 0,
    PGWT_BT_CHECKPOINTER,
    PGWT_BT_BG_WRITER,
    PGWT_BT_WAL_WRITER,
    PGWT_BT_AUTOVAC_LAUNCHER,
    PGWT_BT_AUTOVAC_WORKER,
    PGWT_BT_WAL_SENDER,
    PGWT_BT_WAL_RECEIVER,
    PGWT_BT_STARTUP,
    PGWT_BT_LOGICAL_LAUNCHER,
    PGWT_BT_LOGICAL_WORKER,
    PGWT_BT_ARCHIVER,
    PGWT_BT_LOGGER,
    PGWT_BT_PARALLEL_WORKER,
    PGWT_BT_IO_WORKER,
    PGWT_BT_BG_WORKER,
    PGWT_BT_UNKNOWN,
};

struct pgwt_metadata {
    enum pgwt_backend_type backend_type;
    char usename[64];
    char datname[64];
    char client_addr[48];
    pid_t leader_pid;
};

/* Parse /proc/<pid>/cmdline and fill metadata. Returns 0 on success. */
int pgwt_parse_cmdline(pid_t pid, struct pgwt_metadata *meta);

/* Single-read eligibility for a queued lifecycle target. 1 = a live child
 * of parent, 0 = positively retired/reaped or no longer that parent's child,
 * -1 = unavailable/invalid (never treat -1 as a true/live result). */
int pgwt_backend_target_live(pid_t pid, pid_t parent);

/* Same validation on a /proc/<pid>/stat fd opened BEFORE an operation.
 * The fd pins the original proc entry across PID reuse. Negative fd values
 * encode -errno from open: only ENOENT/ESRCH prove the target is gone. */
int pgwt_backend_target_live_fd(int fd, pid_t parent);

/* Preseed failure proof on a pinned identity: 1 gone/Z/X, 2 PF_EXITING
 * with zero vsize, 0 live, -1 unknown. Parent mismatch is NOT an exit proof. */
int pgwt_backend_no_command_fd(int fd, pid_t parent);

/* Read task identity and PF_EXITING from a pinned stat fd. Returns 0 on
 * success, -1 if unavailable/malformed (including a vanished task). */
int pgwt_backend_identity_fd(int fd, uint64_t *start_time, bool *exiting);

/* Human-readable name for a backend type. */
const char *pgwt_backend_type_name(enum pgwt_backend_type bt);

#endif /* PGWT_CMDLINE_H */
