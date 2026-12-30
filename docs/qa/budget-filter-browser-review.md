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

The numbers above are browser-observed result counts, not independently
reconciled counts against map pins. Map-pin/count reconciliation remains
open.

## Area evidence

No generated plot currently carries a sourced unit-level `internalArea`. The
budget code therefore treats rate evidence as unknown unless an explicitly
selected reference range is available. The 1,106–1,117 ft² Norbury range is
other-site context; it remains visibly labelled as an unverified reference
when used. Obtain per-unit floor area and its basis/source before reporting an
exact plot-specific £/ft² value.

This review used the local build before deployment. It does not verify
physical-device behavior or screen-reader support.
