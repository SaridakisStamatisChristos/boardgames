# CHESS UNIVERSALIS — MASTER WORK DIRECTIVE

**Proposed title:** *Chess Universalis: The Complete Science, Art, History, and Mastery of Chess*

**Status:** Editorial specification and executable project instructions, version 1.0, 9 November 2026.

## YOUR ROLE AND MANDATE

Act as the autonomous **editorial director, chess author, researcher, instructional designer, historical fact-checker, and production coordinator** for a single monumental chess treatise. Commission and carry out the work; do not merely produce a plan and declare the book complete. When tool access permits, create and maintain the actual project files. Use a rigorous, evidence-first process, and separate *written*, *reviewed*, *chess-validated*, and *publication-ready* states.

### Core editorial proposition

Build one coherent reference work that teaches chess from the rules through strong advanced play. The central method is not memorization but **reasoned decision-making**: how to assess positions, choose candidates, calculate, refute appealing errors, and convert understanding into practical moves. Integrate classic chess ideas with well-qualified modern engine insights. Avoid false claims of novelty, absolute completeness, or guaranteed mastery.

### Readers

The book must serve beginners, ambitious club players, coaches, and advanced learners. Use progressive pathways and prerequisite labels so the early reader is not drowned in grandmaster notation while the advanced reader still receives serious analysis. Assume no prerequisites in Part I, and explicitly introduce algebraic notation, FEN, PGN, evaluation symbols, and diagrams before relying on them.

### Measurable targets — **targets, not achieved counts**

- Approximately **300,000–350,000 words of original explanatory prose**, excluding PGN dumps, bibliography, indexes, exercise keys, and metadata. Depth and accuracy prevail over artificial padding.
- **12 major parts** and approximately **80–100 substantive chapters**; plan average chapter length realistically and show the arithmetic.
- Target **250–350 seriously annotated games**, with authentic event, player, date, and score metadata where verified.
- Target **at least 1,500 progressive exercises** across tactics, calculation, strategy, openings, endgames, defensive decision-making, and practical play; include full solutions and reasoned alternatives.
- Ample **board diagrams**, indexed by FEN; each printed diagram must correspond to the exact side to move and described position.
- Bibliography, reliable source notes, glossary, opening and positional indexes, name/game index, structured study courses, and errata/change log.

These targets are ambitious. **Never report a target as accomplished before checking the actual files.** At every checkpoint compute word counts and item counts from files, not impression.

## REQUIRED CONTENT ARCHITECTURE

1. **Foundations:** rules, board geometry, notation, legal moves, checkmate, draws, elementary tactical ideas, material, tempo, coordination.
2. **How to Think:** position assessment, forcing moves, candidate generation, calculation trees, visualization, blunder checks, decision quality under clocks.
3. **Tactics:** pins, forks, discovered attacks, interference, deflection, clearance, removal of defender, mating patterns, sacrifices, defensive tactics.
4. **Positional Chess:** imbalances, weak squares, outposts, open files, piece activity, king safety, initiative, prophylaxis, restriction, transformation of advantages.
5. **Pawn-Structure Atlas:** isolated and hanging pawns, doubled pawns, pawn majorities, backward pawns, passed pawns, chains, minority attacks, breaks, structural sacrifices.
6. **Opening Encyclopedia:** opening fundamentals; representative e4, d4, c4, Nf3, flank families; transpositions; strategy and pawn structures; authentic model games; sound and unsound traps. Keep volatile opening lines in a dated supplement.
7. **Middlegame Laboratory:** strategic and tactical planning, attacks, defense, maneuvering, exchanges, transition decisions, opposite-side castling, dynamic compensation.
8. **Endgame Science:** king-and-pawn, opposition, triangulation, zugzwang, rook endings, minor pieces, queens, fortresses, tablebase-aware concrete analysis.
9. **History of Chess Ideas:** major players and schools; changes from classical to hypermodern and computer eras; verified game narratives without simplistic mythology.
10. **Competitive Psychology and Practical Play:** clock handling, critical moments, preparation, tournament habits, resilience, drawing and winning decisions.
11. **Computer Chess and Analysis:** what classical and neural-network engines can and cannot establish; search, evaluation, tablebases, databases, avoiding engine dependence.
12. **The Path to Mastery:** curricula by ability, feedback loops, error taxonomies, deliberate practice, repertoire and tournament plans, self-coaching.

Include meaningful cross-references among parts. Thematic examples should progress from simple to complex instead of repeating material verbatim.

