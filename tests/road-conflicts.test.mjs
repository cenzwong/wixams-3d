import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { markRoadConflicts } from '../src/data/roadConflicts.js';
import { buildPlotLayer } from '../src/scene/plotLayer.js';

test('conflicting plan footprints remain selectable without solid buildings', () => {
  const read = path => JSON.parse(readFileSync(path, 'utf8'));
  const plots = read('public/data/developer-plans.json').plots;
  const hits = read('docs/qa/geometry-audit-report.json').carriagewayHits;
  const marked = markRoadConflicts(plots, hits);
  const flags = marked.filter(p => p.roadConflict);
  assert.equal(flags.filter(p => p.parcel === 'cromwell-place-tw').length, 20);
  assert.equal(flags.length, 38);
  assert.ok(flags.some(p => p.roadConflict.includes('Fisherswood Road')));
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
