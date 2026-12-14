# Phase 1 architecture

The [live-build configuration](../auto/config) targets trixie amd64 and produces a hybrid live ISO. UEFI is the supported boot path. Debian supplies the kernel, live system, KDE Plasma, SDDM, networking applet, terminal, file manager and Firefox ESR. The [desktop list](../config/package-lists/desktop.list.chroot) also supplies the profile checked by the local devdistro-desktop package.

Use signed Debian archives with main, contrib and non-free-firmware. The [desktop hook](../config/hooks/live/0100-desktop.hook.chroot) installs the checked local deb with dpkg through live-build's temporary configuration mount. This avoids the unsigned file repository that live-build 1:20250505+deb13u1 automatically creates for packages.chroot. No third-party archive or distribution fork is required. Record the actual package versions and ISO checksum for each build because mirrors change.

## Privilege boundaries

The builder runs configuration, package assembly, static tests and QEMU as an ordinary user. Apt, piuparts, live-build cleanup and image assembly require elevated privileges in the disposable build VM. The component check only reads dpkg state. No image hook edits installed files.

## Later phases

- Phase 2 introduces Calamares. Debian Installer is disabled. The planned Btrfs subvolumes are `@` for root, `@home` for home directories, `@log` for logs and `@snapshots` for snapshots.
- Phase 3 adds boot-menu recovery and tests for a writable restored root with preserved user files.
- Phase 5 keeps security tools opt-in. Distrobox can access host files.
- Phase 6 adds a first-login PySide6 application running in the user session. A polkit helper must validate typed arguments for allowlisted privileged actions. Raw commands are forbidden.

These are design boundaries for the [roadmap](../task.md). Phase 1 delivers only the live desktop and build foundation.
