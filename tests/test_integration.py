from http.client import HTTPConnection
import json
import threading
import unittest
from queue import Queue
from unittest.mock import patch
import time
import provider
import server
from desktop.browser_voice import event, serve


def stream(*tokens):
    for part in tokens:
        yield b"data: "+json.dumps(dict(type="response.output_text.delta",delta=part)).encode()
    yield b'data: {"type":"response.completed","response":{"usage":{"input_tokens":10}}}'


class ProviderTest(unittest.TestCase):
    def test_early_return(self):
        it = stream('{"x":4,','"y":2}')
        self.assertEqual(provider.parse(it,10,3),(4,2))
        self.assertIn(b"completed",next(it))

    def test_full_wait(self):
        usage=[]
        self.assertEqual(provider.parse(stream('{"x":4,"y":2}'),10,3,True,usage.append),(4,2))
        self.assertEqual(usage,[{"input_tokens":10}])

    def test_rejections(self):
        for text in ('{"x":1,"x":2,"y":1}','{"x":3,"y":1}','{"x":true,"y":1}',
                     '{"x":1.0,"y":1}', '{"y":2}', '{"x":-1,"y":0}', '{"x":2,',
                     '{"action":"run","x":2,"y":1}','{"x":2,"y":1}{}'," "*300):
            with self.subTest(text=text), self.assertRaises(ValueError):
                provider.parse(stream(text),3,3)

    def test_incomplete(self):
        with self.assertRaises(ValueError):
            provider.parse([next(stream('{"x":1,"y":1}'))],3,3,True)

    def test_no_key(self):
        with patch.dict("os.environ",{"OPENAI_API_KEY":""}),self.assertRaises(ValueError):
            provider.locate(b"", "click")


class ServerTest(unittest.TestCase):
    def setUp(self):
        self.srv=server.create(0)
        self.t=threading.Thread(target=self.srv.serve_forever,args=(.01,),daemon=True)
        self.t.start()
        self.headers={"Content-Type":"application/json","Cookie":"reflex="+self.srv.token}

    def tearDown(self):
        self.srv.lab.stop.set()
        self.srv.shutdown()
        self.srv.server_close()
        self.t.join()

    def request(self,path,body=None,**headers):
        c=HTTPConnection("127.0.0.1",self.srv.server_port,timeout=3)
        c.request("POST" if body is not None else "GET",path,
                  json.dumps(body) if body is not None else None,self.headers|headers)
        r=c.getresponse()
        data=r.read()
        c.close()
        return r.status,data

    def test_guards(self):
        for h in [dict(Cookie=""),dict(Origin="https://example.org"),dict(Host="invalid")]:
            self.assertEqual(self.request("/api/run",{},**h)[0],403)
        self.assertEqual(self.request("/.env")[0],404)
        for cfg in ({"live":"true"},{"delay":-1},{"fps":False},{"foo":1},{"scenario":"abc"}):
            self.assertEqual(self.request("/api/run",cfg)[0],400)

    def test_cancel(self):
        self.assertEqual(self.request("/api/run",{"delay":2500})[0],200)
        self.assertEqual(self.request("/api/run",{})[0],400)
        self.assertEqual(self.request("/api/stop",{})[0],200)
        for _ in range(100):
            state=json.loads(self.request("/api/state")[1])
            if not state["running"]:
                break
            time.sleep(.01)
        self.assertTrue(state["result"]["aborted"])
        self.assertEqual(state["result"]["wrong"],0)

    def test_responsive_api(self):
        self.assertEqual(self.request("/api/run",{"mode":"responsive","live":True})[0],400)
        self.assertEqual(self.request("/api/run",{"mode":"responsive","scenario":"stale","delay":500})[0],200)
        for _ in range(300):
            state=json.loads(self.request("/api/state")[1])
            if not state["running"]:
                break
            time.sleep(.01)
        self.assertFalse(state["running"])
        self.assertTrue(state["result"]["success"])
        self.assertEqual(state["result"]["wrong"],0)
        self.assertEqual(state["result"]["superseded"],1)
        self.assertTrue(any("retired partial plan" in e["detail"] for e in state["events"]))
        if "responsive" in state["datasets"]:
            self.assertEqual({r["mode"] for r in state["datasets"]["responsive"]},{"full","responsive"})

    def test_board(self):
        self.assertIn(b"ReflexAI",self.request("/")[1])
        self.assertTrue(self.request("/preview?seed=2")[1].startswith(b"\x89PNG"))
        self.assertEqual(self.request("/api/run",{"scenario":"static","delay":0})[0],200)
        for _ in range(120):
            state=json.loads(self.request("/api/state")[1])
            if not state["running"]:
                break
            time.sleep(.01)
        self.assertTrue(state["history"][0]["result"]["success"])
        self.assertTrue(all("image" not in e for e in state["events"]))


class VoiceTest(unittest.TestCase):
    def test_filter(self):
        for text in ("open calculator","click hotel then stop","type secret","click invalid"):
            with self.assertRaises(ValueError):
                event(dict(kind="final",text=text))

    def test_loopback(self):
        q=Queue(8)
        with patch("webbrowser.open"):
            srv=serve(q)
        try:
            for origin,expected in (("invalid",403),("http://"+srv.host,204)):
                conn=HTTPConnection(srv.host,timeout=2)
                conn.request("POST","/"+srv.token,json.dumps(dict(kind="final",text="click bravo")),
                             {"Origin":origin,"Content-Type":"application/json"})
                self.assertEqual(conn.getresponse().status,expected)
                conn.close()
            self.assertEqual(q.get_nowait(),("final","click bravo"))
            self.assertTrue(q.empty())
        finally:
            srv.shutdown()
            srv.server_close()
