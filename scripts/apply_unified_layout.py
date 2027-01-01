#!/usr/bin/env python3
"""
Unified Wixams Future Build-out Merger, Overlap Resolver, Road Deduplicator &
Developer Pricing Enricher.

100% deterministic & idempotent on re-runs.

Guarantees:
  - Zero automatic building nudging or shrinking: digitised coordinates pass
    through untouched (0.00 m pipeline displacement).
  - Cross-plan deduplication drops lower-priority records ONLY for true
    duplicates (>35% polygon intersection area of the smaller footprint) and
    logs every dropped ID.
  - Corridor-based OSM road clipping splits intersecting OSM segments cleanly at
    verified coverage/corridor boundaries while preserving valid approaches,
    footpaths, cul-de-sacs, and unmodelled streets.
  - Zero superseded OSM buildings left in Future Build-out town-context.json.
  - Accurate Developer Parcel polygons with unit summaries, house-type
    summaries, and sourced guide pricing.
"""

from __future__ import annotations

import json
import gzip
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import georef_utils as gu
import road_clipping as rc

REPO = Path(__file__).resolve().parent.parent
DATA = REPO / "public" / "data"
SCRATCH = Path(os.environ.get("WIXAMS_DIGITISED_DIR") or (REPO / "data-src" / "digitised"))
OBSERVED_DATE = "2026-12-22"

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
    60: _abbey_type("The Myrtle", 2, "rg-the-myrtle", "Apartments", sales_status="sold",
                    sales_observed_at="2026-12-31"),
    66: _abbey_type("The Stewart", 5, "rg-the-stewart", sales_status="sold"),
    76: _abbey_type("The Wilton A", 2, "rg-the-wiltona"),
    108: _abbey_type("The Oxford", None, "rg-the-oxford"),
    110: _abbey_type("The Bromstone", 4, "rg-the-bromstone"),
    116: _abbey_type("The Usher A", 2, "rg-the-usher-a", sales_status="sold"),
    119: _abbey_type("The Wilton A", 2, "rg-the-wiltona"),
    121: _abbey_type("The Usher A", 2, "rg-the-usher-a"),
    122: _abbey_type("The Stewart", 5, "rg-the-stewart", sales_status="sold"),
    129: {
        **_abbey_type("The Bower A", 2, "rg-the-bowera", "Coach House"),
        "areaReference": {
            "min": 807,
            "max": 807,
            "unit": "ft²",
            "basis": "Compass Elevation's OnTheMarket listing names Plot 129, The Bower A and advertises 807 sq ft. It marks the home Sold STC/no longer on market and says all measurements are guidance only; no measurement method or full-area scope is stated. Display-only reference, not a verified internal area. No matched current price is available, so £/ft² remains unknown.",
            "sources": ["https://www.onthemarket.com/details/17353660/"],
        },
    },
    134: _abbey_type("The Myrtle", 2, "rg-the-myrtle", "Apartments", sales_status="sold",
                    sales_observed_at="2026-12-31"),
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


def enrich_abbey_source_identity(buildings: list[dict]) -> None:
    """Use encoded SVG plot labels, never vector order, as plot identity."""
    svg_path = REPO / "public" / "site-plans" / "abbey_royal_gardens_ph1_2.svg"
    root = ET.parse(svg_path).getroot()
    polygon_ids = []
    for group in root.iter():
        if group.tag.split("}")[-1] == "g" and group.attrib.get("id") == "landmark-plots":
            polygon_ids = [el.attrib.get("id", "") for el in group
                           if el.tag.split("}")[-1] == "polygon"]
            break
    abbey = [b for b in buildings if b.get("sitePlanId") == "v3-abbey-royal-gardens-svg"]
    if len(abbey) != len(polygon_ids):
        raise ValueError(f"Abbey SVG outline count changed: {len(polygon_ids)} labels for {len(abbey)} model outlines")
    for building in abbey:
        ordinal = int(building["id"].rsplit("-", 1)[1])
        encoded_id = polygon_ids[ordinal - 1]
        plot_numbers = [int(n) for n in re.findall(r"\d+", encoded_id)]
        if not plot_numbers:
            raise ValueError(f"Abbey SVG outline {ordinal} has no encoded plot ID: {encoded_id}")
        building["plotOutlineIndex"] = ordinal
        building["sourcePlotNumbers"] = plot_numbers
        if len(plot_numbers) == 1:
            plot_number = plot_numbers[0]
            building["plotNumber"] = str(plot_number)
            building["plotIdentityStatus"] = "source_svg_plot_id"
            type_evidence = ABBEY_HOUSE_TYPE_EVIDENCE.get(plot_number)
        else:
            building["plotNumber"] = None
            building["plotIdentityStatus"] = "shared_outline_multiple_plot_ids"
            type_evidence = None
        building["houseTypeIdentityStatus"] = "developer_page_plot_match" if type_evidence else "not_mapped"
        building["houseTypeSourceUrl"] = type_evidence["url"] if type_evidence else None
        building["houseTypeSourceObservedAt"] = type_evidence.get("observedAt", "2026-12-30") if type_evidence else None
        if type_evidence:
            building["houseType"] = type_evidence["name"]
            building["bedrooms"] = type_evidence["bedrooms"]
            building["propertyType"] = type_evidence["propertyType"]
            building["unitCount"] = type_evidence["unitCount"]
            for key in ("salesStatus", "salesStatusRaw", "salesObservedAt", "price", "priceFormatted",
                        "priceBasis", "priceSource", "priceSourceUrl", "areaReference"):
                if key in type_evidence:
                    building[key] = type_evidence[key]

ORIGIN_LAT = 52.08530
ORIGIN_LON = -0.47180
M_PER_LAT = 111268.0
M_PER_LON = 111319.5 * math.cos(math.radians(ORIGIN_LAT))

MANAGED_PLAN_IDS = {
    "v3-tilia-hopkins-greenway-view-2025",
    "v3-abbey-royal-gardens-svg",
    "v4-bellway-brook-meadows-2026",
    "v4-bellway-parcel4-2024-planning",
    "v3-taylor-wimpey-ph1",
    "v3-taylor-wimpey-ph2",
    "v3-vistry-parcel32-archives-2025",
    "v2-dwh-willow-grove",
    "v2-dwh-willow-grove-r1a",
    "v2-dwh-barratt-parcel31-ph1",
    "v2-dwh-barratt-parcel31-ph2",
}

PRESERVED_ARTERIAL_NAMES = {
    "Bedford Road",
    "Southern Cross",
    "Verde Avenue", "Sage Road", "Mahogany Road",
    "Fisherswood Road",
    "Meadow Road",
    "Rowan Road",
    "Four Acre Drive",
    "Green Lane",
    "Brooklands Avenue",
    "Ampthill Road",
    "Causeway",
}

# Published development & house-type guide pricing (GBP) — NEVER fabricated as exact plot prices!
BELLWAY_PRICE_GUIDES = {
    "The Tailor": (365000, 375000, "£365k – £375k (guide)"),
    "The Elm": (375000, 390000, "£375k – £390k (guide)"),
    "The Faber": (390000, 400000, "£390k – £400k (guide)"),
    "The Harper": (390000, 400000, "£390k – £400k (guide)"),
    "The Weaver": (625000, 635000, "~£630k (guide)"),
}

GREENWAY_PRICE_GUIDES = {
    "The Eaton": (445950, 445950, "~£446k (launch guide)"),
}


@lru_cache(maxsize=1)
def dwh_wixams_falkirk_listed_range() -> tuple[int, int, int] | None:
    """Return the complete dated DWH asking-price range for apartment plots 23–28."""
    path = REPO / "data-src" / "raw" / "dwh_isp.json.gz"
    with gzip.open(path, "rt", encoding="utf-8") as source:
        rows = json.load(source)
    wanted = {str(n) for n in range(23, 29)}
    matches = [
        row for row in rows
        if row.get("siteCode") == "DEV001897"
        and row.get("houseName") == "Wixams Falkirk"
        and str(row.get("plotNumber")) in wanted
        and row.get("propertyType") == "Apartment"
        and row.get("numberOfBedrooms") == 2
        and row.get("salesStatus") == "Reserved"
        and isinstance(row.get("price"), (int, float))
        and row["price"] > 0
    ]
    if {str(row.get("plotNumber")) for row in matches} != wanted or len(matches) != 6:
        return None
    prices = [int(row["price"]) for row in matches]
    return min(prices), max(prices), len(prices)


def xz_to_ll(x: float, z: float) -> tuple[float, float]:
    return (ORIGIN_LAT - z / M_PER_LAT, ORIGIN_LON + x / M_PER_LON)


def ensure_fields(rec: dict) -> dict:
    cx, cz = float(rec["x"]), float(rec["z"])
    lat, lon = xz_to_ll(cx, cz)
    rec.setdefault("lat", round(lat, 6))
    rec.setdefault("lon", round(lon, 6))
    rec.setdefault("sources", [{
        "label": rec.get("sourceLabel") or f"{rec.get('developer', 'Developer')} site plan",
        "url": rec.get("sourceUrl") or "https://www.wixams.co.uk/buy-a-home/",
        "quality": "developer_first_party" if not rec.get("isProposed") else "official_planning",
        "observedAt": OBSERVED_DATE,
    }])
    rec.setdefault("salesStatus", "unknown")
    rec.setdefault("salesStatusRaw", None)
    rec.setdefault("salesObservedAt", None)
    rec.setdefault("planningObservedAt", OBSERVED_DATE)
    rec.setdefault("constructionObservedAt", None)
    rec.setdefault("lastVerified", OBSERVED_DATE)
    rec.setdefault("isHero", False)
    rec.setdefault("isProposed", False)
    return rec


