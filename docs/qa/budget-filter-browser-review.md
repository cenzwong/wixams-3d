# Budget filter browser review

Local built app reviewed in headless Chromium with SwiftShader at 1440 × 844
and 390 × 844. WebGL mounted at both sizes. The Budget & results disclosure
was visible as an independent top-level explorer section, without opening Plot
Filters. No browser page errors occurred.

## Filter and history checks

- Set maximum price to £500,000: the status showed 1,538 records and 1,098
  records with insufficient evidence before budget limits. The result list
  rendered 30 rows and its Show more control.
- Set maximum price per area to £400/ft²: 347 records matched and 1,098 had
  insufficient evidence. The controls did not fill unknown area with a guessed
  value.
- Clear budget filters reset numeric limits and returned the URL to its
  unfiltered state.
- On desktop, changing maximum price and then maximum rate updated the `bf`
  URL state. Browser Back restored the max-price-only state and cleared the
  max-rate control.
- Keyboard opened the Budget & results disclosure, set a £1 maximum price,
  and advanced focus with Tab. The result state read “No matches” with zero
  result buttons and no page errors.
- Combined village, developer, site-plan and £500,000 maximum-price filters
  produced 47 Willow Grove / Barratt Parcel 3.1 Phase 1 records. The lowest
  price sorted first (Plot 292, £269,637). The first page showed 30 rows plus
  Show more; selecting Plot 292 opened its details and set
  `plot=V2-BARRATT-31B-292` in the URL.

## Bedroom and affordable classification · 30 December 2026

The mapped dataset contains 73 records explicitly marked affordable. None of
those 73 has a recorded bedroom count, and none of the 1,538 plotted records
has a tenure value. These missing fields are not filled from roof appearance
or generic house labels.

Combined “Marked affordable” and “2 bedrooms” filtering reports zero matched
homes and separately says that 73 records lack a recorded bedroom count. This
prevents the empty result from implying that no two-bedroom affordable homes
exist. SVG checks at 1440 × 900 and 390 × 844 and desktop SwiftShader WebGL at
1440 × 900 report the same result. SVG displays zero matching plot polygons;
WebGL’s shared filter count also reports zero. The missing-data status remains
visible beneath the budget summary while scrolling. No page errors occurred.
See the [SVG](affordable-bedroom-map-svg-1440.png) and
[WebGL](affordable-bedroom-map-webgl-1440.png) screenshots.

## Area evidence

No generated plot currently carries a sourced unit-level `internalArea`. The
budget code therefore treats rate evidence as unknown unless an explicitly
selected reference range is available. The 1,106–1,117 ft² Norbury range is
other-site context; it remains visibly labelled as an unverified reference
when used. Obtain per-unit floor area and its basis/source before reporting an
exact plot-specific £/ft² value.

### DWH Moreton reference filter · 1 January 2027

At 390 × 844 in Chromium SVG fallback, the Plot 165 card showed its £835,000
asking price and the 2,361 ft² same-type reference with the other-development
caveat. Filtering to the DWH Parcel 3.1 Phase 2 Moreton records at a maximum
£400/ft² returned no matches with area evidence set to `verified`. Switching
to `reference` returned exactly Plot 165 as a possible match at £353.7/ft²;
its expandable evidence listed all three sources and retained the other-site
warning. The unit area stayed unset.

At 1440 × 844 in SwiftShader WebGL, the Plot 165 detail card showed the same
reference caveat and all three links, with no browser page errors. The source
plan WebGL route does not expose the budget panel, so the interactive filter
check was run on the SVG fallback. These local browser checks do not establish
physical-device behavior or screen-reader support. After Pages run [576](https://github.com/cenzwong/wixams-3d/actions/runs/53065777271)
deployed successfully, the same Chromium check passed against the live Pages
URL at both viewports; the mobile reference filter and desktop card rendered
with no page errors.

![Plot 165 reference area card in mobile SVG](dwh-moreton-card-svg-390.png)

![Plot 165 reference-area budget filter in mobile SVG](dwh-moreton-budget-svg-390.png)

![Plot 165 reference area card in desktop WebGL](dwh-moreton-card-webgl-1440.png)

This review used a local build. It does not verify physical-device behavior
or screen-reader support. WebGL’s combined bedroom query was checked at the
desktop viewport; the mobile combined-query check used the SVG fallback.
