/* Opening picture of the chapter `hardware`: a board from above, and lines as thick as the data they can carry. Kit: ws-9-art-a.js. */
(function () {
  'use strict';
  var A = window.__art; if (!A) return;
  var map = A.map, dot = A.dot, box = A.box, path = A.path, line = A.line, text = A.text, delay = A.delay;

  A.SC.hardware = function () {
    // ceilings in GB/s: two channels of DDR5-4800, PCIe 4.0 with 16 and with 4 lanes, SATA, USB 10Gbps, Ethernet at 1 Gb/s
    var CEILING = { memory: 76.8, graphics: 31.5, m2: 7.9, sata: 0.6, usb: 1.25, network: 0.125 };
    /** A trace on the board; its area of copper follows the ceiling, so the width follows the root, and the thinnest stays visible. */
    var trace = function (name, d, wait) { return path(d, 'sb draw', 'style="stroke-width:' + Math.max(1.2, Math.sqrt(CEILING[name]) * 1.15).toFixed(1) + 'px;--d:' + wait + 's"'); };
    var o = '', label = 182;
    // the board
    o += box(168, 8, 500, 156, 'a', 8, 'opacity=".13"') + box(168, 8, 500, 156, 'smu w2', 8) + map(4, function (i) { return dot(178 + (i % 2) * 480, 18 + (i > 1 ? 136 : 0), 3.5, 'panel') + dot(178 + (i % 2) * 480, 18 + (i > 1 ? 136 : 0), 3.5, 'smu w1'); });
    // the lines between the parts
    o += trace('memory', 'M374 60H452', 0) + trace('graphics', 'M326 92V124', 0.2) + trace('m2', 'M374 78H410V132H466', 0.4) + trace('sata', 'M278 70H196V88H134', 0.6);
    o += trace('usb', 'M374 90H424V108H606V94H624', 0.8) + trace('network', 'M374 84H432V100H584V44H624', 1);
    // the processor under its heat sink
    o += box(278, 24, 96, 68, 'panel', 4) + box(278, 24, 96, 68, 'a', 4, 'opacity=".45"') + map(8, function (i) { return box(284 + i * 11, 30, 5, 56, 'a', 1.5); });
    // two memory modules, one on each channel
    o += map(2, function (i) { var y = 22 + i * 44; return box(452, y, 128, 26, 'panel', 3) + box(452, y, 128, 26, 'c', 3, 'opacity=".4"') + map(6, function (k) { return box(460 + k * 20, y + 5, 14, 12, 'mu3', 1.5); }) + map(14, function (k) { return line(458 + k * 8.8, y + 21, 458 + k * 8.8, y + 25, 'sb w1'); }); });
    // a graphics card in the long slot, with its own memory and a fan
    o += box(226, 122, 200, 34, 'panel', 4) + box(226, 122, 200, 34, 'mu3', 4, 'opacity=".55"') + dot(262, 139, 13, 'panel') + map(6, function (i) { var q = i * Math.PI / 3; return line(262, 139, 262 + 11 * Math.cos(q), 139 + 11 * Math.sin(q), 'smu3 w2'); });
    o += box(296, 129, 26, 20, 'a', 2) + map(4, function (i) { return box(336 + i * 21, 131, 14, 16, 'c', 1.5, 'opacity=".75"'); });
    // the M.2 stick, held by one screw
    o += box(466, 122, 112, 22, 'panel', 2) + box(466, 122, 112, 22, 'b', 2, 'opacity=".45"') + map(3, function (i) { return box(478 + i * 30, 126, 22, 14, 'mu3', 1.5); }) + dot(578, 133, 4, 'mu3');
    // the ports on the edge
    o += box(624, 28, 44, 32, 'mu3', 3) + box(632, 36, 28, 18, 'panel', 1.5) + box(624, 84, 44, 20, 'mu3', 3) + box(632, 89, 28, 10, 'panel', 5) + box(638, 92, 16, 4, 'mu3', 2);
    o += line(668, 44, 736, 44, 'smu3 w3') + line(668, 94, 736, 94, 'smu3 w3');
    // the hard disk: platter, arm, head
    o += box(18, 26, 116, 128, 'panel', 6) + box(18, 26, 116, 128, 'mu', 6) + dot(70, 78, 44, 'panel') + map(4, function (i) { return dot(70, 78, 14 + i * 9, 'smu w1'); }) + dot(70, 78, 5, 'mu3');
    o += line(118, 138, 92, 98, 'sa w3') + dot(92, 98, 3.6, 'a pop', delay(1)) + dot(118, 138, 7, 'a');
    return o + text(76, label, 'hard disk', 'tx mid') + text(326, label, 'graphics card', 'tx mid') + text(522, label, 'M.2 drive', 'tx mid') + text(516, 84 - 24, 'memory', 'tb mid') + text(708, 36, 'network', 'tx mid') + text(706, 86, 'USB', 'tx mid') + text(222, 58, 'processor', 'tx mid');
  };
})();
