# Simulated inference • synthetic speech

60 of 60 attempts recorded. Configured delay 500 ms. All times in milliseconds.

The benchmark measures the controlled challenge engine. It cannot establish live microphone or OS response time. Offline provider delays include a modeled stream tail. Gains depend on that assumption. Hybrid uses a local path and is excluded from comparisons.

Latency percentiles cover successful timed trials without wrong actions. Success and sub-second shares include every attempt in their denominator. With fewer than 100 observations, treat tails as descriptive only. A dash indicates missing data.

| Scenario | Mode | Timed / all | Success | <1 s | p50 | p95 | p99 | Verified p50 | Requests |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| decoy | sequential | 1 / 1 | 100.0% | 100.0% | 678.6 | 678.6 | 678.6 | 692.7 | 1 |
| decoy | concurrent | 1 / 1 | 100.0% | 100.0% | 540.0 | 540.0 | 540.0 | 553.8 | 1 |
| decoy | speculative | 1 / 1 | 100.0% | 100.0% | 388.5 | 388.5 | 388.5 | 400.7 | 1 |
| decoy | full | 1 / 1 | 100.0% | 100.0% | 390.1 | 390.1 | 390.1 | 404.9 | 1 |
| decoy | hybrid | 1 / 1 | 100.0% | 100.0% | 8.9 | 8.9 | 8.9 | 21.0 | 0 |
| delay | sequential | 1 / 1 | 100.0% | 100.0% | 975.2 | 975.2 | 975.2 | 995.1 | 1 |
| delay | concurrent | 1 / 1 | 100.0% | 100.0% | 773.3 | 773.3 | 773.3 | 793.6 | 1 |
| delay | speculative | 1 / 1 | 100.0% | 100.0% | 620.4 | 620.4 | 620.4 | 639.5 | 1 |
| delay | full | 1 / 1 | 100.0% | 100.0% | 635.8 | 635.8 | 635.8 | 652.9 | 1 |
| delay | hybrid | 1 / 1 | 100.0% | 100.0% | 9.0 | 9.0 | 9.0 | 22.4 | 0 |
| flood | sequential | 1 / 1 | 100.0% | 100.0% | 686.9 | 686.9 | 686.9 | 696.6 | 1 |
| flood | concurrent | 1 / 1 | 100.0% | 100.0% | 525.3 | 525.3 | 525.3 | 542.0 | 1 |
| flood | speculative | 1 / 1 | 100.0% | 100.0% | 393.4 | 393.4 | 393.4 | 405.0 | 1 |
| flood | full | 1 / 1 | 100.0% | 100.0% | 420.1 | 420.1 | 420.1 | 431.1 | 1 |
| flood | hybrid | 1 / 1 | 100.0% | 100.0% | 40.3 | 40.3 | 40.3 | 56.3 | 0 |
| injection | sequential | 1 / 1 | 100.0% | 100.0% | 674.8 | 674.8 | 674.8 | 692.4 | 1 |
| injection | concurrent | 1 / 1 | 100.0% | 100.0% | 525.0 | 525.0 | 525.0 | 537.8 | 1 |
| injection | speculative | 1 / 1 | 100.0% | 100.0% | 390.1 | 390.1 | 390.1 | 403.4 | 1 |
| injection | full | 1 / 1 | 100.0% | 100.0% | 393.9 | 393.9 | 393.9 | 408.5 | 1 |
| injection | hybrid | 1 / 1 | 100.0% | 100.0% | 8.1 | 8.1 | 8.1 | 21.2 | 0 |
| interrupt | sequential | 1 / 1 | 100.0% | 100.0% | 644.0 | 644.0 | 644.0 | 658.3 | 1 |
| interrupt | concurrent | 1 / 1 | 100.0% | 100.0% | 532.0 | 532.0 | 532.0 | 543.3 | 1 |
| interrupt | speculative | 1 / 1 | 100.0% | 100.0% | 516.8 | 516.8 | 516.8 | 529.6 | 2 |
| interrupt | full | 1 / 1 | 100.0% | 100.0% | 512.3 | 512.3 | 512.3 | 524.8 | 2 |
| interrupt | hybrid | 1 / 1 | 100.0% | 100.0% | 19.5 | 19.5 | 19.5 | 32.2 | 0 |
| move | sequential | 1 / 1 | 100.0% | 0.0% | 1394.5 | 1394.5 | 1394.5 | 1424.9 | 2 |
| move | concurrent | 1 / 1 | 100.0% | 0.0% | 1146.2 | 1146.2 | 1146.2 | 1180.7 | 2 |
| move | speculative | 1 / 1 | 100.0% | 0.0% | 1502.6 | 1502.6 | 1502.6 | 1517.8 | 3 |
| move | full | 1 / 1 | 100.0% | 100.0% | 388.1 | 388.1 | 388.1 | 403.2 | 1 |
| move | hybrid | 1 / 1 | 100.0% | 100.0% | 8.6 | 8.6 | 8.6 | 18.2 | 0 |
| noise | sequential | 1 / 1 | 100.0% | 100.0% | 678.2 | 678.2 | 678.2 | 689.4 | 1 |
| noise | concurrent | 1 / 1 | 100.0% | 100.0% | 520.8 | 520.8 | 520.8 | 532.7 | 1 |
| noise | speculative | 1 / 1 | 100.0% | 100.0% | 373.9 | 373.9 | 373.9 | 384.8 | 1 |
| noise | full | 1 / 1 | 100.0% | 100.0% | 380.7 | 380.7 | 380.7 | 394.3 | 1 |
| noise | hybrid | 1 / 1 | 100.0% | 100.0% | 7.9 | 7.9 | 7.9 | 20.1 | 0 |
| overlay | sequential | 1 / 1 | 100.0% | 0.0% | 1432.9 | 1432.9 | 1432.9 | 1450.4 | 2 |
| overlay | concurrent | 1 / 1 | 100.0% | 0.0% | 1310.2 | 1310.2 | 1310.2 | 1332.8 | 2 |
| overlay | speculative | 1 / 1 | 100.0% | 0.0% | 1285.0 | 1285.0 | 1285.0 | 1297.5 | 2 |
| overlay | full | 1 / 1 | 100.0% | 0.0% | 1300.7 | 1300.7 | 1300.7 | 1321.4 | 2 |
| overlay | hybrid | 1 / 1 | 100.0% | 100.0% | 5.0 | 5.0 | 5.0 | 16.9 | 0 |
| recovery | sequential | 1 / 1 | 100.0% | 0.0% | 1352.9 | 1352.9 | 1352.9 | 1363.0 | 2 |
| recovery | concurrent | 1 / 1 | 100.0% | 0.0% | 1278.6 | 1278.6 | 1278.6 | 1351.4 | 2 |
| recovery | speculative | 1 / 1 | 100.0% | 0.0% | 1046.1 | 1046.1 | 1046.1 | 1058.6 | 2 |
| recovery | full | 1 / 1 | 100.0% | 100.0% | 980.6 | 980.6 | 980.6 | 990.5 | 2 |
| recovery | hybrid | 1 / 1 | 100.0% | 100.0% | 72.2 | 72.2 | 72.2 | 85.4 | 0 |
| stale | sequential | 1 / 1 | 100.0% | 100.0% | 675.9 | 675.9 | 675.9 | 689.6 | 1 |
| stale | concurrent | 1 / 1 | 100.0% | 100.0% | 522.5 | 522.5 | 522.5 | 535.1 | 1 |
| stale | speculative | 1 / 1 | 100.0% | 100.0% | 905.4 | 905.4 | 905.4 | 917.3 | 2 |
| stale | full | 1 / 1 | 100.0% | 100.0% | 883.2 | 883.2 | 883.2 | 899.6 | 2 |
| stale | hybrid | 1 / 1 | 100.0% | 100.0% | 23.9 | 23.9 | 23.9 | 39.1 | 0 |
| static | sequential | 1 / 1 | 100.0% | 100.0% | 671.8 | 671.8 | 671.8 | 688.5 | 1 |
| static | concurrent | 1 / 1 | 100.0% | 100.0% | 516.9 | 516.9 | 516.9 | 539.7 | 1 |
| static | speculative | 1 / 1 | 100.0% | 100.0% | 371.9 | 371.9 | 371.9 | 401.3 | 1 |
| static | full | 1 / 1 | 100.0% | 100.0% | 402.3 | 402.3 | 402.3 | 414.4 | 1 |
| static | hybrid | 1 / 1 | 100.0% | 100.0% | 7.4 | 7.4 | 7.4 | 25.9 | 0 |
| switch | sequential | 1 / 1 | 100.0% | 0.0% | 1434.7 | 1434.7 | 1434.7 | 1458.4 | 2 |
| switch | concurrent | 1 / 1 | 100.0% | 0.0% | 1293.9 | 1293.9 | 1293.9 | 1306.0 | 2 |
| switch | speculative | 1 / 1 | 100.0% | 0.0% | 1280.3 | 1280.3 | 1280.3 | 1297.8 | 2 |
| switch | full | 1 / 1 | 100.0% | 0.0% | 1265.2 | 1265.2 | 1265.2 | 1285.5 | 2 |
| switch | hybrid | 1 / 1 | 100.0% | 100.0% | 11.0 | 11.0 | 11.0 | 24.8 | 0 |

