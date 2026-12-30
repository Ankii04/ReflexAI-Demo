# Architecture & implementation approach

The complete architecture, concurrency model, revision gates, validation, native path and instrumentation are documented in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). See also [engineering decisions](docs/DECISIONS.md), [setup instructions](README.md), [security](SECURITY.md) and [scope and remaining work](PROGRESS.md).

The browser fixture uses a seeded board and scripted speech events; the separate Windows native path is bounded to its own panel. Live microphone-to-model latency is not verified.

## 30 December improvement

The new opt-in **Responsive** mode separates retired and active requests to remove head-of-line blocking on corrected intent. It preserves the original commit barrier and bounds responsive planner concurrency across runs with two process-wide slots. The [architecture file](docs/ARCHITECTURE.md#responsive-revision-handoff-offline-experiment) explains the approach, scope and remaining constraints.
