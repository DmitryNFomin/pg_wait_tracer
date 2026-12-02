/* A stop stamp can become visible after a later switch-out was recorded. */
#ifndef PGWT_STRETCH_H
#define PGWT_STRETCH_H
static inline unsigned long long stretch_ns(unsigned long long now, unsigned long long out) {
    return now > out ? now - out : 0;
}
#endif
