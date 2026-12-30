# Location navigation browser review

Tested the built static site with headless Chromium at 390 × 844 and
1440 × 844. WebGL used SwiftShader. Both WebGL and forced SVG were
exercised at each size.

The location picker selected Cromwell Place, Greenway View and
Tilia · Greenway View in sequence. The breadcrumb showed the village,
development and developer. Browser Back returned to Greenway View.
No page errors were observed. Indicative fences were off on initial load.

The SVG run used touch emulation at 390px. Selection was driven through
the browser automation API. Physical touch, screen-reader operation and
GPU-specific rendering remain unverified. Camera padding and label
legibility still need visual checks at the target device scale.

After the review, extent fitting was adjusted to expand camera distance
and orthographic height for portrait aspect ratios. The scale calculation
has a unit test. Physical-device framing remains to be checked.

## Live SVG review · 30 December 2026

On the deployed site at 1200 × 800, followed Whole town → Cromwell Place
→ Greenway View → Tilia. Selected Plot 52; its details panel opened with
the developer, illustrative-plan note, unknown price state and publisher
reference visible. Browser Back returned to the Tilia parcel and cleared
the plot selection. Whole Town reset returned to the town extent and
removed the selected plot from the URL. The village and development
breadcrumbs updated at each step.

This review used the SVG fallback (`fallback=svg`) in Chrome. It confirms
the live selection and history flow at this desktop size. It does not
cover WebGL, 390 × 844 or 1440 × 844 live rendering, physical touch,
screen-reader use or GPU-specific output; existing automated checks still
cover both target viewport widths.
