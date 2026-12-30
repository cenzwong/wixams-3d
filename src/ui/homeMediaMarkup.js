function escapeHtml(value) {
  return String(value ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;');
}

export function homeMediaMarkup(media) {
  if (!media?.url) return '';
  return `<div class="home-media-resource">
    <a href="${escapeHtml(media.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(media.label || 'Open publisher resource')}</a>
    <p class="home-media-resource__note">${escapeHtml(media.note)}</p>
    <p class="home-media-resource__source">Credit: ${escapeHtml(media.credit)} · ${escapeHtml(media.rights)} · ${escapeHtml(media.sourcePage)}</p>
  </div>`;
}
