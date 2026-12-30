import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const read = p => JSON.parse(readFileSync(p, 'utf8'));

test('R8 rear lawns keep only rows with a supported local registration', () => {
  const plots = read('public/data/willow-grove-plots.json').plots;
  const details = read('public/data/site-details.json');
  for (const n of [319,320,321,322,330,331,332]) {
    const id = 'V2-BARRATT-' + n;
    const plot = plots.find(p => p.id === id);
    const garden = details.gardens.find(g => g.id === 'GDN-R8-' + n);
    assert.equal(garden.plotId, id);
    if (n <= 322) {
      assert.equal(garden.reviewStatus, 'withheld', id);
      assert.equal(garden.conflict, 'registration', id);
    } else {
      assert.equal(garden.reviewStatus, 'indicative', id + ' ' + garden.conflict);
    }
    assert.equal(garden.sourceSheet, 'barratt_r8_r9.jpg');
    for (const point of garden.pts.slice(0,2)) {
      assert.ok(plot.footprint.some(q => q[0] === point[0] && q[1] === point[1]), id);
    }
  }
});
