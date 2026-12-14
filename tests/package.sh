#!/bin/sh
set -eu
[ "${1:-}" = --disposable-vm ] || exit 1
[ "$(id -u)" -ne 0 ] || exit 1
src=packages/devdistro-desktop
shellcheck auto/config tests/*.sh config/hooks/live/*.hook.chroot config/includes.binary/live/config-hooks/*.sh "$src/build.sh" "$src/devdistro-check-desktop"
python3 -B -m pytest -p no:cacheprovider tests
sh "$src/build.sh" artifacts
set -- artifacts/devdistro-desktop_*_all.deb
[ "$#" = 1 ] && [ -s "$1" ] || exit 1
lintian "$1"
sudo piuparts -d trixie -m http://deb.debian.org/debian "$1"
