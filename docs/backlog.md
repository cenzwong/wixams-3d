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

## R8/R9 decision-record recheck · 1 January 2027, 03:20 UTC

Exact-reference ChatGPT Search queries for the final 04695/RM and 04133/RM notices and approved-plan lists returned no indexed results. A Bedford Borough query found only a housing-monitoring report. The open Central Bedfordshire browser record 646423 still returns an upstream connection timeout / HTTP 503. These failures do not establish that documents are absent; avoid repeating the same portal route unless it changes. No new approval, plot crosswalk or geometry evidence was obtained. Keep source-dependent gates open.

## R8/R9 Council-pack source recovery · 1 January 2027

A focused ChatGPT Search pass found the Council-hosted [0233 P4 R8/R9 sheet](https://cms-centralbedfordshire-uk.azeusconvene.com/data/9bfdfb98-2f5d-4a26-b594-e0f1d628e014/parts/6.5%20WIXRP-MCB-ZZ-ZZ-DR-A-0233-D5-P4-Site%20layout%20Plan-Parcels%20R8-R9%20Revised%20-%2009.08.2021%20PP3%20%20SV.pdf) inside the 2 November 2021 committee pack for CB/20/04133/RM. The Council officer report recommends approval, lists site layouts 0230–0233 P4 in proposed Condition 11 and parking sheets 0244–0246 P4 in proposed Condition 9, and lists garden plan 0247 P3 and adaptable-highways plan 0248 P3. Its planning-history table says the separate CB/20/04695/RM reserved-matters case for 56 plots in part of R8/R9 was approved on 22 April 2021. Keep the two application scopes separate.

The 0233 title block says P4 (19 July 2021), but its embedded accommodation schedule heading says “Sketch Layout / Site Layout P3” and carries an accuracy / no-consultation / no-financial-use disclaimer. The sheet is a useful retrieval lead; its schedule does not verify current per-plot area or model identity. The 2 November Council late sheet adds a condition removing visitor bay VP221 from the 0231 P4 layout and adds N26/N26A refuse-vehicle turning requirements ([late sheet](https://cms-centralbedfordshire-uk.azeusconvene.com/data/9bfdfb98-2f5d-4a26-b594-e0f1d628e014/parts/8.1%2008.%20Late%20Sheet.pdf)). These are proposed committee conditions, not the final decision notice. Exact 04695/RM plans, final 04133/RM notice and later variation/NMA/DOC schedules still need checking; parking, garden, road and building geometry and £/ft² data remain unchanged. See [R8 council review](qa/r8-council-record-review.md) and [area review](qa/area-and-block-review.md#r8r9-committee-pack-schedule-is-not-plot-area-evidence--1-january-2027).

## B1 · DWH Moreton unit and area reference · 1 January 2027

The exact first-party [Willow Grove Plot 165 page](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-165-h8833165/) describes one detached five-bedroom Moreton. Corrected its mapped residential `unitCount` from 2 to 1, so the exact £835,000 asking price can participate in full-home budget filtering. DWH's area definition is present, but the Willow Grove page does not publish a numeric total. A same-named five-bedroom DWH Moreton at Corinthian Place was advertised at 2,361 ft²; the [DWH Plot 1 URL](https://www.dwh.co.uk/new-homes/dev002686-corinthian-place/plot-1-h75441/) now redirects and the [OnTheMarket copy](https://www.onthemarket.com/details/19225384/) is marked off market. Added 2,361 ft² as an opt-in type reference only. It is never a verified Plot 165 area; a rate result is an estimate/possible match. `tests/price-evidence.test.mjs` covers the corrected unit count, default unknown rate and opt-in estimate. Pages run [576](https://github.com/cenzwong/wixams-3d/actions/runs/53065777271) passed build, tests, reproducible data check and deploy; the deployed URL passed Plot 165 card/filter checks at 390 × 844 SVG and 1440 × 844 SwiftShader WebGL. Exact area, tenure and comparable-sale evidence remain open under [issue #8](https://github.com/cenzwong/wixams-3d/issues/8). No geometry changed.

## B1 current two-bedroom-flat availability recheck · 1 January 2027

The current DWH [Willow Grove overview](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/) shows three-, four- and five-bedroom available homes, not a two-bedroom flat. The indexed Plot 31 Belstead page is stale and its current lookup resolves to the overview. Conflicting cached third-party listing copies do not establish current availability or a reliable asking price. Do not refresh a flat record from those copies. Keep the last-listed plots 23–28 range separate and keep the available plot-matched flat item open. Details and source links: [Willow Grove review](qa/willow-grove-price-range-review.md#plot-31-belstead-availability-recheck--1-january-2027).

## R8/R9 condition-record cross-check · 31 December 2026

ChatGPT Search re-opened the separate PlanIndex details for CB/26/02261/DOC (reported granted for R8 under CB/22/02553/RM) and CB/26/02260/DOC (reported awaiting decision for R6/R8/R9 under CB/20/04133/RM). Their current council-link targets are Systemkeys 646424 and 646423 respectively. The Council's 2 November 2021 officer committee report for the parent CB/20/04133/RM permission gives a proposed Condition 11 drawing schedule, including R8/R9 layout, boundary/surface, garden-area, parking and highway sheets. This is a retrieval index, not the final decision or drawing content. The direct key 646423 record still times out (HTTP 503); no later decision attachments, approved revisions or plot crosswalk were read. Keep gardens, parking, roads and buildings unchanged. See [council record review](qa/r8-council-record-review.md) and [issue #3](https://github.com/cenzwong/wixams-3d/issues/3).

## N1 post-fix responsive review · 31 December 2026

Navigation browser run [30](https://github.com/cenzwong/wixams-3d/actions/runs/53053020370) completed successfully. Its script covered SVG and SwiftShader WebGL at 390 × 844 and 1440 × 844, checking location selection, browser history, reload, reset and page errors; it does not assert label bounding boxes. After the successful Pages deployment [561](https://github.com/cenzwong/wixams-3d/actions/runs/53053369834), a fresh 390px-wide responsive SVG view showed the Tilia parcel label fully suppressed at the map edge while the picker and breadcrumb retained the full name and Plot 129 card fit. The approximately 1180 × 734 desktop SVG view showed the label and card readable. These are browser-emulation checks, not physical touch or screen-reader acceptance. Cloud Chrome still mounted SVG for the dim=3d URL, so hardware WebGL/walking is open. Keep N1/N2 open; no geometry or property data changed. See [navigation review](qa/navigation-browser-review.md).

## N1 mobile viewport review · 31 December 2026, 23:06 UTC

This was the initial 390 × 844 Chrome DevTools emulation pass, before the label-framing fix. It found the “Greenway View · Tilia” map label clipped at the left edge. The subsequent [post-fix responsive review](#n1-post-fix-responsive-review--31-december-2026) confirmed that the label is fully suppressed at the edge while the picker and breadcrumb keep the complete location name. Keep the failed observation here as regression history; the current N1 gaps are physical touch, screen-reader, hardware WebGL and moving-camera checks, not the label-framing defect. See the [browser review](qa/navigation-browser-review.md).

## Parcel 3.4 approval and Abbey elevation review · 31 December 2026

The official [Bedford Borough Annual Monitoring Report 2024–25](https://www.bedford.gov.uk/files/annual-monitoring-report-2024-2025.pdf/download?inline=#page=11) reports that 21/02615/MAR for 232 homes at Parcel 3.4 was granted in December 2022. The government-hosted [WSP committed-development appendix](https://assets.publishing.service.gov.uk/media/686291ef354985706f111afc/18.1_-_4.18.1.0_Appendix_18.1_Long_List_of_Committed_Developments.pdf#page=8) gives the 20 December 2022 decision date and records 23/01614/M73 as approved on 2 February 2024 to vary condition 1 and amend the location and mix of affordable units. This verifies the permission history, not the approved drawing list.

Three May 2022 Drive copies labelled 21/02615/MAR are candidate elevations for Type A.1 M4(2): 2044/P/20.23 covers plots 87/209 (handed); 2044/P/20.24 covers 42, 75, 76, 77, 83, 153 (as drawn) and 25, 34, 74, 146 (handed); 2044/P/20.25 covers 142, 230 (as drawn) and 21, 111, 141, 173 (handed). Fourteen of these 18 plot numbers exist as V3-ABBEY IDs in the current dataset; 153, 173, 209 and 230 do not. The mapped Royal Gardens parcel currently describes 151 buildings / about 172 units from an Abbey Phase 1–2 vector sheet. Equal plot numbers are a lead only; this is not an approved-revision crosswalk. The 2024 variation makes supersession especially material.

Do not change geometry or production house-type/media assignments from these sheets. Obtain the approved drawing schedule and the condition-1 variation drawings, then reconcile parcel scope, plot labels, revisions, handedness and rights. See [the evidence review](qa/parcel-3-4-abbey-elevation-review.md) and [issue #6](https://github.com/cenzwong/wixams-3d/issues/6).

## R8/R9 official retrieval route follow-up · 31 December 2026, 22:35 UTC

ChatGPT Search found the Council's current [planning application quick guide](https://www.centralbedfordshire.gov.uk/planning-and-building/quick-guide-planning). It states that post-10 January 2020 condition-discharge details are individual DOC applications and recommends searching by site address or the interactive map to return related applications and their condition information. Direct Cloud Chrome access to that official guide returned CloudFront HTTP 403; Search did not reveal an approved-plan schedule, decision notice or drawing attachment. This is a better retrieval instruction, not approval evidence. Keep R8/R9 geometry and road/parking alignment unchanged; see the [council review](qa/r8-council-record-review.md).

## N1 live desktop keyboard navigation · 31 December 2026

At an approximately 1212 × 886 Chrome desktop surface, the requested `dim=3d` route mounted the SVG fallback. From the loaded Plot 129 shared URL, Tab reached the Plot 476 shortcut and then the development selector. Visible focus outlines appeared on the Plot 476 button and location picker. With keyboard input, navigated Whole Town → Village 3 · Cromwell Place → Greenway View → Tilia Homes, then Tabbed to the plot picker and selected Plot 129 · The Wickmere. Its detail card fit the view and showed Tilia Homes, two bedrooms, unknown price and the publisher / illustrative-elevation caveat.

Browser Back returned to Tilia with no plot selected; Forward and reload restored Plot 129 and its breadcrumb/card. Home then Return in the focused location selector reset to Whole Town. This verifies desktop keyboard navigation and focus indication in SVG. Touch, screen readers, mobile, hardware WebGL and moving-camera walking remain open. No geometry or property data changed. See [the browser review](qa/navigation-browser-review.md).

# Wixams 3D backlog · 31 December 2026

## B1 · Abbey Royal Gardens current two-bedroom listings · 1 January 2027

The first-party [The Bower page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-bower/) lists mapped Plot 19 / `V3-ABBEY-128` as an available two-bedroom coach house at £315,000. The [The Usher A page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-usher-a/) lists mapped Plot 29 / `V3-ABBEY-122` as an available two-bedroom house at £365,000. Both now carry exact plot-matched dated asking evidence. Neither is a flat or a completed-sale comparable. No whole-unit area or stated measurement basis was found, so £/ft² stays unknown. This adds current budget examples but does not close the available two-bedroom-flat item. Pages run [582](https://github.com/cenzwong/wixams-3d/actions/runs/53071436102) passed data-check, tests, build and deployment on [57ddd73](https://github.com/cenzwong/wixams-3d/commit/57ddd739f3c22df21d2989c14577b1eca287327d); Navigation browser [run 36](https://github.com/cenzwong/wixams-3d/actions/runs/53071436164) passed route and selected-card checks at 390 × 844 and 1440 × 844. See [area review](qa/area-and-block-review.md#abbey-royal-gardens--current-two-bedroom-asking-listings--1-january-2027) and [issue #8](https://github.com/cenzwong/wixams-3d/issues/8).

## Barratt Plot 205 evidence update · 2026-12-31 21:10 UTC

Barratt's first-party Willow Grove page lists Plot 205 Marlowe, five bedrooms, from £684,995. The current project data snapshot has no plot 205 or Marlowe spatial record. The plot page gives room dimensions across three floors and states the whole-area measurement basis, but no total area; this does not support a £/ft² value. The named exterior is illustrative and no reuse permission is stated. Keep the asking price as one unjoined listing lead, not a sale estimate or map record. Details: [listing review](qa/willow-grove-listing-review.md), [area review](qa/area-and-block-review.md), and [media review](qa/home-media-review-notes.md).

## R8 official-source retry · 2026-12-31 21:01 UTC

A fresh ChatGPT Search pass for the exact Rowan Road drawing reference and council-domain Wixams records returned no indexed results. Opening the official CB/26/02261/DOC register link for Systemkey 646424 in Cloud Chrome returned “upstream connect error or disconnect/reset before headers” with a connection timeout. This is an access failure, not a decision or attachment review. No approved drawing, plot crosswalk or kerb schedule was recovered; garden, parking and road geometry remain unchanged. See [the council record review](qa/r8-council-record-review.md).

## N2 3D route renderer check · 2026-12-31 20:56:47 UTC

Opening `dim=3d` in Cloud Chrome still displayed the SVG fallback. The browser reported WebGL context creation disabled, so no 3D walk was run. Keep WebGL, collision, moving-camera and hardware-GPU acceptance open; see the [renderer check](qa/navigation-browser-review.md).

## N1 live deployed SVG navigation · 31 December 2026, 20:49 UTC

At 1180 × 757 in Chrome, the deployed SVG fallback completed Whole town → Cromwell Place → Greenway View → Tilia, opened Plot 129's detail card, then restored the parcel with browser Back and reset to Whole Town. The card fit the viewport and showed its publisher link and illustrative-plan caveat. This used Playwright selection automation; it does not verify keyboard, touch, screen readers, mobile rendering, WebGL or hardware GPU behavior. See the [live navigation review](qa/navigation-browser-review.md).

## Latest ticket execution update · 31 December 2026, 20:36 UTC

Evidence/source follow-up [c061f58](https://github.com/cenzwong/wixams-3d/commit/c061f58037334b1423d5ad95909fd8cee4bd648a) passed [Pages run 543](https://github.com/cenzwong/wixams-3d/actions/runs/53035010908), including reproducible data check, full test suite, build and deployment. This was a documentation and evidence update; app and geometry data did not change.

A1's six repeated-number pairs now have a regression test and hosted verification: Pages run [542](https://github.com/cenzwong/wixams-3d/actions/runs/53033794916) passed. The measured centroid separations support keeping the sampled records under distinct stable IDs; distributed seam controls and roof-pair schedule checks remain open.

A2's Rowan Road reference drawing search was repeated for `V41009-102-O` and Wixams kerb-plan variants. ChatGPT Search returned no indexed drawing. No approved kerb plan or revision crosswalk was obtained, so road/building geometry and the seven carriageway flags remain unchanged.

A fresh Willow Grove listing review found a candidate type lead for DWH plot 24 (The Stirling) and a third-party listing lead for Barratt plot 605 (Oxford). Neither establishes publisher media reuse, complete plot/type coverage or a plot-specific whole-home area. The DWH page is an off-market asking listing, not a completed sale. No media, price-estimate or internal-area production records were added; M1/S1/B1 remain open. See [Willow Grove listing review](qa/willow-grove-listing-review.md).

## Project status and next work · 31 December 2026 · latest source follow-up

Application/data commit [70485b7](https://github.com/cenzwong/wixams-3d/commit/70485b76154229f28f45f9dffc1b524354f2085f) passed Pages run [470](https://github.com/cenzwong/wixams-3d/actions/runs/52950695034). Documentation follow-up [2510db2](https://github.com/cenzwong/wixams-3d/commit/2510db2e0c266e3c0eae1d845462024514b0163c) passed Pages run [472](https://github.com/cenzwong/wixams-3d/actions/runs/52958033929), including data check, tests, build and deployment. Planning-source retrieval note [407f4ce](https://github.com/cenzwong/wixams-3d/commit/407f4ce60b5ee4ddbc91d3b953896c7fbb25470e) passed Pages run [474](https://github.com/cenzwong/wixams-3d/actions/runs/52958638573). The live Pages data endpoint and browser card check show the dated DWH asking range for six reserved Wixams Falkirk apartments in SVG at 390 × 844 and WebGL with SwiftShader at 1440 × 844. The range stays out of per-home budget and £/ft² results. A 31 December first-party check confirmed two listed five-bedroom houses and four listed three-bedroom houses; no numeric DWH unit area or available plot-matched two-bedroom flat was found. The R8 index now reports CB/26/02261/DOC as Granted, but the official council page returned CloudFront HTTP 403 and no approved plan or decision was retrieved. No geometry changed. An archived ExtraCare brochure copy maps three Standard Price Paid apartment leads to two-bedroom types, but the schedule revision/distribution and tenure by unit remain unverified, so eligible comparable count stays zero and no £/ft² estimate was added. Rights and device checks remain open. All six GitHub issues remain open.

Documentation and evidence follow-up [d9d90f4](https://github.com/cenzwong/wixams-3d/commit/d9d90f4f45b46c75c0857c1cc4c566d25663d350) passed Pages run [488](https://github.com/cenzwong/wixams-3d/actions/runs/52975679042): reproducible data check, all 289 tests, build and deployment. The update records the apartment-number mapping as candidate evidence only and leaves production estimates and geometry unchanged. Issues [#3](https://github.com/cenzwong/wixams-3d/issues/3#issuecomment-8255717680) and [#7](https://github.com/cenzwong/wixams-3d/issues/7#issuecomment-8255716490) now record the source and eligibility limits.

### G3 R8 row and source-access update · 31 December 2026, 20:06 UTC

R8 plots 123–131 now have a paired source/registered review and a row-count regression. Plot 123's two printed marks remain unassigned because the plan transform has 5.92 m fit RMSE and 5.14 m independent-check RMSE; plots 124–131 keep their existing 16 numbered bays and indicative gardens. The source review corrects the image size to 2048 × 1015. Commits [5118eed](https://github.com/cenzwong/wixams-3d/commit/5118eedc1b53436a04ef799cfd52b93e91159f07) and [938a2b2](https://github.com/cenzwong/wixams-3d/commit/938a2b26ba17b582369ca2a50fc03eaa5159e070) passed Pages runs [533](https://github.com/cenzwong/wixams-3d/actions/runs/53029393831) and [535](https://github.com/cenzwong/wixams-3d/actions/runs/53030886900), including data-check, tests, build and deployment. No geometry changed.

The latest ChatGPT Search check confirms the indexed R8-only CB/26/02261/DOC is against CB/22/02553/RM, while CB/26/02260/DOC for R6/R8/R9 remains under consideration against CB/20/04133/RM. Search cannot open council records or attachments; the PlanIndex document list requires membership. The official approved drawing and plot crosswalk remain unavailable. See the [R8 council retrieval review](qa/r8-council-record-review.md). Documentation follow-up [f391ed8](https://github.com/cenzwong/wixams-3d/commit/f391ed868c40dcb1d37c80581af8eb3bcbde3337) passed Pages run [536](https://github.com/cenzwong/wixams-3d/actions/runs/53031355219). Documentation follow-up [42be2e3](https://github.com/cenzwong/wixams-3d/commit/42be2e3035a07738713c5cd3b54570346ed8c871) passed Pages run [537](https://github.com/cenzwong/wixams-3d/actions/runs/53031700726), and the row review [051c124](https://github.com/cenzwong/wixams-3d/commit/051c124f29a00624043553b7ff2385aed50c4ffa) passed [run 538](https://github.com/cenzwong/wixams-3d/actions/runs/53032243835), including tests and deploy. Documentation follow-up [ab0832b](https://github.com/cenzwong/wixams-3d/commit/ab0832bc46b9f073650f4cfd99cf0eec461dedda) passed Pages run [539](https://github.com/cenzwong/wixams-3d/actions/runs/53032563046), and [d6b490a](https://github.com/cenzwong/wixams-3d/commit/d6b490aa69567d3644934e7c91ea03e874523742) passed [run 540](https://github.com/cenzwong/wixams-3d/actions/runs/53032935883).

### B1/M1 Abbey Gascoyne listing check · 31 December 2026

The official [Gascoyne type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-gascoyne/) identifies a two-bedroom coach house and names plots 27 and 39 as sold. The canonical map now stores those exact types and dated sold observations, and the publisher resource catalogue links the type page. It gives no current asking price or numeric whole-home area. Keep these plots out of the two-bedroom-flat price category and £/ft² results. This raises linked developer/type groups from 99/102 to 100/103. House imagery remains linked to the publisher; exact plot elevation match and reuse permission are still open.

### Fresh source access check · 31 December 2026, 13:53 UTC

The official [council portal terms](https://www.centralbedfordshire.gov.uk/planning-and-building/view-and-comment-planning-applications/terms-and-conditions) say the online service is updated daily and holds application documents including site plans, drawings and decision notices. They also restrict further copies of submitted plans without the copyright owner's permission. The council landing page still returned a CloudFront HTTP 403 in the shared browser after one reload; ChatGPT Search did not surface an official record for CB/26/02261/DOC. The indexed PlanIndex “Granted” status remains only a retrieval lead. No decision notice, approved drawing list or plot crosswalk was retrieved, so R8 geometry remains unchanged. Retrieve the official record and drawing schedule through the council service before changing gardens or parking; get rights-holder permission before republishing plan copies.

For M1, the current [Barratt Willow Grove page](https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/) was opened through ChatGPT Search. Its current available-home list did not include Oxford or plots 605–606, and targeted official-domain searches found no matching Oxford type page. This is a dated listing-page observation, not proof that the mapped homes do not exist; keep their exterior and floor-plan links unassigned.

### Council-hosted R8/R9 layout candidate · 31 December 2026, 18:52 UTC

ChatGPT Search found a McBains site-layout PDF on the council committee document host. Its title block names R8–R9 and revision P4 dated 19 July 2021, and its text includes aggregate type/area schedules. The PDF says it was not consulted with the planning authority, warns against scaling the drawing, and says the layout information cannot be guaranteed. It has no verified plot-ID crosswalk to the model. Do not use it to change geometry or production property records; see the [council record review](qa/r8-council-record-review.md).

### R8 record-link correction · 31 December 2026, 15:46 UTC

The PlanIndex [application detail](https://planindex.co.uk/planning-applications/central-bedfordshire/cb-26-02261-doc) reports a 25 August 2026 “Discharge of Condition Decision Released” and four documents on file. Its “View on the council portal” link points to system key `646424`. The exact linked [official council record](https://plantech.centralbedfordshire.gov.uk/PLANTECH/DCWebPages/acolnetcgi.gov?ACTION=UNWRAP&RIPNAME=Root.PgeResultDetail&TheSystemkey=646424) timed out in the shared browser; ChatGPT Search also reported it inaccessible. Treat the decision date, document count and status as index leads until the official page and documents are read. At the time, key `646423` was thought to be an older link for this case; the 15:59 follow-up found it belongs to separate CB/26/02260/DOC. No drawing, plot crosswalk or geometry was retrieved or changed.

Correction commit [4f803eb](https://github.com/cenzwong/wixams-3d/commit/4f803eb99efea99b9dfbadc8f9c5b4c4cf2d9558) passed Pages run [492](https://github.com/cenzwong/wixams-3d/actions/runs/52993575647), including data check, full test suite, build and deployment. No app or geometry data changed.

### R8 related-record key check · 31 December 2026, 15:59 UTC

Following the R8-only case's direct portal link exposed a separate CB/26/02260/DOC record: Plota's 30 December snapshot lists conditions 1 and 2 under CB/20/04133/RM across Parcels R6, R8 and R9 as still under consideration. Its exact council link uses key `646423`; the CB/26/02261/DOC R8-only case uses `646424`. ChatGPT Search could not open the 02260 council record. The previous `646423` attempt was therefore a different application, not a superseded key for 02261. Both records and their evidence limits are recorded in [the council retrieval review](qa/r8-council-record-review.md). This adds a second retrieval lead only; no decision attachment, drawing schedule, plot crosswalk or geometry was verified.

The same 2020 reserved-matters permission also has an indexed [CB/26/00303/NMA record](https://plota.co.uk/application/25xwfjel) for approved garden-plan changes at plots 29–32. Its exact linked council key is `644460`, but Search could not retrieve the official record. The amendment's parcel and drawing revision have not been identified, and its plot labels are not crosswalked to the model's R8 IDs. Treat this as a possible source lead only; no boundary change follows from the index text.

At 17:19 UTC, the exact official `644460` link returned HTTP 503 in the shared browser; ChatGPT Search also returned no official-domain result for `CB/26/00303/NMA`. This does not verify the indexed approval or supply a drawing. Keep the NMA as a retrieval lead and the R8 geometry unchanged; details are in the [council record review](qa/r8-council-record-review.md).

Evidence commit [b3aa3a9](https://github.com/cenzwong/wixams-3d/commit/b3aa3a955a39b0f93c71e058ac945380be582756) passed Pages run [496](https://github.com/cenzwong/wixams-3d/actions/runs/52995889059), including the full test suite, reproducible data check, build and deployment.

### S1 first-party tenure context · 31 December 2026, 15:52 UTC

The official [ExtraCare 2025 Wixams brochure](https://www.extracare.org.uk/app/uploads/2025/03/Better-Lives-Wixams-2025.pdf) says the village has 230 one- and two-bedroom apartments and lists outright ownership, shared ownership and social rent. Its approximately 80/20 split is for all ExtraCare locations, not unit-level tenure. It does not identify the tenure of apartments 141, 214 or 247, so the three HMLR transactions remain candidate leads and the eligible sample stays zero. See [comparable-sales evidence](qa/comparable-sales.md).

Evidence commit [b501e18](https://github.com/cenzwong/wixams-3d/commit/b501e18fed9dbc4d5dc3f09a69b6c53e20a3bdd5) passed Pages run [494](https://github.com/cenzwong/wixams-3d/actions/runs/52994469997), including data check, full tests, build and deployment.

Documentation and reusable-skill update [8a7cce8](https://github.com/cenzwong/wixams-3d/commit/8a7cce811311bbe396265411d776187ece342910) passed Pages run [490](https://github.com/cenzwong/wixams-3d/actions/runs/52977278312): data check, full test suite, build and deployment. No geometry or production property/media data changed.

Price-source label update [a71e717](https://github.com/cenzwong/wixams-3d/commit/a71e71786e5fbaf72129c17995c38626d4385d57) passed Pages run [52961780852](https://github.com/cenzwong/wixams-3d/actions/runs/52961780852) and navigation browser run [52961780830](https://github.com/cenzwong/wixams-3d/actions/runs/52961780830).

The 13:07 N1/N2 regression refresh passed the built SVG fallback and WebGL
SwiftShader navigation flow at 390 × 844 and 1440 × 844. Two stepped walk
routes also restored the exact overhead camera, URL, selection and keyboard
focus after Escape. The captures and software-renderer interval samples are
in [navigation review](qa/navigation-browser-review.md) and
[walk review](qa/source-plan-walk.md). These checks do not close physical
touch, screen-reader, continuous-motion, fence-collision or GPU timing work.
Evidence commit [a0da25b](https://github.com/cenzwong/wixams-3d/commit/a0da25b9521e17ce2767cdaf06be01622f282f5d) passed Pages run [482](https://github.com/cenzwong/wixams-3d/actions/runs/52970614207), including build, data check and deployment. Issue [#5](https://github.com/cenzwong/wixams-3d/issues/5#issuecomment-8254942307) now links the run and evidence.

The 31 December HMLR recheck found four Wixams Retirement Village flat sales.
An archived brochure copy maps the three Standard Price Paid rows to two-bed
types, but its revision and unit tenure remain unverified. The fourth is an
Additional Price Paid record and stays excluded. None changes the zero eligible
sample. The updated source table is in
[comparable-sales evidence](qa/comparable-sales.md).
Evidence commit [4c28795](https://github.com/cenzwong/wixams-3d/commit/4c2879520f79b889cc3dee317b0e03fb6aef5264)
passed Pages run [486](https://github.com/cenzwong/wixams-3d/actions/runs/52973359107).
Issue [#7](https://github.com/cenzwong/wixams-3d/issues/7#issuecomment-8255342190)
now records the four official transaction rows and their eligibility status.

The 31 December Bellway check found The Tailor listed from £365,000 on the
current Brook Meadows page; an older Tailor product page shows a £375,000
starting guide. Retained £365,000–£375,000 as house-type guide evidence and
linked the current page. Price-source links now say “Publisher house-type
guide” or “Publisher development guide” where appropriate. Local checks pass:
289 tests, `npm run data:check` and `npm run build`. The SVG card was reviewed
in Chromium at 1212 × 886; this browser session used the SVG fallback, so WebGL
visual acceptance remains open. The automated navigation run passed at
390 × 844 and 1440 × 844 in SVG and SwiftShader WebGL. See
[the Bellway guide review](qa/bellway-guide-price-review.md).

### Source recheck · 31 December 2026, 12:18 UTC

Reopened Abbey's first-party [The Usher A page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-usher-a/).
It names Plot 29 as available at £365,000 and describes a two-bedroom house
with a study. Refreshed only that plot's `salesObservedAt` field to 31 December;
the price and category are unchanged. A conflicting search snippet was ignored
in favour of the opened publisher page. The rebuilt SVG card at 1212 × 886
shows Plot 29, the asking price, date, publisher link and its unverified roof
note. No layout or geometry changed.

For R8, My Central Bedfordshire's visible location search returned “No address
found” for both `CB/26/02261/DOC` and `Ampthill Road, Houghton Conquest`. The
[Houghton Conquest parish council minutes](https://houghtonconquest-pc.gov.uk/wp-content/uploads/simple-file-list/Minutes-Archive/Minutes-2022/HCMinsSept22.pdf#page=3)
confirm the base permission CB/22/02553/RM concerns two dwellings and associated
parking, landscaping, access, appearance, layout and scale. This identifies the
reserved-matters scope but contains no condition-2 discharge decision or R8
garage/boundary schedule. The third-party [planning index](https://planindex.co.uk/planning-applications/central-bedfordshire/parish/houghton-conquest)
still provides only a retrieval lead. No geometry changed.

`npm test` passed all 289 tests; `npm run data:check`, `npm run build`, and
`git diff --check` passed. The R8 drawing, current available two-bedroom flat,
verified unit areas, completed-sale sample, media rights and device acceptance
remain open.

### B1 apartment availability recheck · 31 December 2026, 12:31 UTC

The current Abbey [Royal Gardens overview](https://www.abbeynewhomes.co.uk/developments/royal-gardens/)
advertises one- and two-bedroom apartments and general two-to-five-bedroom
availability. Its listed two-bedroom types are a coach house and The Usher A
house; the exact [Myrtle page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-myrtle/)
marks plots 60 and 134 sold. No current plot-matched two-bedroom apartment
asking price is published. Keep B1's flat range unknown; do not infer Myrtle
availability from the development-wide bedroom claim. See the [Abbey review](qa/abbey-plot-type-linkage.md).

### B1 ExtraCare apartment reference · 31 December 2026, 12:44 UTC

ExtraCare's first-party [Wixams Village two-bedroom apartment page](https://www.extracare.org.uk/properties/2-bed-apt-wixams-bedford/)
provides a category-level example from £185,000 for a 50% shared-ownership
share. The publisher says availability may change and monthly charges and
deferred fees apply. This is not a plot-specific asking price or full-ownership
value, and the page gives no unit-linked internal area. Added the example and
source to the existing retirement-village zone card only; it is excluded from
plot-level price and £/ft² matches. See the [ExtraCare review](qa/extracare-apartment-guide-review.md).

### B1 deployed zone-card verification · 31 December 2026, 12:56 UTC

Commit [6686e9a](https://github.com/cenzwong/wixams-3d/commit/6686e9ae37ce8cb1d2d1dbfa7c651f2cdcd0cc41)
passed Pages run [480](https://github.com/cenzwong/wixams-3d/actions/runs/52968240859).
The deployed Wixams Retirement Village card was checked at 1440 × 900; the
shared-ownership example, availability and fee caveats, and exact ExtraCare
source URL were present, with no browser page errors. This still does not
establish a plot-matched available flat or a full-ownership price.

Keep the original delivery order. Continue independent UI/data work while leaving evidence-dependent geometry and estimates unresolved. Record physical touch, screen-reader, GPU WebGL and walking checks separately from SVG and software-renderer results.

### [#3](https://github.com/cenzwong/wixams-3d/issues/3) G1–G3 · Garden and parking evidence

G1 queue checks pass. Keep the eight unresolved garden references in review. For G2, match the approved Cromwell schedule to BLDG-19/34 and obtain the private divider at 101/102. The Phase 2 draft cannot resolve Phase 1 identities. For G3, obtain the garage schedule for R8 319 and the boundary sheet for 156–170. Preserve six labelled bays at 320–322. The [third-party planning index](https://planindex.co.uk/planning-applications/central-bedfordshire/parish/houghton-conquest) lists CB/26/02261/DOC (condition 2 under CB/22/02553/RM) as Granted; its [application detail](https://planindex.co.uk/planning-applications/central-bedfordshire/cb-26-02261-doc) reports a 25 August 2026 decision and four documents. Its exact official link uses key `646424`, but the record remains unread. A separate [CB/26/02260/DOC record](https://plota.co.uk/application/g2wwygym) covers conditions 1 and 2 under CB/20/04133/RM across R6/R8/R9; Plota's 30 December snapshot says it remains under consideration, and its direct council link uses `646423`. A related [CB/26/00303/NMA index record](https://plota.co.uk/application/25xwfjel) reports approved garden-plan changes for plots 29–32 and links to key `644460`, but its council record, drawing and parcel crosswalk remain unread. ChatGPT Search could not open either official record. The keys and retrieval results are reconciled in the [council retrieval review](qa/r8-council-record-review.md); neither third-party status establishes approved geometry or connects plots 29–32 to the model's R8 IDs. The official [council register page](https://www.centralbedfordshire.gov.uk/planning-and-building/view-and-comment-planning-applications) returned CloudFront HTTP 403 in the shared browser, and the council map's visible location search returned “No address found” for the case and address. The official [portal terms](https://www.centralbedfordshire.gov.uk/planning-and-building/view-and-comment-planning-applications/terms-and-conditions) confirm that the online service contains drawings and decision notices, while restricting further copies without the copyright owner's permission. The [2022 parish council minutes](https://houghtonconquest-pc.gov.uk/wp-content/uploads/simple-file-list/Minutes-Archive/Minutes-2022/HCMinsSept22.pdf#page=3) identify the parent reserved-matters application as two dwellings with parking and landscaping/access/layout details; they do not include either 2026 discharge's decision or drawing schedule. The CBC publicViewer URL referenced in source metadata remains inaccessible to ChatGPT Search because its robots.txt blocks access. No official decision attachments or approved drawing schedule were retrieved. Keep geometry unchanged until the condition decision, drawing list and any affected plot crosswalk can be checked; obtain permission before republishing source-plan copies.

- [ ] Attach the drawing number, revision, plot crosswalk and two zoom levels for each affected row. Check intersections and compare SVG and WebGL edges before release.

### [#4](https://github.com/cenzwong/wixams-3d/issues/4) A1–A2 · Registration and roads

The Greenway trial worsened independent error from 2.16 to 4.25 m. Keep the existing fit. Seven carriageway flags, 41 kerb contacts and four roof pairs remain open.

- [ ] Compare independent ground controls across Greenway and Parcel 3.1. Publish worst error and holdout RMSE before accepting a fit.
- [ ] Check approved kerbs at Vistry and Rowan Road first. Classify the 20 endpoint records against phase drawings. Preserve zero disconnected plan roads and access to 476.

### [#5](https://github.com/cenzwong/wixams-3d/issues/5) N1–N2 · Navigation and street walk

[Browser evidence and clip](qa/source-plan-walk.md) cover the source-plan return fix and mobile panel change. SwiftShader is a software renderer. Physical GPU, touch, screen reader and continuous crossing checks remain open.

- [x] Run an automated WebGL route from 476 past 475 and back overhead, then repeat at Cromwell 118–123. Capture frames with plot edges on and off and verify camera and selection restoration. Record renderer and frame times.
- [x] Repeat town → Cromwell → Greenway → Tilia → Back → Forward → reload → reset → Back at 390 and 1440 px in SVG and software WebGL. Physical touch and screen reader checks remain separate.

### [#6](https://github.com/cenzwong/wixams-3d/issues/6) M1 · Publisher resources

100 of 103 developer/type groups have links after adding the exact Abbey [Gascoyne type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-gascoyne/) to plots 27 and 39. One gap covers garages; the residential gaps remain Oxford 605–606 and Falkirk 23–28. The first-party DWH feed confirms a dated asking/status snapshot for plots 23–28 under the Wixams Falkirk label, but contains no matching floor plan or exterior asset. On 31 December, the current [Barratt Willow Grove page](https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/) did not list Oxford or plots 605–606; a targeted official-domain search found no matching Oxford type page. The Gascoyne mapping supplies type evidence, not plot-specific exterior matching or reuse rights. Keep the media gap open; see [review notes](qa/home-media-review-notes.md).

- [ ] Match each to a local builder schedule with storeys and handedness. Track exterior and floor plan separately. Confirm rights before hosting images.
- [ ] For 475–476 check entrance side, wall spans and roof against a local dimensioned drawing. Keep the Norbury model illustrative pending that match.

### [#7](https://github.com/cenzwong/wixams-3d/issues/7) S1 · Comparable sales

The Tilia and DWH observations below are asking prices and add zero eligible transactions. The official HMLR recheck found four recent Wixams Retirement Village flat/maisonette records. Three are Standard Price Paid records (apartments 141, 214 and 247); one (apartment 234) is Additional Price Paid and remains excluded. An archived, third-party-hosted ExtraCare brochure copy maps 141 and 214 to two-bedroom apartments and 247 to a large two-bedroom apartment. ExtraCare's first-party 2025 brochure confirms the village's one/two-bedroom apartment stock and the available tenure types but gives no apartment-level tenure. The archived copy's revision/distribution and the three units' tenure remain unverified. Keep the three standard records as bedroom-mapped leads, not eligible full-market sales; the production sample remains zero. The 13 Thorne Close candidate (29 July 2026, £287,500) still conflicts with its official EPC, which calls it a detached house and gives no bedroom count. See the [comparable-sales review](qa/comparable-sales.md).

- [ ] Match Land Registry transfers to dwelling attributes and tenure. Deduplicate by dwelling and exclude partial shares. Require five eligible dwellings per category in 12 months for two-bedroom flats and three- and five-bedroom houses.
- [ ] Check development first and label any Wixams fallback. Show median, quartiles, dates and sample count only when the threshold passes.

### [#8](https://github.com/cenzwong/wixams-3d/issues/8) B1 · Greenway View asking prices and advertised areas

[Five Tilia plot pages](qa/area-and-block-review.md#tilia-live-plot-listings--30-december-2026) supply plot-specific asking prices and advertised sizes for plots 68, 77, 73, 125 and 99. The [DWH Willow Grove review](qa/willow-grove-price-range-review.md) records a dated £242,250–£249,491 asking range for six reserved two-bedroom flats at plots 23–28, plus live DWH plot pages for two five-bedroom houses and four three-bedroom houses checked on 31 December. Abbey's current [Gascoyne page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-gascoyne/) identifies plots 27 and 39 as sold two-bedroom coach houses; it publishes no current asking price or numeric whole-home area, and these plots do not satisfy the two-bedroom-flat category. DWH describes its square-footage basis but gives no numeric total area on those pages. The Tilia area method and garage inclusion are unstated, so sizes remain opt-in reference estimates; all DWH unit areas and £/ft² values stay unknown.

- [x] Add dated asking observations through the canonical data generator with publisher links. Keep prices separate from achieved sales.
- [x] Expose the advertised area as an opt-in estimate. Keep verified internal area empty. Compare rate caps using full precision and show one decimal in the result list.
- [x] Record the DWH floor-area definition from its plot pages: internal face of blockwork, garage excluded, areas below 1.5 m clear headroom excluded, and stair area counted on both floors served. The pages provide no numeric total area.
- [ ] Obtain plot-specific internal areas and the Tilia advertised-area measurement basis and garage treatment before promoting any reference values to verified internal area.
- [x] Recheck live plot-matched DWH listings: five-bedroom houses Plot 165 at £835,000 and Plot 60 at £789,995; three-bedroom houses Plot 225 at £446,995, Plot 233 at £436,000, Plot 188 at £457,995 and Plot 231 at £426,000. Direct links and observation date are in the Willow Grove review.
- [x] Recheck Abbey Plot 29 on 31 December: its first-party page still shows Available at £365,000 for The Usher A, a two-bedroom house with a study. Refresh that plot's observation date; it does not satisfy the available two-bedroom-flat task.
- [x] Recheck Abbey's current Royal Gardens overview and The Myrtle page on 31 December. The overview's general two-bedroom availability does not name an apartment plot; Myrtle plots 60 and 134 are sold. Keep the current available two-bedroom-flat price unknown.
- [x] Add ExtraCare's official two-bedroom apartment example (from £185,000 for a 50% shared-ownership share) to the existing retirement-village zone card with availability and fee caveats. Keep it out of plot-level budget and £/ft² matching; see the [ExtraCare review](qa/extracare-apartment-guide-review.md).
- [ ] Find a currently available plot-matched two-bedroom flat. DWH plots 23–28 are reserved in the dated snapshot; Abbey's Myrtle plots 60 and 134 and Gascoyne coach-house plots 27 and 39 are sold. Keep the DWH group range as last-listed evidence only; do not substitute a two-bedroom house or coach house.
- [x] Test Plot 77 at a £340 cap. It is outside at £340.4/ft², even though whole-pound display would round to £340.
- [x] Complete keyboard and empty-result review of the budget panel.
- [x] Add the dated DWH asking range £242,250–£249,491 for six reserved two-bedroom apartments (plots 23–28). Show the source and reservation count in both renderers; keep the six-unit range out of per-home budget and £/ft² matching.
- [x] Label Bellway house-type and development guide links by evidence level in both renderers. The Tailor's £365k–£375k guide links to Bellway's current page; see the [source review](qa/bellway-guide-price-review.md). Do not present the range as a plot-specific asking price.

### G1 · P0 · Correct the review queue before tracing more gardens

The [alignment queue](qa/alignment-batches.md) separates six Cromwell Phase 1 records still awaiting source classification from nine legacy roofs whose identities were reviewed but remain evidence blocked. Three other records are already marked Garage (BLDG-6, 27, 30). P101, P102 and P133 have reviewed roofs but no established private lawn. A single status loses this distinction.

- [x] In scripts/qa_alignment_batches.py separate building use, roof review, garden evidence and bay evidence. Keep a reason and source for each withheld edge. The queue now gives Garage/GarageBlock records an explicit ancillary status before garden classification; evidence coverage separately records shared blocks, garden traces and bays, while per-plan totals retain all 1,538 records.
- [x] Test that garages receive no residential garden tasks, that 101/102 stay unresolved without a boundary drawing, and that 133 appears once without BLDG-24. Check that 108–116 remains one block with nine units.
- [x] Regenerate twice. Both `npm run data:check` runs pass with identical generated counts. The coverage test accounts for all 1,538 source IDs; classification did not change geometry. Report future ID splits separately.

### G2 · P0 · Finish the Cromwell Phase 1 source review

Depends on G1. Inspect BLDG-19 and 34 first, then 14/16/20/23 and 31/32/36 against the [original sheet](../public/site-plans/taylor_wimpey_cromwell_ph1.jpg). Check for ancillary roofs, shared buildings and neighbouring phase duplicates before assigning a number.

- [x] Review the 13 Cromwell Phase 1 garden-only records separately. Plots 118–123 have twelve source-numbered bays; 117, 104, 106–107, 132–135 and 142–148 remain unassigned where no safe plot-specific pair is supported. Keep visitor spaces and ambiguous arrows unassigned. Source reviews: [104](qa/cromwell-104-parking-review.md), [106–107](qa/cromwell-106-107-parking-review.md), [117–123](qa/alignment-batches.md#cromwell-117123), [132–135](qa/cromwell-132-135-parking-review.md), and [142–149](qa/cromwell-142-149-parking-review.md).
- [ ] Replace superseded envelopes in the same change. Preserve a mapping from old IDs to the source labels. Show every unresolved record with a reason and the next drawing required.
- [x] On the deployed SVG fallback, toggle Plot 118's indicative edges and inspect the shared 108–116 block. Plot 118's marks appeared with `fences=1`; the shared block did not acquire per-unit private edges. See the [live renderer review](qa/garden-live-renderer-review.md).
- [x] Keep indicative private-garden fills and edge traces hidden by default in 3D and SVG. The `fences=1` URL option and layer control opt in to both while public landscaping stays visible. Renderer tests verify default-off, toggle and restore behavior. This is a display safeguard, not a boundary-accuracy claim. The deployed SVG R8–R9 plot 148 review confirmed both overlays hide and restore without changing selection; see [browser review](qa/navigation-browser-review.md).
- [ ] Compare corner, terrace and shared block at context and detail zooms using [overlays](qa/garden-overlays/README.md). Verify live SVG/WebGL parity and walk crossings in WebGL; Cloud Chrome exposed only SVG. Automated tests cover shared data and non-collision, but do not close the live renderer check.
- [x] Reviewed legacy roofs BLDG-14/16/20/23/31/32/36 against the original Phase 1 sheet. Their footprints overlay roof areas near printed plot labels, but no schedule maps legacy `TW1-*` IDs to those labels. Kept the IDs and geometry unchanged; see the [source crop review](qa/cromwell-identity-review.md). A matching approved plot schedule is still required before relabelling.
- [x] Rechecked Taylor Wimpey's live Cromwell Place route in ChatGPT Search and the shared browser. Search's indexed page names Phase 1 map images but exposes no asset or crosswalk; the direct route redirects to its general Wixams results page. Keep the seven legacy roof IDs unresolved; see the dated [identity review](qa/cromwell-identity-review.md).
- [x] Reviewed the two spaces labelled 104 beside the brown roof. Candidate traces overlap the registered P104 roof, so parking remains unassigned; added a conflict crop and regression. Obtain a matching approved layout or corrected roof trace before assigning the spaces; see the [detail review](qa/cromwell-104-parking-review.md).
- [x] Reviewed the 106–107 parking row. Trial extents cross the source tree symbol or approach neighboring roof edges, so P106/P107 remain unassigned; added a rejected source crop and regression. See the [detail review](qa/cromwell-106-107-parking-review.md).
- [x] Reviewed the central 132–135 parking cues. The arrowheads around P133 do not establish plot-specific bay pairs; kept parking unassigned and added a source crop/regression. See the [detail review](qa/cromwell-132-135-parking-review.md).
- [x] Reviewed the 142–149 frontage. The 145/149 labelled pairs remain distinct; visitor marks and plots 142–144/146–148 stay unassigned. Added a source crop and regression. See the [detail review](qa/cromwell-142-149-parking-review.md).
- [x] Cromwell 154–159 source recheck: six indicative garden traces and six numbered bay pairs follow their labels; the nearby V-marked spaces are excluded. Added a source-pixel regression and review overlay. Legal title, wall construction and survey accuracy remain unverified. See the [detail review](qa/cromwell-154-159-review.md).
- [x] Cromwell 160–162 source recheck: three indicative garden traces and three numbered bay pairs follow their labels. The V-marked space below 161 remains excluded; the `ah/so` annotation is not treated as plot-level tenure evidence. See the [detail review](qa/cromwell-160-162-review.md).

### G3 · P0 · Willow Grove and remaining rows

Work through the plan table below one contiguous row at a time after the relevant seam check. Start with R8/R9 319–322. Verify OSM way 1502853458 before assigning 319 bays. Keep the six reviewed 320–322 bays. Check 475 has two distinct marked spaces and that the curved corner, shared fence and 476 rear wall agree in plan view.

- [x] Preserve the two marked spaces at 475 and make the 475/476 shared garden edge continuous at the registered wall endpoint. `tests/hazel-south.test.mjs` checks the curve, both bays and shared edge.
- [x] Preserve six source-numbered bays across 320–322. Keep 319's two marks withheld; the nearby OSM garage classification does not identify those marks as its parking.
- [x] Review R8 330–332 as one row. The sales sheet shows two bays each for 330/331 and a tandem pair for 332; the indicative lawn edges meet the registered rear roof edges. Added a source crop, registered overlay and regression that preserves 319's withheld pair. Revision is unknown and the sales sheet is not an approved boundary schedule; see [source review](qa/r8-parking-source-review.md#r8-plots-330332-lawns-and-parking).
- [x] Correct the R8 334–337 bay association: the lower space beside 334 is labelled 336 on the sales sheet. Kept the source trace and reassigned it to 336, which now has three labelled spaces. 334 has no numbered bay in this crop. The 334 and 337 garden candidates remain hidden after checking the 2021 approved layout: its small labels do not link the edge to sales plot IDs, and the 2025 sales sheet does not show a clean private divider. Added a crop and regression. Source review: [334–337](qa/r8-parking-source-review.md#r8-plots-334337-bay-label-correction) and [boundary check](qa/r8-parking-source-review.md#r8-plots-334-and-337-garden-boundary-evidence-check). R8/R9 unique plots with numbered bays fall from 137 to 136, linked plots remain 102, and the full dataset stays at 1,050 bay outlines. See [source review](qa/r8-parking-source-review.md#r8-plots-334337-bay-label-correction).
- [x] Review R8 310–314 green cells. Kept two numbered bays per plot, but left lawns hidden because the sales sheet does not show continuous private dividers at the shared edges and parking/road fronts. Preserved indicative 315 as the neighboring positive case; added crops and regression. See [source review](qa/r8-parking-source-review.md#r8-plots-310314-green-cell-boundary-review).
- [x] Recheck R8 265–271 lawn clearance. Keep 265–270 indicative; plot 271 retains its two numbered bays while its lawn remains withheld for crossing neighboring 272 parking geometry. Added source/overlay crops and tightened the regression. See [source review](qa/r8-parking-source-review.md#r8-plots-265271-lawn-clearance).
- [x] Review R8 205–210 garden/parking overlap. Preserve the printed four bays at 205 and two each at 206–210. Keep 205–208 and 210 lawns withheld where their candidate geometry intersects labelled bays; 209 stays indicative. Added source/overlay crops and a positive/withheld regression. The sales sheet does not support trimming a private boundary around those spaces; see [source review](qa/r8-parking-source-review.md#r8-plots-205210-garden-and-parking-check).
- [x] Review R8 327–329 lawns. Corrected 328/329 roof-side points and reused the exact shared divider; 328 now passes as indicative and 329 remains withheld for a 2.74 m Rosemary Lane clearance against the 2.75 m road half-width. Source/overlay evidence and a regression cover both outcomes. See [source review](qa/r8-parking-source-review.md#r8-plots-327329-rear-lawns).
- [x] Add a reproducible evidence-count snapshot for eighteen reviewed row groups (123–131, 132–147, 214–219/222–224, 234–244, 148–153, 154/156–162, 163–170, 195–202/204, 205–210, 265–271, 304/306–309, 310–314, 315–318, 319–322, 327–329, 330–332, 334–337, and 185/186/188–193). Each group has a source view, registered overlay and row regression. The regression checks generated plot/site-detail counts against every Markdown snapshot row. Current totals are in the [R8 source review](qa/r8-parking-source-review.md); they are post-review counts, not before/after deltas.
- [x] Review R8 plots 234–244 against the R8/R9 sales sheet and registered geometry. The 11 published plots each retain one indicative garden and two numbered bays (22 total). Added a paired context/detail view and a row-count regression; the visible roofs, gardens and parking remain illustrative and no geometry changed. See [source review](qa/r8-parking-source-review.md#magnolia-way-courts-plots-234244).
- [x] Review R8 plots 214–219 and 222–224 against the sales sheet and registered geometry. All nine published Barratt parcels retain one indicative garden and two numbered bays (18 total). Source labels 211 and 212 and parking marks 220/221 have no matching Barratt R8/R9 parcels; same-number DWH 217–221 records carry other site-plan IDs and are not a crosswalk. Added paired view, snapshot regression and source-only absence checks; no geometry changed. See [source review](qa/r8-parking-source-review.md#jasmine-lane-row-plots-214219-and-222224).
- [x] Review R8 plots 123–131 against the sales plan and current registered geometry. Plots 124–131 retain two numbered bays and one indicative garden each (16 bays); plot 123 has two small numbered source marks but no model bay or garden. The plan transform has 5.92 m fit RMSE and 5.14 m independent-check RMSE, so the broad overlay cannot safely resolve the 123/124 association. Keep the marks unassigned and the current geometry unchanged pending local controls or an approved parking schedule. See [source review](qa/r8-parking-source-review.md#primrose-drive-courts-plots-123131).
- [x] Review R8 plots 132–147 against the sales plan, registered roofs, garden records and numbered bays. Fourteen of sixteen plots have one indicative garden plus at least one bay; 146 is garden-only and 138 is unresolved, with 28 linked bays in all. Keep the V-marked visitor spaces beside 146 unassigned and correct the stale one-bay note for 138. Added the paired view and row-count regression; no geometry changed and the sheet revision remains unknown. See [source review](qa/r8-parking-source-review.md#bellflower-and-sunflower-courts-132147).
- [x] Reconcile the 185/186/188–193 parking note against the source sheet and generated records. The eight plotted homes each retain two numbered spaces; the old statement that bay 2 was withheld is stale. Added a paired context/detail view and row-count regression. This does not certify surveyed kerb clearance; see the [R8 source review](qa/r8-parking-source-review.md#r8-plots-185193).
- [x] Reconcile the R8 148–153 driveway-overlay note against generated metadata. All six plots retain two numbered bays; only 148 and 149 have explicit driveway-overlay entries for both bays. Corrected the review, added the paired view and count regression, and changed no geometry. Plot 152 has no such metadata. The source revision and legal boundaries remain unverified; see the [R8 source review](qa/r8-parking-source-review.md#r8-plots-148153).
- [x] Review R8 plots 154 and 156–162 against the printed source dividers, registered roofs, generated gardens and numbered bays. The eight model plots retain two bays each; plot 154 has one indicative garden and the other seven have none. Keep plot 155's printed parking unassigned because no model parcel matches it. Add the paired context/detail view and a row-count regression; no geometry changed. See [source review](qa/r8-parking-source-review.md#r8-plots-154-and-156162).
- [x] Review R8 plots 163–170 against the printed courts and registered roofs. Retain one model bay for plot 163 because the lower printed bay overlaps a registered structure; plots 164–170 retain two each. No indicative garden is published for this group, and no geometry changed. Add the paired view and count regression; private garden limits remain unresolved. See [source review](qa/r8-parking-source-review.md#r8-plots-163170).
- [x] Review plots 195–202 and 204 against the source sheet and registered geometry. The eight plots with numbered parking retain two bays each; leave plot 197's small ambiguous printed mark unassigned. Plot 203 has no model parcel and stays out of the count. Add a paired view and count regression; no geometry changed. See [source review](qa/r8-parking-source-review.md#r8-plots-195202-and-204).
- [ ] Capture source page, revision or explicit unknown, wall endpoints, garden edges and numbered bays independently. Reuse shared vertices. Keep inferred boundaries hidden.
- [ ] Complete the same source and count packet for the remaining rows, and publish historical before/after deltas. Keep the reviewed subset's positive, withheld and absent states distinct; a bay link alone cannot certify a complete parking allocation.

## [Issue #4](https://github.com/cenzwong/wixams-3d/issues/4) · Registration and roads

### A1 · P0 · Resolve registration conflicts

The [Greenway comparison](qa/greenway-registration.md) improved sheet agreement from 2.04 to 0.79 m but worsened independent ground RMSE from 2.16 to 4.25 m. Keep the rejected fit out of production.

- [x] Audit repeated plot numbers across R8/R9, Barratt Parcel 3.1 Phase 2 and the separate DWH Phase 2 plan. Six sample record pairs with matching printed numbers are 679.4–696.8 m or 881.1–889.9 m apart by footprint centroid and have no shared OSM/UPRN identifiers. Added a regression so these stable IDs and site-plan identities cannot be collapsed by plot number. This resolves only the sample identity collision; independent seam controls, the remaining roof pairs and one-active-dwelling checks remain open. See [the identity review](qa/remaining-alignment-evidence.md#reused-plot-numbers-across-plan-revisions).
- [ ] Obtain independent landmarks on both sides of the Tilia/Hopkins seam. Separate fit and holdout points before fitting. Publish source revisions, residuals and worst error in metres. Repeat at Barratt/DWH Parcel 3.1, including council records 79/88/90 and DWH 162.
- [ ] Reject changes that degrade independent checks or create unexplained neighbouring shifts. Preserve alternative revisions in Compare. Verify one active representation per dwelling, stable links and separate block/unit counts.
- [ ] Resolve the four [roof pairs](qa/remaining-alignment-evidence.md) against plot schedules. Check Hopkins 10 against 9 and 12 before moving any roof. Check affordable 88/91 and 93/94 separately.
- [x] Cross-check Hopkins 9/10/12 against the separate first-party Greenway View brochure. Its plot/type key supports those labels, and its transform has 39 fit controls (0.93 m RMSE) plus 20 independent checks (0.97 m RMSE; 2.90 m maximum, plot 10). Added source and registered-overlay crops. The brochure states that the plan is not to scale and has no visible revision; roof identity and both overlap flags remain unresolved. See [the evidence review](qa/remaining-alignment-evidence.md#hopkins-plots-9-10-and-12-secondary-sheet-check).
- [x] Cross-check affordable 88/91 and 93/94 against the individual Tilia sheet. It shows all four labels, with 32 fit controls (0.83 m RMSE) and 16 checks (0.80 m RMSE, 2.91 m maximum), but none of these plot numbers is a control. Added paired crops. Leave the small shared-edge flags open because registration error is comparable to their overlap; source roof polygons are still missing.

### A2 · P0 · Triage roads and missing sheets

- [ ] Review the seven [carriageway flags](qa/geometry-audit-report.md) before the 41 kerb-only contacts. Compare the Vistry seam and Rowan Road spur with approved kerbs. Record measured clearance, source or unresolved reason per ID.
- [x] Published each of the seven current top-hit buffer depths, nominal road width and linework source in the [road review](qa/remaining-alignment-evidence.md). The values are centreline-buffer penetrations, not surveyed kerb clearance. Keep all seven unresolved pending approved kerb/source revisions; keep the 41 kerb-only contacts separate.
- [x] The A2 road evidence note and strengthened clearance regression pass; GitHub Actions run 368 passed the full suite, reproducible-data check, build and Pages deployment. Approved kerb lines are still needed before changing any flagged geometry.
- [x] Added the [road endpoint review register](qa/road-endpoint-review.md) for all 20 reported endpoint rows. It keeps every endpoint unclassified pending approved phase/layout evidence and identifies Station Approach's two same-coordinate rows as one possible future junction. Regression checks the register/report coverage. No road was changed.
- [ ] Classify the [12 distant and eight near endpoints](road-topology-report.md) as legitimate ends, access, future connections or confirmed gaps after approved phase/layout evidence is available. Preserve cul-de-sacs. Require zero disconnected plan roads and continued Plot 476 connectivity.
- [ ] Track historical Lakeview and remaining Harrowden Green in the [inventory](site-plan-inventory.md). Record retrieval attempts, drawing number, revision and extent. Keep unavailable areas explicitly unmapped. Verify supersession before enabling any replacement.
- [x] Catalog the official Harrowden Parcel 4.2 drawing references and revision trail: the later committee record lists PL01 Rev U, landscape Rev F and street proposals Rev F; the September 2017 pack lists earlier revisions. Keep the plan `catalogued_not_georeferenced` because the sheets and extent are still unavailable. See the [source review](qa/harrowden-source-review.md).
- [x] Recheck known drawing numbers through ChatGPT Search. The 2017 committee supplement exposes only earlier revisions; a Companies House MR01 false positive contains a generic Morris Homes site plan but no Wixams, Harrowden or Ampthill Road match and also includes a separate Phase 3–Acre Lane charge. Exclude it; no approved Parcel 4.2 sheet was found. See the [source review](qa/harrowden-source-review.md).
- [ ] Retrieve the actual approved drawings and decision notice for Parcel 4.2 and identify their extent before registration or geometry changes. The direct Bedford register attempt returned a security-service denial in the shared browser; the indexed committee pack contains references only. Continue to track missing Lakeview and other Harrowden sheets separately.

## [Issue #5](https://github.com/cenzwong/wixams-3d/issues/5) · Navigation and walking

### N1 · P1 · Verify navigation after the portrait adjustment

[Browser review](qa/navigation-browser-review.md) records the latest repeat at both target sizes and renderers.

- [x] At 390 × 844 and 1440 × 844, local SVG and SwiftShader WebGL pass Whole town → Cromwell Place → Greenway View → Tilia → Plot 52 → Back → Reset. The shared URL, breadcrumb, selection/history and mobile detail/reset interaction are covered in [the browser review](qa/navigation-browser-review.md).
- [x] On the 31 December rerun, SVG and SwiftShader WebGL pass Whole town → Cromwell Place → Greenway View → Tilia → Back → Forward → reload → reset → Back at both viewport sizes, with no page errors. Captures are linked in the browser review. Touch was emulated; screen-reader and physical touch remain open.
- [x] On the deployed SVG route in Cloud Chrome at 1180 × 740, keyboard-opened Plot 476 details and checked card visibility, source caveats, parcel-label readability and focus outlines through the location, plot and fence controls. See the [desktop review](qa/navigation-browser-review.md).
- [x] On the deployed R8–R9 SVG route at 1200 × 864, selected plot 148 and checked that private garden fills and edge traces both hide with `fences=0` and show with `fences=1`. Selection, detail and camera stay put. This is a desktop SVG check only; it does not verify boundary accuracy, touch, screen-reader or WebGL behavior. See the [live review](qa/navigation-browser-review.md).
- [x] Walk HUD exposes a labelled region and movement group, polite street-status announcement, descriptive direction names, Enter/Space press/release support and visible keyboard focus. Regression is in `tests/walk.test.mjs`.
- [ ] Exercise physical touch and a screen reader on a device. Record device, browser and input method. Keep emulation labelled separately.

### N2 · P1 · Street walk and exterior review

Use the existing walk controls and tests/walk*.test.mjs. The local SwiftShader check confirms the unselected start resolves to Plot 476 and exits to the overhead UI at both target sizes. Still walk past 475, review fences/collisions and return to the overhead view. Repeat on a Cromwell terrace after G2.

- [x] Verify that SVG offers usable map navigation when WebGL is unavailable. The live fallback route completed plot selection, Back and reset at 1200 × 800; automated SVG navigation and walk/collision checks pass.
- [x] Confirm that WebGL mounts without page errors at 390 × 844 and 1440 × 844, starts walking on Alder Street from the Plot 476 default and exits cleanly. SwiftShader is software rendering, so this does not validate device performance.
- [x] Capture six stepped positions on Plot 476 → 475 and Cromwell Plot 118 → 123 with indicative edges off and on. Escape restored URL, selection, overhead camera state and focus in all four runs. This verifies software-renderer control flow only; the [walk review](qa/source-plan-walk.md) records the captures and intervals, and live fence collision/continuous motion remain unverified.
- [x] On the deployed SVG fallback, toggle indicative gardens and edges with the keyboard while Plot 148 is selected. Private garden fills and edge lines appeared and disappeared while the plot card and camera extent remained. This verifies SVG visibility/state only; it does not establish boundary accuracy, WebGL collision or path traversal.
- [ ] On a hardware-GPU browser/device, check walls, visible fences, open paths and crossings with fences on and off. Restore camera, zoom and selection on exit.
- [ ] Record a repeatable moving-camera clip and frame times before and after any fix on the same device. Check for flickering roads, floating fences and disappearing roofs. Document any remaining hardware-specific failures.

## [Issue #6](https://github.com/cenzwong/wixams-3d/issues/6) · Home details

### M1 · P1 · Verify exterior and floor-plan coverage

[Catalogue](qa/home-media-coverage.md) links 100 of 103 developer/type/variant groups. The remaining groups without publisher links are Barratt Oxford (plots 605–606) and DWH Wixams Falkirk (plots 23–28); both still need exact local variant evidence. Review the ancillary group separately after G1.

- [ ] Track exterior and floor plan independently by developer, type, elevation and handedness. Check Hollingford House 130–138, Wickmere 129 and Hartwood 80–84 against the matching revision.
- [ ] For 475/476 compare footprint scale, entrance side, roof and windows with the relevant Norbury drawing. Record wall thickness assumptions and uncertainty. Keep speculative solar details opt-in.
- [x] Compared Plot 476's 4.06 × 9.00 m model body with the dimensioned Norbury End TF (4.107 × 8.666 m) and Mid TF (4.158 × 8.675 m) Barratt reference plans. Model is 47/98 mm narrower and 334/325 mm deeper. The Willow Grove listing does not identify End vs Mid, so no dimension or roof geometry changed. See [the source-backed comparison](qa/area-and-block-review.md#plot-476-envelope-cross-check).
- [x] Focused Norbury area test passed; GitHub Actions run [376](https://github.com/cenzwong/wixams-3d/actions/runs/52820695885) passed tests, data check, build and Pages deployment for this comparison.
- [x] Added the direct Plot 476 Barratt listing citation; run [377](https://github.com/cenzwong/wixams-3d/actions/runs/52821067944) passed full CI, data check, build and Pages deployment.
- [x] Show existing publisher credit, source-page description and “Publisher link only” rights status beside links in both renderers. Keep publisher content on its source page unless reuse permission and the correct variant are verified.
- [x] Keep “Show matching plots” available in the SVG fallback for named house types without a verified media link.
- [x] Logged the council-hosted 2021 R8/R9 site-layout schedule as a candidate only. It gives aggregate type/area counts but says no planning-authority consultation occurred; no plot-level crosswalk or image rights were verified. Do not populate M1 or B1 production records from it. See the [council record review](qa/r8-council-record-review.md).
- [ ] Verify use rights, alt text, missing and mirrored variants, and lazy loading before adding embedded images. Report links, usable assets and unresolved variants separately.

## [Issue #7](https://github.com/cenzwong/wixams-3d/issues/7) · Sales evidence

### S1 · P1 · Validate comparable sales before showing estimates

[Comparable sales](qa/comparable-sales.md) documents the empty input dataset. Keep the insufficient-data state until qualifying transactions exist.

- [ ] Match dwelling identity, tenure, sale date, bedrooms and property type. Separate asking prices, partial shares and full-market transactions. Deduplicate repeat listings and exclude stale records.
- [x] Test four versus five distinct eligible dwellings in 12 months for two-bed flats and three- and five-bed houses. Check development-first selection and labelled Wixams fallback.
- [x] Verify median, quartiles, period, geography and sample size against a hand-calculated fixture. Keep test records out of production.

## [Issue #8](https://github.com/cenzwong/wixams-3d/issues/8) · Budget filters

### B1 · P1 · Verify budget and price-per-area results

The [area review](qa/area-and-block-review.md) identifies 1,106–1,117 ft² as other-site Norbury references. Keep this range opt-in pending plot-specific evidence.

- [ ] Capture internal area, basis and source per unit. Exclude garage, garden and whole-block area. Convert m² using 10.7639. Leave zero or absent area unknown.
- [x] Test £360,000 ÷ 900 ft² at an inclusive £400 cap, partial shares, unknowns and estimates crossing the cap. Separate possible matches from exact results.
- [x] Add an affordable classification filter sourced only from the explicit `isAffordable` marker. Label unmarked records separately and do not present that state as tenure.
- [x] Combine recorded bedrooms with affordable classification and reconcile map counts. Both renderers return 73 for marked affordable with bedrooms set to All; selecting two bedrooms returns zero classified matches and identifies all 73 as missing a bedroom count.
- [ ] Add tenure filtering after source-backed tenure data is available. None of the current 1,538 plot records has a tenure value.

### B1 · Live desktop keyboard and empty-state check · 30 December 2026

On the deployed SVG route, Tab reached the Max £/ft² control, the £100 cap produced the accessible “No matches. Try wider limits.” state, and the panel retained its separate 50-record insufficient-evidence count. Keyboard focus was visibly outlined. Returning the cap to £340 restored Plot 68 as a possible match at £332.6/ft². This closes the desktop keyboard and empty-state review; it does not supply verified unit areas, bedrooms or tenure.

## Progress · 31 December 2026

| Ticket | State | Remaining acceptance |
|---|---|---|
| G1 | In progress | Eight withheld garden references still need source-level boundary evidence |
| G2 | In progress | Private garden fills and edge traces are opt-in in both renderers; remaining Cromwell Phase 1 identities and private boundaries need approved schedules |
| G3 | In progress | 18 reviewed R8 row groups have count regressions; CB/26/02260/DOC for R6/R8/R9 is still pending and CB/26/02261/DOC has a different parent approval; remaining rows, source-only 211/212 and 220/221 identity, plot 123/124 bay association, 319 garage association and 156–170 boundaries still need source evidence |
| A1 | In progress | Independent Tilia/Hopkins and Parcel 3.1 ground controls and roof-pair schedules are missing |
| A2 | In progress | Harrowden Parcel 4.2 drawing revisions are catalogued, but the actual sheets/extent, approved kerbs and endpoint classifications remain unavailable |
| N1 | In progress | Automated SVG and SwiftShader routes pass; physical touch and screen-reader review remain |
| N2 | In progress | Stepped software-renderer routes pass; hardware-GPU fence crossings and timing remain |
| M1 | In progress | 100/103 groups have publisher links; exact Oxford/Falkirk variants and reuse rights remain unresolved |
| S1 | In progress | Production comparable-sale sample is still zero; verified full-market transactions are needed |
| B1 | In progress | Budget/rate logic and empty state are tested; plot-specific internal areas and tenure are still absent |

Pages runs [501](https://github.com/cenzwong/wixams-3d/actions/runs/53001763133),
[502](https://github.com/cenzwong/wixams-3d/actions/runs/53002549637) and
[503](https://github.com/cenzwong/wixams-3d/actions/runs/53002954492) passed
data checks, build/test jobs and deployment. The latest local G2 renderer
regressions passed, and the required inputs for source and device checks remain
open.

### Batch · G1 verification · 30 December 2026

Rebuilt generated data and alignment queue from canonical inputs, then reran `npm run data:check` to confirm the second regeneration is deterministic. The Cromwell Phase 1 report still distinguishes the three garages, unresolved private boundaries at 101/102/133, and the 108–116 shared block. All 1,538 historical baseline IDs remain accounted for by the existing coverage test; current generated plot count differs because records are split into dwelling identities. `npm test` passed 255 tests. No geometry was changed in this verification batch. G1 remains open for source classification outside the existing exceptions.

## Evidence review · 30 December 2026

The checked local SVG preview at 1200 × 800 rendered Whole town and Tilia Greenway View. The village selector, zoomed map, hierarchy breadcrumb and plot selector were visible. This is a browser visual check of the SVG renderer. It does not count as mobile, physical touch, screen-reader or WebGL verification.

| Batch | Verified | Evidence gap and next source needed |
|---|---|---|
| G2 | Reviewed source crops for BLDG-19 and BLDG-34 using the Phase 1 sheet and registered transform. Targeted Cromwell frontage and alignment tests pass. | BLDG-19 overlaps the affordable/shared-ownership block region near 117–123; BLDG-34 lies by the 114 parking label and an ancillary-looking roof. No plot schedule links these old IDs to numbered units. No roof, garden or bay relabelled. Obtain the approved schedule or source-level identity evidence. |
| G3 | `tests/hazel-south.test.mjs` checks the 475–476 curved corner, paired bays and shared garden edge. `tests/r8-319-322.test.mjs` checks six source-numbered bays across 320–322 and keeps 319 unassigned. | OSM way 1502853458 and the plan do not establish which numbered bays belong to 319. Obtain a first-party plot schedule. Street-view comparison and remaining source-row review are also open. |
| A1 | Registration regression passes and current report retains the rejected fit outside production. | Independent ground controls across both seams and roof-pair identity schedule are absent. Do not alter transforms. |
| A2 | Road conflict and topology regressions pass. Current rebuild reports 7 carriageway hits, 41 kerb-only contacts, zero disconnected plan roads and Plot 476 connectivity. | Roadway clearances and old Lakeview / Harrowden drawing revisions need approved source sheets. Preserve the report flags. |
| N1 | WebGL mounted with SwiftShader at 390×844 and 1440×844. Whole town → Cromwell Place → Greenway View → Tilia → Plot 52 → Back → Reset passed at both sizes with no page errors. The deployed `ab24b8e` mobile check confirms the top bar fits and Reset remains tappable with details open. | Keyboard, screen-reader and physical touch reviews remain outstanding. |
| N2 | Automated collision tests pass. Local SwiftShader walk entered on Alder Street at both viewports and exited without page errors; deployed `ab24b8e` mobile smoke confirms the default Alder Street start and clean exit. The shared cloud browser still reports WebGL disabled and falls back to SVG. | No moving-camera route past 475 or physical-device timing review yet. SwiftShader produced only 2–3 animation frames in 1.8 s, so its software-renderer timing is not a hardware performance result. |
| M1 | Media coverage and matching tests pass. | Publisher link is not image reuse permission. Exact plot-specific elevations, rights and the two named unresolved type groups need publisher evidence. |
| S1 | Comparable-sales tests pass, including insufficient samples, duplicates and partial-share exclusions. | Production comparable-sale input remains empty. Keep estimates in insufficient-data state. |
| B1 | Affordable classification combines with bedrooms; SVG and desktop WebGL counts match, and missing bedroom counts are called out. | No mapped plot has a tenure value, and all 73 affordable-marked records lack bedroom counts. Generated plots also lack sourced unit-level internal areas. Keep tenure, bedroom-group conclusions and exact £/ft² unresolved until evidence is added. |

### N1 walk-control accessibility · 30 December 2026

The Walk HUD now labels its region and movement group for assistive
technology, announces the current street politely, and gives each directional
button a descriptive name. Enter and Space hold/release the same movement
state as pointer input; keyboard focus is visible. `tests/walk.test.mjs`
directly checks key press, release and ignored keys. Physical touch and
screen-reader verification still require a device. GitHub Actions run
[372](https://github.com/cenzwong/wixams-3d/actions/runs/52818085985)
passed the full suite, data check, build and Pages deployment. Locally, 58/61
tests passed; the other three invoke Python subprocesses blocked by this
workspace's sandbox. The direct key-handler regression also passed full CI
and Pages deployment in run [374](https://github.com/cenzwong/wixams-3d/actions/runs/52819315068).

### Batch · B1 explorer and filter review · 30 December 2026

Moved Budget & results to the top of the explorer sections. It was previously
inserted before the filter count inside the collapsed Plot Filters disclosure,
so the budget control was inaccessible until that unrelated section was opened.
Local WebGL browser checks at 390 × 844 and 1440 × 844 confirmed independent
visibility, £500,000 maximum-price filtering, £400/ft² maximum-rate filtering,
clear-filter behavior, and no page errors. Desktop URL history restored the
previous max-price-only state on Back after a max-rate change. Existing rate
logic leaves area-unknown properties in the insufficient-evidence count and
only uses the 1,106–1,117 ft² Norbury reference when explicitly selected; it
does not promote the reference to verified plot area. The full local suite
passed 257 tests and the production build succeeded. Keyboard empty-result
flow passed; a combined village/developer/site-plan/price query returned 47
records, sorted Plot 292 lowest, and list selection opened the same plot and
updated the URL. Map-pin/count reconciliation and unit-level internal-area
evidence remain open.

The full suite passed 255 tests. `npm run build`, `npm run data`, `npm run data:check` and `git diff --check` passed for the G1 verification commit. No unsupported property evidence or new geometry was introduced in these review batches.

### Batch · Cromwell 120–121 marked parking · 30 December 2026

Reviewed the Taylor Wimpey Phase 1 source crop at original pixels
(320, 1190)–(370, 1260). It has four separately divided spaces, two marked
120 and two marked 121. Traced those four bays in source coordinates and
linked each pair to its matching plot. The registered overlay aligns to the
printed court; the generated collision review found no bay intersection.
The Cromwell Phase 1 queue moved P120 and P121 from garden-only to linked
(27 to 29 linked records; 19 to 17 garden-only). No other geometry changed.
Parking for 117–119 and 122–123 remains unassigned because this crop does
not show a comparably clear match for them. The traces are indicative and
do not establish legal or exclusive allocation.

Validation: `npm run data`, `npm run data:check`, `npm run build`, and
`npm test` passed (255 tests). The first sandboxed full-suite attempt was
blocked because Node could not spawn Python (`EPERM`); the same suite passed
when rerun with child-process execution enabled. Source crop and registered
overlay were reviewed visually. G2 remains open for its other records and
the approved plot schedule needed to resolve synthetic roofs.

### Follow-up batch · Cromwell 118–119 marked parking · 30 December 2026

The adjacent source crop at original pixels (215, 1170)–(300, 1250) shows
two spaces labelled 118 and two labelled 119. Added four separate bay
traces; inset the roof-facing edges to clear the registered pink roofs.
The full generated collision check passes. The Phase 1 queue now reports
31 linked and 15 garden-only records. Parking at 117 and 122–123 remains
unassigned. The source labels support plot association, while the
indicative traces do not establish exclusive allocation.

Validation: `npm run data`, `npm run data:check`, `npm run build`, and the
full suite passed (255 tests). The registered source overlay was reviewed
at detail zoom. G2 remains open for the unreviewed Phase 1 records and
source-level identity evidence.

### Follow-up batch · Cromwell 122–123 marked parking · 30 December 2026

Inspected the remote court at original pixels (350, 1080)–(520, 1220).
It shows separate pairs labelled 123 and 122 across the shared block.
Added four individual indicative bays and confirmed their registered
outlines against the printed dividers. Generated collision and overlap
checks pass. Cromwell Phase 1 now has 33 linked and 13 garden-only records;
plot 117 remains garden-only with parking withheld.

Validation: `npm run data`, `npm run data:check`, `npm run build`, and
`npm test` passed (255 tests). The source crop and registered overlay were
reviewed at detail zoom. G2 remains open for other Phase 1 records and the
approved schedule needed to reconcile synthetic roof IDs.

### Batch · Barratt 475–476 shared boundary · 30 December 2026

Reviewed the 1B source overlay around plots 475 and 476. Plot 475 retains
its curved corner and two separately divided marked parking spaces. The
two indicative garden rings shared the same wall endpoint with a 1 cm
rounding difference. Reused plot 475's registered endpoint in the 476
garden, making the shared fence edge continuous. Added a focused regression
for the pair, the curved return and both bays. The site plan does not
establish legal garden limits or wall thickness.

Validation: focused Hazel Road test passes. `npm run data:check`,
`npm run build`, and the full suite pass (256 tests). G3's R8 319 remains
withheld because the detached OSM garage has no first-party plot schedule
connecting it to the printed spaces.

### N1 live navigation check · 30 December 2026

On the deployed SVG renderer at 1200 × 800, followed Whole town → Cromwell
Place → Greenway View → Tilia, opened Plot 52 details, used browser Back,
and reset to Whole Town. The developer breadcrumb, plot details, unknown
price state and history reset were visible. N1 remains open for live
WebGL, target-width visual checks and physical input/accessibility review.

### G3 evidence check · R8 plot 319 · 30 December 2026

Confirmed the nearby OSM way 1502853458 is classified as a one space
garage. It has no plot label. Plot 319's separate nearby-footprint note
references way 1502853485 and still requires identity verification. Added
a regression to preserve this distinction and keep both 319 bay markings
withheld. This verifies the OSM feature class only; it does not allocate
the garage or parking to a plot. A first-party schedule or surveyed layout
is still required.

### G3 regression and handoff · 30 December 2026

Re-ran `tests/hazel-south.test.mjs` and `tests/r8-319-322.test.mjs`: both
pass. The 475–476 test asserts the curved corner, the two numbered 475 bays,
and one exact shared garden edge. The R8 test asserts six bays for 320–322
and none assigned to 319. Updated the handoff and alignment skill with these
verified subchecks. No geometry changed. Remaining-row review, first-party
identity evidence for 319, and overhead-to-street visual comparison remain
open.

### A1 registration recheck · 30 December 2026

Re-ran `python scripts/qa_greenway_registration.py` and
`tests/plan-registration.test.mjs`. The audit is reproducible: 123 matches,
74 training inliers and 41 spatial holdouts; sheet agreement improves from
2.04 m to 0.79 m while independent ground-control RMSE worsens from 2.16 m
to 4.25 m. The original transform remains in production. No new independent
ground controls or plot schedules were found, so no transform or roof pair
changed. Obtain dated, independently identifiable landmarks on both sides
of each seam before fitting; keep the four roof pairs unresolved.

### A2 topology and conflict recheck · 30 December 2026

Re-ran `tests/road-loop-review.test.mjs` and
`tests/road-conflicts.test.mjs`: both pass. The current audit still reports
seven carriageway contacts and 41 kerb-only contacts, with zero disconnected
plan roads and Plot 476 connected. Station Approach's two listed endpoint
rows share one coordinate and remain one possible future junction. No road
was snapped or clipped: the seven contacts still need approved kerb evidence
or a per-record source-backed disposition, and endpoints remain candidates
until phased layouts establish whether each is a legitimate end or a gap.

### A2 endpoint review register · 30 December 2026

Added `docs/qa/road-endpoint-review.md` to account for all 12 >10 m and eight
2.5–10 m endpoint rows. It records nearest-road and gap values from the
generated topology report, marks them unclassified until approved phase and
kerb/layout evidence is available, and treats the identical Station Approach
start/end coordinates as one possible future junction location. The focused
road-loop regression verifies all 20 records and both dispositions. The focused
road tests, build and reproducible-data check passed locally. The full local
suite passed 58/61; its three Python-spawning checks are blocked by this
workspace's `spawnSync python3 EPERM` restriction. No road geometry changed.
GitHub Actions run [370](https://github.com/cenzwong/wixams-3d/actions/runs/52816957961)
passed the full suite, data check and build, then deployed Pages successfully.

### M1 media attribution and matching · 30 December 2026

Publisher link records already carried `credit`, `rights` and `sourcePage`,
but neither renderer showed those fields. Added a shared resource card that
renders the link, representative-home caveat, credit, source reference and
“Publisher link only” status. In SVG, “Show matching plots” remains available
for a named type even when media is absent. Oxford and Wixams Falkirk still
have no matched publisher resource; no image is embedded because reuse rights
and exact local variants are unverified.

Checked the SVG fallback in headless Chromium at 1440 × 900 and 390 × 844.
Both screenshots show the attribution card; the 390 px document stays 390 px
wide. A Plot 605 smoke check confirmed a zero-media Oxford card still exposes
“Show matching plots” and updates the filter URL. No page errors. Evidence is
in [desktop](qa/m1-media-resource-desktop.png) and
[mobile](qa/m1-media-resource-mobile.png) captures. The two targeted media
tests pass, `npm run build` succeeds, and the full suite passes 259 tests.
Pages run #330 and navigation browser run #18 both pass for this commit.

### S1/B1 evidence and threshold recheck · 30 December 2026

Added explicit four-versus-five fixtures for all supported groups: 2-bed
apartments, 3-bed houses and 5-bed houses. Four distinct qualifying sales
remain insufficient; five produce the expected labelled estimate. Existing
fixtures continue to check deduplication, partial-share exclusion, development
preference, Wixams fallback and hand-calculated quartiles. Production sales
data remains empty because no matched five-sale set is available.

Rechecked current public market evidence. A Southern Cross 2-bed apartment
advertised at 748 ft² and £225,000 is marked Sold STC, so its price is not a
completed transaction; the listing does not identify a mapped plot. The
street-level sold-price average combines property types and is not a bedroom
group sample. Neither value was added to S1 or B1. Exact plot rates remain
unknown without unit-linked internal-area evidence. `npm test` passed 260
tests; `npm run data:check` and `npm run build` pass.

Added a shared budget filter for explicit affordable classification. The
“Marked affordable” option includes only `isAffordable: true`; “Not flagged
affordable” includes false or missing flags and carries a note that this does
not establish tenure. A fixture covers all three data states. Browser review
at 1440 × 900 and 390 × 844 confirms the control and helper copy render in SVG;
choosing “Marked affordable” returns 73 explicit matches without page errors.
Screenshots are in [desktop](qa/affordable-classification-1440.png) and
[mobile](qa/affordable-classification-390.png). The full suite passes 261 tests,
and build/data checks pass. Pin/count agreement, combined bedrooms/tenure
query, plot-specific internal areas and device review remain open. Pages run
#333 passed for `0debe7e`; the deployed 390 × 844 source-plans route shows the
control and note, returns 73 marked records and has no browser errors.

### B1 · Bedroom evidence and map-count parity · 30 December 2026

The bedroom selector combined with affordable classification returned zero
records without explaining why: all 73 explicitly affordable-marked records
have no bedroom count. Updated the result status to report missing bedroom
counts separately. A fixture checks both a partial match plus an unclassified
record and a query with only unclassified records. Desktop SVG and SwiftShader
WebGL checks produce the same combined-query result, and SVG mobile shows the
same status. Screenshots are in [SVG](qa/affordable-bedroom-map-svg-1440.png)
and [WebGL](qa/affordable-bedroom-map-webgl-1440.png). The status is now
immediately below the filter summary and remains visible while the panel
scrolls. SVG checks pass at 1440 × 900 and 390 × 844; WebGL passes at 1440 ×
900. All 262 tests, `npm run data:check` and `npm run build` pass. Tenure is
absent from all 1,538 mapped records; no tenure options or bedroom labels have
been inferred.

### G3 · R8 156–170 garden conflict review · 30 December 2026

Reviewed the R8/R9 source candidates for the southern 156–170 frontage. The
candidate lawns for 157–159, 161, 163–166 and 168–170 intersect OSM garage
ways 1502853441–1502853446 and remain withheld. The indicative lawns for 160,
162 and 167 pass; Plot 156 has no garden trace. The source sheet does not tie
the detached garages to plot numbers or draw a clear boundary around them, so
no edges were shortened or relabelled. The [parking review](qa/r8-parking-source-review.md)
records the affected IDs. Obtain a first-party plot/garage schedule or survey
before changing these candidate gardens. Bay evidence remains independent.

### B1/M1 · Royal Gardens house-type source review · 30 December 2026

Found the Abbey New Homes [Royal Gardens overview](https://abbeynewhomes.co.uk/developments/royal-gardens/overview), which publishes representative 1–5 bedroom house types and advertised starting prices, including The Bower (2 bed, from £315,000), The Usher (3 bed, from £350,000), The Dendy (3 bed, from £400,000), The Pembroke (4 bed, from £430,000), The Ripley (4 bed, from £450,000), and The Stewart (5 bed, from £600,000). The page links publisher house-type pages and an indicative site layout. These are marketing prices, not completed sales or affordable-housing prices.

Also found [S24-105-01E](https://ashvalecivilengineering.co.uk/wp-content/uploads/2025/07/Wixams-Plan.pdf), a one-page layout whose schedule lists 175 homes including 43 affordable dwellings, with bedroom counts by type. The drawing does not identify the mapped RG-* IDs or establish that its schedule matches the currently modelled Royal Gardens Phase 1/2 data. The marketing page lists a different set of types and a different advertised mix. This candidate schedule therefore cannot safely populate plot bedroom, tenure, price, or media fields.

No production changes made. Keep plot-level matching and affordability filters unchanged until an approved plot schedule or a demonstrated drawing-to-model registration links the schedule to individual records. Current official marketing evidence may be used only as clearly labelled development-level context; it is not a completed-sales estimate. `npm run build`, `npm run data:check`, `git diff --check` and the full 262-test suite passed. The first sandboxed test run could not spawn Python (`EPERM`); rerunning with child-process execution enabled passed. No visual regression was needed because this batch changes documentation only.

### N1/N2 verified subchecks · 30 December 2026

Split completed emulated browser work from the remaining device review in the
checklist and handoff. The recorded local SwiftShader route covers SVG and
WebGL at 390 × 844 and 1440 × 844, selection/history, reset, the mobile detail
sheet, and a default Plot 476 walk start/exit on Alder Street. Re-ran
`tests/svg-navigation.test.mjs`, `tests/walk-view.test.mjs` and
`tests/walk.test.mjs`: all pass. SwiftShader is not hardware timing evidence.
Walking past 475, live fence toggles/collisions, screen reader, physical touch
and device frame timings remain open. No geometry changed.

### Batch · G1 Cromwell evidence classification · 30 December 2026

The Cromwell Phase 1 table said Plot 102 parking was unassigned even though
the generated site details contain two numbered driveway records. Updated
the report generator to count marked bays independently from roof and garden
evidence and link the first-party Taylor Wimpey Phase 1 plan. The garden
boundary remains unverified; no lawn or fence geometry changed. Added a
regression for both bay count and source link. `npm run data:check` passed,
confirming that a second regeneration reproduces the generated data and
report. The eight garden references without verified replacement matches
remain withheld. `npm run build`, `npm run data:check`, and the full suite
passed (257 tests). The report update changes no geometry, so the source plan
and generated evidence table were checked; rendered geometry remains the
same as the prior review.

### Batch · G2 Cromwell remaining evidence review · 30 December 2026

Rechecked the open Cromwell 117–123 records against the prior source crops.
The twelve spaces for 118–123 remain clearly numbered and linked. The crop
does not support assigning 117's parking. BLDG-19 overlaps the shared-block
region and BLDG-34 sits by the 114 parking label, but neither model ID can be
matched to a dwelling by the available sheet. Kept all three unresolved and
made no geometry changes. Added a regression that keeps the source and
schedule dependency visible. Obtain the approved unit schedule and clearer
plot-specific parking evidence before changing these records.
`npm run build` and `npm test` passed (258 tests).
The first two CI data-check runs exposed that the new G2 note had been placed
in the generated report rather than its generator. Moved it to
`scripts/qa_alignment_batches.py`; `npm run data:check` now passes with the
note reproduced deterministically.

### G2 · Cromwell 154–159 trace recheck · 30 December 2026

Reprojected the current roofs, garden outlines and bay polygons onto the
archived Taylor Wimpey Phase 1 sheet at original pixel scale. Six gardens
follow the visible green cells; all six numbered parking pairs map to their
printed plot IDs. Plots 156 and 159 have transverse pairs south of the roofs;
154, 155, 157 and 158 have east-side pairs. The nearby V-marked spaces remain
excluded. The source overlay and source-pixel regression are in
[the review](qa/cromwell-154-159-review.md). No production geometry changed.
The drawing remains illustrative, with 2.26 m fit RMSE and no independent
checkpoints. `npm run data:check`, `npm run build`, and all 263 tests pass.

Extended the same source-pixel fixture to plots 160–162. The east-side pairs
for 160 and 161 and the transverse pair for 162 align to the printed labels;
the V-marked space below 161 remains outside all traced bays. Added a separate
detail crop and review note. No production geometry changed.

### Batch · A2 Station Approach loop triage · 30 December 2026

The topology report lists Station Approach's ring start and end at the same
coordinate, each 8.3 m from an OSM tertiary road. Confirmed they are one
closed-loop junction candidate rather than two separate dead ends. The
existing regression checks both endpoint records share coordinates and carry
`closedLoop`. Kept the connection unresolved because the masterplan identifies
Station Approach as planned for 2030 and no approved kerb/phase drawing
supports snapping it to the current road. No road geometry changed.

### Batch · G2 Cromwell identity queue correction · 30 December 2026

Classified BLDG-14/16/19/20/23/31/32/34/36 as `review_blocked`: their source
review is recorded, but a matching plot schedule is still required to map the
legacy IDs. They no longer appear as unreviewed. The generator keeps their
roof, garden and parking evidence separate, and the regression checks the full
blocked ID set plus the source-review reason. No geometry changed. `npm run
data:check`, all 263 tests, and `npm run build` pass.

### Batch · G2 Cromwell plot 104 parking triage · 30 December 2026

Reviewed the two source labels 104 beside the brown roof. A trial trace put the
lower candidate inside the registered P104 roof and the upper candidate
against its edge. The data pipeline rejects the bay/roof collision. Removed the
candidate geometry and kept P104 parking unassigned. Added a rejected source
overlay and a regression that prevents publication while the conflict remains.
See [the review](qa/cromwell-104-parking-review.md). No production geometry
changed. `npm run data:check`, all 264 tests, and `npm run build` pass.

### Batch · G2 Cromwell plots 106–107 parking triage · 30 December 2026

Reviewed the source labels and parking row for 106–107 against the registered
Phase 1 sheet. Trial bay extents cross the tree symbol or approach neighboring
roof outlines; the raster does not support a reliable plot-specific trace.
Kept P106/P107 parking unassigned and left P105's pair unchanged. Added a
rejected overlay and regression. See [the review](qa/cromwell-106-107-parking-review.md).
No geometry changed. `npm run data:check`, all 264 tests, and `npm run build`
pass.

### Batch · G2 Cromwell plots 132–135 parking review · 30 December 2026

Reviewed the central source crop around P133. The nearby 132/134/133 arrowheads
do not define plot-specific bay pairs for 132–135. Kept all four parking links
unassigned and added a source crop plus regression. See [the review](qa/cromwell-132-135-parking-review.md).
No geometry changed. `npm run data:check`, all 264 tests, and `npm run build`
pass.

### Batch · G2 Cromwell plots 142–149 parking review · 30 December 2026

Reviewed the west frontage crop. The 149 and 145 pairs are individually
labelled and remain separate. Visitor marks north of 149 are excluded. Plots
142–144 and 146–148 have no plot-labelled bay rectangles in the crop, so their
parking remains unassigned. Updated the generated report and added a source
crop/regression. See [the review](qa/cromwell-142-149-parking-review.md).
No geometry changed. Data check, all 264 tests and build pass.

### Batch · A2 Harrowden Parcel 4.2 drawing-reference lookup · 30 December 2026

The official 6 November 2017 committee minutes for `CB/16/04143/RM` and
`16/02595/MAR` confirm the 187-home Parcel 4.2 proposal and name approved
plan `B026/P/PL01 Rev U` and affordable layout `B026/P/AH01 Rev D`; they also
record 47 affordable homes. These minutes supply plan references and scheme
context only. A follow-up public search for the layout drawing timed out, and
no drawing image or registration controls were obtained. No site geometry or
plot-level affordable classification changed. The next source request is the
decision notice and approved layout from both planning registers; keep
Harrowden geometry unmapped until those sheets and their extent are verified.
See the [source review](qa/harrowden-source-review.md).

### Batch · G3 R8 source-row review · 30 December 2026

Reviewed source and registered overlays for 205–210, 265–271, 304–309,
310–314, 315–318, 319–322, 327–329 and 330–337. Kept individually numbered
bays where the sales-sheet labels support them. Withheld lawn candidates that
cross labelled parking, lack clear private dividers, or rely on a registration
too coarse for the narrow garden cells. Corrected the lower bay beside 334 to
plot 336; 319's detached-garage identity remains unresolved. See the row-level
records in [R8 parking and garden source review](qa/r8-parking-source-review.md).

`npm run data`, `npm run data:check`, `npm run build`, and `git diff --check`
pass. All changed R8 tests pass. GitHub Actions run 364 passed the complete
suite, data check and build, then deployed Pages. The three unrelated tests
that spawn Python cannot run from this cloud shell (`spawnSync python3 EPERM`);
the remote CI runner permits those child processes. G3 still needs the
remaining R8 rows and local controls for garden registration.

### Batch · A1 Hopkins plots 9, 10 and 12 secondary-sheet check · 30 December 2026

Compared the joint Greenway sheet with the separate Hopkins brochure. The
second source prints plots 9, 10 and 12 and links them to the Lynford, Brundon
and Southorpe type names. Its source transform uses 39 fit points (0.93 m
RMSE, 2.98 m worst fit residual) and 20 independent checks (0.97 m RMSE,
2.90 m worst check at plot 10). Saved a crop and registered footprint overlay.
The brochure says the layout is not to scale and exposes no revision label;
the overlaps remain unconfirmed, so no footprint moved. The affordable pairs
88/91 and 93/94 still need original shared-block polygons and matching
registration. Focused alignment evidence test and `npm run data:check` pass.

The Tilia sheet was also reviewed for 88/91 and 93/94. All four plot labels
are visible, but none is among that sheet's 32 fit points or 16 independent
checks. Its 0.80 m check RMSE and 2.91 m maximum remain too coarse to resolve
the small shared-edge flags. Added a paired source/overlay crop; no boundary
was shifted. GitHub Actions run 366 passed full tests, data check, build and
Pages deployment.

### Batch · G3 R8 plots 315–318 evidence review · 30 December 2026

Reviewed the registered source crop and overlay. Preserved the two labelled
bays at each plot. The 315 and 316 lawn candidates remain indicative; 317
remains withheld on its building conflict; 318 has no source-supported garden
polygon and stays untraced. Added a focused regression and review record. No
production geometry changed. Sales-sheet revision is unknown; garden edges
remain indicative only. `npm run data:check`, `npm run build`, and all 270
tests pass.


### N2 live Pages browser availability check · 30 December 2026

Revisited the deployed site in the Cloud Chrome browser at the existing source-plans route. The page mounted the SVG fallback; the browser reported no WebGL context and the page contained no canvas. Walking controls therefore were not available in this browser, so the walk, live fence toggle, and collisions remain unverified here. This is a browser capability limit, not evidence that the deployed WebGL build fails. Local SwiftShader interaction checks remain software-renderer evidence only.

### Batch · G3 R8 plots 304 and 306–309 registration evidence · 30 December 2026

The source sheet labels lawn cells at 304 and 306–309 and two parking bays at
each. The existing 304/306/307/308 garden candidates cross neighboring labels
or the road edge in the registered overlay. The area transform has 5.92 m fit
RMSE and 5.14 m independent-check RMSE, too coarse for these narrow private
cells. Kept all four candidates unverified/hidden and 309 untraced; preserved
the ten labelled bays. Added crop, overlay and regression. No production
geometry changed. `npm run data:check`, `npm run build`, and all 271 tests
pass. Obtain local roof controls before tracing these boundaries.

### Batch · G3 R8 plots 319–322 garden registration correction · 30 December 2026

The sales-plan overlay placed all four public garden candidates across their
printed roof areas under the current 5.92 m / 5.14 m area registration. Changed
the pipeline to withhold 319–322 with reason `registration`; the digitised
candidates remain for review. Preserved the six source-numbered bays on 320–322
and kept the detached-garage court at 319 unassigned. Added a source crop,
overlay and regression. A local roof-controlled fit is required before garden
edges can be restored. `npm run data:check`, `npm run build`, and all 272
tests pass.

### Batch · A2 Parcel 3.2 archived road layout check · 30 December 2026

Reviewed archived attachment B from Bedford Archives record
`BorBPC65/4/20 (a–d)`. The sheet labels the Vistry internal roads and carries
an approval history, but the current source-to-world fit has 4.17 m RMSE and
two held-out checks have 5.76 m RMSE. It confirms named layout context only;
that error is too large for kerb clearance or short-gap classification. Kept
all seven carriageway contacts and all 20 endpoint candidates unchanged and
unclassified. Added the distinction to the endpoint register, handoff and
alignment skill, with a regression test. Approved kerb geometry and independent
controls remain required. No production geometry changed.

### Batch · G3 R8 plots 160, 162 and 167 approved-layout check · 30 December 2026

Compared the visible sales-sheet garden candidates with the archived approved
R8/R9 layout P4 (2021). The approved sheet's transform has 0.27 m fit RMSE and
0.50 m independent-check RMSE; the separate sales sheet used for these lawns
has 5.92 m fit RMSE and 5.14 m independent-check RMSE. The three existing
polygons land across separate approved lot cells and building/garage footprints.
Withheld 160, 162 and 167 as `registration`; retained source traces for review
and changed no boundary coordinates. Added a before/after source overlay,
regression and source review. `npm run data`, targeted garden tests, build and
`npm run data:check` pass. The full local `npm test` run is 57/61; the other
four suites fail when Node attempts to spawn Python (`spawnSync python3 EPERM`)
in this workspace. GitHub Actions run [396](https://github.com/cenzwong/wixams-3d/actions/runs/52826404962)
passed the full suite, build, reproducible-data check and Pages deployment.
The approved layout does not provide landscape detail for replacement fence
traces. Numbered parking is unchanged.


### G3 · Indicative garden edge rendering · 30 December 2026

The 3D layer was turning every exposed edge of an indicative sales-plan lawn
into a 1.72 m solid timber fence with posts. The source traces do not establish
fence material, height, posts or a walk barrier. Replaced the inferred solid
objects with short dashed ground marks; the SVG fallback uses the same plot-edge
language. Walkers may cross these indicative lines. Verified building and water
obstacles remain active. No source coordinates or generated property data changed.

ChatGPT Search found the approved R8/R9 site layout drawing
WIXRP-MCB-ZB-ZZ-DR-A-0233 P4 (19 July 2021), which is already reviewed above;
it does not provide a matched final fence/title schedule for the withheld lawns.
Search results also surfaced later condition-discharge activity, but no approved
plot-level boundary document. Keep garden geometry withheld where registration
or source identity fails; do not trace new boundaries from those search snippets.

Focused garden, walk, SVG navigation and reviewed-landscape regressions pass.
`npm run data:check`, `npm run build` and `git diff --check` pass. Full local
`npm test` reports 52/61 because nine test files cannot launch subprocesses in
this cloud sandbox. GitHub Actions run [408](https://github.com/cenzwong/wixams-3d/actions/runs/52828187945) passed the full test suite, data check and build, then deployed Pages. The live R8/R9 SVG fallback was refreshed and the plot-edge toggle showed dashed ground marks; Cloud Chrome still has no WebGL context, so this does not verify the 3D renderer.


### B1/M1 · Abbey plot identity and type linkage · 30 December 2026

The Abbey Royal Gardens SVG uses source IDs such as `plot29`; `V3-ABBEY-122`
is only the stable model outline key. The generated user-facing plot number now
comes from the encoded source polygon ID. Of 151 outlines, 141 encode one plot
and 10 encode a shared outline for three plot labels. Shared outlines remain
unresolved as individual homes; they are not duplicated into invented geometry.

Matched 11 exact plot labels to Abbey house-type pages: 21, 29, 60, 76, 108,
119, 129, 134, 138, 165 and 209. Eleven type-page links are available in plot
details. Bedrooms are populated for the seven unambiguous groups: 2 bedrooms
for Wilton A (21, 76, 119), Usher A (29), Myrtle (60, 134), Bower A (129); 5
for Stewart A (165); 3 for Dendy (209). Oxford (108, 138) stays unclassified
because its page presentation conflicts between a four-bedroom heading and a
three-bedroom-plus-study description. Marketing pages do not establish plot
tenure, internal unit area, completed sale prices, or legal garden limits.

`tests/abbey-vector-gardens.test.mjs`, home media and location tests pass;
`npm run data`, `npm run data:check`, and `npm run build` pass locally. The full
local suite has 58/61 passing; three Python-spawning files fail with sandbox
`spawnSync python3 EPERM`. GitHub Actions run [411](https://github.com/cenzwong/wixams-3d/actions/runs/52833077581) passed reproducible data, build and all tests and deployed Pages. Navigation browser run [21](https://github.com/cenzwong/wixams-3d/actions/runs/52833077602) passed. Live Cloud Chrome SVG review at the requested source-plans route showed Royal Gardens, source plot IDs, and a 2-bedroom filter with 7 results and 142 records separately reported without bedroom data. Indicative plot edges are off by default. See `docs/qa/abbey-plot-type-linkage.md` for source pages, identity rules and gaps.


### B1 · Show mapped bedrooms in the SVG plot card · 30 December 2026

The budget filter already used Abbey's source-backed bedroom values, but the
compact 2D plot card showed only plot/type and price. Added a concise bedroom
line when the selected plot has a verified count; unknown bedroom counts remain
omitted. Added a regression for Plot 29 / The Usher A. The 2D route remains
source-plans and the edge overlay stays off by default.

`tests/svg-navigation.test.mjs` and `tests/abbey-vector-gardens.test.mjs` pass;
`npm run build` and `git diff --check` pass. GitHub Actions run [413](https://github.com/cenzwong/wixams-3d/actions/runs/52834298474) passed data-check, build, all tests and Pages deployment; navigation browser run [22](https://github.com/cenzwong/wixams-3d/actions/runs/52834298384) passed.


### B1/M1 · Abbey direct type-page expansion · 30 December 2026

Expanded first-party Abbey New Homes plot-to-type matches from 11 to 26. The
source-linked plot labels now cover The Pembroke (15), Stewart (18, 33, 66,
122, 170, 206), Bower (19), Wilton A (21, 76, 119), Usher A (28, 29, 116,
121), Oxford (30, 108, 138), Myrtle (60, 134), Bromstone (110, 160), Bower A
(129), Maple (136), Stewart A (165), and Dendy (209). Twenty-two matches have
clear bedroom counts. Oxford and Pembroke remain unknown because the publisher
pages conflict between heading and bedrooms-plus-study descriptions. The
2-bedroom filter now has 11 Abbey matches.

Matched plot units replace prior roof-area-based apartment guesses, reducing
the digitised-unit estimate from 196 to 172. This is a more conservative model
count, not a verified Royal Gardens schedule; shared outlines remain grouped,
and seven unmatched apartment blocks retain uncertain unit counts. Publisher
type pages provide image links, not permission to copy images, and do not
establish roof/garden geometry, external areas, tenure, completed prices or
current sales status. Thus exact £/ft² and affordable classifications remain
evidence-blocked. See [the plot/type linkage review](qa/abbey-plot-type-linkage.md).

`npm run data:check` and `npm run build` pass locally. The 58 runnable tests
pass; three test files cannot spawn Python in this sandbox (`spawnSync python3
EPERM`). Pages run [415](https://github.com/cenzwong/wixams-3d/actions/runs/52837396872)
passed all GitHub tests, data-check and deployment. The follow-up filter-count
regression verifies 11 matching two-bedroom plots and 129 bedroom-unknown
records; run [416](https://github.com/cenzwong/wixams-3d/actions/runs/52837887661)
passed tests, data-check and deployment. Live SVG browser review after run 415
confirmed the updated picker and Plot 29 card with sourced bedroom count and
publisher page link.


### S1/B1 · Abbey plot-specific asking price observations · 30 December 2026

The current Abbey New Homes type pages list exact plot prices and availability
for selected mapped plots. Added dated publisher observations: Plot 29 (The
Usher A, 2 bedrooms plus study) £365,000 asking; Plots 18 and 33 (The Stewart,
5 bedrooms) £605,000 and £600,000 asking; Plot 209 (The Dendy, 3 bedrooms)
£400,000 asking; and Plots 61–62 (The Maple, 1 bedroom) £240,000 each. The
publisher pages label plots 28, 66, 116, 122, 136, 170 and 206 sold. Asking
prices are stored as `listed_plot_price` with source URL and observation date,
separate from completed sales. These values do not establish affordability.

The direct match count is now 28, with 24 unambiguous bedroom values. The
two-bedroom filter remains 11 results and records 127 plots with no bedroom
count. The two-bedroom apartment type The Myrtle has no current plot-specific
price on its publisher page, so the two-bedroom-flat range requested by the
user remains unknown. Plot 29 is a two-bedroom-plus-study house and the Maple
plots are one-bedroom homes; neither is used as a substitute. Plot-matched
internal areas and tenure are still missing, leaving £/ft² and affordable
classification evidence-blocked.

`npm run data:check`, `npm run build`, and four focused Abbey/navigation tests
pass locally. The source links, bedroom counts, asking/status values, and
category limits are in [Abbey plot/type linkage](qa/abbey-plot-type-linkage.md).
Full GitHub Actions validation and deployed browser review are pending.


### Batch · G2 Phase 2 drawing evidence · 30 December 2026

Reviewed Abbey New Homes’ S24-105-01E draft site layout for Land at Cromwell Place, Wixams 3.4, Phase 2. The 1:500 @ A1 drawing is dated April 2024, Revision E, and includes a 175-home schedule with private and affordable apartments/houses, numbered plots, type labels, garages and parking. It is a strong candidate source for the existing Royal Gardens / Parcel 3.4 records. The boundary layer is inherited from an earlier planning drawing; plot lines do not establish private garden ownership. No model geometry or legacy IDs were changed because the PDF has not yet been registered and independently checked against the existing plan. See [the evidence review](qa/cromwell-phase2-layout-evidence.md). Next: co-register to the approved Parcel 3.4 layout using independent controls, report held-out error, then compare labels and plot identities. Keep BLDG-19/34 and garden boundaries unresolved until that match is demonstrated.


### G2 follow-up · Phase 2 registration and revision risk · 30 December 2026

The 2024 PDF was rendered and linework-correlated to the stored approved Parcel 3.4 raster. Seven regional windows stayed within 0–1 raster pixels of one shared overlay transform (about 0.29 m per raster pixel); these are internal consistency checks, not independent survey controls. A screening comparison flags a likely plot-number revision: PDF Plot 29 text falls nearer the older model Plot 27 footprint than its old Plot 29 footprint. Plot labels are not roof centroids, so this is not a confirmed renumbering. Do not copy 2024 schedule labels onto the production records until a plot-boundary crosswalk is established. See the [updated evidence review](qa/cromwell-phase2-layout-evidence.md).


### Batch · M1 publisher media gap review · 30 December 2026

The generated resource catalogue covers 99 of 102 named developer/type groups. It now explains all three unlinked groups: Barratt’s two Willow Grove Oxford records have no accessible exact publisher type page in current Search results; DWH’s “Wixams Falkirk” is a two-bedroom apartment group whose old plot route resolves to the current Willow Grove overview (3–5 bedroom homes), so it has no suitable two-bedroom apartment resource; Taylor Wimpey’s three Cromwell ancillary records are garages and do not need home imagery. No unrelated home image was substituted. See [the updated coverage report](qa/home-media-coverage.md). Keep the first two groups unlinked until an exact first-party resource appears; exclude the garages from residential media acceptance.

Verification: the focused home-media test passes; `npm run data:check` and `npm run build` pass. Local full `npm test` reports 58 passing and 3 child-process failures because the sandbox blocks Node’s `execFileSync`/`spawnSync` calls to Python in `alignment-overlays.test.mjs`, `conflict-register.test.mjs` and `frontage-inspector.test.mjs`. CI should provide the full-suite verification after publication.


### Budget coverage clarification · 30 December 2026

- [x] Make the missing Village 1 / Lakeview budget coverage visible. The budget panel now explains that 1,407 OSM building features have no historical developer plot labels, home types or plot prices. It does not treat the OSM features as dwellings or insert estimates. `tests/budget-evidence.test.mjs` verifies the note and its disappearance when Lakeview plot records become available.
- [ ] Obtain georeferenced historical Lakeview developer plans before enabling home-type or price filters there. Keep £/ft² blocked where plot-specific unit areas are absent.
- [x] Focused budget and price-evidence tests, `npm run build`, `npm run data:check`, and `git diff --check` pass. The live browser session showed the SVG fallback with no WebGL context; the visible location navigation and budget panel were reviewed, but this is not WebGL validation.


### Plot 476 Norbury source recheck · 30 December 2026

- [x] Rechecked Barratt's current first-party Norbury type page and Willow Grove development page with ChatGPT Search. The general page provides an illustrative standard room plan but no external dimensions or assignment of that variant to Plot 476. Keep the 4.06 × 9.00 m model unchanged and labelled illustrative; see [area review](qa/area-and-block-review.md#plot-476--current-first-party-norbury-reference).
- [ ] Obtain a plot-linked dimensioned Norbury drawing or schedule before changing the footprint or modelling wall thickness. Plot 476's direct listing and the generic marketing plan do not resolve that evidence gap.


### M1 DWH apartment identity follow-up · 30 December 2026

- [x] Rechecked current first-party DWH Willow Grove results against the third-party “Wixams Falkirk” apartment pages. The public evidence conflicts, and the official Plot 32 two-bedroom listing is Easthorpe, not Falkirk. Kept the Falkirk image/type mapping withheld; see [media review](qa/home-media-review-notes.md#m1-follow-up--dwh-apartment-identity-check).
- [ ] Obtain the Willow Grove plot schedule or matched first-party brochure for plots 23–28 before assigning a Falkirk image or floor plan.



## Status update · 30 December 2026 · listing and UI verification

This update supersedes the older S1/B1 progress rows below.

| Ticket | Verified in this batch | Still open |
|---|---|---|
| #3 G1–G3 | Existing safeguards continue to hide unverified garden edges and keep roof, garden and numbered parking evidence separate. This batch changed no geometry. | Source-backed private boundaries, remaining labelled bay associations, and street-level fence/wall review still need the corresponding approved schedules or device evidence. |
| #4 A1–A2 | Existing residual reports and road/topology regressions remain the production baseline; no weak registration or speculative road change was adopted. | Independent seam controls, approved kerb clearances, and approved missing plan revisions remain unavailable. |
| #5 N1–N2 | Live SVG at 1180 × 740 retains the village/developer hierarchy and the budget panel; keyboard budget filters navigate to a matching plot and update the URL. | This browser has no WebGL context. Physical touch, screen-reader use, and hardware walk timing remain separate checks. |
| #6 M1 | Abbey's exact source plot/type matches and Tilia publisher resources remain linked from plot details. Publisher assets are not copied into the site without verified reuse rights and exact elevation matching. | Rights, exact elevation/handedness coverage, Oxford/Pembroke bedroom conflicts, and Wixams Falkirk identity need publisher evidence. |
| #7 S1 | Dated Tilia plot-specific asking prices and selected Abbey asking/status observations are now distinct from guides and completed sales. Five Tilia listings give two 3-bedroom asking examples and three 4-bedroom examples. | The production comparable-sales table still has no qualifying full-market transactions matched to plot identity, bedroom group and tenure. Asking and Sold STC pages do not satisfy the five-sale threshold. |
| #8 B1 | Five Tilia advertised floor areas are stored as opt-in reference estimates. Their arithmetic rates range from £332.6 to £391.7 per ft². Live SVG filter: 55 Tilia records, five priced, 50 without price/area evidence; the reference-area £340 cap returns Plot 68 as a possible match and keeps unknown-area records separate. | The publisher does not state area methodology or garage inclusion. No record is promoted to verified internal area; exact £/ft² and source-backed tenure remain blocked. |

The full listing table and source links are in [the Tilia review](qa/tilia-listing-price-review.md). The SVG card exposes the plot-specific asking source and the reference-area basis/link; the WebGL detail panel uses the same reference-area-estimate wording.


## 31 December 2026 · DWH listing evidence refresh

The live first-party DWH Willow Grove page now directly verifies four mapped three-bedroom plot listings (£426,000–£457,995) and two mapped five-bedroom listing examples (£789,995–£835,000). Source pages, exact IDs and the date are recorded in [the QA review](qa/willow-grove-price-range-review.md). The mapped Plot 165 row has `unitCount: 2`, so its asking price remains unknown to per-home budget matching pending unit reconciliation. The two-bedroom apartment range remains the dated 25 December last-listed range for six reserved flats. None of these asking prices fills the missing completed-sales sample or numeric internal areas: S1 and B1 remain open, and £/ft² stays unknown.

The Plot 60 refresh is scoped to DWH R6–R7 route `h751860` and model ID `V2-DWH-R6R7-25`. Same-number Phase 2 route `h883360` remains separate and unpriced. A regression test guards the phase/URL crosswalk. For M1, the DWH Plot 233 page's hero alt says `Ingleby_4bed` while its listing text says three bedrooms; no image is assigned from that mismatch. Garden geometry, alignment, road evidence and device acceptance are unchanged by this price/media batch.


## R8/R9 source retrieval update · 31 December 2026

The council committee pack now confirms that the separate R8/R9 reserved-matters case `CB/20/04695/RM` for 56 plots was approved on 22 April 2021. It also contains drawing WIXRP-MCB-ZB-ZZ-DR-A-0233, revision P4 dated 19 July 2021, but the document calls itself a sketch and states that no planning-authority consultation took place. The candidate cannot yet establish the approved revision. The earlier condition-discharge lead CB/26/02260/DOC is against CB/20/04133/RM and is a different case. See [R8/R9 retrieval review](qa/r8-r9-source-retrieval-review.md). The application history is now verified; approved drawing identity, independent alignment and plot crosswalk remain open. No geometry changed.


## Evidence follow-up · 31 December 2026

- **G1–G3, R8/R9:** the 2 November 2021 CBC report's condition 11 P4 site-layout list belongs to the separate CB/20/04133/RM report section. It does not establish the approved drawing schedule for CB/20/04695/RM, which separately approved 56 R8/R9 homes. Exact-case searches found no official decision notice or approved-plan schedule. Keep boundaries, parking, roads and footprints unchanged; see [retrieval review](qa/r8-r9-source-retrieval-review.md).
- **M1:** DWH Plot 233's exact page confirms three-bedroom Ingleby, while the generic Ingleby page describes a four-bedroom design and the Plot 233 hero alt says Ingleby_4bed. The asset's variant remains unresolved and unassigned; see [media notes](qa/home-media-review-notes.md).
- **B1:** the exact DWH Plot 165 page defines the area basis but gives no numeric total internal area. Its mapped record has two units. Keep per-home budget and £/ft² unknown; see [price review](qa/willow-grove-price-range-review.md).


## S1 ExtraCare tenure lead · 31 December 2026

The current ExtraCare Wixams page shows two-bedroom full/shared-ownership and market-rent examples, including a £185,000 50% share and rent from £2,701 per month. It does not identify tenure for apartments 141, 214 or 247 or connect the examples to their completed transfers. Keep the three HMLR rows as candidates, not full-market comparables; the eligible sample remains zero. See [comparable-sales review](qa/comparable-sales.md).


## N1/B1 mobile panel review · 31 December 2026

The deployed SVG fallback was reviewed at 390 × 670 CSS pixels with Plot 129 selected. Opening Budget & results now hides the selected-plot card, shows an explanatory note in the budget panel, and closing the panel restores the card. Navigation browser run [#32](https://github.com/cenzwong/wixams-3d/actions/runs/53056570584) passed the mobile interaction regression; Pages [#565](https://github.com/cenzwong/wixams-3d/actions/runs/53056570672) passed data-check, tests, build and deployment. The [browser review](qa/navigation-browser-review.md) records the live visual check.

| Ticket | Updated status | Still open |
|---|---|---|
| #5 N1–N2 | Selected plot and budget controls no longer overlap in the reviewed phone-width SVG view; the restore cue and card return were observed. | Physical touch, screen-reader, GPU WebGL and moving-camera checks remain. |
| #8 B1 | The phone-width budget panel exposes price and £/ft² bounds plus verified/reference area choice. The DWH R6–R7 view explicitly reports no verified internal areas. | Plot-specific numeric internal area, measurement basis, tenure and reliable per-home joins remain missing; no £/ft² values were inferred. |

No geometry, property evidence, or area values changed in this batch.


## Village 2 source-scope follow-up · 31 December 2026

An official CBC committee report for CB/20/04133/RM lists recommended site-layout, external-boundary/surface, parking, garden-area and adaptable-highways drawing numbers. Its background separately identifies 56 R8/R9 homes as already approved under CB/20/04695/RM. This makes the schedule a retrieval lead for the wider case, not proof that those sheets cover or approve R8/R9. The actual sheet PDFs and signed decision notice were not retrieved. The known PlanTech key 646424 timed out in Cloud Chrome; the Council register gateway returned 403.

| Ticket | Evidence added | Decision |
|---|---|---|
| #3 G1–G3 | CBC committee report condition 11 names candidate Garden Areas Plan -0247-D5-P3, external boundaries/surfaces -0237–0239-D5-P4, and layout sheets -0230–0233-D5-P4 under CB/20/04133/RM. | No garden/parking geometry changed. Obtain final notice and sheets; keep scope separate from CB/20/04695/RM. |
| #4 A1–A2 | The same recommended schedule names Adaptable Highways Plan -0248-D5-P3 and site-layout sheets. | No road alignment changed; the report and drawing IDs do not supply the plan geometry or independent controls. |

Details and access responses: [R8/R9 source retrieval review](qa/r8-r9-source-retrieval-review.md). This pass found no evidence sufficient to alter the model.


## Continuation checkpoint · 1 January 2027 · mobile budget keyboard flow

On the deployed SVG fallback at 390 × 670 CSS pixels, Plot 129's card tucked away when Budget & results opened and returned when the panel closed. Navigation browser [run #33](https://github.com/cenzwong/wixams-3d/actions/runs/53059340973) passed at 390 × 844 and 1440 × 844. The mobile regression now opens the panel by keyboard from “Show matching plots”; it verifies focus moves from the hidden plot card to the budget summary and that the restore cue has `role=status` plus `aria-live=polite`. Pages [run #568](https://github.com/cenzwong/wixams-3d/actions/runs/53059340952) passed data-check, build, tests and deployment.

Issue #5 N1/N2 remains open for actual screen-reader use, physical touch, GPU WebGL and moving-camera acceptance. The UI regression is responsive/browser evidence only.

## R8/R9 candidate source recheck · 1 January 2027

The CBC committee-pack attachment for site-layout drawing 0233 P4 is publicly retrievable. It labels its accommodation schedule as a sketch, disclaims accuracy and states that the planning authority was not consulted. The title block's P4 date is 19 July 2021, after the 22 April 2021 CB/20/04695/RM decision. This confirms the PDF is a useful retrieval lead but does not prove it is part of the approved schedule for the 56 R8/R9 plots. Issues #3 and #4 remain open for the signed decision notice/approved-plan list and exact parcel crosswalk; no garden, parking, road or footprint geometry changed. Evidence: [R8/R9 retrieval review](qa/r8-r9-source-retrieval-review.md#official-candidate-sheet-status-recheck--1-january-2027).


## Continuation checkpoint · 1 January 2027 · home-media source leads

A fresh ChatGPT Search pass found third-party plot-level leads for Barratt Plot 605 · Oxford (five-bedroom, marked Sold STC) and DWH Willow Grove plots 23, 24, 25 and 28 · Wixams Falkirk (two-bedroom flats). The Barratt plot link redirects to the generic development page, whose current image labels do not identify Oxford. Exact DWH publisher plot pages and image reuse rights remain unresolved. No images or variants were added; #6 M1 stays open. The Plot 605 third-party price conflicts with Barratt's current broad development range and is not an achieved sale, so it does not enter price filters or the S1 sample. See [media review](qa/home-media-review-notes.md#oxford-and-wixams-falkirk-media-cross-check--1-january-2027) and [price review](qa/willow-grove-price-range-review.md#plot-605-oxford-third-party-listing--1-january-2027).


## Exact home-name disambiguation · 1 January 2027

A fresh search found Redrow's “The Oxford” and “The Oxford Lifestyle” PDFs hosted under Barratt's shared asset domain, plus DWH pages for the Scottish town of Falkirk. Neither source matches the Barratt Willow Grove Plot 605 or the Wixams Falkirk flats. The result is a name-collision warning, not media coverage. Do not substitute those images or plans; issue #6 stays open for an exact publisher crosswalk and reuse rights. See [media review](qa/home-media-review-notes.md#house-type-name-collision-check--1-january-2027).


## B1 keyboard pagination follow-up · 1 January 2027

The budget result list now keeps keyboard focus in the list when “Show more” replaces itself. It moves focus to the next “Show more” control, or to the first new result after the final page. Navigation browser [run #34](https://github.com/cenzwong/wixams-3d/actions/runs/53061837886) passed at 390 × 844 and 1440 × 844; Pages [run #574](https://github.com/cenzwong/wixams-3d/actions/runs/53061837868) passed. Issue #8 remains open for missing plot-specific internal areas, measurement basis and tenure; no £/ft² values were inferred.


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

The official public EPC Register now confirms apartment 214 as a top-floor flat with 71 m² total floor area and apartment 247 as a mid-floor flat with 91 m². Certificate pages show exact unit address and postcode, but no bedrooms, tenure or measurement basis. They are ExtraCare retirement-village units, not the Tilia Greenway View GV-APT-HOLLINGFORD block (plots 130–138). Keep both as S1 candidates only; do not write either area into mapped plot data or B1 £/ft². The official EPC API requires a bearer token, and government guidance warns that UPRN matches for flats can be missing or wrong. Details: [comparable-sales review](qa/comparable-sales.md) and [area review](qa/area-and-block-review.md). No eligible sample or mapped-area coverage changed.


## Reusable evidence-join rule · 1 January 2027

Updated the [map-review skill](../.agents/skills/wixams-map-review/SKILL.md) with a reproducible transaction / UPRN / EPC / mapped-plot check. It keeps HMLR lookup keys, EPC total floor area, bedroom count, tenure, plot identity and measurement basis as separate facts and preserves the cautions identified in the S1/B1 review. No sales or area data changed.


## Council register access recheck · 1 January 2027

ChatGPT Search again surfaced the official 04133 committee report, not an approved-sheet schedule for the separate CB/20/04695/RM decision. The report confirms 56 R8/R9 plots were approved on 22 April 2021 and says the 2015 Village 2 Design Code was later amended. The current CBC Wixams page describes further Village 2/Village 4 design-code work as under discussion. Opening the Council application-search page in Cloud Chrome returned a CloudFront 403; that is a browser access result only. No approved 04695 sheets or parcel crosswalk were found. Leave geometry unchanged. See [R8/R9 retrieval review](qa/r8-r9-source-retrieval-review.md).

## M1 · official DWH feed recheck · 1 January 2027

The official [DWH Willow Grove page](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/) currently lists plots 233, 231, 225, 188, 180, 162, 169, 224, 223, 60 and 165 as three- to five-bedroom houses. It omits the third-party Wixams Falkirk flat candidates 23–28. This narrows the current sales feed only and does not establish historical absence or an exact house type. Keep those media unmatched; M1 remains open. Evidence: [home-media review](qa/home-media-review-notes.md).


## G1 · garden ring validity guard · 1 January 2027

`reviewedSiteDetails` now withholds degenerate and self-intersecting garden rings from the scene; matching fence edges are withheld with them. A focused test covers a valid square, a bow-tie ring and a zero-area ring. A source-data audit found 363 renderable indicative polygons and zero invalid rings, so this guard changes no current map geometry. Garden-to-garden and garden-to-road/building overlap checks remain open, as do the source-revision and row-overlay acceptance checks.

## G1 · garden overlap regression checks · 1 January 2027

Added regression checks for interior overlaps between renderable gardens, town-context building footprints and road centerlines. The predicate permits shared garden edges and rejects only interior crossings or containment. A source-data audit found zero conflicts across the 363 renderable candidates, so this batch changes no current boundary geometry. Road-edge buffers and source-approved boundary verification remain separate open checks.

## DWH Plot 32 property-form evidence · 1 January 2027

Commit [e78df7d](https://github.com/cenzwong/wixams-3d/commit/e78df7d27905f6dbe2ab5d21f3ccbda0e3cebb39) corrects DWH Willow Grove Plot 32 from House to Maisonette. The exact first-party [Plot 32 page](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-32-h751832/) appears in ChatGPT Search as a two-bedroom Easthorpe maisonette, but the index reports a crawl from about two months earlier and opening the exact URL redirects to the development overview. Treat this as type evidence only. The existing 2026-12-25 reserved status and £285,000 asking snapshot are preserved, with their original source record kept separately; no internal area, image, rights claim or geometry was added.

Pages run [53088562506](https://github.com/cenzwong/wixams-3d/actions/runs/53088562506) and browser run [53088562559](https://github.com/cenzwong/wixams-3d/actions/runs/53088562559) passed. Issues [#6](https://github.com/cenzwong/wixams-3d/issues/6) and [#8](https://github.com/cenzwong/wixams-3d/issues/8) remain open for exact media variants and reuse rights, plot-specific measured area and tenure, comparable-sale coverage, and complete combined-filter/device acceptance. No garden, parking or road geometry changed.

## S1 search recheck · listing leads remain ineligible · 1 January 2027

ChatGPT Search surfaced asking listings for two-bedroom flats, three-bedroom houses and five-bedroom houses, including [Bluewater Quay](https://www.rightmove.co.uk/properties/88012626), [Meadow Road](https://www.rightmove.co.uk/properties/174376853), [Brooklands Avenue](https://www.rightmove.co.uk/properties/174176555), [Woodpecker Gardens](https://www.cooper-wallace.co.uk/properties-for-sale/property/11271594-woodpecker-gardens-wixams-bedford-woodpecker-gardens-wixams-bedford) and [Bluebell Road](https://www.zoopla.co.uk/new-homes/details/72964202/). The pages report SOLD STC or sale agreed and show advertised amounts, not completed sale prices. The exact HMLR transaction-to-listing and mapped-dwelling matches, plus tenure/type checks, are still missing. The leads therefore add zero eligible transactions and the five-sale threshold remains unmet. No estimate or production input changed. See [comparable-sales evidence](qa/comparable-sales.md).

## B1 · Plot 129 reference-area deployment and live review · 1 January 2027

Commits [4f265a6](https://github.com/cenzwong/wixams-3d/commit/4f265a6739928cddc55f3022ad8275602ff88454) and [78dca88](https://github.com/cenzwong/wixams-3d/commit/78dca8865a2041e2de09234fe5c7194db9158814) add the exact Plot 129 / The Bower A 807 ft² listing figure as opt-in `areaReference`, preserve its listing caveat, and shorten the selected-card note. They leave `internalArea` unset and price unavailable. Pages [run 617](https://github.com/cenzwong/wixams-3d/actions/runs/53141463678) passed data-check, the full test suite, build and deploy; navigation/browser [run 40](https://github.com/cenzwong/wixams-3d/actions/runs/53141463680) passed. A live selected-plot SVG view confirms the reference and source link render while plot price and £/ft² remain unknown. B1 stays open for a verified unit area and stated basis, matched price snapshot, tenure, and full combined-filter/accessibility/device acceptance. No site geometry changed.

## G1/G3/A1/A2 · council drawing-scope clarification · 1 January 2027

A ChatGPT Search recheck found the [2 November 2021 Central Bedfordshire officer report](https://cms-centralbedfordshire-uk.azeusconvene.com/data/9bfdfb98-2f5d-4a26-b594-e0f1d628e014/parts/6.2%20Officer%20Committee%20Report%20DMC%2002.11.2021.pdf). For application CB/20/04133/RM, its condition 11 lists site-layout sheets 0230–0233 D5-P4, external-boundary/surface sheets 0237–0239 D5-P4, parking plans 0244–0246 D5-P4, garden areas plan 0247 D5-P3, and adaptable-highways plan 0248 D5-P3. The same report records CB/20/04695/RM as a separate 56-plot R8/R9 approval dated 22 April 2021; the report's 04133 proposal is for 500 dwellings. This is an approved drawing list for 04133, not a verified plan schedule or parcel crosswalk for 04695. The direct 04695 planning-record page still times out in Cloud Chrome. No geometry changed. Keep R8/R9 and the 04133-to-model joins on hold until the applicable sheets and exact site scope are verified; use the listed IDs as retrieval leads.

## R8/R9 source access follow-up · 1 January 2027

The [Bedford Borough application summary](https://publicaccess.bedford.gov.uk/online-applications/applicationDetails.do?activeTab=summary&keyVal=QJ9LC8CU03600) confirms related application 20/02603/MAR was granted on 5 November 2021 and exposes a Documents link to Bedford Borough's EDRMS. Opening that linked document index in Cloud Chrome returned the site's explicit Barracuda block (`HEADER_COUNT_EXCEEDED`). No further request was made to that host. This is a browser access limitation, not evidence that the documents are absent. The application is the cross-boundary 500-home case, not the separate CBC 56-plot approval 04695; its document schedule cannot close the R8/R9 scope gate. Continue from the council report's published sheet IDs and keep geometry unchanged until source sheets and a verified parcel crosswalk are available.

## M1 · Plot 24 variant lead · 1 January 2027

A now-off-market [OnTheMarket listing](https://www.onthemarket.com/details/19743291/) names Plot 24 / The Stirling as a two-bedroom apartment at Willow Grove. The tenure is unspecified and the publisher link goes to the development overview. This is a third-party lead only; no image, floor plan, price, type mapping or area was added. DWH's current feed does not identify plots 23–28. M1 remains open for the matching first-party schedule, exact local elevation/plan and confirmed image rights.


## Evidence update · 1 January 2027

ChatGPT Search found Barratt Homes’ current Willow Grove page listing an R8/R9 site plan, but the publisher says development layouts are illustrative, for general guidance and subject to change, including planning changes. Use it for plot-label/context cross-checks only; it does not establish approved boundaries, parking, road alignment or survey controls. Exact 04695 searches surfaced no separate approved-sheet schedule, which is a retrieval limitation rather than evidence that the record is absent. The 0233 council-hosted drawing remains a post-decision sketch/P3 schedule with a P4 title block and is not promoted to approved geometry. R8/R9 geometry stays unchanged. See [source retrieval review](qa/r8-r9-source-retrieval-review.md).

A live Cloud Chrome keyboard check confirmed the deployed SVG developer picker changed from Taylor Wimpey · Cromwell Place to Tilia Homes · Greenway View · Tilia, updated the hash, and restored Taylor/Tilia with Back/Forward. The renderer was the 2D SVG fallback. This supports the picker/history path only; physical touch, screen reader, hardware WebGL and moving-camera checks remain open. See [navigation review](qa/navigation-browser-review.md).


## Candidate 0233 type/area schedule · 1 January 2027

A focused ChatGPT Search pass exposed R8/R9 schedules in Council-hosted drawing 0233, including type names, bedrooms, tenure groups and type-level square-foot values. The drawing’s title block is P4 dated 19 July 2021, while its internal R8/R9 schedules are labelled P3 and dated before the 22 April 2021 decision; the 04133 report separately records 56 R8/R9 dwellings in CBC already approved under CB/20/04695/RM. This does not establish the 0233 P4 sheet or its broader cross-boundary schedules as the approved 04695 plan set or current-model plot crosswalk. Some types explicitly include garages and the source disclaims accuracy and Council consultation. Keep all type, area and geometry inputs unchanged. See [retrieval review](qa/r8-r9-source-retrieval-review.md), [media notes](qa/home-media-review-notes.md), and [area review](qa/area-and-block-review.md).


## Live 3D-route fallback check · 1 January 2027

Opened the deployed Tilia route with `dim=3d`: [exact route](https://cenzwong.github.io/wixams-3d/#cv=source-plans&dim=3d&place=parcel-tilia-greenway-view&proposed=1&fences=0). The accessibility tree identified the stage as “Wixams 2D Vector Map fallback” and the heading as “Wixams 2D”; no 3D walk controls appeared. This Cloud Chrome check confirms that the URL request alone does not establish a WebGL renderer or walking session. It is specific to this browser and does not establish physical-device or hardware GPU behavior. Keep N2 open for a real WebGL walk and moving-camera check.
