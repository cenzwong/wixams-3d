"""Centre lines traced on the committed joint Greenway and Cromwell Phase 2 rasters.
Coordinates are in 754x820 and 550x550 previews, before crop. Reuse locked
registration so a later refit moves the lines with the underlying artwork.
"""
from georef_utils import apply_tf

import json
from pathlib import Path

TRACE_FILE = Path(__file__).resolve().parents[1] / 'data-src/digitised/v3_road_traces.json'
TRACES = {r['id']: r['previewPixels'] for r in json.loads(TRACE_FILE.read_text())['roads']}


def retrace(roads, transforms):
    template = next((r for r in roads if r.get("id") == "gv-cross-mid"), None)
    if template and not any(r.get('id') == 'gv-west-link' for r in roads):
        roads.append(dict(template, id="gv-west-link"))
    for road in roads:
        key = road.get('id')
        if key not in TRACES:
            continue
        gw = key.startswith('gv-')
        tf = transforms['greenway_view' if gw else 'taylor_wimpey_ph2']
        sx, sy = (1883/754, 2048/820) if gw else (2048/550, 2048/550)
        road['pts'] = [[round(v, 2) for v in apply_tf(tf, x*sx, y*sy)]
                       for x, y in TRACES[key]]


def trace_flatfords(buildings, transform):
    """Paired roof halves and detached plot 60 on the 1883x2048 joint JPEG.
    The vector matching pass assigned 56 to the road and shifted the sequence.
    Pixel origin of the verification crop is (1200, 1330)."""
    import math
    from georef_utils import polygon_centroid

    roofs = {
        56: [(89,72),(119,86),(98,130),(68,116)],
        57: [(119,86),(149,100),(128,144),(98,130)],
        58: [(185,120),(213,137),(190,180),(162,163)],
        59: [(213,137),(241,154),(218,197),(190,180)],
        60: [(297,245),(315,215),(356,241),(338,271)],
    }
    for b in buildings:
        if not b['id'].startswith('V3-GW-HOPKINS-'):
            continue
        number = int(b['plotNumber'])
        if number not in roofs:
            continue
        fp = [apply_tf(transform, 1200+x, 1330+y) for x, y in roofs[number]]
        x, z = polygon_centroid(fp)
        bearing = math.degrees(math.atan2(fp[1][0]-fp[0][0], fp[0][1]-fp[1][1]))
        b.update(x=round(x, 2), z=round(z, 2),
                 widthM=round(math.dist(fp[0], fp[1]), 2),
                 depthM=round(math.dist(fp[1], fp[2]), 2),
                 orientationDeg=round(bearing % 360, 1),
                 footprint=[[round(v, 2) for v in pt] for pt in fp],
                 sourceLabel='Hopkins Greenway View joint raster, Oct 2025 · roof outline',
                 planningNote='Illustrative roof trace from joint sales plan. Wall lines and boundaries unverified.')


