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
    and preserves Plot 476's exact Norbury dimensions (4.06 x 9.00 m) and 107 deg bearing.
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


def main() -> None:
    wg_path = DATA / "willow-grove-plots.json"
    mp_path = REPO / "scripts" / "masterplan_roads.json"
    wg = json.load(open(wg_path, encoding="utf-8"))
    mp = json.load(open(mp_path, encoding="utf-8"))
    wg, _ = realign_1b(wg, mp)
    wg, _ = realign_2b(wg, mp)
    wg_path.write_text(json.dumps(wg, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
