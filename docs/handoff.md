# Wixams 3D Digital Twin — Implementation Handoff

## Engineering handoff · 30 December 2026

Resume from a clean checkout of [main](https://github.com/cenzwong/wixams-3d/tree/main). Record the SHA and check the [backlog](backlog.md) and six open issues before editing. The original brief below records design intent. Use the current QA reports for implementation status.

The aim is to let a buyer inspect a home, its garden and parking in plan view, then walk the same street in 3D. Start with one frontage at a time. Keep measured dimensions, scaled estimates and illustrative exterior details visibly distinct. Use dimensioned plans to check scale against several known spans. Internal room widths alone cannot establish an external footprint or legal boundary.

The latest full build and suite after the G2 status regression passed 258 tests at `b8bd756`. G1's Plot 102 report regeneration is deterministic. [Pages run 322](https://github.com/cenzwong/wixams-3d/actions/runs/52767006541) passed for the prior documentation update. B1 browser checks cover desktop/mobile controls, combined filters, keyboard empty results, sorting, URL Back and selected-plot navigation. SwiftShader WebGL checks also pass at both target sizes, with the deployed mobile detail/reset/walk smoke recorded in the [navigation review](qa/navigation-browser-review.md). The cloud browser session still has WebGL disabled. Physical-device walk and frame-time evidence remain outstanding.

### First change · G1 in [#3](https://github.com/cenzwong/wixams-3d/issues/3)

The [alignment report](qa/alignment-batches.md) counts 1,538 records across 15 groups, including garages. It lists 347 linked to a garden and at least one bay, 22 garden only, one parking only, 65 for shared review and 1,103 unreviewed. These are linkage counts. They do not certify the geometry or measure completed homes.

1. **Done:** Cromwell Plot 102's two numbered driveways are now reported from generated detail records, with the Taylor Wimpey Phase 1 source linked. The regression lives in `tests/alignment-evidence.test.mjs`.
2. Keep roof, garden and parking status independent. Garages 6, 27 and 30 remain ancillary; 108–116 remains one shared block serving nine units.
3. **Data check passed:** second regeneration matches. No geometry changed in the Plot 102 reporting correction. Run the build and full suite before shipping this batch.
4. Leave GDN-69, 85, 833, 842, 860, 862, 881 and 885 withheld pending source matches. The BLDG-24 to P133 match covers the roof only.

### Remaining batches in recommended order

| Work | Next action | Acceptance evidence |
| --- | --- | --- |
| G2 · [#3](https://github.com/cenzwong/wixams-3d/issues/3) | **Reviewed:** 118–123 have twelve marked spaces traced from the Taylor Wimpey sheet. Plot 117 stays unassigned. BLDG-19/34 stay unresolved because the sheet has no reliable unit schedule linking those model IDs to homes. | Obtain an approved schedule and matching plan revision for BLDG-19/34, and clearer plot-specific parking evidence for 117. Keep 101/102 garden boundary unresolved; the red line does not allocate private land. |
| G3 · [#3](https://github.com/cenzwong/wixams-3d/issues/3) | Review R8/R9 319–322. Hold 319 against OSM 1502853458 and preserve six bays for 320–322. Revisit Willow Grove 475/476 separately. | Overlay the shared fence, curved wall, rear corners, road and both 475 spaces on the source. Resolve conflicting wall descriptions from the drawing. Compare overhead and street views. Keep PV illustrative unless confirmed per plot. |
| A1 · [#4](https://github.com/cenzwong/wixams-3d/issues/4) | Obtain independent ground controls for Tilia, Hopkins and DWH 3.1. The rejected [Greenway fit](qa/greenway-registration.md) improved sheet agreement from 2.04 to 0.79 m while ground error rose from 2.16 to 4.25 m. | Report both errors and held-out controls before adopting a transform. Preserve the current placement until independently supported. |
| A2 · [#4](https://github.com/cenzwong/wixams-3d/issues/4) | **Triaged:** Station Approach's reported start/end are a closed loop sharing one coordinate, both 8.3 m from the OSM tertiary road. Treat as one possible future junction, not two dead ends. | Keep the connection unresolved pending approved kerb/phase evidence. The seven carriageway flags and 41 kerb contacts still need source-by-source review; preserve zero disconnected plan roads and access to 476. |
| N1/N2 · [#5](https://github.com/cenzwong/wixams-3d/issues/5) | Retest parcel fallback, walk substeps and the 100 ms cap. In SVG and WebGL at 390×844 and 1440×844, navigate Whole town → Cromwell → Greenway → Tilia. Try Back, reset and shared URLs. | Confirm selection and framing survive navigation. Walk from 476 past 475, test fence collisions and visibility toggles, then restore the camera. Capture frame times and device details. Physical-device performance remains unverified. |
| M1 · [#6](https://github.com/cenzwong/wixams-3d/issues/6) | Review [media evidence](qa/home-media-review-notes.md). 87 of 90 groups have publisher links. Oxford and Falkirk are ambiguous and the third exception is ancillary. | Verify both exterior and floor plan against developer and variant. Label gaps explicitly and exclude ancillary buildings from home coverage. |
| S1 · [#7](https://github.com/cenzwong/wixams-3d/issues/7) | Keep `src/data/comparable-sales.json` empty until verified full-market records are available. Add a shared-block fixture with five otherwise qualifying sales. | Require five distinct eligible dwellings within 12 months. Prove duplicate sales and shared blocks cannot manufacture a valuation. Test the positive case too. |
| B1 · [#8](https://github.com/cenzwong/wixams-3d/issues/8) | **Browser checks done:** desktop/mobile controls, clear, Back, empty-result keyboard flow, combined village/developer/site-plan/price filters, sorting and plot selection. The combined query returned 47; first-row selection opened the same plot and updated the URL. | Reconcile result counts and map pins. Generated plots still lack sourced unit-level internal areas, so exact £/ft² remains unknown unless a reference is explicitly selected. Keep the 1,106–1,117 ft² Norbury range from another site opt-in. |

### Missing plans

For [Harrowden](qa/harrowden-source-review.md), look for the decision and approved layout for Morris Homes Parcel 4.2, 187 dwellings, CB/16/04143/RM and 16/02595/MAR. The September deferral involved an incorrect red line. The November 2017 conditional resolution alone cannot establish the layout. Lakeview still needs a historical plan. Continue independent batches while these sources are outstanding.

### Verification and release

Run from the repository root after installing the project prerequisites.

```sh
npm ci
npm run data
npm test
npm run build
npm run data:check
git diff --stat
git status --short
```

Review the detailed diff, including generated files and the source manifest. For geometry edits, save before and after views at identical camera settings with source revision, scale, plot IDs and unresolved discrepancies. Record reusable procedures in `.agents/skills/wixams-plan-alignment` where relevant. Update the backlog and linked issue with results and remaining exceptions. Push reviewed changes to origin main, verify Pages for that SHA and smoke-test the [live town](https://cenzwong.github.io/wixams-3d/). Close each issue only when all its batches meet acceptance criteria.

---

## Repository and Deployment

**Primary repository:** https://github.com/cenzwong/wixams-3d

**Target website:** https://cenzwong.github.io/wixams-3d/

**Existing Norbury reference:**
- Website: https://cenzwong.github.io/web/norbury/
- Source: https://github.com/cenzwong/web/tree/main/norbury

All new Wixams development work must happen in `cenzwong/wixams-3d`.

Do not add the Wixams application to `cenzwong/web`, and do not modify the existing Norbury application unless separately required.

## Objective

Create an interactive, semi-realistic Three.js Digital Twin of Wixams, Bedfordshire.

Users should be able to:

1. Explore the entire town in 3D.
2. Navigate between villages and residential developments.
3. Select individual property plots.
4. Identify house types, developers and building footprints.
5. View planning, construction and sales statuses independently.
6. Investigate upcoming developments and historical changes.
7. Open a detailed house model where one exists, initially Norbury Plot 476.

Prioritise geographic accuracy, traceable information, smooth rendering and long-term maintainability over cinematic visual effects.

## Visual Direction

Use a **semi-realistic architectural masterplan style**.

- Natural building materials and realistic proportions.
- Simplified but recognisable roofs and exteriors.
- Soft natural lighting and plausible shadows.
- Roads, gardens, parking, landscaping and public spaces.
- Clean, restrained UI.
- Optional, clearly labelled planning and sales overlays.

Three detail levels:

**Town:** Lightweight building massing, village boundaries, infrastructure and roads.

**Development / Plot:** Higher-detail building exteriors, roof shapes, gardens, parking, plot selection and information panels.

**Individual House:** Detailed exterior/interior viewer, initially supplied by the existing Norbury website.

Do not load complete interior models at town scale.

## Technical Approach

The existing Norbury project uses Three.js, esbuild and SunCalc. Inspect it for reusable approaches, but treat it as a reference rather than a dependency.

Use Three.js in the new repository. Start with a lightweight static application deployable to GitHub Pages.

Prefer:

- GeoJSON or similar for geographic features and plot boundaries.
- JSON for development and plot metadata.
- Metres as the scene's spatial units.
- Source-backed map alignment.
- InstancedMesh, shared geometry and LOD where useful.
- Lazy loading of detailed assets.
- Relative asset paths compatible with `/wixams-3d/`.

Avoid introducing a backend, major UI framework, database or GIS engine until their need is demonstrated.

A reasonable initial layout is:

```text
wixams-3d/
├── index.html
├── src/
│   ├── main.js
│   ├── scene/
│   ├── data/
│   └── ui/
├── public/
│   └── data/
├── docs/
│   └── sources.md
├── tests/
├── package.json
└── README.md
```

Adjust this structure if the actual implementation warrants something simpler.

## Geographic Data and Accuracy

Start with official Wixams masterplans, individual developer site plans and approved Council planning drawings.

Potential references include:

- https://www.wixams.town/maps-plans/
- https://www.wixams.town/maps-plans/interactive-map/
- https://www.ordnancesurvey.co.uk/products/os-open-map-local
- https://www.openstreetmap.org/

Establish a consistent geographic coordinate system and transform it into a local metre-based Three.js scene.

Keep separate records for:

- Verified geographic footprints.
- Approximate illustrative geometry.
- Proposed or unapproved development.
- Unknown building geometry.

Do not invent house positions or dimensions to make the scene appear complete.

## Plot Information

Each plot should have a stable identifier and independently stored planning, construction and sales status.

For example:

```json
{
  "id": "willow-grove-barratt-476",
  "village": "willow-grove",
  "developer": "Barratt Homes",
  "plotNumber": "476",
  "houseType": "Norbury",
  "constructionStatus": "unknown",
  "salesStatus": "unknown",
  "sources": [],
  "lastVerified": null,
  "detailViewerUrl": "https://cenzwong.github.io/web/norbury/"
}
```

Statuses shown above are placeholders, not verified current observations.

Sales data must not be treated as construction evidence. Each status requires a timestamp and source.

Do not publish private purchase records or reservation documents.

## User Interface

Provide:

- Whole-town aerial 3D navigation.
- Village/development selector.
- Search by plot number and house type.
- Click-to-select plots.
- Hover and selected-building highlights.
- Plot information panel.
- Planning, construction and sales filters.
- Natural-colour and status-overlay modes.
- Compass and camera reset.
- Responsive desktop/mobile controls.

The first version should allow users to navigate between Town View and Willow Grove without reloading the entire application.

## Norbury Integration

Preserve the Norbury viewer in its original repository.

For the first implementation:

- Plot 476 links directly to the existing Norbury viewer.
- Provide a way to navigate back to the Wixams Explorer.
- Maintain selection and camera context where reasonably possible.

Do not copy the entire Norbury application into the new repository.

Only consider extracting shared model components or moving assets after a clear reuse requirement has been demonstrated.

## Implementation Priorities

### Phase 1 — Working Town Viewer

Implement:

- Three.js aerial scene.
- Source-grounded Wixams village regions.
- Basic roads, terrain and building massing.
- Camera controls.
- Village selection.
- A simple, polished UI.
- GitHub Pages deployment.

**Acceptance:** The viewer loads publicly, supports navigation and does not misrepresent approximate geography as verified data.

### Phase 2 — Willow Grove Plot Explorer

Prioritise the area around Plot 476.

- Import and align reliable site plans.
- Add plot-level geometry where verified.
- Implement plot selection and detail panels.
- Add independent planning, construction and sales filters.
- Integrate the Norbury viewer link.

**Acceptance:** A selected plot maps to the correct real-world location and sourced metadata.

### Phase 3 — Other Wixams Developments

Expand to:

- Lakeview
- Remaining Willow Grove parcels
- Cromwell Place
- Greenway View
- Royal Gardens
- Harrowden Green / Brook Meadows
- Future development areas

Reuse the same geographic and plot data conventions.

### Phase 4 — Optional Advanced Features

Only after the core viewer is useful:

- Historical construction timeline.
- Future development scenarios.
- Street-level navigation.
- Solar and shadow simulations.
- More detailed architectural assets.
- Deeper integration with individual house viewers.

Do not build these prematurely.

## Verification

Before completing:

- Test the production build at the GitHub Pages subpath.
- Verify that navigation, selection and filtering work.
- Ensure plot IDs are stable and unambiguous.
- Check data quality and source attribution.
- Confirm unknown information is not presented as fact.
- Measure rendering performance.
- Check desktop and mobile layouts.
- Ensure the original Norbury viewer remains unaffected.
- Document source licensing and any known geographic inaccuracies.

## Execution Instructions

1. Inspect `cenzwong/wixams-3d`.
2. Inspect the existing Norbury source only for relevant patterns.
3. Identify usable official geographic and site-plan sources.
4. Implement a minimal, visually coherent Town Viewer.
5. Add verified Willow Grove plot interactions.
6. Build, test and document the result.
7. Deploy through GitHub Pages.
8. Report completed features, test results and unresolved data gaps.

Make incremental commits and use a feature branch / pull request for review.

Do not fabricate data or expand into unrelated functionality merely to make the application look more complete.

**The deliverable is an independent, reliable Wixams 3D planning explorer with a foundation for future development, not a duplicated Norbury website.**
