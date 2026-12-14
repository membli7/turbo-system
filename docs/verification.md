# Verification record

## Task 0.1 — Parrot Home development trial

**Blocked on human evidence as of 2026-12-14.**

- **Revision and environment.** Reviewed Git revision `4460e4f` on Windows using PowerShell. Parrot Home environment unknown.
- **Procedure.** Checked the [roadmap](../task.md), Git status, tracked files and staged and unstaged diffs for existing trial records.
- **Expected result.** Three days of real development on Parrot Home with every observed point of friction documented.
- **Observed result.** The clean checkout contained only the README, contributor rules and roadmap. No completed trial record was present. Parrot Home development was not tested.
- **Evidence and next step.** A human developer should complete the [three-day log](parrot-home.md) or supply equivalent anonymized observations. Record the trial environment, dates, outcomes and evidence here before marking task 0.1 complete.

## Phase 1 — 2026-12-14

The owner authorized starting Phase 1 with Phase 0 still open. Initial checks used Windows, Ubuntu WSL2 and an isolated Debian 13 amd64 container (Debian image digest `sha256:ab3b3c8c5159eebfca4376430132d53c4d425f869c765ecbe47177a030da575d`). The container provides preliminary evidence only. The gate requires a disposable Debian VM.

| Task and expected result | Procedure and observed result | Remaining evidence |
| --- | --- | --- |
| 1.1 Build tools installed in VM | At `d809e47` in a disposable Debian 13.8 amd64 VM with 80 GiB free, refreshed apt metadata and checked candidates before installation. The installed versions below matched the candidates. | Passed. |
| 1.2 Executable configuration | At `431e848`, Git records mode 100755 for auto/config. The configuration test matched the roadmap arguments and LF shebang. | Passed. |
| 1.3 Desktop list | At `ddf94e3`, the six-name list passed pytest. Debian candidates were kde-plasma-desktop 5:162, sddm 0.21.0+git20250502.4fe234b-2, plasma-nm 4:6.3.4-2, konsole 4:25.04.2-1, dolphin 4:25.04.3-1+deb13u1 and firefox-esr 153.9.0esr-1~deb13u1. | Passed. |
| 1.4 Clean ISO build | Clean clone of `d809e47`. Ran sudo lb clean, lb config and sudo lb build. The configuration selected iso-hybrid and grub-efi. Debian release signature validation passed. | Record the completed [build](build.md), filename, hash and manifest. |
| 1.5 UEFI Plasma boot | Launch script prepared. Boot not tested. | Boot the verified ISO and capture the Plasma session and Konsole output. |
| 1.6 Desktop package and CI | At `d809e47` built devdistro-desktop 0.1.0 all. ShellCheck and Lintian exited successfully. Pytest reported 8 passed. Piuparts reported “PASS: Installation and purging test.” and “PASS: All tests.” The [disposable CI guest](https://github.com/membli7/turbo-system/actions/runs/49264246660) passed. | Verify the installed version in the ISO and live session. |
| 1.7 Design and test documentation | Reviewed [architecture](architecture.md) and [testing](testing.md) against the Phase 1 topics. Checked 28 local links in eight Markdown files, all seven task references and whitespace at `d809e47`. | Passed. |

### Debian VM preparation and packaging

The clean clone was made from a Git bundle of `d809e47688a4755c49dbe9c74223d0391db4d27b`. QEMU used KVM, four vCPUs, 4864 MiB RAM and an 85 GiB disposable overlay on Debian genericcloud amd64 20261209-2687. No physical disks were attached. The local log is in `artifacts/phase1.log`.

`dpkg-query -W` returned these installed versions after preparation.

```text
git              1:2.47.3-0+deb13u1
lintian          2.122.0+deb13u1
live-build       1:20250505+deb13u1
ovmf             2025.02-8+deb13u1
piuparts         1.6.0
python3-pytest   8.3.5-2
qemu-system-x86  1:10.0.13+ds-0+deb13u1
shellcheck       0.10.0-1
```

The SHA-256 of the VM-built `devdistro-desktop_0.1.0_all.deb` was `fe02a3750534c49a260281143190e6d7692d581288544b1b21ad2f83d016a838`.
