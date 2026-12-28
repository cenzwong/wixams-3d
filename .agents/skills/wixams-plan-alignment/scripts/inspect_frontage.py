"""Show published home, lawn, bay and road vertices in one source sheet's pixels."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'scripts'))
from georef_utils import inv_tf


def read(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sheet', help='Transform key, e.g. barratt_31_2b')
    parser.add_argument('box', nargs=4, type=float, metavar='PX', help='left top right bottom')
    parser.add_argument('--raw', action='store_true', help='Include withheld and inferred lawns')
    args = parser.parse_args()
    transforms = read('scripts/developer_plans_locked.json')['transforms']
    if args.sheet not in transforms:
        parser.error('Unknown sheet. Available keys include ' + ', '.join(sorted(transforms)))
    left, top, right, bottom = args.box
    if left >= right or top >= bottom:
        parser.error('Bounds must be ordered left top right bottom')
    tf = transforms[args.sheet]

    def show(label, points):
        if not points:
            return
        coords = [inv_tf(tf, *p) for p in points]
        x, y = zip(*coords)
        if max(x) < left or min(x) > right or max(y) < top or min(y) > bottom:
            return
        print(label, ' '.join(f'({a:.1f},{b:.1f})' for a,b in coords))

    for name in ('willow-grove-plots', 'developer-plans'):
        for p in read(f'public/data/{name}.json')['plots']:
            show(p['id'], p.get('footprint'))
    details = read('public/data/site-details.json')
    for g in details['gardens']:
        if args.raw or g.get('reviewStatus') == 'indicative':
            show(f"{g['id']} {g.get('plotId')} {g.get('reviewStatus')} {g.get('conflict','')}", g['pts'])
    for d in details['driveways']:
        if d.get('bay'):
            show(f"{d.get('plotId') or d.get('blockId')} bay {d['bay']}", d['pts'])
    for road in read('public/data/town-context.json')['roads']:
        show(f"Road {road.get('id',road.get('name'))}",road['pts'])


if __name__ == '__main__':
    main()
