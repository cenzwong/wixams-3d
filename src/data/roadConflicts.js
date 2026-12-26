// The audit records the worst carriageway intersection per building.
// Keep both source geometries intact and avoid implying a surveyed roof.
export function markRoadConflicts(plots, hits) {
  const conflicts = new Map();
  for (const h of hits) {
    const cromwell = h.parcel === 'cromwell-place-tw' && h.source === 'osm';
    const willow = ['barratt-31-ph1-approved', 'barratt-31-ph2-approved'].includes(h.parcel)
      && h.source === 'developer_site_plan' && /^wg3[12]b-/.test(h.roadId || '');
    if (!cromwell && !willow) continue;
    const sources = cromwell ? 'Taylor Wimpey plan and OpenStreetMap' : h.roadId.startsWith('wg32b-') ? 'Building and road traces on the approved layout' : 'Approved layout and sales plan';
    const road = h.roadName || h.roadId || 'unnamed road';
    conflicts.set(h.id, { parcel: h.parcel, note: `${sources} disagree at ${road}. The amber footprint shows the plan location only. Actual position unverified.` });
  }
  return plots.map(plot => {
    const hit = conflicts.get(plot.id);
    return hit && hit.parcel === plot.parcel ? { ...plot, roadConflict: hit.note } : plot;
  });
}
