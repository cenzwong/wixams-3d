---
name: wixams-map-review
description: Use when changing or testing Wixams 3D, SVG fallback, walking, plot details, prices, filters or shared links.
---

# Review the buyer experience

Use src/data/loader.js as the shared publication boundary. Preserve raw candidates for QA while passing only indicative gardens and exposed edge traces to renderers. In src/scene/gardenLayer.js keep public landscaping independent of edge visibility. Private garden fills and indicative edge traces start hidden in both renderers; one explicit opt-in shows both while public landscaping remains visible. Do not infer fence height, material, posts, or walking collision from an indicative sales-plan edge. Render these as ground-level dashed marks and let walkers cross them. Keep separately evidenced walls and water as collision geometry. Check the same coordinates in src/scene/svgFallback.js. Include Plot 476, a terrace, a corner and a shared block.

Run the development or built site, including a URL ending in #fallback=svg. At 390 and 1440 px test Whole town → Cromwell Place → Greenway View → Tilia, Back and reset. Verify keyboard and touch, label legibility, selection padding, plot cards and zoom. Compare overhead and street views. Report separately what was verified with browser rendering and what was simulated by Node tests.

For desktop keyboard review, start from a clean map and Tab to the plot
shortcut, press Enter, then follow focus through location, plot and layer
controls while inspecting the open detail card. Record the actual browser
window size, renderer, visible source caveats and whether focus is visibly
outlined. Keep this separate from screen-reader and physical-touch checks.
In the SVG fallback, toggling indicative plot edges verifies drawing visibility and state
restoration only. It cannot establish WebGL walk collisions or whether paths
remain traversable; exercise those in a WebGL-enabled browser and keep the
renderer explicit in the review note.
A `dim=3d` URL does not prove that WebGL mounted. Record the actual renderer
from the visible page and browser diagnostics. If context creation fails and
the SVG fallback mounts, report it as an SVG check and do not count it as a
walking or collision test.
When inspecting a shared apartment or townhouse block, verify that selecting
the block does not create private per-unit garden edges without a source
crosswalk. Record the selected plot/block, `fences` URL state, viewport and
actual renderer. If a requested 3D route mounts SVG fallback, report it as an
SVG check and leave WebGL parity open.
For row-review queues, count a plot as linked only when it has exactly one
indicative garden and a numbered bay. Report garden-only and unresolved
counts separately from total bay records, and label current snapshots apart
from before/after deltas. Do not use parking evidence to imply a complete
garden boundary. Classify `Garage` and `GarageBlock` records as ancillary
before evaluating residential gardens or bays, so stale traces cannot create
residential garden tasks. Keep ancillary, shared, blocked and unreviewed
records distinct, and test that the per-plan status sum matches its record
total. For each published row snapshot, parse the Markdown table and assert
every count against generated plot/site-detail data so documentation cannot
drift from its fixture.
For a numbered-bay court, compare every plot's printed spaces with its
generated bay links and any explicit `numberedBayDrivewayOverlays` metadata.
Report the exact plots covered by an exception; a road tag or source-sheet
mark does not imply that all neighboring plots have the metadata. Keep the
bay count separate from any claim about surveyed kerb clearance or exclusive
allocation.

## Protect evidence quality

- Keep development ranges on parcel cards. Retain dated asking prices, guides and verified achieved sales as separate categories. Sold status alone does not establish a sale amount.
- For developer listings, require the exact plot, type, bedroom count, property form, current status and full-home asking amount before updating a mapped home. Keep houses, coach houses, maisonettes and flats distinct; availability is not tenure evidence, and an asking price is not a completed sale. If the page has no numeric whole-unit area and stated measurement basis, leave £/ft² unknown.
- Treat `isAffordable: true` as an explicit affordable classification. A false or missing flag means “not flagged”, not confirmed market tenure. Keep the filter label and note clear about this distinction.
- When bedroom filtering excludes records with no bedroom count, report those records as unclassified so an empty result does not imply that the bedroom group has no homes. Do not infer bedroom counts from a roof or an unlabelled house type.
- When a village has no plot records, explain the gap in the budget panel. Do not convert OSM building features into priceable dwellings or counts of homes without plot-level evidence.
- In src/data/filters.js and src/ui/budget.js compare one full dwelling at a time. Exclude partial shares and block prices. Require a sourced unit-level internal area and measurement basis for exact results. Convert m² to ft² with 10.7639. Missing or zero area remains unknown. A same-builder, same-named type reference from another development may be used only with explicit opt-in, a clearly labelled estimate and source links after developer, type and bedroom count match the exact plot record. It never becomes a verified plot area; do not infer a tolerance range. For publisher-advertised area with an unstated measurement method, garage inclusion or a redirected source page, record the limitation and keep the value reference-only. Compare caps using unrounded values and display enough precision to make the boundary clear.

