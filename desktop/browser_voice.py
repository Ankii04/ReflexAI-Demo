"""An opt-in alternative to local SAPI. Browser receives no screen or system data."""
import json
import secrets
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from queue import Full
from .surface import LABELS

ALLOWED = {"click "+name for name in LABELS} | {"stop","cancel","shuffle","type hello world"}

def event(data):
    kind = data.get("kind")
    text = data.get("text","")
    if kind in ("ready","closed","begin","reject") and not text:
        return kind,""
    if kind in ("partial","final") and isinstance(text,str) and text in ALLOWED:
        return kind,text
    raise ValueError("Rejected speech message")


class Voice(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def valid(self):
        return self.headers.get("Host")==self.server.host and self.path=="/"+self.server.token

    def do_GET(self):
        if not self.valid():
            return self.send_error(404)
        content=Path(__file__).with_name("voice.html").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Cache-Control","no-store")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("Content-Security-Policy","default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self):
        if not self.valid() or self.headers.get("Origin")!="http://"+self.server.host:
            return self.send_error(403)
        try:
            n=int(self.headers.get("Content-Length",0))
            if not 0<n<=128 or self.headers.get_content_type()!="application/json":
                raise ValueError()
            self.server.events.put_nowait(event(json.loads(self.rfile.read(n))))
        except (ValueError,TypeError,AttributeError,Full):
            return self.send_error(400)
        self.send_response(204)
        self.end_headers()


def serve(events):
    srv=ThreadingHTTPServer(("127.0.0.1",0),Voice)
    srv.events=events
    srv.host=f"127.0.0.1:{srv.server_port}"
    srv.token=secrets.token_hex(24)
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    webbrowser.open("http://"+srv.host+"/"+srv.token)
    return srv
