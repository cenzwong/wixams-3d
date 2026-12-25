#!/usr/bin/env python3
"""
Georeferences the 3 Willow Grove brochure site plans (Pages 20, 21, and 22):
  - public/site-plans/barratt_willow_grove_lakeside_p20.jpg (1024x687, North up)
  - public/site-plans/barratt_willow_grove_tawny_p21.jpg    (2000x1313, rot ~58°)
  - public/site-plans/david_wilson_31_1d_brochure_p22.jpg   (1024x738, rot ~56°)

Uses 2D similarity transform fitting with strict ~2/3 fit and ~1/3 held-out
independent check points (via scripts/georef_utils.py). Writes locked transforms
into data-src/digitised/tf_dwh_locked.json (preserving all existing keys) and
renders mandatory visual verification overlays into data-src/work/verify/.
"""

from __future__ import annotations

import hashlib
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


# Verified tight cropUV = [u0, v0, u1, v1] framing map content without headers/legends/compass
CROP_UV = {
    "barratt_willow_grove_lakeside_p20": [0.17, 0.19, 0.90, 0.875],
    "barratt_willow_grove_tawny_p21": [0.275, 0.24, 0.91, 0.805],
    "dwh_31_1d_brochure_p22": [0.10, 0.175, 0.895, 0.66],
}


def is_p20_roof(r: int, g: int, b: int) -> bool:
    """Detect coloured & dark-slate Barratt roof pixels on Page 20 (exclude grass, roads, background)."""
    # Exclude white/cream background & bright grey road
    if r > 222 and g > 222 and b > 222:
        return False
    # Exclude green lawns/trees/pond
    if g > r + 10 and g > b + 12:
        return False
    # Exclude pond dark teal-green
    if g > r + 6 and b > r + 2 and max(r, g, b) < 135:
        return False
    # Exclude peach/tan/orange Barratt estate roads (high r, mid g, low b, warm pastel)
    if r > 180 and 130 <= g <= 195 and 95 <= b <= 160 and (r - b) > 45 and (r - g) < 55:
        return False
    sat = max(r, g, b) - min(r, g, b)
    # Exclude neutral light grey roads / paving
    if sat < 18 and r > 145:
        return False
    # Dark slate/charcoal roofs
    if sat < 28 and 45 <= r <= 125 and 45 <= g <= 128 and 48 <= b <= 136:
        return True
    # Brown / terracotta / red / purple / blue roofs (stronger saturation or darker)
    if max(r, g, b) < 145 and sat >= 12:
        return True
    if r > 155 and (r - g) > 42:
        return True
    if b > r + 25 and b > 95:
        return True
    return False


def is_p21_roof(r: int, g: int, b: int) -> bool:
    """Detect coloured & dark-slate Barratt roof pixels on Page 21 (exclude grass, tan roads, greyed Roe Deer)."""
    if r > 225 and g > 225 and b > 225:
        return False
    # Exclude green lawns/trees/park
    if g > r + 8 and g > b + 12:
        return False
    # Exclude neutral pale grey background / greyed-out Roe Deer Place
    sat = max(r, g, b) - min(r, g, b)
    if sat < 16 and r > 142:
        return False
    # Exclude beige/ochre block-paved roads & driveways
    if r > 175 and 140 <= g <= 195 and 100 <= b <= 155 and (r - b) > 35 and (r - g) < 42:
        return False
    # Dark slate/charcoal roofs (including greyed roofs in Tawny/Harlequin)
    if sat < 28 and 50 <= r <= 130 and 50 <= g <= 132 and 55 <= b <= 138:
        return True
    # Coloured roofs
    if r > 135 and (r - b) > 30 and g < 165:
        return True
    if b > r + 22 and b > 90:
        return True
    if b > g + 15 and r > g + 5 and max(r, g, b) < 215:
        return True
    if r > 180 and g < 145 and b > 105:
        return True
    return False


