/* Labs of the chapter `sound`. The evidence is drawn and written; hearing it is extra.
   One place makes sound, play() below. Nothing calls it but a Play button, and no lab can ask it for more than CAP. */
(function () {
  'use strict';
  const { h } = window.__core, V = window.__viz, W = window.__widgets;
  const CAP = 0.1, FADE = 0.01, LONGEST = 1.5;             // of full scale, and seconds
  const LOW = 50, HIGH = 8000;                             // the tones the labs play, in hertz
  const TURN = 2 * Math.PI;

  const db = ratio => 20 * Math.log10(ratio);
  const height = level => Math.pow(10, level / 20);
  const num = (v, digits) => v.toLocaleString('en-GB', { minimumFractionDigits: digits || 0, maximumFractionDigits: digits || 0 });
  /** A level as text; -0.0 is written 0.0. */
  const dbfs = v => (Math.abs(v) < 0.05 ? '0.0' : v.toFixed(1)) + ' dBFS';
  const sine = (freq, t) => Math.sin(TURN * freq * t);

  /* ---------- sound ---------- */
  let context = null, voice = null;

  function silence() {
    if (!voice) return;
    const { source, gain } = voice, at = context.currentTime, now = gain.value;
    gain.cancelScheduledValues(at);
    gain.setValueAtTime(now, at);
    gain.linearRampToValueAtTime(0, at + FADE);
    source.stop(at + FADE);
    voice = null;
  }

  /** Play wave(t), a function of the time in seconds that stays between -1 and 1. Returns false where there is no Web Audio. */
  function play(wave, ended) {
    const Audio = window.AudioContext || window.webkitAudioContext;
    if (!Audio) return false;
    if (!context) {
      context = new Audio();
      window.__onLeave(() => { silence(); context.close(); context = null; });
    }
    silence();
    context.resume();
    const rate = context.sampleRate, buffer = context.createBuffer(1, Math.floor(LONGEST * rate), rate), data = buffer.getChannelData(0);
    for (let k = 0; k < data.length; k++) data[k] = Math.max(-1, Math.min(1, wave(k / rate) || 0));
    const source = context.createBufferSource(), amp = context.createGain(), gain = amp.gain;
    const start = context.currentTime + 2 * FADE, end = start + LONGEST;      // an earlier tone has faded out by then
    source.buffer = buffer;
    gain.value = 0;
    gain.setValueAtTime(0, start);
    gain.linearRampToValueAtTime(CAP, start + FADE);
    gain.setValueAtTime(CAP, end - FADE);
    gain.linearRampToValueAtTime(0, end);
    source.connect(amp);
    amp.connect(context.destination);
    source.start(start);
    source.stop(end);
    const mine = voice = { source, gain };
    source.onended = () => { if (voice === mine) voice = null; ended(); };
    return true;
  }

  /** The row under the evidence: Play buttons, Stop and one line that says what is heard.
      Each choice is [label, () => ({ say, wave })]; without a wave nothing is played and `say` gives the reason. */
  function speaker(p, choices) {
    const now = h('p', { class: 'sound-now', role: 'status', text: 'Start with your volume low. Nothing plays until you press a button.' });
    const row = h('div', { class: 'sound-row' });
    let turn = 0;
    for (const [label, make] of choices) {
      V.button(row, label, () => {
        const { say, wave } = make(), mine = ++turn;
        if (!wave) { silence(); now.textContent = say; return; }
        const on = play(wave, () => { if (mine === turn) now.textContent = 'Finished. ' + say; });
        now.textContent = on ? 'Playing. ' + say : 'This browser cannot play it. The picture and the numbers say the same.';
      });
    }
    V.button(row, 'Stop', () => { turn++; silence(); now.textContent = 'Stopped. Start with your volume low.'; });
    p.root.append(h('div', { class: 'sound-out' }, [row, now]));
  }

  /* ---------- controls, questions, pictures ---------- */
  function slider(p, label, attrs, show, listener) {
    const input = window.__v3lab.field(p.controls, label, 'input', Object.assign({ type: 'range', 'aria-label': label }, attrs));
    const out = h('output');
    const say = () => { out.textContent = show(+input.value); input.setAttribute('aria-valuetext', out.textContent); };
    input.previousSibling.append(' ', out);
    input.addEventListener('input', () => { say(); listener(); });
    say();
    return input;
  }

  function choose(p, label, options, listener) {
    const select = window.__v3lab.choose(p.controls, label, options, listener);
    select.setAttribute('aria-label', label);              // without it the name of the field would contain every option
    return select;
  }

  function toggle(p, label, on, listener) {
    const input = window.__v3lab.field(p.controls, label, 'input', { type: 'checkbox' }, listener);
    input.checked = on;
    input.parentElement.prepend(input);
    return input;
  }

  let asked = 0;
  /** options: [label, reply]; the reply of the right one starts with "Right." */
  function question(p, text, options) {
    const name = 'sound-q' + (++asked), said = h('p', { class: 'sound-said', role: 'status' });
    const set = h('fieldset', { class: 'sound-ask' }, [h('legend', { text })]);
    const inputs = options.map(([label], i) => {
      const input = h('input', { type: 'radio', name, value: String(i) });
      input.addEventListener('change', () => { said.textContent = ''; said.className = 'sound-said'; });
      set.append(h('label', {}, [input, h('span', { text: label })]));
      return input;
    });
    V.button(set, 'Check', () => {
      const i = inputs.findIndex(input => input.checked), reply = i < 0 ? 'Choose an answer first.' : options[i][1];
      said.textContent = reply;
      said.className = 'sound-said ' + (reply.startsWith('Right.') ? 'ok' : 'no');
    });
    set.append(said);
    p.root.append(set);
  }

  /** A picture with a text equivalent. paint(kit) draws in CSS pixels; describe() gives the words for a screen reader. */
  function picture(p, size, paint, describe) {
    const g = window.__v3lab.graph(p, 'Picture', (c, width, tall, color) => {
      const font = color('--font-ui') || 'sans-serif', phone = width < 480;
      const kit = {
        c, width, tall, phone, color,
        line(points, ink, weight, dash) {
          c.beginPath();
          points.forEach(([x, y], i) => { if (i) c.lineTo(x, y); else c.moveTo(x, y); });
          c.strokeStyle = color(ink); c.lineWidth = weight || 1; c.lineJoin = 'round'; c.setLineDash(dash || []); c.stroke(); c.setLineDash([]);
        },
        text(x, y, words, ink, align) { c.font = '500 12px ' + font; c.fillStyle = color(ink || '--mute'); c.textAlign = align || 'left'; c.textBaseline = 'middle'; c.fillText(words, x, y); },
        box(x, y, w, t, ink, alpha) { c.globalAlpha = alpha || 1; c.fillStyle = color(ink); c.fillRect(x, y, w, t); c.globalAlpha = 1; },
        dot(x, y, r, ink) { c.beginPath(); c.arc(x, y, r, 0, TURN); c.fillStyle = color(ink); c.fill(); },
      };
      paint(kit);
    });
    g.canvas.classList.add('sound-' + size);
    return () => { g.canvas.setAttribute('aria-label', describe()); g.redraw(); };
  }

  function key(p, rows) { p.root.insertBefore(V.legend(p.controls, rows), p.output); }

  /** Axes of a waveform: full scale, rest, and the time underneath. Returns the two scales. */
  function axes(k, ms) {
    const left = 46, right = k.width - 12, top = 18, bottom = k.tall - 28, middle = (top + bottom) / 2;
    const x = t => left + (right - left) * t / ms, y = v => middle - v * (bottom - top) / 2;
    k.line([[left, y(1)], [right, y(1)]], '--dim', 1, [4, 4]);
    k.line([[left, y(-1)], [right, y(-1)]], '--dim', 1, [4, 4]);
    k.line([[left, middle], [right, middle]], '--line', 1);
    k.text(left - 8, y(1), 'full', '--mute', 'right');
    k.text(left - 8, middle, 'rest', '--mute', 'right');
    k.text(left - 8, y(-1), 'full', '--mute', 'right');
    k.text(left, k.tall - 11, '0');
    k.text(right, k.tall - 11, num(ms, ms % 1 ? 1 : 0) + ' ms', '--mute', 'right');
    return { x, y, left, right, top, bottom, middle };
  }

  /** The points of value(t), t in milliseconds, close enough together for the fastest wave drawn here. */
  function trace(a, ms, value) {
    const n = Math.max(200, Math.round((a.right - a.left) * 2)), out = [];
    for (let i = 0; i <= n; i++) out.push([a.x(ms * i / n), a.y(value(ms * i / n / 1000))]);
    return out;
  }

  /* ---------- lab-sound-wave ---------- */
  W.soundwave = function (args) {
    const L = window.__v3lab, p = L.panel(args.title, args.about, 'sound');
    const freq = slider(p, 'Frequency', { min: 100, max: 4000, step: 10, value: 440 }, v => num(v) + ' Hz', draw);
    const amp = slider(p, 'Amplitude', { min: 0.1, max: 1, step: 0.01, value: 0.5 }, v => v.toFixed(2), draw);
    const metres = m => m < 1 ? num(m * 100, 1) + ' cm' : num(m, 2) + ' m';
    const redraw = picture(p, 'one', k => {
      const ms = 10, a = axes(k, ms), f = +freq.value, v = +amp.value, end = a.x(1000 / f), foot = a.bottom + 1;
      k.box(a.left, a.top, end - a.left, a.bottom - a.top, '--v3-accent', 0.14);
      k.line([[a.left, a.y(v)], [a.right, a.y(v)]], '--v3-alt', 1.5, [2, 4]);
      k.line(trace(a, ms, t => v * sine(f, t)), '--v3-accent', 2);
      k.line([[a.left, foot], [end, foot]], '--fg', 2);
      // the label of the period stands beside a short one and under a long one, and never on the time axis
      k.text(Math.min(a.left + 18, k.width - 150), k.tall - 11, 'one period: ' + num(1000 / f, 2) + ' ms', '--fg');
    }, () => '10 milliseconds of a pure tone of ' + num(+freq.value) + ' hertz. It repeats every ' + num(1000 / freq.value, 2) + ' milliseconds and reaches ' + num(amp.value * 100) + ' percent of full scale.');
    key(p, [['var(--v3-accent)', 'the wave', 1], ['var(--v3-alt)', 'its peak', 1]]);
    function draw() {
      const f = +freq.value, v = +amp.value;
      p.show(L.table(['What', 'Here'], [['Period', num(1000 / f, 2) + ' ms'], ['Wavelength in air', metres(343 / f)], ['Peak', dbfs(db(v))]]));
      redraw();
    }
    speaker(p, [['Play this tone', () => { const f = +freq.value, v = +amp.value; return { say: num(f) + ' Hz at ' + dbfs(db(v)) + ', turned down by the lab.', wave: t => v * sine(f, t) }; }]]);
    question(p, 'Amplitude 0.5 reads -6.0 dBFS. Which amplitude would read -24.1 dBFS?', [
      ['0.25', 'Two halvings, -12 dB. Each is worth 6 dB.'],
      ['0.125', 'That is three halvings, -18 dB. You need one more.'],
      ['0.0625', 'Right. Four halvings of 1, and each is worth 6 dB.'],
      ['0.02', 'Level is 20 × log10 of amplitude. 0.02 is about -34 dB.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-sound-sampling ---------- */
  W.soundsample = function (args) {
    const L = window.__v3lab, p = L.panel(args.title, args.about, 'sound');
    const tone = slider(p, 'Tone', { min: 100, max: 12000, step: 100, value: 3000 }, v => num(v) + ' Hz', draw);
    const rate = choose(p, 'Sample rate', [['8000', '8,000 Hz'], ['16000', '16,000 Hz'], ['48000', '48,000 Hz']], draw);
    const filter = toggle(p, 'Filter before sampling', false, draw);
    /** What the samples hold: `low` is the signed frequency of the slowest sine through all of them, 0 for silence. */
    function look() {
      const f = +tone.value, r = +rate.value, half = r / 2, stopped = filter.checked && f >= half;
      const low = stopped || f % half === 0 ? 0 : f - r * Math.round(f / r);
      return { f, r, half, stopped, low };
    }
    const span = s => Math.max(2, Math.min(5, 1500 / (Math.abs(s.low) || s.f)));      // milliseconds: at least a good part of the slow wave
    const redraw = picture(p, 'one', k => {
      const s = look(), ms = span(s), a = axes(k, ms), n = Math.floor(ms * s.r / 1000 + 1e-9), size = k.phone ? 3 : 4;
      k.line(trace(a, ms, t => 0.85 * sine(s.low, t)), '--v3-accent', 4);
      k.line(trace(a, ms, t => 0.85 * sine(s.f, t)), '--v3-alt', 1);       // on top, so that both show where they agree
      for (let i = 0; i <= n; i++) k.dot(a.x(1000 * i / s.r), a.y(0.85 * sine(s.low, i / s.r)), n > 120 ? size - 1.5 : size, '--fg');
    }, () => {
      const s = look();
      return 'A tone of ' + num(s.f) + ' hertz, measured ' + num(s.r) + ' times a second' + (s.stopped ? ', after a filter that stopped it. All samples lie on the line of rest.' : '. ' + (s.low ? 'The slowest wave through the samples has ' + num(Math.abs(s.low)) + ' hertz.' : 'All samples lie on the line of rest.'));
    });
    key(p, [['var(--v3-alt)', 'the tone in the air', 1], ['var(--fg)', 'the samples'], ['var(--v3-accent)', 'the slowest wave through them', 1]]);
    function draw() {
      const s = look(), got = Math.abs(s.low);
      const verdict = s.stopped ? 'The filter removed the tone before the converter saw it. Silence is honest: this rate cannot keep that tone.'
        : !s.low ? 'The tone is measured only where it crosses zero, so every sample is 0.'
          : got === s.f ? 'The tone is below half the rate. The samples keep it.' + (filter.checked ? ' The filter lets it through.' : '')
            : 'The tone is above half the rate. It has become an alias, and no program can tell it from a real ' + num(got) + ' Hz.';
      p.show(L.table(['What', 'Here'], [['Tone in the air', num(s.f) + ' Hz'], ['Half the sample rate', num(s.half) + ' Hz'], ['Filter before sampling', filter.checked ? 'on, removes ' + num(s.half) + ' Hz and above' : 'off']]),
        'The samples describe ' + (s.low ? num(got) + ' Hz' : 'silence') + '. ' + verdict);
      redraw();
    }
    const out = (freq, what) => !freq ? { say: 'The samples are silence, so there is nothing to play.' }
      : freq < LOW || freq > HIGH ? { say: 'Not played: this lab plays 50 to 8,000 Hz only.' }
        : { say: num(freq) + ' Hz, ' + what + '.', wave: t => 0.85 * sine(freq, t) };
    speaker(p, [['Play the tone itself', () => out(look().f, 'the tone in the air')], ['Play the samples', () => out(Math.abs(look().low), 'the tone that the samples describe')]]);
    question(p, 'A converter runs at 11,025 samples a second with no filter. Where does a 10,000 Hz tone land?', [
      ['10,000 Hz', 'Nothing at this rate stays above 5,512.5 Hz.'],
      ['5,512.5 Hz', 'That is the limit, half the rate. Subtract the sample rate and drop the sign.'],
      ['1,025 Hz', 'Right. 10,000 - 11,025 is -1,025, and the sign is dropped.'],
      ['4,487.5 Hz', 'You subtracted half the rate. Subtract the whole rate.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-sound-bits ---------- */
  const BITS_TONE = 997, BITS_RATE = 48000;                // 997 has no common factor with the rate, so every sample is a new one
  W.soundbits = function (args) {
    const L = window.__v3lab, p = L.panel(args.title, args.about, 'sound');
    const bits = slider(p, 'Bits', { min: 2, max: 16, step: 1, value: 4 }, v => num(v), draw);
    const level = choose(p, 'Level', [['0', '0 dBFS'], ['-6', '-6 dBFS'], ['-12', '-12 dBFS'], ['-24', '-24 dBFS']], draw);
    level.value = '-6';                                    // at 0 dBFS the highest number is one step short of the peak
    const dither = toggle(p, 'Dither', false, draw);
    /** One value, rounded the way a converter with these settings does it. */
    function rounder() {
      const half = Math.pow(2, bits.value - 1), random = V.random(1), on = dither.checked;
      return { half, step: v => Math.max(-half, Math.min(half - 1, Math.round(v * half + (on ? random() - random() : 0)))) };
    }
    let m;
    function measure() {
      const v = height(+level.value), { half, step } = rounder();
      let low = Infinity, high = -Infinity, signal = 0, noise = 0, a = 0, b = 0, cut = 0;
      const first = [];
      for (let k = 0; k < BITS_RATE; k++) {
        const turn = TURN * BITS_TONE * k / BITS_RATE, value = v * Math.sin(turn), q = step(value), wrong = q / half - value;
        if (q < low) low = q;
        if (q > high) high = q;
        if (q === half - 1 && value * half > half - 0.5) cut++;
        signal += value * value; noise += wrong * wrong;
        a += q * Math.sin(turn); b += q * Math.cos(turn);
        if (k < 64) first.push([value, q / half]);
      }
      const found = 2 * Math.hypot(a, b) / BITS_RATE / half;
      m = { half, first, cut, empty: low === 0 && high === 0, steps: high - low + 1, ratio: 10 * Math.log10(signal / noise), found: found > 1e-6 ? db(found) : -Infinity };
      m.worst = Math.max(...first.map(([x, y]) => Math.abs(y - x)));
      m.zoom = [1, 2, 5].flatMap(d => [0, 1, 2, 3, 4, 5].map(e => d * Math.pow(10, e))).sort((x, y) => x - y).filter(z => z * m.worst <= 1).pop() || 1;
    }
    const MS = 64000 / BITS_RATE;
    /** Every number is held until the next one: a staircase. */
    const stairs = (a, pick) => m.first.flatMap((pair, i) => [[a.x(MS * i / 64), a.y(pick(pair))], [a.x(MS * (i + 1) / 64), a.y(pick(pair))]]);
    const redrawWave = picture(p, 'one', k => {
      const a = axes(k, MS);
      if (m.half <= 16) for (let q = -m.half; q < m.half; q++) k.line([[a.left, a.y(q / m.half)], [a.right, a.y(q / m.half)]], '--line', 1);
      k.line(trace(a, MS, t => height(+level.value) * sine(BITS_TONE, t)), '--v3-alt', 1.5);
      k.line(stairs(a, pair => pair[1]), '--v3-accent', 2);
    }, () => 'A sine at ' + level.value + ' dBFS and its ' + bits.value + '-bit version, a staircase that uses ' + num(m.steps) + ' of ' + num(2 * m.half) + ' steps.');
    const redrawError = picture(p, 'low', k => {
      const top = 26, bottom = k.tall - 10, middle = (top + bottom) / 2, left = 46, right = k.width - 12;
      const a = { left, right, x: t => left + (right - left) * t / MS, y: v => middle - v * m.zoom * (bottom - top) / 2 };
      k.line([[left, middle], [right, middle]], '--line', 1);
      k.text(left, 12, 'the error' + (m.zoom > 1 ? ', drawn ' + num(m.zoom) + ' times larger' : ', drawn at the same scale'));
      k.line(stairs(a, pair => pair[1] - pair[0]), '--bad', 1.5);
    }, () => 'The error of every sample, the difference between the staircase and the sine. The largest one shown is ' + (m.worst * 100).toPrecision(2) + ' percent of full scale.');
    key(p, [['var(--v3-alt)', 'before rounding', 1], ['var(--v3-accent)', 'after rounding', 1], ['var(--bad)', 'the error', 1]]);
    function draw() {
      measure();
      const lost = m.found === -Infinity;
      const verdict = m.empty ? 'The tone is smaller than half a step, so every number is 0. Now switch dither on.'
        : dither.checked ? 'Dither adds some noise of its own. In return the error no longer follows the tone, and even a tone smaller than a step survives.'
          : m.cut ? 'At this level the largest number is slightly too small for the peak: ' + num(m.cut) + ' of 48,000 samples were cut off.'
            : 'Take one bit away and the ratio falls by about 6 dB. Lower the level by 6 dB and the same happens.';
      p.show(L.table(['Measured over one second', 'Here'], [
        ['Steps the format has', num(2 * m.half)],
        ['Steps from the lowest number to the highest', m.empty ? '1 step: always 0' : num(m.steps) + ' steps, which ' + num(Math.log2(m.steps), 1) + ' bits can count'],
        ['Signal to noise', num(m.ratio, 1).replace('-0.0', '0.0') + ' dB'],
        ['The tone, found in the rounded numbers', lost ? 'gone' : dbfs(m.found)]]), verdict);
      redrawWave(); redrawError();
    }
    speaker(p, [
      ['Play it before rounding', () => { const v = height(+level.value); return { say: 'The tone before rounding.', wave: t => v * sine(BITS_TONE, t) }; }],
      ['Play it after rounding', () => {
        const v = height(+level.value), { half, step } = rounder();
        return m.empty ? { say: 'Every number is 0, so there is nothing to play.' } : { say: 'The same tone in ' + bits.value + ' bits' + (dither.checked ? ' with dither' : '') + '.', wave: t => step(v * sine(BITS_TONE, t)) / half };
      }]]);
    question(p, 'A recording is stored in 16 bits but never goes above -36 dBFS. About how many bits does the signal itself use?', [
      ['16', 'That is the size of the container. The top steps are never used.'],
      ['10', 'Right. 36 dB are 6 bits at about 6 dB each, and 16 - 6 is 10.'],
      ['6', 'That is the number left unused.'],
      ['4', 'A bit is worth about 6 dB, not 3.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-sound-buffer ---------- */
  W.soundbuffer = function (args) {
    const L = window.__v3lab, p = L.panel(args.title, args.about, 'sound');
    const frames = choose(p, 'Block size', [64, 128, 256, 512, 1024, 2048, 4096].map(n => [String(n), num(n) + ' frames']), draw);
    const rate = choose(p, 'Sample rate', [['48000', '48,000 Hz'], ['44100', '44,100 Hz']], draw);
    const pause = slider(p, 'Pause', { min: 0, max: 50, step: 1, value: 20 }, v => num(v) + ' ms', draw);
    frames.value = '512';
    // Block 1 is recorded from 0 to 1 block, waits in the queue, and is played from 2 to 3. The pause begins when block 3 is full,
    // at 3 blocks. Block 3 is due at 4 blocks, so a pause longer than one block leaves the speaker without anything to play.
    function look() { const block = 1000 * frames.value / rate.value, stop = +pause.value; return { block, stop, gap: Math.max(0, stop - block) }; }
    const redraw = picture(p, 'one', k => {
      const s = look(), left = k.phone ? 10 : 118, right = k.width - 10, total = 7 * s.block + s.gap, x = t => left + (right - left) * t / total;
      const rows = k.phone ? [36, 92, 148] : [34, 88, 142], tall = 26, one = x(s.block) - left;
      const name = (y, words) => k.phone ? k.text(left, y - 10, words) : k.text(8, y + tall / 2, words);
      const block = (y, from, label, ink) => {
        k.box(x(from) + 0.75, y, Math.max(1, one - 1.5), tall, ink, 0.85);
        if (label && one > 15) k.text(x(from) + one / 2, y + tall / 2, label, '--panel', 'center');
      };
      name(rows[0], 'Microphone fills');
      name(rows[1], 'Program');
      name(rows[2], 'Speaker plays');
      const end = 7 * s.block + s.gap;
      for (let i = 0; (i + 1) * s.block <= end + 1e-6; i++) block(rows[0], i * s.block, i < 3 ? String(i + 1) : '', i < 3 ? '--v3-accent' : '--dim');
      k.line([[left, rows[1] + tall / 2], [right, rows[1] + tall / 2]], '--line', 1);
      if (s.stop) {
        k.box(x(3 * s.block), rows[1] + 3, Math.max(2, x(s.stop) - left), tall - 6, '--v3-alt', 0.9);
        const words = 'pause ' + num(s.stop) + ' ms', wide = x(s.stop) - left > 84;
        if (!wide) k.box(Math.min(x(3 * s.block + s.stop) + 2, right - 88), rows[1], 88, tall, '--code-bg');
        k.text(wide ? x(3 * s.block + s.stop / 2) : Math.min(x(3 * s.block + s.stop) + 6, right - 84), rows[1] + tall / 2, words, wide ? '--panel' : '--fg', wide ? 'center' : 'left');
      }
      block(rows[2], 2 * s.block, '1', '--v3-accent');
      block(rows[2], 3 * s.block, '2', '--v3-accent');
      const again = 4 * s.block + s.gap;
      if (s.gap) {
        const from = x(4 * s.block), to = x(again);
        k.c.strokeStyle = k.color('--bad'); k.c.lineWidth = 2; k.c.strokeRect(from + 1, rows[2] + 1, Math.max(2, to - from - 2), tall - 2);
        if (to - from > 28) k.text((from + to) / 2, rows[2] + tall / 2, 'gap', '--bad', 'center');
      }
      block(rows[2], again, '3', '--v3-accent');
      for (let i = 1; again + (i + 1) * s.block <= end + 1e-6; i++) block(rows[2], again + i * s.block, '', '--dim');
      // from the first sample of block 1 in the air to the same sample in the speaker
      const foot = rows[2] + tall + 16;
      k.line([[left, foot - 5], [left, foot + 5]], '--fg', 1.5);
      k.line([[x(2 * s.block), foot - 5], [x(2 * s.block), foot + 5]], '--fg', 1.5);
      k.line([[left, foot], [x(2 * s.block), foot]], '--fg', 1.5);
      k.text(x(2 * s.block) + 8, foot, 'delay ' + num(2 * s.block, 1) + ' ms', '--fg');
    }, () => {
      const s = look();
      return 'Blocks of ' + num(s.block, 1) + ' milliseconds are recorded, handed over and played two blocks later. The program pauses for ' + s.stop + ' milliseconds' + (s.gap ? ', and the speaker has nothing to play for ' + num(s.gap, 1) + ' milliseconds.' : ', and the speaker never runs dry.');
    });
    function draw() {
      const s = look();
      p.show(L.table(['What', 'Here'], [
        ['One block lasts', num(s.block, 1) + ' ms'],
        ['Delay of two blocks', num(2 * s.block, 1) + ' ms'],
        ['Hand-overs a second', num(1000 / s.block, 1)],
        ['Gap in the sound', s.gap ? num(s.gap, 1) + ' ms' : 'none']]),
      s.gap ? 'The pause is longer than the one block that was waiting. The speaker ran out: an underrun.' : s.stop ? 'The block that was waiting covers the pause. Nobody hears it.' : 'Without a pause every block is there in time.');
      redraw();
    }
    speaker(p, [['Play a tone with this gap', () => {
      const gap = look().gap / 1000;
      return { say: gap ? 'A tone with a gap of ' + num(gap * 1000, 1) + ' ms in the middle.' : 'A tone without a gap.', wave: t => t >= 0.7 && t < 0.7 + gap ? 0 : 0.7 * sine(440, t) };
    }]]);
    question(p, 'A device records and plays 256-frame blocks at 96,000 Hz. How long do the two blocks alone hold the sound?', [
      ['2.7 ms', 'That is one block. There is one each way.'],
      ['5.3 ms', 'Right. 256 / 96,000 is 2.7 ms, and there are two blocks.'],
      ['10.7 ms', 'That is at 48,000 Hz. At twice the rate a block lasts half as long.'],
      ['512 ms', '512 counts frames. Divide by the rate.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-sound-codec ---------- */
  const LOUD = 1000, QUIET = [[1100, -40], [3000, -30]];
  /** The teaching rule: the mask is highest at the loud tone and falls by 60 dB for every octave away from it. */
  const mask = (freq, loud) => loud - 20 - 60 * Math.abs(Math.log2(freq / LOUD));
  W.soundcodec = function (args) {
    const L = window.__v3lab, p = L.panel(args.title, args.about, 'sound');
    const on = toggle(p, 'Loud tone', true, draw);
    const loud = slider(p, 'Level of the loud tone', { min: -40, max: -6, step: 1, value: -24 }, v => num(v) + ' dBFS', draw);
    p.root.insertBefore(h('p', { class: 'sound-model', text: 'An invented teaching rule, not the MP3 model: the mask starts 20 dB under the loud tone at 1,000 Hz and falls by 60 dB for every doubling or halving of the frequency. A quieter tone below it is dropped.' }), p.controls);
    function look() {
      const level = +loud.value, tones = QUIET.map(([freq, own]) => ({ freq, own, over: on.checked ? mask(freq, level) : -Infinity }));
      tones.forEach(t => { t.kept = t.own >= t.over; });
      return { level, on: on.checked, tones };
    }
    const all = (s, kept) => t => (s.on ? height(s.level) * sine(LOUD, t) : 0) + s.tones.reduce((sum, q) => sum + (q.kept || !kept ? height(q.own) * sine(q.freq, t) : 0), 0);
    const redrawBars = picture(p, 'one', k => {
      const s = look(), left = 46, right = k.width - 12, top = 16, bottom = k.tall - 28, floor = -90;
      const x = f => left + (right - left) * Math.log2(f / 400) / Math.log2(4800 / 400), y = v => top + (bottom - top) * Math.min(1, v / floor);
      for (const v of [0, -30, -60]) { k.line([[left, y(v)], [right, y(v)]], '--line', 1); k.text(left - 8, y(v), String(v), '--mute', 'right'); }
      k.line([[left, bottom], [right, bottom]], '--dim', 1);
      const wide = k.phone ? 9 : 16;
      if (s.on) k.box(x(LOUD) - wide / 2, y(s.level), wide, bottom - y(s.level), '--v3-accent');
      for (const t of s.tones) {
        const at = x(t.freq) - wide / 2, high = y(t.own);
        if (t.kept) { k.box(at, high, wide, bottom - high, '--v3-accent'); continue; }
        k.c.save(); k.c.beginPath(); k.c.rect(at, high, wide, bottom - high); k.c.clip();
        for (let q = high - wide; q < bottom + wide; q += 6) k.line([[at - 2, q + wide + 2], [at + wide + 2, q - 2]], '--bad', 1.5);
        k.c.restore();
        k.c.strokeStyle = k.color('--bad'); k.c.lineWidth = 1.5; k.c.strokeRect(at, high, wide, bottom - high);
      }
      if (s.on) {                                          // over the bars, so that the line can be followed
        const line = [];
        for (let i = 0; i <= 200; i++) { const f = 400 * Math.pow(12, i / 200), v = mask(f, s.level); if (v > floor) line.push([x(f), y(v)]); }
        k.line(line, '--v3-alt', 2, [6, 4]);
      }
      k.text(right, top + 9, 'level in dBFS', '--mute', 'right');
      [500, 1000, 2000, 4000].forEach(f => k.text(x(f), k.tall - 11, num(f) + (f === 4000 ? ' Hz' : ''), '--mute', 'center'));
    }, () => {
      const s = look();
      return 'Levels of ' + (s.on ? 'a loud tone at 1,000 hertz and ' : '') + 'two quieter tones over frequency' + (s.on ? ', with a mask that slopes away from the loud one. ' : ', without any mask. ') + s.tones.map(t => num(t.freq) + ' hertz is ' + (t.kept ? 'kept' : 'dropped') + '.').join(' ');
    });
    const redrawWaves = picture(p, 'mid', k => {
      const s = look(), ms = 5, left = k.phone ? 10 : 118, right = k.width - 12, part = k.tall / 3;
      const before = all(s, false), after = all(s, true);
      const largest = (s.on ? height(s.level) : 0) + s.tones.reduce((sum, t) => sum + height(t.own), 0);     // the same scale for all three
      [['before', before, 1, '--v3-accent'], ['after', after, 1, '--v3-accent'], [k.phone ? 'difference, 20 times larger' : 'difference, × 20', t => before(t) - after(t), 20, '--bad']].forEach(([name, value, zoom, ink], i) => {
        const middle = part * i + part / 2 + (k.phone ? 7 : 0), size = part * (k.phone ? 0.3 : 0.4), a = { left, right, x: t => left + (right - left) * t / ms, y: v => middle - v * zoom * size / largest };
        k.line([[left, middle], [right, middle]], '--line', 1);
        k.line(trace(a, ms, value), ink, 1.5);
        k.text(k.phone ? left : 8, k.phone ? part * i + 9 : middle, name);
      });
    }, () => '5 milliseconds of the sound before and after dropping, and the difference between the two drawn 20 times larger. ' + (look().tones.every(t => t.kept) ? 'The difference is zero.' : 'The difference is the dropped tone.'));
    key(p, [['var(--v3-accent)', 'kept'], ['var(--bad)', 'dropped (hatched)'], ['var(--v3-alt)', 'the mask', 1]]);
    function draw() {
      loud.disabled = !on.checked;                         // without the tone its level means nothing
      const s = look(), gone = s.tones.filter(t => !t.kept);
      const rows = s.tones.map(t => [num(t.freq) + ' Hz', t.own + ' dBFS', s.on ? num(t.over) + ' dBFS' : 'none', t.kept ? 'kept' : 'dropped']);
      if (s.on) rows.unshift([num(LOUD) + ' Hz', s.level + ' dBFS', 'makes it', 'kept']);
      p.show(L.table(['Tone', 'Level', 'Mask there', 'Result'], rows),
        gone.length ? num(gone[0].freq) + ' Hz lies under the mask, so this rule stores nothing for it. Decoding cannot bring it back.' : s.on ? 'Nothing is dropped: both quiet tones stand above the mask. Make the loud tone louder.' : 'Nothing is dropped: without a loud tone there is no mask.');
      redrawBars(); redrawWaves();
    }
    speaker(p, [['Play all tones', () => ({ say: 'Everything that was recorded.', wave: all(look(), false) })], ['Play what is kept', () => ({ say: look().tones.every(t => t.kept) ? 'The same, because nothing was dropped.' : 'Without the dropped tone. Do you miss it?', wave: all(look(), true) })]]);
    question(p, 'With the loud tone at -6 dBFS, which of these new tones would be dropped?', [
      ['900 Hz at -20 dBFS', 'Close in pitch, but above the mask there (about -35 dBFS).'],
      ['2,000 Hz at -50 dBFS', 'An octave away the mask has fallen to -86 dBFS. Quiet alone is not enough.'],
      ['600 Hz at -45 dBFS', 'Quieter, but too far in pitch: the mask there is about -70 dBFS.'],
      ['950 Hz at -35 dBFS', 'Right. The mask there is about -30 dBFS, so this tone lies under it.']]);
    draw();
    return p.root;
  };
})();
