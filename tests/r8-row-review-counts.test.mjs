import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync, readFileSync} from 'node:fs';

const plots = JSON.parse(readFileSync('public/data/willow-grove-plots.json', 'utf8')).plots;
const details = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));

const rows = [
  {key:'148–153', overlayId:'r8-courts-148-153',
    ids:[148,149,150,151,152,153].map(n=>`V2-BARRATT-${n}`),
    expected:{plots:6,linked:6,gardenOnly:0,unresolved:0,bays:12}},
  {key:'154 and 156–162', overlayId:'r8-courts-154-and-156-162',
    ids:[154,156,157,158,159,160,161,162].map(n=>`V2-BARRATT-${n}`),
    expected:{plots:8,linked:1,gardenOnly:0,unresolved:7,bays:16}},
  {key:'163–170', overlayId:'r8-courts-163-170',
    ids:[163,164,165,166,167,168,169,170].map(n=>`V2-BARRATT-${n}`),
    expected:{plots:8,linked:0,gardenOnly:0,unresolved:8,bays:15}},
  {key:'195–202 and 204', overlayId:'r8-courts-195-202-and-204',
    ids:[195,196,197,198,199,200,201,202,204].map(n=>`V2-BARRATT-${n}`),
    expected:{plots:9,linked:8,gardenOnly:1,unresolved:0,bays:16}},
  {key:'234–244', overlayId:'r8-courts-234-244',
    ids:[234,235,236,237,238,239,240,241].map(n=>`V2-BARRATT-${n}`).concat([242,243,244].map(n=>`V2-BARRATT-R8-${n}`)),
    expected:{plots:11,linked:11,gardenOnly:0,unresolved:0,bays:22}},
  {key:'214–219 and 222–224', overlayId:'r8-courts-214-219-and-222-224',
    ids:[214,215,216,217,218,219,222,223,224].map(n=>`V2-BARRATT-${n}`),
    sourceOnly:[211,212,213,220,221],
    expected:{plots:9,linked:9,gardenOnly:0,unresolved:0,bays:18}},
  {key:'123–131', overlayId:'r8-courts-123-131',
    ids:["V2-BARRATT-123", "V2-BARRATT-124", ...[125,126,127,128,129,130,131].map(n=>`V2-BARRATT-R8-${n}`)],
    expected:{plots:9,linked:8,gardenOnly:0,unresolved:1,bays:16}},
  {key:'132–147', overlayId:'r8-courts-132-147',
    ids:[132,133,134,135,136,137,138,139,140,141,142,143,144,145,146,147].map(n=>`V2-BARRATT-${n}`),
    expected:{plots:16,linked:14,gardenOnly:1,unresolved:1,bays:28}},
  {key:'205–210', files:'205-210', ids:[205,206,207,208,209,210].map(n=>`V2-BARRATT-${n}`), expected:{plots:6,linked:1,gardenOnly:0,unresolved:5,bays:14}},
  {key:'265–271', files:'265-271', ids:[265,266,267,268,269,270,271].map(n=>`V2-BARRATT-${n}`), expected:{plots:7,linked:6,gardenOnly:0,unresolved:1,bays:14}},
  {key:'304 and 306–309', files:'304-309', ids:[304,306,307,308,309].map(n=>`V2-BARRATT-R8-${n}`), expected:{plots:5,linked:0,gardenOnly:0,unresolved:5,bays:10}},
  {key:'310–314', files:'310-314', ids:[310,311,312,313,314].map(n=>`V2-BARRATT-${n}`), expected:{plots:5,linked:0,gardenOnly:0,unresolved:5,bays:10}},
  {key:'315–318', files:'315-318', ids:[315,316,317,318].map(n=>`V2-BARRATT-${n}`), expected:{plots:4,linked:2,gardenOnly:0,unresolved:2,bays:8}},
  {key:'319–322', files:'319-322', ids:[319,320,321,322].map(n=>`V2-BARRATT-${n}`), expected:{plots:4,linked:0,gardenOnly:0,unresolved:4,bays:6}},
  {key:'327–329', files:'327-329', ids:[327,328,329].map(n=>`V2-BARRATT-${n}`), expected:{plots:3,linked:1,gardenOnly:0,unresolved:2,bays:3}},
  {key:'330–332', files:'330-332', ids:[330,331,332].map(n=>`V2-BARRATT-${n}`), expected:{plots:3,linked:3,gardenOnly:0,unresolved:0,bays:6}},
  {key:'334–337', files:'334-337', ids:[334,335,336,337].map(n=>`V2-BARRATT-${n}`), expected:{plots:4,linked:2,gardenOnly:0,unresolved:2,bays:6}},
  {key:'185, 186 and 188–193', overlayId:'r8-courts-185-186-and-188-193',
    ids:[185,186,188,189,190,191,192,193].map(n=>`V2-BARRATT-${n}`),
    expected:{plots:8,linked:8,gardenOnly:0,unresolved:0,bays:16}},
];

