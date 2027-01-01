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
        sourceSheet: 'approved-plan.jpg', pts: [[0, 0], [3, 2], [0, 3], [2, 0]],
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


function ringForOverlap(points) {
  const ring = points.slice();
  if (ring.length > 3 && ring[0][0] === ring.at(-1)[0] && ring[0][1] === ring.at(-1)[1]) ring.pop();
  return ring;
}

function bboxForOverlap(points) {
  const ring = ringForOverlap(points);
  return [
    Math.min(...ring.map(p => p[0])),
    Math.min(...ring.map(p => p[1])),
    Math.max(...ring.map(p => p[0])),
    Math.max(...ring.map(p => p[1])),
  ];
}

function boxesOverlap(a, b) {
  return a[0] <= b[2] && a[2] >= b[0] && a[1] <= b[3] && a[3] >= b[1];
}

function crossForOverlap(a, b, c) {
  return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
}

function properCross(a, b, c, d) {
  const o1 = crossForOverlap(a, b, c);
  const o2 = crossForOverlap(a, b, d);
  const o3 = crossForOverlap(c, d, a);
  const o4 = crossForOverlap(c, d, b);
  return o1 * o2 < -1e-12 && o3 * o4 < -1e-12;
}

function onBoundary(point, ring) {
  return ring.some((a, i) => {
    const b = ring[(i + 1) % ring.length];
    const cross = crossForOverlap(a, b, point);
    return Math.abs(cross) <= 1e-8 &&
      point[0] >= Math.min(a[0], b[0]) - 1e-8 &&
      point[0] <= Math.max(a[0], b[0]) + 1e-8 &&
      point[1] >= Math.min(a[1], b[1]) - 1e-8 &&
      point[1] <= Math.max(a[1], b[1]) + 1e-8;
  });
}

function strictlyInside(point, ring) {
  if (onBoundary(point, ring)) return false;
  let inside = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const a = ring[i];
    const b = ring[j];
    if ((a[1] > point[1]) !== (b[1] > point[1]) &&
        point[0] < (b[0] - a[0]) * (point[1] - a[1]) / (b[1] - a[1]) + a[0]) {
      inside = !inside;
    }
  }
  return inside;
}

function sameBoundary(a, b) {
  if (a.length !== b.length) return false;
  const key = p => `${p[0].toFixed(6)},${p[1].toFixed(6)}`;
  const aKeys = a.map(key).sort();
  const bKeys = b.map(key).sort();
  return aKeys.every((value, i) => value === bKeys[i]);
}

function polygonInteriorOverlap(first, second) {
  const a = ringForOverlap(first);
  const b = ringForOverlap(second);
  if (a.length < 3 || b.length < 3 || !boxesOverlap(bboxForOverlap(a), bboxForOverlap(b))) return false;
  if (sameBoundary(a, b)) return true;
  for (let i = 0; i < a.length; i++) {
    for (let j = 0; j < b.length; j++) {
      if (properCross(a[i], a[(i + 1) % a.length], b[j], b[(j + 1) % b.length])) return true;
    }
  }
  return a.some(point => strictlyInside(point, b)) || b.some(point => strictlyInside(point, a));
}

function segmentEntersPolygon(a, b, polygon) {
  const ring = ringForOverlap(polygon);
  if (strictlyInside(a, ring) || strictlyInside(b, ring)) return true;
  for (const t of [0.25, 0.5, 0.75]) {
    const sample = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
    if (strictlyInside(sample, ring)) return true;
  }
  for (let i = 0; i < ring.length; i++) {
    if (properCross(a, b, ring[i], ring[(i + 1) % ring.length])) return true;
  }
  return false;
}

test('renderable gardens have no interior overlap with one another or buildings', () => {
  const raw = JSON.parse(readFileSync('public/data/site-details.json'));
  const context = JSON.parse(readFileSync('public/data/town-context.json'));
  const gardens = reviewedSiteDetails(raw).gardens;
  const buildings = (context.buildings || []).filter(b => b.pts?.length >= 3);
  const conflicts = [];

  for (let i = 0; i < gardens.length; i++) {
    const garden = gardens[i];
    for (let j = i + 1; j < gardens.length; j++) {
      if (polygonInteriorOverlap(garden.pts, gardens[j].pts)) {
        conflicts.push(`${garden.id} overlaps ${gardens[j].id}`);
      }
    }
    for (const building of buildings) {
      if (boxesOverlap(bboxForOverlap(garden.pts), bboxForOverlap(building.pts)) &&
          polygonInteriorOverlap(garden.pts, building.pts)) {
        conflicts.push(`${garden.id} overlaps building ${building.id}`);
      }
    }
  }
  assert.deepEqual(conflicts, [], 'shared edges are allowed; interior overlaps are not');
});

test('renderable gardens do not contain or cross road centerlines', () => {
  const raw = JSON.parse(readFileSync('public/data/site-details.json'));
  const context = JSON.parse(readFileSync('public/data/town-context.json'));
  const gardens = reviewedSiteDetails(raw).gardens;
  const roadSegments = [];
  for (const road of context.roads || []) {
    for (let i = 0; i < (road.pts?.length || 0) - 1; i++) {
      roadSegments.push({ a: road.pts[i], b: road.pts[i + 1], name: road.name || road.id || 'unnamed road' });
    }
  }
  const conflicts = [];
  for (const garden of gardens) {
    const gardenBox = bboxForOverlap(garden.pts);
    for (const segment of roadSegments) {
      if (!boxesOverlap(gardenBox, bboxForOverlap([segment.a, segment.b]))) continue;
      if (segmentEntersPolygon(segment.a, segment.b, garden.pts)) {
        conflicts.push(`${garden.id} crosses ${segment.name}`);
      }
    }
  }
  assert.deepEqual(conflicts, [], 'gardens must not include road centerlines');
});
