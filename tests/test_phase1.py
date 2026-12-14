from pathlib import Path
import shlex
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def test_tool_policy() -> None:
    script = (ROOT / "tests/prepare.sh").read_text()
    for package in "live-build git qemu-system-x86 ovmf lintian piuparts shellcheck python3-pytest".split():
        assert package in script.split()
    assert script.index("apt-get update") < script.index("apt-cache policy") < script.index("apt-get install")
    assert "Candidate:" in script and "(none)" in script


def test_config() -> None:
    script = (ROOT / "auto/config").read_bytes()
    assert script.startswith(b"#!/bin/sh\nset -eu\n")
    assert shlex.split(script.decode().replace("\\\n", " "), comments=True) == [
        "set", "-eu", "lb", "config", "noauto", "--distribution", "trixie",
        "--architectures", "amd64", "--binary-images", "iso-hybrid",
        "--archive-areas", "main contrib non-free-firmware",
        "--debian-installer", "none", "--bootappend-live",
        "boot=live components quiet splash live-config.hooks=file://///run/live/medium/live/config-hooks/installer.sh",
        "${@}",
    ]
    mode = subprocess.check_output(["git", "ls-files", "-s", "auto/config"], cwd=ROOT)
    assert mode.startswith(b"100755 ")


def test_desktop() -> None:
    packages = (ROOT / "config/package-lists/desktop.list.chroot").read_text().split()
    assert sorted(packages) == sorted("kde-plasma-desktop sddm plasma-nm konsole dolphin firefox-esr".split())


def test_image_evidence() -> None:
    script = (ROOT / "tests/build.sh").read_text()
    steps = ["sudo lb clean", "lb config", "sudo lb build", "sha256sum", "xorriso", "unsquashfs", "dpkg-query"]
    positions = [script.index(step) for step in steps]
    assert positions == sorted(positions)
    assert "install ok installed" in script


def test_boot() -> None:
    script = (ROOT / "tests/boot.sh").read_text()
    for flag in ("-enable-kvm", "-accel tcg", "-m 4096", "-smp 4", "-cdrom", "OVMF_CODE_4M.fd", "sha256sum -c"):
        assert flag in script
    assert "/dev/sd" not in script


def test_package(tmp_path: Path) -> None:
    import shutil
    import pytest

    source = ROOT / "packages/devdistro-desktop"
    assert (source / "DEBIAN/control").is_file()
    if not shutil.which("dpkg-deb"):
        pytest.skip("Debian packaging tools required")
    subprocess.run(["sh", str(source / "build.sh"), str(tmp_path)], cwd=ROOT, check=True)
    deb, = tmp_path.glob("*.deb")
    fields = subprocess.check_output(["dpkg-deb", "-f", deb, "Package", "Version", "Architecture"], text=True)
    assert fields.splitlines() == ["Package: devdistro-desktop", "Version: 0.1.0", "Architecture: all"]
    subprocess.run(["dpkg-deb", "-x", deb, tmp_path / "payload"], check=True)
    profile = tmp_path / "payload/usr/share/devdistro/desktop.list"
    assert profile.read_bytes() == (ROOT / "config/package-lists/desktop.list.chroot").read_bytes()


def test_local_package_install() -> None:
    build = (ROOT / "tests/build.sh").read_text()
    assert "config/packages.chroot" not in build
    assert "config/local-debs/" in build
    hook = ROOT / "config/hooks/live/0100-desktop.hook.chroot"
    assert "dpkg -i /live-build/config/local-debs/devdistro-desktop.deb" in hook.read_text()


def test_package_ci() -> None:
    workflow = (ROOT / ".github/workflows/package.yml").read_text()
    assert "'packages/**'" in workflow and "'config/hooks/**'" in workflow
    assert "ubuntu-24.04" in workflow and "sh tests/ci-vm.sh" in workflow
    launcher = (ROOT / "tests/ci-vm.sh").read_text()
    assert launcher.index("sha512sum -c") < launcher.index("qemu-img create")
    assert "grep -Fx" in launcher
    guest = (ROOT / "tests/ci-guest.sh").read_text()
    assert guest.index("sh tests/package.sh") < guest.index("PACKAGE_CHECKS_PASSED")
