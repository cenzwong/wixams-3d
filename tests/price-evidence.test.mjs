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

test('current Abbey two-bedroom coach house and house asks stay separate from flats and area estimates',()=>{
  const bower=plots.find(p=>p.id==='V3-ABBEY-128');
  const usher=plots.find(p=>p.id==='V3-ABBEY-122');
  assert.ok(bower);
  assert.ok(usher);
  for(const [plot,number,type,form,price] of [
    [bower,'19','The Bower','Coach House',315000],
    [usher,'29','The Usher A','House',365000],
  ]){
    assert.equal(plot.plotNumber,number);
    assert.equal(plot.houseType,type);
    assert.equal(plot.propertyType,form);
    assert.equal(plot.bedrooms,2);
    assert.equal(plot.unitCount,1);
    assert.equal(plot.salesStatus,'available');
    assert.equal(plot.salesObservedAt,'2027-01-01');
    assert.equal(plot.houseTypeSourceObservedAt,'2027-01-01');
    assert.equal(plot.price,price);
    assert.equal(plot.priceBasis,'listed_plot_price');
    assert.equal(plot.priceSourceUrl,`https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/${number==='19'?'rg-the-bower':'rg-the-usher-a'}/`);
    assert.ok(plot.internalArea==null);
    assert.ok(plot.areaReference==null);
    assert.equal(budgetMatch(plot,{maxPrice:price}).status,'asking');
    assert.equal(budgetMatch(plot,{maxRate:400}).status,'unknown');
  }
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


test('current DWH first-party plot pages refresh only exact parcel and plot matches',()=>{
  const generated=JSON.parse(readFileSync('public/data/developer-plans.json','utf8')).plots;
  const current=[
    {id:"V2-DWH-31P1-49",parcel:"dwh-31-ph1",plotNumber:"233",houseType:"Ingleby",bedrooms:3,price:436000,unitCount:1,url:"https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-233-h8774233/"},
    {id:"V2-DWH-31P1-52-P231",parcel:"dwh-31-ph1",plotNumber:"231",houseType:"Greenwood",bedrooms:3,price:426000,unitCount:1,url:"https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-231-h8774231/"},
    {id:"V2-DWH-31P1-64",parcel:"dwh-31-ph1",plotNumber:"225",houseType:"Ingleby",bedrooms:3,price:446995,unitCount:1,url:"https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-225-h8774225/"},
    {id:"V2-DWH-31P1-53",parcel:"dwh-31-ph1",plotNumber:"188",houseType:"Ingleby",bedrooms:3,price:457995,unitCount:1,url:"https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-188-h8774188/"},
    {id:"V2-DWH-R6R7-25",parcel:"dwh-willow-grove",plotNumber:"60",houseType:"Buckingham",bedrooms:5,price:789995,unitCount:1,url:"https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-60-h751860/"},
    {id:"V2-DWH-31P2-34",parcel:"dwh-31-ph2",plotNumber:"165",houseType:"Moreton",bedrooms:5,price:835000,unitCount:1,url:"https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-165-h8833165/"}
  ];
  for(const item of current){
    const p=generated.find(row=>row.id===item.id);
    assert.ok(p,'missing mapped record '+item.id);
    assert.equal(p.parcel,item.parcel);
    assert.equal(p.plotNumber,item.plotNumber);
    assert.equal(p.houseType,item.houseType);
    assert.equal(p.bedrooms,item.bedrooms);
    assert.equal(p.unitCount,item.unitCount);
    assert.equal(p.salesStatus,'available');
    assert.equal(p.price,item.price);
    assert.equal(p.priceBasis,'listed_plot_price');
    assert.equal(p.salesObservedAt,'2026-12-31');
    assert.equal(p.lastVerified,'2026-12-31');
    assert.equal(p.urlToPlotPage,item.url);
    const sources=p.sources.filter(s=>s.quality==='developer_first_party'&&s.url===item.url);
    assert.equal(sources.length,1);
    assert.equal(sources[0].observedAt,'2026-12-31');
    assert.doesNotMatch(p.planningNote,/unverified|snapshot 2026-12-25/i);
  }
  const plot165=generated.find(p=>p.id==='V2-DWH-31P2-34');
  const plot165Source=JSON.parse(readFileSync('data-src/digitised/dwh_digitised.json','utf8')).buildings.find(p=>p.id==='V2-DWH-31P2-34');
  assert.equal(plot165Source.unitCount,1);
  assert.equal(plot165.unitCount,1);
  assert.equal(plot165.internalArea,undefined);
  assert.equal(plot165.areaReference.min,2361);
  assert.equal(plot165.areaReference.max,2361);
  assert.match(plot165.areaReference.basis,/another development/);
  assert.ok(plot165.areaReference.sources.includes('https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-165-h8833165/'));
  assert.equal(budgetMatch(plot165,{maxPrice:835000}).status,'asking');
  assert.equal(budgetMatch(plot165,{maxRate:400}).status,'unknown');
  const refRate=budgetMatch(plot165,{maxRate:400,areaMode:'reference'});
  assert.equal(refRate.status,'possible');
  assert.equal(refRate.areaEstimated,true);
  assert.equal(refRate.rate,835000/2361);
  assert.equal(budgetMatch({...plot165,unitCount:2},{maxRate:400,areaMode:'reference'}).status,'unknown');
});


test('DWH Plot 22 keeps its indexed maisonette type separate from the dated sales snapshot',()=>{
  const generated=JSON.parse(readFileSync('public/data/developer-plans.json','utf8')).plots;
  const source=JSON.parse(readFileSync('data-src/digitised/dwh_digitised.json','utf8')).buildings;
  const p=generated.find(row=>row.id==='V2-DWH-R6R7-10-P22');
  const raw=source.find(row=>row.id==='V2-DWH-R6R7-10-P22');
  const url='https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-22-h751822/';
  assert.ok(p);
  assert.ok(raw);
  for(const row of [p,raw]){
    assert.equal(row.plotNumber,'22');
    assert.equal(row.houseType,'Easthorpe');
    assert.equal(row.bedrooms,2);
    assert.equal(row.propertyType,'Maisonette');
    assert.equal(row.urlToPlotPage,url);
    assert.ok(row.sources.some(s=>s.url===url&&s.quality==='developer_first_party'&&s.observedAt==='2027-01-01'));
    assert.equal(row.internalArea,undefined);
    assert.equal(row.areaReference,undefined);
  }
  assert.equal(p.salesObservedAt,'2026-12-25');
  assert.equal(p.lastVerified,'2026-12-25');
  assert.equal(p.salesStatus,'not_applicable');
  assert.ok(raw.sources.some(s=>s.url==='https://www.dwh.co.uk/new-homes/dev001897-willow-grove/'&&s.observedAt==='2026-12-25'));
  assert.match(p.planningNote,/current availability and price were not refreshed/);
});


test('DWH Plot 32 records maisonette evidence without refreshing dated sales data',()=>{
  const generated=JSON.parse(readFileSync('public/data/developer-plans.json','utf8')).plots;
  const source=JSON.parse(readFileSync('data-src/digitised/dwh_digitised.json','utf8')).buildings;
  const p=generated.find(row=>row.id==='V2-DWH-R6R7-14');
  const raw=source.find(row=>row.id==='V2-DWH-R6R7-14');
  const url='https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-32-h751832/';
  assert.ok(p);
  assert.ok(raw);
  for(const row of [p,raw]){
    assert.equal(row.plotNumber,'32');
    assert.equal(row.houseType,'Easthorpe');
    assert.equal(row.bedrooms,2);
    assert.equal(row.propertyType,'Maisonette');
    assert.equal(row.urlToPlotPage,url);
    assert.ok(row.sources.some(s=>s.url===url&&s.quality==='developer_first_party'&&s.observedAt==='2027-01-01'&&/indexed first-party page/.test(s.label)));
    assert.equal(row.internalArea,undefined);
    assert.equal(row.areaReference,undefined);
  }
  assert.ok(raw.sources.some(s=>s.url===url&&s.quality==='developer_first_party'&&s.observedAt==='2026-12-25'&&/live ISP/.test(s.label)));
  assert.equal(p.salesObservedAt,'2026-12-25');
  assert.equal(p.lastVerified,'2026-12-25');
  assert.equal(p.salesStatus,'reserved');
  assert.equal(p.price,285000);
  assert.match(p.planningNote,/sales fields were not refreshed/);
});


test('same-number DWH Plot 60 keeps the Parcel 3.1 Phase 2 record separate',()=>{
  const generated=JSON.parse(readFileSync('public/data/developer-plans.json','utf8')).plots;
  const r6r7=generated.find(p=>p.id==='V2-DWH-R6R7-25');
  const phase2=generated.find(p=>p.id==='V2-BARRATT-31P2-114');
  assert.equal(r6r7.parcel,'dwh-willow-grove');
  assert.equal(r6r7.urlToPlotPage,'https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-60-h751860/');
  assert.equal(r6r7.price,789995);
  assert.equal(r6r7.salesObservedAt,'2026-12-31');
  assert.equal(phase2.parcel,'dwh-31-ph2');
  assert.equal(phase2.urlToPlotPage,'https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-60-h883360/');
  assert.equal(phase2.salesStatus,'not_applicable');
  assert.equal(phase2.price,null);
  assert.equal(phase2.salesObservedAt,'2026-12-25');
});
