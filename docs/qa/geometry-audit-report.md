# Wixams 3D — Geometry, Zero-Nudge & Road Connectivity QA Report

## Summary

| Metric | Value |
| --- | ---: |
| Total building/plot records | 923 (341 Barratt + 582 dev plans) |
| Total road polylines | 1334 |
| Carriageway collisions (>0.10 m, vertices + edges) | 121 (dev/plan: 81, osm: 40) |
| Kerb-only overlaps (outside asphalt) | 28 |
| Genuine building-vs-building overlaps | 74 |
| Shared-wall terrace contacts (<0.5 m² & <5%) | 23 |
| Zero-nudge max raw→output displacement | 0.0000 m (0/576 >2 cm) |
| Cross-plan duplicates dropped (>35% area) | 1 |
| OSM roads corridor-clipped | 71 |
| Road graph components / disconnected plan roads | 20 / 14 |
| Plot 476 reaches wider Wixams network | True |

## Carriageway Collisions by Parcel

| Parcel / Plan | Count |
| --- | ---: |
| `brook-meadows` | 16 |
| `cromwell-place-tw` | 29 |
| `greenway-view` | 32 |
| `parcel-32` | 16 |
| `r8-r9` | 8 |
| `royal-gardens` | 19 |
| `town-centre-26` | 1 |

## Alignment QA Grades (target: check RMSE ≤ 2.0 m, max ≤ 4.0 m, ≥ 3 checks)

| Plan ID | Fit RMSE (m) | Check RMSE (m) | Max Check (m) | Checks | Grade |
| --- | ---: | ---: | ---: | ---: | --- |
| `v2-barratt-r8r9-2021-planning` | 0.27 | 0.5 | 0.96 | 4 | `detailed_ok` |
| `v2-barratt-r8r9-2025-sales` | 5.92 | 5.14 | 6.38 | 3 | `approximate` |
| `v2-barratt-31-1b-sales` | 0.67 | 0.99 | 1.48 | 4 | `detailed_ok` |
| `v2-barratt-31-2b-sales` | 0.35 | 0.24 | 0.31 | 2 | `approximate_moderate` |
| `v2-dwh-willow-grove` | 0.34 | 0.66 | 0.95 | 4 | `detailed_ok` |
| `v2-dwh-barratt-willow-grove-2024` | 7.5 | 11.45 | 11.45 | 1 | `approximate` |
| `v2-dwh-willow-grove-r1a` | 0.2 | 0.29 | 0.47 | 4 | `detailed_ok` |
| `v3-tilia-hopkins-greenway-view-2025` | 2.94 | 2.16 | 3.49 | 3 | `approximate_moderate` |
| `v3-abbey-royal-gardens-svg` | 5.42 | 6.58 | 8.53 | 3 | `approximate` |
| `v3-taylor-wimpey-ph1` | 6.42 | 4.11 | 4.95 | 2 | `approximate_moderate` |
| `v3-taylor-wimpey-ph2` | 0.32 | 0.6 | 0.81 | 2 | `approximate_moderate` |
| `v3-vistry-parcel32-archives-2025` | 4.17 | 5.76 | 5.89 | 2 | `approximate` |
| `v4-bellway-brook-meadows-2026` | 0.84 | 1.17 | 1.57 | 3 | `detailed_ok` |
| `tc-urban-civic-26-00991-rem` | 10.34 | None | None | 0 | `approximate` |
| `town-wixams-masterplan-2025` | 14.75 | None | None | 0 | `approximate` |

## Disconnected Plan Roads

| Road ID | Name | Site Plan | Class | Comp Size |
| --- | --- | --- | --- | ---: |
| `tc-boulevard` | Town Centre Boulevard (Proposed) | `developer_site_plan` | `planned_primary` | 2 |
| `tc-service-loop` | — | `developer_site_plan` | `planned_primary` | 2 |
| `gv-cross-south` | — | `v3-tilia-hopkins-greenway-view-2025` | `residential` | 1 |
| `rg-north-loop` | Royal Gardens North Loop | `v3-abbey-royal-gardens-svg` | `residential` | 2 |
| `rg-ph2-west` | — | `v3-abbey-royal-gardens-svg` | `residential` | 2 |
| `v32-sorrel-lane` | Sorrel Lane | `v3-vistry-parcel32-archives-2025` | `residential` | 9 |
| `v32-oregano-way` | Oregano Way | `v3-vistry-parcel32-archives-2025` | `residential` | 9 |
| `v32-lovage-drive` | Lovage Drive | `v3-vistry-parcel32-archives-2025` | `residential` | 9 |
| `v32-parsley-lane` | Parsley Lane | `v3-vistry-parcel32-archives-2025` | `residential` | 9 |
| `v32-chicory-way` | Chicory Way | `v3-vistry-parcel32-archives-2025` | `residential` | 9 |
| `v32-thyme-walk` | Thyme Walk | `v3-vistry-parcel32-archives-2025` | `residential` | 9 |
| `v32-basil-way` | Basil Way | `v3-vistry-parcel32-archives-2025` | `residential` | 9 |
| `v32-elderflower-walk` | Elderflower Walk | `v3-vistry-parcel32-archives-2025` | `residential` | 9 |
| `v32-brookside-road` | Brookside Road | `v3-vistry-parcel32-archives-2025` | `tertiary` | 9 |
