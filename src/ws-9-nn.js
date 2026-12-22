/* Neural networks that learn or run in the page.
   nnplay   a small network trained live on two inputs: every neuron drawn as a picture of what it responds to
   digits   a convolutional digit reader (tools/models/train_digits.py): draw, and see every layer's answer
   Both compute everything here; nothing is a recording. */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;

  /* ---------- a tiny neural network ---------- */
  const ACT = {
    tanh: [Math.tanh, y => 1 - y * y],
    relu: [x => x > 0 ? x : 0, y => y > 0 ? 1 : 0],
    sigmoid: [x => 1 / (1 + Math.exp(-x)), y => y * (1 - y)],
    none: [x => x, () => 1]
  };
  class Net {
    constructor(sizes, act, seed) {
      const r = V.random(seed);
      this.sizes = sizes; this.act = act;
      this.w = sizes.slice(1).map((n, l) => Array.from({ length: n }, () => Array.from({ length: sizes[l] + 1 }, (_, j) => j === sizes[l] ? (act === 'relu' ? 0.1 : 0) : r.normal() * Math.sqrt(2 / (sizes[l] + n)))));
    }
    /** Every layer's outputs for one input; the last layer is a probability. */
    forward(x) {
      const outs = [x], f = ACT[this.act][0];
      this.w.forEach((layer, l) => {
        const a = outs[l], last = l === this.w.length - 1;
        outs.push(layer.map(ws => { let z = ws[a.length]; for (let j = 0; j < a.length; j++) z += ws[j] * a[j]; return last ? 1 / (1 + Math.exp(-z)) : f(z); }));
      });
      return outs;
    }
    /** One step of gradient descent on a batch. Returns the mean loss before the step. */
    step(batch, rate, decay) {
      const grads = this.w.map(layer => layer.map(ws => new Float64Array(ws.length))), df = ACT[this.act][1];
      let loss = 0;
      for (const { x, y } of batch) {
        const outs = this.forward(x), p = outs[outs.length - 1][0];
        loss -= y ? Math.log(p + 1e-9) : Math.log(1 - p + 1e-9);
        let delta = [p - y];                               // cross-entropy through a sigmoid
        for (let l = this.w.length - 1; l >= 0; l--) {
          const a = outs[l], back = new Float64Array(a.length);
          this.w[l].forEach((ws, i) => {
            const g = grads[l][i], d = delta[i];
            for (let j = 0; j < a.length; j++) { g[j] += d * a[j]; back[j] += d * ws[j]; }
            g[a.length] += d;
          });
          delta = Array.from(back, (v, j) => v * df(a[j]));
        }
      }
      this.w.forEach((layer, l) => layer.forEach((ws, i) => { for (let j = 0; j < ws.length; j++) ws[j] -= rate * (grads[l][i][j] / batch.length + (j < ws.length - 1 ? decay * ws[j] : 0)); }));
      return loss / batch.length;
    }
    score(data) {
      let loss = 0, right = 0;
      for (const { x, y } of data) { const o = this.forward(x), p = o[o.length - 1][0]; loss -= y ? Math.log(p + 1e-9) : Math.log(1 - p + 1e-9); right += (p > 0.5) === (y === 1); }
      return { loss: loss / data.length, right: right / data.length };
    }
  }
  function points(kind, noise, seed, n) {
    const r = V.random(seed), out = [];
    for (let i = 0; i < n; i++) {
      let x, y, label = i % 2;
      if (kind === 'ring') { const d = label ? 0.35 * Math.sqrt(r()) : 0.62 + 0.3 * r(), a = 2 * Math.PI * r(); x = d * Math.cos(a); y = d * Math.sin(a); }
      else if (kind === 'xor') { x = r() * 1.8 - 0.9; y = r() * 1.8 - 0.9; const pad = 0.07; x += x > 0 ? pad : -pad; y += y > 0 ? pad : -pad; label = x * y > 0 ? 1 : 0; }
      else if (kind === 'spiral') { const t = i / n, a = 1.75 * t * 2 * Math.PI + (label ? Math.PI : 0); x = 0.92 * t * Math.sin(a); y = 0.92 * t * Math.cos(a); }
      else { x = (label ? 0.42 : -0.42) + r.normal() * 0.2; y = (label ? 0.42 : -0.42) + r.normal() * 0.2; }
      out.push({ x: [x + r.normal() * noise, y + r.normal() * noise], y: label });
    }
    for (let i = n - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [out[i], out[j]] = [out[j], out[i]]; }
    return out;
  }
  window.__nn = { Net, points };

  W.nnplay = function (args) {
    const a = Object.assign({ data: 'ring', layers: 1, neurons: 3, act: 'tanh', rate: 0.3 }, args || {});
    const root = V.card(a.title || 'Train a network and watch it think', a.about || 'Two inputs, one answer. The large square shows the network’s decision everywhere; each small square shows what one neuron responds to.');
    let net, train, test, history, epoch, seed = 5, focus = null;
    const top = h('div', { class: 'vz-row' }), row = h('div', { class: 'vz-row' }), bar = h('div', { class: 'vz-row' });
    root.append(top, row, bar);
    const kind = V.segments(top, 'Data', [['ring', 'Ring'], ['xor', 'Corners'], ['spiral', 'Spiral'], ['blobs', 'Two groups']], a.data, reset);
    const layers = V.select(row, 'Hidden layers', ['0', '1', '2', '3'], reset, String(a.layers));
    const neurons = V.slider(row, 'Neurons in each', { min: 1, max: 8, value: a.neurons }, reset);
    const act = V.select(row, 'Activation', [['tanh', 'tanh'], ['relu', 'ReLU'], ['sigmoid', 'sigmoid'], ['none', 'none (linear)']], reset, a.act);
    const rate = V.select(row, 'Learning rate', ['0.01', '0.03', '0.1', '0.3', '1', '3'], null, String(a.rate));
    const noise = V.slider(row, 'Noise', { min: 0, max: 0.25, step: 0.05, value: a.noise || 0.05, format: v => v.toFixed(2) }, reset);
    const play = V.button(bar, 'Train', () => { if (anim.on) { anim.stop(); play.textContent = 'Train'; say(); } else { anim.start(); play.textContent = 'Pause'; caption.textContent = 'Training. Watch the hidden neurons settle first and the decision follow.'; } }, true);
    V.button(bar, 'One pass', () => { learn(1); draw(); say(); });
    V.button(bar, 'Start again', () => { seed += 1; reset(); });
    const stage = h('div', { class: 'nn-stage' }), left = h('div', { class: 'nn-main' }), right = h('div', { class: 'nn-side' });
    stage.append(left, right);
    root.append(stage);
    const caption = h('p', { class: 'vz-note', role: 'status' });
    const RES = 44;

    function shade(outs, n, colour) {                     // values for a RES x RES picture -> an offscreen canvas
      const c = document.createElement('canvas'); c.width = c.height = n;
      const x = c.getContext('2d'), im = x.createImageData(n, n), lo = V.hex(colour('--ch-1')), hi = V.hex(colour('--ch-2')), mid = V.hex(colour('--ch-mid'));
      for (let i = 0; i < n * n; i++) { const p = V.diverge(lo, mid, hi, Math.max(-1, Math.min(1, outs[i])) * 0.86); im.data.set([p[0], p[1], p[2], 255], i * 4); }
      x.putImageData(im, 0, 0);
      return c;
    }
    let maps = null;
    function look() {                                      // every neuron's response over the whole square
      maps = net.sizes.slice(1).map(n => Array.from({ length: n }, () => new Float32Array(RES * RES)));
      for (let r = 0; r < RES; r++) for (let c = 0; c < RES; c++) {
        const outs = net.forward([(c + 0.5) / RES * 2 - 1, 1 - (r + 0.5) / RES * 2]);
        for (let l = 1; l < outs.length; l++) outs[l].forEach((v, i) => { maps[l - 1][i][r * RES + c] = l === outs.length - 1 ? v * 2 - 1 : act.value === 'sigmoid' ? v * 2 - 1 : v; });
      }
    }
    const big = V.canvas(left, 'The network’s decision for every pair of inputs, with the training points on top', w => Math.min(w, 380), (c, w, ht, colour) => {
      const size = Math.min(w, ht), x0 = (w - size) / 2, at = v => (v + 1) / 2 * size;
      const values = focus ? maps[focus[0]][focus[1]] : maps[maps.length - 1][0];
      c.imageSmoothingEnabled = true;
      c.drawImage(shade(values, RES, colour), x0, 0, size, size);
      const lo = colour('--ch-1'), hi = colour('--ch-2'), ring = colour('--panel');
      [[train, 4.2], [test, 3]].forEach(([set, rad], k) => set.forEach(({ x, y }) => {
        const px = x0 + at(x[0]), py = size - at(x[1]);
        if (px < x0 || px > x0 + size || py < 0 || py > size) return;
        c.beginPath(); c.arc(px, py, rad, 0, 7); c.fillStyle = y ? hi : lo; c.globalAlpha = k ? 0.75 : 1; c.fill(); c.lineWidth = 1.5; c.strokeStyle = ring; c.stroke(); c.globalAlpha = 1;
      }));
    });
    V.legend(left, [['var(--ch-1)', 'answer 0'], ['var(--ch-2)', 'answer 1'], ['var(--ch-mid)', 'undecided; the smaller dots are held out of training']]);
    let spots = [];
    const graph = V.canvas(right, 'The network: inputs on the left, hidden neurons in the middle, the answer on the right', () => 250, (c, w, ht, colour) => {
      const cols = net.sizes.length, cell = Math.min(38, (ht - 12) / Math.max(...net.sizes) - 6), xs = net.sizes.map((_, l) => 22 + l * (w - 44 - cell) / Math.max(1, cols - 1));
      const ys = net.sizes.map(n => Array.from({ length: n }, (_, i) => ht / 2 + (i - (n - 1) / 2) * (cell + 6)));
      const lo = colour('--ch-1'), hi = colour('--ch-2');
      net.w.forEach((layer, l) => layer.forEach((ws, i) => { for (let j = 0; j < net.sizes[l]; j++) {
        const x1 = xs[l] + (l ? cell : 14), y1 = ys[l][j], x2 = xs[l + 1], y2 = ys[l + 1][i], m = Math.min(1, Math.abs(ws[j]) / 3);
        c.beginPath(); c.moveTo(x1, y1); c.bezierCurveTo((x1 + x2) / 2, y1, (x1 + x2) / 2, y2, x2, y2);
        c.lineWidth = 0.6 + 5 * m; c.globalAlpha = 0.25 + 0.65 * m; c.strokeStyle = ws[j] < 0 ? lo : hi; c.stroke(); c.globalAlpha = 1;
      } }));
      c.font = '600 12px ' + colour('--font-ui'); c.fillStyle = colour('--fg'); c.textBaseline = 'middle';
      ['x', 'y'].forEach((t, i) => c.fillText(t, xs[0], ys[0][i]));
      spots = [];
      for (let l = 1; l < cols; l++) for (let i = 0; i < net.sizes[l]; i++) {
        const y = ys[l][i] - cell / 2;
        c.drawImage(shade(maps[l - 1][i], RES, colour), xs[l], y, cell, cell);
        const on = focus && focus[0] === l - 1 && focus[1] === i;
        c.lineWidth = on ? 3 : 1; c.strokeStyle = on ? colour('--accent') : colour('--line'); c.strokeRect(xs[l], y, cell, cell);
        spots.push([xs[l], y, cell, [l - 1, i]]);
      }
    });
    const pick = e => {
      const r = graph.el.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, hit = spots.find(([sx, sy, c]) => x >= sx - 3 && x <= sx + c + 3 && y >= sy - 3 && y <= sy + c + 3);
      return hit && hit[3];
    };
    graph.el.addEventListener('pointermove', e => { const f = pick(e) || null; if (String(f) !== String(focus)) { focus = f; big.draw(); graph.draw(); } graph.el.style.cursor = f ? 'pointer' : ''; });
    graph.el.addEventListener('pointerleave', () => { focus = null; big.draw(); graph.draw(); });
    right.append(h('p', { class: 'vz-note', text: 'Thick lines are large weights. Point at a neuron to see its picture in the large square.' }));
    const curve = V.canvas(right, 'Loss on the training points and on the held-out points', () => 92, (c, w, ht, colour) => {
      const top = Math.max(0.75, ...history.map(p => Math.min(1.5, Math.max(p[0], p[1])))), px = i => 4 + i * (w - 74) / Math.max(1, history.length - 1), py = v => 6 + (1 - Math.min(v, top) / top) * (ht - 14);
      c.strokeStyle = colour('--ch-grid'); c.lineWidth = 1; [0, 0.5, 1].forEach(t => { c.beginPath(); c.moveTo(4, py(t * top)); c.lineTo(w - 70, py(t * top)); c.stroke(); });
      c.fillStyle = colour('--mute'); c.font = '12px ' + colour('--font-ui'); c.textBaseline = 'top'; c.fillText('loss', w - 62, 0);
      [['--ch-1', 'training', 0], ['--ch-2', 'held out', 1]].forEach(([k, label, j]) => {
        c.beginPath(); history.forEach((p, i) => i ? c.lineTo(px(i), py(p[j])) : c.moveTo(px(i), py(p[j]))); c.strokeStyle = colour(k); c.lineWidth = 2; c.stroke();
        const end = history[history.length - 1], other = end[1 - j], gap = Math.abs(py(end[j]) - py(other)) < 13 ? ((end[j] > other || (end[j] === other && j === 0)) ? -7 : 7) : 0;
        c.fillStyle = colour('--mute'); c.font = '12px ' + colour('--font-ui'); c.textBaseline = 'middle'; c.fillText(label, w - 62, Math.max(8, Math.min(ht - 8, py(end[j]) + gap)));
      });
    });
    const tiles = V.tiles(root, [['epoch', 'Passes over the data'], ['train', 'Loss, training'], ['test', 'Loss, held out'], ['right', 'Held-out points right'], ['size', 'Weights to learn']]);
    root.append(caption);

    function learn(passes) {
      for (let e = 0; e < passes; e++) {
        for (let i = 0; i < train.length; i += 10) net.step(train.slice(i, i + 10), +rate.value, 0);
        epoch++;
      }
      const s = net.score(train), t = net.score(test);
      history.push([s.loss, t.loss, t.right]);
      if (history.length > 240) history = history.filter((_, i) => i % 2 === 0 || i === history.length - 1);
    }
    function numbers() {
      const n = history[history.length - 1];
      tiles.set({ epoch: epoch, train: n[0].toFixed(3), test: n[1].toFixed(3), right: Math.round(n[2] * 100) + '%', size: net.w.reduce((t, l) => t + l.reduce((u, ws) => u + ws.length, 0), 0) });
    }
    function draw() { look(); big.draw(); graph.draw(); curve.draw(); numbers(); }
    function say() {
      const n = history[history.length - 1];
      caption.textContent = !epoch ? 'The weights are random, so the picture is too. Press Train.'
        : n[2] >= 0.97 ? 'Solved after ' + epoch + ' passes: ' + Math.round(n[2] * 100) + '% of points it never trained on are on the right side.'
        : !Number.isFinite(n[0]) ? 'The numbers overflowed. The learning rate is too high.'
        : +layers.value === 0 || act.value === 'none' ? 'Without a hidden layer that bends, the border can only be a straight line, however long it trains.'
        : 'After ' + epoch + ' passes it gets ' + Math.round(n[2] * 100) + '% of the held-out points right.';
    }
    const anim = V.loop(root, () => { learn(kind.value === 'spiral' ? 6 : 2); draw(); if (epoch > 6000) { anim.stop(); play.textContent = 'Train'; say(); } });
    function reset() {
      const all = points(kind.value, noise.value, 11, 240);
      train = all.slice(0, 150); test = all.slice(150);
      net = new Net([2, ...Array(+layers.value).fill(neurons.value), 1], act.value, seed);
      const s = net.score(train), t = net.score(test);
      epoch = 0; history = [[s.loss, t.loss, t.right]]; focus = null;
      neurons.input.disabled = layers.value === '0';
      draw(); say();
    }
    reset();
    return root;
  };

  /* ---------- the digit reader ---------- */
  function conv(input, size, depth, weights, bias, out, kernel, stride) {
    const n = Math.floor((size - kernel) / stride) + 1, result = new Float32Array(out * n * n);
    for (let o = 0; o < out; o++) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      let z = bias[o];
      for (let d = 0; d < depth; d++) for (let i = 0; i < kernel; i++) for (let j = 0; j < kernel; j++)
        z += weights[((o * depth + d) * kernel + i) * kernel + j] * input[(d * size + y * stride + i) * size + x * stride + j];
      result[(o * n + y) * n + x] = z > 0 ? z : 0;
    }
    return { v: result, n };
  }
  function readDigit(model, pixels) {
    const w = model.w, one = conv(pixels, 28, 1, w['c1.weight'], w['c1.bias'], 8, 5, 2), two = conv(one.v, one.n, 8, w['c2.weight'], w['c2.bias'], 16, 5, 2);
    const scores = Array.from({ length: 10 }, (_, d) => { let z = w['out.bias'][d]; for (let j = 0; j < 256; j++) z += w['out.weight'][d * 256 + j] * two.v[j]; return z; });
    const top = Math.max(...scores), e = scores.map(z => Math.exp(z - top)), sum = e.reduce((a, b) => a + b, 0);
    return { one, two, scores, p: e.map(v => v / sum) };
  }
  /** Shrink a drawing to 28 x 28 the way the training pictures were made: the ink fills a 20-pixel box, centred on its centre of mass. */
  function normalise(ink, size) {
    let x0 = size, x1 = -1, y0 = size, y1 = -1;
    for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) if (ink[y * size + x] > 0.1) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    const out = new Float32Array(784);
    if (x1 < 0) return out;
    const scale = Math.max(x1 - x0 + 1, y1 - y0 + 1) / 20;
    let m = 0, mx = 0, my = 0;
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const v = ink[y * size + x]; m += v; mx += v * x; my += v * y; }
    mx /= m; my /= m;
    const taps = 4;
    for (let r = 0; r < 28; r++) for (let c = 0; c < 28; c++) {
      let v = 0;
      for (let i = 0; i < taps; i++) for (let j = 0; j < taps; j++) {
        const x = Math.round(mx + (c - 14 + (j + 0.5) / taps) * scale), y = Math.round(my + (r - 14 + (i + 0.5) / taps) * scale);
        if (x >= 0 && x < size && y >= 0 && y < size) v += ink[y * size + x];
      }
      out[r * 28 + c] = v / (taps * taps);
    }
    return out;
  }
  Object.assign(window.__nn, { readDigit, normalise, digits: () => window.__packBytes('digits').then(V.tensors) });

  W.digits = function (args) {
    const a = args || {}, root = V.card(a.title || 'Draw a digit', a.about || 'Draw with the mouse or a finger. The network below was trained on 60,000 handwritten digits and runs in this page; every picture is what one of its filters sees in yours.');
    const SIZE = 200, stage = h('div', { class: 'dg-stage' }), left = h('div', {}), right = h('div', {});
    const pad = h('canvas', { class: 'dg-pad', width: SIZE, height: SIZE, role: 'img', 'aria-label': 'Drawing area' }), pen = pad.getContext('2d', { willReadFrequently: true });
    const bar = h('div', { class: 'vz-row' }), samples = h('div', { class: 'dg-samples', role: 'group', 'aria-label': 'Load a digit from the test set' });
    left.append(pad, bar, h('p', { class: 'dg-label', text: 'Or load one it never trained on:' }), samples);
    stage.append(left, right);
    root.append(stage);
    const verdict = h('p', { class: 'vz-note', role: 'status', text: 'Loading the network…' });
    root.append(verdict);
    let model = null, drawing = false, dirty = false;
    const clear = () => { pen.fillStyle = '#fff'; pen.fillRect(0, 0, SIZE, SIZE); see(); };
    V.button(bar, 'Clear', clear);
    const place = e => { const r = pad.getBoundingClientRect(); return [(e.clientX - r.left) * SIZE / r.width, (e.clientY - r.top) * SIZE / r.height]; };
    pad.addEventListener('pointerdown', e => { drawing = true; pad.setPointerCapture(e.pointerId); const [x, y] = place(e); pen.beginPath(); pen.moveTo(x, y); pen.lineTo(x + 0.1, y); pen.lineWidth = 15; pen.lineCap = pen.lineJoin = 'round'; pen.strokeStyle = '#000'; pen.stroke(); see(); });
    pad.addEventListener('pointermove', e => { if (!drawing) return; (e.getCoalescedEvents ? e.getCoalescedEvents() : [e]).forEach(p => pen.lineTo(...place(p))); pen.stroke(); if (!dirty) { dirty = true; requestAnimationFrame(() => { dirty = false; see(); }); } });
    ['pointerup', 'pointercancel'].forEach(t => pad.addEventListener(t, () => { drawing = false; see(); }));

    function row(label, count, n, scale) {
      right.append(h('p', { class: 'dg-label', text: label }));
      const box = h('div', { class: 'dg-maps' }), list = Array.from({ length: count }, () => { const c = h('canvas', { width: n, height: n, 'aria-hidden': 'true' }); c.style.width = c.style.height = scale + 'px'; box.append(c); return c; });
      right.append(box);
      return list;
    }
    const small = row('What the network receives: 28 × 28 numbers', 1, 28, 84);
    const one = row('Layer 1: eight filters look for edges and strokes', 8, 12, 46);
    const two = row('Layer 2: sixteen filters combine them into corners, bends and loops', 16, 4, 34);
    right.append(h('p', { class: 'dg-label', text: 'Layer 3: how sure it is of each digit' }));
    const bars = h('ul', { class: 'dg-bars' }), lines = Array.from({ length: 10 }, (_, d) => { const s = h('span', {}), n = h('i', { text: '' }); n.style.fontStyle = 'normal'; const li = h('li', {}, [h('b', { text: String(d) }), s, n]); bars.append(li); return { li, s, n }; });
    right.append(bars);
    function paint(c, values, n, from) {
      const x = c.getContext('2d'), im = x.createImageData(n, n), lo = V.hex(V.css(root, '--ch-mid')), hi = V.hex(V.css(root, '--ch-1'));
      let top = 1e-6; for (let i = 0; i < n * n; i++) top = Math.max(top, values[from + i]);
      for (let i = 0; i < n * n; i++) im.data.set([...V.mix(lo, hi, values[from + i] / top), 255], i * 4);
      x.putImageData(im, 0, 0);
    }
    let pixels = new Float32Array(784);
    function show() {
      if (!model) return;
      const ink = pixels.some(v => v > 0.05), r = readDigit(model, pixels), order = r.p.map((p, d) => [p, d]).sort((x, y) => y[0] - x[0]);
      paint(small[0], pixels, 28, 0);
      one.forEach((c, i) => paint(c, ink ? r.one.v : new Float32Array(1152), 12, i * 144));
      two.forEach((c, i) => paint(c, ink ? r.two.v : new Float32Array(256), 4, i * 16));
      lines.forEach(({ li, s, n }, d) => { const p = ink ? r.p[d] : 0; s.style.setProperty('--p', p * 100 + '%'); n.textContent = ink ? (p * 100).toFixed(1) + '%' : ''; li.className = ink && d === order[0][1] ? 'top' : ''; });
      verdict.textContent = !ink ? 'Draw something, or load a sample.' : order[0][0] > 0.85 ? 'It reads a ' + order[0][1] + '.' : 'It is not sure: ' + order[0][1] + ' or ' + order[1][1] + '.';
    }
    function see() {
      const d = pen.getImageData(0, 0, SIZE, SIZE).data, ink = new Float32Array(SIZE * SIZE);
      for (let i = 0; i < ink.length; i++) ink[i] = 1 - d[i * 4] / 255;
      pixels = normalise(ink, SIZE);
      show();
    }
    clear();
    V.live(root, show);
    window.__nn.digits().then(m => {
      model = m;
      Object.entries(m.head.samples).forEach(([d, hexes]) => V.button(samples, d, () => {
        pixels = Float32Array.from(hexes, ch => parseInt(ch, 16) / 15);
        const im = document.createElement('canvas'); im.width = im.height = 28;
        const x = im.getContext('2d'), data = x.createImageData(28, 28);
        pixels.forEach((v, i) => data.data.set([255 - v * 255, 255 - v * 255, 255 - v * 255, 255], i * 4));
        x.putImageData(data, 0, 0);
        pen.imageSmoothingEnabled = true; pen.drawImage(im, 0, 0, SIZE, SIZE);
        show();
      }));
      right.append(h('p', { class: 'dg-label', text: m.head.parameters.toLocaleString('en') + ' weights. On 10,000 test digits it is right ' + (m.head.accuracy * 100).toFixed(1) + '% of the time.' }));
      see();
    }, e => { verdict.textContent = 'The network could not be loaded: ' + e.message; });
    return root;
  };
})();
