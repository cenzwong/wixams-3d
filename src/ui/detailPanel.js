import {
  PLANNING_STYLES,
  CONSTRUCTION_STYLES,
  SALES_STYLES,
  ACCURACY_STYLES,
} from '../data/filters.js';
import { formatCoords } from '../data/projection.js';

function esc(s) {
  return String(s ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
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
 * Right-hand inspector panel for either an individual plot or a village/zone.
 */
export function createDetailPanel(container, { onClose, onFocusPlot, onOpenNorbury, sourcesIndex }) {
  const panel = document.createElement('aside');
  panel.className = 'detail-panel';
  panel.hidden = true;
  panel.setAttribute('aria-label', 'Selection details');
  container.appendChild(panel);

  function showPlot(plot) {
    panel.hidden = false;
    const planSt = PLANNING_STYLES[plot.planningStatus] || PLANNING_STYLES.unknown_revision;
    const conSt = CONSTRUCTION_STYLES[plot.constructionStatus] || CONSTRUCTION_STYLES.unknown;
    const salSt = SALES_STYLES[plot.salesStatus] || SALES_STYLES.unknown;
    const accSt = ACCURACY_STYLES[plot.geometryAccuracy] || ACCURACY_STYLES.site_plan_gcp_aligned;

    const specs = [
      plot.bedrooms ? `${plot.bedrooms} bed` : null,
      plot.storeys ? `${plot.storeys} storey` : null,
      plot.propertyType || null,
    ].filter(Boolean);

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

    panel.innerHTML = `
      <div class="detail-head">
        <div>
          <div class="eyebrow">${esc(plot.parcelName)} · ${esc(plot.developer)}</div>
          <h2>Plot ${esc(plot.plotNumber)} · ${esc(plot.houseType)}</h2>
          <div class="mono-id">${esc(plot.id)}${plot.altId ? ` · ${esc(plot.altId)}` : ''}</div>
        </div>
        <button type="button" class="icon-btn" id="btn-close-detail" aria-label="Close panel">✕</button>
      </div>

      ${specs.length ? `<div class="spec-row">${specs.map((x) => `<span class="spec-chip">${esc(x)}</span>`).join('')}</div>` : ''}
      ${plot.streetContext ? `<p class="detail-context">${esc(plot.streetContext)}</p>` : ''}
      ${heroBlock}

      <div class="detail-actions">
        <button type="button" class="btn-secondary" id="btn-focus-plot">Zoom to Plot</button>
      </div>

      <div class="section-heading">Independent Status Layers</div>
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
          'Sales',
          salSt,
          plot.salesObservedAt,
          plot.salesStatusRaw
            ? `Developer listing status: "${plot.salesStatusRaw}". Sales status is NOT construction evidence.`
            : 'No current public retail status matched in snapshot.'
        )}
      </div>

      <div class="section-heading">Geometry Provenance</div>
      <div class="prov-box">
        <div class="status-card__top">
          <span>Footprint Basis</span>
          <span class="status-pill" style="--pill-color:${accSt.color}">${esc(accSt.label)}</span>
        </div>
        <dl class="kv-grid">
          <dt>Coordinates</dt><dd><code>${esc(formatCoords(plot.lat, plot.lon, 5))}</code></dd>
          <dt>Footprint</dt><dd><code>${esc(plot.widthM)} × ${esc(plot.depthM)} m</code> (${esc(plot.orientationDeg)}°)</dd>
          ${plot.postcode ? `<dt>Postcode</dt><dd><code>${esc(plot.postcode)}</code></dd>` : ''}
          ${plot.uprn ? `<dt>UPRN</dt><dd><code>${esc(plot.uprn)}</code></dd>` : ''}
          ${plot.osmBuildingId ? `<dt>OSM Way</dt><dd><code>${esc(plot.osmBuildingId)}</code></dd>` : ''}
        </dl>
      </div>

      <div class="section-heading">Sources</div>
      <ul class="source-list">${sourcesHtml}</ul>
    `;

    panel.querySelector('#btn-close-detail').onclick = () => onClose?.();
    panel.querySelector('#btn-focus-plot').onclick = () => onFocusPlot?.(plot);
    const norbBtn = panel.querySelector('#btn-open-norbury');
    if (norbBtn) norbBtn.onclick = () => onOpenNorbury?.(plot);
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

    panel.querySelector('#btn-close-detail').onclick = () => onClose?.();
  }

  function hide() {
    panel.hidden = true;
  }

  return { showPlot, showZone, hide };
}
