/* Minimal source types only: these layouts are NOT a Linux ABI. */
#ifndef P8_STUB_LINUX_BPF_H
#define P8_STUB_LINUX_BPF_H
#include <stdint.h>
typedef uint32_t __u32;
typedef unsigned long long __u64;
#define BPF_ANY 0
#define BPF_NOEXIST 1
#define BPF_MAP_CREATE 0
#define BPF_MAP_TYPE_RINGBUF 27
union bpf_attr {
    struct { __u32 map_type, max_entries; };
};
struct bpf_map_info {
    __u32 id, type, max_entries;
};
struct bpf_prog_info {
    __u32 id;
    unsigned char tag[8];
    char name[16];
    __u64 run_cnt, run_time_ns, recursion_misses;
};
#endif
