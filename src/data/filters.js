import {houseTypeDisplayLabel,plotDisplayLabel} from './plotLabels.js';

/**
 * Status metadata, Developer & Price color dictionaries, independent filtering,
 * and unified search for Wixams 3D Future Build-out Explorer.
 */

export const PLANNING_STYLES = {
  reserved_matters_approved: { label: 'RM Approved', color: '#2e6f56', hex: 0x2e6f56 },
  outline_approved: { label: 'Outline Approved', color: '#4c8fb0', hex: 0x4c8fb0 },
  proposed: { label: 'Proposed / Pending', color: '#c4832b', hex: 0xc4832b },
  superseded: { label: 'Superseded', color: '#8a7a9c', hex: 0x8a7a9c },
  unknown_revision: { label: 'Revision Unknown', color: '#7d868c', hex: 0x7d868c },
};

export const CONSTRUCTION_STYLES = {
  completed: { label: 'Completed (OSM)', color: '#2d6a4f', hex: 0x2d6a4f },
  under_construction: { label: 'Under Construction', color: '#d97724', hex: 0xd97724 },
  planned: { label: 'Planned / Not Built', color: '#7892a8', hex: 0x7892a8 },
  site_preparation: { label: 'Site Prep', color: '#e0b03b', hex: 0xe0b03b },
  not_started: { label: 'Not Started', color: '#8fa3ad', hex: 0x8fa3ad },
  unknown: { label: 'Unknown / Unverified', color: '#8d9196', hex: 0x8d9196 },
};

export const DEVELOPER_STYLES = {
  'Barratt Homes': { label: 'Barratt Homes', color: '#b96048', hex: 0xb96048 },
  'David Wilson Homes': { label: 'David Wilson Homes', color: '#8d5284', hex: 0x8d5284 },
  'Tilia Homes': { label: 'Tilia Homes', color: '#2e867a', hex: 0x2e867a },
  'Hopkins Homes': { label: 'Hopkins Homes', color: '#3a6cac', hex: 0x3a6cac },
  'Tilia & Hopkins (Affordable)': { label: 'Tilia & Hopkins (Affordable)', color: '#6b9ebb', hex: 0x6b9ebb },
  'Abbey New Homes': { label: 'Abbey New Homes', color: '#c4842a', hex: 0xc4842a },
  'Taylor Wimpey': { label: 'Taylor Wimpey', color: '#ac4462', hex: 0xac4462 },
  'Vistry / Amplius': { label: 'Vistry / Amplius', color: '#6a8a3e', hex: 0x6a8a3e },
  'Bellway Homes': { label: 'Bellway Homes', color: '#487ea4', hex: 0x487ea4 },
  'Urban&Civic (Proposed)': { label: 'Town Centre (Proposed)', color: '#d48224', hex: 0xd48224 },
  'Unallocated (Future)': { label: 'Unallocated (Future)', color: '#b89a56', hex: 0xb89a56 },
};

export const PRICE_STYLES = {
  under_300k: { label: 'Under £300k', color: '#2f8a68', hex: 0x2f8a68 },
  '300k_400k': { label: '£300k – £400k', color: '#3d7da8', hex: 0x3d7da8 },
  '400k_500k': { label: '£400k – £500k', color: '#d18b2a', hex: 0xd18b2a },
  over_500k: { label: '£500k+', color: '#a84255', hex: 0xa84255 },
  guide_only: { label: 'House-type guide', color: '#7b74a8', hex: 0x7b74a8 },
  unpriced: { label: 'No plot price', color: '#8f969a', hex: 0x8f969a },
};

export const SALES_STYLES = {
  available: { label: 'For Sale', color: '#2c8a56', hex: 0x2c8a56 },
  reserved: { label: 'Reserved', color: '#d6901f', hex: 0xd6901f },
  sold: { label: 'Sold / Completed', color: '#3b6594', hex: 0x3b6594 },
  not_released: { label: 'Coming Soon', color: '#8374a8', hex: 0x8374a8 },
  not_applicable: { label: 'Not For Sale', color: '#6e7b7e', hex: 0x6e7b7e },
  withdrawn: { label: 'Withdrawn', color: '#b04e4e', hex: 0xb04e4e },
  unknown: { label: 'Unknown', color: '#9ca3a8', hex: 0x9ca3a8 },
};

