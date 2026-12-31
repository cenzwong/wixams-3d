---
name: wixams-plan-alignment
description: Use when tracing Wixams houses, gardens, parking or roads, reconciling developer and council plans, or investigating overlapping plots.
---

# Align one street at a time

Read docs/qa/alignment-batches.md and the current geometry and road topology reports. Pick a contiguous frontage and record the baseline counts. Inspect both sides of the street, including the adjoining sheet and nearby shared blocks. Use public/data/site-plan-inventory.json to identify sources and revisions. Keep unknown revisions null.

## Work in source coordinates

1. Inspect the original sheet under public/site-plans. Record the original image size, crop origin and resize factor. Convert a crop point to original pixels with origin + point / resize factor. Use the actual image dimensions for each sheet.
2. Use scripts/georef_utils.py apply_tf and inv_tf with the corresponding scripts/developer_plans_locked.json transform. The Barratt 2B image is 2048 × 1433 while masterplan_roads.json uses 2520 × 1764 for that sheet. Scale both axes separately. For local registration use distributed controls, reserve other points to measure drift, and report residuals in metres. See the southern and eastern examples in the queue. Do not extrapolate a fit across phases.
   When a higher-accuracy approved layout disagrees with a sales-sheet garden trace, compare the exact plot cells and held-out residuals. Withhold an affected garden until it is retraced from the stronger source; do not move the existing polygon by eye or assume an approved site layout supplies final fence details.
3. Match developer, parcel and plot together. R8 and 2B share numbers 125–131. Treat label anchors separately from roof centres. Check dimensions against the matching house variant and floor plan. A roof is only an indicative footprint. Never infer internal area or title boundaries from it.
   If a listing names only a base house type while dimensioned references distinguish variants, record each reference and its source dimensions, compare the model numerically, and leave the plot-to-variant match unresolved. Do not change a footprint from a cross-development reference alone.
4. For 2B use scripts/realign_barratt_2b.py for roof stations and scripts/build_site_details.py for garden tails and numbered bay sections. Reuse party-wall vertices at both ends. Start each garden on its actual wall, including gable exceptions. Omit unconfirmed private divisions. Share the same coordinates on each side of a fence. Keep original bay numbers and distinguish tandem, transverse and separate bays.
   If independent plot transforms round the same source wall endpoint differently, choose one registered endpoint for both garden rings and assert a zero-gap shared edge in a focused test. A tolerance check alone can hide a small visual seam.
5. For council blocks update the canonical digitised input and corresponding bytes and SHA-256 in data-src/MANIFEST.json. Record source and reasoning. Suppress a duplicate in scripts/apply_unified_layout.py only after matching the source roof and confirming its replacements exist. Keep named neighbouring homes visible.
6. Record new roads in the canonical input. Share exact junction vertices, distinguish parking aisles and through roads, and confirm any dead end on the sheet. For a closed ring, compare its start/end coordinates before counting endpoint flags; identical endpoints are one junction candidate, not two dead ends.

For road topology review, keep every generated endpoint candidate in a separate
register with its gap, nearest road and evidence needed. Leave a candidate
unclassified when approved phase or kerb/layout evidence is absent. Do not
interpret distance alone as a missing connection or snap road geometry to
remove a warning. Regression-check the register against the generated report.
An archived or approved layout may establish that a named road is planned, but
do not use it to change kerbs or classify short gaps when source-to-world fit
and held-out controls are several metres off. Record that plan as layout context
and request matching, independently checked road-edge evidence.

Run the release checks. Inspect the actual gardens and numbered bays remaining after reconciliation. A dropped record can make collision totals look better. Check for crossings, positive-area overlap, wall attachment and duplicated fences. Review carriageway and kerb counts separately. Add regression tests for the street, including incorrectly matched neighbours.

In generated evidence tables, report roof, garden and parking independently.
Derive marked-bay status from numbered driveway records, link the source used
for each claim, and keep an unverified garden boundary unresolved when only
parking evidence improves. Add a report regression for any corrected status.

Examples in Git history include b414e3b for a bend, 80d38d9 for repeated numbers, c6d6a7a for the DWH seam and ddf1bff for shared courts.

## Reproduce the western court inspection

From the repository root run

```sh
python .agents/skills/wixams-plan-alignment/scripts/inspect_frontage.py barratt_31_2b 340 665 555 820
```

Check the resulting full plot IDs, wall endpoints, bay numbers and road vertices against barratt_31_2b.jpg at original resolution. The four bounds are left, top, right and bottom. Pass --raw to investigate withheld candidates. The helper uses bounding-box intersection, so a nearby feature can appear even if its polygon misses the crop. It reads generated data without editing it.

The western aisle branches from the middle street and stops by the flats. Check 573 and 579 for three marked bays each, 578 for one and 632 for two separated bays. Validate 575 against the transverse bay beside 573. Verify all numbered bays survived road reconciliation before interpreting a zero-overlap result.

### Cross-phase checks on Rowan Road

Run the helper on `barratt_31_1b 220 775 595 1060` and `barratt_31_2b 125 320 590 575`. A projected council centroid can land on the wrong side of a street. Invert the original phase transform on the raw record and check the labelled roof on that sheet before replacing any record. In this example 31P1-31 corresponds to 557, 31P2-2 to 564–565 and 31P2-3 to 546. Keep 554–556 grouped unless the internal divisions are supported. Check the bend against the bays between 546 and 556 and preserve the middle street junction.

