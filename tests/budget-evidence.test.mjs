import test from 'node:test';
import assert from 'node:assert/strict';
import {areaEvidenceLinks,missingVillageCoverageNote,formatBudgetRate} from '../src/ui/budget.js';

test('area evidence links require unique HTTPS URLs',()=>{
  assert.deepEqual(areaEvidenceLinks(null),[]);
  assert.deepEqual(areaEvidenceLinks({sources:[
    'https://example.org/plan','javascript:alert(1)','http://example.org',
    'https://example.org/plan',null,'not a URL'
  ]}),['https://example.org/plan']);
});


test('budget filters disclose the Lakeview data gap without counting OSM buildings as homes',()=>{
  const note=missingVillageCoverageNote([{village:'v2-willow-grove'}]);
  assert.match(note,/Village 1 · Lakeview/);
  assert.match(note,/1,407 OSM building features/);
  assert.match(note,/no developer plot labels, home types or plot prices/);
  assert.equal(missingVillageCoverageNote([{village:'v1-lakeview'}]),'');
});


test('budget rates display one decimal while comparisons keep full precision',()=>{
  assert.equal(formatBudgetRate(435000/1278),'340.4');
  assert.equal(formatBudgetRate(null),'');
});
