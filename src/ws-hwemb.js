/* Embedded Hardware labs. Simplified models of the teaching rules, not measurements of a chip. */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;

  function modelNote(text) {
    return h('p', { class: 'hwemb-model', text: text || 'Simplified model: ideal edges, no real chip, and no measurement from a board.' });
  }

  function resultBox(text, kind) {
    return h('p', { class: 'hwemb-result' + (kind ? ' ' + kind : ''), text, role: 'status' });
  }

  function levels(name, bits) {
    return name.padEnd(6, ' ') + bits.map(b => b === 1 ? 'H' : b === 0 ? 'L' : '?').join('');
  }

  W.hwembvoltage = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Voltage and ground', a.about || 'Choose a source voltage, a target rating and whether ground is joined. This is a simplified model.');
    let source = 3.3, target = 3.3, ground = true;
    const out = resultBox('Choose the three settings.');
    function sentence() {
      if (!ground) return ['levels are undefined: no common ground', 'bad'];
      if (source === 5 && target === 3.3) return ['will damage the 3.3 V pin', 'bad'];
      if (source === 3.3 && target === 5) return ['the pin is not damaged, and 3.3 V may not be read as high by this 5 V input', 'bad'];
      if (source === target) return ['safe, and the high is inside the target’s range', 'ok'];
      return ['unexpected combination', 'bad'];
    }
    function draw() {
      const [text, kind] = sentence();
      out.className = 'hwemb-result ' + kind;
      out.textContent = text;
    }
    const row = h('div', { class: 'hwemb-row' });
    V.select(row, 'Source voltage', [['3.3', '3.3 V'], ['5', '5 V']], v => { source = +v; draw(); }, '3.3');
    V.select(row, 'Target rated', [['3.3', '3.3 V'], ['5', '5 V']], v => { target = +v; draw(); }, '3.3');
    V.select(row, 'Common ground', [['yes', 'connected'], ['no', 'not connected']], v => { ground = v === 'yes'; draw(); }, 'yes');
    root.append(modelNote('Simplified model: no current, no real chip. A 5 V CMOS input in this lab wants about 0.7 of its supply before it calls a level high.'), row, out);
    draw();
    return root;
  };

  const FRAME = [0, 1, 1, 0, 1, 0, 0, 1, 0, 1];
  const FRAME_LABS = ['start', 'd0', 'd1', 'd2', 'd3', 'd4', 'd5', 'd6', 'd7', 'stop'];

  function sampleUart(decoderBitsPerWireBit) {
    let data = 0;
    const samples = [];
    for (let n = 1; n <= 8; n++) {
      const t = (n + 0.5) * decoderBitsPerWireBit;
      const index = Math.floor(t);
      let bit = index < FRAME.length ? FRAME[index] : 1;
      if (t === index && index < FRAME.length) bit = FRAME[index];
      samples.push({ n, t, bit });
      data |= bit << (n - 1);
    }
    return { data, samples };
  }

  W.hwembuart = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'UART frame', a.about || 'Step through the teaching frame for 0x4B. Set the decoder baud to 115200 or 9600. Simplified model: perfect edges, exact baud.');
    let step = 0, decoder = 115200, explored = false;
    const bits = h('div', { class: 'hwemb-bits', role: 'list', 'aria-label': 'UART frame bits' });
    const out = resultBox('');
    const ruler = h('pre', { class: 'hwemb-trace' });
    function draw() {
      const ratio = decoder === 9600 ? 12 : 1;
      const got = sampleUart(ratio);
      bits.replaceChildren(...FRAME.map((bit, i) => {
        const el = h('div', { class: 'hwemb-bit' + (i === step ? ' on' : ''), role: 'listitem' });
        el.append(document.createTextNode(String(bit)), h('span', { class: 'lab', text: FRAME_LABS[i] }));
        return el;
      }));
      if (!explored) {
        ruler.textContent = 'Frame bits: ' + FRAME.join(' ') + '\n' +
          'Step ' + (step + 1) + ' of ' + FRAME.length + ': ' + FRAME_LABS[step] + ' = ' + FRAME[step] + '\n' +
          'Decoder baud ' + decoder + '. Step through the frame, then set the decoder baud.';
        out.className = 'hwemb-result';
        out.textContent = 'Step through the frame and set the decoder baud. Read the byte those samples produce.';
        return;
      }
      ruler.textContent = 'Frame bits: ' + FRAME.join(' ') + '\n' +
        'Step ' + (step + 1) + ' of ' + FRAME.length + ': ' + FRAME_LABS[step] + ' = ' + FRAME[step] + '\n' +
        'Decoder baud ' + decoder + '. Sample points for the eight data bits:\n' +
        got.samples.map(s => '  data bit ' + (s.n - 1) + ' at wire time ' + s.t.toFixed(1) + ' -> ' + s.bit).join('\n');
      const hex = '0x' + got.data.toString(16).toUpperCase().padStart(2, '0');
      out.className = 'hwemb-result ' + (decoder === 115200 ? 'ok' : 'bad');
      out.textContent = decoder === 115200
        ? 'Decoder baud matches the wire. The eight data samples give ' + hex + '.'
        : 'Decoder baud is 9600 while the wire is 115200. The eight data samples give ' + hex + ', not the teaching byte.';
    }
    const row = h('div', { class: 'hwemb-row' });
    V.button(row, 'Back', () => { explored = true; step = Math.max(0, step - 1); draw(); });
    V.button(row, 'Next', () => { explored = true; step = Math.min(FRAME.length - 1, step + 1); draw(); }, true);
    V.select(row, 'Wire baud', [['115200', '115200']], () => {}, '115200');
    V.select(row, 'Decoder baud', [['115200', '115200'], ['9600', '9600']], v => { explored = true; decoder = +v; draw(); }, '115200');
    root.append(modelNote('Simplified model: perfect edges and an exact baud. The teaching byte is 0x4B. Idle is high.'), row, bits, ruler, out);
    draw();
    return root;
  };

  W.hwembi2c = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'I²C transaction', a.about || 'Step through START, address, ACK or NACK, one data byte and STOP. This is a simplified model.');
    let step = 0, present = true, pullups = true, holds = false;
    const steps = ['idle', 'START', 'address 0xA0', 'ACK or NACK', 'data byte', 'STOP'];
    const trace = h('pre', { class: 'hwemb-trace' });
    const out = resultBox('');
    function lineState() {
      if (holds) return 'held';
      if (!pullups) return 'float';
      return 'ok';
    }
    function draw() {
      const state = lineState();
      let sda = 'H', scl = 'H', decode = '';
      if (state === 'held') {
        sda = 'L';
        decode = 'SDA stays low on every sample. A device is holding the line. That is not a missing pull-up.';
      } else if (state === 'float') {
        sda = '?';
        decode = 'A released line is unsettled: neither steadily low nor cleanly high. The capture cannot be read as I²C.';
      } else if (step === 0) {
        decode = 'Bus free: SDA high, SCL high.';
      } else if (step === 1) {
        sda = 'L';
        decode = 'START: SDA falls while SCL is high.';
      } else if (step === 2) {
        decode = 'Address byte 0xA0: 7-bit address 0x50, most-significant bit first, write bit 0.';
      } else if (step === 3) {
        sda = present ? 'L' : 'H';
        decode = present ? 'Target present: ACK, SDA low on the ninth clock.' : 'Target absent: NACK, SDA high on the ninth clock.';
      } else if (step === 4) {
        decode = 'One data byte follows. The lab does not name a real part.';
      } else {
        decode = 'STOP: SDA rises while SCL is high.';
      }
      trace.textContent = 'Step ' + (step + 1) + ' of ' + steps.length + ': ' + steps[step] + '\n' +
        levels('SDA', [sda === 'H' ? 1 : sda === 'L' ? 0 : '?']) + '  ' + (sda === '?' ? 'unsettled' : sda === 'H' ? 'high' : 'low') + '\n' +
        levels('SCL', [scl === 'H' ? 1 : 0]) + '  high in this step drawing\n' +
        decode;
      out.className = 'hwemb-result ' + (state === 'ok' ? 'ok' : 'bad');
      out.textContent = decode;
    }
    const row = h('div', { class: 'hwemb-row' });
    V.button(row, 'Back', () => { step = Math.max(0, step - 1); draw(); });
    V.button(row, 'Next', () => { step = Math.min(steps.length - 1, step + 1); draw(); }, true);
    V.select(row, 'Target present', [['yes', 'yes'], ['no', 'no']], v => { present = v === 'yes'; draw(); }, 'yes');
    V.select(row, 'Pull-ups fitted', [['yes', 'yes'], ['no', 'no']], v => { pullups = v === 'yes'; draw(); }, 'yes');
    V.select(row, 'Target holds SDA low', [['no', 'no'], ['yes', 'yes']], v => { holds = v === 'yes'; draw(); }, 'no');
    root.append(modelNote('Simplified model: ideal edges. A missing pull-up is drawn as an unsettled level, not as a steady low. Teaching address 0x50 is not a claim about a real part.'), row, trace, out);
    draw();
    return root;
  };

  function spiWave() {
    // Teaching waveform built for mode 3, MSB first. MOSI 0xA5, MISO 0x5A.
    // Clock idle is high. The previous bit is still on the line at the falling edge.
    // The new bit is launched after that edge and is held through the rising edge.
    // Modes 0 and 3 sample the rising edge. Modes 1 and 2 sample the falling edge.
    const mosi = [1, 0, 1, 0, 0, 1, 0, 1];
    const miso = [0, 1, 0, 1, 1, 0, 1, 0];
    const clk = [1], mo = [0], mi = [0];
    let prevMo = 0, prevMi = 0;
    for (let i = 0; i < 8; i++) {
      clk.push(0); mo.push(prevMo); mi.push(prevMi);
      clk.push(0); mo.push(mosi[i]); mi.push(miso[i]);
      clk.push(1); mo.push(mosi[i]); mi.push(miso[i]);
      prevMo = mosi[i]; prevMi = miso[i];
    }
    clk.push(1); mo.push(prevMo); mi.push(prevMi);
    return { clk, mo, mi, mosi, miso };
  }

  function spiDecode(mode, order, wave) {
    const bitsMosi = [], bitsMiso = [];
    const risingMode = mode === 0 || mode === 3;
    for (let i = 1; i < wave.clk.length; i++) {
      const rising = wave.clk[i - 1] === 0 && wave.clk[i] === 1;
      const falling = wave.clk[i - 1] === 1 && wave.clk[i] === 0;
      const sample = risingMode ? rising : falling;
      if (sample) {
        bitsMosi.push(wave.mo[i]);
        bitsMiso.push(wave.mi[i]);
      }
    }
    function pack(bits) {
      let v = 0;
      const use = bits.slice(0, 8);
      if (order === 'msb') use.forEach(b => { v = (v << 1) | b; });
      else use.forEach((b, i) => { v |= b << i; });
      return v;
    }
    return { mosi: pack(bitsMosi), miso: pack(bitsMiso), n: bitsMosi.length };
  }

  W.hwembspi = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'SPI mode', a.about || 'Compare clock modes and wiring on one teaching waveform. This is a simplified model.');
    const wave = spiWave();
    let mode = 2, order = 'msb', wiring = 'four-wire';
    const trace = h('pre', { class: 'hwemb-trace' });
    const out = resultBox('');
    function hex(n) { return '0x' + n.toString(16).toUpperCase().padStart(2, '0'); }
    function draw() {
      const got = spiDecode(mode, order, wave);
      trace.textContent = 'Datasheet card: mode 3, most-significant bit first, four-wire. MOSI and MISO are the names on the card.\n' +
        'Modes 0 and 3 sample the rising clock edge. Modes 1 and 2 sample the falling clock edge.\n' +
        levels('CLK', wave.clk) + '\n' +
        levels('MOSI', wave.mo) + '\n' +
        (wiring === 'one-way' ? 'MISO   (not wired)\n' : wiring === 'three-wire' ? levels('DATA', wave.mo) + '  shared line\n' : levels('MISO', wave.mi) + '\n') +
        'CS     L while the transfer runs, H when idle';
      let text, kind = 'ok';
      if (mode !== 3) {
        text = 'Wrong mode for this datasheet card. Mode ' + mode + ' reads MOSI ' + hex(got.mosi) + ' from these edges.';
        kind = 'bad';
      } else if (wiring === 'one-way') {
        text = 'Mode 3 matches the card. MOSI carries ' + hex(got.mosi) + '. This wiring has no MISO, so there is no returned byte.';
        kind = 'bad';
      } else if (wiring === 'three-wire') {
        text = 'Mode 3 matches the card. The shared line carried the controller byte ' + hex(got.mosi) + '. The return trip is a later turnaround, not a second wire.';
      } else {
        text = 'Mode 3 matches the card. MOSI ' + hex(got.mosi) + ', MISO ' + hex(got.miso) + '.';
      }
      out.className = 'hwemb-result ' + kind;
      out.textContent = text;
    }
    const row = h('div', { class: 'hwemb-row' });
    V.select(row, 'Clock mode', [['3', 'mode 3'], ['2', 'mode 2'], ['1', 'mode 1'], ['0', 'mode 0']], v => { mode = +v; draw(); }, '2');
    V.select(row, 'Bit order', [['msb', 'most-significant first'], ['lsb', 'least-significant first']], v => { order = v; draw(); }, 'msb');
    V.select(row, 'Wiring', [['four-wire', 'four-wire'], ['one-way', 'one-way (MOSI only)'], ['three-wire', 'three-wire']], v => { wiring = v; draw(); }, 'four-wire');
    root.append(modelNote('Simplified model. The datasheet card belongs to the lab. Do not treat this waveform as a recording of a real chip.'), row, trace, out);
    draw();
    return root;
  };

  W.hwembdebug = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Which debug port', a.about || 'Pick a pin list. Real boards use other names. This is a simplified model.');
    const lists = [
      ['jtag', 'TCK, TMS, TDI, TDO'],
      ['swd', 'SWCLK, SWDIO'],
      ['uart', 'TX, RX'],
      ['mixed', 'SWDIO, TX']
    ];
    const out = resultBox('Pick a pin list.');
    function nameOf(id) {
      if (id === 'jtag') return ['JTAG', 'JTAG uses more pins. It is a debug and test port, not the product conversation.', 'ok'];
      if (id === 'swd') return ['SWD', 'SWD uses clock and data: SWCLK and SWDIO. Two wires here are not UART.', 'ok'];
      if (id === 'uart') return ['UART', 'TX and RX are UART, not a debug port.', 'ok'];
      return ['not one port', 'A mixed list is not one port.', 'bad'];
    }
    function pick(id) {
      const [port, sentence, kind] = nameOf(id);
      out.className = 'hwemb-result ' + kind;
      out.textContent = port + '. ' + sentence;
    }
    const row = h('div', { class: 'hwemb-row' });
    lists.forEach(([id, label]) => V.button(row, label, () => pick(id)));
    root.append(modelNote('Simplified model: these are the names the lab uses. A real board may print other names.'), row, out);
    return root;
  };

  function pulseSeen(samplesPerBit) {
    if (samplesPerBit <= 0) return false;
    let t = 0;
    const step = 1 / samplesPerBit;
    while (t < 1) {
      if (t >= 0.25 && t < 0.75) return true;
      t += step;
    }
    return false;
  }

  W.hwembsample = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Sample rate', a.about || 'Move the slider and watch whether the pulse is seen. Simplified model: ideal pulse, fixed grid.');
    const trace = h('pre', { class: 'hwemb-trace' });
    const out = resultBox('');
    let moved = false;
    function draw(n) {
      const seen = pulseSeen(n);
      const marks = [];
      for (let i = 0; i < n; i++) {
        const t = i / n;
        marks.push((t >= 0.25 && t < 0.75 ? 'v' : '.'));
      }
      trace.textContent = 'True pulse: high, then a low from 0.25 to 0.75 of the bit, then high.\n' +
        'Samples at interval starts, ' + n + ' per bit: ' + marks.join(' ') + '\n' +
        'v marks a sample that lands inside the low pulse.';
      if (!moved) {
        out.className = 'hwemb-result';
        out.textContent = 'Move the slider and watch whether the pulse is seen.';
        return;
      }
      out.className = 'hwemb-result ' + (seen ? 'ok' : 'bad');
      out.textContent = seen ? 'seen: a sample landed inside the half-bit pulse.' : 'missed: no sample landed inside the half-bit pulse.';
    }
    const row = h('div', { class: 'hwemb-row' });
    V.slider(row, 'Samples per bit', { min: 1, max: 8, value: 1 }, n => { moved = true; draw(n); });
    root.append(modelNote('Simplified model: ideal pulse, fixed grid. The half-bit pulse is the lab’s rule, not a quoted standard. A one-bit pulse would be the wrong teaching shape here.'), row, trace, out);
    draw(1);
    return root;
  };

  W.hwembchannels = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Build the decode', a.about || 'Assign each channel, then Decode. Keyboard: choose a channel, then a pin. This is a simplified model.');
    const assign = { 0: 'unused', 1: 'unused', 2: 'unused' };
    const out = resultBox('Assign the channels, then press Decode.');
    const trace = h('pre', { class: 'hwemb-trace', text: 'Teaching capture, invented for the lab.\nchannel 0: HLHLHHLHHLHHLHHLHH\nchannel 1: HLHLHLHLHLHLHLHLHL\nchannel 2: HHHHHHHHHHHHHHHHHH' });
    function decode() {
      const scl = Object.keys(assign).find(k => assign[k] === 'SCL');
      const sda = Object.keys(assign).find(k => assign[k] === 'SDA');
      const ok = scl === '1' && sda === '0';
      out.className = 'hwemb-result ' + (ok ? 'ok' : 'bad');
      out.textContent = ok
        ? 'Decode succeeded. This assignment reads as I²C.'
        : 'Decode failed. Channel assignment is part of the decode. Swapped SCL and SDA does not read as I²C.';
    }
    const box = h('div', { class: 'hwemb-channels' });
    [0, 1, 2].forEach(ch => {
      const row = h('div', { class: 'hwemb-row' });
      V.select(row, 'Channel ' + ch, [['unused', 'unused'], ['SCL', 'SCL'], ['SDA', 'SDA']], v => { assign[ch] = v; }, 'unused');
      box.append(row);
    });
    const row = h('div', { class: 'hwemb-row' });
    V.button(row, 'Decode', decode, true);
    root.append(modelNote('Simplified model: one short capture, invented for the lab. Dragging is not required.'), trace, box, row, out);
    return root;
  };

  W.hwembbus = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Which bus is this?', a.about || 'Read the edges before you trust a decode. This is a simplified model, not the project file.');
    const trace = h('pre', { class: 'hwemb-trace', text: 'Teaching capture, invented for the lab.\nchannel 0: HHHHHHLLLLHHHHLLLLHHHH\nchannel 1: HHHHHHHHHHHHHHHHHHHHHH\nchannel 2: LLLLLLLLLLLLLLLLLLLLLL' });
    const out = resultBox('Choose UART, I²C or SPI.');
    function pick(choice) {
      const ok = choice === 'UART';
      out.className = 'hwemb-result ' + (ok ? 'ok' : 'bad');
      out.textContent = ok
        ? 'UART: one line idles high and shows start bits, and no line is a clock.'
        : choice + ' is the wrong bus. Three visible channels do not make SPI. I²C and SPI both have a clock.';
    }
    const row = h('div', { class: 'hwemb-row' });
    ['UART', 'I²C', 'SPI'].forEach(name => V.button(row, name, () => pick(name)));
    root.append(modelNote('Simplified model: this is not the project file. The lab does not ask for a baud rate.'), trace, row, out);
    return root;
  };
})();