- Check that £360,000 / 900 ft² passes an inclusive £400 cap. Count unknowns separately, mark a range crossing a limit as possible, and verify that the list and map select the same IDs. Test clear filters and no results.

Run node --test tests/garden-review.test.mjs tests/svg-navigation.test.mjs tests/price-evidence.test.mjs and the full suite. Reference commits 38d0359, 73a82db, a991c1e and 703b1c7 cover the original changes.

Record browser checks in `docs/qa/navigation-browser-review.md` with viewport,
renderer, navigation steps and remaining device checks. Browser automation
selection does not establish physical touch or screen-reader behaviour.
For the direct navigation regression, select a plot after reaching its
developer location, confirm its detail card, use browser Back to restore the
parcel, then reset Whole Town. Record whether selection used a keyboard,
touch, or automation API; Playwright `selectOption` is not a keyboard check.
If SwiftShader mounts WebGL and completes a walk, record it as a software
renderer check. It can validate navigation and control flow, but not device
frame rate. Keep the moving-camera route past 475 and live fence-toggle
collision checks open until they are exercised in a WebGL-enabled browser.
For home resources, show publisher credit, source page and reuse-rights status
with the link in both renderers. Keep image content on the publisher page
unless reuse permission and the matching local elevation are confirmed. Keep
the matching-plots action available even when a named type has no media link.
Use a general marketing floor plan for room arrangement only. Keep an
illustrative footprint unchanged until a plot-linked dimensioned drawing or
schedule identifies its variant and external dimensions.
For SVG plan records, distinguish source-encoded plot labels from vector-order
indices. Never expose an ordinal as a developer plot number. Keep multi-plot
polygons grouped until a first-party source resolves the separate outlines.
Populate bedrooms only when a publisher or approved schedule directly links
the plot label to that type; leave conflicting type-page bedroom counts unknown.
For valuations, keep asking and Sold STC listings separate from completed
transactions. Require a transaction source plus matched dwelling attributes;
street-level averages cannot stand in for bedroom-group samples. Do not use
listing area as plot-specific internal area without a mapped unit match.

When matching apartment sales to bedroom groups, join the exact unit number in
the transaction address to a numbered apartment schedule. Record the schedule's
publisher, host, date/revision and page. A third-party-hosted or undated brochure
copy can produce a candidate mapping, but keep it out of the production sample
until its source/revision is confirmed. Confirm unit-level ownership separately:
a leasehold transaction does not distinguish outright ownership from shared
ownership, and a social-rent unit is not a completed sale. Type-level typical
floor area is not a unit measurement and cannot support an exact per-unit
£/ft² value. A same-builder/type/bedroom reference may support only an opt-in
estimate; keep it separate from verified area and label any rate match possible.
Village-wide tenure options or overall sale/rent percentages do not establish
the tenure of a specific apartment or an eligible comparable-sale basis.

For R8/R9 row reviews, inspect the original sales-sheet labels and dividers
independently for each plot before assigning bays. Keep lawn labels, roof
edges and parking marks as separate evidence. Save a registered source overlay
and add a positive plot fixture plus a withheld neighboring case. If the sheet
has no revision identifier, record it as unknown; a sales sheet does not
establish legal garden boundaries or exclusive parking.
Read each parking number separately from the nearest roof or lawn number. If
the drawn bay location and printed number suggest different plot associations,
keep the source-pixel polygon fixed and verify the ID link against the label;
test both the reassigned plot's count and the neighboring plot's withheld or
zero-bay state. Keep source-marked spaces without a matching model parcel
separate from assigned bay totals. Record the source label and unassigned
status; do not create a plot ID or map those bays to a neighboring plot.
Keep printed marks with ambiguous plot-number associations unassigned. If a
bay intersects a registered building, withhold it and report source marks
separately from published bay totals; test neighboring assignments so the
withheld bay is not absorbed by another plot. When an older review note conflicts
with generated counts, recheck source pixels, tests and model records together.
Correct stale prose and the count snapshot; do not infer a geometry change from
stale prose. When a plan transform has a multi-metre independent-check RMSE,
keep nearby plot associations unassigned unless local controls or a first-party
schedule resolve them. Keep equal plot numbers from different developer plans
separate until a source-backed site-plan or dwelling crosswalk proves identity.

