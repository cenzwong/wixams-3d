# Wixams 3D Digital Twin — Implementation Handoff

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