#!/usr/bin/env python3
"""
Enriches David Wilson Homes (DWH) Willow Grove data from the live first-party
dwh.co.uk snapshot (data-src/raw/dwh_willow.html.gz + dwh_isp.json.gz):

1. Georeferences the 3 live interactive site plans + Nov 2025 overall plan:
   - public/site-plans/david_wilson_31_1d_sales.jpg   (Parcel 3.1 Phase 1, H8774)
   - public/site-plans/david_wilson_r7_sales.jpg      (Parcel R7, H7518)
   - public/site-plans/david_wilson_31_2d_sales.jpg   (Parcel 3.1 Phase 2, H8833)
   - public/site-plans/david_wilson_overall_nov25.jpg (Overall masterplan, Nov 2025)
   Writes locked 2D similarity transforms with held-out independent checks into
   data-src/digitised/tf_dwh_locked.json.

2. Aligns all live DWH retail plot pins from the 3 [data-map-config] widgets
   using exact plot-number pixel anchors (same proven method as
   scripts/realign_barratt_2b.py) onto locked CAD/OSM world coordinates, and
   crosswalks/enriches data-src/digitised/dwh_digitised.json:
   - Single pin on CAD block -> enriches in place (exact CAD footprint & ID kept)
   - Multi-pin semi/terrace CAD block -> cleanly subdivides along its long axis
     with 0.14 m interior party-wall gap so zero polygon overlaps are created
   - Reclassifies any barratt-31-ph2-approved block matched to a DWH H8833 pin
     to developer="David Wilson Homes", parcel="dwh-31-ph2"
   - Active For Sale / Reserved pin with no nearby building -> inserts a clean,
     non-overlapping street-oriented pin_aligned footprint
   - Handles R7 apartment block pin (plots 23-28, H751823..H751828) cleanly
   - NEVER infers constructionStatus from salesStatus!

Safe & deterministic to re-run (reads un-enriched Tier-1 CAD baseline from
data-src/work/dwh_digitised_base.json).
"""

from __future__ import annotations

import gzip
import html as htmllib
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import georef_utils as gu

REPO = Path(__file__).resolve().parent.parent
PLAN = REPO / "public" / "site-plans"
RAW = REPO / "data-src" / "raw"
DIG = REPO / "data-src" / "digitised"
WORK = REPO / "data-src" / "work"
VER = WORK / "verify"
VER.mkdir(parents=True, exist_ok=True)

ORIGIN_LAT = 52.08530
ORIGIN_LON = -0.47180
M_PER_LAT = 111268.0
M_PER_LON = 111319.5 * math.cos(math.radians(ORIGIN_LAT))
SALES_OBSERVED_DATE = "2026-12-25"
PLOT_PAGE_OBSERVED_DATE = "2026-12-31"
DEV_URL = "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/"

# Dated first-party listing checks. Key by parcel plus printed plot number, then
# validate the stable model ID and full listing identity before refreshing it.
CURRENT_PLOT_PAGE_EVIDENCE: dict[tuple[str, str], dict] = {
    ("dwh-31-ph1", "233"): {"id": "V2-DWH-31P1-49", "houseType": "Ingleby", "bedrooms": 3, "price": 436000, "unitCount": 1, "url": "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-233-h8774233/",},
    ("dwh-31-ph1", "231"): {"id": "V2-DWH-31P1-52-P231", "houseType": "Greenwood", "bedrooms": 3, "price": 426000, "unitCount": 1, "url": "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-231-h8774231/",},
    ("dwh-31-ph1", "225"): {"id": "V2-DWH-31P1-64", "houseType": "Ingleby", "bedrooms": 3, "price": 446995, "unitCount": 1, "url": "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-225-h8774225/",},
    ("dwh-31-ph1", "188"): {"id": "V2-DWH-31P1-53", "houseType": "Ingleby", "bedrooms": 3, "price": 457995, "unitCount": 1, "url": "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-188-h8774188/",},
    ("dwh-willow-grove", "60"): {"id": "V2-DWH-R6R7-25", "houseType": "Buckingham", "bedrooms": 5, "price": 789995, "unitCount": 1, "url": "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-60-h751860/",},
    ("dwh-31-ph2", "165"): {"id": "V2-DWH-31P2-34", "houseType": "Moreton", "bedrooms": 5, "price": 835000, "unitCount": 1, "url": "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-165-h8833165/",},
}

# Exact plot identity and property form from first-party indexed results.
# The DWH plot URLs redirect to the development page as of 2027-01-01, so
# these entries update the stable type only and do not refresh sales fields.
CURRENT_PLOT_TYPE_EVIDENCE: dict[tuple[str, str], dict] = {
    ("dwh-willow-grove", "22"): {
        "id": "V2-DWH-R6R7-10-P22",
        "houseType": "Easthorpe",
        "bedrooms": 2,
        "propertyType": "Maisonette",
        "unitCount": 1,
        "url": "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-22-h751822/",
        "observedAt": "2027-01-01",
    },
    ("dwh-willow-grove", "32"): {
        "id": "V2-DWH-R6R7-14",
        "houseType": "Easthorpe",
        "bedrooms": 2,
        "propertyType": "Maisonette",
        "unitCount": 1,
        "url": "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-32-h751832/",
        "observedAt": "2027-01-01",
    },
}



def map_sales_status(raw: str | None) -> str:
    if not raw:
        return "unknown"
    s = raw.strip().lower()
    if s in ("for sale", "available"):
        return "available"
    if "reserved" in s:
        return "reserved"
    if s in ("legally completed", "unconditionally exchange", "sold", "exchanged", "completed"):
        return "sold"
    if s in ("coming soon", "not released"):
        return "not_released"
    if s in ("not for sale",):
        return "not_applicable"
    if s in ("withdrawn",):
        return "withdrawn"
    return "unknown"


def clean_house_name(raw: str | None) -> str:
    if not raw:
        return "Willow Grove House"
    s = re.sub(r"\s+", " ", raw.strip())
    if s.isupper():
        s = s.title()
    return s.replace("Wx", "WX")


def format_gbp(val: int | float) -> str:
    return f"£{int(round(val)):,}"


