#!/bin/sh
set -eu
[ "${GITHUB_ACTIONS:-}" = true ] && [ "${RUNNER_ENVIRONMENT:-}" = github-hosted ] || exit 1
[ "$(git rev-parse HEAD)" = "$GITHUB_SHA" ] || exit 1
export LC_ALL=C
mode=${1:-package}
size=85G
case "$mode" in
    image) python3 tests/capacity.py "$RUNNER_TEMP" ;;
    free) size=64G ;;
    package) ;;
    *) exit 1 ;;
esac
sudo apt-get update --error-on=any
set -- qemu-system-x86 qemu-utils genisoimage
for name do
    policy=$(apt-cache policy "$name")
    echo "$policy"
    candidate=$(echo "$policy" | awk '/Candidate:/ {print $2}')
    case "$candidate" in ''|'(none)') exit 1 ;; esac
done
sudo apt-get install -y --no-install-recommends "$@"
dir=$(mktemp -d "$RUNNER_TEMP/devdistro.XXXXXXXX")
if [ "$mode" = free ]; then
    sh tests/free-space.sh check
    mode=image
fi
git bundle create "$dir/revision.bundle" HEAD
cp tests/ci-guest.sh "$dir/user-data"
echo "$dir" > "$RUNNER_TEMP/devdistro-root"
echo "$mode" > "$dir/mode"
cd "$dir"
echo "instance-id: $GITHUB_SHA" > meta-data
release=20261209-2687
digest=5edd7292735159fc16780bd3a4316e35a3efd1cfd0bf4f8696ebb59142c764d793a4b274bbae704c7cf63b8de8dc8bff03ac8ec2c4f6e1d5e7bd0d13607afb9b
curl -fsSL --retry 3 -o base.qcow2 "https://cloud.debian.org/images/cloud/trixie/$release/debian-13-genericcloud-amd64-$release.qcow2"
echo "$digest  base.qcow2" | sha512sum -c -
genisoimage -quiet -o seed.iso -V cidata -r -J user-data meta-data revision.bundle mode
qemu-img create -f qcow2 -F qcow2 -b base.qcow2 guest.qcow2 "$size"
if [ -r /dev/kvm ] && [ -w /dev/kvm ]; then
    set -- -enable-kvm -cpu host
else
    set -- -accel tcg -cpu max
fi
marker=PACKAGE_CHECKS_PASSED
duration=100m
if [ "$mode" = image ]; then
    marker=IMAGE_CHECKS_PASSED
    duration=240m
    set -- "$@" -device virtio-serial-pci -chardev file,id=out,path=export.tar \
        -device virtserialport,chardev=out,name=devdistro.export
fi
result=0
timeout "$duration" qemu-system-x86_64 "$@" -m 4096 -smp 2 -display none -monitor none \
    -serial file:boot.log -serial file:checks.log -no-reboot \
    -drive if=virtio,format=qcow2,file=guest.qcow2 \
    -drive if=virtio,format=raw,readonly=on,file=seed.iso \
    -nic user,model=virtio-net-pci || result=$?
tr -d '\r' < checks.log > report.log
if [ "$marker" = PACKAGE_CHECKS_PASSED ]; then
    cat report.log
fi
if [ "$result" != 0 ] || ! grep -Fx "$marker $GITHUB_SHA" report.log; then
    if [ "$marker" = PACKAGE_CHECKS_PASSED ]; then
        tail -50 boot.log
    else
        grep -E '^E:|^W:|^Missing candidate|^FAILED |^\[.*\] lb ' report.log | tail -20
    fi
    exit 1
fi
