#!/usr/bin/env python3
"""Frozen recorder smoke test: Linux, root, running PostgreSQL 17 only.

Run with --pid POSTMASTER_PID. --check-supported is the runner's read-only
preflight: exit 77 means outside this test's matrix, never PASS. Builds, logs,
streams and workload scripts are kept outside the tracked source directories.
This inherits the proof-step results by source byte identity; it does not
re-measure the proof-step accuracy, coverage, performance or model claims.
"""

import argparse
import importlib.util
import os
from pathlib import Path
import re
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import time


ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build/pure_recorder"
TABLES = ROOT / "contracts/sites-v1/fixtures"
# Literal frozen build.sh line 7; use the same staged names in every directory.
BPF_COMMAND = ["clang", "-O2", "-g", "-target", "bpf", "-mcpu=v3",
               "-D__TARGET_ARCH_x86", "-c", "k22.bpf.c", "-o", "k22.bpf.o"]


class Excluded(Exception):
    pass


class SectionMismatch(AssertionError):
    pass


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def run(command, **kwargs):
    result = subprocess.run(command, capture_output=True, text=True,
                            timeout=120, **kwargs)
    require(result.returncode == 0,
            f"{command!r}: exit {result.returncode}\n{result.stdout}\n{result.stderr}")
    return result.stdout.strip()


def supported_server(pid):
    if sys.platform != "linux":
        raise Excluded("requires Linux")
    if os.geteuid() != 0:
        raise Excluded("requires root")
    if pid is None:
        from testutil import find_postmaster
        pid = find_postmaster(pg_version=17)
    require(pid is not None, "no running PostgreSQL 17 postmaster")
    binary = Path(os.readlink(f"/proc/{pid}/exe")).resolve(strict=True)
    version = run([str(binary), "--version"])
    if not re.search(r"PostgreSQL\)?\s+17(?:\D|$)", version):
        raise Excluded(f"requires PostgreSQL 17, running {version}")
    notes = run(["readelf", "-n", str(binary)])
    ids = re.findall(r"Build ID:\s*([0-9a-fA-F]+)", notes)
    require(len(ids) == 1, f"expected one postgres GNU build-id: {notes}")
    build_id = ids[0].lower()
    table = TABLES / f"{build_id}.table"
    if not table.is_file():
        raise Excluded(f"postgres build-id {build_id} has no table in contracts/sites-v1/fixtures/")
    header = table.read_text().splitlines()[0].split()
    require(len(header) == 7 and header[:3] == ["PGWT_TABLE", "1", build_id],
            f"not a version-1 table for {build_id}: {header}")
    load, mwei = (int(value, 16) for value in header[3:5])
    mappings = []
    for line in Path(f"/proc/{pid}/maps").read_text().splitlines():
        fields = line.split(maxsplit=5)
        if len(fields) == 6 and int(fields[2], 16) == 0 and fields[5] == str(binary):
            mappings.append(int(fields[0].split("-")[0], 16))
    require(len(mappings) == 1, "expected one zero-offset postgres mapping")
    return pid, binary, table, load, mwei + (0 if load else mappings[0])


def sections(path):
    """Read ELF64 little-endian BPF program bytes, maps and license, not debug.

    SHF_EXECINSTR includes every program section and any shared .text code.
    Compare section inventories too, so an added/deleted program cannot pass.
    """
    data = path.read_bytes()
    require(data[:6] == b"\x7fELF\x02\x01", f"expected ELF64 little-endian: {path}")
    header = struct.unpack_from("<16sHHIQQQIHHHHHH", data)
    require(header[1:3] == (1, 247), f"expected relocatable EM_BPF: {path}")
    offset, entry_size, count, names_index = header[6], header[11], header[12], header[13]
    require(entry_size == 64 and 0 < names_index < count,
            f"unsupported ELF section table: {path}")
    require(offset + entry_size * count <= len(data), f"truncated ELF: {path}")
    headers = [struct.unpack_from("<IIQQQQIIQQ", data, offset + i * entry_size)
               for i in range(count)]

    def contents(section):
        start, size = section[4:6]
        require(start + size <= len(data), f"truncated ELF section: {path}")
        return data[start:start + size]

    names = contents(headers[names_index])
    selected = {}
    programs = 0
    for section in headers:
        name_offset = section[0]
        end = names.find(b"\0", name_offset)
        require(0 <= name_offset < len(names) and end >= name_offset,
                f"invalid ELF section name: {path}")
        name = names[name_offset:end].decode("ascii")
        executable = bool(section[2] & 4)
        if executable or name in (".maps", "license"):
            require(name not in selected, f"duplicate section {name}: {path}")
            selected[name] = contents(section)
            programs += executable and name != ".text" and section[5] > 0
    require(programs > 0 and {".maps", "license"} <= selected.keys(),
            f"missing programs/maps/license: {path}")
    return selected


