import test from 'node:test';
import assert from 'node:assert/strict';
import {extentViewScale} from '../src/scene/cameraRig.js';
test('extent fitting expands portrait views without shrinking landscape views',()=>{
  assert.equal(extentViewScale(1440/844),1);
  assert.equal(extentViewScale(390/844),844/390);
  for(const value of [0,-1,NaN,Infinity]) assert.equal(extentViewScale(value),1);
});
