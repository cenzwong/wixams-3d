#!/usr/bin/env python3
"""
Deterministic road topology QA report for Wixams 3D.

Reads public/data/town-context.json only and writes:
  - docs/road-topology-report.json
  - docs/road-topology-report.md

Reports review candidates only — NOTHING is auto-snapped, because cul-de-sacs,
private drives, and future phased connections are legitimate dead ends.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CTX_PATH = REPO / "public" / "data" / "town-context.json"
OUT_JSON = REPO / "docs" / "road-topology-report.json"
OUT_MD = REPO / "docs" / "road-topology-report.md"

VEH = {
    "trunk", "primary", "secondary", "tertiary", "residential",
    "service", "construction", "planned_primary", "planned_residential",
}
OVERLAP_CAND_CLS = {"residential", "service", "construction", "tertiary"}


def dist_pt_seg(p: tuple[float, float], a: list[float], b: list[float]) -> float:
    ax, az = a[0], a[1]
    bx, bz = b[0], b[1]
    px, pz = p
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    t = 0.0 if l2 == 0.0 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def dist_pt_road(p: tuple[float, float], pts: list[list[float]]) -> float:
    return min(dist_pt_seg(p, pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def road_len(pts: list[list[float]]) -> float:
    return sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))


def sample_pts(pts: list[list[float]], step: float = 2.0) -> list[tuple[float, float]]:
    out: list[tuple[float, float]] = []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        seg_len = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(seg_len / step))
        for k in range(n):
            out.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
    out.append((pts[-1][0], pts[-1][1]))
    return out


def bbox(pts: list[list[float]], pad: float = 0.0) -> tuple[float, float, float, float]:
    xs = [p[0] for p in pts]
    zs = [p[1] for p in pts]
    return (min(xs) - pad, max(xs) + pad, min(zs) - pad, max(zs) + pad)


def road_label(r: dict) -> str:
    return r.get("id") or r.get("name") or f"{r.get('source', 'osm')}:{r.get('cls', 'unknown')}"


def main() -> None:
    ctx = json.load(open(CTX_PATH, encoding="utf-8"))
    roads = ctx.get("roads", [])

    active_future_veh = [
        r for r in roads
        if r.get("cls") in VEH and not r.get("sup") and len(r.get("pts", [])) >= 2
    ]
    plan_veh = [
        r for r in roads
        if r.get("source") in ("developer_site_plan", "masterplan_2025")
        and r.get("cls") in VEH
        and len(r.get("pts", [])) >= 2
    ]

    gaps_gt_10: list[dict] = []
    gaps_2_5_to_10: list[dict] = []

    for r in plan_veh:
        pts = r["pts"]
        for end_idx, end_name in ((0, "start"), (-1, "end")):
            ep = (pts[end_idx][0], pts[end_idx][1])
            best_d = 1e9
            best_r = None
            for o in active_future_veh:
                if o is r:
                    continue
                d = dist_pt_road(ep, o["pts"])
                if d < best_d:
                    best_d = d
                    best_r = o
            if best_r is None:
                continue
            item = {
                "id": r.get("id"),
                "name": r.get("name"),
                "sitePlanId": r.get("sitePlanId") or r.get("source"),
                "cls": r.get("cls"),
                "endpoint": end_name,
                "closedLoop": len(pts) > 2 and pts[0] == pts[-1],
                "xz": [round(ep[0], 1), round(ep[1], 1)],
                "gapM": round(best_d, 1),
                "nearestRoad": road_label(best_r),
            }
            if best_d > 10.0:
                gaps_gt_10.append(item)
            elif best_d >= 2.5:
                gaps_2_5_to_10.append(item)

    gaps_gt_10.sort(key=lambda x: (-x["gapM"], str(x["id"]), x["endpoint"]))
    gaps_2_5_to_10.sort(key=lambda x: (-x["gapM"], str(x["id"]), x["endpoint"]))

    # Superseded OSM roads
    superseded_osm: list[dict] = []
    for r in roads:
        if r.get("source", "osm") == "osm" and r.get("sup"):
            pts = r.get("pts") or []
            superseded_osm.append({
                "name": r.get("name"),
                "cls": r.get("cls"),
                "svc": r.get("svc"),
                "lengthM": round(road_len(pts), 1) if len(pts) >= 2 else 0.0,
                "supersededBy": r["sup"],
                "startXZ": [round(pts[0][0], 1), round(pts[0][1], 1)] if pts else None,
            })
    superseded_osm.sort(key=lambda x: (x["supersededBy"], x["cls"], str(x["name"] or ""), x["startXZ"] or [0, 0]))

    # Partial overlap (30–60%) active OSM roads for manual review
    plan_bb = [(r, bbox(r["pts"], 10.0)) for r in plan_veh]
    partial_overlaps: list[dict] = []
    for r in roads:
        if r.get("source", "osm") != "osm" or r.get("sup") or r.get("cls") not in OVERLAP_CAND_CLS:
            continue
        pts = r.get("pts") or []
        if len(pts) < 2 or road_len(pts) < 8.0:
            continue
        bb = bbox(pts)
        cands = [
            pr for pr, pbb in plan_bb
            if not (bb[1] < pbb[0] or pbb[1] < bb[0] or bb[3] < pbb[2] or pbb[3] < bb[2])
        ]
        if not cands:
            continue
        samples = sample_pts(pts, 2.0)
        hits = 0
        plan_hits: dict[str, int] = {}
        for sp in samples:
            best_d = 1e9
            best_pr = None
            for pr in cands:
                d = dist_pt_road(sp, pr["pts"])
                if d < best_d:
                    best_d = d
                    best_pr = pr
            if best_d <= 6.0 and best_pr is not None:
                hits += 1
                pid = best_pr.get("sitePlanId") or best_pr.get("source") or "masterplan_2025"
                plan_hits[pid] = plan_hits.get(pid, 0) + 1
        frac = hits / len(samples)
        if 0.30 <= frac < 0.60:
            top_pid = sorted(plan_hits.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
            partial_overlaps.append({
                "name": r.get("name"),
                "cls": r.get("cls"),
                "svc": r.get("svc"),
                "lengthM": round(road_len(pts), 1),
                "overlapPct": round(frac * 100.0, 1),
                "nearestPlanId": top_pid,
                "startXZ": [round(pts[0][0], 1), round(pts[0][1], 1)],
            })
    partial_overlaps.sort(key=lambda x: (-x["overlapPct"], x["cls"], str(x["name"] or ""), x["startXZ"]))

    # Service subtag summary
    minor_service_count = sum(
        1 for r in roads
        if r.get("cls") == "service" and r.get("svc") in ("driveway", "parking_aisle", "drive-through")
    )

    report = {
        "disclaimer": (
            "Review candidates only. Nothing is auto-snapped because cul-de-sacs, private drives, "
            "parking courts, and future phased connections are legitimate dead ends. "
            "Verify against approved site plans and independent georeferencing before changing geometry."
        ),
        "summary": {
            "totalRoads": len(roads),
            "planVehicularRoads": len(plan_veh),
            "planVehicularEndpoints": len(plan_veh) * 2,
            "endpointsGt10m": len(gaps_gt_10),
            "endpoints2_5To10m": len(gaps_2_5_to_10),
            "supersededOsmRoads": len(superseded_osm),
            "partialOverlapOsmRoads30To60Pct": len(partial_overlaps),
            "minorServiceRoads": minor_service_count,
        },
        "endpointsGt10m": gaps_gt_10,
        "endpoints2_5To10m": gaps_2_5_to_10,
        "supersededOsmRoads": superseded_osm,
        "partialOverlapOsmRoads": partial_overlaps,
    }
    OUT_JSON.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    s = report["summary"]
    lines = [
        "# Wixams 3D — Road Topology QA Report",
        "",
        f"> **Note:** {report['disclaimer']}",
        "",
        "## Summary",
        "",
        "| Metric | Count |",
        "| --- | ---: |",
        f"| Total road polylines | {s['totalRoads']} |",
        f"| Developer / masterplan vehicular roads | {s['planVehicularRoads']} ({s['planVehicularEndpoints']} endpoints) |",
        f"| Plan endpoints > 10 m from another active vehicular road | {s['endpointsGt10m']} |",
        f"| Plan endpoints 2.5–10 m away (possible seam errors) | {s['endpoints2_5To10m']} |",
        f"| Superseded OSM roads (`sup` flag; retained for Present Day) | {s['supersededOsmRoads']} |",
        f"| Active OSM roads with 30–60% overlap (manual review) | {s['partialOverlapOsmRoads30To60Pct']} |",
        f"| Minor OSM service roads (`driveway` / `parking_aisle` / `drive-through`) | {s['minorServiceRoads']} |",
        "",
        "## (a) Developer / Masterplan Endpoints > 10 m",
        "",
        "| Road ID | Name | Site Plan | Endpoint | Gap (m) | Nearest Active Road | XZ |",
        "| --- | --- | --- | --- | ---: | --- | --- |",
    ]
    for it in gaps_gt_10:
        lines.append(
            f"| `{it['id']}` | {it['name'] or '—'} | `{it['sitePlanId']}` | {it['endpoint'] + (' · closed loop' if it['closedLoop'] else '')} | {it['gapM']} | {it['nearestRoad']} | `{it['xz']}` |"
        )
    lines.extend([
        "",
        "## (b) Developer / Masterplan Endpoints 2.5–10 m",
        "",
        "| Road ID | Name | Site Plan | Endpoint | Gap (m) | Nearest Active Road | XZ |",
        "| --- | --- | --- | --- | ---: | --- | --- |",
    ])
    for it in gaps_2_5_to_10:
        lines.append(
            f"| `{it['id']}` | {it['name'] or '—'} | `{it['sitePlanId']}` | {it['endpoint'] + (' · closed loop' if it['closedLoop'] else '')} | {it['gapM']} | {it['nearestRoad']} | `{it['xz']}` |"
        )
    lines.extend([
        "",
        "## (c) Superseded OSM Roads (hidden in Future Build-out, kept in Present Day)",
        "",
        "| Name | Class | Service Subtag | Length (m) | Superseded By | Start XZ |",
        "| --- | --- | --- | ---: | --- | --- |",
    ])
    for it in superseded_osm:
        lines.append(
            f"| {it['name'] or '—'} | `{it['cls']}` | `{it['svc'] or '—'}` | {it['lengthM']} | `{it['supersededBy']}` | `{it['startXZ']}` |"
        )
    lines.extend([
        "",
        "## (d) Active OSM Roads with 30–60% Overlap (Manual Review)",
        "",
        "| Name | Class | Service Subtag | Length (m) | Overlap % | Nearest Plan | Start XZ |",
        "| --- | --- | --- | ---: | ---: | --- | --- |",
    ])
    for it in partial_overlaps:
        lines.append(
            f"| {it['name'] or '—'} | `{it['cls']}` | `{it['svc'] or '—'}` | {it['lengthM']} | {it['overlapPct']}% | `{it['nearestPlanId']}` | `{it['startXZ']}` |"
        )
    lines.append("")
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(
        f"Road topology QA: {s['endpointsGt10m']} endpoints >10m, "
        f"{s['endpoints2_5To10m']} endpoints 2.5-10m, "
        f"{s['supersededOsmRoads']} superseded OSM roads, "
        f"{s['partialOverlapOsmRoads30To60Pct']} partial-overlap candidates, "
        f"{s['minorServiceRoads']} minor service roads"
    )


if __name__ == "__main__":
    main()
