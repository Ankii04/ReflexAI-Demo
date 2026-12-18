# How much latency can we remove without changing the model?

Ankit Kumar · ReflexAI · December 18, 2026

## Finding

Rechecking a moved target locally saved a full second in one controlled experiment. Starting inference earlier sometimes made the agent slower. A response that had already become obsolete held up a replacement plan. This is the failure to demonstrate alongside the faster case.

All reported model delays and speech events were simulated. Native input tests used a local pixel matcher. The live microphone-to-model goal remains open.

## Experiment

On Windows 11, Python 3.12.10, eight logical CPUs and 7.7 GiB RAM, we rendered a seeded board with independent hit testing. The default simulated planner receives the same screenshot format, color and 500 ms time to first command. A modeled 25% response tail represents time between availability of the first complete command and stream completion. The sequential consumer waits for it. This is an assumption, so a second implementation removes the tail entirely. The delay scenario adds 250 ms in offline mode.

The controller schedules an initial transcript at zero and its final revision at 180 ms. The speculative modes may start at 35 ms. Dispatch latency subtracts 180 ms from the first correct click time. Verification includes the board update. Each run can attempt at most three plans. The first attempted click in the recovery scenario is deliberately dropped. Incorrect selections are counted separately. The benchmark uses a common monotonic clock and keeps failures in the denominator.

## Six-worker stress experiment

Twelve scenarios, 30 seeds each and five modes produced 1,800 attempts. The runner randomized order within paired blocks. Each of six workers handled two scenarios. Other development processes were active on the same machine, so these observations describe contention. Results depend on this scenario mix.

| Mode | Median ms | P95 ms | Median verified ms | Under 1 s / 360 | Plan requests |
|---|---:|---:|---:|---:|---:|
| Sequential | 695.5 | 1452.5 | 719.2 | 238 | 480 |
| Concurrent | 544.7 | 1320.9 | 565.9 | 239 | 479 |
| Speculative | 619.6 | 1501.3 | 637.8 | 269 | 569 |
| Full | 515.3 | 1308.2 | 526.8 | 298 | 509 |
| Local hybrid | 11.1 | 80.1 | 26.2 | 360 | 0 |

All 1,800 reached the fixture goal with zero wrong selections. Full mode cut the pooled median by 25.9% and made 29 additional simulated requests. 82.8% were below one second. The P95 exceeded one second. Hybrid bypasses the provider entirely. It is a separate local control.

### Reproduce two opposing results

- **Moving target.** Select Moving target at 500 ms with speed 3. Sequential needed two proposals per seed. Full reidentified the target with its image patch and used one proposal. Median paired saving was 989.0 ms with a descriptive paired bootstrap interval of 974.7 to 998.7 ms.
- **Stale response.** The old plan was deliberately allowed to complete, then rejected. Full used 60 plans for 30 tasks. Sequential used 30. Median paired regression was 237.4 ms with an interval of 227.9 to 248.0 ms. Revision checks protect correctness but waiting wastes time. The interrupt scenario contrasts early invalidation.

[Scenario statistics](../benchmarks/extended/comparison.md) · [Raw trials](../benchmarks/extended/raw_results.csv) · [Paired analysis](../benchmarks/extended/ablations.json)

## Sensitivity to the response tail

In a separate 108-trial run with the same delay for every provider response, 36 attempts per mode, the pooled medians were 548.7 ms sequential, 542.8 ms concurrent and 476.1 ms full. The full median was 13.2% lower. Its P95 was 1293.6 ms versus 1288.7 ms sequential. Concurrency alone did little here. The workloads ran under different contention, so subtracting the two percentage gains would not isolate the tail effect.

[Equal-delay results](../benchmarks/equal_delay/comparison.md) · [Equal-delay driver](../benchmarks/equal_delay.py)

## Windows input and capture

120 hidden-window trials across two capture policies and two movement conditions verified 120 correct visual changes. Moving targets took a median 6.197 ms through verification with on-demand capture and 4.707 ms with pre-capture. Pre-capture consumed a separate 1.441 ms before the command. It shifted work earlier. The local matcher uses six known regions. This measures Windows client rendering, pixel matching, input messages and visual confirmation inside a private panel. It excludes microphone, network, AI, foreground switching and physical display refresh.

A separate single-slot synthetic producer ran for 60 seconds at 29.99 FPS. It published 1,800 frames, replaced 1,681, handed 118 to the slow consumer and retained one. Median observed age was 18.79 ms. Peak traced Python allocation was about 1.39 MB. The isolated producer exercises pressure without claiming that a browser or remote model kept up.

[Native trials](../benchmarks/native_local/trials.csv) · [Pressure report](../pressure.json)

## Next decisive experiment

Use consented identical audio clips and a pinned model snapshot on each side. Trace actual speech end, final transcription, first complete point, dispatch and visual verification. Interleave paired runs and report every failure, request, token count and time to verified effect. Compare the full pipeline with speculative planning disabled. The current controlled studies cannot establish a live sub-second claim.
The ten-minute observation check rendered 2,931 private frames, saw one initial change and spent 8.56 process CPU seconds. Its observation-only path never invoked the provider. [Idle measurements](../idle.json)
