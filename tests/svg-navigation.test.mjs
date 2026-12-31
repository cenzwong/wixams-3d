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
  assert.equal(nodes.get('#svg-lawns').display,'none');
  assert.equal(nodes.get('#svg-fences').display,'none');
  toggle.checked=true;
  toggle.onchange();
  assert.equal(nodes.get('#svg-lawns').display,'inline');
  assert.equal(nodes.get('#svg-fences').display,'inline');
  toggle.checked=false;
  toggle.onchange();
  assert.equal(nodes.get('#svg-lawns').display,'none');
  assert.equal(nodes.get('#svg-fences').display,'none');
  nodes.get('#svg-jump-all').onclick();
  assert.equal(picker.value,'');
  location.hash=selected;
  events.popstate();
  assert.equal(picker.value,'tilia');
  assert.equal(nodes.get('#svg-lawns').display,'none');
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

test('SVG listing detail card links the asking source and labels floor area as a reference estimate', () => {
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
  globalThis.location = {hash:'#fallback=svg&place=plot%3AV3-GW-TILIA-68'};
  globalThis.history = {pushState(a,b,url){location.hash=url;}};
  const uiRoot=node();
  const listingUrl='https://www.tiliahomes.co.uk/new-homes/bedfordshire/wixams/wixams/the-glemford-home-68/';
  mountSvgFallback(node(),uiRoot,{
    allPlots:[{
      id:'V3-GW-TILIA-68', plotNumber:'68', developer:'Tilia Homes', houseType:'The Glemford', bedrooms:3,
      x:10,z:20,widthM:6,depthM:10,unitCount:1,propertyType:'House',
      price:425000,priceFormatted:'£425,000 asking',priceSource:'Tilia Homes plot listing, observed 2026-12-30',priceSourceUrl:listingUrl,
      areaReference:{min:1278,max:1278,unit:'ft²',basis:'Publisher-advertised floor area; measurement method and garage inclusion are not stated. Estimate only.',sources:[listingUrl]}
    }],
    developerParcels:[], zones:{features:[]}, siteDetails:{}, context:{}
  });
  const card=uiRoot.children.find(child=>child.className==='svg-fallback-card');
  assert.match(card.innerHTML,/£425,000 asking/);
  assert.match(card.innerHTML,/Price source/);
  assert.match(card.innerHTML,/Reference area estimate · 1,278 ft²/);
  assert.match(card.innerHTML,/measurement method and garage inclusion are not stated/);
  assert.match(card.innerHTML,/Area source 1/);
  assert.match(card.innerHTML,new RegExp(listingUrl.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')));
});

test('SVG guide card labels the publisher source as a house-type guide', () => {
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
  globalThis.location = {hash:'#fallback=svg&place=plot%3AV4-BM-BLDG-1'};
  globalThis.history = {pushState(a,b,url){location.hash=url;}};
  const uiRoot=node();
  const sourceUrl='https://www.bellway.co.uk/new-homes/northern-home-counties/brook-meadows';
  mountSvgFallback(node(),uiRoot,{
    allPlots:[{
      id:'V4-BM-BLDG-1', plotNumber:'BM-1', developer:'Bellway Homes', developmentName:'Brook Meadows',
      houseType:'The Tailor', bedrooms:3, x:10,z:20,widthM:8.96,depthM:10.68,unitCount:1,propertyType:'House',
      priceFormatted:'£365k – £375k (guide)', priceBasis:'house_type_guide',
      priceSource:'Bellway Brook Meadows published guide range (2025–2026)', sourceUrl,
    }],
    developerParcels:[], zones:{features:[]}, siteDetails:{}, context:{}
  });
  const card=uiRoot.children.find(child=>child.className==='svg-fallback-card');
  assert.match(card.innerHTML,/£365k – £375k \(guide\)/);
  assert.match(card.innerHTML,/Publisher house-type guide/);
  assert.ok(card.innerHTML.includes(sourceUrl));
});


test('SVG hides parcel labels clipped by the current map viewport', () => {
  const nodes = new Map(), events = {};
  const node = () => ({
    style:{}, children:[], clientWidth:390, clientHeight:844, textContent:'',
    setAttribute(k,v){ this[k]=v; if(k==='id')nodes.set('#'+v,this); },
    append(...items){this.children.push(...items);},
    appendChild(item){this.append(item);},
    querySelector(k){if(!nodes.has(k)) nodes.set(k,node()); return nodes.get(k);},
    replaceChildren(){this.children=[];}, addEventListener(){}, getBoundingClientRect(){return {bottom:110};},
    getBBox(){
      const fontSize = Number.parseFloat(this.style.fontSize || '16') || 16;
      const width = (this.textContent || '').length * fontSize * 0.55;
      return {x:Number(this.x)-width/2,y:Number(this.y)-fontSize,width,height:fontSize};
    }
  });
  globalThis.document = {createElementNS:node,createElement:node};
  globalThis.window = {addEventListener(k,f){events[k]=f;}};
  globalThis.location = {hash:'#fallback=svg&place=tilia'};
  globalThis.history = {pushState(a,b,url){location.hash=url;}};
  const stage=node();
  mountSvgFallback(stage,node(),{
    developerParcels:[
      {id:'tilia',name:'Greenway View · Tilia',developer:'Tilia Homes',pts:[[0,0],[20,0],[20,20],[0,20]],labelXZ:[1,10]},
      {id:'middle',name:'Central label',developer:'Hopkins Homes',pts:[[0,0],[20,0],[20,20],[0,20]],labelXZ:[10,10]}
    ],
    zones:{features:[]},siteDetails:{},context:{}
  });
  const labels=nodes.get('#svg-labels').children;
  assert.equal(labels.find(label=>label.textContent.includes('Tilia')).visibility,'hidden');
  assert.equal(labels.find(label=>label.textContent==='Central label').visibility,'visible');
});
