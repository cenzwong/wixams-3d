import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {budgetMatch} from '../src/data/filters.js';

const plots=JSON.parse(readFileSync('public/data/developer-plans.json','utf8')).plots;

test('Plot 129 keeps an advertised size as an opt-in reference, not verified area or price',()=>{
  const plot=plots.find(row=>row.id==='V3-ABBEY-81');
  assert.ok(plot);
  assert.equal(plot.plotNumber,'129');
  assert.equal(plot.houseType,'The Bower A');
  assert.equal(plot.propertyType,'Coach House');
  assert.equal(plot.bedrooms,2);
  assert.equal(plot.unitCount,1);
  assert.equal(plot.areaReference.min,807);
  assert.equal(plot.areaReference.max,807);
  assert.equal(plot.areaReference.unit,'ft²');
  assert.deepEqual(plot.areaReference.sources,['https://www.onthemarket.com/details/17353660/']);
  assert.match(plot.areaReference.basis,/Sold STC\/no longer on market/);
  assert.match(plot.areaReference.basis,/guidance only/);
  assert.match(plot.areaReference.basis,/no measurement method/);
  assert.equal(plot.internalArea,undefined);
  assert.equal(plot.price,null);
  assert.equal(plot.priceBasis,'not_published');

  const rate=budgetMatch(plot,{maxRate:400,areaMode:'reference'});
  assert.equal(rate.status,'unknown');
  assert.equal(rate.rate,undefined);
  assert.equal(rate.highRate,undefined);
});
