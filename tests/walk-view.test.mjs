import test from 'node:test';
import assert from 'node:assert/strict';
import { OrthographicCamera, Vector3 } from 'three';
import { prepareWalkView } from '../src/scene/walkView.js';

test('a street walk restores the overhead camera and zoom', () => {
  const c = new OrthographicCamera(-100, 100, 80, -80);
  c.zoom = 3;
  c.position.set(20, 1800, 40);
  c.up.set(0, 0, -1);
  c.lookAt(20, 0, 40);
  const position = c.position.clone(), quaternion = c.quaternion.clone(), up = c.up.clone();
  let mode = '2d';
  const engine = {orthoCamera:c, controls:{target:new Vector3(20,0,40)},
    getCameraMode:()=>mode, setCameraMode(next) {
      mode=next;
      if (next === '2d') { c.zoom=1; c.left=-500; c.position.set(0,1800,0); }
    }};
  const restore = prepareWalkView(engine);
  assert.equal(mode,'3d');
  engine.controls.target.set(200,0,300);
  restore();
  assert.equal(mode,'2d');
  assert.equal(c.zoom,3);
  assert.equal(c.left,-100);
  assert.ok(c.position.equals(position));
  assert.ok(c.quaternion.equals(quaternion));
  assert.ok(c.up.equals(up));
  assert.deepEqual(engine.controls.target.toArray(),[20,0,40]);
});

test('a perspective walk preserves its map target', () => {
  const target = new Vector3(5,0,8);
  const engine = {controls:{target},getCameraMode:()=> '3d',
    setCameraMode:()=>assert.fail('unexpected mode switch')};
  const restore=prepareWalkView(engine);
  target.set(70,0,90);
  restore();
  assert.deepEqual(target.toArray(),[5,0,8]);
});
