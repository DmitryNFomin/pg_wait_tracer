#!/usr/bin/env bash
# The one compile-and-link command for the P8 checkpoint loader, against the
# box's own system libbpf (-lbpf), exactly as qualification built it.
#
#   loader_build.sh               run_all.sh gate (test_pipeline_p8_loader_build):
#                                 build this tree's loader in a fresh temporary
#                                 directory and require every dynamic symbol to
#                                 resolve against the installed libbpf/libelf/libz.
#   loader_build.sh ROOT OUTPUT   build ROOT's loader to OUTPUT from the current
#                                 directory (build.sh; the working directory is
#                                 part of the qualified loader's debug info).
#
# Every box and PostgreSQL version runs the gate: it has no kernel pin and no
# exclusion. A non-Linux host fails rather than skips.
set -euo pipefail
if [[ $(uname -s) != Linux ]]; then
    echo 'FAIL: the P8 loader build needs Linux and its libbpf' >&2
    exit 1
fi

compile_loader() {
    "${CC:-gcc}" -std=c11 -O2 -g -Wall -Wextra -Werror -pedantic -pthread -I"$1/src" \
        "$1/src/pure_capture_loader.c" "$1/src/pure_capture_checkpoint.c" \
        -lbpf -lelf -lz -o "$2"
}

if [[ $# -eq 2 ]]; then
    compile_loader "$1" "$2"
    exit 0
fi
if [[ $# -ne 0 ]]; then
    echo 'usage: loader_build.sh [ROOT OUTPUT]' >&2
    exit 2
fi

root=$(cd "$(dirname "$0")/../.." && pwd -P)
work=$(mktemp -d /tmp/pgwt-p8-loader-build-XXXXXX)
trap 'rm -rf "$work"' EXIT
cd "$work"
echo "LOADER_BUILD root=$root compiler=$("${CC:-gcc}" --version | head -1)"
if ! compile_loader "$root" pure_capture_loader; then
    echo 'LOADER_BUILD FAIL: src/pure_capture_loader.c did not compile and link against this box'"'"'s libbpf'
    exit 1
fi
# ldd -r performs every data and function relocation without running the
# loader: a symbol the installed libbpf lacks is reported here, not at capture.
relocations=$(ldd -r ./pure_capture_loader 2>&1) || {
    echo "$relocations"
    echo 'LOADER_BUILD FAIL: ldd -r could not resolve the loader'
    exit 1
}
echo "$relocations"
if grep -Eq 'undefined symbol|not found' <<<"$relocations"; then
    echo 'LOADER_BUILD FAIL: unresolved dynamic symbol or library'
    exit 1
fi
libbpf=$(awk '/libbpf\.so/ {print $3; exit}' <<<"$relocations")
[[ -n "$libbpf" ]] || { echo 'LOADER_BUILD FAIL: the loader is not linked against a shared libbpf'; exit 1; }
version=$(pkg-config --modversion libbpf 2>/dev/null || echo unknown)
echo "LOADER_BUILD PASS libbpf=$(readlink -f "$libbpf") pkg_config_version=$version sha256=$(sha256sum pure_capture_loader | cut -d' ' -f1)"
