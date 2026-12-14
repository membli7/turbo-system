import hashlib
import subprocess
import sys
from pathlib import Path

import pytest


def run(*args: str | Path, fails: bool = False) -> None:
    result = subprocess.run([sys.executable, Path(__file__).with_name("iso.py"), *args],
                            capture_output=True, text=True)
    assert result.returncode == (1 if fails else 0), result.stderr


@pytest.mark.parametrize("size", [3, 4, 8, 9])
def test_round_trip(tmp_path: Path, size: int) -> None:
    src = tmp_path / "live.iso"
    parts = tmp_path / "parts"
    dest = tmp_path / "restored.iso"
    src.write_bytes(bytes(range(size)))
    run("split", src, parts, "--limit", "4")
    assert (parts / "live.iso").exists() == (size <= 4)
    assert hashlib.sha256(src.read_bytes()).hexdigest() in (parts / "SHA256SUMS").read_text()
    run("join", parts, dest)
    assert dest.read_bytes() == src.read_bytes()
    run("join", parts, dest, fails=True)


@pytest.mark.parametrize("fault", ["missing", "duplicate", "reorder", "damage", "whole", "extra"])
def test_invalid(tmp_path: Path, fault: str) -> None:
    src = tmp_path / "live.iso"
    parts = tmp_path / "parts"
    dest = tmp_path / "restored.iso"
    src.write_bytes(b"abcdef")
    run("split", src, parts, "--limit", "3")
    sums = parts / "SHA256SUMS"
    lines = sums.read_text().splitlines()
    first = parts / "live.iso.part001"
    if fault == "missing":
        first.unlink()
    elif fault == "duplicate":
        lines.insert(1, lines[0])
    elif fault == "reorder":
        lines[0], lines[1] = lines[1], lines[0]
    elif fault == "damage":
        first.write_bytes(b"xxx")
    elif fault == "whole":
        lines[-1] = "0" * 64 + lines[-1][64:]
    else:
        (parts / "live.iso.part003").write_bytes(b"abc")
    sums.write_text("\n".join(lines) + "\n")
    run("join", parts, dest, fails=True)
    assert not dest.exists()
