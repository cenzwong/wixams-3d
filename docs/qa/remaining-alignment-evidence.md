# Remaining alignment evidence

The generated [geometry audit](geometry-audit-report.md) and [conflict register](geometry-conflict-register.md) contain the current detections. These are model flags, not surveyed encroachments. The following review records explain why the remaining flags were retained after the local source-backed road corrections.

## Road review

The planned Station Approach start and end are a closed loop and share the
same scene coordinate, `[-797.3, -294.8]`. The topology report lists each ring
endpoint separately, both 8.3 m from `osm:tertiary`. Treat these as one
possible future junction, not two distinct dead ends. Leave the connection
open for approved kerb and phase evidence; the existing regression checks the
shared coordinate and `closedLoop` classification.

| Model records | Evidence needed before changing geometry |
| --- | --- |
| V3-V32-BLDG-29, V3-V32-BLDG-36 | Compare the Vistry approved layout and Greenway View spine / north-loop drawings at the seam. Separate registrations can disagree. Obtain matching revisions and shared control points before moving either network. |
| V3-GW-HOPKINS-28 | Confirm the roof identity against the original plot schedule and west-link road edge. The joint raster alone does not establish a reliable unit assignment. |
| V2-BARRATT-318 | The matched OSM building is close to Rosemary Lane. Compare the surveyed kerb and the current building outline; the sales sheet and nominal road width cannot establish the remaining clearance. |
| V2-BARRATT-31P2-4 | Check the Rowan Road junction on approved drawing V41009-102-O. The OSM spur crosses the model frontage; confirm whether it represents carriageway, access or paving before clipping it. |
| V2-BARRATT-189, V2-BARRATT-190 | The east-west Orchid court follows the brown strip on the sales sheet. Obtain kerb edges to resolve the shallow residual against the nominal road width. |
| V2-BARRATT-193 | The Magnolia approach has been traced locally. Check the shared corner kerb and the matched roof before adjusting the remaining shallow contact. |

## Royal Gardens

The 06253-03 landmark-plots layer contains whole plot boundaries. These are excluded from roof and carriageway checks until separate roof outlines are verified. The former Abbey roof/road flags cannot establish building conflicts.

## Roof review

- V3-GW-HOPKINS-10 / V3-GW-HOPKINS-12 and V3-GW-HOPKINS-10 / V3-GW-HOPKINS-9 require the original roof polygons and plot schedule to resolve the ambiguous unit identities.
- V3-GW-AFF-88 / V3-GW-AFF-91 and V3-GW-AFF-93 / V3-GW-AFF-94 require the original shared block polygons and registration check. Small polygon intersections can reflect raster tracing or shared walls.

## Recheck

Run `npm run data`, `npm test`, `npm run build` and `npm run data:check`. Inspect the matching source in the plan inspector at local zoom. Preserve shared junctions and verify Plot 476 remains connected. Record the source revision, control points, held-out errors and any changed flags. Revisit this note when new evidence arrives.
