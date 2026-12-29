# PropFuzz

**Propagation-Rewarded Bandit Scheduling for Mutation-Guided Fuzzing of C Programs**

Accepted as poster P08 in the ISEC 2027 Student Poster Track (Mumbai, 18–20 February 2027).

**Authors:** Anuradha Pani, Shyama Shree Padhi, Neha Sabat, Bhaskar Sri Viswaroopanand, Vishal Kumar Swain, Sangharatna Godboley

## The idea

A test can run a faulty line without revealing the fault. PropFuzz rewards a test input for each step it moves a planted fault (a mutant) towards the output: reached, infected, propagated, killed. A discounted-UCB bandit then decides which part of the program to fuzz next.

![PropFuzz architecture](docs/PropFuzz_architecture.png)

The diagram shows the full design. The code here is a small standalone prototype, not yet built on LLVM/AFL++.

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

All experiments, including the negative results, are in [pilot/results](pilot/results).

## Contents

- [demo/clamp_demo.c](demo/clamp_demo.c): a small example of a mutant that survives full branch coverage
- [pilot/src](pilot/src): prototype and experiment scripts
- [pilot/README.md](pilot/README.md): setup and commands

The subject programs come from the Software-artifact Infrastructure Repository (SIR) and are not included. Get them from SIR and place them in `pilot/sir/`.
