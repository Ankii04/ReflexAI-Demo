"""Paired experiments with one auditable row per attempt and no screenshot storage."""
import argparse
import csv
import hashlib
import json
import math
import os
import platform
import random
import statistics as stats
import threading
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

SCENARIOS = "static move decoy overlay interrupt flood delay stale noise injection recovery switch".split()
MODES = "sequential concurrent speculative full hybrid responsive".split()
LEGACY_MODES = MODES[:-1]
PROFILES = {"smoke": 1, "standard": 30, "extended": 100}
PARAMS = "seed scenario mode target fps delay speed decoys live".split()
FIELDS = "success latency_ms verified_ms requests frames replaced rejected wrong".split()
COLUMNS = ["attempt", "block", *PARAMS, *FIELDS, "wall_ms", "error", "extra_json"]
ROOT = Path(__file__).resolve().parents[1]


def parse_list(value, allowed):
    selected = [x.strip() for x in value.split(",")]
    if len(selected) != len(set(selected)) or not set(selected) <= set(allowed):
        raise argparse.ArgumentTypeError("Choose distinct names from " + ", ".join(allowed))
    return selected


def plan(args):
    """A block is one scenario/seed pair. Randomize both block and treatment order."""
    rnd = random.Random(args.seed)
    blocks = [(scenario, trial) for scenario in args.scenarios for trial in range(args.trials)]
    rnd.shuffle(blocks)
    for block, (scenario, trial) in enumerate(blocks, 1):
        seed = args.seed + trial
        target = random.Random(seed).choice(["blue", "green", "orange"])
        for mode in rnd.sample(args.modes, len(args.modes)):
            yield block, dict(scenario=scenario, mode=mode, target=target, delay=args.delay,
                              seed=seed, fps=args.fps, decoys=args.decoys, speed=args.speed,
                              live=args.live)


def quantile(values, frac):
    if not values:
        return None
    ordered = sorted(values)
    k = (len(ordered) - 1) * frac
    i = int(k)
    return round(ordered[i] + (ordered[math.ceil(k)] - ordered[i]) * (k - i), 3)


def wilson(wins, n):
    """Nominal 95% Wilson score interval. Treat each trial in this cell as independent."""
    z = 1.959964
    p = wins / n
    middle = (p + z*z / (2*n)) / (1 + z*z / n)
    radius = z * math.sqrt((p*(1-p) + z*z/(4*n)) / n) / (1 + z*z/n)
    return [round(max(0, middle - radius), 5), round(min(1, middle + radius), 5)]


def valid(row):
    return row["success"] and row["latency_ms"] is not None and not row["wrong"]


def summarise(rows):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["scenario"], row["mode"]].append(row)
    out = []
    for (scenario, mode), group in sorted(grouped.items(), key=lambda kv: (kv[0][0], MODES.index(kv[0][1]))):
        n = len(group)
        wins = sum(bool(r["success"]) for r in group)
        times = [r["latency_ms"] for r in group if valid(r)]
        verified = [r["verified_ms"] for r in group if valid(r) and r["verified_ms"] is not None]
        out.append(dict(
            mode=mode, scenario=scenario, n=n, timed_correct=len(times),
            success_rate=wins/n, success_ci95=wilson(wins, n),
            under_1s=sum(t < 1000 for t in times)/n,
            wrong_trial_rate=sum(bool(r["wrong"]) for r in group)/n,
            exceptions=sum(bool(r.get("error")) for r in group),
            mean=round(stats.mean(times), 3) if times else None,
            stdev=round(stats.stdev(times), 3) if len(times) > 1 else None,
            p50=quantile(times, .5), p95=quantile(times, .95), p99=quantile(times, .99),
            verified_p50=quantile(verified, .5),
            mean_wall_ms=round(stats.mean(r["wall_ms"] for r in group), 3),
            **{k: sum(r[k] or 0 for r in group) for k in FIELDS[3:]}
        ))
    return out


