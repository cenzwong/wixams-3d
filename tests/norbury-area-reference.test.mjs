import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {budgetMatch} from '../src/data/filters.js';
const plots = JSON.parse(readFileSync('public/data/willow-grove-plots.json', 'utf8')).plots;
test('Norbury references remain opt-in design ranges', () => {
  const matches = plots.filter(p => p.developer === 'Barratt Homes' && p.houseType === 'Norbury' && p.storeys === 3);
  assert.ok(matches.length > 1);
  for (const p of matches) {
    assert.equal(p.internalArea, undefined);
    assert.deepEqual([p.areaReference.min,p.areaReference.max,p.areaReference.unit], [1106,1117,'ft²']);
    assert.equal(p.areaReference.sources.length, 2);
    const priced = {...p,priceBasis:'listed_plot_price',price:409995};
    assert.equal(budgetMatch(priced,{maxRate:'370'}).status, 'unknown');
    assert.equal(budgetMatch(priced,{maxRate:'370',areaMode:'reference'}).status, 'possible');
  }
});
test('2B queue distinguishes parking-only and shared blocks', () => {
  const queue = readFileSync('docs/qa/alignment-batches.md','utf8');
  assert.match(queue, /· parking_only\n\n- V2-BARRATT-255/);
  assert.match(queue, /· shared_review\n\n- V2-BARRATT-31P2-10/);
});
test('Norbury footprint comparison preserves other-site references as unassigned', () => {
  const review = readFileSync('docs/qa/area-and-block-review.md','utf8');
  const model = readFileSync('src/scene/plotLayer.js','utf8');
  assert.match(model,/const W = 4\.06;/);
  assert.match(model,/const D = 9\.00;/);
  assert.match(review,/Norbury End TF \(BNORLITGE\).*4\.107 × 8\.666 m/s);
  assert.match(review,/Norbury Mid TF \(BNORLT-I\).*4\.158 × 8\.675 m/s);
  assert.match(review,/neither variant can yet be assigned to Plot 476/);
  assert.match(review,/do not alter its dimensions from\s+these references alone/);
});
