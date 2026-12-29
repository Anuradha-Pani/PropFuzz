# PropFuzz pilot

A standalone, in-process prototype. It is **not** AFL++ or an LLVM pass.

- Results: `results/summary.md` (tables and tests), `results/raw.jsonl` (all 120 runs)
- Programs: SIR `tcas` and `replace`, taken from a GitHub mirror (houzss/Software-Fault-Location-By-SiemensSuite). For the full study, get them from the official SIR site.

- Follow-up results: `results/followup_summary.md`, `results/followup.jsonl` (220 runs)

## Follow-up experiments (seeds 11-20, plan fixed before running)
1. Equal inputs with mutant runs not charged: 20,000 (tcas) or 10,000 (replace) inputs.
2. Gating: mutants run only if the original run raised a level or added coverage.
3. k_max 1, 3, 10.
4. beta 0, 0.5, 2 and W 500, 2000, 8000. On replace the three W settings gave the same medians, so W had little chance to act in runs this short.

## Saved-tests experiments
What do the tests each tool *saves* detect, rather than all inputs it generates?
- Planned (seeds 21-30, `results/saved_summary.md`): gated PropFuzz vs coverage, coverage + random tests at equal size, and gated kill-only. **No significant difference.**
- That data also showed an unplanned observation: default PropFuzz's saved tests did much better on tcas. It was therefore tested once more on fresh seeds.
- Confirmation (seeds 31-40, `results/saved_confirm_summary.md`): on tcas, 32.5 faults vs 5.5 (coverage) and 15 (equal size), both p < 0.001. Kill-only also got 32.5. On replace, the gain over equal size was not significant.

## Fixed settings
gamma 0.99, c 0.5, beta 0.5, W 2000 inputs, k_max 10, energy 16, 5 random SIR seed inputs per run, run seeds 1-10. They were set before the results and not tuned.
Budget: 100,000 (tcas) or 50,000 (replace) executions, original plus mutant runs.

## Scoring
Every generated input is checked against all mutants and seeded faults. These checks are not charged to any strategy and no strategy sees them.

## Limits
- Two small programs. Regions are whole functions.
- Level 3 checks the next three probed values, not true data dependence.
- Mutation operators: relational, + - *, && ||, constant +1/-1, removal of !.
- replace uses one fixed starting text, because the mirror's input files were not used.
- A mutant run is a timeout after 10x the original's steps + 1000.
- Excluded faulty versions: tcas v13 and v14 (identical to the original in this mirror), tcas v38 (array-size fault, undefined behaviour), replace v19 (fault is in the input function that the harness replaces).
- The budget counts executions, not time. Probe overhead would make PropFuzz look worse under equal time.

## Rerun
Needs gcc, bash and Python with pycparser and scipy. In `src/`:
`python gen.py tcas; python gen.py replace; python seeds.py; bash build.sh tcas; bash build.sh replace; python run_all.py; python analyse.py; python run_followup.py; python analyse_followup.py; python run_saved.py; python analyse_saved.py; python run_confirm.py; python analyse_confirm.py`
(`run_all.py` skips runs already in `results/raw.jsonl`.)
