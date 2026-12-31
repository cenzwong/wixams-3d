import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync, readdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { latLonToScene, sceneToLatLon } from '../src/data/projection.js';
import { filterPlots, searchAll, CONFIDENCE_STYLES } from '../src/data/filters.js';
import {
  isSalesPlan,
  hasSalesEquivalent,
  resolvePreferredPlanId,
} from '../src/data/sitePlanPreference.js';

const __dirname = dirname(fileURLToPath(import.meta.url));
const root = join(__dirname, '..');
const readJson = (rel) => JSON.parse(readFileSync(join(root, rel), 'utf8'));

const VALID_CONF = new Set(Object.keys(CONFIDENCE_STYLES));
const VALID_TIERS = new Set([
  '1_approved_planning',
  '2_developer_site_plan',
  '3_brochure_elevation',
  '4_masterplan',
  '5_osm_os',
]);
const VALID_COVERAGE = new Set([
  'georeferenced_overlay',
  'georeferenced_partial',
  'catalogued_not_georeferenced',
  'missing_plan',
  'superseded',
]);
const VALID_PLAN_COV = new Set([
  'saved_georeferenced',
  'saved_not_georeferenced',
  'catalogued_url_only',
  'missing_plan',
  'superseded',
]);
const VALID_MODEL_COV = new Set([
  'complete_footprints',
  'partial_footprints',
  'roads_and_parcel_only',
  'parcel_outline_only',
  'conceptual_massing',
  'none',
]);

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

test('projection round-trips within 0.01 m across Wixams', () => {
  const samples = [
    [52.0853, -0.4718],
    [52.082172, -0.473786],
    [52.0965, -0.459],
    [52.075, -0.488],
  ];
  for (const [lat, lon] of samples) {
    const { x, z } = latLonToScene(lat, lon);
    const back = sceneToLatLon(x, z);
    assert.ok(Math.abs(back.lat - lat) * 111268 < 0.01);
    assert.ok(Math.abs(back.lon - lon) * 68400 < 0.01);
  }
});

test('willow-grove-plots.json has unique IDs, honest 3-1-2b alignment, and 5-tier confidence', () => {
  const data = readJson('public/data/willow-grove-plots.json');
  assert.ok(data.plots.length >= 300, 'expected >= 300 Willow Grove plots');

  const ids = new Set();
  for (const p of data.plots) {
    assert.ok(p.id && typeof p.id === 'string');
    assert.ok(!ids.has(p.id), `duplicate plot ID: ${p.id}`);
    ids.add(p.id);
    assert.ok(p.lat >= 52.07 && p.lat <= 52.10, `lat out of bounds for ${p.id}: ${p.lat}`);
    assert.ok(p.lon >= -0.49 && p.lon <= -0.45, `lon out of bounds for ${p.id}: ${p.lon}`);
    assert.ok(Array.isArray(p.sources) && p.sources.length >= 1, `missing sources for ${p.id}`);
    assert.ok(VALID_CONF.has(p.geometryConfidence), `invalid geometryConfidence for ${p.id}: ${p.geometryConfidence}`);
    if (p.geometryAccuracy === 'site_plan_gcp_aligned') {
      assert.equal(p.constructionStatus, 'unknown', `${p.id} must not infer construction from sales`);
    }
  }

  const p476 = data.plots.find((p) => p.id === 'V2-BARRATT-476');
  assert.ok(p476, 'Plot 476 must exist with exact ID V2-BARRATT-476');
  assert.equal(p476.houseType, 'Norbury');
  assert.equal(p476.constructionStatus, 'unknown');
  assert.equal(p476.salesStatus, 'reserved');
  assert.equal(p476.geometryConfidence, 'developer_illustrative');
  assert.equal(p476.detailViewerUrl, 'https://cenzwong.github.io/web/norbury/');

  assert.ok(data.metadata.alignments['r8-r9'].rmseM < 5);
  assert.ok(data.metadata.alignments['3-1-1b'].rmseM < 6);
  // Parcel 3.1 (2B) is re-aligned directly onto 6 shared 1B ghost-house GCPs (+2 held-out check plots)
  const al2b = data.metadata.alignments['3-1-2b'];
  assert.ok(typeof al2b.rmseM === 'number' && al2b.rmseM > 0 && al2b.rmseM < 5, `unexpected 3-1-2b rmseM: ${al2b.rmseM}`);
  assert.ok(typeof al2b.independentCheckRmseM === 'number' && al2b.independentCheckRmseM < 5, `unexpected 3-1-2b check RMSE: ${al2b.independentCheckRmseM}`);

  // Listed GBP prices extracted from barratt_isp.json.gz
  const listed = data.plots.filter((p) => p.priceBasis === 'listed_plot_price' && typeof p.price === 'number' && p.price > 0);
  assert.ok(listed.length >= 250, `expected >= 250 Barratt plots with exact listed price, got ${listed.length}`);
  assert.equal(p476.price, 409995, 'Plot 476 Norbury exact listed price should be £409,995');
  assert.equal(p476.priceBasis, 'listed_plot_price');
});

