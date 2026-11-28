"""Reproducible, source-bound offline release ZIP (Python standard library only)."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
LABEL = 'v1.0.5-verified'
NAME = f'Quixo-Ultra-{LABEL}.zip'
BUNDLE_SHA = 'e4cec5a305dede2a67c528599f8792ac96ac1840fee97b9c3b35af9ad71725f1'
PINS = {
    'Quixo-Ultra.html': 'a3c31a903736f9bae156c02bd1fefbe2ef58e0b6',
    'README.md': 'e709bcb5464940213926d32b243dc233babba204',
    'evidence/ui-inventory-round5-baseline.json': 'c270c4715efba590cff0e01bdbed9631079fe151',
    'evidence/ui-survivor-model-verified.json': '5f9c8bc377b88e05c0fb9fd38f02b2e692c54a2e',
    'repair-ui-survivor-model.md': 'd1a42f46f1f7e31220aa6b01f97d78443d3073b7',
}
FILES = (*PINS, 'release/RELEASE-NOTES.md')
SHA = lambda data: hashlib.sha256(data).hexdigest()

def blob(data):
    return hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()

def load(root):
    payload = {}
    for name in FILES:
        path = root / name
        if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError(f'Unsafe or missing input: {name}')
        data = path.read_bytes()
        pin = PINS.get(name)
        if pin and blob(data) != pin:
            raise ValueError(f'Pinned release input changed: {name}')
        payload[name] = data
    if SHA(payload['Quixo-Ultra.html']) != BUNDLE_SHA:
        raise ValueError('Production bundle hash mismatch')
    inventory = json.loads(payload['evidence/ui-inventory-round5-baseline.json'])
    rows = inventory['rows']
    if (inventory['counts'] != {'detected':835,'survived':9}
        or len(rows) != 844 or len({row['id'] for row in rows}) != 844
        or sum(row['status']=='detected' for row in rows) != 835
        or sum(row['status']=='survived' for row in rows) != 9):
        raise ValueError('Mutation inventory mismatch')
    review = json.loads(payload['evidence/ui-survivor-model-verified.json'])
    raw = review['raw_inventory']
    if (review['run_id'] != 46185241943 or raw['detected'] != 835
        or raw['survived'] != 9 or raw['total'] != 844 or raw['lost'] != 0
        or review['bundle_sha256'] != BUNDLE_SHA
        or sum(r['equal_event_boundary_snapshots'] for r in review['browser']['results']) != 43
        or len(next(r for r in review['browser']['results'] if r['id']=='studio-ui-10')['dom_trace_counterexamples']) != 2):
        raise ValueError('Formal-review evidence mismatch')
    return payload

def archive(payload, target):
    manifest = {
        'release': LABEL, 'game_version': '1.0.5',
        'verified_full_ci': 46186191881,
        'verified_pr_head': '887520fd3235a9445a0c6a57d74a881eacea6fac',
        'verified_merge': '34224f474668bcf723eab2c9258fb63c2d0d6720',
        'files': {name: {'sha256': SHA(data), 'bytes': len(data)} for name,data in sorted(payload.items())},
    }
    all_files = {**payload, 'MANIFEST.json': (json.dumps(manifest, indent=2, sort_keys=True)+'\n').encode()}
    with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_STORED) as z:
        for name,data in sorted(all_files.items()):
            info = zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info,data,compress_type=zipfile.ZIP_STORED)
    with zipfile.ZipFile(target) as z:
        if z.namelist() != sorted(all_files) or z.testzip() is not None:
            raise ValueError('Archive verification failed')
        for name,data in all_files.items():
            if z.read(name) != data:
                raise ValueError(f'Archive content mismatch: {name}')
    return SHA(target.read_bytes())

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    subprocess.run([sys.executable,'build.py','--check'],cwd=ROOT,check=True,timeout=30)
    payload = load(ROOT)
    out = args.output.resolve()
    out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as d:
        a,b = Path(d)/'a.zip',Path(d)/'b.zip'
        digest = archive(payload,a)
        if archive(payload,b) != digest or a.read_bytes()!=b.read_bytes():
            raise ValueError('Reproducibility check failed')
        a.replace(out/NAME)
        (out/(NAME+'.sha256')).write_bytes(f'{digest}  {NAME}\n'.encode())
    print(json.dumps({'package':NAME,'sha256':digest,'entries':len(payload)+1,'reproducible':True,'bundle_sha256':BUNDLE_SHA},indent=2))

if __name__ == '__main__':
    main()
