# Sources, Alignment Methodology & Data Gaps

Snapshot date: **22 December 2026**

## Core Principle

Planning permission, physical construction, and marketing sales availability are **independent data layers**. Sales listings are never treated as evidence of physical construction completion, and unknown statuses are displayed explicitly as `unknown`.

---

## Primary Data Sources Used in the 3D Scene

### 1. OpenStreetMap (Base Geography & Building Footprints)
- **Attribution:** © OpenStreetMap contributors, licensed under the [Open Database License (ODbL)](https://www.openstreetmap.org/copyright/en).
- **Extract:** Two adjacent API v0.6 tiles covering `52.075–52.099°N, 0.490–0.454°W`, retrieved `2026-12-22`.
- **Contents:** 4,406 buildings (115 upgraded 1:1 into interactive Willow Grove plots), 1,317 retained road/path segments (rough construction way `1388880379` superseded by Barratt Parcel 3.1 site-plan carriageways), 14 water bodies, Midland Main Line railway corridor, and 103 green/woodland/pitch polygons.
- **Caveats:** Newer estate phases (especially Parcel 3.1 south of Hazel Road) are incomplete or tagged `building=construction`. Building heights are inferred from `height` / `building:levels` where present, or architectural defaults otherwise.

### 2. Wixams Residents Interactive Map (Village & Proposed Zone Boundaries)
- **Source:** [wixams.town Interactive Map](https://www.wixams.town/maps-plans/interactive-map/) (Google My Maps KML export retrieved `2026-12-22`).
- **Contents:** 35 polygons covering Villages 1–4 (Lakeview, Willow Grove, Cromwell Place, Harrowden Green), Town Centre, Station Quarter, Employment Zone, 4 schools, greenways/open spaces, wider/proposed residential schemes (Wixam Park, MA3, Mill View, Land South of Wixams), and the Bedford Borough / Central Bedfordshire local authority split.
- **Caveats:** Community-curated context polygons — **not legally binding red-line planning boundaries**.

### 3. Barratt Homes Willow Grove Public Snapshot (Plot Metadata)
- **Source:** [Barratt Homes Willow Grove](https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/) and public listing API (`api/search/dev001355/isp`), snapshot `2026-12-22`.
- **Contents:** 341 unique plot records across parcels `R8/R9` (142), `3.1 1B` (61), and `3.1 2B` (138).
- **Privacy:** Only public developer listing fields (plot number, house type, bedroom count, public marketing status, listing URL) are included. No private reservation, buyer, or conveyance records are stored or published.
- **R8/R9 Planning Reference:** Drawing `WIXRP-MCB-ZZ-ZZ-DR-A-0233` (2021 revised planning layout, see `wixams_source_manifest_2026-12-22.json`).

### 4. Developer Site-Plan & 2025 Illustrative Masterplan Roads
- **Sources:** Barratt Homes Willow Grove Parcel 3.1 (`1B` & `2B`) site plans and the [Wixams 2025 Illustrative Masterplan](https://www.wixams.town/wp-content/uploads/2026/06/Wixams-2025-Illustrative-Masterplan.jpeg) (Stantec / Urban&Civic), digitized in [`scripts/masterplan_roads.json`](../scripts/masterplan_roads.json) (`2026-12-22`).
- **Contents:** 26 `developer_site_plan` road/path polylines (Hazel Road, Larch Drive, Alder Street, Parcel 3.1 2B streets, courts, and footpaths) + 1 Parcel 3.1 Play Area & Public Open Space polygon, and 25 `masterplan_2025` road polylines covering Village 3 (Cromwell Place), Town Centre (proposed), Station Quarter (planned 2030), Village 4 (Brook Meadows), and Village 2 eastern/southern edges.
- **Pixel-to-scene alignment (2D similarity):**
  - `barratt_31_1b`: 6 OSM building footprints + Rowan Road SW bend — **RMSE 2.78 m** (`scale=0.14972 m/px`, `rot=-6.99°`).
  - `barratt_31_2b`: 10 Barratt Parcel 3.1 (2B) plot GCPs — **RMSE 4.77 m** (`scale=0.12072 m/px`, `rot=-10.66°`), with Alder Street tied cleanly to Parcel 3.1 (1B) at `(-119.9, 347.6)`.
  - `masterplan_2025`: 5 exact OSM roundabout centroids (`A6 N`, `A6/Southern Cross`, `Lakeview S`, `Primrose/Green`, `Emp/Bedford`) — **RMSE 14.75 m** (`scale=1.64724 m/px`, `rot=0.99°`).
- **Supersession & separation:** Rough OSM `highway=construction` way `1388880379` is suppressed in favour of the exact Barratt Parcel 3.1 carriageways. `masterplan_2025` unallocated-parcel roads are clipped outside Parcel 3.1 so developer plans always take precedence there. Unbuilt Town Centre, Station Quarter, and unallocated-parcel roads are tagged `status: "planned"` (`planned_primary` / `planned_residential`) and rendered distinctly with dashed centrelines.

### 5. Curated 71-Source Research Inventory
See [`wixams_source_manifest_2026-12-22.json`](../wixams_source_manifest_2026-12-22.json) and [`README_Wixams_Sources.md`](../README_Wixams_Sources.md) for the complete 71-source bibliography across all Wixams villages, Town Centre (`26/00991/REM`), Station Quarter (Network Rail Dec 2026 update, planned 2030 opening), and wider proposals.

---

## Coordinate System & Ground-Control Alignment

All 3D scene geometry uses a right-handed local metre coordinate system centred on Wixams Town Park:

- **Origin `(0, 0, 0)`:** `52.08530°N, 0.47180°W`
- **Axes:** `+X` = East, `+Y` = Up (metres), `-Z` = North, `+Z` = South
- **Scale constants:** `111,268.0 m / deg lat`, `68,400.82 m / deg lon` (`111,319.5 × cos(52.08530°)`)

Barratt's interactive web site-plan viewer places pins in an arbitrary image-overlay coordinate space rather than true WGS84. [`scripts/build_data.py`](../scripts/build_data.py) aligns each parcel using a **2D similarity transform** (`s · R(θ) · p + t`):

| Parcel | Alignment Method | Scale | Rotation | RMSE | Notes |
|---|---|---|---|---|---|
| `R8/R9` | Coarse search + ICP refinement against real OSM buildings | `0.2048` | `69.11°` | **1.60 m** | 109 matched OSM building GCPs |
| `3.1 1B` | Least-squares fit to 5 OSM `building=construction` footprints (Plots 289, 293, 297, 299, 300) | `0.2801` | `-9.70°` | **3.17 m** | Places Plot 476 at `52.082172°N, 0.473786°W` west of Alder Street |
| `3.1 2B` | Stitched boundary continuity with `3.1 1B` along Hazel Road / Alder Street | `0.2788` | `-10.58°` | — | 476↔477 gap `16.4 m`; 5-point loop check RMSE `27.2 m` |

Where a transformed plot lands within 7.0 m of an unmatched OSM building polygon (115 plots), the real OSM polygon footprint is adopted and tagged `osm_footprint_matched`. Remaining 226 plots are tagged `site_plan_gcp_aligned` with house-type-proportioned footprints oriented to the nearest road (Plot 476 Norbury uses exact `4.06 × 9.00 m` dimensions at `107°` ESE bearing to match the Norbury 3D model).

---

## Known Data Gaps

1. **David Wilson Homes Willow Grove** listings could not be retrieved automatically on `2026-12-22`; only Barratt Homes plots are currently interactive at plot scale.
2. **Parcel 3.1 construction status** is unverified outside the 7 footprints tagged `building=construction` in OpenStreetMap. Plot 476 is therefore explicitly displayed as `Construction: Unknown / Unverified` while `Sales: Reserved`.
3. **Town Centre (`26/00991/REM`), Station Quarter (2030), Wixam Park / MA3, Mill View, and Land South of Wixams** are rendered strictly as proposed/unbuilt dashed zones.
4. **Village 1 (Lakeview), Village 3 (Cromwell Place), and Village 4 (Harrowden Green)** display real OpenStreetMap building massing and road geometry; plot-level interactivity is scoped for Phase 3.
5. **Licensing reminder:** Copyrighted PDFs, marketing brochures, and CGI renders from third-party developers are linked directly rather than redistributed inside this repository.
