#!/bin/sh
set -eu
[ "${1:-}" = --disposable-vm ] || exit 1
[ "$(id -u)" -ne 0 ] || exit 1
set -- ./*.iso
[ "$#" = 1 ] && [ -f "$1" ] && [ ! -L "$1" ] || exit 1
iso=$1
sha256sum -c artifacts/SHA256SUMS
[ "$(sha256sum "$iso")" = "$(cat artifacts/SHA256SUMS)" ] || exit 1
if [ -r /dev/kvm ] && [ -w /dev/kvm ]; then
    set -- -enable-kvm
else
    set -- -accel tcg
fi
echo "Starting $iso with $*"
exec qemu-system-x86_64 "$@" -m 4096 -smp 4 -nic none \
    -drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd \
    -drive if=pflash,format=raw,snapshot=on,file=/usr/share/OVMF/OVMF_VARS_4M.fd \
    -cdrom "$iso" -boot d
