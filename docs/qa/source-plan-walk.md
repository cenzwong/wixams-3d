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
