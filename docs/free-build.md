# Build and recover on different laptops

A browser signed in to a GitHub account with repository write access can start the job. GitHub runs both virtual machines. The initiating laptop can disconnect after dispatch. The download laptop needs GnuPG, Python 3.11 or newer, enough space for the encrypted archive, decrypted tar, parts and final ISO, and a filesystem with hard links such as NTFS or ext4. Allow about 15 GB for a 2.5 GB image.

## Before dispatch

1. Review the selected main revision. Anyone who can modify a workflow that reads a repository secret must be trusted. Use a unique random password of at least 32 ASCII characters on one line. Save a copy in a password manager accessible from the second laptop.
2. Add it as the [Actions repository secret](https://github.com/membli7/turbo-system/settings/secrets/actions/new) named `ISO_PASSPHRASE`. Never enter it in a workflow input, command line, issue or chat. GitHub cannot display the saved value again.
3. Once the workflow is on main, open [Free ISO build](https://github.com/membli7/turbo-system/actions/workflows/free.yml) and run `capacity` first. No secret is needed for this check. The optional reclaim checkbox authorizes removal of the [listed unused SDKs](../tests/free-space.sh) on that run's disposable GitHub VMs only. It defaults off. Review the measured bytes in the summary. A failed space check stops the job. The workflow has no larger-runner fallback.
4. Select `build` after capacity passes. Use the same reclaim setting. This repeats the space check, tests encryption and starts a fresh disposable Debian build. Save the run URL, revision and full 64-character ISO SHA-256 from the summary. Confirm the second job downloaded and reconstructed the image. A change between captured frames still requires human review for Plasma acceptance.

The public workflow uses only standard Ubuntu 24.04 runners. It requires 70 GiB available on the host for a 64 GiB guest and initial export headroom. The guest still needs 60 billion free bytes. The boot job checks for 16 GiB. These are provisional checks, not guaranteed runner capacities. The [GitHub runner specification](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) lists just 14 GB. Keep the gate open until the measured peak, transferred digest and boot results are recorded.

## Recover the ISO

On the destination laptop, sign in to GitHub and download `encrypted-iso` from that run before its one-day retention expires. Extract the ZIP. The public repository exposes the encrypted file to anyone with read access. Treat it as permanently available to potential attackers. Only encrypted data is uploaded. The run status, digest, source revision and diagnostic output are public.

Download the source at the same commit and keep `tests/restore.py` and `tests/iso.py` together. Put the extracted `candidate.tar.gpg` beside those two scripts. In that folder, replace ISO_SHA256 with the actual digest from the run summary.

**Windows PowerShell**

```powershell
py -3 restore.py candidate.tar.gpg devdistro.iso ISO_SHA256
Get-FileHash devdistro.iso -Algorithm SHA256
```

**Linux**

```sh
python3 restore.py candidate.tar.gpg devdistro.iso ISO_SHA256
sha256sum devdistro.iso
```

Enter the saved password at GnuPG's prompt. The script checks the supplied digest against the manifest, verifies every part and the whole image and refuses to overwrite an existing output. Keep the encrypted download until the printed digest matches. If you lose the password, a replacement secret works only for new builds. No release signature or physical installation approval is implied.
