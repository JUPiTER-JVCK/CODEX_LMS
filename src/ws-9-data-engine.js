(function () {
  'use strict';

  function csv(source, delimiter = ',') {
    if (![',', ';', '\t'].includes(delimiter)) throw Error('Choose a supported delimiter');
    source = source.replace(/^\ufeff/, '');
    const rows = [];
    let row = [], field = '', quoted = false, closed = false;
    const finishField = () => { row.push(field); field = ''; closed = false; };
    const finishRow = () => { finishField(); rows.push(row); row = []; };
    for (let i = 0; i < source.length; i++) {
      const ch = source[i];
      if (quoted) {
        if (ch !== '"') field += ch;
        else if (source[i + 1] === '"') { field += '"'; i++; }
        else { quoted = false; closed = true; }
      } else if (ch === delimiter) finishField();
      else if (ch === '\r' || ch === '\n') {
        if (ch === '\r' && source[i + 1] === '\n') i++;
        finishRow();
      } else if (closed) throw Error('Expected a delimiter after the closing quote');
      else if (ch === '"') {
        if (field) throw Error('Unexpected quote in an unquoted field');
        quoted = true;
      } else field += ch;
    }
    if (quoted) throw Error('The final quoted field is incomplete');
    if (row.length || field || closed) finishRow();
    return rows;
  }

  function join(left, right, mode) {
    const pairs = [], seen = new Set();
    for (const [key, leftValue] of left) {
      let matched = false;
      right.forEach(([comparison, value], i) => {
        if (mode === 'CROSS' || (key !== null && key === comparison)) {
          pairs.push([leftValue, value]); matched = true; seen.add(i);
        }
      });
      if (!matched && (mode === 'LEFT' || mode === 'FULL')) pairs.push([leftValue, null]);
    }
    if (mode === 'RIGHT' || mode === 'FULL') right.forEach(([, value], i) => {
      if (!seen.has(i)) pairs.push([null, value]);
    });
    return pairs;
  }

  const DEVICES = [
    [1, 2, 'switch'], [2, 1, 'router'], [3, 3, 'radio'], [4, 2, 'router'],
    [5, 1, 'switch'], [6, 1, 'radio'], [7, 2, 'radio'], [8, 3, 'switch'],
    [9, 1, 'switch'], [10, 2, 'switch'], [11, 3, 'router'], [12, 1, 'switch']
  ].map(([id, site_id, kind]) => ({ id, site_id, kind }));
  const SITES = ['East', 'West', 'North'];
  const DEVICE_INDEX = [...DEVICES].sort((a, b) => a.site_id - b.site_id);

  function sql(source, indexed = false) {
    const match = /^SELECT\s+([\w*,()\s]+?)\s+FROM\s+devices(?:\s+JOIN\s+sites\s+ON\s+devices\.site_id\s*=\s*sites\.id)?(?:\s+WHERE\s+site_id\s*=\s*(\d+))?(?:\s+GROUP\s+BY\s+(site_id|site|kind))?\s*;?$/i.exec(source.trim());
    if (!match) throw Error('Use SELECT columns FROM devices with the displayed JOIN, WHERE or GROUP BY clauses');
    const joined = /\bJOIN\s+sites\b/i.test(source);
    const columns = joined ? ['id', 'site_id', 'kind', 'site'] : ['id', 'site_id', 'kind'];
    const selected = match[1] === '*' ? columns : match[1].toLowerCase().split(',').map(key => key.trim());
    const group = match[3]?.toLowerCase();
    const filter = match[2] === undefined ? null : Number(match[2]);
    const useIndex = indexed && filter !== null;
    let checked = 0;
    let rows = DEVICES;
    if (useIndex) {
      let lo = 0, hi = DEVICE_INDEX.length;
      while (lo < hi) {
        const mid = (lo + hi) >> 1; checked++;
        if (DEVICE_INDEX[mid].site_id < filter) lo = mid + 1;
        else hi = mid;
      }
      rows = [];
      while (lo < DEVICE_INDEX.length) {
        checked++;
        const row = DEVICE_INDEX[lo++];
        if (row.site_id !== filter) break;
        rows.push(row);
      }
    } else {
      checked = rows.length;
      if (filter !== null) rows = rows.filter(row => row.site_id === filter);
    }
    if (joined) rows = rows.map(row => ({ ...row, site: SITES[row.site_id - 1] }));
    if (selected.some(key => key !== 'count(*)' && !columns.includes(key)) ||
        (group && !columns.includes(group))) throw Error('Unknown column');
    if (group) {
      if (selected.some(key => key !== 'count(*)' && key !== group)) throw Error('Select the group key or COUNT(*)');
      const counts = new Map();
      for (const row of rows) counts.set(row[group], (counts.get(row[group]) || 0) + 1);
      rows = [...counts].map(([key, count]) => ({ [group]: key, 'count(*)': count }));
    } else if (selected.includes('count(*)')) {
      if (selected.length !== 1) throw Error('Use GROUP BY when mixing an aggregate and columns');
      rows = [{ 'count(*)': rows.length }];
    }
    return { columns: selected, rows: rows.map(row => selected.map(key => row[key])), checked, strategy: useIndex ? 'Index seek' : 'Full scan' };
  }

  const mean = values => values.reduce((sum, value) => sum + value, 0) / values.length;
  function stats(values) {
    const ordered = [...values].sort((a, b) => a - b);
    const quantile = fraction => {
      const position = fraction * (ordered.length - 1);
      const low = Math.floor(position), high = Math.ceil(position);
      return ordered[low] + (ordered[high] - ordered[low]) * (position - low);
    };
    const average = mean(values);
    return { mean: average, median: quantile(0.5), iqr: quantile(0.75) - quantile(0.25),
      deviation: values.length > 1 ? Math.sqrt(values.reduce((sum, value) => sum + (value - average) ** 2, 0) / (values.length - 1)) : 0 };
  }

  const distance = (point, centre) => (point[0] - centre[0]) ** 2 + (point[1] - centre[1]) ** 2;
  function kmeans(points, centres, update = true) {
    const membership = points.map(point => centres.reduce((best, centre, i) =>
      distance(point, centre) < distance(point, centres[best]) ? i : best, 0));
    const next = update ? centres.map((centre, i) => {
      const members = points.filter((_, index) => membership[index] === i);
      return members.length ? [mean(members.map(x => x[0])), mean(members.map(x => x[1]))] : centre;
    }) : centres;
    return { membership, centres: next, inertia: points.reduce((sum, p, i) => sum + distance(p, next[membership[i]]), 0) };
  }

  function association(baskets, x, y) {
    const n = baskets.length;
    const antecedent = baskets.filter(row => row.includes(x)).length;
    const consequent = baskets.filter(row => row.includes(y)).length;
    const joint = baskets.filter(row => row.includes(x) && row.includes(y)).length;
    const confidence = antecedent ? joint / antecedent : 0;
    return { joint, support: n ? joint / n : 0, confidence, lift: consequent ? confidence * n / consequent : 0 };
  }

  function kernel(image, weights) {
    return image.map((row, y) => row.map((_, x) => weights.reduce((sum, weight, i) =>
      sum + weight * (image[y + Math.floor(i / 3) - 1]?.[x + i % 3 - 1] ?? 0), 0)));
  }

  function gradient(points, slope, intercept, rate) {
    const residuals = points.map(([x, y]) => slope * x + intercept - y);
    return [slope - 2 * rate * mean(residuals.map((residual, i) => residual * points[i][0])),
      intercept - 2 * rate * mean(residuals)];
  }

  function confusion(scores, threshold) {
    let tp = 0, fp = 0, tn = 0, fn = 0;
    for (const [score, actual] of scores) {
      if (score >= threshold) { if (actual) tp++; else fp++; }
      else { if (actual) fn++; else tn++; }
    }
    const precision = tp + fp ? tp / (tp + fp) : 0, recall = tp + fn ? tp / (tp + fn) : 0;
    return { tp, fp, tn, fn, precision, recall, f1: precision + recall ? 2 * precision * recall / (precision + recall) : 0,
      falsePositiveRate: fp + tn ? fp / (fp + tn) : 0 };
  }

  window.__dataviz = { csv, join, sql, stats, kmeans, association, kernel, gradient, confusion };
})();