For adjacent R8/R9 lawns, keep the printed roof edge, numbered lawn edges and road buffer as separate evidence. Reuse identical registered endpoints on shared dividers. If a source edge falls within an OSM road buffer, retain the withheld status until the road width or land edge is independently supported; do not nudge vertices just to pass clearance. Test the positive neighboring garden and the withheld conflict together.

When cross-checking a sales sheet against an approved layout, distinguish accurate area registration from plot-level identity. Do not assign an approved boundary to a sales plot unless its printed labels or an independently verified mapping establish that link. Keep illegible plan labels and unlabelled shared green areas hidden as private garden geometry, and record the plan revisions separately.

For R8/R9 garden and parking overlap checks, verify every numbered bay association independently from the lawn trace. If a candidate garden intersects a labelled bay, withhold it unless the source shows a distinct boundary separating the two; do not clip the garden to the bay outline as a geometric workaround. Include a nearby positive garden case in the same regression.

For garden traces near a parking court, inspect intersections with all nearby numbered bays, not only the bays assigned to the same plot. Keep a trace withheld if it crosses a neighboring plot's marked spaces until a source boundary proves the allocation. Preserve separately supported bay links and include positive adjacent lawns in the same fixture.

When a sales sheet prints lawn numbers inside continuous green areas but does not draw the shared or road-side dividers, keep those private garden candidates hidden. A lawn label and a mapped roof do not establish the extent of each plot. Preserve independently labelled parking and retain a nearby supported garden as a positive fixture.

When a numbered R8/R9 plot has roof and parking labels but no separately
labelled lawn cell, do not infer a private garden from nearby green pixels.
Keep labelled bays independent from garden evidence, and test visible,
withheld and absent garden states explicitly in the reviewed row.

Before publishing garden edges from a site-plan transform, compare the local
fit and independent-check residuals with the width of the garden cells. A
coarse area-level fit must not be used to place private dividers. Save a
registered overlay, keep misaligned candidates hidden, and retain separately
supported plot-labelled bays.

For plots aligned from the same plan as a garden trace, compare the traced
lawn against the registered roof and parking marks in source pixels. If a
broad fit shifts narrow lawns across roofs, mark those candidates withheld
with a registration reason and keep their source coordinates for later review.

For dynamic publisher listings, record a price or availability only when the
page directly names the source plot. If current first-party listings conflict with third-party plot/type labels, keep the media and type mapping unresolved until a matching builder schedule or brochure is found. Store the observation date, source URL,
raw availability label, and exact asking price with `listed_plot_price` basis.
Keep asking prices separate from completed sales and development-wide guide
prices; never propagate one plot's price to every home of the same type.
When a search-result snippet conflicts with the opened publisher page, record
the exact plot-level content from the page itself and its observation date;
do not update a value from the snippet alone. Refresh only the plot rows whose
current status and price were rechecked.
Use “Publisher listing” only for a listing source. Label links for
`house_type_guide` and `development_guide` records as publisher house-type and
development guides so the link text preserves the evidence level.
Treat sold status as a dated observation. Leave a bedroom/property category
without a current plot-matched listing unknown, especially when using nearby
one-bedroom or house listings as possible substitutes for a two-bedroom flat.
Treat development-overview availability as category-level context only: it does
not identify an available plot or property type unless the page names them.
Reopen the exact named house-type page, record each explicitly named plot's
status and observation date, and do not let a house or coach house satisfy a
flat category. A sold status is not a price, and a named type's general price
guide is not a plot asking price.
Record property form independently from bedroom count: a coach house is not a flat, even when both have two bedrooms. Do not let sold coach houses satisfy an available two-bedroom-flat search or enter that category's price/rate estimate.
When a ticket asks whether listings are currently available, reopen the exact
first-party plot pages and record the observation date; do not describe an old
feed snapshot as live availability. If the publisher states an area measurement
method but omits the numeric total, record the method without calculating an
area from partial room dimensions or an assumed footprint. Keep the unit's
verified area and £/ft² unknown.

An aggregate asking range over a multi-unit block may be shown as a dated
last-listed range with its unit count and status. Keep it out of per-dwelling
budget and £/ft² matches: the range does not identify which price belongs to
which dwelling, and a block price is not a unit price. Test that the multi-unit
record remains unknown even when a budget cap overlaps the aggregate range.


