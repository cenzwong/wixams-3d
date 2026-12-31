# Abbey Royal Gardens plot identity and type linkage

Reviewed 30 December 2026 using the first-party Abbey New Homes pages and the
SVG site plan already stored at `public/site-plans/abbey_royal_gardens_ph1_2.svg`.

## Plot identity

The SVG `landmark-plots` polygons carry source IDs (`plot29`,
`plots220_222_224`, and similar). The old digitiser assigned `RG-1` through
`RG-151` by polygon order, which was not a developer plot schedule. The
production enrichment now reads the encoded IDs and retains `V3-ABBEY-n` only
as a stable outline identifier.

- 151 source polygons are present.
- 141 polygons encode one plot number and expose that number in the UI.
- 10 polygons encode three plot numbers each. They stay one shared outline,
  show all encoded labels and do not claim a single plot identity.
- `plotOutlineIndex` preserves the old vector order for audit only.

A site-plan polygon ID is evidence for the label attached to that outline; it
is not proof of a unit-level roof, garden, parking allocation or completed
property status.

## First-party type matches

| Plot label(s) | House type | Bedrooms used | Evidence |
| --- | --- | ---: | --- |
| 15 | The Pembroke | Unknown | [Abbey type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-pembroke/) |
| 18, 33, 66, 122, 170, 206 | The Stewart | 5 | [Abbey type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-stewart/) |
| 19 | The Bower | 2 | [Abbey type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-bower/) |
| 21, 76, 119 | The Wilton A | 2 | [Abbey type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-wiltona/) |
| 28, 29, 116, 121 | The Usher A | 2 | [Abbey type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-usher-a/) |
| 30, 108, 138 | The Oxford | Unknown | [Abbey type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-oxford/) |
| 60, 134 | The Myrtle | 2 | [Abbey type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-myrtle/) |
| 110, 160 | The Bromstone | 4 | [Abbey type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-bromstone/) |
| 129 | The Bower A | 2 | [Abbey type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-bowera/) |
| 61, 62, 136 | The Maple | 1 | [Abbey type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-maple/) |
| 165 | The Stewart A | 5 | [Abbey type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-stewart-a/) |
| 209 | The Dendy | 3 | [Abbey type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-dendy/) |

Every mapping is keyed by a plot label explicitly present on its publisher
page. There are 28 direct plot matches; 24 have an unambiguous bedroom count.
The Oxford page gives conflicting bedroom presentation (four-bedroom heading,
three bedrooms plus study), and The Pembroke page similarly gives a four-bed
heading but three bedrooms plus study, so these four plots remain unclassified
for bedroom filtering. Other Royal Gardens outlines remain unmapped until a
direct plot-to-type source is found. Directly matched plot records use one unit
each; this replaces prior roof-area guesses, not an official site-wide unit
schedule. The generated inventory's digitised unit estimate consequently
decreases from 196 to 172 and must not be read as a verified development total.

## Current publisher listings observed 30 December 2026

| Plot | Publisher status | Asking price | Home type |
| ---: | --- | ---: | --- |
| 18 | Available | £605,000 | The Stewart, 5 bedrooms |
| 33 | Available | £600,000 | The Stewart, 5 bedrooms |
| 29 | Available | £365,000 | The Usher A, 2 bedrooms plus study |
| 61, 62 | Available | £240,000 each | The Maple, 1 bedroom |
| 209 | Available | £400,000 | The Dendy, 3 bedrooms |

The same pages label plots 28, 66, 116, 122, 136, 170 and 206 sold. Plot-level
asking prices and statuses are dated publisher observations, not completed-sale
evidence. The two-bedroom apartment/maisonette type The Myrtle has no current
plot-specific price on its publisher page, so the requested two-bedroom-flat
price range remains unknown. Plot 29's two-bedroom-plus-study house and the
Maple one-bedroom homes are different categories and do not fill that gap.
Publisher pages can change; the application links back to each source and shows
the observation date.

## Plot 29 live listing recheck · 31 December 2026

Reopened Abbey's [The Usher A page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-usher-a/)
on 31 December. It still labels Plot 29 Available at £365,000 and describes the
type as a two-bedroom home with a study. Updated only Plot 29's sales observation
date to 31 December in the generator; no other Abbey plot statuses were refreshed
by this check. The page's search result snippet showed a conflicting stale
starting price, so the exact plot row on the opened first-party page is the
recorded evidence. This remains a two-bedroom house, not a two-bedroom flat, and
does not close the missing-flat-price task. The listed price is not an achieved
sale or tenure evidence.

## Royal Gardens two-bedroom apartment recheck · 31 December 2026

Reopened the first-party [Royal Gardens overview](https://www.abbeynewhomes.co.uk/developments/royal-gardens/)
and [The Myrtle page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-myrtle/).
The overview advertises one- and two-bedroom apartments and says homes with
two, three, four and five bedrooms are available. Its current house-type list
shows The Bower (a two-bedroom coach house) and The Usher A (a two-bedroom
house), while the Myrtle page identifies plots 60 and 134 as Sold. The overview
does not identify a currently available Myrtle plot or a plot-specific
two-bedroom apartment asking price. Therefore the general development-level
availability statement cannot populate the flat filter or its price range.
Recorded plots 60 and 134 as sold with this 31 December observation date; no
asking price was added.

## Images, dimensions and boundaries

The UI links to first-party type pages, where the publisher's representative
imagery and floor plans are available. It does not copy those images into this
repository; reuse permission is not established. The pages describe CGIs as
typical or indicative and say the site layout is indicative and subject to
change. They refer buyers to conveyance plans for plot boundaries. Therefore
these pages do not establish the model's garden polygons, external footprint
or legal parcel extent.

Room dimensions shown on a floor plan are internal room dimensions. They are
not used as external house dimensions or plot areas. The evidence found here
does not include matched unit-level internal area for the mapped plots.

## Regressions and remaining work

`tests/abbey-vector-gardens.test.mjs` verifies source plot number 29 maps to
The Usher A, vector order remains distinct, shared outlines stay grouped, and
type pages are returned as publisher links. It also checks the 11 two-bedroom
filter results and the dated asking/status evidence above. The SVG plot card
shows the sourced bedroom count for Plot 29; `tests/svg-navigation.test.mjs`
checks the card content. `npm run data:check` checks generated data remains
reproducible.

Next evidence needed: a dated plot schedule for unmatched types, conveyance or
approved landscape plans for private boundaries, plot-matched unit areas for
£/ft², and plot-level tenure/status evidence for the affordable filter.
