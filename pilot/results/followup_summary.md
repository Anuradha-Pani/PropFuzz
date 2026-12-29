# Follow-up experiments (seeds 11-20, 10 runs each)
`eq_*`: equal number of inputs, mutant runs free. `gated`: mutants run only when the original run raised a level or added coverage.

## tcas
| config | runs | inputs | mutant runs | mutants killed | faults |
|---|---|---|---|---|---|
| coverage | 10 | 100000 | 0 | 93.5 | 38 |
| propfuzz | 10 | 26658.5 | 73341.5 | 91 | 37 |
| eq_coverage | 10 | 20000 | 0 | 89 | 35 |
| eq_propfuzz_free | 10 | 20000 | 57040.5 | 90.5 | 37 |
| gated | 10 | 99873 | 127 | 92.5 | 38 |
| k1 | 10 | 69175.5 | 30824.5 | 93 | 37.5 |
| k3 | 10 | 42729.5 | 57270.5 | 91.5 | 36.5 |
| beta0 | 10 | 26563 | 73437 | 91.5 | 37 |
| beta2 | 10 | 27535 | 72465 | 90.5 | 37 |
| W500 | 10 | 26756 | 73244 | 90.5 | 37 |
| W8000 | 10 | 26643.5 | 73356.5 | 91 | 37 |

mut: first vs second (A12>0.5 favours the first)
- k1 vs propfuzz: p=0.0055, Holm p=0.0554, A12=0.86
- gated vs propfuzz: p=0.0374, Holm p=0.3367, A12=0.78
- propfuzz vs coverage: p=0.1268, Holm p=1.0000, A12=0.29
- eq_propfuzz_free vs eq_coverage: p=0.1666, Holm p=1.0000, A12=0.69
- beta2 vs propfuzz: p=0.2548, Holm p=1.0000, A12=0.35
- W8000 vs propfuzz: p=0.4026, Holm p=1.0000, A12=0.39
- k3 vs propfuzz: p=0.4635, Holm p=1.0000, A12=0.60
- beta0 vs propfuzz: p=0.4645, Holm p=1.0000, A12=0.60
- gated vs coverage: p=0.6729, Holm p=1.0000, A12=0.44
- W500 vs propfuzz: p=0.7866, Holm p=1.0000, A12=0.46

fault: first vs second (A12>0.5 favours the first)
- eq_propfuzz_free vs eq_coverage: p=0.0818, Holm p=0.8176, A12=0.73
- k3 vs propfuzz: p=0.3941, Holm p=1.0000, A12=0.39
- k1 vs propfuzz: p=0.3994, Holm p=1.0000, A12=0.61
- beta2 vs propfuzz: p=0.4343, Holm p=1.0000, A12=0.40
- propfuzz vs coverage: p=0.5429, Holm p=1.0000, A12=0.42
- gated vs propfuzz: p=0.6551, Holm p=1.0000, A12=0.56
- W500 vs propfuzz: p=0.8450, Holm p=1.0000, A12=0.47
- beta0 vs propfuzz: p=0.9058, Holm p=1.0000, A12=0.52
- W8000 vs propfuzz: p=0.9373, Holm p=1.0000, A12=0.48
- gated vs coverage: p=0.9659, Holm p=1.0000, A12=0.49

## replace
| config | runs | inputs | mutant runs | mutants killed | faults |
|---|---|---|---|---|---|
| coverage | 10 | 50000 | 0 | 578.5 | 30 |
| propfuzz | 10 | 9776.5 | 40223.5 | 565 | 27.5 |
| eq_coverage | 10 | 10000 | 0 | 570 | 28 |
| eq_propfuzz_free | 10 | 10000 | 42103 | 567.5 | 27.5 |
| gated | 10 | 48119 | 1881 | 577.5 | 29 |
| k1 | 10 | 29595.5 | 20404.5 | 575.5 | 30 |
| k3 | 10 | 17987 | 32013 | 572.5 | 28.5 |
| beta0 | 10 | 10624 | 39376 | 564.5 | 28 |
| beta2 | 10 | 9259 | 40741 | 570 | 28 |
| W500 | 10 | 9776.5 | 40223.5 | 565 | 27.5 |
| W8000 | 10 | 9776.5 | 40223.5 | 565 | 27.5 |

mut: first vs second (A12>0.5 favours the first)
- propfuzz vs coverage: p=0.0002, Holm p=0.0017, A12=0.00
- k1 vs propfuzz: p=0.0002, Holm p=0.0017, A12=1.00
- gated vs propfuzz: p=0.0002, Holm p=0.0017, A12=0.99
- k3 vs propfuzz: p=0.0486, Holm p=0.3402, A12=0.77
- eq_propfuzz_free vs eq_coverage: p=0.1602, Holm p=0.9614, A12=0.31
- gated vs coverage: p=0.1894, Holm p=0.9614, A12=0.33
- beta0 vs propfuzz: p=0.8199, Holm p=1.0000, A12=0.54
- beta2 vs propfuzz: p=0.9697, Holm p=1.0000, A12=0.51
- W500 vs propfuzz: p=1.0000, Holm p=1.0000, A12=0.50
- W8000 vs propfuzz: p=1.0000, Holm p=1.0000, A12=0.50

fault: first vs second (A12>0.5 favours the first)
- k1 vs propfuzz: p=0.0022, Holm p=0.0221, A12=0.90
- propfuzz vs coverage: p=0.0026, Holm p=0.0238, A12=0.11
- gated vs propfuzz: p=0.0208, Holm p=0.1667, A12=0.79
- gated vs coverage: p=0.1120, Holm p=0.7838, A12=0.30
- k3 vs propfuzz: p=0.5522, Holm p=1.0000, A12=0.58
- eq_propfuzz_free vs eq_coverage: p=0.5800, Holm p=1.0000, A12=0.42
- beta0 vs propfuzz: p=0.7556, Holm p=1.0000, A12=0.46
- beta2 vs propfuzz: p=0.8157, Holm p=1.0000, A12=0.54
- W500 vs propfuzz: p=1.0000, Holm p=1.0000, A12=0.50
- W8000 vs propfuzz: p=1.0000, Holm p=1.0000, A12=0.50