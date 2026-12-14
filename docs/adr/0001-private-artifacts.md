# 0001 Private ISO transfers

Accepted by the project owner on 2026-12-14 for private CI only. The project maintainer owns updates and will review both dependencies by 2027-03-14 or on a security advisory.

## Problem and alternatives

The boot job needs the exact candidate from a different runner. A shared runner directory cannot demonstrate a fresh download. A public release would require separate approval.

## Decision

Use GitHub's MIT-licensed [upload-artifact v7.0.2](https://github.com/actions/upload-artifact/commit/cf430e030ddbb5b0abf93d22962f4752f3646cd9) and [download-artifact v8.0.2](https://github.com/actions/download-artifact/commit/9000827ccba6bdab643e8b6fd33ac0654aef8333). Pin the full commit IDs in the workflow. Before updates, compare each pin with the verified commit linked by the official release, review the diff and licence, and repeat the transfer test.

## Consequences and verification

Private repository readers can download the image during retention. Runner and storage costs may apply. Check the triggering revision and compare the downloaded ISO with the build job digest before boot. A matching checksum alone cannot establish publisher identity.

## Reversal

Disable the image workflow and resume offline checks with the local verification procedure. The separate package workflow needs neither action.

## Amendment on 2026-12-14 for task 2.6

The owner approved the same pinned actions in the [free workflow](../../.github/workflows/free.yml) on the public repository strictly for encrypted artifacts. Only the ciphertext may be uploaded. Use GnuPG on the hosted Ubuntu image, a dedicated random repository secret and one-day retention. A reader can retain the ciphertext indefinitely. Repository maintainers must trust everyone who can edit workflows with access to the secret. Verify decryption, reconstruction and an independent ISO digest on a different runner. Disable the workflow and retire the dedicated secret if the transfer is no longer needed. No release, paid capacity or signing-key changes are authorized.
