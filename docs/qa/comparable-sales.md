# Comparable sales evidence

The estimator covers two-bedroom apartments and three- and five-bedroom
houses. It requires five distinct full-market dwelling sales in the previous
12 months. It prefers the development and widens to Wixams when needed.
The displayed middle 50% is an interquartile range, not a valuation.

`src/data/comparable-sales.json` is intentionally empty until verified
transactions and matched dwelling attributes are available. No estimates are
fabricated. Add records only after checking the address match and tenure.
Use a stable transactionId and dwellingId, ISO date, full price in pounds,
bedrooms, propertyType (House or Apartments), developmentName, town (Wixams),
village, priceBasis (full_market), priceSource and attributeSource. Record
source URLs in the two source fields. Exclude shared-equity and rental
transactions. Keep asking prices separate.

HM Land Registry Price Paid Data provides transfer prices and broad property
types. Bedroom counts require a separate verified match, for example an EPC
or an approved floor plan. Registration can lag completion.

- https://www.gov.uk/guidance/about-the-price-paid-data
- https://get-energy-performance-data.communities.gov.uk/

Run `tests/comparable-sales.test.mjs` with the full suite. Review the actual
source records before publishing estimates.

## Threshold recheck · 30 December 2026

Added explicit four-versus-five fixtures for each supported group: two-bedroom
apartments, three-bedroom houses and five-bedroom houses. The five-sale case
also checks the development-preferred sample; existing tests cover Wixams
fallback and hand-calculated median/IQR. These are test records only.

