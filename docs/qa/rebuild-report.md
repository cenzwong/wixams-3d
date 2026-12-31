# Wixams 3D — Spatial Alignment Rebuild Report (`rebuild/spatial-alignment-v2`)

**Baseline commit:** `2115991a4706b61796196e047a2b221d5ea24bba` (`main`)
**Branch:** `rebuild/spatial-alignment-v2`
**Build & Tests:** `npm run build` OK (`61 ms`), `npm test` **24/24 passed**, `npm run data:check` PASSED, double-run SHA-256 determinism verified.

## 1. Before vs After Metrics

| Metric | Baseline (`2115991`) | Un-nudged Pre-Rebuild | After Rebuild (`v2`) | Change vs Baseline |
| --- | ---: | ---: | ---: | ---: |
| `audit.mjs` vertex screening hits | 228 | 193 | **106** | **−53.5%** |
| — from `developer_site_plan` roads | 170 | 152 | **75** | **−55.9%** |
| — from `osm` roads | 58 | 41 | **31** | **−46.6%** |
| `qa_geometry_audit.py` carriageway hits (verts + edges) | — | — | **121** (dev: 81, osm: 40) | — |
| Kerb-only overlaps (outside asphalt) | — | — | **28** | — |
| David Wilson Homes (DWH) building blocks | 43 | 43 | **84** (66 R6–R7 + 18 R1a) | **+41 blocks (+95.3%)** |
| DWH blocks shifted `> 0.10 m` by pipeline | 30 / 43 | 0 / 43 | **0 / 84** | **Fixed (0 nudges)** |
| Max DWH pipeline displacement (`raw -> output`) | 10.8117 m | 0.0000 m | **0.0000 m** | **−10.81 m** |
| Zero-nudge check (`data-src/digitised/*.json`) | N/A | N/A | **0 / 576 > 2 cm (max 0.0000 m)** | Enforced by test |
| Genuine building-vs-building overlaps | — | — | **74** (+ 23 shared-wall contacts) | Honest un-nudged source |
| Cross-plan duplicate footprints dropped (`>35%` area) | — | — | **1** | Logged |
| OSM roads corridor-clipped (preserving approaches) | whole-road delete | whole-road delete | **71** (33 removed, 38 split/trimmed) | **0** active OSM overlaps ≥25% |
| Overlapping dev-vs-dev roads (≥25% within 5 m) | — | — | **0** (fixed `bm-middleham-road` stem) | Clean T-junction |
| Plot 476 reaches wider Wixams road network | — | — | **`true`** | Verified |
| Greenway View residential units invariant | 168 | 168 | **168** | Preserved |
| Developer parcels | 10 | 10 | **11** (added `parcel-dwh-r1a`) | DWH R1a added |

> **Root cause eliminated:** The 36-pass push/shrink solver and road-clearance nudging loop in `scripts/apply_unified_layout.py` were removed entirely. Coordinates emitted from `data-src/digitised/*.json` pass through untouched (`0.0000 m` delta), and collisions are fixed in source space / transform alignment rather than pushing houses apart or shrinking footprints to 96%.

## 2. Willow Grove Pilot Breakdown (Barratt + David Wilson + Plot 476)

| Parcel | Carriageway Hits (`qa_geometry_audit.py`) | Status |
| --- | ---: | --- |
| `3-1-1b` (Barratt Parcel 3.1 1B) | **0** | Re-fitted with true-north OSM pairing; `wg31b-*` roads re-traced |
| `3-1-2b` (Barratt Parcel 3.1 2B, incl. Plot 476) | **0** | Re-fitted via 6 fit + 3 held-out shared 1B ghost houses; Alder St seam locked |
| `dwh-willow-grove` (DWH R6–R7, `0232`) | **0** | 66 clean un-eroded blocks, east side of N10 included, zero duplicated OSM roads |
| `dwh-r1a` (DWH R1a, `0231`) | **0** | 18 clean unbuilt blocks (`isProposed: false`), promoted to `georeferenced_overlay` |
| `r8-r9` (Barratt R8–R9) | **8** | All 8 are unmatched Barratt ISP frontage pins falling on Magnolia Way / OSM service roads (left honestly un-nudged) |

## 3. Per-Sheet Alignment QA Grades

Target: check RMSE ≤ 2.0 m, max check ≤ 4.0 m, ≥ 3 independent checks.

