# What can a local controller take off the critical path?

Ankit Kumar · Scogo AI engineering challenge · 18 December 2026

The experiment holds the model constant and changes when work starts, when results become usable and when old work loses authority. The sources below explain the design choices. They do not establish ReflexAI performance. See the repository's run artifacts for evidence.

## Three systems worth comparing

| Reference | Relevant idea | What to test in ReflexAI |
|---|---|---|
| [OpenAI Skydive, 14 December 2026](https://openai.com/index/meet-skydive/) | OpenAI describes live desktop video alongside direct audio tokens, with observation continuing during actions. | Decouple local sensing from inference. ReflexAI uses selected images and text transcripts. There is no claim of access to Skydive's implementation or its performance. |
| [Microsoft OmniParser](https://github.com/microsoft/OmniParser) | Separates screen parsing from downstream reasoning. | Check whether cheap local target evidence survives movement. A separate detector would introduce another model, installation cost and latency confound. |
| [OSWorld](https://osworld-v1.xlang.ai/) | Uses executable tasks and outcome checks in real computing environments. | Let the fixture score what changed. A model's assertion of success is insufficient. A small controlled lab cannot establish general desktop performance. |

## What the public interfaces support

The native path in [desktop/native.py](../desktop/native.py) asks [PrintWindow](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-printwindow) for the client area of the project's own window, reads pixels via [GetDIBits](https://learn.microsoft.com/en-us/windows/win32/api/wingdi/nf-wingdi-getdibits), and uses [SendMessageW](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-sendmessagew) to deliver a button press and release. Rendering can block. A rendered client surface can also differ from what an observer sees through window overlaps. Measure this path separately from full-display capture or a physical mouse.

- [GPT-5.4 mini](https://developers.openai.com/api/docs/models/gpt-5.4-mini) is the default in [provider.py](../provider.py). Its model page lists image input, Responses and streaming. For a controlled comparison, set REFLEX_MODEL to the same supported snapshot on both sides, such as gpt-5.4-mini-2026-03-17. Published support does not verify account access.
- [Responses streaming event reference](https://developers.openai.com/api/reference/resources/responses/streaming-events) describes incremental text events. A network fragment may contain half of a JSON string or several records. Parse complete application records and validate each locally. A first token alone cannot drive a click.
- [Vision inputs](https://developers.openai.com/api/docs/guides/images-vision) describe image submission and limitations including precise spatial localization. Keep the input geometry alongside the observation. Reconfirm the target on a fresh image before acting.
- [Computer use](https://developers.openai.com/api/docs/guides/tools-computer-use) provides a reference for isolating execution, limiting accessible environments and protecting against instructions embedded in screen content. A custom image-to-action protocol and a built-in computer tool are distinct interfaces.
- [Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching) depends on an eligible shared prefix. Place invariant instructions first if testing caching. Count hits using provider telemetry. Avoid padding a brief instruction to chase hits.
- [Realtime transcription](https://developers.openai.com/api/docs/guides/realtime-transcription) and [WebRTC](https://developers.openai.com/api/docs/guides/realtime-webrtc) are alternatives for a remote speech path. WebRTC provides media transport. A WebSocket can carry explicit audio chunks and events. Either adds a separate service boundary to the same-machine experiment. Keep the recognizer fixed in paired trials.
- [Windows speech hypotheses](https://learn.microsoft.com/en-us/dotnet/api/system.speech.recognition.speechrecognitionengine.speechhypothesized?view=net-10.0-pp) are tentative. A changing hypothesis can start cheap preparation or invalidate work. [Browser speech recognition](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition) varies by browser and can send audio to a service. Use typed input when a local-only test is required. [faster-whisper](https://github.com/SYSTRAN/faster-whisper) would require model provisioning, endpointing and chunk reconciliation.

## Engineering alternatives

| Question | Reference and trade-off |
|---|---|
| Why keep replacing frames? | A full bounded [asyncio queue](https://docs.python.org/3/library/asyncio-queue.html) blocks an awaited put. A latest-value slot permits overwrite. Preserve ordered delivery for commands and cancellation events. |
| How could capture become cheaper? | [Desktop Duplication](https://learn.microsoft.com/en-us/windows/win32/direct3ddxgi/desktop-dup-api) exposes moved and dirty regions. Compare [DXcam](https://github.com/ra1nty/DXcam) and [MSS](https://github.com/BoboTiG/python-mss) against the installed capture path under the same resolution, including CPU time, copies, and frame age. |
| How could relocation improve? | [Template matching](https://docs.opencv.org/4.x/d4/dc6/tutorial_py_template_matching.html) compares local appearance. [Optical flow](https://docs.opencv.org/4.x/d4/dee/tutorial_optical_flow.html) estimates motion between frames. Neither proves identity when two identical controls cross. Prefer abstention when evidence conflicts. |
| Why distinguish semantic control? | [Windows UI Automation](https://learn.microsoft.com/en-us/windows/win32/winauto/entry-uiauto-win32) can expose control identity that a vision-only model cannot see. Measure it as a separate path. [Windows input injection](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-sendinput) is limited by privilege boundaries. Do not elevate the agent to evade these limits. |
| Which clock is defensible? | [Python timing functions](https://docs.python.org/3/library/time.html) support monotonic elapsed-time measurements. Keep raw browser and Python timestamps in their own time domains unless an offset and uncertainty have been measured. |

## Falsification plan

Measure frame age while slowing the consumer. Compare first complete command and final response on the same trace. Force the target to move, then add an identical decoy. Compare helpful preparation on stable speech with wasted work on corrections. Count requests during background animation with no active intent. A faster result accompanied by more wrong clicks, more timeouts or substantially more calls is a trade-off to report. Any experiment lacking a run artifact remains a proposal.
