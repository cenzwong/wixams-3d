# Barratt 2B block and Norbury area review

## Recent listing is not unit area evidence

A Southern Cross two-bedroom flat is advertised at approximately 748 ft² and
£225,000, but its listing is marked Sold STC and does not identify a plot in
the model. It is neither a completed transaction nor a plot-linked measured
internal area. Keep both the price and area out of production S1/B1 data.
[Listing source](https://www.gingercowgroup.co.uk/property/2-bed-apartment-for-sale-in-southern-cross-wixams/743504).

## Plot 255

The 2B sheet shows two 255 parking labels north of the roof. The
existing eastern bay was retained and the adjacent western bay added.
No private lawn boundary is identifiable at the sheet edge. The QA
queue records this as parking only.

The grey block at V2-BARRATT-31P2-10 is a shared affordable block
on the source sheet. Its associated 481/482 lawn traces remain withheld
as shared block geometry. The queue records it for shared review.

## Norbury design references

The Barratt Norbury End TF and Mid TF planning drawings give 1,106
and 1,117 ft² respectively. These are other-site design references.
For matching three-storey Barratt Norbury houses on the 1B and 2B
sheets, the budget panel offers this range only when reference evidence
is explicitly enabled. It does not establish a Willow Grove unit's
measured internal area. Verify individual elevations and floor plans
before treating a rate as exact.

- [End TF planning drawing](https://planning.redcar-cleveland.gov.uk/Document/Download?fileName=10.pdf&imageId=55129&isPlan=True&module=PLA&planId=45129&recordNumber=86155)
- [Mid TF planning drawing](https://planning.redcar-cleveland.gov.uk/Document/Download?fileName=09.pdf&imageId=55130&isPlan=True&module=PLA&planId=45130&recordNumber=86155)

### Plot 476 envelope cross-check

The model currently builds the Norbury body at 4.06 × 9.00 m. The Barratt
[first-party Willow Grove listing for Plot 476](https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/plot-476-h8834476/)
identifies it as a three-storey,
three-bedroom Norbury, but gives no End/Mid suffix or plot-specific dimension
schedule. The two dimensioned Barratt planning references above are dated June
2023 and marked Rev A, March 2024:

| Reference drawing | Overall ground-floor dimensions | Model difference |
| --- | --- | --- |
| Norbury End TF (BNORLITGE) | 4.107 × 8.666 m | model 47 mm narrower and 334 mm deeper |
| Norbury Mid TF (BNORLT-I) | 4.158 × 8.675 m | model 98 mm narrower and 325 mm deeper |

These are other-site reference drawings. The listing confirms only the base
Norbury type, so neither variant can yet be assigned to Plot 476. Keep the
4.06 × 9.00 m model labelled illustrative and do not alter its dimensions from
these references alone. A Willow Grove dimensioned drawing or plot schedule
that identifies the variant is required before adopting a footprint. The
reference plans are indicative and carry a purchaser warning.

## Budget filter

The shared budget panel filters both renderers by stable site-plan ID.
Plans with the same display name include their ID in the option label.
The filter combines with village, developer and inclusive budget limits.

## Local visual review

Open `docs/qa/alignment-overlays.html` through a local HTTP server to compare
source plans with the map geometry for a corner house, terrace and shared
roof. Each case has identical before/after crops at context and detail zooms.
Run `python3 scripts/build_alignment_overlays.py` to regenerate the report.
The report references existing local source assets and omits withheld garden
boundaries. It is an illustrative review aid, not a survey or proof of ownership.

## Magnolia Way · R8 Plot 235

The R8 sales sheet labels two side-by-side bays 235, immediately north of
both 234 bays. The shared divider is retained. The trace uses the same
source transform as the lawn, and passes the road and building checks.

## Northern R8 parking court

The sales sheet shows one labelled 335 bay west of the yellow roof and
two 336 bays in the western column of the adjoining north court. The
neighbouring column is excluded from 336. All three pass display checks.

## R8 Plot 337 angled roof

The sales sheet places the angled roof east of the 336/337 parking court.
The previous nearby OSM match covered part of that court in the sheet
projection. The display trace now follows the printed roof and retains the
old OSM footprint as a separate reference. Plot identity, construction status,
postcode and UPRN remain unverified. Two 337 bays are traced. The garden
boundary still needs review. Source inventory counts are calculated from the
published geometry classifications.

### Plot 337 garden conflict

The candidate rear lawn on the sales sheet intersects nearby OSM building
way 1501405668 in the current registration. Building identity and the
legal boundary remain unverified. No 337 lawn or fence is displayed.
The shared data loader validates source-backed garden outlines and only
publishes unique exposed fence edges to all views and walking collisions.

## R8 Plots 319–322

The sales sheet shows two paired roofs east of the numbered parking strip.
The display traces retain the former OSM footprints as references and mark
construction and plot identity unverified. Six marked bays for 320–322 pass
clearance. The two 319 marks overlap nearby OSM way 1502853458 in the current
registration and remain unassigned. Visitor spaces marked V are excluded.
Private gardens in this row still need review.

## Royal Gardens vector boundary review

The Abbey 06253-03 SVG landmark-plots polygons describe whole plots.
They cannot establish roof or private lawn geometry. A visual overlay
confirmed that adjacent green polygons can belong to a different
numbered plot. Keep these records as flat plot outlines until separate
roof and garden geometry can be verified.


## Budget filter coverage · Village 1

The live SVG fallback's budget panel listed only villages represented in its
plot records. Lakeview was absent even though the location picker includes
Village 1. The source inventory reports 1,407 existing Lakeview OSM building
features, but historical developer plot plans remain missing. Those features
do not establish plot labels, home types, unit counts or plot prices. The
budget panel now explains this gap whenever its input has no `v1-lakeview`
records. It does not create synthetic homes or treat building features as
priceable dwellings. The note disappears once Village 1 plot records exist.

Focused budget and price-evidence tests, production build and reproducible
data check pass. Live browser review was on the 3D route in the shared browser,
which rendered the SVG 2D fallback with zero canvas/WebGL context. This
confirmed the missing selector option and the new note's evidence rationale;
it did not verify the WebGL renderer or device behavior.


## Plot 476 · current first-party Norbury reference

Barratt's current general Norbury page describes a three-storey, three-bedroom
home and links a standard floor plan. The same page says that the images are
illustrative and final elevations may differ. The current Willow Grove
development page does not identify which Norbury footprint/elevation variant
was assigned to Plot 476. The direct Plot 476 page confirms the home type but
does not supply an external dimension schedule. The standard plan is useful
for room arrangement only; it cannot resolve the model's 4.06 × 9.00 m body
or establish wall thickness. Keep those dimensions labelled illustrative
until a plot-linked dimensioned drawing or schedule identifies the variant.

- [Barratt standard Norbury description and plan](https://www.barratthomes.co.uk/range/the-norbury/)
- [Barratt Willow Grove development](https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/)
- [Barratt Plot 476](https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/plot-476-h8834476/)


## Tilia live plot listings · 30 December 2026

Five current Tilia Homes pages name a Wixams plot, type, bedroom count,
asking price and advertised size. Their IDs, types and bedroom counts match
V3-GW-TILIA records. The generator stores the asking prices as
`listed_plot_price` with observation dates and publisher URLs. Advertised
square feet are exposed only as opt-in reference areas. Tilia does not state
the measurement method or whether garage area is included. These values do
not count as verified internal area or completed sales.

| Plot | Type | Price | Advertised ft² | Rate |
|---|---|---:|---:|---:|
| 68 | Glemford, 3 bed | £425,000 | 1,278 | £332.6/ft² |
| 77 | Glemford, 3 bed | £435,000 | 1,278 | £340.4/ft² |
| 73 | Moulton, 4 bed | £465,000 | 1,278 | £363.9/ft² |
| 125 | Ashleworth, 4 bed | £475,000 | 1,244 | £381.8/ft² |
| 99 | Sandford, 4 bed | £550,000 | 1,404 | £391.7/ft² |

Each entry links to its [Tilia plot page](https://www.tiliahomes.co.uk/new-homes/bedfordshire/wixams/wixams/the-glemford-home-68/),
with plot-specific links also retained in the generated records. The £340
filter compares unrounded rates. Plot 77 is outside that cap at £340.4/ft².
Only two current three-bedroom house observations are available. No current
two-bedroom flat or five-bedroom house observation was found in this Wixams
listing set. Continue seeking matching listings from other builders.



## Tilia listings · asking price and advertised floor area

Five current first-party Tilia pages identify the exact mapped plot, type, bedroom count and asking price. The publisher also exposes a floor-area figure on each page. The pages do not state the measurement method or whether garage area is included. These values therefore remain areaReference entries that users can opt into, not internalAreaM2/verified unit areas. Dividing the ask by the advertised figure is only an indicative arithmetic rate.

See the [plot-by-plot review](tilia-listing-price-review.md) for all five source URLs, dates and calculations. The budget panel's default remains verified area only. Reference mode labels the result as an estimate and keeps unknown-area records separate.


## Abbey Gascoyne · current publisher check · 31 December 2026

The official [The Gascoyne page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-gascoyne/) describes a two-bedroom coach house and lists Royal Gardens plots 27 and 39 as sold. The mapped records now carry that exact house type, bedroom count, property form, sold status, observation date and source URL. The page gives no current asking price or numeric whole-home internal area, so both remain unknown. Coach houses are not included in the two-bedroom-flat price filter or rate calculations.

The type page supports the type mapping; it does not prove each plot's elevation, handing or dimensions. Keep the source image and floor-plan resource as links only until plot matching and reuse rights are established.

## Barratt Plot 205 · first-party plan review · 31 December 2026

Barratt's [Plot 205 page](https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/plot-205-h7519205/) exposes room dimensions on its three floor-plan tabs and defines its square-footage basis: internal face of blockwork, garage excluded, low-headroom areas below 1.5 m excluded, and stair area counted on each floor served. It does not publish a total area in the page text or room-dimensions panel. Do not sum room rectangles as a whole-home area: circulation, stairs, storage and irregular boundaries are not a complete measured schedule. The page's five-bedroom Marlowe and £684,995 asking price cannot be joined to the map because the current main data snapshot has no plot 205 or Marlowe entry. Keep the plot, price and area out of production filters. Full source and observations: [Willow Grove listing review](willow-grove-listing-review.md#barratt-plot-205-first-party-evidence--31-december-2026--2110-utc).

## DWH Moreton · Plot 165 unit count and area reference · 1 January 2027

The exact [DWH Willow Grove Plot 165 page](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-165-h8833165/) identifies a detached five-bedroom Moreton. Its record now counts one dwelling; the previous `unitCount: 2` conflicted with that plot-specific description. The listed £835,000 can therefore enter the full-home asking-price filter. Tenure is still unknown and the figure is not a completed sale.

The same developer marketed a five-bedroom Moreton at Corinthian Place, another development, at 2,361 ft². The [original DWH Plot 1 URL](https://www.dwh.co.uk/new-homes/dev002686-corinthian-place/plot-1-h75441/) now redirects; a [third-party copy](https://www.onthemarket.com/details/19225384/) preserves the old listing's type and area but is marked off market. DWH's published basis is internal face of blockwork, excluding garage and areas below 1.5 m clear headroom, with stairs counted on both floors served. The Willow Grove page gives no numeric total. Keep 2,361 ft² only as an opt-in type reference, with `internalArea` unset. Any resulting rate remains an estimate/possible match, not Plot 165's exact £/ft².

The mapping check and budget behavior are covered in `tests/price-evidence.test.mjs`. The reference is restricted to the exact mapped DWH Plot 165 ID, developer, type, bedroom count, one-unit count and plot URL so it cannot leak to another Moreton or reused plot number.

## Abbey Royal Gardens · current two-bedroom asking listings · 1 January 2027

The current first-party [The Bower page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-bower/) lists Plot 19 as an available two-bedroom coach house at £315,000. The exact plot label, type and form match `V3-ABBEY-128` in the Phase 1–2 vector site plan. The [The Usher A page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-usher-a/) lists Plot 29 as an available two-bedroom house at £365,000 and matches `V3-ABBEY-122`. Both prices are recorded as full-home asking prices observed on 1 January 2027; neither is a completed sale or evidence of tenure.

The developer pages do not provide a numeric whole-unit internal area with a stated measurement basis for either plot. Keep `internalArea` and `areaReference` unset, so both £/ft² results remain unknown. The listings add current two-bedroom house/coach-house budget examples; they do not resolve the separate currently available two-bedroom-flat task. `tests/price-evidence.test.mjs` checks each exact plot/type/form match, dated ask, one-unit count, and unknown-area behavior. No geometry or media assignment changed.

Pages run [582](https://github.com/cenzwong/wixams-3d/actions/runs/53071436102) passed data-check, tests, build and deployment for commit [57ddd73](https://github.com/cenzwong/wixams-3d/commit/57ddd739f3c22df21d2989c14577b1eca287327d). Navigation browser [run 36](https://github.com/cenzwong/wixams-3d/actions/runs/53071436164) passed route and selected-card checks at 390 × 844 and 1440 × 844, including both Abbey asks.


## Official EPC register cross-check · 1 January 2027

The public [Energy Performance Certificate Register](https://www.gov.uk/find-energy-certificate) returns current unit-address certificates for the two Standard Price Paid Wixams Retirement Village candidates:

| Apartment | EPC certificate | Property type | EPC total floor area | Certificate date |
| --- | --- | --- | ---: | --- |
| 214 · MK42 6ED | [0069-3823-7528-9721-9535](https://find-energy-certificate.service.gov.uk/energy-certificate/0069-3823-7528-9721-9535) | Top-floor flat | 71 m² | 28 February 2019 |
| 247 · MK42 6ED | [8471-7732-6650-2273-5922](https://find-energy-certificate.service.gov.uk/energy-certificate/8471-7732-6650-2273-5922) | Mid-floor flat | 91 m² | 28 February 2019 |

Each public certificate shows the exact apartment number and postcode, property form and an EPC “total floor area”. The visible certificate does not state bedroom count, unit tenure or the area measurement basis. These checks were matched by exact address/postcode; the EPC certificate page does not expose its UPRN, so this does not prove a transaction-ID → UPRN → EPC identifier join. Government guidance says EPC UPRNs may be missing, incorrect, non-unique or change over time, and flats are especially difficult to match. The EPC API requires a GOV.UK One Login bearer token.

These ExtraCare retirement-village units are not GV-APT-HOLLINGFORD: that mapped record is Tilia Homes Greenway View’s shared nine-apartment block for plots 130–138 ([mapped plan data](https://github.com/cenzwong/wixams-3d/blob/main/public/data/developer-plans.json)). Do not assign either EPC area to that block or any other mapped plot. The figures are useful unit-level type/area evidence for the sales candidates, but they do not meet the bedrooms and tenure gates for comparable eligibility or the verified mapped-plot gate for B1 £/ft². No production sample or area filter changed.

Sources: [EPC UPRN limitations](https://get-energy-performance-data.communities.gov.uk/guidance/unique-property-reference-numbers) · [EPC API access](https://get-energy-performance-data.communities.gov.uk/guidance/energy-certificate-data-apis).


## R8/R9 committee-pack schedule is not plot-area evidence · 1 January 2027

The Council-hosted 0233 P4 site-layout sheet has R8/R9 tables with type names, bedroom/form descriptions, counts and square-foot figures. Its table header still says “Sketch Layout / Site Layout P3”; its disclaimer says the information is supplied by others, accuracy is not guaranteed, no planning-authority consultation took place, and it should not be used for financial or commercial transactions. The extract gives no numeric measurement basis and does not establish a current mapped-unit crosswalk. Keep these figures out of production internal-area and £/ft² fields. Use the sheet only to direct a revision and plot-identity review after the decision notice and matching approved plan are confirmed. [Council-hosted 0233 P4 sheet](https://cms-centralbedfordshire-uk.azeusconvene.com/data/9bfdfb98-2f5d-4a26-b594-e0f1d628e014/parts/6.5%20WIXRP-MCB-ZZ-ZZ-DR-A-0233-D5-P4-Site%20layout%20Plan-Parcels%20R8-R9%20Revised%20-%2009.08.2021%20PP3%20%20SV.pdf) · [Council officer report](https://cms-centralbedfordshire-uk.azeusconvene.com/data/9bfdfb98-2f5d-4a26-b594-e0f1d628e014/parts/6.2%20Officer%20Committee%20Report%20DMC%2002.11.2021.pdf#page=22).


## Abbey Royal Gardens · current two-bedroom asking listings · 1 January 2027

The current first-party [The Bower page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-bower/) lists Plot 19 as an available two-bedroom coach house at £315,000. The exact plot label, type and form match `V3-ABBEY-128` in the Phase 1–2 vector site plan. The [The Usher A page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-usher-a/) lists Plot 29 as an available two-bedroom house at £365,000 and matches `V3-ABBEY-122`. Both prices are recorded as full-home asking prices observed on 1 January 2027; neither is a completed sale or evidence of tenure.

The developer pages do not provide a numeric whole-unit internal area with a stated measurement basis for either plot. Keep `internalArea` and `areaReference` unset, so both £/ft² results remain unknown. The listings add current two-bedroom house/coach-house budget examples; they do not resolve the separate currently available two-bedroom-flat task. `tests/price-evidence.test.mjs` checks each exact plot/type/form match, dated ask, one-unit count, and unknown-area behavior. No geometry or media assignment changed.


## Abbey plan dimensions check · 1 January 2027

The current first-party [The Usher A page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-usher-a/) lists Plot 29 as available at £365,000 and provides room dimensions only; it gives no total internal area or whole-home measurement basis and says its dimensions are guidance. The [The Bower page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-bower/) lists Plot 19 at £315,000 and has a plan image but no numeric whole-home area. Keep both £/ft² results unknown; do not sum selected room dimensions into a whole-home area. Images remain publisher resources with no reuse permission established.


## Abbey Plot 129 listing-area reference · 1 January 2027

The first-party [Abbey The Bower A page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-bowera/) identifies Plot 129 as a two-bedroom coach house and labels the plot sold; it does not publish a whole-home area. The exact [Compass Elevation listing](https://www.onthemarket.com/details/17353660/) names Plot 129 / The Bower A and advertises 807 sq ft. That listing is now marked Sold STC and no longer on the market, and it says all measurements are guidance only. It gives no whole-home measurement method or scope.

Store 807 ft² only as an opt-in `areaReference` with the listing caveat. Keep `internalArea` unset and leave price / `priceBasis` at null / `not_published`; there is no matched current price input. Even with reference mode selected, the plot's £/ft² result must stay unknown. The B1 acceptance gates for verified area basis, matched price and tenure remain open. A regression test covers the exact plot/type join and unknown-rate behavior.

## Plot 129 reference-area release check · 1 January 2027

The selected Plot 129 card on the deployed source-plans SVG view visibly shows the 807 ft² opt-in reference, its Compass Elevation source link, the Sold STC/no-longer-on-market status, the guidance-only warning, and the missing measurement method/whole-area scope. Plot price and £/ft² both display unknown. The caveat was shortened in commit [78dca88](https://github.com/cenzwong/wixams-3d/commit/78dca8865a2041e2de09234fe5c7194db9158814). Pages [run 617](https://github.com/cenzwong/wixams-3d/actions/runs/53141463678) passed data-check, tests, build and deploy; navigation/browser [run 40](https://github.com/cenzwong/wixams-3d/actions/runs/53141463680) passed. This release check confirms rendering and the unknown-rate guard, not the listing figure as a verified internal area. Keep the reference opt-in, leave `internalArea` unset, and keep B1 open for plot-specific measured area/basis, matched current price, tenure, and wider accessible/device acceptance.


## R8/R9 type-area schedule lead · 1 January 2027

The Council-hosted 0233 candidate lists type-level “Sq.ft” values and bedrooms in R8/R9 schedules, and explicitly marks some home sizes as including garages. It does not state a consistent whole-home area measurement basis, and the schedules are not crosswalked to the 56-dwelling CB/20/04695/RM scope or current mapped plot IDs. The sheet also includes accuracy/no-planning-consultation disclaimers. Keep these figures out of `internalArea` and `areaReference`; do not calculate £/ft² from them. See the [R8/R9 retrieval review](r8-r9-source-retrieval-review.md).
