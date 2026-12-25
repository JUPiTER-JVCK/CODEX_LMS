/* Field Projects (iTERMiNAL), labs part 2: P03 to P06.
   itppcap       P03  a capture, frame by frame: the ladder, every field with its bytes, and the pcap headers
   itpcsum       P03  the IPv4 header checksum, word by word, and what a router changes
   itpmacho      P04  a universal Mach-O: its slices, load commands, libraries and signature, clean against tampered
   itpsections   P04  the sections of the same program for Linux, macOS and Windows: size, permissions, entropy
   itplayers     P05  peel a phishing kit's blob one layer at a time, with a hint for what the next layer is
   itpurl        P05  a URL in parts, with the notes iTERMiNAL's URL Anatomy writes, and every letter's alphabet
   itpjwt        P05  a JWT: header, claims, times, and whether a secret really signed it
   itpexposure   P06  who can connect to a socket, by its bind address and where the client is
   itpinventory  P06  turn lsof output and a compose file into an inventory with a reach for every port
   Rules: src/ws-9-itp-engine.js (window.__itp). UI kit: window.__itpui (src/ws-9-itp-a.js). Nothing is sent anywhere. */
(function () {
  'use strict';
  if (!window.__core || !window.__itpui) return;
  var K = window.__core, esc = K.esc, h = K.h, W = window.__widgets = window.__widgets || {}, U = window.__itpui;
  var wrap = U.wrap, chips = U.chips, pill = U.pill, verdict = U.verdict, hexrows = U.hexrows, withFiles = U.withFiles, hx = U.hx, hx2 = U.hx2;
  function I() { return window.__itp; }
  function focusSame(box, attr, v) { var f = box.querySelector('[' + attr + '="' + CSS.escape(String(v)) + '"]'); if (f) f.focus(); }

  /* ================= itppcap ================= */
  var LAYER_CLS = { Ethernet: 'm-eth', IPv4: 'm-ip', UDP: 'm-l4', TCP: 'm-l4', DNS: 'm-app', HTTP: 'm-app' };
  W.itppcap = function (a, ch) {
    var r = wrap('Read the capture', 'Twelve frames: a DNS question and answer, a TCP handshake, one HTTP request and reply, and the close. Pick a frame, then a field: its bytes light up. #HEX → Structure shows the same tree for a .pcap; Wireshark shows it with more protocols.');
    return withFiles(r, ch, a.project || 'p03-pcap', function (F) {
      var st = { file: 'handshake.pcap', fr: 2, fld: -1 }, box = h('div'); r.appendChild(box);
      var HOSTS = ['10.78.0.23', '10.78.0.1', '192.0.2.80'], HN = ['your Mac', 'resolver', 'shop.example'];
      function draw() {
        var u = F[st.file], g = I().pcap(u), rec = g.records[st.fr], d = I().dissect(u, rec.frame, rec.incl), fr = u.subarray(rec.frame, rec.frame + rec.incl);
        var rows = g.records.map(function (x, i) { var s = I().dissect(u, x.frame, x.incl); return { i: i, s: s, src: s.fields.filter(function (f) { return f.layer === 'IPv4' && f.name === 'source'; })[0].val, dst: s.fields.filter(function (f) { return f.layer === 'IPv4' && f.name === 'destination'; })[0].val, t: x.sec + x.usec / 1e6 }; });
        var t0 = rows[0].t, X = [40, 170, 300], svg = '<svg class="itp-ladder" viewBox="0 0 340 ' + (34 + rows.length * 22) + '" aria-hidden="true">';
        HOSTS.forEach(function (hh, k) { svg += '<text x="' + X[k] + '" y="12" text-anchor="middle">' + esc(HN[k]) + '</text><line x1="' + X[k] + '" y1="18" x2="' + X[k] + '" y2="' + (26 + rows.length * 22) + '"/>'; });
        rows.forEach(function (x) {
          var a1 = X[HOSTS.indexOf(x.src)], b1 = X[HOSTS.indexOf(x.dst)], y = 32 + x.i * 22, lab = x.s.summary.replace(/^.*?  /, '').replace(/ \d+ bytes:.*/, '').replace(/^TCP \d+ → \d+ /, '').replace(/^DNS /, 'DNS ');
          svg += '<g class="' + (x.i === st.fr ? 'on' : '') + '"><line x1="' + a1 + '" y1="' + y + '" x2="' + b1 + '" y2="' + (y + 8) + '" marker-end="url(#itpArr)"/><text x="' + ((a1 + b1) / 2) + '" y="' + (y - 1) + '" text-anchor="middle">' + esc(lab.slice(0, 26)) + '</text></g>';
        });
        svg += '<defs><marker id="itpArr" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0L8,4L0,8z"/></marker></defs></svg>';
        var list = '<div class="itp-scroll"><table class="itp-t itp-frames"><thead><tr><th scope="col">#</th><th scope="col">Time</th><th scope="col">Summary</th></tr></thead><tbody>' + rows.map(function (x) {
          return '<tr class="' + (x.i === st.fr ? 'on' : '') + '"><td>' + (x.i + 1) + '</td><td class="itp-num">' + (x.t - t0).toFixed(3) + '</td><td><button type="button" class="itp-link" data-fr="' + x.i + '" aria-pressed="' + (x.i === st.fr) + '">' + esc(x.s.summary) + '</button></td></tr>';
        }).join('') + '</tbody></table></div>';
        var sel = d.fields[st.fld], marks = d.fields.map(function (f) { return { a: f.off, b: f.off + f.len, cls: LAYER_CLS[f.layer] || '' }; });
        if (sel) marks.unshift({ a: sel.off, b: sel.off + sel.len, cls: 'm-sel' });
        var tree = '', cur = '';
        d.fields.forEach(function (f, i) {
          if (f.layer !== cur) { if (cur) tree += '</ul>'; cur = f.layer; tree += '<h5 class="itp-layer ' + (LAYER_CLS[f.layer] || '') + '">' + esc(f.layer) + '</h5><ul class="itp-fields">'; }
          tree += '<li><button type="button" class="itp-node' + (i === st.fld ? ' on' : '') + '" data-fld="' + i + '" aria-pressed="' + (i === st.fld) + '"><span>' + esc(f.name) + '</span> <span class="itp-val">' + esc(f.val) + '</span> <span class="itp-dim">@' + f.off + '+' + f.len + '</span></button></li>';
        });
        tree += '</ul>';
        box.innerHTML = '<div class="itp-row"><span class="itp-lab">File</span>' + chips([['handshake.pcap', 'handshake.pcap (little-endian)'], ['handshake-be.pcap', 'handshake-be.pcap (big-endian)']], st.file, 'data-file') + '</div>' +
          '<p class="itp-fine">File header: magic <code>' + esc(g.magic) + '</code> (' + (g.le ? 'little' : 'big') + '-endian), version ' + g.major + '.' + g.minor + ', snap length ' + g.snaplen + ', link type ' + g.linktype + ' (Ethernet). Each frame has a 16-byte record header: seconds, microseconds, captured length, original length. This frame’s record is at offset ' + rec.off + '.</p>' +
          '<div class="itp-split"><div>' + svg + '</div><div>' + list + '</div></div>' +
          '<div aria-live="polite">' + hexrows(fr, 0, fr.length, marks) + (sel ? '<p class="itp-say"><b>' + esc(sel.layer + ' · ' + sel.name) + '</b> = ' + esc(sel.val) + ', bytes ' + sel.off + ' to ' + (sel.off + sel.len - 1) + ' of the frame.</p>' : '<p class="itp-fine">Pick a field below to highlight its bytes.</p>') + '</div><div class="itp-tree itp-cols">' + tree + '</div>';
      }
      box.addEventListener('click', function (e) {
        var b = e.target.closest('[data-fr],[data-fld],[data-file]'); if (!b) return;
        if (b.hasAttribute('data-fr')) { st.fr = +b.getAttribute('data-fr'); st.fld = -1; draw(); focusSame(box, 'data-fr', st.fr); }
        else if (b.hasAttribute('data-file')) { st.file = b.getAttribute('data-file'); draw(); focusSame(box, 'data-file', st.file); }
        else { st.fld = +b.getAttribute('data-fld'); draw(); focusSame(box, 'data-fld', st.fld); }
      });
      draw();
    });
  };

  /* ================= itpcsum ================= */
  W.itpcsum = function (a, ch) {
    var r = wrap('Add it up: the IPv4 checksum', 'The header checksum is the one’s-complement of the one’s-complement sum of the header’s 16-bit words, with the checksum field counted as zero. Every router lowers the TTL by one, so every router must work it out again. Change the TTL and watch.');
    return withFiles(r, ch, a.project || 'p03-pcap', function (F) {
      var u0 = F['handshake.pcap'], g = I().pcap(u0), st = { fr: 2, ttl: null, fix: false }, box = h('div', { 'aria-live': 'polite' }); r.appendChild(box);
      function draw() {
        var rec = g.records[st.fr], hdr = new Uint8Array(u0.subarray(rec.frame + 14, rec.frame + 34)), stored = (hdr[10] << 8) | hdr[11];
        if (st.ttl === null) st.ttl = hdr[8];
        hdr[8] = st.ttl;
        var c = I().ipCsum(hdr), now = st.fix ? c.csum : stored, ok = c.csum === now;
        var NAMES = ['version, IHL, DSCP', 'total length', 'identification', 'flags, fragment', 'TTL, protocol', 'checksum (as 0)', 'source (high)', 'source (low)', 'destination (high)', 'destination (low)'];
        box.innerHTML = '<div class="itp-row"><span class="itp-lab">Frame</span>' + chips(g.records.map(function (x, i) { return [i, String(i + 1)]; }), st.fr, 'data-fr') + '</div>' +
          '<div class="itp-row"><label class="itp-lab" for="' + r.dataset.k + '">TTL</label><input id="' + r.dataset.k + '" type="number" min="0" max="255" class="itp-in itp-short" value="' + st.ttl + '" data-ttl> <button type="button" class="btn sec" data-hop>One router hop (TTL − 1)</button></div>' +
          '<div class="itp-scroll"><table class="itp-t itp-sum"><thead><tr><th scope="col">Word</th><th scope="col">Bytes</th><th scope="col">Hex</th><th scope="col">Running sum</th></tr></thead><tbody>' +
          c.words.map(function (w, i) { var run = c.words.slice(0, i + 1).reduce(function (s, x) { return s + x; }, 0); return '<tr' + (i === 4 ? ' class="on"' : '') + '><td>' + esc(NAMES[i]) + '</td><td>' + (2 * i) + '–' + (2 * i + 1) + '</td><td><code>' + hx(w, 4) + '</code></td><td><code>' + hx(run, 5) + '</code></td></tr>'; }).join('') + '</tbody></table></div>' +
          '<ol class="itp-steps"><li>Sum of the words: <code>0x' + hx(c.sum, 5) + '</code></li><li>Fold the carry back in: <code>0x' + hx(c.sum & 0xffff, 4) + ' + 0x' + hx(c.sum >> 16, 1) + ' = 0x' + hx(c.folded, 4) + '</code></li><li>Flip every bit: <code>~0x' + hx(c.folded, 4) + ' = 0x' + hx(c.csum, 4) + '</code></li></ol>' +
          '<label class="itp-chk"><input type="checkbox" data-fix' + (st.fix ? ' checked' : '') + '> Write the new checksum into the header, as a router does</label>' +
          verdict(ok ? 'ok' : 'bad', ok ? 'Checksum correct' : 'Checksum wrong', ok ? 'The header carries <code>0x' + hx(now, 4) + '</code>, which is what the words add up to. A receiver adds all ten words <em>including</em> the checksum and gets <code>0xffff</code>.' : 'The header still says <code>0x' + hx(stored, 4) + '</code> but the words now need <code>0x' + hx(c.csum, 4) + '</code>. A receiver drops this packet silently. (Wireshark and #HEX do not check it by default: offloading means captured outgoing packets often show a wrong checksum.)');
      }
      r.dataset.k = U.id('ttl');
      box.addEventListener('click', function (e) {
        var b = e.target.closest('[data-fr],[data-hop]'); if (!b) return;
        if (b.hasAttribute('data-fr')) { st.fr = +b.getAttribute('data-fr'); st.ttl = null; st.fix = false; draw(); focusSame(box, 'data-fr', st.fr); }
        else { st.ttl = Math.max(0, st.ttl - 1); draw(); box.querySelector('[data-hop]').focus(); }
      });
      box.addEventListener('change', function (e) {
        if (e.target.hasAttribute('data-ttl')) { st.ttl = Math.max(0, Math.min(255, +e.target.value || 0)); draw(); box.querySelector('[data-ttl]').focus(); }
        if (e.target.hasAttribute('data-fix')) { st.fix = e.target.checked; draw(); box.querySelector('[data-fix]').focus(); }
      });
      draw();
    });
  };

  /* ================= itpmacho ================= */
  W.itpmacho = function (a, ch) {
    var r = wrap('What will it load?', 'A Mach-O program lists, in its load commands, every library the loader must find before <code>main</code> runs. Compare the clean build with the copy from the shared folder. #HEX → Structure shows these commands; <code>otool -L</code> and <code>otool -l</code> print them.');
    return withFiles(r, ch, a.project || 'p04-bin', function (F) {
      var st = { n: 'hello-mac-suspect', arch: 1 }, box = h('div'); r.appendChild(box);
      var clean = I().macho(F['hello-mac']);
      function draw() {
        var m = I().macho(F[st.n]), sl = m.arches[Math.min(st.arch, m.arches.length - 1)], t = sl.thin, ref = clean.arches[Math.min(st.arch, clean.arches.length - 1)].thin;
        var o = '<div class="itp-row"><span class="itp-lab">File</span>' + chips([['hello-mac', 'hello-mac (as built)'], ['hello-mac-suspect', 'hello-mac-suspect (from the share)']], st.n, 'data-n') + '</div>' +
          (m.fat ? '<p class="itp-fine">Universal (fat) header <code>CA FE BA BE</code>, big-endian, ' + m.arches.length + ' slices: ' + m.arches.map(function (x) { return esc(x.cpu) + ' at 0x' + hx(x.off, 4) + ' (' + x.size.toLocaleString() + ' bytes, aligned to 2^' + x.align + ')'; }).join(', ') + '. Each slice is a whole program.</p>' : '') +
          '<div class="itp-row"><span class="itp-lab">Slice</span>' + chips(m.arches.map(function (x, i) { return [i, x.cpu]; }), st.arch, 'data-a') + '</div>' +
          '<div class="itp-scroll"><table class="itp-t"><thead><tr><th scope="col">#</th><th scope="col">Load command</th><th scope="col">Says</th></tr></thead><tbody>' +
          t.cmds.map(function (c, i) {
            var odd = (c.path && t.foreign.indexOf(c.path) >= 0) || (c.name === 'LC_RPATH'), extra = ref.cmds.length && !ref.cmds.some(function (x) { return x.name === c.name && x.detail === c.detail; });
            return '<tr class="' + (odd ? 'itp-flag' : '') + '"><td>' + (i + 1) + '</td><td><code>' + esc(c.name) + '</code></td><td>' + esc(c.detail) + (odd ? ' ' + pill('warn', c.name === 'LC_RPATH' ? 'search path' : 'not a system library') : '') + (extra && st.n !== 'hello-mac' ? ' ' + pill('bad', 'not in the clean build') : '') + '</td></tr>';
          }).join('') + '</tbody></table></div>';
        var f = t.foreign.length, rp = t.rpaths;
        o += '<table class="itp-t itp-kv"><tbody><tr><th scope="row">Libraries</th><td>' + t.dylibs.map(function (p) { return '<code>' + esc(p) + '</code>'; }).join('<br>') + '</td></tr>' +
          '<tr><th scope="row">Search paths (LC_RPATH)</th><td>' + (rp.length ? rp.map(function (p) { return '<code>' + esc(p) + '</code>'; }).join('<br>') : 'none') + '</td></tr>' +
          '<tr><th scope="row">Code signature</th><td>' + (t.sig ? esc((t.sig.flags || 'present') + ', identifier “' + (t.sig.ident || '') + '”, ' + (t.sig.slots || 0) + ' page hashes') : 'none') + '</td></tr></tbody></table>';
        o += f ? verdict('bad', f + ' outside the system', 'Before <code>main</code> runs, the loader will look for ' + t.foreign.map(function (p) { return '<code>' + esc(p) + '</code>'; }).join(' and ') + (rp.length ? ', and <code>@rpath</code> means “try each LC_RPATH folder”: here <code>' + esc(rp.join(', ')) + '</code>, a folder anyone can write to. Whoever puts a library there runs code inside this program.' : '.') + ' The ad-hoc signature does not help: anyone can make one, so it proves nothing about who built it.') :
          verdict('ok', 'System libraries only', 'Everything it loads is under <code>/usr/lib</code> or <code>/System/Library</code>. iTERMiNAL’s own release build refuses any bundled tool that links anywhere else.');
        box.innerHTML = o;
      }
      box.addEventListener('click', function (e) { var b = e.target.closest('[data-n],[data-a]'); if (!b) return; if (b.hasAttribute('data-n')) { st.n = b.getAttribute('data-n'); draw(); focusSame(box, 'data-n', st.n); } else { st.arch = +b.getAttribute('data-a'); draw(); focusSame(box, 'data-a', st.arch); } });
      draw();
    });
  };

  /* ================= itpsections ================= */
  W.itpsections = function (a, ch) {
    var r = wrap('Sections: what is code, what is data, what is packed', 'Each format splits a program into sections with permissions: read, write, execute. Code should be <b>r-x</b>, data <b>rw-</b>, and nothing should be both writable and executable. The bar shows each section’s entropy: near 8 bits per byte means compressed or encrypted.');
    return withFiles(r, ch, a.project || 'p04-bin', function (F) {
      var names = ['hello-linux', 'hello-mac', 'hello.exe'], box = h('div'); r.appendChild(box);
      var o = '';
      names.forEach(function (n) {
        var s = I().sections(F[n]);
        o += '<h5 class="itp-h5">' + esc(n) + ' <span class="itp-dim">' + esc(s.fmt) + '</span></h5><div class="itp-scroll"><table class="itp-t itp-sec"><thead><tr><th scope="col">Section</th><th scope="col">Size</th><th scope="col">Perms</th><th scope="col">Entropy</th></tr></thead><tbody>' +
          s.list.map(function (x) {
            var wx = x.w && x.x, pct = Math.round(x.H / 8 * 100);
            return '<tr class="' + (wx ? 'itp-flag' : '') + '"><td><code>' + esc(x.name) + '</code></td><td class="itp-num">' + x.size.toLocaleString() + '</td><td><code>' + (x.r ? 'r' : '-') + (x.w ? 'w' : '-') + (x.x ? 'x' : '-') + '</code>' + (wx ? ' ' + pill('bad', 'writable and executable') : '') + '</td>' +
              '<td><span class="itp-bar" role="img" aria-label="' + x.H.toFixed(2) + ' bits per byte"><i style="width:' + pct + '%" class="' + (x.H > 7.2 ? 'hi' : x.H > 5.5 ? 'mid' : '') + '"></i></span> <span class="itp-num">' + x.H.toFixed(2) + '</span></td></tr>';
          }).join('') + '</tbody></table></div>';
      });
      var pe = I().pe(F['hello.exe']);
      o += '<p class="itp-say">Imports of <code>hello.exe</code>: ' + pe.imports.map(function (d) { return '<b>' + esc(d.dll) + '</b> ' + d.funcs.map(function (f) { return '<code>' + esc(f) + '</code>'; }).join(' '); }).join('; ') + '.</p>' +
        verdict('warn', 'Worth a closer look', 'A section named <code>' + esc(pe.wx.join(', ')) + '</code> is writable and executable and almost random: the shape of a packer that unpacks code into memory at run time. With registry-writing imports in a program that should only print a line, this file is a case for a sandbox, not a double-click. You found this without running it: that is static analysis.');
      box.innerHTML = o;
    });
  };

  /* ================= itplayers ================= */
  var OPS = [['b64', 'Base64'], ['b64url', 'Base64URL'], ['hex', 'hex'], ['b32', 'Base32'], ['b58', 'Base58'], ['a85', 'Ascii85'], ['url', 'URL decode'], ['gzip', 'gunzip'], ['xor', 'XOR (best key)'], ['json', 'read as JSON']];
  W.itplayers = function (a, ch) {
    var r = wrap('Peel it', 'A phishing kit hides its settings so a quick look finds nothing. Start from the string in the attachment’s script. At each layer, read the hints (what characters, how random, which alphabet fits) and choose the next step. A wrong choice is not a disaster: it fails, or it gives you noise, and you step back.');
    return withFiles(r, ch, a.project || 'p05-phish', function (F) {
      var html = new TextDecoder().decode(F['invoice-2026-0412.html']), blob = /var d = "([^"]+)"/.exec(html)[1];
      var stack = [{ op: 'start', label: 'the string assigned to d', u: new TextEncoder().encode(blob) }], err = '', box = h('div'); r.appendChild(box);
      function apply(op) {
        var top = stack[stack.length - 1].u, t = new TextDecoder().decode(top);
        err = '';
        try {
          if (op === 'gzip') {
            if (top[0] !== 0x1f || top[1] !== 0x8b) throw new Error('not gzip: a gzip stream starts 1f 8b');
            var ds = new DecompressionStream('gzip'), w = ds.writable.getWriter(); w.write(top); w.close();
            new Response(ds.readable).arrayBuffer().then(function (b) { stack.push({ op: 'gzip', label: 'gunzip', u: new Uint8Array(b) }); draw(); }, function (e) { err = 'gunzip failed: ' + e.message; draw(); });
            return;
          }
          if (op === 'xor') { var gs = I().xorGuesses(top, 6), k = gs[0].key; stack.push({ op: 'xor', label: 'XOR with 0x' + hx2(k) + ' (best of 256 keys; next best ' + gs.slice(1, 4).map(function (x) { return '0x' + hx2(x.key); }).join(', ') + ')', u: I().xor1(top, k), guesses: gs }); }
          else if (op === 'json') { var j = JSON.parse(t); stack.push({ op: 'json', label: 'JSON', u: new TextEncoder().encode(JSON.stringify(j, null, 2)), json: j }); }
          else stack.push({ op: op, label: OPS.filter(function (x) { return x[0] === op; })[0][1] + ' decode', u: I().codec[op].dec(t) });
        } catch (e) { err = e.message; }
        draw();
      }
      function draw() {
        var top = stack[stack.length - 1], s = I().layerStats(top.u), txt = new TextDecoder('utf-8', { fatal: false }).decode(top.u.subarray(0, 1200));
        var o = '<ol class="itp-layers">' + stack.map(function (l, i) { return '<li class="' + (i === stack.length - 1 ? 'on' : '') + '"><b>' + (i ? i + '. ' : '') + esc(l.label) + '</b> <span class="itp-dim">' + l.u.length.toLocaleString() + ' bytes</span></li>'; }).join('') + '</ol>';
        o += '<table class="itp-t itp-kv"><tbody><tr><th scope="row">Printable</th><td>' + Math.round(s.printable * 100) + '%</td></tr><tr><th scope="row">Entropy</th><td>' + s.entropy.toFixed(2) + ' bits per byte</td></tr>' +
          '<tr><th scope="row">Fits</th><td>' + (s.guess.length ? s.guess.map(function (g) { return pill('ok', { gzip: 'gzip (starts 1f 8b)', json: 'JSON', jwt: 'a JWT', hex: 'hex', b32: 'Base32', b64: 'Base64', b64url: 'Base64URL', url: 'URL encoding' }[g] || g); }).join(' ') : '<span class="itp-dim">no alphabet: binary. Compressed? XORed?</span>') + '</td></tr></tbody></table>';
        o += (s.text ? '<pre class="itp-code">' + esc(txt) + (top.u.length > 1200 ? '\n…' : '') + '</pre>' : hexrows(top.u, 0, Math.min(64, top.u.length)));
        if (top.guesses) o += '<p class="itp-fine">Key scores (higher looks more like English text): ' + top.guesses.map(function (g) { return '0x' + hx2(g.key) + ' ' + g.score.toFixed(2); }).join(' · ') + '. This is the scoring the Bytes panel’s XOR breaker uses.</p>';
        if (top.json) {
          var hits = []; (function walk(v, p) { if (v && typeof v === 'object') Object.keys(v).forEach(function (k) { walk(v[k], p ? p + '.' + k : k); }); else hits.push([p, String(v)]); })(top.json, '');
          o += verdict('bad', 'The kit’s settings', 'You are at the bottom. Write down the indicators, <b>defanged</b>, and never visit them:<ul class="itp-ioc">' + hits.map(function (x) { return '<li><code>' + esc(x[0]) + '</code>: <code>' + esc(x[1].replace(/\./g, '[.]').replace(/^http/, 'hxxp')) + '</code></li>'; }).join('') + '</ul>');
        } else o += '<div class="itp-row"><span class="itp-lab">Next step</span>' + chips(OPS, '', 'data-op') + '</div>';
        if (err) o += verdict('warn', 'That did not work', esc(err));
        if (stack.length > 1) o += '<div class="itp-row"><button type="button" class="btn sec" data-back>Step back</button> <button type="button" class="btn sec" data-reset>Start again</button></div>';
        box.innerHTML = o;
      }
      box.addEventListener('click', function (e) {
        var b = e.target.closest('[data-op],[data-back],[data-reset]'); if (!b) return;
        if (b.hasAttribute('data-op')) { apply(b.getAttribute('data-op')); var f = box.querySelector('[data-op]') || box.querySelector('[data-back]'); if (f) f.focus(); }
        else { if (b.hasAttribute('data-back')) stack.pop(); else stack.length = 1; err = ''; draw(); var g = box.querySelector('[data-op]'); if (g) g.focus(); }
      });
      draw();
    });
  };

  /* ================= itpurl ================= */
  W.itpurl = function (a, ch) {
    var r = wrap('Read the address before you trust it', 'Type or pick a URL. It is split the way a browser splits it, with the notes iTERMiNAL’s URL Anatomy tool writes, and every letter of the host is tagged with its alphabet. Nothing is fetched.');
    return withFiles(r, ch, a.project || 'p05-phish', function (F) {
      var eml = new TextDecoder().decode(F['invoice.eml']).replace(/=\r?\n/g, '').replace(/=3D/g, '='), link = (/https:\/\/accounts\.example\.com@[^\s"<>]+/.exec(eml) || [''])[0];
      var PRE = [link, 'https://login.pаyroll-example.test/verify', 'https://payroll-example.test/', 'http://user:hunter2@nas.lan:5000/', 'https://shop.example/basket#coupon=FREE', 'https://shop.example:99999/'];
      var st = { u: PRE[0] }, kid = U.id('u'), ctl = h('div'), box = h('div', { 'aria-live': 'polite' }); r.appendChild(ctl); r.appendChild(box);
      ctl.innerHTML = '<div class="itp-row"><label class="itp-lab" for="' + kid + '">URL</label><input id="' + kid + '" class="itp-in itp-mono" spellcheck="false" autocapitalize="off" autocomplete="off"></div><div class="itp-row"><span class="itp-lab">Try</span><span data-pre></span></div>';
      var inp = ctl.querySelector('input'); inp.value = st.u;
      ctl.querySelector('[data-pre]').innerHTML = PRE.map(function (p, i) { return '<button type="button" class="chip itp-mono" data-p="' + i + '">' + esc(p.length > 46 ? p.slice(0, 44) + '…' : p) + '</button>'; }).join('');
      function draw() {
        var x = I().urlAnatomy(st.u);
        if (!x) { box.innerHTML = verdict('warn', 'Not a URL', 'A URL starts with a scheme and a colon, such as <code>https:</code>.'); return; }
        var rows = [['Scheme', x.scheme], ['User info', x.user], ['Host, as written', x.host], ['Host, as sent (ASCII)', x.ascii !== x.host ? x.ascii : null], ['Host, decoded', x.unicode !== x.host ? x.unicode : null], ['Port', x.port], ['Path', x.path || null], ['Query', x.query], ['Fragment', x.fragment]];
        var o = '<table class="itp-t itp-kv"><tbody>' + rows.filter(function (q) { return q[1] !== null && q[1] !== undefined; }).map(function (q) { return '<tr' + (q[0] === 'User info' ? ' class="itp-flag"' : '') + '><th scope="row">' + esc(q[0]) + '</th><td><code class="itp-wrap">' + esc(q[1]) + '</code></td></tr>'; }).join('') + '</tbody></table>';
        o += '<div class="itp-letters" aria-label="the letters of the host and their alphabets">' + x.labels.map(function (l) { return '<span class="itp-label' + (l.scripts.length > 1 ? ' mixed' : '') + '">' + l.chars.map(function (c) { return '<span class="itp-ch s-' + (c.script || 'none').toLowerCase() + '" title="U+' + hx(c.cp, 4).toUpperCase() + ' ' + esc(c.script || 'not a letter') + '"><b>' + esc(c.ch) + '</b><i>' + esc(c.script ? c.script.slice(0, 3) : '·') + '</i></span>'; }).join('') + '</span>'; }).join('<span class="itp-dot">.</span>') + '</div>';
        o += x.notes.length ? '<ul class="itp-notes">' + x.notes.map(function (n) { return '<li>' + esc(n) + '</li>'; }).join('') + '</ul>' : '<p class="itp-fine">No notes: nothing unusual in how this URL is written. That says nothing about whether the site is honest.</p>';
        var real = x.ascii ? x.ascii.split('.').slice(-2).join('.') : '';
        if (x.user !== null) o += verdict('bad', 'Read right to left', 'Everything before the <code>@</code> is a user name. The browser connects to <b>' + esc(x.unicode || x.host) + '</b>' + (real ? ', a name registered under <code>' + esc(real) + '</code>' : '') + ', whatever the start of the address says.');
        box.innerHTML = o;
      }
      inp.addEventListener('input', function () { st.u = inp.value; draw(); });
      ctl.addEventListener('click', function (e) { var b = e.target.closest('[data-p]'); if (b) { st.u = PRE[+b.getAttribute('data-p')]; inp.value = st.u; draw(); } });
      draw();
    });
  };

  /* ================= itpjwt ================= */
  W.itpjwt = function (a, ch) {
    var r = wrap('Is that token genuine?', 'A JWT is three Base64URL parts: header, claims, signature. Anyone can read the first two. Only someone with the key can make a signature that checks. Paste a token and a secret to see; the default token is the one in the phishing link.');
    return withFiles(r, ch, a.project || 'p05-phish', function (F) {
      var eml = new TextDecoder().decode(F['invoice.eml']).replace(/=\r?\n/g, '').replace(/=3D/g, '='), tok = (/session=([\w.-]+)/.exec(eml) || ['', ''])[1];
      var st = { t: a.token || tok, s: '' }, k1 = U.id('t'), k2 = U.id('s'), ctl = h('div'), box = h('div', { 'aria-live': 'polite' }); r.appendChild(ctl); r.appendChild(box);
      ctl.innerHTML = '<div class="itp-fl"><label for="' + k1 + '">Token</label><textarea id="' + k1 + '" class="itp-in itp-mono itp-ta" rows="3" spellcheck="false"></textarea></div>' +
        '<div class="itp-row"><label class="itp-lab" for="' + k2 + '">Secret to try</label><input id="' + k2 + '" class="itp-in itp-mono" spellcheck="false" autocomplete="off" placeholder="the key you think signed it"></div>';
      var ta = ctl.querySelector('textarea'), sec = ctl.querySelector('input'); ta.value = st.t;
      function when(v) { return typeof v === 'number' ? new Date(v * 1000).toISOString().replace('.000Z', 'Z') : ''; }
      function draw() {
        var d;
        try { d = I().jwtDecode(st.t); } catch (e) { box.innerHTML = verdict('warn', 'Not a JWT', esc(e.message)); return; }
        var p = st.t.trim().split('.'), o = '<div class="itp-jwt"><span class="j-h">' + esc(p[0]) + '</span>.<span class="j-p">' + esc(p[1]) + '</span>.<span class="j-s">' + esc(p[2]) + '</span></div>';
        o += '<div class="itp-split"><div><h5 class="itp-h5 j-h">Header</h5><pre class="itp-code">' + esc(JSON.stringify(d.header, null, 2)) + '</pre></div><div><h5 class="itp-h5 j-p">Claims</h5><pre class="itp-code">' + esc(JSON.stringify(d.payload, null, 2)) + '</pre>' +
          ['iat', 'nbf', 'exp'].filter(function (k) { return d.payload[k] !== undefined; }).map(function (k) { return '<div class="itp-fine"><code>' + k + '</code> = ' + esc(when(d.payload[k])) + ' (' + { iat: 'issued at', nbf: 'not before', exp: 'expires' }[k] + ')</div>'; }).join('') + '</div></div>';
        if (d.header.alg === 'none') o += verdict('bad', 'alg: none', 'An unsigned token. A server that accepts it lets anyone write any claims. Never accept <code>none</code>.');
        else if (!st.s) o += verdict('mute', 'Not checked', 'Reading a JWT proves nothing. Type a secret to test whether it made the signature.');
        else { var v = I().jwtVerify(st.t, st.s); o += v.ok ? verdict('ok', 'Signature checks', 'This secret made this token. Whoever has it can mint tokens with any claims, so in a real case it must be changed at once.') : verdict('bad', 'Signature does not check', esc(v.why || 'This secret did not sign the token.') + (v.mac ? '<div class="itp-fine">It would have produced <code>' + esc(v.mac) + '</code>.</div>' : '')); }
        box.innerHTML = o;
      }
      ta.addEventListener('input', function () { st.t = ta.value; draw(); });
      sec.addEventListener('input', function () { st.s = sec.value; draw(); });
      draw();
    });
  };

  /* ================= itpexposure ================= */
  W.itpexposure = function () {
    var r = wrap('Who can connect?', 'A listening socket is bound to an address. That address, and the firewall and router in the way, decide who can reach it. Pick a bind address, set the switches, and read the grid. Then pick a cell for the reason.');
    var st = { fw: false, fwd: false, cell: [1, 2] }, box = h('div'); r.appendChild(box);
    function draw() {
      var B = I().REACH_BINDS, Fm = I().REACH_FROM;
      var o = '<label class="itp-chk"><input type="checkbox" data-o="fw"' + (st.fw ? ' checked' : '') + '> The Mac’s firewall blocks incoming connections</label><label class="itp-chk"><input type="checkbox" data-o="fwd"' + (st.fwd ? ' checked' : '') + '> The router forwards this port to the Mac</label>';
      o += '<div class="itp-scroll"><table class="itp-t itp-grid"><caption class="sr">Can a client in each place connect to a socket bound to each address?</caption><thead><tr><th scope="col">Bound to</th>' + Fm.map(function (f) { return '<th scope="col">' + esc(f[1]) + '</th>'; }).join('') + '</tr></thead><tbody>' +
        B.map(function (b, i) {
          return '<tr><th scope="row"><code>' + esc(b[1]) + '</code></th>' + Fm.map(function (f, j) { var v = I().reach(b[0], f[0], st), on = st.cell[0] === i && st.cell[1] === j, state = v.ok === true ? 'reachable' : v.ok === false ? 'not reachable' : 'not guaranteed'; return '<td class="' + (v.ok === true ? 'yes' : v.ok === false ? 'no' : 'maybe') + (on ? ' on' : '') + '"><button type="button" data-c="' + i + ',' + j + '" aria-pressed="' + on + '" aria-label="' + esc(b[1] + ', from ' + f[1] + ': ' + state) + '">' + (v.ok === true ? '✓' : v.ok === false ? '✗' : '?') + '</button></td>'; }).join('') + '</tr>';
        }).join('') + '</tbody></table></div>';
      var c = st.cell, v = I().reach(B[c[0]][0], Fm[c[1]][0], st);
      o += verdict(v.ok === true ? (Fm[c[1]][0] === 'internet' ? 'bad' : 'ok') : v.ok === false ? 'mute' : 'warn', (v.ok === true ? 'Reachable' : v.ok === false ? 'Not reachable' : 'Not guaranteed') + ': ' + B[c[0]][1].replace(/ \(.*/, '') + ' from ' + Fm[c[1]][1], esc(v.why));
      o += '<p class="itp-fine">The rule of thumb: bind to <code>127.0.0.1</code> unless something else must connect, and then bind to the one address it needs, not to all of them. A firewall is a second line, not the first. Binding to <code>127.0.0.1</code> does not guarantee containers cannot reach the service: Docker Desktop may forward <code>host.docker.internal</code> to it. Containers are the trap: <code>-p 5432:5432</code> means all interfaces.</p>';
      box.innerHTML = o;
    }
    box.addEventListener('click', function (e) { var b = e.target.closest('[data-c]'); if (b) { st.cell = b.getAttribute('data-c').split(',').map(Number); draw(); focusSame(box, 'data-c', st.cell.join(',')); } });
    box.addEventListener('change', function (e) { var k = e.target.getAttribute('data-o'); if (k) { st[k] = e.target.checked; draw(); box.querySelector('[data-o="' + k + '"]').focus(); } });
    draw();
    return r;
  };

  /* ================= itpinventory ================= */
  // `lsof -nP -iTCP -sTCP:LISTEN -F pcuPnT`: one field per line, the first letter says which.
  function lsofF(t) {
    var out = [], p = {}, cur = null;
    t.split('\n').forEach(function (l) {
      var k = l[0], v = l.slice(1);
      if (k === 'p') p = { pid: v }; else if (k === 'c') p.cmd = v; else if (k === 'u') p.uid = v;
      else if (k === 'f') { cur = { pid: p.pid, cmd: p.cmd, uid: p.uid, fd: v }; out.push(cur); } else if (k === 'P' && cur) cur.proto = v; else if (k === 'n' && cur) cur.name = v; else if (k === 'T' && cur) cur.state = v.replace(/^ST=/, '');
    });
    return out.map(function (x) { var m = /^(.*):(\d+)$/.exec(x.name || ''); x.addr = m ? m[1] : x.name; x.port = m ? +m[2] : 0; x.scope = /^\*$|^0\.0\.0\.0$|^\[::\]$/.test(x.addr) ? 'any' : /^127\.|^\[::1\]$/.test(x.addr) ? 'loopback' : 'lan'; return x; });
  }
  W.itpinventory = function (a, ch) {
    var r = wrap('From a list of sockets to an inventory', 'This is the output of <code>lsof -nP -iTCP -sTCP:LISTEN -F pcuPnT</code> on the lab Mac, the same command iTERMiNAL’s Remote ports panel runs. Each row is one listening socket. Mark what each should be, and the gaps appear.');
    return withFiles(r, ch, a.project || 'p06-inventory', function (F) {
      var rows = lsofF(new TextDecoder().decode(F['lsof-listen.txt'])), st = { want: {} }, box = h('div'); r.appendChild(box);
      var SC = { any: ['all interfaces', 'warn'], loopback: ['this Mac only', 'ok'], lan: ['one address', 'mute'] };
      function draw() {
        var gaps = 0;
        var o = '<div class="itp-scroll"><table class="itp-t"><thead><tr><th scope="col">Process</th><th scope="col">PID</th><th scope="col">User</th><th scope="col">Address</th><th scope="col">Reach</th><th scope="col">Should be</th></tr></thead><tbody>' +
          rows.map(function (x, i) {
            var w = st.want[i] || '', gap = w && w !== x.scope; if (gap) gaps++;
            return '<tr class="' + (gap ? 'itp-flag' : '') + '"><td><code>' + esc(x.cmd) + '</code></td><td class="itp-num">' + esc(x.pid) + '</td><td>' + (x.uid === '0' ? 'root' : 'uid ' + esc(x.uid)) + '</td><td><code>' + esc(x.name) + '</code></td><td>' + pill(SC[x.scope][1], SC[x.scope][0]) + '</td>' +
              '<td><select class="itp-sel" data-w="' + i + '" aria-label="Where ' + esc(x.cmd) + ' on port ' + x.port + ' should listen"><option value="">not decided</option><option value="loopback"' + (w === 'loopback' ? ' selected' : '') + '>this Mac only</option><option value="any"' + (w === 'any' ? ' selected' : '') + '>needed on the network</option></select>' + (gap ? ' ' + pill('bad', 'gap') : '') + '</td></tr>';
          }).join('') + '</tbody></table></div>';
        var any = rows.filter(function (x) { return x.scope === 'any'; }).length;
        o += '<p class="itp-say">' + rows.length + ' listening sockets; <b>' + any + '</b> on all interfaces. ' + (gaps ? '<b>' + gaps + ' gap' + (gaps > 1 ? 's' : '') + '</b> between what is and what should be: each is a line in your report, with the fix.' : 'Decide each row, then the gaps show.') + '</p>' +
          '<p class="itp-fine">Docker’s published ports show up as <code>com.docker.backend</code> (Docker Desktop) or <code>vpnkit</code>, not as the container: match them with <code>docker ps</code>. A process run by root (uid 0) needs more care than your own.</p>';
        box.innerHTML = o;
      }
      box.addEventListener('change', function (e) { var k = e.target.getAttribute('data-w'); if (k !== null) { st.want[k] = e.target.value; draw(); box.querySelector('[data-w="' + k + '"]').focus(); } });
      draw();
    });
  };
  window.__itpui.lsofF = lsofF;
})();
