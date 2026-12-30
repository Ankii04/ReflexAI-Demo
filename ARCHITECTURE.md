# Architecture & implementation approach

The complete architecture, concurrency model, revision gates, validation, native path and instrumentation are documented in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). See also [engineering decisions](docs/DECISIONS.md), [setup instructions](README.md), [security](SECURITY.md) and [scope and remaining work](PROGRESS.md).

The browser fixture uses a seeded board and scripted speech events; the separate Windows native path is bounded to its own panel. Live microphone-to-model latency is not verified.
