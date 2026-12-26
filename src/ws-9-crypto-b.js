/* Cryptography and Defensive Security: Digital Certificates and PKI, Blockchain and Network Security Fundamentals. Eight labs:
   sigflow    sign and verify with Ed25519, ECDSA or RSA-PSS in the browser; sizes, timing, tampering
   pkichain   validate a certificate chain step by step, with scenarios and the errors real tools report
   chainlab   a hash chain you can edit and mine, and a proof-of-work miner (tabs: chain, mine)
   merkle     a Merkle tree: edit a leaf, select one, see the inclusion proof
   fwlab      firewall rules, first match wins, stateless against stateful
   tlssuite   decode a TLS cipher suite name and grade it
   espbox     an ESP packet drawn to scale: overhead, padding, MTU
   ikeneg     IKEv2 proposal negotiation, with weak algorithms flagged
   Styles are in src/crypto.add.css and use the theme variables, so every picture follows the light and dark themes. */
(function () {
  'use strict';
  if (!window.__core) return;
  var K = window.__core, $ = K.$, $$ = K.$$, esc = K.esc, h = K.h, W = window.__widgets = window.__widgets || {};
  var subtle = window.crypto && window.crypto.subtle, enc = new TextEncoder();

  function wrap(title, sub) {
    var r = h('div', { class: 'wg cx' });
    r.innerHTML = '<h4>' + esc(title) + '</h4>' + (sub ? '<p class="sub">' + sub + '</p>' : '');
    return r;
  }
  function tabBar(items, cur) {
    return '<div class="cx-tabs" role="tablist">' + items.map(function (t) { return '<button type="button" role="tab" data-t="' + t[0] + '" aria-selected="' + (t[0] === cur) + '"' + (t[0] === cur ? ' class="on"' : '') + '>' + esc(t[1]) + '</button>'; }).join('') + '</div>';
  }
  function chipRow(items, cur, attr) {
    return items.map(function (it) { return '<button type="button" class="chip' + (it[0] === cur ? ' on' : '') + '" ' + attr + '="' + esc(String(it[0])) + '" aria-pressed="' + (it[0] === cur) + '">' + esc(it[1]) + '</button>'; }).join('');
  }
  var hex = function (u8) { return Array.prototype.map.call(new Uint8Array(u8), function (x) { return ('0' + x.toString(16)).slice(-2); }).join(''); };

  /* ---- a synchronous SHA-256, so the mining and Merkle labs can hash thousands of times without awaiting ---- */
  var K256 = [], H0 = [];
  (function () { var c = 2, n = 0; while (n < 64) { var p = true, i; for (i = 2; i * i <= c; i++) if (c % i === 0) { p = false; break; } if (p) { if (n < 8) H0.push((Math.pow(c, 1 / 2) % 1) * 4294967296 | 0); K256.push((Math.pow(c, 1 / 3) % 1) * 4294967296 | 0); n++; } c++; } })();
  function sha256b(bytes) {
    var n = bytes.length, words = [], i, total;
    for (i = 0; i < n; i++) words[i >> 2] |= bytes[i] << (24 - (i % 4) * 8);
    words[n >> 2] |= 0x80 << (24 - (n % 4) * 8);
    total = (((n + 8) >> 6) + 1) << 4;
    for (i = 0; i < total; i++) if (words[i] === undefined) words[i] = 0;
    words[total - 1] = n * 8;
    var H = H0.slice(), w = new Array(64), off, a, b, c, d, e, f, g, hh, t1, t2, g0, g1;
    for (off = 0; off < total; off += 16) {
      for (i = 0; i < 64; i++) {
        if (i < 16) w[i] = words[off + i];
        else { g0 = w[i - 15]; g1 = w[i - 2]; w[i] = (w[i - 16] + (((g0 >>> 7) | (g0 << 25)) ^ ((g0 >>> 18) | (g0 << 14)) ^ (g0 >>> 3)) + w[i - 7] + (((g1 >>> 17) | (g1 << 15)) ^ ((g1 >>> 19) | (g1 << 13)) ^ (g1 >>> 10))) | 0; }
      }
      a = H[0]; b = H[1]; c = H[2]; d = H[3]; e = H[4]; f = H[5]; g = H[6]; hh = H[7];
      for (i = 0; i < 64; i++) {
        t1 = (hh + (((e >>> 6) | (e << 26)) ^ ((e >>> 11) | (e << 21)) ^ ((e >>> 25) | (e << 7))) + ((e & f) ^ (~e & g)) + K256[i] + w[i]) | 0;
        t2 = ((((a >>> 2) | (a << 30)) ^ ((a >>> 13) | (a << 19)) ^ ((a >>> 22) | (a << 10))) + ((a & b) ^ (a & c) ^ (b & c))) | 0;
        hh = g; g = f; f = e; e = (d + t1) | 0; d = c; c = b; b = a; a = (t1 + t2) | 0;
      }
      H[0] = (H[0] + a) | 0; H[1] = (H[1] + b) | 0; H[2] = (H[2] + c) | 0; H[3] = (H[3] + d) | 0; H[4] = (H[4] + e) | 0; H[5] = (H[5] + f) | 0; H[6] = (H[6] + g) | 0; H[7] = (H[7] + hh) | 0;
    }
    return H.map(function (x) { return ('0000000' + (x >>> 0).toString(16)).slice(-8); }).join('');
  }
  var sha = function (s) { return sha256b(enc.encode(s)); };
  window.__cxHash = { sha256b: sha256b };   // also used by the Hash Collisions labs (src/ws-9-fmt-b.js)
  function unhex(s) { var o = new Uint8Array(s.length / 2), i; for (i = 0; i < o.length; i++) o[i] = parseInt(s.substr(i * 2, 2), 16); return o; }
  function hpair(x, y) { var a = unhex(x), b = unhex(y), o = new Uint8Array(a.length + b.length); o.set(a); o.set(b, a.length); return sha256b(o); }   // hash the two raw 32-byte digests joined

  /* ================= sigflow ================= */
  W.sigflow = function () {
    var r = wrap('Sign and verify in your browser', 'Real signatures from Web Crypto. Choose an algorithm, sign a message, then tamper with the message or use the wrong key and watch verification fail. Compare the sizes and the time.');
    var ALGS = {
      ed: { name: 'Ed25519', gen: function () { return subtle.generateKey('Ed25519', true, ['sign', 'verify']); }, alg: 'Ed25519', pubFmt: 'raw' },
      ec: { name: 'ECDSA P-256 + SHA-256', gen: function () { return subtle.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, true, ['sign', 'verify']); }, alg: { name: 'ECDSA', hash: 'SHA-256' }, pubFmt: 'raw' },
      rsa: { name: 'RSA-PSS 2048 + SHA-256', gen: function () { return subtle.generateKey({ name: 'RSA-PSS', modulusLength: 2048, publicExponent: new Uint8Array([1, 0, 1]), hash: 'SHA-256' }, true, ['sign', 'verify']); }, alg: { name: 'RSA-PSS', saltLength: 32 }, pubFmt: 'spki' }
    };
    var st = { a: 'ed', msg: 'netkit 1.4.2 sha256=9f2ce71a', tamper: false, wrong: false };
    var b = h('div', { html: '<div class="cx-row"><label class="cx-l">Algorithm <select id="alg" aria-label="algorithm"><option value="ed">Ed25519</option><option value="ec">ECDSA P-256</option><option value="rsa">RSA-PSS 2048</option></select></label><label class="cx-l">Message <input type="text" id="msg" spellcheck="false" autocomplete="off" aria-label="message"></label></div>' +
      '<div class="cx-row"><button type="button" class="btn" id="sign">Generate a key pair and sign</button><label class="cx-l cx-inline"><input type="checkbox" id="tam"> change the message after signing</label><label class="cx-l cx-inline"><input type="checkbox" id="wrong"> verify with a different key</label></div><div id="o" class="cx-out" aria-live="polite"></div>' });
    r.appendChild(b);
    if (!subtle) { $('#o', b).textContent = 'This browser blocks the Web Crypto API here (it needs https or localhost).'; return r; }
    var last = null;
    function verifyNow() {
      if (!last) return;
      var a = ALGS[st.a], data = enc.encode(st.msg + (st.tamper ? '!' : '')), key = st.wrong ? last.other.publicKey : last.kp.publicKey, t0 = performance.now();
      subtle.verify(a.alg, key, last.sig, data).then(function (ok) {
        var t = performance.now() - t0;
        $('#vr', b).innerHTML = '<b class="' + (ok ? 'cx-ok' : 'cx-bad') + '" data-verify="' + ok + '">' + (ok ? '✓ Signature valid' : '✗ Signature INVALID') + '</b> <span class="cx-note">verified in ' + t.toFixed(2) + ' ms. ' +
          (ok ? 'Message and key match the signature.' : st.wrong ? 'The signature was made with a different private key: the public key does not match.' : 'The message is not the one that was signed: even one extra character changes the hash, and the signature no longer fits.') + '</span>';
      });
    }
    $('#sign', b).onclick = function () {
      var a = ALGS[st.a], btn = $('#sign', b); btn.disabled = true; $('#o', b).innerHTML = '<span class="cx-note">Generating keys…</span>';
      a.gen().then(function (kp) { return a.gen().then(function (other) { return [kp, other]; }); }).then(function (ks) {
        var kp = ks[0], t0 = performance.now();
        return subtle.sign(a.alg, kp.privateKey, enc.encode(st.msg)).then(function (sig) {
          var t = performance.now() - t0; last = { kp: kp, other: ks[1], sig: sig };
          return subtle.exportKey(a.pubFmt, kp.publicKey).then(function (pub) {
            $('#o', b).innerHTML = '<table class="cx-tbl"><tr><th>Algorithm</th><td>' + esc(a.name) + '</td></tr><tr><th>Public key</th><td><span data-pub>' + pub.byteLength + '</span> bytes</td></tr><tr><th>Signature</th><td><b data-sig>' + sig.byteLength + '</b> bytes <span class="mono cx-dim">' + hex(sig).slice(0, 32) + '…</span></td></tr><tr><th>Time to sign</th><td>' + t.toFixed(2) + ' ms</td></tr></table><div id="vr"></div>';
            verifyNow();
          });
        });
      }).catch(function (e) { $('#o', b).innerHTML = '<p class="cx-bad">' + esc(a.name) + ' is not available in this browser (' + esc(e.name) + ').</p>'; }).then(function () { btn.disabled = false; });
    };
    b.addEventListener('input', function (e) { if (e.target.id === 'msg') { st.msg = e.target.value; last = null; $('#o', b).innerHTML = ''; } });
    b.addEventListener('change', function (e) {
      if (e.target.id === 'alg') { st.a = e.target.value; last = null; $('#o', b).innerHTML = ''; }
      if (e.target.id === 'tam') { st.tamper = e.target.checked; verifyNow(); }
      if (e.target.id === 'wrong') { st.wrong = e.target.checked; verifyNow(); }
    });
    $('#msg', b).value = st.msg;
    return r;
  };

  /* ================= pkichain ================= */
  function nameMatches(pat, host) {
    var p = pat.toLowerCase().split('.'), q = host.toLowerCase().split('.');
    return p.length === q.length && p.every(function (x, i) { return x === q[i] || (i === 0 && x === '*'); });
  }
  var PKI = {
    good: { label: 'A good chain', note: 'The server sends its certificate and the intermediate; the root is already in the trust store.' },
    nointer: { label: 'Missing intermediate', note: 'The server sent only its own certificate. The client has the root but cannot find the intermediate that signed the leaf.' },
    expired: { label: 'Expired leaf', note: 'The leaf expired on 2026-01-30, and nobody renewed it.' },
    host: { label: 'Wrong host name', note: 'The certificate is valid, but not for the name you asked for.' },
    self: { label: 'Self-signed', note: 'The server presents a certificate that signed itself. Nothing ties it to a trusted root.' },
    untrusted: { label: 'Untrusted root', note: 'A complete, correct chain to a private root that this device has never been told to trust.' },
    revoked: { label: 'Revoked leaf', note: 'The CA has revoked the leaf (its key was reported stolen).' },
    notca: { label: 'Intermediate is not a CA', note: 'The "intermediate" certificate has CA:FALSE, so it must not be used to sign other certificates.' }
  };
  function pkiBuild(key) {
    var root = { subject: 'Lab Root CA', issuer: 'Lab Root CA', key: 'R', signed_with: 'R', nb: '2026-01-01', na: '2036-01-01', ca: true, san: [] },
      inter = { subject: 'Lab Issuing CA', issuer: 'Lab Root CA', key: 'I', signed_with: 'R', nb: '2026-01-01', na: '2031-01-01', ca: true, san: [] },
      leaf = { subject: 'app.lab.example', issuer: 'Lab Issuing CA', key: 'L', signed_with: 'I', nb: '2026-11-01', na: '2027-01-30', ca: false, san: ['app.lab.example', '*.apps.lab.example'] };
    var sent = [leaf, inter], trusted = ['R'], store = [root], host = 'app.lab.example', today = '2026-11-29';
    if (key === 'nointer') sent = [leaf];
    if (key === 'expired') { leaf.nb = '2025-10-01'; leaf.na = '2026-01-30'; }
    if (key === 'host') host = 'api.v2.lab.example';
    if (key === 'self') { leaf = { subject: 'app.lab.example', issuer: 'app.lab.example', key: 'L', signed_with: 'L', nb: '2026-11-01', na: '2027-01-30', ca: false, san: ['app.lab.example'] }; sent = [leaf]; }
    if (key === 'untrusted') { sent = [leaf, inter, root]; store = []; trusted = []; }
    if (key === 'revoked') leaf.revoked = true;
    if (key === 'notca') inter.ca = false;
    return { sent: sent, store: store, trusted: trusted, host: host, today: today };
  }
  function pkiValidate(sc) {
    var steps = [], all = sc.sent.concat(sc.store), path = [sc.sent[0]], cur = sc.sent[0], i, found, anchor = null;
    while (path.length < 6) {
      if (cur.issuer === cur.subject && cur.key === cur.signed_with) { anchor = cur; break; }
      found = all.filter(function (c) { return c !== cur && c.key === cur.signed_with && c.subject === cur.issuer; })[0];
      if (!found) break; path.push(found); cur = found;
    }
    var rootOK = anchor && sc.trusted.indexOf(anchor.key) >= 0 && sc.store.indexOf(anchor) >= 0;
    var s1 = { n: 1, title: 'Build a path from the leaf to a trust anchor' };
    if (!anchor) { s1.ok = false; s1.msg = 'No certificate found for the issuer "' + cur.issuer + '".'; s1.err = ['curl: (60) SSL certificate problem: unable to get local issuer certificate', 'Chrome: NET::ERR_CERT_AUTHORITY_INVALID']; }
    else if (!rootOK) { s1.ok = false; s1.msg = 'The path ends at "' + anchor.subject + '", which is ' + (anchor.subject === sc.sent[0].subject ? 'the certificate itself (self-signed)' : 'not in the trust store') + '.'; s1.err = [anchor.subject === sc.sent[0].subject ? 'curl: (60) SSL certificate problem: self-signed certificate' : 'curl: (60) SSL certificate problem: unable to get issuer certificate', 'Chrome: NET::ERR_CERT_AUTHORITY_INVALID']; }
    else { s1.ok = true; s1.msg = path.map(function (c) { return c.subject; }).join(' → ') + ' (trusted root).'; }
    steps.push(s1);
    steps.push({ n: 2, title: 'Check each signature up the path', ok: !!anchor, msg: anchor ? 'Each certificate\'s issuer and signing key match the next certificate\'s subject and key.' : 'Cannot be checked: the issuer\'s certificate is missing.' });
    var bad = path.filter(function (c) { return !(c.nb <= sc.today && sc.today <= c.na); })[0];
    steps.push({ n: 3, title: 'Check validity dates against today (' + sc.today + ')', ok: !bad, msg: bad ? '"' + bad.subject + '" is valid ' + bad.nb + ' to ' + bad.na + ': ' + (sc.today > bad.na ? 'expired.' : 'not yet valid.') : 'Every certificate is within its dates.', err: bad ? ['curl: (60) SSL certificate problem: certificate has expired', 'Chrome: NET::ERR_CERT_DATE_INVALID'] : null });
    var nc = path.slice(1).filter(function (c) { return !c.ca; })[0];
    steps.push({ n: 4, title: 'Check that every issuer is allowed to issue (CA:TRUE)', ok: !nc, msg: nc ? '"' + nc.subject + '" has CA:FALSE but signed a certificate.' : 'All issuing certificates are CAs.', err: nc ? ['OpenSSL: verify error: invalid CA certificate', 'Chrome: NET::ERR_CERT_INVALID'] : null });
    var nm = sc.sent[0].san.some(function (n) { return nameMatches(n, sc.host); });
    steps.push({ n: 5, title: 'Check the host name "' + sc.host + '" against the subjectAltName', ok: nm, msg: nm ? 'Matched one of: ' + sc.sent[0].san.join(', ') + '.' : 'Not matched by: ' + sc.sent[0].san.join(', ') + '. (A wildcard covers exactly one label.)', err: nm ? null : ['curl: (60) SSL: no alternative certificate subject name matches target host name \'' + sc.host + '\'', 'Chrome: NET::ERR_CERT_COMMON_NAME_INVALID'] });
    var rv = path.filter(function (c) { return c.revoked; })[0];
    steps.push({ n: 6, title: 'Check revocation (CRL, OCSP or a pushed list)', ok: !rv, msg: rv ? '"' + rv.subject + '" has been revoked by its issuer.' : 'No certificate on the path is revoked.', err: rv ? ['curl: (60) SSL certificate problem: certificate revoked', 'Chrome: NET::ERR_CERT_REVOKED'] : null });
    return { steps: steps, path: path, anchor: anchor };
  }
  W.pkichain = function () {
    var r = wrap('Is this certificate chain valid?', 'Pick a scenario. The lab runs the checks a TLS client runs, in order, and shows the first that fails with the error curl and a browser would print. Then change the host name or the date and watch the result change.');
    var st = { sc: 'good', host: null, today: null };
    var b = h('div', { html: '<div class="cx-chips" id="scs" role="group" aria-label="scenarios">' + chipRow(Object.keys(PKI).map(function (k) { return [k, PKI[k].label]; }), 'good', 'data-sc') + '</div><p class="cx-note" id="nt"></p>' +
      '<div class="cx-row"><label class="cx-l">Host name asked for <input type="text" id="host" spellcheck="false" autocomplete="off" aria-label="host name"></label><label class="cx-l">Today <input type="text" id="today" spellcheck="false" autocomplete="off" aria-label="today, as YYYY-MM-DD"></label></div><div id="chain" class="cx-chain"></div><ol class="cx-steps" id="steps"></ol><div id="res" class="cx-res" aria-live="polite"></div>' });
    r.appendChild(b);
    var base;
    function load(k) { st.sc = k; base = pkiBuild(k); st.host = base.host; st.today = base.today; $('#host', b).value = st.host; $('#today', b).value = st.today; $('#nt', b).textContent = PKI[k].note; $$('#scs .chip', b).forEach(function (c) { var on = c.getAttribute('data-sc') === k; c.classList.toggle('on', on); c.setAttribute('aria-pressed', on); }); draw(); }
    function draw() {
      var sc = { sent: base.sent, store: base.store, trusted: base.trusted, host: st.host, today: st.today }, v = pkiValidate(sc);
      var all = sc.sent.slice(); if (v.anchor && all.indexOf(v.anchor) < 0) all.push(v.anchor);
      $('#chain', b).innerHTML = all.map(function (c, i) { var isStore = sc.store.indexOf(c) >= 0, bad = v.steps[2].ok === false && !(c.nb <= st.today && st.today <= c.na); return '<div class="cx-cert' + (c.revoked ? ' rev' : '') + (bad ? ' bad' : '') + '"><b>' + esc(c.subject) + '</b><small>issued by ' + esc(c.issuer) + '</small><small>' + esc(c.nb) + ' → ' + esc(c.na) + '</small><small>' + (c.ca ? 'CA' : 'end entity') + (isStore ? ' · in your trust store' : ' · sent by the server') + (c.revoked ? ' · REVOKED' : '') + '</small></div>' + (i < all.length - 1 ? '<span class="cx-arrow" aria-hidden="true">←</span>' : ''); }).join('');
      var failed = null; v.steps.forEach(function (s) { if (!s.ok && !failed) failed = s; });
      $('#steps', b).innerHTML = v.steps.map(function (s) { return '<li class="' + (s.ok ? 'ok' : 'no') + '" data-step="' + s.n + '" data-ok="' + s.ok + '"><b>' + (s.ok ? '✓' : '✗') + ' ' + esc(s.title) + '</b><span>' + esc(s.msg) + '</span></li>'; }).join('');
      $('#res', b).innerHTML = failed ? '<div class="cx-bad-box" data-result="fail"><b>Connection refused.</b> Step ' + failed.n + ' failed.' + (failed.err ? '<pre class="mono">' + failed.err.map(esc).join('\n') + '</pre>' : '') + '</div>' : '<div class="cx-ok-box" data-result="ok"><b>Chain valid.</b> The padlock appears. The client would now check the server\'s CertificateVerify signature and carry on with the handshake.</div>';
    }
    b.addEventListener('click', function (e) { var c = e.target.closest('[data-sc]'); if (c) load(c.getAttribute('data-sc')); });
    b.addEventListener('input', function (e) { if (e.target.id === 'host') { st.host = e.target.value.trim(); draw(); } if (e.target.id === 'today') { st.today = e.target.value.trim(); draw(); } });
    load('good');
    return r;
  };

  /* ================= chainlab ================= */
  W.chainlab = function (args) {
    var r = wrap('Hash chain and proof of work', '<b>Chain</b>: edit a block and watch every link after it break; mine to repair them. <b>Mine</b>: set the difficulty and search for a nonce yourself. Hashes are SHA-256 of <code>index|previous hash|data|nonce</code>.');
    var tab = (args && args.tab) || 'chain', ZEROS = 3, GENESIS = new Array(65).join('0');
    var data = ['alice pays bob 5', 'bob pays carol 2', 'carol pays dan 1', 'dan pays erin 1'], nonces = [496, 5179, 858, 0];
    var b = h('div', { html: tabBar([['chain', 'Chain'], ['mine', 'Mine']], tab) + '<div id="pane"></div>' });
    r.appendChild(b);
    var pane = $('#pane', b), timer = null;
    function bh(i, prev) { return sha(i + '|' + prev + '|' + data[i] + '|' + nonces[i]); }
    function mineBlock(i, prev) { var n = 0, z = new Array(ZEROS + 1).join('0'); while (sha(i + '|' + prev + '|' + data[i] + '|' + n).slice(0, ZEROS) !== z) n++; nonces[i] = n; }
    function chain() {
      pane.innerHTML = '<p class="cx-note">A block is <b>valid</b> when its hash starts with <b>' + ZEROS + ' zeros</b> and its "previous hash" matches the block before it.</p><div class="cx-blocks" id="bl"></div><div class="cx-row"><button type="button" class="btn" id="mineall">Mine every invalid block</button><button type="button" class="btn sec" id="reset">Reset</button></div><p class="cx-note" id="sum" aria-live="polite"></p>';
      $('#bl', pane).innerHTML = data.map(function (_, i) { return '<div class="cx-block" data-i="' + i + '"><h5>Block ' + i + '</h5><label>Data <textarea rows="2" data-d="' + i + '" spellcheck="false" aria-label="data of block ' + i + '"></textarea></label><dl><dt>previous</dt><dd class="mono" data-prev></dd><dt>nonce</dt><dd class="mono" data-nonce></dd><dt>hash</dt><dd class="mono" data-hash></dd></dl><span class="cx-flag" data-flag></span></div>'; }).join('');
      $$('#bl textarea', pane).forEach(function (t) { t.value = data[+t.getAttribute('data-d')]; });
      function refresh() {
        var prev = GENESIS, bad = -1, z = new Array(ZEROS + 1).join('0');
        data.forEach(function (_, i) {
          var el = $('#bl [data-i="' + i + '"]', pane), hsh = bh(i, prev), workOK = hsh.slice(0, ZEROS) === z;
          var ok = workOK && (bad < 0), firstBad = !ok && bad < 0; if (firstBad) bad = i;
          el.className = 'cx-block ' + (ok ? 'ok' : 'bad'); el.setAttribute('data-valid', ok);
          $('[data-prev]', el).textContent = prev.slice(0, 12) + '…'; $('[data-nonce]', el).textContent = nonces[i]; $('[data-hash]', el).innerHTML = '<b>' + hsh.slice(0, ZEROS) + '</b>' + hsh.slice(ZEROS, 12) + '…';
          $('[data-flag]', el).textContent = ok ? '✓ valid' : firstBad ? '✗ no proof of work: its hash lost the leading zeros' : '✗ invalid: block ' + bad + ' changed, so this block\'s previous hash changed too';
          prev = hsh;
        });
        $('#sum', pane).textContent = bad < 0 ? 'The whole chain is valid.' : 'First invalid block: ' + bad + '. Every block from there on is invalid, because each one commits to the hash of the one before.';
        $('#sum', pane).setAttribute('data-first-bad', bad);
      }
      pane.oninput = function (e) { var d = e.target.getAttribute && e.target.getAttribute('data-d'); if (d !== null && d !== undefined) { data[+d] = e.target.value; refresh(); } };
      pane.onclick = function (e) {
        if (e.target.id === 'mineall') { var prev = GENESIS, z = new Array(ZEROS + 1).join('0'); data.forEach(function (_, i) { if (bh(i, prev).slice(0, ZEROS) !== z) mineBlock(i, prev); prev = bh(i, prev); }); refresh(); }
        if (e.target.id === 'reset') { data = ['alice pays bob 5', 'bob pays carol 2', 'carol pays dan 1', 'dan pays erin 1']; nonces = [496, 5179, 858, 0]; chain(); }
      };
      mineBlock(3, bh(2, bh(1, bh(0, GENESIS)))); refresh();
    }
    function mine() {
      pane.innerHTML = '<div class="cx-row"><label class="cx-l">Difficulty: leading zero hex digits <b id="dv" class="mono"></b><input type="range" id="diff" min="1" max="5" aria-label="difficulty"></label><label class="cx-l">Data <input type="text" id="md" spellcheck="false" autocomplete="off" aria-label="block data"></label></div>' +
        '<div class="cx-row"><button type="button" class="btn" id="go">Mine</button><span class="cx-note" id="ms" aria-live="polite"></span></div><div class="cx-out" id="mo"></div>';
      var st = { d: 3, data: 'hello' }; $('#diff', pane).value = st.d; $('#md', pane).value = st.data; $('#dv', pane).textContent = st.d;
      function note() { $('#ms', pane).textContent = 'Expected: about 16^' + st.d + ' = ' + Math.pow(16, st.d).toLocaleString() + ' hashes.'; } note();
      pane.oninput = function (e) { if (e.target.id === 'diff') { st.d = +e.target.value; $('#dv', pane).textContent = st.d; note(); } if (e.target.id === 'md') st.data = e.target.value; };
      pane.onclick = function (e) {
        if (e.target.id !== 'go') return;
        var btn = e.target; if (timer) { clearTimeout(timer); timer = null; btn.textContent = 'Mine'; return; }
        var n = 0, t0 = performance.now(), z = new Array(st.d + 1).join('0'); btn.textContent = 'Stop';
        (function chunk() {
          var end = n + 4000, hs;
          for (; n < end; n++) { hs = sha(st.data + '|' + n); if (hs.slice(0, st.d) === z) { var ms = performance.now() - t0; timer = null; btn.textContent = 'Mine';
            $('#mo', pane).innerHTML = '<table class="cx-tbl" data-mined><tr><th>Nonce found</th><td data-nonce><b>' + n + '</b></td></tr><tr><th>Hash</th><td class="mono"><b>' + hs.slice(0, st.d) + '</b>' + hs.slice(st.d, 40) + '…</td></tr><tr><th>Hashes tried</th><td>' + (n + 1).toLocaleString() + '</td></tr><tr><th>Time</th><td>' + Math.round(ms) + ' ms (' + Math.round((n + 1) / Math.max(ms, 1) * 1000).toLocaleString() + ' hashes per second here)</td></tr><tr><th>To verify</th><td>one hash</td></tr></table><p class="cx-note">Finding the nonce took ' + (n + 1).toLocaleString() + ' hashes; checking it takes one. Each extra zero costs about 16 times more work. Real Bitcoin mining needs around 19 zero hex digits more than this lab and does trillions of hashes per second in special chips.</p>'; return; } }
          $('#ms', pane).textContent = 'Tried ' + n.toLocaleString() + ' nonces…'; timer = setTimeout(chunk, 0);
        })();
      };
    }
    function show() {
      if (timer) { clearTimeout(timer); timer = null; }
      $$('.cx-tabs button', b).forEach(function (x) { var on = x.getAttribute('data-t') === tab; x.classList.toggle('on', on); x.setAttribute('aria-selected', on); });
      pane.oninput = pane.onclick = null; (tab === 'chain' ? chain : mine)();
    }
    $('.cx-tabs', b).addEventListener('click', function (e) { var t = e.target.closest('[data-t]'); if (t) { tab = t.getAttribute('data-t'); show(); } });
    show();
    return r;
  };

  /* ================= merkle ================= */
  W.merkle = function () {
    var r = wrap('Merkle tree and inclusion proof', 'Edit any transaction and the root changes. Click a leaf to see its proof: the sibling hashes you need to recompute the root. Eight leaves need only three hashes.');
    var leaves = ['alice>bob:5', 'bob>carol:2', 'carol>dan:1', 'dan>erin:1', 'erin>alice:3', 'frank>gina:7', 'gina>hugo:2', 'hugo>frank:4'], sel = 2;
    var b = h('div', { html: '<div id="tree" class="cx-tree"></div><p class="cx-note" id="pf" aria-live="polite"></p>' });
    r.appendChild(b);
    function levels() { var lv = [leaves.map(function (x) { return sha(x); })]; while (lv[lv.length - 1].length > 1) { var p = lv[lv.length - 1], n = []; for (var i = 0; i < p.length; i += 2) n.push(hpair(p[i], p[i + 1])); lv.push(n); } return lv; }
    function draw(keepFocus) {
      var lv = levels(), path = [], sib = [], idx = sel, l;
      for (l = 0; l < lv.length - 1; l++) { path.push([l, idx]); sib.push([l, idx ^ 1]); idx >>= 1; } path.push([lv.length - 1, 0]);
      var isP = function (L, i) { return path.some(function (p) { return p[0] === L && p[1] === i; }); }, isS = function (L, i) { return sib.some(function (p) { return p[0] === L && p[1] === i; }); };
      var o = '', L, i;
      for (L = lv.length - 1; L >= 0; L--) { o += '<div class="cx-lvl" data-lvl="' + L + '">' + lv[L].map(function (hh, k) { var cls = isP(L, k) ? 'path' : isS(L, k) ? 'sib' : ''; return '<div class="cx-node ' + cls + (L === lv.length - 1 ? ' root' : '') + '"' + (L === 0 ? ' data-leaf="' + k + '" role="button" tabindex="0" aria-label="leaf ' + k + '"' : '') + '><code>' + hh.slice(0, 6) + '</code>' + (L === 0 ? '<input type="text" value="' + esc(leaves[k]) + '" title="' + esc(leaves[k]) + '" data-l="' + k + '" aria-label="transaction ' + k + '" spellcheck="false">' : '') + '</div>'; }).join('') + '</div>'; }
      if (!keepFocus) $('#tree', b).innerHTML = o; else { var act = document.activeElement && document.activeElement.getAttribute('data-l'); $('#tree', b).innerHTML = o; if (act !== null && act !== undefined) { var inp = $('#tree [data-l="' + act + '"]', b); if (inp) { inp.focus(); inp.setSelectionRange(inp.value.length, inp.value.length); } } }
      var h0 = lv[0][sel], steps = [], idx2 = sel, cur = h0, l2;
      for (l2 = 0; l2 < lv.length - 1; l2++) { var s = lv[l2][idx2 ^ 1]; steps.push(s.slice(0, 6)); cur = (idx2 % 2 === 0) ? hpair(cur, s) : hpair(s, cur); idx2 >>= 1; }
      $('#pf', b).innerHTML = 'Root <b class="mono" data-root>' + lv[lv.length - 1][0].slice(0, 12) + '…</b>. Proof for leaf <b>' + sel + '</b> (<code>' + esc(leaves[sel]) + '</code>): <b data-proof-len>' + steps.length + '</b> sibling hashes <span class="mono">' + steps.join(', ') + '</span>. Recomputing from the leaf up gives <b class="mono">' + cur.slice(0, 12) + '…</b>: <b class="cx-ok" data-match>' + (cur === lv[lv.length - 1][0] ? 'matches the root ✓' : 'mismatch') + '</b>. Highlighted: your leaf and the path to the root (blue), and the siblings you must be given (amber).';
    }
    b.addEventListener('input', function (e) { var k = e.target.getAttribute && e.target.getAttribute('data-l'); if (k !== null && k !== undefined) { leaves[+k] = e.target.value; draw(true); } });
    b.addEventListener('click', function (e) { var n = e.target.closest('[data-leaf]'); if (n && e.target.tagName !== 'INPUT') { sel = +n.getAttribute('data-leaf'); draw(false); } else if (e.target.tagName === 'INPUT' && e.target.getAttribute('data-l') !== null) { sel = +e.target.getAttribute('data-l'); draw(true); } });
    b.addEventListener('keydown', function (e) { var n = e.target.closest && e.target.closest('[data-leaf]'); if (n && e.target.tagName !== 'INPUT' && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); sel = +n.getAttribute('data-leaf'); draw(false); } });
    draw(false);
    return r;
  };

  /* ================= fwlab ================= */
  function ipToInt(ip) { return ip.split('.').reduce(function (a, o) { return (a * 256) + (+o); }, 0); }
  function inNet(ip, net) { if (net === 'any') return true; var p = net.split('/'), bits = +p[1]; return Math.floor(ipToInt(ip) / Math.pow(2, 32 - bits)) === Math.floor(ipToInt(p[0]) / Math.pow(2, 32 - bits)); }
  W.fwlab = function () {
    var r = wrap('Firewall rules: first match wins', 'Reorder the rules, pick a packet and send it. Turn on <b>stateful</b> and see how the reply to an outbound connection is let back in. The last line is always default deny.');
    var RULES = [['allow', 'tcp', 'any', '10.0.0.5/32', 443, 'the public web server'], ['allow', 'tcp', '10.0.1.0/24', '10.0.0.5/32', 22, 'ssh from the admin subnet only'], ['deny', 'any', 'any', '10.0.0.0/24', null, 'nothing else may reach the server network'], ['allow', 'any', '10.0.0.0/24', 'any', null, 'the server network may talk out']];
    var PK = { web: ['web request from the internet', '203.0.113.9', '10.0.0.5', 'tcp', 443, 51000], ssh: ['ssh from the internet', '203.0.113.9', '10.0.0.5', 'tcp', 22, 51001], adm: ['ssh from the admin subnet', '10.0.1.7', '10.0.0.5', 'tcp', 22, 51002], db: ['database port from the internet', '203.0.113.9', '10.0.0.5', 'tcp', 3306, 51003], out: ['server asks an update host (outbound)', '10.0.0.9', '198.51.100.4', 'tcp', 443, 51514], rep: ['the update host replies', '198.51.100.4', '10.0.0.9', 'tcp', 51514, 443] };
    var st = { stateful: false, pk: 'web', rules: RULES.map(function (x) { return x.slice(); }), state: [], log: [] };
    var b = h('div', { html: '<div class="cx-rules-scroll" role="region" aria-label="firewall rules" tabindex="0"><table class="cx-tbl cx-rules" id="rt"></table></div><div class="cx-row"><label class="cx-l">Packet <select id="pk" aria-label="packet">' + Object.keys(PK).map(function (k) { return '<option value="' + k + '">' + PK[k][0] + '</option>'; }).join('') + '</select></label><label class="cx-l cx-inline"><input type="checkbox" id="sf"> stateful (track connections)</label><button type="button" class="btn" id="send">Send the packet</button><button type="button" class="btn sec" id="rs">Reset</button></div><div id="res" class="cx-res" aria-live="polite"></div><div id="stt" class="cx-note"></div>' });
    r.appendChild(b);
    function drawRules(hit) {
      $('#rt', b).innerHTML = '<tr><th>#</th><th>action</th><th>proto</th><th>source</th><th>destination</th><th>port</th><th></th></tr>' + st.rules.map(function (x, i) { return '<tr class="' + (hit === i ? 'hit' : '') + '" data-rule="' + i + '"><td>' + (i + 1) + '</td><td class="' + (x[0] === 'allow' ? 'cx-ok' : 'cx-bad') + '">' + x[0] + '</td><td>' + x[1] + '</td><td class="mono">' + x[2] + '</td><td class="mono">' + x[3] + '</td><td>' + (x[4] === null ? 'any' : x[4]) + '</td><td class="cx-mv"><button type="button" class="chip" data-up="' + i + '" aria-label="move rule ' + (i + 1) + ' up"' + (i === 0 ? ' disabled' : '') + '>▲</button><button type="button" class="chip" data-dn="' + i + '" aria-label="move rule ' + (i + 1) + ' down"' + (i === st.rules.length - 1 ? ' disabled' : '') + '>▼</button></td></tr>'; }).join('') + '<tr class="' + (hit === -1 ? 'hit' : '') + '"><td>∞</td><td class="cx-bad">deny</td><td colspan="5">everything else (default deny)</td></tr>';
    }
    function decide(p) {
            if (st.stateful && st.state.indexOf(p[1] + '|' + p[5] + '|' + p[2] + '|' + p[4]) >= 0) return { action: 'allow', why: 'it matches a connection in the state table (a reply to something the server started)', hit: null, state: true };
      for (var i = 0; i < st.rules.length; i++) { var x = st.rules[i]; if ((x[1] === 'any' || x[1] === p[3]) && inNet(p[1], x[2]) && inNet(p[2], x[3]) && (x[4] === null || x[4] === p[4])) return { action: x[0], why: 'rule ' + (i + 1) + ' (' + x[5] + ')', hit: i }; }
      return { action: 'deny', why: 'no rule matched: default deny', hit: -1 };
    }
    function drawState() { $('#stt', b).innerHTML = st.stateful ? 'State table: ' + (st.state.length ? st.state.map(function (s) { var q = s.split('|'); return '<code>' + q[0] + ':' + q[1] + ' → ' + q[2] + ':' + q[3] + '</code>'; }).join(' ') : '<i>empty: send the outbound packet first.</i>') : 'Stateless: every packet is judged on its own, so a reply needs a rule of its own.'; }
    b.addEventListener('change', function (e) { if (e.target.id === 'pk') st.pk = e.target.value; if (e.target.id === 'sf') { st.stateful = e.target.checked; drawState(); } });
    b.addEventListener('click', function (e) {
      var up = e.target.getAttribute && e.target.getAttribute('data-up'), dn = e.target.getAttribute && e.target.getAttribute('data-dn');
      if (up !== null && up !== undefined) { var i = +up; st.rules.splice(i - 1, 0, st.rules.splice(i, 1)[0]); drawRules(); $('#res', b).innerHTML = ''; }
      else if (dn !== null && dn !== undefined) { var j = +dn; st.rules.splice(j + 1, 0, st.rules.splice(j, 1)[0]); drawRules(); $('#res', b).innerHTML = ''; }
      if (e.target.id === 'send') {
        var p = PK[st.pk], d = decide(p); drawRules(d.hit);
        if (d.action === 'allow' && st.pk === 'out' && st.stateful) { var sk = p[2] + '|' + p[4] + '|' + p[1] + '|' + p[5]; if (st.state.indexOf(sk) < 0) st.state.push(sk); }
        $('#res', b).innerHTML = '<div class="' + (d.action === 'allow' ? 'cx-ok-box' : 'cx-bad-box') + '" data-decision="' + d.action + '"><b>' + d.action.toUpperCase() + '</b>: ' + esc(p[1]) + ' → ' + esc(p[2]) + ' ' + p[3] + '/' + p[4] + ', ' + esc(d.why) + '.' + (st.pk === 'rep' && d.action === 'deny' ? ' <b>The reply was dropped</b>: the outbound request was allowed, but the broad "deny" in front of the replies blocks them. Turn on stateful, send the outbound packet first, then the reply.' : '') + '</div>'; drawState();
      }
      if (e.target.id === 'rs') { st.rules = RULES.map(function (x) { return x.slice(); }); st.state = []; drawRules(); drawState(); $('#res', b).innerHTML = ''; }
    });
    drawRules(); drawState();
    return r;
  };

  /* ================= tlssuite ================= */
  function parseSuite(name) {
    var rest = name.replace(/^TLS_/, ''), kex = null, auth = null, tls13 = true, right = rest, i;
    if (rest.indexOf('_WITH_') >= 0) { var s = rest.split('_WITH_'), toks = s[0].split('_'); kex = toks[0]; auth = toks.length > 1 ? toks[1] : toks[0]; right = s[1]; tls13 = false; }
    var parts = right.split('_'), digest = parts[parts.length - 1], mid = parts.slice(0, -1), mode = null, M = ['CCM_8', 'GCM', 'CBC', 'CCM', 'POLY1305'];
    for (i = 0; i < M.length; i++) { var w = M[i].split('_').length; if (mid.slice(-w).join('_') === M[i]) { mode = M[i]; mid = mid.slice(0, -w); break; } }
    return { kex: kex, auth: auth, cipher: mid.join('_'), mode: mode, hash: digest, fs: tls13 || kex === 'DHE' || kex === 'ECDHE', aead: ['GCM', 'CCM', 'CCM_8', 'POLY1305'].indexOf(mode) >= 0, tls13: tls13 };
  }
  W.tlssuite = function () {
    var r = wrap('Decode a TLS cipher suite', 'Type or pick a suite name. The decoder splits it into key exchange, authentication, cipher, mode and hash, and says whether it gives forward secrecy and authenticated encryption.');
    var S = ['TLS_AES_256_GCM_SHA384', 'TLS_CHACHA20_POLY1305_SHA256', 'TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384', 'TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256', 'TLS_RSA_WITH_AES_256_CBC_SHA', 'TLS_DHE_RSA_WITH_3DES_EDE_CBC_SHA', 'TLS_RSA_WITH_RC4_128_SHA'];
    var b = h('div', { html: '<label class="cx-l">Cipher suite <input type="text" id="s" spellcheck="false" autocomplete="off" aria-label="cipher suite name"></label><div class="cx-chips" id="ch">' + S.map(function (x) { return '<button type="button" class="chip" data-s="' + x + '">' + x.replace('TLS_', '') + '</button>'; }).join('') + '</div><div id="o" class="cx-out" aria-live="polite"></div>' });
    r.appendChild(b);
    function draw(name) {
      name = name.trim().toUpperCase().replace(/-/g, '_'); if (name && name.indexOf('TLS_') !== 0) name = 'TLS_' + name;
      if (!/^TLS_[A-Z0-9_]+$/.test(name) || name.length < 12) { $('#o', b).innerHTML = '<p class="cx-note">Enter a suite such as <code>TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256</code>.</p>'; return; }
      var p = parseSuite(name), reasons = [], bad = false;
      if (/3DES|DES_|RC4|NULL|EXPORT|ANON|MD5|^DES/.test(p.cipher + '_' + name.replace(/^TLS_/, ''))) { bad = true; reasons.push('uses a broken or deprecated cipher or hash (' + p.cipher.replace('_EDE', '') + ')'); }
      if (p.mode === 'CBC') { bad = true; reasons.push('CBC mode is not authenticated: padding-oracle attacks (BEAST, Lucky13, POODLE)'); }
      if (!p.tls13 && p.kex === 'RSA') { bad = true; reasons.push('static RSA key exchange: no forward secrecy, and the Bleichenbacher/ROBOT attacks'); }
      if (!p.fs && !bad) reasons.push('no forward secrecy');
      var verdict = bad ? 'avoid' : (p.fs && p.aead) ? 'good' : 'okay';
      if (verdict === 'good') reasons.push(p.tls13 ? 'TLS 1.3 suite: AEAD only, ephemeral key exchange always' : 'ephemeral key exchange and an AEAD cipher');
      $('#o', b).innerHTML = '<table class="cx-tbl" data-suite><tr><th>Protocol family</th><td>' + (p.tls13 ? 'TLS 1.3 style: key exchange and authentication are negotiated separately (groups and signature algorithms)' : 'TLS 1.2 style: the suite names every part') + '</td></tr><tr><th>Key exchange</th><td data-kex>' + (p.kex ? esc(p.kex) + (p.kex === 'ECDHE' || p.kex === 'DHE' ? ' (ephemeral Diffie-Hellman)' : p.kex === 'RSA' ? ' (the client encrypts the secret to the server\'s RSA key)' : '') : 'ECDHE or DHE, chosen separately') + '</td></tr><tr><th>Authentication</th><td>' + (p.auth ? esc(p.auth) + ' signature' : 'from the certificate\'s signature algorithms') + '</td></tr><tr><th>Bulk cipher</th><td data-cipher>' + esc(p.cipher) + '</td></tr><tr><th>Mode</th><td data-mode>' + esc(p.mode || 'n/a') + (p.aead ? ' (AEAD: encrypts and authenticates)' : p.mode === 'CBC' ? ' (needs a separate MAC)' : '') + '</td></tr><tr><th>Hash</th><td>' + esc(p.hash) + (p.aead ? ' (key derivation and handshake)' : ' (the MAC)') + '</td></tr>' +
        '<tr><th>Forward secrecy</th><td data-fs>' + (p.fs ? '<b class="cx-ok">yes</b>' : '<b class="cx-bad">no</b>') + '</td></tr><tr><th>Authenticated encryption</th><td data-aead>' + (p.aead ? '<b class="cx-ok">yes</b>' : '<b class="cx-bad">no</b>') + '</td></tr><tr><th>Verdict</th><td><b class="cx-' + (verdict === 'good' ? 'ok' : verdict === 'avoid' ? 'bad' : 'warn') + '" data-verdict>' + verdict.toUpperCase() + '</b>: ' + esc(reasons.join('; ')) + '</td></tr></table>';
    }
    b.addEventListener('input', function (e) { if (e.target.id === 's') draw(e.target.value); });
    b.addEventListener('click', function (e) { var c = e.target.closest('[data-s]'); if (c) { var v = 'TLS_' + c.textContent; $('#s', b).value = v; draw(v); } });
    $('#s', b).value = S[2]; draw(S[2]);
    return r;
  };

  /* ================= espbox ================= */
  W.espbox = function () {
    var r = wrap('An ESP packet, to scale', 'Pick the mode and cipher and set the inner packet size. The bar shows every byte the encapsulation adds, the padding, and whether the result fits in the link\'s MTU.');
    var C = { gcm: ['AES-GCM / ChaCha20-Poly1305', 8, 4, 16], sha256: ['AES-CBC + HMAC-SHA-256', 16, 16, 16], sha1: ['AES-CBC + HMAC-SHA-1-96', 16, 16, 12], des3: ['3DES-CBC + HMAC-SHA-1-96 (legacy)', 8, 8, 12] };
    var st = { mode: 'tunnel', c: 'gcm', nat: false, v6: false, size: 1400, mtu: 1500 };
    var b = h('div', { html: '<div class="cx-row"><label class="cx-l">Mode <select id="mode" aria-label="mode"><option value="tunnel">tunnel (gateway to gateway)</option><option value="transport">transport (host to host)</option></select></label><label class="cx-l">Cipher <select id="c" aria-label="cipher">' + Object.keys(C).map(function (k) { return '<option value="' + k + '">' + C[k][0] + '</option>'; }).join('') + '</select></label><label class="cx-l cx-inline"><input type="checkbox" id="nat"> NAT traversal (UDP 4500)</label><label class="cx-l cx-inline"><input type="checkbox" id="v6"> IPv6 outer header</label></div>' +
      '<div class="cx-row"><label class="cx-l">Inner packet (or segment) size <b id="sz" class="mono"></b> bytes <input type="range" id="size" min="1" max="1500" aria-label="inner packet size"></label><label class="cx-l">Link MTU <select id="mtu" aria-label="link MTU"><option>1500</option><option>1492</option><option>1280</option></select></label></div><div id="bar" class="cx-esp" aria-label="packet layout"></div><div id="o" class="cx-out" aria-live="polite"></div>' });
    r.appendChild(b);
    function calc(sz) { var c = C[st.c], iv = c[1], al = c[2], icv = c[3], pad = (((-(sz + 2)) % al) + al) % al; var outer = st.mode === 'tunnel' ? (st.v6 ? 40 : 20) : 0, udp = st.nat ? 8 : 0; return { outer: outer, udp: udp, hdr: 8, iv: iv, data: sz, pad: pad, trl: 2, icv: icv, total: outer + udp + 8 + iv + sz + pad + 2 + icv }; }
    function draw() {
      $('#sz', b).textContent = st.size; $('#size', b).value = st.size; $('#mode', b).value = st.mode; $('#c', b).value = st.c; $('#nat', b).checked = st.nat; $('#v6', b).checked = st.v6; $('#mtu', b).value = String(st.mtu);
      var x = calc(st.size), segs = [['new IP header', x.outer, 'o'], ['UDP', x.udp, 'u'], ['ESP header (SPI + seq)', x.hdr, 'h'], ['IV', x.iv, 'i'], ['inner packet / segment', x.data, 'd'], ['padding', x.pad, 'p'], ['pad length + next header', x.trl, 't'], ['ICV (tag)', x.icv, 'c']].filter(function (s) { return s[1] > 0; });
      var scale = Math.max(x.total, st.mtu);
      $('#bar', b).innerHTML = '<div class="cx-seg-row">' + segs.map(function (s) { return '<span class="cx-seg s-' + s[2] + '" style="width:' + (s[1] / scale * 100) + '%" title="' + s[0] + ': ' + s[1] + ' bytes"></span>'; }).join('') + '<span class="cx-mtu' + (st.mtu / scale > 0.8 ? ' l' : '') + '" style="left:' + (st.mtu / scale * 100) + '%" title="MTU"><i>MTU ' + st.mtu + '</i></span></div><div class="cx-legend">' + segs.map(function (s) { return '<span><i class="s-' + s[2] + '"></i>' + s[0] + ' <b>' + s[1] + '</b></span>'; }).join('') + '</div>';
      var over = x.total - st.size, fits = x.total <= st.mtu, maxp = st.size; while (maxp > 0 && calc(maxp).total > st.mtu) maxp--; if (fits) { var q = st.size; while (q < 1500 && calc(q + 1).total <= st.mtu) q++; maxp = q; }
      $('#o', b).innerHTML = '<table class="cx-tbl"><tr><th>On the wire</th><td><b data-total>' + x.total + '</b> bytes for an inner packet of ' + st.size + ' (<b data-overhead>' + over + '</b> bytes of overhead, <b data-pad>' + x.pad + '</b> of them padding)</td></tr><tr><th>Fits in the ' + st.mtu + '-byte MTU?</th><td><b data-fits="' + fits + '" class="' + (fits ? 'cx-ok' : 'cx-bad') + '">' + (fits ? 'yes' : 'no: the packet would be fragmented or dropped') + '</b></td></tr><tr><th>Largest inner packet that fits</th><td><b data-max>' + maxp + '</b> bytes: set the tunnel MTU (and clamp the TCP MSS) here</td></tr></table>';
    }
    b.addEventListener('input', function (e) { if (e.target.id === 'size') { st.size = +e.target.value; draw(); } });
    b.addEventListener('change', function (e) { var id = e.target.id; if (id === 'mode') st.mode = e.target.value; if (id === 'c') st.c = e.target.value; if (id === 'nat') st.nat = e.target.checked; if (id === 'v6') st.v6 = e.target.checked; if (id === 'mtu') st.mtu = +e.target.value; draw(); });
    draw();
    return r;
  };

  /* ================= ikeneg ================= */
  W.ikeneg = function () {
    var r = wrap('IKEv2 proposal negotiation', 'Each side lists the proposals it will accept. The initiator\'s order is its preference; the responder picks the first one it also supports. Weak algorithms are flagged, and a hardened gateway refuses them.');
    var P = [['aes256gcm16', 'prfsha384', 'ecp384'], ['aes128gcm16', 'prfsha256', 'curve25519'], ['chacha20poly1305', 'prfsha256', 'curve25519'], ['aes256', 'prfsha256', 'modp2048'], ['3des', 'sha1', 'modp1024'], ['aes128', 'md5', 'modp768']];
    var WEAK = ['des', '3des', 'md5', 'sha1', 'modp768', 'modp1024', 'modp1536'];
    var PRE = { modern: [[1, 1, 1, 1, 0, 0], [0, 1, 1, 1, 0, 0], 'Both sides modern'], legacy: [[1, 1, 1, 1, 1, 1], [0, 0, 0, 0, 1, 1], 'Responder has only legacy'], onlyweak: [[0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 1, 0], 'Both agree on 3DES only'], none: [[1, 1, 0, 0, 0, 0], [0, 0, 1, 1, 0, 0], 'No overlap'] };
    var st = { i: PRE.modern[0].slice(), r: PRE.modern[1].slice(), strict: true, pre: 'modern' };
    var weakOf = function (p) { return p.filter(function (x) { return WEAK.indexOf(x) >= 0; }); };
    var b = h('div', { html: '<div class="cx-chips" id="pre">' + chipRow(Object.keys(PRE).map(function (k) { return [k, PRE[k][2]]; }), 'modern', 'data-pre') + '</div><div class="cx-two"><div><h5>Initiator offers (in order of preference)</h5><div id="il"></div></div><div><h5>Responder accepts</h5><div id="rl"></div></div></div><label class="cx-l cx-inline"><input type="checkbox" id="strict" checked> hardened gateway: refuse weak algorithms</label><div id="res" class="cx-res" aria-live="polite"></div>' });
    r.appendChild(b);
    function list(side, id) { return P.map(function (p, k) { var w = weakOf(p); return '<label class="cx-prop' + (w.length ? ' weak' : '') + '"><input type="checkbox" data-side="' + side + '" data-k="' + k + '"' + (st[side][k] ? ' checked' : '') + '> <code>' + p.join(' - ') + '</code>' + (w.length ? ' <em>weak: ' + w.join(', ') + '</em>' : '') + '</label>'; }).join(''); }
    function draw() {
      $('#il', b).innerHTML = list('i'); $('#rl', b).innerHTML = list('r');
      var pick = -1, k;
      for (k = 0; k < P.length; k++) { if (st.i[k] && st.r[k] && !(st.strict && weakOf(P[k]).length)) { pick = k; break; } }
      var anyMutual = P.some(function (_, kk) { return st.i[kk] && st.r[kk]; });
      $('#res', b).innerHTML = pick >= 0 ? '<div class="cx-ok-box" data-result="chosen"><b>IKE_SA_INIT response:</b> the responder chooses <code data-chosen>' + P[pick].join(' - ') + '</code> (the initiator\'s proposal number ' + (pick + 1) + '). The exchange continues with IKE_AUTH.</div>'
        : '<div class="cx-bad-box" data-result="none"><b>NO_PROPOSAL_CHOSEN.</b> ' + (anyMutual ? 'They share a proposal, but it uses weak algorithms and the hardened gateway refuses it.' : 'The two lists have nothing in common: check both configurations and move both to a modern set.') + '</div>';
    }
    b.addEventListener('change', function (e) { var s = e.target.getAttribute('data-side'); if (s) { st[s][+e.target.getAttribute('data-k')] = e.target.checked ? 1 : 0; draw(); } if (e.target.id === 'strict') { st.strict = e.target.checked; draw(); } });
    b.addEventListener('click', function (e) { var c = e.target.closest('[data-pre]'); if (c) { var k = c.getAttribute('data-pre'); st.i = PRE[k][0].slice(); st.r = PRE[k][1].slice(); $$('#pre .chip', b).forEach(function (x) { var on = x === c; x.classList.toggle('on', on); x.setAttribute('aria-pressed', on); }); draw(); } });
    draw();
    return r;
  };
})();
