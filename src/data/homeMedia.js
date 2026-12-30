// Publisher links only. A joint brochure does not establish an exact elevation.
const brochure = 'https://www.hopkinshomes.co.uk/wp-content/uploads/2025/04/62482_Tilia-and-Hopkins_Greenway-View_Web-Brochure_JP_v3_2.pdf';
const types = new Map([
  ['Hollingford House (9 Apartments)', new Set(['Plots 130–138'])],
  ['The Wickmere', new Set(['129'])],
  ['The Hartwood', new Set(['80','81','82','83','84','111','144','145'])],
]);

// Plot pages and a publisher brochure are representative references only.
const barrattTypes = new Map([
  ['Queensville', 'https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/plot-318-h7514318/'],
  ['Ashburton', 'https://assets.barratthomes.co.uk/pdfbrochures/dev-001118/#page=19'],
  ['Alnmouth', 'https://www.barratthomes.co.uk/new-homes/dev-001093-king%27s-meadow/plot-1-h76831/'],
  ['Alverton', 'https://www.barratthomes.co.uk/new-homes/dev003161-barratt-homes-%40-lakewood-meadows/plot-20-ha03420/'],
  ['Bewdley', 'https://assets.barratthomes.co.uk/pdfbrochures/dev003183/#page=12'],
  ['Brentford', 'https://assets.barratthomes.co.uk/pdfbrochures/dev-002621/#page=10'],
  ['Derwent', 'https://assets.barratthomes.co.uk/pdfbrochures/dev001557.pdf#page=6'],
  ['Haversham', 'https://assets.barratthomes.co.uk/pdfbrochures/dev000331.pdf#page=21'],
  ['Lutterworth', 'https://assets.barratthomes.co.uk/pdfbrochures/dev001390/#page=11'],
  ['Marlowe', 'https://assets.barratthomes.co.uk/pdfbrochures/dev002954/#page=18'],
  ['Lamberton', 'https://assets.barratthomes.co.uk/pdfbrochures/dev-002637/#page=15'],
  ['Richmond', 'https://assets.barratthomes.co.uk/pdfbrochures/dev001135.pdf#page=5'],
  ['Camberley', 'https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/plot-321-h7514321/'],
  ['Hale', 'https://www.barratthomes.co.uk/new-homes/dev-002642-monkton-gardens/plot-33-h813633/'],
  ['Hesketh', 'https://assets.barratthomes.co.uk/pdfbrochures/h644401.pdf#page=13'],
  ['Ennerdale', 'https://www.barratthomes.co.uk/new-homes/dev003000-kensington-gate/plot-85-ha40985/'],
  ['Kingsville', 'https://www.barratthomes.co.uk/range/the-kingsville/'],
  ['Wincham 2', 'https://www.barratthomes.co.uk/new-homes/dev-002613-barratt-homes-at-priors-hall-park/plot-146-h8703146/'],
  ['Woodcote', 'https://www.barratthomes.co.uk/range/the-woodcote/'],
  ['Alderney', 'https://www.barratthomes.co.uk/range/the-alderney/'],
  ['Chester', 'https://www.barratthomes.co.uk/range/the-chester/'],
  ['Denby', 'https://www.barratthomes.co.uk/range/the-denby/'],
  ['Denford', 'https://www.barratthomes.co.uk/range/the-denford/'],
  ['Ellerton', 'https://www.barratthomes.co.uk/range/the-ellerton/'],
  ['Kingsley', 'https://www.barratthomes.co.uk/range/the-kingsley/'],
  ['Maidstone', 'https://www.barratthomes.co.uk/range/the-maidstone/'],
  ['Moresby', 'https://www.barratthomes.co.uk/range/the-moresby/'],
  ['Radleigh', 'https://www.barratthomes.co.uk/range/the-radleigh/'],
]);
const barrattPlans = new Set(['v2-barratt-31-1b-sales','v2-barratt-31-2b-sales','v2-barratt-r8r9-2025-sales']);
const greenwayTypes = new Map([
  ["Hopkins Homes|The Appleton", "https://www.hopkinshomes.co.uk/media/s4hlhq4q/59267_hopkins-homes_abbots-vale_brochure-webfile_nh_v5.pdf#page=29"],
  ["Hopkins Homes|The Chappel", brochure + "#page=8"],
  ["Hopkins Homes|The Gosfield", "https://www.hopkinshomes.co.uk/developments/the-tanners-quarter-north-walsham/the-gosfield-80/"],
  ["Hopkins Homes|The Hopton", "https://www.hopkinshomes.co.uk/media/htrhpnoz/loddon-rise-brochure-march-2026.pdf#page=14"],
  ["Tilia Homes|The Lingwood", "https://www.tiliahomes.co.uk/new-homes/devon/exeter/brook-manor/the-lingwood-end-terrace-95/"],
  ["Tilia Homes|The Moulton", "https://www.tiliahomes.co.uk/new-homes/hertfordshire/bishops-stortford/stortford-fields/the-moulton-home-12/"],
  ["Tilia Homes|The Ashleworth", "https://www.tiliahomes.co.uk/new-homes/bedfordshire/wixams/wixams/the-ashleworth-home-85/"],
  ["Tilia Homes|The Bideford", "https://www.tiliahomes.co.uk/new-homes/bedfordshire/wixams/wixams/the-bideford-home-128/"],
  ["Tilia Homes|The Chelford", "https://www.tiliahomes.co.uk/new-homes/bedfordshire/wixams/wixams/the-chelford-home-78/"],
  ["Tilia Homes|The Glemford", "https://www.tiliahomes.co.uk/new-homes/bedfordshire/wixams/wixams/the-glemford-home-77/"],
  ["Tilia Homes|The Rensford", "https://www.tiliahomes.co.uk/new-homes/bedfordshire/wixams/wixams/the-rensford-home-126/"],
  ["Tilia Homes|The Sandford", "https://www.tiliahomes.co.uk/new-homes/bedfordshire/wixams/wixams/sandford-home-99/"],
  ["Hopkins Homes|The Barnston", "https://www.hopkinshomes.co.uk/developments/bedfordshire/wixams/hopkins-homes-at-wixams/the-barnston-35/"],
  ["Hopkins Homes|The Brundon", "https://www.hopkinshomes.co.uk/developments/bedfordshire/wixams/hopkins-homes-at-wixams/the-brundon-28/"],
  ["Hopkins Homes|The Eaton", "https://www.hopkinshomes.co.uk/developments/bedfordshire/wixams/hopkins-homes-at-wixams/the-eaton-27/"],
  ["Hopkins Homes|The Flatford", "https://www.hopkinshomes.co.uk/developments/bedfordshire/wixams/hopkins-homes-at-wixams/the-flatford-59/"],
  ["Hopkins Homes|The Heacham", "https://www.hopkinshomes.co.uk/developments/bedfordshire/wixams/hopkins-homes-at-wixams/the-heacham-24/"],
  ["Hopkins Homes|The Keswick", "https://www.hopkinshomes.co.uk/developments/bedfordshire/wixams/hopkins-homes-at-wixams/the-keswick-39/"],
  ["Hopkins Homes|The Lynford", "https://www.hopkinshomes.co.uk/developments/bedfordshire/wixams/hopkins-homes-at-wixams/the-lynford-23/"],
  ["Hopkins Homes|The Southorpe", "https://www.hopkinshomes.co.uk/developments/bedfordshire/wixams/hopkins-homes-at-wixams/the-southorpe-55/"],
]);
const bellwayTypes = new Map([
  ["The Arkwright", "https://www.bellway.co.uk/new-homes/northern-home-counties/brook-meadows/the-arkwright-4-bedroom-detached-home"],
  ["The Carlton", "https://www.bellway.co.uk/new-homes/northern-home-counties/brook-meadows/the-carlton-3-bedroom-detached-home"],
  ["The Coppersmith", "https://www.bellway.co.uk/new-homes/northern-home-counties/brook-meadows/the-coppersmith-3-bedroom-detached-home"],
  ["The Faber", "https://www.bellway.co.uk/new-homes/northern-home-counties/brook-meadows/the-faber-3-bedroom-semi-detached-home/plot-286"],
  ["The Goldsmith", "https://www.bellway.co.uk/new-homes/northern-home-counties/brook-meadows/the-goldsmith-4-bedroom-detached-home"],
  ["The Harper", "https://www.bellway.co.uk/new-homes/northern-home-counties/brook-meadows/the-harper-3-bedroom-semi-detached-home"],
  ["The Sculptor", "https://www.bellway.co.uk/new-homes/northern-home-counties/brook-meadows/the-sculptor-4-bedroom-detached-home"],
  ["The Tailor", "https://www.bellway.co.uk/new-homes/northern-home-counties/brook-meadows/the-tailor-3-bedroom-end-terrace-home"],
  ["The Tanner", "https://www.bellway.co.uk/new-homes/northern-home-counties/brook-meadows/the-tanner-3-bedroom-semi-detached-home"],
  ["The Wainwright", "https://www.bellway.co.uk/new-homes/northern-home-counties/brook-meadows/the-wainwright-4-bedroom-semi-detached-home"],
  ["The Weaver", "https://www.bellway.co.uk/new-homes/northern-home-counties/brook-meadows/the-weaver-4-bedroom-detached-home"],
]);
const dwhTypes = new Map([
  ["Belstead", "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-21-h751821/"],
  ["Blyford", "https://www.dwh.co.uk/new-homes/dev-002647-the-catkins/plot-586-h8961586/"],
  ["Buckingham", "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-60-h751860/"],
  ["Cannington", "https://www.dwh.co.uk/new-homes/dev002896-peacock-grove/plot-2-h93802/"],
  ["Fairway", "https://www.dwh.co.uk/new-homes/dev003209-high-flyer-reach/plot-159-hb697159/"],
  ["Hereford", "https://www.dwh.co.uk/new-homes/dev003209-high-flyer-reach/plot-188-hb697188/"],
  ["Hertford", "https://www.dwh.co.uk/new-homes/dev-002617-the-poppies/plot-458-h8559458/"],
  ["Manning", "https://www.dwh.co.uk/new-homes/dev003065-the-nook/plot-7-hb6207/"],
  ["Moreton", "https://www.dwh.co.uk/new-homes/dev000170-dwh-at-romans-quarter/plot-590-h7760590/"],
  ["Parkin", "https://www.dwh.co.uk/new-homes/dev-002640-the-waterside/plot-1-h91121/"],
  ["Bayswater", "https://www.dwh.co.uk/new-homes/dev-002615-david-wilson-homes-at-priors-hall-park/plot-217-h8704217/"],
  ["Easthorpe", "https://www.dwh.co.uk/new-homes/dev001897-willow-grove/plot-30-h751830/"],
  ["Exeter", "https://www.dwh.co.uk/new-homes/dev002495-dwh-at-darwin-green/plot-140-h7885140/"],

  ['Avondale', 'https://www.dwh.co.uk/range/the-avondale/'],
  ['Bradgate', 'https://www.dwh.co.uk/range/the-bradgate/'],
  ['Hadley', 'https://www.dwh.co.uk/range/the-hadley/'],
  ['Kirkdale', 'https://www.dwh.co.uk/range/the-kirkdale/'],
  ['Holden', 'https://www.dwh.co.uk/range/the-holden/'],
  ['Ingleby', 'https://www.dwh.co.uk/range/the-ingleby/'],
  ['Wincham 2', 'https://www.dwh.co.uk/new-homes/dev-002657-the-watlings-at-towcester/'],
  ['Wilford', 'https://www.dwh.co.uk/range/the-wilford/'],
  ['Archford', 'https://www.dwh.co.uk/range/the-archford/'],
  ['Kennett', 'https://www.dwh.co.uk/range/the-kennett/'],
  ['Greenwood', 'https://www.dwh.co.uk/range/the-greenwood/'],
]);
const dwhPlans = new Set(['v2-dwh-barratt-parcel31-ph1','v2-dwh-barratt-parcel31-ph2','v2-dwh-willow-grove']);

