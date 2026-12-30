# Performance benchmarks & findings

All model delays and speech events in these benchmark datasets are simulated. Native input tests use a local pixel matcher in a bounded Windows panel. No live microphone-to-model latency has been verified.

| Controlled study | Trials (all modes) | Sequential median | Full ReflexAI median |
|---|---:|---:|---:|
| Initial check | 60 | 683 ms | 466 ms |
| Six-worker stress | 1,800 | 695.5 ms | 515.3 ms |
| Equal provider delay, no response tail | 108 | 548.7 ms | 476.1 ms |

In the 1,800-trial stress study (360 attempts per mode), the full mode reduced the pooled median by 25.9%; 298/360 (82.8%) were below one second, compared with 238/360 (66.1%) sequentially. P95 was 1,308.2 ms versus 1,452.5 ms. All fixture goals completed with no wrong selections, but full mode started 29 additional simulated plans. Separate native-panel checks verified 120/120 local clicks. The equal-delay study reduced the median by 13.2% with nearly unchanged P95. A stale-response scenario regressed by 237.4 ms median paired difference, showing why speculation does not always help.

- [Full engineering findings, assumptions and limitations](docs/ENGINEERING_FINDINGS.md)
- [Reproduction and measurement methodology](benchmarks/README.md)
- [Stress raw results](benchmarks/extended/raw_results.csv) and [comparison](benchmarks/extended/comparison.md)
- [Equal-delay comparison](benchmarks/equal_delay/comparison.md)
- [Native trial results](benchmarks/native_local/trials.csv)
- [Test report](docs/TEST_REPORT.md)

Run `python -m unittest discover -v` and `python -m benchmarks.runner --out private/repeat` from the project root; see README for setup and additional experiments. Results depend on workload and scheduling; no claim of sub-second live AI operation is made.

## 30 December revision-handoff experiment (separate dataset)

On Linux with Python 3.12.16, randomized paired blocks compared the original Full mode to Responsive mode under the same 500 ms simulated provider delay. Ten paired seeds per scenario, 80 attempts total:

| Scenario | Full p50 (ms) | Responsive p50 (ms) | Result |
|---|---:|---:|---|
| Stale response | 869.4 | 510.2 | 41.3% lower median |
| Static | 363.7 | 364.5 | No clear gain |
| Moving | 368.2 | 364.7 | No clear gain |
| Interrupt | 512.8 | 509.3 | No clear gain |

All 80 reached the expected fixture goal; no wrong selections or exceptions. Both modes started 20 plans in each ten-run stale cell. The paired median saving was 360.6 ms (descriptive bootstrap interval 352.4–361.6 ms). The control intervals include zero: the evidence supports an improvement specific to non-cooperative stale responses, not a general speedup. These are modeled provider/speech latencies; no new native or live inference timing was measured.

[Raw results](benchmarks/responsive/raw_results.csv) · [Comparison](benchmarks/responsive/comparison.md) · [Paired analysis](benchmarks/responsive/ablations.json) · [Manifest and source hashes](benchmarks/responsive/manifest.json) · [Traces](benchmarks/responsive/traces.jsonl)

Reproduce using the command in README. The previously recorded 1,800-trial experiment above has not been rerun or silently replaced.
