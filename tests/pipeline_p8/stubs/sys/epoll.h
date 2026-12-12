/* Linux epoll surface needed for syntax checking; no implementation. */
#ifndef P8_STUB_EPOLL_H
#define P8_STUB_EPOLL_H
#include <stdint.h>
#define EPOLLIN 1U
#define EPOLLET (1U << 31)
#define EPOLL_CLOEXEC 02000000
#define EPOLL_CTL_ADD 1
typedef union { void *ptr; int fd; uint32_t u32; uint64_t u64; } epoll_data_t;
struct epoll_event { uint32_t events; epoll_data_t data; };
int epoll_create1(int);
int epoll_ctl(int, int, int, struct epoll_event *);
int epoll_wait(int, struct epoll_event *, int, int);
#endif
