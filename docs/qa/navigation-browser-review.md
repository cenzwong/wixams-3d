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

## Live 3D route check · 30 December 2026

Opened the deployed source-plans route with `dim=3d` in the cloud browser.
The app logged that Three.js could not create a WebGL context: the browser
reported `GL_VENDOR = Disabled`, `GL_RENDERER = Disabled`, and `Sandboxed =
yes`, followed by the app's “WebGL unavailable, mounting interactive 2D SVG
map fallback” warning. The route therefore displayed the 2D fallback and did
not exercise walking, camera motion, collision, or frame timing. This is a
browser capability limit, not evidence that the production WebGL path fails
in a GPU-enabled browser. Repeat the N2 walk and timing review in a browser
with WebGL enabled, then on a physical device.
