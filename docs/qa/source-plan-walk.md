# Returning to a source plan after a walk

Chromium 156 on Linux, headless SwiftShader. The browser test injects access
to the existing camera and walking controller into its local bundle only.
It starts in 2D with a selected plot, advances the camera animation, then
uses the Walk action and simulated Shift plus sideways movement in 100 ms
steps. Escape should restore the URL including the plot and source view,
orthographic projection matrix, position, zoom, controls target and focus on
Walk. The first run exposed a focus failure because the UI was still hidden
during focus restoration.

## Reproduction

Build with npm run build and serve dist on localhost port 4173. Install
Playwright locally if needed. Run from the repository root in another shell.

```sh
mkdir -p /tmp/wixams-review
export QA_DIR=/tmp/wixams-review
export CHROMIUM=/usr/bin/chromium
node scripts/check-navigation-browser.mjs
node scripts/check-walk-browser.mjs
```

The navigation check uses 390 × 844 and 1440 × 844. It selects Cromwell,
Greenway and Tilia, steps back and forward, reloads, resets to town and goes
back. Mobile uses emulated taps for controls and desktop uses Enter for reset.
Picker changes are scripted. The original 390 px WebGL panel began at y=351
and obscured the centre at y=422. The revised scrollable card reserves space
above it for the map target.

## Walk observations

The 960 × 600 viewport used a 0.5 pixel ratio. Each row covers six sampled
positions. Frame intervals come from requestAnimationFrame during capture.
Concurrent browser work and screenshot overhead affect these intervals.
They cannot establish hardware frame rates or the effect of toggling edges.

| Route | Indicative edges | Intervals | Median ms | Longest ms |
| --- | --- | ---: | ---: | ---: |
| Alder Street 476 past 475 | Off | 35 | 750 | 1733 |
| Alder Street 476 past 475 | On | 36 | 1183 | 3033 |
| Cromwell 118 toward 123 | Off | 34 | 1983 | 5066 |
| Cromwell 118 toward 123 | On | 30 | 1417 | 3667 |

All four walks restored the tested state. The Alder Street camera moved
from (-131.19, 369.99) to (-130.41, 365.56). Cromwell moved from
(-367.27, -321.61) to (-350.32, -358.40). Each pair followed identical
coordinates with edges off and on. The [sample clip](walk-samples.mp4)
plays six frames per run in table order at two samples per second.
Roofs and doors remained visible as the camera passed the rows. The
frontage views do not show every rear edge or test a crossing. Continuous
motion, physical GPU timings, touch and spoken feedback still need review.

[Portrait result](tilia-portrait.jpg) shows both Greenway labels above
the details panel, now starting at approximately y=479.

## Stepped walk recheck · 31 December 2026

With the built application at code commit `55dac5e`, ran
`scripts/check-walk-browser.mjs` in Chromium 156 with WebGL enabled through
SwiftShader. The test used 960 × 600 at 0.5 device scale. Starting from
`V2-BARRATT-476`, it generated six stepped camera positions toward
`V2-BARRATT-475`; starting from `V3-TW1-P118`, it generated six positions
toward `V3-TW1-P123`. Each route ran once with indicative edges off and once
on. Before each walk, the test captured the URL, selected plot, overhead mode,
camera zoom, position, controls target and projection matrix. Escape restored
that exact snapshot and focus to Walk, with no page errors.

The script moves in discrete 100 ms simulation steps and captures screenshots
between steps. This is a reproducible stepped-input and return-state check,
not continuous user walking. It does not assert fence collision, wall
clearance, crossings, road flicker or device frame rate. Garden edges are
hidden on walk entry, so the off/on runs do not establish that an edge blocks
or permits passage. Continue to require a GPU-enabled continuous walk and
physical-device review for those checks.

| Route | Edges | Samples | Median interval | Longest interval |
| --- | --- | ---: | ---: | ---: |
| Alder Street, Plot 476 toward 475 | Off | 35 | 733.4 ms | 1,549.9 ms |
| Alder Street, Plot 476 toward 475 | On | 34 | 783.2 ms | 1,666.6 ms |
| Cromwell, Plot 118 toward 123 | Off | 35 | 749.9 ms | 1,866.6 ms |
| Cromwell, Plot 118 toward 123 | On | 33 | 799.9 ms | 1,633.2 ms |

Intervals were sampled while the browser automation advanced the camera and
captured screenshots. Screenshot and automation overhead dominate these
values; they are not hardware performance measurements. The map captures show
both edge states and selected plot cards. Final stepped street views show the
two tested routes:

| Route evidence | Overhead, edges off | Overhead, edges on | Street sample |
| --- | --- | --- | --- |
| Plot 476 → 475 | [capture](walk-swiftshader-2026-12-31/V2-BARRATT-476-false-map.png) | [capture](walk-swiftshader-2026-12-31/V2-BARRATT-476-true-map.png) | [sample 6](walk-swiftshader-2026-12-31/V2-BARRATT-476-true-5.png) |
| Plot 118 → 123 | [capture](walk-swiftshader-2026-12-31/V3-TW1-P118-false-map.png) | [capture](walk-swiftshader-2026-12-31/V3-TW1-P118-true-map.png) | [sample 6](walk-swiftshader-2026-12-31/V3-TW1-P118-true-5.png) |
