/* Labs of the chapter `circuits`. Every one is an ideal model, computed from the formulas in the text, and says what it leaves out. */
(function () {
  'use strict';
  const { h } = window.__core, V = window.__viz, W = window.__widgets;
  const TURN = 2 * Math.PI;

  const num = (v, digits) => v.toLocaleString('en-GB', { minimumFractionDigits: digits || 0, maximumFractionDigits: digits || 0 });
  const ohms = r => !isFinite(r) ? 'open' : r >= 1e6 ? num(r / 1e6) + ' MΩ' : r >= 1000 ? num(r / 1000, r % 1000 ? 1 : 0) + ' kΩ' : num(r) + ' Ω';
  const volts = v => num(v, 2) + ' V';
  const milli = i => num(i * 1000, 2) + ' mA';
  /** Three figures, for numbers that go from 2 to 500. */
  const three = v => num(v, v >= 99.95 ? 0 : v >= 9.995 ? 1 : 2);
  const both = (a, b) => 1 / (1 / a + 1 / b);

  /* ---------- controls, questions, pictures ---------- */
  function start(args, model) {
    const p = window.__v3lab.panel(args.title, args.about, 'circuits');
    p.root.insertBefore(h('p', { class: 'circ-model', text: 'Ideal model. It leaves out ' + model + '.' }), p.controls);
    return p;
  }

  function choose(p, label, options, value, listener) {
    const select = window.__v3lab.choose(p.controls, label, options, listener);
    select.setAttribute('aria-label', label);              // without it the name of the field would contain every option
    select.value = value;
    return select;
  }

  let asked = 0;
  /** options: [label, reply]; the reply of the right one starts with "Right." */
  function question(p, text, options) {
    const name = 'circ-q' + (++asked), said = h('p', { class: 'circ-said', role: 'status' });
    const set = h('fieldset', { class: 'circ-ask' }, [h('legend', { text })]);
    const inputs = options.map(([label], i) => {
      const input = h('input', { type: 'radio', name, value: String(i) });
      input.addEventListener('change', () => { said.textContent = ''; said.className = 'circ-said'; });
      set.append(h('label', {}, [input, h('span', { text: label })]));
      return input;
    });
    V.button(set, 'Check', () => {
      const i = inputs.findIndex(input => input.checked), reply = i < 0 ? 'Choose an answer first.' : options[i][1];
      said.textContent = reply;
      said.className = 'circ-said ' + (reply.startsWith('Right.') ? 'ok' : 'no');
    });
    set.append(said);
    p.root.append(set);
  }

  /** A picture with a text equivalent. paint(kit) draws in CSS pixels; describe() gives the words for a screen reader. */
  function picture(p, paint, describe, tall) {
    const g = window.__v3lab.graph(p, 'Picture', (c, width, tall, color) => {
      const font = color('--font-ui') || 'sans-serif';
      paint({
        c, width, tall, phone: width < 480,
        line(points, ink, weight, dash) {
          c.beginPath();
          points.forEach(([x, y], i) => { if (i) c.lineTo(x, y); else c.moveTo(x, y); });
          c.strokeStyle = color(ink); c.lineWidth = weight || 1; c.lineJoin = 'round'; c.setLineDash(dash || []); c.stroke(); c.setLineDash([]);
        },
        text(x, y, words, ink, align) { c.font = '500 12px ' + font; c.fillStyle = color(ink || '--mute'); c.textAlign = align || 'left'; c.textBaseline = 'middle'; c.fillText(words, x, y); },
        box(x, y, w, t, ink, alpha) { c.globalAlpha = alpha || 1; c.fillStyle = color(ink); c.fillRect(x, y, w, t); c.globalAlpha = 1; },
        /** A solid arrow head that points from (x, y) in the direction (dx, dy). */
        head(x, y, dx, dy, ink) { c.beginPath(); c.moveTo(x + 6 * dx, y + 6 * dy); c.lineTo(x - 4 * dx - 5 * dy, y - 4 * dy + 5 * dx); c.lineTo(x - 4 * dx + 5 * dy, y - 4 * dy - 5 * dx); c.closePath(); c.fillStyle = color(ink); c.fill(); },
      });
    });
    if (tall) g.canvas.classList.add('circ-tall');
    return () => { g.canvas.setAttribute('aria-label', describe()); g.redraw(); };
  }

  function key(p, rows) { p.root.insertBefore(V.legend(p.controls, rows), p.output); }

  /* ---------- lab-circ-loop ---------- */
  W.circloop = function (args) {
    const SUPPLY = 5, R1 = 1000, L = window.__v3lab, p = start(args, 'the resistance of the wires, tolerance and heat');
    const way = choose(p, 'R1 and R2 are', [['series', 'in series'], ['parallel', 'in parallel']], 'series', draw);
    const second = choose(p, 'R2', [['1000', '1 kΩ'], ['2000', '2 kΩ']], '2000', draw);
    const wire = choose(p, 'The wire of R2 is', [['whole', 'whole'], ['broken', 'broken']], 'whole', draw);
    function look() {
      const r2 = +second.value, series = way.value === 'series', broken = wire.value === 'broken', path = broken ? Infinity : r2;
      const total = series ? R1 + path : both(R1, path), all = SUPPLY / total;
      const i1 = series ? all : SUPPLY / R1, i2 = SUPPLY / (series ? total : path);
      return { r2, series, broken, total, all, i1, i2, v1: i1 * R1, v2: i2 * r2 };
    }
    const redraw = picture(p, k => {
      const s = look(), left = k.phone ? 40 : 90, right = k.width - (k.phone ? 26 : 90), top = 48, bottom = k.tall - 34, middle = (top + bottom) / 2;
      /** A wire: thicker with more current, grey and dashed without any. */
      const run = (points, amps) => k.line(points, amps ? '--v3-accent' : '--dim', amps ? 1.5 + 300 * amps : 1.5, amps ? [] : [4, 4]);
      const part = (x, y, upright, name, r, v) => {
        const w = upright ? 22 : 60, t = upright ? 50 : 22;
        k.box(x - w / 2, y - t / 2, w, t, '--code-bg');
        k.line([[x - w / 2, y - t / 2], [x + w / 2, y - t / 2], [x + w / 2, y + t / 2], [x - w / 2, y + t / 2], [x - w / 2, y - t / 2], [x + w / 2, y - t / 2]], '--fg', 1.5);
        if (upright) { k.text(x - 18, y - 9, name, '--fg', 'right'); k.text(x - 18, y + 9, ohms(r), '--mute', 'right'); k.text(k.phone ? x - 18 : x + 18, k.phone ? y + 27 : y, volts(v), '--fg', k.phone ? 'right' : 'left'); }
        else { k.text(x, y, name, '--fg', 'center'); k.text(x, y + 22, ohms(r), '--mute', 'center'); k.text(x, y + 38, volts(v), '--fg', 'center'); }
      };
      const gap = (x, y) => { k.box(x - 9, y - 9, 18, 18, '--code-bg'); k.line([[x - 6, y - 6], [x + 6, y + 6]], '--bad', 2.5); k.line([[x + 6, y - 6], [x - 6, y + 6]], '--bad', 2.5); };
      const near = left + (right - left) * (s.series ? 0.33 : 0.5), far = s.series ? left + (right - left) * 0.76 : right - (k.phone ? 26 : 10);
      if (s.series) {
        run([[left, middle], [left, top], [right, top], [right, bottom], [left, bottom], [left, middle]], s.all);
        part(near, top, false, 'R1', R1, s.v1);
        part(far, top, false, 'R2', s.r2, s.v2);
        if (s.broken) gap((far + right) / 2 + 15, top);
      } else {
        run([[near, bottom], [left, bottom], [left, top], [near, top]], s.all);
        run([[near, top], [near, bottom]], s.i1);
        run([[near, top], [far, top], [far, bottom], [near, bottom]], s.i2);
        part(near, middle, true, 'R1', R1, s.v1);
        part(far, middle, true, 'R2', s.r2, s.v2);
        if (s.broken) gap((near + far) / 2, top);
      }
      // the supply: a long line for plus, a short one for minus
      k.box(left - 14, middle - 6, 28, 12, '--code-bg');
      k.line([[left - 14, middle - 6], [left + 14, middle - 6]], '--fg', 2);
      k.line([[left - 7, middle + 6], [left + 7, middle + 6]], '--fg', 4);
      k.text(left - 18, middle - 14, '5 V', '--fg', 'right');
      if (s.all) k.head(left + 26, top, 1, 0, '--v3-accent');
      k.text(left, 20, 'from the supply: ' + milli(s.all), '--fg');
      if (!s.series && s.i2) { k.head((near + far) / 2, top, 1, 0, '--v3-accent'); k.text((near + far) / 2, top + 18, milli(s.i2), '--fg', 'center'); }
      if (!s.series) k.head(near, top + 18, 0, 1, '--v3-accent');
    }, () => {
      const s = look();
      return 'A 5 volt supply with R1, 1 kilohm, and R2, ' + s.r2 / 1000 + ' kilohm, ' + (s.series ? 'one after the other in a single loop. ' : 'each in a branch of its own. ') + (s.broken ? 'The wire of R2 is broken. ' : '') + 'The supply delivers ' + milli(s.all) + '.';
    });
    function draw() {
      const s = look(), rows = [['R1, ' + ohms(R1), volts(s.v1), milli(s.i1)], ['R2, ' + ohms(s.r2), volts(s.v2), milli(s.i2)]];
      if (s.broken) rows.push(['the break', volts(SUPPLY), milli(0)]);
      rows.push(['both together, ' + ohms(s.total), volts(SUPPLY), milli(s.all)]);
      p.show(L.table(['Part', 'Voltage across it', 'Current through it'], rows),
        s.series ? (s.broken ? 'One loop, and it is open. No current flows anywhere, so R1 takes no voltage and all 5 V stand across the break.' : 'One loop: the same current goes through both. They share the 5 V in proportion to their resistance.')
          : s.broken ? 'Only the branch of R2 is open. R1 still has a complete loop of its own and notices nothing.' : 'Two loops: each part has the full 5 V and takes its own current. The supply delivers the sum.');
      redraw();
    }
    question(p, '3 kΩ stands in series with two 4 kΩ resistors that are in parallel, on 5 V. One 4 kΩ breaks open. What happens to the current in the other?', [
      ['It stays 0.50 mA', 'That holds for a branch straight across the supply. Here the 3 kΩ takes a share, and the share changes.'],
      ['It doubles to 1 mA', 'The total current falls too: the resistance rose from 5 to 7 kΩ.'],
      ['It rises, from 0.50 mA to 0.71 mA', 'Right. Before, 5 kΩ in all let 1 mA through, half for each. Now 7 kΩ let 0.71 mA through, and all of it goes one way.'],
      ['It falls to zero', 'Its own loop is still complete.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-circ-divider ---------- */
  W.circdivider = function (args) {
    const SUPPLY = 5, R1 = 10000, L = window.__v3lab, p = start(args, 'tolerance and the resistance of the source');
    const pair = choose(p, 'R1 over R2', [['10000', '10 kΩ over 10 kΩ'], ['20000', '10 kΩ over 20 kΩ']], '10000', draw);
    const load = choose(p, 'Load at the tap', [['Infinity', 'none'], ['1000000', '1 MΩ'], ['10000', '10 kΩ'], ['1000', '1 kΩ']], 'Infinity', draw);
    function look() {
      const r2 = +pair.value, rl = +load.value, low = isFinite(rl) ? both(r2, rl) : r2, tap = SUPPLY * low / (R1 + low);
      return { r2, rl, tap, free: SUPPLY * r2 / (R1 + r2), i1: (SUPPLY - tap) / R1, i2: tap / r2, il: isFinite(rl) ? tap / rl : 0 };
    }
    const micro = i => three(i * 1e6) + ' µA';
    const redraw = picture(p, k => {
      const s = look(), top = 20, bottom = k.tall - 16, left = 40, y = v => bottom - (bottom - top) * v / SUPPLY;
      const most = Math.min(460, k.width - left - 126), wide = i => most * i / 460e-6, right = left + 18 + most;
      for (let v = 0; v <= SUPPLY; v++) { k.line([[left, y(v)], [right, y(v)]], '--line', 1); k.text(left - 8, y(v), v + ' V', '--mute', 'right'); }
      const x = left + 14, whole = wide(s.i1), own = wide(s.i2);
      k.box(x, y(SUPPLY), whole, y(s.tap) - y(SUPPLY), '--v3-accent', 0.85);
      k.box(x, y(s.tap), own, y(0) - y(s.tap), '--v3-alt', 0.85);
      if (s.il) k.box(x + own, y(s.tap), Math.max(1.5, whole - own), y(0) - y(s.tap), '--v3-third', 0.85);
      k.line([[x, y(s.tap)], [right + 4, y(s.tap)]], '--fg', 2);
      // the two labels never lie on each other: the lower one gives way
      const shifted = Math.abs(s.free - s.tap) > 0.005, here = y(s.tap), there = y(s.free);
      if (shifted) { k.line([[x, there], [right + 4, there]], '--fg', 1, [4, 4]); k.text(right + 10, there - (here - there < 16 ? 8 : 0), 'no load: ' + volts(s.free)); }
      k.text(right + 10, here + (shifted && here - there < 16 ? 8 : 0), 'tap: ' + num(s.tap, 2) + ' V', '--fg');
    }, () => {
      const s = look();
      return 'A step ladder from 5 volts down to 0. R1 takes ' + volts(SUPPLY - s.tap) + ', and the tap stands at ' + volts(s.tap) + (s.il ? ', lower than the ' + volts(s.free) + ' it has without a load.' : '. Nothing is connected to it.') + ' The width of each block is its current.';
    });
    key(p, [['var(--v3-accent)', 'R1'], ['var(--v3-alt)', 'R2'], ['var(--v3-third)', 'the load']]);
    p.root.insertBefore(h('p', { class: 'circ-model', text: 'In the picture a block is as tall as its voltage and as wide as its current. 1,000 µA (microamperes) are 1 mA.' }), p.output);
    function draw() {
      const s = look(), off = 1 - s.tap / s.free;
      p.show(L.table(['What', 'Here'], [['Voltage at the tap', volts(s.tap)], ['Current through R1', micro(s.i1)], ['Current through R2', micro(s.i2)], ['Current into the load', s.il ? micro(s.il) : 'none']]),
        !s.il ? 'Nothing draws from the tap, so the formula holds: R1 and R2 carry the same current.'
          : 'The load takes a current of its own, and all of it comes through R1. The tap falls by ' + num(off * 100, off < 0.1 ? 1 : 0) + ' %.' + (off < 0.02 ? ' For most uses that is nothing.' : ''));
      redraw();
    }
    question(p, '5 V, R1 = 10 kΩ, R2 = 30 kΩ, and a load of 30 kΩ. What is at the tap?', [
      ['3.75 V', 'That is with no load.'],
      ['3.0 V', 'Right. R2 and the load in parallel make 15 kΩ, and 15 of 25 parts of 5 V are 3 V.'],
      ['2.5 V', 'R2 and the load in parallel make 15 kΩ, not 10.'],
      ['2.0 V', 'That is what is left across R1.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-circ-rc ---------- */
  W.circrc = function (args) {
    const SUPPLY = 3.3, LONGEST = 3000, RISE = Math.log(7 / 3), L = window.__v3lab, p = start(args, 'the resistance of whatever pulls the line low, ringing and leakage');
    const pull = choose(p, 'Pull-up R', [['470', '470 Ω'], ['1000', '1 kΩ'], ['4700', '4.7 kΩ'], ['10000', '10 kΩ']], '10000', draw);
    const bus = choose(p, 'Capacitance C of the line', [['100', '100 pF'], ['200', '200 pF']], '200', draw);
    const limit = choose(p, 'Limit for the climb', [['1000', '1,000 ns (100 kbit/s)'], ['300', '300 ns (400 kbit/s)']], '1000', draw);
    function look() {
      const r = +pull.value, tau = r * bus.value * 1e-3, rise = RISE * tau, sink = (SUPPLY - 0.4) / r;          // times in nanoseconds
      return { r, tau, rise, sink, limit: +limit.value, first: -tau * Math.log(0.7), last: -tau * Math.log(0.3), quick: rise <= +limit.value, light: sink <= 0.003 };
    }
    const redraw = picture(p, k => {
      const s = look(), left = 48, right = k.width - 14, top = 18, bottom = k.tall - 58, x = t => left + (right - left) * t / LONGEST, y = part => bottom - (bottom - top) * part;
      k.box(x(s.first), y(0.7), Math.max(1.5, x(s.last) - x(s.first)), y(0.3) - y(0.7), '--v3-accent', 0.25);
      for (const [part, name] of [[1, '3.3 V'], [0.7, '70 %'], [0.3, '30 %'], [0, '0 V']]) { k.line([[left, y(part)], [right, y(part)]], part % 1 ? '--dim' : '--line', 1, part % 1 ? [4, 4] : []); k.text(left - 8, y(part), name, '--mute', 'right'); }
      const curve = [];
      for (let i = 0; i <= 600; i++) { const t = LONGEST * i / 600; curve.push([x(t), y(1 - Math.exp(-t / s.tau))]); }
      k.line(curve, '--v3-accent', 2.5);
      k.box(x(s.first), bottom + 8, Math.max(2, x(s.last) - x(s.first)), 7, s.quick ? '--ok' : '--bad');
      k.box(x(s.first), bottom + 19, x(s.first + s.limit) - x(s.first), 7, '--v3-alt');
      [0, 1000, 2000, 3000].forEach(t => k.text(x(t), k.tall - 13, num(t) + (t === LONGEST ? ' ns' : ''), '--mute', t === LONGEST ? 'right' : t ? 'center' : 'left'));
    }, () => {
      const s = look();
      return 'The voltage of the line over 3,000 nanoseconds. It climbs from 0 towards 3.3 volts and needs ' + num(s.rise) + ' nanoseconds from 30 to 70 percent. The limit is ' + num(s.limit) + '.';
    });
    key(p, [['var(--v3-accent)', 'the line', 1], ['var(--ok)', 'the climb, in time'], ['var(--bad)', 'the climb, too slow'], ['var(--v3-alt)', 'the limit']]);
    function draw() {
      const s = look();
      p.show(L.table(['What', 'Here', 'Allowed'], [
        ['Time constant R × C', num(s.tau) + ' ns', ''],
        ['Climb from 30 % to 70 %', num(s.rise) + ' ns', 'up to ' + num(s.limit) + ' ns: ' + (s.quick ? 'pass' : 'fail')],
        ['Current while the line is held low', milli(s.sink), 'up to 3.00 mA: ' + (s.light ? 'pass' : 'fail')]]),
      s.quick && s.light ? 'This resistor satisfies both.' : s.quick ? 'Quick enough, but a part that holds the line low has to swallow too much current. Use a larger resistor.' : 'Too slow: the resistor lets the line fill up too gently. Use a smaller one.');
      redraw();
    }
    question(p, 'Limit 300 ns, a 400 pF bus, 3.3 V, and parts that sink only 3 mA at 0.4 V. Which pull-up satisfies both?', [
      ['885 Ω', 'Fast enough, but a part holding the line low must sink 3.3 mA.'],
      ['1.8 kΩ', 'Rise time 610 ns, over 300.'],
      ['3.3 kΩ', '1,118 ns, over three times the limit.'],
      ['No single resistor', 'Right. It would have to be at most 885 Ω and at least 967 Ω. For a full 400 pF bus at this speed the manual requires stronger parts, 6 mA at 0.6 V. Then the floor is 450 Ω, and 885 Ω works. A current source or a switched resistor is another way.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-circ-amp ---------- */
  W.circamp = function (args) {
    const SUPPLY = 5, REST = 2.5, LOW = -1.6, HIGH = 6.6, L = window.__v3lab, p = start(args, 'noise, speed limits, the load, and that many amplifiers stop a little before the rails');
    const peak = choose(p, 'Input, peak', [['0.05', '0.05 V'], ['0.1', '0.1 V'], ['0.2', '0.2 V'], ['0.4', '0.4 V']], '0.1', draw);
    const back = choose(p, 'R2, with R1 = 1 kΩ', [['4', '4 kΩ'], ['9', '9 kΩ'], ['19', '19 kΩ']], '9', draw);
    function look() {
      const gain = 1 + +back.value, wanted = gain * peak.value;
      return { input: +peak.value, gain, wanted, out: Math.min(wanted, REST), flat: wanted <= REST ? 0 : 1 - 2 / Math.PI * Math.asin(REST / wanted) };
    }
    const redraw = picture(p, k => {
      const s = look(), left = 58, right = k.width - 12, x = t => left + (right - left) * t, y = v => k.tall * (HIGH - v) / (HIGH - LOW), c = k.c;
      const wave = value => { const out = []; for (let i = 0; i <= 600; i++) out.push([x(i / 600), y(value(Math.sin(TURN * 2 * i / 600)))]); return out; };
      k.box(left, y(SUPPLY), right - left, y(0) - y(SUPPLY), '--v3-accent', 0.07);
      k.line([[left, y(REST)], [right, y(REST)]], '--line', 1);
      k.line([[left, y(SUPPLY)], [right, y(SUPPLY)]], '--fg', 1);
      k.line([[left, y(0)], [right, y(0)]], '--fg', 1);
      c.save(); c.beginPath(); c.rect(left, 0, right - left, k.tall); c.clip();
      if (s.flat) k.line(wave(v => REST + s.wanted * v), '--dim', 1.5, [4, 4]);
      k.line(wave(v => Math.max(0, Math.min(SUPPLY, REST + s.wanted * v))), '--v3-accent', 2.5);
      k.line(wave(v => REST + s.input * v), '--v3-alt', 2);
      c.restore();
      for (const [v, name] of [[SUPPLY, 'rail 5 V'], [REST, '2.5 V'], [0, 'rail 0 V']]) k.text(left - 6, y(v), name, '--mute', 'right');
    }, () => {
      const s = look();
      return 'Two waves around 2.5 volts: the input with a peak of ' + s.input + ' volts and the output with a peak of ' + num(s.out, 2) + ' volts. ' + (s.flat ? 'The output is cut flat at both rails.' : 'The output stays between the rails at 0 and 5 volts.');
    });
    key(p, [['var(--v3-alt)', 'input', 1], ['var(--v3-accent)', 'output', 1], ['var(--dim)', 'what it was asked for', 1]]);
    function draw() {
      const s = look();
      p.show(L.table(['What', 'Here'], [
        ['Gain, 1 + R2 / R1', num(s.gain) + ' times, ' + num(20 * Math.log10(s.gain)) + ' dB'],
        ['Peak that is asked for', volts(s.wanted)],
        ['Room to each rail', volts(REST)],
        ['Peak that comes out', volts(s.out)],
        ['Share of the time that the output is flat', num(s.flat * 100) + ' %']]),
      s.flat ? 'The amplifier has nothing beyond its rails, so the tops are gone. Less gain or a smaller input brings them back.' : 'It fits: the output is the input, ' + num(s.gain) + ' times as tall.');
      redraw();
    }
    question(p, 'The supply is 3.3 V and the output rests at 1.65 V. The input has a peak of 0.22 V. Which is the largest of these gains that does not clip?', [
      ['4', 'It does not clip, but a larger one does not either.'],
      ['15', '3.3 V each way needs a 6.6 V supply.'],
      ['8', '0.22 × 8 = 1.76 V, past the 1.65 V of room.'],
      ['7', 'Right. 0.22 × 7 = 1.54 V, inside the 1.65 V of room.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-circ-clock ---------- */
  W.circclock = function (args) {
    const CRYSTAL = 12e6, SLOWEST = 750e6, FASTEST = 1600e6, TOP = 133e6, L = window.__v3lab, p = start(args, 'jitter, the time the loop needs to settle, temperature and ageing');
    const error = choose(p, 'Crystal error', [['-30', '−30 ppm'], ['0', '0 ppm'], ['30', '+30 ppm']], '30', draw);
    const times = choose(p, 'Loop divider (multiplies)', ['50', '100', '125', '133'], '125', draw);
    const one = choose(p, 'First output divider', ['5', '6'], '6', draw);
    const two = choose(p, 'Second output divider', ['2', '5'], '2', draw);
    function look() {
      const ppm = +error.value, fast = CRYSTAL * times.value, plan = fast / (one.value * two.value), off = 1 + ppm / 1e6;
      return { ppm, fast: fast * off, out: plan * off, plan, fastOk: fast >= SLOWEST && fast <= FASTEST, outOk: plan <= TOP, day: ppm * 86400 / 1e6 };
    }
    const sign = v => v ? (v > 0 ? '+' : '−') + num(Math.abs(v), 2) : '0.00';
    const redraw = picture(p, k => {
      const s = look(), left = 14, right = k.width - 14;
      /** One scale: the allowed stretch as a band, the value as a pointer above it. */
      const scale = (row, name, from, to, low, high, marks, value, label, fine) => {
        const line = 56 + row * 90, x = v => left + (right - left) * (v - from) / (to - from), at = x(value), half = 44;
        k.text(left, line - 42, name);
        k.box(x(low), line - 4, x(high) - x(low), 8, '--ok', 0.35);
        k.line([[left, line], [right, line]], '--dim', 1);
        for (const m of marks) { k.line([[x(m), line - 4], [x(m), line + 4]], '--mute', 1); k.text(x(m), line + 14, num(m).replace('-', '−'), '--mute', x(m) < left + 8 ? 'left' : 'center'); }
        k.head(at, line - 11, 0, 1, fine ? '--fg' : '--bad');
        k.text(Math.max(left + half, Math.min(right - half, at)), line - 23, label, fine ? '--fg' : '--bad', 'center');
      };
      scale(0, 'Fast oscillator', 500, 1700, 750, 1600, [500, 750, 1600], s.fast / 1e6, num(s.fast / 1e6) + ' MHz', s.fastOk);
      scale(1, 'Output', 0, 170, 0, 133, [0, 133], s.out / 1e6, num(s.out / 1e6) + ' MHz', s.outOk);
      scale(2, 'Error of a clock, in seconds a day', -4, 4, 0, 0, [-3, 0, 3], s.day, sign(s.day) + ' s', true);
    }, () => {
      const s = look();
      return 'Three scales. The fast oscillator at ' + num(s.fast / 1e6) + ' megahertz, ' + (s.fastOk ? 'inside' : 'outside') + ' its band from 750 to 1,600. The output at ' + num(s.out / 1e6) + ' megahertz, ' + (s.outOk ? 'at or below' : 'above') + ' its limit of 133. The clock is ' + num(Math.abs(s.day), 2) + ' seconds a day ' + (s.day < 0 ? 'slow.' : s.day ? 'fast.' : 'off.');
    }, true);
    key(p, [['color-mix(in srgb,var(--ok) 35%,transparent)', 'what the datasheet allows']]);
    function draw() {
      const s = look(), wrong = [s.fastOk ? '' : 'the fast oscillator is outside 750 to 1,600 MHz', s.outOk ? '' : 'the output is over 133 MHz'].filter(Boolean);
      p.show(L.table(['What', 'Here'], [
        ['Fast oscillator', num(s.fast) + ' Hz'],
        ['Output', num(s.out) + ' Hz'],
        ['A clock counting it', s.day ? (s.day > 0 ? 'gains ' : 'loses ') + num(Math.abs(s.day), 2) + ' s a day' : 'keeps time']]),
      (wrong.length ? 'Not allowed: ' + wrong.join(', and ') + '. ' : 'The chip allows this setting' + (s.ppm ? ', counted without the crystal\'s error. ' : '. ')) + (s.ppm ? 'Change the dividers as you like: the seconds a day stay the same.' : 'Give the crystal an error and look at the seconds a day.'));
      redraw();
    }
    question(p, 'A crystal is 20 ppm slow. A clock built on it has its PLL multiplier doubled. How much does it lose a day now?', [
      ['3.5 s', 'Twice the ticks each second, and twice as many make a second. The fraction is unchanged.'],
      ['1.7 s, as before', 'Right. 20 millionths of 86,400 seconds are 1.7 s, whatever the multiplier.'],
      ['0.86 s', 'Multiplying does not average the error away.'],
      ['Nothing', 'A PLL follows its crystal; it has nothing better to compare with.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-circ-relay ---------- */
  W.circrelay = function (args) {
    const COIL = 167, HENRY = 0.1, NEEDS = 4, PIN = 0.016, DIODE = 0.7, SNAP = 1e-6, L = window.__v3lab;
    const p = start(args, 'the movement of the arm, stray capacitance and bouncing contacts. The times are how long the current lives, not when the contacts open');
    const drive = choose(p, 'The coil is switched by', [['pin', 'a 3.3 V pin itself'], ['transistor', 'a transistor, from 5 V']], 'pin', draw);
    const path = choose(p, 'Across the coil', [['none', 'nothing'], ['diode', 'a diode'], ['zener', 'a diode and a 12 V Zener']], 'none', draw);
    function look() {
      const direct = drive.value === 'pin', supply = direct ? 3.3 : 5, amps = supply / COIL, drop = path.value === 'none' ? 0 : path.value === 'diode' ? DIODE : DIODE + 12;
      return { direct, supply, amps, drop, time: drop ? HENRY / COIL * Math.log(1 + amps * COIL / drop) : SNAP, peak: drop ? supply + drop : HENRY * amps / SNAP };
    }
    const life = t => t < 1e-5 ? num(t * 1e6) + ' µs' : num(t * 1000, 2) + ' ms';
    const high = v => v >= 100 ? 'about ' + num(Math.round(v / 10) * 10) + ' V' : num(v, 1) + ' V';
    const redraw = picture(p, k => {
      const s = look(), left = 52, right = k.width - 14, top = 34, bottom = k.tall - 28, from = -0.3, to = 1.5, x = t => left + (right - left) * (t - from) / (to - from), y = i => bottom - (bottom - top) * i / 0.032;
      for (const i of [0, 0.01, 0.02, 0.03]) { k.line([[left, y(i)], [right, y(i)]], '--line', 1); k.text(left - 8, y(i), i * 1000 + (i === 0.03 ? ' mA' : ''), '--mute', 'right'); }
      if (s.direct) { k.line([[left, y(PIN)], [right, y(PIN)]], '--bad', 1.5, [5, 4]); k.text(right, y(PIN) - 9, 'most the pin may give: 16 mA', '--bad', 'right'); }
      k.line([[x(0), top - 12], [x(0), bottom]], '--dim', 1, [3, 3]);
      k.text(x(0) + 6, top - 18, 'the switch opens');
      const trace = [[x(from), y(s.amps)], [x(0), y(s.amps)]], end = s.time * 1000;
      for (let i = 1; i <= 300; i++) { const t = end * i / 300; trace.push([x(t), y(s.drop ? (s.amps + s.drop / COIL) * Math.exp(-t / 1000 * COIL / HENRY) - s.drop / COIL : s.amps * (1 - i / 300))]); }
      trace.push([right, y(0)]);
      k.line(trace, '--v3-accent', 2.5);
      [0, 0.5, 1, 1.5].forEach(t => k.text(x(t), k.tall - 12, t + (t === 1.5 ? ' ms' : ''), '--mute', t === 1.5 ? 'right' : 'center'));
    }, () => {
      const s = look();
      return 'The current in the coil over time. It is ' + num(s.amps * 1000, 1) + ' milliamperes until the switch opens and reaches zero after ' + life(s.time) + '. The switch sees up to ' + high(s.peak) + '.';
    });
    function draw() {
      const s = look();
      p.show(L.table(['What', 'Here', 'Compare'], [
        ['Voltage across the coil', num(s.supply, 1) + ' V', s.supply >= NEEDS ? 'enough: it is sure to work from 4 V' : 'too little: it is sure to work only from 4 V'],
        ['Current in the coil', num(s.amps * 1000, 1) + ' mA', s.direct ? 'too much for the pin: 16 mA' : 'the transistor carries it, not the pin'],
        ['Highest voltage across the open switch', high(s.peak), s.drop ? 'supply plus ' + num(s.drop, 1) + ' V' : 'far above the supply'],
        ['Until the current is zero', life(s.time), s.drop ? 'the lower the opposing voltage, the longer' : 'assumed: how fast a switch opens']]),
      s.drop === 0 ? 'With nowhere to go, the current forces its way across the open switch at a voltage that can destroy it.' : s.drop > 1 ? 'The current still has a path, but against more voltage, so it ends sooner. The switch has to stand that voltage.' : 'The current circles through the diode and dies gently.');
      redraw();
    }
    question(p, 'A 24 V Zener replaces the 12 V one. What changes at switch-off, with the transistor and 5 V?', [
      ['The current dies sooner, and the switch sees a lower voltage', 'The voltage that drains the coil faster also stands across the switch.'],
      ['The current dies later', 'A larger opposing voltage drains the field faster.'],
      ['The current dies sooner, and the switch sees a higher voltage', 'Right. 0.11 ms, and 29.7 V across the switch.'],
      ['Nothing', 'The Zener carries the whole decay current.']]);
    draw();
    return p.root;
  };
})();