When a first-party draft site layout names the same parcel and phase as an
existing approved plan, treat it as a candidate plot/type schedule, not an
automatic identity map. Check drawing date, revision, status, source ancestry,
scale, and declared dimensions. Co-register it against an approved reference
using independent controls and report held-out error before linking its plot
numbers to model IDs. Keep inherited boundary-treatment linework separate
from conveyance evidence; it cannot establish private garden ownership.

Treat third-party planning indexes and search snippets as discovery leads only.
For geometry, plot identity or approval status, retrieve the council record,
decision notice and approved drawing list; verify the drawing number, revision
and parcel before using it. If the council portal cannot be reached, record the
observed error and leave geometry unchanged. An index summary is not approval
evidence.

When a planning index exposes a direct council-record link, follow that exact
link once and preserve its full record key together with the planning
application reference and parent permission. Nearby applications may have
adjacent numeric keys; never call a key superseded until its linked application
has been checked. Treat any indexed decision date, status or document count as
a retrieval lead until the official council page and underlying documents are
read. If two links resolve to different case references, record both keys and
keep their evidence separate.
When committee packs list revised drawing numbers, keep earlier and later
revision lists separate and follow the revision named by the later decision
record. Catalog a drawing schedule without assigning geometry if the plan
image, extent or independent controls are missing.
An officer committee report may contain recommended conditions and a drawing
schedule without being the final decision notice. Use it to name exact
retrieval targets, then verify the decision and any later VOC, NMA or DOC
schedule. Match the drawing number and revision to the sheet title block; do
not treat a similarly named or inaccessible PDF as the scheduled plan or infer
geometry from the index alone.
When a planning register returns an access denial or service error, record the
exact source route and observed response, distinguish the current browser
result from a site-wide outage, and keep the evidence gap open. Do not infer
approved geometry from an indexed drawing schedule.

Before downloading or publishing council plan material, check the council's
current copyright terms and record the permitted use. Central Bedfordshire's
portal terms say submitted plans may be downloaded or printed for consultation,
comparison with previous schemes, and checking completed development against
approved plans; further copies require the copyright owner's permission. Do
not assume portal access grants permission to republish drawings or plan
screenshots. Keep source citations and permissions attached to any reused
asset.


When a registered later plan places a repeated printed plot number closest to a
neighboring older-model footprint, record a revision-mismatch candidate rather
than overwriting the model label. Plot-number text may sit inside a garden or
parking area, so a nearest roof centroid is only a screening signal. Require
parcel-edge correspondence or an approved crosswalk for every transferred
identity, and report regional raster-match drift separately from independent
survey control error.


For home-media coverage, match the publisher resource to the same developer,
site and named house type. Do not use a nearby development's similarly named
home or a houses-only sales page for an apartment group. When an old plot URL
redirects to a current development overview, verify the overview's bedroom
range and keep unmatched variants unlinked. Mark garages and ancillary records
as outside residential image coverage. Use the generated coverage report
for current group and link counts. A publisher link does not establish the
exact elevation or handedness, a matching floor plan, a usable asset or reuse
permission; report those states separately.

For current developer pages with a dynamic available-homes list, record the
observation date and exact named plots shown. An omitted plot does not disprove
the underlying plan record; it only means that the current page did not verify
that plot or type. Do not fill an unresolved type from a third-party search
snippet or a similar design at another development.

A full third-party listing page may provide a candidate local plot/type cross-check; it is not publisher media coverage or reuse permission. Keep listing status and asking price separate from completed sales. Do not promote its room list or an estimated floor area to verified whole-home internal area without a plot-matched source and stated measurement basis.


For SVG detail cards, show a direct plot-specific price-source link when the
record has one. Show advertised floor areas as “Reference area estimate” with the
publisher basis and a safe HTTPS source link. Never imply that a listing
area is verified internal area; preserve the areaReference versus
internalAreaM2 distinction across both renderers.

## Unavailable council source records

When an official planning register cannot be read, log the UTC time, exact system key and URL, access surface, and the observed response. Distinguish a connection timeout from an HTTP error or a successfully read decision; neither a third-party index status nor a search result is the council decision or its approved drawing schedule. A failed search establishes only that the selected index returned no result. Keep affected garden, kerb, parking and road geometry unchanged until the approved drawing and plot/revision crosswalk are read. Continue independent work, and do not repeat an identical access attempt unless the endpoint or access conditions change. A Council help page may identify an alternative route, but treat it as a navigation lead. Record the route's actual response separately; a 403 on guidance is not the underlying application decision, a drawing schedule or proof that documents are absent.

