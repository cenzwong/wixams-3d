import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { latLonToScene, sceneToLatLon } from '../src/data/projection.js';
import { filterPlots, searchAll, CONFIDENCE_STYLES } from '../src/data/filters.js';

const __dirname = dirname(fileURLToPath(import.meta.url));
const root = join(__dirname, '..');
const readJson = (rel) => JSON.parse(readFileSync(join(root, rel), 'utf8'));

const VALID_CONF = new Set(Object.keys(CONFIDENCE_STYLES));
const VALID_TIERS = new Set([
  '1_approved_planning',
  '2_developer_site_plan',
  '3_brochure_elevation',
  '4_masterplan',
  '5_osm_os',
]);
const VALID_COVERAGE = new Set([
  'georeferenced_overlay',
  'georeferenced_partial',
  'catalogued_not_georeferenced',
  'missing_plan',
  'superseded',
]);

test('projection round-trips within 0.01 m across Wixams', () => {
  const samples = [
    [52.0853, -0.4718],
    [52.082172, -0.473786],
    [52.0965, -0.459],
    [52.075, -0.488],
  ];
  for (const [lat, lon] of samples) {
    const { x, z } = latLonToScene(lat, lon);
    const back = sceneToLatLon(x, z);
    assert.ok(Math.abs(back.lat - lat) * 111268 < 0.01);
    assert.ok(Math.abs(back.lon - lon) * 68400 < 0.01);
  }
});

test('willow-grove-plots.json has unique IDs, honest 3-1-2b alignment, and 5-tier confidence', () => {
  const data = readJson('public/data/willow-grove-plots.json');
  assert.ok(data.plots.length >= 300, 'expected >= 300 Willow Grove plots');

  const ids = new Set();
  for (const p of data.plots) {
    assert.ok(p.id && typeof p.id === 'string');
    assert.ok(!ids.has(p.id), `duplicate plot ID: ${p.id}`);
    ids.add(p.id);
    assert.ok(p.lat >= 52.07 && p.lat <= 52.10, `lat out of bounds for ${p.id}: ${p.lat}`);
    assert.ok(p.lon >= -0.49 && p.lon <= -0.45, `lon out of bounds for ${p.id}: ${p.lon}`);
    assert.ok(Array.isArray(p.sources) && p.sources.length >= 1, `missing sources for ${p.id}`);
    assert.ok(VALID_CONF.has(p.geometryConfidence), `invalid geometryConfidence for ${p.id}: ${p.geometryConfidence}`);
    if (p.geometryAccuracy === 'site_plan_gcp_aligned') {
      assert.equal(p.constructionStatus, 'unknown', `${p.id} must not infer construction from sales`);
    }
  }

  const p476 = data.plots.find((p) => p.id === 'V2-BARRATT-476');
  assert.ok(p476, 'Plot 476 must exist with exact ID V2-BARRATT-476');
  assert.equal(p476.houseType, 'Norbury');
  assert.equal(p476.constructionStatus, 'unknown');
  assert.equal(p476.salesStatus, 'reserved');
  assert.equal(p476.geometryConfidence, 'developer_illustrative');
  assert.equal(p476.detailViewerUrl, 'https://cenzwong.github.io/web/norbury/');

  assert.ok(data.metadata.alignments['r8-r9'].rmseM < 5);
  assert.ok(data.metadata.alignments['3-1-1b'].rmseM < 6);
  // Zero-DoF stitch MUST NOT report rmseM === 0
  assert.notEqual(data.metadata.alignments['3-1-2b'].rmseM, 0, '3-1-2b zero-DoF stitch must not report 0 m RMSE');
  assert.ok(data.metadata.alignments['3-1-2b'].independentCheckRmseM > 10);
  assert.ok(data.metadata.alignments['3-1-2b'].alignmentWarning);
});

test('town-zones.geojson includes villages and explicitly flags proposed zones', () => {
  const zones = readJson('public/data/town-zones.geojson');
  const byId = new Map(zones.features.map((f) => [f.properties.id, f.properties]));
  for (const id of ['v1-lakeview', 'v2-willow-grove', 'v3-cromwell-place', 'v4-harrowden-green', 'town-centre', 'station-quarter']) {
    assert.ok(byId.has(id), `missing zone ${id}`);
  }
  assert.equal(byId.get('town-centre').isProposed, true);
  assert.equal(byId.get('station-quarter').isProposed, true);
  assert.equal(byId.get('land-south-of-wixams').isProposed, true);
});

