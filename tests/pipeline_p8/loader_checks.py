"""Execute the actual loader callbacks with traced, non-kernel syscalls.

Every BPF call in the extracted code goes through these stubs. The trace is an
independent record of calls, including outer lookups that themselves raise the
EL8 audit counter. No BPF syscall or libbpf runtime runs on the Mac.
"""
import json
import os
from pathlib import Path
import shlex
import subprocess

ROOT=Path(__file__).resolve().parents[2]

PREAMBLE=r'''
#define _GNU_SOURCE
#define _DARWIN_C_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
#include <unistd.h>
#include "pure_capture_checkpoint.h"
#include <linux/bpf.h>
static unsigned p8_ncpu=2,p8_nprograms=1,p8_cpu_ids[256]={0,3},p8_cpu_rank[256];
static unsigned p8_identity_status,p8_identity_checked,p8_barrier_inventory_status;
static unsigned p8_installed_ring[256],p8_barrier_ring,p8_no_barrier;
static int p8_barrier_outer=10,sync_audit_fd=20;
static unsigned long p8_barrier_ns,p8_fsync_ns,p8_directory_ns,p8_drain_wait_ns;
static unsigned long p8_evidence_ns,p8_encode_write_ns;
static uint64_t p8_phase_stamp,p8_reader_errors,werr;
static int p8_counter_loaded[9];
static FILE *o;
static int p8_dir=-1;
static const char *p8_path="unused";
static pthread_mutex_t p8_drain_mutex=PTHREAD_MUTEX_INITIALIZER;
static struct { int fd; unsigned size; unsigned long *producer,*consumer; } mr[256]={{11,4096,NULL,NULL},{12,4096,NULL,NULL}};
static struct { int *bp; unsigned id; } p8_programs[1]={{NULL,31}};
static unsigned installed[256],ring_ids[2]={101,102};
static unsigned long audit_counter;
static unsigned mode,comma;
static void event(const char *name,unsigned a,unsigned b,int rc)
{
    printf("%s[\"%s\",%u,%u,%d]",comma ? ",":"",name,a,b,rc);
    comma=1;
}
static unsigned long mono_ns(void) { event("sys.clock",0,0,0); return 1; }
static int p8_now(clockid_t id,uint64_t *out) { (void)id; *out=mono_ns(); return 0; }
static pgwt_waits_optional p8_counter(uint32_t id,unsigned c) { (void)id; (void)c; return (pgwt_waits_optional){true,0}; }
static pgwt_waits_optional p8_setting(unsigned c) { (void)c; return (pgwt_waits_optional){true,0}; }
static unsigned p8_possible_identity(void) { return mode==8 ? 2:mode==9 ? 1:0; }
static int p8_verify(int fd) { (void)fd; return 0; }
static int bpf_program__fd(int *p) { (void)p; return 30; }
static int bpf_obj_get_info_by_fd(int fd,void *out,unsigned *size)
{
    event("sys.info",(unsigned)fd,0,0);
    if (fd==30) {
        struct bpf_prog_info *p=out;
        memset(p,0,sizeof *p);
        p->id=mode==7 ? 32:31;
        return mode==6 ? -1:0;
    }
    struct bpf_map_info *p=out;
    memset(p,0,sizeof *p);
    *size=sizeof *p;
    if (fd==10) { p->max_entries=mode==5 ? 1:256; return mode==4 ? -1:0; }
    unsigned i=(unsigned)(fd-11);
    if (i>=2) return -1;
    p->id=ring_ids[i]; p->type=mode==3 ? 0:BPF_MAP_TYPE_RINGBUF;
    p->max_entries=mode==2 ? 8192:4096;
    return mode==1 ? -1:0;
}
static int bpf_map_lookup_elem(int fd,const void *key,void *out)
{
    if (fd==p8_barrier_outer) {
        event("outer.lookup",*(const unsigned *)key,0,0);
        ++audit_counter; /* EL8: lookup itself supplies a grace period. */
        *(unsigned *)out=installed[*(const unsigned *)key];
        return 0;
    }
    if (fd!=sync_audit_fd) return -1;
    event("audit.read",0,0,0);
    *(unsigned long *)out=audit_counter;
    return 0;
}
static int bpf_map_update_elem(int fd,const void *key,const void *value,unsigned long long flags)
{
    (void)flags;
    if (fd!=p8_barrier_outer) return -1;
    event("outer.update",*(const unsigned *)key,0,0);
    installed[*(const unsigned *)key]=ring_ids[*(const int *)value-11];
    ++audit_counter;
    return 0;
}
'''
MAIN=r'''
int main(int argc,char **argv)
{
    if (argc!=3) return 2;
    p8_no_barrier=(unsigned)atoi(argv[1]);
    unsigned requested_mode=(unsigned)atoi(argv[2]);
    printf("{\"trace\":[");
    event("attach.begin",0,0,0);
    for (unsigned i=0;i<p8_ncpu;++i) {
        if (bpf_map_update_elem(p8_barrier_outer,&p8_cpu_ids[i],&mr[i].fd,0)) return 3;
    }
    if (p8_ring_identity(true,false)) return 3;
    event("attach.end",0,0,0);
    /* A privileged writer changes the actual outer binding, not the held FD. */
    if (requested_mode==11 || requested_mode==12) {
        unsigned key=p8_cpu_ids[requested_mode==11 ? 1:0];
        installed[key]=999;
        event("external.rebind",key,999,0);
    }
    pgwt_waits_optional before={false,0},after={false,0};
    event("quiescence.begin",p8_no_barrier,0,0);
    if (p8_sample(NULL,PGWT_CP_AUDIT,0,0,&before)) return 3;
    if (before.present && !p8_operation(NULL,PGWT_CP_BARRIER)) {
        if (p8_sample(NULL,PGWT_CP_AUDIT,0,1,&after)) return 3;
    }
    event("quiescence.end",p8_no_barrier,0,0);
    if (requested_mode==13) {
        installed[p8_cpu_ids[0]]=999;
        event("external.rebind",p8_cpu_ids[0],999,0);
    }
    mode=requested_mode;
    if (mode==10) ring_ids[1]=999;
    unsigned status=0;
    if (p8_inventory(NULL,&status)) return 3;
    mode=0;
    event("final.stop",0,0,0);
    unsigned final=p8_ring_identity(false,true);
    printf("],\"status\":%u,\"final\":%u,\"before\":%llu,\"after\":%llu}\n",status,final,
           (unsigned long long)before.value,(unsigned long long)after.value);
    return 0;
}
'''


