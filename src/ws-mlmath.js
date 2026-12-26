/* Maths for machine learning: seven page labs. Nothing here is a recording.
   mlmathvectors     add, subtract and scale two vectors
   mlmathdot         drag two vectors; the dot product changes sign at 90°
   mlmathmatvec      a 2×2 matrix times a vector, shown as bars
   mlmathshapes      try @ and + ; a wrong shape is refused with both shapes named
   mlmathderivative  a secant on x² that approaches the tangent
   mlmathpartials    two weights on a squared-error bowl, with both partials
   mlmathgradient    one descent step at a time on that bowl */
(function () {
  'use strict';
  const W = window.__widgets = window.__widgets || {};

  function lab() { return window.__v3lab; }
  function fmt(n, d) { return (Math.round(n * 10 ** (d == null ? 2 : d)) / 10 ** (d == null ? 2 : d)).toFixed(d == null ? 2 : d); }
  function hypot2(x, y) { return Math.sqrt(x * x + y * y); }
  function shapeText(shape) { return '(' + shape.join(', ') + (shape.length === 1 ? ',' : '') + ')'; }

  function axes(ctx, w, h, color, xmin, xmax, ymin, ymax) {
    const X = x => 28 + (x - xmin) / (xmax - xmin) * (w - 40);
    const Y = y => h - 24 - (y - ymin) / (ymax - ymin) * (h - 40);
    ctx.strokeStyle = color('--dim'); ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(X(xmin), Y(0)); ctx.lineTo(X(xmax), Y(0)); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(X(0), Y(ymin)); ctx.lineTo(X(0), Y(ymax)); ctx.stroke();
    return { X, Y };
  }

  function arrow(ctx, X, Y, x, y, colour, label) {
    const x0 = X(0), y0 = Y(0), x1 = X(x), y1 = Y(y);
    ctx.strokeStyle = colour; ctx.fillStyle = colour; ctx.lineWidth = 2.2;
    ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke();
    const ang = Math.atan2(y1 - y0, x1 - x0), s = 9;
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x1 - s * Math.cos(ang - 0.4), y1 - s * Math.sin(ang - 0.4));
    ctx.lineTo(x1 - s * Math.cos(ang + 0.4), y1 - s * Math.sin(ang + 0.4));
    ctx.closePath(); ctx.fill();
    if (label) { ctx.font = '12px sans-serif'; ctx.fillText(label, x1 + 6, y1 - 6); }
  }

  function dragPair(canvas, read, write, box) {
    let which = null;
    function at(ev) {
      const r = canvas.getBoundingClientRect();
      const px = (ev.clientX - r.left) / r.width, py = (ev.clientY - r.top) / r.height;
      const x = box.xmin + px * (box.xmax - box.xmin);
      const y = box.ymax - py * (box.ymax - box.ymin);
      return [Math.max(box.xmin, Math.min(box.xmax, x)), Math.max(box.ymin, Math.min(box.ymax, y))];
    }
    function pick(pt) {
      const [a, b] = read();
      return hypot2(pt[0] - a[0], pt[1] - a[1]) <= hypot2(pt[0] - b[0], pt[1] - b[1]) ? 0 : 1;
    }
    canvas.addEventListener('pointerdown', ev => {
      canvas.setPointerCapture(ev.pointerId);
      which = pick(at(ev));
      write(which, at(ev));
    });
    canvas.addEventListener('pointermove', ev => {
      if (which == null) return;
      write(which, at(ev));
    });
    function stop() { which = null; }
    canvas.addEventListener('pointerup', stop);
    canvas.addEventListener('pointercancel', stop);
  }

  W.mlmathvectors = function () {
    const L = lab(), p = L.panel('Add, subtract and scale two arrows',
      'A feature vector is an ordered pair here. Change the components, or drag an arrow head. The third arrow is a combination of the first two.', 'mlmath');
    let ax = 3, ay = 1, bx = 1, by = 2;
    const row = p.controls;
    const sax = L.field(row, 'aₓ', 'input', { type: 'range', min: '-4', max: '4', step: '0.1', value: '3' }, draw);
    const say = L.field(row, 'aᵧ', 'input', { type: 'range', min: '-4', max: '4', step: '0.1', value: '1' }, draw);
    const sbx = L.field(row, 'bₓ', 'input', { type: 'range', min: '-4', max: '4', step: '0.1', value: '1' }, draw);
    const sby = L.field(row, 'bᵧ', 'input', { type: 'range', min: '-4', max: '4', step: '0.1', value: '2' }, draw);
    const op = L.choose(row, 'Combination', [['add', 'a + b'], ['sub', 'a − b'], ['scale', '2a']], draw);
    const view = L.graph(p, 'Two vectors and their combination', (ctx, w, h, color) => {
      const box = { xmin: -5, xmax: 5, ymin: -5, ymax: 5 };
      const { X, Y } = axes(ctx, w, h, color, box.xmin, box.xmax, box.ymin, box.ymax);
      arrow(ctx, X, Y, ax, ay, color('--v3-accent'), 'a');
      arrow(ctx, X, Y, bx, by, color('--v3-alt'), 'b');
      const c = combo();
      arrow(ctx, X, Y, c[0], c[1], color('--fg'), 'c');
    });
    function combo() {
      if (op.value === 'sub') return [ax - bx, ay - by];
      if (op.value === 'scale') return [2 * ax, 2 * ay];
      return [ax + bx, ay + by];
    }
    function sync() {
      sax.value = ax; say.value = ay; sbx.value = bx; sby.value = by;
    }
    function draw() {
      ax = +sax.value; ay = +say.value; bx = +sbx.value; by = +sby.value;
      view.redraw();
      const c = combo();
      p.show('a = (' + fmt(ax) + ', ' + fmt(ay) + ') · length ' + fmt(hypot2(ax, ay)),
        'b = (' + fmt(bx) + ', ' + fmt(by) + ') · length ' + fmt(hypot2(bx, by)),
        'combination c = (' + fmt(c[0]) + ', ' + fmt(c[1]) + ') · length ' + fmt(hypot2(c[0], c[1])),
        'Drag either arrow head. Scaling keeps the direction and changes the length.');
    }
    dragPair(view.canvas, () => [[ax, ay], [bx, by]], (i, pt) => {
      if (i === 0) { ax = pt[0]; ay = pt[1]; } else { bx = pt[0]; by = pt[1]; }
      sync(); draw();
    }, { xmin: -5, xmax: 5, ymin: -5, ymax: 5 });
    draw(); return p.root;
  };

  W.mlmathdot = function () {
    const L = lab(), p = L.panel('Watch the dot product change sign',
      'Drag either arrow. When the angle passes a right angle, the dot product changes sign. Zero means the directions are orthogonal.', 'mlmath');
    let ax = 3, ay = 0.4, bx = 0.6, by = 2.4;
    const sax = L.field(p.controls, 'aₓ', 'input', { type: 'range', min: '-4', max: '4', step: '0.1', value: String(ax) }, draw);
    const say = L.field(p.controls, 'aᵧ', 'input', { type: 'range', min: '-4', max: '4', step: '0.1', value: String(ay) }, draw);
    const sbx = L.field(p.controls, 'bₓ', 'input', { type: 'range', min: '-4', max: '4', step: '0.1', value: String(bx) }, draw);
    const sby = L.field(p.controls, 'bᵧ', 'input', { type: 'range', min: '-4', max: '4', step: '0.1', value: String(by) }, draw);
    const view = L.graph(p, 'Two vectors whose dot product is reported below', (ctx, w, h, color) => {
      const { X, Y } = axes(ctx, w, h, color, -5, 5, -5, 5);
      arrow(ctx, X, Y, ax, ay, color('--v3-accent'), 'a');
      arrow(ctx, X, Y, bx, by, color('--v3-alt'), 'b');
    });
    function draw() {
      ax = +sax.value; ay = +say.value; bx = +sbx.value; by = +sby.value;
      view.redraw();
      const d = ax * bx + ay * by;
      const la = hypot2(ax, ay), lb = hypot2(bx, by);
      const cosine = la && lb ? d / (la * lb) : 0;
      const angle = Math.acos(Math.max(-1, Math.min(1, cosine))) * 180 / Math.PI;
      const sign = d > 0.05 ? 'positive: the arrows point into the same half-plane' : d < -0.05 ? 'negative: the arrows point into opposite half-planes' : 'near zero: the directions are orthogonal';
      p.show('a · b = ' + fmt(d) + ' = ' + fmt(ax) + '×' + fmt(bx) + ' + ' + fmt(ay) + '×' + fmt(by),
        'angle ≈ ' + fmt(angle, 0) + '° · cosine ' + fmt(cosine),
        sign);
    }
    dragPair(view.canvas, () => [[ax, ay], [bx, by]], (i, pt) => {
      if (i === 0) { ax = pt[0]; ay = pt[1]; sax.value = ax; say.value = ay; }
      else { bx = pt[0]; by = pt[1]; sbx.value = bx; sby.value = by; }
      draw();
    }, { xmin: -5, xmax: 5, ymin: -5, ymax: 5 });
    draw(); return p.root;
  };

  W.mlmathmatvec = function () {
    const L = lab(), p = L.panel('A matrix writes two weighted sums',
      'Each output bar is one row of the matrix dotted with the input vector. Change a weight and watch which output moves.', 'mlmath');
    const grid = window.__core.h('div', { class: 'mlmath-grid' });
    p.controls.append(grid);
    const cells = [[2, -1], [0.5, 1.5]].map((row, i) => row.map((v, j) =>
      L.field(grid, 'W' + i + j, 'input', { type: 'number', step: '0.1', value: String(v) }, draw)));
    const sx = L.field(p.controls, 'x₀', 'input', { type: 'range', min: '-3', max: '3', step: '0.1', value: '1.5' }, draw);
    const sy = L.field(p.controls, 'x₁', 'input', { type: 'range', min: '-3', max: '3', step: '0.1', value: '-0.5' }, draw);
    function draw() {
      const W = cells.map(row => row.map(el => +el.value));
      const x = [+sx.value, +sy.value];
      const y = W.map(row => row[0] * x[0] + row[1] * x[1]);
      const peak = Math.max(1, ...y.map(v => Math.abs(v)));
      p.show(L.table(['Row', 'Dot product', 'Value'], W.map((row, i) =>
        [i, row[0] + '×' + fmt(x[0]) + ' + ' + row[1] + '×' + fmt(x[1]), fmt(y[i])])),
        L.bars(y.map((v, i) => ['output ' + i, Math.abs(v), fmt(v)]), peak),
        'Shape: (2, 2) @ (2,) → (2,). Each row is one neuron’s weights.');
    }
    draw(); return p.root;
  };

  W.mlmathshapes = function () {
    const L = lab(), p = L.panel('Ask whether two shapes fit',
      'The lab shows both arrays. Try @ and +. A refused operation names both shapes. Compatible broadcasting is reported as such.', 'mlmath');
    const presets = {
      'multiply (3, 2) by (2,)': { left: [[1, 2], [3, 4], [5, 6]], right: [10, 1], lshape: [3, 2], rshape: [2] },
      'add a length-2 vector to rows': { left: [[1, 2], [3, 4], [5, 6]], right: [10, 1], lshape: [3, 2], rshape: [2] },
      'wrong inner size for @': { left: [[1, 2], [3, 4], [5, 6]], right: [1, 2, 3], lshape: [3, 2], rshape: [3] },
      'add two length-3 rows badly': { left: [[1, 2], [3, 4], [5, 6]], right: [1, 2, 3], lshape: [3, 2], rshape: [3] },
      'column versus flat vector': { left: [[1, 2], [3, 4], [5, 6]], right: [[10], [1]], lshape: [3, 2], rshape: [2, 1] }
    };
    const pick = L.choose(p.controls, 'Arrays', Object.keys(presets), draw);
    const op = L.choose(p.controls, 'Operation', [['@', '@ multiply'], ['+', '+ add']], draw);
    function matmul(A, b, ls, rs) {
      if (ls.length === 2 && rs.length === 1) {
        if (ls[1] !== rs[0]) return { ok: false, why: 'Cannot multiply shapes ' + shapeText(ls) + ' and ' + shapeText(rs) + '.' };
        return { ok: true, shape: [ls[0]], value: A.map(row => row[0] * b[0] + row[1] * b[1]) };
      }
      if (ls.length === 2 && rs.length === 2) {
        if (ls[1] !== rs[0]) return { ok: false, why: 'Cannot multiply shapes ' + shapeText(ls) + ' and ' + shapeText(rs) + '.' };
        return { ok: true, shape: [ls[0], rs[1]], value: A.map(row => [row[0] * b[0][0] + row[1] * b[1][0]]) };
      }
      return { ok: false, why: 'Cannot multiply shapes ' + shapeText(ls) + ' and ' + shapeText(rs) + '.' };
    }
    function add(A, b, ls, rs) {
      if (ls.length === 2 && rs.length === 1 && ls[1] === rs[0]) {
        return { ok: true, shape: ls, value: A.map(row => row.map((v, j) => v + b[j])), note: 'NumPy broadcasts the length-' + rs[0] + ' vector across each row.' };
      }
      if (ls.length === 2 && rs.length === 2 && ls[0] === rs[0] && ls[1] === rs[1]) {
        return { ok: true, shape: ls, value: A };
      }
      return { ok: false, why: 'Cannot add shapes ' + shapeText(ls) + ' and ' + shapeText(rs) + '.' };
    }
    function draw() {
      const spec = presets[pick.value];
      const result = op.value === '@' ? matmul(spec.left, spec.right, spec.lshape, spec.rshape) : add(spec.left, spec.right, spec.lshape, spec.rshape);
      const leftRows = spec.left.map((row, i) => [i, ...row]);
      const rightRows = spec.rshape.length === 1 ? spec.right.map((v, i) => [i, v]) : spec.right.map((row, i) => [i, ...row]);
      const status = window.__core.h('p', { class: result.ok ? 'mlmath-ok' : 'mlmath-refuse',
        text: result.ok ? ('Fits: result shape ' + shapeText(result.shape) + (result.note ? '. ' + result.note : '.')) : result.why });
      const bits = [
        'Left shape ' + shapeText(spec.lshape),
        L.table(spec.lshape.length === 2 ? ['row', 'col 0', 'col 1'] : ['i', 'value'], leftRows),
        'Right shape ' + shapeText(spec.rshape),
        L.table(spec.rshape.length === 2 ? ['row', 'col 0'] : ['i', 'value'], rightRows),
        status
      ];
      if (result.ok) bits.push(L.code(JSON.stringify(result.value)));
      p.show(...bits);
    }
    draw(); return p.root;
  };

  W.mlmathderivative = function () {
    const L = lab(), p = L.panel('A secant that becomes a tangent',
      'f(x) = x². Move x, then shrink h. The slope of the chord approaches the derivative 2x.', 'mlmath');
    const sx = L.field(p.controls, 'x', 'input', { type: 'range', min: '-3', max: '3', step: '0.1', value: '1.5' }, draw);
    const sh = L.field(p.controls, 'h', 'input', { type: 'range', min: '0.05', max: '2', step: '0.05', value: '1' }, draw);
    const view = L.graph(p, 'Parabola with a secant and the tangent at x', (ctx, w, h, color) => {
      const xmin = -3.4, xmax = 3.4, ymin = -1, ymax = 10;
      const { X, Y } = axes(ctx, w, h, color, xmin, xmax, ymin, ymax);
      ctx.strokeStyle = color('--v3-accent'); ctx.lineWidth = 2; ctx.beginPath();
      for (let i = 0; i <= 80; i++) {
        const x = xmin + (xmax - xmin) * i / 80, y = x * x;
        if (!i) ctx.moveTo(X(x), Y(y)); else ctx.lineTo(X(x), Y(y));
      }
      ctx.stroke();
      const x = +sx.value, hh = +sh.value, y = x * x, y2 = (x + hh) * (x + hh);
      ctx.strokeStyle = color('--v3-alt'); ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(X(x - 1.2), Y(y + ((y2 - y) / hh) * -1.2)); ctx.lineTo(X(x + hh + 0.6), Y(y2 + ((y2 - y) / hh) * 0.6)); ctx.stroke();
      const slope = 2 * x;
      ctx.strokeStyle = color('--fg'); ctx.setLineDash([4, 4]);
      ctx.beginPath(); ctx.moveTo(X(x - 1.4), Y(y - slope * 1.4)); ctx.lineTo(X(x + 1.4), Y(y + slope * 1.4)); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = color('--fg'); ctx.beginPath(); ctx.arc(X(x), Y(y), 4, 0, Math.PI * 2); ctx.fill();
    });
    function draw() {
      const x = +sx.value, hh = +sh.value, sec = ((x + hh) * (x + hh) - x * x) / hh;
      view.redraw();
      p.show('x = ' + fmt(x) + ' · f(x) = ' + fmt(x * x),
        'secant slope (f(x+h) − f(x)) / h = ' + fmt(sec, 3),
        'tangent slope 2x = ' + fmt(2 * x, 3) + ' · gap ' + fmt(Math.abs(sec - 2 * x), 3),
        'Solid chord: secant. Dashed line: tangent. Shrink h to close the gap.');
    }
    draw(); return p.root;
  };

  function lossAt(w0, w1) {
    const x0 = 2, x1 = 1, y = 5, e = w0 * x0 + w1 * x1 - y;
    return { e, loss: e * e, g0: 2 * e * x0, g1: 2 * e * x1 };
  }

  W.mlmathpartials = function () {
    const L = lab(), p = L.panel('Hold one weight still and nudge the other',
      'One point: x = (2, 1), target 5. Loss is the squared residual. Each partial answers a one-weight question.', 'mlmath');
    const s0 = L.field(p.controls, 'w₀', 'input', { type: 'range', min: '-1', max: '3', step: '0.05', value: '0' }, draw);
    const s1 = L.field(p.controls, 'w₁', 'input', { type: 'range', min: '-1', max: '3', step: '0.05', value: '0' }, draw);
    const view = L.graph(p, 'Heat of the loss over the two weights, with the current point marked', (ctx, w, h, color) => {
      const n = 28;
      for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
        const w0 = -1 + 4 * i / (n - 1), w1 = -1 + 4 * (n - 1 - j) / (n - 1);
        const t = Math.min(1, lossAt(w0, w1).loss / 36);
        ctx.fillStyle = 'rgba(16, 91, 84,' + (0.12 + 0.75 * t) + ')';
        ctx.fillRect(8 + i * (w - 16) / n, 8 + j * (h - 16) / n, (w - 16) / n + 0.5, (h - 16) / n + 0.5);
      }
      const px = 8 + ((+s0.value + 1) / 4) * (w - 16);
      const py = 8 + ((3 - +s1.value) / 4) * (h - 16);
      ctx.fillStyle = color('--fg'); ctx.beginPath(); ctx.arc(px, py, 5, 0, Math.PI * 2); ctx.fill();
    });
    function draw() {
      const w0 = +s0.value, w1 = +s1.value, r = lossAt(w0, w1);
      view.redraw();
      const push0 = r.g0 > 0 ? 'increasing w₀ would raise the loss' : r.g0 < 0 ? 'increasing w₀ would lower the loss' : 'the loss is flat in w₀ here';
      const push1 = r.g1 > 0 ? 'increasing w₁ would raise the loss' : r.g1 < 0 ? 'increasing w₁ would lower the loss' : 'the loss is flat in w₁ here';
      p.show('prediction ' + fmt(2 * w0 + w1) + ' · residual ' + fmt(r.e) + ' · loss ' + fmt(r.loss),
        '∂L/∂w₀ = ' + fmt(r.g0) + ' · ' + push0,
        '∂L/∂w₁ = ' + fmt(r.g1) + ' · ' + push1,
        'Darker cells are a larger loss. The pale band is where the prediction matches 5.');
    }
    draw(); return p.root;
  };

  W.mlmathgradient = function () {
    const L = lab(), p = L.panel('Take one step against the gradient',
      'The same bowl as the partials lab. Each click subtracts η times the gradient. A large η overshoots the pale band.', 'mlmath');
    let w0 = 0, w1 = 0, steps = 0;
    const rate = L.choose(p.controls, 'Learning rate η', ['0.05', '0.10', '0.25', '0.50'], draw);
    rate.value = '0.10';
    L.button(p.controls, 'Step', () => {
      const r = lossAt(w0, w1), eta = +rate.value;
      w0 -= eta * r.g0; w1 -= eta * r.g1; steps++; draw();
    });
    L.button(p.controls, 'Reset', () => { w0 = 0; w1 = 0; steps = 0; draw(); });
    const view = L.graph(p, 'Loss bowl with the current weights marked', (ctx, w, h, color) => {
      const n = 28;
      for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
        const a = -1 + 4 * i / (n - 1), b = -1 + 4 * (n - 1 - j) / (n - 1);
        const t = Math.min(1, lossAt(a, b).loss / 36);
        ctx.fillStyle = 'rgba(16, 91, 84,' + (0.12 + 0.75 * t) + ')';
        ctx.fillRect(8 + i * (w - 16) / n, 8 + j * (h - 16) / n, (w - 16) / n + 0.5, (h - 16) / n + 0.5);
      }
      const px = 8 + ((w0 + 1) / 4) * (w - 16);
      const py = 8 + ((3 - w1) / 4) * (h - 16);
      ctx.fillStyle = color('--fg'); ctx.beginPath(); ctx.arc(px, py, 6, 0, Math.PI * 2); ctx.fill();
    });
    function draw() {
      const r = lossAt(w0, w1);
      view.redraw();
      p.show('step ' + steps + ' · (w₀, w₁) = (' + fmt(w0) + ', ' + fmt(w1) + ')',
        'loss ' + fmt(r.loss) + ' · gradient (' + fmt(r.g0) + ', ' + fmt(r.g1) + ')',
        'The ball moves opposite the gradient. Reset, choose η = 0.50, and watch a step jump past the minimum.');
    }
    draw(); return p.root;
  };
})();
