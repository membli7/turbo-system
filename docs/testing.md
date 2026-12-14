# Live image regression checks

Use the [clean build procedure](build.md) with a fresh disposable trixie amd64 guest. Record the commit, guest resources, architecture, mirror, date and acceleration mode. Keep evidence by revision and ISO hash. Redact usernames, credentials and private paths before sharing logs.

| Change | Fixture and procedure | Required evidence |
| --- | --- | --- |
| Build tools or scripts | Refresh signed apt metadata and run preparation in the guest | prepare.log shows every candidate and a successful install |
| Package or profile | Run the package workflow in a new VM for each push | CI job URL, ShellCheck and pytest results, deb metadata, Lintian output and successful piuparts install, removal and purge |
| Configuration or image content, including package changes | Build from a clean clone, then extract the ISO's dpkg database | build.log, revision, SHA256SUMS, manifest.tsv, all six desktop packages, both installer packages and matching devdistro-desktop version |
| Any new ISO | Boot a diskless UEFI QEMU guest and open Konsole in Plasma | Hash, firmware paths, KVM or TCG, screenshot, session and package output from the boot procedure |

A failed command, skipped Debian package test, pending runner, version mismatch or absent boot evidence leaves the corresponding check open. Repeat the affected checks after fixes. TCG timings are excluded. Installer, rollback and physical hardware trials belong to later phases.
