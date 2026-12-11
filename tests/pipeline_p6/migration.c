/* Test-only original-four-entry-point differential. The native scale recipes
 * supply their actual complete cursors, including replacement generations.
 * Private files compare every typed W/A field, source sequence and JSON byte;
 * neither hashes nor the retained implementation supply expected answers. */
int pgwt_previous_waits_evaluate(const pgwt_waits_input *,pgwt_waits_cursor *,
    const pgwt_waits_memory *,const pgwt_waits_sink *,pgwt_waits_result *);
int pgwt_previous_accounting_wake(pgwt_waits_cursor *,const pgwt_accounting_memory *,pgwt_a_wake *);
int pgwt_previous_accounting_prepare(const pgwt_waits_input *,pgwt_waits_cursor *,const pgwt_a_waits *,
    const pgwt_accounting_memory *,const pgwt_a_sink *,pgwt_waits_result *);
int pgwt_previous_accounting_query(pgwt_stream_reason,const pgwt_a_wake *,pgwt_a_cursor *,
    pgwt_a_window,const char *,uint64_t,const pgwt_accounting_memory *,const pgwt_a_json *);
static bool p6_migration_control_reached;
void pgwt_p6_migration_control_reached(void) { p6_migration_control_reached=true; }
typedef struct {
    pgwt_waits_cursor *raw;
    pgwt_waits_input input;
    pgwt_waits_memory memory;
    bool previous;
} p6_migration_feed;
static bool p6_migration_input_equal(pgwt_waits_input a,pgwt_waits_input b)
{
    return a.upstream==b.upstream && a.source_token==b.source_token && a.has_lifetime==b.has_lifetime &&
        a.pid==b.pid && a.lifetime_index==b.lifetime_index && a.stop==b.stop &&
        a.exit_stamp.present==b.exit_stamp.present && (!a.exit_stamp.present || a.exit_stamp.value==b.exit_stamp.value);
}
static int p6_migration_waits(void *ctx,const pgwt_waits_sink *sink,pgwt_waits_result *result)
{
    p6_migration_feed *feed=ctx;
    return feed->previous ? pgwt_previous_waits_evaluate(&feed->input,feed->raw,&feed->memory,sink,result):
        pgwt_waits_evaluate(&feed->input,feed->raw,&feed->memory,sink,result);
}
static int p6_migration_write(void *ctx,const unsigned char *data,size_t size)
{ return fwrite(data,1,size,ctx)==size ? 0:-3; }
static int p6_migration_w_emit(void *ctx,pgwt_waits_action action,const pgwt_waits_observation *observation)
{
    p6_replay_size *size=ctx;
    p6_hash_number(size,action);
    pgwt_a_item item={0};item.tag=PGWT_A_OBSERVATION;item.id=observation->id;
    item.value.observation=*observation;
    return p6_measured_replay(size,&item);
}
static int p6_migration_one(pgwt_waits_cursor *raw,const pgwt_life_cut *cut,bool previous,
                            FILE *file,uint64_t *N)
{
    accountant account={0};account.limit=(size_t)1073741824;account.alloc_at=SIZE_MAX;account.code=-5;
    for (unsigned k=0;k<6;++k) account.fail[k]=UINT64_MAX;
    pgwt_accounting_memory memory={&account,accounted_alloc,accounted_release};
    p6_migration_feed feed={raw,{PGWT_STREAM_VALID,cut,true,7,0,cut->W,cut->exit_stamp},memory,previous};
    pgwt_waits_input saved_input=feed.input;
    pgwt_waits_cursor saved_cursor=*raw;
    pgwt_waits_result result={0};
    p6_replay_size size={0};size.capture=file;
    pgwt_waits_sink ws={&size,p6_migration_w_emit};
    int rc=p6_migration_waits(&feed,&ws,&result);
    if (!rc && (result.verdict!=PGWT_STREAM_VALID || result.source_token!=cut)) rc=-4;
    session prepared={0};
    if (!rc) rc=session_open(&prepared,memory,cut);
    pgwt_a_waits waits={&feed,p6_migration_waits};pgwt_a_sink sink={&prepared,session_emit};
    if (!rc) rc=previous ? pgwt_previous_accounting_prepare(&feed.input,raw,&waits,&memory,&sink,&result):
        pgwt_accounting_prepare(&feed.input,raw,&waits,&memory,&sink,&result);
    if (!rc && (result.verdict!=PGWT_STREAM_VALID || result.source_token!=cut)) rc=-4;
    pgwt_a_cursor cursor={&prepared,session_rewind,session_next};
    if (!rc) rc=cursor.rewind(cursor.ctx);
    while (!rc) {
        pgwt_a_item item;bool eof=false;rc=cursor.next(cursor.ctx,&item,&eof);
        if (rc || eof) break;
        if (item.tag==PGWT_A_LIFE && item.value.life.input.source_token!=cut) { rc=-4;break; }
        rc=p6_measured_replay(&size,&item);
    }
    /* Scale recipes use absent run wake statistics. Exercise the wake entry
     * with the same run-stop facts, using separate unmodified raw transport. */
    pgwt_stream_record run[2]={{0}};run[0].kind=73;run[0].flags=16;
    run[1].kind=78;run[1].flags=16;run[1].ts=run[1].end=run[1].pre1=cut->W;
    raw_cursor run_raw={0};run_raw.memory=memory;run_raw.records=run;run_raw.n=2;
    pgwt_waits_cursor run_cursor={&run_raw,raw_rewind,raw_next};pgwt_a_wake wake={0};
    if (!rc) rc=previous ? pgwt_previous_accounting_wake(&run_cursor,&memory,&wake):
        pgwt_accounting_wake(&run_cursor,&memory,&wake);
    p6_hash_string(&size,wake.state);p6_hash_option(&size,wake.value);p6_hash_number(&size,wake.downward_bias);
    uint64_t trailing=cut->W>UINT64_C(60000000000) ? cut->W-UINT64_C(60000000000):0;
    pgwt_a_window windows[]={{true,0,cut->W},{true,trailing,cut->W},
        {true,cut->W,UINT64_MAX},{false,0,0}};
    pgwt_a_json json={file,p6_migration_write};
    for (unsigned i=0;i<sizeof(windows)/sizeof(*windows) && !rc;++i)
        rc=previous ? pgwt_previous_accounting_query(PGWT_STREAM_VALID,&wake,&cursor,windows[i],
            "native-migration",i,&memory,&json):pgwt_accounting_query(PGWT_STREAM_VALID,&wake,&cursor,
            windows[i],"native-migration",i,&memory,&json);
    if (!rc) rc=raw->rewind(raw->ctx);
    *N=0;
    while (!rc) {
        pgwt_stream_record record;uint64_t ordinal;bool eof=false;
        rc=raw->next(raw->ctx,&record,&ordinal,&eof);
        if (rc || eof) break;
        ++*N;
    }
    int closed=session_close(&prepared);if (!rc) rc=closed;
    if (!rc && (account.used || account.bad_release || size.error ||
            !p6_migration_input_equal(saved_input,feed.input) || raw->ctx!=saved_cursor.ctx ||
            raw->rewind!=saved_cursor.rewind || raw->next!=saved_cursor.next)) rc=size.error ? size.error:-4;
    return rc;
}
static int p6_migration_check(pgwt_waits_cursor *raw,const pgwt_life_cut *cut)
{
    FILE *old=tmpfile(),*now=tmpfile();
    if (!old || !now) { if (old) fclose(old);if (now) fclose(now);return -3; }
    uint64_t n[2]={0},bytes_compared=0;
    p6_migration_control_reached=false;
    int a=p6_migration_one(raw,cut,true,old,&n[0]);
    int b=p6_migration_one(raw,cut,false,now,&n[1]);
    int rc=a ? a:b;
    bool equal=!a && !b && n[0]==n[1];
    if (!rc && (fseek(old,0,SEEK_SET) || fseek(now,0,SEEK_SET))) rc=-3;
    unsigned char left[65536],right[65536];
    while (!rc && equal) {
        size_t x=fread(left,1,sizeof(left),old),y=fread(right,1,sizeof(right),now);
        if (ferror(old) || ferror(now)) { rc=-3;break; }
        if (x!=y || memcmp(left,right,x)) { equal=false;break; }
        if (p6_migration_capture && fwrite(left,1,x,p6_migration_capture)!=x) { rc=-3;break; }
        bytes_compared+=x;
        if (!x) break;
    }
    if (!equal && !rc) rc=-4;
    int old_closed=fclose(old),now_closed=fclose(now);
    bool cleanup=!old_closed && !now_closed;
    if (!cleanup && !rc) rc=-3;
    fprintf(p6_migration_metrics,"{\"N\":%" PRIu64 ",\"old_exec\":%d,\"new_exec\":%d,"
        "\"equal\":%s,\"bytes\":%" PRIu64 ",\"control_reached\":%s,\"cleanup\":%s}\n",n[0],a,b,
        equal ? "true":"false",bytes_compared,p6_migration_control_reached ? "true":"false",cleanup ? "true":"false");
    return rc;
}
