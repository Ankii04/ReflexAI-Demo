# Simulated inference • synthetic speech

80 of 80 attempts recorded. Configured delay 500 ms. All times in milliseconds.

The benchmark measures the controlled challenge engine. It cannot establish live microphone or OS response time. Offline provider delays include a modeled stream tail. Gains depend on that assumption. Hybrid uses a local path and is excluded from comparisons.

Latency percentiles cover successful timed trials without wrong actions. Success and sub-second shares include every attempt in their denominator. With fewer than 100 observations, treat tails as descriptive only. A dash indicates missing data.

| Scenario | Mode | Timed / all | Success | <1 s | p50 | p95 | p99 | Verified p50 | Requests |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| interrupt | full | 10 / 10 | 100.0% | 100.0% | 512.8 | 522.9 | 526.1 | 518.7 | 20 |
| interrupt | responsive | 10 / 10 | 100.0% | 100.0% | 509.3 | 518.4 | 519.5 | 518.8 | 20 |
| move | full | 10 / 10 | 100.0% | 100.0% | 368.2 | 397.2 | 408.9 | 375.3 | 10 |
| move | responsive | 10 / 10 | 100.0% | 100.0% | 364.7 | 369.3 | 369.4 | 371.7 | 10 |
| stale | full | 10 / 10 | 100.0% | 100.0% | 869.4 | 881.8 | 888.3 | 880.3 | 20 |
| stale | responsive | 10 / 10 | 100.0% | 100.0% | 510.2 | 520.7 | 520.8 | 519.0 | 20 |
| static | full | 10 / 10 | 100.0% | 100.0% | 363.7 | 367.5 | 368.1 | 368.7 | 10 |
| static | responsive | 10 / 10 | 100.0% | 100.0% | 364.5 | 390.1 | 405.9 | 370.6 | 10 |

## Paired comparisons

Positive values indicate faster treatment. Each pair shares a task, seed and target. Percentage change uses the two medians on mutual successes. Savings use the median of individual differences. The 95% interval uses 2,000 bootstrap resamples when at least ten pairs qualify.

| Scenario | Comparison | Matched / paired | p50 gain (%) | Saved (ms) | 95% interval |
|---|---|---:|---:|---:|---:|
| interrupt | full → responsive | 10 / 10 | 0.7 | 3.4 | -4.7 to 7.5 |
| move | full → responsive | 10 / 10 | 0.9 | 4.7 | -1.5 to 11.7 |
| stale | full → responsive | 10 / 10 | 41.3 | 360.6 | 352.4 to 361.6 |
| static | full → responsive | 10 / 10 | -0.2 | -0.2 | -3.6 to 2.0 |
