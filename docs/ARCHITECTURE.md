# Architecture

The server binds IPv4 loopback. A browser sends an explicit run configuration. A worker advances a seeded board and clocks synthetic speech. A separate inference thread can return only coordinates. The controller alone owns the commit decision.

```mermaid
flowchart TD
  A[Frame producer] --> B[Latest frame]
  B --> C[Planner thread]
  D[Speech events] --> E[Intent revision]
  E --> C
  C --> F[Proposal]
  F --> G[Fresh patch and revision check]
  E --> G
  G -->|Valid| H[Board click]
  G -->|Changed| I[Relocate or replan]
  I --> B
  H --> J[Verify effect]
  J --> K[Flight recorder]
```

**Concurrency.** Capture and speech advance cooperatively while a worker encodes PNG and locates a point. A synchronized mailbox replaces pending observations. In-flight requests retain their own immutable visual reference. Fresh validation happens synchronously. The browser polls at 120 ms while running. A rendered frame can lag dispatch, so browser display timing is excluded.

**Corrections.** A provisional plan can begin after 35 ms of the scripted utterance. Commit waits for the final revision. Invalidation discards obsolete work even when remote billing continues. The stale case deliberately delivers a late response. A changed target can be relocated only when the original point was valid and the fresh template match is unique. Neither arbitrary OCR nor general object tracking is implied.

**Model boundary.** provider.py posts a PNG and a fixed target query via HTTPS. Strict JSON permits a single x and y. A complete bounded object can return before the response-completed event. A background reader drains the stream for connection reuse and token reporting. Requests have a socket timeout and process cap. There is no model-controlled shell, typing, or multi-command stream.

**Native path.** The separate Win32 loop owns windows, captures its control, reads final commands and checks foreground ownership. Speech events and inference cross bounded queues. Local speech uses a .NET helper. The optional browser bridge listens on a random loopback port and accepts a limited grammar. Native dispatch is independent from the web experiment and has no shared trace timeline.

**Observability.** Fifteen recent runs and up to 250 events per run are in memory. Export before shutdown. Timeline shading is first-to-last event extent. The breakdown shows the head start relative to the observed final event, remaining wait, last validation to dispatch and post-click verification. Events do not represent CPU utilization.