def extract(source):
    def between(start,end):
        a=source.index(start)
        return source[a:source.index(end,a)]
    return (between('static unsigned p8_ring_identity(', 'static int p8_write(')+
            between('static int p8_operation(', 'static int p8_drain('))


def binding_check(answer,mode,negative):
    if mode not in (11,12,13):
        return
    # r5: inventory cannot see external rebinding during recording; final stop
    # sees it unless the barrier has since rewritten that particular slot.
    want=0 if mode==12 and not negative else 2
    if answer['status']!=0:
        raise AssertionError('final-stop-binding: inventory must remain OK during recording')
    if answer['final']!=want:
        raise AssertionError(f'final-stop-binding: FINAL_RING_IDENTITY expected={want} actual={answer["final"]} mode={mode} negative={negative}')


def gate(work,trace_check,error_type):
    source=(ROOT/'src/pure_capture_loader.c').read_text()
    edits=[
        ('outer-lookup-barrier','audit-update-only',
         '    int rc=bpf_map_update_elem(p8_barrier_outer,&key,&inner,BPF_ANY);',
         '    unsigned current=0;\n    if (bpf_map_lookup_elem(p8_barrier_outer,&key,&current)) return -1;\n    int rc=bpf_map_update_elem(p8_barrier_outer,&key,&inner,BPF_ANY);'),
        ('outer-lookup-inventory','no-outer-lookup-recording',
         '    *status=p8_ring_identity(false,false);',
         '    unsigned key=p8_cpu_ids[0],current=0;\n    if (bpf_map_lookup_elem(p8_barrier_outer,&key,&current)) return -1;\n    *status=p8_ring_identity(false,false);'),
        ('negative-still-quiesces','negative-omits-quiescence',
         'if (p8_no_barrier)', 'if (false && p8_no_barrier)'),
        ('final-stop-binding-omitted','final-stop-binding',
         'if (attach || final_stop)', 'if (attach)'),
    ]
    results=[]
    for name,assertion,old,new in [('baseline','',None,None),*edits]:
        changed=source
        if old is not None:
            count=source.count(old)
            if count!=(2 if name=='negative-still-quiesces' else 1):
                raise error_type('INVALID loader edit '+name+' count='+str(count))
            changed=source.replace(old,new)
            if name=='final-stop-binding-omitted':
                # Keep the exact if(attach) mutant warning-free without
                # weakening compiler flags: final_stop is deliberately unused.
                signature='static unsigned p8_ring_identity(bool attach,bool final_stop)\n{'
                changed=changed.replace(signature,signature+'\n    (void)final_stop;')
        directory=work/('loader-'+name)
        directory.mkdir()
        code=directory/'loader.c'
        code.write_text(PREAMBLE+extract(changed)+MAIN)
        command=shlex.split(os.environ.get('CC','clang'))+[
            '-std=c11','-Wall','-Wextra','-Werror','-pedantic','-pthread',
            '-I'+str(ROOT/'src'),'-I'+str(ROOT/'tests/pipeline_p8/stubs'),
            '-include',str(ROOT/'tests/pipeline_p8/stubs/platform.h'),
            *shlex.split(os.environ.get('CFLAGS','')),str(code),'-o',str(directory/'loader')]
        built=subprocess.run(command,capture_output=True,text=True,timeout=90)
        if built.returncode or built.stderr:
            raise error_type('INVALID loader build '+name+' '+built.stderr)
        modes=range(14) if name=='baseline' else (11,12,13) if name=='final-stop-binding-omitted' else [0]
        caught=False
        for negative in (0,1):
            for mode in modes:
                proc=subprocess.run([str(directory/'loader'),str(negative),str(mode)],capture_output=True,text=True,timeout=30)
                if proc.returncode or proc.stderr:
                    raise error_type('INVALID loader execution '+name+' '+proc.stderr)
                answer=json.loads(proc.stdout)
                try:
                    trace_check(answer,b'')
                    binding_check(answer,mode,negative)
                except AssertionError as error:
                    if name=='baseline' or str(error).split(':')[0]!=assertion:
                        raise
                    caught=True
                    print(f'MUTANT_TRACE {name} FAIL {error}',flush=True)
                else:
                    if name=='baseline':
                        want=0 if mode==0 or mode>=11 else 1 if mode in (1,4,6,9) else 2
                        if answer['status']!=want or (mode<11 and answer['final']!=(2 if mode==10 else 0)):
                            raise AssertionError('loader inventory guard '+str((mode,answer)))
                        if mode==0 and (answer['after']-answer['before']!=(0 if negative else 1)):
                            raise AssertionError('loader audit intervention')
                        if mode==0:
                            print(f'LOADER_TRACE negative={negative} '+json.dumps(answer['trace'],separators=(',',':')),flush=True)
                        if mode>=11:
                            print(f'LOADER_BINDING mode={mode} negative={negative} inventory={answer["status"]} FINAL_RING_IDENTITY={answer["final"]} '+json.dumps(answer['trace'],separators=(',',':')),flush=True)
        if name!='baseline':
            if not caught:
                raise AssertionError('loader mutant survived '+name)
            results.append('KILLED')
            print(f'MUTANT {name} KILLED assertion={assertion} execution=SUCCESS',flush=True)
    print('LOADER_OPERATIONS PASS positive=update-only negative=no-syscalls inventory_guards=10 binding_modes=3 outer_calls=ALL',flush=True)
    return results
