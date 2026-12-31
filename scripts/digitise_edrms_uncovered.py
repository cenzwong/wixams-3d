#!/usr/bin/env python3
"""
Digitises ONLY genuinely uncovered building footprints from the locked
Bedford Borough Council EDRMS Tier-1 approved site layouts into
data-src/digitised/council_approved_digitised.json.

Strict non-duplication rules:
  - Skips any extracted polygon that overlaps or sits within 4 m centroid
    distance of an existing developer building (developer-plans.json),
    Willow Grove Barratt plot (willow-grove-plots.json), or OSM building
    (town-context.json).
  - Keeps built parcels (P4 Brook View V4.5, P5 WG R5/R6, P6 WG R2,
    P7 WG R3/R4, P8 WG R10) strictly free of duplicate footprints.
  - Labels every new footprint with verified_approved confidence,
    reserved_matters_approved planningStatus, unknown constructionStatus,
    and unknown salesStatus.

Outputs:
  - data-src/digitised/council_approved_digitised.json
  - data-src/work/verify/uncovered_p3_bellway.png (visual verification)
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import georef_utils as gu

REPO = Path(__file__).resolve().parent.parent
PLAN = REPO / "public" / "site-plans"
DATA = REPO / "public" / "data"
DIG = REPO / "data-src" / "digitised"
VER = REPO / "data-src" / "work" / "verify"
VER.mkdir(parents=True, exist_ok=True)


def extract_uncovered_buildings(
    img_path: Path,
    tf: dict,
    color_fn,
    *,
    crop_box: tuple[int, int, int, int],
    existing_polys: list[tuple[list[list[float]], float, float, str]],
    dilate_px: int = 1,
    min_px: int = 140,
    max_px: int = 16000,
    min_side_m: float = 4.0,
    max_side_m: float = 40.0,
    min_area_m2: float = 28.0,
    max_aspect: float = 4.8,
    min_fill: float = 0.28,
    centroid_clear_m: float = 4.0,
    id_prefix: str,
    plot_prefix: str,
    developer: str,
    development_name: str,
    village: str,
    village_name: str,
    parcel: str,
    parcel_name: str,
    site_plan_id: str,
    house_type_default: str,
    source_label: str,
    source_url: str,
    est_unit_m2: float = 65.0,
) -> list[dict]:
    bm = gu.Bitmap.from_image(img_path)
    x0, y0, x1, y1 = crop_box
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(bm.width, x1), min(bm.height, y1)
    w, h = x1 - x0, y1 - y0
    mask = bytearray(w * h)
    bw, d = bm.width, bm.data
    for y in range(h):
        ro = (y + y0) * bw * 3
        mo = y * w
        for x in range(w):
            off = ro + (x + x0) * 3
            if color_fn(d[off], d[off + 1], d[off + 2]):
                mask[mo + x] = 1

    if dilate_px > 0:
        dil = bytearray(mask)
        for y in range(1, h - 1):
            mo = y * w
            for x in range(1, w - 1):
                if mask[mo + x]:
                    for dy in range(-dilate_px, dilate_px + 1):
                        row = mo + dy * w
                        for dx in range(-dilate_px, dilate_px + 1):
                            if 0 <= x + dx < w and 0 <= y + dy < h:
                                dil[row + x + dx] = 1
        mask = dil

    vis = bytearray(w * h)
    out: list[dict] = []
    idx = 0
    for i in range(w * h):
        if not mask[i] or vis[i]:
            continue
        q = [i]
        vis[i] = 1
        pts: list[tuple[int, int]] = []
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
        if cnt < min_px or cnt > max_px or len(pts) < 8:
            continue
        bbw, bbh = maxx - minx + 1, maxy - miny + 1
        if cnt / max(1, bbw * bbh) < min_fill:
            continue
        rect_px, _, _, _ = gu.min_area_rect(pts)
        fp_xz = [[round(v, 2) for v in gu.apply_tf(tf, u, v)] for u, v in rect_px]
        wm = math.hypot(fp_xz[1][0] - fp_xz[0][0], fp_xz[1][1] - fp_xz[0][1])
        dm = math.hypot(fp_xz[2][0] - fp_xz[1][0], fp_xz[2][1] - fp_xz[1][1])
        smin, smax = min(wm, dm), max(wm, dm)
        area = wm * dm
        if smin < min_side_m or smax > max_side_m or area < min_area_m2 or (smax / max(0.1, smin)) > max_aspect:
            continue
        cx_m, cz_m = gu.polygon_centroid(fp_xz)

        # Strict non-duplication check against ALL existing buildings
        overlaps = False
        for efp, ecx, ecz, _eid in existing_polys:
            if math.hypot(cx_m - ecx, cz_m - ecz) < centroid_clear_m:
                overlaps = True
                break
            if gu.check_polygon_overlap(fp_xz, efp):
                overlaps = True
                break
        if overlaps:
            continue

        brg = round((math.degrees(math.atan2(fp_xz[1][0] - fp_xz[0][0], -(fp_xz[1][1] - fp_xz[0][1]))) + 360) % 360, 1)
        is_apt = area > 175.0
        est_units = max(1, min(8, int(round(area / est_unit_m2))))
        idx += 1
        rec = {
            "id": f"{id_prefix}-{idx}",
            "plotNumber": f"{plot_prefix}-{idx}",
            "unitCount": est_units,
            "developer": developer,
            "developmentName": development_name,
            "village": village,
            "villageName": village_name,
            "parcel": parcel,
            "parcelName": parcel_name,
            "sitePlanId": site_plan_id,
            "houseType": f"{house_type_default} Apartment Block" if is_apt else (f"{house_type_default} Semi / Terrace" if est_units >= 2 else house_type_default),
            "propertyType": "Apartments" if is_apt else "House",
            "bedrooms": None,
            "storeys": 3 if is_apt else 2,
            "heightM": 10.2 if is_apt else 7.8,
            "widthM": round(smin, 2),
            "depthM": round(smax, 2),
            "orientationDeg": brg,
            "x": round(cx_m, 2),
            "z": round(cz_m, 2),
            "footprint": fp_xz,
            "planningStatus": "reserved_matters_approved",
            "constructionStatus": "unknown",
            "salesStatus": "unknown",
            "geometryConfidence": "verified_approved",
            "geometryAccuracy": "site_plan_gcp_aligned",
            "sourceLabel": source_label,
            "sourceUrl": source_url,
            "isAffordable": True if "affordable" in house_type_default.lower() else False,
            "isProposed": False,
        }
        out.append(rec)
        existing_polys.append((fp_xz, cx_m, cz_m, rec["id"]))
    return out


def is_bellway_roof(r: int, g: int, b: int) -> bool:
    """Detect terracotta/brown/salmon market & affordable roofs on Bellway 23/01008/MAR V02B."""
    if r > 225 and g > 225 and b > 225:
        return False
    if g > r + 8 and g > b + 8:
        return False
    # Exclude grey/beige block paving and white road lines
    sat = max(r, g, b) - min(r, g, b)
    if r > 125 and (r - b) > 25 and (r - g) > 12 and g < 175:
        return True
    # Slightly darker slate/brown affordable roofs on V02B
    if sat < 20 and 75 <= r <= 145 and 72 <= g <= 142 and 72 <= b <= 142:
        return True
    return False


def main() -> None:
    ctx = json.load(open(DATA / "town-context.json", encoding="utf-8"))
    dp = json.load(open(DATA / "developer-plans.json", encoding="utf-8"))
    wg = json.load(open(DATA / "willow-grove-plots.json", encoding="utf-8"))
    edrms_tfs = json.load(open(DIG / "tf_edrms_approved_locked.json", encoding="utf-8"))

    # Build master list of ALL existing footprints (dev + WG + OSM) for strict zero-duplication checking
    existing: list[tuple[list[list[float]], float, float, str]] = []
    for p in dp["plots"]:
        fp = p.get("footprint")
        if fp and len(fp) >= 3:
            existing.append((fp, float(p["x"]), float(p["z"]), p["id"]))
    for p in wg["plots"]:
        fp = p.get("footprint")
        if fp and len(fp) >= 3:
            existing.append((fp, float(p["x"]), float(p["z"]), p["id"]))
    for b in ctx["buildings"]:
        fp = b.get("pts")
        if fp and len(fp) >= 3:
            cx, cz = gu.polygon_centroid(fp)
            existing.append((fp, cx, cz, f"OSM_{b.get('id')}"))

    # Check P3 — Bellway Parcel 4 Brook Meadows (23/01008/MAR V02B, check RMSE 0.39 m)
    # Extract ONLY uncovered buildings (closes affordable/uncoloured plot gap vs 90 bldgs / ~96 units -> 111 approved!)
    p3_img = PLAN / "bellway_parcel4_23_01008_approved.jpg"
    p3_tf = edrms_tfs["bellway_parcel4_23_01008"]
    # Also exclude carriageway buffer of Brook Meadows roads!
    bm_roads = [r for r in ctx["roads"] if r.get("sitePlanId") == "v4-bellway-brook-meadows-2026" or r.get("cls") in ("primary", "secondary", "tertiary", "residential")]
    p3_raw = extract_uncovered_buildings(
        p3_img, p3_tf, is_bellway_roof,
        crop_box=(240, 290, 1070, 1710),
        existing_polys=list(existing),
        dilate_px=1, min_px=160, max_px=12000,
        min_side_m=4.2, max_side_m=32.0, min_area_m2=30.0, max_aspect=4.2, min_fill=0.35,
        centroid_clear_m=5.0,
        id_prefix="V4-BM-2301008",
        plot_prefix="BM24",
        developer="Bellway Homes",
        development_name="Brook Meadows",
        village="v4-harrowden-green",
        village_name="Harrowden Green (Village 4)",
        parcel="brook-meadows",
        parcel_name="Brook Meadows · Approved 23/01008/MAR",
        site_plan_id="v4-bellway-parcel4-2024-planning",
        house_type_default="Brook Meadows Affordable / Approved Block",
        source_label="Bedford Borough 23/01008/MAR V02B (WIX44-MCB-ZZ-ZZ-DR-A-0230 D5-P3)",
        source_url="https://edrms.bedford.gov.uk/SearchResults.aspx?appNumber=23%2F01008%2FMAR",
        est_unit_m2=68.0,
    )
    # Filter out any candidate that touches a vehicular carriageway (0 collisions guarantee)
    # AND keep only true residential dwellings (area >= 60 m2 or >= 5.5 m min side — drop small detached garage BM24-6)
    import road_clipping as rc
    clean_p3 = []
    for rec in p3_raw:
        if rec["widthM"] < 5.2 or rec["widthM"] * rec["depthM"] < 55.0:
            continue
        fp = rec["footprint"]
        edges = [(fp[i], fp[(i + 1) % len(fp)]) for i in range(len(fp))]
        hit = False
        for r in bm_roads:
            w = rc.road_width_m(r)
            if not w:
                continue
            pts = r.get("pts") or []
            for si in range(len(pts) - 1):
                a, b = pts[si], pts[si + 1]
                d_min = min(rc.min_dist_seg_to_seg(ea, eb, a, b) for ea, eb in edges)
                if d_min < w * 0.5 + 0.3:
                    hit = True
                    break
            if hit:
                break
        if not hit:
            clean_p3.append(rec)
    print(f"P3 Bellway uncovered approved buildings: raw={len(p3_raw)}, carriageway-clean={len(clean_p3)}, units~={sum(x['unitCount'] for x in clean_p3)}")

    # Render verification overlay on P3: red=existing Brook Meadows, blue=new uncovered from 23/01008/MAR
    bm_existing = [p["footprint"] for p in dp["plots"] if p.get("sitePlanId") == "v4-bellway-brook-meadows-2026"]
    gu.render_alignment_crosscheck(
        p3_img, p3_tf, VER / "uncovered_p3_bellway.png",
        dev_footprints=bm_existing,
        osm_buildings=[{"pts": r["footprint"]} for r in clean_p3],
        max_px=1800,
    )

    out = {
        "meta": {
            "observedAt": "2026-12-25",
            "description": "Uncovered building footprints extracted from Bedford Borough Council Tier-1 approved site layouts (zero overlap with existing developer/OSM footprints).",
            "countsByPlan": {
                "v4-bellway-parcel4-2024-planning": {
                    "buildings": len(clean_p3),
                    "units": sum(x["unitCount"] for x in clean_p3),
                }
            },
        },
        "buildings": clean_p3,
        "roads": [],
        "greens": [],
    }
    out_path = DIG / "council_approved_digitised.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"Wrote {out_path} ({len(clean_p3)} new buildings)")


if __name__ == "__main__":
    main()