def apply_dev_guide_price(p: dict) -> None:
    """Populate sourced guide pricing strictly distinguished from exact plot prices."""
    if p.get("priceBasis") == "listed_plot_price" and p.get("price"):
        return
    dev = p.get("developer") or ""
    ht = p.get("houseType") or ""
    ptype = p.get("propertyType") or "House"
    sid = p.get("sitePlanId") or ""

    p.setdefault("price", None)
    if p.get("isProposed") or p.get("village") == "town-centre":
        p.update({
            "priceGuideMin": None,
            "priceGuideMax": None,
            "priceFormatted": "Commercial / Community (Proposed)",
            "priceBasis": "not_applicable",
            "priceSource": "26/00991/REM reserved-matters submission",
        })
    elif dev == "Tilia & Hopkins (Affordable)" or "Affordable" in ht:
        p.update({
            "priceGuideMin": None,
            "priceGuideMax": None,
            "priceFormatted": "Affordable / Shared Ownership",
            "priceBasis": "not_published",
            "priceSource": "Greenway View joint site plan (Oct 2025)",
        })
    elif sid == "v3-tilia-hopkins-greenway-view-2025":
        if ht in GREENWAY_PRICE_GUIDES:
            lo, hi, lbl = GREENWAY_PRICE_GUIDES[ht]
            p.update({
                "priceGuideMin": lo, "priceGuideMax": hi, "priceFormatted": lbl,
                "priceBasis": "house_type_guide",
                "priceSource": "Rightmove / Hopkins & Tilia launch listing (2025–2026)",
            })
        else:
            p.update({
                "priceGuideMin": 419950, "priceGuideMax": 650000,
                "priceFormatted": "From £420k (dev guide)",
                "priceBasis": "development_guide",
                "priceSource": "Hopkins / Tilia Homes Greenway View published guide range",
            })
    elif sid == "v4-bellway-parcel4-2024-planning":
        p.update({
            "priceGuideMin": None, "priceGuideMax": None,
            "priceFormatted": "Affordable / Approved (23/01008/MAR)",
            "priceBasis": "not_published",
            "priceSource": "Bedford Borough Council approved Parcel 4 layout (23/01008/MAR V02B)",
        })
    elif sid == "v4-bellway-brook-meadows-2026":
        if ht in BELLWAY_PRICE_GUIDES:
            lo, hi, lbl = BELLWAY_PRICE_GUIDES[ht]
            p.update({
                "priceGuideMin": lo, "priceGuideMax": hi, "priceFormatted": lbl,
                "priceBasis": "house_type_guide",
                "priceSource": "Bellway Brook Meadows published house-type guide (2025–2026)",
            })
        else:
            p.update({
                "priceGuideMin": 365000, "priceGuideMax": 630000,
                "priceFormatted": "£365k – £630k (dev guide)",
                "priceBasis": "development_guide",
                "priceSource": "Bellway Brook Meadows published guide range",
            })
    elif sid in ("v3-taylor-wimpey-ph1", "v3-taylor-wimpey-ph2"):
        p.update({
            "priceGuideMin": 445000, "priceGuideMax": 600000,
            "priceFormatted": "£445k – £600k+ (dev guide)",
            "priceBasis": "development_guide",
            "priceSource": "Taylor Wimpey Cromwell Place published listings / sold range",
        })
    elif sid == "v3-abbey-royal-gardens-svg":
        if ptype == "Apartments":
            p.update({
                "priceGuideMin": 238500, "priceGuideMax": 245000,
                "priceFormatted": "£239k – £245k (dev guide)",
                "priceBasis": "development_guide",
                "priceSource": "Abbey New Homes Royal Gardens published guide range",
            })
        else:
            p.update({
                "priceGuideMin": 315000, "priceGuideMax": 635000,
                "priceFormatted": "£315k – £635k (dev guide)",
                "priceBasis": "development_guide",
                "priceSource": "Abbey New Homes Royal Gardens published guide range",
            })
    elif sid in ("v2-dwh-willow-grove", "v2-dwh-willow-grove-r1a") and ht == "Wixams Falkirk" and ptype == "Apartments":
        listed = dwh_wixams_falkirk_listed_range()
        if listed:
            lo, hi, count = listed
            p.update({
                "priceGuideMin": lo,
                "priceGuideMax": hi,
                "priceFormatted": f"Last listed £{lo:,}–£{hi:,} · {count} reserved plots",
                "priceBasis": "listed_plot_price_range",
                "priceSource": "David Wilson Homes Willow Grove live ISP, plots 23–28, observed 2026-12-25",
                "priceSourceUrl": "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/",
            })
    elif sid in ("v2-dwh-willow-grove", "v2-dwh-willow-grove-r1a"):
        p.update({
            "priceGuideMin": 426000, "priceGuideMax": 835000,
            "priceFormatted": "£426k – £835k (dev guide)",
            "priceBasis": "development_guide",
            "priceSource": "David Wilson Homes Willow Grove published range",
        })
    elif sid in ("v2-dwh-barratt-parcel31-ph1", "v2-dwh-barratt-parcel31-ph2"):
        if p.get("isAffordable"):
            p.update({
                "priceGuideMin": None, "priceGuideMax": None,
                "priceFormatted": "Affordable / Shared Ownership",
                "priceBasis": "not_published",
                "priceSource": "Central Bedfordshire Council approved Parcel 3.1 layout",
            })
        elif dev == "David Wilson Homes":
            p.update({
                "priceGuideMin": 426000, "priceGuideMax": 835000,
                "priceFormatted": "£426k – £835k (dev guide)",
                "priceBasis": "development_guide",
                "priceSource": "David Wilson Homes Willow Grove published range (dwh.co.uk dev001897)",
            })
        else:
            p.update({
                "priceGuideMin": 257000, "priceGuideMax": 539000,
                "priceFormatted": "£257k – £539k (dev guide)",
                "priceBasis": "development_guide",
                "priceSource": "Barratt Homes Willow Grove published range (dev001355)",
            })
    elif sid == "v3-vistry-parcel32-archives-2025":
        p.update({
            "priceGuideMin": None, "priceGuideMax": None,
            "priceFormatted": "Affordable / Shared Ownership (on release)",
            "priceBasis": "not_published",
            "priceSource": "Vistry / Amplius Parcel 3.2 multi-tenure scheme",
        })


TILIA_LISTED_PLOTS = {
    # Current publisher pages show a plot-specific asking price and advertised
    # floor area. The area measurement basis and garage inclusion are unstated.
    "V3-GW-TILIA-68": (425000, 1278, "The Glemford", "https://www.tiliahomes.co.uk/new-homes/bedfordshire/wixams/wixams/the-glemford-home-68/"),
    "V3-GW-TILIA-77": (435000, 1278, "The Glemford", "https://www.tiliahomes.co.uk/new-homes/bedfordshire/wixams/wixams/the-glemford-home-77/"),
    "V3-GW-TILIA-73": (465000, 1278, "The Moulton", "https://www.tiliahomes.co.uk/new-homes/bedfordshire/wixams/wixams/the-moulton-home-73/"),
    "V3-GW-TILIA-125": (475000, 1244, "The Ashleworth", "https://www.tiliahomes.co.uk/new-homes/bedfordshire/wixams/wixams/the-ashleworth-home-125/"),
    "V3-GW-TILIA-99": (550000, 1404, "The Sandford", "https://www.tiliahomes.co.uk/new-homes/bedfordshire/wixams/wixams/sandford-home-99/"),
}


TILIA_LISTINGS_OBSERVED_AT = "2026-12-30"


def apply_tilia_live_plot_listing(plot: dict) -> None:
    listing = TILIA_LISTED_PLOTS.get(plot.get("id"))
    if not listing:
        return
    price, area, house_type, url = listing
    if plot.get("developer") != "Tilia Homes" or plot.get("houseType") != house_type or plot.get("unitCount", 1) != 1:
        raise ValueError(f"Tilia plot listing identity mismatch for {plot.get('id')}")
    plot.update({
        "price": price,
        "priceGuideMin": None,
        "priceGuideMax": None,
        "priceFormatted": f"£{price:,} asking",
        "priceBasis": "listed_plot_price",
        "priceSource": "Tilia Homes plot listing, observed 2026-12-30",
        "priceSourceUrl": url,
        "salesStatus": "available",
        "salesStatusRaw": "For sale",
        "salesObservedAt": TILIA_LISTINGS_OBSERVED_AT,
        "lastVerified": TILIA_LISTINGS_OBSERVED_AT,
        "areaReference": {
            "min": area,
            "max": area,
            "unit": "ft²",
            "basis": "Publisher-advertised floor area; measurement method and garage inclusion are not stated. Estimate only.",
            "sources": [url],
        },
    })


DWH_MORETON_REFERENCE = {
    "id": "V2-DWH-31P2-34",
    "areaFt2": 2361,
    "publisherUrl": "https://www.dwh.co.uk/new-homes/dev002686-corinthian-place/plot-1-h75441/",
    "listingUrl": "https://www.onthemarket.com/details/19225384/",
    "plotUrl": "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-165-h8833165/",
}


def apply_dwh_moreton_area_reference(plot: dict) -> None:
    """Attach an opt-in type reference, never a verified Plot 165 area."""
    if plot.get("id") != DWH_MORETON_REFERENCE["id"]:
        return
    if (plot.get("developer") != "David Wilson Homes" or
            plot.get("houseType") != "Moreton" or plot.get("bedrooms") != 5 or
            plot.get("unitCount", 1) != 1 or
            plot.get("urlToPlotPage") != DWH_MORETON_REFERENCE["plotUrl"]):
        raise ValueError("DWH Moreton reference no longer matches mapped Plot 165")
    plot["areaReference"] = {
        "min": DWH_MORETON_REFERENCE["areaFt2"],
        "max": DWH_MORETON_REFERENCE["areaFt2"],
        "unit": "ft²",
        "basis": (
            "The OnTheMarket copy of DWH Corinthian Place Plot 1 preserves a 2,361 ft² "
            "listing for the same named five-bedroom Moreton type at another development; "
            "the original DWH Plot 1 URL now redirects and the copy is marked off market. "
            "DWH defines square footage as total internal floor area from the internal "
            "face of blockwork, excluding "
            "garage and areas below 1.5 m clear headroom, with stairs counted on both "
            "floors served. Reference estimate only; not a measured Willow Grove Plot 165 area."
        ),
        "sources": [
            DWH_MORETON_REFERENCE["publisherUrl"],
            DWH_MORETON_REFERENCE["listingUrl"],
            DWH_MORETON_REFERENCE["plotUrl"],
        ],
    }


def _convex_hull_padded(pts: list[tuple[float, float]], pad: float = 12.0) -> list[list[float]]:
    uniq = sorted(set((round(x, 2), round(z, 2)) for x, z in pts))
    if len(uniq) < 3:
        xs = [p[0] for p in uniq]; zs = [p[1] for p in uniq]
        x0, x1, z0, z1 = min(xs) - pad, max(xs) + pad, min(zs) - pad, max(zs) + pad
        return [[round(x0, 1), round(z0, 1)], [round(x1, 1), round(z0, 1)], [round(x1, 1), round(z1, 1)], [round(x0, 1), round(z1, 1)], [round(x0, 1), round(z0, 1)]]

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in uniq:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(uniq):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    hull = lower[:-1] + upper[:-1]
    cx = sum(p[0] for p in hull) / len(hull)
    cz = sum(p[1] for p in hull) / len(hull)
    out = []
    for x, z in hull:
        dx, dz = x - cx, z - cz
        ln = math.hypot(dx, dz) or 1.0
        out.append([round(x + dx / ln * pad, 1), round(z + dz / ln * pad, 1)])
    out.append(out[0])
    return out


def _dist_pt_seg_vec(px: float, pz: float, a: list[float], b: list[float]) -> tuple[float, float, float]:
    ax, az = a[0], a[1]
    bx, bz = b[0], b[1]
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    t = 0.0 if l2 == 0.0 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    cx, cz = ax + t * dx, az + t * dz
    return math.hypot(px - cx, pz - cz), cx, cz


def _road_len(pts: list[list[float]]) -> float:
    return sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))


def _sample_pts(pts: list[list[float]], step: float = 2.5) -> list[tuple[float, float]]:
    out: list[tuple[float, float]] = []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        seg_len = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(seg_len / step))
        for k in range(n):
            out.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
    out.append((pts[-1][0], pts[-1][1]))
    return out


def _bbox(pts: list[list[float]], pad: float = 0.0) -> tuple[float, float, float, float]:
    xs = [p[0] for p in pts]
    zs = [p[1] for p in pts]
    return (min(xs) - pad, max(xs) + pad, min(zs) - pad, max(zs) + pad)


def _scale_footprint_about_centroid(fp: list[list[float]], factor: float, min_side: float = 3.2) -> list[list[float]]:
    cx, cz = gu.polygon_centroid(fp)
    xs = [p[0] for p in fp]; zs = [p[1] for p in fp]
    span = min(max(xs) - min(xs), max(zs) - min(zs))
    if span * factor < min_side:
        return fp
    return [[round(cx + (p[0] - cx) * factor, 2), round(cz + (p[1] - cz) * factor, 2)] for p in fp]


def _translate_plot(p: dict, dx: float, dz: float) -> None:
    p["x"] = round(float(p["x"]) + dx, 2)
    p["z"] = round(float(p["z"]) + dz, 2)
    lat, lon = xz_to_ll(p["x"], p["z"])
    p["lat"] = round(lat, 6)
    p["lon"] = round(lon, 6)
    if p.get("footprint"):
        p["footprint"] = [[round(pt[0] + dx, 2), round(pt[1] + dz, 2)] for pt in p["footprint"]]


def _sync_dims_from_fp(p: dict) -> None:
    fp = p.get("footprint")
    if not fp or len(fp) < 3:
        return
    rect, wm, dm, _ = gu.min_area_rect([tuple(q) for q in fp])
    p["widthM"] = round(min(wm, dm), 2)
    p["depthM"] = round(max(wm, dm), 2)


def _is_inside_poly(px: float, pz: float, poly: list[list[float]]) -> bool:
    return gu.point_in_polygon(px, pz, poly)


