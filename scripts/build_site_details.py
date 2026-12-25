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
from trace_v3 import TRACES

REPO = Path(__file__).resolve().parent.parent
SRC = REPO / "data-src" / "digitised" / "site_details_digitised.json"
DST = REPO / "public" / "data" / "site-details.json"


def reconcile_traces(data, roads):
    """Reapply landscape clearance after road revisions, retaining rejected
    features in the digitised source and logging their original indices."""
    segments = []
    for road in roads:
        if road.get('id') not in TRACES:
            continue
        half = rc.road_width_m(road) / 2
        for a, b in zip(road['pts'], road['pts'][1:]):
            segments.append((a, b, half, rc.bbox_pts([a, b], half + 0.35), road['id']))
    rejected = []
    for key in ('trees', 'gardens', 'fences'):
        keep = []
        for index, feature in enumerate(data[key]):
            if key == 'trees':
                points = [(feature['x'], feature['z'])]
            elif key == 'gardens':
                points = [poly_centroid(feature['pts'])]
            else:
                points = [feature['p0'], feature['p1']]
            bbox = rc.bbox_pts(points)
            for a, b, half, bounds, road_id in segments:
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
    counts = data['metadata']['counts']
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
