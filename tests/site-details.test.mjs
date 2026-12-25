import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const root = join(__dirname, '..');
const readJson = (rel) => JSON.parse(readFileSync(join(root, rel), 'utf8'));

function pointInPolygon(px, pz, pts) {
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const [xi, zi] = pts[i];
    const [xj, zj] = pts[j];
    if ((zi > pz) !== (zj > pz) && px < ((xj - xi) * (pz - zi)) / ((zj - zi) || 1e-12) + xi) {
      inside = !inside;
    }
  }
  return inside;
}

function polyCentroid(pts) {
  let a2 = 0, cx = 0, cz = 0;
  for (let i = 0; i < pts.length; i++) {
    const [x0, z0] = pts[i];
    const [x1, z1] = pts[(i + 1) % pts.length];
    const cr = x0 * z1 - x1 * z0;
    a2 += cr;
    cx += (x0 + x1) * cr;
    cz += (z0 + z1) * cr;
  }
  if (Math.abs(a2) < 1e-6) {
    return [pts.reduce((s, p) => s + p[0], 0) / pts.length, pts.reduce((s, p) => s + p[1], 0) / pts.length];
  }
  return [cx / (3 * a2), cz / (3 * a2)];
}

test('site-details.json has valid schema, lean size, and rich multi-developer coverage', () => {
  const raw = readFileSync(join(root, 'public/data/site-details.json'), 'utf8');
  assert.ok(raw.length < 3_500_000, `site-details.json too large: ${raw.length} bytes`);
  const sd = JSON.parse(raw);

  assert.ok(sd.gardens.length >= 1200, `expected >= 1200 gardens, got ${sd.gardens.length}`);
  assert.ok(sd.publicGreens.length >= 150, `expected >= 150 public greens, got ${sd.publicGreens.length}`);
  assert.ok(sd.patios.length >= 800, `expected >= 800 patios, got ${sd.patios.length}`);
  assert.ok(sd.fences.length >= 8000, `expected >= 8000 fences, got ${sd.fences.length}`);
  assert.ok(sd.driveways.length >= 250, `expected >= 250 driveways, got ${sd.driveways.length}`);
  assert.ok(sd.footpaths.length >= 15, `expected >= 15 footpaths, got ${sd.footpaths.length}`);
  assert.ok(sd.ponds.length >= 3, `expected >= 3 ponds (incl. DWH R7 Town Park & OS5 swale), got ${sd.ponds.length}`);
  assert.ok(sd.playAreas.length >= 4, `expected >= 4 play areas/plazas, got ${sd.playAreas.length}`);
  assert.ok(sd.bridges.length >= 3, `expected >= 3 timber footbridges, got ${sd.bridges.length}`);
  assert.ok(sd.trees.length >= 600, `expected >= 600 site-plan trees, got ${sd.trees.length}`);
  assert.ok(sd.hedges.length >= 3, `expected >= 3 clipped hedges, got ${sd.hedges.length}`);

  const plans = new Set(sd.metadata.plansProcessed);
  for (const req of [
    'v2-barratt-31-1b-sales',
    'v2-barratt-31-2b-sales',
    'v2-dwh-31-1d-sales',
    'v2-dwh-31-2d-sales',
    'v2-dwh-r7-sales',
    'v3-abbey-royal-gardens-svg',
    'v3-tilia-greenway-view-key',
    'v3-hopkins-greenway-view-key',
    'v3-taylor-wimpey-parcel35-21_01440',
    'v3-vistry-parcel32-archives-2025',
    'v4-bellway-brook-meadows-2026',
    'tc-uc-exhibition-v13-2026',
  ]) {
    assert.ok(plans.has(req), `missing site-plan source in site-details.json: ${req}`);
  }
});

