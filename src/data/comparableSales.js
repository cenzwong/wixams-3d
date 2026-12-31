// Comparable full-market sales require independently verified dwelling attributes.
const groups = new Set(['2:Apartments', '3:House', '5:House']);

function dateOnly(s) {
  if (typeof s !== 'string' || !/^\d{4}-\d\d-\d\d$/.test(s)) return null;
  const d = new Date(s + 'T00:00:00Z');
  return Number.isFinite(+d) && d.toISOString().slice(0,10) === s ? d : null;
}
function quantile(sorted, q) {
  const i = (sorted.length - 1) * q, lo = Math.floor(i);
  return sorted[lo] + (sorted[Math.ceil(i)] - sorted[lo]) * (i-lo);
}

export function comparableEstimate(plot, sales, asOf) {
  const end = dateOnly(asOf);
  const key = `${plot?.bedrooms}:${plot?.propertyType}`;
  if (!end || !groups.has(key) || !plot?.village || plot.unitCount > 1)
    return {status:'insufficient'};
  const start = new Date(end);
  const month = start.getUTCMonth();
  start.setUTCFullYear(start.getUTCFullYear()-1);
  // February 29 rolls into March in a non-leap year.
  if (start.getUTCMonth() !== month) start.setUTCDate(0);
  const distinct = new Map();
  for (const s of sales || []) {
    const d = dateOnly(s.date);
    if (!d || d <= start || d > end || !s.transactionId || !s.dwellingId ||
      !s.priceSource || !s.attributeSource || s.priceBasis !== 'full_market' ||
      /shared|rent|partial/i.test(s.tenure || '') ||
      !Number.isFinite(s.price) || s.price <= 0 ||
      `${s.bedrooms}:${s.propertyType}` !== key || s.town !== 'Wixams') continue;
    // A dwelling sold twice counts once, using its most recent sale.
    const old = distinct.get(s.dwellingId);
    if (!old || s.date > old.date) distinct.set(s.dwellingId,s);
  }
  const seen = new Set();
  const all = [...distinct.values()].sort((a,b)=>b.date.localeCompare(a.date)).filter(s=>{
    if (seen.has(s.transactionId)) return false;
    seen.add(s.transactionId);
    return true;
  });
  const local = plot.developmentName ? all.filter(s=>s.developmentName === plot.developmentName && s.village === plot.village) : [];
  const sample = local.length >= 5 ? local : all;
  const scope = local.length >= 5 ? plot.developmentName : 'Wixams';
  if (sample.length < 5) return {status:'insufficient',count:sample.length,scope};
  const prices = sample.map(s=>s.price).sort((a,b)=>a-b);
  return {status:'estimate',count:prices.length,scope,from:start.toISOString().slice(0,10),to:asOf,
    sources:[...new Set(sample.flatMap(s=>[s.priceSource,s.attributeSource]))],
    lower:quantile(prices,.25),median:quantile(prices,.5),upper:quantile(prices,.75)};
}
