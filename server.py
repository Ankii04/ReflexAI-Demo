"""Loopback challenge server. Never forwards commands to the desktop."""
import argparse
import base64
import json
import os
import secrets
import threading
import webbrowser
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl
import engine
import provider

ROOT = Path(__file__).resolve().parent
DEFAULT = dict(scenario="move",mode="full",seed=42,delay=500,live=False,
               target="blue",fps=30,decoys=2,speed=3)
OPTIONS = dict(scenario="static move decoy overlay interrupt flood delay stale noise injection recovery switch random",
               mode="sequential concurrent speculative full hybrid responsive",target="blue green orange")
BOUNDS = dict(seed=(0,2147483647),delay=(0,3000),fps=(1,60),decoys=(1,5),speed=(1,5))


def validate(data):
    if not isinstance(data,dict) or data.keys()-DEFAULT.keys():
        raise ValueError("Unexpected configuration")
    c = DEFAULT | data
    for key, values in OPTIONS.items():
        if c[key] not in values.split():
            raise ValueError("Invalid "+key)
    for key,(low,high) in BOUNDS.items():
        if type(c[key]) is not int or not low <= c[key] <= high:
            raise ValueError("Invalid "+key)
    if type(c["live"]) is not bool:
        raise ValueError("Invalid provider")
    if c["mode"] == "responsive" and c["live"]:
        raise ValueError("Responsive mode is offline only")
    return c


class Lab:
    def __init__(self):
        self.lock = threading.RLock()
        self.stop = threading.Event()
        self.state = dict(config=DEFAULT, running=False, result=None, history=[], events=[],
                          available=bool(os.getenv("OPENAI_API_KEY")),
                          image=base64.b64encode(engine.preview(DEFAULT.copy())).decode())

    def emit(self,event):
        with self.lock:
            event = dict(event)
            image = event.pop("image",None)
            if image:
                self.state["image"] = image
            events = self.state["events"]
            events.append(event)
            del events[:-250]

    def start(self,data):
        config = validate(data)
        with self.lock:
            if self.state["running"]:
                raise ValueError("Stop current run first")
            if config["live"] and not self.state["available"]:
                raise ValueError("No server API key")
            self.stop.clear()
            self.state.update(running=True,config=config,events=[],result=None)
            threading.Thread(target=self.worker,args=(config,),daemon=True).start()

    def worker(self,config):
        try:
            result = engine.run(config.copy(),self.emit,self.stop)
        except Exception as exc:
            self.emit(dict(ms=0,lane="recovery",detail="Run failed: "+type(exc).__name__))
            result = dict(success=False,status="error",latency_ms=None,verified_ms=None,
                          requests=0,frames=0,replaced=0,rejected=0,wrong=0)
        with self.lock:
            self.state.update(running=False,result=result)
            history = self.state["history"]
            history.insert(0,dict(config=config,events=self.state["events"],result=result))
            del history[15:]

    def snapshot(self):
        sets = {}
        for folder in ("results","extended","equal_delay","responsive"):
            try:
                base = ROOT/"benchmarks"/folder
                meta = json.loads((base/"manifest.json").read_text(encoding="utf-8"))
                if meta["live"] is False:
                    sets[folder] = json.loads((base/"summary.json").read_text(encoding="utf-8"))
            except (OSError, ValueError, KeyError):
                continue
        bench = sets.get("results",[])
        with self.lock:
            return json.dumps(dict(self.state,benchmarks=bench,datasets=sets,usage=provider.usage()),allow_nan=False).encode()


class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def allowed(self):
        host = "127.0.0.1:"+str(self.server.server_port)
        return (self.headers.get("Host")==host and
                self.headers.get("Origin","http://"+host)=="http://"+host and
                self.headers.get("Sec-Fetch-Site","none") in ("none","same-origin"))

    def send(self,data,mime="application/json",code=200,cookie=False):
        self.send_response(code)
        self.send_header("Content-Type",mime)
        self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Security-Policy","default-src 'self'; frame-ancestors 'none'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'")
        self.send_header("X-Content-Type-Options","nosniff")
        if cookie:
            self.send_header("Set-Cookie",f"reflex={self.server.token}; SameSite=Strict; HttpOnly; Path=/")
        self.end_headers()
        try:
            self.wfile.write(data)
        except (ConnectionAbortedError,ConnectionResetError,BrokenPipeError):
            pass

    def auth(self):
        c = SimpleCookie(self.headers.get("Cookie",""))
        return "reflex" in c and secrets.compare_digest(c["reflex"].value,self.server.token)

    def do_GET(self):
        if not self.allowed():
            return self.send_error(403)
        url = urlsplit(self.path)
        if url.path in ("/","/index.html","/app.js","/style.css"):
            name = url.path.lstrip("/") or "index.html"
            mime = {"html":"text/html","css":"text/css","js":"text/javascript"}[name.split(".")[1]]
            return self.send((ROOT/"web"/name).read_bytes(),mime+"; charset=utf-8",cookie=name=="index.html")
        if not self.auth():
            return self.send_error(403)
        if url.path=="/api/state":
            return self.send(self.server.lab.snapshot())
        if url.path=="/preview":
            try:
                c = {k:int(v) if k in BOUNDS else v for k,v in parse_qsl(url.query) if k!="live"}
                return self.send(engine.preview(validate(c)),"image/png")
            except ValueError:
                return self.send_error(400)
        self.send_error(404)

    def do_POST(self):
        if not self.allowed() or not self.auth() or self.headers.get_content_type()!="application/json":
            return self.send_error(403)
        try:
            size = int(self.headers.get("Content-Length","0"))
            if not 0 < size < 4096:
                raise ValueError("Invalid body")
            data = json.loads(self.rfile.read(size))
            if self.path == "/api/run":
                self.server.lab.start(data)
            elif self.path == "/api/stop":
                self.server.lab.stop.set()
            elif self.path == "/api/shutdown":
                self.server.lab.stop.set()
                threading.Thread(target=self.server.shutdown,daemon=True).start()
            else:
                return self.send_error(404)
            self.send(b'{"ok":true}')
        except ValueError as exc:
            self.send(json.dumps({"error":str(exc)}).encode(),code=400)


def create(port):
    lab = Lab()
    server = ThreadingHTTPServer(("127.0.0.1",port),Handler)
    server.token = secrets.token_hex(32)
    server.lab = lab
    return server


if __name__=="__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--port",type=int,default=8765)
    cli.add_argument("--open",action="store_true")
    args = cli.parse_args()
    with create(args.port) as server:
        url = f"http://127.0.0.1:{server.server_port}/"
        print(url,flush=True)
        if args.open:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            server.lab.stop.set()