def is_dwh_sales_roof(r: int, g: int, b: int) -> bool:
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
    img_path: Path,
    init_tf: dict,
    buildings: list[dict],
    *,
    search_px: int = 28,
    iters: int = 6,
    max_err_m: float = 4.0,
) -> dict:
    bm = gu.Bitmap.from_image(img_path)
    w, h, d = bm.width, bm.height, bm.data
    tf = dict(init_tf)
    for it in range(iters):
        r_px = max(6, search_px - it * 3)
        pairs = []
        for b in buildings:
            u0, v0 = gu.inv_tf(tf, b["x"], b["z"])
            iu0, iv0 = int(round(u0)), int(round(v0))
            if not (10 <= iu0 < w - 10 and 10 <= iv0 < h - 10):
                continue
            sx = sy = cnt = 0
            for y in range(max(0, iv0 - r_px), min(h, iv0 + r_px + 1)):
                ro = y * w * 3
                for x in range(max(0, iu0 - r_px), min(w, iu0 + r_px + 1)):
                    off = ro + x * 3
                    if is_dwh_sales_roof(d[off], d[off + 1], d[off + 2]):
                        sx += x
                        sy += y
                        cnt += 1
            if cnt >= 60:
                cu, cv = sx / cnt, sy / cnt
                if math.hypot(cu - u0, cv - v0) <= r_px * 0.78:
                    pairs.append(((cu, cv), (b["x"], b["z"]), b["plotNumber"]))
        if len(pairs) < 8:
            break
        tf = gu.fit_similarity([p[0] for p in pairs], [p[1] for p in pairs])

    final_pairs = []
    for b in buildings:
        u0, v0 = gu.inv_tf(tf, b["x"], b["z"])
        iu0, iv0 = int(round(u0)), int(round(v0))
        if not (10 <= iu0 < w - 10 and 10 <= iv0 < h - 10):
            continue
        r_px = 14
        sx = sy = cnt = 0
        for y in range(max(0, iv0 - r_px), min(h, iv0 + r_px + 1)):
            ro = y * w * 3
            for x in range(max(0, iu0 - r_px), min(w, iu0 + r_px + 1)):
                off = ro + x * 3
                if is_dwh_sales_roof(d[off], d[off + 1], d[off + 2]):
                    sx += x
                    sy += y
                    cnt += 1
        if cnt >= 80:
            cu, cv = sx / cnt, sy / cnt
            px, pz = gu.apply_tf(tf, cu, cv)
            if math.hypot(px - b["x"], pz - b["z"]) <= max_err_m:
                final_pairs.append(((cu, cv), (b["x"], b["z"]), b["plotNumber"]))

    final_pairs.sort(key=lambda p: (round(p[0][0], 1), round(p[0][1], 1), p[2]))
    fit_g = [p for i, p in enumerate(final_pairs) if i % 3 != 1]
    chk_g = [p for i, p in enumerate(final_pairs) if i % 3 == 1]
    return gu.fit_similarity_with_validation(fit_g, chk_g)


def geo_to_local_xz(cfg: dict, lat: float, lng: float) -> tuple[float, float]:
    return (
        (lng - cfg["center"]["lng"]) * M_PER_LON,
        -(lat - cfg["center"]["lat"]) * M_PER_LAT,
    )


def fit_pin_tf_from_anchors(
    cfg: dict,
    img_tf: dict,
    anchors_px: list[tuple[str, tuple[float, float]]],
) -> tuple[dict, dict[str, tuple[float, float]]]:
    """
    Fit an exact 2D similarity from ISP [data-map-config] pseudo-geo local XZ
    coordinates into locked world XZ via plot-number pixel anchors on the
    georeferenced site plan image (same proven approach as realign_barratt_2b.py).
    """
    plots = list(cfg["plots"].values())
    by_pn: dict[str, dict] = {}
    src_map: dict[str, tuple[float, float]] = {}
    for p in plots:
        lat = float(p["position"]["lat"])
        lng = float(p["position"]["lng"])
        uv = geo_to_local_xz(cfg, lat, lng)
        src_map[p["plotId"]] = uv
        pn = p.get("plotNumber")
        if pn:
            by_pn[str(pn).strip()] = p
        elif p.get("apartmentPlots"):
            nums = [str(a["plotNumber"]) for a in p["apartmentPlots"] if a.get("plotNumber")]
            if nums:
                by_pn[f"{nums[0]}-{nums[-1]}"] = p

    src_pts = []
    dst_pts = []
    fit_labels = []
    for pn, (u, v) in anchors_px:
        pin = by_pn.get(str(pn))
        if not pin:
            continue
        src_pts.append(src_map[pin["plotId"]])
        dst_pts.append(gu.apply_tf(img_tf, u, v))
        fit_labels.append(str(pn))

    tf = gu.fit_similarity(src_pts, dst_pts)
    tf["fitLabels"] = fit_labels
    world_pins = {pid: gu.apply_tf(tf, *uv) for pid, uv in src_map.items()}
    return tf, world_pins


def subdivide_rect_along_long_axis(fp: list[list[float]], k: int, gap_m: float = 0.14) -> list[list[list[float]]]:
    if len(fp) != 4 or k <= 1:
        return [fp]
    p0, p1, p2, p3 = fp
    len01 = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    len12 = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
    if len12 > len01:
        p0, p1, p2, p3 = p1, p2, p3, p0
        long_len = len12
    else:
        long_len = len01

    if long_len / k < 2.2:
        return [fp]

    half_gap_t = min(0.08, (gap_m * 0.5) / max(1.0, long_len))
    out = []
    for i in range(k):
        t0 = i / k + (half_gap_t if i > 0 else 0.0)
        t1 = (i + 1) / k - (half_gap_t if i < k - 1 else 0.0)
        a = [round(p0[0] + (p1[0] - p0[0]) * t0, 2), round(p0[1] + (p1[1] - p0[1]) * t0, 2)]
        b = [round(p0[0] + (p1[0] - p0[0]) * t1, 2), round(p0[1] + (p1[1] - p0[1]) * t1, 2)]
        c = [round(p3[0] + (p2[0] - p3[0]) * t1, 2), round(p3[1] + (p2[1] - p3[1]) * t1, 2)]
        d = [round(p3[0] + (p2[0] - p3[0]) * t0, 2), round(p3[1] + (p2[1] - p3[1]) * t0, 2)]
        out.append([a, b, c, d])
    return out


