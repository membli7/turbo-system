#!/bin/sh
set -eu

# Keep Debian's extra mounts and expose this layout only in the live session.
src=/run/live/medium/live/installer
modules=/etc/calamares/modules
mounts="$modules/mount.conf"
test -f "$mounts"
test ! -e "$modules/partition.conf"
if grep -q '^btrfsSubvolumes:' "$mounts"; then
    exit 1
fi
layout=$(mktemp /run/calamares-mount.XXXXXXXX)
{
    cat "$mounts"
    printf '\nbtrfsSubvolumes: '
    cat "$src/subvolumes.json"
} > "$layout"
chmod 644 "$layout"
mount --bind "$layout" "$mounts"
install -m 644 "$src/partition.conf" "$modules/partition.conf"