function rowCounts(row) {
  let linked=0, gardenOnly=0, unresolved=0, bays=0;
  for (const id of row.ids) {
    assert.ok(plots.some(p=>p.id===id), `source plot ${id} exists`);
    const indicative = details.gardens.filter(g=>g.plotId===id&&g.reviewStatus==='indicative').length;
    const plotBays = details.driveways.filter(d=>d.plotId===id&&d.bay!=null).length;
    bays += plotBays;
    if (indicative===1&&plotBays>0) linked++;
    else if (indicative===1) gardenOnly++;
    else unresolved++;
  }
  return {plots:row.ids.length,linked,gardenOnly,unresolved,bays};
}

test('reviewed R8 rows match their crops, generated data, and documented count table',()=>{
  const overlayReview = readFileSync('docs/qa/alignment-overlays.html', 'utf8');
  const sourceReview = readFileSync('docs/qa/r8-parking-source-review.md', 'utf8');
  const backlog = readFileSync('docs/backlog.md', 'utf8');
  const tableStart = sourceReview.indexOf('| Reviewed row |', sourceReview.indexOf('## Current evidence-count snapshot'));
  assert.notEqual(tableStart, -1, 'source review count table exists');
  const tableLines = sourceReview.slice(tableStart).split('\n').slice(2);
  const documentedRows = [];
  for (const line of tableLines) {
    if (!line.startsWith('|')) break;
    const cells = line.split('|').slice(1, -1).map(value => value.trim());
    if (cells.length === 6 && cells.slice(1).every(value => /^\d+$/.test(value))) {
      documentedRows.push({
        key: cells[0],
        counts: {
          plots: Number(cells[1]),
          linked: Number(cells[2]),
          gardenOnly: Number(cells[3]),
          unresolved: Number(cells[4]),
          bays: Number(cells[5]),
        },
      });
    }
  }
  assert.equal(documentedRows.length, rows.length, 'one documented snapshot row per reviewed fixture');
  const backlogStatus = backlog.match(/^\| G3 \| In progress \| (Ten|\d+) (?:reviewed )?R8 row groups have count regressions;/m);
  assert.ok(backlogStatus, 'backlog G3 status reports the reviewed row count');
  const backlogCount = Number(backlogStatus[1]) || ({Ten: 10}[backlogStatus[1]]);
  assert.equal(backlogCount, rows.length, 'backlog G3 status matches the source-review table');
  const documentedByKey = new Map(documentedRows.map(row => [row.key, row.counts]));
  for (const row of rows) {
    for (const sourceNumber of row.sourceOnly ?? []) {
      assert.equal(plots.some(p => p.sitePlanId === 'v2-barratt-r8r9-2025-sales' && p.plotNumber === String(sourceNumber)), false, `${row.key}: source-only plot ${sourceNumber} has no Barratt R8/R9 parcel`);
    }
    if (row.files) {
      assert.ok(existsSync(`docs/qa/r8-${row.files}-source.jpg`), `${row.key} source crop`);
      assert.ok(existsSync(`docs/qa/r8-${row.files}-overlay.jpg`), `${row.key} registered overlay`);
    } else {
      assert.ok(overlayReview.includes(`id="${row.overlayId}"`), `${row.key} paired source/overlay view`);
    }
    assert.deepEqual(rowCounts(row),row.expected,row.key);
    assert.deepEqual(documentedByKey.get(row.key), row.expected, `${row.key} source-review snapshot`);
  }
});
