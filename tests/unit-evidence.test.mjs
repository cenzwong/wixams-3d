import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {unitCountLabel,hasRasterUnitEstimates} from '../src/data/unitEvidence.js';
test('raster counts are labelled as estimates and verified blocks remain distinct',()=>{
  const plots=JSON.parse(readFileSync('public/data/developer-plans.json')).plots;
  const raster=plots.filter(p=>p.unitCountBasis==='estimated_from_raster_area');
  assert.ok(raster.length>0);
  assert.ok(raster.every(p=>hasRasterUnitEstimates(p.sitePlanId) && /area estimate/.test(unitCountLabel(p))));
  const verified=plots.find(p=>p.id==='GV-APT-HOLLINGFORD');
  assert.equal(unitCountLabel(verified),'9 units');
  assert.equal(unitCountLabel({unitCount:1}),null);
  assert.equal(hasRasterUnitEstimates(verified.sitePlanId),false);
});
