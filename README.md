# PropFuzz

**Propagation-Rewarded Bandit Scheduling for Mutation-Guided Fuzzing of C Programs**

Accepted as poster P08 in the ISEC 2027 Student Poster Track (Mumbai, 18–20 February 2027).

**Authors:** Anuradha Pani, Shyama Shree Padhi, Neha Sabat, Bhaskar Sri Viswaroopanand, Vishal Kumar Swain, Sangharatna Godboley

**Poster:** [PDF, A1](docs/PropFuzz_poster_A1.pdf) | [image](docs/PropFuzz_poster.png)

[![PropFuzz poster](docs/PropFuzz_poster.png)](docs/PropFuzz_poster_A1.pdf)

## The idea

A test can run a faulty line without revealing the fault. PropFuzz rewards a test input for each step it moves a planted fault (a mutant) towards the output: reached, infected, propagated, killed. A discounted-UCB bandit then decides which part of the program to fuzz next.

![PropFuzz architecture](docs/PropFuzz_architecture.png)

The diagram shows the full design. The code here is a small standalone prototype, not yet built on LLVM/AFL++.

## Example: full branch coverage, but the mutant survives

```c
int clamp(int a, int b) {
    int s = a + b;            // mutant: a - b
    if (s > 100) s = 100;
    return s > 0 ? s : 0;
}
```

| Input | s: original / mutant | Output: original / mutant | Level |
|---|---|---|---|
| (0, 0) | 0 / 0 | 0 / 0 | 1, reached |
| (200, 1) | 201 / 199 | 100 / 100 | 3, reaches a nearby use |
| (3, 2) | 5 / 1 | 5 / 1 | 5, killed |

The first two inputs cover every branch, yet the mutant survives. Input (3, 2) kills it but adds no new coverage, so a coverage-guided fuzzer would not keep it.

## How it works

**Levels.** 0 not reached, 1 reached, 2 infected (the value differs), 3 the difference reaches a nearby use, 4 it reaches the function return or a global, 5 killed (the output differs).

**Reward.** An input earns its new progress on the live mutants of the chosen region, divided by the maximum possible progress, plus a bonus β for each kill.

**Region bandit.** Each region of the program is an arm. The next region is the one with the highest recent average reward plus a bonus for regions tried less often.

**Cost.** Only infected mutants are run, at most k_max per input.

**Equivalent mutants.** Compiler-based filtering (TCE) removes some first. Mutants marked stagnant are only paused; they are not reported as equivalent and still count in the score.

## Pilot results

Seeded faults detected by the tests each strategy saves (median of 10 runs):

| Strategy | tcas (38 faults) | replace (31 faults) |
|---|---|---|
| Coverage-guided | 5.5 | 26 |
| Coverage + random tests, same size | 15 | 26 |
| Kill-only reward | 32.5 | 26.5 |
| PropFuzz | 32.5 | 27 |

- On `tcas`, saved tests from PropFuzz detect far more faults than those from coverage guidance.
- Kill-only reward does as well, so the graded reward has not yet shown an extra benefit.
- Counting all generated inputs, PropFuzz does not beat coverage guidance, and on `replace` it finds fewer faults (28 vs. 30).

### Follow-up experiments

| Question | Result |
|---|---|
| What if mutant runs were free? | With equal inputs, no significant difference from coverage guidance |
| Run mutants only for promising inputs (gating)? | On `replace`, kills more mutants than the default (577.5 vs. 565) and does not differ significantly from coverage guidance |
| Run at most one mutant per input? | On `replace`, kills more mutants than the default (575.5 vs. 565) |
| Do the kill bonus β and window W matter? | No significant difference, but the runs were short |
| Are the saved tests better? | Yes on `tcas` (table above); on `replace`, no significant gain over a same-size suite |

Mutant runs used 71–81% of the budget, so reducing that cost is the main next step.

### Limits

The pilot covers two small programs, counts executions and not time, and uses whole functions as regions. More limits are listed in [pilot/README.md](pilot/README.md).

### Next steps

Build PropFuzz on LLVM/AFL++, reduce the cost of mutant runs, and compare with AFL++, AFLGo, KLEE, SEMu and MOTIF on larger programs.

All experiments, including the negative results, are in [pilot/results](pilot/results).

## Contents

- [demo/clamp_demo.c](demo/clamp_demo.c): a small example of a mutant that survives full branch coverage
- [pilot/src](pilot/src): prototype and experiment scripts
- [pilot/README.md](pilot/README.md): setup and commands

The subject programs come from the Software-artifact Infrastructure Repository (SIR) and are not included. Get them from SIR and place them in `pilot/sir/`.
