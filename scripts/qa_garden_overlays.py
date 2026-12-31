#!/usr/bin/env python3
"""Create source-sheet comparisons of candidate and reviewed garden outlines.

Requires Pillow for cropping the source JPGs. Run after npm run data.
The left panel shows current candidates before review filtering, not a
historical screenshot. The right panel shows the published indicative set.
"""
import base64
import html
import io
import json
from pathlib import Path
import sys

from PIL import Image
from georef_utils import inv_tf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/qa/garden-overlays'
CASES = [
    ('corner-476', 'GDN-1B-476', 'barratt_31_1b', (1450, 1068)),
    ('terrace-470', 'GDN-1B-470', 'barratt_31_1b', (1184, 994)),
    ('shared-481', 'GDN-2B-481', 'barratt_31_2b', (1085, 493)),
]


def read(path):
    return json.loads((ROOT / path).read_text())


def main():
    details = read('public/data/site-details.json')
    plots = read('public/data/willow-grove-plots.json')['plots']
    transforms = read('scripts/developer_plans_locked.json')['transforms']
    OUT.mkdir(parents=True, exist_ok=True)
    for name, target, sheet, (cx, cy) in CASES:
        tf = transforms[sheet]
        source = Image.open(ROOT / 'public/site-plans' / (sheet + '.jpg'))
        for scale_name, width, height in [('detail', 80, 70), ('context', 140, 110)]:
            x, y = cx-width//2, cy-height//2
            crop = source.crop((x, y, x+width, y+height)).convert('RGB')
            buf = io.BytesIO()
            crop.save(buf, format='JPEG', quality=90)
            encoded = base64.b64encode(buf.getvalue()).decode('ascii')
            zoom = 3
            panel_w, panel_h = width*zoom, height*zoom
            gap, header = 16, 38
            total_w, total_h = panel_w*2+gap, panel_h+header+25
            out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="{total_h}" viewBox="0 0 {total_w} {total_h}">',
                   f'<rect width="{total_w}" height="{total_h}" fill="#17232e"/>']
            for side, title in enumerate(('Candidates before filtering', 'Published indicative boundaries')):
                ox = side*(panel_w+gap)
                out.append(f'<text x="{ox+5}" y="25" fill="white" font-family="sans-serif" font-size="15">{title}</text>')
                out.append(f'<svg x="{ox}" y="{header}" width="{panel_w}" height="{panel_h}" viewBox="0 0 {width} {height}" overflow="hidden">')
                out.append(f'<image width="{width}" height="{height}" href="data:image/jpeg;base64,{encoded}"/>')

                def shape(points, colour, label):
                    if not points:
                        return
                    pixels = [inv_tf(tf, *p) for p in points]
                    if max(a for a,b in pixels)<x or min(a for a,b in pixels)>x+width or max(b for a,b in pixels)<y or min(b for a,b in pixels)>y+height:
                        return
                    coords = ' '.join(f'{a-x:.2f},{b-y:.2f}' for a,b in pixels)
                    out.append(f'<polygon points="{coords}" fill="{colour}" fill-opacity=".13" stroke="{colour}" stroke-width=".8"><title>{html.escape(str(label))}</title></polygon>')

                for p in plots:
                    shape(p.get('footprint'), '#ff48e7', p['id'])
                for g in details['gardens']:
                    if side == 1 and g.get('reviewStatus') != 'indicative':
                        continue
                    if g.get('sourceSheet') != sheet+'.jpg':
                        continue
                    shape(g['pts'], '#00dfff' if g.get('reviewStatus') == 'indicative' else '#ff9a30',
                          f"{g['id']} {g.get('reviewStatus')} {g.get('conflict','')}")
                out.append('</svg>')
            out.append(f'<text x="5" y="{total_h-7}" fill="white" font-family="sans-serif" font-size="12">Magenta: roofs · Cyan: indicative · Orange: withheld/unverified · {target}</text></svg>')
            (OUT / f'{name}-{scale_name}.svg').write_text('\n'.join(out))


if __name__ == '__main__':
    main()
