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

The audit's `depthM` is the amount a footprint boundary falls inside the
assumed road-centreline half-width buffer. It is a modelled contact, not a
surveyed building-to-kerb clearance. The current top hit per plot is:

| Plot | Road source | Nominal width | Buffer overlap depth | Decision |
| --- | --- | ---: | ---: | --- |
| V3-V32-BLDG-29 | Vistry developer plan | 6.8 m | 3.400 m | Hold for matching Vistry and joint-plan revisions at the seam. |
| V3-GW-HOPKINS-28 | Greenway developer plan | 5.5 m | 2.750 m | Hold for plot identity and west-link kerb evidence. |
| V2-BARRATT-31P2-4 | OSM | 5.5 m | 1.367 m | Hold until Rowan Road edge is confirmed as carriageway, access or paving. |
| V2-BARRATT-189 | OSM | 5.5 m | 1.329 m | Hold for Orchid court kerb edge. |
| V3-V32-BLDG-36 | Vistry developer plan | 5.5 m | 0.944 m | Hold for the north-loop seam and matching source revisions. |
| V2-BARRATT-190 | OSM | 5.5 m | 0.530 m | Hold for Orchid court kerb edge. |
| V2-BARRATT-193 | OSM | 5.5 m | 0.523 m | Hold for Magnolia corner kerb and roof check. |

These values rank which cases need review first; none substitutes for an
approved kerb or survey. There are also 41 kerb-only model contacts, which
remain separate from this seven-row list.

## Royal Gardens

The 06253-03 landmark-plots layer contains whole plot boundaries. These are excluded from roof and carriageway checks until separate roof outlines are verified. The former Abbey roof/road flags cannot establish building conflicts.

## Roof review

- V3-GW-HOPKINS-10 / V3-GW-HOPKINS-12 and V3-GW-HOPKINS-10 / V3-GW-HOPKINS-9 require the original roof polygons and plot schedule to resolve the ambiguous unit identities.
- V3-GW-AFF-88 / V3-GW-AFF-91 and V3-GW-AFF-93 / V3-GW-AFF-94 require the original shared block polygons and registration check. Small polygon intersections can reflect raster tracing or shared walls.

### Hopkins plots 9, 10 and 12 secondary-sheet check

Compared the joint Tilia/Hopkins sheet crop with the separate Hopkins Greenway
View brochure. The individual brochure prints plots 9, 10 and 12 and its type
key associates them with The Lynford, The Brundon and The Southorpe. Its
source-to-world transform uses 39 fit controls (0.93 m fit RMSE, 2.98 m maximum
fit residual) and 20 independent checks (0.97 m RMSE, 2.90 m maximum). The
held-out plot-10 check is 2.90 m. Compare the [joint-sheet crop](hopkins-9-10-12-joint-source.jpg),
[joint-sheet overlay](hopkins-9-10-12-joint-overlay.jpg), [individual-plan crop](hopkins-9-10-12-individual-source.jpg)
and [registered footprint overlay](hopkins-9-10-12-individual-overlay.jpg).

This separate brochure supports the printed plot/type labels and helps place
the three illustrative footprints. It does not supply surveyed roof polygons,
and the brochure states that its layout is not to scale. The joint-sheet
registration still places overlapping outlines across different roof forms;
the secondary view also leaves narrow roof-edge differences within its
registration residuals. Keep both 10/9 and 10/12 flags open and do not move or
split the footprints until a matching approved roof drawing or survey control
resolves the shared edges. The separate brochure has no revision identifier
visible in the image.

### Tilia affordable plots 88/91 and 93/94 secondary-sheet check

Compared the [individual Tilia crop](tilia-aff-88-94-individual-source.jpg)
and [registered footprint overlay](tilia-aff-88-94-individual-overlay.jpg).
The plot labels 88, 91, 93 and 94 are visible, and the current polygons land
over the corresponding nearby house/plot cells. The Tilia sheet transform uses
32 fit controls (0.83 m RMSE; 3.02 m maximum) and 16 independent checks
(0.80 m RMSE; 2.91 m maximum). None of the four plot labels is among the
recorded fit or check labels. The small polygon intersections are comparable
to these registration residuals and may reflect party walls or raster edges.
Keep both affordable pairs flagged until original roof polygons or
plot-specific controls establish the shared wall. Do not split or shift the
block from this sales-plan crop alone.



## Reused plot numbers across plan revisions

The same printed number appears in different developer plans and is not a
stable dwelling key. The six samples below have different stable IDs and
sitePlanIds. Their current footprint-centroid separations are hundreds of
metres, so merging these entries by plot number would join different model
locations. None of the pairs has a shared OSM building ID or UPRN in the
current records. These are source-record comparisons, not survey controls.

| Printed number | R8/R9 record | Other plan record | Centroid separation |
| ---: | --- | --- | ---: |
| 245 | `V2-BARRATT-R8-245` | `V2-BARRATT-32B-245` | 679.4 m |
| 246 | `V2-BARRATT-R8-246` | `V2-BARRATT-32B-246` | 686.4 m |
| 247 | `V2-BARRATT-R8-247` | `V2-BARRATT-32B-247` | 696.8 m |
| 217 | `V2-BARRATT-217` | `V2-DWH-31P2-6-P217` | 889.9 m |
| 218 | `V2-BARRATT-218` | `V2-DWH-31P2-6-P218` | 881.1 m |
| 219 | `V2-BARRATT-219` | `V2-DWH-31P2-10-P219` | 889.5 m |

Added `tests/plan-identity.test.mjs` to preserve the six record pairs and
require more than 500 m separation. Keep stable IDs and plan IDs in joins;
plot-number-only merges are unsafe. This sample does not establish one active
representation for every dwelling, resolve the four roof-pair flags, or
replace independent registration controls. No geometry changed. The regression passed in hosted Pages run [542](https://github.com/cenzwong/wixams-3d/actions/runs/53033794916).

## Recheck

Run `npm run data`, `npm test`, `npm run build` and `npm run data:check`. Inspect the matching source in the plan inspector at local zoom. Preserve shared junctions and verify Plot 476 remains connected. Record the source revision, control points, held-out errors and any changed flags. Revisit this note when new evidence arrives.
