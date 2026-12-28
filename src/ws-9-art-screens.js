/* Opening picture of the chapter `screens`: a phone's front pulled apart. One pixel, the sheet of pixels, the electrodes, the glass and a finger. Kit: ws-9-art-a.js. */
(function () {
  'use strict';
  var A = window.__art; if (!A) return;
  var map = A.map, dot = A.dot, box = A.box, line = A.line, path = A.path, text = A.text, poly = A.poly, delay = A.delay;
  var BLUE = 'style="fill:var(--accent)"';

  A.SC.screens = function () {
    // a sheet that stands upright and is seen from the side: u runs from left to right, v from top to bottom
    var at = function (x) { return function (u, v) { return [x + 116 * u, 42 - 26 * u + 112 * v]; }; };
    var sheet = function (P, cls, more) { return path(poly([P(0, 0), P(1, 0), P(1, 1), P(0, 1)], true), cls, more); };
    var seg = function (P, a, b, cls, more) { var p = P(a[0], a[1]), q = P(b[0], b[1]); return line(p[0], p[1], q[0], q[1], cls, more); };
    var pixels = at(136), wires = at(306), glass = at(476), U = 4 / 6, V = 3.5 / 6, o = '';

    // the pixels: six by six, three stripes each; those of the pressed button are bright
    o += sheet(pixels, 'panel') + sheet(pixels, 'smu w2');
    o += map(36, function (i) {
      var c = i % 6, r = Math.floor(i / 6), lit = c >= 2 && c <= 4 && r >= 2 && r <= 4;
      return map(3, function (s) {
        var a = (c + 0.1 + s * 0.28) / 6, b = a + 0.22 / 6, t = (r + 0.12) / 6, e = (r + 0.88) / 6;
        return path(poly([pixels(a, t), pixels(b, t), pixels(b, e), pixels(a, e)], true), ['bad', 'ok', 'a'][s], (s === 2 ? BLUE + ' ' : '') + 'opacity="' + (lit ? 1 : 0.3) + '"');
      });
    });
    // one of them, larger, with its three parts named
    var p = pixels(0, 0.5 / 6);
    o += line(100, 40, p[0], p[1] - 4, 'smu w1') + line(100, 104, p[0], p[1] + 8, 'smu w1') + box(24, 40, 76, 64, 'panel', 4);
    o += map(3, function (s) { return box(27 + s * 24, 43, 22, 58, ['bad', 'ok', 'a'][s], 2, s === 2 ? BLUE : '') + text(38 + s * 24, 77, 'RGB'[s], 'tp mid'); });
    o += text(62, 124, 'one pixel', 'tx mid');

    // the electrodes: rows and columns that do not touch, and the two that noticed
    o += sheet(wires, 'panel', 'opacity=".6"') + sheet(wires, 'smu w1');
    o += map(5, function (i) { var q = (i + 1) / 6; return seg(wires, [0, q - 0.5 / 6 + 1 / 12], [1, q - 0.5 / 6 + 1 / 12], 'smu3 w1') + seg(wires, [q, 0], [q, 1], 'smu3 w1'); });
    o += seg(wires, [0, V + 0.5 / 6], [1, V + 0.5 / 6], 'sb w3 draw') + seg(wires, [U, 0], [U, 1], 'sb w3 draw');

    // the glass, and the way from the finger to the button
    o += sheet(glass, 'a', 'opacity=".12"') + sheet(glass, 'sa w2');
    var hit = [pixels(U - 0.5 / 6, V), wires(U, V + 0.5 / 6), glass(U - 0.1, V + 0.02)];
    o += path(poly(hit), 'sink w1 dash');
    o += dot(hit[1][0], hit[1][1], 6, 'b pop', delay(0.6)) + dot(hit[0][0], hit[0][1], 9, 'sink w2');
    // the finger comes from the right
    var x = hit[2][0], y = hit[2][1];
    o += path('M' + x + ' ' + y + 'C' + x + ' ' + (y - 19) + ' ' + (x + 16) + ' ' + (y - 22) + ' ' + (x + 34) + ' ' + (y - 22) + 'L744 ' + (y - 30) + 'V' + (y + 34) + 'L' + (x + 34) + ' ' + (y + 22) + 'C' + (x + 14) + ' ' + (y + 21) + ' ' + x + ' ' + (y + 17) + ' ' + x + ' ' + y + 'Z', 'mu3');
    o += path('M' + (x + 12) + ' ' + (y - 14) + 'C' + (x + 20) + ' ' + (y - 9) + ' ' + (x + 34) + ' ' + (y - 9) + ' ' + (x + 40) + ' ' + (y - 13), 'spanel w2', 'opacity=".7"');

    return o + text(194, 180, 'light in dots', 'tx mid') + text(364, 180, 'electrodes', 'tx mid') + text(534, 180, 'glass', 'tx mid') + text(676, 180, 'your finger', 'tx mid');
  };
})();
