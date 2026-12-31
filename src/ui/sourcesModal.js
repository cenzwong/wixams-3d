import {hasRasterUnitEstimates} from '../data/unitEvidence.js';
function esc(s) {
  return String(s ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

function formatAlignCell(v) {
  if (v.rmseM != null) {
    return `${v.rmseM} m`;
  }
  if (v.independentCheckRmseM != null) {
    return `Unverified (2-pt stitch; ${v.independentCheckRmseM} m loop check)`;
  }
  return 'Unverified';
}

/**
 * Sources, Developer Site Plan Inventory, Planning Conflicts, Alignment Residuals,
 * and Known Data-Gaps modal.
 */
export function createSourcesModal(summary, sitePlanInventory = null) {
  const dialog = document.createElement('dialog');
  dialog.className = 'sources-dialog';
  dialog.setAttribute('aria-labelledby', 'sources-title');
  document.body.appendChild(dialog);

  const alignments = summary?.datasets?.barrattWillowGrove?.alignments || {};
  const alignRows = Object.entries(alignments)
    .map(
      ([k, v]) => `
      <tr>
        <td><code>${esc(k)}</code></td>
        <td>${esc(v.method)}</td>
        <td><code>${esc(formatAlignCell(v))}</code></td>
        <td><code>${esc(v.rotationDeg)}°</code></td>
      </tr>`
    )
    .join('');

  const roadInfo = summary?.datasets?.masterplanAndDeveloperRoads || {};
  const roadBySrc = roadInfo.roadsBySource || {};
  const roadAlignRows = Object.entries(roadInfo.transforms || {})
    .map(
      ([k, v]) => `
      <tr>
        <td><code>${esc(k)}</code></td>
        <td>${esc(v.method)}</td>
        <td><code>${esc(formatAlignCell(v))}</code></td>
        <td><code>${esc(v.rotationDeg)}°</code></td>
      </tr>`
    )
    .join('');

  const invPlans = sitePlanInventory?.plans || [];
  const invSummary = sitePlanInventory?.metadata?.summary || {};
  const planCov = invSummary.planCoverage || {};
  const modelCov = invSummary.modelCoverage || {};
  const invConflicts = sitePlanInventory?.conflicts || [];
  const invRows = invPlans
    .map((p) => {
      const al = p.alignment || {};
      const rmseStr = al.rmseM != null
        ? `${al.rmseM} m${al.independentCheckRmseM != null ? ` (indep. ${al.independentCheckRmseM} m)` : ''}`
        : '—';
      const pCov = (p.planCoverage || p.coverageStatus || 'unknown').replaceAll('_', ' ');
      const mCov = (p.modelCoverage || 'none').replaceAll('_', ' ');
      const uc = p.unitCounts;
      const unitSub = uc && (uc.digitisedUnits != null || uc.plannedUnits != null)
        ? `<div class="tbl-sub">${esc(uc.digitisedUnits ?? 0)}${uc.plannedUnits ? ` / ${esc(uc.plannedUnits)}` : ''} units${hasRasterUnitEstimates(p.id) ? ' · includes area estimates' : ''}</div>`
        : '';
      return `
        <tr>
          <td>
            <a href="${esc(p.url)}" target="_blank" rel="noopener">${esc(p.title)} ↗</a>
            <div class="tbl-sub">${esc(p.developer)} · ${esc(p.villageName)}</div>
          </td>
          <td><code>${esc(p.sourceTier)}</code></td>
          <td><code>${esc(p.drawingRef || '—')}</code>${p.revision ? `<div class="tbl-sub">${esc(p.revision)}</div>` : ''}</td>
          <td><span class="prio-badge prio-${esc(p.coverageStatus === 'georeferenced_overlay' ? 'low' : p.coverageStatus === 'missing_plan' ? 'critical' : 'high')}">${esc(pCov)}</span></td>
          <td><code>${esc(mCov)}</code>${unitSub}</td>
          <td><code>${esc(rmseStr)}</code>${al.warning ? `<div class="tbl-sub">${esc(al.warning)}</div>` : ''}</td>
        </tr>`;
    })
    .join('');

  const conflictItems = invConflicts
    .map(
      (c) => `
      <li class="conflict-item conflict-${esc(c.severity)}">
        <strong>${esc(c.id)}</strong> <span class="prio-badge prio-${esc(c.severity === 'high' ? 'critical' : c.severity === 'medium' ? 'high' : 'low')}">${esc(c.severity)}</span> · <code>${esc(c.resolutionStatus)}</code>
        <div class="tbl-sub">${esc(c.summary)}</div>
      </li>`
    )
    .join('');

  const gaps = (summary?.knownGaps || []).map((g) => `<li>${esc(g)}</li>`).join('');
  const cautions = (summary?.cautions || []).map((c) => `<li>${esc(c)}</li>`).join('');

  const allSources = summary?.sources || [];
  const villages = ['all', ...new Set(allSources.map((s) => s.village))];

  dialog.innerHTML = `
    <div class="dialog-head">
      <div>
        <div class="eyebrow">DATA PROVENANCE, INVENTORY &amp; CONFLICTS</div>
        <h2 id="sources-title">Sources, Site Plan Inventory &amp; Limitations</h2>
      </div>
      <button type="button" class="icon-btn" id="sources-close" aria-label="Close">✕</button>
    </div>

    <div class="dialog-body">
      <div class="dialog-cards">
        <div class="prov-box">
          <strong>Source Hierarchy</strong>
          <p>1. Approved planning drawings → 2. Developer site plans → 3. Brochures/elevations → 4. Masterplans → 5. OS / OpenStreetMap.</p>
        </div>
        <div class="prov-box">
          <strong>Plan vs. 3D Model Coverage</strong>
          <p><strong>Plan:</strong> <code>${esc(planCov.savedGeoreferenced ?? invSummary.georeferencedOverlays ?? 0)}</code> georeferenced / <code>${esc(invSummary.totalPlans ?? invPlans.length)}</code> total · <code>${esc(planCov.missingPlan ?? invSummary.missingPlans ?? 0)}</code> missing.<br><strong>3D Model:</strong> <code>${esc(modelCov.completeFootprints ?? 0)}</code> complete · <code>${esc(modelCov.partialFootprints ?? 0)}</code> partial · <code>${esc(invSummary.totalSupersededOsmBuildings ?? 0)}</code> OSM buildings superseded in Future Build-out.</p>
        </div>
        <div class="prov-box">
          <strong>Base Geography &amp; Plots</strong>
          <p>© <a href="https://www.openstreetmap.org/copyright/en" target="_blank" rel="noopener">OpenStreetMap contributors</a> (ODbL). Snapshot: <code>${esc(summary?.asOf)}</code>. No private buyer records.</p>
        </div>
      </div>

      ${conflictItems ? `
        <h3>Recorded Planning vs. Marketing Conflicts &amp; Alignment Warnings</h3>
        <ul class="conflict-list">${conflictItems}</ul>
      ` : ''}

      <h3>Developer Site Plan Inventory (${invPlans.length})</h3>
      <div class="sources-table-wrap">
        <table class="data-table">
          <thead><tr><th>Plan / Developer</th><th>Tier</th><th>Drawing / Rev</th><th>Plan Coverage</th><th>3D Model</th><th>Alignment / Warning</th></tr></thead>
          <tbody>${invRows}</tbody>
        </table>
      </div>

      <h3>Willow Grove Ground-Control Alignment</h3>
      <p class="small-note">Barratt's web site-plan viewer uses arbitrary image-overlay coordinates. Each parcel is fitted with a 2D similarity transform against verified OpenStreetMap features, and held-out check errors are reported separately:</p>
      <table class="data-table">
        <thead><tr><th>Parcel</th><th>Method</th><th>Error / Check</th><th>Rotation</th></tr></thead>
        <tbody>${alignRows}</tbody>
      </table>

      <h3>Masterplan &amp; Verified GCP-Aligned Roads</h3>
      <p class="small-note"><code>${esc(roadBySrc.developer_site_plan ?? 0)}</code> road/path polylines come from GCP-transformed developer site plans (Greenway View, Abbey Royal Gardens, Taylor Wimpey Ph 2, Vistry Parcel 3.2, Bellway Brook Meadows, Barratt 3.1, Proposed Town Centre) and <code>${esc(roadBySrc.masterplan_2025 ?? 0)}</code> from the Wixams 2025 Illustrative Masterplan.</p>
      ${roadAlignRows ? `<table class="data-table"><thead><tr><th>Plan</th><th>Method</th><th>RMSE</th><th>Rotation</th></tr></thead><tbody>${roadAlignRows}</tbody></table>` : ''}

      <h3>Known Data Gaps</h3>
      <ul class="bullet-list">${gaps}</ul>

      <h3>Interpretation Cautions</h3>
      <ul class="bullet-list">${cautions}</ul>

      <div class="sources-filter-bar">
        <h3>Research Source Inventory (${allSources.length})</h3>
        <div class="sources-controls">
          <input type="search" id="sources-q" placeholder="Filter sources…" />
          <select id="sources-v">
            ${villages.map((v) => `<option value="${esc(v)}">${v === 'all' ? 'All areas' : esc(v.replaceAll('_', ' '))}</option>`).join('')}
          </select>
        </div>
      </div>
      <div class="sources-table-wrap">
        <table class="data-table">
          <thead><tr><th>Source</th><th>Area</th><th>Priority</th><th>Date</th></tr></thead>
          <tbody id="sources-tbody"></tbody>
        </table>
      </div>
    </div>
  `;

  const tbody = dialog.querySelector('#sources-tbody');
  const qEl = dialog.querySelector('#sources-q');
  const vEl = dialog.querySelector('#sources-v');

  function renderRows() {
    const q = qEl.value.trim().toLowerCase();
    const v = vEl.value;
    const filtered = allSources.filter((s) => {
      if (v !== 'all' && s.village !== v) return false;
      if (q && !`${s.title} ${s.publisher} ${s.notes || ''} ${s.source_type}`.toLowerCase().includes(q)) return false;
      return true;
    });
    tbody.innerHTML = filtered
      .map(
        (s) => `
        <tr>
          <td><a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.title)} ↗</a><div class="tbl-sub">${esc(s.publisher)} · ${esc(s.format)}</div></td>
          <td><code>${esc(s.village)}</code></td>
          <td><span class="prio-badge prio-${esc(s.priority)}">${esc(s.priority)}</span></td>
          <td><code>${esc(s.date_context || '—')}</code></td>
        </tr>`
      )
      .join('');
  }

  qEl.addEventListener('input', renderRows);
  vEl.addEventListener('change', renderRows);
  dialog.querySelector('#sources-close').onclick = () => dialog.close();
  dialog.addEventListener('click', (ev) => {
    if (ev.target === dialog) dialog.close();
  });
  renderRows();

  return {
    open: () => dialog.showModal(),
    close: () => dialog.close(),
  };
}
