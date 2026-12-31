#!/usr/bin/env python3
"""Publish the current geometry QA conflicts with evidence and review requirements."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Decisions from the visual review. These do not certify legal boundaries.
REVIEW_NOTES = {
    'V3-GW-AFF-88 / V3-GW-AFF-91': 'Blocked on source registration: the projected edges fall across the pale garden and road corner on the joint sheet. Reconcile the CAD polygon and joint-image registration before moving either unit.',
    'V3-GW-AFF-93 / V3-GW-AFF-94': 'Blocked on source registration: the projected edges cross the garden labels on the joint sheet. Check the original CAD polygons and plot schedule before adjusting the shared block.',
    'V4-BM-BLDG-2 / V4-BM-BLDG-3': 'Blocked on plot identity: raster IDs do not identify sales plots. The [April 2025 brochure](https://d2xokewp4q7xcs.cloudfront.net/properties/1746011254_Brook_Meadows_Wixams_brochure_%28April_2025%29.pdf#page=3) predates the May 2026 sheet. Confirm the blue terrace and adjacent block against the matching approved plot schedule.',
    'V2-BARRATT-224 / V2-BARRATT-225': 'Blocked on roof identity: the sales sheet has nearby garden labels and parking. Confirm which roof belongs to each Queensville before tracing.',
    'V3-GW-HOPKINS-10 / V3-GW-HOPKINS-12': 'Blocked on roof identity: confirm the Brundon and Southorpe against a plot-level drawing; nearby parking labels are ambiguous.',
    'V3-GW-HOPKINS-10 / V3-GW-HOPKINS-9': 'Blocked on roof identity: confirm the Brundon and Lynford against a plot-level drawing; nearby parking labels are ambiguous.',
}



# The corridor audit uses a nominal width. These source-sheet reviews do not
# establish surveyed kerbs or legal plot boundaries.
ROAD_REVIEW_NOTES = {
    'V3-V32-BLDG-29': 'Blocked on seam registration: the Vistry B terrace is adjacent to the separately registered Greenway spine. Reconcile the two approved layouts at the junction before moving either.',
    'V3-V32-BLDG-36': 'Blocked on seam registration: the Vistry B roof is beside the Greenway north loop. Verify the shared road edge against both revisions.',
    'V3-GW-HOPKINS-28': 'Blocked on roof identity: the projected diamond straddles the road bend on the joint sheet. Confirm the roof against the original CAD polygon and plot schedule.',
    'V4-BM-BLDG-18': 'The May 2026 sheet shows paired roofs behind the frontage. The nominal road corridor reaches the frontage; confirm the kerb and parking edge before changing it.',
    'V4-BM-BLDG-19': 'The May 2026 sheet shows a roof beside the frontage parking. The nominal road corridor is not a surveyed kerb; verify the edge before changing it.',
}


def read(path):
    return json.loads((ROOT / path).read_text())


def render():
    audit = read('docs/qa/geometry-audit-report.json')
    plans = {p['id']: p for p in read('public/data/site-plan-inventory.json')['plans']}
    plots = {p['id']: p for name in ('willow-grove-plots', 'developer-plans')
             for p in read('public/data/' + name + '.json')['plots']}
    roads = read('public/data/town-context.json')['roads']

    def evidence(pid):
        p = plots.get(pid, {})
        plan = plans.get(p.get('sitePlanId'), {})
        label = p.get('sitePlanId') or 'unknown plan'
        url = plan.get('url') or p.get('sourceUrl')
        return f'[{label}]({url})' if url else label

    lines = ['# Geometry conflict register', '',
             'Generated from the geometry audit. A conflict is a detection, not proof of a construction error.',
             'Resolve only against a legible, matching revision with identifiable plots and roads.',
             'Shared-wall contacts classified separately by the audit are excluded.', '',
             '## Building overlaps', '',
             '| Records | Area m² | Source plans | Evidence needed |',
             '| --- | ---: | --- | --- |']
    for hit in audit['buildingOverlaps']['topGenuine']:
        a, b = hit['a'], hit['b']
        need = REVIEW_NOTES.get(f'{a} / {b}',
            'Review required: trace both outlines on the same revision and confirm plot identity.')
        lines.append(f"| {a} / {b} | {hit['areaM2']} | {evidence(a)} / {evidence(b)} | {need} |")
    lines += ['', '## Carriageway conflicts', '',
              '| Record | Road | Depth m | Source plan | Evidence needed |',
              '| --- | --- | ---: | --- | --- |']
    for hit in audit['carriagewayHits']:
        i = hit['roadIndex']
        road = roads[i] if 0 <= i < len(roads) else {}
        label = hit.get('roadId') or hit.get('roadName') or road.get('id') or f'road index {i}'
        need = ('Check the surveyed road edge against the plan registration; OSM centreline is not a surveyed kerb.'
                if hit['source'] == 'osm' else
                'Check the road and roof on the matching plan revision before changing either.')
        if hit['source'] != 'osm':
            need = ROAD_REVIEW_NOTES.get(hit['id'], need)
        lines.append(f"| {hit['id']} | {label} ({hit['source']}) | {hit['depthM']} | "
                     f"{evidence(hit['id'])} | {need} |")
    lines += ['', '## Review limits', '',
              'These entries remain open until their source outlines can be checked. '
              'A raster component ID is not necessarily a sales plot number. '
              'Where identification or revision is uncertain, obtain the approved plot-level drawing '
              'or a survey before changing geometry. Do not move a road merely to clear a collision.', '']
    if len(audit['buildingOverlaps']['topGenuine']) != audit['buildingOverlaps']['genuineOverlaps']:
        raise ValueError('Audit truncates overlap list; extend the audit before publishing the register')
    return '\n'.join(lines)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    path = ROOT / 'docs/qa/geometry-conflict-register.md'
    result = render()
    if args.check:
        if not path.exists() or path.read_text() != result:
            raise SystemExit('Geometry conflict register is stale')
    else:
        path.write_text(result)
