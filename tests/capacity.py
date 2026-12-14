"""Require real runner space and sample usage during the image job."""
import shutil
import sys
import time
from pathlib import Path

MINIMUM = 110 * 1024**3
FREE_MINIMUM = 70 * 1024**3


def monitor(root: Path) -> None:
    start = shutil.disk_usage(root).free
    required = FREE_MINIMUM if sys.argv[2:] in (["free"], ["check-free"]) else MINIMUM
    print(f"available={start} required={required}", flush=True)
    if start < required:
        raise SystemExit("Insufficient runner storage")
    if len(sys.argv) == 2 or sys.argv[2:] == ["check-free"]:
        return
    peak = 0
    while True:
        free = shutil.disk_usage(root).free
        peak = max(peak, start - free)
        print(f"{int(time.time())} free={free} peak_delta={peak}", flush=True)
        time.sleep(2)


if __name__ == "__main__":
    monitor(Path(sys.argv[1]))
