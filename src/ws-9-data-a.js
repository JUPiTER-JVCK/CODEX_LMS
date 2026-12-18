(function () {
  'use strict';
  const W = window.__widgets, D = () => window.__dataviz;

  W.csvparse = function () {
    const L = window.__v3lab, p = L.panel('Inspect a CSV record', 'Compare the source with the parsed fields. Quoted newlines stay inside their field.', 'data');
    const delimiter = L.choose(p.controls, 'Delimiter', [[',', 'Comma'], [';', 'Semicolon'], ['\t', 'Tab']], draw);
    const source = L.field(p.controls, 'CSV source', 'textarea', { maxlength: '12000', spellcheck: 'false' }, draw);
    source.value = 'site,count,notes\n"Hall, East",3,"Checked ""A""\nReady"\nWest,NA,""';
    function draw() {
      try {
        const [header, ...rows] = D().csv(source.value, delimiter.value);
        if (!header) { p.show('No records'); return; }
        p.show(rows.length + ' data rows · ' + new TextEncoder().encode(source.value).length + ' source bytes',
          L.table(header, rows), ...rows.some(row => row.length !== header.length) ? ['A row has a different field count from the header'] : []);
      } catch (error) { p.show(error.message); }
    }
    draw(); return p.root;
  };

  W.sqljoin = function () {
    const L = window.__v3lab, p = L.panel('Match rows across a join', 'Follow each key on both sides. NULL keys never compare as equal.', 'data');
    const mode = L.choose(p.controls, 'Join type', ['INNER', 'LEFT', 'RIGHT', 'FULL', 'CROSS', 'SELF'], draw);
    const left = [[1, 'East'], [2, 'West'], [null, 'Unknown']];
    const right = [[1, 'Router'], [1, 'Switch'], [3, 'Repeater'], [null, 'Spare']];
    function draw() {
      const self = mode.value === 'SELF';
      const pairs = D().join(left, self ? left : right, self ? 'INNER' : mode.value);
      p.show(L.table(['Site key', 'Site'], left), L.table(['Related key', self ? 'Site alias' : 'Device'], self ? left : right),
        pairs.length + ' result rows', L.table(['Left value', 'Right value'], pairs));
    }
    draw(); return p.root;
  };

  W.sqlbench = function () {
    const L = window.__v3lab, p = L.panel('Compare a scan and an index seek',
      'Query the built-in devices and sites tables. The step count measures inspected rows and key comparisons in this model.', 'data');
    const examples = [
      'SELECT id, kind FROM devices WHERE site_id = 3',
      'SELECT site, COUNT(*) FROM devices JOIN sites ON devices.site_id = sites.id GROUP BY site',
      'SELECT kind, COUNT(*) FROM devices GROUP BY kind'
    ];
    const preset = L.choose(p.controls, 'Query example', examples, () => { query.value = preset.value; draw(); });
    const indexed = L.field(p.controls, 'Use site_id index', 'input', { type: 'checkbox' }, draw);
    const query = L.field(p.controls, 'Query', 'textarea', { maxlength: '1000', spellcheck: 'false' }, draw);
    query.value = examples[0];
    function draw() {
      try {
        const result = D().sql(query.value, indexed.checked);
        p.show(result.strategy + ' · ' + result.checked + ' steps · ' + result.rows.length + ' results',
          L.table(result.columns, result.rows));
      } catch (error) { p.show(error.message); }
    }
    draw(); return p.root;
  };

  const ANSCOMBE = [
    [[10,8.04],[8,6.95],[13,7.58],[9,8.81],[11,8.33],[14,9.96],[6,7.24],[4,4.26],[12,10.84],[7,4.82],[5,5.68]],
    [[10,9.14],[8,8.14],[13,8.74],[9,8.77],[11,9.26],[14,8.10],[6,6.13],[4,3.10],[12,9.13],[7,7.26],[5,4.74]],
    [[10,7.46],[8,6.77],[13,12.74],[9,7.11],[11,7.81],[14,8.84],[6,6.08],[4,5.39],[12,8.15],[7,6.42],[5,5.73]],
    [[8,6.58],[8,5.76],[8,7.71],[8,8.84],[8,8.47],[8,7.04],[8,5.25],[19,12.50],[8,5.56],[8,7.91],[8,6.89]]
  ];

  W.dsstats = function () {
    const L = window.__v3lab, p = L.panel('Compare distribution and shape', 'Move the outlier or compare the four Anscombe datasets with similar summaries.', 'data');
    const sample = L.choose(p.controls, 'Dataset', [['lab', 'Latency readings'], ['0', 'Anscombe I'], ['1', 'Anscombe II'], ['2', 'Anscombe III'], ['3', 'Anscombe IV']], draw);
    const outlier = L.field(p.controls, 'Outlier, milliseconds', 'input', { type: 'range', min: '16', max: '65', value: '24' }, draw);
    let points = [], maxX = 1, maxY = 1;
    const view = L.graph(p, 'Scatter plot of paired readings. Exact coordinates are listed below.', (ctx, w, h, color) => {
      ctx.strokeStyle = color('--dim'); ctx.strokeRect(16, 12, w - 28, h - 28);
      ctx.fillStyle = color('--v3-accent');
      for (const [x, y] of points) {
        ctx.beginPath(); ctx.arc(16 + (w - 28) * x / maxX, h - 16 - (h - 28) * y / maxY, 4, 0, Math.PI * 2); ctx.fill();
      }
    });
    function draw() {
      const isLab = sample.value === 'lab';
      outlier.disabled = !isLab;
      points = isLab ? [12,13,14,14,15,16,+outlier.value].map((y, i) => [i + 1, y]) : ANSCOMBE[+sample.value];
      maxX = isLab ? 8 : 20; maxY = isLab ? 70 : 14;
      const stat = D().stats(points.map(pair => pair[1]));
      view.redraw();
      p.show('Mean ' + stat.mean.toFixed(2) + ' · Median ' + stat.median.toFixed(2) + ' · IQR ' + stat.iqr.toFixed(2) +
        ' · Sample SD ' + stat.deviation.toFixed(2), L.table([isLab ? 'Reading' : 'X', isLab ? 'Milliseconds' : 'Y'], points));
    }
    draw(); return p.root;
  };

  W.dmkmeans = function () {
    const L = window.__v3lab, p = L.panel('Assign points to centres', 'Place a point on the chart or enter its coordinates. Step once to update the centroids.', 'data');
    const initialPoints = [[2,2],[3,1],[4,2],[6,8],[8,7],[7,9]];
    const initialCentres = [[2,4],[8,5]];
    let points = structuredClone(initialPoints), centres = structuredClone(initialCentres), turn = 0;
    const x = L.field(p.controls, 'Point X, 0–10', 'input', { type: 'number', min: '0', max: '10', value: '5' });
    const y = L.field(p.controls, 'Point Y, 0–10', 'input', { type: 'number', min: '0', max: '10', value: '5' });
    const clamp = v => Math.round(Math.max(0, Math.min(10, v)) * 10) / 10;
    const add = (a, b) => { if (points.length < 100) points.push([clamp(a), clamp(b)]); draw(); };
    L.button(p.controls, 'Add point', () => add(+x.value, +y.value));
    L.button(p.controls, 'Step assign and update', () => { centres = D().kmeans(points, centres).centres; turn++; draw(); });
    L.button(p.controls, 'Reset points', () => { points = structuredClone(initialPoints); centres = structuredClone(initialCentres); turn = 0; draw(); });
    const view = L.graph(p, 'K-means scatter plot with two labelled centroids', (ctx, w, h, color) => {
      const scaleX = value => 12 + value / 10 * (w - 24), scaleY = value => h - 12 - value / 10 * (h - 24);
      const fills = [color('--v3-accent'), color('--v3-alt')];
      const state = D().kmeans(points, centres, false);
      points.forEach(([a, b], i) => {
        ctx.fillStyle = fills[state.membership[i]]; ctx.beginPath(); ctx.arc(scaleX(a), scaleY(b), 4, 0, Math.PI * 2); ctx.fill();
      });
      centres.forEach(([a, b], i) => {
        ctx.strokeStyle = fills[i]; ctx.lineWidth = 2; ctx.strokeRect(scaleX(a) - 6, scaleY(b) - 6, 12, 12);
        ctx.fillStyle = color('--fg'); ctx.fillText(String(i + 1), scaleX(a) + 8, scaleY(b));
      });
    });
    view.canvas.addEventListener('click', event => {
      const bounds = view.canvas.getBoundingClientRect();
      add(10 * (event.clientX - bounds.left - 12) / (bounds.width - 24),
        10 * (bounds.bottom - event.clientY - 12) / (bounds.height - 24));
    });
    function draw() {
      const state = D().kmeans(points, centres, false);
      view.redraw();
      p.show('Iteration ' + turn + ' · Inertia ' + state.inertia.toFixed(2) + ' · ' + points.length + ' points',
        L.table(['Centre', 'X', 'Y', 'Members'], centres.map(([a, b], i) =>
          [i + 1, a.toFixed(2), b.toFixed(2), state.membership.filter(value => value === i).length])));
    }
    draw(); return p.root;
  };

  W.dmapriori = function () {
    const L = window.__v3lab, p = L.panel('Compare a basket rule with its baseline', 'Change the antecedent, consequent or support threshold.', 'data');
    const items = ['bread', 'milk', 'tea', 'oats'];
    const baskets = [['bread','milk'],['bread','oats'],['tea','oats'],['milk','bread'],['milk'],['tea','bread']];
    const x = L.choose(p.controls, 'Antecedent', items, draw);
    const y = L.choose(p.controls, 'Consequent', items, draw);
    y.value = 'milk';
    const minimum = L.field(p.controls, 'Minimum support, percent', 'input', { type: 'range', min: '0', max: '100', value: '30' }, draw);
    function draw() {
      if (x.value === y.value) { p.show('Choose different items'); return; }
      const r = D().association(baskets, x.value, y.value);
      p.show(x.value + ' → ' + y.value + ' · ' + r.joint + ' of ' + baskets.length + ' baskets contain both',
        L.bars([['Support', r.support, (r.support * 100).toFixed(1) + '%'], ['Confidence', r.confidence, (r.confidence * 100).toFixed(1) + '%']], 1),
        'Lift ' + r.lift.toFixed(2) + ' · Threshold ' + minimum.value + '% · ' + (r.support * 100 >= +minimum.value ? 'Retain pair' : 'Prune pair'),
        L.table(['Basket', 'Items'], baskets.map((basket, i) => [i + 1, basket.join(', ')])));
    }
    draw(); return p.root;
  };
})();
