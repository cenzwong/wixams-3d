# Sources, Alignment Methodology & Data Gaps

Snapshot date: **22 December 2026**

## Core Principle

**Developer Site Plans First. OpenStreetMap as Supporting Geography.**

Source hierarchy:
1. **Current approved detailed planning drawings** (authoritative for consented layouts).
2. **Latest developer site plans** (preferred for plot arrangements, house types, gardens & parking, subject to planning verification).
3. **Developer brochures & architectural elevations** (roof shapes, materials, storeys & dimensions).
4. **Wixams masterplans** (contextual layout where detailed drawings are absent).
5. **Ordnance Survey / OpenStreetMap** (geographic alignment, existing physical features & validation).

Planning permission, physical construction, and marketing sales availability are **independent data layers**. Sales listings are never treated as evidence of physical construction completion, and synthetic house rows (`row_plots`) are not used to hide missing site-plan digitisation.

For the full per-developer, per-phase inventory and recorded planning-vs-marketing conflicts, see **[`docs/site-plan-inventory.md`](./site-plan-inventory.md)** (`public/data/site-plan-inventory.json`).

---

## Primary Data Sources Used in the 3D Scene

### 1. OpenStreetMap (Supporting Base Geography & Existing Buildings)
- **Attribution:** © OpenStreetMap contributors, licensed under the [Open Database License (ODbL)](https://www.openstreetmap.org/copyright/en).
- **Extract:** Two adjacent API v0.6 tiles covering `52.075–52.099°N, 0.490–0.454°W`, retrieved `2026-12-22`.
- **Contents:** 4,406 buildings (115 upgraded 1:1 into interactive Willow Grove plots; 4,291 remaining in `town-context.json`), 1,348 road/path segments (including 27 verified GCP-aligned developer/masterplan segments), 14 water bodies, Midland Main Line railway corridor, and 105 green/woodland/pitch polygons.
- **Caveats:** Newer estate phases (especially Parcel 3.1 south of Hazel Road) are incomplete or tagged `building=construction`. Building heights are inferred from `height` / `building:levels` where present, or architectural defaults otherwise.

### 2. Wixams Residents Interactive Map (Village & Proposed Zone Boundaries)
- **Source:** [wixams.town Interactive Map](https://www.wixams.town/maps-plans/interactive-map/) (Google My Maps KML export retrieved `2026-12-22`).
- **Contents:** 35 polygons covering Villages 1–4 (Lakeview, Willow Grove, Cromwell Place, Harrowden Green), Town Centre, Station Quarter, Employment Zone, 4 schools, greenways/open spaces, wider/proposed residential schemes (Wixam Park, MA3, Mill View, Land South of Wixams), and the Bedford Borough / Central Bedfordshire local authority split.
- **Caveats:** Community-curated context polygons — **not legally binding red-line planning boundaries**.

### 3. Barratt Homes Willow Grove Public Snapshot (Plot Metadata)
- **Source:** [Barratt Homes Willow Grove](https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/) and public listing API (`api/search/dev001355/isp`), snapshot `2026-12-22`.
- **Contents:** 341 unique plot records across parcels `R8/R9` (142), `3.1 1B` (61), and `3.1 2B` (138).
- **Privacy:** Only public developer listing fields (plot number, house type, bedroom count, public marketing status, listing URL) are included. No private reservation, buyer, or conveyance records are stored or published.
- **R8/R9 Planning Reference:** Drawing `WIXRP-MCB-ZZ-ZZ-DR-A-0233` (Rev D5-P4, `2021-08-09`; cross-check against 2025 Barratt sales plan recorded as open conflict).

### 4. Developer Parcels & Proposed Town Centre (`scripts/extract_developer_plans.py`)
Per the steering principle *"Do not hide missing information by generating plausible-looking buildings"*, previously drafted synthetic `row_plots` and `OSM-*` wrapper plots have been **removed**. [`public/data/developer-plans.json`](../public/data/developer-plans.json) now stores only:
- **6 honest developer parcel boundary outlines** (tagged with `plotDigitisationStatus: "pending_digitisation"` or `"missing_plan"` and `geometryConfidence`).
- **6 GCP-transformed roads:** Bellway Brook Meadows (`Kendal Drive`, `Beeston Way`, `Middleham Road` — 5-point similarity fit, `RMSE 9.14 m`, no manual nudge) and Proposed Town Centre (`26/00991/REM`, `RMSE 10.34 m`).
- **6 explicitly labelled Proposed Town Centre conceptual blocks** (`GP Surgery`, `Day Nursery`, `Retail Units A & B`, `Community Centre & Library`, `Food Store / Supermarket`), tagged `planningStatus: "proposed"`, `constructionStatus: "planned"`, `geometryConfidence: "masterplan_conceptual"`.

### 5. Curated 71-Source Research Inventory
See [`wixams_source_manifest_2026-12-22.json`](./wixams_source_manifest_2026-12-22.json) and [`README_Wixams_Sources.md`](./README_Wixams_Sources.md) for the complete 71-source bibliography across all Wixams villages, Town Centre (`26/00991/REM`), Station Quarter (Network Rail Dec 2026 update, planned 2030 opening), and wider proposals.

---

## Coordinate System, 5-Tier Confidence & Ground-Control Alignment

All 3D scene geometry uses a right-handed local metre coordinate system centred on Wixams Town Park:

- **Origin `(0, 0, 0)`:** `52.08530°N, 0.47180°W`
- **Axes:** `+X` = East, `+Y` = Up (metres), `-Z` = North, `+Z` = South
- **Scale constants:** `111,268.0 m / deg lat`, `68,400.82 m / deg lon` (`111,319.5 × cos(52.08530°)`)

Every feature is classified using the 5-tier **Geometry Confidence** taxonomy:
- `verified_approved` — Verified/OSM-matched geometry corroborated by approved planning layout (`WIXRP-MCB-ZZ-ZZ-DR-A-0233` R8/R9).
- `developer_illustrative` — Developer site-plan GCP-aligned geometry (or OSM-matched plots pending planning revision check).
- `masterplan_conceptual` — Conceptual massing/roads from masterplans or pending applications (`26/00991/REM`, Station Quarter).
- `inferred_schematic` — Schematic parcel outlines / non-digitised references.
- `missing` — Missing developer site-plan coverage (explicitly flagged).

### Barratt Willow Grove Plot-Pin Alignment

| Parcel | Alignment Method | Scale | Rotation | Error / Check | Notes |
|---|---|---|---|---|---|
| `R8/R9` | Coarse search + ICP refinement against real OSM buildings | `0.2048` | `69.11°` | **1.60 m RMSE** | 109 matched OSM building GCPs |
| `3.1 1B` | Least-squares fit to 5 OSM `building=construction` footprints (Plots 289, 293, 297, 299, 300) | `0.2801` | `-9.70°` | **3.17 m RMSE** | Places Plot 476 at `52.082172°N, 0.473786°W` west of Alder Street |
| `3.1 2B` | 10-GCP 2D similarity fit anchored to Hazel Rd / Alder St continuity with `3.1 1B` | `0.148543` | `-10.66°` | **4.77 m fit RMSE · 16.78 m check RMSE** (median `12.57 m`) | 8-point 1B ghost-house check includes Plot 467 outlier (`35.82 m`). Old zero-DoF 2-point stitch (`27.18 m` check) is superseded; no cross-seam auto-snapping until independent control points validate it. |

### Georeferenced Raster Overlays (Bundled in `public/site-plans/`)
12 georeferenced site-plan overlays are bundled in `public/site-plans/` and served directly on GitHub Pages (full catalogue, transforms, check residuals, and conflicts in `public/data/site-plan-inventory.json` and [`docs/site-plan-inventory.md`](site-plan-inventory.md)). Key examples:
- `barratt_31_1b.jpg` (`2520×1584` source, `RMSE 2.78 m`, 7 GCPs; fit-only)
- `barratt_31_2b.jpg` (`2520×1764` source, `RMSE 4.77 m`, 10 GCPs; 8-point check `16.78 m`, median `12.57 m`; uncertainty warning surfaced in UI)
- `wixams_masterplan_2025.jpg` (`2048×1446` source, `RMSE 14.75 m`, 5 roundabouts; illustrative only)

The **Source Site Plans** view defaults to 2D North-up with a single active plan and also lets users drop in any downloaded official drawing via **“Load local image…”**.

---

## Known Data Gaps

1. **Village 1 (Lakeview) historical developer site plans** (Bloor, Careys, Lagan, Leech, Miller *Pilgrims Gate*, Taylor Wimpey *Heritage Park*) are missing; existing buildings render from OpenStreetMap only.
2. **David Wilson Homes Willow Grove** (`dev001897`): live retail ISP listings (`429` records, snapshot `2026-12-25`) and interactive site plans (**Interactive site plan 3.1**, **R7**, and **3.1 2D**, georeferenced at `0.28–1.30 m` check RMSE) are captured and committed alongside the **Nov 2025 Overall plan** (saved as non-georeferenced reference). Authoritative Tier-1 council approved CAD layouts remain bundled & georeferenced: **Central Bedfordshire Council** `CB/22/00880/RM` Parcel 3.1 Phase 1 (`V41005-102Q`, fit `0.80 m` / check `1.01 m`) and `CB/26/02062/VOC` / `CB/23/00408/RM` Parcel 3.1 Phase 2 Oct 2026 (`V41009-102-O`, fit `1.24 m` / check `2.03 m`), plus **Bedford Borough** `20/02603/MAR` R6–R7 (`0232`) & R1a (`0231`) including built/under-construction OSM footprints, and `23/01616/M73` S73 overall. Note: DWH's website Plot 180 map pin (`H8833180`) is misplaced ~153 m east and is overridden visually onto its true roof.
3. **Village 3 & Village 4 plot-level footprints**: Greenway View (Tilia & Hopkins, 168 units), Abbey Royal Gardens SVG `06253-03` (151 buildings), Taylor Wimpey Cromwell Place Ph 1 & 2 (114), Vistry Parcel 3.2 `BorBPC65/4/20` (38 cleaned blocks, approximate alignment), and Bellway Brook Meadows (planned + verified built OSM footprints) are georeferenced and digitised; remaining V3/V4 parcels and individual roof elevations remain partial or pending.
4. **Barratt R8/R9 raster overlay** (`barratt_r8_r9.jpg`) is now georeferenced with 6 GCPs and 3 independent check points (`fit RMSE 5.92 m`, `check RMSE 5.14 m`); `Config 0` lat/lon bounds remain distorted and intentionally unused.
5. **Barratt Parcel 3.1 (2B)** is aligned onto 6 shared 1B ghost-house & junction GCPs (`fit RMSE 0.35 m`, `check RMSE 0.24 m`) alongside the official Oct 2026 `CB/26/02062/VOC` Rev O CAD overlay (`V41009-102-O`).
6. **Parcel 3.1 construction status** is unverified outside the 7 footprints tagged `building=construction` in OpenStreetMap. Plot 476 is explicitly displayed as `Construction: Unknown / Unverified` while `Sales: Reserved`.
7. **Town Centre (`26/00991/REM`), Station Quarter (2030), Wixam Park / MA3, Mill View, Land South of Wixams, and Medbury Village** are proposed / unbuilt.
8. **Licensing reminder:** Copyrighted PDFs, marketing brochures, and CGI renders from third-party developers are linked directly (or loaded locally) rather than redistributed inside this repository.
