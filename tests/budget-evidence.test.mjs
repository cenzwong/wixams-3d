import test from 'node:test';
import assert from 'node:assert/strict';
import {areaEvidenceLinks} from '../src/ui/budget.js';

test('area evidence links require unique HTTPS URLs',()=>{
  assert.deepEqual(areaEvidenceLinks(null),[]);
  assert.deepEqual(areaEvidenceLinks({sources:[
    'https://example.org/plan','javascript:alert(1)','http://example.org',
    'https://example.org/plan',null,'not a URL'
  ]}),['https://example.org/plan']);
});
