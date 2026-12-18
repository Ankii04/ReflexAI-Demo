"""Reindex disjoint scenario lanes. Lane order does not imply wall-clock order."""
import csv
import json
from pathlib import Path

from benchmarks.chart import render
from benchmarks.runner import COLUMNS, SCENARIOS, MODES, analyse, dump


def merge(folders, out):
    out.mkdir(parents=True, exist_ok=True)
    manifests = [json.loads((f/"manifest.json").read_text(encoding="utf8")) for f in folders]
    if len(folders) != 6 or any(m["live"] or m["planned"] != 300 for m in manifests):
        raise ValueError("Expected 6 complete offline standard lanes")
    merged = {**manifests[0], "scenarios":SCENARIOS, "planned":1800, "workers":manifests,
              "order":"Six concurrent processes, randomized within each lane. Rows grouped by lane.",
              "profile":"contention stress", "concurrency":6}
    dump(out/"manifest.json", merged)
    seen = set()
    with (out/"raw_results.csv").open("w", newline="", encoding="utf8") as data, \
         (out/"traces.jsonl").open("w", encoding="utf8") as traces:
        writer = csv.DictWriter(data, COLUMNS+["lane_id"])
        writer.writeheader()
        for lane, folder in enumerate(folders):
            with (folder/"raw_results.csv").open(newline="", encoding="utf8") as stream:
                rows = list(csv.DictReader(stream))
            events = (folder/"traces.jsonl").read_text(encoding="utf8").splitlines()
            if len(rows) != 300 or len(events) != 300:
                raise ValueError(f"Incomplete lane {lane}")
            for row, raw in zip(rows, events):
                trace = json.loads(raw)
                if trace["attempt"] != int(row["attempt"]):
                    raise ValueError("Trace and row mismatch")
                key = (row["scenario"], row["mode"], int(row["seed"]))
                if key in seen or row["live"] != "false":
                    raise ValueError("Unexpected trial")
                seen.add(key)
                row["attempt"] = len(seen)
                row["block"] = lane*60 + int(row["block"])
                row["lane_id"] = lane
                writer.writerow(row)
                traces.write(json.dumps({**trace, "attempt":len(seen), "lane_id":lane})+"\n")
    if seen != {(s,m,i) for s in SCENARIOS for m in MODES for i in range(42,72)}:
        raise ValueError("Incomplete merged design")
    analyse(out)
    render(out)
    report = out/"comparison.md"
    report.write_text("# Offline contention stress • six concurrent lanes\n\n"
                      "Read the stress methodology in ../README.md. Scheduling contention affects latency. "
                      "These values cannot replace the single-process smoke run or a live evaluation.\n\n"
                      +report.read_text(encoding="utf8"), encoding="utf8")
