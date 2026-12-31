/* File-anatomy shelves. Packs are shared across shelves and opened as needed. */
(() => {
  'use strict';

  const PAGE = 256;
  const LIMIT = 16 * 1024 * 1024;
  const FIELD_PAGE = 24;
  const KINDS = {
    sig: 'Signature', hdr: 'Header', len: 'Size', dat: 'Data',
    chk: 'Checksum', str: 'Text', gap: 'Unmapped',
  };
  const IMHEX = 'https://github.com/WerWolv/ImHex-Patterns/blob/ec891826aaacb0d5210d12301632a5d96695d264/';
  const phone = matchMedia('(max-width: 600px)');
  const narrow = matchMedia('(max-width: 700px)');
  const hex = n => '0x' + n.toString(16).toUpperCase();
  const hexByte = n => n.toString(16).padStart(2, '0').toUpperCase();
  const count = (n, name) => n.toLocaleString('en-GB') + ' ' + name + (n === 1 ? '' : 's');
  const widgets = window.__widgets = window.__widgets || {};
  const visited = new Map();
  let bundle, imhex, imhexData, pending;

  function el(tag, cls = '', ...children) {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    node.append(...children);
    return node;
  }

  function button(label, action, cls = 'btn sec') {
    const node = el('button', cls, label);
    node.type = 'button';
    node.addEventListener('click', action);
    return node;
  }

  function pressed(node, active) {
    node.setAttribute('aria-pressed', String(active));
  }

  function external(label, url) {
    const link = el('a', '', label);
    link.href = url;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    return link;
  }

  function details(title, ...children) {
    return el('details', '', el('summary', '', title), ...children);
  }

  function download(name, data, type = 'application/octet-stream') {
    const url = URL.createObjectURL(new Blob([data], {type}));
    const link = el('a');
    link.href = url;
    link.download = name;
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  function sampleBytes(sample) {
    return Uint8Array.from(atob(sample.b64), c => c.charCodeAt(0));
  }

  function packs() {
    if (!('DecompressionStream' in window)) {
      return Promise.reject(new Error('This browser cannot unpack the sheets. Open the book in a newer browser.'));
    }
    return bundle ??= Promise.all([window.__pack('sheets'), window.__pack('sheets-data')]).then(([script, data]) => {
      const node = el('script', '', script);
      document.head.append(node);
      node.remove();
      if (!window.__anatomy) throw new Error('The file parser could not start.');
      return JSON.parse(data);
    });
  }

  function shelfFor(id) {
    for (const chapter of window.__BOOK.chapters) {
      for (const block of chapter.blocks) {
        if (block.name === 'anatomy' && block.args.groups.some(([, formats]) => formats.some(f => f.id === id))) {
          return block.args.id;
        }
      }
    }
    return null;
  }

  window.__anatomyOpen = id => {
    const place = shelfFor(id);
    if (!place) return false;
    const card = document.querySelector('.an-shelf[data-shelf="' + CSS.escape(place) + '"]');
    if (card) {
      card.openSheet(id, {jump: true});
    } else {
      pending = {place, id};
      location.hash = place.replace('#', '/');
    }
    return true;
  };

  // The vendored articles use headings, lists, tables and fenced code.
  // Build those elements and inline markup without interpreting any source HTML.
  function inline(parent, text, openArticle) {
    const tokens = /``\s?(.+?)\s?``|`([^`]+)`|\[([^\]]+)\]\(([^)]+)\)|\*\*([^*]+)\*\*|\*([^*]+)\*/g;
    let end = 0;
    for (const token of text.matchAll(tokens)) {
      const [raw, dcode, code, label, url, strong, em] = token;
      parent.append(text.slice(end, token.index));
      end = token.index + raw.length;
      if (dcode !== undefined) parent.append(el('code', '', dcode));
      else if (code !== undefined) parent.append(el('code', '', code));
      else if (strong !== undefined) inline(parent.appendChild(el('strong')), strong, openArticle);
      else if (em !== undefined) inline(parent.appendChild(el('em')), em, openArticle);
      else if (/^https?:\/\//i.test(url)) parent.append(inline(external('', url), label, openArticle));
      else if (url.startsWith('#')) {
        const link = el('a');
        link.href = url;
        parent.append(inline(link, label, openArticle));
      } else if (url.startsWith('anatomy-article:') && openArticle) {
        parent.append(inline(button('', () => openArticle(url.slice(16)), 'an-text-button'), label, openArticle));
      } else if (url.startsWith('anatomy:') && shelfFor(url.slice(8))) {
        parent.append(inline(button('', () => window.__anatomyOpen(url.slice(8)), 'an-text-button'), label, openArticle));
      } else inline(parent, label, openArticle);
    }
    parent.append(text.slice(end));
    return parent;
  }

  function article(text, openArticle) {
    const body = el('div', 'an-article');
    const lines = text.trim().split('\n');
    const bullet = /^\s*([-*]|\d+\.)\s+(.+)/;
    const heading = /^(#{1,6})\s+(.+)/;
    const tableRule = /^\|[\s:|-]+\|\s*$/;

    function tableRow(line, tag) {
      const row = el('tr');
      for (const cell of line.trim().slice(1, -1).split('|')) {
        const node = inline(el(tag), cell.trim(), openArticle);
        if (tag === 'th') node.scope = 'col';
        row.append(node);
      }
      return row;
    }

    for (let i = 0; i < lines.length;) {
      const line = lines[i++];
      if (!line.trim()) continue;
      const head = heading.exec(line);
      const item = bullet.exec(line);
      if (line.startsWith('```')) {
        const code = [];
        while (i < lines.length && !lines[i].startsWith('```')) code.push(lines[i++]);
        i++;
        body.append(el('pre', '', el('code', '', code.join('\n'))));
      } else if (head) {
        body.append(inline(el('h' + Math.min(6, head[1].length + 2)), head[2], openArticle));
      } else if (line.startsWith('|') && tableRule.test(lines[i] ?? '')) {
        i++;
        const rows = el('tbody');
        while (lines[i]?.startsWith('|')) rows.append(tableRow(lines[i++], 'td'));
        body.append(el('div', 'tw', el('table', '', el('thead', '', tableRow(line, 'th')), rows)));
      } else if (item) {
        const list = el(/\d/.test(item[1]) ? 'ol' : 'ul');
        list.append(inline(el('li'), item[2], openArticle));
        while (bullet.test(lines[i] ?? '') && /\d/.test(bullet.exec(lines[i])[1]) === (list.tagName === 'OL')) {
          list.append(inline(el('li'), bullet.exec(lines[i++])[2], openArticle));
        }
        body.append(list);
      } else if (line.startsWith('> ')) {
        const quote = [line.slice(2)];
        while (lines[i]?.startsWith('>')) quote.push(lines[i++].replace(/^>\s?/, ''));
        body.append(inline(el('blockquote'), quote.join(' '), openArticle));
      } else if (!/^\s*(?:---+|\*\*\*+)\s*$/.test(line)) {
        const prose = [line];
        while (lines[i]?.trim() && !heading.test(lines[i]) && !bullet.test(lines[i]) && !/^[|>`]/.test(lines[i])) prose.push(lines[i++]);
        body.append(inline(el('p'), prose.join(' '), openArticle));
      }
    }
    return body;
  }

  function pattern(title, name, load, print) {
    const body = el('div', 'an-pattern');
    const section = details(title, body);
    section.className = 'an-pattern-item';
    let loaded = false;
    function render(result) {
      const code = el('pre', 'an-pattern-code', el('code', '', result.text));
      const save = button('Download ' + name, () => download(name, result.text, 'text/plain'));
      if (result.source) {
        const licenceText = el('pre', 'an-licence', result.fullLicence);
        licenceText.hidden = true;
        const toggle = button('Full licence text', () => {
          licenceText.hidden = !licenceText.hidden;
          toggle.setAttribute('aria-expanded', String(!licenceText.hidden));
        });
        toggle.setAttribute('aria-expanded', 'false');
        body.replaceChildren(el('p', '', external('Pattern source', result.source), ' · ' + result.licence),
          el('div', 'an-controls', save, toggle), licenceText, code);
      } else body.replaceChildren(save, code);
    }
    section.preparePrint = () => {
      if (loaded) return;
      const result = print();
      if (result?.text !== undefined) {
        loaded = true;
        render(result);
      } else if (result?.source) body.replaceChildren(external('Pattern source', result.source));
    };
    section.addEventListener('toggle', async () => {
      if (!section.open || loaded || section.closest('.an-printing')) return;
      loaded = true;
      body.textContent = 'Opening pattern…';
      try {
        render(await load());
      } catch (error) {
        body.textContent = 'The pattern is unavailable. ' + error.message;
      }
    });
    return section;
  }

  function imhexPattern(path) {
    const source = IMHEX + path.split('/').map(encodeURIComponent).join('/');
    const read = () => {
      const text = imhexData?.files[path];
      const declared = text?.match(/SPDX-License-Identifier:\s*([^\r\n*]+)/)?.[1].trim();
      return {
        text, source, licence: declared || 'GPL-2.0 unless stated in the file', fullLicence: imhexData?.licence,
      };
    };
    return pattern('ImHex · ' + path, path.split('/').pop(), async () => {
      imhex ??= window.__pack('sheets-imhex').then(text => { imhexData = JSON.parse(text); });
      await imhex;
      const result = read();
      if (result.text === undefined) throw new Error('This copy has no file at ' + path + '.');
      return result;
    }, read);
  }

  function reference(format, catalogue, shelfId) {
    const root = el('div', 'an-reference');
    const reading = details('Reading · ' + format.articles.length);
    const articleViews = new Map();

    function renderReading(slug, container) {
      const text = catalogue.articles[slug].replace(/\[([^\]]+)\]\(anatomy-article:([\w-]+)\)/g,
        (link, label, target) => catalogue.articles[target] ? link : label);
      container.replaceChildren(article(text, target => {
        const known = articleViews.get(target);
        if (known) {
          reading.open = true;
          known.open = true;
          known.preparePrint();
          known.scrollIntoView({block: 'nearest'});
        } else if (catalogue.articles[target]) {
          for (const box of articleViews.values()) {
            if (box.contains(container)) {
              renderReading(target, container);
              container.scrollIntoView({block: 'nearest'});
              break;
            }
          }
        }
      }));
    }

    for (const item of format.articles) {
      const body = el('div');
      const entry = details(item.title, body);
      entry.className = 'an-reading-article';
      articleViews.set(item.slug, entry);
      entry.preparePrint = () => { if (!body.hasChildNodes()) renderReading(item.slug, body); };
      entry.addEventListener('toggle', () => { if (entry.open) entry.preparePrint(); });
      reading.append(entry);
    }
    if (format.articles.length) {
      const first = articleViews.get(format.articles[0].slug);
      first.open = true;
      reading.addEventListener('toggle', () => { if (reading.open && first.open) first.preparePrint(); });
      root.append(reading);
    }

    const spec = el('div', 'an-spec', inline(el('p'), format.summary));
    for (const line of format.spec.intro) spec.append(inline(el('p'), line));
    for (const [label, lines] of [['What the map shows', format.spec.mapped], ['Limits', format.spec.limits]]) {
      if (lines.length) spec.append(el('h5', '', label), el('ul', '', ...lines.map(line => inline(el('li'), line))));
    }
    if (format.spec.links.length) {
      spec.append(el('ul', '', ...format.spec.links.map(([label, url]) => el('li', '', inline(external('', url), label)))));
    }
    const faq = el('dl', 'an-faq');
    for (const {q, a} of format.faq) faq.append(inline(el('dt'), q), inline(el('dd'), a));
    const downloads = el('ul', 'an-downloads');
    for (const sample of format.samples) {
      const name = sample.file.split('/').pop();
      const action = button('Download ' + name, () => download(name, sampleBytes(sample), format.mime));
      downloads.append(el('li', '', el('div', '', el('strong', '', sample.label), ' · ' + count(sample.bytes, 'byte'),
        sample.note ? inline(el('p'), sample.note) : ''), action));
    }
    const samples = details('Samples to download · ' + format.samples.length, downloads);
    if (format.category === 'executables' || shelfId === 'file-reference#programs') samples.insertBefore(el('p', '', 'Read it, do not run it.'), downloads);
    const patterns = details('Patterns');
    for (const [name, text] of (format.patterns ?? [])) {
      const read = () => ({text});
      patterns.append(pattern(name, name, read, read));
    }
    for (const path of format.imhex) patterns.append(imhexPattern(path));
    const links = el('ul', 'an-web-references', ...format.links.map(([label, url, site]) =>
      el('li', '', external(label, url), el('span', 'an-site', ' · ' + site))));
    root.append(details('Structure, specification and limits', spec), details('Questions and answers · ' + format.faq.length, faq), samples);
    if (patterns.childElementCount > 1) root.append(patterns);
    root.append(details('Web references · ' + format.links.length + ' (need the internet)', links));
    return root;
  }

  // All views use the same selected field and byte offset. Render only the active tab.
  function viewer(name, parsed, fileName) {
    const {model, bytes, faults} = parsed;
    const {fields, groups} = model;
    const api = window.__anatomy;
    const steps = model.tour ?? [];
    let selected = -1, byte = -1, start = 0, step = 0, hasStep = true, view = 'bytes', fieldPage = 0;
    const body = el('div', 'an-viewer');
    const regions = el('div', 'an-ribbon');
    regions.setAttribute('aria-label', 'File regions');
    regions.setAttribute('role', 'group');
    const inspector = el('div', 'an-inspector');
    const workspace = el('div', 'an-workspace');
    const grid = el('div', 'an-byte-grid');
    grid.setAttribute('role', 'group');
    grid.setAttribute('aria-label', 'File bytes');
    const tabs = el('div', 'an-controls an-tabs');
    const tabButtons = new Map();
    const views = new Map();
    const artists = window.__anatomyViews(name, model, bytes, at => select(api.fieldAt(model, at), at),
      {el, button, pressed, hex, count});
    const modes = [
      ['bytes', 'Bytes'], ['map', 'Structure map'], ['byte-map', 'Byte map'], ['entropy', 'Entropy graph'],
      ['blocks', 'Block sizes'], ['strings', 'Strings'], ...(model.raster ? [['pixels', 'Pixels']] : []),
      ['fields', 'Fields'],
    ];
    for (const [key, label] of modes) {
      const tab = button(label, () => show(key));
      tabButtons.set(key, tab);
      tabs.append(tab);
    }
    const offset = el('input');
    offset.type = 'text';
    offset.spellcheck = false;
    offset.autocomplete = 'off';
    offset.setAttribute('aria-label', 'Go to byte');
    const range = el('span', 'an-offset');
    const previous = button('←', () => turnPage(-1));
    const next = button('→', () => turnPage(1));
    previous.setAttribute('aria-label', 'Previous bytes');
    next.setAttribute('aria-label', 'Next bytes');
    const jump = el('form', 'an-controls an-jump', el('label', '', 'Go to ', offset), button('Go', go));
    jump.addEventListener('submit', event => {
      event.preventDefault();
      go();
    });
    const pager = el('div', 'an-controls an-pager', previous, range, next, jump);
    const gridView = el('div', 'an-grid-view', grid, pager);
    const search = el('input');
    search.type = 'search';
    search.placeholder = 'Find a field…';
    search.setAttribute('aria-label', 'Find a field');
    const rows = el('div', 'an-field-results');
    const fieldRange = el('span');
    const previousFields = button('Previous fields', () => { fieldPage--; drawFields(); });
    const nextFields = button('Next fields', () => { fieldPage++; drawFields(); });
    const fieldPager = el('div', 'an-controls an-field-pager', previousFields, fieldRange, nextFields);
    const list = el('div', 'an-field-list', search, rows, fieldPager);
    search.addEventListener('input', () => { fieldPage = 0; drawFields(); });
    const surface = el('div', 'an-view-surface', gridView);
    const display = el('div', 'an-display', tabs, surface);
    const inspectorColumn = el('div', 'an-inspector-column', inspector);
    workspace.append(display, inspectorColumn);

    const position = el('span', 'an-tour-position');
    const message = button('', () => tourStep(step), 'an-tour-say');
    const back = button('← Back', () => tourStep(step - 1));
    back.setAttribute('aria-label', 'Previous step');
    const forward = button('Next →', () => tourStep(step + 1));
    forward.setAttribute('aria-label', 'Next step');
    const tour = el('div', 'an-tour', el('div', 'an-controls an-tour-controls', back, position, forward), message);
    const legend = el('ul', 'an-legend', ...Object.entries(KINDS).map(([key, label]) => el('li', 'an-kind k-' + key, label)));
    const diagnostics = el('div', 'an-diagnostics');
    if (model.raw) diagnostics.append(el('p', '', 'Showing raw bytes. Best guess: ' + model.fmt + '.'));
    if (model.note) diagnostics.append(el('p', '', model.note));
    if (model.err && !model.raw) diagnostics.append(el('p', '', model.err));
    if (!model.raw && faults.findings.length) {
      const findings = el('ul');
      for (const finding of faults.findings) {
        const info = finding.f >= 0
          ? button(finding.title, () => select(finding.f), 'an-text-button')
          : el('strong', '', finding.title);
        findings.append(el('li', '', info, ' · ' + finding.detail));
      }
      const issue = faults.findings.some(finding => finding.level !== 'info');
      const summary = details(faults.summary, findings);
      summary.open = issue && Boolean(fileName);
      diagnostics.append(summary);
    }

    function groupButtons() {
      const current = fields[selected]?.gi ?? 0;
      const first = Math.floor(current / 100) * 100;
      if (regions.dataset.first !== String(first)) {
        regions.dataset.first = first;
        regions.replaceChildren(...groups.slice(first, first + 100).map((group, index) => {
          const node = button(group.name, () => select(group.fs[0], group.o), 'an-region');
          const groupIndex = index + first;
          node.dataset.group = groupIndex;
          node.classList.add('k-' + ['sig', 'len', 'str', 'chk', 'hdr'][groupIndex % 5]);
          node.title = group.name + ' · ' + hex(group.o) + ' · ' + count(group.n, 'byte');
          return node;
        }));
      }
      for (const node of regions.children) pressed(node, selected >= 0 && +node.dataset.group === current);
      regions.hidden = !groups.length;
    }

    function turnPage(delta) {
      start = Math.min(Math.floor((bytes.length - 1) / PAGE) * PAGE, Math.max(0, start + delta * PAGE));
      drawGrid();
      if (delta < 0 && previous.disabled && !next.disabled) next.focus();
      if (delta > 0 && next.disabled && !previous.disabled) previous.focus();
    }

    function go() {
      const value = offset.value.trim();
      const at = /^(?:0x[\da-f]+|\d+)$/i.test(value) ? Number(value) : -1;
      if (at < 0 || at >= bytes.length) {
        offset.setCustomValidity('Enter an offset from 0 to ' + (bytes.length - 1) + '.');
        offset.reportValidity();
        return;
      }
      offset.setCustomValidity('');
      select(api.fieldAt(model, at), at);
      grid.querySelector('[data-offset="' + at + '"]')?.focus();
    }
    offset.addEventListener('input', () => offset.setCustomValidity(''));

    function drawGrid(focus = null) {
      const end = Math.min(start + PAGE, bytes.length);
      const columns = phone.matches ? 8 : 16;
      const tabOffset = byte >= start && byte < end ? byte : start;
      const output = document.createDocumentFragment();
      for (let at = start; at < end; at += columns) {
        const line = el('div', 'an-byte-row', el('span', 'an-address', at.toString(16).toUpperCase().padStart(4, '0')));
        const ascii = [];
        for (let i = at; i < Math.min(at + columns, end); i++) {
          const index = api.fieldAt(model, i);
          const field = fields[index];
          const cell = button(hexByte(bytes[i]), () => select(index, i, true), 'an-byte k-' + (field?.k ?? 'gap'));
          cell.dataset.offset = i;
          cell.tabIndex = i === tabOffset ? 0 : -1;
          cell.setAttribute('aria-label', hex(i) + ': ' + hexByte(bytes[i]) + ' · ' + (field?.name ?? KINDS.gap));
          pressed(cell, selected >= 0 && selected === index);
          line.append(cell);
          ascii.push(bytes[i] >= 32 && bytes[i] < 127 ? String.fromCharCode(bytes[i]) : '·');
        }
        const text = el('span', 'an-ascii', ascii.join(''));
        text.setAttribute('aria-hidden', 'true');
        line.append(text);
        output.append(line);
      }
      grid.replaceChildren(output);
      range.textContent = hex(start) + ' – ' + hex(end - 1);
      previous.disabled = start === 0;
      next.disabled = end === bytes.length;
      if (focus !== null) grid.querySelector('[data-offset="' + focus + '"]')?.focus({preventScroll: true});
    }

    grid.addEventListener('keydown', event => {
      const cell = event.target.closest('.an-byte');
      if (!cell) return;
      const columns = phone.matches ? 8 : 16;
      const moves = {ArrowLeft: -1, ArrowRight: 1, ArrowUp: -columns, ArrowDown: columns, PageUp: -PAGE, PageDown: PAGE};
      if (!Object.hasOwn(moves, event.key)) return;
      event.preventDefault();
      const at = Math.min(bytes.length - 1, Math.max(0, +cell.dataset.offset + moves[event.key]));
      select(api.fieldAt(model, at), at, true);
      grid.querySelector('[data-offset="' + at + '"]')?.scrollIntoView({block: 'nearest'});
    });

    function drawFields(focus = false) {
      const query = search.value.trim();
      const matches = query ? api.findFields(model, query) : fields;
      const first = fieldPage * FIELD_PAGE;
      const focused = focus ? document.activeElement?.dataset.field : undefined;
      const buttons = matches.slice(first, first + FIELD_PAGE).map((entry, i) => {
        const index = query ? entry : first + i;
        const field = fields[index];
        const node = button('', () => select(index), 'an-field');
        node.dataset.field = index;
        node.append(el('code', '', hex(field.o)), el('span', '', field.name), el('span', 'an-field-value', field.val));
        pressed(node, selected === index);
        return node;
      });
      rows.replaceChildren(...(buttons.length ? buttons : [el('p', '', 'No fields match.')]));
      fieldRange.textContent = count(matches.length, 'field') + (matches.length > FIELD_PAGE ? ' · ' + (first + 1) + '–' + Math.min(matches.length, first + FIELD_PAGE) : '');
      fieldPager.hidden = matches.length <= FIELD_PAGE;
      previousFields.disabled = fieldPage === 0;
      nextFields.disabled = first + FIELD_PAGE >= matches.length;
      if (focused !== undefined) rows.querySelector('[data-field="' + focused + '"]')?.focus({preventScroll: true});
    }

    function drawInspector() {
      const field = fields[selected];
      if (!field) {
        inspector.replaceChildren(el('h5', '', 'Inspector'), el('p', 'an-subtle', 'Select a byte or region to read its field.'));
        return;
      }
      const value = bytes.subarray(field.o, field.o + field.n);
      const preview = Array.from(value.subarray(0, 24), hexByte).join(' ') + (value.length > 24 ? ' …' : '');
      inspector.replaceChildren(el('p', 'an-kind k-' + field.k, KINDS[field.k]), el('h5', '', field.name),
        el('p', 'an-meta', count(field.n, 'byte') + ' at ' + hex(field.o) + ' · ' + field.o),
        el('p', 'an-value', field.val), el('code', 'an-preview', preview));
      if (field.desc) inspector.append(el('p', '', field.desc));
      if (field.bad || field.cut !== undefined) {
        inspector.append(el('p', 'an-warning', field.bad === 'eof' || field.cut !== undefined
          ? 'This field is cut short.' : 'The parser flagged this field. See the file findings for details.'));
      }
      if (api.hasBits(field)) {
        const bits = el('div', 'an-bits');
        bits.innerHTML = api.bitfield(field, value, value, 'en');
        // The reference shows the stored bits. It never edits a sample or opened file.
        for (const bit of bits.querySelectorAll('button[data-at]')) {
          const shown = el('span', bit.className, bit.textContent);
          shown.title = bit.getAttribute('aria-label');
          bit.replaceWith(shown);
        }
        bits.querySelector('.bf > .note')?.remove();
        bits.querySelector('.bfg')?.setAttribute('aria-label', 'Stored bits, most significant on the left');
        inspector.append(details('Bits', bits));
      }
      const numbers = api.readings(value, 'en');
      if (numbers.length) inspector.append(details('As a number', el('dl', 'an-numbers',
        ...numbers.flatMap(([label, value]) => [el('dt', '', label), el('dd', '', value)]))));
    }

    function select(index, at = fields[index]?.o, focusByte = false, fromTour = false) {
      if (!fields[index]) return;
      selected = index;
      byte = at;
      start = Math.floor(byte / PAGE) * PAGE;
      offset.value = hex(byte);
      if (steps.length && !fromTour) {
        const matching = steps.findIndex(part => part.o <= byte && byte < part.o + part.n);
        hasStep = matching >= 0;
        if (hasStep) step = matching;
        updateTour();
      }
      groupButtons();
      drawInspector();
      if (view === 'bytes') drawGrid(focusByte ? byte : null);
      else views.get(view)?.update(byte, selected);
      if (!list.hidden) {
        if (!search.value.trim() && !rows.contains(document.activeElement)) fieldPage = Math.floor(selected / FIELD_PAGE);
        drawFields(true);
      }
    }

    function show(nextView) {
      view = nextView;
      for (const [key, tab] of tabButtons) pressed(tab, view === key);
      gridView.hidden = view !== 'bytes';
      for (const entry of views.values()) entry.panel.hidden = true;
      if (view === 'bytes') drawGrid();
      else if (view !== 'fields') {
        if (!views.has(view)) {
          const entry = artists[view]();
          views.set(view, entry);
          surface.append(entry.panel);
        }
        const entry = views.get(view);
        entry.panel.hidden = false;
        entry.update(byte, selected);
        entry.open?.();
        entry.resize?.();
      }
      layoutFields();
    }

    function layoutFields() {
      tabButtons.get('fields').hidden = !narrow.matches;
      if (!narrow.matches && view === 'fields') {
        show('bytes');
        return;
      }
      const host = narrow.matches ? surface : inspectorColumn;
      if (list.parentElement !== host) host.append(list);
      list.hidden = narrow.matches && view !== 'fields';
      if (!list.hidden) {
        if (!search.value.trim() && !rows.contains(document.activeElement)) {
          fieldPage = Math.max(0, Math.floor(selected / FIELD_PAGE));
        }
        drawFields(true);
      }
    }

    function updateTour() {
      position.textContent = hasStep ? 'Step ' + (step + 1) + ' of ' + steps.length : 'Outside the tour';
      message.textContent = hasStep ? steps[step].say : 'Resume at step ' + (step + 1) + '.';
      back.disabled = step === 0;
      forward.disabled = step === steps.length - 1;
    }

    function tourStep(index) {
      step = index;
      hasStep = true;
      updateTour();
      select(api.fieldAt(model, steps[step].o), steps[step].o, false, true);
      if (document.activeElement === document.body) message.focus({preventScroll: true});
    }

    if (steps.length) {
      step = 0;
      hasStep = true;
      updateTour();
      const firstAt = steps[0].o;
      const firstField = api.fieldAt(model, firstAt);
      select(firstField >= 0 ? firstField : 0, firstAt, false, true);
    } else {
      select(0);
    }
    show('bytes');
    body.append(el('p', 'an-file-summary', [fileName || name, model.fmt, count(bytes.length, 'byte'),
      count(fields.length, 'field'), count(groups.length, 'region')].join(' · ')),
    diagnostics, regions, ...(steps.length ? [tour] : []), workspace, legend);
    body.resizeLayout = () => {
      if (view === 'bytes') drawGrid();
      layoutFields();
      views.get(view)?.resize?.();
    };
    return body;
  }

  for (const breakpoint of [phone, narrow]) {
    breakpoint.addEventListener('change', () => {
      for (const view of document.querySelectorAll('.an-viewer')) view.resizeLayout();
    });
  }

  widgets.anatomy = args => {
    const options = args.groups.flatMap(([, formats]) => formats);
    const root = el('section', 'wg an-shelf');
    root.dataset.shelf = args.id;
    const card = el('div', 'an-card');
    const title = el('h4', '', args.title);
    title.id = 'an-' + args.id.replace('#', '-');
    root.setAttribute('aria-labelledby', title.id);
    const dialog = el('dialog', 'an-dialog');
    dialog.setAttribute('aria-labelledby', title.id);
    const expand = button('Expand', () => {
      if (dialog.open) dialog.close();
      else {
        dialog.append(card);
        dialog.showModal();
        expand.textContent = 'Close';
        expand.focus();
      }
    });
    dialog.addEventListener('close', () => {
      root.prepend(card);
      expand.textContent = 'Expand';
      expand.focus();
    });
    const choices = el('div', 'an-choices');
    const pickers = new Map();
    for (const [group, formats] of args.groups) {
      const row = el('div', 'an-choice-row', el('strong', '', group));
      for (const option of formats) {
        const pick = button(option.name, () => open(option.id));
        pressed(pick, false);
        pick.title = option.exts.map(ext => '.' + ext).join(', ');
        pickers.set(option.id, pick);
        row.append(pick);
      }
      choices.append(row);
    }
    const status = el('p', 'an-status');
    status.setAttribute('role', 'status');
    const area = el('div', 'an-open');
    const file = el('input', 'an-file');
    file.type = 'file';
    file.hidden = true;
    const browse = button('Open a file…', () => file.click());
    const head = el('header', 'an-head', title, expand);
    const hasOwn = options.some(option => option.own);
    const allOwn = options.length > 0 && options.every(option => option.own);
    const defaultCredit = () => {
      if (allOwn) credit.textContent = 'Sheets made for this book.';
      else if (hasOwn) credit.replaceChildren('Sheets from ', external('File Anatomy', 'https://github.com/CycleChain/fileanatomy'),
        ' (Apache-2.0) and sheets made for this book.');
      else credit.replaceChildren('Sheets from ', external('File Anatomy', 'https://github.com/CycleChain/fileanatomy'),
        ' (Apache-2.0), adapted for this book.');
    };
    const credit = el('p', 'an-credit');
    defaultCredit();
    card.append(head, el('p', 'an-subtle', args.about), choices, area, status, file, credit);
    root.append(card, dialog);

    let id, order = 0;

    function sheetCredit(format) {
      if (format.own) credit.textContent = 'Sheet made for this book.';
      else credit.replaceChildren('Sheet from ', external('File Anatomy', 'https://github.com/CycleChain/fileanatomy'),
        ' (Apache-2.0), adapted for this book.');
    }

    function build(format, catalogue, state = null) {
      const sheet = el('section', 'an-sheet');
      const heading = el('h5', 'an-sheet-title', format.name);
      heading.tabIndex = -1;
      const samples = el('select');
      samples.setAttribute('aria-label', 'Sample');
      for (const sample of format.samples) samples.append(new Option(sample.label, sample.id));
      if (state) samples.append(new Option('Opened file', 'file', true, true));
      const controls = el('div', 'an-controls an-sample-tools', el('label', '', 'Sample ', samples), browse);
      const mount = el('div');
      const note = el('p', 'an-sample-note');
      const refs = reference(format, catalogue, args.id);

      function fromSample() {
        const sample = format.samples.find(s => s.id === samples.value) ?? format.samples[0];
        samples.querySelector('[value=file]')?.remove();
        status.textContent = '';
        note.replaceChildren();
        inline(note, sample.note || format.sampleNote);
        const parsed = sample.model
          ? {model: sample.model, bytes: sampleBytes(sample), faults: {summary: '', findings: []}}
          : window.__anatomy.open(sampleBytes(sample));
        mount.replaceChildren(viewer(sample.file.split('/').pop(), parsed));
      }
      samples.addEventListener('change', () => {
        order++;
        fromSample();
      });
      sheet.append(el('header', 'an-sheet-head', heading, controls), mount, note, refs);
      if (state) {
        note.textContent = format.own
          ? 'Showing raw bytes; this sheet has no built-in parser for other files of this format.'
          : '';
        mount.append(viewer(state.name, state.parsed, state.name));
      } else fromSample();
      return sheet;
    }

    function mark(next) {
      id = next;
      visited.set(args.id, id);
      for (const [key, pick] of pickers) pressed(pick, key === id);
    }

    async function open(next, opts = {}) {
      if (!pickers.has(next)) return;
      const request = ++order;
      status.textContent = 'Opening ' + options.find(format => format.id === next).name + '…';
      try {
        const catalogue = await packs();
        if (request !== order || !root.isConnected) return;
        const format = catalogue.formats[next];
        const sheet = build(format, catalogue);
        mark(next);
        sheetCredit(format);
        area.replaceChildren(sheet);
        status.textContent = '';
        if (opts.jump) {
          const sheetTitle = sheet.querySelector('.an-sheet-title');
          if (sheetTitle) {
            sheetTitle.focus({preventScroll: true});
            if (window.__holdAt) window.__holdAt(sheetTitle);
            else sheetTitle.scrollIntoView({block: 'start'});
          }
        }
      } catch (error) {
        if (request === order) status.textContent = error.message;
      }
    }
    root.openSheet = open;
    file.addEventListener('change', async () => {
      const chosen = file.files[0];
      file.value = '';
      if (!chosen) return;
      const request = ++order;
      if (!chosen.size || chosen.size > LIMIT) {
        status.textContent = !chosen.size ? 'This file is empty. Choose a file with at least one byte.' : 'This shelf opens files up to 16 MiB.';
        return;
      }
      status.textContent = 'Reading ' + chosen.name + '…';
      try {
        const [catalogue, buffer] = await Promise.all([packs(), chosen.arrayBuffer()]);
        if (request !== order || !root.isConnected) return;
        const parsed = window.__anatomy.open(new Uint8Array(buffer));
        const match = options.find(option => option.name === parsed.model.fmt);
        const next = match?.id ?? id;
        const format = catalogue.formats[next];
        const state = {name: chosen.name, parsed};
        const sheet = build(format, catalogue, state);
        mark(next);
        sheetCredit(format);
        area.replaceChildren(sheet);
        status.textContent = match
          ? 'Opened as ' + match.name + '.'
          : format.own
            ? 'Showing raw bytes of ' + chosen.name + ' (no built-in parser for other files of this format).'
            : 'Showing the bytes of ' + chosen.name + '.';
        browse.focus({preventScroll: true});
      } catch (error) {
        if (request === order) status.textContent = 'Could not read the file. ' + error.message;
      }
    });

    const fromJump = pending?.place === args.id;
    const wanted = fromJump ? pending.id : visited.get(args.id);
    if (wanted) {
      if (fromJump) pending = null;
      queueMicrotask(() => open(wanted, {jump: fromJump}));
    }
    return root;
  };


  widgets.anatomyindex = args => {
    const root = el('section', 'wg an-index');
    root.dataset.index = args.id;
    const card = el('div', 'an-card');
    const title = el('h4', '', args.title);
    title.id = 'an-idx-' + args.id.replace('#', '-');
    root.setAttribute('aria-labelledby', title.id);
    const search = el('input', 'an-search');
    search.type = 'search';
    search.setAttribute('aria-label', 'Search formats');
    search.placeholder = 'Filter by name, extension or group…';
    const count = el('p', 'an-subtle an-index-count');
    count.setAttribute('aria-live', 'polite');
    const filters = el('div', 'an-controls an-index-filters');
    filters.setAttribute('role', 'group');
    filters.setAttribute('aria-label', 'Format categories');
    const list = el('div', 'an-index-list');
    const panel = el('div', 'an-index-pattern');
    const entries = args.entries ?? [];
    const patterns = args.patterns ?? [];
    const filterButtons = new Map();
    let category = 'All';

    for (const name of ['All', 'Images', 'Video', 'Sound', 'Codecs', 'File formats']) {
      const control = button(name, () => {
        category = name;
        for (const [label, pick] of filterButtons) pressed(pick, label === category);
        render();
      });
      filterButtons.set(name, control);
      pressed(control, name === category);
      filters.append(control);
    }

    function openPattern(item) {
      const heading = el('h5', '', item.name);
      heading.tabIndex = -1;
      const files = item.files.map(imhexPattern);
      if (files.length) files[0].open = true;
      panel.replaceChildren(heading, ...files);
      heading.focus();
    }

    function rowsFor(items, groupOf, makeButton) {
      const groups = new Map();
      for (const item of items) {
        const group = groupOf(item);
        if (!groups.has(group)) groups.set(group, el('div', 'an-choice-row', el('strong', '', group)));
        groups.get(group).append(makeButton(item));
      }
      return [...groups.values()];
    }

    function render() {
      const query = search.value.trim();
      const needle = query.toLowerCase().replace(/^\./, '');
      const matches = (...words) => !needle || words.some(word => word.toLowerCase().includes(needle));
      const shown = entries.filter(item =>
        (category === 'All' || item.cats?.includes(category)) &&
        matches(item.name, item.id, item.group, item.shelfTitle, ...item.exts)
      );
      const shownPatterns = patterns.filter(item =>
        (category === 'All' || item.cat === category) &&
        matches(item.name, item.folder, ...item.files)
      );
      const filtered = category !== 'All' || Boolean(needle);
      const sheetCount = filtered ? shown.length + ' of ' + entries.length : String(entries.length);
      const patternCount = filtered ? shownPatterns.length + ' of ' + patterns.length : String(patterns.length);
      count.textContent = sheetCount + ' formats' + (patterns.length ? ' · ' + patternCount + ' more as ImHex patterns' : '');
      const sheetRows = rowsFor(shown, item => item.shelfTitle, item => {
        const pick = button(item.name, () => window.__anatomyOpen(item.id));
        pick.title = item.exts.map(ext => '.' + ext).join(', ');
        return pick;
      });
      const patternRows = rowsFor(shownPatterns, item => item.folder, item => {
        const pick = button(item.name + ' (ImHex pattern)', () => openPattern(item));
        pick.dataset.topic = item.topic;
        return pick;
      });
      const rows = [];
      if (sheetRows.length) rows.push(el('div', 'an-sheet-choices', ...sheetRows));
      if (patternRows.length) rows.push(el('div', 'an-pattern-choices', el('h5', '', 'Pattern only'), ...patternRows));
      if (!rows.length) {
        const message = query ? 'No format matches “' + query + '”.' : 'No format matches this category.';
        rows.push(el('p', 'an-subtle', message));
      }
      list.replaceChildren(...rows);
    }
    search.addEventListener('input', render);
    render();

    const reading = el('div', 'an-index-reading');
    const rHead = el('h5', '', 'Reading for all formats');
    const rBtns = el('div', 'an-choice-row');
    const rBody = el('div', 'an-index-article');
    let activeSlug = null;
    const artButtons = new Map();

    async function openGeneral(slug) {
      if (activeSlug === slug) {
        activeSlug = null;
        rBody.replaceChildren();
        for (const [s, b] of artButtons) pressed(b, false);
        return;
      }
      activeSlug = slug;
      for (const [s, b] of artButtons) pressed(b, s === slug);
      rBody.replaceChildren(el('p', 'an-subtle', 'Loading article…'));
      try {
        const catalogue = await packs();
        if (activeSlug !== slug) return;
        const raw = catalogue.articles?.[slug];
        if (!raw) { rBody.replaceChildren(el('p', 'an-subtle', 'Article unavailable.')); return; }
        const text = raw.replace(/\[([^\]]+)\]\(anatomy-article:([\w-]+)\)/g,
          (link, label, target) => catalogue.articles[target] ? link : label);
        const closeBtn = button('Close article', () => openGeneral(slug), 'an-text-button');
        const box = el('article', 'an-reading-article');
        box.append(closeBtn, article(text, nextSlug => {
          if (catalogue.articles?.[nextSlug]) {
            activeSlug = null;
            openGeneral(nextSlug);
          }
        }));
        rBody.replaceChildren(box);
      } catch (err) {
        if (activeSlug === slug) rBody.replaceChildren(el('p', 'an-subtle', err.message));
      }
    }

    for (const art of (args.generalArticles || [])) {
      const b = button(art.title, () => openGeneral(art.slug));
      pressed(b, false);
      artButtons.set(art.slug, b);
      rBtns.append(b);
    }
    reading.append(rHead, rBtns, rBody);

    card.append(el('header', 'an-head', title), el('p', 'an-subtle', args.about), search, filters, count, list, panel, reading);
    root.append(card);
    return root;
  };

  let printState = [];
  addEventListener('beforeprint', () => {
    printState = [];
    for (const shelf of document.querySelectorAll('.an-shelf')) {
      shelf.classList.add('an-printing');
      for (const item of shelf.querySelectorAll('.an-reference details')) item.preparePrint?.();
      for (const item of shelf.querySelectorAll('details:not([open])')) {
        printState.push(item);
        item.open = true;
      }
    }
  });
  addEventListener('afterprint', () => {
    printState.forEach(item => { item.open = false; });
    printState = [];
    document.querySelectorAll('.an-printing').forEach(shelf => shelf.classList.remove('an-printing'));
  });
})();
