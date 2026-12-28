import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

test('Magnolia Way 235 has two distinct bays beside the 234 court', () => {
  const data = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  const bays = n => data.driveways.filter(p => p.plotId === 'V2-BARRATT-' + n);
  const a = bays(235), b = bays(234);
  assert.deepEqual(a.map(p => p.bay).sort(), [1, 2]);
  assert.deepEqual(b.map(p => p.bay).sort(), [1, 2]);
  for (const p of a) {
    assert.equal(p.sitePlanId, 'v2-barratt-r8r9-2025-sales');
    assert.equal(p.pts.length, 4);
  }
  const divider = a[0].pts.filter(p => a[1].pts.some(q => q[0] === p[0] && q[1] === p[1]));
  assert.equal(divider.length, 2);
});
