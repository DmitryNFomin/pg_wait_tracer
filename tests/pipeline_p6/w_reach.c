/* The matrix and ordinary comparison use exactly the same canonical sink,
 * S oracle entry points, accounting replay and route dispatch. Keeping this
 * driver an include prevents their output definitions from drifting. */
#define P6_W_REACH 1
#include "ordinary_waits.c"
