# Volume VI — reproducible CI timings (observed)

These timings are per-run measurements in an uncontrolled/shared environment, not an engine-strength or global SOTA claim.

Python: 3.12.16
CPU: AMD EPYC 7763 64-Core Processor
System: Linux-7.0.0-1017-azure-x86_64-with-glibc2.39
Repetitions: 7
Warmups per workload: 2

| Workload | Algorithm | Depth | Nodes / Result | Median (ms) | P95 (ms) |
|---|---|---:|---|---:|---:|
| start_perft_2 | perft | - | 400 | 1.096 | 1.628 |
| start_perft_3 | perft | - | 8902 | 18.635 | 35.265 |
| start_perft_4 | perft | - | 197281 | 429.112 | 448.691 |
| initial_position | negamax | 2 | 421 nodes / 0cp | 12.060 | 12.200 |
| initial_position | alpha_beta | 2 | 60 nodes / 0cp | 2.425 | 2.467 |
| initial_position | negamax | 3 | 9323 nodes / 0cp | 271.395 | 273.033 |
| initial_position | alpha_beta | 3 | 581 nodes / 0cp | 17.963 | 18.362 |
| after_e4_e5 | negamax | 2 | 865 nodes / 0cp | 24.923 | 25.011 |
| after_e4_e5 | alpha_beta | 2 | 87 nodes / 0cp | 3.753 | 3.824 |
| after_e4_e5 | negamax | 3 | 25690 nodes / 100cp | 755.745 | 762.476 |
| after_e4_e5 | alpha_beta | 3 | 1070 nodes / 100cp | 34.657 | 34.936 |
| after_queens_pawn | negamax | 2 | 1017 nodes / 0cp | 29.651 | 29.993 |
| after_queens_pawn | alpha_beta | 2 | 155 nodes / 0cp | 6.016 | 6.284 |
| after_queens_pawn | negamax | 3 | 30899 nodes / 100cp | 924.021 | 943.846 |
| after_queens_pawn | alpha_beta | 3 | 1594 nodes / 100cp | 52.664 | 53.012 |

## Validity and caveats

- not a comparison of two equally optimized implementations
- no SOTA chess strength established
- small workload and shared CI runners may distort latency
- no general theoretical complexity inferred from empirical data
