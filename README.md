# Wixams 3D Digital Twin

Interactive, semi-realistic Three.js 3D Digital Twin and planning explorer for **Wixams, Bedfordshire**.

- **Live site (GitHub Pages):** https://cenzwong.github.io/wixams-3d/
- **Repository:** https://github.com/cenzwong/wixams-3d
- **Detailed House Viewer (Plot 476 Norbury):** https://cenzwong.github.io/web/norbury/

## What's Included

- **Town Viewer (Phase 1):** Lightweight Three.js architectural masterplan rendering 4,291+ real OpenStreetMap building footprints (merged into < 12 draw calls with pitched residential roof relief), high-contrast road hierarchy (OSM + Barratt Parcel 3.1 site-plan + 2025 Illustrative Masterplan roads with kerbs and centrelines), Midland Main Line railway, lakes, greenways, instanced woodland/park trees, and SunCalc-driven June daylight shadows.
- **Source-Grounded Zones:** Village 1–4 boundaries, Town Centre (`26/00991/REM`, marked *Proposed / Not built*), Station Quarter (planned 2030 opening), wider proposed schemes (dashed outlines), and toggleable Bedford Borough / Central Bedfordshire council boundary.
- **Willow Grove Plot Explorer (Phase 2):** 341 aligned Barratt Homes plots across `R8/R9`, `Parcel 3.1 (1B)`, and `Parcel 3.1 (2B)` with:
  - Click-to-select & hover highlight + tooltip.
  - Strictly **independent Planning, Construction, Sales, and Geometry Accuracy** overlays & filters.
  - Unified search by plot number, house type, village/zone, or street name.
  - **Plot 476 · Norbury** hero model with exact `4.06 × 9.00 m` 3-storey exterior, driveway/garden context, and seamless in-app **Norbury 3D Interior** overlay (preserves Wixams camera & selection on return, plus standalone link).
- **Traceable Provenance:** In-app *Sources & Accuracy* modal featuring ODbL attribution, GCP alignment residuals, known data gaps, and all 71 curated research sources.
- **Subpath-Safe Static Build:** Uses relative `./` paths for seamless hosting under `/wixams-3d/`.

## Quick Start

```bash
npm install
npm run build      # builds static bundle into dist/
npm test           # runs data, projection, filter, and subpath build tests
npm run dev        # watches src/ and rebuilds dist/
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
│   ├── data/                   # Projection, parallel loader, independent filters & search
│   ├── scene/                  # Three.js engine, town, zones, plots, camera rig & labels
│   └── ui/                     # App UI, plot/zone inspector, sources & accuracy modal
├── public/data/                # Compact source-backed JSON & GeoJSON datasets
├── scripts/
│   ├── build.mjs               # esbuild static bundler -> dist/
│   ├── build_data.py           # Reproducible KML + OSM + Barratt GCP alignment pipeline
│   └── masterplan_roads.json   # Digitized Barratt 3.1 & 2025 Masterplan roads/open space
├── docs/
│   ├── sources.md              # Licensing, projection, RMSE residuals & data gaps
│   ├── handoff.md              # Implementation handoff notes
│   ├── README_Wixams_Sources.md
│   └── wixams_source_manifest_2026-12-22.json
├── tests/                      # Node test runner suite
└── .github/workflows/deploy-pages.yml
```

## Attribution & Data Integrity

- Base map & building footprints: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright/en) (ODbL).
- Zone boundaries: [Wixams Residents Interactive Map](https://www.wixams.town/maps-plans/interactive-map/).
- Willow Grove plot metadata: public snapshot (`2026-12-22`) from [Barratt Homes Willow Grove](https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/).
- See [`docs/sources.md`](docs/sources.md) for alignment residuals and known gaps.