For 561–562 reuse both party-wall vertices. For 562 follow the two end points of the tandem drive before returning to the rear corner. A diagonal shortcut cuts across its own parking. For 563 check the return elevation separately. Run the Rowan Road regression in tests/norbury-alignment.test.mjs and check the full road and garden reports after rebuilding.

For the opposite corner inspect `barratt_31_1b 615 600 1040 915`. The two 459 bays are behind the house. The drive between 459 and 460 is labelled 460. Check the five front directions for 459–463 as a group, then check the change of direction and both ends of the 464–465 party wall. Preserve the parking return at 463. The faded garden ends near phase 2 are indicative and unsuitable for title or area measurement.

On Larch Drive inspect the blue 378–380 roofs on the 1B sheet at crop 1090,470 with 200% zoom. Trace the two labelled bays per home and follow the rear edges. Remove sub-0.5 m duplicate corner segments when rounding the traced coordinates. Confirm attached gardens and bay counts with the Larch Drive regression.

### East Larch inspection

The shared blue roof labelled 381–382 on the 1B sheet uses a separate trace. Inspect the crop at 1310,560, 245 × 190 pixels, enlarged 300%. Parking is on opposite sides of the roof. Before publishing, check both roof endpoints against the visible corners and test both drives against neighbouring 380. Use trace_larch_east in scripts/build_site_details.py. Move the side drives clear of both roof edges and remove sub-0.5 m duplicate corner segments. Check the shared wall and run the garden and parking regressions.

### Visual overlay review

Export an SVG from the repository root before editing a difficult frontage.

```sh
python .agents/skills/wixams-plan-alignment/scripts/preview_frontage.py barratt_31_1b 1400 275 1530 390 /tmp/larch-review.svg
```

Open the SVG in a browser. Magenta marks published roof outlines, blue marks indicative gardens, orange marks numbered parking and red marks road centrelines. Hover over an outline for its record ID. The crop embeds the original sheet, so it works offline. Inspect the opposite side of the road and adjacent roofs before changing a trace. The source drawing can be schematic and the overlay cannot establish surveyed boundaries.

At Larch 306–307 use the offline overlay on 1B bounds 1420 285 1580 405. The 306 tandem spaces lie between the purple and brown roofs. Trace the visible roof corners directly and keep the parking clear of the neighbouring roof. Run the 306 regression and the full geometry audit. Keep untraced neighbouring gardens unverified.

For 307–309 inspect 1B at original bounds 1490,300 to 1620,460 and the adjoining crop at 1560,310 to 1685,445. The 307 and 308 tandem drives run beside each other behind the houses. Check 309 separately across the next roof gap. Use the shared source transform and test all six labelled bays.

At 303–305 inspect the 1B crop from (1240,245), 210 × 145 px. Plot 304 is the yellow half of the shared roof and 305 the green half. Match the 1B record for 304, as R8 also contains a 304. Extend the shared rear boundary using the same vertex on both gardens. Run the 303–305 regression.

At the 301–302 turn inspect 1B crop (1080,300), 220 × 170 px and the rear crop (1220,405), 100 × 100 px. The green and yellow halves share a wall. The 301 tandem parking is behind the garden, while 302 parking sits beside the roof toward 303. Check the rear path and parking separately.

At plot 300 inspect the rear garden between the pink roof and 303. Use 1B crop (1240,330), 220 × 180 px at 300%. The 299 roof and 300 parking now have separate traces. Avoid treating the roof bounding rectangle as a surveyed footprint.

For the 298–299 south row inspect the 1B crop at (1320,365), 280 × 180 px and parking crop at (1350,490), 160 × 105 px. Trace the side-by-side bays below the roof edges. Check the neighbouring roof before accepting the rear garden. Run the 298–299 regression.

For the yellow and blue shared roofs at 294–297 inspect 1B bounds (1460,465) to (1650,595). Parking is side-by-side, with two labels per plot. Use the separate parking crop at (1460,540), 150 × 90 px. Match 294–295 to the 31B IDs and keep the R8 records separate. Review the 298–297 garden seam before accepting the trace.

For 290 inspect 1B crop (1570,340), 220 × 210 px. Match the 31B record and verify parking against the roof. The next blue roof needs independent identification before tracing. A trial 291 trace placed the garden inside the 292 footprint, so it was withdrawn.

At 289–290 compare the 1B crop (1570,340), 220 × 210 px with council phase 1 crop (1180,470), 160 × 120 px. Council block 31P1-15 corresponds to the labelled 289 roof. Retain the 31B-289 retail record when suppressing the duplicate. Check both 290 bays survive reconciliation. The next blue roof remains unclassified pending a clear plot match.

At 300 inspect the parking crop at (1240,460), 110 × 100 px. The spaces are side-by-side. Keep the traced bays clear of the L-shaped roof's bounding rectangle and run the 300 regression.

At 291–293 inspect 1B crop (1590,475), 180 × 185 px. The blue roof has two halves separated by the transverse ridge. The green roof is 293. Use the same rear boundary vertex for 291 and 292. Check the three pairs of side-by-side bays and the 31B IDs before running the regression.

At 289 inspect 1B crop (1710,350), 140 × 140 px. The roof has a projecting wing. Its rectangular model remains indicative. Trace the main wall and two adjacent bays, and check against 290 before publishing.

At 377 inspect 1B crop (1110,510), 160 × 160 px. The pink roof and its two bays sit above the blue 378 roof. Check the L-shaped roof return before placing the parking. Run the 377 regression.

