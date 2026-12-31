import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {getPriceTier,formatPlotPrice,getPriceSourceLinkLabel,getPriceSourceLinkUrl} from '../src/data/filters.js';

const plots=['developer-plans','willow-grove-plots'].flatMap(name =>
  JSON.parse(readFileSync('public/data/'+name+'.json')).plots);

test('development ranges never enter plot budgets or flat callouts',()=>{
  const block=plots.find(p=>p.id==='GV-APT-HOLLINGFORD');
  assert.equal(block.priceGuideMin,null);
  assert.equal(block.priceGuideMax,null);
  assert.equal(getPriceTier(block),'unpriced');
  assert.doesNotMatch(formatPlotPrice(block),/£/);
  assert.ok(!plots.some(p=>p.priceBasis==='development_guide'));
  const old={priceBasis:'development_guide',priceFormatted:'From £420k',priceGuideMin:420000,priceGuideMax:435000};
  assert.equal(getPriceTier(old),'unpriced');
  assert.doesNotMatch(formatPlotPrice(old),/£/);
});

test('asking prices retain observation dates and type guides have a separate tier',()=>{
  for(const p of plots){
    if(p.priceBasis==='listed_plot_price') {
      assert.match(formatPlotPrice(p),/asking · \d{4}-\d\d-\d\d/);
    }
    if(p.priceBasis==='house_type_guide') assert.equal(getPriceTier(p),'guide_only');
  }
});

test('publisher source link labels distinguish listing, house-type and development guides',()=>{
  assert.equal(getPriceSourceLinkLabel('listed_plot_price'),'Publisher listing');
  assert.equal(getPriceSourceLinkLabel('house_type_guide'),'Publisher house-type guide');
  assert.equal(getPriceSourceLinkLabel('development_guide'),'Publisher development guide');
});

test('Bellway Tailor guide links to the official current development page',()=>{
  const p=plots.find(p=>p.id==='V4-BM-BLDG-1');
  assert.ok(p);
  assert.equal(p.priceBasis,'house_type_guide');
  assert.equal(p.priceGuideMin,365000);
  assert.equal(p.priceGuideMax,375000);
  assert.equal(getPriceSourceLinkUrl(p),'https://www.bellway.co.uk/new-homes/northern-home-counties/brook-meadows');
  assert.equal(getPriceSourceLinkUrl({...p,houseType:'The Tanner'}),null);
});

test('DWH two-bedroom apartment range stays dated and excluded from per-home budgets',()=>{
  const p=plots.find(p=>p.id==='V2-DWH-R6R7-10-P2328');
  assert.ok(p);
  assert.equal(p.unitCount,6);
  assert.equal(p.bedrooms,2);
  assert.equal(p.salesStatus,'reserved');
  assert.equal(p.salesObservedAt,'2026-12-25');
  assert.equal(p.priceBasis,'listed_plot_price_range');
  assert.equal(p.priceGuideMin,242250);
  assert.equal(p.priceGuideMax,249491);
  assert.match(p.priceFormatted,/Last listed £242,250–£249,491 · 6 reserved plots/);
  assert.match(p.priceSource,/live ISP, plots 23–28, observed 2026-12-25/);
  assert.equal(getPriceTier(p),'guide_only');
  assert.equal(budgetMatch(p,{maxPrice:250000}).status,'unknown');
});

import {budgetMatch,budgetResults} from '../src/data/filters.js';

test('inclusive caps use only sourced individual internal areas and full prices',()=>{
  const p={id:'a',price:360000,priceBasis:'listed_plot_price',
    internalArea:{unit:'ft²',value:900,source:'plan',scope:'unit',basis:'internal'}};
  assert.equal(budgetMatch(p,{maxRate:400}).rate,400);
  assert.equal(budgetMatch(p,{maxRate:399}).status,'outside');
  for(const changes of [{unitCount:2},{sharePercent:25},{tenure:'shared ownership'},
    {internalArea:null},{internalArea:{...p.internalArea,value:0}},{internalArea:{...p.internalArea,scope:'block'}}]){
    assert.equal(budgetMatch({...p,...changes},{maxRate:400}).status,'unknown');
  }
  const g={...p,id:'b',priceBasis:'house_type_guide',priceGuideMin:350000,priceGuideMax:380000};
  const result=budgetResults([p,g,{id:'c'}],{maxPrice:360000});
  assert.deepEqual(result.rows.map(r=>r.status),['possible','asking']);
  assert.equal(result.unknown,1);
  assert.equal(budgetMatch(g,{minPrice:370000,maxRate:400}).status,'outside');
});

test('budget sorting keeps unknowns last in both directions and combines type filters',()=>{
  const base={priceBasis:'listed_plot_price',houseType:'Norbury',price:360000,
    internalArea:{unit:'ft²',value:900,source:'plan',scope:'unit',basis:'internal'}};
  const list=[{...base,id:'a'},{...base,id:'b',price:450000},{id:'c',houseType:'Norbury'},
    {...base,id:'d',houseType:'Other'}];
  assert.deepEqual(budgetResults(list,{houseType:'Norbury',sort:'rate',direction:'highest'}).rows.map(r=>r.plot.id),['b','a','c']);
  assert.deepEqual(budgetResults(list,{houseType:'Norbury',sort:'rate'}).rows.map(r=>r.plot.id),['a','b','c']);
  assert.equal(budgetMatch({...base,internalArea:{...base.internalArea,value:'900'}},{maxRate:400}).status,'unknown');
  assert.equal(budgetMatch(base,{maxRate:'invalid'}).status,'outside');
  assert.equal(budgetMatch(base,{minPrice:-1}).status,'outside');
});


test('Norbury planning references remain opt-in and never become verified plot areas',()=>{
  const plots=JSON.parse(readFileSync('public/data/willow-grove-plots.json','utf8')).plots;
  const p=plots.find(p=>p.id==='V2-BARRATT-476');
  assert.equal(p.internalArea,undefined);
  assert.equal(p.areaReference.sources.length,2);
  assert.equal(budgetMatch(p,{maxRate:'400'}).status,'unknown');
  const r=budgetMatch(p,{maxRate:'400',areaMode:'reference'});
  assert.equal(r.status,'possible');
  assert.equal(r.areaEstimated,true);
  assert.equal(r.rate,409995/1117);
  assert.equal(r.highRate,409995/1106);
  assert.equal(budgetMatch(p,{maxRate:'350',areaMode:'reference'}).status,'outside');
});
