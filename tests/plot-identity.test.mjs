import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

const plots = path => JSON.parse(readFileSync(path,'utf8')).plots;
test('interactive plot IDs are unique across both map data sets',()=>{
  const all=[...plots('public/data/willow-grove-plots.json'),
    ...plots('public/data/developer-plans.json')];
  const seen=new Set();
  for(const plot of all) {
    assert.ok(plot.id,'Missing plot ID');
    assert.ok(!seen.has(plot.id),'Duplicate plot ID '+plot.id);
    seen.add(plot.id);
  }
});

test('the two TW2-36 roofs retain separate building identities',()=>{
  const all=plots('public/data/developer-plans.json');
  const a=all.find(p=>p.id==='V3-TW2-BLDG-36');
  const b=all.find(p=>p.id==='V3-TW2-BLDG-36-part2');
  assert.ok(a && b);
  assert.equal(a.plotNumber,b.plotNumber);
  assert.equal(a.sitePlanId,b.sitePlanId);
  assert.equal(a.propertyType,'Apartments');
  assert.equal(b.propertyType,'Apartments');
  assert.ok(Math.hypot(a.x-b.x,a.z-b.z)>5,'Separate roofs must remain spatially distinct');
});
