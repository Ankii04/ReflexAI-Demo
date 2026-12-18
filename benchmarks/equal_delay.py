"""Equal simulated response time in all modes. Isolate the response-tail assumption."""
import argparse
from pathlib import Path
from unittest.mock import patch
import engine
from benchmarks.runner import run_trials, SCENARIOS

def no_tail(frame,target,cfg,obsolete):
    assert cfg["live"] is False and cfg["mode"]!="hybrid"
    frame.image.png()
    delay=cfg["delay"]/1000 + (.25 if cfg["scenario"]=="delay" else 0)
    if not obsolete.wait(delay):
        return engine.match(frame.image,target)

if __name__=="__main__":
    args=argparse.Namespace(profile="equal-delay",trials=3,seed=42,delay=500,
        fps=30,speed=3,decoys=2,scenarios=SCENARIOS,modes=["sequential","concurrent","full"],
        live=False,max_requests=0,out=Path("benchmarks/equal_delay"))
    with patch.object(engine,"plan",no_tail):
        run_trials(args,engine.run)
