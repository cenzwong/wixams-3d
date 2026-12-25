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

## Known Data Gaps & Recent Additions (25 Dec 2026)

1. **Urban&Civic Exhibition Boards V13 (April 2026)** (`UC_WIXHAMS_EXHIBITION-BOARDS_V13.pdf`): Board 5 *Illustrative Masterplan* (`town-uc-exhibition-v13-2026`, check RMSE `14.08 m`) and Board 3 *Town Centre Plan* (`tc-uc-exhibition-v13-2026`, locked to Willow Grove Primary School at `1.81 m` check RMSE) are committed & georeferenced; OS5 & OS8 landscaping vignettes are saved non-georeferenced. A `17–48 m` offset between Board 3 Town Centre and the earlier rough fit-only `26/00991/REM` conceptual blocks is logged in conflicts.
2. **Bedford Borough Council EDRMS Tier-1 Approved Layouts (P1–P8):** Acquired locally under gitignored `data-src/work/edrms/` (with SHA-256 provenance manifest `data-src/work/edrms/manifest.json`) and rendered as committed ≤2048 px overlays, all locked at **0.39–1.19 m independent check RMSE**:
   - **P1** Abbey Parcel 3.4 (`21/02615/MAR` V002B, 232 homes — check `0.78 m`)
   - **P2** Taylor Wimpey Parcel 3.5 (`21/01440/MAR` V67B, 180 homes + `26/00966/NMA` plots 10–15 — check `0.76 m`)
   - **P3** Bellway Parcel 4 Brook Meadows (`23/01008/MAR` V02B, 111 homes — check `0.39 m`; **11 uncovered approved buildings / ~21 est. units digitised cleanly with zero overlaps**)
   - **P4** Bellway Parcel 4.5 Brook View (`19/00546/MAR` V02B, 137 homes — check `0.98 m`, 146 built OSM buildings inside crop)
   - **P5** Barratt Willow Grove R5, R6 & former school land (`19/02071/MAR` V02A, 268 homes — check `0.41 m`, 357 built OSM buildings inside crop)
   - **P6** BDW Willow Grove R2 (`17/02486/MAR` V02C, 239/240 homes — check `0.74 m`, 277 built OSM buildings inside crop)
   - **P7** BDW Willow Grove R3 & R4 (`17/00854/MAR` V002B, 81 homes — check `1.19 m`, 213 built OSM buildings inside crop)
   - **P8** BDW Willow Grove R10 (`18/00101/MAR` V47B, 92 homes — check `0.72 m`, 270 built OSM buildings inside crop)
3. **Parcel V3.3 label verified (`23/00201/MAR`):** Downloaded `V01` & `V03A` (`WIX4FE-WWA-ZZ-XX-DR-L-00102 P18`) confirming the standalone U-shaped 4FE primary school sits strictly **north** of the Town Centre (`willow-grove-primary-school`, OSM `1435124048`). Both the 2025 Masterplan and April 2026 V13 Masterplan confirm `parcel-unallocated-v33` south of the Town Centre is **Housing parcel not yet allocated** (zero synthetic houses).
4. **Village 1 (Lakeview) historical developer site plans** (Bloor, Careys, Lagan, Leech, Taylor Wimpey *Heritage Park*) remain missing; Miller Homes *Pilgrims Gate* archived brochure (`plg_brochure.pdf`, plots 1–113 across 15 house types, explicitly marked "not to scale") is catalogued non-georeferenced. Existing 1,407 Lakeview buildings render from OpenStreetMap only.
5. **Remaining southern Village 4 (Harrowden Green) parcels** outside `23/01008/MAR` and `19/00546/MAR` render from OpenStreetMap only.
6. **David Wilson Homes Willow Grove** (`dev001897`): live retail ISP listings (`429` records, snapshot `2026-12-25`) and interactive site plans (**Interactive site plan 3.1**, **R7**, and **3.1 2D**, georeferenced at `0.28–1.30 m` check RMSE) are captured and committed alongside the **Nov 2025 Overall plan** (saved as non-georeferenced reference). Authoritative Tier-1 council approved CAD layouts remain bundled & georeferenced: **Central Bedfordshire Council** `CB/22/00880/RM` Parcel 3.1 Phase 1 (`V41005-102Q`, fit `0.80 m` / check `1.01 m`) and `CB/26/02062/VOC` / `CB/23/00408/RM` Parcel 3.1 Phase 2 Oct 2026 (`V41009-102-O`, fit `1.24 m` / check `2.03 m`), plus **Bedford Borough** `20/02603/MAR` R6–R7 (`0232`) & R1a (`0231`) including built/under-construction OSM footprints, and `23/01616/M73` S73 overall. Note: DWH's website Plot 180 map pin (`H8833180`) is misplaced ~153 m east and is overridden visually onto its true roof.
7. **Barratt Parcel 3.1 (2B)** is aligned onto 6 shared 1B ghost-house & junction GCPs (`fit RMSE 0.35 m`, `check RMSE 0.24 m`) alongside the official Oct 2026 `CB/26/02062/VOC` Rev O CAD overlay (`V41009-102-O`).
8. **Parcel 3.1 construction status** is unverified outside the 7 footprints tagged `building=construction` in OpenStreetMap. Plot 476 is explicitly displayed as `Construction: Unknown / Unverified` while `Sales: Reserved`.
9. **Town Centre (`26/00991/REM`), Station Quarter (2030), Wixam Park / MA3, Mill View, Land South of Wixams, and Medbury Village** are proposed / unbuilt.
10. **Licensing reminder:** Full council PDFs are kept strictly in gitignored `data-src/work/edrms/`. Copyrighted marketing brochures and CGI renders from third-party developers are linked directly (or loaded locally) rather than redistributed in full.