def trace_tilia_hartwoods(buildings, transform):
    """Roof outlines traced on the 2048x1448 Tilia Greenway View sheet."""
    import math
    from georef_utils import polygon_centroid

    # Crop (605,845), enlarged 8x for review. Keep the gap between 81 and 82.
    crop_quads = {
        80: [(200,112),(360,184),(250,448),(80,376)],
        81: [(360,184),(520,260),(425,520),(250,448)],
        82: [(545,290),(685,350),(600,590),(440,528)],
        83: [(685,350),(845,406),(770,665),(600,590)],
        84: [(845,406),(1008,480),(945,736),(770,665)],
    }
    source_quads = {n: [(605+x/8, 845+y/8) for x,y in q] for n,q in crop_quads.items()}
    # The Chelford at 78 is north of the Hartwood row, beside its garden label.
    source_quads[78] = [(655,793),(677,780),(697,811),(674,824)]
    # Separate the Bideford pair from the three Glemford roofs north of it.
    source_quads.update({
        151: [(480,349),(515,349),(515,371),(480,371)],
        152: [(480,327),(515,327),(515,349),(480,349)],
        153: [(478,294),(514,294),(515,315),(479,315)],
        154: [(478,271),(513,271),(514,294),(478,294)],
        155: [(478,250),(512,250),(513,271),(478,271)],
    })
    for b in buildings:
        if b.get('id') == 'GV-APT-156-163':
            # The affordable block is L-shaped. The old rectangle included
            # parking and the neighbouring Glemford roofs.
            from georef_utils import min_area_rect
            outline = [(445,173),(468,151),(480,151),(480,146),(507,146),
                       (509,180),(518,182),(518,194),(510,194),(510,229),
                       (484,229),(484,195),(478,180),(461,191)]
            fp = [[round(v,2) for v in apply_tf(transform,x,y)] for x,y in outline]
            x,z = polygon_centroid(fp)
            _,w,d,_ = min_area_rect([tuple(p) for p in fp])
            b.update(footprint=fp, x=round(x,2), z=round(z,2), widthM=round(min(w,d),2),
                     depthM=round(max(w,d),2),
                     sourceLabel='Tilia Greenway View sales sheet · indicative block outline',
                     planningNote='Shared block 156–163. Indicative outline from the Tilia sheet; individual unit boundaries are unverified.')
            continue
        if b.get('developer') != 'Tilia Homes':
            continue
        n = int(b['plotNumber']) if str(b.get('plotNumber','')).isdigit() else None
        if n not in source_quads or b.get('sitePlanId') != 'v3-tilia-hopkins-greenway-view-2025':
            continue
        fp = [[round(v,2) for v in apply_tf(transform, x, y)] for x,y in source_quads[n]]
        x,z = polygon_centroid(fp)
        w,d = math.dist(fp[0],fp[1]), math.dist(fp[1],fp[2])
        bearing = math.degrees(math.atan2(fp[1][0]-fp[0][0], -(fp[1][1]-fp[0][1]))) % 360
        b.update(footprint=fp, x=round(x,2), z=round(z,2), widthM=round(min(w,d),2),
                 depthM=round(max(w,d),2), orientationDeg=round(bearing,1),
                 sourceLabel='Tilia Greenway View sales sheet · indicative roof trace',
                 planningNote='Roof traced on the Tilia sales sheet. Plot boundaries and wall lines are unverified.')


def trace_cromwell_ph2_roofs(buildings, transform):
    """Correct oversized raster envelopes on the Phase 2 sheet.

    Component IDs remain synthetic. Vertices follow the visible coloured
    roof outlines in the 2048px source, not legal walls or plot boundaries.
    """
    import math
    from georef_utils import polygon_centroid

    roofs = {
        'V3-TW2-BLDG-13': [(1137,648),(1169,632),(1190,649),(1153,668)],
        'V3-TW2-BLDG-14': [(1094,650),(1136,642),(1145,679),(1102,688)],
        'V3-TW2-BLDG-36': [(1106,1024),(1148,1018),(1155,1065),(1112,1071)],
        'V3-TW2-BLDG-33': [(1062,966),(1117,959),(1124,1020),(1069,1027)],
        'V3-TW2-BLDG-27': [(1171,875),(1222,865),(1231,909),(1179,919)],
        'V3-TW2-BLDG-31': [(1156,923),(1175,919),(1183,957),(1164,961)],
    }
    extra = []
    for b in buildings:
        if b.get('id') not in roofs or b.get('sitePlanId') != 'v3-taylor-wimpey-ph2':
            continue
        if b['id'] == 'V3-TW2-BLDG-36':
            # The raster envelope spans two separate duplex roofs.
            part = dict(b, id='V3-TW2-BLDG-36-part2', unitCount=2)
            b['unitCount'] = 2
            extra.append(part)
        fp = [[round(v,2) for v in apply_tf(transform,x,y)] for x,y in roofs[b['id']]]
        x,z = polygon_centroid(fp)
        dx,dz = fp[1][0]-fp[0][0], fp[1][1]-fp[0][1]
        b.update(x=round(x,2), z=round(z,2), footprint=fp,
                 widthM=round(min(math.dist(fp[0],fp[1]),math.dist(fp[1],fp[2])),2),
                 depthM=round(max(math.dist(fp[0],fp[1]),math.dist(fp[1],fp[2])),2),
                 orientationDeg=round(math.degrees(math.atan2(dx,-dz))%360,1),
                 geometryNote='Indicative roof outline traced from the Cromwell Place Phase 2 sheet. Component identity and walls unverified.')

    for b in extra:
        fp = [[round(v,2) for v in apply_tf(transform,x,y)]
              for x,y in [(1085,1075),(1133,1068),(1139,1118),(1093,1124)]]
        x,z = polygon_centroid(fp)
        dx,dz = fp[1][0]-fp[0][0], fp[1][1]-fp[0][1]
        b.update(x=round(x,2), z=round(z,2), footprint=fp,
                 widthM=round(min(math.dist(fp[0],fp[1]),math.dist(fp[1],fp[2])),2),
                 depthM=round(max(math.dist(fp[0],fp[1]),math.dist(fp[1],fp[2])),2),
                 orientationDeg=round(math.degrees(math.atan2(dx,-dz))%360,1),
                 geometryNote='Second separate roof on the Cromwell Phase 2 sheet. Unit count estimated; plot identity unverified.')
    buildings.extend(extra)