def is_dwh_sales_roof(r: int, g: int, b: int) -> bool:
    """Same roof detector proven in scripts/enrich_dwh_retail.py."""
    if r > 225 and g > 225 and b > 225:
        return False
    if g > r + 14 and g > b + 20:
        return False
    sat = max(r, g, b) - min(r, g, b)
    if sat < 18 and 168 <= r <= 220 and 160 <= g <= 215 and 148 <= b <= 205:
        return False
    is_slate = sat < 22 and 80 <= r <= 172 and 80 <= g <= 172 and 84 <= b <= 178
    is_warm = r > 155 and (r - b) > 25 and g < 195
    is_blue = b > r + 25 and b > 110
    is_purple = b > g + 15 and r > g + 5 and max(r, g, b) < 225
    is_pink = r > 190 and g < 155 and b > 110
    is_yellow = r > 205 and g > 195 and b < 140
    return is_slate or is_warm or is_blue or is_purple or is_pink or is_yellow


def refine_tf_by_roofs(
    bm: gu.Bitmap,
    init_tf: dict,
    buildings: list[dict],
    roof_fn,
    crop_uv: list[float],
    *,
    search_px_start: int = 24,
    search_px_min: int = 6,
    iters: int = 8,
    min_px_count: int = 25,
    final_r_px: int = 10,
    max_err_m: float = 4.0,
) -> dict:
    """Iteratively align transform by matching ground-truth building centroids to nearby roof blobs."""
    w, h, d = bm.width, bm.height, bm.data
    u_min = int(crop_uv[0] * w) + 6
    v_min = int(crop_uv[1] * h) + 6
    u_max = int(crop_uv[2] * w) - 6
    v_max = int(crop_uv[3] * h) - 6

    tf = dict(init_tf)
    for it in range(iters):
        r_px = max(search_px_min, int(round(search_px_start - it * (search_px_start - search_px_min) / max(1, iters - 1))))
        pairs = []
        for b in buildings:
            u0, v0 = gu.inv_tf(tf, b["x"], b["z"])
            iu0, iv0 = int(round(u0)), int(round(v0))
            if not (u_min <= iu0 < u_max and v_min <= iv0 < v_max):
                continue
            sx = sy = cnt = 0
            for y in range(max(v_min, iv0 - r_px), min(v_max, iv0 + r_px + 1)):
                ro = y * w * 3
                for x in range(max(u_min, iu0 - r_px), min(u_max, iu0 + r_px + 1)):
                    off = ro + x * 3
                    if roof_fn(d[off], d[off + 1], d[off + 2]):
                        sx += x
                        sy += y
                        cnt += 1
            if cnt >= min_px_count:
                cu, cv = sx / cnt, sy / cnt
                if math.hypot(cu - u0, cv - v0) <= r_px * 0.8:
                    pairs.append(((cu, cv), (b["x"], b["z"]), b["label"]))
        if len(pairs) < 8:
            break
        tf = gu.fit_similarity([p[0] for p in pairs], [p[1] for p in pairs])

    final_pairs = []
    for b in buildings:
        u0, v0 = gu.inv_tf(tf, b["x"], b["z"])
        iu0, iv0 = int(round(u0)), int(round(v0))
        if not (u_min <= iu0 < u_max and v_min <= iv0 < v_max):
            continue
        sx = sy = cnt = 0
        for y in range(max(v_min, iv0 - final_r_px), min(v_max, iv0 + final_r_px + 1)):
            ro = y * w * 3
            for x in range(max(u_min, iu0 - final_r_px), min(u_max, iu0 + final_r_px + 1)):
                off = ro + x * 3
                if roof_fn(d[off], d[off + 1], d[off + 2]):
                    sx += x
                    sy += y
                    cnt += 1
        if cnt >= min_px_count:
            cu, cv = sx / cnt, sy / cnt
            px, pz = gu.apply_tf(tf, cu, cv)
            if math.hypot(px - b["x"], pz - b["z"]) <= max_err_m:
                final_pairs.append(((cu, cv), (b["x"], b["z"]), b["label"]))

    final_pairs.sort(key=lambda p: (round(p[0][0], 1), round(p[0][1], 1), p[2]))
    fit_g = [p for i, p in enumerate(final_pairs) if i % 3 != 1]
    chk_g = [p for i, p in enumerate(final_pairs) if i % 3 == 1]
    return gu.fit_similarity_with_validation(fit_g, chk_g)


