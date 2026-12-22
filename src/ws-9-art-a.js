/* Opening pictures, part 1: the drawing kit and the data chapters (widget art, argument id).
   Every scene is computed from the thing it shows: the clusters come from k-means, the tree from real splits, the bells from falling
   balls. A scene returns SVG for a canvas of 760 by 190. Colours come from the theme: a is the colour of the part, b its partner. */
(function () {
  'use strict';
  var W = window.__widgets = window.__widgets || {}, SC = {};

  /* ---------- kit ---------- */
  function n(v) { return Math.round(v * 10) / 10; }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function rnd(seed) { return function () { seed = (seed + 0x6D2B79F5) | 0; var t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function gauss(R) { return Math.sqrt(-2 * Math.log(1 - R())) * Math.cos(2 * Math.PI * R()); }
  function range(k) { var o = []; for (var i = 0; i < k; i++) o.push(i); return o; }
  function map(k, f) { return range(k).map(f).join(''); }
  // more: extra attributes, for instance 'opacity=".4"' or 'style="--d:.3s"'
  function tag(name, attrs, cls, more, inner) { return '<' + name + ' ' + attrs + ' class="' + cls + '"' + (more ? ' ' + more : '') + (inner === undefined ? '/>' : '>' + inner + '</' + name + '>'); }
  function dot(x, y, r, cls, more) { return tag('circle', 'cx="' + n(x) + '" cy="' + n(y) + '" r="' + n(r) + '"', cls, more); }
  function box(x, y, w, h, cls, rx, more) { return tag('rect', 'x="' + n(x) + '" y="' + n(y) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + (rx === undefined ? 4 : rx) + '"', cls, more); }
  function line(x1, y1, x2, y2, cls, more) { return tag('path', 'd="M' + n(x1) + ' ' + n(y1) + 'L' + n(x2) + ' ' + n(y2) + '"', cls, more); }
  function path(d, cls, more) { return tag('path', 'd="' + d + '"', cls, more); }
  function text(x, y, s, cls, more) { return String(s).trim() === '' ? '' : tag('text', 'x="' + n(x) + '" y="' + n(y) + '"', cls || 'tx', more, esc(s)); }
  function group(inner, cls, more) { return tag('g', '', cls, more, inner); }
  function poly(pts, close) { return 'M' + pts.map(function (p) { return n(p[0]) + ' ' + n(p[1]); }).join('L') + (close ? 'Z' : ''); }
  // a smooth line through the points (Catmull-Rom)
  function curve(pts) {
    var d = 'M' + n(pts[0][0]) + ' ' + n(pts[0][1]);
    for (var i = 0; i + 1 < pts.length; i++) {
      var a = pts[i - 1] || pts[i], b = pts[i], c = pts[i + 1], e = pts[i + 2] || c;
      d += 'C' + n(b[0] + (c[0] - a[0]) / 6) + ' ' + n(b[1] + (c[1] - a[1]) / 6) + ' ' + n(c[0] - (e[0] - b[0]) / 6) + ' ' + n(c[1] - (e[1] - b[1]) / 6) + ' ' + n(c[0]) + ' ' + n(c[1]);
    }
    return d;
  }
  function arc(x1, y1, x2, y2, bend) { var mx = (x1 + x2) / 2, my = (y1 + y2) / 2, dx = x2 - x1, dy = y2 - y1; return 'M' + n(x1) + ' ' + n(y1) + 'Q' + n(mx - dy * bend) + ' ' + n(my + dx * bend) + ' ' + n(x2) + ' ' + n(y2); }
  // an arrow: a line and a small head
  function arrow(x1, y1, x2, y2, cls, more) { var a = Math.atan2(y2 - y1, x2 - x1), s = 7, q = 0.45; return line(x1, y1, x2, y2, cls, more) + path(poly([[x2 - s * Math.cos(a - q), y2 - s * Math.sin(a - q)], [x2, y2], [x2 - s * Math.cos(a + q), y2 - s * Math.sin(a + q)]]), cls.replace(/\bflow\b/, ''), more); }
  function delay(s) { return 'style="--d:' + n(s) + 's"'; }
  // small things that turn up in many scenes
  function cross(x, y, r, cls) { return path('M' + n(x - r) + ' ' + n(y - r) + 'L' + n(x + r) + ' ' + n(y + r) + 'M' + n(x + r) + ' ' + n(y - r) + 'L' + n(x - r) + ' ' + n(y + r), cls || 'sbad w3'); }
  function tick(x, y, cls) { return path('M' + n(x - 7) + ' ' + n(y) + 'l5 6l10 -13', cls || 'sok w3'); }
  function lock(x, y, cls) { return path('M' + n(x - 6) + ' ' + n(y) + 'v-6a6 6 0 0 1 12 0v6', 's' + cls + ' w2') + box(x - 9, y, 18, 14, cls, 3); }
  function key(x, y, cls, flip) { var d = flip ? -1 : 1; return dot(x, y, 8, cls + ' w3 ring') + path('M' + (x + 8 * d) + ' ' + y + 'h' + 22 * d + 'm' + -6 * d + ' 0v7m' + -7 * d + ' -7v5', cls + ' w3'); }
  function doc(x, y, w, h, k, cls) { return path('M' + x + ' ' + y + 'h' + (w - 11) + 'l11 11v' + (h - 11) + 'h-' + w + 'z', 'panel') + path('M' + x + ' ' + y + 'h' + (w - 11) + 'l11 11v' + (h - 11) + 'h-' + w + 'zM' + (x + w - 11) + ' ' + y + 'v11h11', (cls || 'smu') + ' w2') + map(k, function (i) { return box(x + 8, y + 18 + i * 10.5, w - 16 - (i * 17) % 21, 4.6, 'mu', 2.3); }); }
  function laptop(x, y, cls) { return box(x - 30, y - 22, 60, 38, cls, 4) + box(x - 25, y - 17, 50, 28, 'panel', 2) + path('M' + (x - 38) + ' ' + (y + 20) + 'h76l-5 6h-66z', cls); }
  function server(x, y, cls) { return map(3, function (i) { return box(x - 24, y - 24 + i * 17, 48, 14, cls, 3) + dot(x + 16, y - 17 + i * 17, 2.2, 'panel') + box(x - 18, y - 19 + i * 17, 18, 4, 'panel', 2, 'opacity=".6"'); }); }
  function person(x, y, cls) { return dot(x, y - 13, 9, cls) + path('M' + (x - 16) + ' ' + (y + 18) + 'a16 18 0 0 1 32 0z', cls); }
  // Bit, the robot of the Learn to Code part
  function robot(x, y, s, cls) { return group(line(0, -27, 0, -36, 's' + cls + ' w3') + dot(0, -38, 3.6, 'b') + box(-17, -27, 34, 25, cls, 8) + dot(-7, -15, 3.8, 'panel') + dot(7, -15, 3.8, 'panel') + box(-13, 1, 26, 20, cls, 6) + dot(-9, 24, 4.4, 'ink') + dot(9, 24, 4.4, 'ink'), '', 'transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + s + ')"'); }
  window.__art = { SC: SC, n: n, rnd: rnd, gauss: gauss, range: range, map: map, dot: dot, box: box, line: line, path: path, text: text, group: group, poly: poly, curve: curve, arc: arc, arrow: arrow, delay: delay, tag: tag, cross: cross, tick: tick, lock: lock, key: key, doc: doc, laptop: laptop, server: server, person: person, robot: robot };

  /* ---------- data ---------- */
  SC.csv = function () {
    var R = rnd(11), o = '', bad = 4;
    range(7).forEach(function (i) {
      var x = 26, y = 24 + i * 21;
      range(4).forEach(function (f) {
        var len = 3 + Math.floor(R() * 5), q = i === bad && f === 1;
        range(len).forEach(function (k) { o += q && k === 2 ? dot(x + 3, y + 9, 3, 'bad') : box(x, y, 6.5, 10, q ? 'bad' : 'mu', 1.5, q ? 'opacity=".55"' : ''); x += 9; });
        if (f < 3) { o += dot(x + 3, y + 9, 2.6, 'a'); x += 11; }
      });
    });
    o += arrow(300, 95, 366, 95, 'sa w2 flow');
    range(7).forEach(function (i) {
      var y = 20 + i * 21, k = i === bad ? 5 : 4;
      range(k).forEach(function (f) { o += box(396 + f * 70, y, 66, 17, i === 0 ? 'a' : i === bad && f > 0 ? 'bad' : 'mu', 3, 'opacity="' + (i === 0 ? 0.9 : i === bad && f > 0 ? 0.55 : 0.8) + '"'); });
    });
    return o;
  };

  SC.sql = function () {
    var keys = ['a', 'b', 'c', 'mu3'], left = [0, 1, 2, 3], right = [1, 0, 2, 0, 1, 1, 0], o = '';
    left.forEach(function (k, i) { var y = 34 + i * 34; o += box(60, y, 150, 24, 'mu', 4) + box(60, y, 26, 24, keys[k], 4) + box(96, y + 8, 62 - i * 7, 8, 'ink', 4, 'opacity=".28"'); });
    right.forEach(function (k, j) {
      var y = 14 + j * 24, i = left.indexOf(k);
      o += path('M210 ' + (46 + i * 34) + 'C330 ' + (46 + i * 34) + ' 400 ' + (y + 9) + ' 520 ' + (y + 9), 's' + keys[k] + ' w2 draw', 'opacity=".75" ' + delay(j * 0.12));
      o += box(520, y, 180, 18, 'mu', 4) + box(520, y, 22, 18, keys[k], 4) + box(552, y + 6, 40 + (j * 37) % 60, 6, 'ink', 3, 'opacity=".28"') + box(664, y + 6, 24, 6, 'ink', 3, 'opacity=".28"');
    });
    return o + path('M216 148h26', 'smu w2 dash') + text(250, 152, 'no partner');
  };

  SC['sql-analytics'] = function () {
    var R = rnd(5), pts = [], avg = [], x0 = 30, dx = 700 / 167, v = [];
    range(168).forEach(function (h) { var day = Math.floor(h / 12), y = 60 + 22 * Math.sin(h / 12 * 2 * Math.PI) + (day > 6 ? (day - 6) * 7 : 0) + gauss(R) * 5; v.push(y); });
    v.forEach(function (y, i) { pts.push([x0 + i * dx, 170 - y]); if (i >= 36) avg.push([x0 + i * dx, 170 - v.slice(i - 36, i + 1).reduce(function (s, q) { return s + q; }, 0) / 37]); });
    return group(box(0, 12, 37 * dx, 166, 'a', 6, 'opacity=".14"') + line(37 * dx, 12, 37 * dx, 178, 'sa w2'), 'slide', 'style="--sx:' + n(x0) + 'px;--ex:' + n(x0 + 131 * dx) + 'px"') +
      path(curve(pts.filter(function (_, i) { return i % 2 === 0; })), 'smu w1', 'opacity="1"') + map(56, function (i) { var p = pts[i * 3]; return dot(p[0], p[1], 1.9, 'ink', 'opacity=".45"'); }) + path(curve(avg.filter(function (_, i) { return i % 6 === 0; })), 'sa w3 draw');
  };

  SC['db-engine'] = function () {
    var o = '', leaves = 24, hot = 17, x = function (i) { return 34 + i * 30.2; }, mid = [0, 1, 2, 3, 4, 5].map(function (i) { return x(i * 4 + 1.5) + 11; }), m = Math.floor(hot / 4);
    mid.forEach(function (q, i) { o += path('M380 34C380 62 ' + n(q) + ' 52 ' + n(q) + ' 78', (i === m ? 'sa w3 draw' : 'smu w1')); });
    range(leaves).forEach(function (i) { var on = i === hot; o += path('M' + n(mid[Math.floor(i / 4)]) + ' 98C' + n(mid[Math.floor(i / 4)]) + ' 122 ' + n(x(i) + 11) + ' 118 ' + n(x(i) + 11) + ' 138', on ? 'sa w3 draw' : 'smu w1', on ? delay(0.6) : ''); });
    o += box(330, 14, 100, 20, 'a', 5);
    mid.forEach(function (q, i) { o += box(q - 34, 78, 68, 20, i === m ? 'a' : 'mu', 5) + map(3, function (k) { return line(q - 17 + k * 17, 82, q - 17 + k * 17, 94, 'spanel w1'); }); });
    range(leaves).forEach(function (i) { o += box(x(i), 138, 22, 32, i === hot ? 'a' : 'mu', 3) + map(4, function (k) { return line(x(i) + 5, 145 + k * 6, x(i) + 17, 145 + k * 6, 'spanel w1'); }) + (i < leaves - 1 ? line(x(i) + 22, 154, x(i + 1), 154, 'smu w1') : ''); });
    return o + map(3, function (k) { return line(347 + k * 33, 18, 347 + k * 33, 30, 'spanel w1'); });
  };

  SC['db-tx'] = function () {
    var o = '', A = [[86, 'read 1'], [330, 'write 0'], [590, 'commit']], B = [[180, 'read 1'], [450, 'write 0'], [680, 'commit']];
    o += text(16, 50, 'A', 'tb') + text(16, 150, 'B', 'tb') + line(34, 45, 744, 45, 'smu w2') + line(34, 145, 744, 145, 'smu w2');
    A.forEach(function (e, i) { o += box(e[0] - 42, 30, 84, 30, i === 1 ? 'bad' : 'a', 15) + text(e[0], 50, e[1], 'tp mid') + (i === 1 ? line(e[0] - 34, 45, e[0] + 34, 45, 'spanel w2') : ''); });
    B.forEach(function (e, i) { o += box(e[0] - 42, 130, 84, 30, 'b', 15) + text(e[0], 150, e[1], 'tp mid'); });
    o += box(352, 86, 56, 24, 'mu', 5) + text(380, 103, '1 seat', 'tx mid');
    o += path('M352 92C250 80 130 90 96 62', 'sa w2 flow') + path('M352 104C300 118 230 112 196 128', 'sb w2 flow') + path('M335 62C340 76 350 80 360 85', 'sbad w2 flow') + path('M440 128C430 118 415 112 400 110', 'sb w3 flow');
    return o + text(530, 101, 'sold twice', 'tbad');
  };

  SC.datascience = function () {
    var R = rnd(21), P = [], o = '';
    range(74).forEach(function () { var x = Math.max(-2.3, Math.min(2.3, gauss(R))); P.push([x, Math.max(-2.3, Math.min(2.1, 0.72 * x + gauss(R) * 0.5))]); });
    var X = function (v) { return 330 + v * 108; }, Y = function (v) { return 104 - v * 32; }, sx = 0, sy = 0, sxy = 0, sxx = 0, k = P.length;
    P.forEach(function (p) { sx += p[0]; sy += p[1]; sxy += p[0] * p[1]; sxx += p[0] * p[0]; });
    var b = (k * sxy - sx * sy) / (k * sxx - sx * sx), a = (sy - b * sx) / k, hx = range(18).map(function () { return 0; }), hy = range(9).map(function () { return 0; });
    P.forEach(function (p) { hx[Math.max(0, Math.min(17, Math.floor((p[0] + 2.4) / 4.8 * 18)))]++; hy[Math.max(0, Math.min(8, Math.floor((p[1] + 2.4) / 4.8 * 9)))]++; });
    hx.forEach(function (c, i) { o += box(X(-2.4) + i * 28.8 + 1, 28 - c * 1.9, 26, c * 1.9, 'a', 2, 'opacity=".45"'); });
    hy.forEach(function (c, i) { o += box(612, Y(-2.4 + (i + 1) * 4.8 / 9) + 1, c * 4, 15, 'b', 2, 'opacity=".5"'); });
    P.forEach(function (p) { o += line(X(p[0]), Y(p[1]), X(p[0]), Y(a + b * p[0]), 'sb w1', 'opacity=".4"'); });
    P.forEach(function (p) { o += dot(X(p[0]), Y(p[1]), 3.4, 'a'); });
    return o + line(X(-2.5), Y(a - 2.5 * b), X(2.5), Y(a + 2.5 * b), 'sink w2 draw') + line(60, 184, 606, 184, 'smu w1') + line(60, 34, 60, 184, 'smu w1');
  };

  SC.stats = function () {
    var R = rnd(8), rows = 9, o = '', bins = range(rows + 1).map(function () { return 0; }), cx = 200, dx = 30, trail;
    range(rows).forEach(function (r) { range(r + 1).forEach(function (k) { o += dot(cx + (k - r / 2) * dx, 26 + r * 15, 2.4, 'ink', 'opacity=".45"'); }); });
    range(260).forEach(function (b) { var k = 0, pts = [[cx, 10]]; range(rows).forEach(function (r) { var right = R() < 0.5; k += right ? 1 : 0; pts.push([cx + (k - (r + 1) / 2) * dx, 33 + r * 15]); }); bins[k]++; if (b === 7) trail = pts; });
    o += path(curve(trail), 'sa w2 draw') + dot(cx, 10, 5, 'a');
    bins.forEach(function (c, k) { o += box(cx + (k - rows / 2) * dx - 11, 184 - c * 0.42, 22, c * 0.42, 'a', 2, 'opacity=".8"'); });
    // the same counts, turned into a curve with its middle 95%
    var X = function (z) { return 545 + z * 52; }, bell = function (z) { return 168 - 132 * Math.exp(-z * z / 2); }, full = range(71).map(function (i) { return -3.5 + i * 0.1; }), mid = full.filter(function (z) { return Math.abs(z) <= 1.96; });
    o += path(poly([[X(-1.9), 168]].concat(mid.map(function (z) { return [X(z), bell(z)]; }), [[X(1.9), 168]]), true), 'a', 'opacity=".2"') + path(poly(full.map(function (z) { return [X(z), bell(z)]; })), 'sa w3 draw') + line(X(-3.6), 168, X(3.6), 168, 'smu w1');
    return o + line(X(-1.96), 176, X(1.96), 176, 'sb w2') + line(X(-1.96), 171, X(-1.96), 181, 'sb w2') + line(X(1.96), 171, X(1.96), 181, 'sb w2') + text(X(0), 120, '95%', 'tb mid') + arrow(356, 100, 392, 100, 'smu w2');
  };

  SC.datamining = function () {
    var names = ['bread', 'butter', 'milk', 'tea', 'beer', 'crisps', 'nappies', 'soap'], pos = [[150, 60], [262, 112], [372, 52], [470, 122], [588, 56], [676, 112], [556, 138], [84, 128]], freq = [15, 13, 16, 8, 10, 9, 11, 6],
      E = [[0, 1, 9], [0, 2, 4], [1, 2, 3], [2, 3, 3], [4, 5, 7], [4, 6, 6], [2, 6, 2], [0, 7, 1], [3, 1, 1], [5, 6, 2], [2, 4, 1]], o = '';
    E.forEach(function (e) { var p = pos[e[0]], q = pos[e[1]], hot = e[2] > 5; o += path(arc(p[0], p[1], q[0], q[1], 0.12), (hot ? 'sa' : 'smu') + (hot ? ' draw' : ''), 'stroke-width="' + (e[2] * 0.85 + 0.6) + '"' + (hot ? '' : ' opacity="1"')); });
    pos.forEach(function (p, i) { o += dot(p[0], p[1], freq[i] + 5, 'panel') + dot(p[0], p[1], freq[i] + 3, E.some(function (e) { return e[2] > 5 && (e[0] === i || e[1] === i); }) ? 'a' : 'mu3') + text(p[0], i > 5 || i === 1 ? p[1] + freq[i] + 19 : p[1] - freq[i] - 9, names[i], 'tx mid'); });
    return o;
  };

  SC['data-stream'] = function () {
    var R = rnd(3), o = '', keep = [];
    range(150).forEach(function (i) { var x = 20 + R() * 330, s = 1 - (x - 20) / 330, y = 95 + (R() - 0.5) * (40 + 130 * s); o += dot(x, y, 1.6 + R() * 2.4, i % 9 === 0 ? 'b' : 'a', 'opacity="' + n(0.3 + R() * 0.6) + '"'); });
    o += path('M356 58L416 86V104L356 132', 'sink w2') + path('M20 95H350', 'sa w1 flow', 'opacity=".5"');
    range(8).forEach(function (i) { var h = [3, 5, 2, 6, 4, 3, 7, 4][i], x = 470 + i * 32; keep.push(x); o += path('M416 95C452 95 ' + (x + 11) + ' ' + (62 - i * 3) + ' ' + (x + 11) + ' ' + (146 - h * 13), 'sa w1 flow', 'opacity=".6"') + box(x, 152 - h * 13, 22, h * 13, 'a', 3, 'opacity="' + n(0.45 + h * 0.07) + '"') + text(x + 11, 170, h, 'tx mid'); });
    return o + line(464, 153, 730, 153, 'smu w1') + text(640, 20, '8 small numbers', 'tx mid') + text(185, 184, 'billions of events', 'tx mid');
  };

  SC.ml = function () {
    var R = rnd(17), o = '', f = function (x) { return 95 + 42 * Math.sin((x - 60) / 96) + (x - 380) * 0.02; }, pts = [];
    range(130).forEach(function () { var x = 40 + R() * 680, y = 14 + R() * 162, d = y - f(x); if (Math.abs(d) < 9) return; pts.push([x, y, d > 0 !== (R() < 0.03)]); });
    var top = range(35).map(function (i) { return [40 + i * 20, f(40 + i * 20)]; });
    o += path(curve(top) + 'L720 182L40 182Z', 'a', 'opacity=".1"') + path(curve(top), 'sa w3 draw');
    pts.forEach(function (p, i) { var test = i % 5 === 0; o += test ? dot(p[0], p[1], 4.4, p[2] ? 'sa w2 ring' : 'sb w2 ring') : dot(p[0], p[1], 3.8, p[2] ? 'a' : 'b', 'opacity=".85"'); });
    return o;
  };

  SC['ml-linear'] = function () {
    var R = rnd(9), o = '', P = [];
    range(26).forEach(function () { P.push([112 + gauss(R) * 27, Math.max(14, 58 + gauss(R) * 14), 1]); P.push([240 + gauss(R) * 27, Math.min(178, 134 + gauss(R) * 14), -1]); });
    // a real perceptron: after every mistake the line moves a little; it stops when nothing is wrong any more
    var w = [0.9, -0.5], b = 6, L = [];
    range(40).forEach(function () { var wrong = 0; P.forEach(function (p) { var x = (p[0] - 180) / 100, y = (p[1] - 95) / 60; if (p[2] * (w[0] * x + w[1] * y + b * 0.1) <= 0) { wrong++; w[0] += 0.05 * p[2] * x; w[1] += 0.05 * p[2] * y; b += 0.35 * p[2]; L.push([w[0], w[1], b * 0.1]); } }); });
    L = L.filter(function (_, i) { return i === L.length - 1 || i % Math.ceil(L.length / 9) === 0; });
    var ends = function (q) { var s = []; [-1.55, 1.75].forEach(function (x) { s.push([180 + x * 100, 95 + (-(q[0] * x + q[2]) / (q[1] || 1e-3)) * 60]); }); return s; };
    var clip = function (e) { var a = e[0], c = e[1], pt = [a, c].map(function (p, i) { var q = i ? a : c, y = Math.max(8, Math.min(182, p[1])); return [p[0] + (q[0] - p[0]) * (p[1] === q[1] ? 0 : (y - p[1]) / (q[1] - p[1])), y]; }); return pt; };
    L.forEach(function (q, i) { var e = clip(ends(q)); o += line(e[0][0], e[0][1], e[1][0], e[1][1], i === L.length - 1 ? 'sink w3 draw' : 'sink w1', i === L.length - 1 ? '' : 'opacity="' + (0.16 + i * 0.05).toFixed(2) + '"'); });
    P.forEach(function (p) { if (p[1] > 8 && p[1] < 182) o += dot(p[0], p[1], 4, p[2] > 0 ? 'a' : 'b'); });
    // the way down: gradient descent in a long valley
    range(6).forEach(function (i) { var s = 1 - i * 0.16; o += tag('ellipse', 'cx="560" cy="95" rx="' + n(172 * s) + '" ry="' + n(80 * s) + '" transform="rotate(-9 560 95)"', 'sa w1', 'opacity="' + n(0.25 + i * 0.11) + '"'); });
    var g = [-150, -62], T = []; range(16).forEach(function () { T.push([560 + g[0], 95 + g[1]]); g = [g[0] * 0.78, g[1] * -0.72]; });
    return o + path(poly(T), 'sb w2 draw') + T.map(function (p) { return dot(p[0], p[1], 3, 'b'); }).join('') + dot(560, 95, 5, 'ink');
  };

  SC['ml-trees'] = function () {
    var R = rnd(12), pts = [], o = '', low = '', cells = [];
    range(130).forEach(function () { var x = R(), y = R(), k = (x < 0.42 ? (y < 0.55 ? 0 : 1) : (x < 0.72 ? (y < 0.35 ? 1 : 0) : (y < 0.7 ? 1 : 0))); pts.push([x, y, R() < 0.05 ? 1 - k : k]); });
    var gini = function (s) { if (!s.length) return 0; var p = s.filter(function (q) { return q[2]; }).length / s.length; return 2 * p * (1 - p); };
    // grow a real tree: always the split that lowers the impurity most
    (function grow(s, x0, y0, x1, y1, depth, tx, ty, spread) {
      var best = null, node = { x: tx, y: ty };
      if (depth < 4 && gini(s) > 0.1) [0, 1].forEach(function (ax) { range(24).forEach(function (i) { var t = (i + 1) / 25, a = s.filter(function (q) { return q[ax] < t; }), b = s.filter(function (q) { return q[ax] >= t; }); if (a.length < 4 || b.length < 4) return; var g = (a.length * gini(a) + b.length * gini(b)) / s.length; if (!best || g < best.g) best = { g: g, ax: ax, t: t, a: a, b: b }; }); });
      if (!best) { var one = s.filter(function (q) { return q[2]; }).length / (s.length || 1); cells.push([x0, y0, x1, y1, one]); node.one = one; return node; }
      var L = best.ax ? grow(best.a, x0, y0, x1, best.t, depth + 1, tx - spread, ty + 36, spread / 2) : grow(best.a, x0, y0, best.t, y1, depth + 1, tx - spread, ty + 36, spread / 2);
      var Q = best.ax ? grow(best.b, x0, best.t, x1, y1, depth + 1, tx + spread, ty + 36, spread / 2) : grow(best.b, best.t, y0, x1, y1, depth + 1, tx + spread, ty + 36, spread / 2);
      [L, Q].forEach(function (c) { low += line(tx, ty, c.x, c.y, 'smu w2'); });
      [L, Q].forEach(function (c) { if (c.one !== undefined) o += box(c.x - 9, c.y - 8, 18, 16, c.one > 0.5 ? 'a' : 'b', 4); });
      o += dot(tx, ty, 6.5, 'ink');
      return node;
    })(pts, 0, 0, 1, 1, 0, 560, 24, 84);
    o = low + o;
    var X = function (x) { return 40 + x * 330; }, Y = function (y) { return 14 + y * 162; };
    cells.forEach(function (c, i) { o += box(X(c[0]) + 1, Y(c[1]) + 1, X(c[2]) - X(c[0]) - 2, Y(c[3]) - Y(c[1]) - 2, c[4] > 0.5 ? 'a pop' : 'b pop', 3, 'opacity=".24" ' + delay(i * 0.12)); });
    return o + pts.map(function (p) { return dot(X(p[0]), Y(p[1]), 3.2, p[2] ? 'a' : 'b'); }).join('');
  };

  SC['ml-unsup'] = function () {
    var R = rnd(31), P = [], C = [[560, 40], [604, 78], [630, 52]], T = C.map(function (c) { return [c.slice()]; }), o = '', of = [];
    [[180, 70, 34, 20], [380, 132, 40, 18], [590, 72, 36, 24]].forEach(function (m) { range(38).forEach(function () { P.push([m[0] + gauss(R) * m[2], Math.max(10, Math.min(180, m[1] + gauss(R) * m[3]))]); }); });
    // real k-means; the paths of the three centres stay visible
    range(14).forEach(function () {
      of = P.map(function (p) { var d = C.map(function (c) { return Math.pow(p[0] - c[0], 2) + Math.pow((p[1] - c[1]) * 1.6, 2); }); return d.indexOf(Math.min.apply(0, d)); });
      C = C.map(function (c, k) { var m = P.filter(function (_, i) { return of[i] === k; }); return m.length ? [m.reduce(function (s, p) { return s + p[0]; }, 0) / m.length, m.reduce(function (s, p) { return s + p[1]; }, 0) / m.length] : c; });
      C.forEach(function (c, k) { T[k].push(c.slice()); });
    });
    var cl = ['a', 'b', 'ok'];
    P.forEach(function (p, i) { o += line(p[0], p[1], C[of[i]][0], C[of[i]][1], 's' + cl[of[i]] + ' w1', 'opacity=".16"'); });
    P.forEach(function (p, i) { o += dot(p[0], p[1], 3.6, cl[of[i]], 'opacity=".85"'); });
    T.forEach(function (t, k) { o += path(poly(t), 'sink w2 draw') + dot(t[0][0], t[0][1], 3, 'ink', 'opacity=".5"') + dot(C[k][0], C[k][1], 9, 'panel') + dot(C[k][0], C[k][1], 7, cl[k]) + dot(C[k][0], C[k][1], 2.4, 'panel'); });
    return o;
  };

  SC['ml-neural'] = function () {
    var L = [[2, 60], [7, 170], [7, 290], [1, 400]], R = rnd(6), pos = L.map(function (l) { return range(l[0]).map(function (i) { return [l[1], 95 + (i - (l[0] - 1) / 2) * (l[0] > 2 ? 23 : 58)]; }); }), o = '';
    range(3).forEach(function (k) { pos[k].forEach(function (p) { pos[k + 1].forEach(function (q) { var w = gauss(R); o += line(p[0], p[1], q[0], q[1], (w > 0 ? 'sa' : 'sb') + (Math.abs(w) > 1.3 ? ' flow' : ''), 'stroke-width="' + n(0.4 + Math.min(2.4, Math.abs(w) * 1.3)) + '" opacity="' + n(0.18 + Math.min(0.6, Math.abs(w) * 0.32)) + '"'); }); }); });
    pos.forEach(function (c, k) { c.forEach(function (p, i) { o += dot(p[0], p[1], k === 0 || k === 3 ? 9 : 7.5, 'panel') + dot(p[0], p[1], k === 0 || k === 3 ? 7.5 : 6, k === 3 ? 'a' : 'ink', k === 3 ? '' : 'opacity="' + n(0.25 + ((i * 37 + k * 11) % 10) / 14) + '"'); }); });
    // what such a network can draw and one line cannot: a closed shape
    range(26).forEach(function (x) { range(13).forEach(function (y) { var u = (x - 12.5) / 7.2, v = (y - 6) / 3.9, r2 = u * u + v * v, z = 1 / (1 + Math.exp((r2 - 1.15) * 3.2 + 0.7 * Math.sin(u * 2 + 1))); o += box(452 + x * 11, 14 + y * 12.6, 10, 11.6, z > 0.5 ? 'a' : 'b', 2, 'opacity="' + n(0.12 + Math.abs(z - 0.5) * 1.3) + '"'); }); });
    return o + arrow(412, 95, 442, 95, 'smu w2');
  };

  SC.opencv = function () {
    // a small picture (a mug), its edges by a Sobel filter, and what is reported in the end
    var w = 22, h = 17, img = range(h).map(function (y) { return range(w).map(function (x) { var body = x > 5 && x < 14 && y > 4 && y < 15, ring = Math.hypot(x - 14.2, (y - 9.6) * 1.05), handle = x >= 14 && ring > 2.2 && ring < 4.1, steam = y < 4 && y > 0 && (x === 8 + (y % 2) || x === 11 + (y % 2)); return body ? 0.85 - (x - 5) * 0.03 : handle ? 0.7 : steam ? 0.35 : 0.08; }); }), o = '', s = 10;
    var at = function (x, y) { return (img[Math.max(0, Math.min(h - 1, y))] || [])[Math.max(0, Math.min(w - 1, x))]; };
    img.forEach(function (row, y) { row.forEach(function (v, x) {
      o += box(18 + x * s, 10 + y * s, s - 1, s - 1, 'a', 1, 'opacity="' + n(v) + '"');
      var gx = at(x + 1, y - 1) + 2 * at(x + 1, y) + at(x + 1, y + 1) - at(x - 1, y - 1) - 2 * at(x - 1, y) - at(x - 1, y + 1), gy = at(x - 1, y + 1) + 2 * at(x, y + 1) + at(x + 1, y + 1) - at(x - 1, y - 1) - 2 * at(x, y - 1) - at(x + 1, y - 1), e = Math.min(1, Math.hypot(gx, gy) / 3.2);
      o += box(270 + x * s, 10 + y * s, s - 1, s - 1, 'ink', 1, 'opacity="' + n(0.05 + e * 0.8) + '"');
    }); });
    o += group(path('M582 60h80v92q0 8 -8 8h-64q-8 0 -8 -8zM662 76q34 2 34 30t-34 30', 'sink w2') + path('M606 44q-7 -9 0 -17M636 44q-7 -9 0 -17', 'sink w2', 'opacity=".5"'), '');
    return o + box(570, 18, 138, 150, 'sb w2 draw', 4) + box(570, 168, 74, 18, 'b', 3) + text(576, 182, 'mug 97%', 'tp') + arrow(243, 95, 262, 95, 'smu w2') + arrow(495, 95, 540, 95, 'smu w2');
  };

  /* ---------- the figure ---------- */
  var seen = typeof IntersectionObserver === 'function' ? new IntersectionObserver(function (es) { es.forEach(function (e) { e.target.classList.toggle('on', e.isIntersecting); }); }) : null;
  W.art = function (a) {
    var f = document.createElement('figure'), s = SC[a.id];
    f.className = 'art' + (seen ? '' : ' on');
    f.innerHTML = '<div class="art-in"><svg viewBox="0 0 760 190" role="img" aria-label="' + esc(a.cap).replace(/"/g, '&quot;') + '">' + (s ? s() : '') + '</svg></div><figcaption>' + esc(a.cap) + '</figcaption>';
    if (seen) seen.observe(f);
    return f;
  };
})();
