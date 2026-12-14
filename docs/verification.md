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
| 1.1 Build tools installed in VM | Refreshed trixie metadata and ran apt-cache policy in the container. All eight tools had candidates, including live-build 1:20250505+deb13u1 and QEMU 1:10.0.13+ds-0+deb13u1. | Run preparation in the VM and retain its log. |
| 1.2 Executable configuration | At `431e848`, Git records mode 100755 for auto/config. The configuration test matched the roadmap arguments and LF shebang. | Passed. |
| 1.3 Desktop list | At `ddf94e3`, the six-name list passed pytest. Debian candidates were kde-plasma-desktop 5:162, sddm 0.21.0+git20250502.4fe234b-2, plasma-nm 4:6.3.4-2, konsole 4:25.04.2-1, dolphin 4:25.04.3-1+deb13u1 and firefox-esr 153.9.0esr-1~deb13u1. | Passed. |
| 1.4 Clean ISO build | Build procedure prepared. ISO creation not tested. | Run [the build](build.md) and record filename, hash, revision and manifest. |
| 1.5 UEFI Plasma boot | Launch script prepared. Boot not tested. | Boot the verified ISO and capture the Plasma session and Konsole output. |
| 1.6 Desktop package and CI | Package source at `b470605`. Built devdistro-desktop 0.1.0 all with dpkg-deb. Extracted profile matched the desktop list. Linux pytest reported 6 passed. ShellCheck 0.10.0 passed after correcting dpkg format quoting in tests/build.sh. | Record CI, Lintian, piuparts and installed version in the ISO. |
| 1.7 Design and test documentation | Reviewed [architecture](architecture.md) and [testing](testing.md) at `b470605` against the Phase 1 topics. Checked 25 links in eight Markdown files, all seven task references and whitespace with the working tree updates. | Passed. |
