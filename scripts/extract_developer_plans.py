#!/usr/bin/env python3
"""
Builds honest, source-grounded developer parcel outlines, GCP-transformed road
polylines, and Proposed Town Centre conceptual massing for Wixams 3D.

Synthetic house rows (row_plots) have been removed per the Product Vision &
Engineering Steering principle: never fabricate plausible-looking buildings to
hide incomplete developer site-plan digitisation.

Outputs:
  - scripts/developer_plans.json
  - cleaned scripts/masterplan_roads.json (retains verified Barratt 3.1 + Station Quarter)
"""

from __future__ import annotations

import json
import math
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT_JSON = REPO / "scripts" / "developer_plans.json"
MP_PATH = REPO / "scripts" / "masterplan_roads.json"
OBSERVED_DATE = "2026-12-22"


def fit_similarity(src_pts, dst_pts):
    n = len(src_pts)
    msx = sum(p[0] for p in src_pts) / n
    msy = sum(p[1] for p in src_pts) / n
    mdx = sum(p[0] for p in dst_pts) / n
    mdy = sum(p[1] for p in dst_pts) / n
    a_num = b_num = den = 0.0
    for (sx, sy), (dx, dy) in zip(src_pts, dst_pts):
        xs, ys = sx - msx, sy - msy
        xd, yd = dx - mdx, dy - mdy
        a_num += xs * xd + ys * yd
        b_num += xs * yd - ys * xd
        den += xs * xs + ys * ys
    a, b = a_num / den, b_num / den
    tx = mdx - (a * msx - b * msy)
    ty = mdy - (b * msx + a * msy)
    errs = [
        math.hypot((a * sx - b * sy + tx) - dx, (b * sx + a * sy + ty) - dy)
        for (sx, sy), (dx, dy) in zip(src_pts, dst_pts)
    ]
    return {
        "a": round(a, 6),
        "b": round(b, 6),
        "tx": round(tx, 3),
        "ty": round(ty, 3),
        "scale": round(math.hypot(a, b), 6),
        "rotationDeg": round(math.degrees(math.atan2(b, a)), 2),
        "rmseM": round(math.sqrt(sum(e * e for e in errs) / n), 2),
        "gcpCount": n,
    }


def apply_tf(tf: dict, u: float, v: float) -> tuple[float, float]:
    return (tf["a"] * u - tf["b"] * v + tf["tx"], tf["b"] * u + tf["a"] * v + tf["ty"])


def rpt(p: tuple[float, float], dec: int = 1) -> list[float]:
    return [round(p[0], dec), round(p[1], dec)]


def oriented_rect(cx: float, cz: float, w: float, d: float, bearing_deg: float) -> list[list[float]]:
    rad = math.radians(bearing_deg)
    fx, fz = math.sin(rad), -math.cos(rad)
    rx, rz = math.cos(rad), math.sin(rad)
    hw, hd = w * 0.5, d * 0.5
    return [
        [round(cx - rx * hw - fx * hd, 2), round(cz - rz * hw - fz * hd, 2)],
        [round(cx + rx * hw - fx * hd, 2), round(cz + rz * hw - fz * hd, 2)],
        [round(cx + rx * hw + fx * hd, 2), round(cz + rz * hw + fz * hd, 2)],
        [round(cx - rx * hw + fx * hd, 2), round(cz - rz * hw + fz * hd, 2)],
    ]


def make_parcel(
    pid: str,
    name: str,
    developer: str,
    development_name: str,
    village: str,
    status: str,
    note: str,
    pts: list[tuple[float, float]],
    source_url: str,
    *,
    site_plan_id: str,
    geometry_confidence: str,
    plot_digitisation_status: str = "pending_digitisation",
    is_proposed: bool = False,
) -> dict:
    closed = list(pts)
    if closed[0] != closed[-1]:
        closed.append(closed[0])
    return {
        "id": pid,
        "name": name,
        "developer": developer,
        "developmentName": development_name,
        "village": village,
        "status": status,
        "note": note,
        "isProposed": is_proposed,
        "sitePlanId": site_plan_id,
        "geometryConfidence": geometry_confidence,
        "plotDigitisationStatus": plot_digitisation_status,
        "sourceUrl": source_url,
        "pts": [rpt(p, 1) for p in closed],
    }


