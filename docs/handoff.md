Warning: truncated output (original token count: 22057)
Total output lines: 1129

## B1 · DWH Moreton unit and area reference · 1 January 2027

Plot 165's exact DWH Willow Grove page says it is one detached five-bedroom Moreton; corrected the mapped residential unit count from 2 to 1. Its £835,000 asking price now enters full-home budget filtering. A separate DWH five-bedroom Moreton at Corinthian Place was advertised at 2,361 ft², with the DWH internal-face-of-blockwork basis. The DWH Plot 1 URL now redirects and its OnTheMarket copy is marked off market, so the number is stored only as an opt-in type reference. Plot 165 has no verified numeric area; reference-mode £/ft² remains estimated/possible, and tenure/sale comparables are unresolved. Commit [75f82ff](https://github.com/cenzwong/wixams-3d/commit/75f82ff3b93f37d4f76437a01c51f6d51840e108) passed [Pages run 576](https://github.com/cenzwong/wixams-3d/actions/runs/53065777271), including build, tests, data check and deploy. The live deployed URL passed the SVG mobile filter/card and desktop WebGL card checks at 390 × 844 and 1440 × 844. Tests: `tests/price-evidence.test.mjs`. Details: [budget browser review](qa/budget-filter-browser-review.md), [area review](qa/area-and-block-review.md#dwh-moreton--plot-165-unit-count-and-area-reference--1-january-2027), [listing review](qa/willow-grove-price-range-review.md#exact-plot-165-floor-area-recheck--31-december-2026). No geometry changed.

