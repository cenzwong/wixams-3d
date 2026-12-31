import test from 'node:test';
import assert from 'node:assert/strict';
import {changedBudgetValues} from '../src/ui/budget.js';

test('shared budget links omit defaults and retain zero limits',()=>{
  const defaults={village:'all',maxPrice:'',minRate:'',sort:'price',direction:'lowest'};
  assert.deepEqual(changedBudgetValues(defaults,defaults),{});
  assert.deepEqual(changedBudgetValues({...defaults,maxPrice:'410000',minRate:'0'},defaults),
    {maxPrice:'410000',minRate:'0'});
});
