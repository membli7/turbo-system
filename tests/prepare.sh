#!/bin/sh
set -eu
export LC_ALL=C
# shellcheck source=/dev/null
. /etc/os-release
[ "$ID" = debian ] && [ "$VERSION_ID" = 13 ] && [ "$(dpkg --print-architecture)" = amd64 ] || exit 1
[ "${1:-}" = --disposable-vm ] || exit 1
[ "$(df -B1 --output=avail . | tail -1)" -ge 60000000000 ] || exit 1

set -- live-build git qemu-system-x86 ovmf lintian piuparts shellcheck python3-pytest \
    squashfs-tools xorriso qemu-system-gui rsync wget xz-utils apt-utils file bzip2 ca-certificates
# Debian cloud images can expose only main. Use Debian's own archive key.
if ! apt-get indextargets | grep -qx 'Component: non-free-firmware'; then
    echo 'deb [signed-by=/usr/share/keyrings/debian-archive-keyring.gpg] https://deb.debian.org/debian trixie non-free-firmware' |
        sudo tee /etc/apt/sources.list.d/devdistro-firmware.list >/dev/null
fi
sudo apt-get update --error-on=any
check_candidate() {
    package=$1
    policy=$(apt-cache policy "$package")
    printf '%s\n' "$policy"
    candidate=$(printf '%s\n' "$policy" | awk '/Candidate:/ {print $2}')
    case "$candidate" in
        ''|'(none)') echo "Missing candidate for $package" >&2; exit 1 ;;
    esac
}
for name do
    check_candidate "$name"
done
for list in config/package-lists/desktop.list.chroot config/package-lists/installer.list.chroot \
    config/package-lists/firmware.list.chroot config/package-lists/offline.list.chroot; do
    while read -r name; do
        check_candidate "$name"
    done < "$list"
done
sudo apt-get install -y --no-install-recommends "$@"
