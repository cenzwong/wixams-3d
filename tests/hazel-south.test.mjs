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
