/* Syntax-only compatibility declarations for the macOS host.
 * Every compile passes this with -include, so it precedes the unit's own
 * feature macros (src/pure_capture_loader.c `#define _GNU_SOURCE`,
 * loader_checks.PREAMBLE). On any host but Darwin it must therefore include
 * no system header: glibc's features.h is include-guarded, so a system header
 * here fixes the strict -std=c11 namespace before the unit's _GNU_SOURCE is
 * seen and O_CLOEXEC, pread, strdup and clock_gettime disappear. Linux's own
 * headers declare environ, syscall and __NR_bpf under the unit's _GNU_SOURCE. */
#ifndef P8_STUB_PLATFORM_H
#define P8_STUB_PLATFORM_H
#ifdef __APPLE__
/* Darwin selects its namespace with _DARWIN_C_SOURCE (it ignores
 * _GNU_SOURCE); the feature macro precedes this header's only include. */
#ifndef _DARWIN_C_SOURCE
#define _DARWIN_C_SOURCE
#endif
#include <unistd.h>
extern char **environ;
/* Darwin deprecates its own syscall; type-check the Linux call instead. */
long p8_stub_syscall(long, ...);
#define syscall p8_stub_syscall
#define __NR_bpf 321
#endif
#endif
