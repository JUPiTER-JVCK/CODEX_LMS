/* Small charting and control helpers shared by the labs of the data, AI, Cryptography and Defensive Security chapters (window.__viz). */
(function () {
  'use strict';
  /** The page's element helper, which here also takes plain strings as children. */
  const h = (tag, attrs, kids) => window.__core.h(tag, attrs, (kids || []).filter(Boolean).map(k => typeof k === 'string' ? document.createTextNode(k) : k));
  const NS = 'http://www.w3.org/2000/svg';
  function s(tag, attrs, kids) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs || {}) if (attrs[k] !== undefined && attrs[k] !== null) { if (k === 'text') e.textContent = attrs[k]; else e.setAttribute(k, attrs[k]); }
    (kids || []).forEach(c => c && e.append(c));
    return e;
  }
  const css = (el, name) => getComputedStyle(el).getPropertyValue(name).trim();

  function card(title, about) {
    const root = h('section', { class: 'wg' });
    if (title) root.append(h('h4', { text: title }));
    if (about) root.append(h('p', { class: 'sub', html: window.__core.inl(about) }));
    return root;
  }
  /** A labelled slider that shows its value. */
  function slider(parent, label, opts, onInput) {
    const out = h('output', {}), input = h('input', { type: 'range', min: opts.min, max: opts.max, step: opts.step || 1, value: opts.value });
    const show = () => { out.textContent = opts.format ? opts.format(+input.value) : input.value; };
    input.setAttribute('aria-label', label);
    const el = h('label', {}, [h('span', {}, [label + ' ', out]), input]);
    input.addEventListener('input', () => { show(); onInput && onInput(+input.value); });
    show();
    parent.append(el);
    return { el, input, get value() { return +input.value; }, set(v) { input.value = v; show(); } };
  }
  function select(parent, label, options, onChange, value) {
    const el = h('select', {});
    options.forEach(o => { const [v, t] = Array.isArray(o) ? o : [o, o]; el.append(h('option', { value: v, text: t })); });
    if (value !== undefined) el.value = value;
    el.addEventListener('change', () => onChange && onChange(el.value));
    parent.append(h('label', {}, [h('span', { text: label }), el]));
    return el;
  }
  function check(parent, label, on, onChange) {
    const el = h('input', { type: 'checkbox' });
    el.checked = !!on;
    el.addEventListener('change', () => onChange && onChange(el.checked));
    parent.append(h('label', { class: 'vz-check' }, [el, h('span', { text: label })]));
    return el;
  }
  /** A row of mutually exclusive buttons. */
  function segments(parent, label, options, value, onPick) {
    const el = h('div', { class: 'vz-seg', role: 'group', 'aria-label': label });
    const buttons = options.map(([v, text]) => {
      const b = h('button', { type: 'button', text, 'aria-pressed': String(v === value) });
      b.addEventListener('click', () => { api.set(v); onPick(v); });
      b.dataset.v = v;
      el.append(b);
      return b;
    });
    const api = { el, value, set(v) { api.value = v; buttons.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.v === String(v)))); } };
    parent.append(el);
    return api;
  }
  function button(parent, text, onClick, primary) {
    const b = h('button', { type: 'button', class: primary ? 'btn' : 'btn sec', text });
    b.addEventListener('click', onClick);
    parent.append(b);
    return b;
  }
  function tiles(parent, names) {
    const box = h('div', { class: 'vz-tiles' }), cells = {};
    names.forEach(([k, label]) => { cells[k] = h('b', { text: '–' }); box.append(h('div', { class: 'vz-tile' }, [h('span', { text: label }), cells[k]])); });
    parent.append(box);
    return { el: box, set(values) { for (const k in values) cells[k].textContent = values[k]; } };
  }
  function legend(parent, rows) {
    const ul = h('ul', { class: 'vz-legend' }, rows.map(([color, text, line]) => { const i = h('i', { class: line ? 'line' : '' }); i.style.setProperty('--k', color); return h('li', {}, [i, text]); }));
    parent.append(ul);
    return ul;
  }
  /** Redraw on resize and on a change of theme; stops when the reader leaves the chapter. */
  function live(el, draw) {
    let raf = 0;
    const run = () => { cancelAnimationFrame(raf); raf = requestAnimationFrame(() => el.isConnected && draw()); };
    const size = new ResizeObserver(run), theme = new MutationObserver(run), scheme = matchMedia('(prefers-color-scheme: dark)');
    size.observe(el);
    theme.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    scheme.addEventListener('change', run);
    window.__onLeave(() => { size.disconnect(); theme.disconnect(); scheme.removeEventListener('change', run); cancelAnimationFrame(raf); });
    return run;
  }
  /** A canvas whose drawing units are CSS pixels. */
  function canvas(parent, label, height, paint) {
    const el = h('canvas', { class: 'vz-canvas', role: 'img', 'aria-label': label });
    parent.append(el);
    const draw = () => {
      const w = el.clientWidth, ht = typeof height === 'function' ? height(w) : height;
      if (!w) return;
      const dpr = Math.min(devicePixelRatio || 1, 2);
      el.style.height = ht + 'px';
      if (el.width !== Math.round(w * dpr)) el.width = Math.round(w * dpr);
      if (el.height !== Math.round(ht * dpr)) el.height = Math.round(ht * dpr);
      const c = el.getContext('2d');
      c.setTransform(dpr, 0, 0, dpr, 0, 0);
      c.clearRect(0, 0, w, ht);
      paint(c, w, ht, name => css(el, name));
    };
    return { el, draw, redraw: live(el, draw) };
  }
  /** Repeat fn while running; stops by itself when the lab leaves the page. */
  function loop(el, fn) {
    let raf = 0;
    const api = { on: false, start() { if (api.on) return; api.on = true; const tick = () => { if (!api.on || !el.isConnected) { api.on = false; return; } fn(); raf = requestAnimationFrame(tick); }; raf = requestAnimationFrame(tick); }, stop() { api.on = false; cancelAnimationFrame(raf); } };
    window.__onLeave(api.stop);
    return api;
  }
  /** A small repeatable random generator (mulberry32) with a normal deviate. */
  function random(seed) {
    let a = seed >>> 0;
    const r = () => { a = (a + 0x6D2B79F5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    r.normal = () => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r());
    return r;
  }
  const hex = c => { const m = c.replace('#', ''); return [0, 2, 4].map(i => parseInt(m.slice(i, i + 2), 16)); };
  const mix = (a, b, t) => a.map((v, i) => Math.round(v + (b[i] - v) * t));
  /** t from -1 (first colour) through 0 (neutral) to 1 (second colour), as [r, g, b]. */
  const diverge = (lo, mid, hi, t) => t < 0 ? mix(mid, lo, Math.min(1, -t)) : mix(mid, hi, Math.min(1, t));
  /** Weights saved by tools/models: a length, JSON, then int8 rows with one float scale each. */
  function tensors(buffer) {
    const view = new DataView(buffer), n = view.getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 4, n))), base = 4 + n, out = {};
    head.tensors.forEach(t => {
      const size = t.shape.reduce((a, b) => a * b, 1), rows = t.shape.length > 1 ? t.shape[0] : 1, cols = size / rows;
      const scale = new Float32Array(buffer.slice(base + t.at, base + t.at + rows * 4)), q = new Int8Array(buffer, base + t.at + rows * 4, size), w = new Float32Array(size);
      for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) w[r * cols + c] = q[r * cols + c] * scale[r];
      out[t.name] = w;
    });
    return { head, w: out };
  }
  let cancelReveal;
  function revealResult(el) {
    if (cancelReveal) cancelReveal();
    const onScreen = () => {
      const box = el.getBoundingClientRect();
      return box.top >= 0 && box.bottom <= innerHeight && box.left >= 0 && box.right <= innerWidth;
    };
    if (onScreen()) return;
    const options = { block: 'nearest', inline: 'nearest', behavior: 'auto' };
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      el.scrollIntoView(options);
      return;
    }

    const listeners = new AbortController();
    const capture = { capture: true, signal: listeners.signal };
    const focused = document.activeElement;
    const cancel = () => {
      clearTimeout(timer);
      listeners.abort();
      cancelReveal = null;
    };
    const check = () => {
      cancel();
      if (!el.isConnected || document.activeElement !== focused || onScreen()) return;
      // The book sets smooth scrolling on the root element. Override it for this jump.
      const style = document.documentElement.style;
      const previous = style.scrollBehavior;
      style.scrollBehavior = 'auto';
      try {
        el.scrollIntoView(options);
      } finally {
        style.scrollBehavior = previous;
      }
    };
    const timer = setTimeout(check, 700);
    cancelReveal = cancel;
    for (const event of ['wheel', 'touchmove', 'pointerdown', 'focusin']) {
      document.addEventListener(event, cancel, capture);
    }
    document.addEventListener('keydown', event => {
      if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'PageUp', 'PageDown', 'Home', 'End', ' '].includes(event.key)) cancel();
    }, capture);
    document.addEventListener('scrollend', event => {
      if (event.target === document || event.target.contains(el)) check();
    }, capture);
    el.scrollIntoView({ ...options, behavior: 'smooth' });
  }
  window.__viz = { h, s, css, card, slider, select, check, segments, button, tiles, legend, live, canvas, loop, random, hex, mix, diverge, tensors, revealResult };
})();
