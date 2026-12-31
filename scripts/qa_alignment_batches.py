"""Inventory published records by source. A roof or a lawn alone is not a verified plot."""
from collections import Counter, defaultdict
import json
import math
from pathlib import Path

from georef_utils import apply_tf

ROOT = Path(__file__).resolve().parents[1]

# Source-reviewed exceptions. A block is not an individual home.
SHARED_BLOCKS = {'V2-BARRATT-31P2-10'}
NO_PRIVATE_LAWN = {'V2-BARRATT-255'}
REVIEW_BLOCKED = {
    'V3-TW1-BLDG-14', 'V3-TW1-BLDG-16', 'V3-TW1-BLDG-19',
    'V3-TW1-BLDG-20', 'V3-TW1-BLDG-23', 'V3-TW1-BLDG-31',
    'V3-TW1-BLDG-32', 'V3-TW1-BLDG-34', 'V3-TW1-BLDG-36',
}


def read(name):
    return json.loads((ROOT / 'public/data' / (name + '.json')).read_text())


def registration_checks():
    # V41009-102-O crop starts at (282,717), doubled for tracing.
    # Least squares fit to six shared roof corners on the 2048px 2B sheet.
    tf = json.loads((ROOT / 'scripts/developer_plans_locked.json').read_text())['transforms']['barratt_31_2b']
    checks = [(101,237,326,1327),(336,185,484,1278),(514,184,604,1267),(795,217,797,1275)]
    for u,v,x,y in checks:
        a = 0.682428387*u + 0.0598033128*v + 243.459966
        b = -0.0527490328*u + 0.679508296*v + 1169.18172
        yield u,v,x,y,math.dist(apply_tf(tf,a,b),apply_tf(tf,x,y))


