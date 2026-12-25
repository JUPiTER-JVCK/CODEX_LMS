/* Cryptography part: visual models (src/crypto.add.css). Six labs and a set of message-sequence figures:
   aesstate    one AES round on the real 4x4 state: AddRoundKey, SubBytes, ShiftRows, MixColumns, AddRoundKey
   modeviz     block-cipher modes: change a plaintext block or damage a ciphertext block and see what else changes
   eclab       elliptic curves: chord-and-tangent addition on the real curve, and k*G on a small finite-field curve
   segmentlab  a network of zones: which hosts can an attacker reach, under which policy?
   forklab     the chance that an attacker rewrites history, by hash-power share and confirmations
   cryptoseq   step-through message sequences (uses window.__netviz.seq): dh, mitm, acme, stapling, hybrid, ikev2, login */
(function () {
  'use strict';
  if (!window.__core) return;
  var K = window.__core, $ = K.$, $$ = K.$$, esc = K.esc, h = K.h, W = window.__widgets = window.__widgets || {};

  function wrap(title, sub) { var r = h('div', { class: 'wg cx' }); r.innerHTML = '<h4>' + esc(title) + '</h4>' + (sub ? '<p class="sub">' + sub + '</p>' : ''); return r; }
  function tabBar(items, cur) { return '<div class="cx-tabs" role="tablist">' + items.map(function (t) { return '<button type="button" role="tab" data-t="' + t[0] + '" aria-selected="' + (t[0] === cur) + '"' + (t[0] === cur ? ' class="on"' : '') + '>' + esc(t[1]) + '</button>'; }).join('') + '</div>'; }
  function chipRow(items, cur, attr) { return items.map(function (it) { return '<button type="button" class="chip' + (it[0] === cur ? ' on' : '') + '" ' + attr + '="' + esc(String(it[0])) + '" aria-pressed="' + (it[0] === cur) + '">' + esc(it[1]) + '</button>'; }).join(''); }
  function setOn(root, sel, attr, val) { $$(sel, root).forEach(function (c) { var on = c.getAttribute(attr) === String(val); c.classList.toggle('on', on); c.setAttribute('aria-pressed', on); }); }

  /* ================= aesstate ================= */
  var SBOX = (function () {
    var s = new Array(256), p = 1, q = 1, rotl = function (x, n) { return ((x << n) | (x >> (8 - n))) & 0xff; };
    do { p = p ^ ((p << 1) & 0xff) ^ (p & 0x80 ? 0x1b : 0); q ^= q << 1; q ^= q << 2; q ^= q << 4; q &= 0xff; if (q & 0x80) q ^= 0x09; s[p] = (q ^ rotl(q, 1) ^ rotl(q, 2) ^ rotl(q, 3) ^ rotl(q, 4) ^ 0x63) & 0xff; } while (p !== 1);
    s[0] = 0x63; return s;
  })();
  var xt = function (a) { return ((a << 1) ^ (a & 0x80 ? 0x11b : 0)) & 0xff; };
  function expandKey(key) {
    var w = [], rcon = 1, i, t, j;
    for (i = 0; i < 4; i++) w.push(key.slice(4 * i, 4 * i + 4));
    for (i = 4; i < 44; i++) { t = w[i - 1].slice(); if (i % 4 === 0) { t = [SBOX[t[1]], SBOX[t[2]], SBOX[t[3]], SBOX[t[0]]]; t[0] ^= rcon; rcon = xt(rcon); } w.push(w[i - 4].map(function (b, k) { return b ^ t[k]; })); }
    var rk = []; for (i = 0; i < 11; i++) rk.push([].concat(w[4 * i], w[4 * i + 1], w[4 * i + 2], w[4 * i + 3])); return rk;
  }
  var subBytes = function (s) { return s.map(function (b) { return SBOX[b]; }); };
  var shiftRows = function (s) { var o = [], c, r; for (c = 0; c < 4; c++) for (r = 0; r < 4; r++) o.push(s[r + 4 * ((c + r) % 4)]); return o; };
  var addKey = function (s, k) { return s.map(function (b, i) { return b ^ k[i]; }); };
  function mixColumns(s) { var o = [], c; for (c = 0; c < 4; c++) { var a0 = s[4 * c], a1 = s[4 * c + 1], a2 = s[4 * c + 2], a3 = s[4 * c + 3]; o.push(xt(a0) ^ xt(a1) ^ a1 ^ a2 ^ a3, a0 ^ xt(a1) ^ xt(a2) ^ a2 ^ a3, a0 ^ a1 ^ xt(a2) ^ xt(a3) ^ a3, xt(a0) ^ a0 ^ a1 ^ a2 ^ xt(a3)); } return o; }
  var unhex = function (s) { var o = [], i; for (i = 0; i < s.length; i += 2) o.push(parseInt(s.substr(i, 2), 16)); return o; };
  var hx = function (a) { return a.map(function (b) { return ('0' + b.toString(16)).slice(-2); }).join(''); };
  W.aesstate = function () {
    var r = wrap('One AES round, byte by byte', 'The 16 bytes of the block sit in a 4 × 4 grid (the state). Step through one round of AES-128 with the official FIPS 197 test vector; changed bytes are highlighted. Pick a round to see any of the ten.');
    var KEY = unhex('2b7e151628aed2a6abf7158809cf4f3c'), PT = unhex('3243f6a8885a308d313198a2e0370734'), RK = expandKey(KEY), st = { round: 1, step: 0 };
    var b = h('div', { html: '<div class="cx-row"><label class="cx-l"><span>Round <b id="rv" class="mono"></b></span><input type="range" id="round" min="1" max="10" aria-label="AES round"></label><span class="cx-chips" id="stp"></span></div><div class="cx-aes"><div id="grid" class="cx-state" aria-label="AES state"></div><div id="rk" class="cx-state cx-rk" aria-label="round key"></div></div><p class="cx-note" id="nt" aria-live="polite"></p><p class="cx-note mono" id="hex"></p>' });
    r.appendChild(b);
    var STEPS = ['Start of round', 'SubBytes', 'ShiftRows', 'MixColumns', 'AddRoundKey'];
    var TEXT = [
      'The state coming into this round (for round 1: the plaintext with the key already XORed in, "round 0").',
      '<b>SubBytes</b>: every byte goes through the S-box, a fixed substitution table. This is the only non-linear step: it is the <b>confusion</b>.',
      '<b>ShiftRows</b>: row <i>r</i> rotates left by <i>r</i> bytes (row 0 stays, row 1 moves 1, row 2 moves 2, row 3 moves 3). Bytes from one column now spread to four columns: <b>diffusion</b>.',
      '<b>MixColumns</b>: each column is multiplied by a fixed matrix over GF(2⁸), so every output byte depends on all four input bytes of its column. (Round 10 skips this step.)',
      '<b>AddRoundKey</b>: XOR with this round\'s key, the only step that uses the secret. The result is the next round\'s start.'];
    function states(round) {
      var s = addKey(PT.slice(), RK[0]), i, all = [];
      for (i = 1; i < round; i++) s = addKey(mixColumns(shiftRows(subBytes(s))), RK[i]);
      var a = s, bb = subBytes(a), c = shiftRows(bb), d = round === 10 ? c : mixColumns(c), e = addKey(d, RK[round]);
      return [a, bb, c, d, e];
    }
    function grid(s, prev, keyc) { var o = '', rr, c; for (rr = 0; rr < 4; rr++) for (c = 0; c < 4; c++) { var v = s[rr + 4 * c]; o += '<span class="cx-cell8' + (prev && prev[rr + 4 * c] !== v ? ' chg' : '') + (keyc ? ' key' : '') + '" data-b="' + (rr + 4 * c) + '">' + ('0' + v.toString(16)).slice(-2) + '</span>'; } return o; }
    function draw() {
      var S = states(st.round), cur = S[st.step], prev = st.step > 0 ? S[st.step - 1] : null;
      if (st.step === 3 && st.round === 10) prev = S[2];
      $('#rv', b).textContent = st.round; $('#round', b).value = st.round;
      $('#stp', b).innerHTML = chipRow(STEPS.map(function (t, i) { return [i, (i + 1) + '. ' + t]; }), st.step, 'data-s');
      $('#grid', b).innerHTML = grid(cur, prev, false);
      $('#rk', b).innerHTML = st.step === 4 ? '<small>round key ' + st.round + '</small>' + grid(RK[st.round], null, true) : '';
      $('#nt', b).innerHTML = TEXT[st.step] + (st.step === 3 && st.round === 10 ? ' <b>This is round 10: MixColumns is skipped, so the grid is unchanged.</b>' : '');
      $('#hex', b).innerHTML = 'state: <span data-hex>' + hx(cur) + '</span>' + (st.step === 4 && st.round === 10 ? ' &nbsp;= the ciphertext 3925841d02dc09fbdc118597196a0b32 from FIPS 197' : '');
    }
    b.addEventListener('input', function (e) { if (e.target.id === 'round') { st.round = +e.target.value; draw(); } });
    b.addEventListener('click', function (e) { var c = e.target.closest('[data-s]'); if (c) { st.step = +c.getAttribute('data-s'); draw(); } });
    draw();
    return r;
  };

  /* ================= modeviz ================= */
  W.modeviz = function () {
    var r = wrap('What does one changed block touch?', 'Choose a mode, then either <b>change a plaintext block</b> (which ciphertext blocks change?) or <b>damage a ciphertext block</b> (what does decryption give back?). The pictures show why ECB leaks, why CBC and CTR are malleable, and why GCM refuses.');
    var MODES = [['ecb', 'ECB'], ['cbc', 'CBC'], ['ctr', 'CTR'], ['gcm', 'GCM']];
    var FORM = { ecb: 'C<sub>i</sub> = E<sub>K</sub>(P<sub>i</sub>)', cbc: 'C<sub>i</sub> = E<sub>K</sub>(P<sub>i</sub> ⊕ C<sub>i−1</sub>), C<sub>0</sub> = IV', ctr: 'C<sub>i</sub> = P<sub>i</sub> ⊕ E<sub>K</sub>(nonce ‖ i)', gcm: 'C<sub>i</sub> = P<sub>i</sub> ⊕ E<sub>K</sub>(nonce ‖ i), plus a tag over every block' };
    var st = { m: 'cbc', dir: 'enc', k: 2 };
    var b = h('div', { html: '<div class="cx-chips" id="ms">' + chipRow(MODES, 'cbc', 'data-m') + '</div><div class="cx-chips" id="ds">' + chipRow([['enc', 'Change a plaintext block'], ['dec', 'Damage a ciphertext block']], 'enc', 'data-d') + '</div><p class="cx-note mono" id="fm"></p><div class="cx-chips" id="ks"></div><div id="v" class="cx-modes" aria-live="polite"></div><p class="cx-note" id="nt"></p>' });
    r.appendChild(b);
    function draw() {
      var m = st.m, k = st.k, i, P = [], C = [];
      $('#fm', b).innerHTML = FORM[m]; $('#ks', b).innerHTML = '<span class="cx-note">Block to ' + (st.dir === 'enc' ? 'change' : 'damage') + ':</span> ' + chipRow([1, 2, 3, 4].map(function (x) { return [x, st.dir === 'enc' ? 'P' + x : 'C' + x]; }), k, 'data-k');
      if (st.dir === 'enc') {
        for (i = 1; i <= 4; i++) { P.push(i === k ? 'edit' : 'same'); C.push(m === 'cbc' ? (i >= k ? 'chg' : 'same') : (i === k ? 'chg' : 'same')); }
      } else {
        for (i = 1; i <= 4; i++) { C.push(i === k ? 'edit' : 'same'); P.push(m === 'gcm' ? 'rej' : m === 'ecb' ? (i === k ? 'garb' : 'same') : m === 'cbc' ? (i === k ? 'garb' : i === k + 1 ? 'flip' : 'same') : (i === k ? 'flip' : 'same')); }
      }
      var lab = { same: 'unchanged', edit: st.dir === 'enc' ? 'you changed this' : 'you damaged this', chg: 'changes', garb: 'garbage', flip: 'same bit flipped', rej: 'rejected' };
      var row = function (name, arr, pre) { return '<div class="cx-mrow"><span class="cx-bl">' + name + '</span>' + arr.map(function (s, j) { return '<span class="cx-blk s-' + s + '" data-st="' + s + '"><b>' + pre + (j + 1) + '</b><small>' + lab[s] + '</small></span>'; }).join('') + '</div>'; };
      var tag = m === 'gcm' ? '<span class="cx-blk s-' + (st.dir === 'enc' ? 'chg' : 'rej') + '" data-st="tag"><b>tag</b><small>' + (st.dir === 'enc' ? 'changes' : 'does not verify') + '</small></span>' : '';
      var arrow = '<div class="cx-marrow" aria-hidden="true">' + (st.dir === 'enc' ? '↓ encrypt ↓' : '↑ decrypt ↑') + '</div>';
      $('#v', b).innerHTML = st.dir === 'enc' ? row('plaintext', P, 'P') + arrow + row('ciphertext', C, 'C') + (tag ? '<div class="cx-mrow"><span class="cx-bl"></span>' + tag + '</div>' : '') : row('ciphertext', C, 'C') + arrow + row('plaintext', P, 'P') + (tag ? '<div class="cx-mrow"><span class="cx-bl"></span>' + tag + '</div>' : '');
      var T = { enc: { ecb: 'Only ciphertext block ' + k + ' changes, and equal plaintext blocks always give equal ciphertext blocks: patterns survive.', cbc: 'Blocks ' + k + ' to 4 change: each ciphertext block feeds the next one, so a change spreads forward. Equal plaintext blocks no longer give equal ciphertext.', ctr: 'Only block ' + k + ' changes: the keystream does not depend on the data. The same (key, nonce) must never be reused, or the XOR of two ciphertexts leaks.', gcm: 'Only block ' + k + ' and the tag change. The tag is what lets the receiver detect any later tampering.' },
        dec: { ecb: 'Block ' + k + ' decrypts to garbage and nothing else is affected. Blocks can also be cut, reordered or replayed without detection.', cbc: 'Block ' + k + ' becomes garbage and block ' + (k < 4 ? k + 1 : '(none after it)') + ' gets the <b>same bit flipped</b> in a place the attacker chooses: the basis of CBC bit-flipping attacks. Nothing detects it without a MAC.', ctr: 'The damaged bit flips in exactly the same place in the plaintext. An attacker can edit a message predictably without knowing the key, unless a MAC or AEAD tag is checked.', gcm: 'The tag no longer verifies, so decryption returns <b>nothing at all</b>: no garbage, no partial plaintext, no oracle. This is the point of authenticated encryption.' } };
      $('#nt', b).innerHTML = T[st.dir][m];
    }
    b.addEventListener('click', function (e) {
      var c = e.target.closest('[data-m],[data-d],[data-k]'); if (!c) return;
      if (c.hasAttribute('data-m')) { st.m = c.getAttribute('data-m'); setOn(b, '#ms .chip', 'data-m', st.m); }
      if (c.hasAttribute('data-d')) { st.dir = c.getAttribute('data-d'); setOn(b, '#ds .chip', 'data-d', st.dir); }
      if (c.hasAttribute('data-k')) st.k = +c.getAttribute('data-k');
      draw();
    });
    draw();
    return r;
  };

  /* ================= eclab ================= */
  W.eclab = function (args) {
    var r = wrap('Elliptic curves: adding points', '<b>Reals</b>: add two points the way the group law defines it: draw the line through them, find where it meets the curve a third time, and reflect. <b>Finite field</b>: the same curve arithmetic modulo 17 scatters the points; <i>k·G</i> hops around the grid, and that jumble is what makes the discrete logarithm hard.');
    var tab = (args && args.tab) || 'real', A = -3, B = 1;
    var b = h('div', { html: tabBar([['real', 'Reals'], ['field', 'Finite field (mod 17)']], tab) + '<div id="pane"></div>' });
    r.appendChild(b);
    var pane = $('#pane', b);
    var f = function (x) { return x * x * x + A * x + B; };
    function root(lo, hi) { var i, m; for (i = 0; i < 60; i++) { m = (lo + hi) / 2; if (f(lo) * f(m) <= 0) hi = m; else lo = m; } return (lo + hi) / 2; }
    var R1 = root(-2.5, -1), R2 = root(0, 1), R3 = root(1, 2);
    function real() {
      var st = { pc: 'branch', pt: 0.4, pu: true, qc: 'oval', qt: 0.395, qu: false, dbl: false }, X0 = -2.4, X1 = 3.4, Y0 = -5, Y1 = 5, Wd = 520, Ht = 360;
      pane.innerHTML = '<div class="cx-row"><fieldset class="cx-fs"><legend>Point P</legend><label class="cx-l"><span>branch</span><select id="pc" aria-label="P component"><option value="branch">open branch</option><option value="oval">oval</option></select></label><label class="cx-l">position <input type="range" id="pt" min="2" max="98" aria-label="P position"></label><label class="cx-l cx-inline"><input type="checkbox" id="pu"> upper half</label></fieldset>' +
        '<fieldset class="cx-fs"><legend>Point Q</legend><label class="cx-l"><span>branch</span><select id="qc" aria-label="Q component"><option value="branch">open branch</option><option value="oval">oval</option></select></label><label class="cx-l">position <input type="range" id="qt" min="2" max="98" aria-label="Q position"></label><label class="cx-l cx-inline"><input type="checkbox" id="qu"> upper half</label><label class="cx-l cx-inline"><input type="checkbox" id="dbl"> Q = P (doubling: the tangent)</label></fieldset></div><div class="cx-plot"><svg id="svg" viewBox="0 0 ' + Wd + ' ' + Ht + '" role="img" aria-label="elliptic curve y squared equals x cubed minus 3x plus 1, with the chord and tangent construction"></svg></div><p class="cx-note" id="nt" aria-live="polite"></p>';
      var sx = function (x) { return (x - X0) / (X1 - X0) * Wd; }, sy = function (y) { return Ht - (y - Y0) / (Y1 - Y0) * Ht; };
      function pt(c, t, up) { var x = c === 'oval' ? R1 + (R2 - R1) * t : R3 + (3.2 - R3) * t, y = Math.sqrt(Math.max(0, f(x))); return [x, up ? y : -y]; }
      function curvePath() {
        var d = '', n = 90, i, x, y, pts;
        pts = []; for (i = 0; i <= n; i++) { x = R1 + (R2 - R1) * (0.5 - 0.5 * Math.cos(Math.PI * i / n)); pts.push([x, Math.sqrt(Math.max(0, f(x)))]); }
        d += 'M' + pts.map(function (p) { return sx(p[0]).toFixed(1) + ' ' + sy(p[1]).toFixed(1); }).join('L') + 'L' + pts.slice().reverse().map(function (p) { return sx(p[0]).toFixed(1) + ' ' + sy(-p[1]).toFixed(1); }).join('L') + 'Z';
        pts = []; for (i = 0; i <= n; i++) { x = R3 + (X1 + 0.2 - R3) * (i / n) * (i / n); pts.push([x, Math.sqrt(Math.max(0, f(x)))]); }
        d += 'M' + pts.slice().reverse().map(function (p) { return sx(p[0]).toFixed(1) + ' ' + sy(-p[1]).toFixed(1); }).join('L') + 'L' + pts.slice(1).map(function (p) { return sx(p[0]).toFixed(1) + ' ' + sy(p[1]).toFixed(1); }).join('L');
        return d;
      }
      function draw() {
        $('#pc', pane).value = st.pc; $('#pt', pane).value = Math.round(st.pt * 100); $('#pu', pane).checked = st.pu; $('#qc', pane).value = st.qc; $('#qt', pane).value = Math.round(st.qt * 100); $('#qu', pane).checked = st.qu; $('#dbl', pane).checked = st.dbl;
        ['qc', 'qt', 'qu'].forEach(function (id) { $('#' + id, pane).disabled = st.dbl; });
        var P = pt(st.pc, st.pt, st.pu), Q = st.dbl ? P : pt(st.qc, st.qt, st.qu), s, x3, y3, msg, inf = false;
        if (Math.abs(P[0] - Q[0]) < 1e-9 && Math.abs(P[1] + Q[1]) < 1e-9 && !(st.dbl && Math.abs(P[1]) > 1e-9)) inf = true;
        if (st.dbl) { if (Math.abs(P[1]) < 1e-9) inf = true; s = (3 * P[0] * P[0] + A) / (2 * P[1]); } else s = (Q[1] - P[1]) / (Q[0] - P[0]);
        var g = '<rect width="' + Wd + '" height="' + Ht + '" class="cx-bg"/>';
        for (var gx = Math.ceil(X0); gx <= X1; gx++) g += '<line x1="' + sx(gx) + '" y1="0" x2="' + sx(gx) + '" y2="' + Ht + '" class="cx-grid-l"/>';
        for (var gy = -4; gy <= 4; gy += 2) g += '<line x1="0" y1="' + sy(gy) + '" x2="' + Wd + '" y2="' + sy(gy) + '" class="cx-grid-l"/>';
        g += '<line x1="0" y1="' + sy(0) + '" x2="' + Wd + '" y2="' + sy(0) + '" class="cx-axis"/><line x1="' + sx(0) + '" y1="0" x2="' + sx(0) + '" y2="' + Ht + '" class="cx-axis"/><path d="' + curvePath() + '" class="cx-curve"/>';
        if (!inf && isFinite(s)) {
          x3 = s * s - P[0] - Q[0]; y3 = s * (P[0] - x3) - P[1];
          var ly = function (x) { return s * (x - P[0]) + P[1]; };
          g += '<line x1="' + sx(X0) + '" y1="' + sy(ly(X0)) + '" x2="' + sx(X1) + '" y2="' + sy(ly(X1)) + '" class="cx-chord"/><line x1="' + sx(x3) + '" y1="' + sy(-y3) + '" x2="' + sx(x3) + '" y2="' + sy(y3) + '" class="cx-flip"/>' +
            '<circle cx="' + sx(x3) + '" cy="' + sy(-y3) + '" r="5.5" class="cx-pt hollow"/><circle cx="' + sx(x3) + '" cy="' + sy(y3) + '" r="7" class="cx-pt sum"/><text x="' + (sx(x3) + 11) + '" y="' + (sy(y3) - 8) + '" class="cx-ptl">P+Q</text>';
          msg = 'The line through P and Q' + (st.dbl ? ' (the tangent at P)' : '') + ' has slope <b>' + s.toFixed(3) + '</b>. It meets the curve a third time at (' + x3.toFixed(3) + ', ' + (-y3).toFixed(3) + '); reflecting that point across the x-axis gives <b data-sum>P + Q = (' + x3.toFixed(3) + ', ' + y3.toFixed(3) + ')</b>. Check: y² = ' + (y3 * y3).toFixed(3) + ', x³ − 3x + 1 = ' + f(x3).toFixed(3) + '.';
        } else msg = 'P and Q are on the same vertical line, so the line never meets the curve again: <b data-sum>P + Q = the point at infinity</b> (the zero of the group).';
        g += '<circle cx="' + sx(P[0]) + '" cy="' + sy(P[1]) + '" r="7" class="cx-pt p"/><text x="' + (sx(P[0]) + 10) + '" y="' + (sy(P[1]) - 8) + '" class="cx-ptl">P</text>';
        if (!st.dbl) g += '<circle cx="' + sx(Q[0]) + '" cy="' + sy(Q[1]) + '" r="7" class="cx-pt q"/><text x="' + (sx(Q[0]) + 10) + '" y="' + (sy(Q[1]) - 8) + '" class="cx-ptl">Q</text>';
        $('#svg', pane).innerHTML = g; $('#nt', pane).innerHTML = msg + ' Repeating this addition <i>k</i> times is scalar multiplication <i>k·G</i>.';
      }
      pane.oninput = function (e) { var id = e.target.id; if (id !== 'pt' && id !== 'qt') return; if (id === 'pt') st.pt = +e.target.value / 100; else st.qt = +e.target.value / 100; draw(); };   // sliders only: a checkbox or select fires input before change, and a redraw would reset it
      pane.onchange = function (e) { var id = e.target.id; if (id === 'pc') st.pc = e.target.value; if (id === 'qc') st.qc = e.target.value; if (id === 'pu') st.pu = e.target.checked; if (id === 'qu') st.qu = e.target.checked; if (id === 'dbl') st.dbl = e.target.checked; draw(); };
      draw();
    }
    function field() {
      var p = 17, a = 2, bb = 2, G = [5, 1], N = 19, st = { k: 3, a: 3, b: 7 }, pts = [], x, y, i;
      for (x = 0; x < p; x++) for (y = 0; y < p; y++) if ((y * y - (x * x * x + a * x + bb)) % p === 0) pts.push([x, y]);
      function add(P, Q) { if (!P) return Q; if (!Q) return P; if (P[0] === Q[0] && (P[1] + Q[1]) % p === 0) return null; var inv = function (v) { v = ((v % p) + p) % p; for (var t = 1; t < p; t++) if (v * t % p === 1) return t; }, s = P[0] === Q[0] && P[1] === Q[1] ? (3 * P[0] * P[0] + a) * inv(2 * P[1]) % p : ((Q[1] - P[1]) * inv(Q[0] - P[0]) % p + p) % p, x3 = ((s * s - P[0] - Q[0]) % p + p) % p; return [x3, (((s * (P[0] - x3) - P[1]) % p) + p) % p]; }
      var M = [null, G]; for (i = 2; i <= 19; i++) M[i] = add(M[i - 1], G);
      var mul = function (k) { return M[((k - 1) % N) + 1]; };
      pane.innerHTML = '<div class="cx-row"><label class="cx-l"><span>k = <b id="kv" class="mono"></b> (the path G → 2G → … → kG)</span><input type="range" id="k" min="1" max="19" aria-label="k"></label><label class="cx-l">Alice\'s secret <i>a</i> <select id="a" aria-label="Alice secret"></select></label><label class="cx-l">Bob\'s secret <i>b</i> <select id="b" aria-label="Bob secret"></select></label></div><div class="cx-plot"><svg id="svg" viewBox="0 0 340 340" role="img" aria-label="the 18 points of the curve y squared equals x cubed plus 2x plus 2 modulo 17 on a 17 by 17 grid"></svg></div><p class="cx-note" id="nt" aria-live="polite"></p><p class="cx-note" id="ecdh"></p>';
      var opts = ''; for (i = 1; i <= 18; i++) opts += '<option>' + i + '</option>'; $('#a', pane).innerHTML = opts; $('#b', pane).innerHTML = opts;
      var C = 18, ox = 20, oy = 320;
      function draw() {
        $('#kv', pane).textContent = st.k; $('#k', pane).value = st.k; $('#a', pane).value = st.a; $('#b', pane).value = st.b;
        var g = '<rect x="0" y="0" width="340" height="340" class="cx-bg"/>', j;
        for (j = 0; j < p; j++) g += '<text x="' + (ox + j * C) + '" y="334" class="cx-tick" text-anchor="middle">' + j + '</text><text x="6" y="' + (oy - j * C + 4) + '" class="cx-tick">' + j + '</text><line x1="' + (ox + j * C) + '" y1="' + (oy - 16 * C) + '" x2="' + (ox + j * C) + '" y2="' + oy + '" class="cx-grid-l"/><line x1="' + ox + '" y1="' + (oy - j * C) + '" x2="' + (ox + 16 * C) + '" y2="' + (oy - j * C) + '" class="cx-grid-l"/>';
        pts.forEach(function (q) { g += '<circle cx="' + (ox + q[0] * C) + '" cy="' + (oy - q[1] * C) + '" r="3.5" class="cx-dot"/>'; });
        var d = '', k;
        for (k = 1; k <= st.k; k++) { var q = mul(k); if (!q) continue; d += (k === 1 ? 'M' : 'L') + (ox + q[0] * C) + ' ' + (oy - q[1] * C); }
        g += '<path d="' + d + '" class="cx-hop"/>';
        for (k = 1; k <= st.k; k++) { var q2 = mul(k); if (q2) g += '<circle cx="' + (ox + q2[0] * C) + '" cy="' + (oy - q2[1] * C) + '" r="' + (k === st.k ? 8 : 6) + '" class="cx-pt ' + (k === st.k ? 'sum' : 'p') + '"/><text x="' + (ox + q2[0] * C) + '" y="' + (oy - q2[1] * C + 3.5) + '" class="cx-kn" text-anchor="middle">' + k + '</text>'; }
        $('#svg', pane).innerHTML = g;
        var cur = mul(st.k);
        $('#nt', pane).innerHTML = 'The curve has <b>' + pts.length + '</b> points plus the point at infinity (19 in all), so <i>G = (5, 1)</i> has order 19. <b data-kg>' + st.k + '·G = ' + (cur ? '(' + cur[0] + ', ' + cur[1] + ')' : 'the point at infinity') + '</b>. Consecutive multiples land far apart with no visible pattern: knowing <i>kG</i> does not tell you <i>k</i> without trying them all (here only 19; for P-256 about 2²⁵⁶).';
        var A_ = mul(st.a), B_ = mul(st.b), S1 = mul(st.a * st.b), t = function (q) { return q ? '(' + q[0] + ', ' + q[1] + ')' : '∞'; };
        $('#ecdh', pane).innerHTML = '<b>ECDH:</b> Alice sends <i>aG</i> = ' + t(A_) + ', Bob sends <i>bG</i> = ' + t(B_) + '. Alice computes <i>a(bG)</i> and Bob <i>b(aG)</i>; both reach <b data-shared>' + t(S1) + '</b>, which an eavesdropper who sees only the two public points cannot compute.';
      }
      pane.oninput = function (e) { if (e.target.id !== 'k') return; st.k = +e.target.value; draw(); };
      pane.onchange = function (e) { if (e.target.id === 'a') st.a = +e.target.value; if (e.target.id === 'b') st.b = +e.target.value; draw(); };
      draw();
    }
    function show() { $$('.cx-tabs button', b).forEach(function (x) { var on = x.getAttribute('data-t') === tab; x.classList.toggle('on', on); x.setAttribute('aria-selected', on); }); pane.oninput = pane.onchange = pane.onclick = null; (tab === 'real' ? real : field)(); }
    $('.cx-tabs', b).addEventListener('click', function (e) { var t = e.target.closest('[data-t]'); if (t) { tab = t.getAttribute('data-t'); show(); } });
    show();
    return r;
  };

  /* ================= segmentlab ================= */
  W.segmentlab = function () {
    var r = wrap('Blast radius: what can a compromised host reach?', 'Five zones, eleven hosts. Choose the policy between zones, then pick the host the attacker takes over (or click a host). By default you see what that one host can reach directly; turn on <b>lateral movement</b> to see what a chain of compromises reaches.');
    var Z = [['net', 'Internet'], ['dmz', 'DMZ'], ['srv', 'Servers'], ['usr', 'Users'], ['iot', 'IoT and guests']];
    var HOSTS = [['att', 'attacker', 'net'], ['web', 'web server', 'dmz'], ['mail', 'mail relay', 'dmz'], ['app', 'app server', 'srv'], ['db', 'database', 'srv'], ['bak', 'backups', 'srv'], ['l1', 'laptop A', 'usr'], ['l2', 'laptop B', 'usr'], ['cam', 'camera', 'iot'], ['tv', 'smart TV', 'iot'], ['pr', 'printer', 'iot']];
    var PRE = {
      flat: ['Flat network', ['net>dmz', 'net>srv', 'net>usr', 'net>iot', 'dmz>net', 'dmz>srv', 'dmz>usr', 'dmz>iot', 'srv>net', 'srv>dmz', 'srv>usr', 'srv>iot', 'usr>net', 'usr>dmz', 'usr>srv', 'usr>iot', 'iot>net', 'iot>dmz', 'iot>srv', 'iot>usr'], false],
      perim: ['Perimeter firewall only', ['net>dmz', 'dmz>net', 'dmz>srv', 'srv>net', 'srv>dmz', 'srv>usr', 'usr>net', 'usr>dmz', 'usr>srv', 'usr>iot', 'iot>net', 'iot>usr', 'iot>srv', 'iot>dmz'], false],
      seg: ['Segmented', ['net>dmz', 'dmz>net', 'dmz>srv', 'srv>net', 'usr>net', 'usr>dmz', 'usr>srv', 'iot>net'], false],
      zt: ['Segmented + microsegmentation', ['net>dmz', 'dmz>net', 'dmz>srv', 'srv>net', 'usr>net', 'usr>dmz', 'usr>srv', 'iot>net'], true]
    };
    var PAIRS = ['att>web', 'att>mail', 'web>app', 'mail>app', 'app>db', 'app>bak', 'l1>app', 'l2>app'];   // with microsegmentation, a host may talk only to the few hosts it needs
    var st = { pre: 'flat', allow: {}, micro: false, from: 'web', lat: false };
    var b = h('div', { html: '<div class="cx-chips" id="pre">' + chipRow(Object.keys(PRE).map(function (k) { return [k, PRE[k][0]]; }), 'flat', 'data-pre') + '</div><div class="cx-row"><label class="cx-l">Compromised host <select id="from" aria-label="compromised host">' + HOSTS.map(function (x) { return '<option value="' + x[0] + '">' + x[1] + ' (' + x[2] + ')</option>'; }).join('') + '</select></label><label class="cx-l cx-inline"><input type="checkbox" id="lat"> lateral movement (attack onward)</label><label class="cx-l cx-inline"><input type="checkbox" id="micro"> microsegmentation: hosts may talk only to the few hosts they need</label></div><div id="zones" class="cx-zones"></div><div id="res" class="cx-res" aria-live="polite"></div><details class="cx-det"><summary>Zone-to-zone policy (allowed = ticked)</summary><div id="mx" class="cx-mx"></div></details>' });
    r.appendChild(b);
    function load(k) { st.pre = k; st.allow = {}; PRE[k][1].forEach(function (x) { st.allow[x] = true; }); st.micro = PRE[k][2]; $('#micro', b).checked = st.micro; setOn(b, '#pre .chip', 'data-pre', k); draw(); }
    function drawMatrix() {
      var o = '<table class="cx-tbl cx-mtx"><tr><th>from ↓ to →</th>' + Z.map(function (z) { return '<th>' + z[1] + '</th>'; }).join('') + '</tr>';
      Z.forEach(function (f) { o += '<tr><th>' + f[1] + '</th>' + Z.map(function (t) { return f[0] === t[0] ? '<td class="cx-na">–</td>' : '<td><input type="checkbox" data-f="' + f[0] + '" data-t="' + t[0] + '"' + (st.allow[f[0] + '>' + t[0]] ? ' checked' : '') + ' aria-label="allow ' + f[1] + ' to ' + t[1] + '"></td>'; }).join('') + '</tr>'; });
      $('#mx', b).innerHTML = o + '</table>';
    }
    function reach() {
      var zone = {}; HOSTS.forEach(function (x) { zone[x[0]] = x[2]; });
      var seen = {}, q = [st.from]; seen[st.from] = 1;
      var can = function (a, c) { if (a === c) return false; if (st.micro) return PAIRS.indexOf(a + '>' + c) >= 0; if (zone[a] === zone[c]) return true; return !!st.allow[zone[a] + '>' + zone[c]]; };
      while (q.length) { var cur = q.shift(); HOSTS.forEach(function (x) { if (!seen[x[0]] && can(cur, x[0])) { seen[x[0]] = 1; if (st.lat) q.push(x[0]); } }); if (!st.lat) break; }
      return seen;
    }
    function draw() {
      var seen = reach(), n = 0, total = HOSTS.length - 1;
      $('#zones', b).innerHTML = Z.map(function (z) { return '<div class="cx-zone z-' + z[0] + '"><h5>' + z[1] + '</h5>' + HOSTS.filter(function (x) { return x[2] === z[0]; }).map(function (x) { var s = x[0] === st.from ? 'src' : x[0] === 'att' ? 'out' : seen[x[0]] ? 'hit' : 'safe'; if (seen[x[0]] && x[0] !== st.from && x[0] !== 'att') n++; return '<span class="cx-host s-' + s + '" data-host="' + x[0] + '" data-state="' + s + '"><i></i>' + x[1] + '</span>'; }).join('') + '</div>'; }).join('');
      var crown = seen.db || seen.bak, t = HOSTS.length - 2;
      $('#res', b).innerHTML = '<div class="' + (crown ? 'cx-bad-box' : 'cx-ok-box') + '" data-reach="' + n + '"><b>' + n + ' of ' + (st.from === 'att' ? t + 1 : t) + ' other hosts reachable.</b> ' + (crown ? 'The database' + (seen.bak ? ' and backups' : '') + ' can be reached from the compromised host: this is the breach.' : 'The database and backups cannot be reached from here: the blast radius ends before the crown jewels.') + '</div>';
      $('#from', b).value = st.from;
    }
    b.addEventListener('change', function (e) {
      if (e.target.id === 'from') st.from = e.target.value;
      if (e.target.id === 'lat') st.lat = e.target.checked;
      if (e.target.id === 'micro') st.micro = e.target.checked;
      if (e.target.getAttribute('data-f')) { st.allow[e.target.getAttribute('data-f') + '>' + e.target.getAttribute('data-t')] = e.target.checked; setOn(b, '#pre .chip', 'data-pre', '');}
      draw();
    });
    b.addEventListener('click', function (e) { var c = e.target.closest('[data-pre]'); if (c) { load(c.getAttribute('data-pre')); drawMatrix(); } var hn = e.target.closest('[data-host]'); if (hn) { st.from = hn.getAttribute('data-host'); draw(); } });
    load('flat'); drawMatrix();
    return r;
  };

  /* ================= forklab ================= */
  function catchUp(q, z) {   // Nakamoto: the probability an attacker with share q ever catches up from z blocks behind
    if (q >= 0.5) return 1; if (q <= 0) return 0;
    var p = 1 - q, lam = z * q / p, sum = 0, k, f = 1, e = Math.exp(-lam);
    for (k = 0; k <= z; k++) { if (k > 0) f *= k; sum += (e * Math.pow(lam, k) / f) * (1 - Math.pow(q / p, z - k)); }
    return Math.max(0, 1 - sum);
  }
  W.forklab = function () {
    var r = wrap('Can an attacker rewrite the last payment?', 'An attacker secretly mines a longer chain and publishes it. The chance they ever catch up depends on their share of the mining power and on how many blocks (<b>confirmations</b>) have already been built on top of your payment.');
    var st = { q: 30, z: 6 }, Wd = 520, Ht = 262, QS = [10, 20, 30, 40, 45];
    var b = h('div', { html: '<div class="cx-row"><label class="cx-l"><span>Attacker\'s share of the hash power: <b id="qv" class="mono"></b>%</span><input type="range" id="q" min="1" max="55" aria-label="attacker hash power share"></label><label class="cx-l"><span>Confirmations: <b id="zv" class="mono"></b></span><input type="range" id="z" min="0" max="12" aria-label="confirmations"></label></div><div class="cx-plot"><svg id="svg" viewBox="0 0 ' + Wd + ' ' + Ht + '" role="img" aria-label="probability that an attacker catches up, against confirmations"></svg></div><div id="blk" class="cx-race" aria-hidden="true"></div><p class="cx-note" id="nt" aria-live="polite"></p>' });
    r.appendChild(b);
    function draw() {
      $('#qv', b).textContent = st.q; $('#zv', b).textContent = st.z; $('#q', b).value = st.q; $('#z', b).value = st.z;
      var L = 40, T = 12, Pw = Wd - L - 44, Ph = Ht - T - 44, sx = function (z) { return L + z / 12 * Pw; }, sy = function (p) { return T + (1 - p) * Ph; }, g = '<rect width="' + Wd + '" height="' + Ht + '" class="cx-bg"/>', i, z;
      for (i = 0; i <= 4; i++) g += '<line x1="' + L + '" y1="' + sy(i / 4) + '" x2="' + (L + Pw) + '" y2="' + sy(i / 4) + '" class="cx-grid-l"/><text x="' + (L - 6) + '" y="' + (sy(i / 4) + 4) + '" class="cx-tick" text-anchor="end">' + (i * 25) + '%</text>';
      for (z = 0; z <= 12; z += 2) g += '<text x="' + sx(z) + '" y="' + (T + Ph + 16) + '" class="cx-tick" text-anchor="middle">' + z + '</text>';
      g += '<text x="' + (L + Pw / 2) + '" y="' + (Ht - 6) + '" class="cx-tick" text-anchor="middle">confirmations</text>';
      QS.concat([st.q]).forEach(function (q, idx) { var d = '', zz; for (zz = 0; zz <= 12; zz++) d += (zz ? 'L' : 'M') + sx(zz) + ' ' + sy(catchUp(q / 100, zz)); g += '<path d="' + d + '" class="cx-ln' + (idx === QS.length ? ' sel' : '') + '"/>'; });
      var lab = QS.map(function (q) { return { q: q, y: sy(catchUp(q / 100, 12)) + 4 }; }).sort(function (a, c) { return c.y - a.y; }), li;   // bottom first
      for (li = 1; li < lab.length; li++) if (lab[li - 1].y - lab[li].y < 12) lab[li].y = lab[li - 1].y - 12;   // push labels up so they never overlap
      lab.forEach(function (o) { g += '<text x="' + (sx(12) + 5) + '" y="' + o.y + '" class="cx-tick" text-anchor="start">' + o.q + '%</text>'; });
      g += '<circle cx="' + sx(st.z) + '" cy="' + sy(catchUp(st.q / 100, st.z)) + '" r="6" class="cx-pt sum"/>';
      $('#svg', b).innerHTML = g;
      var p = catchUp(st.q / 100, st.z);
      $('#blk', b).innerHTML = '<span class="cx-bk honest">block with your payment</span>' + new Array(st.z + 1).join('<span class="cx-bk honest">+1</span>') + '<span class="cx-bk-note">honest chain: your payment plus ' + st.z + ' confirmations</span>';
      $('#nt', b).innerHTML = 'With <b>' + st.q + '%</b> of the hash power and <b>' + st.z + '</b> confirmation' + (st.z === 1 ? '' : 's') + ', the attacker\'s chance of ever overtaking the honest chain is <b data-prob>' + (p >= 0.9995 ? '100' : (p * 100).toFixed(p < 0.01 ? 3 : 1)) + '%</b>. ' + (st.q >= 50 ? 'With a majority they win eventually whatever the confirmations: a <b>51% attack</b>.' : p < 0.001 ? 'That is far below any practical risk: this is why exchanges wait for several confirmations.' : 'Each extra confirmation cuts the odds roughly by a constant factor, but a large share makes waiting slow to help.');
    }
    b.addEventListener('input', function (e) { if (e.target.id === 'q') st.q = +e.target.value; if (e.target.id === 'z') st.z = +e.target.value; draw(); });
    draw();
    return r;
  };

  /* ================= cryptoseq ================= */
  var SEQ = {
    dh: { label: 'Diffie-Hellman key exchange', actors: [{ label: 'Alice', sub: 'secret a' }, { label: 'Eve', sub: 'watches the wire' }, { label: 'Bob', sub: 'secret b' }], steps: [
      { f: 0, t: 2, kind: 'req', label: 'agree: prime p, base g (public)', note: 'Alice and Bob pick a public prime <code>p</code> and base <code>g</code>. Eve sees them: they are not secret.' },
      { f: 0, t: 2, kind: 'data', label: 'A = g^a mod p', note: 'Alice keeps <code>a</code> private and sends <code>A = gᵃ mod p</code>. Eve sees <code>A</code>, and cannot get <code>a</code> from it: that is the discrete logarithm problem.' },
      { f: 2, t: 0, kind: 'data', label: 'B = g^b mod p', note: 'Bob does the same with his secret <code>b</code> and sends <code>B</code>.' },
      { f: 0, t: 0, kind: 'none', label: 'K = B^a = A^b = g^ab', note: 'Alice computes <code>Bᵃ</code>; Bob computes <code>Aᵇ</code>. Both equal <code>gᵃᵇ mod p</code>. Neither number was ever sent.' },
      { f: 0, t: 2, kind: 'ok', label: 'encrypted data (key K)', note: 'They feed K through HKDF and encrypt with AES-GCM. Eve has <code>p, g, A, B</code> but not <code>K</code>.' }], verdict: { cls: 'ok', head: 'A shared secret, with nothing secret sent', text: 'Remember what DH does not give you: it does not tell either side <b>who</b> is on the other end. The next figure shows the attack.' } },
    mitm: { label: 'Man in the middle on unauthenticated Diffie-Hellman', actors: [{ label: 'Alice', sub: 'thinks she talks to Bob' }, { label: 'Mallory', sub: 'on the path' }, { label: 'Bob', sub: 'thinks he talks to Alice' }], steps: [
      { f: 0, t: 1, kind: 'req', label: 'A = g^a', note: 'Alice sends her public value towards Bob. Mallory is on the path and intercepts it.' },
      { f: 1, t: 2, kind: 'bad', label: 'M = g^m (posing as Alice)', note: 'Mallory sends Bob <b>her own</b> public value, as if it were Alice\'s.' },
      { f: 2, t: 1, kind: 'req', label: 'B = g^b', note: 'Bob answers with his public value; Mallory intercepts it too.' },
      { f: 1, t: 0, kind: 'bad', label: 'M = g^m (posing as Bob)', note: 'Mallory sends Alice her own value as if from Bob.' },
      { f: 0, t: 1, kind: 'data', label: 'encrypt(K₁, "pay alice 10")', note: 'Alice shares key <code>K₁ = Mᵃ</code> with <b>Mallory</b>. She encrypts her message with it.' },
      { f: 1, t: 2, kind: 'bad', label: 'encrypt(K₂, "pay mallory 9000")', note: 'Mallory decrypts, reads and even edits the message, re-encrypts with <code>K₂ = Mᵇ</code> and forwards it. Bob sees nothing wrong.' }], verdict: { cls: 'bad', head: 'Two secure channels, no secure conversation', text: 'The fix is to <b>authenticate the exchange</b>: each side signs its value (a certificate and CertificateVerify in TLS, AUTH in IKE) so a substituted value is detected.' } },
    hybrid: { label: 'Hybrid encryption', actors: [{ label: 'Sender', sub: 'has the message' }, { label: 'Recipient', sub: 'has a key pair' }], steps: [
      { f: 1, t: 0, kind: 'data', label: 'public key (from a certificate)', note: 'The recipient\'s <b>public</b> key is available to everyone. The sender checks it belongs to the recipient (PKI).' },
      { f: 0, t: 0, kind: 'none', label: 'make a random data key K', note: 'The sender generates a fresh random symmetric key <code>K</code> from the OS CSPRNG.' },
      { f: 0, t: 0, kind: 'none', label: 'AEAD(K, message) → ciphertext + tag', note: 'The message is encrypted with AES-GCM or ChaCha20-Poly1305 under <code>K</code>: fast, any length, authenticated.' },
      { f: 0, t: 1, kind: 'req', label: 'wrapped K + ciphertext + tag', note: 'K is encrypted to the recipient\'s public key (or agreed by ECDH). Both travel together.' },
      { f: 1, t: 1, kind: 'none', label: 'unwrap K, verify tag, decrypt', note: 'Only the <b>private</b> key unwraps <code>K</code>; then the tag is checked and the message decrypted.' }], verdict: { cls: 'ok', head: 'Slow public-key work on 32 bytes, fast symmetric work on the data', text: 'PGP, age, S/MIME, TLS, SSH and HPKE all follow this shape.' } },
    acme: { label: 'Getting a certificate with ACME', actors: [{ label: 'Your server', sub: 'certbot / Caddy' }, { label: 'CA', sub: 'ACME server' }], steps: [
      { f: 0, t: 1, kind: 'req', label: 'new order: example.com', note: 'Your ACME client asks for a certificate for <code>example.com</code>. (Its account key signs every request.)' },
      { f: 1, t: 0, kind: 'data', label: 'challenge: serve token T', note: 'The CA answers with a challenge: prove you control the name by serving token <code>T</code> at <code>http://example.com/.well-known/acme-challenge/T</code> (HTTP-01), or by a DNS TXT record (DNS-01).' },
      { f: 0, t: 0, kind: 'none', label: 'publish T on port 80', note: 'Your client puts the token where the CA will look.' },
      { f: 1, t: 0, kind: 'req', label: 'GET /.well-known/acme-challenge/T', note: 'The CA fetches the URL from several places on the internet, so that a network-level attacker cannot fake the answer.' },
      { f: 0, t: 1, kind: 'data', label: 'CSR (public key + names, signed)', note: 'The challenge passed. Your client sends a <b>certificate signing request</b>: the public key, the names, and a signature proving it holds the private key.' },
      { f: 1, t: 0, kind: 'ok', label: 'certificate chain (leaf + intermediate)', note: 'The CA signs and returns the certificate, and logs it to Certificate Transparency. Install it and reload your server.' }], verdict: { cls: 'ok', head: 'Issued in seconds, with no human in the loop', text: 'Renew when about two thirds of the lifetime has passed: with lifetimes shrinking toward 47 days, this must be automatic.' } },
    stapling: { label: 'OCSP stapling', actors: [{ label: 'Browser', sub: 'client' }, { label: 'Web server', sub: 'has the certificate' }, { label: 'CA', sub: 'OCSP responder' }], steps: [
      { f: 1, t: 2, kind: 'req', label: 'OCSP request: serial N', note: 'Every few hours the <b>server</b> asks its CA whether its own certificate is still good.' },
      { f: 2, t: 1, kind: 'ok', label: 'signed "good", valid 7 days', note: 'The CA returns a short-lived, signed answer. The server caches it.' },
      { f: 0, t: 1, kind: 'req', label: 'ClientHello (status_request)', note: 'A browser connects and says it would like a revocation answer.' },
      { f: 1, t: 0, kind: 'ok', label: 'Certificate + stapled OCSP response', note: 'The server staples the cached, signed answer to its handshake.' },
      { f: 0, t: 0, kind: 'none', label: 'verify the CA\'s signature', note: 'The browser checks the signature and the dates. It never contacts the CA.' }], verdict: { cls: 'ok', head: 'Fresh status, no privacy leak, no extra round trip', text: 'Without stapling the browser would ask the CA itself, telling it which site you visit, and most browsers would give up and accept the certificate if the CA did not answer (soft-fail).' } },
    ikev2: { label: 'IKEv2 exchange', actors: [{ label: 'Initiator', sub: 'gateway A' }, { label: 'Responder', sub: 'gateway B' }], steps: [
      { f: 0, t: 1, kind: 'req', label: 'IKE_SA_INIT: SAi1, KEi, Ni', note: 'Proposals (algorithms), the initiator\'s Diffie-Hellman public value, and a nonce. In clear.' },
      { f: 1, t: 0, kind: 'req', label: 'IKE_SA_INIT: SAr1, KEr, Nr', note: 'The responder picks one proposal and sends its DH value and nonce. Both sides now compute <code>SKEYSEED</code> and the keys. <b>Everything after this is encrypted.</b>' },
      { f: 0, t: 1, kind: 'data', label: 'IKE_AUTH: IDi, AUTH, SAi2, TSi, TSr', note: 'The initiator proves its identity (a signature over the exchange, or a PSK), and proposes the Child SA with its traffic selectors.' },
      { f: 1, t: 0, kind: 'ok', label: 'IKE_AUTH: IDr, AUTH, SAr2, TSi, TSr', note: 'The responder authenticates and accepts. <b>The tunnel is up</b>: IKE SA and first Child SA after four messages.' },
      { f: 0, t: 1, kind: 'ok', label: 'ESP(spi, seq) ═══ encrypted traffic ═══', note: 'Data now flows as ESP packets, each with an SPI and an increasing sequence number.' },
      { f: 0, t: 1, kind: 'warn', label: 'CREATE_CHILD_SA (rekey, fresh DH)', note: 'Before the lifetime ends a new Child SA is negotiated, with a new DH exchange for forward secrecy, and the old one is deleted.' }], verdict: { cls: 'ok', head: 'Four messages to a tunnel, then rekeying on schedule', text: 'IKEv1 needed nine messages for the same result.' } },
    login: { label: 'Password storage and login', actors: [{ label: 'Browser', sub: 'user' }, { label: 'Server', sub: 'application' }, { label: 'Database', sub: 'users table' }], steps: [
      { f: 0, t: 1, kind: 'req', label: 'sign up: password (over TLS)', note: 'The password travels inside TLS. It is plaintext only inside the server\'s memory.' },
      { f: 1, t: 1, kind: 'none', label: 'salt = random(16); h = Argon2id(pw, salt)', note: 'The server makes a fresh random <b>salt</b> and computes a slow, memory-hard hash. The cost parameters are chosen so one hash takes ~100–500 ms.' },
      { f: 1, t: 2, kind: 'data', label: 'store: user, params, salt, h', note: 'Only the <b>hash string</b> is stored, never the password.' },
      { f: 0, t: 1, kind: 'req', label: 'log in: password', note: 'Later, the user logs in.' },
      { f: 1, t: 2, kind: 'req', label: 'fetch: params, salt, h', note: 'The server reads the stored string.' },
      { f: 1, t: 1, kind: 'none', label: 'recompute and compare (constant time)', note: 'It hashes the supplied password with the <b>same salt and parameters</b> and compares with <code>hmac.compare_digest</code>.' },
      { f: 1, t: 0, kind: 'ok', label: 'session cookie', note: 'On a match the server issues a session. A stolen database gives an attacker only salted slow hashes to guess against.' }], verdict: { cls: 'ok', head: 'The password is never stored, and each guess is expensive', text: 'Compare this with <code>sha256(password)</code>: no salt, no cost, billions of guesses per second.' } }
  };
  W.cryptoseq = function (args) {
    var S = SEQ[(args && args.name) || 'dh'], NV = window.__netviz;
    var r = wrap(S.label, 'Step through the messages (Next, or click a row). The note under the figure says what each message does and what an observer learns.');
    r.setAttribute('data-seq', (args && args.name) || 'dh');
    if (!NV || !NV.seq) { r.appendChild(h('p', { text: 'The sequence diagram component is not loaded.' })); return r; }
    var md = function (t) { return String(t || '').replace(/<code>(.*?)<\/code>/g, '`$1`').replace(/<b>(.*?)<\/b>/g, '**$1**').replace(/<i>(.*?)<\/i>/g, '*$1*'); };   // the sequence component formats markdown, not HTML
    r.appendChild(NV.seq({ label: S.label + ' as a message sequence', actors: S.actors, verdict: { cls: S.verdict.cls, head: S.verdict.head, text: md(S.verdict.text) },
      steps: S.steps.map(function (x) { return { f: x.f, t: x.t, kind: x.kind, label: x.label, note: md(x.note) }; }) }));
    return r;
  };
})();
