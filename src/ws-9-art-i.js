/* Opening pictures, part 9: radio, the reference part and the last projects. The kit is in ws-9-art-a.js. */
(function () {
  'use strict';
  var A = window.__art; if (!A) return;
  var SC = A.SC, n = A.n, rnd = A.rnd, gauss = A.gauss, range = A.range, map = A.map, dot = A.dot, box = A.box, line = A.line, path = A.path, text = A.text, group = A.group, poly = A.poly, curve = A.curve, arrow = A.arrow, delay = A.delay, cross = A.cross, tick = A.tick, doc = A.doc, laptop = A.laptop;
  function waves(x, y, k, cls, from, to, step) { return map(k, function (i) { var r = 12 + i * (step || 11), a = from * Math.PI / 180, b = to * Math.PI / 180; return path('M' + n(x + r * Math.cos(a)) + ' ' + n(y + r * Math.sin(a)) + 'A' + r + ' ' + r + ' 0 0 1 ' + n(x + r * Math.cos(b)) + ' ' + n(y + r * Math.sin(b)), cls, delay(i * 0.25) + ' opacity="' + n(1 - i * 0.6 / k) + '"'); }); }
  function mast(x, y, cls) { return path('M' + (x - 12) + ' ' + y + 'l12 -70l12 70M' + (x - 8) + ' ' + (y - 24) + 'h16M' + (x - 10) + ' ' + (y - 12) + 'h20', cls + ' w3'); }
  function screen(x, y, s, cls, more) { return text(x, y, s, '', 'xml:space="preserve" style="fill:var(--' + (cls || 'panel') + ')' + (more || '') + '"'); }

  /* ---------- radio ---------- */
  SC['rf-physics'] = function () {
    // 100 mW at 2.4 GHz: free space takes 40 dB on the first metre and 20 dB for every step of ten; the walls take their share
    var X = function (d) { return 150 + Math.log10(d) * 178; }, Y = function (p) { return 14 + (20 - p) * 1.13; }, P = function (d) { return 20 - 40 - 20 * Math.log10(d); }, W = [[4, 8], [15, 12], [60, 15]], o = '', wall = [[X(1), Y(P(1))]], loss = 0;
    W.forEach(function (w) { wall.push([X(w[0]), Y(P(w[0]) - loss)]); loss += w[1]; wall.push([X(w[0]), Y(P(w[0]) - loss)]); }); var end = Math.pow(10, (95 - 20 - loss) / 20); wall.push([X(end), Y(-95)]);
    o += box(150, Y(-95), 586, 186 - Y(-95), 'mu', 0) + text(446, Y(-95) + 26, 'below this line there is only noise', 'tx mid') + map(4, function (i) { return line(X(Math.pow(10, i)), 14, X(Math.pow(10, i)), Y(-95), 'smu w1 dash') + text(X(Math.pow(10, i)) + 5, 24, ['1 m', '10 m', '100 m', '1 km'][i], 'tx'); });
    o += line(X(1), Y(P(1)), X(1000), Y(P(1000)), 'sa w3') + path(poly(wall), 'sb w3 draw') + map(4, function (i) { var d = Math.pow(10, i); return dot(X(d), Y(P(d)), 5, 'a') + text(X(d) + 8, Y(P(d)) - 7, n(P(d)) + ' dBm', 'tx', 'style="font-size:12px"'); });
    return o + mast(66, 128, 'sa') + waves(66, 58, 4, 'sa w2 pulse', -60, 60, 10) + waves(66, 58, 4, 'sa w2 pulse', 120, 240, 10) + text(66, 150, '+20 dBm', 'tb mid') + text(566, 74, 'open field', 'ta') + text(X(5.2), 82 + 22, 'three walls', 'tb end', 'style="fill:var(--b)"');
  };

  SC['rfdev-alfa'] = function () {
    // the three bands to scale: every stroke is one channel of 20 MHz
    var X = function (f) { return 40 + (f - 2350) * 0.1425; }, o = '', ch = [[], [], []];
    [1, 6, 11].forEach(function (c) { ch[0].push(2407 + 5 * c); }); [[36, 64], [100, 144], [149, 177]].forEach(function (r) { for (var c = r[0]; c <= r[1]; c += 4) ch[1].push(5000 + 5 * c); }); for (var c = 1; c <= 233; c += 4) ch[2].push(5950 + 5 * c);
    o += line(30, 142, 732, 142, 'smu w1');
    ch.forEach(function (b, k) { b.forEach(function (f, i) { o += box(X(f) - 1, 96 - (k === 2 && (i % 4) === 1 ? 10 : 0), 2, 46 + (k === 2 && (i % 4) === 1 ? 10 : 0), 'abc'[k], 0.6); }); });
    o += [['2.4 GHz', 2437, 'a'], ['5 GHz', 5530, 'b'], ['6 GHz', 6530, 'c']].map(function (l) { return text(X(l[1]), 162, l[0], 'tb mid') + text(X(l[1]), 180, l[0] === '2.4 GHz' ? 'full' : l[0] === '5 GHz' ? 'roomy' : 'new and wide', 'tx mid', 'style="font-size:12px"'); }).join('');
    o += box(224, 40, 128, 40, 'ink', 7) + path('M244 40l-10 -30M332 40l10 -30', 'sink', 'stroke-width="6"') + box(352, 49, 30, 22, 'mu3', 2) + box(360, 54, 5, 4, 'panel', 1) + box(360, 62, 5, 4, 'panel', 1) + dot(240, 60, 3, 'ok pulse') + screen(292, 65, 'adapter', 'panel', ';text-anchor:middle') + path('M382 60C420 60 424 36 452 36', 'smu w3') + text(460, 41, 'one radio, one channel at a time', 'tx');
    return o;
  };

  SC['rfdev-stack'] = function () {
    var Z = [['on the adapter', 28, 190, 'mu'], ['in the kernel', 230, 330, 'a'], ['your programs', 572, 160, 'mu']], S = [['radio', 40, 'b'], ['firmware', 116, 'b'], ['driver', 242, 'a'], ['mac80211', 346, 'a'], ['cfg80211', 454, 'a'], ['Wireshark', 594, 'ink']], o = '';
    Z.forEach(function (z) { o += box(z[1], 20, z[2], 116, z[3], 12, 'opacity="' + (z[3] === 'a' ? 0.12 : 0.5) + '"') + text(z[1] + z[2] / 2, 160, z[0], 'tb mid'); });
    S.forEach(function (s, i) { var w = [66, 92, 92, 96, 96, 118][i]; o += box(s[1], 62, w, 40, s[2], 8) + (s[2] === 'ink' ? screen(s[1] + w / 2, 87, s[0], 'panel', ';text-anchor:middle') : text(s[1] + w / 2, 87, s[0], 'tp mid')); if (i < 5) o += arrow(s[1] + w + 2, 82, S[i + 1][1] - 3, 82, 'sink w2 flow'); });
    // the frame grows a note about its reception, then becomes a line on the screen
    o += waves(52, 44, 3, 'sb w2 pulse', -150, -30, 7) + box(150, 32, 40, 14, 'b', 3) + box(262, 32, 14, 14, 'ok', 3) + box(278, 32, 40, 14, 'b', 3) + box(486, 32, 14, 14, 'ok', 3) + box(502, 32, 40, 14, 'b', 3) + box(600, 34, 106, 10, 'ok', 2, 'opacity=".7"') + text(222, 124, 'USB', 'tx mid', 'style="font-size:12px"');
    return o + text(396, 182, 'the green part is the note of the receiver: channel and strength', 'tx mid', 'style="font-size:12px"');
  };

  SC['rfdev-wifimon'] = function () {
    // four access points send a beacon every 102.4 ms; the receiver visits a channel for a quarter of a second
    var ord = [1, 6, 11, 2, 7, 3, 8, 4, 9, 5, 10], T = 5.5, X = function (t) { return 96 + t * 104; }, Y = function (c) { return 12 + (c - 1) * 13.4; }, o = '', got = 0, all = 0;
    range(T / 0.25).forEach(function (k) { o += box(X(k * 0.25), Y(ord[k % 11]), 26, 12.4, 'a', 2, 'opacity=".24"'); });
    [[1, 0.03], [6, 0.071], [11, 0.012], [3, 0.055]].forEach(function (ap) { for (var t = ap[1]; t < T; t += 0.1024) { var hit = ord[Math.floor(t / 0.25) % 11] === ap[0]; all++; got += hit; o += box(X(t) - 1.4, Y(ap[0]) + 1.6, 2.8, 9.2, hit ? 'a' : 'mu3', 1, hit ? '' : 'opacity=".55"'); } });
    [1, 3, 6, 11].forEach(function (c) { o += text(84, Y(c) + 10.4, 'channel ' + c, 'tx end', 'style="font-size:11px"'); });
    return o + text(96, 178, 'time', 'tx') + text(676, 84, got + ' heard', 'ta') + text(676, 104, (all - got) + ' missed', 'tb') + text(382, 178, 'the light boxes show where the receiver is listening', 'tx mid', 'style="font-size:12px"');
  };

  SC['sdr-basics'] = function () {
    // a tone is a pointer that turns; I and Q are its two shadows; the spectrum counts its turns
    var N = 64, turn = 6, R = rnd(8), I = [], Q = [], o = '', sp = [];
    range(N).forEach(function (k) { var a = 2 * Math.PI * turn * k / N; I.push(Math.cos(a) + gauss(R) * 0.07); Q.push(Math.sin(a) + gauss(R) * 0.07); });
    range(N).forEach(function (f) { var re = 0, im = 0, g = f - N / 2; range(N).forEach(function (k) { var a = -2 * Math.PI * g * k / N; re += I[k] * Math.cos(a) - Q[k] * Math.sin(a); im += I[k] * Math.sin(a) + Q[k] * Math.cos(a); }); sp.push(Math.hypot(re, im) / N); });
    o += dot(112, 95, 62, 'smu w1') + line(34, 95, 190, 95, 'smu w1') + line(112, 18, 112, 172, 'smu w1') + range(22).map(function (k) { return dot(112 + I[k] * 62, 95 - Q[k] * 62, 2 + k * 0.12, 'a', 'opacity="' + n(0.25 + k * 0.035) + '"'); }).join('') + arrow(112, 95, 112 + I[22] * 60, 95 - Q[22] * 60, 'sb w3') + dot(112 + I[22] * 62, 95 - Q[22] * 62, 6, 'b');
    [[I, 'a', 52, 'I'], [Q, 'c', 138, 'Q']].forEach(function (s) { o += line(236, s[2], 460, s[2], 'smu w1') + path(curve(s[0].map(function (v, k) { return [236 + k * 3.5, s[2] - v * 28]; })), 's' + s[1] + ' w2') + text(222, s[2] + 5, s[3], 'tb mid'); });
    sp.forEach(function (v, f) { var h = Math.max(2, Math.log10(1 + v * 200) * 52); o += box(502 + f * 3.7, 152 - h, 2.9, h, f === N / 2 + turn ? 'b' : 'mu3', 0.8); });
    return o + line(498, 153, 742, 153, 'smu w1') + line(502 + N / 2 * 3.7 + 1.5, 153, 502 + N / 2 * 3.7 + 1.5, 160, 'smu w2') + text(502 + N / 2 * 3.7 + 1.5, 176, 'the frequency you tuned to', 'tx mid', 'style="font-size:12px"') + text(502 + (N / 2 + turn) * 3.7 + 10, 44, 'the tone', 'tb', 'style="fill:var(--b)"');
  };

  SC['sdr-signals'] = function () {
    // long pulse 1, short pulse 0: noisy strength, threshold, square signal, bits
    var B = [1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 0, 1], R = rnd(21), w = 54, x0 = 62, o = '', raw = [], sq = [[x0, 128]], lvl = 0;
    range(B.length * w).forEach(function (t) { var b = B[Math.floor(t / w)], on = t % w < (b ? 36 : 16); lvl += ((on ? 1 : 0) - lvl) * 0.45; raw.push([x0 + t, 74 - (lvl * 46 + Math.abs(gauss(R)) * 5.5)]); });
    var s = 0; raw.forEach(function (p) { var h = 74 - p[1], v = s ? (h > 18 ? 1 : 0) : (h > 28 ? 1 : 0); if (v !== s) { sq.push([p[0], s ? 100 : 128]); sq.push([p[0], v ? 100 : 128]); s = v; } }); sq.push([x0 + B.length * w, 128]);
    o += path(poly(raw.filter(function (p, i) { return i % 2 === 0; })), 'sa w1') + line(x0 - 6, 74 - 23, x0 + B.length * w + 6, 74 - 23, 'sbad w2 dash') + path(poly(sq), 'sb w3 draw') + text(52, 55, 'level', 'tbad end', 'style="font-size:12px"');
    B.forEach(function (b, i) { o += group(box(x0 + i * w + 2, 142, w - 6, 26, b ? 'b' : 'mu', 5) + text(x0 + i * w + w / 2 - 1, 160, b, (b ? 'tp' : 'tb') + ' mid'), 'pop', delay(0.6 + i * 0.12)); });
    return o + text(52, 120, 'yes, no', 'tx end', 'style="font-size:11px"') + text(52, 160, 'bits', 'tb end');
  };

  SC['sdr-decode'] = function () {
    var F = '8DF0CAFE233010B1C318201FEDBF', Z = [[0, 2, 'mu3', 'which kind'], [2, 8, 'a', 'who'], [8, 22, 'b', 'what: “TEST7”'], [22, 28, 'ok', 'checksum']], o = '', x = 26;
    Z.forEach(function (z, k) { var x0 = x; F.slice(z[0], z[1]).split('').forEach(function (c, i) { o += box(x, 92, 22, 30, z[2], 4) + text(x + 11, 112, c, (k ? 'tp' : 'tb') + ' mid', 'style="font-size:14px"'); x += 24; }); o += path('M' + x0 + ' 130v5h' + (x - x0 - 2) + 'v-5', 'smu w2') + text((x0 + x - 2) / 2 + (k ? 0 : 14), 154, z[3], 'tb mid', 'style="font-size:12px"'); x += 8; });
    // the aircraft, its signal, and the antenna on the roof
    o += group(path('M108 42l34 -4l14 -24h8l-6 24l30 -3l8 -12h6l-4 17l4 17h-6l-8 -12l-30 -3l6 24h-8l-14 -24z', 'a'), '', 'transform="translate(296 0) scale(-1 1)"') + waves(206, 40, 5, 'sa w2 pulse', -32, 32, 15) + path('M306 40H560', 'smu w2 flow') + path('M600 70V26M584 26h32M588 38h24M592 50h16', 'sink w3') + path('M572 72l28 -14l28 14', 'sink w3');
    return o + tick(676, 40) + text(692, 45, 'sum is 0', 'tok', 'style="font-size:11px"') + text(380, 180, 'one wrong bit, and the last sum is no longer zero', 'tx mid');
  };

  SC['rfdev-nrf'] = function () {
    // flash memory of the dongle, one megabyte, to scale
    var X = function (a) { return 30 + a / 0x100000 * 700; }, M = [[0, 0x1000, 'bad'], [0x1000, 0xDC000, 'a'], [0xDC000, 0xE0000, 'mu3'], [0xE0000, 0xFE000, 'warn'], [0xFE000, 0x100000, 'bad']], o = '';
    M.forEach(function (m) { o += box(X(m[0]), 104, X(m[1]) - X(m[0]) - 1, 38, m[2], 2, m[2] === 'a' ? 'opacity=".25"' : ''); });
    o += box(X(0x1000) + 3, 108, 250, 30, 'a', 5) + text(X(0x1000) + 128, 127.5, 'BLE sniffer', 'tp mid') + text(470, 128, 'free', 'tx mid') + text(X(0xEF000), 127.5, 'loader', 'tp mid') + text(30, 162, '0x1000: your program', 'tb', 'style="font-size:12px"') + text(X(0xE0000), 162, '0xE0000', 'tx', 'style="font-size:12px"') + text(380, 182, 'one megabyte, drawn to scale', 'tx mid');
    // the two programs that take turns
    o += box(196, 20, 180, 34, 'b', 7) + text(286, 42, 'Zigbee sniffer', 'tp mid') + path('M286 58C286 82 240 78 210 98', 'sb w2 flow') + text(296, 80, 'or this one, never both', 'tx');
    return o + box(560, 26, 116, 34, 'ink', 6) + box(676, 32, 34, 22, 'mu3', 2) + box(686, 36, 6, 4, 'panel', 1) + box(686, 46, 6, 4, 'panel', 1) + path('M572 34h16v8h-16v8h16', 'sb w2') + dot(604, 43, 4, 'ok pulse') + screen(642, 48, 'nRF52840', 'panel', ';text-anchor:middle;font-size:11px') + waves(556, 43, 3, 'sb w2 pulse', 130, 230, 9);
  };

  SC['rfdev-layers'] = function () {
    // a write of six letters on an encrypted BLE link, byte by byte
    var L = [['radio', 5, 'mu3'], ['link', 2, 'c'], ['L2CAP', 4, 'ok'], ['ATT', 3, 'b'], ['', 6, 'a'], ['MIC', 4, 'warn'], ['CRC', 3, 'mu3']], o = '', x = 34, k = 0, mid = 0;
    L.forEach(function (l, q) { var x0 = x; range(l[1]).forEach(function (i) { o += group(box(x, 96, 23.5, 34, l[2], 4, l[2] === 'warn' ? 'opacity=".75"' : '') + (q === 4 ? text(x + 11.7, 118, 'unlock'[i], 'tp mid', 'style="font-size:16px"') : ''), 'pop', delay(k * 0.05)); x += 25.6; k++; }); if (q === 4) mid = (x0 + x) / 2; else o += text((x0 + x - 2) / 2, 148, l[0], 'tx mid', 'style="font-size:12px"') + text((x0 + x - 2) / 2, 164, l[1], 'tb mid', 'style="font-size:12px"'); });
    o += box(mid - 62, 18, 124, 40, 'a', 20) + text(mid, 43, 'unlock', 'tp mid', 'style="font-size:17px"') + path('M' + n(mid) + ' 60V90', 'sa w3 flow') + text(mid, 148, 'the message', 'ta mid', 'style="font-size:12px"') + text(mid, 164, 6, 'ta mid', 'style="font-size:12px"');
    return o + text(34, 34, 'six letters,', 'tb', 'style="font-size:15px"') + text(34, 54, '27 bytes on the air', 'tb', 'style="font-size:15px"') + text(726, 34, '216 µs of radio time', 'tx end');
  };

  SC['rf-capstone'] = function () {
    // three clocks that disagree, and the same marks on one timeline
    var E = [0.06, 0.38, 0.55, 0.9], own = [[0, 1], [0.13, 1], [-0.05, 0.86]], C = ['a', 'b', 'c'], names = ['Wi-Fi', 'sensor', 'dongle'], o = '';
    range(3).forEach(function (r) { var y = 44 + r * 46; o += text(76, y + 4.5, names[r], 'tb end') + line(88, y, 322, y, 'smu w2') + line(384, y, 566, y, 'smu w2'); E.forEach(function (e, i) { if ((r === 1 && i === 1) || (r === 0 && i === 2)) return; var end = i === 0 || i === 3, x1 = 106 + (own[r][0] + e * own[r][1]) * 190, x2 = 392 + e * 166; o += dot(x1, y, end ? 7 : 5, end ? 'ink' : C[r]) + group(dot(x2, y, end ? 7 : 5, end ? 'ink' : C[r]), 'pop', delay(0.5 + i * 0.3)); }); });
    [0, 3].forEach(function (i) { var P = range(3).map(function (r) { return [106 + (own[r][0] + E[i] * own[r][1]) * 190, 44 + r * 46]; }), x = 392 + E[i] * 166; o += path(poly(P), 'smu w1 dash') + line(x, 24, x, 156, 'sok w2 dash'); });
    o += arrow(336, 90, 372, 90, 'sok w3') + arrow(576, 90, 602, 90, 'smu w2') + doc(612, 22, 120, 140, 0, 'sok') + [['allowed', 1], ['observed', 1], ['means', 1], ['repeat', 1]].map(function (l, i) { return path('M626 ' + (54 + i * 28) + 'l4 5l7 -10', 'sok w2') + text(646, 59 + i * 28, l[0], 'tb', 'style="font-size:12px"'); }).join('');
    return o + text(205, 178, 'three clocks', 'tx mid') + text(475, 178, 'two shared events, one timeline', 'tx mid', 'style="font-size:12px"') + text(672, 182, 'the report', 'tb mid');
  };

  /* ---------- reference and the last chapters ---------- */
  SC.cheats = function () {
    var K = [['⌃R', 'search back', 'ink'], ['2>&1', 'errors too', 'a'], ['/26', '62 hosts', 'b'], ['443', 'https', 'c'], ['404', 'not there', 'bad'], ['chmod 640', 'rw- r-- ---', 'a'], ['\\d+', 'some digits', 'b'], ['ls -lh', 'readable sizes', 'ink'], ['git switch -c', 'a new branch', 'ok'], ['xs[-1]', 'the last one', 'c'], ['dig +short', 'just the answer', 'a'], ['GROUP BY', 'one row each', 'b'], ['lsof -i', 'who listens', 'ink'], ['?.', 'only if there', 'c'], ['tar -tf', 'look first', 'ok']], o = '';
    K.forEach(function (k, i) { var x = 26 + (i % 5) * 143, y = 14 + Math.floor(i / 5) * 56; o += group(box(x, y, 134, 48, 'panel', 8) + box(x, y, 134, 48, 'smu w2', 8) + box(x, y, 5, 48, k[2], 2) + text(x + 16, y + 21, k[0], 'tb', 'style="font-size:14px"') + text(x + 16, y + 38, k[1], 'tx', 'style="font-size:12px"'), 'pop', delay((i % 5 + Math.floor(i / 5)) * 0.09)); });
    return o;
  };

  SC.cisco = function () {
    var o = box(28, 92, 500, 78, 'ink', 8), V = [10, 10, 10, 10, 20, 20, 20, 10, 10, 30, 30, 30], cl = { 10: 'a', 20: 'b', 30: 'c' };
    range(24).forEach(function (i) { var c = i >> 1, r = i % 2, x = 44 + c * 34, y = 104 + r * 29, v = V[c], up = i % 7 !== 3; o += box(x, y, 28, 23, up ? cl[v] : 'mu3', 3, up ? '' : 'opacity=".5"') + box(x + 6, y + (r ? 5 : 9), 16, 9, 'ink', 1, 'opacity=".55"') + (up ? dot(x + 24, y + 4, 2, 'panel pulse', delay((i * 5 % 7) * 0.3)) : ''); });
    o += box(462, 104, 28, 52, 'ok', 4) + screen(509, 135, 'G1', 'panel', ';text-anchor:middle;font-size:11px') + path('M476 100C476 50 520 46 566 46', 'sok w3 flow') + dot(612, 46, 34, 'panel') + dot(612, 46, 31, 'ok') + path('M594 46h36M612 28v36M600 40l-6 6l6 6M624 40l6 6l-6 6M606 34l6 -6l6 6M606 58l6 6l6 -6', 'spanel w2') + text(612, 98, 'router', 'tb mid') + text(486, 40, 'trunk', 'tok');
    o += [['Switch>', 'look'], ['Switch#', 'look at everything'], ['Switch(config)#', 'change']].map(function (l, i) { return text(28 + [0, 0, 0][i], 26 + i * 24, l[0], 'tb') + text(160, 26 + i * 24, l[1], 'tx'); }).join('');
    return o + [10, 20, 30].map(function (v, i) { return box(558, 118 + i * 20, 12, 12, cl[v], 3) + text(578, 128.5 + i * 20, 'VLAN ' + v + [', office', ', phones', ', cameras'][i], 'tx', 'style="font-size:12px"'); }).join('');
  };

  SC.fixes = function () {
    var R = [['permission denied', 'no execute bit', 'chmod +x run.zsh'], ['Address already in use', 'the old server', 'lsof -i :8000'], ['No module named rich', 'the wrong Python', 'source .venv/bin/activate']], o = '';
    [['what you see', 130], ['what it means', 376], ['what helps', 616]].forEach(function (h) { o += text(h[1], 24, h[0], 'tb mid'); });
    R.forEach(function (r, i) { var y = 38 + i * 48; o += box(24, y, 212, 36, 'ink', 7) + screen(130, y + 22.5, r[0], 'on-bad', ';text-anchor:middle') + arrow(242, y + 18, 284, y + 18, 'smu w2') + box(292, y, 168, 36, 'mu', 18) + text(376, y + 22.5, r[1], 'tb mid') + arrow(466, y + 18, 494, y + 18, 'smu w2') + group(box(502, y, 230, 36, 'ok', 7) + text(617, y + 22.5, r[2], 'tp mid'), 'pop', delay(0.4 + i * 0.4)); });
    return o + text(380, 184, 'the middle step is the one worth learning', 'tx mid', 'style="font-size:12px"');
  };

  SC.next = function () {
    var T = ['security', 'Linux', 'packets', 'automation', 'languages', 'the web', 'data', 'AI', 'radio'], C = ['bad', 'mu3', 'b', 'ok', 'a', 'c', 'warn', 'a', 'b'], o = '';
    // the nine tracks of this chapter, growing out of one trunk
    T.forEach(function (t, i) { var y = 14 + i * 20.4, bend = 330 + Math.abs(i - 4) * 6; o += path('M212 95C' + n(bend - 40) + ' 95 ' + n(bend) + ' ' + n(y) + ' 500 ' + n(y), 's' + (C[i] === 'mu3' ? 'mu3' : C[i]) + ' w3 draw', delay(i * 0.12)) + dot(506, y, 6, C[i]) + text(520, y + 4.5, t, 'tb'); });
    range(12).forEach(function (i) { o += box(36 + i * 14.6, 95 - 4 - i * 0.6, 11, 8 + i * 1.2, 'ink', 2, 'opacity="' + n(0.25 + i * 0.065) + '"'); });
    return o + text(36, 78, 'this book', 'tb') + text(36, 122, 'chapter by chapter', 'tx') + text(724, 99, 'nine tracks', 'tx end');
  };

  SC['pr-watch'] = function () {
    // a value every 15 seconds; the rule of the chapter: above the limit for two minutes in a row
    var R = rnd(42), N = 112, v = [], o = '', Y = function (q) { return 150 - q * 1.24; }, X = function (i) { return 34 + i * 6.3; }, since = -1, fire = -1;
    range(N).forEach(function (i) { var q = 34 + 9 * Math.sin(i / 9) + gauss(R) * 3; if (i > 31 && i < 36) q += 48; if (i > 68 && i < 97) q += Math.min(48, (i - 68) * 8); v.push(Math.min(100, q)); });
    v.forEach(function (q, i) { if (q > 70) { if (since < 0) since = i; if (fire < 0 && i - since >= 8) fire = i; } else if (fire < 0) since = -1; });
    o += box(X(since), 16, X(fire) - X(since), 134, 'warn', 0, 'opacity=".22"') + line(30, Y(70), 736, Y(70), 'sbad w2 dash') + text(34, Y(70) - 7, 'limit', 'tbad') + path(poly(v.map(function (q, i) { return [X(i), Y(q)]; })), 'sa w2 draw') + line(30, 151, 736, 151, 'smu w1');
    o += text(X(33.5), 24, 'one bad minute', 'tx mid') + text(X(since) - 6, 144, 'waiting', 'tb end', 'style="font-size:12px"');
    o += line(X(fire), 16, X(fire), 150, 'sbad w3') + group(path('M' + n(X(fire) + 16) + ' 128a10 10 0 0 1 20 0v7l5 5h-30l5 -5z', 'bad') + dot(X(fire) + 26, 143, 3, 'bad'), 'pulse') + text(X(fire) + 48, 141, 'now it calls', 'tbad');
    return o + text(385, 176, 'the limit must be crossed for two minutes before anybody is woken', 'tx mid');
  };
})();