def main():
    plots = read('willow-grove-plots')['plots'] + read('developer-plans')['plots']
    details = read('site-details')
    traces = Counter(g['plotId'] for g in details['gardens']
                     if g.get('plotId') and g.get('reviewStatus') == 'indicative')
    bays = Counter(b['plotId'] for b in details['driveways'] if b.get('plotId') and b.get('bay'))
    groups = defaultdict(list)
    for p in plots:
        groups[p.get('sitePlanId') or p.get('parcel') or 'Unassigned'].append(p)

    def classify(p):
        # Ancillary buildings are not residential garden-review tasks. Keep
        # this check ahead of trace counts so stale geometry cannot make a
        # garage look like a linked dwelling in the queue.
        if p.get('propertyType') in ('Garage', 'GarageBlock'):
            return 'ancillary'
        if traces[p['id']] == 1:
            return 'linked' if bays[p['id']] else 'garden_only'
        if p['id'] in SHARED_BLOCKS or p.get('propertyType') in ('Apartments', 'Retail', 'Civic', 'Healthcare', 'Education'):
            return 'shared_review'
        if p['id'] in NO_PRIVATE_LAWN and bays[p['id']]:
            return 'parking_only'
        if p['id'] in REVIEW_BLOCKED:
            return 'review_blocked'
        return 'unreviewed'

    # Independent evidence dimensions preserve the original queue counts.
    evidence = []
    driveway_counts = Counter(
        d['plotId'] for d in details['driveways']
        if d.get('plotId') and d.get('bay') is not None
    )
    for p in sorted(plots, key=lambda p: p['id']):
        if not p['id'].startswith('V3-TW1-'):
            continue
        pid = p['id']
        if p.get('propertyType') == 'Garage':
            evidence.append((pid, 'Ancillary', 'Roof reviewed', 'Not applicable', 'Not applicable'))
        elif pid in {'V3-TW1-P101', 'V3-TW1-P102', 'V3-TW1-P133'}:
            parking = (f"{driveway_counts[pid]} marked spaces" if driveway_counts[pid]
                       else 'Unassigned')
            source = next((s for s in p.get('sources', [])
                           if s.get('quality') == 'developer_first_party'), None)
            source_link = (f"[{source.get('label', 'Developer source')}]({source['url']})"
                           if source and source.get('url') else 'Unavailable')
            evidence.append((pid, 'Residential', 'Indicative roof', 'Boundary unverified',
                             parking, source_link))
        elif pid == 'V3-TW1-BLOCK-108-116':
            evidence.append((pid, 'Shared block · 9 units', 'Indicative roof', 'Shared review', 'Unassigned'))

    # Summarise available evidence for every plan using the published records.
    # These counts describe evidence presence and do not certify ownership.
    evidence_summary = []
    for key, rows in sorted(groups.items()):
        counts = Counter()
        for p in rows:
            pid = p['id']
            use = p.get('propertyType', 'Unknown')
            counts['ancillary'] += use in ('Garage', 'GarageBlock')
            counts['shared'] += use == 'Apartments' or pid in SHARED_BLOCKS
            counts['garden'] += traces[pid] == 1
            counts['bay'] += bays[pid] > 0
            counts['multiple_gardens'] += traces[pid] > 1
        evidence_summary.append((key, len(rows), counts))

    lines = [
        '# Alignment review queue', '',
        'Rebuilt by `npm run data`. Linked means one indicative garden and at least one numbered bay. '
        'Garden only means the lawn passed display checks and parking still needs review. '
        'Parking only means marked spaces are reviewed and no private lawn is identifiable. '
        'Ancillary records are garages or garage blocks and are excluded from residential garden tasks. '
        'Shared review covers apartments, source-identified blocks and non-residential buildings. '
        'Review blocked means the source was inspected and a specific source gap remains. Other unreviewed records need source classification. Counts do not certify legal boundaries.',
        '', '| Plan or parcel | Records | Linked | Garden only | Parking only | Ancillary | Shared review | Review blocked | Unreviewed |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    pending = []
    for key,rows in sorted(groups.items()):
        counts = Counter(classify(p) for p in rows)
        lines.append(f"| {key} | {len(rows)} | {counts['linked']} | {counts['garden_only']} | "
                     f"{counts['parking_only']} | {counts['ancillary']} | {counts['shared_review']} | "
                     f"{counts['review_blocked']} | {counts['unreviewed']} |")
        for status in ('ancillary', 'garden_only', 'parking_only', 'unreviewed', 'shared_review', 'review_blocked'):
            remaining = sorted(p['id'] for p in rows if classify(p) == status)
            if not remaining:
                continue
            pending.extend(['', f'### {key} · {status}', ''])
            for i in range(0,len(remaining),12):
                pending.append('- ' + ', '.join(remaining[i:i+12]))
    lines.extend(['', '## Cromwell Phase 1 evidence review', '',
                  'Use these independent evidence fields when selecting work. Garage records require no private garden. '
                  'A reviewed roof does not establish a garden boundary or parking allocation.', '',
                  '| Record | Use | Roof | Garden | Parking | Source |',
                  '|---|---|---|---|---|---|'])
    lines.extend('| ' + ' | '.join(row) + ' |' for row in evidence)
    lines.extend(['', '## Evidence coverage by plan', '',
                  'Columns overlap. A numbered bay indicates at least one linked bay. '
                  'Shared and ancillary use require separate source review. Multiple gardens require investigation.', '',
                  '| Plan | Records | Ancillary | Shared | Garden | Numbered bay | Multiple gardens |',
                  '|---|---:|---:|---:|---:|---:|---:|'])
    for key, total, counts in evidence_summary:
        lines.append(f"| {key} | {total} | {counts['ancillary']} | {counts['shared']} | "
                     f"{counts['garden']} | {counts['bay']} | {counts['multiple_gardens']} |")
    known_ids = {p['id'] for p in plots}
    orphan_gardens = sorted((g for g in details['gardens']
                            if g.get('plotId') and g['plotId'] not in known_ids),
                           key=lambda g: g['id'])
    lines.extend(['', '## Garden references awaiting reconciliation', '',
                  'These records reference IDs absent from the published plot list. '
                  'Check source revisions and replacement IDs before relinking or removing them.', ''])
    lines.extend(f"- {g['id']} → {g['plotId']} ({g.get('reviewStatus', 'unknown')})"
                 for g in orphan_gardens)
    # The source roof replacement is a candidate for review only. Old garden
    # polygons are withheld until their boundaries have been traced again.
    candidates = {'V3-TW1-BLDG-24': 'V3-TW1-P133'}
    lines.extend(f"- Candidate {old} → {new} · roof replacement only; garden boundary unverified."
                 for old, new in candidates.items() if old not in known_ids and new in known_ids)

    statuses = Counter(g['reviewStatus'] for g in details['gardens'])
    fences = sum(f.get('reviewStatus')=='indicative' for f in details['fences'])
    lines.extend(['', '## Private boundaries', '',
        f"{statuses['indicative']} indicative gardens and {fences} unique fence segments pass the display checks. "
        f"{statuses['unverified']} inferred garden records stay off the map. A null revision means the sheet revision is unconfirmed.",
        '', 'Withheld traces', ''])
    lines.extend(f"- {g['id']} ({g['conflict']})" for g in details['gardens'] if g.get('conflict'))
    lines.extend(['', '## East park registration', '',
        'DWH 1D plots 234–239 use a local fit to the neighbouring roofs printed in grey on Barratt 2B. '
        'Coordinates on the 1D crop start at (805,433) and use 145% scale. '
        'The four crop → 2B controls are (144,535) → (1410,277), (254,374) → (1518,276), '
        '(345,315) → (1571,296) and (430,245) → (1626,315). '
        'These are training points. The fit is indicative and should not be extrapolated to the rest of 1D.',
        '', 'The parking aisle beside plots 252–255 terminates at the parking court on 2B. '
        'Its far end is intentionally open in the topology report. Plot 255 has a marked bay and no identifiable private lawn.'])
    lines.extend(['', '## South edge registration', '',
        'Council sheet V41009-102-O at double resolution from pixel (282, 717), compared with Barratt 2B at 2048 px. '
        'Six training pairs (council → sales) were (82,82) → (304,1221), (155,162) → (359,1271), (261,91) → (427,1217), '
        '(410,103) → (530,1217), (691,139) → (723,1228) and (824,154) → (815,1230).',
        '', 'Four separate roof corners test local sheet agreement. They cannot establish survey accuracy, legal boundaries or precision beyond this frontage.',
        '', '| Council crop | 2B | Separation |', '|---|---|---:|'])
    for u,v,x,y,error in registration_checks():
        lines.append(f'| {u}, {v} | {x}, {y} | {error:.2f} m |')
    lines.extend(['', '## Cromwell Phase 1 frontages', '',
        'Source plot labels 150, 140, 139 and 124 identify four garden enclosures and two parking bays each on the Taylor Wimpey Phase 1 sales sheet. '
        'The associated map IDs are raster components. The garden edges follow the visible green areas and the bays follow the numbered rectangles. '
        'These are indicative traces. Legal boundaries and wall lines remain unverified.'])
    lines.extend(['', '## Cromwell west row', '',
        'The Phase 1 sheet shows separate pink roofs and green enclosures for 148 and 149. '
        'The two bays labelled 149 are traced. Parking for 148 is unassigned; the source crop has no plot-labelled pair. '
        'The 142–147 row follows the visible green enclosures, including the stepped edge at 145. Its two labelled 145 bays are linked. '
        'The crop shows no plot-labelled bay rectangles for 142–144 or 146–147. See docs/qa/cromwell-142-149-parking-review.md.'])
    lines.extend(['', '## Cromwell east row', '',
        'The Phase 1 sheet shows three separate yellow roofs at 151–153. The former raster envelope is replaced by individual indicative roofs. '
        'The two bays for 152 are south of the gardens. The labelled pairs for 151 and 153 are north of the roofs.'])
    lines.extend(['', '## Cromwell eastern terraces', '',
        'Plots 154–162 replace three merged raster envelopes. Gardens follow the green areas to the west. '
        'The 156, 159 and 162 pairs are transverse bays south of their roofs. The remaining pairs lie east of the roofs. '
        'The 154–159 and 160–162 detail reviews confirm the nine plot links and leave nearby V-marked spaces unassigned; '
        'see [154–159](cromwell-154-159-review.md) and [160–162](cromwell-160-162-review.md).'])
    lines.extend(['', '## Cromwell southern court', '',
        'The three roofs at 125–127 are traced separately. Six numbered bays sit across the path from the gardens. '
        'Visitor spaces on the road remain unassigned. The adjacent 128–130 roofs and six labelled bays are also traced.'])
    lines.extend(['', '## Cromwell central terraces', '',
        'The 131–132 and 134–135 roofs replace two merged raster envelopes. '
        'The two 131 bays are west of the roof. Parking for 132, 134 and 135 remains unassigned.'])
    lines.extend(['', '## Cromwell 105–107', '',
        'Three garden outlines follow the source roofs and the edges of two ancillary buildings. '
        'The 105 bays are east of the house. Parking for 106 and 107 remains unassigned.'])
    lines.extend(['', '## Cromwell 101–104', '',
        'The southern pink row has three roofs beside the brown 104 roof. '
        'The 102 and 103 parking pairs are labelled on the sheet. '
        'The crop shows two 104 labels beside the brown roof, but the candidate bay polygons overlap the registered P104 roof, so parking remains unassigned; see docs/qa/cromwell-104-parking-review.md. '
        'The red sales line does not establish the 101/102 garden boundary, so their gardens remain untraced. '
        'The 104 garden follows the adjacent mapped roof edge.'])
    lines.extend(['', '## Cromwell 117–123', '',
        'Seven individual roofs and indicative garden outlines replace three raster envelopes. '
        'The crop at original pixels (215, 1170)–(300, 1250) shows two spaces labelled 118 and two labelled 119 beside the block; '
        'the nearby crop at (320, 1190)–(370, 1260) shows two spaces labelled 120 and two labelled 121. '
        'The remote court at (350, 1080)–(520, 1220) also shows two spaces labelled 123 and two labelled 122. '
        'These twelve marked spaces are traced independently and linked to their matching plot labels. '
        'Plot 117 parking remains unassigned; the inspected crops do not establish a similarly clear match for it. '
        'The bay outlines are indicative source-sheet traces, not title or allocated parking boundaries.',
        '', 'Legacy roof identity review: BLDG-14, 16, 20, 23, 31, 32 and 36 overlay source roofs near printed labels, but the sheet has no key linking their historic TW1 component IDs to those plot labels. '
        'Keep those seven mappings unchanged pending an approved schedule; see docs/qa/cromwell-identity-review.md. '
        'The remaining review-blocked roof identities include V3-TW1-BLDG-19 and V3-TW1-BLDG-34. '
        'BLDG-19 overlaps the region around the shared 117–123 block, and BLDG-34 is near the 114 parking label and an ancillary-looking roof. '
        'The current sheet does not provide a reliable unit schedule for either model ID. '
        'Keep their identities and private boundaries unresolved until an approved plot schedule and matching revision are available.'])
    lines.extend(['', '## Cromwell 108–116', '',
        'The labelled L-shaped roof is represented as one shared block. '
        'Individual unit boundaries and the surrounding numbered bays remain unassigned.'])
    lines.extend(['', '## Cromwell 133', '',
        'The labelled roof is traced between gardens 132 and 134. '
        'The nearby 132, 134 and 133 arrowheads do not form plot-specific bay pairs; parking for 132–135 remains unassigned. '
        'See docs/qa/cromwell-132-135-parking-review.md.'])
    lines.extend(['', '## Review order', '',
        '- Check southern court kerbs at council records 79, 88 and 90 against both frontage rows. Keep DWH 162 visible.',
        '- Resolve Barratt 2B east and west streets, then the remaining 1B and R8/R9 records. Check adjacent council blocks before publishing each row.',
        '- Check other plans against their own legends. The site plan inventory tracks unavailable sheets and conflicting revisions.',
        '- GitHub issues [3](https://github.com/cenzwong/wixams-3d/issues/3) and [4](https://github.com/cenzwong/wixams-3d/issues/4) cover garden review and plan alignment. '
        'Issues [5](https://github.com/cenzwong/wixams-3d/issues/5), [6](https://github.com/cenzwong/wixams-3d/issues/6), [7](https://github.com/cenzwong/wixams-3d/issues/7) and [8](https://github.com/cenzwong/wixams-3d/issues/8) cover navigation, media, pricing and filters.',
        '', '## Records awaiting classification', *pending])
    (ROOT / 'docs/qa/alignment-batches.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')


if __name__ == '__main__':
    main()
