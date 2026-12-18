# Simulated inference • synthetic speech

108 of 108 attempts recorded. Configured delay 500 ms. All times in milliseconds.

The benchmark measures the controlled challenge engine. It cannot establish live microphone or OS response time. This sensitivity run uses an identical delay and zero response tail in all modes. Hybrid uses a local path and is excluded from comparisons.

Latency percentiles cover successful timed trials without wrong actions. Success and sub-second shares include every attempt in their denominator. With fewer than 100 observations, treat tails as descriptive only. A dash indicates missing data.

| Scenario | Mode | Timed / all | Success | <1 s | p50 | p95 | p99 | Verified p50 | Requests |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| decoy | sequential | 3 / 3 | 100.0% | 100.0% | 516.7 | 519.2 | 519.4 | 530.1 | 3 |
| decoy | concurrent | 3 / 3 | 100.0% | 100.0% | 536.9 | 538.2 | 538.3 | 558.0 | 3 |
| decoy | full | 3 / 3 | 100.0% | 100.0% | 384.5 | 393.3 | 394.0 | 397.6 | 3 |
| delay | sequential | 3 / 3 | 100.0% | 100.0% | 780.8 | 781.7 | 781.8 | 792.6 | 3 |
| delay | concurrent | 3 / 3 | 100.0% | 100.0% | 772.3 | 774.0 | 774.1 | 785.8 | 3 |
| delay | full | 3 / 3 | 100.0% | 100.0% | 629.3 | 642.9 | 644.1 | 656.7 | 3 |
| flood | sequential | 3 / 3 | 100.0% | 100.0% | 551.9 | 563.1 | 564.1 | 561.3 | 3 |
| flood | concurrent | 3 / 3 | 100.0% | 100.0% | 522.2 | 551.2 | 553.8 | 533.8 | 3 |
| flood | full | 3 / 3 | 100.0% | 100.0% | 416.3 | 422.2 | 422.7 | 435.3 | 3 |
| injection | sequential | 3 / 3 | 100.0% | 100.0% | 521.2 | 534.1 | 535.2 | 532.6 | 3 |
| injection | concurrent | 3 / 3 | 100.0% | 100.0% | 528.6 | 537.0 | 537.8 | 543.9 | 3 |
| injection | full | 3 / 3 | 100.0% | 100.0% | 382.0 | 384.5 | 384.7 | 398.9 | 3 |
| interrupt | sequential | 3 / 3 | 100.0% | 100.0% | 529.8 | 543.7 | 544.9 | 540.4 | 3 |
| interrupt | concurrent | 3 / 3 | 100.0% | 100.0% | 534.6 | 543.4 | 544.2 | 559.7 | 3 |
| interrupt | full | 3 / 3 | 100.0% | 100.0% | 534.2 | 545.5 | 546.5 | 548.3 | 6 |
| move | sequential | 3 / 3 | 100.0% | 0.0% | 1104.8 | 1110.2 | 1110.7 | 1114.0 | 6 |
| move | concurrent | 3 / 3 | 100.0% | 0.0% | 1085.4 | 1088.7 | 1089.0 | 1097.0 | 6 |
| move | full | 3 / 3 | 100.0% | 100.0% | 374.4 | 382.7 | 383.4 | 383.5 | 3 |
| noise | sequential | 3 / 3 | 100.0% | 100.0% | 545.5 | 553.5 | 554.2 | 558.0 | 3 |
| noise | concurrent | 3 / 3 | 100.0% | 100.0% | 532.7 | 539.0 | 539.5 | 550.7 | 3 |
| noise | full | 3 / 3 | 100.0% | 100.0% | 392.2 | 395.6 | 395.9 | 404.9 | 3 |
| overlay | sequential | 3 / 3 | 100.0% | 0.0% | 1288.2 | 1293.0 | 1293.5 | 1303.0 | 6 |
| overlay | concurrent | 3 / 3 | 100.0% | 0.0% | 1310.3 | 1329.1 | 1330.8 | 1323.9 | 6 |
| overlay | full | 3 / 3 | 100.0% | 0.0% | 1297.4 | 1302.3 | 1302.7 | 1314.1 | 6 |
| recovery | sequential | 3 / 3 | 100.0% | 0.0% | 1108.4 | 1131.5 | 1133.5 | 1121.3 | 6 |
| recovery | concurrent | 3 / 3 | 100.0% | 0.0% | 1116.4 | 1126.3 | 1127.2 | 1131.0 | 6 |
| recovery | full | 3 / 3 | 100.0% | 100.0% | 961.2 | 972.0 | 972.9 | 973.7 | 6 |
| stale | sequential | 3 / 3 | 100.0% | 100.0% | 528.9 | 531.8 | 532.0 | 537.9 | 3 |
| stale | concurrent | 3 / 3 | 100.0% | 100.0% | 518.9 | 525.8 | 526.4 | 538.6 | 3 |
| stale | full | 3 / 3 | 100.0% | 100.0% | 902.5 | 904.7 | 904.9 | 912.7 | 6 |
| static | sequential | 3 / 3 | 100.0% | 100.0% | 538.3 | 544.0 | 544.6 | 555.8 | 3 |
| static | concurrent | 3 / 3 | 100.0% | 100.0% | 541.2 | 550.1 | 550.9 | 552.5 | 3 |
| static | full | 3 / 3 | 100.0% | 100.0% | 386.6 | 392.1 | 392.6 | 399.9 | 3 |
| switch | sequential | 3 / 3 | 100.0% | 0.0% | 1287.5 | 1290.0 | 1290.2 | 1297.6 | 6 |
| switch | concurrent | 3 / 3 | 100.0% | 0.0% | 1322.3 | 1324.8 | 1325.0 | 1333.4 | 6 |
| switch | full | 3 / 3 | 100.0% | 0.0% | 1282.5 | 1286.1 | 1286.4 | 1295.1 | 6 |

