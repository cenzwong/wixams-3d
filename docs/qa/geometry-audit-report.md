# Wixams 3D — Geometry, Zero-Nudge & Road Connectivity QA Report

## Summary

| Metric | Value |
| --- | ---: |
| Total building/plot records | 1523 (341 Barratt + 1182 dev plans) |
| Total road polylines | 1285 |
| Carriageway collisions (>0.10 m, vertices + edges) | 127 (dev/plan: 89, osm: 38) |
| Kerb-only overlaps (outside asphalt) | 40 |
| Genuine building-vs-building overlaps | 88 |
| Shared-wall terrace contacts (<0.5 m² & <5%) | 29 |
| Zero-nudge max raw→output displacement | 0.0000 m (0/1176 >2 cm) |
| Cross-plan duplicates dropped (>35% area) | 1 |
| OSM roads corridor-clipped | 133 |
| Road graph components / disconnected plan roads | 18 / 2 |
| Plot 476 reaches wider Wixams network | True |
| Dev greens crossed by vehicular roads | 0 |
| Dev greens containing buildings | 0 |
| Overlapping dev greens (>20 m²) | 0 |

## Carriageway Collisions by Parcel

| Parcel / Plan | Count |
| --- | ---: |
| `barratt-31-ph1-approved` | 2 |
| `barratt-31-ph2-approved` | 16 |
| `brook-meadows` | 15 |
| `cromwell-place-tw` | 26 |
| `dwh-31-ph1` | 7 |
| `dwh-31-ph2` | 1 |
| `greenway-view` | 25 |
| `parcel-32` | 11 |
| `r8-r9` | 8 |
| `royal-gardens` | 16 |

## Alignment QA Grades (target: check RMSE ≤ 2.0 m, max ≤ 4.0 m, ≥ 3 checks)

| Plan ID | Fit RMSE (m) | Check RMSE (m) | Max Check (m) | Checks | Grade |
| --- | ---: | ---: | ---: | ---: | --- |
| `v2-barratt-r8r9-2021-planning` | 0.27 | 0.5 | 0.96 | 4 | `detailed_ok` |
| `v2-barratt-r8r9-2025-sales` | 5.92 | 5.14 | 6.38 | 3 | `approximate` |
| `v2-barratt-31-1b-sales` | 0.67 | 0.99 | 1.48 | 4 | `detailed_ok` |
| `v2-barratt-31-2b-sales` | 0.35 | 0.24 | 0.31 | 2 | `approximate_moderate` |
| `v2-dwh-barratt-parcel31-ph1` | 0.8 | 1.01 | 1.2 | 4 | `detailed_ok` |
| `v2-dwh-barratt-parcel31-ph2` | 1.24 | 2.03 | 2.55 | 4 | `approximate_moderate` |
| `v2-dwh-31-1d-sales` | 0.3 | 0.28 | 0.86 | 21 | `detailed_ok` |
| `v2-barratt-willow-grove-lakeside-sales` | 0.79 | 0.83 | 2.09 | 60 | `detailed_ok` |
| `v2-barratt-willow-grove-tawny-sales` | 0.6 | 0.61 | 1.5 | 27 | `detailed_ok` |
| `v2-dwh-31-1d-brochure-p22` | 0.48 | 0.46 | 0.97 | 25 | `detailed_ok` |
| `v2-dwh-r7-sales` | 1.01 | 0.87 | 1.75 | 21 | `detailed_ok` |
| `v2-dwh-31-2d-sales` | 1.16 | 1.3 | 3.35 | 67 | `detailed_ok` |
| `v2-dwh-willow-grove` | 0.34 | 0.66 | 0.95 | 4 | `detailed_ok` |
| `v2-dwh-barratt-willow-grove-2024` | 7.5 | 11.45 | 11.45 | 1 | `approximate` |
| `v2-dwh-willow-grove-r1a` | 0.2 | 0.29 | 0.47 | 4 | `detailed_ok` |
| `v2-barratt-r5r6-2020-planning` | 0.46 | 0.41 | 1.31 | 70 | `detailed_ok` |
| `v2-bdw-r2-2018-planning` | 0.91 | 0.74 | 1.71 | 52 | `detailed_ok` |
| `v2-bdw-r3r4-2017-planning` | 0.92 | 1.19 | 2.2 | 30 | `detailed_ok` |
| `v2-bdw-r10-2018-planning` | 0.66 | 0.72 | 1.53 | 49 | `detailed_ok` |
| `v3-tilia-hopkins-greenway-view-2025` | 2.94 | 2.16 | 3.49 | 3 | `approximate_moderate` |
| `v3-tilia-greenway-view-key` | 0.83 | 0.8 | 2.91 | 16 | `detailed_ok` |
| `v3-hopkins-greenway-view-key` | 0.93 | 0.97 | 2.9 | 20 | `detailed_ok` |
| `v3-abbey-parcel34-2022-planning` | 0.95 | 0.78 | 1.63 | 45 | `detailed_ok` |
| `v3-abbey-royal-gardens-svg` | 1.78 | 2.36 | 3.28 | 3 | `approximate_moderate` |
| `v3-taylor-wimpey-ph1` | 0.67 | 2.13 | 2.62 | 3 | `approximate_moderate` |
| `v3-taylor-wimpey-ph2` | 0.32 | 0.6 | 0.81 | 2 | `approximate_moderate` |
| `v3-taylor-wimpey-parcel35-2022-planning` | 0.6 | 0.76 | 1.06 | 9 | `detailed_ok` |
| `v3-vistry-parcel32-archives-2025` | 4.17 | 5.76 | 5.89 | 2 | `approximate` |
| `v4-bellway-parcel4-2024-planning` | 0.62 | 0.39 | 0.67 | 15 | `detailed_ok` |
| `v4-bellway-parcel45-2019-planning` | 0.82 | 0.98 | 1.98 | 28 | `detailed_ok` |
| `v4-bellway-brook-meadows-2026` | 0.84 | 1.17 | 1.57 | 3 | `detailed_ok` |
| `tc-urban-civic-26-00991-rem` | 1.25 | None | None | 0 | `approximate` |
| `tc-uc-exhibition-v13-2026` | 0.64 | 1.81 | 2.98 | 3 | `detailed_ok` |
| `town-uc-exhibition-v13-2026` | 8.45 | 14.08 | 19.59 | 3 | `approximate` |
| `town-wixams-masterplan-2025` | 14.75 | None | None | 0 | `approximate` |

## Disconnected Plan Roads

| Road ID | Name | Site Plan | Class | Comp Size |
| --- | --- | --- | --- | ---: |
| `tc-boulevard` | Town Centre Boulevard (Proposed) | `developer_site_plan` | `planned_primary` | 2 |
| `tc-service-loop` | — | `developer_site_plan` | `planned_primary` | 2 |
