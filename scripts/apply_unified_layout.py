#!/usr/bin/env python3
"""
Unified Wixams Developer/Planning Layout Merger & OSM Deduplication Pipeline.

Completely independent of the old inaccessible scratch directory and 100%
idempotent on re-runs.

Reads:
  - data-src/digitised/gw_digitised.json             (168 residential units, Tilia & Hopkins)
  - data-src/digitised/other_developers_digitised.json (Abbey SVG, Bellway, TW1/TW2, Vistry 3.2)
  - data-src/digitised/tf_all_locked.json            (validated similarity transforms + check RMSEs)
  - data-src/digitised/dwh_digitised.json            (43 DWH R6-R7 building blocks)
  - data-src/digitised/tf_dwh_locked.json            (locked DWH planning layout transforms)
  - public/data/developer-plans.json                 (existing 6 parcels & 6 Town Centre blocks)
  - public/data/willow-grove-plots.json              (341 Barratt plots, incl. fixed 3.1 2B)
  - public/data/town-context.json                    (OSM base buildings, roads, greens)

Writes:
  - public/data/developer-plans.json                 (ALL 548 developer buildings/blocks + 6 parcels)
  - public/data/town-context.json                    (merged developer roads/greens + OSM `sup` flags)
  - scripts/developer_plans_locked.json              (persisted transforms & summary metadata)

Guarantees:
  - Zero active Future Build-out OSM buildings (`!b.sup`) overlap any digitised
    developer building footprint.
  - Zero OSM buildings are deleted — Present Day mode toggles `osmSupersededGroup`
    back on so Present Day remains 100% authentic OpenStreetMap.
"""

from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import georef_utils as gu

REPO = Path(__file__).resolve().parent.parent
DATA = REPO / "public" / "data"
SCRATCH = Path(os.environ.get("WIXAMS_DIGITISED_DIR") or (REPO / "data-src" / "digitised"))
OBSERVED_DATE = "2026-12-22"

ORIGIN_LAT = 52.08530
ORIGIN_LON = -0.47180
M_PER_LAT = 111268.0
M_PER_LON = 111319.5 * math.cos(math.radians(ORIGIN_LAT))

MANAGED_PLAN_IDS = {
    "v3-tilia-hopkins-greenway-view-2025",
    "v3-abbey-royal-gardens-svg",
    "v4-bellway-brook-meadows-2026",
    "v3-taylor-wimpey-ph1",
    "v3-taylor-wimpey-ph2",
    "v3-vistry-parcel32-archives-2025",
}


def xz_to_ll(x: float, z: float) -> tuple[float, float]:
    return (ORIGIN_LAT - z / M_PER_LAT, ORIGIN_LON + x / M_PER_LON)


def ensure_fields(rec: dict) -> dict:
    cx, cz = float(rec["x"]), float(rec["z"])
    lat, lon = xz_to_ll(cx, cz)
    rec.setdefault("lat", round(lat, 6))
    rec.setdefault("lon", round(lon, 6))
    rec.setdefault("sources", [{
        "label": rec.get("sourceLabel") or f"{rec.get('developer', 'Developer')} site plan",
        "url": rec.get("sourceUrl") or "https://www.wixams.co.uk/buy-a-home/",
        "quality": "developer_first_party" if not rec.get("isProposed") else "official_planning",
        "observedAt": OBSERVED_DATE,
    }])
    rec.setdefault("salesStatus", "unknown")
    rec.setdefault("salesStatusRaw", None)
    rec.setdefault("salesObservedAt", None)
    rec.setdefault("planningObservedAt", OBSERVED_DATE)
    rec.setdefault("constructionObservedAt", None)
    rec.setdefault("lastVerified", OBSERVED_DATE)
    rec.setdefault("isHero", False)
    rec.setdefault("isProposed", False)
    return rec