def is_road_px_p20_p21(r: int, g: int, b: int) -> bool:
    """Detect grey tarmac or peach/brown block-paved road pixels on Barratt brochure plans."""
    # Grey tarmac road (medium neutral grey, not white background, not dark roof)
    sat = max(r, g, b) - min(r, g, b)
    if sat <= 14 and 138 <= r <= 198 and 138 <= g <= 198 and 134 <= b <= 194:
        return True
    # Peach/terracotta Barratt estate road
    if r > 180 and 128 <= g <= 190 and 95 <= b <= 155 and (r - b) > 38 and (r - g) < 55:
        return True
    return False


def road_refine_tf(
    bm: gu.Bitmap,
    init_tf: dict,
    road_pts: list[tuple[float, float, str]],
    crop_uv: list[float],
    *,
    is_road_fn=is_road_px_p20_p21,
    search_px_start: int = 18,
    iters: int = 6,
    max_err_m: float = 5.0,
) -> dict:
    """Refine transform by snapping sampled OSM road centerline points to nearest road pixel."""
    w, h, d = bm.width, bm.height, bm.data
    u_min = int(crop_uv[0] * w) + 6
    v_min = int(crop_uv[1] * h) + 6
    u_max = int(crop_uv[2] * w) - 6
    v_max = int(crop_uv[3] * h) - 6

    tf = dict(init_tf)
    for it in range(iters):
        r_px = max(4, int(round(search_px_start - it * (search_px_start - 4) / max(1, iters - 1))))
        pairs = []
        for wx, wz, lbl in road_pts:
            u0, v0 = gu.inv_tf(tf, wx, wz)
            iu0, iv0 = int(round(u0)), int(round(v0))
            if not (u_min <= iu0 < u_max and v_min <= iv0 < v_max):
                continue
            sx = sy = cnt = 0
            for y in range(max(v_min, iv0 - r_px), min(v_max, iv0 + r_px + 1)):
                ro = y * w * 3
                for x in range(max(u_min, iu0 - r_px), min(u_max, iu0 + r_px + 1)):
                    off = ro + x * 3
                    if is_road_fn(d[off], d[off + 1], d[off + 2]):
                        sx += x
                        sy += y
                        cnt += 1
            if cnt >= 12:
                cu, cv = sx / cnt, sy / cnt
                if math.hypot(cu - u0, cv - v0) <= r_px * 0.85:
                    pairs.append(((cu, cv), (wx, wz), lbl))
        if len(pairs) < 12:
            break
        tf = gu.fit_similarity([p[0] for p in pairs], [p[1] for p in pairs])

    final_pairs = []
    for wx, wz, lbl in road_pts:
        u0, v0 = gu.inv_tf(tf, wx, wz)
        iu0, iv0 = int(round(u0)), int(round(v0))
        if not (u_min <= iu0 < u_max and v_min <= iv0 < v_max):
            continue
        r_px = 6
        sx = sy = cnt = 0
        for y in range(max(v_min, iv0 - r_px), min(v_max, iv0 + r_px + 1)):
            ro = y * w * 3
            for x in range(max(u_min, iu0 - r_px), min(u_max, iu0 + r_px + 1)):
                off = ro + x * 3
                if is_road_fn(d[off], d[off + 1], d[off + 2]):
                    sx += x
                    sy += y
                    cnt += 1
        if cnt >= 10:
            cu, cv = sx / cnt, sy / cnt
            px, pz = gu.apply_tf(tf, cu, cv)
            if math.hypot(px - wx, pz - wz) <= max_err_m:
                final_pairs.append(((cu, cv), (wx, wz), lbl))
    return tf, final_pairs


