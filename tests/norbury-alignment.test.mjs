import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const read = p => JSON.parse(readFileSync(p, 'utf8'));
test('1B paired gardens touch rear walls and share a boundary', () => {
  const plots = read('public/data/willow-grove-plots.json').plots;
  const gardens = read('public/data/site-details.json').gardens;
  const pair = ['475','476'].map(n => {
    const id = 'V2-BARRATT-' + n;
    const p = plots.find(p => p.id === id);
    const gs = gardens.filter(g => g.plotId === id);
    assert.equal(gs.length, 1);
    assert.deepEqual(gs[0].pts.slice(0,2), p.footprint.slice(0,2));
    assert.ok(gs[0].areaM2 > 25 && gs[0].areaM2 < 40);
    return gs[0];
  });
  const shared = pair[0].pts.filter(p => pair[1].pts.some(q => Math.hypot(p[0]-q[0],p[1]-q[1]) < 0.04));
  assert.equal(shared.length, 2);
});
