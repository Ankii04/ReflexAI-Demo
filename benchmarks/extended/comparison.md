# Offline contention stress • six concurrent lanes

Read the stress methodology in ../README.md. Scheduling contention affects latency. These values cannot replace the single-process smoke run or a live evaluation.

# Simulated inference • synthetic speech

1800 of 1800 attempts recorded. Configured delay 500 ms. All times in milliseconds.

The benchmark measures the controlled challenge engine. It cannot establish live microphone or OS response time. Offline provider delays include a modeled stream tail. Gains depend on that assumption. Hybrid uses a local path and is excluded from comparisons.

Latency percentiles cover successful timed trials without wrong actions. Success and sub-second shares include every attempt in their denominator. With fewer than 100 observations, treat tails as descriptive only. A dash indicates missing data.

| Scenario | Mode | Timed / all | Success | <1 s | p50 | p95 | p99 | Verified p50 | Requests |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| decoy | sequential | 30 / 30 | 100.0% | 100.0% | 662.1 | 695.6 | 809.6 | 678.7 | 30 |
| decoy | concurrent | 30 / 30 | 100.0% | 100.0% | 528.5 | 546.0 | 549.6 | 543.5 | 30 |
| decoy | speculative | 30 / 30 | 100.0% | 100.0% | 380.5 | 402.1 | 408.8 | 395.8 | 30 |
| decoy | full | 30 / 30 | 100.0% | 100.0% | 383.0 | 402.5 | 428.4 | 396.5 | 30 |
| decoy | hybrid | 30 / 30 | 100.0% | 100.0% | 7.2 | 16.6 | 17.0 | 21.5 | 0 |
| delay | sequential | 30 / 30 | 100.0% | 96.7% | 970.0 | 993.0 | 1004.1 | 985.6 | 30 |
| delay | concurrent | 30 / 30 | 100.0% | 96.7% | 781.1 | 821.2 | 975.1 | 798.8 | 30 |
| delay | speculative | 30 / 30 | 100.0% | 100.0% | 635.6 | 652.2 | 671.2 | 650.1 | 30 |
| delay | full | 30 / 30 | 100.0% | 100.0% | 627.1 | 656.8 | 749.3 | 644.9 | 30 |
| delay | hybrid | 30 / 30 | 100.0% | 100.0% | 9.3 | 16.0 | 58.7 | 25.8 | 0 |
| flood | sequential | 30 / 30 | 100.0% | 100.0% | 689.5 | 711.9 | 759.6 | 706.1 | 30 |
| flood | concurrent | 30 / 30 | 100.0% | 100.0% | 546.6 | 656.3 | 770.8 | 558.9 | 30 |
| flood | speculative | 30 / 30 | 100.0% | 100.0% | 411.8 | 452.7 | 460.6 | 425.0 | 30 |
| flood | full | 30 / 30 | 100.0% | 96.7% | 415.0 | 460.3 | 898.1 | 428.2 | 30 |
| flood | hybrid | 30 / 30 | 100.0% | 100.0% | 29.4 | 47.8 | 92.0 | 42.4 | 0 |
| injection | sequential | 30 / 30 | 100.0% | 100.0% | 661.3 | 677.7 | 678.4 | 681.6 | 30 |
| injection | concurrent | 30 / 30 | 100.0% | 100.0% | 522.9 | 548.2 | 551.2 | 538.8 | 30 |
| injection | speculative | 30 / 30 | 100.0% | 100.0% | 382.9 | 412.6 | 562.0 | 397.5 | 30 |
| injection | full | 30 / 30 | 100.0% | 100.0% | 379.0 | 391.7 | 396.8 | 393.9 | 30 |
| injection | hybrid | 30 / 30 | 100.0% | 100.0% | 4.8 | 15.9 | 17.3 | 21.9 | 0 |
| interrupt | sequential | 30 / 30 | 100.0% | 100.0% | 664.3 | 698.0 | 841.2 | 677.7 | 30 |
| interrupt | concurrent | 30 / 30 | 100.0% | 100.0% | 527.6 | 542.3 | 548.5 | 543.2 | 30 |
| interrupt | speculative | 30 / 30 | 100.0% | 100.0% | 528.0 | 553.3 | 555.7 | 546.1 | 60 |
| interrupt | full | 30 / 30 | 100.0% | 100.0% | 532.0 | 561.6 | 633.2 | 548.6 | 59 |
| interrupt | hybrid | 30 / 30 | 100.0% | 100.0% | 21.8 | 38.2 | 40.6 | 36.1 | 0 |
| move | sequential | 30 / 30 | 100.0% | 0.0% | 1370.3 | 1416.6 | 1532.0 | 1383.1 | 60 |
| move | concurrent | 30 / 30 | 100.0% | 0.0% | 1086.9 | 1262.9 | 1435.0 | 1102.6 | 60 |
| move | speculative | 30 / 30 | 100.0% | 0.0% | 1504.2 | 1529.3 | 1537.2 | 1517.8 | 89 |
| move | full | 30 / 30 | 100.0% | 100.0% | 378.2 | 398.8 | 616.0 | 392.2 | 30 |
| move | hybrid | 30 / 30 | 100.0% | 100.0% | 8.2 | 15.3 | 92.0 | 22.4 | 0 |
| noise | sequential | 30 / 30 | 100.0% | 96.7% | 688.1 | 741.8 | 1035.2 | 704.0 | 30 |
| noise | concurrent | 30 / 30 | 100.0% | 100.0% | 528.7 | 555.7 | 567.1 | 543.2 | 30 |
| noise | speculative | 30 / 30 | 100.0% | 100.0% | 388.2 | 455.0 | 566.0 | 401.0 | 30 |
| noise | full | 30 / 30 | 100.0% | 100.0% | 380.6 | 419.9 | 438.6 | 399.4 | 30 |
| noise | hybrid | 30 / 30 | 100.0% | 100.0% | 8.2 | 13.6 | 322.3 | 22.4 | 0 |
| overlay | sequential | 30 / 30 | 100.0% | 0.0% | 1442.4 | 1496.0 | 1505.3 | 1455.9 | 60 |
| overlay | concurrent | 30 / 30 | 100.0% | 0.0% | 1305.5 | 1333.0 | 1335.3 | 1320.5 | 59 |
| overlay | speculative | 30 / 30 | 100.0% | 0.0% | 1300.9 | 1345.0 | 1459.4 | 1314.0 | 60 |
| overlay | full | 30 / 30 | 100.0% | 0.0% | 1304.1 | 1416.9 | 1536.7 | 1318.5 | 60 |
| overlay | hybrid | 30 / 30 | 100.0% | 100.0% | 7.0 | 14.2 | 15.1 | 21.4 | 0 |
| recovery | sequential | 30 / 30 | 100.0% | 0.0% | 1371.5 | 1393.6 | 1403.8 | 1385.8 | 60 |
| recovery | concurrent | 30 / 30 | 100.0% | 0.0% | 1103.0 | 1128.2 | 1137.8 | 1119.1 | 60 |
| recovery | speculative | 30 / 30 | 100.0% | 96.7% | 968.4 | 985.8 | 1024.4 | 982.5 | 60 |
| recovery | full | 30 / 30 | 100.0% | 96.7% | 956.6 | 990.5 | 1003.4 | 971.3 | 60 |
| recovery | hybrid | 30 / 30 | 100.0% | 100.0% | 79.8 | 94.7 | 98.8 | 95.4 | 0 |
| stale | sequential | 30 / 30 | 100.0% | 100.0% | 663.9 | 703.7 | 706.2 | 677.7 | 30 |
| stale | concurrent | 30 / 30 | 100.0% | 100.0% | 525.9 | 544.8 | 551.1 | 541.1 | 30 |
| stale | speculative | 30 / 30 | 100.0% | 100.0% | 906.9 | 939.1 | 975.3 | 920.5 | 60 |
| stale | full | 30 / 30 | 100.0% | 100.0% | 902.4 | 920.0 | 951.8 | 916.8 | 60 |
| stale | hybrid | 30 / 30 | 100.0% | 100.0% | 21.8 | 32.8 | 50.9 | 36.2 | 0 |
| static | sequential | 30 / 30 | 100.0% | 100.0% | 661.5 | 686.8 | 700.1 | 678.7 | 30 |
| static | concurrent | 30 / 30 | 100.0% | 100.0% | 524.5 | 546.0 | 612.5 | 539.6 | 30 |
| static | speculative | 30 / 30 | 100.0% | 100.0% | 385.9 | 408.1 | 413.3 | 400.2 | 30 |
| static | full | 30 / 30 | 100.0% | 100.0% | 380.4 | 400.1 | 403.5 | 396.8 | 30 |
| static | hybrid | 30 / 30 | 100.0% | 100.0% | 8.6 | 16.4 | 17.5 | 23.0 | 0 |
| switch | sequential | 30 / 30 | 100.0% | 0.0% | 1435.6 | 1467.7 | 1788.8 | 1453.9 | 60 |
| switch | concurrent | 30 / 30 | 100.0% | 0.0% | 1312.8 | 1336.7 | 1360.5 | 1327.8 | 60 |
| switch | speculative | 30 / 30 | 100.0% | 0.0% | 1299.3 | 1324.6 | 1356.2 | 1313.5 | 60 |
| switch | full | 30 / 30 | 100.0% | 0.0% | 1295.4 | 1340.4 | 1441.9 | 1307.3 | 60 |
| switch | hybrid | 30 / 30 | 100.0% | 100.0% | 6.9 | 15.9 | 593.2 | 21.1 | 0 |

