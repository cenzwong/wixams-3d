# Wixams 3D — Road Topology QA Report

> **Note:** Review candidates only. Nothing is auto-snapped because cul-de-sacs, private drives, parking courts, and future phased connections are legitimate dead ends. Verify against approved site plans and independent georeferencing before changing geometry.

## Summary

| Metric | Count |
| --- | ---: |
| Total road polylines | 1375 |
| Developer / masterplan vehicular roads | 56 (112 endpoints) |
| Plan endpoints > 10 m from another active vehicular road | 29 |
| Plan endpoints 2.5–10 m away (possible seam errors) | 32 |
| Superseded OSM roads (`sup` flag; retained for Present Day) | 8 |
| Active OSM roads with 30–60% overlap (manual review) | 5 |
| Minor OSM service roads (`driveway` / `parking_aisle` / `drive-through`) | 361 |

## (a) Developer / Masterplan Endpoints > 10 m

| Road ID | Name | Site Plan | Endpoint | Gap (m) | Nearest Active Road | XZ |
| --- | --- | --- | --- | ---: | --- | --- |
| `tc-west-access` | — | `developer_site_plan` | end | 63.6 | osm:residential | `[-443.3, -32.1]` |
| `gv-pd-3` | — | `v3-tilia-hopkins-greenway-view-2025` | end | 47.4 | gv-cross-mid | `[-636.3, 164.6]` |
| `gv-pd-3` | — | `v3-tilia-hopkins-greenway-view-2025` | start | 42.5 | gv-cgs-west | `[-614.0, 151.1]` |
| `gv-cross-cgs-s` | Greenway View Cross Road | `v3-tilia-hopkins-greenway-view-2025` | end | 33.9 | gv-pd-1 | `[-685.8, 127.7]` |
| `v32-sorrel-lane` | Sorrel Lane | `v3-vistry-parcel32-archives-2025` | start | 27.9 | v32-oregano-way | `[-488.8, -599.2]` |
| `tc-boulevard` | Town Centre Boulevard (Proposed) | `developer_site_plan` | end | 24.8 | Cedarwood Circle | `[-170.3, -37.1]` |
| `wg32b-west-perimeter` | — | `developer_site_plan` | end | 23.9 | wg32b-south-loop | `[-246.8, 509.6]` |
| `gv-east-spine` | Greenway View Spine Road | `v3-tilia-hopkins-greenway-view-2025` | start | 21.8 | gv-north-loop | `[-538.7, -12.3]` |
| `wg32b-court-south-25-37` | — | `developer_site_plan` | end | 21.3 | wg32b-south-loop | `[-156.1, 493.1]` |
| `wg31b-parking-385-390` | — | `developer_site_plan` | end | 21.1 | wg31b-larch-drive | `[-131.7, 278.1]` |
| `wg31b-court-404-409` | — | `developer_site_plan` | start | 20.9 | Rowan Road | `[-232.4, 231.7]` |
| `wg32b-park-east-parking` | — | `developer_site_plan` | end | 20.5 | wg32b-east-park-road | `[-37.9, 377.5]` |
| `gv-cross-mid` | — | `v3-tilia-hopkins-greenway-view-2025` | end | 19.6 | gv-sw-frontage | `[-642.9, 220.5]` |
| `wg31b-alder-street` | Alder Street | `developer_site_plan` | start | 19.4 | osm:residential | `[-60.4, 189.4]` |
| `wg32b-west-perimeter` | — | `developer_site_plan` | start | 17.3 | wg32b-north-cross-street | `[-304.5, 381.7]` |
| `wg31b-larch-drive` | Larch Drive | `developer_site_plan` | start | 16.4 | wg31b-court-302-305 | `[-209.6, 215.3]` |
| `v32-brookside-road` | Brookside Road | `v3-vistry-parcel32-archives-2025` | start | 15.8 | Fisherswood Road | `[-340.3, -597.1]` |
| `gv-pd-4` | — | `v3-tilia-hopkins-greenway-view-2025` | start | 15.2 | gv-sw-frontage | `[-504.5, 303.2]` |
| `tw2-sage-west` | Sage Road | `v3-taylor-wimpey-ph2` | end | 14.0 | rg-north-loop | `[-349.6, -464.1]` |
| `wg31b-hazel-road` | Hazel Road | `developer_site_plan` | start | 13.4 | osm:residential | `[-265.6, 256.9]` |
| `tc-boulevard` | Town Centre Boulevard (Proposed) | `developer_site_plan` | start | 13.2 | osm:tertiary | `[-466.0, -125.4]` |
| `wg31b-parking-467-473` | — | `developer_site_plan` | end | 12.6 | wg31b-hazel-road | `[-185.0, 325.9]` |
| `gv-se-exit` | — | `v3-tilia-hopkins-greenway-view-2025` | end | 12.5 | Four Acre Drive | `[-472.2, 339.1]` |
| `v32-oregano-way` | Oregano Way | `v3-vistry-parcel32-archives-2025` | end | 12.4 | tw2-mahogany-loop | `[-371.3, -581.9]` |
| `tc-service-loop` | — | `developer_site_plan` | end | 11.9 | tc-boulevard | `[-249.0, -48.2]` |
| `wg31b-parking-385-390` | — | `developer_site_plan` | start | 11.9 | wg31b-larch-drive | `[-151.6, 264.0]` |
| `wg31b-parking-460-464` | — | `developer_site_plan` | start | 11.2 | Rowan Road | `[-289.9, 279.5]` |
| `gv-pd-2` | — | `v3-tilia-hopkins-greenway-view-2025` | end | 10.6 | gv-cross-cgs-s | `[-541.4, 102.3]` |
| `rg-ph2-west` | — | `v3-abbey-royal-gardens-svg` | start | 10.4 | Mead View | `[-564.4, -449.2]` |