At Hazel 401–402 inspect 1B bounds (970,580) to (1250,780). Trace 401 separately. The 402 garden and parking require a fresh check against the neighbouring blue roof before publishing.

For Hazel 398–400 inspect 1B bounds (1120,665), 240 × 165 px and the parking crop (1160,780), 155 × 85 px. The blue roof is divided between 398 and 399. Reuse the shared garden edge and check each pair of side-by-side bays.

For Hazel 403 and 405 inspect 1B crop (970,610), 135 × 130 px at 400%.
The blue roof is split at the transverse line. Trace each labelled pair of bays
on the street side and reuse the shared rear edge. Garden boundaries remain
indicative. Plot 402 has a projecting wing and needs a separate trace against
the blue roof before its footprint is changed. Run the Hazel regression and
the geometry audit after regeneration.

For Hazel 402 inspect crop (970,610), 240 × 220 px at 300%. Trace the
pink roof's main envelope and label its projecting wing as indicative.
For 404 inspect crop (1030,410), 160 × 140 px at 400%. Check the two
parking labels between 404 and 409 against both footprints. The north
roof outlines 406–409 have been aligned on the 875,415 crop at 400%.
Their garden and parking traces still need separate review. Do not force
a bay into a neighbouring footprint to make the coverage count rise.

For the R8/R9 east frontage inspect the sales sheet crop (1550,140) at
400%, and the crop (1730,150) at 600%. Plot labels sit in gardens and
parking labels are arranged in adjacent columns. Keep R8 IDs distinct
from 1B IDs when numbers repeat. Trace the party wall once for 124–125
and 126–127. Plot 123 has an L-shaped roof, so its current rectangular
envelope remains indicative. Only publish a bay when its labelled column
clears both neighbouring footprints. Check the independent geometry
audit and regenerate the queue.

For R8 124 and 126, check the individual parking columns against the
neighbouring garages as well as the roofs. The 126 rear boundary must stop
before the garage footprints. A source-labelled bay and a clear polygon are
both required for the linked trace queue. Run the R8 regression after changes.

For R8 127–129 use the 600% crop at (1600,200). The two
parking columns between the orange roofs serve 127 and 128 separately.
Trace 129 on the opposite side of the lower roof. Check the 126/127
garden seam for overlaps. Keep the garden bounds indicative.

For R8 130 inspect the Bellflower Road end house on the crop at
(1580,260), 500%. The two numbered spaces sit beyond the lawn near the
garage. Trace the yellow roof envelope and keep the lawn clear of the
parking. Check the neighbouring 129 bay after changing the roof.

For R8 131–133 inspect crop (1650,245), 190 × 190 px at 500%.
The 132 roof and parking have a linked trace. Trial envelopes for 131
and 133 crossed mapped roads, so their roof changes were withdrawn.
Review the L-shaped 131 roof and the service lane beside 133 separately.

### Garden review evidence

Run `python3 scripts/qa_garden_overlays.py` after data regeneration to
rebuild the corner, terrace and shared-block comparisons at two zooms.
This optional tool requires Pillow. The left panel shows candidates before
filtering, the right shows published indicative geometry. Review the embedded
source and the status labels before treating a boundary as verified.
See docs/qa/garden-overlays/README.md for the comparisons.

For R8/R9 Jasmine Lane, compare the 217–219 Denford roof with
`public/site-plans/barratt_r8_r9.jpg` at original 2048px coordinates.
The shared roof was traced in `scripts/realign_barratt_2b.py`.
Run `node --test tests/r8-roofs.test.mjs` and the geometry audit after edits.
The sales sheet registration is approximate (held-out RMSE 5.14m).
Do not infer legal boundaries or move OSM roads to eliminate a conflict.

After a geometry audit, regenerate the conflict register with
`python3 scripts/build_conflict_register.py`. It lists every detected
overlap and carriageway conflict with source links and evidence requirements.
Use `--check` to verify it. Add a specific review note only after examining
the matching source. Do not treat a raster component ID as a sales plot number.

Raster apartment counts are estimated from component area. Preserve
`unitCountBasis` in published records and show the estimate label in plot
and source-plan views. Use approved schedules for verified unit counts.

For Cromwell Phase 2, the reviewed 27/31 raster envelopes use source
vertices on `taylor_wimpey_cromwell_ph2.jpg`. Apply the same trace in
the zero-nudge audit and test the inverse projection with
`tests/cromwell-roofs.test.mjs`. Component IDs do not certify plot identity.

For Brook Meadows, the reviewed pink block excludes the adjacent yellow
roof. Reproduce the source trace in `trace_brook_meadows_block` and run
`tests/brook-meadows-roof.test.mjs`. Its raster ID does not identify a sales plot.

For Parcel 31 Phase 2, reviewed roof contours live in
`data-src/digitised/parcel31_ph2_reviewed_roofs.json` in original image pixels.
They follow the terracotta fill rather than the enclosing rectangle.
Run `tests/parcel31-roofs.test.mjs` after changing them. The IDs refer to model
records and do not establish legal boundaries. The zero-nudge audit must apply
the same trace to the raw DWH records.

Cromwell Phase 2 component 36 spans two separate roofs. The trace publishes
two parts with the same total estimated unit count. Confirm the approved
unit schedule before treating either part as a verified plot.

