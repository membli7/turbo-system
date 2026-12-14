#!/bin/sh
set -eu
test "${GITHUB_ACTIONS:-}" = true
test "${RUNNER_ENVIRONMENT:-}" = github-hosted
test "${RUNNER_OS:-}" = Linux
test "${GITHUB_REPOSITORY:-}" = membli7/turbo-system
test "${GITHUB_REF:-}" = refs/heads/main
test -d "$RUNNER_TEMP"
case "$1" in
    prepare|boot)
        df -B1 "$RUNNER_TEMP" /mnt
        echo "Available before preparation $(df -B1 --output=avail "$RUNNER_TEMP" | tail -1) bytes" >> "$GITHUB_STEP_SUMMARY"
        if [ "${RECLAIM:-false}" = true ]; then
            test "${GITHUB_EVENT_NAME:-}" = workflow_dispatch
            test "${ImageOS:-}" = ubuntu24
            test -f /etc/os-release
            # Only these preinstalled toolchains on the ephemeral hosted VM.
            for sdk in /usr/local/lib/android /usr/share/dotnet /opt/ghc /usr/local/.ghcup \
                /opt/hostedtoolcache/CodeQL /usr/local/share/boost /usr/local/graalvm \
                /usr/lib/jvm /opt/hostedtoolcache/Java_Temurin-Hotspot; do
                if [ -d "$sdk" ] && [ "$(realpath "$sdk")" = "$sdk" ]; then
                    sudo rm -rf --one-file-system -- "$sdk"
                fi
            done
        fi
        echo "Available after preparation $(df -B1 --output=avail "$RUNNER_TEMP" | tail -1) bytes" >> "$GITHUB_STEP_SUMMARY"
        ;;
    check) ;;
    *) exit 1 ;;
esac
if [ "$1" = boot ]; then
    test "$(df -B1 --output=avail "$RUNNER_TEMP" | tail -1)" -ge 17179869184
else
    python3 tests/capacity.py "$RUNNER_TEMP" check-free
fi