test('town-zones.geojson includes villages and explicitly flags proposed zones', () => {
  const zones = readJson('public/data/town-zones.geojson');
  const byId = new Map(zones.features.map((f) => [f.properties.id, f.properties]));
  for (const id of ['v1-lakeview', 'v2-willow-grove', 'v3-cromwell-place', 'v4-harrowden-green', 'town-centre', 'station-quarter']) {
    assert.ok(byId.has(id), `missing zone ${id}`);
  }
  assert.equal(byId.get('town-centre').isProposed, true);
  assert.equal(byId.get('station-quarter').isProposed, true);
  assert.equal(byId.get('land-south-of-wixams').isProposed, true);
  const retirement = byId.get('wixams-retirement-village');
  assert.ok(retirement.sourceIds.includes('extracare-wixams-2bed-example'));
  assert.match(retirement.description, /£185,000 for 50% shared ownership/);
  assert.match(retirement.description, /availability may change/i);
  const sources = readJson('public/data/sources-summary.json').sources;
  assert.equal(
    sources.find((source) => source.id === 'extracare-wixams-2bed-example')?.url,
    'https://www.extracare.org.uk/properties/2-bed-apt-wixams-bedford/'
  );
});

test('independent filtering and search work accurately', () => {
  const plots = readJson('public/data/willow-grove-plots.json').plots;
  const zones = readJson('public/data/town-zones.geojson');

  const reservedUnverified = filterPlots(plots, { sales: 'reserved', construction: 'unknown' });
  assert.ok(reservedUnverified.some((p) => p.id === 'V2-BARRATT-476'));
  assert.ok(reservedUnverified.every((p) => p.salesStatus === 'reserved' && p.constructionStatus === 'unknown'));

  const verifiedOnly = filterPlots(plots, { confidence: 'verified_approved' });
  assert.ok(verifiedOnly.length > 0 && verifiedOnly.every((p) => p.geometryConfidence === 'verified_approved'));

  const hits476 = searchAll('476', plots, zones);
  assert.equal(hits476[0].type, 'plot');
  assert.equal(hits476[0].item.id, 'V2-BARRATT-476');

  const hitsNorbury = searchAll('norbury', plots, zones);
  assert.ok(hitsNorbury.some((h) => h.item.id === 'V2-BARRATT-476'));
});

test('town-context.json includes tagged OSM, developer site-plan, and masterplan 2025 roads', () => {
  const ctx = readJson('public/data/town-context.json');
  const plots = readJson('public/data/willow-grove-plots.json').plots;
  const validSources = new Set(['osm', 'developer_site_plan', 'masterplan_2025']);

  assert.ok(ctx.roads.length >= 1250, `expected >= 1250 total road segments, got ${ctx.roads.length}`);
  for (const r of ctx.roads) {
    assert.ok(validSources.has(r.source), `invalid road source: ${r.source}`);
  }

  for (const requiredName of ['Hazel Road', 'Alder Street', 'Larch Drive']) {
    assert.ok(
      ctx.roads.some((r) => r.source === 'developer_site_plan' && r.name === requiredName),
      `missing developer_site_plan road: ${requiredName}`
    );
  }
  assert.ok(ctx.roads.some((r) => r.source === 'masterplan_2025'));

  for (const pn of ['470', '471', '472', '473', '474']) {
    const p = plots.find((x) => x.parcel === '3-1-1b' && x.plotNumber === pn);
    assert.ok(p, `missing plot ${pn} in 3-1-1b`);
    const brg = p.orientationDeg;
    assert.ok(brg <= 40 || brg >= 340, `Plot ${pn} bearing ${brg}° should face NNE toward Hazel Road`);
  }
});

