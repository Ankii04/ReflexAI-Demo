# ReflexAI

**What should a computer-use agent do when the button moves before its answer arrives?**

ReflexAI follows the target across a bounded Windows panel and puts the race between observation, speech and action under a microscope. Move the button, change the instruction or delay a response. The Flight Recorder shows which proposal survived validation and when.

[Watch the 32-second offline demo](ReflexAI_Offline_Demo.mp4) · [Read findings](docs/ENGINEERING_FINDINGS.md) · [Review test evidence](docs/TEST_REPORT.md) · [Try the private Windows panel](desktop/README.md)

## Run in under a minute

On Windows with Python 3.12 installed, extract the whole folder. Double-click **Start-ReflexAI.cmd** or open PowerShell here and run the following.

```powershell
python diagnose.py
python server.py --open
```

No package installation or key is needed for the offline lab. Visit http://127.0.0.1:8765/ using that exact host. Ctrl+C in the launching terminal shuts down the lab. If occupied, use --port 8766. The browser Stop button cancels the active trial.

1. Choose Moving target, seed 42, 500 ms, Sequential. Run once.
2. Keep the seed and switch to Full ReflexAI. Check the relocation event in Flight recorder.
3. Repeat with Stale response to see a case where starting early costs time.
4. Compare the three datasets in Performance. Download CSV or export an individual trace as JSON.

The lab renders an isolated board and uses a scheduled speech endpoint. Optional browser dictation selects a color before a run. It may send audio to the browser's speech service. It does not measure microphone latency. Offline inference matches pixels and uses modeled delays. **Live voice-to-action latency is unverified.**

## Try real Windows input

```powershell
python -m desktop --self-test
python -m desktop
python -m desktop --browser-mic
```

Choose one interactive command at a time. Type “click bravo”, then “shuffle” or “type hello world”. With browser speech, enable the microphone in the new tab, focus the native window and say “click alpha”. F8 exits the native app. Local-only recognition uses --mic and requires working Windows English speech. The fixed Calculator demo and its limits are described in [desktop controls](desktop/README.md).

The native process renders and controls its own panel. It can launch two allowlisted apps and has one fixed Calculator workflow. The web lab cannot inject desktop input. Arbitrary apps and private screen contents are outside this implementation.

## Optional paid vision

Supply OPENAI_API_KEY through the launching process environment. Never paste it into source, a recording or the dashboard. The example environment file documents names only. Restart the server to detect a key. Settings allows switching to OpenAI. The desktop equivalent is `python -m desktop --browser-mic --vision`. Only the generated board or six-button panel and target instruction are submitted. Calls already sent can incur charges even after cancellation.

REFLEX_MODEL defaults to gpt-5.4-mini. Pin an available snapshot for real comparisons. REFLEX_MAX_REQUESTS caps attempts per process at 20 by default. Settings shows reported usage. Example paid paired check with a maximum of six reserved attempts, using synthetic speech:

```powershell
python -m benchmarks.runner --live --scenarios static --modes sequential,full --trials 1 --max-requests 6 --out private/live
```

## Evidence

| Offline study | Trials | Sequential median | Full median |
|---|---:|---:|---:|
| Initial check | 60 | 683 ms | 466 ms |
| Six concurrent workers | 1,800 | 696 ms | 515 ms |
| Equal provider delay, zero response tail | 108 | 549 ms | 476 ms |

Trial totals include other modes. These are pooled correct-action times from a scripted endpoint. The second experiment includes 360 attempts per mode. The tail assumption explains part of the apparent speedup. Separate native checks verified 120 of 120 local clicks.

![Offline scenario comparison](benchmarks/extended/latency.svg)

```powershell
python -m unittest discover -v
python -m benchmarks.runner --out private/repeat
python -m benchmarks.stress
python -m benchmarks.equal_delay
python -m benchmarks.native
python pressure.py --seconds 60
python idle.py --seconds 600
```

The last five commands overwrite their respective reports. Make a copy first to preserve the supplied measurements. The optional recording script requires Python Playwright and Chrome, an existing private directory and a fresh default server in offline mode.

## Design notes

- [Architecture](docs/ARCHITECTURE.md) and [engineering decisions](docs/DECISIONS.md)
- [Research and references](docs/RESEARCH.md) and [experimental method](benchmarks/README.md)
- [Security](SECURITY.md) and [limitations](PROGRESS.md)

Ankit Kumar

## Revision handoff upgrade (30 December)

Try **Stale response** with **Full ReflexAI**, then select **Responsive (offline)** while keeping seed 42 and 500 ms delay. Responsive starts a fresh revision without waiting for the obsolete response. A process-wide two-slot planner limit bounds responsive-mode work across runs; the retired future cannot dispatch, and late results are ignored. The new mode deliberately excludes paid/live inference. The earlier five modes and published datasets remain available.

A separate randomized 80-attempt Linux run (10 pairs per scenario, 4 scenarios) measured stale-response median **869.4 → 510.2 ms (41.3% lower)**; all 80 controlled goals were reached with zero wrong selections. The static, move and interrupt controls did not demonstrate a clear median improvement. Inspect the new Performance dataset and Flight Recorder, or reproduce with:

```sh
python -m benchmarks.runner --scenarios stale,static,move,interrupt --modes full,responsive --trials 10 --delay 500 --out private/revision-repeat
```

[Revision handoff results](benchmarks/responsive/comparison.md) · [Architecture](ARCHITECTURE.md) · [Benchmarks](BENCHMARKS.md) · [Actual slowed engine-event replay](ReflexAI_Responsive_Trace.mp4)

The replay is not a new live voice or browser recording. It uses real events and synthetic board images from the offline engine, displayed at slower speed. The original browser walkthrough remains above. See [verification](docs/TEST_REPORT.md) for test scope and remaining limitations.
