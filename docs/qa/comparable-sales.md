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
