# Build the Phase 1 live image

Use an isolated, disposable Debian 13 amd64 VM with at least 60 GB free on its Linux filesystem, network access to Debian, a graphical session for QEMU and a regular user with sudo. Use only disposable virtual storage. Never forward a physical disk. The guest needs Git, sudo and a configured Debian trixie mirror. For a minimal guest, check `apt-cache policy git sudo` after refreshing metadata before installing those prerequisites.

## Clean build

Clone the revision containing the entire Phase 1 source. Run the following from the new checkout root with Bash. Write logs outside the checkout so the clean-tree check can detect stale output. Inspect the first command's output before continuing. It must print nothing.

```bash
set -eo pipefail
git status --porcelain --ignored
sh tests/prepare.sh --disposable-vm 2>&1 | tee ../prepare.log
sh tests/build.sh --disposable-vm 2>&1 | tee ../build.log
```

Preparation checks Debian, architecture, free space and apt candidates. It installs build tools only. The build runs `sudo lb clean`, `lb config`, package checks and `sudo lb build`. It stages the checked deb in `config/local-debs/` for the chroot hook. The build expects exactly one ISO, hashes it, extracts the live filesystem with xorriso and reads its dpkg status with unsquashfs. The installed custom package version must equal the local binary version and every desktop component must be installed.

Retain the ISO, both logs, the deb, `artifacts/revision`, `artifacts/SHA256SUMS` and `artifacts/manifest.tsv` together. Use a new clone for a retry. Do not commit generated files.

## Boot and acceptance

Run `sh tests/boot.sh --disposable-vm` from that checkout in the graphical VM session. It checks the digest and boots the ISO with UEFI, four virtual CPUs, 4096 MiB RAM, no network and no attached hard disk. The firmware variables use a temporary overlay. KVM requires access to /dev/kvm. TCG is for functional testing only.

Select live mode. Wait for a usable Plasma panel and launcher. Open Konsole from the launcher and run the following.

```sh
echo "$XDG_CURRENT_DESKTOP"
dpkg-query -W devdistro-desktop
devdistro-check-desktop
echo "$?"
```

Expect KDE, the built version, six installed components and exit code zero. Save a screenshot and the console output with the ISO hash in the [verification record](verification.md). A boot menu alone fails acceptance.

## Package checks alone

In a fresh prepared guest, run `sh tests/package.sh --disposable-vm`. This runs ShellCheck, pytest, dpkg-deb, Lintian and piuparts against trixie. For packaging without installing anything use `sh packages/devdistro-desktop/build.sh artifacts`. The package maintainer address is a placeholder until project ownership and licensing are settled.

The [package workflow](../.github/workflows/package.yml) needs a single-job GitHub Actions runner labelled `disposable-trixie` on a fresh x64 Debian 13 VM. Provision it with Git, trusted CA certificates, passwordless sudo and 60 GB free. Isolate it from private networks, credentials and host storage. Destroy it after one job. Only trusted pushes and manual runs should reach it. Verify the run for each changed package revision before accepting it.
