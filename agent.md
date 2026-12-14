# agent.md: rules for coding agents on devdistro

## Project
devdistro (working name) is a Debian 13 "trixie" desktop distribution for developers, built with live-build. It is not a new kernel and not a fork of Kali or Parrot.

Read `task.md` before starting. Work on one task at a time.

## Repository layout
```
auto/                  live-build config scripts
config/package-lists/  packages in the ISO
config/includes.chroot/ files copied into the image
config/hooks/          build-time scripts
packages/              source of our .deb packages
stacks/                developer stack definitions (TOML)
tests/                 boot, install, rollback and stack tests
docs/                  why.md, hardware.md, security-limits.md, adr/
```

## Commands
| Purpose | Command |
|---|---|
| Clean | `sudo lb clean` |
| Configure | `lb config` |
| Build ISO | `sudo lb build` |
| Lint a package | `lintian path/to/package.deb` |
| Shell lint | `shellcheck path/to/script.sh` |
| Python tests | `python3 -m pytest` |

Boot test:
```sh
qemu-system-x86_64 -enable-kvm -m 4096 -smp 4 \
  -bios /usr/share/ovmf/OVMF.fd -cdrom live-image-amd64.hybrid.iso
```

## Engineering rules
- Prefer a Debian package over anything downloaded. Before adding a package, run `apt-cache policy <name>`. Never guess package names.
- Never add Kali or Parrot apt repositories to the host system. Kali tools live only in the security container.
- Never use `curl | sh`, unpinned downloads or `[trusted=yes]` apt sources.
- Every third-party repository needs an ADR, a `signed-by` key and a pinning rule.
- Put changes in a `.deb` under `packages/`. Do not patch installed files from a hook if a package can do it.
- Do not fork an upstream package without an ADR that names who will ship its security updates.
- Shell scripts start with `set -eu`, quote all variables and pass `shellcheck`.
- Python: standard library first, type hints, PySide6 for UI. No `shell=True`.
- The GUI never runs as root. Privileged work goes through the polkit helper with an allowlist. Validate every argument in the helper.

## Safety rules
- Run disk, bootloader and installer commands only inside a disposable VM. Never on the development host.
- Ask the human before: `dd`, `mkfs`, partitioning, deleting outside the repo, publishing a release, pushing to the apt repo, or changing signing keys.
- Never commit secrets, private keys or tokens.
- Do not describe the Distrobox container as a sandbox. It can reach host files.
- Do not add exploit code, malware, or features that attack or scan systems automatically.

## Workflow
1. State which task number you are doing and what "done" means.
2. For behaviour changes, write the failing test first.
3. Make the smallest change that passes.
4. Run the relevant checks. For image changes, build and boot the ISO.
5. Report what you ran and what it printed. If you did not run something, say "not tested".
6. Commit one task at a time. Tick the box in `task.md` only after the check passes.

## Stop and ask when
- A task needs something listed as out of scope.
- A package is not in Debian.
- A test can only pass by weakening or deleting it.
- The same fix has failed twice.
