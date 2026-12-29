# Saved-suite experiment (seeds 21-30, 10 runs each)

## tcas
| suite | runs | tests saved | mutants killed | faults detected |
|---|---|---|---|---|
| PropFuzz gated | 10 | 21.5 | 63.5 | 10.5 |
| Coverage | 10 | 9 | 57.5 | 8 |
| Coverage + random, same size | 10 | 21.5 | 63 | 12 |
| Kill-only gated | 10 | 17.5 | 63.5 | 10 |
| PropFuzz default | 10 | 75.5 | 87.5 | 31.5 |
- mutants: PropFuzz gated vs Coverage: Holm p=0.0609, A12=0.81
- mutants: PropFuzz gated vs Kill-only gated: Holm p=1.0000, A12=0.58
- mutants: PropFuzz gated vs Coverage + random, same size: Holm p=1.0000, A12=0.48
- faults: PropFuzz gated vs Coverage: Holm p=0.1718, A12=0.76
- faults: PropFuzz gated vs Coverage + random, same size: Holm p=0.6847, A12=0.37
- faults: PropFuzz gated vs Kill-only gated: Holm p=0.6847, A12=0.57

## replace
| suite | runs | tests saved | mutants killed | faults detected |
|---|---|---|---|---|
| PropFuzz gated | 10 | 361.5 | 556.5 | 25.5 |
| Coverage | 10 | 336 | 554.5 | 25 |
| Coverage + random, same size | 10 | 364 | 555 | 25 |
| Kill-only gated | 10 | 354 | 555.5 | 24.5 |
| PropFuzz default | 10 | 477.5 | 551 | 24 |
- mutants: PropFuzz gated vs Kill-only gated: Holm p=1.0000, A12=0.56
- mutants: PropFuzz gated vs Coverage: Holm p=1.0000, A12=0.51
- mutants: PropFuzz gated vs Coverage + random, same size: Holm p=1.0000, A12=0.50
- faults: PropFuzz gated vs Kill-only gated: Holm p=1.0000, A12=0.61
- faults: PropFuzz gated vs Coverage: Holm p=1.0000, A12=0.58
- faults: PropFuzz gated vs Coverage + random, same size: Holm p=1.0000, A12=0.58