Rechecked the DWH two-bedroom Plot 31 Belstead lead against the current Willow Grove overview. The DWH available-homes list now shows three-, four- and five-bedroom homes; the indexed Plot 31 page is stale and resolves to the general development page. Third-party Plot 31 copies conflict on price and one is explicitly off market, so none establishes a current asking price or availability. Keep the currently available two-bedroom-flat task open and do not refresh this record from those copies. See [the dated recheck](qa/willow-grove-price-range-review.md#plot-31-belstead-availability-recheck--1-january-2027).

## B1 · Abbey Royal Gardens current two-bedroom listings · 1 January 2027

Added current first-party asking prices for mapped Plot 19, The Bower, a two-bedroom coach house at £315,000, and Plot 29, The Usher A, a two-bedroom house at £365,000. Both show as available on the exact publisher type pages. Their areas and £/ft² remain unknown; they are not flats or sold comparables. `tests/price-evidence.test.mjs` covers the stable plot IDs and price/area behavior. See [area review](qa/area-and-block-review.md#abbey-royal-gardens--current-two-bedroom-asking-listings--1-january-2027).

After removing two null fields to match the deterministic generator, Pages run [582](https://github.com/cenzwong/wixams-3d/actions/runs/53071436102) passed data-check, tests, build and deploy on [57ddd73](https://github.com/cenzwong/wixams-3d/commit/57ddd739f3c22df21d2989c14577b1eca287327d). Navigation browser [run 36](https://github.com/cenzwong/wixams-3d/actions/runs/53071436164) passed its navigation and listing-card checks at 390 × 844 and 1440 × 844.

## R8/R9 condition-record cross-check · 31 December 2026

ChatGPT Search re-opened the separate PlanIndex detail pages for CB/26/02261/DOC (reported granted for R8 under CB/22/02553/RM) and CB/26/02260/DOC (reported awaiting decision for R6/R8/R9 under CB/20/04133/RM). Their current council-link targets are Systemkeys 646424 and 646423 respectively, which reconciles the known case mapping; the earlier 02261→646423 result remains a conflicting observation. PlanIndex reports its council register last checked on 30 December, and its document list requires membership. Search still cannot open either exact council URL. No official decision attachment, approved drawing list or plot crosswalk was read; keep gardens, parking and alignment unchanged. See [review](qa/r8-council-record-review.md) and [issue #3](https://github.com/cenzwong/wixams-3d/issues/3).

## N1 post-fix responsive review · 31 December 2026

Navigation browser run [30](https://github.com/cenzwong/wixams-3d/actions/runs/53053020370) passed the location/history/reload/reset route at 390 × 844 and 1440 × 844 in forced SVG and SwiftShader WebGL. After Pages run [561](https://github.com/cenzwong/wixams-3d/actions/runs/53053369834), a fresh deployed 390px-wide responsive SVG view showed the edge label fully hidden, the full location name in picker/breadcrumb and Plot 129 details fitting. The approximately 1180 × 734 desktop view showed the label and card readable. The automated workflow does not assert label bounds; responsive emulation is not physical-touch acceptance. The live dim=3d Cloud Chrome page mounted SVG. Hardware WebGL/walk, physical touch and screen-reader checks remain open; no geometry changed. See [navigation review](qa/navigation-browser-review.md).

## N1 mobile viewport review · 31 December 2026, 23:06 UTC

This was the initial 390 × 844 emulation pass, before the label-framing fix. It verified route, card fit and browser-history behavior, and found the Tilia map label clipped at the left edge. The later [post-fix responsive review](#n1-post-fix-responsive-review--31-december-2026) confirmed the edge label is fully hidden and the full location name remains in the picker and breadcrumb. The clipping defect is resolved; physical touch, screen-reader, hardware WebGL and moving-camera acceptance remain open. See [navigation review](qa/navigation-browser-review.md).

## Parcel 3.4 approval and Abbey elevation evidence · 31 December 2026

Official public records now verify that 21/02615/MAR approved 232 Parcel 3.4 homes in December 2022 and that 23/01614/M73 was approved in February 2024 to amend the approved-plan condition for affordable-home location/mix. They do not expose the approved drawing schedule. Three May 2022 candidate Drive elevation sheets list Type A.1 M4(2) plot assignments. Fourteen of the 18 labels appear in the current V3-ABBEY dataset; four do not, and current Royal Gardens vector coverage is only the Phase 1–2 source (151 buildings / approximately 172 units). Treat the numeric matches as leads, not a verified plot crosswalk. No geometry or public media changed. Next: obtain the approved schedule and 2024 variation drawings, reconcile every variant and plot ID, and confirm image rights. See [review](qa/parcel-3-4-abbey-elevation-review.md) and [ticket #6](https://github.com/cenzwong/wixams-3d/issues/6).

## R8/R9 council retrieval route · 31 December 2026, 22:35 UTC

The Council's [planning quick guide](https://www.centralbedfordshire.gov.uk/planning-and-building/quick-guide-planning) says post-10 January 2020 condition discharges are filed as separate DOC applications and should be searched by site address or interactive map to surface related applications. Direct Cloud Chrome access to that guide returned a CloudFront HTTP 403. Search returned no approved drawing schedule or attachment. This is retrieval guidance only; keep R8/R9 gardens, parking and roads unchanged until the parent permission and related DOC documents are read and crosswalked. See [council record review](qa/r8-council-record-review.md).

## N1 live desktop keyboard navigation · 31 December 2026

At approximately 1212 × 886 in Chrome, the `dim=3d` route mounted SVG fallback. Tab from the loaded Plot 129 URL focused Plot 476, then the location picker; focus outlines were visible. Keyboard selection navigated Whole Town → Village 3 · Cromwell Place → Greenway View → Tilia Homes, then Tab reached the plot picker and selected Plot 129 · The Wickmere. The card fit the view and showed two bedrooms, unknown price and publisher / illustrative-elevation caveats.

Back returned to Tilia without a plot selection; Forward and reload restored Plot 129; Home + Return in the location picker reset to Whole Town. This verifies desktop keyboard route controls in SVG. Physical touch, screen readers, mobile, GPU WebGL and moving-camera checks remain open. No geometry or property data changed. See [navigation browser review](qa/navigation-browser-review.md).

## Barratt Plot 205 source lead · 31 December 2026, 21:10 UTC

Barratt's current Willow Grove page lists Plot 205 Marlowe at five bedrooms and £684,995. The page has three floor-plan tabs with room dimensions and gives its floor-area measurement rule, but no whole-home area number. The current map data has no plot 205/Marlowe spatial record, so do not add the asking price or media to another home. One asking listing is not a completed-sale comparable. Keep the exterior as a publisher link only because the image is illustrative and reuse rights are not stated. See the [listing review](qa/willow-grove-listing-review.md).

## R8 official record retry · 2026-12-31 21:01 UTC

ChatGPT Search returned no result for the exact V41009 Rowan Road reference or a Central Bedfordshire Wixams search. The official CB/26/02261/DOC URL (Systemkey 646424) timed out in Cloud Chrome before headers. No source drawing or decision attachment was read. Continue to hold the R8/R9 garden and parking questions and Rowan Road alignment; this retry provides no geometry evidence. Details: [council record review](qa/r8-council-record-review.md).

## N2 Cloud Chrome renderer limit · 2026-12-31 20:56:47 UTC

A direct `dim=3d` URL rendered the SVG fallback at 1180 × 757. The page identified itself as “Wixams 2D”; Chrome logged WebGL context creation disabled (`GL_VENDOR = Disabled`). This browser cannot validate 3D walking or GPU performance. Keep those acceptance checks open. See [navigation review](qa/navigation-browser-review.md).

## N1 direct deployed SVG review · 31 December 2026, 20:49 UTC

Checked the deployed site in Chrome at 1180 × 757. The SVG route navigated Whole town → Cromwell Place → Greenway View → Tilia, then selected Plot 129 · The Wickmere. Its card showed two bedrooms, an unknown price and the publisher/illustrative-plan note. Browser Back returned to the Tilia parcel and cleared selection; Whole Town reset removed the plot state. This used Playwright `selectOption` and browser history, not keyboard or physical touch. Mobile viewport, screen reader, WebGL and hardware GPU checks remain open. See [navigation review](qa/navigation-browser-review.md).

## A1 verification and Willow Grove evidence follow-up · 31 December 2026, 20:36 UTC

Pages run [542](https://github.com/cenzwong/wixams-3d/actions/runs/53033794916) passed the repeated plot-number regression. Six sampled cross-plan pairs keep distinct stable IDs and sitePlanIds; no geometry changed. Independent seam controls and the four roof-pair schedules remain unresolved.

ChatGPT Search rechecked Rowan Road drawing reference V41009-102-O but returned no indexed approved kerb drawing. A2 geometry stays unchanged. A separate search pass found an off-market OnTheMarket listing identifying DWH Willow Grove plot 24 as The Stirling and a NewHomeSearch listing identifying Barratt plot 605 as Oxford. These are candidate type leads only. They do not establish media reuse rights, all local variants, a completed transaction or unit-level internal area. See [Willow Grove listing review](qa/willow-grove-listing-review.md). Issues #4, #6, #7 and #8 remain open. Documentation/source commit [c061f58](https://github.com/cenzwong/wixams-3d/commit/c061f58037334b1423d5ad95909fd8cee4bd648a) passed [Pages run 543](https://github.com/cenzwong/wixams-3d/actions/runs/53035010908), including data checks, tests, build and deploy.

## A1 repeated plot-number identity check · 31 December 2026, 20:20 UTC

Compared matching plot numbers across the Barratt R8/R9, Barratt Parcel 3.1
Phase 2 and DWH Parcel 3.1 Phase 2 records. Six sample pairs are 679–697 m
apart or 881–890 m apart by current footprint centroid, with different
sitePlanIds and stable IDs. The current records have no shared OSM building
IDs or UPRNs for these samples. Added a regression against merging by number
alone; no geometry changed. This does not resolve the independent seam-control
or roof-schedule blockers.

See the [A1 identity review](qa/remaining-alignment-evidence.md#reused-plot-numbers-across-plan-revisions)
and [backlog](backlog.md). Hosted [Pages run 542](https://github.com/cenzwong/wixams-3d/actions/runs/53033794916) passed.

## G3 R8 court evidence-count review · 31 December 2026, 20:20 UTC

Reviewed plots 234–244 against the Barratt R8/R9 source sheet and registered
geometry. All 11 published model plots retain one indicative garden and two
numbered bays, for 22 bays. The paired view follows the visible roof, lawn
and parking pattern; these marketing-plan traces are not legal boundaries or
exclusive allocations. No geometry changed and the source revision remains
unknown.

The row view, count regression and backlog item are in the
[R8 source review](qa/r8-parking-source-review.md#magnolia-way-courts-plots-234244).
The row review [commit d6b490a](https://github.com/cenzwong/wixams-3d/commit/d6b490aa69567d3644934e7c91ea03e874523742) passed [Pages run 540](https://github.com/cenzwong/wixams-3d/actions/runs/53032935883), including data-check, `npm test`, build and deploy. The prior documentation follow-up [commit ab0832b](https://github.com/cenzwong/wixams-3d/commit/ab0832bc46b9f073650f4cfd99cf0eec461dedda) passed [Pages run 539](https://github.com/cenzwong/wixams-3d/actions/runs/53032563046).

## G3 R8 parking and source-ID review · 31 December 2026, 20:17 UTC

Reviewed the Jasmine Lane source row for the published Barratt plots 214–219
and 222–224. All nine have one indicative garden and two numbered bays, for
18 bays. The sales sheet also carries nearby 211/212 labels and 220/221
parking marks without matching Barratt R8/R9 plot records. The separate DWH
Parcel 3.1 data reuses some numbers 217–221 under different plan IDs; I kept
those records separate and did not infer a crosswalk. No geometry changed.
The paired overlay and absent-ID regression are in the
[R8 source review](qa/r8-parking-source-review.md#jasmine-lane-row-plots-214219-and-222224).

The row update [commit 051c124](https://github.com/cenzwong/wixams-3d/commit/051c124f29a00624043553b7ff2385aed50c4ffa) passed [Pages run 538](https://github.com/cenzwong/wixams-3d/actions/runs/53032243835), including data-check, `npm test`, build and deploy. The preceding documentation follow-up [commit 42be2e3](https://github.com/cenzwong/wixams-3d/commit/42be2e3035a07738713c5cd3b54570346ed8c871) passed [Pages run 537](https://github.com/cenzwong/wixams-3d/actions/runs/53031700726).

## G3 R8 parking registration review · 31 December 2026, 20:06 UTC

Reviewed the Primrose Drive row for plots 123–131. The source shows two small
parking marks labelled 123, but the model has no 123 bay or indicative garden.
Plots 124–131 retain two numbered bays and one indicative garden each (16
bays). The current plan transform reports 5.92 m fit RMSE and 5.14 m
independent-check RMSE, so the paired view does not safely resolve whether
those printed 123 spaces are distinct from the adjacent 124 trace. Kept the
source marks unassigned and left all geometry unchanged pending local controls
or an approved parking schedule. The sheet revision is unknown.

The source note, paired view, regression, backlog item and reusable
registration-quality rule are in the [R8 review](qa/r8-parking-source-review.md#primrose-drive-courts-plots-123131).
Hosted [Pages run 535](https://github.com/cenzwong/wixams-3d/actions/runs/53030886900) passed data-check, `npm test`, build and deployment. The council-source documentation follow-up [commit f391ed8](https://github.com/cenzwong/wixams-3d/commit/f391ed868c40dcb1d37c80581af8eb3bcbde3337) passed [Pages run 536](https://github.com/cenzwong/wixams-3d/actions/runs/53031355219) as well. A fresh ChatGPT Search check found the R8-only CB/26/02261/DOC index still points to parent CB/22/02553/RM and that its document list requires a PlanIndex membership; the council links for 646424, 646423 and 644460 remain inaccessible through Search. The separate R6/R8/R9 CB/26/02260/DOC record remains under consideration. No council decision attachments or plot crosswalk were retrieved; see the [council review](qa/r8-council-record-review.md).

## G3 R8 parking evidence-count review · 31 December 2026, 19:53 UTC

Reviewed the Bellflower and Sunflower courts for plots 132–147 against the
Barratt R8/R9 sales sheet, current plot records, indicative gardens and
numbered bays. The row has 16 model plots and 28 linked numbered bays. Fourteen
plots have an indicative garden and at least one bay; plot 146 is garden-only,
and plot 138 has no published indicative garden. Its two numbered bays are
confirmed in the generated data; the earlier one-bay prose was stale. The
visitor spaces marked V beside 146 remain unassigned. No geometry changed and
the sales-sheet revision remains unknown.

Focused local overlay-structure, row-count and Bellflower parking checks passed (3/3 relevant tests). The coordinate-conversion test's Python subprocess is blocked by this sandbox's EPERM restriction; hosted CI will run the complete suite.

The paired source/registered view, count regression and reusable review rule
are recorded in the [R8 source review](qa/r8-parking-source-review.md#bellflower-and-sunflower-courts-132147),
[count table](qa/r8-parking-source-review.md#current-evidence-count-snapshot)
and [G3 plan](backlog.md).

## G3 R8 parking evidence-count review · 31 December 2026, 19:39 UTC

Reviewed plots 195–202 and 204 against the R8/R9 source sheet and registered
geometry. Eight plots retain two numbered bays each (16 total). Plot 197
retains its indicative garden and no bay because the small printed mark is
ambiguous; plot 203 has no matching parcel and is excluded. Added a paired
view, row-count fixture and a reusable skill rule to keep ambiguous printed
parking unassigned. No geometry changed; the source revision remains unknown.

Focused local overlay and row-count checks passed (1/1 each). Pages run
[531](https://github.com/cenzwong/wixams-3d/actions/runs/53027401584) passed
the reproducible data check, full suite, build and deployment. See
[R8 parking review](qa/r8-parking-source-review.md#r8-plots-195202-and-204)
and [G3 plan](backlog.md).

## G3 R8 parking evidence-count review · 31 December 2026, 19:38 UTC

Reviewed plots 163–170 against the printed R8/R9 court marks and registered
geometry. The sheet has two spaces per plot, but the lower 163 bay overlaps a
registered structure and remains withheld. The published records therefore
retain one bay for 163 and two each for 164–170 (15 total); no indicative garden
is published for this group. Added a paired context/detail view and a row-count
regression; no geometry changed. The sheet revision remains unknown.

Focused local overlay and count regressions passed (1/1 each). Pages run
[529](https://github.com/cenzwong/wixams-3d/actions/runs/53026475908) passed the
reproducible data check, full suite, build and deployment. The full local suite
reports 60/63 because three Python-spawning tests hit this workspace's
`EPERM` restriction; the hosted full suite passed all tests. See
[R8 parking review](qa/r8-parking-source-review.md#r8-plots-163170) and
[G3 plan](backlog.md).

## G3 R8 parking evidence-count review · 31 December 2026, 19:15 UTC

Reviewed plots 154 and 156–162 from the printed R8/R9 source sheet and the
registered map. Eight model plots retain two numbered bays each (16 total).
Plot 154 has one indicative garden; the other seven have none. Plot 155 has
printed parking marks but no matching model parcel, so its bays stay
unassigned and are excluded from linked totals. Added a paired context/detail
view and a count regression; no geometry changed. The sheet revision remains
unknown.

ChatGPT Search traced Systemkey 646423 to CB/26/02260/DOC, a pending discharge
of Conditions 1 and 2 against CB/20/04133/RM for R6, R8 and R9. The index
reports no decision as of 31 December despite the target date passing. A
separate granted R8 record, CB/26/02261/DOC, references CB/22/02553/RM and
still needs an approval/parcel crosswalk. The council page and attachments
remain unavailable through search; no source-backed geometry was added. See
[register review](qa/r8-council-record-review.md#current-r8r9-condition-discharge-register-lead).

Focused local R8 count tests passed (16/16), and the overlay structure test
passed (1/1). Pages run [527](https://github.com/cenzwong/wixams-3d/actions/runs/53025083487)
passed the reproducible data check, full suite, build and deployment.
Navigation run [29](https://github.com/cenzwong/wixams-3d/actions/runs/53024725243)
passed. The full local suite reports 60/63 because three Python-spawning
harnesses hit this workspace's `EPERM` restriction; the hosted full suite
passed all tests.
See [R8 parking review](qa/r8-parking-source-review.md#r8-plots-154-and-156162)
and [G3 plan](backlog.md).

## G2/G3 live garden-overlay verification · 31 December 2026, 19:06 UTC

Updated WebGL and SVG so private garden fills and indicative edge strokes
share one opt-in; public landscaping stays visible. The deployed SVG check
at 1200 × 864 selected R8–R9 plot 148, verified fills hidden at `fences=0`,
visible at `fences=1`, then restored them off without losing the selection
or detail card. The card retained its source and publisher-rights caveats.
No plot geometry or property evidence changed.

Pages run [524](https://github.com/cenzwong/wixams-3d/actions/runs/53022135448)
passed the reproducible data check, full suite, build and deployment.
Navigation browser run [28](https://github.com/cenzwong/wixams-3d/actions/runs/53022135407)
passed. Physical touch, screen-reader, WebGL hardware and legal garden
boundary checks remain open. See the
[live browser review](qa/navigation-browser-review.md) and [G2 plan](backlog.md).

## G2 private garden display safeguard · 31 December 2026, 18:56 UTC

A live SVG review of the R8–R9 parcel showed private garden fills still
visible while the “Indicative plot edges” control was off; that control only
gated the edge strokes. Updated WebGL and SVG so private garden fills and
indicative edge marks share one opt-in. Public landscaping remains visible.
The label now names both garden shapes and edges and explains they are
approximate, not legal boundaries. No garden coordinates or property data
changed.

The focused garden and SVG navigation tests passed (9/9), and the local build
passed. Hosted full-suite and deployment verification is pending. See the
[map review skill](../.agents/skills/wixams-map-review/SKILL.md) and the
[G2 plan](backlog.md).

## R8/R9 drawing lead is not approval evidence · 31 December 2026, 18:53 UTC

ChatGPT Search found a council committee-hosted McBains layout titled Site
Layout Plan for Parcels R8–R9 (drawing WIXRP-MCB-ZB-ZZ-DR-A-0233, revision P4,
19 July 2021). Its included aggregate type/area schedules do not identify
model plot IDs. The sheet says it was not consulted with the planning
authority, its source layout cannot be guaranteed, and dimensions must be
verified on site. It does not unblock approved geometry, floor-area, or type
mapping. No production data changed. The browser tunnel failed on the PDF;
this review uses the indexed text only. Details are in
[the council record review](qa/r8-council-record-review.md).

## G3 R8 court metadata reconciliation · 31 December 2026, 18:50 UTC

Reviewed plots 148–153 against the source sheet and generated data. The six
plots retain two numbered bays each (12 total). Only plots 148 and 149 have
explicit `numberedBayDrivewayOverlays` metadata for both bays; plots 150–153,
including 152, have no entries and no numbered-bay road-conflict records.
Corrected the earlier overbroad note, added a paired context/detail view and a
row-count fixture, and made no geometry change. The sales-sheet revision,
private boundaries, and exclusive parking allocation remain unverified.

Pages run [520](https://github.com/cenzwong/wixams-3d/actions/runs/53019824504)
passed the reproducible data check, full test suite, build and deployment.
Local `npm run data:check` and `npm run build` also passed. The local focused
suite could not launch one Python subprocess (`spawnSync python3 EPERM`), but
the hosted suite passed it. Local interactive preview of the generated HTML
was blocked by the browser's file-URL policy; the paired-view and asset
structure checks passed in the hosted suite. See the
[R8 review](qa/r8-parking-source-review.md) and [G3 plan](backlog.md).

## G3 status-count regression · 31 December 2026, 18:29 UTC

Extended the R8 row-review test to compare the G3 status-matrix count with the
ten reviewed rows in the evidence snapshot. This catches a stale project-level
count when the detailed table changes. Commit
[65c5fb4](https://github.com/cenzwong/wixams-3d/commit/65c5fb48f097bcca1d7c19f1d9ece22c30b5ddcc)
passed the data check, full test suite, build and deployment in
[Pages run 517](https://github.com/cenzwong/wixams-3d/actions/runs/53017243515).
No geometry or data changed; source, parking allocation and device evidence
gaps remain open. See the [R8 review](qa/r8-parking-source-review.md).

## G3 snapshot-table regression · 31 December 2026, 18:15 UTC

Extended `tests/r8-row-review-counts.test.mjs` to parse the Markdown evidence
table and compare each of its ten row counts against the generated plot and
site-detail data. The focused regression passed locally. This catches a stale
published count before it diverges from the reviewed data; no geometry changed.

## A2 Harrowden drawing search recheck · 31 December 2026, 18:09 UTC

ChatGPT Search returned the earlier 21 September 2017 committee supplement,
which repeats superseded drawing references already recorded in the source
review. It also surfaced a Companies House MR01 filing containing a generic
Morris Homes site plan. The filing has no Wixams, Harrowden or Ampthill Road
match and includes a separate Phase 3–Acre Lane charge, so it is excluded as
unrelated. The current approved Parcel 4.2 drawings remain unavailable; no
geometry changed. See the [Harrowden review](qa/harrowden-source-review.md).

## M1 media catalogue count sync · 31 December 2026, 18:02 UTC

The backlog and issue #6 now match the generated [home-media coverage
report](qa/home-media-coverage.md): publisher links cover 100 of 103
developer/type/variant groups. Barratt Oxford plots 605–606 and the DWH
Wixams Falkirk group for plots 23–28 still lack a matching publisher resource.
This count update assigns no new media and does not resolve elevation,
handedness or reuse rights. The reusable map-review skill now separates the
catalogue count from exact variant, floor-plan and rights evidence. See the
[M1 review notes](qa/home-media-review-notes.md).

## G3 R8 court count correction · 31 December 2026, 17:50 UTC

Rechecked the western R8 courts for plots 185, 186 and 188–193 against the
Barratt sales sheet. Plot 187 is absent from the published plot set. Current
data has two numbered spaces and one indicative garden per mapped plot, for
eight linked plots and 16 bays; it has no numbered-bay road-conflict metadata
for this row. The older source-review sentence saying the second spaces were
withheld was stale and has been corrected. Added a generated paired
context/detail overlay and row-count regression. This does not establish
surveyed kerb clearance or exclusive parking, and no geometry changed. See
the [R8 review](qa/r8-parking-source-review.md#r8-plots-185193).

# Wixams 3D Digital Twin — Implementation Handoff

## G2 live publisher-route check · 31 December 2026, 17:34 UTC

ChatGPT Search found Taylor Wimpey's indexed Cromwell Place page with Phase 1
map and key image labels, but no image URL or identity crosswalk. Opening the
exact old developer route in the shared browser redirected to the general
Wixams search page, which displayed no Cromwell Phase 1 map. The legacy roofs
remain unmapped to the nearby printed plot labels; no roof, garden or parking
geometry changed. See the [identity review](qa/cromwell-identity-review.md).

## G1 ancillary queue guard and R8 lookup · 31 December 2026, 17:19 UTC

The G1 alignment report now assigns `Garage` and `GarageBlock` records to an
explicit ancillary status before garden/bay classification. This prevents a
stale trace from turning a garage into a residential garden task. The queue
regression checks that every plan's status counts add up to its published
record total and that all three mapped garages remain ancillary with no garden
tasks. The raw `GDN-844` candidate for BLDG-6 remains explicitly unverified
and off-map. Geometry and source data were unchanged.

The exact official `CB/26/00303/NMA` garden-amendment link (council key
`644460`) returned HTTP 503 in the shared browser; ChatGPT Search returned no
official-domain result for the application number. This is a failed retrieval,
not evidence of approval or a drawing revision. The separate R8-only
`CB/26/02261/DOC` key remains `646424`; the new lookup did not check that key.
Keep the NMA as a lead and do not change R8 gardens or parking. See the
[council review](qa/r8-council-record-review.md) and [backlog](backlog.md).

## G2 garden renderer and R8 blocker update · 31 December 2026, 16:15 UTC

The deployed SVG route shows Plot 118's indicative edges when the layer is
enabled and does not draw per-unit private gardens for the shared 108–116
block. `dim=3d` still falls back to SVG in Cloud Chrome, so live WebGL parity,
walking collisions and physical-device checks remain open. The retained
artifact and test limits are recorded in the [garden renderer review](qa/garden-live-renderer-review.md).

ChatGPT Search found official council instructions for locating condition
discharge records but no `CB/26/02261/DOC` page or plan. The exact council URL
remains inaccessible through Search. The council describes a £139.46 paid
record-check service if the record cannot be found. No payment or contact was
made; keep R8 geometry unchanged pending the official decision, drawing list
and plot crosswalk. See the [R8 retrieval review](qa/r8-council-record-review.md).

## G3 reviewed-row count check · 31 December 2026, 16:28 UTC

Added a row-count regression for ten focused R8 groups. The test verifies
source/registered crop pairs plus the generated 185–193 paired view, and the
linked, garden-only, unresolved and numbered-bay totals. The snapshot is not
a historical before/after delta; legal boundary evidence and remaining row
coverage stay open. See the [R8 source review](qa/r8-parking-source-review.md).

## A2 Harrowden drawing references · 31 December 2026

Official committee records now establish a revision trail for Morris Homes
Parcel 4.2: the later list names PL01 Rev U, M2756.01 Rev F and M2756.02
Rev F; an earlier September pack lists J/C/B. The inventory records the
references only, with no georeference or overlay because the actual sheets and
extent remain unavailable. The Bedford Borough register did not expose the
case documents in the shared browser; it returned a security-service denial.
No plan or decision notice was recovered. See the [Harrowden review](qa/harrowden-source-review.md).

## G2 default-off boundary display · 31 December 2026

Indicative edges stay hidden by default in the 3D and SVG renderers. They
remain available through the explicit `fences=1` link option or the layer
control. The garden review and SVG navigation tests passed. On the deployed
`#cv=source-plans&dim=2d` route, the SVG fallback's control was unchecked;
this browser did not expose WebGL. This display change does not establish legal
or accurate garden boundaries. The
backlog and [issue #3](https://github.com/cenzwong/wixams-3d/issues/3) mark
only the default-visibility criterion complete. Pages run
[503](https://github.com/cenzwong/wixams-3d/actions/runs/53002954492) passed
the build/test, data-check and deploy jobs.

…6057 tokens truncated…–123 have twelve marked spaces traced from the Taylor Wimpey sheet. The 154–162 gardens and numbered bay pairs pass pixel-level source checks; nearby V-marked spaces remain excluded. BLDG-14/16/20/23/31/32/36 were checked on the source crop; their historic IDs cannot be mapped to printed plots from this sheet. Plot 104 parking stays unassigned because candidate bays overlap its registered roof. P106/P107 parking stays unassigned because trial extents include the tree symbol or approach neighboring roofs. P132–135 parking stays unassigned because nearby arrows do not establish plot-specific bays. P142–144 and P146–148 have no plot-labelled bay rectangles; P145 and P149 keep separate printed pairs. Plot 117 stays unassigned. BLDG-19/34 remain unresolved. | Obtain an approved schedule and matching plan revision for the reviewed legacy IDs and BLDG-19/34, plus clearer plot-specific parking evidence for 104, 106, 107, 117, 132–135 and 142–148. Keep 101/102 garden boundary unresolved; the red line does not allocate private land. |
| G3 · [#3](https://github.com/cenzwong/wixams-3d/issues/3) | **Verified subchecks:** 475–476 retain the curved corner, two numbered bays and a continuous indicative shared garden edge; 320–322 retain six source-numbered bays. The 156–170 R8 garden candidates were reviewed; 157–159, 161, 163–166 and 168–170 stay withheld where they meet detached OSM garages. The stronger P4 approved layout reveals that sales-sheet lawns 160, 162 and 167 also cross lot/structure footprints; these are now withheld for registration. Keep R8 plot 319's two marks unassigned: nearby OSM way 1502853458 is a one-space garage with no plot label and does not match 319's footprint reference. | Obtain matching landscape/boundary detail to retrace the R8 gardens and plot/garage schedules for remaining uncertain associations. Compare overhead and street views for the 475/476 walls and road. Keep garden limits indicative and PV illustrative unless confirmed per plot. See [R8 approved-layout check](qa/r8-approved-garden-registration.md). |
| A1 · [#4](https://github.com/cenzwong/wixams-3d/issues/4) | **Rechecked:** the 123-match audit retains 41 spatial holdouts; candidate sheet RMSE improves 2.04→0.79 m while independent ground RMSE worsens 2.16→4.25 m. Keep the original registration. | Obtain independent landmarks and plot schedules for both seams and four roof pairs. Do not adopt the candidate without improved held-out ground error. |
| A2 · [#4](https://github.com/cenzwong/wixams-3d/issues/4) | **Rechecked:** road conflict and topology tests pass; Station Approach's two endpoint rows share one coordinate and remain one possible future junction. | Resolve seven carriageway contacts using approved kerbs, retain the 41 kerb-only contacts as separately classified candidates, and classify endpoint gaps from approved phases. Preserve zero disconnected plan roads and access to 476. |
| N1/N2 · [#5](https://github.com/cenzwong/wixams-3d/issues/5) | **Responsive route and default walk start verified** in local SVG and SwiftShader WebGL at 390×844 and 1440×844. Continue with desktop details/keyboard review and the walk past 475. | Test fence visibility and collisions, then restore camera, zoom and selection. On the live Pages revisit, Cloud Chrome had WebGL unavailable (no canvas; SVG fallback active), so live walk/fence checks could not be exercised there. Keep the GPU-enabled walk, fence and physical-device timing checks open; software-renderer results are not hardware performance. |
| M1 · [#6](https://github.com/cenzwong/wixams-3d/issues/6) | **Verified UI subchecks:** both renderers show publisher credit, source reference and link-only rights status; SVG matching remains available with no media. See the [desktop](qa/m1-media-resource-desktop.png) and [mobile](qa/m1-media-resource-mobile.png) checks. | Obtain reuse rights and exact developer/variant matches before embedding an exterior or floor plan. Oxford and Wixams Falkirk remain unresolved; continue reviewing 475/476 against matching Norbury elevations. |
| S1 · [#7](https://github.com/cenzwong/wixams-3d/issues/7) | **Threshold fixtures complete:** four-versus-five now covers 2-bed apartments, 3-bed houses and 5-bed houses; development-first, Wixams fallback and hand-calculated quartiles remain tested. Production input stays empty. | Obtain five distinct full-market sales per eligible group and match bedroom/type/tenure from independent evidence. Asking or Sold STC listings and mixed street averages do not qualify. |
| B1 · [#8](https://github.com/cenzwong/wixams-3d/issues/8) | **Browser checks done:** desktop/mobile SVG controls, desktop WebGL controls, clear, Back, empty-result keyboard flow, sorting, plot selection and map-count parity. Both renderers agree: 73 explicitly marked affordable homes; the two-bedroom query reports all 73 without bedroom data. The missing-data status stays visible while scrolling. | Add source-backed bedrooms, tenure and unit internal areas. No mapped plot currently has tenure data. Keep exact £/ft² unknown unless a reference is explicitly selected, and keep the 1,106–1,117 ft² Norbury range from another site opt-in. |

### Missing plans

For [Harrowden](qa/harrowden-source-review.md), look for the decision and approved layout for Morris Homes Parcel 4.2, 187 dwellings, CB/16/04143/RM and 16/02595/MAR. The September deferral involved an incorrect red line. The November 2017 conditional resolution alone cannot establish the layout. Lakeview still needs a historical plan. Continue independent batches while these sources are outstanding.

### Verification and release

Run from the repository root after installing the project prerequisites.

```sh
npm ci
npm run data
npm test
npm run build
npm run data:check
git diff --stat
git status --short
```

Review the detailed diff, including generated files and the source manifest. For geometry edits, save before and after views at identical camera settings with source revision, scale, plot IDs and unresolved discrepancies. Record reusable procedures in `.agents/skills/wixams-plan-alignment` where relevant. Update the backlog and linked issue with results and remaining exceptions. Push reviewed changes to origin main, verify Pages for that SHA and smoke-test the [live town](https://cenzwong.github.io/wixams-3d/). Close each issue only when all its batches meet acceptance criteria.

---

## Repository and Deployment

**Primary repository:** https://github.com/cenzwong/wixams-3d

**Target website:** https://cenzwong.github.io/wixams-3d/

**Existing Norbury reference:**
- Website: https://cenzwong.github.io/web/norbury/
- Source: https://github.com/cenzwong/web/tree/main/norbury

All new Wixams development work must happen in `cenzwong/wixams-3d`.

Do not add the Wixams application to `cenzwong/web`, and do not modify the existing Norbury application unless separately required.

## Objective

Create an interactive, semi-realistic Three.js Digital Twin of Wixams, Bedfordshire.

Users should be able to:

1. Explore the entire town in 3D.
2. Navigate between villages and residential developments.
3. Select individual property plots.
4. Identify house types, developers and building footprints.
5. View planning, construction and sales statuses independently.
6. Investigate upcoming developments and historical changes.
7. Open a detailed house model where one exists, initially Norbury Plot 476.

Prioritise geographic accuracy, traceable information, smooth rendering and long-term maintainability over cinematic visual effects.

## Visual Direction

Use a **semi-realistic architectural masterplan style**.

- Natural building materials and realistic proportions.
- Simplified but recognisable roofs and exteriors.
- Soft natural lighting and plausible shadows.
- Roads, gardens, parking, landscaping and public spaces.
- Clean, restrained UI.
- Optional, clearly labelled planning and sales overlays.

Three detail levels:

**Town:** Lightweight building massing, village boundaries, infrastructure and roads.

**Development / Plot:** Higher-detail building exteriors, roof shapes, gardens, parking, plot selection and information panels.

**Individual House:** Detailed exterior/interior viewer, initially supplied by the existing Norbury website.

Do not load complete interior models at town scale.

## Technical Approach

The existing Norbury project uses Three.js, esbuild and SunCalc. Inspect it for reusable approaches, but treat it as a reference rather than a dependency.

Use Three.js in the new repository. Start with a lightweight static application deployable to GitHub Pages.

Prefer:

- GeoJSON or similar for geographic features and plot boundaries.
- JSON for development and plot metadata.
- Metres as the scene's spatial units.
- Source-backed map alignment.
- InstancedMesh, shared geometry and LOD where useful.
- Lazy loading of detailed assets.
- Relative asset paths compatible with `/wixams-3d/`.

Avoid introducing a backend, major UI framework, database or GIS engine until their need is demonstrated.

A reasonable initial layout is:

```text
wixams-3d/
├── index.html
├── src/
│   ├── main.js
│   ├── scene/
│   ├── data/
│   └── ui/
├── public/
│   └── data/
├── docs/
│   └── sources.md
├── tests/
├── package.json
└── README.md
```

Adjust this structure if the actual implementation warrants something simpler.

## Geographic Data and Accuracy

Start with official Wixams masterplans, individual developer site plans and approved Council planning drawings.

Potential references include:

- https://www.wixams.town/maps-plans/
- https://www.wixams.town/maps-plans/interactive-map/
- https://www.ordnancesurvey.co.uk/products/os-open-map-local
- https://www.openstreetmap.org/

Establish a consistent geographic coordinate system and transform it into a local metre-based Three.js scene.

Keep separate records for:

- Verified geographic footprints.
- Approximate illustrative geometry.
- Proposed or unapproved development.
- Unknown building geometry.

Do not invent house positions or dimensions to make the scene appear complete.

## Plot Information

Each plot should have a stable identifier and independently stored planning, construction and sales status.

For example:

```json
{
  "id": "willow-grove-barratt-476",
  "village": "willow-grove",
  "developer": "Barratt Homes",
  "plotNumber": "476",
  "houseType": "Norbury",
  "constructionStatus": "unknown",
  "salesStatus": "unknown",
  "sources": [],
  "lastVerified": null,
  "detailViewerUrl": "https://cenzwong.github.io/web/norbury/"
}
```

Statuses shown above are placeholders, not verified current observations.

Sales data must not be treated as construction evidence. Each status requires a timestamp and source.

Do not publish private purchase records or reservation documents.

## User Interface

Provide:

- Whole-town aerial 3D navigation.
- Village/development selector.
- Search by plot number and house type.
- Click-to-select plots.
- Hover and selected-building highlights.
- Plot information panel.
- Planning, construction and sales filters.
- Natural-colour and status-overlay modes.
- Compass and camera reset.
- Responsive desktop/mobile controls.

The first version should allow users to navigate between Town View and Willow Grove without reloading the entire application.

## Norbury Integration

Preserve the Norbury viewer in its original repository.

For the first implementation:

- Plot 476 links directly to the existing Norbury viewer.
- Provide a way to navigate back to the Wixams Explorer.
- Maintain selection and camera context where reasonably possible.

Do not copy the entire Norbury application into the new repository.

Only consider extracting shared model components or moving assets after a clear reuse requirement has been demonstrated.

## Implementation Priorities

### Phase 1 — Working Town Viewer

Implement:

- Three.js aerial scene.
- Source-grounded Wixams village regions.
- Basic roads, terrain and building massing.
- Camera controls.
- Village selection.
- A simple, polished UI.
- GitHub Pages deployment.

**Acceptance:** The viewer loads publicly, supports navigation and does not misrepresent approximate geography as verified data.

### Phase 2 — Willow Grove Plot Explorer

Prioritise the area around Plot 476.

- Import and align reliable site plans.
- Add plot-level geometry where verified.
- Implement plot selection and detail panels.
- Add independent planning, construction and sales filters.
- Integrate the Norbury viewer link.

**Acceptance:** A selected plot maps to the correct real-world location and sourced metadata.

### Phase 3 — Other Wixams Developments

Expand to:

- Lakeview
- Remaining Willow Grove parcels
- Cromwell Place
- Greenway View
- Royal Gardens
- Harrowden Green / Brook Meadows
- Future development areas

Reuse the same geographic and plot data conventions.

### Phase 4 — Optional Advanced Features

Only after the core viewer is useful:

- Historical construction timeline.
- Future development scenarios.
- Street-level navigation.
- Solar and shadow simulations.
- More detailed architectural assets.
- Deeper integration with individual house viewers.

Do not build these prematurely.

## Verification

Before completing:

- Test the production build at the GitHub Pages subpath.
- Verify that navigation, selection and filtering work.
- Ensure plot IDs are stable and unambiguous.
- Check data quality and source attribution.
- Confirm unknown information is not presented as fact.
- Measure rendering performance.
- Check desktop and mobile layouts.
- Ensure the original Norbury viewer remains unaffected.
- Document source licensing and any known geographic inaccuracies.

## Execution Instructions

1. Inspect `cenzwong/wixams-3d`.
2. Inspect the existing Norbury source only for relevant patterns.
3. Identify usable official geographic and site-plan sources.
4. Implement a minimal, visually coherent Town Viewer.
5. Add verified Willow Grove plot interactions.
6. Build, test and document the result.
7. Deploy through GitHub Pages.
8. Report completed features, test results and unresolved data gaps.

Make incremental commits and use a feature branch / pull request for review.

Do not fabricate data or expand into unrelated functionality merely to make the application look more complete.

**The deliverable is an independent, reliable Wixams 3D planning explorer with a foundation for future development, not a duplicated Norbury website.**


The SVG plot detail card now shows a bedroom count when the selected Abbey type has a direct publisher match. The regression and build passed locally; Pages run [413](https://github.com/cenzwong/wixams-3d/actions/runs/52834298474) passed the full test suite, reproducible data check, build and deployment. Navigation browser run [22](https://github.com/cenzwong/wixams-3d/actions/runs/52834298384) passed.


The latest local batch expands first-party Abbey type links to 26 source plot
labels, with 22 unambiguous bedroom counts (11 two-bedroom plots). The four
unknown-bedroom plots are three Oxford and one Pembroke. Data reproducibility
and build pass locally. Full local tests are sandbox-limited: 58 pass and three
Python-spawning files fail with `spawnSync python3 EPERM`; this batch still
needs a full CI run and browser verification after publication.


Verification update for the Abbey evidence expansion: Pages run [415](https://github.com/cenzwong/wixams-3d/actions/runs/52837396872) passed the full test suite, reproducible data check, build and deployment. The added `budgetResults` regression confirms 11 Abbey plots with two bedrooms and 129 with unknown bedroom data; run [416](https://github.com/cenzwong/wixams-3d/actions/runs/52837887661) passed the same checks and deployment. Browser review of the deployed SVG fallback confirmed the new picker labels and Plot 29 bedroom detail/link.


Latest local batch adds live first-party asking/status observations to Abbey
plot records. The price range for mapped five-bedroom Stewart homes is
£600,000–£605,000 asking; mapped three-bedroom Plot 209 is £400,000 asking.
Plot 29 is a two-bedroom-plus-study house at £365,000 asking. Current Maple
Plots 61–62 are one-bedroom homes at £240,000 each. There is still no current
plot-matched price for the two-bedroom apartment type. This batch also extends
type matches to plots 61–62, for 28 direct matches and 24 known bedrooms; the
2-bedroom filter remains 11, with 127 bedroom-unknown outlines.
`npm run data:check`, build, and the focused Abbey/navigation tests pass
locally. Full GitHub Actions validation and deployed browser review remain
pending.


### Budget coverage clarification · 30 December 2026

The budget panel's village filter omitted Lakeview because no Village 1
developer plot records exist. Added a concise coverage note: the source
inventory has 1,407 OSM building features there, but no plot labels, named
home types or plot prices. OSM features are not counted as priceable homes.
The focused budget tests, build and reproducible-data check pass. Browser
review was on the deployed SVG fallback (zero canvas/WebGL context); the note
documents a source gap and does not resolve Lakeview coverage. Historical
developer plans are still required.


### Plot 476 Norbury source recheck · 30 December 2026

ChatGPT Search found Barratt's current standard Norbury description and plan.
It confirms the general three-storey, three-bedroom type and room arrangement,
but Barratt labels its images illustrative and says final elevations may
differ. No external dimensions or Plot 476 variant link was found on the
development page. Keep the existing 4.06 × 9.00 m footprint illustrative and
unchanged pending a plot-linked drawing or schedule. See the [area review](qa/area-and-block-review.md#plot-476--current-first-party-norbury-reference).


### M1 DWH apartment identity follow-up · 30 December 2026

ChatGPT Search found current first-party DWH Willow Grove pages, but no
first-party floor plan or plot schedule matching the third-party “Wixams
Falkirk” two-bedroom listings for plots 23–28. Official Plot 32 is identified
as an Easthorpe maisonette. Keep the Falkirk media mapping unassigned until a
matching schedule or brochure is available. See
[media review](qa/home-media-review-notes.md#m1-follow-up--dwh-apartment-identity-check).


### Tilia listing integration · 30 December 2026

The data generator and public plan records now include five current Tilia
plot-specific asking observations. Advertised areas remain opt-in reference
estimates because the publisher does not state measurement basis or garage
inclusion. Result rates show one decimal and filter caps compare the full
calculated value. Plot 77 is £340.4/ft² and does not pass a £340 cap. The
recorded data and evidence are in [the area review](qa/area-and-block-review.md#tilia-live-plot-listings--30-december-2026).



### Current checkpoint · 30 December 2026

The latest main commit before this batch, 892b1ace, passed Pages run [456](https://github.com/cenzwong/wixams-3d/actions/runs/52855287142): build, all GitHub tests, reproducible data check, and deploy. Local npm test produced 59/62; the three failures are the cloud sandbox's Python-spawn EPERM cases, not assertion failures. The new SVG source/area-card regression and Tilia listing tests pass locally, and the production build and diff check pass.

Live-browser review at 1180 × 740 used the deployed SVG fallback. Tilia Homes returned 55 records, five dated asking prices and 50 records without price evidence. With reference-area mode enabled, the visible asking rates were £332.6, £340.4, £363.8, £381.8 and £391.7 per ft². A £340 cap retained Plot 68 as a possible match, with 50 area-unknown records reported separately. Plot 68's card displayed its type, bedroom count and asking price. A follow-up change makes both renderers expose a safe direct price-source link and a clearly labelled reference-area source/basis.

No qualifying completed transaction sample was found in the repository or the focused search. HM Land Registry's official Price Paid Data remains the correct transaction source, but each row still needs a reliable dwelling/bedroom/tenure match. Current listings and Sold STC advertisements remain separate. See [the Tilia listing and price review](qa/tilia-listing-price-review.md) and [the comparable-sales note](qa/comparable-sales.md).

The hard blockers remain: plot-linked garden/parking schedules and seam controls, approved road kerbs and missing plan revisions, physical/screen-reader and GPU WebGL checks, publisher reuse rights/variant identity, completed-sale matches, and unit-level internal areas/tenure. Continue independent UI and data-quality work while keeping those records explicitly unknown.


### Current checkpoint · 31 December 2026, 10:49 UTC

Added the first-party DWH Wixams Falkirk snapshot for plots 23–28 as a dated
last-listed asking range of £242,250–£249,491; all six were Reserved on
25 December. The app shows the range and feed source in both renderers, while
the group stays unknown for per-home budget and £/ft² matching. The SVG card
check passed at 390 × 844 and the WebGL card check passed at 1440 × 844 using
SwiftShader; screenshots and source notes are in the [Willow Grove review](qa/willow-grove-price-range-review.md).

`npm run data:check`, `npm test` (286/286), and `npm run build` pass. The
corrected main commit [70485b7](https://github.com/cenzwong/wixams-3d/commit/70485b76154229f28f45f9dffc1b524354f2085f)
passed Pages run [470](https://github.com/cenzwong/wixams-3d/actions/runs/52950695034).
The deployed data endpoint returns the recorded range, and both deployed
browser checks pass. The council record still returns HTTP 503 and its search
page returns HTTP 403; no garden, road or plan geometry changed. S1 remains at
zero qualifying transactions. M1 still needs a plot-linked plan and image
rights. All six issues remain open pending their evidence/device acceptance
criteria.


## B1 / M1 · Abbey Gascoyne listing check · 31 December 2026

The official [Gascoyne type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-gascoyne/) identifies a two-bedroom coach house and names Royal Gardens plots 27 and 39 as sold. The canonical generator now maps both plots to that type and dated status. The listing publishes no current asking price and no numeric whole-home floor area, so neither value was added. Keep these records out of the two-bedroom-flat estimate and £/ft² categories.

M1 publisher links now cover 100 of 103 developer/type groups. Oxford 605–606 and Wixams Falkirk 23–28 remain residential resource gaps; the third unlinked group is garages. The Gascoyne page does not establish plot-specific elevation/handing or reuse permission. See the [area review](qa/area-and-block-review.md#abbey-gascoyne--current-publisher-check--31-december-2026) and the [home-media coverage report](qa/home-media-coverage.md).


## Continuation checkpoint · 2026-12-31

Rechecked six exact DWH Willow Grove plot pages through ChatGPT Search and used the first-party pages as current asking-price evidence. The data source and generated developer-plan output are refreshed for those six exact parcel/plot/ID/URL matches only, with tests guarding stale or cross-phase plot numbers. Issue #7 gains current listing examples but remains open: no qualifying achieved-sales sample, Plot 165 has a two-unit mapped record, and the two-bedroom group remains last listed as reserved. Issue #8 remains open because no numeric internal area was published. Issue #6 gains a specific Plot 233 hero-alt/bedroom conflict; the image stays unassigned. Issue #4 gains an explicit same-number Plot 60 route guard; no seam alignment has been changed. See [price evidence review](qa/willow-grove-price-range-review.md) and [media notes](qa/home-media-review-notes.md).


## R8/R9 drawing lead · 31 December 2026

A CBC committee report confirms CB/20/04695/RM as the separate reserved-matters approval for 56 R8/R9 plots, decided 22 April 2021. The committee pack includes candidate drawing WIXRP-MCB-ZB-ZZ-DR-A-0233 P4, dated 19 July 2021, but it carries a sketch/no-consultation disclaimer and is not tied to the approved-plan list in the evidence available. The separate CB/26/02260/DOC condition-discharge case concerns CB/20/04133/RM; do not conflate them. Keep geometry, road, parking and private garden lines unchanged pending the approved drawing schedule and independent alignment. See [retrieval review](qa/r8-r9-source-retrieval-review.md).


## Source blocker follow-up · 31 December 2026

The R8/R9 P4 drawing list found in the 2 November 2021 committee report is attached to the separate CB/20/04133/RM report section; it does not identify the approved drawing schedule for the earlier CB/20/04695/RM approval. No exact-case decision notice or approved-plan list was found. Keep R8/R9 geometry unchanged. DWH Plot 233 is explicitly three-bedroom on its plot page, but its hero alt says Ingleby_4bed; DWH's generic Ingleby page describes a four-bedroom design, so no image assignment is justified. DWH Plot 165's exact page states the area measurement basis but no numeric total, and its mapped record has two units. Issues #3, #6 and #8 remain open for these evidence gaps. Details: [R8 review](qa/r8-r9-source-retrieval-review.md), [media review](qa/home-media-review-notes.md), [price review](qa/willow-grove-price-range-review.md).


## S1 unit-tenure check · 31 December 2026

Rechecked the current official ExtraCare Wixams page. Its two-bedroom example shows £185,000 for a 50% share and a separate market-rent example from £2,701 per month, but neither is tied to apartment numbers 141, 214 or 247. The official page therefore adds category context without resolving unit-level tenure. No comparable was admitted and no estimator output changed; S1 stays open for five verified full-market sales per group.


## Continuation checkpoint · 31 December 2026 · mobile budget panel

Fixed the phone-width overlap between a selected plot card and Budget & results: on widths up to 600px the card tucks away while the budget panel is open, shows a restore cue, and returns when the panel closes. The live SVG fallback review at 390 × 670 CSS pixels confirmed the cue and restored Plot 129 card. Navigation browser [run #32](https://github.com/cenzwong/wixams-3d/actions/runs/53056570584) and Pages [run #565](https://github.com/cenzwong/wixams-3d/actions/runs/53056570672) succeeded, including the full test job and deployment. Evidence: [navigation review](qa/navigation-browser-review.md).

Ticket #5 gains responsive layout evidence but remains open for physical touch, screen-reader, real GPU WebGL and moving-camera acceptance. Ticket #8's current mobile panel shows price and £/ft² bounds and the verified/reference-area control; DWH R6–R7 still has no verified internal areas. No geometry, property evidence or area values changed. Source-backed boundaries, alignment, completed-sale comparables, tenure, exact media variants and plot-specific areas remain the independent blockers recorded above.


## Continuation checkpoint · 31 December 2026 · Village 2 official schedule lead

A targeted ChatGPT Search pass found an official CBC committee report for CB/20/04133/RM. Its recommended condition 11 names site-layout sheets 0230–0233 P4, boundary/surface sheets 0237–0239 P4, parking sheets 0244–0246 P4, Garden Areas Plan 0247 P3 and Adaptable Highways Plan 0248 P3. The report separately says that 56 R8/R9 homes were approved earlier under CB/20/04695/RM; do not treat the 04133 schedule as the R8/R9 approval schedule. The actual drawings and signed notice remain unverified. Cloud Chrome reported a timeout at the cross-checked PlanTech key 646424 and a 403 at the Council register gateway. Full record: [R8/R9 source review](qa/r8-r9-source-retrieval-review.md).

This provides a parcel-scope retrieval lead for #3 and #4 but no traceable geometry. Garden, parking, road and footprint data remain unchanged pending the final notice, actual drawing sheets and independent controls.


## Continuation checkpoint · 2027-01-01 · mobile accessibility and source status

Committed `f6cf5b1` adds focus transfer when opening mobile budget filters from a selected plot card, marks the restore cue as a polite status, and extends the 390 px keyboard regression. Navigation browser [run #33](https://github.com/cenzwong/wixams-3d/actions/runs/53059340973) and Pages [run #568](https://github.com/cenzwong/wixams-3d/actions/runs/53059340952) passed. A live 390 × 670 responsive SVG fallback review observed the budget cue and restored Plot 129 card. This does not establish screen-reader or physical-device behavior.

A fresh search also reopened the official council-hosted candidate 0233 P4. The file itself marks its schedule as a sketch and says there was no planning-authority consultation; its P4 date postdates CB/20/04695/RM. Candidate access is confirmed, approval linkage is still missing. Keep R8/R9 geometry unchanged and retain #3/#4 as open. The complete distinction is in the [retrieval review](qa/r8-r9-source-retrieval-review.md#official-candidate-sheet-status-recheck--1-january-2027).


## Evidence checkpoint · 2027-01-01 · unresolved publisher media

Third-party search surfaced a Plot 605 Oxford listing and Wixams Falkirk flat listings for plots 23–25 and 28. Their developer-site links and current publisher pages do not identify an exact Oxford/Falkirk image variant or grant reuse permission. Keep the groups unlinked and the images unassigned. The Plot 605 aggregator price conflicts with the current general Barratt Willow Grove range and carries Sold STC status, so it is not budget or completed-sale evidence. No price or media data changed. Review: [media notes](qa/home-media-review-notes.md#oxford-and-wixams-falkirk-media-cross-check--1-january-2027), [price notes](qa/willow-grove-price-range-review.md#plot-605-oxford-third-party-listing--1-january-2027).


## Data-check recovery · 2027-01-01

Pages [run #570](https://github.com/cenzwong/wixams-3d/actions/runs/53060420238) caught manual text appended to the generated `docs/qa/home-media-coverage.md`. Commit [47c02b8](https://github.com/cenzwong/wixams-3d/commit/47c02b8e3a41b2a2213ad9e3318cebbeb656bf0a) restored the generated report from the last clean tree; Pages [run #571](https://github.com/cenzwong/wixams-3d/actions/runs/53060587791) then passed data-check, build, tests and deployment. Put manual source notes in `docs/qa/home-media-review-notes.md`, backlog or handoff, and change the generator when the generated report itself needs a new field.


## M1 name collision follow-up · 2027-01-01

“Oxford” search results under Barratt's shared asset domain identify Redrow house brochures, and DWH “Falkirk” results can describe a Scottish location. These do not match the Wixams plot groups. No image or floor plan was assigned. Exact variant and reuse-rights evidence remains open for issue #6. See [media review notes](qa/home-media-review-notes.md#house-type-name-collision-check--1-january-2027).


## B1 pagination checkpoint · 2027-01-01

Commit [de4fa31](https://github.com/cenzwong/wixams-3d/commit/de4fa31e6314de823340536e1efbf4b212945b0b) keeps keyboard focus in the budget result list after “Show more”. Navigation browser [run #34](https://github.com/cenzwong/wixams-3d/actions/runs/53061837886) passed its mobile keyboard check. Pages [run #574](https://github.com/cenzwong/wixams-3d/actions/runs/53061837868) passed data-check, build, tests and deployment. This closes the focus-loss defect, not B1's evidence gaps; exact areas, measurement basis and tenure remain missing.
