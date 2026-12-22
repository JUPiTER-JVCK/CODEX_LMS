/* BitGPT: a real transformer running in the page (weights from tools/models/train_bitgpt.py, trained on this book's prose).
   tinygpt     write with it; see its tokens, its attention, its guess after every layer and the odds of the next token
   gptloss     how its loss fell during training, with what it wrote along the way */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;

  /** The network, one token at a time. Keys and values of earlier tokens are kept, so nothing is computed twice. */
  class GPT {
    constructor(pack) {
      Object.assign(this, pack.head); this.w = pack.w;
      this.ids = new Map(this.vocab.map((t, i) => [t, i]));
      this.rank = new Map(this.merges.map(([a, b], i) => [a + '\u0000' + b, i]));
      this.reset();
    }
    reset() { const { layers, context, d } = this; this.n = 0; this.keys = Array.from({ length: layers }, () => new Float32Array(context * d)); this.values = Array.from({ length: layers }, () => new Float32Array(context * d)); this.att = Array.from({ length: layers }, () => Array.from({ length: this.heads }, () => [])); }
    encode(text) {
      const clean = text.replace(/[’‘]/g, "'").replace(/[“”]/g, '"').replace(/[–—]/g, '-').replace(/[^\n\x20-\x7e]/g, ''), out = [];
      for (const word of clean.match(/ ?[A-Za-z]+| ?[0-9]| ?[^A-Za-z0-9\s]|\s/g) || []) {
        let parts = [...word];
        for (;;) {
          let best = Infinity, at = -1;
          for (let i = 0; i + 1 < parts.length; i++) { const r = this.rank.get(parts[i] + '\u0000' + parts[i + 1]); if (r !== undefined && r < best) { best = r; at = i; } }
          if (at < 0) break;
          const [a, b] = this.merges[best], next = [];
          for (let i = 0; i < parts.length; i++) if (parts[i] === a && parts[i + 1] === b) { next.push(a + b); i++; } else next.push(parts[i]);
          parts = next;
        }
        parts.forEach(t => this.ids.has(t) && out.push(this.ids.get(t)));
      }
      return out;
    }
    norm(x, name) {
      const g = this.w[name + '.weight'], b = this.w[name + '.bias'], d = x.length;
      let m = 0, v = 0; for (const q of x) m += q; m /= d; for (const q of x) v += (q - m) ** 2;
      const s = 1 / Math.sqrt(v / d + 1e-5), y = new Float32Array(d);
      for (let i = 0; i < d; i++) y[i] = (x[i] - m) * s * g[i] + b[i];
      return y;
    }
    linear(x, name) {
      const m = this.w[name + '.weight'], b = this.w[name + '.bias'], rows = b.length, cols = x.length, y = new Float32Array(rows);
      for (let r = 0, k = 0; r < rows; r++) { let z = b[r]; for (let c = 0; c < cols; c++, k++) z += m[k] * x[c]; y[r] = z; }
      return y;
    }
    scores(x) {
      const y = this.norm(x, 'norm'), e = this.w['tok.weight'], d = this.d, out = new Float32Array(this.vocab.length);
      for (let t = 0; t < out.length; t++) { let z = 0; for (let i = 0; i < d; i++) z += e[t * d + i] * y[i]; out[t] = z; }
      return out;
    }
    /** Read one token. Returns the scores for the next one, and the scores it would have given after each layer. */
    feed(id) {
      const { d, heads } = this, size = d / heads, p = this.n++, e = this.w['tok.weight'], q0 = this.w['pos.weight'], x = new Float32Array(d);
      for (let i = 0; i < d; i++) x[i] = e[id * d + i] + q0[p * d + i];
      const stages = [this.scores(x)];
      for (let l = 0; l < this.layers; l++) {
        const name = 'blocks.' + l, qkv = this.linear(this.norm(x, name + '.n1'), name + '.qkv'), K = this.keys[l], U = this.values[l], mixed = new Float32Array(d);
        K.set(qkv.subarray(d, 2 * d), p * d); U.set(qkv.subarray(2 * d, 3 * d), p * d);
        for (let k = 0; k < heads; k++) {
          const at = k * size, row = new Float32Array(p + 1);
          let top = -Infinity, sum = 0;
          for (let t = 0; t <= p; t++) { let z = 0; for (let i = 0; i < size; i++) z += qkv[at + i] * K[t * d + at + i]; row[t] = z / Math.sqrt(size); top = Math.max(top, row[t]); }
          for (let t = 0; t <= p; t++) sum += row[t] = Math.exp(row[t] - top);
          for (let t = 0; t <= p; t++) { row[t] /= sum; for (let i = 0; i < size; i++) mixed[at + i] += row[t] * U[t * d + at + i]; }
          this.att[l][k].push(row);
        }
        const back = this.linear(mixed, name + '.proj'); for (let i = 0; i < d; i++) x[i] += back[i];
        const up = this.linear(this.norm(x, name + '.n2'), name + '.up'); for (let i = 0; i < up.length; i++) if (up[i] < 0) up[i] = 0;
        const down = this.linear(up, name + '.down'); for (let i = 0; i < d; i++) x[i] += down[i];
        stages.push(this.scores(x));
      }
      return { scores: stages[stages.length - 1], stages };
    }
    read(ids) { this.reset(); let r = null; for (const id of ids) r = this.feed(id); return r; }
  }
  /** Turn scores into odds the way a sampler does: temperature, then top-k, then top-p. Returns tokens from most to least likely. */
  function odds(scores, { temperature, topK, topP }) {
    const t = Math.max(temperature, 0.01), top = Math.max(...scores);
    let rows = Array.from(scores, (z, id) => ({ id, p: Math.exp((z - top) / t) }));
    const sum = rows.reduce((s, r) => s + r.p, 0);
    rows.forEach(r => { r.p /= sum; });
    rows.sort((a, b) => b.p - a.p);
    let kept = 0;
    rows.forEach((r, i) => { r.kept = i < topK && kept < topP; if (r.kept) kept += r.p; });
    rows.forEach(r => { r.q = r.kept ? r.p / kept : 0; });
    return rows;
  }
  function pick(rows, u) { for (const r of rows) { if (!r.kept) continue; u -= r.q; if (u <= 0) return r.id; } return rows[0].id; }
  let loading;
  const load = () => loading || (loading = window.__packBytes('bitgpt').then(b => new GPT(V.tensors(b))));
  window.__gpt = { load, odds, pick };
  const show = t => t === '\n' ? '⏎' : t.replace(/^ /, '␣');

  W.tinygpt = function (args) {
    const a = Object.assign({ prompt: 'The router sends the packet to' }, args || {});
    const root = V.card(a.title || 'BitGPT: a transformer you can open', a.about || 'This is a real language model, trained on the text of this book and running in this page. Type a beginning, look inside, and let it continue.');
    const input = h('textarea', { class: 'gp-in', rows: '2', spellcheck: 'false', 'aria-label': 'Text for the model to continue' });
    input.value = a.prompt;
    const bar = h('div', { class: 'vz-row' }), knobs = h('div', { class: 'vz-row' }), body = h('div', {}), status = h('p', { class: 'vz-note', role: 'status', text: 'Unpacking the model…' });
    root.append(input, bar, knobs, status, body);
    let model = null, ids = [], last = null, chosen = -1, layer = 1, head = 0, dice = V.random(1), busy = 0;
    const one = V.button(bar, 'Add one token', () => { stop(); extend(); view(); }, true);
    const many = V.button(bar, 'Write', () => { if (busy) { stop(); view(); return; } busy = 40; many.textContent = 'Stop'; tick(); });
    V.button(bar, 'Start again', () => { stop(); input.value = a.prompt; dice = V.random(1); read(); });
    const temperature = V.slider(knobs, 'Temperature', { min: 0, max: 2, step: 0.1, value: 0.7, format: v => v.toFixed(1) }, () => view(true));
    const topK = V.slider(knobs, 'Top-k', { min: 1, max: 40, value: 40 }, () => view(true));
    const topP = V.slider(knobs, 'Top-p', { min: 0.1, max: 1, step: 0.05, value: 0.95, format: v => v.toFixed(2) }, () => view(true));
    const settings = () => ({ temperature: temperature.value, topK: topK.value, topP: topP.value });
    const strip = h('div', { class: 'gp-strip', role: 'group', 'aria-label': 'Tokens. Choose one to see which earlier tokens it reads from.' });
    const where = h('p', { class: 'vz-note' }), headPick = h('div', { class: 'gp-heads', role: 'group', 'aria-label': 'Attention heads' });
    const next = h('ul', { class: 'gp-next' }), lens = h('div', { class: 'gp-lens' });
    body.append(h('h5', { text: 'Tokens and attention' }), strip, where, headPick,
      h('div', { class: 'gp-two' }, [h('div', {}, [h('h5', { text: 'What comes next' }), next]), h('div', {}, [h('h5', { text: 'The guess after each layer' }), lens])]));
    body.hidden = true;

    function stop() { busy = 0; many.textContent = 'Write'; }
    function extend() {
      if (ids.length >= model.context) { stop(); return false; }
      const id = pick(odds(last.scores, settings()), dice());
      ids.push(id); last = model.feed(id); chosen = -1;
      input.value = ids.map(i => model.vocab[i]).join('');
      return true;
    }
    function tick() { if (!busy || !root.isConnected) return; if (!extend() || --busy === 0) stop(); view(); if (busy) setTimeout(tick, 70); }
    function read() {
      ids = model.encode(input.value).slice(-(model.context - 1));
      if (!ids.length) ids = [model.ids.get('\n')];
      last = model.read(ids); chosen = -1; view();
    }
    function heads() {
      headPick.replaceChildren(...model.att.flatMap((rows, l) => rows.map((att, k) => {
        const n = att.length, c = h('canvas', { width: n, height: n, 'aria-hidden': 'true' }), x = c.getContext('2d'), im = x.createImageData(n, n), lo = V.hex(V.css(root, '--ch-mid')), hi = V.hex(V.css(root, '--ch-1'));
        for (let r = 0; r < n; r++) for (let q = 0; q < n; q++) im.data.set([...V.mix(lo, hi, q <= r ? Math.sqrt(att[r][q]) : 0), q <= r ? 255 : 0], (r * n + q) * 4);
        x.putImageData(im, 0, 0);
        const b = h('button', { type: 'button', 'aria-pressed': String(l === layer && k === head) }, [c, h('span', { text: 'layer ' + (l + 1) + ', head ' + (k + 1) })]);
        b.addEventListener('click', () => { layer = l; head = k; view(); headPick.children[l * model.heads + k].focus(); });
        return b;
      })));
    }
    function tokens() {
      const at = chosen < 0 ? ids.length - 1 : chosen, row = model.att[layer][head][at];
      strip.replaceChildren(...ids.map((id, i) => {
        const w = i <= at ? row[i] : 0, b = h('button', { type: 'button', class: 'gp-tok' + (i === at ? ' on' : i > at ? ' later' : ''), text: show(model.vocab[id]), title: 'token ' + id + (i <= at ? ', attention ' + (w * 100).toFixed(0) + '%' : '') });
        b.style.setProperty('--w', Math.round(Math.sqrt(w) * 78) + '%');
        b.addEventListener('click', () => { chosen = i; view(); strip.children[i].focus(); });
        return b;
      }));
      const best = Array.from(row, (w, i) => [w, i]).sort((x, y) => y[0] - x[0]).slice(0, 2);
      where.textContent = 'In layer ' + (layer + 1) + ', head ' + (head + 1) + ', the outlined token “' + show(model.vocab[ids[at]]) + '” reads mostly from ' + best.map(([w, i]) => (i === at ? 'itself' : '“' + show(model.vocab[ids[i]]) + '”') + ' (' + Math.round(w * 100) + '%)').join(' and ') + '. Each picture below is one head: a row is a token, and dark cells are where it looks.';
    }
    function chances() {
      const rows = odds(last.scores, settings()).slice(0, 9);
      next.replaceChildren(...rows.map(r => {
        const bar = h('span', {}); bar.style.setProperty('--p', r.p * 100 + '%');
        return h('li', { class: r.kept ? '' : 'cut' }, [h('code', { text: show(model.vocab[r.id]) }), bar, h('b', { text: (r.p * 100).toFixed(r.p < 0.1 ? 1 : 0) + '%' })]);
      }));
      if (rows.some(r => !r.kept)) next.append(h('li', { class: 'gp-cutnote', text: 'Struck-through tokens are removed by top-k or top-p.' }));
      lens.replaceChildren(h('table', {}, [h('thead', {}, [h('tr', {}, [h('th', { scope: 'col', text: 'After' }), h('th', { scope: 'col', text: 'Best guesses' })])]), h('tbody', {}, last.stages.map((z, i) => {
        const best = odds(z, { temperature: 1, topK: 3, topP: 1 }).slice(0, 3);
        return h('tr', {}, [h('td', { text: i ? 'layer ' + i : 'embedding only' }), h('td', {}, best.map(r => h('span', {}, [h('code', { text: show(model.vocab[r.id]) }), ' ' + Math.round(r.p * 100) + '%  '])))]);
      }))]));
    }
    function view(oddsOnly) {
      if (!model) return;
      if (!oddsOnly) { tokens(); heads(); status.textContent = ids.length + ' tokens of at most ' + model.context + '. ' + model.parameters.toLocaleString('en') + ' weights.' + (ids.length >= model.context ? ' The context is full, so it has to stop. Start again to continue.' : ''); }
      chances();
      one.disabled = ids.length >= model.context;
    }
    let wait = 0;
    input.addEventListener('input', () => { stop(); clearTimeout(wait); wait = setTimeout(read, 180); });
    load().then(m => { model = Object.create(m); model.reset(); body.hidden = false; read(); V.live(root, () => heads()); }, e => { status.textContent = 'The model could not start: ' + e.message; });
    window.__onLeave(stop);
    return root;
  };

  W.gptloss = function (args) {
    const a = args || {}, root = V.card(a.title || 'How BitGPT learned', a.about || 'Loss is how surprised the model is by the next token. Move along the curve and read what the model wrote at that point.');
    const wrap = h('div', { class: 'gp-loss' });
    root.append(wrap);
    const stage = h('div', { class: 'vz-row' }), text = h('blockquote', { class: 'gp-said' });
    load().then(m => {
      const pts = m.history, max = Math.ceil(pts[0][1]), steps = pts[pts.length - 1][0];
      let at = pts.length - 1;
      const chart = V.canvas(wrap, 'Loss against training steps for text the model trained on and for chapters it never saw', () => 220, (c, w, ht, colour) => {
        const L = 34, R = 84, T = 10, B = 28, px = s => L + s / steps * (w - L - R), py = v => T + (max - v) / (max - 2) * (ht - T - B), ink = colour('--mute');
        c.font = '12px ' + colour('--font-ui'); c.textBaseline = 'middle'; c.lineWidth = 1;
        for (let v = 2; v <= max; v++) { c.strokeStyle = colour('--ch-grid'); c.beginPath(); c.moveTo(L, py(v)); c.lineTo(w - R, py(v)); c.stroke(); c.fillStyle = ink; c.textAlign = 'right'; c.fillText(v, L - 8, py(v)); }
        c.textAlign = 'center'; [0, 0.5, 1].forEach(f => c.fillText(Math.round(steps * f).toLocaleString('en') + (f === 1 ? ' steps' : ''), px(steps * f), ht - 10));
        [['--ch-1', 1], ['--ch-2', 2]].forEach(([k, j]) => { c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(px(p[0]), py(p[j])) : c.moveTo(px(p[0]), py(p[j]))); c.strokeStyle = colour(k); c.lineWidth = 2; c.stroke(); });
        const e = pts[pts.length - 1]; c.textAlign = 'left'; c.fillStyle = colour('--fg');
        const close = Math.abs(py(e[1]) - py(e[2])) < 14 ? 7 : 0;
        c.fillText('training text', w - R + 6, py(e[1]) + close); c.fillText('unseen text', w - R + 6, py(e[2]) - close);
        c.strokeStyle = colour('--dim'); c.lineWidth = 1; c.beginPath(); c.moveTo(px(pts[at][0]), T); c.lineTo(px(pts[at][0]), ht - B); c.stroke();
        [['--ch-1', 1], ['--ch-2', 2]].forEach(([k, j]) => { c.beginPath(); c.arc(px(pts[at][0]), py(pts[at][j]), 4.5, 0, 7); c.fillStyle = colour(k); c.fill(); c.strokeStyle = colour('--panel'); c.lineWidth = 2; c.stroke(); });
      });
      V.legend(root, [['var(--ch-1)', 'text it trained on', true], ['var(--ch-2)', 'chapters it never saw', true]]);
      root.append(stage);
      const slide = V.slider(stage, 'Step', { min: 0, max: pts.length - 1, value: at, format: i => pts[i][0].toLocaleString('en') }, i => { at = i; say(); chart.draw(); });
      const tiles = V.tiles(root, [['seen', 'Loss, training text'], ['new', 'Loss, unseen text'], ['odds', 'Same as choosing between']]);
      root.append(text);
      const say = () => {
        const p = pts[at], s = (m.samples || []).filter(x => x[0] <= p[0]).pop();
        tiles.set({ seen: p[1].toFixed(2), new: p[2].toFixed(2), odds: '1 in ' + Math.round(Math.exp(p[2])) });
        text.replaceChildren(...(s ? [h('b', { text: 'Written after ' + s[0].toLocaleString('en') + ' steps' }), h('p', { text: s[1] })] : []));
      };
      chart.el.addEventListener('pointermove', e => { const r = chart.el.getBoundingClientRect(), s = (e.clientX - r.left - 34) / (r.width - 118) * steps; const i = pts.reduce((b, p, k) => Math.abs(p[0] - s) < Math.abs(pts[b][0] - s) ? k : b, 0); if (i !== at) { at = i; slide.set(i); say(); chart.draw(); } });
      say(); chart.draw();
    }, e => wrap.append(h('p', { class: 'vz-note', text: 'The model could not be unpacked: ' + e.message })));
    return root;
  };
})();