## (b) Developer / Masterplan Endpoints 2.5–10 m

| Road ID | Name | Site Plan | Endpoint | Gap (m) | Nearest Active Road | XZ |
| --- | --- | --- | --- | ---: | --- | --- |
| `gv-pd-4` | — | `v3-tilia-hopkins-greenway-view-2025` | end | 9.8 | gv-sw-frontage | `[-480.6, 314.5]` |
| `wg32b-court-588-619` | — | `developer_site_plan` | end | 9.7 | wg32b-court-603-611 | `[-158.8, 439.6]` |
| `wg32b-south-loop` | — | `developer_site_plan` | end | 8.9 | wg32b-east-park-road | `[-48.2, 397.5]` |
| `wg32b-mews-loop-west` | — | `developer_site_plan` | start | 8.8 | wg32b-middle-cross | `[-245.0, 417.4]` |
| `gv-pd-1` | — | `v3-tilia-hopkins-greenway-view-2025` | start | 8.7 | gv-north-loop | `[-707.7, 98.5]` |
| `gv-pd-5` | — | `v3-tilia-hopkins-greenway-view-2025` | end | 8.3 | gv-sw-frontage | `[-444.8, 293.6]` |
| `mp25-station-approach` | Station Approach (Planned 2030) | `masterplan_2025` | end | 8.3 | osm:tertiary | `[-797.3, -294.8]` |
| `mp25-station-approach` | Station Approach (Planned 2030) | `masterplan_2025` | start | 8.3 | osm:tertiary | `[-797.3, -294.8]` |
| `rg-north-loop` | Royal Gardens North Loop | `v3-abbey-royal-gardens-svg` | start | 8.0 | Mead View | `[-530.3, -419.5]` |
| `bm-beeston-way` | Beeston Way | `developer_site_plan` | end | 7.9 | Meadow Road | `[-887.7, -127.3]` |
| `gv-pd-5` | — | `v3-tilia-hopkins-greenway-view-2025` | start | 7.7 | gv-sw-frontage | `[-462.1, 312.8]` |
| `wg32b-court-603-611` | — | `developer_site_plan` | end | 7.5 | wg32b-court-588-619 | `[-168.0, 436.4]` |
| `wg32b-court-south-25-37` | — | `developer_site_plan` | start | 7.5 | wg32b-south-loop | `[-175.3, 469.7]` |
| `wg32b-mews-loop-west` | — | `developer_site_plan` | end | 5.6 | wg32b-middle-cross | `[-219.4, 474.7]` |
| `wg32b-middle-cross` | — | `developer_site_plan` | end | 5.6 | wg32b-south-loop | `[-219.9, 480.6]` |
| `bm-middleham-road` | Middleham Road | `developer_site_plan` | start | 4.7 | Meadow Road | `[-870.9, 60.5]` |
| `wg31b-court-302-305` | — | `developer_site_plan` | end | 4.7 | Rowan Road | `[-136.8, 209.4]` |
| `wg32b-park-south-spur` | — | `developer_site_plan` | end | 4.6 | wg32b-alder-street | `[-128.2, 413.0]` |
| `wg31b-parking-467-473` | — | `developer_site_plan` | start | 4.4 | wg31b-hazel-road | `[-182.6, 318.0]` |
| `rg-north-loop` | Royal Gardens North Loop | `v3-abbey-royal-gardens-svg` | end | 4.3 | rg-ph2-west | `[-341.2, -477.6]` |
| `v32-oregano-way` | Oregano Way | `v3-vistry-parcel32-archives-2025` | start | 4.2 | v32-sorrel-lane | `[-497.0, -568.3]` |
| `v32-thyme-walk` | Thyme Walk | `v3-vistry-parcel32-archives-2025` | end | 4.0 | rg-ph2-west | `[-362.0, -539.1]` |
| `wg32b-mews-loop-east` | — | `developer_site_plan` | end | 4.0 | wg32b-south-loop | `[-134.9, 456.0]` |
| `wg32b-lower-spine` | — | `developer_site_plan` | end | 3.9 | wg32b-middle-cross | `[-250.5, 407.4]` |
| `wg32b-park-east-parking` | — | `developer_site_plan` | start | 3.8 | wg32b-east-park-road | `[-60.9, 385.5]` |
| `wg32b-north-cross-street` | — | `developer_site_plan` | end | 3.4 | wg32b-west-perimeter | `[-291.3, 392.9]` |
| `gv-cross-south` | — | `v3-tilia-hopkins-greenway-view-2025` | end | 3.2 | gv-sw-frontage | `[-576.5, 285.8]` |
| `v32-chicory-way` | Chicory Way | `v3-vistry-parcel32-archives-2025` | start | 3.1 | v32-lovage-drive | `[-454.4, -503.7]` |
| `gv-pd-1` | — | `v3-tilia-hopkins-greenway-view-2025` | end | 2.9 | gv-north-loop | `[-725.2, 132.9]` |
| `wg31b-court-302-305` | — | `developer_site_plan` | start | 2.9 | wg31b-larch-drive | `[-196.9, 226.3]` |
| `gv-north-loop` | Greenway View North Avenue | `v3-tilia-hopkins-greenway-view-2025` | start | 2.8 | gv-east-spine | `[-538.9, 9.5]` |
| `wg31b-parking-460-464` | — | `developer_site_plan` | end | 2.7 | Rowan Road | `[-271.0, 286.2]` |