For R8 Plot 131, use the original 2048px sales sheet to trace the L-shaped
roof in `realign_barratt_2b.py` and the lawn and numbered bays in
`build_site_details.py`. The adjacent small building is excluded from the
lawn. Keep the road warning until the OSM centreline and kerb are reconciled.

R8 Plots 133 and 134 use separate source-sheet roof and lawn traces.
The existing OSM match for 133 extended into parking. Keep the adjacent
garage outside the lawn and share the 134 rear roof edge with its garden.
Only one clearly located bay per plot is published in this batch.

For R8 135–137, trace the southern Bellflower Road frontage separately.
The garden polygons cover the identifiable lawn only. Do not publish parking
bays until their labels and edges can be matched without intersecting roofs.
The source-sheet trace supersedes the earlier OSM match for geometry, and
construction status remains unknown pending independent plot evidence.

The review queue distinguishes linked traces, garden-only records,
shared or non-residential review, and unreviewed records. A shared review
entry still needs source verification. R8 138 has a roof and one bay
trace. Its private garden remains unverified.

R8 139–140 share the traced roof edge. Keep the two lawns separate
and exclude the adjacent garage footprints from the visible garden polygons.

The R8 141–144 pairs follow shared roof edges on the sales sheet.
The indicative lawns exclude neighbouring roofs and garages. Parking
boundaries remain to be checked separately.

R8 145–153 use the original sheet for individual roof and lawn traces.
Review adjacent OSM matches before accepting the lawn; 152 and 153 still
have nominal OSM road-corridor warnings. Parking is unverified in this batch.

R8 154 and 156 use the sales-sheet roof outlines. The 156 lawn is removed by the building clearance filter. The 154 lawn remains
withheld after a building conflict; inspect adjacent footprints before
publishing. Plot 155 is labelled on the sheet but lacks a matching home
record. Do not create a home from the label alone. The 154 nominal OSM road
warning requires a surveyed kerb before changing the road.

R8 west row 157–161 uses source-traced roofs. Only lawn 160 passes the
current display checks. Lawns 157–159 and 161 remain withheld for building
conflicts. Reconcile adjacent OSM buildings against independent evidence
before releasing these lawns. Do not move the road to clear a warning.

The R8 corner at 162–163 follows a bent shared roof on the sales sheet.
The split is indicative. Lawn 162 passes display checks, while 163 remains
withheld for a building conflict. Obtain a dimensioned plan before treating
the party edge as a surveyed boundary.

R8 south row 164–170 now uses the original sales-sheet roof traces.
Only lawn 167 passes clearance. The others remain withheld for building
conflicts. Five new nominal road warnings remain open. Tracing 167 also
resolves the previous 166/167 overlap. Check surveyed road edges and
adjacent building provenance before changing the remaining conflicts.

R8 185, 186 and 188 use the sales sheet. The two halves of the brown roof
share an edge and their lawns remain separate. Three additional nominal road
warnings require kerb evidence. None of these traces establishes legal title.

R8 189–192 now follow the source roofs. The 191/192 overlap is resolved.
Lawn 189 remains withheld for road clearance. Lawns 190–192 pass display
checks. The nominal road warning count is 40 pending kerb verification.

R8 195–202 use the sales-sheet roof outlines. The 201/202 overlap is
resolved. Lawn 196 remains withheld for building clearance. The nominal
road warning count is 41. Review the source and road edges independently.

R8 193 follows the sales-sheet roof and lawn. The 194 label is visible on
the sheet but has no corresponding home record. Keep it unmodelled until
its identity is verified. Do not assume every printed label is a home.

R8 204 follows the corner roof on the sales sheet. Its candidate garden
is removed by building clearance, and the road warning remains open.
Check adjacent geometry before publishing the garden.

The withheld-garden regression test checks each conflict against the
generated alignment review queue. Keep per-frontage tests for specific
geometry decisions. This avoids coupling an unrelated frontage test to
the changing global list of withheld records. Run the same tests in CI
before treating a local pass as deployment evidence.

SVG map clicks, budget results and the Plot 476 shortcut now resolve through
the same plot navigation path. Legacy place=476 links remain supported.
Check the URL, breadcrumb and selected plot together when testing Back.
The TW2-36 label occurs on two spatially separate apartment roofs. Retain
their distinct IDs and estimated unit counts until the plot identities are
verified. The plot identity test checks uniqueness across both datasets.

R8 208–210 follow the sales-sheet roofs. All three candidate lawns remain
withheld for road clearance. The nominal OSM service-road corridor intersects
208 and 209; check surveyed kerbs before changing that road. Source traces
remain illustrative and do not establish construction status.

R8 214–216 use the source roof and lawn outlines. The orange pair shares
a roof edge. The sheet labels 211 and 212, but the current home inventory
has no matching records. Leave those identities unresolved pending evidence.

R8 217–219 retain the traced terrace roof and use separate source lawns.
Replace inferred GDN-1220 with the reviewed 217 trace. Adjacent lawn
vertices share the same transform. Parking remains unverified.

R8 222–225 use distinct source roofs and lawns. Shared lawn edges are
transformed from the same source vertices to avoid sliver overlaps.
The 224/225 roof overlap is resolved. Four additional nominal road warnings
remain open, giving 45 total. Verify kerbs independently.

R8 236–243 use source roof traces with shared edges for the semi-detached
pairs. Gardens 237 and 242 remain withheld for building clearance, and 243
for road clearance. The 240/242 and 241/243 overlaps are resolved. There are
46 nominal road warnings. R8-prefixed IDs must retain their original identity.

