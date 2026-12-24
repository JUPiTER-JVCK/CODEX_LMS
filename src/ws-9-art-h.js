/* Opening pictures, part 8: the web. The kit is in ws-9-art-a.js. */
(function () {
  'use strict';
  var A = window.__art; if (!A) return;
  var SC = A.SC, n = A.n, rnd = A.rnd, range = A.range, map = A.map, dot = A.dot, box = A.box, line = A.line, path = A.path, text = A.text, group = A.group, poly = A.poly, arrow = A.arrow, delay = A.delay, cross = A.cross, tick = A.tick, lock = A.lock, server = A.server;
  // a browser window
  function win(x, y, w, h, cls) { return box(x, y, w, h, 'panel', 8) + box(x, y, w, h, (cls || 'smu') + ' w2', 8) + map(3, function (i) { return dot(x + 12 + i * 10, y + 10, 3, 'mu3'); }) + line(x, y + 20, x + w, y + 20, 'smu w1'); }
  function pointer(x, y) { return path('M' + x + ' ' + y + 'v19l5 -5l4 9l4 -2l-4 -8h7z', 'ink') + path('M' + x + ' ' + y + 'v19l5 -5l4 9l4 -2l-4 -8h7z', 'spanel w1'); }
  function code(x, y, s, cls, more) { return text(x, y, s, '', 'xml:space="preserve" style="fill:var(--' + (cls || 'panel') + ')' + (more || '') + '"'); }

  SC['web-intro'] = function () {
    var o = '', X = [252, 420, 588], N = ['pi', 'nas', 'tv', 'desk'];
    o += box(24, 22, 200, 28, 'mu', 14) + lock(42, 34, 'ok') + text(58, 40, 'lab.local/devices', 'tb') + path('M120 56V74', 'sa w2 flow') + server(120, 104, 'a') + path('M150 104H244', 'sa w2 flow') + text(120, 156, 'server', 'tb mid');
    X.forEach(function (x, k) {
      o += win(x, 14, 148, 142, k === 2 ? 'sa' : 'smu');
      if (!k) { o += box(x + 10, 44, 62, 9, 'ink', 2); N.forEach(function (d, i) { o += dot(x + 14, 68 + i * 15, 2, 'ink') + box(x + 22, 64 + i * 15, 34 + (i * 13) % 26, 6, 'mu3', 2); }); o += box(x + 10, 126, 40, 14, 'mu', 2); return; }
      o += path('M' + x + ' 34h148v18h-148z', 'a') + box(x + 10, 39, 50, 7, 'panel', 3);
      N.forEach(function (d, i) { var c = i % 2, r = i >> 1, on = k === 1 || d === 'nas'; o += on ? box(x + 10 + c * 66, 74 + r * 33, 60, 27, k === 2 ? 'b' : 'mu', 5) + dot(x + 20 + c * 66, 87 + r * 33, 3.4, i === 2 ? 'bad' : k === 2 ? 'panel' : 'ok') + text(x + 30 + c * 66, 91.5 + r * 33, d, k === 2 ? 'tp' : 'tb', 'style="font-size:12px"') : box(x + 11 + c * 66, 75 + r * 33, 58, 25, 'smu w1 dash', 5); });
      o += box(x + 10, 57, 126, 13, 'mu', 6) + (k === 2 ? text(x + 18, 67.5, 'na', 'tb', 'style="font-size:11px"') + box(x + 34, 59, 1.6, 9, 'ink pulse', 0) : '');
    });
    return o + pointer(716, 82) + ['HTML: what it is', 'CSS: how it looks', 'JavaScript: acts'].map(function (s, i) { return text(X[i] + 74, 177, s, 'tb mid', 'style="font-size:12px"'); }).join('');
  };

  SC.html = function () {
    var o = box(26, 18, 214, 154, 'ink', 9), L = [['<h1>Devices</h1>', 'a'], ['<ul>', 'b'], ['  <li>pi</li>', 'panel'], ['  <li>nas</li>', 'panel'], ['</ul>', 'b'], ['<button>Add</button>', 'c']];
    L.forEach(function (l, i) { o += box(38, 33 + i * 22, 3, 15, l[1] === 'panel' ? 'mu3' : l[1], 1) + code(48, 45 + i * 22, l[0]); });
    o += arrow(250, 95, 284, 95, 'smu w2') + win(294, 18, 178, 154) + text(308, 66, 'Devices', 'tb', 'style="font-size:20px"') + dot(314, 86, 2.4, 'ink') + text(324, 90.5, 'pi', 'tx') + dot(314, 106, 2.4, 'ink') + text(324, 110.5, 'nas', 'tx') + box(308, 126, 52, 26, 'mu', 5) + text(334, 143.5, 'Add', 'tb mid');
    o += path('M484 95H512', 'smu w2') + path('M520 84h9l13 -11v44l-13 -11h-9z', 'ink') + [10, 18, 26].map(function (r, i) { return path('M' + n(548 + r * 0.5) + ' ' + (95 - r) + 'a' + r * 1.2 + ' ' + r * 1.2 + ' 0 0 1 0 ' + 2 * r, 'sink w2 pulse', delay(i * 0.3)); }).join('');
    [['heading 1', 'Devices', 'a'], ['list', '2 entries', 'b'], ['button', 'Add', 'c']].forEach(function (s, i) { o += group(box(590, 26 + i * 48, 142, 40, s[2], 8) + text(602, 42 + i * 48, s[0], 'tp', 'style="font-size:11px"') + text(602, 58 + i * 48, s[1], 'tp'), 'pop', delay(0.4 + i * 0.4)); });
    return o;
  };

  SC.css = function () {
    var o = box(26, 14, 300, 162, 'warn', 6, 'opacity=".2"') + box(26, 14, 300, 162, 'swarn w1 dash', 6) + box(52, 38, 248, 114, 'ink', 6) + box(56, 42, 240, 106, 'panel', 4) + box(56, 42, 240, 106, 'ok', 4, 'opacity=".25"') + box(88, 70, 176, 50, 'a', 3) + text(176, 100, '192.168.1.50', 'tp mid', 'style="font-size:16px"');
    o += text(36, 30, 'margin', 'tx') + text(66, 60, 'padding', 'tx') + text(290, 30, 'border', 'tx end') + line(268, 34, 262, 40, 'smu w1');
    [['p { color: grey }', '0-0-1', 0], ['.down { color: orange }', '0-1-0', 0], ['#pi { color: indigo }', '1-0-0', 1]].forEach(function (r, i) { var y = 26 + i * 38; o += box(366, y, 250, 30, r[2] ? 'c' : 'mu', 6) + text(378, y + 20, r[0], r[2] ? 'tp' : 'tx') + (r[2] ? '' : line(376, y + 15.5, 376 + r[0].length * 7.9, y + 15.5, 'sbad w2')) + text(630, y + 20, r[1], r[2] ? 'tb' : 'tx') + (r[2] ? tick(700, y + 17) : ''); });
    return o + path('M491 136V148', 'sc w2') + box(446, 150, 90, 28, 'panel', 6) + box(446, 150, 90, 28, 'smu w2', 6) + text(491, 169, 'pi', 'mid', 'style="fill:var(--c);font-weight:700;font-size:16px"') + text(630, 169, 'one rule wins', 'tx');
  };

  SC['js-basics'] = function () {
    var R = [[['"1"', 't'], '+', ['1', 'n'], ['"11"', 't'], 'glued together'], [['"3"', 't'], '*', ['"2"', 't'], ['6', 'n'], 'counted'], [['0', 'n'], '||', ['"none"', 't'], ['"none"', 't'], '0 counts as “no”'], [['0', 'n'], '??', ['"none"', 't'], ['0', 'n'], '0 is a value']], o = '';
    function chip(x, y, v) { var t = v[1] === 't'; return box(x, y, 74, 32, t ? 'b' : 'a', t ? 16 : 5) + text(x + 37, y + 21, v[0], 'tp mid', 'style="font-size:15px"'); }
    R.forEach(function (r, i) { var y = 12 + i * 43; o += chip(40, y, r[0]) + text(137, y + 22, r[1], 'tb mid', 'style="font-size:17px"') + chip(160, y, r[2]) + arrow(246, y + 16, 290, y + 16, 'smu w2') + group(chip(302, y, r[3]), 'pop', delay(0.3 + i * 0.3)) + text(394, y + 21, r[4], 'tx'); });
    return o + box(590, 54, 44, 26, 'b', 13) + text(646, 72, 'text', 'tb') + box(590, 100, 44, 26, 'a', 5) + text(646, 118, 'number', 'tb') + line(556, 24, 556, 166, 'smu w1');
  };

  SC['js-data'] = function () {
    var o = '';
    function cell(x, y, s, cls, tc) { return box(x, y, 118, 22, cls, 5) + text(x + 59, y + 15.5, s, tc + ' mid', 'style="font-size:12px"'); }
    ['router', 'macbook', 'pi', 'nas', 'printer', 'homeassistant'].forEach(function (s, i) { var hot = i === 2 || i === 5; o += cell(24, 34 + i * 25, s, hot ? 'a' : 'mu', hot ? 'tp' : 'tx'); });
    [[222, ['pi', 'homeassistant'], 'a', 0.3], [420, ["'pi'", "'homeassistant'"], 'b', 0.8], [618, ["'homeassistant'", "'pi'"], 'b', 1.3]].forEach(function (c) { c[1].forEach(function (s, i) { o += group(cell(c[0], 72 + i * 30, s, c[2], 'tp'), 'pop', delay(c[3] + i * 0.2)); }); });
    [['filter', 146], ['map', 344], ['toSorted', 542]].forEach(function (a) { o += arrow(a[1], 98, a[1] + 72, 98, 'sa w2') + text(a[1] + 36, 88, a[0], 'tb mid'); });
    return o + text(83, 22, 'six devices', 'tx mid') + text(281, 22, 'the servers', 'tx mid') + text(479, 22, 'their names', 'tx mid') + text(677, 22, 'in order', 'tx mid');
  };

  SC['js-deeper'] = function () {
    var o = box(28, 40, 220, 124, 'smu w1 dash', 10) + text(138, 30, 'counter() has returned', 'tx mid') + text(48, 76, 'let count = 0', 'tx') + text(48, 104, 'return () => ++count', 'tx') + text(48, 144, 'the call is over', 'tx');
    o += arrow(256, 102, 298, 102, 'sa w2');
    o += box(308, 40, 196, 124, 'a', 12) + text(406, 66, 'next()', 'tp mid', 'style="font-size:16px"') + box(328, 80, 156, 68, 'panel', 9) + text(406, 108, 'count = 3', 'tb mid', 'style="font-size:15px"') + text(406, 133, 'kept alive', 'tx mid') + text(406, 30, 'the function it gave back', 'tx mid');
    [1, 2, 3].forEach(function (v, i) { var y = 48 + i * 38; o += path('M510 102C530 102 530 ' + (y + 13) + ' 552 ' + (y + 13), 'sb w2 flow') + group(box(558, y, 46, 26, 'b', 13) + text(581, y + 18, String(v), 'tp mid'), 'pop', delay(0.3 + i * 0.4)); });
    return o + text(581, 30, 'calls', 'tx mid') + box(636, 56, 100, 92, 'smu w1 dash', 8) + text(686, 82, 'outside', 'tx mid') + text(686, 108, 'count?', 'tb mid') + cross(686, 128, 7);
  };

  SC['node-servers'] = function () {
    var o = text(72, 62, 'request', 'tb mid') + text(72, 82, 'GET /api', 'tx mid') + arrow(112, 70, 142, 70, 'sa w2');
    ['log', 'cors', 'json', 'route'].forEach(function (s, i) { var x = 148 + i * 120; o += box(x, 46, 92, 48, i === 3 ? 'b' : 'a', 9) + text(x + 46, 75, s, 'tp mid') + (i < 3 ? arrow(x + 96, 70, x + 116, 70, 'sa w2') : ''); });
    o += arrow(604, 70, 630, 70, 'smu w2') + box(636, 46, 100, 48, 'mu', 9) + text(686, 67, 'error', 'tx mid') + text(686, 84, 'handler', 'tx mid');
    o += path('M554 100V150H76V100', 'sok w2 flow') + path(poly([[76, 94], [70, 106], [82, 106]], true), 'ok') + text(440, 172, '200 and JSON', 'tb mid');
    return o + path('M314 100V150', 'sok w2 flow') + text(324, 128, '204 to OPTIONS', 'tx') + text(194, 30, 'each station calls next()', 'tx');
  };

  SC['js-async'] = function () {
    var o = '';
    ['network', 'clock', 'mouse'].forEach(function (s, i) { var y = 22 + i * 54; o += box(28, y, 96, 36, 'mu', 8) + text(76, y + 23, s, 'tb mid') + path('M128 ' + (y + 18) + 'C170 ' + (y + 18) + ' 170 ' + (i ? 138 : 52) + ' 206 ' + (i ? 138 : 52), 'smu w2 flow'); });
    [['promises', 'a', 52, 'first'], ['tasks', 'b', 138, 'then']].forEach(function (q) { o += box(212, q[2] - 24, 196, 48, 'panel', 9) + box(212, q[2] - 24, 196, 48, 's' + q[1] + ' w2', 9) + map(3, function (i) { return box(336 - i * 58, q[2] - 13, 52, 26, q[1], 5, 'opacity="' + n(1 - i * 0.25) + '"'); }) + text(222, q[2] - 32, q[0], 'tb') + path('M412 ' + q[2] + 'C450 ' + q[2] + ' 450 95 476 95', 's' + q[1] + ' w3 flow') + text(458, q[2] > 95 ? 158 : 42, q[3], 'tx mid'); });
    o += dot(534, 95, 52, 'smu w2') + '<circle cx="534" cy="95" r="44" class="sa w3 spin" stroke-dasharray="58 11"/>' + text(534, 92, 'one', 'tb mid') + text(534, 109, 'thread', 'tb mid') + arrow(590, 95, 616, 95, 'sink w2');
    ['onData()', 'draw()', 'fetch()'].forEach(function (s, i) { o += box(624, 44 + i * 34, 106, 28, i ? 'mu' : 'ink', 5) + (i ? text(677, 62.5 + i * 34, s, 'tx mid') : code(677, 62.5, s, 'panel', ';text-anchor:middle')); });
    return o + text(677, 34, 'running now', 'tx mid');
  };

  SC.devtools = function () {
    var o = win(26, 14, 250, 162), T = [['devices', 0, 34, 14, 'a'], ['style.css', 50, 22, 10, 'c'], ['app.js', 50, 26, 34, 'b'], ['font.woff2', 84, 20, 26, 'mu3'], ['api/devices', 112, 58, 8, 'ok'], ['logo.svg', 114, 18, 6, 'c']], X = function (t) { return 420 + t * 1.68; };
    o += box(40, 44, 92, 10, 'ink', 3) + map(3, function (i) { return box(40, 64 + i * 13, 200 - i * 34, 6, 'mu', 3); }) + box(84, 108, 124, 48, 'warn', 3, 'opacity=".3"') + box(94, 116, 104, 32, 'ok', 3, 'opacity=".45"') + box(104, 122, 84, 20, 'a', 3) + text(146, 136.5, 'Save', 'tp mid') + path('M70 88h154v14h-154z', 'ink') + code(147, 99, 'button.main 104 × 32', 'panel', ';text-anchor:middle;font-size:11px') + pointer(186, 134);
    T.forEach(function (r, i) { var y = 24 + i * 23; o += text(408, y + 11, r[0], 'tx end', 'style="font-size:12px"') + box(X(r[1]), y, r[2] * 1.68, 14, r[4], 3, 'opacity=".35"') + box(X(r[1] + r[2]), y, r[3] * 1.68, 14, r[4], 3); });
    return o + line(X(110), 16, X(110), 160, 'sa w1 dash') + line(X(178), 16, X(178), 160, 'sbad w1 dash') + text(X(110), 176, 'page is there', 'ta mid', 'style="font-size:12px"') + text(X(178), 176, 'data too', 'tbad mid', 'style="font-size:12px"') + text(292, 176, '', 'tx');
  };

  SC.dom = function () {
    var N = { document: [330, 20, 1], html: [330, 58, 1], head: [190, 58 + 38, 0], body: [420, 96, 1], title: [110, 134, 0], h1: [260, 134, 0], ul: [420, 134, 1], button: [580, 134, 0], 'li ': [340, 170, 0], li: [420, 170, 2], ' li': [500, 170, 0] }, E = [['document', 'html'], ['html', 'head'], ['html', 'body'], ['head', 'title'], ['body', 'h1'], ['body', 'ul'], ['body', 'button'], ['ul', 'li '], ['ul', 'li'], ['ul', ' li']], o = '';
    E.forEach(function (e) { var a = N[e[0]], b = N[e[1]], hot = a[2] && b[2]; o += path('M' + a[0] + ' ' + (a[1] + 11) + 'C' + a[0] + ' ' + (a[1] + 25) + ' ' + b[0] + ' ' + (b[1] - 25) + ' ' + b[0] + ' ' + (b[1] - 11), hot ? 'sb w3 flow' : 'smu w2'); });
    Object.keys(N).forEach(function (k) { var q = N[k], w = k.trim().length * 8 + 22; o += box(q[0] - w / 2, q[1] - 12, w, 24, q[2] === 2 ? 'b' : q[2] ? 'a' : 'mu', 6) + text(q[0], q[1] + 4.5, k.trim(), (q[2] ? 'tp' : 'tx') + ' mid'); });
    return o + pointer(432, 168) + text(588, 24, 'a click on one entry', 'tb') + text(588, 42, 'rises to the top,', 'tx') + text(588, 60, 'and every parent', 'tx') + text(588, 78, 'may answer it', 'tx') + path('M580 20C548 20 540 60 470 156', 'smu w1 dash');
  };

  SC.cookies = function () {
    var o = '', cookie = function (x, y) { return dot(x, y, 13, 'a') + [[-4, -4], [4, -2], [-2, 5], [5, 5]].map(function (c) { return dot(x + c[0], y + c[1], 1.9, 'chip', 'style="fill:#3a2314"'); }).join(''); };
    [['news.example', 14, 'trains'], ['shop.example', 102, 'a coat']].forEach(function (w, i) { var y = w[1]; o += win(28, y, 214, 76) + text(74, y + 14, w[0], 'tx', 'style="font-size:11px"') + map(3, function (k) { return box(40, y + 32 + k * 13, 90 - k * 18, 6, 'mu', 3); }) + box(164, y + 28, 66, 38, 'warn', 5) + text(197, y + 51.5, 'ad', 'tp mid') + path('M234 ' + (y + 47) + 'C300 ' + (y + 47) + ' 320 95 392 95', 'sb w2 flow') + cookie(302, y + (i ? 25 : 57)); });
    o += text(302, 103, 'id=7f3a', 'tb mid', 'style="font-size:12px"') + server(424, 95, 'warn') + text(424, 146, 'tracker', 'tb mid') + arrow(456, 95, 500, 95, 'sink w2') + A.doc(510, 18, 220, 154, 0, 'swarn') + text(526, 46, 'reader 7f3a', 'tb', 'style="font-size:15px"');
    [['09:12', 'news about trains'], ['09:40', 'looked at a coat'], ['21:05', 'news again']].forEach(function (r, i) { o += group(text(526, 76 + i * 26, r[0], 'tx', 'style="font-size:12px"') + text(572, 76 + i * 26, r[1], 'tb', 'style="font-size:12px"'), 'pop', delay(0.5 + i * 0.5)); });
    return o + text(526, 156, 'one reader, two sites', 'tbad', 'style="font-size:12px"');
  };

  SC.xml = function () {
    // every start tag looks for its end tag; the height of the arch is the depth
    function row(x, T, H, cls) {
      var o = '', at = T.map(function (t) { var w = t.length * 7.3 + 10, p = [x, w]; x += w + 6; return p; });
      T.forEach(function (t, i) { if (t[1] === '/') return; var j = T.indexOf('</' + t.slice(1)), a = at[i][0] + at[i][1] / 2, b = at[j][0] + at[j][1] / 2, h = H[i]; o += path('M' + n(a) + ' 122C' + n(a) + ' ' + (122 - h) + ' ' + n(b) + ' ' + (122 - h) + ' ' + n(b) + ' 122', 's' + cls[i] + ' w3 draw', delay(i * 0.25)); });
      T.forEach(function (t, i) { var c = cls[t[1] === '/' ? T.indexOf('<' + t.slice(2)) : i]; o += box(at[i][0], 122, at[i][1], 26, c, 5) + text(at[i][0] + at[i][1] / 2, 139, t, 'tp mid', 'style="font-size:12px"'); });
      return o;
    }
    return row(22, ['<feed>', '<item>', '<title>', '</title>', '<link>', '</link>', '</item>', '</feed>'], [140, 92, 46, 0, 46], ['a', 'b', 'c', '', 'ok']) + row(574, ['<b>', '<i>', '</b>', '</i>'], [70, 70], ['bad', 'warn']) + text(290, 174, 'every arch stands inside another', 'tok mid') + text(658, 174, 'crossed: an error', 'tbad mid');
  };

  SC.node = function () {
    // one thread serves five requests: short work, a long wait for the disk or the network, short work
    var R = rnd(12), J = range(5).map(function (i) { return { a: i * 0.42, c1: 0.42 + R() * 0.25, w: 2.4 + R() * 2.6, c2: 0.34 + R() * 0.3 }; }), Q = J.map(function (j, i) { return { t: j.a, i: i, k: 0 }; }), free = 0, S = [], o = '', X = function (t) { return 150 + t * 76; }, C = ['a', 'b', 'c', 'ok', 'mu3'];
    while (Q.length) { Q.sort(function (p, q) { return p.t - q.t; }); var q = Q.shift(), j = J[q.i], b = Math.max(free, q.t), e = b + (q.k ? j.c2 : j.c1); S.push([q.i, b, e]); free = e; if (!q.k) { j.e1 = e; Q.push({ t: e + j.w, i: q.i, k: 1 }); } else j.b2 = b; }
    J.forEach(function (j, i) { var y = 16 + i * 22; o += text(136, y + 12, 'request ' + (i + 1), 'tx end', 'style="font-size:12px"') + line(X(j.e1), y + 8, X(j.b2), y + 8, 'smu w2 dash'); });
    S.forEach(function (s) { var y = 16 + s[0] * 22; o += box(X(s[1]), y, (s[2] - s[1]) * 76 - 1.5, 16, C[s[0]], 3) + box(X(s[1]), 140, (s[2] - s[1]) * 76 - 1.5, 26, C[s[0]], 3); });
    return o + line(144, 153, 736, 153, 'smu w1') + S.map(function (s) { return box(X(s[1]), 140, (s[2] - s[1]) * 76 - 1.5, 26, C[s[0]], 3); }).join('') + text(136, 157, 'one thread', 'tb end') + text(X(2.75), 184, 'waiting costs nothing', 'tx') + text(736, 184, 'time', 'tx end');
  };

  SC.apis = function () {
    var M = ['GET', 'POST', 'PATCH', 'DELETE'], P = [['/devices', [200, 201, 405, 405]], ['/devices/7', [200, 405, 200, 204]], ['/devices/99', [404, 405, 404, 404]]], o = '';
    M.forEach(function (m, i) { o += text(186 + i * 92, 32, m, 'tb mid'); });
    P.forEach(function (p, r) { var y = 44 + r * 42; o += text(126, y + 22, p[0], 'tb end'); p[1].forEach(function (s, i) { var ok = s < 300; o += group(box(146 + i * 92, y, 80, 34, ok ? 'ok' : s === 404 ? 'bad' : 'mu', 7) + text(186 + i * 92, y + 22, s, (s === 405 ? 'tx' : 'tp') + ' mid', 'style="font-size:15px"'), 'pop', delay((r + i) * 0.14)); }); });
    o += path('M282 78C400 100 440 60 540 40', 'sok w2 dash', 'opacity="0.01"') + box(536, 26, 200, 142, 'ink', 9);
    [['201 Created', 'on-ok'], ['Location: /devices/8', 'panel'], ['', 'panel'], ['{ "id": 8,', 'panel'], ['  "name": "camera" }', 'panel']].forEach(function (l, i) { o += code(550, 52 + i * 24, l[0], l[1]); });
    return o + text(330, 182, 'what you ask, times what you ask about', 'tx mid');
  };

  SC.httpclient = function () {
    var T = [['DNS', 14, 'c'], ['TCP', 18, 'b'], ['TLS', 25, 'ok'], ['waiting', 58, 'a'], ['body', 13, 'mu3']], o = win(24, 12, 712, 166), x = 210;
    [['GET', 'a', 62], ['POST', 'b', 40], ['GET', 'a', 74], ['DEL', 'bad', 50]].forEach(function (r, i) { var y = 42 + i * 32; o += (i === 0 ? box(30, y - 5, 158, 28, 'mu', 6) : '') + box(38, y, 42, 18, r[1], 4) + text(59, y + 13, r[0], 'tp mid', 'style="font-size:11px"') + box(88, y + 6, r[2], 6, 'mu3', 3); });
    o += line(196, 32, 196, 178, 'smu w1') + box(210, 42, 420, 26, 'mu', 6) + text(222, 59.5, 'https://lab.local/api/devices', 'tb') + box(640, 42, 82, 26, 'a', 6) + text(681, 59.5, 'Send', 'tp mid');
    T.forEach(function (t) { var w = t[1] * 4; o += box(x, 84, w - 2, 22, t[2], 3) + text(x + w / 2 - 1, 120, t[0], 'tx mid', 'style="font-size:11px"'); x += w; });
    return o + text(214, 146, '200', 'tok', 'style="font-size:18px"') + box(262, 134, 118, 9, 'mu', 4) + box(262, 149, 190, 9, 'mu', 4) + box(262, 164, 154, 7, 'mu', 3) + text(722, 146, '128 ms, and where they went', 'tx end');
  };

  SC.typescript = function () {
    var V = [[['7', 'n'], ['"pi"', 't'], 'fits', 1], [['"7"', 't'], ['"nas"', 't'], 'id is text', 0], [['9', 'n'], null, 'name is missing', 0]], o = '';
    function shape(x, y, k, cls) { return k === 'n' ? box(x - 14, y - 14, 28, 28, cls, 3) : dot(x, y, 15, cls); }
    o += box(28, 18, 178, 154, 'panel', 10) + box(28, 18, 178, 154, 'sa w3', 10) + box(28, 18, 178, 32, 'a', 10) + text(117, 39, 'type Device', 'tp mid') + shape(62, 84, 'n', 'sa w2 dash') + text(88, 89, 'id: number', 'tb') + shape(62, 134, 't', 'sb w2 dash') + text(88, 139, 'name: string', 'tb');
    V.forEach(function (v, i) { var x = 246 + i * 168; o += box(x, 18, 150, 118, 'mu', 10, 'opacity=".6"'); [[0, 'n', 'a', 48], [1, 't', 'b', 100]].forEach(function (s) { var g = v[s[0]]; o += g ? shape(x + 36, s[3], g[1], g[1] === s[1] ? s[2] : 'bad') + (g[1] !== s[1] ? box(x + 22, s[3] - 14, 28, 28, 'sink w2 dash', 3) : '') + text(x + 66, s[3] + 5, g[0], g[1] === s[1] ? 'tb' : 'tbad') : shape(x + 36, s[3], s[1], 'sbad w2 dash') + text(x + 66, s[3] + 5, '?', 'tbad'); }); o += (v[3] ? tick(x + 14, 162) : cross(x + 14, 159, 6)) + text(x + 30, 164, v[2], v[3] ? 'tok' : 'tbad'); });
    return o;
  };

  SC.react = function () {
    var o = '', T = function (x, hot) { var P = [[x, 34], [x - 36, 76], [x + 36, 76], [x - 54, 120], [x - 18, 120], [x + 18, 120], [x + 54, 120]], s = ''; range(6).forEach(function (i) { var a = P[i >> 1], b = P[i + 1]; s += line(a[0], a[1], b[0], b[1], 'smu w2'); }); P.forEach(function (p, i) { s += dot(p[0], p[1], 10, i === hot ? 'b pop' : hot < 0 ? 'mu3' : 'a', i === hot ? delay(0.8) : ''); }); return s; };
    o += box(24, 56, 128, 56, 'b', 10) + text(88, 80, 'state', 'tp mid', 'style="font-size:12px"') + text(88, 99, 'pi: "down"', 'tp mid') + arrow(158, 84, 186, 84, 'sb w3') + T(258, -1) + text(258, 160, 'before', 'tx mid') + T(424, 4) + text(424, 160, 'after', 'tx mid') + text(341, 82, 'compare', 'tx mid', 'style="font-size:12px"') + path('M322 92h38M328 87l-6 5l6 5M354 87l6 5l-6 5', 'smu w2') + arrow(494, 84, 526, 84, 'sb w3 flow') + win(538, 18, 194, 148);
    ['nas', 'pi', 'tv', 'desk'].forEach(function (s, i) { var y = 48 + i * 28; o += box(550, y, 170, 22, i === 1 ? 'b' : 'mu', 5) + text(562, y + 15.5, s, i === 1 ? 'tp' : 'tx') + text(710, y + 15.5, i === 1 ? 'down' : 'up', (i === 1 ? 'tp' : 'tx') + ' end'); });
    return o + text(341, 184, 'one difference, one change on the page', 'tb mid');
  };
})();
