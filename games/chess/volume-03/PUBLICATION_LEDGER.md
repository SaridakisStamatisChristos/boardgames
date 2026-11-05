# Volume III — Publication and evidence ledger

Baseline: 2026-11-05. Preserve this baseline and append CI evidence rather than rewriting historical states.

| Deliverable | Baseline state |
|---|---|
| Pinned official CC0 source | Revision identified, 3,865 source records counted |
| Ten-book ECO curriculum | Defined |
| Original teaching monograph | Draft in progress |
| Full legality-parsed named-opening index | Awaiting CI validation |
| Canonical transposition graph | Awaiting CI validation |
| Ten sets of 1,000 route-context exercises | TARGET; not yet an observed count |
| Exercise/solution/card PDFs | Pending completed publisher build |
| Sample engine comparisons | Pending |
| Per-position specialist annotations | Pending expert review |
| Full print and physical duplex proof | Pending |

**A source route-context is not a new unique board, named variation or objectively best line.** Graph-node count, distinct (position,next move) transitions and the number of route exercises must all be reported separately.

Only a passed CI workflow, an inspected artifact and its QA manifest may upgrade a baseline status. No unverified evidence, engine advantage, exact position count or finished scholarly edition should be invented.


## Verified computational edition — 2026-11-05

This is an **append-only production milestone**; the baseline is retained for historical comparison.

- **Successful complete build:** https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42069394380 . The source of opening names is Lichess CC0, pinned to Git SHA 3fd6ce992679e4d991a6bb4dade71f2b826c568a with each TSV file's SHA-256 in the CI manifest.
- **3,865** complete named-opening source records legally replayed; **37,700** source route moments possible before selection.
- **10,000 verified route-moment exercise IDs**, exactly 1,000 per book. These correspond to **3,690 distinct selected canonical board positions and 5,574 distinct selected graph edges**. Therefore 10,000 cannot be represented as a count of different FENs or best moves.
- **Entire source graph:** 7,983 canonical position nodes, 8,192 distinct directed next-move edges, 590 nodes reached by different move-order histories, 1,284 nodes with multiple documented next moves.
- **Engine sample:** Stockfish finite-depth 12, MultiPV 2, 100 sampled moves across the books, **42 source/engine first-move agreements and 58 disagreements**, all differences recorded in the archived manifest. This says nothing categorical about soundness of the 10,000 route moments or which move humans should prefer.
- **Distribution verified:** complete catalogue, graph nodes/edges, 10 JSONL route archives, 10 PGN exercise collections, 10 problem PDFs, 10 solution PDFs, 10 duplex card PDFs and original editorial/source text. ZIP integrity test passed. All 10,000 IDs unique; all 30 PDFs opened successfully. Sampled PDF first/middle/last pages and printed-card front/back renders inspected.
- **Archived on main:** [Volume III files](../editions/volume-03/README.md), exercise ZIP SHA-256 2afd4a937d6290ed9aeb95ac29514d368a540157c8a95fede55c5f153b083074.
- **Independent monograph build:** https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42070481219, committed **16-page draft theory-and-guide PDF and complete Markdown**; PDF SHA-256 b660696e85bb3e02797bee214e2000596130b946b44b6c5d6cef79138dbb1dad.
- **Publication status:** computational edition complete; 0/10,000 source-route exercises have individually human-reviewed strategic annotations. Engine optimality, comprehensive source-by-source chess editorial review, comprehensive physical duplex print proof and final publisher licence remain outstanding. This is NOT a publication-approved academic edition.

The [release-gate issue](https://github.com/SaridakisStamatisChristos/boardgames/issues/3) distinguishes complete computational construction from specialist editorial work.
