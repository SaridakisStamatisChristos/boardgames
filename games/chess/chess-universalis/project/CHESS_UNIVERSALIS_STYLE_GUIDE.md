# Style and notation guide

Version 1.0 · 10 November 2026

## Prose

Write original, connected English exposition. Prefer a concrete positional question before a generalization. Define new vocabulary at first use and keep the beginner's notation burden manageable. Explain why candidates fail, including the opponent's best relevant resource. Avoid numerical ratings or improvement promises without evidence. Treat general strategic advice as conditional. Historical narrative must distinguish contemporary testimony, later interpretation and uncertain attribution.

Use chapter-local numbered headings. Stable chapter IDs govern cross-references; titles can change. State prerequisite chapters explicitly. The first chapter provides a short notation key before its first move sequence, then expands that key later. A FEN beneath a diagram is an optional reconstruction aid for the beginner.

## Chess representation

Use English SAN: K, Q, R, B, N; pawn moves omit a letter. Use letter-O castling, plus for check, hash for mate, and explicit promotion such as `c8=R`. All displayed playable lines belong in `validation/examples.json` or a registered PGN. Illegal proposals are described as proposals or coordinate transformations and recorded separately as negative checks; never insert them into a legal PGN variation.

Every diagram has a POS identifier, full six-field FEN, explicit side to move, piece list, orientation, origin and caption. White-at-bottom is the default. Store FEN using traditional target-square semantics (`fen(en_passant='fen')` in the current tooling). Compare conventions before treating omitted en passant targets as contradictory. Full FEN is not a repetition history and structural validity is not full retrograde reachability.

Use `*` at the end of a fragment when no result is being asserted for that fragment. An authentic full-game PGN retains the historical result. Original teaching lines are labeled constructed, even if the move sequence is common. The original commentary must not be confused with the historical player's intention.

## Evidence labels

- Rules-based: exact rule edition and article, with software enumeration where relevant.
- Tablebase-proven: named tablebase, coverage, metric, rule convention and actual probe record.
- Engine-supported: engine identity, binary/version provenance, settings, hardware, limit, output and date.
- Strategic heuristic: qualified principle, with an exception or boundary.
- Historically sourced: provenance for players, score, date, event and interpretation separately.
- Authorial interpretation: teaching model or explanatory hypothesis, clearly distinguished from established evidence.

No numerical engine score is permitted without a saved actual run. No tablebase result is inferred from the mere availability of a small-material FEN. Do not replace complete legal response enumeration with a claim that something looks like mate.

## Exercises and solutions

Prompts identify the position and side to move when relevant, requested output, difficulty and outcome to be demonstrated. Difficulty labels are pedagogical judgments, not measured ratings. Solutions explain the mechanism, a tempting error, and a repair or transfer task. Conceptual exercises need not pretend to be move puzzles. An empty PGN exercise record stores a conceptual task's metadata, not a solved chess variation.

## Counting convention

Only English word tokens inside `PROSE_START` and `PROSE_END` count as substantive prose. Exclude headings, tables, code fences, images, FEN, inline code (including moves), citations, URLs, stable IDs and HTML comments. Count alphabetic words with internal apostrophes or hyphens as one token. The alphabetic regular expression and all exclusions are implemented in `tools/validate_project.py`. This is an exact, reproducible project convention, not a claim that every word processor will return the same value.

Learning-objective metadata, exercise prompts, all answer keys, bibliography, indexes and editorial documentation do not contribute to the 330,000-word target. The project may report their file sizes separately but must never inflate narrative progress with them. Word count does not establish originality or instructional merit.

## Review and accessibility

Read diagrams against their piece lists and FENs; verify the side-to-move caption. SVGs are study diagrams, not accepted final print production. The print/EPUB stage must inspect contrast, font embedding, caption placement and line wrapping. Explain important spatial relationships in prose so instruction does not depend solely on an image or a color.
