/* stripes: yearly temperatures of real stations as stripes and as a line, with a trend over any stretch of years.
   args.stations = [{ id, name, first, normal, t: [degrees or null, one per year] }] from labs/projects/climate/years.json */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;
  const MIDDLE = [242, 240, 235], WARM = [103, 0, 13], COLD = [8, 48, 107];
  const colour = x => { x = Math.max(-1, Math.min(1, x)); const t = Math.abs(x) ** 0.8, end = x > 0 ? WARM : COLD; return 'rgb(' + MIDDLE.map((m, i) => Math.round(m + (end[i] - m) * t)).join() + ')'; };
  const mean = a => a.reduce((s, v) => s + v, 0) / a.length;
  function fit(points) {
    const mx = mean(points.map(p => p[0])), my = mean(points.map(p => p[1]));
    let top = 0, below = 0;
    points.forEach(([x, y]) => { top += (x - mx) * (y - my); below += (x - mx) ** 2; });
    return { slope: top / below, at: x => my + top / below * (x - mx) };
  }
  /** Degrees per decade with a 95% range: the deviations are drawn again in blocks of five years, 600 times. */
  function trend(points, seed) {
    const f = fit(points), off = points.map(([x, y]) => y - f.at(x)), r = V.random(seed || 1), slopes = [];
    for (let k = 0; k < 600; k++) {
      const drawn = [];
      while (drawn.length < points.length) { const at = Math.floor(r() * (off.length - 4)); drawn.push(...off.slice(at, at + 5)); }
      slopes.push(fit(points.map(([x], i) => [x, f.at(x) + drawn[i]])).slope);
    }
    slopes.sort((a, b) => a - b);
    return { f, now: f.slope * 10, lo: slopes[15] * 10, hi: slopes[585] * 10 };
  }
  window.__climate = { fit, trend };

  W.stripes = function (a) {
    const root = V.card(a.title || 'One stripe per year', a.about || 'Real thermometer readings. Blue years were colder than the average of 1961 to 1990, red ones warmer. Gaps are years with too many missing days.');
    const S = a.stations, top = h('div', { class: 'vz-row' }), row = h('div', { class: 'vz-row' });
    root.append(top);
    let st = S[0], pointer = null, points = [], result = null;
    V.select(top, 'Station', S.map((s, i) => [i, s.name + ', since ' + s.first]), v => { st = S[+v]; choose(); }, 0);
    const spread = s => { const base = s.t.filter((v, i) => v !== null && s.first + i >= 1961 && s.first + i <= 1990), m = mean(base); return 2.6 * Math.sqrt(base.reduce((x, v) => x + (v - m) ** 2, 0) / (base.length - 1)); };
    const last = () => st.first + st.t.length - 1;
    const art = V.canvas(root, 'Stripes, one per year', w => Math.max(110, Math.min(190, w * 0.24)), (c, w, ht) => {
      const bw = w / st.t.length, sd = spread(st);
      st.t.forEach((v, i) => { if (v === null) return; c.fillStyle = colour((v - st.normal) / sd); c.fillRect(Math.floor(i * bw), 0, Math.ceil(bw) + 0.5, ht); });
      if (pointer !== null) { c.strokeStyle = '#000'; c.lineWidth = 3; c.strokeRect(pointer * bw, 1.5, Math.max(3, bw), ht - 3); c.strokeStyle = '#fff'; c.lineWidth = 1; c.strokeRect(pointer * bw, 1.5, Math.max(3, bw), ht - 3); }
    });
    const read = h('p', { class: 'vz-note', role: 'status', text: ' ' });
    root.append(read);
    const line = V.canvas(root, 'Yearly mean temperature with a straight line through the chosen years', () => 220, (c, w, ht, ink) => {
      const known = st.t.filter(v => v !== null), lo = Math.floor(Math.min(...known)), hi = Math.ceil(Math.max(...known)), x0 = 34, X = y => x0 + (y - st.first + 0.5) / st.t.length * (w - x0 - 4), Y = v => 8 + (hi - v) / (hi - lo) * (ht - 34);
      c.font = '12px ' + ink('--font-ui'); c.textBaseline = 'middle';
      for (let v = lo; v <= hi; v += hi - lo > 5 ? 2 : 1) { c.strokeStyle = ink('--ch-grid'); c.lineWidth = 1; c.beginPath(); c.moveTo(x0, Y(v)); c.lineTo(w, Y(v)); c.stroke(); c.fillStyle = ink('--mute'); c.textAlign = 'right'; c.fillText(v + '°', x0 - 6, Y(v)); }
      c.textAlign = 'center';
      const step = st.t.length > 120 ? 40 : 20;
      for (let y = Math.ceil(st.first / step) * step; y <= last(); y += step) c.fillText(String(y), Math.max(x0 + 14, Math.min(w - 16, X(y))), ht - 10);
      c.fillStyle = ink('--ch-mid'); c.fillRect(X(from.value - 0.5), 4, X(to.value + 0.5) - X(from.value - 0.5), ht - 28);
      const inside = y => y >= from.value && y <= to.value;
      st.t.forEach((v, i) => { if (v === null) return; const y = st.first + i; c.beginPath(); c.arc(X(y), Y(v), inside(y) ? 3 : 2.2, 0, 7); c.fillStyle = ink(inside(y) ? '--ch-1' : '--dim'); c.fill(); });
      if (result) { c.strokeStyle = ink('--ch-2'); c.lineWidth = 3; c.beginPath(); c.moveTo(X(from.value), Y(result.f.at(from.value))); c.lineTo(X(to.value), Y(result.f.at(to.value))); c.stroke(); }
    });
    root.append(row);
    const from = V.slider(row, 'From', { min: 1800, max: 2020, value: 1976 }, () => { if (to.value - from.value < 10) to.set(from.value + 10); if (to.value - from.value < 10) from.set(to.value - 10); show(); });
    const to = V.slider(row, 'To', { min: 1800, max: 2025, value: 2025 }, () => { if (to.value - from.value < 10) from.set(to.value - 10); if (to.value - from.value < 10) to.set(from.value + 10); show(); });
    const more = h('div', { class: 'vz-row' });
    root.append(more);
    V.button(more, 'Last 50 years', () => { from.set(last() - 49); to.set(last()); show(); }, true);
    V.button(more, 'Everything', () => { from.set(st.first); to.set(last()); show(); });
    V.button(more, 'Fool me: the coldest 15 years', () => fool());
    const tiles = V.tiles(root, [['now', 'Per decade'], ['range', '95% certain between'], ['n', 'Years used']]);
    const say = h('p', { class: 'vz-note', role: 'status' });
    root.append(say);
    const within = (a, b) => st.t.map((v, i) => [st.first + i, v]).filter(p => p[1] !== null && p[0] >= a && p[0] <= b);
    const sign = v => (v < 0 ? '−' : '+') + Math.abs(v).toFixed(2) + ' °C';
    function fool() {
      let best = null;
      for (let y = Math.max(st.first, 1950); y + 14 <= last(); y++) { const p = within(y, y + 14); if (p.length < 13) continue; const s = fit(p).slope; if (!best || s < best[0]) best = [s, y]; }
      if (best) { from.set(best[1]); to.set(best[1] + 14); show(); }
    }
    function show() {
      points = within(from.value, to.value);
      result = points.length >= 8 ? trend(points) : null;
      tiles.set(result ? { now: sign(result.now), range: sign(result.lo) + ' and ' + sign(result.hi), n: points.length } : { now: '–', range: '–', n: points.length });
      const span = to.value - from.value + 1;
      say.textContent = !result ? 'Too few complete years for a line.' :
        result.lo > 0 ? 'It got warmer here, and chance does not explain it.' :
          result.hi < 0 ? 'In these ' + span + ' years it got colder, and chance alone does not explain it. Now move the ends by five years.' :
            'The range includes zero. These ' + span + ' years do not say whether it got warmer or colder: the weather varies too much from year to year.';
      line.draw(); art.draw();
    }
    function choose() {
      [from, to].forEach(s => { s.input.min = st.first; s.input.max = last(); });
      to.set(last()); from.set(last() - 49); pointer = null; read.textContent = 'Point at a stripe to read the year.';
      show();
    }
    const at = e => { const b = art.el.getBoundingClientRect(), i = Math.max(0, Math.min(st.t.length - 1, Math.floor((e.clientX - b.left) / b.width * st.t.length))), v = st.t[i]; pointer = i; read.textContent = (st.first + i) + ': ' + (v === null ? 'too many days are missing' : v.toFixed(1) + ' °C, ' + sign(v - st.normal) + ' from normal'); art.draw(); };
    art.el.addEventListener('pointermove', at); art.el.addEventListener('pointerdown', at);
    art.el.addEventListener('pointerleave', () => { pointer = null; art.draw(); });
    choose();
    return root;
  };
})();
