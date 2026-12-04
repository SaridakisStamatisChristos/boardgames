# Engine Laboratory 12 — frozen-candidate generalization

## Decision and predecessor
[Lab 11 CI 46262444215](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46262444215), merged at 5650d62710b4b3625ffb07874a45748147023cce, passed all six active jobs, 212 minimax checks, 84 deterministic clock repeats and 60 compatibility checks. Lazy Win defeated static shallow 11–2 with 35 unresolved out of 48 games. This is a finite paired experiment, not evidence that 84.6% of arbitrary games are wins. At 30 ms, the static control stopped at depth six on 794 moves and averaged 18.88 ms versus candidate 25.42 ms. The nominal time target was shared but actual time use differed. Generalization is warranted before default-engine promotion.

## Frozen empirical confirmation
No candidate changes or tuning. Use the exact Lab 11 deadline controller (blob fc6e0f3d9a35b40c048be9a57fd2a8d9f52380a2) for Lazy Win/Shallow, Static/Shallow and Static/All optimization policies. Static/All is a control with all optimizations enabled under the common deadline controller, not a claim that the original Advanced executable has identical timing. Verify Advanced against the independent oracle too.

- Fresh six verification positions (9/23 opening plies, seeds 0x514c1901/02) and twelve competitive openings (7/18/29 plies, seeds 0x514c1a01/02/03). Require both sides to move in the competitive corpus, canonical disjointness against all fixed Lab 01–11 corpora, and independent legal replay.
- Verify every completed pass through depth four against the independent array oracle; check all three policies and the existing Advanced control, and repeat deterministic clock expiry at 0, 256, 4096 ticks. No production modification.
- Use the existing supported depth-eight maximum, 2,000,000 charged-work ceiling, 128-ply game cap, both colors, two opponents, 5/20/60 ms targets, Ubuntu and Windows (Node 22.16.0). Each time/platform cell plays 48 games, giving 288 games overall. Warm up and counterbalance opponent/color order. Replay every move with array rules. Preserve all matches, scores, completed iterations, actual elapsed times, overruns, stop reasons and recurrence. The higher depth ceiling reduces but does not eliminate early termination. Do not ignore ceiling stops or unequal actual usage.
- Within each platform/time/opponent cell report wins/losses/unresolved, net decisive outcome, opening-stage strata, and 4,000 deterministic bootstrap resamples of the twelve paired opening clusters. Signed outcomes (+1/-1/0) are descriptive; unresolved is not an adjudicated draw. Same openings reused across cells are repeated measures, not independent samples. Do not combine 288 games into a naive binomial confidence claim. No multiplicity-adjusted population guarantee.

Decision rule: retain the candidate as experimental unless all correctness gates pass. Seek positive net outcomes against both controls across platforms/time targets, no material adverse strata, and assess ceiling/overrun confounds. Mixed or negative outcomes require preserving both engines and investigating the evidence, not retuning on this confirmation corpus. Even a consistent result supports only the tested regimes; default production promotion requires separate integration and full original regression gates.

## Algorithmic generalization — separate research question

Let a finite cell set C have winning subsets W and a move geometry g with a partial injective source map s from target cells to source cells, plus a set I of targets assigned a mover mark. For a winning subset L, if any target in L is neither mapped nor assigned a mover mark, it is impossible; otherwise require all source cells s(L minus I) to be mover-owned. This is exactly the conjunction for a mover line under the stated copy-and-insert semantics. For a legal move, opponent-line precedence must also be evaluated on the resulting opponent marks. Group equal preimages, and partition C into bounded-size chunks; precompute satisfied partial clauses per chunk, then intersect them and lazily test surviving move candidates. This construction is not limited to 5x5, but its storage grows with chunk alphabet size and clause count. Use multiword masks or BigInt beyond the 25-bit representation. Games with captures, conditional movement, multiple outcomes, or non-copy transformations need a richer compiler contract; no transfer claim for arbitrary games.

Proposed next separate feasibility experiment: parameterized N x N Quixo-like geometry, 3/4/5/6/7, independent array oracle, exhaustive small board census, sparse/dense larger cases, then compare generic 5x5 output with frozen specialized kernel. Do not change the official 5x5 game or declare generalized variants official. This is a mathematical design direction, not implemented or verified by Lab 12.

## Reproduce
```sh
node Quixo-Ultra/lab/generalization-experiment.js verify dist/verify.json
node Quixo-Ultra/lab/generalization-experiment.js 20 dist/generalization-20.json
```
All empirical evidence is archived per platform/time cell. No production changes.
