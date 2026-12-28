import test from 'node:test';
import assert from 'node:assert/strict';
import { homeMediaCoverage, coverageMarkdown } from '../scripts/build_home_media_coverage.mjs';

test('coverage separates developers, variants, missing links and proposed homes',()=>{
  const base={developer:'Barratt Homes',houseType:'Norbury',sitePlanId:'v2-barratt-31-1b-sales'};
  const groups=homeMediaCoverage([
    {...base,elevationVariant:'A'}, {...base,elevationVariant:'A'},
    {...base,elevationVariant:'B',developer:'Other builder'},
    {...base,isProposed:true}, {...base,houseType:null}
  ]);
  assert.equal(groups.length,2);
  assert.deepEqual(groups.map(g=>[g.plots,g.linked]),[[2,2],[1,0]]);
  assert.match(coverageMarkdown(groups),/No catalogue link/);
  assert.match(coverageMarkdown(groups),/Publisher link only/);
});
