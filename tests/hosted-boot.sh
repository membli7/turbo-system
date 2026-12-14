#!/bin/sh
set -eu
[ "${GITHUB_ACTIONS:-}" = true ] && [ "${RUNNER_ENVIRONMENT:-}" = github-hosted ] || exit 1
export LC_ALL=C
sudo apt-get update --error-on=any
for name in qemu-system-x86 ovmf; do
    policy=$(apt-cache policy "$name")
    echo "$policy"
    candidate=$(echo "$policy" | awk '/Candidate:/ {print $2}')
    case "$candidate" in ''|'(none)') exit 1 ;; esac
done
sudo apt-get install -y --no-install-recommends qemu-system-x86 ovmf
mkdir evidence
sha256sum live-image-amd64.hybrid.iso > evidence/SHA256SUMS
git rev-parse HEAD > evidence/revision
cp /usr/share/OVMF/OVMF_VARS_4M.fd vars.fd
if [ -r /dev/kvm ] && [ -w /dev/kvm ]; then
    set -- -enable-kvm -cpu host
else
    set -- -accel tcg -cpu max
fi
{
    sleep 20
    echo 'screendump evidence/menu.png -f png'
    echo 'sendkey ret'
    sleep 300
    echo 'screendump evidence/desktop.png -f png'
    echo 'sendkey ctrl-alt-f3'
    sleep 10
    echo 'screendump evidence/console.png -f png'
    echo quit
} | timeout 360 qemu-system-x86_64 "$@" -m 4096 -smp 4 -display none -nic none \
    -monitor stdio -serial file:evidence/serial.log -no-reboot \
    -drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd \
    -drive if=pflash,format=raw,file=vars.fd -cdrom live-image-amd64.hybrid.iso
for frame in menu desktop console; do
    test -s "evidence/$frame.png"
done
if cmp -s evidence/menu.png evidence/desktop.png; then exit 1; fi
echo "Inspect boot-review for Plasma and the Debian console before recording acceptance."
