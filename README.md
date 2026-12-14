# devdistro

devdistro is the working name for a Debian 13 developer desktop with KDE Plasma and a Calamares installer. It targets x86-64 computers with UEFI firmware.

**Status — planning.** This repository contains the roadmap and contributor instructions. No ISO, packages or installer are available yet. The project licence is undecided.

## First beta goals

- Go from starting the installer to running a sample project in under 15 minutes on reference hardware.
- Recover a working desktop from the boot menu after a broken update.
- Install security tools only on request. Distrobox can access host files. Use a separate VM for untrusted software.

## Getting started

1. Read the [roadmap](task.md) for the proposed hardware baseline, validation study and release criteria. Start Phase 0 with the [Parrot Home development log](docs/parrot-home.md) and record evidence in the [verification record](docs/verification.md).
2. Follow the [contributor and agent rules](AGENTS.md) before making changes. Only human testers perform physical installs.
3. Once the study passes, follow Phase 1 in the roadmap to build and boot the first ISO in a disposable Debian 13 VM with at least 60 GB free.

Keep interview notes anonymous. Report blocked work with the task number, failed check and evidence needed to resume.
