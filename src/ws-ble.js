/* The lab of the chapter `ble`: what an SBC frame is made of, and the bit rate that follows from its settings.
   The arithmetic is the frame formula of the A2DP specification, appendix B.9; the limits are those of its section 4.3.2.6. */
(function () {
  'use strict';
  const { h } = window.__core, L = window.__v3lab;
  const WIDEST = 1792;                                      // bits of the longest frame these controls can make
  const FASTEST = 1400;                                     // kbit/s at the right end of the second bar
  const PARTS = [['Header', '--mute'], ['Join flags', '--fg'], ['Scale factors', '--v3-alt'], ['Samples', '--v3-accent']];
  const whole = value => Math.round(value).toLocaleString('en-GB');

  /** rate in kHz; mode is mono, dual, stereo or joint. */
  function frame(rate, mode, blocks, bands, bitpool) {
    const channels = mode === 'mono' ? 1 : 2;
    const parts = [32, mode === 'joint' ? bands : 0, 4 * bands * channels, blocks * bitpool * (mode === 'dual' ? 2 : 1)];
    const bits = parts.reduce((sum, n) => sum + n), length = Math.ceil(bits / 8);
    const ms = blocks * bands / rate, kbit = 8 * length / ms, limit = channels === 1 ? 320 : 512;
    return { parts, fill: 8 * length - bits, length, ms, kbit, limit, verdict: kbit > limit ? 'over' : 'within' };
  }

  function question(p, prompt, answers) {
    const said = h('p', { class: 'sound-said', role: 'status' });
    const set = h('fieldset', { class: 'sound-ask' }, [h('legend', { text: prompt })]);
    const inputs = answers.map(([answer], i) => {
      const input = h('input', { type: 'radio', name: 'ble-sbc-question', value: String(i) });
      input.addEventListener('change', () => { said.textContent = ''; said.className = 'sound-said'; });
      set.append(h('label', {}, [input, h('span', { text: answer })]));
      return input;
    });
    L.button(set, 'Check', () => {
      const reply = (answers[inputs.findIndex(input => input.checked)] || [])[1] || 'Choose an answer first.';
      said.textContent = reply;
      said.className = 'sound-said ' + (reply.startsWith('Right.') ? 'ok' : 'no');
    });
    set.append(said);
    p.root.append(set);
  }

  window.__widgets.blesbc = function (args) {
    const p = L.panel(args.title, args.about, 'rf');
    const choose = (label, options, start) => {
      const select = L.choose(p.controls, label, options, draw);
      select.setAttribute('aria-label', label);             // without it the name of the field would contain every option
      select.value = start;
      return select;
    };
    const rate = choose('Sample rate', [['44.1', '44.1 kHz'], ['48', '48 kHz']], '44.1');
    const mode = choose('Mode', [['mono', 'Mono'], ['dual', 'Dual channel'], ['stereo', 'Stereo'], ['joint', 'Joint stereo']], 'joint');
    const blocks = choose('Blocks', [8, 16], '16');
    const bands = choose('Bands', [4, 8], '8');
    const bitpool = choose('Bitpool', [19, 35, 53], '53');
    let now;

    const picture = L.graph(p, 'One SBC frame', (c, width, tall, color) => {
      const left = 12, full = width - 2 * left, unit = tall / 140, y = row => row * unit;      // rows are counted in 140 steps
      const box = (x, row, wide, high, ink) => { c.fillStyle = color(ink); c.fillRect(x, y(row), wide, y(high)); };
      const text = (words, x, row, align) => {
        c.font = '500 12px ' + (color('--font-ui') || 'sans-serif');
        c.fillStyle = color('--fg');
        c.textAlign = align || 'left';
        c.textBaseline = 'middle';
        c.fillText(words, x, y(row));
      };
      text('One frame: ' + now.length + ' bytes', left, 12);
      let sum = 0, x = left;
      now.parts.forEach((bits, i) => {
        const from = Math.round(full * sum / WIDEST), to = Math.round(full * (sum += bits) / WIDEST);
        box(left + from, 22, to - from, 15, PARTS[i][1]);
      });
      const wides = PARTS.map(([name]) => 13 + c.measureText(name).width + 14);
      const pairs = wides.reduce((all, one) => all + one) > full;                              // a phone: two names on each line
      PARTS.forEach(([name, ink], i) => {
        const row = pairs ? 47 + 14 * (i >> 1) : 51;
        if (pairs && i === 2) x = left;
        c.fillStyle = color(ink);
        c.fillRect(x, y(row) - 5, 9, 9);
        text(name, x + 13, row);
        x += pairs ? full / 2 : wides[i];
      });
      text('Bit rate: ' + whole(now.kbit) + ' kbit/s, ' + now.verdict + ' the limit', left, 80);
      box(left, 92, Math.round(full * now.kbit / FASTEST), 18, now.verdict === 'over' ? '--bad' : '--ok');
      const mark = left + Math.round(full * now.limit / FASTEST);
      c.fillStyle = color('--fg');
      c.fillRect(mark - 1, y(90), 2, y(31));
      text('limit ' + now.limit, mark, 130, 'center');
    });

    function draw() {
      now = frame(+rate.value, mode.value, +blocks.value, +bands.value, +bitpool.value);
      const names = PARTS.map(([name]) => name);
      picture.canvas.setAttribute('aria-label', 'One frame of ' + now.length + ' bytes: ' +
        now.parts.map((bits, i) => names[i].toLowerCase() + ' ' + bits + ' bits').join(', ') +
        '. The bit rate is ' + whole(now.kbit) + ' kbit/s, ' + now.verdict + ' the limit of ' + now.limit + '.');
      picture.redraw();
      p.show(
        'One frame: ' + now.length + ' bytes for ' + now.ms.toFixed(2) + ' ms of sound. Bit rate: ' + whole(now.kbit) + ' kbit/s.',
        'A2DP’s limit: 320 kbit/s for mono, 512 for two channels. This setting is ' + now.verdict + ' the limit.',
        L.table(['Part of the frame', 'Bits'], [...names.map((name, i) => [name, whole(now.parts[i])]), ['Filling up the last byte', now.fill]]));
    }

    draw();
    question(p, 'Dual channel, 44.1 kHz, 16 blocks, 8 bands, bitpool 31. How many bytes is one frame?', [
      ['74 bytes', 'You let the channels share the bitpool. Compare dual with stereo.'],
      ['124 bytes', 'Samples only: the frame has other parts.'],
      ['136 bytes', 'Right. Each channel gets 31 bits in each of 16 blocks: 124 bytes, plus 4 of header and 8 of scale factors.'],
      ['75 bytes', 'That is the joint stereo sum, flags included.'],
    ]);
    return p.root;
  };
})();
