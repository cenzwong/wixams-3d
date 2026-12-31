# Garden review overlays

Each pair shows current candidate geometry before filtering and the geometry
published after review. These are generated comparisons, not historical
screenshots. The source sheet is embedded in each SVG. Hover over a polygon
for its record ID and review status.

| Case | Detail | Context |
| --- | --- | --- |
| Corner 476 | [Detail](corner-476-detail.svg) | [Context](corner-476-context.svg) |
| Terrace 470 | [Detail](terrace-470-detail.svg) | [Context](terrace-470-context.svg) |
| Shared block 481 | [Detail](shared-481-detail.svg) | [Context](shared-481-context.svg) |

Magenta marks roof footprints, cyan marks indicative gardens and orange marks
withheld or unverified candidates. The shared block has no published private
garden. The two zoom levels use the same source transform. Boundaries are
illustrative and do not establish legal title or surveyed dimensions.

Both renderers receive the same filtered data through `reviewedSiteDetails`
in `src/data/loader.js`. The shared outlines are shown as ground-level dashed
plot-edge marks. They do not claim a fence type or height and do not block the
walking camera. Verified buildings and water remain collision obstacles.

Regenerate after `npm run data` with `python3 scripts/qa_garden_overlays.py`.
The optional overlay generator requires Pillow.

The deployed SVG spot check for plot 118 and shared block 108–116 is recorded
in [the live renderer review](../garden-live-renderer-review.md). That check
does not establish live WebGL parity; the browser used the SVG fallback.
