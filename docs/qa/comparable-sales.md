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

All four are recorded as flat/maisonette and leasehold. Keep apartment 234 outside the standard comparable pool because it is an Additional Price Paid record. The other three are Standard Price Paid records, but the rows do not give bedroom counts or show a unit-level shared-ownership classification. ExtraCare's [first-party Wixams brochure](https://www.extracare.org.uk/app/uploads/2025/03/Better-Lives-Wixams-2025.pdf) says the village has one- and two-bedroom apartments without mapping these apartment numbers to a bedroom group. Keep the three standard records as unmatched candidates, not eligible group sales. The matched sample remains zero and the estimator stays in its insufficient-data state.

## DWH Willow Grove asking snapshot · 25 December 2026

The first-party feed snapshot lists six two-bedroom Wixams Falkirk apartments
(plots 23–28) at £242,250–£249,491, all Reserved. This is asking evidence
only and contributes zero transactions to the comparable-sales sample. The
group-level record is excluded from per-home budget matching because it
represents six units; no plot-level area is available for £/ft². See the
[price range review](willow-grove-price-range-review.md).
