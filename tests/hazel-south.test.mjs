import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const details = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
const plots = JSON.parse(readFileSync('public/data/willow-grove-plots.json', 'utf8')).plots;
test('Hazel Road 406–407 lawns share their rear walls', () => {
  for (const n of [406,407,408,409]) {
    const p = plots.find(p => p.id === 'V2-BARRATT-' + n);
    const g = details.gardens.find(g => g.id === 'GDN-1B-' + n);
    assert.equal(g.reviewStatus, 'indicative');
    assert.deepEqual(g.pts.slice(0,2), p.footprint.slice(0,2));
  }
});
test('Hazel Road 407–409 retain separate tandem spaces', () => {
  for (const n of [406,407,408,409]) {
    const bays = details.driveways.filter(b => b.plotId === 'V2-BARRATT-' + n && b.bay)
      .sort((a,b) => a.bay-b.bay);
    assert.deepEqual(bays.map(b => b.bay), [1,2]);
    if (n === 406) continue; // Separate courts beside plot 402.
    assert.deepEqual(bays[0].pts[2], bays[1].pts[1]);
    assert.deepEqual(bays[0].pts[3], bays[1].pts[0]);
  }
});

test('Hazel Road 475–476 keep the curved corner, paired bays and shared garden edge', () => {
  const p475 = plots.find(p => p.id === 'V2-BARRATT-475');
  const p476 = plots.find(p => p.id === 'V2-BARRATT-476');
  const g475 = details.gardens.find(g => g.id === 'GDN-1B-475');
  const g476 = details.gardens.find(g => g.id === 'GDN-1B-476');
  assert.equal(g475.reviewStatus, 'indicative');
  assert.equal(g476.reviewStatus, 'indicative');
  assert.deepEqual(g476.pts[0], p475.footprint[1]);
  assert.deepEqual(g476.pts[1], p476.footprint[1]);
  assert.ok(g475.pts.length >= 8, '475 retains the multi-vertex curved corner');
  const edge = (a, b) => [a, b].map(p => p.map(v => Number(v.toFixed(2))).join(',')).sort().join('|');
  const edges475 = new Set(g475.pts.map((p, i) => edge(p, g475.pts[(i + 1) % g475.pts.length])));
  const common = g476.pts.map((p, i) => edge(p, g476.pts[(i + 1) % g476.pts.length]))
    .filter(e => edges475.has(e));
  assert.equal(common.length, 1, '475 and 476 reuse their shared fence edge');
  const bays = details.driveways.filter(b => b.plotId === p475.id && b.bay)
    .sort((a, b) => a.bay - b.bay);
  assert.deepEqual(bays.map(b => b.bay), [1, 2]);
  assert.deepEqual(bays[0].pts[2], bays[1].pts[1]);
  assert.deepEqual(bays[0].pts[3], bays[1].pts[0]);
});
