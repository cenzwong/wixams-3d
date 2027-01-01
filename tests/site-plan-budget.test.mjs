import test from 'node:test';
import assert from 'node:assert/strict';
import {budgetMatch, budgetResults, sitePlanOptions} from '../src/data/filters.js';

const plots = [
  {id:'a', village:'v2', sitePlanId:'p1', parcelName:'Willow', developer:'Barratt',
   priceBasis:'listed_plot_price', price:360000,
   internalArea:{value:900,unit:'ft²',scope:'unit',basis:'floor plan',source:'publisher'}},
  {id:'b', village:'v3', sitePlanId:'p2', parcelName:'Willow', developer:'DWH',
   priceBasis:'listed_plot_price', price:360000},
  {id:'c', village:'v2', sitePlanId:'p1', parcelName:'Willow', developer:'DWH',
   priceBasis:'listed_plot_price', price:360000},
];
test('site plans with the same label remain distinct', () => {
  const options = sitePlanOptions(plots);
  assert.deepEqual(options.map(x=>x.value).sort(), ['p1','p2']);
  assert.notEqual(options[0].label, options[1].label);
});
test('site plan combines with village, developer and inclusive rate limits', () => {
  assert.deepEqual(budgetResults(plots,{sitePlanId:'p1',village:'v2',developer:'Barratt',maxRate:'400'})
    .rows.map(x=>x.plot.id), ['a']);
  assert.equal(budgetMatch(plots[0],{maxRate:'400'}).rate,400);
  const result=budgetResults(plots,{sitePlanId:'p2',maxRate:'400'});
  assert.equal(result.rows.length,0);
  assert.equal(result.unknown,1);
});

test('numeric and string bedroom filters return the same results', () => {
  const homes = [{...plots[0], bedrooms:3}, {...plots[1], bedrooms:2}];
  const ids = bedrooms => budgetResults(homes,{bedrooms}).rows.map(row=>row.plot.id);
  assert.deepEqual(ids(3), ['a']);
  assert.deepEqual(ids('3'), ids(3));
});

test('affordable classification filters only the explicit mapped flag', () => {
  const homes = [
    {...plots[0], id:'marked', bedrooms:3, isAffordable:true},
    {...plots[1], id:'not-marked', bedrooms:2, isAffordable:false},
    {...plots[2], id:'unknown-flag', bedrooms:2},
  ];
  assert.deepEqual(budgetResults(homes,{affordableClassification:'marked_affordable'}).rows.map(r=>r.plot.id),['marked']);
  assert.deepEqual(budgetResults(homes,{affordableClassification:'not_flagged'}).rows.map(r=>r.plot.id),['not-marked','unknown-flag']);
  assert.deepEqual(budgetResults(homes,{affordableClassification:'not_flagged',bedrooms:2,sitePlanId:'p1'}).rows.map(r=>r.plot.id),['unknown-flag']);
});

test('combined bedroom filters report affordable plots with no recorded bedroom count', () => {
  const homes = [
    {...plots[0], id:'affordable-two', bedrooms:2, isAffordable:true},
    {...plots[1], id:'affordable-unclassified', isAffordable:true},
    {...plots[2], id:'market-two', bedrooms:2},
  ];
  const result = budgetResults(homes,{bedrooms:2,affordableClassification:'marked_affordable'});
  assert.deepEqual(result.rows.map(r=>r.plot.id),['affordable-two']);
  assert.equal(result.unclassifiedBedrooms,1);
  const noRecordedMatches = budgetResults(homes.slice(1,2),{bedrooms:2,affordableClassification:'marked_affordable'});
  assert.equal(noRecordedMatches.rows.length,0);
  assert.equal(noRecordedMatches.unclassifiedBedrooms,1);
});

test('price and £/ft² sorting keep unknown areas after known evidence', () => {
  const homes = [
    {...plots[0], id:'mid-rate', price:360000,
     internalArea:{value:900,unit:'ft²',scope:'unit',basis:'floor plan',source:'publisher'}},
    {...plots[1], id:'low-rate', price:200000,
     internalArea:{value:1000,unit:'ft²',scope:'unit',basis:'floor plan',source:'publisher'}},
    {...plots[1], id:'high-rate', price:500000,
     internalArea:{value:1000,unit:'ft²',scope:'unit',basis:'floor plan',source:'publisher'}},
    {...plots[1], id:'unknown-area', price:300000},
  ];
  const ids = criteria => budgetResults(homes,criteria).rows.map(row=>row.plot.id);
  assert.deepEqual(ids({sort:'rate',direction:'lowest'}),
    ['low-rate','mid-rate','high-rate','unknown-area']);
  assert.deepEqual(ids({sort:'rate',direction:'highest'}),
    ['high-rate','mid-rate','low-rate','unknown-area']);
  assert.deepEqual(ids({sort:'price',direction:'lowest'}),
    ['low-rate','unknown-area','mid-rate','high-rate']);
});