A public Southern Cross two-bedroom flat listing at £225,000 is marked Sold
STC, not a completed sale, and its address is not matched to a mapped plot.
Zoopla's street-level sold-price average includes mixed property types. Both
are excluded from group estimates. The production dataset stays empty until
five distinct full-market transactions can be matched to bedroom count and
tenure. [HM Land Registry Price Paid Data](https://www.gov.uk/government/statistical-data-sets/price-paid-data-single-file)
is released under OGL and requires attribution; it does not itself supply
bedroom counts. Sources checked:

- [Southern Cross two-bedroom apartment listing](https://www.gingercowgroup.co.uk/property/2-bed-apartment-for-sale-in-southern-cross-wixams/743504)
- [Zoopla Southern Cross sold-price summary](https://www.zoopla.co.uk/house-prices/wixams/southern-cross/)



## Current listing search does not create completed sales

The 30 December 2026 search added dated first-party asking observations for five Tilia plots and selected Abbey plots. They remain listed_plot_price records, not transactions. Search results for local two-bedroom flats included asking or Sold STC pages; those pages are not Land Registry completion records. A subsequent exact-address query of HM Land Registry Price Paid Data identified 13 Thorne Close, Wixams, MK42 6FN: £287,500 on 29 July 2026, freehold, recorded as flat/maisonette and not new-build ([official HMLR transaction](https://landregistry.data.gov.uk/data/ppi/transaction/5CD70F5C-D5DA-FB1F-E063-4704A8C08825/current)). The matching official EPC certificate records a detached house with 71 m² total floor area ([EPC certificate](https://find-energy-certificate.service.gov.uk/energy-certificate/0340-3610-5060-2479-8215)). The EPC provides no bedroom count, and the flat/maisonette versus detached-house conflict leaves this candidate unresolved as a two-bedroom apartment. Exclude it until the dwelling class, bedroom group and plot identity are independently matched. The previously surfaced June 2025 two-bedroom apartment sale remains outside the 12-month window. None is added to the comparable-sales input.

Use [HM Land Registry Price Paid Data](https://www.gov.uk/government/statistical-data-sets/price-paid-data-single-file) for transaction price/date/transfer evidence, then match each transaction to a specific dwelling and bedroom/tenure evidence before admission. Do not infer bedroom group from an address, listing price, generic floor plan or street average. Production remains in the insufficient-data state until five distinct eligible sales per requested group are independently matched.

## Official Price Paid recheck · 31 December 2026

Queried HM Land Registry's [official Price Paid Data endpoint](https://landregistry.data.gov.uk/landregistry/query) for Wixams postcodes and transactions from 31 December 2025 onward. Four records use the Wixams Retirement Village address:

| Apartment | Transaction date | Price | HMLR category | Record |
| --- | --- | ---: | --- | --- |
| 234 · MK42 6ED | 11 November 2026 | £180,970 | Additional Price Paid | [record](https://landregistry.data.gov.uk/data/ppi/transaction/61A330B6-1CEB-AA48-E063-4704A8C08FF8/current) |
| 247 · MK42 6ED | 29 January 2026 | £460,000 | Standard Price Paid | [record](https://landregistry.data.gov.uk/data/ppi/transaction/61A330B5-0A64-AA48-E063-4704A8C08FF8/current) |
| 214 · MK42 6ED | 23 January 2026 | £355,000 | Standard Price Paid | [record](https://landregistry.data.gov.uk/data/ppi/transaction/61A330B5-0A78-AA48-E063-4704A8C08FF8/current) |
| 141 · MK42 6EB | 27 February 2026 | £370,000 | Standard Price Paid | [record](https://landregistry.data.gov.uk/data/ppi/transaction/5834E4E8-663D-29C7-E063-4804A8C015BC/current) |

All four are recorded as flat/maisonette and leasehold. Keep apartment 234 outside the standard comparable pool because it is an Additional Price Paid record. The other three are Standard Price Paid records, but the rows do not give bedroom counts or a unit-level ownership category.

### Archived apartment-number cross-check · 31 December 2026

ChatGPT Search surfaced an archived copy of an ExtraCare Wixams brochure hosted
on Lottie's media service. Its first-floor schedule (printed pages 16–17) labels
apartment 141 as two-bedroom. Its second-floor schedule (printed pages 18–19)
labels apartment 214 as two-bedroom and 247 as two-bedroom (large). Apartment
234 is also listed as two-bedroom in that schedule, but its HMLR record is
Additional Price Paid and remains excluded.

The exact unit-number match makes the three Standard Price Paid records
bedroom-mapped candidate leads. The brochure copy is not hosted on ExtraCare's
domain and has no visible revision identifier or verified official download
link. ExtraCare's [current first-party page](https://www.extracare.org.uk/properties/2-bed-apt-wixams-bedford/)
confirms that two-bedroom apartments exist but does not identify those unit
numbers. ExtraCare's [opening announcement](https://www.extracare.org.uk/news/doors-open-to-new-homes-at-wixams-retirement-village/)
documents the village-wide mix of outright sale, shared ownership and rent,
not tenure by apartment. HMLR's leasehold field does not resolve that unit-level
ownership category.

The archived copy also contains typical apartment layouts and a type-level
area, not measured areas for apartments 141, 214 or 247. No unit-level area or
£/ft² value is inferred from it. Keep the bedroom-mapped sales as candidates,
not eligible full-market comparables, until the apartment schedule/revision and
unit-level tenure are confirmed. The eligible sample remains zero and the
estimator stays in its insufficient-data state; the five-sale threshold is
also unmet.

Sources: [archived first-floor plan copy, printed pages 16–17](https://api.prd.lottie.org/images/Brochure_Wixams_d548d201ab.pdf#page=9),
[archived second-floor plan copy, printed pages 18–19](https://api.prd.lottie.org/images/Brochure_Wixams_d548d201ab.pdf#page=10).

### First-party tenure context · 31 December 2026, 15:52 UTC

ExtraCare's official [Better Lives at Wixams 2025 brochure](https://www.extracare.org.uk/app/uploads/2025/03/Better-Lives-Wixams-2025.pdf)
says Wixams Village has 230 one- and two-bedroom apartments, with outright
ownership, shared ownership and social rent available. The brochure's
approximately 80% ownership / 20% social-rent split is explicitly for all
ExtraCare locations. It does not identify tenure by apartment number, so it
does not resolve tenure for 141, 214 or 247. Those three Standard Price Paid
transactions remain bedroom-mapped candidates with zero eligible full-market
comparables; no area or £/ft² value is added.

## DWH Willow Grove asking snapshot · 25 December 2026

The first-party feed snapshot lists six two-bedroom Wixams Falkirk apartments
(plots 23–28) at £242,250–£249,491, all Reserved. This is asking evidence
only and contributes zero transactions to the comparable-sales sample. The
group-level record is excluded from per-home budget matching because it
represents six units; no plot-level area is available for £/ft². See the
[price range review](willow-grove-price-range-review.md).


## ExtraCare tenure context recheck · 31 December 2026

The current official [Wixams Village page](https://www.extracare.org.uk/villages/wixams/) continues to show example one- and two-bedroom apartments for full/shared ownership, with a two-bedroom example from £185,000 for a 50% share, and a separate market-rent example from £2,701 per month. It names no apartment number and does not link those example terms to apartments 141, 214 or 247 or to their HMLR transfers. This is category-level product context, not evidence of transaction tenure or full-market value. The three Standard Price Paid rows remain candidate leads only; the eligible comparable sample stays zero and the estimator remains in its insufficient-data state.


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

The public [Energy Performance Certificate Register](https://www.gov.uk/find-energy-certificate) returns current unit-address certificates for the two Standard Price Paid Wixams Retirement Village candidates:

| Apartment | EPC certificate | Property type | EPC total floor area | Certificate date |
| --- | --- | --- | ---: | --- |
| 214 · MK42 6ED | [0069-3823-7528-9721-9535](https://find-energy-certificate.service.gov.uk/energy-certificate/0069-3823-7528-9721-9535) | Top-floor flat | 71 m² | 28 February 2019 |
| 247 · MK42 6ED | [8471-7732-6650-2273-5922](https://find-energy-certificate.service.gov.uk/energy-certificate/8471-7732-6650-2273-5922) | Mid-floor flat | 91 m² | 28 February 2019 |

Each public certificate shows the exact apartment number and postcode, property form and an EPC “total floor area”. The visible certificate does not state bedroom count, unit tenure or the area measurement basis. These checks were matched by exact address/postcode; the EPC certificate page does not expose its UPRN, so this does not prove a transaction-ID → UPRN → EPC identifier join. Government guidance says EPC UPRNs may be missing, incorrect, non-unique or change over time, and flats are especially difficult to match. The EPC API requires a GOV.UK One Login bearer token.

These ExtraCare retirement-village units are not GV-APT-HOLLINGFORD: that mapped record is Tilia Homes Greenway View’s shared nine-apartment block for plots 130–138 ([mapped plan data](https://github.com/cenzwong/wixams-3d/blob/main/public/data/developer-plans.json)). Do not assign either EPC area to that block or any other mapped plot. The figures are useful unit-level type/area evidence for the sales candidates, but they do not meet the bedrooms and tenure gates for comparable eligibility or the verified mapped-plot gate for B1 £/ft². No production sample or area filter changed.

Sources: [EPC UPRN limitations](https://get-energy-performance-data.communities.gov.uk/guidance/unique-property-reference-numbers) · [EPC API access](https://get-energy-performance-data.communities.gov.uk/guidance/energy-certificate-data-apis).


## Search-indexed resale listing leads · 1 January 2027

A ChatGPT Search recheck surfaced examples of recent Wixams asking listings: the two-bedroom [Bluewater Quay apartment](https://www.rightmove.co.uk/properties/88012626) at £210,000 and [Meadow Road apartment](https://www.rightmove.co.uk/properties/174376853) at £250,000; the three-bedroom [Brooklands Avenue house](https://www.rightmove.co.uk/properties/174176555) at £350,000; and five-bedroom [Woodpecker Gardens](https://www.cooper-wallace.co.uk/properties-for-sale/property/11271594-woodpecker-gardens-wixams-bedford-woodpecker-gardens-wixams-bedford) at £485,000 and [Bluebell Road](https://www.zoopla.co.uk/new-homes/details/72964202/) at £680,000. These search-indexed pages report SOLD STC or sale agreed, which are marketing states, not completed transactions. An [Avocet Road two-bedroom maisonette](https://www.rightmove.co.uk/properties/174147977) at £230,000 is also marked SOLD STC; it is a different property form and cannot fill the two-bedroom-flat group.

These are asking-price leads only. The search results do not supply a completed HMLR transfer matched to each listing and mapped dwelling, and the listing crawl/status may age. The Avocet page's advertised 659 ft² and the [Tawny Avenue coach-house listing](https://www.rightmove.co.uk/properties/93453933)'s 764 ft² are not verified areas for mapped Wixams plots with a stated measurement basis, so neither enters the B1 £/ft² pipeline. They do not meet the S1 identity, completion, tenure and five-distinct-sales gates. Eligible production sample remains zero for all three groups. No sale or area data was added and no estimate was changed.