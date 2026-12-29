/* Labs of the chapter `hardware`. Every one is a small model, computed from the sums in the text, and says what it leaves out.
   The pictures are SVG in CSS pixels. Their parts carry data-n (a name) and data-v (a value), which test/hardware.py reads. */
(function () {
  'use strict';
  const { h } = window.__core, V = window.__viz, W = window.__widgets;
  const LANE = { 3: 8000 * 128 / 130 / 8, 4: 16000 * 128 / 130 / 8, 5: 32000 * 128 / 130 / 8 };   // MB/s for one PCIe lane: 128 of 130 bits are data

  const num = (v, digits) => v.toLocaleString('en-GB', { minimumFractionDigits: digits || 0, maximumFractionDigits: digits || 0 });
  /** A time given in seconds, in the unit that suits it. */
  const time = s => s < 0.001 ? num(s * 1e6, 1) + ' µs' : s < 1 ? num(s * 1000, 1) + ' ms' : s < 600 ? num(s, 1) + ' s' : num(s / 60) + ' minutes';
  const plural = (n, word) => num(n) + ' ' + word + (n === 1 ? '' : 's');

  /* ---------- controls, questions, pictures ---------- */
  function start(args, model) {
    const p = window.__v3lab.panel(args.title, args.about, 'hardware');
    p.root.insertBefore(h('p', { class: 'hardware-model', text: 'Model. ' + model }), p.controls);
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
    const name = 'hardware-q' + (++asked), said = h('p', { class: 'hardware-said', role: 'status' });
    const set = h('fieldset', { class: 'hardware-ask' }, [h('legend', { text })]);
    const inputs = options.map(([label], i) => {
      const input = h('input', { type: 'radio', name, value: String(i) });
      input.addEventListener('change', () => { said.textContent = ''; said.className = 'hardware-said'; });
      set.append(h('label', {}, [input, h('span', { text: label })]));
      return input;
    });
    V.button(set, 'Check', () => {
      const i = inputs.findIndex(input => input.checked), reply = i < 0 ? 'Choose an answer first.' : options[i][1];
      said.textContent = reply;
      said.className = 'hardware-said ' + (reply.startsWith('Right.') ? 'ok' : 'no');
    });
    set.append(said);
    p.root.append(set);
  }

  const NS = 'http://www.w3.org/2000/svg';
  /** A picture with a text equivalent. paint(kit) draws in CSS pixels; describe() gives the words for a screen reader. */
  function picture(p, tall, paint, describe) {
    const svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('class', 'hardware-picture');
    svg.setAttribute('role', 'img');
    svg.setAttribute('height', tall);
    p.root.insertBefore(svg, p.output);
    function add(tag, attrs, text) {
      const e = document.createElementNS(NS, tag);
      for (const k in attrs) if (attrs[k] !== undefined) e.setAttribute(k, attrs[k]);
      if (text !== undefined) e.textContent = text;
      svg.append(e);
      return e;
    }
    /** `ink` is the name of a colour; extra may hold n, v (for the test), alpha, dash, weight, edge. */
    const style = x => ({ 'data-n': x.n, 'data-v': x.v, opacity: x.alpha, 'stroke-dasharray': x.dash, 'stroke-width': x.weight });
    function redraw() {
      svg.setAttribute('aria-label', describe());
      const width = svg.clientWidth;
      if (!width) return;
      svg.replaceChildren();
      paint({
        width, tall, phone: width < 480,
        box(x, y, w, t, ink, more) { const m = more || {}; add('rect', Object.assign(style(m), { x, y, width: Math.max(0, w), height: t, rx: m.round === undefined ? 3 : m.round, style: 'fill:' + (ink ? 'var(' + ink + ')' : 'none') + (m.edge ? ';stroke:var(' + m.edge + ')' : '') })); },
        line(points, ink, more) { add('polyline', Object.assign(style(Object.assign({ weight: 2 }, more)), { points: points.map(q => q.join(',')).join(' '), style: 'fill:none;stroke:var(' + ink + ')' })); },
        ring(x, y, r, ink, more) { add('circle', Object.assign(style(Object.assign({ weight: 1 }, more)), { cx: x, cy: y, r, style: 'fill:none;stroke:var(' + ink + ')' })); },
        dot(x, y, r, ink, more) { add('circle', Object.assign(style(more || {}), { cx: x, cy: y, r, style: 'fill:var(' + ink + ')' })); },
        text(x, y, words, ink, align, more) { add('text', Object.assign(style(more || {}), { x, y, 'text-anchor': align || 'start', style: 'fill:var(' + (ink || '--mute') + ')' }), words); },
        cross(x, y, r, ink, more) { add('path', Object.assign(style(Object.assign({ weight: 3 }, more)), { d: 'M' + (x - r) + ' ' + (y - r) + 'l' + 2 * r + ' ' + 2 * r + 'm0 ' + -2 * r + 'l' + -2 * r + ' ' + 2 * r, style: 'fill:none;stroke:var(' + ink + ')' })); },
      });
    }
    const resize = new ResizeObserver(redraw);
    resize.observe(svg);
    window.__onLeave(() => resize.disconnect());
    return redraw;
  }

  function key(p, rows) { p.root.insertBefore(V.legend(p.controls, rows), p.output); }

  /** Bars under one another. rows: [name, value, text, ink]; every bar starts at the same place and `most` fills the width. */
  function bars(k, top, rows, most, gap) {
    rows.forEach(([name, value, words, ink, n], i) => {
      const y = top + i * (gap || 44);
      k.text(12, y + 9, name, '--fg');
      k.text(k.width - 12, y + 9, words, '--mute', 'end');
      k.box(12, y + 17, k.width - 24, 12, '--line', { alpha: 0.6 });
      k.box(12, y + 17, (k.width - 24) * value / most, 12, ink, { n, v: value });
    });
  }

  /* ---------- lab-hw-channels ---------- */
  W.hwchannels = function (args) {
    const L = window.__v3lab, SIZE = 16, WIDE = 8;
    const p = start(args, 'An invented board with four slots, made for the memory you choose. It leaves out the pauses between transfers, so real programs reach less than the peak. 1 GB is a billion bytes here.');
    const type = choose(p, 'Memory', [['3200', 'DDR4-3200'], ['4800', 'DDR5-4800'], ['6400', 'DDR5-6400']], '4800', draw);
    const count = choose(p, '16 GB modules', [['1', 'one'], ['2', 'two']], '2', draw);
    const place = choose(p, 'The two sit', [['same', 'on the same channel'], ['each', 'on one channel each']], 'same', draw);
    function look() {
      const two = count.value === '2', full = !two ? ['A1'] : place.value === 'each' ? ['A1', 'B1'] : ['A1', 'A2'];
      const used = new Set(full.map(s => s[0])), peak = type.value * WIDE * used.size / 1000;
      return { two, full, used, peak, capacity: SIZE * full.length };
    }
    const redraw = picture(p, 190, k => {
      const s = look(), chip = k.phone ? 74 : 150, slot = k.phone ? 60 : 120, right = k.width - 12, first = right - 2 * slot - 8;
      k.box(12, 30, chip, 130, '--v3-accent', { alpha: 0.22, edge: '--v3-accent', weight: 1.5 });
      k.text(12 + chip / 2, 99, 'processor', '--fg', 'middle');
      ['A', 'B'].forEach((c, i) => {
        const y = 60 + i * 70, on = s.used.has(c);
        k.line([[12 + chip, y], [first, y]], on ? '--v3-alt' : '--dim', { n: 'channel-' + c, v: on ? 1 : 0, weight: on ? 8 : 2, dash: on ? undefined : '4 5' });
        k.text((12 + chip + first) / 2, y - 14, k.phone ? c : 'channel ' + c, on ? '--fg' : '--mute', 'middle');
        [1, 2].forEach(j => {
          const name = c + j, x = first + (j - 1) * (slot + 8), here = s.full.includes(name);
          if (j === 2) k.line([[x - 8, y], [x, y]], on ? '--v3-alt' : '--dim', { weight: 2 });
          k.box(x, y - 24, slot, 48, here ? '--v3-accent' : '--code-bg', { n: 'slot-' + name, v: here ? 1 : 0, alpha: here ? 0.35 : 1, edge: here ? '--v3-accent' : '--dim', weight: 1.5, dash: here ? undefined : '4 4' });
          k.text(x + slot / 2, y - 4, 'slot ' + name, '--fg', 'middle');
          k.text(x + slot / 2, y + 14, here ? SIZE + ' GB' : 'empty', here ? '--fg' : '--mute', 'middle');
        });
      });
    }, () => {
      const s = look();
      return 'A board with two memory channels, A and B, and two slots on each. ' + (s.two ? 'Modules sit in ' : 'One module sits in ') + s.full.join(' and ') + '. ' + (s.used.size === 2 ? 'Both channels are' : 'Only channel A is') + ' in use.';
    });
    key(p, [['var(--v3-accent)', 'a slot with a module'], ['var(--v3-alt)', 'a channel that carries data', 1]]);
    function draw() {
      const s = look();
      place.disabled = !s.two;
      p.show(L.table(['What', 'Here'], [['Capacity', s.capacity + ' GB'], ['Channels in use', s.used.size + ' of 2'], ['Peak', num(s.peak, 1) + ' GB/s'], ['Time to read 16 GB at the peak', num(SIZE / s.peak * 1000, 1) + ' ms']]),
        !s.two ? 'One module can use only one channel. The other channel has nothing to talk to.'
          : s.used.size === 2 ? 'Both channels work at the same time, so the peak doubles.'
            : 'Twice the room, but both modules share channel A and take turns. The peak is that of one module.');
      redraw();
    }
    question(p, 'A server board has eight channels of DDR5-4800, with one module on each. What is its peak?', [
      ['38.4 GB/s', 'That is one channel of eight.'],
      ['153.6 GB/s', '4,800 already counts both transfers of a clock tick.'],
      ['307.2 GB/s', 'Right. 4,800 million transfers × 8 bytes is 38.4 GB/s for each channel, and there are eight.'],
      ['2,457.6 GB/s', 'That is gigabits. A channel moves 8 bytes a transfer.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-hw-ecc ---------- */
  W.hwecc = function (args) {
    const L = window.__v3lab, WORD = [1, 0, 1, 1, 0, 0, 1, 0], HIT = [2, 5];
    const p = start(args, 'Eight of the 64 bits are drawn, and the faults are chosen by you. Real on-die ECC works on larger groups of bits. In this lab the chip tells nobody about its repair.');
    const kind = choose(p, 'Memory', [['none', 'no ECC at all'], ['die', 'on-die ECC only'], ['module', 'ECC module only']], 'none', draw);
    const place = choose(p, 'The fault is', [['chip', 'inside a memory chip'], ['wires', 'on the wires to the processor']], 'chip', draw);
    const count = choose(p, 'Bits that flip', [['1', 'one'], ['2', 'two']], '1', draw);
    function look() {
      const n = +count.value, inside = place.value === 'chip', flip = bits => bits.map((b, i) => HIT.slice(0, n).includes(i) ? 1 - b : b);
      const held = inside ? flip(WORD) : WORD, own = kind.value === 'die' && inside && n === 1, sent = own ? WORD : held;
      const arriving = inside ? sent : flip(sent), wrong = arriving.filter((b, i) => b !== WORD[i]).length, checked = kind.value === 'module';
      return {
        held, sent, arriving,
        repaired: own ? '1 bit, inside the chip' : checked && wrong === 1 ? '1 bit, from the check bits' : 'nothing',
        log: checked && wrong === 1 ? '1 corrected error' : checked && wrong === 2 ? '1 error that could not be corrected' : 'nothing',
        gets: !wrong || (checked && wrong === 1) ? 'the right bits' : checked ? 'no data: the word is known to be bad' : 'wrong bits, and nobody notices',
      };
    }
    const show = bits => bits.slice(0, 4).join('') + ' ' + bits.slice(4).join('');
    const ROWS = s => [['written', WORD], ['in the chip', s.held], ['sent', s.sent], ['arriving', s.arriving]];
    const redraw = picture(p, 170, k => {
      const s = look(), left = 88, extra = kind.value === 'module' ? 1 : 0, cell = Math.min(62, (k.width - left - 12 - 62) / 8);
      ROWS(s).forEach(([name, bits], r) => {
        const y = 14 + r * 38;
        k.text(12, y + 17, name, '--fg');
        bits.forEach((b, i) => {
          const bad = b !== WORD[i], x = left + i * cell;
          k.box(x, y, cell - 3, 26, bad ? '--bad' : '--v3-accent', { n: 'bit-' + r + '-' + i, v: b, alpha: bad ? 0.35 : 0.18, edge: bad ? '--bad' : undefined, weight: 1.5 });
          k.text(x + (cell - 3) / 2, y + 17, b, '--fg', 'middle');
        });
        if (extra) { k.box(left + 8 * cell + 4, y, 54, 26, '--v3-alt', { n: 'check-' + r, alpha: 0.3 }); k.text(left + 8 * cell + 31, y + 17, '+ check', '--fg', 'middle'); }
      });
    }, () => {
      const s = look();
      return 'Eight bits on their way from the memory to the processor. ' + ROWS(s).map(([name, bits]) => name + ': ' + show(bits)).join('. ') + '. The program gets ' + s.gets + '.';
    });
    key(p, [['var(--v3-accent)', 'a bit as it was written'], ['var(--bad)', 'a flipped bit'], ['var(--v3-alt)', 'the check bits of an ECC module']]);
    function draw() {
      const s = look();
      p.show(L.table(['What', 'Here'], [
        ['Who checks', { none: 'nobody', die: 'each memory chip, for itself', module: 'the processor, with the check bits' }[kind.value]],
        ['Written', show(WORD)], ['Held in the chip', show(s.held)], ['Arriving at the processor', show(s.arriving)],
        ['Repaired', s.repaired], ['In the system’s error log', s.log], ['The program gets', s.gets]]));
      redraw();
    }
    question(p, 'The log of a server’s ECC memory shows 40 corrected errors this week, all from one module. The programs ran correctly. What now?', [
      ['Nothing, every error was repaired', 'A part that keeps failing may next fail by two bits.'],
      ['Plan to replace the module', 'Right. The repairs give you time, and the count tells you which part is failing.'],
      ['Turn ECC off', 'The errors stay and you stop seeing them.'],
      ['Reinstall the system', 'The log points at a part, not software.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-hw-disk ---------- */
  W.hwdisk = function (args) {
    const L = window.__v3lab, PIECE = 4096;
    const p = start(args, 'The disk passes 125 MB a second under its head at 7,200 turns a minute, and proportionally less when it turns more slowly. It leaves out the disk’s own cache and its trick of sorting waiting requests.');
    const turns = choose(p, 'Turns a minute', [['5400', '5,400'], ['7200', '7,200']], '7200', draw);
    const seek = choose(p, 'Average seek', [['4', '4 ms'], ['6', '6 ms'], ['8.5', '8.5 ms'], ['10', '10 ms'], ['12', '12 ms']], '8.5', draw);
    const order = choose(p, 'Read', [['random', 'random 4 KiB pieces'], ['row', 'in order']], 'random', draw);
    const size = choose(p, 'Amount', [['1', '1 MB'], ['10', '10 MB'], ['100', '100 MB'], ['1000', '1,000 MB']], '100', draw);
    function look() {
      const arm = +seek.value, wait = 60000 / turns.value / 2, rate = 125 * turns.value / 7200, bytes = size.value * 1e6, random = order.value === 'random';
      const pieces = Math.ceil(bytes / PIECE), trips = random ? pieces : 1, move = (random ? PIECE : bytes) / (rate * 1e6) * 1000;   // milliseconds
      const one = arm + wait + move, total = trips * one;
      return { arm, wait, rate, random, pieces, trips, move, one, total, each: pieces / total * 1000 };
    }
    const short = ms => ms < 1000 ? num(ms, 2) + ' ms' : num(ms / 1000, 2) + ' s';
    const redraw = picture(p, 214, k => {
      const s = look(), x = k.phone ? 92 : k.width / 2 - 70, y = 84, R = 72, turn = (deg, r) => [x + r * Math.cos(deg * Math.PI / 180), y + r * Math.sin(deg * Math.PI / 180)];
      const track = R - 6 - (s.arm - 4) / 8 * 40, pivot = [x + 122, y + 62], from = Math.atan2(pivot[1] - y, pivot[0] - x) * 180 / Math.PI - 22;
      k.dot(x, y, R, '--line');
      for (let r = 26; r < R; r += 10) k.ring(x, y, r, '--dim', { alpha: 0.7 });
      k.ring(x, y, track, '--v3-accent', { n: 'track', v: s.arm, weight: 2.5 });
      const arc = (a, b, n) => k.line(Array.from({ length: 13 }, (_, i) => turn(a + (b - a) * i / 12, track)), '--v3-third', { n, weight: 7 });
      if (s.random) arc(from + 170, from + 184, 'sector'); else arc(from - 175, from - 20, 'sector');
      k.dot(x, y, 5, '--fg');
      const head = turn(from, track);
      k.line([pivot, head], '--fg', { n: 'arm', weight: 4 });
      k.dot(head[0], head[1], 5, '--v3-accent', { n: 'head' });
      k.dot(pivot[0], pivot[1], 8, '--fg');
      k.text((head[0] + pivot[0]) / 2 + 10, (head[1] + pivot[1]) / 2 - 6, 'arm', '--mute');
      // where the time of one trip goes
      const wide = k.width - 24;
      let at = 12;
      k.text(12, 182, s.random ? 'one of ' + num(s.trips) + ' trips' : 'the only trip', '--fg');
      k.text(k.width - 12, 182, short(s.one), '--fg', 'end');
      [['seek', s.arm, '--v3-accent'], ['wait', s.wait, '--v3-alt'], ['transfer', s.move, '--v3-third']].forEach(([n, ms, ink]) => { k.box(at, 190, wide * ms / s.one, 14, ink, { n, v: ms, round: 0 }); at += wide * ms / s.one; });
    }, () => {
      const s = look();
      return 'A disk seen from above, with the arm over a track ' + (s.arm < 7 ? 'near the edge' : 'further in') + (s.random ? ' and one small sector to read' : ' and a long run of sectors to read') + '. Of the ' + short(s.one) + ' for one trip, moving the arm takes ' + short(s.arm) + ', waiting ' + short(s.wait) + ' and the transfer ' + short(s.move) + '.';
    });
    key(p, [['var(--v3-accent)', 'seek: the arm moves'], ['var(--v3-alt)', 'wait: half a turn'], ['var(--v3-third)', 'transfer: the sectors pass']]);
    function draw() {
      const s = look();
      p.show(L.table(['What', 'Here'], [['Seek', short(s.arm)], ['Average wait, half a turn', short(s.wait)], ['Transfer at ' + num(s.rate, s.rate % 1 ? 2 : 0) + ' MB/s', short(s.move)], ['Trips of the arm', num(s.trips)], ['Whole job', time(s.total / 1000)], ['4 KiB pieces a second', num(s.each)]]),
        s.random ? 'Every piece pays for a seek and a wait. The transfer itself hardly counts.' : 'The seek and the wait are paid once. After that the sectors pass under the head one after another.');
      redraw();
    }
    question(p, 'A disk turns 10,000 times a minute and has an average seek of 8.5 ms. How long does one small random read take, if you ignore the transfer?', [
      ['8.5 ms', 'The sector still has to come round.'],
      ['9.1 ms', 'Spinning faster does not move the arm faster.'],
      ['14.5 ms', 'You waited a whole turn; the average is half.'],
      ['11.5 ms', 'Right. One turn takes 6 ms, half of it 3 ms, and 8.5 + 3 is 11.5.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-hw-link ---------- */
  W.hwlink = function (args) {
    const L = window.__v3lab, SATA = 600, MOST = LANE[5] * 4;
    const DRIVES = { box: ['a 2.5-inch SATA drive', 560], stick: ['an M.2 SATA stick', 560], nvme: ['an M.2 NVMe stick', 7450] };
    const p = start(args, 'Every M.2 stick fits every M.2 slot here, and each slot is wired for one link only. Ceilings count only the bits that are data. Commands and files take some of them, so real copies are slower.');
    const drive = choose(p, 'Drive', [['box', '2.5-inch SATA, 560 MB/s'], ['stick', 'M.2 SATA, 560 MB/s'], ['nvme', 'M.2 NVMe, 7,450 MB/s']], 'nvme', draw);
    const socket = choose(p, 'Goes into', [['port', 'a SATA port, by cable'], ['m2sata', 'an M.2 slot wired for SATA'], ['m2pcie', 'an M.2 slot wired for PCIe']], 'm2pcie', draw);
    const gen = choose(p, 'PCIe generation', [['3', '3'], ['4', '4'], ['5', '5']], '3', draw);
    const lanes = choose(p, 'Lanes', [['1', '1'], ['2', '2'], ['4', '4']], '4', draw);
    function look() {
      const pcie = socket.value === 'm2pcie', own = DRIVES[drive.value][1], link = pcie ? LANE[gen.value] * lanes.value : SATA;
      const fits = (drive.value === 'box') === (socket.value === 'port'), found = fits && (drive.value === 'nvme') === pcie;
      return { pcie, own, link, fits, found, most: found ? Math.min(own, link) : 0 };
    }
    const mb = v => num(v) + ' MB/s';
    const redraw = picture(p, 210, k => {
      const s = look(), box = drive.value === 'box', left = k.phone ? 12 : k.width / 2 - 190, a = k.phone ? 100 : 130, right = k.phone ? k.width - 112 : k.width / 2 + 60, y = 34;
      k.box(left, y - (box ? 22 : 11), a, box ? 44 : 22, '--v3-accent', { alpha: 0.3, edge: '--v3-accent', weight: 1.5 });
      k.text(left + a / 2, y + 4, box ? '2.5-inch' : 'M.2 stick', '--fg', 'middle');
      k.box(right, y - (s.pcie || socket.value === 'm2sata' ? 11 : 22), k.phone ? 100 : 130, s.pcie || socket.value === 'm2sata' ? 22 : 44, '--v3-alt', { alpha: 0.3, edge: '--v3-alt', weight: 1.5 });
      k.text(right + (k.phone ? 50 : 65), y + 4, s.pcie ? 'slot: PCIe' : socket.value === 'm2sata' ? 'slot: SATA' : 'SATA port', '--fg', 'middle');
      k.line([[left + a + 6, y], [right - 6, y]], s.found ? '--ok' : s.fits ? '--warn' : '--bad', { n: 'joint', v: s.found ? 'found' : s.fits ? 'fits' : 'no', weight: s.found ? 4 : 2, dash: s.found ? undefined : '5 5' });
      if (!s.found) k.cross((left + a + right) / 2, y, 7, s.fits ? '--warn' : '--bad', { n: 'cross' });
      bars(k, 74, [['the drive alone', s.own, mb(s.own), '--v3-accent', 'own'], ['the slot or port', s.link, mb(s.link), '--v3-alt', 'link'], ['together', s.most, s.found ? mb(s.most) : 'nothing', '--v3-third', 'most']], MOST);
    }, () => {
      const s = look();
      return 'The drive can reach ' + mb(s.own) + ' and the slot or port ' + mb(s.link) + '. ' + (s.found ? 'Together they reach ' + mb(s.most) + ', which is the shorter of the two bars.' : s.fits ? 'The stick fits, but the two speak different links, so nothing works.' : 'The drive does not fit, so nothing works.');
    });
    function draw() {
      const s = look();
      gen.disabled = lanes.disabled = !s.pcie;
      const why = !s.fits ? 'The shapes do not match.' : !s.found ? 'It fits, and it does not work: the stick speaks ' + (s.pcie ? 'SATA' : 'NVMe over PCIe') + ' and the slot is wired for ' + (s.pcie ? 'PCIe' : 'SATA') + '.'
        : s.own <= s.link ? 'The drive itself is the limit. A faster slot changes nothing.' : 'The slot is the limit. The drive could do more.';
      p.show(L.table(['What', 'Here'], [['Does it fit?', s.fits ? 'yes' : 'no'], ['Does the computer find it?', s.found ? 'yes' : 'no'], ['Ceiling of the drive', mb(s.own)], ['Ceiling of the slot or port', mb(s.link)], ['Together at most', s.found ? mb(s.most) : 'nothing'], ['100 GB take at least', s.found ? time(1e5 / s.most) : 'not possible']]), why);
      redraw();
    }
    question(p, 'The NVMe stick goes into an outside case with a USB 10Gbps plug. How much can it reach at most, before overhead?', [
      ['7,450 MB/s', 'That is the drive; USB is slower.'],
      ['1,250 MB/s', 'Right. 10 Gb/s divided by 8 bits in a byte. USB is now the slowest part of the path.'],
      ['10,000 MB/s', 'Bits, not bytes.'],
      ['600 MB/s', 'That is SATA’s ceiling.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-hw-graphics ---------- */
  W.hwgraphics = function (args) {
    const L = window.__v3lab, SLOT = LANE[4] * 16 * 1e6, SPEED = { inside: 1e12, card: 1e13 }, NAME = { inside: 'integrated graphics', card: 'graphics card' };
    const p = start(args, 'Both processors are invented: 1,000 billion operations a second for the integrated one, 10,000 billion for the card. Data crosses a PCIe 4.0 slot of 16 lanes once, at 31.5 GB/s. The way back and the speed of the memory are left out.');
    const which = choose(p, 'Processor', [['inside', 'integrated'], ['card', 'discrete card']], 'card', draw);
    const size = choose(p, 'Data', [['1', '1 GB'], ['2', '2 GB'], ['4', '4 GB'], ['8', '8 GB']], '4', draw);
    const work = choose(p, 'Operations on each byte', [['1', '1'], ['10', '10'], ['100', '100'], ['1000', '1,000']], '10', draw);
    const passes = choose(p, 'Passes over the data', [['1', '1'], ['10', '10']], '1', draw);
    function look(name) {
      const bytes = size.value * 1e9, copy = name === 'card' ? bytes / SLOT : 0, sums = bytes * work.value * passes.value / SPEED[name];
      return { copy, sums, total: copy + sums };
    }
    const redraw = picture(p, 124, k => {
      const most = Math.max(look('inside').total, look('card').total), wide = k.width - 24;
      ['inside', 'card'].forEach((name, i) => {
        const s = look(name), y = 10 + i * 56, mine = which.value === name;
        k.text(12, y + 12, NAME[name] + (mine ? ', chosen' : ''), mine ? '--fg' : '--mute', 'start', { n: 'name-' + name, v: mine ? 1 : 0 });
        k.text(k.width - 12, y + 12, time(s.total), mine ? '--fg' : '--mute', 'end');
        k.box(12, y + 20, wide, 18, '--line', { alpha: 0.6, round: 0 });
        k.box(12, y + 20, wide * s.copy / most, 18, '--v3-alt', { n: 'copy-' + name, v: s.copy, round: 0 });
        k.box(12 + wide * s.copy / most, y + 20, wide * s.sums / most, 18, '--v3-accent', { n: 'sums-' + name, v: s.sums, round: 0 });
      });
    }, () => 'Two bars for the same job. Integrated graphics need ' + time(look('inside').total) + ', all of it arithmetic. The card needs ' + time(look('card').total) + ', of which ' + time(look('card').copy) + ' is copying.');
    key(p, [['var(--v3-alt)', 'copying over the slot'], ['var(--v3-accent)', 'arithmetic']]);
    function draw() {
      const s = look(which.value), other = which.value === 'card' ? 'inside' : 'card', o = look(other), card = look('card');
      p.show(L.table(['Step', 'On the ' + NAME[which.value]], [['Copy', which.value === 'card' ? time(s.copy) : 'none: same memory'], ['Arithmetic', time(s.sums)], ['Total', time(s.total)]]),
        'The ' + NAME[other] + (other === 'inside' ? ' need ' : ' needs ') + time(o.total) + '. ' + (card.total < look('inside').total ? 'The card wins: there is enough work on each byte to repay the trip.' : 'The card loses: the trip over the slot costs more than its faster arithmetic saves.'));
      redraw();
    }
    question(p, 'With one pass, the card starts to win at about 35 operations on each byte. Now put it into a slot half as fast. Where does it start to win?', [
      ['At about 18', 'Slower copying needs more work per byte to repay it.'],
      ['Still at about 35', 'The copy now takes twice as long.'],
      ['Never', 'With enough work per byte the copy is repaid.'],
      ['At about 70', 'Right. The copy takes twice as long, so each byte must save twice as much arithmetic.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-hw-nic ---------- */
  W.hwnic = function (args) {
    const L = window.__v3lab, PART = 1460, ROUND = 78;      // bytes round the data: 40 of IP and TCP, 18 of Ethernet, 20 of preamble and gap
    const p = start(args, 'One send, frames with up to 1,460 bytes of data, and a link with nothing else on it. It leaves out the answers of the other side.');
    const size = choose(p, 'The program sends', [['1460', '1,460 bytes'], ['64240', '64,240 bytes']], '64240', draw);
    const sum = choose(p, 'Checksum offload', [['on', 'on'], ['off', 'off']], 'on', draw);
    const cut = choose(p, 'TCP segmentation offload', [['on', 'on'], ['off', 'off']], 'on', draw);
    const where = choose(p, 'The capture runs', [['here', 'on this computer'], ['cable', 'elsewhere, on the cable']], 'here', draw);
    const speed = choose(p, 'Link', [['0.1', '100 Mb/s'], ['1', '1 Gb/s'], ['10', '10 Gb/s']], '1', draw);
    function look() {
      const frames = Math.ceil(size.value / PART), helps = sum.value === 'on', cuts = helps && cut.value === 'on', packets = cuts ? 1 : frames, here = where.value === 'here';
      const seen = here ? packets : frames, unfinished = here && helps;
      return { frames, helps, cuts, packets, here, seen, unfinished, each: size.value / seen, wire: (+size.value + frames * ROUND) * 8 / (speed.value * 1e9) };
    }
    const redraw = picture(p, 196, k => {
      const s = look(), wide = k.width - 24;
      const row = (y, n, unfinished, name) => {
        const step = wide / Math.max(s.frames, 8), gap = step > 12 ? 4 : 1.5, w = n === 1 ? step * s.frames : step;
        for (let i = 0; i < n; i++) k.box(12 + i * w, y, w - gap, 20, unfinished ? '--v3-third' : '--v3-accent', { n: name, v: unfinished ? 'unfinished' : 'finished', round: 2 });
      };
      const at = s.here ? 0 : 118;
      k.box(4, 4 + at, k.width - 8, 58, '--v3-alt', { n: 'capture', v: s.here ? 'here' : 'cable', alpha: 0.2, edge: '--v3-alt', weight: 1.5 });
      k.text(12, 22, 'the system hands over: ' + plural(s.packets, 'packet'), '--fg');
      row(32, s.packets, s.helps, 'packet');
      k.box(12, 76, wide, 30, '--code-bg', { edge: '--dim', weight: 1.5 });
      k.text(k.width / 2, 96, k.phone ? 'card: ' + (s.cuts && s.frames > 1 ? 'cuts, fills in checksums' : s.helps ? 'fills in checksums' : 'passes them on') : 'the network card ' + (s.cuts && s.frames > 1 ? 'cuts, numbers and fills in the checksums' : s.helps ? 'fills in the checksums' : 'passes them on'), '--fg', 'middle', { n: 'card' });
      k.text(12, 140, 'on the cable: ' + plural(s.frames, 'frame'), '--fg');
      row(150, s.frames, false, 'frame');
    }, () => {
      const s = look();
      return 'The system hands ' + plural(s.packets, 'packet') + ' to the network card, ' + (s.helps ? 'with checksums not finished yet' : 'with finished checksums') + ', and ' + plural(s.frames, 'frame') + (s.frames === 1 ? ' crosses' : ' cross') + ' the cable. The capture looks ' + (s.here ? 'before the card' : 'at the cable') + '.';
    });
    key(p, [['var(--v3-accent)', 'checksum finished'], ['var(--v3-third)', 'checksum not finished yet'], ['var(--v3-alt)', 'the capture looks here']]);
    function draw() {
      const s = look();
      cut.disabled = !s.helps;
      p.show(L.table(['What', 'Here'], [
        ['The system builds', plural(s.packets, 'packet')],
        ['Cutting is done by', !s.cuts ? 'the system' + (s.frames === 1 ? ', nothing to cut' : '') : 'the card' + (s.frames === 1 ? ', nothing to cut' : '')],
        ['Checksums are filled in by', s.helps ? 'the card' : 'the system'],
        ['On the cable', plural(s.frames, 'frame') + ' of 1,460 bytes of data'],
        ['Time on the cable', time(s.wire)],
        ['The capture shows', plural(s.seen, 'packet') + ' of ' + num(s.each) + ' bytes of data, checksum ' + (s.unfinished ? 'not finished' : 'finished')]]),
        (!s.helps ? 'Segmentation offload needs checksum offload, so it is off as well. ' : '') + (s.here ? (s.unfinished || s.seen !== s.frames ? 'The capture is taken before the card acts, so it does not show what crosses the cable.' : 'The system did all the work itself, so this capture agrees with the cable.') : 'This capture sees what really crossed the cable.'));
      redraw();
    }
    question(p, 'Your own capture shows a TCP packet of 32,000 bytes that your computer sent. The interface allows packets of at most 1,500 bytes. Why?', [
      ['The network allows huge frames', 'The interface says 1,500.'],
      ['The capture program is broken', 'It recorded what the kernel, the core of the system, handed over.'],
      ['The card cuts it up after the capture point', 'Right. The capture saw one large block before the card made ordinary frames of it.'],
      ['The server ignores the limit', 'Your computer sent this one.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-hw-usb ---------- */
  W.hwusb = function (args) {
    const L = window.__v3lab, p = start(args, 'It compares signalling rates only. Real connections also need a matching standard at both ends, and real copies are slower. 1 GB is a billion bytes.');
    const RATES = { 0.48: '480 Mb/s', 5: '5 Gb/s', 10: '10 Gb/s', 40: '40 Gb/s' }, some = list => list.map(v => [String(v), RATES[v]]);
    const port = choose(p, 'Port', some([0.48, 5, 10, 40]), '10', draw);
    const cable = choose(p, 'Cable', some([0.48, 10, 40]), '0.48', draw);
    const device = choose(p, 'Device', some([0.48, 5, 10]), '10', draw);
    function look() {
      const parts = [['port', +port.value], ['cable', +cable.value], ['device', +device.value]], least = Math.min(...parts.map(q => q[1]));
      return { parts, least, weak: parts.filter(q => q[1] === least).map(q => q[0]), seconds: 10 * 8 / least };
    }
    const redraw = picture(p, 140, k => {
      const s = look();
      bars(k, 8, s.parts.map(([name, v]) => ['the ' + name + (s.weak.includes(name) ? ': slowest' : ''), v, RATES[v], s.weak.includes(name) ? '--warn' : '--v3-accent', name]), 40);
    }, () => { const s = look(); return 'Three bars. ' + s.parts.map(([name, v]) => 'The ' + name + ' manages ' + RATES[v]).join('. ') + '. Slowest: ' + s.weak.join(' and ') + '.'; });
    key(p, [['var(--warn)', 'the slowest part, which sets the speed'], ['var(--v3-accent)', 'a part that could do as much or more']]);
    function draw() {
      const s = look();
      p.show(L.table(['What', 'Here'], [['The connection runs at', RATES[s.least]], ['The limit is', s.weak.length === 3 ? 'all three alike' : 'the ' + s.weak.join(' and the ')], ['10 GB take at least', num(s.seconds, 1) + ' s']]),
        s.weak.length === 1 ? 'Only a better ' + s.weak[0] + ' would help. The other two could do more.' : s.weak.length === 3 ? 'The three match. Only replacing all of them would help.' : 'Two parts are equally slow, so replacing one of them changes nothing.');
      redraw();
    }
    question(p, 'Port and cable manage 40 Gb/s. The drive is sold as USB 20Gbps. What is the least time for 25 GB?', [
      ['5 seconds', 'The drive is slower than port and cable.'],
      ['10 seconds', 'Right. 25 GB is 200 gigabits, and 200 / 20 is 10. It may take longer: a port with a larger number need not support the drive’s own way of reaching 20 Gb/s.'],
      ['1.25 seconds', '25 GB is 200 gigabits.'],
      ['40 seconds', 'That is 5 Gb/s.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-hw-power ---------- */
  W.hwpower = function (args) {
    const L = window.__v3lab, CABLE = { 3: [3, 20, 'ordinary, 3 A'], 5: [5, 20, 'marked for 5 A'], 240: [5, 48, 'made for 240 W'] };
    const OFFERS = { 15: [[5, 3]] };
    OFFERS[65] = [...OFFERS[15], [9, 3], [15, 3], [20, 3.25]];
    OFFERS[140] = [[5, 3], [9, 3], [15, 3], [20, 5], [28, 5]];
    OFFERS[240] = [...OFFERS[140], [36, 5], [48, 5]];
    const p = start(args, 'Fixed voltage steps only, and a device that takes the lowest step that gives it enough. It leaves out losses in the cable. Real chargers may offer other steps.');
    const charger = choose(p, 'Charger', [['15', '15 W'], ['65', '65 W'], ['140', '140 W'], ['240', '240 W']], '140', draw);
    const cable = choose(p, 'Cable', [['3', CABLE[3][2]], ['5', CABLE[5][2]], ['240', CABLE[240][2]]], '3', draw);
    const device = choose(p, 'The device wants', [['5', '5 W'], ['30', '30 W'], ['96', '96 W'], ['180', '180 W']], '96', draw);
    const speaks = choose(p, 'Power Delivery', [['yes', 'both ends use it'], ['no', 'not used']], 'yes', draw);
    /** The best contract: [volts, amps, watts]. Of several that give the same power the lowest voltage is taken. */
    function agree(offers, limit, wants, delivery) {
      let best = [0, 0, 0];
      for (const [volts, amps] of offers) {
        if (volts > limit[1] || (!delivery && volts > 5)) continue;
        const watts = Math.min(volts * Math.min(amps, limit[0]), wants);
        if (watts > best[2] + 1e-9) best = [volts, watts / volts, watts];
      }
      return best;
    }
    function look() {
      const offers = OFFERS[charger.value], limit = CABLE[cable.value], wants = +device.value, delivery = speaks.value === 'yes';
      const [volts, amps, watts] = agree(offers, limit, wants, delivery);
      const why = watts >= wants ? 'nothing: the device gets all it wants'
        : !delivery && agree(offers, limit, wants, true)[2] > watts ? 'no Power Delivery, so it stays at 5 V'
          : agree(offers, CABLE[240], wants, delivery)[2] > watts ? 'the cable' : 'the charger';
      return { offers, limit, wants, delivery, volts, amps, watts, why };
    }
    const neat = v => num(v, Math.abs(v * 10 % 1) > 0.001 ? 2 : v % 1 ? 1 : 0);
    const redraw = picture(p, 220, k => {
      const s = look(), left = 44, right = k.width - 16, top = 18, bottom = 178, X = v => left + (right - left) * v / 50, Y = a => bottom - (bottom - top) * a / 5.5;
      for (let a = 0; a <= 5; a++) { k.line([[left, Y(a)], [right, Y(a)]], '--line', { weight: 1 }); k.text(left - 6, Y(a) + 4, a + ' A', '--mute', 'end'); }
      // where the cable allows nothing
      k.box(X(s.limit[1]) + 3, top - 8, right - X(s.limit[1]) - 3, bottom - top + 8, '--dim', { n: 'beyond', v: s.limit[1], alpha: 0.28, round: 0 });
      if (s.limit[0] < 5) k.box(left, top - 8, X(s.limit[1]) + 3 - left, Y(s.limit[0]) - 3 - top + 8, '--dim', { n: 'above', v: s.limit[0], alpha: 0.28, round: 0 });
      k.box(left, Y(s.amps), X(s.volts) - left, bottom - Y(s.amps), '--v3-accent', { n: 'contract', v: s.watts, alpha: 0.45, round: 0 });
      s.offers.forEach(([v, a]) => { const on = s.delivery || v === 5; k.line([[X(v), bottom], [X(v), Y(a)]], on ? '--v3-alt' : '--dim', { weight: 2, dash: on ? undefined : '3 4' }); k.dot(X(v), Y(a), 5, on ? '--v3-alt' : '--dim', { n: 'offer', v: v + '×' + a }); });
      s.offers.forEach(([v]) => k.text(X(v), bottom + 16, v + (k.phone ? '' : ' V'), '--fg', 'middle'));
      k.text(right, bottom + 34, 'volts', '--mute', 'end');
    }, () => { const s = look(); return 'Offers of the charger, drawn as volts across and amps upwards: ' + s.offers.map(([v, a]) => v + ' volts at ' + a + ' amps').join(', ') + '. The cable allows ' + s.limit[0] + ' amps, up to ' + s.limit[1] + ' volts. The filled area is the contract, ' + neat(s.volts) + ' volts times ' + neat(s.amps) + ' amps.'; });
    key(p, [['var(--v3-alt)', 'an offer of the charger'], ['var(--dim)', 'more than the cable is rated for'], ['var(--v3-accent)', 'the contract: its area is the power']]);
    function draw() {
      const s = look();
      p.show(L.table(['What', 'Here'], [
        ['The charger offers', (s.delivery ? s.offers : s.offers.slice(0, 1)).map(([v, a]) => v + ' V ' + a + ' A').join(', ')],
        ['The cable allows', s.limit[0] + ' A, up to ' + s.limit[1] + ' V'],
        ['The device wants', s.wants + ' W'],
        ['Agreed by', s.delivery ? 'Power Delivery' : 'the plain USB-C levels'],
        ['Contract', neat(s.volts) + ' V × ' + neat(s.amps) + ' A = ' + neat(s.watts) + ' W'],
        ['What holds it back', s.why]]));
      redraw();
    }
    question(p, 'A charger offers 5, 9 and 15 V, each at up to 3 A. The cable is rated for 5 A, and the laptop wants 60 W. How much does it get at most?', [
      ['60 W', 'That needs a voltage this charger lacks.'],
      ['75 W', 'The charger stops at 3 A.'],
      ['45 W', 'Right. 15 V × 3 A is the largest offer, and neither the cable nor the laptop can raise it.'],
      ['15 W', 'That is 5 V; a higher voltage is on offer.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-hw-plug ---------- */
  W.hwplug = function (args) {
    const L = window.__v3lab, STEPS = ['detect', 'identify', 'match', 'load', 'usable'];
    const THINGS = {
      keyboard: { name: 'keyboard', id: 'aaaa:0001', says: '03 (keyboard and mouse)', general: 'the system’s keyboard driver', use: 'It types.' },
      flash: { name: 'flash drive', id: 'bbbb:0002', says: '08 (mass storage)', general: 'the system’s storage driver', use: 'Its files appear.' },
      webcam: { name: 'webcam', id: 'cccc:0003', says: '0E (video) and 01 (audio)', general: 'the system’s video driver and its audio driver', use: 'One device, two jobs: picture and sound.' },
      board: { name: 'board', id: 'dddd:0004', says: 'FF (vendor’s own)', general: '', use: 'Its maker’s program can talk to it.' },
      nvme: { name: 'drive', id: 'eeee:0005', says: 'NVMe storage (a PCIe class)', general: 'the system’s NVMe driver', use: 'It is a disk like any other.', inside: true },
    };
    const p = start(args, 'The numbers are invented, and the order is the book’s simplification. Real systems overlap the steps and may ask at another moment.');
    const thing = choose(p, 'Device', [['keyboard', 'keyboard'], ['flash', 'flash drive'], ['webcam', 'webcam with microphone'], ['board', 'measuring board, class FF'], ['nvme', 'NVMe drive inside the computer']], 'board', draw);
    const maker = choose(p, 'The maker’s driver', [['no', 'not installed'], ['yes', 'installed']], 'no', draw);
    const gate = choose(p, 'Accessory question', [['yes', 'allowed'], ['no', 'refused']], 'yes', draw);
    function look() {
      const t = THINGS[thing.value], open = t.inside || gate.value === 'yes', exact = maker.value === 'yes', driver = exact ? 'the maker’s driver for ' + t.id : t.general;
      return { t, open, exact, driver, reached: !open ? 1 : driver ? 5 : 2 };
    }
    const redraw = picture(p, 170, k => {
      const s = look(), gap = k.phone ? 7 : 22, w = (k.width - 24 - 4 * gap) / 5;
      STEPS.forEach((name, i) => {
        const x = 12 + i * (w + gap), state = i < s.reached ? 'done' : i === s.reached ? 'stopped' : 'waiting';
        k.box(x, 24, w, 40, state === 'done' ? '--ok' : state === 'stopped' ? '--bad' : '--code-bg', { n: 'step-' + name, v: state, alpha: state === 'waiting' ? 1 : 0.22, edge: state === 'done' ? '--ok' : state === 'stopped' ? '--bad' : '--dim', weight: 1.5, dash: state === 'waiting' ? '4 4' : undefined });
        k.text(x + w / 2, 48, name, '--fg', 'middle');
        if (i) k.line([[x - gap, 44], [x, 44]], i < s.reached ? '--ok' : '--dim', { n: 'arrow-' + name, weight: 2 });
      });
      // the gate stands beside the steps, and power goes past it
      const gx = 12 + w + gap / 2;
      k.line([[gx, 70], [gx, 96]], s.open ? '--dim' : '--bad', { weight: 2, dash: '3 4' });
      k.text(12, 114, s.t.inside ? 'gate: not asked, it is inside the case' : 'gate: may it connect? ' + (s.open ? 'yes' : 'no'), s.open ? '--fg' : '--bad', 'start', { n: 'gate', v: s.t.inside ? 'none' : s.open ? 'open' : 'closed' });
      k.line([[12, 138], [k.width - 12, 138]], '--v3-alt', { n: 'power', weight: 4 });
      k.text(12, 158, 'power reaches the device either way', '--mute');
    }, () => {
      const s = look();
      return 'Five boxes in a row: detect, identify, match, load, usable. ' + (s.reached === 5 ? 'All are reached.' : 'The device stops before "' + STEPS[s.reached] + '".') + ' ' + (s.t.inside ? 'There is no accessory question for a part inside the case.' : s.open ? 'The accessory question was answered with yes.' : 'The accessory question was answered with no. Power still flows.');
    });
    key(p, [['var(--ok)', 'reached'], ['var(--bad)', 'it stops here'], ['var(--v3-alt)', 'power', 1]]);
    function draw() {
      const s = look(), t = s.t;
      gate.disabled = !!t.inside;
      const rule = !s.driver ? 'no driver for this exact device, and class FF has no common driver' : s.exact ? 'vendor and product fit exactly, which beats the class' : 'no exact driver, so the class decides';
      p.show(L.table(['Step', 'What happens'], [
        ['Drivers on this computer', 'the system’s own, for common classes' + (s.exact ? '; the maker’s, for ' + t.id : '')],
        ['Detect', 'something is there'],
        ['Accessory question', t.inside ? 'not asked' : s.open ? 'allowed' : 'refused: it may charge, but it gets no access to your data'],
        ['Identify', s.open ? 'vendor and product ' + t.id + ', class ' + t.says : 'not reached'],
        ['Match', s.open ? rule : 'not reached'],
        ['Load', !s.open ? 'not reached' : s.driver || 'nothing to load']]),
        !s.open ? 'The ' + t.name + ' has power and nothing else. The computer has not learnt what it is.' : s.driver ? 'Usable. ' + t.use : 'The device is listed with its numbers and does nothing. That is what a missing driver looks like.');
      redraw();
    }
    question(p, 'Something shaped like a flash drive declares class 07. Once you have allowed it, how does the computer treat it?', [
      ['As storage, from its shape', 'The computer sees answers, not shape.'],
      ['As a printer', 'Right. 07 is the class of printers. The computer goes by the class that the device declares, not by its shape.'],
      ['As a keyboard', 'That is class 03.'],
      ['Not at all: the lie is detected', 'There is nothing to compare it with.']]);
    draw();
    return p.root;
  };
})();
