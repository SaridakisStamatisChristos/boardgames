# Quixo Ultra v1.0.5 — Verified edition

This is a distribution of the existing v1.0.5 game, not a new game version. Extract the ZIP and open **Quixo-Ultra.html** directly in a modern desktop browser. It works offline without an installation or API key. The README describes local play, computer play, 132 Academy puzzles, analysis Studio and Tournament Lab.

## Verification provenance

- Consolidated source: [34224f474668bcf723eab2c9258fb63c2d0d6720](https://github.com/SaridakisStamatisChristos/boardgames/commit/34224f474668bcf723eab2c9258fb63c2d0d6720).
- [Final comprehensive CI 46186191881](https://github.com/SaridakisStamatisChristos/boardgames/actions/runs/46186191881): 13/13 jobs passed; all 844 UI AST candidates executed, 835 detected, nine survivors, no lost detections.
- Core 124/124 tests on Linux and Windows; 100% line and function coverage, 98.30% branch coverage on the measured core modules.
- 106 finite abstract state pairs, 3,094 transitions, nine navigation cases, and 43 selected matching native Chromium observations. Two intermediate DOM trace distinctions remain documented; no adjusted mutation score is asserted.
- Production HTML SHA-256: `e4cec5a305dede2a67c528599f8792ac96ac1840fee97b9c3b35af9ad71725f1`.

The ZIP includes a per-file SHA-256 manifest and a separate archive checksum. The two included evidence files and survivor review describe the scope of the results. The historical core mutation evidence is not a new exhaustive rerun. These tests are not a proof of universal correctness or zero defects. Manual mobile and real-world usability testing remains desirable.

## Reproduce the package

From the repository root, using Python 3.13:

```sh
python Quixo-Ultra/release/package.py --output dist
```

The script verifies reconstruction of the standalone HTML and pinned input hashes, verifies the archive, and rebuilds it independently to check byte-identical output. Archive paths and timestamps are deterministic. Do not silently rebind the source hashes or edit the archive to represent a different game version.

The GitHub workflow **Quixo release package** produces a downloadable CI artifact. Publication is a separate, explicitly enabled manual workflow action on main, using the repository-specific release tag `quixo-ultra-v1.0.5-verified`; existing tags/releases are not overwritten.
