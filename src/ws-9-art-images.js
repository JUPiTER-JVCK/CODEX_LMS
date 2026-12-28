/* Opening picture of the chapter `images`: a lamp, a red apple, a lens, the filters of the sensor and the numbers that they leave. Kit: ws-9-art-a.js. */
(function () {
  'use strict';
  var A = window.__art; if (!A) return;
  var map = A.map, dot = A.dot, box = A.box, line = A.line, path = A.path, text = A.text, delay = A.delay, arrow = A.arrow;

  A.SC.images = function () {
    var o = '', cell = 26, side = 5, gx = 352, gy = 24, nx = 566, wide = 34;
    // the lamp and its light
    o += dot(40, 40, 13, 'b') + map(8, function (i) { var t = i * Math.PI / 4; return line(40 + 18 * Math.cos(t), 40 + 18 * Math.sin(t), 40 + 25 * Math.cos(t), 40 + 25 * Math.sin(t), 'sb w2'); });
    o += line(64, 54, 96, 72, 'sb w2 flow') + line(58, 64, 88, 88, 'sb w2 flow');
    // the apple: two round halves, a stalk and a leaf
    o += path('M128 78C112 62 84 72 86 100C88 126 108 142 128 134C148 142 168 126 170 100C172 72 144 62 128 78Z', 'bad') + path('M128 78C128 68 131 60 137 55', 'sink w3') + path('M137 60C146 50 156 52 160 56C152 66 143 66 137 60Z', 'ok');
    o += path('M104 88C98 94 97 102 99 110', 'spanel w3', 'opacity=".7"');
    // its light through the lens: rays cross and the picture stands on its head
    o += line(168, 84, 252, 62, 'smu w2') + line(168, 122, 252, 128, 'smu w2') + line(252, 62, gx - 8, 142, 'smu w2') + line(252, 128, gx - 8, 40, 'smu w2');
    o += path('M252 40C268 66 268 124 252 150C236 124 236 66 252 40Z', 'mu') + path('M252 40C268 66 268 124 252 150C236 124 236 66 252 40Z', 'smu3 w2');
    // the filters: red, green, green, blue, and the light that each of them lets through
    var filter = function (x, y) { return [[0, 1], [1, 2]][y % 2][x % 2]; };
    var lit = function (x, y) { return (x - 2) * (x - 2) + (y - 2) * (y - 2) < 6; };
    var value = function (x, y) { return lit(x, y) ? [612, 143, 97][filter(x, y)] + ((x * 7 + y * 13) % 9) : 70 + (x * 5 + y * 3) % 7; };
    o += map(side * side, function (i) {
      var x = i % side, y = Math.floor(i / side), f = filter(x, y), on = lit(x, y) && f === 0;
      return box(gx + x * cell + 1, gy + y * cell + 1, cell - 2, cell - 2, ['bad', 'ok', 'a'][f], 3, 'opacity="' + (on ? 1 : 0.3) + '"') + text(gx + (x + 0.5) * cell, gy + (y + 0.5) * cell + 5, 'RGB'[f], on ? 'tp mid' : 'tb mid');
    });
    o += arrow(gx + side * cell + 14, 89, nx - 16, 89, 'smu w2');
    // the numbers in the file: one for each filter
    o += box(nx - 8, gy - 6, side * wide + 14, side * cell + 12, 'panel', 6) + box(nx - 8, gy - 6, side * wide + 14, side * cell + 12, 'mu', 6, 'opacity=".5"');
    o += map(side * side, function (i) { var x = i % side, y = Math.floor(i / side); return text(nx + (x + 1) * wide - 5, gy + (y + 0.5) * cell + 5, value(x, y), (lit(x, y) && filter(x, y) === 0 ? 'tb' : 'tx') + ' end pop', delay(0.3 + i * 0.04)); });
    return o + text(128, 178, 'the light', 'tx mid') + text(252, 178, 'a lens', 'tx mid') + text(gx + side * cell / 2, 178, 'one filter each', 'tx mid') + text(nx + side * wide / 2, 178, 'one number each', 'tx mid');
  };
})();
