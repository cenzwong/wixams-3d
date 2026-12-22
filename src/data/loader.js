/**
 * Parallel loader for static Wixams datasets using relative ./data/ paths
 * so the application works identically at / and /wixams-3d/ (GitHub Pages).
 */
export async function loadWixamsData(onProgress) {
  const files = [
    ['zones', './data/town-zones.geojson', 'Village & planning zones'],
    ['context', './data/town-context.json', 'Buildings, roads & landscape'],
    ['plots', './data/willow-grove-plots.json', 'Willow Grove plots'],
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

  return results;
}
