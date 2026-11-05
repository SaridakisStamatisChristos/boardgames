#!/usr/bin/env python3
"""Download only public Syzygy 3/4/5 tablebase data, one file at a time.

The official source is tablebase.lichess.ovh; the Sesse mirror is an
alternative. No accelerating, concurrent requests or anonymous scraping
of chess books. Verify every file with a source checksum where supplied.
"""
from __future__ import annotations

import argparse
import hashlib
from html.parser import HTMLParser
import os
from pathlib import Path
import re
import sys
import time
from urllib.parse import urljoin, urlparse, unquote
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

MIRRORS = (
 "https://tablebase.lichess.ovh/tables/standard/3-4-5/",
 "https://tablebase.sesse.net/syzygy/3-4-5/",
 "http://tablebase.sesse.net/syzygy/3-4-5/",
)

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.names=[]
    def handle_starttag(self,tag,attrs):
        if tag!="a": return
        props=dict(attrs)
        value=props.get("href","")
        name=unquote(value.split("?")[0]).rsplit("/",1)[-1]
        if re.fullmatch(r"K[BNPQR]+vK[BNPQR]*\.rtb[zw]",name):
            self.names.append(name)


def fetch_index():
    diagnostics=[]
    for base in MIRRORS:
        try:
            with urlopen(Request(base,headers={"User-Agent":"ChessCodex/2.0"}),timeout=30) as raw:
                html=raw.read(1024*1024).decode("utf8")
            p=Links()
            p.feed(html)
            names=sorted(set(p.names))
            if len(names)>=250:
                return names,base
            diagnostics.append(base+" -> "+str(len(names))+" matching files")
        except (HTTPError,URLError,TimeoutError,UnicodeError) as exc:
            diagnostics.append(base+" -> "+str(exc))
    raise RuntimeError("Cannot retrieve full public tablebase listing: "+"; ".join(diagnostics))


def copy_stream(name, dest, mirror):
    url=urljoin(mirror,name)
    tmp=dest.with_name(dest.name+".part")
    if tmp.exists(): tmp.unlink()
    for trial in range(5):
        try:
            with urlopen(Request(url,headers={"User-Agent":"ChessCodex/2.0"}),timeout=150) as response:
                expected=response.headers.get("Content-Length")
                size=0
                with tmp.open("wb") as output:
                    while True:
                        block=response.read(1024*1024)
                        if not block: break
                        output.write(block)
                        size+=len(block)
            if expected is not None and size!=int(expected):
                raise IOError("Truncated transfer "+name)
            if size<16:
                raise IOError("Suspiciously small table file "+name)
            tmp.replace(dest)
            return size
        except (HTTPError,URLError,TimeoutError,OSError) as exc:
            if trial>=4: raise
            if isinstance(exc,HTTPError) and exc.code not in (429,500,502,503,504):
                raise
            time.sleep(min(30,2**(trial+1)))
    raise RuntimeError("Unable to fetch "+name)


def get_md5_map(base):
    for name in ("3-4-5.md5","md5sum.txt"):
        try:
            with urlopen(urljoin(base,name),timeout=30) as req:
                text=req.read(1024*1024).decode("utf8")
            result={}
            for line in text.splitlines():
                m=re.match(r"^([a-fA-F0-9]{32})\s+\*?([^\s]+)$",line.strip())
                if m:
                    result[Path(m.group(2)).name]=m.group(1).lower()
            if result: return result
        except (HTTPError,URLError,TimeoutError,UnicodeError):
            continue
    return {}


def md5(path):
    h=hashlib.md5()
    with path.open("rb") as f:
        for part in iter(lambda:f.read(1024*1024),b""):
            h.update(part)
    return h.hexdigest()


def download(out):
    names,preferred=fetch_index()
    target=Path(out)
    target.mkdir(parents=True,exist_ok=True)
    if not 250<=len(names)<=400:
        raise RuntimeError("Index count outside audited 3-4-5 range")
    trusted_checksums={}
    for base in (preferred,)+tuple(m for m in MIRRORS if m!=preferred):
        trusted_checksums.update(get_md5_map(base))
    print("Table files:",len(names),"Source:",preferred,
          "published md5:",len(trusted_checksums),flush=True)
    total=0
    for i,name in enumerate(names,1):
        path=target/name
        if not path.exists() or path.stat().st_size<16:
            error=None
            for mirror in (preferred,)+tuple(m for m in MIRRORS if m!=preferred):
                try:
                    copy_stream(name,path,mirror)
                    break
                except (OSError,URLError,HTTPError,TimeoutError) as exc:
                    error=exc
            else:
                raise RuntimeError("Missing table "+name+": "+str(error))
        if name in trusted_checksums and md5(path)!=trusted_checksums[name]:
            path.unlink()
            raise RuntimeError("MD5 mismatch for "+name)
        total+=path.stat().st_size
        if i%25==0 or i==len(names):
            print("Verified table files:",i,"/",len(names),
                  "; total bytes:",total,flush=True)
    return len(names),total


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out",required=True)
    args=ap.parse_args()
    print("Downloaded/checked:",download(args.out))

if __name__=="__main__":
    main()
