# Katamino Pocket — Independent Puzzle Archive

This folder preserves the Katamino material previously produced in ChatGPT: an independent **500-challenge starter edition** and a **3,000-challenge full edition**, each with a matching solutions booklet.

The project is **unofficial** and is not affiliated with Gigamic. Pentominoes are labeled using conventional F/I/L/N/P/T/U/V/W/X/Y/Z names. Puzzle counts refer to generated challenge records, not all mathematically possible board placements.

## Original files recovered

| File | Pages | Bytes | SHA-256 |
|---|---:|---:|---|
| [`Katamino_Starter_500_Challenges.pdf`](original-pdfs/Katamino_Starter_500_Challenges.pdf) | 50 | 258504 | `5950ba06a96e814c8318e6bb6f1e70bda6bce28b45a46e77fc797b327b7fcb34` |
| [`Katamino_Starter_500_Solutions.pdf`](original-pdfs/Katamino_Starter_500_Solutions.pdf) | 50 | 428854 | `712004cf2502d516e0ffc2125b6353f9346ebc35322df4179bedfd034ae26954` |
| [`Katamino_All_3000_Challenges.pdf`](original-pdfs/Katamino_All_3000_Challenges.pdf) | 257 | 1448985 | `df482cde585e73bb9b4f922f975695ab9664edf5ab4fd47790189c3be3ee6ced` |
| [`Katamino_All_3000_Solutions.pdf`](original-pdfs/Katamino_All_3000_Solutions.pdf) | 257 | 2217710 | `23af6dd277111290434a0cadfa667776e1c9ee87be3208abc72a2be3177dc972` |

**Storage status: COMPLETE (2026-11-05).** All four original PDF files are preserved byte-for-byte in [original-pdfs/](original-pdfs/). The GitHub API readback confirms exact Git blob SHA-1 hashes matching the locally recovered files, alongside the SHA-256 checksums recorded below. The text exports are optional search/index aids, not substitutes for the full illustrated originals.

## Book contents

The complete set has **3,000 puzzle IDs**: **746 free puzzles** (a specific choice of pieces for a 5-row board) and **2,254 guided variants** that also fix one piece in place. The books include one illustrated witness tiling per challenge; multiple solutions can exist.

The publisher-independent project reports the following enumeration of piece selections with at least one tiling:

| Pieces (PENTA) | Solvable selections | All selections |
|---:|---:|---:|
| 3 | 7 | 220 |
| 4 | 26 | 495 |
| 5 | 45 | 792 |
| 6 | 106 | 924 |
| 7 | 182 | 792 |
| 8 | 187 | 495 |
| 9 | 127 | 220 |
| 10 | 53 | 66 |
| 11 | 12 | 12 |
| 12 | 1 | 1 |
| **Total** | **746** | **4,017** |

These results are reported by the recovered book. The source project's original enumeration code has not yet been recovered, so the census has **not** been independently rerun as part of this GitHub preservation pass.

## Rules modeled

- 12 standard pentomino shapes, one copy of each.
- A **5 × N** rectangular board with an adjustable divider, where N is the piece count from 3 through 12.
- Use precisely the listed pieces, without holes or overlap; rotations/reflections are allowed.
- The straight `I` piece stays parallel to the divider, as stated in the recovered books.
- Guided challenges require the displayed clue piece to remain fixed.

## Archive structure

- [`original-pdfs/`](original-pdfs/) — **all four byte-exact original illustrated PDF books**.
- `README.md` — project and scientific provenance.
- `data/...` — page-ordered plaintext preservation of the recovered books (text only, not original PDFs).
- `source/` — local tools for verifying PDF checksums and extracting machine-readable puzzle records when the original PDFs are available.

## Integrity

Printed IDs in the four originals were checked directly: 500 IDs in each starter PDF, 3,000 IDs in each complete PDF; complete edition includes 746 `B` IDs and 2,254 `A` IDs.

**All four binary originals are now present in GitHub** and independently verified by Git object hashes. The recovered local copies are secondary backups.

## Recovered page-ordered text exports in GitHub

All four books have page-ordered UTF-8 text snapshots in GitHub, checked for distinct puzzle IDs and complete page ranges. These text files preserve textual labels, piece selections and the text extraction of printed solutions; they do **not** preserve the original PDF artwork exactly.

- [Starter 500 — Challenges (50 pages)](data/Katamino_Starter_500_Challenges.extracted.txt)
- [Starter 500 — Solutions (50 pages)](data/Katamino_Starter_500_Solutions.extracted.txt)
- [Full 3,000 — Challenge text, parts 01–07](data/complete-3000/)
- [Full 3,000 — Solution text, parts 01–08](data/complete-3000/)
- [Audit program for the four original PDF files](source/audit_recovered_pdfs.py)

**Checks on the committed text export:** starter challenge and solution records each contain exactly 500 unique IDs; extended challenge and solution records each contain exactly 3,000 unique IDs. All 50 or 257 original page numbers are covered, with no overlaps within either edition's export. The starter records are a subset of the extended edition.

To audit original PDF bytes when you have downloaded them to one folder:

```bash
python -m pip install pymupdf
python games/katamino/source/audit_recovered_pdfs.py /path/to/extracted/pdfs
```

## Binary upload verification

The four GitHub blobs were read back after publication: 500-challenge booklet `73ebe0e08c88670cbdc044b7f986b5e262ca5250`, 500-solution booklet `663f0b450fbfcdbcd825da9f0fd1760f1e89161d`, 3,000-challenge booklet `219c19bd3dbe76d683e470ce095fd7934cc13371`, and 3,000-solution booklet `680bb7633d803f7612e0b6bd32ebebce4e2f3731`. All hashes match the original local PDF files. The original 500- and 3,000-puzzle editions are both preserved, not just the text extraction.
