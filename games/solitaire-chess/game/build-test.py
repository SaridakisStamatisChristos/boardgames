#!/usr/bin/env python3
"""Exercise failed builds without modifying the canonical repository."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
import gzip

ROOT = Path(__file__).resolve().parent
def run(root, *args):
    return subprocess.run([sys.executable, str(root / "game/build.py"), *map(str,args)],
                          text=True, capture_output=True, timeout=120)
def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        shutil.copytree(ROOT, root / "game", ignore=shutil.ignore_patterns("dist","node_modules","__pycache__"))
        shutil.copytree(ROOT.parent / "data/capture-atlas-28000", root / "data/capture-atlas-28000")
        out = root / "output"
        result = run(root,"--atlas-only","--output",out)
        assert result.returncode == 0, result.stderr
        html = (out / "capture-atlas.html").read_bytes()
        assert (out / "census.txt").stat().st_size == 0
        assert b"/*ENGINE*/" not in html and b"/*WORKER*/" not in html
        assert b"searchBackend:\"bitboard\"" in html and b"offline edition" in html
        result = run(root,"--atlas-only","--reference","--output",root / "reference")
        assert result.returncode == 0, result.stderr
        fallback = (root / "reference/capture-atlas.html").read_bytes()
        assert b'searchBackend:"bitboard"' not in fallback and b"reference engine" in fallback
        result = run(root,"--atlas-only","--reference","--bitboard","--output",out)
        assert result.returncode != 0
        assert (out / "capture-atlas.html").read_bytes() == html
        backend = root / "game/experimental/bitboard.cjs"
        saved = backend.read_bytes(); backend.unlink()
        result = run(root,"--atlas-only","--output",out)
        assert result.returncode != 0 and (out / "capture-atlas.html").read_bytes() == html
        result = run(root,"--atlas-only","--reference","--output",root / "reference")
        assert result.returncode == 0, result.stderr
        backend.write_bytes(saved)
        result = run(root,"--atlas-only","--census",root / "unused","--output",out)
        assert result.returncode != 0 and "cannot be combined" in result.stderr
        bad = root / "bad.gz"
        with gzip.open(bad,"wt",encoding="utf-8") as f: f.write("id,fen4,inventory,solution,final_piece\n")
        result = run(root,"--census",bad,"--output",out)
        assert result.returncode != 0 and "Incorrect census count" in result.stderr
        assert (out / "capture-atlas.html").read_bytes() == html
        # An interrupted generator may leave bytes behind, but not a final cache.
        source = root / "source"
        source.mkdir()
        (source / "exhaustive_four_piece.py").write_text(
            "import sys; from pathlib import Path; Path(sys.argv[-1]).write_bytes(b'partial'); sys.exit(7)", encoding="utf-8")
        result = run(root,"--output",out)
        assert result.returncode != 0
        assert not (out / "all_380390_solvable_four_piece_positions.csv.gz").exists()
        assert (out / "capture-atlas.html").read_bytes() == html
        # A generator can also exit zero after producing an invalid archive.
        (source / "exhaustive_four_piece.py").write_text(
            "import sys; from pathlib import Path; Path(sys.argv[-1]).write_bytes(b'broken')", encoding="utf-8")
        result = run(root,"--output",out)
        assert result.returncode != 0
        assert not (out / "all_380390_solvable_four_piece_positions.csv.gz").exists()
        assert (out / "capture-atlas.html").read_bytes() == html
        data = root / "data/capture-atlas-28000/catalog-part-01.csv"
        original = data.read_bytes()
        # Edit a non-ID field without changing the row count.
        data.write_bytes(original.replace(b"2800 baseline", b"tampered",1))
        assert data.read_bytes()!=original
        result = run(root,"--atlas-only","--output",out)
        assert result.returncode != 0 and "digest mismatch" in result.stderr
        assert (out / "capture-atlas.html").read_bytes() == html
        data.write_bytes(original)
        template = root / "game/index.template.html"
        template.write_text(template.read_text(encoding="utf-8").replace("/*WORKER*/","missing"),encoding="utf-8")
        result = run(root,"--atlas-only","--output",out)
        assert result.returncode != 0 and "Missing or duplicated marker" in result.stderr
        assert (out / "capture-atlas.html").read_bytes() == html
    print("PASS: atlas-only, conflicting arguments, truncated census, altered catalog, missing template marker, previous HTML preserved.")
if __name__ == "__main__":
    main()