export const CONFIDENCE_STYLES = {
  verified_approved: { label: 'Verified / Approved', color: '#236b54', hex: 0x236b54 },
  developer_illustrative: { label: 'Developer Illustrative', color: '#c4832b', hex: 0xc4832b },
  masterplan_conceptual: { label: 'Masterplan Conceptual', color: '#5c7f99', hex: 0x5c7f99 },
  inferred_schematic: { label: 'Inferred / Schematic', color: '#8a9196', hex: 0x8a9196 },
  missing: { label: 'Missing Data', color: '#b55b5b', hex: 0xb55b5b },
};

export const ACCURACY_STYLES = {
  site_plan_plot_boundary: { label: 'Site-plan plot boundary', color: '#728b82', hex: 0x728b82 },
  osm_footprint_matched: { label: 'OSM Footprint Matched', color: '#236b54', hex: 0x236b54 },
  site_plan_gcp_aligned: { label: 'Site-Plan GCP Aligned', color: '#c4832b', hex: 0xc4832b },
  masterplan_conceptual: { label: 'Masterplan Conceptual', color: '#5c7f99', hex: 0x5c7f99 },
  official_residents_map_polygon: { label: 'Community Map Zone', color: '#4c7e91', hex: 0x4c7e91 },
};

export const VISUAL_MODES = [
  { id: 'developer', label: 'Developer' },
  { id: 'price', label: 'Price' },
  { id: 'natural', label: 'Natural' },
  { id: 'planning', label: 'Planning' },
  { id: 'sales', label: 'Sales' },
];

export function getPriceTier(plot) {
  if (!plot || plot.priceBasis === 'development_guide') return 'unpriced';
  if (typeof plot.price === 'number' && plot.price > 0) {
    if (plot.price < 300000) return 'under_300k';
    if (plot.price < 400000) return '300k_400k';
    if (plot.price < 500000) return '400k_500k';
    return 'over_500k';
  }
  const lo = plot.priceGuideMin;
  const hi = plot.priceGuideMax;
  if (typeof lo === 'number' && lo > 0 && typeof hi === 'number' && hi > 0) {
    return 'guide_only';
  }
  return 'unpriced';
}

export function formatPlotPrice(plot) {
  if (!plot || plot.priceBasis === 'development_guide') return 'Plot price unknown';
  if (plot.priceBasis === 'listed_plot_price' && plot.price > 0) {
    return '£' + plot.price.toLocaleString('en-GB') + ' asking' +
      (plot.salesObservedAt ? ' · ' + plot.salesObservedAt : '');
  }
  if (plot.priceFormatted) return plot.priceFormatted;
  if (typeof plot.price === 'number' && plot.price > 0) {
    return `£${plot.price.toLocaleString('en-GB')}`;
  }
  if (typeof plot.priceGuideMin === 'number' && typeof plot.priceGuideMax === 'number') {
    if (plot.priceGuideMin === plot.priceGuideMax) {
      return `~£${Math.round(plot.priceGuideMin / 1000)}k (guide)`;
    }
    return `£${Math.round(plot.priceGuideMin / 1000)}k – £${Math.round(plot.priceGuideMax / 1000)}k (guide)`;
  }
  return 'Price TBC';
}

export function getPriceSourceLinkLabel(priceBasis) {
  if (priceBasis === 'house_type_guide') return 'Publisher house-type guide';
  if (priceBasis === 'development_guide') return 'Publisher development guide';
  return 'Publisher listing';
}

export function getPriceSourceLinkUrl(plot) {
  if (typeof plot?.priceSourceUrl === 'string') return plot.priceSourceUrl;
  const isCurrentBellwayTailorGuide = plot?.priceBasis === 'house_type_guide'
    && plot?.developer === 'Bellway Homes'
    && plot?.developmentName === 'Brook Meadows'
    && plot?.houseType === 'The Tailor'
    && /^https:\/\/(www\.)?bellway\.co\.uk\//.test(plot?.sourceUrl || '');
  return isCurrentBellwayTailorGuide ? plot.sourceUrl : null;
}

