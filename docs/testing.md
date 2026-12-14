# Live image regression checks

Use the [clean build procedure](build.md) with a fresh disposable trixie amd64 guest. Record the commit, guest resources, architecture, mirror, date and acceleration mode. Keep evidence by revision and ISO hash. Redact usernames, credentials and private paths before sharing logs.

| Change | Fixture and procedure | Required evidence |
| --- | --- | --- |
| Build tools or scripts | Refresh signed apt metadata and run preparation in the guest | prepare.log shows every candidate and a successful install |
| Package or profile | Run the package workflow in a new VM for each push | CI job URL, ShellCheck and pytest results, deb metadata, Lintian output and successful piuparts install, removal and purge |
| Configuration or image content, including package changes | Build from a clean clone, then extract the ISO's dpkg database | build.log, revision, SHA256SUMS, manifest.tsv, all six desktop packages, both installer packages, [five firmware packages](../config/package-lists/firmware.list.chroot) and matching devdistro-desktop version |
| Any new ISO | Boot a diskless UEFI QEMU guest and open Konsole in Plasma | Hash, firmware paths, KVM or TCG, screenshot, session and package output from the boot procedure |
| Task 2.2 | Boot the standard UEFI live entry and check the active Calamares configuration. With human approval, run the installer on a blank disposable virtual disk. | Record the disk identity, Btrfs summary and all four target mounts. Verify persistence after reboot during task 2.4. |

A failed command, skipped Debian package test, pending runner, version mismatch or absent boot evidence leaves the corresponding check open. Repeat the affected checks after fixes. TCG timings are excluded. Installer, rollback and physical hardware trials belong to later phases.

## Calamares layout

The [live hook](../config/includes.binary/live/config-hooks/installer.sh) runs from the ISO. Debian's default medium lookup uses an absent path on this image. The explicit hook URL in [auto/config](../auto/config) accounts for trixie live-build collapsing adjacent slash pairs in GRUB. Check the generated URL in the ISO and the active configuration at boot. Do not run the hook manually for acceptance.

```sh
cat /proc/cmdline
cat /etc/calamares/modules/partition.conf
tail -n 8 /etc/calamares/modules/mount.conf
lsblk
```

For the approved disposable test, confirm the only installation target is the blank virtual disk. Check that the guided erase option selects Btrfs. While files are copying, run `findmnt -t btrfs -o TARGET,SOURCE,FSROOT`. Expect the same partition with four distinct roots under the temporary installation directory. Compare with the [layout](../config/includes.binary/live/installer/subvolumes.json). After an installed boot the target paths should be `/`, `/home`, `/var/log` and `/.snapshots`. Check these against `/etc/fstab`.