export function homeMediaForPlot(plot) {
  const bellwayUrl = bellwayTypes.get(plot?.houseType);
  if (plot?.developer === 'Bellway Homes' && plot.sitePlanId === 'v4-bellway-brook-meadows-2026' && bellwayUrl) {
    return {url:bellwayUrl, credit:'Bellway Homes', rights:'Publisher link only',
      sourcePage:'Brook Meadows home page and floor plan',
      alt:plot.houseType + ' representative home and floor plan',
      label:plot.houseType + ' · Developer floor plans',
      note:'Publisher page for a representative home. Check the exact plot elevation and specification.'};
  }
  const greenwayUrl = greenwayTypes.get(plot?.developer + '|' + plot?.houseType);
  if (plot?.sitePlanId === 'v3-tilia-hopkins-greenway-view-2025' && greenwayUrl) {
    return {url:greenwayUrl, credit:plot.developer, rights:'Publisher link only',
      sourcePage:'Publisher home or brochure reference',
      alt:plot.houseType + ' representative home and floor plans',
      label:plot.houseType + ' · Developer floor plans',
      note:'Publisher page for a representative home. Check the exact plot elevation and specification.'};
  }
  const barrattUrl = barrattTypes.get(plot?.houseType);
  if (plot?.developer === 'Barratt Homes' && barrattUrl && barrattPlans.has(plot.sitePlanId)) {
    return {url:barrattUrl, credit:'Barratt Homes', rights:'Publisher link only',
      sourcePage:'Standard floor plan and illustrative images',
      alt:'Barratt Homes ' + plot.houseType + ' representative home and floor plans',
      label:plot.houseType + ' · Developer floor plans and images',
      note:'Representative publisher images or plans, which may be from an earlier development. Plot elevations and upgrades may differ.'};
  }
  const dwhUrl = dwhTypes.get(plot?.houseType);
  if (plot?.developer === 'David Wilson Homes' && dwhUrl && dwhPlans.has(plot.sitePlanId)) {
    return {
      url: dwhUrl, credit: 'David Wilson Homes', rights: 'Publisher link only',
      sourcePage: 'Publisher home or plot reference',
      alt: 'David Wilson Homes ' + plot.houseType + ' representative home and floor plans',
      label: plot.houseType + ' · Developer floor plans and images',
      note: 'Representative publisher images or plans. The linked plot may have a different elevation or specification.',
    };
  }
  if (plot?.developer === 'Barratt Homes' && plot.houseType === 'Norbury' &&
      ['v2-barratt-31-1b-sales','v2-barratt-31-2b-sales'].includes(plot.sitePlanId)) {
    return {
      url: 'https://www.barratthomes.co.uk/range/the-norbury/',
      credit: 'Barratt Homes',
      rights: 'Publisher link only',
      sourcePage: 'Standard floor plans and illustrative images',
      alt: 'Barratt Homes Norbury representative home and floor plans',
      label: 'Norbury · Developer floor plans and images',
      note: 'Representative publisher images or plans. The linked plot may have a different elevation or specification.',
    };
  }
  if (plot?.developer === 'Abbey New Homes' && plot.houseTypeIdentityStatus === 'developer_page_plot_match' && plot.houseTypeSourceUrl) {
    return {
      url: plot.houseTypeSourceUrl,
      credit: 'Abbey New Homes',
      rights: 'Publisher link only',
      sourcePage: 'Royal Gardens house-type page',
      alt: `Abbey New Homes ${plot.houseType} representative home and floor plans`,
      label: `${plot.houseType} · Developer floor plans and images`,
      note: 'This Royal Gardens plot is named on the publisher page. Images are illustrative; confirm the plot elevation and specification with Abbey.',
    };
  }
  if (!plot || plot.sitePlanId !== 'v3-tilia-hopkins-greenway-view-2025' ||
      plot.developer !== 'Tilia Homes' ||
      !types.get(plot.houseType)?.has(String(plot.plotNumber))) return null;
  return {
    url: brochure,
    credit: 'Tilia Homes and Hopkins Homes',
    rights: 'Publisher link only',
    sourcePage: 'Site legend, page 8',
    alt: plot.houseType + ' indicative developer brochure',
    label: 'Greenway View · Developer brochure (PDF)',
    note: 'Indicative type information. Check the plot-specific elevation and specification with the developer.',
  };
}
