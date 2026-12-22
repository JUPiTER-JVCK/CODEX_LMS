/* RF and wireless instrument chapters, second set: link budget, driver stack, line codes, protocol overhead. Models only: nothing here talks to a radio. */
(function () {
  'use strict';
  const W = window.__widgets;

  /* ---- pure rules, checked against Python in test/rfviz.py ---- */
  const fspl = (metres, mhz) => 20 * Math.log10(metres) + 20 * Math.log10(mhz) - 27.55;
  const noiseFloor = (hz, figure) => -174 + 10 * Math.log10(hz) + figure;
  const LINKS = {
    wifi2: { name: 'Wi-Fi 2.4 GHz, slowest rate', mhz: 2437, tx: 18, gains: 5, hz: 20e6, figure: 6, need: 4, wall: 6 },
    wifi6: { name: 'Wi-Fi 6 GHz, slowest rate', mhz: 5955, tx: 15, gains: 5, hz: 20e6, figure: 6, need: 4, wall: 10 },
    fast: { name: 'Wi-Fi 5 GHz, 80 MHz, fastest rate', mhz: 5180, tx: 16, gains: 5, hz: 80e6, figure: 6, need: 35, wall: 9 },
    ble: { name: 'Bluetooth LE 1M', mhz: 2440, tx: 0, gains: 0, hz: 1e6, figure: 6, need: 8, wall: 6 },
    sensor: { name: 'Sensor at 433.92 MHz', mhz: 433.92, tx: 10, gains: -5, hz: 50e3, figure: 6, need: 10, wall: 3 }
  };
  function link(id, metres, walls) {
    const s = LINKS[id], loss = fspl(metres, s.mhz), received = s.tx + s.gains - loss - walls * s.wall;
    const floor = noiseFloor(s.hz, s.figure);
    return { loss, received, floor, sensitivity: floor + s.need, margin: received - floor - s.need };
  }

  const TRACES = [
    ['USB sees the device', 'lsusb'], ['A module matched and loaded', 'lsmod, modinfo'], ['ROM patch loaded', 'dmesg: HW/SW Version'],
    ['Main firmware started', 'dmesg: WM Firmware Version'], ['Radio registered', 'iw list'], ['Interface exists', 'iw dev'],
    ['Channel allowed', 'iw reg get'], ['Connected, with an address', 'iw dev link, ip addr']
  ];
  const FAULTS = {
    none: [8, 'Nothing is wrong. Every step left its trace.', 'Use this as the pattern to compare with.'],
    cable: [0, 'The plug, the port or the cable.', 'Try another port and cable, without a hub. Nothing in software can help yet.'],
    id: [1, 'No driver knows this USB ID, or the kernel is too old.', 'Compare the ID with modinfo -F alias mt7921u.'],
    files: [2, 'The firmware files are missing: error -2.', 'Install the firmware package of your distribution, then replug.'],
    crash: [3, 'The patch loaded and the main program did not start.', 'Compare the dates of kernel and firmware package. Then try a cold restart.'],
    region: [6, 'Everything works, but the country rules disable this channel.', 'Read iw reg get, including the block for the adapter itself.'],
    password: [7, 'The radio is fine. Joining the network failed.', 'Read the log of wpa_supplicant or NetworkManager. The driver is not involved.']
  };

  /** Half-symbol levels (four per bit) for a line code. */
  function lineCode(code, bits) {
    const map = { nrz: ['0000', '1111'], pwm: ['1110', '1000'], ppm: ['10', '1000'], manchester: ['1100', '0011'] }[code];
    return bits.split('').map(b => map[+b]).join('');
  }
  /** Longest stretch without a change, in quarter bits. */
  const longestRun = levels => Math.max(0, ...(levels.match(/0+|1+/g) || []).map(x => x.length));

  const STACKS = {
    ble: { name: 'Bluetooth LE, encrypted write (1M)', us: 8, max: 244, layers: [['Preamble and access address', 5], ['Link header, MIC and CRC', 9], ['L2CAP', 4], ['ATT', 3]] },
    zigbee: { name: 'Zigbee command', us: 32, max: 79, layers: [['Preamble, SFD, length', 6], ['802.15.4 MAC and checksum', 11], ['Zigbee network and security', 26], ['APS and ZCL', 11]] },
    thread: { name: 'Thread, UDP (compressed)', us: 32, max: 96, layers: [['Preamble, SFD, length', 6], ['802.15.4 MAC, security, checksum', 21], ['6LoWPAN and UDP', 10]] },
    plain: { name: 'Thread, UDP (IPv6 not compressed)', us: 32, max: 57, layers: [['Preamble, SFD, length', 6], ['802.15.4 MAC, security, checksum', 21], ['IPv6 and UDP', 49]] }
  };
  function overhead(id, payload) {
    const s = STACKS[id], extra = s.layers.reduce((a, x) => a + x[1], 0);
    return { extra, total: extra + payload, us: (extra + payload) * s.us, share: payload / (extra + payload) };
  }
  window.__rf = Object.assign(window.__rf || {}, { fspl, noiseFloor, link, lineCode, longestRun, overhead });

  W.rflink = function () {
    const L = window.__v3lab;
    const p = L.panel('Will the signal arrive?', 'Choose a radio, a distance and some walls. The model uses free space loss and a typical value for each wall. A real room can differ by 10 dB or more.', 'rf');
    const pick = L.choose(p.controls, 'Radio link', Object.entries(LINKS).map(([id, s]) => [id, s.name]), draw);
    const far = L.field(p.controls, 'Distance (metres)', 'input', { type: 'range', min: 1, max: 200, step: 1, value: 10 }, draw);
    const walls = L.field(p.controls, 'Walls', 'input', { type: 'range', min: 0, max: 6, step: 1, value: 1 }, draw);
    function draw() {
      const s = LINKS[pick.value], r = link(pick.value, +far.value, +walls.value), db = v => v.toFixed(0) + ' dBm';
      const bar = v => Math.max(0, v + 140);
      p.show(L.bars([['Received', bar(r.received), db(r.received)], ['Needed', bar(r.sensitivity), db(r.sensitivity)], ['Noise floor', bar(r.floor), db(r.floor)]], 160),
        far.value + ' m, ' + walls.value + (walls.value === '1' ? ' wall. ' : ' walls. ') + s.tx + ' dBm sent, ' + (s.gains < 0 ? '−' + -s.gains : '+' + s.gains) + ' dB antennas, −' + r.loss.toFixed(0) + ' dB distance, −' + +walls.value * s.wall + ' dB for walls.',
        (r.margin >= 10 ? 'Works, with a margin of ' : r.margin >= 0 ? 'Works on a good day. The margin is only ' : 'Does not decode. Short by ') + Math.abs(r.margin).toFixed(0) + ' dB.');
    }
    draw();
    return p.root;
  };

  W.rfstack = function () {
    const L = window.__v3lab;
    const p = L.panel('Which step failed?', 'Choose a fault. The table shows which traces you would still find on the way from the plug to a connection.', 'rf');
    const pick = L.choose(p.controls, 'Fault', [['files', 'Firmware package missing'], ['cable', 'Bad cable or port'], ['id', 'Unknown USB ID'], ['crash', 'Firmware does not start'], ['region', 'Channel not allowed here'], ['password', 'Wrong network password'], ['none', 'No fault']], draw);
    function draw() {
      const [good, cause, next] = FAULTS[pick.value];
      const rows = TRACES.map((t, i) => [i + 1, t[0], t[1], i < good ? 'present' : i === good ? 'first missing' : 'missing']);
      const grid = L.table(['Step', 'What should be true', 'Where to look', 'Trace'], rows);
      Array.from(grid.tBodies[0].rows).forEach((row, i) => { row.className = i < good ? 'lesson-pass' : i === good ? 'lesson-miss' : ''; });
      p.show(grid, cause + ' ' + next);
    }
    draw();
    return p.root;
  };

  W.rflinecode = function () {
    const L = window.__v3lab;
    const p = L.panel('Eight bits, four line codes', 'The transmitter is on or off. Change the bits, the code and the noise. The dashed line is the receiver’s threshold.', 'rf');
    const input = L.field(p.controls, 'Bits (up to 12)', 'input', { type: 'text', value: '10110010', maxLength: 12 }, draw);
    const code = L.choose(p.controls, 'Line code', [['pwm', 'PWM: length of the pulse'], ['nrz', 'NRZ: level is the bit'], ['ppm', 'PPM: length of the gap'], ['manchester', 'Manchester: direction of the change']], draw);
    const noise = L.field(p.controls, 'Noise (per cent of the signal)', 'input', { type: 'range', min: 0, max: 100, step: 5, value: 10 }, draw);
    let wave = [];
    const g = L.graph(p, 'Signal strength over time with the decision threshold', (c, width, height, color) => {
      const y = v => height - 24 - v * (height - 52);
      c.strokeStyle = color('--line'); c.setLineDash([5, 5]); c.beginPath(); c.moveTo(0, y(.5)); c.lineTo(width, y(.5)); c.stroke(); c.setLineDash([]);
      c.strokeStyle = color('--v3-accent'); c.lineWidth = 2; c.beginPath();
      wave.forEach((v, i) => { const x = 8 + i * (width - 16) / Math.max(1, wave.length - 1); i ? c.lineTo(x, y(v)) : c.moveTo(x, y(v)); });
      c.stroke();
    });
    function draw() {
      if (!/^[01]{1,12}$/.test(input.value)) { p.show('Enter 1 to 12 bits, only 0 and 1.'); return; }
      const levels = lineCode(code.value, input.value), amount = +noise.value / 100;
      let seed = 7, wrong = 0;
      const random = () => { seed = seed * 16807 % 2147483647; return seed / 2147483647 * 2 - 1; };
      wave = [];
      for (const l of levels) for (let k = 0; k < 6; k++) { const v = +l + amount * random(); wave.push(Math.max(-.25, Math.min(1.25, v))); if ((v > .5) !== (l === '1')) wrong++; }
      const run = longestRun(levels) / 4;
      p.show(L.code(levels.replace(/1/g, '█').replace(/0/g, '·')),
        'Message takes ' + (levels.length / 4) + ' bit times. Longest stretch without a change: ' + run + (run === 1 ? ' bit time.' : ' bit times.'),
        wrong ? wrong + ' of ' + wave.length + ' samples fall on the wrong side of the threshold. A receiver must average or use two thresholds.' : 'Every sample falls on the right side of the threshold.');
      g.redraw();
    }
    draw();
    return p.root;
  };

  W.rflayers = function () {
    const L = window.__v3lab;
    const p = L.panel('Who uses the bytes?', 'Choose a system and the size of your message. Header sizes are typical values, close to those in the lab captures.', 'rf');
    const pick = L.choose(p.controls, 'System', Object.entries(STACKS).map(([id, s]) => [id, s.name]), draw);
    const size = L.field(p.controls, 'Message (bytes)', 'input', { type: 'range', min: 1, max: 100, step: 1, value: 7 }, draw);
    function draw() {
      const s = STACKS[pick.value], n = +size.value;
      if (n > s.max) { p.show('Too long for one frame. ' + s.name + ' has room for ' + s.max + ' bytes here, so this message must be split.'); return; }
      const r = overhead(pick.value, n);
      p.show(L.bars([...s.layers.map(x => [x[0], x[1], x[1] + ' bytes']), ['Your message', n, n + ' bytes']], Math.max(49, n)),
        r.total + ' bytes on the air, ' + r.us + ' µs. Your message is ' + Math.round(r.share * 100) + ' per cent of it.',
        'Acknowledgements, pauses and repeats come on top.');
    }
    draw();
    return p.root;
  };
})();
