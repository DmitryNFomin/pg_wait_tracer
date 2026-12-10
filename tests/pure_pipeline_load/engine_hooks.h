/* Forced include for tests/pure_pipeline_load/engine.c: count pure_life route
 * reasons (B departures) without changing production behaviour. */
void engine_route(const char *reason);
#define PGWT_LIFE_ROUTE(reason) engine_route(reason)
