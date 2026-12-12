/* Only libbpf declarations used by the loader; no runtime implementation. */
#ifndef P8_STUB_LIBBPF_H
#define P8_STUB_LIBBPF_H
#include <stdbool.h>
#include <stddef.h>
#include <sys/types.h>
#include <linux/bpf.h>
struct ring_buffer;
struct ring_buffer_opts;
struct ring_buffer *ring_buffer__new(int, int (*)(void *, void *, size_t), void *, const struct ring_buffer_opts *);
int ring_buffer__add(struct ring_buffer *, int, int (*)(void *, void *, size_t), void *);
int ring_buffer__consume(struct ring_buffer *);
struct bpf_object;
struct bpf_map;
struct bpf_program;
struct bpf_link;
struct bpf_object_open_opts;
struct bpf_object *bpf_object__open_file(const char *, const struct bpf_object_open_opts *);
int bpf_object__load(struct bpf_object *);
void bpf_object__close(struct bpf_object *);
long libbpf_get_error(const void *);
struct bpf_map *bpf_object__find_map_by_name(const struct bpf_object *, const char *);
struct bpf_program *bpf_object__find_program_by_name(const struct bpf_object *, const char *);
struct bpf_map *bpf_object__next_map(const struct bpf_object *, const struct bpf_map *);
struct bpf_program *bpf_object__next_program(const struct bpf_object *, struct bpf_program *);
#define bpf_object__for_each_map(map, object) \
    for ((map)=bpf_object__next_map((object), NULL); (map); \
         (map)=bpf_object__next_map((object), (map)))
#define bpf_object__for_each_program(program, object) \
    for ((program)=bpf_object__next_program((object), NULL); (program); \
         (program)=bpf_object__next_program((object), (program)))
int bpf_map__fd(const struct bpf_map *);
const char *bpf_map__name(const struct bpf_map *);
int bpf_map__set_max_entries(struct bpf_map *, __u32);
__u32 bpf_map__max_entries(const struct bpf_map *);
struct bpf_map *bpf_map__inner_map(struct bpf_map *);
int bpf_map__set_initial_value(struct bpf_map *, const void *, size_t);
int bpf_program__fd(const struct bpf_program *);
const char *bpf_program__name(const struct bpf_program *);
const char *bpf_program__section_name(const struct bpf_program *);
int bpf_program__set_autoload(struct bpf_program *, bool);
struct bpf_link *bpf_program__attach(const struct bpf_program *);
struct bpf_link *bpf_program__attach_uprobe(const struct bpf_program *, bool, pid_t, const char *, size_t);
int bpf_link__destroy(struct bpf_link *);
int libbpf_num_possible_cpus(void);
#endif