def main() -> None:
    dp_existing = json.load(open(DATA / "developer-plans.json", encoding="utf-8"))
    wg = json.load(open(DATA / "willow-grove-plots.json", encoding="utf-8"))
    ctx = json.load(open(DATA / "town-context.json", encoding="utf-8"))
    gw = json.load(open(SCRATCH / "gw_digitised.json", encoding="utf-8"))
    other = json.load(open(SCRATCH / "other_developers_digitised.json", encoding="utf-8"))
    all_tfs = json.load(open(SCRATCH / "tf_all_locked.json", encoding="utf-8"))
    dwh_path = SCRATCH / "dwh_digitised.json"
    dwh = json.load(open(dwh_path, encoding="utf-8")) if dwh_path.exists() else {"buildings": []}
    dwh_tf_path = SCRATCH / "tf_dwh_locked.json"
    if dwh_tf_path.exists():
        all_tfs.update(json.load(open(dwh_tf_path, encoding="utf-8")))

    # 1) Build unified developer-plans.json (preserve Town Centre 6 conceptual blocks + all 6 parcels)
    tc_blocks = [p for p in dp_existing["plots"] if p.get("village") == "town-centre"]
    parcels = list(dp_existing["parcels"])
    for p in parcels:
        sid = p.get("sitePlanId")
        if sid == "v3-tilia-hopkins-greenway-view-2025":
            p["plotDigitisationStatus"] = "complete_footprints"
            p["geometryConfidence"] = "developer_illustrative"
            p["note"] = "168 residential units (63 Hopkins + 63 Tilia + 42 Affordable) digitised from official joint vector brochure PDFs (fit RMSE 2.94 m, indep. check RMSE 2.16 m), with roads & Central Garden Square."
        elif sid == "v3-abbey-royal-gardens-svg":
            p["plotDigitisationStatus"] = "complete_footprints"
            p["geometryConfidence"] = "developer_illustrative"
            p["note"] = "151 exact vector building polygons (Phases 1 & 2, ~203 units) extracted from official Abbey SVG 06253-03 + Northern Garden Square (fit RMSE 5.42 m, check RMSE 6.58 m)."
        elif sid == "v4-bellway-brook-meadows-2026":
            p["plotDigitisationStatus"] = "partial_footprints"
            p["geometryConfidence"] = "developer_illustrative"
            p["note"] = "Georeferenced May 2026 Bellway site plan (fit RMSE 0.84 m, check RMSE 1.17 m) with 43 digitised building footprints & Kendal/Beeston/Middleham roads."
        elif sid == "v3-taylor-wimpey-ph2":
            p["plotDigitisationStatus"] = "complete_footprints"
            p["geometryConfidence"] = "developer_illustrative"
            p["note"] = "Taylor Wimpey Cromwell Place Ph 1 (37 footprints) & Ph 2 (77 footprints, fit RMSE 0.32 m, check RMSE 0.60 m) georeferenced with estate roads."
        elif sid == "v3-vistry-parcel32-archives-2025":
            p["plotDigitisationStatus"] = "partial_footprints"
            p["geometryConfidence"] = "developer_illustrative"
            p["note"] = "Official McBains / Vistry 133-home Parcel 3.2 layout (BorBPC65/4/20) with 9 named roads & 125 building footprints (approximate alignment: check RMSE 16.35 m pending council survey)."
        elif sid == "v2-dwh-willow-grove":
            p["plotDigitisationStatus"] = "partial_footprints"
            p["geometryConfidence"] = "verified_approved"
            p["sourceUrl"] = "https://edrms.bedford.gov.uk/OpenDocument.aspx?id=8aC4w938zp7vfLUxnRgbbg%3d%3d&name=20+02603+MAR+V010B.pdf"
            p["note"] = "Official Bedford Borough Council approved planning layouts (20/02603/MAR 0232 D5-P4 R6–R7, 0231 D5-P4 R1a & 23/01616/M73 S73 Overall). R6–R7 fit RMSE 1.96 m, indep. check RMSE 3.71 m; 43 DWH building blocks extracted. Live retail availability on dwh.co.uk remains Incapsula-gated."

    new_dev_buildings = (
        [ensure_fields(b) for b in gw["buildings"]]
        + [ensure_fields(b) for b in other["buildings"]]
        + [ensure_fields(b) for b in dwh.get("buildings", [])]
    )
    # Re-classify Vistry Parcel 3.2 small terracotta roofs (12..24 m² single-plot halves on 1:500 sheet) as Houses
    for b in new_dev_buildings:
        if b.get("sitePlanId") == "v3-vistry-parcel32-archives-2025" and b.get("propertyType") == "Garage":
            b["propertyType"] = "House"
            b["houseType"] = "Parcel 3.2 North House"
            b["storeys"] = 2
            b["heightM"] = 7.6
            b["unitCount"] = 1
    all_dev_plots = new_dev_buildings + [ensure_fields(p) for p in tc_blocks]

    # Ensure unique IDs across ALL developer plots
    seen_ids: set[str] = set()
    deduped_plots: list[dict] = []
    for p in all_dev_plots:
        pid = p["id"]
        if pid in seen_ids:
            continue
        seen_ids.add(pid)
        deduped_plots.append(p)

    by_dev: dict[str, int] = {}
    units_by_plan: dict[str, dict] = {}
    for p in deduped_plots:
        dev = p["developer"]
        by_dev[dev] = by_dev.get(dev, 0) + 1
        sid = p.get("sitePlanId") or "unknown"
        u = units_by_plan.setdefault(sid, {"buildings": 0, "units": 0})
        u["buildings"] += 1
        u["units"] += int(p.get("unitCount", 1) or 0)

    dp_out = {
        "metadata": {
            "title": "Wixams Unified Developer Site Plans — Buildings & Proposed Town Centre",
            "observedAt": OBSERVED_DATE,
            "totalPlots": len(deduped_plots),
            "totalResidentialUnits": sum(int(p.get("unitCount", 1) or 0) for p in deduped_plots if not p.get("isProposed")),
            "osmMatchedCount": sum(1 for p in deduped_plots if p.get("geometryAccuracy") == "osm_footprint_matched"),
            "plannedOnlyCount": sum(1 for p in deduped_plots if p.get("geometryAccuracy") != "osm_footprint_matched"),
            "plotsByDeveloper": by_dev,
            "countsByPlan": units_by_plan,
            "transforms": all_tfs,
        },
        "parcels": parcels,
        "plots": deduped_plots,
    }
    (DATA / "developer-plans.json").write_text(json.dumps(dp_out, separators=(",", ":")), encoding="utf-8")

    # 2) Idempotently update town-context.json roads & greens (strip previous copies from managed plans)
    kept_roads = [
        r for r in ctx["roads"]
        if not (r.get("source") == "developer_site_plan" and (
            r.get("sitePlanId") in MANAGED_PLAN_IDS
            or str(r.get("id", "")).startswith(("gv-", "rg-", "tw2-", "v32-"))
        ))
    ]
    new_roads = list(gw["roads"]) + list(other["roads"])
    ctx["roads"] = kept_roads + new_roads

    # 2b) Idempotently flag OSM vehicular roads superseded by aligned developer/masterplan roads
    #     (NEVER delete OSM roads — Present Day mode shows them again via osmSupersededRoadsGroup).
    VEH = {
        "trunk", "primary", "secondary", "tertiary", "residential",
        "service", "construction", "planned_primary", "planned_residential",
    }
    CAND_CLS = {"residential", "service", "construction", "tertiary"}

    def _dist_pt_seg(p: tuple[float, float], a: list[float], b: list[float]) -> float:
        ax, az = a[0], a[1]
        bx, bz = b[0], b[1]
        px, pz = p
        dx, dz = bx - ax, bz - az
        l2 = dx * dx + dz * dz
        t = 0.0 if l2 == 0.0 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
        return math.hypot(px - (ax + t * dx), pz - (az + t * dz))

    def _road_len(pts: list[list[float]]) -> float:
        return sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))

    def _sample_pts(pts: list[list[float]], step: float = 2.0) -> list[tuple[float, float]]:
        out: list[tuple[float, float]] = []
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            seg_len = math.hypot(b[0] - a[0], b[1] - a[1])
            n = max(1, int(seg_len / step))
            for k in range(n):
                out.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
        out.append((pts[-1][0], pts[-1][1]))
        return out

    def _bbox(pts: list[list[float]], pad: float = 0.0) -> tuple[float, float, float, float]:
        xs = [p[0] for p in pts]
        zs = [p[1] for p in pts]
        return (min(xs) - pad, max(xs) + pad, min(zs) - pad, max(zs) + pad)

    for r in ctx["roads"]:
        if r.get("source", "osm") == "osm":
            r.pop("sup", None)

    plan_roads_bb = [
        (r, _bbox(r["pts"], 10.0))
        for r in ctx["roads"]
        if r.get("source") in ("developer_site_plan", "masterplan_2025")
        and r.get("cls") in VEH
        and len(r.get("pts", [])) >= 2
    ]

    sup_roads_count = 0
    sup_roads_by_plan: dict[str, int] = {}
    for r in ctx["roads"]:
        if r.get("source", "osm") != "osm" or r.get("cls") not in CAND_CLS:
            continue
        pts = r.get("pts") or []
        if len(pts) < 2 or _road_len(pts) < 8.0:
            continue
        bb = _bbox(pts)
        cands = [
            pr for pr, pbb in plan_roads_bb
            if not (bb[1] < pbb[0] or pbb[1] < bb[0] or bb[3] < pbb[2] or pbb[3] < bb[2])
        ]
        if not cands:
            continue
        samples = _sample_pts(pts, 2.0)
        hits = 0
        plan_hits: dict[str, int] = {}
        for sp in samples:
            best_d = 1e9
            best_pr = None
            for pr in cands:
                ppts = pr["pts"]
                d = min(_dist_pt_seg(sp, ppts[i], ppts[i + 1]) for i in range(len(ppts) - 1))
                if d < best_d:
                    best_d = d
                    best_pr = pr
            if best_d <= 6.0 and best_pr is not None:
                hits += 1
                pid = best_pr.get("sitePlanId") or best_pr.get("source") or "masterplan_2025"
                plan_hits[pid] = plan_hits.get(pid, 0) + 1
        if hits / len(samples) >= 0.60 and plan_hits:
            top_pid = sorted(plan_hits.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
            r["sup"] = top_pid
            sup_roads_count += 1
            sup_roads_by_plan[top_pid] = sup_roads_by_plan.get(top_pid, 0) + 1

    print(f"OSM road deduplication: {sup_roads_count} OSM roads tagged `sup` (retained for Present Day); by plan: {sup_roads_by_plan}")

    kept_greens = [
        g for g in ctx["greens"]
        if not (g.get("source") == "developer_site_plan" and g.get("sitePlanId") in MANAGED_PLAN_IDS)
    ]
    new_greens = list(gw["greens"]) + list(other["greens"])
    ctx["greens"] = kept_greens + new_greens

    # 3) Exact OSM building deduplication! NEVER delete OSM buildings — flag with `sup`
    #    so Future Build-out hides superseded OSM while Present Day shows 100% pure OSM!
    for b in ctx["buildings"]:
        b.pop("sup", None)

    # Pre-compute bboxes for fast overlap detection against ALL developer buildings + Barratt plots
    dev_polys = []
    for p in deduped_plots:
        fp = p.get("footprint")
        if fp and len(fp) >= 3:
            xs = [pt[0] for pt in fp]
            zs = [pt[1] for pt in fp]
            dev_polys.append((p.get("sitePlanId") or "dev", fp, min(xs), max(xs), min(zs), max(zs)))
    for p in wg["plots"]:
        if p.get("geometryAccuracy") == "osm_footprint_matched":
            continue  # already excluded from town-context.json
        fp = p.get("footprint")
        if fp and len(fp) >= 3:
            xs = [pt[0] for pt in fp]
            zs = [pt[1] for pt in fp]
            dev_polys.append((p.get("sitePlanId") or "v2-barratt", fp, min(xs), max(xs), min(zs), max(zs)))

    sup_count = 0
    sup_by_plan: dict[str, int] = {}
    for b in ctx["buildings"]:
        bpts = b.get("pts")
        if not bpts or len(bpts) < 3:
            continue
        bx0 = min(pt[0] for pt in bpts)
        bx1 = max(pt[0] for pt in bpts)
        bz0 = min(pt[1] for pt in bpts)
        bz1 = max(pt[1] for pt in bpts)
        for sid, dfp, dx0, dx1, dz0, dz1 in dev_polys:
            if bx1 < dx0 or dx1 < bx0 or bz1 < dz0 or dz1 < bz0:
                continue
            if gu.check_polygon_overlap(bpts, dfp):
                b["sup"] = sid
                sup_count += 1
                sup_by_plan[sid] = sup_by_plan.get(sid, 0) + 1
                break

    # Verify ZERO active Future Build-out OSM buildings overlap ANY digitised developer building!
    remaining_overlaps = 0
    for b in ctx["buildings"]:
        if b.get("sup"):
            continue
        bpts = b.get("pts")
        if not bpts or len(bpts) < 3:
            continue
        bx0 = min(pt[0] for pt in bpts); bx1 = max(pt[0] for pt in bpts)
        bz0 = min(pt[1] for pt in bpts); bz1 = max(pt[1] for pt in bpts)
        for _, dfp, dx0, dx1, dz0, dz1 in dev_polys:
            if bx1 < dx0 or dx1 < bx0 or bz1 < dz0 or dz1 < bz0:
                continue
            if gu.check_polygon_overlap(bpts, dfp):
                remaining_overlaps += 1
                break
    assert remaining_overlaps == 0, f"Found {remaining_overlaps} remaining OSM/developer building overlaps!"

    (DATA / "town-context.json").write_text(json.dumps(ctx, separators=(",", ":")), encoding="utf-8")

    # Persist summary transforms into scripts/developer_plans_locked.json for build_site_plan_inventory.py
    (REPO / "scripts" / "developer_plans_locked.json").write_text(
        json.dumps({"transforms": all_tfs, "countsByPlan": units_by_plan, "supersededOsmByPlan": sup_by_plan}, indent=2),
        encoding="utf-8",
    )

    print(f"Unified developer-plans.json: {len(deduped_plots)} plots/buildings across {len(by_dev)} developers")
    print("  By developer:", by_dev)
    print("  By plan (buildings / units):", units_by_plan)
    print(f"Merged town-context.json: {len(new_roads)} new roads, {len(new_greens)} new parks")
    print(f"OSM deduplication: {sup_count} OSM buildings tagged `sup` (retained for Present Day); remaining active overlaps = {remaining_overlaps}")
    print("  Superseded OSM by plan:", sup_by_plan)


if __name__ == "__main__":
    main()
