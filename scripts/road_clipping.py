#!/usr/bin/env python3
"""
Pure-Python road corridor clipping and polygon geometry utilities for Wixams 3D.

Zero external dependencies (stdlib only). Replaces whole-road OSM deletion with
verified corridor clipping so surviving OSM approaches, cul-de-sacs, footpaths,
and unmodelled streets are split cleanly at parcel/corridor boundaries while
preserving provenance metadata.
"""

from __future__ import annotations

import math
from typing import Iterable


# Exact carriageway widths from src/scene/townLayer.js (metres)
ROAD_WIDTHS: dict[str, float] = {
    "trunk": 11.5,
    "primary": 9.2,
    "secondary": 8.0,
    "tertiary": 6.8,
    "residential": 5.5,
    "service": 3.5,
    "planned_primary": 7.4,
    "planned_residential": 5.2,
}
MINOR_SERVICE_TYPES = {"driveway", "parking_aisle", "drive-through"}
MINOR_SERVICE_WIDTH = 2.6
KERB_TOTAL_EXTRA = 2.4  # 1.2 m each side in townLayer.js


def road_width_m(road: dict) -> float | None:
    cls = road.get("cls")
    if cls == "service" and road.get("svc") in MINOR_SERVICE_TYPES:
        return MINOR_SERVICE_WIDTH
    return ROAD_WIDTHS.get(cls)


def dist_pt_seg(px: float, pz: float, a: list[float] | tuple[float, float], b: list[float] | tuple[float, float]) -> float:
    ax, az = a[0], a[1]
    bx, bz = b[0], b[1]
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    t = 0.0 if l2 == 0.0 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def polyline_length(pts: list[list[float]]) -> float:
    return sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))


def bbox_pts(pts: Iterable[Iterable[float]], pad: float = 0.0) -> tuple[float, float, float, float]:
    xs: list[float] = []
    zs: list[float] = []
    for p in pts:
        xs.append(float(p[0]))
        zs.append(float(p[1]))
    return (min(xs) - pad, max(xs) + pad, min(zs) - pad, max(zs) + pad)


