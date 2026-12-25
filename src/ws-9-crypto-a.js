/* Cryptography part: Cryptography Foundations, Classical Ciphers, Symmetric Encryption and Asymmetric Cryptography. Seven labs:
   keylen       how long to try every key (key length and key space)
   entropylab   measure a string's entropy; watch a weak generator being predicted
   cryptobench  time the real operations on this machine (computational overhead)
   classic      substitution, Vigenère and rail-fence workbench with frequency and index-of-coincidence readouts
   xorlab       XOR cipher at the bit level, and the two-time pad
   ecblab       one picture encrypted with AES in ECB, CBC and CTR, using the browser's Web Crypto
   rsalab       toy RSA by hand, and the attacker factoring the modulus
   Colours come from the theme variables, so every picture follows the light and dark themes (styles in src/crypto.add.css). */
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
  function human(s) {
    if (!isFinite(s)) return 'longer than any scale';
    if (s < 0.001) return 'under a millisecond';
    if (s < 1) return Math.round(s * 1000) + ' milliseconds';
    var U = [['years', 31557600], ['days', 86400], ['hours', 3600], ['minutes', 60], ['seconds', 1]];
    for (var i = 0; i < U.length; i++) {
      if (s >= U[i][1]) { var v = s / U[i][1]; return (v >= 1e6 ? v.toExponential(2).replace('e+', ' × 10^') : v.toLocaleString(undefined, { maximumFractionDigits: v < 10 ? 1 : 0 })) + ' ' + U[i][0]; }
    }
    return s + ' seconds';
  }
  var hex = function (u8) { return Array.prototype.map.call(new Uint8Array(u8), function (x) { return ('0' + x.toString(16)).slice(-2); }).join(''); };
  function bigPow(b, e, m) { var r = 1n; b %= m; while (e > 0n) { if (e & 1n) r = r * b % m; b = b * b % m; e >>= 1n; } return r; }
  function egcd(a, b) { if (b === 0n) return [a, 1n, 0n]; var t = egcd(b, a % b); return [t[0], t[2], t[1] - (a / b) * t[2]]; }
  function inv(a, m) { var t = egcd(((a % m) + m) % m, m); return t[0] === 1n ? ((t[1] % m) + m) % m : null; }

  /* ================= keylen ================= */
  W.keylen = function () {
    var r = wrap('How long to try every key?', 'Each extra bit doubles the key space. Pick a key length and a guessing speed: the average attacker finds the key after trying half of them.');
    var PRE = [[56, 'DES, 56 bits'], [80, '80 bits'], [112, '3DES strength, 112'], [128, 'AES-128'], [192, 'AES-192'], [256, 'AES-256']];
    var RATES = [[1e7, 'a laptop, 10⁷ keys/s'], [1e10, 'a GPU rig, 10¹⁰'], [1e13, 'a data centre, 10¹³'], [1e21, 'a huge, imaginary cluster, 10²¹']];
    var st = { bits: 56, rate: 1e10 };
    var b = h('div', { html: '<div class="cx-row"><label class="cx-l">Key length <b id="bv" class="mono"></b> bits <input type="range" id="bits" min="32" max="256" step="1" aria-label="key length in bits"></label>' +
      '<label class="cx-l">Guesses per second <select id="rate" aria-label="guesses per second">' + RATES.map(function (x) { return '<option value="' + x[0] + '">' + x[1] + '</option>'; }).join('') + '</select></label></div>' +
      '<div class="cx-chips" id="pre">' + chipRow(PRE, 56, 'data-pre') + '</div><div class="cx-out" id="out" aria-live="polite"></div>' });
    r.appendChild(b);
    var UNIVERSE = 13.8e9 * 31557600;
    function draw() {
      $('#bv', b).textContent = st.bits; $('#bits', b).value = st.bits; $('#rate', b).value = String(st.rate);
      var space = Math.pow(2, st.bits), secs = Math.pow(2, st.bits - 1) / st.rate, x = secs / UNIVERSE;
      var verdict = secs < 86400 ? 'bad' : secs < 31557600 * 100 ? 'warn' : 'ok';
      $('#out', b).innerHTML = '<div class="cx-big">Key space: <b class="mono">2^' + st.bits + ' ≈ ' + space.toExponential(2).replace('e+', ' × 10^') + '</b> keys</div>' +
        '<div class="cx-big">Average time to find the key: <b class="cx-' + verdict + '" data-time>' + esc(human(secs)) + '</b></div>' +
        '<p class="cx-note">' + (x >= 1 ? 'That is <b>' + (x >= 1e6 ? x.toExponential(1).replace('e+', ' × 10^') : x.toLocaleString(undefined, { maximumFractionDigits: 1 })) + '</b> times the age of the universe (13.8 billion years). Brute force is not the way in: the attacker will go after the key\'s storage, the random-number generator or a person instead.'
          : secs < 86400 ? 'Within reach: this key length can be searched in less than a day with this budget. Never use it for anything that matters.'
          : 'A determined attacker with this much computing power could manage it in a realistic time. Real keys keep a wide margin above this.') +
        ' Every added bit doubles the time: 2^' + (st.bits + 1) + ' would take ' + esc(human(secs * 2)) + '.</p>';
    }
    b.addEventListener('input', function (e) { if (e.target.id === 'bits') st.bits = +e.target.value; else if (e.target.id === 'rate') st.rate = +e.target.value; draw(); });
    b.addEventListener('change', function (e) { if (e.target.id === 'rate') { st.rate = +e.target.value; draw(); } });
    b.addEventListener('click', function (e) { var c = e.target.closest('[data-pre]'); if (c) { st.bits = +c.getAttribute('data-pre'); $$('#pre .chip', b).forEach(function (x) { var on = x === c; x.classList.toggle('on', on); x.setAttribute('aria-pressed', on); }); draw(); } });
    draw();
    return r;
  };

  /* ================= entropylab ================= */
  var COMMON = ['password', '123456', 'qwerty', 'letmein', 'summer2026', 'iloveyou', 'admin', 'welcome', 'monkey', 'dragon', 'abc123', 'password1', '111111', 'football', 'hunter2', 'passw0rd', 'sunshine', 'princess', 'trustno1', 'master'];
  function shannon(s) {
    var n = s.length, c = {}, i, e = 0; if (!n) return 0;
    for (i = 0; i < n; i++) c[s[i]] = (c[s[i]] || 0) + 1;
    Object.keys(c).forEach(function (k) { var p = c[k] / n; e -= p * Math.log2(p); });
    return e;
  }
  W.entropylab = function (args) {
    var r = wrap('Entropy lab', 'Two experiments. <b>Measure</b>: what a tool can and cannot tell you about the strength of a string. <b>Predict</b>: how a weak random-number generator is broken from a few outputs.');
    var tab = (args && args.tab) || 'measure';
    var st = { text: 'correct horse battery staple', seed: 4242 };
    var b = h('div', { html: tabBar([['measure', 'Measure'], ['predict', 'Predict']], tab) + '<div id="pane"></div>' });
    r.appendChild(b);
    var pane = $('#pane', b);
    function measure() {
      pane.innerHTML = '<label class="cx-l">A password, key or token <input type="text" id="txt" spellcheck="false" autocomplete="off" aria-label="text to measure"></label>' +
        '<div class="cx-chips" id="samples">' + ['aaaaaaaaaaaa', 'abcdefghijkl', 'password', '9fA3kQ7xLm2Z', 'correcthorsebatterystaple'].map(function (s) { return '<button type="button" class="chip" data-s="' + s + '">' + s + '</button>'; }).join('') +
        '<button type="button" class="chip" id="rnd">16 random characters (OS generator)</button></div><div class="cx-out" id="mo" aria-live="polite"></div>';
      $('#txt', pane).value = st.text; show();
      function show() {
        var t = st.text, pe = shannon(t), cls = [/[a-z]/.test(t) ? 26 : 0, /[A-Z]/.test(t) ? 26 : 0, /[0-9]/.test(t) ? 10 : 0, /[^a-zA-Z0-9]/.test(t) ? 33 : 0], pool = cls.reduce(function (a, c) { return a + c; }, 0);
        var naive = pool ? t.length * Math.log2(pool) : 0, lc = t.toLowerCase(), idx = COMMON.indexOf(lc);
        $('#mo', pane).innerHTML = '<table class="cx-tbl"><tr><th>Shannon entropy of this string</th><td data-shannon>' + pe.toFixed(2) + ' bits per character × ' + t.length + ' = <b>' + (pe * t.length).toFixed(1) + ' bits</b></td></tr>' +
          '<tr><th>Character pool (lower, upper, digits, symbols)</th><td>' + pool + ' possible characters ⇒ if every character were random: <b>' + naive.toFixed(1) + ' bits</b></td></tr>' +
          '<tr><th>What an attacker tries first</th><td data-verdict>' + (idx >= 0 ? '<b class="cx-bad">This is in the common-password list (position ' + (idx + 1) + ' of ' + COMMON.length + ' here): found in the first few guesses, so the real strength is only about ' + Math.log2(idx + 1).toFixed(1) + ' bits.</b>'
            : /^(.)\1+$/.test(t) ? '<b class="cx-bad">One repeated character: no information.</b>' : 'No match in this short list. A real attacker\'s wordlists hold billions of entries, including words with common substitutions.') + '</td></tr></table>' +
          '<p class="cx-note">Entropy is a property of <b>how a secret was generated</b>, not of how it looks. <code>abcdefghijkl</code> scores the same as a random-looking string, and four words picked at random from a 7,776-word list have <b>51.7 bits</b> however many letters they take. A tool can only show you an upper bound; it cannot see your generator.</p>';
      }
      pane.oninput = function (e) { if (e.target.id === 'txt') { st.text = e.target.value; show(); } };
      pane.onclick = function (e) {
        var s = e.target.closest('[data-s]'); if (s) { st.text = s.getAttribute('data-s'); $('#txt', pane).value = st.text; show(); }
        if (e.target.id === 'rnd') { var CH = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*()-_=+[]{};:,.<>?/', u = crypto.getRandomValues(new Uint8Array(16)); st.text = Array.prototype.map.call(u, function (v) { return CH[v % CH.length]; }).join(''); $('#txt', pane).value = st.text; show(); }
      };
    }
    function predict() {
      var M = 2147483648n, A = 1103515245n, C = 12345n;
      pane.innerHTML = '<div class="cx-row"><label class="cx-l">Seed of the weak generator (a linear congruential generator, <code>x = (1103515245·x + 12345) mod 2³¹</code>) <input type="number" id="seed" min="1" max="2147483647" aria-label="seed"></label></div>' +
        '<div class="cx-out" id="po" aria-live="polite"></div>';
      $('#seed', pane).value = st.seed; show();
      function show() {
        var x = BigInt(Math.max(1, Math.floor(+st.seed) || 1)), out = [], i;
        for (i = 0; i < 6; i++) { x = (A * x + C) % M; out.push(x); }
        // the attacker sees outputs 1-3, knows only the modulus, and solves for the multiplier and increment
        var d = inv(out[1] - out[0], M), a = null, c = null, pred = [], ok = false;
        if (d !== null) { a = (((out[2] - out[1]) * d) % M + M) % M; c = (((out[1] - a * out[0]) % M) + M) % M; var y = out[2]; for (i = 0; i < 3; i++) { y = (a * y + c) % M; pred.push(y); } ok = pred.every(function (v, k) { return v === out[3 + k]; }); }
        var rnd = Array.prototype.slice.call(crypto.getRandomValues(new Uint32Array(6))).map(function (v) { return BigInt(v >>> 1); }), d2 = inv(rnd[1] - rnd[0], M), pred2 = [], ok2 = false;
        if (d2 !== null) { var a2 = (((rnd[2] - rnd[1]) * d2) % M + M) % M, c2 = (((rnd[1] - a2 * rnd[0]) % M) + M) % M, y2 = rnd[2]; for (i = 0; i < 3; i++) { y2 = (a2 * y2 + c2) % M; pred2.push(y2); } ok2 = pred2.every(function (v, k) { return v === rnd[3 + k]; }); }
        var row = function (arr, from, cls) { return arr.map(function (v, k) { return '<span class="cx-cell ' + (k >= from ? cls : '') + '">' + v + '</span>'; }).join(''); };
        $('#po', pane).innerHTML = '<p class="cx-note"><b>Weak generator.</b> The attacker sees the first three outputs (plain), knows nothing but the modulus, and recovers the multiplier and increment with two subtractions and a modular inverse.</p>' +
          '<div class="cx-cells" data-actual>' + row(out, 3, 'cx-hid') + '</div>' +
          (d === null ? '<p class="cx-note">This seed gives an even difference, which has no modular inverse: try another seed (or use four outputs).</p>' : '<p class="cx-note" data-recovered>Recovered: multiplier <b class="mono">' + a + '</b>, increment <b class="mono">' + c + '</b>. Predictions for outputs 4 to 6:</p><div class="cx-cells" data-predicted>' + row(pred, 0, ok ? 'cx-ok-cell' : 'cx-bad-cell') + '</div>' +
            '<p class="' + (ok ? 'cx-bad' : 'cx-ok') + '" data-weak>' + (ok ? '✗ All three predictions match. Anyone who sees three tokens can compute every later one.' : 'The predictions did not match.') + '</p>') +
          '<p class="cx-note"><b>The operating system\'s generator</b> (<code>crypto.getRandomValues</code>). The same attack, applied to its outputs:</p><div class="cx-cells">' + row(rnd, 3, 'cx-hid') + '</div>' +
          '<p class="cx-note">Predictions: ' + (d2 === null ? 'none: the attack failed immediately.' : pred2.join(' ')) + '</p><p class="' + (ok2 ? 'cx-bad' : 'cx-ok') + '" data-strong>' + (ok2 ? 'Matched by coincidence: reload the lab.' : '✓ None of the predictions match: there is no formula to solve.') + '</p>';
      }
      pane.oninput = function (e) { if (e.target.id === 'seed') { st.seed = e.target.value; show(); } };
      pane.onclick = null;
    }
    function show() {
      $$('.cx-tabs button', b).forEach(function (x) { var on = x.getAttribute('data-t') === tab; x.classList.toggle('on', on); x.setAttribute('aria-selected', on); });
      pane.oninput = pane.onclick = null; (tab === 'measure' ? measure : predict)();
    }
    $('.cx-tabs', b).addEventListener('click', function (e) { var t = e.target.closest('[data-t]'); if (t) { tab = t.getAttribute('data-t'); show(); } });
    show();
    return r;
  };

  /* ================= cryptobench ================= */
  W.cryptobench = function () {
    var r = wrap('What does it cost on your device?', 'Runs the real operations in your browser\'s Web Crypto for about a tenth of a second each, then shows how many you get per second. Public-key and password operations are slower by orders of magnitude, which is why protocols use them sparingly.');
    var b = h('div', { html: '<div class="cx-row"><button type="button" class="btn" id="run">Run the benchmark</button><span class="cx-note" id="st"></span></div><div id="res"></div>' });
    r.appendChild(b);
    if (!subtle) { $('#st', b).textContent = 'This browser blocks the Web Crypto API here (it needs https or localhost).'; $('#run', b).disabled = true; return r; }
    function time(fn, ms) { // run fn repeatedly for about ms milliseconds; returns operations per second
      var t0 = performance.now(), n = 0, p = Promise.resolve();
      function step() { if (performance.now() - t0 >= ms) return Promise.resolve({ n: n, s: (performance.now() - t0) / 1000 }); return fn().then(function () { n++; return step(); }); }
      return p.then(step);
    }
    $('#run', b).onclick = function () {
      var btn = $('#run', b), res = $('#res', b), st = $('#st', b); btn.disabled = true; res.innerHTML = '';
      var buf = new Uint8Array(1 << 20), key, ecdsa, rsa, ed, ecdh1, ecdh2, rows = [], mb = 1;
      crypto.getRandomValues(buf.subarray(0, 65536));
      var tests = [
        ['SHA-256 (1 MiB)', function () { return subtle.digest('SHA-256', buf); }, 'MB', 1],
        ['AES-256-GCM encrypt (1 MiB)', function () { return subtle.encrypt({ name: 'AES-GCM', iv: crypto.getRandomValues(new Uint8Array(12)) }, key, buf); }, 'MB', 1],
        ['PBKDF2-SHA256, 100,000 iterations', function () { return subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: buf.subarray(0, 16), iterations: 100000 }, pbk, 256); }, 'op', 1],
        ['ECDH P-256 key agreement', function () { return subtle.deriveBits({ name: 'ECDH', public: ecdh2.publicKey }, ecdh1.privateKey, 256); }, 'op', 1],
        ['ECDSA P-256 sign', function () { return subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, ecdsa.privateKey, buf.subarray(0, 64)); }, 'op', 1],
        ['Ed25519 sign', function () { return subtle.sign('Ed25519', ed.privateKey, buf.subarray(0, 64)); }, 'op', 1],
        ['RSA-2048 sign (PSS)', function () { return subtle.sign({ name: 'RSA-PSS', saltLength: 32 }, rsa.privateKey, buf.subarray(0, 64)); }, 'op', 1]
      ], pbk;
      st.textContent = 'Preparing keys…';
      subtle.generateKey({ name: 'AES-GCM', length: 256 }, false, ['encrypt']).then(function (k) { key = k; return subtle.importKey('raw', buf.subarray(0, 16), 'PBKDF2', false, ['deriveBits']); })
        .then(function (k) { pbk = k; return subtle.generateKey({ name: 'ECDH', namedCurve: 'P-256' }, false, ['deriveBits']); })
        .then(function (k) { ecdh1 = k; return subtle.generateKey({ name: 'ECDH', namedCurve: 'P-256' }, false, ['deriveBits']); })
        .then(function (k) { ecdh2 = k; return subtle.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign']); })
        .then(function (k) { ecdsa = k; return subtle.generateKey('Ed25519', false, ['sign']).catch(function () { return null; }); })
        .then(function (k) { ed = k; var t0 = performance.now(); return subtle.generateKey({ name: 'RSA-PSS', modulusLength: 2048, publicExponent: new Uint8Array([1, 0, 1]), hash: 'SHA-256' }, false, ['sign']).then(function (kk) { rsa = kk; rows.push(['RSA-2048 key generation (one key)', null, performance.now() - t0]); }); })
        .then(function () {
          var i = 0;
          function next() {
            if (i >= tests.length) return Promise.resolve();
            var t = tests[i++]; if (/Ed25519/.test(t[0]) && !ed) { rows.push([t[0], 'unsupported in this browser', null]); return next(); }
            st.textContent = 'Measuring ' + t[0] + '…';
            return time(t[1], 120).then(function (m) { rows.push([t[0], t[2] === 'MB' ? (m.n / m.s).toFixed(0) + ' MB/s' : (m.n / m.s >= 100 ? Math.round(m.n / m.s).toLocaleString() : (m.n / m.s).toFixed(1)) + ' per second', m.s / m.n * 1000]); return next(); });
          }
          return next();
        }).then(function () {
          var max = Math.max.apply(null, rows.map(function (x) { return x[2] || 0; }));
          res.innerHTML = '<table class="cx-tbl cx-bench" data-bench><tr><th>Operation</th><th>Rate</th><th>Time for one</th></tr>' + rows.map(function (x) {
            var w = x[2] ? Math.max(2, Math.round(Math.log10(x[2] * 1000 + 1) / Math.log10(max * 1000 + 1) * 100)) : 0;
            return '<tr><td>' + esc(x[0]) + '</td><td>' + esc(x[1] || '—') + '</td><td><span class="cx-bar"><i style="width:' + w + '%"></i></span> ' + (x[2] ? (x[2] < 1 ? (x[2] * 1000).toFixed(0) + ' µs' : x[2] < 1000 ? x[2].toFixed(1) + ' ms' : (x[2] / 1000).toFixed(2) + ' s') : '') + '</td></tr>'; }).join('') + '</table>' +
            '<p class="cx-note">Hashing and AES run at hundreds of megabytes a second because the CPU has instructions for them. A signature costs far more than a hash, an RSA key pair far more than a signature, and the password hash is slow on purpose. (Bars use a log scale; numbers vary with your hardware and browser.)</p>';
          st.textContent = 'Done.'; btn.disabled = false;
        }).catch(function (e) { st.textContent = 'The benchmark stopped: ' + e.name; btn.disabled = false; });
    };
    return r;
  };

  /* ================= classic ================= */
  var ENGLISH = [8.2, 1.5, 2.8, 4.3, 12.7, 2.2, 2.0, 6.1, 7.0, 0.15, 0.77, 4.0, 2.4, 6.7, 7.5, 1.9, 0.095, 6.0, 6.3, 9.1, 2.8, 0.98, 2.4, 0.15, 2.0, 0.074];
  var SUBKEY = 'JFWIHYOTZSNXPQAGVLDRCBUMEK', RANKED = 'ETAOINSHRDLCUMWFGYPBVKJXQZ';
  var SUBCT = 'RTHDHWCLZREAYJWZGTHLPCDRQARIHGHQIAQNHHGZQORTHPHRTAIDHWLHRZRPCDRIHGHQIAQXEAQRTHNHEJQIRTHNHEPCDRFHXAQOJQILJQIAPHQACOTRTJRJQHQHPEWJQQAROCHDDZRYLHVCHQWEJQJXEDZDFLANHHBHLEDZPGXHDCFDRZRCRZAQWZGTHLWHQRCLZHDJOAFHWJCDHJXHRRHLRTJRZDWAPPAQZQRTHXJQOCJOHDRJEDWAPPAQJYRHLZRZDLHGXJWHIFEJQARTHLXHRRHLRTHBZOHQHLHWZGTHLRLZHIRATZIHRTADHWACQRDFECDZQODHBHLJXDTZYRDZQRCLQFCRJGJRZHQRJQJXEDRYZQIDRTHXHQORTAYRTHNHEJQIRTHQDAXBHDHJWTWAXCPQAQZRDAUQ';
  var VIGPT = 'THESECURITYOFACIPHERMUSTNOTDEPENDONKEEPINGTHEMETHODSECRETITMUSTDEPENDONLYONTHEKEYANDTHEKEYMUSTBELONGANDRANDOMENOUGHTHATANENEMYCANNOTGUESSITFREQUENCYANALYSISBROKEEVERYSIMPLESUBSTITUTIONCIPHERCENTURIESAGOBECAUSEALETTERTHATISCOMMONINTHELANGUAGESTAYSCOMMONAFTERITISREPLACEDBYANOTHERLETTERTHEVIGENERECIPHERTRIEDTOHIDETHOSECOUNTSBYUSINGSEVERALSHIFTSINTURNBUTAPATIENTANALYSTFINDSTHELENGTHOFTHEKEYANDTHENSOLVESEACHCOLUMNONITSOWN';
  var A_ = 65;
  function lettersOf(s) { return s.toUpperCase().replace(/[^A-Z]/g, ''); }
  function vig(t, k, sign) { var o = '', i; for (i = 0; i < t.length; i++) o += String.fromCharCode(((t.charCodeAt(i) - A_ + sign * (k.charCodeAt(i % k.length) - A_)) % 26 + 26) % 26 + A_); return o; }
  function ioc(s) { var n = s.length, c = new Array(26).fill(0), i, sum = 0; if (n < 2) return 0; for (i = 0; i < n; i++) c[s.charCodeAt(i) - A_]++; for (i = 0; i < 26; i++) sum += c[i] * (c[i] - 1); return sum / (n * (n - 1)); }
  function chi2(col, shift) { var n = col.length, c = new Array(26).fill(0), i, s = 0; for (i = 0; i < n; i++) c[(col.charCodeAt(i) - A_ - shift + 26) % 26]++; for (i = 0; i < 26; i++) { var e = ENGLISH[i] / 100 * n; s += (c[i] - e) * (c[i] - e) / e; } return s; }
  function rail(text, n, decrypt) {
    var pat = [], r = 0, d = 1, i; for (i = 0; i < text.length; i++) { pat.push(r); if (n > 1) { if (r === 0) d = 1; else if (r === n - 1) d = -1; r += d; } }
    var order = text.split('').map(function (_, k) { return k; }).sort(function (a, b) { return pat[a] - pat[b] || a - b; });
    if (!decrypt) return { out: order.map(function (k) { return text[k]; }).join(''), pat: pat };
    var o = new Array(text.length); order.forEach(function (k, pos) { o[k] = text[pos]; }); return { out: o.join(''), pat: pat };
  }
  W.classic = function (args) {
    var r = wrap('Classical cipher workbench', 'Three ciphers you can break. <b>Substitution</b>: solve a monoalphabetic cipher by hand, with letter counts to help. <b>Vigenère</b>: the index of coincidence finds the key length. <b>Rail fence</b>: a transposition keeps the letter counts.');
    var tab = (args && args.tab) || 'sub';
    var st = { sct: SUBCT, map: {}, vk: 'CIPHER', vpt: VIGPT, vrec: '', rails: 3, rtxt: 'WEAREDISCOVEREDFLEEATONCE', rdec: false };
    var b = h('div', { html: tabBar([['sub', 'Substitution'], ['vig', 'Vigenère'], ['rail', 'Rail fence']], tab) + '<div id="pane"></div>' });
    r.appendChild(b);
    var pane = $('#pane', b);
    function freqBars(text, label) {
      var c = new Array(26).fill(0), i, n = 0; for (i = 0; i < text.length; i++) { c[text.charCodeAt(i) - A_]++; n++; }
      var mx = Math.max.apply(null, c) || 1;
      return '<div class="cx-freq" aria-label="' + esc(label) + '">' + c.map(function (v, k) { return '<div class="cx-fb"><i style="height:' + Math.round(v / mx * 100) + '%" title="' + String.fromCharCode(A_ + k) + ': ' + v + '"></i><span>' + String.fromCharCode(A_ + k) + '</span></div>'; }).join('') + '</div>';
    }
    function sub() {
      pane.innerHTML = '<label class="cx-l">Ciphertext (one-to-one substitution; paste your own, letters only) <textarea id="ct" rows="4" spellcheck="false"></textarea></label>' + '<div id="fq"></div>' +
        '<p class="cx-note">For each ciphertext letter, type the plaintext letter you think it stands for:</p><div class="cx-map" id="map"></div>' +
        '<div class="cx-row"><button type="button" class="btn" id="guess">Guess by frequency</button><button type="button" class="btn sec" id="clear">Clear</button><button type="button" class="btn sec" id="reveal">Reveal the key</button></div>' +
        '<div class="cx-plain mono" id="pt" aria-live="polite"></div><p class="cx-note" id="why"></p>';
      $('#ct', pane).value = st.sct; $('#fq', pane).innerHTML = freqBars(lettersOf(st.sct), 'Ciphertext letter counts');
      var m = $('#map', pane); m.innerHTML = Array.apply(null, Array(26)).map(function (_, k) { var L = String.fromCharCode(A_ + k); return '<label><span>' + L + '</span><input type="text" maxlength="1" data-c="' + L + '" aria-label="plaintext for ' + L + '" autocomplete="off"></label>'; }).join('');
      function fill() { $$('#map input', pane).forEach(function (i) { i.value = st.map[i.getAttribute('data-c')] || ''; }); }
      function draw() {
        var ct = lettersOf(st.sct), o = '', i, right = 0, mapped = 0;
        for (i = 0; i < ct.length; i++) { var p = st.map[ct[i]]; if (p) { mapped++; o += '<b>' + p + '</b>'; } else o += '<u>' + ct[i].toLowerCase() + '</u>'; if ((i + 1) % 60 === 0) o += '<br>'; }
        $('#pt', pane).innerHTML = o;
        $('#why', pane).innerHTML = 'Mapped letters (bold) are your guesses; lowercase letters are still ciphertext. ' + (mapped ? '<b>' + mapped + '</b> of ' + ct.length + ' letters mapped so far (a guess is not always right). ' : '') + 'Look for the one-letter words, <code>THE</code>, and double letters. In English the commonest letters are E, T, A, O, I, N, so the commonest ciphertext letters are probably those.';
        fill();
      }
      pane.oninput = function (e) {
        if (e.target.id === 'ct') { st.sct = e.target.value; st.map = {}; $('#fq', pane).innerHTML = freqBars(lettersOf(st.sct), 'Ciphertext letter counts'); draw(); }
        else if (e.target.getAttribute && e.target.getAttribute('data-c')) { var v = e.target.value.toUpperCase().replace(/[^A-Z]/g, ''); if (v) st.map[e.target.getAttribute('data-c')] = v; else delete st.map[e.target.getAttribute('data-c')]; draw(); }
      };
      pane.onclick = function (e) {
        if (e.target.id === 'guess') { var ct = lettersOf(st.sct), c = new Array(26).fill(0), i; for (i = 0; i < ct.length; i++) c[ct.charCodeAt(i) - A_]++; var order = c.map(function (v, k) { return k; }).filter(function (k) { return c[k] > 0; }).sort(function (a, b) { return c[b] - c[a]; }); st.map = {}; order.forEach(function (k, rank) { st.map[String.fromCharCode(A_ + k)] = RANKED[rank]; }); draw(); }
        if (e.target.id === 'clear') { st.map = {}; draw(); }
        if (e.target.id === 'reveal') { st.map = {}; for (var k = 0; k < 26; k++) st.map[SUBKEY[k]] = String.fromCharCode(A_ + k); draw(); }
      };
      draw();
    }
    function vigenere() {
      pane.innerHTML = '<div class="cx-row"><label class="cx-l">Key word <input type="text" id="vk" maxlength="12" spellcheck="false" autocomplete="off" aria-label="key word"></label></div><label class="cx-l">Plaintext <textarea id="vp" rows="3" spellcheck="false"></textarea></label>' +
        '<div class="cx-plain mono" id="vc" aria-live="polite"></div><p class="cx-note">Index of coincidence of the ciphertext split into <i>L</i> columns, one per key letter. English is about 0.066, random letters about 0.038. The right <i>L</i> makes every column a plain Caesar shift of English, and the index jumps:</p><div id="ic"></div>' +
        '<div class="cx-row"><button type="button" class="btn" id="rec">Recover the key from the ciphertext alone</button></div><p class="cx-note" id="rk" aria-live="polite"></p>';
      $('#vk', pane).value = st.vk; $('#vp', pane).value = st.vpt;
      function draw() {
        var k = lettersOf(st.vk) || 'A', pt = lettersOf(st.vpt), ct = vig(pt, k, 1);
        $('#vc', pane).textContent = ct.replace(/(.{5})/g, '$1 ').trim();
        var vals = [], L, best = 0; for (L = 1; L <= 12; L++) { var cols = [], i; for (i = 0; i < L; i++) { var col = ''; for (var j = i; j < ct.length; j += L) col += ct[j]; cols.push(col); } var avg = cols.reduce(function (a, c) { return a + ioc(c); }, 0) / L; vals.push(avg); if (avg > best) best = avg; }
        var pick = 0; for (L = 0; L < 12; L++) { if (vals[L] >= 0.9 * best) { pick = L; break; } }
        $('#ic', pane).innerHTML = '<div class="cx-ioc">' + vals.map(function (v, i) { return '<div class="cx-ib' + (i === pick && ct.length > 40 ? ' hit' : '') + '" data-l="' + (i + 1) + '" data-v="' + v.toFixed(3) + '"><i style="height:' + Math.round(v / 0.07 * 100) + '%"></i><span>' + (i + 1) + '</span><em>' + v.toFixed(3) + '</em></div>'; }).join('') + '</div>';
        st.guessLen = pick + 1; st.ct = ct;
        $('#rk', pane).textContent = '';
      }
      pane.oninput = function (e) { if (e.target.id === 'vk') st.vk = e.target.value; if (e.target.id === 'vp') st.vpt = e.target.value; draw(); };
      pane.onclick = function (e) {
        if (e.target.id === 'rec') { var ct = st.ct, L = st.guessLen, key = '', i, s; for (i = 0; i < L; i++) { var col = ''; for (var j = i; j < ct.length; j += L) col += ct[j]; var bs = 0, bc = Infinity; for (s = 0; s < 26; s++) { var c = chi2(col, s); if (c < bc) { bc = c; bs = s; } } key += String.fromCharCode(A_ + bs); }
          $('#rk', pane).innerHTML = 'Key length <b>' + L + '</b>, recovered key <b class="mono" data-key>' + key + '</b>' + (key === lettersOf(st.vk) ? ' ✓ matches the key you chose.' : '. (Short texts can mislead; a longer message helps.)'); }
      };
      draw();
    }
    function railfence() {
      pane.innerHTML = '<div class="cx-row"><label class="cx-l">Rails <b id="rn" class="mono"></b><input type="range" id="rails" min="2" max="6" aria-label="number of rails"></label><label class="cx-l cx-inline"><input type="checkbox" id="rdec"> Treat the text as ciphertext and decrypt</label></div>' +
        '<label class="cx-l">Text <input type="text" id="rt" spellcheck="false" autocomplete="off"></label><div id="rg" class="cx-grid mono"></div><div class="cx-plain mono" id="ro" aria-live="polite"></div><p class="cx-note" id="rw"></p>';
      $('#rails', pane).value = st.rails; $('#rt', pane).value = st.rtxt; $('#rdec', pane).checked = st.rdec;
      function draw() {
        var t = lettersOf(st.rtxt), res = rail(t, st.rails, st.rdec), pat = st.rdec ? rail(t, st.rails, false).pat : res.pat;
        $('#rn', pane).textContent = st.rails;
        var shown = st.rdec ? res.out : t, g = '', rr, i;
        for (rr = 0; rr < st.rails; rr++) { g += '<div>'; for (i = 0; i < shown.length; i++) g += pat[i] === rr ? '<b>' + shown[i] + '</b>' : '<s>·</s>'; g += '</div>'; }
        $('#rg', pane).innerHTML = g; $('#ro', pane).textContent = res.out;
        $('#rw', pane).innerHTML = 'The letters are only <b>rearranged</b>: the index of coincidence of the output (' + ioc(res.out).toFixed(3) + ') equals the plaintext\'s (' + ioc(t).toFixed(3) + '), so frequency analysis sees plain English counts. ' + (st.rdec ? 'Decrypting: the grid shows where each letter belongs.' : 'The grid is the zig-zag the letters are written in; read it row by row for the ciphertext.');
      }
      pane.oninput = function (e) { if (e.target.id === 'rails') st.rails = +e.target.value; if (e.target.id === 'rt') st.rtxt = e.target.value; if (e.target.id === 'rdec') st.rdec = e.target.checked; draw(); };
      pane.onclick = null; draw();
    }
    function show() {
      $$('.cx-tabs button', b).forEach(function (x) { var on = x.getAttribute('data-t') === tab; x.classList.toggle('on', on); x.setAttribute('aria-selected', on); });
      pane.oninput = pane.onclick = null; (tab === 'sub' ? sub : tab === 'vig' ? vigenere : railfence)();
    }
    $('.cx-tabs', b).addEventListener('click', function (e) { var t = e.target.closest('[data-t]'); if (t) { tab = t.getAttribute('data-t'); show(); } });
    show();
    return r;
  };

  /* ================= xorlab ================= */
  function bin8(v) { return ('00000000' + v.toString(2)).slice(-8); }
  W.xorlab = function (args) {
    var r = wrap('XOR lab', '<b>Bits</b>: XOR a message with a key, bit by bit; the same operation undoes it. <b>Reuse</b>: encrypt two messages with the same key and see the key cancel out.');
    var tab = (args && args.tab) || 'bits';
    var st = { p: 'Hi!', k: 'K', m1: 'pay alice 100 dollars', m2: 'pay mallory 9 dollars', guess: 'pay alice 100 dollars' };
    var KEY = [0x3a, 0xc7, 0x15, 0x9e, 0x62, 0xd1, 0x48, 0x0b, 0xf3, 0x77, 0x2c, 0xa5, 0x86, 0x19, 0xe0, 0x54, 0x31, 0xbd, 0x6f, 0x02, 0xca, 0x98, 0x45, 0x7e, 0xd3, 0x10, 0xab, 0x66, 0xf9, 0x2d];
    var b = h('div', { html: tabBar([['bits', 'Bits'], ['reuse', 'Reuse']], tab) + '<div id="pane"></div>' });
    r.appendChild(b);
    var pane = $('#pane', b);
    function bits() {
      pane.innerHTML = '<div class="cx-row"><label class="cx-l">Plaintext <input type="text" id="p" maxlength="8" spellcheck="false" autocomplete="off"></label><label class="cx-l">Key (repeats if shorter) <input type="text" id="k" maxlength="8" spellcheck="false" autocomplete="off"></label></div><div id="rows"></div><p class="cx-note" id="nt"></p>';
      $('#p', pane).value = st.p; $('#k', pane).value = st.k;
      function draw() {
        var p = enc.encode(st.p), k = enc.encode(st.k.length ? st.k : '\0'), c = Array.prototype.map.call(p, function (v, i) { return v ^ k[i % k.length]; });
        var row = function (label, arr, cls) { return '<div class="cx-brow"><span class="cx-bl">' + label + '</span>' + Array.prototype.map.call(arr, function (v) { return '<span class="cx-byte ' + cls + '">' + bin8(v).replace(/(.{4})/, '$1 ') + '<small>' + ('0' + v.toString(16)).slice(-2) + '</small></span>'; }).join('') + '</div>'; };
        var kk = Array.prototype.map.call(p, function (_, i) { return k[i % k.length]; }), back = c.map(function (v, i) { return v ^ kk[i]; });
        $('#rows', pane).innerHTML = row('plaintext', p, 'p') + row('key', kk, 'k') + '<div class="cx-brow cx-sep"><span class="cx-bl">⊕ =</span></div>' + row('ciphertext', c, 'c') + row('⊕ key again', back, 'p');
        $('#nt', pane).innerHTML = 'Each output bit is 1 where the two input bits <b>differ</b>. XORing the ciphertext with the same key returns the plaintext (last row): ' + esc(String.fromCharCode.apply(null, back)) + '. Change one plaintext bit and exactly one ciphertext bit changes: no diffusion, which is why XOR alone is malleable.';
      }
      pane.oninput = function (e) { if (e.target.id === 'p') st.p = e.target.value.replace(/[^\x20-\x7e]/g, ''); if (e.target.id === 'k') st.k = e.target.value.replace(/[^\x20-\x7e]/g, ''); draw(); };
      pane.onclick = null; draw();
    }
    function reuse() {
      pane.innerHTML = '<p class="cx-note">Two messages, encrypted with the <b>same</b> secret key stream. You see only the ciphertexts.</p><label class="cx-l">Message 1 <input type="text" id="m1" maxlength="30" spellcheck="false" autocomplete="off"></label><label class="cx-l">Message 2 <input type="text" id="m2" maxlength="30" spellcheck="false" autocomplete="off"></label><div id="ro" class="cx-out"></div>' +
        '<label class="cx-l">Your guess for message 1 (a "crib") <input type="text" id="g" maxlength="30" spellcheck="false" autocomplete="off"></label><div class="cx-plain mono" id="rv" aria-live="polite"></div><p class="cx-note" id="rn"></p>';
      $('#m1', pane).value = st.m1; $('#m2', pane).value = st.m2; $('#g', pane).value = st.guess;
      function draw() {
        var a = enc.encode(st.m1), bb = enc.encode(st.m2), n = Math.min(a.length, bb.length, KEY.length), c1 = [], c2 = [], x = [], i;
        for (i = 0; i < n; i++) { c1.push(a[i] ^ KEY[i]); c2.push(bb[i] ^ KEY[i]); x.push(c1[i] ^ c2[i]); }
        var g = enc.encode(st.guess), rec = '';
        for (i = 0; i < Math.min(n, g.length); i++) { var v = x[i] ^ g[i]; rec += v >= 32 && v < 127 ? String.fromCharCode(v) : '·'; }
        $('#ro', pane).innerHTML = '<table class="cx-tbl"><tr><th>Ciphertext 1</th><td class="mono">' + c1.map(function (v) { return ('0' + v.toString(16)).slice(-2); }).join(' ') + '</td></tr><tr><th>Ciphertext 2</th><td class="mono">' + c2.map(function (v) { return ('0' + v.toString(16)).slice(-2); }).join(' ') + '</td></tr><tr><th>C1 ⊕ C2</th><td class="mono" data-x>' + x.map(function (v) { return ('0' + v.toString(16)).slice(-2); }).join(' ') + '</td></tr></table>';
        $('#rv', pane).innerHTML = 'Message 2, recovered with the guess: <b data-rec>' + esc(rec) + '</b>';
        $('#rn', pane).innerHTML = 'The key never appeared. <code>C1 ⊕ C2</code> equals <code>P1 ⊕ P2</code>, so any correct guess about one message reveals the same stretch of the other. A wrong guess gives gibberish (·). Reusing a key stream is the flaw behind the two-time pad, WEP, and a repeated AES-GCM nonce.';
      }
      pane.oninput = function (e) { if (e.target.id === 'm1') st.m1 = e.target.value.replace(/[^\x20-\x7e]/g, ''); if (e.target.id === 'm2') st.m2 = e.target.value.replace(/[^\x20-\x7e]/g, ''); if (e.target.id === 'g') st.guess = e.target.value.replace(/[^\x20-\x7e]/g, ''); draw(); };
      pane.onclick = null; draw();
    }
    function show() {
      $$('.cx-tabs button', b).forEach(function (x) { var on = x.getAttribute('data-t') === tab; x.classList.toggle('on', on); x.setAttribute('aria-selected', on); });
      pane.oninput = pane.onclick = null; (tab === 'bits' ? bits : reuse)();
    }
    $('.cx-tabs', b).addEventListener('click', function (e) { var t = e.target.closest('[data-t]'); if (t) { tab = t.getAttribute('data-t'); show(); } });
    show();
    return r;
  };

  /* ================= ecblab ================= */
  W.ecblab = function () {
    var r = wrap('The ECB penguin, with a padlock', 'A 64 × 64 picture, one byte per pixel, encrypted with <b>real AES-128</b> in three modes. Identical 16-byte blocks of pixels give identical ciphertext blocks in ECB, so the outline survives. CBC and CTR hide it.');
    var N = 64;
    var b = h('div', { html: '<div class="cx-row"><button type="button" class="btn" id="go">Encrypt again with a new key</button><span class="cx-note" id="st"></span></div><div class="cx-imgs"><figure><canvas id="c0" width="' + N + '" height="' + N + '" aria-label="original picture"></canvas><figcaption>Plaintext</figcaption></figure><figure><canvas id="c1" width="' + N + '" height="' + N + '" aria-label="ECB ciphertext as a picture"></canvas><figcaption>AES-ECB</figcaption></figure><figure><canvas id="c2" width="' + N + '" height="' + N + '" aria-label="CBC ciphertext as a picture"></canvas><figcaption>AES-CBC</figcaption></figure><figure><canvas id="c3" width="' + N + '" height="' + N + '" aria-label="CTR ciphertext as a picture"></canvas><figcaption>AES-CTR</figcaption></figure></div><p class="cx-note" id="rp"></p>' });
    r.appendChild(b);
    if (!subtle) { $('#st', b).textContent = 'This browser blocks the Web Crypto API here (it needs https or localhost).'; return r; }
    var img = new Uint8Array(N * N), x, y;
    for (y = 0; y < N; y++) for (x = 0; x < N; x++) {
      var inShield = (x > 12 && x < 52 && y > 6 && y < 40) || (y >= 40 && y < 58 && Math.abs(x - 32) < (58 - y) * 1.1 + 1), keyhole = (Math.pow(x - 32, 2) + Math.pow(y - 24, 2) < 30) || (x > 29 && x < 35 && y >= 24 && y < 40);
      img[y * N + x] = inShield ? (keyhole ? 255 : 90) : 255;
    }
    function draw(id, bytes) { var c = $('#' + id, b), g = c.getContext('2d'), d = g.createImageData(N, N), i; for (i = 0; i < N * N; i++) { d.data[i * 4] = d.data[i * 4 + 1] = d.data[i * 4 + 2] = bytes[i]; d.data[i * 4 + 3] = 255; } g.putImageData(d, 0, 0); }
    draw('c0', img);
    function run() {
      $('#st', b).textContent = 'Encrypting…';
      var raw = crypto.getRandomValues(new Uint8Array(16)), cbc, ctr, zero = new Uint8Array(16), n = N * N, blocks = n / 16;
      Promise.all([subtle.importKey('raw', raw, 'AES-CBC', false, ['encrypt']), subtle.importKey('raw', raw, 'AES-CTR', false, ['encrypt'])]).then(function (ks) {
        cbc = ks[0]; ctr = ks[1];
        var jobs = [], i; for (i = 0; i < blocks; i++) jobs.push(subtle.encrypt({ name: 'AES-CBC', iv: zero }, cbc, img.slice(i * 16, i * 16 + 16)).then(function (c) { return new Uint8Array(c).slice(0, 16); }));   // one block with a zero IV is exactly ECB
        return Promise.all(jobs.concat([subtle.encrypt({ name: 'AES-CBC', iv: crypto.getRandomValues(new Uint8Array(16)) }, cbc, img), subtle.encrypt({ name: 'AES-CTR', counter: crypto.getRandomValues(new Uint8Array(16)), length: 64 }, ctr, img)]));
      }).then(function (res) {
        var ecb = new Uint8Array(n), i; for (i = 0; i < blocks; i++) ecb.set(res[i], i * 16);
        draw('c1', ecb); draw('c2', new Uint8Array(res[blocks]).slice(0, n)); draw('c3', new Uint8Array(res[blocks + 1]));
        var seen = {}, dup = 0; for (i = 0; i < blocks; i++) { var k = hex(ecb.slice(i * 16, i * 16 + 16)); if (seen[k]) dup++; seen[k] = 1; }
        var sc = {}, dc = 0, cb = new Uint8Array(res[blocks]); for (i = 0; i < blocks; i++) { var k2 = hex(cb.slice(i * 16, i * 16 + 16)); if (sc[k2]) dc++; sc[k2] = 1; }
        $('#rp', b).innerHTML = 'Of ' + blocks + ' blocks, <b data-ecb-dups>' + dup + '</b> ECB ciphertext blocks are repeats of an earlier one, against <b data-cbc-dups>' + dc + '</b> in CBC. Every repeat tells an observer that the same 16 bytes of the picture occurred twice.';
        $('#st', b).textContent = 'Done.';
      }).catch(function (e) { $('#st', b).textContent = 'Stopped: ' + e.name; });
    }
    $('#go', b).onclick = run; run();
    return r;
  };

  /* ================= rsalab ================= */
  W.rsalab = function () {
    var r = wrap('RSA lab: keys, encryption, and the attacker', 'Choose two primes and a public exponent. The lab builds the key, encrypts a number, decrypts it, and then plays the attacker: factor <i>n</i> by trial division and recover the private key. Bigger primes make the attacker\'s job take longer, and real keys have primes of about 1024 bits.');
    var PRIMES = [['61,53', 'tiny: 61 and 53'], ['4093,4091', '12-bit primes'], ['1048573,1048571', '20-bit primes'], ['67108859,67108837', '26-bit primes']];
    var st = { pq: '61,53', e: 17, m: 65 };
    var b = h('div', { html: '<div class="cx-row"><label class="cx-l">Primes <i>p</i>, <i>q</i> <select id="pq" aria-label="primes">' + PRIMES.map(function (p) { return '<option value="' + p[0] + '">' + p[1] + '</option>'; }).join('') + '</select></label><label class="cx-l">Public exponent <i>e</i> <select id="e" aria-label="public exponent"><option>3</option><option>17</option><option>65537</option></select></label><label class="cx-l">Message (a number below <i>n</i>) <input type="number" id="m" min="2" aria-label="message number"></label></div><div id="o" class="cx-out" aria-live="polite"></div><div class="cx-row"><button type="button" class="btn" id="atk">Attack: factor n</button></div><div id="ao" class="cx-out" aria-live="polite"></div>' });
    r.appendChild(b);
    function keys() {
      var pq = st.pq.split(',').map(function (v) { return BigInt(v); }), p = pq[0], q = pq[1], n = p * q, phi = (p - 1n) * (q - 1n), e = BigInt(st.e), d = inv(e, phi);
      return { p: p, q: q, n: n, phi: phi, e: e, d: d };
    }
    function draw() {
      var k = keys(), o = $('#o', b);
      $('#pq', b).value = st.pq; $('#e', b).value = String(st.e); $('#m', b).value = st.m; $('#ao', b).innerHTML = '';
      if (k.d === null) { o.innerHTML = '<p class="cx-bad">e = ' + k.e + ' shares a factor with φ(n) = ' + k.phi + ', so there is no private exponent. Pick another e (or other primes).</p>'; return; }
      var m = BigInt(Math.max(2, Math.floor(+st.m) || 2)); var warn = m >= k.n ? ' (too big: it must be below n, so it is reduced)' : ''; m = m % k.n;
      var c = bigPow(m, k.e, k.n), back = bigPow(c, k.d, k.n);
      o.innerHTML = '<table class="cx-tbl" data-rsa><tr><th>n = p·q</th><td class="mono" data-n>' + k.n + ' (' + k.n.toString(2).length + ' bits)</td></tr><tr><th>φ(n) = (p−1)(q−1)</th><td class="mono">' + k.phi + '</td></tr><tr><th>Public key (n, e)</th><td class="mono">(' + k.n + ', ' + k.e + ')</td></tr><tr><th>Private exponent d = e⁻¹ mod φ(n)</th><td class="mono" data-d>' + k.d + '</td></tr>' +
        '<tr><th>Encrypt: c = m<sup>e</sup> mod n</th><td class="mono">' + m + warn + ' → <b data-c>' + c + '</b></td></tr><tr><th>Decrypt: m = c<sup>d</sup> mod n</th><td class="mono">' + c + ' → <b data-back>' + back + '</b> ' + (back === m ? '✓' : '✗') + '</td></tr></table>';
    }
    b.addEventListener('input', function (e) { if (e.target.id === 'm') { st.m = e.target.value; draw(); } });
    b.addEventListener('change', function (e) { if (e.target.id === 'pq') { st.pq = e.target.value; draw(); } if (e.target.id === 'e') { st.e = +e.target.value; draw(); } });
    b.addEventListener('click', function (e) {
      if (e.target.id !== 'atk') return;
      var k = keys(), n = Number(k.n), t0 = performance.now(), f = 0, i;
      if (k.d === null) return;
      var lim = Math.floor(Math.sqrt(n)), tries = 0;
      for (i = 3; i <= lim; i += 2) { tries++; if (n % i === 0) { f = i; break; } } if (!f && n % 2 === 0) f = 2;
      var ms = performance.now() - t0, p = BigInt(f), q = k.n / p, d = inv(k.e, (p - 1n) * (q - 1n));
      var rate = tries / Math.max(ms, 1) * 1000, rows = [64, 128, 256, 512, 1024, 2048].map(function (bits) { var secs = Math.pow(2, bits / 2) / Math.max(rate, 1); return '<tr><td>' + bits + '-bit modulus</td><td class="mono">2^' + (bits / 2) + ' divisions</td><td>' + esc(human(secs)) + '</td></tr>'; }).join('');
      $('#ao', b).innerHTML = '<p data-attack>Trial division found <b>p = ' + f + '</b>, <b>q = ' + q + '</b> after <b>' + tries.toLocaleString() + '</b> divisions (' + (ms < 1 ? 'under a millisecond' : Math.round(ms) + ' ms') + '). The private exponent follows at once: <b>d = ' + d + '</b>' + (d === k.d ? ' ✓ the same one.' : '') + '</p>' +
        '<p class="cx-note">At this machine\'s speed (' + Math.round(rate).toLocaleString() + ' divisions per second) trial division would need, for real sizes:</p><table class="cx-tbl"><tr><th>Size</th><th>Work</th><th>Time</th></tr>' + rows + '</table><p class="cx-note">Trial division is the naive method. The best real algorithm (the general number field sieve) is far faster, which is why RSA-2048 is considered only about as hard as a 112-bit symmetric key. But it is still infeasible, and 2048 bits is the minimum for new keys.</p>';
    });
    draw();
    return r;
  };
})();
