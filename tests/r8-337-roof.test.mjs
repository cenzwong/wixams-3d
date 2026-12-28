import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const read = p => JSON.parse(readFileSync(p, 'utf8'));
const tf = read('scripts/developer_plans_locked.json').transforms.barratt_r8_r9;
function pixel([x,z]) {
  const d = tf.a * tf.a + tf.b * tf.b;
  return [(tf.a*(x-tf.tx)+tf.b*(z-tf.ty))/d, (-tf.b*(x-tf.tx)+tf.a*(z-tf.ty))/d];
}
test('R8 plot 337 roof and numbered bays follow the sales sheet', () => {
  const plot = read('public/data/willow-grove-plots.json').plots.find(p => p.id === 'V2-BARRATT-337');
  assert.ok(plot);
  const roof = plot.footprint.map(pixel);
  assert.ok(roof.every(([x,y]) => x >= 1399.8 && x <= 1441.2 && y >= 211.8 && y <= 247.2));
  const bays = read('public/data/site-details.json').driveways.filter(p => p.plotId === plot.id);
  assert.deepEqual(bays.map(p => p.bay).sort(), [1,2]);
  for (const bay of bays) assert.ok(bay.pts.map(pixel).every(([x]) => x <= 1400.2));
  assert.ok(plot.x !== 44.21 || plot.z !== -196.8);
});

test('Willow Grove geometry counts reflect the displayed evidence', () => {
  const { plots, metadata } = read('public/data/willow-grove-plots.json');
  assert.equal(metadata.osmMatchedCount, plots.filter(p => p.geometryAccuracy === 'osm_footprint_matched').length);
  assert.equal(metadata.gcpAlignedOnlyCount, plots.filter(p => p.geometryAccuracy === 'site_plan_gcp_aligned').length);
  const plot = plots.find(p => p.id === 'V2-BARRATT-337');
  assert.equal(plot.osmBuildingId, null);
  assert.equal(plot.osmFootprintReference.wayId, 1502853468);
  assert.equal(plot.geometryConfidence, 'developer_illustrative');
});

test('Source inventory displays the same geometry counts', () => {
  const { metadata } = read('public/data/willow-grove-plots.json');
  const summary = read('public/data/sources-summary.json').datasets.barrattWillowGrove;
  for (const key of ['totalPlots', 'osmMatchedCount', 'gcpAlignedOnlyCount'])
    assert.equal(summary[key], metadata[key]);
});

test('Angled 337 lawn meets its roof and remains clear of the parking court', () => {
  const d = read('public/data/site-details.json');
  const garden = d.gardens.find(g => g.id === 'GDN-R8-337');
  assert.ok(garden);
  assert.equal(garden.reviewStatus, 'indicative', garden.conflict);
  assert.equal(garden.plotId, 'V2-BARRATT-337');
  const roof = read('public/data/willow-grove-plots.json').plots.find(p => p.id === garden.plotId);
  assert.deepEqual(garden.pts[0], roof.footprint[7]);
  assert.deepEqual(garden.pts[1], roof.footprint[6]);
  assert.deepEqual(garden.pts[2], roof.footprint[5]);
});
