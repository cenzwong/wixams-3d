#!/usr/bin/env python3
"""
Deterministic publisher for Wixams site-plan garden & landscape details.
Reads data-src/digitised/site_details_digitised.json and writes compact
public/data/site-details.json.
"""

from __future__ import annotations

import json
from pathlib import Path

from digitise_site_details import poly_centroid
import road_clipping as rc
from collections import defaultdict

REPO = Path(__file__).resolve().parent.parent
SRC = REPO / "data-src" / "digitised" / "site_details_digitised.json"
DST = REPO / "public" / "data" / "site-details.json"


def reconcile_traces(data, roads):
    """Reapply landscape clearance after road revisions, retaining rejected
    features in the digitised source and logging their original indices."""
    def cells(bb):
        for i in range(int(bb[0]//32), int(bb[1]//32)+1):
            for j in range(int(bb[2]//32), int(bb[3]//32)+1):
                yield i, j

    segments = defaultdict(list)
    for road in roads:
        half = (rc.road_width_m(road) or 0) / 2
        if not half:
            continue
        for a, b in zip(road['pts'], road['pts'][1:]):
            bounds = rc.bbox_pts([a, b], half + 0.35)
            for cell in cells(bounds):
                segments[cell].append((a, b, half, bounds, road.get('id') or road.get('name') or 'osm'))
    plots = json.loads((DST.parent / 'willow-grove-plots.json').read_text())['plots']
    frontage = [p for p in plots if p['id'] in ('V2-BARRATT-475','V2-BARRATT-476')]
    buildings = [p['footprint'] for p in frontage]
    buildings += [p['footprint'] for p in json.loads((DST.parent / 'developer-plans.json').read_text())['plots'] if p.get('footprint')]
    buildings += [b['pts'] for b in json.loads((DST.parent / 'town-context.json').read_text())['buildings']]
    bounds_list = [(rc.bbox_pts(poly), poly) for poly in buildings]
    rejected = []
    displaced = []
    for key in ('trees', 'gardens', 'fences', 'patios', 'driveways'):
        keep = []
        for index, feature in enumerate(data[key]):
            if key == 'trees':
                points = [(feature['x'], feature['z'])]
            elif key != 'fences':
                points = [poly_centroid(feature['pts'])]
            else:
                points = [feature['p0'], feature['p1']]
            # The two Alder Street entrances are open on the 1B plan.
            # Raster garden outlines here include false front fences.
            if key == 'fences':
                x,z = [(a+b)/2 for a,b in zip(*points)]
                if any(3.8 < (x-p['x'])*0.9563+(z-p['z'])*0.2924 < 10
                       and abs((z-p['z'])*0.9563-(x-p['x'])*0.2924) < 2.1 for p in frontage):
                    displaced.append([key,index])
                    continue
            bbox = rc.bbox_pts(points)
            if len(points) == 1 and any(rc.bboxes_overlap(bbox, bb) and rc.point_in_poly(*points[0], poly)
                                        for bb, poly in bounds_list):
                displaced.append([key, index])
                continue
            for a, b, half, bounds, road_id in (item for cell in cells(bbox) for item in segments.get(cell, ())):
                if not rc.bboxes_overlap(bbox, bounds):
                    continue
                distance = (rc.dist_pt_seg(*points[0], a, b) if len(points) == 1
                            else rc.min_dist_seg_to_seg(*points, a, b))
                if distance < half + (0.35 if key == 'trees' else 0):
                    rejected.append([key, index, road_id])
                    break
            else:
                keep.append(feature)
        data[key] = keep
        data['metadata']['counts'][key] = len(keep)
    data['metadata']['buildingConflictsBySourceIndex'] = displaced
    paths = []
    for index, path in enumerate(data['footpaths']):
        pts = path['pts']
        if any(rc.bboxes_overlap(rc.bbox_pts([a,b], 0.1), bb)
               and any(rc.min_dist_seg_to_seg(a,b,c,d) < 0.1 for c,d in zip(poly, poly[1:]+poly[:1]))
               for a,b in zip(pts, pts[1:]) for bb,poly in bounds_list):
            displaced.append(['footpaths', index])
        else:
            paths.append(path)
    data['footpaths'] = paths
    counts = data['metadata']['counts']
    counts['footpaths'] = len(paths)
    counts['matchedPlotGardens'] = sum(bool(g.get('plotId')) for g in data['gardens'])
    counts['brickWalls'] = sum(f['kind'] == 'brick_wall' for f in data['fences'])
    data['metadata']['roadConflictsBySourceIndex'] = rejected


def main() -> None:
    if not SRC.exists():
        raise FileNotFoundError(f"Missing canonical site details source: {SRC}")
    data = json.loads(SRC.read_text(encoding="utf-8"))
    reconcile_traces(data, json.loads((DST.parent / "town-context.json").read_text())["roads"])
    DST.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    counts = data.get("metadata", {}).get("counts", {})
    print(f"Published {DST.relative_to(REPO)} ({DST.stat().st_size / 1024:.1f} KB) — {counts}")


if __name__ == "__main__":
    main()