## First-party listing without a map join

A publisher plot page can establish its named plot, house type, bedroom count, asking-price observation, plan content and image caveat. It does not establish a spatial join to the map. Check the current canonical data for the exact plot number and house type before updating a mapped record; when absent, keep the listing as an unjoined evidence lead and do not assign coordinates or reuse its price/media on a nearby plot.

A page's room-by-room dimensions and a stated square-footage method do not equal a whole-home internal area. Do not sum room rectangles for £/ft² when the full boundary, circulation and stair treatment are not completely measured. Preserve asking prices separately from completed-sale comparables, and link illustrative images to the publisher unless matching and reuse permission are verified.

## Source-plan round trip

Serve dist on 127.0.0.1:4173 after building. With Playwright available to Node,
run scripts/check-navigation-browser.mjs and scripts/check-walk-browser.mjs
with Node. Set CHROMIUM to a system executable if needed and QA_DIR to an
existing screenshot directory. Check the mobile card against the centre of
the map. Enter from a selected source sheet, hide overlays only for the walk,
then restore the projection, selection and keyboard focus after revealing
the UI. Compare each route with plot edges off and on. Report stepped input
and SwiftShader frame intervals separately from physical device performance.


## Current developer listings and plot-level prices

When a current developer page gives asking prices, preserve a dated observation and link each value to the publisher's direct plot URL. Crosswalk by developer, parcel or phase, printed plot number, stable model ID and full URL; repeated printed numbers across phases are separate homes. Before refreshing a row, require the page's house type, bedroom count, status and price to match the mapped record. Keep observed listing prices distinct from achieved sales and do not use them to fill a comparable-sales sample.

Check mapped `unitCount` before using a listed price in per-home budget results. If a listing is attached to a multi-unit record, preserve the published listing evidence but return unknown for per-home matching until the unit crosswalk is resolved. Do not infer a numeric internal area or £/ft² from an asking-price page that gives only room dimensions.

For home media, inspect the publisher's alt text as well as its listing title and bedroom count. A variant conflict (for example, a three-bedroom listing with a hero alt naming a four-bedroom variant) blocks assigning that image to the mapped house type. Keep the price evidence independent from the unresolved media association.


For drawings found in committee packs, verify the linked application, decision date, exact drawing number, revision and status against the decision notice and approved-plan schedule. A council-hosted PDF can be a sketch, consultation exhibit or later amendment; hosting alone does not establish approval. Keep candidate and approved revisions distinct. Do not trace plot, parking, road or garden geometry from a candidate with an explicit no-consultation or accuracy disclaimer. Store the application history and retrieval route as a lead, then request the approved revision and independent controls.


When a developer reuses a house-type name across products, keep an exact plot page separate from a generic range page. A same-name range page can describe a different bedroom or layout variant. Do not resolve plot-specific media from the shared name; require a plot-linked asset or schedule and reconcile its alt text, bedrooms and layout before assignment. Keep external publisher links separate from a reuse licence.


For sale-comparison research, keep village-wide example offers separate from unit-level transaction evidence. A page showing shared-ownership and market-rent examples does not establish the tenure, full value or sale status of a numbered apartment. Require an exact unit match and independent transaction/tenure evidence before admitting it to a comparable sample.

## Live keyboard navigation and history check

On a clean route, inspect the focus target after load before testing. Record the actual Tab stops and whether any control was focused by pointer. Use Tab / Shift+Tab plus the native selector's keyboard operation to traverse town, village, development and plot; inspect the detail card and visible focus indication. Exercise browser Back, Forward, reload of the copied URL and Whole Town reset, recording which actions used keyboard input and which used browser history controls. Record viewport and actual renderer: a `dim=3d` URL can still mount SVG fallback. Keep physical touch, screen-reader, mobile and GPU WebGL acceptance separate.

## Post-2020 council condition-discharge records

For a site with a permission from 10 January 2020 onward, do not search only the parent application reference. The Council's current quick guide says condition discharges are separate DOC applications; search the site address or its interactive map and review the related DOC records. Cross-check each DOC against its parent permission, decision, approved drawing schedule, revision and parcel scope. The search guidance itself does not identify an approved drawing. If the official page cannot load, record the exact access error and surface, keep geometry unchanged, and resume only when access or supplied source material changes.


## Candidate plans and later amendments

