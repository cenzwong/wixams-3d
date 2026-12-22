function esc(s) {
  return String(s ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

/**
 * Sources, licensing, GCP alignment residuals, and known data-gaps modal.
 */
export function createSourcesModal(summary) {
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
        <td><code>${v.rmseM != null ? `${v.rmseM} m` : '—'}</code></td>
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
        <td><code>${v.rmseM != null ? `${v.rmseM} m` : '—'}</code></td>
        <td><code>${esc(v.rotationDeg)}°</code></td>
      </tr>`
    )
    .join('');

  const gaps = (summary?.knownGaps || []).map((g) => `<li>${esc(g)}</li>`).join('');
  const cautions = (summary?.cautions || []).map((c) => `<li>${esc(c)}</li>`).join('');

  const allSources = summary?.sources || [];
  const villages = ['all', ...new Set(allSources.map((s) => s.village))];

  dialog.innerHTML = `
    <div class="dialog-head">
      <div>
        <div class="eyebrow">DATA PROVENANCE &amp; LICENSING</div>
        <h2 id="sources-title">Sources, Alignment &amp; Limitations</h2>
      </div>
      <button type="button" class="icon-btn" id="sources-close" aria-label="Close">✕</button>
    </div>

    <div class="dialog-body">
      <div class="dialog-cards">
        <div class="prov-box">
          <strong>Base Geography</strong>
          <p>© <a href="https://www.openstreetmap.org/copyright/en" target="_blank" rel="noopener">OpenStreetMap contributors</a> (ODbL). Snapshot: <code>${esc(summary?.asOf)}</code>.</p>
        </div>
        <div class="prov-box">
          <strong>Zone Boundaries</strong>
          <p><a href="https://www.wixams.town/maps-plans/interactive-map/" target="_blank" rel="noopener">Wixams Residents Interactive Map</a> (community-curated KML, non-binding).</p>
        </div>
        <div class="prov-box">
          <strong>Plot Metadata</strong>
          <p><a href="https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/" target="_blank" rel="noopener">Barratt Homes Willow Grove</a> public snapshot (<code>${esc(summary?.asOf)}</code>). No private buyer records.</p>
        </div>
      </div>

      <h3>Willow Grove Ground-Control Alignment</h3>
      <p class="small-note">Barratt's web site-plan viewer uses arbitrary image-overlay coordinates. Each parcel is fitted with a 2D similarity transform against verified OpenStreetMap features:</p>
      <table class="data-table">
        <thead><tr><th>Parcel</th><th>Method</th><th>RMSE</th><th>Rotation</th></tr></thead>
        <tbody>${alignRows}</tbody>
      </table>

      <h3>Masterplan &amp; Developer Site-Plan Roads</h3>
      <p class="small-note">Because OpenStreetMap lags behind active housebuilding, <code>${esc(roadBySrc.developer_site_plan ?? 0)}</code> estate road/path polylines were digitized from Barratt Willow Grove Parcel 3.1 (1B &amp; 2B) site plans and <code>${esc(roadBySrc.masterplan_2025 ?? 0)}</code> roads from the Wixams 2025 Illustrative Masterplan (Stantec / Urban&amp;Civic). ${esc(roadInfo.supersededNote || '')}</p>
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
