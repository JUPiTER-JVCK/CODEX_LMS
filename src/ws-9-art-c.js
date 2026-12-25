/* Opening pictures: Cryptography, Defensive Security and Ethical Hacking. The kit is in ws-9-art-a.js. */
(function () {
  'use strict';
  var A = window.__art; if (!A) return;
  var SC = A.SC, n = A.n, rnd = A.rnd, gauss = A.gauss, range = A.range, map = A.map, dot = A.dot, box = A.box, line = A.line, path = A.path, text = A.text, group = A.group, poly = A.poly, curve = A.curve, arrow = A.arrow, delay = A.delay, cross = A.cross, lock = A.lock, key = A.key, doc = A.doc, person = A.person;
  function bits(hex) { return hex.split('').map(function (c) { return ('000' + parseInt(c, 16).toString(2)).slice(-4); }).join('').split('').map(Number); }

  SC.crypto = function () {
    var M = 'MEET AT NOON'.split(''), R = rnd(77), o = '', L = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';
    M.forEach(function (c, i) {
      var y = 24 + Math.floor(i / 4) * 34, x = (i % 4) * 34;
      o += box(34 + x, y, 28, 28, 'a', 5, 'opacity="' + (c === ' ' ? 0.25 : 1) + '"') + text(48 + x, y + 19, c, 'tp mid') + box(598 + x, y, 28, 28, 'a', 5, 'opacity="' + (c === ' ' ? 0.25 : 1) + '"') + text(612 + x, y + 19, c, 'tp mid');
    });
    range(27).forEach(function (i) { var x = 244 + (i % 9) * 31, y = 30 + Math.floor(i / 9) * 31; o += box(x, y, 25, 25, 'mu', 4) + text(x + 12.5, y + 17, L[Math.floor(R() * 36)], 'tx mid pulse', delay(R() * 2.4)); });
    o += arrow(180, 73, 228, 73, 'sa w2 flow') + arrow(536, 73, 584, 73, 'sa w2 flow') + key(76, 156, 'sb') + key(692, 156, 'sb', true);
    return o + path('M352 152q28 -20 56 0q-28 20 -56 0z', 'sbad w2') + dot(380, 152, 5, 'bad') + text(424, 157, 'sees only this', 'tbad');
  };

  SC['crypto-classical'] = function () {
    var L = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', o = '', cx = 122, cy = 95, f = [8.2, 1.5, 2.8, 4.3, 12.7, 2.2, 2, 6.1, 7, 0.2, 0.8, 4, 2.4, 6.7, 7.5, 1.9, 0.1, 6, 6.3, 9.1, 2.8, 1, 2.4, 0.2, 2, 0.1];
    o += dot(cx, cy, 88, 'mu') + dot(cx, cy, 66, 'a') + dot(cx, cy, 43, 'panel');
    var ring = function (r, shift, cls) { return map(26, function (i) { var a = (i / 26) * 2 * Math.PI - Math.PI / 2; return text(cx + r * Math.cos(a), cy + r * Math.sin(a) + 4.5, L[(i + shift) % 26], cls + ' mid', 'style="font-size:12px"'); }); };
    o += ring(77, 0, 'tb') + ring(54.5, 3, 'tp') + text(cx, cy + 5, '+3', 'ta mid', 'style="font-size:20px"');
    f.forEach(function (v, i) { var x = 262 + i * 18.4; o += box(x, 86 - v * 5.6, 14, v * 5.6, 'a', 2, 'opacity=".85"') + box(262 + ((i + 3) % 26) * 18.4, 176 - v * 5.6, 14, v * 5.6, 'b', 2, 'opacity=".85"'); });
    return o + line(258, 87, 742, 87, 'smu w1') + line(258, 177, 742, 177, 'smu w1') + path('M343 92C343 102 398 96 398 106', 'sink w2 draw') + text(410, 104, 'the shape survives', 'tx');
  };

  SC['crypto-hashing'] = function () {
    var X = bits('0'), a = bits(SHA[0]), b = bits(SHA[1]), o = '', G = function (v, x, cls) { return v.map(function (q, i) { return box(x + (i % 16) * 9.6, 18 + Math.floor(i / 16) * 9.6, 8.4, 8.4, q ? cls : 'mu', 1.5); }).join(''); };
    o += text(20, 70, 'pay bob 100', 'tb') + text(20, 132, 'pay bob 900', 'tb') + path('M' + (20 + 8 * 7.85) + ' 77h7', 'sa w3') + path('M' + (20 + 8 * 7.85) + ' 139h7', 'sb w3');
    o += path('M116 66C140 66 150 60 176 60', 'sa w2 flow') + path('M116 130C150 196 330 200 376 150', 'sb w2 flow') + G(a, 186, 'a') + G(b, 382, 'b');
    o += G(a.map(function (q, i) { return q !== b[i] ? 1 : 0; }), 578, 'ink');
    return X && o + text(363, 98, '≠', 'tb mid', 'style="font-size:20px"') + text(559, 98, '=', 'tb mid', 'style="font-size:20px"') + text(655, 186, 'half of all bits', 'tx mid');
  };
  var SHA = ['aa843d8373c66e261809019ea8bc71ba2e951e1c378b4bf570e34679efac5f16', '70ef8a2487a6d4838ab93b2842806ccf0b89cf56b209312e0761632e4899ea20'];

  SC['crypto-collisions'] = function () {
    var o = '', up = 58, dn = 132, mid = 95, x = [190, 268, 346, 424, 502], top = [mid, mid, up, mid, mid], bot = [mid, mid, dn, mid, mid];
    // two pictures that have nothing in common
    o += box(24, 14, 108, 74, 'mu', 6) + dot(98, 38, 11, 'c') + path('M28 82l30 -34l22 22l14 -12l34 26z', 'a') + box(24, 102, 108, 74, 'ink', 6, 'opacity=".8"') + path('M98 122a16 16 0 1 0 12 27a19 19 0 0 1 -12 -27z', 'b') + dot(46, 122, 1.8, 'panel') + dot(66, 142, 1.8, 'panel') + dot(40, 158, 1.8, 'panel') + dot(118, 164, 1.8, 'panel');
    o += path('M134 50C156 50 160 90 184 92', 'sa w2') + path('M134 140C156 140 160 100 184 98', 'sb w2');
    range(4).forEach(function (i) { o += path('M' + x[i] + ' ' + top[i] + 'C' + (x[i] + 40) + ' ' + top[i] + ' ' + (x[i + 1] - 40) + ' ' + top[i + 1] + ' ' + x[i + 1] + ' ' + top[i + 1], 'sa w3 draw', delay(i * 0.2)) + (top[i + 1] !== bot[i + 1] || top[i] !== bot[i] ? path('M' + x[i] + ' ' + bot[i] + 'C' + (x[i] + 40) + ' ' + bot[i] + ' ' + (x[i + 1] - 40) + ' ' + bot[i + 1] + ' ' + x[i + 1] + ' ' + bot[i + 1], 'sb w3 draw', delay(i * 0.2)) : ''); });
    x.forEach(function (q, i) { o += dot(q, top[i], 8, 'panel') + dot(q, top[i], 6, top[i] === mid ? 'ink' : 'a') + (bot[i] !== top[i] ? dot(q, bot[i], 8, 'panel') + dot(q, bot[i], 6, 'b') : ''); });
    // the MD5 value shared by the first published pair (Wang and others, 2004)
    bits('79054025255fb1a26e4bc422aef54eb4').forEach(function (q, i) { o += box(566 + (i % 16) * 10.6, 53 + Math.floor(i / 16) * 10.6, 9.2, 9.2, q ? 'ink' : 'mu', 1.5); });
    return o + arrow(514, 95, 556, 95, 'sink w2 flow') + text(650, 160, 'one fingerprint', 'tx mid');
  };

  SC['crypto-symmetric'] = function () {
    var w = 30, h = 20, s = 7.4, R = rnd(5), seen = { '0,0,0': 0.1, '0,0,1': 0.26, '2,2,0': 1, '2,2,1': 0.72, '1,1,0': 0.5, '1,1,1': 0.66 }, o = '';
    var pic = function (x, y) { var body = x > 7 && x < 22 && y > 7 && y < 18, d = Math.hypot((x - 14.5) / 1.05, y - 7.4), bow = y < 8 && d > 3.6 && d < 6, hole = Math.hypot(x - 14.5, y - 11.5) < 1.7 || (Math.abs(x - 14.5) < 0.9 && y > 11 && y < 15.5); return hole ? 0 : body ? 2 : bow ? 1 : 0; };
    range(h).forEach(function (y) { range(w).forEach(function (x) {
      var v = pic(x, y), pair = Math.floor(x / 2) * 2, k = pic(pair, y) + ',' + pic(pair + 1, y) + ',' + x % 2; if (!(k in seen)) seen[k] = R();
      o += box(18 + x * s, 13 + y * s, s - 0.9, s - 0.9, v ? 'a' : 'mu', 1, 'opacity="' + [0.55, 0.6, 1][v] + '"');
      o += box(270 + x * s, 13 + y * s, s - 0.9, s - 0.9, 'a', 1, 'opacity="' + n(0.12 + seen[k] * 0.88) + '"');
      o += box(522 + x * s, 13 + y * s, s - 0.9, s - 0.9, 'a', 1, 'opacity="' + n(0.12 + R() * 0.88) + '"');
    }); });
    return o + arrow(243, 60, 263, 60, 'smu w2') + text(129, 180, 'the picture', 'tx mid') + text(381, 180, 'ECB: it shines through', 'tx mid') + text(633, 180, 'with a nonce: noise', 'tx mid');
  };

  SC['crypto-asymmetric'] = function () {
    // powers of 5 modulo 97, joined in the order in which they appear
    var p = 97, o = '', cx = 118, cy = 95, r = 84, P = function (v) { var a = v / p * 2 * Math.PI - Math.PI / 2; return [cx + r * Math.cos(a), cy + r * Math.sin(a)]; }, v = 1, seq = [];
    range(96).forEach(function () { seq.push(v); v = v * 5 % p; });
    seq.forEach(function (q, i) { var a = P(q), b = P(seq[(i + 1) % 96]); o += line(a[0], a[1], b[0], b[1], (i % 3 ? 'sa' : 'sb') + ' w1', 'opacity=".5"'); });
    range(97).forEach(function (q) { var a = P(q); o += dot(a[0], a[1], 1.6, 'ink'); });
    // the way there is a staircase, the way back a search
    o += text(262, 36, '5 × 5 × 5 × … mod 97', 'tb');
    seq.slice(0, 48).forEach(function (q, i) { o += dot(268 + i * 9.6, 170 - q * 1.15, 3.2, i === 34 ? 'bad' : 'a', i === 34 ? '' : 'opacity="' + n(0.35 + i / 90) + '"'); });
    var hot = [268 + 34 * 9.6, 170 - seq[34] * 1.15];
    return o + line(262, 176, 730, 176, 'smu w1') + dot(hot[0], hot[1], 9, 'sbad w2') + path('M' + n(hot[0]) + ' ' + n(hot[1] - 10) + 'V44', 'sbad w1 dash') + text(hot[0] + 8, 36, 'after how many steps?', 'tbad mid');
  };

  SC['crypto-signatures'] = function () {
    // the curve y² = x³ − 3x + 4, two points, the line through them, and their sum
    var f = function (x) { return x * x * x - 3 * x + 4; }, X = function (x) { return 262 + x * 52; }, Y = function (y) { return 95 - y * 17.5; }, up = [], x, o = '', lo = -2.1958;
    for (x = lo; x <= 2.95; x += 0.05) up.push([x, Math.sqrt(Math.max(0, f(x)))]);
    var U = up.map(function (p) { return [X(p[0]), Y(p[1])]; }), D = up.slice().reverse().map(function (p) { return [X(p[0]), Y(-p[1])]; });
    o += path(curve(D.concat(U)), 'sa w3 draw') + line(X(-2.7), 95, X(3.2), 95, 'smu w1') + line(X(0), 8, X(0), 182, 'smu w1');
    var a = [-1.75, Math.sqrt(f(-1.75))], b = [0.35, Math.sqrt(f(0.35))], m = (b[1] - a[1]) / (b[0] - a[0]), cx = m * m - a[0] - b[0], cy = a[1] + m * (cx - a[0]);
    o += line(X(-2.5), Y(a[1] + m * (-2.5 - a[0])), X(cx + 0.5), Y(cy + m * 0.5), 'sb w2 draw') + line(X(cx), Y(cy), X(cx), Y(-cy), 'sb w2 dash');
    [[a, 'P'], [b, 'Q'], [[cx, cy], ''], [[cx, -cy], 'P + Q']].forEach(function (q, i) { o += dot(X(q[0][0]), Y(q[0][1]), i === 3 ? 6 : 5, i === 3 ? 'ink' : 'b') + text(X(q[0][0]) + (i === 3 ? 12 : -4), Y(q[0][1]) + (i === 3 ? 18 : -12), q[1], 'tb'); });
    o += doc(520, 24, 108, 142, 11) + dot(628, 140, 24, 'panel') + dot(628, 140, 21, 'a') + path('M618 140l7 8l13 -15', 'spanel w3');
    return o + text(664, 134, 'anyone', 'tx') + text(664, 150, 'can check', 'tx');
  };

  SC['crypto-pki'] = function () {
    var o = '', ints = [190, 380, 570], leaf = range(12).map(function (i) { return 52 + i * 59.6; }), hot = 6, bad = 9, card = function (x, y, w, h, cls, op) { return box(x - w / 2, y, w, h, 'panel', 5) + box(x - w / 2, y, w, h, cls, 5, 'opacity="' + op + '"') + box(x - w / 2 + 7, y + 7, w * 0.42, 4, cls === 'mu' ? 'mu3' : 'panel', 2) + dot(x + w / 2 - 10, y + h - 10, 4.5, cls === 'mu' ? 'mu3' : 'panel'); };
    ints.forEach(function (q, i) { o += path('M380 48C380 66 ' + q + ' 58 ' + q + ' 78', i === 1 ? 'sa w3 draw' : 'smu w1'); });
    leaf.forEach(function (q, i) { var m = ints[Math.floor(i / 4)]; o += path('M' + m + ' 108C' + m + ' 126 ' + n(q) + ' 122 ' + n(q) + ' 140', i === hot ? 'sa w3 draw' : i === bad ? 'sbad w1 dash' : 'smu w1', i === hot ? delay(0.5) : ''); });
    o += card(380, 14, 92, 34, 'a', 1); ints.forEach(function (q, i) { o += card(q, 78, 74, 30, i === 1 ? 'a' : 'mu', i === 1 ? 0.8 : 1); }); leaf.forEach(function (q, i) { o += card(q, 140, 46, 28, i === hot ? 'a' : i === bad ? 'bad' : 'mu', i === bad ? 0.45 : i === hot ? 0.8 : 1); });
    return o + cross(leaf[bad], 154, 6) + text(438, 36, 'the root, already on your Mac', 'tx') + text(leaf[hot], 185, 'the site you visit', 'tx mid') + text(leaf[bad], 185, 'revoked', 'tbad mid');
  };

  SC['crypto-modern'] = function () {
    var u = [38, 9], v = [-12, 33], o = '', c = [330, 95], t, best = null, P = [];
    range(41).forEach(function (i) { range(21).forEach(function (j) { var a = i - 20, b = j - 10, x = c[0] + a * u[0] + b * v[0], y = c[1] + a * u[1] + b * v[1]; if (x > 14 && x < 746 && y > 10 && y < 182) P.push([x, y]); }); });
    t = [c[0] + 6 * u[0] - 1 * v[0] + 9, c[1] + 6 * u[1] - 1 * v[1] - 8];
    P.forEach(function (p) { var d = Math.hypot(p[0] - t[0], p[1] - t[1]); if (!best || d < best[2]) best = [p[0], p[1], d]; });
    P.forEach(function (p) { var d = Math.hypot(p[0] - c[0], (p[1] - c[1]) * 1.6); o += dot(p[0], p[1], 2.6, 'ink', 'opacity="' + n(0.65 - Math.min(0.4, d / 900)) + '"'); });
    // a short basis walks straight there; a long one describes the same grid and helps nobody
    o += arrow(c[0], c[1], c[0] + u[0], c[1] + u[1], 'sa w3') + arrow(c[0], c[1], c[0] + v[0], c[1] + v[1], 'sa w3');
    var B = [[-7 * u[0] + 1 * v[0], -7 * u[1] + 1 * v[1]], [-6 * u[0] + 1 * v[0], -6 * u[1] + 1 * v[1]]];
    B.forEach(function (q) { o += arrow(c[0], c[1], c[0] + q[0], c[1] + q[1], 'sb w2'); });
    o += dot(c[0], c[1], 4.5, 'ink') + dot(best[0], best[1], 17, 'sbad w2 dash') + dot(best[0], best[1], 4.5, 'ink') + dot(t[0], t[1], 5, 'bad');
    return o + box(t[0] - 96, t[1] - 50, 192, 24, 'panel', 5, 'opacity=".92"') + text(t[0], t[1] - 33, 'which point is nearest?', 'tbad mid') + box(c[0] + 44, c[1] + 1, 104, 20, 'panel', 5, 'opacity=".9"') + text(c[0] + 48, c[1] + 15, 'a good basis', 'ta') + box(c[0] - 236, c[1] - 58, 92, 20, 'panel', 5, 'opacity=".9"') + text(c[0] - 230, c[1] - 43, 'a bad one', 'tb', 'style="fill:var(--b)"');
  };

  SC.blockchain = function () {
    var o = '', h = function (s) { var x = 2166136261; for (var i = 0; i < s.length; i++) { x ^= s.charCodeAt(i); x = Math.imul(x, 16777619); x ^= x >>> 13; } return x >>> 0; }, prev = 'start';
    range(5).forEach(function (i) {
      var x = 26 + i * 146, broke = i >= 2, cls = i === 2 ? 'bad' : broke ? 'mu' : 'a', v = h(prev + '|block ' + i + (i === 2 ? ' changed' : '')); prev = String(v);
      if (i < 4) o += path('M' + (x + 118) + ' 95h28', (i >= 2 ? 'sbad w3 dash' : 'sa w3'));
      o += box(x, 36, 118, 118, 'panel', 9) + box(x, 36, 118, 118, cls, 9, 'opacity="' + (cls === 'mu' ? 0.7 : 0.16) + '"') + box(x, 36, 118, 118, broke ? 'sbad w2' + (i > 2 ? ' dash' : '') : 'sa w2', 9);
      o += map(3, function (k) { return box(x + 12, 50 + k * 13, [84, 62, 74][(k + i) % 3], 6, i === 2 && k === 1 ? 'bad' : 'mu3', 3); });
      range(32).forEach(function (k) { o += box(x + 12 + (k % 8) * 12, 98 + Math.floor(k / 8) * 11.5, 10, 9.5, (v >>> k) & 1 ? (broke ? 'bad' : 'a') : 'mu', 1.5, (v >>> k) & 1 && broke ? 'opacity=".75"' : ''); });
    });
    return o + text(377, 24, 'one word changed', 'tbad mid') + text(596, 176, 'every later fingerprint is wrong', 'tx mid');
  };

  SC.netsec = function () {
    var R = rnd(41), o = '', W = [[150, 'smu'], [106, 'sb'], [62, 'sa']], cx = 640, cy = 95;
    W.forEach(function (w, i) { o += tag('circle', cx, cy, w[0], ['mu', 'b', 'a'][i], 0.12 + i * 0.05) + path(ringPath(cx, cy, w[0]), w[1] + ' w3'); });
    // every packet flies straight on until a wall that has a rule against it
    range(44).forEach(function (i) {
      var ok = i % 22 === 9, y = ok ? cy + (i > 22 ? 9 : -9) : 10 + (i * 3.95) + (R() - 0.5) * 3, dy = y - cy, r = R() < 0.55 ? 150 : R() < 0.62 || Math.abs(dy) > 56 ? 106 : 62, x1 = ok ? cx - 18 : cx - Math.sqrt(r * r - dy * dy) - 5;
      o += path('M' + n(18 + R() * 110) + ' ' + n(y) + 'H' + n(x1), ok ? 'sok w3 flow' : 'smu w1', ok ? '' : 'opacity=".9"') + (ok ? '' : dot(x1, y, 3, 'bad'));
    });
    function tag(name, x, y, r, cls, op) { return dot(x, y, r, cls, 'opacity="' + op + '"'); }
    function ringPath(x, y, r) { return 'M' + n(x - Math.sqrt(Math.max(0, r * r - 90 * 90)) * (r > 90 ? 1 : 0) - (r > 90 ? 0 : r)) + ' ' + (r > 90 ? y - 90 : y) + (r > 90 ? 'A' + r + ' ' + r + ' 0 0 0 ' + n(x - Math.sqrt(r * r - 8100)) + ' ' + (y + 90) : 'a' + r + ' ' + r + ' 0 1 0 ' + 2 * r + ' 0a' + r + ' ' + r + ' 0 1 0 ' + -2 * r + ' 0'); }
    return o + box(cx - 14, cy - 18, 28, 36, 'ink', 4) + map(3, function (k) { return line(cx - 8, cy - 9 + k * 9, cx + 8, cy - 9 + k * 9, 'spanel w2'); });
  };

  SC.tls = function () {
    var o = '', x1 = 130, x2 = 630, S = [[1, 30, 'hello, my half of the key', 'smu', 'tx'], [0, 58, 'mine, and my certificate', 'smu', 'tx'], [1, 94, 'GET /account', 'spanel', 'tp'], [0, 122, '200 OK', 'spanel', 'tp'], [1, 150, 'transfer 100', 'spanel', 'tp']];
    o += box(x1 + 10, 76, x2 - x1 - 20, 96, 'a', 48) + path('M' + (x1 + 10) + ' 124a0 0 0 0 1 0 0', 'sa');
    S.forEach(function (s, i) { var y = s[1], a = s[0] ? x1 + 18 : x2 - 18, b = s[0] ? x2 - 18 : x1 + 18, cls = s[3] === 'smu' ? 'sink' : 'spanel'; o += line(a + (i > 1 ? (s[0] ? 26 : -26) : 0), y, b + (i > 1 ? (s[0] ? -26 : 26) : 0), y, cls + ' w2 flow', 'opacity=".55"') + box(380 - s[2].length * 4.3 - 6, y - 11, s[2].length * 8.6 + 12, 22, i > 1 ? 'a' : 'panel', 4) + text(380, y + 4.5, s[2], (i > 1 ? 'tp' : 'tb') + ' mid'); });
    o += box(x1 - 62, 22, 60, 146, 'mu', 8) + box(x2 + 2, 22, 60, 146, 'mu', 8) + text(x1 - 32, 99, 'you', 'tb mid') + text(x2 + 32, 99, 'site', 'tb mid') + lock(x1 - 32, 116, 'ok') + lock(x2 + 32, 116, 'ok');
    return o;
  };

  SC.ipsec = function () {
    var o = path('M150 95C250 60 510 60 610 95', 'smu w2 dash') + path('M150 95C250 130 510 130 610 95', 'smu w2 dash') + box(150, 58, 460, 74, 'a', 37, 'opacity=".14"'), lan = function (x, d) { return map(3, function (i) { return line(x, 95, x - d * 62, 42 + i * 53, 'smu w2') + box(x - d * 62 - 17, 42 + i * 53 - 12, 34, 24, 'mu', 4); }) + dot(x, 95, 24, 'panel') + dot(x, 95, 21, 'a') + lock(x, 92, 'panel'); };
    o += lan(128, 1) + lan(632, -1);
    [[250, 1], [380, 1], [510, 1]].forEach(function (p, i) { o += group(box(p[0] - 50, 72, 100, 46, 'panel', 6) + box(p[0] - 50, 72, 100, 46, 'sb w2', 6) + box(p[0] - 50, 72, 22, 46, 'b', 6) + box(p[0] - 20, 80, 62, 30, 'a', 4) + box(p[0] - 14, 87, 14, 16, 'panel', 2, 'opacity=".55"') + map(2, function (k) { return line(p[0] + 8, 91 + k * 8, p[0] + 34, 91 + k * 8, 'spanel w2', 'opacity=".55"'); }), 'pulse', delay(i * 0.7)); });
    return o + text(380, 40, 'your packet, inside another packet', 'tx mid') + text(380, 160, 'the internet sees only the outside', 'tx mid');
  };

  SC['sec-threat'] = function () {
    var o = '', N = [[90, 95, 'person', 'mu'], [290, 58, 'web', 'a'], [290, 140, 'app', 'a'], [530, 58, 'orders', 'mu3'], [530, 140, 'log', 'mu3']], E = [[0, 1], [1, 2], [2, 3], [2, 4], [1, 3]];
    o += path('M186 14V176', 'sbad w2 dash') + path('M416 14V176', 'swarn w2 dash') + text(180, 186, 'outside', 'tx end') + text(192, 186, 'inside', 'tx');
    E.forEach(function (e) { var a = N[e[0]], b = N[e[1]]; o += path('M' + a[0] + ' ' + a[1] + 'C' + (a[0] + b[0]) / 2 + ' ' + a[1] + ' ' + (a[0] + b[0]) / 2 + ' ' + b[1] + ' ' + b[0] + ' ' + b[1], 'sink w2', 'opacity=".45"'); });
    N.forEach(function (q) { o += box(q[0] - 46, q[1] - 21, 92, 42, 'panel', 8) + box(q[0] - 46, q[1] - 21, 92, 42, q[3], 8) + text(q[0], q[1] + 5, q[2], (q[3] === 'a' ? 'tp' : 'tb') + ' mid'); });
    [[186, 76, 'S'], [336, 38, 'T'], [336, 160, 'E'], [416, 99, 'I'], [576, 160, 'R'], [244, 38, 'D']].forEach(function (m, i) { o += dot(m[0], m[1], 11, 'panel') + dot(m[0], m[1], 11, 'sbad w2 pulse', delay(i * 0.4)) + text(m[0], m[1] + 4.5, m[2], 'tbad mid'); });
    return o + map(6, function (i) { return box(640, 24 + i * 25, 92 - (i * 29) % 40, 12, i < 2 ? 'bad' : i < 4 ? 'warn' : 'ok', 4, 'opacity="' + n(0.9 - i * 0.08) + '"'); });
  };

  SC['sec-identity'] = function () {
    var o = '', cx = 104, cy = 96;
    range(7).forEach(function (i) { var r = 8 + i * 8.5, g = [0.35, 0.2, 0.5, 0.28, 0.42, 0.18, 0.3][i]; o += path('M' + n(cx - r) + ' ' + n(cy + r * g) + 'A' + n(r) + ' ' + n(r * 1.18) + ' 0 1 1 ' + n(cx + r) + ' ' + n(cy + r * (0.6 - g)), 'sa w3 draw', delay(i * 0.12)); });
    o += arrow(188, 95, 250, 95, 'sa w2 flow') + key(272, 95, 'sa');
    [['bank.example', 50, 'ok'], ['bank-example.test', 140, 'bad']].forEach(function (s, i) {
      o += path('M312 95C360 95 360 ' + s[1] + ' 416 ' + s[1], i ? 'sbad w2 dash' : 'sok w3 draw') + box(420, s[1] - 30, 250, 60, 'panel', 8) + box(420, s[1] - 30, 250, 60, 's' + s[2] + ' w2', 8) + box(434, s[1] - 18, 176, 18, 'mu', 9) + text(446, s[1] - 4.5, s[0], 'tb', 'style="font-size:12px"') + box(434, s[1] + 8, 120, 7, 'mu', 3) + box(434, s[1] + 8, 60, 7, 'mu3', 3);
    });
    return o + path('M632 52l8 9l15 -19', 'sok w3') + cross(643, 140, 8) + dot(372, 118, 10, 'panel') + cross(372, 118, 6) + text(692, 54, 'signs', 'tok') + text(692, 144, 'silent', 'tbad');
  };

  SC['sec-access'] = function () {
    // the login is genuine; every record still has to be asked for by itself
    var o = dot(92, 86, 50, 'a', 'opacity=".14"') + person(92, 92, 'a') + dot(134, 50, 12, 'panel') + path('M127 50l5 6l10 -13', 'sok w3') + text(92, 162, 'really Dana', 'tb mid');
    o += arrow(152, 95, 282, 95, 'sa w2 flow') + box(290, 64, 150, 62, 'panel', 10) + box(290, 64, 150, 62, 'sa w2', 10) + text(365, 100, 'is it hers?', 'tb mid');
    [['invoice 1042', 50, 'ok', 'hers'], ['invoice 1043', 140, 'bad', 'not hers']].forEach(function (d, i) {
      o += path('M444 95C490 95 486 ' + d[1] + ' 536 ' + d[1], i ? 'sbad w2 dash' : 'sok w3 draw') + box(540, d[1] - 30, 130, 60, 'panel', 6) + box(540, d[1] - 30, 130, 60, 's' + d[2] + ' w2', 6) + text(554, d[1] - 8, d[0], 'tb', 'style="font-size:12px"') + map(2, function (k) { return box(554, d[1] + 4 + k * 11, 92 - k * 34, 6, 'mu', 3); }) + text(682, d[1] + 5, d[3], 't' + d[2]);
    });
    return o + dot(490, 118, 10, 'panel') + cross(490, 118, 6);
  };

  SC['sec-web'] = function () {
    var o = box(40, 14, 680, 164, 'panel', 12) + box(40, 14, 680, 164, 'smu w2', 12) + line(40, 42, 720, 42, 'smu w2') + map(3, function (i) { return dot(58 + i * 16, 28, 5, ['bad', 'warn', 'ok'][i], 'opacity=".7"'); }), T = [['mail', 'a'], ['bank', 'b'], ['a stranger', 'mu3']];
    T.forEach(function (t, i) { var x = 54 + i * 224; o += box(x, 52, 204, 116, t[1], 8, 'opacity="' + (i === 2 ? 0.22 : 0.18) + '"') + box(x, 52, 204, 116, i === 2 ? 'smu w2' : 's' + t[1] + ' w2', 8) + text(x + 14, 73, t[0], 'tb') + map(3, function (k) { return box(x + 14, 88 + k * 12, 130 - (k * 41 + i * 17) % 60, 6, 'mu', 3); }) + dot(x + 176, 142, 13, i === 2 ? 'mu' : t[1]) + (i === 2 ? '' : map(4, function (k) { return dot(x + 171 + (k % 2) * 9, 138 + Math.floor(k / 2) * 8 + (k % 2) * 2, 1.7, 'panel'); })); });
    return o + path('M596 118H506', 'sbad w3 flow') + dot(492, 118, 13, 'panel') + cross(492, 118, 7);
  };

  SC['sec-memory'] = function () {
    var o = '', cw = 27, word = 'AAAAAAAAAAAAAAAAAAAAAAAA', x0 = 32;
    range(26).forEach(function (i) { var zone = i < 12 ? 0 : i < 16 ? 1 : i < 20 ? 2 : 3, full = i < 20; o += box(x0 + i * cw, 74, cw - 3, 40, zone === 2 ? 'bad' : full ? 'a' : 'mu', 4, full ? 'opacity="' + (zone === 1 ? 0.4 : 1) + '"' : '') + (full ? text(x0 + i * cw + 12, 99, zone === 2 ? ['ef', 'be', 'ad', 'de'][i - 16] : word[i], (zone === 1 ? 'tb' : 'tp') + ' mid pop', delay(i * 0.09)) : ''); });
    var br = function (a, b, s, cls, t) { var x = x0 + a * cw, y = x0 + b * cw - 3; return path('M' + x + ' 124v6h' + (y - x) + 'v-6', 'smu w2') + text((x + y) / 2, 148, s, cls + ' mid'); };
    o += br(0, 12, 'room for a name: 12 bytes', 'tx') + br(12, 16, 'saved', 'tx') + br(16, 20, 'where to return', 'tbad');
    o += path('M' + (x0 + 18 * cw) + ' 70C' + (x0 + 18 * cw) + ' 26 640 20 690 42', 'sbad w3 draw') + path('M680 34l11 8l-13 4', 'sbad w3');
    return o + arrow(34, 56, 480, 56, 'sa w2 flow') + text(256, 44, 'a name of 20 bytes', 'tb mid');
  };

  SC['sec-sandbox'] = function () {
    var o = box(24, 12, 712, 166, 'mu', 14, 'opacity=".5"') + text(44, 36, 'your Mac', 'tx') + box(250, 26, 300, 138, 'panel', 12) + box(250, 26, 300, 138, 'sa w3', 12) + box(290, 46, 220, 98, 'a', 10, 'opacity=".12"') + box(290, 46, 220, 98, 'sa w2 dash', 10), cx = 400, cy = 95;
    range(18).forEach(function (i) { var a = i / 18 * 2 * Math.PI, r = i % 2 ? 40 : 24; o += line(cx + 13 * Math.cos(a), cy + 13 * Math.sin(a), cx + r * Math.cos(a), cy + r * Math.sin(a), 'sbad w3 pulse', delay((i % 6) * 0.2)); });
    o += dot(cx, cy, 10, 'bad') + box(540, 84, 20, 22, 'panel', 0) + path('M540 84h20M540 106h20', 'sok w3') + arrow(516, 95, 610, 95, 'sok w2 flow') + text(620, 91, 'one folder,', 'tb') + text(620, 107, 'read only', 'tb');
    [[96, 74, 'photos'], [176, 74, 'mail'], [96, 134, 'keys'], [176, 134, 'notes']].forEach(function (f) { o += path('M' + (f[0] - 26) + ' ' + (f[1] - 18) + 'h18l6 6h28v30h-52z', 'mu3', 'opacity=".7"') + text(f[0], f[1] + 7, f[2], 'tb mid', 'style="font-size:11px"'); });
    return o;
  };

  SC['sec-supply'] = function () {
    var R = rnd(52), o = '', nodes = [], hot = null, lines = '', dots = '';
    // a fan of dependencies, each with its own
    (function grow(x, y, a0, a1, depth, trail) {
      var k = depth === 0 ? 9 : depth === 1 ? 3 + Math.floor(R() * 3) : depth === 2 ? 1 + Math.floor(R() * 4) : depth === 3 ? Math.floor(R() * 3) : 0;
      range(k).forEach(function (i) { var a = a0 + (a1 - a0) * (i + 0.5) / k, r = 118 * (depth + 1) + R() * 18, X = 70 + r * Math.cos(a) * 1.32, Y = 95 + r * Math.sin(a) * 0.62, t = trail.concat([[X, Y]]); if (X > 735 || Y < 8 || Y > 182) return; lines += line(x, y, X, Y, 'sa w1', 'opacity="' + n(0.5 - depth * 0.1) + '"'); dots += dot(X, Y, 5.4 - depth, 'a', 'opacity="' + n(1 - depth * 0.16) + '"'); nodes.push(t); if (depth === 3 && !hot && R() < 0.12) hot = t; grow(X, Y, a0 + (a1 - a0) * i / k, a0 + (a1 - a0) * (i + 1) / k, depth + 1, t); });
    })(70, 95, -0.86, 0.86, 0, []);
    if (!hot) hot = nodes.filter(function (t) { return t.length === 4; })[5] || nodes[nodes.length - 1];
    o += lines + dots + path(poly([[70, 95]].concat(hot)), 'sbad w3 draw') + hot.map(function (p, i) { return dot(p[0], p[1], i === hot.length - 1 ? 8 : 4.5, 'bad'); }).join('');
    return o + dot(70, 95, 25, 'panel') + dot(70, 95, 22, 'ink') + text(70, 99.5, 'you', 'tp mid', 'style="fill:var(--panel)"');
  };

  SC['sec-files'] = function () {
    var R = rnd(61), o = '', k = 44, w = 15.6, x0 = 37;
    range(k).forEach(function (i) { var pic = i < 24, zip = i >= 26; o += box(x0 + i * w, 74, w - 2.4, 42, pic ? 'a' : zip ? 'b' : 'mu', 3, 'opacity="' + n(pic || zip ? 0.45 + R() * 0.55 : 1) + '"'); });
    var br = function (a, b, y, d, cls) { return path('M' + n(x0 + a * w) + ' ' + y + 'v' + 8 * d + 'H' + n(x0 + b * w - 2.4) + 'v' + -8 * d, cls + ' w2'); };
    o += br(0, 24, 66, -1, 'sa') + br(26, 44, 124, 1, 'sb');
    o += text(x0 + 12 * w, 48, 'read from the front: a picture', 'ta mid') + text(x0 + 35 * w, 152, 'read from the back: an archive', 'tb mid', 'style="fill:var(--b)"');
    o += arrow(x0, 26, x0 + 150, 26, 'sa w3 flow') + arrow(x0 + 44 * w, 172, x0 + 44 * w - 150, 172, 'sb w3 flow');
    return o + group(box(356, 8, 60, 44, 'mu', 4) + dot(400, 21, 5, 'c') + path('M359 49l16 -19l12 12l8 -7l18 14z', 'a'), '') + group(path('M376 134h22l6 7h38v34h-66z', 'b') + path('M404 148v6m0 4v6m0 4v5', 'spanel w3'), '');
  };

  SC['sec-privacy'] = function () {
    var R = rnd(71), o = '', H = [[60, 120], [230, 48], [400, 136], [560, 60], [706, 104]];
    range(150).forEach(function () { var x = 14 + R() * 732, y = 8 + R() * 174, r = 1.3 + R() * 1.4, f = 0.12 + R() * 0.2; if ([[230, 26, 44], [560, 38, 64], [60, 150, 24], [706, 134, 42]].some(function (t) { return Math.abs(x - t[0]) < t[2] && Math.abs(y - t[1] + 4) < 11; })) return; o += dot(x, y, r, 'ink', 'opacity="' + n(f) + '"'); });
    range(4).forEach(function (i) { o += line(H[i][0], H[i][1], H[i + 1][0], H[i + 1][1], 'smu w2 flow'); });
    H.forEach(function (h, i) { o += dot(h[0], h[1], i % 4 ? 13 : 16, 'panel') + dot(h[0], h[1], i % 4 ? 10 : 13, i % 4 ? 'mu3' : 'ink'); });
    // the message loses one layer at every relay
    range(4).forEach(function (i) { var x = (H[i][0] + H[i + 1][0]) / 2, y = (H[i][1] + H[i + 1][1]) / 2, k = 3 - i; o += dot(x, y, 12 + k * 6, 'panel'); range(k).forEach(function (q) { var r = 12 + (k - q) * 6; o += dot(x, y, r, ['a', 'b', 'c'][q + i], 'opacity=".9"') + dot(x, y, r - 4, 'panel'); }); o += path('M' + (x - 8) + ' ' + (y - 5.5) + 'h16v11h-16zl8 6l8 -6', i === 3 ? 'sok w2' : 'sink w2'); });
    return o + text(60, 154, 'you', 'tb mid') + text(706, 138, 'the site', 'tb mid') + text(230, 26, 'knows you', 'tx mid') + text(560, 38, 'knows the site', 'tx mid');
  };

  SC['sec-detect'] = function () {
    var R = rnd(83), o = '', w = 13.6, h = 19, hx = 7, hy = 4;
    range(7).forEach(function (d) { range(48).forEach(function (t) { var hour = t / 2, work = d < 5 ? Math.exp(-Math.pow((hour - 11) / 2.6, 2)) + 0.8 * Math.exp(-Math.pow((hour - 15.5) / 2.2, 2)) : 0.16 * Math.exp(-Math.pow((hour - 14) / 5, 2)), v = Math.min(1, 0.06 + work * 0.75 + R() * 0.12), odd = d === hy && t >= hx - 1 && t <= hx + 1; o += box(52 + t * w, 12 + d * h, w - 2, h - 2.4, odd ? 'bad' : 'a', 2, 'opacity="' + (odd ? (t === hx ? 1 : 0.7) : v).toFixed(2) + '"'); }); });
    ['M', 'T', 'W', 'T', 'F', 'S', 'S'].forEach(function (d, i) { o += text(36, 25 + i * h, d, 'tx mid', 'style="font-size:12px"'); });
    var X = 52 + hx * w + 6, Y = 12 + hy * h + 8;
    return o + dot(X, Y, 29, 'sink w3 pulse') + path('M' + n(X + 21) + ' ' + n(Y + 21) + 'l24 24', 'sink w3') + [0, 6, 12, 18].map(function (q) { return text(52 + q * 2 * w, 160, ('0' + q).slice(-2) + ':00', 'tx', 'style="font-size:12px"'); }).join('') + text(X + 56, 181, 'Friday, 03:30. Nobody works at that hour.', 'tbad');
  };

  SC.defend = function () {
    var o = '', x = [150, 270, 390, 510, 630], holes = [[[0, -30, 13], [-6, 30, 16], [8, 2, 9]], [[2, 2, 11], [-4, -40, 12], [6, 40, 14]], [[0, -32, 14], [4, 36, 12]], [[-4, 8, 13], [4, -44, 10]], []], names = ['updates', 'login', 'firewall', 'alarms', 'backup'], ay = 97;
    var slab = function (i) { var X = x[i], s = 20; return path(poly([[X - s, 34], [X + s, 14], [X + s, 152], [X - s, 172]], true), 'panel') + path(poly([[X - s, 34], [X + s, 14], [X + s, 152], [X - s, 172]], true), i === 4 ? 'ok' : 'a', 'opacity="' + (i === 4 ? 0.45 : 0.32) + '"') + path(poly([[X - s, 34], [X + s, 14], [X + s, 152], [X - s, 172]], true), (i === 4 ? 'sok' : 'sa') + ' w2') + holes[i].map(function (h) { return '<ellipse cx="' + (X + h[0]) + '" cy="' + (93 + h[1]) + '" rx="' + n(h[2] * 0.62) + '" ry="' + h[2] + '" class="panel"/><ellipse cx="' + (X + h[0]) + '" cy="' + (93 + h[1]) + '" rx="' + n(h[2] * 0.62) + '" ry="' + h[2] + '" class="sa w1"/>'; }).join(''); };
    o += slab(4) + slab(3) + slab(2) + path('M' + (x[1] + 4) + ' ' + ay + 'H' + (x[2] - 6), 'sbad w3 draw') + slab(1) + path('M' + (x[0] + 10) + ' ' + ay + 'H' + x[1], 'sbad w3 draw') + slab(0) + path('M24 ' + ay + 'H' + (x[0] + 8), 'sbad w3 draw') + path('M24 60H' + (x[0] - 6), 'sbad w2 dash') + path('M24 146H' + (x[0] - 14), 'sbad w2 dash', 'opacity=".7"');
    o += cross(x[2] - 8, ay, 7);
    return o + names.map(function (s, i) { return text(x[i], 187, s, 'tx mid'); }).join('');
  };
})();
