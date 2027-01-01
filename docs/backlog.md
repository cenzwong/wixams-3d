Warning: truncated output (original token count: 33661)
Total output lines: 1160

## B1 · DWH Moreton unit and area reference · 1 January 2027

The exact first-party [Willow Grove Plot 165 page](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-165-h8833165/) describes one detached five-bedroom Moreton. Corrected its mapped residential `unitCount` from 2 to 1, so the exact £835,000 asking price can participate in full-home budget filtering. DWH's area definition is present, but the Willow Grove page does not publish a numeric total. A same-named five-bedroom DWH Moreton at Corinthian Place was advertised at 2,361 ft²; the [DWH Plot 1 URL](https://www.dwh.co.uk/new-homes/dev002686-corinthian-place/plot-1-h75441/) now redirects and the [OnTheMarket copy](https://www.onthemarket.com/details/19225384/) is marked off market. Added 2,361 ft² as an opt-in type reference only. It is never a verified Plot 165 area; a rate result is an estimate/possible match. `tests/price-evidence.test.mjs` covers the corrected unit count, default unknown rate and opt-in estimate. Pages run [576](https://github.com/cenzwong/wixams-3d/actions/runs/53065777271) passed build, tests, reproducible data check and deploy; the deployed URL passed Plot 165 card/filter checks at 390 × 844 SVG and 1440 × 844 SwiftShader WebGL. Exact area, tenure and comparable-sale evidence remain open under [issue #8](https://github.com/cenzwong/wixams-3d/issues/8). No geometry changed.

## B1 current two-bedroom-flat availability recheck · 1 January 2027

The current DWH [Willow Grove overview](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/) shows three-, four- and five-bedroom available homes, not a two-bedroom flat. The indexed Plot 31 Belstead page is stale and its current lookup resolves to the overview. Conflicting cached third-party listing copies do not establish current availability or a reliable asking price. Do not refresh a flat record from those copies. Keep the last-listed plots 23–28 range separate and keep the available plot-matched flat item open. Details and source links: [Willow Grove review](qa/willow-grove-price-range-review.md#plot-31-belstead-availability-recheck--1-january-2027).

## R8/R9 condition-record cross-check · 31 December 2026

ChatGPT Search re-opened the separate PlanIndex details for CB/26/02261/DOC (reported granted for R8 under CB/22/02553/RM) and CB/26/02260/DOC (reported awaiting decision for R6/R8/R9 under CB/20/04133/RM). Their current council-link targets are Systemkeys 646424 and 646423 respectively, reconciling the known case mapping; the earlier 02261→646423 result remains a conflicting observation. PlanIndex says its council register check was 30 December and requires membership to open documents. Both exact council links remain inaccessible to Search, so neither the decision attachments nor approved drawing schedules were read. No plot crosswalk or geometry evidence is added; keep gardens, parking, roads and buildings unchanged pending a readable official file. See [council record review](qa/r8-council-record-review.md) and [issue #3](https://github.com/cenzwong/wixams-3d/issues/3).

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

The first-party [The Bower page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-bower/) lists mapped Plot 19 / `V3-ABBEY-128` as an available two-bedroom coach house at £315,000. The [The Usher A page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-usher-a/) lists mapped Plot 29 / `V3-ABBEY-122` as an available two-bedroom house at £365,000. Both now carry exact plot-matched dated asking evidence. Neither is a flat or a completed-sale comparable. No whole-unit area or stated measurement basis was found, so £/ft² stays unknown. This adds current budget examples but does not close the available two-bedroom-flat item. Pages run [582](https://github.com/cenzwong/wixams-3d/actions/runs/53071436102) passed data-check, tests, build and deployment; Navigation browser [run 36](https://github.com/cenzwong/wixams-3d/actions/runs/53071436164) passed route and selected-card checks at both viewports. See [area review](qa/area-and-block-review.md#abbey-royal-gardens--current-two-bedroom-asking-listings--1-january-2027) and [issue #8](https://github.com/cenzwong/wixams-3d/issues/8).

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

### [#3](https://github.com/cenzwong/wixams-3d/issues/3) G1–G3…17661 tokens truncated…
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