test('Plot 476 (Norbury) has a matched true site-plan garden with NW/WNW/W rear aspect', () => {
  const sd = readJson('public/data/site-details.json');
  const g476 = sd.gardens.find((g) => g.plotId === 'V2-BARRATT-476');
  assert.ok(g476, 'Plot 476 must have a matched true site-plan garden');
  assert.ok(g476.areaM2 >= 20 && g476.areaM2 <= 150, `unexpected Plot 476 garden area: ${g476.areaM2}`);
  assert.ok(['W', 'WNW', 'NW', 'NNW'].includes(g476.aspectDir), `unexpected Plot 476 garden aspect: ${g476.aspectDir}`);
});

test('Zero private garden centroids sit inside a building footprint and zero fences are degenerate', () => {
  const sd = readJson('public/data/site-details.json');
  const wg = readJson('public/data/willow-grove-plots.json').plots;
  const dp = readJson('public/data/developer-plans.json').plots;
  const ctx = readJson('public/data/town-context.json').buildings;

  const bldgs = [...wg, ...dp].filter((p) => p.footprint?.length >= 3).map((p) => p.footprint)
    .concat(ctx.filter((b) => b.pts?.length >= 3).map((b) => b.pts))
    .map((fp) => {
      const xs = fp.map((q) => q[0]);
      const zs = fp.map((q) => q[1]);
      return { fp, x0: Math.min(...xs), x1: Math.max(...xs), z0: Math.min(...zs), z1: Math.max(...zs) };
    });

  let hits = 0;
  for (const g of sd.gardens) {
    const [cx, cz] = polyCentroid(g.pts);
    for (const b of bldgs) {
      if (cx < b.x0 || cx > b.x1 || cz < b.z0 || cz > b.z1) continue;
      if (pointInPolygon(cx, cz, b.fp)) {
        hits += 1;
        break;
      }
    }
  }
  assert.equal(hits, 0, `found ${hits} private gardens with centroid inside a building footprint`);

  for (const f of sd.fences) {
    const len = Math.hypot(f.p1[0] - f.p0[0], f.p1[1] - f.p0[1]);
    assert.ok(len >= 0.5, `degenerate fence segment found (len=${len.toFixed(3)} m)`);
    assert.ok(['timber_fence', 'brick_wall', 'low_rail'].includes(f.kind), `invalid fence kind: ${f.kind}`);
  }
});

