# R8/R9 parking source review

Source: [Barratt R8/R9 sales sheet](../../public/site-plans/barratt_r8_r9.jpg),
2048 × 1015 pixels. Coordinates below refer to the original image, origin
at top left. These are inspection windows, not survey boundaries.

## Bellflower Road, 135–138

- Inspect (1590,410)–(1660,475) at 6× and rotate 45° clockwise.
  The court between the 136 roof and the 135 corner roof has two rows.
  The row adjoining 136 carries 136 twice. The next row carries 135 twice.
  The approximate source extent is (1600,417)–(1648,466).
- Inspect (1540,370)–(1605,430) at 6× and rotate 45° clockwise.
  The adjacent court carries 138 and 137 on separate rows. The approximate
  source extent is (1543,362)–(1590,408). Extend the crop upwards to
  include the full 138 row before tracing it.
- The published data already has one numbered bay for 138. Compare its
  polygon with the source before adding a second. Check the other rows
  against the roof edges and Bellflower Road surface.

## Western frontage, 139–141

- Inspect (1480,420)–(1575,510) at 6×. Above the paired 139/140 roof,
  the two marked spaces carry 139. The court below the roof has a row
  marked 140 and a second row marked 141. The latter belongs to the
  neighbouring frontage, not the 140 roof.
- The upper court is approximately (1499,430)–(1551,457). The lower
  court is approximately (1488,480)–(1535,510). Inspect
  (1460,475)–(1550,545) at 5× to distinguish the rows.
- Use the painted dividers for each pair. Do not infer the plot number
  from the large lawn label or assign both lower rows to 140.

The 139–141 rows have passed the generated-data and collision checks.
The 136–138 pairs and one 135 bay now pass the generated-data checks. The 135 corner is reviewed in the follow-up below. No legal boundary is inferred.

## Bellflower Road bend, 142–145

Inspect (1440,520)–(1515,570) and (1390,565)–(1465,625) at 6×.
The first court has rows marked 142 and 143. The next court has rows
marked 144 and 145. Each row has two spaces. The traced pairs pass the
generated-data collision checks.

## Release checks

These observations identify candidate spaces only. Trace each quadrilateral
in source pixels, transform with `barratt_r8_r9`, and check the matching
R8 plot ID and parcel. Reject overlaps with roofs, other bays, gardens and
road surfaces. If a road conflict remains, retain the withheld metadata.
Run `npm run data`, `npm test`, `npm run data:check` and `npm run build`.
The sales sheet does not establish legal boundaries or construction status.

## Sunflower Road, 146–147

The 146 number labels the lawn. The adjacent spaces carry V markings and remain unassigned to the plot.
The (1455,720)–(1495,761) crop shows the diagonal 147 pair, which
passes the collision checks. Verify the garage identity before changing
the 146 registration.

## Magnolia Way courts, plots 234–244

The paired source/registered view checks all 11 published Barratt plots.
Each retains one indicative garden and two numbered bays (22 total). The
roof, garden and parking traces follow the visible court pattern in the
sales sheet. These remain illustrative outlines; they do not establish legal
garden boundaries or exclusive parking. No geometry changed and the source
sheet revision is unknown.

## Jasmine Lane row, plots 214–219 and 222–224

The paired source/registered view checks nine Barratt R8/R9 model parcels.
Each has one indicative garden and two numbered bays (18 total). The source
sheet also labels nearby 211 and 212 roofs and prints 220/221 parking marks,
but no Barratt R8/R9 records match 211–213 or 220–221. Separate DWH Parcel 3.1
records reuse some of the numbers 217–221 under different site-plan IDs; that
does not crosswalk them to these Barratt marks. Keep the developer records
separate until a plot schedule or independent identity check links them. No
geometry changed and the sales-sheet revision remains unknown.

## Primrose Drive courts, plots 123–131

