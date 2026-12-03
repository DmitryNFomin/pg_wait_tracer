/* Syntax-only compatibility declarations for the macOS host. */
#ifndef P8_STUB_PLATFORM_H
#define P8_STUB_PLATFORM_H
#include <unistd.h>
extern char **environ;
/* Darwin deprecates its own syscall; type-check the Linux call instead. */
long p8_stub_syscall(long, ...);
#define syscall p8_stub_syscall
#define __NR_bpf 321
#endif
