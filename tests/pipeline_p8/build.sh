#!/usr/bin/env bash
# Linux-only build of the frozen producer plus the adapted checkpoint loader.
# Usage: build.sh EXTERNAL_BUILD_DIR QUALIFIED_VMLINUX_H EXPECTED_HEADER_SHA256
set -euo pipefail
if [[ $(uname -s) != Linux ]]; then
    echo 'UNRUN: Linux build requires Linux' >&2
    exit 77
fi
if [[ $# != 3 ]]; then
    echo 'usage: build.sh EXTERNAL_BUILD_DIR QUALIFIED_VMLINUX_H EXPECTED_HEADER_SHA256' >&2
    exit 2
fi
root=$(cd "$(dirname "$0")/../.." && pwd -P)
build=$(realpath -m "$1")
case "$build/" in
    "$root/"*|/) echo 'build directory must be external and non-root' >&2; exit 2 ;;
esac
[[ ! -e "$build" ]] || { echo 'build directory already exists; preserve evidence' >&2; exit 2; }
[[ $(sha256sum "$2" | cut -d' ' -f1) == "$3" ]] || { echo 'qualified header hash mismatch' >&2; exit 2; }
[[ $(sha256sum "$root/src/bpf/pure_recorder.bpf.c" | cut -d' ' -f1) == 9593516deda457403b3feec5ab8c732056252da884225ddf91a268e36bce4d10 ]]
[[ $(sha256sum "$root/src/bpf/stretch.h" | cut -d' ' -f1) == d658fd4721c1eef0ad983cc25245336028a27c5df4978018a3789061d5ae7ac6 ]]
mkdir -p "$build"
cp "$root/src/bpf/pure_recorder.bpf.c" "$build/k22.bpf.c"
cp "$root/src/bpf/stretch.h" "$build/stretch.h"
cp "$2" "$build/vmlinux.h"
cd "$build"
clang -O2 -g -target bpf -mcpu=v3 -D__TARGET_ARCH_x86 -c k22.bpf.c -o k22.bpf.o
"${CC:-gcc}" -std=c11 -O2 -g -Wall -Wextra -Werror -pedantic -pthread -I"$root/src" \
    "$root/src/pure_capture_loader.c" "$root/src/pure_capture_checkpoint.c" \
    -lbpf -lelf -lz -o pure_capture_loader
sha256sum vmlinux.h k22.bpf.o pure_capture_loader
