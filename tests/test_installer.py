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
    config = (live.parents[2] / "auto/config").read_text()
    # trixie's binary_grub_cfg collapses each pair of slashes once.
    assert "live-config.hooks=file:///run/live/medium/live/config-hooks/installer.sh" in config.replace("//", "/")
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


def test_image_checks_live_configuration() -> None:
    root = Path(__file__).resolve().parents[1]
    build = (root / "tests/build.sh").read_text()
    assert "config/includes.binary/live" in build
    assert 'cmp "$source" "artifacts/medium/$path"' in build


def test_firmware_coverage() -> None:
    root = Path(__file__).resolve().parents[1]
    profile = "config/package-lists/firmware.list.chroot"
    assert (root / profile).read_text().splitlines() == [
        "firmware-iwlwifi", "firmware-intel-graphics", "firmware-amd-graphics",
        "firmware-realtek", "firmware-atheros",
    ]
    for script in ("prepare.sh", "build.sh"):
        assert profile in (root / "tests" / script).read_text()


def test_main_only_cloud_guest() -> None:
    prepare = (Path(__file__).resolve().parents[1] / "tests/prepare.sh").read_text()
    assert prepare.index("--disposable-vm") < prepare.index("trixie non-free-firmware")
    assert prepare.index("trixie non-free-firmware") < prepare.index("apt-get update")
    assert "signed-by=/usr/share/keyrings/debian-archive-keyring.gpg" in prepare


def test_offline_installer() -> None:
    root = Path(__file__).resolve().parents[1]
    profile = "config/package-lists/offline.list.chroot"
    assert (root / profile).read_text().splitlines() == [
        "grub-efi", "grub-efi-amd64-signed", "shim-signed", "efibootmgr", "mokutil",
        "cryptsetup", "cryptsetup-initramfs", "keyutils",
    ]
    for script in ("prepare.sh", "build.sh"):
        assert profile in (root / "tests" / script).read_text()
    hook = (root / "config/includes.binary/live/config-hooks/installer.sh").read_text()
    assert "sources-media-unmount" in hook and "settings.conf" in hook