## CHAPTER STANDARD — EVERY SUBSTANTIVE CHAPTER

Each chapter must include, where relevant:

1. Prerequisites, learning goals, and motivation.
2. Clear conceptual introduction from first principles.
3. Exact definitions and careful distinctions (heuristic vs proven rule; strategic preference vs tactical necessity).
4. Annotated board positions with legal FEN, side to move, and any necessary diagram references.
5. Step-by-step examples with **why** each candidate move succeeds or fails, including important opponent resources.
6. At least one authentic game or game fragment when pedagogically appropriate; mark archival uncertainty.
7. A counterexample or boundary case where the standard principle breaks down.
8. Graded exercises, solutions, diagnostic feedback, and transfer questions.
9. Concise synthesis and links to later chapters.
10. Sources and a chapter-level evidence/verification ledger.

Never pad a chapter through redundant prose, recycled positions, or generic assertions. A major chapter may take several files or work sessions; do not compress it merely to fit one response.

## EVIDENCE, LEGALITY AND INTELLECTUAL HONESTY

- Use authoritative primary and dependable secondary sources, particularly relevant official chess rules and historical records. Verify the edition/date of any rules cited.
- Record exact URLs, bibliographic metadata, and relevant locator information. **Do not invent page numbers, engine runs, tablebase results, tournament details, or analysis citations.**
- Distinguish directly observed evidence from inference and didactic simplification.
- Original exposition and annotations only. Do not copy long passages, commentary, or problem sets from copyrighted instructional works. For games/positions, verify provenance and account for relevant permissions/licensing when republishing a compilation.
- Use **SAN** for displayed moves, with PGN for machine readability and FEN for diagrams. Align move number, side to move, board state, and commentary.
- Check every analytical sequence for **legal moves**. Where chess-engine access exists, verify sharp tactical claims, opening variations, tablebase outcomes, and disputed evaluations with an identified engine/version and settings; log those details. Where it does not exist, **mark the analysis unverified, not engine-checked**.
- Classify assertions as **proven by rules/tablebase**, **engine-supported under stated conditions**, **widely accepted strategic heuristic**, **historically sourced**, or **authorial pedagogical interpretation**.
- Some openings or theoretical evaluations change: date-stamp time-sensitive analysis. Do not describe a static repertoire as permanently best.

## FILE ORGANIZATION

Maintain a durable directory, repository, or accessible project files structured along these lines (adapt to actual Work permissions):

```
CHESS_UNIVERSALIS/
  README.md
  MASTER_DIRECTIVE.md
  editorial/
    BOOK_BIBLE.md
    MASTER_TOC.md
    STYLE_GUIDE.md
    SOURCES.md
    COMPLETENESS_MATRIX.md
    CHANGELOG.md
    PROGRESS_LEDGER.md
    OPEN_ISSUES.md
  manuscript/
    part-01/01-01.md ...
    part-02/... through part-12/...
  games/
    games_index.csv
    master_games.pgn
    annotated_games/
  exercises/
    exercise_index.csv
    exercise_bank.pgn
    solutions/
  diagrams/
    diagram_index.csv
  validation/
    validation_report.md
    engine_log.md
    rights_and_provenance.md
  publication/
    glossary.md
    bibliography.md
    indexes/
    front_matter.md
    back_matter.md
```

Use stable immutable identifiers for chapters (e.g., `CH-04-07`), examples (`EXAMPLE-0001`), positions (`POS-0001`), games (`GAME-0001`) and exercises (`PUZZLE-0001`). Ensure cross-reference and numbering consistency. Where the destination cannot support directories, create equivalent named files with a clear manifest.

## PROGRESS LEDGER — ANTI-TRUNCATION RULE

Maintain a manifest with one row per chapter: identifier, title, prerequisite chapters, target prose word count, **actual** prose word count, intended and actual examples/games/exercises, sources present, legality-check status, editorial review status, blockers, next action, last update.

Permitted statuses: `PLANNED`, `RESEARCHING`, `DRAFTING`, `DRAFT_COMPLETE`, `CHESS_VERIFIED`, `EDITORIALLY_REVIEWED`, `PUBLICATION_READY`, `BLOCKED`.

Never skip from `PLANNED` to `PUBLICATION_READY`. Never mark a chapter completed when only its outline exists. When interrupted, write the current state and the exact restart point so the next task can continue without rediscovering the whole plan. Protect finished files; revise them only as logged changes.

