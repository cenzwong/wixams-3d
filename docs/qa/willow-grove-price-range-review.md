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
