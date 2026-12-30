# Tilia plot-specific listing and reference-area review

**Observed:** 30 December 2026  
**Developer:** Tilia Homes, Greenway View, Village 3  
**Classification:** plot-specific current asking listings; advertised areas are reference estimates only

| Plot | Mapped house type | Bedrooms | Asking price | Advertised area | Arithmetic ask/area |
|---:|---|---:|---:|---:|---:|
| 68 | The Glemford | 3 | £425,000 | 1,278 ft² | £332.6/ft² |
| 77 | The Glemford | 3 | £435,000 | 1,278 ft² | £340.4/ft² |
| 73 | The Moulton | 4 | £465,000 | 1,278 ft² | £363.8/ft² |
| 125 | The Ashleworth | 4 | £475,000 | 1,244 ft² | £381.8/ft² |
| 99 | The Sandford | 4 | £550,000 | 1,404 ft² | £391.7/ft² |

Each Tilia plot page identifies the exact plot/type and its current asking price. Individual sources:

- [Plot 68 · Glemford · £425,000 · 1,278 ft²](https://www.tiliahomes.co.uk/new-homes/bedfordshire/wixams/wixams/the-glemford-home-68/)
- [Plot 77 · Glemford · £435,000 · 1,278 ft²](https://www.tiliahomes.co.uk/new-homes/bedfordshire/wixams/wixams/the-glemford-home-77/)
- [Plot 73 · Moulton · £465,000 · 1,278 ft²](https://www.tiliahomes.co.uk/new-homes/bedfordshire/wixams/wixams/the-moulton-home-73/)
- [Plot 125 · Ashleworth · £475,000 · 1,244 ft²](https://www.tiliahomes.co.uk/new-homes/bedfordshire/wixams/wixams/the-ashleworth-home-125/)
- [Plot 99 · Sandford · £550,000 · 1,404 ft²](https://www.tiliahomes.co.uk/new-homes/bedfordshire/wixams/wixams/sandford-home-99/)

The plot identity guard requires the local record ID, Tilia Homes developer, exact house type and one dwelling. The generator stores the ask as listed_plot_price with source URL, raw availability, and observation date. It stores the publisher area under areaReference and does not populate verified internalAreaM2 or internalAreaFt2. The listing pages do not state the measurement basis or garage inclusion, so the calculated rates above are estimates, not exact £/ft².

The live SVG filter contained 55 Tilia records: five with current plot-specific asking prices and 50 without asking/area evidence. With Area Evidence → Reference enabled, the five indicative rates appeared. A maximum of £340/ft² returned Plot 68 as a possible match; unknown-area records stayed separately counted. This is a filter check, not an appraisal.

For S1, this set contributes two three-bedroom house asks and three four-bedroom house asks. It does not provide a two-bedroom flat or five-bedroom listing. Abbey's mapped two-bedroom-plus-study house and five-bedroom Stewart asks remain their own property types/listing evidence and are not substitutes for two-bedroom flat comparables or completed sales.

## Completed-sale boundary

The focused search returned local marketing pages labelled asking or Sold STC, which do not establish completed transactions. HM Land Registry's [Price Paid Data](https://www.gov.uk/government/statistical-data-sets/price-paid-data-single-file) is the transaction source to match against dwelling identity and bedroom/tenure evidence. The repository still has no qualifying matched sample of five distinct transactions per requested group. Keep the insufficient-data state until the matching evidence is available.
