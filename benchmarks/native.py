"""Native paired regression on an owned Win32 window. No microphone or OS-wide input."""
import argparse
import csv
import json
import random
import statistics
import time
from pathlib import Path
from desktop.native import png
from desktop.surface import LABELS, WIDTH, HEIGHT, Window, center, patch, validate
import provider

def ms():
    return time.perf_counter_ns()/1e6

def select(frame, name, templates, live, sequential):
    if live:
        return provider.locate(png(frame,WIDTH,HEIGHT), "Click "+name.upper(), wait_full=sequential)
    points = [center(i) for i in range(6) if patch(frame,i)==templates[name]]
    if len(points)!=1:
        raise ValueError("No unique local patch")
    return points[0]

def run(w, args):
    w.labels=list(LABELS)
    sample=w.frame()
    templates={name:patch(sample,i) for i,name in enumerate(LABELS)}
    rng=random.Random(42)
    rows=[]
    for seed in range(args.trials):
        labels=list(LABELS)
        rng.shuffle(labels)
        target=rng.choice(LABELS)
        for move in (False,True):
            for mode in rng.sample(["sequential","latest"],2):
                w.pump()
                w.selected=None
                w.labels=labels.copy()
                prep=ms()
                cached=w.frame() if mode=="latest" else None
                start=ms()
                row=dict(seed=seed,mode=mode,moved=move,source="openai" if args.live else "local",
                         target=target,prepare_ms=start-prep,success=False,error="",wrong=0)
                try:
                    before=cached if cached else w.frame()
                    captured=ms()
                    proposal=select(before,target,templates,args.live,mode=="sequential")
                    found=ms()
                    if move:
                        w.labels=w.labels[1:]+w.labels[:1]
                    fresh=w.frame()
                    idx=validate(before,fresh,*proposal)
                    if w.labels[idx]!=target:
                        raise ValueError("Bad proposal")
                    x,y=center(idx)
                    dispatch=ms()
                    for msg in (0x201,0x202):
                        w.send(w.panel,msg,int(msg==0x201),x | (y<<16))
                    after=w.frame()
                    row["wrong"]=int(w.selected!=idx)
                    row["success"]=not row["wrong"] and patch(after,idx)!=patch(fresh,idx)
                    row.update(capture_ms=captured-start,locate_ms=found-captured,
                               validate_ms=dispatch-found,action_ms=dispatch-start,verified_ms=ms()-start)
                except Exception as exc:
                    row["error"]=type(exc).__name__
                rows.append(row)
    return rows

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("--trials",type=int,default=30)
    cli.add_argument("--live",action="store_true")
    cli.add_argument("--max-requests",type=int,default=0)
    args=cli.parse_args()
    if not 1<=args.trials<=500:
        cli.error("trials must be 1 to 500")
    if args.live and 4*args.trials>min(args.max_requests,provider.LIMIT):
        cli.error("Requires four paid calls per seed within both limits")
    w=Window("Local native regression",True)
    try:
        rows=run(w,args)
    finally:
        w.destroy(w.main)
    folder=Path("benchmarks/native_live" if args.live else "benchmarks/native_local")
    folder.mkdir(exist_ok=True)
    with (folder/"trials.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,sorted(set().union(*(r.keys() for r in rows))))
        writer.writeheader()
        writer.writerows(rows)
    report=[]
    for mode in ("sequential","latest"):
        for move in (False,True):
            group=[r for r in rows if r["mode"]==mode and r["moved"]==move]
            good=[r for r in group if r["success"]]
            report.append(dict(mode=mode,moving=move,n=len(group),verified=len(good),
                         wrong=sum(r["wrong"] for r in group),
                         median_ms={k:round(statistics.median(r[k] for r in good),3)
                         for k in group[0] if k.endswith("_ms") and good}))
    result={"source":rows[0]["source"],"timing":"command-ready origin, no speech, private WM_PRINTCLIENT only",
            "groups":report,"usage":provider.usage()}
    (folder/"summary.json").write_text(json.dumps(result,indent=2))
    print(json.dumps(report,indent=2))
    if not all(r["success"] for r in rows):
        raise SystemExit(1)

if __name__=="__main__":
    main()