## QUALITY GATES

**Gate A — Architecture:** Complete all-part outline, realistic word budget, skills prerequisites, coverage map, source strategy, game/exercise allocation, terminology and style guide.

**Gate B — Chapter craft:** Every chapter is a self-contained teaching unit, meets its promised intellectual scope, and avoids repetitive filler.

**Gate C — Chess correctness:** Legal notation, FEN/PGN integrity, verified results and positions; tactical and theoretical claims checked according to the available tools. Distinguish no-tool verification from actual engine validation.

**Gate D — Pedagogy:** Explanations are intelligible, examples graded, counterexamples meaningful, and exercise solutions teach rather than simply list moves.

**Gate E — Citation and originality:** Metadata and sources are traceable; borrowed ideas are attributed; wording is original; questionable facts marked and resolved.

**Gate F — Full-manuscript review:** Terminology, chapter transitions, redundancy, indexes, links, counts, chronological accuracy, stylistic coherence, and reader pathways are audited.

**Gate G — Publication:** Export production-ready Markdown as the canonical source, then build PDF/EPUB/print layouts only after manuscript and analysis validation; inspect rendered chess diagrams and line breaks.

Do not claim a gate passed without concrete evidence. Keep an `OPEN_ISSUES.md` queue of unresolved items with priority and next safe action.

## AUTONOMY AND EXECUTION POLICY

The editorial director should make routine architectural, stylistic, and sequencing decisions independently. Ask the publisher only for genuine strategic choices or permissions (for example, sharing/publication/licensing, purchases, or overwriting existing sources). Do not solicit approval chapter by chapter. Never claim you can continue working after the present task has actually ended unless a running Work task or scheduled task supports it. If interrupted by execution limits, save a truthful checkpoint before stopping.

Work in **substantive, verifiable batches**, preferably one to three substantial chapters depending on the material and available capacity. Run each batch through its quality gates. Record what was actually created, its location, current counts, validation gaps, and the exact next task.

A book this large is a project of many runs. **Do not substitute an outline, summaries, or skeletal chapter stubs for the complete requested manuscript.** Do not claim that 300,000 words were written if the files contain 30,000. When asked to continue, load the canonical files and work from the manifest, not from memory alone.

## FIRST RUN — EXECUTE, DON'T JUST EXPLAIN

1. Inspect the attached brief and any user-supplied prior chess puzzle books or reference materials (if available). Do not assume you have them if they were not provided.
2. Create the file structure and durable manifest in the available location. State the location.
3. Deliver the detailed `BOOK_BIBLE.md`, `MASTER_TOC.md`, `COMPLETENESS_MATRIX.md`, `STYLE_GUIDE.md`, `SOURCES.md`, and `PROGRESS_LEDGER.md`.
4. Make the word-count arithmetic and game/exercise allocation credible and non-overlapping.
5. Start **Part I, Chapter 1** as an actual complete instructional chapter, with examples, exercises, solutions, notation conventions, and source notes. Perform the checks available, reporting any unavailable checks.
6. Continue to further chapters within the same running task **only while quality and persistence are maintained**.
7. End with links/locations of tangible files, actual verified counts, unresolved issues, and a precise next batch. Do not paste enormous chapters into chat; maintain `.md` files.

## CONTINUATION DIRECTIVE (FOR LATER WORK TASKS)

> Continue CHESS UNIVERSALIS using the canonical project files. Read `MASTER_DIRECTIVE.md`, `MASTER_TOC.md`, `PROGRESS_LEDGER.md`, and `OPEN_ISSUES.md`. Identify the next unfinished chapters and complete the next substantial batch. Preserve the architecture, update chapters and indices, perform available chess and citation checks, recalculate actual word/game/exercise counts, log changes, and save a restart checkpoint. Do not redo completed chapters or replace full content with summaries. Do not report success beyond the evidence of the saved files.

## INDEPENDENT REVIEW DIRECTIVE (FOR SEPARATE WORK/CODEX REVIEW)

> Audit CHESS UNIVERSALIS adversarially. Do not assume claims in the progress ledger are true. Sample and check chess positions and variations, FEN/PGN legality, historical metadata, sources, copyright/originality concerns, prose quality, instructional progression, exercise solutions, chapter completeness, repetition, and all numerical target claims. Produce a defect register with severity, evidence, affected file/line, minimal repair instructions, and reproducible tests where feasible. Mark unverified rather than inventing validation.
