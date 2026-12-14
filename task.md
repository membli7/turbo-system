# devdistro beta roadmap

A Debian-based desktop distribution for developers, with security tools kept separate from the daily system.

## The promise (v0.1)
1. A new user starts the installer and runs a sample project in under 15 minutes on the reference setup.
2. A broken update can be rolled back from the boot menu.
3. Security tools run in a separate container, installed only on request.

Anything that serves none of these three is out of scope for v0.1.

## Assumptions (change these if wrong)
- One developer, about 10 hours a week.
- x86_64 with UEFI only.
- Base Debian 13 "trixie" stable, KDE Plasma desktop and Calamares installer.
- Proposed reference setup for timing is a four-core CPU, 8 GB RAM, 128 GB SSD, UEFI and a 50 Mbps connection. Record actual hardware, throughput and image version. Establish minimum supported specifications through testing.
- Time from opening Calamares on the live desktop through installation, reboot, first login, stack setup and successful sample output. Include downloads during setup. Exclude obtaining the ISO and preparing boot media.

## Planning and evidence

Allow 40–60 weeks at 10 hours per week (400–600 hours), then four weeks of beta observation. This is a provisional budget. Re-estimate after Phases 0 and 1 using actual hours, blockers and hardware access. If the budget slips, review scope before promising a release date.

Follow [the contributor rules](AGENTS.md). Record each task's revision, environment, procedure, expected result, observed result and evidence in `docs/verification.md`. Redact private information. Advance only after all phase tasks and the gate pass.

### One repository from development to release

Keep source, build configuration, tests and guides together in this repository. Reuse the Phase 1 [build scripts and package workflow](docs/build.md) for image checks starting in Phase 2. For each candidate, record the source revision, Actions run, ISO SHA-256, package manifest and test results together in [the verification record](docs/verification.md). Reuse that evidence through release. If the image changes, rerun affected checks against the new digest. Building or tagging an image never authorizes publication.

## Out of scope for v0.1
Custom kernel, custom desktop environment, custom package manager, ARM, immutable root, bundled AI assistant.

---

## Phase 0 — Validate demand (2–3 weeks)

A human runs this study and records anonymized findings with participants' consent.
- [ ] 0.1 Use Parrot Home edition for 3 days of real development. Write down every point of friction.
- [ ] 0.2 Do the same with Bluefin developer mode.
- [ ] 0.3 Interview 8 developers: "What broke or wasted time the last time you set up a machine?" Do not pitch first.
- [ ] 0.4 Write `docs/why.md` with the three most common problems, evidence for and against each, and how well both alternatives solve them.
- [ ] 0.5 Review name candidates, branding restrictions, project licensing and redistribution requirements. Document unresolved decisions before shipping any assets. List the source and licence information that must accompany the ISO and identify who will review it.

**Gate** At least 5 of 8 describe a problem in the promise and agree to test a beta. If not, change the promise or stop.

## Phase 1 — Build and packaging foundation (4–6 weeks)

Phase 1 started by owner instruction on 2026-12-14. Phase 0 remains open. See the [build instructions](docs/build.md) and [verification record](docs/verification.md).

Use a disposable Debian 13 VM with at least 60 GB free. Run commands from a clean checkout. Never pass physical disks through to the VM.

- [x] 1.1 Refresh apt metadata and check candidate versions with `apt-cache policy` before installing `live-build git qemu-system-x86 ovmf lintian piuparts shellcheck python3-pytest`.
- [x] 1.2 Add executable `auto/config` to the existing repository and preserve its executable bit in Git.
  ```sh
  #!/bin/sh
  set -eu
  lb config noauto \
    --distribution trixie \
    --architectures amd64 \
    --binary-images iso-hybrid \
    --archive-areas "main contrib non-free-firmware" \
    --debian-installer none \
    "${@}"
  ```
- [x] 1.3 Add `config/package-lists/desktop.list.chroot`: `kde-plasma-desktop sddm plasma-nm konsole dolphin firefox-esr`
- [x] 1.4 Run `sudo lb clean && lb config && sudo lb build`. Record the actual ISO filename, checksum and package manifest.
- [x] 1.5 Boot the resulting image. Use the command below if nested KVM is available. Otherwise replace `-enable-kvm` with `-accel tcg` for a functional boot check. Exclude emulation from performance measurements.
  ```sh
  qemu-system-x86_64 -enable-kvm -m 4096 -smp 4 \
    -bios /usr/share/ovmf/OVMF.fd -cdrom live-image-amd64.hybrid.iso
  ```

