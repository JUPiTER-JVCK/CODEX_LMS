/* Projects part, "Field Projects (iTERMiNAL)" section, labs part 4: P11 to P13.
   itpshop   P11  the live site against the fingerprints of the release: what differs, where, and what is new
   itpzone   P11  three logs in one line of time: which zone does the third one write? Only one answer has no contradiction
   itpdb     P12  a SQLite file page by page, with the records, the free space and the texts that are still in it
   itpepoch  P12  one number, five calendars
   itpslow   P13  six slow pages, measured: where does the time go, and what is the illness?
   Files: tools/make_itp_samples.py (p11, p12, p13). UI kit: window.__itpui. Nothing is sent anywhere. */
(function () {
  'use strict';
  if (!window.__core || !window.__itpui) return;
  const K = window.__core, esc = K.esc, h = K.h, W = window.__widgets, U = window.__itpui, { wrap, chips, pill, verdict, withFiles, hexrows, hx } = U;
  const I = () => window.__itp, dec = u => new TextDecoder().decode(u);
  const focus = (box, attr, v) => { const f = box.querySelector('[' + attr + '="' + CSS.escape(String(v)) + '"]'); if (f) f.focus(); };

  /* ================= itpshop ================= */
  W.itpshop = function (a, ch) {
    const r = wrap('Release against live', 'The build machine wrote down the SHA-256 of every file it delivered. The page computes them for the files that were on the server this morning. Pick a file to see where the two differ, as <code>cmp</code> and #HEX → Compare do.');
    return withFiles(r, ch, a.project || 'p11-site', F => {
      const want = {}, box = h('div', { 'aria-live': 'polite' });
      dec(F['release.sha256']).trim().split('\n').forEach(l => { want[l.slice(66)] = l.slice(0, 64); });
      const names = [...new Set([...Object.keys(want), ...Object.keys(F).filter(n => n.startsWith('live/')).map(n => n.slice(5))])].sort();
      const state = Object.fromEntries(names.map(n => { const live = F['live/' + n]; return [n, !live ? 'gone' : !want[n] ? 'new' : I().hexOf(I().sha256(live)) === want[n] ? 'same' : 'changed']; }));
      let pick = names.find(n => state[n] === 'changed');
      r.appendChild(box);
      const LABEL = { same: ['ok', 'as delivered'], changed: ['warn', 'different'], new: ['bad', 'not in the release'], gone: ['bad', 'missing'] };
      function detail(n) {
        const live = F['live/' + n], old = F['release/' + n];
        if (state[n] === 'same') return '<p class="itp-say">Every byte is as it was delivered. Nothing to look at.</p>';
        if (!old) return '<p class="itp-say">This file was never part of a release. Its content, ' + live.length + ' bytes:</p>' + hexrows(live, 0, Math.min(96, live.length), []);
        let at = 0;
        while (at < old.length && at < live.length && old[at] === live[at]) at++;
        const added = at === old.length, from = Math.max(0, at - 24);
        return '<p class="itp-say">The first <b>' + at.toLocaleString('en') + '</b> bytes are equal. ' + (added ? 'The delivered file ends there, and <b>' + (live.length - at) + ' bytes</b> follow that nobody delivered.' : 'From offset <code>0x' + hx(at, 4) + '</code> on they differ. Delivered: ' + old.length + ' bytes, live: ' + live.length + '.') + '</p>' +
          '<h5 class="itp-h5">Live, from shortly before the difference</h5>' + hexrows(live, from, 144, [{ a: at, b: added ? live.length : Math.min(live.length, at + 12), cls: 'm-bad', title: 'differs from the release' }]) +
          (added ? '' : '<h5 class="itp-h5">As delivered</h5>' + hexrows(old, from, 48, [{ a: at, b: Math.min(old.length, at + 12), cls: 'm-ok', title: 'as delivered' }]));
      }
      function draw() {
        const count = k => names.filter(n => state[n] === k).length;
        box.innerHTML = '<p class="itp-say"><b>' + count('same') + '</b> files as delivered, <b>' + count('changed') + '</b> different, <b>' + count('new') + '</b> that nobody delivered.</p>' +
          '<div class="itp-scroll"><table class="itp-t"><thead><tr><th scope="col">File</th><th scope="col">Result</th></tr></thead><tbody>' +
          names.map(n => '<tr class="' + (n === pick ? 'on' : '') + '"><td><button type="button" class="itp-link" data-f="' + esc(n) + '" aria-pressed="' + (n === pick) + '">' + esc(n) + '</button></td><td>' + pill(...LABEL[state[n]]) + '</td></tr>').join('') + '</tbody></table></div>' + detail(pick);
      }
      box.addEventListener('click', e => { const b = e.target.closest('[data-f]'); if (!b) return; pick = b.dataset.f; draw(); focus(box, 'data-f', pick); });
      draw();
    });
  };

  /* ================= itpzone ================= */
  W.itpzone = function (a, ch) {
    const r = wrap('Three logs, one line of time', 'The deploy log writes UTC and says so. The web log writes local time with its offset. The upload log writes a time and no zone. Choose one, and look for something that cannot have happened.');
    return withFiles(r, ch, a.project || 'p11-site', F => {
      const box = h('div', { 'aria-live': 'polite' });
      let zone = 0;
      r.appendChild(box);
      const read = (name, re, off) => dec(F['logs/' + name + '.log']).trim().split('\n').map(l => { const m = re.exec(l); return { t: Date.parse(m[1].replace(' ', 'T') + (off === undefined ? '' : (off < 0 ? '-' : '+') + '0' + Math.abs(off) + ':00')), log: name, text: m[2] }; });
      function events() {
        return [...read('deploy', /^(\S+) (.*)$/), ...read('web', /^(\S+) (.*)$/), ...read('ftp', /^(\S+ \S+) (?:ftpd\[\d+\]: )?(.*)$/, zone)].sort((x, y) => x.t - y.t);
      }
      function check(all) {
        const up = all.find(e => e.log === 'ftp' && /STOR \/img\/\.cache\.php/.test(e.text)), ok = all.find(e => e.log === 'web' && /\.cache\.php" 200/.test(e.text)), no = all.find(e => e.log === 'web' && /\.cache\.php" 404/.test(e.text));
        if (ok.t < up.t) return ['bad', 'Impossible', 'The hidden file was delivered to a visitor <b>' + Math.round((up.t - ok.t) / 60000) + ' minutes before</b> it was uploaded.'];
        if (no.t > up.t) return ['bad', 'Impossible', 'The file was already uploaded, and <b>' + Math.round((no.t - up.t) / 60000) + ' minutes later</b> the web server still said it did not exist.'];
        return ['ok', 'No contradiction', 'Asked for: 404. Uploaded. Asked for again: 200. All three from the same address, within five minutes. The upload server writes local time, UTC+1.'];
      }
      function draw() {
        const all = events(), near = all.filter(e => e.t >= Date.parse('2026-03-13T23:55:00Z') && e.t <= Date.parse('2026-03-14T02:20:00Z')), [tone, label, html] = check(all);
        const T0 = Date.parse('2026-03-13T23:50:00Z'), T1 = Date.parse('2026-03-14T02:25:00Z'), X = t => 90 + (t - T0) / (T1 - T0) * 500, LANE = { ftp: 26, web: 58, deploy: 90 };
        let svg = '<svg class="itp-tun" viewBox="0 0 610 126" role="img" aria-label="The events of the three logs between midnight and half past two, UTC">';
        Object.keys(LANE).forEach(k => { svg += '<text x="6" y="' + (LANE[k] + 4) + '">' + k + '</text><line class="lane" x1="86" y1="' + LANE[k] + '" x2="600" y2="' + LANE[k] + '"/>'; });
        for (let q = 0; q <= 2; q++) { const x = X(Date.parse('2026-03-14T0' + q + ':00:00Z')); svg += '<line class="hour" x1="' + x + '" y1="14" x2="' + x + '" y2="104"/><text x="' + x + '" y="120" text-anchor="middle" class="itp-small">0' + q + ':00 UTC</text>'; }
        near.forEach(e => { const hot = /203\.0\.113\.77|STOR|MFMT/.test(e.text); svg += '<circle cx="' + X(e.t).toFixed(1) + '" cy="' + LANE[e.log] + '" r="' + (hot ? 5 : 3.5) + '" class="' + (hot ? 'hot' : 'cool') + '"><title>' + new Date(e.t).toISOString().slice(11, 19) + ' ' + esc(e.text) + '</title></circle>'; });
        box.innerHTML = '<div class="itp-row"><span class="itp-lab">ftp.log writes</span>' + chips([[0, 'UTC'], [1, 'UTC+1'], [2, 'UTC+2'], [-5, 'UTC−5']], zone, 'data-z') + '</div><div class="itp-scroll">' + svg + '</svg></div>' + verdict(tone, label, html) +
          '<div class="itp-scroll"><table class="itp-t"><thead><tr><th scope="col">UTC</th><th scope="col">Log</th><th scope="col">What it says</th></tr></thead><tbody>' +
          near.filter(e => e.log !== 'web' || /cache/.test(e.text)).map(e => '<tr' + (e.log === 'ftp' ? ' class="on"' : '') + '><td class="itp-num">' + new Date(e.t).toISOString().slice(11, 19) + '</td><td>' + e.log + '</td><td class="itp-mono">' + esc(e.text) + '</td></tr>').join('') + '</tbody></table></div>';
      }
      box.addEventListener('click', e => { const b = e.target.closest('[data-z]'); if (!b) return; zone = +b.dataset.z; draw(); focus(box, 'data-z', zone); });
      draw();
    });
  };

  /* ================= a small reader for SQLite files ================= */
  function sqlite(u) {
    const d = new DataView(u.buffer, u.byteOffset, u.length), size = d.getUint16(16) === 1 ? 65536 : d.getUint16(16), count = u.length / size, pages = [];
    const varint = p => { let v = 0, i = 0; for (; i < 8; i++) { v = v * 128 + (u[p + i] & 127); if (!(u[p + i] & 128)) return [v, p + i + 1]; } return [v * 256 + u[p + 8], p + 9]; };
    function int(p, n) { let v = u[p] >= 128 ? -1 : 0; for (let i = 0; i < n; i++) v = v * 256 + (u[p + i]); return n === 8 ? BigInt.asIntN(64, d.getBigUint64(p)) : v; }
    function record(p) {
      const [len, a] = varint(p), [row, b] = varint(a), [head, c] = varint(b), types = [], out = [];
      let q = c, at = b + head;
      while (q < b + head) { const [t, n] = varint(q); types.push(t); q = n; }
      types.forEach(t => {
        if (t === 0) out.push(null);
        else if (t <= 6) { const n = [0, 1, 2, 3, 4, 6, 8][t]; out.push(int(at, n)); at += n; }
        else if (t === 7) { out.push(d.getFloat64(at)); at += 8; }
        else if (t === 8 || t === 9) out.push(t - 8);
        else { const n = (t - 12 - t % 2) / 2; out.push(t % 2 ? dec(u.subarray(at, at + n)) : n + ' bytes'); at += n; }
      });
      return { row, values: out, start: p, end: b + len };
    }
    const texts = (from, to) => { const out = []; let s = from; for (let i = from; i <= to; i++) { const c = i < to ? u[i] : 0; if (c >= 32 && c < 127 || c >= 194 && c < 245 || c >= 128 && c < 192 && i > s) continue; if (i - s >= 10) out.push([s, dec(u.subarray(s, i))]); s = i + 1; } return out; };
    for (let n = 1; n <= count; n++) {
      const base = (n - 1) * size, at = n === 1 ? 100 : 0, kind = u[base + at];
      const page = { n, base, kind: { 13: 'leaf', 5: 'inner', 10: 'index', 2: 'index' }[kind] || 'other', records: [], lost: [], free: 0 };
      if (page.kind === 'leaf' || page.kind === 'inner') {
        const cells = d.getUint16(base + at + 3), top = at + (page.kind === 'inner' ? 12 : 8), starts = [];
        for (let i = 0; i < cells; i++) starts.push(d.getUint16(base + top + i * 2));
        if (page.kind === 'leaf') page.records = starts.map(s => record(base + s));
        const used = page.kind === 'leaf' ? page.records.map(x => [x.start, x.end]).sort((x, y) => x[0] - y[0]) : starts.map(s => [base + s, varint(base + s + 4)[1]]).sort((x, y) => x[0] - y[0]);
        let last = base + top + cells * 2;
        [...used, [base + size, 0]].forEach(([s, e]) => { if (s > last) { page.free += s - last; page.lost.push(...texts(last, s)); } last = Math.max(last, e); });
      }
      pages.push(page);
    }
    let trunk = d.getUint32(32);                       // the list of pages that belong to nobody
    for (let guard = 0; trunk && guard < 100; guard++) {
      const b = (trunk - 1) * size, leaves = d.getUint32(b + 4);
      const mark = n => { const p = pages[n - 1]; p.kind = 'free'; p.records = []; p.free = size; p.lost = texts(p.base, p.base + size); };
      mark(trunk);
      for (let i = 0; i < leaves; i++) mark(d.getUint32(b + 8 + i * 4));
      trunk = d.getUint32(b);
    }
    const tables = pages[0].records.map(x => ({ name: x.values[1], root: x.values[3], sql: x.values[4] }));
    function own(n, name) { const p = pages[n - 1]; if (!p || p.table) return; p.table = name; if (p.kind === 'inner') { const c = d.getUint16(p.base + 3); for (let i = 0; i < c; i++) own(d.getUint32(p.base + d.getUint16(p.base + 12 + i * 2)), name); own(d.getUint32(p.base + 8), name); } }
    pages[0].table = 'schema';
    tables.forEach(t => own(t.root, t.name));
    return { size, pages, tables };
  }
  window.__itpsqlite = sqlite;

  /* ================= itpdb ================= */
  W.itpdb = function (a, ch) {
    const r = wrap('What is still in the file', 'A SQLite database is cut into pages of equal size. Each square is one. Pick a page to read its records, then look at what stands <b>between</b> them. Deleting a record only gives its place back.');
    return withFiles(r, ch, a.project || 'p12-phone', F => {
      const db = sqlite(F['messages.db']), box = h('div', { 'aria-live': 'polite' });
      let pick = 2, view = 'records', find = '';
      r.appendChild(box);
      const NAME = { leaf: 'records', inner: 'register', free: 'belongs to nobody', index: 'index', other: 'other' };
      const mark = t => { const i = find ? t.toLowerCase().indexOf(find.toLowerCase()) : -1; return i < 0 ? esc(t) : esc(t.slice(0, i)) + '<mark>' + esc(t.slice(i, i + find.length)) + '</mark>' + esc(t.slice(i + find.length)); };
      function draw() {
        const p = db.pages[pick - 1], hits = db.pages.map(x => find && x.lost.some(l => l[1].toLowerCase().includes(find.toLowerCase())));
        let o = '<div class="itp-pages" role="group" aria-label="Pages">' + db.pages.map((x, i) => '<button type="button" data-p="' + x.n + '" aria-pressed="' + (x.n === pick) + '" class="k-' + x.kind + (hits[i] ? ' hit' : '') + '" title="' + esc((x.table || '') + ', ' + NAME[x.kind]) + '"><b>' + x.n + '</b><span>' + esc(x.kind === 'free' ? 'free' : x.table || '?') + (x.kind === 'inner' ? ', register' : '') + '</span><i style="--u:' + Math.round((1 - x.free / db.size) * 100) + '%"></i></button>').join('') + '</div>';
        o += '<div class="itp-row"><span class="itp-lab">Page ' + p.n + '</span>' + chips([['records', p.records.length + ' records'], ['lost', p.lost.length + ' texts in free space']], view, 'data-v') + ' <label class="itp-find">Search in free space <input class="itp-in" type="search" value="' + esc(find) + '" data-find placeholder="code"></label></div>';
        if (view === 'records') o += p.records.length ? '<div class="itp-scroll itp-tall"><table class="itp-t"><tbody>' + p.records.map(x => '<tr><td class="itp-num">' + x.row + '</td>' + x.values.slice(p.table === 'schema' ? 1 : 1).map(v => '<td>' + esc(v === null ? '' : String(v)) + '</td>').join('') + '</tr>').join('') + '</tbody></table></div>' : '<p class="itp-say">' + (p.kind === 'inner' ? 'This page only says which other pages hold which records. It used to hold some itself, and they are still in its free space.' : 'No records. The database has given this page back. Look at the texts in it.') + '</p>';
        else o += p.lost.length ? '<div class="itp-scroll itp-tall"><table class="itp-t"><tbody>' + p.lost.filter(l => !find || l[1].toLowerCase().includes(find.toLowerCase())).map(l => '<tr><td class="itp-num">0x' + hx(l[0], 4) + '</td><td class="itp-mono">' + mark(l[1]) + '</td></tr>').join('') + '</tbody></table></div>' : '<p class="itp-say">Nothing readable between the records of this page.</p>';
        o += '<p class="itp-fine">' + db.pages.length + ' pages of ' + db.size.toLocaleString('en') + ' bytes. The bar in each square shows how full it is.' + (find && hits.some(Boolean) ? ' Found in page ' + db.pages.filter((x, i) => hits[i]).map(x => x.n).join(' and ') + '.' : '') + '</p>';
        box.innerHTML = o;
      }
      box.addEventListener('click', e => { const b = e.target.closest('[data-p],[data-v]'); if (!b) return; if (b.dataset.p) { pick = +b.dataset.p; if (!db.pages[pick - 1].records.length) view = 'lost'; draw(); focus(box, 'data-p', pick); } else { view = b.dataset.v; draw(); focus(box, 'data-v', view); } });
      box.addEventListener('input', e => { if (!e.target.matches('[data-find]')) return; find = e.target.value.trim(); view = 'lost'; const has = x => x.lost.some(l => l[1].toLowerCase().includes(find.toLowerCase())); if (find && !has(db.pages[pick - 1])) pick = (db.pages.find(has) || db.pages[pick - 1]).n; const at = e.target.selectionStart; draw(); const f = box.querySelector('[data-find]'); f.focus(); f.setSelectionRange(at, at); });
      draw();
    });
  };

  /* ================= itpepoch ================= */
  const EPOCHS = [['Unix, seconds', 0, 1], ['Unix, milliseconds', 0, 1e3], ['Apple, seconds since 2001', 978307200, 1], ['Apple, nanoseconds since 2001', 978307200, 1e9], ['Chrome and WebKit, microseconds since 1601', -11644473600, 1e6], ['Windows FILETIME, 100 ns since 1601', -11644473600, 1e7]];
  function epochs(text) {
    const n = Number(text);
    return EPOCHS.map(([name, zero, per]) => { const t = zero + n / per, ok = Number.isFinite(t) && Math.abs(t) < 8.64e12; return { name, date: ok ? new Date(t * 1000) : null, likely: ok && t > 1104537600 && t < 1893456000 }; });
  }
  window.__itpepochs = epochs;
  W.itpepoch = function (a) {
    const r = wrap('One number, six calendars', 'Each program counts time from a different day and in a different unit. Type a number from the database, and see which reading makes sense.');
    const SAMPLE = a.samples, box = h('div', { 'aria-live': 'polite' }), form = h('div', { class: 'itp-row' });
    const input = h('input', { class: 'itp-in', value: SAMPLE[0][0], inputmode: 'decimal', 'aria-label': 'A time as a number' });
    form.appendChild(input);
    form.insertAdjacentHTML('beforeend', SAMPLE.map(s => '<button type="button" class="chip" data-s="' + s[0] + '">' + s[1] + '</button>').join(''));
    r.append(form, box);
    function draw() {
      const list = epochs(input.value.trim() || 'x'), likely = list.filter(x => x.likely);
      box.innerHTML = '<div class="itp-scroll"><table class="itp-t"><tbody>' + list.map(x => '<tr class="' + (x.likely ? 'on' : '') + '"><td>' + esc(x.name) + '</td><td class="itp-num">' + (x.date ? (x.date.getUTCFullYear() < 1 || x.date.getUTCFullYear() > 9999 ? 'year ' + x.date.getUTCFullYear() : x.date.toISOString().slice(0, 19).replace('T', ' ') + ' UTC') : 'out of range') + '</td><td>' + (x.likely ? pill('ok', 'plausible') : '') + '</td></tr>').join('') + '</tbody></table></div>' +
        '<p class="itp-say">' + (likely.length === 1 ? 'Only one reading falls between 2005 and 2030.' : likely.length ? 'More than one is plausible. Look for a second value whose date you know.' : 'None of these falls between 2005 and 2030.') + '</p>';
    }
    input.addEventListener('input', draw);
    form.addEventListener('click', e => { const b = e.target.closest('[data-s]'); if (b) { input.value = b.dataset.s; draw(); } });
    draw();
    return r;
  };

  /* ================= itpslow ================= */
  const ILL = [['compute', 'The server thinks for too long'], ['line', 'Too many bytes for the line'], ['hops', 'Sent from address to address'], ['chain', 'Many small files, one after the other'], ['rare', 'Usually quick, sometimes terrible'], ['queue', 'Only one customer at a time']];
  const RIGHT = { report: 'compute', photo: 'line', old: 'hops', shop: 'chain', search: 'rare', till: 'queue' };
  const CURE = { compute: 'Find out what it computes, and compute it beforehand or keep the result.', line: 'Compress, make the picture smaller, or serve it from closer by. A quicker server would not help at all.', hops: 'Point the link at the final address. Each stop costs a full round trip.', chain: 'Bundle them, or announce them all at the start (preload), so that they come side by side.', rare: 'The average hides it. Look at what is different in every twelfth request: a cache that has expired, a full log, a lock.', queue: 'Alone it is quick. Look for the lock or the single connection to the database, and test with several customers at once.' };
  W.itpslow = function (a, ch) {
    const r = wrap('Six patients, measured', 'Real measurements of <code>slow.py</code>, made with <code>measure.py</code>. Look at where the time goes, then choose a diagnosis.');
    return withFiles(r, ch, a.project || 'p13-slow', F => {
      const M = JSON.parse(dec(F['measured.json'])), names = Object.keys(RIGHT), said = {}, box = h('div', { 'aria-live': 'polite' });
      let pick = 'report';
      r.appendChild(box);
      const PART = [['redirected', 'redirects', 'p-red'], ['connect', 'connecting', 'p-con'], ['wait', 'waiting for the first byte', 'p-wait'], ['load', 'loading', 'p-load']];
      function rows(n) {
        if (n === 'shop') return [M.shop[0], ...M.parts].map((x, i) => [i ? 'part ' + (i - 1) : 'the page', x]);
        if (n === 'till') return [['alone', M.till[1]], ...M.till10.slice().sort((x, y) => x.total - y.total).map((x, i) => ['1 of 10, ' + (i + 1), x])];
        return M[n].slice(0, n === 'search' ? 36 : 5).map((x, i) => ['run ' + (i + 1), x]);
      }
      function draw() {
        const list = rows(pick), chain = pick === 'shop', sum = list.reduce((s, x) => s + x[1].total, 0), most = chain ? sum : Math.max(...list.map(x => x[1].total));
        let at = 0;
        const bars = list.map(([name, x]) => { const left = chain ? at / most * 100 : 0; at += x.total; return '<div class="itp-wfr"><span>' + esc(name) + '</span><div>' + (left ? '<i style="width:' + left + '%"></i>' : '') + PART.map(([k, t, c]) => x[k] / most > 0.002 ? '<b class="' + c + '" style="width:' + x[k] / most * 100 + '%" title="' + t + ': ' + x[k] + ' ms"></b>' : '').join('') + '</div><em>' + Math.round(chain ? at : x.total) + ' ms</em></div>'; }).join('');
        const t = list.map(x => x[1].total).sort((x, y) => x - y), mid = t[t.length >> 1], s = said[pick];
        box.innerHTML = '<div class="itp-row"><span class="itp-lab">Patient</span>' + chips(names.map(n => [n, '/' + n + (said[n] ? said[n] === RIGHT[n] ? ' ✓' : ' ✗' : '')]), pick, 'data-n') + '</div><p class="itp-legend">' + PART.map(([, t2, c]) => '<span><b class="' + c + '"></b>' + t2 + '</span>').join('') + '</p><div class="itp-wf">' + bars + '</div>' +
          '<p class="itp-say">' + (chain ? 'One page and 20 more files. Together ' + Math.round(sum) + ' ms, although none of them takes longer than ' + Math.round(t[t.length - 1]) + ' ms.' : 'Middle ' + Math.round(mid) + ' ms, slowest ' + Math.round(t[t.length - 1]) + ' ms.') + (pick === 'old' ? ' Redirects in each run: ' + M.old[0].redirects + '.' : '') + (pick === 'photo' ? ' Size: ' + M.photo[0].bytes.toLocaleString('en') + ' bytes.' : '') + '</p>' +
          '<div class="itp-row"><span class="itp-lab">Diagnosis</span>' + chips(ILL, s || '', 'data-d') + '</div>' + (s ? s === RIGHT[pick] ? verdict('ok', 'That fits', esc(CURE[s])) : verdict('bad', 'Look again', 'If that were the reason, the time would be somewhere else. Which colour is the longest, and does it grow with the number of files, of bytes, or of customers?') : '') +
          (names.every(n => said[n] === RIGHT[n]) ? '<p class="itp-say"><b>All six are diagnosed.</b> Now measure them yourself.</p>' : '');
      }
      box.addEventListener('click', e => { const b = e.target.closest('[data-n],[data-d]'); if (!b) return; if (b.dataset.n) { pick = b.dataset.n; draw(); focus(box, 'data-n', pick); } else { said[pick] = b.dataset.d; draw(); focus(box, 'data-d', b.dataset.d); } });
      draw();
    });
  };
})();
