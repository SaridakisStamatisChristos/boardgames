"""Audit shards for gap-free exact interval coverage, never falsely global.

Without matching output JSONL bytes a manifest is not hash-verified.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from coverage import TOTAL_LAYOUTS,NOMINAL_STATES_PER_LAYOUT,SCHEMA


def audit(paths: list[Path], target_start: int, target_count: int) -> dict:
    if not 0<=target_start<=TOTAL_LAYOUTS or target_count<1 or target_start+target_count>TOTAL_LAYOUTS:
        raise ValueError('invalid target interval')
    end=target_start+target_count
    valid=[]
    for path in paths:
        item=json.loads(path.read_text(encoding='utf-8'))
        a,b=item['layout_interval_half_open']
        if item['schema']!=SCHEMA or not item['full_coverage_of_declared_interval']:
            raise ValueError(f'incompatible/partial shard: {path}')
        if a>=b or item['layouts_examined']!=b-a or item['classifications']['nominal_examined']!=(b-a)*NOMINAL_STATES_PER_LAYOUT:
            raise ValueError(f'bad shard counts or range: {path}')
        if not (target_start<=a<b<=end):
            raise ValueError(f'shard outside target: {path}')
        raw=path.with_name(item['output_filename'])
        verified=raw.is_file() and hashlib.sha256(raw.read_bytes()).hexdigest()==item['sha256_jsonl']
        if raw.is_file() and not verified:
            raise ValueError(f'checksum mismatch: {raw}')
        valid.append((a,b,verified))
    valid.sort()
    holes=[]
    cursor=target_start
    for a,b,verified in valid:
        if a<cursor:
            raise ValueError('overlapping shards found')
        if cursor<a:
            holes.append([cursor,a])
        cursor=b
    if cursor<end:
        holes.append([cursor,end])
    gap_free=not holes
    all_hashes=bool(valid) and all(x[2] for x in valid)
    return {
      'schema':'KNIGHT-MOVES-COVERAGE-AUDIT-v1',
      'model':'KM-001b provisional 7x7 all-block occlusion',
      'target_layout_interval_half_open':[target_start,end],
      'target_nominal_states':target_count*NOMINAL_STATES_PER_LAYOUT,
      'shard_count':len(valid),
      'layouts_accounted_for':sum(b-a for a,b,_ in valid),
      'missing_layout_intervals':holes,
      'gap_free':gap_free,
      'all_row_checksums_verified':all_hashes,
      'verified_complete_for_target_scope':gap_free and all_hashes,
      'entire_nominal_state_space_covered':gap_free and all_hashes and target_start==0 and end==TOTAL_LAYOUTS,
      'official_game_coverage_claimed':False,
      'caution':'nominal layout coverage is not official-opening reachability or game-theoretic coverage'
    }


def main() -> None:
    p=argparse.ArgumentParser()
    p.add_argument('manifests',nargs='+',type=Path)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--count',type=int,default=16)
    args=p.parse_args()
    print(json.dumps(audit(args.manifests,args.start,args.count),sort_keys=True,indent=2))


if __name__=='__main__':
    main()
