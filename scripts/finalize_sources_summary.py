#!/usr/bin/env python3
"""
Refreshes post-merge fields in public/data/sources-summary.json so they match
the unified outputs written by apply_unified_layout.py and realign_barratt_2b.py.

Runs after apply_unified_layout.py inside scripts/regenerate_data.py.
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DATA = REPO / "public" / "data"
LOCKED = REPO / "scripts" / "developer_plans_locked.json"

BARRATT_DATA_GAP_NOTE = (
    "Covers Barratt Homes Willow Grove active ISP plots (R8/R9, 3.1 1B, 3.1 2B) plus approved "
    "Parcel 3.1 Phase 1 (CB/22/00880/RM, V41005-102Q) & Phase 2 Oct 2026 (CB/26/02062/VOC, "
    "V41009-102-O) footprints for both Barratt and David Wilson Homes, Bedford Borough "
    "20/02603/MAR R6–R7 & R1a (planned CAD + built OSM), AND live captured David Wilson Homes "
    "Willow Grove ISP retail data (dwh.co.uk dev001897 snapshot 2026-12-25: 429 records, 3 "
    "georeferenced interactive site plans 3.1, R7 & 3.1 2D, and Nov 2025 overall plan)."
)

BARRATT_2B_ALIGNMENT_WARNING = (
    "Re-aligned onto 6 shared Parcel 3.1 (1B) ghost-house & junction GCPs along Hazel Rd / Alder St "
    "(sub-metre fit & check RMSE)."
)

MASTERPLAN_ROADS_TITLE = (
    "Verified GCP-aligned site-plan roads (Barratt 3.1, Greenway View, Abbey Royal Gardens, "
    "Taylor Wimpey Ph 2, Vistry Parcel 3.2, Bellway Brook Meadows, Town Centre 26/00991/REM) "
    "& Wixams 2025 Masterplan"
)

DEV_PLANS_TITLE = (
    "Wixams Unified Developer Site Plans — Digitised Buildings & Proposed Town Centre"
)

KNOWN_GAPS = [
    "Urban&Civic Exhibition Boards V13 (April 2026) Board 5 Illustrative Masterplan (check RMSE 14.08 m) and Board 3 Town Centre plan (check RMSE 1.81 m vs Willow Grove Primary School) are committed & georeferenced; OS5 & OS8 landscaping vignettes are saved non-georeferenced. Note a 17–48 m offset between Board 3 Town Centre and earlier rough fit-only 26/00991/REM conceptual blocks.",
    "Bedford Borough Council Tier-1 approved layouts P1–P8 (21/02615/MAR, 21/01440/MAR, 23/01008/MAR, 19/00546/MAR, 19/02071/MAR, 17/02486/MAR, 17/00854/MAR, 18/00101/MAR) are acquired locally, SHA-256 catalogued, and georeferenced at 0.39–1.19 m independent check RMSE. 11 uncovered Bellway Parcel 4 buildings (~21 est. units) were extracted cleanly with zero overlaps; built historic parcels (V4.5, R2, R3/R4, R5/R6, R10) rely on existing OSM footprints without duplication.",
    "Parcel V3.3 label verified against Bedford Borough 23/00201/MAR (V01/V03A): the U-shaped 4FE primary school sits strictly north of Town Centre (Willow Grove Primary School, OSM 1435124048). Parcel V3.3 south of Town Centre remains unallocated future housing on both the 2025 Masterplan and April 2026 V13 Masterplan (no synthetic houses generated).",
    "David Wilson Homes live retail sales listings & interactive site plans on dwh.co.uk (dev001897: 3.1, R7, 3.1 2D, plus Nov 2025 Overall plan) were captured directly on 2026-12-25 (429 ISP records; 3.1, R7 & 3.1 2D georeferenced to 0.28–1.30 m check RMSE). Note: 107 future-release Parcel 3.1 Phase 2 plots are not yet in the live ISP feed, and the Nov 2025 overall marketing aerial is kept non-georeferenced due to inter-parcel scale distortion.",
    "Vistry / Amplius Parcel 3.2 North (BorBPC65/4/20) is approximately georeferenced (fit RMSE 4.17 m, independent check RMSE 5.76 m) pending official council CAD/survey tie-in.",
    "Barratt Parcel 3.1 (2B) is aligned onto 6 shared 1B ghost-house GCPs (fit RMSE 0.35 m, check RMSE 0.24 m); official Parcel 3.1 Phase 2 Rev O CAD (V41009-102-O) is also overlaid (fit 1.24 m, check 2.03 m).",
    "Village 1 (Lakeview) historical developer site plans (Bloor, Careys, Lagan, Leech, Taylor Wimpey Heritage Park) remain missing from the public archive; Miller Homes Pilgrims Gate archived brochure (plots 1–113, explicitly marked 'not to scale') is catalogued non-georeferenced. Existing 1,407 Lakeview buildings render from OpenStreetMap.",
    "Remaining southern Village 4 (Harrowden Green) parcels outside 23/01008/MAR and 19/00546/MAR render from OpenStreetMap only.",
    "Physical construction status outside OSM building=construction / completed footprints remains unverified; retail sales status is never treated as construction evidence.",
    "Roof shapes and heights for digitised developer buildings are illustrative schematic extrusions pending detailed approved elevation drawings.",
    "Town Centre (26/00991/REM / CB/26/01666/RM), Station Quarter (planned 2030 opening), Wixam Park / MA3, Mill View, Land South of Wixams, and Medbury Village are proposed / unbuilt.",
    "Official Bedford Borough Housing Monitoring Report figures are borough-level aggregates as of 31 March 2025, not live 2026 plot-level completion counts.",
]


def main() -> None:
    sum_path = DATA / "sources-summary.json"
    summary = json.load(open(sum_path, encoding="utf-8"))
    ctx = json.load(open(DATA / "town-context.json", encoding="utf-8"))
    dp = json.load(open(DATA / "developer-plans.json", encoding="utf-8"))
    wg = json.load(open(DATA / "willow-grove-plots.json", encoding="utf-8"))
    locked = json.load(open(LOCKED, encoding="utf-8"))

    roads_by_source: dict[str, int] = {}
    superseded_osm_roads = 0
    for r in ctx.get("roads", []):
        s = r.get("source", "osm")
        roads_by_source[s] = roads_by_source.get(s, 0) + 1
        if s == "osm" and r.get("sup"):
            superseded_osm_roads += 1

    superseded_osm_buildings = sum(1 for b in ctx.get("buildings", []) if b.get("sup"))
    dev_road_count = sum(1 for r in ctx.get("roads", []) if r.get("source") == "developer_site_plan")

    osm_counts = summary["datasets"]["openstreetmap"]["counts"]
    osm_counts["buildings"] = len(ctx.get("buildings", []))
    osm_counts["roads"] = len(ctx.get("roads", []))
    osm_counts["roadsBySource"] = roads_by_source
    osm_counts["greens"] = len(ctx.get("greens", []))
    osm_counts["supersededOsmBuildings"] = superseded_osm_buildings
    if superseded_osm_roads > 0:
        osm_counts["supersededOsmRoads"] = superseded_osm_roads
    else:
        osm_counts.pop("supersededOsmRoads", None)

    wg_meta = wg["metadata"]
    alignments = json.loads(json.dumps(wg_meta["alignments"]))
    if "3-1-2b" in alignments:
        alignments["3-1-2b"]["alignmentWarning"] = BARRATT_2B_ALIGNMENT_WARNING

    bwg = summary["datasets"]["barrattWillowGrove"]
    for key in ("totalPlots", "osmMatchedCount", "gcpAlignedOnlyCount"):
        bwg[key] = wg_meta[key]
    bwg["dataGapNote"] = BARRATT_DATA_GAP_NOTE
    bwg["alignments"] = alignments

    tfs = locked.get("transforms", {})
    mp_ds = summary["datasets"]["masterplanAndDeveloperRoads"]
    mp_ds["title"] = MASTERPLAN_ROADS_TITLE
    mp_ds["roadsBySource"] = roads_by_source
    mp_ds["transforms"] = tfs

    dp_meta = dict(dp["metadata"])
    dp_meta["title"] = DEV_PLANS_TITLE
    dp_meta["addedRoads"] = dev_road_count
    dp_meta["transforms"] = tfs
    summary["datasets"]["developerPlans"] = dp_meta

    summary["knownGaps"] = KNOWN_GAPS

    sum_path.write_text(json.dumps(summary, separators=(",", ":")), encoding="utf-8")
    print(
        f"Finalized sources-summary.json: {osm_counts['roads']} roads "
        f"(dev={dev_road_count}, sup_osm_roads={superseded_osm_roads}), "
        f"{superseded_osm_buildings} superseded OSM buildings, {len(tfs)} transforms"
    )


if __name__ == "__main__":
    main()
