"""Synthetic capture pressure. Does not read desktop content."""
import argparse, json, time, threading, tracemalloc, statistics, platform
from pathlib import Path
from provider import usage

def run(seconds, rate=30, consumer=2):
    lock = threading.Lock()
    end = threading.Event()
    slot = None
    total = replaced = 0
    ages = []
    def consume():
        nonlocal slot
        while not end.wait(1/consumer):
            with lock:
                if slot:
                    ages.append((time.perf_counter()-slot[0])*1000)
                    slot = None
    tracemalloc.start()
    thread = threading.Thread(target=consume)
    thread.start()
    start = time.perf_counter()
    try:
        while time.perf_counter()-start < seconds:
            frame = bytes([total%256])*(640*360*3)
            with lock:
                if slot:
                    replaced += 1
                slot = time.perf_counter(), frame
                total += 1
            time.sleep(max(0,start+total/rate-time.perf_counter()))
    finally:
        end.set()
        thread.join()
    elapsed = time.perf_counter()-start
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return dict(test="isolated synthetic single-slot producer/consumer, no agent or model",seconds=elapsed,
                python=platform.python_version(),frames=total,fps=total/elapsed,replaced=replaced,
                consumed=len(ages),pending=int(slot is not None),median_age_ms=statistics.median(ages) if ages else None,
                peak_traced_bytes=peak,provider_calls=usage()["calls"])

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds",type=float,default=10)
    result = run(parser.parse_args().seconds)
    print(json.dumps(result,indent=2))
    Path("pressure.json").write_text(json.dumps(result,indent=2))
