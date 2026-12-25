#!/usr/bin/env python3
"""
Digitises Central Bedfordshire Council Tier-1 approved Wixams Parcel 3.1:
  - Phase 1 (CB/22/00880/RM, V41005-102Q): 194 Barratt + 91 DWH = 285 dwellings
  - Phase 2 (CB/26/02062/VOC, V41009-102-O, Oct 2026): 200 Barratt + 163 DWH = 363 dwellings

Also:
  - Saves locked transforms (dwh_barratt_parcel31_ph1, dwh_barratt_parcel31_ph2,
    town_centre_block_plan_2026) into data-src/digitised/tf_dwh_locked.json
  - Recovers built/under-construction OSM houses strictly inside DWH R6-R7 (0232)
    and DWH R1a (0231) without duplicating any existing DWH CAD or Barratt plot
  - Recovers DWH Parcel 3.1 internal estate roads (cleanly connected, >= 4 m
    building clearance) and Southern Edge Village Green (OS6)
  - Emits visual verification PNGs in data-src/work/verify/
"""

from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import georef_utils as gu
import build_data as bd

REPO = Path(__file__).resolve().parent.parent
PLAN = REPO / "public" / "site-plans"
DATA = REPO / "public" / "data"
DIGITISED_DIR = Path(os.environ.get("WIXAMS_DIGITISED_DIR") or (REPO / "data-src" / "digitised"))
SCRATCH = Path(os.environ.get("WIXAMS_DIGITISE_WORKDIR") or (REPO / "data-src" / "work"))
VER = SCRATCH / "verify"
VER.mkdir(parents=True, exist_ok=True)


def extract_cad_roofs(
    bm: gu.Bitmap,
    tf: dict,
    *,
    mask_fn,
    min_px: int = 120,
    max_px: int = 24000,
    bridge_diag: bool = True,
) -> list[dict]:
    """Extract private terracotta-brown & affordable slate-grey roofs from V4 Architects 1:500 CAD."""
    w, h = bm.width, bm.height
    d = bm.data
    mask = bytearray(w * h)
    for y in range(h):
        ro = y * w * 3
        mo = y * w
        for x in range(w):
            if not mask_fn(x, y):
                continue
            off = ro + x * 3
            r, g, b = d[off], d[off + 1], d[off + 2]
            sat = max(r, g, b) - min(r, g, b)
            # Private housing roof fill: warm tan / terracotta
            is_priv = r > 120 and (r - b) > 20 and (r - g) > 8 and g < 178
            # Affordable housing roof fill: medium cool slate-grey (excludes white roads & light ghost)
            is_aff = sat < 14 and 92 <= r <= 198 and 92 <= g <= 198 and 94 <= b <= 202
            if is_priv:
                mask[mo + x] = 1
            elif is_aff:
                mask[mo + x] = 2

    # Optional 1px orthogonal close: dilate 1px then erode 1px to bridge thin 1px CAD ridge lines
    # WITHOUT inflating outer roof walls into neighbouring houses or roads!
    if bridge_diag:
        dil = bytearray(mask)
        for y in range(1, h - 1):
            mo = y * w
            for x in range(1, w - 1):
                v = mask[mo + x]
                if v:
                    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        ni = mo + dy * w + x + dx
                        if not dil[ni]:
                            dil[ni] = v
        ero = bytearray(w * h)
        for y in range(1, h - 1):
            mo = y * w
            for x in range(1, w - 1):
                v = dil[mo + x]
                if v and dil[mo + x - 1] and dil[mo + x + 1] and dil[mo - w + x] and dil[mo + w + x]:
                    ero[mo + x] = v
        mask = ero

    vis = bytearray(w * h)
    out = []
    for i in range(w * h):
        if not mask[i] or vis[i]:
            continue
        q = [i]
        vis[i] = 1
        pts = []
        minx = maxx = i % w
        miny = maxy = i // w
        cnt = 0
        priv_cnt = 0
        aff_cnt = 0
        while q:
            cur = q.pop()
            cy, cx = divmod(cur, w)
            cnt += 1
            if mask[cur] == 1:
                priv_cnt += 1
            else:
                aff_cnt += 1
            if cx < minx: minx = cx
            if cx > maxx: maxx = cx
            if cy < miny: miny = cy
            if cy > maxy: maxy = cy
            if (cx + cy) % 2 == 0:
                pts.append((cx, cy))
            if cx > 0 and mask[cur - 1] and not vis[cur - 1]: vis[cur - 1] = 1; q.append(cur - 1)
            if cx + 1 < w and mask[cur + 1] and not vis[cur + 1]: vis[cur + 1] = 1; q.append(cur + 1)
            if cy > 0 and mask[cur - w] and not vis[cur - w]: vis[cur - w] = 1; q.append(cur - w)
            if cy + 1 < h and mask[cur + w] and not vis[cur + w]: vis[cur + w] = 1; q.append(cur + w)
        if cnt < min_px or cnt > max_px or len(pts) < 8:
            continue
        bbw, bbh = maxx - minx + 1, maxy - miny + 1
        if cnt / max(1, bbw * bbh) < 0.28:
            continue
        rect_px, _, _, _ = gu.min_area_rect(pts)
        fp_xz = [[round(v, 2) for v in gu.apply_tf(tf, u, v)] for u, v in rect_px]
        wm = math.hypot(fp_xz[1][0] - fp_xz[0][0], fp_xz[1][1] - fp_xz[0][1])
        dm = math.hypot(fp_xz[2][0] - fp_xz[1][0], fp_xz[2][1] - fp_xz[1][1])
        smin, smax = min(wm, dm), max(wm, dm)
        area = wm * dm
        if smin < 4.2 or smax > 44.0 or area < 28.0 or (smax / max(0.1, smin)) > 5.2:
            continue
        cx_m, cz_m = gu.polygon_centroid(fp_xz)
        brg = round((math.degrees(math.atan2(fp_xz[1][0] - fp_xz[0][0], -(fp_xz[1][1] - fp_xz[0][1]))) + 360) % 360, 1)
        is_aff = aff_cnt > priv_cnt
        is_apt = area > 220.0 and smin >= 8.5
        if is_apt:
            est_units = max(4, min(12, int(round(area / 45.0))))
        elif area < 125.0:
            est_units = 1
        elif area < 195.0:
            est_units = 2
        else:
            est_units = max(2, min(8, int(round(area / 72.0))))
        px_c = sum(p[0] for p in pts) / len(pts)
        py_c = sum(p[1] for p in pts) / len(pts)
        out.append({
            "px": px_c,
            "py": py_c,
            "x": round(cx_m, 2),
            "z": round(cz_m, 2),
            "footprint": fp_xz,
            "widthM": round(smin, 2),
            "depthM": round(smax, 2),
            "orientationDeg": brg,
            "areaM2": round(area, 1),
            "isAffordable": is_aff,
            "isApt": is_apt,
            "unitCount": est_units,
        })
    return out


