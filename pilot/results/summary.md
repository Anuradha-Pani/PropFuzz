# PropFuzz pilot results

## tcas: 127 mutants after TCE (132 generated, 0 equivalent, 5 duplicate), 38 seeded faults
mutants never killed by any run: 28
| strategy | runs | inputs (median) | mutants killed @1% | @5% | @10% | @50% | @100% (IQR) | score % | faults @10% | @100% (IQR) |
|---|---|---|---|---|---|---|---|---|---|---|
| random | 10 | 100000 | 82 | 86.5 | 89 | 91.5 | 94 (92.25-94.75) | 74.0 | 36 | 38 (37-38) |
| coverage | 10 | 100000 | 83 | 87.5 | 88 | 91 | 92.5 (92-94.75) | 72.8 | 35.5 | 38 (37-38) |
| killonly | 10 | 27250.5 | 73.5 | 83.5 | 86.5 | 90 | 91 (90-92.75) | 71.7 | 35 | 37 (36.25-37) |
| roundrobin | 10 | 30264 | 76.5 | 83.5 | 86 | 89 | 92.5 (91.25-93) | 72.8 | 33.5 | 37 (37-38) |
| propfuzz | 10 | 28615.5 | 74.5 | 85.5 | 86 | 89.5 | 92 (90.5-93) | 72.4 | 34 | 37 (36.25-38) |
| propfuzz_b0 | 10 | 26303 | 74 | 83 | 86 | 88.5 | 91 (89-92.75) | 71.7 | 34 | 37 (36.25-37) |

PropFuzz vs others, mut at 100% budget (Mann-Whitney, Holm within program and metric; A12>0.5 favours PropFuzz)
- random: p=0.0466, Holm p=0.2328, A12=0.23
- coverage: p=0.2478, Holm p=0.9910, A12=0.34
- propfuzz_b0: p=0.2980, Holm p=0.9910, A12=0.64
- killonly: p=0.5370, Holm p=1.0000, A12=0.58
- roundrobin: p=0.6991, Holm p=1.0000, A12=0.45

PropFuzz vs others, fault at 100% budget (Mann-Whitney, Holm within program and metric; A12>0.5 favours PropFuzz)
- random: p=0.2678, Holm p=1.0000, A12=0.36
- coverage: p=0.3242, Holm p=1.0000, A12=0.38
- propfuzz_b0: p=0.4468, Holm p=1.0000, A12=0.60
- killonly: p=0.6339, Holm p=1.0000, A12=0.56
- roundrobin: p=0.6854, Holm p=1.0000, A12=0.45

Level reached at 10% budget -> killed later (PropFuzz runs pooled, mutants still alive at 10%)
- level 0: 0/20 = 0%
- level 1: 8/62 = 13%
- level 2: 22/83 = 27%
- level 3: 2/3 = 67%
- level 4: 35/250 = 14%

## replace: 683 mutants after TCE (711 generated, 8 equivalent, 20 duplicate), 31 seeded faults
mutants never killed by any run: 101
| strategy | runs | inputs (median) | mutants killed @1% | @5% | @10% | @50% | @100% (IQR) | score % | faults @10% | @100% (IQR) |
|---|---|---|---|---|---|---|---|---|---|---|
| random | 10 | 50000 | 484.5 | 532.5 | 546.5 | 561.5 | 566 (561-567.75) | 82.9 | 25 | 28 (27.25-28.75) |
| coverage | 10 | 50000 | 453 | 522 | 546.5 | 574.5 | 579 (577-580) | 84.8 | 25.5 | 30 (30-30) |
| killonly | 10 | 9897.5 | 404 | 465 | 489 | 548.5 | 563.5 (543.25-568.75) | 82.5 | 17 | 27.5 (27-28) |
| roundrobin | 10 | 11468.5 | 398 | 451.5 | 475.5 | 540.5 | 561 (550.5-565.75) | 82.1 | 16 | 27 (26-28) |
| propfuzz | 10 | 9718.5 | 404 | 466 | 493.5 | 552 | 563.5 (552.25-570) | 82.5 | 17.5 | 28 (27.25-29) |
| propfuzz_b0 | 10 | 10969.5 | 404 | 461 | 503 | 553.5 | 566 (558.25-570.5) | 82.9 | 18.5 | 28 (27-28) |

PropFuzz vs others, mut at 100% budget (Mann-Whitney, Holm within program and metric; A12>0.5 favours PropFuzz)
- coverage: p=0.0002, Holm p=0.0009, A12=0.00
- roundrobin: p=0.3841, Holm p=1.0000, A12=0.62
- propfuzz_b0: p=0.5700, Holm p=1.0000, A12=0.42
- killonly: p=0.9396, Holm p=1.0000, A12=0.52
- random: p=1.0000, Holm p=1.0000, A12=0.50

PropFuzz vs others, fault at 100% budget (Mann-Whitney, Holm within program and metric; A12>0.5 favours PropFuzz)
- coverage: p=0.0001, Holm p=0.0007, A12=0.02
- roundrobin: p=0.1416, Holm p=0.5665, A12=0.69
- killonly: p=0.3909, Holm p=1.0000, A12=0.61
- propfuzz_b0: p=0.5557, Holm p=1.0000, A12=0.58
- random: p=0.7220, Holm p=1.0000, A12=0.55

Level reached at 10% budget -> killed later (PropFuzz runs pooled, mutants still alive at 10%)
- level 0: 371/800 = 46%
- level 1: 104/466 = 22%
- level 2: 110/387 = 28%
- level 3: 42/175 = 24%
- level 4: 93/141 = 66%