export function getPlotStyleForMode(plot, mode) {
  if (mode === 'developer') return DEVELOPER_STYLES[plot.developer] || { label: plot.developer || 'Developer', color: '#6e7b7e', hex: 0x6e7b7e };
  if (mode === 'price') return PRICE_STYLES[getPriceTier(plot)];
  if (mode === 'confidence') return CONFIDENCE_STYLES[plot.geometryConfidence] || CONFIDENCE_STYLES.developer_illustrative;
  if (mode === 'planning') return PLANNING_STYLES[plot.planningStatus] || PLANNING_STYLES.unknown_revision;
  if (mode === 'construction') return CONSTRUCTION_STYLES[plot.constructionStatus] || CONSTRUCTION_STYLES.unknown;
  if (mode === 'sales') return SALES_STYLES[plot.salesStatus] || SALES_STYLES.unknown;
  if (mode === 'accuracy') return ACCURACY_STYLES[plot.geometryAccuracy] || ACCURACY_STYLES.site_plan_gcp_aligned;
  return null;
}

export function getLegendForMode(mode) {
  if (mode === 'natural') {
    return [
      { label: 'Verified Built Homes (OSM)', color: '#dfd6c5' },
      { label: 'Developer Illustrative (Barratt 3.1)', color: '#e3d6c1' },
      { label: 'Plot 476 · Norbury (£409,995)', color: '#23493f' },
      { label: 'Proposed Town Centre (26/00991/REM)', color: '#d48224', dashed: true },
      { label: 'Developer / Masterplan Roads', color: '#646c74' },
    ];
  }
  const map = {
    developer: DEVELOPER_STYLES,
    price: PRICE_STYLES,
    confidence: CONFIDENCE_STYLES,
    planning: PLANNING_STYLES,
    construction: CONSTRUCTION_STYLES,
    sales: SALES_STYLES,
    accuracy: ACCURACY_STYLES,
  }[mode];
  if (!map) return [];
  return Object.entries(map).map(([key, v]) => ({
    key,
    label: v.label,
    color: v.color,
  }));
}

export function filterPlots(plots, criteria = {}) {
  const {
    confidence = 'all',
    planning = 'all',
    construction = 'all',
    sales = 'all',
    houseType = 'all',
    developer = 'all',
    parcel = 'all',
    priceTier = 'all',
  } = criteria;

  return plots.filter((p) => {
    if (confidence !== 'all' && p.geometryConfidence !== confidence) return false;
    if (planning !== 'all' && p.planningStatus !== planning) return false;
    if (construction !== 'all' && p.constructionStatus !== construction) return false;
    if (sales !== 'all' && p.salesStatus !== sales) return false;
    if (houseType !== 'all' && p.houseType !== houseType) return false;
    if (developer !== 'all' && p.developer !== developer) return false;
    if (parcel !== 'all' && p.parcel !== parcel) return false;
    if (priceTier !== 'all' && getPriceTier(p) !== priceTier) return false;
    return true;
  });
}

export function getDevelopers(plots) {
  const set = new Set();
  for (const p of plots) {
    if (p.developer) set.add(p.developer);
  }
  return Array.from(set).sort();
}

export function getHouseTypes(plots) {
  const set = new Set();
  for (const p of plots) {
    if (p.houseType && p.houseType !== 'Unknown') set.add(p.houseType);
  }
  return Array.from(set).sort();
}

