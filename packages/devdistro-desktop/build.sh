#!/bin/sh
set -eu
out=${1:?output directory required}
src=packages/devdistro-desktop
name=devdistro-desktop
version=$(awk '/^Version:/ {print $2}' "$src/DEBIAN/control")
mkdir -p "$out"
stage=$(mktemp -d "$out/staging.XXXXXXXX")
chmod 755 "$stage"
install -Dm644 "$src/DEBIAN/control" "$stage/DEBIAN/control"
install -Dm755 "$src/devdistro-check-desktop" "$stage/usr/bin/devdistro-check-desktop"
install -Dm644 config/package-lists/desktop.list.chroot "$stage/usr/share/devdistro/desktop.list"
doc="$stage/usr/share/doc/$name"
install -Dm644 "$src/copyright" "$doc/copyright"
gzip -n9c "$src/changelog" > "$doc/changelog.gz"
mkdir -p "$stage/usr/share/man/man1"
gzip -n9c "$src/devdistro-check-desktop.1" > "$stage/usr/share/man/man1/devdistro-check-desktop.1.gz"
dpkg-deb --root-owner-group --build "$stage" "$out/${name}_${version}_all.deb"
