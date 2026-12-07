/* Hash Collisions chapter (and the AES-GCM section of Symmetric Encryption). Three labs, built on window.__fmt (src/ws-9-fmt-a.js):
   collswitch  a real pair of MD5-colliding files (PNG or PDF, from corkami/collisions): the two bytes that differ, the hashes,
               the path each parser takes through the same bytes, and what each file shows
   mdtrace     inside MD5 and SHA-1: the chaining value after every 64-byte block of two colliding inputs, the bytes that
               differ in the collision blocks, and a suffix you append to both
   gcmtwokeys  one AES-GCM ciphertext and tag that decrypt, and authenticate, under two different keys (corkami/pocs aes-gcm)
   Styles: src/formats.add.css. Nothing here makes a network request. */
(function () {
  'use strict';
  if (!window.__core || !window.__fmt) return;
  var K = window.__core, $ = K.$, $$ = K.$$, esc = K.esc, h = K.h, W = window.__widgets = window.__widgets || {}, X = window.__fmt;
  var hx = X.hx, hexs = X.hexs;

  function unhex(s) { var o = new Uint8Array(s.length / 2), i; for (i = 0; i < o.length; i++) o[i] = parseInt(s.substr(i * 2, 2), 16); return o; }
  function same(a, b) { if (a.length !== b.length) return false; for (var i = 0; i < a.length; i++) if (a[i] !== b[i]) return false; return true; }
  function cat(a, b) { var o = new Uint8Array(a.length + b.length); o.set(a); o.set(b, a.length); return o; }
  function nib(a, b) {   // hex string a, with the digits that differ from b marked
    var s = '', i; for (i = 0; i < a.length; i++) s += a[i] === b[i] ? a[i] : '<mark>' + a[i] + '</mark>'; return s;
  }

  /* ================= collswitch ================= */
  W.collswitch = function (args) {
    var A = X.b64(args.a), B = new Uint8Array(A), diff = {}, back = {}, cur = 1;
    (args.diff || []).forEach(function (d) { B[d[0]] = d[1]; diff[d[0]] = d[1]; back[d[0]] = A[d[0]]; });
    var kind = args.kind || 'png', files = [A, B], names = args.names || ['collision-1.' + kind, 'collision-2.' + kind];
    var r = X.wrap(args.title || 'Two files, one MD5', 'Two real files from corkami/collisions, ' + A.length + ' bytes each. They differ in ' + Object.keys(diff).length + ' bytes, both inside the two 64-byte <b>collision blocks</b>, and MD5 cannot tell them apart. One of those bytes is a length (or a reference) that the file format reads, so each file takes a different path through the same bytes.');
    var parse = function (u) { return X.P[kind](u); };
    var hashes = [0, 1].map(function (k) { return { md5: X.md5states(files[k]).digest, sha1: X.sha1states(files[k]).digest, sha256: X.sha256hex(files[k]) }; });
    var hrow = function (lab, key) { var eq = hashes[0][key] === hashes[1][key]; return '<tr><th>' + lab + '</th><td><code>' + hashes[0][key] + '</code></td><td><code>' + hashes[1][key] + '</code></td><td class="' + (eq ? 'fm-bad' : 'fm-ok') + '" data-eq="' + key + '">' + (eq ? 'identical' : 'different') + '</td></tr>'; };
    var b = h('div', { html: '<div class="tw"><table class="fm-tbl fm-hash"><thead><tr><th></th><th>' + esc(names[0]) + '</th><th>' + esc(names[1]) + '</th><th></th></tr></thead><tbody>' +
      hrow('MD5', 'md5') + hrow('SHA-1', 'sha1') + (hashes[0].sha256 ? hrow('SHA-256', 'sha256') : '') + '</tbody></table></div>' +
      '<div class="fm-chips" data-role="pick">' + X.chips([[1, 'Show ' + names[0]], [2, 'Show ' + names[1]]], 1, 'data-k') + '</div>' +
      '<div class="fm-two"><div class="fm-left"><h5>The first bytes, in 64-byte blocks</h5><div data-hex></div><div data-leg></div></div><div class="fm-right"><h5>What the reader does</h5><ol class="fm-path" data-path></ol><div class="fm-prev" data-prev></div></div></div>' +
      '<div data-lanes></div>' });
    r.appendChild(b);
    function lanes() {
      if (kind !== 'png') { $('[data-lanes]', b).innerHTML = ''; return; }
      var head = '<div class="fm-lr" role="row"><span role="cell"><code>0000</code> <span class="fm-dim">64 B</span></span><span role="cell" class="rd">signature and the aLIG chunk: identical in both</span><span role="cell" class="rd">identical in both</span></div>';
      $('[data-lanes]', b).innerHTML = '<h5>Both files, side by side</h5>' + X.lanesHTML([parse(A), parse(B)].map(function (p, k) { return { name: names[k], blocks: p.blocks }; }), A.length, 0x40, 'which bytes each file\'s reader looks at', head,
        function (l) {   // whole chunks, so the table stays short: the path list above has the details
          if (/^after /.test(l)) return l;
          var t = l.slice(0, 4);
          return /skipped|jumped/.test(l) ? t + ': contents jumped over' : t + ' chunk';
        });
    }
    function draw() {
      var u = files[cur - 1], other = cur === 1 ? diff : back, res = parse(u), path = [], prev = '';
      if (cur === 2) { other = {}; Object.keys(back).forEach(function (k) { other[k] = back[k]; }); }
      $('[data-hex]', b).innerHTML = X.hexHTML(u, res.fields, { cols: X.narrow() ? 8 : 16, to: kind === 'png' ? 0xd0 : 0xd0, diff: other, blockLines: function (n) { return n === 1 ? 'block 1: first collision block' : n === 2 ? 'block 2: second collision block' : n === 3 ? 'block 3: identical in both files from here on' : ''; } });
      $('[data-leg]', b).innerHTML = X.legend(res.fields) + '<p class="fm-note"><mark class="fm-diffkey">ab</mark> a byte that differs between the two files.</p>';
      if (kind === 'png') {
        res.blocks.forEach(function (bl) { if (/ header$/.test(bl.label)) { var t = bl.label.split(' ')[0], len = X.u32be(u, bl.o); path.push('<li><code>' + hx(bl.o, 4) + '</code> <b>' + esc(t) + '</b>, length <code>' + hx(len, 4) + '</code> (' + len + ')' + (t.charCodeAt(0) >= 97 ? ': unknown, jump ' + (len + 12) + ' bytes ahead to <code>' + hx(bl.o + 12 + len, 4) + '</code>' : t === 'IHDR' ? ': ' + X.u32be(u, bl.o + 8) + ' x ' + X.u32be(u, bl.o + 12) + ' image' : t === 'IEND' ? ': stop' : '') + '</li>'); } });
        var ih = -1; res.blocks.forEach(function (bl) { if (ih < 0 && bl.label === 'IHDR header') ih = bl.o; });
        var end = res.info.end || u.length, norm = new Uint8Array(8 + end - ih); norm.set(u.subarray(0, 8)); norm.set(u.subarray(ih, end), 8);
        prev = '<figure><img class="fm-shot" alt="the picture this file shows" data-shows src="data:image/png;base64,' + X.toB64(norm) + '"><figcaption>What ' + esc(names[cur - 1]) + ' shows.</figcaption></figure>';
      } else {
        var wk = X.pdfWalk(u);
        wk.steps.forEach(function (s) { path.push('<li><code>' + hx(s.o, 4) + '</code> <b>' + esc(s.t) + '</b>: ' + esc(s.d) + '</li>'); });
        prev = '<figure>' + (wk.ok ? X.pdfSVG(wk).replace('<svg', '<svg data-shows') : '') + '<figcaption>The page ' + esc(names[cur - 1]) + ' shows.</figcaption></figure>';
      }
      $('[data-path]', b).innerHTML = path.join(''); $('[data-prev]', b).innerHTML = prev;
    }
    b.addEventListener('click', function (e) { var c = e.target.closest('[data-k]'); if (c) { cur = +c.getAttribute('data-k'); X.pressChip($('[data-role=pick]', b), c); draw(); } });
    draw(); lanes();
    return r;
  };

  /* ================= mdtrace ================= */
  W.mdtrace = function (args) {
    var pairs = args.pairs, cur = args.pick || pairs[0].id, open = -1;
    var r = X.wrap(args.title || 'Inside the hash: the state after every block', 'MD5 and SHA-1 read a message 64 bytes at a time and keep a small running state, the <b>chaining value</b>. Each block mixes into the state; the digest is the state after the last block. A collision attack finds blocks that make two different states, or two different messages, arrive at the same state. From then on nothing can tell them apart. Click a block to see its bytes.');
    var b = h('div', { html: (pairs.length > 1 ? '<div class="fm-chips" data-role="pick">' + X.chips(pairs.map(function (p) { return [p.id, p.label]; }), cur, 'data-p') + '</div>' : '') +
      '<p class="fm-note" data-about></p><label class="fm-l">Append the same suffix to both (text)<input type="text" data-suf placeholder="type anything" spellcheck="false" autocomplete="off"></label><div class="tw"><table class="fm-tbl fm-trace" data-tbl></table></div><div data-verdict aria-live="polite"></div>' });
    r.appendChild(b);
    function mask(a, bb, o) {
      var s = '<div class="fm-mask" aria-label="which bytes of this block differ">', i;
      for (i = 0; i < 64; i++) { var d = a[o + i] !== bb[o + i]; s += '<i' + (d ? ' class="d" title="' + hx(a[o + i]) + ' / ' + hx(bb[o + i]) + '"' : '') + '>' + (d ? 'X' : '·') + '</i>'; }
      return s + '</div>';
    }
    function draw() {
      var p = pairs.filter(function (x) { return x.id === cur; })[0], suf = new TextEncoder().encode($('[data-suf]', b).value);
      var A = cat(X.b64(p.a), suf), B = cat(X.b64(p.b), suf), f = p.hash === 'sha1' ? X.sha1states : X.md5states, ra = f(A), rb = f(B), rows = [], i, n = ra.blocks;
      $('[data-about]', b).innerHTML = K.inl(p.note);
      for (i = 0; i < n; i++) {
        var o = i * 64, pad = o + 64 > A.length, nd = 0, j;
        for (j = 0; j < 64; j++) if (ra.padded[o + j] !== rb.padded[o + j]) nd++;
        var eq = ra.states[i] === rb.states[i], what = pad ? (o >= A.length ? 'padding and length' : 'last bytes, padding, length') : o >= A.length - suf.length && suf.length ? 'your suffix' : nd ? '<b>' + nd + (nd > 1 ? ' bytes differ' : ' byte differs') + '</b>' : 'identical';
        rows.push('<tr data-blk="' + i + '" tabindex="0" class="' + (nd ? 'fm-cb' : '') + (open === i ? ' on' : '') + '"><td>' + i + '</td><td><code>' + hx(o, 4) + '</code></td><td>' + what + '</td><td><code class="fm-st">' + nib(ra.states[i], rb.states[i]) + '</code><br><code class="fm-st">' + nib(rb.states[i], ra.states[i]) + '</code></td><td class="' + (eq ? 'fm-ok' : 'fm-bad') + '">' + (eq ? 'same' : 'different') + '</td></tr>');
        if (open === i) rows.push('<tr class="fm-open"><td colspan="5"><div class="fm-2hex"><div><h5>file 1</h5><code>' + hexs(ra.padded, o, 64).replace(/((?:\S\S ){16})/g, '$1\n') + '</code></div><div><h5>file 2</h5><code>' + hexs(rb.padded, o, 64).replace(/((?:\S\S ){16})/g, '$1\n') + '</code></div><div><h5>differences</h5>' + mask(ra.padded, rb.padded, o) + '</div></div></td></tr>');
      }
      $('[data-tbl]', b).innerHTML = '<thead><tr><th>block</th><th>offset</th><th>contents</th><th>state after the block: file 1, file 2</th><th></th></tr></thead><tbody>' + rows.join('') + '</tbody>';
      var ok = ra.digest === rb.digest && !same(A, B);
      $('[data-verdict]', b).innerHTML = '<div class="' + (ok ? 'fm-bad-box' : 'fm-ok-box') + '" data-final="' + (ok ? 'collide' : 'differ') + '"><b>' + (p.hash === 'sha1' ? 'SHA-1' : 'MD5') + ':</b> <code>' + ra.digest + '</code> and <code>' + rb.digest + '</code>: ' + (ok ? 'the same digest for two different inputs' + (suf.length ? ', even with your ' + suf.length + '-byte suffix on both. Once the states meet, every identical block that follows keeps them together.' : '.') : 'different.') + '</div>';
    }
    b.addEventListener('click', function (e) {
      var c = e.target.closest('[data-p]'); if (c) { cur = c.getAttribute('data-p'); open = -1; X.pressChip($('[data-role=pick]', b), c); draw(); return; }
      var row = e.target.closest('tr[data-blk]'); if (row) { var k = +row.getAttribute('data-blk'); open = open === k ? -1 : k; draw(); }
    });
    b.addEventListener('keydown', function (e) { var row = e.target.closest('tr[data-blk]'); if (row && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); var k = +row.getAttribute('data-blk'); open = open === k ? -1 : k; draw(); var nr = $('tr[data-blk="' + k + '"]', b); if (nr) nr.focus(); } });
    $('[data-suf]', b).addEventListener('input', draw);
    draw();
    return r;
  };

  /* ================= gcmtwokeys ================= */
  W.gcmtwokeys = function (args) {
    var ct = unhex(args.ct), tag = unhex(args.tag), nonce = unhex(args.nonce), ad = unhex(args.adata), subtle = window.crypto && window.crypto.subtle;
    var r = X.wrap('One ciphertext, two keys', 'Below is one AES-128-GCM message: a ' + ct.length + '-byte ciphertext, a 16-byte tag, a nonce and some associated data, all fixed. Decrypting checks the tag first. Try both keys, and any key of your own.');
    var b = h('div', { html: '<div class="fm-hexmini"><code>' + hexs(ct, 0, 24) + ' …</code><span class="fm-dim"> ciphertext, ' + ct.length + ' bytes · tag <code>' + hexs(tag, 0, 16).replace(/ /g, '') + '</code></span></div>' +
      '<div class="fm-chips" data-role="pick">' + X.chips([['Now?', 'key "Now?"'], ['L4t3r!!!', 'key "L4t3r!!!"'], ['password', 'key "password"']], 'Now?', 'data-key') + '</div>' +
      '<label class="fm-l">Key (text, up to 16 bytes, padded with zero bytes)<input type="text" data-k value="Now?" maxlength="16" spellcheck="false" autocomplete="off"></label><button type="button" class="tb" data-go>Decrypt and verify</button><div data-out aria-live="polite"></div>' });
    r.appendChild(b);
    function key() { var t = new TextEncoder().encode($('[data-k]', b).value), k = new Uint8Array(16); k.set(t.subarray(0, 16)); return k; }
    function show(pt) {
      var z = X.P.zip(pt), out = $('[data-out]', b), list = z.entries.filter(function (e) { return e.name; });
      out.innerHTML = '<div class="fm-ok-box" data-res="ok"><b>Tag verified.</b> The plaintext is ' + pt.length + ' bytes and starts <code>' + hexs(pt, 0, 8) + '</code>' + (pt[0] === 0x50 && pt[1] === 0x4b ? ' ("PK")' : ', not "PK", yet it is still a ZIP, because ZIP readers start from the end') + '. As a ZIP it holds: ' +
        list.map(function (e) { return '<code>' + esc(e.name) + '</code>'; }).join(', ') + '.<div class="fm-term" data-files></div></div>';
      Promise.all(list.map(function (e) { var raw = pt.subarray(e.data, e.data + e.csize); return e.method === 8 ? X.inflate(raw, 'deflate-raw') : Promise.resolve(raw); })).then(function (outs) {
        var el = $('[data-files]', b); if (!el) return;
        el.innerHTML = list.map(function (e, i) { return '<b>$ unzip -p message.zip ' + esc(e.name) + '</b>\n' + (outs[i] ? esc(X.printable(X.ascii(outs[i], 0, outs[i].length))) : '(this browser cannot inflate here)'); }).join('\n');
      });
    }
    function go() {
      var out = $('[data-out]', b);
      if (!subtle) { out.innerHTML = '<p class="fm-note">This page cannot reach the browser\'s Web Crypto here (it needs https or localhost). With key "Now?" the result is a ZIP whose README.txt says "Good"; with "L4t3r!!!" a different ZIP whose README.txt says "Evil"; any other key fails the tag check.</p>'; return; }
      subtle.importKey('raw', key(), 'AES-GCM', false, ['decrypt']).then(function (k) {
        return subtle.decrypt({ name: 'AES-GCM', iv: nonce, additionalData: ad, tagLength: 128 }, k, cat(ct, tag));
      }).then(function (pt) { show(new Uint8Array(pt)); }, function (e) {
        out.innerHTML = '<div class="fm-bad-box" data-res="fail"><b>' + esc(e && e.name || 'OperationError') + ':</b> the tag does not verify under this key, so decryption returns nothing at all. This is what any wrong key gives, except the two above.</div>';
      });
    }
    b.addEventListener('click', function (e) {
      var c = e.target.closest('[data-key]'); if (c) { $('[data-k]', b).value = c.getAttribute('data-key'); X.pressChip($('[data-role=pick]', b), c); go(); return; }
      if (e.target.closest('[data-go]')) { X.pressChip($('[data-role=pick]', b), null); go(); }
    });
    go();
    return r;
  };
})();