def comparisons(rows):
    """Bootstrap matched pairs within a scenario, never pool heterogeneous tasks."""
    grouped = defaultdict(lambda: defaultdict(dict))
    for row in rows:
        grouped[row["scenario"]][row["mode"]][row["block"]] = row
    out = []
    for scenario, modes in sorted(grouped.items()):
        for a, b in [("sequential", "concurrent"), ("concurrent", "speculative"),
                     ("speculative", "full"), ("sequential", "full"), ("full", "responsive")]:
            if a not in modes or b not in modes:
                continue
            blocks = sorted(modes[a].keys() & modes[b].keys())
            pairs = [(modes[a][i], modes[b][i]) for i in blocks]
            clean = [(x["latency_ms"], y["latency_ms"]) for x, y in pairs if valid(x) and valid(y)]
            deltas = [x-y for x,y in clean]
            boot = []
            if len(clean) >= 10:
                rnd = random.Random(90210)
                boot = [stats.median(rnd.choices(deltas, k=len(clean))) for _ in range(2000)]
            base = quantile([x for x, _ in clean], .5)
            new = quantile([y for _, y in clean], .5)
            out.append(dict(scenario=scenario, baseline=a, treatment=b, pairs=len(pairs),
                            matched_correct=len(clean), baseline_p50=base, treatment_p50=new,
                            saved_ms=quantile(deltas, .5),
                            saved_ms_ci95=[quantile(boot, .025), quantile(boot, .975)] if boot else None,
                            p50_improvement_pct=round(100*(base-new)/base, 2) if base else None))
    return out


def dump(path, payload):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf8")
    tmp.replace(path)


def show(x):
    return "—" if x is None else f"{x:.1f}"


