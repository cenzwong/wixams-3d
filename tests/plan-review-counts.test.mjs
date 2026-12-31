import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { planReviewCounts } from '../src/data/planReviewCounts.js';

test('review flags count each affected plan once per roof pair',()=>{
  const counts=planReviewCounts({
    carriagewayHits:[{id:'a',sitePlanId:'one'},{id:'b'},{id:'unknown'}],
    buildingOverlaps:{topGenuine:[{a:'a',b:'b'},{a:'b',b:'c'}]}
  },[{id:'a',sitePlanId:'one'},{id:'b',sitePlanId:'one'},{id:'c',sitePlanId:'two'}]);
  assert.deepEqual(counts.get('one'),{roads:2,roofs:2});
  assert.deepEqual(counts.get('two'),{roads:0,roofs:1});
  assert.equal(counts.size,2);
});
test('published audit exposes outstanding plan review flags',()=>{
  const audit=JSON.parse(readFileSync('docs/qa/geometry-audit-report.json','utf8'));
  const plots=['willow-grove-plots','developer-plans'].flatMap(name=>
    JSON.parse(readFileSync('public/data/'+name+'.json','utf8')).plots);
  const counts=planReviewCounts(audit,plots);
  assert.equal(counts.get('v3-abbey-royal-gardens-svg')?.roads ?? 0, 0);
  assert.ok([...counts.values()].some(c=>c.roads>0));
  assert.ok([...counts.values()].some(c=>c.roofs>0));
});
