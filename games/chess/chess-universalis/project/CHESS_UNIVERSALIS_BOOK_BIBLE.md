# CHESS UNIVERSALIS — Book bible

Version 1.0 · 10 November 2026 · Run 001

## Editorial proposition

*Chess Universalis: The Complete Science, Art, History, and Mastery of Chess* is a coherent instructional treatise and reference for beginners, improving club players, coaches, and advanced learners. Its organizing activity is reasoned decision-making: reconstruct the position, identify obligations, form candidates, calculate opposing resources, evaluate consequences, and learn from errors. The subtitle is an editorial aspiration, not a guarantee of encyclopedic exhaustiveness or playing strength.

The uploaded directive is retained verbatim as `MASTER_DIRECTIVE.md`. It governs scope and quality. This bible resolves routine implementation choices without replacing the directive. The separate chess-opening manuscript mentioned in prior conversations is not an input to this run: no such manuscript was supplied, imported, or overwritten.

## Scale and allocation

The canonical plan has 12 parts, seven chapters per part, and 84 chapters. Their prose allocations total 330,000 words, within the 300,000–350,000 target. Seven parts have 28,000 words; two have 32,000; two have 22,000; one has 26,000. Thus `7 × 28,000 + 2 × 32,000 + 2 × 22,000 + 26,000 = 330,000`. The average is approximately 3,929 prose words per chapter. Individual targets range from 3,000 to 6,000. A longer chapter is justified by its teaching task, not a need to satisfy an average mechanically.

The plan assigns 300 unique primary game slots and 1,560 unique exercise slots. Each slot belongs to one chapter. Reusing an existing game as a cross-reference does not consume another slot or increase the unique count. A legal historical score is not automatically a seriously annotated game. Track records acquired, teaching fragments annotated, and full serious annotations completed separately. Run 001's GAME-0001 has a complete score and an annotated opening fragment; full-game annotation is unfinished.

The example allocation is independent of the game allocation: a worked constructed position may be an example without being a historical game. Reusing an example in a question does not create a second example. Each exercise is one identifiable instructional task; subquestions remain inside its one ID. No future exercises are counted as present merely because they have a budget.

## Reader pathways and prerequisite logic

The default editorial sequence runs from Part I to XII. Prerequisites in the master TOC define this full reading route, with no forward dependency. The final course chapters will provide shorter routes for particular readers; those are navigation aids rather than requirements to read an advanced methods chapter before beginning chess.

A new player begins with I, then II, selected elementary III and VIII, and the foundation course. A club player uses the Part XII diagnostic to choose weaknesses, returning to prerequisite chapters when a task exposes a gap. An advanced reader may use VII, VIII and XI as laboratories but should still consult the notation and evidence conventions. Coaches use the objectives and exercise diagnostics to identify what a learner can demonstrate, rather than assigning chapters solely by estimated rating.

Each chapter labels its prerequisites and learning outcomes before its narrative. Readers first receive an accessible statement of a relationship, then exact definitions, worked analysis, counterexamples, exercises and transfer questions. Difficulty increases within a chapter and across related chapters. Advanced details should answer a real question; they should not interrupt a beginner's first encounter with an unexplained notation system.

## Teaching units and boundaries

Part I establishes rules, vocabulary, geometric relationships and complete-game orientation. It introduces ideas that later parts deepen, but does not preempt those parts with miniature encyclopedias. CH-01-01 gives a usable first account of all legal mechanisms; CH-01-02 develops mate and escape proofs; CH-01-03 formalizes notation and reconstruction. These chapters should extend each other rather than repeat the same rules in full.

Part II supplies a decision process used throughout the book. Part III studies tactical mechanisms; IV studies persistent positional relationships; V organizes recurring pawn structures. Part VI connects opening families to those structures and middle-game plans. Part VII combines them in decision-rich complete-game laboratories. Part VIII distinguishes practical endgame technique from exact theoretical outcomes. Part IX supplies historical context without treating champions as sole inventors. Part X studies practical constraints; XI explains computational evidence; XII creates adaptable study routes.

The opening encyclopedia is a family-based instructional reference. Critical, volatile branches belong in `publication/OPENING_SUPPLEMENT.md`, where date, source, engine conditions and superseded versions can be recorded. Stable structural instruction stays in the chapter. An opening name, transposition, frequency statistic and objective evaluation are different claims and receive different evidence.

## Chapter acceptance contract

A draft is complete when it meets its commissioned scope with substantive original explanation, objectives, examples, a meaningful exception, appropriately graded exercises, explanatory solutions, cross-links and evidence notes. The prose target is an allocation rather than proof of quality. A shortfall triggers a scope review, not automatic padding; exceeding a target triggers a redundancy review.

Chess verification requires a registry of every diagram and analytical sequence, legal SAN reconstruction, full-state FEN consistency, terminal outcome checks, and justified tactical claims. Rules-only facts can be checked by exhaustive legal enumeration without an engine. Nonterminal claims about advantage or a forced result usually require additional calculation, an identified engine run, or tablebase evidence. When the appropriate evidence is missing, narrow the statement or mark it unverified.

Editorial review assesses clarity, progression, repetition, opponent resources, source attribution and consistency. An authorial self-review is recorded as such. It does not become independent review by changing its label. Publication readiness additionally requires whole-book continuity, index checks, source/rights review, diagram rendering and export inspection.

## Canonical artifacts and identifiers

`editorial/chapter_manifest.json` defines the 84 chapter commissions. `editorial/progress.csv` is the detailed live state table; `PROGRESS_LEDGER.md` is its human-readable view. Individual chapter files are the canonical manuscript. A ZIP is a dated transport snapshot, never a substitute for editing the source files inside it.

Stable identifiers use `CH-pp-cc`, `POS-nnnn`, `EXAMPLE-nnnn`, `GAME-nnnn`, `PUZZLE-nnnn`, and `SRC-nnnn`. Numbers are never recycled. If an item is withdrawn, retain its identifier with a withdrawal reason. Retitle a chapter without changing its identity. Adding major chapters requires an architecture version and a revised budget; do not silently renumber existing chapters.

All dates in editorial records use the Athens client date. Counts are recalculated from files with the documented counting algorithm. Registry references connect narrative, diagrams, games, exercises and evidence. Empty registries can exist to establish schemas; empty future chapter files do not exist, because an absent draft must not resemble a manuscript deliverable.

## Change and continuation policy

Each run loads the directive, table of contents, progress ledger, open issues and latest checkpoint. Preserve completed text; record substantive revisions in the changelog with the reason and affected IDs. Revalidate changed analysis and any dependent diagrams or exercise answers. Do not overwrite the source directive or another book's manuscript as a routine revision.

The checkpoint states what is present, the next safe action, exact unfinished sections, blockers and counts. There is no claim of autonomous work after a run ends. At the end of Run 001, the intended next production unit is CH-01-02, after resolving any critical defects found in CH-01-01. The remaining 83 chapters are commissions, not concealed drafts.
