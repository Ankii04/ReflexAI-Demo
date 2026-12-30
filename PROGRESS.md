# Scope and remaining work

| Capability | Status | Evidence or limit |
|---|---|---|
| Backpressure, correction, speculation, tracking, recovery | VERIFIED | Deterministic challenge engine with 12 named cases and randomized combinations |
| Flight recorder and comparison UI | VERIFIED | Local dashboard, JSON and CSV exports, three experiment sets |
| Real Windows capture and click | VERIFIED | Private rendered window only, native benchmark |
| Voice input | PARTIALLY IMPLEMENTED | Browser adapter event path checked. Real microphone unverified. Local SAPI unavailable on the test machine |
| OpenAI coordinate stream | IMPLEMENTED BUT UNVERIFIED | Provider parser tested with artificial chunks, credentials absent |
| Fixed Calculator workflow | IMPLEMENTED BUT UNVERIFIED | Requires matching Windows controls and foreground |
| Sub-second live speech to action | BLOCKED | Needs a working microphone recognition path and authorized provider credentials |
| General desktop and multistep visual tasks | NOT IMPLEMENTED | Six known regions, one point at a time, limited launch commands |
| Visual intelligence beyond known layouts | PARTIALLY IMPLEMENTED | Exact image patches, no optical flow, arbitrary OCR, continuous cross-monitor tracking or general browser navigation |
| Cost controls | PARTIALLY IMPLEMENTED | Request cap and reported token totals. No currency pricing, adaptive monetary budget or automatic speculation tuning |
| Long-term history | PARTIALLY IMPLEMENTED | In-memory history and explicit exports, no permanent session database |
| Other extensions | NOT IMPLEMENTED | No Hindi dictation, free-form native typing by voice, full microphone replay benchmark, automated external publishing or production deployment |

The browser and native clients intentionally have separate scopes. The synthetic engine is the only path with provisional planning. Native commands wait for final speech. The current demo is suitable for explaining controller behavior. Completing the live hiring challenge requires measuring an actual speech endpoint and correct visual action with a common model in both modes.

30 December update: **Responsive (offline)** implemented and tested on Linux. Bounded handoff retires obsolete requests and admits replacement work without waiting, with at most two responsive workers across runs. 80 paired trials, zero wrong clicks; stale-cell median 869.4 → 510.2 ms. Original mode and historical data retained. Native/live speech/model behavior remains unverified in this update.
