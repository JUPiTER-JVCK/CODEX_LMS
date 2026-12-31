/* Shared anatomy views. The viewer owns the selected byte and field. */
(() => {
  'use strict';

  window.__anatomyViews = (name, model, bytes, pick, {el, button, pressed, hex, count}) => {
    const api = window.__anatomy;
    const groupAt = index => model.fields[index]?.gi;
    const selectField = index => { if (model.fields[index]) pick(model.fields[index].o); };
    const describe = (panel, text) => panel.appendChild(el('p', 'an-viz-note', text));
    const measure = (event, node, w, h) => {
      const box = node.getBoundingClientRect();
      return [
        Math.max(0, Math.min(w - 1, Math.floor((event.clientX - box.left) * w / box.width))),
        Math.max(0, Math.min(h - 1, Math.floor((event.clientY - box.top) * h / box.height))),
      ];
    };
    const pan = (event, x, y, width, height, select) => {
      const delta = {ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1]}[event.key];
      if (!delta) return;
      event.preventDefault();
      select(Math.max(0, Math.min(width - 1, x + delta[0])), Math.max(0, Math.min(height - 1, y + delta[1])));
    };

    function modeButtons(modes, render) {
      const bar = el('div', 'an-controls an-view-modes');
      const buttons = modes.map((label, index) => button(label, () => {
        buttons.forEach((node, i) => pressed(node, i === index));
        render(index);
      }));
      buttons.forEach((node, i) => pressed(node, i === 0));
      bar.append(...buttons);
      return bar;
    }

    function structure() {
      let active, scale = 1, full = false, vertical = true, region, selected;
      const stage = el('div', 'an-map');
      const modes = modeButtons(['Selected region', 'Full map'], i => {
        full = Boolean(i);
        vertical = !full;
        display(true);
      });
      const controls = el('div', 'an-controls an-map-controls', modes,
        button('Rotate', () => { vertical = !vertical; display(true); }),
        button('Zoom out', () => zoom(-1)),
        button('Zoom in', () => zoom(1)),
        button('Fit', fit));
      const note = el('p', 'an-viz-note');
      const panel = el('div', 'an-visual an-structure-view', controls, stage, note);

      function size() {
        active.setAttribute('width', Math.round(+active.dataset.w * scale));
        active.setAttribute('height', Math.round(+active.dataset.h * scale));
      }

      function fitText() {
        if (!active || !stage.clientWidth) return;
        for (const node of active.querySelectorAll('.mn')) {
          const rect = node.querySelector('rect');
          const maxW = rect ? (+rect.getAttribute('width') - 20) : 0;
          if (maxW <= 0) continue;
          for (const t of node.querySelectorAll('text')) {
            if (t.dataset.full === undefined) t.dataset.full = t.textContent;
            const orig = t.dataset.full;
            t.textContent = orig;
            if (typeof t.getComputedTextLength === 'function' && t.getComputedTextLength() > maxW) {
              let lo = 0, hi = orig.length;
              while (lo < hi) {
                const mid = (lo + hi + 1) >> 1;
                t.textContent = orig.slice(0, mid).trimEnd() + '…';
                if (t.getComputedTextLength() <= maxW) lo = mid;
                else hi = mid - 1;
              }
              t.textContent = lo > 0 ? orig.slice(0, lo).trimEnd() + '…' : '…';
            }
          }
        }
      }

      function fit() {
        if (!active || !stage.clientWidth) return;
        fitText();
        scale = Math.min(1, (stage.clientWidth - 2) / +active.dataset.w, (stage.clientHeight - 2) / +active.dataset.h);
        size();
        stage.scrollTo(0, 0);
      }

      function zoom(delta) {
        if (!active) return;
        const old = scale;
        scale = Math.max(.04, Math.min(4, scale * 1.35 ** delta));
        const x = stage.scrollLeft + stage.clientWidth / 2;
        const y = stage.scrollTop + stage.clientHeight / 2;
        size();
        stage.scrollTo(x * scale / old - stage.clientWidth / 2, y * scale / old - stage.clientHeight / 2);
      }

      function display(rebuild) {
        const g = groupAt(selected);
        if (rebuild || !active || (!full && region !== g)) {
          const focused = document.activeElement?.closest('[data-f]');
          const focusIndex = stage.contains(focused) ? focused?.dataset.f : undefined;
          region = g;
          const scope = full ? model : {...model, groups: model.groups.slice(g, g + 1)};
          stage.innerHTML = api.mapSvg(scope, name, bytes.length, 'en', vertical ? 'v' : 'h');
          active = stage.firstElementChild;
          active.setAttribute('viewBox', ['0', '0', active.dataset.w, active.dataset.h].join(' '));
          active.setAttribute('role', 'group');
          active.querySelector('.k-root').setAttribute('data-f', '0');
          for (const node of active.querySelectorAll('[data-f]')) {
            node.setAttribute('tabindex', '0');
            node.setAttribute('role', 'button');
            let label = node.querySelector('text').textContent;
            if (node.matches('.k-root')) {
              label = [name || model.fmt, model.fmt, count(bytes.length, 'byte')].filter(Boolean).join(' · ');
            } else if (node.matches('[data-g]')) {
              const grp = scope.groups[+node.dataset.g];
              if (grp) label = [grp.name, hex(grp.o), count(grp.n, 'byte'), count(grp.fs.length, 'field')].join(' · ');
            } else {
              const f = model.fields[+node.dataset.f];
              if (f) label = [f.name, hex(f.o), f.n + ' B', f.val].filter(Boolean).join(' · ');
            }
            node.setAttribute('aria-label', label);
          }
          note.textContent = full ? count(model.groups.length, 'region') + ' in the file. Zoom to read the fields.' :
            (model.groups[g]?.name ?? 'No region') + ' · ' + count(scope.groups[0]?.fs.length ?? 0, 'field');
          fit();
          if (focusIndex !== undefined) active.querySelector('[data-f="' + focusIndex + '"]')?.focus({preventScroll: true});
        }
        for (const node of active.querySelectorAll('[data-f]')) {
          if (!node.matches('[data-g], .k-root') && +node.dataset.f === selected) node.setAttribute('aria-current', 'true');
          else node.removeAttribute('aria-current');
        }
      }

      const choose = event => {
        const node = event.target.closest('[data-f]');
        if (node) selectField(+node.dataset.f);
      };
      stage.addEventListener('click', choose);
      stage.addEventListener('keydown', event => {
        if (event.key === 'Enter' || event.key === ' ') {
          event.preventDefault();
          choose(event);
        }
      });
      return {
        panel,
        open() { if (full) modes.firstElementChild.click(); else fit(); },
        update(_, index) { selected = index; display(false); },
        resize: fit,
      };
    }

    // Canvas stores one pixel per datum. CSS enlarges it without interpolation.
    // The independent selection marker keeps pointer and keyboard redraws cheap.
    function imageStage(label, width, height) {
      const canvas = el('canvas', 'an-viz-canvas');
      canvas.width = width;
      canvas.height = height;
      canvas.tabIndex = 0;
      canvas.setAttribute('aria-label', label + '. Use the arrow keys to select.');
      const marker = el('span', 'an-image-marker');
      marker.setAttribute('aria-hidden', 'true');
      const image = el('div', 'an-image-stage', canvas, marker);
      function mark(x, y, width, height, span = 1) {
        marker.hidden = x < 0;
        if (x < 0) return;
        marker.style.left = x * 100 / width + '%';
        marker.style.top = y * 100 / height + '%';
        marker.style.width = span * 100 / width + '%';
        marker.style.height = 100 / height + '%';
      }
      return {canvas, image, mark, context: canvas.getContext('2d')};
    }

    function byteMap() {
      const {side, block, cls, ent, ewin} = api.byteMap(bytes);
      const {canvas, image, mark, context} = imageStage('Byte map', side, side);
      const legend = el('div', 'an-byte-map-legend');
      const value = el('p', 'an-viz-value');
      value.setAttribute('aria-live', 'polite');
      let mode = 0, offset = 0;
      const classes = ['0x00', '0xFF', 'Printable ASCII', 'Control byte', 'High byte'];
      const modes = modeButtons(['Byte class', 'Entropy'], index => {
        mode = index;
        paint();
        update(offset);
      });
      const panel = el('div', 'an-visual an-byte-map', modes, image, legend, value);
      describe(panel, count(block, 'byte') + ' per square, in Hilbert order. Click a square or use the arrow keys.');

      function paint() {
        const pixels = context.createImageData(side, side);
        for (let d = 0; d < cls.length; d++) {
          if (cls[d] === api.Cls.None) continue;
          const [x, y] = api.d2xy(side, d);
          const rgb = mode ? api.rampRgb(ent[Math.floor(d * block / ewin)] / 8) : api.CLASS_RGB[cls[d]];
          pixels.data.set([...rgb, 255], (y * side + x) * 4);
        }
        context.putImageData(pixels, 0, 0);
        legend.innerHTML = api.byteMapLegend(mode ? 'ent' : 'cls', 'en');
      }

      function update(at) {
        offset = at;
        const d = Math.floor(at / block);
        const [x, y] = api.d2xy(side, d);
        mark(x, y, side, side);
        const first = d * block, last = Math.min(bytes.length - 1, first + block - 1);
        value.textContent = 'Byte ' + hex(at) + (block > 1 ? ' · square ' + hex(first) + '–' + hex(last) : '') +
          ' · ' + (mode ? ent[Math.floor(first / ewin)].toFixed(2) + ' bits per byte' : classes[cls[d]]);
      }

      function choose(x, y) {
        const at = api.xy2d(side, x, y) * block;
        if (at < bytes.length) pick(at);
      }
      canvas.addEventListener('click', event => { canvas.focus({preventScroll:true}); choose(...measure(event, canvas, side, side)); });
      canvas.addEventListener('keydown', event => pan(event, ...api.d2xy(side, Math.floor(offset / block)), side, side, choose));
      paint();
      return {panel, update};
    }

    function entropy() {
      const width = 560;
      const win = api.graphWindow(bytes.length);
      const series = api.entropySeries(bytes, win);
      const chart = el('div', 'an-entropy-chart');
      chart.innerHTML = api.entropySvg(model, series, win, bytes.length, width, 'en');
      const svg = chart.firstElementChild;
      svg.setAttribute('tabindex', '0');
      const marker = svg.querySelector('.ecur');
      const value = el('p', 'an-viz-value');
      value.setAttribute('aria-live', 'polite');
      let offset = 0;
      const panel = el('div', 'an-visual an-entropy', chart, value);
      describe(panel, 'Shannon entropy, 0–8 bits per byte. Each point covers up to ' + count(win, 'byte') +
        '. Click the plot or use the left and right arrow keys.');

      const {left, right} = api.ENT;
      const plotWidth = width - left - right;
      function update(at) {
        offset = at;
        const x = left + at * plotWidth / bytes.length;
        marker.setAttribute('x1', x);
        marker.setAttribute('x2', x);
        marker.setAttribute('visibility', 'visible');
        const first = Math.floor(at / win) * win;
        value.textContent = 'Byte ' + hex(at) + ' · ' + series[Math.floor(at / win)].toFixed(2) +
          ' bits per byte in ' + hex(first) + '–' + hex(Math.min(bytes.length, first + win) - 1);
      }

      svg.addEventListener('click', event => {
        const [x] = measure(event, svg, width, api.ENT.h);
        if (x >= left && x <= width - right) {
          svg.focus({preventScroll:true});
          pick(Math.min(bytes.length - 1, Math.floor((x - left) * bytes.length / plotWidth)));
        }
      });
      svg.addEventListener('keydown', event => pan(event, offset, 0, bytes.length, 1, pick));
      return {panel, update};
    }

    function blocks() {
      const content = el('div', 'an-block-chart');
      let selected;
      const modes = modeButtons(['Bars', 'Treemap'], draw);
      const panel = el('div', 'an-visual an-blocks', modes, content);
      function draw(index) {
        content.innerHTML = api.blocksHtml(model, index ? 'tree' : 'bars', 'en');
        update(0, selected);
      }
      function update(_, index) {
        selected = index;
        for (const block of content.querySelectorAll('button[data-f]')) {
          pressed(block, groupAt(index) === groupAt(+block.dataset.f));
        }
      }
      content.addEventListener('click', event => {
        const block = event.target.closest('button[data-f]');
        if (block) selectField(+block.dataset.f);
      });
      draw(0);
      return {panel, update};
    }

    function strings() {
      const found = api.strings(bytes);
      const texts = found.o.length ? found.text.split('\n') : [];
      const search = el('input');
      search.type = 'search';
      search.placeholder = 'Find a string…';
      search.setAttribute('aria-label', 'Find a string');
      const list = el('div', 'an-strings-list');
      const summary = el('p', 'an-viz-note');
      let from = 0, offset = 0, matches = [];
      const size = 32;
      const prev = button('Previous strings', () => { from -= size; draw(); });
      const next = button('Next strings', () => { from += size; draw(); });
      const pager = el('div', 'an-controls', prev, next);
      const panel = el('div', 'an-visual an-strings', search, summary, list, pager);
      describe(panel, 'Printable ASCII and UTF-16LE runs of at least ' + api.STR_MIN + ' characters.');

      function draw() {
        const entries = matches.slice(from, from + size).map(i => {
          const row = button('', () => pick(found.o[i]), 'an-string');
          row.dataset.offset = found.o[i];
          row.dataset.end = found.o[i] + found.n[i];
          row.append(el('code', '', hex(found.o[i])), el('span', '', found.w[i] === 1 ? 'ASCII' : 'UTF-16LE'),
            el('code', '', texts[i]));
          return row;
        });
        list.replaceChildren(...entries);
        summary.textContent = matches.length ? count(matches.length, 'string') +
          (matches.length > size ? ' · ' + (from + 1) + '–' + Math.min(matches.length, from + size) : '') +
          (found.more ? ' · scan limit reached' : '') : (search.value ? 'No strings match.' : 'No printable strings found.');
        pager.hidden = matches.length <= size;
        prev.disabled = from === 0;
        next.disabled = from + size >= matches.length;
        update(offset);
      }

      function filter() {
        const q = search.value.trim().toLowerCase();
        matches = texts.flatMap((text, i) => text.toLowerCase().includes(q) ? [i] : []);
        from = 0;
        draw();
      }

      function update(at) {
        offset = at;
        for (const row of list.children) pressed(row, +row.dataset.offset <= at && at < +row.dataset.end);
      }
      search.addEventListener('input', filter);
      filter();
      return {panel, update};
    }

    function pixels() {
      const r = model.raster;
      const scale = Math.max(1, Math.ceil(Math.max(r.w, r.h) / 1024));
      const w = Math.ceil(r.w / scale), h = Math.ceil(r.h / scale);
      const {canvas, image, mark, context} = imageStage('Pixels', w, h);
      image.style.width = Math.max(1, Math.min(320, Math.floor(380 * w / h))) + 'px';
      const value = el('p', 'an-viz-value');
      value.setAttribute('aria-live', 'polite');
      const panel = el('div', 'an-visual an-pixels', image, value);
      describe(panel, r.w + ' × ' + r.h + ' pixels · ' + r.bpp + ' bits per pixel' +
        (scale > 1 ? ' · one shown pixel per ' + scale + ' stored pixels along each axis.' : '.') +
        ' Click a pixel or use the arrow keys to select the bytes that hold it.');
      let x = 0, y = 0;
      if (scale === 1) context.putImageData(new ImageData(api.rgbaOf(bytes, r), w, h), 0, 0);
      else {
        const preview = context.createImageData(w, h);
        for (let i = 0; i < w * h; i++) {
          const colour = api.colourAt(bytes, r, i % w * scale, Math.floor(i / w) * scale);
          if (colour) preview.data.set(colour, i * 4);
        }
        context.putImageData(preview, 0, 0);
      }
      function choose(col, row) {
        const {o} = api.pixelBytes(r, col * scale, row * scale);
        if (o < bytes.length) pick(o);
      }
      canvas.addEventListener('click', event => { canvas.focus({preventScroll:true}); choose(...measure(event, canvas, w, h)); });
      canvas.addEventListener('keydown', event => pan(event, x, y, w, h, choose));
      function update(at) {
        const pixel = api.pixelAt(r, at);
        if (!pixel) {
          mark(-1, 0, w, h);
          value.textContent = 'Byte ' + hex(at) + ' is outside the pixel data.';
          return;
        }
        x = Math.floor(pixel.x / scale);
        y = Math.floor(pixel.y / scale);
        mark(x, y, w, h, Math.max(1, Math.ceil(pixel.k / scale)));
        value.textContent = 'Pixel (' + pixel.x + ', ' + pixel.y + ') · byte ' + hex(at);
      }
      return {panel, update};
    }

    return {map: structure, 'byte-map': byteMap, entropy, blocks, strings, ...(model.raster ? {pixels} : {})};
  };
})();