| Plan ID | Fit RMSE (m) | Check RMSE (m) | Max Check (m) | Checks | Grade |
| --- | ---: | ---: | ---: | ---: | --- |
| **`v2-dwh-willow-grove-r1a` (0231)** | **0.20** | **0.29** | **0.47** | **4** | `detailed_ok` |
| **`v2-barratt-31-2b-sales`** | **0.35** | **0.24** | **0.31** | **2** | `approximate_moderate` *(sub-metre; <3 checks in metadata)* |
| **`v2-barratt-r8r9-2021-planning` (0233)** | **0.27** | **0.50** | **0.96** | **4** | `detailed_ok` |
| **`v2-dwh-willow-grove` (0232)** | **0.34** | **0.66** | **0.95** | **4** | `detailed_ok` |
| **`v2-barratt-31-1b-sales`** | **0.67** | **0.99** | **1.48** | **4** | `detailed_ok` |
| `v4-bellway-brook-meadows-2026` | 0.84 | 1.17 | 1.57 | 3 | `detailed_ok` |
| `v3-taylor-wimpey-ph2` | 0.32 | 0.60 | 0.81 | 2 | `approximate_moderate` |
| `v3-tilia-hopkins-greenway-view-2025` | 2.94 | 2.16 | 3.49 | 3 | `approximate_moderate` |
| `v3-taylor-wimpey-ph1` | 6.42 | 4.11 | 4.95 | 2 | `approximate_moderate` |
| `v2-barratt-r8r9-2025-sales` | 5.92 | 5.14 | 6.38 | 3 | `approximate` |
| `v3-vistry-parcel32-archives-2025` | 4.17 | 5.76 | 5.89 | 2 | `approximate` |
| `v3-abbey-royal-gardens-svg` | 5.42 | 6.58 | 8.53 | 3 | `approximate` |
| `tc-urban-civic-26-00991-rem` | 10.34 | — | — | 0 | `approximate` |
| `v2-dwh-barratt-willow-grove-2024` (S73) | 7.50 | 11.45 | 11.45 | 1 | `approximate` |
| `town-wixams-masterplan-2025` | 14.75 | — | — | 0 | `approximate` |

All 5 newly locked Willow Grove pilot sheets (`0231`, `0232`, `0233`, `3.1 1B`, `3.1 2B`) achieve **0.24–0.99 m** independent check RMSE. All 13 developer/planning overlays now carry `overlayAsset.cropUV` to remove white borders and title blocks without modifying immutable source images in `public/site-plans/`.

## 4. Pipeline & Frontend Fixes Shipped

- **Zero-nudge pipeline & corridor clipping:** `scripts/road_clipping.py` (pure Python stdlib, `corridor_pad_m=8.2`), `scripts/qa_geometry_audit.py`, and `scripts/apply_unified_layout.py` (no nudging/shrinking; `>35%` polygon-area cross-plan deduplication).
- **Bellway junction fix:** Trimmed duplicated eastern stem from `bm-middleham-road` in `scripts/developer_plans.json` so it meets `bm-kendal-drive` cleanly at `[-976.6, 17.8]` (`6.97 m` building clearance).
- **DWH visibility bug fix (`src/scene/plotLayer.js`):** Separated `isPlanned` (visual styling) from `isProposed` (visibility toggle). Unchecking **Proposed / conceptual massing** now hides only `isProposed` conceptual blocks (e.g. Town Centre), keeping all 84 approved planned DWH R6–R7 & R1a blocks visible.
- **Developer discoverability & URL persistence (`src/data/filters.js`, `src/ui/appUI.js`):** Added `parcel-dwh-willow-grove` and `parcel-dwh-r1a` navigation shortcuts; grouped search (`Developments & Parcels` ranked above plots/streets, with `dwh` / `david wilson` alias); `#filter-conflict-banner` with 1-click Reset; `#parcel=` URL hash sync & direct-load focus; explicit `sitePlanId` activation in Source Site Plans mode.
- **Map clarity & overlays (`src/scene/labels.js`, `src/scene/sitePlanLayer.js`, `src/scene/townLayer.js`):** Label priority sorting (`selected > hero > developer > village > park > street`) with screen-space AABB collision culling; bilinear `cropUV` clipping and `#sp-swipe` comparison slider; muted residential/service road palette; dynamic metric `#scale-bar` and `#hud-conf-pill`.
- **Independent 2D SVG fallback (`src/scene/svgFallback.js`, `src/main.js`):** Mounted automatically on WebGL context init failure or via `#fallback=svg`, with pan/zoom, jump buttons, Proposed toggle, click detail card, and dynamic metric scale bar.

## 5. Honest Remaining Limitations & Follow-ups

1. **Barratt R8–R9 (8 hits):** Unmatched Barratt ISP frontage pins (`191, 193, 205–210`) overlap Magnolia Way / OSM service roads; left honestly un-nudged pending authoritative CAD plot coordinates.
2. **Remaining Village 3 & 4 carriageway hits (112 hits + 1 Town Centre):**
   - `greenway-view`: 32 (preserves exact 168 residential units; `check RMSE 2.16 m`)
   - `cromwell-place-tw`: 29 (mostly OSM `Orchid Way` / `Fisherswood Road` + `tw2-*`)
   - `royal-gardens`: 19 (`check RMSE 6.58 m`, `approximate`)
   - `brook-meadows`: 16 (`check RMSE 1.17 m`)
   - `parcel-32` (Vistry 3.2 North): 16 (`check RMSE 5.76 m`; a few extracted red boxes sit near the bottom legend area `y > 1100` in `grid_vistry.png` and deserve cleanup in a future pass)
   - `town-centre-26`: 1 (`masterplan_conceptual`, proposed)
3. **Willow Grove 2024 S73 overall plan:** `11.45 m` check RMSE — retained as approximate context only; individual CAD sheets (`0231`, `0232`, `0233`) are the authoritative overlays.
4. **Disconnected plan roads (14):** Primarily `v32-*` (9-road component west of Brookside Rd), `tc-boulevard` / `tc-service-loop`, `gv-cross-south`, `rg-north-loop`, and `rg-ph2-west`.
5. **DWH retail sales plot-number crosswalk:** Internal block IDs (`R67-*`, `R1A-*`) are not yet mapped to `dwh.co.uk` retail sales plot numbers (`dev001897`, e.g. Moorecroft Plot 1); no retail prices are fabricated.