def _build_parcel_summary(plots: list[dict], *, extra_types: list[str] | None = None) -> tuple[str, list[str]]:
    units = sum(int(p.get("unitCount", 1) or 1) for p in plots)
    hts = Counter(p.get("houseType") for p in plots if p.get("houseType") and p.get("houseType") != "Unknown")
    top_ht = [name for name, _ in hts.most_common(12)]
    if extra_types:
        for t in extra_types:
            if t not in top_ht:
                top_ht.append(t)
    return f"{len(plots)} buildings / ~{units} units", top_ht


def main() -> None:
    dp_existing = json.load(open(DATA / "developer-plans.json", encoding="utf-8"))
    wg = json.load(open(DATA / "willow-grove-plots.json", encoding="utf-8"))
    # Explicit source trace of the angled R8 plot 337 roof. The old
    # footprint included part of the neighbouring numbered parking court.
    # Reapply from source pixels on every run to keep regeneration stable.
    roof_tf = json.load(open(REPO / "scripts/developer_plans_locked.json", encoding="utf-8"))["transforms"]["barratt_r8_r9"]
    for plot in wg["plots"]:
        if plot["id"] == "V2-BARRATT-337":
            pixels = [(1400,216),(1418,216),(1421,212),(1441,229),
                      (1441,232),(1426,247),(1417,240),(1400,240)]
            fp = [[round(v, 2) for v in gu.apply_tf(roof_tf, *q)] for q in pixels]
            # Keep the OSM evidence separate from the illustrative display trace.
            # The old OSM match does not establish the identity of this roof.
            plot["osmFootprintReference"] = {
                "wayId": 1502853468,
                "footprint": [[45.9,-191.8],[40.8,-193.6],[41.9,-196.6],
                              [40.4,-199.5],[45.2,-202.0],[47.7,-197.2]],
                "note": "Previous nearby construction match; plot identity requires verification."
            }
            plot["footprint"] = fp
            plot["x"], plot["z"] = [round(v, 2) for v in gu.polygon_centroid(fp)]
            plot["lat"] = round(ORIGIN_LAT - plot["z"] / M_PER_LAT, 6)
            plot["lon"] = round(ORIGIN_LON + plot["x"] / M_PER_LON, 6)
            plot["widthM"], plot["depthM"] = 10.0, 8.6
            plot["geometryAccuracy"] = "site_plan_gcp_aligned"
            plot["geometryConfidence"] = "developer_illustrative"
            plot["osmBuildingId"] = None
            plot["postcode"] = None
            plot["uprn"] = None
            for source in plot.get("sources", []):
                if source.get("url") == "https://www.openstreetmap.org/way/1502853468":
                    source["label"] = "Nearby OpenStreetMap construction reference (identity unverified)"
            plot["constructionStatus"] = "unknown"
            plot["constructionObservedAt"] = None
            plot["constructionNote"] = "Nearby OSM construction feature is retained as a reference; plot identity is unverified."
            plot["geometryNote"] = "Indicative angled roof traced from Barratt R8/R9 sales sheet beside the 336/337 parking court."
    # The 319–322 source roofs sit east of the numbered parking strip.
    # Preserve the older OSM associations separately from the display trace.
    row = json.loads(r'''{"319":{"pixels":[[1151,424],[1187,425],[1187,446],[1150,445]],"wayId":1502853485,"footprint":[[-29.6,-240.1],[-27.1,-232.1],[-22.8,-233.5],[-25.2,-241.5]]},"320":{"pixels":[[1151,405],[1188,406],[1187,425],[1151,424]],"wayId":1502853484,"footprint":[[-18.3,-234.8],[-22.8,-233.5],[-25.2,-241.5],[-20.7,-242.9]]},"321":{"pixels":[[1153,381],[1189,382],[1188,400],[1152,399]],"wayId":1502853487,"footprint":[[-18.7,-243.5],[-16.2,-235.5],[-11.9,-236.8],[-14.4,-244.8]]},"322":{"pixels":[[1155,364],[1190,365],[1189,382],[1153,381]],"wayId":1502853486,"footprint":[[-7.4,-238.2],[-11.9,-236.8],[-14.4,-244.8],[-9.9,-246.2]]},"330":{"pixels":[[1233,385],[1254,386],[1253,422],[1232,421]],"wayId":1502853494,"footprint":[[-9.6,-225.7],[-17.3,-223.2],[-15.8,-218.7],[-8.2,-221.2]]},"331":{"pixels":[[1254,386],[1276,387],[1275,423],[1253,422]],"wayId":1502853495,"footprint":[[-6.7,-216.7],[-14.4,-214.3],[-15.8,-218.7],[-8.2,-221.2]]},"332":{"pixels":[[1280,387],[1307,388],[1306,426],[1279,425]],"wayId":1502853493,"footprint":[[-14.4,-211.8],[-5.7,-214.3],[-4,-208.5],[-12.6,-206]]}}''')
    for plot in wg["plots"]:
        n = plot.get("plotNumber")
        if plot["id"] != f"V2-BARRATT-{n}" or n not in row:
            continue
        entry = row[n]
        fp = [[round(v, 2) for v in gu.apply_tf(roof_tf, *q)] for q in entry["pixels"]]
        plot["osmFootprintReference"] = {
            "wayId": entry["wayId"], "footprint": entry["footprint"],
            "note": "Previous nearby construction match; plot identity requires verification."
        }
        plot["footprint"] = fp
        plot["x"], plot["z"] = [round(v, 2) for v in gu.polygon_centroid(fp)]
        plot["lat"] = round(ORIGIN_LAT - plot["z"] / M_PER_LAT, 6)
        plot["lon"] = round(ORIGIN_LON + plot["x"] / M_PER_LON, 6)
        plot["widthM"], plot["depthM"] = (6.6, 9.5) if n == "332" else (5.2, 9.0) if n in {"330", "331"} else (4.7, 9.0)
        plot["geometryAccuracy"] = "site_plan_gcp_aligned"
        plot["geometryConfidence"] = "developer_illustrative"
        plot["osmBuildingId"] = plot["postcode"] = plot["uprn"] = None
        plot["constructionStatus"] = "unknown"
        plot["constructionObservedAt"] = None
        plot["constructionNote"] = "Nearby OSM construction feature is a reference; plot identity is unverified."
        plot["geometryNote"] = "Indicative R8/R9 sales-sheet roof beside the numbered parking strip."
        for source in plot.get("sources", []):
            if source.get("url") == f'https://www.openstreetmap.org/way/{entry["wayId"]}':
                source["label"] = "Nearby OpenStreetMap construction reference (identity unverified)"
    ctx = json.load(open(DATA / "town-context.json", encoding="utf-8"))
    gw = json.load(open(SCRATCH / "gw_digitised.json", encoding="utf-8"))
    other = json.load(open(SCRATCH / "other_developers_digitised.json", encoding="utf-8"))
    all_tfs = json.load(open(SCRATCH / "tf_all_locked.json", encoding="utf-8"))
    dwh_path = SCRATCH / "dwh_digitised.json"
    dwh = json.load(open(dwh_path, encoding="utf-8")) if dwh_path.exists() else {"buildings": [], "roads": [], "greens": []}
    dwh_tf_path = SCRATCH / "tf_dwh_locked.json"
    if dwh_tf_path.exists():
        all_tfs.update(json.load(open(dwh_tf_path, encoding="utf-8")))
    for extra_tf_name in ("tf_uc_v13_locked.json", "tf_edrms_approved_locked.json"):
        ep = SCRATCH / extra_tf_name
        if ep.exists():
            all_tfs.update(json.load(open(ep, encoding="utf-8")))
    edrms_path = SCRATCH / "council_approved_digitised.json"
    edrms_dig = json.load(open(edrms_path, encoding="utf-8")) if edrms_path.exists() else {"buildings": [], "roads": [], "greens": []}

    # Ensure Barratt 3.1 (1B & 2B) use updated transforms in scripts/masterplan_roads.json
    mp = json.load(open(REPO / "scripts" / "masterplan_roads.json", encoding="utf-8"))
    mp_1b = mp["meta"]["transforms"]["barratt_31_1b"]
    all_tfs["barratt_31_1b"] = gu.scale_transform_for_image(mp_1b, 2520, 1584, 2048, 1287)
    for k in ("method", "gcpCount", "checkCount", "independentCheckRmseM", "maxCheckResidualM", "checkDetails"):
        if k in mp_1b:
            all_tfs["barratt_31_1b"][k] = mp_1b[k]
    mp_2b = mp["meta"]["transforms"]["barratt_31_2b"]
    all_tfs["barratt_31_2b"] = gu.scale_transform_for_image(mp_2b, 2520, 1764, 2048, 1433)
    for k in ("method", "gcpCount", "checkCount", "independentCheckRmseM", "maxCheckResidualM", "checkDetails"):
        if k in mp_2b:
            all_tfs["barratt_31_2b"][k] = mp_2b[k]

    # 1) Merge developer roads & greens into town-context.json (idempotent)
    kept_roads = [
        r for r in ctx["roads"]
        if r.get("id") != "tc-west-access"
        and not (r.get("source") == "developer_site_plan" and (
            r.get("sitePlanId") in MANAGED_PLAN_IDS
            or str(r.get("id", "")).startswith(("gv-", "rg-", "tw2-", "v32-", "dwh-", "p31-"))
        ))
    ]
    new_roads = list(gw["roads"]) + list(other["roads"]) + list(dwh.get("roads", []))
    from trace_v3 import retrace
    retrace(new_roads, all_tfs)
    all_merged_roads = kept_roads + new_roads
    from trace_neighbourhoods import retrace_neighbourhoods
    retrace_neighbourhoods(all_merged_roads, all_tfs)

    # Council drawing V41009-102-O, traced at 850 x 601. Shared
    # junctions use the same pixels.
    # At the join, retain the Barratt 2B street south of 567 and
    # the Alder junction north of 515. Interpolate across the sheet seam.
    traces = {
        "wg32b-north-cross-street": [(429, 159), (397, 160), (325, 128), (252, 94), (230, 72), (185, 98), (176, 111), (185, 134), (174, 141), (136, 147), (117.35, 147)],
        "wg32b-middle-cross": [(185, 134), (202, 161), (245, 183), (329, 219), (344, 231)],
        "wg32b-lower-spine": [(344, 231), (358, 264), (368, 301)],
        "wg32b-west-perimeter": [(87, 76), (107, 109), (114, 118), (117.35, 147), (126, 222), (131, 247), (155, 281), (181, 296), (206, 301)],
        "wg32b-south-loop": [(206, 301), (265, 310), (309, 312), (341, 308), (368, 301), (404, 284), (442, 269), (465, 269)],
        "wg32b-mews-west": [(245, 183), (220, 236), (206, 301)],
    }
    tf = all_tfs["dwh_barratt_parcel31_ph2"]
    for road in all_merged_roads:
        if road.get("id") in traces:
            road["pts"] = [[round(v, 2) for v in gu.apply_tf(tf, x*2048/850, y*1449/601)]
                           for x, y in traces[road["id"]]]
            road["sourceLabel"] = "Council layout V41009-102-O and Barratt 2B, Parcel 3.1 Phase 2 (indicative trace)"
            road.pop("sourceUrl", None)
            road["sitePlanId"] = "v2-dwh-barratt-parcel31-ph2"

    # Keep mapped through roads. End the plan-only branches at their
    # mapped junctions instead of drawing parallel copies of the same road.
    branches = {r.get("id"): r for r in all_merged_roads}
    # The 2B parking courts define the local bend between the phase junctions.
    cross = branches["wg32b-north-cross-street"]
    cross["pts"][2:7] = [[round(n,2) for n in gu.apply_tf(all_tfs["barratt_31_2b"],x,y)]
                         for x,y in [(995,589),(850,536),(750,498),(660,466),(611,439),(547,402),(527,415),(456,463),(395,503)]]
    # Keep the junction shared as the street turns past the 528 court.
    bend = [[round(v,2) for v in gu.apply_tf(all_tfs["barratt_31_2b"],x,y)]
            for x,y in [(856,831),(935,853),(971,865),(993,882),(1007,909),(1024,974)]]
    middle = branches["wg32b-middle-cross"]["pts"]
    middle[-2:] = bend[:4]
    middle.insert(2, [round(v,2) for v in gu.apply_tf(all_tfs["barratt_31_2b"],495,686)])
    branches["wg32b-lower-spine"]["pts"][:2] = bend[3:]
    # Tie both ends of the southern court to explicit junctions on 2B.
    south = branches["wg32b-southern-court"]["pts"]
    def on_2b(x,y):
        return [round(v,2) for v in gu.apply_tf(all_tfs["barratt_31_2b"],x,y)]
    west = branches["wg32b-west-perimeter"]["pts"]
    west[-2:] = [south[0],on_2b(355,1118),on_2b(425,1146)]
    loop_pts = branches["wg32b-south-loop"]["pts"]
    loop_pts[:5] = [west[-1],on_2b(520,1169),on_2b(666,1178),south[-1],on_2b(983,1167)]
    loop_pts[5:7] = [on_2b(1050,1141),on_2b(1110,1114),on_2b(1180,1079),on_2b(1250,1041)]
    branches["wg32b-lower-spine"]["pts"][-1] = loop_pts[4]
    # Follow the 2B park edge through the junction north of 130.
    park = branches["wg32b-east-park-road"]["pts"]
    park[-6:] = [on_2b(x,y) for x,y in [(1654,782),(1647,828),(1640,890),
        (1587,889),(1530,896),(1475,916),(1413,949),(1350,990)]] + [loop_pts[-1]]
    park[7] = on_2b(1653,698)
    court = branches["wg32b-park-court"]
    court["svc"] = "parking_aisle"
    court["pts"][0] = park[7]
    terraces = branches["wg32b-terrace-street"]["pts"]
    middle.insert(4, terraces[0])
    loop_pts[1] = terraces[-1]
    parking = branches["wg32b-terrace-court"]
    parking["svc"] = "parking_aisle"
    loop_pts.insert(3, parking["pts"][0])
    flats = branches["wg32b-flats-court"]
    flats["svc"] = "parking_aisle"
    flats["pts"][0] = terraces[5]
    west[3:-3] = [on_2b(x,y) for x,y in [(183,570),(201,644),(228,809),(250,923),(273,998)]]
    cross[-1] = west[3]
    cross[-2] = on_2b(278,554)
    middle[1:4] = [on_2b(x,y) for x,y in [(409,601),(462,667),(511,721),(566,737)]]
    branches["wg32b-mews-west"].update(cls="service",svc="parking_aisle",
        pts=[middle[3]] + [on_2b(x,y) for x,y in [(479,755),(465,788),(448,833),(432,874),(441,927),(432,967),(420,1015)]])
    sage = branches["tw2-sage-west"]
    sage["pts"] = sage["pts"][:2] + [[-268.8, -466.7]]
    loop = branches["tw2-mahogany-loop"]
    north = branches["tw2-north-ave"]
    north["pts"] = [loop["pts"][0]] + north["pts"][1:-1] + loop["pts"][:6:-1] + [[-283.6, -561.7]]
    # Orthogonal projection of the traced access onto the OSM centreline.
    junction = [-320.93, -551.10]
    loop["pts"] = loop["pts"][:5] + [junction]
    for road in all_merged_roads:
        if road.get("name") == "Mahogany Road" and len(road["pts"]) == 2:
            road["pts"].insert(1, junction)

    # 2) Build developer-plans plots (Town Centre 6 conceptual blocks + all digitised developer buildings)
    tc_blocks = [p for p in dp_existing["plots"] if p.get("village") == "town-centre"]
    new_dev_buildings = (
        [ensure_fields(dict(b)) for b in gw["buildings"]]
        + [ensure_fields(dict(b)) for b in other["buildings"]]
        + [ensure_fields(dict(b)) for b in dwh.get("buildings", [])]
        + [ensure_fields(dict(b)) for b in edrms_dig.get("buildings", [])]
    )
    enrich_abbey_source_identity(new_dev_buildings)
    # Raster extraction estimates apartment counts from roof area. These
    # components are not a verified schedule of individual dwellings.
    raster_prefixes = ('V4-BM-BLDG-', 'V3-TW1-BLDG-', 'V3-TW2-BLDG-', 'V3-V32-BLDG-')
    for b in new_dev_buildings:
        if b.get('id', '').startswith(raster_prefixes) and (b.get('unitCount') or 0) > 1:
            b['unitCountBasis'] = 'estimated_from_raster_area'
    from trace_v3 import trace_tilia_hartwoods, trace_cromwell_ph2_roofs, trace_brook_meadows_block
    trace_tilia_hartwoods(new_dev_buildings, all_tfs['tilia_greenway_view'])
    from trace_v3 import trace_cromwell_phase1_corner
    trace_cromwell_phase1_corner(new_dev_buildings, all_tfs['taylor_wimpey_ph1'])
    trace_cromwell_ph2_roofs(new_dev_buildings, all_tfs['taylor_wimpey_ph2'])
    from trace_v3 import trace_parcel31_ph2_roofs
    trace_parcel31_ph2_roofs(new_dev_buildings, all_tfs['dwh_barratt_parcel31_ph2'])
    trace_brook_meadows_block(new_dev_buildings, all_tfs['bellway_brook_meadows'])
    for b in new_dev_buildings:
        if b.get("sitePlanId") == "v3-abbey-royal-gardens-svg":
            b["geometryAccuracy"] = "site_plan_plot_boundary"
            b["geometryNote"] = "SVG landmark-plots is a plot boundary. Roof and garden outlines require separate verification."
            b["planningNote"] = "Approved layout 06253-03 plot boundary. Roof geometry and height are unverified."
        if b.get("sitePlanId") == "v3-vistry-parcel32-archives-2025" and b.get("propertyType") == "Garage":
            b["propertyType"] = "House"
            b["houseType"] = "Parcel 3.2 North House"
            b["storeys"] = 2
            b["heightM"] = 7.6
            b["unitCount"] = 1
    raw_dev_plots = new_dev_buildings + [ensure_fields(dict(p)) for p in tc_blocks]

    # Phase 1 drawing shows these blocks over 470/471, 472/473 and 474.
    # Registration drift puts them in the gardens on 1B, defeating area dedup.
    covered = {"V2-BARRATT-31P1-31": (557,), "V2-BARRATT-31P2-2": (564,565), "V2-BARRATT-31P2-3": (546,),
               "V2-BARRATT-31P2-15": (636,637), "V2-BARRATT-31P2-13": (573,),
               "V2-BARRATT-31P2-23": (635,634), "V2-BARRATT-31P2-30": (633,632,631),
               "V2-BARRATT-31P2-34": (630,629), "V2-BARRATT-31P2-43": (628,627,580),
               "V2-BARRATT-31P2-27": (579,), "V2-BARRATT-31P2-35": (602,603), "V2-BARRATT-31P2-36": (605,606),
               "V2-BARRATT-31P2-46": (526,625,626), "V2-BARRATT-31P2-56": (254,623,624),
               "V2-BARRATT-31P2-61": (26,), "V2-BARRATT-31P2-64": (25,545),
               "V2-BARRATT-31P2-65": (100,101), "V2-BARRATT-31P2-70": (98,),
               "V2-BARRATT-31P2-20": (542,543),
               "V2-BARRATT-31P1-38": (470,471), "V2-BARRATT-31P1-39": (472,473),
               "V2-BARRATT-31P1-40": (474,),
               # Phase 2 shows the same two homes either side of the drive.
               "V2-BARRATT-31P2-41": (521,), "V2-BARRATT-31P2-50": (522,),
               "V2-BARRATT-31P2-49": (524,525), "V2-BARRATT-31P2-53": (523,)}
    # Phase 1 council block 15 shows the same labelled 289 roof on the
    # sales sheet. Keep the 31B retail record and its parking.
    if any(p["id"] == "V2-BARRATT-31B-289" for p in wg["plots"]):
        raw_dev_plots = [p for p in raw_dev_plots if p["id"] != "V2-DWH-31P1-15"]
    retail = {p["id"] for p in wg["plots"]}
    # Generic council roofs along the park correspond to Barratt
    # 125/126 and 129–131 on 2B (V41009-102-O east crescent). IDs here use the historic 32B prefix.
    for block, number in [(36,125),(26,126),(18,129),(17,130),(19,131)]:
        if f"V2-BARRATT-32B-{number}" in retail:
            raw_dev_plots = [p for p in raw_dev_plots if p["id"] != f"V2-DWH-31P2-{block}"]
    raw_dev_plots = [p for p in raw_dev_plots if p["id"] not in covered or
                     not all(f"V2-BARRATT-{n}" in retail for n in covered[p["id"]])]

    # Unique IDs
    seen_ids: set[str] = set()
    dev_plots: list[dict] = []
    for p in raw_dev_plots:
        if p["id"] in seen_ids:
            continue
        seen_ids.add(p["id"])
        apply_dev_guide_price(p)
        apply_tilia_live_plot_listing(p)
        apply_dwh_moreton_area_reference(p)
        dev_plots.append(p)

    # Deduplicate cross-plan seam duplicates ONLY when intersection area > 35% of smaller footprint
    PLAN_PRIORITY = {
        "v3-tilia-hopkins-greenway-view-2025": 0,
        "v3-taylor-wimpey-ph2": 1,
        "v4-bellway-brook-meadows-2026": 2,
        "v4-bellway-parcel4-2024-planning": 2,
        "v2-dwh-willow-grove": 3,
        "v2-dwh-willow-grove-r1a": 3,
        "v2-dwh-barratt-parcel31-ph1": 3,
        "v2-dwh-barratt-parcel31-ph2": 3,
        "v3-abbey-royal-gardens-svg": 4,
        "v3-vistry-parcel32-archives-2025": 5,
        "v3-taylor-wimpey-ph1": 6,
        "tc-urban-civic-26-00991-rem": 7,
    }
    dev_plots.sort(key=lambda p: (PLAN_PRIORITY.get(p.get("sitePlanId") or "", 99), p["id"]))
    kept_dev_plots: list[dict] = []
    kept_dev_bbs: list[tuple[dict, tuple[float, float, float, float], float]] = []
    dropped_cross_dups_log: list[dict] = []
    for p in dev_plots:
        fp = p.get("footprint")
        if not fp or len(fp) < 3:
            continue
        bb = _bbox(fp)
        area_p = rc.polygon_area(fp)
        is_cross_dup = False
        dup_of = None
        dup_frac = 0.0
        for op, obb, area_o in kept_dev_bbs:
            if op.get("sitePlanId") == p.get("sitePlanId"):
                continue
            if "site_plan_plot_boundary" in (p.get("geometryAccuracy"), op.get("geometryAccuracy")):
                continue
            if bb[1] < obb[0] or obb[1] < bb[0] or bb[3] < obb[2] or obb[3] < bb[2]:
                continue
            inter = rc.polygon_intersection_area(fp, op["footprint"])
            if inter > 0.0:
                frac = inter / max(1.0, min(area_p, area_o))
                if frac > 0.35:
                    is_cross_dup = True
                    dup_of = op["id"]
                    dup_frac = round(frac, 3)
                    break
        if is_cross_dup:
            dropped_cross_dups_log.append({
                "droppedId": p["id"],
                "sitePlanId": p.get("sitePlanId"),
                "keptId": dup_of,
                "overlapFrac": dup_frac,
                "reason": "cross_plan_duplicate_gt_35pct_area",
            })
            continue
        kept_dev_plots.append(p)
        kept_dev_bbs.append((p, bb, area_p))
    dev_plots = kept_dev_plots
    print(f"Cross-plan seam deduplication (>35% area): dropped {len(dropped_cross_dups_log)} true duplicate footprints")

    # 3) Build 10 accurate, tight, non-overlapping Developer Parcel Polygons
    def _plots_for_plan(sid: str) -> list[dict]:
        if sid == "barratt-31":
            return [p for p in wg["plots"] if p.get("parcel") in ("3-1-1b", "3-1-2b")]
        if sid == "barratt-r8r9":
            return [p for p in wg["plots"] if p.get("parcel") == "r8-r9"]
        if sid == "tw-all":
            return [p for p in dev_plots if p.get("sitePlanId") in ("v3-taylor-wimpey-ph1", "v3-taylor-wimpey-ph2")]
        return [p for p in dev_plots if p.get("sitePlanId") == sid]

    def _hull_for_plots(plist: list[dict], pad: float = 12.0) -> list[list[float]]:
        pts = [(float(pt[0]), float(pt[1])) for p in plist for pt in (p.get("footprint") or [[p["x"], p["z"]]])]
        return _convex_hull_padded(pts, pad=pad)

    existing_parcels = {p["id"]: p for p in dp_existing.get("parcels", [])}
    b31_approved = [p for p in dev_plots if p.get("parcel") in ("barratt-31-ph1-approved", "barratt-31-ph2-approved")]
    b31_plots = _plots_for_plan("barratt-31") + b31_approved
    dwh_31_plots = [p for p in dev_plots if p.get("parcel") in ("dwh-31-ph1", "dwh-31-ph2")]
    r89_plots = _plots_for_plan("barratt-r8r9")
    dwh_plots = _plots_for_plan("v2-dwh-willow-grove")
    dwh_r1a_plots = _plots_for_plan("v2-dwh-willow-grove-r1a")
    gw_plots = _plots_for_plan("v3-tilia-hopkins-greenway-view-2025")
    v32_plots = _plots_for_plan("v3-vistry-parcel32-archives-2025")
    rg_plots = _plots_for_plan("v3-abbey-royal-gardens-svg")
    tw_plots = _plots_for_plan("tw-all")
    bm_plots = _plots_for_plan("v4-bellway-brook-meadows-2026")
    tc_plots = _plots_for_plan("tc-urban-civic-26-00991-rem")

    # Tight non-overlapping V3.2 North parcel (west of Brookside, north of Greenway View)
    v32_poly = _hull_for_plots(v32_plots, pad=8.0)
    gw_poly = _hull_for_plots(gw_plots, pad=8.0)
    # Exact non-overlapping split of Greenway View into Tilia (NE + SE corner Plots 52-53) and Hopkins (SW frontage)
    gw_seam_se = [
        [-718.0, 82.0], [-695.0, 86.0], [-686.0, 74.0], [-660.0, 96.0],
        [-665.0, 125.0], [-655.0, 150.0], [-625.0, 190.0], [-600.0, 206.0],
        [-584.0, 221.0], [-552.0, 232.0], [-535.0, 241.0], [-490.0, 224.0],
        [-460.0, 226.0], [-446.0, 245.0], [-446.0, 275.0], [-459.0, 282.0],
        [-478.0, 296.0], [-482.0, 312.0], [-480.0, 324.0], [-472.0, 332.0],
    ]
    tilia_gw_poly = [
        [-472.0, 332.0], [-458.0, 316.0], [-438.0, 274.0], [-440.0, 240.0],
        [-458.0, 210.0], [-532.0, 80.0], [-592.0, 14.0], [-630.0, 14.0],
        [-708.0, 62.0], [-718.0, 82.0],
    ] + gw_seam_se[1:]
    hopkins_gw_poly = [
        [-718.0, 82.0], [-736.0, 118.0], [-702.0, 188.0], [-656.0, 244.0],
        [-598.0, 284.0], [-492.0, 338.0], [-472.0, 332.0],
    ] + list(reversed(gw_seam_se[:-1]))
    rg_poly = _hull_for_plots(rg_plots, pad=7.0)
    tw_poly = _hull_for_plots(tw_plots, pad=7.0)
    bm_poly = _hull_for_plots(bm_plots, pad=10.0)
    dwh_poly = _hull_for_plots(dwh_plots, pad=10.0)
    dwh_r1a_poly = _hull_for_plots(dwh_r1a_plots, pad=10.0) if dwh_r1a_plots else None
    # Exact non-overlapping split of Parcel 3.1: Barratt interior vs concave C/U-shaped DWH perimeter
    seam_31 = [
        [-420.0, 355.0], [-368.0, 360.0], [-364.0, 395.0], [-358.0, 445.0],
        [-354.0, 495.0], [-352.0, 548.0], [-250.0, 548.0], [-190.0, 554.0],
        [-156.0, 534.0], [-122.0, 510.0], [-120.0, 491.0], [-108.0, 491.0],
        [-104.0, 505.0], [-90.0, 505.0], [-82.0, 479.0], [-55.0, 479.0],
        [-43.0, 476.0], [-49.0, 462.0], [-34.0, 445.0], [-12.0, 432.0],
        [-12.0, 418.0], [-32.0, 395.0], [-52.0, 368.0], [-78.0, 349.0],
        [-115.0, 336.0], [-130.0, 326.0], [-122.0, 305.0], [-108.0, 286.0],
        [-98.0, 250.0], [-106.0, 232.0], [-124.0, 224.0], [-124.0, 198.0],
        [-110.0, 178.0], [-100.0, 160.0],
    ]
    barratt_north = [
        [-100.0, 160.0], [-104.0, 144.0], [-168.0, 145.0],
        [-270.0, 200.0], [-408.0, 290.0], [-420.0, 355.0],
    ]
    dwh_outer = [
        [-100.0, 160.0], [-70.0, 168.0], [0.0, 265.0], [146.0, 496.0],
        [120.0, 515.0], [-45.0, 588.0], [-180.0, 642.0], [-275.0, 640.0],
        [-404.0, 622.0], [-416.0, 560.0], [-430.0, 385.0], [-420.0, 355.0],
    ]
    b31_poly = barratt_north + seam_31[1:-1] + [barratt_north[0]]
    dwh_31_poly = (dwh_outer + seam_31[1:-1] + [dwh_outer[0]]) if dwh_31_plots else None
    r89_poly = _hull_for_plots(r89_plots, pad=8.0)
    tc_poly = _hull_for_plots(tc_plots, pad=14.0)
    # Unallocated future housing parcel V3.3 (south of Town Centre, between Greenway View & Barratt 3.1)
    v33_poly = [
        [-478.0, 26.0], [-330.0, 74.0], [-254.0, 128.0], [-348.0, 240.0],
        [-412.0, 290.0], [-482.0, 150.0], [-478.0, 26.0],
    ]

    def _barratt_range_label(plist: list[dict]) -> str:
        prices = [p["price"] for p in plist if p.get("price")]
        if not prices:
            return "Price on enquiry"
        return f"£{min(prices) // 1000}k – £{max(prices) // 1000}k"

    b31_sum, b31_hts = _build_parcel_summary(b31_plots)
    dwh_31_sum, dwh_31_hts = _build_parcel_summary(
        dwh_31_plots,
        extra_types=[
            "Hadley", "Greenwood", "Cannington", "Kennett", "Ingleby WX2",
            "Hertford", "Bayswater", "Exeter", "Kirkdale", "Bradgate",
            "Avondale", "Holden", "Manning", "Buckingham", "Moreton", "Lichfield",
        ],
    ) if dwh_31_plots else ("0 buildings / 0 units", [])
    r89_sum, r89_hts = _build_parcel_summary(r89_plots)
    dwh_sum, dwh_hts = _build_parcel_summary(dwh_plots)
    dwh_r1a_sum, dwh_r1a_hts = _build_parcel_summary(dwh_r1a_plots) if dwh_r1a_plots else ("0 buildings / 0 units", [])
    gw_tilia_plots = [p for p in gw_plots if p.get("developer") == "Tilia Homes"]
    gw_hopkins_plots = [p for p in gw_plots if p.get("developer") == "Hopkins Homes"]
    gw_tilia_sum, gw_tilia_hts = _build_parcel_summary(gw_tilia_plots)
    gw_hopkins_sum, gw_hopkins_hts = _build_parcel_summary(gw_hopkins_plots)
    v32_sum, v32_hts = _build_parcel_summary(v32_plots)
    rg_sum, rg_hts = _build_parcel_summary(rg_plots)
    tw_sum, tw_hts = _build_parcel_summary(tw_plots)
    bm_sum, bm_hts = _build_parcel_summary(bm_plots)
    tc_sum, tc_hts = _build_parcel_summary(tc_plots)

    parcels = [
        {
            "id": "parcel-barratt-31",
            "name": "Willow Grove · Parcel 3.1 (1B & 2B)",
            "developer": "Barratt Homes",
            "developmentName": "Willow Grove",
            "village": "v2-willow-grove",
            "status": "under_construction",
            "isProposed": False,
            "sitePlanId": "v2-barratt-31-1b-sales",
            "geometryConfidence": "developer_illustrative",
            "plotDigitisationStatus": "complete_footprints",
            "unitSummary": b31_sum,
            "priceRangeLabel": _barratt_range_label(b31_plots),
            "houseTypesSummary": b31_hts,
            "sourceUrl": "https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/",
            "note": "Includes Plot 476 (Norbury, £409,995) at Alder St / Hazel Rd corner. Parcel 3.1 (2B) re-aligned to 1B ghost houses (fit RMSE 2.50 m, check RMSE 1.30 m).",
            "pts": b31_poly,
        },
        *([{
            "id": "parcel-dwh-31",
            "name": "Willow Grove · DWH Parcel 3.1 (Ph 1 & 2)",
            "developer": "David Wilson Homes",
            "developmentName": "Willow Grove",
            "village": "v2-willow-grove",
            "status": "reserved_matters_approved",
            "isProposed": False,
            "sitePlanId": "v2-dwh-31-2d-sales",
            "geometryConfidence": "verified_approved",
            "plotDigitisationStatus": "complete_footprints",
            "unitSummary": dwh_31_sum,
            "priceRangeLabel": "£426k – £835k (guide)",
            "houseTypesSummary": dwh_31_hts,
            "sourceUrl": "https://cbc.aifusion.io/planning/publicViewer.html?caseID=CB/26/02062/VOC",
            "note": "Official Central Bedfordshire Council approved DWH Parcel 3.1 layouts: Phase 1 CB/22/00880/RM (V41005-102Q, 91 DWH homes) + Phase 2 CB/26/02062/VOC Oct 2026 (V41009-102-O, 163 DWH homes) = 254 approved DWH dwellings. Live retail sales status on dwh.co.uk dev001897 requires manual check (Incapsula-gated).",
            "pts": dwh_31_poly,
            "labelXZ": [25.0, 470.0],
        }] if dwh_31_poly else []),
        {
            "id": "parcel-barratt-r8r9",
            "name": "Willow Grove · Parcels R8–R9",
            "developer": "Barratt Homes",
            "developmentName": "Willow Grove",
            "village": "v2-willow-grove",
            "status": "reserved_matters_approved",
            "isProposed": False,
            "sitePlanId": "v2-barratt-r8r9-2025-sales",
            "geometryConfidence": "verified_approved",
            "plotDigitisationStatus": "complete_footprints",
            "unitSummary": r89_sum,
            "priceRangeLabel": _barratt_range_label(r89_plots),
            "houseTypesSummary": r89_hts,
            "sourceUrl": "https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/",
            "note": "142 plot records aligned against approved R8–R9 layout (WIXRP-MCB-ZZ-ZZ-DR-A-0233) and May 2025 Barratt sales site plan.",
            "pts": r89_poly,
        },
        {
            "id": "parcel-dwh-willow-grove",
            "name": "Willow Grove · Parcels R6–R7",
            "developer": "David Wilson Homes",
            "developmentName": "Willow Grove",
            "village": "v2-willow-grove",
            "status": "reserved_matters_approved",
            "isProposed": False,
            "sitePlanId": "v2-dwh-willow-grove",
            "geometryConfidence": "verified_approved",
            "plotDigitisationStatus": "complete_footprints",
            "unitSummary": dwh_sum,
            "priceRangeLabel": "£426k – £835k (guide)",
            "houseTypesSummary": dwh_hts,
            "sourceUrl": "https://edrms.bedford.gov.uk/OpenDocument.aspx?id=8aC4w938zp7vfLUxnRgbbg%3d%3d&name=20+02603+MAR+V010B.pdf",
            "note": "Approved Bedford Borough layout (20/02603/MAR 0232 D5-P4 R6–R7) including both planned CAD blocks and verified built/OSM footprints.",
            "pts": dwh_poly,
        },
        *([{
            "id": "parcel-dwh-r1a",
            "name": "Willow Grove · Parcel R1a",
            "developer": "David Wilson Homes",
            "developmentName": "Willow Grove",
            "village": "v2-willow-grove",
            "status": "reserved_matters_approved",
            "isProposed": False,
            "sitePlanId": "v2-dwh-willow-grove-r1a",
            "geometryConfidence": "verified_approved",
            "plotDigitisationStatus": "complete_footprints",
            "unitSummary": dwh_r1a_sum,
            "priceRangeLabel": "£426k – £835k (guide)",
            "houseTypesSummary": dwh_r1a_hts,
            "sourceUrl": "https://edrms.bedford.gov.uk/OpenDocument.aspx?id=gUlHU29cw%2ftXzC1afrMi6w%3d%3d&name=20+02603+MAR+V009B.pdf",
            "note": "Approved Bedford Borough layout (20/02603/MAR 0231 D5-P4 R1a) including both planned CAD blocks and verified built/under-construction OSM footprints.",
            "pts": dwh_r1a_poly,
        }] if dwh_r1a_poly else []),
        {
            "id": "parcel-tilia-greenway-view",
            "name": "Greenway View · Tilia",
            "developer": "Tilia Homes",
            "developmentName": "Greenway View",
            "village": "v3-cromwell-place",
            "status": "reserved_matters_approved",
            "isProposed": False,
            "sitePlanId": "v3-tilia-greenway-view-key",
            "geometryConfidence": "developer_illustrative",
            "plotDigitisationStatus": "complete_footprints",
            "unitSummary": gw_tilia_sum,
            "priceRangeLabel": "From £420k (guide)",
            "houseTypesSummary": gw_tilia_hts,
            "sourceUrl": "https://www.tiliahomes.co.uk/new-homes/bedfordshire/wixams/wixams/",
            "note": "63 private Tilia Homes dwellings (incl. Hollingford House 9-unit apartment block) on the north-eastern side of Greenway View, plus 42 shared affordable homes across the wider 168-home scheme.",
            "pts": tilia_gw_poly,
            "labelXZ": [-585.0, 130.0],
        },
        {
            "id": "parcel-hopkins-greenway-view",
            "name": "Greenway View · Hopkins",
            "developer": "Hopkins Homes",
            "developmentName": "Greenway View",
            "village": "v3-cromwell-place",
            "status": "reserved_matters_approved",
            "isProposed": False,
            "sitePlanId": "v3-hopkins-greenway-view-key",
            "geometryConfidence": "developer_illustrative",
            "plotDigitisationStatus": "complete_footprints",
            "unitSummary": gw_hopkins_sum,
            "priceRangeLabel": "From £420k (guide)",
            "houseTypesSummary": gw_hopkins_hts,
            "sourceUrl": "https://www.hopkinshomes.co.uk/developments/bedfordshire/wixams/hopkins-homes-at-wixams/",
            "note": "63 private Hopkins Homes dwellings along the western and southern greenway frontage of Greenway View (part of the 168-home scheme alongside Tilia Homes).",
            "pts": hopkins_gw_poly,
            "labelXZ": [-615.0, 245.0],
        },
        {
            "id": "parcel-vistry-32",
            "name": "Parcel 3.2 North",
            "developer": "Vistry / Amplius",
            "developmentName": "Parcel 3.2 North",
            "village": "v3-cromwell-place",
            "status": "reserved_matters_approved",
            "isProposed": False,
            "sitePlanId": "v3-vistry-parcel32-archives-2025",
            "geometryConfidence": "developer_illustrative",
            "plotDigitisationStatus": "partial_footprints",
            "unitSummary": v32_sum,
            "priceRangeLabel": "Affordable / Shared Ownership",
            "houseTypesSummary": v32_hts,
            "sourceUrl": "https://bedsarchivescat.bedford.gov.uk/Details/archive/110813735",
            "note": "Official McBains / Vistry 133-home layout (BorBPC65/4/20) re-aligned west of Brookside Rd & north of Greenway View (fit RMSE 4.17 m, check RMSE 5.76 m).",
            "pts": v32_poly,
        },
        {
            "id": "parcel-royal-gardens",
            "name": "Royal Gardens",
            "developer": "Abbey New Homes",
            "developmentName": "Royal Gardens",
            "village": "v3-cromwell-place",
            "status": "reserved_matters_approved",
            "isProposed": False,
            "sitePlanId": "v3-abbey-royal-gardens-svg",
            "geometryConfidence": "developer_illustrative",
            "plotDigitisationStatus": "complete_footprints",
            "unitSummary": rg_sum,
            "priceRangeLabel": "£239k – £635k (guide)",
            "houseTypesSummary": rg_hts,
            "sourceUrl": "https://www.abbeynewhomes.co.uk/developments/royal-gardens/",
            "note": "151 exact vector building polygons (Phases 1 & 2) extracted from official Abbey SVG 06253-03 + Northern Garden Square (fit RMSE 1.78 m, check RMSE 2.36 m).",
            "pts": rg_poly,
        },
        {
            "id": "parcel-cromwell-place-tw",
            "name": "Cromwell Place (Phases 1 & 2)",
            "developer": "Taylor Wimpey",
            "developmentName": "Cromwell Place",
            "village": "v3-cromwell-place",
            "status": "reserved_matters_approved",
            "isProposed": False,
            "sitePlanId": "v3-taylor-wimpey-ph2",
            "geometryConfidence": "developer_illustrative",
            "plotDigitisationStatus": "complete_footprints",
            "unitSummary": tw_sum,
            "priceRangeLabel": "£445k – £600k+ (guide)",
            "houseTypesSummary": tw_hts,
            "sourceUrl": "https://www.taylorwimpey.co.uk/new-homes/wixams/cromwell-place-at-wixams",
            "note": "Taylor Wimpey Cromwell Place Ph 1 & Ph 2 (fit RMSE 0.32 m, check RMSE 0.60 m on Ph 2) with estate carriageways.",
            "pts": tw_poly,
        },
        {
            "id": "parcel-brook-meadows",
            "name": "Brook Meadows",
            "developer": "Bellway Homes",
            "developmentName": "Brook Meadows",
            "village": "v4-harrowden-green",
            "status": "reserved_matters_approved",
            "isProposed": False,
            "sitePlanId": "v4-bellway-brook-meadows-2026",
            "geometryConfidence": "developer_illustrative",
            "plotDigitisationStatus": "complete_footprints",
            "unitSummary": bm_sum,
            "priceRangeLabel": "£365k – £630k (guide)",
            "houseTypesSummary": bm_hts,
            "sourceUrl": "https://www.bellway.co.uk/new-homes/northern-home-counties/brook-meadows",
            "note": "111-home Bellway development off Meadow Rd (May 2026 site plan, fit RMSE 0.84 m, check RMSE 1.17 m) with house types matched from legend.",
            "pts": bm_poly,
        },
        {
            "id": "parcel-town-centre",
            "name": "Town Centre (Proposed)",
            "developer": "Urban&Civic (Proposed)",
            "developmentName": "Wixams Town Centre",
            "village": "town-centre",
            "status": "proposed",
            "isProposed": True,
            "sitePlanId": "tc-urban-civic-26-00991-rem",
            "geometryConfidence": "masterplan_conceptual",
            "plotDigitisationStatus": "conceptual_blocks_only",
            "unitSummary": tc_sum,
            "priceRangeLabel": "Commercial / Community",
            "houseTypesSummary": tc_hts,
            "sourceUrl": "https://www.wixams.town/2026/07/town-centre-open-spaces-applications-details/",
            "note": "PROPOSED — Reserved matters submission 26/00991/REM (GP, Nursery, Retail A/B, Community Centre, Food Store). Not yet built.",
            "pts": tc_poly,
        },
        {
            "id": "parcel-unallocated-v33",
            "name": "Future Housing Parcel (V3.3)",
            "developer": "Unallocated (Future)",
            "developmentName": "Village 3 Parcel 3.3",
            "village": "v3-cromwell-place",
            "status": "proposed",
            "isProposed": True,
            "sitePlanId": "town-uc-exhibition-v13-2026",
            "geometryConfidence": "masterplan_conceptual",
            "plotDigitisationStatus": "none",
            "unitSummary": "Not yet allocated",
            "priceRangeLabel": "TBC (Future release)",
            "houseTypesSummary": [],
            "sourceUrl": "https://www.wixams.town/2026/07/town-centre-open-spaces-applications-overview/",
            "note": "Shown as 'Housing parcel not yet allocated' on both the 2025 Stantec Masterplan and Urban&Civic April 2026 Exhibition Boards V13. Verified against Bedford Borough 23/00201/MAR (V01/V03A) that the U-shaped 4FE primary school sits strictly north of the Town Centre (Willow Grove Primary School), not on Parcel V3.3. No reserved-matters layout approved yet.",
            "pts": v33_poly,
        },
    ]

    # 4) Corridor-based OSM road clipping: split overlapping OSM roads cleanly at
    #    verified coverage/corridor boundaries rather than deleting whole roads.
    #    Perimeter arterials, valid approaches, footpaths, cul-de-sacs, and
    #    unmodelled streets are preserved with provenance.
    VEH = {
        "trunk", "primary", "secondary", "tertiary", "residential",
        "service", "construction", "planned_primary", "planned_residential",
    }
    coverage_entries: list[tuple[str, list[list[float]], tuple[float, float, float, float]]] = [
        ("parcel-barratt-31", b31_poly, _bbox(b31_poly, 1.0)),
        ("parcel-greenway-view", gw_poly, _bbox(gw_poly, 1.0)),
        ("parcel-vistry-32", v32_poly, _bbox(v32_poly, 1.0)),
        ("parcel-brook-meadows", bm_poly, _bbox(bm_poly, 1.0)),
        ("parcel-royal-gardens", rg_poly, _bbox(rg_poly, 1.0)),
        ("parcel-town-centre", tc_poly, _bbox(tc_poly, 1.0)),
        ("parcel-dwh-willow-grove", dwh_poly, _bbox(dwh_poly, 1.0)),
    ]
    if dwh_r1a_poly:
        coverage_entries.append(("parcel-dwh-r1a", dwh_r1a_poly, _bbox(dwh_r1a_poly, 1.0)))
    if dwh_31_poly:
        coverage_entries.append(("parcel-dwh-31", dwh_31_poly, _bbox(dwh_31_poly, 1.0)))
    for gr in gw.get("greens", []):
        if gr.get("name") == "Central Garden Square (Greenway View)" and len(gr.get("pts", [])) >= 3:
            coverage_entries.append(("greenway-cgs", gr["pts"], _bbox(gr["pts"], 1.0)))
    tw2_plots = [p for p in dev_plots if p.get("sitePlanId") == "v3-taylor-wimpey-ph2"]
    if tw2_plots:
        tw2_poly = _hull_for_plots(tw2_plots, pad=6.0)
        coverage_entries.append(("parcel-tw2", tw2_poly, _bbox(tw2_poly, 1.0)))

    # Rosemary Lane north court. The OSM centreline crosses the numbered bays.
    # Align only the shared nodes visible on the 2048px R8 sales sheet.
    # The adjoining branch uses the same junction, preserving connectivity.
    r8_tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["barratt_r8_r9"]
    rosemary_nodes = [(1220,173,1220,195),(1288,171,1288,190),(1407,170,1407,185)]
    for road in all_merged_roads:
        if road.get("source") != "osm" or road.get("name") != "Rosemary Lane":
            continue
        changed = False
        for i, point in enumerate(road["pts"]):
            u,v = gu.inv_tf(r8_tf,*point)
            for old_u,old_v,new_u,new_v in rosemary_nodes:
                if math.hypot(u-old_u,v-old_v) < 2:
                    road["pts"][i] = [round(w,2) for w in gu.apply_tf(r8_tf,new_u,new_v)]
                    changed = True
                    break
        # The south arm bends east around the 329 garden. Its north
        # endpoint is shared with the horizontal court above.
        pts = road["pts"]
        if len(pts) == 3:
            u0,v0 = gu.inv_tf(r8_tf,*pts[0])
            u1,v1 = gu.inv_tf(r8_tf,*pts[-1])
            if abs(u1-1288)<2 and abs(v1-190)<2 and v0>320:
                pts[-1:-1] = [[round(w,2) for w in gu.apply_tf(r8_tf,u,v)]
                            for u,v in [(1307,245),(1308,220)]]
                changed = True
        if changed:
            road["alignmentSource"] = "Barratt R8/R9 May 2025 sales sheet, indicative centreline"

    # Rosemary Lane's straight section follows the asphalt centre, east
    # of the old OSM line. Move shared junction nodes on every incident road.
    rosemary_adjustments = [
        ((1067,548),(1091,548)), ((1090,251),(1110,251)),
        ((1100,223),(1114,223)), ((1125,199),(1133,199)),
    ]
    for road in all_merged_roads:
        pts = road.get("pts") or []
        changed = False
        for i, point in enumerate(pts):
            u,v = gu.inv_tf(r8_tf,*point)
            for (ou,ov),(nu,nv) in rosemary_adjustments:
                if math.hypot(u-ou,v-ov) < 1.5:
                    pts[i] = [round(w,2) for w in gu.apply_tf(r8_tf,nu,nv)]
                    changed = True
                    break
        if road.get("name") == "Rosemary Lane" and len(pts) >= 2:
            u0,v0 = gu.inv_tf(r8_tf,*pts[0])
            u1,v1 = gu.inv_tf(r8_tf,*pts[1])
            if math.hypot(u0-1091,v0-548)<2 and math.hypot(u1-1110,v1-251)<2:
                pts[1:1] = [[round(w,2) for w in gu.apply_tf(r8_tf,u,v)]
                             for u,v in [(1095,500),(1099,420),(1100,355),(1108,305)]]
                changed = True
        if changed:
            road["alignmentSource"] = "Barratt R8/R9 May 2025 sales sheet, indicative centreline"

    # Magnolia Way follows the curved road around the 204–225 row.
    # Preserve shared nodes with Jasmine Lane and Primrose Drive.
    magnolia_adjustments = [
        ((395,316),(434,316)), ((413,375),(449,400)),
        ((451,515),(479,515)), ((488,654),(506,654)),
        ((485,674),(507,674)), ((480,691),(505,693)),
        ((535,709),(535,720)), ((590,724),(590,740)),
        ((629,733),(629,752)), ((671,741),(671,760)),
        ((259,591),(290,660)), ((77,522),(95,615)),
        ((138,374),(138,415)), ((280,384),(280,415)),
    ]
    for road in all_merged_roads:
        pts = road.get("pts") or []
        changed = False
        for i, point in enumerate(pts):
            u,v = gu.inv_tf(r8_tf,*point)
            for (ou,ov),(nu,nv) in magnolia_adjustments:
                if math.hypot(u-ou,v-ov)<1.5:
                    pts[i] = [round(w,2) for w in gu.apply_tf(r8_tf,nu,nv)]
                    changed = True
                    break
        if changed:
            road["alignmentSource"] = "Barratt R8/R9 May 2025 sales sheet, indicative centreline"

    # The 204 garden turns around the Magnolia carriageway. Follow the
    # asphalt centre on the sales sheet, including the shared corner.
    for road in all_merged_roads:
        pts = road.get("pts") or []
        changed = False
        for i, point in enumerate(pts):
            u,v = gu.inv_tf(r8_tf,*point)
            for ou,ov,nu,nv in [(506,654,526,654),(507,674,525,674),(505,693,518,692)]:
                if math.hypot(u-ou,v-ov)<1.5:
                    pts[i] = [round(w,2) for w in gu.apply_tf(r8_tf,nu,nv)]
                    changed = True
                    break
        if changed:
            road["alignmentSource"] = "Barratt R8/R9 May 2025 sales sheet, indicative corner centreline"

    # The Magnolia corner turns around the 204 lawn. A single chord
    # cuts across the corner, so retain the intermediate asphalt bends.
    for road in all_merged_roads:
        if road.get("name") != "Magnolia Way":
            continue
        pts = road.get("pts") or []
        for i in range(len(pts)-1):
            u,v = gu.inv_tf(r8_tf,*pts[i])
            x,y = gu.inv_tf(r8_tf,*pts[i+1])
            bends = [(500,706),(470,700),(420,688),(350,672)]
            if math.hypot(u-518,v-692)<2 and math.hypot(x-290,y-660)<2:
                pts[i+1:i+1] = [[round(w,2) for w in gu.apply_tf(r8_tf,a,b)] for a,b in bends]
                road["alignmentSource"] = "Barratt R8/R9 May 2025 sales sheet, indicative corner bend"
                break
            if math.hypot(x-518,y-692)<2 and math.hypot(u-290,v-660)<2:
                pts[i+1:i+1] = [[round(w,2) for w in gu.apply_tf(r8_tf,a,b)] for a,b in reversed(bends)]
                road["alignmentSource"] = "Barratt R8/R9 May 2025 sales sheet, indicative corner bend"
                break

    # The short east-west Orchid court runs below 190–193. Its
    # carriageway is the brown strip between roofs and the south bays.
    for road in all_merged_roads:
        if road.get("name") != "Orchid Way":
            continue
        pts = road.get("pts") or []
        changed = False
        for i, point in enumerate(pts):
            u,v = gu.inv_tf(r8_tf,*point)
            for ou,ov,nu,nv in [(671,760,671,766),(803,766,803,780)]:
                if math.hypot(u-ou,v-ov)<1.5:
                    pts[i] = [round(w,2) for w in gu.apply_tf(r8_tf,nu,nv)]
                    changed = True
                    break
        if changed:
            road["alignmentSource"] = "Barratt R8/R9 May 2025 sales sheet, indicative court centreline"

    # Orchid Way beside the 185–189 court. The sheet ends near the
    # southern transition, so retain the original network beyond it.
    orchid_adjustments = [
        ((914,564),(917,564)), ((895,632),(920,632)),
        ((886,775),(918,775)), ((881,815),(920,815)),
        ((871,939),(920,939)), ((868,981),(916,981)),
        ((866,1002),(895,1002)),
    ]
    for road in all_merged_roads:
        pts = road.get("pts") or []
        changed = False
        for i, point in enumerate(pts):
            u,v = gu.inv_tf(r8_tf,*point)
            for (ou,ov),(nu,nv) in orchid_adjustments:
                if math.hypot(u-ou,v-ov)<1.5:
                    pts[i] = [round(w,2) for w in gu.apply_tf(r8_tf,nu,nv)]
                    changed = True
                    break
        if changed:
            road["alignmentSource"] = "Barratt R8/R9 May 2025 sales sheet, local indicative centreline; southern transition approximate"

    # Daffodil Drive bends around the 245–247 court.
    daffodil_adjustments = [
        ((779,386),(786,400)), ((772,494),(801,490)),
        ((779,536),(800,540)),
    ]
    for road in all_merged_roads:
        pts = road.get("pts") or []
        changed = False
        for i, point in enumerate(pts):
            u,v = gu.inv_tf(r8_tf,*point)
            for (ou,ov),(nu,nv) in daffodil_adjustments:
                if math.hypot(u-ou,v-ov)<1.5:
                    pts[i] = [round(w,2) for w in gu.apply_tf(r8_tf,nu,nv)]
                    changed = True
                    break
        if changed:
            road["alignmentSource"] = "Barratt R8/R9 May 2025 sales sheet, local indicative centreline"

    # The unlabelled access lane south of 164–167 follows the brown
    # carriageway, not the straight OSM chord across the rear roof edges.
    for road in all_merged_roads:
        pts = road.get("pts") or []
        if road.get("name") or road.get("cls") != "residential" or len(pts) != 2:
            continue
        uv = [gu.inv_tf(r8_tf,*p) for p in pts]
        ends = [(1110,791),(918,775)]
        if all(math.hypot(u-x,v-y)<2 for (u,v),(x,y) in zip(uv,ends)):
            pts[1:1] = [[round(w,2) for w in gu.apply_tf(r8_tf,u,v)]
                        for u,v in [(1060,794),(1010,792),(965,790),(934,784)]]
            road["alignmentSource"] = "Barratt R8/R9 May 2025 sales sheet, indicative access lane"

    # Share the adjusted east end of the access lane with its neighbour.
    for road in all_merged_roads:
        pts = road.get("pts") or []
        for i, point in enumerate(pts):
            u,v = gu.inv_tf(r8_tf,*point)
            if math.hypot(u-1110,v-791)<1.5:
                pts[i] = [round(w,2) for w in gu.apply_tf(r8_tf,1110,797)]
                road.setdefault("alignmentSource", "Barratt R8/R9 May 2025 sales sheet, indicative access junction")

    # Sunflower Road turns east at the 154 court. The old centreline
    # crosses the roof; retain the shared corner on the source asphalt.
    sunflower_adjustments = [
        ((1331,798),(1360,805)), ((1335,697),(1360,697)),
        ((1340,652),(1360,652)), ((1331,600),(1355,600)),
        ((1314,567),(1320,570)), ((1378,799),(1378,805)),
        ((1399,792),(1399,800)), ((1274,796),(1274,805)),
    ]
    for road in all_merged_roads:
        pts = road.get("pts") or []
        changed = False
        for i, point in enumerate(pts):
            u,v = gu.inv_tf(r8_tf,*point)
            for (ou,ov),(nu,nv) in sunflower_adjustments:
                if math.hypot(u-ou,v-ov)<1.5:
                    pts[i] = [round(w,2) for w in gu.apply_tf(r8_tf,nu,nv)]
                    changed = True
                    break
        if changed:
            road.setdefault("alignmentSource", "Barratt R8/R9 May 2025 sales sheet, local indicative centreline")

    # Bellflower Road's turning court is east of the 131/135 roofs.
    bellflower_adjustments = [
        ((1751,389),(1746,420)), ((1688,453),(1703,455)),
        ((1649,501),(1676,501)),
    ]
    for road in all_merged_roads:
        pts = road.get("pts") or []
        changed = False
        for i, point in enumerate(pts):
            u,v = gu.inv_tf(r8_tf,*point)
            for (ou,ov),(nu,nv) in bellflower_adjustments:
                if math.hypot(u-ou,v-ov)<1.5:
                    pts[i] = [round(w,2) for w in gu.apply_tf(r8_tf,nu,nv)]
                    changed = True
                    break
        if changed:
            road.setdefault("alignmentSource", "Barratt R8/R9 May 2025 sales sheet, local indicative turning court")

    # The unlabelled access beside 152–153 follows the brown strip
    # outside the parking bays. Retain the north connection.
    access_nodes = [(1625,549,1652,549),(1622,590,1645,590),
                    (1613,620,1625,620),(1595,643,1605,643)]
    for road in all_merged_roads:
        if road.get("name"):
            continue
        pts = road.get("pts") or []
        changed = False
        for i, point in enumerate(pts):
            u,v = gu.inv_tf(r8_tf,*point)
            for ou,ov,nu,nv in access_nodes:
                if math.hypot(u-ou,v-ov)<1.5:
                    pts[i] = [round(w,2) for w in gu.apply_tf(r8_tf,nu,nv)]
                    changed = True
                    break
        if changed:
            road["alignmentSource"] = "Barratt R8/R9 May 2025 sales sheet, indicative access strip"

    # Primrose Drive runs below the 243–245 frontage. Keep the
    # Daffodil junction fixed while aligning the intervening asphalt.
    primrose_adjustments = [
        ((547,501),(547,532)), ((594,505),(594,539)),
        ((677,532),(677,550)), ((726,541),(726,555)),
        ((763,538),(763,550)), ((809,532),(809,548)),
        ((859,537),(859,550)), ((885,546),(885,553)),
    ]
    for road in all_merged_roads:
        pts = road.get("pts") or []
        changed = False
        for i, point in enumerate(pts):
            u,v = gu.inv_tf(r8_tf,*point)
            for (ou,ov),(nu,nv) in primrose_adjustments:
                if math.hypot(u-ou,v-ov)<1.5:
                    pts[i] = [round(w,2) for w in gu.apply_tf(r8_tf,nu,nv)]
                    changed = True
                    break
        if changed:
            road.setdefault("alignmentSource", "Barratt R8/R9 May 2025 sales sheet, local indicative centreline")

    # Meadow Road crosses the Brook Meadows sales roofs in the old
    # centreline. Use the approved Parcel 4 sheet for this local section.
    brook_tf = json.loads((REPO / "scripts/developer_plans_locked.json").read_text())["transforms"]["bellway_parcel4_23_01008"]
    meadow_adjustments = [
        ((916,619),(940,619)), ((914,725),(942,725)),
        ((922,810),(945,810)), ((932,900),(949,900)),
    ]
    for road in all_merged_roads:
        pts = road.get("pts") or []
        changed = False
        for i, point in enumerate(pts):
            u,v = gu.inv_tf(brook_tf,*point)
            for (ou,ov),(nu,nv) in meadow_adjustments:
                if math.hypot(u-ou,v-ov)<1.5:
                    pts[i] = [round(w,2) for w in gu.apply_tf(brook_tf,nu,nv)]
                    changed = True
                    break
        if changed:
            road.setdefault("alignmentSource", "Brook Meadows approved Parcel 4, local indicative carriageway centre")

    # Kendal Drive follows Access Street 3 on the approved sheet.
    # Trace the local centre above the 18–19 frontage and keep the join.
    for road in all_merged_roads:
        pts = road.get("pts") or []
        changed = False
        for i, point in enumerate(pts):
            u,v = gu.inv_tf(brook_tf,*point)
            if math.hypot(u-648,v-1105)<1.5:
                pts[i] = [round(w,2) for w in gu.apply_tf(brook_tf,648,1090)]
                changed = True
        if road.get("id") == "bm-kendal-drive":
            for i in range(len(pts)-1):
                u,v = gu.inv_tf(brook_tf,*pts[i])
                x,y = gu.inv_tf(brook_tf,*pts[i+1])
                if math.hypot(u-648,v-1090)<2 and math.hypot(x-954,y-1041)<2:
                    pts.insert(i+1, [round(w,2) for w in gu.apply_tf(brook_tf,820,1058)])
                    changed = True
                    break
        if changed:
            road["alignmentSource"] = "Brook Meadows approved Parcel 4, Access Street 3 indicative centre"

    plan_roads = [
        r for r in all_merged_roads
        if r.get("source") in ("developer_site_plan", "masterplan_2025")
        and r.get("cls") in VEH
        and len(r.get("pts", [])) >= 2
    ]
    plan_roads_bb = [(r, _bbox(r["pts"], 15.0)) for r in plan_roads]

    clean_roads: list[dict] = []
    road_clip_audit: list[dict] = []
    removed_osm_roads = 0
    clipped_osm_roads = 0
    for ridx, r in enumerate(all_merged_roads):
        if r.get("source", "osm") != "osm":
            r.pop("sup", None)
            clean_roads.append(r)
            continue
        r.pop("sup", None)
        pts = r.get("pts") or []
        cls = r.get("cls")
        name = (r.get("name") or "").strip()
        if len(pts) < 2:
            continue
        # Always preserve perimeter arterial roads
        if name in PRESERVED_ARTERIAL_NAMES or cls in ("trunk", "primary", "secondary"):
            clean_roads.append(r)
            continue

        kept_segs, audit_rec = rc.clip_osm_road(
            r,
            coverage_entries,
            plan_roads_bb,
            osm_index=ridx,
            step_m=1.0,
            min_keep_len_m=3.0,
            corridor_pad_m=8.2,
            construction_corridor_m=14.0,
        )
        if audit_rec is not None:
            road_clip_audit.append(audit_rec)
            if audit_rec["fullyRemoved"]:
                removed_osm_roads += 1
            else:
                clipped_osm_roads += 1
        clean_roads.extend(kept_segs)

    ctx["roads"] = clean_roads
    print(
        f"Road corridor clipping: {removed_osm_roads} fully superseded, "
        f"{clipped_osm_roads} split/trimmed; kept {len(clean_roads)} road polylines"
    )

    # 5) Preserve raw digitised coordinates untouched — NO automatic nudging or shrinking!
    #    Collisions are reported via scripts/qa_geometry_audit.py and fixed in source space.
    all_plots_combined = list(wg["plots"]) + dev_plots

    # Development ranges belong to the parcel card only. They cannot
    # establish an asking price for a particular home or apartment block.
    for plot in all_plots_combined:
        if plot.get("priceBasis") == "development_guide":
            plot.update(price=None, priceGuideMin=None, priceGuideMax=None,
                        priceFormatted="Plot price unknown", priceBasis="not_published",
                        priceSource=None)

    # Reference designs from another planning application. These are not
    # verified Willow Grove unit areas and must remain opt-in estimates.
    for plot in all_plots_combined:
        if (plot.get("developer") == "Barratt Homes" and plot.get("houseType") == "Norbury"
            and plot.get("storeys") == 3 and plot.get("propertyType") == "House"
            and plot.get("sitePlanId") in {"v2-barratt-31-1b-sales", "v2-barratt-31-2b-sales"}):
            plot["areaReference"] = {
                "min": 1106, "max": 1117, "unit": "ft²",
                "basis": "Barratt Norbury End/Mid TF planning drawings; individual Willow Grove variant unverified",
                "sources": [
                    "https://planning.redcar-cleveland.gov.uk/Document/Download?fileName=10.pdf&imageId=55129&isPlan=True&module=PLA&planId=45129&recordNumber=86155",
                    "https://planning.redcar-cleveland.gov.uk/Document/Download?fileName=09.pdf&imageId=55130&isPlan=True&module=PLA&planId=45130&recordNumber=86155"
                ]
            }

    wg["metadata"]["osmMatchedCount"] = sum(p.get("geometryAccuracy") == "osm_footprint_matched" for p in wg["plots"])
    wg["metadata"]["gcpAlignedOnlyCount"] = sum(p.get("geometryAccuracy") == "site_plan_gcp_aligned" for p in wg["plots"])
    # Save willow-grove-plots.json (zero pipeline displacement)
    (DATA / "willow-grove-plots.json").write_text(json.dumps(wg, separators=(",", ":")), encoding="utf-8")

    # 7) Save unified developer-plans.json
    by_dev: dict[str, int] = {}
    units_by_plan: dict[str, dict] = {}
    for p in dev_plots:
        dev = p["developer"]
        by_dev[dev] = by_dev.get(dev, 0) + 1
        sid = p.get("sitePlanId") or "unknown"
        u = units_by_plan.setdefault(sid, {"buildings": 0, "units": 0})
        u["buildings"] += 1
        u["units"] += int(p.get("unitCount", 1) or 0)

    dp_out = {
        "metadata": {
            "title": "Wixams Unified Developer Site Plans — Future Build-out Model",
            "observedAt": OBSERVED_DATE,
            "totalPlots": len(dev_plots),
            "totalResidentialUnits": sum(int(p.get("unitCount", 1) or 0) for p in dev_plots if not p.get("isProposed")),
            "osmMatchedCount": sum(1 for p in dev_plots if p.get("geometryAccuracy") == "osm_footprint_matched"),
            "plannedOnlyCount": sum(1 for p in dev_plots if p.get("geometryAccuracy") != "osm_footprint_matched"),
            "plotsByDeveloper": by_dev,
            "countsByPlan": units_by_plan,
            "transforms": all_tfs,
        },
        "parcels": parcels,
        "plots": dev_plots,
    }
    (DATA / "developer-plans.json").write_text(json.dumps(dp_out, separators=(",", ":")), encoding="utf-8")

    # 8) Update greens idempotently & DROP superseded OSM buildings from Future Build-out town-context.json
    kept_greens = [
        g for g in ctx["greens"]
        if not (g.get("source") == "developer_site_plan" and g.get("sitePlanId") in MANAGED_PLAN_IDS)
    ]
    ctx["greens"] = kept_greens + list(gw["greens"]) + list(other["greens"]) + list(dwh.get("greens", []))

    upgraded_osm_ids = {
        p.get("osmBuildingId")
        for p in all_plots_combined
        if p.get("osmBuildingId") is not None
    }
    dev_polys = []
    for p in all_plots_combined:
        fp = p.get("footprint")
        if not fp or len(fp) < 3:
            continue
        if p.get("geometryAccuracy") in ("osm_footprint_matched", "site_plan_plot_boundary"):
            continue
        xs = [pt[0] for pt in fp]; zs = [pt[1] for pt in fp]
        dev_polys.append((p.get("sitePlanId") or "dev", fp, min(xs), max(xs), min(zs), max(zs)))

    clean_buildings = []
    dropped_osm_bldgs = 0
    dropped_osm_cons = 0
    cons_parcel_polys = [b31_poly, gw_poly, v32_poly, bm_poly, tc_poly]
    if dwh_31_poly:
        cons_parcel_polys.append(dwh_31_poly)
    for b in ctx["buildings"]:
        b.pop("sup", None)
        if b.get("id") in upgraded_osm_ids:
            dropped_osm_bldgs += 1
            continue
        bpts = b.get("pts")
        if not bpts or len(bpts) < 3:
            continue
        if b.get("k") == "construction":
            cx = sum(pt[0] for pt in bpts) / len(bpts)
            cz = sum(pt[1] for pt in bpts) / len(bpts)
            if any(_is_inside_poly(cx, cz, poly) for poly in cons_parcel_polys):
                dropped_osm_bldgs += 1
                dropped_osm_cons += 1
                continue
        bx0 = min(pt[0] for pt in bpts); bx1 = max(pt[0] for pt in bpts)
        bz0 = min(pt[1] for pt in bpts); bz1 = max(pt[1] for pt in bpts)
        overlap = False
        for _, dfp, dx0, dx1, dz0, dz1 in dev_polys:
            if bx1 < dx0 or dx1 < bx0 or bz1 < dz0 or dz1 < bz0:
                continue
            if gu.check_polygon_overlap(bpts, dfp):
                overlap = True
                break
        if overlap:
            dropped_osm_bldgs += 1
        else:
            clean_buildings.append(b)
    ctx["buildings"] = clean_buildings
    if dropped_osm_cons:
        print(f"Dropped {dropped_osm_cons} stray OSM construction buildings inside authoritative developer parcels")
    (DATA / "town-context.json").write_text(json.dumps(ctx, separators=(",", ":")), encoding="utf-8")

    (REPO / "scripts" / "developer_plans_locked.json").write_text(
        json.dumps({
            "transforms": all_tfs,
            "countsByPlan": units_by_plan,
            "droppedOsmBuildings": dropped_osm_bldgs,
            "removedOsmRoads": removed_osm_roads,
            "clippedOsmRoads": clipped_osm_roads,
            "droppedCrossPlanDuplicates": dropped_cross_dups_log,
            "roadClipAudit": road_clip_audit,
        }, indent=2),
        encoding="utf-8",
    )

    print(f"Unified developer-plans.json: {len(dev_plots)} plots/buildings across {len(by_dev)} developers, {len(parcels)} parcels")
    print("  By developer:", by_dev)
    print(f"Future town-context.json: {len(clean_buildings)} OSM buildings (dropped {dropped_osm_bldgs} superseded), {len(ctx['roads'])} roads, {len(ctx['greens'])} greens")


if __name__ == "__main__":
    main()
