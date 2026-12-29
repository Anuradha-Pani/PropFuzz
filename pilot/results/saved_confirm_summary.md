# Saved-suite confirmation (seeds 31-40, 10 runs each)

## tcas
| suite | runs | tests saved | mutants killed | faults detected |
|---|---|---|---|---|
| PropFuzz | 10 | 80 | 88 | 32.5 |
| Coverage | 10 | 9 | 54.5 | 5.5 |
| Coverage + random, same size | 10 | 80 | 71 | 15 |
| Kill-only | 10 | 48 | 87.5 | 32.5 |
- mutants: PropFuzz vs Coverage: Holm p=0.0005, A12=1.00
- mutants: PropFuzz vs Coverage + random, same size: Holm p=0.0005, A12=1.00
- mutants: PropFuzz vs Kill-only: Holm p=0.5929, A12=0.57
- faults: PropFuzz vs Coverage: Holm p=0.0005, A12=1.00
- faults: PropFuzz vs Coverage + random, same size: Holm p=0.0005, A12=1.00
- faults: PropFuzz vs Kill-only: Holm p=1.0000, A12=0.49

## replace
| suite | runs | tests saved | mutants killed | faults detected |
|---|---|---|---|---|
| PropFuzz | 10 | 479 | 558 | 27 |
| Coverage | 10 | 324.5 | 554.5 | 26 |
| Coverage + random, same size | 10 | 479 | 555 | 26 |
| Kill-only | 10 | 420.5 | 552 | 26.5 |
- mutants: PropFuzz vs Kill-only: Holm p=1.0000, A12=0.62
- mutants: PropFuzz vs Coverage: Holm p=1.0000, A12=0.60
- mutants: PropFuzz vs Coverage + random, same size: Holm p=1.0000, A12=0.51
- faults: PropFuzz vs Coverage: Holm p=0.0410, A12=0.82
- faults: PropFuzz vs Coverage + random, same size: Holm p=0.1181, A12=0.75
- faults: PropFuzz vs Kill-only: Holm p=0.2982, A12=0.64