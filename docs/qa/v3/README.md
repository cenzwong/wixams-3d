# Source plans review · V3

Base de7fb38. Reproduce with npm ci, npm run data:check, npm run build and npm test.
Open /#cv=source-plans&dim=2d, choose Greenway, Cromwell II or Willow 1B, then switch to 3D. The screenshots are local Chromium SwiftShader smoke checks at 1100 × 730 and a resized 390 × 844 viewport. They cover different viewpoints, so use the generated geometry report and case list for numerical comparisons.

[Original opening view](before.jpg) · [Greenway inspection](finalGreenway.jpg) · [3D](final3D.jpg) · [Mobile](mobile.jpg)

## Data review

- The joint Greenway JPEG and Taylor Wimpey Phase 2 drawing are traced in their own pixel frames. The same locked transforms place the overlays and new centre lines. Hopkins 56–60 use the visible pairs and detached roof on the joint drawing. These are indicative roof extents. No independent survey control was added.
- Carriageway flags fell from 127 to 99. Greenway 25 → 2, Cromwell 26 → 21. The OSM count remains 38. The audit reports the worst intrusion per feature. The case CSV compares this metric by building ID, so a cleared row means the detector no longer flags the building. It does not certify positional accuracy.
- 38 building overlaps remain. Kerb-only flags increased from 38 to 41. The number of plan endpoints over 10 m increased from 6 to 7. Check tw2-north-ave against the adopted highway layout before connecting it across the 10.9 m gap to tw2-mahogany-loop. All plan roads still belong to the main component. Plot 476 reaches Alder Street, Rowan Road and the wider network.
- The canonical landscape file retains all records. The publisher quarantines 95 fence segments, six garden polygons and three trees against revised road corridors. Inspect metadata.roadConflictsBySourceIndex in site-details.json before reinstating individual records. One matched garden is affected.
- Remaining V3 developer hits include Hopkins 28, Tilia 80 and TW2 block 5. Inspect Fisherswood Road and Orchid Way against independently dated as-built evidence before changing OSM. Willow Grove boundaries, parking, road adoption and planning revisions remain unverified.
- The confidence pill now follows the loaded drawing. A small reported RMSE cannot earn a checked badge with fewer than three distinct labelled checks. Neither a badge nor these tests proves the controls were independent.
- Local microbenchmark using 200 swipe updates on one active plan and the 35-sheet inventory, eight batches, upper middle timing, no UI listener or GPU. Before 27.34 ms, after 0.37 ms. This measures geometry updates only. No whole-app frame rate claim.
- Remaining acceptance checks include Safari, device touch, same-camera live deployment comparisons, measured seams, repeat navigation pixel drift and an independent review of the remaining conflicts.
