# Wixams 3D — Future Town Explorer

Interactive, geographically aligned, semi-realistic Three.js 3D model of **Wixams, Bedfordshire**, designed for prospective homebuyers to understand the **expected completed town** — grounded in approved planning drawings and developer site plans, with transparent treatment of uncertainty.

- **Live site (GitHub Pages):** https://cenzwong.github.io/wixams-3d/
- **Repository:** https://github.com/cenzwong/wixams-3d
- **Detailed House Viewer (Plot 476 Norbury):** https://cenzwong.github.io/web/norbury/
- **Developer Site Plan Inventory & Conflicts:** [`docs/site-plan-inventory.md`](docs/site-plan-inventory.md)

## Walk around Wixams

Select a plot or centre the map, then choose **Walk**. Drag to look around. Move with WASD or the on-screen arrows. Hold Shift to run. **Plot 476** starts on Alder Street facing the pair. **Exit** or Escape returns to the map. Walking requires WebGL.

The eye height is 1.68 m on a flat model. Buildings, fences and water polygons block movement. This is a visual preview, not a pedestrian routing tool or a record of public rights of way. Window placement, planting, finishes and the two rear solar panels are illustrative. See the [alignment review](docs/qa/street-review.md).

## Key Capabilities

- **Three Conceptual Views:**
  - **Future Build-out (Default):** Combines verified built geography, aligned developer site-plan roads/plots (Barratt Willow Grove, Bellway Brook Meadows), and clearly differentiated proposed conceptual massing (`Town Centre 26/00991/REM`).
  - **Present Day:** Shows existing OpenStreetMap buildings and roads only for direct comparison.
  - **Source Site Plans:** Inspect georeferenced site-plan overlays, extent frames, transparency sliders, drawing metadata, alignment warnings, and **fade-3D-geometry comparison** (with local-file drop-in on GitHub Pages so copyrighted third-party images never need to be committed).
- **2D / 3D Camera Switching:** Seamless switch between 3D perspective orbit and North-up 2D orthographic plan view (persisted in URL hash `#dim=2d`).
- **Buyer-Centred Plot Inspection:** Selecting any plot displays **Future Surroundings** (nearest neighbouring plots with heights/distances/compass direction, nearest streets, nearby parks & proposed land), plus the **5-tier Geometry Confidence** badge (`Verified / Approved`, `Developer Illustrative`, `Masterplan Conceptual`, `Inferred / Schematic`, `Missing Data`).
- **Plot 476 · Barratt Norbury Reference:** Indicative `4.06 × 9.00 m` 3-storey exterior with driveway/garden context and seamless in-app **Norbury 3D Interior** overlay.
- **Honest Provenance & Progressive Disclosure:** Sales, planning, and construction statuses remain independent and progressively disclosed. Synthetic placeholder house rows (`row_plots`) are intentionally excluded rather than inventing unverified geometry. Zero-DoF stitches never report `0 m` error.

## Quick Start

```bash
npm install
npm run build      # builds static bundle into dist/
npm test           # runs data, inventory, projection, filter & subpath build tests
npm run dev        # watches src/ and rebuilds dist/
```

## Regenerating Data

All generated datasets in `public/data/`, `scripts/developer_plans_locked.json`, and `docs/site-plan-inventory.md` are reproducible from a clean checkout using the versioned canonical inputs under `data-src/`:

```bash
npm run data         # runs python3 scripts/regenerate_data.py (PYTHONHASHSEED=0)
npm run data:check   # snapshots outputs, regenerates, compares semantically, restores & fails on drift
```

Pipeline order: `build_data.py` → `realign_barratt_2b.py` → `apply_unified_layout.py` → `finalize_sources_summary.py` → `build_site_plan_inventory.py` → `qa_road_topology.py` (when present).

Digitised developer vectors under `data-src/digitised/` are **frozen canonical inputs** verified by SHA-256 in `data-src/MANIFEST.json` and `tests/provenance.test.mjs`. The optional `scripts/digitise_*.py` scripts are **not** run in CI; they require raw PDFs/rasters in `$WIXAMS_DIGITISE_WORKDIR` (default `data-src/work/`, gitignored).

To refresh local-only site-plan overlays under `public/site-plans/` (if needed):

```bash
python3 scripts/fetch_site_plans.py
python3 scripts/prepare_site_plan_overlays.py
```

To preview locally at the exact GitHub Pages subpath (`/wixams-3d/`):

```bash
mkdir -p /tmp/wixams-preview && ln -sfn "$(pwd)/dist" /tmp/wixams-preview/wixams-3d
python3 -m http.server 8765 --directory /tmp/wixams-preview
# open http://127.0.0.1:8765/wixams-3d/
```

## Project Structure

```text
wixams-3d/
├── index.html                  # App shell (relative ./ paths)
├── src/
│   ├── main.js                 # Boot sequence & layer wiring
│   ├── styles.css              # Responsive architectural UI styles
│   ├── data/                   # Projection, loader, 5-tier confidence, filters & search
│   ├── scene/                  # Engine (2D/3D), town, zones, plots, site plans, camera rig & labels
│   └── ui/                     # Conceptual views UI, Future Surroundings panel, inventory modal
├── public/data/                # Source-backed JSON & GeoJSON datasets (incl. site-plan-inventory.json)
├── public/site-plans/          # Local-only gitignored raster overlays (copied to dist/ if present)
├── scripts/
│   ├── build.mjs               # esbuild static bundler -> dist/
│   ├── build_data.py           # Reproducible KML + OSM + Barratt GCP alignment pipeline
│   ├── extract_developer_plans.py
│   ├── build_site_plan_inventory.py
│   ├── prepare_site_plan_overlays.py
│   └── masterplan_roads.json   # Verified GCP-aligned Barratt 3.1 & 2025 Masterplan roads
├── docs/
│   ├── site-plan-inventory.md  # Priority 1 developer plan coverage & conflict log
│   ├── sources.md              # Licensing, projection, RMSE residuals & data gaps
│   ├── handoff.md
│   ├── README_Wixams_Sources.md
│   └── wixams_source_manifest_2026-12-22.json
└── tests/                      # Node test runner suite
```

## Attribution & Data Integrity

- Base map & building footprints: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright/en) (ODbL).
- Zone boundaries: [Wixams Residents Interactive Map](https://www.wixams.town/maps-plans/interactive-map/).
- Willow Grove plot metadata: public snapshot (`2026-12-22`) from [Barratt Homes Willow Grove](https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/).
- See [`docs/sources.md`](docs/sources.md) and [`docs/site-plan-inventory.md`](docs/site-plan-inventory.md) for alignment residuals, recorded conflicts, and known gaps.
