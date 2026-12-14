"""Restore an encrypted GitHub download using the digest from the run summary."""
import argparse
import re
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

from iso import join


def restore(bundle: Path, output: Path, digest: str) -> None:
    if not re.fullmatch("[a-fA-F0-9]{64}", digest):
        raise ValueError("Use the full ISO SHA-256 from the GitHub run summary")
    if output.exists():
        raise FileExistsError(output)
    with tempfile.TemporaryDirectory(dir=output.parent) as folder:
        root = Path(folder)
        if bundle.suffix == ".gpg":
            plain = root / "candidate.tar"
            subprocess.run(["gpg", "--output", str(plain), "--decrypt", "--", str(bundle)],
                           check=True)
            bundle = plain
        parts = root / "parts"
        parts.mkdir()
        with tarfile.open(bundle, "r:") as archive:
            for item in archive:
                if item.name == "parts" and item.isdir():
                    continue
                if not item.name.startswith("parts/"):
                    continue
                if not item.isfile() or not re.fullmatch(
                    r"parts/(SHA256SUMS|[A-Za-z0-9_.-]+\.iso(?:\.part[0-9]{3})?)", item.name
                ):
                    raise ValueError("Unexpected archive entry")
                stream = archive.extractfile(item)
                if stream is None:
                    raise ValueError("Unreadable archive entry")
                with stream, (root / item.name).open("xb") as target:
                    shutil.copyfileobj(stream, target)
        rows = (parts / "SHA256SUMS").read_text(encoding="ascii").splitlines()
        if not rows or not rows[-1].startswith(digest.lower() + "  "):
            raise ValueError("Archive digest differs from GitHub run summary")
        join(parts, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("digest")
    args = parser.parse_args()
    try:
        restore(args.bundle, args.output, args.digest)
    except (ValueError, OSError, tarfile.TarError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Restore failed: {error}\n")
