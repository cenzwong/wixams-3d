---
name: wixams-release
description: Use when resuming Wixams batches, rebuilding generated data, checking regressions or publishing an authorised change to GitHub Pages.
---

# Resume and publish a batch

1. Check git status -sb, git log -5 --oneline, git fetch origin main and git log --left-right --oneline HEAD...origin/main. Restored workspaces can lag behind published work. Preserve local changes and compare them to the published commits before integrating. Never assume a previous temporary script still exists.
2. Review docs/qa/alignment-batches.md and GitHub issues 3–8. Select the next unresolved street or feature. Record evidence gaps explicitly. A linked trace is a coverage indicator only.
3. Run the following sequentially from the repository root. Rebuilding writes intermediate files, so do not read them in concurrent tests.

```sh
npm run data
npm run build
npm test
git diff --stat
```

4. Review docs/qa/geometry-audit-report.md and docs/road-topology-report.md against the baseline. Verify numbered parking, shared walls, roads and walk connectivity. After staging only intended changes run git diff --cached --check and npm run data:check. Confirm outputs match and inspect git status again. Fix generation at its source.
5. When authorised, commit and push to origin main without force. If using the GitHub connector, verify staged blob hashes and the exact git write-tree hash, create a commit with the expected parent and update main conditionally. Fetch and verify the remote SHA and working tree. Check the Pages workflow for that same commit before reporting deployment.
6. Report affected plots, test counts, remaining conflicts and missing evidence. Keep unfinished issues open. Include a reproducible test and update the applicable skill if the workflow changed.

## Location navigation checks

Keep the WebGL and SVG location pickers on the shared hierarchy in
`src/data/locationNavigation.js`. Verify Whole town → Cromwell Place →
Greenway View → Tilia or Hopkins, then use browser Back and the breadcrumb.
Check the SVG fallback at 390px and desktop. Run
`tests/location-navigation.test.mjs` with the full test suite. Developer
names distinguish adjacent parcels with the same development name.

## Street walk controls

Keep the walk HUD's directional controls usable from both pointer and keyboard.
Give the HUD and movement group accessible names, make current street feedback
a polite status announcement, and retain visible keyboard focus. Verify Enter
and Space press/release behavior and Escape exit in `tests/walk.test.mjs`.
Mark physical touch and screen-reader checks as outstanding until observed on
a device.

## Home-type resources

Use `homeMediaForPlot` for both inspector and SVG cards. Match the plan,
developer, type and verified plot number together. Link to the publisher
when image reuse rights and exact elevations are unconfirmed. Run
`tests/home-media.test.mjs` and record source scope in
`docs/qa/greenway-media-evidence.md` before expanding coverage.

## Budget review

Check both map modes with the same budget fields. Exact £/ft² requires a
full-value price and sourced unit internal area. Reference areas are opt-in;
keep their source, measurement basis and estimate status visible, and mark
rate matches possible. Keep unknowns last when sorting in either direction.
Do not infer internal area from a footprint or treat a development guide as a
dwelling price. Run `tests/price-evidence.test.mjs`.

## Comparable sales

Follow `docs/qa/comparable-sales.md` before adding transactions. Match
dwelling attributes independently, deduplicate, exclude partial shares and
keep asking prices separate. Run `tests/comparable-sales.test.mjs`.

Regenerate the named-type coverage table with
`node scripts/report_home_media.mjs`. Run it with `--check` after changes.
A publisher link is not permission to embed an image.

## Shared budget links

Budget criteria use the `bf` hash parameter in both renderers. Check
reload, Back and reset after changing a limit. Reject malformed values and
unknown select options when restoring links.

The matching-plots action filters by both developer and type. Verify it in
both renderers and check Back restores the previous filters.

For Greenway registration, run `scripts/qa_greenway_registration.py` with
NumPy, SciPy and Pillow. Compare both source-sheet agreement and independent
ground controls. Reject candidates that worsen the latter.

For manually reviewed roof traces, record source-sheet pixel coordinates and
apply the registered source transform. Apply the same source trace to the
zero-nudge audit baseline. Check overlap and carriageway reports after
`npm run data`. See `docs/qa/greenway-roof-review.md`.
