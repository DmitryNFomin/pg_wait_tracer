"""Subprocess facade: all P8/L launch paths use the same exec trampoline."""
import json
import os
from pathlib import Path
import select
import signal
import subprocess as original
import sys
import time

import child_launch


class Launches:
    def __init__(self,directory=None):
        self.directory=directory
        self.records=[]

    def __getattr__(self,name):
        return getattr(original,name)

    def Popen(self,args,**kwargs):
        if isinstance(args,(str,bytes)) or kwargs.get('shell') or kwargs.get('preexec_fn') or kwargs.get('executable'):
            raise ValueError('explicit argv without shell/preexec/executable required')
        launch_deadline=kwargs.pop('launch_deadline',None)
        kwargs.setdefault('start_new_session',True)
        ready_r,ready_w=os.pipe()
        go_r,go_w=os.pipe()
        process=None
        try:
            pass_fds=tuple(kwargs.pop('pass_fds',()))+(ready_w,go_r)
            command=[sys.executable,'-B',str(Path(__file__).with_name('child_launch.py')),str(ready_w),str(go_r),*map(str,args)]
            process=original.Popen(command,pass_fds=pass_fds,**kwargs)
            os.close(ready_w);ready_w=None
            os.close(go_r);go_r=None
            wait=10 if launch_deadline is None else min(10,max(0,launch_deadline-time.monotonic()))
            if not select.select([ready_r],[],[],wait)[0]:
                raise original.TimeoutExpired(args,wait)
            with os.fdopen(ready_r) as incoming:
                ready_r=None
                record=json.loads(incoming.readline())
            forbidden=sum(1<<(s-1) for s in child_launch.SIGNALS)
            if int(record['SigIgn'],16)&forbidden or int(record['SigBlk'],16):
                raise RuntimeError('child ignored termination signal or nonempty signal mask')
            record.update(pid=process.pid,role='normalized-exec',command=list(map(str,args)),event='child_exec',mono_ns=time.monotonic_ns())
            self.records.append(record)
            if self.directory:
                directory=self.directory() if callable(self.directory) else self.directory
                with (Path(directory)/'processes.jsonl').open('a') as log:
                    log.write(json.dumps(record,sort_keys=True)+'\n')
            os.write(go_w,b'G')
            return process
        except BaseException:
            if process is not None:
                process.kill();process.wait()
            raise
        finally:
            for fd in (ready_r,ready_w,go_r,go_w):
                if fd is not None:
                    os.close(fd)

    def run(self,args,*,input=None,capture_output=False,timeout=None,check=False,**kwargs):
        if input is not None:
            if 'stdin' in kwargs:
                raise ValueError('stdin and input cannot both be supplied')
            kwargs['stdin']=original.PIPE
        if capture_output:
            if 'stdout' in kwargs or 'stderr' in kwargs:
                raise ValueError('capture_output conflicts with stdout/stderr')
            kwargs.update(stdout=original.PIPE,stderr=original.PIPE)
        with self.Popen(args,**kwargs) as process:
            try:
                stdout,stderr=process.communicate(input,timeout=timeout)
            except BaseException:
                try: os.killpg(process.pid,signal.SIGKILL)
                except ProcessLookupError: pass
                process.communicate()
                raise
            completed=original.CompletedProcess(args,process.returncode,stdout,stderr)
            if check:
                completed.check_returncode()
            return completed


def attach(life,h,launches):
    # Replace module references, never mutate stdlib subprocess or L's source.
    # The same facade covers run.py plus each of its three imported modules.
    launches.directory=lambda:h.directory
    life.subprocess=launches
    for name in ('workloads','scan','controls'):
        module=sys.modules.get(name)
        if module is not None and hasattr(module,'subprocess'):
            module.subprocess=launches

    previous=life.record_process
    def recorded(directory,pid,role):
        previous(directory,pid,role)
        try:
            record=child_launch.state(pid,at_exit=True)
        except (FileNotFoundError,ProcessLookupError):
            return
        record.update(pid=pid,role=role,event='child_observed',mono_ns=time.monotonic_ns())
        with (Path(directory)/'processes.jsonl').open('a') as log:
            log.write(json.dumps(record,sort_keys=True)+'\n')
    life.record_process=recorded
    workloads=sys.modules.get('workloads')
    if workloads is not None:
        workloads.record_process=recorded
