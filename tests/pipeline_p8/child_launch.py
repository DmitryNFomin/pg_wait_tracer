#!/usr/bin/env python3
"""One exec trampoline for P8 and every imported lifecycle subprocess.

Reset before target exec (no preexec_fn, including in threaded lifecycles).
A ready/go handshake records the normalized child before even short commands
can disappear. Target programs may subsequently install their own handlers.
"""
import json
import os
from pathlib import Path
import resource
import signal
import sys

SIGNALS=(signal.SIGINT,signal.SIGQUIT,signal.SIGTERM)


def normalize_self(handler):
    # Called before config files, locks, evidence directories or children exist.
    # Install cancellation handlers while signals remain blocked, then unblock.
    for sig in SIGNALS:
        signal.signal(sig,handler)
    signal.pthread_sigmask(signal.SIG_SETMASK,[])
    if signal.pthread_sigmask(signal.SIG_BLOCK,[]) or any(signal.getsignal(s)!=handler for s in SIGNALS):
        raise RuntimeError('cannot establish harness signal ownership')


def state(pid=None):
    pid=pid or os.getpid()
    root=Path('/proc',str(pid))
    if root.exists():
        status=dict(line.split(':',1) for line in (root/'status').read_text().splitlines() if ':' in line)
        limits=(root/'limits').read_text().splitlines()
        locked=next(line.split()[3:5] for line in limits if line.startswith('Max locked memory'))
        memlock=[resource.RLIM_INFINITY if v=='unlimited' else int(v) for v in locked]
        return dict(SigIgn=status['SigIgn'].strip(),SigBlk=status['SigBlk'].strip(),
            nice=os.getpriority(os.PRIO_PROCESS,pid),RLIMIT_MEMLOCK=memlock,
            cpu_affinity=sorted(os.sched_getaffinity(pid)),cgroup=(root/'cgroup').read_text().splitlines(),
            umask=status['Umask'].strip(),proc_start_ticks=int((root/'stat').read_text().rsplit(')',1)[1].split()[19]))
    # Portable self-test evidence only; Linux qualification requires /proc.
    mask=signal.pthread_sigmask(signal.SIG_BLOCK,[])
    ignored=sum(1<<(s-1) for s in signal.valid_signals() if signal.getsignal(s)==signal.SIG_IGN)
    old=os.umask(0);os.umask(old)
    return dict(SigIgn=f'{ignored:016x}',SigBlk=f'{sum(1<<(s-1) for s in mask):016x}',
        nice=os.getpriority(os.PRIO_PROCESS,pid),RLIMIT_MEMLOCK=list(resource.getrlimit(resource.RLIMIT_MEMLOCK)),
        cpu_affinity='UNAVAILABLE on portable host',cgroup='UNAVAILABLE on portable host',umask=f'{old:04o}',proc_start_ticks=None)


def main():
    ready,go=map(int,sys.argv[1:3])
    for sig in SIGNALS:
        signal.signal(sig,signal.SIG_DFL)
    signal.pthread_sigmask(signal.SIG_SETMASK,[])
    evidence=state()
    os.write(ready,(json.dumps(evidence)+'\n').encode())
    os.close(ready)
    if os.read(go,1)!=b'G':
        return 125
    os.close(go)
    command=sys.argv[3:]
    os.execvpe(command[0],command,os.environ)


if __name__=='__main__':
    sys.exit(main())
