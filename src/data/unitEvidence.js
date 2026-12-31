// Raster components do not establish a verified apartment schedule.
export function unitCountLabel(plot) {
  if (!(plot?.unitCount > 1)) return null;
  return plot.unitCountBasis === 'estimated_from_raster_area'
    ? '~'+plot.unitCount+' units · area estimate'
    : plot.unitCount+' units';
}

const rasterPlans = new Set([
  'v4-bellway-brook-meadows-2026', 'v3-taylor-wimpey-ph1',
  'v3-taylor-wimpey-ph2', 'v3-vistry-parcel32-archives-2025'
]);
export function hasRasterUnitEstimates(planId) {
  return rasterPlans.has(planId);
}
