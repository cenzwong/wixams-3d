import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { searchAll } from '../src/data/filters.js';

const __dirname = dirname(fileURLToPath(import.meta.url));
const root = join(__dirname, '..');
const readJson = (rel) => JSON.parse(readFileSync(join(root, rel), 'utf8'));

test('zero-nudge invariant: digitised raw buildings match developer-plans.json within 0.01 m', () => {
  const dp = readJson('public/data/developer-plans.json');
  const qa = readJson('docs/qa/geometry-audit-report.json');
  assert.equal(qa.summary.zeroNudgeMaxDeltaM, 0, 'QA auditor must report 0.0 m max displacement');
  assert.equal(qa.summary.zeroNudgeDisplaced, 0, 'zero digitised buildings may be shifted >2 cm');

  const outById = new Map(dp.plots.map((p) => [p.id, p]));
  const digDir = join(root, 'data-src', 'digitised');
  let checked = 0;
  for (const file of readdirSync(digDir)) {
    if (!file.endsWith('_digitised.json')) continue;
    const raw = JSON.parse(readFileSync(join(digDir, file), 'utf8'));
    for (const b of raw.buildings || []) {
      // These six roofs use reviewed Tilia source-sheet traces instead of the
      // older joint-sheet matches. Their exact transform is tested separately.
      if (file === 'gw_digitised.json' && (b.id === 'GV-APT-156-163' ||
          /^V3-GW-TILIA-(78|80|81|82|83|84|151|152|153|154|155)$/.test(b.id))) continue;
      if (file === 'other_developers_digitised.json' && /^V3-TW2-BLDG-(13|14|27|31|33|36)$/.test(b.id)) continue;
      if (file === 'other_developers_digitised.json' && b.id === 'V4-BM-BLDG-3') continue;
      if (file === 'dwh_digitised.json' &&
          (['V2-DWH-31P2-30','V2-DWH-31P2-34'].includes(b.id) ||
           Object.hasOwn(readJson('data-src/digitised/parcel31_ph2_reviewed_roofs.json').roofs,b.id))) continue;
      const q = outById.get(b.id);
      if (!q) continue; // dropped cross-plan duplicate
      const delta = Math.hypot((b.x ?? 0) - (q.x ?? 0), (b.z ?? 0) - (q.z ?? 0));
      assert.ok(delta <= 0.01, `building ${b.id} (${file}) shifted by ${delta.toFixed(4)} m`);
      checked += 1;
    }
  }
  assert.ok(checked >= 550, `expected >= 550 checked digitised buildings, got ${checked}`);
});

test('Willow Grove pilot parcels (1B, 2B, DWH R6-R7, DWH R1a, DWH 3.1 Ph2) have zero carriageway collisions', () => {
  const qa = readJson('docs/qa/geometry-audit-report.json');
  const byParcel = qa.carriagewayByParcel || qa.summary?.carriagewayHitsByParcel || {};
  for (const parcel of ['3-1-1b', '3-1-2b', 'dwh-willow-grove', 'dwh-r1a', 'dwh-31-ph2']) {
    assert.equal(byParcel[parcel] || 0, 0, `expected 0 carriageway collisions in ${parcel}, got ${byParcel[parcel]}`);
  }
  assert.ok((byParcel['dwh-31-ph1'] || 0) <= 7, `expected <= 7 honest wg31b edge collisions in dwh-31-ph1, got ${byParcel['dwh-31-ph1']}`);
  assert.equal(qa.summary.plot476InMainComponent, true, 'Plot 476 must connect to wider Wixams road network');
});

test('David Wilson Homes R6-R7, R1a, and Parcel 3.1 Ph 1/2 blocks exist, are non-proposed, and have parcel entries', () => {
  const dp = readJson('public/data/developer-plans.json');
  const r67 = dp.plots.filter((p) => p.parcel === 'dwh-willow-grove' && p.developer === 'David Wilson Homes');
  const r1a = dp.plots.filter((p) => p.parcel === 'dwh-r1a' && p.developer === 'David Wilson Homes');
  const p31 = dp.plots.filter((p) => (p.parcel === 'dwh-31-ph1' || p.parcel === 'dwh-31-ph2') && p.developer === 'David Wilson Homes');
  const p31Units = p31.reduce((sum, p) => sum + (p.unitCount || 1), 0);

  assert.ok(r67.length >= 60, `expected >= 60 DWH R6-R7 blocks, got ${r67.length}`);
  assert.ok(r1a.length >= 15, `expected >= 15 DWH R1a blocks, got ${r1a.length}`);
  assert.ok(r67.length + r1a.length >= 200, `expected >= 200 combined DWH R6-R7 + R1a buildings (planned + built OSM), got ${r67.length + r1a.length}`);
  assert.ok(p31.length >= 140, `expected >= 140 DWH Parcel 3.1 Ph 1 & 2 buildings, got ${p31.length}`);
  assert.ok(p31Units >= 180, `expected >= 180 DWH Parcel 3.1 estimated units, got ${p31Units}`);

  for (const p of [...r67, ...r1a, ...p31]) {
    assert.equal(Boolean(p.isProposed), false, `approved DWH block ${p.id} must not be flagged isProposed`);
  }

  const parcelIds = new Set(dp.parcels.map((pr) => pr.id));
  assert.ok(parcelIds.has('parcel-dwh-willow-grove'), 'missing parcel-dwh-willow-grove');
  assert.ok(parcelIds.has('parcel-dwh-r1a'), 'missing parcel-dwh-r1a');
  assert.ok(parcelIds.has('parcel-dwh-31'), 'missing parcel-dwh-31');
});