test('independent filtering and search work accurately', () => {
  const plots = readJson('public/data/willow-grove-plots.json').plots;
  const zones = readJson('public/data/town-zones.geojson');

  const reservedUnverified = filterPlots(plots, { sales: 'reserved', construction: 'unknown' });
  assert.ok(reservedUnverified.some((p) => p.id === 'V2-BARRATT-476'));
  assert.ok(reservedUnverified.every((p) => p.salesStatus === 'reserved' && p.constructionStatus === 'unknown'));

  const verifiedOnly = filterPlots(plots, { confidence: 'verified_approved' });
  assert.ok(verifiedOnly.length > 0 && verifiedOnly.every((p) => p.geometryConfidence === 'verified_approved'));

  const hits476 = searchAll('476', plots, zones);
  assert.equal(hits476[0].type, 'plot');
  assert.equal(hits476[0].item.id, 'V2-BARRATT-476');

  const hitsNorbury = searchAll('norbury', plots, zones);
  assert.ok(hitsNorbury.some((h) => h.item.id === 'V2-BARRATT-476'));
});

test('town-context.json includes tagged OSM, developer site-plan, and masterplan 2025 roads', () => {
  const ctx = readJson('public/data/town-context.json');
  const plots = readJson('public/data/willow-grove-plots.json').plots;
  const validSources = new Set(['osm', 'developer_site_plan', 'masterplan_2025']);

  assert.ok(ctx.roads.length >= 1340, 'expected >= 1340 total road segments');
  for (const r of ctx.roads) {
    assert.ok(validSources.has(r.source), `invalid road source: ${r.source}`);
  }

  for (const requiredName of ['Hazel Road', 'Alder Street', 'Larch Drive']) {
    assert.ok(
      ctx.roads.some((r) => r.source === 'developer_site_plan' && r.name === requiredName),
      `missing developer_site_plan road: ${requiredName}`
    );
  }
  assert.ok(ctx.roads.some((r) => r.source === 'masterplan_2025'));

  for (const pn of ['470', '471', '472', '473', '474']) {
    const p = plots.find((x) => x.parcel === '3-1-1b' && x.plotNumber === pn);
    assert.ok(p, `missing plot ${pn} in 3-1-1b`);
    const brg = p.orientationDeg;
    assert.ok(brg <= 40 || brg >= 340, `Plot ${pn} bearing ${brg}° should face NNE toward Hazel Road`);
  }
});

test('developer-plans.json has NO synthetic row_plots or OSM-* fabrications', () => {
  const dp = readJson('public/data/developer-plans.json');
  assert.equal(dp.plots.length, 6, 'expected ONLY the 6 proposed Town Centre conceptual blocks');
  assert.equal(dp.parcels.length, 6, 'expected 6 honest developer parcel outlines');

  for (const p of dp.plots) {
    assert.equal(p.village, 'town-centre');
    assert.equal(p.planningStatus, 'proposed');
    assert.equal(p.constructionStatus, 'planned');
    assert.equal(p.geometryConfidence, 'masterplan_conceptual');
    assert.ok(!String(p.plotNumber).startsWith('OSM-'), `synthetic OSM plot found: ${p.id}`);
  }
  for (const parcel of dp.parcels) {
    assert.ok(VALID_CONF.has(parcel.geometryConfidence), `invalid parcel confidence: ${parcel.id}`);
    assert.ok(parcel.sitePlanId, `missing sitePlanId for parcel ${parcel.id}`);
  }
});

test('site-plan-inventory.json covers all Wixams areas with valid enums and conflicts', () => {
  const inv = readJson('public/data/site-plan-inventory.json');
  assert.ok(inv.plans.length >= 18, 'expected comprehensive site plan inventory');
  assert.ok(inv.conflicts.length >= 3, 'expected documented conflicts');

  const villages = new Set(inv.plans.map((p) => p.village));
  for (const v of ['v1-lakeview', 'v2-willow-grove', 'v3-cromwell-place', 'v4-harrowden-green', 'town-centre', 'station-quarter', 'town-wide']) {
    assert.ok(villages.has(v), `inventory missing village/area: ${v}`);
  }

  for (const p of inv.plans) {
    assert.ok(VALID_TIERS.has(p.sourceTier), `invalid sourceTier for ${p.id}: ${p.sourceTier}`);
    assert.ok(VALID_CONF.has(p.geometryConfidence), `invalid geometryConfidence for ${p.id}: ${p.geometryConfidence}`);
    assert.ok(VALID_COVERAGE.has(p.coverageStatus), `invalid coverageStatus for ${p.id}: ${p.coverageStatus}`);
    assert.ok(p.url && p.url.startsWith('http'), `missing valid URL for ${p.id}`);
    if (p.coverageStatus === 'georeferenced_overlay') {
      assert.ok(Array.isArray(p.alignment?.cornersXZ) && p.alignment.cornersXZ.length === 4, `missing cornersXZ for ${p.id}`);
    }
  }
});
