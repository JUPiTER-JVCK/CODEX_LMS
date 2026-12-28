/* Opening picture of the chapter `sound`: one wave, the moments it was measured, the rounded steps, and the numbers. Kit: ws-9-art-a.js. */
(function () {
  'use strict';
  var A = window.__art; if (!A) return;
  var map = A.map, range = A.range, dot = A.dot, box = A.box, line = A.line, path = A.path, text = A.text, poly = A.poly, delay = A.delay, arrow = A.arrow;

  A.SC.sound = function () {
    // two tones, as in a real sound; 24 samples, rounded to a step of 10 so that the stairs can be seen
    var left = 24, right = 560, top = 24, middle = 86, height = 58, count = 24, wide = (right - left) / count, o = '';
    var wave = function (t) { return 0.72 * Math.sin(2 * Math.PI * t * 2.5) + 0.26 * Math.sin(2 * Math.PI * t * 7.5 + 0.6); };
    var Y = function (v) { return middle - v * height; }, X = function (i) { return left + (i + 0.5) * wide; };
    var full = range(269).map(function (i) { var x = left + i * 2; return [x, Y(wave((x - left) / (right - left)))]; });
    var value = range(count).map(function (i) { return Math.round(wave((X(i) - left) / (right - left)) * 10); });
    var stairs = function (i) { return i >= 14; }, dots = function (i) { return i >= 6; };
    // the line of rest, the wave, then the samples on their stems, then the stairs
    o += line(left, middle, right, middle, 'smu w1');
    o += map(count, function (i) { return stairs(i) ? box(left + i * wide + 1, Math.min(middle, Y(value[i] / 10)), wide - 2, Math.max(1.5, Math.abs(value[i]) / 10 * height), 'a', 1.5, 'opacity=".38"') : ''; });
    o += path(poly(full.filter(function (p) { return p[0] <= left + 6 * wide; })), 'sa w3 draw') + path(poly(full.filter(function (p) { return p[0] >= left + 6 * wide; })), 'sa w1', 'opacity=".75"');
    o += map(count, function (i) { return dots(i) ? line(X(i), middle, X(i), Y(value[i] / 10), 'sb w1', stairs(i) ? 'opacity=".5"' : '') + dot(X(i), Y(value[i] / 10), 3.8, 'b pop', delay(0.5 + i * 0.05)) : ''; });
    o += text(left + 3 * wide, 172, 'the wave', 'tx mid') + text(left + 10 * wide, 172, 'measured', 'tx mid') + text(left + 19 * wide, 172, 'rounded', 'tx mid');
    // the file: the same numbers, four to a row
    o += arrow(572, middle, 594, middle, 'smu w2');
    o += box(604, top - 6, 136, 134, 'panel', 6) + box(604, top - 6, 136, 134, 'mu', 6, 'opacity=".5"');
    o += map(count, function (i) { return dots(i) && i < 24 ? text(634 + ((i - 6) % 3) * 44, top + 14 + Math.floor((i - 6) / 3) * 20, value[i], 'tb end pop', delay(0.7 + i * 0.05)) : ''; });
    return o + text(672, 172, 'the file', 'tx mid');
  };
})();
