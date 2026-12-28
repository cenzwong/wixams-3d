import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {reviewedSiteDetails} from '../src/data/loader.js';
import {obstacles} from '../src/scene/walk.js';
import {buildGardenLayer} from '../src/scene/gardenLayer.js';

test('only unique non-wall edges of indicative gardens reach the scene', () => {
  const raw = JSON.parse(readFileSync('public/data/site-details.json'));
  const details = reviewedSiteDetails(raw);
  assert.equal(details.trees, raw.trees);
  assert.ok(details.gardens.some(g => g.plotId === 'V2-BARRATT-476'));
  assert.ok(details.gardens.every(g => g.sourceSheet && g.plotId && !g.conflict));
  assert.ok(details.gardens.every(g => !g.blockId));
  const key = (a,b) => JSON.stringify([a,b].sort());
  const edges = new Set();
  for(const {pts} of details.gardens) {
    for(let i=1;i<pts.length;i++) edges.add(key(pts[i],pts[(i+1)%pts.length]));
  }
  assert.ok(details.fences.length>0);
  for(const f of details.fences) assert.ok(edges.delete(key(f.p0,f.p1)));
});

test('hidden fences do not block walking or hide the landscape', () => {
  const details = {fences:[{kind:'timber_fence',p0:[0,0],p1:[3,0]}],ponds:[],gardens:[]};
  const layer = buildGardenLayer(details);
  const blocked = obstacles([],{buildings:[],waterPolys:[]},details,layer.boundariesVisible);
  assert.equal(blocked(1,0),false);
  layer.setBoundaries(true);
  assert.ok(blocked(1,0));
  layer.setBoundaries(false);
  assert.ok(layer.group.visible);
  assert.equal(blocked(1,0),false);
  layer.setBoundaries(true);
  assert.ok(blocked(1,0));
  layer.setVisible(false);
  assert.equal(blocked(1,0),false);
});

test('source overlays cover corner, terrace and shared block at two zooms', () => {
  for (const name of ['corner-476', 'terrace-470', 'shared-481']) {
    for (const scale of ['detail', 'context']) {
      const svg = readFileSync(`docs/qa/garden-overlays/${name}-${scale}.svg`, 'utf8');
      assert.match(svg, /Candidates before filtering/);
      assert.match(svg, /Published indicative boundaries/);
      assert.match(svg, /data:image\/jpeg;base64,/);
    }
  }
});


test('both map interfaces opt in to indicative fences', () => {
  const ui=readFileSync('src/ui/appUI.js','utf8');
  const svg=readFileSync('src/scene/svgFallback.js','utf8');
  assert.match(ui,/gardens: true, fences: false/);
  assert.match(ui,/id="lyr-fences" \/>/);
  assert.match(svg,/id="svg-fence-toggle" \/>/);
  assert.match(svg,/fenceToggle\.checked = hash\.get\('fences'\) === '1'/);
});
