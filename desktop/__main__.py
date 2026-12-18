"""Run from the repository root with python -m desktop."""
import argparse
import tempfile
from .adapters import build
import os
from pathlib import Path
from queue import Queue, Empty
import subprocess
from threading import Thread
from time import monotonic, sleep

from .surface import Window, WIDTH, HEIGHT, LABELS, center, validate, hit, patch
from .native import png


def listen(queue,helper):
    proc = subprocess.Popen([helper,"mic"],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                            errors="replace", creationflags=subprocess.CREATE_NO_WINDOW)
    def read():
        for line in proc.stdout:
            kind,_,text = line.strip().partition(" ")
            queue.put((kind,text))
        queue.put(("closed",""))
    Thread(target=read,daemon=True).start()
    return proc


def infer(out, request, vision, full):
    rev,name,frame,start,labels = request
    try:
        if vision:
            from provider import locate
            point = locate(png(frame,WIDTH,HEIGHT),"Click "+name.upper(),wait_full=full)
        else:
            point = center(labels.index(name))
        out.put((request,point,None))
    except Exception as exc:
        out.put((request,None,type(exc).__name__))


def self_test():
    w = Window("Private offscreen test",True)
    try:
        a = w.frame()
        assert len({patch(a,i) for i in range(6)})==6
        w.labels.reverse()
        index = validate(a,w.frame(),*center(0))
        assert index==5
        x,y = center(index)
        # Deliver mouse messages only to the hidden, owned test control.
        for msg in (0x201,0x202):
            w.send(w.panel,msg,int(msg==0x201),x | (y<<16))
        assert w.selected==index and patch(w.frame(),index)!=patch(a,0)
        assert png(a,WIDTH,HEIGHT).startswith(b"\x89PNG")
        print("PASS: hidden Win32 panel, six unique patches, relocation, mouse and visual effect")
    finally:
        w.destroy(w.main)


