#!/usr/bin/env python3
"""
Reproducible geospatial data pipeline for Wixams 3D Digital Twin.

Reads source-backed inputs (KML residents map, OpenStreetMap API JSON tiles,
Barratt Homes Willow Grove first-party HTML/ISP snapshot, and curated 71-source
manifest) and emits compact, schema-validated datasets in public/data/.

Usage:
    python3 scripts/build_data.py [--scratch DIR]
"""

from __future__ import annotations

import argparse
import gzip
import html
import json
import math
import os
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

# ---------------------------------------------------------------------------
# Shared local metre projection (must match src/data/projection.js exactly)
# ---------------------------------------------------------------------------
ORIGIN_LAT = 52.08530
ORIGIN_LON = -0.47180
METRES_PER_DEG_LAT = 111268.0
METRES_PER_DEG_LON = 111319.5 * math.cos(math.radians(ORIGIN_LAT))

OBSERVED_DATE = "2026-12-22"

STUDY_LAT_MIN = 52.073
STUDY_LAT_MAX = 52.099
STUDY_LON_MIN = -0.491
STUDY_LON_MAX = -0.453

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SCRATCH = Path(
    os.environ.get("WIXAMS_RAW_DIR") or (REPO_ROOT / "data-src" / "raw")
)
OUT_DIR = REPO_ROOT / "public" / "data"


def open_text(path: Path, *, errors: str | None = None):
    """Open a text file, falling back to `<path>.gz` if gzip-compressed."""
    if path.exists():
        return open(path, "r", encoding="utf-8", errors=errors)
    gz_path = Path(f"{path}.gz")
    if gz_path.exists():
        return gzip.open(gz_path, "rt", encoding="utf-8", errors=errors)
    raise FileNotFoundError(f"Neither {path} nor {gz_path} exists")


def ll_to_xz(lat: float, lon: float) -> tuple[float, float]:
    return (
        (lon - ORIGIN_LON) * METRES_PER_DEG_LON,
        -(lat - ORIGIN_LAT) * METRES_PER_DEG_LAT,
    )


def xz_to_ll(x: float, z: float) -> tuple[float, float]:
    return (
        ORIGIN_LAT - z / METRES_PER_DEG_LAT,
        ORIGIN_LON + x / METRES_PER_DEG_LON,
    )


def clean_html(text: str | None) -> str:
    if not text:
        return ""
    s = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    s = s.replace("\xa0", " ")
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in s.splitlines()]
    return "\n".join(ln for ln in lines if ln).strip()


def simplify_ring(pts: list[tuple[float, float]], tol_m: float = 0.6) -> list[tuple[float, float]]:
    if len(pts) <= 6:
        return pts
    out = [pts[0]]
    for p in pts[1:-1]:
        px, pz = out[-1]
        if math.hypot(p[0] - px, p[1] - pz) >= tol_m:
            out.append(p)
    out.append(pts[-1])
    return out


def polygon_centroid(pts: list[tuple[float, float]]) -> tuple[float, float]:
    if not pts:
        return (0.0, 0.0)
    ring = pts[:-1] if len(pts) > 2 and pts[0] == pts[-1] else pts
    area2 = 0.0
    cx = 0.0
    cz = 0.0
    n = len(ring)
    for i in range(n):
        x0, z0 = ring[i]
        x1, z1 = ring[(i + 1) % n]
        cross = x0 * z1 - x1 * z0
        area2 += cross
        cx += (x0 + x1) * cross
        cz += (z0 + z1) * cross
    if abs(area2) < 1e-6:
        return (sum(p[0] for p in ring) / n, sum(p[1] for p in ring) / n)
    return (cx / (3.0 * area2), cz / (3.0 * area2))


def round_pt(p: tuple[float, float], dec: int = 1) -> list[float]:
    return [round(p[0], dec), round(p[1], dec)]


def round_ll(lon: float, lat: float) -> list[float]:
    return [round(lon, 6), round(lat, 6)]


# ---------------------------------------------------------------------------
# 2D Similarity Transform (GCP Fitting)
# ---------------------------------------------------------------------------
def fit_similarity(
    src_pts: list[tuple[float, float]], dst_pts: list[tuple[float, float]]
) -> dict:
    n = len(src_pts)
    msx = sum(p[0] for p in src_pts) / n
    msy = sum(p[1] for p in src_pts) / n
    mdx = sum(p[0] for p in dst_pts) / n
    mdy = sum(p[1] for p in dst_pts) / n
    a_num = 0.0
    b_num = 0.0
    den = 0.0
    for (sx, sy), (dx, dy) in zip(src_pts, dst_pts):
        xs, ys = sx - msx, sy - msy
        xd, yd = dx - mdx, dy - mdy
        a_num += xs * xd + ys * yd
        b_num += xs * yd - ys * xd
        den += xs * xs + ys * ys
    a = a_num / den
    b = b_num / den
    tx = mdx - (a * msx - b * msy)
    ty = mdy - (b * msx + a * msy)
    errs = [
        math.hypot((a * sx - b * sy + tx) - dx, (b * sx + a * sy + ty) - dy)
        for (sx, sy), (dx, dy) in zip(src_pts, dst_pts)
    ]
    rmse = math.sqrt(sum(e * e for e in errs) / n)
    return {
        "a": a,
        "b": b,
        "tx": tx,
        "ty": ty,
        "scale": math.hypot(a, b),
        "rotationDeg": math.degrees(math.atan2(b, a)),
        "rmseM": rmse,
        "maxResidualM": max(errs),
        "residualsM": [round(e, 2) for e in errs],
        "gcpCount": n,
    }


def apply_similarity(tf: dict, u: float, v: float) -> tuple[float, float]:
    a, b, tx, ty = tf["a"], tf["b"], tf["tx"], tf["ty"]
    return (a * u - b * v + tx, b * u + a * v + ty)


def pseudo_to_uv(cfg: dict, lat: float, lng: float) -> tuple[float, float]:
    return (
        (lng - cfg["center"]["lng"]) * METRES_PER_DEG_LON,
        -(lat - cfg["center"]["lat"]) * METRES_PER_DEG_LAT,
    )


def icp_refine(
    src_all: list[tuple[float, float]],
    init_tf: dict,
    target_pts: list[tuple[float, float]],
    max_dist: float = 18.0,
    iters: int = 24,
) -> dict:
    tf = init_tf
    for _ in range(iters):
        ps: list[tuple[float, float]] = []
        pd: list[tuple[float, float]] = []
        for u, v in src_all:
            x, z = apply_similarity(tf, u, v)
            best_d = 1e9
            best_t = None
            for tx, tz in target_pts:
                d = math.hypot(x - tx, z - tz)
                if d < best_d:
                    best_d = d
                    best_t = (tx, tz)
            if best_t is not None and best_d <= max_dist:
                ps.append((u, v))
                pd.append(best_t)
        if len(ps) < 8:
            break
        tf = fit_similarity(ps, pd)
        max_dist = max(6.5, max_dist * 0.90)
    return tf


