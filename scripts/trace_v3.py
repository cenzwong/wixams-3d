"""Centre lines traced on the committed joint Greenway and Cromwell Phase 2 rasters.
Coordinates are in 754x820 and 550x550 previews, before crop. Reuse locked
registration so a later refit moves the lines with the underlying artwork.
"""
from georef_utils import apply_tf

import json
from pathlib import Path

TRACE_FILE = Path(__file__).resolve().parents[1] / 'data-src/digitised/v3_road_traces.json'
TRACES = {r['id']: r['previewPixels'] for r in json.loads(TRACE_FILE.read_text())['roads']}


def retrace(roads, transforms):
    template = next((r for r in roads if r.get("id") == "gv-cross-mid"), None)
    if template and not any(r.get('id') == 'gv-west-link' for r in roads):
        roads.append(dict(template, id="gv-west-link"))
    for road in roads:
        key = road.get('id')
        if key not in TRACES:
            continue
        gw = key.startswith('gv-')
        tf = transforms['greenway_view' if gw else 'taylor_wimpey_ph2']
        sx, sy = (1883/754, 2048/820) if gw else (2048/550, 2048/550)
        road['pts'] = [[round(v, 2) for v in apply_tf(tf, x*sx, y*sy)]
                       for x, y in TRACES[key]]


def trace_flatfords(buildings, transform):
    """Paired roof halves and detached plot 60 on the 1883x2048 joint JPEG.
    The vector matching pass assigned 56 to the road and shifted the sequence.
    Pixel origin of the verification crop is (1200, 1330)."""
    import math
    from georef_utils import polygon_centroid

    roofs = {
        56: [(89,72),(119,86),(98,130),(68,116)],
        57: [(119,86),(149,100),(128,144),(98,130)],
        58: [(185,120),(213,137),(190,180),(162,163)],
        59: [(213,137),(241,154),(218,197),(190,180)],
        60: [(297,245),(315,215),(356,241),(338,271)],
    }
    for b in buildings:
        if not b['id'].startswith('V3-GW-HOPKINS-'):
            continue
        number = int(b['plotNumber'])
        if number not in roofs:
            continue
        fp = [apply_tf(transform, 1200+x, 1330+y) for x, y in roofs[number]]
        x, z = polygon_centroid(fp)
        bearing = math.degrees(math.atan2(fp[1][0]-fp[0][0], fp[0][1]-fp[1][1]))
        b.update(x=round(x, 2), z=round(z, 2),
                 widthM=round(math.dist(fp[0], fp[1]), 2),
                 depthM=round(math.dist(fp[1], fp[2]), 2),
                 orientationDeg=round(bearing % 360, 1),
                 footprint=[[round(v, 2) for v in pt] for pt in fp],
                 sourceLabel='Hopkins Greenway View joint raster, Oct 2025 · roof outline',
                 planningNote='Illustrative roof trace from joint sales plan. Wall lines and boundaries unverified.')
