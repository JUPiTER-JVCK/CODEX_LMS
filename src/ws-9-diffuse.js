/* diffuse: a diffusion model small enough to see. Every dot is one "picture" with two pixels (its x and its y).
   Noise is added step by step, and the exact best denoiser for the training dots (a weighted average of them) walks it back.
   args: {title, about, shape} */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;
  function shape(kind, r) {
    const out = [], add = (x, y, c) => out.push([x, y, c]);
    if (kind === 'moons') for (let i = 0; i < 520; i++) { const a = Math.PI * r(), c = i % 2; c ? add(0.5 - 0.62 * Math.cos(a) - 0.18, -0.02 - 0.62 * Math.sin(a) + 0.16, 1) : add(-0.32 + 0.62 * Math.cos(a) - 0.0, -0.16 + 0.62 * Math.sin(a), 0); }
    else if (kind === 'spiral') for (let i = 0; i < 520; i++) { const t = Math.sqrt(r()), a = 2.6 * Math.PI * t, c = i % 2; add((c ? -1 : 1) * 0.85 * t * Math.cos(a), (c ? -1 : 1) * 0.85 * t * Math.sin(a), c); }
    else {                                                                    // letters: left word is class 0, right word class 1
      const c = document.createElement('canvas'); c.width = 240; c.height = 120;
      const x = c.getContext('2d'); x.font = '700 76px sans-serif'; x.textBaseline = 'middle'; x.fillText('AI', 14, 62); x.fillText('OK', 124, 62);
      const d = x.getImageData(0, 0, 240, 120).data;
      while (out.length < 620) { const px = Math.floor(r() * 240), py = Math.floor(r() * 120); if (d[(py * 240 + px) * 4 + 3] > 128) add((px + r()) / 120 - 1, 0.5 - (py + r()) / 120, px > 118 ? 1 : 0); }
    }
    return out;
  }
  /** The best guess of the clean dot for a noisy one: an average of the training dots, weighted by how likely each is to have become this.
      blur is how far apart from a training dot a new dot may be; 0 can only repeat the training data. */
  function denoise(x, y, sigma, data, blur, only) {
    const v = sigma * sigma + blur * blur; let sw = 0, sx = 0, sy = 0, near = Infinity;
    for (const d of data) if (only < 0 || d[2] === only) near = Math.min(near, (x - d[0]) ** 2 + (y - d[1]) ** 2);
    for (const d of data) { if (only >= 0 && d[2] !== only) continue; const w = Math.exp((near - (x - d[0]) ** 2 - (y - d[1]) ** 2) / (2 * v)); sw += w; sx += w * d[0]; sy += w * d[1]; }
    const k = sigma * sigma / v; sx = sx / sw * k + x * (1 - k); sy = sy / sw * k + y * (1 - k);
    return [sx, sy];
  }
  const HIGH = 1.5, LOW = 0.01;
  const levels = n => Array.from({ length: n + 1 }, (_, i) => i === n ? 0 : (HIGH ** (1 / 3) + i / (n - 1 || 1) * (LOW ** (1 / 3) - HIGH ** (1 / 3))) ** 3);
  window.__diffuse = { shape, denoise, levels };

  W.diffuse = function (args) {
    const a = args || {}, root = V.card(a.title || 'From noise to a picture, with two pixels', a.about || 'Each dot is a picture with only two pixels, so the whole world of pictures fits on a plane. The grey dots are the training pictures. Press **Make noise**, then **Generate**.');
    let r = V.random(4), data = [], dots = [], sigma = 0, plan = [], at = 0, home = [];
    const row = h('div', { class: 'vz-row' }), row2 = h('div', { class: 'vz-row' }), bar = h('div', { class: 'vz-row' });
    root.append(row, bar, row2);
    const kind = V.segments(row, 'Training pictures', [['letters', 'Letters'], ['moons', 'Two arcs'], ['spiral', 'Two spirals']], a.shape || 'letters', restart);
    const steps = V.slider(row2, 'Steps', { min: 1, max: 50, value: a.steps || 24 });
    const prompt = V.select(row2, 'Prompt', [['-1', 'none'], ['0', 'the first group'], ['1', 'the second group']]);
    const guide = V.slider(row2, 'Guidance', { min: 0, max: 5, step: 0.5, value: 1, format: v => v.toFixed(1) });
    const blur = V.slider(row2, 'Room for invention', { min: 0, max: 0.12, step: 0.02, value: 0.04, format: v => v.toFixed(2) });
    const arrows = V.check(row2, 'Show where the denoiser points', false, () => view.draw());
    const forward = V.button(bar, 'Make noise', () => { stop(); mode = 'noise'; anim.start(); });
    const back = V.button(bar, 'Generate', () => { stop(); fresh(); plan = levels(steps.value); at = 0; sigma = plan[0]; mode = 'clean'; anim.start(); }, true);
    V.button(bar, 'Reset', restart);
    let mode = '';
    const view = V.canvas(root, 'The plane of all two-pixel pictures', w => Math.min(430, w * 0.62), (c, w, ht, colour) => {
      const half = 1.12 + 1.15 * Math.min(1, sigma / HIGH), k = Math.min(w / 2 / half, ht / 2 / (half * 0.62)), X = x => w / 2 + x * k, Y = y => ht / 2 - y * k;
      c.strokeStyle = colour('--ch-grid'); c.lineWidth = 1; for (let i = -4; i <= 4; i++) { c.beginPath(); c.moveTo(X(i / 2), 0); c.lineTo(X(i / 2), ht); c.moveTo(0, Y(i / 2)); c.lineTo(w, Y(i / 2)); c.stroke(); }
      c.fillStyle = colour('--dim'); c.globalAlpha = 0.42; data.forEach(d => { c.beginPath(); c.arc(X(d[0]), Y(d[1]), 1.8, 0, 7); c.fill(); }); c.globalAlpha = 1;
      if (arrows.checked && sigma > 0.02) {
        c.strokeStyle = colour('--ch-2'); c.lineWidth = 1.2;
        for (let gx = -2; gx <= 2; gx += 0.25) for (let gy = -1.25; gy <= 1.25; gy += 0.25) { const [dx, dy] = aim(gx, gy), l = Math.hypot(dx - gx, dy - gy) || 1, m = Math.min(0.2, l * 0.5); c.beginPath(); c.moveTo(X(gx), Y(gy)); c.lineTo(X(gx + (dx - gx) / l * m), Y(gy + (dy - gy) / l * m)); c.stroke(); c.beginPath(); c.arc(X(gx), Y(gy), 1.4, 0, 7); c.fillStyle = colour('--ch-2'); c.fill(); }
      }
      dots.forEach(d => { c.beginPath(); c.arc(X(d[0]), Y(d[1]), 3, 0, 7); c.fillStyle = colour('--ch-1'); c.fill(); c.strokeStyle = colour('--panel'); c.lineWidth = 1; c.stroke(); });
    });
    V.legend(root, [['var(--dim)', 'training pictures'], ['var(--ch-1)', 'pictures being changed'], ['var(--ch-2)', 'where the denoiser points']]);
    const tiles = V.tiles(root, [['noise', 'Noise level'], ['step', 'Step'], ['copy', 'Exact copies of training pictures'], ['groups', 'First group / second group']]), note = h('p', { class: 'vz-note', role: 'status' });
    root.append(note);
    function aim(x, y) {
      const free = denoise(x, y, sigma, data, blur.value, -1), c = +prompt.value;
      if (c < 0 || !guide.value) return free;
      const told = denoise(x, y, sigma, data, blur.value, c), g = guide.value;
      return [free[0] + g * (told[0] - free[0]), free[1] + g * (told[1] - free[1])];
    }
    let frame = 0;
    const anim = V.loop(root, () => {
      if (mode === 'clean' && ++frame % Math.max(1, Math.round(120 / steps.value))) return;     // about two seconds, however many steps
      if (mode === 'noise') {
        sigma = Math.min(HIGH, sigma * 1.06 + 0.004);
        dots = home.map(d => [d[0] + sigma * d[2], d[1] + sigma * d[3]]);
        if (sigma >= HIGH) { stop(); say('Only noise is left. Nothing in this cloud tells you what the training pictures were.'); }
      } else {
        const next = plan[at + 1];
        dots = dots.map(([x, y]) => { const [dx, dy] = aim(x, y), k = next / sigma; return [dx + (x - dx) * k, dy + (y - dy) * k]; });
        sigma = next; at++;
        if (at >= plan.length - 1) { stop(); done(); }
      }
      view.draw(); numbers();
    });
    function fresh() { dots = Array.from({ length: 300 }, () => [HIGH * r.normal(), HIGH * r.normal()]); }
    function stop() { anim.stop(); }
    function stats() {
      let copies = 0; const g = [0, 0];
      dots.forEach(([x, y]) => { let best = Infinity, c = 0; for (const d of data) { const q = (x - d[0]) ** 2 + (y - d[1]) ** 2; if (q < best) { best = q; c = d[2]; } } if (best < 1e-5) copies++; g[c]++; });
      return { copies, g };
    }
    function numbers() { const s = stats(); tiles.set({ noise: sigma.toFixed(2), step: mode === 'clean' ? at + ' of ' + (plan.length - 1) : '–', copy: Math.round(s.copies / dots.length * 100) + '%', groups: s.g[0] + ' / ' + s.g[1] }); }
    function done() {
      const s = stats(), c = +prompt.value;
      say(steps.value < 5 ? 'Too few steps. Each step is a large jump along a direction that was only right at its start, so the shapes are blurred together.'
        : s.copies > dots.length * 0.9 ? 'Sharp, and every one is an exact copy of a training picture. A perfect denoiser with no room for invention can only remember.'
        : c >= 0 && guide.value >= 3.5 ? 'Strong guidance: the prompt is obeyed, and the results crowd into the part that is most typical of it. Variety is the price.'
        : c >= 0 ? s.g[c] + ' of ' + dots.length + ' results belong to the group you asked for.' + (guide.value < 1 ? ' With little guidance the prompt is only a hint.' : '')
        : 'New pictures that look like the training pictures without being copies of them.');
    }
    function say(t) { note.textContent = t; }
    function restart() {
      stop(); r = V.random(4); data = shape(kind.value, r); sigma = 0; mode = ''; at = 0;
      home = data.filter((_, i) => i % 2 === 0).slice(0, 300).map(d => [d[0], d[1], r.normal(), r.normal()]); dots = home.map(d => [d[0], d[1]]);
      view.draw(); numbers(); say('The blue dots are training pictures that will now be drowned in noise.');
    }
    restart();
    return root;
  };
})();
