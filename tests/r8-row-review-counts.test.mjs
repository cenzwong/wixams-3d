import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync, readFileSync} from 'node:fs';

const plots = JSON.parse(readFileSync('public/data/willow-grove-plots.json', 'utf8')).plots;
const details = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));

const rows = [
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

test('reviewed R8 row crops and current evidence counts stay reproducible',()=>{
  const overlayReview = readFileSync('docs/qa/alignment-overlays.html', 'utf8');
  for (const row of rows) {
    if (row.files) {
      assert.ok(existsSync(`docs/qa/r8-${row.files}-source.jpg`), `${row.key} source crop`);
      assert.ok(existsSync(`docs/qa/r8-${row.files}-overlay.jpg`), `${row.key} registered overlay`);
    } else {
      assert.ok(overlayReview.includes(`id="${row.overlayId}"`), `${row.key} paired source/overlay view`);
    }
    assert.deepEqual(rowCounts(row),row.expected,row.key);
  }
});
