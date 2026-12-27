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


def trace_hazel_corner(data):
    """1B pixels, checked against 2B ghost roofs and the Phase 1 layout.
    The southern seam is faint on 1B. Use the visible 2B grass edge there.
    """
    from georef_utils import apply_tf, inv_tf
    tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_31_1b"]
    plots = json.loads((DST.parent / "willow-grove-plots.json").read_text())["plots"]
    homes = {p["plotNumber"]: p for p in plots if p["id"] in
             ("V2-BARRATT-470","V2-BARRATT-471","V2-BARRATT-472","V2-BARRATT-473","V2-BARRATT-474", "V2-BARRATT-475", "V2-BARRATT-476")}

    def point(u, v):
        return [round(n, 2) for n in apply_tf(tf, u, v)]

    # Replace the raster fragments including the unassigned duplicate lawn.
    def replaced(q):
        u, v = inv_tf(tf, *q)
        return (1190 < u < 1326 and 987 < v < 1065) or 1325 < u < 1540 and 1015 < v < 1106

    obsolete = {tuple(q) for g in data["gardens"] if g["id"] in
                {"GDN-95","GDN-96","GDN-97","GDN-98","GDN-99","GDN-100"} for q in g["pts"]}
    data["driveways"] = [d for d in data["driveways"] if d.get("id") != "PG-100" and not
                         rc.point_in_poly(*poly_centroid(d["pts"]), [point(*q) for q in
                         [(1404,987),(1437,999),(1418,1054),(1384,1041)]])]
    data["gardens"] = [g for g in data["gardens"] if g["id"] not in
                       {"GDN-95","GDN-96", "GDN-97", "GDN-98", "GDN-99", "GDN-100"}]
    data["fences"] = [f for f in data["fences"] if not (tuple(f["p0"]) in obsolete and tuple(f["p1"]) in obsolete) and not
                      replaced([(a+b)/2 for a,b in zip(f["p0"], f["p1"])])]
    data["patios"] = [p for p in data["patios"] if not replaced(poly_centroid(p["pts"]))]

    # Reuse vertices along each common boundary, including the parking return.
    split, corner, rear = point(1427,1037), point(1418,1054), point(1407,1085)
    # Faded 1B lawn edges constrained by the phase boundary on 2B.
    west, middle, east = point(1195,1026), point(1238,1042), point(1283,1059)
    return1, return2 = point(1259,994), homes["474"]["footprint"][0]
    outlines = {
        "470": [west, point(1152,1010), point(1171,961)],
        "471": [return1, middle, west],
        "472": [east, middle, return1],
        "473": [return2, point(1325,1076), east],
        "474": [corner, rear, point(1401,1104), point(1325,1076)],
        "475": [split, point(1434,1019), point(1438,1013), point(1444,1010),
                point(1451,1010), point(1487,1024)],
        "476": [point(1473,1084), point(1470,1099), rear, corner, split],
    }
    edges = set()
    for number, tail in outlines.items():
        p = homes[number]
        pts = p["footprint"][:2] + tail
        area = abs(sum(x*v-u*z for (x,z),(u,v) in zip(pts, pts[1:]+pts[:1])))/2
        data["gardens"].append(dict(id="GDN-1B-"+number, plotId=p["id"], pts=pts,
            areaM2=round(area, 1), sitePlanId=p["sitePlanId"], tone=int(number)%3,
            aspectDeg=(p["orientationDeg"]+180)%360, aspectDir="SSW" if number<="474" else "WNW",
            geometryNote="Estimated enclosure from 1B and 2B sales plans, including paved areas."))
        for a,b in zip(pts[1:], pts[2:]+pts[:1]):
            key = tuple(sorted(tuple(round(v,1) for v in q) for q in (a,b)))
            if key not in edges:
                edges.add(key)
                data["fences"].append(dict(kind="brick_wall" if number=="475" and a!=pts[1]
                                           else "timber_fence", p0=a, p1=b))

    # Each labelled tandem drive split at its painted divider.
    for number, cross_sections in {
        "470": [((1193,907),(1207,912)), ((1183,934),(1197,939)), ((1171,961),(1186,967))],
        "471": [((1264,933),(1279,939)), ((1253,960),(1269,966)), ((1243,988),(1259,994))],
        "472": [((1279,939),(1296,945)), ((1269,966),(1285,972)), ((1259,994),(1276,1000))],
        "473": [((1355,968),(1371,974)), ((1344,995),(1360,1001)), ((1334,1022),(1350,1028))],
        "474": [((1404,987),(1420,993)), ((1394,1014),(1410,1020)), ((1384,1041),(1400,1047))],
        "475": [((1420,993),(1437,999)), ((1410,1020),(1427,1026)), ((1400,1047),(1418,1054))],
        "476": [((1473,1084),(1470,1099)), ((1501,1093),(1498,1105)), ((1531,1100),(1527,1112))],
    }.items():
        p = homes[number]
        for i, ((a,b),(c,d)) in enumerate(zip(cross_sections,cross_sections[1:])):
            data["driveways"].append(dict(kind="block_paving", plotId=p["id"], bay=i+1,
                sitePlanId=p["sitePlanId"], pts=[point(*q) for q in (a,b,d,c)]))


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
    trace_hazel_corner(data)
    reconcile_traces(data, json.loads((DST.parent / "town-context.json").read_text())["roads"])
    DST.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    counts = data.get("metadata", {}).get("counts", {})
    print(f"Published {DST.relative_to(REPO)} ({DST.stat().st_size / 1024:.1f} KB) — {counts}")


if __name__ == "__main__":
    main()
