# Verification record

Test environment on December 18, 2026 was Windows 11, Python 3.12.10 and Chrome 158. Commands run locally without paid credentials.

| Scope | Evidence | Result |
|---|---|---|
| Python regression | python -m unittest discover -v | 31 passed, including deliberately injected timeout cases |
| Loopback client | Chrome with Python Playwright | Moving target, corrected intent, stop, settings, mobile layout, dataset switching and event breakdown checked |
| Native rendering | python -m desktop --self-test | Six patches, moved target, native messages and changed pixels passed |
| Private native benchmark | benchmarks/native_local/trials.csv | 120 of 120 verified, no wrong selection |
| Backpressure | pressure.json | 1,800 frames, 1,681 replaced, median age 18.79 ms |
| Hidden idle window | idle.json | 600.14 s, 2,931 frames, one initial change, 8.56 CPU seconds, zero provider calls |
| Offline lab | benchmarks/results, extended, equal_delay | 60 + 1,800 + 108 completed, all controlled goals reached |
| Browser speech adapter | Mock recognition event in Chrome | Ready, begin, click bravo and closed delivered in order |
| Native speech | .NET adapter built, local WAV round trip attempted | Speech engine initialization failed on this host |
| Video | Chrome playback | 1360 × 900, 32.28 s, silent, real offline lab runs |
| Live provider | SSE parser tests with fragmented and malformed inputs | Network inference unverified, no API key |
| Windows Calculator | Adapter compilation only | End-to-end UI automation unverified |

The idle harness calls only the owned observation path. It excludes the microphone and inference scheduler. This is an observation cost measurement. No conclusion about production standby consumption follows. Browser automation used synthetic speech callbacks only. The recording predates the final timing breakdown and experiment selector.

## 30 December 2026 update

Linux x86_64, Python 3.12.16: `python -m unittest discover -v` reported 37 tests, 36 passing and one Windows-only native test skipped. Six additional tests cover non-cooperative response handoff, no dispatch after cancellation, offline-only provider restrictions, process-wide planner admission, static/moving/injection/recovery behavior and the responsive loopback API. `node --check web/app.js` passed. The responsive API served the new comparison dataset. A fresh 80-attempt paired offline run succeeded in every case without wrong actions. The old Windows results are historical, not rerun on Linux.

The local Chromium executable was unavailable for a fresh browser UI recording, so the existing browser demo is preserved. The separate slowed replay video renders actual engine event images and timestamps; it is not a new browser/native/live-voice test. The source and data are supplied for independent reproduction.
