/* Forced before product translation units only; no system headers here. */
void p6_memory_phase(const char *, unsigned, int);
void p6_memory_sort(const char *, __UINT64_TYPE__, __SIZE_TYPE__, __UINT64_TYPE__, unsigned);
void p6_memory_sort_event(unsigned, const void *, __UINT64_TYPE__, __SIZE_TYPE__);
#define PGWT_REBUILD_PHASE(n,d,b) p6_memory_phase(n,d,b)
#define PGWT_REBUILD_SORT(n,c,w,r,p) p6_memory_sort(n,c,w,r,p)
#define PGWT_REBUILD_SORT_EVENT(e,s,c,w) p6_memory_sort_event(e,s,c,w)