A planning status or dwelling-count report can verify permission history without identifying the approved layout. Treat application-labelled drawings as candidates until the decision's approved drawing schedule is read. If a later permission varies an approved-plan condition, retrieve and crosswalk that revision before changing geometry or assigning plot-level variants. Compare each numbered source plot with stable in-app IDs; report missing IDs and count/coverage gaps. Numeric agreement alone is not proof of parcel identity. Keep image reuse permission separate from type identification.


For Chrome DevTools device emulation, record the exact viewport and actual renderer. Treat it as responsive-layout evidence only; it does not establish physical touch or real-device behavior. When a selected place label clips at a viewport edge, record that as an N1 failure even if the controls and detail card fit.


## SVG label edge-guard verification

After a Pages deploy containing label clipping changes, reload the live page before reviewing it; a tab left open from the older build can still show the defect. At a responsive phone width, verify the selected place label is fully visible or fully suppressed at the SVG viewBox edge. When suppressed, confirm the picker and breadcrumb still expose the full village/development/developer name and that the selected-plot detail card remains readable. Record viewport width and height, renderer, route and whether the evidence came from live browser rendering or automation. A passing navigation workflow is not proof of label bounds unless it asserts rendered boxes or captures a visual check. Device emulation does not establish physical touch or screen-reader behavior; keep those acceptance checks separate.


When a third-party application page exposes a Council portal link, compare its exact application reference and returned system key with the independent register crosswalk. If two differently numbered applications link to the same key, or an opened link contradicts the stored mapping, record the mismatch as unresolved and do not select a key from the third-party page alone. Retry the Council search by exact application number only when the route or source changes; do not infer decision status or approved drawings from index summaries.


## Mobile budget panel and selected plot

At narrow CSS viewports, inspect the selected plot card together with the expanded Budget & results panel. When the card is temporarily hidden to prevent overlap, verify that the budget panel explains where the details went and that closing the panel restores the same selected plot and its card. Record the exact responsive viewport and actual renderer; a `dim=3d` URL may still mount SVG fallback. Treat Chrome device emulation as layout evidence only, not physical-touch or screen-reader acceptance. Do not treat showing an area filter or reference-area option as proof that a plot has a verified internal area. When “Show matching plots” opens the panel from inside that card, assert keyboard focus moves to the budget summary before the card is hidden. Expose the restore cue with `role="status"` and a polite live announcement; test its semantics in the browser workflow and keep real screen-reader acceptance separate.


## Adjacent planning-case scope

A committee report can list recommended drawing numbers without establishing the final decision schedule. Crosswalk the exact application reference, decision notice, drawing revision and parcel extent before using a sheet. When a report says adjacent parcels were approved under a separate reserved-matters case, keep those schedules separate even if the drawing numbers or site names look related. A named garden, parking or highways sheet is not usable geometry until its image, extent and controls are checked. Record register timeouts and access denials as source-access results, not evidence of approval or rejection.


## Exact listing versus publisher media

A third-party plot page can be a useful crosswalk lead when it names a development, plot and type. Follow its developer link and compare the exact plot, type, bedroom count and current page scope. If the official plot URL redirects to a general development page or the listed image alt/text names another type, record the discrepancy and leave the image/floor-plan mapping unassigned. An “Images: developer” label is attribution, not a reuse license; never substitute another variant's gallery image as if it were the mapped home.


## Generated review reports

Check whether a review report is generated before appending evidence. `docs/qa/home-media-coverage.md` is compared with regenerated output by the repository data-check; manual edits cause drift. Record human review findings in `docs/qa/home-media-review-notes.md`, backlog or handoff. Update the generator and verify the generated output only when the report's structure or data should change.


## Cross-builder and place-name collisions

Search results for a common home name or development word can point to another builder, brand or town. For example, a Redrow Oxford brochure on a Barratt-owned asset host is not a match for a Barratt Willow Grove plot, and a DWH Scotland/Falkirk page is not a match for Wixams Falkirk apartments. Require the same developer, development and plot/type crosswalk before assigning a floor plan or image. A shared asset domain or name alone is not enough.


## Budget result pagination

When a “Show more” button is replaced after activation, preserve keyboard focus. Move it to the replacement “Show more” control; when the final page has no replacement, move it to the first newly appended result. Verify with a list longer than one page, keyboard activation and a rendered browser workflow. Keep actual screen-reader acceptance as a separate check.


## Transaction and EPC identity joins

For comparable sales or area evidence, keep each identity claim separate. HM Land Registry Price Paid transactions establish recorded transaction fields; Standard Price Paid and Additional Price Paid remain distinct. A leasehold flag is not proof of unit-level tenure or full-market eligibility. Record the transaction ID, exact address, postcode, class and date before matching other evidence.

