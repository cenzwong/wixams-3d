# Willow Grove two-bedroom apartment asking range

## Evidence snapshot · 25 December 2026

The saved first-party David Wilson Homes interactive site-plan feed identifies
plots 23–28 at Willow Grove as two-bedroom apartments under the “Wixams
Falkirk” house name. All six were marked Reserved in the snapshot. Their
published asking prices were:

| Plot | Last listed asking price | Snapshot status |
|---:|---:|---|
| 23 | £242,250 | Reserved |
| 24 | £242,250 | Reserved |
| 25 | £245,100 | Reserved |
| 26 | £245,100 | Reserved |
| 27 | £249,491 | Reserved |
| 28 | £249,491 | Reserved |

The generated group record shows **Last listed £242,250–£249,491 · 6 reserved
plots** with a link to the [DWH Willow Grove page](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/).
The saved source snapshot is `data-src/raw/dwh_isp.json.gz`; the deterministic
extraction is in `scripts/apply_unified_layout.py` and is covered by
`tests/price-evidence.test.mjs`.

This is a dated asking-price range for six reserved plots. It is not a current
available-home price, completed sale, or per-dwelling estimate. The group
record has six units, so it remains unknown to single-home budget matching.
No plot-specific floor area or measurement basis was found, so £/ft² remains
unknown. No site-plan geometry changed.

The DWH feed does not include an elevation or floor plan for this house-name
group. A third-party Plot 24 description calls the home “The Stirling”, which
conflicts with the mapped label. Keep the media association unresolved pending
a plot-linked DWH schedule or brochure; do not reuse third-party imagery.

## Browser checks

Both cards show the dated range and source without browser exceptions:

- [Mobile SVG · 390 × 844](willow-grove-price-range-mobile.png)
- [Desktop WebGL · 1440 × 844, SwiftShader](willow-grove-price-range-webgl.png)

These are browser-rendered screenshots. SwiftShader does not establish GPU
performance or device-level input/accessibility acceptance.

## Current plot listing and area check · 31 December 2026

Reopened the first-party DWH plot pages on 31 December. Each page names the
plot, house type and bedroom count alongside its published “From” asking price:

| Plot | Type | Beds | Published asking price | First-party plot page |
|---:|---|---:|---:|---|
| 165 | Moreton | 5 | £835,000 | [DWH Plot 165](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-165-h8833165/) |
| 60 | Buckingham | 5 | £789,995 | [DWH Plot 60](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-60-h751860/) |
| 225 | Ingleby | 3 | £446,995 | [DWH Plot 225](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-225-h8774225/) |
| 233 | Ingleby | 3 | £436,000 | [DWH Plot 233](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-233-h8774233/) |
| 188 | Ingleby | 3 | £457,995 | [DWH Plot 188](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-188-h8774188/) |
| 231 | Greenwood | 3 | £426,000 | [DWH Plot 231](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-231-h8774231/) |

These are listed asking prices, not achieved prices. The exact plot match is
useful for rough budget examples; it does not establish a completed sale or
tenure. The live pages also confirm that five-bedroom and three-bedroom
examples exist, while the dated DWH snapshot remains the only evidence for the
two-bedroom flat price range.

The DWH disclaimer states that square footage means total internal floor area
measured from the internal face of blockwork; it excludes garages and areas
with less than 1.5 m clear headroom, and counts stair area on both floors
served. The plot pages do not give a numeric total internal area. Keep unit
area and £/ft² unknown rather than deriving them from partial room dimensions.

No currently available plot-matched two-bedroom flat was found in this check.
The DWH plots 23–28 remain Reserved in the 25 December snapshot. Abbey New
Homes' [official Myrtle page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-myrtle/)
lists its two-bedroom maisonette plots 60 and 134 as Sold. Do not treat a
two-bedroom house or coach house as a flat, and do not replace the dated DWH
range with a third-party listing that conflicts with the builder's plot page.

## Plot 31 Belstead availability recheck · 1 January 2027

The current first-party [DWH Willow Grove overview](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/)
describes three-, four- and five-bedroom homes; its available-homes list names
no two-bedroom flat. The exact [Plot 31 · Belstead page](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-31-h751831/)
was returned by Search as an 11-month-old page with a £319,995 "From" price,
but its current lookup resolves to the general development page. That is not
current plot-specific availability.

