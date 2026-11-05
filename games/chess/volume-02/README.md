# Volume II — The Encyclopedia of Chess Endgames

**Chess Codex, Volume II. Scholarly monograph and a reproducible, tablebase-evidence-based exercise atlas.**

**Editorial status:** work in progress. The original teaching manuscript is [THEORY_OF_ENDGAMES.md](editorial/THEORY_OF_ENDGAMES.md). The evidence-oriented production pipeline is [tools/build_endgames.py](tools/build_endgames.py). **No exercise count is claimed until a successful build artifact and its QA manifest are inspected.**

## Book plan

| Book | Subject | Generated source material |
|---|---|---|
| 01 | Queen against a lone king | KQ v K |
| 02 | Rook against a lone king | KR v K |
| 03 | The bishop-and-knight mate | KBN v K |
| 04 | The two-bishop mate | KBB v K |
| 05 | King and single pawn | KP v K |
| 06 | Opposed pawn races and opposition | KP v KP |
| 07 | Rook and pawn against rook | KRP v KR |
| 08 | Bishop and pawn against bishop | KBP v KB |
| 09 | Queen and pawn against queen | KQP v KQ |
| 10 | Practical rook and two-pawn endings | KRPP v KR |

These ten **generated material families** are the opening computational atlas, *not* a claim that the entire conceptual scope of endgame theory fits into them. The research monograph additionally covers Philidor and Lucena methods, fortresses, triangulation, minor-piece imbalances, practical defense, zugzwang, tablebase philosophy, and history. Future curated additions will use independently examined model games and verified composed studies with attribution and rights clearance.

## Certification model

A tablebase probe provides an exact classification for a supported position *under the tablebase's specified rules and 50-move interpretation*, not a machine-written explanation. The endgame generator only accepts a Lichess tablebase response reporting \`category\` **win** or **draw** and a complete legal move list with supported reply categories. For each exported puzzle, all the moves in that tablebase response are cross-checked against python-chess. The selected move is guaranteed to **preserve the exact WDL result** when the child position has the inverted category (win → loss, draw → draw). If multiple moves preserve WDL, the answer key identifies their count; **there is no false claim of uniqueness**.

DTZ values are exposed as **reported metrics** with \`precise_dtz\` separately recorded. A DTZ number is *not* a mate-in-N claim and cannot automatically be substituted for DTM. Some tablebase categories (cursed win, blessed loss, unknown, etc.) are explicitly excluded from the simplified exercise atlas to prevent 50-move-rule confusion. Positions are generated with a halfmove clock of zero; real games may have materially different histories.

Verification levels are independent:
1. Position validity, FEN and legal move set.
2. Supported remote tablebase position: category, move comparisons, WDL-preserving choice.
3. Text and tactical claims reviewed by a human chess editor.
4. Proofed and physically tested print layout.

Only the first two are automatable by the provided pipeline. A tablebase query is insufficient for the last two.

## Publishing and reproduction

All original positions are generated from a documented deterministic seed, not copied from commercial endgame collections or historic studies. Responses are cached as JSON evidence and stored in the distribution, so a reader can independently re-check a position even when the tablebase server is temporarily inaccessible. The output contains:
- Separate \`problems.md\` and \`solutions.md\` for each book.
- \`endgames.jsonl\`, valid FENs and move-level tablebase evidence.
- \`endgames.pgn\`, legal one-move variations anchored by \`SetUp\` and \`FEN\`.
- A4 \`problems.pdf\` and \`solutions.pdf\`, and duplex \`cards.pdf\`.
- A \`qa_manifest.json\` with counts, source backend, excluded categories, source-code version and checksums.
- An original teaching manuscript, independently readable without a chess engine.

For a small build, from the repository root:

\`\`\`bash
python -m pip install -r games/chess/requirements.txt
python -m unittest discover -s games/chess/volume-02/tests -v
python games/chess/volume-02/tools/build_endgames.py --target-per-book 2 --out games/chess/build/endgames-sample
\`\`\`

Production workflow: \`.github/workflows/chess-endgames.yml\`, which writes verified artifacts to \`games/chess/editions/volume-02/\` after successful CI. A real network connection to \`tablebase.lichess.org\` is required to collect new evidence.

## Rights and sourcing

The generator's output positions are algorithmically constructed; a FEN alone is a fact of a board state. Tablebase server responses are used only as compact numerical/result annotations and move data, not copied prose. The official server's open-source code is AGPL and is not incorporated or redistributed. Neither this volume nor its exercise source copies chess annotations, diagrams, or problem sequences from third-party books. See [SOURCES.md](SOURCES.md).

**Do not distribute this as a peer-reviewed critical edition before expert editorial review and print proofing.**
