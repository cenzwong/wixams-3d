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
    "Covers Barratt Homes Willow Grove parcels (R8/R9, 3.1 1B, 3.1 2B) extracted from the public "
    "site-plan snapshot. David Wilson Homes Willow Grove approved planning layouts (20/02603/MAR "
    "Parcels R6–R7 & R1a, plus 23/01616/M73 S73 overall) are now archived in public/site-plans/ and "
    "georeferenced in developer-plans.json; live retail sales availability on dwh.co.uk remains "
    "Incapsula-gated."
)

BARRATT_2B_ALIGNMENT_WARNING = (
    "Re-aligned from old 2-point stitch (27.18 m check error) onto validated 10-GCP fit "
    "(fit RMSE 4.77 m; 8-plot 1B ghost-house check RMSE 16.78 m). Plot 467 NW anchor merits "
    "final survey verification."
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
    "David Wilson Homes live retail sales listings on dwh.co.uk (dev001897) remain behind an Incapsula anti-bot gate, so live retail sales status is unknown. Official approved council planning layouts (Bedford Borough 20/02603/MAR R6–R7 & R1a, and 23/01616/M73 S73 overall) ARE archived in public/site-plans/, georeferenced, and digitised (43 DWH R6–R7 building blocks).",
    "Vistry / Amplius Parcel 3.2 North (BorBPC65/4/20) is approximately georeferenced (fit RMSE 13.51 m, independent check RMSE 16.35 m) pending official council CAD/survey tie-in; merged roof blocks represent ~95 estimated units across the 133-home permission.",
    "Barratt Parcel 3.1 (2B) was re-aligned from the old 2-point stitch (27.18 m error) onto a validated 10-GCP fit (fit RMSE 4.77 m; 8-point 1B ghost-house check RMSE 16.78 m). Plot 467 NW anchor still merits verification against official council drawings.",
    "Village 1 (Lakeview) historical developer site plans (Bloor, Careys, Lagan, Leech, Miller Pilgrims Gate, Taylor Wimpey Heritage Park) are not yet collected; existing buildings render from OpenStreetMap.",
    "Physical construction status outside OSM building=construction footprints remains unverified; retail sales status is never treated as construction evidence.",
    "Roof shapes and heights for digitised developer buildings are illustrative schematic extrusions pending detailed approved elevation drawings.",
    "Town Centre (26/00991/REM), Station Quarter (planned 2030 opening), Wixam Park / MA3, Mill View, Land South of Wixams, and Medbury Village are proposed / unbuilt.",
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