R8 244–247 retain separate source roofs. The 244 lawn starts beyond the
neighbouring 242 boundary. The 245 lawn remains withheld for building
clearance. The nominal road warning count is 49 pending kerb verification.

The 244 trace removes the sliver overlap with 242. Lawn 242 now passes
display checks. Its earlier withheld status has been superseded.

R8 265–271 use the source roof and lawn outlines. The 267–269 terrace
shares source vertices. Lawn 265 is withheld for building clearance and
271 for road clearance. There are 50 nominal carriageway warnings.
The R8 image also labels 249–253, but the live R8 inventory ends at 247
in this area. The same numbers belong to distinct 3.1 (2B) records.
Do not associate those records with the R8 sheet without parcel evidence.

R8 272–273 retain distinct source roofs and lawns. Labels 274–276 are
visible on the sheet but have no corresponding R8 inventory records in this
area. Do not reuse 3.1 (2B) records for them. Nominal road warnings are 52.

R8 287–295 use the northern sheet roof and lawn outlines. Preserve
the paired edges of 290/291, 292/293 and 294/295. Clip lawn 287
to the visible roof corner to avoid a neighbouring building conflict.
Nominal carriageway warnings remain 52. Sheet edges and legal boundaries
remain illustrative; these traces do not establish construction status.

R8 234, 235 and 333 follow the visible roof outlines, including the
angled 333 entrance and the 235 roof projection. Lawn 234 remains
withheld after the building edge correction because of road clearance.
There are 54 nominal carriageway warnings. Source sheet traces remain
indicative and do not establish legal boundaries.

The northern R8 courts at 287–295 and 338 have two numbered bays each.
Trace the printed bay boundaries separately from the roofs. Plot 338's
previous OSM match included the 295 parking court, so its roof now follows
the source sheet. The 338 garden is illustrative. No legal or occupancy
conclusion follows from these traces.

Northern R8 numbered bays at 287–295 and 338 are traced from the sales
sheet. Bays 287–289 intersect the current Rosemary Lane road model and
remain withheld. The published metadata records numbered bay road conflicts
by plot and bay. Check the road kerbs before releasing these bays.

The R8 sheet shows Rosemary Lane's north court at source pixels
(1220,195), (1288,190), (1407,185). Align the shared OSM junction and
south arm to the local sheet centreline. This releases the 287–289 bays
previously withheld against the old road. Trace adjacent 328, 329, 334,
335 and 336 roofs to avoid relying on misassigned OSM envelopes.
The nominal carriageway warning count is 55, including 329. Lawn 328
remains withheld for road clearance. Verify kerbs before treating this
local alignment as surveyed geometry.

The southern R8 court at 265–273 uses the numbered parking spaces on
the source sheet. Preserve tandem and side-by-side layouts. The second
spaces at 272 and 273 remain withheld against Rosemary Lane. The
268 boundary is inset one source pixel to avoid the adjacent roof.

Trace the two numbered spaces at 234 and the angled pair at 333.
Keep the 333 bays above its roof edge. Plot 235 parking remains unverified
until its individual numbered spaces can be distinguished.

R8 244–246 have two tandem spaces each. Plot 247 has a side-by-side
pair, with bay 2 withheld against Daffodil Drive pending kerb verification.

R8 236–242 have paired spaces along Magnolia Way. Follow each source
roof edge and retain the common bay divider. The unnumbered visitor
space beside 243 is excluded from private parking.

R8 214–219 use the printed bay numbers. The rear court rows for
218, 217 and 219 are ordered north to south. Keep their identities
separate from the adjoining lawns.

At the Magnolia Way turn, 222–225 have angled pairs. Bay 2 for each
intersects the current road model and stays withheld. Verify the kerbs
against the source before releasing those spaces.

R8 208–210 use the two marked western spaces per plot. Keep the
parking edges clear of the neighbouring roof outlines.

Plot 206 has two marked spaces beside the western access. The apparent
207 parking pair overlaps the adjacent roof when traced. Leave it
unassigned until the roof and bay edges can be checked on a clearer sheet.

R8 198–202 have paired spaces along the northern side of the western
court. Preserve the source divider and leave a small gap to roof edges.

R8 195 and 196 use the two numbered spaces on the source sheet.
The 195 court is distinct from the adjacent 194 spaces.

### Inspect withheld parking

Use `--plot V2-BARRATT-272 --conflicts` to show the selected home's
published geometry and any withheld numbered bays. Repeat `--plot` for
multiple homes. Withheld bay metadata has no published polygon and is
not filtered by the source-pixel box. Check the source before releasing
a bay whose road conflict has been resolved.

### Street view transitions

Enter perspective mode before walking from the 2D map. Preserve the
orthographic bounds, zoom, camera transform and map target on exit.
Run the walk-view regression alongside the navigation tests.

For the R8 Bellflower Road parking review, see
`docs/qa/r8-parking-source-review.md` for crop coordinates, row identities
and release checks. Candidate extents are not published polygons.

### Reviewed driveway overlays

Check the OSM road class and the source markings before treating an
access line as a parking conflict. The R8 148, 149 and 152 source-traced
courts may overlay OSM service/driveway lines. Keep the exception restricted
to these plots, retain overlay metadata and test carriageway and building
clearance. Never apply the exception to residential roads or paths.

For a source-traced rear lawn with a thin roof overlap, reuse the
registered wall endpoints where the source shows the lawn meeting the
house. Preserve the traced rear corners and rerun clearance checks.

