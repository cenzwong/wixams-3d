# Live garden-edge renderer review · 31 December 2026

## Deployed SVG observations

Opened the deployed source-plans route in Cloud Chrome at approximately
1200 × 864. With Taylor Wimpey · Cromwell Place selected, turned on
**Indicative plot edges** for plot 118. The edge marks appeared and the URL
recorded `fences=1`. Selecting the shared `108–116` block showed no
per-unit private garden outlines. The nearby individually mapped homes kept
their own edge marks. No plot or garden geometry was changed.

The route remained the interactive SVG fallback. Opening the same route with
`dim=3d` still showed the 2D fallback in this browser, so this observation does
not verify live WebGL parity, street-view visibility, fence collision or GPU
rendering. The session was not saved as a screenshot artifact; use the
generated source overlays and automated regression below as the retained
evidence.

## Automated and artifact coverage

[`garden-overlays/`](garden-overlays/README.md) contains source-backed
context/detail pairs for corner 476, terrace 470 and shared block 481.
[`tests/garden-review.test.mjs`](../../tests/garden-review.test.mjs) checks
that each pair contains both candidate and published layers, that both map
interfaces opt in to the same indicative edge layer, and that those low edge
marks do not enter the walking obstacle test. This covers the artifact
presence and data/collision contract; it is not a browser comparison of two
live renderers.

| Check | Result | Remaining limit |
| --- | --- | --- |
| Plot 118 toggle and URL state | Passed in deployed SVG | No live WebGL in this browser |
| Shared block 108–116 garden display | No per-unit edges displayed | Does not establish a legal shared boundary |
| Context/detail source overlays | Available for corner, terrace and shared block | Not captured from a live WebGL renderer |
| Indicative edge collision contract | Automated test confirms edges are not walking obstacles | Physical/WebGL route and crossings still need device review |

## R8 official-record access check

ChatGPT Search on 31 December 2026 found the council's official guidance for
finding planning records and condition-discharge decisions, but no official
case page, decision notice or plan for `CB/26/02261/DOC`. Opening the exact
record URL through Search returned “not accessible”. The official council
guidance says condition-discharge details are available through its planning
register and describes a paid check service at £139.46 when the record cannot
be found. See the [planning register instructions](https://www.centralbedfordshire.gov.uk/planning-and-building/view-and-comment-planning-applications)
and [condition-discharge instructions](https://www.centralbedfordshire.gov.uk/planning-and-building/planning-conditions/check-if-planning-conditions-have-been-discharged).

This narrows the blocker to council-side access or the paid lookup; the search
result and third-party index are not approval evidence. No payment or council
contact was made. Keep the decision, approved drawing schedule and R8 plot
crosswalk unverified, and leave the garden/parking geometry unchanged. The
record keys and related-case separation remain in the [R8 retrieval review](r8-council-record-review.md).
