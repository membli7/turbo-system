#!/bin/sh
set -eu
[ "${1:-}" = --disposable-vm ] || exit 1
[ "$(id -u)" -ne 0 ] || exit 1
[ -z "$(git status --porcelain --ignored)" ] || {
    echo "Use a fresh clean clone, including no ignored outputs" >&2
    exit 1
}
mkdir artifacts
git rev-parse HEAD > artifacts/revision
sudo lb clean
lb config
sh tests/package.sh --disposable-vm
mkdir -p config/local-debs
cp artifacts/devdistro-desktop_*_all.deb config/local-debs/devdistro-desktop.deb
sudo lb build
set -- ./*.iso
[ "$#" = 1 ] && [ -s "$1" ] || exit 1
sha256sum "$1" > artifacts/SHA256SUMS
cat artifacts/SHA256SUMS
xorriso -osirrox on -indev "$1" -extract /boot/grub/grub.cfg artifacts/grub.cfg
grep -E '^[[:space:]]*linux[[:space:]].*quiet splash ' artifacts/grub.cfg |
    grep -F 'live-config.hooks=file:///run/live/medium/live/config-hooks/installer.sh'
for source in config/includes.binary/live/*/*; do
    path=${source#config/includes.binary/}
    mkdir -p "artifacts/medium/${path%/*}"
    xorriso -osirrox on -indev "$1" -extract "/$path" "artifacts/medium/$path"
    cmp "$source" "artifacts/medium/$path"
done
xorriso -osirrox on -indev "$1" -extract /live/filesystem.squashfs artifacts/root.squashfs
mkdir artifacts/dpkg
unsquashfs -cat artifacts/root.squashfs var/lib/dpkg/status > artifacts/dpkg/status
query() {
    dpkg-query --admindir="$PWD/artifacts/dpkg" -W "$@"
}
query -f="\${binary:Package}\t\${Version}\t\${Status}\n" > artifacts/manifest.tsv
for list in config/package-lists/desktop.list.chroot config/package-lists/installer.list.chroot \
    config/package-lists/firmware.list.chroot config/package-lists/offline.list.chroot; do
    while read -r package; do
        [ "$(query -f="\${Status}" "$package")" = "install ok installed" ] || exit 1
    done < "$list"
done
version=$(dpkg-deb -f artifacts/devdistro-desktop_*_all.deb Version)
actual=$(query -f="\${Status} \${Version}" devdistro-desktop)
echo "devdistro-desktop $actual"
[ "$actual" = "install ok installed $version" ]
