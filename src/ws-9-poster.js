/* poster: Ange Albertini's file-format posters, embedded as AVIF in inert elements (tools/build.py) and decoded when they come into view.
   args: {title, about, items: [{id, title, group, about, src, w, h}], gallery}. One item is a figure; a gallery has a filter. Opening one gives a viewer with zoom. */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;
  const urls = new Map();
  function picture(id) {
    if (!urls.has(id)) { const b = window.__embedded('poster-' + id); urls.set(id, b ? URL.createObjectURL(new Blob([b], { type: 'image/avif' })) : null); }
    return urls.get(id);
  }
  const original = item => 'https://github.com/corkami/pics/blob/master/' + item.src.split('/').map(encodeURIComponent).join('/');
  const near = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    near.unobserve(e.target);
    const url = picture(e.target.dataset.id);
    if (url) e.target.src = url; else e.target.replaceWith(h('span', { class: 'po-gone', text: 'This copy of the book travels without the posters. Follow the link to the original.' }));
  }), { rootMargin: '500px' });
  function image(item) {
    const img = h('img', { alt: item.title + '. ' + item.about, width: item.w, height: item.h, decoding: 'async' });
    img.dataset.id = item.id;
    near.observe(img);
    return img;
  }
  function credit(item) {
    const p = h('p', { class: 'po-credit' });
    p.append('By Ange Albertini, CC BY 4.0. ', h('a', { href: original(item), target: '_blank', rel: 'noopener', text: 'Original' }));
    return p;
  }

  /** Full-screen viewer: wheel, pinch, drag, buttons and keys all move the same view. */
  function view(items, at, back) {
    let scale = 1, x = 0, y = 0;
    const img = h('img', { alt: '', draggable: 'false' }), stage = h('div', { class: 'po-stage', tabindex: '0', 'aria-label': 'Poster. Drag to move, plus and minus to zoom.' }, [img]), title = h('h4', {}), foot = h('div', { class: 'po-foot' }), bar = h('div', { class: 'po-bar' });
    const box = h('dialog', { class: 'po-view', 'aria-label': 'Poster viewer' }, [bar, stage, foot]);
    const put = () => { img.style.transform = `translate(${x}px,${y}px) scale(${scale})`; };
    const fit = () => { const r = stage.getBoundingClientRect(), it = items[at]; scale = Math.min(r.width / it.w, r.height / it.h, 1.4); if (it.h / it.w > 2.2) scale = Math.min(1.2, r.width / it.w); x = (r.width - it.w * scale) / 2; y = Math.max(0, (r.height - it.h * scale) / 2); put(); };
    const zoom = (f, cx, cy) => { const r = stage.getBoundingClientRect(), px = cx === undefined ? r.width / 2 : cx - r.left, py = cy === undefined ? r.height / 2 : cy - r.top, s = Math.min(6, Math.max(0.12, scale * f)); x = px - (px - x) * s / scale; y = py - (py - y) * s / scale; scale = s; put(); };
    function load() {
      const it = items[at];
      title.textContent = it.title; img.src = picture(it.id) || ''; img.width = it.w; img.height = it.h; img.alt = it.title + '. ' + it.about;
      foot.replaceChildren(h('p', { text: it.about }), credit(it));
      requestAnimationFrame(fit);
    }
    bar.append(title);
    if (items.length > 1) { V.button(bar, '← Previous', () => { at = (at + items.length - 1) % items.length; load(); }); V.button(bar, 'Next →', () => { at = (at + 1) % items.length; load(); }); }
    const less = V.button(bar, '−', () => zoom(0.7)), more = V.button(bar, '+', () => zoom(1.4)); less.setAttribute('aria-label', 'Zoom out'); more.setAttribute('aria-label', 'Zoom in');
    V.button(bar, 'Fit', fit); V.button(bar, 'Close', () => box.close(), true);
    const fingers = new Map();
    stage.addEventListener('pointerdown', e => { stage.setPointerCapture(e.pointerId); fingers.set(e.pointerId, [e.clientX, e.clientY]); });
    stage.addEventListener('pointermove', e => {
      const old = fingers.get(e.pointerId); if (!old) return;
      if (fingers.size === 1) { x += e.clientX - old[0]; y += e.clientY - old[1]; put(); }
      else { const other = [...fingers].find(([id]) => id !== e.pointerId)[1], d0 = Math.hypot(old[0] - other[0], old[1] - other[1]), d1 = Math.hypot(e.clientX - other[0], e.clientY - other[1]); if (d0) zoom(d1 / d0, (e.clientX + other[0]) / 2, (e.clientY + other[1]) / 2); }
      fingers.set(e.pointerId, [e.clientX, e.clientY]);
    });
    ['pointerup', 'pointercancel'].forEach(t => stage.addEventListener(t, e => fingers.delete(e.pointerId)));
    stage.addEventListener('wheel', e => { e.preventDefault(); if (e.ctrlKey || e.metaKey) zoom(Math.exp(-e.deltaY * 0.01), e.clientX, e.clientY); else { x -= e.deltaX; y -= e.deltaY; put(); } }, { passive: false });
    stage.addEventListener('dblclick', e => zoom(1.8, e.clientX, e.clientY));
    box.addEventListener('keydown', e => {
      const step = { ArrowLeft: [60, 0], ArrowRight: [-60, 0], ArrowUp: [0, 60], ArrowDown: [0, -60] }[e.key];
      if (step) { x += step[0]; y += step[1]; put(); e.preventDefault(); } else if (e.key === '+' || e.key === '=') zoom(1.25); else if (e.key === '-') zoom(0.8); else if (e.key === '0') fit(); else return;
      e.stopPropagation();
    });
    const size = new ResizeObserver(fit);
    const away = () => box.close();
    addEventListener('hashchange', away);
    box.addEventListener('close', () => { size.disconnect(); removeEventListener('hashchange', away); box.remove(); document.documentElement.classList.remove('po-lock'); if (back && back.isConnected) back.focus(); });
    document.body.append(box);
    document.documentElement.classList.add('po-lock');
    box.showModal(); load(); size.observe(stage); stage.focus();
  }

  W.poster = function (args) {
    const items = args.items;
    if (!args.gallery) {
      const it = items[0], open = h('button', { type: 'button', class: 'po-open', 'aria-label': 'Open the poster “' + it.title + '”' }, [image(it)]);
      open.addEventListener('click', () => view(items, 0, open));
      const fig = h('figure', { class: 'wg po-fig' + (it.h > it.w * 1.6 ? ' tall' : '') }, [h('h4', { text: args.title }), open]);
      const cap = h('figcaption', {}, [h('p', { class: 'sub', html: window.__core.inl(args.about) }), credit(it)]);
      fig.append(cap);
      return fig;
    }
    const root = V.card(args.title, args.about), groups = [...new Set(items.map(i => i.group))], row = h('div', { class: 'vz-row' }), count = h('p', { class: 'vz-note', role: 'status' }), grid = h('ul', { class: 'po-grid' });
    const find = h('input', { type: 'search', class: 'po-search', placeholder: 'Search: zip, sound, header …', 'aria-label': 'Search the posters' });
    let shown = items;
    const group = V.segments(row, 'Group', [['', 'All'], ...groups.map(g => [g, g])], '', show);
    root.append(row, find, count, grid);
    find.addEventListener('input', show);
    const tiles = items.map(it => { const b = h('button', { type: 'button', class: 'po-tile' }, [h('span', { class: 'po-thumb' }, [image(it)]), h('b', { text: it.title }), h('span', { class: 'po-about', text: it.about })]); b.addEventListener('click', () => view(shown, shown.indexOf(it), b)); const li = h('li', {}, [b]); grid.append(li); return li; });
    function show() {
      const q = find.value.trim().toLowerCase();
      shown = items.filter((it, i) => { const ok = (!group.value || it.group === group.value) && (!q || (it.title + ' ' + it.about + ' ' + it.group).toLowerCase().includes(q)); tiles[i].hidden = !ok; return ok; });
      count.textContent = shown.length + ' of ' + items.length + ' posters';
    }
    show();
    root.append(credit({ src: 'README.md' }));
    return root;
  };
})();