def analyse(folder):
    meta = json.loads((folder / "manifest.json").read_text(encoding="utf8"))
    with (folder / "raw_results.csv").open(encoding="utf8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows:
        raise ValueError("No completed attempts")
    for row in rows:
        for key in FIELDS + ["wall_ms", "live"]:
            row[key] = json.loads(row[key]) if row[key] else None
        if row["live"] != meta["live"]:
            raise ValueError("Mixed providers in one run")
    summary = summarise(rows)
    diffs = comparisons(rows)
    dump(folder / "summary.json", summary)
    dump(folder / "ablations.json", diffs)
    label = "Live vision • synthetic speech" if meta["live"] else "Simulated inference • synthetic speech"
    report = [f"# {label}", "", f"{len(rows)} of {meta['planned']} attempts recorded. "
              f"Configured delay {meta['delay']} ms. All times in milliseconds.", "",
              "The benchmark measures the controlled challenge engine. It cannot establish live microphone or OS response time. "
              "Offline provider delays include a modeled stream tail. Gains depend on that assumption. "
              "Hybrid uses a local path and is excluded from comparisons.", "",
              "Latency percentiles cover successful timed trials without wrong actions. "
              "Success and sub-second shares include every attempt in their denominator. "
              "With fewer than 100 observations, treat tails as descriptive only. "
              "A dash indicates missing data.", "",
              "| Scenario | Mode | Timed / all | Success | <1 s | p50 | p95 | p99 | Verified p50 | Requests |",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in summary:
        report.append(f"| {r['scenario']} | {r['mode']} | {r['timed_correct']} / {r['n']} | "
                      f"{r['success_rate']:.1%} | {r['under_1s']:.1%} | {show(r['p50'])} | "
                      f"{show(r['p95'])} | {show(r['p99'])} | {show(r['verified_p50'])} | {r['requests']} |")
    report.extend(["", "## Paired comparisons", "",
                   "Positive values indicate faster treatment. Each pair shares a task, seed and target. "
                   "Percentage change uses the two medians on mutual successes. "
                   "Savings use the median of individual differences. The 95% interval uses 2,000 bootstrap "
                   "resamples when at least ten pairs qualify.", "",
                   "| Scenario | Comparison | Matched / paired | p50 gain (%) | Saved (ms) | 95% interval |",
                   "|---|---|---:|---:|---:|---:|"])
    for d in diffs:
        ci = d["saved_ms_ci95"]
        interval = " to ".join(map(show, ci)) if ci else "—"
        report.append(f"| {d['scenario']} | {d['baseline']} → {d['treatment']} | "
                      f"{d['matched_correct']} / {d['pairs']} | {show(d['p50_improvement_pct'])} | "
                      f"{show(d['saved_ms'])} | {interval} |")
    (folder / "comparison.md").write_text("\n".join(report) + "\n", encoding="utf8")
    print(f"{len(rows)} attempts. See {folder / 'comparison.md'}")


def run_trials(args, run):
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    designs = list(plan(args))
    hashes = {}
    for src in ["engine.py", "provider.py", "benchmarks/runner.py"]:
        if (ROOT / src).is_file():
            hashes[src] = hashlib.sha256((ROOT / src).read_bytes()).hexdigest()
    manifest = {k: v for k, v in vars(args).items() if k not in ("out", "analyse")}
    manifest.update(utc=datetime.now(timezone.utc).isoformat(), python=platform.python_version(),
                    os=platform.system() + " " + platform.release(), cpu=platform.machine(),
                    cores=os.cpu_count(), files_sha256=hashes, planned=len(designs),
                    clock="perf_counter_ns", order="randomized blocks and within-block mode order")
    dump(out / "manifest.json", manifest)
    with (out / "raw_results.csv").open("w", newline="", encoding="utf8") as data, \
         (out / "traces.jsonl").open("w", encoding="utf8") as traces:
        writer = csv.DictWriter(data, fieldnames=COLUMNS)
        writer.writeheader()
        for i, (block, cfg) in enumerate(designs, 1):
            events = []
            def emit(event):
                events.append({k: event[k] for k in ("ms", "lane", "detail") if k in event})
            error = ""
            cancel = threading.Event()
            start = time.perf_counter_ns()
            try:
                result = run(cfg.copy(), emit, cancel)
                if type(result.get("success")) is not bool:
                    raise ValueError("Invalid engine success flag")
            except Exception as exc:
                error = type(exc).__name__  # do not persist provider request bodies
                result = {"success": False}
            finally:
                cancel.set()
            elapsed = round((time.perf_counter_ns() - start)/1e6, 3)
            row = {**cfg, "attempt": i, "block": block, "error": error, "wall_ms": elapsed,
                   "live": json.dumps(cfg["live"]),
                   "extra_json": json.dumps({k:v for k,v in result.items() if k not in FIELDS
                                              and isinstance(v, (int,float,bool))})}
            for k in FIELDS:
                row[k] = json.dumps(result[k]) if result.get(k) is not None else ""
            writer.writerow(row)
            traces.write(json.dumps({"attempt": i, "events": events}) + "\n")
            data.flush()
            traces.flush()
            if i == 1 or i % 25 == 0 or error:
                print(f"{i}/{len(designs)} {cfg['scenario']} {cfg['mode']} {error}", flush=True)
    analyse(out)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--profile", choices=PROFILES, default="smoke")
    p.add_argument("--trials", type=int, help="Override trials per scenario per mode")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--delay", type=int, default=500)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--speed", type=int, choices=range(1, 6), default=3)
    p.add_argument("--decoys", type=int, choices=range(1, 6), default=2)
    p.add_argument("--scenarios", type=lambda s: parse_list(s, SCENARIOS+["random"]), default=SCENARIOS)
    p.add_argument("--modes", type=lambda m: parse_list(m, MODES), default=LEGACY_MODES)
    p.add_argument("--live", action="store_true", help="Use paid provider on generated challenge images")
    p.add_argument("--max-requests", type=int, default=0, help="Live admission budget, reserves 3 calls per run")
    p.add_argument("--out", type=Path, default=ROOT / "benchmarks/results")
    p.add_argument("--analyse", type=Path, help="Regenerate statistics only, without running trials")
    args = p.parse_args()
    if args.analyse:
        return analyse(args.analyse)
    if args.trials is None:
        args.trials = PROFILES[args.profile]
    if not (1 <= args.trials <= 1000 and 0 <= args.delay <= 3000 and 1 <= args.fps <= 60):
        p.error("Require 1–1000 trials, 0–3000 ms delay and 1–60 FPS")
    if args.live:
        if "responsive" in args.modes:
            p.error("Responsive mode is offline only")
        if args.out.resolve() == (ROOT / "benchmarks/results").resolve():
            p.error("Use a separate --out directory for live runs")
        if not os.getenv("OPENAI_API_KEY"):
            p.error("OPENAI_API_KEY missing")
        reserve = 3 * args.trials * len(args.scenarios) * len(args.modes)
        if args.max_requests < reserve:
            p.error(f"This plan reserves up to {reserve} provider calls. Reduce its size or set --max-requests.")
    path = args.out / "manifest.json"
    if path.exists() and json.loads(path.read_text(encoding="utf8"))["live"] != args.live:
        p.error("Select a separate directory for this provider")
    from engine import run
    run_trials(args, run)


if __name__ == "__main__":
    main()
