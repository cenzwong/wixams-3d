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


def withheld_bay_labels(conflicts, selected):
    for conflict in conflicts:
        if selected and conflict.get('plotId') not in selected:
            continue
        yield (f"Withheld bay {conflict['plotId']} bay {conflict['bay']} "
               f"road {conflict['roadId']} (metadata only; outside box filter)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sheet', help='Transform key, e.g. barratt_31_2b')
    parser.add_argument('box', nargs=4, type=float, metavar='PX', help='left top right bottom')
    parser.add_argument('--raw', action='store_true', help='Include withheld and inferred lawns')
    parser.add_argument('--plot', action='append', default=[], help='Exact plot ID; repeat to select multiple plots')
    parser.add_argument('--conflicts', action='store_true', help='Report withheld numbered bays from metadata')
    args = parser.parse_args()
    selected = set(args.plot)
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
            if not selected or p['id'] in selected:
                show(p['id'], p.get('footprint'))
    details = read('public/data/site-details.json')
    for g in details['gardens']:
        if selected and g.get('plotId') not in selected:
            continue
        if args.raw or g.get('reviewStatus') == 'indicative':
            show(f"{g['id']} {g.get('plotId')} {g.get('reviewStatus')} {g.get('conflict','')}", g['pts'])
    for d in details['driveways']:
        if selected and d.get('plotId') not in selected:
            continue
        if d.get('bay'):
            show(f"{d.get('plotId') or d.get('blockId')} bay {d['bay']}", d['pts'])
    if args.conflicts:
        # Withheld bays have no published polygon. Their metadata cannot be
        # spatially filtered by the box, so identify them explicitly.
        for label in withheld_bay_labels(details.get('metadata', {}).get('numberedBayRoadConflicts', []), selected):
            print(label)
    for road in read('public/data/town-context.json')['roads']:
        show(f"Road {road.get('id',road.get('name'))}",road['pts'])


if __name__ == '__main__':
    main()
