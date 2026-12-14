from pathlib import Path


def test_installer_packages() -> None:
    root = Path(__file__).resolve().parents[1]
    installer = root / "config/package-lists/installer.list.chroot"
    assert installer.read_text().splitlines() == ["calamares", "calamares-settings-debian"]
    for script in ("prepare.sh", "build.sh"):
        assert "config/package-lists/installer.list.chroot" in (root / "tests" / script).read_text()
