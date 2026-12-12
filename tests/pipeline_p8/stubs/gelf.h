/* Minimal ELF declaration surface; deliberately not an ABI or ELF parser. */
#ifndef P8_STUB_GELF_H
#define P8_STUB_GELF_H
#include <stddef.h>
#include <stdint.h>
#define EV_NONE 0
#define EV_CURRENT 1
#define ELF_C_READ 1
#define SHT_SYMTAB 2
#define SHT_NOTE 7
#define EM_X86_64 62
#define EI_DATA 5
#define ELFDATA2LSB 1
#define NT_GNU_BUILD_ID 3
typedef struct Elf Elf;
typedef struct Elf_Scn Elf_Scn;
typedef struct { void *d_buf; size_t d_size; } Elf_Data;
typedef struct {
    uint32_t sh_type, sh_link;
    uint64_t sh_size, sh_entsize, sh_addr, sh_offset;
} GElf_Shdr;
typedef struct { uint32_t st_name; uint16_t st_shndx; uint64_t st_value; } GElf_Sym;
typedef struct { unsigned char e_ident[16]; uint16_t e_machine; } GElf_Ehdr;
typedef struct { uint32_t n_type, n_namesz, n_descsz; } GElf_Nhdr;
unsigned int elf_version(unsigned int);
Elf *elf_begin(int, int, Elf *);
int elf_end(Elf *);
Elf_Scn *elf_nextscn(Elf *, Elf_Scn *);
Elf_Scn *elf_getscn(Elf *, size_t);
Elf_Data *elf_getdata(Elf_Scn *, Elf_Data *);
char *elf_strptr(Elf *, size_t, size_t);
GElf_Shdr *gelf_getshdr(Elf_Scn *, GElf_Shdr *);
GElf_Sym *gelf_getsym(Elf_Data *, int, GElf_Sym *);
GElf_Ehdr *gelf_getehdr(Elf *, GElf_Ehdr *);
size_t gelf_getnote(Elf_Data *, size_t, GElf_Nhdr *, size_t *, size_t *);
#endif
