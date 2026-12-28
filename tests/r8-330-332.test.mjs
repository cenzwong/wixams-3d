import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const read = p => JSON.parse(readFileSync(p, 'utf8'));

test('R8 330–332 roofs retain their source references and numbered bays', () => {
  const plots = read('public/data/willow-grove-plots.json').plots;
  const details = read('public/data/site-details.json');
  for (const n of [330,331,332]) {
    const id = 'V2-BARRATT-' + n, plot = plots.find(p => p.id === id);
    assert.ok(plot, id);
    assert.equal(plot.geometryConfidence, 'developer_illustrative');
    assert.ok(plot.osmFootprintReference?.wayId);
    assert.equal(plot.osmBuildingId, null);
    assert.deepEqual(details.driveways.filter(p => p.plotId === id).map(p => p.bay).sort(), [1,2], id);
  }
  const a = plots.find(p => p.id === 'V2-BARRATT-330').footprint;
  const b = plots.find(p => p.id === 'V2-BARRATT-331').footprint;
  assert.equal(a.filter(p => b.some(q => q[0] === p[0] && q[1] === p[1])).length, 2);
});
