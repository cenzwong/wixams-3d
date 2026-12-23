# Wixams 3D — Developer Site Plan Inventory & Conflict Registry

Snapshot date: **2026-12-22** | Version `1.0`

## Coverage Summary

- **Total catalogued plans / gaps:** 25
- **Georeferenced raster overlays:** 12 (committed under `public/site-plans/`)
- **Plan Coverage:** saved+georef=12, saved_only=5, url_only=4, missing=2, superseded=2
- **Model Coverage:** complete=6, partial=6, roads/parcel=2, outline=1, conceptual=1, none=9
- **Superseded OSM buildings (hidden in Future Build-out, preserved for Present Day):** 100
- **Partially georeferenced (roads / conceptual blocks):** 1
- **Catalogued, not yet georeferenced:** 8
- **Missing site plans (Priority 1 gaps):** 2
- **Superseded historic plans:** 2
- **Recorded conflicts / discrepancies:** 4

> **Source Hierarchy:** (1) Current approved detailed planning drawings → (2) Latest developer site plans → (3) Developer brochures & elevations → (4) Wixams masterplans → (5) OS / OpenStreetMap. Newer marketing plans never silently override approved planning drawings.

## Master Inventory

| Village | Developer | Phase / Drawing | Tier | Ref / Rev | Coverage | Confidence | Alignment | Source |
|---|---|---|---|---|---|---|---|---|
| Willow Grove (Village 2) | Barratt Homes / David Wilson Homes / McBains | Willow Grove Parcels R8–R9 Approved Site Layout (Barratt & DWH) | `1_approved_planning` | WIXRP-MCB-ZZ-ZZ-DR-A-0233 (D5-P4 (20/02603/MAR)) | `catalogued_not_georeferenced` | `verified_approved` | Not fitted | [Link](https://edrms.bedford.gov.uk/OpenDocument.aspx?id=E9brRnmhH7xnXvwU3rHhuQ%3d%3d&name=20+02603+MAR+V011B.pdf) |
| Willow Grove (Village 2) | Barratt Homes | Barratt Homes R8/R9 Interactive Sales Site Plan | `2_developer_site_plan` | 3dsp_wixams_r8-r9_site-may25 (May 2025 (archived 2026-12-22)) | `georeferenced_overlay` | `developer_illustrative` | RMSE 5.92 m (indep. check 5.14 m, median 4.99 m) | [Link](https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/) |
| Willow Grove (Village 2) | Barratt Homes | Barratt Homes Parcel 3.1 (1B) Site Plan | `2_developer_site_plan` | dev001355-3.1-1b (Snapshot 2026-12-22) | `georeferenced_overlay` | `developer_illustrative` | RMSE 2.78 m — *Fit-only alignment (no independent checkpoints) — treat positions as approximate.* | [Link](https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/) |
| Willow Grove (Village 2) | Barratt Homes | Barratt Homes Parcel 3.1 (2B) Site Plan | `2_developer_site_plan` | dev001355-3.1-2b (Snapshot 2026-12-22) | `georeferenced_overlay` | `developer_illustrative` | RMSE 4.77 m (indep. check 16.78 m, median 12.57 m) — *Independent check RMSE 16.78 m — positions approximate, not survey accurate.* | [Link](https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/) |
| Willow Grove (Village 2) | David Wilson Homes | David Wilson Homes — Willow Grove Parcels R6–R7 Approved Site Layout | `1_approved_planning` | WIXRP-MCB-ZZ-ZZ-DR-A-0232 (D5-P4 (archived 2026-12-22)) | `georeferenced_overlay` | `verified_approved` | RMSE 1.96 m (indep. check 3.71 m, median 1.43 m) | [Link](https://edrms.bedford.gov.uk/OpenDocument.aspx?id=8aC4w938zp7vfLUxnRgbbg%3d%3d&name=20+02603+MAR+V010B.pdf) |
| Willow Grove (Village 2) | David Wilson Homes & Barratt Homes | David Wilson & Barratt Homes — Willow Grove 2024 Approved S73 Overall (R1a–R9) | `1_approved_planning` | H7519-PL-BBC-102 (REV A (Dec 2023 / approved Jan 2024)) | `georeferenced_overlay` | `verified_approved` | RMSE 7.5 m (indep. check 11.45 m, median 11.45 m) — *Independent check RMSE 11.45 m — positions approximate, not survey accurate.* | [Link](https://edrms.bedford.gov.uk/OpenDocument.aspx?id=%2fblkFZi1%2fmwZs6PS1fBYcA%3d%3d&name=23+01616+M73+V02A..pdf) |
| Willow Grove (Village 2) | David Wilson Homes | David Wilson Homes — Willow Grove Parcel R1a Approved Site Layout | `1_approved_planning` | WIXRP-MCB-ZZ-ZZ-DR-A-0231 (D5-P4 (archived 2026-12-22)) | `catalogued_not_georeferenced` | `verified_approved` | Not fitted | [Link](https://edrms.bedford.gov.uk/OpenDocument.aspx?id=gUlHU29cw%2ftXzC1afrMi6w%3d%3d&name=20+02603+MAR+V009B.pdf) |
| Willow Grove (Village 2) | L&Q | L&Q Willow Grove Historic Brochure | `3_brochure_elevation` | 9145-LQ-Willow-Grove (2019-11) | `superseded` | `inferred_schematic` | Not fitted | [Link](https://lqhomes.com/brookview/wp-content/uploads/sites/226/2019/11/9145-LQ-Willow-Grove-brochure_LR.pdf) |
| Cromwell Place (Village 3) | Tilia Homes & Hopkins Homes | Tilia & Hopkins Homes — Greenway View (Joint Site Plan, 168 Homes) | `2_developer_site_plan` | greenway-view-site-map-clean-2 / brochures p.24–25 (Oct 2025 (archived 2026-12-22)) | `georeferenced_overlay` | `developer_illustrative` | RMSE 2.94 m (indep. check 2.16 m, median 1.26 m) | [Link](https://www.hopkinshomes.co.uk/media/kbch2doy/greenway-view-site-map-clean-2.jpg) |
| Cromwell Place (Village 3) | Tilia Homes | Tilia Homes — Greenway View Site Plan (Tilia Brochure Key) | `3_brochure_elevation` | 149600053-tilia-split-brochure p.25 (Oct 2025 (archived 2026-12-22)) | `catalogued_not_georeferenced` | `developer_illustrative` | Not fitted | [Link](https://www.tiliahomes.co.uk/media/fgrexemy/149600053-tilia-split-brouchure-web-only_organized.pdf) |
| Cromwell Place (Village 3) | Hopkins Homes | Hopkins Homes — Greenway View Site Plan (Hopkins Brochure Key) | `3_brochure_elevation` | tilia-homes-at-hopkins-brochure p.24 (Oct 2025 (archived 2026-12-22)) | `catalogued_not_georeferenced` | `developer_illustrative` | Not fitted | [Link](https://www.hopkinshomes.co.uk/media/wywe3c4k/tilia-homes-at-hopkins-brochure.pdf) |
| Cromwell Place (Village 3) | Abbey New Homes | Abbey Royal Gardens Phase 1 & 2 Vector Site Layout | `2_developer_site_plan` | 06253-03 (2021-12 (archived 2026-12-22)) | `georeferenced_overlay` | `developer_illustrative` | RMSE 5.42 m (indep. check 6.58 m, median 6.76 m) | [Link](https://www.abbeynewhomes.co.uk/wp-content/uploads/2021/12/06253-03-Abbey-Homes-Royal-Gardens-Ph1_2-SVG-1.svg) |
| Cromwell Place (Village 3) | Taylor Wimpey | Taylor Wimpey Cromwell Place Phase 1 Site Plan | `2_developer_site_plan` | Cromwell-Place-web_siteplan (Archived 2026-12-22) | `georeferenced_overlay` | `developer_illustrative` | RMSE 6.42 m (indep. check 4.11 m, median 4.0 m) | [Link](https://www.taylorwimpey.co.uk/-/twdxmedia/Images/Business-Units/South-Midlands/Sales/Cromwell-Place/Cromwell-Place-web_siteplan.jpg) |
| Cromwell Place (Village 3) | Taylor Wimpey | Taylor Wimpey Cromwell Place Phase 2 Site Plan | `2_developer_site_plan` | Cromwel-Place-Phase-2-Siteplan-WEB-(1) (Archived 2026-12-22) | `georeferenced_overlay` | `developer_illustrative` | RMSE 0.32 m (indep. check 0.6 m, median 0.55 m) | [Link](https://www.taylorwimpey.co.uk/-/twdxmedia/Images/Business-Units/South-Midlands/Sales/Cromwell-Place/Cromwel-Place-Phase-2-Siteplan-WEB-%281%29.png) |
| Cromwell Place (Village 3) | Vistry / Amplius / McBains | Parcel 3.2 North Official Plot & Postal Schedule (Vistry / Amplius) | `1_approved_planning` | BorBPC65/4/20 (a–d) (2025-11-21 (archived 2026-12-22)) | `georeferenced_overlay` | `developer_illustrative` | RMSE 13.51 m (indep. check 16.35 m, median 15.82 m) — *Independent check RMSE 16.35 m — positions approximate, not survey accurate.* | [Link](https://bedsarchivescat.bedford.gov.uk/Details/archive/110813735) |
| Harrowden Green (Village 4) | Bellway Homes | Bellway Homes Brook Meadows Official Site Plan | `2_developer_site_plan` | Brook_Meadows_Site_Plan_2026-05-01 (2026-05-01) | `georeferenced_overlay` | `developer_illustrative` | RMSE 0.84 m (indep. check 1.17 m, median 0.95 m) | [Link](https://cms.bellway.co.uk/media/resized-images/division/northern-home-counties/brook-meadows/siteplans/_huge/3213670/Brook_Meadows_Site_Plan_2026-05-01-144111_pfcj.webp) |
| Harrowden Green (Village 4) | Bellway Homes / L&Q | L&Q / Bellway Brook View Historic Phase Brochure | `3_brochure_elevation` | FC-LQ-Brook-View (2020-11) | `catalogued_not_georeferenced` | `inferred_schematic` | Not fitted | [Link](https://lqhomes.com/brookview/wp-content/uploads/sites/226/2020/11/FC-LQ-Brook-View-brochure-Low-Res.pdf) |
| Harrowden Green (Village 4) | TBD (multiple parcels) | Remaining Village 4 (Harrowden Green) Developer Site Plans | `2_developer_site_plan` | — | `missing_plan` | `missing` | Not fitted | [Link](https://www.wixams.town/maps-plans/) |
| Lakeview (Village 1) | Bloor, Careys, Lagan, Leech, Miller (Pilgrims Gate), Taylor Wimpey (Heritage Park) | Village 1 (Lakeview) Historical Developer Site Plans | `2_developer_site_plan` | Archival refs pending collection | `missing_plan` | `missing` | Not fitted | [Link](https://democracy.eastherts.gov.uk/documents/g2419/Public%20reports%20pack%2016th-Jan-2014%2019.00%20District%20Planning%20Executive%20Panel.pdf?J=1&T=10#page=132) |
| Town Centre (Proposed) | Urban&Civic (Proposed) | Wixams Town Centre Reserved Matters (DAS Parts 1–6) | `1_approved_planning` | 26/00991/REM (V23–V28) (May 2026 submission) | `georeferenced_partial` | `masterplan_conceptual` | RMSE 10.34 m — *Fit-only alignment (no independent checkpoints) — treat positions as approximate.* | [Link](https://www.wixams.town/2026/07/town-centre-open-spaces-applications-details/) |
| Station Quarter (Proposed) | Network Rail / Bedford Borough | Wixams Station Quarter (4-Platform Station Update) | `4_masterplan` | Network Rail Dec 2026 update (2026-12-18) | `catalogued_not_georeferenced` | `masterplan_conceptual` | Not fitted | [Link](https://www.networkrailmediacentre.co.uk/news/preparatory-work-starts-for-new-wixams-station) |
| Town-Wide | Urban&Civic / Stantec | Wixams 2025 Illustrative Masterplan | `4_masterplan` | Wixams-2025-Illustrative-Masterplan (2025 (uploaded 2026-06)) | `georeferenced_overlay` | `masterplan_conceptual` | RMSE 14.75 m — *Fit-only alignment (no independent checkpoints) — treat positions as approximate.* | [Link](https://www.wixams.town/wp-content/uploads/2026/06/Wixams-2025-Illustrative-Masterplan.jpeg) |
| Town-Wide | Gallagher Estates (Historic) | Wixams Masterplan Map 2016 | `4_masterplan` | Wixams-Masterplan-Map-2016 (2016) | `superseded` | `masterplan_conceptual` | Not fitted | [Link](https://www.wixams.town/wp-content/uploads/2026/06/Wixams-Masterplan-Map-2016.pdf) |
| Town-Wide | Urban&Civic / Councils | Wixams S106 Renegotiation Sports & Pitch Provision Map | `4_masterplan` | S106-Sports-Pitch-2025 (2025) | `catalogued_not_georeferenced` | `masterplan_conceptual` | Not fitted | [Link](https://www.wixams.town/wp-content/uploads/2026/06/S106-Renegotiation-Sports-and-Pitch-Provision-Map.pdf) |
| Wider Proposals | O&H / Present Made / Wates / Medbury | Wider Proposed Developments (Wixam Park/MA3, Mill View, Land South, Medbury) | `4_masterplan` | Multiple consultation documents (2026) | `catalogued_not_georeferenced` | `masterplan_conceptual` | Not fitted | [Link](https://oandh.com/wixam-park/assets/files/pdf/exhibition-boards/WIXAM_EXHIBITIONBOARDS_V7.pdf) |

## Recorded Planning vs. Marketing Conflicts & Alignment Warnings

### `conflict-r8r9-2021-vs-2025` — v2-willow-grove (Severity: **medium**, Status: `open_investigation`)
- **Plans:** `v2-barratt-r8r9-2021-planning`, `v2-barratt-r8r9-2025-sales`
- **Summary:** 2021 approved R8/R9 planning layout (WIXRP-MCB-ZZ-ZZ-DR-A-0233 Rev P4) vs 2025 Barratt sales site plan — later planning amendments have not yet been verified on the council portal. Marketing site plans must not silently override approved planning drawings.

### `conflict-31-2b-stitch-vs-loop` — v2-willow-grove (Severity: **medium**, Status: `improved_pending_survey`)
- **Plans:** `v2-barratt-31-1b-sales`, `v2-barratt-31-2b-sales`
- **Summary:** Previously flagged 2-point stitch (27.18 m check error) was re-aligned onto the validated 10-GCP transform (fit RMSE 4.77 m; 8-plot 1B ghost-house check RMSE 16.78 m). Plot 467 NW anchor still merits final verification against official council drawings.

### `conflict-masterplan-2016-vs-2025` — town-wide (Severity: **low**, Status: `superseded_documented`)
- **Plans:** `town-wixams-masterplan-2016`, `town-wixams-masterplan-2025`
- **Summary:** School and retail locations changed substantially between the 2016 historic masterplan and the 2025 illustrative masterplan; 2016 plan is retained strictly as superseded context.

### `conflict-station-2026-vs-2030` — station-quarter (Severity: **medium**, Status: `resolved_date_updated`)
- **Plans:** `sq-network-rail-2030`
- **Summary:** Older web sources cite a 2026 station opening date, conflicting with Network Rail's 18 Dec 2026 update reporting a planned 4-platform opening in 2030.
