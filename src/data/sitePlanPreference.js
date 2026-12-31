/**
 * Pure helper utilities for preferring developer sales site plans
 * (`sourceTier === '2_developer_site_plan'`) over Tier-1 approved planning CAD
 * sheets when a georeferenced sales overlay exists, while falling back cleanly
 * to the planning/archive sheet where no sales overlay exists or when a plot
 * falls outside the sales sheet's cropped extent.
 */

export function pointInQuadXZ(x, z, corners) {
  let inside = false;
  for (let i = 0, j = corners.length - 1; i < corners.length; j = i++) {
    const [xi, zi] = corners[i];
    const [xj, zj] = corners[j];
    if ((zi > z) !== (zj > z) && x < ((xj - xi) * (z - zi)) / ((zj - zi) || 1e-12) + xi) {
      inside = !inside;
    }
  }
  return inside;
}

export function isSalesPlan(plan) {
  return plan?.sourceTier === '2_developer_site_plan';
}

const SALES_EQUIVALENTS = new Set([
  'v2-barratt-r8r9-2021-planning',
  'v2-dwh-barratt-parcel31-ph1',
  'v2-dwh-barratt-parcel31-ph2',
  'v2-dwh-willow-grove',
  'v2-dwh-barratt-willow-grove-2024',
  'v2-dwh-overall-nov25',
  'v3-tilia-hopkins-greenway-view-2025',
  'v3-abbey-parcel34-2022-planning',
  'v3-taylor-wimpey-parcel35-2022-planning',
  'v4-bellway-parcel4-2024-planning',
]);

export function hasSalesEquivalent(planId) {
  return SALES_EQUIVALENTS.has(planId);
}

export function getPlanVersionMeta(plan) {
  const tier = plan?.sourceTier;
  if (tier === '2_developer_site_plan') {
    return { kind: 'sales', label: 'Sales Plan', badgeClass: 'is-sales', sortRank: 0 };
  }
  if (tier === '1_approved_planning') {
    return { kind: 'planning', label: 'Planning CAD', badgeClass: 'is-planning', sortRank: 1 };
  }
  if (tier === '3_brochure_elevation') {
    return { kind: 'brochure', label: 'Brochure', badgeClass: '', sortRank: 2 };
  }
  if (tier === '4_masterplan') {
    return { kind: 'masterplan', label: 'Masterplan', badgeClass: '', sortRank: 3 };
  }
  return { kind: 'other', label: 'Source Plan', badgeClass: '', sortRank: 4 };
}

function getSalesCandidates(planId, { developer, parcel } = {}) {
  const devLower = String(developer || '').toLowerCase();
  const parLower = String(parcel || '').toLowerCase();
  const isBarratt =
    devLower.includes('barratt')
    || parLower.startsWith('barratt')
    || parLower.startsWith('3-1-');
  const isHopkins = devLower.includes('hopkins') && !devLower.includes('tilia')
    || parLower.includes('hopkins');
  const isTilia = devLower.includes('tilia') && !devLower.includes('hopkins')
    || parLower.includes('tilia');

  switch (planId) {
    case 'v2-barratt-r8r9-2021-planning':
      return ['v2-barratt-r8r9-2025-sales'];
    case 'v2-dwh-barratt-parcel31-ph1':
      return isBarratt
        ? ['v2-barratt-31-1b-sales']
        : ['v2-dwh-31-1d-sales', 'v2-barratt-31-1b-sales'];
    case 'v2-dwh-barratt-parcel31-ph2':
      return isBarratt
        ? ['v2-barratt-31-2b-sales']
        : ['v2-dwh-31-2d-sales', 'v2-barratt-31-2b-sales'];
    case 'v2-dwh-willow-grove':
      return ['v2-dwh-r7-sales'];
    case 'v2-dwh-barratt-willow-grove-2024':
      return ['v2-dwh-r7-sales', 'v2-barratt-r8r9-2025-sales'];
    case 'v2-dwh-overall-nov25':
      return ['v2-dwh-31-2d-sales', 'v2-barratt-31-2b-sales'];
    case 'v3-tilia-hopkins-greenway-view-2025':
      if (isHopkins) return ['v3-hopkins-greenway-view-key', 'v3-tilia-greenway-view-key'];
      if (isTilia) return ['v3-tilia-greenway-view-key', 'v3-hopkins-greenway-view-key'];
      return ['v3-tilia-greenway-view-key', 'v3-hopkins-greenway-view-key'];
    case 'v3-abbey-parcel34-2022-planning':
      return ['v3-abbey-royal-gardens-svg'];
    case 'v3-taylor-wimpey-parcel35-2022-planning':
      return ['v3-taylor-wimpey-ph2', 'v3-taylor-wimpey-ph1'];
    case 'v4-bellway-parcel4-2024-planning':
      return ['v4-bellway-brook-meadows-2026'];
    default:
      return [];
  }
}

export function resolvePreferredPlanId(planId, entriesMap, { x, z, developer, parcel } = {}) {
  if (!planId) return null;
  if (!entriesMap?.has(planId)) return planId;

  const baseEntry = entriesMap.get(planId);
  if (!hasSalesEquivalent(planId) && isSalesPlan(baseEntry.plan)) return planId;

  const candidates = getSalesCandidates(planId, { developer, parcel })
    .map((id) => entriesMap.get(id))
    .filter((entry) => entry && entry.plan?.coverageStatus === 'georeferenced_overlay');

  if (!candidates.length) return planId;

  if (typeof x === 'number' && typeof z === 'number') {
    const match = candidates.find((cand) => Array.isArray(cand.corners) && pointInQuadXZ(x, z, cand.corners));
    return match ? match.plan.id : planId;
  }

  return candidates[0].plan.id;
}
