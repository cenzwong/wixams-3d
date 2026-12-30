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
