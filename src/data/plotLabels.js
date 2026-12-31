export function plotDisplayLabel(plot) {
  if (plot?.plotIdentityStatus === 'shared_outline_multiple_plot_ids') {
    return `Shared site-plan outline · plots ${(plot.sourcePlotNumbers || []).join(' / ')}`;
  }
  if (plot?.plotIdentityStatus === 'vector_order_not_plot_number') {
    return `Royal Gardens plan outline ${plot.plotOutlineIndex} · plot ID unverified`;
  }
  const number = String(plot?.plotNumber ?? '');
  if (!number) return 'Unlabelled building';
  return number.startsWith('Plot ') ? number : `Plot ${number}`;
}

export function houseTypeDisplayLabel(plot) {
  if (plot?.houseTypeIdentityStatus === 'not_mapped') {
    return plot?.propertyType === 'Apartments'
      ? 'Apartment block · house type unverified'
      : 'House type unverified';
  }
  if (plot?.houseTypeIdentityStatus === 'not_mapped') return 'House type unverified';
  return plot?.houseType || 'Home type unverified';
}
