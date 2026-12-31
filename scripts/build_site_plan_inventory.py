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

    dp_locked_path = REPO / "scripts" / "developer_plans_locked.json"
    dp_locked = json.load(open(dp_locked_path, encoding="utf-8")) if dp_locked_path.exists() else {}
    locked_tfs = dict(dp_locked.get("transforms", {}))
    for fb_name in ("tf_all_locked.json", "tf_dwh_locked.json", "tf_uc_v13_locked.json", "tf_edrms_approved_locked.json"):
        fb_path = REPO / "data-src" / "digitised" / fb_name
        if fb_path.exists():
            for k, v in json.load(open(fb_path, encoding="utf-8")).items():
                locked_tfs.setdefault(k, v)
    counts_by_plan = dp_locked.get("countsByPlan", {})
    sup_by_plan = dp_locked.get("supersededOsmByPlan", {})

    def _attach_check_details_dict(tf: dict) -> dict:
        extra: dict = {}
        _attach_check_details(extra, tf)
        return extra

    def _attach_check_details(out: dict, tf: dict) -> None:
        details = tf.get("checkDetails")
        if details:
            out["checkDetails"] = details
            errs = sorted(float(d["errM"]) for d in details if d.get("errM") is not None)
            if errs:
                mid = len(errs) // 2
                med = errs[mid] if len(errs) % 2 == 1 else (errs[mid - 1] + errs[mid]) * 0.5
                out["checkMedianM"] = round(med, 2)

    def overlay_align(tf_key: str, img_w: int, img_h: int, method: str, warning: str | None = None) -> dict:
        tf = locked_tfs[tf_key]
        out = {
            "method": method,
            "rmseM": tf.get("rmseM"),
            "independentCheckRmseM": tf.get("independentCheckRmseM"),
            "rotationDeg": round(tf.get("rotationDeg", 0), 2),
            "scale": round(tf.get("scale", 0), 6),
            "gcpCount": tf.get("gcpCount"),
            "checkCount": tf.get("checkCount"),
            "cornersXZ": corners_from_transform(tf, img_w, img_h),
        }
        _attach_check_details(out, tf)
        if warning:
            out["warning"] = warning
        return out

    bm_tf = locked_tfs.get("bellway_brook_meadows", dp_tfs["bellway_brook_meadows"])
    tc_tf = dp_tfs["town_centre_26_00991"]
    wg_2b_check = wg_aligns["3-1-2b"]

    plans: list[dict] = [
        # --- VILLAGE 2: WILLOW GROVE ---
        {
            "id": "v2-barratt-r8r9-2021-planning",
            "title": "Willow Grove Parcels R8–R9 Approved Site Layout (Barratt & DWH)",
            "developer": "Barratt Homes / David Wilson Homes / McBains",
            "development": "Willow Grove",
            "phase": "Parcels R8–R9",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "1_approved_planning",
            "drawingRef": "WIXRP-MCB-ZZ-ZZ-DR-A-0233",
            "revision": "D5-P4 (20/02603/MAR)",
            "planningRef": "20/02603/MAR (Bedford Borough) · amended by 23/01616/M73",
            "drawingDate": "2021-08-09",
            "format": "PDF + JPG (committed)",
            "url": "https://edrms.bedford.gov.uk/OpenDocument.aspx?id=E9brRnmhH7xnXvwU3rHhuQ%3d%3d&name=20+02603+MAR+V011B.pdf",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "verified_approved",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "osm_corroborated_partial",
            "overlayAsset": {
                "localPath": "./site-plans/david_wilson_barratt_r8_r9_approved.jpg",
                "imageSize": [2048, 1449],
                "licensing": "official_planning_public_record",
            },
            "alignment": overlay_align(
                "dwh_barratt_r8_r9_approved", 2048, 1449,
                "2D similarity fit to 6 distributed OSM R8–R9 building footprints + 4 held-out checks (93.2% CAD edge match)",
                "2021 formal drawing superseded in minor respects by Jan 2024 S73 approval 23/01616/M73.",
            ),
            "notes": "Authoritative 2021 formal site layout drawing for Willow Grove R8–R9 from Bedford Borough Council EDRMS.",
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
            "drawingRef": "3dsp_wixams_r8-r9_site-may25",
            "revision": "May 2025 (archived 2026-12-22)",
            "planningRef": "Cross-check against WIXRP-MCB-ZZ-ZZ-DR-A-0233",
            "drawingDate": "2025-05",
            "format": "JPG (committed)",
            "url": "https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "developer_illustrative",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "pin_aligned_osm_matched",
            "overlayAsset": {
                "localPath": "./site-plans/barratt_r8_r9.jpg",
                "imageSize": [2048, 1015],
                "licensing": "third_party_repo_reference",
            },
            "alignment": overlay_align(
                "barratt_r8_r9", 2048, 1015,
                "2D similarity fit to 6 OSM-matched R8/R9 plot centroids + 3 held-out check points",
                "Marketing plan does not override approved planning drawing WIXRP-MCB-ZZ-ZZ-DR-A-0233.",
            ),
            "notes": "142 plot records extracted from Barratt public snapshot; 108+ match existing OSM buildings. Saved & georeferenced in repository.",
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
                "independentCheckRmseM": tf_1b.get("independentCheckRmseM"),
                "rotationDeg": tf_1b["rotationDeg"],
                "scale": tf_1b["scale"],
                "gcpCount": tf_1b.get("gcpCount", 5),
                "checkCount": tf_1b.get("checkCount", 4),
                "cornersXZ": corners_from_transform(tf_1b, w1b, h1b),
                **_attach_check_details_dict(tf_1b),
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
                "method": wg_2b_check["method"],
                "rmseM": wg_2b_check["rmseM"],
                "independentCheckRmseM": wg_2b_check["independentCheckRmseM"],
                "rotationDeg": wg_2b_check["rotationDeg"],
                "scale": wg_2b_check["scale"],
                "gcpCount": 6,
                "checkCount": 2,
                "cornersXZ": corners_from_transform(tf_2b, w2b, h2b),
                **_attach_check_details_dict(locked_tfs.get("barratt_31_2b", {})),
                "warning": (
                    f"Re-aligned onto 6 shared Parcel 3.1 (1B) ghost-house & junction GCPs along Hazel Rd / Alder St "
                    f"(fit RMSE {wg_2b_check['rmseM']} m; 2 held-out check plots RMSE {wg_2b_check['independentCheckRmseM']} m)."
                ),
            },
            "notes": "South of Hazel Road along Alder Street. Requires independent ground-control validation once OSM or official planning drawings cover the southern loop.",
        },
        {
            "id": "v2-dwh-barratt-parcel31-ph1",
            "title": "David Wilson & Barratt Homes — Parcel 3.1 Phase 1 Approved Site Layout (285 Homes)",
            "developer": "David Wilson Homes & Barratt Homes",
            "development": "Willow Grove",
            "phase": "Parcel 3.1 — Phase 1 (91 DWH + 194 Barratt)",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "1_approved_planning",
            "drawingRef": "V41005-102Q",
            "revision": "Rev Q (Oct 2022, CB/22/00880/RM)",
            "planningRef": "CB/22/00880/RM (Central Bedfordshire Council)",
            "drawingDate": "2022-10-05",
            "format": "PDF + JPG (committed)",
            "url": "https://cbc.aifusion.io/planning/publicViewer.html?caseID=CB/22/00880/RM",
            "alternateUrls": [
                {"label": "DWH retail ISP live snapshot (dev001897)", "url": "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/"},
            ],
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "verified_approved",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "complete_footprints",
            "overlayAsset": {
                "localPath": "./site-plans/david_wilson_barratt_parcel31_ph1.jpg",
                "imageSize": [2048, 1449],
                "licensing": "official_planning_public_record",
            },
            "alignment": overlay_align(
                "dwh_barratt_parcel31_ph1", 2048, 1449,
                "2D similarity fit to 6 distributed OSM buildings + 4 held-out OSM checks (1:500@A0 V4 Architects CAD lock)",
                "Authoritative CBC Tier-1 layout covering 91 DWH + 194 Barratt homes. Internal block IDs (31P1-*, BH31P1-*) are NOT retail plot numbers.",
            ),
            "notes": "Official Central Bedfordshire Council approved Parcel 3.1 Phase 1 layout (CB/22/00880/RM). Includes both DWH homes east of Green Street and missed Barratt northern/western Phase 1 homes.",
        },
        {
            "id": "v2-dwh-barratt-parcel31-ph2",
            "title": "David Wilson & Barratt Homes — Parcel 3.1 Phase 2 Approved Site Layout (363 Homes, Oct 2026)",
            "developer": "David Wilson Homes & Barratt Homes",
            "development": "Willow Grove",
            "phase": "Parcel 3.1 — Phase 2 (163 DWH + 200 Barratt)",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "1_approved_planning",
            "drawingRef": "V41009-102-O",
            "revision": "Rev O (Oct 2026, CB/26/02062/VOC / CB/23/00408/RM)",
            "planningRef": "CB/26/02062/VOC & CB/23/00408/RM (Central Bedfordshire Council)",
            "drawingDate": "2026-10-08",
            "format": "PDF + JPG (committed)",
            "url": "https://cbc.aifusion.io/planning/publicViewer.html?caseID=CB/26/02062/VOC",
            "alternateUrls": [
                {"label": "Original RM CB/23/00408/RM", "url": "https://cbc.aifusion.io/planning/publicViewer.html?caseID=CB/23/00408/RM"},
                {"label": "DWH retail ISP live snapshot (dev001897)", "url": "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/"},
            ],
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "verified_approved",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "complete_footprints",
            "overlayAsset": {
                "localPath": "./site-plans/david_wilson_barratt_parcel31_ph2.jpg",
                "imageSize": [2048, 1449],
                "licensing": "official_planning_public_record",
            },
            "alignment": overlay_align(
                "dwh_barratt_parcel31_ph2", 2048, 1449,
                "2D similarity fit to 6 distributed Barratt 2B plots + 4 held-out checks (1:500@A0 V4 Architects CAD lock)",
                "Authoritative CBC Tier-1 Oct 2026 Rev O layout covering 163 DWH + 200 Barratt homes (363 total). Internal block IDs (31P2-*, BH31P2-*) are NOT retail plot numbers.",
            ),
            "notes": "Latest Oct 2026 approved Parcel 3.1 Phase 2 layout (CB/26/02062/VOC varying CB/23/00408/RM). Recovers DWH Phase 2 & Southern Edge Village Green (OS6).",
        },
        {
            "id": "v2-dwh-31-1d-sales",
            "title": "David Wilson Homes — Interactive Site Plan 3.1 (Parcel 3.1 Phase 1)",
            "developer": "David Wilson Homes",
            "development": "Willow Grove",
            "phase": "Parcel 3.1 — Phase 1 (Interactive Site Plan 3.1, H8774)",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "2_developer_site_plan",
            "drawingRef": "3dspwixam31dwhwebimagesite",
            "revision": "Live retail snapshot (2026-12-25)",
            "planningRef": "Cross-check against CB/22/00880/RM (V41005-102Q)",
            "drawingDate": "2026-12-25",
            "format": "PNG -> JPG (committed)",
            "url": "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/",
            "alternateUrls": [
                {
                    "label": "Willow Grove Brochure p.22 (H8774 ID-EF-800 Rev B)",
                    "url": "https://pitchbookproperty.sharepoint.com/sites/PitchbookPropertySales/Shared%20Documents/Forms/AllItems.aspx?id=%2Fsites%2FPitchbookPropertySales%2FShared%20Documents%2FDevelopments%2FWillow%20Grove%20%2D%20Bedford%20MK42%209AW%2FWillow%20Grove%20%2D%20Brochure%2Epdf&parent=%2Fsites%2FPitchbookPropertySales%2FShared%20Documents%2FDevelopments%2FWillow%20Grove%20%2D%20Bedford%20MK42%209AW&p=true&ga=1&share=cQp0gGuQ0XStQZcSMWtt9YhtEgUDPhxO%2Dv%2DvTTgXVVQn7BIlnw",
                },
            ],
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "developer_illustrative",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "complete_footprints",
            "overlayAsset": {
                "localPath": "./site-plans/david_wilson_31_1d_sales.jpg",
                "imageSize": [2048, 965],
                "licensing": "third_party_repo_reference",
            },
            "alignment": overlay_align(
                "dwh_31_1d_sales", 2048, 965,
                "2D similarity fit to 41 matched DWH Parcel 3.1 Phase 1 roofs + 21 held-out checks (rot 55.96°)",
                "Marketing interactive site plan does not override approved CBC drawing V41005-102Q. Note: DWH marketing compass rose points incorrectly; fit locked to CAD geometry.",
            ),
            "notes": "Live DWH Interactive Site Plan 3.1 captured from dwh.co.uk/new-homes/dev001897-willow-grove/. 60/61 retail pins crosswalked to CAD roofs with exact GBP listed prices & sales statuses.",
        },
        {
            "id": "v2-barratt-willow-grove-lakeside-sales",
            "title": "Barratt Homes — Willow Grove Lakeside & Willowsway Site Plan (Brochure p.20)",
            "developer": "Barratt Homes",
            "development": "Willow Grove",
            "phase": "Earlier Phase — Lakeside Drive, Willowsway Road & Dane Lane Lake (Brochure p.20)",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "2_developer_site_plan",
            "drawingRef": "Willow-Grove-Brochure-p20",
            "revision": "Pitchbook Property Brochure p.20 (archived 2026-12-25)",
            "planningRef": "Earlier Willow Grove Barratt phase (built, corroborated by OSM)",
            "drawingDate": "2026-12-25",
            "format": "JPG (committed)",
            "url": "https://pitchbookproperty.sharepoint.com/sites/PitchbookPropertySales/Shared%20Documents/Forms/AllItems.aspx?id=%2Fsites%2FPitchbookPropertySales%2FShared%20Documents%2FDevelopments%2FWillow%20Grove%20%2D%20Bedford%20MK42%209AW%2FWillow%20Grove%20%2D%20Brochure%2Epdf&parent=%2Fsites%2FPitchbookPropertySales%2FShared%20Documents%2FDevelopments%2FWillow%20Grove%20%2D%20Bedford%20MK42%209AW&p=true&ga=1&share=cQp0gGuQ0XStQZcSMWtt9YhtEgUDPhxO%2Dv%2DvTTgXVVQn7BIlnw",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "developer_illustrative",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "osm_corroborated_partial",
            "overlayAsset": {
                "localPath": "./site-plans/barratt_willow_grove_lakeside_p20.jpg",
                "imageSize": [1024, 687],
                "licensing": "third_party_repo_reference",
            },
            "alignment": overlay_align(
                "barratt_willow_grove_lakeside_p20", 1024, 687,
                "2D similarity fit to 121 matched OSM buildings + 60 held-out checks (Lakeside Dr, Willowsway Rd, Red Salmon Rd & Dane Lane Lake; rot 0.29°)",
                "Brochure sales site plan covering earlier built Barratt Willow Grove parcels (Lakeside Drive, Willowsway Road, Dane Lane Lake); built footprints render from OSM.",
            ),
            "notes": "Archived from Pitchbook Property Willow Grove brochure p.20 (user-supplied image; SharePoint PDF requires sign-in). Aligns across built Barratt homes, Sales Centre, Show Homes and Dane Lane Lake shoreline.",
        },
        {
            "id": "v2-barratt-willow-grove-tawny-sales",
            "title": "Barratt Homes — Willow Grove Tawny Avenue & Harlequin Crescent Site Plan (Brochure p.21)",
            "developer": "Barratt Homes",
            "development": "Willow Grove",
            "phase": "Earlier Phase — Southern Cross, Tawny Avenue, Minnow Way & Harlequin Crescent (Brochure p.21)",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "2_developer_site_plan",
            "drawingRef": "Willow-Grove-Brochure-p21",
            "revision": "Pitchbook Property Brochure p.21 (archived 2026-12-25)",
            "planningRef": "Earlier Willow Grove Barratt phase (built, corroborated by OSM)",
            "drawingDate": "2026-12-25",
            "format": "JPG (committed)",
            "url": "https://pitchbookproperty.sharepoint.com/sites/PitchbookPropertySales/Shared%20Documents/Forms/AllItems.aspx?id=%2Fsites%2FPitchbookPropertySales%2FShared%20Documents%2FDevelopments%2FWillow%20Grove%20%2D%20Bedford%20MK42%209AW%2FWillow%20Grove%20%2D%20Brochure%2Epdf&parent=%2Fsites%2FPitchbookPropertySales%2FShared%20Documents%2FDevelopments%2FWillow%20Grove%20%2D%20Bedford%20MK42%209AW&p=true&ga=1&share=cQp0gGuQ0XStQZcSMWtt9YhtEgUDPhxO%2Dv%2DvTTgXVVQn7BIlnw",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "developer_illustrative",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "osm_corroborated_partial",
            "overlayAsset": {
                "localPath": "./site-plans/barratt_willow_grove_tawny_p21.jpg",
                "imageSize": [2000, 1313],
                "licensing": "third_party_repo_reference",
            },
            "alignment": overlay_align(
                "barratt_willow_grove_tawny_p21", 2000, 1313,
                "5-junction OSM initial fit (incl. Southern Cross roundabout) refined on 54 matched OSM buildings + 27 held-out checks (rot 53.38°)",
                "Brochure sales site plan covering earlier built Barratt Willow Grove parcels around Tawny Avenue, Minnow Way, Hedgehog Mead & Harlequin Crescent; built footprints render from OSM.",
            ),
            "notes": "Archived from Pitchbook Property Willow Grove brochure p.21 (user-supplied image; SharePoint PDF requires sign-in). Aligns across Play Area, Southern Cross roundabout, Tawny Avenue, Minnow Way and Harlequin Crescent.",
        },
        {
            "id": "v2-dwh-31-1d-brochure-p22",
            "title": "David Wilson Homes — Willow Grove Phase 1 Brochure Site Plan (H8774 Rev B, p.22)",
            "developer": "David Wilson Homes",
            "development": "Willow Grove",
            "phase": "Parcel 3.1 — Phase 1 (Brochure p.22, H8774 ID-EF-800 Rev B)",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "3_brochure_elevation",
            "drawingRef": "H8774 ID-EF-800",
            "revision": "Rev B — Brochure p.22 (archived 2026-12-25)",
            "planningRef": "Cross-check against CB/22/00880/RM (V41005-102Q)",
            "drawingDate": "2026-12-25",
            "format": "JPG (committed)",
            "url": "https://pitchbookproperty.sharepoint.com/sites/PitchbookPropertySales/Shared%20Documents/Forms/AllItems.aspx?id=%2Fsites%2FPitchbookPropertySales%2FShared%20Documents%2FDevelopments%2FWillow%20Grove%20%2D%20Bedford%20MK42%209AW%2FWillow%20Grove%20%2D%20Brochure%2Epdf&parent=%2Fsites%2FPitchbookPropertySales%2FShared%20Documents%2FDevelopments%2FWillow%20Grove%20%2D%20Bedford%20MK42%209AW&p=true&ga=1&share=cQp0gGuQ0XStQZcSMWtt9YhtEgUDPhxO%2Dv%2DvTTgXVVQn7BIlnw",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "developer_illustrative",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "complete_footprints",
            "overlayAsset": {
                "localPath": "./site-plans/david_wilson_31_1d_brochure_p22.jpg",
                "imageSize": [1024, 738],
                "licensing": "third_party_repo_reference",
            },
            "alignment": overlay_align(
                "dwh_31_1d_brochure_p22", 1024, 738,
                "Template-matched to locked dwh_31_1d_sales transform, validated on 49 matched dwh-31-ph1 roofs + 25 held-out checks (rot 55.94°)",
                "Brochure sheet (H8774 ID-EF-800 Rev B) with full house-type key matching the live DWH Interactive Site Plan 3.1 (v2-dwh-31-1d-sales); does not override approved CBC drawing V41005-102Q.",
            ),
            "notes": "Archived from Pitchbook Property Willow Grove brochure p.22 (user-supplied image; SharePoint PDF requires sign-in). Complements v2-dwh-31-1d-sales with the full brochure legend and revision tag.",
        },
        {
            "id": "v2-dwh-r7-sales",
            "title": "David Wilson Homes — Interactive Site Plan R7 (Parcel R7)",
            "developer": "David Wilson Homes",
            "development": "Willow Grove",
            "phase": "Parcel R7 (Interactive Site Plan R7, H7518)",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "2_developer_site_plan",
            "drawingRef": "r7_site-(1)",
            "revision": "Live retail snapshot (2026-12-25)",
            "planningRef": "Cross-check against 20/02603/MAR (0232 D5-P4)",
            "drawingDate": "2026-12-25",
            "format": "PNG -> JPG (committed)",
            "url": "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "developer_illustrative",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "complete_footprints",
            "overlayAsset": {
                "localPath": "./site-plans/david_wilson_r7_sales.jpg",
                "imageSize": [2048, 1663],
                "licensing": "third_party_repo_reference",
            },
            "alignment": overlay_align(
                "dwh_r7_sales", 2048, 1663,
                "2D similarity fit to 43 matched DWH Parcel R7 roofs + 21 held-out checks",
                "Marketing interactive site plan does not override approved Bedford Borough drawing WIXRP-MCB-ZZ-ZZ-DR-A-0232.",
            ),
            "notes": "Live DWH Interactive Site Plan R7 captured from dwh.co.uk/new-homes/dev001897-willow-grove/. 75/76 retail pins (including Plots 23–28 Wixams Falkirk apartments) crosswalked cleanly.",
        },
        {
            "id": "v2-dwh-31-2d-sales",
            "title": "David Wilson Homes — Interactive Site Plan 3.1 2D (Parcel 3.1 Phase 2)",
            "developer": "David Wilson Homes",
            "development": "Willow Grove",
            "phase": "Parcel 3.1 — Phase 2 (Interactive Site Plan 3.1 2D, H8833)",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "2_developer_site_plan",
            "drawingRef": "dwh_ph2_site",
            "revision": "Live retail snapshot (2026-12-25)",
            "planningRef": "Cross-check against CB/26/02062/VOC (V41009-102-O)",
            "drawingDate": "2026-12-25",
            "format": "PNG -> JPG (committed)",
            "url": "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "developer_illustrative",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "complete_footprints",
            "overlayAsset": {
                "localPath": "./site-plans/david_wilson_31_2d_sales.jpg",
                "imageSize": [2048, 1246],
                "licensing": "third_party_repo_reference",
            },
            "alignment": overlay_align(
                "dwh_31_2d_sales", 2048, 1246,
                "2D similarity fit to 134 matched Parcel 3.1 Phase 2 roofs + 67 held-out checks (rot 6.04°)",
                "Marketing plan does not override approved CBC Oct 2026 drawing V41009-102-O. Note: DWH website Plot 180 pin is misplaced ~153 m east; overridden visually to Plot 180 roof.",
            ),
            "notes": "Live DWH Interactive Site Plan 3.1 2D captured from dwh.co.uk/new-homes/dev001897-willow-grove/. All 116/116 retail pins matched to CAD roofs; 52 western/southern Phase 2 DWH homes reclassified from barratt-31-ph2-approved.",
        },
        {
            "id": "v2-dwh-overall-nov25",
            "title": "David Wilson & Barratt Homes — Willow Grove Overall Plan (Nov 2025)",
            "developer": "David Wilson Homes & Barratt Homes",
            "development": "Willow Grove",
            "phase": "Overall Development Masterplan (Nov 2025)",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "4_masterplan",
            "drawingRef": "531618_bn_wixams_masterplanupdate_1200x594mm_nov25",
            "revision": "Nov 2025 (archived 2026-12-25)",
            "planningRef": "Illustrative marketing overview only",
            "drawingDate": "2025-11",
            "format": "JPG (committed)",
            "url": "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/",
            "coverageStatus": "catalogued_not_georeferenced",
            "geometryConfidence": "masterplan_conceptual",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "not_digitised",
            "overlayAsset": {
                "localPath": "./site-plans/david_wilson_overall_nov25.jpg",
                "imageSize": [2048, 1013],
                "licensing": "third_party_repo_reference",
            },
            "alignment": {
                "method": "Saved reference only (stylised aerial composite; test fit RMSE 33.68 m, check RMSE 80.56 m > 8 m threshold)",
                "rmseM": None,
                "warning": "Kept as non-georeferenced reference sheet because the composite marketing aerial distorts inter-parcel distances.",
            },
            "notes": "Overall Nov 2025 Barratt & David Wilson Homes Willow Grove masterplan showing DWH vs Barratt parcel splits, schools, and Town Centre. Sharp parcel-level overlays are used in the 3D scene instead.",
        },
        {
            "id": "v2-dwh-willow-grove",
            "title": "David Wilson Homes — Willow Grove Parcels R6–R7 Approved Site Layout",
            "developer": "David Wilson Homes",
            "development": "Willow Grove",
            "phase": "Parcels R6–R7 (20/02603/MAR)",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "1_approved_planning",
            "drawingRef": "WIXRP-MCB-ZZ-ZZ-DR-A-0232",
            "revision": "D5-P4 (archived 2026-12-22)",
            "planningRef": "20/02603/MAR & 23/01616/M73 (Bedford Borough)",
            "drawingDate": "2021-08-09",
            "format": "PDF + JPG (committed)",
            "url": "https://edrms.bedford.gov.uk/OpenDocument.aspx?id=8aC4w938zp7vfLUxnRgbbg%3d%3d&name=20+02603+MAR+V010B.pdf",
            "alternateUrls": [
                {"label": "2024 Approved S73 Overall (23/01616/M73)", "url": "https://edrms.bedford.gov.uk/OpenDocument.aspx?id=%2fblkFZi1%2fmwZs6PS1fBYcA%3d%3d&name=23+01616+M73+V02A..pdf"},
                {"label": "DWH retail ISP live snapshot (dev001897)", "url": "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/"},
            ],
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "verified_approved",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "partial_footprints",
            "overlayAsset": {
                "localPath": "./site-plans/david_wilson_willow_grove_r6_r7.jpg",
                "imageSize": [2048, 1449],
                "licensing": "official_planning_public_record",
            },
            "alignment": overlay_align(
                "dwh_willow_grove_r6_r7", 2048, 1449,
                "2D similarity fit to 6 distributed OSM landmarks + 4 held-out checks (McBains 1:500 CAD lock)",
                "Approved council planning layout georeferenced cleanly (fit 0.34 m, check 0.66 m). Internal block IDs (R67-*) are NOT retail sales plot numbers (dwh.co.uk dev001897 requires drawing crosswalk).",
            ),
            "notes": "Official Bedford Borough Council approved David Wilson Homes Parcels R6–R7 layout (DWH logo on schedule). 66 non-overlapping building blocks extracted cleanly over previously empty OSM area.",
        },
        {
            "id": "v2-dwh-barratt-willow-grove-2024",
            "title": "David Wilson & Barratt Homes — Willow Grove 2024 Approved S73 Overall (R1a–R9)",
            "developer": "David Wilson Homes & Barratt Homes",
            "development": "Willow Grove",
            "phase": "All Parcels R1a, R6, R7, R8 & R9 (23/01616/M73)",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "1_approved_planning",
            "drawingRef": "H7519-PL-BBC-102",
            "revision": "REV A (Dec 2023 / approved Jan 2024)",
            "planningRef": "23/01616/M73 (Bedford Borough)",
            "drawingDate": "2023-12-06",
            "format": "PDF + JPG (committed)",
            "url": "https://edrms.bedford.gov.uk/OpenDocument.aspx?id=%2fblkFZi1%2fmwZs6PS1fBYcA%3d%3d&name=23+01616+M73+V02A..pdf",
            "alternateUrls": [
                {"label": "2021 Overall Layout 0230 D5-P4 (PDF)", "url": "https://edrms.bedford.gov.uk/OpenDocument.aspx?id=nOaXUjeWRhenrI0mjWSCng%3d%3d&name=20+02603+MAR+V008B.pdf"},
            ],
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "verified_approved",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "osm_corroborated_partial",
            "overlayAsset": {
                "localPath": "./site-plans/david_wilson_barratt_willow_grove_2024.jpg",
                "imageSize": [2048, 1448],
                "licensing": "official_planning_public_record",
            },
            "alignment": overlay_align(
                "dwh_willow_grove_2024", 2048, 1448,
                "2D similarity fit to 4 exact OSM landmarks (RB_PRIM, LAKE_S_RB, SCH_U_C, TOWN_PARK) + leave-one-out check",
                "1.2 km overall S73 sheet (off by default so sharper parcel sheets stay unobstructed; toggle on to compare all 5 Willow Grove parcels).",
            ),
            "notes": "Latest approved overall layout covering 495 dwellings across both David Wilson Homes (R1a, R6, R7) and Barratt Homes (R8, R9).",
        },
        {
            "id": "v2-dwh-willow-grove-r1a",
            "title": "David Wilson Homes — Willow Grove Parcel R1a Approved Site Layout",
            "developer": "David Wilson Homes",
            "development": "Willow Grove",
            "phase": "Parcel R1a (20/02603/MAR)",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "1_approved_planning",
            "drawingRef": "WIXRP-MCB-ZZ-ZZ-DR-A-0231",
            "revision": "D5-P4 (archived 2026-12-22)",
            "planningRef": "20/02603/MAR (Bedford Borough)",
            "drawingDate": "2021-08-09",
            "format": "PDF + JPG (committed)",
            "url": "https://edrms.bedford.gov.uk/OpenDocument.aspx?id=gUlHU29cw%2ftXzC1afrMi6w%3d%3d&name=20+02603+MAR+V009B.pdf",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "verified_approved",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "partial_footprints",
            "overlayAsset": {
                "localPath": "./site-plans/david_wilson_willow_grove_r1a.jpg",
                "imageSize": [2048, 1449],
                "licensing": "official_planning_public_record",
            },
            "alignment": overlay_align(
                "dwh_willow_grove_r1a", 2048, 1449,
                "2D similarity fit to 6 distributed OSM R1a buildings + 4 held-out checks (88.2% CAD edge match)",
                "Approved council planning layout georeferenced cleanly (fit 0.20 m, check 0.29 m). Built/under-construction R1a homes use OSM footprints; 18 unbuilt approved blocks added from CAD.",
            ),
            "notes": "Official Bedford Borough Council approved David Wilson Homes Parcel R1a layout (DWH logo on schedule). 18 unbuilt western-bend/infill blocks extracted.",
        },
        {
            "id": "v2-barratt-r5r6-2020-planning",
            "title": "Barratt Homes — Willow Grove Parcels R5, R6 & Former School Land Approved Layout (268 Homes)",
            "developer": "Barratt Homes",
            "development": "Willow Grove",
            "phase": "Parcels R5, R6 & Former School Land (19/02071/MAR)",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "1_approved_planning",
            "drawingRef": "WIXR5-MCB-ZZ-ZZ-DR-A-0230",
            "revision": "D5-P5 (received 2020-02-19, 19/02071/MAR)",
            "planningRef": "19/02071/MAR (Bedford Borough)",
            "drawingDate": "2020-02-19",
            "format": "PDF -> JPG (committed)",
            "url": "https://edrms.bedford.gov.uk/SearchResults.aspx?appNumber=19%2F02071%2FMAR",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "verified_approved",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "osm_corroborated_partial",
            "overlayAsset": {
                "localPath": "./site-plans/barratt_wg_r5_r6_19_02071_approved.jpg",
                "imageSize": [2048, 1449],
                "licensing": "official_planning_public_record",
            },
            "alignment": overlay_align(
                "barratt_wg_r5_r6_19_02071", 2048, 1449,
                "2D similarity fit at 1:500@A0 CAD scale anchored to Dane Lane Lake & refined onto built OSM Willow Grove R5/R6 buildings (2/3 fit, 1/3 held-out check)",
                "Built homes render from OpenStreetMap (zero duplication with 0232 DWH R6–R7).",
            ),
            "notes": "Official Bedford Borough Council approved site layout (19/02071/MAR V02A) for 268 dwellings at Willow Grove R5, R6 and former school land. 357 OSM buildings inside plan crop.",
        },
        {
            "id": "v2-bdw-r2-2018-planning",
            "title": "BDW Trading — Willow Grove Parcel R2 Approved Site Layout (239/240 Homes)",
            "developer": "Barratt Homes / David Wilson Homes (BDW Trading)",
            "development": "Willow Grove",
            "phase": "Parcel R2 (17/02486/MAR)",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "1_approved_planning",
            "drawingRef": "59049-1101",
            "revision": "Rev C (received 2018-01-04, 17/02486/MAR)",
            "planningRef": "17/02486/MAR (Bedford Borough)",
            "drawingDate": "2018-01-04",
            "format": "PDF -> JPG (committed)",
            "url": "https://edrms.bedford.gov.uk/SearchResults.aspx?appNumber=17%2F02486%2FMAR",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "verified_approved",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "osm_corroborated_partial",
            "overlayAsset": {
                "localPath": "./site-plans/bdw_wg_r2_17_02486_approved.jpg",
                "imageSize": [2048, 1449],
                "licensing": "official_planning_public_record",
            },
            "alignment": overlay_align(
                "bdw_wg_r2_17_02486", 2048, 1449,
                "2D similarity fit at 1:1000@A2 CAD scale refined onto built OSM Willow Grove R2 buildings (2/3 fit, 1/3 held-out check)",
                "Completed historic parcel — built footprints render from OpenStreetMap (no duplication).",
            ),
            "notes": "Official Bedford Borough Council approved site layout (17/02486/MAR V02C) for 239/240 dwellings at Willow Grove Parcel R2. 277 OSM buildings inside plan crop.",
        },
        {
            "id": "v2-bdw-r3r4-2017-planning",
            "title": "BDW Trading — Willow Grove Parcels R3 & R4 Approved Site Layout (81 Homes)",
            "developer": "David Wilson Homes / Barratt Homes (BDW Trading)",
            "development": "Willow Grove",
            "phase": "Parcels R3 & R4 (17/00854/MAR)",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "1_approved_planning",
            "drawingRef": "59049-101",
            "revision": "Rev B (received 2017-06-27, 17/00854/MAR)",
            "planningRef": "17/00854/MAR (Bedford Borough)",
            "drawingDate": "2017-06-27",
            "format": "PDF -> JPG (committed)",
            "url": "https://edrms.bedford.gov.uk/SearchResults.aspx?appNumber=17%2F00854%2FMAR",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "verified_approved",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "osm_corroborated_partial",
            "overlayAsset": {
                "localPath": "./site-plans/bdw_wg_r3r4_17_00854_approved.jpg",
                "imageSize": [2048, 1449],
                "licensing": "official_planning_public_record",
            },
            "alignment": overlay_align(
                "bdw_wg_r3r4_17_00854", 2048, 1449,
                "2D similarity fit at 1:1000@A2 CAD scale refined onto built OSM Willow Grove R3/R4 buildings (2/3 fit, 1/3 held-out check)",
                "Completed historic parcel — built footprints render from OpenStreetMap (no duplication).",
            ),
            "notes": "Official Bedford Borough Council approved site layout (17/00854/MAR V002B) for 81 dwellings at Willow Grove Parcels R3 & R4. 213 OSM buildings inside plan crop.",
        },
        {
            "id": "v2-bdw-r10-2018-planning",
            "title": "BDW Trading — Willow Grove Parcel R10 Approved Site Layout (92 Homes)",
            "developer": "Barratt Homes (BDW Trading)",
            "development": "Willow Grove",
            "phase": "Parcel R10 (18/00101/MAR)",
            "village": "v2-willow-grove",
            "villageName": "Willow Grove (Village 2)",
            "sourceTier": "1_approved_planning",
            "drawingRef": "LHG 59049-2101",
            "revision": "Rev E (received 2018-09-21, 18/00101/MAR)",
            "planningRef": "18/00101/MAR (Bedford Borough)",
            "drawingDate": "2018-09-21",
            "format": "PDF -> JPG (committed)",
            "url": "https://edrms.bedford.gov.uk/SearchResults.aspx?appNumber=18%2F00101%2FMAR",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "verified_approved",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "osm_corroborated_partial",
            "overlayAsset": {
                "localPath": "./site-plans/bdw_wg_r10_18_00101_approved.jpg",
                "imageSize": [2048, 1447],
                "licensing": "official_planning_public_record",
            },
            "alignment": overlay_align(
                "bdw_wg_r10_18_00101", 2048, 1447,
                "2D similarity fit at 1:500@A1 CAD scale refined onto built OSM Willow Grove R10 buildings (2/3 fit, 1/3 held-out check)",
                "Completed historic parcel — built footprints render from OpenStreetMap (no duplication).",
            ),
            "notes": "Official Bedford Borough Council approved site layout (18/00101/MAR V47B) for 92 dwellings at Willow Grove Parcel R10. 270 OSM buildings inside plan crop.",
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
            "title": "Tilia & Hopkins Homes — Greenway View (Joint Site Plan, 168 Homes)",
            "developer": "Tilia Homes & Hopkins Homes",
            "development": "Greenway View",
            "phase": "168-home joint parcel (Plots 1–168)",
            "village": "v3-cromwell-place",
            "villageName": "Cromwell Place (Village 3)",
            "sourceTier": "2_developer_site_plan",
            "drawingRef": "greenway-view-site-map-clean-2 / brochures p.24–25",
            "revision": "Oct 2025 (archived 2026-12-22)",
            "planningRef": "Pending portal check",
            "drawingDate": "2025-10",
            "format": "JPG + Vector PDFs (committed)",
            "url": "https://www.hopkinshomes.co.uk/media/kbch2doy/greenway-view-site-map-clean-2.jpg",
            "alternateUrls": [
                {"label": "Hopkins joint brochure (PDF)", "url": "https://www.hopkinshomes.co.uk/media/wywe3c4k/tilia-homes-at-hopkins-brochure.pdf"},
                {"label": "Tilia split brochure (PDF)", "url": "https://www.tiliahomes.co.uk/media/fgrexemy/149600053-tilia-split-brouchure-web-only_organized.pdf"},
            ],
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "developer_illustrative",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "complete_footprints",
            "overlayAsset": {
                "localPath": "./site-plans/tilia_hopkins_greenway_view_joint.jpg",
                "imageSize": [1883, 2048],
                "licensing": "third_party_repo_reference",
            },
            "alignment": overlay_align(
                "greenway_view", 1883, 2048,
                "2D similarity fit to 6 OSM Road 107 / Four Acre Dr junctions + 3 held-out check points",
                "All 168 residential units (63 Hopkins, 63 Tilia, 42 Affordable) digitised from vector PDFs; roofs/elevations are illustrative.",
            ),
            "notes": "End-to-end gold-standard parcel: 168 residential units across 153 buildings (incl. Hollingford House 130–138 & Affordable 156–163), 13 roads/private drives, Central Garden Square & Western Greenway park.",
        },
        {
            "id": "v3-tilia-greenway-view-key",
            "title": "Tilia Homes — Greenway View Sales Site Plan",
            "developer": "Tilia Homes",
            "development": "Greenway View",
            "phase": "Tilia plots (63 private + shared affordable)",
            "village": "v3-cromwell-place",
            "villageName": "Cromwell Place (Village 3)",
            "sourceTier": "2_developer_site_plan",
            "drawingRef": "149600053-tilia-split-brochure p.25",
            "revision": "Oct 2025 (archived 2026-12-22)",
            "planningRef": "Shared with v3-tilia-hopkins-greenway-view-2025",
            "drawingDate": "2025-10",
            "format": "JPG (committed)",
            "url": "https://www.tiliahomes.co.uk/media/fgrexemy/149600053-tilia-split-brouchure-web-only_organized.pdf",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "developer_illustrative",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "complete_footprints",
            "overlayAsset": {
                "localPath": "./site-plans/tilia_greenway_view.jpg",
                "imageSize": [2048, 1448],
                "licensing": "third_party_repo_reference",
            },
            "alignment": overlay_align(
                "tilia_greenway_view", 2048, 1448,
                "2D similarity fit to matched Tilia Greenway View roofs + held-out checks (brochure p.25)",
                "Tilia-branded sales site plan showing Tilia private plots (63 homes) and shared affordable homes; Hopkins plots greyed out.",
            ),
            "notes": "Tilia-branded colour-coded plot key extracted from Tilia's brochure p.25. All 55 Tilia buildings (63 private units) are digitised in 3D.",
        },
        {
            "id": "v3-hopkins-greenway-view-key",
            "title": "Hopkins Homes — Greenway View Sales Site Plan",
            "developer": "Hopkins Homes",
            "development": "Greenway View",
            "phase": "Hopkins plots (63 private + shared affordable)",
            "village": "v3-cromwell-place",
            "villageName": "Cromwell Place (Village 3)",
            "sourceTier": "2_developer_site_plan",
            "drawingRef": "tilia-homes-at-hopkins-brochure p.24",
            "revision": "Oct 2025 (archived 2026-12-22)",
            "planningRef": "Shared with v3-tilia-hopkins-greenway-view-2025",
            "drawingDate": "2025-10",
            "format": "JPG (committed)",
            "url": "https://www.hopkinshomes.co.uk/media/wywe3c4k/tilia-homes-at-hopkins-brochure.pdf",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "developer_illustrative",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "complete_footprints",
            "overlayAsset": {
                "localPath": "./site-plans/hopkins_greenway_view.jpg",
                "imageSize": [2048, 1448],
                "licensing": "third_party_repo_reference",
            },
            "alignment": overlay_align(
                "hopkins_greenway_view", 2048, 1448,
                "2D similarity fit to matched Hopkins Greenway View roofs + held-out checks (brochure p.24)",
                "Hopkins-branded sales site plan showing Hopkins private plots (63 homes) and shared affordable homes; Tilia plots greyed out.",
            ),
            "notes": "Hopkins-branded colour-coded plot key extracted from Hopkins' brochure p.24. All 63 Hopkins buildings (63 private units) are digitised in 3D.",
        },
        {
            "id": "v3-abbey-parcel34-2022-planning",
            "title": "Abbey Developments — Parcel 3.4 Approved Site Layout (Royal Gardens, 232 Homes)",
            "developer": "Abbey New Homes",
            "development": "Royal Gardens",
            "phase": "Parcel 3.4 (21/02615/MAR — 166 houses + 66 flats)",
            "village": "v3-cromwell-place",
            "villageName": "Cromwell Place (Village 3)",
            "sourceTier": "1_approved_planning",
            "drawingRef": "2044/P/10.02 Rev B",
            "revision": "V002B (received 2022-11-17, approved Dec 2022)",
            "planningRef": "21/02615/MAR (Bedford Borough)",
            "drawingDate": "2022-11-17",
            "format": "PDF -> JPG (committed)",
            "url": "https://edrms.bedford.gov.uk/SearchResults.aspx?appNumber=21%2F02615%2FMAR",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "verified_approved",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "complete_footprints",
            "overlayAsset": {
                "localPath": "./site-plans/abbey_parcel34_21_02615_approved.jpg",
                "imageSize": [1449, 2048],
                "licensing": "official_planning_public_record",
            },
            "alignment": overlay_align(
                "abbey_parcel34_21_02615", 1449, 2048,
                "2D similarity fit at 1:500@A0 CAD scale refined onto 151 vector Abbey SVG building footprints (2/3 fit, 1/3 held-out check)",
                "Official Tier-1 approved layout (232 dwellings: 111 private houses, 63 private flats, 55 affordable houses, 3 affordable flats). Existing 151 vector SVG buildings (~196 estimated units) already cover all main blocks.",
            ),
            "notes": "Reconciles the ~36-unit difference between Abbey's Dec 2021 SVG estimate (196 units) and the 232 approved dwellings (66 flats/apartments across multi-unit blocks). Zero duplicate buildings added.",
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
            "revision": "2021-12 (archived 2026-12-22)",
            "planningRef": "21/02615/MAR (Bedford Borough)",
            "drawingDate": "2021-12",
            "format": "SVG + JPG (committed)",
            "url": "https://www.abbeynewhomes.co.uk/wp-content/uploads/2021/12/06253-03-Abbey-Homes-Royal-Gardens-Ph1_2-SVG-1.svg",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "developer_illustrative",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "plot_boundaries_only",
            "overlayAsset": {
                "localPath": "./site-plans/abbey_royal_gardens_ph1_2.jpg",
                "imageSize": [1243, 2048],
                "licensing": "third_party_repo_reference",
            },
            "alignment": overlay_align(
                "abbey_royal_gardens", 1243, 2048,
                "2D similarity fit to 6 OSM road junctions + 3 held-out check points",
                "151 vector plot boundaries from #landmark-plots. Separate roof outlines and heights are unverified.",
            ),
            "notes": "Original vector SVG 06253-03 committed in public/site-plans/ alongside rasterised overlay.",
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
            "revision": "Archived 2026-12-22",
            "planningRef": "21/01440/MAR (Bedford Borough) · NMA 26/00966/NMA (plots 10–15)",
            "drawingDate": None,
            "format": "JPG (committed)",
            "url": "https://www.taylorwimpey.co.uk/-/twdxmedia/Images/Business-Units/South-Midlands/Sales/Cromwell-Place/Cromwell-Place-web_siteplan.jpg",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "developer_illustrative",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "partial_footprints",
            "overlayAsset": {
                "localPath": "./site-plans/taylor_wimpey_cromwell_ph1.jpg",
                "imageSize": [1228, 2048],
                "licensing": "third_party_repo_reference",
            },
            "alignment": overlay_align(
                "taylor_wimpey_ph1", 1228, 2048,
                "Similarity fit to 8 mapped road controls, no independent checks",
                "37 coloured building footprints extracted via raster segmentation.",
            ),
            "notes": "Covers Orchid Way, Violet Road and Copper Close area.",
        },
        {
            "id": "v3-taylor-wimpey-ph2",
            "title": "Taylor Wimpey Cromwell Place Phase 2 Site Plan",
            "developer": "Taylor Wimpey",
            "development": "Cromwell Place",
            "phase": "Phase 2",
            "village": "v3-cromwell-place",
            "villageName": "Cromwell Place (Village 3)",
            "sourceTier": "2_developer_site_plan",
            "drawingRef": "Cromwel-Place-Phase-2-Siteplan-WEB-(1)",
            "revision": "Archived 2026-12-22",
            "planningRef": "21/01440/MAR (Bedford Borough) · NMA 26/00966/NMA (plots 10–15)",
            "drawingDate": "2026",
            "format": "JPG (committed)",
            "url": "https://www.taylorwimpey.co.uk/-/twdxmedia/Images/Business-Units/South-Midlands/Sales/Cromwell-Place/Cromwel-Place-Phase-2-Siteplan-WEB-%281%29.png",
            "alternateUrls": [
                {"label": "Essential Information 2026 (PDF)", "url": "https://www.taylorwimpey.co.uk/-/twdxmedia/Files/Business-Units/South-Midlands/Sales/Cromwell-Place/Cromwell-Place-Phase-2---Essential-Information-2026.pdf"},
            ],
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "developer_illustrative",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "complete_footprints",
            "overlayAsset": {
                "localPath": "./site-plans/taylor_wimpey_cromwell_ph2.jpg",
                "imageSize": [2048, 2048],
                "licensing": "third_party_repo_reference",
            },
            "alignment": overlay_align(
                "taylor_wimpey_ph2", 2048, 2048,
                "Similarity fit to 6 mapped road controls, no independent checks",
                "77 building footprints & 3 estate roads extracted from raster site plan. Heights/roofs are illustrative.",
            ),
            "notes": "Indicative registration using Sage Road, Mahogany Road and Violet Road junctions.",
        },
        {
            "id": "v3-taylor-wimpey-parcel35-2022-planning",
            "title": "Taylor Wimpey — Parcel 3.5 Approved Site Layout (Cromwell Place, 180 Homes)",
            "developer": "Taylor Wimpey",
            "development": "Cromwell Place",
            "phase": "Parcel 3.5 (21/01440/MAR — 135 private + 45 affordable)",
            "village": "v3-cromwell-place",
            "villageName": "Cromwell Place (Village 3)",
            "sourceTier": "1_approved_planning",
            "drawingRef": "P20-2649_01 Rev AO",
            "revision": "V67B (received 2022-09-29, approved Oct 2022)",
            "planningRef": "21/01440/MAR (Bedford Borough) · amended by 26/00966/NMA (plots 10–15)",
            "drawingDate": "2022-09-29",
            "format": "PDF -> JPG (committed)",
            "url": "https://edrms.bedford.gov.uk/SearchResults.aspx?appNumber=21%2F01440%2FMAR",
            "alternateUrls": [
                {"label": "NMA 26/00966/NMA (plots 10–15)", "url": "https://edrms.bedford.gov.uk/SearchResults.aspx?appNumber=26%2F00966%2FNMA"},
            ],
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "verified_approved",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "partial_footprints",
            "overlayAsset": {
                "localPath": "./site-plans/taylor_wimpey_parcel35_21_01440_approved.jpg",
                "imageSize": [1449, 2048],
                "licensing": "official_planning_public_record",
            },
            "alignment": overlay_align(
                "taylor_wimpey_parcel35_21_01440", 1449, 2048,
                "2D similarity fit at 1:500@A0 CAD scale matching V67B wall linework onto locked Taylor Wimpey Ph1/Ph2 + OSM buildings (2/3 fit, 1/3 held-out check)",
                "Approved Tier-1 CAD layout (180 dwellings vs ~160 units across TW Ph1/Ph2 digitised sales plans). NMA 26/00966/NMA amends elevations/floor plans for plots 10–15.",
            ),
            "notes": "Official Bedford Borough Council approved Parcel 3.5 site layout (21/01440/MAR V67B). Locked cleanly at 0.76 m independent check RMSE against built OSM & Taylor Wimpey Phase 1/2.",
        },
        {
            "id": "v3-uc-os5-landscape-v13-2026",
            "title": "Urban&Civic — Open Space 5 (OS5) Landscaping Plan (Exhibition Boards V13)",
            "developer": "Urban&Civic (Proposed)",
            "development": "Open Space 5 (OS5)",
            "phase": "April 2026 consultation (Board 5)",
            "village": "v3-cromwell-place",
            "villageName": "Cromwell Place (Village 3)",
            "sourceTier": "4_masterplan",
            "drawingRef": "UC_WIXHAMS_EXHIBITION-BOARDS_V13 (Board 5)",
            "revision": "April 2026 consultation",
            "planningRef": "Pre-application consultation (June 2026 target)",
            "drawingDate": "2026-04",
            "format": "PDF crop -> JPG (committed)",
            "url": "https://www.wixams.town/2026/07/town-centre-open-spaces-applications-overview/",
            "coverageStatus": "catalogued_not_georeferenced",
            "geometryConfidence": "masterplan_conceptual",
            "planningStatus": "proposed",
            "plotDigitisationStatus": "not_digitised",
            "overlayAsset": {
                "localPath": "./site-plans/uc_wixams_os5_landscape_2026_v13.jpg",
                "imageSize": [1600, 983],
                "licensing": "third_party_repo_reference",
            },
            "alignment": {
                "method": "Saved reference sheet (illustration without survey GCPs)",
                "rmseM": None,
                "warning": "Indicative landscaping proposal (ecological area, garden rooms, central lawn, swale, orchard, SNEAP, birch grove). Not yet approved or built.",
            },
            "notes": "Extracted from user-supplied UC_WIXHAMS_EXHIBITION-BOARDS_V13.pdf (Board 5 bottom-left).",
        },
        {
            "id": "v3-uc-os8-landscape-v13-2026",
            "title": "Urban&Civic — Open Space 8 (OS8) Landscaping Plan (Exhibition Boards V13)",
            "developer": "Urban&Civic (Proposed)",
            "development": "Open Space 8 (OS8)",
            "phase": "April 2026 consultation (Board 5)",
            "village": "v3-cromwell-place",
            "villageName": "Cromwell Place (Village 3)",
            "sourceTier": "4_masterplan",
            "drawingRef": "UC_WIXHAMS_EXHIBITION-BOARDS_V13 (Board 5)",
            "revision": "April 2026 consultation",
            "planningRef": "Pre-application consultation (June 2026 target)",
            "drawingDate": "2026-04",
            "format": "PDF crop -> JPG (committed)",
            "url": "https://www.wixams.town/2026/07/town-centre-open-spaces-applications-overview/",
            "coverageStatus": "catalogued_not_georeferenced",
            "geometryConfidence": "masterplan_conceptual",
            "planningStatus": "proposed",
            "plotDigitisationStatus": "not_digitised",
            "overlayAsset": {
                "localPath": "./site-plans/uc_wixams_os8_landscape_2026_v13.jpg",
                "imageSize": [1600, 1253],
                "licensing": "third_party_repo_reference",
            },
            "alignment": {
                "method": "Saved reference sheet (illustration without survey GCPs)",
                "rmseM": None,
                "warning": "Indicative landscaping proposal (dual kickabout spaces). Not yet approved or built.",
            },
            "notes": "Extracted from user-supplied UC_WIXHAMS_EXHIBITION-BOARDS_V13.pdf (Board 5 bottom-right).",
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
            "revision": "2025-11-21 (archived 2026-12-22)",
            "planningRef": "Bedfordshire Archives BorBPC65/4/20",
            "drawingDate": "2025-11-21",
            "format": "JPG + PDF sheets",
            "url": "https://bedsarchivescat.bedford.gov.uk/Details/archive/110813735",
            "alternateUrls": [
                {"label": "Attachment a (PDF)", "url": "https://bedsarchivescat.bedford.gov.uk/docs/BorBPC65-4-20a.pdf"},
                {"label": "Attachment b (PDF)", "url": "https://bedsarchivescat.bedford.gov.uk/docs/BorBPC65-4-20b.pdf"},
                {"label": "Attachment c (PDF)", "url": "https://bedsarchivescat.bedford.gov.uk/docs/BorBPC65-4-20c.pdf"},
                {"label": "Attachment d (PDF)", "url": "https://bedsarchivescat.bedford.gov.uk/docs/BorBPC65-4-20d.pdf"},
            ],
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "developer_illustrative",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "partial_footprints",
            "overlayAsset": {
                "localPath": "./site-plans/vistry_parcel32_b.jpg",
                "imageSize": [1874, 2048],
                "licensing": "official_archive_repo_reference",
            },
            "alignment": overlay_align(
                "vistry_parcel32", 1874, 2048,
                "2D similarity fit via Sheet A (45m roundabout, Meadow Rd, Brookside Rd, V4.5 edge) to Sheet B corners + 2 held-out checks",
                "Re-aligned west of Brookside Rd & north of Greenway View (zero overlap with Abbey Royal Gardens). Heights/roofs are illustrative.",
            ),
            "notes": "Both sheets a & b committed to public/site-plans/. Amplius handover confirms first 6 homes completed.",
        },

        # --- VILLAGE 4: HARROWDEN GREEN ---
        {
            "id": "v4-bellway-parcel4-2024-planning",
            "title": "Bellway Homes — Parcel 4 Approved Site Layout (Brook Meadows, 111 Homes)",
            "developer": "Bellway Homes",
            "development": "Brook Meadows",
            "phase": "Parcel 4 (23/01008/MAR — former school land)",
            "village": "v4-harrowden-green",
            "villageName": "Harrowden Green (Village 4)",
            "sourceTier": "1_approved_planning",
            "drawingRef": "WIX44-MCB-ZZ-ZZ-DR-A-0230",
            "revision": "D5-P3 (received 2023-12-19, approved Jan 2024)",
            "planningRef": "23/01008/MAR (Bedford Borough)",
            "drawingDate": "2023-12-19",
            "format": "PDF -> JPG (committed)",
            "url": "https://edrms.bedford.gov.uk/SearchResults.aspx?appNumber=23%2F01008%2FMAR",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "verified_approved",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "complete_footprints",
            "overlayAsset": {
                "localPath": "./site-plans/bellway_parcel4_23_01008_approved.jpg",
                "imageSize": [1447, 2048],
                "licensing": "official_planning_public_record",
            },
            "alignment": overlay_align(
                "bellway_parcel4_23_01008", 1447, 2048,
                "2D similarity fit at 1:500@A1 CAD scale refined onto Bellway Brook Meadows footprints (2/3 fit, 1/3 held-out check)",
                "Official Tier-1 approved layout (111 dwellings). 11 previously uncoloured/affordable buildings (~21 est. units) extracted cleanly with zero overlap.",
            ),
            "notes": "Reconciles Bellway Brook Meadows sales plan (90 bldgs / ~96 units) up to the full 111 approved dwellings (incl. affordable blocks).",
        },
        {
            "id": "v4-bellway-parcel45-2019-planning",
            "title": "Bellway Homes — Parcel 4.5 Approved Site Layout (Brook View, 137 Homes)",
            "developer": "Bellway Homes",
            "development": "Brook View",
            "phase": "Parcel 4.5 (19/00546/MAR)",
            "village": "v4-harrowden-green",
            "villageName": "Harrowden Green (Village 4)",
            "sourceTier": "1_approved_planning",
            "drawingRef": "WIX45-MCB-ZZ-ZZ-DR-A-0230",
            "revision": "D5-P4 (received 2019-09-11)",
            "planningRef": "19/00546/MAR (Bedford Borough)",
            "drawingDate": "2019-09-11",
            "format": "PDF -> JPG (committed)",
            "url": "https://edrms.bedford.gov.uk/SearchResults.aspx?appNumber=19%2F00546%2FMAR",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "verified_approved",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "osm_corroborated_partial",
            "overlayAsset": {
                "localPath": "./site-plans/bellway_parcel45_19_00546_approved.jpg",
                "imageSize": [2048, 1447],
                "licensing": "official_planning_public_record",
            },
            "alignment": overlay_align(
                "bellway_parcel45_19_00546", 2048, 1447,
                "2D similarity fit at 1:500@A1 CAD scale refined onto built OSM Village 4 Parcel 4.5 (Brook View) buildings (2/3 fit, 1/3 held-out check)",
                "Completed historic parcel — 146 built OSM buildings inside plan crop (zero duplication with Brook Meadows).",
            ),
            "notes": "Official Bedford Borough Council approved site layout (19/00546/MAR V02B) for 137 dwellings at Brook View (Parcel 4.5).",
        },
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
            "planningRef": "23/01008/MAR (Bedford Borough)",
            "drawingDate": "2026-05-01",
            "format": "WEBP",
            "url": "https://cms.bellway.co.uk/media/resized-images/division/northern-home-counties/brook-meadows/siteplans/_huge/3213670/Brook_Meadows_Site_Plan_2026-05-01-144111_pfcj.webp",
            "alternateUrls": [
                {"label": "bpha / Domovo tenure brochure (PDF)", "url": "https://d2xokewp4q7xcs.cloudfront.net/properties/1746011254_Brook_Meadows_Wixams_brochure_%28April_2025%29.pdf"},
            ],
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "developer_illustrative",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "partial_footprints",
            "overlayAsset": {
                "localPath": "./site-plans/bellway_brook_meadows.jpg",
                "imageSize": [1448, 2048],
                "licensing": "third_party_repo_reference",
            },
            "alignment": overlay_align(
                "bellway_brook_meadows", 1448, 2048,
                "2D similarity fit to 5 OSM Meadow Rd / Kendal / Beeston / Middleham junctions + 3 held-out check points",
                "43 building footprints extracted via raster segmentation (15 overlapping OSM buildings suppressed in Future Build-out); affordable & uncoloured plots pending digitisation.",
            ),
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
            "planningRef": "19/00546/MAR (Bedford Borough)",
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
            "id": "v4-morris-parcel42-2017-planning",
            "title": "Morris Homes — Parcel 4.2 approved drawing schedule (187 homes)",
            "developer": "Morris Homes",
            "development": "Parcel 4.2",
            "phase": "Village 4 Parcel 4.2 (187 dwellings)",
            "village": "v4-harrowden-green",
            "villageName": "Harrowden Green (Village 4)",
            "sourceTier": "1_approved_planning",
            "drawingRef": "B026/P/PL01; B026/P/MP/01; M2756.01; M2756.02; CBC/P/P01; 3007-641; B026/P/AH01",
            "revision": "PL01 Rev U; MP/01 Rev B; M2756.01 Rev F; M2756.02 Rev F; CBC/P/P01 Rev B; AH01 Rev D; 3007-641 revision unknown",
            "planningRef": "CB/16/04143/RM (Central Bedfordshire) / 16/02595/MAR (Bedford Borough)",
            "drawingDate": None,
            "format": "Official committee pack PDF (drawing schedule only)",
            "url": "https://centralbeds.moderngov.co.uk/documents/g5756/Public%20reports%20pack%20Tuesday%2031-Jul-2018%2018.30%20WIXAMS%20JOINT%20DEVELOPMENT%20CONTROL%20COMMITTEE.pdf?T=10#page=12",
            "alternateUrls": [
                {"label": "21 September 2017 agenda supplement (earlier drawing revisions)", "url": "https://centralbeds.moderngov.co.uk/documents/b9174/Planning%20Application%20CB1604143RM%20Thursday%2021-Sep-2017%2017.00%20WIXAMS%20JOINT%20DEVELOPMENT%20CONTROL%20C.pdf?T=9#page=17"},
                {"label": "Bedford Borough planning register", "url": "https://edrms.bedford.gov.uk/SearchResults.aspx?appNumber=16%2F02595%2FMAR"},
            ],
            "coverageStatus": "catalogued_not_georeferenced",
            "geometryConfidence": "missing",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "not_digitised",
            "alignment": {
                "method": "Not georeferenced (official drawing references only)",
                "rmseM": None,
                "warning": "The committee record names the approved drawing schedule but does not provide the plan sheets, extent or registration controls. Do not trace geometry from this record.",
            },
            "notes": "The 21 September 2017 agenda supplement lists earlier PL01 Rev J, M2756.01 Rev C and M2756.02 Rev B. The later committee record lists PL01 Rev U, M2756.01 Rev F and M2756.02 Rev F, plus the materials, location, contract and affordable-layout references. The actual drawings remain unavailable.",
        },
        {
            "id": "v4-remaining-parcels-gap",
            "title": "Remaining Village 4 (Harrowden Green) Developer Site Plans",
            "developer": "TBD (multiple parcels)",
            "development": "Harrowden Green",
            "phase": "Southern parcels (outside 23/01008/MAR & 19/00546/MAR)",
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
                "warning": "Parcels 4 (23/01008/MAR Brook Meadows) and 4.5 (19/00546/MAR Brook View) are now acquired & georeferenced; remaining southern Harrowden Green built parcels render from OpenStreetMap only.",
            },
            "notes": "Updated after acquiring Tier-1 approved layouts for Parcels 4 and 4.5.",
        },

        # --- VILLAGE 1: LAKEVIEW (HISTORICAL DEVELOPERS) ---
        {
            "id": "v1-miller-pilgrims-gate-brochure",
            "title": "Miller Homes — Pilgrims Gate Archived Brochure (Plots 1–113)",
            "developer": "Miller Homes",
            "development": "Pilgrims Gate",
            "phase": "Village 1 Lakeview (historic phase, 15 house types)",
            "village": "v1-lakeview",
            "villageName": "Lakeview (Village 1)",
            "sourceTier": "3_brochure_elevation",
            "drawingRef": "plg_brochure.pdf (Miller Homes archive)",
            "revision": "Archived brochure",
            "planningRef": "Bedford Borough historic archive (exact MAR ref pending)",
            "drawingDate": None,
            "format": "PDF (external archive; inspected locally)",
            "url": "https://www.millerhomes.co.uk/-/media/developments/south-east/archive/pilgrims-gate/plg_brochure.pdf",
            "coverageStatus": "catalogued_not_georeferenced",
            "geometryConfidence": "inferred_schematic",
            "planningStatus": "reserved_matters_approved",
            "plotDigitisationStatus": "not_digitised",
            "alignment": {
                "method": "Not georeferenced (brochure site plan explicitly marked 'not to scale')",
                "rmseM": None,
                "warning": "Archived brochure lists plots 1–113 across 15 house types (Burroughs, Marston, Bunyan, Kipling, Tolkien, Byron, Blyton, Auden, Dickens, Fleming, Swift, Golding, Chamberlain, Palmerston, Kingsley) but explicitly states its site plan is not to scale.",
            },
            "notes": "Inspected locally (30 pp). Built homes in Lakeview render from OpenStreetMap (1,407 buildings).",
        },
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
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "masterplan_conceptual",
            "planningStatus": "proposed",
            "plotDigitisationStatus": "conceptual_blocks_only",
            "overlayAsset": {
                "localPath": "./site-plans/town_centre_block_plan_2026.jpg",
                "imageSize": [2048, 1446],
                "licensing": "official_planning_public_record",
            },
            "alignment": overlay_align(
                "town_centre_block_plan_2026", 2048, 1446,
                "2D similarity fit to 3 Town Square blocks (Retail A, Retail B, Community Centre; 1:200 @ A1 Corstorphine & Wright block plan 250039-0501-P-01)",
                "PROPOSED — NOT BUILT. Town Square Proposed Block Plan from CBC CB/26/01666/RM (cross-boundary with Bedford 26/00991/REM). Fit-only alignment; subject to planning determination.",
            ),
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
            "id": "tc-uc-exhibition-v13-2026",
            "title": "Urban&Civic — Wixams Town Centre Plan (Exhibition Boards V13, April 2026)",
            "developer": "Urban&Civic (Proposed)",
            "development": "Town Centre",
            "phase": "April 2026 consultation (Board 3)",
            "village": "town-centre",
            "villageName": "Town Centre (Proposed)",
            "sourceTier": "4_masterplan",
            "drawingRef": "UC_WIXHAMS_EXHIBITION-BOARDS_V13 (Board 3)",
            "revision": "April 2026 consultation",
            "planningRef": "Pre-application consultation leading to 26/00991/REM / CB/26/01666/RM",
            "drawingDate": "2026-04",
            "format": "PDF crop -> JPG (committed)",
            "url": "https://www.wixams.town/2026/07/town-centre-open-spaces-applications-overview/",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "masterplan_conceptual",
            "planningStatus": "proposed",
            "plotDigitisationStatus": "conceptual_blocks_only",
            "overlayAsset": {
                "localPath": "./site-plans/uc_wixams_town_centre_2026_v13.jpg",
                "imageSize": [2048, 1167],
                "licensing": "third_party_repo_reference",
            },
            "alignment": overlay_align(
                "uc_wixams_town_centre_2026_v13", 2048, 1167,
                "2D similarity fit matching Board 3 brown Willow Grove Primary School U-shape vertices onto exact OSM 1435124048 corners (6 fit + 3 held-out corner checks)",
                "PROPOSED — NOT BUILT. Exhibition plan shows Health Centre (~35 spaces), Nursery (~18 spaces), up to 10 Retail Units & Public Square, Community Centre (~37 spaces), Safeguarded Land, and Foodstore (~155 spaces, Dec 2029 target). Offset 17–47 m vs earlier rough 26/00991/REM conceptual blocks (see conflict).",
            ),
            "notes": "Extracted from user-supplied UC_WIXHAMS_EXHIBITION-BOARDS_V13.pdf (Board 3). Locked cleanly to Willow Grove Primary School (fit 0.64 m, check 1.81 m).",
        },
        {
            "id": "town-uc-exhibition-v13-2026",
            "title": "Urban&Civic — Wixams New Settlement Illustrative Masterplan (Exhibition Boards V13, April 2026)",
            "developer": "Urban&Civic / Stantec",
            "development": "Town-Wide Masterplan",
            "phase": "April 2026 exhibition boards (Board 5)",
            "village": "town-wide",
            "villageName": "Town-Wide",
            "sourceTier": "4_masterplan",
            "drawingRef": "UC_WIXHAMS_EXHIBITION-BOARDS_V13 (Board 5)",
            "revision": "April 2026 consultation",
            "planningRef": "Illustrative (non-binding)",
            "drawingDate": "2026-04",
            "format": "PDF crop -> JPG (committed)",
            "url": "https://www.wixams.town/2026/07/town-centre-open-spaces-applications-overview/",
            "coverageStatus": "georeferenced_overlay",
            "geometryConfidence": "masterplan_conceptual",
            "planningStatus": "outline_approved",
            "plotDigitisationStatus": "conceptual_roads_only",
            "overlayAsset": {
                "localPath": "./site-plans/uc_wixams_masterplan_2026_v13.jpg",
                "imageSize": [2048, 1441],
                "licensing": "third_party_repo_reference",
            },
            "alignment": overlay_align(
                "uc_wixams_masterplan_2026_v13", 2048, 1441,
                "2D similarity fit to 7 distributed OSM roundabout centroids (A6 N/Mid, Bedford N, Emp/Bedford, Southern Cross, V4 Meadow, SW) + 3 held-out checks",
                "Illustrative April 2026 masterplan showing OS1–OS8, Town Centre, Wixams Station, Primary School, and parcel status colours (incl. V3.3 'Housing parcel not yet allocated'). Aerial composite RMSE 14.08 m check.",
            ),
            "notes": "Extracted from user-supplied UC_WIXHAMS_EXHIBITION-BOARDS_V13.pdf (Board 5). Updates the 2025 Illustrative Masterplan with explicit OS1–OS8 open space labels.",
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
            "severity": "medium",
            "summary": (
                f"Previously flagged 2-point stitch (27.18 m check error) was re-aligned onto the validated 10-GCP "
                f"transform (fit RMSE {wg_2b_check['rmseM']} m; 8-plot 1B ghost-house check RMSE {wg_2b_check['independentCheckRmseM']} m). "
                "Plot 467 NW anchor still merits final verification against official council drawings."
            ),
            "resolutionStatus": "improved_pending_survey",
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
            "id": "conflict-tc-v13-vs-26-00991",
            "village": "town-centre",
            "planIds": ["tc-uc-exhibition-v13-2026", "tc-urban-civic-26-00991-rem"],
            "severity": "medium",
            "summary": (
                "April 2026 Urban&Civic Exhibition Board 3 Town Centre plan (locked to Willow Grove Primary School at "
                "1.81 m check RMSE) differs by 17–26 m on retail/health/community blocks and ~48 m on the foodstore vs "
                "the earlier fit-only 26/00991/REM conceptual block plan."
            ),
            "resolutionStatus": "open_investigation",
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

    # Attach independent Plan Coverage, Model Coverage, and Unit Counts to every plan
    PLAN_COVERAGE_MAP = {
        "georeferenced_overlay": "saved_georeferenced",
        "georeferenced_partial": "catalogued_url_only",
        "catalogued_not_georeferenced": "catalogued_url_only",
        "missing_plan": "missing_plan",
        "superseded": "superseded",
    }
    MODEL_COVERAGE_OVERRIDES = {
        "v3-tilia-hopkins-greenway-view-2025": ("complete_footprints", 168),
        "v3-tilia-greenway-view-key": ("complete_footprints", 63),
        "v3-hopkins-greenway-view-key": ("complete_footprints", 63),
        "v3-abbey-royal-gardens-svg": ("parcel_outline_only", 203),
        "v3-taylor-wimpey-ph1": ("partial_footprints", 77),
        "v3-taylor-wimpey-ph2": ("complete_footprints", 90),
        "v3-vistry-parcel32-archives-2025": ("partial_footprints", 133),
        "v4-bellway-brook-meadows-2026": ("complete_footprints", 111),
        "v4-bellway-parcel4-2024-planning": ("complete_footprints", 111),
        "v4-bellway-parcel45-2019-planning": ("partial_footprints", 137),
        "v3-abbey-parcel34-2022-planning": ("complete_footprints", 232),
        "v3-taylor-wimpey-parcel35-2022-planning": ("partial_footprints", 180),
        "v2-barratt-r5r6-2020-planning": ("partial_footprints", 268),
        "v2-bdw-r2-2018-planning": ("partial_footprints", 240),
        "v2-bdw-r3r4-2017-planning": ("partial_footprints", 81),
        "v2-bdw-r10-2018-planning": ("partial_footprints", 92),
        "tc-uc-exhibition-v13-2026": ("conceptual_massing", 6),
        "town-uc-exhibition-v13-2026": ("roads_and_parcel_only", None),
        "v2-barratt-r8r9-2021-planning": ("partial_footprints", 142),
        "v2-barratt-r8r9-2025-sales": ("complete_footprints", 142),
        "v2-barratt-31-1b-sales": ("partial_footprints", 61),
        "v2-barratt-31-2b-sales": ("partial_footprints", 138),
        "v2-dwh-willow-grove": ("complete_footprints", 177),
        "v2-dwh-willow-grove-r1a": ("complete_footprints", 177),
        "v2-dwh-barratt-parcel31-ph1": ("complete_footprints", 285),
        "v2-dwh-barratt-parcel31-ph2": ("complete_footprints", 363),
        "v2-dwh-31-1d-sales": ("complete_footprints", 61),
        "v2-dwh-31-1d-brochure-p22": ("complete_footprints", 61),
        "v2-dwh-r7-sales": ("complete_footprints", 76),
        "v2-dwh-31-2d-sales": ("complete_footprints", 116),
        "v2-dwh-overall-nov25": ("none", None),
        "v2-dwh-barratt-willow-grove-2024": ("roads_and_parcel_only", 495),
        "tc-urban-civic-26-00991-rem": ("conceptual_massing", 6),
        "sq-network-rail-2030": ("parcel_outline_only", None),
        "town-wixams-masterplan-2025": ("roads_and_parcel_only", None),
    }
    wg_counts = {}
    for x in wg["plots"]:
        sid = x.get("sitePlanId")
        if sid:
            wg_counts[sid] = wg_counts.get(sid, 0) + 1

    # Normalized content crop bounds [u0, v0, u1, v1] trimming white margins, legends & CAD title blocks
    CROP_UV_MAP = {
        "v2-barratt-31-1b-sales": [0.01, 0.01, 0.99, 0.99],
        "v2-barratt-31-2b-sales": [0.01, 0.02, 0.99, 0.98],
        "v2-barratt-r8r9-2025-sales": [0.02, 0.02, 0.98, 0.98],
        "v2-barratt-r8r9-2021-planning": [0.08, 0.16, 0.88, 0.94],
        "v2-dwh-willow-grove": [0.05, 0.05, 0.83, 0.86],
        "v2-dwh-willow-grove-r1a": [0.06, 0.03, 0.84, 0.87],
        "v2-dwh-barratt-willow-grove-2024": [0.07, 0.05, 0.88, 0.94],
        "v2-dwh-barratt-parcel31-ph1": [0.09, 0.04, 0.89, 0.86],
        "v2-dwh-barratt-parcel31-ph2": [0.01, 0.01, 0.95, 0.87],
        "v2-dwh-31-1d-sales": [0.01, 0.04, 0.99, 0.96],
        "v2-barratt-willow-grove-lakeside-sales": [0.17, 0.19, 0.90, 0.875],
        "v2-barratt-willow-grove-tawny-sales": [0.275, 0.24, 0.91, 0.805],
        "v2-dwh-31-1d-brochure-p22": [0.10, 0.175, 0.895, 0.66],
        "v2-dwh-r7-sales": [0.02, 0.02, 0.88, 0.95],
        "v2-dwh-31-2d-sales": [0.01, 0.05, 0.99, 0.93],
        "tc-urban-civic-26-00991-rem": [0.02, 0.03, 0.96, 0.87],
        "v3-tilia-hopkins-greenway-view-2025": [0.01, 0.02, 0.98, 0.98],
        "v3-tilia-greenway-view-key": [0.01, 0.04, 0.62, 0.99],
        "v3-hopkins-greenway-view-key": [0.01, 0.04, 0.62, 0.99],
        "v3-abbey-royal-gardens-svg": [0.08, 0.01, 0.99, 0.99],
        "v3-vistry-parcel32-archives-2025": [0.16, 0.04, 0.84, 0.84],
        "v4-bellway-brook-meadows-2026": [0.01, 0.04, 0.78, 0.98],
        "v3-taylor-wimpey-ph1": [0.02, 0.02, 0.98, 0.98],
        "v3-taylor-wimpey-ph2": [0.02, 0.02, 0.98, 0.98],
        "v3-abbey-parcel34-2022-planning": [0.05, 0.04, 0.78, 0.95],
        "v3-taylor-wimpey-parcel35-2022-planning": [0.28, 0.02, 0.96, 0.92],
        "v4-bellway-parcel4-2024-planning": [0.03, 0.05, 0.78, 0.90],
        "v4-bellway-parcel45-2019-planning": [0.02, 0.08, 0.85, 0.72],
        "v2-barratt-r5r6-2020-planning": [0.07, 0.14, 0.78, 0.93],
        "v2-bdw-r2-2018-planning": [0.09, 0.11, 0.56, 0.93],
        "v2-bdw-r3r4-2017-planning": [0.34, 0.08, 0.70, 0.93],
        "v2-bdw-r10-2018-planning": [0.10, 0.12, 0.82, 0.92],
        "tc-uc-exhibition-v13-2026": [0.02, 0.05, 0.98, 0.96],
        "town-uc-exhibition-v13-2026": [0.01, 0.01, 0.99, 0.99],
    }

    for p in plans:
        pid = p["id"]
        if pid in CROP_UV_MAP and p.get("overlayAsset"):
            p["overlayAsset"]["cropUV"] = CROP_UV_MAP[pid]
        # Mark saved non-georeferenced historical masterplan sheets cleanly
        if pid == "town-wixams-masterplan-2016":
            p["planCoverage"] = "superseded"
            p["overlayAsset"] = {"localPath": "./site-plans/wixams_masterplan_2016.jpg", "imageSize": [2048, 1446], "licensing": "third_party_repo_reference"}
        elif pid == "town-s106-sports-2025":
            p["planCoverage"] = "saved_not_georeferenced"
            p["overlayAsset"] = {"localPath": "./site-plans/wixams_s106_sports_2025.jpg", "imageSize": [1447, 2048], "licensing": "third_party_repo_reference"}
        elif p.get("coverageStatus") == "catalogued_not_georeferenced" and p.get("overlayAsset", {}).get("localPath"):
            p["planCoverage"] = "saved_not_georeferenced"
        else:
            p["planCoverage"] = PLAN_COVERAGE_MAP.get(p["coverageStatus"], "catalogued_url_only")

        if pid in MODEL_COVERAGE_OVERRIDES:
            mc, planned_u = MODEL_COVERAGE_OVERRIDES[pid]
        else:
            mc, planned_u = ("none", None)
        p["modelCoverage"] = mc

        cinfo = counts_by_plan.get(pid)
        if cinfo:
            p["unitCounts"] = {
                "plannedUnits": planned_u,
                "digitisedUnits": cinfo["units"],
                "digitisedBuildings": cinfo["buildings"],
                "supersededOsmBuildings": sup_by_plan.get(pid, 0),
            }
        elif pid in wg_counts:
            p["unitCounts"] = {
                "plannedUnits": planned_u,
                "digitisedUnits": wg_counts[pid],
                "digitisedBuildings": wg_counts[pid],
                "supersededOsmBuildings": sup_by_plan.get(pid, 0),
            }
        else:
            p["unitCounts"] = None

    summary = {
        "totalPlans": len(plans),
        "georeferencedOverlays": sum(1 for p in plans if p["coverageStatus"] == "georeferenced_overlay"),
        "georeferencedPartial": sum(1 for p in plans if p["coverageStatus"] == "georeferenced_partial"),
        "cataloguedNotGeoreferenced": sum(1 for p in plans if p["coverageStatus"] == "catalogued_not_georeferenced"),
        "missingPlans": sum(1 for p in plans if p["coverageStatus"] == "missing_plan"),
        "supersededPlans": sum(1 for p in plans if p["coverageStatus"] == "superseded"),
        "recordedConflicts": len(conflicts),
        "planCoverage": {
            "savedGeoreferenced": sum(1 for p in plans if p["planCoverage"] == "saved_georeferenced"),
            "savedNotGeoreferenced": sum(1 for p in plans if p["planCoverage"] == "saved_not_georeferenced"),
            "cataloguedUrlOnly": sum(1 for p in plans if p["planCoverage"] == "catalogued_url_only"),
            "missingPlan": sum(1 for p in plans if p["planCoverage"] == "missing_plan"),
            "superseded": sum(1 for p in plans if p["planCoverage"] == "superseded"),
        },
        "modelCoverage": {
            "completeFootprints": sum(1 for p in plans if p["modelCoverage"] == "complete_footprints"),
            "partialFootprints": sum(1 for p in plans if p["modelCoverage"] == "partial_footprints"),
            "roadsAndParcelOnly": sum(1 for p in plans if p["modelCoverage"] == "roads_and_parcel_only"),
            "parcelOutlineOnly": sum(1 for p in plans if p["modelCoverage"] == "parcel_outline_only"),
            "conceptualMassing": sum(1 for p in plans if p["modelCoverage"] == "conceptual_massing"),
            "none": sum(1 for p in plans if p["modelCoverage"] == "none"),
        },
        "totalSupersededOsmBuildings": sum(sup_by_plan.values()),
    }

    for p in plans:
        al = p.get("alignment")
        if not isinstance(al, dict):
            continue
        if p.get("coverageStatus") in ("georeferenced_overlay", "georeferenced_partial"):
            chk = al.get("independentCheckRmseM")
            if chk is None:
                al["uncertaintyNote"] = "Fit-only alignment (no independent checkpoints) — treat positions as approximate."
            elif chk > 8:
                al["uncertaintyNote"] = f"Independent check RMSE {chk} m — positions approximate, not survey accurate."
            else:
                al["uncertaintyNote"] = None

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
        f"- **Georeferenced raster overlays:** {s['georeferencedOverlays']} (committed under `public/site-plans/`)",
        f"- **Plan Coverage:** saved+georef={s['planCoverage']['savedGeoreferenced']}, saved_only={s['planCoverage']['savedNotGeoreferenced']}, url_only={s['planCoverage']['cataloguedUrlOnly']}, missing={s['planCoverage']['missingPlan']}, superseded={s['planCoverage']['superseded']}",
        f"- **Model Coverage:** complete={s['modelCoverage']['completeFootprints']}, partial={s['modelCoverage']['partialFootprints']}, roads/parcel={s['modelCoverage']['roadsAndParcelOnly']}, outline={s['modelCoverage']['parcelOutlineOnly']}, conceptual={s['modelCoverage']['conceptualMassing']}, none={s['modelCoverage']['none']}",
        f"- **Superseded OSM buildings (hidden in Future Build-out, preserved for Present Day):** {s['totalSupersededOsmBuildings']}",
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
                al_str += f" (indep. check {al['independentCheckRmseM']} m"
                if al.get("checkMedianM") is not None:
                    al_str += f", median {al['checkMedianM']} m"
                al_str += ")"
        else:
            al_str = "Not fitted"
        if al.get("uncertaintyNote"):
            al_str += f" — *{al['uncertaintyNote']}*"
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
