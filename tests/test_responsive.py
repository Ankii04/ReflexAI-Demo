"""Tests for the offline-only revision handoff; no model/key/OS input."""
import threading
import unittest
from unittest.mock import patch

import engine
import server


class ResponsiveTests(unittest.TestCase):
    def test_non_cooperative_stale_worker_does_not_block_revision(self):
        events = []
        res = engine.run({"scenario":"stale","mode":"responsive","delay":500},
                         events.append, threading.Event())
        self.assertTrue(res["success"], res)
        self.assertEqual(res["wrong"], 0)
        self.assertEqual(res["requests"], 2)
        self.assertEqual(res["superseded"], 1)
        self.assertEqual(res["late_ignored"], 1)
        self.assertEqual(res["peak_inflight"], 2)
        plans = [e for e in events if e["lane"] == "inference" and e.get("intent_revision")]
        self.assertEqual([e["intent_revision"] for e in plans], [1, 2])
        late = next(e for e in events if "retired response" in e["detail"])
        self.assertLess(plans[1]["ms"], late["ms"])
        clicks = [e for e in events if e["detail"].startswith("Pointer down")]
        self.assertEqual(len(clicks), 1)

    def test_cancellation_during_response_never_dispatches(self):
        cancel = threading.Event()
        def emit(e):
            if "retired partial" in e["detail"]:
                cancel.set()
        result = engine.run({"scenario":"stale","mode":"responsive","delay":350}, emit, cancel)
        self.assertTrue(result["aborted"])
        self.assertIsNone(result["first_action_ms"])

    def test_responsive_is_offline_only(self):
        with self.assertRaisesRegex(ValueError, "offline only"):
            engine.run({"mode":"responsive","live":True}, lambda e:None, threading.Event())
        with self.assertRaisesRegex(ValueError, "offline only"):
            server.validate({"mode":"responsive","live":True})

    def test_bounded_workers_across_runs(self):
        gate = threading.Event()
        def blocked(*args):
            gate.wait(3)
            return None
        # Wait for any previous short-lived simulated stale task to retire.
        first = second = None
        with patch("engine.plan", side_effect=blocked):
            try:
                for _ in range(100):
                    first = engine.start_worker(bounded=True)
                    if first is not None:
                        break
                    threading.Event().wait(.01)
                self.assertIsNotNone(first)
                for _ in range(100):
                    second = engine.start_worker(bounded=True)
                    if second is not None:
                        break
                    threading.Event().wait(.01)
                self.assertIsNotNone(second)
                self.assertIsNone(engine.start_worker(bounded=True))
            finally:
                gate.set()
                for f in (first,second):
                    if f is not None:
                        f.result(timeout=4)

    def test_static_and_moving_targets_remain_intact(self):
        for scene in ("static", "move", "injection", "recovery"):
            with self.subTest(scene=scene):
                result = engine.run({"scenario":scene,"mode":"responsive","delay":250},
                                    lambda e:None, threading.Event())
                self.assertTrue(result["success"], result)
                self.assertEqual(result["wrong"], 0)
                self.assertLessEqual(result["attempts"], 3)
                self.assertLessEqual(result["peak_inflight"], 2)
