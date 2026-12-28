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
    siteDetails:{gardens:[{pts:points,reviewStatus:'indicative'},{pts:points,reviewStatus:'withheld'}],fences:[{p0:points[0],p1:points[1],reviewStatus:'indicative'}]}
  });
  assert.equal(nodes.get('#svg-lawns').children[0].points,'1.23,2.34 121,0 110,220');
  assert.equal(nodes.get('#svg-lawns').children.length, 1);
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
