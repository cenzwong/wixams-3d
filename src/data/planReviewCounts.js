// Counts model QA flags by source plan. They are review prompts, not survey findings.
export function planReviewCounts(audit, plots) {
  const planByPlot = new Map(plots.map(p => [p.id, p.sitePlanId]));
  const counts = new Map();
  const entry = id => {
    if (!id) return null;
    if (!counts.has(id)) counts.set(id, { roads: 0, roofs: 0 });
    return counts.get(id);
  };
  for (const hit of audit.carriagewayHits || []) {
    const row = entry(hit.sitePlanId || planByPlot.get(hit.id));
    if (row) row.roads++;
  }
  for (const hit of audit.buildingOverlaps?.topGenuine || []) {
    for (const id of new Set([planByPlot.get(hit.a), planByPlot.get(hit.b)])) {
      const row = entry(id);
      if (row) row.roofs++;
    }
  }
  return counts;
}
