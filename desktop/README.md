# Private Windows panel

From the repository root, run these in PowerShell.

```powershell
python -m unittest desktop.test_desktop -v
python -m desktop --self-test
python -m desktop.adapters  # local synthesized speech test, no microphone
python -m desktop
python -m desktop --mic
python -m desktop --mic --vision --fps 30
python -m desktop --mic --vision --sequential
```

The window is an independent native client. Keep it in front. Press **Run** or Enter to issue a typed command. Use **Shuffle** while a request is in flight. Press **F8** (polled across the current interactive desktop), click **STOP**, or close the panel to terminate. **cancel** invalidates pending actions without exiting. Already dispatched inputs and billable network requests cannot be recalled.

| Command | Scope |
|---|---|
| click alpha, bravo, delta, echo, hotel or tango | Say one label, for example “click bravo”. The six buttons are randomized. |
| shuffle | Reorder the controls while preserving an in-flight target. |
| type hello world | Replace the private scratchpad. Typed commands accept up to 120 characters after the prefix. |
| open calculator, open notepad | Launch the corresponding Windows application. Return to the panel before the next command. |
| calculate 245 * 18 | Say “calculate two forty five times eighteen”. First close all Calculator instances. This starts Microsoft Calculator, invokes its buttons through UI Automation and verifies 4410. Keep it in front. |
| cancel, stop | Invalidate work or exit. |

**Microphone** uses the local en-US System.Speech grammar. The optional adapter compiles the bundled C# sources to a temporary executable with Windows x64 .NET Framework 4.x. The WAV test requires Windows speech synthesis and a functioning SAPI recognizer. Some restricted Windows sessions list an en-US recognizer but reject SAPI activation. In that case use typed commands. The title indicates speech status. Audio stays local. Hypotheses are shown and only recognized final commands execute. Low confidence results are rejected. This constrained recognizer does not support free dictation. If the adapter closes, check microphone permissions, the default audio device and installed speech language. The default launch uses no microphone.

**Vision** requires OPENAI_API_KEY in the process environment. Only the six-button image and the requested button label are sent. The window title, command input, microphone and scratchpad are excluded. The default offline mode resolves labels locally. The provider returns one point. An incorrect label is rejected, never converted into a correct answer. The app matches the full original button patch across six regions and clicks only a unique match. A captured target that changes appearance can be rejected even when its identity is unchanged.

**Boundary**. Capture uses WM_PRINTCLIENT for a private GDI panel and dispatch uses native mouse messages scoped to the same process. This renders the control independently of occlusion, so it cannot detect overlapping windows. No screen-wide screenshot or global pointer movement occurs. The agent checks foreground ownership before dispatch. The sole cross-application workflow is the fixed Calculator demo. It checks foreground ownership and a Microsoft Calculator package process before each direct UI Automation invocation. No global keystrokes are sent. Unsupported versions, existing Calculator processes, missing control IDs, nonstandard layouts and process-access restrictions can cause this path to abort. It leaves the new Calculator window open. F8 stops the helper and exits the panel. This is a semantic path, outside the vision benchmark. The single UI thread serializes validation and dispatch. While one inference runs, only the latest pending instruction is retained. The render timer targets the requested rate and may run slower. Sequential mode captures at command time and waits for the complete response. Timing starts after command recognition. These figures are separate from audio-to-action benchmarks.

The hidden self-test exercises client rendering, pixel-based relocation, mouse messages and a changed visual state without reading personal windows, enabling the microphone, calling the provider or launching other applications.

### Browser speech fallback

Run `python -m desktop --browser-mic` if local speech is unavailable. Use a browser that supports speech recognition. Click Enable microphone, then return focus to the Windows panel. Browser speech may use a remote service. Only a fixed list of panel commands crosses the loopback connection. Launch commands and Calculator automation are disabled on this path. Each final command acts immediately. Use Stop listening in the tab or close it when finished. The browser stops after detecting disconnection. F8 exits the native agent. Add `--vision` only if you want the panel sent to the configured paid provider.