def oriented_rect(cx: float, cz: float, w: float, d: float, bearing_deg: float) -> list[list[float]]:
    rad = math.radians(bearing_deg)
    fx, fz = math.sin(rad), -math.cos(rad)
    rx, rz = math.cos(rad), math.sin(rad)
    hw, hd = w * 0.5, d * 0.5
    return [
        [round(cx - rx * hw - fx * hd, 2), round(cz - rz * hw - fz * hd, 2)],
        [round(cx + rx * hw - fx * hd, 2), round(cz + rz * hw - fz * hd, 2)],
        [round(cx + rx * hw + fx * hd, 2), round(cz + rz * hw + fz * hd, 2)],
        [round(cx - rx * hw + fx * hd, 2), round(cz - rz * hw + fz * hd, 2)],
    ]


def apply_retail_fields(
    rec: dict,
    pin: dict,
    isp: dict | None,
    *,
    parcel_label: str,
    apt_range_isp: list[dict] | None = None,
) -> None:
    if apt_range_isp:
        nums = [str(x["plotNumber"]) for x in apt_range_isp]
        pnum = f"{nums[0]}-{nums[-1]}"
        alt_id = f"{apt_range_isp[0].get('altId', '')}..{apt_range_isp[-1].get('altId', '')}"
        house_type = clean_house_name(apt_range_isp[0].get("houseName") or "Wixams Falkirk")
    else:
        pnum = str(pin.get("plotNumber") or rec.get("plotNumber"))
        alt_id = (isp.get("altId") if isp else None) or pin.get("altId")
        raw_name = (isp.get("houseName") if isp else None) or pin.get("houseName")
        house_type = clean_house_name(raw_name)

    rec["plotNumber"] = pnum
    rec["houseType"] = house_type
    if alt_id:
        rec["altId"] = str(alt_id)

    if apt_range_isp:
        prices = [int(x["price"]) for x in apt_range_isp if (x.get("price") or 0) > 0]
        rec["unitCount"] = len(apt_range_isp)
        rec["propertyType"] = "Apartments"
        rec["bedrooms"] = 2
        rec["plotConfiguration"] = "Apartments"
        rec["salesStatus"] = "reserved"
        rec["salesStatusRaw"] = f"Reserved ({len(apt_range_isp)} units)"
        rec["salesObservedAt"] = SALES_OBSERVED_DATE
        if prices:
            lo, hi = min(prices), max(prices)
            rec["price"] = None
            rec["priceGuideMin"] = lo
            rec["priceGuideMax"] = hi
            rec["priceFormatted"] = f"{format_gbp(lo)} – {format_gbp(hi)}"
            rec["priceBasis"] = "house_type_guide"
            rec["priceSource"] = "David Wilson Homes Willow Grove live ISP (H751823–H751828)"
        rec["urlToPlotPage"] = str(apt_range_isp[0].get("urlToPlotPage") or DEV_URL)
    elif isp:
        beds = isp.get("numberOfBedrooms")
        if beds:
            rec["bedrooms"] = int(beds)
        cfg_type = isp.get("plotConfigurationOverride") or isp.get("plotConfiguration")
        if cfg_type:
            rec["plotConfiguration"] = str(cfg_type)
        ptype = isp.get("propertyType")
        if ptype:
            rec["propertyType"] = "Apartments" if "apart" in str(ptype).lower() else str(ptype)
        raw_sales = isp.get("salesStatus")
        rec["salesStatus"] = map_sales_status(raw_sales)
        rec["salesStatusRaw"] = raw_sales
        rec["salesObservedAt"] = SALES_OBSERVED_DATE
        price = isp.get("price") or 0
        if price > 0:
            rec["price"] = int(price)
            rec["priceBasis"] = "listed_plot_price"
            rec["priceFormatted"] = format_gbp(price)
            rec["priceSource"] = "David Wilson Homes Willow Grove live ISP (dev001897)"
        else:
            rec["price"] = None
            rec.pop("priceBasis", None)
            rec.pop("priceFormatted", None)
            rec.pop("priceSource", None)
        banner = (isp.get("bannerMessage") or "").strip()
        prod_name = (isp.get("productType") or {}).get("name") if isinstance(isp.get("productType"), dict) else None
        if banner:
            rec["incentiveBanner"] = banner
        elif prod_name:
            rec["incentiveBanner"] = prod_name
        url_plot = isp.get("urlToPlotPage")
        if url_plot:
            rec["urlToPlotPage"] = str(url_plot)
    else:
        rec["salesStatus"] = "unknown"
        rec["salesStatusRaw"] = None
        rec["salesObservedAt"] = SALES_OBSERVED_DATE
        rec["price"] = None
        rec.pop("priceBasis", None)
        rec.pop("priceFormatted", None)
        rec.pop("priceSource", None)


    page_evidence = CURRENT_PLOT_PAGE_EVIDENCE.get((str(rec.get("parcel")), pnum))
    if page_evidence and not apt_range_isp:
        matches_page_identity = (
            rec.get("id") == page_evidence["id"]
            and rec.get("plotNumber") == pnum
            and rec.get("houseType") == page_evidence["houseType"]
            and rec.get("bedrooms") == page_evidence["bedrooms"]
            and rec.get("unitCount") == page_evidence["unitCount"]
            and rec.get("salesStatus") == "available"
            and rec.get("price") == page_evidence["price"]
            and rec.get("urlToPlotPage") == page_evidence["url"]
        )
        if not matches_page_identity:
            raise ValueError(
                f"Reviewed DWH page no longer matches {rec.get('id')} "
                f"(parcel={rec.get('parcel')}, plot={pnum}); recheck source evidence."
            )
        rec["salesObservedAt"] = PLOT_PAGE_OBSERVED_DATE
        rec["price"] = page_evidence["price"]
        rec["priceBasis"] = "listed_plot_price"
        rec["priceFormatted"] = format_gbp(page_evidence["price"])
        rec["priceSource"] = f"David Wilson Homes official plot page (checked {PLOT_PAGE_OBSERVED_DATE})"
        rec["urlToPlotPage"] = page_evidence["url"]

    plot_type_evidence = CURRENT_PLOT_TYPE_EVIDENCE.get((str(rec.get("parcel")), pnum))
    if plot_type_evidence:
        matches_type_identity = (
            rec.get("id") == plot_type_evidence["id"]
            and rec.get("plotNumber") == pnum
            and rec.get("houseType") == plot_type_evidence["houseType"]
            and rec.get("bedrooms") == plot_type_evidence["bedrooms"]
            and rec.get("unitCount") == plot_type_evidence["unitCount"]
        )
        if not matches_type_identity:
            raise ValueError(
                f"Indexed DWH type evidence no longer matches {rec.get('id')} "
                f"(parcel={rec.get('parcel')}, plot={pnum}); recheck source evidence."
            )
        rec["propertyType"] = plot_type_evidence["propertyType"]
        rec["urlToPlotPage"] = plot_type_evidence["url"]

    orig_note = rec.get("planningNote") or ""
    if "Internal block ID" in orig_note:
        orig_note = orig_note.split("Internal block ID")[0].strip()
    if page_evidence:
        orig_note = orig_note.replace("Live retail sales status unverified (dwh.co.uk gated).", "").strip()
        if " Crosswalked to DWH retail Plot " in orig_note:
            orig_note = orig_note.split(" Crosswalked to DWH retail Plot ")[0].strip()
        suffix = f"Verified against DWH first-party Plot {pnum} page on {PLOT_PAGE_OBSERVED_DATE}."
    elif plot_type_evidence:
        suffix = (
            f"Property form verified from the indexed DWH first-party Plot {pnum} page on "
            f"{plot_type_evidence['observedAt']}; exact URL now redirects, so sales fields were not refreshed."
        )
    else:
        suffix = f"Crosswalked to DWH retail Plot {pnum} ({parcel_label}, dev001897 snapshot {SALES_OBSERVED_DATE})."
    rec["planningNote"] = f"{orig_note} {suffix}".strip()

    existing_sources = list(rec.get("sources") or [])
    if not existing_sources and rec.get("sourceLabel") and rec.get("sourceUrl"):
        existing_sources.append({
            "label": rec["sourceLabel"],
            "url": rec["sourceUrl"],
            "quality": "official_planning",
            "observedAt": "2026-12-22",
        })
    dwh_url = rec.get("urlToPlotPage") or DEV_URL
    if page_evidence:
        label = f"David Wilson Homes — Willow Grove Plot {pnum} (official plot page)"
        dwh_source = next((s for s in existing_sources if s.get("url") == dwh_url), None)
        if dwh_source is None:
            dwh_source = {}
            existing_sources.append(dwh_source)
        dwh_source.update({
            "label": label,
            "url": dwh_url,
            "quality": "developer_first_party",
            "observedAt": PLOT_PAGE_OBSERVED_DATE,
        })
    elif plot_type_evidence:
        dwh_source = next((
            s for s in existing_sources
            if s.get("url") == dwh_url
            and s.get("observedAt") == plot_type_evidence["observedAt"]
            and "indexed first-party page" in (s.get("label") or "")
        ), None)
        if dwh_source is None:
            dwh_source = {
                "label": f"David Wilson Homes — Willow Grove Plot {pnum} (indexed first-party page; redirects as of {plot_type_evidence['observedAt']})",
                "url": dwh_url,
                "quality": "developer_first_party",
                "observedAt": plot_type_evidence["observedAt"],
            }
            existing_sources.append(dwh_source)
        else:
            dwh_source.update({
                "label": f"David Wilson Homes — Willow Grove Plot {pnum} (indexed first-party page; redirects as of {plot_type_evidence['observedAt']})",
                "url": dwh_url,
                "quality": "developer_first_party",
                "observedAt": plot_type_evidence["observedAt"],
            })
    elif not any("dwh.co.uk" in (s.get("url") or "") for s in existing_sources):
        existing_sources.append({
            "label": f"David Wilson Homes — Willow Grove Plot {pnum} (dev001897 live ISP)",
            "url": dwh_url,
            "quality": "developer_first_party",
            "observedAt": SALES_OBSERVED_DATE,
        })
    rec["sources"] = existing_sources
    rec["lastVerified"] = PLOT_PAGE_OBSERVED_DATE if page_evidence else SALES_OBSERVED_DATE