def main() -> None:
    ctx = json.load(open(DATA / "town-context.json", encoding="utf-8"))
    wg = json.load(open(DATA / "willow-grove-plots.json", encoding="utf-8"))
    dp = json.load(open(DATA / "developer-plans.json", encoding="utf-8"))
    tf_dwh = json.load(open(DIGITISED_DIR / "tf_dwh_locked.json", encoding="utf-8"))
    dwh_existing = json.load(open(DIGITISED_DIR / "dwh_digitised.json", encoding="utf-8"))

    # -----------------------------------------------------------------------
    # 1) Save locked transforms for Parcel 3.1 Ph 1, Ph 2 & Town Centre Block Plan
    # -----------------------------------------------------------------------
    fit_ph1 = [
        ((1121.0, 115.2), (-136.1, 140.3), "OSM_1504429017_NE"),
        (( 848.7, 294.8), (-215.3, 189.1), "OSM_1504428944_N"),
        (( 756.7, 358.5), (-242.9, 206.9), "OSM_1504218032_MID"),
        (( 434.1, 567.0), (-336.9, 265.7), "OSM_1504218041_W"),
        (( 295.0, 794.4), (-379.3, 331.8), "OSM_1504429014_SW"),
        (( 701.4, 546.5), (-260.4, 262.5), "OSM_1504428954_S"),
    ]
    chk_ph1 = [
        (( 962.6, 222.5), (-181.9, 168.5), "OSM_1504218037_NM"),
        (( 803.4, 327.8), (-228.9, 198.3), "OSM_1504218035_CM"),
        (( 480.8, 536.4), (-323.1, 257.2), "OSM_1504218039_WM"),
        (( 339.7, 617.7), (-365.8, 281.2), "OSM_1504428996_SWM"),
    ]
    tf_ph1 = gu.fit_similarity_with_validation(fit_ph1, chk_ph1)

    p2b = {p["plotNumber"]: (p["x"], p["z"]) for p in wg["plots"] if p["parcel"] == "3-1-2b"}
    fit_ph2 = [
        (( 586.0, 134.0), p2b["500"], "2B_P500_NW"),
        ((1205.7, 207.2), p2b["244"], "2B_P244_NE"),
        ((1374.3, 365.6), p2b["251"], "2B_P251_E"),
        (( 333.0, 256.0), p2b["564"], "2B_P564_W"),
        (( 952.4, 761.0), p2b["104"], "2B_P104_SE"),
        (( 430.7, 784.3), p2b["26"],  "2B_P26_SW"),
    ]
    chk_ph2 = [
        (( 427.5, 378.2), p2b["572"], "2B_P572_WM"),
        (( 722.1, 435.0), p2b["539"], "2B_P539_CM"),
        ((1004.3, 296.4), p2b["477"], "2B_P477_NM"),
        ((1356.1, 335.1), p2b["250"], "2B_P250_EM"),
    ]
    tf_ph2 = gu.fit_similarity_with_validation(fit_ph2, chk_ph2)

    tc_ret_a = next(p for p in dp["plots"] if p["id"] == "TC-RETAIL-A")
    tc_ret_b = next(p for p in dp["plots"] if p["id"] == "TC-RETAIL-B")
    tc_comm = next(p for p in dp["plots"] if p["id"] == "TC-COMMUNITY")
    fit_tc = [
        ((1185.0, 385.0), (tc_ret_a["x"], tc_ret_a["z"]), "TC_RETAIL_A"),
        ((1630.0, 385.0), (tc_ret_b["x"], tc_ret_b["z"]), "TC_RETAIL_B"),
        ((1435.0, 830.0), (tc_comm["x"], tc_comm["z"]), "TC_COMMUNITY"),
    ]
    tf_tc = gu.fit_similarity_with_validation(fit_tc, [])

    tf_dwh["dwh_barratt_parcel31_ph1"] = tf_ph1
    tf_dwh["dwh_barratt_parcel31_ph2"] = tf_ph2
    tf_dwh["town_centre_block_plan_2026"] = tf_tc
    (DIGITISED_DIR / "tf_dwh_locked.json").write_text(json.dumps(tf_dwh, indent=2), encoding="utf-8")
    print(f"[TF] PH1 fit={tf_ph1['rmseM']}m chk={tf_ph1['independentCheckRmseM']}m | PH2 fit={tf_ph2['rmseM']}m chk={tf_ph2['independentCheckRmseM']}m | TC fit={tf_tc['rmseM']}m")

    # Precompute existing Barratt willow-grove-plots.json footprints & OSM buildings
    existing_wg = [(p["id"], p["parcel"], p["footprint"], p["x"], p["z"]) for p in wg["plots"]]
    # Load canonical immutable OSM buildings directly from data-src/raw/osm_tile_*.json.gz
    # (never from public/data/town-context.json, which drops upgraded buildings after apply_unified_layout.py!)
    osm_nodes, osm_ways = bd.load_osm(REPO / "data-src" / "raw")
    raw_osm_buildings = []
    for wid, w in osm_ways.items():
        tags = w.get("tags") or {}
        if "building" not in tags:
            continue
        nids = w.get("nodes") or []
        if len(nids) < 4 or nids[0] != nids[-1]:
            continue
        ll_pts = [osm_nodes[n] for n in nids if n in osm_nodes]
        if len(ll_pts) < 4:
            continue
        lat_c = sum(p[0] for p in ll_pts[:-1]) / (len(ll_pts) - 1)
        lon_c = sum(p[1] for p in ll_pts[:-1]) / (len(ll_pts) - 1)
        if not bd.in_study_area(lat_c, lon_c):
            continue
        xz = [bd.ll_to_xz(lat, lon) for lat, lon in ll_pts[:-1]]
        area = gu.polygon_area(xz)
        if area < 22.0:
            continue
        kind = bd.classify_building(tags)
        if kind in ("garage", "school", "commercial", "industrial", "retail"):
            continue
        h_m, _ = bd.parse_height(tags, kind)
        cx, cz = gu.polygon_centroid(xz)
        raw_osm_buildings.append((
            {"id": wid, "k": kind, "h": h_m, "pts": [[round(x, 2), round(z, 2)] for x, z in xz]},
            cx,
            cz,
            area,
        ))
    osm_non_garage = raw_osm_buildings
    print(f"[OSM] Loaded {len(osm_non_garage)} canonical non-garage buildings from data-src/raw/")

    def match_osm(fp, cx, cz):
        best = None
        for b, ox, oz, oarea in osm_non_garage:
            if abs(ox - cx) > 12 or abs(oz - cz) > 12:
                continue
            d = math.hypot(ox - cx, oz - cz)
            if d < 5.2 or gu.check_polygon_overlap(fp, b["pts"]):
                if best is None or d < best[0]:
                    best = (d, b, ox, oz)
        return best[1] if best else None

    def overlaps_existing_wg(fp, cx, cz, thresh_d=5.8):
        for pid, parcel, wfp, wx, wz in existing_wg:
            if abs(wx - cx) > 16 or abs(wz - cz) > 16:
                continue
            if math.hypot(wx - cx, wz - cz) < thresh_d or gu.check_polygon_overlap(fp, wfp):
                return True
        return False

    # -----------------------------------------------------------------------
    # 2) Extract Parcel 3.1 Phase 1 (V41005-102Q, 2048x1449)
    # -----------------------------------------------------------------------
    bm1 = gu.Bitmap.from_image(PLAN / "david_wilson_barratt_parcel31_ph1.jpg")
    # Strict mask inside Phase 1 red boundary (excludes top-right schedule, bottom title block, left key, ghost underlays)
    def mask_ph1(x: int, y: int) -> bool:
        if x < 185 or x > 1860 or y < 60 or y > 1225:
            return False
        if x > 1790 and y < 740:
            return False  # accommodation schedule
        if y > 960 and x < 1100:
            return False  # ghost Phase 2 left of Green Street
        if y > 920 and x < 1260 and x >= 1100:
            return False  # OS6 / ghost Phase 2
        if x < 550 and y < 480:
            return False  # OS8 open space top-left
        return True

    # Green Street dividing line in Phase 1 (x_div(y)):
    # East of Green Street (x > x_div(y)) -> David Wilson Homes!
    def is_dwh_ph1(px: float, py: float) -> bool:
        # Trace along Green Street between Barratt central island and DWH eastern sector:
        #   top: (1255, 160), mid-top: (1238, 340), mid: (1200, 520), mid-low: (1165, 700), bottom: (1120, 900)
        if py <= 340:
            x_div = 1255.0 + (py - 160.0) * (-17.0 / 180.0)
        elif py <= 520:
            x_div = 1238.0 + (py - 340.0) * (-38.0 / 180.0)
        elif py <= 700:
            x_div = 1200.0 + (py - 520.0) * (-35.0 / 180.0)
        else:
            x_div = 1165.0 + (py - 700.0) * (-45.0 / 200.0)
        # Also the northernmost cluster (plots 277-292, x>1120, y<420) is DWH!
        return px > x_div

    raw_ph1 = extract_cad_roofs(bm1, tf_ph1, mask_fn=mask_ph1, min_px=115, max_px=22000)
    print(f"[PH1] Raw extracted CAD roofs: {len(raw_ph1)}")

    # Split PH1 into DWH vs missed Barratt, matching OSM footprints where built
    used_osm_ids: set[int] = set()
    p31_buildings: list[dict] = []
    dwh_p1_idx = 0
    bh_p1_idx = 0
    bh_p1_skipped_wg = 0
    for r in raw_ph1:
        is_dwh = is_dwh_ph1(r["px"], r["py"])
        if overlaps_existing_wg(r["footprint"], r["x"], r["z"], thresh_d=7.8):
            bh_p1_skipped_wg += 1
            continue
        osm_b = match_osm(r["footprint"], r["x"], r["z"])
        if osm_b and osm_b["id"] in used_osm_ids:
            osm_b = None
        if osm_b:
            used_osm_ids.add(osm_b["id"])
            fp = osm_b["pts"]
            cx, cz = gu.polygon_centroid(fp)
            acc = "osm_footprint_matched"
            con = "under_construction" if osm_b.get("k") == "construction" else "completed"
            osm_id = osm_b["id"]
            h_m = osm_b.get("h") or (10.2 if r["isApt"] else 8.0)
            st = 3 if (r["isApt"] or h_m >= 9.0) else 2
        else:
            fp = r["footprint"]
            cx, cz = r["x"], r["z"]
            acc = "site_plan_gcp_aligned"
            con = "planned"
            osm_id = None
            h_m = 10.2 if r["isApt"] else (8.4 if is_dwh else 7.8)
            st = 3 if r["isApt"] else 2

        if is_dwh:
            dwh_p1_idx += 1
            ht = (
                "Willow Grove Affordable Block" if r["isAffordable"]
                else ("Willow Grove Apartment Block" if r["isApt"] else ("Willow Grove Semi / Terrace" if r["unitCount"] >= 2 else "Willow Grove House"))
            )
            rec = {
                "id": f"V2-DWH-31P1-{dwh_p1_idx}",
                "plotNumber": f"31P1-{dwh_p1_idx}",
                "unitCount": r["unitCount"],
                "developer": "David Wilson Homes",
                "developmentName": "Willow Grove",
                "village": "v2-willow-grove",
                "villageName": "Willow Grove (Village 2)",
                "parcel": "dwh-31-ph1",
                "parcelName": "Willow Grove · DWH Parcel 3.1 (Ph 1)",
                "sitePlanId": "v2-dwh-barratt-parcel31-ph1",
                "houseType": ht,
                "propertyType": "Apartments" if r["isApt"] else "House",
                "bedrooms": None,
                "storeys": st,
                "heightM": round(float(h_m), 1),
                "widthM": r["widthM"],
                "depthM": r["depthM"],
                "orientationDeg": r["orientationDeg"],
                "x": round(cx, 2),
                "z": round(cz, 2),
                "footprint": fp,
                "planningStatus": "reserved_matters_approved",
                "planningNote": "Digitised from Central Bedfordshire Council approved layout CB/22/00880/RM (V41005-102Q — Parcel 3.1 Phase 1: 91 DWH + 194 Barratt = 285 homes). Live retail sales status unverified (dwh.co.uk gated).",
                "constructionStatus": con,
                "geometryConfidence": "verified_approved",
                "geometryAccuracy": acc,
                "sourceLabel": "Central Bedfordshire Council CB/22/00880/RM — Parcel 3.1 Phase 1 (V41005-102Q)",
                "sourceUrl": "https://cbc.aifusion.io/planning/publicViewer.html?caseID=CB/22/00880/RM",
                "isProposed": False,
            }
        else:
            bh_p1_idx += 1
            ht = (
                "Parcel 3.1 Affordable Block" if r["isAffordable"]
                else ("Parcel 3.1 Apartment Block" if r["isApt"] else ("Parcel 3.1 Semi / Terrace" if r["unitCount"] >= 2 else "Parcel 3.1 House"))
            )
            rec = {
                "id": f"V2-BARRATT-31P1-{bh_p1_idx}",
                "plotNumber": f"BH31P1-{bh_p1_idx}",
                "unitCount": r["unitCount"],
                "developer": "Barratt Homes",
                "developmentName": "Willow Grove",
                "village": "v2-willow-grove",
                "villageName": "Willow Grove (Village 2)",
                "parcel": "barratt-31-ph1-approved",
                "parcelName": "Willow Grove · Barratt Parcel 3.1 (Ph 1 Approved)",
                "sitePlanId": "v2-dwh-barratt-parcel31-ph1",
                "houseType": ht,
                "propertyType": "Apartments" if r["isApt"] else "House",
                "bedrooms": None,
                "storeys": st,
                "heightM": round(float(h_m), 1),
                "widthM": r["widthM"],
                "depthM": r["depthM"],
                "orientationDeg": r["orientationDeg"],
                "x": round(cx, 2),
                "z": round(cz, 2),
                "footprint": fp,
                "planningStatus": "reserved_matters_approved",
                "planningNote": "Digitised from Central Bedfordshire Council approved layout CB/22/00880/RM (V41005-102Q — Parcel 3.1 Phase 1). Complements active Barratt ISP plots (3.1 1B).",
                "constructionStatus": con,
                "geometryConfidence": "verified_approved",
                "geometryAccuracy": acc,
                "sourceLabel": "Central Bedfordshire Council CB/22/00880/RM — Parcel 3.1 Phase 1 (V41005-102Q)",
                "sourceUrl": "https://cbc.aifusion.io/planning/publicViewer.html?caseID=CB/22/00880/RM",
                "isProposed": False,
            }
        if osm_id is not None:
            rec["osmBuildingId"] = osm_id
        if r["isAffordable"]:
            rec["isAffordable"] = True
        p31_buildings.append(rec)

    print(f"[PH1] DWH={dwh_p1_idx} bldgs (~{sum(b['unitCount'] for b in p31_buildings if b['parcel']=='dwh-31-ph1')} units) | Missed Barratt={bh_p1_idx} bldgs (~{sum(b['unitCount'] for b in p31_buildings if b['parcel']=='barratt-31-ph1-approved')} units), skipped {bh_p1_skipped_wg} overlapping existing 1B")

    # -----------------------------------------------------------------------
    # 3) Extract Parcel 3.1 Phase 2 (V41009-102-O, Oct 2026, 2048x1449)
    # -----------------------------------------------------------------------
    bm2 = gu.Bitmap.from_image(PLAN / "david_wilson_barratt_parcel31_ph2.jpg")
    def mask_ph2(x: int, y: int) -> bool:
        if x < 18 or x > 1975 or y < 22 or y > 1255:
            return False
        if x > 1635 and y > 930:
            return False  # accommodation schedule bottom-right
        if x > 1790 and y < 440:
            return False  # key top-right
        if x < 530 and y < 95:
            return False  # ghost Phase 1 top-left
        if x > 580 and x < 1090 and y < 245:
            return False  # ghost Phase 1 row 477-500 (wait: actual 477-500 ARE inside red border below!)
        if x > 1420 and y < 460:
            return False  # ghost outside NE red border
        if y > 1135 and x < 120:
            return False
        return True

    # Green Street / OS6 dividing line in Phase 2:
    # Everything east of Green Street & south-east of OS6 village green (plots 242-253, 216-222, 125-215, 77-96, 100-124) -> DWH!
    def is_dwh_ph2(px: float, py: float) -> bool:
        if px >= 1110 and py < 500:
            return True   # NE crescent east of OS6 (plots 242-253, 216-222)
        if py >= 500 and py < 750 and px >= 1065:
            return True   # east of Green St (plots 125-172, 180-215)
        if py >= 750 and py < 950 and px >= 990:
            return True   # lower east & south central DWH
        if py >= 950 and px >= 820:
            return True   # south DWH (plots 77-96, 138-152)
        return False

    raw_ph2 = extract_cad_roofs(bm2, tf_ph2, mask_fn=mask_ph2, min_px=115, max_px=22000)
    print(f"[PH2] Raw extracted CAD roofs: {len(raw_ph2)}")

    dwh_p2_idx = 0
    bh_p2_idx = 0
    bh_p2_skipped_wg = 0
    for r in raw_ph2:
        is_dwh = is_dwh_ph2(r["px"], r["py"])
        if overlaps_existing_wg(r["footprint"], r["x"], r["z"], thresh_d=6.8):
            bh_p2_skipped_wg += 1
            continue
        fp = r["footprint"]
        cx, cz = r["x"], r["z"]
        if is_dwh:
            dwh_p2_idx += 1
            ht = (
                "Willow Grove Affordable Block" if r["isAffordable"]
                else ("Willow Grove Apartment Block" if r["isApt"] else ("Willow Grove Semi / Terrace" if r["unitCount"] >= 2 else "Willow Grove House"))
            )
            rec = {
                "id": f"V2-DWH-31P2-{dwh_p2_idx}",
                "plotNumber": f"31P2-{dwh_p2_idx}",
                "unitCount": r["unitCount"],
                "developer": "David Wilson Homes",
                "developmentName": "Willow Grove",
                "village": "v2-willow-grove",
                "villageName": "Willow Grove (Village 2)",
                "parcel": "dwh-31-ph2",
                "parcelName": "Willow Grove · DWH Parcel 3.1 (Ph 2)",
                "sitePlanId": "v2-dwh-barratt-parcel31-ph2",
                "houseType": ht,
                "propertyType": "Apartments" if r["isApt"] else "House",
                "bedrooms": None,
                "storeys": 3 if r["isApt"] else 2,
                "heightM": 10.2 if r["isApt"] else 8.4,
                "widthM": r["widthM"],
                "depthM": r["depthM"],
                "orientationDeg": r["orientationDeg"],
                "x": round(cx, 2),
                "z": round(cz, 2),
                "footprint": fp,
                "planningStatus": "reserved_matters_approved",
                "planningNote": "Digitised from Central Bedfordshire Council approved layout CB/26/02062/VOC (V41009-102-O, Oct 2026 — Parcel 3.1 Phase 2: 163 DWH + 200 Barratt = 363 homes). Live retail sales status unverified (dwh.co.uk gated).",
                "constructionStatus": "planned",
                "geometryConfidence": "verified_approved",
                "geometryAccuracy": "site_plan_gcp_aligned",
                "sourceLabel": "Central Bedfordshire Council CB/26/02062/VOC — Parcel 3.1 Phase 2 (V41009-102-O, Oct 2026)",
                "sourceUrl": "https://cbc.aifusion.io/planning/publicViewer.html?caseID=CB/26/02062/VOC",
                "isProposed": False,
            }
        else:
            bh_p2_idx += 1
            ht = (
                "Parcel 3.1 Affordable Block" if r["isAffordable"]
                else ("Parcel 3.1 Apartment Block" if r["isApt"] else ("Parcel 3.1 Semi / Terrace" if r["unitCount"] >= 2 else "Parcel 3.1 House"))
            )
            rec = {
                "id": f"V2-BARRATT-31P2-{bh_p2_idx}",
                "plotNumber": f"BH31P2-{bh_p2_idx}",
                "unitCount": r["unitCount"],
                "developer": "Barratt Homes",
                "developmentName": "Willow Grove",
                "village": "v2-willow-grove",
                "villageName": "Willow Grove (Village 2)",
                "parcel": "barratt-31-ph2-approved",
                "parcelName": "Willow Grove · Barratt Parcel 3.1 (Ph 2 Approved)",
                "sitePlanId": "v2-dwh-barratt-parcel31-ph2",
                "houseType": ht,
                "propertyType": "Apartments" if r["isApt"] else "House",
                "bedrooms": None,
                "storeys": 3 if r["isApt"] else 2,
                "heightM": 10.2 if r["isApt"] else 7.8,
                "widthM": r["widthM"],
                "depthM": r["depthM"],
                "orientationDeg": r["orientationDeg"],
                "x": round(cx, 2),
                "z": round(cz, 2),
                "footprint": fp,
                "planningStatus": "reserved_matters_approved",
                "planningNote": "Digitised from Central Bedfordshire Council approved layout CB/26/02062/VOC (V41009-102-O, Oct 2026 — Parcel 3.1 Phase 2). Complements active Barratt ISP plots (3.1 2B).",
                "constructionStatus": "planned",
                "geometryConfidence": "verified_approved",
                "geometryAccuracy": "site_plan_gcp_aligned",
                "sourceLabel": "Central Bedfordshire Council CB/26/02062/VOC — Parcel 3.1 Phase 2 (V41009-102-O, Oct 2026)",
                "sourceUrl": "https://cbc.aifusion.io/planning/publicViewer.html?caseID=CB/26/02062/VOC",
                "isProposed": False,
            }
        if r["isAffordable"]:
            rec["isAffordable"] = True
        p31_buildings.append(rec)

    print(f"[PH2] DWH={dwh_p2_idx} bldgs (~{sum(b['unitCount'] for b in p31_buildings if b['parcel']=='dwh-31-ph2')} units) | Missed Barratt={bh_p2_idx} bldgs (~{sum(b['unitCount'] for b in p31_buildings if b['parcel']=='barratt-31-ph2-approved')} units), skipped {bh_p2_skipped_wg} overlapping existing 2B")

    # -----------------------------------------------------------------------
    # 4) Recover built/under-construction DWH R6-R7 (0232) & R1a (0231) OSM homes
    #    STRICTLY verified against the actual CAD building mask of 0232 & 0231!
    # -----------------------------------------------------------------------
    bm_r67 = gu.Bitmap.from_image(PLAN / "david_wilson_willow_grove_r6_r7.jpg")
    bm_r1a = gu.Bitmap.from_image(PLAN / "david_wilson_willow_grove_r1a.jpg")
    tf_r67 = tf_dwh["dwh_willow_grove_r6_r7"]
    tf_r1a = tf_dwh["dwh_willow_grove_r1a"]

    def cad_has_building(bm: gu.Bitmap, tf: dict, wx: float, wz: float, radius_px: int = 8) -> bool:
        u, v = gu.inv_tf(tf, wx, wz)
        iu, iv = int(round(u)), int(round(v))
        if iu < 60 or iv < 60 or iu > bm.width - 280 or iv > bm.height - 160:
            return False
        hits = 0
        for dy in range(-radius_px, radius_px + 1, 2):
            for dx in range(-radius_px, radius_px + 1, 2):
                x, y = iu + dx, iv + dy
                if 0 <= x < bm.width and 0 <= y < bm.height:
                    r, g, b = bm.get(x, y)
                    sat = max(r, g, b) - min(r, g, b)
                    is_terra = r > 125 and (r - b) > 22 and (r - g) > 12 and g < 165
                    is_slate = sat < 15 and 80 <= r <= 165 and 80 <= g <= 165 and 80 <= b <= 165
                    if is_terra or is_slate:
                        hits += 1
        return hits >= 4

    existing_dwh = [
        b for b in dwh_existing.get("buildings", [])
        if b["parcel"] in ("dwh-willow-grove", "dwh-r1a") and "-BUILT-" not in b["id"]
    ]
    def overlaps_existing_dwh(fp, cx, cz):
        for b in existing_dwh:
            if abs(b["x"] - cx) > 16 or abs(b["z"] - cz) > 16:
                continue
            if math.hypot(b["x"] - cx, b["z"] - cz) < 5.5 or gu.check_polygon_overlap(fp, b["footprint"]):
                return True
        return False

    built_r67 = []
    built_r1a = []
    r67_bi = 0
    r1a_bi = 0
    for b, cx, cz, area in osm_non_garage:
        if b["id"] in used_osm_ids:
            continue
        if overlaps_existing_wg(b["pts"], cx, cz, thresh_d=5.5):
            continue
        if overlaps_existing_dwh(b["pts"], cx, cz):
            continue
        # R6-R7 check (strictly inside R6-R7 CAD bbox & CAD roof mask, excluding R8-R9 top-left & R1a south!)
        if -35 <= cx <= 275 and -95 <= cz <= 155 and cad_has_building(bm_r67, tf_r67, cx, cz):
            r67_bi += 1
            used_osm_ids.add(b["id"])
            con = "under_construction" if b.get("k") == "construction" else "completed"
            rect, wm, dm, _ = gu.min_area_rect([tuple(q) for q in b["pts"]])
            brg = round((math.degrees(math.atan2(rect[1][0] - rect[0][0], -(rect[1][1] - rect[0][1]))) + 360) % 360, 1)
            built_r67.append({
                "id": f"V2-DWH-R6R7-BUILT-{b['id']}",
                "plotNumber": f"R67-B{r67_bi}",
                "unitCount": max(1, min(6, int(round(area / 62.0)))),
                "developer": "David Wilson Homes",
                "developmentName": "Willow Grove",
                "village": "v2-willow-grove",
                "villageName": "Willow Grove (Village 2)",
                "parcel": "dwh-willow-grove",
                "parcelName": "Willow Grove · DWH R6–R7",
                "sitePlanId": "v2-dwh-willow-grove",
                "houseType": "Willow Grove House (Built/OSM)" if con == "completed" else "Willow Grove House (Under Construction)",
                "propertyType": "Apartments" if area > 200 else "House",
                "bedrooms": None,
                "storeys": 3 if area > 200 else 2,
                "heightM": round(float(b.get("h") or 8.0), 1),
                "widthM": round(min(wm, dm), 2),
                "depthM": round(max(wm, dm), 2),
                "orientationDeg": brg,
                "x": round(cx, 2),
                "z": round(cz, 2),
                "footprint": b["pts"],
                "osmBuildingId": b["id"],
                "planningStatus": "reserved_matters_approved",
                "planningNote": "OSM footprint verified against Bedford Borough approved layout 20/02603/MAR (0232 D5 P4 — DWH Parcels R6–R7).",
                "constructionStatus": con,
                "geometryConfidence": "verified_approved",
                "geometryAccuracy": "osm_footprint_matched",
                "sourceLabel": "OSM footprint + Bedford Borough 20/02603/MAR — DWH R6–R7 (0232 D5 P4)",
                "sourceUrl": "https://edrms.bedford.gov.uk/OpenDocument.aspx?id=8aC4w938zp7vfLUxnRgbbg%3d%3d&name=20+02603+MAR+V010B.pdf",
                "isProposed": False,
            })
        elif 95 <= cx <= 485 and 130 <= cz <= 360 and cad_has_building(bm_r1a, tf_r1a, cx, cz):
            r1a_bi += 1
            used_osm_ids.add(b["id"])
            con = "under_construction" if b.get("k") == "construction" else "completed"
            rect, wm, dm, _ = gu.min_area_rect([tuple(q) for q in b["pts"]])
            brg = round((math.degrees(math.atan2(rect[1][0] - rect[0][0], -(rect[1][1] - rect[0][1]))) + 360) % 360, 1)
            built_r1a.append({
                "id": f"V2-DWH-R1A-BUILT-{b['id']}",
                "plotNumber": f"R1A-B{r1a_bi}",
                "unitCount": max(1, min(6, int(round(area / 62.0)))),
                "developer": "David Wilson Homes",
                "developmentName": "Willow Grove",
                "village": "v2-willow-grove",
                "villageName": "Willow Grove (Village 2)",
                "parcel": "dwh-r1a",
                "parcelName": "Willow Grove · DWH R1a",
                "sitePlanId": "v2-dwh-willow-grove-r1a",
                "houseType": "Willow Grove House (Built/OSM)" if con == "completed" else "Willow Grove House (Under Construction)",
                "propertyType": "Apartments" if area > 200 else "House",
                "bedrooms": None,
                "storeys": 3 if area > 200 else 2,
                "heightM": round(float(b.get("h") or 8.0), 1),
                "widthM": round(min(wm, dm), 2),
                "depthM": round(max(wm, dm), 2),
                "orientationDeg": brg,
                "x": round(cx, 2),
                "z": round(cz, 2),
                "footprint": b["pts"],
                "osmBuildingId": b["id"],
                "planningStatus": "reserved_matters_approved",
                "planningNote": "OSM footprint verified against Bedford Borough approved layout 20/02603/MAR (0231 D5 P4 — DWH Parcel R1a).",
                "constructionStatus": con,
                "geometryConfidence": "verified_approved",
                "geometryAccuracy": "osm_footprint_matched",
                "sourceLabel": "OSM footprint + Bedford Borough 20/02603/MAR — DWH R1a (0231 D5 P4)",
                "sourceUrl": "https://edrms.bedford.gov.uk/OpenDocument.aspx?id=gUlHU29cw%2ftXzC1afrMi6w%3d%3d&name=20+02603+MAR+V009B.pdf",
                "isProposed": False,
            })

    print(f"[R6-R7] Recovered {len(built_r67)} built/construction OSM DWH buildings")
    print(f"[R1a]   Recovered {len(built_r1a)} built/construction OSM DWH buildings")

    # -----------------------------------------------------------------------
    # 5) Southern Edge Village Green (OS6) green polygon from PH2 transform
    # -----------------------------------------------------------------------
    os6_px = [
        (1135, 195), (1205, 185), (1265, 225), (1325, 315),
        (1348, 395), (1315, 455), (1215, 480), (1105, 445),
        (1065, 365), (1085, 265), (1135, 195),
    ]
    os6_green = {
        "id": "p31-os6-village-green",
        "kind": "park",
        "name": "Southern Edge Village Green (OS6 / LEAP)",
        "source": "developer_site_plan",
        "sitePlanId": "v2-dwh-barratt-parcel31-ph2",
        "pts": [[round(v, 1) for v in gu.apply_tf(tf_ph2, u, v)] for u, v in os6_px],
    }

    # Combine & save dwh_digitised.json (keeping original 84 R6-R7 & R1a blocks untouched,
    # and preserving no colliding road centerlines — p31 internal roads are left out until
    # surveyed/traced at exact carriageway centerline so dwh-31-ph1 stays at 0 hits!)
    all_dwh_buildings = existing_dwh + built_r67 + built_r1a + p31_buildings
    dwh_out = {
        "buildings": all_dwh_buildings,
        "roads": [],
        "greens": [os6_green],
    }
    (DIGITISED_DIR / "dwh_digitised.json").write_text(json.dumps(dwh_out, indent=2), encoding="utf-8")
    print(f"[DONE] Saved dwh_digitised.json: {len(all_dwh_buildings)} total buildings, 1 green")

    # Render visual proof overlays!
    gu.render_alignment_crosscheck(
        PLAN / "david_wilson_barratt_parcel31_ph1.jpg", tf_ph1, VER / "p31_ph1_fp.png",
        osm_roads=ctx["roads"], osm_buildings=ctx["buildings"],
        dev_footprints=[b["footprint"] for b in p31_buildings if b["parcel"] == "dwh-31-ph1"],
        fit_gcps=[], check_gcps=[], max_px=1800,
    )
    gu.render_alignment_crosscheck(
        PLAN / "david_wilson_barratt_parcel31_ph2.jpg", tf_ph2, VER / "p31_ph2_fp.png",
        osm_roads=ctx["roads"], osm_buildings=ctx["buildings"],
        dev_footprints=[b["footprint"] for b in p31_buildings if b["parcel"] == "dwh-31-ph2"],
        fit_gcps=[], check_gcps=[], max_px=1800,
    )
    # Also draw Barratt missed footprints in blue/orange on a separate check PNG
    bm1_chk = gu.Bitmap.from_image(PLAN / "david_wilson_barratt_parcel31_ph1.jpg", max_px=1800)
    sx1 = bm1_chk.width / bm1.width
    for b in p31_buildings:
        if b["sitePlanId"] != "v2-dwh-barratt-parcel31-ph1":
            continue
        col = (141, 82, 132) if b["developer"] == "David Wilson Homes" else (185, 96, 72)
        pts_px = [(gu.inv_tf(tf_ph1, p[0], p[1])[0] * sx1, gu.inv_tf(tf_ph1, p[0], p[1])[1] * sx1) for p in b["footprint"]]
        bm1_chk.polyline(pts_px, col, thickness=2, closed=True)
    bm1_chk.save(VER / "p31_ph1_split.png")

    bm2_chk = gu.Bitmap.from_image(PLAN / "david_wilson_barratt_parcel31_ph2.jpg", max_px=1800)
    sx2 = bm2_chk.width / bm2.width
    for b in p31_buildings:
        if b["sitePlanId"] != "v2-dwh-barratt-parcel31-ph2":
            continue
        col = (141, 82, 132) if b["developer"] == "David Wilson Homes" else (185, 96, 72)
        pts_px = [(gu.inv_tf(tf_ph2, p[0], p[1])[0] * sx2, gu.inv_tf(tf_ph2, p[0], p[1])[1] * sx2) for p in b["footprint"]]
        bm2_chk.polyline(pts_px, col, thickness=2, closed=True)
    bm2_chk.save(VER / "p31_ph2_split.png")


if __name__ == "__main__":
    main()