test('Zero spatial collisions across trees, fences, patios, driveways, gardens, landmarks, and footpaths', () => {
  const sd = readJson('public/data/site-details.json');
  const wg = readJson('public/data/willow-grove-plots.json').plots;
  const dp = readJson('public/data/developer-plans.json').plots;
  const ctx = readJson('public/data/town-context.json');

  const ROAD_WIDTHS = {
    trunk: 11.5, primary: 9.2, secondary: 8.0, tertiary: 6.8,
    residential: 5.5, service: 3.5, planned_primary: 7.4, planned_residential: 5.2,
  };
  const MINOR_SVC = new Set(['driveway', 'parking_aisle', 'drive-through']);
  const VEH = new Set(['trunk', 'primary', 'secondary', 'tertiary', 'residential', 'service', 'construction', 'planned_primary', 'planned_residential']);

  const distPtSeg = (px, pz, a, b) => {
    const dx = b[0] - a[0], dz = b[1] - a[1];
    const l2 = dx * dx + dz * dz;
    const t = l2 === 0 ? 0 : Math.max(0, Math.min(1, ((px - a[0]) * dx + (pz - a[1]) * dz) / l2));
    return Math.hypot(px - (a[0] + t * dx), pz - (a[1] + t * dz));
  };
  const segIntersects = (a, b, c, d) => {
    const ccw = (p1, p2, p3) => (p3[1] - p1[1]) * (p2[0] - p1[0]) > (p2[1] - p1[1]) * (p3[0] - p1[0]);
    return ccw(a, c, d) !== ccw(b, c, d) && ccw(a, b, c) !== ccw(a, b, d);
  };
  const minDistSegSeg = (a, b, c, d) => (
    segIntersects(a, b, c, d)
      ? 0
      : Math.min(distPtSeg(a[0], a[1], c, d), distPtSeg(b[0], b[1], c, d), distPtSeg(c[0], c[1], a, b), distPtSeg(d[0], d[1], a, b))
  );
  const bboxesOverlap = (a, b) => !(a[1] < b[0] || b[1] < a[0] || a[3] < b[2] || b[3] < a[2]);
  const makeBB = (pts, pad = 0) => {
    let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (const p of pts) {
      if (p[0] < x0) x0 = p[0];
      if (p[0] > x1) x1 = p[0];
      if (p[1] < z0) z0 = p[1];
      if (p[1] > z1) z1 = p[1];
    }
    return [x0 - pad, x1 + pad, z0 - pad, z1 + pad];
  };

  // Spatial grids for fast exact checks
  const CELL = 30;
  const bList = [];
  const bGrid = new Map();
  const insertGrid = (grid, bb, idx) => {
    for (let gx = Math.floor(bb[0] / CELL); gx <= Math.floor(bb[1] / CELL); gx++) {
      for (let gz = Math.floor(bb[2] / CELL); gz <= Math.floor(bb[3] / CELL); gz++) {
        const k = `${gx},${gz}`;
        if (!grid.has(k)) grid.set(k, []);
        grid.get(k).push(idx);
      }
    }
  };
  const queryGrid = (grid, list, bb) => {
    const seen = new Set();
    const out = [];
    for (let gx = Math.floor(bb[0] / CELL); gx <= Math.floor(bb[1] / CELL); gx++) {
      for (let gz = Math.floor(bb[2] / CELL); gz <= Math.floor(bb[3] / CELL); gz++) {
        const arr = grid.get(`${gx},${gz}`);
        if (!arr) continue;
        for (const idx of arr) {
          if (!seen.has(idx)) { seen.add(idx); out.push(list[idx]); }
        }
      }
    }
    return out;
  };

  for (const fp of [
    ...[...wg, ...dp].filter((p) => p.footprint?.length >= 3).map((p) => p.footprint),
    ...ctx.buildings.filter((b) => b.pts?.length >= 3).map((b) => b.pts),
  ]) {
    const bb = makeBB(fp, 0);
    const idx = bList.length;
    bList.push({ fp, bb });
    insertGrid(bGrid, bb, idx);
  }

  const rList = [];
  const rGrid = new Map();
  for (const r of ctx.roads) {
    if (!VEH.has(r.cls) || (r.pts?.length || 0) < 2) continue;
    const w = r.cls === 'service' && MINOR_SVC.has(r.svc) ? 2.6 : (ROAD_WIDTHS[r.cls] || 0);
    if (!w) continue;
    const hw = w * 0.5;
    for (let i = 0; i < r.pts.length - 1; i++) {
      const a = r.pts[i], b = r.pts[i + 1];
      const bb = makeBB([a, b], hw);
      const idx = rList.length;
      rList.push({ a, b, hw, bb });
      insertGrid(rGrid, bb, idx);
    }
  }

  const ptInBldg = (px, pz) => queryGrid(bGrid, bList, [px, px, pz, pz]).some(
    (b) => px >= b.bb[0] && px <= b.bb[1] && pz >= b.bb[2] && pz <= b.bb[3] && pointInPolygon(px, pz, b.fp)
  );
  const ptOnRoad = (px, pz, shrink = 0.1) => queryGrid(rGrid, rList, [px, px, pz, pz]).some(
    (r) => px >= r.bb[0] && px <= r.bb[1] && pz >= r.bb[2] && pz <= r.bb[3] && distPtSeg(px, pz, r.a, r.b) < r.hw - shrink
  );
  const segOnRoad = (p0, p1, shrink = 0.0) => {
    const bb = makeBB([p0, p1], 0);
    return queryGrid(rGrid, rList, bb).some(
      (r) => bboxesOverlap(bb, r.bb) && minDistSegSeg(p0, p1, r.a, r.b) < r.hw - shrink
    );
  };
  const segHitsBldg = (p0, p1) => {
    const bb = makeBB([p0, p1], 0.1);
    return queryGrid(bGrid, bList, bb).some((b) => {
      if (!bboxesOverlap(bb, b.bb)) return false;
      for (let i = 0; i < b.fp.length; i++) {
        if (minDistSegSeg(p0, p1, b.fp[i], b.fp[(i + 1) % b.fp.length]) < 0.1) return true;
      }
      return false;
    });
  };

  const treesInBldg = sd.trees.filter((t) => ptInBldg(t.x, t.z)).length;
  const treesOnRoad = sd.trees.filter((t) => ptOnRoad(t.x, t.z, 0.1)).length;
  assert.equal(treesInBldg, 0, `found ${treesInBldg} trees inside buildings`);
  assert.equal(treesOnRoad, 0, `found ${treesOnRoad} trees on vehicular road carriageways`);

  const fencesOnRoad = sd.fences.filter((f) => segOnRoad(f.p0, f.p1, 0.5)).length;
  assert.equal(fencesOnRoad, 0, `found ${fencesOnRoad} fences deep on road carriageways`);

  const patiosInBldg = sd.patios.filter((p) => { const [cx, cz] = polyCentroid(p.pts); return ptInBldg(cx, cz); }).length;
  const patiosOnRoad = sd.patios.filter((p) => { const [cx, cz] = polyCentroid(p.pts); return ptOnRoad(cx, cz, 0.1); }).length;
  assert.equal(patiosInBldg, 0, `found ${patiosInBldg} patios with centroid inside a building`);
  assert.equal(patiosOnRoad, 0, `found ${patiosOnRoad} patios with centroid on a road`);

  const drivesInBldg = sd.driveways.filter((d) => {
    if (d.kind === 'plaza') return false;
    const [cx, cz] = polyCentroid(d.pts);
    return ptInBldg(cx, cz);
  }).length;
  assert.equal(drivesInBldg, 0, `found ${drivesInBldg} non-plaza driveways with centroid inside a building`);

  const gardensOnRoad = sd.gardens.filter((g) => { const [cx, cz] = polyCentroid(g.pts); return ptOnRoad(cx, cz, 0.1); }).length;
  assert.equal(gardensOnRoad, 0, `found ${gardensOnRoad} gardens with centroid on a road`);

  const bridgesOnRoad = sd.bridges.filter((br) => segOnRoad(br.p0, br.p1, 0.0)).length;
  assert.equal(bridgesOnRoad, 0, `found ${bridgesOnRoad} bridges crossing vehicular roads`);

  const pondsOnRoad = sd.ponds.filter((pd) => pd.pts.some((q, i) => segOnRoad(q, pd.pts[(i + 1) % pd.pts.length], 0.0))).length;
  assert.equal(pondsOnRoad, 0, `found ${pondsOnRoad} ponds intersecting vehicular roads`);

  const playOnRoad = sd.playAreas.filter((pa) => pa.pts.some((q, i) => segOnRoad(q, pa.pts[(i + 1) % pa.pts.length], 0.0))).length;
  assert.equal(playOnRoad, 0, `found ${playOnRoad} play areas intersecting vehicular roads`);

  const hedgesOnRoad = sd.hedges.filter((h) => h.pts.slice(0, -1).some((q, i) => segOnRoad(q, h.pts[i + 1], 0.0))).length;
  assert.equal(hedgesOnRoad, 0, `found ${hedgesOnRoad} hedges intersecting vehicular roads`);

  const footpathsInBldg = sd.footpaths.filter((fp) => fp.pts.slice(0, -1).some((q, i) => segHitsBldg(q, fp.pts[i + 1]))).length;
  assert.equal(footpathsInBldg, 0, `found ${footpathsInBldg} footpaths intersecting buildings`);
});
