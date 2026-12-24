import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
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
      const q = outById.get(b.id);
      if (!q) continue; // dropped cross-plan duplicate
      const delta = Math.hypot((b.x ?? 0) - (q.x ?? 0), (b.z ?? 0) - (q.z ?? 0));
      assert.ok(delta <= 0.01, `building ${b.id} (${file}) shifted by ${delta.toFixed(4)} m`);
      checked += 1;
    }
  }
  assert.ok(checked >= 550, `expected >= 550 checked digitised buildings, got ${checked}`);
});

test('Willow Grove pilot parcels (1B, 2B, DWH R6-R7, DWH R1a) have zero carriageway collisions', () => {
  const qa = readJson('docs/qa/geometry-audit-report.json');
  const byParcel = qa.carriagewayByParcel || qa.summary?.carriagewayHitsByParcel || {};
  for (const parcel of ['3-1-1b', '3-1-2b', 'dwh-willow-grove', 'dwh-r1a']) {
    assert.equal(byParcel[parcel] || 0, 0, `expected 0 carriageway collisions in ${parcel}, got ${byParcel[parcel]}`);
  }
  assert.equal(qa.summary.plot476InMainComponent, true, 'Plot 476 must connect to wider Wixams road network');
});

test('David Wilson Homes R6-R7 and R1a blocks exist, are non-proposed, and have parcel entries', () => {
  const dp = readJson('public/data/developer-plans.json');
  const r67 = dp.plots.filter((p) => p.parcel === 'dwh-willow-grove' && p.developer === 'David Wilson Homes');
  const r1a = dp.plots.filter((p) => p.parcel === 'dwh-r1a' && p.developer === 'David Wilson Homes');

  assert.ok(r67.length >= 60, `expected >= 60 DWH R6-R7 blocks, got ${r67.length}`);
  assert.ok(r1a.length >= 15, `expected >= 15 DWH R1a blocks, got ${r1a.length}`);

  for (const p of [...r67, ...r1a]) {
    assert.equal(Boolean(p.isProposed), false, `approved DWH block ${p.id} must not be flagged isProposed`);
  }

  const parcelIds = new Set(dp.parcels.map((pr) => pr.id));
  assert.ok(parcelIds.has('parcel-dwh-willow-grove'), 'missing parcel-dwh-willow-grove');
  assert.ok(parcelIds.has('parcel-dwh-r1a'), 'missing parcel-dwh-r1a');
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
    assert.ok(hits.length >= 2, `expected >= 2 hits for "${query}"`);
    assert.equal(hits[0].type, 'parcel', `first hit for "${query}" must be a parcel`);
    assert.ok(hits[0].item.developer.includes('David Wilson'), `first hit should be DWH parcel for "${query}"`);
    const firstPlotIdx = hits.findIndex((h) => h.type === 'plot');
    const lastParcelIdx = hits.reduce((acc, h, idx) => (h.type === 'parcel' ? idx : acc), -1);
    if (firstPlotIdx !== -1) {
      assert.ok(lastParcelIdx < firstPlotIdx, `all parcels must appear above plots for "${query}"`);
    }
  }
});

test('site-plan-inventory.json promotes 0231 & 0233 and injects cropUV on georeferenced overlays', () => {
  const inv = readJson('public/data/site-plan-inventory.json');
  const p0231 = inv.plans.find((p) => p.id === 'v2-dwh-willow-grove-r1a');
  const p0233 = inv.plans.find((p) => p.id === 'v2-barratt-r8r9-2021-planning');
  assert.equal(p0231?.coverageStatus, 'georeferenced_overlay');
  assert.equal(p0233?.coverageStatus, 'georeferenced_overlay');
  assert.ok(p0231.alignment.independentCheckRmseM <= 2.0);
  assert.ok(p0233.alignment.independentCheckRmseM <= 2.0);

  const cropped = inv.plans.filter(
    (p) => p.coverageStatus === 'georeferenced_overlay' && Array.isArray(p.overlayAsset?.cropUV) && p.overlayAsset.cropUV.length === 4
  );
  assert.ok(cropped.length >= 13, `expected >= 13 overlays with cropUV, got ${cropped.length}`);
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
