#!/bin/sh
set -eu
exec >/dev/ttyS1 2>&1
trap 'poweroff' EXIT
export DEBIAN_FRONTEND=noninteractive
mkdir -p /mnt/seed
mount -o ro LABEL=cidata /mnt/seed
apt-get update --error-on=any
apt-cache policy git sudo
apt-get install -y --no-install-recommends git sudo
cd /home/debian
sudo -Hu debian git clone /mnt/seed/revision.bundle build
cd build
sudo -Hu debian sh tests/prepare.sh --disposable-vm
sudo -Hu debian sh tests/package.sh --disposable-vm
revision=$(sudo -Hu debian git rev-parse HEAD)
echo "PACKAGE_CHECKS_PASSED $revision"
