from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_private_image_job() -> None:
    workflow = (ROOT / ".github/workflows/image.yml").read_text()
    assert "github.event.repository.private" in workflow
    assert "contents: read" in workflow and "write" not in workflow
    assert "needs: build" in workflow
    assert workflow.index("actions/download-artifact@") < workflow.index("tests/iso.py join")
    assert workflow.index("sha256sum -c") < workflow.index("tests/hosted-boot.sh")
    launcher = (ROOT / "tests/ci-vm.sh").read_text()
    assert launcher.index("tests/capacity.py") < launcher.index("qemu-img create")
    assert "IMAGE_CHECKS_PASSED" in launcher
