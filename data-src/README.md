# Canonical Data Inputs (`data-src/`)

This directory holds the versioned canonical inputs required to reproduce every generated dataset in `public/data/`, `scripts/developer_plans_locked.json`, and `docs/site-plan-inventory.md` from a clean checkout.

## Directory layout

- `raw/` — Gzip-compressed raw upstream extracts used by `scripts/build_data.py`:
  - `osm_tile_w.json.gz`, `osm_tile_e.json.gz` — OpenStreetMap API 0.6 extracts (© OpenStreetMap contributors, ODbL).
  - `wixams_residents_map.kml.gz` — Wixams Residents Google My Maps KML export.
  - `barratt_willow.html.gz`, `barratt_isp.json.gz` — Barratt Homes Willow Grove public snapshot (2026-12-22).
- `digitised/` — **Frozen canonical digitised vectors & locked similarity transforms** consumed by `scripts/apply_unified_layout.py`:
  - `gw_digitised.json`, `other_developers_digitised.json`, `dwh_digitised.json`
  - `tf_all_locked.json`, `tf_dwh_locked.json`, `tf_greenway_locked.json`, `tf_others_v3.json`, `tf_others_v2.json`, `tf_gw_pdf.json`
  - `gw_pdf_polys.json`, `gw_plot_centers_pdf.json`
- `MANIFEST.json` — SHA-256 checksums, byte sizes, origins, and licence notes for every committed file. Verified by `tests/provenance.test.mjs`.

## Canonical-input policy

1. **Digitised vectors are frozen inputs.** Scripts under `scripts/digitise_*.py` are optional re-digitisation tools, **not** part of the routine build or CI pipeline. They expect raw PDFs/high-resolution rasters and write verification images inside `$WIXAMS_DIGITISE_WORKDIR` (default: `data-src/work/`, gitignored).
2. Re-running `python3 scripts/regenerate_data.py` (or `npm run data`) regenerates all derived JSON/GeoJSON/Markdown outputs deterministically from `data-src/` and committed scripts (`masterplan_roads.json`, `developer_plans.json`).
3. Re-running `python3 scripts/regenerate_data.py --check` (or `npm run data:check`) regenerates into a temporary snapshot, checks semantic consistency with `scripts/compare_data.py`, restores original files, and exits non-zero on drift. GitHub Actions runs this check before deploying Pages.
4. Check third-party reuse permissions before redistributing developer brochure/site-plan derivatives stored here or in `public/site-plans/`.
