/* TV, HDMI and DisplayPort labs and diagrams. Each lab owns its controls. Constructed dumps, not a measured television. */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;

  function norm(s) {
    return String(s || '').trim().toLowerCase().replace(/,/g, '').replace(/×/g, 'x').replace(/\s+/g, ' ');
  }
  function note(text) { return h('p', { class: 'wave-note', text: text }); }
  function resultBox() { return h('p', { class: 'wave-result', text: 'Use the controls, then check.', role: 'status' }); }
  function setResult(el, text, kind) { el.className = 'wave-result' + (kind ? ' ' + kind : ''); el.textContent = text; }
  function evidence(label) {
    const pre = h('pre', { class: 'wave-evidence', text: '' });
    pre.setAttribute('aria-label', label);
    return pre;
  }
  function field(form, labId, id, label, kind, options) {
    const row = h('div', { class: 'wave-row' });
    const lab = h('label', { text: label });
    lab.htmlFor = labId + '-' + id;
    row.append(lab);
    let input;
    if (kind === 'choice') {
      input = h('select', { id: labId + '-' + id });
      input.append(h('option', { value: '', text: 'Choose' }));
      options.forEach(function (opt) { input.append(h('option', { value: opt.v, text: opt.text })); });
    } else {
      input = h('input', { id: labId + '-' + id, type: 'text' });
      input.setAttribute('autocomplete', 'off');
    }
    row.append(input);
    form.append(row);
    return input;
  }
  function gradeChoice(input, options, empty) {
    const opt = options.find(function (o) { return o.v === input.value; });
    if (!opt) return empty;
    if (!opt.ok) return opt.msg;
    return '';
  }
  function decimalPlaces(text) {
    const m = String(text || '').trim().match(/^-?\d+\.(\d+)/);
    return m ? m[1].length : 0;
  }
  function roundedOk(got, accept) {
    const places = decimalPlaces(got);
    if (places < 1) return false;
    const n = Number(got);
    if (!isFinite(n)) return false;
    const factor = Math.pow(10, places);
    return accept.some(function (a) {
      const raw = String(a);
      if (raw.indexOf('.') < 0) return false;
      const exact = Number(raw.replace(/[^0-9.+-]/g, ''));
      if (!isFinite(exact)) return false;
      return Math.abs(Math.round(exact * factor) / factor - n) < 1e-9;
    });
  }
  function gradeText(input, accept, miss, wrong) {
    const got = norm(input.value).replace(/ gbit\/s$/, '').replace(/ gbps$/, '').replace(/ mhz$/, '').replace(/ hz$/, '');
    if (!norm(input.value)) return miss.replace('Look', 'The box is empty. Look');
    if (accept.some(function (a) { return norm(a) === norm(input.value) || norm(a) === got; })) return '';
    if (roundedOk(got, accept)) return '';
    const hit = (wrong || []).find(function (w) { return w.match.some(function (m) { return norm(m) === norm(input.value) || norm(m) === got; }); });
    return hit ? hit.msg : miss;
  }
  function fig(title, about, label, view, draw) {
    const root = V.card(title, about);
    const box = h('div', { class: 'wave-fig art' });
    box.setAttribute('role', 'img');
    box.setAttribute('aria-label', label);
    const svg = V.s('svg', { viewBox: view, width: '760', height: view.split(' ')[3] });
    draw(svg);
    box.append(svg);
    root.append(box);
    return root;
  }
  function add(svg, name, attrs) { svg.append(V.s(name, attrs)); }
  function label(svg, x, y, text, cls) { add(svg, 'text', { x: x, y: y, class: cls || 'tx', text: text }); }
  function panel(svg, x, y, w, hgt, cls) { add(svg, 'rect', { x: x, y: y, width: w, height: hgt, rx: 8, class: cls || 'panel' }); }

  W.hdmipath = function () {
    return fig('The narrowest limit', 'The source asks for 4K60. High Speed stops at 10.2 Gbit/s. The television clock is 300 MHz.', 'Source, cable and television limits', '0 0 760 210', function (svg) {
      panel(svg, 20, 36, 220, 120, 'a');
      label(svg, 130, 78, 'source asks', 'tp mid');
      label(svg, 130, 106, '4K60', 'tp mid');
      panel(svg, 270, 36, 220, 120, 'b');
      label(svg, 380, 78, 'High Speed cable', 'tp mid');
      label(svg, 380, 106, '10.2 Gbit/s', 'tp mid');
      panel(svg, 520, 36, 220, 120, 'bad');
      label(svg, 630, 78, 'television', 'tp mid');
      label(svg, 630, 106, '300 MHz', 'tp mid');
      label(svg, 20, 190, 'Work out each rate. The narrowest limit decides the mode.', 'tx');
    });
  };
  W.hdmitiming = function () {
    return fig('Visible frame, totals and the cable rate', '3840 by 2160 sits inside 4400 by 2250. The TMDS rate uses the totals. 11.944 Gbit/s is the payload only.', 'Visible frame inside the timing totals', '0 0 760 230', function (svg) {
      panel(svg, 40, 28, 420, 150, 'b');
      label(svg, 250, 52, 'totals 4400 x 2250', 'tp mid');
      panel(svg, 90, 68, 320, 90, 'a');
      label(svg, 250, 108, 'visible 3840 x 2160', 'tp mid');
      label(svg, 250, 136, 'blanking outside', 'tp mid');
      label(svg, 490, 70, 'pixel clock 594 MHz', 'tb');
      label(svg, 490, 100, 'TMDS 17.82 Gbit/s', 'tb');
      label(svg, 490, 130, 'payload 11.944', 'tx');
      label(svg, 490, 156, 'not the cable rate', 'tbad');
      label(svg, 40, 210, 'A clock from the visible size alone leaves the blanking out.', 'tx');
    });
  };
  W.hdmidumps = function () {
    return fig('Two constructed dumps', 'Panel A prefers 4K30 and lists VIC 97 only as 4:2:0. Panel B prefers 4K60 and lists VIC 118.', 'Panel A and panel B mode lists', '0 0 760 230', function (svg) {
      panel(svg, 24, 28, 340, 160, 'a');
      label(svg, 194, 58, 'panel A', 'tp mid');
      label(svg, 194, 86, 'preferred 4K30', 'tp mid');
      label(svg, 194, 114, 'VIC 97 only as 4:2:0', 'tp mid');
      label(svg, 194, 142, 'TMDS max 300 MHz', 'tp mid');
      label(svg, 194, 170, 'no VIC 118', 'tp mid');
      panel(svg, 396, 28, 340, 160, 'ok');
      label(svg, 566, 58, 'panel B', 'tp mid');
      label(svg, 566, 86, 'preferred 4K60', 'tp mid');
      label(svg, 566, 114, 'lists VIC 118', 'tp mid');
      label(svg, 566, 142, 'Forum block present', 'tp mid');
      label(svg, 24, 214, 'The dumps are not two ports of one television.', 'tx');
    });
  };

  W.hdmilimit = function (args) {
    const a = args || {};
    const id = a.id || 'lab-hdmi-limit';
    const root = V.card(a.title || 'Which limit is the narrowest', a.about || 'Compare the limits.');
    root.append(note('Simplified model. The cards are teaching limits. No cable or television was measured.'));
    let converted = false;
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Source, cable and television limits');
    function draw() {
      ev.textContent = 'Asked mode: 4K60 at 8-bit 4:4:4\nTotals: 4400 x 2250\nRefresh: 60 Hz\nBits: 8-bit, then 8b/10b\nCable: High Speed, up to 10.2 Gbit/s\nTelevision: maximum TMDS clock 300 MHz' + (converted ? '\nWork out the television rate from 300 MHz and 30 bits.' : '\nConvert the television clock before you compare.');
    }
    V.button(controls, 'Convert the television clock', function () { converted = true; draw(); });
    const narrow = [
      { v: 'cable', text: 'The cable', ok: false, msg: 'The cable is not the lowest limit here. Convert the television clock, then compare the three limits.' },
      { v: 'tv', text: 'The television', ok: true },
      { v: 'both', text: 'Both, because both refuse the mode', ok: false, msg: 'Both limits can refuse the mode. The narrowest limit is the lower of the two.' },
    ];
    const form = h('div', { class: 'wave-form' });
    const narrowIn = field(form, id, 'narrowest', 'Narrowest limit', 'choice', narrow);
    const rateIn = field(form, id, 'television-rate', 'Television limit', 'text');
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!converted) { setResult(out, 'Convert the television clock, then check.', 'bad'); return; }
      const msgs = [gradeChoice(narrowIn, narrow, 'The narrowest limit is empty. Choose an answer, then check again.')];
      const rate = gradeText(rateIn, ['9.0', '9', '9.0 gbit/s', '9 gbit/s'], 'The television box is a clock, not a cable rating. Multiply 300 MHz by 30 bits.', [
        { match: ['11.944', '11.94'], msg: 'That figure counts the visible pixels only. The television limit uses the clock and the encoding.' },
        { match: ['300', '300 gbit/s'], msg: '300 MHz is a clock, not a rate in Gbit/s. Multiply the clock by 30 bits.' },
      ]);
      if (rate) msgs.push(rateIn.value.trim() ? rate : 'The television limit box is empty. Convert the clock.');
      const bad = msgs.filter(Boolean);
      if (bad.length) setResult(out, bad.join(' '), 'bad');
      else setResult(out, 'The television is the narrowest limit. 300 MHz times 30 bits is 9.0 Gbit/s.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.hdmipanel = function (args) {
    const a = args || {};
    const id = a.id || 'lab-hdmi-panel';
    const root = V.card(a.title || 'LCD or OLED', a.about || 'Turn a pixel black.');
    root.append(note('Simplified model. The cards show how the picture is lit. They are not a measured panel.'));
    let kind = 'lcd', black = false, backlight = true, backlightTried = false;
    const seen = {};
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Panel card');
    function draw() {
      seen[kind] = true;
      if (kind === 'lcd') ev.textContent = 'LCD\nBacklight: ' + (backlight ? 'on' : 'off') + '\nPixel: ' + (black ? 'black' : 'showing') + '\nShop name on this card: LED';
      else ev.textContent = 'OLED\nBacklight: none\nPixel: ' + (black ? 'black' : 'showing') + (backlightTried ? '\nSwitch the backlight: this card has no backlight control.' : '');
    }
    V.select(controls, 'Panel', [['lcd', 'LCD'], ['oled', 'OLED']], function (v) { kind = v; draw(); }, 'lcd');
    V.button(controls, 'Turn the pixel black', function () { black = true; draw(); });
    V.button(controls, 'Switch the backlight', function () { backlightTried = true; if (kind === 'lcd') backlight = !backlight; draw(); });
    const lcdOpts = [
      { v: 'own', text: 'The pixel makes its own light', ok: false, msg: 'That choice says the LCD pixel makes the light. Look at the backlight on the LCD card.' },
      { v: 'backlight', text: 'The pixel still needs the backlight', ok: true },
      { v: 'off', text: 'The pixel is switched off and needs no backlight', ok: false, msg: 'That choice treats the LCD pixel as if it could be switched off. Look at the LCD card.' },
    ];
    const oledOpts = [
      { v: 'backlight', text: 'A backlight is still required', ok: false, msg: 'That choice treats the OLED pixel as if a backlight were still required. Look at the OLED card.' },
      { v: 'same', text: 'The pixel works the same way as an LCD pixel', ok: false, msg: 'That choice treats the two panels as the same. Look at whether the OLED card lists a backlight.' },
      { v: 'off', text: 'The pixel can be switched off', ok: true },
    ];
    const ledOpts = [
      { v: 'lcd', text: 'An LCD set with a backlight', ok: true },
      { v: 'oled', text: 'An OLED set', ok: false, msg: 'LED on this card is a shop name. Look at whether a backlight is still listed.' },
      { v: 'lamps', text: 'A grid of lamps with no backlight', ok: false, msg: 'That choice treats the shop name as a different kind of panel. Look at the LED card.' },
    ];
    const form = h('div', { class: 'wave-form' });
    const lcd = field(form, id, 'lcd-black', 'LCD black pixel', 'choice', lcdOpts);
    const oled = field(form, id, 'oled-black', 'OLED black pixel', 'choice', oledOpts);
    const led = field(form, id, 'led-name', 'LED television', 'choice', ledOpts);
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!seen.lcd || !seen.oled || !black) { setResult(out, 'Open both panel cards and turn a pixel black, then check.', 'bad'); return; }
      const msgs = [
        gradeChoice(lcd, lcdOpts, 'The LCD black pixel is empty. Choose an answer, then check again.'),
        gradeChoice(oled, oledOpts, 'The OLED black pixel is empty. Choose an answer, then check again.'),
        gradeChoice(led, ledOpts, 'The LED television is empty. Choose an answer, then check again.'),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'An LCD black pixel still needs the backlight. An OLED black pixel can be switched off.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.hdmichroma = function (args) {
    const a = args || {};
    const id = a.id || 'lab-hdmi-chroma';
    const root = V.card(a.title || 'Chroma changes the rate', a.about || 'Compare 4:4:4 with 4:2:0.');
    root.append(note('Simplified model. The rates stay at 8-bit colour.'));
    let chroma = '444';
    const seen = {};
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Chroma, pixel clock and TMDS rate');
    function draw() {
      seen[chroma] = true;
      ev.textContent = chroma === '444'
        ? '4:4:4\nFull-sample pixel clock: 594 MHz\nWork out the TMDS rate from this clock.'
        : '4:2:0\nFull-sample pixel clock: 594 MHz\nCTA-861 halves the pixel rate for 4:2:0.';
    }
    V.select(controls, 'Chroma', [['444', '4:4:4'], ['420', '4:2:0']], function (v) { chroma = v; draw(); }, '444');
    const form = h('div', { class: 'wave-form' });
    const clock = field(form, id, 'clock-420', 'Pixel clock for 4:2:0', 'text');
    const rate = field(form, id, 'rate-420', 'TMDS rate for 4:2:0', 'text');
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!seen['444'] || !seen['420']) { setResult(out, 'Open both chroma cards, then check.', 'bad'); return; }
      const msgs = [
        gradeText(clock, ['297', '297 mhz'], 'The pixel-clock box is the clock after the CTA-861 half. Look at half of 594 MHz.', [
          { match: ['594', '594 mhz'], msg: '594 MHz is the full-sample clock. Look at half of that clock for 4:2:0.' },
        ]),
        gradeText(rate, ['8.91', '8.91 gbit/s'], 'The rate box is the TMDS rate after the half. Work it out from the halved clock.', [
          { match: ['11.944', '17.82'], msg: 'That figure is not the 4:2:0 TMDS rate. Use the halved clock and the encoding.' },
        ]),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, '4:2:0 uses 297 MHz and 8.91 Gbit/s.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.hdmirate = function (args) {
    const a = args || {};
    const id = a.id || 'lab-hdmi-rate';
    const root = V.card(a.title || 'Why 4K60 needs 18 Gbit/s', a.about || 'Change the refresh.');
    root.append(note('Simplified model. The totals are 4400 by 2250. The payload stays labelled as the visible pixels.'));
    let hz = '60';
    const seen = {};
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Refresh, pixel clock and TMDS rate');
    function draw() {
      seen[hz] = true;
      ev.textContent = 'Visible frame: 3840 x 2160\nTotals: 4400 x 2250\nRefresh: ' + hz + ' Hz\nColour: 8-bit 4:4:4\nWork out the pixel clock and the TMDS rate from the totals and the refresh.';
    }
    V.select(controls, 'Refresh', [['60', '60 Hz'], ['30', '30 Hz']], function (v) { hz = v; draw(); }, '60');
    const form = h('div', { class: 'wave-form' });
    const clock = field(form, id, 'clock-60', 'Pixel clock at 60 Hz', 'text');
    const rate = field(form, id, 'rate-60', 'TMDS rate at 60 Hz', 'text');
    const rate30 = field(form, id, 'rate-30', 'TMDS rate at 30 Hz', 'text');
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!seen['60'] || !seen['30']) { setResult(out, 'Read the evidence at 60 Hz and at 30 Hz, then check.', 'bad'); return; }
      const msgs = [
        gradeText(clock, ['594000000', '594 000 000', '594 mhz', '594'], 'The clock box does not use the totals. Multiply 4400 by 2250, then by 60.', [
          { match: ['497664000', '497664000 hz'], msg: 'That clock uses the visible frame. The totals include the blanking.' },
        ]),
        gradeText(rate, ['17.82', '17.82 gbit/s'], 'The rate box is not the TMDS rate. Use the totals, 24-bit colour and 8b/10b encoding.', [
          { match: ['11.944', '11.94'], msg: 'That figure counts the visible pixels only. The TMDS rate uses the totals and the encoding.' },
          { match: ['4k120', '35.64'], msg: 'This box asks for the 60 Hz TMDS rate. Look at the sentence that TMDS stops at 18 Gbit/s.' },
        ]),
        gradeText(rate30, ['8.91', '8.91 gbit/s'], 'The 30 Hz box is not the TMDS rate of the same totals. Use the 30 Hz refresh.', [
          { match: ['17.82'], msg: '17.82 is the 60 Hz rate. This box asks for the same totals at 30 Hz.' },
        ]),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, '4K60 is 594000000 Hz and 17.82 Gbit/s. The same totals at 30 Hz give 8.91 Gbit/s.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.hdmicable = function (args) {
    const a = args || {};
    const id = a.id || 'lab-hdmi-cable';
    const root = V.card(a.title || 'Read the cable name', a.about || 'Match a cable rating to a mode.');
    root.append(note('Simplified model. The cable name is the rating. A version number is not a feature list.'));
    let mode = '4k30', cable = 'high';
    const seenFit = false;
    let fit = false, refuse = false;
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Mode, rate and cable rating');
    const rates = { high: 10.2, premium: 18, ultra: 48, ultra96: 96, standard: 4.95 };
    const modes = { '4k30': { rate: 8.91, label: 'TMDS 8.91 Gbit/s' }, '4k60': { rate: 17.82, label: 'TMDS 17.82 Gbit/s' }, '4k120': { rate: 32.076, label: 'FRL figure 32.076 Gbit/s, not a TMDS rate' } };
    function draw() {
      const need = modes[mode].rate;
      const ok = rates[cable] >= need;
      if (ok) fit = true; else refuse = true;
      ev.textContent = 'Mode: ' + mode + '\nCable: ' + cable + '\nCable rating: ' + rates[cable] + ' Gbit/s\nCompare the mode rate from the timing section with this cable rating.';
    }
    V.select(controls, 'Mode', [['4k30', '4K30'], ['4k60', '4K60'], ['4k120', '4K120']], function (v) { mode = v; draw(); }, '4k30');
    V.select(controls, 'Cable', [['standard', 'Standard'], ['high', 'High Speed'], ['premium', 'Premium High Speed'], ['ultra', 'Ultra High Speed'], ['ultra96', 'Ultra96']], function (v) { cable = v; draw(); }, 'high');
    const form = h('div', { class: 'wave-form' });
    const versionOpts = [
      { v: 'yes', text: 'Yes. HDMI 2.1 promises 4K120', ok: false, msg: 'A version number does not promise every feature. Look at the cable name and at the features the product lists.' },
      { v: 'no', text: 'No. A version number is not a feature list', ok: true },
      { v: 'ultra', text: 'Yes, if the cable is marked Ultra High Speed', ok: false, msg: 'That choice reads a cable name as a version promise. Look at what a version number does not list.' },
    ];
    const frlOpts = [
      { v: 'frl', text: 'An FRL figure', ok: true },
      { v: 'tmds', text: 'A TMDS rate', ok: false, msg: 'TMDS stops at 18 Gbit/s. Look at which signalling the timing section uses above that limit.' },
      { v: 'payload', text: 'The visible-pixel payload', ok: false, msg: 'That choice names the visible pixels. Look at which figure the timing section uses for 4K120.' },
    ];
    const need = field(form, id, 'cable-4k60', 'Lowest cable rating for 4K60', 'text');
    const version = field(form, id, 'version', 'Does HDMI 2.1 promise 4K120', 'choice', versionOpts);
    const frl = field(form, id, 'frl-label', 'What 32.076 is', 'choice', frlOpts);
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!fit || !refuse) { setResult(out, 'Try a cable that fits the mode and a cable that refuses it, then check.', 'bad'); return; }
      const msgs = [
        gradeText(need, ['premium high speed', 'premium high speed hdmi cable', 'premium'], 'That cable is not the lowest rating that fits 4K60. Compare the 4K60 rate with each cable rating.', [
          { match: ['high speed', 'any', 'every cable'], msg: 'High Speed stops at 10.2 Gbit/s. Compare that rating with the 4K60 rate.' },
          { match: ['ultra high speed', 'ultra', 'ultra96'], msg: 'That cable fits, but it is not the lowest rating that fits. Look at the next rating down.' },
        ]),
        gradeChoice(version, versionOpts, 'Does HDMI 2.1 promise 4K120 is empty. Choose an answer, then check again.'),
        gradeChoice(frl, frlOpts, 'What 32.076 is is empty. Choose an answer, then check again.'),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, '4K60 at 17.82 needs Premium High Speed. 4K120 is an FRL figure. A version number is not a feature list.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.hdmiedid = function (args) {
    const a = args || {};
    const id = a.id || 'lab-hdmi-edid';
    const root = V.card(a.title || 'Decode the constructed dump', a.about || 'Read the bytes, then check the meaning.');
    root.append(note('Simplified model of the constructed project dump. The maker is invented. Decoded field values stay hidden until Check.'));
    let opened = false;
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Constructed EDID bytes');
    function draw() {
      ev.textContent = opened
        ? ['Constructed dump, 256 bytes. A checksum is the last byte of each 128-byte block: byte 127, counting from 0, and the last byte of the dump.',
          '00 FF FF FF FF FF FF 00 6B 11 01 00 00 00 00 00',
          '01 24 01 03 80 3C 22 78 0E EE 91 A3 54 4C 99 26',
          '0F 50 54 20 00 00 01 01 01 01 01 01 01 01 01 01',
          '01 01 01 01 01 01 04 74 00 30 F2 70 5A 80 B0 58',
          '8A 00 58 54 21 00 00 1E 00 00 00 FD 00 18 78 0F',
          '8C 1E 00 0A 20 20 20 20 20 20 00 00 00 FC 00 5A',
          '58 51 20 50 41 4E 45 4C 20 41 0A 20 00 00 00 FE',
          '00 63 6F 6E 73 74 72 75 63 74 65 64 0A 20 01 36',
          '02 03 1A 81 43 5F 01 10 67 03 0C 00 10 00 00 3C',
          'E2 0E 61 E3 06 0D 01 E2 00 4A 00 00 00 00 00 00',
          '00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00',
          '00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00',
          '00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00',
          '00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00',
          '00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00',
          '00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 77',
          'Decoded names stay hidden until Check.'].join('\n')
        : 'The dump is closed. Open it to read the bytes.';
    }
    V.button(controls, 'Open the dump', function () { opened = true; draw(); });
    const zero = [
      { v: 'sum', text: 'The sum of all 128 bytes is 0 modulo 256', ok: true },
      { v: 'omit', text: 'The checksum equals the sum of the other 127 bytes', ok: false, msg: 'The sum box is the sum of all 128 bytes, including the checksum byte.' },
      { v: 'mode', text: 'A zero remainder means the dump supports 4K120', ok: false, msg: 'The remainder checks the bytes. It does not list a mode.' },
    ];
    const form = h('div', { class: 'wave-form' });
    const zeroIn = field(form, id, 'zero-remainder', 'A zero remainder', 'choice', zero);
    const base = field(form, id, 'base-checksum', 'Base checksum', 'text');
    const ext = field(form, id, 'extension-checksum', 'Extension checksum', 'text');
    const timing = field(form, id, 'preferred', 'Preferred timing', 'text');
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!opened) { setResult(out, 'Open the dump, then check.', 'bad'); return; }
      const msgs = [gradeChoice(zeroIn, zero, 'A zero remainder is empty. Choose an answer, then check again.')];
      const b = gradeText(base, ['0x36', '36', '36h'], 'That checksum does not match the block named on the label. Read the last byte of that block.', []);
      if (b) msgs.push(b);
      const e = gradeText(ext, ['0x77', '77', '77h'], 'That checksum does not match the block named on the label. Read the last byte of that block.', []);
      if (e) msgs.push(e);
      const t = gradeText(timing, ['3840x2160 at 30 hz', '3840x2160 30', '3840 x 2160 at 30', '4k30', '4k at 30', '4k at 30 hz', 'preferred 4k30'], 'The preferred timing box is the first detailed timing. Look at the opened dump.', [
        { match: ['60', '4k60', '3840x2160 at 60 hz'], msg: 'That timing is not the preferred timing on the opened dump. Look at the first detailed timing.' },
      ]);
      if (t) msgs.push(t);
      const bad = msgs.filter(Boolean);
      if (bad.length) setResult(out, bad.join(' '), 'bad');
      else setResult(out, 'The remainder checks all 128 bytes. Panel A checksums are 0x36 and 0x77. The preferred timing is 3840x2160 at 30 Hz. VIC 97 is only in the 4:2:0 block. VIC 118 is absent.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.hdmirange = function (args) {
    const a = args || {};
    const id = a.id || 'lab-hdmi-range';
    const root = V.card(a.title || 'The range is not a mode list', a.about || 'Compare the range with the video lists.');
    root.append(note('Simplified model. The range and the video lists come from the constructed project dump.'));
    let list = false;
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Range and video lists');
    function draw() {
      ev.textContent = 'Range: 24-120 Hz\n' + (list ? 'Ordinary list: VIC 95, VIC 1, VIC 16\n4:2:0 list: VIC 97' : 'Open the video lists before you treat the range as a mode.');
    }
    V.button(controls, 'Read the video lists', function () { list = true; draw(); });
    const choice = [
      { v: 'hdr', text: 'Yes, because the HDR block names a transfer function', ok: false, msg: 'That choice reads the HDR block. Look at the video lists.' },
      { v: 'no', text: 'No. The range is not a mode list, and VIC 118 is absent', ok: true },
      { v: 'yes', text: 'Yes, because the range includes 120 Hz', ok: false, msg: 'That choice treats the range as a list of modes. Look at the video data blocks.' },
    ];
    const form = h('div', { class: 'wave-form' });
    const pick = field(form, id, 'means-4k120', 'Does 24-120 Hz mean 4K120', 'choice', choice);
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!list) { setResult(out, 'Read the video lists, then check.', 'bad'); return; }
      const msg = gradeChoice(pick, choice, 'Does 24-120 Hz mean 4K120 is empty. Choose an answer, then check again.');
      if (msg) setResult(out, msg, 'bad');
      else setResult(out, 'The range is not a mode list. VIC 118 is absent.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.hdmireturn = function (args) {
    const a = args || {};
    const id = a.id || 'lab-hdmi-return';
    const root = V.card(a.title || 'Picture, control and return audio', a.about || 'Send the picture, then try the return path.');
    root.append(note('Simplified model. One cable can carry the picture, optional CEC commands, and return audio.'));
    let picture = false, cec = false, ret = '', sawArc = false, sawEarc = false;
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Picture, CEC and return audio');
    function draw() {
      ev.textContent = 'Picture: ' + (picture ? 'sent' : 'not sent') + '\nCEC: ' + (cec ? 'on' : 'off') + '\nReturn: ' + (ret || 'none');
    }
    V.button(controls, 'Send the picture', function () { picture = true; draw(); });
    V.button(controls, 'Turn CEC on or off', function () { cec = !cec; draw(); });
    V.select(controls, 'Return audio', [['', 'none'], ['arc', 'ARC'], ['earc', 'eARC']], function (v) { ret = v; if (v === 'arc') sawArc = true; if (v === 'earc') sawEarc = true; draw(); }, '');
    const form = h('div', { class: 'wave-form' });
    const cecOpts = [
      { v: 'required', text: 'Yes. Every device must support CEC', ok: false, msg: 'That choice treats CEC as required. Look at the sentence about whether every device must support it.' },
      { v: 'oled', text: 'Only on an OLED television', ok: false, msg: 'That choice ties CEC to the panel. Look at the sentence about CEC.' },
      { v: 'optional', text: 'No. CEC is optional', ok: true },
    ];
    const earcOpts = [
      { v: 'any', text: 'Any HDMI cable', ok: false, msg: 'That choice names any cable. Look at which cables the chapter certifies for eARC.' },
      { v: 'ultra', text: 'Ultra High Speed or Ultra96', ok: true },
      { v: 'high', text: 'High Speed with Ethernet', ok: false, msg: 'A High Speed cable is not certified for eARC. Look at which cables the chapter names.' },
    ];
    const sameOpts = [
      { v: 'no', text: 'No. They are not the same', ok: true },
      { v: 'yes', text: 'Yes. They are the same feature', ok: false, msg: 'That choice treats the two return paths as one feature. Look at the sentence that compares them.' },
      { v: 'cable', text: 'Yes, on every cable', ok: false, msg: 'That choice says every cable carries both. Look at the sentence that compares the two.' },
    ];
    const cecIn = field(form, id, 'cec', 'Is CEC required', 'choice', cecOpts);
    const earc = field(form, id, 'earc-cable', 'Cable certified for eARC', 'choice', earcOpts);
    const same = field(form, id, 'arc-earc', 'Are ARC and eARC the same', 'choice', sameOpts);
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!picture || !sawArc || !sawEarc) { setResult(out, 'Send the picture and choose both return modes, then check.', 'bad'); return; }
      const msgs = [
        gradeChoice(cecIn, cecOpts, 'Is CEC required is empty. Choose an answer, then check again.'),
        gradeChoice(earc, earcOpts, 'Cable certified for eARC is empty. Choose an answer, then check again.'),
        gradeChoice(same, sameOpts, 'Are ARC and eARC the same is empty. Choose an answer, then check again.'),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'CEC is optional. eARC is not ARC, and a High Speed cable with Ethernet is not certified for eARC.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.hdmifrl = function (args) {
    const a = args || {};
    const id = a.id || 'lab-hdmi-frl';
    const root = V.card(a.title || 'The FRL figure', a.about || 'Change 8 bits to 10 bits.');
    root.append(note('Simplified model. The formula leaves out blanking repeat count, FEC, FRL packet overhead, audio and metadata.'));
    let bits = '8';
    const seen = {};
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('FRL figure for the chosen bit depth');
    function draw() {
      seen[bits] = true;
      ev.textContent = 'Pixel clock: 1188 MHz\nBits: ' + bits + '\nFormula: pixel clock in MHz × bits × 3 × 18/16, divided by 1000\nOmitted: blanking repeat count, FEC, packet overhead, audio, metadata';
    }
    V.select(controls, 'Bits', [['8', '8'], ['10', '10']], function (v) { bits = v; draw(); }, '8');
    const fit = [
      { v: 'tmds', text: 'A TMDS rate decides the fit', ok: false, msg: 'That choice uses a TMDS rate. Look at which encoding the figure on this card uses.' },
      { v: 'no', text: 'The simple formula does not prove the fit', ok: true },
      { v: 'under', text: 'The 10-bit figure is under 48, so it fits', ok: false, msg: 'That choice treats the simple figure as proof of a fit. Look at what the formula leaves out.' },
    ];
    const form = h('div', { class: 'wave-form' });
    const eight = field(form, id, 'frl-8', 'FRL figure at 8 bits', 'text');
    const ten = field(form, id, 'frl-10', 'FRL figure at 10 bits', 'text');
    const fitIn = field(form, id, 'fit', 'Does the 10-bit figure prove the fit', 'choice', fit);
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!seen['8'] || !seen['10']) { setResult(out, 'Read the figure at 8 bits and at 10 bits, then check.', 'bad'); return; }
      const msgs = [
        gradeText(eight, ['32.076', '32.076 gbit/s'], 'The 8-bit box is not the FRL figure. Use the formula on the card, with 8 bits.', [
          { match: ['17.82', '8.91'], msg: 'That figure is a TMDS rate. The FRL formula uses 18/16, not 8b/10b.' },
          { match: ['594'], msg: '594 MHz is the 4K60 clock. This card uses the 4K120 pixel clock.' },
        ]),
        gradeText(ten, ['40.095', '40.095 gbit/s'], 'The 10-bit box is not the FRL figure. Use the same formula with 10 bits.', [
          { match: ['32.076'], msg: '32.076 is the 8-bit figure. This box asks for the 10-bit figure.' },
        ]),
        gradeChoice(fitIn, fit, 'Does the 10-bit figure prove the fit is empty. Choose an answer, then check again.'),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'The FRL figures are 32.076 and 40.095. The simple formula does not prove the fit.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.hdmisettings = function (args) {
    const a = args || {};
    const id = a.id || 'lab-hdmi-settings';
    const root = V.card(a.title || 'Software, picture mode and the input setting', a.about || 'Read the four notes.');
    root.append(note('Simplified model. The notes are support notes, not a live television menu.'));
    let opened = false;
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Four support notes');
    function draw() {
      ev.textContent = opened
        ? 'Software update: the television software can change.\nGame Mode: a processing choice.\nPicture Mode: a picture setting.\nInput Signal Plus: turned on for one HDMI port.'
        : 'The notes are closed.';
    }
    V.button(controls, 'Open the notes', function () { opened = true; draw(); });
    const missing = [
      { v: 'panel', text: 'The panel type', ok: false, msg: 'Look at the four notes before you name the panel.' },
      { v: 'setting', text: 'The input setting or the television software', ok: true },
      { v: 'cable', text: 'The cable rating', ok: false, msg: 'The notes name a software update, Game Mode, Picture Mode and Input Signal Plus. They do not name the cable.' },
    ];
    const form = h('div', { class: 'wave-form' });
    const plusOpts = [
      { v: 'setting', text: 'An input setting', ok: true },
      { v: 'cable', text: 'A cable rating', ok: false, msg: 'The Samsung note does not name the cable. Look at what Input Signal Plus is turned on for.' },
      { v: 'panel', text: 'The panel type', ok: false, msg: 'The Samsung note does not name the panel. Look at what Input Signal Plus is turned on for.' },
    ];
    const dumpOpts = [
      { v: 'yes', text: 'Yes. The two dumps show the setting', ok: false, msg: 'The two dumps were not shown to be the same port. Look at the note under the dumps.' },
      { v: 'no', text: 'No. The dumps do not prove that setting', ok: true },
      { v: 'plus', text: 'Yes, if Input Signal Plus is on', ok: false, msg: 'That choice uses a setting the dumps do not record. Look at the note under the dumps.' },
    ];
    const plus = field(form, id, 'input-signal-plus', 'Input Signal Plus', 'choice', plusOpts);
    const miss = field(form, id, 'missing-mode', 'A missing 4K mode', 'choice', missing);
    const dump = field(form, id, 'dumps', 'Do the two dumps prove the setting', 'choice', dumpOpts);
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!opened) { setResult(out, 'Open the notes, then check.', 'bad'); return; }
      const msgs = [
        gradeChoice(plus, plusOpts, 'Input Signal Plus is empty. Choose an answer, then check again.'),
        gradeChoice(miss, missing, 'A missing 4K mode is empty. Choose an answer, then check again.'),
        gradeChoice(dump, dumpOpts, 'Do the two dumps prove the setting is empty. Choose an answer, then check again.'),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'Input Signal Plus is an input setting. A missing mode can be the setting or the software. The dumps do not prove that setting.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.hdmidplink = function (args) {
    const a = args || {};
    const id = a.id || 'lab-hdmi-dp-link';
    const root = V.card(a.title || 'Which lanes carry this picture?', a.about || 'Compare what the mode needs with what the lanes carry.');
    root.append(note('Simplified model. The clocks are those of the timing section. Sound and other packets are left out. No link was measured.'));
    const clocks = { '4K30': 297, '4K60': 594, '4K120': 1188 };
    const rates = { HBR: 2.7, HBR2: 5.4, HBR3: 8.1, UHBR10: 10 };
    let mode = '4K30', bits = '8', lanes = '1', rate = 'HBR';
    const touched = new Set();
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('What the mode needs and what the lanes carry');
    function draw() {
      const clock = clocks[mode], bpp = 3 * bits, wide = rate === 'UHBR10', share = wide ? 0.967 : 0.8;
      ev.textContent = [
        'Pixel clock: ' + clock + ' MHz',
        'Bits per pixel: 3 x ' + bits + ' = ' + bpp,
        'Needed: ' + clock + ' MHz x ' + bpp + ' bits = ' + (clock * bpp / 1000).toFixed(3) + ' Gbit/s',
        'Lanes: ' + lanes + ' at ' + rates[rate] + ' Gbit/s',
        'Coding: ' + (wide ? '128b/132b with error correction, 96.7% is data' : '8b/10b, 80% is data'),
        'Carried: ' + lanes + ' x ' + rates[rate] + ' x ' + share + ' = ' + (lanes * rates[rate] * share).toFixed(2) + ' Gbit/s',
      ].join('\n');
    }
    function control(name, options, set, value) {
      V.select(controls, name, options, function (v) { set(v); touched.add(name); draw(); }, value);
    }
    control('Mode', Object.keys(clocks), function (v) { mode = v; }, mode);
    control('Bits per colour', ['8', '10'], function (v) { bits = v; }, bits);
    control('Lanes', ['1', '2', '4'], function (v) { lanes = v; }, lanes);
    control('Rate', Object.keys(rates), function (v) { rate = v; }, rate);
    const links = [
      { v: 'two3', text: 'Two lanes of HBR3', ok: false, msg: 'Halving the lanes halves what is carried. Compare that with 594 × 36.' },
      { v: 'four2', text: 'Four lanes of HBR2', ok: false, msg: 'Set four lanes of HBR2 and read what they carry. Then work out three colours of 12 bits.' },
      { v: 'four3', text: 'Four lanes of HBR3', ok: true },
      { v: 'two10', text: 'Two lanes of UHBR10', ok: false, msg: 'The smaller coding loss helps, but not enough. Work out both figures.' },
    ];
    const ask = note('A monitor asks for 4K60 at 12 bits per colour, with full colour samples and the clock used here. Which link carries it uncompressed? The controls do not offer 12 bits: work that part out.');
    ask.id = id + '-question';
    const form = h('div', { class: 'wave-form' });
    const link = field(form, id, 'link', 'Link that carries it', 'choice', links);
    link.setAttribute('aria-describedby', ask.id);
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (touched.size < 2) { setResult(out, 'Change two controls and read the sums, then check.', 'bad'); return; }
      const msg = gradeChoice(link, links, 'The link is empty. Choose an answer, then check again.');
      if (msg) setResult(out, msg, 'bad');
      else setResult(out, 'Right. 594 MHz × 36 bits is 21.384 Gbit/s, and four lanes of HBR3 carry 25.92.', 'ok');
    }, true);
    root.append(controls, ev, ask, form, row, out);
    draw();
    return root;
  };
})();
