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

// Keep source candidates in the dataset for QA. All views, including walking
// collisions and the area readout, consume the same published geometry.
export function reviewedSiteDetails(details) {
  const point = p => Array.isArray(p) && p.length === 2 && p.every(Number.isFinite);
  const key = (a,b) => JSON.stringify([a,b].sort());
  const gardens = (details.gardens || []).filter(g =>
    g.reviewStatus === 'indicative' && g.plotId && g.sourceSheet &&
    !g.conflict && !g.blockId && Array.isArray(g.pts) &&
    g.pts.length >= 3 && g.pts.every(point));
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