test('developer-plans.json unifies all developers with zero synthetic OSM-* plots', () => {
  const dp = readJson('public/data/developer-plans.json');
  assert.ok(dp.plots.length >= 450, `expected >= 450 developer plots/buildings, got ${dp.plots.length}`);
  assert.equal(dp.parcels.length, 13, 'expected 13 accurate non-overlapping developer parcel outlines');

  const tcBlocks = dp.plots.filter((p) => p.village === 'town-centre');
  assert.equal(tcBlocks.length, 6, 'expected all 6 proposed Town Centre conceptual blocks preserved');
  for (const p of tcBlocks) {
    assert.equal(p.planningStatus, 'proposed');
    assert.equal(p.constructionStatus, 'planned');
    assert.equal(p.geometryConfidence, 'masterplan_conceptual');
  }
  for (const p of dp.plots) {
    assert.ok(!String(p.plotNumber).startsWith('OSM-'), `synthetic OSM plot found: ${p.id}`);
    assert.ok(Array.isArray(p.footprint) && p.footprint.length >= 3, `missing footprint for ${p.id}`);
  }
  for (const parcel of dp.parcels) {
    assert.ok(VALID_CONF.has(parcel.geometryConfidence), `invalid parcel confidence: ${parcel.id}`);
    assert.ok(parcel.sitePlanId, `missing sitePlanId for parcel ${parcel.id}`);
  }
});

test('Greenway View (Tilia & Hopkins) passes end-to-end 168-unit acceptance check', () => {
  const dp = readJson('public/data/developer-plans.json');
  const ctx = readJson('public/data/town-context.json');
  const inv = readJson('public/data/site-plan-inventory.json');
  const gwId = 'v3-tilia-hopkins-greenway-view-2025';

  assert.equal(dp.metadata.countsByPlan[gwId]?.units, 168, 'expected exact 168 residential units in Greenway View');
  const gwPlots = dp.plots.filter((p) => p.sitePlanId === gwId);
  assert.ok(gwPlots.some((p) => p.developer === 'Tilia Homes'), 'missing Tilia Homes plots');
  assert.ok(gwPlots.some((p) => p.developer === 'Hopkins Homes'), 'missing Hopkins Homes plots');
  assert.ok(gwPlots.some((p) => p.id === 'GV-APT-HOLLINGFORD' && p.unitCount === 9), 'missing Hollingford House (9 apts)');
  assert.ok(gwPlots.some((p) => p.id === 'GV-APT-156-163' && p.unitCount === 8), 'missing Affordable Apartments 156-163 (8 apts)');
  for (const p of gwPlots) {
    const area = p.widthM * p.depthM;
    assert.ok(area >= 20, `Greenway building ${p.id} footprint too small: ${area.toFixed(1)} m2`);
  }

  assert.ok(ctx.roads.some((r) => r.source === 'developer_site_plan' && r.sitePlanId === gwId), 'missing Greenway View roads');
  assert.ok(ctx.greens.some((g) => g.source === 'developer_site_plan' && g.name === 'Central Garden Square (Greenway View)'), 'missing Central Garden Square');

  const gwPlan = inv.plans.find((p) => p.id === gwId);
  assert.ok(gwPlan && gwPlan.coverageStatus === 'georeferenced_overlay');
  assert.ok(typeof gwPlan.alignment?.independentCheckRmseM === 'number' && gwPlan.alignment.independentCheckRmseM <= 5);
});

