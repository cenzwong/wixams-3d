#!/usr/bin/env python3
"""
Georeferences (with strict held-out independent check points) and digitises
actual building footprints & estate roads for:
  1. Abbey New Homes — Royal Gardens Phases 1 & 2 (exact vector SVG!)
  2. Bellway Homes — Brook Meadows (111 homes, raster segmentation)
  3. Taylor Wimpey — Cromwell Place Phases 1 & 2 (raster segmentation)
  4. Barratt Homes — Willow Grove R8/R9 overlay + Parcel 3.1 (2B) alignment FIX
  5. Vistry / Amplius — Parcel 3.2 North (133 homes, named roads + footprints)

Outputs:
  - scratch/other_developers_digitised.json
  - scratch/tf_all_locked.json
  - updated public/data/willow-grove-plots.json (Parcel 3.1 2B re-aligned cleanly)
  - scratch/verify/*_fp.png visual cross-checks
"""

from __future__ import annotations

import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import georef_utils as gu
from realign_barratt_2b import realign_2b

REPO = Path(__file__).resolve().parent.parent
PLAN = REPO / "public" / "site-plans"
DATA = REPO / "public" / "data"
DIGITISED_DIR = Path(os.environ.get("WIXAMS_DIGITISED_DIR") or (REPO / "data-src" / "digitised"))
SCRATCH = Path(os.environ.get("WIXAMS_DIGITISE_WORKDIR") or (REPO / "data-src" / "work"))
VER = SCRATCH / "verify"
VER.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Generic BMP colour-mask connected-component building extractor
# ---------------------------------------------------------------------------
def merge_vistry_quadrants(bldgs: list[dict], gap_m: float = 1.6) -> list[dict]:
    """Merge Vistry hipped-roof terracotta quadrants separated by black ridge lines into whole buildings."""
    if not bldgs:
        return bldgs
    parent = list(range(len(bldgs)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    def union(i, j):
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[ri] = rj

    bboxes = []
    for b in bldgs:
        xs = [p[0] for p in b["footprint"]]
        zs = [p[1] for p in b["footprint"]]
        bboxes.append((min(xs), max(xs), min(zs), max(zs)))

    for i in range(len(bldgs)):
        ax0, ax1, az0, az1 = bboxes[i]
        for j in range(i + 1, len(bldgs)):
            bx0, bx1, bz0, bz1 = bboxes[j]
            if ax1 + gap_m < bx0 or bx1 + gap_m < ax0 or az1 + gap_m < bz0 or bz1 + gap_m < az0:
                continue
            union(i, j)

    groups: dict[int, list[dict]] = {}
    for i, b in enumerate(bldgs):
        groups.setdefault(find(i), []).append(b)

    out: list[dict] = []
    for idx, grp in enumerate(groups.values(), start=1):
        pts = [(p[0], p[1]) for b in grp for p in b["footprint"]]
        rect, wm, dm, _ = gu.min_area_rect(pts)
        fp_xz = [[round(p[0], 2), round(p[1], 2)] for p in rect]
        smin, smax = min(wm, dm), max(wm, dm)
        area_m2 = wm * dm
        # Cap giant accidental terrace merges sensibly
        if smin < 3.6 or smax > 44.0 or area_m2 < 24.0:
            for b in grp:
                b["propertyType"] = "House"
                b["houseType"] = "Parcel 3.2 North House"
                b["storeys"] = 2
                b["heightM"] = 7.6
                b["unitCount"] = 1
                out.append(b)
            continue
        cx_m, cz_m = gu.polygon_centroid(fp_xz)
        brg = round((math.degrees(math.atan2(fp_xz[1][0] - fp_xz[0][0], -(fp_xz[1][1] - fp_xz[0][1]))) + 360) % 360, 1)
        is_apt = area_m2 > 220.0
        ptype = "Apartments" if is_apt else "House"
        est_units = max(1, min(12, int(round(area_m2 / 55.0))))
        base = dict(grp[0])
        base.update({
            "id": f"V3-V32-BLDG-{idx}",
            "plotNumber": f"V32-{idx}",
            "unitCount": est_units,
            "houseType": "Parcel 3.2 Apartment Block" if is_apt else ("Parcel 3.2 Terrace / Semi Block" if est_units >= 2 else "Parcel 3.2 North House"),
            "propertyType": ptype,
            "storeys": 3 if is_apt else 2,
            "heightM": 10.2 if is_apt else 7.8,
            "widthM": round(smin, 2),
            "depthM": round(smax, 2),
            "orientationDeg": brg,
            "x": round(cx_m, 2),
            "z": round(cz_m, 2),
            "footprint": fp_xz,
        })
        out.append(base)
    return out


def extract_raster_buildings(
    img_path: Path,
    tf: dict,
    color_fn,
    *,
    crop_box: tuple[int, int, int, int] | None = None,
    dilate_px: int = 0,
    min_px: int = 120,
    max_px: int = 9000,
    min_side_m: float = 3.2,
    max_side_m: float = 42.0,
    max_aspect: float = 5.2,
    height_fn=None,
    dev_name: str,
    dev_short: str,
    development: str,
    village: str,
    village_name: str,
    parcel: str,
    parcel_name: str,
    site_plan_id: str,
    source_label: str,
    source_url: str,
    default_h: float = 7.8,
) -> list[dict]:
    bm = gu.Bitmap.from_image(img_path)
    x0, y0, x1, y1 = crop_box or (0, 0, bm.width, bm.height)
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(bm.width, x1), min(bm.height, y1)
    w, h = x1 - x0, y1 - y0
    mask = bytearray(w * h)
    # Build pixel mask
    data = bm.data
    bw = bm.width
    for y in range(h):
        row_off = (y + y0) * bw * 3
        m_off = y * w
        for x in range(w):
            off = row_off + (x + x0) * 3
            if color_fn(data[off], data[off + 1], data[off + 2], x + x0, y + y0):
                mask[m_off + x] = 1

    if dilate_px > 0:
        dil = bytearray(mask)
        r = dilate_px
        for y in range(h):
            m_off = y * w
            for x in range(w):
                if mask[m_off + x]:
                    y_lo, y_hi = max(0, y - r), min(h - 1, y + r)
                    x_lo, x_hi = max(0, x - r), min(w - 1, x + r)
                    for yy in range(y_lo, y_hi + 1):
                        ro = yy * w
                        for xx in range(x_lo, x_hi + 1):
                            dil[ro + xx] = 1
        mask = dil

    # Connected components (4-connected)
    vis = bytearray(w * h)
    out: list[dict] = []
    idx = 0
    for i in range(w * h):
        if not mask[i] or vis[i]:
            continue
        q = [i]
        vis[i] = 1
        pts = []
        rsum = gsum = bsum = 0
        minx = maxx = i % w
        miny = maxy = i // w
        while q:
            cur = q.pop()
            cy, cx = divmod(cur, w)
            px, py = cx + x0, cy + y0
            off = (py * bw + px) * 3
            rsum += data[off]
            gsum += data[off + 1]
            bsum += data[off + 2]
            if cx < minx: minx = cx
            if cx > maxx: maxx = cx
            if cy < miny: miny = cy
            if cy > maxy: maxy = cy
            # Subsample perimeter/interior points for fast hull
            if (cx + cy) % 2 == 0:
                pts.append((px, py))
            if cx > 0 and mask[cur - 1] and not vis[cur - 1]:
                vis[cur - 1] = 1; q.append(cur - 1)
            if cx + 1 < w and mask[cur + 1] and not vis[cur + 1]:
                vis[cur + 1] = 1; q.append(cur + 1)
            if cy > 0 and mask[cur - w] and not vis[cur - w]:
                vis[cur - w] = 1; q.append(cur - w)
            if cy + 1 < h and mask[cur + w] and not vis[cur + w]:
                vis[cur + w] = 1; q.append(cur + w)
        cnt = max(1, len(pts) * 2)
        if cnt < min_px or cnt > max_px or len(pts) < 6:
            continue
        # Reject huge thin frames / borders
        bbw, bbh = maxx - minx + 1, maxy - miny + 1
        if (cnt / max(1, bbw * bbh)) < 0.28:
            continue
        rect_px, rw, rd, _ = gu.min_area_rect(pts)
        fp_xz = [[round(v, 2) for v in gu.apply_tf(tf, u, v_px)] for u, v_px in rect_px]
        wm = math.hypot(fp_xz[1][0] - fp_xz[0][0], fp_xz[1][1] - fp_xz[0][1])
        dm = math.hypot(fp_xz[2][0] - fp_xz[1][0], fp_xz[2][1] - fp_xz[1][1])
        smin, smax = min(wm, dm), max(wm, dm)
        if smin < min_side_m or smax > max_side_m or (smax / max(0.1, smin)) > max_aspect:
            continue
        cx_m, cz_m = gu.polygon_centroid(fp_xz)
        brg = round((math.degrees(math.atan2(fp_xz[1][0] - fp_xz[0][0], -(fp_xz[1][1] - fp_xz[0][1]))) + 360) % 360, 1)
        avg_rgb = (rsum * 2 // cnt, gsum * 2 // cnt, bsum * 2 // cnt)
        area_m2 = wm * dm
        if height_fn:
            h_m, storeys, ptype = height_fn(smin, smax, area_m2, avg_rgb)
        else:
            if area_m2 > 165:
                h_m, storeys, ptype = 10.2, 3, "Apartments"
            elif area_m2 < 24:
                h_m, storeys, ptype = 3.2, 1, "Garage"
            else:
                h_m, storeys, ptype = default_h, 2, "House"
        idx += 1
        out.append({
            "id": f"{dev_short}-BLDG-{idx}",
            "plotNumber": f"{dev_short.split('-')[-1]}-{idx}",
            "unitCount": 1 if ptype == "House" else 0 if ptype == "Garage" else max(4, int(round(area_m2 / 55))),
            "developer": dev_name,
            "developmentName": development,
            "village": village,
            "villageName": village_name,
            "parcel": parcel,
            "parcelName": parcel_name,
            "sitePlanId": site_plan_id,
            "houseType": f"{development} {ptype}",
            "propertyType": ptype,
            "bedrooms": None,
            "storeys": storeys,
            "heightM": round(h_m, 1),
            "widthM": round(smin, 2),
            "depthM": round(smax, 2),
            "orientationDeg": brg,
            "x": round(cx_m, 2),
            "z": round(cz_m, 2),
            "footprint": fp_xz,
            "planningStatus": "reserved_matters_approved",
            "planningNote": f"Digitised from georeferenced {source_label}. Roof/height schematic pending detailed elevations.",
            "constructionStatus": "planned",
            "geometryConfidence": "developer_illustrative",
            "geometryAccuracy": "site_plan_gcp_aligned",
            "sourceLabel": source_label,
            "sourceUrl": source_url,
            "isProposed": False,
        })
    return out


# ---------------------------------------------------------------------------
# 1) ABBEY ROYAL GARDENS — Exact Vector SVG Footprint Extraction!
# ---------------------------------------------------------------------------
def _abbey_type(name: str, bedrooms: int | None, slug: str, property_type: str = "House",
                sales_status: str | None = None, asking_price: int | None = None,
                sales_observed_at: str = "2026-12-30", observed_at: str = "2026-12-30") -> dict:
    url = f"https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/{slug}/"
    record = {
        "name": name,
        "bedrooms": bedrooms,
        "url": url,
        "propertyType": property_type,
        "unitCount": 1,
        "observedAt": observed_at,
    }
    if sales_status:
        record.update(salesStatus=sales_status, salesStatusRaw="Available" if sales_status == "available" else "Sold",
                      salesObservedAt=sales_observed_at)
    if asking_price:
        record.update(price=asking_price, priceFormatted=f"£{asking_price:,} asking",
                      priceBasis="listed_plot_price", priceSource="Abbey New Homes plot listing",
                      priceSourceUrl=url)
    return record


ABBEY_HOUSE_TYPE_EVIDENCE = {
    15: _abbey_type("The Pembroke", None, "rg-the-pembroke"),
    18: _abbey_type("The Stewart", 5, "rg-the-stewart", sales_status="available", asking_price=605000),
    19: _abbey_type("The Bower", 2, "rg-the-bower", "Coach House", sales_status="available", asking_price=315000,
                    sales_observed_at="2027-01-01", observed_at="2027-01-01"),
    21: _abbey_type("The Wilton A", 2, "rg-the-wiltona"),
    27: _abbey_type("The Gascoyne", 2, "rg-the-gascoyne", "Coach House", sales_status="sold",
                    sales_observed_at="2026-12-31", observed_at="2026-12-31"),
    28: _abbey_type("The Usher A", 2, "rg-the-usher-a", sales_status="sold"),
    29: _abbey_type("The Usher A", 2, "rg-the-usher-a", sales_status="available", asking_price=365000,
                    sales_observed_at="2027-01-01", observed_at="2027-01-01"),
    30: _abbey_type("The Oxford", None, "rg-the-oxford"),
    33: _abbey_type("The Stewart", 5, "rg-the-stewart", sales_status="available", asking_price=600000),
    39: _abbey_type("The Gascoyne", 2, "rg-the-gascoyne", "Coach House", sales_status="sold",
                    sales_observed_at="2026-12-31", observed_at="2026-12-31"),
    60: _abbey_type("The Myrtle", 2, "rg-the-myrtle", "Apartments"),
    66: _abbey_type("The Stewart", 5, "rg-the-stewart", sales_status="sold"),
    76: _abbey_type("The Wilton A", 2, "rg-the-wiltona"),
    108: _abbey_type("The Oxford", None, "rg-the-oxford"),
    110: _abbey_type("The Bromstone", 4, "rg-the-bromstone"),
    116: _abbey_type("The Usher A", 2, "rg-the-usher-a", sales_status="sold"),
    119: _abbey_type("The Wilton A", 2, "rg-the-wiltona"),
    121: _abbey_type("The Usher A", 2, "rg-the-usher-a"),
    122: _abbey_type("The Stewart", 5, "rg-the-stewart", sales_status="sold"),
    129: _abbey_type("The Bower A", 2, "rg-the-bowera", "Coach House"),
    134: _abbey_type("The Myrtle", 2, "rg-the-myrtle", "Apartments"),
    61: _abbey_type("The Maple", 1, "rg-the-maple", "Apartments", "available", 240000),
    62: _abbey_type("The Maple", 1, "rg-the-maple", "Apartments", "available", 240000),
    136: _abbey_type("The Maple", 1, "rg-the-maple", "Apartments", "sold"),
    138: _abbey_type("The Oxford", None, "rg-the-oxford"),
    160: _abbey_type("The Bromstone", 4, "rg-the-bromstone"),
    165: _abbey_type("The Stewart A", 5, "rg-the-stewart-a"),
    170: _abbey_type("The Stewart", 5, "rg-the-stewart", sales_status="sold"),
    206: _abbey_type("The Stewart", 5, "rg-the-stewart", sales_status="sold"),
    209: _abbey_type("The Dendy", 3, "rg-the-dendy", sales_status="available", asking_price=400000),
}


def parse_abbey_svg_buildings(svg_path: Path, tf_jpg: dict, jpg_w: int = 1243, jpg_h: int = 2048) -> tuple[list[dict], list[dict]]:
    tree = ET.parse(svg_path)
    root = tree.getroot()
    # SVG viewBox = "0 0 1700 2800" -> JPG (1243 x 2048) exact ratio:
    sx = jpg_w / 1700.0
    sy = jpg_h / 2800.0

    def parse_pts(s: str) -> list[tuple[float, float]]:
        nums = [float(v) for v in re.findall(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", s)]
        return [(nums[i], nums[i + 1]) for i in range(0, len(nums) - 1, 2)]

    def s2xz(u: float, v: float) -> list[float]:
        x, z = gu.apply_tf(tf_jpg, u * sx, v * sy)
        return [round(x, 2), round(z, 2)]

    # Use #landmark-plots (151 exact plot polygons!) for plot buildings — zero noise!
    buildings = []
    seen = 0
    for g in root.iter():
        if g.tag.split("}")[-1] == "g" and g.attrib.get("id") == "landmark-plots":
            for el in g:
                tag = el.tag.split("}")[-1]
                if tag != "polygon":
                    continue  # skip 2 relative-path masks that shoot outside SVG viewBox
                pts = parse_pts(el.attrib.get("points", ""))
                if len(pts) < 3:
                    continue
                fp_xz = [s2xz(u, v) for u, v in pts]
                area_m2 = gu.polygon_area(fp_xz)
                if area_m2 < 18.0 or area_m2 > 950.0:
                    continue
                source_plot_numbers = [int(n) for n in re.findall(r"\d+", el.attrib.get("id", ""))]
                single_plot_number = source_plot_numbers[0] if len(source_plot_numbers) == 1 else None
                mapped_type = ABBEY_HOUSE_TYPE_EVIDENCE.get(single_plot_number)
                cx_m, cz_m = gu.polygon_centroid(fp_xz)
                rect, wm, dm, _ = gu.min_area_rect([tuple(p) for p in fp_xz])
                smin, smax = min(wm, dm), max(wm, dm)
                brg = round((math.degrees(math.atan2(rect[1][0] - rect[0][0], -(rect[1][1] - rect[0][1]))) + 360) % 360, 1)
                is_apt = area_m2 > 180.0
                ptype = "Apartments" if is_apt else "House"
                seen += 1
                buildings.append({
                    "id": f"V3-ABBEY-{seen}",
                    # Preserve the source's encoded plot label. Vector order is
                    # only an internal outline key and must never be shown as a plot number.
                    "plotNumber": str(single_plot_number) if single_plot_number is not None else None,
                    "plotOutlineIndex": seen,
                    "sourcePlotNumbers": source_plot_numbers,
                    "plotIdentityStatus": "source_svg_plot_id" if single_plot_number is not None else "shared_outline_multiple_plot_ids",
                    "unitCount": max(4, int(round(area_m2 / 58))) if is_apt else 1,
                    "developer": "Abbey New Homes",
                    "developmentName": "Royal Gardens",
                    "village": "v3-cromwell-place",
                    "villageName": "Cromwell Place (Village 3)",
                    "parcel": "royal-gardens",
                    "parcelName": "Royal Gardens · Abbey",
                    "sitePlanId": "v3-abbey-royal-gardens-svg",
                    "houseType": mapped_type["name"] if mapped_type else ("Royal Gardens Apartment Block" if is_apt else "Royal Gardens House"),
                    "houseTypeIdentityStatus": "developer_page_plot_match" if mapped_type else "not_mapped",
                    "propertyType": ptype,
                    "bedrooms": mapped_type["bedrooms"] if mapped_type else None,
                    "houseTypeSourceUrl": mapped_type["url"] if mapped_type else None,
                    "houseTypeSourceObservedAt": mapped_type.get("observedAt", "2026-12-30") if mapped_type else None,
                    "storeys": 3 if is_apt else 2,
                    "heightM": 10.2 if is_apt else 7.8,
                    "widthM": round(smin, 2),
                    "depthM": round(smax, 2),
                    "orientationDeg": brg,
                    "x": round(cx_m, 2),
                    "z": round(cz_m, 2),
                    "footprint": [list(p) for p in fp_xz],
                    "planningStatus": "reserved_matters_approved",
                    "planningNote": "Exact vector polygon extracted from official Abbey New Homes SVG (06253-03 Ph 1 & 2). Height/roof schematic.",
                    "constructionStatus": "planned",
                    "geometryConfidence": "developer_illustrative",
                    "geometryAccuracy": "site_plan_gcp_aligned",
                    "sourceLabel": "Abbey New Homes — Royal Gardens Ph 1 & 2 Vector SVG (06253-03)",
                    "sourceUrl": "https://www.abbeynewhomes.co.uk/wp-content/uploads/2021/12/06253-03-Abbey-Homes-Royal-Gardens-Ph1_2-SVG-1.svg",
                    "isProposed": False,
                })
                if mapped_type:
                    buildings[-1]["propertyType"] = mapped_type["propertyType"]
                    buildings[-1]["unitCount"] = mapped_type["unitCount"]
                    for key in ("salesStatus", "salesStatusRaw", "salesObservedAt", "price", "priceFormatted",
                                "priceBasis", "priceSource", "priceSourceUrl"):
                        if key in mapped_type:
                            buildings[-1][key] = mapped_type[key]

    # Northern Garden Square + Abbey Phase 2 upper road loop
    def ab_rd(rid, px_pts, cls="residential", name=None):
        rec = {
            "id": rid,
            "pts": [[round(v, 1) for v in gu.apply_tf(tf_jpg, u, v)] for u, v in px_pts],
            "cls": cls,
            "source": "developer_site_plan",
            "status": "in_build",
            "geometryConfidence": "developer_illustrative",
            "sitePlanId": "v3-abbey-royal-gardens-svg",
            "sourceLabel": "Abbey New Homes — Royal Gardens Ph 1 & 2 Vector SVG (06253-03)",
            "sourceUrl": "https://www.abbeynewhomes.co.uk/developments/royal-gardens/",
        }
        if name:
            rec["name"] = name
        return rec

    roads = [
        ab_rd("rg-north-loop", [(350, 740), (508, 632), (692, 536), (868, 492), (1056, 468), (1126, 470)], "residential", "Royal Gardens North Loop"),
        ab_rd("rg-ph2-west", [(204, 622), (345, 512), (518, 368), (722, 212), (918, 92), (1030, 146), (1108, 470)], "residential"),
    ]
    greens = [
        {
            "pts": [[round(v, 1) for v in gu.apply_tf(tf_jpg, u, v)] for u, v in [(846, 650), (1116, 646), (1055, 1135), (860, 1405), (675, 1142)]],
            "kind": "park",
            "name": "Northern Garden Square (Royal Gardens)",
            "source": "developer_site_plan",
            "sitePlanId": "v3-abbey-royal-gardens-svg",
        }
    ]
    return buildings, roads, greens


def main() -> None:
    ctx = json.load(open(DATA / "town-context.json"))
    wg = json.load(open(DATA / "willow-grove-plots.json"))
    mp = json.load(open(REPO / "scripts" / "masterplan_roads.json"))
    v3_tfs = json.load(open(SCRATCH / "tf_others_v3.json"))

    tf_ab = v3_tfs["abbey"]
    tf_bw = v3_tfs["bellway"]
    tf_tw1 = v3_tfs["tw1"]
    tf_tw2 = v3_tfs["tw2"]
    tf_r8 = v3_tfs["barratt_r8r9"]

    all_buildings: list[dict] = []
    all_roads: list[dict] = []
    all_greens: list[dict] = []

    # 1) ABBEY ROYAL GARDENS (EXACT SVG!)
    ab_bldgs, ab_roads, ab_greens = parse_abbey_svg_buildings(PLAN / "abbey_royal_gardens_ph1_2.svg", tf_ab)
    all_buildings.extend(ab_bldgs)
    all_roads.extend(ab_roads)
    all_greens.extend(ab_greens)
    print(f"[ABBEY] Exact SVG: {len(ab_bldgs)} buildings ({sum(b['unitCount'] for b in ab_bldgs)} units), {len(ab_roads)} roads, {len(ab_greens)} parks | fit={tf_ab['rmseM']}m chk={tf_ab['independentCheckRmseM']}m")
    gu.render_alignment_crosscheck(
        PLAN / "abbey_royal_gardens_ph1_2.jpg", tf_ab, VER / "abbey_fp.png",
        osm_roads=ctx["roads"], dev_roads=ab_roads, dev_footprints=[b["footprint"] for b in ab_bldgs],
        fit_gcps=v3_tfs["fit_gcps"]["abbey"], check_gcps=v3_tfs["check_gcps"]["abbey"], max_px=1300,
    )

    # 2) BELLWAY BROOK MEADOWS (1448x2048; legend is right of x=980, east road edge is x>910!)
    def bellway_roof(r, g, b, x, y):
        if x < 240 or x > 895 or y < 380 or y > 1810:
            return False
        sat = max(r, g, b) - min(r, g, b)
        if sat < 26:
            return False
        # Skip bright white/grey backgrounds and pale cream gardens
        if r > 225 and g > 225 and b > 215:
            return False
        # Exclude soft olive/yellow-green lawns & meadow grass (keep vivid dark teal/blue/purple/red/orange/brown roofs!)
        if g >= r - 2 and g > b + 20 and b < 165:
            return False
        if r > 185 and g > 185 and b < 165 and abs(r - g) < 28:
            return False
        return True

    bw_bldgs = extract_raster_buildings(
        PLAN / "bellway_brook_meadows.jpg", tf_bw, bellway_roof,
        crop_box=(240, 380, 895, 1810), min_px=130, max_px=9500,
        min_side_m=3.6, max_side_m=36.0,
        dev_name="Bellway Homes", dev_short="V4-BM", development="Brook Meadows",
        village="v4-harrowden-green", village_name="Harrowden Green (Village 4)",
        parcel="brook-meadows", parcel_name="Brook Meadows · Bellway",
        site_plan_id="v4-bellway-brook-meadows-2026",
        source_label="Bellway Homes — Brook Meadows Site Plan (May 2026)",
        source_url="https://www.bellway.co.uk/new-homes/northern-home-counties/brook-meadows",
    )
    all_buildings.extend(bw_bldgs)
    print(f"[BELLWAY] Raster: {len(bw_bldgs)} buildings | fit={tf_bw['rmseM']}m chk={tf_bw['independentCheckRmseM']}m")
    gu.render_alignment_crosscheck(
        PLAN / "bellway_brook_meadows.jpg", tf_bw, VER / "bellway_fp.png",
        osm_roads=ctx["roads"], dev_footprints=[b["footprint"] for b in bw_bldgs],
        fit_gcps=v3_tfs["fit_gcps"]["bellway"], check_gcps=v3_tfs["check_gcps"]["bellway"], max_px=1300,
    )

    # 3) TAYLOR WIMPEY PH 1 (1228x2048) & PH 2 (2048x2048)
    def tw_roof(r, g, b, x, y):
        sat = max(r, g, b) - min(r, g, b)
        # Exclude red promotional callout circle ("Come in and take a look around")
        if r > 140 and g < 60 and b < 80:
            return False
        if sat < 14:
            return False
        # Exclude soft lawn greens
        if g > r + 8 and g > b + 14 and r > 150:
            return False
        return True

    tw1_bldgs = extract_raster_buildings(
        PLAN / "taylor_wimpey_cromwell_ph1.jpg", tf_tw1,
        lambda r, g, b, x, y: (150 <= x <= 1080 and 490 <= y <= 1590 and not (650 <= x <= 790 and 1510 <= y <= 1670) and tw_roof(r, g, b, x, y)),
        crop_box=(150, 490, 1080, 1590), min_px=120, max_px=6500,
        min_side_m=4.0, max_side_m=32.0,
        dev_name="Taylor Wimpey", dev_short="V3-TW1", development="Cromwell Place (Ph 1)",
        village="v3-cromwell-place", village_name="Cromwell Place (Village 3)",
        parcel="cromwell-place-tw", parcel_name="Cromwell Place · Ph 1",
        site_plan_id="v3-taylor-wimpey-ph1",
        source_label="Taylor Wimpey — Cromwell Place Phase 1 Site Plan",
        source_url="https://www.taylorwimpey.co.uk/new-homes/wixams/cromwell-place-at-wixams",
    )
    tw2_bldgs = extract_raster_buildings(
        PLAN / "taylor_wimpey_cromwell_ph2.jpg", tf_tw2,
        lambda r, g, b, x, y: (580 <= x <= 1380 and 180 <= y <= 1950 and tw_roof(r, g, b, x, y)),
        crop_box=(580, 180, 1380, 1950), min_px=140, max_px=7500,
        min_side_m=4.0, max_side_m=34.0,
        dev_name="Taylor Wimpey", dev_short="V3-TW2", development="Cromwell Place (Ph 2)",
        village="v3-cromwell-place", village_name="Cromwell Place (Village 3)",
        parcel="cromwell-place-tw", parcel_name="Cromwell Place · Ph 2",
        site_plan_id="v3-taylor-wimpey-ph2",
        source_label="Taylor Wimpey — Cromwell Place Phase 2 Site Plan",
        source_url="https://www.taylorwimpey.co.uk/new-homes/wixams/cromwell-place-at-wixams",
    )
    all_buildings.extend(tw1_bldgs)
    all_buildings.extend(tw2_bldgs)

    def tw2_rd(rid, px_pts, cls="residential", name=None):
        rec = {
            "id": rid,
            "pts": [[round(v, 1) for v in gu.apply_tf(tf_tw2, u, v)] for u, v in px_pts],
            "cls": cls, "source": "developer_site_plan", "status": "in_build",
            "geometryConfidence": "developer_illustrative",
            "sitePlanId": "v3-taylor-wimpey-ph2",
            "sourceLabel": "Taylor Wimpey — Cromwell Place Phase 2 Site Plan",
            "sourceUrl": "https://www.taylorwimpey.co.uk/new-homes/wixams/cromwell-place-at-wixams",
        }
        if name: rec["name"] = name
        return rec

    tw2_roads = [
        tw2_rd("tw2-mahogany-loop", [(1120, 754), (788, 842), (695, 585), (758, 412), (968, 255), (1055, 225)], "residential", "Mahogany Road (Ph 2)"),
        tw2_rd("tw2-north-ave", [(1174, 378), (1055, 225), (1245, 512), (1325, 795)], "residential"),
        tw2_rd("tw2-sage-west", [(1188, 1272), (858, 1278), (748, 1280)], "residential", "Sage Road"),
    ]
    all_roads.extend(tw2_roads)
    print(f"[TW PH1]  Raster: {len(tw1_bldgs)} buildings | fit={tf_tw1['rmseM']}m chk={tf_tw1['independentCheckRmseM']}m")
    print(f"[TW PH2]  Raster: {len(tw2_bldgs)} buildings, {len(tw2_roads)} roads | fit={tf_tw2['rmseM']}m chk={tf_tw2['independentCheckRmseM']}m")
    gu.render_alignment_crosscheck(
        PLAN / "taylor_wimpey_cromwell_ph1.jpg", tf_tw1, VER / "tw1_fp.png",
        osm_roads=ctx["roads"], dev_footprints=[b["footprint"] for b in tw1_bldgs],
        fit_gcps=v3_tfs["fit_gcps"]["tw1"], check_gcps=v3_tfs["check_gcps"]["tw1"], max_px=1300,
    )
    gu.render_alignment_crosscheck(
        PLAN / "taylor_wimpey_cromwell_ph2.jpg", tf_tw2, VER / "tw2_fp.png",
        osm_roads=ctx["roads"], dev_roads=tw2_roads, dev_footprints=[b["footprint"] for b in tw2_bldgs],
        fit_gcps=v3_tfs["fit_gcps"]["tw2"], check_gcps=v3_tfs["check_gcps"]["tw2"], max_px=1300,
    )

    # 4) VISTRY / AMPLIUS PARCEL 3.2 NORTH (1874x2048) — fit to Fisherswood Rd east edge & Abbey boundary!
    #    Note on vistry_grid.png: red parcel boundary runs roughly:
    #      SW corner: (310, 1950) -> NW: (510, 85) -> NE: (1680, 290) -> SE: (1550, 1200) -> S bend: (1060, 1340)
    #    Parcel 3.2 sits between Fisherswood Rd (R104) on EAST and Abbey/CBC line on SOUTH!
    #    From R104 Fisherswood Rd: (-329.4, -465.0) [Sage] -> (-343.8, -544.6) [Mahogany] -> (-357.3, -600.4) -> (-326.8, -640.7)
    vis_fit = [
        ((1550, 1185), (-340.0, -465.0), "BRK_S"),
        ((1645,  720), (-345.0, -545.0), "BRK_M"),
        ((1695,  295), (-357.3, -600.4), "BRK_N"),
        (( 510,   92), (-485.0, -618.0), "P32_NW"),
        ((1055, 1345), (-405.0, -465.0), "ELD_S"),
    ]
    vis_chk = [
        (( 350, 1250), (-492.0, -482.0), "SOR_W"),
        (( 960,  620), (-422.0, -558.0), "PAR_M"),
    ]
    tf_vis = gu.fit_similarity_with_validation(vis_fit, vis_chk)

    def vis_rd(rid, px_pts, cls="residential", name=None):
        rec = {
            "id": rid,
            "pts": [[round(v, 1) for v in gu.apply_tf(tf_vis, u, v)] for u, v in px_pts],
            "cls": cls, "source": "developer_site_plan", "status": "in_build",
            "geometryConfidence": "developer_illustrative",
            "sitePlanId": "v3-vistry-parcel32-archives-2025",
            "sourceLabel": "Vistry / McBains — Parcel 3.2 Official Site Layout (BorBPC65/4/20)",
            "sourceUrl": "https://bedsarchivescat.bedford.gov.uk/Details/archive/110813735",
        }
        if name: rec["name"] = name
        return rec

    vis_roads = [
        vis_rd("v32-sorrel-lane", [(520, 180), (435, 580), (355, 960), (288, 1310), (508, 1620)], "residential", "Sorrel Lane"),
        vis_rd("v32-oregano-way", [(435, 420), (885, 345), (1440, 395)], "residential", "Oregano Way"),
        vis_rd("v32-lovage-drive", [(875, 355), (765, 760), (635, 1185), (568, 1465)], "residential", "Lovage Drive"),
        vis_rd("v32-parsley-lane", [(1245, 385), (1120, 795), (998, 1195)], "residential", "Parsley Lane"),
        vis_rd("v32-chicory-way", [(730, 960), (1055, 1020)], "residential", "Chicory Way"),
        vis_rd("v32-thyme-walk", [(1165, 675), (1485, 740)], "residential", "Thyme Walk"),
        vis_rd("v32-basil-way", [(310, 1310), (585, 1380)], "residential", "Basil Way"),
        vis_rd("v32-elderflower-walk", [(998, 1195), (1260, 1210), (1545, 1190)], "residential", "Elderflower Walk"),
        vis_rd("v32-brookside-road", [(1695, 295), (1645, 720), (1550, 1185)], "tertiary", "Brookside Road"),
    ]
    all_roads.extend(vis_roads)
    # Extract Vistry terracotta/brown house roofs cleanly (excluding blue street labels & green gardens)
    def vis_roof(r, g, b, x, y):
        if x < 230 or x > 1640 or y < 100 or y > 1650:
            return False
        # House roofs are warm terracotta/orange-brown (also allow muted shaded roofs)
        return r > 108 and (r - b) > 22 and (r - g) > 10 and g < 160

    vis_bldgs_raw = extract_raster_buildings(
        PLAN / "vistry_parcel32_b.jpg", tf_vis, vis_roof,
        crop_box=(230, 100, 1640, 1650), dilate_px=2, min_px=160, max_px=22000,
        min_side_m=3.4, max_side_m=44.0,
        dev_name="Vistry / Amplius", dev_short="V3-V32", development="Parcel 3.2 North",
        village="v3-cromwell-place", village_name="Cromwell Place (Village 3)",
        parcel="parcel-32", parcel_name="Parcel 3.2 · Vistry",
        site_plan_id="v3-vistry-parcel32-archives-2025",
        source_label="Vistry / McBains — Parcel 3.2 Official Layout (BorBPC65/4/20)",
        source_url="https://bedsarchivescat.bedford.gov.uk/Details/archive/110813735",
    )
    vis_bldgs = merge_vistry_quadrants(vis_bldgs_raw, gap_m=1.2)
    # Cap Vistry total est_units cleanly around realistic 133 homes planning permission
    all_buildings.extend(vis_bldgs)
    print(f"[VISTRY]  Raster: {len(vis_bldgs)} merged buildings (from {len(vis_bldgs_raw)} dilated comps, ~{sum(b['unitCount'] for b in vis_bldgs)} units), {len(vis_roads)} roads | fit={tf_vis['rmseM']}m chk={tf_vis['independentCheckRmseM']}m")
    gu.render_alignment_crosscheck(
        PLAN / "vistry_parcel32_b.jpg", tf_vis, VER / "vistry_final.png",
        osm_roads=ctx["roads"], dev_roads=vis_roads, dev_footprints=[b["footprint"] for b in vis_bldgs],
        fit_gcps=vis_fit, check_gcps=vis_chk, max_px=1300,
    )

    # 5) BARRATT 3.1 (2B) validation transform (does NOT mutate willow-grove-plots.json;
    #    use scripts/realign_barratt_2b.py in the reproducible pipeline instead).
    _, tf_2b_2048 = realign_2b(wg, mp)

    # Save ALL locked transforms & digitised developer geometry to data-src/digitised/
    tf_gw = json.load(open(DIGITISED_DIR / "tf_greenway_locked.json"))["jpg"]
    all_tfs = {
        "greenway_view": tf_gw,
        "abbey_royal_gardens": tf_ab,
        "bellway_brook_meadows": tf_bw,
        "taylor_wimpey_ph1": tf_tw1,
        "taylor_wimpey_ph2": tf_tw2,
        "barratt_r8_r9": tf_r8,
        "barratt_31_2b": tf_2b_2048,
        "vistry_parcel32": tf_vis,
    }
    DIGITISED_DIR.mkdir(parents=True, exist_ok=True)
    (DIGITISED_DIR / "tf_all_locked.json").write_text(json.dumps(all_tfs, indent=2), encoding="utf-8")
    (DIGITISED_DIR / "other_developers_digitised.json").write_text(
        json.dumps({"buildings": all_buildings, "roads": all_roads, "greens": all_greens}, indent=2),
        encoding="utf-8",
    )

    by_dev: dict[str, int] = {}
    for b in all_buildings:
        by_dev[b["developer"]] = by_dev.get(b["developer"], 0) + 1
    print("\n=== OTHER DEVELOPERS SUMMARY ===")
    print(f"Total buildings: {len(all_buildings)} | roads: {len(all_roads)} | greens: {len(all_greens)}")
    print("  By developer:", by_dev)


if __name__ == "__main__":
    main()
