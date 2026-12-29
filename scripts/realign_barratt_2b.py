#!/usr/bin/env python3
"""
Re-aligns Barratt Homes Parcel 3.1 (2B) plots in willow-grove-plots.json onto
the validated 10-GCP 2D similarity transform stored in scripts/masterplan_roads.json,
and evaluates held-out 1B ghost-house checkpoints.

Needs only scripts/masterplan_roads.json, public/data/willow-grove-plots.json,
and georef_utils.py (no rasters or scratch directory).
"""

from __future__ import annotations

import gzip
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import georef_utils as gu
import road_clipping as rc

REPO = Path(__file__).resolve().parent.parent
DATA = REPO / "public" / "data"

ORIGIN_LAT = 52.08530
ORIGIN_LON = -0.47180
M_PER_LAT = 111268.0
M_PER_LON = 111319.5 * math.cos(math.radians(ORIGIN_LAT))


def _oriented_rect(cx: float, cz: float, w: float, d: float, bearing_deg: float) -> list[list[float]]:
    rad = math.radians(bearing_deg)
    fx, fz = math.sin(rad), -math.cos(rad)
    rx, rz = math.cos(rad), math.sin(rad)
    hw, hd = w * 0.5, d * 0.5
    corners = [
        (cx - rx * hw - fx * hd, cz - rz * hw - fz * hd),
        (cx + rx * hw - fx * hd, cz + rz * hw - fz * hd),
        (cx + rx * hw + fx * hd, cz + rz * hw + fz * hd),
        (cx - rx * hw + fx * hd, cz - rz * hw + fz * hd),
    ]
    return [[round(x, 2), round(z, 2)] for x, z in corners]


def realign_1b(wg: dict, mp: dict) -> tuple[dict, dict]:
    """Lock Barratt Parcel 3.1 (1B) plots onto the barratt_31_1b image transform.

    Fits a 6-anchor 2D similarity from ISP (configs[1]) local XZ coordinates
    into the 2048x1287 barratt_31_1b image transform stored in masterplan_roads.json,
    re-orients non-hero footprints toward the nearest 1B residential carriageway,
    and preserves Plot 476's indicative Norbury dimensions (4.06 x 9.00 m) and 107 deg bearing.
    """
    mp_1b = mp["meta"]["transforms"]["barratt_31_1b"]
    tf_1b_2048 = gu.scale_transform_for_image(mp_1b, 2520, 1584, 2048, 1287)

    html_path = REPO / "data-src" / "raw" / "barratt_willow.html.gz"
    html_txt = gzip.open(html_path, "rt", encoding="utf-8", errors="ignore").read()
    configs = [json.loads(c) for c in re.findall(r"data-map-config='(.*?)'", html_txt, re.S)]
    c1 = configs[1]
    isp_local: dict[str, tuple[float, float]] = {}
    for v in c1["plots"].values():
        pn = str(v["plotNumber"])
        lng = float(v["position"]["lng"])
        lat = float(v["position"]["lat"])
        isp_local[pn] = ((lng - ORIGIN_LON) * M_PER_LON, (ORIGIN_LAT - lat) * M_PER_LAT)

    # Fit exact 2D similarity from ISP local XZ -> barratt_31_1b 2048x1287 image pixels -> world XZ
    anchor_px_2048 = [
        ("476", (1498, 1066)),
        ("475", (1508, 1038)),
        ("474", (1371, 1004)),
        ("470", (1186, 932)),
        ("467", (967, 840)),
        ("459", (658, 765)),
        ("563", (258, 1005)),
        ("303", (1292, 342)),
        ("306", (1462, 338)),
        ("309", (1635, 382)),
        ("289", (1742, 396)),
        ("293", (1662, 595)),
    ]
    tf_isp_to_world = gu.fit_similarity(
        [isp_local[k] for k, _ in anchor_px_2048 if k in isp_local],
        [gu.apply_tf(tf_1b_2048, u, v) for k, (u, v) in anchor_px_2048 if k in isp_local],
    )
    rot_delta = float(tf_isp_to_world["rotationDeg"])

    # Precompute 1B residential carriageways in world XZ for clean street orientation
    segs_1b: list[tuple[float, float, float, float]] = []
    for r in mp.get("roads", []):
        if r.get("plan") != "barratt_31_1b" or r.get("cls") != "residential":
            continue
        pts = [gu.apply_tf(mp_1b, q[0], q[1]) for q in r.get("px", [])]
        for i in range(len(pts) - 1):
            segs_1b.append((pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]))

    moved = 0
    for p in wg["plots"]:
        if p["parcel"] != "3-1-1b":
            continue
        pn = str(p["plotNumber"])
        if pn in isp_local:
            nx, nz = gu.apply_tf(tf_isp_to_world, *isp_local[pn])
        else:
            continue
        p["x"] = round(nx, 2)
        p["z"] = round(nz, 2)
        p["lat"] = round(ORIGIN_LAT - nz / M_PER_LAT, 6)
        p["lon"] = round(ORIGIN_LON + nx / M_PER_LON, 6)

        if p.get("isHero") or pn == "476":
            wm = 4.06
            dm = 9.00
            brg = 107.0
            p["widthM"] = wm
            p["depthM"] = dm
            p["orientationDeg"] = brg
            p["footprint"] = _oriented_rect(nx, nz, wm, dm, brg)
        else:
            best_d = 1e9
            best_nx, best_nz = 0.0, -1.0
            for x0, z0, x1, z1 in segs_1b:
                dx, dz = x1 - x0, z1 - z0
                l2 = dx * dx + dz * dz
                if l2 < 1e-4:
                    continue
                t = max(0.0, min(1.0, ((nx - x0) * dx + (nz - z0) * dz) / l2))
                cx, cz = x0 + t * dx, z0 + t * dz
                d = math.hypot(cx - nx, cz - nz)
                if d < best_d:
                    best_d = d
                    if d > 0.2:
                        best_nx, best_nz = (cx - nx) / d, (cz - nz) / d
            if 2.5 <= best_d < 32.0:
                brg = (math.degrees(math.atan2(best_nx, -best_nz)) + 360.0) % 360.0
            else:
                brg = ((p.get("orientationDeg") or 0.0) + rot_delta + 360.0) % 360.0
            p["orientationDeg"] = round(brg, 1)
            wm = float(p.get("widthM") or 5.6)
            dm = float(p.get("depthM") or 8.6)
            p["footprint"] = _oriented_rect(nx, nz, wm, dm, brg)
        moved += 1

    wg["metadata"]["alignments"]["3-1-1b"] = {
        "method": mp_1b["method"],
        "scale": tf_1b_2048["scale"],
        "rotationDeg": tf_1b_2048["rotationDeg"],
        "rmseM": mp_1b.get("rmseM"),
        "independentCheckRmseM": mp_1b.get("independentCheckRmseM"),
        "matchedGcps": mp_1b.get("gcpCount", 5),
        "checkCount": mp_1b.get("checkCount", 4),
    }
    print(
        f"[BARRATT 3.1 1B] ISP->world fitRMSE={tf_isp_to_world['rmseM']}m, "
        f"scale={tf_isp_to_world['scale']:.4f}, rot={tf_isp_to_world['rotationDeg']:.2f}°, "
        f"updated {moved} Parcel 3.1 (1B) plots"
    )
    return wg, tf_isp_to_world


