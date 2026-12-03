"""Hostile detached-launch regression, portable except /proc state evidence."""
import json
import os
from pathlib import Path
import shlex
import shutil
import signal
import sys
import time


def probe(directory,launches,stop,inherited):
    directory.mkdir(exist_ok=True)
    if int(inherited['SigIgn'],16)&6!=6 or int(inherited['SigBlk'],16)&6!=6:
        raise AssertionError('hostile launcher did not supply ignored/blocked INT+QUIT')
    (directory/'inherited.json').write_text(json.dumps(inherited))
    code='''import pathlib,signal,sys,time
out=pathlib.Path(sys.argv[1])
def stop(sig,frame):
    (out/'graceful').write_text(str(sig))
    sys.exit(0)
signal.signal(signal.SIGINT,stop)
(out/'child-ready').write_text(str(__import__('os').getpid()))
while True: time.sleep(.01)
'''
    launches.directory=directory
    child=launches.Popen([sys.executable,'-B','-c',code,str(directory)],start_new_session=True)
    try:
        until=time.monotonic()+10
        while not (directory/'child-ready').exists():
            if child.poll() is not None or time.monotonic()>=until:
                raise AssertionError('signal regression child startup')
            time.sleep(.01)
        (directory/'ready').write_text(json.dumps(dict(harness=os.getpid(),child=child.pid)))
        while True:
            time.sleep(.01)
    except KeyboardInterrupt as error:
        (directory/'harness-stop').write_text(str(error))
    finally:
        stop(child)
    if child.returncode!=0 or not (directory/'graceful').exists():
        raise AssertionError('signal regression graceful child stop')
    try:
        os.kill(child.pid,0)
    except ProcessLookupError:
        pass
    else:
        raise AssertionError('signal regression child remains')
    (directory/'clean').write_text('graceful child exit=0; wait/reap; pid absent\n')
    return 0


def regression(launches,harness):
    for stop_signal in (signal.SIGTERM,signal.SIGINT):
        regression_signal(launches,harness,stop_signal)


def regression_signal(launches,harness,stop_signal):
    import tempfile
    with tempfile.TemporaryDirectory(prefix='p8-signal-regression-') as tmp:
        root=Path(tmp)
        # The fixture acts as the external operator: ignored AND blocked INT/
        # QUIT survive exec. The actual harness must normalize them itself.
        argv=[sys.executable,'-B',str(harness),'--signal-probe',str(root)]
        if shutil.which('setsid'):
            detached=['setsid','nohup',*argv]
            mode='setsid nohup'
        else:
            # Darwin has setsid(2), but no setsid CLI. Same system call/execs;
            # the Linux branch above exercises the exact failed shell launcher.
            detached=[sys.executable,'-B',str(Path(__file__)),'--setsid','nohup',*argv]
            mode='setsid(2) nohup portable'
        shell=shlex.join(detached)+' >'+shlex.quote(str(root/'probe.log'))+' 2>&1 < /dev/null & wait $!'
        launcher=launches.Popen([sys.executable,'-B',str(Path(__file__)),'--hostile',shell])
        identity=None
        try:
            until=time.monotonic()+15
            while not (root/'ready').exists():
                if launcher.poll() is not None or time.monotonic()>=until:
                    raise AssertionError('hostile-launch harness startup: '+(root/'probe.log').read_text())
                time.sleep(.01)
            identity=json.loads((root/'ready').read_text())
            os.kill(identity['harness'],stop_signal)
            launcher.wait(timeout=15)
            if launcher.returncode or not (root/'clean').exists():
                raise AssertionError('hostile-launch cleanup: '+(root/'probe.log').read_text())
            if (root/'harness-stop').read_text()!='signal '+str(int(stop_signal)):
                raise AssertionError('hostile-launch signal was not handled by harness')
            records=[json.loads(line) for line in (root/'processes.jsonl').read_text().splitlines()]
            if not records or any(int(r['SigBlk'],16) or int(r['SigIgn'],16)&6 for r in records):
                raise AssertionError('hostile-launch child signal evidence')
            print('SIGNAL_REGRESSION PASS launcher='+mode+' ignored=INT,QUIT blocked=INT,QUIT signal='+stop_signal.name+' stop=graceful cleanup=verified children='+str(len(records)))
        finally:
            if launcher.poll() is None:
                if identity:
                    for pid in (identity['child'],identity['harness']):
                        try: os.kill(pid,signal.SIGKILL)
                        except ProcessLookupError: pass
                launcher.kill();launcher.wait()


if __name__=='__main__':
    if sys.argv[1]=='--hostile':
        for sig in (signal.SIGINT,signal.SIGQUIT):
            signal.signal(sig,signal.SIG_IGN)
        signal.pthread_sigmask(signal.SIG_BLOCK,[signal.SIGINT,signal.SIGQUIT])
        os.execl('/bin/sh','sh','-c',sys.argv[2])
    if sys.argv[1]=='--setsid':
        os.setsid()
        os.execvp(sys.argv[2],sys.argv[2:])
