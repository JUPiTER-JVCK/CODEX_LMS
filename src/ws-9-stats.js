/* statsim: sampling you can watch. args.mode is
   clt   sample means pile up into a bell, whatever the population looks like
   ci    fifty 95% intervals and how many of them miss
   ab    compare two versions a thousand times: false alarms, power, and what peeking does */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;
  const POP = {
    bell: ['Bell curve', r => 50 + 12 * r.normal(), 50, 12, 0, 100],
    skew: ['Waiting times', r => -20 * Math.log(1 - r()), 20, 20, 0, 100],
    two: ['Two groups', r => (r() < 0.6 ? 25 : 75) + 6 * r.normal(), 45, Math.sqrt(36 + 0.24 * 2500), 0, 100],
    rare: ['One in twenty', r => r() < 0.05 ? 100 : 0, 5, 100 * Math.sqrt(0.05 * 0.95), 0, 100]
  };
  const normCdf = z => { const t = 1 / (1 + 0.2316419 * Math.abs(z)), d = 0.3989422804 * Math.exp(-z * z / 2), p = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274)))); return z > 0 ? 1 - p : p; };
  /** Two-sided p-value of a two-proportion z test. */
  function ztest(a, b, n) { const p = (a + b) / (2 * n), se = Math.sqrt(2 * p * (1 - p) / n); return se ? 2 * (1 - normCdf(Math.abs(a - b) / n / se)) : 1; }
  window.__stats = { normCdf, ztest };

  function bars(c, w, ht, counts, colour, x0, x1, fill) {
    const top = Math.max(1, ...counts), bw = (x1 - x0) / counts.length;
    c.fillStyle = fill;
    counts.forEach((n, i) => { const bh = n / top * (ht - 26); if (n) c.fillRect(x0 + i * bw + 1, ht - 18 - bh, Math.max(1, bw - 2), bh); });
    return top;
  }
  function axis(c, w, ht, colour, lo, hi, x0, x1, unit) {
    c.strokeStyle = colour('--dim'); c.lineWidth = 1; c.beginPath(); c.moveTo(x0, ht - 17.5); c.lineTo(x1, ht - 17.5); c.stroke();
    c.fillStyle = colour('--mute'); c.font = '12px ' + colour('--font-ui'); c.textBaseline = 'top'; c.textAlign = 'center';
    for (let i = 0; i <= 4; i++) c.fillText(String(Math.round(lo + (hi - lo) * i / 4)) + (unit || ''), Math.min(x1 - 12, Math.max(x0 + 10, x0 + (x1 - x0) * i / 4)), ht - 13);
  }

  function sampling(a, ci) {
    const root = V.card(a.title || (ci ? 'How often does the interval miss?' : 'Averages behave better than the things they average'),
      a.about || (ci ? 'Each line is one study: a sample, its average and its 95% interval. The vertical line is the truth, which a real study never sees.' : 'Take samples from a population of any shape and keep only their averages. Raise the sample size and watch the second chart.'));
    const top = h('div', { class: 'vz-row' }), row = h('div', { class: 'vz-row' });
    root.append(top, row);
    let r = V.random(8), means = [], sample = [], lines = [];
    const pop = V.segments(top, 'Population', Object.entries(POP).map(([k, v]) => [k, v[0]]), a.pop || 'skew', restart);
    const size = V.slider(row, 'Sample size', { min: 2, max: 200, value: a.n || 10 }, restart);
    V.button(row, ci ? 'Run 1 study' : 'Take 1 sample', () => take(1), true);
    V.button(row, ci ? 'Run 50' : 'Take 1,000', () => take(ci ? 50 : 1000));
    V.button(row, 'Clear', restart);
    const spec = () => POP[pop.value], seen = h('div', {});
    root.append(seen);
    let popCounts = null;
    if (!ci) seen.append(h('p', { class: 'vz-note', text: 'The population, with the latest sample as dots' }));
    const above = !ci && V.canvas(seen, 'Histogram of the population with the latest sample marked', () => 120, (c, w, ht, colour) => {
      const [, , , , lo, hi] = spec(), x0 = 6, x1 = w - 6;
      bars(c, w, ht, popCounts, colour, x0, x1, colour('--ch-mid'));
      axis(c, w, ht, colour, lo, hi, x0, x1);
      sample.slice(0, 200).forEach((v, i) => { const x = x0 + (Math.min(hi, Math.max(lo, v)) - lo) / (hi - lo) * (x1 - x0); c.beginPath(); c.arc(x, ht - 26 - (i % 7) * 7, 3.4, 0, 7); c.fillStyle = colour('--ch-1'); c.fill(); c.strokeStyle = colour('--panel'); c.lineWidth = 1; c.stroke(); });
      if (sample.length) { const m = means[means.length - 1], x = x0 + (m - lo) / (hi - lo) * (x1 - x0); c.strokeStyle = colour('--ch-2'); c.lineWidth = 2; c.beginPath(); c.moveTo(x, 6); c.lineTo(x, ht - 18); c.stroke(); }
    });
    if (!ci) seen.append(h('p', { class: 'vz-note', text: 'The averages of all samples so far, on the same scale, with the bell curve theory predicts' }));
    const below = V.canvas(seen, ci ? 'Fifty intervals, one per study' : 'Histogram of sample averages', () => ci ? 330 : 150, (c, w, ht, colour) => {
      const [, , mu, sd, lo, hi] = spec(), x0 = 6, x1 = w - 6, X = v => x0 + (v - lo) / (hi - lo) * (x1 - x0), se = sd / Math.sqrt(size.value);
      if (ci) {
        const last = lines.slice(-50), step = (ht - 26) / 50;
        c.strokeStyle = colour('--fg'); c.lineWidth = 1.5; c.beginPath(); c.moveTo(X(mu), 0); c.lineTo(X(mu), ht - 18); c.stroke();
        last.forEach((l, i) => { const y = 5 + i * step; c.strokeStyle = colour(l.hit ? '--ch-1' : '--ch-2'); c.lineWidth = l.hit ? 1.6 : 3; c.beginPath(); c.moveTo(X(Math.max(lo, l.lo)), y); c.lineTo(X(Math.min(hi, l.hi)), y); c.stroke(); c.beginPath(); c.arc(X(l.m), y, 2.4, 0, 7); c.fillStyle = c.strokeStyle; c.fill(); });
        axis(c, w, ht, colour, lo, hi, x0, x1);
        return;
      }
      const n = 100, counts = Array(n).fill(0);
      means.forEach(m => { const k = Math.floor((m - lo) / (hi - lo) * n); if (k >= 0 && k < n) counts[k]++; });
      const most = bars(c, w, ht, counts, colour, x0, x1, colour('--ch-1'));
      if (means.length > 30) {
        c.beginPath();
        for (let i = 0; i <= 240; i++) { const v = lo + (hi - lo) * i / 240, d = means.length * (hi - lo) / n / (se * Math.sqrt(2 * Math.PI)) * Math.exp(-(((v - mu) / se) ** 2) / 2), y = ht - 18 - Math.min(1.08, d / most) * (ht - 26); i ? c.lineTo(X(v), y) : c.moveTo(X(v), y); }
        c.strokeStyle = colour('--ch-2'); c.lineWidth = 2; c.stroke();
      }
      axis(c, w, ht, colour, lo, hi, x0, x1);
    });
    const tiles = V.tiles(root, ci ? [['n', 'Studies'], ['miss', 'Intervals that miss the truth'], ['width', 'Typical half-width']] : [['n', 'Samples taken'], ['mean', 'Average of the averages'], ['spread', 'Their spread (standard deviation)'], ['se', 'Predicted: σ ÷ √n']]);
    const note = h('p', { class: 'vz-note', role: 'status' });
    root.append(note);
    function take(k) {
      const [, draw, mu] = spec();
      for (let i = 0; i < k; i++) {
        sample = Array.from({ length: size.value }, () => draw(r));
        const m = sample.reduce((s, v) => s + v, 0) / sample.length;
        means.push(m);
        if (ci) { const sd = Math.sqrt(sample.reduce((s, v) => s + (v - m) ** 2, 0) / (sample.length - 1)), half = 1.96 * sd / Math.sqrt(sample.length); lines.push({ m, lo: m - half, hi: m + half, half, hit: m - half <= mu && mu <= m + half }); }
      }
      show();
    }
    function show() {
      const [name, , mu, sd] = spec();
      if (above) above.draw();
      below.draw();
      if (ci) {
        const miss = lines.filter(l => !l.hit).length;
        tiles.set({ n: lines.length.toLocaleString('en'), miss: lines.length ? miss + ' (' + (miss / lines.length * 100).toFixed(1) + '%)' : '–', width: lines.length ? '± ' + (lines.reduce((s, l) => s + l.half, 0) / lines.length).toFixed(1) : '–' });
        note.textContent = !lines.length ? 'Run a study, then fifty.' : lines.length >= 50 && miss / lines.length > 0.09 ? 'More than one in twenty miss. The usual formula assumes the averages follow a bell curve, and samples of ' + size.value + ' from “' + name.toLowerCase() + '” are too small for that.' : 'A 95% interval is built to miss about one time in twenty. Nothing in a single study tells you whether yours is the one.';
        return;
      }
      const m = means.reduce((s, v) => s + v, 0) / (means.length || 1), s = Math.sqrt(means.reduce((t, v) => t + (v - m) ** 2, 0) / Math.max(1, means.length - 1));
      tiles.set({ n: means.length.toLocaleString('en'), mean: means.length ? m.toFixed(1) : '–', spread: means.length > 1 ? s.toFixed(2) : '–', se: (sd / Math.sqrt(size.value)).toFixed(2) });
      note.textContent = means.length < 31 ? 'The true average is ' + mu + '. Take 1,000 samples to see where averages of ' + size.value + ' fall.' : 'Four times the sample size halves the spread. Try ' + size.value + ' and then ' + Math.min(200, size.value * 4) + '.';
    }
    function restart() {
      r = V.random(8); means = []; sample = []; lines = [];
      const q = V.random(77), [, draw, , , lo, hi] = spec(), n = 60;
      popCounts = Array(n).fill(0);
      for (let i = 0; i < 20000; i++) { const k = Math.floor((draw(q) - lo) / (hi - lo) * (n - 0.001)); if (k >= 0 && k < n) popCounts[k]++; }
      show();
    }
    restart();
    return root;
  }

  function ab(a) {
    const root = V.card(a.title || 'Is version B really better?', a.about || 'Run the same comparison many times. Set the real difference to zero first: every “significant” result is then a false alarm.');
    const row = h('div', { class: 'vz-row' }), bar = h('div', { class: 'vz-row' });
    root.append(row, bar);
    let ps = [], r = V.random(3);
    const base = V.slider(row, 'A succeeds', { min: 0.05, max: 0.95, step: 0.05, value: a.base || 0.7, format: v => Math.round(v * 100) + '%' }, reset);
    const lift = V.slider(row, 'B is better by', { min: 0, max: 0.2, step: 0.01, value: a.lift === undefined ? 0 : a.lift, format: v => Math.round(v * 100) + ' points' }, reset);
    const size = V.slider(row, 'Trials each', { min: 20, max: 1000, step: 20, value: a.n || 100 }, reset);
    const peek = V.check(row, 'Look after every tenth of the data and stop at p < 0.05', false, reset);
    V.button(bar, 'Run 1 comparison', () => run(1), true);
    V.button(bar, 'Run 1,000', () => run(1000));
    const chart = V.canvas(root, 'How often each p-value came up', () => 170, (c, w, ht, colour) => {
      const x0 = 6, x1 = w - 6, counts = Array(20).fill(0);
      ps.forEach(p => counts[Math.min(19, Math.floor(p * 20))]++);
      bars(c, w, ht, counts.map((n, i) => i ? n : 0).concat(), colour, x0, x1, colour('--ch-mid'));
      const top = Math.max(1, ...counts.slice(1)), first = Math.min(1.12, counts[0] / Math.max(top, counts[0] / 1.12)), bw = (x1 - x0) / 20;
      c.fillStyle = colour('--ch-2'); if (counts[0]) c.fillRect(x0 + 1, ht - 18 - first * (ht - 30), bw - 2, first * (ht - 30));
      c.strokeStyle = colour('--dim'); c.lineWidth = 1; c.beginPath(); c.moveTo(x0, ht - 17.5); c.lineTo(x1, ht - 17.5); c.stroke();
      c.fillStyle = colour('--mute'); c.font = '12px ' + colour('--font-ui'); c.textBaseline = 'top';
      [[0.05, 'p = 0.05'], [0.5, '0.5'], [1, '1']].forEach(([p, t]) => { c.textAlign = p === 1 ? 'right' : 'center'; c.fillText(t, x0 + p * (x1 - x0) + (p === 0.05 ? 14 : 0), ht - 13); });
    });
    V.legend(root, [['var(--ch-2)', 'called significant'], ['var(--ch-mid)', 'not significant']]);
    const tiles = V.tiles(root, [['n', 'Comparisons run'], ['last', 'Latest result'], ['p', 'Its p-value'], ['share', 'Called significant']]);
    const note = h('p', { class: 'vz-note', role: 'status' });
    root.append(note);
    let last = null;
    function run(k) {
      const n = size.value, pa = base.value, pb = Math.min(1, pa + lift.value);
      for (let i = 0; i < k; i++) {
        let x = 0, y = 0, p = 1, used = n;
        for (let t = 1; t <= n; t++) {
          x += r() < pa; y += r() < pb;
          if (peek.checked && t % Math.max(1, Math.round(n / 10)) === 0 && t < n) { p = ztest(x, y, t); if (p < 0.05) { used = t; break; } }
        }
        if (used === n) p = ztest(x, y, n);
        ps.push(p); last = { x: x / used, y: y / used, p, used };
      }
      show();
    }
    function show() {
      chart.draw();
      const share = ps.filter(p => p < 0.05).length / (ps.length || 1);
      tiles.set({ n: ps.length.toLocaleString('en'), last: last ? Math.round(last.x * 100) + '% vs ' + Math.round(last.y * 100) + '%' : '–', p: last ? last.p.toFixed(3) : '–', share: ps.length ? (share * 100).toFixed(1) + '%' : '–' });
      note.textContent = !ps.length ? 'Nothing has run yet.'
        : lift.value === 0 ? (peek.checked ? 'There is no real difference. Checking ten times and stopping at the first good-looking moment gives far more false alarms than the 5% you were promised.' : 'There is no real difference, so about 5% false alarms is exactly what p < 0.05 allows.')
        : ps.length < 200 ? 'The difference is real. Run 1,000 to see how often a test this size notices it.'
        : share < 0.5 ? 'The difference is real and most tests of this size miss it. Use more trials.' : share < 0.8 ? 'The test finds the real difference more often than not. Eight times out of ten is a common goal.' : 'With this many trials the test finds the real difference reliably.';
    }
    function reset() { ps = []; last = null; r = V.random(3); show(); }
    reset();
    return root;
  }
  W.statsim = args => { const a = args || {}; return a.mode === 'ab' ? ab(a) : sampling(a, a.mode === 'ci'); };
})();