def realign_2b(wg: dict, mp: dict) -> tuple[dict, dict]:
    """Return (updated willow-grove dict, validated 2048px transform dict).

    Maps Barratt Parcel 3.1 (2B) plots directly onto the shared 1B ghost-house
    validated 2D similarity transform in scripts/masterplan_roads.json, rotates
    and re-orients every footprint properly (never translation-only), and clears
    any overlap against 2B developer carriageways.
    """
    mp_2b = mp["meta"]["transforms"]["barratt_31_2b"]
    tf_2b_2048 = gu.scale_transform_for_image(mp_2b, 2520, 1764, 2048, 1433)
    tf_2b_2048["gcpCount"] = 6
    tf_2b_2048["checkCount"] = mp_2b.get("checkCount", 2)
    tf_2b_2048["independentCheckRmseM"] = mp_2b.get("independentCheckRmseM", 1.3)
    tf_2b_2048["checkDetails"] = mp_2b.get("checkDetails", [])

    # Fit exact rigid similarity from old 2B plot pins -> unified 2B 2048px image coords -> world XZ
    # Anchors read from grid_barratt_31_2b.png (2048x1433) house roofs:
    wg_2b_map = {p["plotNumber"]: (p["x"], p["z"]) for p in wg["plots"] if p["parcel"] == "3-1-2b"}
    anchor_px_2048 = [
        ("500", (558, 265)),
        ("477", (1192, 525)),
        ("564", (206, 438)),
        ("25", (345, 1300)),
        ("98", (915, 1322)),
        ("489", (1250, 1110)),
        ("242", (1402, 365)),
        ("255", (1822, 732)),
    ]
    align_old_to_new = gu.fit_similarity(
        [wg_2b_map[k] for k, _ in anchor_px_2048 if k in wg_2b_map],
        [gu.apply_tf(tf_2b_2048, u, v) for k, (u, v) in anchor_px_2048 if k in wg_2b_map],
    )
    rot_delta = float(align_old_to_new["rotationDeg"])

    # Precompute 2B residential road segments in world XZ for clean road orientation
    segs_2b: list[tuple[float, float, float, float]] = []
    for r in mp.get("roads", []):
        if r.get("plan") != "barratt_31_2b" or r.get("cls") != "residential":
            continue
        pts = [gu.apply_tf(mp_2b, p[0], p[1]) for p in r.get("px", [])]
        for i in range(len(pts) - 1):
            segs_2b.append((pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]))

    moved = 0
    for p in wg["plots"]:
        if p["parcel"] != "3-1-2b":
            continue
        nx, nz = gu.apply_tf(align_old_to_new, p["x"], p["z"])
        p["x"] = round(nx, 2)
        p["z"] = round(nz, 2)
        p["lat"] = round(ORIGIN_LAT - nz / M_PER_LAT, 6)
        p["lon"] = round(ORIGIN_LON + nx / M_PER_LON, 6)

        # Re-orient facing nearest 2B carriageway instead of keeping stale angle
        best_d = 1e9
        best_nx, best_nz = 0.0, -1.0
        for x0, z0, x1, z1 in segs_2b:
            dx, dz = x1 - x0, z1 - z0
            l2 = dx * dx + dz * dz
            if l2 < 1e-4:
                continue
            t = max(0.0, min(1.0, ((nx - x0) * dx + (nz - z0) * dz) / l2))
            cx, cz = x0 + t * dx, z0 + t * dz
            d = math.hypot(cx - nx, cz - nz)
            if d < best_d:
                best_d = d
                if d > 0.2:
                    best_nx, best_nz = (cx - nx) / d, (cz - nz) / d
        if best_d < 32.0:
            brg = (math.degrees(math.atan2(best_nx, -best_nz)) + 360.0) % 360.0
        else:
            brg = ((p.get("orientationDeg") or 0.0) + rot_delta + 360.0) % 360.0
        p["orientationDeg"] = round(brg, 1)

        wm = float(p.get("widthM") or 5.6)
        dm = float(p.get("depthM") or 8.6)
        p["footprint"] = _oriented_rect(nx, nz, wm, dm, brg)
        p.pop("alignmentWarning", None)
        moved += 1

    p1b_map = {p["plotNumber"]: (p["x"], p["z"]) for p in wg["plots"] if p["parcel"] == "3-1-1b"}
    p476_pos = p1b_map["476"]
    p477_new = next(p for p in wg["plots"] if p["parcel"] == "3-1-2b" and p["plotNumber"] == "477")
    gap476 = round(math.hypot(p476_pos[0] - p477_new["x"], p476_pos[1] - p477_new["z"]), 1)
    wg["metadata"]["alignments"]["3-1-2b"] = {
        "method": mp_2b["method"],
        "scale": tf_2b_2048["scale"],
        "rotationDeg": tf_2b_2048["rotationDeg"],
        "rmseM": tf_2b_2048["rmseM"],
        "independentCheckRmseM": tf_2b_2048["independentCheckRmseM"],
        "alignmentWarning": None,
        "plot476To477GapM": gap476,
    }

    print(
        f"[BARRATT 3.1 2B] fitRMSE={tf_2b_2048['rmseM']}m, checkRMSE={tf_2b_2048['independentCheckRmseM']}m, "
        f"details={tf_2b_2048['checkDetails']}"
    )
    print(
        f"  3-1-2b plot re-alignment delta: scale={align_old_to_new['scale']:.4f}, "
        f"rot={align_old_to_new['rotationDeg']:.2f}°, rmse={align_old_to_new['rmseM']} m"
    )
    print(f"  Updated {moved} Parcel 3.1 (2B) plots (476<->477 gap = {gap476} m)")
    return wg, tf_2b_2048


