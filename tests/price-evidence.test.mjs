import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {getPriceTier,formatPlotPrice} from '../src/data/filters.js';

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
