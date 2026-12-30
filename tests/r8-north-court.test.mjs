import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

test('Northern R8 court links the lower 336 space to 336, not the 334 lawn', () => {
  const d = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  const bays = n => d.driveways.filter(p => p.plotId === 'V2-BARRATT-' + n);
  assert.deepEqual(bays(334).map(p => p.bay), []);
  assert.deepEqual(bays(335).map(p => p.bay).sort(), [1]);
  assert.deepEqual(bays(336).map(p => p.bay).sort(), [1, 2, 3]);
  const [a,b] = bays(336);
  assert.equal(a.pts.filter(p => b.pts.some(q => q[0] === p[0] && q[1] === p[1])).length, 2);
  assert.equal(bays(336)[2].pts.length, 4);
});
