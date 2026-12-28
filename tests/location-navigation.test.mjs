import test from 'node:test';
import assert from 'node:assert/strict';
import {locationGroups, locationOptions, locationTrail, trailMarkup} from '../src/data/locationNavigation.js';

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
