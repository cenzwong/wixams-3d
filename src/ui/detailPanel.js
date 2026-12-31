import {unitCountLabel} from '../data/unitEvidence.js';
import { comparableEstimate } from '../data/comparableSales.js';
import comparableSales from '../data/comparable-sales.json' with { type: 'json' };
import {
  PLANNING_STYLES,
  CONSTRUCTION_STYLES,
  SALES_STYLES,
  ACCURACY_STYLES,
  CONFIDENCE_STYLES,
  DEVELOPER_STYLES,
  formatPlotPrice,
  getPriceSourceLinkLabel,
  getPriceSourceLinkUrl,
} from '../data/filters.js';
import { homeMediaForPlot } from '../data/homeMedia.js';
import { homeMediaMarkup } from './homeMediaMarkup.js';
import { formatCoords } from '../data/projection.js';
import { isSalesPlan, hasSalesEquivalent } from '../data/sitePlanPreference.js';
import {houseTypeDisplayLabel,plotDisplayLabel} from '../data/plotLabels.js';

const PRICE_BASIS_LABELS = {
  listed_plot_price: 'Asking price',
  listed_plot_price_range: 'Last listed range',
  house_type_guide: 'House-Type Guide',
  development_guide: 'Development Guide',
  not_published: 'No published price',
  not_applicable: 'Non-residential',
};