The paired source/registered view checks the nine model parcels in this row.
Plots 124–131 each retain two numbered bays and one indicative garden (16
bays total). Plot 123 has two small source marks carrying its number, but no
numbered bay or indicative garden is linked in current model data. The
R8/R9 sales-plan fit has 5.92 m RMSE and 5.14 m independent-check RMSE; this
broad registration does not safely settle the plot 123/124 bay association.
Keep the printed marks unassigned and leave the existing 124 traces unchanged
until local independent controls or an approved parking schedule settle the
association. No geometry changed. The sales sheet revision is unknown.

## Bellflower and Sunflower courts, 132–147

The paired context/detail view checks all 16 published plots against the
source plan. Plot 132 has two numbered bays; 133 and 134 have one each;
135–145 and 147 have two each (28 total). Plot 138 has no published indicative
garden, and 146 remains garden-only because its adjacent V-marked visitor
spaces are not assigned to it. The current two-bay count for 138 supersedes
the older one-bay note above. No geometry changed in this count review.

## R8 plots 148–153

Reviewed the six labelled courts against the source plan and registered map
geometry in the [paired context and detail overlay](alignment-overlays.html#r8-courts-148-153).
Each plot retains two numbered bays (12 total). Only plots 148 and 149 have
explicit `numberedBayDrivewayOverlays` entries for both bays; plots 150–153,
including 152, have no such metadata and no numbered-bay road-conflict entries.
The source sheet revision is unknown. Indicative garden traces and parking
marks do not establish legal boundaries or exclusive allocation.


## R8 plots 154 and 156–162

Reviewed plots 154 and 156–162 against the source sheet and registered
geometry in the [paired context and detail overlay](alignment-overlays.html#r8-courts-154-and-156-162).
Each of the eight model plots has two numbered bays (16 total); plot 154 also
has one indicative garden, while the other seven have no published garden
candidate. The source sheet prints parking for plot 155, but plot 155 has no
matching model parcel, so those spaces remain unassigned and are excluded
from the linked-bay total. The 161 roof edge required a shorter trace. The
sales-sheet revision is unknown; no geometry changed in this count review.

## R8 plots 163–170

Reviewed the eight courts against the source plan and registered geometry in
the [paired context and detail overlay](alignment-overlays.html#r8-courts-163-170).
The sheet marks two spaces at each plot, but the lower 163 bay overlaps a
registered structure and remains withheld. The published data retains one
numbered bay for 163 and two each for 164–170 (15 total). No indicative garden
remains published for this group after the registration review; this is not
evidence that private garden limits are absent. The sheet revision is unknown.
No geometry changed in this count review.

## R8 plots 195–202 and 204

Reviewed the nine published parcels against the source sheet and registered
geometry in the [paired context and detail overlay](alignment-overlays.html#r8-courts-195-202-and-204).
Plots 195, 196, 198–202 and 204 each retain two numbered bays (16 total).
Plot 197 retains its indicative garden but no numbered bay because the small
printed parking mark is ambiguous. Plot 203 has no matching model parcel and
is excluded. The sheet revision is unknown; no geometry changed in this count
review.

## R8 candidate lawns, plots 156–170

Reviewed the four-point candidate lawns against `barratt_r8_r9.jpg` and the
registered OSM buildings. Existing indicative lawns for 160, 162 and 167 pass
the building collision check. Candidate lawns for 157–159, 161, 163–166 and
168–170 intersect garage ways 1502853441–1502853446 and remain withheld. Plot
156 has marked parking but no lawn trace. The sales sheet does not associate
these detached garages with numbered plots or show a clear boundary around
them; no lawn edge was moved. Obtain an approved plot/garage schedule or
surveyed landscape plan before assigning these garages or tracing around
them. The existing parking marks remain independent of garden status.

The [approved 2021 R8/R9 layout check](r8-approved-garden-registration.md)
provides a stronger local registration. It shows that the previously visible
sales-sheet lawns for 160, 162 and 167 fall across separate lot cells and
building/garage footprints. Those three traces are now withheld with reason
`registration`; no replacement garden edges were inferred. The approved layout
does not include the separate landscape detail needed to trace final fence
limits.

## R8 plots 185–193

Reviewed the western courts for plotted homes 185, 186 and 188–193; plot 187
is absent from the published plot set. The sales-sheet labels and court rows
are shown beside the registered roof, garden and bay geometry in the
[paired context and detail overlays](alignment-overlays.html#r8-courts-185-186-and-188-193).
The current generated data links two numbered bays for each of the eight
plots (16 total) and has no `numberedBayRoadConflicts` entries for this row.
This contradicts the older note that bay 2 was withheld at 186, 188 and
191–193; that note described an earlier state and is superseded by the current
data check. The sales-sheet revision is unknown, and the broad plan
registration does not establish surveyed kerb clearance or exclusive parking.
No geometry changed in this recheck.

## R8 plot 196 rear lawn

The traced lawn now shares the registered rear wall endpoints. The
previous source-pixel edge crossed the roof by a thin sliver. The rear
corners remain source-sheet estimates.

## R8 wall-aligned lawns

The 154, 237, 245 and 265 lawn outlines now follow their registered
rear or side walls. Plot 154 remains withheld because of a road conflict.
The other three pass clearance checks. Wall edges are excluded from
the 154 fence segments. The outlines remain indicative.

## Barratt 1B Hazel Road, 406–409

Traced the 406–407 lawns against the rear walls and the two labelled
parking spaces at 407–409. The 407 court was inset to clear both roofs.
The 406 parking marks and 408–409 lawns remain for separate review.

## Hazel Road 406–409 follow-up

The 408–409 lawns follow the registered rear walls and source-sheet
outer edges. Plot 406 has two separate parking marks beside 402; tracing
them individually avoids crossing its roof. All four lawns and parking
pairs pass the display checks.

## Bellflower 135 and Sunflower 146

The 135 roof's north-west corner follows the L-shaped source outline.
The two printed 135 spaces sit beside that edge. Inset the roof-facing
parking edge by a source pixel and retain the shared divider.

At 146 the large number labels the lawn. The adjacent road-side spaces
are marked V on the sales sheet. They cannot be assigned as private
146 parking from this sheet. OSM garage 1502853447 remains a separate
identity check.

## R8 207 follow-up

The two 207 labels sit between the orange and purple roofs. Trace the
angled strip separately from both roof edges. The source divider is
shared by the two indicative bays.

## R8 204–205

The eastern strip beside the peach 204 roof has two 204 labels.
Trace the tandem divider separately. The neighbouring court shows
four 205 labels in two columns. Trace the four individual spaces
separately from the eastern 204 strip. The labels are illustrative.

## R8 243 and 311–312

Trace the two 243 tandem spaces east of the lawn. The 311/312 court
has four labels in two rows. Preserve the shared row edge and inset
the roof-facing corners to clear the registered buildings. These are
indicative parking outlines, not surveyed boundaries.

## R8 bend 311–317 follow-up

Reconciled the numbered gardens and roof edges against the R8/R9 sheet.
The 313/314 orange roof is split at the shared wall. The two purple
roofs at 311 and 312 and the separate roofs at 315–317 are traced
individually. Trace each printed parking pair, keeping 311/312 rows
separate. Inset the narrow strips where raster rounding would cross
a roof or neighbouring bay. The remaining unverified garden outlines
are not surveyed boundaries.

## Northern bend and Rosemary Lane follow-up

Rechecked the R8/R9 sheet against the numbered gardens and roof outlines.
Updated the roofs and numbered bays at 304, 306–318 and the 327–329
court. The 334 space is a single marked bay. The 327 lower space is
withheld because it intersects OSM building 1502853474. The 319
court also intersects OSM building 1502853458, so it remains
unassigned. Check these detached garage identities against a surveyed
layout before changing the OSM geometry.

The 315–317 rear lawns follow their registered roof edges. The 317
outline remains withheld because it intersects OSM building
1502853439. The 315 outline is inset to avoid the adjacent 332 garden.
123 has two small source marks printed with its number, but no linked bay;
registration cannot safely separate its association from the adjacent 124
traces. The [123–131 review](#primrose-drive-courts-plots-123131) records the
reason and keeps both marks unassigned. Plot 146 has visitor spaces, and the
small 197 marking remains ambiguous.

## R8 plot 319 OSM identity check

The current `town-context.json` snapshot retains way 1502853458 as a
`garage`. The OSM API record observed for that way carries
`building=garage` and `capacity=1`; it has no plot number or developer
schedule reference. Plot 319's separate nearby-footprint note points to
way 1502853485 and explicitly says its identity needs verification. These
records establish a garage nearby, not that it belongs to plot 319 or that
the overlapping 319 markings are its bays. Keep both 319 bays withheld
until a first-party schedule or surveyed layout connects the structures
and numbered markings.

## R8 plots 330–332 lawns and parking

Reviewed the row in the original 2048 × 1015 R8/R9 sales sheet using the
[source crop](r8-330-332-source.jpg) and [registered overlay](r8-330-332-overlay.jpg).
The drawing labels the three lawns 330,
331 and 332 and shows distinct roof outlines. The registered illustrative
roofs align with those outlines and share the party edge between 330 and 331.
Each indicative lawn polygon follows its printed lawn cell and meets its
registered rear roof edge. The edges remain estimates from the sales sheet;
the drawing does not establish title boundaries or wall construction.

The parking court above the row has two divided spaces labelled 330 and two
labelled 331. A separate tandem pair east of 332 carries the 332 label. The
existing traces therefore remain two bays per plot; no additional space was
assigned. The six traces align to the printed dividers in the registered
overlay. `tests/r8-330-332.test.mjs` checks those plot associations and keeps
the unclear 319 spaces absent while the garage identity conflict remains
unresolved.

The source is a sales sheet with no revision identifier exposed in the image;
revision remains unknown. It is not an approved boundary or parking schedule.
No generated geometry changed in this review. Obtain the approved landscape
and parking plan before describing the lawn or bay outlines as legal or
exclusive.

## R8 plots 334–337 bay label correction

The [source crop](r8-334-337-source.jpg) and [registered overlay](r8-334-337-overlay.jpg)
show a source-label mismatch in the old 334 association. The single lower
space beside plot 334 is printed 336. Reassigned that existing source-pixel
quadrilateral to 336 without moving its outline. Plot 336 now retains its two
northern marked spaces plus this lower marked space; plot 334 has no numbered
bay from this crop. The separate single 335 space and paired 337 spaces stay
linked to their printed labels.

Plots 335 and 336 retain their indicative lawn traces where the printed lawn
cells are clear. The 334 and 337 garden edges remain unresolved because this
sales-sheet crop does not give a clean private boundary around those lawns.
The sheet has no visible revision identifier, and none of these lines
establish legal or exclusive allocations. Regression checks preserve the
reassignment and keep 334's bay count at zero.


## R8 plots 327–329 rear lawns

Reviewed the [source crop](r8-327-329-source.jpg) and [registered overlay](r8-327-329-overlay.jpg) against the numbered lawns and printed roof outlines. Replaced the 328/329 candidate roof-side vertices with the matching roof endpoints and reused the same two registered points along their shared divider. Plot 328 now clears its roof checks and is indicative. Plot 329 remains withheld: its east edge sits inside the registered Rosemary Lane road buffer (the closest measured clearance is about 2.74 m against the 2.75 m half-width), so the source image does not justify overriding the conflict. The sales sheet has no confirmed revision and does not establish legal garden boundaries. `tests/r8-327-329.test.mjs` covers the shared edge, 328 status and 329 withheld state.


## R8 plots 334 and 337 garden boundary evidence check

Rechecked the [official 2021 approved R8/R9 layout crop](r8-337-approved-plan.jpg) against the May 2025 Barratt sales sheet. The approved layout is registered to the R8/R9 area, but its small raster labels are not legible enough here to establish a direct 337 plot-ID match for the nearby boundary. The sales sheet shows the 337 lawn label in a continuous green area with the neighboring 307 label; it does not provide a clean private divider. Kept the existing 334 and 337 garden candidates unverified and hidden. No boundary was traced from this review. The approved layout uses revision D5-P4, dated 2021-08-09; the Barratt sales-sheet revision remains unknown. `tests/r8-north-court.test.mjs` asserts neither candidate becomes an indicative public garden without a reliable mapping.


## R8 plots 205–210 garden and parking check

Reviewed the [source crop](r8-205-210-source.jpg) and [registered overlay](r8-205-210-overlay.jpg) for six adjoining plots. The sales sheet labels four spaces at 205 and two each at 206–210; those outlines remain linked to their printed IDs. The current candidate lawns for 205–208 and 210 intersect their numbered parking geometry, so they remain withheld. Plot 209's candidate clears the marked spaces and remains indicative. No candidate boundary was trimmed to force clearance: the sheet does not show a separate surveyed garden/driveway schedule, and its revision is unknown. The regression checks the bay counts, one indicative lawn, and five withheld neighboring cases.


## R8 plots 265–271 lawn clearance

Reviewed the [source crop](r8-265-271-source.jpg) and [registered overlay](r8-265-271-overlay.jpg). The six lawn candidates at 265–270 remain indicative. Plot 271 has two clearly numbered spaces, which remain assigned to 271; its garden candidate intersects the neighboring 272 parking outlines in the current registration and remains withheld as a numbered-bay conflict. The sales sheet does not show a clear private boundary around that parking court. Kept the traced outline unchanged pending a plot-level boundary schedule. Revision remains unknown. `tests/r8-131.test.mjs` checks the 265–270 positive cases, the 271 withheld reason, and its two bays.


## R8 plots 310–314 green-cell boundary review

Reviewed the [source crop](r8-310-314-source.jpg) and [registered overlay](r8-310-314-overlay.jpg). The sales plan labels the green areas 310–314 and marks two bays for each plot. The crop does not draw a continuous private divider around the lawn cells at their shared edges or where they meet the parking court and road. Kept the two numbered bays linked for each plot, left garden candidates unverified/hidden, and preserved the nearby indicative 315 lawn as a separate positive case. No lawn polygon was inferred from label placement alone. The sales sheet revision remains unknown. `tests/r8-north-court.test.mjs` checks the five hidden garden cases, ten labelled bays, and indicative 315 neighbor.

## R8 plots 315–318 lawn and bay review

Reviewed the [source crop](r8-315-318-source.jpg) and [registered overlay](r8-315-318-overlay.jpg). The plan labels rear lawn cells 315, 316 and 317; their existing candidate traces stay aligned to the printed roof edges. Plot 317 remains withheld because its candidate intersects OSM building 1502853439. The crop shows plot 318's roof and two numbered bays but no separately labelled lawn polygon, so no garden was added for 318. Preserved the two individually numbered bays at each of plots 315–318. The source is the Barratt sales sheet with no revision identifier; lawn edges remain indicative and do not establish legal boundaries. `tests/r8-north-court.test.mjs` covers the four bay pairs and visible/withheld/absent garden states.

## R8 plots 304 and 306–309 garden registration check

Reviewed the [source crop](r8-304-309-source.jpg) and [registered overlay](r8-304-309-overlay.jpg). The sheet labels lawn cells 304 and 306–309 and gives two parking labels for each of these five plots. Those bay links remain intact. The existing garden candidates GDN-1099 (304), GDN-1117 (306), GDN-1100 (307), and GDN-1101 (308) do not follow their labelled lawn cells in the current registered overlay; they cross neighboring labels and the street edge. The available R8/R9 planning transform has 5.92 m fit RMSE from six GCPs, 10.44 m maximum fit residual, and 5.14 m independent-check RMSE. That registration is too coarse to transfer these private garden edges safely. Keep the candidates unverified/hidden and 309 untraced until a local roof-controlled registration is established. The source layout is revision D5-P4 dated 2021-08-09. `tests/r8-north-court.test.mjs` preserves the labelled bays and prevents the misregistered candidates from becoming public gardens.

## R8 plots 319–322 garden registration review

Reviewed the [source crop](r8-319-322-source.jpg) and [registered overlay](r8-319-322-overlay.jpg). The 2025 sales sheet labels the lawns, but the current sales-plan transform (5.92 m fit RMSE; 5.14 m independent-check RMSE) places the four garden candidates across their source roof areas. The polygons are therefore not safe to display as plot-specific gardens. Updated the data pipeline to retain GDN-R8-319–322 as withheld with reason `registration`; their candidate coordinates remain available for review. Plot 319 parking stays unassigned because the detached garage identity is unresolved, while plots 320–322 keep their two numbered bays each. Obtain local roof controls before tracing or restoring the lawns. Revision May 2025; `tests/r8-319-322.test.mjs` checks both the withheld garden state and independent bay assignments.

## Current evidence-count snapshot · 31 December 2026, 20:20 UTC

The generated-data queue now has a regression for these eighteen reviewed row
groups. `Linked` means one indicative garden plus at least one numbered bay;
`garden-only` means one indicative garden and no numbered bay; `unresolved`
means the plot does not meet either condition. Bay totals count only bay
records linked to those plot IDs. Unresolved includes withheld or unverified
garden candidates and plots with no garden trace. These are current
post-review counts, not historical before/after deltas.

| Reviewed row | Plots | Linked | Garden-only | Unresolved | Numbered bays |
| --- | ---: | ---: | ---: | ---: | ---: |
| 148–153 | 6 | 6 | 0 | 0 | 12 |
| 154 and 156–162 | 8 | 1 | 0 | 7 | 16 |
| 163–170 | 8 | 0 | 0 | 8 | 15 |
| 195–202 and 204 | 9 | 8 | 1 | 0 | 16 |
| 123–131 | 9 | 8 | 0 | 1 | 16 |
| 214–219 and 222–224 | 9 | 9 | 0 | 0 | 18 |
| 234–244 | 11 | 11 | 0 | 0 | 22 |
| 132–147 | 16 | 14 | 1 | 1 | 28 |
| 205–210 | 6 | 1 | 0 | 5 | 14 |
| 265–271 | 7 | 6 | 0 | 1 | 14 |
| 304 and 306–309 | 5 | 0 | 0 | 5 | 10 |
| 310–314 | 5 | 0 | 0 | 5 | 10 |
| 315–318 | 4 | 2 | 0 | 2 | 8 |
| 319–322 | 4 | 0 | 0 | 4 | 6 |
| 327–329 | 3 | 1 | 0 | 2 | 3 |
| 330–332 | 3 | 3 | 0 | 0 | 6 |
| 334–337 | 4 | 2 | 0 | 2 | 6 |
| 185, 186 and 188–193 | 8 | 8 | 0 | 0 | 16 |

[`tests/r8-row-review-counts.test.mjs`](../../tests/r8-row-review-counts.test.mjs)
checks each saved source crop/registered overlay pair, the generated paired
views for 148–153, 154 and 156–162, 163–170, 195–202 and 204, 123–131, 132–147, 214–219 and 222–224, 234–244, and 185, 186 and 188–193, and counts against the published
plot and site-detail data. It does not establish legal garden
boundaries, final parking allocation, or the pre-review count delta. The
remaining G3 queue still needs its own evidence packet and historical count
comparison.