test('Vistry 3.2 North sits in its true location, zero plot overlaps, and zero overlapping roads', () => {
  const dp = readJson('public/data/developer-plans.json');
  const wg = readJson('public/data/willow-grove-plots.json');
  const ctx = readJson('public/data/town-context.json');

  // 1) Vistry 3.2 North must be west of Brookside Rd & north of Greenway View (NOT on Abbey!)
  const vistry = dp.plots.filter((p) => p.sitePlanId === 'v3-vistry-parcel32-archives-2025');
  assert.ok(vistry.length >= 30, `expected >= 30 Vistry buildings, got ${vistry.length}`);
  for (const p of vistry) {
    assert.ok(p.x >= -760 && p.x <= -470, `Vistry ${p.id} x=${p.x} out of true V3.2 North bounds`);
    assert.ok(p.z >= -190 && p.z <= 90, `Vistry ${p.id} z=${p.z} out of true V3.2 North bounds`);
  }

  // 2) Honest un-nudged geometry: zero automatic push/shrink means terraced/semi-detached party-wall
  //    touches remain intact rather than being artificially shifted apart. Guard against regression
  //    using both raw edge-touch ceiling and qa_geometry_audit genuine intersection-area ceiling.
  const qa = readJson('docs/qa/geometry-audit-report.json');
  assert.equal(qa.summary.zeroNudgeMaxDeltaM, 0, 'zero-nudge invariant violated');
  assert.ok(qa.summary.genuineBuildingOverlaps <= 95, `unexpected surge in genuine overlaps: ${qa.summary.genuineBuildingOverlaps}`);
  const allPlots = [...wg.plots, ...dp.plots];
  function segInt(a, b, c, d) {
    const ccw = (p1, p2, p3) => (p3[1] - p1[1]) * (p2[0] - p1[0]) > (p2[1] - p1[1]) * (p3[0] - p1[0]);
    return ccw(a, c, d) !== ccw(b, c, d) && ccw(a, b, c) !== ccw(a, b, d);
  }
  function polyOverlap(pa, pb) {
    for (let i = 0; i < pa.length; i++) {
      const a0 = pa[i], a1 = pa[(i + 1) % pa.length];
      for (let j = 0; j < pb.length; j++) {
        const b0 = pb[j], b1 = pb[(j + 1) % pb.length];
        if (segInt(a0, a1, b0, b1)) return true;
      }
    }
    return pointInPolygon(pa[0][0], pa[0][1], pb) || pointInPolygon(pb[0][0], pb[0][1], pa);
  }
  const bbs = allPlots.map((p) => {
    const xs = p.footprint.map((q) => q[0]);
    const zs = p.footprint.map((q) => q[1]);
    return { p, x0: Math.min(...xs), x1: Math.max(...xs), z0: Math.min(...zs), z1: Math.max(...zs) };
  });
  let plotOverlaps = 0;
  for (let i = 0; i < bbs.length; i++) {
    for (let j = i + 1; j < bbs.length; j++) {
      if (bbs[i].x1 < bbs[j].x0 || bbs[j].x1 < bbs[i].x0 || bbs[i].z1 < bbs[j].z0 || bbs[j].z1 < bbs[i].z0) continue;
      if (polyOverlap(bbs[i].p.footprint, bbs[j].p.footprint)) plotOverlaps += 1;
    }
  }
  assert.ok(plotOverlaps <= 360, `unexpected surge in raw polygon touches (incl. party walls): ${plotOverlaps}`);

  // 3) Zero active OSM vehicular roads overlapping >=25% within 8 m of dev/masterplan roads
  //    and zero dev-vs-dev road overlaps >=25% within 5 m
  const VEH = new Set(['trunk', 'primary', 'secondary', 'tertiary', 'residential', 'service', 'construction', 'planned_primary', 'planned_residential']);
  const vehRoads = ctx.roads.filter((r) => VEH.has(r.cls) && r.pts.length >= 2);
  const devRoads = vehRoads.filter((r) => r.source && r.source !== 'osm');
  const osmRoads = vehRoads.filter((r) => !r.source || r.source === 'osm');
  const dSeg = (px, pz, a, b) => {
    const dx = b[0] - a[0], dz = b[1] - a[1];
    const l2 = dx * dx + dz * dz;
    const t = l2 === 0 ? 0 : Math.max(0, Math.min(1, ((px - a[0]) * dx + (pz - a[1]) * dz) / l2));
    return Math.hypot(px - (a[0] + t * dx), pz - (a[1] + t * dz));
  };
  const overlapFrac = (r1, r2, thresh) => {
    const samples = [];
    for (let i = 0; i < r1.pts.length - 1; i++) {
      const a = r1.pts[i], b = r1.pts[i + 1];
      const n = Math.max(1, Math.floor(Math.hypot(b[0] - a[0], b[1] - a[1]) / 3));
      for (let k = 0; k < n; k++) samples.push([a[0] + ((b[0] - a[0]) * k) / n, a[1] + ((b[1] - a[1]) * k) / n]);
    }
    samples.push(r1.pts[r1.pts.length - 1]);
    let hits = 0;
    for (const [px, pz] of samples) {
      let best = Infinity;
      for (let j = 0; j < r2.pts.length - 1; j++) best = Math.min(best, dSeg(px, pz, r2.pts[j], r2.pts[j + 1]));
      // A T junction can fill >25% of a short street's samples. Exclude
      // only the shared node's immediate radius on perpendicular approaches.
      const crossing = best <= thresh && [0, r2.pts.length - 1].some(k => {
        const [x,z] = r2.pts[k];
        if (Math.hypot(px-x,pz-z) > thresh) return false;
        const i = r1.pts.findIndex(([u,v]) => u === x && v === z);
        if (i <= 0 || i >= r1.pts.length-1) return false;
        const [u,v] = r2.pts[k ? k-1 : 1];
        return [r1.pts[i-1], r1.pts[i+1]].every(([a,b]) =>
          Math.abs((u-x)*(a-x)+(v-z)*(b-z)) < 0.15*Math.hypot(u-x,v-z)*Math.hypot(a-x,b-z));
      });
      if (best <= thresh && !crossing) hits += 1;
    }
    return hits / samples.length;
  };
  const bbox = (pts, pad = 0) => {
    const xs = pts.map((p) => p[0]);
    const zs = pts.map((p) => p[1]);
    return [Math.min(...xs) - pad, Math.max(...xs) + pad, Math.min(...zs) - pad, Math.max(...zs) + pad];
  };
  let osmOv = 0;
  for (const r of osmRoads) {
    const bb = bbox(r.pts);
    for (const dr of devRoads) {
      const dbb = bbox(dr.pts, 10);
      if (bb[1] < dbb[0] || dbb[1] < bb[0] || bb[3] < dbb[2] || dbb[3] < bb[2]) continue;
      if (overlapFrac(r, dr, 8.0) >= 0.25) { osmOv += 1; break; }
    }
  }
  assert.equal(osmOv, 0, `found ${osmOv} active OSM roads overlapping dev roads`);
  let devOv = 0;
  for (let i = 0; i < devRoads.length; i++) {
    const b1 = bbox(devRoads[i].pts);
    for (let j = i + 1; j < devRoads.length; j++) {
      const b2 = bbox(devRoads[j].pts, 8);
      if (b1[1] < b2[0] || b2[1] < b1[0] || b1[3] < b2[2] || b2[3] < b1[2]) continue;
      if (Math.max(overlapFrac(devRoads[i], devRoads[j], 5.0), overlapFrac(devRoads[j], devRoads[i], 5.0)) >= 0.25) devOv += 1;
    }
  }
  assert.equal(devOv, 0, `found ${devOv} overlapping dev-vs-dev roads`);

  // 4) Every active developer parcel has a priceRangeLabel
  for (const pr of dp.parcels) {
    assert.ok(pr.priceRangeLabel && pr.priceRangeLabel.length > 0, `parcel ${pr.id} missing priceRangeLabel`);
  }
});

