import json
import os
import platform
import socket
import sys
from pathlib import Path

def diagnose():
    facts=dict(python=sys.version.split()[0],os=platform.platform(),logical_cpus=os.cpu_count(),
               key_configured=bool(os.getenv("OPENAI_API_KEY")),python_ok=sys.version_info>=(3,12))
    if os.name=="nt":
        import ctypes
        u=ctypes.windll.user32
        u.SetProcessDPIAware()
        facts.update(screen_pixels=[u.GetSystemMetrics(i) for i in (0,1)],
                     dpi=u.GetDpiForSystem(),monitors=u.GetSystemMetrics(80),
                     wave_input_devices=ctypes.windll.winmm.waveInGetNumDevs(),
                     compiler=(Path(os.environ["SystemRoot"])/"Microsoft.NET/Framework64/v4.0.30319/csc.exe").exists())
        class Status(ctypes.Structure):
            _fields_=[("length",ctypes.c_uint32),("load",ctypes.c_uint32),("total",ctypes.c_uint64),("rest",ctypes.c_uint64*6)]
        s=Status()
        s.length=ctypes.sizeof(s)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s)):
            facts["ram_gib"]=round(s.total/(1024**3),1)
    with socket.socket() as sock:
        facts["port_8765_in_use"]=sock.connect_ex(("127.0.0.1",8765))==0
    return facts

if __name__=="__main__":
    print(json.dumps(diagnose(),indent=2))
    print("No microphone or screen accessed. Test local speech with python -m desktop.adapters")
