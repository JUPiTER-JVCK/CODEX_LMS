/* Shared accessible controls and rendering primitives for the v3 labs. */
(function () {
  'use strict';
  const { h } = window.__core;

  function panel(title, description, track) {
    const root = h('section', { class: 'wg v3lab v3-' + track });
    const controls = h('div', { class: 'v3-controls' });
    const output = h('div', { class: 'v3-results', 'aria-live': 'polite' });
    root.append(h('h4', { text: title }), h('p', { class: 'sub', text: description }), controls, output);
    return {
      root, controls, output,
      show(...content) {
        output.replaceChildren(...content.map(value => typeof value === 'string' ? h('p', { text: value }) : value));
      }
    };
  }

  function field(parent, title, tag, attrs, listener) {
    const label = h('label', { class: tag === 'textarea' ? 'v3-wide' : '' });
    const control = h(tag, attrs);
    label.append(h('span', { text: title }), control);
    if (listener) control.addEventListener(tag === 'select' || control.type === 'checkbox' ? 'change' : 'input', listener);
    parent.append(label);
    return control;
  }

  function choose(parent, title, options, listener) {
    const select = field(parent, title, 'select', {}, listener);
    for (const option of options) {
      const [value, label] = Array.isArray(option) ? option : [option, option];
      select.append(h('option', { value, text: label }));
    }
    return select;
  }

  function button(parent, title, listener) {
    const control = h('button', { class: 'btn sec', type: 'button', text: title });
    control.addEventListener('click', listener);
    parent.append(control);
    return control;
  }

  function table(headers, rows) {
    const table = h('table', { class: 'v3-table' });
    const header = h('thead');
    header.append(h('tr', {}, headers.map(cell => h('th', { scope: 'col', text: cell }))));
    const body = h('tbody');
    for (const row of rows) {
      body.append(h('tr', {}, row.map(cell => h('td', { text: cell === null ? 'NULL' : String(cell ?? '') }))));
    }
    table.append(header, body);
    return table;
  }

  function code(text) {
    return h('pre', { class: 'v3-code', text });
  }

  function batches(rows, prefix = 'Stage') {
    return h('ol', { class: 'v3-batches' }, rows.map((row, i) =>
      h('li', {}, [h('b', { text: prefix + ' ' + (i + 1) }), h('span', { text: row.join(' · ') })])));
  }

  function bars(rows, maximum) {
    const list = h('ul', { class: 'v3-bars' });
    rows.forEach(([label, value, suffix], i) => {
      const row = h('li', {}, [h('span', { text: label }), h('b', { text: suffix ?? value })]);
      const bar = h('span', { class: 'v3-bar', 'aria-hidden': 'true' });
      bar.style.setProperty('--extent', (Math.max(0, Math.min(value / (maximum || 1), 1)) * 100) + '%');
      bar.style.setProperty('--series', i % 2 ? 'var(--v3-alt)' : 'var(--v3-accent)');
      row.append(bar);
      list.append(row);
    });
    return list;
  }

  function graph(p, description, paint) {
    const canvas = h('canvas', { class: 'v3-canvas', role: 'img', 'aria-label': description });
    p.root.insertBefore(canvas, p.output);
    const context = canvas.getContext('2d');
    if (!context) {
      canvas.hidden = true;
      return { canvas, redraw() {} };
    }
    function redraw() {
      const width = canvas.clientWidth;
      if (!width) return;
      const height = canvas.clientHeight;
      const dpi = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.round(width * dpi);
      canvas.height = Math.round(height * dpi);
      context.setTransform(dpi, 0, 0, dpi, 0, 0);
      const style = getComputedStyle(p.root);
      const color = key => style.getPropertyValue(key).trim();
      context.fillStyle = color('--code-bg');
      context.fillRect(0, 0, width, height);
      paint(context, width, height, color);
    }
    const resize = new ResizeObserver(redraw);
    resize.observe(canvas);
    const theme = new MutationObserver(redraw);
    theme.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    const scheme = window.matchMedia('(prefers-color-scheme: dark)');
    scheme.addEventListener('change', redraw);
    window.__onLeave(() => {
      resize.disconnect();
      theme.disconnect();
      scheme.removeEventListener('change', redraw);
    });
    return { canvas, redraw };
  }

  function ribbon(items, current) {
    const row = h('ol', { class: 'lesson-ribbon' });
    items.forEach((text, index) => {
      const cell = h('li', { text });
      if (index === current) cell.setAttribute('aria-current', 'step');
      if (index < current) cell.className = 'past';
      row.append(cell);
    });
    return row;
  }

  window.__v3lab = { panel, field, choose, button, table, code, batches, bars, graph, ribbon };
})();
