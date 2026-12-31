// The audit records the worst carriageway intersection per building.
// Keep both source geometries intact and avoid implying a surveyed roof.
export function markRoadConflicts(plots, hits) {
  const conflicts = new Map();
  for (const h of hits) {
    const sources = h.source === 'osm' ? 'Building plan and OpenStreetMap' : 'Building and road traces';
    const road = h.roadName || h.roadId || 'unnamed road';
    conflicts.set(h.id, { parcel: h.parcel, note: `${sources} disagree at ${road}. The amber footprint shows the plan location only. Actual position unverified.` });
  }
  return plots.map(plot => {
    const hit = conflicts.get(plot.id);
    return hit && hit.parcel === plot.parcel ? { ...plot, roadConflict: hit.note } : plot;
  });
}