def compare_sections(expected, actual):
    left, right = sections(expected), sections(actual)
    if left != right:
        changed = sorted(name for name in left.keys() | right.keys()
                         if left.get(name) != right.get(name))
        raise SectionMismatch(f"program/maps/license section mismatch: {changed}")


def compile_again(directory, mutant=False):
    directory.mkdir()
    for name in ("k22.bpf.c", "stretch.h", "vmlinux.h"):
        shutil.copyfile(BUILD / name, directory / name)
    command = BPF_COMMAND.copy()
    if mutant:
        command.insert(command.index("-c"), "-DK19_MUTANT_MERGE")
    print("compile:", " ".join(command), flush=True)
    run(command, cwd=directory)
    return directory / "k22.bpf.o"


def validator():
    path = ROOT / "contracts/pure-stream-v1/reference/validate.py"
    spec = importlib.util.spec_from_file_location("pure_stream_reference", path)
    module = importlib.util.module_from_spec(spec)
    # Execute the source directly: SourceFileLoader would otherwise write a
    # __pycache__ entry in the read-only contract tree when run without -B.
    exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    return module


def environment():
    # Ambient diagnostic/mutant knobs must not contaminate the clean arm.
    prefixes = ("K15_", "K16_", "K16G_", "K16H_", "K18_", "K19_", "K20_", "K21_")
    return {key: value for key, value in os.environ.items() if not key.startswith(prefixes)}


def connection(server):
    pid, binary, _, _, _ = server
    data_directory = Path(f"/proc/{pid}/cwd").resolve(strict=True)
    pidfile = (data_directory / "postmaster.pid").read_text().splitlines()
    require(int(pidfile[0]) == pid, "postmaster.pid does not match the traced process")
    port = os.environ.get("PGPORT", pidfile[3])
    require(port.isdecimal() and port == pidfile[3],
            "PGPORT does not match the traced postmaster's port")
    psql, pgbench = binary.parent / "psql", binary.parent / "pgbench"
    require(psql.is_file() and pgbench.is_file(), "need matching psql and pgbench next to postgres")
    env = {**environment(), "PGHOST": "127.0.0.1", "PGPORT": port,
           "PGUSER": "postgres", "PGDATABASE": "postgres", "PGCONNECT_TIMEOUT": "10",
           "K16_PSQL": str(psql), "K16_PORT": port, "K16_READER": "0",
           "K15_POLL_US": "10000"}
    identity = run([str(psql), "-X", "-qAt", "-v", "ON_ERROR_STOP=1", "-c",
                    "SELECT current_setting('server_version_num'), "
                    "current_setting('data_directory')"], env=env).split("|")
    require(len(identity) == 2 and 170000 <= int(identity[0]) < 180000
            and Path(identity[1]).resolve() == data_directory,
            f"workload connection does not target the traced PostgreSQL 17: {identity}")
    return env, pgbench


def loader_command(server, output):
    pid, binary, table, load, mwei = server
    return [str(BUILD / "k22"), "32", str(pid), str(binary), str(table),
            f"{load:x}", f"{mwei:x}", str(output)]


def stop(process):
    if process is not None and process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=30)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=10)


def writer_evidence(log):
    terminals = re.findall(r"^K21_TERMINAL status=(\d+) reason=.* write_errors=(\d+)$",
                           log, re.M)
    require(terminals == [("0", "0")], f"writer close/write evidence failed:\n{log}")
    # The frozen main prints this only AFTER fflush and fclose, and returns
    # nonzero on either failure. Check both this evidence and the exit code.
    return "OK", 0