Cached third-party copies also disagree: [Rightmove](https://www.rightmove.co.uk/properties/95131290)
shows £297,000, [Zoopla](https://www.zoopla.co.uk/new-homes/details/72133433/)
shows £303,795, and [OnTheMarket](https://www.onthemarket.com/details/18467224/)
marks a £297,000 listing no longer on the market. These are older listing
copies and do not resolve the current status or asking price. Do not refresh
Plot 31 or add it as a currently available flat from these records. Keep the
available two-bedroom-flat blocker open; retain the dated plots 23–28 range
as last-listed evidence only.


## Plot-page refresh and safe use · 2026-12-31

A fresh first-party DWH available-homes review confirmed the six exact pages below. The matching records in `data-src/digitised/dwh_digitised.json` and generated `public/data/developer-plans.json` now carry a 31 December observation date and link directly to the plot page.

| Plot | Type | Beds | Published asking price | Source |
|---:|---|---:|---:|---|
| 233 | Ingleby | 3 | £436,000 | [DWH Plot 233](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-233-h8774233/) |
| 231 | Greenwood | 3 | £426,000 | [DWH Plot 231](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-231-h8774231/) |
| 225 | Ingleby | 3 | £446,995 | [DWH Plot 225](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-225-h8774225/) |
| 188 | Ingleby | 3 | £457,995 | [DWH Plot 188](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-188-h8774188/) |
| 60 | Buckingham | 5 | £789,995 | [DWH Plot 60](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-60-h751860/) |
| 165 | Moreton | 5 | £835,000 | [DWH Plot 165](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-165-h8833165/) |

The four mapped three-bedroom listings span £426,000–£457,995. The two five-bedroom listings span £789,995–£835,000 as published asking examples. These are not achieved-sale comparables. Plot 165's exact DWH page describes one detached five-bedroom home. The mapped residential unit count is corrected to 1; the previously stored value of 2 was inconsistent with that exact plot page. Its asking price now participates in per-home price filtering, while tenure remains unknown.

Plot 60's R6–R7 route ends in `h751860` and maps to `V2-DWH-R6R7-25`. The same printed number in Parcel 3.1 Phase 2 ends in `h883360`, maps to a separate record, and remains not for sale with no price. The refresh is guarded by parcel, printed number, stable model ID, unit count, bedrooms, house type, price, status and full URL.

No first-party page supplied a numeric total internal area for these plots. £/ft² remains unknown. The two-bedroom apartment record remains a dated last-listed £242,250–£249,491 range for reserved plots 23–28, observed on 25 December; the new review did not find a current plot-matched two-bedroom flat listing.


## Exact Plot 165 floor-area recheck · 31 December 2026

The first-party [DWH Plot 165 page](https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-165-h8833165/) identifies a detached five-bedroom Moreton at £835,000. It publishes DWH's square-footage basis (internal face of blockwork; garage and areas below 1.5 m clear headroom excluded; stairs counted on both floors served) but no numeric Plot 165 total. A separate DWH Moreton at Corinthian Place was advertised at 2,361 ft²; its [DWH Plot 1 page](https://www.dwh.co.uk/new-homes/dev002686-corinthian-place/plot-1-h75441/) now redirects, while the [OnTheMarket copy](https://www.onthemarket.com/details/19225384/) retains the type and area and is marked off market. This supports an opt-in reference estimate for the same named five-bedroom DWH type only. It does not establish Plot 165's measured area or exact £/ft². The record keeps `internalArea` absent and `areaReference` at 2,361 ft²; budget results mark any rate match as possible/estimated. The one-dwelling count is corrected from 2 to 1 based on Plot 165's exact detached-home listing.


## Plot 605 Oxford third-party listing · 1 January 2027

NewHomeSearch currently surfaces [Plot 605 · Oxford](https://newhomesearch.co.uk/property/bedford/5-bedroom-semi-detached-house-willow-grove-bpshp3aohv9) as a five-bedroom semi-detached home with £286,065 displayed and a Sold STC status. Its linked official Barratt plot URL redirects to the general [Willow Grove page](https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/), which currently advertises four- and five-bedroom homes at £425,995–£684,995 and does not identify Plot 605/Oxford. This conflict is a source-quality warning, not an achieved sale or a current exact-plot price. Exclude it from budget calibration and from the S1 transaction sample until the developer or a reliable transaction record resolves status and scope. No estimate changed.


## DWH sitemap cross-check · 1 January 2027

The DWH [current sitemap](https://www.dwh.co.uk/sitemap/) lists a Willow Grove set that omits plots 23–28, including the third-party Plot 24 / The Stirling lead. This is a current index observation only. It gives no plot-specific price or area and does not prove historical unavailability. Keep the 25 December £242,250–£249,491 six-plot range as dated last-listed evidence; do not refresh it, attribute it to one unit or calculate £/ft² from it.
