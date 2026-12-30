"""Replay actual offline engine events as a slowed, silent evidence video.
Requires Pillow and ffmpeg; no screen capture, microphone, paid API or OS input.
"""
import argparse
import base64
import io
import subprocess
import threading
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import engine


def font(size):
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default(size=size)


def render(output):
    trials = []
    for mode in ("full","responsive"):
        events = []
        result = engine.run(dict(mode=mode,scenario="stale",seed=42,delay=500),
                            events.append,threading.Event())
        assert result["success"] and not result["wrong"], result
        trials.append((mode, events, result))
    width,height,fps = 1280,720,24
    colors={"capture":"#88a2ba","speech":"#9fd5ff","inference":"#c7b6ff",
            "validation":"#ffcc89","execution":"#72edc4","recovery":"#eba6a6"}
    titles={"full":"Full ReflexAI (baseline)","responsive":"Responsive (new mode)"}
    proc=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo",
        "-pix_fmt","rgb24","-s",f"{width}x{height}","-r",str(fps),"-i","-",
        "-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",str(output)],
        stdin=subprocess.PIPE)
    try:
        for mode,events,result in trials:
            # 7 seconds per trial; stretch actual event timestamps 5x.
            for frame in range(7*fps):
                elapsed=min(frame/fps*200,events[-1]["ms"])
                visible=[e for e in events if e["ms"]<=elapsed]
                if not visible: visible=events[:1]
                image=Image.new("RGB",(width,height),"#101d2c");d=ImageDraw.Draw(image)
                d.text((28,22),"REFLEXAI  /  REVISION HANDOFF",font=font(20),fill="#78e7cb")
                d.text((28,57),titles[mode],font=font(39),fill="#ecf2f7")
                d.text((28,111),"Actual engine event replay • simulated speech and inference • slowed 5×",font=font(19),fill="#b6c6d5")
                d.rounded_rectangle((28,151,692,535),16,fill="#162a3e")
                board=next((e for e in reversed(visible) if e.get("image")),None)
                if board:
                    data=base64.b64decode(board["image"])
                    im=Image.open(io.BytesIO(data)).convert("RGB")
                    image.paste(im,(40,163))
                d.text((28,555),f"Trace time {elapsed:6.1f} ms",font=font(25),fill="#fff")
                if elapsed>=events[-1]["ms"]:
                    d.text((28,603),f"Verified: {result['latency_ms']:.1f} ms after scripted speech end",
                           font=font(23),fill="#78e7cb")
                d.text((720,151),"FLIGHT RECORDER",font=font(22),fill="#e7f1ff")
                for i,e in enumerate(visible[-9:]):
                    y=190+i*48
                    detail=e["detail"]
                    if len(detail)>48:detail=detail[:45]+"..."
                    d.text((720,y),f"{e['ms']:7.1f} ms  {e['lane'].upper()}",font=font(16),fill=colors.get(e["lane"],"#e3edf7"))
                    d.text((720,y+20),detail,font=font(17),fill="#dce6ef")
                d.text((28,677),"Synthetic target board only; no live model or OS performance claim.",font=font(17),fill="#93a9be")
                proc.stdin.write(image.tobytes())
        proc.stdin.close()
        if proc.wait(): raise RuntimeError("ffmpeg failed")
    finally:
        if proc.poll() is None:
            proc.kill()
    for mode,_,result in trials: print(mode,result,flush=True)


if __name__ == "__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output",type=Path,default=Path("ReflexAI_Responsive_Trace.mp4"))
    render(ap.parse_args().output)
