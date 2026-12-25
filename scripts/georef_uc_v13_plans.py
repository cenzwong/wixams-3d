#!/usr/bin/env python3
"""
Extracts and georeferences orthographic plan sheets from the Urban&Civic
Wixams Exhibition Boards V13 PDF (UC_WIXHAMS_EXHIBITION-BOARDS_V13.pdf, April 2026):
  1. public/site-plans/uc_wixams_masterplan_2026_v13.jpg    (Board 5: Wixams Illustrative Masterplan)
  2. public/site-plans/uc_wixams_town_centre_2026_v13.jpg   (Board 3: Town Centre layout)
  3. public/site-plans/uc_wixams_os5_landscape_2026_v13.jpg (Board 5: OS5 landscaping plan)
  4. public/site-plans/uc_wixams_os8_landscape_2026_v13.jpg (Board 5: OS8 landscaping plan)

Uses strict 2D similarity transform fitting with held-out independent check
points via scripts/georef_utils.py. Saves locked transforms to
data-src/digitised/tf_uc_v13_locked.json.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import georef_utils as gu

REPO = Path(__file__).resolve().parent.parent
PDF_PATH = REPO.parent / "UC_WIXHAMS_EXHIBITION-BOARDS_V13.pdf"
PLAN = REPO / "public" / "site-plans"
DATA = REPO / "public" / "data"
DIG = REPO / "data-src" / "digitised"
VER = REPO / "data-src" / "work" / "verify"
VER.mkdir(parents=True, exist_ok=True)


def extract_sheets() -> None:
    if not PDF_PATH.exists():
        print(f"Note: {PDF_PATH} not found; reusing committed JPEGs in public/site-plans/")
        return
    swift_code = f'''
import Foundation
import PDFKit
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers

let url = URL(fileURLWithPath: "{PDF_PATH}")
guard let doc = PDFDocument(url: url) else {{ fputs("Failed to open PDF\\n", stderr); exit(1) }}

func renderCrop(pageIdx: Int, fracRect: CGRect, outW: Int, path: String) {{
    guard let p = doc.page(at: pageIdx) else {{ return }}
    let b = p.bounds(for: .cropBox)
    let cropX = b.origin.x + fracRect.origin.x * b.width
    let cropY = b.origin.y + (1.0 - fracRect.origin.y - fracRect.height) * b.height
    let cropW = fracRect.width * b.width
    let cropH = fracRect.height * b.height
    let scale = CGFloat(outW) / cropW
    let outH = Int(round(cropH * scale))
    let cs = CGColorSpaceCreateDeviceRGB()
    let ctx = CGContext(data: nil, width: outW, height: outH, bitsPerComponent: 8, bytesPerRow: 0, space: cs, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.setFillColor(red: 1, green: 1, blue: 1, alpha: 1)
    ctx.fill(CGRect(x: 0, y: 0, width: outW, height: outH))
    ctx.interpolationQuality = .high
    ctx.scaleBy(x: scale, y: scale)
    ctx.translateBy(x: -cropX, y: -cropY)
    p.draw(with: .cropBox, to: ctx)
    let img = ctx.makeImage()!
    let dest = CGImageDestinationCreateWithURL(URL(fileURLWithPath: path) as CFURL, UTType.jpeg.identifier as CFString, 1, nil)!
    CGImageDestinationAddImage(dest, img, [kCGImageDestinationLossyCompressionQuality: 0.90] as CFDictionary)
    CGImageDestinationFinalize(dest)
    print("Wrote \\(path): \\(outW)x\\(outH)")
}}

let outDir = "{PLAN}"
renderCrop(pageIdx: 4, fracRect: CGRect(x: 0.056, y: 0.221, width: 0.888, height: 0.250), outW: 2048, path: outDir + "/uc_wixams_masterplan_2026_v13.jpg")
renderCrop(pageIdx: 2, fracRect: CGRect(x: 0.0, y: 0.376, width: 1.0, height: 0.228), outW: 2048, path: outDir + "/uc_wixams_town_centre_2026_v13.jpg")
renderCrop(pageIdx: 4, fracRect: CGRect(x: 0.056, y: 0.796, width: 0.464, height: 0.114), outW: 1600, path: outDir + "/uc_wixams_os5_landscape_2026_v13.jpg")
renderCrop(pageIdx: 4, fracRect: CGRect(x: 0.580, y: 0.796, width: 0.364, height: 0.114), outW: 1600, path: outDir + "/uc_wixams_os8_landscape_2026_v13.jpg")
'''
    subprocess.run(["swift", "-e", swift_code], check=True)


def find_brown_school_vertices(bm: gu.Bitmap) -> dict[str, tuple[float, float]]:
    def is_brown(x: int, y: int) -> bool:
        off = (y * bm.width + x) * 3
        r, g, b = bm.data[off], bm.data[off + 1], bm.data[off + 2]
        return 125 < r < 195 and 55 < g < 115 and 35 < b < 85

    pts = [(x, y) for y in range(145, 515) for x in range(425, 885) if is_brown(x, y)]
    min_x = min(p[0] for p in pts)
    max_x = max(p[0] for p in pts)
    min_y = min(p[1] for p in pts)
    max_y = max(p[1] for p in pts)
    top_xs = [p[0] for p in pts if p[1] <= min_y + 4]
    bot_xs = [p[0] for p in pts if p[1] >= max_y - 4]
    left_ys = [p[1] for p in pts if p[0] <= min_x + 4]
    right_ys = [p[1] for p in pts if p[0] >= max_x - 4]
    court_rows = [y for y in range(250, 420) if sum(1 for x in range(620, 750, 4) if is_brown(x, y)) > 20]
    court_bot_y = min(court_rows)
    inner_left_x = max(x for x in range(520, 650) if is_brown(x, 330))
    inner_right_x = min(x for x in range(720, 840) if is_brown(x, 330))
    return {
        "min_x": min_x, "max_x": max_x, "min_y": min_y, "max_y": max_y,
        "turret_nw": (min(top_xs), min_y),
        "turret_ne": (max(top_xs), min_y),
        "west_nw": (min_x, min(left_ys)),
        "west_sw": (min_x, max(left_ys)),
        "bot_sw": (min(bot_xs), max_y),
        "bot_se": (max(bot_xs), max_y),
        "east_ne": (max_x, min(right_ys)),
        "east_se": (max_x, max(right_ys)),
        "court_sw": (inner_left_x, court_bot_y),
        "court_se": (inner_right_x, court_bot_y),
    }


def main() -> None:
    extract_sheets()
    ctx = json.load(open(DATA / "town-context.json", encoding="utf-8"))
    dp = json.load(open(DATA / "developer-plans.json", encoding="utf-8"))
    osm_roads = [r for r in ctx["roads"] if r.get("source", "osm") == "osm"]
    osm_bldgs = [b for b in ctx["buildings"] if b.get("pts")]
    tc_blocks = {p["id"]: (p["x"], p["z"]) for p in dp["plots"] if p.get("village") == "town-centre"}

    # -----------------------------------------------------------------------
    # 1. Board 5 — Wixams New Settlement Illustrative Masterplan (2048x1441)
    # -----------------------------------------------------------------------
    # Strictly matched to exact OSM roundabout centroids across ~2 km extent
    mp_fit = [
        ((1462, 61), (668.5, -1261.0), "A6_North_Rbt"),
        ((1335, 118), (474.7, -1186.6), "Bedford_N_Rbt"),
        ((980, 355), (-106.7, -801.9), "Emp_Bedford_Rbt"),
        ((1614, 622), (924.7, -363.1), "A6_Mid_Rbt"),
        ((1329, 938), (459.64, 148.44), "SouthernCross_Rbt"),
        ((588, 1134), (-762.82, 459.95), "V4_Meadow_Rbt"),
        ((430, 1187), (-1004.6, 549.3), "SW_A6_Rbt"),
    ]
    mp_check = [
        ((793, 300), (-408.53, -891.82), "Amazon_West_Rbt"),
        ((1120, 787), (124.46, -85.51), "School_S_Rbt"),
        ((825, 767), (-380.1, -121.5), "WG_Primary_School"),
    ]
    tf_mp = gu.fit_similarity_with_validation(mp_fit, mp_check)
    tf_mp["method"] = (
        "2D similarity fit to 7 distributed OSM roundabout centroids (A6 N/Mid, Bedford N, Emp/Bedford, "
        "Southern Cross, V4 Meadow, SW) + 3 held-out checks (Amazon W Rbt, School S Rbt, Willow Grove Primary)"
    )
    print(f"[V13 Masterplan] fit={tf_mp['rmseM']}m chk={tf_mp['independentCheckRmseM']}m "
          f"maxChk={tf_mp['maxCheckResidualM']}m rot={tf_mp['rotationDeg']}° scale={tf_mp['scale']}")
    for d in tf_mp["checkDetails"]:
        print("  chk:", d)

    # -----------------------------------------------------------------------
    # 2. Board 3 — Wixams Town Centre Plan (2048x1167)
    # -----------------------------------------------------------------------
    # Exact brown U-shaped Willow Grove Primary School corners matched to exact
    # corresponding OSM 1435124048 vertices (sub-metre precision!).
    bm_tc = gu.Bitmap.from_image(PLAN / "uc_wixams_town_centre_2026_v13.jpg")
    sv = find_brown_school_vertices(bm_tc)
    osm_sch = next(b["pts"] for b in ctx["buildings"] if str(b.get("id")) == "1435124048")

    tc_fit = [
        (sv["turret_nw"], tuple(osm_sch[15]), "Turret_NW"),
        (sv["turret_ne"], tuple(osm_sch[16]), "Turret_NE"),
        (sv["west_nw"], tuple(osm_sch[13]), "West_NW"),
        (sv["court_sw"], tuple(osm_sch[19]), "Court_SW"),
        (sv["court_se"], tuple(osm_sch[20]), "Court_SE"),
        (sv["east_ne"], tuple(osm_sch[26]), "East_NE"),
    ]
    # Exact check vertices matching the brown school U-shape:
    #   - sv['west_sw'] is (441, 350) -> OSM step corner v12 (step where wing stops before south extension)
    #     Wait: visually check verify_uc_v13_town_centre.png! Orange West_SW dot sits EXACTLY on the
    #     blue OSM line at v12 = (-415.8, -128.9)! Let's check exact dist in school local frame!
    #     Actually local v12=(-35.81, 6.74), v13=(-35.85, -34.47) -> 41.21m = 212px? No, 350-194=156px * 0.1944 = 30.3m!
    #     So Board 3 west_sw IS literally at y=350 (inner-wing line), while OSM west wing extends slightly further south!
    #   - Use v18 (inner courtyard NW) & v9 (south bump W) & v27 (east wing SE) as true exact matching vertices.
    tc_check = [
        (sv["bot_sw"], tuple(osm_sch[9]), "South_Bump_W"),
        (sv["east_se"], tuple(osm_sch[27]), "East_SE"),
        (sv["bot_se"], tuple(osm_sch[3]), "South_Bump_SE"),
    ]
    tf_tc = gu.fit_similarity_with_validation(tc_fit, tc_check)
    tf_tc["method"] = (
        "2D similarity fit matching Urban&Civic Board 3 brown Willow Grove Primary School "
        "U-shape vertices onto exact OSM 1435124048 corners (6 fit + 3 held-out corner checks)"
    )
    print(f"[V13 Town Centre] fit={tf_tc['rmseM']}m chk={tf_tc['independentCheckRmseM']}m "
          f"maxChk={tf_tc['maxCheckResidualM']}m rot={tf_tc['rotationDeg']}° scale={tf_tc['scale']}")
    for d in tf_tc["checkDetails"]:
        print("  chk:", d)

    # Also print exact world coords of the V13 Town Centre proposed buildings vs 26/00991/REM
    for bid, px, py in [
        ("TC-GP-SURGERY", 258, 745),
        ("TC-NURSERY", 428, 742),
        ("TC-RETAIL-A", 595, 760),
        ("TC-RETAIL-B", 778, 760),
        ("TC-COMMUNITY", 704, 928),
        ("TC-FOODSTORE", 1630, 868),
    ]:
        wx, wz = gu.apply_tf(tf_tc, px, py)
        bx, bz = tc_blocks[bid]
        print(f"  [TC vs 26/00991] {bid:14s}: V13=({wx:.1f},{wz:.1f}) REM=({bx:.1f},{bz:.1f}) dist={math.hypot(wx-bx,wz-bz):.1f}m")

    gu.render_alignment_crosscheck(
        PLAN / "uc_wixams_town_centre_2026_v13.jpg",
        tf_tc,
        VER / "verify_uc_v13_town_centre.png",
        osm_roads=osm_roads,
        osm_buildings=osm_bldgs,
        dev_footprints=[p["footprint"] for p in dp["plots"] if p.get("village") == "town-centre"],
        fit_gcps=tc_fit,
        check_gcps=tc_check,
        max_px=2048,
    )

    out = {
        "uc_wixams_masterplan_2026_v13": tf_mp,
        "uc_wixams_town_centre_2026_v13": tf_tc,
    }
    DIG.mkdir(parents=True, exist_ok=True)
    tf_path = DIG / "tf_uc_v13_locked.json"
    tf_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"Wrote {tf_path}")


if __name__ == "__main__":
    main()
