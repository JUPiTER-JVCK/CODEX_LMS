/* RF and wireless instrument chapters. Models only: nothing here talks to a radio. The data comes from labs/rf through the widget arguments. */
(function () {
  'use strict';
  const W = window.__widgets;
  const CHARSET = '#ABCDEFGHIJKLMNOPQRSTUVWXYZ#####_###############0123456789######';

  /* ---- pure rules, checked against Python in test/rfviz.py ---- */
  function claim(report, id) {
    const has = mode => report.modes.includes(mode);
    if (id === 'chip') return ['Supported', 'The USB ID names the MediaTek MT7921 family. Several products share it, so the label on the case still has to name the model.'];
    if (id === 'model') return ['Not shown', 'The same USB ID is used by other MT7921 adapters. Check the label and the seller’s documents.'];
    if (id === 'ap') return has('AP') ? ['Supported', 'iw lists AP. Start an isolated lab network to prove it.'] : ['Contradicted', 'iw does not list AP on this kernel.'];
    if (id === 'monitor') return has('monitor') ? ['Supported', 'iw lists monitor. That is a declared mode, not a captured frame.'] : ['Contradicted', 'There is no monitor mode here.'];
    if (id === 'capture') return has('monitor') ? ['Not shown', 'Listed is not proven. Capture your own access point on this exact kernel and count its beacons.'] : ['Contradicted', 'Without monitor mode there is nothing to test.'];
    if (id === 'inject') return has('monitor') ? ['Not shown', 'None of these outputs tests injection. It depends on the kernel, so record it as unverified.'] : ['Contradicted', 'Without monitor mode there is nothing to test.'];
    return report.six_ghz.startsWith('enabled') ? ['Supported', 'The channels are enabled for listening. The no-IR flag still forbids transmitting first.'] : ['Contradicted', 'The report says: ' + report.six_ghz + '. That is a regulatory or driver limit, not a missing access point.'];
  }

  /** Where a real frequency lands after sampling at rate fs without a filter (0 to fs/2). */
  const fold = (f, fs) => Math.abs(f - fs * Math.round(f / fs));
  /** Where a complex offset lands inside -fs/2 to fs/2. */
  const wrap = (f, fs) => f - fs * Math.floor(f / fs + 0.5);

  function spectrum(offset, fs, size) {
    const out = [];
    for (let k = -size / 2; k < size / 2; k++) {
      let re = 0, im = 0;
      for (let n = 0; n < size; n++) {
        const hann = 0.5 - 0.5 * Math.cos(2 * Math.PI * n / size);
        const a = 2 * Math.PI * n * (offset / fs - k / size);
        re += hann * Math.cos(a); im += hann * Math.sin(a);
      }
      out.push(20 * Math.log10(Math.hypot(re, im) / (size / 2) + 1e-4));
    }
    return out;
  }

  const bytesOf = hex => hex.match(/../g).map(x => parseInt(x, 16));
  function crc24(bytes) {
    let reg = 0;
    for (const byte of bytes) {
      reg ^= byte << 16;
      for (let i = 0; i < 8; i++) { reg <<= 1; if (reg & 0x1000000) reg ^= 0x1FFF409; }
    }
    return reg;
  }
  function flip(hex, bit) {
    const raw = bytesOf(hex); raw[bit >> 3] ^= 0x80 >> (bit & 7);
    return raw.map(x => x.toString(16).padStart(2, '0')).join('').toUpperCase();
  }
  function modes(hex) {
    const raw = bytesOf(hex), bits = raw.map(x => x.toString(2).padStart(8, '0')).join('');
    let name = '';
    for (let i = 40; i < 88; i += 6) name += CHARSET[parseInt(bits.slice(i, i + 6), 2)];
    return { df: raw[0] >> 3, icao: hex.slice(2, 8), type: raw[4] >> 3, callsign: name.replace(/_+$/, ''), sent: hex.slice(22), computed: crc24(raw.slice(0, 11)).toString(16).padStart(6, '0').toUpperCase(), ok: crc24(raw) === 0 };
  }

  function sweep(line) {
    const cells = line.split(',').map(x => x.trim());
    const low = +cells[2], step = +cells[4], levels = cells.slice(6).map(Number);
    const best = levels.indexOf(Math.max(...levels));
    return { time: cells[1], low, step, levels, peak: low + step * best };
  }
  /** Peaks corrected for a receiver that reads ppm parts per million high. */
  const correct = (peak, ppm) => peak / (1 + ppm / 1e6);

  const bleFreq = channel => channel === 37 ? 2402 : channel === 38 ? 2426 : channel === 39 ? 2480 : channel <= 10 ? 2404 + 2 * channel : 2406 + 2 * channel;
  const wpanFreq = channel => 2405 + 5 * (channel - 11);

  window.__rf = Object.assign(window.__rf || {}, { claim, fold, wrap, spectrum, crc24: hex => crc24(bytesOf(hex)), flip, modes, sweep, correct, bleFreq, wpanFreq });

  function trace(p, label, points, limits) {
    const g = window.__v3lab.graph(p, label, (c, width, height, color) => {
      const list = points(), [low, high] = limits;
      c.strokeStyle = color('--line'); c.beginPath(); c.moveTo(0, height - 18); c.lineTo(width, height - 18); c.stroke();
      c.strokeStyle = color('--v3-accent'); c.lineWidth = 2; c.beginPath();
      list.forEach((v, i) => {
        const x = 8 + i * (width - 16) / (list.length - 1), y = 10 + (high - Math.max(low, v)) / (high - low) * (height - 32);
        i ? c.lineTo(x, y) : c.moveTo(x, y);
      });
      c.stroke();
    });
    return g;
  }

  W.rfadapter = function (args) {
    const L = window.__v3lab;
    const p = L.panel('Does this report support the claim?', 'Pick a kernel report for the same adapter, then a claim somebody made about it. The reports are synthetic.', 'rf');
    const pick = L.choose(p.controls, 'Kernel report', args.reports.map((r, i) => [i, 'Linux ' + r.kernel]), draw);
    const what = L.choose(p.controls, 'Claim', [['chip', 'It has an MT7921 chip'], ['model', 'It is an AWUS036AXML'], ['ap', 'It offers AP mode'], ['monitor', 'It offers monitor mode'], ['capture', 'It captures frames in monitor mode'], ['inject', 'It can inject frames'], ['six', 'It may listen on 6 GHz']], draw);
    function draw() {
      const r = args.reports[+pick.value], [verdict, why] = claim(r, what.value);
      const grid = L.table(['Source', 'Says'], [['lsusb', r.lsusb.slice(r.lsusb.indexOf('ID'))], ['dmesg', r.dmesg.join('\n')], ['iw list, modes', r.modes.join(', ') || 'no wireless device'], ['iw reg get', r.regdomain ? 'country ' + r.regdomain : '(nothing)'], ['6 GHz channels', r.six_ghz]]);
      p.show(grid, verdict + '. ' + why);
    }
    draw();
    return p.root;
  };

  W.rfiq = function () {
    const L = window.__v3lab;
    const p = L.panel('Move a tone through the sampled band', 'The receiver sits at offset 0. A signal above it turns one way, a signal below it the other way. This model has no filter, so you can watch a tone wrap round the edge.', 'rf');
    const rate = L.choose(p.controls, 'Sample rate', [['1024', '1.024 MS/s'], ['2048', '2.048 MS/s'], ['2400', '2.4 MS/s']], draw);
    const tone = L.field(p.controls, 'Signal offset from centre (kHz)', 'input', { type: 'range', min: -1400, max: 1400, step: 50, value: 100 }, draw);
    tone.parentElement.classList.add('v3-wide');
    let levels = [0, 0];
    const g = trace(p, 'Spectrum of the sampled signal, from minus half the sample rate to plus half', () => levels, [-80, 0]);
    function draw() {
      const fs = +rate.value, f = +tone.value, seen = wrap(f, fs), size = 64;
      levels = spectrum(f, fs, size);
      const pairs = [0, 1, 2, 3].map(n => { const a = 2 * Math.PI * n * f / fs; return [n, Math.round(127.5 + 80 * Math.cos(a)), Math.round(127.5 + 80 * Math.sin(a))]; });
      p.show('Visible band ' + (-fs / 2) + ' to +' + fs / 2 + ' kHz · one bin is ' + (fs / size).toFixed(1) + ' kHz',
        'Tone at ' + f + ' kHz appears at ' + seen + ' kHz. ' + (seen === f ? 'It is inside the band.' : 'It is outside the band, so it wrapped round: an alias.'),
        L.table(['Sample', 'I byte', 'Q byte'], pairs));
      g.redraw();
    }
    draw();
    return p.root;
  };

  W.rffold = function () {
    const L = window.__v3lab;
    const p = L.panel('Fold a shortwave signal', 'Direct sampling takes 28.8 million real samples a second. Anything above half of that is folded back below it.', 'rf');
    const input = L.field(p.controls, 'Signal at the antenna (MHz)', 'input', { type: 'range', min: 0.5, max: 28.5, step: 0.1, value: 20 }, draw);
    input.parentElement.classList.add('v3-wide');
    function draw() {
      const f = +input.value, seen = fold(f, 28.8), other = 28.8 - f;
      p.show(L.bars([['At the antenna', f, f.toFixed(1) + ' MHz'], ['After sampling', seen, seen.toFixed(1) + ' MHz']], 28.8),
        f.toFixed(1) + ' MHz and ' + other.toFixed(1) + ' MHz give the same samples. ' + (f > 14.4 ? 'This one is above 14.4 MHz, so it lands on the lower one.' : 'This one is below 14.4 MHz and stays put, but its partner can land on top of it.'),
        'To tell them apart, use a filter in front of the receiver or compare with a known transmission.');
    }
    draw();
    return p.root;
  };

  W.rfadsb = function (args) {
    const L = window.__v3lab;
    const p = L.panel('Break one bit of an aircraft frame', 'Pick a synthetic 112-bit frame and flip a bit. The fields still decode. Only the CRC says whether to believe them.', 'rf');
    const pick = L.choose(p.controls, 'Frame', args.frames.map((f, i) => [i, 'Frame ' + (i + 1)]), draw);
    const bit = L.field(p.controls, 'Bit to flip (0 to 111, empty for none)', 'input', { type: 'number', min: 0, max: 111, step: 1 }, draw);
    function draw() {
      const n = bit.value === '' ? null : +bit.value;
      if (n !== null && !(Number.isInteger(n) && n >= 0 && n <= 111)) { p.show('Choose a whole number from 0 to 111.'); return; }
      const hex = n === null ? args.frames[+pick.value] : flip(args.frames[+pick.value], n), m = modes(hex);
      const grid = L.table(['Field', 'Hex digits', 'Value'], [['Format and capability', hex.slice(0, 2), 'DF' + m.df], ['ICAO address', hex.slice(2, 8), m.icao], ['Message', hex.slice(8, 22), 'type ' + m.type + (m.type >= 1 && m.type <= 4 ? ', callsign ' + m.callsign : ', not an identification')], ['CRC-24', m.sent, 'computed ' + m.computed]]);
      grid.tBodies[0].rows[3].className = m.ok ? 'lesson-pass' : 'lesson-miss';
      p.show(L.code(hex), grid, m.ok ? 'CRC good. The fields arrived as they were sent.' : 'CRC failed. Discard every field, even the ones that look right.');
    }
    draw();
    return p.root;
  };

  W.rfsweep = function (args) {
    const L = window.__v3lab;
    const rows = args.csv.trim().split('\n').map(sweep);
    const p = L.panel('Is the transmitter drifting?', 'Step through five synthetic sweeps, then ask how much of the movement a frequency error in the receiver could explain.', 'rf');
    const pick = L.choose(p.controls, 'Sweep', rows.map((r, i) => [i, r.time]), draw);
    const ppm = L.field(p.controls, 'Receiver error (ppm)', 'input', { type: 'number', min: -100, max: 100, step: 1, value: 1 }, draw);
    let levels = rows[0].levels;
    const g = trace(p, 'Signal level across 433.900 to 433.960 MHz for the chosen sweep', () => levels, [-60, -10]);
    const mhz = f => (f / 1e6).toFixed(6);
    function draw() {
      const error = +ppm.value;
      if (ppm.value === '' || Math.abs(error) > 100) { p.show('Choose an error from -100 to 100 ppm.'); return; }
      const now = rows[+pick.value]; levels = now.levels;
      const first = correct(rows[0].peak, error), last = correct(rows[rows.length - 1].peak, error);
      p.show(L.table(['Reading', 'MHz'], [['Peak in this sweep', mhz(now.peak)], ['Corrected for ' + error + ' ppm', mhz(correct(now.peak, error))]]),
        'A steady error of ' + error + ' ppm moves every peak by ' + Math.abs(now.peak - correct(now.peak, error)).toFixed(0) + ' Hz.',
        'First to last sweep: ' + ((last - first) / 1000).toFixed(1) + ' kHz of movement remains. A steady receiver error cannot make a peak move; a warming receiver could, so check a second reference.');
      g.redraw();
    }
    draw();
    return p.root;
  };

  W.rfpins = function (args) {
    const L = window.__v3lab, names = Object.keys(args.boards);
    const p = L.panel('Will you see the light?', 'Firmware drives pins, not colours. Choose which board the firmware was built for and which board you are holding.', 'rf');
    const built = L.choose(p.controls, 'Firmware built for', names, draw), held = L.choose(p.controls, 'Board in your hand', names, draw);
    built.value = 'PCA10059';
    function draw() {
      const target = args.boards[built.value].leds, real = args.boards[held.value].leds;
      const rows = Object.entries(target).map(([pin, colour]) => [pin, colour, real[pin] || 'nothing fitted']);
      const seen = rows.filter(r => r[2] !== 'nothing fitted').length;
      p.show(L.table(['Pin driven', 'Firmware expects', 'You see'], rows), seen + ' of ' + rows.length + ' indicators visible. ' + (built.value === held.value ? 'Firmware and board match.' : 'A dark LED here says nothing about whether the flash worked. Look at how the device enumerates on USB.'));
    }
    draw();
    return p.root;
  };

  W.rfchannel = function () {
    const L = window.__v3lab;
    const p = L.panel('One radio, one channel', 'Tune the sniffer and place the network. A receiver hears a channel only while it is tuned there.', 'rf');
    const mode = L.choose(p.controls, 'Protocol', [['wpan', 'Zigbee or Thread (802.15.4)'], ['ble', 'Bluetooth LE advertising']], fill);
    const sniff = L.choose(p.controls, 'Sniffer channel', [], draw), net = L.choose(p.controls, 'Transmitter channel', [], draw);
    function fill() {
      const list = mode.value === 'ble' ? [37, 38, 39] : Array.from({ length: 16 }, (_, i) => i + 11);
      for (const s of [sniff, net]) s.replaceChildren(...list.map(n => window.__core.h('option', { value: n, text: 'Channel ' + n })));
      net.value = mode.value === 'ble' ? 38 : 20; sniff.value = mode.value === 'ble' ? 37 : 15;
      draw();
    }
    function draw() {
      const freq = mode.value === 'ble' ? bleFreq : wpanFreq, a = freq(+sniff.value), b = freq(+net.value);
      p.show(L.table(['', 'Channel', 'Centre'], [['Sniffer', sniff.value, a + ' MHz'], ['Transmitter', net.value, b + ' MHz']]),
        a === b ? 'Same channel: frames can be heard, if the signal is strong enough.' : 'Different channels, ' + Math.abs(a - b) + ' MHz apart: the capture is empty. That proves nothing about the network.',
        mode.value === 'ble' ? 'Advertisers normally repeat on 37, 38 and 39 in turn, so a scanner parked on one still hears some of them.' : 'The network stays on its channel, so step through 11 to 26 until you hear your own beacons.');
    }
    fill();
    return p.root;
  };

  W.rfreport = function (args) {
    const L = window.__v3lab;
    const p = L.panel('Edit the report', 'Seven draft lines from the lab captures. Decide what may be published as a finding. A line needs an asset on the list, evidence that was checked, and a claim no bigger than that evidence.', 'rf');
    const picks = args.items.map((item, i) => L.choose(p.controls, (i + 1) + '. ' + item.text, [['', 'Decide'], ['keep', 'Report it'], ['drop', 'Leave it out']], () => p.show('Check the report when you are ready.')));
    picks.forEach(s => s.parentElement.classList.add('v3-wide'));
    L.button(p.controls, 'Check the report', () => {
      const rows = args.items.map((item, i) => [i + 1, !picks[i].value ? 'Undecided' : (picks[i].value === 'keep') === item.keep ? 'Agreed' : 'Look again', picks[i].value ? item.why : '']);
      const right = rows.filter(r => r[1] === 'Agreed').length, grid = L.table(['Line', 'Result', 'Reason'], rows);
      Array.from(grid.tBodies[0].rows).forEach((row, i) => { row.className = rows[i][1] === 'Agreed' ? 'lesson-pass' : 'lesson-miss'; });
      p.show(right + ' of ' + rows.length + ' decisions agree with the scope and the evidence.', grid);
    });
    p.show('Check the report when you are ready.');
    return p.root;
  };
})();