## Paired comparisons

Positive values indicate faster treatment. Each pair shares a task, seed and target. Percentage change uses the two medians on mutual successes. Savings use the median of individual differences. The 95% interval uses 2,000 bootstrap resamples when at least ten pairs qualify.

| Scenario | Comparison | Matched / paired | p50 gain (%) | Saved (ms) | 95% interval |
|---|---|---:|---:|---:|---:|
| decoy | sequential → concurrent | 3 / 3 | -3.9 | -20.2 | — |
| decoy | sequential → full | 3 / 3 | 25.6 | 126.5 | — |
| delay | sequential → concurrent | 3 / 3 | 1.1 | 6.6 | — |
| delay | sequential → full | 3 / 3 | 19.4 | 145.7 | — |
| flood | sequential → concurrent | 3 / 3 | 5.4 | 13.7 | — |
| flood | sequential → full | 3 / 3 | 24.6 | 141.7 | — |
| injection | sequential → concurrent | 3 / 3 | -1.4 | -0.0 | — |
| injection | sequential → full | 3 / 3 | 26.7 | 136.4 | — |
| interrupt | sequential → concurrent | 3 / 3 | -0.9 | -4.8 | — |
| interrupt | sequential → full | 3 / 3 | -0.8 | -11.7 | — |
| move | sequential → concurrent | 3 / 3 | 1.8 | 18.5 | — |
| move | sequential → full | 3 / 3 | 66.1 | 730.5 | — |
| noise | sequential → concurrent | 3 / 3 | 2.4 | 5.9 | — |
| noise | sequential → full | 3 / 3 | 28.1 | 162.2 | — |
| overlay | sequential → concurrent | 3 / 3 | -1.7 | -16.7 | — |
| overlay | sequential → full | 3 / 3 | -0.7 | -9.3 | — |
| recovery | sequential → concurrent | 3 / 3 | -0.7 | 17.6 | — |
| recovery | sequential → full | 3 / 3 | 13.3 | 147.2 | — |
| stale | sequential → concurrent | 3 / 3 | 1.9 | 13.1 | — |
| stale | sequential → full | 3 / 3 | -70.7 | -373.7 | — |
| static | sequential → concurrent | 3 / 3 | -0.5 | -2.9 | — |
| static | sequential → full | 3 / 3 | 28.2 | 158.1 | — |
| switch | sequential → concurrent | 3 / 3 | -2.7 | -34.8 | — |
| switch | sequential → full | 3 / 3 | 0.4 | 5.0 | — |

