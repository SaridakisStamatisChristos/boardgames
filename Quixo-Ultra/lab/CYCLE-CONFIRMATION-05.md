# Engine Laboratory 05 — independent cycle confirmation

Lab 04 ([CI 46232190144](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46232190144), merged at 312c1098687d69afd81065b20417ffc833f95937) passed 48 exact-history comparisons, 32 bounded repeats and all 64 game replays. Across two opponents, cycle treatment won 6, lost 4 and left 22 unresolved; shallow control won 0, lost 2 and left 30 unresolved. Pooled repeat fractions fell from 85.37% to 59.78% against Advanced and from 86.24% to 61.85% against Shallow. These are exploratory results, not proof of superior strength.

## Frozen confirmation contract

No engine tuning. Preserve the exact Cycle, Shallow and Advanced implementations. Pin the predecessor files and reuse the verified game and trace replay functions from Lab 04. Generate twelve distinct fresh reachable openings, four each at 8, 16 and 24 plies, seeds 0x514c0901/02/03. Reject D4/color overlap with all fixed Lab 01–04 corpora. Replay every opening with the independent array rules.

Compare shallow control and cycle treatment, both against Advanced and against the frozen Cycle opponent. The latter is a harder test because both sides can avoid repetition. For each of 12 openings, run both colors and both treatments against each opponent (96 games). Identical 6000-node cap, depth cap 6, 128-ply cap; alternate color and treatment order. Preserve actual wins, losses and unresolved outcomes, all move traces and recurrence diagnostics; do not introduce a draw rule.

Primary recurrence contrast: mean **per-game** repeat fraction, paired by opponent/opening/color, averaging both colors within each opening cluster. Secondary contrast: wins minus losses (signed outcome +1/-1, unresolved zero for descriptive calculation only). Report raw outcomes alongside the contrast; unresolved is not an adjudicated draw. Report 4000-resample percentile bootstrap intervals clustered by opening, not individual game. This small, nonrepresentative fixed sample cannot establish population-level playing strength. No speed claim from equal node budgets. Compare recurrence with Lab 04 only with attention to the different aggregation.

Additional exact-score check on real histories: for the first eight openings, take the first cycle-treatment decision that revisits a prior successor at completed depth 1–4, if any; use independent full-window root oracle to verify optimal score and minimum visits among optimal successors. Record missing witnesses; no post-hoc substitutions.

## Reproduce

Node 22.16.0:
```sh
node Quixo-Ultra/lab/cycle-confirmation.js dist/quixo-engine-lab-05.json
```

All inputs, traces, outcomes, witness histories, contrasts and source fingerprints are archived. No production changes, no new game rule, no promotion or strength claim until evidence is reviewed. If recurrence reduction replicates but win/loss contrast does not, preserve the negative result and investigate tactical safety rather than retuning on the confirmation set.