For stepped rear walls, preserve the footprint corners and emit fences
only on the exposed lawn edges. For side lawns, use the registered wall
as the first edge and retain the source-sheet outer corners. Recheck
roads and neighbouring structures before publishing.

### Hazel Road 406–409

Keep the 1B source transform separate from R8. Trace the stepped 406–407
lawn boundary and the numbered 407–409 tandem courts. Check the narrow
roof gaps against both adjoining footprints. Use a unique trace function
name and verify each trace is called once.

Trace the two 406 marks individually. A single quadrilateral spanning
both crosses the neighbouring 402 roof. Check outbuildings and source
edges when tracing the 408–409 lawns.

### Source-reviewed blocks and reference areas

Classify a source-identified shared block separately from individual
homes. Record parking-only plots when the source has marked spaces
and no identifiable private lawn. Keep reference design areas opt-in
and distinct from verified unit areas. Check the developer, type,
storeys and plan before extending a reference to another plot.

Use stable site-plan IDs for the budget parcel selector. Both map
renderers share the budget panel and filtering function. Test duplicate
display names and inclusive £/ft² limits.

### Visual review

For live navigation and walk reviews, record the exact route, viewport,
renderer, browser and device. Confirm the renderer actually mounted before
treating a screen recording as WebGL evidence. If the page falls back, inspect
browser console warnings for a WebGL context creation error, capture the
reported GPU status, and label the result as an SVG fallback review. Do not
infer that the production 3D path is broken from a sandbox that reports its
GPU as disabled.

A Chromium SwiftShader run can verify that the WebGL code path mounts and
supports a responsive smoke check. Record it as software rendering, and keep
its frame timings separate from GPU or physical-device performance. For a
walk smoke check, verify the HUD start location, exit restoration, and browser
errors at each target viewport.

Regenerate the local comparison with `python3 scripts/build_alignment_overlays.py`.
Inspect both zoom levels in `docs/qa/alignment-overlays.html` via a local HTTP
server. Compare the source and overlay at identical crops. Withheld boundaries
are omitted. Check corner, terrace and shared-roof cases after geometry edits.

For the Magnolia Way 234–235 court, trace the two printed 235 bays north
of the 234 row. Keep the shared row edge and bay dividers consistent.

For the northern R8 court, separate the 336 column from the neighbouring
337 marks. Plot 335 has one identifiable marked bay west of the yellow roof.

For the angled R8 337 roof, compare the source roof and both parking columns.
Keep previous OSM evidence separate when replacing a footprint with a
schematic trace. Update geometry classifications and source summary counts.

### Display reviewed private outlines

Validate private outlines in the shared data loader. Require a plot ID,
source sheet and valid coordinates. Match each boundary to a unique exposed
edge of a reviewed garden. Walk collisions consume the same loaded data.
For R8 337, resolve the overlap with nearby OSM way 1501405668 before
publishing a garden boundary.

For the 319–322 row, trace the paired roofs and numbered spaces separately.
Keep the 319 marks withheld while they intersect OSM way 1502853458.
Do not assign the intervening V spaces to private plots.

For R8 330–332, trace the paired roof divider and the numbered parking
strips independently. Check the neighbouring 333 lawn against the outer
edge of the 332 bays. Keep OSM matches as references and verify the
regenerated geometry before publishing.

For 319–322 and 330–332, start each lawn at the registered roof edge.
Omit fences along the house wall and check the remaining outline against
roads, numbered bays and neighbouring roofs. Treat these as indicative lawns.

### Home type resources

Regenerate the resource coverage report with the data pipeline. Keep
publisher links scoped to developer and plan. Generic planning labels do
not establish a house type. Check bedroom counts and variants before
adding a link. Keep matching-plot navigation available without a resource.

For the Rosemary Lane south arm, insert the source waypoints immediately
before the shared north junction. Test their order and the road graph.
A lower collision count does not establish survey accuracy.

For the Rosemary Lane straight, compare the asphalt centre at several
source pixels. Move shared junctions on every incident road. Recheck
numbered bays and update conflict tests only after regeneration.

For Magnolia Way, review the curved road and its Jasmine Lane approach
against the source sheet. Adjust shared nodes together and recheck bay
and lawn conflicts after regeneration. Keep unresolved outlines withheld.

For the Orchid Way court, compare the local asphalt centre against the
185–193 roofs. Preserve the road transition beyond the source extent
as approximate. Regenerate the bay conflicts and retain unresolved cases.

For Daffodil Drive, trace the bend at 245–247 and move the shared junctions.
After all numbered bay road conflicts are resolved, use a small fixture to
test conflict formatting and keep live checks for the published bays.

Trace the access lane behind 164–167 along the source carriageway.
Keep the shared east junction connected and audit the roof clearance.

For the Sunflower Road corner, compare the asphalt around 154 and 170.
Move the shared corner nodes and recheck lawn visibility after regeneration.

For the Bellflower turning court, review the asphalt around 131 and 135.
Check the approach and the shared turning nodes against the sales sheet.

Align Primrose Drive below the 243 frontage. Preserve the Daffodil
junction and recheck the 243 lawn against the adjusted carriageway.

For Brook Meadows Meadow Road, trace the approved asphalt centre against the source sheet. Move shared nodes together and retain the local road name as indicative. Recheck plots 4, 7 and 12 and graph connectivity.

