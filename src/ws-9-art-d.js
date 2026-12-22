/* Opening pictures, part 4: the projects. The numbers are those of the projects themselves: the twelve frames of P03, the 159 failed
   logins of P10, the 1,244 connections of B11. The kit is in ws-9-art-a.js. */
(function () {
  'use strict';
  var A = window.__art; if (!A) return;
  var SC = A.SC, n = A.n, rnd = A.rnd, range = A.range, map = A.map, dot = A.dot, box = A.box, line = A.line, path = A.path, text = A.text, group = A.group, poly = A.poly, curve = A.curve, arrow = A.arrow, delay = A.delay;
  function cross(x, y, r, cls) { return path('M' + n(x - r) + ' ' + n(y - r) + 'L' + n(x + r) + ' ' + n(y + r) + 'M' + n(x + r) + ' ' + n(y - r) + 'L' + n(x - r) + ' ' + n(y + r), cls || 'sbad w3'); }
  function tick(x, y, cls) { return path('M' + n(x - 7) + ' ' + n(y) + 'l5 6l10 -13', cls || 'sok w3'); }
  function lock(x, y, cls) { return path('M' + (x - 6) + ' ' + y + 'v-6a6 6 0 0 1 12 0v6', 's' + cls + ' w2') + box(x - 9, y, 18, 14, cls, 3); }
  function doc(x, y, w, h, k, cls) { return path('M' + x + ' ' + y + 'h' + (w - 10) + 'l10 10v' + (h - 10) + 'h-' + w + 'z', 'panel') + path('M' + x + ' ' + y + 'h' + (w - 10) + 'l10 10v' + (h - 10) + 'h-' + w + 'zM' + (x + w - 10) + ' ' + y + 'v10h10', (cls || 'smu') + ' w2') + map(k, function (i) { return box(x + 8, y + 17 + i * 10, w - 16 - (i * 17) % 19, 4.5, 'mu', 2.2); }); }
  function laptop(x, y, cls) { return box(x - 30, y - 22, 60, 38, cls, 4) + box(x - 25, y - 17, 50, 28, 'panel', 2) + path('M' + (x - 38) + ' ' + (y + 20) + 'h76l-5 6h-66z', cls); }

  /* ---------- Field Projects ---------- */
  SC['itp-intro'] = function () {
    var S = [['question', 96], ['collect', 236], ['inspect', 376], ['explain', 516], ['report', 656]], o = path('M656 118C656 176 96 176 96 118', 'smu w2 dash') + path('M89 128l7 -10l7 10', 'smu w2');
    S.forEach(function (s, i) { var x = s[1]; if (i) o += arrow(x - 104, 78, x - 38, 78, 'sa w2 flow'); o += dot(x, 78, 32, i % 4 ? 'mu' : 'a') + text(x, 28, s[0], 'tb mid'); });
    o += text(96, 88, '?', 'tp mid', 'style="font-size:28px"') + text(236, 86, '#9f3c', 'tb mid') + dot(372, 74, 11, 'sink w3') + path('M380 82l12 12', 'sink w3') + map(3, function (i) { return box(498, 64 + i * 11, 36 - i * 8, 5, 'mu3', 2.5); }) + dot(490, 66.5, 2.4, 'mu3') + dot(490, 77.5, 2.4, 'mu3') + dot(490, 88.5, 2.4, 'mu3');
    return o + path('M642 60h20l8 8v28h-28z', 'panel') + map(3, function (i) { return box(647, 72 + i * 7, 17 - i * 4, 3, 'a', 1.5); }) + text(376, 178, 'and with every answer the next question', 'tx mid');
  };

  SC['itp-magic'] = function () {
    var F = [['invoice.jpg', 'PDF', '25 50 44 46'], ['notes.txt', 'ZIP', '50 4B 03 04'], ['backup.tar', 'gzip', '1F 8B 08'], ['voice-memo.m4a', 'WAV', '52 49 46 46'], ['holiday.png', 'PNG + ZIP', '89 50 4E 47']], o = '';
    o += box(20, 74, 58, 42, 'ink', 7) + box(78, 82, 22, 26, 'mu3', 2) + box(84, 87, 5, 5, 'panel', 1) + box(84, 98, 5, 5, 'panel', 1);
    F.forEach(function (f, i) { var x = 128 + i * 125; o += box(x, 24, 114, 142, 'panel', 9) + box(x, 24, 114, 142, 'smu w2', 9) + box(x + 5, 34, 104, 26, 'mu', 5) + text(x + 57, 51, f[0], 'tx mid', 'style="font-size:11px"') + text(x + 57, 82, i === 4 ? '+' : '≠', 'tbad mid', 'style="font-size:17px"') + box(x + 9, 92, 96, 34, 'a', 5) + text(x + 57, 114, f[1], 'tp mid', 'style="font-size:15px"') + text(x + 57, 149, f[2], 'tx mid', 'style="font-size:12px"'); });
    return o;
  };

  SC['itp-cert'] = function () {
    var C = [['healthy', ''], ['a gap', 'gap'], ['expired', 'old'], ['too early', 'new'], ['wrong name', 'name'], ['alone', 'self']], o = '';
    C.forEach(function (c, i) {
      var x = 72 + i * 123, bad = !!c[1], y = [30, 82, 134], cls = bad ? 'mu3' : 'a';
      if (c[1] !== 'self') { o += c[1] === 'gap' ? line(x, 46, x, 118, 'sbad w2 dash') : line(x, 46, x, 118, bad ? 'smu w3' : 'sa w3'); o += box(x - 30, y[0] - 14, 60, 28, cls, 5); if (c[1] !== 'gap') o += box(x - 30, y[1] - 14, 60, 28, cls, 5, 'opacity=".8"'); else o += box(x - 30, y[1] - 14, 60, 28, 'sbad w2 dash', 5); }
      var wide = c[1] === 'name' ? 42 : 34; o += box(x - wide, y[2] - 16, wide * 2, 32, c[1] === 'gap' || !bad ? cls : 'bad', 5, c[1] === 'gap' ? '' : 'opacity=".92"');
      if (c[1] === 'old' || c[1] === 'new') o += dot(x, y[2], 10, 'panel') + path('M' + x + ' ' + (y[2] - 6) + 'v6l' + (c[1] === 'old' ? 5 : -5) + ' 3', 'sbad w2');
      if (c[1] === 'name') o += text(x, y[2] + 5, 'mail ≠ www', 'tp mid', 'style="font-size:11px"');
      if (c[1] === 'self') o += path('M' + (x + 34) + ' ' + (y[2] + 4) + 'c26 6 26 -46 -12 -34', 'sbad w2') + path('M' + (x + 28) + ' ' + (y[2] - 22) + 'l-8 -2l5 -7', 'sbad w2');
      o += (bad ? cross(x, 166, 5) : tick(x, 166)) + text(x, 187, c[0], (bad ? 'tx' : 'tb') + ' mid');
    });
    return o;
  };

  SC['itp-pcap'] = function () {
    // the twelve frames at their real times, in milliseconds
    var T = [[0, 1, 0], [12.418, 0, 1], [13.1, 1, 2], [41.873, 2, 1], [41.99, 1, 2], [42.21, 1, 2], [70.551, 2, 1], [71.402, 2, 1], [71.52, 1, 2], [72.001, 1, 2], [99.87, 2, 1], [99.95, 1, 2]], Y = [30, 82, 140], X = function (t) { return 118 + t * 5.95; }, o = '';
    [['resolver', 0], ['your Mac', 1], ['shop', 2]].forEach(function (l) { o += line(100, Y[l[1]], 742, Y[l[1]], 'smu w2') + text(92, Y[l[1]] + 4.5, l[0], 'tb end'); });
    // a frame is written down on the Mac: what it sends leaves then, what it receives has been on its way
    T.forEach(function (f, i) { var out = f[1] === 1, y1 = Y[f[1]], y2 = Y[f[2]], way = Y[0] === y1 || Y[0] === y2 ? 5.5 : 13.4, a = out ? X(f[0]) : X(f[0] - way), b = out ? X(f[0] + way) : X(f[0]), c = Math.min(b, 742); o += arrow(a, y1, c, b > 742 ? y1 + (y2 - y1) * (c - a) / (b - a) : y2, (i < 2 ? 'sb' : i === 5 || i === 7 ? 'sa' : 'sink') + (i === 5 || i === 7 ? ' w3' : ' w2'), i < 2 || i === 5 || i === 7 ? '' : 'opacity=".5"'); });
    o += map(6, function (i) { return line(X(i * 20), 164, X(i * 20), 169, 'smu w1') + text(X(i * 20), 183, i * 20 + (i ? '' : ' ms'), 'tx mid'); }) + line(X(0), 164, 742, 164, 'smu w1');
    return o + text(X(26), 74, 'one round trip', 'tx mid') + line(X(13.1), 88, X(41.873), 88, 'sb w3');
  };

  SC['itp-binary'] = function () {
    // entropy along the two files: hello-linux and hello.exe
    var E = ['2.2 1.1 2.1 1.4 .9 .4 1 1.4 1.2 1.2 0 2.6 3 0 2.4 1.6 1.9 4 4 4.2 3.8 1.1 1.2 .2 4.1 3.6 3.6 3.2 0 0 .6 1.3 .5 1.4 .5 .7 1.3 .2 1.3 .7 1 1.2 .7 .7 .7 .9 .5 .5', '3.7 2.3 .3 1.6 1.6 0 0 0 1.5 1.4 0 0 0 1.1 2.6 5 3.7 1 0 0 0 1 6.6 6.5 6.4 6.5 6.3 6.3 6.6 6.5 6.5 6.5 6.4 6.5 6.4 6.4 6.5 6.5 6.5 6.6 6.4 6.4 6.3 6.4 6.6 6.5 6.5 6.5'], o = '';
    E.forEach(function (s, k) { var x0 = 34 + k * 366, v = s.split(' ').map(Number); v.forEach(function (e, i) { var hot = k && i >= 22, h = e * 17 + 2; o += box(x0 + i * 6.9, 146 - h, 5.9, h, hot ? 'bad' : 'a', 1.5, 'opacity="' + (hot ? 0.9 : 0.8) + '"'); }); o += line(x0 - 4, 148, x0 + 332, 148, 'smu w1') + text(x0, 168, k ? 'hello.exe' : 'hello-linux', 'tb'); });
    return o + text(642, 26, '.packed: noise that may run', 'tbad mid') + text(144, 62, 'code', 'tx mid') + path('M144 68v8', 'smu w2') + text(730, 168, 'bits of surprise per byte', 'tx end');
  };

  SC['itp-decode'] = function () {
    var S = [['Base64', 'H4sIAAAAAAAC', 176, 'a', 1], ['gzip', '1F 8B 08 00', 150, 'a', 0.72], ['XOR 5A', '21 78 39 35', 124, 'b', 0.9], ['JSON', '{"collect":', 110, 'ok', 1]], x = 24, o = '';
    S.forEach(function (s, i) { var w = 158, h = s[2], y = 95 - h / 2; o += group(box(x, y, w, h, 'panel', 10) + box(x, y, w, h, s[3], 10, 'opacity=".16"') + box(x, y, w, h, 's' + s[3] + ' w2', 10) + text(x + w / 2, 72, s[0], 'tb mid') + text(x + w / 2, 104, s[1], 'tx mid', 'style="font-size:14px"') + (i < 3 ? map(3, function (k) { return line(x + 22, 120 + k * 9, x + w - 22 - (k * 31) % 50, 120 + k * 9, 'smu w2', 'opacity=".7"'); }) : text(x + w / 2, 124, 'evil.test', 'tbad mid')), 'pop', delay(i * 0.3)); if (i < 3) o += arrow(x + w + 5, 95, x + w + 26, 95, 'sink w2'); x += w + 31; });
    return o;
  };

  SC['itp-inventory'] = function () {
    var cx = 250, cy = 95, o = '', Z = [[236, 'mu', 'the internet'], [150, 'b', 'your network'], [66, 'a', 'this Mac']], P = [['5432', -44, 4, 'ok'], ['631', 0, -18, 'ok'], ['3000', -4, 26, 'ok'], ['22', -104, -30, 'ink'], ['5000', 84, 26, 'warn'], ['8000', 76, -36, 'bad']];
    Z.forEach(function (z, i) { o += '<ellipse cx="' + cx + '" cy="' + cy + '" rx="' + z[0] + '" ry="' + [92, 66, 38][i] + '" class="panel"/><ellipse cx="' + cx + '" cy="' + cy + '" rx="' + z[0] + '" ry="' + [92, 66, 38][i] + '" class="' + z[1] + '" opacity="' + [0.45, 0.16, 0.22][i] + '"/><ellipse cx="' + cx + '" cy="' + cy + '" rx="' + z[0] + '" ry="' + [92, 66, 38][i] + '" class="' + ['smu', 'sb', 'sa'][i] + ' w2"/>'; });
    P.forEach(function (p) { o += dot(cx + p[1], cy + p[2], 7, p[3]) + text(cx + p[1] + 12, cy + p[2] + 4.5, p[0], p[3] === 'bad' ? 'tbad' : 'tb'); });
    o += path('M334 54C400 26 440 50 506 50', 'sbad w2 dash') + box(508, 28, 226, 46, 'panel', 8) + box(508, 28, 226, 46, 'sbad w2', 8) + text(522, 48, 'python3 -m http.server', 'tb') + text(522, 65, 'open to the whole café', 'tbad');
    return o + ['this Mac only', 'your network', 'the internet'].map(function (s, i) { return dot(520, 102 + i * 26, 7, ['a', 'b', 'mu3'][i]) + text(536, 106.5 + i * 26, s, 'tx'); }).join('');
  };

  SC['itp-tunnels'] = function () {
    var o = box(360, 10, 380, 170, 'mu', 14, 'opacity=".55"') + line(360, 10, 360, 180, 'sink w3') + box(352, 78, 16, 34, 'panel', 0) + laptop(74, 88, 'a') + text(74, 140, 'your Mac', 'tb mid') + text(74, 158, '127.0.0.1:8088', 'tx mid');
    o += box(118, 74, 336, 28, 'a', 14, 'opacity=".22"') + box(118, 74, 336, 28, 'sa w2', 14) + path('M478 88C530 88 530 48 584 48', 'sa w3 flow') + path('M478 88C530 88 530 138 584 138', 'sb w3 flow') + line(128, 88, 446, 88, 'sa w2 flow');
    [[466, 88, 'bastion', 'ink'], [634, 48, 'web page', 'a'], [634, 138, 'desktop', 'b']].forEach(function (h, i) { o += box(h[0] - 14 - (i ? 34 : 0), h[1] - 17, i ? 100 : 28, 34, h[3], 6) + (i ? text(h[0] + 2, h[1] + 5, h[2], 'tp mid') : ''); });
    return o + text(466, 126, 'bastion', 'tb mid') + text(466, 143, 'relays, reads nothing', 'tx mid', 'style="font-size:11px"') + text(236, 62, 'SSH', 'ta mid') + text(376, 30, 'a network you cannot reach', 'tx');
  };

  SC['itp-api'] = function () {
    var o = doc(24, 44, 106, 100, 7, 'sa') + text(77, 164, 'your script', 'tb mid'), L = ['file 0600', 'grant', 'command list', 'expires', 'per host'];
    L.forEach(function (s, i) { var x = 208 + i * 78; o += path('M' + (x - 34) + ' 24V166', 'smu w3') + lock(x - 34, 92, i === 4 ? 'warn' : 'ok') + text(x - 34, i % 2 ? 184 : 18, s, 'tx mid', 'style="font-size:12px"'); });
    o += path('M134 92H560', 'sa w2 flow', 'opacity=".55"') + box(566, 34, 170, 120, 'ink', 9) + map(3, function (i) { return dot(582 + i * 13, 48, 3.6, ['bad', 'warn', 'ok'][i]); }) + [['{"cmd":"ping"}', 74], ['{"ok":true}', 94], ['{"event":…}', 114]].map(function (t) { return text(582, t[1], t[0], '', 'style="fill:var(--panel)"'); }).join('') + box(582, 126, 9, 14, 'panel pulse', 1);
    return o;
  };

  SC['itp-extract'] = function () {
    var R = rnd(12), o = box(24, 16, 226, 150, 'panel', 9) + box(24, 16, 226, 150, 'smu w2', 9) + line(24, 34, 250, 34, 'smu w2') + map(3, function (i) { return dot(36 + i * 11, 25, 3, 'mu3'); });
    range(12).forEach(function (i) { var x = 34 + (i % 6) * 36, y = 42 + Math.floor(i / 6) * 60; o += box(x, y, 28, 34, ['a', 'b', 'mu3'][Math.floor(R() * 3)], 2, 'opacity="' + n(0.5 + R() * 0.5) + '"') + box(x, y + 39, 22, 4, 'mu', 2) + box(x, y + 46, 14, 5, i === 4 || i === 9 ? 'bad' : 'ok', 2); });
    o += arrow(264, 80, 316, 80, 'sa w2 flow');
    range(7).forEach(function (i) { var y = 18 + i * 17; range(4).forEach(function (c) { o += box([332, 516, 588, 660][c], y, [178, 66, 66, 76][c], 14, i ? c === 3 && (i === 3 || i === 5) ? 'bad' : 'mu' : 'a', 2, i ? c === 3 && (i === 3 || i === 5) ? 'opacity=".6"' : '' : ''); }); if (i) o += box(338, y + 5, 90 + (i * 47) % 70, 4, 'mu3', 2); });
    o += map(18, function (i) { return line(336 + i * 23.3, 154, 336 + i * 23.3, 166, 'sa w2 pop', delay(i * 0.2)); }) + line(332, 166, 736, 166, 'smu w1');
    return o + text(534, 184, '18 pages, one a second', 'tx mid');
  };

  SC['itp-triage'] = function () {
    // failed logins from one address in steps of 15 seconds, then the one that worked
    var B = [2, 4, 2, 4, 6, 3, 3, 4, 5, 3, 3, 3, 5, 2, 4, 3, 1, 7, 6, 3, 5, 4, 6, 3, 5, 3, 4, 6, 2, 4, 3, 4, 3, 2, 6, 4, 5, 3, 3, 5, 1, 3], X = function (s) { return 40 + s * 0.79; }, o = '';
    B.forEach(function (c, i) { range(c).forEach(function (k) { o += dot(X(i * 15 + 7), 140 - k * 12, 4, 'mu3'); }); });
    o += box(X(495), 34, X(819) - X(495), 112, 'bad', 0, 'opacity=".12"') + line(X(495), 28, X(495), 146, 'sbad w3') + dot(X(495), 28, 7, 'bad') + text(X(495) + 14, 27, 'accepted: deploy', 'tbad') + line(X(819), 34, X(819), 146, 'sbad w2 dash');
    o += line(36, 148, 736, 148, 'smu w1') + [['01:58', 0], ['02:02', 240], ['02:06', 480], ['02:10', 720]].map(function (t) { return line(X(t[1]), 148, X(t[1]), 153, 'smu w1') + text(X(t[1]), 168, t[0], 'tx mid'); }).join('');
    return o + text(40, 27, '159 guesses', 'tb') + text(X(735), 88, 'inside', 'tbad mid') + text(X(735), 106, '5 min 24 s', 'tx mid');
  };

  SC['itp-site'] = function () {
    var o = '', Y = [40, 92, 144], X = function (m) { return 170 + m * 4.4; };
    [['deploy.log', '…Z'], ['web.log', '+01:00'], ['ftp.log', 'no zone']].forEach(function (l, i) { o += line(150, Y[i], 736, Y[i], 'smu w2') + text(20, Y[i] - 2, l[0], 'tb') + text(20, Y[i] + 15, l[1], i === 2 ? 'tbad' : 'tx'); });
    [8, 60, 96, 120].forEach(function (m) { o += dot(X(m), Y[0], 6, 'ok'); }); range(22).forEach(function (i) { var m = 4 + i * 5.6 + (i * 13) % 4; if (m < 125) o += dot(X(m), Y[1], 3.6, 'mu3'); });
    // the failed and the successful request hold the upload between them
    o += dot(X(66), Y[1], 7, 'sbad w2 ring') + dot(X(78), Y[1], 7, 'bad') + text(X(66) - 4, Y[1] - 14, '404', 'tx mid') + text(X(78) + 4, Y[1] - 14, '200', 'tbad mid');
    o += group(box(X(18), Y[2] - 11, 44, 22, 'b', 5, 'opacity=".28"') + box(X(18), Y[2] - 11, 44, 22, 'sb w2 dash', 5), '') + path('M' + (X(18) + 50) + ' ' + Y[2] + 'C' + (X(18) + 110) + ' ' + (Y[2] + 32) + ' ' + (X(66) - 20) + ' ' + (Y[2] + 32) + ' ' + X(68) + ' ' + (Y[2] + 14), 'sb w2 flow') + box(X(67), Y[2] - 11, 44, 22, 'b', 5) + text(X(67) + 22, Y[2] + 5, 'upload', 'tp mid', 'style="font-size:11px"');
    return o + line(X(66), Y[1] + 9, X(67), Y[2] - 13, 'sbad w1 dash') + line(X(78), Y[1] + 9, X(77), Y[2] - 13, 'sbad w1 dash') + text(X(18) + 22, Y[2] - 18, 'UTC?', 'tx mid') + text(X(98), Y[2] + 24, 'only here nothing contradicts', 'tok mid');
  };

  SC['itp-phone'] = function () {
    var o = box(40, 12, 92, 166, 'ink', 14) + box(47, 26, 78, 138, 'panel', 4) + [[0, 44], [1, 30], [0, 52], [0, 36], [1, 48]].map(function (b, i) { return box(b[0] ? 119 - b[1] : 53, 34 + i * 25, b[1], 18, b[0] ? 'a' : 'mu', 7); }).join('') + '';
    // seven pages; the last belongs to nobody, and in the third a deleted message is still there
    range(7).forEach(function (i) { var x = 176 + i * 62, free = i === 6; o += box(x, 34, 52, 92, 'panel', 5) + box(x, 34, 52, 92, free ? 'smu w2 dash' : 'smu w2', 5) + map(3, function (k) { return box(x + 7 + k * 9, 41, 6, 4, free ? 'mu' : 'mu3', 1); }) + map(free ? 4 : 3 + i % 3, function (k) { return box(x + 7, 116 - k * 11, 38, 7, i === 2 && k === 2 ? 'bad pulse' : 'mu', 2, free ? 'opacity=".6"' : ''); }); });
    o += path('M328 98C340 156 372 160 400 160', 'sbad w2') + box(402, 146, 142, 28, 'panel', 7) + box(402, 146, 142, 28, 'sbad w2', 7) + text(473, 165, 'deleted, not gone', 'tbad mid') + text(256, 24, 'messages.db', 'tb mid');
    range(4).forEach(function (i) { o += box(634, 40 + i * 22, 98, 16, 'a pop', 8, delay(0.4 + i * 0.3)); });
    return o + text(683, 24, 'the -wal file', 'tb mid') + text(683, 148, 'the last evening', 'ta mid') + arrow(626, 80, 612, 80, 'sa w2');
  };

  SC['itp-slow'] = function () {
    var P = [['report', [[4, 'mu3'], [96, 'a']], 'thinks'], ['photos', [[4, 'mu3'], [5, 'a'], [92, 'b']], 'carries'], ['old link', [[4, 'mu3'], [14, 'c'], [4, 'mu3'], [14, 'c'], [4, 'mu3'], [14, 'c'], [4, 'mu3'], [14, 'c'], [4, 'mu3'], [10, 'a']], 'is sent around'], ['gallery', range(20).map(function (i) { return [4.6, i % 2 ? 'b' : 'a']; }), 'one by one'], ['search', [[6, 'a']], 'rarely, then badly'], ['till', [[10, 'a']], 'one at a time']], o = '';
    P.forEach(function (p, i) {
      var y = 12 + i * 29.5, x = 108; o += text(98, y + 15.5, p[0], 'tb end') + dot(16, y + 11, 6, 'mu') + path('M16 ' + (y + 7) + 'v8M12 ' + (y + 11) + 'h8', 'sbad w2');
      if (i < 4) p[1].forEach(function (s) { o += box(x, y, s[0] * 4.4 - 1.4, 21, s[1], 2.5, 'opacity=".88"'); x += s[0] * 4.4; });
      if (i === 4) range(36).forEach(function (k) { var slow = k === 9 || k === 22 || k === 31; o += box(108 + k * 12.4, slow ? y - 6 : y + 14, 9, slow ? 27 : 7, slow ? 'bad' : 'a', 2); });
      if (i === 5) range(10).forEach(function (k) { o += box(108 + k * 44, y + 19 - k * 2, 42, 3 + k * 2, 'a', 1.5, 'opacity="' + n(0.45 + k * 0.05) + '"'); });
      o += text(572, y + 15.5, p[2], 'tx');
    });
    return o;
  };

  /* ---------- build projects ---------- */
  SC['pr-backup'] = function () {
    var o = laptop(88, 74, 'a') + text(88, 126, 'your Mac', 'tb mid'), D = [['a disk at home', 44], ['a place elsewhere', 136]];
    D.forEach(function (d, i) { var y = d[1]; o += path('M136 78C190 78 190 ' + y + ' 244 ' + y, 'sa w2 flow') + lock(194, i ? 104 : 52, 'ok'); range(14).forEach(function (k) { var keep = k > 6 || k % 2 === 0; o += keep ? box(252 + k * 21, y - 17, 16, 34, i ? 'b' : 'a', 3, 'opacity="' + n(0.3 + k * 0.05) + '"') : box(252 + k * 21, y - 17, 16, 34, 'smu w1 dash', 3); }); o += text(256, y + 34, d[0], 'tx') + text(546, y + 34, 'today', 'tx end'); });
    // the step most people leave out
    o += path('M560 44C606 44 616 60 632 78', 'sok w3 draw') + path('M622 72l10 7l3 -12', 'sok w3') + doc(622, 84, 62, 76, 5, 'sok') + dot(684, 154, 16, 'panel') + dot(684, 154, 14, 'ok') + path('M677 154l5 6l10 -13', 'spanel w3');
    return o + text(676, 60, 'restored', 'tok mid') + text(653, 180, 'and compared', 'tx mid');
  };

  SC['pr-dns'] = function () {
    var o = box(300, 40, 128, 110, 'a', 12) + text(364, 90, 'your', 'tp mid') + text(364, 108, 'server', 'tp mid'), out = [[56, 'ok', 'answered, encrypted'], [98, 'b', 'printer.home'], [142, 'bad', 'nowhere']];
    range(34).forEach(function (i) { var y = 10 + i * 5.1, t = 50 + i * 2.7, k = i % 3 === 1 ? 2 : i % 11 === 0 ? 1 : 0; o += path('M120 ' + n(y) + 'C220 ' + n(y) + ' 220 ' + n(t) + ' 300 ' + n(t), ['sok', 'sb', 'sbad'][k] + ' w1', 'opacity=".5"'); o += path('M428 ' + n(t) + 'C480 ' + n(t) + ' 480 ' + (out[k][0] - 8 + (i % 6) * 3) + ' ' + (k === 2 ? 540 : 566) + ' ' + (out[k][0] - 8 + (i % 6) * 3), ['sok', 'sb', 'sbad'][k] + ' w1', 'opacity=".5"'); });
    range(6).forEach(function (i) { o += box(24, 12 + i * 29, 92, 22, 'mu', 5) + text(70, 27 + i * 29, ['tv', 'phone', 'laptop', 'lamp', 'tablet', 'speaker'][i], 'tx mid'); });
    return o + out.map(function (q) { return text(576, q[0] + 5, q[2], q[1] === 'ok' ? 'tok' : q[1] === 'bad' ? 'tbad' : 'tb'); }).join('') + cross(552, 142, 8);
  };

  SC['pr-search'] = function () {
    var W = [['dough', [2], 1], ['yeast', [2, 5], 0.9], ['water', [0, 2, 3, 5, 6], 0.35], ['the', [0, 1, 2, 3, 4, 5, 6], 0.08]], o = '', Y = function (j) { return 14 + j * 24; };
    W.forEach(function (w, i) { var y = 30 + i * 40; w[1].forEach(function (d) { o += path('M250 ' + y + 'C310 ' + y + ' 320 ' + (Y(d) + 9) + ' 384 ' + (Y(d) + 9), d === 2 ? 'sa' : 'smu', 'stroke-width="' + n(0.8 + w[2] * 4) + '" opacity="' + (d === 2 ? 0.85 : 0.9) + '"'); }); o += box(150, y - 13, 100, 26, 'mu', 5) + text(200, y + 4.5, w[0], 'tb mid') + box(144 - w[2] * 100, y - 6, w[2] * 100, 12, 'a', 3, 'opacity=".75"'); });
    range(7).forEach(function (j) { var s = [0.12, 0.03, 0.98, 0.12, 0.03, 0.42, 0.12][j]; o += box(386, Y(j), 116, 18, j === 2 ? 'a' : 'mu', 4) + box(394, Y(j) + 7, 60 + (j * 23) % 34, 4, j === 2 ? 'panel' : 'mu3', 2) + box(522, Y(j) + 2, Math.max(4, s * 190), 14, j === 2 ? 'a' : 'mu3', 3); });
    return o + text(98, 184, 'rare words count more', 'tx mid') + text(616, 184, 'best note first', 'tx mid');
  };

  SC['pr-kv'] = function () {
    var o = '', x = 30, R = rnd(44);
    range(14).forEach(function (i) { var w = [44, 38, 52, 36, 46, 40, 34, 50, 38, 44, 40, 46, 36, 30][i], half = i === 13; o += box(x, 70, half ? 16 : w, 46, half ? 'bad' : 'a', 4, half ? 'opacity=".6"' : 'opacity="' + n(0.55 + R() * 0.4) + '"') + (half ? '' : box(x + w - 11, 76, 6, 34, 'panel', 2, 'opacity=".7"') + box(x + 6, 78, w - 24, 5, 'panel', 2, 'opacity=".6"') + box(x + 6, 90, (w - 24) * 0.6, 5, 'panel', 2, 'opacity=".6"')); x += (half ? 16 : w) + 5; });
    o += path('M' + (x - 3) + ' 18l-14 34h13l-9 32', 'swarn w3') + cross(x + 18, 93, 8);
    o += path('M30 134H' + (x - 27), 'sok w3') + path('M' + (x - 34) + ' 128l8 6l-8 6', 'sok w3') + text(310, 156, 'complete, checked, still there', 'tok mid');
    return o + map(121, function (i) { return line(30 + i * 5.75, 172, 30 + i * 5.75, 180, i % 20 === 7 ? 'sbad w1' : 'smu w1'); }) + text(30, 50, 'the log, written before anything else', 'tx');
  };

  SC['pr-agent'] = function () {
    var cx = 300, cy = 95, o = '<ellipse cx="' + cx + '" cy="' + cy + '" rx="190" ry="82" class="a" opacity=".1"/><ellipse cx="' + cx + '" cy="' + cy + '" rx="190" ry="82" class="sa w2 dash"/>';
    o += dot(70, 95, 20, 'ink') + text(70, 138, 'you', 'tb mid') + path('M90 95C130 130 170 60 214 92', 'sink w3') + dot(240, 95, 27, 'panel') + dot(240, 95, 24, 'a') + dot(232, 90, 3, 'panel') + dot(248, 90, 3, 'panel') + path('M231 101q9 7 18 0', 'spanel w2');
    [['notes', 326, 54], ['calendar', 384, 95], ['files', 326, 138]].forEach(function (t) { o += path('M268 95C290 95 290 ' + t[2] + ' ' + (t[1] - 38) + ' ' + t[2], 'sok w2') + box(t[1] - 40, t[2] - 13, 80, 26, 'panel', 7) + box(t[1] - 40, t[2] - 13, 80, 26, 'sok w2', 7) + text(t[1], t[2] + 4.5, t[0], 'tok mid'); });
    o += path('M424 95H520', 'swarn w3 flow') + box(476, 80, 30, 30, 'panel', 15) + text(491, 101, '?', 'tb mid', 'style="font-size:17px"') + text(530, 91, 'write a mail:', 'tb') + text(530, 108, 'you decide', 'tx');
    return o + path('M356 146C430 172 480 170 520 160', 'sbad w3 dash') + cross(478, 168, 8) + text(530, 164, 'send your data away: never', 'tbad') + path('M520 26h28v19h-28zl14 11l14 -11', 'sbad w2') + text(558, 41, 'a trap in the post', 'tx') + path('M514 36C470 36 440 40 366 50', 'sbad w2 dash');
  };

  SC['pr-ca'] = function () {
    var o = '', S = [[190, 'shop', 'a'], [570, 'stock', 'b']], card = function (x, y, cls) { return box(x, y, 62, 40, 'panel', 5) + box(x, y, 62, 40, 's' + cls + ' w2', 5) + dot(x + 15, y + 16, 7, cls) + box(x + 28, y + 10, 26, 4.5, 'mu3', 2) + box(x + 28, y + 19, 18, 4.5, 'mu', 2) + box(x + 8, y + 30, 46, 4, 'mu', 2); };
    o += path('M240 80H520', 'sa w2 flow') + path('M240 112H520', 'sb w2 flow') + card(300, 40, 'a') + card(398, 112, 'b') + tick(376, 64) + tick(386, 140);
    S.forEach(function (s) { o += box(s[0] - 50, 58, 100, 74, s[2], 10) + text(s[0], 100, s[1], 'tp mid', 'style="font-size:15px"'); });
    // a proof lasts an hour
    S.forEach(function (s, i) { var x = i ? 676 : 84; o += dot(x, 95, 26, 'smu w2') + path('M' + x + ' 69A26 26 0 ' + (i ? '0 1 ' + (x + 24) + ' 86' : '1 1 ' + (x - 15) + ' 74'), 's' + s[2] + ' w3') + text(x, 99.5, '1 h', 'tb mid'); });
    return o + dot(380, 24, 12, 'mu3') + path('M392 26C440 34 480 44 514 66', 'sbad w2 dash') + cross(500, 57, 7) + text(360, 28, 'somebody in the meeting room', 'tx end');
  };

  SC['pr-siem'] = function () {
    // connections per five minutes, nine to five, for the seven machines of the recording
    var H = { '.5': '100100100010010001001001000100100010010010001001000100100010010010001001000100100100010010001000', '.9': '800800800800800800800800800800800800800800800800800800800800800800800800800800800800800800800800', '.21': '302140100010040043331405020100400010010001001001000154300010010084002205010104180100014714201000', '.22': '50340010331001002100140100014210001001000100102100040012021003zf10001001000100102138310010001000', '.23': '400200103010016041333025003100340010010001001001000520100010010080045023800120502010010010021000', '.31': '966213252121151112112141631215215121221112112112181211221121424121112116111211211123121121114115', '.42': '1041021020500100010010001005041000140100010010012001051000130120010434014001301zz715310710011384' }, o = '';
    Object.keys(H).forEach(function (h, r) { var y = 24 + r * 21; o += text(48, y + 4.5, h, 'tx end', 'style="font-size:12px"') + H[h].split('').map(function (c, i) { var v = parseInt(c, 36); if (!v) return ''; var bad = (h === '.22' && (i === 62 || i === 63)) || (h === '.42' && (i === 79 || i === 80)) || h === '.31'; return dot(62 + i * 5.7, y, Math.min(9.5, 1.2 + Math.sqrt(v) * (h === '.31' ? 0.75 : 1.35)), bad ? 'bad' : 'a', 'opacity="' + (bad ? (h === '.31' ? 0.6 : 0.85) : 0.42) + '"'); }).join(''); });
    o += text(622, 91, '58 doors tried', 'tbad') + text(622, 133, 'a steady pulse', 'tbad') + text(622, 154, 'names that carry', 'tbad') + line(425, 87, 614, 87, 'sbad w1 dash') + line(526, 150, 614, 150, 'sbad w1 dash');
    return o + ['09:00', '11:00', '13:00', '15:00'].map(function (t, i) { return text(62 + i * 24 * 5.7, 182, t, 'tx', 'style="font-size:12px"'); }).join('');
  };

  SC['pr-chat'] = function () {
    var o = '', F = [[1, 'FIN', 'a'], [3, '000', 'mu3'], [4, 'text', 'b'], [1, 'mask', 'c'], [7, 'length 15', 'a'], [12, 'key', 'mu3']], x = 34;
    F.forEach(function (f) { range(f[0]).forEach(function (k) { o += box(x + k * 10.6, 24, 9, 24, f[2], 2, 'opacity="' + (0.65 + (k % 3) * 0.14) + '"'); }); o += text(x + f[0] * 5.3 - 1, f[0] === 1 && f[1] === 'mask' ? 76 : 63, f[1], 'tx mid', 'style="font-size:11px"'); x += f[0] * 10.6 + 6; });
    o += arrow(x + 4, 36, x + 40, 36, 'smu w2') + box(x + 46, 20, 250, 32, 'a', 9, 'opacity=".95"') + text(x + 171, 41, 'Dinner is ready', 'tp mid', 'style="font-size:15px"');
    o += box(352, 88, 56, 30, 'ink', 7) + text(380, 108, 'server', '', 'text-anchor="middle" style="fill:var(--panel);font-size:12px"');
    [90, 260, 500, 670].forEach(function (q, i) { o += path('M380 118C380 142 ' + q + ' 126 ' + q + ' 146', 'sa w2 flow') + box(q - 58, 146, 116, 30, 'panel', 9) + box(q - 58, 146, 116, 30, 'sa w2', 9) + text(q, 166, ['kitchen', 'garage', 'upstairs', 'garden'][i], 'tb mid'); });
    return o;
  };

  SC['pr-ship'] = function () {
    var S = ['change', 'build', 'check', 'browser', 'publish'], o = line(30, 128, 728, 128, 'sink w3') + map(24, function (i) { return dot(42 + i * 29.4, 136, 5, 'mu3'); });
    S.forEach(function (s, i) { var x = 84 + i * 148; o += path('M' + (x - 40) + ' 122V60a40 34 0 0 1 80 0V122', (i && i < 4 ? 'sa' : 'smu') + ' w3') + text(x, 180, s, 'tb mid') + (i < 4 ? arrow(x + 50, 108, x + 96, 108, 'sa w2 flow') : ''); });
    range(5).forEach(function (i) { var x = 84 + i * 148; if (i === 2) return; o += box(x - 17, 90, 34, 32, 'a', 5) + path('M' + (x - 17) + ' 100h34M' + x + ' 90v32', 'spanel w2', 'opacity=".6"'); });
    // the broken one never gets further than the third gate
    o += group(box(362, 142, 34, 30, 'bad', 5) + path('M362 156l9 -5l7 8l9 -7l9 5', 'spanel w2'), '', 'transform="rotate(-14 380 157)"') + path('M380 96v28', 'sbad w3') + cross(380, 78, 9);
    return o.replace(text(380, 180, 'check', 'tb mid'), text(424, 180, 'check', 'tb mid')) + tick(232, 62) + tick(528, 62) + dot(676, 58, 16, 'sok w2') + path('M660 58h32M676 42c-10 10 -10 22 0 32c10 -10 10 -22 0 -32', 'sok w2');
  };

  SC.capstone = function () {
    var T = ['subnet', 'ping', 'dns', 'scan', 'logs'], o = '';
    T.forEach(function (t, i) { var y = 24 + i * 36; o += box(28, y - 13, 96, 26, 'mu', 6) + text(76, y + 4.5, t, 'tb mid') + path('M124 ' + y + 'C200 ' + y + ' 210 95 288 95', 'sa w2 draw', delay(i * 0.12)); });
    o += box(286, 66, 150, 58, 'a', 12) + text(361, 101, 'netkit', 'tp mid', 'style="font-size:20px"') + path('M436 95C480 95 480 48 512 48', 'sa w3 draw') + path('M436 95C480 95 480 144 512 144', 'sa w3 draw');
    range(4).forEach(function (r) { o += map(3, function (c) { return box(516 + c * 72, 18 + r * 16, 68, 13, r ? 'mu' : 'mu3', 2); }); });
    return o + box(516, 108, 212, 70, 'ink', 8) + text(530, 130, '{"port": 8000,', '', 'style="fill:var(--panel)"') + text(530, 148, ' "state": "open"}', '', 'style="fill:var(--panel)"') + tick(712, 164);
  };

  SC['web-capstone'] = function () {
    var o = '', D = [['router', 1], ['nas', 0], ['printer', 1], ['pi', 1], ['tv', 1], ['camera', 0]];
    o += box(30, 60, 104, 70, 'a', 10) + text(82, 100, 'server', 'tp mid', 'style="font-size:15px"') + text(82, 152, 'asks every 30 s', 'tx mid', 'style="font-size:12px"');
    D.forEach(function (d, i) { var y = 20 + i * 30; o += path('M134 95C180 95 170 ' + y + ' 214 ' + y, (d[1] ? 'sok' : 'sbad') + ' w2' + (d[1] ? ' flow' : ' dash')) + dot(224, y, 8, d[1] ? 'ok' : 'bad') + text(240, y + 4.5, d[0], 'tx'); });
    o += box(338, 12, 396, 166, 'panel', 11) + box(338, 12, 396, 166, 'smu w2', 11) + line(338, 32, 734, 32, 'smu w2') + map(3, function (i) { return dot(352 + i * 12, 22, 3.4, 'mu3'); }) + box(620, 18, 100, 8, 'mu', 4);
    D.forEach(function (d, i) { var x = 350 + (i % 3) * 126, y = 42 + Math.floor(i / 3) * 66; o += box(x, y, 118, 58, d[1] ? 'ok' : 'bad', 7, 'opacity=".13"') + box(x, y, 118, 58, (d[1] ? 'sok' : 'sbad') + ' w2', 7) + text(x + 12, y + 22, d[0], 'tb') + dot(x + 102, y + 17, 5, d[1] ? 'ok pulse' : 'bad') + path(curve(range(9).map(function (k) { return [x + 12 + k * 11.6, y + 42 + (d[1] ? Math.sin(k * 1.7 + i) * 5 : k > 5 ? 8 : Math.sin(k) * 4)]; })), (d[1] ? 'sok' : 'sbad') + ' w2'); });
    return o;
  };
})();
