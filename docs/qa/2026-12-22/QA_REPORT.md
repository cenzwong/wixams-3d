# Wixams 3D — Visual and Data Pipeline QA

**Review date:** 22 December 2026 (GMT)
**Website:** https://cenzwong.github.io/wixams-3d/#cv=source-plans&zone=v3-cromwell-place
**Repository:** https://github.com/cenzwong/wixams-3d
**Reference GitHub main commit:** `df54792dbae28069be7834f1e1dca8e82c3f7596`
**Deployment:** GitHub Actions run `51159600684`, completed successfully 22 December 2026 at 20:17–20:17:55 UTC.

## Scope, evidence and limitation

Reviewed two user-supplied screenshots (below), current GitHub source, site-plan inventory and published static GeoJSON/JSON. The browser interaction services were unavailable, so **I did not reproduce flicker dynamically, measure frame-rate or verify browser console output**. Motion-related mechanisms below are hypotheses supported by renderer configuration, not runtime-proven causes.

![01 — Source Plan Overlay](01_source_plans_overlay.webp)

*Figure 1: Source plans blended over roads and 3D buildings; apparent seams and geometry inconsistency. Screenshot supplied by user.*

![02 — Roads without source overlays](02_roads_without_overlay.webp)

*Figure 2: Road network shows isolated stubs and road/house inconsistencies without plan textures. Screenshot supplied by user.*

## Findings

### P0-01 — Source overlays and roads occupy near-coplanar elevations; likely flicker/shimmer