For the Orchid east-west court below 190–193, trace the brown strip on the sales sheet. Check the local centreline and retain shallow residual clearance warnings until a surveyed kerb is available.

For Magnolia Way beside 204, check the asphalt centre around the corner against the sales sheet. Move the shared corner nodes together and regenerate the indicative lawn. Retain the audit of residual road width conflicts.

For the Magnolia 204 corner, add source-backed bends along the asphalt instead of a straight chord across the lawn. Check both shared junctions and the regenerated road clearance.

For R8 152–153, trace the brown access strip outside the grey parking bays. Recheck driveway overlays after the road correction and keep the marked bays distinct.

Show per-plan road and roof review flags in the source inspector using the generated audit. Link the conflict register and explain the limits of model checks.

For Brook Meadows Access Street 3, compare the approved road centre with the 18–19 frontage. Retain the shared connection and use the local source name as indicative.

Maintain the residual evidence note alongside the generated conflict register. Record the source revision and missing evidence for each remaining flag. Do not force a geometric adjustment from an unverified road width or ambiguous roof identity.

For Bellflower 135, compare the L-shaped roof corner with the two
printed bays. Inset the roof-facing edge by a source pixel and retain
the shared divider. At 146, keep the V-marked spaces unassigned.

For R8 207, inspect the angled parking strip between the orange and
purple roofs. Preserve the shared divider and inset edges to clear
both roofs. At 146, distinguish V-marked visitor spaces from plot labels.

For R8 204, trace the eastern tandem strip beside the peach roof.
For the adjacent 205 court, preserve the two columns and four printed
labels separately from 204. Check every ring against the roof edges.

For R8 243, trace both eastern tandem spaces. For 311/312, preserve
the four labels and shared row boundary. Around 313–317, reconcile
roof identities against the sheet before adding further parking.

For the R8 311–317 bend, compare numbered gardens, shared roof edges
and parking labels together. Split the orange 313/314 roof and keep
311/312 parking rows separate. Check narrow strips for raster rounding
collisions and retain uncertainty about legal boundaries.

For the northern R8 bend, register roof and parking edges together.
Trace 304 and 306–318 from the sheet, and distinguish the two columns
at 327/328. Withhold the 327 lower bay and 317 garden where the
registered OSM garage conflicts. Inspect the 319 garage conflict
before assigning its spaces. Keep single marked spaces such as 334
separate from paired spaces.

Keep the R8 156–170 candidate gardens withheld wherever they intersect OSM
garages 1502853441–1502853446. A sales-plan lawn and an OSM `building=garage`
tag do not establish that garage’s plot assignment or the private boundary.
Obtain a plot/garage schedule or surveyed landscape plan before moving these
edges; do not clear the conflict by shrinking the lawn around the mapped roof.

For Abbey Royal Gardens, inspect the source layers visually before
classifying landmark-plots. These polygons describe whole plots.
Keep them flat and selectable until roof and lawn outlines can be
verified separately. Adjacency alone cannot establish ownership.

For Cromwell Phase 1, use the sales sheet to distinguish source labels
124, 139, 140 and 150 from synthetic raster component IDs. Trace the visible
green enclosure and each numbered bay separately. The small blue roof
beside 139 is treated as an ancillary building with indicative height.
Check the purple 140 roof and retain the original source trace in the
digitised data manifest. Run the full data, test and build checks after
regeneration. Keep wall lines and legal boundaries unverified.

For the Cromwell west row, trace 148 and 149 as separate roofs and
enclosures. The two bays labelled 149 are distinct from visitor spaces.
Leave 148 parking unassigned until its placement is confirmed.

For Cromwell 142–147, trace the slanted pink roofs and green enclosures
on the Phase 1 sheet. Follow the step around the two 145 bays rather
than extending a straight garden edge through the parking court.

For Cromwell 151–153, replace the merged raster envelope with the three
visible yellow roofs. Match the northern labelled parking pairs for
151 and 153 and the southern pair for 152. Keep tenure and wall lines
unverified until a plot schedule is available.

For Cromwell 154–159, split the merged source envelopes into the
individual roofs. Trace the western green areas and preserve the
transverse parking pairs at 156 and 159. Exclude V-marked spaces.

For Cromwell 160–162, split the source envelope and distinguish the
162 transverse bays from the 139 bays immediately south of them.
Visitor spaces east of 162 remain unassigned.

For Cromwell 125–127, keep the three yellow roofs separate. The six
numbered bays lie across the path from the gardens. Preserve the
printed pairs and leave roadside visitor spaces unassigned.

For Cromwell 128–130, trace the separate yellow roofs and the two bays
per label. The 128 and 129 bays are across the path. Follow the step
in the 130 garden around the 129 parking court.

For Cromwell 131–132 and 134–135, split the beige roofs and follow
the green boundaries around the neighbouring court. Link the two
printed 131 bays. Leave ambiguous arrow-marked parking unassigned.

For Cromwell 105–107, split the paired pink roofs and trace the brown
105 roof. Reuse the ancillary roof edges at 106 and 105 when tracing
the gardens. Keep the 105 bay pair separate from 104.

For Cromwell 101–104, trace the southern roofs and the labelled 102/103
parking. Keep the red sales boundary separate from garden boundaries.
Follow the adjacent mapped roof at 104 and leave 101/102 gardens untraced.

For Cromwell 117–123, split the source roof envelopes into seven plots
and follow the visible green enclosures. Leave parking unassigned until
the numbered bays can be matched without overlapping mapped buildings.