- [x] 1.6 Build a first version of `devdistro-desktop` under `packages/`, include the built package in the image and verify its installed version. Run package checks in a disposable CI VM on every package change. Record clean build instructions in `docs/build.md`.
- [x] 1.7 Document the image build, package sources, installer, snapshot layout, setup app and privilege boundaries in `docs/architecture.md`. Define test fixtures, logs and required regression checks in `docs/testing.md`.

**Gate** A clean clone builds an ISO with the expected package version, passes package checks and boots to Plasma.

## Phase 2 — Installer and hardware (5–8 weeks)

Phase 2 started by owner instruction on 2026-12-14 after [Phase 1 verification](docs/verification.md). Phase 0 remains open.

- [x] 2.1 Add `calamares` and `calamares-settings-debian`.
- [x] 2.2 Configure Calamares for Btrfs with separate `@`, `@home`, `@log` and `@snapshots` subvolumes. See the [guided installation evidence](docs/verification.md#task-22-guided-installation).
- [ ] 2.3 Add firmware packages for common Intel, AMD, Realtek and Atheros devices.
- [ ] 2.4 Test empty-disk, LUKS, Secure Boot and combined LUKS/Secure Boot installs in disposable UEFI VMs. Verify the active security settings after reboot. Document partition sizes, encryption recovery, interrupted installation and insufficient-space handling. Verify the installer leaves unrelated disks unchanged. Write the installation guide from these trials and link it from the [README](README.md).
- [ ] 2.5 Human only. After VM checks pass, confirm backups and target identity before each physical install. Test two spare laptops and Windows dual boot on a spare disk. Verify both operating systems boot. Record model, firmware, Wi-Fi, suspend, audio, display and GPU results in `docs/hardware.md`.
- [ ] 2.6 Measure peak runner storage for the Phase 1 build, export and split steps. Check capacity before launching the guest. On a suitable GitHub-hosted Actions runner, automate a clean ISO build and checks from a selected revision in a disposable Debian VM. Verify the exported digest and boot the downloaded image in a disposable UEFI VM. Keep the package workflow read-only and separate from publishing.
- [x] 2.7 When the ISO exceeds the GitHub release asset limit, split it into numbered parts and generate SHA-256 sums for each part and the whole ISO. Provide a script to verify and reassemble the parts automatically. Test a round trip with the real ISO, a small single-file case and missing, duplicate, reordered and corrupted parts. See the [round trip](docs/verification.md#task-27-iso-round-trip).

**Gate** All install cases boot, and both laptops connect to Wi-Fi and resume from suspend. The image downloaded from Actions matches the build digest after reconstruction and boots independently of the build machine.

## Phase 3 — Update recovery (6–9 weeks)
- [ ] 3.1 Add `snapper` and `btrfs-progs`. Confirm that apt creates a snapshot before and after each change.
- [ ] 3.2 Add boot-menu snapshot entries. Check `apt-cache policy grub-btrfs` first; if Debian does not ship it, decide in an ADR whether to package it.
- [ ] 3.3 Use a VM harness to drive `tests/rollback.sh` across reboots. Verify a Plasma login, create a home-directory marker, then install a reversible test package that prevents graphical login. Confirm the failure and its cause before restoring from the boot menu. Reboot normally and verify a writable root, working Plasma login, restored package state and intact marker. Fail the test if the fault never occurred. Turn the successful recovery steps into the rollback guide and link it from the README.
- [ ] 3.4 Enable a default-deny inbound firewall and automatic security updates.

- [ ] 3.5 Define snapshot retention, minimum free space, cleanup and recovery when snapshots fail. Test low space and kernel upgrades. Verify that boot files, kernel modules and root state remain compatible after rollback.

**Gate** Pass three consecutive fresh-install recovery trials for each VM configuration in Phase 2, including an encrypted Secure Boot trial. Verify firewall and automatic update settings survive recovery.

## Phase 4 — Developer experience (5–7 weeks)
- [ ] 4.1 Preinstall: `git gh build-essential python3-venv pipx podman podman-compose distrobox flatpak`
- [ ] 4.2 Define 4 stacks as TOML files in `stacks/`: `web`, `python`, `systems` (C, C++, Rust), `devops`.
- [ ] 4.3 Choose one language version manager (for example `mise`). Record the source and signing key in an ADR if it is not in Debian.
- [ ] 4.4 Offer editors as a choice at first run. Do not install 3 editors by default.
- [ ] 4.5 Write one smoke test per stack that builds and runs a hello-world project. Keep the sample commands and expected output in the repository so testers can reproduce each check from the README.

- [ ] 4.6 Implement `devdistro-stack install <name>` for the four named stacks. Define supported versions, package sources, conflict handling and removal rules in the stack schema. Test repeated installation, interruption, retry and removal without deleting shared dependencies or user projects.

**Gate** Each stack installs with one command on a fresh system, passes its sample test and passes the lifecycle checks.

## Phase 5 — Optional security toolbox (3–5 weeks)
- [ ] 5.1 On explicit request, `devdistro-sec create` creates a Distrobox with a separate home. Record an approved immutable digest for `docker.io/kalilinux/kali-rolling` in an ADR before integration. Verify the source and document digest renewal.
- [ ] 5.2 Offer tool sets (web, network, forensics), not the full collection.
- [ ] 5.3 Test which tools need a rootful container or cannot work in one (raw sockets, Wi-Fi monitor mode, USB). Write `docs/security-limits.md`. Distinguish files shipped in the ISO from optional downloads in the licence inventory and link the limits from the README.
- [ ] 5.4 State in the UI: this container is **not** a sandbox. Use a VM for malware or untrusted code.
- [ ] 5.5 Show an authorization notice: test only systems you own or have written permission to test.

**Gate** Verify no toolbox image or tools appear before opt-in. Check `nmap` and one web testing tool against isolated local test fixtures. Compare host package inventories before creation and after removal. Document any retained user files.

## Phase 6 — Setup Center (7–10 weeks)
- [ ] 6.1 Python + PySide6 app, shown at first login.
- [ ] 6.2 Screens: pick stacks, pick editor, set up git and SSH key, optional security toolbox, snapshots.
- [ ] 6.3 Keep the GUI, Git settings and SSH keys in the user session. Reuse the stack installer. Define each privileged action and its typed arguments in an allowlist enforced by a small polkit helper. Reject unknown actions, invalid arguments and raw commands. Test authorization denial and cancellation.
- [ ] 6.4 Show live progress, a readable error, and a retry button. Running it twice must be safe.
- [ ] 6.5 Persist non-secret progress per user. Test restart after interruption, offline operation, retry and preservation of existing keys and settings.
- [ ] 6.6 A human observes five new users on fresh reference machines without assistance. Record elapsed times, chosen stacks, sample output and failures using the timing definition above. Fix blockers and repeat the full trial after material changes. Use the observed failures to draft a bug report template with image version, reproduction steps, expected and actual results, and instructions for removing private data.

**Gate** At least four of five users finish in under 15 minutes. All privilege and retry tests pass.

## Phase 7 — Update distribution (5–7 weeks)
- [ ] 7.1 Ship every customization as a `.deb`: `devdistro-desktop`, `devdistro-setup`, `devdistro-sec`, `devdistro-branding`.
- [ ] 7.2 Run `lintian` and `piuparts` in CI.
- [ ] 7.3 Host a signed apt repository (`reprepro` or `aptly`). Keep the signing key offline, out of git and CI logs.
- [ ] 7.4 Archive a baseline ISO with its package versions. Install it and test upgrading to the next package versions. Rehearse the Phase 2 workflow from a source tag without publishing. Confirm the recorded commit matches the tag and generate the licence list from the actual image contents.
- [ ] 7.5 Test invalid signatures, repository outages and recovery. Document key rotation, emergency fixes, support duration and the maintenance owner in `docs/maintenance.md`. For ISO downloads, verify the detached signature on the checksum manifest with an approved key before trusting any hashes. Extend the task 2.7 script to reject missing or invalid signatures and expose the final ISO only after all checks pass. Rehearse this with test signatures and document how testers verify the key.

**Gate** An installed baseline receives the expected signed upgrade through `apt upgrade`, rejects invalid packages and still boots after an interrupted update is recovered.

## Phase 8 — Beta release (3–5 weeks)
- [ ] 8.1 Choose an original name and logo. Search trademarks and domains. Do not use Debian, Kali or Parrot branding.
- [ ] 8.2 Run the rehearsed GitHub Actions workflow from the final beta tag. Verify the exact ISO, source, licence list, SHA-256 manifest and detached signature. Stage the verified files or numbered parts for GitHub Releases without publishing. Keep the signing key offline.
- [ ] 8.3 Check the README links and rehearse the download, verification, installation, rollback and bug reporting instructions against the staged beta. Resolve any open redistribution issues from task 0.5.
- [ ] 8.4 Obtain explicit human release approval for the exact tag and ISO digest. The human release owner publishes the verified assets and tagged source through GitHub Releases and links the release, verification steps and installation guide from the README.
- [ ] 8.5 With the owner's laptop offline, give a consenting tester only the repository link. Confirm they can download the release, reconstruct the ISO if needed, verify its signature and checksum, then boot and install it in a disposable UEFI VM without building locally. Record the Actions run, tag, digest, release link and results in [the verification record](docs/verification.md). After this passes, the human release owner distributes the beta to consenting Phase 0 testers and records the release date and tester count.

**Gate after four weeks** Confirm task 8.5 passed. If fewer than 3 testers still use it, find out why before adding any feature.