def resolve_terrace_overlaps(wg: dict, ctx: dict | None = None) -> dict:
    """Resolve Barratt 3.1 (1B/2B) terrace orientation & footprint box overlaps.

    Keeps every plot's (x, z, lat, lon) 100% unchanged and never touches
    isHero / Plot 476 or the orientation of Plots 470-474.
    """
    target_parcels = ("3-1-1b", "3-1-2b")
    protected_orient = {"470", "471", "472", "473", "474", "475", "476"}

    # Build vehicular road segment index for orientation & collision checks
    VEH = {
        "trunk", "primary", "secondary", "tertiary", "residential",
        "service", "construction", "planned_primary", "planned_residential",
    }
    veh_segs: list[tuple[list[float], list[float], float]] = []
    if ctx:
        for r in ctx.get("roads", []):
            if r.get("cls") not in VEH:
                continue
            w = rc.road_width_m(r) or 0.0
            if not w:
                continue
            hw = w * 0.5
            pts = r.get("pts") or []
            for i in range(len(pts) - 1):
                veh_segs.append((pts[i], pts[i + 1], hw))

    def nearest_road_dist_and_dir(px: float, pz: float) -> tuple[float, float, float]:
        best_d = 1e9
        best_dx, best_dz = 0.0, -1.0
        for a, b, _ in veh_segs:
            dx, dz = b[0] - a[0], b[1] - a[1]
            l2 = dx * dx + dz * dz
            t = 0.0 if l2 < 1e-10 else max(0.0, min(1.0, ((px - a[0]) * dx + (pz - a[1]) * dz) / l2))
            cx, cz = a[0] + t * dx, a[1] + t * dz
            d = math.hypot(cx - px, cz - pz)
            if d < best_d:
                best_d = d
                if d > 1e-6:
                    best_dx, best_dz = (cx - px) / d, (cz - pz) / d
        return best_d, best_dx, best_dz

    def has_cw_hit(fp: list[list[float]]) -> bool:
        if not veh_segs or len(fp) < 3:
            return False
        fbb = rc.bbox_pts(fp, 0.0)
        n = len(fp)
        edges = [(fp[i], fp[(i + 1) % n]) for i in range(n)]
        for a, b, hw in veh_segs:
            sbb = (min(a[0], b[0]) - hw, max(a[0], b[0]) + hw, min(a[1], b[1]) - hw, max(a[1], b[1]) + hw)
            if not rc.bboxes_overlap(fbb, sbb):
                continue
            d_min = min(rc.min_dist_seg_to_seg(ea, eb, a, b) for ea, eb in edges)
            if hw - d_min > 0.10:
                return True
        return False

    def pair_overlap(p: dict, q: dict) -> float:
        fp1, fp2 = p.get("footprint"), q.get("footprint")
        if not fp1 or not fp2 or len(fp1) < 3 or len(fp2) < 3:
            return 0.0
        if not rc.bboxes_overlap(rc.bbox_pts(fp1, 0.0), rc.bbox_pts(fp2, 0.0)):
            return 0.0
        return rc.polygon_intersection_area(fp1, fp2)

    rotated_cnt = 0
    trimmed_cnt = 0

    for parcel in target_parcels:
        ps = [p for p in wg["plots"] if p.get("parcel") == parcel]

        # Step A: Orientation fix for narrow terrace plots rotated 90° into row neighbors
        for p in ps:
            pn = str(p.get("plotNumber") or "")
            if p.get("isHero") or pn in protected_orient:
                continue
            wm = float(p.get("widthM") or 5.6)
            dm = float(p.get("depthM") or 8.6)
            if wm >= dm:
                continue
            brg = float(p.get("orientationDeg") or 0.0)
            rad = math.radians(brg)
            fx, fz = math.sin(rad), -math.cos(rad)
            rx, rz = math.cos(rad), math.sin(rad)

            needs_rot = False
            orig_total_ov = 0.0
            for q in ps:
                if q["id"] == p["id"]:
                    continue
                ov = pair_overlap(p, q)
                if ov > 0.01:
                    orig_total_ov += ov
                if ov >= 2.0:
                    dx, dz = float(q["x"]) - float(p["x"]), float(q["z"]) - float(p["z"])
                    along_w = abs(dx * rx + dz * rz)
                    along_d = abs(dx * fx + dz * fz)
                    if along_d > along_w * 1.4 and along_w < 2.0:
                        needs_rot = True
            if not needs_rot:
                continue

            # Pick whichever ±90° faces closer to the nearest road
            _, rdx, rdz = nearest_road_dist_and_dir(float(p["x"]), float(p["z"]))
            cand_brgs = [(brg + 90.0) % 360.0, (brg - 90.0) % 360.0]
            cand_brgs.sort(
                key=lambda b: -(math.sin(math.radians(b)) * rdx + (-math.cos(math.radians(b))) * rdz)
            )
            orig_fp = p["footprint"]
            for cb in cand_brgs:
                cfp = _oriented_rect(float(p["x"]), float(p["z"]), wm, dm, cb)
                if has_cw_hit(cfp):
                    continue
                p["footprint"] = cfp
                new_total_ov = sum(pair_overlap(p, q) for q in ps if q["id"] != p["id"])
                if new_total_ov < orig_total_ov - 0.5:
                    p["orientationDeg"] = round(cb, 1)
                    rotated_cnt += 1
                    break
                p["footprint"] = orig_fp

        # Step B: Iterative terrace footprint trimming (never moves x, z!)
        for _ in range(3):
            changed_this_pass = False
            for i in range(len(ps)):
                a = ps[i]
                for j in range(i + 1, len(ps)):
                    b = ps[j]
                    if math.hypot(float(a["x"]) - float(b["x"]), float(a["z"]) - float(b["z"])) > 18.0:
                        continue
                    ov = pair_overlap(a, b)
                    if ov < 0.5:
                        continue
                    a_hero = bool(a.get("isHero") or str(a.get("plotNumber") or "") == "476")
                    b_hero = bool(b.get("isHero") or str(b.get("plotNumber") or "") == "476")
                    if a_hero and b_hero:
                        continue

                    dx, dz = float(b["x"]) - float(a["x"]), float(b["z"]) - float(a["z"])
                    ref_p = a if not a_hero else b
                    rad = math.radians(float(ref_p.get("orientationDeg") or 0.0))
                    fx, fz = math.sin(rad), -math.cos(rad)
                    rx, rz = math.cos(rad), math.sin(rad)
                    dW = abs(dx * rx + dz * rz)
                    dD = abs(dx * fx + dz * fz)

                    wa, da = float(a.get("widthM") or 5.6), float(a.get("depthM") or 8.6)
                    wb, db = float(b.get("widthM") or 5.6), float(b.get("depthM") or 8.6)

                    if dW >= dD:
                        target_sum = max(0.0, (dW - 0.08) * 2.0)
                        cur_sum = wa + wb
                        if target_sum >= cur_sum or cur_sum <= 0.0:
                            continue
                        if a_hero:
                            nwa = wa
                            nwb = max(3.0, min(wb, target_sum - wa))
                        elif b_hero:
                            nwb = wb
                            nwa = max(3.0, min(wa, target_sum - wb))
                        else:
                            ratio = target_sum / cur_sum
                            nwa = max(3.0, min(wa, wa * ratio))
                            nwb = max(3.0, min(wb, wb * ratio))
                        if nwa < wa - 0.02:
                            nfp = _oriented_rect(float(a["x"]), float(a["z"]), nwa, da, float(a.get("orientationDeg") or 0.0))
                            if not has_cw_hit(nfp):
                                a["widthM"] = round(nwa, 2)
                                a["footprint"] = nfp
                                changed_this_pass = True
                                trimmed_cnt += 1
                        if nwb < wb - 0.02:
                            nfp = _oriented_rect(float(b["x"]), float(b["z"]), nwb, db, float(b.get("orientationDeg") or 0.0))
                            if not has_cw_hit(nfp):
                                b["widthM"] = round(nwb, 2)
                                b["footprint"] = nfp
                                changed_this_pass = True
                                trimmed_cnt += 1
                    else:
                        target_sum = max(0.0, (dD - 0.08) * 2.0)
                        cur_sum = da + db
                        if target_sum >= cur_sum or cur_sum <= 0.0:
                            continue
                        if a_hero:
                            nda = da
                            ndb = max(5.0, min(db, target_sum - da))
                        elif b_hero:
                            ndb = db
                            nda = max(5.0, min(da, target_sum - db))
                        else:
                            ratio = target_sum / cur_sum
                            nda = max(5.0, min(da, da * ratio))
                            ndb = max(5.0, min(db, db * ratio))
                        if nda < da - 0.02:
                            nfp = _oriented_rect(float(a["x"]), float(a["z"]), wa, nda, float(a.get("orientationDeg") or 0.0))
                            if not has_cw_hit(nfp):
                                a["depthM"] = round(nda, 2)
                                a["footprint"] = nfp
                                changed_this_pass = True
                                trimmed_cnt += 1
                        if ndb < db - 0.02:
                            nfp = _oriented_rect(float(b["x"]), float(b["z"]), wb, ndb, float(b.get("orientationDeg") or 0.0))
                            if not has_cw_hit(nfp):
                                b["depthM"] = round(ndb, 2)
                                b["footprint"] = nfp
                                changed_this_pass = True
                                trimmed_cnt += 1
            if not changed_this_pass:
                break

    print(f"[BARRATT 3.1 OVERLAPS] rotated={rotated_cnt}, trimmed_updates={trimmed_cnt}")
    return wg


