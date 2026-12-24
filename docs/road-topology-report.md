# Wixams 3D — Road Topology QA Report

> **Note:** Review candidates only. Nothing is auto-snapped because cul-de-sacs, private drives, parking courts, and future phased connections are legitimate dead ends. Verify against approved site plans and independent georeferencing before changing geometry.

## Summary

| Metric | Count |
| --- | ---: |
| Total road polylines | 1334 |
| Developer / masterplan vehicular roads | 42 (84 endpoints) |
| Plan endpoints > 10 m from another active vehicular road | 20 |
| Plan endpoints 2.5–10 m away (possible seam errors) | 19 |
| Superseded OSM roads (`sup` flag; retained for Present Day) | 0 |
| Active OSM roads with 30–60% overlap (manual review) | 0 |
| Minor OSM service roads (`driveway` / `parking_aisle` / `drive-through`) | 347 |

## (a) Developer / Masterplan Endpoints > 10 m

| Road ID | Name | Site Plan | Endpoint | Gap (m) | Nearest Active Road | XZ |
| --- | --- | --- | --- | ---: | --- | --- |
| `rg-north-loop` | Royal Gardens North Loop | `v3-abbey-royal-gardens-svg` | start | 82.1 | rg-ph2-west | `[-543.5, -420.5]` |
| `wg31b-alder-street` | Alder Street | `developer_site_plan` | start | 41.5 | wg31b-court-302-305 | `[-61.2, 228.0]` |
| `v32-sorrel-lane` | Sorrel Lane | `v3-vistry-parcel32-archives-2025` | end | 39.5 | v32-lovage-drive | `[-686.6, 0.6]` |
| `gv-cgs-west` | — | `v3-tilia-hopkins-greenway-view-2025` | end | 38.2 | gv-cross-mid | `[-528.6, 215.1]` |
| `tw2-mahogany-loop` | Mahogany Road (Ph 2) | `v3-taylor-wimpey-ph2` | start | 34.0 | tw2-north-ave | `[-283.2, -561.6]` |
| `tw2-sage-west` | Sage Road | `v3-taylor-wimpey-ph2` | start | 33.9 | osm:construction | `[-269.1, -467.0]` |
| `v32-lovage-drive` | Lovage Drive | `v3-vistry-parcel32-archives-2025` | end | 31.4 | v32-sorrel-lane | `[-652.4, -19.1]` |
| `wg32b-west-perimeter` | — | `developer_site_plan` | start | 25.3 | Rowan Road | `[-366.5, 377.8]` |
| `tc-boulevard` | Town Centre Boulevard (Proposed) | `developer_site_plan` | end | 24.8 | Cedarwood Circle | `[-170.3, -37.1]` |
| `gv-cross-south` | — | `v3-tilia-hopkins-greenway-view-2025` | end | 24.7 | gv-sw-frontage | `[-554.2, 276.8]` |
| `tw2-sage-west` | Sage Road | `v3-taylor-wimpey-ph2` | end | 20.1 | Fisherswood Road | `[-349.6, -464.1]` |
| `v32-brookside-road` | Brookside Road | `v3-vistry-parcel32-archives-2025` | start | 18.8 | Meadow Road | `[-512.5, -152.2]` |
| `gv-cross-mid` | — | `v3-tilia-hopkins-greenway-view-2025` | end | 18.3 | gv-sw-frontage | `[-629.3, 211.4]` |
| `gv-east-spine` | Greenway View Spine Road | `v3-tilia-hopkins-greenway-view-2025` | start | 17.2 | v32-brookside-road | `[-536.1, -12.2]` |
| `v32-brookside-road` | Brookside Road | `v3-vistry-parcel32-archives-2025` | end | 17.2 | gv-east-spine | `[-551.2, -20.4]` |
| `rg-north-loop` | Royal Gardens North Loop | `v3-abbey-royal-gardens-svg` | end | 15.6 | Fisherswood Road | `[-349.5, -500.6]` |
| `gv-se-exit` | — | `v3-tilia-hopkins-greenway-view-2025` | end | 14.6 | Four Acre Drive | `[-405.7, 304.1]` |
| `tc-boulevard` | Town Centre Boulevard (Proposed) | `developer_site_plan` | start | 13.2 | osm:tertiary | `[-466.0, -125.4]` |
| `v32-sorrel-lane` | Sorrel Lane | `v3-vistry-parcel32-archives-2025` | start | 13.2 | v32-oregano-way | `[-655.5, -145.1]` |
| `gv-cross-cgs-s` | Greenway View Cross Road | `v3-tilia-hopkins-greenway-view-2025` | end | 11.4 | gv-sw-frontage | `[-685.9, 138.8]` |

