"""Compile local, fixed Windows speech and Calculator adapters with .NET Framework."""
from pathlib import Path
import os
import subprocess
import tempfile


def build(directory):
    framework = Path(os.environ["SystemRoot"])/"Microsoft.NET"/"Framework64"/"v4.0.30319"
    target = Path(directory)/"ReflexNative.exe"
    sources = [Path(__file__).with_name(name) for name in ("Speech.cs","Calculator.cs")]
    refs = ["System.Speech","UIAutomationClient","UIAutomationTypes","WindowsBase"]
    subprocess.run([framework/"csc.exe","/nologo","/target:exe","/out:"+str(target),
                    *["/r:"+str(framework/"WPF"/(r+".dll")) for r in refs], *sources],
                   check=True,timeout=30)
    return target


if __name__=="__main__":
    with tempfile.TemporaryDirectory() as directory:
        subprocess.run([build(directory),"test"],check=True,timeout=30)


