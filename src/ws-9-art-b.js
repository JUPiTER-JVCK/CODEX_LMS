/* Opening pictures, part 2: the AI chapters. The kit is in ws-9-art-a.js. */
(function () {
  'use strict';
  var A = window.__art; if (!A) return;
  var SC = A.SC, n = A.n, rnd = A.rnd, gauss = A.gauss, range = A.range, map = A.map, dot = A.dot, box = A.box, line = A.line, path = A.path, text = A.text, group = A.group, poly = A.poly, curve = A.curve, arc = A.arc, arrow = A.arrow, delay = A.delay;

  // a row of tokens as rounded boxes; returns [svg, centres]
  function tokens(words, x, y, cls, more) { var o = '', c = []; words.forEach(function (w, i) { var wd = w.length * 7.9 + 16; o += box(x, y, wd, 26, typeof cls === 'function' ? cls(i) : cls, 6, more ? more(i) : '') + text(x + wd / 2, y + 17.5, w, (typeof cls === 'function' ? cls(i) : cls) === 'mu' ? 'tb mid' : 'tp mid'); c.push(x + wd / 2); x += wd + 6; }); return [o, c, x]; }

  SC['ai-foundations'] = function () {
    var T = tokens(['The', 'cat', 'sat', 'on', 'the'], 26, 82, 'mu'), o = T[0], next = [['mat', 0.42], ['floor', 0.21], ['chair', 0.14], ['roof', 0.09], ['moon', 0.02]];
    o += box(T[2], 82, 44, 26, 'sa w2 dash', 6) + text(T[2] + 22, 100, '?', 'ta mid') + arrow(T[2] + 58, 95, T[2] + 98, 95, 'sa w2 flow');
    range(5).forEach(function (i) { o += map(4, function (k) { return box(T[1][i] - 8, 124 + k * 11, 16, 8, 'a', 2, 'opacity="' + n(0.15 + ((i * 7 + k * 5 + i * k) % 9) / 11) + '"'); }); });
    next.forEach(function (w, i) { var y = 22 + i * 32, x = 470; o += text(x - 10, y + 15, w[0], (i ? 'tx' : 'tb') + ' end') + box(x, y, w[1] * 520, 21, 'a', 4, 'opacity="' + (i ? 0.45 : 1) + '"') + text(x + w[1] * 520 + 10, y + 15, Math.round(w[1] * 100) + '%'); });
    return o;
  };

  SC['ai-transformer'] = function () {
    var words = ['The', 'router', 'dropped', 'the', 'packet', 'because', 'it', 'was', 'full'], T = tokens(words, 118, 146, function (i) { return i === 6 ? 'a' : 'mu'; }), o = '', R = rnd(4);
    // every token looks back; the arcs of "it" are the strong ones
    range(words.length).forEach(function (t) { range(t).forEach(function (s) { if (t === 6) return; var w = R(); if (w < 0.45) return; var d = T[1][t] - T[1][s], h = Math.min(118, 18 + d * 0.27); o += path('M' + n(T[1][t]) + ' 144C' + n(T[1][t]) + ' ' + n(144 - h) + ' ' + n(T[1][s]) + ' ' + n(144 - h) + ' ' + n(T[1][s]) + ' 144', 'smu w1', 'opacity="' + n(w) + '"'); }); });
    [[1, 5.2, 'sa'], [4, 2.2, 'sb'], [2, 1, 'sa'], [5, 1, 'sa']].forEach(function (e) { var a = T[1][6], b = T[1][e[0]], h = 24 + (a - b) * 0.3; o += path('M' + n(a) + ' 144C' + n(a) + ' ' + n(144 - h * 1.32) + ' ' + n(b) + ' ' + n(144 - h * 1.32) + ' ' + n(b) + ' 144', e[2] + ' draw', 'stroke-width="' + e[1] + '" opacity=".9"') + dot(b, 144, 3 + e[1] * 0.5, e[2].slice(1)); });
    return o + T[0];
  };

  SC['ai-inference'] = function () {
    var o = '', R = rnd(2), cols = 34, rows = 9;
    range(rows).forEach(function (y) { range(cols).forEach(function (x) { o += box(30 + x * 11, 26 + y * 13, 9.4, 11.4, 'a', 1.5, 'opacity="' + n(0.12 + R() * 0.5) + '"'); }); });
    o += group(box(0, 18, 30, 134, 'b', 5, 'opacity=".28"') + line(30, 18, 30, 152, 'sb w3'), 'slide', 'style="--sx:22px;--ex:372px"');
    o += text(217, 172, 'every weight, for every token', 'tx mid') + arrow(420, 84, 462, 84, 'smu w2');
    var T = ['Water', 'boils', 'at', 'a', 'lower', 'temperature', 'up', 'there'], x = 480, y = 30;
    T.forEach(function (w, i) { var wd = w.length * 7.9 + 14; if (x + wd > 742) { x = 480; y += 32; } o += group(box(x, y, wd, 24, 'mu', 5) + text(x + wd / 2, y + 16.5, w, 'tb mid'), 'pop', delay(i * 0.35)); x += wd + 6; });
    return o + map(8, function (i) { return box(480 + i * 32, 164 - (i + 1) * 6, 26, (i + 1) * 6, 'b', 2, 'opacity=".6"'); }) + text(607, 182, 'its notes grow', 'tx mid');
  };

  SC['ai-apis'] = function () {
    var o = box(30, 50, 120, 90, 'mu', 10) + text(90, 100, 'your code', 'tb mid') + box(610, 50, 120, 90, 'a', 10) + text(670, 100, 'model', 'tp mid');
    o += path('M156 76H596', 'sink w2') + path('M588 70l10 6l-10 6', 'sink w2') + box(250, 62, 220, 26, 'panel', 6) + box(250, 62, 220, 26, 'sink w1', 6) + text(360, 80, 'POST, with a limit', 'tb mid');
    range(10).forEach(function (i) { var x = 584 - i * 42; o += box(x - 26, 112, 32, 18, 'a pulse', 5, 'opacity="' + n(0.95 - i * 0.06) + '" ' + delay(i * 0.2)); });
    return o + text(376, 160, 'data: {"text": "It"}   data: {"text": " de"}   data: [stop]', 'tx mid');
  };

  SC['ai-context'] = function () {
    var parts = [['rules', 60, 'a', 1], ['tools', 82, 'a', 0.72], ['documents', 210, 'b', 0.75], ['conversation', 180, 'mu3', 0.7], ['question', 84, 'a', 1]], x = 42, o = '';
    parts.forEach(function (p, i) {
      o += box(x, 58, p[1], 78, p[2] + ' pop', 5, 'opacity="' + p[3] + '" ' + delay(i * 0.18)) + text(x + p[1] / 2, 164, p[0], 'tx mid');
      if (i === 2) o += map(8, function (k) { return line(x + 14 + (k % 4) * 48, 72 + Math.floor(k / 4) * 44, x + 48 + (k % 4) * 48, 72 + Math.floor(k / 4) * 44, 'spanel w2', 'opacity=".55"'); }) + box(x + 102, 88, 60, 12, 'panel pulse', 3);
      x += p[1] + 5;
    });
    o += box(34, 48, 692, 98, 'sink w2', 9) + path('M42 36h' + 147 + 'M42 31v10M189 31v10', 'sok w2') + text(200, 40, 'stays the same, so it can be cached', 'tok');
    return o + text(704, 101, 'room', 'tx mid') + '';
  };

  SC['ai-rag'] = function () {
    var R = rnd(14), o = '', q = [250, 92], P = [];
    range(150).forEach(function () { var k = Math.floor(R() * 5), c = [[90, 60], [180, 140], [300, 60], [390, 130], [250, 110]][k]; P.push([c[0] + gauss(R) * 34, Math.max(10, Math.min(180, c[1] + gauss(R) * 24))]); });
    P = P.filter(function (p) { return Math.hypot(p[0] - q[0], p[1] - q[1]) > 19; });
    P.sort(function (a, b) { return Math.hypot(a[0] - q[0], a[1] - q[1]) - Math.hypot(b[0] - q[0], b[1] - q[1]); });
    var far = Math.hypot(P[2][0] - q[0], P[2][1] - q[1]);
    P.forEach(function (p, i) { o += dot(p[0], p[1], i < 3 ? 6 : 2.6, i < 3 ? 'b' : 'a', i < 3 ? '' : 'opacity="' + n(0.75 - Math.min(0.5, i / 220)) + '"'); });
    o += dot(q[0], q[1], far + 9, 'sb w2 dash') + path('M' + q[0] + ' ' + (q[1] - 9) + 'l2.6 6.2l6.6 .6l-5 4.4l1.5 6.5l-5.7 -3.5l-5.7 3.5l1.5 -6.5l-5 -4.4l6.6 -.6z', 'ink');
    range(3).forEach(function (i) { var y = 18 + i * 54; o += path('M' + n(P[i][0] + 6) + ' ' + n(P[i][1]) + 'C420 ' + n(P[i][1]) + ' 430 ' + (y + 22) + ' 520 ' + (y + 22), 'sb w2 draw', 'opacity=".7" ' + delay(0.3 + i * 0.2)) + box(522, y, 206, 46, 'panel', 6) + box(522, y, 206, 46, 'smu w2', 6) + map(3, function (k) { return box(534, y + 10 + k * 10, k === 1 ? 150 : 178 - k * 22, 5, k === 1 && i === 0 ? 'b' : 'mu', 2.5); }); });
    return o;
  };

  SC['ai-agents'] = function () {
    var cx = 250, cy = 95, r = 66, o = '', N = [['think', -90], ['act', 30], ['look', 150]], pt = function (d, q) { return [cx + (q || r) * 1.5 * Math.cos(d * Math.PI / 180), cy + (q || r) * Math.sin(d * Math.PI / 180)]; };
    range(3).forEach(function (i) { var a = N[i][1] + 26, b = N[i][1] + 94, pts = range(12).map(function (k) { return pt(a + (b - a) * k / 11); }); o += path(curve(pts), 'sa w3 flow'); var e = pts[11], f = pts[9]; o += arrow(f[0], f[1], e[0], e[1], 'sa w3'); });
    N.forEach(function (q, i) { var p = pt(q[1]); o += box(p[0] - 40, p[1] - 16, 80, 32, i ? 'mu' : 'a', 16) + text(p[0], p[1] + 5, q[0], (i ? 'tb' : 'tp') + ' mid'); });
    // the gate between a proposal and the world
    o += arrow(396, 128, 456, 128, 'sink w2') + path('M470 56V104M470 150V170', 'sink w3') + line(470, 104, 470, 150, 'sok w3 dash') + text(470, 42, 'your rules', 'tok mid');
    [['read a file', 'ok', 70], ['send a mail', 'warn', 114], ['delete it all', 'bad', 158]].forEach(function (t, i) { o += path('M484 128C520 128 520 ' + (t[2] - 5) + ' 560 ' + (t[2] - 5), 's' + t[1] + ' w2' + (i === 2 ? ' dash' : ' flow')) + box(562, t[2] - 20, 138, 30, i === 2 ? 'mu' : t[1], 7, i === 2 ? '' : 'opacity=".9"') + text(631, t[2], t[0], i === 2 ? 'tx mid' : 'tp mid'); });
    return o + path('M536 146l14 14M550 146l-14 14', 'sbad w3');
  };

  SC['ai-mcp'] = function () {
    var o = '', apps = [40, 95, 150], tools = [28, 72, 117, 162];
    var side = function (x, w, f) { return f(x, w); };
    apps.forEach(function (a) { tools.forEach(function (t) { o += path('M92 ' + a + 'C150 ' + a + ' 170 ' + t + ' 228 ' + t, 'smu w2'); }); });
    apps.forEach(function (a) { o += box(26, a - 15, 66, 30, 'mu3', 6); }); tools.forEach(function (t) { o += dot(240, t, 13, 'mu3'); });
    o += text(143, 186, '12 connections', 'tx mid') + arrow(292, 95, 338, 95, 'smu w2');
    apps.forEach(function (a) { o += path('M442 ' + a + 'C500 ' + a + ' 500 95 540 95', 'sa w3 draw'); }); tools.forEach(function (t, i) { o += path('M584 95C630 95 630 ' + t + ' 684 ' + t, 'sa w3 draw', delay(0.4 + i * 0.1)); });
    apps.forEach(function (a) { o += box(376, a - 15, 66, 30, 'a', 6); }); tools.forEach(function (t) { o += dot(696, t, 13, 'b'); });
    return o + box(538, 73, 48, 44, 'panel', 8) + box(538, 73, 48, 44, 'sink w3', 8) + path('M552 86v18M562 82v26M572 86v18', 'sa w3') + text(562, 186, '7 plugs', 'tx mid');
  };

  SC['ai-systems'] = function () {
    var L = [['model', 'a', 1], ['runtime', 'a', 0.7], ['harness', 'b', 0.85], ['evaluation', 'c', 0.85]], o = '', D = function (x, y) { return poly([[x - 190, y], [x, y - 28], [x + 190, y], [x, y + 28]], true); };
    L.forEach(function (l, i) { var y = 150 - i * 34, x = 330; o = o + group(path(D(x, y), 'panel') + path(D(x, y), l[1], 'opacity="' + (l[2] * 0.55) + '"') + path(D(x, y), 's' + l[1] + ' w2'), 'pop', delay(i * 0.25)) + line(x + 196, y, 560, y, 'smu w1') + text(568, y + 4.5, l[0], 'tb'); });
    return o + line(330, 180, 330, 12, 'sink w2 flow') + dot(330, 11, 4, 'ink');
  };

  SC['ai-evals'] = function () {
    var R = rnd(23), a = range(30).map(function (i) { return [4, 9, 14, 20, 27].indexOf(i) < 0; }), b = range(30).map(function (i) { return [9, 14, 22].indexOf(i) < 0; }), o = '';
    var grid = function (v, w, x, name, cls) { return text(x, 22, name, 'tb') + v.map(function (ok, i) { var X = x + (i % 10) * 24, Y = 34 + Math.floor(i / 10) * 24, diff = ok !== w[i]; return box(X, Y, 20, 20, ok ? cls : 'mu', 4, ok ? 'opacity="' + (diff ? 1 : 0.5) + '"' : '') + (ok ? '' : path('M' + (X + 6) + ' ' + (Y + 6) + 'l8 8m0 -8l-8 8', 'sbad w2')) + (diff ? box(X - 2, Y - 2, 24, 24, 'sink w2', 6) : ''); }).join(''); };
    o += grid(a, b, 40, 'version A: 25 of 30', 'a') + grid(b, a, 420, 'version B: 27 of 30', 'b');
    // the 95% intervals (Wilson), on one scale
    var X = function (p) { return 40 + (p - 0.5) * 1280; }, iv = function (lo, hi, p, y, c) { return line(X(lo), y, X(hi), y, 's' + c + ' w3 draw') + line(X(lo), y - 6, X(lo), y + 6, 's' + c + ' w2') + line(X(hi), y - 6, X(hi), y + 6, 's' + c + ' w2') + dot(X(p), y, 5, c); };
    return o + iv(0.664, 0.927, 25 / 30, 136, 'a') + iv(0.744, 0.965, 0.9, 154, 'b') + line(40, 172, 680, 172, 'smu w1') + map(6, function (i) { return line(X(0.5 + i / 10), 169, X(0.5 + i / 10), 175, 'smu w1') + text(X(0.5 + i / 10) + 5, 187, 50 + i * 10 + '%', 'tx'); });
  };

  SC['ai-security'] = function () {
    var a = [380, 34], b = [250, 150], c = [510, 150], o = '';
    o += path(poly([a, b, c], true), 'bad', 'opacity=".1"') + line(a[0], a[1], b[0], b[1], 'sbad w3') + line(b[0], b[1], c[0], c[1], 'sbad w3') + line(a[0], a[1], c[0], c[1], 'sbad w3 dash', 'opacity=".5"');
    o += path('M60 150C140 150 170 150 214 150', 'sbad w2 flow');
    [[a, 'private data', -1, 0], [b, 'text from strangers', 0, 1], [c, 'a way out', 0, 1]].forEach(function (q, i) { o += dot(q[0][0], q[0][1], 17, 'panel') + dot(q[0][0], q[0][1], 14, i === 2 ? 'mu' : i ? 'warn' : 'a'); });
    o += text(404, 32, 'private data', 'tb') + text(250, 185, 'text from strangers', 'tb mid') + text(536, 146, 'a way out', 'tb') + text(536, 164, 'removed', 'tok');
    o += path('M498 138l24 24M522 138l-24 24', 'sok w3') + box(24, 134, 34, 26, 'mu', 4) + path('M24 137l17 13l17 -13', 'sbad w2');
    return o + arrow(536, 100, 610, 70, 'smu w2 dash') + text(620, 66, 'nothing leaves', 'tx') + path('M446 84l14 14M460 84l-14 14', 'sok w3');
  };

  SC['ai-train'] = function () {
    // training loss with its noise, the loss on text it never saw, and what the model writes on the way
    var R = rnd(19), Y = function (loss) { return 170 - loss; }, seen = function (x) { return 128 * Math.exp(-x * 7) + 24 - x * 10; }, unseen = function (x) { return 128 * Math.exp(-x * 7) + 30 + x * 9; };
    var P = range(150).map(function (i) { var x = i / 149; return [40 + x * 690, Y(seen(x) + gauss(R) * 3.6 * (1 - x * 0.6))]; }), V = range(40).map(function (i) { var x = i / 39; return [40 + x * 690, Y(unseen(x))]; });
    var S = [['qx;t  zze', 0.02], ['the e of te', 0.16], ['the pack is sent', 0.38], ['The router sends the packet.', 0.66]], o = line(40, 176, 730, 176, 'smu w1') + path(poly(P), 'sa w2 draw') + path(curve(V), 'sb w3 draw');
    S.forEach(function (s, i) { var x = 40 + s[1] * 690, y = [24, 46, 68, 90][i]; o += line(x, y - 4, x, Y(unseen(s[1])) - 5, 'smu w1 dash') + dot(x, Y(unseen(s[1])), 4, 'b') + text(x + 9, y, s[0], i === 3 ? 'tb' : 'tx'); });
    return o + text(728, 118, 'text it never saw', 'tx end') + text(728, 169, 'its training text', 'ta end');
  };

  SC['ai-images'] = function () {
    // dots on their way from noise to a kite, in five pictures
    var R = rnd(7), T = [], kite = [[0, -46], [26, -8], [0, 40], [-26, -8]], along = function (a, b, k) { range(k).forEach(function (i) { T.push([a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k, 'a']); }); };
    range(4).forEach(function (i) { along(kite[i], kite[(i + 1) % 4], 13); }); along([0, -46], [0, 40], 12); along([-26, -8], [26, -8], 8);
    range(14).forEach(function (i) { T.push([Math.sin(i / 1.7) * 7 + i * 0.6, 42 + i * 2.6, 'b']); });
    var N = T.map(function () { return [gauss(R) * 34, gauss(R) * 38]; }), o = '';
    range(5).forEach(function (k) { var s = [1, 0.62, 0.34, 0.13, 0][k], cx = 84 + k * 148; T.forEach(function (t, i) { var x = t[0] * (1 - s * 0.7) + N[i][0] * s, y = t[1] * (1 - s * 0.7) + N[i][1] * s; o += dot(cx + Math.max(-66, Math.min(66, x)), 92 + Math.max(-84, Math.min(88, y - 8)), 2.7, k > 1 ? t[2] : 'mu3', 'opacity="' + (k > 1 ? 0.9 : 0.75) + '"'); }); if (k < 4) o += arrow(cx + 66, 95, cx + 84, 95, 'smu w2'); });
    return o;
  };
})();
