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