**Evidence:** [`src/scene/sitePlanLayer.js`](https://github.com/cenzwong/wixams-3d/blob/main/src/scene/sitePlanLayer.js) positions plan quads at `y = 0.225 + index * 0.015` metres, uses transparent MeshBasicMaterial with depth testing, polygonOffset and explicit renderOrder; multiple plan quads can overlap. [`src/scene/townLayer.js`](https://github.com/cenzwong/wixams-3d/blob/main/src/scene/townLayer.js) draws road types at `y = 0.23 ... 0.35` metres. [`src/scene/engine.js`](https://github.com/cenzwong/wixams-3d/blob/main/src/scene/engine.js) sets the perspective camera near/far to `1.5/9000` metres. Plan textures, road asphalt, road kerbs and other overlays can therefore be closely spaced or coplanar. At a camera-space depth of roughly 1 km, a standard 24-bit perspective depth buffer under this near/far configuration provides on the order of 4 cm depth resolution; 1.5 cm separation between overlaid quads is insufficient by itself to guarantee stable depth ordering. Rendering raster plans in 3D at oblique angles may also introduce texture aliasing. 

**Impact:** Intermittent flashes, apparent map texture bleeding, or roads alternately appearing above/below an overlay while orbiting or zooming. Screenshots alone do not prove the exact flicker mechanism.

**Fix:** Establish a deterministic plan comparison mode rather than stacking alpha quads arbitrarily in the 3D world. Prefer a north-up 2D orthographic map/overlay with one selected primary developer plan, with optional side-by-side 3D comparison or a deliberate controlled split/overlay pass. If retaining 3D overlays, consolidate the stacking policy, ensure raster planes and road meshes have non-conflicting depth behavior, reduce camera depth range where safe, avoid multiple overlapping transparent quads, and verify mipmaps/anisotropy. Do not simply disable depth testing on 3D plans: that can cause plans to draw over buildings.

**Verify:** Capture video while panning/orbiting at different camera distances in Source Site Plans; toggle texture/roads/shadows/labels separately to isolate the cause. No flicker, shimmer, disappearing roads, or layering inversions in Chrome desktop and mobile.

### P0-02 — Future road network uses independent OSM and developer polylines without a reconciled road graph

**Evidence:** `public/data/town-context.json` contains **1,375 road polyline records**: 1,315 OSM, 59 `developer_site_plan`, and 1 `masterplan_2025`. [`build_data.py`](https://github.com/cenzwong/wixams-3d/blob/main/scripts/build_data.py) appends source roads; [`townLayer.js`](https://github.com/cenzwong/wixams-3d/blob/main/src/scene/townLayer.js) renders OSM and developer roads as separate geometry groups. Aside from a few explicitly superseded OSM way IDs, there is no systematic removal of lower-priority road segments that conflict with developer-planned geometry. `makeRibbon()` independently buffers each polyline without enforcing a shared junction topology. Screenshot 2 shows road stubs and apparent breaks, though some may be legitimate private-access cul-de-sacs or unfinished roads.

**Specific ingestion concern:** 520 of the OSM records are classified simply as `service` and drawn at 3.5 m width; `classify_road()` does not preserve OSM `service=driveway` vs `parking_aisle` etc. These can appear as full-width, dead-ending streets in the future scenario.

**Fix:** Make future streets authoritative per parcel based on the approved/developer plan, keep OSM roads only where not superseded, classify driveway/parking access differently, and create one shared road graph with explicit junction/connectivity data. Georeference and reconcile adjoining parcels first. Use snapping only within justified positional tolerances, and flag larger gaps for review rather than auto-connecting them.

**Verify:** Road topology QA (named required junctions connect; no phantom/double roads); align 2D road geometry against official site plans; manual review of genuine cul-de-sacs and driveway access. Compare screenshots with and without the OSM road layer.

### P0-03 — Checked-in scene dataset is not reproducible from currently checked-in generator inputs

**Verified cross-file comparison:** The checked-in `town-context.json` contains **27 additional developer road polylines** not present in either `scripts/masterplan_roads.json` or `scripts/developer_plans.json`. Their IDs include 13 `gv-*` (Greenway View), 2 `rg-*` (Royal Gardens), 3 `tw2-*` (Taylor Wimpey), and 9 `v32-*` (Vistry). The two source inputs account for 26 developer + 1 masterplan and 6 developer roads, while the output contains 59 developer roads. These 27 extra entries may have been inserted directly into the published output or generated from an uncommitted intermediate step; their exact origin is not demonstrated by the current repository.

`build_data.py` also relies on a machine-specific default scratch path (`/Users/cenzwong/.gemini/antigravity/.../scratch`), while GitHub Actions runs `npm run build` and `npm test` without regenerating the geospatial datasets. This allows stale static files and scripts to diverge without CI failure.

**Impact:** Rerunning the documented generation pipeline can cause real-looking streets to disappear or move; the current QA baseline is not reproducible.

**Fix:** Trace each of the 27 road features back to its image/drawing and control points; store approved derivative vector features and provenance in canonical source data; make generation reproducible or require checksum/feature-ID consistency tests in CI. Do **not** simply delete the extra roads, nor assume their present positions are accurate without checking the plans.

**Verify:** Regeneration from a clean checkout produces the same road IDs and geometries, or intentionally documented version changes; automated tests fail on unexplained output drift.

### P0-04 — Local georeferencing conflict for Barratt Parcel 3.1 (2B)

**Evidence:** `docs/sources.md` and site-plan inventory report fitted raster RMSE `4.77 m`, but independent 5-point plot-pin/OSM loop check RMSE `27.18 m`. Those metrics evaluate different observations, but the discrepancy is substantial; current generated plot positions should not be treated as survey-accurate. The screenshot shows alignment irregularities around parcel boundaries, which cannot be precisely measured from a perspective screenshot alone.

**Fix:** Reconcile developer raster, plot-pin data, approved planning layouts and independent physical geographic controls. Maintain separate residuals for image GCPs and plot pins. Review drawing revisions. Only after validated alignment should nearby footprints, roads and parcel seam coordinates be snapped or replaced.

**Verify:** Independent checkpoints across entire plan, not just fit control points; overlay intersection/edge alignment checked across the seam; per-feature or per-phase uncertainty displayed.

### P1-05 — Incomplete future development model, notably Tilia/Hopkins

**Evidence:** `site-plan-inventory.json` lists 21 documents/gaps, with 3 georeferenced overlays, 2 partial, 11 catalogued without georeferencing, 3 missing and 2 superseded. `developer-plans.json` contains six conceptual **Town Centre blocks** but no residential Tilia/Hopkins/Taylor Wimpey/Abbey/Bellway plots. Greenway View's joint site plan has an entry and the map has a schematic parcel, but the residential plots themselves have not been digitised. The 13 `gv-*` road line features in the deployed dataset do not establish comprehensive, verified Greenway View site-plan geometry.

**Fix:** Finish georeferenced 2D unified site plan first. Digitise roads, plot boundaries, building footprints, parking and green spaces from current drawings with approval/revision evidence. Render the future-town 3D from that normalized geometry, not guessed per-plot boxes or stale OSM alone. Handle copyright/licensing before distributing third-party plan raster files.

**Verify:** For each development, explicit coverage metrics for plan obtained, aligned, digitised, 3D modelled; visual comparison against original drawing with documented deviations.

### P1-06 — Source Site Plan images are not shipped for live viewers

**Evidence:** `public/site-plans/` is excluded by `.gitignore`, so GitHub Pages build cannot copy local raster overlays from a clean GitHub checkout. The UI offers "Load local image...". Plans lacking `alignment.cornersXZ` cannot render as aligned quads at all. This is understandable as a copyright precaution but means Source Site Plans is not a complete default public comparison experience.

**Fix:** Verify rights to host/embed source images. If permission is not available, keep source links and local loading, but offer a persistent side-by-side or metadata-based comparison with original, properly attributed vector derivatives where legally permitted. Do not assume cross-origin images can be loaded into a WebGL texture.

### P2-07 — Source view readability

**Evidence:** Screenshot 1 layers multiple semi-transparent, highly detailed plan images, 3D roofs and roadway meshes simultaneously; Plot 476 and parcel labels obscure some of the site. Exact position checks become difficult even when data is correctly aligned.

**Fix:** Default Source Plans to 2D north-up with a single active plan and minimal 3D massing; add an explicit toggle for "Compare 3D" / "Show roads" / "Show labels" / opacity. Support side-by-side synchronized compare as a later enhancement. Preserve plot selection and camera target during switching.

## Recommended fix order

1. **Render isolation and reproducibility (P0):** get a stable Source Plans comparison mode, identify flicker by toggling layers, ensure the dataset is reproducible and explain the 27 extra road records.
2. **Road truth (P0):** establish per-parcel geometry authority, distinguish OSM driveways vs streets, remove superseded/overlapping centreline geometry, enforce required junction connectivity.
3. **Spatial validation (P0):** resolve Parcel 3.1 2B independent-check discrepancy, compare overlay vs model via 2D control points and known junctions.
4. **Future coverage (P1):** digitise and model Tilia/Hopkins Greenway View and other developer parcels from approved/developer plans.
5. **Interface polish (P2):** simplify source comparison, label visibility, mobile interactions, and performance only once geography is trustworthy.

## Reproduction checklist for browser / computer-use QA

1. Open the **Source Site Plans** deep link in desktop Chrome and record console errors, WebGL info, current camera mode, texture status, visible plan IDs, FPS and draw calls.
2. In Source Plans, pan and rotate continuously with only one Barratt overlay active. Record 10–20 seconds of screen video. Repeat with two overlapping rasters. Distinguish entire-scene flashing vs raster shimmer vs road aliasing vs label/LOD flicker.
3. Toggle (a) site-plan rasters off, (b) developer road mesh off, (c) OSM road mesh off, (d) shadows off, (e) labels off, recording which change makes the flashing stop.
4. Check **2D Orthographic**, then 3D perspective; repeat at zoom distances around 150 m, 500 m and 1,000 m. Monitor when overlays appear above/below road geometry.
5. Compare developer plan imagery to generated roads and building footprints at 10+ street junctions, including Parcel 3.1 1B/2B seam. Record pixel residuals and independent metre-based GCP residuals; perspective screenshots alone are insufficient to quantify error.
6. Inspect visually disconnected roads, marking each as intended cul-de-sac/driveway, incomplete future site-plan digitisation, projection error, or actual topology defect.
7. Regenerate data from a clean checkout, compare all IDs and coordinates against the deployed dataset, and assert no unexplained changes.
8. Run the same visual checks at a mobile viewport, with and without the Norbury iframe open.

## Acceptance gates

- No visible flicker/shimmer while orbiting/panning in Source Plans at typical desktop/mobile zoom ranges.
- 2D plan comparison uses predictable visibility and does not cover roads/buildings unexpectedly.
- Road intersections match reference drawings; double-drawn and phantom roads are absent in corrected parcels.
- All planned road segments have provenance and stable generation inputs; no unexplained 27-feature drift.
- Approved/developer site plan is the geometry source of truth for corrected parcels; OSM is fallback/reference only.
- Plot 476 and the 1B/2B seam display a verified uncertainty level and no claims of survey accuracy.
- Missing site plans are visibly reported, not filled with fabricated houses.

## Source links

- [Repository](https://github.com/cenzwong/wixams-3d)
- [townLayer.js](https://github.com/cenzwong/wixams-3d/blob/main/src/scene/townLayer.js)
- [sitePlanLayer.js](https://github.com/cenzwong/wixams-3d/blob/main/src/scene/sitePlanLayer.js)
- [engine.js](https://github.com/cenzwong/wixams-3d/blob/main/src/scene/engine.js)
- [build_data.py](https://github.com/cenzwong/wixams-3d/blob/main/scripts/build_data.py)
- [extract_developer_plans.py](https://github.com/cenzwong/wixams-3d/blob/main/scripts/extract_developer_plans.py)
- [site-plan-inventory.md](https://github.com/cenzwong/wixams-3d/blob/main/docs/site-plan-inventory.md)
- [GitHub Pages deployment](https://github.com/cenzwong/wixams-3d/actions/runs/51159600684)