def record(server, env, pgbench, directory, reference, *, no_terminal=False):
    label = "no-terminal" if no_terminal else "normal"
    duration = 3 if no_terminal else 20
    output = directory / f"{label}.stream"
    log = directory / f"{label}.log"
    workload_log = directory / f"{label}.pgbench.log"
    script = directory / "workload.sql"
    # No pgbench schema is needed. PgSleep forces real latch kernel calls.
    script.write_text("SELECT pg_sleep(0.005);\n")
    capture_env = dict(env)
    if no_terminal:
        capture_env.update(K16G_TEST="1", K21_NO_TERMINAL="1")
    recorder = workload = None
    with log.open("w") as capture_log, workload_log.open("w") as work_log:
        try:
            command = loader_command(server, output)
            print(f"record {label}:", " ".join(command), flush=True)
            recorder = subprocess.Popen(command, cwd=BUILD, env=capture_env,
                                        stdout=capture_log, stderr=subprocess.STDOUT)
            deadline = time.monotonic() + 120
            while True:
                require(recorder.poll() is None, f"recorder exited before gate opened:\n{log.read_text()}")
                if re.search(r"^K15 .* gate=open .* ok$", log.read_text(), re.M):
                    break
                require(time.monotonic() < deadline, f"gate-open timeout:\n{log.read_text()}")
                time.sleep(0.05)
            workload = subprocess.Popen(
                [str(pgbench), "-n", "-c", "4", "-j", "4", "-T", str(duration + 2),
                 "-f", str(script)], env=env, stdout=work_log, stderr=subprocess.STDOUT)
            deadline = time.monotonic() + duration
            while time.monotonic() < deadline:
                require(recorder.poll() is None, f"recorder exited during workload:\n{log.read_text()}")
                require(workload.poll() is None, f"pgbench exited early:\n{workload_log.read_text()}")
                time.sleep(0.05)
            recorder.send_signal(signal.SIGTERM)
            require(recorder.wait(timeout=180) == 0, f"recorder failed:\n{log.read_text()}")
            require(workload.wait(timeout=30) == 0, f"pgbench failed:\n{workload_log.read_text()}")
        finally:
            stop(workload)
            stop(recorder)
    close_status, write_errors = writer_evidence(log.read_text())
    require(Path(str(output) + ".format").read_text().strip() == "64", "wrong wire record size")
    data = output.read_bytes()
    result = reference.validate_bytes(data, close_status, write_errors)
    rows = list(reference.WIRE.iter_unpack(data))
    process_count = sum(row[9] in reference.PROCESS for row in rows)
    completed = sum(row[9] in (20, 22) and row[1] > row[0] for row in rows)
    terminal_count = sum(row[9] == 78 for row in rows)
    if no_terminal:
        require(process_count > 0 and completed > 0 and terminal_count == 0,
                "no-terminal control did not reach a real recording with its terminal omitted")
        require(result == {"status": "INVALID", "reason": "UNFINISHED"},
                f"no-terminal control survived or failed the wrong assertion: {result.get('status')}, "
                f"{result.get('reason')}")
        print("no-terminal control: INVALID UNFINISHED (caught)", flush=True)
    else:
        require(result["status"] == "VALID", f"reference validation: {result.get('reason')}")
        require(result["run"]["writer_close_status"] == "OK"
                and result["run"]["writer_write_errors"] == 0, "bad writer inputs")
        require(process_count >= 100, f"only {process_count} process records")
        require(completed >= 1, "no completed kernel-call wait")
        require(terminal_count == 1, f"expected one terminal, got {terminal_count}")
        print(f"normal: VALID close=OK write_errors=0 process_records={process_count} "
              f"completed_kernel_calls={completed} terminal_records={terminal_count}", flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pid", type=int)
    parser.add_argument("--check-supported", action="store_true")
    args = parser.parse_args(argv)
    try:
        server = supported_server(args.pid)
        if args.check_supported:
            print(f"SUPPORTED: {server[2].name}")
            return 0
        env, pgbench = connection(server)
        run(["make", "pure-recorder"], cwd=ROOT)
        reference = validator()
        with tempfile.TemporaryDirectory(prefix="pgwt-pure-recorder-", dir="/tmp") as temp:
            directory = Path(temp)
            second = compile_again(directory / "second")
            compare_sections(BUILD / "k22.bpf.o", second)
            print("frozen program/maps/license sections: identical", flush=True)
            mutant = compile_again(directory / "merge-mutant", mutant=True)
            try:
                compare_sections(BUILD / "k22.bpf.o", mutant)
            except SectionMismatch as error:
                print(f"K19_MUTANT_MERGE control caught: {error}", flush=True)
            else:
                raise AssertionError("K19_MUTANT_MERGE survived section comparison")
            load_log = run(loader_command(server, directory / "load-only.stream"), cwd=BUILD,
                           env={**env, "K16G_TEST": "1", "K16_LOAD_ONLY": "1"})
            require("F7 verifier PASS " in load_log, f"load-only did not load:\n{load_log}")
            writer_evidence(load_log)
            print("load-only: exit 0", flush=True)
            record(server, env, pgbench, directory, reference)
            record(server, env, pgbench, directory, reference, no_terminal=True)
        print("PASS: test_pure_recorder_live", flush=True)
        return 0
    except Excluded as error:
        print(f"EXCLUDED: {error}", flush=True)
        return 77
    except (AssertionError, OSError, ValueError, struct.error, subprocess.SubprocessError) as error:
        print(f"FAIL: test_pure_recorder_live: {error}", file=sys.stderr, flush=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
