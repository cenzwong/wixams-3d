#!/usr/bin/env python3
"""
Re-aligns Barratt Homes Parcel 3.1 (2B) plots in willow-grove-plots.json onto
the validated 10-GCP 2D similarity transform stored in scripts/masterplan_roads.json,
and evaluates held-out 1B ghost-house checkpoints.

Needs only scripts/masterplan_roads.json, public/data/willow-grove-plots.json,
and georef_utils.py (no rasters or scratch directory).
"""

from __future__ import annotations

import json
import math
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


def realign_2b(wg: dict, mp: dict) -> tuple[dict, dict]:
    """Return (updated willow-grove dict, validated 2048px transform dict)."""
    mp_2b = mp["meta"]["transforms"]["barratt_31_2b"]
    tf_2b_2048 = gu.scale_transform_for_image(mp_2b, 2520, 1764, 2048, 1433)

    # Cross-check against shared 1B ghost houses visible in the 2B site plan
    p1b_map = {p["plotNumber"]: (p["x"], p["z"]) for p in wg["plots"] if p["parcel"] == "3-1-1b"}
    b2b_chk_candidates = [
        ((1228, 405), "476"),
        ((1188, 396), "475"),
        ((1142, 384), "474"),
        ((1095, 370), "473"),
        ((1042, 354), "472"),
        ((985, 336), "471"),
        ((942, 322), "470"),
        ((812, 276), "467"),
    ]
    b2b_chk = [(px, p1b_map[pn], f"{pn}_GH") for px, pn in b2b_chk_candidates if pn in p1b_map]
    err_mp2b = []
    for (u, v), (tx, tz), lbl in b2b_chk:
        px, pz = gu.apply_tf(tf_2b_2048, u, v)
        err_mp2b.append((lbl, round(math.hypot(px - tx, pz - tz), 2)))
    mp2b_chk_rmse = round(math.sqrt(sum(e * e for _, e in err_mp2b) / len(err_mp2b)), 2) if err_mp2b else None

    tf_2b_2048["gcpCount"] = 10
    tf_2b_2048["checkCount"] = len(b2b_chk)
    tf_2b_2048["independentCheckRmseM"] = mp2b_chk_rmse
    tf_2b_2048["checkDetails"] = [{"label": l, "errM": e} for l, e in err_mp2b]

    # Rigid delta between old 2-pt stitch and validated 10-GCP fit using Plots 500, 477, 564, 25, 98, 489
    wg_2b_map = {p["plotNumber"]: (p["x"], p["z"]) for p in wg["plots"] if p["parcel"] == "3-1-2b"}
    align_old_to_new = gu.fit_similarity(
        [wg_2b_map[k] for k in ("500", "477", "564", "25", "98", "489")],
        [gu.apply_tf(tf_2b_2048, u, v) for u, v in [(600, 260), (1135, 505), (208, 430), (385, 1308), (912, 1318), (1285, 1140)]],
    )

    moved = 0
    for p in wg["plots"]:
        if p["parcel"] != "3-1-2b":
            continue
        nx, nz = gu.apply_tf(align_old_to_new, p["x"], p["z"])
        dx, dz = nx - p["x"], nz - p["z"]
        p["x"] = round(nx, 2)
        p["z"] = round(nz, 2)
        p["lat"] = round(ORIGIN_LAT - nz / M_PER_LAT, 6)
        p["lon"] = round(ORIGIN_LON + nx / M_PER_LON, 6)
        if p.get("footprint"):
            p["footprint"] = [[round(fx + dx, 2), round(fz + dz, 2)] for fx, fz in p["footprint"]]
        p.pop("alignmentWarning", None)
        moved += 1

    p476_pos = p1b_map["476"]
    p477_new = next(p for p in wg["plots"] if p["parcel"] == "3-1-2b" and p["plotNumber"] == "477")
    gap476 = round(math.hypot(p476_pos[0] - p477_new["x"], p476_pos[1] - p477_new["z"]), 1)
    wg["metadata"]["alignments"]["3-1-2b"] = {
        "method": "Validated 10-GCP 2D similarity fit aligned across Hazel Rd / Alder St shared Parcel 3.1 (1B) ghost houses & southern loop",
        "scale": tf_2b_2048["scale"],
        "rotationDeg": tf_2b_2048["rotationDeg"],
        "rmseM": tf_2b_2048["rmseM"],
        "independentCheckRmseM": mp2b_chk_rmse,
        "alignmentWarning": None,
        "plot476To477GapM": gap476,
    }

    print(
        f"[BARRATT 3.1 2B] fitRMSE={tf_2b_2048['rmseM']}m, checkRMSE={mp2b_chk_rmse}m, "
        f"details={err_mp2b}"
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
    wg, _ = realign_2b(wg, mp)
    wg_path.write_text(json.dumps(wg, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
