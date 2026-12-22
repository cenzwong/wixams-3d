#!/usr/bin/env python3
"""
Builds the canonical Priority 1 Developer Site Plan Inventory & Conflict Registry:
  - public/data/site-plan-inventory.json (consumed by the web app)
  - docs/site-plan-inventory.md          (human-readable engineering audit log)

Derives exact georeferenced corner coordinates (cornersXZ = [TL, TR, BR, BL])
directly from the verified 2D similarity transforms stored in
scripts/masterplan_roads.json and scripts/developer_plans.json. Never reports
zero error when degrees of freedom are zero or unvalidated.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MP_PATH = REPO / "scripts" / "masterplan_roads.json"
DP_PATH = REPO / "scripts" / "developer_plans.json"
WG_PATH = REPO / "public" / "data" / "willow-grove-plots.json"
OUT_JSON = REPO / "public" / "data" / "site-plan-inventory.json"
OUT_MD = REPO / "docs" / "site-plan-inventory.md"
OBSERVED_DATE = "2026-12-22"


def apply_tf(tf: dict, u: float, v: float) -> list[float]:
    return [
        round(tf["a"] * u - tf["b"] * v + tf["tx"], 2),
        round(tf["b"] * u + tf["a"] * v + tf["ty"], 2),
    ]


def corners_from_transform(tf: dict, width: int, height: int) -> list[list[float]]:
    """Return [TL, TR, BR, BL] world (x, z) coordinates for an image of (width x height)."""
    return [
        apply_tf(tf, 0, 0),
        apply_tf(tf, width, 0),
        apply_tf(tf, width, height),
        apply_tf(tf, 0, height),
    ]


def parcel_bbox_corners(pts: list[list[float]]) -> list[list[float]]:
    xs = [p[0] for p in pts]
    zs = [p[1] for p in pts]
    min_x, max_x = round(min(xs), 1), round(max(xs), 1)
    min_z, max_z = round(min(zs), 1), round(max(zs), 1)
    return [[min_x, min_z], [max_x, min_z], [max_x, max_z], [min_x, max_z]]


def build_inventory() -> dict:
    mp = json.load(open(MP_PATH, encoding="utf-8"))
    dp = json.load(open(DP_PATH, encoding="utf-8"))
    wg = json.load(open(WG_PATH, encoding="utf-8"))

    mp_tfs = mp["meta"]["transforms"]
    mp_srcs = mp["meta"]["sources"]
    dp_tfs = dp["meta"]["transforms"]
    wg_aligns = wg["metadata"]["alignments"]
    parcels_by_id = {p["id"]: p for p in dp["parcels"]}

    tf_1b = mp_tfs["barratt_31_1b"]
    w1b, h1b = mp_srcs["barratt_31_1b"]["imageSize"]
    tf_2b = mp_tfs["barratt_31_2b"]
    w2b, h2b = mp_srcs["barratt_31_2b"]["imageSize"]
    tf_mp25 = mp_tfs["masterplan_2025"]
    wmp, hmp = mp_srcs["masterplan_2025"]["imageSize"]

    bm_tf = dp_tfs["bellway_brook_meadows"]
    tc_tf = dp_tfs["town_centre_26_00991"]
    wg_2b_check = wg_aligns["3-1-2b"]

    plans: list[dict] = [
        # --- VILLAGE 2: WILLOW GROVE ---
        {
            "id": "v2-barratt-r8r9-2021-planning",
            "title": "Willow Grove Parcels R8–R9 Revised Site Layout Plan",
            "developer": "Barratt Homes / McBains",
            "development": "Willow Grove",
            "phase": "Parcels R8–R9",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "1_approved_planning",
            "drawingRef": "WIXRP-MCB-ZZ-ZZ-DR-A-0233",
            "revision": "D5-P4 (PP3 SV)",
            "planningRef": "Check Central Bedfordshire / Bedford portal for post-2021 amendments",
            "drawingDate": "2021-08-09",
            "format": "PDF",
            "url": "https://cms-centralbedfordshire-uk.azeusconvene.com/data/9bfdfb98-2f5d-4a26-b594-e0f1d628e014/parts/6.5%20WIXRP-MCB-ZZ-ZZ-DR-A-0233-D5-P4-Site%20layout%20Plan-Parcels%20R8-R9%20Revised%20-%2009.08.2021%20PP3%20%20SV.pdf",
            "coverageStatus": "catalogued_not_georeferenced",
            "geometryConfidence": "verified_approved",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "osm_corroborated_partial",
            "alignment": {
                "method": "Not yet raster-georeferenced; used to corroborate R8/R9 OSM-matched plots",
                "rmseM": None,
                "warning": "Compare against post-2021 amendments and the 2025 Barratt sales site plan before treating every plot detail as final.",
            },
            "notes": "Authoritative 2021 formal site layout drawing for Willow Grove R8–R9. Conflicts/changes vs 2025 sales plan must be investigated rather than silently overridden.",
        },
        {
            "id": "v2-barratt-r8r9-2025-sales",
            "title": "Barratt Homes R8/R9 Interactive Sales Site Plan",
            "developer": "Barratt Homes",
            "development": "Willow Grove",
            "phase": "Parcels R8–R9",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "2_developer_site_plan",
            "drawingRef": "dev001355-r8-r9 (web snapshot)",
            "revision": "Snapshot 2026-12-22",
            "planningRef": "Cross-check against WIXRP-MCB-ZZ-ZZ-DR-A-0233",
            "drawingDate": "2026-12-22",
            "format": "PNG",
            "url": "https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/",
            "coverageStatus": "catalogued_not_georeferenced",
            "geometryConfidence": "developer_illustrative",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "pin_aligned_osm_matched",
            "alignment": {
                "method": "Plot pins aligned via 2D similarity + ICP against 109 OSM buildings (RMSE 1.60 m); raster image overlay transform not yet independently picked",
                "rmseM": 1.60,
                "gcpCount": 109,
                "warning": "Plot pins are aligned, but the underlying PNG raster corners are not yet georeferenced. Do not use Config 0 lat/lon bounds (distorted span).",
            },
            "notes": "142 plot records extracted from Barratt public snapshot; 109+ match existing OSM buildings. Marketing plan does not override approved planning drawings.",
        },
        {
            "id": "v2-barratt-31-1b-sales",
            "title": "Barratt Homes Parcel 3.1 (1B) Site Plan",
            "developer": "Barratt Homes",
            "development": "Willow Grove",
            "phase": "Parcel 3.1 — Phase 1B (incl. Plot 476 Norbury)",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "2_developer_site_plan",
            "drawingRef": "dev001355-3.1-1b",
            "revision": "Snapshot 2026-12-22",
            "planningRef": "Pending exact RM revision check on council portal",
            "drawingDate": "2026-12-22",
            "format": "PNG",
            "url": "https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "developer_illustrative",
            "planningStatus": "unknown_revision",
            "plotDigitisationStatus": "pin_aligned_partial",
            "overlayAsset": {
                "localPath": "./site-plans/barratt_31_1b.jpg",
                "imageSize": [w1b, h1b],
                "licensing": "third_party_local_only",
            },
            "alignment": {
                "method": tf_1b["method"],
                "rmseM": tf_1b["rmseM"],
                "rotationDeg": tf_1b["rotationDeg"],
                "scale": tf_1b["scale"],
                "gcpCount": 7,
                "cornersXZ": corners_from_transform(tf_1b, w1b, h1b),
                "warning": "Approved reserved-matters revision not yet verified on council portal; treat house orientations/gardens as developer-illustrative.",
            },
            "notes": "Contains Plot 476 (Barratt Norbury) at Alder Street / Hazel Road corner. 61 plot pins aligned; 5 OSM construction footprints matched.",
        },
        {
            "id": "v2-barratt-31-2b-sales",
            "title": "Barratt Homes Parcel 3.1 (2B) Site Plan",
            "developer": "Barratt Homes",
            "development": "Willow Grove",
            "phase": "Parcel 3.1 — Phase 2B",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "2_developer_site_plan",
            "drawingRef": "dev001355-3.1-2b",
            "revision": "Snapshot 2026-12-22",
            "planningRef": "Pending exact RM revision check on council portal",
            "drawingDate": "2026-12-22",
            "format": "PNG",
            "url": "https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "developer_illustrative",
            "planningStatus": "unknown_revision",
            "plotDigitisationStatus": "pin_aligned_partial",
            "overlayAsset": {
                "localPath": "./site-plans/barratt_31_2b.jpg",
                "imageSize": [w2b, h2b],
                "licensing": "third_party_local_only",
            },
            "alignment": {
                "method": tf_2b["method"],
                "rmseM": tf_2b["rmseM"],
                "independentCheckRmseM": wg_2b_check["independentCheckRmseM"],
                "rotationDeg": tf_2b["rotationDeg"],
                "scale": tf_2b["scale"],
                "gcpCount": 10,
                "cornersXZ": corners_from_transform(tf_2b, w2b, h2b),
                "warning": (
                    f"Overlay fitted to 10 stitched GCPs (RMSE {tf_2b['rmseM']} m), but plot-pin 2-point "
                    f"boundary stitch has zero DoF with an independent 5-point OSM construction loop check "
                    f"RMSE of {wg_2b_check['independentCheckRmseM']} m. Treat southern plot positions as approximate."
                ),
            },
            "notes": "South of Hazel Road along Alder Street. Requires independent ground-control validation once OSM or official planning drawings cover the southern loop.",
        },
        {
            "id": "v2-dwh-willow-grove",
            "title": "David Wilson Homes Willow Grove Site Plan & Plot Schedule",
            "developer": "David Wilson Homes",
            "development": "Willow Grove",
            "phase": "DWH Willow Grove (dev001897)",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "2_developer_site_plan",
            "drawingRef": "dev001897 (pending capture)",
            "revision": None,
            "planningRef": "Pending verification",
            "drawingDate": None,
            "format": "Web / PNG",
            "url": "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/",
            "coverageStatus": "missing_plan",
            "geometryConfidence": "missing",
            "planningStatus": "unknown_revision",
            "plotDigitisationStatus": "missing_plan",
            "alignment": {
                "method": "Not georeferenced — source plan not yet retrieved",
                "rmseM": None,
                "warning": "Automated retrieval failed on 2026-12-22; manual site-plan capture required. Existing DWH homes render from OpenStreetMap only.",
            },
            "notes": "High-priority missing plan in Village 2. Parcel extent shown as an unverified outline only.",
        },
        {
            "id": "v2-lq-willow-grove-2019",
            "title": "L&Q Willow Grove Historic Brochure",
            "developer": "L&Q",
            "development": "Willow Grove",
            "phase": "Historic affordable phase",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "3_brochure_elevation",
            "drawingRef": "9145-LQ-Willow-Grove",
            "revision": "2019-11",
            "planningRef": None,
            "drawingDate": "2019-11",
            "format": "PDF",
            "url": "https://lqhomes.com/brookview/wp-content/uploads/sites/226/2019/11/9145-LQ-Willow-Grove-brochure_LR.pdf",
            "coverageStatus": "superseded",
            "supersededBy": "v2-barratt-r8r9-2025-sales",
            "geometryConfidence": "inferred_schematic",
            "planningStatus": "superseded",
            "plotDigitisationStatus": "not_digitised",
            "alignment": {
                "method": "Not georeferenced (historical brochure)",
                "rmseM": None,
                "warning": "Historical 2019 affordable-housing brochure; superseded for current plot layouts and availability.",
            },
            "notes": "Retained for historical provenance only.",
        },

        # --- VILLAGE 3: CROMWELL PLACE ---
        {
            "id": "v3-tilia-hopkins-greenway-view-2025",
            "title": "Greenway View Joint Site Plan (Tilia & Hopkins Homes)",
            "developer": "Tilia Homes & Hopkins Homes",
            "development": "Greenway View",
            "phase": "168-home joint parcel",
            "village": "v3-cromwell-place",
            "villageName": "Cromwell Place (Village 3)",
            "sourceTier": "2_developer_site_plan",
            "drawingRef": "62482 / greenway-view-site-map-clean-2",
            "revision": "v3_2 (Apr–Oct 2025)",
            "planningRef": "Pending portal check",
            "drawingDate": "2025-04",
            "format": "JPEG / PDF",
            "url": "https://www.hopkinshomes.co.uk/media/kbch2doy/greenway-view-site-map-clean-2.jpg",
            "alternateUrls": [
                {"label": "Tilia full site plan (JPEG)", "url": "https://www.tiliahomes.co.uk/media/images/7932921-872-2500-1767.7887522677.jpg"},
                {"label": "Joint brochure (PDF)", "url": "https://www.hopkinshomes.co.uk/wp-content/uploads/2025/04/62482_Tilia-and-Hopkins_Greenway-View_Web-Brochure_JP_v3_2.pdf"},
            ],
            "coverageStatus": "catalogued_not_georeferenced",
            "geometryConfidence": "inferred_schematic",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "pending_digitisation",
            "alignment": {
                "method": "Not yet georeferenced against OSM control points",
                "rmseM": None,
                "warning": "Synthetic placeholder rows were removed. Raster must be georeferenced before digitising actual plot footprints and streets.",
            },
            "notes": "High-resolution Hopkins & Tilia joint site-plan images and brochure available for Priority 2 georeferencing.",
        },
        {
            "id": "v3-abbey-royal-gardens-svg",
            "title": "Abbey Royal Gardens Phase 1 & 2 Vector Site Layout",
            "developer": "Abbey New Homes",
            "development": "Royal Gardens",
            "phase": "Phases 1 & 2",
            "village": "v3-cromwell-place",
            "villageName": "Cromwell Place (Village 3)",
            "sourceTier": "2_developer_site_plan",
            "drawingRef": "06253-03",
            "revision": "2021-12",
            "planningRef": "Pending portal check",
            "drawingDate": "2021-12",
            "format": "SVG",
            "url": "https://www.abbeynewhomes.co.uk/wp-content/uploads/2021/12/06253-03-Abbey-Homes-Royal-Gardens-Ph1_2-SVG-1.svg",
            "coverageStatus": "catalogued_not_georeferenced",
            "geometryConfidence": "inferred_schematic",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "pending_digitisation",
            "alignment": {
                "method": "Not yet georeferenced (high-value vector SVG source)",
                "rmseM": None,
                "warning": "Existing built homes render from OSM; northern unbuilt plots require georeferencing SVG 06253-03 directly.",
            },
            "notes": "Original vector SVG enables exact plot-polygon and road digitisation in Priority 2/3.",
        },
        {
            "id": "v3-taylor-wimpey-ph1",
            "title": "Taylor Wimpey Cromwell Place Phase 1 Site Plan",
            "developer": "Taylor Wimpey",
            "development": "Cromwell Place",
            "phase": "Phase 1",
            "village": "v3-cromwell-place",
            "villageName": "Cromwell Place (Village 3)",
            "sourceTier": "2_developer_site_plan",
            "drawingRef": "Cromwell-Place-web_siteplan",
            "revision": "Web snapshot",
            "planningRef": "Pending portal check",
            "drawingDate": None,
            "format": "JPEG",
            "url": "https://www.taylorwimpey.co.uk/-/twdxmedia/Images/Business-Units/South-Midlands/Sales/Cromwell-Place/Cromwell-Place-web_siteplan.jpg",
            "coverageStatus": "catalogued_not_georeferenced",
            "geometryConfidence": "inferred_schematic",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "pending_digitisation",
            "alignment": {
                "method": "Not yet georeferenced against OSM control points",
                "rmseM": None,
                "warning": "Existing homes render from OSM; synthetic Phase 1 rows were removed.",
            },
            "notes": "Covers Orchid Way, Violet Road and Copper Close area.",
        },
        {
            "id": "v3-taylor-wimpey-ph2",
            "title": "Taylor Wimpey Cromwell Place Phase 2 Site Plan & Brochure",
            "developer": "Taylor Wimpey",
            "development": "Cromwell Place",
            "phase": "Phase 2",
            "village": "v3-cromwell-place",
            "villageName": "Cromwell Place (Village 3)",
            "sourceTier": "2_developer_site_plan",
            "drawingRef": "Cromwel-Place-Phase-2-Siteplan-WEB-(1)",
            "revision": "2026 Essential Info",
            "planningRef": "Pending portal check",
            "drawingDate": "2026",
            "format": "PNG / PDF",
            "url": "https://www.taylorwimpey.co.uk/-/twdxmedia/Images/Business-Units/South-Midlands/Sales/Cromwell-Place/Cromwel-Place-Phase-2-Siteplan-WEB-%281%29.png",
            "alternateUrls": [
                {"label": "Phase 2 brochure (PDF)", "url": "https://www.taylorwimpey.co.uk/-/twdxmedia/files/business-units/south-midlands/sales/cromwell-place/83651twsmcromwellplacephase2brochuredigitalbrochure-1-1.pdf"},
                {"label": "Essential Information 2026 (PDF)", "url": "https://www.taylorwimpey.co.uk/-/twdxmedia/Files/Business-Units/South-Midlands/Sales/Cromwell-Place/Cromwell-Place-Phase-2---Essential-Information-2026.pdf"},
            ],
            "coverageStatus": "catalogued_not_georeferenced",
            "geometryConfidence": "inferred_schematic",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "pending_digitisation",
            "alignment": {
                "method": "Not yet georeferenced against OSM control points",
                "rmseM": None,
                "warning": "Synthetic Phase 2 rows were removed pending real site-plan georeferencing.",
            },
            "notes": "Fine-grained plot numbers available in PNG; elevations and materials in brochure PDF.",
        },
        {
            "id": "v3-vistry-parcel32-archives-2025",
            "title": "Parcel 3.2 North Official Plot & Postal Schedule (Vistry / Amplius)",
            "developer": "Vistry / Amplius / McBains",
            "development": "Parcel 3.2 North",
            "phase": "133 homes (Attachments a–d)",
            "village": "v3-cromwell-place",
            "villageName": "Cromwell Place (Village 3)",
            "sourceTier": "1_approved_planning",
            "drawingRef": "BorBPC65/4/20 (a–d)",
            "revision": "2025-11-21",
            "planningRef": "Bedfordshire Archives BorBPC65/4/20",
            "drawingDate": "2025-11-21",
            "format": "PDF (4 sheets)",
            "url": "https://bedsarchivescat.bedford.gov.uk/Details/archive/110813735",
            "alternateUrls": [
                {"label": "Attachment a (PDF)", "url": "https://bedsarchivescat.bedford.gov.uk/docs/BorBPC65-4-20a.pdf"},
                {"label": "Attachment b (PDF)", "url": "https://bedsarchivescat.bedford.gov.uk/docs/BorBPC65-4-20b.pdf"},
                {"label": "Attachment c (PDF)", "url": "https://bedsarchivescat.bedford.gov.uk/docs/BorBPC65-4-20c.pdf"},
                {"label": "Attachment d (PDF)", "url": "https://bedsarchivescat.bedford.gov.uk/docs/BorBPC65-4-20d.pdf"},
            ],
            "coverageStatus": "catalogued_not_georeferenced",
            "geometryConfidence": "inferred_schematic",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "pending_digitisation",
            "alignment": {
                "method": "Not yet georeferenced from archive PDFs",
                "rmseM": None,
                "warning": "Synthetic bilinear road/plot grid was removed. Attachment sheets a–d need direct PDF georeferencing and inspection (d contains apartment working drawings).",
            },
            "notes": "Authoritative Bedfordshire Archives street-naming & plot schedule. Amplius handover confirms first 6 homes completed (not full 133).",
        },

        # --- VILLAGE 4: HARROWDEN GREEN ---
        {
            "id": "v4-bellway-brook-meadows-2026",
            "title": "Bellway Homes Brook Meadows Official Site Plan",
            "developer": "Bellway Homes",
            "development": "Brook Meadows",
            "phase": "111 homes (Plots 200–302)",
            "village": "v4-harrowden-green",
            "villageName": "Harrowden Green (Village 4)",
            "sourceTier": "2_developer_site_plan",
            "drawingRef": "Brook_Meadows_Site_Plan_2026-05-01",
            "revision": "2026-05-01",
            "planningRef": "Pending portal check",
            "drawingDate": "2026-05-01",
            "format": "WEBP",
            "url": "https://cms.bellway.co.uk/media/resized-images/division/northern-home-counties/brook-meadows/siteplans/_huge/3213670/Brook_Meadows_Site_Plan_2026-05-01-144111_pfcj.webp",
            "alternateUrls": [
                {"label": "bpha / Domovo tenure brochure (PDF)", "url": "https://d2xokewp4q7xcs.cloudfront.net/properties/1746011254_Brook_Meadows_Wixams_brochure_%28April_2025%29.pdf"},
            ],
            "coverageStatus": "georeferenced_partial",
            "geometryConfidence": "developer_illustrative",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "pending_digitisation",
            "alignment": {
                "method": bm_tf["method"],
                "rmseM": bm_tf["rmseM"],
                "rotationDeg": bm_tf["rotationDeg"],
                "scale": bm_tf["scale"],
                "gcpCount": bm_tf["gcpCount"],
                "cornersXZ": parcel_bbox_corners(parcels_by_id["parcel-brook-meadows"]["pts"]),
                "warning": "5-point OSM Meadow Rd fit aligns 3 estate roads (RMSE 9.14 m). WEBP image dimensions not yet verified locally for exact raster overlay corners; synthetic houses removed.",
            },
            "notes": "Roads Kendal Drive, Beeston Way, and Middleham Road included from similarity fit without manual offset.",
        },
        {
            "id": "v4-bellway-brook-view-2020",
            "title": "L&Q / Bellway Brook View Historic Phase Brochure",
            "developer": "Bellway Homes / L&Q",
            "development": "Brook View",
            "phase": "Earlier V4 phase (137 homes delivered)",
            "village": "v4-harrowden-green",
            "villageName": "Harrowden Green (Village 4)",
            "sourceTier": "3_brochure_elevation",
            "drawingRef": "FC-LQ-Brook-View",
            "revision": "2020-11",
            "planningRef": None,
            "drawingDate": "2020-11",
            "format": "PDF",
            "url": "https://lqhomes.com/brookview/wp-content/uploads/sites/226/2020/11/FC-LQ-Brook-View-brochure-Low-Res.pdf",
            "coverageStatus": "catalogued_not_georeferenced",
            "geometryConfidence": "inferred_schematic",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "not_digitised",
            "alignment": {
                "method": "Not georeferenced",
                "rmseM": None,
                "warning": "Existing Brook View buildings render from OpenStreetMap only.",
            },
            "notes": "Historical phase completed prior to Brook Meadows.",
        },
        {
            "id": "v4-remaining-parcels-gap",
            "title": "Remaining Village 4 (Harrowden Green) Developer Site Plans",
            "developer": "TBD (multiple parcels)",
            "development": "Harrowden Green",
            "phase": "Remaining parcels",
            "village": "v4-harrowden-green",
            "villageName": "Harrowden Green (Village 4)",
            "sourceTier": "2_developer_site_plan",
            "drawingRef": None,
            "revision": None,
            "planningRef": "Pending council portal audit",
            "drawingDate": None,
            "format": "Missing",
            "url": "https://www.wixams.town/maps-plans/",
            "coverageStatus": "missing_plan",
            "geometryConfidence": "missing",
            "planningStatus": "unknown_revision",
            "plotDigitisationStatus": "missing_plan",
            "alignment": {
                "method": "Not available",
                "rmseM": None,
                "warning": "No detailed developer site plans collected yet for remaining Harrowden Green parcels outside Brook Meadows / Brook View.",
            },
            "notes": "Priority 1 inventory gap.",
        },

        # --- VILLAGE 1: LAKEVIEW (HISTORICAL DEVELOPERS) ---
        {
            "id": "v1-lakeview-historical-gap",
            "title": "Village 1 (Lakeview) Historical Developer Site Plans",
            "developer": "Bloor, Careys, Lagan, Leech, Miller (Pilgrims Gate), Taylor Wimpey (Heritage Park)",
            "development": "Lakeview",
            "phase": "All historical phases (~2009–2016)",
            "village": "v1-lakeview",
            "villageName": "Lakeview (Village 1)",
            "sourceTier": "2_developer_site_plan",
            "drawingRef": "Archival refs pending collection",
            "revision": None,
            "planningRef": "Historical Bedford Borough planning archives",
            "drawingDate": "2014",
            "format": "Missing (2014 archival summary PDF only)",
            "url": "https://democracy.eastherts.gov.uk/documents/g2419/Public%20reports%20pack%2016th-Jan-2014%2019.00%20District%20Planning%20Executive%20Panel.pdf?J=1&T=10#page=132",
            "alternateUrls": [
                {"label": "Taylor Wimpey Heritage Park (2012)", "url": "https://www.easier.com/108668-new-homes-wixams-offer-best-village-life.html"},
                {"label": "Miller Homes Pilgrims Gate filing", "url": "https://find-and-update.company-information.service.gov.uk/company/SC255429/charges/ncMafLBqqbndk8facwSOHsBf1Co"},
            ],
            "coverageStatus": "missing_plan",
            "geometryConfidence": "missing",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "missing_plan",
            "alignment": {
                "method": "No developer site plans collected; built Village 1 renders from OpenStreetMap only",
                "rmseM": None,
                "warning": "Historical developer site plans and approved elevations are missing from the inventory.",
            },
            "notes": "Priority 1 historical gap. Covers all six early Lakeview housebuilders identified in the 2014 public report.",
        },

        # --- TOWN CENTRE, STATION QUARTER & MASTERPLANS ---
        {
            "id": "tc-urban-civic-26-00991-rem",
            "title": "Wixams Town Centre Reserved Matters (DAS Parts 1–6)",
            "developer": "Urban&Civic (Proposed)",
            "development": "Town Centre",
            "phase": "26/00991/REM / CB/26/01666/RM",
            "village": "town-centre",
            "villageName": "Town Centre (Proposed)",
            "sourceTier": "1_approved_planning",
            "drawingRef": "26/00991/REM (V23–V28)",
            "revision": "May 2026 submission",
            "planningRef": "26/00991/REM (Bedford) / CB/26/01666/RM (CBC)",
            "drawingDate": "2026-05",
            "format": "PDF (6 parts)",
            "url": "https://www.wixams.town/2026/07/town-centre-open-spaces-applications-details/",
            "alternateUrls": [
                {"label": "Applications overview", "url": "https://www.wixams.town/2026/07/town-centre-open-spaces-applications-overview/"},
                {"label": "DAS Part 1 (PDF)", "url": "https://edrms.bedford.gov.uk/OpenDocument.aspx?id=Dg0102UX06NQF%2B95AROP8w%3D%3D&name=26+00991+REM+V23..pdf"},
                {"label": "DAS Part 2 (PDF)", "url": "https://edrms.bedford.gov.uk/OpenDocument.aspx?id=DSe71v7nth6ElDSRJjjVdg%3D%3D&name=26+00991+REM+V24..pdf"},
            ],
            "coverageStatus": "georeferenced_partial",
            "geometryConfidence": "masterplan_conceptual",
            "planningStatus": "proposed",
            "plotDigitisationStatus": "conceptual_blocks_only",
            "alignment": {
                "method": tc_tf["method"],
                "rmseM": tc_tf["rmseM"],
                "rotationDeg": tc_tf["rotationDeg"],
                "scale": tc_tf["scale"],
                "gcpCount": tc_tf["gcpCount"],
                "warning": "PROPOSED — NOT BUILT. Conceptual 6-block massing (GP, Nursery, Retail A/B, Community Centre, Food Store) aligned with 10.34 m RMSE; subject to planning determination.",
            },
            "notes": "Cross-boundary application spanning Bedford Borough and Central Bedfordshire.",
        },
        {
            "id": "sq-network-rail-2030",
            "title": "Wixams Station Quarter (4-Platform Station Update)",
            "developer": "Network Rail / Bedford Borough",
            "development": "Station Quarter",
            "phase": "Planned 4-platform station",
            "village": "station-quarter",
            "villageName": "Station Quarter (Proposed)",
            "sourceTier": "4_masterplan",
            "drawingRef": "Network Rail Dec 2026 update",
            "revision": "2026-12-18",
            "planningRef": "Check Network Rail & Bedford Borough portal",
            "drawingDate": "2026-12-18",
            "format": "Web",
            "url": "https://www.networkrailmediacentre.co.uk/news/preparatory-work-starts-for-new-wixams-station",
            "alternateUrls": [
                {"label": "Network Rail project page", "url": "https://www.networkrail.co.uk/our-work/our-routes/east-midlands/wixams-new-station/"},
            ],
            "coverageStatus": "catalogued_not_georeferenced",
            "geometryConfidence": "masterplan_conceptual",
            "planningStatus": "proposed",
            "plotDigitisationStatus": "conceptual_zone_only",
            "alignment": {
                "method": "Zone boundary from residents KML; approach road from 2025 Masterplan (RMSE 14.75 m)",
                "rmseM": None,
                "warning": "Planned opening 2030 (Dec 2026 update). Older documents referencing 2026 opening are stale.",
            },
            "notes": "Detailed architectural station drawings not yet integrated.",
        },
        {
            "id": "town-wixams-masterplan-2025",
            "title": "Wixams 2025 Illustrative Masterplan",
            "developer": "Urban&Civic / Stantec",
            "development": "Town-Wide Masterplan",
            "phase": "Remaining development overview",
            "village": "town-wide",
            "villageName": "Town-Wide",
            "sourceTier": "4_masterplan",
            "drawingRef": "Wixams-2025-Illustrative-Masterplan",
            "revision": "2025 (uploaded 2026-06)",
            "planningRef": "Illustrative (non-binding)",
            "drawingDate": "2025",
            "format": "JPEG",
            "url": "https://www.wixams.town/wp-content/uploads/2026/06/Wixams-2025-Illustrative-Masterplan.jpeg",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "masterplan_conceptual",
            "planningStatus": "outline_approved",
            "plotDigitisationStatus": "conceptual_roads_only",
            "overlayAsset": {
                "localPath": "./site-plans/wixams_masterplan_2025.jpg",
                "imageSize": [wmp, hmp],
                "licensing": "third_party_local_only",
            },
            "alignment": {
                "method": tf_mp25["method"],
                "rmseM": tf_mp25["rmseM"],
                "rotationDeg": tf_mp25["rotationDeg"],
                "scale": tf_mp25["scale"],
                "gcpCount": 5,
                "cornersXZ": corners_from_transform(tf_mp25, wmp, hmp),
                "warning": "Illustrative masterplan ONLY — not legally binding and superseded locally wherever detailed developer/planning drawings exist. 14.75 m RMSE across 5 roundabouts.",
            },
            "notes": "Used for high-level town context and Station Quarter approach road where no detailed drawing is available.",
        },
        {
            "id": "town-wixams-masterplan-2016",
            "title": "Wixams Masterplan Map 2016",
            "developer": "Gallagher Estates (Historic)",
            "development": "Town-Wide Masterplan",
            "phase": "2016 historic masterplan",
            "village": "town-wide",
            "villageName": "Town-Wide",
            "sourceTier": "4_masterplan",
            "drawingRef": "Wixams-Masterplan-Map-2016",
            "revision": "2016",
            "planningRef": "Historic",
            "drawingDate": "2016",
            "format": "PDF / JPEG",
            "url": "https://www.wixams.town/wp-content/uploads/2026/06/Wixams-Masterplan-Map-2016.pdf",
            "alternateUrls": [
                {"label": "Raster JPEG", "url": "https://www.wixams.town/wp-content/uploads/2026/06/Wixams-Masterplan-Map-2016-scaled.jpg"},
            ],
            "coverageStatus": "superseded",
            "supersededBy": "town-wixams-masterplan-2025",
            "geometryConfidence": "masterplan_conceptual",
            "planningStatus": "superseded",
            "plotDigitisationStatus": "not_digitised",
            "alignment": {
                "method": "Not georeferenced (superseded historic plan)",
                "rmseM": None,
                "warning": "SUPERSEDED by 2025 Illustrative Masterplan. Locations of several schools and retail areas changed since 2016.",
            },
            "notes": "Preserved to trace historical changes and explain outdated references online.",
        },
        {
            "id": "town-s106-sports-2025",
            "title": "Wixams S106 Renegotiation Sports & Pitch Provision Map",
            "developer": "Urban&Civic / Councils",
            "development": "Public Open Space & Sports",
            "phase": "2025 S106 proposal",
            "village": "town-wide",
            "villageName": "Town-Wide",
            "sourceTier": "4_masterplan",
            "drawingRef": "S106-Sports-Pitch-2025",
            "revision": "2025",
            "planningRef": "S106 renegotiation proposal",
            "drawingDate": "2025",
            "format": "PDF / JPEG",
            "url": "https://www.wixams.town/wp-content/uploads/2026/06/S106-Renegotiation-Sports-and-Pitch-Provision-Map.pdf",
            "alternateUrls": [
                {"label": "Raster JPEG", "url": "https://www.wixams.town/wp-content/uploads/2026/06/S106-Renegotiation-Sports-and-Pitch-Provision-Map-scaled.jpg"},
            ],
            "coverageStatus": "catalogued_not_georeferenced",
            "geometryConfidence": "masterplan_conceptual",
            "planningStatus": "proposed",
            "plotDigitisationStatus": "not_digitised",
            "alignment": {
                "method": "Not yet georeferenced",
                "rmseM": None,
                "warning": "Proposal map — do not treat proposed sports pitches or pavilions as built.",
            },
            "notes": "Useful for buyer understanding of future parks and recreation facilities.",
        },
        {
            "id": "wider-proposals-context",
            "title": "Wider Proposed Developments (Wixam Park/MA3, Mill View, Land South, Medbury)",
            "developer": "O&H / Present Made / Wates / Medbury",
            "development": "Wider Context Schemes",
            "phase": "Consultations & Appeals",
            "village": "wider-proposals",
            "villageName": "Wider Proposals",
            "sourceTier": "4_masterplan",
            "drawingRef": "Multiple consultation documents",
            "revision": "2026",
            "planningRef": "Various consultations / pending appeal",
            "drawingDate": "2026-11",
            "format": "PDF / WEBP / Web",
            "url": "https://oandh.com/wixam-park/assets/files/pdf/exhibition-boards/WIXAM_EXHIBITIONBOARDS_V7.pdf",
            "alternateUrls": [
                {"label": "O&H Wixam Park factsheet (PDF)", "url": "https://oandh.com/wixam-park/assets/files/pdf/factsheets/O&H-Wixam-park_Factsheet_03.pdf"},
                {"label": "Land South of Wixams appeal", "url": "https://wixams-pc.gov.uk/planning-appeal-notification/"},
                {"label": "Medbury Village SMPF (PDF)", "url": "https://medbury-village.co.uk/wp-content/uploads/2026/11/MedburyVillage-SMPF.pdf"},
                {"label": "Medbury Site Context Plan (WEBP)", "url": "https://medbury-village.co.uk/wp-content/uploads/2026/11/Site-Context-Plan3.webp"},
            ],
            "coverageStatus": "catalogued_not_georeferenced",
            "geometryConfidence": "masterplan_conceptual",
            "planningStatus": "proposed",
            "plotDigitisationStatus": "conceptual_zone_only",
            "alignment": {
                "method": "Indicative boundaries from residents interactive map KML",
                "rmseM": None,
                "warning": "Speculative / consultation / appeal proposals only — do NOT present as consented or guaranteed future construction.",
            },
            "notes": "Up to 1,200 homes (Wixam Park/MA3), 375 homes appeal (Land South of Wixams), and 2,800 homes consultation (Medbury Village east of A6).",
        },
    ]

    conflicts = [
        {
            "id": "conflict-r8r9-2021-vs-2025",
            "village": "v2-willow-grove",
            "planIds": ["v2-barratt-r8r9-2021-planning", "v2-barratt-r8r9-2025-sales"],
            "severity": "medium",
            "summary": (
                "2021 approved R8/R9 planning layout (WIXRP-MCB-ZZ-ZZ-DR-A-0233 Rev P4) vs 2025 Barratt sales site plan — "
                "later planning amendments have not yet been verified on the council portal. Marketing site plans must not "
                "silently override approved planning drawings."
            ),
            "resolutionStatus": "open_investigation",
        },
        {
            "id": "conflict-31-2b-stitch-vs-loop",
            "village": "v2-willow-grove",
            "planIds": ["v2-barratt-31-1b-sales", "v2-barratt-31-2b-sales"],
            "severity": "high",
            "summary": (
                f"Parcel 3.1 (2B) plot-pin 2-point boundary stitch against Parcel 3.1 (1B) has zero degrees of freedom; "
                f"an independent 5-point check against the OSM southern construction loop yields {wg_2b_check['independentCheckRmseM']} m RMSE. "
                "Requires official planning drawing georeferencing or OS/survey check."
            ),
            "resolutionStatus": "open_investigation",
        },
        {
            "id": "conflict-masterplan-2016-vs-2025",
            "village": "town-wide",
            "planIds": ["town-wixams-masterplan-2016", "town-wixams-masterplan-2025"],
            "severity": "low",
            "summary": "School and retail locations changed substantially between the 2016 historic masterplan and the 2025 illustrative masterplan; 2016 plan is retained strictly as superseded context.",
            "resolutionStatus": "superseded_documented",
        },
        {
            "id": "conflict-station-2026-vs-2030",
            "village": "station-quarter",
            "planIds": ["sq-network-rail-2030"],
            "severity": "medium",
            "summary": "Older web sources cite a 2026 station opening date, conflicting with Network Rail's 18 Dec 2026 update reporting a planned 4-platform opening in 2030.",
            "resolutionStatus": "resolved_date_updated",
        },
    ]

    summary = {
        "totalPlans": len(plans),
        "georeferencedOverlays": sum(1 for p in plans if p["coverageStatus"] == "georeferenced_overlay"),
        "georeferencedPartial": sum(1 for p in plans if p["coverageStatus"] == "georeferenced_partial"),
        "cataloguedNotGeoreferenced": sum(1 for p in plans if p["coverageStatus"] == "catalogued_not_georeferenced"),
        "missingPlans": sum(1 for p in plans if p["coverageStatus"] == "missing_plan"),
        "supersededPlans": sum(1 for p in plans if p["coverageStatus"] == "superseded"),
        "recordedConflicts": len(conflicts),
    }

    return {
        "metadata": {
            "observedAt": OBSERVED_DATE,
            "version": "1.0",
            "hierarchy": [
                "1_approved_planning",
                "2_developer_site_plan",
                "3_brochure_elevation",
                "4_masterplan",
                "5_osm_os",
            ],
            "summary": summary,
        },
        "conflicts": conflicts,
        "plans": plans,
    }


def write_markdown(inv: dict) -> str:
    s = inv["metadata"]["summary"]
    lines = [
        "# Wixams 3D — Developer Site Plan Inventory & Conflict Registry",
        "",
        f"Snapshot date: **{inv['metadata']['observedAt']}** | Version `{inv['metadata']['version']}`",
        "",
        "## Coverage Summary",
        "",
        f"- **Total catalogued plans / gaps:** {s['totalPlans']}",
        f"- **Georeferenced raster overlays:** {s['georeferencedOverlays']} (`barratt_31_1b`, `barratt_31_2b`, `wixams_masterplan_2025`)",
        f"- **Partially georeferenced (roads / conceptual blocks):** {s['georeferencedPartial']}",
        f"- **Catalogued, not yet georeferenced:** {s['cataloguedNotGeoreferenced']}",
        f"- **Missing site plans (Priority 1 gaps):** {s['missingPlans']}",
        f"- **Superseded historic plans:** {s['supersededPlans']}",
        f"- **Recorded conflicts / discrepancies:** {s['recordedConflicts']}",
        "",
        "> **Source Hierarchy:** (1) Current approved detailed planning drawings → (2) Latest developer site plans → (3) Developer brochures & elevations → (4) Wixams masterplans → (5) OS / OpenStreetMap. Newer marketing plans never silently override approved planning drawings.",
        "",
        "## Master Inventory",
        "",
        "| Village | Developer | Phase / Drawing | Tier | Ref / Rev | Coverage | Confidence | Alignment | Source |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for p in inv["plans"]:
        al = p.get("alignment", {})
        if al.get("rmseM") is not None:
            al_str = f"RMSE {al['rmseM']} m"
            if al.get("independentCheckRmseM") is not None:
                al_str += f" (indep. check {al['independentCheckRmseM']} m)"
        else:
            al_str = "Not fitted"
        ref = p.get("drawingRef") or "—"
        if p.get("revision"):
            ref += f" ({p['revision']})"
        lines.append(
            f"| {p['villageName']} | {p['developer']} | {p['title']} | `{p['sourceTier']}` | {ref} | `{p['coverageStatus']}` | `{p['geometryConfidence']}` | {al_str} | [Link]({p['url']}) |"
        )

    lines += [
        "",
        "## Recorded Planning vs. Marketing Conflicts & Alignment Warnings",
        "",
    ]
    for c in inv["conflicts"]:
        lines.append(f"### `{c['id']}` — {c['village']} (Severity: **{c['severity']}**, Status: `{c['resolutionStatus']}`)")
        lines.append(f"- **Plans:** {', '.join(f'`{x}`' for x in c['planIds'])}")
        lines.append(f"- **Summary:** {c['summary']}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    inv = build_inventory()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(inv, indent=2), encoding="utf-8")
    OUT_MD.write_text(write_markdown(inv), encoding="utf-8")
    print(f"Wrote {OUT_JSON} ({OUT_JSON.stat().st_size / 1024:.1f} KB)")
    print(f"Wrote {OUT_MD} ({OUT_MD.stat().st_size / 1024:.1f} KB)")
    print("Summary:", inv["metadata"]["summary"])


if __name__ == "__main__":
    main()
