import hashlib
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest


@pytest.mark.parametrize("fault", ["none", "hash", "unsafe", "duplicate"])
def test_restore(tmp_path: Path, fault: str) -> None:
    script = Path(__file__).with_name("restore.py")
    source = tmp_path / "source.iso"
    source.write_bytes(b"portable")
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    parts = tmp_path / "parts"
    subprocess.run([sys.executable, script.with_name("iso.py"), "split", source, parts,
                    "--limit", "4"], check=True)
    bundle = tmp_path / "candidate.tar"
    with tarfile.open(bundle, "w") as archive:
        archive.add(parts, "parts")
        if fault == "unsafe":
            archive.add(source, "parts/../../unsafe.iso")
        if fault == "duplicate":
            archive.add(parts / "SHA256SUMS", "parts/SHA256SUMS")
    output = tmp_path / "result.iso"
    result = subprocess.run([sys.executable, script, bundle, output,
                             digest if fault != "hash" else "0" * 64], check=False)
    assert not (tmp_path / "unsafe.iso").exists()
    if fault == "none":
        assert result.returncode == 0
        assert output.read_bytes() == source.read_bytes()
    else:
        assert result.returncode != 0
        assert not output.exists()
