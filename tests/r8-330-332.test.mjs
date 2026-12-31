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

test('R8 330–332 keep only the six source-labelled bays and preserve withheld 319', () => {
  const details = read('public/data/site-details.json');
  for (const n of [330,331,332]) {
    const id = 'V2-BARRATT-' + n;
    const bays = details.driveways.filter(p => p.plotId === id && p.bay != null)
      .sort((a,b) => a.bay - b.bay);
    assert.deepEqual(bays.map(p => p.bay), [1,2], id);
    assert.ok(bays.every(p => p.pts.length === 4), id + ' quadrilaterals');
  }
  assert.equal(details.driveways.filter(p => p.plotId === 'V2-BARRATT-319' && p.bay != null).length, 0);

  for (const n of [330,331,332]) {
    const garden = details.gardens.find(g => g.id === 'GDN-R8-' + n);
    assert.ok(garden, 'explicit R8 lawn ' + n);
    assert.equal(garden.sourceSheet, 'barratt_r8_r9.jpg');
    assert.equal(garden.reviewStatus, 'indicative');
    assert.equal(garden.pts.length, 4);
  }
});
