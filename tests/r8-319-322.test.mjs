import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const read = p => JSON.parse(readFileSync(p, 'utf8'));

test('R8 319–322 roofs retain their source references and numbered bays', () => {
  const plots = read('public/data/willow-grove-plots.json').plots;
  const details = read('public/data/site-details.json');
  const context = read('public/data/town-context.json');
  const detachedGarage = context.buildings.find(p => p.id === 1502853458);
  assert.equal(detachedGarage?.k, 'garage');
  for (const n of [319,320,321,322]) {
    const id = 'V2-BARRATT-' + n, plot = plots.find(p => p.id === id);
    assert.ok(plot, id);
    assert.equal(plot.geometryConfidence, 'developer_illustrative');
    assert.ok(plot.osmFootprintReference?.wayId);
    assert.equal(plot.osmBuildingId, null);
    assert.deepEqual(details.driveways.filter(p => p.plotId === id).map(p => p.bay).sort(), n === 319 ? [] : [1,2], id);
    if (n === 319) assert.notEqual(plot.osmFootprintReference.wayId, detachedGarage.id);
  }
  const a = plots.find(p => p.id === 'V2-BARRATT-321').footprint;
  const b = plots.find(p => p.id === 'V2-BARRATT-322').footprint;
  assert.equal(a.filter(p => b.some(q => q[0] === p[0] && q[1] === p[1])).length, 2);
});


test('R8 319–322 candidate gardens stay hidden until local sales-plan registration is checked', () => {
  const details = read('public/data/site-details.json');
  for (const n of [319, 320, 321, 322]) {
    const garden = details.gardens.find(g => g.id === `GDN-R8-${n}`);
    assert.ok(garden, `keeps candidate for ${n}`);
    assert.equal(garden.reviewStatus, 'withheld', `${n} garden is not shown`);
    assert.equal(garden.conflict, 'registration', `${n} registration reason`);
  }
});
