// Publisher links only. A joint brochure does not establish an exact elevation.
const brochure = 'https://www.hopkinshomes.co.uk/wp-content/uploads/2025/04/62482_Tilia-and-Hopkins_Greenway-View_Web-Brochure_JP_v3_2.pdf';
const types = new Map([
  ['Hollingford House (9 Apartments)', new Set(['Plots 130–138'])],
  ['The Wickmere', new Set(['129'])],
  ['The Hartwood', new Set(['80','81','82','83','84','111','144','145'])],
]);

export function homeMediaForPlot(plot) {
  if (!plot || plot.sitePlanId !== 'v3-tilia-hopkins-greenway-view-2025' ||
      plot.developer !== 'Tilia Homes' ||
      !types.get(plot.houseType)?.has(String(plot.plotNumber))) return null;
  return {
    url: brochure,
    label: 'Greenway View · Developer brochure (PDF)',
    note: 'Indicative type information. Check the plot-specific elevation and specification with the developer.',
  };
}
