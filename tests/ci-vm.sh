#!/bin/sh
set -eu
[ "${GITHUB_ACTIONS:-}" = true ] && [ "${RUNNER_ENVIRONMENT:-}" = github-hosted ] || exit 1
[ "$(git rev-parse HEAD)" = "$GITHUB_SHA" ] || exit 1
export LC_ALL=C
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
git bundle create "$dir/revision.bundle" HEAD
cp tests/ci-guest.sh "$dir/user-data"
cd "$dir"
echo "instance-id: $GITHUB_SHA" > meta-data
release=20261209-2687
digest=5edd7292735159fc16780bd3a4316e35a3efd1cfd0bf4f8696ebb59142c764d793a4b274bbae704c7cf63b8de8dc8bff03ac8ec2c4f6e1d5e7bd0d13607afb9b
curl -fsSL --retry 3 -o base.qcow2 "https://cloud.debian.org/images/cloud/trixie/$release/debian-13-genericcloud-amd64-$release.qcow2"
echo "$digest  base.qcow2" | sha512sum -c -
genisoimage -quiet -o seed.iso -V cidata -r -J user-data meta-data revision.bundle
qemu-img create -f qcow2 -F qcow2 -b base.qcow2 guest.qcow2 85G
if [ -r /dev/kvm ] && [ -w /dev/kvm ]; then
    set -- -enable-kvm -cpu host
else
    set -- -accel tcg -cpu max
fi
result=0
timeout 100m qemu-system-x86_64 "$@" -m 4096 -smp 2 -display none -monitor none \
    -serial file:boot.log -serial file:checks.log -no-reboot \
    -drive if=virtio,format=qcow2,file=guest.qcow2 \
    -drive if=virtio,format=raw,readonly=on,file=seed.iso \
    -nic user,model=virtio-net-pci || result=$?
tr -d '\r' < checks.log > report.log
cat report.log
if [ "$result" != 0 ] || ! grep -Fx "PACKAGE_CHECKS_PASSED $GITHUB_SHA" report.log; then
    tail -50 boot.log
    exit 1
fi
