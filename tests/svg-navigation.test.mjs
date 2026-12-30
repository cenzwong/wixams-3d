import test from 'node:test';
import assert from 'node:assert/strict';
import {mountSvgFallback} from '../src/scene/svgFallback.js';

for (const width of [390,1440]) test('SVG parcel fit and history at '+width+'px', () => {
  const nodes = new Map(), events = {};
  const node = () => ({
    style:{}, children:[], clientWidth:width, clientHeight:844,
    setAttribute(k,v){ this[k]=v; if(k==='id')nodes.set('#'+v,this); },
    append(...items){this.children.push(...items);},
    appendChild(item){this.append(item);},
    querySelector(k){if(!nodes.has(k)) nodes.set(k,node()); return nodes.get(k);},
    replaceChildren(){}, addEventListener(){}, getBoundingClientRect(){return {bottom:110};}
  });
  globalThis.document = {createElementNS:node,createElement:node};
  globalThis.window = {addEventListener(k,f){events[k]=f;}};
  globalThis.location = {hash:'#fallback=svg'};
  globalThis.history = {pushState(a,b,url){location.hash=url;}};
  const stage = node();
  const points = [[1.23,2.34],[121,0],[110,220]];
  mountSvgFallback(stage,node(),{
    developerParcels:[{id:'tilia',name:'Greenway View',pts:points}],
    siteDetails:{gardens:[{pts:points}],fences:[{p0:points[0],p1:points[1]}]}
  });
  assert.equal(nodes.get('#svg-lawns').children[0].points,'1.23,2.34 121,0 110,220');
  const picker=nodes.get('#svg-place');
  picker.value='tilia';
  picker.onchange();
  const selected=location.hash;
  const [x,y,w,h]=stage.children[0].viewBox.split(' ').map(Number);
  for(const [a,b] of points) {
    assert.ok((a-x)*width/w>20 && (a-x)*width/w<width-20);
    assert.ok((b-y)*844/h>110 && (b-y)*844/h<800);
  }
  const toggle=nodes.get('#svg-fence-toggle');
  assert.equal(nodes.get('#svg-fences').display,'none');
  toggle.checked=true;
  toggle.onchange();
  assert.equal(nodes.get('#svg-fences').display,'inline');
  toggle.checked=false;
  toggle.onchange();
  assert.equal(nodes.get('#svg-fences').display,'none');
  nodes.get('#svg-jump-all').onclick();
  assert.equal(picker.value,'');
  location.hash=selected;
  events.popstate();
  assert.equal(picker.value,'tilia');
  assert.equal(nodes.get('#svg-fences').display,'none');
});

test('SVG plot detail card shows a source-backed bedroom count', () => {
  const nodes = new Map(), events = {};
  const node = () => ({
    style:{}, children:[], clientWidth:1200, clientHeight:800,
    setAttribute(k,v){ this[k]=v; if(k==='id')nodes.set('#'+v,this); },
    append(...items){this.children.push(...items);},
    appendChild(item){this.append(item);},
    querySelector(k){if(!nodes.has(k)) nodes.set(k,node()); return nodes.get(k);},
    replaceChildren(){this.children=[];}, addEventListener(){}, getBoundingClientRect(){return {bottom:110};}
  });
  globalThis.document = {createElementNS:node,createElement:node};
  globalThis.window = {addEventListener(k,f){events[k]=f;}};
  globalThis.location = {hash:'#fallback=svg&place=plot%3AV3-ABBEY-122'};
  globalThis.history = {pushState(a,b,url){location.hash=url;}};
  const uiRoot=node();
  mountSvgFallback(node(),uiRoot,{
    allPlots:[{
      id:'V3-ABBEY-122', plotNumber:'29', plotIdentityStatus:'source_svg_plot_id',
      developer:'Abbey New Homes', houseType:'The Usher A', bedrooms:2,
      houseTypeIdentityStatus:'developer_page_plot_match',
      houseTypeSourceUrl:'https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-usher-a/',
      x:10,z:20,widthM:6,depthM:10,unitCount:1,propertyType:'House',
    }],
    developerParcels:[], zones:{features:[]}, siteDetails:{}, context:{}
  });
  const card=uiRoot.children.find(child=>child.className==='svg-fallback-card');
  assert.match(card.innerHTML,/2 bedrooms/);
  assert.match(card.innerHTML,/The Usher A/);
});