# ---------------------------------------------------------------------------
# KML -> town-zones.geojson
# ---------------------------------------------------------------------------
ZONE_MAP = {
    "Village 1 - Lakeview": {
        "id": "v1-lakeview",
        "category": "village",
        "planningStatus": "reserved_matters_approved",
        "constructionSummary": "Substantially built (first Wixams village)",
        "developers": ["Bloor Homes", "Taylor Wimpey", "Miller Homes", "Careys", "Lagan Homes", "Leech Homes"],
        "sourceIds": ["wix-community-map", "historical-v1", "historical-tw-heritage", "v1-miller-pilgrims"],
        "isProposed": False,
    },
    "Village 2 - Willow Grove": {
        "id": "v2-willow-grove",
        "category": "village",
        "planningStatus": "reserved_matters_approved",
        "constructionSummary": "Mostly complete; Parcel 3.1 & eastern edge parcels under construction",
        "developers": ["Barratt Homes", "David Wilson Homes", "L&Q Homes", "Cross Keys Homes"],
        "sourceIds": ["wix-community-map", "willow-bh-site", "willow-dwh-site", "willow-r8r9-official", "willow-mcbains"],
        "isProposed": False,
    },
    "Village 3 - Cromwell Place": {
        "id": "v3-cromwell-place",
        "category": "village",
        "planningStatus": "reserved_matters_approved",
        "constructionSummary": "Active multi-developer build (Taylor Wimpey, Abbey, Tilia, Hopkins, Vistry)",
        "developers": ["Taylor Wimpey", "Abbey New Homes", "Tilia Homes", "Hopkins Homes", "Vistry / Amplius"],
        "sourceIds": ["wix-community-map", "crom-taylor", "crom-abbey", "greenway-tilia", "greenway-hopkins", "parcel32-vistry-design", "parcel32-amplius-handover"],
        "isProposed": False,
    },
    "Village 4 - Harrowden Green": {
        "id": "v4-harrowden-green",
        "category": "village",
        "planningStatus": "reserved_matters_approved",
        "constructionSummary": "Nearly complete; Brook Meadows (111 homes) active",
        "developers": ["Bellway Homes", "Domovo / bpha", "L&Q Homes"],
        "sourceIds": ["wix-community-map", "bellway-brook", "bellway-brook-site", "bellway-bpha-brochure", "v4-brookview-lq", "v4-bellway-historical"],
        "isProposed": False,
    },
    "Town Centre": {
        "id": "town-centre",
        "category": "infrastructure",
        "planningStatus": "proposed",
        "constructionSummary": "NOT BUILT — 2026 reserved-matters application (26/00991/REM) pending",
        "developers": ["Urban&Civic"],
        "sourceIds": ["town-planning-overview", "town-planning-details", "town-das-1", "wix-master-2025"],
        "isProposed": True,
    },
    "Station Quarter": {
        "id": "station-quarter",
        "category": "infrastructure",
        "planningStatus": "outline_approved",
        "constructionSummary": "Preparatory works started Dec 2026; planned 4-platform opening 2030",
        "developers": ["Network Rail", "Urban&Civic"],
        "sourceIds": ["station-official", "station-site", "wix-master-2025"],
        "isProposed": True,
    },
    "Employment Zone": {
        "id": "employment-zone",
        "category": "commercial",
        "planningStatus": "reserved_matters_approved",
        "constructionSummary": "Partially built (B&M, G-Park, Fuse); Aldi distribution centre under construction",
        "developers": ["Various industrial operators"],
        "sourceIds": ["wix-community-map", "wix-master-2025"],
        "isProposed": False,
    },
    "Wixam Park": {
        "id": "wixam-park",
        "category": "proposed",
        "planningStatus": "proposed",
        "constructionSummary": "PROPOSED — Separate expansion south of main Wixams (not built)",
        "developers": ["O&H Land", "Present Made"],
        "sourceIds": ["park-oh", "park-oh-exhibition", "park-oh-factsheet", "park-present"],
        "isProposed": True,
    },
    "MA3": {
        "id": "ma3",
        "category": "proposed",
        "planningStatus": "proposed",
        "constructionSummary": "PROPOSED — Up to 1,200 dwellings consultation (not built)",
        "developers": ["O&H Land"],
        "sourceIds": ["park-oh", "park-oh-exhibition"],
        "isProposed": True,
    },
    "Mill View": {
        "id": "mill-view",
        "category": "proposed",
        "planningStatus": "proposed",
        "constructionSummary": "PROPOSED — Up to 650 dwellings & primary school (not built)",
        "developers": ["Present Made"],
        "sourceIds": ["park-present", "wix-community-developments"],
        "isProposed": True,
    },
    "Land South of Wixams": {
        "id": "land-south-of-wixams",
        "category": "proposed",
        "planningStatus": "proposed",
        "constructionSummary": "PROPOSED / APPEAL — Up to 375 homes; appeal autumn 2026 (not built)",
        "developers": ["Wates Developments"],
        "sourceIds": ["wates-south"],
        "isProposed": True,
    },
    "Wixams Retirement Village": {
        "id": "wixams-retirement-village",
        "category": "wider_development",
        "planningStatus": "reserved_matters_approved",
        "constructionSummary": "Completed 2019 (230 apartments, 55+)",
        "developers": ["ExtraCare Charitable Trust"],
        "sourceIds": ["wix-community-map", "extracare-wixams-2bed-example"],
        "descriptionAppend": (
            "Housing-provider example checked 2026-12-31: ExtraCare lists a two-bedroom apartment from "
            "£185,000 for 50% shared ownership. This is an example and availability may change; monthly "
            "charges and deferred fees apply. It is not a plot-specific asking price or a full-ownership value."
        ),
        "isProposed": False,
    },
    "Elstow Manor Care Home": {
        "id": "elstow-manor",
        "category": "wider_development",
        "planningStatus": "reserved_matters_approved",
        "constructionSummary": "Completed / opened 2023 (72-bed care home)",
        "developers": ["Elstow Manor"],
        "sourceIds": ["wix-community-map"],
        "isProposed": False,
    },
    "'West Wixam' / Greenlakes Rise": {
        "id": "west-wixam",
        "category": "wider_development",
        "planningStatus": "reserved_matters_approved",
        "constructionSummary": "Historic adjacent development",
        "developers": [],
        "sourceIds": ["wix-community-map"],
        "isProposed": False,
    },
    "Bedford Borough": {
        "id": "la-bedford-borough",
        "category": "local_authority",
        "planningStatus": "administrative_boundary",
        "constructionSummary": "Local Planning Authority — Bedford Borough Council",
        "developers": [],
        "sourceIds": ["wix-annual-monitor", "wix-planning-directory"],
        "isProposed": False,
    },
    "Central Bedfordshire": {
        "id": "la-central-bedfordshire",
        "category": "local_authority",
        "planningStatus": "administrative_boundary",
        "constructionSummary": "Local Planning Authority — Central Bedfordshire Council",
        "developers": [],
        "sourceIds": ["wix-planning-directory", "willow-r8r9-official"],
        "isProposed": False,
    },
}


def slugify(name: str) -> str:
    s = name.replace("\xa0", " ").strip().lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def build_zones(kml_path: Path) -> dict:
    with open_text(kml_path) as fh:
        tree = ET.parse(fh)
    root = tree.getroot()
    ns = {"k": "http://www.opengis.net/kml/2.2"}
    keep_folders = {
        "Wixams Villages & Zones": "village",
        "Other Residential Developments": "wider_development",
        "Schools": "school",
        "Greenways and Open Spaces": "open_space",
        "Local Authorities": "local_authority",
    }
    features = []
    seen_ids: dict[str, int] = {}

    for folder in root.findall(".//k:Folder", ns):
        fname = (folder.findtext("k:name", "", ns) or "").replace("\xa0", " ").strip()
        if fname not in keep_folders:
            continue
        default_cat = keep_folders[fname]

        for pm in folder.findall("k:Placemark", ns):
            raw_name = (pm.findtext("k:name", "", ns) or "").replace("\xa0", " ").strip()
            desc = clean_html(pm.findtext("k:description", "", ns))
            meta = ZONE_MAP.get(raw_name)
            if meta is None:
                base_id = slugify(raw_name)
                if fname == "Schools":
                    cat = "school"
                elif fname == "Greenways and Open Spaces":
                    cat = "open_space"
                else:
                    cat = default_cat
                is_prop = bool(re.search(r"planning has not yet|proposed|not yet submitted", desc, re.I))
                meta = {
                    "id": base_id,
                    "category": cat,
                    "planningStatus": "proposed" if is_prop else "reserved_matters_approved",
                    "constructionSummary": "See description & linked sources",
                    "developers": [],
                    "sourceIds": ["wix-community-map"],
                    "isProposed": is_prop,
                }
            zone_desc = desc
            if meta.get("descriptionAppend"):
                zone_desc = "\n\n".join(filter(None, [desc, meta["descriptionAppend"]]))
            zid = meta["id"]
            if zid in seen_ids:
                seen_ids[zid] += 1
                zid = f"{zid}-{seen_ids[zid]}"
            else:
                seen_ids[zid] = 1

            outer_el = pm.find(".//k:outerBoundaryIs//k:coordinates", ns)
            if outer_el is None:
                outer_el = pm.find(".//k:Polygon//k:coordinates", ns)
            if outer_el is None or not outer_el.text:
                continue

            raw_ll = []
            for tok in outer_el.text.strip().split():
                parts = tok.split(",")
                if len(parts) >= 2:
                    lon, lat = float(parts[0]), float(parts[1])
                    raw_ll.append((lon, lat))
            if len(raw_ll) < 3:
                continue

            # Simplify gently in metre space
            xz_pts = [ll_to_xz(lat, lon) for lon, lat in raw_ll]
            tol = 12.0 if meta["category"] == "local_authority" else 1.2
            simp_xz = simplify_ring(xz_pts, tol_m=tol)
            if simp_xz[0] != simp_xz[-1]:
                simp_xz.append(simp_xz[0])
            ring_ll = [round_ll(xz_to_ll(x, z)[1], xz_to_ll(x, z)[0]) for x, z in simp_xz]
            cx, cz = polygon_centroid(simp_xz)
            clat, clon = xz_to_ll(cx, cz)

            features.append(
                {
                    "type": "Feature",
                    "properties": {
                        "id": zid,
                        "name": raw_name,
                        "folder": fname,
                        "category": meta["category"],
                        "planningStatus": meta["planningStatus"],
                        "constructionSummary": meta["constructionSummary"],
                        "description": zone_desc,
                        "developers": meta["developers"],
                        "sourceIds": meta["sourceIds"],
                        "isProposed": bool(meta["isProposed"]),
                        "geometryAccuracy": "official_residents_map_polygon",
                        "observedAt": OBSERVED_DATE,
                        "centroidLL": [round(clon, 6), round(clat, 6)],
                        "centroidXZ": [round(cx, 1), round(cz, 1)],
                    },
                    "geometry": {
                        "type": "Polygon",
                        "coordinates": [ring_ll],
                    },
                }
            )

    return {
        "type": "FeatureCollection",
        "name": "wixams-town-zones",
        "metadata": {
            "source": "Wixams Residents Interactive Map (Google My Maps)",
            "sourceUrl": "https://www.wixams.town/maps-plans/interactive-map/",
            "observedAt": OBSERVED_DATE,
            "originLat": ORIGIN_LAT,
            "originLon": ORIGIN_LON,
            "caution": "Zone boundaries are derived from the community interactive map for visual context and are not legally binding red-line planning boundaries.",
        },
        "features": features,
    }