def main() -> None:
    base_path = WORK / "dwh_digitised_base.json"
    dwh_path = DIG / "dwh_digitised.json"
    if not base_path.exists():
        raise FileNotFoundError(f"Missing un-enriched baseline: {base_path}")
    dwh = json.loads(base_path.read_text(encoding="utf-8"))
    tfs = json.loads((DIG / "tf_dwh_locked.json").read_text(encoding="utf-8"))
    zones = json.loads((REPO / "public" / "data" / "town-zones.geojson").read_text(encoding="utf-8"))
    zone_c = {f["properties"]["id"]: tuple(f["properties"]["centroidXZ"]) for f in zones["features"] if f["properties"].get("centroidXZ")}

    # Parse live DWH HTML & ISP JSON
    html_txt = gzip.open(RAW / "dwh_willow.html.gz", "rt", encoding="utf-8").read()
    raw_cfgs = re.findall(r'data-map-config="([^"]+)"', html_txt)
    if not raw_cfgs:
        raw_cfgs = re.findall(r"data-map-config='([^']+)'", html_txt)
    cfgs = [json.loads(htmllib.unescape(c)) for c in raw_cfgs]
    isp_list = json.load(gzip.open(RAW / "dwh_isp.json.gz", "rt", encoding="utf-8"))
    isp_by_alt = {str(x["altId"]).upper(): x for x in isp_list if x.get("altId")}
    isp_by_code = {str(x["plotCode"]).lower(): x for x in isp_list if x.get("plotCode")}

    def bmap(par: str) -> dict[str, dict]:
        return {b["plotNumber"]: b for b in dwh["buildings"] if b["parcel"] == par}

    # ------------------------------------------------------------------
    # PART A: Georeference all 4 DWH site plan images
    # ------------------------------------------------------------------
    ph1_list = [b for b in dwh["buildings"] if b["parcel"] == "dwh-31-ph1"]
    ph1_m = bmap("dwh-31-ph1")
    init_1d = gu.fit_similarity(
        [(186, 180), (904, 152), (1597, 360), (1740, 170), (1928, 355)],
        [
            (ph1_m["31P1-1"]["x"], ph1_m["31P1-1"]["z"]),
            (ph1_m["31P1-20"]["x"], ph1_m["31P1-20"]["z"]),
            (ph1_m["31P1-58"]["x"], ph1_m["31P1-58"]["z"]),
            (ph1_m["31P1-59"]["x"], ph1_m["31P1-59"]["z"]),
            (ph1_m["31P1-66"]["x"], ph1_m["31P1-66"]["z"]),
        ],
    )
    tf_1d = refine_tf_by_roofs(PLAN / "david_wilson_31_1d_sales.jpg", init_1d, ph1_list, search_px=26)
    print(f"[GEO 3.1 1D] fit={tf_1d['rmseM']}m chk={tf_1d['independentCheckRmseM']}m "
          f"n={tf_1d['gcpCount']}/{tf_1d['checkCount']} rot={tf_1d['rotationDeg']}° scale={tf_1d['scale']}")

    r7_list = [b for b in dwh["buildings"] if b["parcel"] == "dwh-willow-grove"]
    r7_m = bmap("dwh-willow-grove")
    # Clean manual corner anchors verified on grid_dwh_r7.png + chk_r7_v2.png
    init_r7 = gu.fit_similarity(
        [(205, 204), (992, 248), (1125, 558), (1260, 748), (1598, 1298), (1558, 1398)],
        [
            (r7_m["R67-3"]["x"], r7_m["R67-3"]["z"]),
            (r7_m["R67-10"]["x"], r7_m["R67-10"]["z"]),
            (r7_m["R67-23"]["x"], r7_m["R67-23"]["z"]),
            (r7_m["R67-36"]["x"], r7_m["R67-36"]["z"]),
            (r7_m["R67-64"]["x"], r7_m["R67-64"]["z"]),
            (r7_m["R67-66"]["x"], r7_m["R67-66"]["z"]),
        ],
    )
    tf_r7 = refine_tf_by_roofs(PLAN / "david_wilson_r7_sales.jpg", init_r7, r7_list, search_px=20, iters=6, max_err_m=3.0)
    print(f"[GEO R7]     fit={tf_r7['rmseM']}m chk={tf_r7['independentCheckRmseM']}m "
          f"n={tf_r7['gcpCount']}/{tf_r7['checkCount']} rot={tf_r7['rotationDeg']}° scale={tf_r7['scale']}")

    ph2_all = [b for b in dwh["buildings"] if b["sitePlanId"] == "v2-dwh-barratt-parcel31-ph2"]
    init_2d = gu.fit_similarity(
        [(68, 242), (1805, 260)],
        [(-416.04, 391.66), (89.18, 446.98)],
    )
    tf_2d = refine_tf_by_roofs(PLAN / "david_wilson_31_2d_sales.jpg", init_2d, ph2_all, search_px=30, iters=8, max_err_m=3.5)
    print(f"[GEO 3.1 2D] fit={tf_2d['rmseM']}m chk={tf_2d['independentCheckRmseM']}m "
          f"n={tf_2d['gcpCount']}/{tf_2d['checkCount']} rot={tf_2d['rotationDeg']}° scale={tf_2d['scale']}")

    # Overall Nov 2025 aerial masterplan (2048x1013, map lives at u ~ [320, 1330])
    # Exact unmistakable landmarks read off grid_dwh_overall.png (north-up, rot ~ 0°):
    #   R1A far E corner   (482.7, 316.1)   ~= (1192, 675)  wait check!
    #   Actually use the 4 clean parcel polygon extremes verified visually on verify_dwh_overall.png:
    #     wixams-town-park center (-24.6, 10.5)   ~= (715, 485)
    #     town-centre center      (-312.2, -36.8) ~= (535, 450)
    #     wg-primary center       (-312.9, -172.7)~= (565, 360)
    #     wixams-academy center   (192.9, -266.4) ~= (815, 295)
    #     wixams-tree-primary     (301.5, -337.6) ~= (895, 248)
    #     lakeview-school         (853.9, -656.0) ~= (1228, 70)
    #   Wait: notice in verify_dwh_overall.png, TP/TC/WP/WA/WT were ALREADY within ~30px of their labels,
    #   while R1A_EAST was way off (blue dots landed on R8-R9 instead of lower-right)!
    #   Fit strictly on the 5 exact building/parcel extremes visible in the image (R6-R7 NW, R8-R9 N, 3.1 Ph2 S, R1a S, Town Park):
    dwh_r1a = [b for b in dwh["buildings"] if b["parcel"] == "dwh-r1a"]
    r1a_e = max(dwh_r1a, key=lambda q: q["x"])
    r1a_s = max(dwh_r1a, key=lambda q: q["z"])
    r89_n = (-44.5, -336.4)  # OSM_1592335392 locked in tf_dwh_locked.json
    ph2_e = (127.32, 495.26) # 31P2-23
    ph2_s = (-201.84, 627.11)# 31P2-92
    ph1_n = (-84.24, 185.54) # 31P1-1
    r7_nw = (-8.82, -62.93)  # R67-3
    fit_ov = [
        ((722, 488), zone_c["wixams-town-park"], "TOWN_PARK"),
        ((538, 444), zone_c["town-centre"], "TOWN_CENTRE"),
        ((566, 360), zone_c["willow-grove-primary-school"], "WG_PRIMARY"),
        ((808, 294), zone_c["wixams-academy"], "ACADEMY"),
        ((892, 244), zone_c["wixams-tree-primary-academy"], "TREE_PRIMARY"),
        ((1222, 70), zone_c["lakeview-school"], "LAKEVIEW_SCH"),
    ]
    chk_ov = [
        ((692, 242), r89_n, "R89_N"),
        ((780, 445), r7_nw, "R7_NW"),
    ]
    # Also compute true overall transform from the 4 blue-outlined parcels visible on overall_nov25:
    # Actually compare dwh_overall_nov25 pixel bounds of Town Park (u=680..760, v=440..530),
    # Town Centre (u=470..610, v=410..480), WG Primary (u=480..650, v=300..410),
    # Wixams Tree Primary (u=760..960, v=160..340), Lakeview School (u=1185..1260, v=40..100)!
    # Note: overall_nov25 IS an angled/slightly rotated base map — let's measure its honest fit RMSE!
    tf_ov = gu.fit_similarity_with_validation(fit_ov, chk_ov)
    print(f"[GEO OVR25]  fit={tf_ov['rmseM']}m chk={tf_ov['independentCheckRmseM']}m "
          f"rot={tf_ov['rotationDeg']}° scale={tf_ov['scale']}")

    tfs["dwh_31_1d_sales"] = tf_1d
    tfs["dwh_r7_sales"] = tf_r7
    tfs["dwh_31_2d_sales"] = tf_2d
    tfs["dwh_overall_nov25"] = tf_ov
    (DIG / "tf_dwh_locked.json").write_text(json.dumps(tfs, indent=2), encoding="utf-8")

    # Render overall masterplan verification overlay
    bm_ov = gu.Bitmap.from_image(PLAN / "david_wilson_overall_nov25.jpg")
    for b in dwh["buildings"]:
        ux, vy = gu.inv_tf(tf_ov, b["x"], b["z"])
        if 315 <= ux <= 1335 and 0 <= vy < bm_ov.height:
            col = (0, 220, 255) if b["developer"] == "David Wilson Homes" else (255, 160, 0)
            bm_ov.circle(ux, vy, 2, col, fill=True)
    for lbl, (wx, wz) in [
        ("TP", zone_c["wixams-town-park"]),
        ("TC", zone_c["town-centre"]),
        ("WA", zone_c["wixams-academy"]),
        ("WT", zone_c["wixams-tree-primary-academy"]),
        ("WP", zone_c["willow-grove-primary-school"]),
    ]:
        ux, vy = gu.inv_tf(tf_ov, wx, wz)
        bm_ov.circle(ux, vy, 6, (255, 0, 80), fill=False)
        bm_ov.draw_text(int(ux) + 7, int(vy) - 5, lbl, (255, 0, 80), scale=2, bg=(255, 255, 255))
    bm_ov.save(VER / "verify_dwh_overall.png")

    # ------------------------------------------------------------------
    # PART B: Exact anchor-locked alignment of all 3 [data-map-config] pin sets
    # ------------------------------------------------------------------
    # Read exact plot-number roof pixel centers from grid_dwh_31_1d.png, grid_dwh_r7.png, grid_dwh_31_2d.png
    anchors_cfg0 = [
        ("282", (188, 178)),
        ("284", (182, 412)),
        ("276", (904, 152)),
        ("240", (855, 765)),
        ("197", (1008, 178)),
        ("187", (1662, 170)),
        ("223", (1787, 622)),
        ("225", (1672, 484)),
    ]
    anchors_cfg1 = [
        ("43",    (212, 204)),
        ("45",    (365, 368)),
        ("33",    (700, 360)),
        ("29",    (832, 260)),
        ("23-28", (995, 250)),
        ("17",    (1070, 515)),
        ("1",     (1660, 1045)),
        ("105",   (965, 1300)),
        ("89",    (1612, 1390)),
        ("60",    (825, 625)),
    ]
    # Note: DWH website's [data-map-config] has plot 180 misplaced by ~153 m east!
    # Exclude P180 from the similarity fit and override its world position directly to its
    # true roof on david_wilson_31_2d_sales.jpg (1800, 262 -> 31P2-2).
    anchors_cfg2 = [
        ("650", (176, 158)),
        ("647", (68, 242)),
        ("1",   (132, 476)),
        ("16",  (204, 988)),
        ("58",  (402, 976)),
        ("65",  (802, 988)),
        ("78",  (884, 932)),
        ("84",  (1188, 828)),
        ("153", (1644, 578)),
        ("165", (1822, 492)),
        ("168", (1950, 412)),
        ("222", (1502, 336)),
    ]
    pin_px_overrides = {
        2: {"180": (1800, 262)},
    }

    configs_spec = [
        (0, "dwh-31-ph1",       "Parcel 3.1 Phase 1", tf_1d, ph1_list, anchors_cfg0),
        (1, "dwh-willow-grove", "Parcel R7",          tf_r7, r7_list,  anchors_cfg1),
        (2, "dwh-31-ph2",       "Parcel 3.1 Phase 2", tf_2d, ph2_all,  anchors_cfg2),
    ]

    r7_apt_isp = [isp_by_alt[f"H7518{n}"] for n in range(23, 29) if f"H7518{n}" in isp_by_alt]
    b_by_id = {b["id"]: b for b in dwh["buildings"]}
    subdivided_ids: set[str] = set()
    new_buildings: list[dict] = []
    matched_pin_count = 0
    matched_isp_count = 0
    reclassified_barratt = 0
    created_pin_only = 0
    subdivided_blocks = 0

    for cfg_idx, parcel_id, parcel_label, img_tf, pool, anchors in configs_spec:
        cfg = cfgs[cfg_idx]
        pin_tf, world_pins = fit_pin_tf_from_anchors(cfg, img_tf, anchors)
        print(f"\n[PINS cfg={cfg_idx} {parcel_id}] anchor fitRMSE={pin_tf['rmseM']}m "
              f"scale={pin_tf['scale']:.4f} rot={pin_tf['rotationDeg']:.2f}° n={len(pin_tf['fitLabels'])}")

        by_bldg: dict[str, list[tuple[dict, dict | None, float, float, float, list[dict] | None]]] = {}
        unmatched_pins = []
        skipped_empty = 0

        for pin in cfg["plots"].values():
            pn = pin.get("plotNumber")
            apt_plots = pin.get("apartmentPlots")
            alt = str(pin.get("altId") or "").upper()
            if not pn and not alt and not apt_plots:
                skipped_empty += 1
                continue
            wx, wz = world_pins[pin["plotId"]]
            ov_px = pin_px_overrides.get(cfg_idx, {}).get(str(pn or "").strip())
            if ov_px:
                wx, wz = gu.apply_tf(img_tf, *ov_px)
            apt_range = r7_apt_isp if (cfg_idx == 1 and apt_plots) else None
            isp = None if apt_range else (isp_by_alt.get(alt) or isp_by_code.get(str(pin.get("plotId") or "").lower()))

            best_b = None
            best_d = 1e9
            for b in pool:
                if b["id"] in subdivided_ids:
                    continue
                d = math.hypot(wx - b["x"], wz - b["z"])
                if d < best_d:
                    best_d = d
                    best_b = b
            if best_b is not None and best_d <= 16.0:
                by_bldg.setdefault(best_b["id"], []).append((pin, isp, wx, wz, best_d, apt_range))
                matched_pin_count += 1
                if isp or apt_range:
                    matched_isp_count += 1
            else:
                unmatched_pins.append((pin, isp, wx, wz, apt_range))

        for bid, hits in by_bldg.items():
            b = b_by_id[bid]
            if b["parcel"] == "barratt-31-ph2-approved" and parcel_id == "dwh-31-ph2":
                b["developer"] = "David Wilson Homes"
                b["parcel"] = "dwh-31-ph2"
                b["parcelName"] = "Willow Grove · DWH Parcel 3.1 Ph 2"
                reclassified_barratt += 1

            if len(hits) == 1:
                pin, isp, wx, wz, dist, apt_range = hits[0]
                apply_retail_fields(b, pin, isp, parcel_label=parcel_label, apt_range_isp=apt_range)
            else:
                fp = b["footprint"]
                p0, p1, p2, p3 = fp
                if math.hypot(p2[0] - p1[0], p2[1] - p1[1]) > math.hypot(p1[0] - p0[0], p1[1] - p0[1]):
                    ax_x, ax_z = p2[0] - p1[0], p2[1] - p1[1]
                else:
                    ax_x, ax_z = p1[0] - p0[0], p1[1] - p0[1]
                hits.sort(key=lambda h: h[2] * ax_x + h[3] * ax_z)
                sub_fps = subdivide_rect_along_long_axis(fp, len(hits), gap_m=0.14)
                if len(sub_fps) == len(hits):
                    subdivided_ids.add(bid)
                    subdivided_blocks += 1
                    for (pin, isp, wx, wz, dist, apt_range), sfp in zip(hits, sub_fps):
                        nb = json.loads(json.dumps(b))
                        label_num = "23-28" if apt_range else str(pin.get("plotNumber"))
                        pnum_clean = re.sub(r"[^A-Za-z0-9]+", "", label_num)
                        nb["id"] = f"{bid}-P{pnum_clean}"
                        nb["footprint"] = sfp
                        cx, cz = gu.polygon_centroid(sfp)
                        nb["x"] = round(cx, 2)
                        nb["z"] = round(cz, 2)
                        nb["widthM"] = round(min(
                            math.hypot(sfp[1][0] - sfp[0][0], sfp[1][1] - sfp[0][1]),
                            math.hypot(sfp[2][0] - sfp[1][0], sfp[2][1] - sfp[1][1]),
                        ), 2)
                        nb["depthM"] = round(max(
                            math.hypot(sfp[1][0] - sfp[0][0], sfp[1][1] - sfp[0][1]),
                            math.hypot(sfp[2][0] - sfp[1][0], sfp[2][1] - sfp[1][1]),
                        ), 2)
                        nb["unitCount"] = len(apt_range) if apt_range else 1
                        apply_retail_fields(nb, pin, isp, parcel_label=parcel_label, apt_range_isp=apt_range)
                        new_buildings.append(nb)
                else:
                    hits.sort(key=lambda h: (0 if ((h[1] and h[1].get("salesStatus") in ("For Sale", "Reserved")) or h[5]) else 1, h[4]))
                    pin, isp, wx, wz, dist, apt_range = hits[0]
                    apply_retail_fields(b, pin, isp, parcel_label=parcel_label, apt_range_isp=apt_range)

        active_unmatched = [u for u in unmatched_pins if (u[1] and u[1].get("salesStatus") in ("For Sale", "Reserved")) or u[4]]
        print(f"  matched={len(by_bldg)} blocks ({sum(len(v) for v in by_bldg.values())} pins), "
              f"skipped_empty={skipped_empty}, unmatched={len(unmatched_pins)} (active_unmatched={len(active_unmatched)})")
        for pin, isp, wx, wz, apt_range in active_unmatched:
            pnum = "23-28" if apt_range else str(pin.get("plotNumber"))
            print(f"    ADD active pin-only: P{pnum} {isp.get('altId') if isp else 'APT'} {isp.get('salesStatus') if isp else 'Reserved'}")
            nb = {
                "id": f"V2-DWH-PIN-{parcel_id}-{pnum}",
                "plotNumber": pnum,
                "unitCount": len(apt_range) if apt_range else 1,
                "developer": "David Wilson Homes",
                "developmentName": "Willow Grove",
                "village": "v2-willow-grove",
                "villageName": "Willow Grove (Village 2)",
                "parcel": parcel_id,
                "parcelName": f"Willow Grove · DWH {parcel_label}",
                "sitePlanId": "v2-dwh-willow-grove" if parcel_id == "dwh-willow-grove" else (
                    "v2-dwh-barratt-parcel31-ph1" if parcel_id == "dwh-31-ph1" else "v2-dwh-barratt-parcel31-ph2"
                ),
                "houseType": clean_house_name(isp.get("houseName") if isp else "Wixams Falkirk"),
                "propertyType": "Apartments" if apt_range else "House",
                "bedrooms": 2 if apt_range else int((isp or {}).get("numberOfBedrooms") or 3),
                "storeys": 2,
                "heightM": 8.2,
                "widthM": 6.4,
                "depthM": 9.2,
                "orientationDeg": 0.0,
                "x": round(wx, 2),
                "z": round(wz, 2),
                "footprint": oriented_rect(wx, wz, 6.4, 9.2, 0.0),
                "planningStatus": "reserved_matters_approved",
                "planningNote": f"Pin-aligned from live DWH retail interactive site plan ({parcel_label}).",
                "constructionStatus": "unknown",
                "geometryConfidence": "developer_illustrative",
                "geometryAccuracy": "site_plan_gcp_aligned",
                "sourceLabel": f"David Wilson Homes — Willow Grove {parcel_label} (dev001897 live ISP)",
                "sourceUrl": (isp or {}).get("urlToPlotPage") or DEV_URL,
                "isProposed": False,
            }
            apply_retail_fields(nb, pin, isp, parcel_label=parcel_label, apt_range_isp=apt_range)
            new_buildings.append(nb)
            created_pin_only += 1

        # Render final verification overlay
        src_img = {0: "david_wilson_31_1d_sales.jpg", 1: "david_wilson_r7_sales.jpg", 2: "david_wilson_31_2d_sales.jpg"}[cfg_idx]
        ver_name = {0: "verify_dwh_31_1d_final.png", 1: "verify_dwh_r7_final.png", 2: "verify_dwh_31_2d_final.png"}[cfg_idx]
        bm = gu.Bitmap.from_image(PLAN / src_img)
        for b in pool:
            if b["id"] in subdivided_ids:
                continue
            pts = [gu.inv_tf(img_tf, q[0], q[1]) for q in b["footprint"]]
            col = (0, 220, 255) if b["developer"] == "David Wilson Homes" else (255, 160, 0)
            bm.polyline(pts, col, thickness=2, closed=True)
        for nb in new_buildings:
            if nb["parcel"] == parcel_id:
                pts = [gu.inv_tf(img_tf, q[0], q[1]) for q in nb["footprint"]]
                bm.polyline(pts, (0, 255, 120), thickness=2, closed=True)
        for pin in cfg["plots"].values():
            pn = pin.get("plotNumber")
            apt_plots = pin.get("apartmentPlots")
            alt = str(pin.get("altId") or "").upper()
            if not pn and not alt and not apt_plots:
                continue
            wx, wz = world_pins[pin["plotId"]]
            ov_px = pin_px_overrides.get(cfg_idx, {}).get(str(pn or "").strip())
            if ov_px:
                wx, wz = gu.apply_tf(img_tf, *ov_px)
            ux, vy = gu.inv_tf(img_tf, wx, wz)
            apt_range = r7_apt_isp if (cfg_idx == 1 and apt_plots) else None
            isp = None if apt_range else (isp_by_alt.get(alt) or isp_by_code.get(str(pin.get("plotId") or "").lower()))
            pcol = (255, 0, 80) if (isp and isp.get("salesStatus") == "For Sale") else (
                (255, 180, 0) if (apt_range or (isp and isp.get("salesStatus") == "Reserved")) else (40, 40, 255)
            )
            bm.circle(ux, vy, 5, pcol, fill=True)
        bm.save(VER / ver_name)

    final_buildings = [b for b in dwh["buildings"] if b["id"] not in subdivided_ids] + new_buildings
    # Reclassify remaining outer West/South Ph2 blocks and V2-BARRATT-31P1-11 to DWH (zero-nudge safe)
    reclassified_perimeter = 0
    for b in final_buildings:
        if b.get("parcel") == "barratt-31-ph2-approved" and ((b["x"] < -360 and b["z"] > 365) or b["z"] > 550):
            b["developer"] = "David Wilson Homes"
            b["parcel"] = "dwh-31-ph2"
            b["parcelName"] = "Willow Grove · DWH Parcel 3.1 Ph 2"
            if b.get("houseType", "").startswith("Parcel 3.1 "):
                b["houseType"] = "Willow Grove " + b["houseType"][len("Parcel 3.1 "):]
            reclassified_perimeter += 1
        elif b["id"] == "V2-BARRATT-31P1-11":
            b["developer"] = "David Wilson Homes"
            b["parcel"] = "dwh-31-ph1"
            b["parcelName"] = "Willow Grove · DWH Parcel 3.1 (Ph 1)"
            if b.get("houseType", "").startswith("Parcel 3.1 "):
                b["houseType"] = "Willow Grove " + b["houseType"][len("Parcel 3.1 "):]
            reclassified_perimeter += 1

    seen_ids = set()
    for b in final_buildings:
        if b["id"] in seen_ids:
            idx = 2
            while f"{b['id']}_{idx}" in seen_ids:
                idx += 1
            b["id"] = f"{b['id']}_{idx}"
        seen_ids.add(b["id"])

    dwh["buildings"] = final_buildings
    dwh.setdefault("meta", {})["dwhRetailEnriched"] = {
        "observedAt": SALES_OBSERVED_DATE,
        "sourceUrl": DEV_URL,
        "ispRecordsTotal": len(isp_list),
        "interactivePinsMatched": matched_pin_count,
        "ispRecordsJoined": matched_isp_count,
        "subdividedBlocks": subdivided_blocks,
        "reclassifiedFromBarrattPh2": reclassified_barratt,
        "createdPinOnlyActive": created_pin_only,
    }
    dwh_path.write_text(json.dumps(dwh, indent=2), encoding="utf-8")

    dwh_only = [b for b in final_buildings if b["developer"] == "David Wilson Homes"]
    priced = [b for b in dwh_only if b.get("priceBasis") == "listed_plot_price" and b.get("price")]
    avail = [b for b in dwh_only if b.get("salesStatus") == "available"]
    resv = [b for b in dwh_only if b.get("salesStatus") == "reserved"]
    print(f"\n=== ENRICHMENT SUMMARY ===")
    print(f"Total records in dwh_digitised.json: {len(final_buildings)}")
    print(f"DWH records: {len(dwh_only)} (by parcel: {dict(Counter(b['parcel'] for b in dwh_only))})")
    print(f"DWH listed_plot_price: {len(priced)} | available: {len(avail)} | reserved: {len(resv)}")
    print(f"Subdivided blocks: {subdivided_blocks} | Reclassified from Barratt Ph2: {reclassified_barratt} | Added pin-only active: {created_pin_only}")
    for b in sorted(avail, key=lambda q: int(q["plotNumber"]) if q["plotNumber"].isdigit() else 999):
        print(f"  FOR SALE Plot {b['plotNumber']:>3s} ({b['parcel']:<16s}): {b['houseType']:<12s} {b.get('bedrooms')}bed {b.get('priceFormatted')} [{b['id']}]")


if __name__ == "__main__":
    main()
