import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {locationGroups, locationOptions, locationTrail, trailMarkup, plotsAtLocation, locationForPlot, plotOptions} from '../src/data/locationNavigation.js';

const villages=[{id:'v3',name:'Village 3 - Cromwell Place',category:'village'}];
const parcels=[
  {id:'parcel-tilia-greenway-view',name:'Greenway View',developer:'Tilia Homes',village:'v3'},
  {id:'parcel-hopkins-greenway-view',name:'Greenway View',developer:'Hopkins Homes',village:'v3'}
];
test('shared hierarchy retains distinct developers and the Greenway parent',()=>{
  const groups=locationGroups(villages,parcels);
  assert.deepEqual(locationTrail(groups,parcels[0].id).map(x=>x.id),
    ['town','v3','greenway-view',parcels[0].id]);
  assert.match(locationOptions(groups),/Hopkins Homes/);
  assert.match(locationOptions(groups),/Tilia Homes/);
  assert.equal(locationTrail(groups,'greenway-view').at(-1).name,'Greenway View');
});
test('unknown locations return town and labels are escaped',()=>{
  const groups=locationGroups([{id:'v',name:'<Village>',category:'village'}],[]);
  assert.deepEqual(locationTrail(groups,'missing').map(x=>x.id),['town']);
  assert.match(locationOptions(groups),/&lt;Village&gt;/);
  assert.doesNotMatch(trailMarkup(groups,'v'),/<Village>/);
});

test('plot selection respects developer and parcel identity',()=>{
  const groups=locationGroups(villages,parcels.map((p,i)=>({...p,pts:[[0,0],[10,0],[10,10],[0,10]],sitePlanId:'s'+i})));
  const plots=[
    {id:'a',village:'v3',developer:'Tilia Homes',sitePlanId:'s0',x:4,z:4,plotNumber:'130'},
    {id:'b',village:'v3',developer:'Hopkins Homes',sitePlanId:'s1',x:6,z:4,plotNumber:'129'}
  ];
  assert.deepEqual(plotsAtLocation(groups,parcels[0].id,plots).map(p=>p.id),['a']);
  assert.equal(plotsAtLocation(groups,'greenway-view',plots).length,2);
  assert.equal(locationForPlot(groups,plots[0]),parcels[0].id);
  assert.match(plotOptions(plots,'a'),/value="a" selected/);
});

test('duplicate plot numbers remain distinguishable in the picker',()=>{
  const html=plotOptions([{id:'a',plotNumber:'36',houseType:'Home'},
    {id:'b',plotNumber:'36',houseType:'Home'}],'b');
  assert.match(html,/Record 1 of 2/);
  assert.match(html,/value="b" selected>Plot 36 · Home · Record 2 of 2/);
});

test('SVG plot clicks and budget selections use the shared navigation path',()=>{
  const svg=readFileSync('src/scene/svgFallback.js','utf8');
  assert.match(svg,/poly\.addEventListener\('click', \(\) => navigate\('plot:'\+p\.id\)\)/);
  assert.match(svg,/budget\.panel\.open = false;\s*navigate\('plot:'\+p\.id\);/);
});

test('SVG Plot 476 shortcut resolves to the same plot location as a direct selection',()=>{
  const svg=readFileSync('src/scene/svgFallback.js','utf8');
  assert.match(svg,/if \(id === '476'\) id = 'plot:V2-BARRATT-476'/);
  assert.match(svg,/selection = place === '476' \? 'plot:V2-BARRATT-476' : place/);
});

test('a shared plan cannot place a plot in two separate developer parcels',()=>{
  const groups=locationGroups(villages,[
    {id:'east',name:'East',developer:'Builder',village:'v3',sitePlanId:'shared',pts:[[0,0],[10,0],[10,10],[0,10]]},
    {id:'west',name:'West',developer:'Builder',village:'v3',sitePlanId:'shared',pts:[[20,0],[30,0],[30,10],[20,10]]}
  ]);
  const plots=[{id:'p',village:'v3',developer:'Builder',sitePlanId:'shared',x:25,z:5}];
  assert.deepEqual(plotsAtLocation(groups,'east',plots),[]);
  assert.deepEqual(plotsAtLocation(groups,'west',plots).map(p=>p.id),['p']);
});

test('ambiguous plan without spatial evidence falls back to village',()=>{
  const groups=locationGroups(villages,[
    {id:'east',name:'East',developer:'Builder',village:'v3',sitePlanId:'shared'},
    {id:'west',name:'West',developer:'Builder',village:'v3',sitePlanId:'shared'}
  ]);
  assert.equal(locationForPlot(groups,{village:'v3',developer:'Builder',sitePlanId:'shared'}),'v3');
});
