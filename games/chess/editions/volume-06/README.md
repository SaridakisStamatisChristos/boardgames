# Chess Codex VI — The Mathematics and Algorithms of Chess

**Final volume of the six-volume Chess Codex — tested and archived mathematical research DRAFT.** Completed first full build on November 5, 2026. No claim of a solved chess game, a global state-of-the-art engine, formal proof-assistant certification or peer-reviewed publication.

## Main downloadable files

- [Complete combined original textbook (PDF)](Chess_Codex_Volume_VI_Mathematics_and_Algorithms_Draft.pdf): **44 A4 pages**, searchable text, mathematical arguments, counterexamples, proof and source appendices, measured benchmark report and code inventory.
- [Complete editable original manuscript (Markdown)](Chess_Codex_Volume_VI_Mathematics_and_Algorithms_Draft.md): **16,603 words**, including appendices and sources.
- [Complete ten-book source and code distribution (ZIP)](Chess_Codex_VI_Mathematics_Ten_Books_and_Code_Draft.zip): ten separate 5–6-page PDF books, 10 original Markdown books, six executable Python files (4 algorithms, 1 test suite and 1 benchmark harness), original proof/source notes, a machine-readable bibliography, actual CI benchmark data, complete text, full SHA-256 registry and execution evidence.
- [Actual perft/search benchmark report](BENCHMARK_RESULTS.md) and [machine-readable results](BENCHMARK_RESULTS.json), including machine/compiler versions, seven repetitions with two warmups, median/p95 and caveats.
- [Fourteen-source bibliography](BIBLIOGRAPHY.md), [proof and refutation ledger](PROOFS_AND_LIMITS.md), [QA manifest](QA_MANIFEST.json) and [content checksums](CONTENT_SHA256SUMS.txt).

## Verification evidence

- **Pass:** [Full mathematical publisher and verification workflow](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42090501954), including **15 successful unit tests**, 11 PDF preflight checks, 44-page full-book extraction checks, 38 content-hash validations and checked source/document counts.
- **Pass:** [Earlier independent first reference/benchmark CI](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42088116545).
- **Pass:** downstream downloaded full-workflow ZIP integrity check; every one of its 38 internal SHA-256 manifest entries independently rechecked; representative cover, contents, middle proofs and final pages visually inspected.

The actual hosted release archive's SHA-256 is **01d31f848abdbe2dfee5d0cc09fab43d00e604fa4e360269d5d4af6131116f96** (see [archive checksum](ARCHIVE_SHA256SUMS.txt)). The independently published full PDF's SHA-256 is **d9d0d0f7fc1f3549acdff9615a9620f6279a02561ae798c8ce9e92b0755f1d8b** (see [PDF checksum](MONOGRAPH_SHA256SUMS.txt)).

## Example bounded benchmark observation

For orthodox starting position, depth 3, identical Python 3.12.16 + python-chess 1.11.2 + fixed material evaluator: unpruned negamax visited **9,323** nodes, alpha-beta **581**. Median measured times were **271.39 ms versus 17.96 ms** on AMD EPYC 7763 shared CI, 7 measurements per workload with 2 warmups. This is an **illustration of small finite-depth pruning**, not a result about production chess speed, Elo or global SOTA.

## Explicit outstanding publication gates

The text provides direct elementary mathematical arguments and reproducible tested code, but no automated formal theorem checker accepted these claims. Quiescence, a history-safe production TT, neural evaluation and full chess MCTS are analyzed conceptually, not fabricated as implemented engines. Original research-paper pages have not been independently audited end-to-end, hardware comparison evidence is not independently replicated, and specialist mathematical/chess peer review and complete physical print approval remain open.

See the [Volume VI publication ledger](../../volume-06/PUBLICATION_LEDGER.md) and [open specialist verification issue](https://github.com/SaridakisStamatisChristos/boardgames/issues/6). Other five volumes remain separately categorized and linked from [the complete Chess Codex series](../../README.md).


## One-book collected reading edition

Volume VI is now also available as **one complete 44-page PDF** and one editable Markdown manuscript. See [Volume VI complete collected PDF](../../collected-editions/Chess_Codex_Volume_VI_Collected_Draft.pdf), [combined editable Markdown](../../collected-editions/Chess_Codex_Volume_VI_Collected_Draft.md), and the [six-volume catalogue](../../collected-editions/README.md). This is an unchanged source-preserving consolidation of the archived draft, not a human editorial approval or a final physical print proof.