def main() -> None:
    roads: list[dict] = []
    greens: list[dict] = []
    plots: list[dict] = []
    parcels: list[dict] = []
    transforms: dict[str, dict] = {}

    def add_px_road(
        rid: str,
        tf: dict,
        px_pts: list[tuple[float, float]],
        cls: str,
        *,
        source: str = "developer_site_plan",
        status: str = "in_build",
        geometry_confidence: str = "developer_illustrative",
        planning_status: str | None = None,
        name: str | None = None,
        source_label: str | None = None,
        source_url: str | None = None,
        site_plan_id: str | None = None,
    ) -> None:
        rec: dict = {
            "id": rid,
            "pts": [rpt(apply_tf(tf, x, y), 1) for x, y in px_pts],
            "cls": cls,
            "source": source,
            "status": status,
            "geometryConfidence": geometry_confidence,
        }
        if planning_status:
            rec["planningStatus"] = planning_status
        if name:
            rec["name"] = name
        if source_label:
            rec["sourceLabel"] = source_label
        if source_url:
            rec["sourceUrl"] = source_url
        if site_plan_id:
            rec["sitePlanId"] = site_plan_id
        roads.append(rec)

    # =========================================================================
    # PARCEL BOUNDARIES ONLY (no synthetic row_plots — plot digitisation pending)
    # =========================================================================

    # 1) Greenway View — Tilia Homes & Hopkins Homes (V3 SW J-curve)
    gw_url = "https://www.hopkinshomes.co.uk/developments/bedfordshire/wixams/hopkins-homes-at-wixams/"
    parcels.append(make_parcel(
        "parcel-greenway-view",
        "Greenway View",
        "Tilia & Hopkins",
        "Greenway View",
        "v3-cromwell-place",
        "reserved_matters_approved",
        "168-home joint development by Hopkins Homes and Tilia Homes (Oct 2025 site plan). Parcel outline only — plot-level footprints are pending digitisation from the official site plans.",
        [(-678, -135), (-518, -116), (-530, -36), (-542, 24), (-518, 118), (-442, 272), (-522, 326), (-668, 200), (-740, 14), (-712, -48)],
        gw_url,
        site_plan_id="v3-tilia-hopkins-greenway-view-2025",
        geometry_confidence="inferred_schematic",
    ))

    # 2) Taylor Wimpey — Cromwell Place Phase 1 & Phase 2 (V3 NE)
    tw_url = "https://www.taylorwimpey.co.uk/new-homes/wixams/cromwell-place-at-wixams"
    parcels.append(make_parcel(
        "parcel-cromwell-place-tw",
        "Cromwell Place (TW)",
        "Taylor Wimpey",
        "Cromwell Place",
        "v3-cromwell-place",
        "reserved_matters_approved",
        "Taylor Wimpey Cromwell Place Phase 1 & 2. Built homes render from OpenStreetMap; unbuilt plot footprints are pending georeferencing & digitisation from the official site plans.",
        [(-386, -284), (-348, -372), (-332, -468), (-360, -605), (-272, -674), (-212, -606), (-205, -340), (-212, -242)],
        tw_url,
        site_plan_id="v3-taylor-wimpey-ph2",
        geometry_confidence="inferred_schematic",
    ))

    # 3) Abbey New Homes — Royal Gardens (V3 NW)
    ab_url = "https://www.abbeynewhomes.co.uk/developments/royal-gardens/"
    parcels.append(make_parcel(
        "parcel-royal-gardens",
        "Royal Gardens",
        "Abbey New Homes",
        "Royal Gardens",
        "v3-cromwell-place",
        "reserved_matters_approved",
        "Abbey New Homes Royal Gardens. Existing buildings render from OpenStreetMap; vector plot digitisation from official SVG 06253-03 is pending.",
        [(-582, -206), (-550, -352), (-542, -440), (-456, -470), (-346, -372), (-408, -226), (-452, -152), (-492, -158)],
        ab_url,
        site_plan_id="v3-abbey-royal-gardens-svg",
        geometry_confidence="inferred_schematic",
    ))

    # 4) Vistry Group / Amplius — Parcel 3.2 North (V3 NW)
    v_url = "https://bedsarchivescat.bedford.gov.uk/Details/archive/110813735"
    parcels.append(make_parcel(
        "parcel-vistry-32",
        "Parcel 3.2 (Vistry / Amplius)",
        "Vistry / Amplius",
        "Parcel 3.2 North",
        "v3-cromwell-place",
        "reserved_matters_approved",
        "133-home Parcel 3.2 layout (Bedfordshire Archives BorBPC65/4/20 a–d, Nov 2025). Parcel outline only — plot & road digitisation from archive PDFs is pending.",
        [(-482, -476), (-352, -456), (-372, -606), (-502, -624)],
        v_url,
        site_plan_id="v3-vistry-parcel32-archives-2025",
        geometry_confidence="inferred_schematic",
    ))

    # 5) Bellway Homes — Brook Meadows (V4 West) — GCP-fitted road network retained (NO synthetic houses)
    bm_url = "https://www.bellway.co.uk/new-homes/northern-home-counties/brook-meadows"
    bm_label = "Bellway Homes — Brook Meadows site plan (May 2026)"
    bm_src = [
        (1205, 430), (1210, 1525), (1275, 1980), (765, 1600), (1345, 2145),
    ]
    bm_dst = [
        (-878.0, -134.0), (-881.2, 4.2), (-871.2, 45.7), (-944.5, 16.8), (-855.9, 88.8),
    ]
    tf_bm = fit_similarity(bm_src, bm_dst)
    transforms["bellway_brook_meadows"] = {
        **tf_bm,
        "method": "2D similarity fit to 5 OSM Meadow Rd / construction road junctions (no manual offset)",
    }

    add_px_road(
        "bm-kendal-drive", tf_bm,
        [(1210, 1525), (765, 1600), (410, 1550), (340, 1280), (420, 880), (540, 720), (880, 700), (1180, 720)],
        "residential",
        name="Kendal Drive",
        source_label=bm_label,
        source_url=bm_url,
        site_plan_id="v4-bellway-brook-meadows-2026",
    )
    add_px_road(
        "bm-beeston-way", tf_bm,
        [(765, 1600), (770, 1180), (780, 780), (1160, 500)],
        "residential",
        name="Beeston Way",
        source_label=bm_label,
        source_url=bm_url,
        site_plan_id="v4-bellway-brook-meadows-2026",
    )
    add_px_road(
        "bm-middleham-road", tf_bm,
        [(1275, 1980), (960, 2040), (720, 2240), (620, 2060), (560, 1740), (765, 1600)],
        "residential",
        name="Middleham Road",
        source_label=bm_label,
        source_url=bm_url,
        site_plan_id="v4-bellway-brook-meadows-2026",
    )

    parcels.append(make_parcel(
        "parcel-brook-meadows",
        "Brook Meadows",
        "Bellway Homes",
        "Brook Meadows",
        "v4-harrowden-green",
        "reserved_matters_approved",
        "111-home Bellway development off Meadow Road (May 2026 site plan). Roads aligned via 5-point OSM similarity fit (RMSE 9.14 m); plot-level footprints are pending digitisation.",
        [apply_tf(tf_bm, x, y) for x, y in [(620, 460), (1200, 460), (1260, 1520), (1430, 2190), (760, 2480), (310, 1660), (360, 760)]],
        bm_url,
        site_plan_id="v4-bellway-brook-meadows-2026",
        geometry_confidence="developer_illustrative",
    ))

    # 6) David Wilson Homes — Willow Grove (V2) — parcel outline only pending site-plan capture
    dwh_url = "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/"
    parcels.append(make_parcel(
        "parcel-dwh-willow-grove",
        "Willow Grove (DWH)",
        "David Wilson Homes",
        "Willow Grove",
        "v2-willow-grove",
        "reserved_matters_approved",
        "David Wilson Homes parcels in Willow Grove (Village 2). Existing homes render from OpenStreetMap; official DWH site plan & plot schedule are pending manual capture.",
        [(24, -18), (64, -14), (166, 112), (146, 138), (74, 96), (26, 26)],
        dwh_url,
        site_plan_id="v2-dwh-willow-grove",
        geometry_confidence="missing",
        plot_digitisation_status="missing_plan",
    ))

    # =========================================================================
    # PROPOSED WIXAMS TOWN CENTRE (26/00991/REM) — conceptual massing only
    # =========================================================================
    tc_url = "https://www.wixams.town/2026/07/town-centre-open-spaces-applications-details/"
    tc_label = "Wixams Town Centre Masterplan (26/00991/REM, May 2026)"
    tc_note = (
        "PROPOSED — NOT BUILT. Conceptual massing from 2026 reserved-matters application "
        "(26/00991/REM / CB/26/01666/RM), aligned via 4-point similarity fit (RMSE 10.34 m). "
        "Do not treat as constructed or finally approved."
    )

    tc_src = [(118, 232), (190, 270), (560, 275), (802, 278)]
    tc_dst = [(-487.0, -155.6), (-450.3, -150.2), (-270.0, -82.0), (-135.0, -35.0)]
    tf_tc = fit_similarity(tc_src, tc_dst)
    transforms["town_centre_26_00991"] = {
        **tf_tc,
        "method": "2D similarity fit to Willow Grove Primary School roundabout (967781830), SE entrance, and Cedarwood Circle",
    }

    tc_buildings = [
        ("TC-GP-SURGERY", "GP Surgery", "Healthcare", 2, 7.2, 26.0, 20.0, 156, 355),
        ("TC-NURSERY", "Day Nursery", "Education", 2, 7.4, 21.0, 18.0, 224, 355),
        ("TC-RETAIL-A", "Retail Units (Block A)", "Retail", 2, 6.2, 16.0, 30.0, 286, 358),
        ("TC-RETAIL-B", "Retail Units (Block B)", "Retail", 2, 6.2, 16.0, 30.0, 355, 358),
        ("TC-COMMUNITY", "Community Centre & Library", "Civic", 2, 8.2, 42.0, 22.0, 322, 434),
        ("TC-FOODSTORE", "Food Store / Supermarket", "Retail", 1, 7.0, 44.0, 62.0, 648, 392),
    ]
    for bid, name, ptype, storeys, h_m, w_m, d_m, px, py in tc_buildings:
        cx, cz = apply_tf(tf_tc, px, py)
        brg = round(tf_tc["rotationDeg"], 1)
        plots.append({
            "id": bid,
            "plotNumber": name,
            "developer": "Urban&Civic (Proposed)",
            "developmentName": "Town Centre (26/00991/REM)",
            "village": "town-centre",
            "villageName": "Town Centre (Proposed)",
            "parcel": "town-centre-26",
            "parcelName": "Town Centre · Proposed",
            "sitePlanId": "tc-urban-civic-26-00991-rem",
            "houseType": name,
            "propertyType": ptype,
            "bedrooms": None,
            "storeys": storeys,
            "heightM": h_m,
            "widthM": w_m,
            "depthM": d_m,
            "orientationDeg": brg,
            "x": round(cx, 2),
            "z": round(cz, 2),
            "footprint": oriented_rect(cx, cz, w_m, d_m, brg),
            "planningStatus": "proposed",
            "planningNote": tc_note,
            "constructionStatus": "planned",
            "geometryConfidence": "masterplan_conceptual",
            "geometryAccuracy": "masterplan_conceptual",
            "sourceLabel": tc_label,
            "sourceUrl": tc_url,
            "isProposed": True,
        })

    add_px_road(
        "tc-boulevard", tf_tc, [(175, 298), (420, 298), (748, 298)],
        "planned_primary",
        status="planned",
        geometry_confidence="masterplan_conceptual",
        planning_status="proposed",
        name="Town Centre Boulevard (Proposed)",
        source_label=tc_label,
        source_url=tc_url,
        site_plan_id="tc-urban-civic-26-00991-rem",
    )
    add_px_road(
        "tc-service-loop", tf_tc, [(425, 298), (425, 355), (495, 355), (495, 480), (602, 480), (602, 320)],
        "planned_primary",
        status="planned",
        geometry_confidence="masterplan_conceptual",
        planning_status="proposed",
        source_label=tc_label,
        source_url=tc_url,
        site_plan_id="tc-urban-civic-26-00991-rem",
    )
    add_px_road(
        "tc-west-access", tf_tc, [(125, 298), (125, 452), (265, 452)],
        "planned_residential",
        status="planned",
        geometry_confidence="masterplan_conceptual",
        planning_status="proposed",
        source_label=tc_label,
        source_url=tc_url,
        site_plan_id="tc-urban-civic-26-00991-rem",
    )
    greens.append({
        "pts": [rpt(apply_tf(tf_tc, x, y), 1) for x, y in [(306, 326), (336, 326), (336, 404), (306, 404)]],
        "kind": "park",
        "name": "Town Square (Proposed)",
        "source": "developer_site_plan",
        "isProposed": True,
    })

    by_dev: dict[str, int] = {}
    for p in plots:
        by_dev[p["developer"]] = by_dev.get(p["developer"], 0) + 1

    payload = {
        "meta": {
            "observedAt": OBSERVED_DATE,
            "description": (
                "Honest, source-grounded developer parcel outlines, GCP-transformed roads, "
                "and Proposed Town Centre (26/00991/REM) conceptual massing. Synthetic house "
                "rows have been removed pending plot-level digitisation from official site plans."
            ),
            "totalPlots": len(plots),
            "plotsByDeveloper": by_dev,
            "roadCount": len(roads),
            "parcelCount": len(parcels),
            "transforms": transforms,
        },
        "parcels": parcels,
        "roads": roads,
        "greens": greens,
        "plots": plots,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Wrote {OUT_JSON}: {len(plots)} conceptual blocks, {len(roads)} GCP-transformed roads, {len(parcels)} parcels")
    print("  By developer:", by_dev)

    # Keep ONLY clean verified/masterplan roads in masterplan_roads.json
    if MP_PATH.exists():
        mp = json.load(open(MP_PATH, encoding="utf-8"))
        before = len(mp["roads"])
        drop_prefixes = (
            "mp25-v3-west-",
            "mp25-v3-north-",
            "mp25-v3-south-west-dwh",
            "mp25-tc-",
            "mp25-unalloc-",
            "mp25-v4-brook-meadows-",
            "mp25-v2-east-",
        )
        mp["roads"] = [r for r in mp["roads"] if not r["id"].startswith(drop_prefixes)]
        sup = set(mp["meta"].get("supersededOsmWayIds", []))
        sup.update([1388880379, 1501341051, 1501341052])
        mp["meta"]["supersededOsmWayIds"] = sorted(sup)
        MP_PATH.write_text(json.dumps(mp, indent=2), encoding="utf-8")
        print(f"Cleaned {MP_PATH}: {before} -> {len(mp['roads'])} masterplan roads retained")


if __name__ == "__main__":
    main()
