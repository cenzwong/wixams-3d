# Wixams 3D — Road Topology QA Report

> **Note:** Review candidates only. Nothing is auto-snapped because cul-de-sacs, private drives, parking courts, and future phased connections are legitimate dead ends. Verify against approved site plans and independent georeferencing before changing geometry.

## Summary

| Metric | Count |
| --- | ---: |
| Total road polylines | 1332 |
| Developer / masterplan vehicular roads | 46 (92 endpoints) |
| Plan endpoints > 10 m from another active vehicular road | 27 |
| Plan endpoints 2.5–10 m away (possible seam errors) | 19 |
| Superseded OSM roads (`sup` flag; retained for Present Day) | 0 |
| Active OSM roads with 30–60% overlap (manual review) | 0 |
| Minor OSM service roads (`driveway` / `parking_aisle` / `drive-through`) | 355 |

## (a) Developer / Masterplan Endpoints > 10 m

| Road ID | Name | Site Plan | Endpoint | Gap (m) | Nearest Active Road | XZ |
| --- | --- | --- | --- | ---: | --- | --- |
| `gv-pd-3` | — | `v3-tilia-hopkins-greenway-view-2025` | end | 47.4 | gv-cross-mid | `[-636.3, 164.6]` |
| `gv-pd-3` | — | `v3-tilia-hopkins-greenway-view-2025` | start | 42.5 | gv-cgs-west | `[-614.0, 151.1]` |
| `gv-cross-cgs-s` | Greenway View Cross Road | `v3-tilia-hopkins-greenway-view-2025` | end | 36.6 | gv-north-loop | `[-685.8, 127.7]` |
| `tw2-north-ave` | — | `v3-taylor-wimpey-ph2` | end | 35.9 | osm:construction | `[-245.6, -554.7]` |
| `rg-ph2-west` | — | `v3-abbey-royal-gardens-svg` | start | 35.1 | Mead View | `[-564.4, -449.2]` |
| `tw2-mahogany-loop` | Mahogany Road (Ph 2) | `v3-taylor-wimpey-ph2` | start | 34.0 | tw2-north-ave | `[-283.2, -561.6]` |
| `v32-sorrel-lane` | Sorrel Lane | `v3-vistry-parcel32-archives-2025` | start | 30.6 | v32-oregano-way | `[-672.2, -151.0]` |
| `v32-thyme-walk` | Thyme Walk | `v3-vistry-parcel32-archives-2025` | end | 27.3 | v32-brookside-road | `[-541.6, -70.4]` |
| `v32-oregano-way` | Oregano Way | `v3-vistry-parcel32-archives-2025` | end | 26.9 | v32-parsley-lane | `[-546.5, -118.0]` |
| `tc-boulevard` | Town Centre Boulevard (Proposed) | `developer_site_plan` | start | 25.2 | v32-brookside-road | `[-466.0, -125.4]` |
| `v32-brookside-road` | Brookside Road | `v3-vistry-parcel32-archives-2025` | start | 25.2 | tc-boulevard | `[-490.3, -118.9]` |
| `tc-boulevard` | Town Centre Boulevard (Proposed) | `developer_site_plan` | end | 24.8 | Cedarwood Circle | `[-170.3, -37.1]` |
| `wg32b-west-perimeter` | — | `developer_site_plan` | start | 24.8 | Rowan Road | `[-354.6, 370.0]` |
| `wg31b-court-404-409` | — | `developer_site_plan` | start | 22.4 | wg31b-larch-drive | `[-234.2, 229.6]` |
| `wg31b-larch-drive` | Larch Drive | `developer_site_plan` | start | 21.2 | wg31b-court-302-305 | `[-215.8, 216.8]` |
| `wg31b-alder-street` | Alder Street | `developer_site_plan` | start | 20.3 | osm:residential | `[-59.5, 189.6]` |
| `gv-cross-mid` | — | `v3-tilia-hopkins-greenway-view-2025` | end | 19.6 | gv-sw-frontage | `[-642.9, 220.5]` |
| `wg32b-west-perimeter` | — | `developer_site_plan` | end | 19.5 | wg32b-south-loop | `[-288.4, 527.6]` |
| `wg31b-hazel-road` | Hazel Road | `developer_site_plan` | start | 18.2 | Rowan Road | `[-271.7, 259.8]` |
| `wg31b-court-302-305` | — | `developer_site_plan` | end | 16.7 | wg31b-alder-street | `[-104.5, 213.0]` |
| `wg32b-south-loop` | — | `developer_site_plan` | end | 15.7 | wg32b-east-park-road | `[-18.7, 401.7]` |
| `gv-pd-4` | — | `v3-tilia-hopkins-greenway-view-2025` | start | 15.2 | gv-sw-frontage | `[-504.5, 303.2]` |
| `tw2-sage-west` | Sage Road | `v3-taylor-wimpey-ph2` | end | 14.0 | rg-north-loop | `[-349.6, -464.1]` |
| `gv-se-exit` | — | `v3-tilia-hopkins-greenway-view-2025` | end | 12.5 | Four Acre Drive | `[-472.2, 339.1]` |
| `tc-service-loop` | — | `developer_site_plan` | end | 11.9 | tc-boulevard | `[-249.0, -48.2]` |
| `v32-lovage-drive` | Lovage Drive | `v3-vistry-parcel32-archives-2025` | end | 11.9 | v32-basil-way | `[-670.4, 25.8]` |
| `wg31b-parking-460-464` | — | `developer_site_plan` | start | 10.3 | Rowan Road | `[-291.0, 281.2]` |

