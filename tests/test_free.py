from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_free_workflow() -> None:
    workflow = (ROOT / ".github/workflows/free.yml").read_text()
    assert "workflow_dispatch:" in workflow
    assert "github.event.repository.visibility == 'public'" in workflow
    assert "github.ref == 'refs/heads/main'" in workflow
    assert "contents: read" in workflow
    assert "write" not in workflow
    assert workflow.count("runs-on:") == workflow.count("runs-on: ubuntu-24.04") == 2
    assert "default: capacity" in workflow
    assert workflow.index("tests/free-space.sh") < workflow.index("tests/ci-vm.sh free")
    assert workflow.index("tests/protect.sh encrypt") < workflow.index("actions/upload-artifact@")
    assert workflow.count("actions/upload-artifact@") == 1
    assert "path: sealed/candidate.tar.gpg" in workflow
    assert workflow.index("actions/download-artifact@") < workflow.index("tests/protect.sh decrypt")
    assert workflow.index("tests/iso.py join") < workflow.index("tests/hosted-boot.sh")
    assert "secrets.ISO_PASSPHRASE" in workflow
    assert "needs.build.outputs.digest" in workflow
    assert "\n      RUNNER_ENVIRONMENT: " not in workflow
    assert workflow.count("          RUNNER_ENVIRONMENT: ${{ runner.environment }}") == 4


def test_capacity_guard() -> None:
    launcher = (ROOT / "tests/ci-vm.sh").read_text()
    assert launcher.index("tests/free-space.sh check") < launcher.index("qemu-img create")
    assert "guest.qcow2 \"$size\"" in launcher
    assert "test" in (ROOT / "tests/free-space.sh").read_text()
