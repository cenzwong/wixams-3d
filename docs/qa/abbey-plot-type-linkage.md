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
| 21, 76, 119 | The Wilton A | 2 | [Abbey type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-wiltona/) |
| 29 | The Usher A | 2 | [Abbey type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-usher-a/) |
| 60, 134 | The Myrtle | 2 | [Abbey type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-myrtle/) |
| 108, 138 | The Oxford | Unknown | [Abbey type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-oxford/) |
| 129 | The Bower A | 2 | [Abbey type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-bowera/) |
| 165 | The Stewart A | 5 | [Abbey type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-stewart-a/) |
| 209 | The Dendy | 3 | [Abbey type page](https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-dendy/) |

Every mapping is keyed by a plot label explicitly present on its publisher
page. The Oxford page gives conflicting bedroom presentation, so bedroom
filtering leaves it unclassified. Other Royal Gardens types remain unmapped
until a direct plot-to-type source is found.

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
does not include matched unit-level internal area for the 11 mapped plots.
Prices and availability are dynamic and not imported as property facts.

## Regressions and remaining work

`tests/abbey-vector-gardens.test.mjs` verifies source plot number 29 maps to
The Usher A, vector order remains distinct (outline index 122), shared outlines
stay grouped, and type pages are returned as publisher links. The SVG plot card
shows the sourced bedroom count for Plot 29; `tests/svg-navigation.test.mjs`
checks the card content. `npm run data:check` checks that generated data remains
reproducible.

Next evidence needed: a dated plot schedule for unmatched types, conveyance or
approved landscape plans for private boundaries, plot-matched unit areas for
£/ft², and plot-level tenure/status evidence for the affordable filter.