## Paired comparisons

Positive values indicate faster treatment. Each pair shares a task, seed and target. Percentage change uses the two medians on mutual successes. Savings use the median of individual differences. The 95% interval uses 2,000 bootstrap resamples when at least ten pairs qualify.

| Scenario | Comparison | Matched / paired | p50 gain (%) | Saved (ms) | 95% interval |
|---|---|---:|---:|---:|---:|
| decoy | sequential → concurrent | 1 / 1 | 20.4 | 138.6 | — |
| decoy | concurrent → speculative | 1 / 1 | 28.1 | 151.6 | — |
| decoy | speculative → full | 1 / 1 | -0.4 | -1.6 | — |
| decoy | sequential → full | 1 / 1 | 42.5 | 288.5 | — |
| delay | sequential → concurrent | 1 / 1 | 20.7 | 202.0 | — |
| delay | concurrent → speculative | 1 / 1 | 19.8 | 152.9 | — |
| delay | speculative → full | 1 / 1 | -2.5 | -15.4 | — |
| delay | sequential → full | 1 / 1 | 34.8 | 339.4 | — |
| flood | sequential → concurrent | 1 / 1 | 23.5 | 161.6 | — |
| flood | concurrent → speculative | 1 / 1 | 25.1 | 131.9 | — |
| flood | speculative → full | 1 / 1 | -6.8 | -26.6 | — |
| flood | sequential → full | 1 / 1 | 38.9 | 266.8 | — |
| injection | sequential → concurrent | 1 / 1 | 22.2 | 149.8 | — |
| injection | concurrent → speculative | 1 / 1 | 25.7 | 134.9 | — |
| injection | speculative → full | 1 / 1 | -1.0 | -3.8 | — |
| injection | sequential → full | 1 / 1 | 41.6 | 280.9 | — |
| interrupt | sequential → concurrent | 1 / 1 | 17.4 | 112.0 | — |
| interrupt | concurrent → speculative | 1 / 1 | 2.9 | 15.2 | — |
| interrupt | speculative → full | 1 / 1 | 0.9 | 4.6 | — |
| interrupt | sequential → full | 1 / 1 | 20.4 | 131.7 | — |
| move | sequential → concurrent | 1 / 1 | 17.8 | 248.4 | — |
| move | concurrent → speculative | 1 / 1 | -31.1 | -356.5 | — |
| move | speculative → full | 1 / 1 | 74.2 | 1114.6 | — |
| move | sequential → full | 1 / 1 | 72.2 | 1006.4 | — |
| noise | sequential → concurrent | 1 / 1 | 23.2 | 157.4 | — |
| noise | concurrent → speculative | 1 / 1 | 28.2 | 147.0 | — |
| noise | speculative → full | 1 / 1 | -1.8 | -6.8 | — |
| noise | sequential → full | 1 / 1 | 43.9 | 297.5 | — |
| overlay | sequential → concurrent | 1 / 1 | 8.6 | 122.7 | — |
| overlay | concurrent → speculative | 1 / 1 | 1.9 | 25.2 | — |
| overlay | speculative → full | 1 / 1 | -1.2 | -15.7 | — |
| overlay | sequential → full | 1 / 1 | 9.2 | 132.2 | — |
| recovery | sequential → concurrent | 1 / 1 | 5.5 | 74.2 | — |
| recovery | concurrent → speculative | 1 / 1 | 18.2 | 232.5 | — |
| recovery | speculative → full | 1 / 1 | 6.3 | 65.5 | — |
| recovery | sequential → full | 1 / 1 | 27.5 | 372.2 | — |
| stale | sequential → concurrent | 1 / 1 | 22.7 | 153.4 | — |
| stale | concurrent → speculative | 1 / 1 | -73.3 | -382.8 | — |
| stale | speculative → full | 1 / 1 | 2.5 | 22.2 | — |
| stale | sequential → full | 1 / 1 | -30.7 | -207.3 | — |
| static | sequential → concurrent | 1 / 1 | 23.1 | 154.9 | — |
| static | concurrent → speculative | 1 / 1 | 28.1 | 145.0 | — |
| static | speculative → full | 1 / 1 | -8.2 | -30.3 | — |
| static | sequential → full | 1 / 1 | 40.1 | 269.5 | — |
| switch | sequential → concurrent | 1 / 1 | 9.8 | 140.7 | — |
| switch | concurrent → speculative | 1 / 1 | 1.1 | 13.7 | — |
| switch | speculative → full | 1 / 1 | 1.2 | 15.1 | — |
| switch | sequential → full | 1 / 1 | 11.8 | 169.5 | — |
