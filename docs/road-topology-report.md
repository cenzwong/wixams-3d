# Wixams 3D — Road Topology QA Report

> **Note:** Review candidates only. Nothing is auto-snapped because cul-de-sacs, private drives, parking courts, and future phased connections are legitimate dead ends. Verify against approved site plans and independent georeferencing before changing geometry.

## Summary

| Metric | Count |
| --- | ---: |
| Total road polylines | 1285 |
| Developer / masterplan vehicular roads | 42 (84 endpoints) |
| Plan endpoints > 10 m from another active vehicular road | 6 |
| Plan endpoints 2.5–10 m away (possible seam errors) | 10 |
| Superseded OSM roads (`sup` flag; retained for Present Day) | 0 |
| Active OSM roads with 30–60% overlap (manual review) | 1 |
| Minor OSM service roads (`driveway` / `parking_aisle` / `drive-through`) | 322 |

## (a) Developer / Masterplan Endpoints > 10 m

| Road ID | Name | Site Plan | Endpoint | Gap (m) | Nearest Active Road | XZ |
| --- | --- | --- | --- | ---: | --- | --- |
| `rg-ph2-west` | — | `v3-abbey-royal-gardens-svg` | start | 87.4 | rg-north-loop | `[-553.4, -422.5]` |
| `wg31b-alder-street` | Alder Street | `developer_site_plan` | start | 41.5 | wg31b-court-302-305 | `[-61.1, 228.0]` |
| `tw2-sage-west` | Sage Road | `v3-taylor-wimpey-ph2` | start | 35.6 | osm:construction | `[-269.0, -462.6]` |
| `rg-north-loop` | Royal Gardens North Loop | `v3-abbey-royal-gardens-svg` | start | 20.4 | rg-ph2-west | `[-467.9, -440.5]` |
| `v32-sorrel-lane` | Sorrel Lane | `v3-vistry-parcel32-archives-2025` | start | 20.0 | v32-oregano-way | `[-689.4, -149.4]` |
| `v32-sorrel-lane` | Sorrel Lane | `v3-vistry-parcel32-archives-2025` | end | 12.5 | gv-north-loop | `[-686.5, 47.4]` |

## (b) Developer / Masterplan Endpoints 2.5–10 m

| Road ID | Name | Site Plan | Endpoint | Gap (m) | Nearest Active Road | XZ |
| --- | --- | --- | --- | ---: | --- | --- |
| `wg31b-court-302-305` | — | `developer_site_plan` | end | 9.3 | wg31b-alder-street | `[-98.3, 246.5]` |
| `tc-boulevard` | Town Centre Boulevard (Proposed) | `developer_site_plan` | start | 8.9 | osm:tertiary | `[-456.8, -114.1]` |
| `tc-boulevard` | Town Centre Boulevard (Proposed) | `developer_site_plan` | end | 8.6 | Cedarwood Circle | `[-138.8, -36.0]` |
| `mp25-station-approach` | Station Approach (Planned 2030) | `masterplan_2025` | end | 8.3 | osm:tertiary | `[-797.3, -294.8]` |
| `mp25-station-approach` | Station Approach (Planned 2030) | `masterplan_2025` | start | 8.3 | osm:tertiary | `[-797.3, -294.8]` |
| `wg31b-parking-460-464` | — | `developer_site_plan` | end | 3.7 | Rowan Road | `[-273.0, 294.9]` |
| `tw2-north-ave` | — | `v3-taylor-wimpey-ph2` | end | 3.3 | tw2-mahogany-loop | `[-237.3, -554.9]` |
| `wg31b-court-404-409` | — | `developer_site_plan` | start | 3.3 | Rowan Road | `[-238.2, 256.2]` |
| `wg31b-larch-drive` | Larch Drive | `developer_site_plan` | start | 3.0 | Rowan Road | `[-209.9, 253.8]` |
| `wg31b-court-302-305` | — | `developer_site_plan` | start | 2.6 | Rowan Road | `[-205.5, 250.5]` |

## (c) Superseded OSM Roads (hidden in Future Build-out, kept in Present Day)

| Name | Class | Service Subtag | Length (m) | Superseded By | Start XZ |
| --- | --- | --- | ---: | --- | --- |

## (d) Active OSM Roads with 30–60% Overlap (Manual Review)

| Name | Class | Service Subtag | Length (m) | Overlap % | Nearest Plan | Start XZ |
| --- | --- | --- | ---: | ---: | --- | --- |
| Rowan Road | `residential` | `—` | 366.6 | 32.2% | `developer_site_plan` | `[-83.5, 170.3]` |