def bboxes_overlap(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> bool:
    return not (a[1] < b[0] or b[1] < a[0] or a[3] < b[2] or b[3] < a[2])


def point_in_poly(px: float, pz: float, poly: list[list[float]]) -> bool:
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, zi = poly[i][0], poly[i][1]
        xj, zj = poly[j][0], poly[j][1]
        if (zi > pz) != (zj > pz):
            x_int = (xj - xi) * (pz - zi) / ((zj - zi) or 1e-12) + xi
            if px < x_int:
                inside = not inside
        j = i
    return inside


def polygon_area(poly: list[list[float]]) -> float:
    if len(poly) < 3:
        return 0.0
    ring = poly[:-1] if len(poly) > 2 and poly[0] == poly[-1] else poly
    n = len(ring)
    s = 0.0
    for i in range(n):
        x0, z0 = ring[i][0], ring[i][1]
        x1, z1 = ring[(i + 1) % n][0], ring[(i + 1) % n][1]
        s += x0 * z1 - x1 * z0
    return abs(s) * 0.5


def polygon_signed_area(poly: list[tuple[float, float]]) -> float:
    n = len(poly)
    s = 0.0
    for i in range(n):
        x0, z0 = poly[i]
        x1, z1 = poly[(i + 1) % n]
        s += x0 * z1 - x1 * z0
    return s * 0.5


def _ensure_ccw(poly: list[tuple[float, float]]) -> list[tuple[float, float]]:
    return poly if polygon_signed_area(poly) >= 0 else list(reversed(poly))


def _is_convex(poly: list[tuple[float, float]]) -> bool:
    n = len(poly)
    if n < 3:
        return False
    sign = 0
    for i in range(n):
        ax, az = poly[i]
        bx, bz = poly[(i + 1) % n]
        cx, cz = poly[(i + 2) % n]
        cross = (bx - ax) * (cz - az) - (bz - az) * (cx - ax)
        if abs(cross) < 1e-9:
            continue
        cur = 1 if cross > 0 else -1
        if sign == 0:
            sign = cur
        elif sign != cur:
            return False
    return True


def _sutherland_hodgman(subject: list[tuple[float, float]], clip: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Exact intersection of two convex CCW polygons."""
    out = list(subject)
    cn = len(clip)
    for i in range(cn):
        if not out:
            return []
        a = clip[i]
        b = clip[(i + 1) % cn]
        ex, ez = b[0] - a[0], b[1] - a[1]

        def inside(p: tuple[float, float]) -> bool:
            return ex * (p[1] - a[1]) - ez * (p[0] - a[0]) >= -1e-9

        def intersect(p1: tuple[float, float], p2: tuple[float, float]) -> tuple[float, float]:
            dx, dz = p2[0] - p1[0], p2[1] - p1[1]
            denom = ex * dz - ez * dx
            if abs(denom) < 1e-12:
                return p2
            t = ((p1[0] - a[0]) * ez - (p1[1] - a[1]) * ex) / (-denom)
            # Recompute cleanly: p1 + t*(p2-p1) satisfies cross(b-a, p-a)=0
            num = ex * (p1[1] - a[1]) - ez * (p1[0] - a[0])
            den = ez * dx - ex * dz
            u = 0.0 if abs(den) < 1e-12 else num / den
            return (p1[0] + u * dx, p1[1] + u * dz)

        inp = out
        out = []
        s = inp[-1]
        for e in inp:
            if inside(e):
                if not inside(s):
                    out.append(intersect(s, e))
                out.append(e)
            elif inside(s):
                out.append(intersect(s, e))
            s = e
    return out


def polygon_intersection_area(poly_a: list[list[float]], poly_b: list[list[float]]) -> float:
    """
    Compute polygon intersection area in m^2.
    Uses exact Sutherland-Hodgman for convex pairs (covers >99% of building footprints)
    and falls back to a deterministic 0.25 m grid integral for concave polygons.
    """
    ra = [(float(p[0]), float(p[1])) for p in (poly_a[:-1] if len(poly_a) > 2 and poly_a[0] == poly_a[-1] else poly_a)]
    rb = [(float(p[0]), float(p[1])) for p in (poly_b[:-1] if len(poly_b) > 2 and poly_b[0] == poly_b[-1] else poly_b)]
    if len(ra) < 3 or len(rb) < 3:
        return 0.0
    ba = bbox_pts(ra)
    bb = bbox_pts(rb)
    if not bboxes_overlap(ba, bb):
        return 0.0

    ra = _ensure_ccw(ra)
    rb = _ensure_ccw(rb)
    if _is_convex(ra) and _is_convex(rb):
        inter = _sutherland_hodgman(ra, rb)
        if len(inter) < 3:
            return 0.0
        return abs(polygon_signed_area(inter))

    # Deterministic fine-grid fallback for concave footprints
    ox0 = max(ba[0], bb[0])
    ox1 = min(ba[1], bb[1])
    oz0 = max(ba[2], bb[2])
    oz1 = min(ba[3], bb[3])
    if ox1 <= ox0 or oz1 <= oz0:
        return 0.0
    step = max(0.25, max(ox1 - ox0, oz1 - oz0) / 48.0)
    pa_l = [[p[0], p[1]] for p in ra]
    pb_l = [[p[0], p[1]] for p in rb]
    hits = 0
    x = ox0 + step * 0.5
    while x < ox1:
        z = oz0 + step * 0.5
        while z < oz1:
            if point_in_poly(x, z, pa_l) and point_in_poly(x, z, pb_l):
                hits += 1
            z += step
        x += step
    return hits * step * step


def seg_intersects_seg(
    a: list[float] | tuple[float, float],
    b: list[float] | tuple[float, float],
    c: list[float] | tuple[float, float],
    d: list[float] | tuple[float, float],
) -> bool:
    def ccw(p1, p2, p3):
        return (p3[1] - p1[1]) * (p2[0] - p1[0]) > (p2[1] - p1[1]) * (p3[0] - p1[0])
    return ccw(a, c, d) != ccw(b, c, d) and ccw(a, b, c) != ccw(a, b, d)


def min_dist_seg_to_seg(
    a: list[float] | tuple[float, float],
    b: list[float] | tuple[float, float],
    c: list[float] | tuple[float, float],
    d: list[float] | tuple[float, float],
) -> float:
    if seg_intersects_seg(a, b, c, d):
        return 0.0
    return min(
        dist_pt_seg(a[0], a[1], c, d),
        dist_pt_seg(b[0], b[1], c, d),
        dist_pt_seg(c[0], c[1], a, b),
        dist_pt_seg(d[0], d[1], a, b),
    )


def _simplify_collinear(pts: list[tuple[float, float]], eps_m: float = 0.08) -> list[list[float]]:
    if len(pts) <= 2:
        return [[round(p[0], 1), round(p[1], 1)] for p in pts]
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        d = dist_pt_seg(pts[i][0], pts[i][1], out[-1], pts[i + 1])
        if d > eps_m:
            out.append(pts[i])
    out.append(pts[-1])
    # Deduplicate consecutive identical rounded coords
    res: list[list[float]] = []
    for p in out:
        rp = [round(p[0], 1), round(p[1], 1)]
        if not res or res[-1] != rp:
            res.append(rp)
    return res


def clip_osm_road(
    road: dict,
    coverage_polys: list[tuple[str, list[list[float]], tuple[float, float, float, float]]],
    plan_roads_bb: list[tuple[dict, tuple[float, float, float, float]]],
    *,
    osm_index: int,
    step_m: float = 1.0,
    min_keep_len_m: float = 3.0,
    corridor_pad_m: float = 8.0,
    construction_corridor_m: float = 14.0,
) -> tuple[list[dict], dict | None]:
    """
    Clip an OSM polyline against verified parcel coverage polygons and matched
    developer/masterplan road corridors instead of deleting the whole road.

    Returns (surviving_segments, clip_audit_record_or_None).
    """
    pts = road.get("pts") or []
    cls = road.get("cls")
    if len(pts) < 2:
        return [], None

    bb = bbox_pts(pts, 1.0)
    # Candidate coverage polygons & plan roads
    cov_cands = [
        (pid, poly)
        for pid, poly, pbb in coverage_polys
        if bboxes_overlap(bb, pbb)
    ]
    pr_cands = [
        pr
        for pr, pbb in plan_roads_bb
        if bboxes_overlap(bb, pbb)
    ]
    if not cov_cands and not pr_cands:
        return [road], None

    # Discretise polyline at step_m resolution and classify each sample
    samples: list[tuple[float, float, bool]] = []
    cut_reasons: set[str] = set()
    corridor_thresh = construction_corridor_m if cls == "construction" else corridor_pad_m

    orig_len = polyline_length(pts)

    def is_cut(x: float, z: float, oux: float, ouz: float) -> bool:
        # Cut inside verified parcel coverage ONLY for non-arterial OSM roads
        if cls in ("residential", "service", "construction", "path"):
            for pid, poly in cov_cands:
                if point_in_poly(x, z, poly):
                    cut_reasons.add(f"coverage:{pid}")
                    return True
        # Cut within matched developer/masterplan vehicular corridor
        if cls in ("residential", "service", "construction", "tertiary"):
            for pr in pr_cands:
                p_pts = pr["pts"]
                for k in range(len(p_pts) - 1):
                    pa, pb = p_pts[k], p_pts[k + 1]
                    if dist_pt_seg(x, z, pa, pb) <= corridor_thresh:
                        if cls != "construction" and orig_len >= 120.0 and pr.get("cls") == "planned_primary" and pr.get("source") != "masterplan_2025":
                            pdx = float(pb[0]) - float(pa[0])
                            pdz = float(pb[1]) - float(pa[1])
                            plen = math.hypot(pdx, pdz)
                            if plen > 1e-6:
                                pux, puz = pdx / plen, pdz / plen
                                if abs(oux * pux + ouz * puz) < 0.55:
                                    continue
                        cut_reasons.add(f"corridor:{pr.get('id') or pr.get('sitePlanId') or 'plan'}")
                        return True
        return False

    last_oux, last_ouz = 1.0, 0.0
    for i in range(len(pts) - 1):
        ax, az = float(pts[i][0]), float(pts[i][1])
        bx, bz = float(pts[i + 1][0]), float(pts[i + 1][1])
        seg_len = math.hypot(bx - ax, bz - az)
        if seg_len > 1e-6:
            oux, ouz = (bx - ax) / seg_len, (bz - az) / seg_len
            last_oux, last_ouz = oux, ouz
        else:
            oux, ouz = last_oux, last_ouz
        n = max(1, int(math.ceil(seg_len / step_m)))
        for k in range(n):
            t = k / n
            x = ax + (bx - ax) * t
            z = az + (bz - az) * t
            samples.append((x, z, is_cut(x, z, oux, ouz)))
    lx, lz = float(pts[-1][0]), float(pts[-1][1])
    samples.append((lx, lz, is_cut(lx, lz, last_oux, last_ouz)))

    # If nothing cut, return original untouched
    if not any(flag for _, _, flag in samples):
        return [road], None
    # Build contiguous surviving spans
    spans: list[list[tuple[float, float]]] = []
    cur: list[tuple[float, float]] = []
    for x, z, cut in samples:
        if not cut:
            cur.append((x, z))
        else:
            if len(cur) >= 2:
                spans.append(cur)
            cur = []
    if len(cur) >= 2:
        spans.append(cur)

    kept_roads: list[dict] = []
    kept_len = 0.0
    for si, span in enumerate(spans):
        simp = _simplify_collinear(span, eps_m=0.10)
        if len(simp) < 2:
            continue
        slen = polyline_length(simp)
        if slen < min_keep_len_m:
            continue
        seg = dict(road)
        seg["pts"] = simp
        seg["clippedFrom"] = f"osm:{osm_index}"
        if len(spans) > 1:
            seg["clipPart"] = si
        kept_roads.append(seg)
        kept_len += slen

    audit = {
        "osmIndex": osm_index,
        "name": road.get("name"),
        "cls": cls,
        "svc": road.get("svc"),
        "originalLengthM": round(orig_len, 1),
        "keptLengthM": round(kept_len, 1),
        "removedLengthM": round(max(0.0, orig_len - kept_len), 1),
        "keptParts": len(kept_roads),
        "fullyRemoved": len(kept_roads) == 0,
        "reasons": sorted(cut_reasons),
    }
    return kept_roads, audit
