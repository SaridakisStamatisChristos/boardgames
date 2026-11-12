# Capture Atlas v3 — Canonical 28,000-Puzzle Preservation Checkpoint

**Date:** 2026-11-12  
**Repository:** [SaridakisStamatisChristos/boardgames](https://github.com/SaridakisStamatisChristos/boardgames)  
**Primary canonical source:** [Seven CSV shards](data/capture-atlas-28000/)  
**Original complete catalog CSV SHA-256:** `3ec49f8e53dbefd60bb3d8090546c42c05f06ee30f7715f83bbd165bcd585a85`  
**Published edition:** [Capture Atlas v3 (28,000 puzzles)](https://github.com/SaridakisStamatisChristos/boardgames/releases/tag/capture-atlas-28000-v3)

## Preservation decision

The full **28,000-puzzle** Capture Atlas is the canonical collection. The older 240- and 2,800-puzzle editions are retained only as earlier stages, not substitutes for this full release.

The seven checked-in CSV shards preserve all 28,000 original puzzle identities, 4×4 positions, piece inventories, first-capture counts, full winning capture sequences and final surviving pieces. The release provides full PDF puzzle book, A4 cutout cards, full solutions, seven piece-count decks with answers, recomputed four-piece census, and the combined CSV.

The published CSV has SHA-256 `3ec49f8e53dbefd60bb3d8090546c42c05f06ee30f7715f83bbd165bcd585a85`, identical to the recorded original `catalog_all_28000.csv`.

## Direct source verification — 2026-11-12

A fresh read of all seven source CSV shards from GitHub was independently checked using a separate JavaScript replay validator (not merely a trust in the previous Python CI report).

| Verified property | Result |
|---|---:|
| Source shards | 7 |
| Records per shard | 4,000 |
| Total records / unique IDs | 28,000 / 28,000 |
| Distinct boards up to horizontal reflection | 28,000 |
| Four-piece / five-piece / six-piece puzzles | 4,000 each |
| Seven-piece / eight-piece / nine-piece / ten-piece puzzles | 4,000 each |
| Baseline 2,800 puzzles | 2,800 |
| Additional puzzles | 25,200 |
| Independently replayed winning moves | 168,000 |
| Validated initial legal capture counts | 28,000 |
| Inventory, recorded piece count, final survivor, king-preservation checks | 28,000 each |
| Recorded validation failures | **0** |

This validates the puzzles against the documented 4×4 capture rules and reported solutions. It is not proof of unique solutions, a human-difficulty classification, or mathematical exhaustiveness for five through ten pieces.

### Source shards, captured Git object identities

| Shard | Bytes | Git blob SHA-1 | Puzzle IDs |
|---|---:|---|---|
| [catalog-part-01.csv](data/capture-atlas-28000/catalog-part-01.csv) | 459,803 | `3d0df978bf7aa419e5a71554b155e9e78a6cf699` | CA-0001–CA-04000 |
| [catalog-part-02.csv](data/capture-atlas-28000/catalog-part-02.csv) | 389,163 | `3c287eb0723a7f5be0c9adf4f1cb1a786fee570a` | CA-04001–CA-08000 |
| [catalog-part-03.csv](data/capture-atlas-28000/catalog-part-03.csv) | 441,962 | `c2bae01563d52fea1e9c29bed5945e40428e5e5a` | CA-08001–CA-12000 |
| [catalog-part-04.csv](data/capture-atlas-28000/catalog-part-04.csv) | 494,253 | `14cb3420e9edccacf94a38beb643507b5e1e7668` | CA-12001–CA-16000 |
| [catalog-part-05.csv](data/capture-atlas-28000/catalog-part-05.csv) | 544,759 | `030f1d67e5fd89a2790e706161217155c25f2790` | CA-16001–CA-20000 |
| [catalog-part-06.csv](data/capture-atlas-28000/catalog-part-06.csv) | 593,081 | `e9f11ce561f28530c3d2040de1530489a6018e36` | CA-20001–CA-24000 |
| [catalog-part-07.csv](data/capture-atlas-28000/catalog-part-07.csv) | 643,465 | `ce4e435ee913d757fc90b8435e3bf23a88632846` | CA-24001–CA-28000 |

The short IDs `CA-0001` through `CA-2800` use four digits; later IDs use five digits as needed. `verify_archive.py` accepts both fixed-width styles. This is intentional, not lost numbering.

## Distribution verification

The GitHub release API reports **20 non-draft assets** published on 2026-11-05T13:04:31Z. Each item below includes its size and release-reported SHA-256 digest. A published digest is evidence returned by GitHub; a fresh download-and-hash check of every asset is performed by the dedicated packaging workflow, rather than assumed here.

| Release asset | Size (bytes) | Published SHA-256 |
|---|---:|---|
| [all_380390_solvable_four_piece_positions.csv.gz](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-v3/all_380390_solvable_four_piece_positions.csv.gz) | 3,659,074 | `sha256:40431a803c4fd10aae8a4568a36b533a7891c44b8301b03c443b86a59e98c75b` |
| [Capture_Atlas_all_Cards_A4.pdf](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-v3/Capture_Atlas_all_Cards_A4.pdf) | 25,580,909 | `sha256:dfc75814fc9fa109d562c300017ed337a3c7fcaaac4ead4c463de4c1ea492a72` |
| [Capture_Atlas_all_Puzzle_Book.pdf](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-v3/Capture_Atlas_all_Puzzle_Book.pdf) | 24,970,061 | `sha256:79cc19b4a29561b4d22044b5b7ec8aed0d3655bca6c32563e25285a7cedffb65` |
| [Capture_Atlas_all_Solutions.pdf](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-v3/Capture_Atlas_all_Solutions.pdf) | 2,619,212 | `sha256:036e75e51d21b5a2cfbb8f9e8af30aea48f60a31e5c4a92d7680a12e20ac8fb2` |
| [Capture_Atlas_piececount_10_Cards_A4.pdf](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-v3/Capture_Atlas_piececount_10_Cards_A4.pdf) | 4,421,944 | `sha256:e6a2561b5a3d18ff23f5fc9a5a18ab8db2248d63764d58f5dcd427af753c3094` |
| [Capture_Atlas_piececount_10_Solutions.pdf](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-v3/Capture_Atlas_piececount_10_Solutions.pdf) | 416,079 | `sha256:d2362832d16bd3e899729b31f576070b94171eecec94390a53327a2f9e07f606` |
| [Capture_Atlas_piececount_4_Cards_A4.pdf](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-v3/Capture_Atlas_piececount_4_Cards_A4.pdf) | 2,856,207 | `sha256:26028486cf177231b4b89bccad815c177b103964a964ed04d94913dc840356ce` |
| [Capture_Atlas_piececount_4_Solutions.pdf](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-v3/Capture_Atlas_piececount_4_Solutions.pdf) | 328,019 | `sha256:c527608da23cc5fdfc418505aeb3a653f7f9eccec7d6aa59764bc0dfb4846999` |
| [Capture_Atlas_piececount_5_Cards_A4.pdf](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-v3/Capture_Atlas_piececount_5_Cards_A4.pdf) | 3,137,721 | `sha256:8ea0b5bbf80672faeb07331f01fe564520bef87bde3d13bcf9b589e95966e3d8` |
| [Capture_Atlas_piececount_5_Solutions.pdf](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-v3/Capture_Atlas_piececount_5_Solutions.pdf) | 345,794 | `sha256:5e6d77cb5342fc5d4a7b809073cdd7eb016484b3ae047d9744e6eb36878d5e85` |
| [Capture_Atlas_piececount_6_Cards_A4.pdf](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-v3/Capture_Atlas_piececount_6_Cards_A4.pdf) | 3,398,554 | `sha256:970f85c8182d1e5ca288e801b2735f921ae9f9f0021afd8f7c031d80b5525cab` |
| [Capture_Atlas_piececount_6_Solutions.pdf](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-v3/Capture_Atlas_piececount_6_Solutions.pdf) | 361,828 | `sha256:83892a440f93fcfff596f5fd157c4a2beded852083b528c75c9adedbac2c4a63` |
| [Capture_Atlas_piececount_7_Cards_A4.pdf](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-v3/Capture_Atlas_piececount_7_Cards_A4.pdf) | 3,655,875 | `sha256:43aed26096ec07f5bb1e034319697fc5b955a489087d5b992cce8791cda59e0b` |
| [Capture_Atlas_piececount_7_Solutions.pdf](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-v3/Capture_Atlas_piececount_7_Solutions.pdf) | 375,601 | `sha256:c66a554207bd804bd88c2979c6c5a1150d544dfbdf48e0a17b7bed58807cbd0e` |
| [Capture_Atlas_piececount_8_Cards_A4.pdf](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-v3/Capture_Atlas_piececount_8_Cards_A4.pdf) | 3,923,274 | `sha256:69938cc7f5f5111b8a4c7db93cdbfc06710a7ecfa2ba7ed9d30ebe9a9d48b48d` |
| [Capture_Atlas_piececount_8_Solutions.pdf](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-v3/Capture_Atlas_piececount_8_Solutions.pdf) | 390,059 | `sha256:1a9e5c3ac0747ee8d30ed9b01b5ae7882a69d4b5ca6186295c9d212b862f66b7` |
| [Capture_Atlas_piececount_9_Cards_A4.pdf](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-v3/Capture_Atlas_piececount_9_Cards_A4.pdf) | 4,173,251 | `sha256:686636f6886b538e95a007af32df05093d2d4a5e5860eef12ed7aa1516d56e0c` |
| [Capture_Atlas_piececount_9_Solutions.pdf](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-v3/Capture_Atlas_piececount_9_Solutions.pdf) | 403,470 | `sha256:21865dfce620451a56a02c7c3cf283edd029eccd3349cc2cdb89e39e88896125` |
| [catalog_all_28000.csv](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-v3/catalog_all_28000.csv) | 3,593,803 | `sha256:3ec49f8e53dbefd60bb3d8090546c42c05f06ee30f7715f83bbd165bcd585a85` |
| [SHA256SUMS.txt](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-v3/SHA256SUMS.txt) | 1,990 | `sha256:3db982257e72a9e560224d8002750b6dd3a84173d13841db5fce29c2d824279d` |

## Frozen reconstructed distribution bundle

[The dedicated packaging workflow](../../.github/workflows/capture-atlas-preservation.yml) assembles a separate preservation ZIP by (1) verifying all 28,000 source records and their winning capture paths; (2) asserting the original CSV checksum; (3) fetching the existing release assets and checking `SHA256SUMS.txt`; and (4) packaging source shards, verification code, PDF editions, complete CSV, and the published release assets.

The bundle is a **verified reconstruction**, **not** a claim that the original 2026-11-05 213 MB ZIP or original PDFs have been recovered. A separate release tag, `capture-atlas-28000-preservation-20261112`, avoids modifying the existing `capture-atlas-28000-v3` release.

## Preservation release published successfully

**Status: VERIFIED SUCCESS — 2026-11-12.** [GitHub Actions run #43170274715](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/43170274715) finished successfully, including source replay checks, source CSV SHA-256 comparison with the original, release asset checksum verification, PDF/source bundling and ZIP self-test.

- **Release:** [Capture Atlas 28,000 — Preservation ZIP](https://github.com/SaridakisStamatisChristos/boardgames/releases/tag/capture-atlas-28000-preservation-20261112)
- **Archive:** [Capture_Atlas_28000_PRESERVED_RECONSTRUCTION.zip](https://github.com/SaridakisStamatisChristos/boardgames/releases/download/capture-atlas-28000-preservation-20261112/Capture_Atlas_28000_PRESERVED_RECONSTRUCTION.zip)
- **Archive bytes:** 64,223,532
- **Archive SHA-256:** `7d72d58654b695d47fbe13e7f26e3a45ff6b9880c41a3a306380ce31f99e9567`
- **Integrity files:** [Bundle file checksums](https://github.com/SaridakisStamatisChristos/boardgames/releases/tag/capture-atlas-28000-preservation-20261112/download/SHA256SUMS_BUNDLE.txt) and [ZIP checksum](https://github.com/SaridakisStamatisChristos/boardgames/releases/tag/capture-atlas-28000-preservation-20261112/download/ZIP_SHA256SUMS.txt)

The original full CSV checksum and the earlier v3 release's 20 binary asset checksums were checked by the published workflow. This preservation release is a distinct frozen **reconstructed distribution**, not a byte-identical copy of the original ChatGPT 213 MB ZIP.

## Original-file exceptions — do not conceal

The following **original byte streams are still missing** from the accessible ChatGPT Library and GitHub:

- `Capture_Atlas_28000_Complete_Archive.zip` (approximately 213 MB)
- `Capture_Atlas_28000_Essential_Collection.zip` (approximately 114 MB)
- `Capture_Atlas_25200_New_Additions.zip` (approximately 100 MB)
- `Capture_Atlas_28000_Full_Encyclopedia.pdf`
- `Capture_Atlas_28000_All_Cutout_Cards_A4.pdf`
- `Capture_Atlas_28000_All_Answers.pdf`
- `puzzles_all_28000.json` (contains fields absent from the preserved CSV)
- Original compressed `all_380390_solvable_four_piece_positions.csv.gz` bytes

The remaining 2,800-edition originals are also unverified; see [DISTRIBUTION.md](DISTRIBUTION.md). If those files reappear, compare their original SHA-256 hashes against the recorded distribution ledger before marking them as recovered.

**Do not replace exact originals with regenerated assets under the original filename without an explicit reconstruction label.**
