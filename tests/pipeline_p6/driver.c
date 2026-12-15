/* Feature macros precede the first system header of this translation unit
 * (concurrency.c needs POSIX.1-2008 dirfd). The forced life_counter.h
 * includes no system header, so these still take effect. */
#ifdef __APPLE__
#define _DARWIN_C_SOURCE
#endif
#define _POSIX_C_SOURCE 200809L
/* P3's binary request protocol is imported unchanged for test transport. */
#include "adapter.c"
#include "concurrency.c"
#include "io_retry.c"
#ifdef PGWT_BUILD_HOOKS
#include "build_hooks.c"
#endif
#ifdef PGWT_P6_MIGRATION
#include "migration.c"
#endif
int main(int argc, char **argv)
{
#ifdef PGWT_BUILD_HOOKS
    if (argc == 3 && !strcmp(argv[1], "--p6-build-hooks")) return p6_build_hooks(argv[2]);
#endif
    if (argc == 2 && !strcmp(argv[1], "--p6-remove-cleanup")) return p6_remove_cleanup();
    if (argc == 2 && !strcmp(argv[1], "--p6-io-retry")) return p6_io_retry();
    if (argc == 3 && !strcmp(argv[1], "--p6-concurrency-inflate")) { p6_inflate_charge = true;return p6_concurrency(argv[2]); }
    if (argc == 3 && !strcmp(argv[1], "--p6-concurrency")) return p6_concurrency(argv[2]);
#ifdef PGWT_P6_MIGRATION
    if (argc==5 && !strcmp(argv[1],"--p6-old-new-scale")) {
        p6_migration_metrics=fopen(argv[4],"w");
        if (!p6_migration_metrics) return 2;
        size_t path_size=strlen(argv[4])+7;
        char *capture_path=malloc(path_size);
        if (!capture_path) { fclose(p6_migration_metrics);return 2; }
        (void)snprintf(capture_path,path_size,"%s.bytes",argv[4]);
        p6_migration_capture=fopen(capture_path,"wb");free(capture_path);
        if (!p6_migration_capture) { fclose(p6_migration_metrics);return 2; }
        /* Cost logging is irrelevant to this independent batch comparison. */
        p6_b_metrics=NULL;
        int rc;
        if (!strcmp(argv[2],"catalog")) rc=p6_catalog_scale(argv[3]);
        else if (!strcmp(argv[2],"closure")) rc=p6_closure_scale(argv[3]);
        else if (!strcmp(argv[2],"stores")) rc=p6_w_scale(argv[3]);
        else {
            p6_touching_scale=!strcmp(argv[2],"touching");
            p6_mask_scale=!strcmp(argv[2],"masks");
            p6_failure_scale=!strcmp(argv[2],"failures");
            p6_horizon_scale=!strcmp(argv[2],"horizon");
            p6_loss_scale=!strcmp(argv[2],"loss");
            p6_exit_scale=!strcmp(argv[2],"exit");
            p6_context_scale=!strcmp(argv[2],"context");
            rc=p6_scale(argv[3],true);
        }
        if (fclose(p6_migration_metrics) && !rc) rc=2;
        if (fclose(p6_migration_capture) && !rc) rc=2;
        p6_migration_capture=NULL;
        p6_migration_metrics=NULL;
        return rc;
    }
#endif
    if (argc==5 && !strcmp(argv[1],"--p6-b-cost")) {
        p6_b_metrics=fopen(argv[4],"w");
        if (!p6_b_metrics) return 2;
        int rc;
        if (!strcmp(argv[2],"catalog")) rc=p6_catalog_scale(argv[3]);
        else if (!strcmp(argv[2],"closure")) rc=p6_closure_scale(argv[3]);
        else {
            p6_touching_scale=!strcmp(argv[2],"touching");
            p6_mask_scale=!strcmp(argv[2],"masks");
            p6_failure_scale=!strcmp(argv[2],"failures");
            p6_horizon_scale=!strcmp(argv[2],"horizon");
            p6_loss_scale=!strcmp(argv[2],"loss");
            bool known=p6_touching_scale || p6_mask_scale || p6_failure_scale || p6_horizon_scale ||
                p6_loss_scale || !strcmp(argv[2],"calls");
            rc=known ? p6_scale(argv[3],true):2;
        }
        if (fclose(p6_b_metrics) && !rc) rc=2;
        p6_b_metrics=NULL;
        return rc;
    }
    if (argc==4 && (!strcmp(argv[1],"--p6-b-loss-dump") || !strcmp(argv[1],"--p6-b-catalog-dump"))) {
        p6_b_capture=fopen(argv[3],"wb");
        if (!p6_b_capture) return 2;
        p6_loss_scale=!strcmp(argv[1],"--p6-b-loss-dump");
        int rc=p6_loss_scale ? p6_scale(argv[2],true):p6_catalog_scale(argv[2]);
        if (fclose(p6_b_capture) && !rc) rc=2;
        p6_b_capture=NULL;
        return rc;
    }
    if (argc==2 && !strcmp(argv[1],"--p6-workspace-probe")) return p6_workspace_probe();
    if (argc==2 && !strcmp(argv[1],"--p6-publication-probe")) return p6_publication_probe();
    if (argc == 2 && !strcmp(argv[1], "--p6-dictionary-check")) {
        if (pgwt_life_dictionary_check()) return 2;
        puts("METADATA_CODES values=256 lanes=32 invalid_rejected=PASS");
        return 0;
    }
    if (argc == 2 && !strcmp(argv[1], "--p6-fast")) {
        p6_fast = true;
        argc = 1;
    }
    if (argc == 3 && !strcmp(argv[1], "--p6-scale")) return p6_scale(argv[2], false);
    if (argc == 3 && !strcmp(argv[1], "--p6-sc-fault-scale")) {
        p6_context_scale=p6_semantic_fault=true;return p6_scale(argv[2],true);
    }
    if (argc == 3 && !strcmp(argv[1], "--p6-failure-scale")) { p6_failure_scale=true;return p6_scale(argv[2],true); }
    if (argc == 3 && !strcmp(argv[1], "--p6-exit-scale")) { p6_exit_scale=true;return p6_scale(argv[2],true); }
    if (argc == 3 && !strcmp(argv[1], "--p6-sc-scale")) { p6_context_scale=true;return p6_scale(argv[2],true); }
    if (argc == 3 && !strcmp(argv[1], "--p6-a-scale")) return p6_scale(argv[2], true);
    if (argc == 3 && !strcmp(argv[1], "--p6-touching-scale")) { p6_touching_scale=true;return p6_scale(argv[2],true); }
    if (argc == 3 && !strcmp(argv[1], "--p6-mask-scale")) { p6_mask_scale=true;return p6_scale(argv[2],true); }
    if (argc == 3 && !strcmp(argv[1], "--p6-horizon-scale")) { p6_horizon_scale=true;return p6_scale(argv[2],true); }
    if (argc == 3 && !strcmp(argv[1], "--p6-loss-scale")) { p6_loss_scale=true;return p6_scale(argv[2],true); }
    if (argc == 3 && !strcmp(argv[1], "--p6-catalog-scale")) return p6_catalog_scale(argv[2]);
    if (argc == 3 && !strcmp(argv[1], "--p6-closure-scale")) return p6_closure_scale(argv[2]);
    if (argc == 3 && !strcmp(argv[1], "--p6-w-scale")) return p6_w_scale(argv[2]);
    if (argc == 2 && !strcmp(argv[1], "--p6-branches")) return p6_comparison_branches();
    if (argc == 2 && !strcmp(argv[1], "--p6-compare")) return p6_comparison_driver();
    if (argc == 2 && !strcmp(argv[1], "--p6-w-resume")) return p6_w_history();
    if (argc == 2 && !strcmp(argv[1], "--p6-live")) return p6_live_driver();
    if (argc == 2 && !strcmp(argv[1], "--p6-range-evidence")) {
        p6_range_evidence = true;
        return p6_live_driver();
    }
    if (argc == 2 && !strcmp(argv[1], "--p6-life-history")) return p6_life_history(false);
    if (argc == 2 && !strcmp(argv[1], "--p6-append-history")) return p6_life_history(true);
    if (argc == 2 && !strcmp(argv[1], "--p6-io-resources")) { int rc=p6_io_resources();return rc ? rc:p6_padding_probe(); }
    if (argc == 2 && !strcmp(argv[1], "--p6-padding-probe")) return p6_padding_probe();
    if (argc != 1) return pgwt_p3_baseline_main(argc, argv);
    setvbuf(stdin, NULL, _IONBF, 0);
    setvbuf(stdout, NULL, _IONBF, 0);
    unsigned char header[114];
    for (;;) {
        size_t got = fread(header, 1, sizeof(header), stdin);
        if (!got && feof(stdin)) return ferror(stdout) ? 2 : 0;
        if (got != sizeof(header) || header[1] > 1) return 2;
        uint64_t fields[14];
        for (unsigned i = 0; i < 14; ++i) fields[i] = get64(header + 2 + 8*i);
        uint64_t length = fields[1], nw = fields[12], ns = fields[13];
        if (length > SIZE_MAX || !nw || nw > SIZE_MAX / sizeof(pgwt_a_window) || ns > SIZE_MAX - 1) return 2;
        char *name = malloc((size_t)ns + 1);
        pgwt_a_window *windows = calloc((size_t)nw, sizeof(*windows));
        unsigned char *input = length ? malloc((size_t)length) : NULL;
        if (!name || !windows || (length && !input)) return 2;
        if (fread(name, 1, (size_t)ns, stdin) != ns) return 2;
        name[ns] = 0;
        for (size_t i = 0; i < nw; ++i) {
            unsigned char w[17];
            if (fread(w, 1, sizeof(w), stdin) != sizeof(w) || w[0] > 1) return 2;
            windows[i] = (pgwt_a_window){w[0] != 0, get64(w + 1), get64(w + 9)};
        }
        if (length && fread(input, 1, (size_t)length, stdin) != length) return 2;
        uint64_t before = hash_bytes(1, input, (size_t)length);
        pgwt_stream_result stream;
        reached = false;
        if (pgwt_stream_validate(input, (size_t)length,
                (pgwt_stream_writer){(pgwt_stream_close)header[0], header[1] != 0, fields[0]}, &stream)) return 2;
        uint64_t saved = stream_hash(&stream);
        memset(visits, 0, sizeof(visits));
        memset(life_work, 0, sizeof(life_work));
        accountant account = {0};
        p6_limit_used = 0;
        account.limit = (size_t)fields[2];
        account.alloc_at = (size_t)fields[3];
        account.code = -(int)fields[10];
        if (account.code < -5 || account.code > -1) return 2;
        account.fail[SINK] = fields[4];
        account.fail[RAW] = fields[5];
        account.fail[SOURCE] = fields[6];
        account.fail[FEED] = fields[7];
        account.fail[SESSION] = fields[8];
        account.fail[JSON] = fields[9];
        pgwt_accounting_memory memory = {&account, p6_accounted_alloc, accounted_release};
        adapter *a = NULL;
        int rc = memory.alloc(memory.ctx, sizeof(*a), (void **)&a);
        bool identity = true;
        if (!rc) {
            memset(a, 0, sizeof(*a));
            a->identity = true;
            a->raw.w_unchanged = true;
            a->raw.memory = a->output.memory = memory;
            rc = session_open(&a->prepared, memory, &stream);
            if (!rc) rc = p6_evaluate(a, &stream, windows, (size_t)nw, name);
            identity = a->identity;
        }
        bool nonmutation = before == hash_bytes(1, input, (size_t)length) &&
            saved == stream_hash(&stream) && (!a || a->raw.w_unchanged);
        bool inspection = fields[11] == 1 && !rc;
        if (!inspection && a) {
            int closed = session_close(&a->prepared);
            if (!rc) rc = closed;
        }
        if (rc == -1) fprintf(stderr, "RESOURCE_LIMIT limit=%zu used=%zu requested=%zu\n",
                              account.limit, p6_limit_used, account.requested);
        const char *exec = execution(rc);
        if (!exec) return 2;
        printf("{\"exec\":\"%s\",\"result\":", exec);
        bool published = !rc && a && a->output.p;
        if (published) fputs((const char *)a->output.p, stdout);
        else fputs("null", stdout);
        fputs(",\"prepared\":", stdout);
        if (inspection) {
            if (inspect(&a->prepared)) return 2;
        } else fputs("null", stdout);
        if (a) {
            if (session_close(&a->prepared)) return 2;
            buffer_free(&a->output);
            memory.release(memory.ctx, a, sizeof(*a));
        }
        printf(",\"checks\":{\"input_unchanged\":%s,\"source_identity_preserved\":%s,"
               "\"refusal_has_no_payload\":%s},\"stats\":{\"used\":%zu,\"peak\":%zu,\"allocations\":%zu,\"calls\":[",
               nonmutation ? "true" : "false", identity ? "true" : "false",
               (!rc || !published) ? "true" : "false", account.used, account.peak, account.allocations);
        for (unsigned i = 0; i < 6; ++i) printf("%s%" PRIu64, i ? "," : "", account.calls[i]);
        printf("],\"visits\":[%" PRIu64 ",%" PRIu64 ",%" PRIu64 "],\"mutant_reached\":%s,\"identities\":[",
               visits[0], visits[1], visits[2], reached ? "true" : "false");
        for (size_t i = 0; i < stream.lifetime_count; ++i) {
            const pgwt_stream_lifetime *life = &stream.lifetimes[i];
            printf("%s{\"pid\":%" PRIu32 ",\"lifetime_index\":%zu,\"exit_stamp\":",
                   i ? "," : "", life->pid, life->lifetime_index);
            if (life->has_exit) printf("%" PRIu64, life->exit_stamp);
            else fputs("null", stdout);
            fputc('}', stdout);
        }
        fputs("]}}\n", stdout);
        pgwt_stream_result_free(&stream);
        free(input);
        free(name);
        free(windows);
        if (account.used || account.bad_release || ferror(stdout)) return 2;
    }
}
