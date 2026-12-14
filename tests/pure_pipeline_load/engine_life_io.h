/* Replay-only include before pure_life.c, never a production core change.
 * Capture session-file failures before the public call performs cleanup. */
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int engine_life_mkstemp(char *path);
FILE *engine_life_fopen(const char *path, const char *mode);
FILE *engine_life_fdopen(int fd, const char *mode);
size_t engine_life_fwrite(const void *p, size_t size, size_t n, FILE *file);
size_t engine_life_fread(void *p, size_t size, size_t n, FILE *file);
int engine_life_fseeko(FILE *file, off_t offset, int whence);
int engine_life_fclose(FILE *file);
int engine_life_remove(const char *path);
int engine_life_close(int fd);
int engine_life_setvbuf(FILE *file, char *buffer, int mode, size_t size);

#define mkstemp(...) engine_life_mkstemp(__VA_ARGS__)
#define fopen(...) engine_life_fopen(__VA_ARGS__)
#define fdopen(...) engine_life_fdopen(__VA_ARGS__)
#define fwrite(...) engine_life_fwrite(__VA_ARGS__)
#define fread(...) engine_life_fread(__VA_ARGS__)
#define fseeko(...) engine_life_fseeko(__VA_ARGS__)
#define fclose(...) engine_life_fclose(__VA_ARGS__)
#define remove(...) engine_life_remove(__VA_ARGS__)
#define close(...) engine_life_close(__VA_ARGS__)
#define setvbuf(...) engine_life_setvbuf(__VA_ARGS__)
