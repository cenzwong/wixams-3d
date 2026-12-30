# Wixams 3D — Road Topology QA Report

> **Note:** Review candidates only. Nothing is auto-snapped because cul-de-sacs, private drives, parking courts, and future phased connections are legitimate dead ends. Verify against approved site plans and independent georeferencing before changing geometry.

## Summary

| Metric | Count |
| --- | ---: |
| Total road polylines | 1290 |
| Developer / masterplan vehicular roads | 48 (96 endpoints) |
| Plan endpoints > 10 m from another active vehicular road | 12 |
| Plan endpoints 2.5–10 m away (possible seam errors) | 8 |
| Superseded OSM roads (`sup` flag; retained for Present Day) | 0 |
| Active OSM roads with 30–60% overlap (manual review) | 1 |
| Minor OSM service roads (`driveway` / `parking_aisle` / `drive-through`) | 327 |

## (a) Developer / Masterplan Endpoints > 10 m

| Road ID | Name | Site Plan | Endpoint | Gap (m) | Nearest Active Road | XZ |
| --- | --- | --- | --- | ---: | --- | --- |
| `rg-ph2-west` | — | `v3-abbey-royal-gardens-svg` | start | 135.1 | rg-north-loop | `[-512.0, -330.6]` |
| `wg31b-alder-street` | Alder Street | `developer_site_plan` | start | 57.2 | wg31b-court-302-305 | `[-41.4, 240.5]` |
| `tw2-sage-west` | Sage Road | `v3-taylor-wimpey-ph2` | start | 52.1 | Verde Avenue | `[-216.7, -479.4]` |
| `wg32b-park-court` | — | `developer_site_plan` | end | 35.2 | wg32b-east-park-road | `[-18.1, 413.6]` |
| `v32-sorrel-lane` | Sorrel Lane | `v3-vistry-parcel32-archives-2025` | start | 33.8 | v32-oregano-way | `[-674.4, -152.8]` |
| `wg32b-terrace-court` | — | `developer_site_plan` | end | 31.3 | wg32b-flats-court | `[-221.0, 478.7]` |
| `wg31b-court-302-305` | — | `developer_site_plan` | end | 25.6 | wg31b-alder-street | `[-98.3, 246.5]` |
| `wg32b-mews-west` | — | `v2-dwh-barratt-parcel31-ph2` | end | 24.1 | wg32b-west-perimeter | `[-298.9, 487.5]` |
| `wg32b-flats-court` | — | `developer_site_plan` | end | 23.0 | wg32b-south-loop | `[-247.1, 495.9]` |
| `v32-brookside-road` | Brookside Road | `v3-vistry-parcel32-archives-2025` | start | 17.3 | osm:residential | `[-507.9, -107.0]` |
| `v32-sorrel-lane` | Sorrel Lane | `v3-vistry-parcel32-archives-2025` | end | 15.5 | gv-north-loop | `[-706.7, 60.0]` |
| `wg32b-north-cross-street` | — | `v2-dwh-barratt-parcel31-ph2` | end | 10.6 | wg32b-west-perimeter | `[-361.0, 401.1]` |

## (b) Developer / Masterplan Endpoints 2.5–10 m

| Road ID | Name | Site Plan | Endpoint | Gap (m) | Nearest Active Road | XZ |
| --- | --- | --- | --- | ---: | --- | --- |
| `rg-north-loop` | Royal Gardens North Loop | `v3-abbey-royal-gardens-svg` | end | 10.0 | Fisherswood Road | `[-341.8, -430.7]` |
| `v32-lovage-drive` | Lovage Drive | `v3-vistry-parcel32-archives-2025` | end | 9.9 | gv-north-loop | `[-661.5, 31.3]` |
| `tc-boulevard` | Town Centre Boulevard (Proposed) | `developer_site_plan` | start | 8.9 | osm:tertiary | `[-456.8, -114.1]` |
| `mp25-station-approach` | Station Approach (Planned 2030) | `masterplan_2025` | end · closed loop | 8.3 | osm:tertiary | `[-797.3, -294.8]` |
| `mp25-station-approach` | Station Approach (Planned 2030) | `masterplan_2025` | start · closed loop | 8.3 | osm:tertiary | `[-797.3, -294.8]` |
| `gv-east-spine` | Greenway View Spine Road | `v3-tilia-hopkins-greenway-view-2025` | start | 7.4 | v32-brookside-road | `[-537.8, -12.3]` |
| `wg31b-parking-460-464` | — | `developer_site_plan` | end | 3.7 | Rowan Road | `[-273.0, 294.9]` |
| `wg31b-court-404-409` | — | `developer_site_plan` | start | 3.3 | Rowan Road | `[-238.2, 256.2]` |

## (c) Superseded OSM Roads (hidden in Future Build-out, kept in Present Day)

| Name | Class | Service Subtag | Length (m) | Superseded By | Start XZ |
| --- | --- | --- | ---: | --- | --- |

## (d) Active OSM Roads with 30–60% Overlap (Manual Review)

| Name | Class | Service Subtag | Length (m) | Overlap % | Nearest Plan | Start XZ |
| --- | --- | --- | ---: | ---: | --- | --- |
| Rowan Road | `residential` | `—` | 366.6 | 32.2% | `developer_site_plan` | `[-83.5, 170.3]` |