test('plotLayer visibility logic keeps approved planned DWH blocks visible when conceptual massing is off', () => {
  const src = readFileSync(join(root, 'src/scene/plotLayer.js'), 'utf8');
  assert.match(src, /const vis = isSel \|\| !e\.isProposed \|\| conceptualVisible;/);
  assert.match(src, /setConceptualVisible\s*\(/);
  assert.doesNotMatch(src, /!e\.isPlanned\s*\|\|\s*plannedVisible/);
  assert.doesNotMatch(src, /plannedVisible\s*\|\|\s*!e\.isPlanned/);
});

test('searchAll ranks David Wilson / DWH parcels above individual plots', () => {
  const wg = readJson('public/data/willow-grove-plots.json').plots;
  const dp = readJson('public/data/developer-plans.json');
  const zones = readJson('public/data/town-zones.geojson');
  const allPlots = [...wg, ...dp.plots];

  for (const query of ['David Wilson', 'DWH']) {
    const hits = searchAll(query, allPlots, zones, [], dp.parcels);
    assert.ok(hits.length >= 3, `expected >= 3 hits for "${query}"`);
    assert.equal(hits[0].type, 'parcel', `first hit for "${query}" must be a parcel`);
    assert.ok(hits[0].item.developer.includes('David Wilson'), `first hit should be DWH parcel for "${query}"`);
    assert.ok(hits.some((h) => h.type === 'parcel' && h.item.id === 'parcel-dwh-31'), `searchAll("${query}") must include parcel-dwh-31`);
    const firstPlotIdx = hits.findIndex((h) => h.type === 'plot');
    const lastParcelIdx = hits.reduce((acc, h, idx) => (h.type === 'parcel' ? idx : acc), -1);
    if (firstPlotIdx !== -1) {
      assert.ok(lastParcelIdx < firstPlotIdx, `all parcels must appear above plots for "${query}"`);
    }
  }
});

test('site-plan-inventory.json promotes 0231 & 0233, adds CBC Parcel 3.1 + live DWH retail plans + Town Centre block plan, and injects cropUV', () => {
  const inv = readJson('public/data/site-plan-inventory.json');
  const p0231 = inv.plans.find((p) => p.id === 'v2-dwh-willow-grove-r1a');
  const p0233 = inv.plans.find((p) => p.id === 'v2-barratt-r8r9-2021-planning');
  const p31Ph1 = inv.plans.find((p) => p.id === 'v2-dwh-barratt-parcel31-ph1');
  const p31Ph2 = inv.plans.find((p) => p.id === 'v2-dwh-barratt-parcel31-ph2');
  const pDwh31 = inv.plans.find((p) => p.id === 'v2-dwh-31-1d-sales');
  const pDwhR7 = inv.plans.find((p) => p.id === 'v2-dwh-r7-sales');
  const pDwh2D = inv.plans.find((p) => p.id === 'v2-dwh-31-2d-sales');
  const pDwhOverall = inv.plans.find((p) => p.id === 'v2-dwh-overall-nov25');
  const pTc = inv.plans.find((p) => p.id === 'tc-urban-civic-26-00991-rem');

  assert.equal(p0231?.coverageStatus, 'georeferenced_overlay');
  assert.equal(p0233?.coverageStatus, 'georeferenced_overlay');
  assert.ok(p0231.alignment.independentCheckRmseM <= 2.0);
  assert.ok(p0233.alignment.independentCheckRmseM <= 2.0);

  assert.equal(p31Ph1?.coverageStatus, 'georeferenced_overlay');
  assert.ok(p31Ph1.alignment.independentCheckRmseM <= 2.0);
  assert.equal(p31Ph2?.coverageStatus, 'georeferenced_overlay');
  assert.ok(p31Ph2.alignment.independentCheckRmseM <= 2.5);
  assert.equal(pDwh31?.coverageStatus, 'georeferenced_overlay');
  assert.equal(pDwhR7?.coverageStatus, 'georeferenced_overlay');
  assert.equal(pDwh2D?.coverageStatus, 'georeferenced_overlay');
  assert.equal(pDwhOverall?.coverageStatus, 'catalogued_not_georeferenced');
  assert.equal(pTc?.coverageStatus, 'georeferenced_overlay');
  assert.equal(pTc?.overlayAsset?.localPath, './site-plans/town_centre_block_plan_2026.jpg');

  const cropped = inv.plans.filter(
    (p) => p.coverageStatus === 'georeferenced_overlay' && Array.isArray(p.overlayAsset?.cropUV) && p.overlayAsset.cropUV.length === 4
  );
  assert.ok(cropped.length >= 19, `expected >= 19 overlays with cropUV, got ${cropped.length}`);
});

test('Harrowden Parcel 4.2 drawing schedule stays catalogued without geometry',()=>{
  const inv=readJson('public/data/site-plan-inventory.json');
  const plan=inv.plans.find(p=>p.id==='v4-morris-parcel42-2017-planning');
  assert.ok(plan);
  assert.equal(plan.coverageStatus,'catalogued_not_georeferenced');
  assert.equal(plan.geometryConfidence,'missing');
  assert.equal(plan.plotDigitisationStatus,'not_digitised');
  assert.match(plan.revision,/PL01 Rev U/);
  assert.match(plan.revision,/M2756\.01 Rev F/);
  assert.match(plan.revision,/M2756\.02 Rev F/);
  assert.equal(plan.alignment.rmseM,null);
  assert.match(plan.alignment.warning,/does not provide the plan sheets/);
  assert.equal(plan.overlayAsset,undefined);
});

test('Greenway View preserves exact 168 residential units and Plot 476 keeps core metadata', () => {
  const dp = readJson('public/data/developer-plans.json');
  const wg = readJson('public/data/willow-grove-plots.json');
  assert.equal(dp.metadata.countsByPlan['v3-tilia-hopkins-greenway-view-2025']?.units, 168);

  const p476 = wg.plots.find((p) => p.id === 'V2-BARRATT-476');
  assert.ok(p476);
  assert.equal(p476.price, 409995);
  assert.equal(p476.detailViewerUrl, 'https://cenzwong.github.io/web/norbury/');
});

test('searchAll ranks separated Tilia and Hopkins Greenway View parcels first', () => {
  const wg = readJson('public/data/willow-grove-plots.json').plots;
  const dp = readJson('public/data/developer-plans.json');
  const zones = readJson('public/data/town-zones.geojson');
  const allPlots = [...wg, ...dp.plots];

  const tiliaHits = searchAll('Tilia', allPlots, zones, [], dp.parcels);
  assert.equal(tiliaHits[0].type, 'parcel');
  assert.equal(tiliaHits[0].item.id, 'parcel-tilia-greenway-view');

  const hopkinsHits = searchAll('Hopkins', allPlots, zones, [], dp.parcels);
  assert.equal(hopkinsHits[0].type, 'parcel');
  assert.equal(hopkinsHits[0].item.id, 'parcel-hopkins-greenway-view');
});

test('Willow Grove brochure site plans (pages 20, 21, 22) are committed, georeferenced, and cropped', () => {
  const inv = readJson('public/data/site-plan-inventory.json');
  const ids = [
    'v2-barratt-willow-grove-lakeside-sales',
    'v2-barratt-willow-grove-tawny-sales',
    'v2-dwh-31-1d-brochure-p22',
  ];
  for (const id of ids) {
    const plan = inv.plans.find((p) => p.id === id);
    assert.ok(plan, `missing brochure plan ${id}`);
    assert.equal(plan.coverageStatus, 'georeferenced_overlay', `${id} must be georeferenced_overlay`);
    assert.ok(
      Array.isArray(plan.overlayAsset?.cropUV) && plan.overlayAsset.cropUV.length === 4,
      `${id} missing 4-element cropUV`
    );
    assert.ok(
      typeof plan.alignment?.independentCheckRmseM === 'number' && plan.alignment.independentCheckRmseM <= 4.0,
      `${id} check RMSE too high: ${plan.alignment?.independentCheckRmseM}`
    );
    const rel = plan.overlayAsset.localPath.replace(/^\.\//, '');
    assert.ok(existsSync(join(root, 'public', rel)), `missing committed asset: public/${rel}`);
  }
});

test('Urban&Civic V13 exhibition boards, 8 EDRMS Tier-1 approved layouts (P1–P8), and V3.3 verification are integrated', () => {
  const inv = readJson('public/data/site-plan-inventory.json');
  const dp = readJson('public/data/developer-plans.json');

  // V13 Masterplan & Town Centre georeferenced; OS5 & OS8 saved reference sheets
  for (const id of ['town-uc-exhibition-v13-2026', 'tc-uc-exhibition-v13-2026']) {
    const p = inv.plans.find((x) => x.id === id);
    assert.ok(p, `missing V13 plan ${id}`);
    assert.equal(p.coverageStatus, 'georeferenced_overlay');
    assert.ok(Array.isArray(p.overlayAsset?.cropUV) && p.overlayAsset.cropUV.length === 4);
    assert.ok(existsSync(join(root, 'public', p.overlayAsset.localPath.replace(/^\.\//, ''))));
  }
  const tcV13 = inv.plans.find((x) => x.id === 'tc-uc-exhibition-v13-2026');
  assert.ok(tcV13.alignment.independentCheckRmseM <= 2.5, `V13 TC check RMSE too high: ${tcV13.alignment.independentCheckRmseM}`);

  for (const id of ['v3-uc-os5-landscape-v13-2026', 'v3-uc-os8-landscape-v13-2026']) {
    const p = inv.plans.find((x) => x.id === id);
    assert.ok(p, `missing V13 landscape ref ${id}`);
    assert.equal(p.planCoverage, 'saved_not_georeferenced');
    assert.ok(existsSync(join(root, 'public', p.overlayAsset.localPath.replace(/^\.\//, ''))));
  }

  // All 8 EDRMS Tier-1 approved layouts (P1–P8)
  const edrmsIds = [
    'v3-abbey-parcel34-2022-planning',
    'v3-taylor-wimpey-parcel35-2022-planning',
    'v4-bellway-parcel4-2024-planning',
    'v4-bellway-parcel45-2019-planning',
    'v2-barratt-r5r6-2020-planning',
    'v2-bdw-r2-2018-planning',
    'v2-bdw-r3r4-2017-planning',
    'v2-bdw-r10-2018-planning',
  ];
  for (const id of edrmsIds) {
    const p = inv.plans.find((x) => x.id === id);
    assert.ok(p, `missing EDRMS plan ${id}`);
    assert.equal(p.sourceTier, '1_approved_planning', `${id} must be Tier 1`);
    assert.equal(p.geometryConfidence, 'verified_approved', `${id} must be verified_approved`);
    assert.equal(p.coverageStatus, 'georeferenced_overlay', `${id} must be georeferenced_overlay`);
    assert.ok(Array.isArray(p.overlayAsset?.cropUV) && p.overlayAsset.cropUV.length === 4, `${id} missing cropUV`);
    assert.ok(
      typeof p.alignment?.independentCheckRmseM === 'number' && p.alignment.independentCheckRmseM <= 2.0,
      `${id} check RMSE too high: ${p.alignment?.independentCheckRmseM}`
    );
    assert.ok(existsSync(join(root, 'public', p.overlayAsset.localPath.replace(/^\.\//, ''))));
  }

  // Miller Pilgrims Gate brochure catalogued honestly
  const miller = inv.plans.find((x) => x.id === 'v1-miller-pilgrims-gate-brochure');
  assert.ok(miller && miller.coverageStatus === 'catalogued_not_georeferenced');

  // V3.3 verified unallocated housing (NOT U-shaped 4FE school 23/00201/MAR) with zero plots inside
  const v33 = dp.parcels.find((x) => x.id === 'parcel-unallocated-v33');
  assert.ok(v33);
  assert.equal(v33.isProposed, true);
  assert.equal(v33.geometryConfidence, 'masterplan_conceptual');
  assert.match(v33.note, /23\/00201\/MAR/);
  assert.match(v33.note, /V13/);
});

test('all planned vehicular roads connect to the wider Wixams network and 3D roofs/dormers are correctly oriented', () => {
  const qa = readJson('docs/qa/geometry-audit-report.json');
  assert.equal(qa.summary.disconnectedPlanRoads, 0, 'all planned vehicular roads must connect to the wider Wixams network');

  const plotLayerSrc = readFileSync(join(root, 'src/scene/plotLayer.js'), 'utf8');
  const townLayerSrc = readFileSync(join(root, 'src/scene/townLayer.js'), 'utf8');
  const detailSrc = readFileSync(join(root, 'src/scene/buildingDetails.js'), 'utf8');

  assert.match(plotLayerSrc, /function normalizeCcwXZ\s*\(/, 'plotLayer.js must normalize footprint winding via normalizeCcwXZ');
  assert.match(townLayerSrc, /function normalizeCcwXZ\s*\(/, 'townLayer.js must normalize footprint winding via normalizeCcwXZ');
  assert.match(detailSrc, /const dx = e\.mx - e\.nx \*/, 'buildingDetails.js must recess dormers inward into the roof slope');
});
