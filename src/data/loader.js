/**
 * Parallel loader for static Wixams datasets using relative ./data/ paths
 * so the application works identically at / and /wixams-3d/ (GitHub Pages).
 */
export async function loadWixamsData(onProgress) {
  const files = [
    ['zones', './data/town-zones.geojson', 'Village & planning zones'],
    ['context', './data/town-context.json', 'Buildings, roads & landscape'],
    ['plots', './data/willow-grove-plots.json', 'Willow Grove plots'],
    ['developerPlans', './data/developer-plans.json', 'Developer parcels & Town Centre'],
    ['sitePlanInventory', './data/site-plan-inventory.json', 'Site plan inventory'],
    ['siteDetails', './data/site-details.json', 'Gardens, fences & landscaping'],
    ['sources', './data/sources-summary.json', 'Source inventory'],
  ];

  let done = 0;
  const results = {};

  await Promise.all(
    files.map(async ([key, url, label]) => {
      const resp = await fetch(url);
      if (!resp.ok) {
        throw new Error(`Failed to load ${label} (${url}): HTTP ${resp.status}`);
      }
      results[key] = await resp.json();
      done += 1;
      if (onProgress) onProgress(done / files.length, label);
    })
  );

  results.siteDetails = reviewedSiteDetails(results.siteDetails);
  return results;
}

const POLYGON_EPSILON = 1e-9;

function samePoint(a, b) {
  return Math.hypot(a[0] - b[0], a[1] - b[1]) <= POLYGON_EPSILON;
}

function orientation(a, b, c) {
  const value = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
  return Math.abs(value) <= POLYGON_EPSILON ? 0 : value > 0 ? 1 : -1;
}

function pointOnSegment(p, a, b) {
  return orientation(a, b, p) === 0 &&
    p[0] >= Math.min(a[0], b[0]) - POLYGON_EPSILON &&
    p[0] <= Math.max(a[0], b[0]) + POLYGON_EPSILON &&
    p[1] >= Math.min(a[1], b[1]) - POLYGON_EPSILON &&
    p[1] <= Math.max(a[1], b[1]) + POLYGON_EPSILON;
}

function segmentsIntersect(a, b, c, d) {
  const o1 = orientation(a, b, c);
  const o2 = orientation(a, b, d);
  const o3 = orientation(c, d, a);
  const o4 = orientation(c, d, b);
  if (o1 * o2 < 0 && o3 * o4 < 0) return true;
  return (o1 === 0 && pointOnSegment(c, a, b)) ||
    (o2 === 0 && pointOnSegment(d, a, b)) ||
    (o3 === 0 && pointOnSegment(a, c, d)) ||
    (o4 === 0 && pointOnSegment(b, c, d));
}

function hasInvalidGardenRing(points) {
  const ring = points.slice();
  if (ring.length > 3 && samePoint(ring[0], ring.at(-1))) ring.pop();
  if (ring.length < 3) return true;

  let twiceArea = 0;
  for (let i = 0; i < ring.length; i++) {
    const a = ring[i];
    const b = ring[(i + 1) % ring.length];
    if (samePoint(a, b)) return true;
    twiceArea += a[0] * b[1] - b[0] * a[1];
  }
  if (Math.abs(twiceArea) <= POLYGON_EPSILON) return true;

  for (let i = 0; i < ring.length; i++) {
    const a = ring[i];
    const b = ring[(i + 1) % ring.length];
    for (let j = i + 1; j < ring.length; j++) {
      if (j === i + 1 || (i === 0 && j === ring.length - 1)) continue;
      if (segmentsIntersect(a, b, ring[j], ring[(j + 1) % ring.length])) return true;
    }
  }
  return false;
}

// Keep source candidates in the dataset for QA. All views, including walking
// collisions and the area readout, consume the same published geometry.
export function reviewedSiteDetails(details) {
  const point = p => Array.isArray(p) && p.length === 2 && p.every(Number.isFinite);
  const key = (a,b) => JSON.stringify([a,b].sort());
  const gardens = (details.gardens || []).filter(g =>
    g.reviewStatus === 'indicative' && g.plotId && g.sourceSheet &&
    !g.conflict && !g.blockId && Array.isArray(g.pts) &&
    g.pts.length >= 3 && g.pts.every(point) && !hasInvalidGardenRing(g.pts));
  // The first edge is the house wall. Only exposed edges may be fences.
  const exposed = new Set();
  for (const {pts} of gardens) {
    for (let i=1; i<pts.length; i++) exposed.add(key(pts[i],pts[(i+1)%pts.length]));
  }
  const fences = (details.fences || []).filter(f =>
    f.reviewStatus === 'indicative' && point(f.p0) && point(f.p1) &&
    exposed.delete(key(f.p0,f.p1)));
  return {...details, gardens, fences};
}
