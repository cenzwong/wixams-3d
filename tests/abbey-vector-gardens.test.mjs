import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const read = p => JSON.parse(readFileSync(p, 'utf8'));

test('Abbey vector lawns retain unique house links and source review status', () => {
  const details = read('public/data/site-details.json');
  const plots = read('public/data/developer-plans.json').plots;
  const gardens = details.gardens.filter(g => g.id.startsWith('GDN-ABBEY-'));
  assert.ok(gardens.length > 0);
  assert.equal(new Set(gardens.map(g => g.plotId)).size, gardens.length);
  for (const g of gardens) {
    assert.equal(g.sourceSheet, 'abbey_royal_gardens_ph1_2.svg');
    assert.equal(g.revision, '06253-03');
    assert.equal(plots.find(p => p.id === g.plotId)?.propertyType, 'House');
  }
  assert.equal(gardens.find(g => g.plotId === 'V3-ABBEY-50')?.reviewStatus, 'indicative');
  assert.equal(gardens.find(g => g.plotId === 'V3-ABBEY-65')?.reviewStatus, 'indicative');
});