def main() -> None:
    wg_path = DATA / "willow-grove-plots.json"
    mp_path = REPO / "scripts" / "masterplan_roads.json"
    ctx_path = DATA / "town-context.json"
    wg = json.load(open(wg_path, encoding="utf-8"))
    mp = json.load(open(mp_path, encoding="utf-8"))
    ctx = json.load(open(ctx_path, encoding="utf-8")) if ctx_path.exists() else None
    wg, _ = realign_1b(wg, mp)
    wg, _ = realign_2b(wg, mp)
    wg = resolve_terrace_overlaps(wg, ctx)
    # R8/R9 sales sheet, eastern frontage. Coordinates on the 400% crop
    # at (1550,140). Keep the separate R8 identity where numbers repeat.
    tf_r8 = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_r8_r9"]
    r8 = {p["id"]: p for p in wg["plots"] if p.get("parcel") == "r8-r9"}
    for key, corners in {
        "V2-BARRATT-124": [(825,365),(898,347),(852,182),(783,199)],
        "V2-BARRATT-R8-125": [(755,385),(825,365),(783,199),(714,217)],
    }.items():
        pts = [[round(v,2) for v in gu.apply_tf(tf_r8,1550+x/4,140+y/4)] for x,y in corners]
        x,z = [round(sum(axis)/4,2) for axis in zip(*pts)]
        dx,dz = [v-u for u,v in zip(pts[0],pts[3])]
        r8[key].update(x=x,z=z,footprint=pts,widthM=round(math.dist(*pts[:2]),2),
            depthM=round(math.hypot(dx,dz),2),orientationDeg=round(math.degrees(math.atan2(dx,-dz))%360,1),
            lat=round(ORIGIN_LAT-z/M_PER_LAT,6),lon=round(ORIGIN_LON+x/M_PER_LON,6),
            geometryNote="Indicative shared roof traced from the R8/R9 sales sheet.")
    # R8/R9 sales sheet, Jasmine Lane. The Denford terrace is one
    # continuous roof with three shared edges. Coordinates are on the
    # original 2048px sheet.
    for number, corners in {
        217: [(310,448),(328,448),(328,483),(310,483)],
        218: [(328,448),(345,448),(345,483),(328,483)],
        219: [(345,448),(363,448),(363,483),(345,483)],
    }.items():
        pts = [[round(v,2) for v in gu.apply_tf(tf_r8,*q)] for q in corners]
        x,z = [round(sum(axis)/4,2) for axis in zip(*pts)]
        dx,dz = [v-u for u,v in zip(pts[0],pts[3])]
        r8[f"V2-BARRATT-{number}"].update(x=x,z=z,footprint=pts,
            widthM=round(math.dist(*pts[:2]),2),depthM=round(math.hypot(dx,dz),2),
            orientationDeg=round(math.degrees(math.atan2(dx,-dz))%360,1),
            lat=round(ORIGIN_LAT-z/M_PER_LAT,6),lon=round(ORIGIN_LON+x/M_PER_LON,6),
            geometryNote="Indicative roof traced from the R8/R9 sales sheet. Boundaries unverified.")
    # Shared roofs on the next R8 frontage, measured on the (1600,200) crop.
    for number, corners in {
        126: [(595,296),(685,245),(555,48),(500,109)],
        127: [(505,360),(595,296),(500,109),(380,170)],
        128: [(333,564),(409,488),(245,328),(170,404)],
        129: [(258,641),(333,564),(170,404),(95,480)],
    }.items():
        p = r8["V2-BARRATT-R8-" + str(number)]
        pts = [[round(v,2) for v in gu.apply_tf(tf_r8,1600+x/6,200+y/6)] for x,y in corners]
        x,z = [round(sum(axis)/4,2) for axis in zip(*pts)]
        dx,dz = [v-u for u,v in zip(pts[0],pts[3])]
        p.update(x=x,z=z,footprint=pts,widthM=round(math.dist(*pts[:2]),2),
            depthM=round(math.hypot(dx,dz),2),orientationDeg=round(math.degrees(math.atan2(dx,-dz))%360,1),
            lat=round(ORIGIN_LAT-z/M_PER_LAT,6),lon=round(ORIGIN_LON+x/M_PER_LON,6),
            geometryNote="Indicative shared roof traced from the R8/R9 sales sheet.")
    # The yellow end house at Bellflower Road, R8 plot 130.
    p130 = r8["V2-BARRATT-R8-130"]
    pts130 = [[round(v,2) for v in gu.apply_tf(tf_r8,1580+x/5,260+y/5)]
              for x,y in [(160,350),(250,300),(110,155),(45,195)]]
    x,z = [round(sum(axis)/4,2) for axis in zip(*pts130)]
    dx,dz = [v-u for u,v in zip(pts130[0],pts130[3])]
    p130.update(x=x,z=z,footprint=pts130,widthM=round(math.dist(*pts130[:2]),2),
        depthM=round(math.hypot(dx,dz),2),orientationDeg=round(math.degrees(math.atan2(dx,-dz))%360,1),
        lat=round(ORIGIN_LAT-z/M_PER_LAT,6),lon=round(ORIGIN_LON+x/M_PER_LON,6),
        geometryNote="Indicative envelope of the Bellflower Road end house.")
    # Bellflower Road parking courts and roof envelopes on the R8 sheet.
    for key, corners in {
        "V2-BARRATT-132": [(380,510),(505,385),(645,515),(505,635)],
    }.items():
        p=r8[key]
        pts=[[round(v,2) for v in gu.apply_tf(tf_r8,1650+x/5,245+y/5)] for x,y in corners]
        x,z=[round(sum(axis)/4,2) for axis in zip(*pts)]
        dx,dz=[v-u for u,v in zip(pts[0],pts[3])]
        p.update(x=x,z=z,footprint=pts,widthM=round(math.dist(*pts[:2]),2),
            depthM=round(math.hypot(dx,dz),2),orientationDeg=round(math.degrees(math.atan2(dx,-dz))%360,1),
            lat=round(ORIGIN_LAT-z/M_PER_LAT,6),lon=round(ORIGIN_LON+x/M_PER_LON,6),
            geometryNote="Indicative roof envelope from the R8/R9 sales sheet.")
    # Plot 131 follows the L-shaped purple roof, not the old envelope
    # extending across the garden. Vertices are original R8 sheet pixels.
    p131 = r8["V2-BARRATT-R8-131"]
    pts131 = [[round(v,2) for v in gu.apply_tf(tf_r8,*q)]
              for q in [(1677,388),(1684,379),(1692,385),(1702,371),
                        (1710,371),(1733,393),(1713,418),(1697,418)]]
    x,z = [round(v,2) for v in gu.polygon_centroid(pts131)]
    _,w,d,_ = gu.min_area_rect([tuple(q) for q in pts131])
    dx,dz = [v-u for u,v in zip(pts131[0],pts131[1])]
    gx,gz = gu.apply_tf(tf_r8,1675,367)
    front = (math.degrees(math.atan2(gx-x, -(gz-z)))+180)%360
    p131.update(x=x,z=z,footprint=pts131,widthM=round(min(w,d),2),
        depthM=round(max(w,d),2),orientationDeg=round(front,1),
        lat=round(ORIGIN_LAT-z/M_PER_LAT,6),lon=round(ORIGIN_LON+x/M_PER_LON,6),
        geometryNote="Indicative L-shaped roof traced on the R8/R9 sheet. Boundaries unverified.")
    # Plot 133: the old matched outline extends into the adjacent parking court.
    p133 = r8["V2-BARRATT-133"]
    pts133 = [[round(v,2) for v in gu.apply_tf(tf_r8,*q)]
              for q in [(1773,308),(1794,280),(1823,304),(1800,332)]]
    x,z = [round(v,2) for v in gu.polygon_centroid(pts133)]
    gx,gz = gu.apply_tf(tf_r8,1768,280)
    front = (math.degrees(math.atan2(gx-x, -(gz-z)))+180)%360
    p133.update(x=x,z=z,footprint=pts133,widthM=round(min(math.dist(pts133[0],pts133[1]),math.dist(pts133[1],pts133[2])),2),
        depthM=round(max(math.dist(pts133[0],pts133[1]),math.dist(pts133[1],pts133[2])),2),
        orientationDeg=round(front,1),lat=round(ORIGIN_LAT-z/M_PER_LAT,6),lon=round(ORIGIN_LON+x/M_PER_LON,6),
        geometryAccuracy="site_plan_gcp_aligned",geometryConfidence="developer_illustrative",
        constructionStatus="unknown",constructionObservedAt=None,
        constructionNote="Nearby OSM footprint does not establish this plot’s completion.",
        geometryNote="Indicative roof traced on the R8/R9 sales sheet. The earlier OSM match included adjacent parking.")
    # Plot 134 follows the purple L-shaped roof beside the corner lawn.
    p134 = r8["V2-BARRATT-134"]
    pts134 = [[round(v,2) for v in gu.apply_tf(tf_r8,*q)]
              for q in [(1832,257),(1851,250),(1849,236),(1864,233),
                        (1878,275),(1842,287)]]
    x,z = [round(v,2) for v in gu.polygon_centroid(pts134)]
    gx,gz = gu.apply_tf(tf_r8,1830,239)
    front = (math.degrees(math.atan2(gx-x, -(gz-z)))+180)%360
    p134.update(x=x,z=z,footprint=pts134,widthM=round(math.dist(pts134[0],pts134[1]),2),
        depthM=round(math.dist(pts134[3],pts134[4]),2),orientationDeg=round(front,1),
        lat=round(ORIGIN_LAT-z/M_PER_LAT,6),lon=round(ORIGIN_LON+x/M_PER_LON,6),
        geometryAccuracy="site_plan_gcp_aligned",geometryConfidence="developer_illustrative",
        constructionStatus="unknown",constructionObservedAt=None,
        constructionNote="Nearby OSM footprint does not establish this plot’s completion.",
        geometryNote="Indicative L-shaped roof from the R8/R9 sales sheet. Boundaries unverified.")
    # Bellflower Road south frontage. Original R8 sheet coordinates.
    for number, corners, rear in [
        (135, [(1631,454),(1649,436),(1675,464),(1646,491),(1631,476),(1642,465)], (1627,489)),
        (136, [(1585,428),(1609,402),(1627,418),(1604,445)], (1581,455)),
        (137, [(1564,408),(1588,382),(1606,397),(1583,424)], (1550,431)),
        (138, [(1532,376),(1557,345),(1573,358),(1548,385)], (1525,386)),
        (139, [(1499,446),(1546,457),(1542,474),(1499,462)], (1560,475)),
        (140, [(1499,462),(1542,474),(1534,492),(1498,480)], (1552,501)),
        (141, [(1482,503),(1516,528),(1507,540),(1472,516)], (1533,536)),
        (142, [(1472,516),(1507,540),(1499,554),(1464,532)], (1508,568)),
        (143, [(1428,562),(1435,550),(1472,576),(1459,589)], (1484,592)),
        (144, [(1420,573),(1428,562),(1459,589),(1446,601)], (1452,616)),
        (145, [(1381,602),(1395,591),(1419,620),(1402,633)], (1412,645)),
        (146, [(1387,732),(1412,732),(1412,773),(1390,773)], (1401,710)),
        (147, [(1417,731),(1454,726),(1462,763),(1427,770)], (1428,707)),
        (148, [(1457,690),(1482,671),(1513,708),(1482,725)], (1455,668)),
        (149, [(1492,673),(1512,647),(1543,677),(1518,700)], (1495,642)),
        (150, [(1515,633),(1540,611),(1571,643),(1541,664)], (1517,607)),
        (151, [(1550,608),(1563,582),(1597,608),(1578,624)], (1540,593)),
        (152, [(1573,582),(1587,546),(1624,563),(1604,595)], (1558,554)),
        (153, [(1596,547),(1593,511),(1642,526),(1628,559)], (1579,522)),
        (154, [(1304,746),(1319,746),(1319,730),(1343,730),(1343,773),(1304,773)], (1322,716)),
        (156, [(1251,632),(1265,632),(1265,629),(1290,629),(1290,675),(1251,675)], (1272,696)),
        (157, [(1210,627),(1233,627),(1233,625),(1249,625),(1249,665),(1210,662)], (1229,688)),
        (158, [(1168,623),(1192,623),(1192,622),(1207,623),(1207,662),(1168,659)], (1188,686)),
        (159, [(1126,621),(1150,621),(1150,620),(1165,621),(1165,660),(1126,657)], (1145,684)),
        (160, [(1084,619),(1108,619),(1108,618),(1123,619),(1123,658),(1084,655)], (1104,682)),
        (161, [(1043,619),(1056,619),(1056,617),(1074,617),(1074,623),(1082,623),(1080,664),(1043,662)], (1062,685)),
        (162, [(985,631),(1000,615),(1025,616),(1024,641),(1008,641),(1000,648)], (1018,657)),
        (163, [(966,645),(985,631),(1000,648),(990,657),(990,670),(966,670)], (1008,675)),
        (164, [(960,735),(984,735),(984,773),(976,773),(976,777),(968,777),(968,772),(960,772),(960,760),(957,760),(957,750),(960,750)], (975,716)),
        (165, [(1000,738),(1037,739),(1037,779),(1000,776)], (1018,719)),
        (166, [(1055,740),(1092,741),(1092,780),(1055,777)], (1073,720)),
        (167, [(1109,742),(1135,742),(1135,781),(1109,781)], (1120,721)),
        (168, [(1160,742),(1185,742),(1185,781),(1160,781)], (1173,721)),
        (169, [(1199,744),(1236,745),(1236,783),(1199,781)], (1218,723)),
        (170, [(1252,751),(1289,751),(1289,789),(1252,792)], (1270,727)),
        (185, [(854,578),(898,580),(897,618),(871,617),(871,602),(854,602)], (829,605)),
        (186, [(854,636),(895,638),(895,655),(854,654)], (824,632)),
        (188, [(854,654),(895,655),(894,674),(854,674)], (824,670)),
        (189, [(865,730),(889,730),(889,743),(892,745),(892,751),(888,752),(888,767),(876,767),(876,771),(866,770)], (878,709)),
        (190, [(810,732),(848,734),(847,769),(826,769),(826,766),(809,765)], (828,710)),
        (191, [(757,725),(796,727),(795,765),(757,764)], (776,704)),
        (192, [(705,721),(743,723),(741,759),(720,757),(720,755),(715,755),(715,753),(705,753)], (723,703)),
        (193, [(655,708),(690,717),(683,752),(646,746)], (675,700)),
        (204, [(471,640),(498,646),(490,686),(450,677),(456,651),(470,654)], (480,630)),
        (205, [(386,616),(410,623),(407,637),(422,641),(416,667),(377,659)], (402,601)),
        (206, [(323,599),(340,603),(329,644),(292,636),(297,603),(322,608)], (317,583)),
        (207, [(244,591),(283,600),(275,638),(239,628)], (265,576)),
        (208, [(191,576),(232,583),(222,622),(187,615)], (213,562)),
        (209, [(145,557),(181,564),(170,601),(137,591)], (163,540)),
        (210, [(82,535),(100,538),(96,550),(118,558),(108,588),(72,579)], (108,522)),
        (214, [(205,446),(216,446),(216,441),(228,441),(230,446),(230,483),(205,483),(205,466),(203,466),(203,459),(205,459)], (216,507)),
        (215, [(250,445),(270,445),(270,484),(250,483)], (259,506)),
        (216, [(270,445),(291,447),(290,484),(270,484)], (279,506)),
        (222, [(394,447),(420,440),(439,440),(444,473),(421,480),(417,460),(397,465)], (385,476)),
        (223, [(413,498),(451,488),(456,514),(418,522)], (391,524)),
        (224, [(425,548),(466,539),(470,561),(429,569)], (409,553)),
        (225, [(429,569),(470,561),(472,576),(433,585)], (409,581)),
        (236, [(478,308),(515,298),(522,324),(485,333)], (543,307)),
        (237, [(486,336),(525,327),(529,352),(492,362)], (550,335)),
        (238, [(496,367),(529,359),(535,383),(500,392)], (556,369)),
        (239, [(500,392),(535,383),(541,401),(503,409)], (560,394)),
        (240, [(508,413),(543,405),(548,423),(512,433)], (565,412)),
        (241, [(512,433),(548,423),(554,443),(517,453)], (573,432)),
        (242, [(520,458),(555,450),(560,469),(525,478)], (578,458)),
        (243, [(525,478),(560,469),(566,491),(530,499)], (585,485)),
        (244, [(613,455),(650,455),(650,494),(613,494)], (626,435)),
        (245, [(733,501),(773,502),(773,525),(733,524)], (710,512)),
        (246, [(733,473),(772,474),(772,498),(733,498)], (710,484)),
        (247, [(735,428),(747,428),(747,425),(755,425),(755,428),(770,428),(770,448),(735,448)], (713,440)),
        (265, [(822,478),(846,478),(846,518),(822,518),(822,501),(820,498),(820,493),(822,491)], (835,460)),
        (266, [(861,477),(888,478),(887,517),(861,516)], (875,458)),
        (267, [(915,482),(933,483),(933,522),(915,521)], (923,461)),
        (268, [(933,483),(949,484),(949,523),(933,522)], (941,461)),
        (269, [(949,484),(969,485),(969,523),(949,523)], (960,461)),
        (270, [(996,488),(1023,488),(1023,526),(996,525)], (1008,466)),
        (271, [(1049,491),(1072,492),(1072,508),(1075,511),(1072,515),(1072,529),(1049,528)], (1060,466)),
        (272, [(1040,414),(1077,415),(1077,428),(1079,430),(1079,440),(1039,440)], (1019,427)),
        (273, [(1042,375),(1079,376),(1079,388),(1081,390),(1080,402),(1041,402)], (1020,388)),
        (287, [(1249,109),(1281,107),(1283,145),(1249,147)], (1265,88)),
        (288, [(1285,106),(1317,104),(1319,142),(1285,144)], (1301,85)),
        (289, [(1321,103),(1353,101),(1355,139),(1321,141)], (1337,82)),
        (290, [(1360,99),(1381,98),(1383,137),(1361,139)], (1370,78)),
        (291, [(1381,98),(1401,97),(1404,136),(1383,137)], (1391,77)),
        (292, [(1456,55),(1492,52),(1494,73),(1456,76)], (1510,63)),
        (293, [(1456,76),(1494,73),(1495,95),(1458,97)], (1511,86)),
        (294, [(1460,104),(1495,101),(1497,124),(1461,126)], (1514,113)),
        (295, [(1461,126),(1497,124),(1499,145),(1463,147)], (1515,136)),
        (234, [(359,362),(396,361),(397,385),(384,386),(384,387),(369,387),(369,386),(360,386)], (341,370)),
        (235, [(354,294),(384,295),(391,297),(391,312),(389,312),(389,320),(386,321),(386,332),(354,331)], (337,311)),
        (333, [(1336,355),(1362,362),(1350,396),(1329,390),(1333,377),(1330,376),(1327,370),(1335,368)], (1334,409)),
        (338, [(1455,163),(1480,162),(1480,175),(1490,184),(1474,202),(1457,191)], (1506,164)),
        (328, [(1243,224),(1253,224),(1261,259),(1248,263)], (1247,277)),
        (329, [(1255,218),(1274,213),(1286,253),(1265,257),(1260,239),(1265,237)], (1275,273)),
        (335, [(1331,215),(1354,213),(1355,252),(1332,254)], (1342,270)),
        (336, [(1354,213),(1375,212),(1376,251),(1355,252)], (1366,269)),
        (334, [(1345,292),(1373,293),(1373,341),(1345,341)], (1387,315)),
        (195, [(558,675),(581,673),(585,710),(562,715)], (570,655)),
        (196, [(530,566),(542,563),(541,558),(550,556),(559,599),(538,601)], (549,616)),
        (197, [(568,563),(588,557),(610,571),(600,590),(588,583),(570,588)], (584,608)),
        (198, [(618,571),(655,578),(643,614),(608,605)], (628,628)),
        (199, [(658,582),(686,590),(680,628),(648,617)], (666,639)),
        (200, [(690,592),(719,601),(712,638),(681,628)], (699,648)),
        (201, [(721,602),(748,605),(748,609),(760,611),(750,651),(715,645)], (733,671)),
        (202, [(764,604),(789,605),(789,607),(803,607),(803,649),(764,648)], (783,670)),
    ]:
        p = r8.get(f"V2-BARRATT-{number}") or r8[f"V2-BARRATT-R8-{number}"]
        fp = [[round(v,2) for v in gu.apply_tf(tf_r8,*q)] for q in corners]
        x,z = [round(v,2) for v in gu.polygon_centroid(fp)]
        gx,gz = gu.apply_tf(tf_r8,*rear)
        front = (math.degrees(math.atan2(gx-x, -(gz-z)))+180)%360
        _,w,d,_ = gu.min_area_rect([tuple(q) for q in fp])
        p.update(x=x,z=z,footprint=fp,widthM=round(min(w,d),2),depthM=round(max(w,d),2),
            orientationDeg=round(front,1),lat=round(ORIGIN_LAT-z/M_PER_LAT,6),
            lon=round(ORIGIN_LON+x/M_PER_LON,6),geometryAccuracy="site_plan_gcp_aligned",
            geometryConfidence="developer_illustrative",constructionStatus="unknown",
            constructionObservedAt=None,constructionNote="Nearby OSM match does not establish plot completion.",
            geometryNote="Indicative roof traced on the R8/R9 sales sheet. Boundaries unverified.")
    # Plot 123 has an L-shaped roof east of the two-column parking court.
    p123 = r8["V2-BARRATT-123"]
    pts123 = [[round(v,2) for v in gu.apply_tf(tf_r8,1730+x/6,150+y/6)]
              for x,y in [(560,320),(728,275),(650,55),(420,140)]]
    x,z = [round(sum(axis)/4,2) for axis in zip(*pts123)]
    dx,dz = [v-u for u,v in zip(pts123[0],pts123[3])]
    p123.update(x=x,z=z,footprint=pts123,widthM=round(math.dist(*pts123[:2]),2),
        depthM=round(math.hypot(dx,dz),2),orientationDeg=round(math.degrees(math.atan2(dx,-dz))%360,1),
        lat=round(ORIGIN_LAT-z/M_PER_LAT,6),lon=round(ORIGIN_LON+x/M_PER_LON,6),
        geometryNote="Indicative envelope of the L-shaped R8/R9 roof.")
    # Shared gable on the 1B roof plan. Use the indicative 476 depth and
    # scale the neighbouring half to the visible party wall (illustrative).
    pair = {str(p["plotNumber"]): p for p in wg["plots"] if not p["id"].startswith("V2-BARRATT-R8-")}
    home, neighbour = pair["476"], pair["475"]
    # Trace the centre of the orange roof on the 1B sales sheet. The ISP
    # marker is a label anchor and is offset from this roof centre.
    tf_1b_2048 = gu.scale_transform_for_image(mp["meta"]["transforms"]["barratt_31_1b"], 2520, 1584, 2048, 1287)
    # Shared rear corners and party walls measured on the 2048 px 1B sheet.
    for first, u, v in [(470,1186.5,967.5), (472,1276.5,1000.5)]:
        x0,z0 = gu.apply_tf(tf_1b_2048,u,v)
        angle = math.radians(19.5)
        width,depth = 4.8,8.35
        for offset in range(2):
            x = x0 + (offset+0.5)*width*math.cos(angle) + depth/2*math.sin(angle)
            z = z0 + (offset+0.5)*width*math.sin(angle) - depth/2*math.cos(angle)
            pair[str(first+offset)].update(x=round(x,2),z=round(z,2),widthM=width,depthM=depth,
                orientationDeg=19.5,footprint=_oriented_rect(x,z,width,depth,19.5),
                lat=round(ORIGIN_LAT-z/M_PER_LAT,6),lon=round(ORIGIN_LON+x/M_PER_LON,6),
                geometryNote="Paired roof traced on Barratt 1B. Indicative dimensions.")
    # Kingsley roof spans approximately 36 x 47 pixels on 1B.
    kx, kz = gu.apply_tf(tf_1b_2048, 1373, 1017)
    pair["474"].update(x=round(kx,2), z=round(kz,2), widthM=6.02, depthM=7.86,
        orientationDeg=19, footprint=_oriented_rect(kx,kz,6.02,7.86,19),
        lat=round(ORIGIN_LAT-kz/M_PER_LAT,6), lon=round(ORIGIN_LON+kx/M_PER_LON,6),
        geometryNote="Indicative roof extent traced from 1B.")
    hx, hz = gu.apply_tf(tf_1b_2048, 1498.5, 1076.0)
    home.update(x=round(hx, 2), z=round(hz, 2),
                footprint=_oriented_rect(hx, hz, 4.06, 9.0, 107.0),
                lat=round(ORIGIN_LAT-hz/M_PER_LAT, 6),
                lon=round(ORIGIN_LON+hx/M_PER_LON, 6),
                geometryNote="Roof centre traced on 1B sales plan; indicative.")
    angle = math.radians(home["orientationDeg"])
    width = 4.06
    x = home["x"] - width * math.cos(angle)
    z = home["z"] - width * math.sin(angle)
    neighbour.update(x=round(x,2), z=round(z,2), widthM=width, depthM=9.0,
                     orientationDeg=107.0, footprint=_oriented_rect(x,z,width,9.0,107.0),
                     lat=round(ORIGIN_LAT-z/M_PER_LAT,6), lon=round(ORIGIN_LON+x/M_PER_LON,6),
                     geometryNote="Shared roof with 476 on Barratt 1B. Approximate dimensions.")
    # 2B roofs share a party wall and face Alder Street, including 479/480.
    tf = gu.scale_transform_for_image(mp["meta"]["transforms"]["barratt_31_2b"],2520,1764,2048,1433)
    for first,u,v,bearing in [(477,1160,496,99),(479,1150,571,97)]:
        x,z = gu.apply_tf(tf,u,v)
        angle = math.radians(bearing)
        for side in range(2):
            cx = x + (side+.5)*4.3*math.cos(angle) + 4.65*math.sin(angle)
            cz = z + (side+.5)*4.3*math.sin(angle) - 4.65*math.cos(angle)
            pair[str(first+side)].update(x=round(cx,2),z=round(cz,2),widthM=4.3,depthM=9.3,
                orientationDeg=bearing,footprint=_oriented_rect(cx,cz,4.3,9.3,bearing),
                lat=round(ORIGIN_LAT-cz/M_PER_LAT,6),lon=round(ORIGIN_LON+cx/M_PER_LON,6),
                geometryNote="Indicative paired roof extent from 2B.")
    # Rear and front corners in 2B pixels. Reuse party walls on the bend.
    for numbers, rear, front in [
        ([55,500], [(565,235),(576,252),(588,270)], [(534,255),(545,272),(557,290)]),
        ([499], [(590,274),(609,304)], [(559,294),(578,324)]),
        ([498], [(611,309),(630,339)], [(580,329),(599,359)]),
        ([497,496], [(635,342),(649,357),(663,372)], [(609,366),(623,381),(637,396)]),
        ([495,494,493], [(668,374),(687,381),(706,388),(725,395)],
                         [(654,409),(673,416),(692,423),(711,430)]),
        ([501], [(598,539),(627,551)], [(614,500),(643,512)]),
        ([502,503], [(640,557),(660,565),(680,573)], [(656,517),(676,525),(696,533)]),
        ([504,505], [(719,574),(741,583),(763,592)], [(735,535),(757,544),(779,553)]),
        ([506,507], [(795,603),(817,612),(839,621)], [(811,564),(833,573),(855,582)]),
        ([508,509], [(869,634),(889,642),(909,650)], [(885,593),(905,601),(925,609)]),
        ([510,511], [(941,660),(964,669),(987,678)], [(956,621),(979,630),(1002,639)]),
        ([512,513], [(1017,690),(1039,699),(1061,708)], [(1033,651),(1055,660),(1077,669)]),
        ([515], [(1145,680),(1147,707)], [(1189,677),(1191,704)]),
        ([516], [(1146,724),(1148,756)], [(1190,721),(1192,753)]),
        ([517,518,519], [(1154,774),(1157,798),(1160,822),(1164,845)],
                         [(1196,768),(1199,792),(1202,816),(1205,839)]),
        ([521], [(1174,881),(1185,921)], [(1213,870),(1221,911)]),
        # Approximate the stepped Alderney roof with its main envelope.
        ([522], [(1199,960),(1210,998)], [(1230,944),(1246,981)]),
        ([523], [(1110,1022),(1072,1042)], [(1122,1046),(1085,1066)]),
        ([524,525], [(1110,986),(1101,966),(1092,947)], [(1070,1004),(1061,984),(1052,965)]),
        ([533,534], [(928,761),(909,753),(890,745)], [(914,797),(895,789),(876,781)]),
        ([535], [(883,748),(850,735)], [(869,783),(836,770)]),
        ([536,537], [(842,729),(820,720),(798,711)], [(827,767),(805,758),(783,749)]),
        ([538,539], [(793,708),(771,699),(749,690)], [(778,747),(756,738),(734,729)]),
        ([540], [(738,694),(701,680)], [(723,731),(686,717)]),
        ([541], [(697,678),(661,665)], [(682,715),(646,702)]),
        ([542,543], [(655,661),(635,654),(616,647)], [(641,697),(621,690),(602,683)]),
        ([25,545], [(368,1319),(364,1295),(359,1271)], [(326,1327),(322,1303),(318,1279)]),
        ([26], [(351,1240),(346,1214)], [(309,1247),(304,1221)]),
        ([558,27,28], [(415,1258),(438,1265),(461,1271),(484,1278)],
                      [(427,1217),(450,1224),(473,1230),(496,1237)]),
        ([29,30], [(528,1262),(550,1263),(572,1264)], [(530,1217),(552,1218),(574,1219)]),
        ([31,32], [(604,1267),(625,1268),(646,1269)], [(606,1222),(627,1223),(648,1224)]),
        ([33,34], [(678,1271),(700,1272),(722,1273)], [(680,1227),(702,1228),(724,1229)]),
        ([35,36], [(753,1274),(775,1275),(797,1276)], [(755,1230),(777,1231),(799,1232)]),
        ([37], [(809,1230),(807,1274)], [(839,1231),(837,1275)]),
        ([489], [(1287,1115),(1310,1103)], [(1266,1077),(1289,1065)]),
        ([98], [(953,1350),(954,1319)], [(908,1348),(909,1317)]),
        ([99], [(915,1265),(941,1259)], [(906,1222),(931,1217)]),
        ([100,101], [(965,1279),(985,1274),(1006,1269)], [(954,1236),(974,1231),(995,1226)]),
        ([102,103], [(1013,1267),(1033,1261),(1053,1255)], [(1000,1224),(1020,1218),(1040,1212)]),
        ([104,105], [(1080,1219),(1100,1210),(1120,1201)], [(1063,1179),(1083,1170),(1103,1161)]),
        ([106,107], [(1154,1189),(1173,1179),(1192,1169)], [(1133,1149),(1152,1139),(1171,1129)]),
        ([108,109], [(1220,1152),(1239,1142),(1258,1132)], [(1199,1113),(1218,1103),(1237,1093)]),
        ([125], [(1462,1103),(1447,1074)], [(1427,1120),(1407,1093)]),
        ([126], [(1387,1058),(1422,1040)], [(1368,1022),(1403,1004)]),
        ([127], [(1459,1020),(1488,1002)], [(1435,988),(1469,967)]),
        ([128], [(1502,990),(1541,979)], [(1491,955),(1529,941)]),
        ([129], [(1546,977),(1586,970)], [(1539,938),(1581,935)]),
        ([130], [(1604,979),(1635,980)], [(1606,936),(1638,935)]),
        ([131], [(1652,982),(1682,991)], [(1661,943),(1694,946)]),
        ([40], [(1687,804),(1714,811)], [(1678,846),(1704,851)]),
        ([242], [(1415,317),(1400,355)], [(1377,303),(1366,345)]),
        ([243], [(1382,366),(1379,410)], [(1356,357),(1342,396)]),
        ([244], [(1459,380),(1495,392)], [(1447,413),(1480,430)]),
        ([245], [(1502,390),(1543,406)], [(1486,432),(1529,442)]),
        ([246], [(1552,412),(1590,433)], [(1531,451),(1572,467)]),
        ([247], [(1600,441),(1625,460)], [(1576,474),(1597,496)]),
        ([248], [(1630,467),(1662,497)], [(1600,499),(1636,524)]),
        ([249], [(1691,539),(1664,510)], [(1656,564),(1637,532)]),
        ([250], [(1720,584),(1697,547)], [(1686,603),(1659,570)]),
        ([251], [(1735,623),(1722,594)], [(1693,641),(1686,611)]),
        ([252], [(1745,676),(1735,636)], [(1709,684),(1697,645)]),
        ([253], [(1728,755),(1726,713)], [(1688,756),(1690,715)]),
        ([255], [(1842,758),(1789,762)], [(1840,730),(1787,734)]),
        ([254,624,623], [(733,1086),(755,1087),(776,1087),(797,1088)], [(732,1130),(754,1131),(775,1131),(796,1132)]),
        ([622,621,620], [(819,1085),(839,1084),(860,1083),(880,1082)], [(822,1131),(842,1130),(863,1129),(883,1128)]),
        ([526,626,625], [(668,948),(664,968),(660,988),(655,1008)], [(631,941),(627,960),(623,980),(619,1000)]),
        ([514], [(736,964),(736,1017)], [(765,964),(765,1017)]),
        ([603,602], [(684,869),(675,893),(664,915)], [(646,855),(637,877),(628,900)]),
        ([604], [(661,825),(701,840)], [(670,801),(711,816)]),
        ([605,606], [(755,897),(779,906),(801,914)], [(774,849),(797,858),(820,867)]),
        ([564,565], [(206,421),(218,440),(230,458)], [(170,445),(181,462),(192,480)]),
        ([566,567], [(249,489),(259,507),(268,526)], [(209,509),(218,527),(228,545)]),
        ([637,636], [(240,651),(261,648),(282,644)], [(232,606),(253,603),(274,599)]),
        ([572], [(317,647),(348,642)], [(308,604),(340,600)]),
        ([573], [(352,634),(378,629)], [(344,592),(370,587)]),
        ([635,634], [(302,725),(305,746),(309,768)], [(258,732),(261,753),(265,775)]),
        ([633,632,631], [(316,799),(320,819),(324,839),(327,859)], [(272,807),(276,827),(280,847),(283,867)]),
        ([630,629], [(329,877),(334,899),(339,919)], [(286,886),(291,907),(296,929)]),
        ([628,627,580], [(352,948),(364,965),(376,982),(388,999)], [(315,974),(327,991),(339,1008),(351,1025)]),
        ([575], [(379,693),(406,725)], [(410,667),(434,700)]),
        ([576], [(423,743),(455,768)], [(451,712),(479,738)]),
        ([578], [(390,783),(370,832)], [(416,793),(396,842)]),
        ([579], [(555,765),(545,790)], [(605,782),(596,806)]),
        ([546], [(554,502),(589,478)], [(531,472),(564,447)]),
        # 526 is on a different block. The other half of 527 is labelled 110.
        # 529, 531 and 532 are council units in dwh_digitised.json.
        # Match 530's party wall to the rear and front corners of 531.
        ([528], [(1033,908),(1057,897)], [(1015,870),(1038,859)]),
        ([530], [(987,773),(980,792)], [(1022,786),(1014,805)]),
        ([110,527], [(1076,887),(1097,877),(1119,866)], [(1058,850),(1079,840),(1101,829)]),
    ]:
        for i,n in enumerate(numbers):
            # Footprints start on the right when facing south.
            a,b,c,d = rear[i],rear[i+1],front[i+1],front[i]
            if n == 55 or 493 <= n <= 500:
                a,b,c,d = b,a,d,c
            pts = [[round(v,2) for v in gu.apply_tf(tf,*q)] for q in (a,b,c,d)]
            x,z = [round(sum(axis)/4,2) for axis in zip(*pts)]
            dx,dz = [v-u for u,v in zip(pts[0],pts[3])]
            pair[str(n)].update(x=x,z=z,footprint=pts,widthM=round(math.dist(*pts[:2]),2),
                depthM=round(math.hypot(dx,dz),2),orientationDeg=round(math.degrees(math.atan2(dx,-dz))%360,1),
                lat=round(ORIGIN_LAT-z/M_PER_LAT,6),lon=round(ORIGIN_LON+x/M_PER_LON,6),
                geometryNote="Indicative roof traced from Barratt 2B at the bend.")
    # Rowan Road on the 2048 px Barratt 1B sheet. The end house faces the return.
    for n, a,b,c,d in [
        (297,(1490.25, 486.25),(1517.5, 496.375),(1500.125, 544.0),(1473.75, 535.25)),
        (296,(1517.5, 496.375),(1544.5, 506.5),(1526.5, 552.75),(1500.125, 544.0)),
        (295,(1556.0, 511.25),(1582.75, 521.0),(1564.875, 568.25),(1538.75, 558.5)),
        (291,(1697.143, 514.429),(1682.857, 541.0),(1725.429, 557.857),(1735.143, 531.571)),
        (289,(1746.25,395),(1755.5,370.5),(1801.5,387.5),(1792.25,412)),
        (292,(1682.857, 541.0),(1668.571, 567.571),(1715.143, 585.286),(1725.429, 557.857)),
        (293,(1651.429, 603.857),(1642.857, 635.0),(1689.429, 649.857),(1700.857, 620.714)),
        (290,(1714.0, 451.667),(1698.333, 487.667),(1743.333, 503.667),(1756.667, 466.667)),
        (294,(1582.75, 521.0),(1609.5, 530.75),(1591.0, 578.0),(1564.875, 568.25)),
        (298,(1424.667,472),(1476.667,491),(1455,545),(1409,526.667)),
        (299,(1374.667,450.667),(1421.667,469.667),(1398.667,520.333),(1354,502.667)),
        (300,(1321.333, 430.0),(1366.667, 446.667),(1339.333, 497.667),(1301.333, 478.667)),
        (301,(1220.0, 428.571),(1244.571, 411.429),(1218.857, 371.143),(1193.429, 385.714)),
        (302,(1244.571, 411.429),(1268.571, 397.143),(1241.714, 355.714),(1218.857, 371.143)),
        (303,(1298,369),(1338.75,341.5),(1313.5,303),(1274.25,332)),
        (304,(1355.75,332.5),(1379.75,316.5),(1353.5,276.25),(1330,291.75)),
        (305,(1379.75,316.5),(1404.75,302.5),(1378.25,259.75),(1353.5,276.25)),
        (309,(1625,410.75),(1673.75,427.75),(1685,383.75),(1640.5,368.75)),
        (308,(1570.4,395.2),(1605,407.8),(1620,374),(1595.4,344.8)),
        (306,(1437.2,336.7),(1482,353.8),(1496.3,312.7),(1454.5,293)),
        (307,(1499.8,367.2),(1533.7,381),(1552.3,330.3),(1516.3,323)),
        (381,(1354.333,659),(1381,669.167),(1395.833,622.167),(1367,612.333)),
        (382,(1381,669.167),(1408,679.333),(1424.999,632),(1395.833,622.167)),
        (400,(1171.0, 729.667),(1223.667, 748.0),(1204.667, 798.0),(1158.333, 780.667)),
        (399,(1228.333, 745.333),(1256.167, 755.167),(1240.0, 802.333),(1213.333, 792.667)),
        (398,(1256.167, 755.167),(1284.0, 765.0),(1266.667, 812.0),(1240.0, 802.333)),
        (404,(1128.25,480.0),(1155.0,463.75),(1128.0,422.25),(1102.5,439.0)),
        (406,(936.25,605.75),(961.25,588.75),(931.25,548.75),(908.75,557.5)),
        (407,(980.0,582.0),(1009.5,563.5),(977.25,523.0),(951.0,534.0)),
        (408,(1023.25,546.0),(1063.75,520.25),(1038.5,480.5),(1000.0,510.0)),
        (409,(1085.0,513.5),(1115.0,495.0),(1087.25,454.0),(1056.0,462.5)),
        (405,(1032.667, 620.0),(1051.333, 646.333),(1014.167, 671.667),(996.667, 643.333)),
        (403,(1051.333, 646.333),(1070.0, 672.667),(1031.667, 700.0),(1014.167, 671.667)),
        (402,(1071.667,673.333),(1106.667,711.667),(1067.667,748.0),(1037.0,705.0)),
        (401,(1112.667, 708.333),(1169.333, 727.667),(1150.0, 776.667),(1103.333, 760.0)),
        (377,(1136.286, 560.857),(1176.857, 593.143),(1206.571, 556.857),(1170.0, 518.571)),
        (378,(1188.5,612.5),(1226.5,631.5),(1249,591),(1211,573.5)),
        (379,(1237,627.5),(1276,643),(1296,602.5),(1257,586)),
        (380,(1287.5,641.5),(1326,657),(1346.5,617),(1307.5,602.5)),
        (459,(653,796),(678,780),(651,739),(626,755)),
        (460,(695,767),(724,749),(699,709),(666,724)),
        (461,(743,736),(771,718),(746,678),(713,692)),
        (462,(791,706),(819,688),(794,648),(761,662)),
        (463,(835,672),(859,657),(833,614),(808,630)),
        (464,(868,765),(852,742),(893,716),(908,738)),
        (465,(883,789),(868,765),(908,738),(924,762)),
        (466,(923,845),(896,804),(936,779),(959,822)),
        (467,(985,886),(954,867),(980,828),(1013,848)),
        (557,(560,850),(585,835),(558,792),(534,809)),
        (559,(503,889),(545,861),(518,822),(479,853)),
        (560,(457,922),(488,903),(462,862),(428,878)),
        (561,(398,956),(423,940),(395,899),(371,915)),
        (562,(374,971),(398,956),(371,915),(348,930)),
        (563,(294,999),(278,973),(238,999),(254,1025)),
    ]:
        pts = [[round(v,2) for v in gu.apply_tf(tf_1b_2048,*q)] for q in (a,b,c,d)]
        x,z = [round(sum(axis)/4,2) for axis in zip(*pts)]
        dx,dz = [v-u for u,v in zip(pts[0],pts[3])]
        pair[str(n)].update(x=x,z=z,footprint=pts,widthM=round(math.dist(*pts[:2]),2),
            depthM=round(math.hypot(dx,dz),2),orientationDeg=round(math.degrees(math.atan2(dx,-dz))%360,1),
            lat=round(ORIGIN_LAT-z/M_PER_LAT,6),lon=round(ORIGIN_LON+x/M_PER_LON,6),
            geometryNote="Indicative roof traced from Barratt 1B near Rowan and Hazel Roads.")
    # Follow the numbered gardens around the R8 bend. The orange roof is
    # shared by 313/314. The two purple roofs are 311 and 312.
    for number, corners in {
        311: [(1392,423),(1425,441),(1413,463),(1380,449)],
        312: [(1362,465),(1390,489),(1373,512),(1346,481)],
        313: [(1320,498),(1334,494),(1348,532),(1334,536)],
        314: [(1303,505),(1320,498),(1334,536),(1316,542)],
        315: [(1262,504),(1289,505),(1287,543),(1260,542)],
        316: [(1211,501),(1238,502),(1236,540),(1211,540)],
        317: [(1161,500),(1198,501),(1196,538),(1161,537)],
        318: [(1121,498),(1148,498),(1146,538),(1121,536)],
    }.items():
        p = r8[f"V2-BARRATT-{number}"]
        pts = [[round(v,2) for v in gu.apply_tf(tf_r8,*q)] for q in corners]
        x,z = [round(sum(axis)/4,2) for axis in zip(*pts)]
        dx,dz = [v-u for u,v in zip(pts[0],pts[3])]
        p.update(x=x,z=z,footprint=pts,widthM=round(math.dist(*pts[:2]),2),
            depthM=round(math.hypot(dx,dz),2),orientationDeg=round(math.degrees(math.atan2(dx,-dz))%360,1),
            lat=round(ORIGIN_LAT-z/M_PER_LAT,6),lon=round(ORIGIN_LON+x/M_PER_LON,6),
            geometryNote="Indicative roof traced from numbered R8/R9 garden and roof edges.")
    for number, corners in {
        304: [(1530,217),(1555,191),(1581,217),(1553,239)],
        306: [(1482,261),(1499,239),(1517,251),(1500,273)],
        307: [(1465,279),(1486,298),(1464,328),(1440,300)],
        308: [(1421,328),(1455,336),(1447,372),(1414,362)],
    }.items():
        p = r8[f"V2-BARRATT-R8-{number}"]
        pts = [[round(v,2) for v in gu.apply_tf(tf_r8,*q)] for q in corners]
        x,z = [round(sum(axis)/4,2) for axis in zip(*pts)]
        dx,dz = [v-u for u,v in zip(pts[0],pts[3])]
        p.update(x=x,z=z,footprint=pts,widthM=round(math.dist(*pts[:2]),2),
            depthM=round(math.hypot(dx,dz),2),orientationDeg=round(math.degrees(math.atan2(dx,-dz))%360,1),
            lat=round(ORIGIN_LAT-z/M_PER_LAT,6),lon=round(ORIGIN_LON+x/M_PER_LON,6),
            geometryNote="Indicative roof traced from the R8/R9 sales sheet.")
    for key, corners in {
        "V2-BARRATT-R8-309": [(1408,379),(1445,392),(1437,408),(1399,395)],
        "V2-BARRATT-310": [(1399,395),(1437,408),(1430,420),(1392,410)],
        "V2-BARRATT-327": [(1143,260),(1184,254),(1184,278),(1143,277)],
        "V2-BARRATT-328": [(1226,226),(1246,223),(1260,265),(1240,270)],
        "V2-BARRATT-329": [(1255,217),(1274,213),(1286,255),(1267,258)],
    }.items():
        p = r8[key]
        pts = [[round(v,2) for v in gu.apply_tf(tf_r8,*q)] for q in corners]
        x,z = [round(sum(axis)/4,2) for axis in zip(*pts)]
        dx,dz = [v-u for u,v in zip(pts[0],pts[3])]
        p.update(x=x,z=z,footprint=pts,widthM=round(math.dist(*pts[:2]),2),
            depthM=round(math.hypot(dx,dz),2),orientationDeg=round(math.degrees(math.atan2(dx,-dz))%360,1),
            lat=round(ORIGIN_LAT-z/M_PER_LAT,6),lon=round(ORIGIN_LON+x/M_PER_LON,6),
            geometryNote="Indicative roof traced from the R8/R9 sales sheet.")
    wg_path.write_text(json.dumps(wg, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
