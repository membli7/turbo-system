#!/bin/sh
set -eu
umask 077
test "$#" -eq 3
if [ "${#ISO_PASSPHRASE}" -lt 32 ] || [ "$(printf '%s' "$ISO_PASSPHRASE" | tr -d '\r\n')" != "$ISO_PASSPHRASE" ]; then
    echo 'Set ISO_PASSPHRASE to a random single-line secret of at least 32 characters.' >&2
    exit 1
fi
mode=$1
input=$2
output=$3
test -s "$input" && test ! -e "$output" || exit 1
case "$mode" in
    encrypt) set -- --symmetric --cipher-algo AES256 --compress-algo none --force-mdc ;;
    decrypt) set -- --decrypt ;;
    *) exit 1 ;;
esac
pass=$ISO_PASSPHRASE
unset ISO_PASSPHRASE
printf '%s\n' "$pass" | gpg --no-options --batch --no-symkey-cache --pinentry-mode loopback \
    --passphrase-fd 0 --output "$output.partial" "$@" -- "$input"
mv "$output.partial" "$output"