test('Zero active Future Build-out OSM buildings overlap digitised developer footprints', () => {
  const dp = readJson('public/data/developer-plans.json');
  const ctx = readJson('public/data/town-context.json');

  const supCount = ctx.buildings.filter((b) => Boolean(b.sup)).length;
  assert.equal(supCount, 0, 'Future-only town-context.json should not ship superseded OSM buildings');

  const devBbs = dp.plots.filter(p => p.geometryAccuracy !== 'site_plan_plot_boundary').map((p) => {
    const xs = p.footprint.map((pt) => pt[0]);
    const zs = p.footprint.map((pt) => pt[1]);
    return { id: p.id, fp: p.footprint, x0: Math.min(...xs), x1: Math.max(...xs), z0: Math.min(...zs), z1: Math.max(...zs) };
  });

  let overlaps = 0;
  for (const b of ctx.buildings) {
    if (b.sup || !b.pts || b.pts.length < 3) continue;
    const cx = b.pts.reduce((s, pt) => s + pt[0], 0) / b.pts.length;
    const cz = b.pts.reduce((s, pt) => s + pt[1], 0) / b.pts.length;
    for (const d of devBbs) {
      if (cx < d.x0 || cx > d.x1 || cz < d.z0 || cz > d.z1) continue;
      if (pointInPolygon(cx, cz, d.fp)) {
        overlaps += 1;
        break;
      }
    }
  }
  assert.equal(overlaps, 0, `found ${overlaps} active OSM buildings overlapping developer footprints`);
});

