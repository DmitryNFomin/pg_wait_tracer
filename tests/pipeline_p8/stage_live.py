#!/usr/bin/env python3
"""Stage P8's live machine configuration on a qualified kernel build.

The lead runs this as root on a throwaway VM booted into one of the exact
releases in qualified_builds.json, before tests/run_all.sh runs
test_pipeline_p8_live there. It repeats qualification's own build steps
(p8-prepare3.sh + write_config3.py) at qualification's layout under /srv/p8:
the source tree is copied to /srv/p8/tree, L's object-ids helper is built in
/srv/p8/j25, build.sh builds the frozen producer and the loader into
/srv/p8/build, and the widened control object is rebuilt at its original path.
Every artifact must equal the table entry for the running release; the kernel
manifest and dossier are written from the entry's qualified documents and must
reproduce their recorded SHA-256. Any mismatch refuses, leaving the files for
inspection; a loader refusal prints the observed gcc, clang and kernel-headers
versions (README "Staging toolchain" lists the qualified ones). Last, every
file the live test reads must exist (qualify.require_live_stage). Nothing here
approves a build: an unlisted release refuses with exit 77.

Usage (as root, from a checkout whose product sources equal the table):
  python3 tests/pipeline_p8/stage_live.py --stage-dir DIR --pg-bin-dir PGBIN --vcpu-class CLASS
DIR holds qualification attempt 3's staged inputs: L/ (lifecycle 2527a470),
j25/, j15/, headers/ (the qualified vmlinux.h files) and tables/.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import qualify

B=Path('/srv/p8')
WRITER='tests/pipeline_p8/stage_live.py from measured identities; NOT an approver'


def sha(path):
    return qualify.digest(path)


def first_line(command):
    try:
        result=subprocess.run(command,capture_output=True,text=True,timeout=60)
    except (OSError,subprocess.SubprocessError):
        return 'unavailable'
    lines=[line.strip() for line in result.stdout.splitlines() if line.strip()]
    return ','.join(lines) if result.returncode==0 and lines else 'unavailable'


def toolchain():
    """Observed compiler and kernel-header package versions, for a loader refusal."""
    gcc=first_line(['gcc','--version']).split(',')[0]
    clang=first_line(['clang','--version']).split(',')[0]
    if shutil.which('rpm'):
        headers=first_line(['rpm','-q','kernel-headers'])
    elif shutil.which('dpkg-query'):
        headers=first_line(['dpkg-query','-W','-f','${Package} ${Version}\n','linux-libc-dev'])
    else:
        headers='unavailable'
    return f"gcc='{gcc}' clang='{clang}' kernel-headers='{headers}'"


def run(command,**kw):
    print('RUN '+' '.join(map(str,command)),flush=True)
    return subprocess.run(list(map(str,command)),check=True,**kw)


def main():
    parser=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--stage-dir',type=Path,required=True)
    parser.add_argument('--pg-bin-dir',type=Path,required=True)
    parser.add_argument('--vcpu-class',required=True)
    args=parser.parse_args()
    if not sys.platform.startswith('linux') or os.geteuid()!=0:
        sys.exit('REFUSE: Linux root required')
    table,builds=qualify.qualified_builds()
    release=os.uname().release
    try:
        entry=qualify.qualified_entry(release,builds)
    except qualify.NotQualified as error:
        print('REFUSE: '+str(error),flush=True)
        return 77
    qualify.product_source_identity(qualify.ROOT,table)
    stage=args.stage_dir.resolve()
    widened_dir=Path(entry['widened_build_dir'])
    for path in [B/d for d in ('tree','L','j25','j15','tables','widened','build')]+[widened_dir]:
        if path.exists():
            sys.exit(f'REFUSE: {path} exists; evidence is preserved, never overwritten')
    for name in ('L','j25','j15','headers','tables'):
        if not (stage/name).is_dir():
            sys.exit(f'REFUSE: staged input {stage/name} missing')

    # Product tree at qualification's path: the loader's debug info names it.
    for name in ('src','tests/pipeline_p8'):
        shutil.copytree(qualify.ROOT/name,B/'tree'/name,symlinks=True)
    qualify.product_source_identity(B/'tree',table)
    for name in ('L','j25','j15'):
        shutil.copytree(stage/name,B/name,symlinks=True)
    shutil.copytree(stage/'tables',B/'tables',symlinks=True)
    headers=[p for p in sorted((stage/'headers').iterdir()) if p.is_file() and sha(p)==entry['vmlinux_sha256']]
    if not headers:
        sys.exit('REFUSE: no staged header has the qualified vmlinux.h sha256 '+entry['vmlinux_sha256'])
    shutil.copyfile(headers[0],B/'j15/vmlinux.h')
    for name,want in entry['lifecycle_sha256'].items():
        if sha(B/'L'/name)!=want:
            sys.exit('REFUSE: staged lifecycle '+name+' differs from the qualified entry')

    # L's postflight BPF-ID probe, built as p8-prepare3.sh:22 and L's
    # build_commands build it; without it the live postflight ends PARTIAL.
    run(['gcc','-O2','-Wall','-Wextra','-o','object-ids','object-ids.c'],cwd=B/'j25')
    print('OBJECT_IDS '+str(B/'j25/object-ids')+' sha256='+sha(B/'j25/object-ids')+' source_sha256='+sha(B/'j25/object-ids.c'),flush=True)

    # Qualification's build step, unchanged, under the machine lock.
    run(['flock',qualify.MACHINE_LOCK,'bash',B/'tree/tests/pipeline_p8/build.sh',B/'build',B/'j15/vmlinux.h',entry['vmlinux_sha256']],cwd=B/'tree')
    measured=dict(loader=sha(B/'build/pure_capture_loader'),unmodified=sha(B/'build/k22.bpf.o'),vmlinux=sha(B/'build/vmlinux.h'))

    # The widened control object, at its original path (its debug info names it).
    widened_dir.mkdir(parents=True)
    for source in (B/'j25/k22d.bpf.c',B/'j25/stretch.h',B/'j15/vmlinux.h'):
        shutil.copyfile(source,widened_dir/source.name)
    run(['clang','-O2','-g','-target','bpf','-mcpu=v3','-D__TARGET_ARCH_x86','-c','k22d.bpf.c','-o','k22d.bpf.o'],cwd=widened_dir)
    (B/'widened').mkdir()
    for name in ('k22d.bpf.c','stretch.h','vmlinux.h','k22d.bpf.o'):
        shutil.copyfile(widened_dir/name,B/'widened'/name)
    (B/'widened/PROVENANCE.txt').write_text(entry['dossier_document']['widened_source']['provenance']+'\n')
    measured.update(widened=sha(B/'widened/k22d.bpf.o'),widened_source=sha(B/'widened/k22d.bpf.c'))
    measured['tracing']=int(any(os.access(p,os.R_OK) for p in ('/sys/kernel/tracing/tracing_on','/sys/kernel/debug/tracing/tracing_on')))
    print('MEASURED '+json.dumps(measured,sort_keys=True),flush=True)
    for key,got,want in (('loader',measured['loader'],entry['loader_sha256']),
                         ('unmodified object',measured['unmodified'],entry['objects']['unmodified']),
                         ('widened object',measured['widened'],entry['objects']['widened']),
                         ('widened source',measured['widened_source'],entry['widened_source_sha256']),
                         ('vmlinux header',measured['vmlinux'],entry['vmlinux_sha256']),
                         ('tracing applicability',measured['tracing'],entry['tracing_applicable'])):
        if got!=want:
            # The loader's bytes depend on the compiler and system headers;
            # README "Staging toolchain" lists what each build was qualified with.
            observed='; observed toolchain '+toolchain() if key=='loader' else ''
            sys.exit(f'REFUSE: measured {key} {got} differs from the qualified entry {want}{observed}')

    # The qualified documents, byte for byte.
    for name,document,want in (('kernel-manifest.json','kernel_manifest_document','kernel_manifest_sha256'),
                               ('p8-dossier.json','dossier_document','dossier_sha256')):
        (B/name).write_bytes(qualify.document_bytes(entry[document]))
        if sha(B/name)!=entry[want]:
            sys.exit('REFUSE: written '+name+' does not reproduce the qualified sha256')

    # Machine-specific inputs, measured as write_config3.py measured them.
    pg=args.pg_bin_dir.resolve()/'postgres'
    notes=subprocess.run(['readelf','-n',str(pg)],capture_output=True,text=True,check=True).stdout
    build_id=re.search(r'Build ID:\s*([0-9a-f]+)',notes)[1]
    site_table=B/'tables'/(build_id+'.table')
    qualify.dump(B/'pg-table-qualification.json',dict(postgres_sha256=sha(pg),build_id=build_id,table_path=str(site_table),
                 table_sha256=sha(site_table) if site_table.exists() else None,written_by=WRITER))
    source=subprocess.run(['findmnt','-no','SOURCE','--target',str(B)],capture_output=True,text=True,check=True).stdout.strip()
    parent=subprocess.run(['lsblk','-no','PKNAME',source],capture_output=True,text=True).stdout.strip()
    ssd=int(subprocess.run(['blockdev','--getsize64','/dev/'+parent if parent else source],capture_output=True,text=True,check=True).stdout)
    memory=int(re.search(r'^MemTotal:\s+(\d+)',Path('/proc/meminfo').read_text(),re.M)[1])*1024
    config=dict(source_dir=str(B/'j25'),build_dir=str(B/'build'),lifecycle_dir=str(B/'L'),lifecycle_sha256=entry['lifecycle_sha256'],
        kernel_release=release,kernel_manifest=str(B/'kernel-manifest.json'),barrier_dossier=str(B/'p8-dossier.json'),
        loader_sha256=entry['loader_sha256'],tracing_applicable=entry['tracing_applicable'],
        objects=dict(widened=dict(path=str(B/'widened/k22d.bpf.o'),sha256=entry['objects']['widened'],historical_label='A'),
                     unmodified=dict(path=str(B/'build/k22.bpf.o'),sha256=entry['objects']['unmodified'],historical_label='B')),
        pg_bin_dir=str(args.pg_bin_dir.resolve()),data_dir=str(B/'data'),socket_dir=str(B/'socket'),lock_file=qualify.MACHINE_LOCK,
        frozen_dir=str(B/'j15'),qualification_file=str(B/'pg-table-qualification.json'),
        kernel_image='/boot/vmlinuz-'+release,disk_device=source,pg_user='postgres',port=5607,database='postgres',
        vcpu_class=args.vcpu_class,ram_gib=round(memory/2**30),ssd_bytes=ssd,online_cpus=os.cpu_count(),written_by=WRITER)
    qualify.dump(qualify.STAGED_MACHINE_CONFIG,config)
    qualify.staged_identity(config,entry)
    qualify.kernel_build_identity(config)
    qualify.require_live_stage(config,qualify.load_lifecycle(config))
    print(f"STAGED kernel={entry['kernel']} release={release} config={qualify.STAGED_MACHINE_CONFIG} "
          f"loader={entry['loader_sha256']} dossier={entry['dossier_sha256']}",flush=True)
    return 0


if __name__=='__main__':
    sys.exit(main())
