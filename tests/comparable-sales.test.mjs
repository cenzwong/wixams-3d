import test from 'node:test';
import assert from 'node:assert/strict';
import {comparableEstimate} from '../src/data/comparableSales.js';

const plot = {bedrooms:2,propertyType:'Apartments',village:'v1',developmentName:'A'};
const sales = Array.from({length:5},(_,i)=>({transactionId:'t'+i,dwellingId:'d'+i,
  date:'2026-06-01',price:200000+i*10000,bedrooms:2,propertyType:'Apartments',
  village:'v1',town:'Wixams',developmentName:'A',priceBasis:'full_market',priceSource:'LR',attributeSource:'EPC'}));
test('five distinct verified full-value sales provide a labelled estimate',()=>{
  const r=comparableEstimate(plot,sales,'2026-12-28');
  assert.equal(r.status,'estimate'); assert.equal(r.median,220000);
  assert.equal(r.lower,210000); assert.equal(r.upper,230000); assert.equal(r.scope,'A');
});
test('five-sale threshold works for every supported bedroom and property group',()=>{
  for(const [bedrooms,propertyType] of [[2,'Apartments'],[3,'House'],[5,'House']]) {
    const target={bedrooms,propertyType,village:'v1',developmentName:'A'};
    const sample=sales.map((s,i)=>({...s,transactionId:`${bedrooms}-${i}`,dwellingId:`${bedrooms}-d${i}`,bedrooms,propertyType}));
    assert.equal(comparableEstimate(target,sample,'2026-12-28').status,'estimate',`${bedrooms} ${propertyType}`);
    assert.equal(comparableEstimate(target,sample.slice(0,4),'2026-12-28').status,'insufficient',`${bedrooms} ${propertyType} with four sales`);
  }
});
test('duplicates, stale, partial and unverified sales do not meet the threshold',()=>{
  for(const bad of [{dwellingId:'d0'},{transactionId:'t0'},{date:'2024-01-01'},
    {priceBasis:'shared_equity'},{attributeSource:null},{bedrooms:null},{date:'2026-02-31'}]) {
    assert.equal(comparableEstimate(plot,[...sales.slice(0,4),{...sales[4],...bad}],'2026-12-28').status,'insufficient');
  }
});
test('widen to Wixams only when development has insufficient sales',()=>{
  const r=comparableEstimate(plot,sales.map((s,i)=>({...s,developmentName:i?'B':'A'})),'2026-12-28');
  assert.equal(r.scope,'Wixams'); assert.equal(r.count,5);
});

test('shared apartment blocks cannot receive a single dwelling estimate', () => {
  const block = {bedrooms:2,propertyType:'Apartments',village:'v3',unitCount:8};
  assert.equal(comparableEstimate(block,[], '2026-12-29').status,'insufficient');
});

test('leap-day comparison uses the previous February month end',()=>{
  const leapSales=sales.map((s,i)=>({...s,date:i===4?'2023-03-01':'2024-02-01'}));
  const result=comparableEstimate(plot,leapSales,'2024-02-29');
  assert.equal(result.status,'estimate');
  assert.equal(result.from,'2023-02-28');
});
