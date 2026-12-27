/* Opening pictures, part 7: networks and servers. The kit is in ws-9-art-a.js. */
(function () {
  'use strict';
  var A = window.__art; if (!A) return;
  var SC = A.SC, n = A.n, rnd = A.rnd, gauss = A.gauss, range = A.range, map = A.map, dot = A.dot, box = A.box, line = A.line, path = A.path, text = A.text, group = A.group, poly = A.poly, curve = A.curve, arrow = A.arrow, delay = A.delay, cross = A.cross, tick = A.tick, lock = A.lock, key = A.key, doc = A.doc, laptop = A.laptop, server = A.server;
  function waves(x, y, k, cls, from, to, step) { return map(k, function (i) { var r = 12 + i * (step || 11), a = from * Math.PI / 180, b = to * Math.PI / 180; return path('M' + n(x + r * Math.cos(a)) + ' ' + n(y + r * Math.sin(a)) + 'A' + r + ' ' + r + ' 0 0 1 ' + n(x + r * Math.cos(b)) + ' ' + n(y + r * Math.sin(b)), cls, delay(i * 0.25) + ' opacity="' + n(1 - i * 0.6 / k) + '"'); }); }

  /* ---------- networking ---------- */
  SC['net-local'] = function () {
    var o = '', D = [[90, 44, 'phone', '.31'], [90, 142, 'printer', '.8'], [250, 158, 'tv', '.40'], [250, 32, 'nas', '.60']];
    o += path('M40 12h400v170h-400z', 'mu', 'opacity=".35"');
    D.forEach(function (d) { o += path('M' + d[0] + ' ' + d[1] + 'L380 95', 'smu w2') + box(d[0] - 34, d[1] - 15, 68, 30, 'panel', 6) + box(d[0] - 34, d[1] - 15, 68, 30, 'smu w2', 6) + text(d[0], d[1] + 4.5, d[2], 'tx mid'); });
    o += path('M214 95H352', 'sa w3 flow') + laptop(172, 92, 'a') + dot(380, 95, 28, 'panel') + dot(380, 95, 25, 'b') + text(380, 99.5, 'router', 'tp mid', 'style="font-size:11px"') + path('M408 95H470', 'sb w3 flow') + path('M470 95c0 -20 28 -26 38 -12c10 -16 40 -8 38 10c18 2 18 26 -2 26h-62c-20 0 -24 -20 -12 -24z', 'mu3', 'opacity=".55"');
    [['my address', '192.168.1.23', 'a'], ['my way out', '192.168.1.1', 'b'], ['my card', '3c:22:fb:…', 'mu3']].forEach(function (t, i) { o += text(604, 40 + i * 52, t[0], 'tx') + text(604, 60 + i * 52, t[1], 'tb', 'style="font-size:15px"') + box(590, 28 + i * 52, 4, 36, t[2], 2); });
    return o;
  };
  SC['net-reach'] = function () {
    var H = [[0, 2], [1, 4], [2, 11], [3, 12], [4, 14], [5, 96], [6, 98], [7, 101]], o = '', X = function (i) { return 60 + i * 92; }, Y = function (ms) { return 150 - ms * 1.18; };
    o += path(poly(H.map(function (h) { return [X(h[0]), Y(h[1])]; })), 'sa w3 draw');
    H.forEach(function (h, i) { o += line(X(i), 156, X(i), Y(h[1]) + 8, 'smu w1 dash') + dot(X(i), Y(h[1]), 8, 'panel') + dot(X(i), Y(h[1]), 6, i === 7 ? 'ok' : 'a') + text(X(i), 176, i + 1, 'tx mid') + text(i === 4 ? X(i) - 6 : X(i), Y(h[1]) - 13, h[1] + ' ms', i === 4 ? 'tx end' : 'tx mid', 'style="font-size:11px"'); });
    return o + line(36, 157, 730, 157, 'smu w1') + text(484, 134, 'the sea', 'tb mid', 'style="fill:var(--b)"') + path('M452 145q8 -7 16 0t16 0t16 0t16 0', 'sb w2') + text(60, 30, 'every router on the way, and its distance', 'tx');
  };
  SC.dns = function () {
    var o = '', L = [[['.', 1]], [['org', 0], ['com', 1], ['net', 0], ['no', 0]], [['shop', 0], ['example', 1], ['bank', 0]], [['mail', 0], ['www', 1]]], W = [0, 86, 96, 86], hot = [];
    var pos = L.map(function (l, r) { return l.map(function (q, i) { return [482 + (i - (l.length - 1) / 2) * [0, 104, 124, 104][r], 24 + r * 47]; }); });
    range(3).forEach(function (r) { var h = L[r].findIndex(function (q) { return q[1]; }); pos[r + 1].forEach(function (p, i) { var a = pos[r][h], on = L[r + 1][i][1]; o += path('M' + a[0] + ' ' + (a[1] + 13) + 'C' + a[0] + ' ' + (a[1] + 30) + ' ' + p[0] + ' ' + (p[1] - 30) + ' ' + p[0] + ' ' + (p[1] - 13), on ? 'sa w3' : 'smu w2'); }); });
    L.forEach(function (l, r) { l.forEach(function (q, i) { var p = pos[r][i], w = q[0].length * 8 + 20; o += box(p[0] - w / 2, p[1] - 13, w, 26, q[1] ? 'a' : 'mu', 8) + text(p[0], p[1] + 4.5, q[0], (q[1] ? 'tp' : 'tx') + ' mid'); if (q[1] && r) hot.push(p); }); });
    range(3).forEach(function (r) { var y = 24 + r * 47; o += arrow(140, 95, 178 + r * 4, y + 4, 'sb w2 flow'); }); o += laptop(92, 92, 'b') + text(92, 144, 'where is', 'tx mid') + text(92, 162, 'www.example.com?', 'tb mid', 'style="font-size:12px"') + ['ask .com', 'ask example', '192.0.2.80'].map(function (s, i) { return text(194, 24 + i * 47 + 8, s, i === 2 ? 'tok' : 'tx', 'style="font-size:12px"'); }).join('');
    return o + box(622, 148, 112, 32, 'ok', 8) + text(678, 169, '192.0.2.80', 'tp mid') + path('M560 165H618', 'sok w2 flow');
  };
  SC.http = function () {
    var o = laptop(66, 92, 'a') + server(694, 92, 'b'), card = function (x, y, L, cls) { return box(x, y, 204, 78, 'panel', 8) + box(x, y, 204, 78, 's' + cls + ' w2', 8) + box(x, y, 204, 22, cls, 8) + text(x + 12, y + 15.5, L[0], 'tp') + L.slice(1).map(function (l, i) { return text(x + 12, y + 41 + i * 18, l, 'tx', 'style="font-size:12px"'); }).join(''); };
    return o + path('M108 52H640', 'sa w2 flow') + path('M640 142H108', 'sb w2 flow') + card(160, 14, ['GET /data/ HTTP/1.1', 'Host: example.com', 'Accept: text/html'], 'a') + card(394, 98, ['HTTP/1.1 200 OK', 'Content-Type: text/html', '<h1>Hello</h1>'], 'b') + text(66, 144, 'asks', 'tb mid') + text(694, 144, 'answers', 'tb mid') + lock(380, 74, 'ok') + text(396, 86, 'inside TLS', 'tok');
  };
  SC.ports = function () {
    var P = [[22, 'ssh', 1], [25, '', 0], [53, '', 0], [80, 'http', 1], [110, '', 0], [143, '', 0], [443, 'https', 1], [3306, '', 0], [5432, '', 2], [8000, 'dev', 1]], o = box(40, 14, 680, 150, 'mu', 8, 'opacity=".4"') + text(56, 34, '192.168.1.50, one address', 'tb') + text(704, 34, '65,535 doors', 'tx end');
    P.forEach(function (p, i) { var x = 58 + i * 66, open = p[2] === 1; o += path('M' + x + ' 164V78a24 24 0 0 1 48 0V164z', open ? 'warn' : p[2] === 2 ? 'mu' : 'mu3', open ? 'opacity=".9"' : p[2] === 2 ? 'stroke-dasharray="4 4"' : 'opacity=".6"') + (open ? path('M' + (x + 6) + ' 164V80a18 18 0 0 1 22 -17v101z', 'panel', 'opacity=".55"') : dot(x + 38, 122, 2.8, 'panel')) + text(x + 24, 182, p[0], (open ? 'tb' : 'tx') + ' mid') + (open ? box(x + 1, 98, 46, 20, 'panel', 4) + text(x + 24, 112, p[1], 'tb mid', 'style="font-size:12px"') : p[2] === 2 ? text(x + 24, 118, '?', 'tx mid') : ''); });
    return o;
  };
  SC.tcp = function () {
    var o = '', Y1 = 34, Y2 = 150, S = [[1, 60], [2, 104], [3, 148], [4, 192], [5, 236]];
    o += line(30, Y1, 730, Y1, 'smu w2') + line(30, Y2, 730, Y2, 'smu w2') + text(30, 22, 'sender', 'tb') + text(30, 172, 'receiver', 'tb');
    S.forEach(function (s) { var x = s[1] + 40, lost = s[0] === 2; o += (lost ? line(x, Y1, x + 38, 92, 'sbad w2') + cross(x + 41, 97, 6) : arrow(x, Y1, x + 74, Y2, 'sa w2')) + box(x - 13, Y1 - 13, 26, 26, lost ? 'bad' : 'a', 5) + text(x, Y1 + 5, s[0], 'tp mid'); });
    [[222, 0], [266, 1], [310, 2]].forEach(function (a) { var x = a[0] + 40; o += arrow(x, Y2, x + 74, Y1, 'sb w2', 'opacity=".85"') + text(x + 6, Y2 + 18, '2?', 'tbad mid'); });
    o += arrow(430, Y1, 504, Y2, 'sa w3') + box(417, Y1 - 13, 26, 26, 'a', 5) + text(430, Y1 + 5, '2', 'tp mid') + text(430, 74, '', 'tx') + arrow(512, Y2, 586, Y1, 'sok w3') + text(520, Y2 + 18, '6, please', 'tok');
    range(5).forEach(function (i) { o += group(box(616 + i * 23, 80, 20, 26, i === 1 ? 'ok' : 'a', 4) + text(626 + i * 23, 98, i + 1, 'tp mid', 'style="font-size:12px"'), 'pop', delay(1 + i * 0.1)); });
    return o + text(672, 126, 'complete', 'tok mid') + text(448, 22, 'again', 'tx');
  };
  SC.webproto = function () {
    var o = '', R = [['HTTP/1.1', 'one after the other', [[['a', 30]], [['b', 24]], [['c', 34]]]], ['HTTP/2', 'mixed on one line', []], ['HTTP/3', 'each on its own', []]];
    R.forEach(function (r, k) { o += text(24, 40 + k * 58, r[0], 'tb') + text(24, 58 + k * 58, r[1], 'tx', 'style="font-size:12px"'); });
    var x = 196; [['a', 150], ['b', 96], ['c', 150]].forEach(function (s) { o += box(x, 26, s[1], 28, s[0], 5) + box(x + s[1] + 3, 26, 18, 28, 'mu', 3); x += s[1] + 25; });
    // on one TCP line a lost piece holds up everything behind it
    range(30).forEach(function (i) { var c = 'abcacbabcbca'[i % 12], stuck = i > 10; o += box(196 + i * 11.4 + (stuck ? 60 : 0), 84, 10, 28, i === 11 ? 'bad' : c, 2, stuck ? 'opacity="' + (i === 11 ? 1 : 0.45) + '"' : ''); }); o += text(352, 103, 'waits', 'tbad mid');
    range(3).forEach(function (r) { range(18).forEach(function (i) { var gap = r === 1 && i > 6; o += box(196 + i * 20 + (gap ? 40 : 0), 140 + r * 12, 18, 9, r === 1 && i === 7 ? 'bad' : 'abc'[r], 2, i > 15 && r !== 1 ? 'opacity=".9"' : ''); }); });
    return o + line(196, 184, 730, 184, 'smu w1') + text(730, 178, 'time', 'tx end') + text(606, 161, 'only one waits', 'tb');
  };
  SC.capture = function () {
    var o = '', R = rnd(5), cl = ['a', 'b', 'c', 'mu3'];
    range(31).forEach(function (i) { o += box(-6 + i * 25, 40 + (i % 2) * 3, 19, 14, cl[Math.floor(R() * 4)], 3, 'opacity=".8"'); });
    o += line(-6, 62, 766, 62, 'smu w2') + dot(380, 48, 30, 'panel', 'opacity=".25"') + dot(380, 48, 30, 'sink w3') + path('M401 70l20 20', 'sink', 'stroke-width="6"');
    o += path('M356 74L90 110M404 74L670 110', 'smu w1 dash');
    [['Ethernet', 14, 'mu3'], ['IP', 20, 'a'], ['TCP', 20, 'b'], ['HTTP', 24, 'c']].reduce(function (x, f) { o += range(f[1]).map(function (k) { return box(x + k * 7.4, 114, 6.2, 34, f[2], 1.5, 'opacity="' + n(0.55 + ((k * 7) % 5) * 0.1) + '"'); }).join('') + text(x + f[1] * 3.7, 170, f[0], 'tb mid'); return x + f[1] * 7.4 + 12; }, 90);
    return o;
  };
  SC.wireshark = function () {
    var o = box(28, 12, 704, 166, 'panel', 9) + box(28, 12, 704, 166, 'smu w2', 9), rows = [['1', 'DNS', 'A shop.example', 'c'], ['2', 'TCP', '[SYN]', 'mu3'], ['3', 'TCP', '[SYN, ACK]', 'mu3'], ['4', 'HTTP', 'POST /login', 'ok'], ['5', 'TCP', '[RST]', 'bad']];
    rows.forEach(function (r, i) { var y = 20 + i * 17.5; o += box(36, y, 688, 16, r[3], 2, 'opacity="' + (i > 2 ? 1 : 0.25) + '"') + [r[0], r[1], r[2]].map(function (s, k) { return text([46, 86, 156][k], y + 12.4, s, i === 3 || i === 4 ? 'tp' : 'tx', 'style="font-size:12px"'); }).join(''); });
    o += line(28, 112, 732, 112, 'smu w1') + line(376, 112, 376, 178, 'smu w1');
    ['▸ Internet Protocol', '▸ Transmission Control', '▾ user=ada&pw=…'].forEach(function (s, i) { o += text(42, 130 + i * 19, s, i === 2 ? 'tbad' : 'tx', 'style="font-size:12px"'); });
    '75 73 65 72 3d 61 64 61 26 70 77 3d 73 33 63 72'.split(' ').forEach(function (h, i) { o += box(388 + i * 21, 122, 19, 18, i > 11 ? 'bad' : 'mu', 2) + text(397.5 + i * 21, 135, h, (i > 11 ? 'tp' : 'tx') + ' mid', 'style="font-size:11px"'); });
    return o + text(388, 164, 'the password, readable by anyone on the way', 'tbad', 'style="font-size:12px"');
  };
  SC.nmap = function () {
    var R = rnd(33), o = '', open = [22, 53, 80, 139, 143], X = function (i) { return 226 + (i % 25) * 20; };
    o += laptop(76, 88, 'a') + waves(118, 88, 6, 'sa w2 pulse', -34, 34, 14);
    range(200).forEach(function (i) { var x = X(i), y = 14 + Math.floor(i / 25) * 19.4, op = [21, 47, 68, 104, 143].indexOf(i) >= 0, filt = i > 150 && R() < 0.6; o += box(x, y, 17.4, 16.6, op ? 'ok' : filt ? 'warn' : 'mu', 3, op ? '' : filt ? 'opacity=".55"' : 'opacity=".9"'); });
    return o + [['open', 'ok'], ['closed', 'mu3'], ['no answer', 'warn']].map(function (l, i) { return box(236 + i * 130, 174, 11, 11, l[1], 2) + text(252 + i * 130, 184, l[0], 'tx'); }).join('') + open.length.toString().slice(0, 0);
  };
  SC.ssh = function () {
    var o = laptop(80, 78, 'a') + server(680, 80, 'a') + text(80, 130, 'your Mac', 'tb mid') + text(680, 130, 'server', 'tb mid');
    o += box(130, 54, 500, 46, 'a', 23, 'opacity=".18"') + box(130, 54, 500, 46, 'sa w2', 23) + ['uptime', 'files', 'port 8080'].map(function (s, i) { return box(190 + i * 140, 65, 110, 24, 'a', 12) + text(245 + i * 140, 81.5, s, 'tp mid'); }).join('');
    o += key(56, 158, 'sb') + text(100, 163, 'stays here', 'tb', 'style="fill:var(--b)"') + lock(628, 154, 'b') + text(646, 165, 'knows its lock', 'tb', 'style="fill:var(--b);font-size:12px"');
    return o + path('M190 150C300 176 470 176 610 160', 'sb w2 dash') + text(396, 156, 'only a signature travels', 'tx mid') + text(380, 36, 'one connection carries them all', 'tx mid');
  };
  SC.vpn = function () {
    var o = laptop(74, 96, 'a') + box(498, 18, 238, 154, 'ok', 12, 'opacity=".12"') + box(498, 18, 238, 154, 'sok w2 dash', 12) + text(618, 40, 'your home', 'tb mid') + server(560, 100, 'ok') + [['nas', 72], ['printer', 108], ['camera', 144]].map(function (d) { return path('M586 100C620 100 620 ' + d[1] + ' 648 ' + d[1], 'sok w2') + box(650, d[1] - 13, 74, 26, 'panel', 6) + box(650, d[1] - 13, 74, 26, 'sok w2', 6) + text(687, d[1] + 4.5, d[0], 'tx mid'); }).join('');
    o += box(118, 78, 410, 40, 'a', 20) + map(4, function (i) { return group(box(150 + i * 92, 88, 62, 20, 'panel', 5, 'opacity=".9"') + box(158 + i * 92, 94, 30, 8, 'a', 3), 'pulse', delay(i * 0.5)); });
    o += [[190, 26, 'café'], [300, 160, 'provider'], [372, 30, 'somebody']].map(function (e) { return path('M' + (e[0] - 22) + ' ' + e[1] + 'q22 -16 44 0q-22 16 -44 0z', 'smu w2') + dot(e[0], e[1], 4, 'mu3') + text(e[0] + 30, e[1] + 4.5, e[2], 'tx'); }).join('');
    return o + text(74, 146, 'anywhere', 'tb mid');
  };
  SC.routing = function () {
    // a real shortest path through a random net of routers
    var R = rnd(64), N = [], E = [], o = '', i, j;
    for (i = 0; i < 26; i++) { var t, k = 0; do { t = [70 + R() * 620, 22 + R() * 146]; k++; } while (k < 900 && N.some(function (q) { return Math.hypot(q[0] - t[0], q[1] - t[1]) < 54; })); N.push(t); }
    N[0] = [40, 95]; N[1] = [720, 95];
    for (i = 0; i < 26; i++) { var near = range(26).filter(function (q) { return q !== i; }).sort(function (p, q) { return Math.hypot(N[p][0] - N[i][0], N[p][1] - N[i][1]) - Math.hypot(N[q][0] - N[i][0], N[q][1] - N[i][1]); }).slice(0, 3); near.forEach(function (q) { if (!E.some(function (e) { return (e[0] === q && e[1] === i) || (e[0] === i && e[1] === q); })) E.push([i, q, Math.hypot(N[q][0] - N[i][0], N[q][1] - N[i][1]) * (0.8 + R() * 0.7)]); }); }
    var D = N.map(function () { return 1e9; }), P = {}, open = range(26); D[0] = 0;
    while (open.length) { open.sort(function (p, q) { return D[p] - D[q]; }); var u = open.shift(); E.forEach(function (e) { [[0, 1], [1, 0]].forEach(function (d) { if (e[d[0]] === u && D[u] + e[2] < D[e[d[1]]]) { D[e[d[1]]] = D[u] + e[2]; P[e[d[1]]] = u; } }); }); }
    var way = [1]; while (P[way[0]] !== undefined) way.unshift(P[way[0]]);
    E.forEach(function (e) { o += line(N[e[0]][0], N[e[0]][1], N[e[1]][0], N[e[1]][1], 'smu', 'stroke-width="' + n(Math.min(3.4, 0.8 + 90 / e[2])) + '"'); });
    o += path(poly(way.map(function (q) { return N[q]; })), 'sa draw', 'stroke-width="5"');
    N.forEach(function (q, i) { var on = way.indexOf(i) >= 0; o += dot(q[0], q[1], on ? 9 : 7, 'panel') + dot(q[0], q[1], on ? 7 : 5, i < 2 ? 'ink' : on ? 'a' : 'mu3'); });
    return o + text(40, 126, 'from', 'tb mid') + text(720, 126, 'to', 'tb mid');
  };
  SC.troubleshoot = function () {
    var S = [['cable or Wi-Fi', 1], ['my own address', 1], ['the router', 1], ['the internet', 1], ['names', 2], ['the service', 0]], o = '';
    S.forEach(function (s, i) { var x = 40 + i * 116, y = 150 - i * 23; o += path('M' + x + ' ' + (y + 18) + 'V' + y + 'H' + (x + 116), 'sink w3') + box(x + 6, y - 30, 104, 24, s[1] === 1 ? 'ok' : s[1] === 2 ? 'bad' : 'mu', 6) + text(x + 58, y - 13.5, s[0], (s[1] ? 'tp' : 'tx') + ' mid', 'style="font-size:11px"') + (s[1] === 1 ? tick(x + 58, y + 22) : s[1] === 2 ? cross(x + 58, y + 20, 6) : text(x + 58, y + 26, 'later', 'tx mid')); });
    return o + text(40, 34, 'from the bottom up, one question per step', 'tx') + text(522, 116 + 0, 'here', 'tbad');
  };
  SC.wifi = function () {
    // the three channels of 2.4 GHz that do not get in each other's way, and one that gets in everybody's
    var o = '', X = function (ch) { return 280 + (ch - 1) * 34; }, hump = function (ch, w, h) { return curve(range(21).map(function (i) { var t = (i - 10) / 10; return [X(ch) + t * w, 150 - h * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(t), 3.2)), 0.8)]; })); };
    o += box(70, 104, 76, 26, 'a', 7) + line(84, 104, 76, 76, 'sa w3') + line(132, 104, 140, 76, 'sa w3') + dot(88, 117, 3, 'panel') + dot(100, 117, 3, 'panel') + waves(108, 78, 4, 'sa w3 pulse', -140, -40, 13) + text(108, 156, 'LabNet', 'tb mid');
    [[1, 'a'], [6, 'b'], [11, 'c']].forEach(function (c) { o += path(hump(c[0], 74, 96) + 'Z', c[1], 'opacity=".28"') + path(hump(c[0], 74, 96), 's' + c[1] + ' w3 draw'); });
    o += path(hump(4, 74, 62), 'sbad w2 dash') + line(210, 151, 730, 151, 'smu w1') + map(13, function (i) { return text(X(i + 1), 170, i + 1, ([1, 6, 11].indexOf(i + 1) >= 0 ? 'tb' : 'tx') + ' mid', 'style="font-size:12px"'); });
    return o + text(365, 34, 'a neighbour on 4', 'tbad mid') + line(367, 42, X(4) - 4, 84, 'sbad w1') + text(X(11), 34, 'channels at 2.4 GHz', 'tx mid');
  };
  SC.ble = function () {
    // channel hopping: from one connection event to the next, five channels further, modulo 37 (as in the capture of the chapter)
    var o = '', X = function (i) { return 40 + i * 17.2; }, ch = 0, hop = 5, adv = [0, 12, 39], pos = [];
    range(40).forEach(function (i) { var a = adv.indexOf(i) >= 0; o += box(X(i), 146, 13.4, a ? 20 : 12, a ? 'b' : 'mu', 3); });
    range(22).forEach(function (e) { ch = (ch + hop) % 37; var rf = ch < 11 ? ch + 1 : ch + 2; pos.push([X(rf) + 6.7, 18 + e * 5.6]); });
    o += path(poly(pos), 'smu w1') + pos.map(function (p, i) { return dot(p[0], p[1], 4.4, 'a pop', delay(i * 0.12)); }).join('');
    return o + text(40, 184, 'three channels to be found on', 'tb', 'style="fill:var(--b)"') + text(728, 184, '37 to talk on, never two in a row', 'ta end');
  };
  SC.lowpower = function () {
    var o = '', M = [[250, 95, 'c', 'gateway'], [360, 44, 'a', ''], [370, 144, 'a', ''], [480, 92, 'a', ''], [590, 46, 'a', ''], [600, 142, 'a', '']], L = [[0, 1], [0, 2], [1, 3], [2, 3], [1, 2], [3, 4], [3, 5], [4, 5], [1, 4], [2, 5]], S = [[420, 18, 1], [310, 172, 2], [540, 14, 4], [674, 40, 4], [684, 116, 5], [660, 174, 5], [440, 172, 2], [300, 26, 1]];
    L.forEach(function (l, i) { o += line(M[l[0]][0], M[l[0]][1], M[l[1]][0], M[l[1]][1], i === 0 || i === 8 ? 'sa w3 flow' : 'smu w2'); });
    S.forEach(function (s) { o += line(s[0], s[1], M[s[2]][0], M[s[2]][1], 'smu w1 dash') + dot(s[0], s[1], 7, 'mu3'); }); M.forEach(function (m) { o += dot(m[0], m[1], 15, 'panel') + dot(m[0], m[1], 12, m[2]); });
    o += path('M646 22h9l-9 10h9M658 14h6l-6 7h6', 'smu w2') + person2(86, 100) + path('M112 95H232', 'sc w2 flow') + text(250, 128, 'gateway', 'tb mid') + path('M400 98h0', 'smu');
    function person2(x, y) { return dot(x, y - 22, 10, 'ink') + path('M' + (x - 18) + ' ' + (y + 14) + 'a18 20 0 0 1 36 0z', 'ink'); }
    return o + text(86, 140, '“light on”', 'tb mid') + text(480, 122, 'always awake', 'ta mid', 'style="font-size:12px"') + text(736, 78, 'asleep', 'tx end', 'style="font-size:12px"');
  };
  SC.lora = function () {
    // eight chirps: each symbol is the same rising tone, started at another height
    var sym = [0, 0, 0, 90, 30, 200, 128, 60], o = '', w = 74, x0 = 126, H = 120, Y = function (v) { return 152 - v / 256 * H; };
    o += box(x0, 30, w * 8, H + 4, 'a', 4, 'opacity=".08"');
    sym.forEach(function (s, i) { var x = x0 + i * w, cut = x + (256 - s) / 256 * w; o += line(x, Y(s), cut, Y(256), 'sa w3') + (s ? line(cut, Y(0), x + w, Y(s), 'sa w3') : '') + line(x, 30, x, 154, 'smu w1 dash') + text(x + w / 2, 172, i < 3 ? '↗' : s, (i < 3 ? 'tx' : 'tb') + ' mid'); });
    o += path('M56 150l12 -84l12 84M60 122h16M58 136h20', 'sb w3') + waves(68, 58, 4, 'sb w2 pulse', -60, 60, 9) + waves(68, 58, 4, 'sb w2 pulse', 120, 240, 9);
    return o + text(x0 + 6, 24, 'frequency', 'tx') + text(x0 + w * 8, 24, 'one symbol: where the tone begins', 'tx end') + text(68, 172, 'sensor', 'tx mid');
  };
  SC.wltest = function () {
    var o = doc(28, 18, 164, 152, 0, 'sa');
    [['whose network?', 1], ['written yes?', 1], ['which channels?', 1], ['until when?', 1]].forEach(function (q, i) { o += box(48, 48 + i * 28, 14, 14, q[1] ? 'ok' : 'smu w2', 3) + (q[1] ? path('M51 ' + (55 + i * 28) + 'l3 4l6 -8', 'spanel w2') : '') + text(70, 59.5 + i * 28, q[0], 'tx', 'style="font-size:12px"'); });
    o += box(280, 116, 70, 24, 'a', 6) + line(292, 116, 286, 90, 'sa w3') + line(338, 116, 344, 90, 'sa w3') + waves(315, 92, 5, 'sa w2 pulse', -150, -30, 13) + text(315, 162, 'yours', 'tok mid') + box(470, 116, 70, 24, 'mu3', 6) + line(482, 116, 476, 90, 'smu w3') + line(528, 116, 534, 90, 'smu w3') + text(505, 162, 'not yours', 'tx mid');
    o += '<ellipse cx="315" cy="104" rx="92" ry="84" class="sok w3 dash"/>' + path('M196 95H222', 'sa w2 flow') + arrow(560, 95, 594, 95, 'smu w2') + doc(604, 24, 124, 140, 10, 'sok') + dot(724, 152, 15, 'panel') + dot(724, 152, 13, 'ok') + path('M718 152l5 5l8 -11', 'spanel w3');
    return o + text(666, 182, 'evidence, then a report', 'tx mid', 'style="font-size:12px"') + text(315, 14, 'inside the line', 'tok mid', 'style="font-size:12px"');
  };

  /* ---------- servers and cloud ---------- */
  SC.servers = function () {
    var o = '', R = rnd(9), S = [['proxy', 300, 'a'], ['app', 460, 'b'], ['database', 620, 'c']];
    range(11).forEach(function (i) { var y = 18 + i * 15; o += dot(40 + R() * 40, y, 5, 'mu3') + path('M' + n(90) + ' ' + y + 'C170 ' + y + ' 180 95 244 95', 'smu w1 flow'); });
    S.forEach(function (s, i) { var x = s[1]; o += (i ? arrow(x - 98, 86, x - 58, 86, 'sink w2') + arrow(x - 58, 106, x - 98, 106, 'smu w2') : '') + box(x - 54, 44, 108, 102, 'panel', 10) + box(x - 54, 44, 108, 102, 's' + s[2] + ' w3', 10) + map(3, function (k) { return box(x - 42, 58 + k * 18, 84, 12, s[2], 3, 'opacity="' + n(0.9 - k * 0.22) + '"') + dot(x + 34, 64 + k * 18, 2.4, 'panel'); }) + text(x, 132, s[0], 'tb mid') + text(x, 170, [':443', ':8000', ':5432'][i], 'tx mid'); });
    return o + lock(300, 22, 'ok') + path('M236 14V176', 'sink w3') + text(228, 184, 'the internet', 'tx end') + text(690, 100, 'disk', 'tx') + text(460, 32, '127.0.0.1 only', 'tx mid');
  };
  SC['os-internals'] = function () {
    var R = rnd(18), o = '', P = ['a', 'b', 'c', 'ok'], k = 0, x;
    P.forEach(function (c, i) { o += box(34 + i * 112, 14, 98, 40, c, 7) + text(83 + i * 112, 39, ['browser', 'music', 'editor', 'backup'][i], 'tp mid') + path('M' + (83 + i * 112) + ' 54V74', 's' + c + ' w2'); });
    o += box(20, 76, 460, 34, 'ink', 6) + text(250, 97, 'the kernel: one door for every request', '', 'text-anchor="middle" style="fill:var(--panel)"') + map(3, function (i) { return path('M' + (110 + i * 140) + ' 110V128', 'smu w2') + box(60 + i * 140, 128, 100, 28, 'mu', 6) + text(110 + i * 140, 146.5, ['processor', 'memory', 'disk, network'][i], 'tx mid', 'style="font-size:12px"'); });
    // who has the processor: slices of a few milliseconds
    range(4).forEach(function (r) { o += line(516, 34 + r * 32, 736, 34 + r * 32, 'smu w1'); }); x = 516; while (x < 728) { var w = 4 + R() * 12, r = k % 5 === 4 ? 3 : Math.floor(R() * 3.4); o += box(x, 24 + r * 32, w, 20, P[r], 2); x += w + 1; k++; }
    return o + text(626, 162, 'one at a time, too quick to notice', 'tx mid', 'style="font-size:12px"') + path('M20 118H480', 'smu w1', 'opacity="0.01"');
  };
  SC.cloud = function () {
    var L = ['data', 'program', 'runtime', 'system', 'machine', 'building'], C = [['your own', 6], ['a rented machine', 4], ['a platform', 2], ['a finished service', 1]], o = '';
    C.forEach(function (c, i) { var x = 128 + i * 156; L.forEach(function (l, r) { var mine = r < c[1]; o += box(x, 18 + r * 23, 138, 20, mine ? 'a' : 'b', 4, 'opacity="' + (mine ? 0.92 : 0.38) + '"') + (mine ? '' : text(x + 69, 32 + r * 23, 'provider', 'tb mid', 'style="font-size:11px"')); }); o += text(x + 69, 174, c[0], 'tb mid', 'style="font-size:12px"'); });
    return o + L.map(function (l, r) { return text(116, 32.5 + r * 23, l, 'tx end', 'style="font-size:12px"'); }).join('') + map(5, function (r) { return text(197, 32 + r * 23, r === 0 ? 'you' : '', 'tp mid', 'style="font-size:11px"'); }) + [1, 2, 3].map(function (i) { return text(197 + i * 156, 32, 'you', 'tp mid', 'style="font-size:11px"'); }).join('');
  };
  SC.aws = function () {
    // one account, two Regions: the visit names us-east-1, so the rooms of eu-west-1 stay off this visit
    var o = box(16, 12, 728, 150, 'smu w2', 12) + text(32, 32, 'one account', 'tb');
    o += box(36, 44, 328, 104, 'panel', 10) + box(36, 44, 328, 104, 'sa w3', 10) + box(36, 44, 328, 28, 'a', 10);
    o += text(200, 64, 'us-east-1', 'tp mid') + box(52, 84, 140, 36, 'mu', 6) + text(122, 107, 'bucket', 'tb mid');
    o += box(208, 84, 140, 36, 'mu', 6) + text(278, 107, 'instance', 'tb mid') + text(200, 138, 'this visit', 'ta mid', 'style="font-size:12px"');
    o += box(396, 44, 328, 104, 'mu', 10) + box(396, 44, 328, 104, 'smu w2 dash', 10);
    o += text(560, 78, 'eu-west-1', 'tb mid') + text(560, 104, 'its rooms stay here', 'tx mid', 'style="font-size:12px"') + text(560, 128, 'not on this visit', 'tx mid', 'style="font-size:12px"');
    return o + text(380, 180, 'a visit names one Region', 'tx mid', 'style="font-size:12px"');
  };
  SC.gcp = function () {
    // organisation, folder and project: the work and the bill sit in the project
    var o = box(16, 16, 728, 150, 'smu w2', 12) + text(36, 40, 'organisation', 'tb');
    o += box(36, 52, 420, 96, 'panel', 10) + box(36, 52, 420, 96, 'sa w2', 10) + text(56, 74, 'folder', 'tb');
    o += box(56, 86, 180, 46, 'a', 8) + text(146, 114, 'project', 'tp mid');
    o += box(252, 86, 180, 46, 'mu', 8) + text(342, 114, 'another project', 'tb mid');
    o += box(480, 52, 240, 96, 'ok', 10) + text(600, 88, 'the bill sits', 'tp mid') + text(600, 116, 'in the project', 'tp mid');
    return o + text(380, 186, 'the company, the department and the room', 'tx mid', 'style="font-size:12px"');
  };
  SC.cloudflare = function () {
    // a proxied name reaches Cloudflare first; a DNS-only name goes straight to the origin
    var o = box(16, 10, 728, 76, 'panel', 10) + box(16, 10, 728, 76, 'sa w2', 10) + text(32, 31, 'proxied name', 'tb');
    o += box(32, 42, 120, 34, 'a', 6) + box(32, 42, 120, 34, 'sink w2', 6) + text(92, 64, 'visitor', 'tp mid');
    o += arrow(156, 59, 212, 59, 'sa w3');
    o += box(218, 42, 140, 34, 'ok', 6) + box(218, 42, 140, 34, 'sink w2', 6) + text(288, 64, 'Cloudflare', 'tp mid');
    o += arrow(362, 59, 418, 59, 'sok w3');
    o += box(424, 42, 120, 34, 'panel', 6) + box(424, 42, 120, 34, 'smu3 w2', 6) + text(484, 64, 'origin', 'tb mid');
    o += text(646, 64, 'Cloudflare first', 'ta mid', 'style="font-size:12px"');
    o += box(16, 96, 728, 68, 'panel', 10) + box(16, 96, 728, 68, 'smu3 w2', 10) + text(32, 117, 'DNS-only name', 'tb');
    o += box(32, 126, 120, 28, 'panel', 6) + box(32, 126, 120, 28, 'smu3 w2', 6) + text(92, 145, 'visitor', 'tb mid');
    o += arrow(156, 140, 418, 140, 'sink w3') + text(287, 132, 'straight to origin', 'tx mid', 'style="font-size:12px"');
    o += box(424, 126, 120, 28, 'mu', 6) + box(424, 126, 120, 28, 'smu3 w2', 6) + text(484, 145, 'origin', 'tb mid');
    o += text(646, 145, 'origin address', 'tx mid', 'style="font-size:12px"');
    return o + text(380, 182, 'two names, two paths', 'tx mid', 'style="font-size:12px"');
  };
  SC.foundry = function () {
    // resource, project and catalogue: the shelf sits inside the project
    var o = box(16, 16, 728, 150, 'smu w2', 12) + text(36, 40, 'Foundry resource', 'tb');
    o += box(36, 52, 460, 96, 'panel', 10) + box(36, 52, 460, 96, 'sa w2', 10) + text(56, 74, 'project', 'tb');
    o += box(56, 86, 200, 46, 'a', 8) + text(156, 114, 'catalogue shelf', 'tp mid');
    o += box(272, 86, 200, 46, 'ok', 8) + text(372, 114, 'deployment', 'tp mid');
    o += box(520, 52, 200, 96, 'mu', 10) + text(620, 90, 'formerly', 'tb mid') + text(620, 116, 'Azure AI Foundry', 'tx mid', 'style="font-size:12px"');
    return o + text(380, 186, 'the shelf inside the project', 'tx mid', 'style="font-size:12px"');
  };
  SC.terraform = function () {
    var o = doc(30, 22, 150, 140, 0, 'sa'), L = ['network "lab" {}', 'server "web" {', '  count = 3', '}', 'disk "data" {}'];
    L.forEach(function (l, i) { o += text(42, 52 + i * 22, l, i === 2 ? 'tb' : 'tx', 'xml:space="preserve" style="font-size:11.5px"'); });
    o += text(105, 182, 'what should be', 'tb mid') + arrow(192, 92, 238, 92, 'sa w2 flow') + box(248, 34, 220, 116, 'ink', 9);
    [['  network.lab', 'panel'], ['+ server.web[2]', 'on-ok'], ['~ server.web[0]', 'on-warn'], ['- disk.old', 'on-bad']].forEach(function (l, i) { o += text(264, 62 + i * 23, l[0], '', 'xml:space="preserve" style="fill:var(--' + l[1] + ')"'); });
    o += text(358, 182, 'the plan: read it first', 'tb mid') + arrow(478, 92, 522, 92, 'sa w2 flow') + box(532, 26, 200, 130, 'smu w2 dash', 10) + box(546, 40, 172, 20, 'a', 5, 'opacity=".5"') + map(3, function (i) { return box(546 + i * 60, 72, 52, 34, i === 2 ? 'ok pop' : i ? 'a' : 'warn', 6, i === 2 ? delay(1) : ''); }) + box(546, 120, 52, 24, 'b', 5) + box(606, 120, 52, 24, 'bad', 5, 'opacity=".25"') + cross(632, 132, 6);
    return o + text(632, 182, 'what is', 'tb mid');
  };
  SC.distributed = function () {
    var o = '', N = [[150, 46], [250, 140], [330, 52], [560, 60], [640, 140]], up = [0, 1, 2];
    [[0, 1], [0, 2], [1, 2]].forEach(function (e) { o += line(N[e[0]][0], N[e[0]][1], N[e[1]][0], N[e[1]][1], 'sok w3 flow'); }); o += line(N[3][0], N[3][1], N[4][0], N[4][1], 'smu w2');
    o += path('M452 8C432 50 474 80 446 118C432 140 462 160 448 184', 'sbad w3') + line(330, 52, 560, 60, 'sbad w2 dash', 'opacity=".5"') + line(250, 140, 640, 140, 'sbad w2 dash', 'opacity=".5"');
    N.forEach(function (p, i) { var ok = up.indexOf(i) >= 0; o += dot(p[0], p[1], 26, 'panel') + dot(p[0], p[1], 23, i === 0 ? 'a' : ok ? 'ok' : 'mu3') + text(p[0], p[1] + 5, ok ? '7' : '6', (ok ? 'tp' : 'tb') + ' mid', 'style="font-size:16px"'); });
    return o + text(150, 16, 'leader', 'ta mid') + text(76, 110, '3 of 5:', 'tok mid') + text(76, 128, 'decided', 'tok mid') + text(690, 66, '2 of 5:', 'tx') + text(690, 84, 'wait', 'tx') + text(464, 20, 'a cut cable', 'tbad');
  };
  SC.reliability = function () {
    // how long requests take: most are quick, the tail is what people remember
    var R = rnd(70), B = range(64).map(function () { return 0; }), o = '', i; for (i = 0; i < 2600; i++) { var v = Math.exp(gauss(R) * 0.42 + 2.35) + (R() < 0.03 ? 18 + R() * 34 : 0); B[Math.min(63, Math.floor(v))]++; }
    var m = Math.max.apply(0, B), cum = 0, p50 = 0, p99 = 0; B.forEach(function (c, i) { cum += c; if (!p50 && cum >= 1300) p50 = i; if (!p99 && cum >= 2574) p99 = i; });
    B.forEach(function (c, i) { o += box(40 + i * 7.2, 146 - Math.max(c ? 2 : 0, c / m * 116), 6, Math.max(c ? 2 : 0, c / m * 116), i >= p99 ? 'bad' : 'a', 1.5, 'opacity=".88"'); });
    [[p50, 'half are faster', 'a', 24], [p99, '1 in 100 waits longer', 'bad', 74]].forEach(function (q) { var x = 43 + q[0] * 7.2; o += line(x, q[3] + 6, x, 146, 's' + q[2] + ' w2 dash') + text(q[2] === 'a' ? x + 6 : x - 6, q[3] + 8, q[1], q[2] === 'a' ? 'ta' : 'tbad end'); });
    o += line(36, 147, 504, 147, 'smu w1') + text(270, 172, 'time per request', 'tx mid');
    // the error budget of a month
    range(30).forEach(function (d) { var left = d < 9 ? 100 - d * 1.4 : d < 12 ? 87 - (d - 8) * 13 : 48 - (d - 11) * 0.7; o += box(536 + d * 6.6, 146 - left * 1.02, 5.2, left * 1.02, left < 60 ? 'warn' : 'ok', 1, 'opacity=".85"'); });
    return o + line(532, 147, 736, 147, 'smu w1') + text(634, 172, 'what is left of the budget', 'tx mid') + text(640, 32, 'one bad evening', 'tx mid');
  };
  SC.containers = function () {
    var o = '', C = [['shop', 'a', 96], ['blog', 'b', 280], ['mail', 'c', 464]];
    C.forEach(function (c, i) { var x = c[2]; o += box(x - 72, 14, 144, 98, 'panel', 9) + box(x - 72, 14, 144, 98, 's' + c[1] + ' w3', 9) + box(x - 60, 24, 120, 22, c[1], 5) + text(x, 39.5, c[0], 'tp mid') + text(x, 62, 'process 1', 'tx mid', 'style="font-size:11px"') + box(x - 60, 72, 120, 12, 'mu3', 3) + box(x - 60, 88, 120, 12, 'mu', 3); });
    o += path('M34 80C10 100 20 122 40 126M546 80C570 100 560 122 540 126', 'smu w2') + box(24, 120, 512, 20, 'mu3', 4) + text(280, 134.5, 'layers they share, stored once', 'tb mid', 'style="font-size:12px"') + box(24, 146, 512, 30, 'ink', 5) + text(280, 166, 'one kernel', '', 'text-anchor="middle" style="fill:var(--panel)"');
    // and many of them, looked after by somebody else
    range(20).forEach(function (i) { var x = 590 + (i % 5) * 29, y = 28 + Math.floor(i / 5) * 29, dead = i === 12; o += dead ? box(x, y, 24, 24, 'sbad w2 dash', 5) : box(x, y, 24, 24, ['a', 'b', 'c'][(i * 5) % 3], 5, 'opacity=".85"'); });
    return o + box(590 + 58, 146, 24, 24, 'ok pop', 5, delay(1.2)) + path('M664 122C684 132 676 140 672 146', 'sok w2') + text(684, 164, 'replaced', 'tok', 'style="font-size:12px"');
  };
  SC.docker = function () {
    // a tag can move; the digest names the bytes; process 1 still has to handle the stop
    var o = '';
    o += box(18, 18, 168, 52, 'panel', 8) + box(18, 18, 168, 52, 'sa w2', 8) + text(102, 40, 'python:3.13-slim', 'tb mid', 'style="font-size:12px"') + text(102, 58, 'a tag', 'tx mid', 'style="font-size:12px"');
    o += arrow(196, 44, 248, 44, 'sa w2 flow') + box(258, 18, 168, 52, 'a', 8) + text(342, 40, 'these bytes now', 'tp mid', 'style="font-size:12px"') + text(342, 58, 'can move', 'tp mid', 'style="font-size:12px"');
    o += box(18, 86, 168, 52, 'panel', 8) + box(18, 86, 168, 52, 'sok w2', 8) + text(102, 108, 'sha256:8ecf…', 'tb mid', 'style="font-size:12px"') + text(102, 126, 'a digest', 'tx mid', 'style="font-size:12px"');
    o += arrow(196, 112, 248, 112, 'sok w2') + box(258, 86, 168, 52, 'panel', 8) + box(258, 86, 168, 52, 'sok w2', 8) + text(342, 108, 'these bytes', 'tb mid', 'style="font-size:12px"') + text(342, 126, 'stay named', 'tx mid', 'style="font-size:12px"');
    o += box(460, 18, 282, 148, 'panel', 10) + box(460, 18, 282, 148, 'sink w2', 10);
    o += text(601, 42, 'docker stop', 'tb mid') + text(601, 62, 'SIGTERM to process 1', 'tx mid', 'style="font-size:12px"');
    o += box(478, 76, 118, 52, 'bad', 7) + text(537, 98, 'no handler', 'tp mid', 'style="font-size:12px"') + text(537, 116, 'waits 10 s', 'tp mid', 'style="font-size:12px"');
    o += box(608, 76, 116, 52, 'ok', 7) + text(666, 98, 'handler', 'tp mid', 'style="font-size:12px"') + text(666, 116, 'stops', 'tp mid', 'style="font-size:12px"');
    o += text(601, 152, 'exec form is not enough', 'tx mid', 'style="font-size:12px"');
    return o + text(222, 168, 'the name is not the bytes', 'tx mid', 'style="font-size:12px"');
  };
})();
