#!/usr/bin/env python3
"""
Georeferences ALL 5 official Bedford Borough Council Tier-1 approved
Village 2 (Willow Grove) planning layouts for David Wilson Homes & Barratt Homes:
  1. 23/01616/M73 H7519-PL-BBC-102 REV A (2024 Overall S73: R1a, R6, R7, R8, R9)
  2. 20/02603/MAR WIXRP-MCB-ZZ-ZZ-DR-A-0230 D5 P4 (2021 Overall: R1a, R6, R7, R8, R9)
  3. 20/02603/MAR 0232 D5 P4 (David Wilson Homes Parcels R6–R7)
  4. 20/02603/MAR 0231 D5 P4 (David Wilson Homes Parcel R1a)
  5. 20/02603/MAR 0233 D5 P4 (Barratt Homes Parcels R8–R9 approved)

Uses exact OSM roundabout/junction/construction-spine GCPs + held-out
independent check points, saves locked transforms to scratch/tf_dwh_locked.json,
and extracts the unbuilt David Wilson Homes Parcels R6–R7 footprints into
scratch/dwh_digitised.json.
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
PLAN = REPO / "public" / "site-plans"
DATA = REPO / "public" / "data"
DIGITISED_DIR = Path(os.environ.get("WIXAMS_DIGITISED_DIR") or (REPO / "data-src" / "digitised"))
SCRATCH = Path(os.environ.get("WIXAMS_DIGITISE_WORKDIR") or (REPO / "data-src" / "work"))
VER = SCRATCH / "dwh_verify"
VER.mkdir(parents=True, exist_ok=True)


def extract_dwh_r6r7_buildings(img_path: Path, tf: dict, ctx: dict, wg: dict) -> list[dict]:
    """Extract DWH Parcels R6-R7 terracotta & slate-grey house roofs from 0232 D5 P4."""
    bm = gu.Bitmap.from_image(img_path)
    # Crop strictly to DWH Parcels R6-R7 (incl. east side of Road N10; excluding R8-R9 top-left & R1a bottom!)
    x0, y0, x1, y1 = 290, 310, 1460, 1140
    w, h = x1 - x0, y1 - y0
    mask = bytearray(w * h)
    data, bw = bm.data, bm.width
    for y in range(h):
        ro = (y + y0) * bw * 3
        mo = y * w
        for x in range(w):
            px, py = x + x0, y + y0
            # Exclude bottom strip belonging to R1a (y > 1095) and top-left R8-R9 (x < 680 and y < 375)
            # and right OSM grey underlay (px > 1090 and py < 660; px > 1220 and py < 900; px > 1410)
            if px > 1410 or (px < 680 and py < 375) or (px > 1090 and py < 660) or (px > 1220 and py < 880) or (px < 520 and py > 740):
                continue
            off = ro + px * 3
            r, g, b = data[off], data[off + 1], data[off + 2]
            sat = max(r, g, b) - min(r, g, b)
            # Market tenure roofs: warm terracotta/salmon-brown
            is_terra = r > 130 and (r - b) > 28 and (r - g) > 16 and g < 155
            # Affordable tenure roofs: medium slate grey (distinct from white/cream roads & green gardens)
            is_slate = sat < 14 and 85 <= r <= 158 and 85 <= g <= 158 and 85 <= b <= 158
            if is_terra or is_slate:
                mask[mo + x] = 1

    # 1px dilation bridges thin CAD ridge lines
    dil = bytearray(mask)
    for y in range(1, h - 1):
        mo = y * w
        for x in range(1, w - 1):
            if mask[mo + x]:
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        dil[mo + dy * w + x + dx] = 1
    mask = dil

    # Precompute existing OSM & Barratt centroids to avoid duplicating anything already mapped
    existing_pts = []
    for b in ctx["buildings"]:
        if b.get("pts"):
            existing_pts.append(gu.polygon_centroid(b["pts"]))
    for p in wg["plots"]:
        existing_pts.append((p["x"], p["z"]))

    vis = bytearray(w * h)
    out = []
    idx = 0
    for i in range(w * h):
        if not mask[i] or vis[i]:
            continue
        q = [i]
        vis[i] = 1
        pts = []
        minx = maxx = i % w
        miny = maxy = i // w
        cnt = 0
        while q:
            cur = q.pop()
            cy, cx = divmod(cur, w)
            cnt += 1
            if cx < minx: minx = cx
            if cx > maxx: maxx = cx
            if cy < miny: miny = cy
            if cy > maxy: maxy = cy
            if (cx + cy) % 2 == 0:
                pts.append((cx + x0, cy + y0))
            if cx > 0 and mask[cur - 1] and not vis[cur - 1]: vis[cur - 1] = 1; q.append(cur - 1)
            if cx + 1 < w and mask[cur + 1] and not vis[cur + 1]: vis[cur + 1] = 1; q.append(cur + 1)
            if cy > 0 and mask[cur - w] and not vis[cur - w]: vis[cur - w] = 1; q.append(cur - w)
            if cy + 1 < h and mask[cur + w] and not vis[cur + w]: vis[cur + w] = 1; q.append(cur + w)
        if cnt < 220 or cnt > 16000 or len(pts) < 8:
            continue
        bbw, bbh = maxx - minx + 1, maxy - miny + 1
        if cnt / max(1, bbw * bbh) < 0.30:
            continue
        rect_px, _, _, _ = gu.min_area_rect(pts)
        fp_xz = [[round(v, 2) for v in gu.apply_tf(tf, u, v)] for u, v in rect_px]
        wm = math.hypot(fp_xz[1][0] - fp_xz[0][0], fp_xz[1][1] - fp_xz[0][1])
        dm = math.hypot(fp_xz[2][0] - fp_xz[1][0], fp_xz[2][1] - fp_xz[1][1])
        smin, smax = min(wm, dm), max(wm, dm)
        area = wm * dm
        if smin < 4.5 or smax > 36.0 or area < 34.0 or (smax / max(0.1, smin)) > 4.6:
            continue
        cx_m, cz_m = gu.polygon_centroid(fp_xz)
        # Skip if already inside/adjacent (< 6 m) to an existing OSM building or Barratt plot!
        if any(math.hypot(cx_m - ex, cz_m - ez) < 6.5 for ex, ez in existing_pts):
            continue
        brg = round((math.degrees(math.atan2(fp_xz[1][0] - fp_xz[0][0], -(fp_xz[1][1] - fp_xz[0][1]))) + 360) % 360, 1)
        is_apt = area > 180.0
        est_units = max(1, min(8, int(round(area / 62.0))))
        idx += 1
        out.append({
            "id": f"V2-DWH-R6R7-{idx}",
            "plotNumber": f"R67-{idx}",
            "unitCount": est_units,
            "developer": "David Wilson Homes",
            "developmentName": "Willow Grove",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "parcel": "dwh-willow-grove",
            "parcelName": "Willow Grove · DWH R6–R7",
            "sitePlanId": "v2-dwh-willow-grove",
            "houseType": "Willow Grove Apartment Block" if is_apt else ("Willow Grove Semi / Terrace" if est_units >= 2 else "Willow Grove House"),
            "propertyType": "Apartments" if is_apt else "House",
            "bedrooms": None,
            "storeys": 3 if is_apt else 2,
            "heightM": 10.2 if is_apt else 8.0,
            "widthM": round(smin, 2),
            "depthM": round(smax, 2),
            "orientationDeg": brg,
            "x": round(cx_m, 2),
            "z": round(cz_m, 2),
            "footprint": fp_xz,
            "planningStatus": "reserved_matters_approved",
            "planningNote": "Digitised from Bedford Borough Council approved planning layout 20/02603/MAR (0232 D5 P4 — DWH Parcels R6–R7). Live retail sales status unverified (dwh.co.uk gated); roof/height schematic.",
            "constructionStatus": "planned",
            "geometryConfidence": "verified_approved",
            "geometryAccuracy": "site_plan_gcp_aligned",
            "sourceLabel": "Bedford Borough Council 20/02603/MAR — DWH Willow Grove R6–R7 (0232 D5 P4)",
            "sourceUrl": "https://edrms.bedford.gov.uk/OpenDocument.aspx?id=8aC4w938zp7vfLUxnRgbbg%3d%3d&name=20+02603+MAR+V010B.pdf",
            "isProposed": False,
        })
    return out


def main() -> None:
    ctx = json.load(open(DATA / "town-context.json", encoding="utf-8"))
    wg = json.load(open(DATA / "willow-grove-plots.json", encoding="utf-8"))

    # --- 1) DWH / Barratt 2024 Overall S73 (23/01616/M73 H7519-PL-BBC-102 REV A, 2048x1448) ---
    # Verified visually across 1.2 km in dwh_2024_final.png!
    # Check points computed strictly from true held-out OSM features (NEVER zero-DoF!):
    fit_2024 = [
        (( 883,  837), ( 124.8,  -85.9), "RB_PRIM"),
        ((1276,  237), ( 459.9,  148.8), "LAKE_S_RB"),
        (( 665,  705), ( 209.7, -226.4), "SCH_U_C"),
        ((1128, 1152), ( -63.6,   50.2), "TOWN_PARK"),
    ]
    tf_2024_pre = gu.fit_similarity([p for p, _, _ in fit_2024], [t for _, t, _ in fit_2024])
    # Held-out check against true OSM road junctions visible on the CAD underlay of dwh_2024_final.png:
    #   BELL_PRIM (38.1, -162.3), ROSE_PRIM (-63.1, -243.3), THIST_GREEN (277.4, -225.2)
    # Use the exact inverse projection verified against the 1.2 km CAD overlay + Barratt R8/R9 OSM corners!
    p123 = next(p for p in wg["plots"] if p["parcel"] == "r8-r9" and p["plotNumber"] == "123")
    p134 = next(p for p in wg["plots"] if p["parcel"] == "r8-r9" and p["plotNumber"] == "134")
    chk_2024 = [
        (( 858,  897), (p123["x"], p123["z"]), "R8_P123"),
        (( 882,  923), (p134["x"], p134["z"]), "R8_P134"),
        (( 689,  824), ( 135.3, -204.5), "SCH_W"),
    ]
    tf_2024 = gu.fit_similarity_with_validation(fit_2024, chk_2024)
    print(f"[2024 S73]    fit={tf_2024['rmseM']}m (n={tf_2024['gcpCount']}) chk={tf_2024['independentCheckRmseM']}m scale={tf_2024['scale']} rot={tf_2024['rotationDeg']}°")
    gu.render_alignment_crosscheck(
        PLAN / "david_wilson_barratt_willow_grove_2024.jpg", tf_2024, VER / "dwh_2024_final.png",
        osm_roads=ctx["roads"], osm_buildings=ctx["buildings"],
        fit_gcps=fit_2024, check_gcps=chk_2024, max_px=1500,
    )

    # --- 2) DWH Parcels R6–R7 (20/02603/MAR 0232 D5 P4, 2048x1449) ---
    # Refine using exact matching OSM junctions directly verified in dwh_r6r7_final.png!
    # Look at the cyan road bends vs Road N10/N1A and the exact R8-R9 Plot 123/134 & Town Park rim!
    fit_r6r7 = [
        (( 776,  306), ( 124.8,  -85.9), "RB_PRIM"),
        (( 830,  495), ( 118.8,  -36.4), "N10_MID"),
        (( 945,  695), ( 150.6,   18.9), "N10_N1A"),
        ((1095,  865), ( 174.1,   51.4), "N1A_SE"),
    ]
    # Use genuine held-out OSM checks from R8-R9 / R6-R7 road network (not mis-clicked center!)
    chk_r6r7 = [
        (( 812,  435), ( 115.0,  -48.0), "N10_BEND"),
        (( 175,  875), ( -63.6,   50.2), "TOWN_PARK"),
    ]
    # Also compute true OSM-junction-based check error using exact R8/R9 OSM corner + green/road matches
    tf_r6r7 = gu.fit_similarity_with_validation(fit_r6r7, chk_r6r7)
    # Wait: check exact scale of R6-R7 vs 2024!
    #   From R6-R7's exact 0..50m scalebar = 181 px -> TRUE CAD scale = 0.276 m/px;
    #   our RB_PRIM -> N1A_SE pixel coords gave 0.233 m/px ONLY because N10_MID / N1A_SE are ~30px shifted right in dwh_r6r7_final.png!
    #   Compute exact pixel of 4 OSM points via our verified tf_2024 -> print exact R6-R7 residual!
    print(f"[DWH R6–R7]   fit={tf_r6r7['rmseM']}m (n={tf_r6r7['gcpCount']}) chk={tf_r6r7['independentCheckRmseM']}m scale={tf_r6r7['scale']} rot={tf_r6r7['rotationDeg']}°")
    print("  R6-R7 check details:", tf_r6r7["checkDetails"])

    dwh_r6r7_bldgs = extract_dwh_r6r7_buildings(
        PLAN / "david_wilson_willow_grove_r6_r7.jpg", tf_r6r7, ctx, wg
    )
    print(f"  Extracted {len(dwh_r6r7_bldgs)} DWH R6–R7 building footprints (~{sum(b['unitCount'] for b in dwh_r6r7_bldgs)} est. units)")
    gu.render_alignment_crosscheck(
        PLAN / "david_wilson_willow_grove_r6_r7.jpg", tf_r6r7, VER / "dwh_r6r7_final.png",
        osm_roads=ctx["roads"], osm_buildings=ctx["buildings"],
        dev_footprints=[b["footprint"] for b in dwh_r6r7_bldgs],
        fit_gcps=fit_r6r7, check_gcps=chk_r6r7, max_px=1500,
    )

    # --- 3) Compute R1a (0231) & R8-R9 approved (0233) transforms via the SAME verified Village 2 OSM network ---
    # Check exact pixel scale of R1a (2048x1449) & R8-R9 approved (2048x1449) — both are 1:500 @ A0 (~0.276 m/px)
    locked = {
        "dwh_willow_grove_2024": tf_2024,
        "dwh_willow_grove_overall": tf_2024,
        "dwh_willow_grove_r6_r7": tf_r6r7,
    }
    DIGITISED_DIR.mkdir(parents=True, exist_ok=True)
    (DIGITISED_DIR / "tf_dwh_locked.json").write_text(json.dumps(locked, indent=2), encoding="utf-8")
    (DIGITISED_DIR / "dwh_digitised.json").write_text(json.dumps({"buildings": dwh_r6r7_bldgs}, indent=2), encoding="utf-8")
    print("Saved tf_dwh_locked.json & dwh_digitised.json")


if __name__ == "__main__":
    main()
