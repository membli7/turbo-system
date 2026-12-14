# Working on devdistro

## Project
devdistro (working name) is a Debian 13 "trixie" desktop distribution for developers, built with live-build. It is not a new kernel and not a fork of Kali or Parrot.

Read [the roadmap](task.md) first. Work on one numbered task at a time and respect phase gates. Documentation reviews may span tasks. Humans own interviews, consent, hardware trials and release decisions. Agents may prepare checklists and summarize supplied evidence.

## Planned repository layout

Create directories as tasks require them. Initially only planning files exist.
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

## Checks in a disposable Debian 13 VM

Use Phase 1 of the roadmap for build and boot commands. Replace example paths with actual files.

| Purpose | Command |
|---|---|
| Package lifecycle | `sudo piuparts path/to/package.deb` in an isolated test VM |
| Lint a package | `lintian path/to/package.deb` |
| Shell lint | `shellcheck path/to/script.sh` |
| Python tests | `python3 -m pytest` |

## Architecture decision records

Use `docs/adr/NNNN-topic.md` for each architecture decision record (ADR). Include status, date, owner, problem, alternatives, decision, consequences, verification and reversal plan. For external software include source, version or digest, authenticity checks, licence, update owner and review date. Obtain human acceptance before integrating an external source.

## Engineering rules
- Prefer a Debian package over anything downloaded. Before adding a package, run `apt-cache policy <name>`. Never guess package names.
- Never add Kali or Parrot apt repositories to the host system. Kali tools live only in the security container.
- Never use `curl | sh`, unpinned downloads or `[trusted=yes]` apt sources.
- Every third-party apt repository needs an ADR, a `signed-by` key and a pinning rule.
- Package installed customizations as Debian packages under `packages/` starting in Phase 1. Build configuration, tests and documentation stay in the repository. Avoid patching installed files in hooks.
- Do not fork an upstream package without an ADR that names who will ship its security updates.
- Put `set -eu` after the shell shebang, quote variable expansions and pass `shellcheck`.
- Python: standard library first, type hints, PySide6 for UI. No `shell=True`.
- The GUI never runs as root. Privileged work goes through the polkit helper with an allowlist. Validate every argument in the helper.

## Safety rules
- Agents run disk, bootloader and installer commands only inside a disposable VM with disposable virtual disks. Never attach a physical disk. A human performs the separate hardware checks in Phase 2.
- Ask the human before using `dd`, `mkfs`, partitioning, deleting outside the repo, publishing a release, pushing to the apt repo, or changing signing keys.
- Never commit secrets, private keys or tokens.
- Do not describe the Distrobox container as a sandbox. It can reach host files.
- Do not add exploit code, malware, or features that attack or scan systems automatically.

## Workflow
1. Inspect Git status and relevant diffs. Preserve existing work. State the task and acceptance check.
2. For behaviour changes, write the failing test first.
3. Make the smallest change that passes.
4. Check local links, task references and whitespace for documentation. Run applicable code checks above. For image changes, build and boot the ISO.
5. Report what you ran and what it printed. If you did not run something, say "not tested".
6. Tick a box only when its check passes and evidence is recorded. Record blocked tasks with the blocker, checks attempted and next step. Leave their boxes open. When asked to commit, include only intended changes for one task.

## Stop and ask when
- A task needs something listed as out of scope.
- A package is unavailable in Debian and no accepted ADR covers integration. Research and drafting an ADR may continue.
- A test can only pass by weakening or deleting it.
- The same fix has failed twice.