export function searchAll(query, plots, zones, streets = [], parcels = []) {
  const q = String(query || '').trim().toLowerCase();
  if (!q) return [];

  const parcelHits = [];
  const otherHits = [];
  const qClean = q.replace(/^plot\s+/i, '');

  // 0. Developer Parcels & Developments (always grouped ABOVE individual plots)
  for (const pr of parcels || []) {
    const name = String(pr.name || '').toLowerCase();
    const dev = String(pr.developer || '').toLowerCase();
    const devName = String(pr.developmentName || '').toLowerCase();
    const id = String(pr.id || '').toLowerCase();
    const isDwhAlias = (q === 'dwh' || q === 'david wilson') && dev.includes('david wilson');
    if (isDwhAlias || name.includes(q) || dev.includes(q) || devName.includes(q) || id.includes(q)) {
      const score = isDwhAlias || dev.startsWith(q) || name.startsWith(q) ? 98 : 92;
      parcelHits.push({
        type: 'parcel',
        score,
        item: pr,
        label: pr.name,
        sub: `${pr.developer} · ${pr.unitSummary || pr.priceRangeLabel || 'Parcel'}`,
      });
    }
  }
  parcelHits.sort((a, b) => b.score - a.score || a.label.localeCompare(b.label));

  // 1. Exact or prefix plot number matches first
  for (const p of plots) {
    const pn = String(p.plotNumber ?? '').toLowerCase();
    const ht = houseTypeDisplayLabel(p).toLowerCase();
    const id = p.plotIdentityStatus ? '' : String(p.id || '').toLowerCase();
    const dev = String(p.developer || '').toLowerCase();
    const devName = String(p.developmentName || '').toLowerCase();
    const priceStr = formatPlotPrice(p);
    if (pn && pn === qClean) {
      otherHits.push({ type: 'plot', score: 100, item: p, label: `${plotDisplayLabel(p)} · ${ht}`, sub: `${p.developer} · ${priceStr}` });
    } else if (pn && pn.startsWith(qClean) && /^\d+$/.test(qClean)) {
      otherHits.push({ type: 'plot', score: 75, item: p, label: `${plotDisplayLabel(p)} · ${ht}`, sub: `${p.developer} · ${priceStr}` });
    } else if (ht.includes(q) || id.includes(q) || dev.includes(q) || devName.includes(q) || (q === 'dwh' && dev.includes('david wilson'))) {
      otherHits.push({ type: 'plot', score: p.isHero ? 90 : 55, item: p, label: `${plotDisplayLabel(p)} · ${ht}`, sub: `${p.developer} · ${priceStr}` });
    }
  }

  // 2. Zones / Villages
  for (const f of zones?.features || []) {
    const pr = f.properties;
    if (pr.category === 'local_authority') continue;
    const name = String(pr.name || '').toLowerCase();
    if (name.includes(q)) {
      otherHits.push({
        type: 'zone',
        score: name.startsWith(q) ? 80 : 60,
        item: f,
        label: pr.name,
        sub: pr.isProposed ? 'Proposed / unbuilt zone' : pr.folder,
      });
    }
  }

  // 3. Street names
  for (const st of streets) {
    const name = String(st.name || '').toLowerCase();
    if (name.includes(q)) {
      otherHits.push({
        type: 'street',
        score: name.startsWith(q) ? 68 : 48,
        item: st,
        label: st.name,
        sub: 'Street',
      });
    }
  }

  otherHits.sort((a, b) => b.score - a.score || a.label.localeCompare(b.label));
  // Keep up to 6 matching parcels guaranteed above up to 12 plot/zone/street hits
  return [...parcelHits.slice(0, 6), ...otherHits.slice(0, 12)];
}

const hasLimit = v => v != null && v !== '';
const upperLimit = v => hasLimit(v) ? Number(v) : Infinity;

