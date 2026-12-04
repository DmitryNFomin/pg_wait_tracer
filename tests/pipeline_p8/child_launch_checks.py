"""Portable /proc fixtures for disappearing child evidence, never launch defaults."""
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

import child_launch
import children


def self_test():
    status='State:\tR (running)\nSigIgn:\t0000000000000000\nSigBlk:\t0000000000000000\nUmask:\t0022\n'
    with tempfile.TemporaryDirectory(prefix='p8-child-exit-') as tmp:
        root=Path(tmp)

        def fixture(state='R',flags=0):
            fields=[state]+['0']*19
            fields[6]=str(flags)
            fields[19]='12345'
            (root/'stat').write_text('123 (child with spaces) '+' '.join(fields))
            (root/'status').write_text(status)
            (root/'limits').write_text('Max locked memory         65536                65536                bytes\n')
            (root/'cgroup').write_text('0::/child\n')

        def check_missing(record,fields):
            assert record['unobservable_at_exit']=={key:'not observable at exit' for key in fields},record
            assert all(record[key] is None for key in fields),record
            # The evidence is actually serializable as a process record.
            assert json.loads(json.dumps(record))==record

        with patch.object(child_launch.os,'getpriority',return_value=0), \
             patch.object(child_launch.os,'sched_getaffinity',return_value={0,3},create=True):
            fixture()
            complete=child_launch.proc_state(123,root)
            assert complete==dict(SigIgn='0000000000000000',SigBlk='0000000000000000',
                nice=0,RLIMIT_MEMLOCK=[65536,65536],cpu_affinity=[0,3],cgroup=['0::/child'],
                umask='0022',proc_start_ticks=12345),complete
            # Reproduce the EL8 exit race with two absent status fields. A task
            # may still be R while PF_EXITING is set, or already be a zombie.
            for state,flags in (('R',4),('Z',0),('X',0)):
                fixture(state,flags)
                (root/'status').write_text('State:\t'+state+'\nSigIgn:\t0000000000000000\n')
                record=child_launch.proc_state(123,root,at_exit=True)
                check_missing(record,('SigBlk','umask'))
                assert record['proc_start_ticks']==12345 and record['SigIgn']==complete['SigIgn']
            print('CHILD_EXIT_STATUS PASS missing=Umask,SigBlk states=PF_EXITING,Z,X nulls=explicit')

            # Exercise each source independently, including /proc vanishing
            # between reads and the two process syscalls returning ESRCH.
            for field in complete:
                fixture('Z')
                with patch.object(child_launch.os,'getpriority',return_value=0) as priority, \
                     patch.object(child_launch.os,'sched_getaffinity',return_value={0,3},create=True) as affinity:
                    if field in ('SigIgn','SigBlk','umask'):
                        key='Umask' if field=='umask' else field
                        (root/'status').write_text('\n'.join(line for line in status.splitlines() if not line.startswith(key+':')))
                    elif field=='nice': priority.side_effect=ProcessLookupError()
                    elif field=='cpu_affinity': affinity.side_effect=ProcessLookupError()
                    elif field=='RLIMIT_MEMLOCK': (root/'limits').write_text('')
                    elif field=='cgroup': (root/'cgroup').unlink()
                    else: (root/'stat').unlink()
                    check_missing(child_launch.proc_state(123,root,at_exit=True),(field,))
                    # Launch invariants never accept missing fields, even if a
                    # task is exiting. Live observations also fail loudly.
                    for at_exit in (False,True):
                        if field!='proc_start_ticks':
                            (root/'stat').write_text('123 (child) '+' '.join(['R']+['0']*19))
                        try:
                            child_launch.proc_state(123,root,at_exit=at_exit)
                        except (KeyError,IndexError,StopIteration,FileNotFoundError,ProcessLookupError):
                            pass
                        else:
                            assert at_exit and field=='proc_start_ticks','missing live/launch field accepted: '+field

            fixture('Z')
            for name in ('status','limits','stat','cgroup'):
                (root/name).unlink()
            with patch.object(child_launch.os,'getpriority',side_effect=ProcessLookupError()), \
                 patch.object(child_launch.os,'sched_getaffinity',side_effect=ProcessLookupError(),create=True):
                gone=child_launch.proc_state(123,root,at_exit=True)
            check_missing(gone,tuple(complete))
            # Cover children.py's observation call and the resulting JSONL.
            life=SimpleNamespace(record_process=lambda *args:None)
            children.attach(life,SimpleNamespace(directory=root),children.Launches())
            def observed(pid,*,at_exit=False):
                assert at_exit,'observer used strict launch read'
                return dict(gone)
            with patch.object(child_launch,'state',side_effect=observed):
                life.record_process(root,123,'exited-child')
            logged=json.loads((root/'processes.jsonl').read_text())
            check_missing(logged,tuple(complete))
            assert logged['pid']==123 and logged['event']=='child_observed'
    print('CHILD_EXIT_FIELDS PASS fields=8 vanished=explicit live-launch-missing=REFUSED process-record=PASS')
