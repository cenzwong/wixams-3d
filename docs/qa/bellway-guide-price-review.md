# Bellway Brook Meadows guide price review

## Current source check · 31 December 2026

Bellway's current [Brook Meadows development page](https://www.bellway.co.uk/new-homes/northern-home-counties/brook-meadows)
shows one available house style: The Tailor, a three-bedroom end-terrace home
from £365,000. The official [Tailor house page](https://www.bellway.co.uk/new-homes/northern-home-counties/brook-meadows/the-tailor-3-bedroom-end-terrace-home)
is an older result and shows a £375,000 starting guide. These are publisher
guide observations, not an asking price attached to any mapped plot.

The existing The Tailor guide remains £365,000–£375,000, with
`priceBasis: house_type_guide`. Its detail card resolves the current
development-page link from the record's existing Bellway `sourceUrl`, limited
to this house type, and labels it “Publisher house-type guide” in both
renderers. The range remains visibly marked as a guide; it does not become an
exact plot price, completed sale or price-per-square-foot result. No house
geometry changed.

The older page may no longer describe an available home. Keep the range as a
rough guide across the checked published values, not a claim that a Tailor
plot is currently available at either endpoint. Recheck the named product page
before changing the range or promoting a guide to a plot listing.

## Verification

The data regression checks the source URL, guide basis and retained range.
Renderer regression checks that SVG guide links are not called listings; the
shared price-link label is used by both the SVG and WebGL detail panels.

## Browser review

The built local site was opened in Chromium at 1212 × 886 with Plot BM-1
selected. The SVG card shows the £365k–£375k guide and the “Publisher
house-type guide” link without covering the selected plot label or breaking
the card layout. The local browser session mounted the SVG fallback, so it did
not show the WebGL detail panel. GitHub Actions navigation check
[52961780830](https://github.com/cenzwong/wixams-3d/actions/runs/52961780830)
passed its 390 × 844 and 1440 × 844 SVG and SwiftShader WebGL routes. That
workflow verifies navigation and renderer startup, not the selected Tailor
card in WebGL; physical touch and screen-reader reviews remain open.
