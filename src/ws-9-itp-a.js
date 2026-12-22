/* Projects part, "Field Projects (iTERMiNAL)" section, labs part 1: the shared lab kit, the intro, P01 and P02.
   itpkit      the project's files: list, fingerprints, save one or all as a .zip (the files are stored deflated in the page)
   itpmap      which iTERMiNAL feature each of the thirteen projects uses, and the analyst loop every project follows
   itpmagic    P01  what a file's first bytes say it is, against what its name claims
   itphilbert  P01  a file drawn along a Hilbert curve, coloured by byte kind or by entropy (#HEX → Map)
   itpcrc      P01  a PNG chunk whose CRC no longer matches: find the byte, and the value that makes it match again
   itpdsstore  P01  the records in a Finder .DS_Store, and the names in it that are no longer in the folder
   itpder      P02  a certificate as DER: every tag, length and value, with its bytes
   itpchain    P02  build and check a chain: which of five checks fails first
   itpfp       P02  what a fingerprint is a hash of, and why PEM and DER give different hashes
   The rules are in src/ws-9-itp-engine.js (window.__itp). Every file is made by tools/make_itp_samples.py; nothing is sent anywhere. */
(function () {
  'use strict';
  if (!window.__core) return;
  var K = window.__core, esc = K.esc, h = K.h, W = window.__widgets = window.__widgets || {};
  function I() { return window.__itp; }
  var uid = 0;
  function id(p) { uid += 1; return 'itp-' + p + '-' + uid; }

  /* ================= the shared lab kit (window.__itpui) ================= */
  function wrap(title, desc, cls) {
    var r = h('div', { class: 'wg itp' + (cls ? ' ' + cls : '') });
    r.innerHTML = '<h4>' + esc(title) + '</h4>' + (desc ? '<p class="sub">' + desc + '</p>' : '');
    return r;
  }
  function chips(list, cur, attr) {
    return '<span class="itp-chips" role="group">' + list.map(function (p) { var on = String(p[0]) === String(cur); return '<button type="button" class="chip' + (on ? ' on' : '') + '" aria-pressed="' + on + '" ' + attr + '="' + esc(String(p[0])) + '">' + esc(p[1]) + '</button>'; }).join('') + '</span>';
  }
  function pill(tone, t) { return '<span class="itp-pill itp-' + tone + '">' + esc(t) + '</span>'; }
  function verdict(tone, label, html) { return '<div class="itp-verdict itp-' + tone + '" role="status"><b>' + esc(label) + '</b><span>' + html + '</span></div>'; }
  function hx2(n) { return ('0' + n.toString(16)).slice(-2); }
  function hx(n, w) { var s = n.toString(16); while (s.length < w) s = '0' + s; return s; }
  // Hex rows of 16, offsets on the left, text on the right. marks: [{a, b, cls, title}] half-open byte ranges.
  function hexrows(u8, start, n, marks) {
    marks = marks || [];
    var a0 = start - (start % 16), end = Math.min(u8.length, start + n), o = '<div class="itp-hex" role="img" aria-label="hex dump from offset 0x' + hx(start, 4) + '"><div class="itp-hexin">', r, i;
    function cls(i) { for (var k = 0; k < marks.length; k++) if (i >= marks[k].a && i < marks[k].b) return ' class="' + marks[k].cls + '"' + (marks[k].title ? ' title="' + esc(marks[k].title) + '"' : ''); return ''; }
    for (r = a0; r < end; r += 16) {
      var hs = '', ts = '';
      for (i = r; i < r + 16; i++) {
        if (i < start || i >= end) { hs += '<i>  </i> '; ts += ' '; continue; }
        var b = u8[i], c = cls(i);
        hs += '<i' + c + '>' + hx2(b) + '</i>' + (i % 16 === 7 ? '  ' : ' ');
        ts += '<i' + c + '>' + (b >= 32 && b < 127 ? esc(String.fromCharCode(b)) : '·') + '</i>';
      }
      o += '<div><span class="itp-off">' + hx(r, 6) + '</span>  ' + hs + ' ' + ts + '</div>';
    }
    return o + '</div></div>';
  }
  function u8b64(s) { var b = atob(s), u = new Uint8Array(b.length), i; for (i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }
  function inflateRaw(u8) {
    if (typeof DecompressionStream === 'undefined') return Promise.reject(new Error('This browser cannot decompress the lab files (it has no DecompressionStream). Use the Download button and open the files on your Mac.'));
    var ds = new DecompressionStream('deflate-raw'), w = ds.writable.getWriter(); w.write(u8); w.close();
    return new Response(ds.readable).arrayBuffer().then(function (b) { return new Uint8Array(b); });
  }
  function findKit(blocks, project) {
    for (var i = 0; i < (blocks || []).length; i++) {
      var b = blocks[i];
      if (b.t === 'widget' && b.name === 'itpkit' && b.args && b.args.project === project) return b.args;
      var k = findKit(b.blocks, project); if (k) return k;
    }
    return null;
  }
  var CACHE = {};
  // The project's files, decompressed once per page: { name: Uint8Array }.
  function files(ch, project) {
    if (CACHE[project]) return CACHE[project];
    var kit = findKit(ch && ch.blocks, project);
    if (!kit) return Promise.reject(new Error('The project files for ' + project + ' are not on this page.'));
    CACHE[project] = Promise.all(kit.files.map(function (f) { return inflateRaw(u8b64(f.z)).then(function (u) { return [f.name, u]; }); }))
      .then(function (list) { var m = {}; list.forEach(function (p) { m[p[0]] = p[1]; }); return m; });
    return CACHE[project];
  }
  // Mount a lab that needs files: shows "Opening…" until they are ready, or the reason it cannot.
  function withFiles(r, ch, project, go) {
    var wait = h('p', { class: 'itp-fine' }); wait.textContent = 'Opening the project files…'; r.appendChild(wait);
    files(ch, project).then(function (m) { wait.remove(); go(m); }, function (e) { wait.textContent = e.message; wait.className = 'itp-fine itp-err'; });
    return r;
  }
  // Saving: the hosted viewer's "downloads" capability, or a plain link locally. Always a .zip (the viewer accepts that type).
  var DL = (window.claude && typeof window.claude.use === 'function') ? Promise.resolve(window.claude.use('downloads')).catch(function () { return null; }) : Promise.resolve(null);
  function zipStored(entries) {   // entries: [{name, crc, size, zsize, z (Uint8Array, raw deflate)}] → a ZIP using method 8
    var enc = new TextEncoder(), parts = [], cent = [], off = 0, DATE = 0x5C21;
    entries.forEach(function (e) {
      var nm = enc.encode(e.name), lh = new Uint8Array(30 + nm.length), v = new DataView(lh.buffer);
      v.setUint32(0, 0x04034b50, true); v.setUint16(4, 20, true); v.setUint16(6, 0x0800, true); v.setUint16(8, 8, true); v.setUint16(10, 0, true); v.setUint16(12, DATE, true);
      v.setUint32(14, e.crc, true); v.setUint32(18, e.zsize, true); v.setUint32(22, e.size, true); v.setUint16(26, nm.length, true); lh.set(nm, 30);
      var ch = new Uint8Array(46 + nm.length), c = new DataView(ch.buffer);
      c.setUint32(0, 0x02014b50, true); c.setUint16(4, 0x031e, true); c.setUint16(6, 20, true); c.setUint16(8, 0x0800, true); c.setUint16(10, 8, true); c.setUint16(14, DATE, true);
      c.setUint32(16, e.crc, true); c.setUint32(20, e.zsize, true); c.setUint32(24, e.size, true); c.setUint16(28, nm.length, true); c.setUint32(38, (0x81a4 << 16) >>> 0, true); c.setUint32(42, off, true); ch.set(nm, 46);
      parts.push(lh, e.z); cent.push(ch); off += lh.length + e.z.length;
    });
    var cdSize = cent.reduce(function (s, x) { return s + x.length; }, 0), end = new Uint8Array(22), ev = new DataView(end.buffer);
    ev.setUint32(0, 0x06054b50, true); ev.setUint16(8, entries.length, true); ev.setUint16(10, entries.length, true); ev.setUint32(12, cdSize, true); ev.setUint32(16, off, true);
    return new Blob(parts.concat(cent, [end]), { type: 'application/zip' });
  }
  function save(name, blob) {
    DL.then(function (dl) {
      if (!dl) {
        var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click();
        setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000); K.toast('Saved ' + name + ' (check your Downloads folder)'); return;
      }
      dl.save({ filename: name, data: blob }).then(function () { K.toast('Saved ' + name); }, function (e) { if (e && e.code !== 'declined') K.toast('Saving is not available here'); });
    });
  }
  function size(n) { return n < 1024 ? n + ' B' : n < 1048576 ? (n / 1024).toFixed(1) + ' KB' : (n / 1048576).toFixed(1) + ' MB'; }
  window.__itpui = { wrap: wrap, chips: chips, pill: pill, verdict: verdict, hexrows: hexrows, files: files, withFiles: withFiles, save: save, zip: zipStored, size: size, id: id, hx: hx, hx2: hx2 };

  /* ================= itpkit ================= */
  W.itpkit = function (a) {
    var r = wrap('Project files: ' + a.title, a.intro), list = a.files || [];
    var total = list.reduce(function (s, f) { return s + f.size; }, 0);
    var t = '<div class="itp-scroll"><table class="itp-t"><thead><tr><th scope="col">File</th><th scope="col">Size</th><th scope="col">What it is</th><th scope="col"><span class="sr">Save</span></th></tr></thead><tbody>' +
      list.map(function (f, i) {
        return '<tr><td><code>' + esc(f.name) + '</code><div class="itp-sha" title="SHA-256">' + esc(f.sha256.slice(0, 16)) + '…</div></td><td class="itp-num">' + esc(size(f.size)) + '</td><td>' + esc(f.what || '') + '</td>' +
          '<td><button type="button" class="chip" data-one="' + i + '" aria-label="Save ' + esc(f.name) + ' as a zip">Save</button></td></tr>';
      }).join('') + '</tbody></table></div>';
    var box = h('div');
    box.innerHTML = '<div class="itp-row"><button type="button" class="btn" data-all>Download all ' + list.length + ' files (.zip)</button> <span class="itp-fine">' + esc(size(total)) + ' unpacked. Unzip into <code>' + esc(a.into || '~/lab/itp/') + '</code>.</span></div>' + t +
      '<p class="itp-fine">Check a file after you unzip it: <code>shasum -a 256 ' + esc(list[0] ? list[0].name : 'FILE') + '</code> should print the first 16 characters shown under its name. ' + (a.made || 'The files are made by <code>tools/make_itp_samples.py</code> in the book’s repository, which writes the same bytes every time.') + '</p>';
    r.appendChild(box);
    function entry(f) { return { name: a.project + '/' + f.name, crc: f.crc, size: f.size, zsize: f.zsize, z: u8b64(f.z) }; }
    box.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      if (b.hasAttribute('data-all')) save(a.project + '.zip', zipStored(list.map(entry)));
      else if (b.hasAttribute('data-one')) { var f = list[+b.getAttribute('data-one')]; save(f.name.replace(/^.*\//, '').replace(/^\./, '') + '.zip', zipStored([entry(f)])); }
    });
    return r;
  };

  /* ================= itpmap ================= */
  var PROJ = [
    ['itp-magic', 'P01', 'What is really on this USB stick?', 'Ten files whose names lie, one damaged PNG and a Finder file that remembers deleted names.'],
    ['itp-cert', 'P02', 'Why does this HTTPS connection fail?', 'A private CA, a good certificate and five broken ones, served on localhost.'],
    ['itp-pcap', 'P03', 'What happened on the wire, byte by byte?', 'One DNS lookup and one HTTP request, as a capture you read field by field.'],
    ['itp-binary', 'P04', 'What will this program load and do?', 'The same tiny program built for Linux, macOS and Windows, and a copy that has been tampered with.'],
    ['itp-decode', 'P05', 'What does this phishing kit hide?', 'An email, a link and an attachment whose secret is wrapped in four layers.'],
    ['itp-inventory', 'P06', 'What is listening, and who can reach it?', 'Your own Mac and lab containers: every open port, its bind address and its reach.'],
    ['itp-tunnels', 'P07', 'How do I reach the machine I cannot reach?', 'A bastion, an internal web server and a VNC desktop, joined by SSH.'],
    ['itp-api', 'P08', 'How do I script the terminal safely?', 'The local API: one JSON line in, one out, a token and a list of limits.'],
    ['itp-extract', 'P09', 'How do I collect data from a site politely?', 'A 12-book shop on localhost: selectors, a crawl with bounds, and robots.txt.'],
    ['itp-triage', 'P10', 'Was this Mac tampered with, and did anyone get in?', 'A planted PATH shim, a login log with an intruder in it, and an AI asked to help.'],
    ['itp-site', 'P11', 'Who changed this website, and what?', 'A bookshop that works perfectly and steals cards: a release, a copy of what is live, and three logs in different time zones.'],
    ['itp-phone', 'P12', 'What does this phone still remember?', 'A message database with its log, times from three calendars, and one message deleted by mistake.'],
    ['itp-slow', 'P13', 'Why is this page so slow?', 'Six pages with the same symptom and six different illnesses, served on localhost.']
  ];
  var FEAT = [
    ['#HEX: Structure, Map, Files, Find', [1, 3, 4, 12]], ['#HEX: Strings and Compare', [11, 12]], ['#HEX: Evidence… (capture, verify, correlate logs)', [11, 12]], ['#HEX: edit, then save with a .bak', [1]], ['Bytes: Universal Converter, Base64/32/58/85, XOR', [5]], ['Bytes: ASN.1 / DER', [2]],
    ['Bytes: URL Anatomy, Punycode', [5]], ['Bytes: JWT Decoder', [5, 8]], ['Bytes: Hashes & Checksums', [1, 2, 3, 11]], ['Bytes: Timestamps', [12]], ['Bytes: Symbol Demangler', [4]],
    ['Web Studio: Connection tab, Export Chain', [2]], ['Web Studio: Connection tab, timing', [13]], ['Web Studio: Network → Host Lookup → Check Certificate', [2, 6]], ['Web Studio: Extract, Site Explorer → Crawl', [9]], ['Data panel (JSON, YAML, JSONPath)', [6, 8, 9]],
    ['Containers panel', [6, 7]], ['Remote ports', [6]], ['SSH: jump hosts, forwards, agent forwarding', [7]], ['Background tunnels', [7]], ['VNC viewer, Bonjour', [7]],
    ['Local API and iterminalctl', [8]], ['Automations', [8, 10]], ['Environment: PATH and which', [10]], ['Analyze Log… (AI), the secret redactor', [10]]
  ];
  var LOOP = [['Question', 'Write the one question the project answers, and the scope: what you may touch.'], ['Collect', 'Get the evidence without changing it: copy files, save captures, note times.'],
    ['Inspect', 'Read it with the right lens: structure, bytes, fields, logs.'], ['Explain', 'Say what you found and what it means, with the evidence next to it.'], ['Report', 'One page a colleague can act on, including what you could not check.']];
  W.itpmap = function () {
    var r = wrap('Thirteen projects, one loop', 'Each project asks one question a working technician meets, and answers it with the same five steps. Pick a project to see its question, or a feature to see where it is used.');
    var st = { p: 0, f: -1 }, box = h('div'); r.appendChild(box);
    function draw() {
      var o = '<ol class="itp-loop">' + LOOP.map(function (s, i) { return '<li><b>' + (i + 1) + '. ' + esc(s[0]) + '</b><span>' + esc(s[1]) + '</span></li>'; }).join('') + '</ol>';
      o += '<div class="itp-row"><span class="itp-lab">Project</span>' + chips(PROJ.map(function (p, i) { return [i, p[1]]; }), st.f < 0 ? st.p : -1, 'data-p') + '</div>';
      if (st.f < 0) { var p = PROJ[st.p]; o += '<div class="itp-card"><h5>' + esc(p[1]) + ' · <a href="#' + p[0] + '">' + esc(p[2]) + '</a></h5><p>' + esc(p[3]) + '</p></div>'; }
      o += '<div class="itp-scroll"><table class="itp-t itp-matrix"><caption class="sr">Which feature each project uses</caption><thead><tr><th scope="col">Feature</th>' + PROJ.map(function (p, i) { return '<th scope="col" class="' + (st.f < 0 && i === st.p ? 'on' : '') + '">' + esc(p[1].slice(1)) + '</th>'; }).join('') + '</tr></thead><tbody>' +
        FEAT.map(function (f, fi) {
          return '<tr class="' + (fi === st.f ? 'on' : '') + '"><th scope="row"><button type="button" class="itp-link" data-f="' + fi + '" aria-pressed="' + (fi === st.f) + '">' + esc(f[0]) + '</button></th>' +
            PROJ.map(function (p, i) { var use = f[1].indexOf(i + 1) >= 0; return '<td class="' + (use ? 'use' : '') + (st.f < 0 && i === st.p ? ' on' : '') + '">' + (use ? '<span aria-label="used">●</span>' : '') + '</td>'; }).join('') + '</tr>';
        }).join('') + '</tbody></table></div>';
      if (st.f >= 0) o += '<p class="itp-say" aria-live="polite"><b>' + esc(FEAT[st.f][0]) + '</b> is used in ' + FEAT[st.f][1].map(function (n) { var p = PROJ[n - 1]; return '<a href="#' + p[0] + '">' + p[1] + '</a>'; }).join(', ') + '.</p>';
      box.innerHTML = o;
    }
    box.addEventListener('click', function (e) {
      var b = e.target.closest('[data-p],[data-f]'); if (!b) return;
      if (b.hasAttribute('data-p')) { st.p = +b.getAttribute('data-p'); st.f = -1; } else { var f = +b.getAttribute('data-f'); st.f = st.f === f ? -1 : f; }
      draw(); var again = box.querySelector(b.hasAttribute('data-p') ? '[data-p="' + st.p + '"]' : '[data-f="' + b.getAttribute('data-f') + '"]'); if (again) again.focus();
    });
    draw();
    return r;
  };

  /* ================= itpmagic ================= */
  var CLAIM = { png: 'PNG', jpg: 'JPEG', jpeg: 'JPEG', txt: 'text', tar: 'tar', bak: 'a backup (of anything)', m4a: 'MP4 audio', bin: 'nothing in particular', zip: 'ZIP', pdf: 'PDF' };
  W.itpmagic = function (a, ch) {
    var r = wrap('Names lie; bytes rarely do', 'Pick a file from the USB stick. The lab reads only its first bytes, like <code>file</code> and #HEX → Structure do, and compares what they say with what the name claims.');
    return withFiles(r, ch, a.project || 'p01-usb', function (F) {
      var names = (a.names || Object.keys(F)).filter(function (n) { return F[n]; }), st = { n: names[0] }, box = h('div', { 'aria-live': 'polite' });
      r.appendChild(box);
      function draw() {
        var u = F[st.n], m = I().magic(u), ext = (/^[^.].*\.([^.]+)$/.exec(st.n) || [])[1], claim = ext ? (CLAIM[ext.toLowerCase()] || '.' + ext) : 'nothing: there is no extension';
        var best = m.full[0], marks = [];
        if (best) marks.push({ a: best.sig.offset, b: best.sig.offset + best.sig.pat.length, cls: 'm-ok', title: best.sig.name });
        m.near.forEach(function (x) { marks.push({ a: x.bad, b: x.bad + 1, cls: 'm-bad', title: 'first byte that differs from ' + x.sig.name }); });
        var real = best ? best.sig.name : m.text ? 'text (no binary signature; ' + Math.round(m.printable * 100) + '% printable)' : 'no known signature';
        var agree = best && ext && CLAIM[ext.toLowerCase()] && best.sig.reader.toLowerCase().indexOf(CLAIM[ext.toLowerCase()].toLowerCase()) === 0;
        var o = '<div class="itp-row"><span class="itp-lab">File</span>' + chips(names.map(function (n) { return [n, n]; }), st.n, 'data-n') + '</div>' +
          hexrows(u, 0, Math.min(u.length, 32), marks) +
          '<table class="itp-t itp-kv"><tbody><tr><th scope="row">The name claims</th><td>' + esc(claim) + '</td></tr><tr><th scope="row">The bytes say</th><td><b>' + esc(real) + '</b>' + (best ? '<div class="itp-fine">' + esc(best.sig.note) + '</div>' : '') + '</td></tr>' +
          (m.full.length > 1 ? '<tr><th scope="row">Also matches</th><td>' + m.full.slice(1).map(function (x) { return esc(x.sig.name); }).join('; ') + '</td></tr>' : '') +
          (m.near.length ? '<tr><th scope="row">Near misses</th><td>' + m.near.map(function (x) { return esc(x.sig.name) + ' (' + x.n + ' of ' + x.sig.pat.length + ' bytes, then 0x' + hx(x.bad, 2) + ' differs)'; }).join('; ') + '</td></tr>' : '') +
          '<tr><th scope="row">Size</th><td>' + u.length.toLocaleString() + ' bytes · entropy ' + I().entropy(u).toFixed(2) + ' bits per byte</td></tr></tbody></table>' +
          (best && !ext ? verdict('mute', 'The name claims nothing', 'With no extension, only the bytes say what this is: <b>' + esc(best.sig.reader) + '</b>. Finder and Quick Look may still guess from the bytes; many tools will not.') : best ? verdict(agree ? 'ok' : 'warn', agree ? 'Name and bytes agree' : 'Name and bytes disagree', agree ? 'The extension matches the signature. That is evidence, not proof: the rest of the file could still be anything.' : 'Trust the bytes. Open it with the reader for <b>' + esc(best.sig.reader) + '</b>, on a copy.') :
            verdict(m.text ? 'ok' : 'warn', m.text ? 'Probably text' : 'Unknown', m.text ? 'No signature, and nearly every byte is printable.' : 'No signature and not text. High entropy (near 8) suggests compressed or encrypted data; see the Map lab.'));
        box.innerHTML = o;
      }
      box.addEventListener('click', function (e) { var b = e.target.closest('[data-n]'); if (b) { st.n = b.getAttribute('data-n'); draw(); var f = box.querySelector('[data-n="' + CSS.escape(st.n) + '"]'); if (f) f.focus(); } });
      draw();
    });
  };

  /* ================= itphilbert ================= */
  var KIND_COL = { zero: '#1f2937', text: '#3b82f6', low: '#10b981', high: '#ef4444', ff: '#f8fafc' };
  W.itphilbert = function (a, ch) {
    var r = wrap('A file as a picture', 'Each pixel is one byte (or a few, for a big file), laid along a Hilbert curve so that bytes close in the file stay close in the picture. Text, zeros, structure and random data each have a look you learn to spot at a glance: this is #HEX → Map.');
    return withFiles(r, ch, a.project || 'p01-usb', function (F) {
      var names = (a.names || Object.keys(F)).filter(function (n) { return F[n]; }), st = { n: names[0], mode: 'kind' };
      var ctl = h('div'), fig = h('div', { class: 'itp-mapbox' }), cv = h('canvas', { width: 256, height: 256, class: 'itp-canvas', role: 'img' }), side = h('div', { class: 'itp-mapside', 'aria-live': 'polite' });
      fig.appendChild(cv); fig.appendChild(side); r.appendChild(ctl); r.appendChild(fig);
      function draw() {
        var u = F[st.n], n = 64; while (n * n < u.length && n < 256) n *= 2;
        var per = Math.max(1, Math.ceil(u.length / (n * n))), cells = Math.ceil(u.length / per), g = cv.getContext('2d'), px = 256 / n, i, counts = { zero: 0, text: 0, low: 0, high: 0, ff: 0 };
        g.clearRect(0, 0, 256, 256); g.fillStyle = getComputedStyle(r).getPropertyValue('--panel2') || '#eee'; g.fillRect(0, 0, 256, 256);
        var H = I().windows(u, 1024);
        for (i = 0; i < cells; i++) {
          var b = u[i * per], xy = I().d2xy(n, i), col;
          counts[I().classify(b)]++;
          if (st.mode === 'kind') col = KIND_COL[I().classify(b)];
          else { var e = H[Math.floor(i * per / 1024)] / 8; col = 'hsl(' + Math.round(240 - 240 * e) + ',80%,' + Math.round(35 + 20 * e) + '%)'; }
          g.fillStyle = col; g.fillRect(xy[0] * px, xy[1] * px, Math.ceil(px), Math.ceil(px));
        }
        var hi = H.filter(function (x) { return x > 7.5; }).length;
        cv.setAttribute('aria-label', st.n + ' drawn as a Hilbert map, ' + (st.mode === 'kind' ? 'coloured by byte kind' : 'coloured by entropy'));
        ctl.innerHTML = '<div class="itp-row"><span class="itp-lab">File</span>' + chips(names.map(function (x) { return [x, x]; }), st.n, 'data-n') + '</div>' +
          '<div class="itp-row"><span class="itp-lab">Colouring</span>' + chips([['kind', 'Byte kinds'], ['ent', 'Entropy']], st.mode, 'data-m') + '</div>';
        var tot = cells || 1;
        side.innerHTML = (st.mode === 'kind' ? '<ul class="itp-legend">' + [['zero', '00'], ['text', 'printable text'], ['low', 'other low bytes'], ['high', '80–FE'], ['ff', 'FF']].map(function (k) { return '<li><i style="background:' + KIND_COL[k[0]] + '"></i>' + esc(k[1]) + ' <span class="itp-num">' + Math.round(counts[k[0]] * 100 / tot) + '%</span></li>'; }).join('') + '</ul>' :
          '<div class="itp-ramp" aria-hidden="true"></div><p class="itp-fine">Blue is low entropy (repetitive), red is high (compressed, encrypted, random). Each 1 KB window is one value.</p>') +
          '<p class="itp-say"><b>' + esc(st.n) + '</b>: ' + u.length.toLocaleString() + ' bytes, ' + (per > 1 ? per + ' bytes per pixel. ' : 'one byte per pixel. ') + 'Whole-file entropy ' + I().entropy(u).toFixed(2) + ' bits per byte; ' + hi + ' of ' + H.length + ' windows above 7.5.</p>' +
          '<p class="itp-fine">' + (I().entropy(u) > 7.9 ? 'Almost uniform noise: encrypted or random data. A ZIP or JPEG would show structure at its start and end.' : hi ? 'High-entropy regions inside structure: compressed data (PNG IDAT, deflate, JPEG scans).' : 'Low entropy everywhere: text, tables or mostly empty space.') + '</p>';
      }
      ctl.addEventListener('click', function (e) { var b = e.target.closest('[data-n],[data-m]'); if (!b) return; if (b.hasAttribute('data-n')) st.n = b.getAttribute('data-n'); else st.mode = b.getAttribute('data-m'); draw(); var f = ctl.querySelector(b.hasAttribute('data-n') ? '[data-n="' + CSS.escape(st.n) + '"]' : '[data-m="' + st.mode + '"]'); if (f) f.focus(); });
      draw();
    });
  };

  /* ================= itpcrc ================= */
  W.itpcrc = function (a, ch) {
    var r = wrap('Find the byte the CRC remembers', 'Every PNG chunk ends with a CRC-32 of its type and data. If one byte was changed after the CRC was written, the stored CRC still describes the <em>old</em> bytes, so you can try each value of a suspect byte until the CRC matches again. This is what #HEX → Structure shows as “CRC wrong”.');
    return withFiles(r, ch, a.project || 'p01-usb', function (F) {
      var orig = F[a.file || 'scan.png'], u = new Uint8Array(orig), pc = I().pngChunks(u), c = pc.chunks[0], st = { off: a.offset || 0x17, tried: false };
      var box = h('div', { 'aria-live': 'polite' }); r.appendChild(box);
      function draw() {
        var now = I().crc32(u, c.off + 4, 4 + c.len), ok = now === c.stored, w = I().u32(u, 16), hgt = I().u32(u, 20);
        var cands = st.tried ? I().crcCandidates(u, c, st.off) : null;
        var fields = [[16, 4, 'width', w], [20, 4, 'height', hgt], [24, 1, 'bit depth', u[24]], [25, 1, 'colour type', u[25]], [26, 1, 'compression', u[26]], [27, 1, 'filter', u[27]], [28, 1, 'interlace', u[28]]];
        box.innerHTML = hexrows(u, 8, 25, [{ a: 8, b: 12, cls: 'm-len', title: 'length' }, { a: 12, b: 16, cls: 'm-type', title: 'chunk type' }, { a: 16, b: 29, cls: 'm-data', title: 'IHDR data' }, { a: st.off, b: st.off + 1, cls: 'm-bad', title: 'the byte you are trying' }, { a: 29, b: 33, cls: ok ? 'm-ok' : 'm-crc', title: 'stored CRC' }]) +
          '<table class="itp-t itp-kv"><tbody>' + fields.map(function (f) { return '<tr' + (st.off >= f[0] && st.off < f[0] + f[1] ? ' class="on"' : '') + '><th scope="row">0x' + hx(f[0], 2) + ' ' + esc(f[2]) + '</th><td>' + f[3] + '</td></tr>'; }).join('') + '</tbody></table>' +
          '<div class="itp-row"><label class="itp-lab" for="' + r.dataset.k + '">Byte at 0x' + hx(st.off, 2) + '</label><input id="' + r.dataset.k + '" type="range" min="0" max="255" value="' + u[st.off] + '" data-v> <code class="itp-num">0x' + hx2(u[st.off]) + ' = ' + u[st.off] + '</code></div>' +
          '<div class="itp-row"><button type="button" class="btn sec" data-try>Try all 256 values</button> <button type="button" class="btn sec" data-reset>Put the original back</button></div>' +
          '<table class="itp-t itp-kv"><tbody><tr><th scope="row">Stored CRC</th><td><code>' + hx(c.stored, 8) + '</code></td></tr><tr><th scope="row">CRC of these bytes</th><td><code>' + hx(now, 8) + '</code></td></tr></tbody></table>' +
          (cands ? '<p class="itp-say">Values that make the CRC match: <b>' + (cands.length ? cands.map(function (v) { return '0x' + hx2(v) + ' (' + v + ')'; }).join(', ') : 'none') + '</b>. ' + (cands.length === 1 ? 'Exactly one: CRC-32 changes for every single-byte change, so one byte has one answer.' : '') + '</p>' : '') +
          verdict(ok ? 'ok' : 'bad', ok ? 'CRC ok' : 'CRC wrong', ok ? 'The chunk matches its CRC again: the image is ' + w + ' × ' + hgt + '. In #HEX you would type this value in Overwrite mode and save; the original stays as <code>scan.png.bak</code>.' : 'The stored CRC was computed over different bytes. A height of ' + hgt + ' means no rows, so viewers show nothing or refuse the file.');
      }
      r.dataset.k = id('v');
      box.addEventListener('input', function (e) { if (e.target.hasAttribute('data-v')) { u[st.off] = +e.target.value; draw(); var s = box.querySelector('[data-v]'); if (s) s.focus(); } });
      box.addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; if (b.hasAttribute('data-try')) st.tried = true; else if (b.hasAttribute('data-reset')) { u.set(orig); st.tried = false; } draw(); var f = box.querySelector(b.hasAttribute('data-try') ? '[data-try]' : '[data-reset]'); if (f) f.focus(); });
      draw();
    });
  };

  /* ================= itpdsstore ================= */
  var DSCODE = { Iloc: 'icon position in the window', lg1S: 'logical size', ph1S: 'physical size (on disk)', icvl: 'icon view settings', vSrn: 'view version', bwsp: 'window size and place', dilc: 'desktop icon position', modD: 'modification date', moDD: 'modification date', fwi0: 'Finder window info', pict: 'background picture' };
  W.itpdsstore = function (a, ch) {
    var r = wrap('What the folder remembers', 'Finder keeps one <code>.DS_Store</code> per folder it has shown: icon positions, view settings and sizes, keyed by file name. It is not updated when a file is deleted from another computer, so it can name files that are gone.');
    return withFiles(r, ch, a.project || 'p01-usb', function (F) {
      var u = F['.DS_Store'], d = I().dsstore(u), present = Object.keys(F), st = { only: false }, box = h('div'); r.appendChild(box);
      var names = {}; d.records.forEach(function (x) { if (x.name !== '.') (names[x.name] = names[x.name] || []).push(x); });
      var gone = Object.keys(names).filter(function (n) { return present.indexOf(n) < 0; });
      function draw() {
        var list = Object.keys(names).filter(function (n) { return !st.only || gone.indexOf(n) >= 0; }).sort(function (x, y) { return x.toLowerCase() < y.toLowerCase() ? -1 : 1; });
        box.innerHTML = '<p class="itp-say">The file has <b>' + d.records.length + ' records</b> about <b>' + Object.keys(names).length + ' names</b>. <b>' + gone.length + '</b> of those names are not in the folder any more.</p>' +
          '<label class="itp-chk"><input type="checkbox" data-only' + (st.only ? ' checked' : '') + '> Show only names that are not in the folder</label>' +
          '<div class="itp-scroll"><table class="itp-t"><thead><tr><th scope="col">Name</th><th scope="col">Records</th><th scope="col">In the folder?</th></tr></thead><tbody>' +
          list.map(function (n) {
            var g = gone.indexOf(n) >= 0;
            return '<tr' + (g ? ' class="itp-flag"' : '') + '><td><code>' + esc(n) + '</code></td><td>' + names[n].map(function (x) { var v = x.type === 'comp' ? ' = ' + Number(x.value).toLocaleString() + ' bytes' : ''; return '<span title="' + esc(DSCODE[x.code] || '') + '"><code>' + esc(x.code) + '</code> ' + esc(DSCODE[x.code] || x.type) + esc(v) + '</span>'; }).join('<br>') + '</td><td>' + (g ? pill('warn', 'no: deleted') : pill('ok', 'yes')) + '</td></tr>';
          }).join('') + '</tbody></table></div>' +
          '<p class="itp-fine">A size record (<code>lg1S</code>, <code>ph1S</code>) is written when Finder shows a size in list view, so a deleted file’s size can survive too. Read it as a lead, not proof: it says what Finder once displayed, not when, and not who deleted it.</p>';
      }
      box.addEventListener('change', function (e) { if (e.target.hasAttribute('data-only')) { st.only = e.target.checked; draw(); box.querySelector('[data-only]').focus(); } });
      draw();
    });
  };

  /* ================= itpder ================= */
  W.itpder = function (a, ch) {
    var r = wrap('A certificate, tag by tag', 'DER is ASN.1 written as <b>tag, length, value</b>, nested. Pick a node to see its bytes. This is the Bytes panel → ASN.1 / DER tool; <code>openssl asn1parse -inform DER</code> prints the same tree.');
    return withFiles(r, ch, a.project || 'p02-pki', function (F) {
      var names = (a.names || ['leaf-localhost.der', 'issuing-ca.der', 'ca.der', 'selfsigned.der']).filter(function (n) { return F[n]; }), st = { n: names[0], sel: 0 };
      var box = h('div'); r.appendChild(box);
      function flat(nodes, out) { nodes.forEach(function (x) { out.push(x); if (x.kids) flat(x.kids, out); }); return out; }
      function draw() {
        var u = F[st.n], tree = I().der(u), all = flat(tree, []), s = all[Math.min(st.sel, all.length - 1)];
        var o = '<div class="itp-row"><span class="itp-lab">File</span>' + chips(names.map(function (n) { return [n, n]; }), st.n, 'data-n') + '</div><div class="itp-split"><div class="itp-tree" role="tree" aria-label="DER tree">' +
          all.map(function (x, i) { return '<button type="button" role="treeitem" aria-selected="' + (i === st.sel) + '" class="itp-node' + (i === st.sel ? ' on' : '') + '" style="padding-left:' + (6 + 14 * x.depth) + 'px" data-i="' + i + '"><span class="itp-tagn">' + esc(x.name) + '</span> ' + (x.value !== undefined && x.value !== '' ? '<span class="itp-val">' + esc(String(x.value).slice(0, 60)) + '</span>' : '<span class="itp-dim">' + x.len + ' bytes</span>') + '</button>'; }).join('') +
          '</div><div class="itp-nodebox" aria-live="polite"><h5>' + esc(s.name) + '</h5><table class="itp-t itp-kv"><tbody>' +
          '<tr><th scope="row">Tag</th><td><code>' + hx2(s.tag) + '</code> = class ' + ['universal', 'application', 'context-specific', 'private'][s.cls] + ', ' + (s.cons ? 'constructed (holds other TLVs)' : 'primitive') + ', number ' + s.num + '</td></tr>' +
          '<tr><th scope="row">Length</th><td>' + s.len + ' (' + (s.lenForm === 'short' ? 'short form: one byte' : 'long form: 0x8' + s.lenBytes.length + ' then ' + s.lenBytes.length + ' byte' + (s.lenBytes.length > 1 ? 's' : '')) + ')</td></tr>' +
          '<tr><th scope="row">At</th><td>offset ' + s.off + ', header ' + s.hlen + ' bytes, ends at ' + s.end + '</td></tr>' + (s.value ? '<tr><th scope="row">Value</th><td>' + esc(String(s.value)) + '</td></tr>' : '') + '</tbody></table>' +
          hexrows(u, s.off, Math.min(s.hlen + s.len, 64), [{ a: s.off, b: s.off + 1, cls: 'm-type', title: 'tag' }, { a: s.off + 1, b: s.off + s.hlen, cls: 'm-len', title: 'length' }, { a: s.off + s.hlen, b: s.end, cls: 'm-data', title: 'value' }]) +
          (s.hlen + s.len > 64 ? '<p class="itp-fine">First 64 of ' + (s.hlen + s.len) + ' bytes.</p>' : '') + '</div></div>';
        box.innerHTML = o;
      }
      box.addEventListener('click', function (e) {
        var b = e.target.closest('[data-n],[data-i]'); if (!b) return;
        if (b.hasAttribute('data-n')) { st.n = b.getAttribute('data-n'); st.sel = 0; } else st.sel = +b.getAttribute('data-i');
        draw(); var f = box.querySelector(b.hasAttribute('data-n') ? '[data-n="' + CSS.escape(st.n) + '"]' : '[data-i="' + st.sel + '"]'); if (f) f.focus();
      });
      box.addEventListener('keydown', function (e) {
        var b = e.target.closest('[data-i]'); if (!b || (e.key !== 'ArrowDown' && e.key !== 'ArrowUp')) return;
        e.preventDefault(); var n = box.querySelectorAll('[data-i]').length; st.sel = Math.max(0, Math.min(n - 1, st.sel + (e.key === 'ArrowDown' ? 1 : -1))); draw(); box.querySelector('[data-i="' + st.sel + '"]').focus();
      });
      draw();
    });
  };

  /* ================= itpchain ================= */
  var LEAVES = [['leaf-localhost.der', 'the good certificate'], ['leaf-expired.der', 'an expired one'], ['leaf-future.der', 'one not valid yet'], ['leaf-wronghost.der', 'one for another name'], ['selfsigned.der', 'a self-signed one']];
  W.itpchain = function (a, ch) {
    var r = wrap('Which check fails first?', 'A client builds a path from the server’s certificate up to a root it already trusts, then checks dates, CA flags and the name. Change one thing at a time and watch which check fails. (Signatures are taken as correct here; the real tools check them too.)');
    return withFiles(r, ch, a.project || 'p02-pki', function (F) {
      var st = { leaf: 'leaf-localhost.der', sent: 'full', trust: true, host: 'localhost', date: '2026-12-07' }, box = h('div'); r.appendChild(box);
      var X = {}; Object.keys(F).forEach(function (n) { if (/\.der$/.test(n)) X[n] = I().x509(F[n]); });
      function draw() {
        var leaf = X[st.leaf], now = Date.parse(st.date + 'T12:00:00Z'), v = I().chainVerify({ leaf: leaf, inters: st.sent === 'full' ? [X['issuing-ca.der']] : [], roots: st.trust ? [X['ca.der']] : [], now: now, host: st.host });
        var o = '<div class="itp-form"><div class="itp-fl"><span>Server sends</span>' + chips(LEAVES, st.leaf, 'data-l') + '</div>' +
          '<div class="itp-fl"><span>With it, the server sends</span>' + chips([['full', 'the issuing CA too'], ['leaf', 'only its own certificate']], st.sent, 'data-s') + '</div>' +
          '<div class="itp-fl"><span>Your trust store</span>' + chips([['1', 'has the lab root'], ['0', 'does not']], st.trust ? '1' : '0', 'data-t') + '</div>' +
          '<div class="itp-fl"><span>You asked for</span>' + chips([['localhost', 'localhost'], ['127.0.0.1', '127.0.0.1'], ['intranet.example', 'intranet.example']], st.host, 'data-h') + '</div>' +
          '<div class="itp-fl"><label for="' + r.dataset.k + '">Date on your Mac</label><input id="' + r.dataset.k + '" type="date" class="itp-in" value="' + st.date + '" data-d></div></div>';
        o += '<ol class="itp-steps">' + v.steps.map(function (s) { return '<li class="' + (s.ok ? 'ok' : 'bad') + '">' + (s.ok ? pill('ok', 'pass') : pill('bad', 'fail')) + ' ' + esc(s.ok ? s.what : s.fail) + '</li>'; }).join('') + '</ol>';
        var OPENSSL = { incomplete: 'unable to get local issuer certificate (20); over a live connection s_client says unable to verify the first certificate (21)', expired: 'certificate has expired (10)', 'not-yet-valid': 'certificate is not yet valid (9)', hostname: 'hostname mismatch (62)', 'self-signed': 'self-signed certificate (18)', 'untrusted-root': 'self-signed certificate in certificate chain (19)', 'not-ca': 'invalid CA certificate (24)' };
        o += v.ok ? verdict('ok', 'Trusted', 'Every check passes. <code>openssl verify</code> prints <code>OK</code>.') : verdict('bad', 'Refused', esc(v.first.message) + '<div class="itp-fine">The first failure is the one a client reports. OpenSSL calls it: <code>' + esc(OPENSSL[v.first.code] || v.first.code) + '</code>.</div>');
        box.innerHTML = o;
      }
      r.dataset.k = id('d');
      box.addEventListener('click', function (e) {
        var b = e.target.closest('[data-l],[data-s],[data-t],[data-h]'); if (!b) return;
        var k = ['l', 's', 't', 'h'].filter(function (x) { return b.hasAttribute('data-' + x); })[0], v = b.getAttribute('data-' + k);
        if (k === 'l') st.leaf = v; if (k === 's') st.sent = v; if (k === 't') st.trust = v === '1'; if (k === 'h') st.host = v;
        draw(); var f = box.querySelector('[data-' + k + '="' + CSS.escape(v) + '"]'); if (f) f.focus();
      });
      box.addEventListener('change', function (e) { if (e.target.hasAttribute('data-d') && e.target.value) { st.date = e.target.value; draw(); box.querySelector('[data-d]').focus(); } });
      draw();
    });
  };

  /* ================= itpfp ================= */
  W.itpfp = function (a, ch) {
    var r = wrap('What a fingerprint is a hash of', 'A certificate’s fingerprint is a hash of its <b>DER bytes</b>. The PEM file is the same bytes in Base64 with a header and line breaks, so hashing the PEM file gives a different, useless number. The HTTP client’s Copy SHA-256 and <code>openssl x509 -fingerprint -sha256</code> both hash the DER.');
    return withFiles(r, ch, a.project || 'p02-pki', function (F) {
      var st = { n: 'leaf-localhost' }, box = h('div', { 'aria-live': 'polite' }); r.appendChild(box);
      function colon(s) { return s.toUpperCase().match(/../g).join(':'); }
      function draw() {
        var der = F[st.n + '.der'], pem = F[st.n + '.pem'], text = new TextDecoder().decode(pem), body = text.replace(/-----[^-]+-----/g, '').replace(/\s+/g, '');
        var back = I().codec.b64.dec(body), same = back.length === der.length && back.every(function (x, i) { return x === der[i]; });
        box.innerHTML = '<div class="itp-row"><span class="itp-lab">Certificate</span>' + chips([['leaf-localhost', 'leaf-localhost'], ['issuing-ca', 'issuing-ca'], ['ca', 'ca'], ['selfsigned', 'selfsigned']], st.n, 'data-n') + '</div>' +
          '<table class="itp-t itp-kv"><tbody><tr><th scope="row">SHA-256 of the DER file (' + der.length + ' bytes)</th><td><code class="itp-wrap">' + colon(I().hexOf(I().sha256(der))) + '</code>' + pill('ok', 'the fingerprint') + '</td></tr>' +
          '<tr><th scope="row">SHA-1 of the DER</th><td><code class="itp-wrap">' + colon(I().hexOf(I().sha1(der))) + '</code> <span class="itp-dim">old tools still show this one</span></td></tr>' +
          '<tr><th scope="row">SHA-256 of the PEM file (' + pem.length + ' bytes)</th><td><code class="itp-wrap">' + colon(I().hexOf(I().sha256(pem))) + '</code>' + pill('bad', 'not a fingerprint') + '</td></tr>' +
          '<tr><th scope="row">PEM body, Base64-decoded</th><td>' + back.length + ' bytes, ' + (same ? 'identical to the DER file' : 'different from the DER file') + '</td></tr></tbody></table>' +
          '<p class="itp-fine">Pin, compare and report the DER hash. Compare it in full or by a long prefix; never by the last few characters only.</p>';
      }
      box.addEventListener('click', function (e) { var b = e.target.closest('[data-n]'); if (b) { st.n = b.getAttribute('data-n'); draw(); box.querySelector('[data-n="' + st.n + '"]').focus(); } });
      draw();
    });
  };
})();
