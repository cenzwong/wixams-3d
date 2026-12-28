import test from 'node:test';
import assert from 'node:assert/strict';
import {extentViewScale,zoneExtent} from '../src/scene/cameraRig.js';
test('extent fitting expands portrait views without shrinking landscape views',()=>{
  assert.equal(extentViewScale(1440/844),1);
  assert.equal(extentViewScale(390/844),844/390);
  for(const value of [0,-1,NaN,Infinity]) assert.equal(extentViewScale(value),1);
});

test('zone extent uses geographic bounds rather than vertex count',()=>{
  assert.equal(zoneExtent({geometry:{type:'Point',coordinates:[0,0]}}),null);
  const small=zoneExtent({geometry:{type:'Polygon',coordinates:[[[-0.47,52.08],[-0.469,52.081],[-0.47,52.08]]] }});
  const large=zoneExtent({geometry:{type:'MultiPolygon',coordinates:[[[[-0.47,52.08],[-0.468,52.082],[-0.47,52.08]]]]}});
  assert.ok(large.spanM>small.spanM*1.9);
});