## (c) Superseded OSM Roads (hidden in Future Build-out, kept in Present Day)

| Name | Class | Service Subtag | Length (m) | Superseded By | Start XZ |
| --- | --- | --- | ---: | --- | --- |
| — | `construction` | `—` | 64.5 | `developer_site_plan` | `[-881.2, 4.2]` |
| — | `construction` | `—` | 14.3 | `masterplan_2025` | `[-923.6, -159.6]` |
| Mahogany Road | `residential` | `—` | 62.6 | `v3-taylor-wimpey-ph2` | `[-283.6, -561.7]` |
| Sage Road | `residential` | `—` | 60.6 | `v3-taylor-wimpey-ph2` | `[-268.8, -466.7]` |
| — | `service` | `driveway` | 19.9 | `v3-taylor-wimpey-ph2` | `[-274.4, -630.3]` |
| — | `service` | `driveway` | 13.2 | `v3-taylor-wimpey-ph2` | `[-251.7, -565.8]` |
| — | `residential` | `—` | 26.0 | `v3-tilia-hopkins-greenway-view-2025` | `[-522.6, 169.0]` |
| — | `residential` | `—` | 450.5 | `v3-tilia-hopkins-greenway-view-2025` | `[-415.1, 292.7]` |

## (d) Active OSM Roads with 30–60% Overlap (Manual Review)

| Name | Class | Service Subtag | Length (m) | Overlap % | Nearest Plan | Start XZ |
| --- | --- | --- | ---: | ---: | --- | --- |
| — | `residential` | `—` | 12.4 | 57.1% | `v3-tilia-hopkins-greenway-view-2025` | `[-451.6, 210.7]` |
| — | `residential` | `—` | 13.6 | 42.9% | `v3-tilia-hopkins-greenway-view-2025` | `[-510.4, 90.1]` |
| Redwinter Road | `residential` | `—` | 140.4 | 35.7% | `v3-vistry-parcel32-archives-2025` | `[-510.7, -339.3]` |
| Barley Road | `service` | `driveway` | 74.9 | 32.4% | `v3-vistry-parcel32-archives-2025` | `[-470.4, -431.9]` |
| — | `service` | `parking_aisle` | 24.3 | 30.8% | `developer_site_plan` | `[-908.1, -111.1]` |