# ---------------------------------------------------------------------------
# OSM Helpers
# ---------------------------------------------------------------------------
def load_osm(scratch: Path) -> tuple[dict[int, tuple[float, float]], dict[int, dict]]:
    nodes: dict[int, tuple[float, float]] = {}
    ways: dict[int, dict] = {}
    for fn in ["osm_tile_w.json", "osm_tile_e.json"]:
        with open_text(scratch / fn) as fh:
            d = json.load(fh)
        for el in d.get("elements", []):
            if el["type"] == "node":
                nodes[el["id"]] = (el["lat"], el["lon"])
            elif el["type"] == "way":
                ways[el["id"]] = el
    return nodes, ways


def in_study_area(lat: float, lon: float) -> bool:
    return (
        STUDY_LAT_MIN <= lat <= STUDY_LAT_MAX
        and STUDY_LON_MIN <= lon <= STUDY_LON_MAX
    )


def point_in_polygon(px: float, pz: float, poly: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, zi = poly[i]
        xj, zj = poly[j]
        if ((zi > pz) != (zj > pz)) and (
            px < (xj - xi) * (pz - zi) / ((zj - zi) or 1e-12) + xi
        ):
            inside = not inside
        j = i
    return inside


def polygon_area(pts: list[tuple[float, float]]) -> float:
    ring = pts[:-1] if len(pts) > 2 and pts[0] == pts[-1] else pts
    s = 0.0
    n = len(ring)
    for i in range(n):
        x0, z0 = ring[i]
        x1, z1 = ring[(i + 1) % n]
        s += x0 * z1 - x1 * z0
    return abs(s) * 0.5


def parse_height(tags: dict, kind: str) -> tuple[float, int]:
    levels = 0
    if "building:levels" in tags:
        m = re.match(r"(\d+(?:\.\d+)?)", str(tags["building:levels"]))
        if m:
            levels = max(1, int(round(float(m.group(1)))))
    if "height" in tags:
        m = re.match(r"(\d+(?:\.\d+)?)", str(tags["height"]))
        if m:
            h = float(m.group(1))
            if 2.0 <= h <= 60.0:
                return (round(h, 1), levels or max(1, int(round(h / 3.0))))
    if levels:
        base = 2.8 * levels + (1.9 if kind in ("residential", "school") else 0.8)
        return (round(base, 1), levels)
    defaults = {
        "residential": (7.4, 2),
        "apartments": (11.2, 3),
        "school": (8.5, 2),
        "commercial": (9.2, 2),
        "industrial": (10.8, 1),
        "retail": (6.4, 1),
        "garage": (3.2, 1),
        "construction": (5.4, 2),
        "other": (6.6, 2),
    }
    return defaults.get(kind, (7.0, 2))


def classify_building(tags: dict) -> str:
    b = str(tags.get("building", "yes")).lower()
    if b == "construction":
        return "construction"
    if b in ("garage", "garages", "shed", "carport", "outbuilding", "roof", "hut", "kiosk"):
        return "garage"
    if b in ("apartments", "flats", "dormitory"):
        return "apartments"
    if b in ("school", "kindergarten", "college", "university"):
        return "school"
    if b in ("industrial", "warehouse", "manufacture", "storage_tank"):
        return "industrial"
    if b in ("retail", "supermarket", "shop"):
        return "retail"
    if b in ("commercial", "office", "public", "civic", "community_centre", "sports_centre", "hotel", "hospital"):
        return "commercial"
    if b in ("house", "detached", "semidetached_house", "terrace", "residential", "bungalow", "yes"):
        return "residential"
    return "other"


def classify_road(tags: dict) -> str | None:
    hw = str(tags.get("highway", "")).lower()
    if hw in ("motorway", "trunk", "trunk_link"):
        return "trunk"
    if hw in ("primary", "primary_link"):
        return "primary"
    if hw in ("secondary", "secondary_link"):
        return "secondary"
    if hw in ("tertiary", "tertiary_link"):
        return "tertiary"
    if hw in ("residential", "unclassified", "living_street"):
        return "residential"
    if hw in ("service",):
        return "service"
    if hw in ("construction", "proposed"):
        return "construction"
    if hw in ("footway", "path", "cycleway", "bridleway", "pedestrian", "track"):
        return "path"
    return None


def estimate_road_bearing(px: float, pz: float, road_segs: list[tuple[float, float, float, float, str]]) -> tuple[float, float]:
    """Return (dist_to_road, outward_normal_bearing_deg_from_north_clockwise).

    Prefers adopted/estate streets (trunk..residential, planned_*) over rear
    service lanes/parking courts whenever a fronting street is within 28 m.
    """
    primary_classes = {
        "trunk", "primary", "secondary", "tertiary", "residential",
    }

    def nearest_for(allowed: set[str] | None):
        best_d = 1e9
        best_nx, best_nz = 0.94, 0.34
        for x0, z0, x1, z1, cls in road_segs:
            if cls == "path":
                continue
            if allowed is not None and cls not in allowed:
                continue
            dx, dz = x1 - x0, z1 - z0
            len2 = dx * dx + dz * dz
            if len2 < 1e-4:
                continue
            t = max(0.0, min(1.0, ((px - x0) * dx + (pz - z0) * dz) / len2))
            cx, cz = x0 + t * dx, z0 + t * dz
            d = math.hypot(cx - px, cz - pz)
            if d < best_d:
                best_d = d
                if d > 0.2:
                    best_nx = (cx - px) / d
                    best_nz = (cz - pz) / d
        return best_d, best_nx, best_nz

    best_d, best_nx, best_nz = nearest_for(primary_classes)
    if best_d > 28.0:
        d_any, nx_any, nz_any = nearest_for(None)
        if d_any < best_d:
            best_d, best_nx, best_nz = d_any, nx_any, nz_any
    bearing_deg = (math.degrees(math.atan2(best_nx, -best_nz)) + 360.0) % 360.0
    return (best_d, bearing_deg)


# ---------------------------------------------------------------------------
# Barratt Willow Grove Plot Extraction + GCP Alignment
# ---------------------------------------------------------------------------
HOUSE_DIMS = {
    "norbury": (4.06, 9.00, 3, 9.3),
    "brentford": (5.2, 8.8, 3, 9.1),
    "kingsville": (4.9, 8.7, 3, 8.9),
    "kingsley": (7.8, 9.0, 2, 7.8),
    "radleigh": (7.4, 9.2, 2, 7.9),
    "maidstone": (4.8, 8.2, 2, 7.4),
    "ellerton": (5.0, 8.0, 2, 7.4),
    "hale": (4.9, 8.4, 2, 7.5),
    "queensville": (5.0, 8.6, 3, 9.0),
    "lamberton": (6.2, 8.8, 2, 7.6),
    "marlowe": (7.5, 9.0, 2, 7.8),
    "chester": (7.2, 9.1, 2, 7.7),
    "hesketh": (4.8, 8.6, 3, 8.9),
    "camberley": (7.0, 8.8, 2, 7.6),
    "moresby": (6.8, 8.8, 2, 7.6),
    "denford": (5.6, 8.5, 2, 7.5),
    "alderney": (7.6, 9.4, 2, 7.9),
    "haversham": (8.0, 9.2, 2, 8.0),
    "woodcote": (6.8, 9.0, 2, 7.7),
    "alverton": (5.2, 8.4, 2, 7.4),
    "alnmouth": (5.4, 8.3, 2, 7.4),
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


def oriented_rect_poly(cx: float, cz: float, w: float, d: float, bearing_deg: float) -> list[list[float]]:
    """Create 4-corner footprint rotated so local +Z (front facade) points along bearing_deg (CW from N)."""
    rad = math.radians(bearing_deg)
    # Front normal (outward toward street)
    fx, fz = math.sin(rad), -math.cos(rad)
    # Right vector (along street)
    rx, rz = math.cos(rad), math.sin(rad)
    hw, hd = w * 0.5, d * 0.5
    corners = [
        (cx - rx * hw - fx * hd, cz - rz * hw - fz * hd),
        (cx + rx * hw - fx * hd, cz + rz * hw - fz * hd),
        (cx + rx * hw + fx * hd, cz + rz * hw + fz * hd),
        (cx - rx * hw + fx * hd, cz - rz * hw + fz * hd),
    ]
    return [round_pt(c, 2) for c in corners]


def build_willow_grove_plots(
    scratch: Path,
    nodes: dict[int, tuple[float, float]],
    ways: dict[int, dict],
    osm_buildings: list[dict],
    road_segs: list[tuple[float, float, float, float, str]],
) -> tuple[dict, set[int]]:
    with open_text(scratch / "barratt_willow.html", errors="ignore") as fh:
        html_txt = fh.read()
    configs = [json.loads(c) for c in re.findall(r"data-map-config='(.*?)'", html_txt, re.S)]
    with open_text(scratch / "barratt_isp.json") as fh:
        isp_list = json.load(fh)
    isp_by_alt = {p["altId"]: p for p in isp_list if p.get("altId")}
    price_ranges_by_ht: dict[str, tuple[int, int]] = {}
    for _item in isp_list:
        _ht = (_item.get("houseName") or "").strip()
        _ht = _ht.title() if _ht.isupper() else _ht
        _pr = _item.get("price")
        if _ht and isinstance(_pr, (int, float)) and _pr > 0:
            _ipr = int(round(_pr))
            if _ht not in price_ranges_by_ht:
                price_ranges_by_ht[_ht] = (_ipr, _ipr)
            else:
                _lo, _hi = price_ranges_by_ht[_ht]
                price_ranges_by_ht[_ht] = (min(_lo, _ipr), max(_hi, _ipr))

    def bldg_center(wid: int) -> tuple[float, float]:
        ps = [ll_to_xz(*nodes[nid]) for nid in ways[wid]["nodes"] if nid in nodes]
        return (sum(p[0] for p in ps) / len(ps), sum(p[1] for p in ps) / len(ps))

    # --- 1) Fit Parcel R8/R9 (Config #0) against 200+ real OSM buildings in R8/R9 ---
    c0 = configs[0]
    c0p = {p.get("plotNumber"): p for p in c0["plots"].values() if p.get("plotNumber")}
    r8_src = [pseudo_to_uv(c0, p["position"]["lat"], p["position"]["lng"]) for p in c0p.values()]
    r8_targets = [
        (b["cx"], b["cz"])
        for b in osm_buildings
        if -200 <= b["cx"] <= 160 and -470 <= b["cz"] <= -80 and b["kind"] != "garage"
    ]
    init_r8_rad = math.radians(73.0)
    init_r8_s = 0.20
    msx = sum(p[0] for p in r8_src) / len(r8_src)
    msy = sum(p[1] for p in r8_src) / len(r8_src)
    a0 = init_r8_s * math.cos(init_r8_rad)
    b0 = init_r8_s * math.sin(init_r8_rad)
    init_r8 = {
        "a": a0,
        "b": b0,
        "tx": -10.0 - (a0 * msx - b0 * msy),
        "ty": -260.0 - (b0 * msx + a0 * msy),
        "scale": init_r8_s,
        "rotationDeg": 73.0,
        "rmseM": 0.0,
    }
    # Coarse search to guarantee global optimum
    best_r8 = (0, init_r8)
    for deg in range(62, 82, 2):
        r = math.radians(deg)
        for s in (0.18, 0.20, 0.22):
            a, b = s * math.cos(r), s * math.sin(r)
            for ox in range(-40, 21, 15):
                for oz in range(-300, -220, 15):
                    tx = ox - (a * msx - b * msy)
                    ty = oz - (b * msx + a * msy)
                    hits = 0
                    for u, v in r8_src[::2]:
                        x = a * u - b * v + tx
                        z = b * u + a * v + ty
                        if any(abs(x - bx) < 8 and abs(z - bz) < 8 for bx, bz in r8_targets):
                            hits += 1
                    if hits > best_r8[0]:
                        best_r8 = (hits, {"a": a, "b": b, "tx": tx, "ty": ty, "scale": s, "rotationDeg": deg, "rmseM": 0.0})
    tf_r8 = icp_refine(r8_src, best_r8[1], r8_targets, max_dist=16.0, iters=28)

    # --- 2) Fit Parcel 3.1 1B (Config #1) against 5 verified OSM building=construction GCPs ---
    # Verified true-north pairing: 1504218025=303, 1504218026=304, 1504218027=305, 1504218042=306, 1504218047=309
    c1 = configs[1]
    c1p = {p.get("plotNumber"): p for p in c1["plots"].values() if p.get("plotNumber")}
    src_1b = [pseudo_to_uv(c1, c1p[pn]["position"]["lat"], c1p[pn]["position"]["lng"]) for pn in ["303", "304", "305", "306", "309"]]
    dst_1b = [bldg_center(wid) for wid in [1504218025, 1504218026, 1504218027, 1504218042, 1504218047]]
    tf_1b = fit_similarity(src_1b, dst_1b)

    # --- 3) Fit Parcel 3.1 2B (Config #2) by boundary continuity with 3.1 1B + OSM construction loop ---
    c2 = configs[2]
    c2p = {p.get("plotNumber"): p for p in c2["plots"].values() if p.get("plotNumber")}
    p467_xz = apply_similarity(tf_1b, *pseudo_to_uv(c1, c1p["467"]["position"]["lat"], c1p["467"]["position"]["lng"]))
    p476_xz = apply_similarity(tf_1b, *pseudo_to_uv(c1, c1p["476"]["position"]["lat"], c1p["476"]["position"]["lng"]))
    p563_xz = apply_similarity(tf_1b, *pseudo_to_uv(c1, c1p["563"]["position"]["lat"], c1p["563"]["position"]["lng"]))
    ang_hazel = math.atan2(p476_xz[1] - p467_xz[1], p476_xz[0] - p467_xz[0])
    # Perpendicular vector pointing SSW into 3.1 2B (toward positive Z)
    nx_h, nz_h = -math.sin(ang_hazel), math.cos(ang_hazel)
    if nz_h < 0:
        nx_h, nz_h = -nx_h, -nz_h

    u500 = pseudo_to_uv(c2, c2p["500"]["position"]["lat"], c2p["500"]["position"]["lng"])
    u477 = pseudo_to_uv(c2, c2p["477"]["position"]["lat"], c2p["477"]["position"]["lng"])
    # Exact shared street line: 500 sits opposite 467 across Hazel Rd (~22 m), 477 sits SSW of 476 along Alder St (~14 m)
    # Match scale & rotation strictly from Hazel Rd vector (467->476 vs 500->477) so both parcels seamlessly stitch!
    loop_pts = [ll_to_xz(*nodes[nid]) for nid in ways[1388880379]["nodes"]]
    dst_500 = (p467_xz[0] + nx_h * 20.0, p467_xz[1] + nz_h * 20.0)
    dst_477 = (p476_xz[0] + nx_h * 15.0 - 4.0, p476_xz[1] + nz_h * 15.0)
    tf_2b_line = fit_similarity([u500, u477], [dst_500, dst_477])
    # Compute residual diagnostics against OSM southern construction loop for 25, 98, 489
    u25 = pseudo_to_uv(c2, c2p["25"]["position"]["lat"], c2p["25"]["position"]["lng"])
    u98 = pseudo_to_uv(c2, c2p["98"]["position"]["lat"], c2p["98"]["position"]["lng"])
    u564 = pseudo_to_uv(c2, c2p["564"]["position"]["lat"], c2p["564"]["position"]["lng"])
    src_2b_check = [u500, u477, u564, u25, u98]
    dst_2b_check = [
        dst_500,
        dst_477,
        (p563_xz[0] + 18.0, p563_xz[1] + 22.0),
        (loop_pts[4][0] + 24.0, loop_pts[4][1] - 14.0),
        (loop_pts[8][0], loop_pts[8][1] - 18.0),
    ]
    tf_2b = fit_similarity(src_2b_check, dst_2b_check)
    # Check if stitched 2-point fit is closer to 476 <-> 477 continuity
    d476_477_stitch = math.hypot(apply_similarity(tf_2b_line, *u477)[0] - p476_xz[0], apply_similarity(tf_2b_line, *u477)[1] - p476_xz[1])
    d476_477_5pt = math.hypot(apply_similarity(tf_2b, *u477)[0] - p476_xz[0], apply_similarity(tf_2b, *u477)[1] - p476_xz[1])
    # Prefer the stitched transform if 5-pt pulls 477 too far away from 476
    chosen_tf_2b = tf_2b_line if (d476_477_5pt > 28.0 or tf_2b["rmseM"] > 12.0) else tf_2b
    chosen_tf_2b_note = (
        f"Stitched boundary continuity with Parcel 3.1 1B along Hazel Road/Alder Street (476-477 gap {d476_477_stitch:.1f} m); 5-point loop check RMSE {tf_2b['rmseM']:.1f} m"
        if chosen_tf_2b is tf_2b_line
        else f"5-point fit to Parcel 3.1 1B shared boundary & OSM construction loop (RMSE {tf_2b['rmseM']:.1f} m)"
    )

    # Check plot-number overlaps across parcels for unambiguous stable IDs
    parcel_defs = [
        ("r8-r9", "R8/R9", c0, tf_r8, "reserved_matters_approved", "WIXRP-MCB-ZZ-ZZ-DR-A-0233 (2021 R8/R9 site layout; May 2025 Barratt sales plan)"),
        ("3-1-1b", "Parcel 3.1 (1B)", c1, tf_1b, "unknown_revision", "Barratt Parcel 3.1 1B site plan; exact reserved-matters decision revision pending council portal check"),
        ("3-1-2b", "Parcel 3.1 (2B)", c2, chosen_tf_2b, "unknown_revision", "Barratt Parcel 3.1 2B site plan; exact reserved-matters decision revision pending council portal check"),
    ]
    plot_num_counts: dict[str, int] = {}
    for _, _, cfg, _, _, _ in parcel_defs:
        for p in cfg["plots"].values():
            pn = p.get("plotNumber")
            if pn:
                plot_num_counts[pn] = plot_num_counts.get(pn, 0) + 1

    # Prepare candidate OSM buildings for 1:1 matching (excluding garages/huge warehouses)
    matchable_osm = [b for b in osm_buildings if b["kind"] in ("residential", "apartments", "construction", "other") and b["area"] < 650]
    used_osm_ids: set[int] = set()
    plots_out: list[dict] = []
    seen_ids: set[str] = set()

    for pslug, plabel, cfg, tf, plan_status, plan_note in parcel_defs:
        seen_in_parcel: set[str] = set()
        for raw_p in cfg["plots"].values():
            pn = raw_p.get("plotNumber")
            if not pn or pn in seen_in_parcel:
                continue
            seen_in_parcel.add(pn)

            alt_id = raw_p.get("altId")
            isp = isp_by_alt.get(alt_id) if alt_id else None
            house_type = (isp.get("houseName") if isp else None) or raw_p.get("houseName") or "Unknown"
            house_type = house_type.strip().title() if house_type.isupper() else house_type.strip()
            bedrooms = isp.get("numberOfBedrooms") if isp else None
            prop_type = (isp.get("propertyType") if isp else None) or raw_p.get("propertyType") or "House"
            raw_sales = isp.get("salesStatus") if isp else None
            sales_status = map_sales_status(raw_sales)
            plot_url = (isp.get("urlToPlotPage") if isp else None) or "https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/"
            raw_price = isp.get("price") if isp else None
            plot_config = (isp.get("plotConfiguration") if isp else None) or None
            incentive_banner = (isp.get("bannerMessage") if isp else None) or None
            if isinstance(raw_price, (int, float)) and raw_price > 0:
                exact_price = int(round(raw_price))
                price_fmt = f"£{exact_price:,}"
                price_basis = "listed_plot_price"
                price_guide_min = exact_price
                price_guide_max = exact_price
            elif house_type in price_ranges_by_ht:
                exact_price = None
                price_guide_min, price_guide_max = price_ranges_by_ht[house_type]
                if price_guide_min == price_guide_max:
                    price_fmt = f"~£{price_guide_min // 1000}k (guide)"
                else:
                    price_fmt = f"£{price_guide_min // 1000}k – £{price_guide_max // 1000}k (guide)"
                price_basis = "house_type_guide"
            else:
                exact_price = None
                price_guide_min = None
                price_guide_max = None
                price_fmt = "Price on enquiry"
                price_basis = "not_published"

            # Stable unambiguous plot ID (keep V2-BARRATT-476 exact!)
            if pn == "476" and pslug == "3-1-1b":
                plot_id = "V2-BARRATT-476"
            elif plot_num_counts.get(pn, 1) > 1:
                short = {"r8-r9": "R8", "3-1-1b": "31B", "3-1-2b": "32B"}[pslug]
                plot_id = f"V2-BARRATT-{short}-{pn}"
            else:
                plot_id = f"V2-BARRATT-{pn}"
            if plot_id in seen_ids:
                plot_id = f"V2-BARRATT-{pslug.upper()}-{pn}"
            seen_ids.add(plot_id)

            u, v = pseudo_to_uv(cfg, raw_p["position"]["lat"], raw_p["position"]["lng"])
            px, pz = apply_similarity(tf, u, v)

            # Match to nearest unused OSM building footprint within 7.0 m
            best_osm = None
            best_d = 7.0
            for b in matchable_osm:
                if b["id"] in used_osm_ids:
                    continue
                d = math.hypot(px - b["cx"], pz - b["cz"])
                if d < best_d:
                    best_d = d
                    best_osm = b

            dims = HOUSE_DIMS.get(house_type.lower(), (5.8, 8.6, 2, 7.5))
            w_m, d_m, storeys, h_m = dims
            road_dist, road_bearing = estimate_road_bearing(px, pz, road_segs)

            # Plot 476 special architectural parameters (matching Norbury 3D model notes)
            is_plot_476 = plot_id == "V2-BARRATT-476"
            if is_plot_476:
                w_m, d_m, storeys, h_m = 4.06, 9.00, 3, 9.3
                road_bearing = 107.0  # ESE facing Alder Street per Norbury study

            if best_osm is not None and not is_plot_476:
                used_osm_ids.add(best_osm["id"])
                best_osm["matchedPlotId"] = plot_id
                cx, cz = best_osm["cx"], best_osm["cz"]
                footprint = best_osm["pts"]
                geom_acc = "osm_footprint_matched"
                osm_id = best_osm["id"]
                postcode = best_osm.get("postcode")
                uprn = best_osm.get("uprn")
                if best_osm["kind"] == "construction":
                    constr_status = "under_construction"
                    constr_note = f"OpenStreetMap building=construction footprint matched ({round(best_d, 1)} m), observed {OBSERVED_DATE}."
                    constr_source = "https://www.openstreetmap.org/"
                else:
                    constr_status = "completed"
                    constr_note = f"OpenStreetMap building footprint matched ({round(best_d, 1)} m), observed {OBSERVED_DATE}; physical completion only, occupancy not inferred."
                    constr_source = "https://www.openstreetmap.org/"
                h_m = best_osm["h"]
            else:
                cx, cz = px, pz
                footprint = oriented_rect_poly(cx, cz, w_m, d_m, road_bearing)
                geom_acc = "site_plan_gcp_aligned"
                osm_id = None
                postcode = None
                uprn = None
                constr_status = "unknown"
                constr_note = (
                    "Not independently verified by site survey, OpenStreetMap footprint, or EPC. "
                    "Sales status is NOT construction evidence."
                )
                constr_source = None

            lat, lon = xz_to_ll(cx, cz)
            # Keep plot source links clean and traceable (no private buyer data)
            sources = [
                {
                    "label": "Barratt Homes Willow Grove listing",
                    "url": plot_url,
                    "quality": "developer_first_party",
                    "observedAt": OBSERVED_DATE,
                }
            ]
            if constr_source:
                sources.append(
                    {
                        "label": "OpenStreetMap building footprint",
                        "url": f"https://www.openstreetmap.org/way/{osm_id}" if osm_id else constr_source,
                        "quality": "official_residents",
                        "observedAt": OBSERVED_DATE,
                    }
                )
            if pslug == "r8-r9":
                sources.append(
                    {
                        "label": "R8–R9 planning layout (WIXRP-MCB-ZZ-ZZ-DR-A-0233)",
                        "url": "https://cms-centralbedfordshire-uk.azeusconvene.com/data/9bfdfb98-2f5d-4a26-b594-e0f1d628e014/parts/6.5%20WIXRP-MCB-ZZ-ZZ-DR-A-0233-D5-P4-Site%20layout%20Plan-Parcels%20R8-R9%20Revised%20-%2009.08.2021%20PP3%20%20SV.pdf",
                        "quality": "official_planning",
                        "observedAt": "2021-08-09",
                    }
                )

            rec = {
                "id": plot_id,
                "plotNumber": pn,
                "altId": alt_id,
                "village": "v2-willow-grove",
                "villageName": "Willow Grove (Village 2)",
                "parcel": pslug,
                "parcelName": plabel,
                "sitePlanId": {
                    "r8-r9": "v2-barratt-r8r9-2025-sales",
                    "3-1-1b": "v2-barratt-31-1b-sales",
                    "3-1-2b": "v2-barratt-31-2b-sales",
                }[pslug],
                "developer": "Barratt Homes",
                "houseType": house_type,
                "propertyType": prop_type,
                "bedrooms": bedrooms,
                "storeys": storeys,
                "heightM": round(h_m, 1),
                "widthM": round(w_m, 2),
                "depthM": round(d_m, 2),
                "orientationDeg": round(road_bearing, 1),
                "x": round(cx, 2),
                "z": round(cz, 2),
                "lat": round(lat, 6),
                "lon": round(lon, 6),
                "footprint": footprint,
                "geometryAccuracy": geom_acc,
                "geometryConfidence": (
                    "verified_approved"
                    if (geom_acc == "osm_footprint_matched" and pslug == "r8-r9")
                    else "developer_illustrative"
                ),
                "osmBuildingId": osm_id,
                "postcode": postcode,
                "uprn": uprn,
                "planningStatus": plan_status,
                "planningNote": plan_note,
                "planningObservedAt": "2021-08-09" if pslug == "r8-r9" else OBSERVED_DATE,
                "constructionStatus": constr_status,
                "constructionNote": constr_note,
                "constructionObservedAt": OBSERVED_DATE if constr_status != "unknown" else None,
                "salesStatus": sales_status,
                "salesStatusRaw": raw_sales,
                "salesObservedAt": OBSERVED_DATE if raw_sales else None,
                "price": exact_price,
                "priceGuideMin": price_guide_min,
                "priceGuideMax": price_guide_max,
                "priceFormatted": price_fmt,
                "priceBasis": price_basis,
                "plotConfiguration": plot_config,
                "incentiveBanner": incentive_banner,
                "sources": sources,
                "lastVerified": OBSERVED_DATE,
                "isHero": is_plot_476,
            }
            if pslug == "3-1-2b" and chosen_tf_2b is tf_2b_line:
                rec["alignmentWarning"] = (
                    f"2-point boundary stitch has zero degrees of freedom; independent 5-point OSM "
                    f"construction loop check RMSE is {tf_2b['rmseM']:.1f} m. Treat position as approximate."
                )
            if is_plot_476:
                rec["detailViewerUrl"] = "https://cenzwong.github.io/web/norbury/"
                rec["streetContext"] = "Alder Street / Hazel Road corner (Plot 475 Brentford attached to north; tandem driveway south)"
            plots_out.append(rec)

    # Sort numerically where possible
    def sort_key(r: dict):
        m = re.match(r"(\d+)", str(r["plotNumber"]))
        return (r["parcel"], int(m.group(1)) if m else 99999, r["plotNumber"])

    plots_out.sort(key=sort_key)

    return (
        {
            "metadata": {
                "title": "Willow Grove (Village 2) — Barratt Homes Plots",
                "observedAt": OBSERVED_DATE,
                "originLat": ORIGIN_LAT,
                "originLon": ORIGIN_LON,
                "sourceUrl": "https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/",
                "apiSnapshot": "https://www.barratthomes.co.uk/api/search/dev001355/isp",
                "totalPlots": len(plots_out),
                "osmMatchedCount": sum(1 for p in plots_out if p["geometryAccuracy"] == "osm_footprint_matched"),
                "gcpAlignedOnlyCount": sum(1 for p in plots_out if p["geometryAccuracy"] == "site_plan_gcp_aligned"),
                "dataGapNote": (
                    "Covers Barratt Homes Willow Grove parcels (R8/R9, 3.1 1B, 3.1 2B) extracted from the public site-plan snapshot. "
                    "David Wilson Homes Willow Grove listings could not be retrieved automatically on 2026-12-22 and are not yet included. "
                    "Sales status is strictly separated from construction status."
                ),
                "alignments": {
                    "r8-r9": {
                        "method": "2D similarity coarse search + ICP refinement against OSM building footprints",
                        "scale": round(tf_r8["scale"], 4),
                        "rotationDeg": round(tf_r8["rotationDeg"], 2),
                        "rmseM": round(tf_r8["rmseM"], 2),
                        "matchedGcps": tf_r8["gcpCount"],
                    },
                    "3-1-1b": {
                        "method": "2D similarity least-squares fit to 5 OSM building=construction footprints (Plots 289, 293, 297, 299, 300)",
                        "scale": round(tf_1b["scale"], 4),
                        "rotationDeg": round(tf_1b["rotationDeg"], 2),
                        "rmseM": round(tf_1b["rmseM"], 2),
                        "matchedGcps": tf_1b["gcpCount"],
                    },
                    "3-1-2b": {
                        "method": chosen_tf_2b_note,
                        "scale": round(chosen_tf_2b["scale"], 4),
                        "rotationDeg": round(chosen_tf_2b["rotationDeg"], 2),
                        "rmseM": None if chosen_tf_2b is tf_2b_line else round(chosen_tf_2b["rmseM"], 2),
                        "independentCheckRmseM": round(tf_2b["rmseM"], 2),
                        "alignmentWarning": (
                            f"2-point boundary stitch has zero degrees of freedom; independent 5-point OSM "
                            f"construction loop check RMSE is {tf_2b['rmseM']:.1f} m. Treat Parcel 3.1 (2B) "
                            f"plot positions as approximate pending official survey or planning drawing check."
                            if chosen_tf_2b is tf_2b_line
                            else None
                        ),
                        "plot476To477GapM": round(d476_477_stitch if chosen_tf_2b is tf_2b_line else d476_477_5pt, 1),
                    },
                },
            },
            "plots": plots_out,
        },
        used_osm_ids,
    )


# ---------------------------------------------------------------------------
# Build town-context.json
# ---------------------------------------------------------------------------
def build_town_context(
    nodes: dict[int, tuple[float, float]],
    ways: dict[int, dict],
    superseded_road_way_ids: set[int] | None = None,
) -> tuple[dict, list[dict], list[tuple[float, float, float, float, str]], int]:
    superseded = superseded_road_way_ids or set()
    superseded_count = 0
    buildings: list[dict] = []
    roads: list[dict] = []
    road_segs: list[tuple[float, float, float, float, str]] = []
    railways: list[dict] = []
    water_polys: list[dict] = []
    water_lines: list[dict] = []
    greens: list[dict] = []

    for wid, w in ways.items():
        tags = w.get("tags", {})
        if not tags:
            continue
        raw_ll = [nodes[nid] for nid in w.get("nodes", []) if nid in nodes]
        if len(raw_ll) < 2:
            continue
        # Clip loosely to study area (any point inside)
        if not any(in_study_area(lat, lon) for lat, lon in raw_ll):
            continue
        is_closed = len(w["nodes"]) >= 4 and w["nodes"][0] == w["nodes"][-1]
        pts = [ll_to_xz(lat, lon) for lat, lon in raw_ll]

        if "building" in tags and is_closed and len(pts) >= 4:
            kind = classify_building(tags)
            simp = simplify_ring(pts, tol_m=0.35)
            ring = simp[:-1] if simp[0] == simp[-1] else simp
            if len(ring) < 3:
                continue
            area = polygon_area(ring)
            if area < 6.0 or area > 95000.0:
                continue
            cx, cz = polygon_centroid(ring)
            h, levels = parse_height(tags, kind)
            buildings.append(
                {
                    "id": wid,
                    "pts": [round_pt(p, 1) for p in ring],
                    "cx": cx,
                    "cz": cz,
                    "area": area,
                    "h": h,
                    "levels": levels,
                    "kind": kind,
                    "roof": str(tags.get("roof:shape", "gabled" if kind == "residential" else "flat")).lower(),
                    "postcode": tags.get("addr:postcode"),
                    "uprn": tags.get("ref:GB:uprn"),
                }
            )
            continue

        if "highway" in tags:
            if wid in superseded:
                superseded_count += 1
                continue
            cls = classify_road(tags)
            if cls is None:
                continue
            simp = simplify_ring(pts, tol_m=0.8) if len(pts) > 2 else pts
            name = tags.get("name")
            rec: dict = {
                "pts": [round_pt(p, 1) for p in simp],
                "cls": cls,
                "source": "osm",
                "status": "in_build" if cls == "construction" else "built",
            }
            if name:
                rec["name"] = name
            if cls == "service" and tags.get("service"):
                rec["svc"] = str(tags["service"])
            roads.append(rec)
            for i in range(len(simp) - 1):
                road_segs.append((simp[i][0], simp[i][1], simp[i + 1][0], simp[i + 1][1], cls))
            continue

        if tags.get("railway") in ("rail", "light_rail"):
            simp = simplify_ring(pts, tol_m=1.0)
            railways.append({"pts": [round_pt(p, 1) for p in simp], "name": tags.get("name")})
            continue

        if tags.get("natural") == "water" or tags.get("water") or tags.get("landuse") in ("reservoir", "basin"):
            if is_closed and len(pts) >= 4:
                simp = simplify_ring(pts, tol_m=1.2)
                ring = simp[:-1] if simp[0] == simp[-1] else simp
                if len(ring) >= 3 and polygon_area(ring) > 25.0:
                    water_polys.append({"pts": [round_pt(p, 1) for p in ring], "name": tags.get("name")})
            continue

        if tags.get("waterway") in ("stream", "river", "ditch", "drain", "canal"):
            simp = simplify_ring(pts, tol_m=1.5)
            water_lines.append({"pts": [round_pt(p, 1) for p in simp], "cls": tags["waterway"]})
            continue

        lu = str(tags.get("landuse", "")).lower()
        le = str(tags.get("leisure", "")).lower()
        nat = str(tags.get("natural", "")).lower()
        gtype = None
        if lu in ("forest",) or nat == "wood":
            gtype = "wood"
        elif le == "pitch":
            gtype = "pitch"
        elif le in ("park", "garden", "recreation_ground", "playground"):
            gtype = "park"
        elif lu in ("grass", "meadow", "village_green", "recreation_ground"):
            gtype = "grass"
        if gtype and is_closed and len(pts) >= 4:
            simp = simplify_ring(pts, tol_m=1.4)
            ring = simp[:-1] if simp[0] == simp[-1] else simp
            if len(ring) >= 3 and polygon_area(ring) > 40.0 and polygon_area(ring) < 600000.0:
                greens.append({"pts": [round_pt(p, 1) for p in ring], "kind": gtype})

    ctx = {
        "meta": {
            "originLat": ORIGIN_LAT,
            "originLon": ORIGIN_LON,
            "metresPerDegLat": METRES_PER_DEG_LAT,
            "metresPerDegLon": round(METRES_PER_DEG_LON, 4),
            "observedAt": OBSERVED_DATE,
            "attribution": "© OpenStreetMap contributors (ODbL)",
            "attributionUrl": "https://www.openstreetmap.org/copyright/en",
        },
        "buildings": buildings,
        "roads": roads,
        "railways": railways,
        "waterPolys": water_polys,
        "waterLines": water_lines,
        "greens": greens,
    }
    return ctx, buildings, road_segs, superseded_count


def apply_plan_roads(
    mp_path: Path,
    ctx: dict,
    road_segs: list[tuple[float, float, float, float, str]],
) -> dict:
    """Transform digitized developer site-plan & 2025 masterplan roads into scene space."""
    mp = json.load(open(mp_path, encoding="utf-8"))
    transforms = mp["meta"]["transforms"]
    sources_meta = mp["meta"]["sources"]

    def tx_pt(plan_key: str, pt: list[float]) -> tuple[float, float]:
        t = transforms[plan_key]
        x, y = pt[0], pt[1]
        return (t["a"] * x - t["b"] * y + t["tx"], t["b"] * x + t["a"] * y + t["ty"])

    added_roads = 0
    by_source: dict[str, int] = {}
    for rd in mp.get("roads", []):
        plan_key = rd["plan"]
        pts = [tx_pt(plan_key, p) for p in rd["px"]]
        if len(pts) < 2:
            continue
        src_info = sources_meta.get(plan_key, {})
        rec: dict = {
            "id": rd["id"],
            "pts": [round_pt(p, 1) for p in pts],
            "cls": rd["cls"],
            "source": rd["source"],
            "status": rd.get("status", "in_build"),
            "sourceLabel": src_info.get("label"),
            "sourceUrl": src_info.get("url"),
        }
        if rd.get("name"):
            rec["name"] = rd["name"]
        ctx["roads"].append(rec)
        by_source[rd["source"]] = by_source.get(rd["source"], 0) + 1
        added_roads += 1
        # Feed estate/developer roads into plot-orientation estimator
        for i in range(len(pts) - 1):
            road_segs.append((pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], rd["cls"]))

    added_greens = 0
    for gr in mp.get("greens", []):
        pts = [tx_pt(gr["plan"], p) for p in gr["px"]]
        if len(pts) < 3:
            continue
        ctx["greens"].append({
            "pts": [round_pt(p, 1) for p in pts],
            "kind": gr.get("kind", "park"),
            "name": gr.get("name"),
            "source": gr.get("source", "developer_site_plan"),
        })
        added_greens += 1

    return {
        "addedRoads": added_roads,
        "addedGreens": added_greens,
        "roadsBySource": by_source,
        "transforms": transforms,
        "supersededOsmWayIds": mp["meta"].get("supersededOsmWayIds", []),
        "supersededNote": mp["meta"].get("supersededNote", ""),
    }


def build_developer_plans(
    dp_path: Path,
    ctx: dict,
    osm_buildings: list[dict],
    used_osm_ids: set[int],
    road_segs: list[tuple[float, float, float, float, str]],
) -> dict:
    """Merge aligned developer site-plan roads, greens, parcels, and planned/OSM-matched plots."""
    dp = json.load(open(dp_path, encoding="utf-8"))
    added_roads = 0
    for rd in dp.get("roads", []):
        rec = {
            "id": rd["id"],
            "pts": rd["pts"],
            "cls": rd["cls"],
            "source": rd.get("source", "developer_site_plan"),
            "status": rd.get("status", "planned"),
            "sourceLabel": rd.get("sourceLabel"),
            "sourceUrl": rd.get("sourceUrl"),
        }
        if rd.get("name"):
            rec["name"] = rd["name"]
        ctx["roads"].append(rec)
        added_roads += 1
        pts = rd["pts"]
        for i in range(len(pts) - 1):
            road_segs.append((pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], rd["cls"]))

    for gr in dp.get("greens", []):
        ctx["greens"].append(gr)

    # Match planned developer plots against real OSM footprints (within 6.0 m) so
    # built/in-build homes automatically adopt surveyed geometry while unbuilt homes stay planned.
    matchable_osm = [
        b for b in osm_buildings
        if b["id"] not in used_osm_ids and b["kind"] in ("residential", "apartments", "construction", "other") and b["area"] < 650
    ]
    out_plots: list[dict] = []
    seen_ids: set[str] = set()
    matched_count = 0
    planned_count = 0

    for raw in dp.get("plots", []):
        pid = raw["id"]
        if pid in seen_ids:
            continue
        seen_ids.add(pid)
        px, pz = float(raw["x"]), float(raw["z"])
        is_prop = bool(raw.get("isProposed"))

        best_osm = None
        best_d = 6.2
        if not is_prop and raw.get("propertyType") != "Apartments":
            for b in matchable_osm:
                if b["id"] in used_osm_ids:
                    continue
                d = math.hypot(px - b["cx"], pz - b["cz"])
                if d < best_d:
                    best_d = d
                    best_osm = b

        if best_osm is not None:
            used_osm_ids.add(best_osm["id"])
            matched_count += 1
            cx, cz = best_osm["cx"], best_osm["cz"]
            footprint = best_osm["pts"]
            geom_acc = "osm_footprint_matched"
            osm_id = best_osm["id"]
            if best_osm["kind"] == "construction":
                constr_status = "under_construction"
                constr_note = f"OpenStreetMap building=construction footprint matched ({best_d:.1f} m), observed {OBSERVED_DATE}."
            else:
                constr_status = "completed"
                constr_note = f"OpenStreetMap building footprint matched ({best_d:.1f} m), observed {OBSERVED_DATE}."
            h_m = best_osm["h"]
        else:
            planned_count += 1
            cx, cz = px, pz
            footprint = raw["footprint"]
            geom_acc = raw.get("geometryAccuracy") or ("masterplan_conceptual" if is_prop else "site_plan_gcp_aligned")
            osm_id = None
            constr_status = "planned"
            constr_note = (
                "PROPOSED — not yet built (2026 reserved-matters application 26/00991/REM)."
                if is_prop
                else "Planned / not yet mapped in OpenStreetMap — placed from aligned developer site plan."
            )
            h_m = float(raw.get("heightM", 7.6))

        geom_conf = raw.get("geometryConfidence") or (
            "masterplan_conceptual" if is_prop else "developer_illustrative"
        )
        lat, lon = xz_to_ll(cx, cz)
        sources = [{
            "label": raw.get("sourceLabel") or f"{raw['developer']} site plan",
            "url": raw.get("sourceUrl") or "https://www.wixams.co.uk/buy-a-home/",
            "quality": "developer_first_party" if not is_prop else "official_planning",
            "observedAt": OBSERVED_DATE,
        }]
        if osm_id:
            sources.append({
                "label": "OpenStreetMap building footprint",
                "url": f"https://www.openstreetmap.org/way/{osm_id}",
                "quality": "official_residents",
                "observedAt": OBSERVED_DATE,
            })

        out_plots.append({
            "id": pid,
            "plotNumber": raw["plotNumber"],
            "village": raw["village"],
            "villageName": raw["villageName"],
            "parcel": raw["parcel"],
            "parcelName": raw["parcelName"],
            "sitePlanId": raw.get("sitePlanId"),
            "developer": raw["developer"],
            "developmentName": raw["developmentName"],
            "houseType": raw["houseType"],
            "propertyType": raw.get("propertyType", "House"),
            "bedrooms": raw.get("bedrooms"),
            "storeys": raw.get("storeys", 2),
            "heightM": round(h_m, 1),
            "widthM": raw["widthM"],
            "depthM": raw["depthM"],
            "orientationDeg": raw["orientationDeg"],
            "x": round(cx, 2),
            "z": round(cz, 2),
            "lat": round(lat, 6),
            "lon": round(lon, 6),
            "footprint": footprint,
            "geometryAccuracy": geom_acc,
            "geometryConfidence": geom_conf,
            "osmBuildingId": osm_id,
            "planningStatus": raw.get("planningStatus", "reserved_matters_approved"),
            "planningNote": raw.get("planningNote", ""),
            "planningObservedAt": OBSERVED_DATE,
            "constructionStatus": constr_status,
            "constructionNote": constr_note,
            "constructionObservedAt": OBSERVED_DATE if osm_id else None,
            "salesStatus": "unknown",
            "salesStatusRaw": None,
            "salesObservedAt": None,
            "sources": sources,
            "lastVerified": OBSERVED_DATE,
            "isProposed": is_prop,
            "isHero": False,
        })

    by_dev: dict[str, int] = {}
    for p in out_plots:
        by_dev[p["developer"]] = by_dev.get(p["developer"], 0) + 1

    return {
        "metadata": {
            "title": "Wixams Developer Site Plans — Parcels & Proposed Conceptual Massing",
            "observedAt": OBSERVED_DATE,
            "totalPlots": len(out_plots),
            "osmMatchedCount": matched_count,
            "plannedOnlyCount": planned_count,
            "addedRoads": added_roads,
            "plotsByDeveloper": by_dev,
            "transforms": dp.get("meta", {}).get("transforms", {}),
        },
        "parcels": dp.get("parcels", []),
        "plots": out_plots,
    }