// Compare a single full dwelling only. A site footprint is never an internal area.
export function budgetMatch(p, limits = {}) {
  if (!p) return {status:'unknown'};
  const exact = p.priceBasis === 'listed_plot_price';
  const guide = p.priceBasis === 'house_type_guide' || p.priceBasis === 'listed_plot_price_range';
  const lo = exact ? p.price : p.priceGuideMin;
  const hi = exact ? p.price : p.priceGuideMax;
  const unknown = {status:'unknown'};
  if ((!exact && !guide) || !Number.isFinite(lo) || !Number.isFinite(hi) ||
      lo <= 0 || hi < lo || p.unitCount > 1 || (p.sharePercent != null && p.sharePercent !== 100) ||
      /shared|rent|partial/i.test(p.tenure || '') || p.partialShare) return unknown;
  const area = p.internalArea;
  const sqft = area?.source && area.scope === 'unit' && area.basis &&
    Number.isFinite(area.value) &&
    (area.unit === 'm²' ? area.value * 10.7639 : area.unit === 'ft²' ? area.value : null);
  const ref = p.areaReference;
  const useRef = !(Number.isFinite(sqft) && sqft > 0) && limits.areaMode === 'reference' &&
    ref?.unit === 'ft²' && ref.sources?.length && ref.basis &&
    Number.isFinite(ref.min) && Number.isFinite(ref.max) && ref.min > 0 && ref.max >= ref.min;
  const areaLow = useRef ? ref.min : sqft;
  const areaHigh = useRef ? ref.max : sqft;
  const valid = Number.isFinite(areaLow) && areaLow > 0;
  const values = [limits.minPrice,limits.maxPrice,limits.minRate,limits.maxRate].filter(hasLimit).map(Number);
  if (values.some(v => !Number.isFinite(v) || v < 0)) return {status:'outside'};
  const min = Number(limits.minPrice || 0), max = upperLimit(limits.maxPrice);
  let start = Math.max(lo,min), end = Math.min(hi,max);
  if (start > end) return {status:'outside'};
  if (hasLimit(limits.minRate) || hasLimit(limits.maxRate)) {
    if (!valid) return unknown;
    start = Math.max(start,Number(limits.minRate || 0)*areaLow);
    end = Math.min(end,upperLimit(limits.maxRate)*areaHigh);
    if (start > end) return {status:'outside'};
  }
  return {status: useRef && (hasLimit(limits.minRate) || hasLimit(limits.maxRate)) ? 'possible' : exact ? 'asking' : start>lo || end<hi ? 'possible' : 'guide',
    price:lo, areaEstimated:Boolean(useRef), rate:valid ? lo/areaHigh : null, highRate:valid ? hi/areaLow : null};
}

// Site-plan IDs distinguish phases even when their display names coincide.
export function sitePlanOptions(plots) {
  const plans = new Map();
  for (const p of plots) {
    if (!p.sitePlanId) continue;
    if (!plans.has(p.sitePlanId)) plans.set(p.sitePlanId, p.parcelName || p.developmentName || p.sitePlanId.replaceAll('-', ' '));
  }
  const counts = new Map();
  for (const label of plans.values()) counts.set(label, (counts.get(label) || 0) + 1);
  return [...plans].map(([value,label]) => ({value, label:counts.get(label) > 1 ? label+' · '+value : label}))
    .sort((a,b) => a.label.localeCompare(b.label) || a.value.localeCompare(b.value));
}

export function budgetResults(plots, criteria = {}) {
  const rows = [];
  let unknown = 0;
  let unclassifiedBedrooms = 0;
  const constrained = [criteria.minPrice,criteria.maxPrice,criteria.minRate,criteria.maxRate].some(hasLimit);
  for (const plot of plots) {
    if (['propertyType','houseType','village','sitePlanId','developer','tenure','salesStatus'].some(k =>
      criteria[k] && criteria[k] !== 'all' && String(plot[k]) !== String(criteria[k]))) continue;
    if (criteria.affordableClassification === 'marked_affordable' && plot.isAffordable !== true) continue;
    if (criteria.affordableClassification === 'not_flagged' && plot.isAffordable === true) continue;
    if (criteria.bedrooms && criteria.bedrooms !== 'all') {
      if (plot.bedrooms == null || plot.bedrooms === '') {
        unclassifiedBedrooms++;
        continue;
      }
      if (String(plot.bedrooms) !== String(criteria.bedrooms)) continue;
    }
    const result = budgetMatch(plot,criteria);
    if (result.status === 'unknown') unknown++;
    if (result.status === 'outside' || (constrained && result.status === 'unknown')) continue;
    if (criteria.evidence && criteria.evidence !== 'all' && result.status !== criteria.evidence) continue;
    rows.push({plot,...result});
  }
  const key = criteria.sort === 'rate' ? 'rate' : 'price';
  const direction = criteria.direction === 'highest' ? -1 : 1;
  rows.sort((a,b) => {
    const x = a[key], y = b[key];
    if (x == null && y != null) return 1;
    if (y == null && x != null) return -1;
    return (x != null && y != null ? direction * (x-y) : 0) || a.plot.id.localeCompare(b.plot.id);
  });
  return {rows,unknown,unclassifiedBedrooms};
}
