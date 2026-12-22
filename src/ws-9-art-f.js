/* Opening pictures, part 6: Learn to Code and Python. The kit is in ws-9-art-a.js. */
(function () {
  'use strict';
  var A = window.__art; if (!A) return;
  var SC = A.SC, n = A.n, rnd = A.rnd, range = A.range, map = A.map, dot = A.dot, box = A.box, line = A.line, path = A.path, text = A.text, group = A.group, poly = A.poly, curve = A.curve, arrow = A.arrow, delay = A.delay, cross = A.cross, tick = A.tick, lock = A.lock, doc = A.doc, server = A.server, robot = A.robot;
  function flag(x, y, cls) { return line(x, y + 14, x, y - 14, 'sink w2') + path('M' + x + ' ' + (y - 14) + 'l18 6l-18 6z', cls); }
  function house(x, y, cls) { return path('M' + (x - 14) + ' ' + y + 'l14 -13l14 13z', 'ink') + box(x - 10, y, 20, 14, cls, 1); }

  /* ---------- Learn to Code: Bit the robot ---------- */
  SC['code-hello'] = function () {
    var L = [['say("I am awake")', 1], ['roll(3)', 1], ['deliver()', 0]], o = '';
    L.forEach(function (l, i) { var y = 34 + i * 44; o += box(30, y, 200, 34, i === 1 ? 'a' : 'mu', 7) + text(62, y + 22, l[0], i === 1 ? 'tp' : 'tb') + text(48, y + 22, i + 1, (i === 1 ? 'tp' : 'tx') + ' mid'); });
    o += path('M236 95H290', 'sa w3 flow') + robot(352, 100, 1.5, 'a') + path('M392 46h120a10 10 0 0 1 10 10v14a10 10 0 0 1 -10 10h-108l-14 10l2 -44z', 'panel') + path('M392 46h120a10 10 0 0 1 10 10v14a10 10 0 0 1 -10 10h-108l-14 10z', 'sa w2') + text(458, 68, 'I am awake', 'tb mid');
    range(4).forEach(function (i) { o += box(410 + i * 62, 122, 56, 28, 'mu', 4, 'opacity="' + (i < 3 ? 1 : 0.5) + '"') + (i ? '' : ''); });
    return o + path('M392 136H600', 'sa w2 flow') + house(690, 128, 'b') + text(690, 166, 'the parcel', 'tx mid');
  };
  SC['code-vars'] = function () {
    var V = [['name', '"Bit"', 'a'], ['battery', '80', 'b'], ['awake', 'True', 'c']], o = robot(84, 104, 1.5, 'a');
    V.forEach(function (v, i) { var x = 178 + i * 188; o += path('M' + x + ' 74h150v76h-150z', v[2], 'opacity=".22"') + path('M' + x + ' 74v76h150v-76', 's' + v[2] + ' w3') + path('M' + x + ' 74l-16 -16M' + (x + 150) + ' 74l16 -16', 's' + v[2] + ' w3') + box(x + 28, 94, 94, 36, v[2], 7) + text(x + 75, 118, v[1], 'tp mid', 'style="font-size:17px"') + text(x + 75, 172, v[0], 'tb mid', 'style="font-size:15px"'); });
    return o + path('M448 26C448 44 446 56 442 84', 'sb w2 flow') + text(462, 34, 'replaces it', 'tx') + text(434, 34, '79', 'tb end');
  };
  SC['code-decide'] = function () {
    var o = path('M30 95H300', 'smu', 'stroke-width="34"') + path('M400 95C470 95 470 42 560 42H640', 'smu', 'stroke-width="34"') + path('M400 95C470 95 470 148 560 148H640', 'smu', 'stroke-width="34"') + robot(120, 92, 1.15, 'a') + path('M350 40l66 55l-66 55l-66 -55z', 'panel') + path('M350 40l66 55l-66 55l-66 -55z', 'sa w3') + text(350, 91, 'battery', 'tb mid') + text(350, 108, '< 20 ?', 'tb mid');
    return o + path('M160 95H270', 'sa w2 flow') + path('M424 95C480 95 480 42 560 42H624', 'sok w2 flow') + path('M424 95C480 95 480 148 560 148H624', 'sb w2 dash') + text(446, 42, 'yes', 'tok mid') + text(446, 158, 'no', 'tb mid') + box(650, 22, 84, 40, 'ok', 8) + path('M676 28l-8 16h12l-6 14', 'spanel w2') + text(708, 47, 'dock', 'tp mid', 'style="font-size:12px"') + house(686, 142, 'b');
  };
  SC['code-loops'] = function () {
    var o = '', cx = 230, s = 62;
    o += box(cx - s, 95 - s, 2 * s, 2 * s, 'smu', 10, 'stroke-width="24"');
    [[cx - s, 95 - s, cx + s, 95 - s], [cx + s, 95 - s, cx + s, 95 + s], [cx + s, 95 + s, cx - s, 95 + s], [cx - s, 95 + s, cx - s, 95 - s]].forEach(function (e, i) { var dx = Math.sign(e[2] - e[0]), dy = Math.sign(e[3] - e[1]); o += arrow(e[0] + dx * 18, e[1] + dy * 18, e[2] - dx * 18, e[3] - dy * 18, 'sa w3 draw', delay(i * 0.5)); });
    o += robot(cx - s, 95 - s + 6, 0.85, 'a') + text(cx, 101, '4 times', 'tb mid', 'style="font-size:16px"') + box(400, 40, 280, 106, 'panel', 9) + box(400, 40, 280, 106, 'smu w2', 9);
    [['for side in range(4):', 0], ['roll(3)', 1], ['turn_right()', 1]].forEach(function (l, i) { o += (i ? box(424, 63 + i * 25, 3, 20, 'a', 1) : '') + text(418 + l[1] * 22, 72 + i * 26, l[0], i ? 'tb' : 'ta'); });
    return o + text(540, 172, 'three lines instead of eight', 'tx mid');
  };
  SC['code-funcs'] = function () {
    var o = box(70, 50, 52, 36, 'b', 7) + text(96, 74, '3', 'tp mid', 'style="font-size:18px"') + box(70, 108, 52, 36, 'b', 7) + text(96, 132, '4', 'tp mid', 'style="font-size:18px"') + path('M128 68C180 68 190 84 236 86M128 126C180 126 190 104 236 102', 'sb w3 flow') + box(244, 38, 240, 112, 'a', 14) + text(364, 72, 'area(width, height)', 'tp mid') + text(364, 104, 'width × height', 'tp mid', 'style="font-size:17px"') + map(3, function (i) { return '<circle cx="' + (326 + i * 38) + '" cy="130" r="8" class="spanel w3 spin" stroke-dasharray="6 4"/>'; });
    return o + path('M490 95H566', 'sok w3 flow') + box(574, 70, 76, 50, 'ok', 9) + text(612, 103, '12', 'tp mid', 'style="font-size:22px"') + text(96, 40, 'in', 'tx mid') + text(612, 60, 'out', 'tx mid') + text(364, 174, 'write it once, use it everywhere', 'tx mid') + path('M672 95h50', 'smu w2 dash');
  };
  SC['code-lists'] = function () {
    var W = ['bread', 'milk', 'post', 'tea', 'soap'], o = line(24, 142, 736, 142, 'sink w3') + robot(74, 106, 1.15, 'a') + path('M110 118h22', 'sink w3');
    W.forEach(function (w, i) { var x = 136 + i * 118; o += box(x, 76, 98, 52, i === 2 ? 'a' : 'mu', 7) + text(x + 49, 107, w, (i === 2 ? 'tp' : 'tb') + ' mid') + dot(x + 22, 134, 8, 'ink') + dot(x + 76, 134, 8, 'ink') + (i < 4 ? path('M' + (x + 98) + ' 118h20', 'sink w3') : '') + text(x + 49, 166, i, (i === 2 ? 'ta' : 'tx') + ' mid', 'style="font-size:15px"'); });
    return o + text(421, 36, 'parcels[2]', 'ta mid', 'style="font-size:16px"') + path('M421 44v24M415 60l6 9l6 -9', 'sa w2') + text(724, 36, 'counting starts at 0', 'tx end');
  };
  SC['code-dicts'] = function () {
    var D = [['mill', '(1, 4)'], ['school', '(6, 2)'], ['harbour', '(3, 7)'], ['farm', '(0, 5)'], ['station', '(4, 4)'], ['tower', '(7, 7)']], o = robot(70, 104, 1.4, 'a');
    o += path('M104 78C140 60 150 52 186 48', 'sa w2 flow') + text(120, 34, 'school?', 'ta mid');
    D.forEach(function (d, i) { var x = 196 + (i % 3) * 180, y = 26 + Math.floor(i / 3) * 72, hot = i === 1; if (hot) x = 376; o += box(x, y, 168, 60, hot ? 'a' : 'mu', 8, hot ? '' : '') + box(x + 12, y + 10, 76, 22, 'panel', 4) + text(x + 50, y + 26, d[0], 'tb mid') + dot(x + 144, y + 30, 5, hot ? 'panel' : 'mu3') + text(x + 24, y + 50, hot ? d[1] : '· · ·', hot ? 'tp' : 'tx'); });
    return o + text(466, 184, 'one look at the label, not one by one', 'tx mid');
  };
  SC['code-debug'] = function () {
    var o = '', P = [[60, 120], [150, 120], [240, 120], [330, 120], [420, 120]];
    P.forEach(function (p, i) { o += box(p[0] - 38, 100, 76, 40, i === 3 ? 'bad' : i < 3 ? 'ok' : 'mu', 7) + text(p[0], 125, 'line ' + (i + 1), (i < 4 ? 'tp' : 'tx') + ' mid', 'style="font-size:12px"'); });
    o += robot(330, 70, 1, 'a') + path('M318 34q12 -10 24 0', 'sbad w2') + dot(330, 120, 40, 'sink w3') + path('M358 148l26 26', 'sink', 'stroke-width="6"');
    o += box(490, 32, 240, 116, 'ink', 9);
    [['line 4', 'panel'], ['KeyError:', 'on-bad'], ["'scool'", 'on-bad']].forEach(function (l, i) { o += text(506, 62 + i * 27, l[0], '', 'style="fill:var(--' + l[1] + ');font-size:15px"'); });
    return o + text(610, 172, 'the message says where to look', 'tx mid') + text(150, 172, 'fine until here', 'tok mid');
  };
  SC['code-objects'] = function () {
    var o = box(30, 24, 190, 138, 'c', 8, 'opacity=".14"') + map(9, function (i) { return line(30 + i * 21, 24, 30 + i * 21, 162, 'sc w1', 'opacity=".25"') + (i < 7 ? line(30, 24 + i * 21, 220, 24 + i * 21, 'sc w1', 'opacity=".25"') : ''); }) + group(path('M0 -27V-36M-17 -27h34v25h-34zM-13 1h26v20h-26z', 'sc w2') + dot(0, -38, 3.6, 'sc w2') + dot(-7, -15, 3.8, 'sc w2') + dot(7, -15, 3.8, 'sc w2'), '', 'transform="translate(125 100) scale(1.55)"') + text(125, 182, 'class Robot', 'tb mid');
    [['Bit', 80, 'a', 60], ['Ada', 45, 'b', 95], ['Rex', 100, 'ok', 130]].forEach(function (r, i) { var x = 350 + i * 146; o += path('M224 93C270 93 280 ' + (80 + i * 6) + ' ' + (x - 40) + ' 84', 'sc w2 flow', 'opacity=".5"') + robot(x, 84, 1.3, r[2]) + text(x, 140, r[0], 'tb mid') + box(x - 34, 150, 68, 10, 'mu', 5) + box(x - 34, 150, 68 * r[1] / 100, 10, r[2], 5) + text(x, 178, 'battery ' + r[1], 'tx mid', 'style="font-size:11px"'); });
    return o;
  };
  SC['code-capstone'] = function () {
    var o = '', S = 26, X = function (c) { return 60 + c * S; }, Y = function (r) { return 8 + r * S; }, stops = [[4, 1], [9, 5], [15, 2], [21, 5]], walls = ['6,2', '6,3', '6,4', '12,3', '12,4', '12,5', '18,1', '18,2', '2,4', '3,4'], at = [0, 3], trail = [[0, 3]];
    range(24).forEach(function (c) { range(7).forEach(function (r) { o += box(X(c), Y(r), S - 2, S - 2, walls.indexOf(c + ',' + r) >= 0 ? 'mu3' : 'mu', 3, walls.indexOf(c + ',' + r) >= 0 ? '' : 'opacity=".55"'); }); });
    // the shortest way from stop to stop, found by breadth-first search
    stops.forEach(function (g) { var q = [at], from = {}; from[at] = null; while (q.length) { var u = q.shift(); if (u[0] === g[0] && u[1] === g[1]) break; [[1, 0], [0, 1], [0, -1], [-1, 0]].forEach(function (d) { var v = [u[0] + d[0], u[1] + d[1]]; if (v[0] < 0 || v[1] < 0 || v[0] > 23 || v[1] > 6 || v in from || walls.indexOf(v.join(',')) >= 0) return; from[v] = u; q.push(v); }); } var w = [], p = g; while (from[p]) { w.unshift(p); p = from[p]; } trail = trail.concat(w); at = g; });
    o += path(poly(trail.map(function (p) { return [X(p[0]) + S / 2 - 1, Y(p[1]) + S / 2 - 1]; })), 'sa w3 draw');
    stops.forEach(function (g, i) { o += house(X(g[0]) + 12, Y(g[1]) + 10, ['b', 'c', 'ok', 'b'][i]); });
    return o + robot(X(0) + 12, Y(3) + 14, 0.75, 'a');
  };

  /* ---------- Python ---------- */
  SC['py-start'] = function () {
    var o = box(28, 22, 330, 146, 'ink', 10) + map(3, function (i) { return dot(44 + i * 14, 36, 4, ['bad', 'warn', 'ok'][i]); });
    [['>>> 2 ** 100', 0], ['1267650600228229401496703205376', 1], ['>>> "ha" * 3', 0], ["'hahaha'", 1]].forEach(function (l, i) { o += text(44, 66 + i * 24, l[0], 'pop', 'style="--d:' + n(i * 0.5) + 's;fill:var(--' + (l[1] ? 'on-ok' : 'panel') + ')"'); });
    [['this project', 'a'], ['that project', 'b']].forEach(function (p, i) { var y = 30 + i * 74; o += box(420, y, 310, 62, 'panel', 9) + box(420, y, 310, 62, 's' + p[1] + ' w2 dash', 9) + text(436, y + 24, p[0], 'tb') + box(436, y + 34, 74, 18, p[1], 5) + text(473, y + 47, '.venv', 'tp mid', 'style="font-size:12px"') + map(4, function (k) { return box(522 + k * 48, y + 34, 42, 18, p[1], 5, 'opacity="' + n(0.3 + k * 0.12) + '"'); }); });
    return o + path('M362 95C390 95 390 61 414 61M362 95C390 95 390 135 414 135', 'smu w2');
  };
  SC['py-basics'] = function () {
    var W = 'packet'.split(''), o = '';
    W.forEach(function (c, i) { var x = 60 + i * 72, hot = i > 0 && i < 4; o += box(x, 62, 64, 64, hot ? 'a' : 'mu', 9) + text(x + 32, 104, c, (hot ? 'tp' : 'tb') + ' mid', 'style="font-size:28px"') + text(x + 32, 50, i, 'tx mid') + text(x + 32, 148, i - 6, 'tx mid'); });
    return o + path('M132 136v28h208v-28', 'sa w3') + arrow(500, 94, 552, 94, 'sa w2 flow') + box(560, 62, 172, 64, 'a', 9) + text(646, 103, "'ack'", 'tp mid', 'style="font-size:24px"') + text(646, 150, 'word[1:4]', 'ta mid', 'style="font-size:15px"') + text(236, 184, 'from 1 up to, but not including, 4', 'tx mid');
  };
  SC['py-flow'] = function () {
    var o = box(300, 40, 130, 110, 'a', 14) + text(365, 78, 'if n % 2:', 'tp mid') + path('M330 98h70l-22 24v16h-26v-16z', 'panel', 'opacity=".85"');
    range(9).forEach(function (i) { var y = 22 + (i % 3) * 52, x = 40 + Math.floor(i / 3) * 74 + (i % 3) * 14, v = i + 1; o += dot(x + 20, y + 20, 18, v % 2 ? 'b' : 'mu3') + text(x + 20, y + 25, v, (v % 2 ? 'tp' : 'tb') + ' mid'); if (Math.floor(i / 3) === 2) o += path('M' + (x + 42) + ' ' + (y + 20) + 'C270 ' + (y + 20) + ' 270 95 296 95', 'smu w2 flow'); });
    [1, 3, 5, 7, 9].forEach(function (v, i) { o += group(dot(500 + i * 50, 70, 18, 'b') + text(500 + i * 50, 75, v, 'tp mid'), 'pop', delay(0.3 + i * 0.25)); });
    [2, 4, 6, 8].forEach(function (v, i) { o += dot(500 + i * 50, 140, 12, 'mu') + text(500 + i * 50, 144.5, v, 'tx mid', 'style="font-size:11px"'); });
    return o + path('M434 82C456 76 460 70 474 70', 'sb w3') + path('M434 112C456 130 460 140 480 140', 'smu w2 dash') + text(740, 145, 'skipped', 'tx end');
  };
  SC['py-data'] = function () {
    var o = '', T = [['list', 94], ['tuple', 284], ['dict', 476], ['set', 664]];
    range(4).forEach(function (i) { o += box(30 + i * 34, 62, 30, 44, 'a', 5) + text(45 + i * 34, 90, [22, 80, 80, 443][i], 'tp mid', 'style="font-size:11px"'); }); o += path('M172 84h16M182 78l7 6l-7 6', 'sa w2');
    range(2).forEach(function (i) { o += box(232 + i * 52, 62, 50, 44, 'b', 5) + text(257 + i * 52, 89, ['"pi"', '22'][i], 'tp mid'); }); o += lock(284, 40, 'mu3');
    range(3).forEach(function (i) { var y = 40 + i * 34; o += box(404, y, 62, 26, 'c', 5) + text(435, y + 17.5, ['pi', 'nas', 'tv'][i], 'tp mid') + arrow(470, y + 13, 492, y + 13, 'sc w2') + box(496, y, 56, 26, 'mu', 5) + text(524, y + 17.5, ['.50', '.60', '.70'][i], 'tb mid'); });
    [[640, 62], [690, 66], [664, 104]].forEach(function (p, i) { o += dot(p[0], p[1], 21, 'ok') + text(p[0], p[1] + 4.5, [22, 80, 443][i], 'tp mid', 'style="font-size:12px"'); }); o += dot(664, 80, 60, 'sok w2 dash');
    return o + T.map(function (t, i) { return text(t[1], 164, t[0], 'tb mid', 'style="font-size:15px"') + text(t[1], 182, ['in order, may change', 'in order, fixed', 'a name for each', 'each only once'][i], 'tx mid', 'style="font-size:11px"'); }).join('');
  };
  SC['py-files'] = function () {
    var o = doc(28, 20, 170, 138, 0, 'sa'), L = ['12:01 pi    ok', '12:01 nas   DOWN', '12:02 pi    ok', '12:02 tv    ok', '12:03 nas   DOWN'];
    L.forEach(function (l, i) { var hot = l.indexOf('DOWN') > 0; if (hot) o += box(36, 40 + i * 22, 140, 18, 'bad', 4, 'opacity=".18"'); o += text(42, 53 + i * 22, l, hot ? 'tb' : 'tx', 'xml:space="preserve" style="font-size:11.5px"'); });
    o += arrow(208, 90, 246, 90, 'sa w2 flow') + box(254, 62, 236, 56, 'a', 9) + text(372, 86, 'r"(\\d\\d:\\d\\d) (\\w+) +DOWN"', 'tp mid', 'style="font-size:11.5px"') + text(372, 106, 'a pattern with two groups', 'tp mid', 'style="font-size:12px"') + arrow(500, 90, 538, 90, 'sa w2 flow');
    range(3).forEach(function (r) { range(2).forEach(function (c) { o += box(548 + c * 92, 46 + r * 32, 88, 27, r ? 'mu' : 'b', 4) + text(592 + c * 92, 64 + r * 32, [['time', 'who'], ['12:01', 'nas'], ['12:03', 'nas']][r][c], (r ? 'tb' : 'tp') + ' mid'); }); });
    return o + text(113, 178, 'text goes in', 'tx mid') + text(638, 178, 'records come out', 'tx mid');
  };
  SC['py-errors'] = function () {
    var S = [['main()', 44, 'mu'], ['load(path)', 82, 'mu'], ['parse(line)', 120, 'mu'], ['int("abc")', 158, 'bad']], o = '';
    S.forEach(function (s, i) { var x = 50 + i * 38; o += box(x, s[1] - 15, 172, 30, s[2], 7) + text(x + 86, s[1] + 5, s[0], (s[2] === 'mu' ? 'tb' : 'tp') + ' mid'); if (i < 3) o += path('M' + (x + 20) + ' ' + (s[1] + 15) + 'v12a11 11 0 0 0 11 11h4', 'smu w2'); });
    o += path('M340 158C400 158 400 130 340 122', 'sbad w3 flow') + path('M302 120C390 120 390 92 306 84', 'sbad w3 flow') + text(410, 150, 'ValueError', 'tbad');
    o += path('M264 82C330 82 350 64 452 64', 'sok w3 draw') + box(456, 30, 270, 70, 'panel', 9) + box(456, 30, 270, 70, 'sok w2', 9) + text(472, 56, 'except ValueError:', 'tok') + text(496, 82, 'skip the line, count it', 'tb');
    return o + tick(690, 140) + text(676, 145, 'the test expects it', 'tok end');
  };
  SC['py-modules'] = function () {
    // the order of sys.path: the folder of the script, the standard library, then the installed packages
    var o = box(26, 76, 150, 40, 'ink', 8) + text(101, 101, 'import json', '', 'text-anchor="middle" style="fill:var(--panel);font-size:14px"') + path('M180 96H222', 'sa w2 flow'), F = [['your folder', 'no json here', 0], ['standard library', '', 1], ['.venv packages', 'not asked', 2]];
    F.forEach(function (f, i) { var x = 230 + i * 172, on = f[2] === 1; o += path('M' + x + ' 50h48l10 10h92v82h-150z', on ? 'a' : 'mu') + text(x + 75, 126, f[0], (on ? 'tp' : 'tb') + ' mid') + (on ? box(x + 52, 74, 46, 32, 'panel', 4) + text(x + 75, 95, 'json', 'ta mid') : text(x + 75, 96, f[1], 'tx mid', 'style="font-size:12px"')); if (i < 1) o += arrow(x + 128, 36, x + 218, 36, 'smu w2'); });
    return o + tick(478, 38) + text(478, 172, 'the first match wins', 'tok mid');
  };
  SC['py-oop'] = function () {
    // a generator pipeline: a line moves only when the end asks for it
    var S = [['read_lines', 'mu'], ['only_404', 'a'], ['client_ip', 'b'], ['Counter', 'ok']], o = '';
    S.forEach(function (s, i) { var x = 34 + i * 184; o += box(x, 58, 140, 60, s[1], 11) + text(x + 70, 93, s[0], (i ? 'tp' : 'tb') + ' mid') + (i < 3 ? arrow(x + 146, 76, x + 178, 76, 'sink w2 flow') + arrow(x + 178, 102, x + 146, 102, 'sc w2 flow') : ''); });
    range(14).forEach(function (i) { o += box(42 + (i % 7) * 18, 130 + Math.floor(i / 7) * 14, 15, 9, i % 5 === 2 ? 'a' : 'mu3', 2); });
    o += map(3, function (i) { return box(244 + i * 32, 130, 26, 9, 'a', 2); }) + map(3, function (i) { return box(430 + i * 32, 130, 26, 9, 'b', 2); }) + map(3, function (i) { return box(604, 130 + i * 14, [70, 44, 22][i], 10, 'ok', 2); });
    return o + text(380, 32, 'values go to the right', 'tx mid') + text(380, 180, '“next, please” goes to the left', 'tx mid', 'style="fill:var(--c)"');
  };
  SC.structures = function () {
    var o = '', T = [['array', 96], ['heap', 284], ['hash table', 478], ['trie', 664]];
    range(7).forEach(function (i) { o += box(24 + i * 22, 76, 19, 36, 'a', 3, 'opacity="' + n(0.45 + i * 0.08) + '"'); });
    var H = [2, 5, 3, 9, 6, 8, 4], P = [[284, 34], [240, 80], [328, 80], [216, 126], [264, 126], [304, 126], [352, 126]]; range(6).forEach(function (i) { var a = P[Math.floor(i / 2)], b = P[i + 1]; o += line(a[0], a[1], b[0], b[1], 'smu w2'); }); P.forEach(function (p, i) { o += dot(p[0], p[1], 14, i ? 'b' : 'ok') + text(p[0], p[1] + 5, H[i], 'tp mid'); });
    range(7).forEach(function (i) { o += box(406, 24 + i * 18, 26, 15, 'mu', 2) + map([1, 0, 2, 1, 0, 1, 0][i], function (k) { return line(432 + k * 46, 31.5 + i * 18, 446 + k * 46, 31.5 + i * 18, 'smu w2') + box(446 + k * 46, 24 + i * 18, 32, 15, 'c', 3); }); });
    var Q = [[664, 26, ''], [616, 66, 't'], [712, 66, 'i'], [590, 108, 'e'], [642, 108, 'o'], [712, 108, 'n'], [566, 146, 'a'], [614, 146, 'n']]; [[0, 1], [0, 2], [1, 3], [1, 4], [2, 5], [3, 6], [3, 7]].forEach(function (e) { o += line(Q[e[0]][0], Q[e[0]][1], Q[e[1]][0], Q[e[1]][1], 'smu w2'); }); Q.forEach(function (q, i) { o += dot(q[0], q[1], 12, i ? 'a' : 'mu3') + text(q[0], q[1] + 4.5, q[2], 'tp mid'); });
    return o + T.map(function (t, i) { return text(t[1], 178, t[0], 'tb mid'); }).join('');
  };
  SC.algorithms = function () {
    // merge sort, seen five times: the runs double in length until everything is in order
    var R = rnd(27), k = 32, v = range(k), i, o = '', step = 1; for (i = k - 1; i > 0; i--) { var j = Math.floor(R() * (i + 1)), t = v[i]; v[i] = v[j]; v[j] = t; }
    range(5).forEach(function (f) {
      var x0 = 26 + f * 146; v.forEach(function (h, q) { o += box(x0 + q * 3.95, 150 - (h + 2) * 3.7, 3.1, (h + 2) * 3.7, Math.floor(q / step) % 2 && step < k ? 'b' : 'a', 1, 'opacity=".9"'); });
      o += text(x0 + 63, 172, f === 4 ? 'in order' : 'runs of ' + step, (f === 4 ? 'tok' : 'tx') + ' mid') + (f < 4 ? arrow(x0 + 129, 95, x0 + 143, 95, 'smu w2') : '');
      var to = f === 3 ? k : step * [2, 2, 4][f], s; for (s = 0; s < k; s += to) { v.splice.apply(v, [s, to].concat(v.slice(s, s + to).sort(function (a, b) { return a - b; }))); } step = to;
    });
    return o;
  };
  SC['py-net'] = function () {
    var o = box(28, 56, 130, 78, 'a', 11) + text(93, 90, 'your script', 'tp mid') + text(93, 110, '8 threads', 'tp mid', 'style="font-size:12px"'), P = [[22, 1], [25, 0], [53, 0], [80, 1], [110, 0], [443, 1], [3306, 0], [8000, 1]];
    P.forEach(function (p, i) { var y = 14 + i * 21.5; o += path('M158 95C260 95 260 ' + n(y + 8) + ' 372 ' + n(y + 8), (p[1] ? 'sok' : 'smu') + ' w2' + (p[1] ? ' flow' : '')) + (p[1] ? '' : dot(366, y + 8, 3, 'bad')) + box(378, y, 66, 17, p[1] ? 'ok' : 'mu', 4) + text(411, y + 13, p[0], (p[1] ? 'tp' : 'tx') + ' mid', 'style="font-size:12px"'); });
    o += path('M448 23C510 23 520 60 566 60M448 87C510 87 520 78 566 78M448 130C510 130 520 100 566 98M448 173C510 173 520 124 566 118', 'sok w2');
    return o + box(570, 36, 160, 118, 'ink', 9) + ['22    ssh', '80    http', '443   https', '8000  http'].map(function (s, i) { return text(586, 64 + i * 24, s, '', 'xml:space="preserve" style="fill:var(--panel)"'); }).join('');
  };
})();
