# Build the live image

Use an isolated, disposable Debian 13 amd64 VM with at least 60 GB free on its Linux filesystem, network access to Debian, a graphical session for QEMU and a regular user with sudo. Use only disposable virtual storage. Never forward a physical disk. The guest needs Git, sudo and a configured Debian trixie mirror. For a minimal guest, check `apt-cache policy git sudo` after refreshing metadata before installing those prerequisites.

## Clean build

Clone the revision under test. Run the following from the new checkout root with Bash. Write logs outside the checkout so the clean-tree check can detect stale output. Inspect the first command's output before continuing. It must print nothing.

```bash
set -eo pipefail
git status --porcelain --ignored
sh tests/prepare.sh --disposable-vm 2>&1 | tee ../prepare.log
sh tests/build.sh --disposable-vm 2>&1 | tee ../build.log
```

Preparation checks Debian, architecture, free space and apt candidates. It installs build tools only. The build runs `sudo lb clean`, `lb config`, package checks and `sudo lb build`. It stages the checked deb in `config/local-debs/` for the chroot hook. The build expects exactly one ISO, hashes it, extracts the live filesystem with xorriso and reads its dpkg status with unsquashfs. The installed custom package version must equal the local binary version and every desktop component must be installed.

For task 2.1, preparation also checks both [installer packages](../config/package-lists/installer.list.chroot). The image check requires both to report `install ok installed` in the extracted database. Retain the ISO, both logs, the deb, `artifacts/revision`, `artifacts/SHA256SUMS` and `artifacts/manifest.tsv` together. Use a new clone for a retry. Do not commit generated files.

## Boot and acceptance

Run `sh tests/boot.sh --disposable-vm` from that checkout in the graphical VM session. It checks the digest and boots the ISO with UEFI, four virtual CPUs, 4096 MiB RAM, no network and no attached hard disk. The firmware variables use a temporary overlay. KVM requires access to /dev/kvm. TCG is for functional testing only.

Select live mode. Wait for a usable Plasma panel and launcher. Open Konsole from the launcher and run the following.

```sh
echo "$XDG_CURRENT_DESKTOP"
dpkg-query -W devdistro-desktop
devdistro-check-desktop
echo "$?"
dpkg-query -W calamares calamares-settings-debian
```

Expect KDE, the built version, six installed components and exit code zero. Compare both installer versions with the ISO manifest. Save a screenshot and the console output with the ISO hash in the [verification record](verification.md). A boot menu alone fails acceptance.

## Package checks alone

In a fresh prepared guest, run `sh tests/package.sh --disposable-vm`. This runs ShellCheck, pytest, dpkg-deb, Lintian and piuparts against trixie. For packaging without installing anything use `sh packages/devdistro-desktop/build.sh artifacts`. The package maintainer address is a placeholder until project ownership and licensing are settled.

The [package workflow](../.github/workflows/package.yml) uses a GitHub-hosted Ubuntu runner to launch a disposable Debian 13 QEMU guest. The [launcher](../tests/ci-vm.sh) checks the pinned Debian image digest and passes a Git bundle on read-only media. The [guest](../tests/ci-guest.sh) clones the bundle, checks the package and prints the exact revision on success. The runner fails on timeout, a failed VM process or a missing success line. Review the job log for each package change. Refresh the dated image URL and SHA-512 together when updating the guest.

## Hosted build and release feasibility review, 2026-12-14

Keep the package workflow read-only. Its path filters now include live installer configuration. Reuse its revision check and VM launcher for the future image job. The [build script](../tests/build.sh) already writes the source revision, ISO checksum and package manifest. Keep these together with boot evidence for the same image.

Two constraints affect [tasks 2.6 and 2.7](../task.md).

- [Standard GitHub-hosted Ubuntu runners](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) list 14 GB of storage. The build guest requires 60 GB free. A sparse virtual disk can report free space the runner cannot supply. Measure peak host usage including the guest overlay, image export and split files before selecting a runner. Check host capacity before starting the VM.
- [GitHub Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) requires each asset to be smaller than 2 GiB. A local Python trial streamed the 2,408,841,216-byte task 2.1 ISO into numbered parts capped at 1,900 MiB. Parts 001 and 002 measured 1,992,294,400 and 416,546,816 bytes. Concatenating them in order reproduced the [recorded SHA-256](verification.md#task-21--calamares-packages).

In task 2.7, test the reassembly tool with missing, duplicate, reordered and corrupted parts. In task 7.5, verify the detached signature over the checksum manifest using the approved key, verify each part and check the complete ISO before exposing the final filename. Keep publishing separate from building. Require human release approval for the exact digest. Hosted image builds, signing, publication and the offline-owner download trial remain untested.

## Private image trial

The [manual workflow](../.github/workflows/image.yml) requires a private repository and a GitHub-hosted x64 Ubuntu runner labelled `devdistro-large`. The label is proposed. Confirm capacity, access and cost before dispatching a selected ref. See [ADR 0001](adr/0001-private-artifacts.md). No release is created.

The preflight reserves 85 GiB for the guest and allows 25 GiB for tools, seed, export and copies. This provisional threshold needs measurement. Record the highest sampled delta in storage.log, runner type and free bytes for each trial. Sampling every two seconds can miss short spikes. The guest builds from the selected Git bundle, then exports the ISO and manifest through a virtual serial port. A second runner reconstructs the download and checks the first job's digest before UEFI boot. Inspect the boot-review screenshots and repeat the interactive acceptance checks above. Screenshots alone cannot certify a working session. Retain evidence before the three-day expiry.

## ISO transfer

From the repository root, use a fresh parts directory and a new output filename on a filesystem supporting hard links.

```sh
python3 tests/iso.py split live-image-amd64.hybrid.iso parts
python3 tests/iso.py join parts restored.iso
sha256sum restored.iso
```

Keep only the generated files and SHA256SUMS in parts. The default maximum is 1,900 MiB per file. The final row covers the complete ISO. Compare the reconstructed digest with the independently recorded build digest. Checksums detect damage. Publisher authentication still requires the planned signature check.
