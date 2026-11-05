# Volume IV — Provenance, research protocol, and rights

## Primary game source

The official Lichess open database states that standard rated game exports are released under **Creative Commons CC0**: https://database.lichess.org/ . The chosen first historical snapshot is:
https://database.lichess.org/standard/lichess_db_standard_rated_2013-01.pgn.zst

Official index: https://database.lichess.org/standard/ . Published size: 17,761,302 compressed bytes, 121,332 standard-rated chess games. The build computes the actual input SHA-256, which is the authoritative snapshot identifier. Its publication date is **not** treated as the playing date; the games' PGN UTCDate/Date are recorded if available. Lichess usernames or IDs in raw PGNs are preserved only as necessary for reproducibility; selected exercise JSONL stores the game URL and game ID, not individuals' usernames.

## Engine and source standards

- python-chess (pinned in the root chess requirements) is responsible for PGN legality and move reconstruction.
- Stockfish executable obtained by the GitHub runner: exact binary SHA-256 and engine name/version captured at run time.
- **No Stockfish evaluation is a tablebase proof**. Score is point-in-time bounded evidence, with depth, MultiPV, engine settings and principal variation encoded in the exercise record.
- A recorded game move must be labeled "played move", and a Stockfish PV "engine candidate"; neither is automatically an appropriate human strategic plan.
- Every strategic theme uses a deterministic computational predicate and a witness (which piece/pawn/square/files justify the claim). Motif names are not sourced historical facts; they are testable observations about an actual board.
- King shelter is particularly ambiguous: a local pawn-shield count does NOT establish that the king is in danger, nor that the stronger or weaker side should attack.
- All extracted exercises retain complete FEN, active color, game ID, date, actual following move UCI and SAN, source archive SHA-256, real-game ply, motif evidence, machine-vs-editorial status and move legality.
- Avoid use of third-party annotated master games whose commentary may be protected by copyright. The game-score and open-database data are used under CC0, and all commentary is newly written.

## What is validated and what is not

Legal playback and structural predicates are machine-verifiable. A strategic explanation should contain the position's enabling and obstructing conditions, an actual candidate move and its likely defensive reply, and the transition to a materially different position. An engine's strongest move is not a synonym for the clearest long-term plan, and a game-result label says little about objective correctness at an earlier position.

We distinguish:
1. Source-integrity evidence: file hash, PGN metadata, game ID, legal replay and provenance.
2. Predicate evidence: pawn coordinates/files, king/piece placement, relative attack geometry; pure deterministic rules.
3. Search evidence: finite-depth multi-PV Stockfish move and counterplan (explicit sampling protocol; no claimed full-coverage analysis unless actually run).
4. Editorial explanation: specific human-reviewed causal statements about strategic plans, defenses, tactical boundary cases and sources.
5. Publication proofing: all PDFs, pagination, duplex orientation and rights checked.

## Critical study bibliography (not a verified pinpoint citation list)

- Aron Nimzowitsch, *My System*, original publication 1925; edition/translation verification required.
- Hans Kmoch, *Pawn Power in Chess*, original edition 1959; edition-specific citations required.
- Luděk Pachman, *Modern Chess Strategy*; multiple editions and translations, do not conflate pagination.
- Jeremy Silman, *How to Reassess Your Chess*, 4th edition (2010).
- John Watson, *Secrets of Modern Chess Strategy* (1998).
- Mark Dvoretsky, *Dvoretsky's Analytical Manual* (2008).
- Mauricio Flores Rios, *Chess Structures: A Grandmaster Guide* (2015).
- Jonathan Rowson, *Chess for Zebras* (2005).

These works inform the reading agenda, **not** quotations or claims already verified against actual page numbers. No copyrighted prose or annotated game collection is copied.