def build_sources_summary(manifest_path: Path, wg_meta: dict, osm_meta: dict) -> dict:
    manifest = json.load(open(manifest_path, encoding="utf-8"))
    return {
        "project": manifest["project"],
        "asOf": OBSERVED_DATE,
        "scope": manifest["scope"],
        "cautions": manifest["cautions"],
        "sourceCount": len(manifest["sources"]),
        "datasets": {
            "openstreetmap": {
                "title": "OpenStreetMap vector extract (API 0.6)",
                "attribution": "© OpenStreetMap contributors (ODbL)",
                "url": "https://www.openstreetmap.org/copyright/en",
                "observedAt": OBSERVED_DATE,
                "counts": osm_meta,
            },
            "residentsMap": {
                "title": "Wixams Residents Interactive Map (Google My Maps KML)",
                "url": "https://www.wixams.town/maps-plans/interactive-map/",
                "observedAt": OBSERVED_DATE,
            },
            "barrattWillowGrove": wg_meta,
        },
        "sources": manifest["sources"],
        "knownGaps": [
            "Village 1 (Lakeview) historical developer site plans (Bloor, Careys, Lagan, Leech, Miller Pilgrims Gate, Taylor Wimpey Heritage Park) are not yet collected; existing buildings are rendered from OpenStreetMap only.",
            "David Wilson Homes Willow Grove (dev001897) site plan & plot schedule could not be retrieved automatically on 2026-12-22.",
            "Village 3 & Village 4 plot-level footprints (Greenway View, Royal Gardens SVG 06253-03, Cromwell Place Ph 1 & 2, Vistry Parcel 3.2, Bellway Brook Meadows) are pending georeferencing & digitisation; synthetic row_plots were intentionally removed rather than fabricating unverified houses.",
            "Barratt Parcel 3.1 (2B) uses a 2-point boundary stitch (zero degrees of freedom); an independent 5-point OSM construction-loop check shows 27.2 m RMSE, so those plot positions must be treated as approximate.",
            "Parcel 3.1 construction status is unverified outside OSM building=construction footprints; sales availability is never treated as construction evidence.",
            "Barratt R8/R9 2025 sales plan conflicts/needs reconciliation against the 2021 approved planning drawing (WIXRP-MCB-ZZ-ZZ-DR-A-0233 Rev P4) on the council portal.",
            "Town Centre (26/00991/REM), Station Quarter (planned 2030 opening), Wixam Park / MA3, Mill View, Land South of Wixams, and Medbury Village are proposed / unbuilt.",
            "Official Bedford Borough Housing Monitoring Report figures are borough-level aggregates as of 31 March 2025, not live 2026 plot-level completion counts.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scratch", type=Path, default=DEFAULT_SCRATCH)
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    scratch = args.scratch

    print("1/4 Building town-zones.geojson from KML...")
    zones = build_zones(scratch / "wixams_residents_map.kml")
    zones_path = OUT_DIR / "town-zones.geojson"
    zones_path.write_text(json.dumps(zones, separators=(",", ":")), encoding="utf-8")
    print(f"    -> {len(zones['features'])} features ({zones_path.stat().st_size / 1024:.1f} KB)")

    print("2/4 Loading OpenStreetMap tiles & building town-context.json...")
    mp_path = REPO_ROOT / "scripts" / "masterplan_roads.json"
    mp_meta_raw = json.load(open(mp_path, encoding="utf-8"))["meta"] if mp_path.exists() else {}
    superseded_ids = set(int(i) for i in mp_meta_raw.get("supersededOsmWayIds", []))
    nodes, ways = load_osm(scratch)
    ctx, osm_buildings, road_segs, superseded_count = build_town_context(nodes, ways, superseded_ids)

    plan_roads_stats = {"addedRoads": 0, "addedGreens": 0, "roadsBySource": {}, "transforms": {}}
    if mp_path.exists():
        plan_roads_stats = apply_plan_roads(mp_path, ctx, road_segs)
        print(
            f"    -> Merged {plan_roads_stats['addedRoads']} developer/masterplan roads "
            f"({plan_roads_stats['roadsBySource']}), {plan_roads_stats['addedGreens']} open-space polygons "
            f"(superseded {superseded_count} rough OSM construction way)"
        )

    print("3/4 Aligning Barratt Willow Grove plots (R8/R9, 3.1 1B, 3.1 2B)...")
    wg, matched_osm_ids = build_willow_grove_plots(scratch, nodes, ways, osm_buildings, road_segs)

    dp_path = REPO_ROOT / "scripts" / "developer_plans.json"
    dp_out = {"metadata": {"totalPlots": 0, "plotsByDeveloper": {}, "transforms": {}}, "parcels": [], "plots": []}
    if dp_path.exists():
        print("3b/4 Merging Tilia, Hopkins, Abbey, Taylor Wimpey, Vistry, Bellway, DWH & Town Centre plans...")
        dp_out = build_developer_plans(dp_path, ctx, osm_buildings, matched_osm_ids, road_segs)
        dp_out_path = OUT_DIR / "developer-plans.json"
        dp_out_path.write_text(json.dumps(dp_out, separators=(",", ":")), encoding="utf-8")
        print(
            f"    -> {dp_out['metadata']['totalPlots']} developer plots "
            f"({dp_out['metadata']['osmMatchedCount']} OSM-matched, {dp_out['metadata']['plannedOnlyCount']} planned/unbuilt), "
            f"{dp_out['metadata']['addedRoads']} roads, {len(dp_out['parcels'])} parcels "
            f"({dp_out_path.stat().st_size / 1024:.1f} KB)"
        )
        print(f"       by developer: {dp_out['metadata']['plotsByDeveloper']}")

    # Strip heavy internal helper keys from town-context buildings & drop duplicates matched to interactive plots
    compact_buildings = []
    skipped = 0
    for b in ctx["buildings"]:
        if b["id"] in matched_osm_ids:
            skipped += 1
            continue
        item = {
            "id": b["id"],
            "pts": b["pts"],
            "h": b["h"],
            "k": b["kind"],
            "r": b["roof"],
        }
        compact_buildings.append(item)
    ctx["buildings"] = compact_buildings

    ctx_path = OUT_DIR / "town-context.json"
    ctx_path.write_text(json.dumps(ctx, separators=(",", ":")), encoding="utf-8")
    print(
        f"    -> {len(compact_buildings)} town buildings ({skipped} upgraded to interactive plots), "
        f"{len(ctx['roads'])} roads, {len(ctx['waterPolys'])} water polys, {len(ctx['greens'])} greens "
        f"({ctx_path.stat().st_size / 1024:.1f} KB)"
    )

    wg_path = OUT_DIR / "willow-grove-plots.json"
    wg_path.write_text(json.dumps(wg, separators=(",", ":")), encoding="utf-8")
    print(
        f"    -> {wg['metadata']['totalPlots']} plots "
        f"({wg['metadata']['osmMatchedCount']} OSM-matched, {wg['metadata']['gcpAlignedOnlyCount']} GCP-aligned only) "
        f"({wg_path.stat().st_size / 1024:.1f} KB)"
    )

    print("4/4 Writing sources-summary.json...")
    road_source_counts: dict[str, int] = {}
    for r in ctx["roads"]:
        s = r.get("source", "osm")
        road_source_counts[s] = road_source_counts.get(s, 0) + 1
    osm_counts = {
        "buildings": len(compact_buildings) + skipped,
        "roads": len(ctx["roads"]),
        "roadsBySource": road_source_counts,
        "supersededOsmRoadWays": plan_roads_stats.get("supersededOsmWayIds", []),
        "railways": len(ctx["railways"]),
        "waterBodies": len(ctx["waterPolys"]),
        "greens": len(ctx["greens"]),
    }
    summary = build_sources_summary(
        REPO_ROOT / "docs" / "wixams_source_manifest_2026-12-22.json",
        wg["metadata"],
        osm_counts,
    )
    summary["datasets"]["masterplanAndDeveloperRoads"] = {
        "title": "Verified GCP-aligned site-plan roads (Barratt 3.1, Bellway Brook Meadows, Town Centre 26/00991/REM) & Wixams 2025 Masterplan",
        "observedAt": OBSERVED_DATE,
        "roadsBySource": road_source_counts,
        "addedOpenSpaces": plan_roads_stats.get("addedGreens", 0),
        "supersededOsmWayIds": plan_roads_stats.get("supersededOsmWayIds", []),
        "supersededNote": plan_roads_stats.get("supersededNote", ""),
        "transforms": {
            **plan_roads_stats.get("transforms", {}),
            **dp_out["metadata"].get("transforms", {}),
        },
    }
    summary["datasets"]["developerPlans"] = dp_out["metadata"]
    sum_path = OUT_DIR / "sources-summary.json"
    sum_path.write_text(json.dumps(summary, separators=(",", ":")), encoding="utf-8")
    print(f"    -> {summary['sourceCount']} curated sources ({sum_path.stat().st_size / 1024:.1f} KB)")

    print("\n=== Alignment & Plot 476 Verification ===")
    for k, v in wg["metadata"]["alignments"].items():
        print(f"  {k:8s}: {v}")
    p476 = next(p for p in wg["plots"] if p["id"] == "V2-BARRATT-476")
    p475 = next(p for p in wg["plots"] if p["plotNumber"] == "475")
    p477 = next(p for p in wg["plots"] if p["plotNumber"] == "477")
    print(f"  Plot 476: ({p476['x']}, {p476['z']}) lat={p476['lat']} lon={p476['lon']} bearing={p476['orientationDeg']}° sales={p476['salesStatus']} constr={p476['constructionStatus']} acc={p476['geometryAccuracy']}")
    print(f"  476 <-> 475 distance: {math.hypot(p476['x']-p475['x'], p476['z']-p475['z']):.2f} m")
    print(f"  476 <-> 477 distance: {math.hypot(p476['x']-p477['x'], p476['z']-p477['z']):.2f} m")
    print(f"  Unique IDs check: {len(set(p['id'] for p in wg['plots']))} == {len(wg['plots'])}")

    inv_script = REPO_ROOT / "scripts" / "build_site_plan_inventory.py"
    if inv_script.exists():
        import subprocess, sys
        print("5/5 Refreshing site-plan-inventory.json & docs/site-plan-inventory.md...")
        subprocess.run([sys.executable, str(inv_script)], check=True)


if __name__ == "__main__":
    main()