function esc(s) {
  return String(s ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

function compassDir(dx, dz) {
  // +X = East, -Z = North
  const deg = (Math.atan2(dx, -dz) * 180) / Math.PI;
  const dirs = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'];
  return dirs[Math.round(((deg + 360) % 360) / 45) % 8];
}

function distToPolyline(px, pz, pts) {
  let best = Infinity;
  for (let i = 0; i < pts.length - 1; i++) {
    const [x0, z0] = pts[i];
    const [x1, z1] = pts[i + 1];
    const dx = x1 - x0;
    const dz = z1 - z0;
    const len2 = dx * dx + dz * dz;
    const t = len2 > 1e-4 ? Math.max(0, Math.min(1, ((px - x0) * dx + (pz - z0) * dz) / len2)) : 0;
    const d = Math.hypot(px - (x0 + t * dx), pz - (z0 + t * dz));
    if (d < best) best = d;
  }
  return best;
}

function statusCard(title, styleObj, observedAt, note, warning = false) {
  const col = styleObj?.color || '#7d868c';
  const lbl = styleObj?.label || 'Unknown';
  return `
    <div class="status-card ${warning ? 'status-card--warn' : ''}">
      <div class="status-card__top">
        <span class="status-card__title">${esc(title)}</span>
        <span class="status-pill" style="--pill-color:${col}">${esc(lbl)}</span>
      </div>
      <p class="status-card__note">${esc(note || 'No additional notes recorded.')}</p>
      <div class="status-card__meta">
        ${observedAt ? `Observed: <code>${esc(observedAt)}</code>` : 'Observed: <code>Not verified</code>'}
      </div>
    </div>
  `;
}

/**
 * Right-hand buyer-centred inspector panel for either an individual plot
 * (including Future Surroundings: neighbours, streets, parks & proposed land)
 * or a village / planning zone.
 */
export function createDetailPanel(container, {
  onClose,
  onFocusPlot,
  onSelectPlot,
  onOpenNorbury,
  onSolarPreview,
  onOverlayPlan,
  onFilterHouseType,
  sourcesIndex,
  allPlots = [],
  context = null,
  zones = null,
  siteDetails = null,
  inventoryIndex = new Map(),
}) {
  const gardenByPlotId = new Map();
  for (const gd of siteDetails?.gardens || []) {
    if (gd.plotId) gardenByPlotId.set(gd.plotId, gd);
  }
  let solarPreview = false;
  const panel = document.createElement('aside');
  panel.className = 'detail-panel';
  panel.hidden = true;
  panel.setAttribute('aria-label', 'Selection details');
  container.appendChild(panel);

  function computeSurroundings(plot) {
    // 1. Nearest neighbouring plots within 60 m
    const neighbours = allPlots
      .filter((p) => p.id !== plot.id)
      .map((p) => {
        const dx = p.x - plot.x;
        const dz = p.z - plot.z;
        const d = Math.hypot(dx, dz);
        return { plot: p, dist: d, dir: compassDir(dx, dz) };
      })
      .filter((item) => item.dist <= 60)
      .sort((a, b) => a.dist - b.dist)
      .slice(0, 4);

    // 2. Nearest named streets within 90 m
    const streetBest = new Map();
    for (const rd of context?.roads || []) {
      if (!rd.name || !rd.pts?.length || rd.cls === 'path') continue;
      const d = distToPolyline(plot.x, plot.z, rd.pts);
      if (d <= 90 && (!streetBest.has(rd.name) || d < streetBest.get(rd.name))) {
        streetBest.set(rd.name, d);
      }
    }
    const streets = Array.from(streetBest.entries())
      .map(([name, dist]) => ({ name, dist }))
      .sort((a, b) => a.dist - b.dist)
      .slice(0, 3);

    // 3. Nearby open spaces & proposed zones
    const nearbyZones = [];
    for (const f of zones?.features || []) {
      const pr = f.properties;
      if (pr.category === 'local_authority' || pr.category === 'village') continue;
      const [zx, zz] = pr.centroidXZ || [0, 0];
      const d = Math.hypot(zx - plot.x, zz - plot.z);
      const maxD = pr.isProposed ? 900 : 520;
      if (d <= maxD) {
        nearbyZones.push({
          name: pr.name,
          isProposed: Boolean(pr.isProposed),
          category: pr.category,
          dist: d,
          dir: compassDir(zx - plot.x, zz - plot.z),
        });
      }
    }
    nearbyZones.sort((a, b) => a.dist - b.dist);

    return { neighbours, streets, nearbyZones: nearbyZones.slice(0, 4) };
  }

  function showPlot(plot) {
    panel.hidden = false;
    const planSt = PLANNING_STYLES[plot.planningStatus] || PLANNING_STYLES.unknown_revision;
    const conSt = CONSTRUCTION_STYLES[plot.constructionStatus] || CONSTRUCTION_STYLES.unknown;
    const salSt = SALES_STYLES[plot.salesStatus] || SALES_STYLES.unknown;
    const confSt = CONFIDENCE_STYLES[plot.geometryConfidence] || CONFIDENCE_STYLES.developer_illustrative;
    const accSt = ACCURACY_STYLES[plot.geometryAccuracy] || ACCURACY_STYLES.site_plan_gcp_aligned;

    const linkedPlan = plot.sitePlanId ? inventoryIndex.get(plot.sitePlanId) : null;
    const alignWarning = plot.alignmentWarning || linkedPlan?.alignment?.uncertaintyNote || null;

    const matchedGarden = gardenByPlotId.get(plot.id);
    const bays = siteDetails?.driveways?.filter(d => d.plotId === plot.id && d.bay) || [];
    const dimensions = bays.length && matchedGarden ? `
      <details class="detail-disclosure">
        <summary>Plan estimates · ${bays.length} parking ${bays.length === 1 ? "space" : "spaces"}</summary>
        <p>House model · ${plot.widthM.toFixed(1)} × ${plot.depthM.toFixed(1)} m</p>
        <p>Garden boundary lengths from the ${[37,514,523,529,604].includes(matchedGarden.planNumber) ? "side" : "rear"} wall · ${matchedGarden.pts.slice(1).map((a,i) => {
          const b = matchedGarden.pts[(i+2)%matchedGarden.pts.length];
          return Math.hypot(a[0]-b[0], a[1]-b[1]).toFixed(1);
        }).join(' / ')} m</p>
        ${bays.map(({bay,pts:[a,b,c,d]}) => {
          const length = (p,q) => Math.hypot(p[0]-q[0],p[1]-q[1]);
          return `<p>Bay ${bay} · ${((length(a,b)+length(c,d))/2).toFixed(1)} × ${((length(a,d)+length(b,c))/2).toFixed(1)} m</p>`;
        }).join('')}
        <p class="detail-context">Scaled from 1B and 2B sales drawings. Garden includes paving. Bay widths are averages. Indicative only. Check the transfer plan for legal boundaries.</p>
      </details>` : '';
    const specs = [
      unitCountLabel(plot),
      plot.bedrooms ? `${plot.bedrooms} bed` : null,
      plot.plotConfiguration || null,
      plot.storeys ? `${plot.storeys} storey` : null,
      plot.heightM ? `~${plot.heightM} m high` : null,
      plot.propertyType || null,
      matchedGarden ? `~${Math.round(matchedGarden.areaM2)} m² garden · ${matchedGarden.aspectDir}-facing` : null,
    ].filter(Boolean);
    const media = homeMediaForPlot(plot);
    const estimate = comparableEstimate(plot, comparableSales, new Date().toISOString().slice(0,10));
    const money = n => '£'+Math.round(n).toLocaleString('en-GB');
    const priceLabel = formatPlotPrice(plot);
    const basisLabel = PRICE_BASIS_LABELS[plot.priceBasis] || 'Guide';
    const priceSourceUrl = getPriceSourceLinkUrl(plot);
    const devColor = DEVELOPER_STYLES[plot.developer]?.color || '#23493f';

    const { neighbours, streets, nearbyZones } = computeSurroundings(plot);

    const neighboursHtml = neighbours.length
      ? neighbours
          .map(
            (n) => `
            <button type="button" class="surrounding-row" data-neighbour-id="${esc(n.plot.id)}">
              <span><strong>${esc(plotDisplayLabel(n.plot))}</strong> · ${esc(houseTypeDisplayLabel(n.plot))}<br><small>${n.plot.storeys ? `${n.plot.storeys}st` : ''}${n.plot.heightM ? ` · ~${n.plot.heightM} m` : ''}</small></span>
              <span class="surrounding-dist">${n.dist.toFixed(0)} m ${esc(n.dir)}</span>
            </button>`
          )
          .join('')
      : `<div class="small-note">No mapped neighbouring plots within 60 m.</div>`;

    const streetsHtml = streets.length
      ? streets
          .map((s) => `<div class="surrounding-item"><span>${esc(s.name)}</span><code>${s.dist.toFixed(0)} m</code></div>`)
          .join('')
      : `<div class="small-note">No named street within 90 m.</div>`;

    const zonesHtml = nearbyZones.length
      ? nearbyZones
          .map(
            (z) => `<div class="surrounding-item"><span>${esc(z.name)} ${z.isProposed ? '<em class="tag-proposed">Proposed</em>' : ''}</span><code>${z.dist.toFixed(0)} m ${esc(z.dir)}</code></div>`
          )
          .join('')
      : '';

    const sourcesHtml = (plot.sources || [])
      .map(
        (s) => `
        <li>
          <a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.label)} ↗</a>
          <span>${esc(s.quality.replaceAll('_', ' '))}${s.observedAt ? ` · ${esc(s.observedAt)}` : ''}</span>
        </li>`
      )
      .join('');

    const heroBlock = plot.detailViewerUrl
      ? `
        <div class="hero-cta">
          <div class="hero-cta__label">Detailed 3D House Model Available</div>
          <button type="button" class="btn-primary btn-block" id="btn-open-norbury">
            Inspect 3D House Interior (Norbury)
          </button>
          <a class="hero-cta__link" href="${esc(plot.detailViewerUrl)}" target="_blank" rel="noopener">
            Open standalone Norbury viewer ↗
          </a>
        </div>
      `
      : '';

    const plotLabel = esc(plotDisplayLabel(plot));
    const titleLine = plot.isProposed
      ? esc(houseTypeDisplayLabel(plot))
      : `${plotLabel} · ${esc(houseTypeDisplayLabel(plot))}`;
    const eyebrowLine = plot.developmentName
      ? `${esc(plot.developmentName)} · ${esc(plot.developer)}`
      : `${esc(plot.parcelName)} · ${esc(plot.developer)}`;
    const canOverlayPlan = Boolean(linkedPlan?.alignment?.cornersXZ?.length === 4);
    const plotOverlayLabel = linkedPlan && (isSalesPlan(linkedPlan) || hasSalesEquivalent(linkedPlan.id))
      ? 'Overlay Sales Site Plan'
      : 'Overlay Site Plan';

    panel.innerHTML = `
      <div class="detail-head">
        <div>
          <div class="eyebrow">${eyebrowLine}</div>
          <h2>${titleLine}</h2>
          ${plot.roadConflict ? `<p><strong>Map conflict</strong> · ${esc(plot.roadConflict)}</p>` : ''}
          <div class="mono-id">${esc(plot.id)}${plot.altId ? ` · ${esc(plot.altId)}` : ''}</div>
        </div>
        <button type="button" class="icon-btn" id="btn-close-detail" aria-label="Close panel">✕</button>
      </div>

      <div class="price-callout" style="--dev-color:${devColor}">
        <div class="price-callout__top">
          <span class="price-callout__value">${esc(priceLabel)}</span>
          <span class="price-callout__badge">${esc(basisLabel)}</span>
        </div>
        ${estimate.status === 'estimate' ? `<div class="price-callout__src">Comparable sales estimate · ${money(estimate.median)} median · ${money(estimate.lower)}–${money(estimate.upper)} middle 50% · ${estimate.count} sales · ${esc(estimate.scope)} · ${estimate.from} to ${estimate.to} · ${esc(estimate.sources.join(' / '))}</div>` :
          plot.propertyType === 'Apartments' || plot.propertyType === 'House' ? '<div class="price-callout__src">Insufficient verified comparable sales for an estimate.</div>' : ''}
        ${plot.incentiveBanner ? `<div class="price-callout__incentive">${esc(plot.incentiveBanner)}</div>` : ''}
        ${plot.areaReference ? `<div class="price-callout__src">Reference area estimate · ${esc(plot.areaReference.min)}–${esc(plot.areaReference.max)} ft² · ${esc(plot.areaReference.basis)} · ${plot.areaReference.sources.map((url,i)=>`<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">Source ${i+1}</a>`).join(' / ')}</div>` : ''}
        ${plot.priceSource ? `<div class="price-callout__src">${esc(plot.priceSource)}</div>` : ''}
        ${priceSourceUrl ? `<div class="price-callout__src"><a href="${esc(priceSourceUrl)}" target="_blank" rel="noopener noreferrer">${esc(getPriceSourceLinkLabel(plot.priceBasis))}</a></div>` : ''}
      </div>

      <div class="confidence-strip">
        <span class="status-pill" style="--pill-color:${confSt.color}">${esc(confSt.label)}</span>
        <span class="confidence-strip__basis">${esc(accSt.label)}</span>
      </div>

      ${alignWarning ? `<div class="callout-warn">${esc(alignWarning)}</div>` : ''}
      ${plot.isProposed ? `<div class="callout-proposed">Proposed / unbuilt — conceptual representation subject to planning determination.</div>` : ''}

      ${specs.length ? `<div class="spec-row">${specs.map((x) => `<span class="spec-chip">${esc(x)}</span>`).join('')}</div>` : ''}
      ${plot.streetContext ? `<p class="detail-context">${esc(plot.streetContext)}</p>` : ''}
      ${plot.id === 'V2-BARRATT-476' ? `
        <div class="section-heading">Plot 476 · Site plan and finishes</div>
        <p class="detail-context">Orion Buff brick, Iron Grey smooth Hardie Plank, grey uPVC frames, white front door and Slate Grey Grampian tiles. Colours and cladding placement are approximate.</p>
        <p class="detail-context">Rear turf and outdoor tap included. Tap position unknown. Garden boundaries are indicative.</p>
        <label><input type="checkbox" id="solar-preview"> Preview two rear solar panels</label>
        <p class="detail-context">Illustration only. Panel count and roof position unverified.</p>` : ''}
      ${media ? `<div class="section-heading">Home type resources</div>${homeMediaMarkup(media)}` : ''}
      ${plot.houseType ? '<button type="button" class="btn-secondary" id="btn-matching-types">Show matching plots</button>' : ''}
      ${dimensions}
      ${heroBlock}

      <div class="detail-actions">
        <button type="button" class="btn-secondary" id="btn-focus-plot">Zoom to Plot</button>
        ${canOverlayPlan ? `<button type="button" class="btn-secondary" id="btn-overlay-plan">${plotOverlayLabel}</button>` : ''}
      </div>

      <div class="section-heading">Future Surroundings</div>
      <div class="surroundings-box">
        <div class="surroundings-sub">Nearest Neighbouring Plots</div>
        ${neighboursHtml}
        <div class="surroundings-sub">Nearest Streets &amp; Access</div>
        ${streetsHtml}
        ${zonesHtml ? `<div class="surroundings-sub">Nearby Open Space &amp; Proposed Land</div>${zonesHtml}` : ''}
      </div>

      <details class="detail-disclosure" open>
        <summary>Planning, Construction &amp; Sales Status</summary>
        <div class="status-stack">
          ${statusCard('Planning', planSt, plot.planningObservedAt, plot.planningNote)}
          ${statusCard(
            'Construction',
            conSt,
            plot.constructionObservedAt,
            plot.constructionNote,
            plot.constructionStatus === 'unknown'
          )}
          ${statusCard(
            'Sales (supplementary)',
            salSt,
            plot.salesObservedAt,
            plot.salesStatusRaw
              ? `Developer listing status: "${plot.salesStatusRaw}". Sales status is NOT construction evidence.`
              : 'No current public retail status matched in snapshot.'
          )}
        </div>
      </details>

      <details class="detail-disclosure">
        <summary>Technical Provenance &amp; Sources</summary>
        <div class="prov-box">
          <dl class="kv-grid">
            <dt>Coordinates</dt><dd><code>${esc(formatCoords(plot.lat, plot.lon, 5))}</code></dd>
            <dt>${plot.geometryAccuracy === 'site_plan_plot_boundary' ? 'Plot extent' : 'Footprint'}</dt><dd><code>${esc(plot.widthM)} × ${esc(plot.depthM)} m</code> (${esc(plot.orientationDeg)}°)${plot.geometryAccuracy === 'site_plan_plot_boundary' ? ' · Roof geometry unverified' : ''}</dd>
            ${linkedPlan ? `<dt>Source Plan</dt><dd><code>${esc(linkedPlan.drawingRef || linkedPlan.id)}</code></dd>` : ''}
            ${plot.postcode ? `<dt>Postcode</dt><dd><code>${esc(plot.postcode)}</code></dd>` : ''}
            ${plot.uprn ? `<dt>UPRN</dt><dd><code>${esc(plot.uprn)}</code></dd>` : ''}
            ${plot.osmBuildingId ? `<dt>OSM Way</dt><dd><code>${esc(plot.osmBuildingId)}</code></dd>` : ''}
          </dl>
        </div>
        <ul class="source-list">${sourcesHtml}</ul>
      </details>
    `;

    const matching = panel.querySelector('#btn-matching-types');
    if (matching) matching.onclick = () => onFilterHouseType?.(plot.houseType, plot.developer);
    panel.querySelector('#btn-close-detail').onclick = () => onClose?.();
    panel.querySelector('#btn-focus-plot').onclick = () => onFocusPlot?.(plot);
    const overlayBtn = panel.querySelector('#btn-overlay-plan');
    if (overlayBtn && linkedPlan) {
      overlayBtn.onclick = () => onOverlayPlan?.(linkedPlan.id, {
        x: plot.x,
        z: plot.z,
        developer: plot.developer,
        parcel: plot.parcel,
      });
    }
    const solar = panel.querySelector('#solar-preview');
    if (solar) {
      solar.checked = solarPreview;
      solar.onchange = () => {
        solarPreview = solar.checked;
        onSolarPreview?.(solarPreview);
      };
    }
    const norbBtn = panel.querySelector('#btn-open-norbury');
    if (norbBtn) norbBtn.onclick = () => onOpenNorbury?.(plot);
    panel.querySelectorAll('[data-neighbour-id]').forEach((btn) => {
      btn.onclick = () => {
        const target = allPlots.find((p) => p.id === btn.dataset.neighbourId);
        if (target && onSelectPlot) onSelectPlot(target);
      };
    });
  }

  function showZone(feature) {
    panel.hidden = false;
    const p = feature.properties;
    const isProposed = Boolean(p.isProposed);
    const planSt = PLANNING_STYLES[p.planningStatus] || PLANNING_STYLES.unknown_revision;
    const [lon, lat] = p.centroidLL || [0, 0];

    const linkedSources = (p.sourceIds || [])
      .map((id) => sourcesIndex.get(id))
      .filter(Boolean)
      .map(
        (s) => `
        <li>
          <a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.title)} ↗</a>
          <span>${esc(s.publisher)} · ${esc(s.format)}${s.date_context ? ` · ${esc(s.date_context)}` : ''}</span>
        </li>`
      )
      .join('');

    const devRow = (p.developers || []).length
      ? `<div class="spec-row">${p.developers.map((d) => `<span class="spec-chip">${esc(d)}</span>`).join('')}</div>`
      : '';

    const cleanDesc = esc(p.description || '').replaceAll('\n', '<br>');

    panel.innerHTML = `
      <div class="detail-head">
        <div>
          <div class="eyebrow">${esc(p.folder)}</div>
          <h2>${esc(p.name)}</h2>
          <div class="mono-id">${esc(p.id)}</div>
        </div>
        <button type="button" class="icon-btn" id="btn-close-detail" aria-label="Close panel">✕</button>
      </div>

      ${isProposed ? `<div class="callout-proposed">Proposed / unbuilt zone — do not interpret as completed buildings.</div>` : ''}
      ${devRow}

      <div class="status-stack">
        ${statusCard('Planning Status', planSt, p.observedAt, p.constructionSummary, isProposed)}
      </div>

      ${cleanDesc ? `<div class="section-heading">Overview</div><p class="detail-body">${cleanDesc}</p>` : ''}

      <div class="section-heading">Geographic Basis</div>
      <div class="prov-box">
        <dl class="kv-grid">
          <dt>Centroid</dt><dd><code>${esc(formatCoords(lat, lon, 5))}</code></dd>
          <dt>Accuracy</dt><dd>Community interactive map polygon (non-binding)</dd>
          <dt>Snapshot</dt><dd><code>${esc(p.observedAt)}</code></dd>
        </dl>
      </div>

      ${linkedSources ? `<div class="section-heading">Curated Sources</div><ul class="source-list">${linkedSources}</ul>` : ''}
    `;

    const matching = panel.querySelector('#btn-matching-types');
    if (matching) matching.onclick = () => onFilterHouseType?.(plot.houseType, plot.developer);
    panel.querySelector('#btn-close-detail').onclick = () => onClose?.();
  }

  function showParcel(parcel) {
    panel.hidden = false;
    const devColor = DEVELOPER_STYLES[parcel.developer]?.color || '#23493f';
    const linkedPlan = parcel.sitePlanId ? inventoryIndex.get(parcel.sitePlanId) : null;
    const canOverlayPlan = Boolean(linkedPlan?.alignment?.cornersXZ?.length === 4);
    const parcelOverlayLabel = linkedPlan && (isSalesPlan(linkedPlan) || hasSalesEquivalent(linkedPlan.id))
      ? 'Overlay Sales Site Plan'
      : 'Overlay Official Site Plan';
    const htList = parcel.houseTypesSummary || [];

    const htHtml = htList.length
      ? `<div class="house-type-chips">${htList.map((ht) => `<button type="button" class="ht-chip" data-ht-filter="${esc(ht)}">${esc(ht)}</button>`).join('')}</div>`
      : `<div class="small-note">House types not yet released or allocated.</div>`;

    panel.innerHTML = `
      <div class="detail-head">
        <div>
          <div class="eyebrow" style="color:${devColor}">${esc(parcel.developer)}</div>
          <h2>${esc(parcel.name)}</h2>
          <div class="mono-id">${esc(parcel.id)}</div>
        </div>
        <button type="button" class="icon-btn" id="btn-close-detail" aria-label="Close panel">✕</button>
      </div>

      <div class="price-callout" style="--dev-color:${devColor}">
        <div class="price-callout__top">
          <span class="price-callout__value">${esc(parcel.priceRangeLabel || 'TBC')}</span>
          <span class="price-callout__badge">Parcel Guide</span>
        </div>
        <div class="price-callout__src">${esc(parcel.unitSummary || '')}</div>
      </div>

      ${parcel.isProposed ? `<div class="callout-proposed">Proposed / future allocation — subject to planning approval.</div>` : ''}
      ${parcel.note ? `<p class="detail-body">${esc(parcel.note)}</p>` : ''}

      <div class="detail-actions">
        ${canOverlayPlan ? `<button type="button" class="btn-secondary" id="btn-overlay-plan">${parcelOverlayLabel}</button>` : ''}
        ${parcel.sourceUrl ? `<a class="btn-secondary" href="${esc(parcel.sourceUrl)}" target="_blank" rel="noopener">Official Source ↗</a>` : ''}
      </div>

      <div class="section-heading">House Types in this Area</div>
      ${htHtml}
    `;

    const matching = panel.querySelector('#btn-matching-types');
    if (matching) matching.onclick = () => onFilterHouseType?.(plot.houseType, plot.developer);
    panel.querySelector('#btn-close-detail').onclick = () => onClose?.();
    const overlayBtn = panel.querySelector('#btn-overlay-plan');
    if (overlayBtn && linkedPlan) {
      overlayBtn.onclick = () => onOverlayPlan?.(linkedPlan.id, {
        developer: parcel.developer,
        parcel: parcel.id,
      });
    }
    panel.querySelectorAll('[data-ht-filter]').forEach((btn) => {
      btn.onclick = () => onFilterHouseType?.(btn.dataset.htFilter);
    });
  }

  function hide() {
    panel.hidden = true;
  }

  return { showPlot, showZone, showParcel, hide };
}
