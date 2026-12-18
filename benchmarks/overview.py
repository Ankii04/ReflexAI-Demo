"""Describe this specific task mix, separately from scenario-level inference."""
import argparse
import csv
import json
from pathlib import Path

from benchmarks.runner import MODES, quantile


def overview(folder):
    meta = json.loads((folder/"manifest.json").read_text(encoding="utf8"))
    with (folder/"raw_results.csv").open(encoding="utf8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    results = []
    for mode in MODES:
        group = [r for r in rows if r["mode"] == mode]
        if not group:
            continue
        good = [r for r in group if r["success"] == "true" and r["latency_ms"] and not int(r["wrong"] or 0)]
        times = [float(r["latency_ms"]) for r in good]
        checks = [float(r["verified_ms"]) for r in good if r["verified_ms"]]
        extras = [json.loads(r["extra_json"]) for r in group]
        results.append({"mode":mode, "n":len(group), "timed_correct":len(good),
                        "under_1s":sum(t < 1000 for t in times), "wrong":sum(int(r["wrong"] or 0) for r in group),
                        "p50":quantile(times,.5), "p95":quantile(times,.95),
                        "verified_p50":quantile(checks,.5),
                        "requests":sum(int(r["requests"] or 0) for r in group),
                        "relocations":sum(r.get("relocations",0) for r in extras),
                        "discarded":sum(r.get("speculative_discarded",0) for r in extras)})
    print("Simulated provider" if not meta["live"] else "Live provider", "• synthetic speech •", meta["profile"])
    for result in results:
        print(json.dumps(result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=Path(__file__).parent/"results")
    overview(parser.parse_args().folder)
