"""Compare a complete UI mutation ledger to a frozen, source-bound baseline."""
import argparse
import collections
import json
from pathlib import Path


def compare(base, current):
    for key in ('sourceHashes', 'bundleHash'):
        if base[key] != current[key]:
            raise ValueError(f'Cannot compare changed {key}; review and rebaseline explicitly')
    if base['generatorHash'] != current['inputHashes']['ui_ast_candidates.js']:
        raise ValueError('Mutation generator changed; review and rebaseline explicitly')

    def index(report):
        rows = report['rows']
        result = {r['id']: r['status'] for r in rows}
        if len(result) != len(rows):
            raise ValueError('Duplicate mutation IDs')
        if dict(collections.Counter(result.values())) != report['counts']:
            raise ValueError('Inconsistent status totals')
        return result

    before, after = index(base), index(current)
    if before.keys() != after.keys() or current['total'] != len(after):
        raise ValueError('Mutation inventory mismatch')
    lost = sorted(i for i, status in before.items() if status == 'detected' and after[i] != 'detected')
    gained = sorted(i for i, status in after.items() if status == 'detected' and before[i] != 'detected')
    return {'baseline_run': base['run_id'], 'total': len(after),
            'before': base['counts'], 'after': current['counts'],
            'gained': gained, 'lost': lost, 'passed': not lost}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('current', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = compare(json.loads(args.baseline.read_text(encoding='utf-8')),
                     json.loads(args.current.read_text(encoding='utf-8')))
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
