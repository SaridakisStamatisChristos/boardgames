#!/usr/bin/env python3
"""Fetch an immutable, CC0 Lichess opening dataset snapshot for Chess Codex III."""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from urllib.request import Request, urlopen

REVISION = "3fd6ce992679e4d991a6bb4dade71f2b826c568a"
ROOT = "https://raw.githubusercontent.com/lichess-org/chess-openings/" + REVISION + "/"
COUNTS = {"a.tsv":823,"b.tsv":781,"c.tsv":1250,"d.tsv":644,"e.tsv":367}
FILES = list(COUNTS) + ["README.md", "COPYING.txt"]

def download(dest: Path):
    dest.mkdir(parents=True, exist_ok=True)
    entries={}
    for name in FILES:
        url=ROOT+name
        req=Request(url,headers={"User-Agent":"ChessCodex/3.0 academic source archive"})
        with urlopen(req,timeout=45) as response:
            payload=response.read(4_000_001)
        if len(payload)>4_000_000:
            raise RuntimeError("Source file unexpectedly large: "+name)
        text=payload.decode("utf-8")
        if name.endswith(".tsv"):
            reader=csv.DictReader(io.StringIO(text),delimiter="\t")
            if reader.fieldnames != ["eco","name","pgn"]:
                raise RuntimeError("Unexpected header for "+name)
            rows=list(reader)
            if len(rows)!=COUNTS[name]:
                raise RuntimeError("Pinned source count changed for "+name)
            for row in rows:
                if not all(row.get(k) for k in ("eco","name","pgn")):
                    raise RuntimeError("Missing row field in "+name)
            count=len(rows)
        else:
            count=None
        (dest/name).write_bytes(payload)
        entries[name]={"sha256":hashlib.sha256(payload).hexdigest(),
                       "bytes":len(payload),"rows":count,"source_url":url}
        print(name,len(payload),"bytes",count if count is not None else "",flush=True)
    manifest={
        "source_repository":"https://github.com/lichess-org/chess-openings",
        "revision":REVISION,
        "license":"CC0-1.0 (as declared by the source)",
        "source_records":sum(COUNTS.values()),
        "files":entries,
    }
    (dest/"source_manifest.json").write_text(
        json.dumps(manifest,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",required=True)
    args=p.parse_args()
    result=download(Path(args.out))
    print("Pinned records:",result["source_records"])
