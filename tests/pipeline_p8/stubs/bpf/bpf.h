/* Declarations only; no BPF operation is implemented or executed. */
#ifndef P8_STUB_BPF_H
#define P8_STUB_BPF_H
#include <linux/bpf.h>
int bpf_map_lookup_elem(int, const void *, void *);
int bpf_map_update_elem(int, const void *, const void *, __u64);
int bpf_map_delete_elem(int, const void *);
int bpf_map_get_next_key(int, const void *, void *);
int bpf_obj_get_info_by_fd(int, void *, __u32 *);
#endif
