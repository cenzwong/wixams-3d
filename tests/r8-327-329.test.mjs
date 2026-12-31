import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const read = p => JSON.parse(readFileSync(p, 'utf8'));

test('R8 328 lawn clears its registered roof while 329 stays withheld at the road', () => {
  const details = read('public/data/site-details.json');
  const gardens = new Map(details.gardens.map(g => [g.id, g]));
  const plots = read('public/data/willow-grove-plots.json').plots;
  const g328 = gardens.get('GDN-R8-328');
  const g329 = gardens.get('GDN-R8-329');
  assert.equal(g328.plotId, 'V2-BARRATT-328');
  assert.equal(g328.reviewStatus, 'indicative');
  assert.equal(g328.sourceSheet, 'barratt_r8_r9.jpg');
  assert.equal(g329.plotId, 'V2-BARRATT-329');
  assert.equal(g329.reviewStatus, 'withheld');
  assert.equal(g329.conflict, 'road');
  assert.equal(g329.sourceSheet, 'barratt_r8_r9.jpg');

  const shared = g328.pts.filter(([x,y]) => g329.pts.some(([a,b]) => x === a && y === b));
  assert.equal(shared.length, 2, 'adjacent lawn divider uses the same registered endpoints');
  const roof = plots.find(p => p.id === 'V2-BARRATT-328').footprint;
  for (const point of g328.pts.slice(1, 3)) assert.ok(roof.some(q => q[0] === point[0] && q[1] === point[1]));
});
