"""Six independent offline lanes for a contention test, not the controlled primary run."""
import concurrent.futures
from pathlib import Path
import subprocess
import sys
import tempfile

from benchmarks.runner import ROOT, SCENARIOS


def worker(i, folder):
    cmd = [sys.executable, "-m", "benchmarks.runner", "--profile", "standard",
           "--delay", "500", "--scenarios", ",".join(SCENARIOS[i*2:i*2+2]),
           "--out", str(folder)]
    subprocess.run(cmd, cwd=ROOT, check=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="reflex-offline-") as tmp:
        print("Temporary workspace", tmp, flush=True)
        folders = [Path(tmp)/str(i) for i in range(6)]
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
            list(pool.map(worker, range(6), folders))
        from benchmarks.merge_stress import merge
        merge(folders, ROOT / "benchmarks/extended")
