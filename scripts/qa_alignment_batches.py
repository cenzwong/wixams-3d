"""Inventory published records by source. A roof or a lawn alone is not a verified plot."""
from collections import Counter, defaultdict
import json
import math
from pathlib import Path

from georef_utils import apply_tf

ROOT = Path(__file__).resolve().parents[1]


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
                     if g.get('plotId') and g['id'].startswith(('GDN-1B-', 'GDN-2B-', 'GDN-R8-')))
    bays = Counter(b['plotId'] for b in details['driveways'] if b.get('plotId') and b.get('bay'))
    groups = defaultdict(list)
    for p in plots:
        groups[p.get('sitePlanId') or p.get('parcel') or 'Unassigned'].append(p)
    lines = [
        '# Alignment review queue', '',
        'Rebuilt by `npm run data`. A linked trace has one explicitly drawn 1B, 2B or R8 garden and at least one numbered bay. '
        'This checks coverage only. Other records need classification, including flats, shared blocks, garages and proposals where a private garden may not apply.',
        '', '| Plan or parcel | Records | Linked traces | To classify |', '|---|---:|---:|---:|']
    pending = []
    for key,rows in sorted(groups.items()):
        remaining = [p['id'] for p in rows if traces[p['id']] != 1 or not bays[p['id']]]
        lines.append(f'| {key} | {len(rows)} | {len(rows)-len(remaining)} | {len(remaining)} |')
        if remaining:
            pending.extend(['', f'### {key}', ''])
            for i in range(0,len(remaining),12):
                pending.append('- ' + ', '.join(sorted(remaining)[i:i+12]))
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
