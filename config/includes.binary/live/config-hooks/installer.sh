#!/bin/sh
set -eu

# Keep Debian's extra mounts and expose this layout only in the live session.
src=/run/live/medium/live/installer
modules=/etc/calamares/modules
mounts="$modules/mount.conf"
test -f "$mounts"
test ! -e "$modules/partition.conf"
# The SquashFS already contains the UEFI and encryption packages. Skip the
# temporary unsigned media source, retaining Debian's final source setup.
settings=/etc/calamares/settings.conf
for job in sources-media sources-media-unmount sources-final; do
    test "$(grep -Fxc "  - $job" "$settings")" = 1
done
session=$(mktemp /run/calamares-settings.XXXXXXXX)
sed -e '/^  - sources-media$/d' -e '/^  - sources-media-unmount$/d' "$settings" > "$session"
chmod 644 "$session"
mount --bind "$session" "$settings"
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
