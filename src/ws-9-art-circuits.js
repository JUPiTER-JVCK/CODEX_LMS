/* Opening picture of the chapter `circuits`: one press of a button on its way through the parts round a chip. Kit: ws-9-art-a.js. */
(function () {
  'use strict';
  var A = window.__art; if (!A) return;
  var map = A.map, range = A.range, dot = A.dot, box = A.box, line = A.line, path = A.path, text = A.text, poly = A.poly, delay = A.delay;

  A.SC.circuits = function () {
    var o = '', wire = 96, ground = 140, label = 180;
    /** The sign for ground: three lines that get shorter. */
    var earth = function (x) { return line(x, ground - 8, x, ground, 'smu3 w2') + line(x - 9, ground, x + 9, ground, 'smu3 w2') + line(x - 5, ground + 5, x + 5, ground + 5, 'smu3 w2') + line(x - 1.5, ground + 10, x + 1.5, ground + 10, 'smu3 w2'); };
    // the button, the resistor and the capacitor to ground
    o += line(24, wire, 48, wire, 'sa w2') + dot(52, wire, 4, 'sa w2 ring') + dot(88, wire, 4, 'sa w2 ring') + line(48, wire - 11, 92, wire - 11, 'sa w3') + line(70, wire - 11, 70, wire - 24, 'sa w3') + line(60, wire - 24, 80, wire - 24, 'sa w3');
    o += line(92, wire, 118, wire, 'sa w2') + path('M118 ' + wire + 'l4 -8l8 16l8 -16l8 16l8 -16l8 16l4 -8', 'sa w2') + line(166, wire, 262, wire, 'sa w2');
    o += dot(196, wire, 3.4, 'a') + line(196, wire, 196, 113, 'sa w2') + line(182, 113, 210, 113, 'sa w3') + line(182, 121, 210, 121, 'sa w3') + line(196, 121, 196, ground, 'smu3 w2') + earth(196);
    // what the voltage does there: it cannot jump
    var rise = range(41).map(function (i) { return [176 + i * 1.7, 66 - 36 * (1 - Math.exp(-i / 9))]; });
    o += path('M164 66h12v-36h68', 'smu w2 dash') + path(poly([[164, 66]].concat(rise)), 'sb w3 draw');
    // the chip with its beat, the crystal and two capacitors at the power pins
    o += box(262, 38, 150, 92, 'panel', 8) + box(262, 38, 150, 92, 'a', 8, 'opacity=".22"');
    o += map(5, function (i) { return box(278 + i * 26, 30, 10, 8, 'mu3', 1.5) + box(278 + i * 26, 130, 10, 8, 'mu3', 1.5); });
    o += path('M282 92' + map(6, function () { return 'v-22h9v22h9'; }), 'sa w2 draw', delay(0.6)) + text(337, 118, 'chip', 'tb mid');
    o += line(309, 138, 309, 150, 'smu3 w2') + line(361, 138, 361, 150, 'smu3 w2') + box(300, 146, 70, 18, 'mu3', 9) + box(306, 150, 58, 4, 'panel', 2, 'opacity=".55"');
    o += map(2, function (i) { var x = 283 + i * 104; return line(x, 30, x, 21, 'smu3 w2') + line(x - 8, 21, x + 8, 21, 'sb w3') + line(x - 8, 14, x + 8, 14, 'sb w3') + line(x, 14, x, 7, 'smu3 w2'); });
    // the transistor
    o += line(412, wire, 470, wire, 'sa w2') + dot(484, wire, 21, 'smu3 w2 ring') + line(476, wire - 12, 476, wire + 12, 'sa w3') + line(470, wire, 476, wire, 'sa w2') + path('M476 ' + (wire - 5) + 'L492 ' + (wire - 15) + 'V44H550', 'sb w2') + path('M476 ' + (wire + 5) + 'L492 ' + (wire + 15) + 'V' + ground, 'sb w2') + earth(492);
    // the relay: a coil round its core, and an arm in the other circuit, which has a battery of its own
    o += map(7, function (i) { return path('M582 ' + (52 + i * 12) + 'C582 ' + (45 + i * 12) + ' 550 ' + (49 + i * 12) + ' 550 ' + (56 + i * 12), 'sb w2', 'opacity=".45"'); });
    o += box(560, 42, 12, 92, 'mu3', 2) + map(7, function (i) { return path('M550 ' + (44 + i * 12) + 'C550 ' + (53 + i * 12) + ' 582 ' + (49 + i * 12) + ' 582 ' + (i < 6 ? 64 + i * 12 - 12 : 128), 'sb w3'); });
    o += path('M582 128V142H598', 'sb w2') + text(602, 146, '+5 V');
    // the diode that catches the kick, pointing at +5 V
    o += path('M526 44V142H582', 'sb w2') + path('M518 86H534L526 100Z', 'b') + line(517, 101, 535, 101, 'sb w3');
    o += line(592, 86, 616, 86, 'smu3 w2 dash') + path('M612 82l5 4l-5 4', 'smu3 w2');
    o += path('M664 122H634V104', 'sc w2') + dot(634, 104, 3.6, 'c') + line(634, 104, 641, 62, 'sc w3') + dot(642, 58, 3.6, 'c') + path('M642 54V32H704V64', 'sc w2') + path('M704 104V122H672', 'sc w2') + line(664, 113, 664, 131, 'sc w2') + line(672, 118, 672, 126, 'sc w3');
    // the lamp
    o += map(8, function (i) { var a = i * Math.PI / 4, x = 704, y = 84; return line(x + 27 * Math.cos(a), y + 27 * Math.sin(a), x + 35 * Math.cos(a), y + 35 * Math.sin(a), 'sb w2 pulse'); });
    o += dot(704, 84, 20, 'sb w2 ring') + dot(704, 84, 20, 'b', 'opacity=".4"') + line(690, 70, 718, 98, 'sb w2') + line(718, 70, 690, 98, 'sb w2');
    return o + text(70, label, 'button', 'tx mid') + text(172, label, 'R and C', 'tx mid') + text(335, label, 'crystal', 'tx mid') + text(484, label, 'transistor', 'tx mid') + text(590, label, 'relay', 'tx mid') + text(704, label, 'lamp', 'tx mid');
  };
})();