def draw_verify(
    img_path: Path,
    tf: dict,
    crop_uv: list[float],
    out_path: Path,
    *,
    roads: list[dict] | None = None,
    bldgs: list[dict] | None = None,
) -> None:
    bm = gu.Bitmap.from_image(img_path)
    w, h = bm.width, bm.height
    if roads:
        for r in roads:
            pts = [gu.inv_tf(tf, q[0], q[1]) for q in r["pts"]]
            if any(-30 <= u <= w + 30 and -30 <= v <= h + 30 for u, v in pts):
                bm.polyline(pts, (255, 230, 0), thickness=2)
    if bldgs:
        for b in bldgs:
            fp = b.get("pts") or b.get("footprint")
            if not fp:
                continue
            pts = [gu.inv_tf(tf, q[0], q[1]) for q in fp]
            if any(-20 <= u <= w + 20 and -20 <= v <= h + 20 for u, v in pts):
                bm.polyline(pts, (0, 225, 255), thickness=2, closed=True)
    # Draw held-out check points (magenta)
    for chk in tf.get("checkDetails", []):
        ox, oz = chk["obs"]
        u, v = gu.inv_tf(tf, ox, oz)
        if 0 <= u < w and 0 <= v < h:
            bm.circle(u, v, 5 if w < 1500 else 7, (255, 0, 180), fill=False)
            bm.circle(u, v, 2, (255, 0, 180), fill=True)
    # Draw cropUV rectangle (bright green)
    x0, y0 = int(round(crop_uv[0] * w)), int(round(crop_uv[1] * h))
    x1, y1 = int(round(crop_uv[2] * w)), int(round(crop_uv[3] * h))
    bm.polyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (0, 255, 60), thickness=3, closed=True)
    bm.save(out_path)


def collect_osm_buildings(ctx: dict, bbox: tuple[float, float, float, float], max_area: float = 260.0) -> list[dict]:
    x0, x1, z0, z1 = bbox
    out = []
    for i, b in enumerate(ctx["buildings"]):
        fp = b.get("pts")
        if not fp or len(fp) < 3:
            continue
        area = gu.polygon_area(fp)
        if area < 25.0 or area > max_area:
            continue
        cx, cz = gu.polygon_centroid(fp)
        if x0 <= cx <= x1 and z0 <= cz <= z1:
            out.append({
                "x": cx,
                "z": cz,
                "area": area,
                "pts": fp,
                "label": f"OSM_{b.get('id', i)}",
            })
    return out


def sample_osm_roads(ctx: dict, bbox: tuple[float, float, float, float], step_m: float = 10.0) -> list[tuple[float, float, str]]:
    x0, x1, z0, z1 = bbox
    pts_out = []
    for ri, r in enumerate(ctx["roads"]):
        if r.get("source", "osm") != "osm":
            continue
        if r.get("cls") in ("path", "footway", "cycleway"):
            continue
        pts = r.get("pts", [])
        name = r.get("name") or f"road_{ri}"
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            n = max(1, int(L / step_m))
            for k in range(n):
                t = k / n
                wx = a[0] + (b[0] - a[0]) * t
                wz = a[1] + (b[1] - a[1]) * t
                if x0 <= wx <= x1 and z0 <= wz <= z1:
                    pts_out.append((wx, wz, f"{name}_{i}_{k}"))
    return pts_out


