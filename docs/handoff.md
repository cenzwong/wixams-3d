## R8/R9 retrieval lead and live B1 keyboard check · 1 January 2027, 14:16 UTC

A fresh ChatGPT Search pass found a current third-party index entry for [CB/26/02261/DOC](https://planindex.co.uk/planning-applications/central-bedfordshire/parish/houghton-conquest), reported granted for Condition 2 of CB/22/02553/RM at Parcel R8. The Houghton Conquest Parish Council minutes say that parent case concerned two homes with parking, landscaping, access, appearance, layout and scale. This is a retrieval lead for that separate two-home case; the official Systemkey 646424 URL could not be opened in ChatGPT Search. It does not supply a decision attachment or plan revision and must not be joined to the separate 56-plot CB/20/04695/RM scheme.

The Council’s 2 November 2021 officer report for CB/20/04133/RM also describes the broad R8/R9 street typologies: Rural Edge private drives, access streets, shared surfaces and mews. It separately identifies 04695/RM as the approved 56-plot case. That qualitative context cannot establish plot edges, kerb positions, parking bays or the separate 04695 approved-sheet schedule. Keep G1–G3 and A1–A2 geometry gates open.

A live check of the deployed SVG interface opened Budget & results and reached the Max £ field by keyboard tab navigation. The shared desktop then reported that no AT-SPI provider was connected while entering a value; the field remained Any. No zero-result state or clear-and-restore interaction was verified, so the B1 keyboard empty-state criterion remains unchecked. The view still showed 1,538 records, including 1,085 with insufficient evidence before budget limits. No code, data or geometry changed and no tests were run in this documentation-only batch. See [R8 Council-record review](qa/r8-council-record-review.md) and issue [#8](https://github.com/cenzwong/wixams-3d/issues/8).

## DWH sitemap cross-check for Willow Grove plots 23–28 · 1 January 2027

ChatGPT Search opened the current first-party [DWH sitemap](https://www.dwh.co.uk/sitemap/). Its Willow Grove section lists plots 1, 2, 20, 60, 162, 165, 169, 180, 188, 223, 224, 225, 231, 233 and 237; it does not list 23–28. The same sitemap lists Plot 24 under other DWH developments, confirming that the number alone cannot identify a Wixams home. This is a current sitemap snapshot, not evidence that the six flats were never listed or proof of their exact type. Keep the third-party Plot 24 / The Stirling page as an unjoined, off-market lead; do not add a type variant, image, price, tenure or area. The existing 25 December 2026 group price range remains last-listed evidence only. See [media review notes](qa/home-media-review-notes.md) and [Willow Grove price review](qa/willow-grove-price-range-review.md).

## Official CBC planning-guidance route recheck · 1 January 2027

ChatGPT Search returned the Council's [view and comment guide](https://www.centralbedfordshire.gov.uk/planning-and-building/view-and-comment-planning-applications). It describes lookup by application reference/address and an alternative My Maps → Planning Control → select the site and reference route for application documents. Direct Cloud Chrome navigation to the guide returned HTTP 403 with a CloudFront “request blocked” page; one reload returned the same response. This is an access failure on the guidance page, not a decision or attachment result for CB/20/04695/RM, CB/26/00303/NMA or CB/26/02260/DOC. No approved drawing list, NMA drawing or plot crosswalk was obtained. Keep garden, road, kerb and parking geometry unchanged. See the [R8 Council record review](qa/r8-council-record-review.md).

## G1 validation and renderer-parity criteria · 1 January 2027

The passing [Pages workflow 636](https://github.com/cenzwong/wixams-3d/actions/runs/53148066030) includes garden regressions that withhold self-intersecting and degenerate rings, reject overlaps with other gardens/buildings and road centerlines, verify candidate/published overlays for a corner, terrace and shared block at context/detail zooms, and compare SVG vertices with the corresponding 3D garden mesh. These tests support the two issue #3 criteria now checked. No geometry changed. Plot-by-plot source/revision crosswalks and the remaining G2/G3 review rows are still open. See [garden review tests](../tests/garden-review.test.mjs), [renderer parity tests](../tests/plan-renderer-parity.test.mjs), and [garden overlay index](qa/garden-overlays/README.md).

## S1 and B1 regression criteria verified · 1 January 2027

Pages workflow [635](https://github.com/cenzwong/wixams-3d/actions/runs/53147697161) on commit [0f74f1e](https://github.com/cenzwong/wixams-3d/commit/0f74f1ee4229de3d2f40a1117ec2e54a27abc567) passed build, the full test suite, reproducible data checks and deployment. The S1 fixture tests verify the four-versus-five threshold for two-bedroom flats and three- and five-bedroom houses, reject duplicate, stale, partial-share and unverified records, test development-first/Wixams fallback, and check the reported median and range against hand-calculated data. Those test criteria are complete; production still has zero eligible matched sales.

The B1 fixture verifies £360,000 ÷ 900 ft² = £400/ft² at an inclusive cap, rejects a lower cap, classifies partial-share, multi-unit, missing, zero and block areas as unknown, separates possible from asking matches, and sorts known rates before unknowns. These arithmetic/test criteria are complete; plot-specific measured areas and full rendered pin/list/device acceptance remain open. See [comparable-sales tests](../tests/comparable-sales.test.mjs) and [price-evidence tests](../tests/price-evidence.test.mjs).

## N1 browser-emulation acceptance sync · 1 January 2027

The navigation workflows [53086050761](https://github.com/cenzwong/wixams-3d/actions/runs/53086050761) and [53088562559](https://github.com/cenzwong/wixams-3d/actions/runs/53088562559) exercised SVG and SwiftShader WebGL at 390px and desktop widths, village → zone → developer navigation, shared selection/history, reload/reset, mobile-tap emulation and keyboard focus through the selected plot and budget panel. The first three issue #5 acceptance items are now checked against that evidence. The direct live SVG history review is recorded in [navigation-browser-review.md](qa/navigation-browser-review.md). Physical touch, screen-reader, hardware WebGL and moving-camera walking remain open; a `dim=3d` URL mounted SVG fallback in Cloud Chrome, so issue #5 stays open.

## B1 Plot 129 reference-area follow-up · 1 January 2027

The exact Plot 129 / The Bower A listing provides an 807 sq ft marketing reference, but its page is no longer on the market, says Sold STC, and warns that measurements are guidance only without stating a measurement method. The generated map stores it in opt-in `areaReference` only; `internalArea`, price and £/ft² remain unknown. See the [area review](qa/area-and-block-review.md#abbey-plot-129-listing-area-reference--1-january-2027). The automated regression verifies this boundary. A live SVG browser review confirmed the reference and caveat render on the selected Plot 129 card; the long note was shortened while the full source explanation stays in the area review. B1 remains open for a verified unit-area basis, a matched price snapshot and tenure.

## R8 garden amendment recheck · 1 January 2027

A fresh ChatGPT Search pass found the third-party [CB/26/00303/NMA record](https://plota.co.uk/application/25xwfjel), which reports approval on 31 March 2026 for garden-plan changes to plots 29–32 under CB/20/04133/RM. Its linked official Council record is Systemkey `644460`. Opening that link through Search returned “URL ... is not accessible via this tool”; the prior shared-browser attempt returned HTTP 503. The Council decision attachment, approved drawing number/revision, affected parcel and plot-to-model-ID crosswalk remain unread. This does not prove the documents are absent and does not support a geometry change. Keep G1–G3 open pending the approved drawing and independent source controls; see the [R8 Council-record review](qa/r8-council-record-review.md).

## Abbey plan dimensions check · 1 January 2027

The current first-party [The Usher A page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-usher-a/) lists Plot 29 as available at £365,000 and provides room dimensions only; it gives no total internal area or whole-home measurement basis and says its dimensions are guidance. The [The Bower page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-bower/) lists Plot 19 at £315,000 and has a plan image but no numeric whole-home area. Keep both £/ft² results unknown; do not sum selected room dimensions into a whole-home area. Images remain publisher resources with no reuse permission established.

## CBC public-viewer access retry · 1 January 2027

Cloud Chrome navigation to the Central Bedfordshire public viewer for CB/20/04133/RM returned HTTP 403 and the visible text “Your request was blocked”. One reload returned the same page. This is an access denial on the public viewer, separate from the HTTP 503 on PlantTech Systemkey 646423; it does not establish that the planning record or drawings are absent. No decision or attachment was read.

## R8/R9 source checkpoint · 1 January 2027

The Council's 2 November 2021 officer report for CB/20/04133/RM names proposed layout sheets 0230–0233 D5-P4, boundary/surface sheets 0237–0239 D5-P4, parking 0244–0246 D5-P4, Garden Areas 0247 D5-P3 and Adaptable Highways 0248 D5-P3. This is a retrieval index, not the final approved schedule or sheet images. Houghton Conquest Parish Council's 2022 minutes report a separate CB/22/02553/RM approval for two R8 dwellings. Its 2023 agenda identifies CB/23/02443/VOC as a proposed Condition 11 variation for house-type substitutions across R1a/R6/R7/R8/R9; its final schedule is unread. Exact-number searches returned the committee report, not the sheets. The official 646423 council record still returns HTTP 503. Keep geometry unchanged pending the decision and variation schedules, actual sheets, printed-plot/model crosswalk and independent registration controls. See [R8 council review](qa/r8-council-record-review.md).

## DWH Plot 22 type correction shipped · 1 January 2027

Commit [4ee3c95](https://github.com/cenzwong/wixams-3d/commit/4ee3c95902515f7f80d1a99902725f9ad58c384b) corrects mapped Plot 22 from House to Maisonette, records the exact indexed DWH Plot 22 source and its current redirect, and leaves the 25 December sales fields and unknown area untouched. It also corrects the Plot 165 enrichment mapping to one home and updates the frozen-input manifest. No image was copied and no geometry changed.

Pages run [53086050776](https://github.com/cenzwong/wixams-3d/actions/runs/53086050776) passed build, all 302 tests, data-check and deployment. Browser navigation/price-evidence run [53086050761](https://github.com/cenzwong/wixams-3d/actions/runs/53086050761) passed. Issues [#6](https://github.com/cenzwong/wixams-3d/issues/6) and [#8](https://github.com/cenzwong/wixams-3d/issues/8) remain open for media variants/rights, exact plot areas and full filter/device acceptance.

The R8/R9 source blocker remains: no final 04133/RM or 04695/RM notice or separate approved-plan schedule surfaced; 0233 P4 retains a P3 schedule heading and accuracy/use disclaimer. No garden, parking or road geometry changed. Continue G1–G3 only after the decision/drawing schedule and plot crosswalk are verifiable. See [issue #3](https://github.com/cenzwong/wixams-3d/issues/3) and [R8 review](qa/r8-council-record-review.md).

## B1 · budget sorting regression · 1 January 2027

Added coverage for ascending and descending £/ft² ordering, price ordering, and placing records with unknown unit area after records with known rates. The test commit [423f6b5](https://github.com/cenzwong/wixams-3d/commit/423f6b5806ec945f9c2d0aefb45fc31b8e898ddf) passed [Pages run 603](https://github.com/cenzwong/wixams-3d/actions/runs/53082022314): data check, test suite, build and deploy. This verifies the sorting function; combined live-panel, pin, device and assistive-technology acceptance remains open.

## Decision-record search recheck · 1 January 2027, 03:20 UTC

The search recheck docs commit [c33090b](https://github.com/cenzwong/wixams-3d/commit/c33090b208e82593075d202309def13ff5cf70b1) passed [Pages run 601](https://github.com/cenzwong/wixams-3d/actions/runs/53081610255), including data-check, tests/build and deployment.

No final decision notice or separate approved-plan schedule surfaced in focused ChatGPT Search queries for CB/20/04695/RM or CB/20/04133/RM. The Bedford Borough search result was a housing-monitoring report. The already-open Central Bedfordshire record key 646423 still shows HTTP 503 / upstream connection timeout. Do not repeat that exact route without a changed access condition. This adds no geometry evidence; continue independent ticket work while the approved revisions and crosswalk remain open.

## R8/R9 source recovery update · 1 January 2027

The Council-hosted 0233 P4 plan is now discoverable in the 2 November 2021 committee pack for CB/20/04133/RM. The report recommends approval and names 0230–0233 P4 site layouts, 0244–0246 P4 parking, 0247 P3 gardens and 0248 P3 highways; its late sheet requires removing visitor bay VP221 from 0231 P4 and adds N26/N26A refuse-turning conditions. The report’s planning-history table separately records CB/20/04695/RM (56 R8/R9 plots) as approved 22 April 2021.

This resolves part of the retrieval blocker: one exact sheet has been found, but the committee report is not the final decision notice, the extracted 0233 schedule says P3 while its title block says P4, and the earlier 56-plot case still needs its own approved-plan list. The extracted type-area table disclaims accuracy, planning consultation and financial/commercial use. No geometry, parking, roads, prices or areas changed. Next: confirm both decision notices and later VOC/NMA/DOC schedules; obtain inspectable approved sheets and revision crosswalks; then compare independent controls and model plot IDs before applying any geometry. See [R8 review](qa/r8-council-record-review.md), [backlog](backlog.md) and [area review](qa/area-and-block-review.md#r8r9-committee-pack-schedule-is-not-plot-area-evidence--1-january-2027).

## B1 · DWH Moreton unit and area reference · 1 January 2027

Plot 165's exact DWH Willow Grove page says it is one detached five-bedroom Moreton; corrected the mapped residential unit count from 2 to 1. Its £835,000 asking price now enters full-home budget filtering. A separate DWH five-bedroom Moreton at Corinthian Place was advertised at 2,361 ft², with the DWH internal-face-of-blockwork basis. The DWH Plot 1 URL now redirects and its OnTheMarket copy is marked off market, so the number is stored only as an opt-in type reference. Plot 165 has no verified numeric area; reference-mode £/ft² remains estimated/possible, and tenure/sale comparables are unresolved. Commit [75f82ff](https://github.com/cenzwong/wixams-3d/commit/75f82ff3b93f37d4f76437a01c51f6d51840e108) passed [Pages run 576](https://github.com/cenzwong/wixams-3d/actions/runs/53065777271), including build, tests, data check and deploy. The live deployed URL passed the SVG mobile filter/card and desktop WebGL card checks at 390 × 844 and 1440 × 844. Tests: `tests/price-evidence.test.mjs`. Details: [budget browser review](qa/budget-filter-browser-review.md), [area review](qa/area-and-block-review.md#dwh-moreton--plot-165-unit-count-and-area-reference--1-january-2027), [listing review](qa/willow-grove-price-range-review.md#exact-plot-165-floor-area-recheck--31-december-2026). No geometry changed.

Rechecked the DWH two-bedroom Plot 31 Belstead lead against the current Willow Grove overview. The DWH available-homes list now shows three-, four- and five-bedroom homes; the indexed Plot 31 page is stale and resolves to the general development page. Third-party Plot 31 copies conflict on price and one is explicitly off market, so none establishes a current asking price or availability. Keep the currently available two-bedroom-flat task open and do not refresh this record from those copies. See [the dated recheck](qa/willow-grove-price-range-review.md#plot-31-belstead-availability-recheck--1-january-2027).

## B1 · Abbey Royal Gardens current two-bedroom listings · 1 January 2027

Added current first-party asking prices for mapped Plot 19, The Bower, a two-bedroom coach house at £315,000, and Plot 29, The Usher A, a two-bedroom house at £365,000. Both show as available on the exact publisher type pages. Their areas and £/ft² remain unknown; they are not flats or sold comparables. `tests/price-evidence.test.mjs` covers the stable plot IDs and price/area behavior. See [area review](qa/area-and-block-review.md#abbey-royal-gardens--current-two-bedroom-asking-listings--1-january-2027).

After the deterministic data-record correction, Pages run [582](https://github.com/cenzwong/wixams-3d/actions/runs/53071436102) passed data-check, tests, build and deploy on [57ddd73](https://github.com/cenzwong/wixams-3d/commit/57ddd739f3c22df21d2989c14577b1eca287327d). Navigation browser [run 36](https://github.com/cenzwong/wixams-3d/actions/runs/53071436164) passed route and selected-card checks at 390 × 844 and 1440 × 844.

## R8/R9 condition-record cross-check · 31 December 2026

ChatGPT Search re-opened the separate PlanIndex detail pages for CB/26/02261/DOC (reported granted for R8 under CB/22/02553/RM) and CB/26/02260/DOC (reported awaiting decision for R6/R8/R9 under CB/20/04133/RM). Their current council-link targets are Systemkeys 646424 and 646423. The Council's 2 November 2021 committee report for the parent CB/20/04133/RM permission lists a proposed Condition 11 drawing schedule: layouts 0230–0233 D5-P4, boundaries/surfaces 0237–0239 D5-P4, parking 0244–0246 D5-P4, Garden Areas 0247 D5-P3 and Adaptable Highways 0248 D5-P3. This is a drawing index, not the final decision or sheet content. Direct navigation to key 646423 still returns HTTP 503; no later decision attachments or revision crosswalk were read. Keep garden, parking and road geometry unchanged until exact sheets and later decision schedules are available. See [review](qa/r8-council-record-review.md) and [issue #3](https://github.com/cenzwong/wixams-3d/issues/3).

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

## S1 Price Paid recheck · 31 December 2026

The official HM Land Registry Price Paid endpoint returned four 2026
Wixams Retirement Village flat/maisonette leasehold records: apartments 141,
214, 234 and 247. Three are Standard Price Paid records, while 234 is
Additional Price Paid and excluded. A Search result surfaced an archived
ExtraCare brochure copy that maps apartments 141 and 214 to two bedrooms and
247 to two bedrooms (large). The copy is third-party hosted and has no visible
revision or verified official download link. Tenure by apartment remains
unknown, so the three Standard records are bedroom-mapped candidates but are
not eligible full-market comparables. The production matched sample remains
zero. The typical apartment area in that brochure is not unit-specific and
does not support £/ft². See the [comparable-sales review](qa/comparable-sales.md).
Commit
[4c28795](https://github.com/cenzwong/wixams-3d/commit/4c2879520f79b889cc3dee317b0e03fb6aef5264)
passed Pages run [486](https://github.com/cenzwong/wixams-3d/actions/runs/52973359107).

The first-party [ExtraCare 2025 Wixams brochure](https://www.extracare.org.uk/app/uploads/2025/03/Better-Lives-Wixams-2025.pdf)
confirms 230 one- and two-bedroom apartments and lists outright ownership,
shared ownership and social rent as options. Its 80/20 sale/rent proportion
applies to all ExtraCare locations; it gives no tenure by apartment number.
The 141, 214 and 247 transactions remain candidate leads, with zero eligible
full-market comparables. Details are in
[comparable-sales evidence](qa/comparable-sales.md).

Commit [b501e18](https://github.com/cenzwong/wixams-3d/commit/b501e18fed9dbc4d5dc3f09a69b6c53e20a3bdd5)
passed Pages run [494](https://github.com/cenzwong/wixams-3d/actions/runs/52994469997),
including data check, full tests, build and deployment.

## R8 planning-source access · 31 December 2026

ChatGPT Search still finds only a third-party index for the condition-2
discharge; it now lists CB/26/02261/DOC as Granted. The council record has
returned HTTP 503 on the earlier, misidentified key 646423, and the official council register
page returned a CloudFront HTTP 403 in the shared browser. No decision notice
or approved drawing list was retrieved. Keep R8 boundaries and parking
unchanged; see the G1–G3 source note in [the backlog](backlog.md).

At 13:53 UTC, the council landing page still returned CloudFront 403 after one
reload. Its official [portal terms](https://www.centralbedfordshire.gov.uk/planning-and-building/view-and-comment-planning-applications/terms-and-conditions)
state that the online service is updated daily and exposes site plans,
drawings and decision notices. The same terms restrict further copies without
the copyright owner's permission. Search still did not surface an official
CB/26/02261/DOC record. Next unblock: retrieve the official condition decision,
approved drawing list and affected-plot crosswalk through the council service;
keep geometry unchanged until those are available and do not republish plan
copies without rights clearance.

At 15:46 UTC, the PlanIndex [application detail](https://planindex.co.uk/planning-applications/central-bedfordshire/cb-26-02261-doc)
exposed its official “View on the council portal” link with system key
`646424`. The index reports a 25 August decision and four documents on file;
these details remain third-party leads. The correct [council record URL](https://plantech.centralbedfordshire.gov.uk/PLANTECH/DCWebPages/acolnetcgi.gov?ACTION=UNWRAP&RIPNAME=Root.PgeResultDetail&TheSystemkey=646424)
timed out in the shared browser and could not be opened through Search. The
key `646423` belongs to a separate CB/26/02260/DOC record under CB/20/04133/RM,
covering Parcels R6/R8/R9 and conditions 1 and 2. Plota's 30 December snapshot
says it remains under consideration; its direct council link could not be
opened through Search. Neither record's official attachments have been read.
The distinction and direct links are in the [R8 council retrieval review](qa/r8-council-record-review.md).
No geometry changed. Evidence commit
[b3aa3a9](https://github.com/cenzwong/wixams-3d/commit/b3aa3a955a39b0f93c71e058ac945380be582756)
passed Pages run [496](https://github.com/cenzwong/wixams-3d/actions/runs/52995889059),
including full tests, reproducible data check, build and deployment.

The same parent permission has a separate indexed [CB/26/00303/NMA record](https://plota.co.uk/application/25xwfjel)
which says the approved amendment changes garden-plan details for plots 29–32.
Its exact portal link uses key `644460`, but Search could not retrieve the
official case. No drawing revision or parcel crosswalk connects those labels
to the model's R8 plots. Keep this as a retrieval lead and do not move geometry
from the index description.

R8 record-link correction commit
[4f803eb](https://github.com/cenzwong/wixams-3d/commit/4f803eb99efea99b9dfbadc8f9c5b4c4cf2d9558)
passed Pages run [492](https://github.com/cenzwong/wixams-3d/actions/runs/52993575647),
including data check, full tests, build and deployment.

The same 13:53 source review reopened Barratt's first-party [Willow Grove
page](https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/). Its
current home list omitted plots 605–606 and Oxford, and a focused official
domain search did not find a matching Oxford page. Keep those media links
unassigned; the current feed's omission does not disprove the mapped plots.

Documentation and the reusable map-review skill were updated in
[8a7cce8](https://github.com/cenzwong/wixams-3d/commit/8a7cce811311bbe396265411d776187ece342910).
Pages run [490](https://github.com/cenzwong/wixams-3d/actions/runs/52977278312)
passed the reproducible data check, full test suite, build and deployment.
No app, geometry or production evidence data changed.

Documentation and evidence follow-up [d9d90f4](https://github.com/cenzwong/wixams-3d/commit/d9d90f4f45b46c75c0857c1cc4c566d25663d350)
passed Pages run [488](https://github.com/cenzwong/wixams-3d/actions/runs/52975679042):
data check, all 289 tests, build and deployment. No production data or geometry
changed; visual regression was not applicable.

## N1/N2 browser regression refresh · 31 December 2026, 13:07 UTC

At code commit `55dac5e`, Chromium 156 passed the full location navigation
sequence in the built SVG fallback and WebGL/SwiftShader at 390 × 844 and
1440 × 844. Two additional stepped walk routes (Plot 476 → 475 and Cromwell
Plot 118 → 123) restored URL, selection, overhead camera state and keyboard
focus after Escape with indicative edges off/on. The screenshot set and
measured intervals are in the [navigation review](qa/navigation-browser-review.md)
and [walk review](qa/source-plan-walk.md). These are software-renderer,
automated checks: physical touch, screen-reader, continuous motion, fence
collision and GPU timing acceptance remain open. No geometry or listing data
changed. Evidence commit [a0da25b](https://github.com/cenzwong/wixams-3d/commit/a0da25b9521e17ce2767cdaf06be01622f282f5d)
passed Pages run [482](https://github.com/cenzwong/wixams-3d/actions/runs/52970614207),
including build, data check and deployment.

## B1 listing refresh and R8 access recheck · 31 December 2026, 12:18 UTC

Rechecked the first-party Abbey New Homes page for Royal Gardens Plot 29. It
still shows Available at £365,000 for The Usher A (two bedrooms plus a study).
Only Plot 29's listing observation date was refreshed. The local built SVG
card at 1212 × 886 shows the new date, asking price, publisher link and the
existing roof-geometry caveat. No plan geometry changed. A search-result
snippet disagreed with the opened page; the page's exact plot row was used.

The Central Bedfordshire My Central location search returned “No address
found” for the R8 application number and Ampthill Road location. Houghton
Conquest parish council minutes confirm the underlying CB/22/02553/RM
reserved-matters application for two dwellings and associated parking and
landscaping/access/layout details, but do not supply the 2026 condition-2
decision or an R8 garage/boundary schedule. Keep #3 open and do not change
garden or parking geometry. The currently available two-bedroom-flat task in
#8 also remains open; Plot 29 is a house.

An additional 31 December check of the Abbey Royal Gardens overview and The
Myrtle page found a general two-bedroom availability claim but no currently
available plot-linked Myrtle listing; Myrtle plots 60 and 134 are marked Sold
in the dated plot data.
The listed two-bedroom alternatives on the overview are a coach house and The
Usher A house. Do not use those categories to fill the two-bedroom-flat range.
Details are in the [Abbey plot/type review](qa/abbey-plot-type-linkage.md).

The 12:44 UTC B1 check also found ExtraCare's official [Wixams Village
two-bedroom apartment example](https://www.extracare.org.uk/properties/2-bed-apt-wixams-bedford/):
from £185,000 for a 50% shared-ownership share, with availability subject to
change and monthly charges/deferred fees. That is a type-level example, not a
plot asking price or whole-home value. It now appears on the existing
retirement-village zone card with its source. It is excluded from per-plot
budget and £/ft² matching. See the [ExtraCare review](qa/extracare-apartment-guide-review.md).

For this addition, `npm run data`, `npm run data:check`, all 289 tests,
`npm run build`, and `git diff --check` pass. Chromium / SwiftShader verified
the 1440 × 900 zone card and its caveats; the screenshot is in the ExtraCare
review. Commit [6686e9a](https://github.com/cenzwong/wixams-3d/commit/6686e9ae37ce8cb1d2d1dbfa7c651f2cdcd0cc41)
passed Pages run [480](https://github.com/cenzwong/wixams-3d/actions/runs/52968240859).
The deployed 1440 × 900 zone card includes the exact ExtraCare source link and
no page errors. No source-plan, plot, road, garden, or parking geometry changed.

`npm test` passed all 289 tests. `npm run data:check`, `npm run build`, and
`git diff --check` passed for this batch. Source links and remaining evidence
gaps are in the [backlog](backlog.md) and
[Abbey plot/type review](qa/abbey-plot-type-linkage.md).

## Source follow-up · 31 December 2026, 12:10 UTC

Planning-source retrieval note [407f4ce](https://github.com/cenzwong/wixams-3d/commit/407f4ce60b5ee4ddbc91d3b953896c7fbb25470e) passed Pages run [474](https://github.com/cenzwong/wixams-3d/actions/runs/52958638573).
Price-source label update [a71e717](https://github.com/cenzwong/wixams-3d/commit/a71e71786e5fbaf72129c17995c38626d4385d57) passed Pages run [52961780852](https://github.com/cenzwong/wixams-3d/actions/runs/52961780852) and navigation browser run [52961780830](https://github.com/cenzwong/wixams-3d/actions/runs/52961780830).

Rechecked the official DWH pages for two listed five-bedroom plots and four
listed three-bedroom plots; current plot prices and links are recorded in
the [Willow Grove review](qa/willow-grove-price-range-review.md). The pages
state the internal-area measurement method but do not publish numeric total
areas, so £/ft² remains unknown. No available plot-matched two-bedroom flat
was found: the DWH six-plot range is reserved in its dated snapshot, and the
official Abbey Myrtle page marks both listed two-bedroom maisonettes sold.

The current Bellway Brook Meadows page lists The Tailor from £365,000; an
older Tailor page has a £375,000 guide. The Tailor remains a £365,000–£375,000
house-type guide and now links to the current development page. Publisher guide
links are labelled by evidence level in both renderers. The local build and
data check pass, and all 289 tests pass. Chromium at 1212 × 886 verified the
SVG card. That session mounted the SVG fallback. The automated navigation
workflow passed its 390 × 844 and 1440 × 844 SVG and SwiftShader WebGL routes;
physical touch and screen-reader reviews remain open. See the
[Bellway source review](qa/bellway-guide-price-review.md).

For the R8 drawing blocker, My Central Bedfordshire My Maps and its Planning
Control layer loaded, but the location search did not resolve Wixams or the R8
site label. The direct council application-search page returned HTTP 403
(CloudFront). The CBC publicViewer URL in source metadata is blocked from
ChatGPT Search by robots.txt. A further focused ChatGPT Search for the
application and official council domain returned only the third-party index;
no official decision or drawing download was surfaced. No approved drawing
or decision was retrieved, and no geometry changed. `npm run data:check`, all
286 tests, and `npm run build` passed for
this documentation batch. No application code or data changed, so a new visual
regression capture was not applicable. Pages run [472](https://github.com/cenzwong/wixams-3d/actions/runs/52958033929) passed the documentation commit deployment; the application and data bundle are unchanged. Keep issues
[#3](https://github.com/cenzwong/wixams-3d/issues/3) and
[#8](https://github.com/cenzwong/wixams-3d/issues/8) open for their outstanding
evidence.

## Engineering handoff · 30 December 2026

### Source-plan walking and mobile navigation · 31 December 2026

See the [walk review, clip and mobile capture](qa/source-plan-walk.md). Escape now restores the selected source plan and focus. Recheck physical touch, spoken feedback and continuous motion on hardware. The data rebuild reproduced seven carriageway flags, 41 kerb contacts, four overlapping pairs, zero disconnected plan roads and connected access to Plot 476. The council record again returned HTTP 503. See the [backlog](backlog.md) for the alternative lookup and [Falkirk follow-up](qa/home-media-review-notes.md) for the unresolved Plot 23 listing. No geometry or property values changed.

### Previous checkpoint · 31 December 2026, 09:53 UTC

The current [backlog checkpoint](https://github.com/cenzwong/wixams-3d/commit/2d4148e3e08860f2dd5bcea4bd96fecad1fcd9e5) passed Pages run [466](https://github.com/cenzwong/wixams-3d/actions/runs/52943283443): reproducible data check, full test suite, build and Pages deployment. The planning-source rule update in [commit 0e9c989](https://github.com/cenzwong/wixams-3d/commit/0e9c9896a65097c40a6cca3a9984460512970eac) passed run [465](https://github.com/cenzwong/wixams-3d/actions/runs/52943040834). The live desktop SVG budget review passed keyboard and empty-state checks with a visible focus outline. The official council URL for CB/26/02261/DOC returned HTTP 503 with an upstream connection timeout on two loads; its indexed application status is not accepted as geometry evidence. No geometry or production property evidence changed in that review. Six issues remain open; see the backlog for ticket-level blockers.

Resume from a clean checkout of [main](https://github.com/cenzwong/wixams-3d/tree/main). Record the SHA and check the [backlog](backlog.md) and six open issues before editing. The original brief below records design intent. Use the current QA reports for implementation status.

The aim is to let a buyer inspect a home, its garden and parking in plan view, then walk the same street in 3D. Start with one frontage at a time. Keep measured dimensions, scaled estimates and illustrative exterior details visibly distinct. Use dimensioned plans to check scale against several known spans. Internal room widths alone cannot establish an external footprint or legal boundary.

Latest source validation for the R8 registration correction passed GitHub Actions run [396](https://github.com/cenzwong/wixams-3d/actions/runs/52826404962): full test suite, build, reproducible-data check and Pages deployment. The three sales-sheet garden traces for 160, 162 and 167 are withheld after comparison with the higher-accuracy approved layout. A follow-up UI batch removes invented 1.72 m timber fences from indicative garden edges; they are low dashed ground marks and do not block walking. Focused tests, build and data check pass locally. The full local runner reports 52/61 because nine files cannot launch subprocesses in this cloud sandbox; GitHub Actions run [408](https://github.com/cenzwong/wixams-3d/actions/runs/52828187945) passed the full test suite, reproducible-data check, build and Pages deployment. The live R8/R9 SVG fallback shows the dashed plot-edge marks. Cloud Chrome has no WebGL context, so 3D visual review is still open.

The Abbey Royal Gardens source SVG encodes plot numbers in polygon IDs. The model now uses those labels instead of the former vector-order `RG-*` numbers: 141 singleton IDs are mapped and 10 shared outlines remain grouped because their source polygons cover multiple plots. Twenty-six exact plot-to-house-type page matches are exposed as publisher links; 22 have unambiguous bedroom counts. Oxford and Pembroke bedroom counts remain unknown because the publisher pages conflict between bedroom headings and bedrooms-plus-study descriptions. Direct matches replace area-inferred unit counts with one plot unit each; they do not establish the site's total housing schedule. Official sales pages describe imagery and site layout as indicative and direct buyers to conveyance plans for plot boundaries. See [Abbey plot/type linkage](qa/abbey-plot-type-linkage.md). Internal unit areas, verified garden extents and plot tenure remain unavailable, so exact £/ft² and affordable classifications still need independent evidence.

For the documentation-only source review, `npm run build`, `npm run data:check` and all 263 tests passed. The first sandboxed test run could not spawn Python (`EPERM`); rerunning with child-process execution enabled passed. No visual regression was applicable to this documentation-only change.

### Current G3 batch · R8 garden and parking evidence

Reviewed R8 source rows 205–210, 265–271, 304–309, 310–314, 315–318, 319–322, 327–329 and 330–337. Preserved source-labelled bay links while withholding lawn candidates where the sales sheet does not show private dividers, a candidate crosses marked parking, or the sales-sheet registration is too coarse. Corrected the lower bay beside 334 to printed plot 336; retained 319's two bays as unassigned because the detached-garage identity is not established. The 319–322 candidates remain in the review dataset but are hidden with `registration` conflict. Each row has source and registered overlay crops plus focused regressions. Sales-sheet revisions remain unknown unless a separate approved sheet was identified; indicative lawns are not legal boundaries. See [R8 source review](qa/r8-parking-source-review.md).

The generated data check and production build pass. All changed R8 tests pass. GitHub Actions run 364 passed the full CI suite and deployed Pages. Cloud Chrome loaded the source-plans route using the SVG fallback because WebGL is unavailable in that browser; the saved source overlays are the visual evidence for this geometry batch, and no walking claims were added.

### Current A1 batch · Hopkins plots 9, 10 and 12

The separate Hopkins brochure confirms the printed plot/type key for 9, 10
and 12. Its 39 fit controls produce 0.93 m RMSE and 2.98 m maximum residual;
20 independent checks produce 0.97 m RMSE and 2.90 m maximum at plot 10.
The original crop and a registered footprint overlay are in `docs/qa/`.
Because the brochure states the layout is not to scale and exposes no revision,
the two Hopkins overlap flags remain open. The 88/91 and 93/94 affordable
shared-block pairs were also compared with the Tilia sheet. Its 32 fit
controls (0.83 m RMSE) and 16 checks (0.80 m RMSE, 2.91 m maximum) omit all
four target plot labels, so the shared-edge flags remain open. No geometry
changed. GitHub Actions run [366](https://github.com/cenzwong/wixams-3d/actions/runs/52814625648)
passed the full suite, data check, build and Pages deployment.

### A2 road contact queue

The seven current carriageway flags now include the assumed road width,
modelled centreline-buffer overlap depth and linework source in
`docs/qa/remaining-alignment-evidence.md`. Those depths do not represent
surveyed building-to-kerb clearances. Keep all seven flags open until approved
kerb evidence arrives; keep the 41 kerb-only contacts separate. The new
[endpoint register](qa/road-endpoint-review.md) lists all 20 topology candidates
and leaves them unclassified until approved phase/layout evidence is available.
Station Approach's two rows share one coordinate and remain one possible future
junction location. No geometry changed. Targeted road tests, build and data
check pass locally. The full local suite passes 58/61; three Python-spawning
checks hit the cloud workspace's `spawnSync python3 EPERM` restriction. The
published register passed GitHub Actions run
[370](https://github.com/cenzwong/wixams-3d/actions/runs/52816957961), including
the CI test suite, data check, build and Pages deployment.

The archived Parcel 3.2 Sheet B was also checked. It labels the internal road
network and carries an approval history, but the local fit is 4.17 m RMSE and
the two held-out checks are 5.76 m RMSE. Record it as layout context only; do
not use it to alter the seven carriageway flags or classify short endpoint
gaps. The endpoint regression now preserves that evidence distinction.

### N1 walk-control accessibility

The Walk HUD has a labelled region and movement group, polite live street
status, descriptive direction-button names, Enter/Space press-and-release
support, and visible keyboard focus. `tests/walk.test.mjs` directly checks key
press, release and ignored keys. Physical touch and screen-reader checks remain open;
do not treat emulation as device evidence. GitHub Actions run
[372](https://github.com/cenzwong/wixams-3d/actions/runs/52818085985) passed
the full suite, data check, build and Pages deployment. The local sandbox
blocks Python subprocesses in three unrelated tests. Run
[374](https://github.com/cenzwong/wixams-3d/actions/runs/52819315068) also
passed CI and Pages after adding direct press/release regression coverage.

### M1 Plot 476 envelope comparison

Compared the model's 4.06 × 9.00 m Norbury body with Barratt's dimensioned
End TF and Mid TF references. The model differs by 47/98 mm in width and
334/325 mm in depth. The Willow Grove listing gives the base Norbury type but
not the variant, and the reference drawings are from another site. No model
dimensions changed. See `docs/qa/area-and-block-review.md`.
The focused Norbury reference test passed locally. GitHub Actions run
[376](https://github.com/cenzwong/wixams-3d/actions/runs/52820695885) passed
the full suite, data check, build and deployment.
The direct listing citation then passed in Pages run
[377](https://github.com/cenzwong/wixams-3d/actions/runs/52821067944).

### First change · G1 in [#3](https://github.com/cenzwong/wixams-3d/issues/3)

The [alignment report](qa/alignment-batches.md) covers 1,538 records across 15 groups, including garages. It separates linked, garden-only, parking-only, shared-review, review-blocked and unreviewed records. These are evidence-linkage states; they do not certify geometry or measure completed homes.

1. **Done:** Cromwell Plot 102's two numbered driveways are now reported from generated detail records, with the Taylor Wimpey Phase 1 source linked. The regression lives in `tests/alignment-evidence.test.mjs`.
2. **Done:** the evidence report separates building use, roof, garden and parking. Garages 6, 27 and 30 remain ancillary; 108–116 remains one shared block serving nine units. Reasons and source links remain visible for withheld cases.
3. **Verified:** two successive `npm run data:check` runs match all 1,538 source IDs. The full suite checks garage/no-garden classification, 101/102 unresolved boundaries, one 133 roof without BLDG-24, and the nine-unit 108–116 block. Classification changed no geometry.
4. Leave GDN-69, 85, 833, 842, 860, 862, 881 and 885 withheld pending source matches. The BLDG-24 to P133 match covers the roof only.

### Remaining batches in recommended order

| Work | Next action | Acceptance evidence |
| --- | --- | --- |
| G2 · [#3](https://github.com/cenzwong/wixams-3d/issues/3) | **Reviewed:** 118–123 have twelve marked spaces traced from the Taylor Wimpey sheet. The 154–162 gardens and numbered bay pairs pass pixel-level source checks; nearby V-marked spaces remain excluded. BLDG-14/16/20/23/31/32/36 were checked on the source crop; their historic IDs cannot be mapped to printed plots from this sheet. Plot 104 parking stays unassigned because candidate bays overlap its registered roof. P106/P107 parking stays unassigned because trial extents include the tree symbol or approach neighboring roofs. P132–135 parking stays unassigned because nearby arrows do not establish plot-specific bays. P142–144 and P146–148 have no plot-labelled bay rectangles; P145 and P149 keep separate printed pairs. Plot 117 stays unassigned. BLDG-19/34 remain unresolved. | Obtain an approved schedule and matching plan revision for the reviewed legacy IDs and BLDG-19/34, plus clearer plot-specific parking evidence for 104, 106, 107, 117, 132–135 and 142–148. Keep 101/102 garden boundary unresolved; the red line does not allocate private land. |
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


## S1 · official UPRN lookup check · 1 January 2027

HM Land Registry's current [Transaction unique identifier and UPRN Look Up Table](https://www.gov.uk/government/statistical-data-sets/transaction-unique-identifier-and-uprn-look-up-table-dataset) (November 2026 CSV, published 30 December) now supplies a UPRN for three previously reviewed Wixams Retirement Village transfers:

| Apartment | PPD class | Transaction ID | UPRN |
| --- | --- | --- | --- |
| 214 · MK42 6ED | Standard Price Paid | 61A330B5-0A64-AA48-E063-4704A8C08FF8 | 10094798259 |
| 247 · MK42 6ED | Standard Price Paid | 61A330B5-0A78-AA48-E063-4704A8C08FF8 | 10094073724 |
| 234 · MK42 6ED | Additional Price Paid | 61A330B6-1CEB-AA48-E063-4704A8C08FF8 | 10094798246 |

The official table contains transaction IDs and UPRNs only. It provides a stable join key, not the apartment address, bedroom count, area, unit tenure or a Wixams site-plan plot crosswalk. The transaction IDs for apartment 141 and the Thorne Close candidate do not occur in this November lookup file. Apartment 234 remains excluded as Additional Price Paid; 214 and 247 remain bedroom-mapped candidates only, pending a first-party unit schedule and unit-level full-market tenure confirmation. No candidate enters the production dataset and the eligible sample remains zero.

Next step: use these UPRNs only with a source that exposes a licensed unit-level EPC/address match, then confirm the apartment-number / mapped-plot relationship against an official ExtraCare schedule and verify tenure. Keep the estimator in its insufficient-data state until five distinct eligible full-market sales per group are independently matched. Do not infer a floor area or £/ft² from a block-level location.

The CSV is [the November 2026 HMLR lookup file](https://price-paid-data.publicdata.landregistry.gov.uk/pp-uprn-lookup-nov-2026.csv). Attribution: Contains HM Land Registry data © Crown copyright and database right 30 December 2026. This data is licensed under the Open Government Licence v3.0. UPRNs contain OS data © Crown copyright and database rights 30 December 2026. This data is licensed under the Open Government Licence v3.0. When used with Price Paid address data, the separate PPD licensing conditions still apply.


## Official EPC register cross-check · 1 January 2027

Official register pages now confirm 214 Wixams Retirement Village as a top-floor flat with 71 m² EPC total floor area and 247 as a mid-floor flat with 91 m². These are exact-address candidate facts only: neither EPC page states bedrooms, tenure or area basis. They are in ExtraCare, outside the mapped Tilia GV-APT-HOLLINGFORD block (plots 130–138), so no mapped plot area or £/ft² value changed. Government guidance cautions against relying on EPC UPRNs alone, especially for flats; the EPC API requires a GOV.UK One Login bearer token. S1 remains at zero eligible transactions; B1 remains blocked on plot-specific mapped areas/basis/tenure. Full evidence: [sales review](qa/comparable-sales.md), [area review](qa/area-and-block-review.md).


## Reusable evidence-join rule · 1 January 2027

Updated the [map-review skill](../.agents/skills/wixams-map-review/SKILL.md) with a reproducible transaction / UPRN / EPC / mapped-plot check. It keeps HMLR lookup keys, EPC total floor area, bedroom count, tenure, plot identity and measurement basis as separate facts and preserves the cautions identified in the S1/B1 review. No sales or area data changed.


## Council register access recheck · 1 January 2027

ChatGPT Search again surfaced the official 04133 committee report, not an approved-sheet schedule for the separate CB/20/04695/RM decision. The report confirms 56 R8/R9 plots were approved on 22 April 2021 and says the 2015 Village 2 Design Code was later amended. The current CBC Wixams page describes further Village 2/Village 4 design-code work as under discussion. Opening the Council application-search page in Cloud Chrome returned a CloudFront 403; that is a browser access result only. No approved 04695 sheets or parcel crosswalk were found. Leave geometry unchanged. See [R8/R9 retrieval review](qa/r8-r9-source-retrieval-review.md).

## M1 DWH current-feed recheck · 1 January 2027

The official Willow Grove available-homes list now shows 11 current plots, all three- to five-bedroom houses, and no plots 23–28. This dated snapshot does not resolve historical Wixams Falkirk apartment identity, exact variant or media rights. M1 remains open and the catalogue stays unchanged. See [home-media review](qa/home-media-review-notes.md).


## G1 garden validity guard · 1 January 2027

The scene loader now rejects degenerate and self-intersecting garden rings, with a regression test that also confirms fence edges from withheld polygons stay out. The current renderable candidate set has 363 polygons and zero invalid rings, so no current geometry changed. Cross-layer overlap validation and row-by-row approved-source verification remain open.

## G1 overlap regression checks · 1 January 2027

Regression coverage now checks renderable garden polygons against one another, building footprints and road centerlines while allowing shared edges between neighboring plots. The current 363 renderable candidates have zero interior conflicts. This is a publication guard, not proof that indicative lines match legal or approved boundaries; the source and road-edge checks remain open.

## DWH Plot 32 property-form evidence · 1 January 2027

Commit [e78df7d](https://github.com/cenzwong/wixams-3d/commit/e78df7d27905f6dbe2ab5d21f3ccbda0e3cebb39) corrects DWH Willow Grove Plot 32 from House to Maisonette. The exact first-party [Plot 32 page](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-32-h751832/) appears in ChatGPT Search as a two-bedroom Easthorpe maisonette, but the index reports a crawl from about two months earlier and opening the exact URL redirects to the development overview. Treat this as type evidence only. The existing 2026-12-25 reserved status and £285,000 asking snapshot are preserved, with their original source record kept separately; no internal area, image, rights claim or geometry was added.

Pages run [53088562506](https://github.com/cenzwong/wixams-3d/actions/runs/53088562506) and browser run [53088562559](https://github.com/cenzwong/wixams-3d/actions/runs/53088562559) passed. Issues [#6](https://github.com/cenzwong/wixams-3d/issues/6) and [#8](https://github.com/cenzwong/wixams-3d/issues/8) remain open for exact media variants and reuse rights, plot-specific measured area and tenure, comparable-sale coverage, and complete combined-filter/device acceptance. No garden, parking or road geometry changed.

## S1 search recheck · listing leads remain ineligible · 1 January 2027

ChatGPT Search surfaced asking listings for two-bedroom flats, three-bedroom houses and five-bedroom houses, including [Bluewater Quay](https://www.rightmove.co.uk/properties/88012626), [Meadow Road](https://www.rightmove.co.uk/properties/174376853), [Brooklands Avenue](https://www.rightmove.co.uk/properties/174176555), [Woodpecker Gardens](https://www.cooper-wallace.co.uk/properties-for-sale/property/11271594-woodpecker-gardens-wixams-bedford-woodpecker-gardens-wixams-bedford) and [Bluebell Road](https://www.zoopla.co.uk/new-homes/details/72964202/). The pages report SOLD STC or sale agreed and show advertised amounts, not completed sale prices. The exact HMLR transaction-to-listing and mapped-dwelling matches, plus tenure/type checks, are still missing. The leads therefore add zero eligible transactions and the five-sale threshold remains unmet. No estimate or production input changed. See [comparable-sales evidence](qa/comparable-sales.md).

## Published Plot 129 reference-area check · 1 January 2027

The deployed data and selected-plot view now expose the Compass Elevation 807 sq ft figure for Abbey Plot 129 / The Bower A as an opt-in reference estimate only. The card says the listing is Sold STC/no longer on market, measurements are guidance only, and neither method nor whole-area scope is stated. It links the source. The map keeps plot price and £/ft² unknown; `internalArea` is absent. Commit [78dca88](https://github.com/cenzwong/wixams-3d/commit/78dca8865a2041e2de09234fe5c7194db9158814) passed Pages [run 617](https://github.com/cenzwong/wixams-3d/actions/runs/53141463678) including data-check, tests, build and deploy, and browser [run 40](https://github.com/cenzwong/wixams-3d/actions/runs/53141463680). A manual live SVG review selected Plot 129 and confirmed the compact caveat, source link and unknown price/rate labels. This is browser-visible evidence for this view, not physical-device, screen-reader, GPU WebGL or walking acceptance. B1 and the unrelated geometry/media/sales evidence gates remain open. No plot, garden, parking or road geometry changed.

## Council schedule scope check · 1 January 2027

The official 2 November 2021 officer report for CB/20/04133/RM lists the P4 site-layout series (0230–0233), boundary/surface sheets 0237–0239 P4, parking sheets 0244–0246 P4, Garden Areas Plan 0247 P3 and Adaptable Highways Plan 0248 P3 under condition 11. Its planning-history section separately records CB/20/04695/RM as a 56-plot R8/R9 reserved-matters approval from 22 April 2021. These records establish a council-listed plan set for 04133 and the separate decision facts for 04695; they do not establish that the 04133 plan list governs the 56-plot 04695 scope or provide the 04695 approved-sheet schedule. The exact 04695 record timed out again in Cloud Chrome. Keep geometry unchanged and use the exact plan IDs as retrieval targets. Source: [CBC officer report](https://cms-centralbedfordshire-uk.azeusconvene.com/data/9bfdfb98-2f5d-4a26-b594-e0f1d628e014/parts/6.2%20Officer%20Committee%20Report%20DMC%2002.11.2021.pdf).

## Bedford document access note · 1 January 2027

The official [Bedford Borough application summary](https://publicaccess.bedford.gov.uk/online-applications/applicationDetails.do?activeTab=summary&keyVal=QJ9LC8CU03600) confirms application 20/02603/MAR was granted on 5 November 2021 and links its Documents tab to Bedford Borough EDRMS. Cloud Chrome received the host's Barracuda security block with code `HEADER_COUNT_EXCEEDED`; I stopped without retrying. The application summary remains accessible, but its document index is not available in this browser. This is separate from 04695's CBC portal timeout and does not resolve that 56-plot approved-sheet schedule. Keep R8/R9 geometry unchanged.

## M1 · Plot 24 listing lead · 1 January 2027

The [OnTheMarket Plot 24 listing](https://www.onthemarket.com/details/19743291/) names The Stirling and describes a two-bedroom apartment, but it is no longer on the market and does not state tenure. Its DWH link resolves to the Willow Grove development overview. Keep this as a third-party lead only; no plot media or variant was assigned. The local first-party plan crosswalk and reuse rights remain open.


## Evidence update · 1 January 2027

ChatGPT Search found Barratt Homes’ current Willow Grove page listing an R8/R9 site plan, but the publisher says development layouts are illustrative, for general guidance and subject to change, including planning changes. Use it for plot-label/context cross-checks only; it does not establish approved boundaries, parking, road alignment or survey controls. Exact 04695 searches surfaced no separate approved-sheet schedule, which is a retrieval limitation rather than evidence that the record is absent. The 0233 council-hosted drawing remains a post-decision sketch/P3 schedule with a P4 title block and is not promoted to approved geometry. R8/R9 geometry stays unchanged. See [source retrieval review](qa/r8-r9-source-retrieval-review.md).

A live Cloud Chrome keyboard check confirmed the deployed SVG developer picker changed from Taylor Wimpey · Cromwell Place to Tilia Homes · Greenway View · Tilia, updated the hash, and restored Taylor/Tilia with Back/Forward. The renderer was the 2D SVG fallback. This supports the picker/history path only; physical touch, screen reader, hardware WebGL and moving-camera checks remain open. See [navigation review](qa/navigation-browser-review.md).


## Candidate 0233 type/area schedule · 1 January 2027

A focused ChatGPT Search pass exposed R8/R9 schedules in Council-hosted drawing 0233, including type names, bedrooms, tenure groups and type-level square-foot values. The drawing’s title block is P4 dated 19 July 2021, while its internal R8/R9 schedules are labelled P3 and dated before the 22 April 2021 decision; the 04133 report separately records 56 R8/R9 dwellings in CBC already approved under CB/20/04695/RM. This does not establish the 0233 P4 sheet or its broader cross-boundary schedules as the approved 04695 plan set or current-model plot crosswalk. Some types explicitly include garages and the source disclaims accuracy and Council consultation. Keep all type, area and geometry inputs unchanged. See [retrieval review](qa/r8-r9-source-retrieval-review.md), [media notes](qa/home-media-review-notes.md), and [area review](qa/area-and-block-review.md).


## Live 3D-route fallback check · 1 January 2027

Opened the deployed Tilia route with `dim=3d`: [exact route](https://cenzwong.github.io/wixams-3d/#cv=source-plans&dim=3d&place=parcel-tilia-greenway-view&proposed=1&fences=0). The accessibility tree identified the stage as “Wixams 2D Vector Map fallback” and the heading as “Wixams 2D”; no 3D walk controls appeared. This Cloud Chrome check confirms that the URL request alone does not establish a WebGL renderer or walking session. It is specific to this browser and does not establish physical-device or hardware GPU behavior. Keep N2 open for a real WebGL walk and moving-camera check.
