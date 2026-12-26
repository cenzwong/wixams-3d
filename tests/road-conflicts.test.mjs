import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { markRoadConflicts } from '../src/data/roadConflicts.js';
import { buildPlotLayer } from '../src/scene/plotLayer.js';

test('conflicting plan footprints remain selectable without solid buildings', () => {
  const read = path => JSON.parse(readFileSync(path, 'utf8'));
  const plots = read('public/data/developer-plans.json').plots;
  const hits = read('docs/qa/geometry-audit-report.json').carriagewayHits;
  const all = plots.concat(read('public/data/willow-grove-plots.json').plots);
  assert.ok(hits.length <= 24);
  assert.deepEqual(markRoadConflicts(all, hits).filter(p => p.roadConflict).map(p => p.id).sort(),
    hits.map(h => h.id).sort());
  const parcels = ['cromwell-place-tw','barratt-31-ph1-approved','barratt-31-ph2-approved'];
  assert.ok(!hits.some(h => parcels.includes(h.parcel)));
  // Exercise the fallback with a simulated regression on each plan.
  const simulated = parcels.map((parcel,i) => ({
    id: plots.find(p => p.parcel === parcel).id, parcel,
    source: i ? 'developer_site_plan' : 'osm',
    roadId: [null, 'wg31b-hazel-road', 'wg32b-middle-cross'][i],
    roadName: ['Fisherswood Road', 'Hazel Road', null][i],
  }));
  const marked = markRoadConflicts(plots, simulated);
  const flags = marked.filter(p => p.roadConflict);
  assert.equal(flags.length, 3);
  assert.ok(flags.some(p => p.roadConflict.includes('Hazel Road')));
  const layer = buildPlotLayer(flags);
  layer.setVisualMode('natural');
  for (const p of flags) {
    const { bodyMesh, roofMesh } = layer.entries.get(p.id);
    assert.equal(roofMesh, null);
    assert.ok(layer.pickables.includes(bodyMesh));
    assert.ok(bodyMesh.material.opacity < 0.5);
    bodyMesh.geometry.computeBoundingBox();
    assert.ok(bodyMesh.geometry.boundingBox.max.y < 0.5);
  }
  assert.equal(marked.find(p => p.id === "V3-TW2-BLDG-5").roadConflict, undefined);
  assert.ok(plots.every(p => !p.roadConflict));
});

test('476 preserves buff brick and keeps speculative PV opt-in across mode changes', () => {
  const {plots} = JSON.parse(readFileSync('public/data/willow-grove-plots.json', 'utf8'));
  const id = 'V2-BARRATT-476';
  const layer = buildPlotLayer(plots.filter(p => p.id === id || p.id === 'V2-BARRATT-475'));
  const {bodyMesh} = layer.entries.get(id);
  const panels = bodyMesh.parent.children.filter(m => m.name === 'indicative-pv');
  assert.equal(panels.length, 2);
  assert.ok(panels.every(m => !m.visible));
  layer.setSolarPreview(true);
  layer.setVisualMode('natural');
  assert.ok(panels.every(m => m.visible));
  layer.setSolarPreview(false);
  layer.setVisualMode('developer');
  assert.ok(panels.every(m => !m.visible));
  assert.equal(bodyMesh.material.color.getHex(), 0xdec28e);
  assert.ok(bodyMesh.material.map);
});
