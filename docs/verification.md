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
| 1.4 Clean ISO build | Clean clone of `d809e47`. Ran sudo lb clean, lb config and sudo lb build. The configuration selected iso-hybrid and grub-efi. Debian release signature validation passed. | Passed. See the image evidence below. |
| 1.5 UEFI Plasma boot | Ran tests/boot.sh with KVM and OVMF. Opened the Plasma launcher and started Konsole. | Passed. |
| 1.6 Desktop package and CI | At `d809e47` built devdistro-desktop 0.1.0 all. ShellCheck and Lintian exited successfully. Pytest reported 8 passed. Piuparts reported “PASS: Installation and purging test.” and “PASS: All tests.” The [disposable CI guest](https://github.com/membli7/turbo-system/actions/runs/49264246660) passed. | Passed. Both the extracted ISO and live session reported 0.1.0. |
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

### Image and live session evidence

**Phase 1 passed.** The [clean build](build.md) used deb.debian.org and security.debian.org. The local evidence directory is `artifacts/d809e47/`. Generated files are excluded from Git.

- `live-image-amd64.hybrid.iso` measured 2,392,113,152 bytes. Its SHA-256 was `b27dd994cb32fc608bec7cba20a64811b322cbefbf7bec2ccb0823a6918b001c`. The exported copy passed `sha256sum -c artifacts/SHA256SUMS`.
- `artifacts/manifest.tsv` lists 1,655 installed packages from the ISO's SquashFS dpkg database. The build ended with `devdistro-desktop install ok installed 0.1.0`. See `prepare.log`, `build.log` and `boot.log`.
- The diskless QEMU guest used nested KVM, four vCPUs, 4096 MiB, no NIC, `/usr/share/OVMF/OVMF_CODE_4M.fd` and a temporary overlay on `/usr/share/OVMF/OVMF_VARS_4M.fd`. A headless wrapper added a local monitor and serial logging. Selected the standard amd64 live entry and opened Konsole via the Plasma launcher. Screenshots are `grub.png`, `launcher.png` and `acceptance.png`.

Konsole reported the following results for the session, package version, component check and exit status.

```text
KDE
devdistro-desktop  0.1.0
kde-plasma-desktop 5:162
sddm               0.21.0+git20250502.4fe234b-2
plasma-nm          4:6.3.4-2
konsole            4:25.04.2-1
dolphin            4:25.04.3-1+deb13u1
firefox-esr        153.9.0esr-1~deb13u1
0
```

## Phase 2 — 2026-12-14

**Phase 1 recheck.** At `7c2d551` only documentation differed from the verified build. The exported ISO matched the recorded SHA-256. Reviewed the 1,655-entry manifest, passing package log and Plasma acceptance screenshot above. Phase 0 remains open.

### Task 2.2 — Btrfs configuration trial

**Open, 2026-12-14.** Expected the standard UEFI entry to configure Calamares automatically and the guided installer to mount four Btrfs subvolumes. Used the task 2.1 filesystem with rebuilt ISO content in a disposable Debian VM. No physical storage was attached.

The first image with the configuration from `c33b686` reached Plasma but the medium hook lookup failed. Running the hook manually and selecting guided erase on an approved blank 38 GiB virtual disk produced four mounts on vda2. The roots were /@, /@home, /@log and /@snapshots for /, /home, /var/log and /.snapshots respectively. See local artifacts/phase2-2/diag.png, summary.png and subvolumes.png. The outer VM panicked during copying. This trial does not establish automatic setup or successful installation.

For the correction matching `e3ff9a9`, Debian pytest reported 11 passed and ShellCheck succeeded. Ran lb config, binary_includes and binary_grub_cfg, then rebuilt the ISO with xorriso using the previous filesystem. Verified the generated GRUB hook URL and compared the three extracted installer files to source. The 2,409,168,896-byte ISO matched SHA-256 `25b13c03906c038e638362610027374ae7fe3189b46a28c8677379bfc53d6c77` before and after transfer. Launched direct KVM with OVMF, 4 vCPUs, 4096 MiB, no NIC and a fresh 38 GiB virtual disk. Firmware started the DVD. Further console access was blocked by workspace credit exhaustion during automatic approval review.

**Next check.** Follow the [layout test](testing.md#calamares-layout) without manual intervention in hook loading. Confirm the [CI result](https://github.com/membli7/turbo-system/actions/runs/49319615936), last seen running. Clean full build, diskless boot of the correction, automatic layout and installed reboot were not tested.

### Task 2.1 — Calamares packages

**Expected result.** Both [installer packages](../config/package-lists/installer.list.chroot) must be installed in the ISO and match the live Plasma session. This checks package inclusion only.

**Procedure.** Reused the disposable Debian 13.8 amd64 build VM described above. The new test first failed with a missing installer list. After an apt refresh, `apt-cache policy` returned trixie candidates 3.3.14-1 and 13.0.13-1 respectively. A preliminary snapshot (`0d1af35`) configured both packages but failed when firmware-b43legacy-installer resolved only an unreachable IPv6 address. See `artifacts/phase2-1/image21.log`.

Retried the [build procedure](build.md) from a fresh clone of `a64ef14` with 66.9 GB free. Reused Debian package downloads after the clean-tree check. Verified the firmware download over IPv4 against the Debian package's SHA-512, temporarily mapped downloads.openwrt.org to its resolved IPv4 address in the build VM and removed the entry before boot. The package logged `wl_apsta-3.130.20.0.o: OK`. Two transient apt InRelease fetch warnings occurred during assembly. Subsequent archive refreshes succeeded.

**Image evidence.** Under `artifacts/phase2-1/`, see `prep-retry.log`, `retry21.log` and `retry21/artifacts/`. ShellCheck and Lintian succeeded, pytest reported 9 passed and piuparts reported `PASS: All tests.` The extracted manifest contains 1,678 rows, including `install ok installed` for calamares 3.3.14-1, calamares-settings-debian 13.0.13-1 and devdistro-desktop 0.1.0. The 2,408,841,216-byte `retry21/live-image-amd64.hybrid.iso` has SHA-256 `e8e512206d07594096c3e2a9571ae6ab8889142835e758ccea6a981ee480a812`.

**Passed.** The exported ISO matched the SHA-256 above. Ran `tests/boot.sh --disposable-vm` with the Phase 1 diskless KVM and OVMF setup. Selected the standard live entry and opened Konsole from Plasma. The desktop showed Install Debian. The session reported KDE, calamares 3.3.14-1, calamares-settings-debian 13.0.13-1 and devdistro-desktop 0.1.0. All six desktop components were present and `devdistro-check-desktop` exited 0. See `boot.log`, `session.png`, `search.png` and `acceptance.png` under `artifacts/phase2-1/`. Installer launch, disk layout, installation and hardware behavior were not tested.

### Task 2.2 automatic setup recheck

On 2026-12-14 resumed the existing disposable KVM guest using the corrected e3ff9a9 image described above. Selected the normal UEFI live entry. No manual hook invocation. The kernel command line showed the expected file URL. The active partition configuration selected Btrfs only and mount.conf listed all four expected pairs. The sole installation target was a blank 38 GiB virtio disk. Calamares reached EFI partition selection. See local `artifacts/phase2-2/settings22.png`, `welcome22.png` and `choose22.png`. The previous [package run](https://github.com/membli7/turbo-system/actions/runs/49319615936) succeeded. Installed boot remains open.

### Task 2.3 firmware

At 412076b the [firmware profile](../config/package-lists/firmware.list.chroot) explicitly requires Intel Wi-Fi and graphics, AMD graphics, Realtek and Atheros firmware. Before adding it, ran apt-cache policy for every entry inside the above live guest. All five reported installed and candidate 20250410-2 from trixie/non-free-firmware. See `artifacts/phase2-2/candidates23.png` and the earlier task 2.1 manifest. The missing-profile test failed before implementation. Preparation now checks candidates and the ISO build requires installed status for each entry. Open until a clean build with the explicit list boots and its manifest passes. Actual device behavior is not tested.

### Tasks 2.4 and 2.5 install and hardware gates

At 7ca71ab the [VM matrix](install.md) still needs installed reboot evidence, failure handling and sentinel comparisons. No accepted trial covers LUKS or Secure Boot. Physical installations are blocked on the VM matrix and reserved for humans. The [hardware record](hardware.md) needs two laptop reports and spare-disk dual boot evidence. Hardware not tested.

### Task 2.6 hosted transfer

At 7ca71ab the manual workflow targets a proposed larger hosted runner. The GitHub repository API returned public for membli7/turbo-system. Owner acceptance covers private artifact transfers only. No image job was launched. A suitable private runner context, actual peak measurement, exported manifest and digest, independent download and boot review are outstanding. Follow the [private trial](build.md#private-image-trial). Hosted image build and boot not tested.

### Task 2.7 ISO round trip

Passed on Windows with Python 3.14. The first test at 85c9eb9 failed because the tool was absent. At b8171b2 the [ten cases](../tests/test_iso.py) passed, including single file, exact boundary, missing, duplicate, reordered, extra and corrupted inputs and a wrong whole digest. Ran the [transfer commands](build.md#iso-transfer) with the d809e47 image, `artifacts/parts27` and `artifacts/rebuilt27.iso`. The 2,392,113,152-byte image produced two parts. Their SHA-256 values were `2490c2ec726c400129dab66780595d60fc48e8b353dfd3d78ba7b5687e8dacc5` and `0d67aa45c594343368c7ac69634076711aa8c840c555508f1118e2f10b25d148`. Both the join command and independent Get-FileHash returned the expected `b27dd994cb32fc608bec7cba20a64811b322cbefbf7bec2ccb0823a6918b001c`.

At 7ca71ab Windows pytest reported 22 passed and one Debian packaging skip. WSL Ubuntu pytest reported 23 passed including packaging. ShellCheck 0.11.0 returned 0 with no findings for tests/*.sh, auto/config and the installer hook. These local checks do not establish a Debian image build.

### Task 2.3 cloud guest follow-up

The [7ca71ab run](https://github.com/membli7/turbo-system/actions/runs/49327642295) stopped at `Missing candidate for firmware-iwlwifi`. The stock Debian cloud guest exposed only main. The fix adds the Debian trixie non-free-firmware component with the Debian archive key in the disposable build guest when needed. An intermediate policy-order regression failed the Phase 1 test. The correction in [0c24212](https://github.com/membli7/turbo-system/actions/runs/49329834117) passed package CI.

A separate Debian 13.8 KVM guest with 2 GiB RAM, two vCPUs and an 85 GiB virtual disk cloned 0c24212 from a Git bundle. After a cloud-init startup failure, resumed apt refresh and Git setup via the local VM console connection. The clean checkout ran prepare.sh and build.sh with the disposable VM flag. Confirmed all five trixie candidates at 20250410-2. ShellCheck and Lintian succeeded, pytest printed 24 passed and piuparts printed PASS: All tests. See local `artifacts/phase2-3/prepare.log` and `build-progress.log`. The separate WSL regression suite also passed 24 tests. A successful ISO build is still required.

### Task 2.2 guided installation

The live desktop did not respond to guided selection through the initial keyboard and pointer setup. Rebooted with a virtual USB tablet and used absolute pointer input. The standard entry required no manual hook. Calamares selected 300 MiB FAT32 EFI, 29,996 MiB Btrfs and 8,613 MiB swap on the approved empty 38 GiB target. During copying, `findmnt -t btrfs` showed /@, /@home, /@log and /@snapshots on vda2 with IDs 256 through 259, mounted under the installation root at the expected paths. See `artifacts/phase2-2/confirm22.png` and `mountok22.png`.

**Task 2.2 passed for the corrected e3ff9a9 trial image.** This meets the [installer configuration check](testing.md#calamares-layout). The regression table assigns persistence after reboot to task 2.4. Repeat the check for each new ISO digest.

### Task 2.4 offline UEFI failure

On 2026-12-14 the e3ff9a9 guided trial above failed after copying. The guest had no NIC. Calamares reported exit 127 from calamares-bootloader-config while trying to install grub-efi. APT requested 5,644 kB from Debian. The previous manifest contained grub-common but lacked grub-efi. See local `artifacts/phase2-2/postcopy22.png`, `error22.png` and `helper22.png`. The VM was shut down without an installed reboot.

Inspected the helpers in calamares-settings-debian 13.0.13-1. Its UEFI branch requests grub-efi, then runs update-grub. The encryption branch also requests cryptsetup-initramfs, cryptsetup and keyutils. Its media helper adds an unsigned trusted source. The live session configuration now skips both media jobs and keeps sources-final. The [offline profile](../config/package-lists/offline.list.chroot) includes the requested packages, signed boot components and inspection tools. Debian 13 apt-cache policy returned candidates for every entry before addition. The new profile test initially failed with FileNotFoundError. WSL pytest then reported 25 passed and ShellCheck succeeded. Repeat on a clean ISO with no network, inspect active settings and prove installed boot before accepting.

### Task 2.6 free hosted capacity and portable recovery

**Open, 2026-12-14.** Revision e4b6ce9 passed the manual [capacity run](https://github.com/membli7/turbo-system/actions/runs/49362010856) on a standard public Ubuntu 24.04 GitHub runner. The first dispatch was rejected because runner.environment was referenced at job level. Moving it into the relevant steps fixed dispatch. With reclaim enabled the runner reported 94,448,115,712 bytes free before SDK removal and 119,941,910,528 afterward. That exceeds the 75,161,927,680-byte preflight threshold. This single measurement does not establish peak usage or future availability. No ISO or artifact was generated by the capacity run.

On WSL, the new tests initially failed for missing workflow and recovery files. The full suite then reported 31 passed. ShellCheck returned 0. A small split archive survived GnuPG encryption, decryption and reconstruction with identical bytes. Wrong password, digest mismatch, unsafe paths and duplicate entries were rejected. The runner guard rejected local execution. A simulated threshold check rejected one byte under and accepted equality.

At verification time, the repository lacked the ISO_PASSPHRASE Actions secret. Complete the [portable setup](free-build.md) using a password manager reachable from the destination laptop. Then run build, retain the sampled peak and digest, check the independent UEFI boot and verify recovery on a second laptop. Full hosted build, artifact transfer, boot and second-laptop recovery not tested. The local build VM remains paused.