The HM Land Registry transaction-ID / UPRN lookup, published for monthly data from 28 August 2026, supplies a stable join key only. Record the exact CSV vintage and required attribution. It does not add address, bedroom count, property type, tenure or floor-area basis.

A public EPC certificate can confirm its displayed exact address, property type and total floor area. Record the certificate URL, number, date, and the field name exactly as published. Do not call its total floor area an internal-area measurement when the certificate does not state that basis. The public EPC API requires a GOV.UK One Login bearer token. Official guidance says EPC UPRNs may be absent, wrong, non-unique or updated; flats are especially difficult to match. Use exact address and postcode as a cross-check and never treat a UPRN alone as definitive identity.

Before using an EPC area for a mapped home, match the certificate to the exact mapped dwelling through an official plan or plot schedule. A same-town or same-block certificate is not plot-specific evidence. Keep bedrooms, tenure and price basis as separate gates for a comparable sale; do not fill one from another field. Leave production area and comparable inputs unchanged when any gate is missing.

Sources: [HMLR UPRN lookup](https://www.gov.uk/government/statistical-data-sets/transaction-unique-identifier-and-uprn-look-up-table-dataset) · [EPC UPRN limitations](https://get-energy-performance-data.communities.gov.uk/guidance/unique-property-reference-numbers) · [EPC API guidance](https://get-energy-performance-data.communities.gov.uk/guidance/energy-certificate-data-apis).

## Current publisher-feed omission rule

When a first-party development page omits a mapped plot, record the URL, review date, exact listed scope and candidate IDs checked. Treat the result as a snapshot of the page's current sales feed only; search silence or omission does not prove that no historical publisher page, approved schedule or brochure exists. Keep exact type, variant, media and rights unassigned until a matching first-party resource is found.


## Garden polygon validity

Before rendering an indicative garden, require finite two-dimensional vertices, nonzero area, and no non-adjacent segment intersections. Withhold a malformed polygon and its fence edges together. Keep adjacent gardens' shared edges valid; geometry review for overlaps with neighboring gardens, roads and buildings is a separate check that needs spatial evidence and should not be inferred from polygon validity alone.


## Garden overlap regression

For renderable garden rings, test interior intersections and containment against neighboring gardens and building footprints, and test road centerlines separately. Shared boundary edges between adjacent plots are valid and must not trigger the overlap guard. Keep roads' carriageway and kerb buffers distinct from centerline tests; a clear centerline check does not certify road-edge clearance. Do not compare gardens with parcel envelopes, which intentionally contain the garden.


## Council pack with a candidate plan sheet

When a committee pack exposes the plan image itself, record the exact application, report date, proposed condition number, drawing number/revision, sheet title-block date, and the page’s schedule heading separately. A P4 title block beside a P3 schedule heading is a revision conflict until reconciled. An officer report and late sheet show recommended conditions, not necessarily the final decision. Keep an earlier reserved-matters case for part of the same parcel separate from a later neighboring permission; shared parcel names do not prove plot identity. Review late-sheet overrides such as deleted parking spaces and turning conditions against the base plan. Check any accuracy, no-consultation or financial-use disclaimer before using schedule values; never promote type-level Sq.ft figures to per-unit measured areas without a stated basis and exact plot crosswalk.


## Budget sorting regression checks

When filtering by budget and £/ft², keep exact and possible results separate and verify three things together: ascending and descending rate order, price order, and placement of unknown-area records after known-rate records. Use stable plot IDs as the tie-breaker. A unit-test pass verifies sorting logic; it does not replace rendered panel/list/map synchronization checks or device accessibility review.


## Indexed first-party plot pages that redirect

When ChatGPT Search returns an exact developer plot page but opening that URL redirects to a development overview, record the original plot URL, the date the indexed result was observed, and the redirect behavior. Use the indexed result only for exact stable identity or property-form fields it names. Do not treat it as a current availability or asking-price check; do not infer area, variant, image rights, or planning geometry from it. Keep each field tied to its own source and leave unsupported fields unchanged. When the indexed URL is also the URL on an older sales source record, preserve that older record and its observed date; append a separate type-only source entry instead of changing the sales observation date. If the search result reports crawl age, record that age so the observation date is not mistaken for source freshness. Test both source entries and assert that price, status, and area remain unchanged.


## Sale-agreed listing leads

Treat “SOLD STC”, “sale agreed” and “under offer” as marketing states. Preserve the advertised amount, listing status and observation date as asking evidence only; do not call it a completed sale or feed it to the HMLR comparable-sales estimator.

A third-party listing size may be shown as an opt-in `areaReference` only when the listing explicitly identifies the same plot and house type. Keep its source and the measurement-method, coverage and freshness caveats with the reference. Never promote it to `internalArea` when the whole-home basis is unstated. In explicit reference mode, a matched-price rate based on that estimate can only be marked possible; without a matched qualifying price, keep £/ft² unknown. Do not describe a reference estimate as a verified rate.

Eligibility for comparable sales still requires a completed HMLR transaction, a distinct dwelling, matched address/UPRN and site-plan identity, verified bedrooms/property type and tenure, and the required five-sale sample.

## Adjacent condition, variation and amendment records

Keep each later variation, non-material amendment and condition discharge tied to its own parent permission, conditions, site extent and decision. A parish agenda can identify the scope of an application but does not establish its decision or approved replacement-plan schedule. If exact-number searches find only the committee report that named a drawing, record that result as an index lead; do not describe the sheet as obtained or approved.


## Partial room dimensions and whole-home area

Do not add partial room dimensions as a whole-home internal area or sum them to estimate one. Use a unit-level area only when a matched plan or certificate gives the complete measured area and its basis. Preserve room dimensions as separate source facts, retain the publisher's guidance caveat, and keep £/ft² unknown when total area is absent.

## Release check for a listing-area reference

After adding a matched but method-unclear listing area as an opt-in reference, verify the deployed data and the live selected-plot card separately. The card must retain the reference label, source link and every material caveat (status, guidance-only measurement, missing scope/method); the verified internal-area field must remain unset. With no matched price input, confirm the plot and £/ft² stay unknown even when reference-area mode is selected. Inspect the rendered card for readable wrapping, and record the actual renderer and route. Treat CI, browser automation, manual visual review, screen-reader use, physical touch and GPU/WebGL walking checks as distinct evidence; passing one does not imply the others.

## Planning drawing application scope

Before treating an approved drawing list as evidence for a map revision, bind the drawing to the exact planning application, decision and red-line extent. A drawing number appearing in one reserved-matters condition does not establish that the same revision governed a separately approved parcel application. Keep each application’s plan schedule, site scope and model crosswalk separate; use plan IDs from adjacent or later applications only as retrieval leads until the geometry and parcel identity are confirmed.


## Developer marketing site plans

A first-party developer site plan can support a candidate plot-label or parcel-context cross-check when the exact development and dated source are clear. It cannot establish approved footprints, private garden ownership, parking allocation, road or kerb geometry, tenure, or planning revision when the publisher calls the layout illustrative or subject to change. Keep this evidence class separate from council-approved schedules and measured controls; preserve the URL, observation date and disclaimer. Never move mapped geometry to make it agree with an illustrative marketing layout.


## Type schedules in planning and marketing plans

Treat a type schedule as a type-level lead until each plot is matched to the exact approved revision and model ID. A schedule’s “Sq.ft” field is not a verified internal area when its basis is unstated, some entries include garages, affordable variants may require customisation, or source accuracy is disclaimed. Keep those values out of `internalArea` and `areaReference` until the plot crosswalk and measurement scope are verified. Do not use a type/bedroom schedule to assign an exterior image, floor plan or elevation unless the exact variant and rights are separately supported.


## Distinguish requested dimension from rendered mode

When a URL requests `dim=3d`, inspect the live stage label and controls before reporting a 3D or walking check. The app may mount its SVG fallback instead. Record the exact route and actual renderer; absence of walk controls in a fallback session is a browser-specific limitation, not proof that a hardware GPU is unavailable or that the walk passes. Keep physical-device, hardware-WebGL and moving-camera acceptance distinct.


## Keep issue acceptance status current

After a successful browser or automated regression, update only the issue checkboxes exercised by that evidence and link the workflow plus the relevant review note. Keep physical-touch, assistive-technology, hardware-renderer, source-evidence and moving-camera criteria open until those exact checks pass. Browser emulation does not verify physical touch, screen-reader behavior or a hardware GPU.


## Keyboard acceptance when the input bridge fails

For a live keyboard acceptance check, distinguish focus from completed interaction. If keyboard focus reaches a control but text entry or activation fails because the desktop accessibility/input bridge is unavailable, capture the visible control value and result list, leave the interaction criterion unchecked, and record the failure as a tool limitation. Do not infer empty-state, clear/reset, screen-reader, or physical-device behavior from focus evidence alone.
