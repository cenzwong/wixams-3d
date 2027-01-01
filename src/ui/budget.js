import {budgetResults,formatPlotPrice,sitePlanOptions} from '../data/filters.js';
import {houseTypeDisplayLabel,plotDisplayLabel} from '../data/plotLabels.js';

export function changedBudgetValues(values, defaults) {
  return Object.fromEntries(Object.entries(values).filter(([key,value])=>value !== defaults[key]));
}

export function formatBudgetRate(value) {
  return Number.isFinite(value) ? value.toFixed(1) : '';
}

// Only link to web sources. Area references remain explicitly unverified.
export function areaEvidenceLinks(reference) {
  if (!Array.isArray(reference?.sources)) return [];
  return [...new Set(reference.sources)].filter(source => {
    if (typeof source !== 'string') return false;
    try { return new URL(source).protocol === 'https:'; } catch { return false; }
  });
}

export function missingVillageCoverageNote(plots) {
  if ((plots || []).some(plot => plot.village === 'v1-lakeview')) return '';
  return 'Village 1 · Lakeview is not included in these filters: 1,407 OSM building features are mapped, but no developer plot labels, home types or plot prices are available.';
}

export function budgetPanel(plots, refresh, select, compact=false) {
  const panel = document.createElement('details');
  panel.className = 'budget-panel';
  panel.innerHTML = '<summary>Budget &amp; results</summary><p class="budget-status" role="status"></p><div class="filter-grid"></div><button type="button" class="link-btn">Clear budget filters</button><div class="budget-list"></div>';
  const grid = panel.querySelector('.filter-grid');
  const controls = {};
  function field(key,title,options,labels = new Map()) {
    const label = document.createElement('label');
    label.textContent = title;
    const input = document.createElement(options ? 'select' : 'input');
    if (options) {
      for (const value of options) {
        const opt = document.createElement('option');
        opt.value = value;
        opt.textContent = labels.get(value) || value.replaceAll('-', ' ');
        input.append(opt);
      }
    } else {
      input.type = 'number';
      input.min = '0';
      input.placeholder = 'Any';
    }
    controls[key] = input;
    input.onchange = () => refresh();
    label.append(input);
    grid.append(label);
  }
  const fields = {village:'Village',developer:'Developer',propertyType:'Property',houseType:'Home type',bedrooms:'Bedrooms',tenure:'Tenure',salesStatus:'Sales status'};
  for(const [key,title] of Object.entries(fields)) {
    const values = [...new Set(plots.map(p=>p[key]).filter(Boolean).map(String))].sort();
    if(values.length) field(key,title,['all',...values]);
  }
  const villageCoverage = missingVillageCoverageNote(plots);
  if (villageCoverage) {
    const note = document.createElement('small');
    note.className = 'span-2';
    note.textContent = villageCoverage;
    grid.append(note);
  }
  field('affordableClassification','Affordable classification',
    ['all','marked_affordable','not_flagged'],
    new Map([['all','All'],['marked_affordable','Marked affordable'],['not_flagged','Not flagged affordable']]));
  const affordableNote = document.createElement('small');
  affordableNote.className = 'span-2';
  affordableNote.textContent = 'Not flagged includes homes without an explicit marker; it does not confirm tenure.';
  grid.append(affordableNote);
  const plans = sitePlanOptions(plots);
  if (plans.length) field('sitePlanId','Site plan / parcel', ['all',...plans.map(p=>p.value)],
    new Map(plans.map(p=>[p.value,p.label])));
  field('minPrice','Min £');
  field('maxPrice','Max £');
  field('minRate','Min £/ft²');
  field('maxRate','Max £/ft²');
  field('areaMode','Area evidence',['verified','reference']);
  if (!plots.some(p => p.internalArea)) {
    const note = document.createElement('small');
    note.className = 'span-2';
    note.textContent = 'No verified internal areas in this view. Reference estimates are opt-in and may differ from the plot.';
    grid.append(note);
  }
  field('evidence','Evidence',['all','asking','guide','possible','unknown']);
  field('sort','Sort by',['price','rate']);
  field('direction','Order',['lowest','highest']);
  const list = panel.querySelector('.budget-list');
  function values() {
    return Object.fromEntries(Object.entries(controls).map(([k,v])=>[k,v.value]));
  }
  const defaults = values();
  function restore(raw) {
    reset();
    if (!raw || raw.length > 2048) return;
    let parsed;
    try { parsed = JSON.parse(raw); } catch { return; }
    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) return;
    for (const [key,input] of Object.entries(controls)) {
      const value = parsed[key];
      if (typeof value !== 'string') continue;
      if (input.type === 'number') {
        if (value !== '' && Number.isFinite(Number(value)) && Number(value) >= 0) input.value = value;
      } else if ([...input.options].some(o=>o.value===value)) input.value=value;
    }
  }
  function serialize() {
    const changed = changedBudgetValues(values(), defaults);
    return Object.keys(changed).length ? JSON.stringify(changed) : '';
  }
  function reset() {
    for(const input of Object.values(controls)) {
      if (input.type === 'number') input.value = '';
      else input.selectedIndex = 0;
    }
  }
  panel.querySelector('button').onclick = () => { reset(); refresh(); };
  function update(candidates) {
    const criteria = values();
    const {rows,unknown,unclassifiedBedrooms} = budgetResults(candidates,criteria);
    const status = [rows.length ? rows.length+' records' :
      unclassifiedBedrooms ? 'No matches with recorded bedroom counts.' : 'No matches. Try wider limits.'];
    if (unclassifiedBedrooms) status.push(unclassifiedBedrooms+' without a recorded bedroom count');
    status.push(unknown+' with insufficient evidence before budget limits');
    panel.querySelector('.budget-status').textContent = status.join(' · ')+'.';
    let shown = 0;
    list.replaceChildren();
    function more() {
      let firstAddedButton = null;
      for(const row of rows.slice(shown,shown+30)) {
        const p = row.plot;
        const button = document.createElement('button');
        button.type = 'button';
        button.textContent = plotDisplayLabel(p)+' · '+houseTypeDisplayLabel(p)+' · '+(p.salesStatus || 'status unknown')+
          ' · '+(row.status==='unknown' ? 'No comparable price' : formatPlotPrice(p))+
          (row.status==='possible' ? ' · possible match' : '')+
          (row.areaEstimated ? ' · reference area estimate' : '')+
          (row.rate != null ? ' · £'+formatBudgetRate(row.rate)+(row.highRate!==row.rate?'–'+formatBudgetRate(row.highRate):'')+'/ft²' : '');
        button.onclick = () => select(p);
        if (!firstAddedButton) firstAddedButton = button;
        list.append(button);
        if (row.areaEstimated && p.areaReference) {
          const evidence = document.createElement('details');
          const summary = document.createElement('summary');
          summary.textContent = 'Area evidence';
          evidence.append(summary);
          const note = document.createElement('p');
          note.textContent = p.areaReference.basis || 'Reference area, unverified for this plot.';
          evidence.append(note);
          for (const [index, url] of areaEvidenceLinks(p.areaReference).entries()) {
            const link = document.createElement('a');
            link.href = url;
            link.textContent = 'Source '+(index+1);
            link.target = '_blank';
            link.rel = 'noopener noreferrer';
            evidence.append(link, document.createTextNode(' '));
          }
          list.append(evidence);
        }
      }
      shown += 30;
      let next = null;
      if(shown < rows.length) {
        next = document.createElement('button');
        next.type = 'button';
        next.textContent = 'Show more';
        next.onclick = () => {
          next.remove();
          const replacement = more();
          const focusTarget = replacement || firstAddedButton;
          if (typeof focusTarget?.focus === 'function') focusTarget.focus();
        };
        list.append(next);
      }
      return next || firstAddedButton;
    }
    if(panel.open) more();
    panel.ontoggle = () => { if(panel.open && !shown) more(); };
    return rows.map(r=>r.plot);
  }
  return {panel,reset,update,restore,serialize};
}
