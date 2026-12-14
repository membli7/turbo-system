from pathlib import Path


def test_installer_packages() -> None:
    root = Path(__file__).resolve().parents[1]
    installer = root / "config/package-lists/installer.list.chroot"
    assert installer.read_text().splitlines() == ["calamares", "calamares-settings-debian"]
    for script in ("prepare.sh", "build.sh"):
        assert "config/package-lists/installer.list.chroot" in (root / "tests" / script).read_text()


def test_live_btrfs_layout() -> None:
    import json

    live = Path(__file__).resolve().parents[1] / "config/includes.binary/live"
    assert (live / "config.conf.d/installer.conf").read_text().strip() == "LIVE_HOOKS=medium"
    hook = (live / "config-hooks/installer.sh").read_text()
    assert "partition.conf" in hook and "mount.conf" in hook
    layout = live / "installer"
    assert json.loads((layout / "partition.conf").read_text())["defaultFileSystemType"] == "btrfs"
    subvolumes = json.loads((layout / "subvolumes.json").read_text())
    assert subvolumes == [
        {"mountPoint": path, "subvolume": name}
        for path, name in (("/", "/@"), ("/home", "/@home"),
                           ("/var/log", "/@log"), ("/.snapshots", "/@snapshots"))
    ]