def trace_brook_meadows_block(buildings, transform):
    """Exclude the adjacent yellow roof from the pink Brook Meadows block."""
    import math
    from georef_utils import polygon_centroid

    corners = [(641,631),(695,629),(698,690),(644,692)]
    for b in buildings:
        if b.get('id') != 'V4-BM-BLDG-3' or b.get('sitePlanId') != 'v4-bellway-brook-meadows-2026':
            continue
        fp = [[round(v,2) for v in apply_tf(transform,x,y)] for x,y in corners]
        x,z = polygon_centroid(fp)
        dx,dz = fp[1][0]-fp[0][0], fp[1][1]-fp[0][1]
        b.update(x=round(x,2), z=round(z,2), footprint=fp,
                 widthM=round(min(math.dist(fp[0],fp[1]),math.dist(fp[1],fp[2])),2),
                 depthM=round(max(math.dist(fp[0],fp[1]),math.dist(fp[1],fp[2])),2),
                 orientationDeg=round(math.degrees(math.atan2(dx,-dz))%360,1),
                 geometryNote='Indicative pink roof block traced on the May 2026 sales sheet. Plot identity and wall lines unverified.')


def trace_parcel31_ph2_roofs(buildings, transform):
    """Follow the separate square and L-shaped roof outlines on the joint sheet."""
    import math
    from georef_utils import polygon_centroid, min_area_rect

    reviewed = Path(__file__).resolve().parents[1] / 'data-src/digitised/parcel31_ph2_reviewed_roofs.json'
    roofs = json.loads(reviewed.read_text())['roofs']
    roofs.update({
        'V2-DWH-31P2-30': [(1803.5,687.25),(1823.5,679.25),(1833.75,699.75),(1813.75,708.25)],
        'V2-DWH-31P2-34': [(1780.25,714.5),(1794.75,709.75),(1800.75,720),
                             (1818.75,713.75),(1827,735),(1794.5,747.25)],
    })
    for b in buildings:
        if b.get('id') not in roofs or b.get('sitePlanId') != 'v2-dwh-barratt-parcel31-ph2':
            continue
        fp = [[round(v,2) for v in apply_tf(transform,x,y)] for x,y in roofs[b['id']]]
        x,z = polygon_centroid(fp)
        _,w,d,_ = min_area_rect([tuple(p) for p in fp])
        dx,dz = fp[1][0]-fp[0][0], fp[1][1]-fp[0][1]
        b.update(x=round(x,2), z=round(z,2), footprint=fp,
                 widthM=round(min(w,d),2), depthM=round(max(w,d),2),
                 orientationDeg=round(math.degrees(math.atan2(dx,-dz))%360,1),
                 geometryNote='Indicative roof trace on the joint Parcel 31 Phase 2 sheet. Wall lines and legal boundaries unverified.')


def trace_cromwell_phase1_corner(buildings, transform):
    """The purple 140 roof and the small ancillary blue roof beside 139."""
    by_id = {b['id']: b for b in buildings}
    garage = by_id['V3-TW1-BLDG-6']
    garage.update(propertyType='Garage', houseType='Cromwell Place ancillary building',
                  storeys=1, heightM=3.1,
                  geometryNote='Small ancillary roof beside plot 139 on the sales sheet. Use and height are indicative.')

    for bid in ('V3-TW1-BLDG-27', 'V3-TW1-BLDG-30'):
        by_id[bid].update(propertyType='Garage', houseType='Cromwell Place ancillary building',
                          storeys=1, heightM=3.1,
                          geometryNote='Indicative ancillary roof beside the 106–107 gardens.')
