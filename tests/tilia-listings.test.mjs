import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {budgetMatch} from '../src/data/filters.js';

const plots=JSON.parse(readFileSync('public/data/developer-plans.json','utf8')).plots;
const expected={
  'V3-GW-TILIA-68':[425000,1278,3,'The Glemford'],
  'V3-GW-TILIA-77':[435000,1278,3,'The Glemford'],
  'V3-GW-TILIA-73':[465000,1278,4,'The Moulton'],
  'V3-GW-TILIA-125':[475000,1244,4,'The Ashleworth'],
  'V3-GW-TILIA-99':[550000,1404,4,'The Sandford'],
};

test('five Tilia plot listings retain first-party asking and advertised-area evidence',()=>{
  for(const [id,[price,area,bedrooms,houseType]] of Object.entries(expected)){
    const p=plots.find(x=>x.id===id);
    assert.ok(p,`missing ${id}`);
    assert.equal(p.price,price);
    assert.equal(p.priceBasis,'listed_plot_price');
    assert.equal(p.salesStatus,'available');
    assert.equal(p.bedrooms,bedrooms);
    assert.equal(p.houseType,houseType);
    assert.equal(p.internalArea,undefined);
    assert.equal(p.areaReference.min,area);
    assert.equal(p.areaReference.max,area);
    assert.match(p.areaReference.basis,/measurement method and garage inclusion are not stated/);
    assert.match(p.priceSourceUrl,/tiliahomes\\.co\\.uk/);
  }
});

test('reference-area rate cap compares unrounded values',()=>{
  const p=plots.find(x=>x.id==='V3-GW-TILIA-77');
  assert.equal(budgetMatch(p,{areaMode:'reference',maxRate:340}).status,'outside');
  assert.equal(budgetMatch(p,{areaMode:'reference',maxRate:340.4}).status,'possible');
  assert.equal(budgetMatch(p,{areaMode:'reference',maxRate:340.5}).rate,435000/1278);
});
