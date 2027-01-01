/* Opening pictures: Start here, Computers and the Command Line, Hardware, Data Representation, Networking and Programming. The kit is in ws-9-art-a.js. */
(function () {
  'use strict';
  var A = window.__art; if (!A) return;
  var SC = A.SC, n = A.n, rnd = A.rnd, range = A.range, map = A.map, dot = A.dot, box = A.box, line = A.line, path = A.path, text = A.text, group = A.group, poly = A.poly, arrow = A.arrow, delay = A.delay, cross = A.cross, tick = A.tick, doc = A.doc, laptop = A.laptop, server = A.server, person = A.person;

  /* ---------- start ---------- */
  SC.welcome = function () {
    var S = ['read', 'type', 'break it', 'fix it', 'build'], o = '', cx = 200, cy = 95;
    range(5).forEach(function (i) { var a = -90 + i * 72, b = a + 72, P = function (d) { return [cx + 150 * Math.cos(d * Math.PI / 180), cy + 66 * Math.sin(d * Math.PI / 180)]; }, q = P(a + 21), r = P(b - 21), m = P((a + b) / 2); o += path('M' + n(q[0]) + ' ' + n(q[1]) + 'Q' + n(m[0] * 1.06 - cx * 0.06) + ' ' + n(m[1] * 1.06 - cy * 0.06) + ' ' + n(r[0]) + ' ' + n(r[1]), 'sa w2 flow'); var p = P(a); o += box(p[0] - 42, p[1] - 15, 84, 30, i === 2 ? 'bad' : i === 4 ? 'ok' : 'a', 15) + text(p[0], p[1] + 5, S[i], 'tp mid'); });
    o += box(430, 22, 296, 146, 'ink', 10) + map(3, function (i) { return dot(446 + i * 14, 36, 4, ['bad', 'warn', 'ok'][i]); });
    [['$ lss', 'panel'], ['zsh: command not found: lss', 'bad'], ['$ ls', 'panel'], ['access.log  data  notes.txt', 'ok']].forEach(function (l, i) { o += text(446, 66 + i * 24, l[0], 'pop', 'style="--d:' + n(i * 0.5) + 's;fill:var(--' + { panel: 'panel', bad: 'on-bad', ok: 'on-ok' }[l[1]] + ')"'); });
    return o + box(446, 152 - 4, 9, 14, 'panel pulse', 1);
  };

  SC.setup = function () {
    var T = [['Terminal', 'ink'], ['zsh', 'a'], ['git', 'b'], ['Homebrew', 'warn'], ['tools', 'mu3'], ['Python', 'a'], ['PyCharm', 'c'], ['~/lab', 'ok']], o = '';
    // a workbench that fills up
    o += line(30, 150, 730, 150, 'sink w3') + line(80, 150, 80, 180, 'sink w3') + line(680, 150, 680, 180, 'sink w3');
    T.forEach(function (t, i) { var x = 42 + i * 86, h = [84, 64, 72, 96, 78, 90, 70, 104][i]; o += group(box(x, 148 - h, 74, h, t[1], 7) + text(x + 37, 148 - h / 2 + 5, t[0], 'mid', 'style="fill:var(--' + (t[1] === 'mu3' ? 'fg' : 'panel') + ');font-size:12px;font-weight:600"') + box(x + 10, 148 - h + 9, 26, 4, 'panel', 2, 'opacity=".55"'), 'pop', delay(i * 0.22)); });
    return o + text(380, 178, 'in this order, in about 80 minutes', 'tx mid');
  };

  /* ---------- foundations ---------- */
  SC.computers = function () {
    var B = [0, 1, 0, 0, 0, 0, 0, 1], o = '';
    B.forEach(function (b, i) { var x = 30 + i * 46; o += box(x, 58, 36, 58, 'mu', 18) + dot(x + 18, b ? 76 : 98, 14, b ? 'a' : 'mu3') + text(x + 18, 138, b, (b ? 'tb' : 'tx') + ' mid') + text(x + 18, 44, 128 >> i, 'tx mid', 'style="font-size:11px"'); });
    [['a number', '65', 30], ['a letter', 'A', 78], ['a grey', '', 126]].forEach(function (r, i) { o += path('M402 87C440 87 440 ' + (r[2] + 17) + ' 482 ' + (r[2] + 17), 'sa w2 draw', delay(i * 0.2)) + box(486, r[2], 74, 36, i === 2 ? 'grey' : 'a', 7, i === 2 ? 'style="fill:#414141"' : '') + (r[1] ? text(523, r[2] + 25, r[1], 'tp mid', 'style="font-size:19px"') : '') + text(574, r[2] + 23, r[0], 'tb'); });
    return o + text(212, 170, 'the same eight switches', 'tx mid');
  };

  SC.machine = function () {
    var o = '', F = [[92, 'one switch'], [284, 'a gate'], [476, 'an adder'], [668, 'a processor']];
    o += line(56, 95, 80, 95, 'sa w3') + dot(80, 95, 5, 'a') + line(80, 95, 104, 78, 'sa w3') + dot(108, 95, 5, 'a') + line(108, 95, 130, 95, 'sa w3');
    o += path('M260 70h24a25 25 0 0 1 0 50h-24z', 'a') + line(236, 82, 260, 82, 'sa w3') + line(236, 108, 260, 108, 'sa w3') + line(309, 95, 332, 95, 'sa w3');
    range(4).forEach(function (r) { range(5).forEach(function (c) { var x = 430 + c * 20, y = 56 + r * 21; o += path('M' + x + ' ' + y + 'h7a6 6 0 0 1 0 13h-7z', (r + c) % 3 ? 'a' : 'b', 'opacity="' + n(0.55 + ((r * 5 + c) % 4) * 0.13) + '"'); if (c < 4) o += line(x + 13, y + 6.5, x + 20, y + 6.5, 'smu w1'); }); });
    o += box(622, 50, 92, 92, 'ink', 8) + map(6, function (i) { return line(634 + i * 13.6, 50, 634 + i * 13.6, 41, 'smu w2') + line(634 + i * 13.6, 142, 634 + i * 13.6, 151, 'smu w2') + line(622, 62 + i * 13.6, 613, 62 + i * 13.6, 'smu w2') + line(714, 62 + i * 13.6, 723, 62 + i * 13.6, 'smu w2'); }) + map(36, function (i) { return box(632 + (i % 6) * 12.4, 60 + Math.floor(i / 6) * 12.4, 10, 10, ['a', 'b', 'mu3'][(i * 7) % 3], 2, 'opacity="' + n(0.45 + (i * 13 % 7) / 12) + '"'); });
    F.forEach(function (f, i) { o += text(f[0], 180, f[1], 'tb mid'); if (i < 3) o += arrow(f[0] + 58, 95, f[0] + (i === 0 ? 122 : i === 1 ? 128 : 124), 95, 'smu w2'); });
    return o.replace(arrow(150, 95, 214, 95, 'smu w2'), arrow(150, 95, 214, 95, 'smu w2'));
  };

  SC.hdmi = function () {
    // one path from the source to the television; the narrowest limit wins
    var o = '';
    o += box(36, 36, 168, 78, 'a', 10) + text(120, 80, 'source', 'tp mid');
    o += line(70, 50, 170, 50, 'sa w2') + line(70, 100, 170, 100, 'sa w2');
    o += path('M204 50H292L312 68V82L292 100H204Z', 'a');
    o += box(312, 68, 136, 14, 'warn', 4) + text(380, 58, 'cable', 'tb mid');
    o += line(328, 75, 432, 75, 'smu w1');
    o += path('M448 68L468 50H556V100H468L448 82Z', 'b');
    o += box(556, 36, 168, 78, 'b', 10) + text(640, 80, 'television', 'tp mid');
    o += line(590, 50, 690, 50, 'sa w2') + line(590, 100, 690, 100, 'sa w2');
    return o + text(380, 148, 'the narrowest limit wins', 'tb mid');
  };

  SC.formats = function () {
    // the first 33 bytes of every PNG picture and the picture they announce (20 by 12 pixels)
    var B = '89 50 4E 47 0D 0A 1A 0A 00 00 00 0D 49 48 44 52 00 00 00 14 00 00 00 0C 08 02 00 00 00 ED 6E 0A AC'.split(' '), Z = [[0, 8, 'a', 'signature'], [8, 12, 'mu3', 'length'], [12, 16, 'b', 'IHDR'], [16, 24, 'c', 'width, height'], [24, 29, 'mu3', 'colours'], [29, 33, 'ok', 'checksum']], o = '';
    B.forEach(function (b, i) { var z = Z.filter(function (q) { return i >= q[0] && i < q[1]; })[0], c = i % 11, r = Math.floor(i / 11); o += box(26 + c * 34, 30 + r * 40, 30, 28, z[2], 4) + text(41 + c * 34, 48.5 + r * 40, b, (z[2] === 'mu3' ? 'tb' : 'tp') + ' mid', 'style="font-size:12px"'); });
    Z.forEach(function (z, i) { o += box(424, 26 + i * 24, 12, 12, z[2], 3) + text(444, 37 + i * 24, z[3], 'tx'); });
    range(12).forEach(function (y) { range(20).forEach(function (x) { var sun = Math.hypot(x - 14, y - 3.5) < 2.2, hill = y > 11 - 6 * Math.exp(-Math.pow((x - 6) / 4, 2)) - 3.5 * Math.exp(-Math.pow((x - 15) / 3.2, 2)); o += box(566 + x * 8.4, 40 + y * 8.4, 7.6, 7.6, hill ? 'a' : sun ? 'b' : 'mu', 1); }); });
    return o + text(210, 172, '33 bytes of a PNG file', 'tx mid') + text(650, 172, '20 × 12 pixels', 'tx mid');
  };

  SC['file-reference'] = function () {
    // 135 formats arranged as a 17-column shelf map (7 full rows + 16), coloured by book category
    var G = [['Sound (9)', 9, 'a'], ['Images (25)', 25, 'b'], ['Video (7)', 7, 'c'], ['Codecs (6)', 6, 'ok'], ['File reference (88)', 88, 'mu3']], o = '', at = 0;
    G.forEach(function (g, gi) {
      range(g[1]).forEach(function () {
        var c = at % 17, r = Math.floor(at / 17);
        o += box(24 + c * 21, 14 + r * 18, 18, 14, g[2], 3);
        at++;
      });
      o += box(430, 26 + gi * 24, 14, 14, g[2], 3) + text(452, 37 + gi * 24, g[0], 'tx');
    });
    return o + text(206, 174, '135 formats mapped byte by byte', 'tx mid');
  };

  SC.codes = function () {
    // two-dimensional parity: the row and the column that disagree meet at the wrong bit
    var R = rnd(16), w = 9, h = 5, g = range(h).map(function () { return range(w).map(function () { return R() < 0.5 ? 0 : 1; }); }), hx = 5, hy = 2, o = '', X = function (c) { return 70 + c * 34; }, Y = function (r) { return 14 + r * 27; };
    var rows = g.map(function (r) { return r.reduce(function (s, v) { return s ^ v; }, 0); }), cs = range(w).map(function (c) { return g.reduce(function (s, r) { return s ^ r[c]; }, 0); });
    o += box(X(0) - 6, Y(hy) - 3, w * 34 + 40, 29, 'warn', 6, 'opacity=".22"') + box(X(hx) - 3, Y(0) - 5, 33, h * 27 + 34, 'warn', 6, 'opacity=".22"');
    g.forEach(function (r, y) { r.forEach(function (v, x) { var bad = x === hx && y === hy, q = bad ? 1 - v : v; o += box(X(x), Y(y), 27, 23, bad ? 'bad' : q ? 'a' : 'mu', 4) + text(X(x) + 13.5, Y(y) + 16.5, q, (bad || q ? 'tp' : 'tx') + ' mid', 'style="font-size:12px"'); }); o += box(X(w) + 6, Y(y), 27, 23, 'b', 4, 'opacity="' + (y === hy ? 1 : 0.4) + '"') + text(X(w) + 19.5, Y(y) + 16.5, rows[y], (y === hy ? 'tp' : 'tb') + ' mid', 'style="font-size:12px"'); });
    cs.forEach(function (v, x) { o += box(X(x), Y(h) + 6, 27, 23, 'b', 4, 'opacity="' + (x === hx ? 1 : 0.4) + '"') + text(X(x) + 13.5, Y(h) + 22.5, v, (x === hx ? 'tp' : 'tb') + ' mid', 'style="font-size:12px"'); });
    return o + arrow(430, 80, 480, 80, 'smu w2') + box(496, 66, 27, 23, 'bad', 4) + arrow(530, 78, 556, 78, 'sok w2') + box(566, 66, 27, 23, 'ok', 4) + text(496, 116, 'one bit fell over on the way.', 'tx') + text(496, 134, 'The row and the column say', 'tx') + text(496, 152, 'which one it was.', 'tx');
  };

  SC.networks = function () {
    var L = [['Ethernet', 460, 104, 'mu3', 0.5], ['IP', 372, 78, 'a', 0.35], ['TCP', 284, 52, 'b', 0.42], ['GET /', 150, 28, 'a', 1]], o = laptop(66, 88, 'a') + server(700, 92, 'a'), x = 160, y = 40;
    o += path('M108 95H150M626 95H668', 'sa w2 flow');
    L.forEach(function (l, i) { o += group(box(x, y, l[1], l[2], 'panel', 9) + box(x, y, l[1], l[2], l[3], 9, 'opacity="' + l[4] + '"') + (i < 3 ? text(x + 12, 99.5, l[0], 'tb', i ? '' : 'style="font-size:12px"') : text(x + 75, 97, l[0], 'tp mid')), 'pop', delay((3 - i) * 0.35)); x += [84, 60, 60, 0][i]; y += 13; if (i === 2) y = 80; });
    return o + text(390, 172, 'a letter in an envelope in an envelope in an envelope', 'tx mid') + text(66, 142, 'you', 'tb mid') + text(700, 142, 'site', 'tb mid');
  };

  SC.addressing = function () {
    var bits = '11000000101010000000000101001101'.split(''), o = '';
    bits.forEach(function (b, i) { var x = 26 + i * 21.2 + Math.floor(i / 8) * 9; o += box(x, 20, 18.6, 26, i < 26 ? 'a' : 'b', 3, 'opacity="' + (b === '1' ? 1 : 0.36) + '"') + text(x + 9.3, 38, b, (b === '1' ? 'tp' : 'tb') + ' mid', 'style="font-size:12px"'); });
    ['192', '168', '1', '77'].forEach(function (d, i) { o += text(26 + i * 178.6 + 84, 66, d, 'tb mid', 'style="font-size:15px"'); });
    // the 256 addresses of 192.168.1.x, cut into four blocks of 64
    range(256).forEach(function (i) { var block = Math.floor(i / 64), x = 26 + (i % 64) % 16 * 10.4 + block * 178, y = 84 + Math.floor((i % 64) / 16) * 17; o += box(x, y, 8.6, 14, i === 77 ? 'bad' : block === 1 ? 'b' : 'mu', 2, block === 1 && i !== 77 ? 'opacity=".75"' : ''); });
    return o + ['.0', '.64', '.128', '.192'].map(function (s, i) { return text(26 + i * 178, 172, s, i === 1 ? 'tb' : 'tx'); }).join('');
  };

  SC.thinking = function () {
    // binary search among 64 cards: every look throws half of them away
    var lo = 0, hi = 63, want = 41, o = '', r;
    for (r = 0; r < 6; r++) {
      var mid = Math.floor((lo + hi) / 2), y = 14 + r * 27;
      range(64).forEach(function (i) { o += box(30 + i * 8.6, y, 7.2, 18, i === mid ? 'ink' : i >= lo && i <= hi ? 'a' : 'mu', 2, i >= lo && i <= hi && i !== mid ? 'opacity=".75"' : ''); });
      o += text(600, y + 14, hi - lo + 1 + (hi === lo ? ' card' : ' cards'), r === 5 ? 'tb' : 'tx');
      if (mid === want) break;
      if (mid < want) lo = mid + 1; else hi = mid - 1;
    }
    return o + text(700, 14 + 13, 'look 1', 'tx') + text(700, 14 + r * 27 + 14, 'look ' + (r + 1), 'tok') + text(306, 184, 'a million cards need twenty looks', 'tx mid');
  };

  SC.github = function () {
    var o = line(30, 120, 730, 120, 'smu w3') + path('M170 120C210 120 210 58 252 58H470C520 58 520 120 560 120', 'sa w3 draw');
    [60, 170, 330, 560, 680].forEach(function (x) { o += dot(x, 120, 9, 'panel') + dot(x, 120, 7, x === 560 ? 'ok' : 'mu3'); });
    [262, 326, 390].forEach(function (x, i) { o += dot(x, 58, 9, 'panel') + dot(x, 58, 7, 'a pop', delay(0.5 + i * 0.3)); });
    o += box(424, 20, 150, 28, 'panel', 14) + box(424, 20, 150, 28, 'sa w2', 14) + text(452, 39, 'pull request', 'tb') + dot(439, 34, 5, 'ok');
    o += person(300, 160, 'mu3') + person(356, 160, 'b') + box(376, 138, 116, 26, 'panel', 8) + box(376, 138, 116, 26, 'smu w2', 8) + text(434, 156, 'why this line?', 'tx mid', 'style="font-size:12px"');
    return o + tick(604, 88) + text(620, 92, 'checks', 'tok') + tick(604, 68) + text(620, 72, 'review', 'tok') + text(36, 104, 'main', 'tb') + text(36, 153, 'commit history', 'tx') + text(196, 40, 'your branch', 'ta');
  };

  /* ---------- the shell ---------- */
  SC['zsh-basics'] = function () {
    var o = box(30, 26, 260, 40, 'ink', 8) + text(46, 51, '% wc -l *.txt', '', 'style="fill:var(--panel);font-size:16px"') + box(182, 34, 9, 24, 'panel pulse', 1), W = [['wc', 'a'], ['-l', 'b'], ['hosts.txt', 'c'], ['ips.txt', 'c'], ['notes.txt', 'c']], x = 60;
    o += text(300, 38, 'what you type', 'tx') + path('M110 70C110 92 ' + 90 + ' 92 90 108M146 70C146 92 140 92 136 108M196 70C210 92 220 90 230 108M200 70C260 92 300 90 320 108M206 70C320 90 380 90 410 108', 'smu w2');
    W.forEach(function (w, i) { var wd = w[0].length * 8.2 + 18; x = [68, 118, 184, 280, 366][i]; o += group(box(x, 112, wd, 30, w[1], 7) + text(x + wd / 2, 132, w[0], 'tp mid'), 'pop', delay(0.4 + i * 0.2)); });
    o += path('M184 148v6h276v-6', 'smu w2') + text(322, 173, 'zsh wrote these three', 'tx mid') + arrow(478, 127, 540, 127, 'sa w2 flow') + box(548, 96, 180, 62, 'a', 10) + text(638, 124, 'wc', 'tp mid', 'style="font-size:18px"') + text(638, 145, 'gets five words', 'tp mid', 'style="font-size:12px"');
    return o + text(548, 84, 'what the program sees', 'tx');
  };

  SC.files = function () {
    var o = '', T = [[0, '~', 1], [1, 'lab', 1], [2, 'data', 1], [2, 'run.zsh', 0], [2, 'notes.txt', 0], [1, 'Documents', 1]];
    T.forEach(function (t, i) { var x = 34 + t[0] * 34, y = 24 + i * 28; if (t[0]) o += path('M' + (x - 22) + ' ' + (y - (i === 5 ? 118 : i > 2 ? 28 : 14)) + 'V' + y + 'h14', 'smu w2'); o += (t[2] ? path('M' + (x - 6) + ' ' + (y - 8) + 'h9l3 4h12v13h-24z', i === 3 ? 'a' : 'b') : box(x - 3, y - 9, 14, 18, i === 3 ? 'a' : 'mu3', 2)) + text(x + 26, y + 4.5, t[1], i === 3 ? 'tb' : 'tx'); });
    o += path('M190 108C240 108 240 95 282 95', 'sa w2 flow');
    [['owner', 'rwx', 'a'], ['group', 'r-x', 'b'], ['others', 'r--', 'c']].forEach(function (g, i) { var x = 292 + i * 150; o += g[1].split('').map(function (c, k) { return box(x + k * 44, 74, 40, 42, c === '-' ? 'mu' : g[2], 7) + text(x + k * 44 + 20, 101, c, (c === '-' ? 'tx' : 'tp') + ' mid', 'style="font-size:18px"'); }).join('') + text(x + 64, 60, g[0], 'tb mid') + text(x + 64, 146, ['4 + 2 + 1 = 7', '4 + 1 = 5', '4'][i], 'tx mid'); });
    return o + text(510, 176, 'chmod 754 run.zsh', 'tb mid') + text(510, 32, 'read, write, execute, for three kinds of people', 'tx mid');
  };

  SC.pipes = function () {
    // the 120 lines of the lab log, by client address, on their way to the three busiest ones
    var LOG = 'a615125aa2188002a018a1286aa47a420a9b8986a2b1a5966459a888580abab65a24215aa8432918a5a42921882455326a7024aa52562b6826a49021', N = [7, 10, 18, 2, 9, 12, 10, 2, 15, 7, 23, 5], rank = N.map(function (v, k) { return [v, k]; }).sort(function (x, y) { return y[0] - x[0] || x[1] - y[1]; }).map(function (q) { return q[1]; });
    var cls = function (k) { return ['a', 'b', 'c'][rank.indexOf(k)] || 'mu3'; }, o = path('M28 95H732', 'smu', 'stroke-width="98" opacity=".16"'), lines = LOG.split('').map(function (c) { return parseInt(c, 16); });
    [['access.log', lines], ['sort', lines.slice().sort(function (x, y) { return x - y; })]].forEach(function (s, i) { s[1].forEach(function (k, q) { o += box(34 + i * 148 + (q % 10) * 9.4, 52 + Math.floor(q / 10) * 7.3, 8, 5.4, cls(k), 1.5); }); });
    [['uniq -c', range(12)], ['sort -rn', rank], ['head -3', rank.slice(0, 3)]].forEach(function (s, i) { s[1].forEach(function (k, q) { o += box(330 + i * 148, 52 + q * 7.3, N[k] * 3.1, 5.4, cls(k), 1.5); }); });
    ['access.log', 'sort', 'uniq -c', 'sort -rn', 'head -3'].forEach(function (s, i) { o += text(80 + i * 148, 36, s, 'tb mid'); if (i < 4) o += arrow(136 + i * 148, 95, 170 + i * 148, 95, 'sink w3'); });
    return o + text(80, 164, '120 lines', 'tx mid') + text(364, 164, '12 addresses', 'tx mid') + text(660, 164, '23, 18, 15', 'tb mid');
  };

  SC.text = function () {
    var L = [['203.0.113.7', ' - - [09/Mar] "', 'GET', ' /cart" ', '404', ' 512'], ['192.0.2.44', ' - - [09/Mar] "', 'GET', ' /" ', '200', ' 8210'], ['203.0.113.7', ' - - [09/Mar] "', 'POST', ' /order" ', '201', ' 96'], ['198.51.100.3', ' - - [09/Mar] "', 'GET', ' /admin" ', '404', ' 310']], o = box(24, 18, 440, 126, 'panel', 8) + box(24, 18, 440, 126, 'smu w2', 8);
    L.forEach(function (l, i) { var x = 36, y = 46 + i * 27; l.forEach(function (s, k) { var w = s.length * 7.85, hot = k === 0 ? 'a' : k === 4 ? 'b' : ''; if (hot) o += box(x - 2, y - 13, w + 4, 18, hot, 4, 'opacity=".28"'); o += text(x, y, s, hot ? 'tb' : 'tx', 'xml:space="preserve"'); x += w; }); });
    o += arrow(474, 80, 516, 80, 'sa w2 flow');
    [['404', 2, 'b'], ['200', 1, 'mu3'], ['201', 1, 'mu3']].forEach(function (r, i) { var y = 34 + i * 34; o += text(560, y + 15, r[0], 'tb end') + box(570, y, r[1] * 72, 22, r[2], 4) + text(578 + r[1] * 72, y + 15, r[1], 'tx'); });
    return o + text(244, 172, 'mark the field, take it out, count it', 'tx mid') + text(640, 160, 'an answer', 'tx mid');
  };

  SC.scripting = function () {
    var S = [['copy', 'ok'], ['check', 'ok'], ['pack', 'ok'], ['upload', 'bad'], ['delete old', 'mu']], o = doc(26, 22, 124, 146, 11, 'sa') + text(88, 184, 'backup.zsh', 'tb mid');
    o += path('M156 95H190', 'sa w2 flow');
    S.forEach(function (s, i) { var x = 196 + i * 110; if (i) o += i < 4 ? arrow(x - 18, 95, x - 3, 95, 'sink w2') : line(x - 18, 95, x - 6, 95, 'smu w2 dash'); o += box(x, 66, 90, 58, 'panel', 9) + box(x, 66, 90, 58, i === 4 ? 'smu w2 dash' : 's' + s[1] + ' w2', 9) + text(x + 45, 100, s[0], (i === 4 ? 'tx' : 'tb') + ' mid') + (i < 3 ? tick(x + 45, 146) : i === 3 ? cross(x + 45, 146, 6) : text(x + 45, 150, 'never ran', 'tx mid')); });
    return o + text(196, 38, 'set -e: stop at the first step that fails', 'tx') + text(575, 172, 'exit status 1', 'tbad mid');
  };

  SC.system = function () {
    var o = '', N = [[380, 26, 'launchd', 1], [150, 84, 'Finder', 0], [310, 84, 'Terminal', 1], [470, 84, 'sshd', 0], [620, 84, 'Safari', 0], [310, 144, 'zsh', 1], [190, 144, 'top', 0], [430, 144, 'sleep 600', 2]];
    [[0, 1], [0, 2], [0, 3], [0, 4], [2, 5], [2, 6], [5, 7]].forEach(function (e) { var a = N[e[0]], b = N[e[1]], hot = a[3] && b[3]; o += e[0] === 5 ? path('M' + (a[0] + 44) + ' ' + a[1] + 'H' + (b[0] - 46), 'sa w3') : path('M' + a[0] + ' ' + (a[1] + 14) + 'C' + a[0] + ' ' + (a[1] + 36) + ' ' + b[0] + ' ' + (b[1] - 36) + ' ' + b[0] + ' ' + (b[1] - 14), hot ? 'sa w3' : 'smu w2'); });
    N.forEach(function (q) { var w = 88; o += box(q[0] - w / 2, q[1] - 14, w, 28, q[3] === 2 ? 'bad' : q[3] ? 'a' : 'mu', 7) + text(q[0], q[1] + 4.5, q[2], (q[3] ? 'tp' : 'tx') + ' mid', 'style="font-size:12px"'); });
    return o + path('M560 160C530 170 500 168 482 156', 'sbad w2 flow') + text(568, 164, 'kill', 'tbad') + text(568, 182, '“please stop”', 'tx');
  };
})();
