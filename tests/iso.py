"""Stream a release image to or from a dedicated checksummed directory."""
import argparse
import hashlib
import os
import re
import sys
import tempfile
from pathlib import Path

LIMIT = 1900 * 1024**2
BLOCK = 1024**2


def split(src: Path, folder: Path, limit: int) -> None:
    size = src.stat().st_size
    if not (0 < limit <= LIMIT and 0 < size <= 999 * limit
            and re.fullmatch(r"[\w.-]+\.iso", src.name, re.ASCII)):
        raise ValueError("Invalid ISO name, size or part limit")
    folder.mkdir()
    whole = hashlib.sha256()
    lines = []
    with src.open("rb") as reader:
        for i, start in enumerate(range(0, size, limit), 1):
            name = src.name if size <= limit else f"{src.name}.part{i:03}"
            part = hashlib.sha256()
            remaining = min(size - start, limit)
            with (folder / name).open("xb") as out:
                while remaining:
                    data = reader.read(min(remaining, BLOCK))
                    if not data:
                        raise ValueError("ISO truncated during split")
                    out.write(data)
                    remaining -= len(data)
                    whole.update(data)
                    part.update(data)
            if size > limit:
                lines.append(f"{part.hexdigest()}  {name}")
        if reader.read(1):
            raise ValueError("ISO grew during split")
    lines.append(f"{whole.hexdigest()}  {src.name}")
    (folder / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")
    print(lines[-1])


def join(folder: Path, dest: Path) -> None:
    manifest = folder / "SHA256SUMS"
    if dest.exists() or manifest.stat().st_size > 1024**2:
        raise ValueError("Output exists or manifest too large")
    rows = manifest.read_text(encoding="ascii").splitlines()
    if not 1 <= len(rows) <= 1000:
        raise ValueError("Invalid checksum count")
    match = re.fullmatch(r"([a-f0-9]{64})  ([\w.-]+\.iso)", rows[-1], re.ASCII)
    if not match:
        raise ValueError("Missing ISO checksum")
    digest, name = match.groups()
    files = [name] if len(rows) == 1 else [
        f"{name}.part{i:03}" for i in range(1, len(rows))]
    if {p.name for p in folder.iterdir()} != {"SHA256SUMS", *files}:
        raise ValueError("Missing or extra files")
    whole = hashlib.sha256()
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        staged = Path(tmp) / "verified.iso"
        with staged.open("xb") as out:
            for filename, row in zip(files, rows):
                path = folder / filename
                if path.is_symlink() or not path.is_file() or not 0 < path.stat().st_size <= LIMIT:
                    raise ValueError(f"Invalid file {filename}")
                part = hashlib.sha256()
                with path.open("rb") as reader:
                    while data := reader.read(BLOCK):
                        part.update(data)
                        whole.update(data)
                        out.write(data)
                if row != f"{part.hexdigest()}  {filename}":
                    raise ValueError(f"Wrong order or checksum for {filename}")
        if whole.hexdigest() != digest:
            raise ValueError("Wrong ISO checksum")
        os.link(staged, dest)  # Atomic, refuses to replace an existing destination.
    print(f"{digest}  {dest}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    make = commands.add_parser("split")
    make.add_argument("source", type=Path)
    make.add_argument("directory", type=Path)
    make.add_argument("--limit", type=int, default=LIMIT, help="maximum bytes per file")
    restore = commands.add_parser("join")
    restore.add_argument("directory", type=Path)
    restore.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "split":
            split(args.source, args.directory, args.limit)
        else:
            join(args.directory, args.output)
    except (ValueError, OSError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
