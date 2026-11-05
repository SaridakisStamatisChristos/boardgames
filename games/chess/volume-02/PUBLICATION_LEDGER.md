# Volume II evidence ledger

**Baseline (2026-11-05)**

| Deliverable | Current state |
|---|---|
| Volume II's ten-book architecture | Specified |
| Independent original endgame pedagogy | Drafted |
| Deterministic original FEN generator | In development |
| Exact WDL/DTZ evidence | Awaiting CI audit |
| Book text, answers, cut cards, PDF | Awaiting successful pipeline build |
| Human editorial/physical print review | Outstanding |
| Complete historical/endgame source audit | Outstanding |

This ledger is preserved as the historical baseline. Append production milestones with actual CI run ID, complete counts, engine/tablebase evidence summary, exact artifact checksums and remaining gates. Never replace "awaiting" with fictitious success.


## Audited production milestone — 2026-11-05

The historical baseline above is retained; this is the later verified result:

- **CI production:** https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/42063893767 (passed).
- **Ten books × 1,000 positions:** 10,000 unique legally valid FENs and IDs; the edition contains 10,000 exact local Syzygy WDL classifications and complete first-move legal enumeration.
- **Backend:** 290 local Syzygy tablebase files (3–5 men), zero HTTP requests during production evaluation; tablebase file-hash manifest SHA-256: 606cf99a8ecbe993f916ef5364c256bdedff26b558f1f605e951dc25c5eb2f55. Root WDL and DTZ recorded, DTM not claimed.
- **WDL distribution, Books 01–10, wins/draws for player to move:** 1000/0, 1000/0, 996/4, 1000/0, 768/232, 573/427, 546/454, 304/696, 611/389, 267/733. Overall 7,065 wins and 2,935 draws.
- **Audit:** 10,000 unique FENs and IDs; all 10,000 record keys belong to their WDL-preserving-move lists; all have complete legal-move-count metadata; 10,000 PGN exercise records; all 30 PDFs parse; first/middle/last selected page render and duplex card samples visually inspected.
- **Distribution:** 10 A4 exercise PDFs, 10 answer PDFs, 10 cut-card PDFs, 20 exercise/answer Markdown texts, original pedagogy and source notes, JSONL records, PGNs, and SHA-256 manifests.
- **SHA-256, committed ZIP:** efd8b889e536d60a69f6928dea54e5f19980010c7c9b801d014abfd2df99197f; archive index: [Volume II](../editions/volume-02/README.md).
- **Still incomplete:** 0/10,000 individually human-reviewed causal explanations; no full specialist approval, no completed physical duplex print proof and no final edition license sign-off. Publication status explicitly remains **computational draft**. Source material-family teaching notes and WDL classifications must not be presented as a unique, fully human-analyzed master solution.
- **History:** earlier remote API pipeline failed after HTTP 429; final dataset was verified using local Syzygy files. Preserve failed runs as audit history. Remaining work: [GitHub issue #2](https://github.com/SaridakisStamatisChristos/boardgames/issues/2).
