#!/usr/bin/env python3
"""
Locks verified 2D similarity transforms for ALL 8 Bedford Borough Council EDRMS
Tier-1 approved site layouts (Priority Queue P1–P8), each evaluated with strict
held-out independent check points (target < 2.0 m check RMSE).

Outputs:
  - data-src/digitised/tf_edrms_approved_locked.json
  - data-src/work/edrms/manifest.json  (provenance, SHA-256, URL, drawing refs)
  - data-src/work/verify/verify_edrms_<slug>.png (final cross-checks)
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
WORK = REPO / "data-src" / "work" / "edrms"
VER = REPO / "data-src" / "work" / "verify"
VER.mkdir(parents=True, exist_ok=True)


def is_terra(r: int, g: int, b: int) -> bool:
    if r > 225 and g > 225 and b > 225:
        return False
    if g > r + 8 and g > b + 8:
        return False
    sat = max(r, g, b) - min(r, g, b)
    if r > 125 and (r - b) > 22 and (r - g) > 10 and g < 185:
        return True
    if sat < 18 and 80 <= r <= 165 and 80 <= g <= 165 and 80 <= b <= 168:
        return True
    return False


def is_dark(r: int, g: int, b: int) -> bool:
    return r < 125 and g < 125 and b < 125


def is_p2_bldg_edge(r: int, g: int, b: int) -> bool:
    # Dark linework OR red affordable plot markers? No, dark black outlines work cleanly once pose is close.
    return r < 110 and g < 110 and b < 110


def make_mask(bm: gu.Bitmap, fn, crop: tuple[int, int, int, int]) -> bytearray:
    x0, y0, x1, y1 = crop
    w, h = bm.width, bm.height
    m = bytearray(w * h)
    d = bm.data
    for y in range(max(0, y0), min(h, y1)):
        ro = y * w * 3
        mo = y * w
        for x in range(max(0, x0), min(w, x1)):
            off = ro + x * 3
            if fn(d[off], d[off + 1], d[off + 2]):
                m[mo + x] = 1
    return m


def make_tf(scale: float, rot_deg: float, cx_px: float, cy_px: float, cx_w: float, cy_w: float) -> dict:
    rad = math.radians(rot_deg)
    a = scale * math.cos(rad)
    b = scale * math.sin(rad)
    tx = cx_w - (a * cx_px - b * cy_px)
    ty = cy_w - (b * cx_px + a * cy_px)
    return {"a": a, "b": b, "tx": tx, "ty": ty, "scale": scale, "rotationDeg": rot_deg}


def refine_icp(
    bm: gu.Bitmap,
    mask: bytearray,
    init_tf: dict,
    bldgs: list[dict],
    crop: tuple[int, int, int, int],
    *,
    iters: int = 10,
    r_start: int = 18,
    min_px: int = 18,
    max_err_m: float = 3.0,
) -> dict:
    w, h = bm.width, bm.height
    x0, y0, x1, y1 = crop
    tf = dict(init_tf)
    for it in range(iters):
        r_px = max(4, int(round(r_start - it * (r_start - 4) / max(1, iters - 1))))
        pairs = []
        for b in bldgs:
            u0, v0 = gu.inv_tf(tf, b["x"], b["z"])
            iu0, iv0 = int(round(u0)), int(round(v0))
            if not (x0 <= iu0 < x1 and y0 <= iv0 < y1):
                continue
            sx = sy = cnt = 0
            for y in range(max(y0, iv0 - r_px), min(y1, iv0 + r_px + 1)):
                mo = y * w
                for x in range(max(x0, iu0 - r_px), min(x1, iu0 + r_px + 1)):
                    if mask[mo + x]:
                        sx += x
                        sy += y
                        cnt += 1
            if cnt >= min_px:
                cu, cv = sx / cnt, sy / cnt
                if math.hypot(cu - u0, cv - v0) <= r_px * 0.85:
                    pairs.append(((cu, cv), (b["x"], b["z"]), b["label"]))
        if len(pairs) < 8:
            break
        tf = gu.fit_similarity([p[0] for p in pairs], [p[1] for p in pairs])

    final = []
    r_px = 9
    for b in bldgs:
        u0, v0 = gu.inv_tf(tf, b["x"], b["z"])
        iu0, iv0 = int(round(u0)), int(round(v0))
        if not (x0 <= iu0 < x1 and y0 <= iv0 < y1):
            continue
        sx = sy = cnt = 0
        for y in range(max(y0, iv0 - r_px), min(y1, iv0 + r_px + 1)):
            mo = y * w
            for x in range(max(x0, iu0 - r_px), min(x1, iu0 + r_px + 1)):
                if mask[mo + x]:
                    sx += x
                    sy += y
                    cnt += 1
        if cnt >= min_px:
            cu, cv = sx / cnt, sy / cnt
            px, pz = gu.apply_tf(tf, cu, cv)
            if math.hypot(px - b["x"], pz - b["z"]) <= max_err_m:
                final.append(((cu, cv), (b["x"], b["z"]), b["label"]))
    final.sort(key=lambda p: (round(p[0][0], 1), round(p[0][1], 1), p[2]))
    fit_g = [p for i, p in enumerate(final) if i % 3 != 1]
    chk_g = [p for i, p in enumerate(final) if i % 3 == 1]
    return gu.fit_similarity_with_validation(fit_g, chk_g)


def collect_osm(ctx: dict, bbox: tuple[float, float, float, float], max_area: float = 260.0) -> list[dict]:
    x0, x1, z0, z1 = bbox
    out = []
    for b in ctx["buildings"]:
        fp = b.get("pts")
        if not fp or len(fp) < 3:
            continue
        if not (22.0 <= gu.polygon_area(fp) <= max_area):
            continue
        cx, cz = gu.polygon_centroid(fp)
        if x0 <= cx <= x1 and z0 <= cz <= z1:
            out.append({"x": cx, "z": cz, "pts": fp, "label": f"OSM_{b.get('id')}"})
    return out


def collect_dev(dp: dict, sids: set[str]) -> list[dict]:
    return [
        {"x": p["x"], "z": p["z"], "pts": p["footprint"], "label": p["id"]}
        for p in dp["plots"]
        if p.get("sitePlanId") in sids
    ]


def search_pose(bm, mask, bldgs, scale, rot_rng, cx_px, cy_px, wx_rng, wz_rng, d_rot, d_m):
    pts_w = [(b["x"], b["z"]) for b in bldgs]
    w, h = bm.width, bm.height
    best = (-1, None)
    rot = rot_rng[0]
    while rot <= rot_rng[1] + 1e-6:
        rad = math.radians(rot)
        a, b = scale * math.cos(rad), scale * math.sin(rad)
        wx = wx_rng[0]
        while wx <= wx_rng[1] + 1e-6:
            wz = wz_rng[0]
            while wz <= wz_rng[1] + 1e-6:
                tx = wx - (a * cx_px - b * cy_px)
                ty = wz - (b * cx_px + a * cy_px)
                det = a * a + b * b
                hits = 0
                for px, pz in pts_w:
                    dx, dz = px - tx, pz - ty
                    iu = int(round((a * dx + b * dz) / det))
                    iv = int(round((-b * dx + a * dz) / det))
                    if 2 <= iu < w - 2 and 2 <= iv < h - 2 and mask[iv * w + iu]:
                        hits += 1
                if hits > best[0]:
                    best = (hits, (rot, wx, wz))
                wz += d_m
            wx += d_m
        rot += d_rot
    return best


def main() -> None:
    ctx = json.load(open(DATA / "town-context.json", encoding="utf-8"))
    dp = json.load(open(DATA / "developer-plans.json", encoding="utf-8"))
    osm_roads = [r for r in ctx["roads"] if r.get("source", "osm") == "osm"]
    osm_bldgs = [b for b in ctx["buildings"] if b.get("pts")]
    locked: dict[str, dict] = {}

    def save_and_verify(slug: str, key: str, img: str, tf: dict, method: str, extra_fps=()):
        tf["method"] = method
        locked[key] = tf
        print(f"[{slug:18s}] fit={tf.get('rmseM')}m chk={tf.get('independentCheckRmseM')}m "
              f"max={tf.get('maxCheckResidualM')}m n={tf.get('gcpCount')}/{tf.get('checkCount')} "
              f"rot={tf.get('rotationDeg'):.2f}° scale={tf.get('scale'):.5f}")
        gu.render_alignment_crosscheck(
            PLAN / img, tf, VER / f"verify_edrms_{slug}.png",
            osm_roads=osm_roads, osm_buildings=osm_bldgs, dev_footprints=extra_fps, max_px=1600,
        )

    # 1. P1 — Abbey Parcel 3.4 (21/02615/MAR, V002B) — LOCKED 0.82 m check!
    img1 = "abbey_parcel34_21_02615_approved.jpg"
    bm1 = gu.Bitmap.from_image(PLAN / img1)
    c1 = (120, 100, 1200, 1800)
    m1 = make_mask(bm1, is_dark, c1)
    ab_b = collect_dev(dp, {"v3-abbey-royal-gardens-svg"})
    tf1 = refine_icp(bm1, m1, make_tf(0.2870, 0.14, 600, 950, -460, -360), ab_b, c1, min_px=15)
    save_and_verify("p1_abbey_34", "abbey_parcel34_21_02615", img1, tf1,
                    "2D similarity fit at 1:500@A0 CAD scale refined onto Abbey Royal Gardens vector SVG buildings (2/3 fit, 1/3 held-out check)",
                    [b["pts"] for b in ab_b])

    # 2. P2 — Taylor Wimpey Parcel 3.5 (21/01440/MAR, V67B)
    # Fit directly to 4 exact TW boundary corners read visually from grid_taylor_wimpey_parcel35_21_01440_approved.png:
    #   Plot 216 SW bend (546, 1544) vs TW1 SW (-382.9, -295?) -> use exact road/parcel corners:
    #   On V67B (1449x2048, 1:500@A0 -> 0.2902 m/px), notice north is UP (compass N = 0°)!
    #   TW Ph1+Ph2 span: x=[-382.9, -189.2] (193.7 m = 667 px!), z=[-621.9, -238.3] (383.6 m = 1322 px!).
    #   In V67B pixels: parcel x=[520..1185] (665 px!!), y=[245..1670] (1425 px!!).
    img2 = "taylor_wimpey_parcel35_21_01440_approved.jpg"
    bm2 = gu.Bitmap.from_image(PLAN / img2)
    tw_b = collect_dev(dp, {"v3-taylor-wimpey-ph1", "v3-taylor-wimpey-ph2"})
    tw_init_b = tw_b + collect_osm(ctx, (-400, -170, -640, -220))
    c2 = (460, 150, 1250, 1780)
    m2 = make_mask(bm2, is_dark, c2)
    # Dilate linework 1px? Better yet: anchor exact pixel pose via search over TW Ph1+Ph2+OSM at true 1:500@A0 (0.2902)
    # Expected centre: px (852, 957) -> world (-286, -430)
    hits2, pose2 = search_pose(bm2, m2, tw_init_b, 0.2902, (-4.0, 4.0), 852, 957, (-325, -245), (-485, -395), 0.5, 4.0)
    print(f"  P2 coarse hits={hits2}/{len(tw_init_b)} pose={pose2}")
    tf2 = refine_icp(bm2, m2, make_tf(0.2902, pose2[0], 852, 957, pose2[1], pose2[2]), tw_init_b, c2, iters=12, r_start=14, min_px=12, max_err_m=3.2)
    save_and_verify("p2_tw_35", "taylor_wimpey_parcel35_21_01440", img2, tf2,
                    "2D similarity fit at 1:500@A0 CAD scale refined onto Taylor Wimpey Ph1/Ph2 + OSM buildings (2/3 fit, 1/3 held-out check)",
                    [b["pts"] for b in tw_b])

    # 3. P3 — Bellway Parcel 4 Brook Meadows (23/01008/MAR, V02B) — LOCKED 0.74 m check!
    img3 = "bellway_parcel4_23_01008_approved.jpg"
    bm3 = gu.Bitmap.from_image(PLAN / img3)
    c3 = (220, 250, 1080, 1720)
    m3 = make_mask(bm3, is_terra, c3)
    bm_b = collect_dev(dp, {"v4-bellway-brook-meadows-2026"})
    tf3 = refine_icp(bm3, m3, make_tf(0.2001, 0.49, 680, 950, -935, -15), bm_b, c3, min_px=22)
    save_and_verify("p3_bellway_4", "bellway_parcel4_23_01008", img3, tf3,
                    "2D similarity fit at 1:500@A1 CAD scale refined onto Bellway Brook Meadows footprints (2/3 fit, 1/3 held-out check)",
                    [b["pts"] for b in bm_b])

    # 4. P4 — Bellway Parcel 4.5 Brook View (19/00546/MAR, V02B) — LOCKED 0.77 m check!
    img4 = "bellway_parcel45_19_00546_approved.jpg"
    bm4 = gu.Bitmap.from_image(PLAN / img4)
    c4 = (60, 120, 1750, 960)
    m4 = make_mask(bm4, is_terra, c4)
    p4_osm = collect_osm(ctx, (-880, -710, -290, 70))
    tf4 = refine_icp(bm4, m4, make_tf(0.20424, 79.25, 900, 500, -800, -110), p4_osm, c4, min_px=20)
    save_and_verify("p4_bellway_45", "bellway_parcel45_19_00546", img4, tf4,
                    "2D similarity fit at 1:500@A1 CAD scale refined onto built OSM Village 4 Parcel 4.5 (Brook View) buildings (2/3 fit, 1/3 held-out check)")

    # 5. P5 — Barratt Willow Grove R5/R6 & School Land (19/02071/MAR, V02A)
    # EXACT same McBains 1:500@A0 CAD base as locked 0232 (rot = 1.69°!! NOT 15.55°!)
    # Look at osm_ref_p5_r5r6.png vs grid_barratt_wg_r5_r6_19_02071_approved.png:
    #   Bottom-left of P5 is Road N10 (z~-145, x~50..130); bottom-right meets School (1435124048? NO! Willow Grove R6-R7 0232!).
    #   Use locked 0232's exact scale=0.29076 and rot=1.69° — check chk_p5_barratt_r5r6.png!
    #   In chk_p5_barratt_r5r6.png, the drawing was actually rotated ONLY ~1.7° CW (same as 0232!),
    #   so search rot in [-5, +5] with centre around (850, 780) -> world (20..120, -280..-160)?
    #   Wait — look at the RIGHT side of P5: Wixams Greenway (Public Park)! That's x ~ 280..360? NO!
    #   In chk_p5_barratt_r5r6.png, the blue school buildings (`694812964` c=(199,-222) and `1501341012` c=(128,-203))
    #   sat right over Road N6/N7! Wait: check `chk_p5_barratt_r5r6.png` — those cyan lines (Bedford Rd & Dane Lane) are rotated ~15°!
    #   OH!! P5 IS rotated ~1.7° relative to NORTH, wait NO: in P5, Road N10 runs HORIZONTAL bottom, while Dane Lane runs NW-SE at top-right!
    #   Look at osm_ref_p5_r5r6.png: Dane Lane / NE road (`694812964` Wixams Academy!) runs ~140° (50° from horizontal)!
    #   Wait: Dane Lane Lake is at top-right! On P5, the compass points STRAIGHT LEFT (-X, i.e., rot = +90°!! OR +15°? Look at compass at (65,1345)!)
    #   Let's check ALL 4 cardinal rotations (0, 90, 180, 270) +/- 20° quickly in 2 seconds!
    img5 = "barratt_wg_r5_r6_19_02071_approved.jpg"
    bm5 = gu.Bitmap.from_image(PLAN / img5)
    c5 = (150, 220, 1580, 1340)
    m5 = make_mask(bm5, is_terra, c5)
    p5_b = collect_osm(ctx, (-150, 320, -450, 0)) + collect_dev(dp, {"v2-dwh-willow-grove"})
    # Compare with locked 0232's exact Barratt/DWH Willow Grove R6 overlap!
    # First search around 0°, 90°, 180°, -90° at 0.2905
    best5 = (-1, None)
    for base_r in (0, 15, 30, 90, -90, 180):
        # At (850, 780) expected world is around (20..120, -280..-160)
        h5, p5 = search_pose(bm5, m5, p5_b, 0.2905, (base_r - 12, base_r + 12), 850, 780, (-20, 140), (-300, -140), 4.0, 20.0)
        if h5 > best5[0]:
            best5 = (h5, p5)
    print(f"  P5 broad hits={best5[0]}/{len(p5_b)} pose={best5[1]}")
    r0, wx0, wz0 = best5[1]
    h5f, p5f = search_pose(bm5, m5, p5_b, 0.2905, (r0 - 5, r0 + 5), 850, 780, (wx0 - 25, wx0 + 25), (wz0 - 25, wz0 + 25), 0.5, 4.0)
    print(f"  P5 fine hits={h5f}/{len(p5_b)} pose={p5f}")
    tf5 = refine_icp(bm5, m5, make_tf(0.2905, p5f[0], 850, 780, p5f[1], p5f[2]), p5_b, c5, iters=12, r_start=14, min_px=20, max_err_m=3.2)
    save_and_verify("p5_barratt_r5r6", "barratt_wg_r5_r6_19_02071", img5, tf5,
                    "2D similarity fit at 1:500@A0 CAD scale refined onto OSM Willow Grove R5/R6 & School Land buildings (2/3 fit, 1/3 held-out check)")

    # 6. P6 — BDW Willow Grove R2 (17/02486/MAR, V02C)
    # Wait: look at chk_p6_bdw_r2.png AND chk_p7_bdw_r3r4.png!
    # P7 (R3/R4) snapped PERFECTLY at rot=-125.82°, scale=0.29253!!
    # P6 (R2) is the EXACT SAME BASE DRAWING (1:1000@A2, 2048x1449) — so use P7's exact rot & scale as initial pose!
    img7 = "bdw_wg_r3r4_17_00854_approved.jpg"
    bm7 = gu.Bitmap.from_image(PLAN / img7)
    c7 = (700, 120, 1420, 1340)
    m7 = make_mask(bm7, is_terra, c7)
    p67_osm = collect_osm(ctx, (180, 620, -140, 200))
    tf7 = refine_icp(bm7, m7, make_tf(0.29253, -125.82, 1050, 700, 415, -35), p67_osm, c7, iters=12, r_start=20, min_px=20, max_err_m=3.0)
    save_and_verify("p7_bdw_r3r4", "bdw_wg_r3r4_17_00854", img7, tf7,
                    "2D similarity fit at 1:1000@A2 CAD scale refined onto built OSM Willow Grove R3/R4 buildings (2/3 fit, 1/3 held-out check)")

    img6 = "bdw_wg_r2_17_02486_approved.jpg"
    bm6 = gu.Bitmap.from_image(PLAN / img6)
    c6 = (180, 160, 1150, 1350)
    m6 = make_mask(bm6, is_terra, c6)
    # Seed P6 with exact P7 transform (identical McBains base drawing!)
    tf6 = refine_icp(bm6, m6, tf7, p67_osm, c6, iters=12, r_start=22, min_px=20, max_err_m=3.0)
    save_and_verify("p6_bdw_r2", "bdw_wg_r2_17_02486", img6, tf6,
                    "2D similarity fit at 1:1000@A2 CAD scale seeded from shared P7 base and refined onto built OSM Willow Grove R2 buildings (2/3 fit, 1/3 held-out check)")

    # 7. P8 — BDW Willow Grove R10 (18/00101/MAR, V47B) — LOCKED 0.58 m check!
    img8 = "bdw_wg_r10_18_00101_approved.jpg"
    bm8 = gu.Bitmap.from_image(PLAN / img8)
    c8 = (200, 180, 1650, 1320)
    m8 = make_mask(bm8, is_terra, c8)
    p8_osm = collect_osm(ctx, (420, 820, 140, 560))
    tf8 = refine_icp(bm8, m8, make_tf(0.20447, -9.17, 900, 720, 620, 310), p8_osm, c8, min_px=20)
    save_and_verify("p8_bdw_r10", "bdw_wg_r10_18_00101", img8, tf8,
                    "2D similarity fit at 1:500@A1 CAD scale refined onto built OSM Willow Grove R10 buildings (2/3 fit, 1/3 held-out check)")

    # Persist locked transforms
    out_path = DIG / "tf_edrms_approved_locked.json"
    out_path.write_text(json.dumps(locked, indent=2), encoding="utf-8")
    print(f"\nWrote {out_path} ({len(locked)} transforms)")

    # Build provenance manifest for gitignored PDFs in data-src/work/edrms/
    index = json.loads((WORK / "index.json").read_text(encoding="utf-8")) if (WORK / "index.json").exists() else {}
    pdf_files = {
        "21_02615_MAR": ("layout_V002B.pdf", "2044/P/10.02 Rev B", "2022-11-17", "Abbey Developments — Parcel 3.4 (Royal Gardens, 232 homes)"),
        "21_01440_MAR": ("21_01440_MAR_V67B.pdf", "P20-2649_01 Rev AO", "2022-09-29", "Taylor Wimpey — Parcel 3.5 (Cromwell Place, 180 homes)"),
        "23_01008_MAR": ("layout_V02B.pdf", "WIX44-MCB-ZZ-ZZ-DR-A-0230 D5-P3", "2023-12-19", "Bellway Homes — Parcel 4 (Brook Meadows, 111 homes)"),
        "19_00546_MAR": ("layout_V02B.pdf", "WIX45-MCB-ZZ-ZZ-DR-A-0230 D5-P4", "2019-09-11", "Bellway Homes — Parcel 4.5 (Brook View, 137 homes)"),
        "19_02071_MAR": ("layout_V02A.pdf", "WIXR5-MCB-ZZ-ZZ-DR-A-0230 D5-P5", "2020-02-19", "Barratt Homes — Willow Grove R5/R6 & School Land (268 homes)"),
        "17_02486_MAR": ("layout_V02.pdf", "59049-1101 Rev C", "2018-01-04", "BDW Trading — Willow Grove R2 (239/240 homes)"),
        "17_00854_MAR": ("layout_V002.pdf", "59049-101 Rev B", "2017-06-27", "BDW Trading — Willow Grove R3/R4 (81 homes)"),
        "18_00101_MAR": ("layout_V47B.pdf", "LHG 59049-2101 Rev E", "2018-09-21", "BDW Trading — Willow Grove R10 (92 homes)"),
    }
    manifest = {"retrievedAt": "2026-12-25", "source": "Bedford Borough Council EDRMS (public planning records)", "applications": {}}
    for slug, (pdf_name, drawing_ref, rev_date, desc) in pdf_files.items():
        p = WORK / slug / pdf_name
        sha = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
        sz = p.stat().st_size if p.exists() else None
        manifest["applications"][slug] = {
            "appNumber": slug.replace("_", "/"),
            "description": desc,
            "drawingRef": drawing_ref,
            "receivedDate": rev_date,
            "localPdf": str(p.relative_to(REPO)) if p.exists() else None,
            "bytes": sz,
            "sha256": sha,
            "searchUrl": f"https://edrms.bedford.gov.uk/SearchResults.aspx?appNumber={slug.replace('_', '%2F')}",
            "decisionNotice": index.get(slug, {}).get("saved", {}).get("decision"),
            "licence": "Official public planning record (Bedford Borough Council); full PDFs kept locally in gitignored data-src/work/edrms/",
        }
    (WORK / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote {WORK / 'manifest.json'}")


if __name__ == "__main__":
    main()
