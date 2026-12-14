"""Require real runner space and sample usage during the image job."""
import shutil
import sys
import time
from pathlib import Path

MINIMUM = 110 * 1024**3


def monitor(root: Path) -> None:
    start = shutil.disk_usage(root).free
    print(f"available={start} required={MINIMUM}", flush=True)
    if start < MINIMUM:
        raise SystemExit("Insufficient runner storage")
    if len(sys.argv) == 2:
        return
    peak = 0
    while True:
        free = shutil.disk_usage(root).free
        peak = max(peak, start - free)
        print(f"{int(time.time())} free={free} peak_delta={peak}", flush=True)
        time.sleep(2)


if __name__ == "__main__":
    monitor(Path(sys.argv[1]))
