"""Capture only an owned hidden panel. No audio or user input."""
import argparse, json, time, tracemalloc
from pathlib import Path
from desktop.surface import Window
from provider import usage

def idle(seconds):
    w = Window("Reflex idle check",True)
    start = time.monotonic()
    cpu = time.process_time()
    frames = 0
    latest = None
    changes = 0
    tracemalloc.start()
    try:
        while time.monotonic()-start < seconds:
            w.pump()
            frame = w.frame()
            if latest!=frame:
                changes += 1
            latest = frame
            frames += 1
            time.sleep(.2)
        return dict(test="owned hidden window observation only, no speech or planning",
                    seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,
                    frames=frames,changes=changes,peak_python_bytes=tracemalloc.get_traced_memory()[1],
                    requests=usage()["calls"])
    finally:
        w.destroy(w.main)
        tracemalloc.stop()

if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--seconds",type=int,default=600)
    result=idle(cli.parse_args().seconds)
    print(result)
    Path("idle.json").write_text(json.dumps(result,indent=2))
