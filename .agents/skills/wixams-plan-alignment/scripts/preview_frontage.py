"""Export a source-sheet crop with projected outlines for manual review."""
import argparse
import base64
import html
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'scripts'))
from georef_utils import inv_tf


def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sheet', choices=['barratt_31_1b', 'barratt_31_2b'])
    parser.add_argument('box', type=int, nargs=4, metavar='PX')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    x,y,right,bottom = args.box
    if not (0 <= x < right <= 2048 and 0 <= y < bottom):
        parser.error('Expected ordered bounds within the 2048 px source sheet')
    source = ROOT / 'public/site-plans' / (args.sheet + '.jpg')
    tf = read('scripts/developer_plans_locked.json')['transforms'][args.sheet]
    image = base64.b64encode(source.read_bytes()).decode('ascii')
    w,h = right-x,bottom-y
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" width="{w*2}" height="{h*2}">',
           f'<image width="2048" height="{1287 if args.sheet.endswith("1b") else 1433}" href="data:image/jpeg;base64,{image}"/>']
    def shape(points, colour, label, closed=True):
        if not points:
            return
        coords = [inv_tf(tf,*p) for p in points]
        xs,ys = zip(*coords)
        if max(xs)<x or min(xs)>right or max(ys)<y or min(ys)>bottom:
            return
        tag = 'polygon' if closed else 'polyline'
        pts = ' '.join(f'{a:.2f},{b:.2f}' for a,b in coords)
        out.append(f'<{tag} points="{pts}" fill="none" stroke="{colour}" stroke-width="1.5"><title>{html.escape(str(label))}</title></{tag}>')
    for file in ('willow-grove-plots','developer-plans'):
        for p in read(f'public/data/{file}.json')['plots']:
            shape(p.get('footprint'), '#ff00ff', p['id'])
    details = read('public/data/site-details.json')
    for g in details['gardens']:
        if g.get('reviewStatus') == 'indicative':
            shape(g['pts'], '#00bfff', g['id'])
    for d in details['driveways']:
        if d.get('bay'):
            shape(d['pts'], '#ff9d00', f"{d.get('plotId')} bay {d['bay']}")
    for r in read('public/data/town-context.json')['roads']:
        shape(r['pts'], '#ff3333', r.get('id',r.get('name')), False)
    out.append('</svg>')
    args.output.write_text('\n'.join(out), encoding='utf-8')


if __name__ == '__main__':
    main()