## Paired comparisons

Positive values indicate faster treatment. Each pair shares a task, seed and target. Percentage change uses the two medians on mutual successes. Savings use the median of individual differences. The 95% interval uses 2,000 bootstrap resamples when at least ten pairs qualify.

| Scenario | Comparison | Matched / paired | p50 gain (%) | Saved (ms) | 95% interval |
|---|---|---:|---:|---:|---:|
| decoy | sequential → concurrent | 30 / 30 | 20.2 | 136.9 | 131.3 to 147.2 |
| decoy | concurrent → speculative | 30 / 30 | 28.0 | 143.7 | 139.6 to 151.1 |
| decoy | speculative → full | 30 / 30 | -0.7 | -1.5 | -7.1 to 3.0 |
| decoy | sequential → full | 30 / 30 | 42.2 | 281.0 | 271.5 to 290.6 |
| delay | sequential → concurrent | 30 / 30 | 19.5 | 185.8 | 180.2 to 192.7 |
| delay | concurrent → speculative | 30 / 30 | 18.6 | 149.1 | 142.5 to 159.7 |
| delay | speculative → full | 30 / 30 | 1.3 | 5.2 | -1.0 to 9.3 |
| delay | sequential → full | 30 / 30 | 35.4 | 339.4 | 333.4 to 347.8 |
| flood | sequential → concurrent | 30 / 30 | 20.7 | 137.3 | 131.2 to 150.2 |
| flood | concurrent → speculative | 30 / 30 | 24.7 | 138.1 | 126.5 to 151.9 |
| flood | speculative → full | 30 / 30 | -0.8 | 1.4 | -5.5 to 6.1 |
| flood | sequential → full | 30 / 30 | 39.8 | 278.2 | 271.2 to 287.1 |
| injection | sequential → concurrent | 30 / 30 | 20.9 | 138.3 | 131.8 to 143.9 |
| injection | concurrent → speculative | 30 / 30 | 26.8 | 139.4 | 133.7 to 146.8 |
| injection | speculative → full | 30 / 30 | 1.0 | 3.6 | 0.2 to 8.4 |
| injection | sequential → full | 30 / 30 | 42.7 | 283.1 | 278.1 to 292.2 |
| interrupt | sequential → concurrent | 30 / 30 | 20.6 | 141.0 | 132.6 to 144.1 |
| interrupt | concurrent → speculative | 30 / 30 | -0.1 | -3.4 | -11.7 to 6.6 |
| interrupt | speculative → full | 30 / 30 | -0.8 | -1.8 | -11.7 to 11.6 |
| interrupt | sequential → full | 30 / 30 | 19.9 | 138.0 | 133.8 to 142.2 |
| move | sequential → concurrent | 30 / 30 | 20.7 | 280.7 | 266.7 to 290.3 |
| move | concurrent → speculative | 30 / 30 | -38.4 | -412.6 | -424.2 to -403.7 |
| move | speculative → full | 30 / 30 | 74.8 | 1118.8 | 1105.5 to 1129.6 |
| move | sequential → full | 30 / 30 | 72.4 | 989.0 | 974.7 to 998.7 |
| noise | sequential → concurrent | 30 / 30 | 23.2 | 164.2 | 157.3 to 172.5 |
| noise | concurrent → speculative | 30 / 30 | 26.6 | 138.0 | 133.3 to 145.4 |
| noise | speculative → full | 30 / 30 | 1.9 | 1.4 | -1.5 to 8.6 |
| noise | sequential → full | 30 / 30 | 44.7 | 309.8 | 300.8 to 316.8 |
| overlay | sequential → concurrent | 30 / 30 | 9.5 | 142.4 | 132.0 to 153.1 |
| overlay | concurrent → speculative | 30 / 30 | 0.3 | -6.9 | -10.5 to 21.6 |
| overlay | speculative → full | 30 / 30 | -0.2 | 4.0 | -8.5 to 14.6 |
| overlay | sequential → full | 30 / 30 | 9.6 | 136.4 | 128.2 to 155.8 |
| recovery | sequential → concurrent | 30 / 30 | 19.6 | 269.7 | 259.8 to 279.0 |
| recovery | concurrent → speculative | 30 / 30 | 12.2 | 137.5 | 126.1 to 145.8 |
| recovery | speculative → full | 30 / 30 | 1.2 | 7.0 | -0.9 to 13.5 |
| recovery | sequential → full | 30 / 30 | 30.2 | 415.7 | 410.9 to 420.9 |
| stale | sequential → concurrent | 30 / 30 | 20.8 | 136.4 | 129.6 to 149.2 |
| stale | concurrent → speculative | 30 / 30 | -72.4 | -378.4 | -388.0 to -375.0 |
| stale | speculative → full | 30 / 30 | 0.5 | 5.7 | 0.9 to 12.8 |
| stale | sequential → full | 30 / 30 | -35.9 | -237.4 | -248.0 to -227.9 |
| static | sequential → concurrent | 30 / 30 | 20.7 | 137.9 | 130.6 to 145.0 |
| static | concurrent → speculative | 30 / 30 | 26.4 | 138.3 | 134.8 to 149.6 |
| static | speculative → full | 30 / 30 | 1.4 | 5.4 | -3.0 to 13.5 |
| static | sequential → full | 30 / 30 | 42.5 | 280.6 | 273.8 to 288.6 |
| switch | sequential → concurrent | 30 / 30 | 8.6 | 131.3 | 122.9 to 143.5 |
| switch | concurrent → speculative | 30 / 30 | 1.0 | 13.6 | 2.5 to 22.2 |
| switch | speculative → full | 30 / 30 | 0.3 | -0.0 | -3.6 to 15.2 |
| switch | sequential → full | 30 / 30 | 9.8 | 143.1 | 131.5 to 152.2 |