The Phase 1 source crops at (215, 1170)–(300, 1250) and
(320, 1190)–(370, 1260) show two marked spaces each for 118–121. The
remote court at (350, 1080)–(520, 1220) shows two each for 122 and 123.
Keep all twelve bay quadrilaterals separate in original source pixels and
link each pair to its printed plot number. Do not extrapolate that match
to 117; inspect its own numbered markings and nearby roofs first. These
sales-sheet traces remain indicative and do not establish title or
exclusive allocation. Inset the roof-facing edge if registered footprints
create a collision, and rerun the collision check.

For Cromwell 108–116, the sheet labels a shared L-shaped roof.
Trace the outside as a single block. Keep unit divisions and parking
ownership unassigned until the schedule can be verified.

For Barratt 475–476, test the curved corner and two numbered 475 spaces
independently from the indicative garden boundary. If the two rings share a
registered wall endpoint, reuse that exact point and assert one shared edge;
do not describe this as a verified legal boundary. For R8 319–322, preserve
the six numbered bays shown for 320–322. A nearby OSM garage tag or footprint
does not assign the two 319 marks; require a first-party plot schedule and
keep them unassigned until one is available.

For conflicting registrations, report the residual from plan-image agreement
separately from the residual at independent ground controls. Keep the current
transform when the candidate only improves sheet alignment but worsens ground
error. Use independently identified landmarks on both sides of a seam, split
fit and holdout controls before fitting, and report metre-based holdout RMSE
and worst error. A denser image match set is not a substitute for independent
ground control.

For road conflicts, distinguish carriageway overlap from kerb-only contact and
record the measured depth, road/plot IDs and source revision for each flag.
Do not snap a plan endpoint to the nearest road based on distance alone. Check
whether ring endpoints are identical before counting dead ends, then use an
approved kerb or phased layout to classify legitimate access, future links and
confirmed gaps. Preserve the connectivity regression after any road change.

For Cromwell 133, trace the yellow roof separately from gardens 132 and
134. The nearby arrow labels do not establish exact bay ownership.
Replace the old BLDG-24 raster envelope when adding plot 133. Keeping
both creates a duplicate roof and fails overlap review.

## Cromwell Phase 1 unmatched raster roofs

Before relabelling historical `V3-TW1-BLDG-*` records, inverse-project the exact footprint through `taylor_wimpey_ph1` and inspect the same crop on `public/site-plans/taylor_wimpey_cromwell_ph1.jpg`. The 19 crop falls in the affordable/shared-ownership block region near printed 117–123; the 34 crop falls beside the printed 114 bay and an orange ancillary-looking roof. Neither pixel proximity nor a roof shape identifies a numbered dwelling or confirms ownership. Keep both source mappings unresolved until a plot schedule or approved plan establishes the identity. Record the source crop and transform used in the QA report.

Apply the same rule to other legacy Cromwell `TW1-*` IDs. Historic component numbers are not printed plot numbers. A footprint that overlays a roof near one or more plot labels is not an identity match by itself. Record the source pixel bounds and registered transform in a review note, leave the old mapping intact when no explicit schedule key exists, and state what source would resolve it. Do not remove the item from the open queue just because its roof was visually inspected.

Use a distinct `review_blocked` queue status when a source review is complete but a specific external drawing or schedule is still required. Keep it separate from `unreviewed`, which means the source classification itself has not been completed. Add regression coverage for both the reason and the set of blocked record IDs.

When an official schedule and the model share a developer or neighbourhood name, do not assume they describe the same revision or map schedule rows to generated plot IDs by number order. Verify the drawing number, phase, revision, plot-number key and a reproducible spatial registration first. Keep marketing “from” prices separate from completed-sales estimates and tenure evidence. Development-level marketing data must not be assigned to individual plots without a schedule-to-model match.

When committee minutes name approved drawing numbers, record the exact title,
revision, application reference and decision date. Minutes establish the
approval context, not the drawing geometry or extent. Retrieve the approved
layout itself and verify its sheet coverage and registration controls before
tracing roofs, roads, gardens or plot-level tenure. If a targeted source search
times out, record the timeout and leave the source marked missing; do not
describe the drawing as unavailable or infer geometry from the minutes.

For Cromwell Phase 1 plots 154–162, use the printed plot labels as independent checks on the green garden cells and numbered bay rectangles. Plots 156, 159 and 162 have transverse pairs south of the roofs; 154, 155, 157, 158, 160 and 161 have east-side pairs. Keep adjacent V-marked spaces out of plot allocations. Do not infer tenure from the `ah/so` annotation by itself. The sheet is an illustrative sales plan with 2.26 m fit RMSE and no independent checkpoints, so preserve indicative garden status and do not describe its lines as surveyed or legal boundaries.

When a separate first-party brochure and a joint-plan sheet disagree, inspect
both sheets at the same plot labels. Use a second sheet's plot/type key to
cross-check identity, but do not treat a marketing layout marked not to scale
as a roof survey. Record fit controls, independent checks and the worst
residual separately, and save the original crop beside the transformed model
overlay. Keep geometry unchanged while the residual is comparable to the
shared-wall or roof-edge discrepancy.

For carriageway QA, label `depthM` as penetration inside the assumed
centreline half-width buffer. It is not building-to-kerb clearance. Pair it
with the road-linework source, nominal width and plot ID, and require approved
kerb or survey evidence before moving a footprint. Keep carriageway hits
separate from kerb-only contacts.
