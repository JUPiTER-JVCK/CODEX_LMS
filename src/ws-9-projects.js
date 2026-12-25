/* projfinder: every project in the book, collected from the chapters themselves, with filters and the reader's own progress.
   args {title, about, part: the ID of a part that is chosen at the start}, all optional.
   shot: a screenshot of a finished project, args {src (data URI), w, h, alt, caption}. */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;
  const LEVEL = { basics: 'First steps', core: 'Basics', intermediate: 'Intermediate', advanced: 'Advanced' }, ORDER = Object.keys(LEVEL);
  function all() {
    const book = window.__BOOK, parts = new Map(window.__PARTS), out = [];
    book.chapters.forEach(c => (function walk(blocks) {
      (blocks || []).forEach(b => {
        if (b.t === 'project') out.push({ id: b.id, title: b.title, level: b.level, time: +b.time || 0, skills: b.skills || [], chapter: c.id, from: c.title, part: c.part, partName: parts.get(c.part), section: c.section || '', steps: b.blocks.filter(x => x.t === 'h' && x.level === 3).length });
        else if (b.blocks) walk(b.blocks);
      });
    })(c.blocks));
    return out;
  }
  window.__projects = all;
  const plain = t => t.replace(/`/g, '');

  W.projfinder = function (a) {
    const root = V.card(a.title || 'Find a project', a.about || 'Every project in this book, large and small. Ticks you have set count as progress.');
    const list = all(), done = (window.__core.S || {}).done || {}, top = h('div', { class: 'vz-row' }), row = h('div', { class: 'vz-row' });
    const progress = p => Array.from({ length: p.steps }, (_, i) => p.id + '#' + i).filter(k => done[k]).length;
    root.append(top, row);
    const used = [...new Map(list.map(p => [p.part, p.partName]))];
    const part = V.select(top, 'Part', [['', 'All parts'], ...used], show, used.some(([id]) => id === a.part) ? a.part : '');
    const level = V.select(top, 'Level', [['', 'Any'], ...ORDER.map(k => [k, LEVEL[k]])], show, '');
    const text = h('input', { type: 'search', placeholder: 'python, dns, backup …', 'aria-label': 'Search titles and skills' });
    top.append(h('label', {}, [h('span', { text: 'Search' }), text]));
    text.addEventListener('input', show);
    const most = Math.max(...list.map(p => p.time)), time = V.slider(row, 'At most', { min: 20, max: most, step: 5, value: most, format: v => v >= 60 ? (v / 60).toFixed(1).replace('.0', '') + ' h' : v + ' min' }, show);
    const big = V.check(row, 'only the large ones', false, show), fresh = V.check(row, 'hide finished', false, show);
    V.button(row, 'Surprise me', () => { const f = filtered(); if (f.length) { const p = f[Math.floor(Math.random() * f.length)]; out.replaceChildren(card(p)); say.textContent = 'How about this one?'; } });
    const say = h('p', { class: 'vz-note', role: 'status' }), out = h('div', { class: 'pf-list' }), more = h('div', { class: 'vz-row' });
    root.append(say, out, more);
    let shown = 12;
    function filtered() {
      const q = text.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
      return list.filter(p => (!part.value || p.part === part.value) && (!level.value || p.level === level.value) && p.time <= time.value && (!big.checked || p.part === 'field' || p.part === 'proj') &&
        (!fresh.checked || !p.steps || progress(p) < p.steps) && q.every(w => (p.title + ' ' + p.from + ' ' + p.skills.join(' ')).toLowerCase().includes(w)));
    }
    function card(p) {
      const n = progress(p), el = h('a', { class: 'pf-card dom-' + p.part, href: '#' + p.chapter + '/' + p.id }, [
        h('span', { class: 'pf-part', text: p.partName + (p.section ? ' · ' + p.section : '') }), h('strong', { text: plain(p.title) }),
        h('span', { class: 'pf-from', text: 'in: ' + plain(p.from) }),
        h('span', { class: 'pf-meta', text: (LEVEL[p.level] || p.level) + ' · ' + p.time + ' min' + (p.steps ? ' · ' + (n ? n + ' of ' : '') + p.steps + ' steps' : '') }),
        h('span', { class: 'pf-skills', text: p.skills.slice(0, 4).join(', ') })]);
      if (n) { const bar = h('i', { class: 'pf-bar' }); bar.style.setProperty('--p', Math.round(n / p.steps * 100) + '%'); el.append(bar); }
      return el;
    }
    function show(keep) {
      if (keep !== true) shown = 12;
      const f = filtered();
      say.textContent = f.length + ' of ' + list.length + ' projects' + (f.length ? ', together about ' + Math.round(f.reduce((s, p) => s + p.time, 0) / 60) + ' hours' : '. Loosen a filter.');
      out.replaceChildren(...f.slice(0, shown).map(card));
      more.replaceChildren();
      if (f.length > shown) V.button(more, 'Show ' + Math.min(24, f.length - shown) + ' more', () => { shown += 24; show(true); });
    }
    show();
    return root;
  };

  W.shot = a => h('figure', { class: 'pf-shot' }, [h('img', { src: a.src, width: a.w, height: a.h, alt: a.alt, loading: 'lazy' }), h('figcaption', { html: window.__core.inl(a.caption || a.alt) })]);
})();

/* fileposter: runs poster.py from the project's own files in the page's Python and shows the poster it draws.
   args {project, samples: [names], code: 'poster.py'}. A file of the reader's own never leaves the page. */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets, MOST = 1 << 20;
  const base64 = u => { let s = ''; for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000)); return btoa(s); };
  W.fileposter = function (a, ch) {
    const root = V.card(a.title || 'Draw a file', a.about || 'This is `poster.py`, running in the page. Choose a sample or a file of your own: PNG, GIF, WAV, ZIP (also DOCX, XLSX, JAR) or a Linux program. It stays in your browser.');
    return window.__itpui.withFiles(root, ch, a.project, files => {
      const text = new TextDecoder().decode(files[a.code]).replace('if __name__ == "__main__":', 'if False:');
      const row = h('div', { class: 'vz-row' }), say = h('p', { class: 'vz-note', role: 'status' }), out = h('div', { class: 'fp-out' });
      const names = a.samples, pick = V.select(row, 'Sample', names.map(n => [n, n.replace(/^.*\//, '')]), v => draw(v.replace(/^.*\//, ''), files[v]));
      const own = h('input', { type: 'file' });
      row.append(h('label', {}, [h('span', { text: 'Your own file' }), own]));
      const theme = V.check(row, 'dark paper', false, () => last && draw(...last));
      const start = V.button(row, 'Draw', () => { draw(pick.value.replace(/^.*\//, ''), files[pick.value]); }, true);
      const save = V.button(row, 'Save as SVG', () => svg && window.__itpui.save(last[0] + '.svg', new Blob([svg], { type: 'image/svg+xml' })));
      root.append(row, say, out);
      let last = null, svg = '', url = '', turn = 0;
      window.__onLeave(() => url && URL.revokeObjectURL(url));
      async function draw(name, bytes) {
        const mine = ++turn;
        last = [name, bytes];
        say.textContent = window.__py.state() === 'ready' ? 'Drawing …' : 'Starting Python in the page, a few seconds the first time …';
        const r = await window.__py.run(text + '\nimport base64\nprint(draw(base64.b64decode(input()), input(), ' + (theme.checked ? 'True' : 'False') + '))\n', base64(bytes) + '\n' + name.replace(/[\r\n]/g, ' '));
        if (mine !== turn) return;
        if (r.status !== 'ok') { say.textContent = 'It did not work: ' + r.msg; return; }
        svg = r.out.trim();
        if (url) URL.revokeObjectURL(url);
        url = URL.createObjectURL(new Blob([svg], { type: 'image/svg+xml' }));
        out.replaceChildren(h('img', { src: url, alt: 'Poster of ' + name }));
        say.textContent = name + ', ' + bytes.length.toLocaleString('en') + ' bytes.' + (svg.includes('>After the end<') ? ' Something stands behind the end of this file.' : '');
      }
      own.addEventListener('change', async () => {
        const f = own.files[0];
        if (!f) return;
        if (f.size > MOST) { say.textContent = 'That is a large file. Only its first megabyte is read, so the end will be missing.'; await new Promise(r => setTimeout(r, 1200)); }
        draw(f.name, new Uint8Array(await f.slice(0, MOST).arrayBuffer()));
      });
      say.textContent = 'Press “Draw”.';
      if (window.__py.state() === 'ready') start.click();
      save.title = 'Saves the poster';
    });
  };
})();
