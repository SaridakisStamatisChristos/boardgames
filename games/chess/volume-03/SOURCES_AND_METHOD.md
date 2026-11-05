# Volume III — Sources, licensing, and computational method

## Authoritative source

Lichess's CC0 chess-openings repository, https://github.com/lichess-org/chess-openings , pinned to commit **3fd6ce992679e4d991a6bb4dade71f2b826c568a** (master at 2026-11-05). The source README states that the collection of opening-name facts is public domain and insofar as copyright applies is released under the CC0 Public Domain Dedication.

The root a.tsv, b.tsv, c.tsv, d.tsv and e.tsv files contain ECO classification, English name, and PGN moves to reach the opening position; the generated dist files add UCI and EPD. Root records confirmed: A=823, B=781, C=1,250, D=644, E=367, total **3,865**. ECO half-ranges respectively: 650, 173, 621, 160, 827, 423, 474, 170, 220, 147.

The source explicitly notes that one opening may have multiple lines because transpositions are common. Therefore do NOT silently infer a unique one-to-one mapping from opening name to board, or from board to one opening name.

## Computational conventions

Use python-chess for legal PGN replay. Each record retains its original ECO, source name, PGN text, derived SAN/UCI sequence, terminal FEN, and source record hash ID. A route-moment exercise is a source record plus a ply and a next recorded move. A board can occur under many route moments and their printed continuations need not agree; they are contextual route answers.

Canonical graph position keys consist of the first four FEN fields from python-chess with en-passant normalized by legal availability. The full FEN (including clocks) is preserved in exercise data. Node equivalence omits move counts but must not ignore rights to castle or legal en passant. A transposition is evidence of board-state identity, not proof that two historical routes were strategically interchangeable before that point.

Each move is strictly legal. All source rows should parse or be reported individually as rejected; a release should fail on data loss unless the exclusion is documented. A generated textbook exercise may describe how a move changes the central pawns, material, development or king safety **only as directly observable facts**. It must not infer a winning advantage, forced variation or historical popularity without independent empirical evidence.

When supplied, Stockfish analysis is finite-depth evidence and records binary hash, version, depth, MultiPV, candidate moves and score from the current player's perspective. Differences from historical named continuations are preserved, not erased.

## Research bibliography — reading list, not verified page citations

Paul van der Sterren, Fundamental Chess Openings (Gambit, 2009).
John Watson, Mastering the Chess Openings, vols. 1–4 (Gambit, 2006–2010).
Nick de Firmian, Modern Chess Openings, 15th ed. (2008).
Richard Réti, Modern Ideas in Chess (1923; edition and translator matter).
Aron Nimzowitsch, My System (1925; edition and translator matter).
Reuben Fine, The Ideas Behind the Chess Openings (1943; editions differ).
The Encyclopaedia of Chess Openings, editions vary; avoid unverified precision.

No proprietary opening books, annotated game scores, or protected prose are redistributed. No historical pinpoint claim is asserted from an uninspected source. The book's original explanations and reproducibility tools are distinct from CC0 facts.

## Distribution gate

Named line legality and CC0 reuse support a computational draft. Publication readiness additionally requires expert review of position-specific interpretations, alternative moves, source attribution, typography, physical card proofing and a clear independent distribution licence.
