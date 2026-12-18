"""Use a tiny stub to test experiment bookkeeping without touching the computer."""
import argparse
import csv
import json
from pathlib import Path
import tempfile
import unittest

from benchmarks import runner


class RunnerTests(unittest.TestCase):
    def options(self, folder):
        return argparse.Namespace(out=Path(folder), trials=2, seed=123, scenarios=["move", "static"],
                                  modes=["sequential", "full"], decoys=2, delay=50,
                                  speed=1, fps=30, live=False)

    def test_pair_replay(self):
        opts = self.options(".")
        plan = list(runner.plan(opts))
        self.assertEqual(plan, list(runner.plan(opts)))
        self.assertEqual(len(plan), 8)
        for (i, a), (j, b) in zip(plan[::2], plan[1::2]):
            self.assertEqual(i, j)
            self.assertNotEqual(a.pop("mode"), b.pop("mode"))
            self.assertEqual(a, b)

    def test_failed_trials_retained_images_removed(self):
        def fake(config, emit, cancel):
            emit({"ms": 20, "detail": "test", "image":"private image", "lane":"test"})
            if config["mode"] == "sequential":
                raise TimeoutError("private provider data")
            return dict(success=True, latency_ms=45, verified_ms=55, wrong=0, requests=1)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            runner.run_trials(self.options(folder), fake)
            summary = json.loads((folder/"summary.json").read_text())
            self.assertEqual(len(summary), 4)
            self.assertEqual(summary[0]["exceptions"], 2)
            self.assertIsNone(summary[0]["p50"])
            self.assertEqual(summary[1]["under_1s"], 1)
            self.assertEqual(summary[1]["verified_p50"], 55)
            with (folder/"raw_results.csv").open(newline="") as f:
                self.assertEqual(len(list(csv.DictReader(f))), 8)
            for path in folder.iterdir():
                self.assertNotIn("private", path.read_text(encoding="utf8"))

    def test_bootstrap_and_matching(self):
        rows = [dict(scenario="move", mode=m, block=i, wrong=0, success=True, latency_ms=ms)
                for i in range(12) for m, ms in [("sequential", 200), ("full", 150)]]
        rows[0]["wrong"] = 1
        out, = runner.comparisons(rows)
        self.assertEqual(out["pairs"], 12)
        self.assertEqual(out["matched_correct"], 11)
        self.assertEqual(out["saved_ms_ci95"], [50, 50])
        self.assertEqual(out["p50_improvement_pct"], 25)

    def test_distribution(self):
        self.assertEqual(runner.quantile([4, 1, 2, 3], .5), 2.5)
        self.assertIsNone(runner.quantile([], .95))
        self.assertEqual(runner.wilson(0, 10)[0], 0)
        self.assertEqual(runner.wilson(10, 10)[1], 1)