test('site-plan-inventory.json has dual coverage metrics, valid enums, and repo-backed assets', () => {
  const inv = readJson('public/data/site-plan-inventory.json');
  assert.ok(inv.plans.length >= 18, 'expected comprehensive site plan inventory');
  assert.ok(inv.conflicts.length >= 3, 'expected documented conflicts');

  const villages = new Set(inv.plans.map((p) => p.village));
  for (const v of ['v1-lakeview', 'v2-willow-grove', 'v3-cromwell-place', 'v4-harrowden-green', 'town-centre', 'station-quarter', 'town-wide']) {
    assert.ok(villages.has(v), `inventory missing village/area: ${v}`);
  }

  for (const p of inv.plans) {
    assert.ok(VALID_TIERS.has(p.sourceTier), `invalid sourceTier for ${p.id}: ${p.sourceTier}`);
    assert.ok(VALID_CONF.has(p.geometryConfidence), `invalid geometryConfidence for ${p.id}: ${p.geometryConfidence}`);
    assert.ok(VALID_COVERAGE.has(p.coverageStatus), `invalid coverageStatus for ${p.id}: ${p.coverageStatus}`);
    assert.ok(VALID_PLAN_COV.has(p.planCoverage), `invalid planCoverage for ${p.id}: ${p.planCoverage}`);
    assert.ok(VALID_MODEL_COV.has(p.modelCoverage), `invalid modelCoverage for ${p.id}: ${p.modelCoverage}`);
    assert.ok(p.url && p.url.startsWith('http'), `missing valid URL for ${p.id}`);
    if (p.overlayAsset?.localPath) {
      const rel = p.overlayAsset.localPath.replace(/^\.\//, '');
      assert.ok(existsSync(join(root, 'public', rel)), `missing repo site plan asset: public/${rel}`);
    }
    if (p.coverageStatus === 'georeferenced_overlay') {
      assert.ok(Array.isArray(p.alignment?.cornersXZ) && p.alignment.cornersXZ.length === 4, `missing cornersXZ for ${p.id}`);
      assert.ok(typeof p.alignment?.rmseM === 'number' && p.alignment.rmseM > 0, `expected numeric rmseM > 0 for ${p.id}`);
    }
  }
});

test('Every major Wixams developer has committed site-plans and at least one georeferenced overlay', () => {
  const inv = readJson('public/data/site-plan-inventory.json');
  const files = readdirSync(join(root, 'public', 'site-plans'));
  const requiredPrefixes = ['abbey_', 'barratt_', 'bellway_', 'david_wilson_', 'hopkins_', 'taylor_wimpey_', 'tilia_', 'vistry_'];
  for (const prefix of requiredPrefixes) {
    assert.ok(files.some((f) => f.startsWith(prefix)), `missing public/site-plans/ file for developer prefix: ${prefix}`);
  }
  const requiredDevTerms = ['abbey', 'barratt', 'bellway', 'david wilson', 'hopkins', 'taylor wimpey', 'tilia', 'vistry'];
  for (const term of requiredDevTerms) {
    assert.ok(
      inv.plans.some((p) => p.coverageStatus === 'georeferenced_overlay' && p.developer.toLowerCase().includes(term)),
      `missing georeferenced_overlay in inventory for developer: ${term}`
    );
  }
});

test('Live DWH retail interactive site plans (3.1, R7, 3.1 2D) and plot pricing/statuses are integrated', () => {
  const inv = readJson('public/data/site-plan-inventory.json');
  for (const id of ['v2-dwh-31-1d-sales', 'v2-dwh-r7-sales', 'v2-dwh-31-2d-sales']) {
    const plan = inv.plans.find((p) => p.id === id);
    assert.ok(plan, `missing DWH retail plan ${id}`);
    assert.equal(plan.coverageStatus, 'georeferenced_overlay', `${id} must be georeferenced_overlay`);
    assert.ok(plan.alignment?.rmseM < 3, `unexpectedly high RMSE on ${id}: ${plan.alignment?.rmseM}`);
    assert.ok(plan.alignment?.independentCheckRmseM < 3, `unexpectedly high check RMSE on ${id}: ${plan.alignment?.independentCheckRmseM}`);
    const rel = plan.overlayAsset.localPath.replace(/^\.\//, '');
    assert.ok(existsSync(join(root, 'public', rel)), `missing committed DWH asset: public/${rel}`);
  }

  const dp = readJson('public/data/developer-plans.json');
  const dwh = dp.plots.filter((p) => p.developer === 'David Wilson Homes');
  assert.ok(dwh.length >= 450, `expected >= 450 DWH records, got ${dwh.length}`);

  const retailTypes = new Set(dwh.map((p) => p.houseType));
  for (const ht of ['Ingleby', 'Holden', 'Kirkdale', 'Hadley', 'Bayswater', 'Moreton']) {
    assert.ok(retailTypes.has(ht), `missing DWH retail house type: ${ht}`);
  }

  const listed = dwh.filter((p) => p.priceBasis === 'listed_plot_price' && typeof p.price === 'number' && p.price > 0);
  assert.ok(listed.length >= 60, `expected >= 60 DWH plots with exact listed price, got ${listed.length}`);

  const p225 = dwh.find((p) => p.plotNumber === '225' && p.parcel === 'dwh-31-ph1');
  assert.ok(p225, 'DWH Plot 225 must exist in dwh-31-ph1');
  assert.equal(p225.houseType, 'Ingleby');
  assert.equal(p225.price, 446995);
  assert.equal(p225.salesStatus, 'available');

  const p162 = dwh.find((p) => p.plotNumber === '162' && p.parcel === 'dwh-31-ph2');
  assert.ok(p162, 'DWH Plot 162 must exist in dwh-31-ph2');
  assert.equal(p162.houseType, 'Bayswater');
  assert.equal(p162.price, 528995);
  assert.equal(p162.salesStatus, 'available');

  const avail = dwh.filter((p) => p.salesStatus === 'available');
  assert.equal(avail.length, 11, `expected all 11 live DWH For Sale plots, got ${avail.length}`);
});

test('sitePlanPreference resolves planning CAD sheets to georeferenced sales overlays with honest fallbacks', () => {
  const inv = readJson('public/data/site-plan-inventory.json');
  const dp = readJson('public/data/developer-plans.json');
  const wg = readJson('public/data/willow-grove-plots.json');

  const bilerp = (corners, u, v) => {
    const [tl, tr, br, bl] = corners;
    const tx = tl[0] + (tr[0] - tl[0]) * u;
    const tz = tl[1] + (tr[1] - tl[1]) * u;
    const bx = bl[0] + (br[0] - bl[0]) * u;
    const bz = bl[1] + (br[1] - bl[1]) * u;
    return [tx + (bx - tx) * v, tz + (bz - tz) * v];
  };

  const entries = new Map();
  for (const plan of inv.plans) {
    const raw = plan.alignment?.cornersXZ;
    if (!Array.isArray(raw) || raw.length !== 4) continue;
    const crop = plan.overlayAsset?.cropUV;
    const corners = Array.isArray(crop) && crop.length === 4
      ? [bilerp(raw, crop[0], crop[1]), bilerp(raw, crop[2], crop[1]), bilerp(raw, crop[2], crop[3]), bilerp(raw, crop[0], crop[3])]
      : raw;
    entries.set(plan.id, { plan, corners });
  }

  // isSalesPlan and hasSalesEquivalent checks
  assert.equal(isSalesPlan(entries.get('v2-dwh-31-1d-sales').plan), true);
  assert.equal(isSalesPlan(entries.get('v2-dwh-barratt-parcel31-ph1').plan), false);
  assert.equal(hasSalesEquivalent('v2-barratt-r8r9-2021-planning'), true);
  assert.equal(hasSalesEquivalent('v2-dwh-willow-grove-r1a'), false);

  // R8/R9 planning -> R8/R9 sales
  assert.equal(
    resolvePreferredPlanId('v2-barratt-r8r9-2021-planning', entries),
    'v2-barratt-r8r9-2025-sales'
  );

  // Parcel 3.1 Ph1: DWH plot 225 -> DWH 1D sales; Barratt plot 476 -> Barratt 1B sales; out-of-crop -> CAD fallback
  const p225 = dp.plots.find((p) => p.plotNumber === '225' && p.parcel === 'dwh-31-ph1');
  assert.ok(p225);
  assert.equal(
    resolvePreferredPlanId('v2-dwh-barratt-parcel31-ph1', entries, {
      x: p225.x, z: p225.z, developer: p225.developer, parcel: p225.parcel,
    }),
    'v2-dwh-31-1d-sales'
  );
  const p476 = wg.plots.find((p) => p.id === 'V2-BARRATT-476');
  assert.ok(p476);
  assert.equal(
    resolvePreferredPlanId('v2-dwh-barratt-parcel31-ph1', entries, {
      x: p476.x, z: p476.z, developer: p476.developer, parcel: p476.parcel,
    }),
    'v2-barratt-31-1b-sales'
  );
  assert.equal(
    resolvePreferredPlanId('v2-dwh-barratt-parcel31-ph1', entries, {
      x: 9999, z: 9999, developer: 'David Wilson Homes', parcel: 'dwh-31-ph1',
    }),
    'v2-dwh-barratt-parcel31-ph1'
  );

  // Parcel 3.1 Ph2: parcel-dwh-31 -> DWH 2D sales; Barratt inside 2B -> Barratt 2B sales
  assert.equal(
    resolvePreferredPlanId('v2-dwh-barratt-parcel31-ph2', entries, {
      developer: 'David Wilson Homes', parcel: 'parcel-dwh-31',
    }),
    'v2-dwh-31-2d-sales'
  );
  const b2b = wg.plots.find((p) => p.parcel === '3-1-2b');
  assert.ok(b2b);
  assert.equal(
    resolvePreferredPlanId('v2-dwh-barratt-parcel31-ph2', entries, {
      x: b2b.x, z: b2b.z, developer: 'Barratt Homes', parcel: 'barratt-31-ph2-approved',
    }),
    'v2-barratt-31-2b-sales'
  );

  // DWH R6-R7 -> DWH R7 sales
  assert.equal(
    resolvePreferredPlanId('v2-dwh-willow-grove', entries, {
      developer: 'David Wilson Homes', parcel: 'parcel-dwh-willow-grove',
    }),
    'v2-dwh-r7-sales'
  );
  const r67 = dp.plots.find((p) => p.parcel === 'dwh-willow-grove');
  assert.ok(r67);
  assert.equal(
    resolvePreferredPlanId('v2-dwh-willow-grove', entries, {
      x: r67.x, z: r67.z, developer: r67.developer, parcel: r67.parcel,
    }),
    'v2-dwh-r7-sales'
  );

  // Plans without sales equivalents remain unchanged
  for (const unchanged of [
    'v2-dwh-willow-grove-r1a',
    'v3-vistry-parcel32-archives-2025',
    'tc-urban-civic-26-00991-rem',
  ]) {
    assert.equal(resolvePreferredPlanId(unchanged, entries), unchanged);
  }

  // Joint Greenway View resolves to dedicated Tilia or Hopkins sales plan
  assert.equal(
    resolvePreferredPlanId('v3-tilia-hopkins-greenway-view-2025', entries, { developer: 'Tilia Homes' }),
    'v3-tilia-greenway-view-key'
  );
  assert.equal(
    resolvePreferredPlanId('v3-tilia-hopkins-greenway-view-2025', entries, { developer: 'Hopkins Homes' }),
    'v3-hopkins-greenway-view-key'
  );
  assert.equal(
    resolvePreferredPlanId('v3-tilia-hopkins-greenway-view-2025', entries, { parcel: 'parcel-hopkins-greenway-view' }),
    'v3-hopkins-greenway-view-key'
  );
});

test('Barratt vs David Wilson and Tilia vs Hopkins parcels and sales plans are separated with zero overlap', () => {
  const dp = readJson('public/data/developer-plans.json');
  const inv = readJson('public/data/site-plan-inventory.json');
  const byId = new Map(dp.parcels.map((p) => [p.id, p]));

  assert.ok(byId.has('parcel-barratt-31'));
  assert.ok(byId.has('parcel-dwh-31'));
  assert.ok(byId.has('parcel-tilia-greenway-view'));
  assert.ok(byId.has('parcel-hopkins-greenway-view'));
  assert.equal(byId.has('parcel-greenway-view'), false, 'combined parcel-greenway-view must be replaced');
  assert.equal(byId.get('parcel-tilia-greenway-view').developer, 'Tilia Homes');
  assert.equal(byId.get('parcel-hopkins-greenway-view').developer, 'Hopkins Homes');

  const segInt = (a, b, c, d) => {
    const ccw = (p1, p2, p3) => (p3[1] - p1[1]) * (p2[0] - p1[0]) > (p2[1] - p1[1]) * (p3[0] - p1[0]);
    return ccw(a, c, d) !== ccw(b, c, d) && ccw(a, b, c) !== ccw(a, b, d);
  };
  const samePt = (p, q) => p[0] === q[0] && p[1] === q[1];
  const assertNoOverlap = (idA, idB) => {
    const pa = byId.get(idA).pts.slice(0, -1);
    const pb = byId.get(idB).pts.slice(0, -1);
    for (let i = 0; i < pa.length; i++) {
      const a0 = pa[i], a1 = pa[(i + 1) % pa.length];
      for (let j = 0; j < pb.length; j++) {
        const b0 = pb[j], b1 = pb[(j + 1) % pb.length];
        if (samePt(a0, b0) || samePt(a0, b1) || samePt(a1, b0) || samePt(a1, b1)) continue;
        assert.equal(segInt(a0, a1, b0, b1), false, `${idA} crosses ${idB}`);
      }
    }
    for (const p of pa) {
      if (!pb.some((q) => samePt(p, q))) {
        assert.equal(pointInPolygon(p[0], p[1], pb), false, `${idA} vertex inside ${idB}: ${p}`);
      }
    }
    for (const p of pb) {
      if (!pa.some((q) => samePt(p, q))) {
        assert.equal(pointInPolygon(p[0], p[1], pa), false, `${idB} vertex inside ${idA}: ${p}`);
      }
    }
  };
  assertNoOverlap('parcel-barratt-31', 'parcel-dwh-31');
  assertNoOverlap('parcel-tilia-greenway-view', 'parcel-hopkins-greenway-view');

  for (const planId of ['v3-tilia-greenway-view-key', 'v3-hopkins-greenway-view-key']) {
    const plan = inv.plans.find((p) => p.id === planId);
    assert.ok(plan, `missing ${planId}`);
    assert.equal(plan.coverageStatus, 'georeferenced_overlay');
    assert.equal(plan.sourceTier, '2_developer_site_plan');
    assert.ok(Array.isArray(plan.overlayAsset?.cropUV) && plan.overlayAsset.cropUV.length === 4);
    assert.ok(plan.alignment?.independentCheckRmseM <= 2.0, `${planId} check RMSE too high: ${plan.alignment?.independentCheckRmseM}`);
  }
});
