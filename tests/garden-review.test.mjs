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

test('indicative garden fills and plot edges are opt-in and never block walking', () => {
  const details = {
    fences:[{kind:'timber_fence',p0:[0,0],p1:[3,0]}],
    ponds:[],
    gardens:[{pts:[[0,0],[3,0],[3,3]],tone:0}],
  };
  const layer = buildGardenLayer(details);
  const blocked = obstacles([],{buildings:[],waterPolys:[]},details);
  assert.equal(layer.boundariesVisible(),false,'3D indicative boundaries start hidden');
  const gardenMeshes = layer.group.getObjectByName('SiteDetailsFlatGround').children.filter(child=>child.isMesh);
  assert.equal(gardenMeshes.length,1);
  assert.equal(gardenMeshes[0].visible,false,'private garden fill starts hidden with its edges');
  assert.equal(blocked(1,0),false);
  layer.setBoundaries(true);
  assert.equal(layer.boundariesVisible(),true,'the layer control can opt into indicative boundaries');
  assert.equal(gardenMeshes[0].visible,true,'the opt-in shows private garden fill');
  assert.equal(blocked(1,0),false);
  const mesh = layer.group.getObjectByName('IndicativeBoundaries').children.find(child => child.isMesh);
  mesh.geometry.computeBoundingBox();
  assert.ok(mesh.geometry.boundingBox.max.y - mesh.geometry.boundingBox.min.y < 0.06);
  layer.setBoundaries(false);
  assert.equal(layer.boundariesVisible(),false);
  assert.equal(gardenMeshes[0].visible,false,'turning the layer off hides private garden fill');
  assert.ok(layer.group.visible);
  assert.equal(blocked(1,0),false);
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


test('both map interfaces expose indicative gardens and edges as opt-in', () => {
  const ui=readFileSync('src/ui/appUI.js','utf8');
  const svg=readFileSync('src/scene/svgFallback.js','utf8');
  assert.match(ui,/gardens: true, fences: false/);
  assert.match(ui,/id="lyr-fences" \/> Indicative gardens &amp; edges/);
  assert.match(svg,/id="svg-fence-toggle" \/>/);
  assert.match(svg,/id="svg-fence-toggle" \/> Indicative gardens &amp; edges/);
  assert.match(svg,/lawns\.setAttribute\('display', display\)/);
  assert.match(svg,/fenceToggle\.checked = hash\.get\('fences'\) === '1'/);
});


test('self-intersecting or degenerate garden rings are withheld from scene and fence edges', () => {
  const details = reviewedSiteDetails({
    gardens: [
      {
        id: 'valid-square', reviewStatus: 'indicative', plotId: 'P-1',
        sourceSheet: 'approved-plan.jpg', pts: [[0, 0], [2, 0], [2, 2], [0, 2]],
      },
      {
        id: 'bow-tie', reviewStatus: 'indicative', plotId: 'P-2',
        sourceSheet: 'approved-plan.jpg', pts: [[0, 0], [2, 2], [0, 2], [2, 0]],
      },
      {
        id: 'zero-area', reviewStatus: 'indicative', plotId: 'P-3',
        sourceSheet: 'approved-plan.jpg', pts: [[0, 0], [1, 0], [2, 0]],
      },
    ],
    fences: [
      { reviewStatus: 'indicative', kind: 'timber_fence', p0: [0, 0], p1: [2, 2] },
    ],
  });
  assert.deepEqual(details.gardens.map(g => g.id), ['valid-square']);
  assert.deepEqual(details.fences, [], 'edges from withheld polygons are not rendered');
});