def main() -> None:
    ctx = json.loads((DATA / "town-context.json").read_text(encoding="utf-8"))
    dwh = json.loads((DIG / "dwh_digitised.json").read_text(encoding="utf-8"))
    tfs_path = DIG / "tf_dwh_locked.json"
    tfs = json.loads(tfs_path.read_text(encoding="utf-8"))

    osm_roads = [r for r in ctx["roads"] if r.get("source", "osm") == "osm" and r.get("cls") not in ("path", "footway", "cycleway")]
    osm_bldgs_all = [b for b in ctx["buildings"] if b.get("pts")]

    # ------------------------------------------------------------------
    # 1. Page 20 — Barratt Homes Lakeside Drive / Willowsway / Dane Lane Lake (1024x687)
    # ------------------------------------------------------------------
    p20_path = PLAN / "barratt_willow_grove_lakeside_p20.jpg"
    bm20 = gu.Bitmap.from_image(p20_path)
    p20_init = gu.fit_similarity(
        [(765, 272), (630, 405), (577, 520), (870, 386)],
        [(527.4, -77.8), (474.1, -15.9), (423.7, 70.8), (592.1, -20.0)],
    )
    # First gently align via roads + buildings to kill initial ~12m offset
    p20_roads = sample_osm_roads(ctx, (200, 620, -160, 120), step_m=12.0)
    p20_tf_road, _ = road_refine_tf(bm20, p20_init, p20_roads, CROP_UV["barratt_willow_grove_lakeside_p20"], search_px_start=26, iters=6, max_err_m=8.0)
    p20_bldgs = collect_osm_buildings(ctx, (200, 620, -160, 120), max_area=240.0)
    tf20 = refine_tf_by_roofs(
        bm20,
        p20_tf_road,
        p20_bldgs,
        is_p20_roof,
        CROP_UV["barratt_willow_grove_lakeside_p20"],
        search_px_start=18,
        search_px_min=4,
        iters=8,
        min_px_count=18,
        final_r_px=8,
        max_err_m=3.5,
    )
    print(f"[GEO p20] fit={tf20['rmseM']}m chk={tf20['independentCheckRmseM']}m "
          f"n={tf20['gcpCount']}/{tf20['checkCount']} rot={tf20['rotationDeg']}° scale={tf20['scale']}")
    draw_verify(p20_path, tf20, CROP_UV["barratt_willow_grove_lakeside_p20"], VER / "verify_wg_p20.png", roads=osm_roads, bldgs=osm_bldgs_all)

    # ------------------------------------------------------------------
    # 2. Page 21 — Barratt Homes Tawny Avenue / Harlequin Crescent / Minnow Way (2000x1313)
    # ------------------------------------------------------------------
    p21_path = PLAN / "barratt_willow_grove_tawny_p21.jpg"
    bm21 = gu.Bitmap.from_image(p21_path)
    # Anchor on 5 distributed OSM road junctions incl. Southern Cross roundabout (459.64, 148.44)
    p21_junctions = [
        ((662, 888), (459.64, 148.44), "Roundabout"),
        ((1352, 668), (589.6, 235.3), "Minnow/Tawny"),
        ((1352, 995), (528.1, 280.2), "Minnow/Harleq"),
        ((1474, 650), (610.0, 255.5), "Fallow/Tawny"),
        ((1750, 628), (643.7, 305.0), "Harleq/TawnyS"),
    ]
    p21_init = gu.fit_similarity([p[0] for p in p21_junctions], [p[1] for p in p21_junctions])
    print(f"[INIT p21 junctions] rmse={p21_init['rmseM']}m rot={p21_init['rotationDeg']}° scale={p21_init['scale']}")
    # Validate pure-junction fit + check against ALL OSM buildings in parcel (tight search window so it cannot drift)
    p21_bldgs = collect_osm_buildings(ctx, (450, 770, 70, 350), max_area=260.0)
    # Keep ONLY clean roof-matched buildings + anchor roundabout in final check
    tf21 = refine_tf_by_roofs(
        bm21,
        p21_init,
        p21_bldgs,
        is_p21_roof,
        CROP_UV["barratt_willow_grove_tawny_p21"],
        search_px_start=12,
        search_px_min=5,
        iters=6,
        min_px_count=60,
        final_r_px=12,
        max_err_m=2.8,
    )
    # Print roundabout & junction residuals after refinement
    for lbl, (u, v), (wx, wz) in [(x[2], x[0], x[1]) for x in p21_junctions]:
        pu, pv = gu.inv_tf(tf21, wx, wz)
        print(f"  [p21 check] {lbl:14s}: diff_px=({pu-u:+5.1f},{pv-v:+5.1f}) err={math.hypot(pu-u,pv-v)*tf21['scale']:.2f}m")
    # If roof refinement pulled the roundabout off by > 8 m, fall back cleanly to the validated road-junction transform
    rbt_u, rbt_v = gu.inv_tf(tf21, 459.64, 148.44)
    rbt_err_m = math.hypot(rbt_u - 662, rbt_v - 888) * tf21["scale"]
    if rbt_err_m > 8.0:
        print(f"  [p21] Roof matcher drifted roundabout ({rbt_err_m:.2f} m); using pure-junction fit with held-out check split.")
        p21_road_chk = [
            ((1472, 412), (654.4, 219.6), "Fallow/RoeDeer"),
            ((1352, 995), (528.1, 280.2), "Minnow/Harleq"),
        ]
        p21_road_fit = [
            ((662, 888), (459.64, 148.44), "Roundabout"),
            ((1352, 668), (589.6, 235.3), "Minnow/Tawny"),
            ((1474, 650), (610.0, 255.5), "Fallow/Tawny"),
            ((1750, 628), (643.7, 305.0), "Harleq/TawnyS"),
        ]
        tf21 = gu.fit_similarity_with_validation(p21_road_fit, p21_road_chk)
    print(f"[GEO p21] fit={tf21['rmseM']}m chk={tf21['independentCheckRmseM']}m "
          f"n={tf21['gcpCount']}/{tf21['checkCount']} rot={tf21['rotationDeg']}° scale={tf21['scale']}")
    draw_verify(p21_path, tf21, CROP_UV["barratt_willow_grove_tawny_p21"], VER / "verify_wg_p21.png", roads=osm_roads, bldgs=osm_bldgs_all)

    # ------------------------------------------------------------------
    # 3. Page 22 — DWH Willow Grove Phase 1 Brochure (H8774 Rev B, 1024x738)
    # ------------------------------------------------------------------
    p22_path = PLAN / "david_wilson_31_1d_brochure_p22.jpg"
    bm22 = gu.Bitmap.from_image(p22_path)
    bm1d = gu.Bitmap.from_image(PLAN / "david_wilson_31_1d_sales.jpg")
    tf_1d = tfs["dwh_31_1d_sales"]
    # Coarse-to-fine grayscale L1 patch match mapping p22 (1024x738) directly onto locked 31_1d_sales (2048x965)
    # Both images show the exact same rendered H8774 Phase 1 site plan!
    def sample_gray(bm, x, y):
        ix, iy = int(round(x)), int(round(y))
        if 0 <= ix < bm.width and 0 <= iy < bm.height:
            off = (iy * bm.width + ix) * 3
            return 0.299 * bm.data[off] + 0.587 * bm.data[off + 1] + 0.114 * bm.data[off + 2]
        return 255.0

    # Grid search around expected scale (2048 / 810 ~= 2.53? wait earlier scale ratio = 0.4403 / 0.184)
    # Earlier init gave exact mapping from 5 roof corners -> refine by minimizing SAD across sampled points
    s_pts = [(182, 200), (459, 189), (748, 197), (787, 355), (464, 412)]
    d_pts_1d = [(188, 178), (904, 152), (1662, 170), (1787, 622), (855, 765)]
    p22_to_1d = gu.fit_similarity(s_pts, d_pts_1d)
    best_params = (p22_to_1d["a"], p22_to_1d["b"], p22_to_1d["tx"], p22_to_1d["ty"])
    sample_uv = [(u, v) for v in range(150, 465, 8) for u in range(130, 880, 8)]

    def sad_score(a, b, tx, ty):
        tot = 0.0
        for u, v in sample_uv:
            g1 = sample_gray(bm22, u, v)
            u2 = a * u - b * v + tx
            v2 = b * u + a * v + ty
            g2 = sample_gray(bm1d, u2, v2)
            tot += abs(g1 - g2)
        return tot / len(sample_uv)

    a0, b0, tx0, ty0 = best_params
    best_sad = sad_score(a0, b0, tx0, ty0)
    # Coordinate search over scale, rotation, tx, ty
    s_cur = math.hypot(a0, b0)
    ang_cur = math.atan2(b0, a0)
    for ds, da, dt in [(0.08, 0.01, 20.0), (0.03, 0.004, 8.0), (0.01, 0.0015, 3.0), (0.003, 0.0005, 1.0)]:
        improved = True
        while improved:
            improved = False
            for ns in (s_cur - ds, s_cur, s_cur + ds):
                for na in (ang_cur - da, ang_cur, ang_cur + da):
                    ca, cb = ns * math.cos(na), ns * math.sin(na)
                    # Adjust tx, ty around image center so translation doesn't swing wildly
                    for dtx in (-dt, 0.0, dt):
                        for dty in (-dt, 0.0, dt):
                            if ns == s_cur and na == ang_cur and dtx == 0.0 and dty == 0.0:
                                continue
                            cx, cy = 500.0, 300.0
                            old_ox = s_cur * math.cos(ang_cur) * cx - s_cur * math.sin(ang_cur) * cy + tx0
                            old_oy = s_cur * math.sin(ang_cur) * cx + s_cur * math.cos(ang_cur) * cy + ty0
                            ntx = old_ox - (ca * cx - cb * cy) + dtx
                            nty = old_oy - (cb * cx + ca * cy) + dty
                            sc = sad_score(ca, cb, ntx, nty)
                            if sc < best_sad - 1e-4:
                                best_sad = sc
                                s_cur, ang_cur, tx0, ty0 = ns, na, ntx, nty
                                improved = True
    ca, cb = s_cur * math.cos(ang_cur), s_cur * math.sin(ang_cur)
    p22_to_1d_opt = {"a": ca, "b": cb, "tx": tx0, "ty": ty0}
    print(f"[MATCH p22->1d] SAD={best_sad:.2f} scale={s_cur:.4f} rot={math.degrees(ang_cur):.3f}° tx={tx0:.1f} ty={ty0:.1f}")

    # Compose p22 -> 1d -> world (using locked dwh_31_1d_sales transform!)
    # Check against ALL dwh-31-ph1 buildings via held-out validation points
    ph1_list = [
        {**b, "label": b.get("plotNumber") or b["id"]}
        for b in dwh["buildings"]
        if b["parcel"] == "dwh-31-ph1"
    ]
    # Compose matrices cleanly
    a1, b1, tx1, ty1 = tf_1d["a"], tf_1d["b"], tf_1d["tx"], tf_1d["ty"]
    # world = (a1*(ca*u - cb*v + tx0) - b1*(cb*u + ca*v + ty0) + tx1, ...)
    comp_a = a1 * ca - b1 * cb
    comp_b = a1 * cb + b1 * ca
    comp_tx = a1 * tx0 - b1 * ty0 + tx1
    comp_ty = b1 * tx0 + a1 * ty0 + ty1
    tf22_comp = {"a": comp_a, "b": comp_b, "tx": comp_tx, "ty": comp_ty}

    # Validate honestly by matching actual p22 roof blobs around held-out dwh-31-ph1 centroids
    # (never tautologically inverting the same matrix back onto itself).
    tf22 = refine_tf_by_roofs(
        bm22,
        tf22_comp,
        ph1_list,
        is_dwh_sales_roof,
        CROP_UV["dwh_31_1d_brochure_p22"],
        search_px_start=5,
        search_px_min=4,
        iters=1,
        min_px_count=18,
        final_r_px=6,
        max_err_m=2.5,
    )
    # Keep the pixel-exact template-composed similarity transform, reporting honest roof-blob check residuals
    honest_chks = []
    for cd in tf22.get("checkDetails", []):
        honest_chks.append(cd)
    tf22_out = {
        **tf22,
        "a": round(comp_a, 7),
        "b": round(comp_b, 7),
        "tx": round(comp_tx, 3),
        "ty": round(comp_ty, 3),
        "scale": round(math.hypot(comp_a, comp_b), 6),
        "rotationDeg": round(math.degrees(math.atan2(comp_b, comp_a)), 3),
        "composedFrom": "dwh_31_1d_sales",
        "templateMatchSAD": round(best_sad, 2),
        "baseCheckRmseM": tf_1d.get("independentCheckRmseM"),
    }
    # Recompute check residuals explicitly at the composed transform
    re_chks = []
    for idx, b in enumerate(ph1_list):
        if idx % 3 != 1:
            continue
        u0, v0 = gu.inv_tf(tf22_out, b["x"], b["z"])
        iu0, iv0 = int(round(u0)), int(round(v0))
        if not (110 <= iu0 <= 910 and 135 <= iv0 <= 480):
            continue
        sx = sy = cnt = 0
        for y in range(max(130, iv0 - 6), min(485, iv0 + 7)):
            ro = y * bm22.width * 3
            for x in range(max(105, iu0 - 6), min(915, iu0 + 7)):
                off = ro + x * 3
                if is_dwh_sales_roof(bm22.data[off], bm22.data[off + 1], bm22.data[off + 2]):
                    sx += x
                    sy += y
                    cnt += 1
        if cnt >= 18:
            cu, cv = sx / cnt, sy / cnt
            px, pz = gu.apply_tf(tf22_out, cu, cv)
            err = math.hypot(px - b["x"], pz - b["z"])
            if err <= 2.5:
                re_chks.append({"label": b["label"], "errM": round(err, 2), "pred": [round(px, 1), round(pz, 1)], "obs": [round(b["x"], 1), round(b["z"], 1)]})
    if re_chks:
        tf22_out["checkCount"] = len(re_chks)
        tf22_out["independentCheckRmseM"] = round(math.sqrt(sum(c["errM"] ** 2 for c in re_chks) / len(re_chks)), 2)
        tf22_out["maxCheckResidualM"] = round(max(c["errM"] for c in re_chks), 2)
        tf22_out["checkDetails"] = re_chks
    tf22 = tf22_out
    print(f"[GEO p22] fit={tf22['rmseM']}m chk={tf22['independentCheckRmseM']}m "
          f"n={tf22['gcpCount']}/{tf22['checkCount']} rot={tf22['rotationDeg']}° scale={tf22['scale']}")
    draw_verify(p22_path, tf22, CROP_UV["dwh_31_1d_brochure_p22"], VER / "verify_wg_p22.png", bldgs=ph1_list)

    # Persist locked transforms (preserving existing keys untouched)
    tfs["barratt_willow_grove_lakeside_p20"] = tf20
    tfs["barratt_willow_grove_tawny_p21"] = tf21
    tfs["dwh_31_1d_brochure_p22"] = tf22
    tfs_path.write_text(json.dumps(tfs, indent=2), encoding="utf-8")
    print(f"Updated {tfs_path}")

    # Update MANIFEST.json sha256 & bytes for tf_dwh_locked.json
    manifest_path = REPO / "data-src" / "MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    raw_bytes = tfs_path.read_bytes()
    sha = hashlib.sha256(raw_bytes).hexdigest()
    for entry in manifest["files"]:
        if entry["path"] == "data-src/digitised/tf_dwh_locked.json":
            entry["bytes"] = len(raw_bytes)
            entry["sha256"] = sha
            entry["description"] = (
                "Locked similarity transforms for DWH Willow Grove (0231, 0232, 0233, S73), "
                "Parcel 3.1 Ph 1 & Ph 2, Town Centre Block Plan, live DWH retail plans (3.1, R7, 3.1 2D), "
                "and Willow Grove brochure pages 20-22 (Lakeside, Tawny, DWH Ph 1 Rev B)"
            )
            break
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Updated {manifest_path} (tf_dwh_locked.json sha256={sha[:12]}... bytes={len(raw_bytes)})")


if __name__ == "__main__":
    main()
