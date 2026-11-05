# Volume II — sources, verification, rights

## Machine-verifiable chess sources

1. **Lichess Tablebase API**: https://tablebase.lichess.org/standard?fen=... . Official schema: https://github.com/lichess-org/lila-tablebase/blob/main/README.md . Use standard chess (not Atomic/Antichess). Root field \`category\`, \`dtz\`, \`precise_dtz\`, \`dtm\` and per-move \`uci\`, \`san\`, \`category\` are captured. Meanings include **win**, **draw**, **loss**, **cursed-win**, **blessed-loss**, and others. This generator accepts only \`win\` and \`draw\` at the root with usable child categories. An HTTP success is not sufficient: position FEN, move list, local legality and category consistency must all pass.

2. **python-chess**: https://python-chess.readthedocs.io/en/stable/ — licensed software for FEN construction and validity checks, legal move generation, SAN/PGN. Its Syzygy integration supports separate WDL and DTZ probing when local tablebase files are available. We do not silently bundle Syzygy files.

3. **Syzygy**: Ronald de Man's endgame tablebase format and probe approach. The generator queries the Lichess service rather than redistributing database files, and documents service responses and the status of exactness under the 50-move rule.

4. **FIDE Laws of Chess**: applicable rules for king safety, stalemate, legal moves, repetition, 50-/75-move rules and special moves. Rules current for the release edition must be separately identified and checked before claiming legal-history completeness.

## Bibliographic background

- Mark Dvoretsky, *Dvoretsky's Endgame Manual*, 4th ed. (Russell Enterprises, 2014), ISBN 978-1-941270-04-2. Edition identified from its publisher's front matter. The present manuscript does not reproduce its content.
- Karsten Müller and Frank Lamprecht, *Fundamental Chess Endings* (Gambit, 2001), ISBN 978-1-901983-53-1.
- Jesús de la Villa, *100 Endgames You Must Know* (original editions; precise edition should be verified when making an edition-specific historical claim).
- Yuri Averbakh, *Comprehensive Chess Endings* (multi-volume; translation/edition to be established before citation).
- John Nunn, *Secrets of Pawnless Endings* (edition-specific notes to be verified).
- Reuben Fine, *Basic Chess Endings* (original 1941; later revisions have different editors and material).

These are a **reading bibliography**, not an unsupported claim of pinpoint alignment or an authorization to reprint passages. The text and generated examples are newly written and assembled. Famous named positions ("Lucena", "Philidor", "Réti", etc.) will only be presented as historically attributed when independent source research supports the claim.

## Exactness boundaries

Chess rules incorporate rights and clocks in addition to piece locations. In most generated positions the halfmove clock is initialized at zero, castling rights are absent, and there is no en-passant square. Lichess tablebase numerical categories, including cursed wins/blessed losses, can be affected by 50-move-rule issues. Excluding ambiguous categories does not imply that all practical positions have been analyzed to exhaustion. A "winning" tablebase result cannot be simplistically interpreted as "mate in <DTZ> moves": DTZ measures distance to a pawn move/capture or mate with respect to zeroing, often in plies; DTM is distinct.

The original teaching text makes independent strategic interpretations. The automatically generated answer-book remarks distinguish *mathematical result* (supported by the probe) from *pedagogical causal narrative* (still pending specialist assessment).

## Reproducibility

Archive exact query FEN, endpoint, response fields, UTC time, material signature, generator seed, code commit, SHA-256 output manifest. A server result should be treated as third-party evidence until re-probed or cross-validated from local Syzygy files. Report HTTP errors, 429 responses, incomplete move lists and all discarded candidates rather than silently deleting failures from the audit.