def run(args):
    events, answers = Queue(64), Queue(1)
    title = "ReflexAI   |   " + ("OpenAI panel only" if args.vision else "Local labels")
    directory = tempfile.TemporaryDirectory()
    helper = None
    try:
        helper = build(directory.name)
    except (OSError,subprocess.SubprocessError) as exc:
        print("Optional speech and Calculator unavailable:",exc)
    calc = None
    w = Window(title+("   |   MIC requested" if args.mic else "   |   Mic off"))
    bridge = None
    proc = None
    rev = frames = 0
    pending = latest = None
    busy = False
    deadline = 0
    def report(text):
        print(text,flush=True)
        w.set(w.status,text)
    try:
        if args.browser_mic:
            from .browser_voice import serve
            bridge = serve(events)
            report("Enable speech in the browser, then return focus here.")
        elif args.mic and helper:
            proc = listen(events,helper)
        elif args.mic:
            report("Microphone unavailable. Check .NET Framework installation.")
        while w.running:
            w.pump()
            if not w.running or w.key(0x77)&0x8000:
                break
            if calc:
                if calc.poll() is not None:
                    report(calc.stdout.read().strip() or "Calculator operation ended")
                    calc = None
                elif monotonic()-calc_start>15:
                    calc.kill()
                    calc.wait()
                    report("Calculator timeout")
                    calc = None
            now = monotonic()
            if not args.sequential and now>=deadline:
                latest = w.frame()
                frames += 1
                deadline = now+1/args.fps
            commands = []
            while not events.empty():
                kind,text = events.get()
                if kind in ("begin","reject","closed"):
                    rev += 1
                    pending = None
                    commands = [s for s in commands if s == "stop"]
                    if calc and kind=="begin":
                        calc.kill()
                        calc.wait()
                        calc = None
                        report("Calculator task interrupted")
                if kind=="ready":
                    w.set(w.main,title+"   |   MIC ON")
                    report("Microphone listening")
                elif kind=="closed":
                    w.set(w.main,title+"   |   Mic unavailable")
                    report("Microphone closed. Check Windows speech and mic permissions.")
                elif kind=="partial":
                    report("Hearing: "+text)
                    if text in ("stop","cancel"):
                        commands.append("cancel")
                elif kind=="final":
                    commands.append(text)
            commands.extend(w.events)
            w.events.clear()
            if any(c.strip().lower()=="stop" for c in commands):
                break
            # A burst of finalized instructions must not commit the older ones.
            for command in commands[-1:]:
                raw = command.strip()
                cmd = raw.lower()
                if cmd=="shuffle":
                    w.shuffle()
                    report("Layout shuffled. Pending targets will be rechecked.")
                    continue
                rev += 1
                pending = None
                if calc:
                    calc.kill()
                    calc.wait()
                    calc = None
                if not w.active(w.panel):
                    report("Rejected: focus the ReflexAI window.")
                elif cmd=="cancel":
                    report("Pending actions invalidated.")
                elif cmd in ("calculate 245 * 18","calculate 245 x 18","calculate two forty five times eighteen"):
                    if helper:
                        calc_start = monotonic()
                        calc = subprocess.Popen([helper,"calculate"],stdout=subprocess.PIPE,
                                                stderr=subprocess.STDOUT,text=True,errors="replace",
                                                creationflags=subprocess.CREATE_NO_WINDOW)
                        report("Waiting for a new Calculator. Keep it in front. F8 aborts.")
                    else:
                        report("Calculator helper unavailable. Check .NET Framework.")
                elif cmd in ("open calculator","open notepad"):
                    app = "calc.exe" if cmd=="open calculator" else "notepad.exe"
                    subprocess.Popen([str(Path(os.environ["SystemRoot"])/"System32"/app)])
                    report("Launch requested. Return focus to this panel for more commands.")
                elif cmd.startswith("type ") and len(raw)<=125:
                    w.set(w.pad,raw[5:])
                    report("Scratchpad verified" if w.value(w.pad)==raw[5:] else "Text mismatch")
                elif cmd.startswith("click ") and cmd[6:] in LABELS:
                    pending = (rev,cmd[6:],monotonic())
                    report("Locating "+cmd[6:]+" ...")
                else:
                    report("Try click bravo, type hello world, open calculator or cancel.")
            try:
                request,point,error = answers.get_nowait()
            except Empty:
                pass
            else:
                busy = False
                token,name,frame,start,_ = request
                if token==rev:
                    try:
                        if error:
                            raise ValueError("Inference failed: "+error)
                        if monotonic()-start > 8:
                            raise ValueError("Expired")
                        current = w.frame()
                        idx = validate(frame,current,*point)
                        # Independent policy guard. Never substitute a known answer for a model miss.
                        if w.labels[idx]!=name:
                            raise ValueError("Wrong label")
                        if w.key(0x77)&0x8000:
                            break
                        if not events.empty():
                            raise ValueError("New speech event before dispatch")
                        w.click(w.panel,*center(idx))
                        effect = patch(current,idx)!=patch(w.frame(),idx)
                        if w.selected!=idx:
                            raise ValueError("Click not observed")
                        result = "changed" if effect else "already selected"
                        report(f"{name} / {result} / {(monotonic()-start)*1000:.1f} ms after command / "
                               f"moved={idx!=hit(*point)} / {frames} background frames")
                    except (ValueError, PermissionError) as exc:
                        report("Rejected: "+str(exc))
            if pending and not busy:
                token,name,start = pending
                pending = None
                if monotonic()-start>8 or not w.active(w.panel):
                    report("Expired or lost focus")
                    continue
                frame = w.frame() if args.sequential or latest is None else latest
                # Local semantic selection uses its own synchronized label snapshot.
                if not args.vision:
                    frame = w.frame()
                request = (token,name,frame,start,w.labels.copy())
                busy = True
                Thread(target=infer,args=(answers,request,args.vision,args.sequential),daemon=True).start()
            sleep(.004)
    finally:
        if bridge:
            bridge.shutdown()
            bridge.server_close()
        if proc:
            if proc.poll() is None:
                proc.terminate()
            proc.wait()
        if calc:
            calc.kill()
            calc.wait()
        w.destroy(w.main)
        directory.cleanup()


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mic = parser.add_mutually_exclusive_group()
    mic.add_argument("--browser-mic",action="store_true",help="Opt in to browser speech for panel commands")
    mic.add_argument("--mic",action="store_true",help="Use local Windows English speech")
    parser.add_argument("--vision",action="store_true",help="Send target panel only to OpenAI")
    parser.add_argument("--sequential",action="store_true",help="On-demand capture, full reply")
    parser.add_argument("--self-test",action="store_true",help="Only test a hidden local control")
    parser.add_argument("--fps",type=int,default=30)
    options = parser.parse_args()
    if os.name!="nt" or not 1<=options.fps<=60:
        parser.error("Windows and 1-60 FPS required")
    if options.self_test:
        self_test()
    elif options.vision and not os.environ.get("OPENAI_API_KEY"):
        parser.error("Set OPENAI_API_KEY in this process first")
    else:
        run(options)
