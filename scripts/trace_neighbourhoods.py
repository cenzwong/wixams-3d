"""Indicative centrelines traced on scaled previews, without moving buildings."""
from georef_utils import apply_tf


def retrace_neighbourhoods(roads, transforms):
    index = {road.get('id'): road for road in roads}

    def trace(key, sx, sy, paths):
        for rid, points in paths.items():
            index[rid]['pts'] = [
                [round(v, 2) for v in apply_tf(transforms[key], x*sx, y*sy)]
                for x, y in points
            ]

    trace('abbey_royal_gardens', 1243/340, 2048/560, {
        'rg-north-loop': [(324, 168), (309, 179), (232, 179), (174, 157), (185, 131), (213, 121), (298, 99), (309, 148), (309, 179)],
        'rg-ph2-west': [(118, 302), (142, 244), (167, 179), (174, 157)]})

    # Brook Meadows: local metres from the bundled OSM service and
    # construction ways, interpolated between mapped sections.
    index['bm-beeston-way']['sourceLabel'] = 'Brook Meadows layout and OpenStreetMap access ways (indicative links)'
    index['bm-beeston-way']['pts'] = [[-883.9, -109], [-908.1, -111.1], [-946, -117], [-957, -119], [-963.3, -126], [-969, -130], [-983, -132], [-997.8, -92.9]]
    index['bm-kendal-drive']['sourceLabel'] = 'Brook Meadows layout and OpenStreetMap access ways (indicative links)'
    index['bm-kendal-drive']['pts'] = [[-997.8, -92.9], [-1019.5, -20.8], [-1021.5, -9.6], [-1021.1, 1.2], [-1018.9, 13.3], [-1014.5, 23.5], [-1005.2, 40.5], [-998.8, 37.1], [-983.7, 29.2], [-965.2, 21.5], [-944.5, 16.8], [-881.2, 4.2]]
    index['bm-middleham-road']['sourceLabel'] = 'Brook Meadows layout and OpenStreetMap access ways (indicative links)'
    index['bm-middleham-road']['pts'] = [[-1005.2, 40.5], [-999.1, 51.4], [-972.4, 94.2], [-965.7, 105], [-952.2, 123.7], [-942.8, 139.8], [-911.9, 124.6], [-898, 111], [-866.6, 94.4], [-855.9, 88.8]]
    trace('vistry_parcel32', 1874/458, 2048/500, {
        'v32-sorrel-lane': [(123, 41), (101, 99), (71, 180), (49, 265), (55, 325), (76, 420)],
        'v32-oregano-way': [(101, 99), (197, 109), (217, 67), (306, 94), (284, 190)],
        'v32-lovage-drive': [(197, 109), (158, 242), (142, 289), (144, 314), (155, 367)],
        'v32-parsley-lane': [(284, 190), (251, 261), (238, 301), (249, 324)],
        'v32-chicory-way': [(158, 242), (251, 261)],
        'v32-thyme-walk': [(284, 190), (398, 201)],
        'v32-basil-way': [(55, 325), (64, 319), (144, 313)],
        'v32-elderflower-walk': [(249, 324), (274, 305), (384, 296)],
        'v32-brookside-road': [(421, 114), (398, 201), (384, 296)]})
    trace('dwh_barratt_parcel31_ph1', 2048/600, 1449/425, {
        'wg31b-alder-street': [(426, 134), (407, 146), (380, 165), (370, 183), (360, 207), (348, 237), (338, 267)],
        'wg31b-larch-drive': [(260.4, 147.6), (256, 151), (266, 165), (272, 172), (292, 179), (314, 185), (338, 192), (338, 197), (344, 202), (354, 205), (360, 207)]})
