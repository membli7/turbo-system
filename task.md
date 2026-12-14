# task.md: devdistro (working name)

A Debian-based desktop distribution for developers, with security tools kept separate from the daily system.

## The promise (v0.1)
1. A new user installs it and has a working dev environment in under 15 minutes.
2. A broken update can be rolled back from the boot menu.
3. Security tools run in a separate container, installed only on request.

Anything that serves none of these three is out of scope for v0.1.

## Assumptions (change these if wrong)
- One developer, about 10 hours a week.
- x86_64 with UEFI only.
- Base: Debian 13 "trixie" stable. Desktop: KDE Plasma. Installer: Calamares.

## Out of scope for v0.1
Custom kernel, custom desktop environment, custom package manager, ARM, immutable root, bundled AI assistant.

---

## Phase 0: Prove it should exist (2 weeks)
- [ ] 0.1 Use Parrot Home edition for 3 days of real development. Write down every point of friction.
- [ ] 0.2 Do the same with Bluefin developer mode.
- [ ] 0.3 Interview 8 developers: "What broke or wasted time the last time you set up a machine?" Do not pitch first.
- [ ] 0.4 Write `docs/why.md`: the top 3 problems, and why the two systems above do not solve them.

**Gate:** at least 5 of 8 describe a problem in the promise and agree to test a beta. If not, change the promise or stop.

## Phase 1: First bootable ISO (2 weeks)
Build inside a Debian 13 VM with at least 60 GB free.

- [ ] 1.1 `sudo apt install live-build git qemu-system-x86 ovmf`
- [ ] 1.2 Create a git repo with `auto/config`:
  ```sh
  #!/bin/sh
  lb config noauto \
    --distribution trixie \
    --architectures amd64 \
    --binary-images iso-hybrid \
    --archive-areas "main contrib non-free-firmware" \
    --debian-installer none \
    "${@}"
  ```
- [ ] 1.3 Add `config/package-lists/desktop.list.chroot`: `kde-plasma-desktop sddm plasma-nm konsole dolphin firefox-esr`
- [ ] 1.4 `sudo lb clean && lb config && sudo lb build`
- [ ] 1.5 Boot it:
  ```sh
  qemu-system-x86_64 -enable-kvm -m 4096 -smp 4 \
    -bios /usr/share/ovmf/OVMF.fd -cdrom live-image-amd64.hybrid.iso
  ```

**Done when:** a clean clone builds an ISO that boots to a Plasma desktop.

## Phase 2: Installer and hardware (3 weeks)
- [ ] 2.1 Add `calamares` and `calamares-settings-debian`.
- [ ] 2.2 Configure Calamares for Btrfs with separate `@`, `@home`, `@log` and `@snapshots` subvolumes.
- [ ] 2.3 Add firmware packages for common Intel, AMD, Realtek and Atheros devices.
- [ ] 2.4 Test installs: empty disk, encrypted disk (LUKS), Secure Boot on. Dual boot with Windows on a spare disk only.
- [ ] 2.5 Install on 2 physical laptops. Record Wi-Fi, suspend, audio, display and GPU results in `docs/hardware.md`.

**Done when:** all install cases boot, and both laptops connect to Wi-Fi and resume from suspend.

## Phase 3: "You can't easily break it" (3 weeks)
- [ ] 3.1 Add `snapper` and `btrfs-progs`. Confirm that apt creates a snapshot before and after each change.
- [ ] 3.2 Add boot-menu snapshot entries. Check `apt-cache policy grub-btrfs` first; if Debian does not ship it, decide in an ADR whether to package it.
- [ ] 3.3 Write `tests/rollback.sh`: snapshot, remove the desktop package, reboot, roll back, check that Plasma starts.
- [ ] 3.4 Enable a default-deny inbound firewall and automatic security updates.

**Done when:** the rollback test passes on 3 consecutive fresh installs.

## Phase 4: Developer experience (3 weeks)
- [ ] 4.1 Preinstall: `git gh build-essential python3-venv pipx podman podman-compose distrobox flatpak`
- [ ] 4.2 Define 4 stacks as TOML files in `stacks/`: `web`, `python`, `systems` (C, C++, Rust), `devops`.
- [ ] 4.3 Choose one language version manager (for example `mise`). Record the source and signing key in an ADR if it is not in Debian.
- [ ] 4.4 Offer editors as a choice at first run. Do not install 3 editors by default.
- [ ] 4.5 Write one smoke test per stack that builds and runs a hello-world project.

**Done when:** each stack installs on a fresh system with one command and passes its test.

## Phase 5: Security toolbox (2 weeks)
- [ ] 5.1 `devdistro-sec create` makes a Distrobox container from `docker.io/kalilinux/kali-rolling` with its own home directory.
- [ ] 5.2 Offer tool sets (web, network, forensics), not the full collection.
- [ ] 5.3 Test which tools need a rootful container or cannot work in one (raw sockets, Wi-Fi monitor mode, USB). Write `docs/security-limits.md`.
- [ ] 5.4 State in the UI: this container is **not** a sandbox. Use a VM for malware or untrusted code.
- [ ] 5.5 Show an authorization notice: test only systems you own or have written permission to test.

**Done when:** `nmap` and one web testing tool work, and removing the container leaves no packages on the host.

## Phase 6: Setup Center app (5 weeks)
- [ ] 6.1 Python + PySide6 app, shown at first login.
- [ ] 6.2 Screens: pick stacks, pick editor, set up git and SSH key, optional security toolbox, snapshots.
- [ ] 6.3 All root actions go through one small polkit helper that accepts only named stacks, never raw commands.
- [ ] 6.4 Show live progress, a readable error, and a retry button. Running it twice must be safe.
- [ ] 6.5 Watch 5 new users complete setup without help. Fix what stops them.

**Done when:** 4 of 5 testers have a working stack in under 15 minutes.

## Phase 7: Packaging and updates (3 weeks)
- [ ] 7.1 Ship every customization as a `.deb`: `devdistro-desktop`, `devdistro-setup`, `devdistro-sec`, `devdistro-branding`.
- [ ] 7.2 Run `lintian` and `piuparts` in CI.
- [ ] 7.3 Host a signed apt repository (`reprepro` or `aptly`). Keep the signing key offline, out of git and CI logs.
- [ ] 7.4 Test upgrading from the previous ISO to the new packages.

**Done when:** an installed system receives an update through `apt upgrade`.

## Phase 8: Beta release (3 weeks)
- [ ] 8.1 Choose an original name and logo. Search trademarks and domains. Do not use Debian, Kali or Parrot branding.
- [ ] 8.2 Publish SHA256 sums, a detached signature, source and a licence list.
- [ ] 8.3 Write install, rollback and bug report guides.
- [ ] 8.4 Release to the Phase 0 testers.

**Gate after 4 weeks:** if fewer than 3 testers still use it, find out why before adding any feature.