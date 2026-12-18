import threading
import unittest
from unittest.mock import patch

import engine


class EngineTests(unittest.TestCase):
    def trial(self, scenario, mode="full", **params):
        events = []
        result = engine.run(dict(scenario=scenario, mode=mode, **params), events.append,
                            threading.Event())
        self.assertTrue(result["success"], (scenario, result))
        self.assertEqual(result["wrong"], 0)
        self.assertLessEqual(result["attempts"], 3)
        self.assertGreaterEqual(result["latency_ms"], 0)
        self.assertGreaterEqual(result["verified_ms"], result["latency_ms"])
        self.assertIn("image", events[-1])
        return result

    def test_latest_only(self):
        slot = engine.Latest()
        for index in range(30):
            slot.publish(index, None)
        self.assertEqual(slot.replaced, 29)
        self.assertEqual(slot.take().when, 29)
        self.assertIsNone(slot.take())

    def test_randomized_pixels(self):
        for seed in range(10):
            world = engine.Fixture(dict(seed=seed, scenario="decoy"))
            state = world.state(0)
            image = world.render(state)
            for label in engine.COLORS:
                self.assertEqual(world.labels(state)[engine.hit(engine.match(image, label))], label)

    def test_ambiguous_target(self):
        c = engine.Canvas()
        for x, y in engine.CENTERS[:2]:
            engine.button(c, x, y, "blue", engine.COLORS["blue"])
        self.assertIsNone(engine.match(c, "blue"))

    def test_maximum_decoys(self):
        f = engine.Fixture(dict(scenario="decoy", decoys=5, target="orange"))
        self.assertEqual(f.order.count("copy"), 5)
        self.assertIsNotNone(engine.match(f.render(f.state(0)), "orange"))

    def test_stale_and_interrupted(self):
        for scene in ("interrupt", "stale"):
            self.assertEqual(self.trial(scene, delay=85)["speculative_discarded"], 1)

    def test_tracking(self):
        self.assertEqual(self.trial("move", delay=250, speed=1)["relocations"], 1)
        self.assertEqual(self.trial("move", mode="concurrent", delay=150, speed=1)["rejected"], 1)

    def test_recovery(self):
        self.assertEqual(self.trial("recovery", delay=10)["attempts"], 2)

    def test_speech_commit_barrier(self):
        self.assertEqual(self.trial("injection", mode="hybrid")["requests"], 0)

    def test_cancel_during_validation(self):
        cancel = threading.Event()

        def on_event(event):
            if event["lane"] == "validation":
                cancel.set()
        result = engine.run({"delay":0}, on_event, cancel)
        self.assertTrue(result["aborted"])
        self.assertIsNone(result["first_action_ms"])

    def test_wrong_provider_never_reaches_pointer(self):
        with patch("provider.locate", return_value=(0,0)):
            result = engine.run({"live":True}, lambda ev:None, threading.Event())
            self.assertEqual(result["rejected"], 3)
            self.assertEqual(result["status"], "retry limit")
            self.assertIsNone(result["first_action_ms"])

    def test_overlay_recovery(self):
        self.assertEqual(self.trial("overlay", delay=275)["rejected"], 1)

    def test_seeded_png(self):
        self.assertEqual(engine.preview({"seed":6}), engine.preview({"seed":6}))
        self.assertNotEqual(engine.preview({"seed":6}), engine.preview({"seed":7}))


if __name__ == "__main__":
    unittest.main()