## (b) Developer / Masterplan Endpoints 2.5–10 m

| Road ID | Name | Site Plan | Endpoint | Gap (m) | Nearest Active Road | XZ |
| --- | --- | --- | --- | ---: | --- | --- |
| `tc-service-loop` | — | `developer_site_plan` | end | 9.0 | tc-boulevard | `[-249.0, -51.2]` |
| `tw2-north-ave` | — | `v3-taylor-wimpey-ph2` | start | 8.7 | osm:service | `[-274.5, -630.5]` |
| `mp25-station-approach` | Station Approach (Planned 2030) | `masterplan_2025` | end | 8.3 | osm:tertiary | `[-797.3, -294.8]` |
| `mp25-station-approach` | Station Approach (Planned 2030) | `masterplan_2025` | start | 8.3 | osm:tertiary | `[-797.3, -294.8]` |
| `tw2-north-ave` | — | `v3-taylor-wimpey-ph2` | end | 8.3 | Crimson Close | `[-245.6, -554.7]` |
| `wg31b-court-302-305` | — | `developer_site_plan` | end | 8.3 | wg31b-alder-street | `[-98.3, 246.5]` |
| `rg-ph2-west` | — | `v3-abbey-royal-gardens-svg` | end | 8.1 | Fisherswood Road | `[-338.8, -436.6]` |
| `wg31b-larch-drive` | Larch Drive | `developer_site_plan` | start | 8.1 | Rowan Road | `[-207.0, 258.0]` |
| `bm-beeston-way` | Beeston Way | `developer_site_plan` | start | 7.3 | Meadow Road | `[-878.3, -100.4]` |
| `gv-cross-south` | — | `v3-tilia-hopkins-greenway-view-2025` | start | 6.4 | gv-east-spine | `[-461.4, 239.8]` |
| `gv-se-exit` | — | `v3-tilia-hopkins-greenway-view-2025` | start | 5.5 | gv-east-spine | `[-445.6, 270.5]` |
| `wg32b-south-loop` | — | `developer_site_plan` | end | 5.2 | wg32b-east-park-road | `[-46.2, 434.6]` |
| `gv-cross-mid` | — | `v3-tilia-hopkins-greenway-view-2025` | start | 4.6 | gv-east-spine | `[-492.1, 165.6]` |
| `wg31b-parking-460-464` | — | `developer_site_plan` | end | 3.7 | Rowan Road | `[-273.0, 294.9]` |
| `v32-chicory-way` | Chicory Way | `v3-vistry-parcel32-archives-2025` | end | 3.6 | v32-thyme-walk | `[-569.0, -76.0]` |
| `rg-ph2-west` | — | `v3-abbey-royal-gardens-svg` | start | 3.5 | rg-north-loop | `[-468.8, -454.6]` |
| `wg31b-court-404-409` | — | `developer_site_plan` | start | 3.3 | Rowan Road | `[-238.2, 256.2]` |
| `bm-kendal-drive` | Kendal Drive | `developer_site_plan` | end | 2.7 | Meadow Road | `[-879.5, -2.6]` |
| `wg31b-court-302-305` | — | `developer_site_plan` | start | 2.6 | Rowan Road | `[-204.9, 250.1]` |

## (c) Superseded OSM Roads (hidden in Future Build-out, kept in Present Day)

| Name | Class | Service Subtag | Length (m) | Superseded By | Start XZ |
| --- | --- | --- | ---: | --- | --- |

## (d) Active OSM Roads with 30–60% Overlap (Manual Review)

| Name | Class | Service Subtag | Length (m) | Overlap % | Nearest Plan | Start XZ |
| --- | --- | --- | ---: | ---: | --- | --- |
