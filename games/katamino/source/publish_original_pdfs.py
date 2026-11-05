#!/usr/bin/env python3
"""Verify Katamino original PDFs and upload them as immutable-named Release assets.

One-time manual transfer helper. Requires GitHub CLI (gh) with repository write
permission; no credentials are stored in this script.

Usage:
  python publish_original_pdfs.py Katamino_Recovered_Original_PDFs.zip

Default repository: SaridakisStamatisChristos/boardgames
"""
from __future__ import annotations
import argparse
import hashlib
import os
import subprocess
import tempfile
import zipfile
from pathlib import Path

SHA256 = {
    "Katamino_Starter_500_Challenges.pdf": "5950ba06a96e814c8318e6bb6f1e70bda6bce28b45a46e77fc797b327b7fcb34",
    "Katamino_Starter_500_Solutions.pdf": "712004cf2502d516e0ffc2125b6353f9346ebc35322df4179bedfd034ae26954",
    "Katamino_All_3000_Challenges.pdf": "df482cde585e73bb9b4f922f975695ab9664edf5ab4fd47790189c3be3ee6ced",
    "Katamino_All_3000_Solutions.pdf": "23af6dd277111290434a0cadfa667776e1c9ee87be3208abc72a2be3177dc972",
}
TAG = "katamino-original-pdfs-v1"
REPO = "SaridakisStamatisChristos/boardgames"


def run(*args: str, **opts: object) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, text=True, check=True, **opts)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("zip_file", type=Path)
    ap.add_argument("--repo", default=REPO)
    ap.add_argument("--tag", default=TAG)
    args = ap.parse_args()
    with tempfile.TemporaryDirectory(prefix="katamino-release-") as temp:
        root = Path(temp)
        with zipfile.ZipFile(args.zip_file) as zf:
            names = set(zf.namelist())
            if not set(SHA256) <= names:
                raise SystemExit("Archive is missing one or more expected PDFs")
            for name, digest in SHA256.items():
                payload = zf.read(name)
                if hashlib.sha256(payload).hexdigest() != digest:
                    raise SystemExit(f"Checksum mismatch: {name}")
                (root / name).write_bytes(payload)
                print(f"verified {name}: {len(payload)} bytes")
        try:
            run("gh", "release", "view", args.tag, "-R", args.repo, stdout=subprocess.DEVNULL)
        except subprocess.CalledProcessError:
            run("gh", "release", "create", args.tag, "-R", args.repo,
                "--title", "Katamino — Four Original Recovered PDF Booklets",
                "--notes", "Exact originally generated unofficial Katamino puzzle and solution PDF booklets; SHA-256 hashes documented in games/katamino/README.md")
        run("gh", "release", "upload", args.tag, "-R", args.repo,
            *(str(root / name) for name in SHA256))
        print("Published originals to:", f"https://github.com/{args.repo}/releases/tag/{args.tag}")


if __name__ == "__main__":
    main()
