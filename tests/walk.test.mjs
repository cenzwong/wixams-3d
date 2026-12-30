import test from 'node:test';
import assert from 'node:assert/strict';
import { obstacles, resolveWalkTarget } from '../src/scene/walk.js';

test('walking starts at the selected plot or defaults to Plot 476',()=>{
  const plots=[{id:'other'},{id:'V2-BARRATT-476'}];
  assert.equal(resolveWalkTarget(plots,'other'),plots[0]);
  assert.equal(resolveWalkTarget(plots,null),plots[1]);
  assert.equal(resolveWalkTarget([{id:'other'}],null),null);
});

test('walking respects walls, fences, lakes and open roads across grid boundaries',()=>{
  const house = [[-21,-1],[-18,-1],[-18,2],[-21,2]];
  const blocked = obstacles([{footprint:house}],{
    buildings:[],waterPolys:[{pts:[[30,10],[40,10],[40,20],[30,20]]}]
  },{ponds:[], fences:[{p0:[0,-25],p1:[0,25]}]});
  for(const x of [-21,-20,-19,-17.8]) assert.ok(blocked(x,0));
  assert.ok(blocked(-0.2,0));
  assert.ok(blocked(32,15));
  assert.ok(!blocked(3,15));
  assert.ok(!blocked(-15,0));
});

import * as THREE from 'three';
import { streetDetailIndex } from '../src/scene/walk.js';

test('walking limits distant details and restores the complete map on exit',()=>{
  const g = new THREE.BufferGeometry();
  const vertices = new Float32Array(9000);
  for(let i=4500;i<9000;i+=3) vertices[i]=500;
  g.setAttribute('position', new THREE.BufferAttribute(vertices,3));
  const detail=streetDetailIndex([new THREE.Mesh(g)]);
  detail.update(0,0);
  assert.equal(g.drawRange.count,1500);
  assert.equal(g.index.array[0],0);
  detail.update(500,0);
  assert.equal(g.index.array[0],1500);
  detail.restore();
  assert.equal(g.index,null);
  assert.equal(g.drawRange.count,Infinity);
});

import { applyWalkPadKey, moveWalker } from '../src/scene/walk.js';
import { readFileSync } from 'node:fs';

test('long frames cannot cross a thin fence',()=>{
  const blocked=(x,z)=>Math.abs(x)<0.3;
  const next=moveWalker(-2,0,4,0,blocked);
  assert.ok(next.x<0);
  assert.equal(next.z,0);
});

test('walking slides along a wall',()=>{
  const next=moveWalker(-1,0,2,2,x=>x>=0);
  assert.ok(next.x<0);
  assert.ok(Math.abs(next.z-2)<1e-8);
});

test('walk pad exposes labelled movement controls to keyboard and assistive technology',()=>{
  const walk=readFileSync('src/scene/walk.js','utf8');
  const css=readFileSync('src/styles.css','utf8');
  assert.match(walk,/role','region'/);
  assert.match(walk,/aria-live="polite"/);
  assert.match(walk,/role="group" aria-label="Movement controls"/);
  assert.match(walk,/Move forward','Move left','Move backward','Move right/);
  assert.match(walk,/b\.onkeydown=e=>/);
  assert.match(walk,/b\.onkeyup=e=>/);
  assert.match(css,/#walk-hud button:focus-visible/);
});

test('Enter and Space hold and release walk pad movement while unrelated keys are ignored',()=>{
  const keys=new Set();
  assert.equal(applyWalkPadKey(keys,'w','Enter',true),true);
  assert.ok(keys.has('w'));
  assert.equal(applyWalkPadKey(keys,'w','Enter',false),true);
  assert.ok(!keys.has('w'));
  assert.equal(applyWalkPadKey(keys,'a',' ',true),true);
  assert.ok(keys.has('a'));
  assert.equal(applyWalkPadKey(keys,'a',' ',false),true);
  assert.ok(!keys.has('a'));
  assert.equal(applyWalkPadKey(keys,'s','ArrowDown',true),false);
  assert.ok(!keys.has('s'));
});
