# Installation trials

**VM checklist only.** Installed boot and recovery results are pending. Do not use this as a physical installation procedure.

Start a fresh disposable UEFI guest with no physical storage, record the ISO digest and firmware configuration, and use the standard live entry. Run the [layout checks](testing.md#calamares-layout). Confirm the selected target by virtual serial, capacity and blank partition table. Stop on any mismatch. Capture the installer summary before confirming. Use only throwaway guest accounts and keep passphrases out of logs.

| Trial | LUKS | Secure Boot | Installed boot |
| --- | --- | --- | --- |
| Empty target | Off | Off | Pending |
| Encrypted | On | Off | Pending |
| Signed boot | Off | On | Pending |
| Combined | On | On | Pending |

Use an independent disposable sentinel disk with known content for preservation trials. Record its offline whole-file digest before and after each trial with the VM stopped. Use identical raw disk bytes for both measurements. Fail on any difference.

For each case, record the installer version, disk size, partition sizes, mount points, elapsed time and any warnings. Detach the ISO, cold boot into Plasma and collect the following read-only evidence in the installed guest.

```sh
lsblk -b -o NAME,TYPE,SIZE,FSTYPE,MOUNTPOINTS
findmnt -t btrfs -o TARGET,SOURCE,FSROOT
cat /etc/fstab
od -An -tu1 -j4 -N1 /sys/firmware/efi/efivars/SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c
```

Expect a SecureBoot byte of 1 for enabled trials and 0 for disabled trials. Missing evidence leaves the case open. Trace the root mount to a crypt mapping backed by crypto_LUKS for encrypted cases. Confirm the four expected mounts and a successful login. Record an incorrect unlock attempt followed by successful authorized unlock, then verify the documented recovery method separately. Never record unlock secrets.

Repeat with an undersized disposable disk and record whether the installer blocks before writes. In another isolated guest interrupt copying, capture the error or boot state and test a fresh retry on the disposable target. Record actual recovery steps, unrelated disk hashes and failure messages in the [verification record](verification.md) before converting this checklist into the user guide.