## (b) Developer / Masterplan Endpoints 2.5–10 m

| Road ID | Name | Site Plan | Endpoint | Gap (m) | Nearest Active Road | XZ |
| --- | --- | --- | --- | ---: | --- | --- |
| `gv-pd-4` | — | `v3-tilia-hopkins-greenway-view-2025` | end | 9.8 | gv-sw-frontage | `[-480.6, 314.5]` |
| `tw2-sage-west` | Sage Road | `v3-taylor-wimpey-ph2` | start | 9.6 | osm:construction | `[-269.1, -467.0]` |
| `wg32b-mews-loop-west` | — | `developer_site_plan` | start | 9.4 | wg32b-middle-cross | `[-276.1, 424.3]` |
| `wg32b-alder-street` | Alder Street | `developer_site_plan` | end | 8.7 | wg32b-south-loop | `[-92.2, 468.4]` |
| `mp25-station-approach` | Station Approach (Planned 2030) | `masterplan_2025` | end | 8.6 | Meadow Road | `[-797.3, -294.8]` |
| `mp25-station-approach` | Station Approach (Planned 2030) | `masterplan_2025` | start | 8.6 | Meadow Road | `[-797.3, -294.8]` |
| `gv-pd-5` | — | `v3-tilia-hopkins-greenway-view-2025` | end | 8.3 | gv-sw-frontage | `[-444.8, 293.6]` |
| `rg-north-loop` | Royal Gardens North Loop | `v3-abbey-royal-gardens-svg` | start | 8.0 | Mead View | `[-530.3, -419.5]` |
| `bm-beeston-way` | Beeston Way | `developer_site_plan` | end | 7.9 | Meadow Road | `[-887.7, -127.3]` |
| `v32-sorrel-lane` | Sorrel Lane | `v3-vistry-parcel32-archives-2025` | end | 7.8 | gv-north-loop | `[-679.2, 46.9]` |
| `gv-pd-5` | — | `v3-tilia-hopkins-greenway-view-2025` | start | 7.7 | gv-sw-frontage | `[-462.1, 312.8]` |
| `wg32b-north-cross-street` | — | `developer_site_plan` | end | 6.5 | wg32b-west-perimeter | `[-332.3, 385.8]` |
| `bm-middleham-road` | Middleham Road | `developer_site_plan` | start | 4.7 | Meadow Road | `[-870.9, 60.5]` |
| `v32-oregano-way` | Oregano Way | `v3-vistry-parcel32-archives-2025` | start | 4.6 | v32-sorrel-lane | `[-684.8, -118.4]` |
| `rg-north-loop` | Royal Gardens North Loop | `v3-abbey-royal-gardens-svg` | end | 4.3 | rg-ph2-west | `[-341.2, -477.6]` |
| `gv-east-spine` | Greenway View Spine Road | `v3-tilia-hopkins-greenway-view-2025` | start | 4.2 | v32-elderflower-walk | `[-538.7, -12.3]` |
| `v32-chicory-way` | Chicory Way | `v3-vistry-parcel32-archives-2025` | start | 3.5 | v32-lovage-drive | `[-646.2, -43.0]` |
| `gv-cross-south` | — | `v3-tilia-hopkins-greenway-view-2025` | end | 3.2 | gv-sw-frontage | `[-576.5, 285.8]` |
| `wg32b-lower-spine` | — | `developer_site_plan` | end | 2.7 | wg32b-middle-cross | `[-283.2, 409.1]` |

## (c) Superseded OSM Roads (hidden in Future Build-out, kept in Present Day)

| Name | Class | Service Subtag | Length (m) | Superseded By | Start XZ |
| --- | --- | --- | ---: | --- | --- |

## (d) Active OSM Roads with 30–60% Overlap (Manual Review)

| Name | Class | Service Subtag | Length (m) | Overlap % | Nearest Plan | Start XZ |
| --- | --- | --- | ---: | ---: | --- | --- |
