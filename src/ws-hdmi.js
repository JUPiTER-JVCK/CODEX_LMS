/* TV and HDMI labs and diagrams. Each lab owns its controls. Constructed dumps, not a measured television. */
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
  function gradeText(input, accept, miss, wrong) {
    const got = norm(input.value).replace(/ gbit\/s$/, '').replace(/ gbps$/, '').replace(/ mhz$/, '').replace(/ hz$/, '');
    if (!norm(input.value)) return miss.replace('Look', 'The box is empty. Look');
    if (accept.some(function (a) { return norm(a) === norm(input.value) || norm(a) === got; })) return '';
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
    return fig('The narrowest limit', 'The asked mode is 17.82 Gbit/s. High Speed stops at 10.2. The television clock of 300 MHz is 9.0 Gbit/s.', 'Source, cable and television limits', '0 0 760 210', function (svg) {
      panel(svg, 20, 36, 220, 120, 'a');
      label(svg, 130, 78, 'source asks', 'tp mid');
      label(svg, 130, 106, '17.82 Gbit/s', 'tp mid');
      panel(svg, 270, 36, 220, 120, 'b');
      label(svg, 380, 78, 'High Speed cable', 'tp mid');
      label(svg, 380, 106, '10.2 Gbit/s', 'tp mid');
      panel(svg, 520, 36, 220, 120, 'bad');
      label(svg, 630, 78, 'television', 'tp mid');
      label(svg, 630, 106, '9.0 Gbit/s', 'tp mid');
      label(svg, 20, 190, 'Both the cable and the television refuse 17.82. The lower limit is the television.', 'tx');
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
      ev.textContent = 'Asked mode: 4K60 at 8-bit 4:4:4\nTMDS rate: 17.82 Gbit/s\nVisible-pixel payload: 11.944 Gbit/s, not the cable rate\nCable: High Speed, up to 10.2 Gbit/s\nTelevision: maximum TMDS clock 300 MHz' + (converted ? '\n300 MHz × 30 bits = 9.0 Gbit/s' : '\nConvert the television clock before you compare.');
    }
    V.button(controls, 'Convert the television clock', function () { converted = true; draw(); });
    const narrow = [
      { v: 'cable', text: 'The cable', ok: false, msg: 'The cable stops at 10.2 Gbit/s. The television stops at 9.0 Gbit/s. Both refuse 17.82.' },
      { v: 'tv', text: 'The television', ok: true },
      { v: 'both', text: 'Both, because both refuse 17.82', ok: false, msg: 'Both refuse the mode. The narrowest limit is the lower one.' },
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
        { match: ['11.944', '11.94'], msg: 'The payload box is the visible pixels only. Look at the TMDS rate, which uses the totals and the encoding.' },
        { match: ['300', '300 gbit/s'], msg: 'The television box is a clock, not a cable rating. Multiply 300 MHz by 30 bits.' },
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
      if (kind === 'lcd') ev.textContent = 'LCD\nBacklight: ' + (backlight ? 'on' : 'off') + '\nPixel: ' + (black ? 'black, still depends on the backlight' : 'showing') + '\nAn LED shop name still means this backlight.';
      else ev.textContent = 'OLED\nBacklight: none\nPixel: ' + (black ? 'black, switched off' : 'emitting') + (backlightTried ? '\nSwitch the backlight: OLED has no backlight.' : '');
    }
    V.select(controls, 'Panel', [['lcd', 'LCD'], ['oled', 'OLED']], function (v) { kind = v; draw(); }, 'lcd');
    V.button(controls, 'Turn the pixel black', function () { black = true; draw(); });
    V.button(controls, 'Switch the backlight', function () { backlightTried = true; if (kind === 'lcd') backlight = !backlight; draw(); });
    const form = h('div', { class: 'wave-form' });
    const lcd = field(form, id, 'lcd-black', 'LCD black pixel', 'text');
    const oled = field(form, id, 'oled-black', 'OLED black pixel', 'text');
    const led = field(form, id, 'led-name', 'LED television', 'text');
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!seen.lcd || !seen.oled || !black) { setResult(out, 'Open both panel cards and turn a pixel black, then check.', 'bad'); return; }
      const msgs = [
        gradeText(lcd, ['backlight', 'needs the backlight', 'lcd', 'shutter', 'the shutter', 'lcd shutter'], 'The LCD box is the shutter. Look at the backlight card.', [
          { match: ['own light', 'emits', 'emissive'], msg: 'The LCD box is the shutter. Look at the backlight card.' },
        ]),
        gradeText(oled, ['switched off', 'off', 'oled', 'emissive'], 'The OLED box is the pixel that can be switched off. Look at the OLED card.', [
          { match: ['backlight', 'needs the backlight'], msg: 'The OLED box is the pixel that can be switched off. Look at the OLED card.' },
        ]),
        gradeText(led, ['lcd', 'backlight'], 'The panel box is the pixel, not the marketing name. Look at whether a backlight is still required.', [
          { match: ['oled', 'own light', 'emits'], msg: 'The panel box is the pixel, not the marketing name. Look at whether a backlight is still required.' },
        ]),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.map(function (m, i) { return [lcd, oled, led][i] && ![lcd, oled, led][i].value.trim() ? m : m; }).join(' '), 'bad');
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
        ? '4:4:4\nPixel clock: 594 MHz\nTMDS rate: 17.82 Gbit/s\nOrdinary list does not name VIC 97.'
        : '4:2:0\nPixel clock: 297 MHz\nTMDS rate: 8.91 Gbit/s\nYCbCr 4:2:0 video data block lists VIC 97.';
    }
    V.select(controls, 'Chroma', [['444', '4:4:4'], ['420', '4:2:0']], function (v) { chroma = v; draw(); }, '444');
    const form = h('div', { class: 'wave-form' });
    const clock = field(form, id, 'clock-420', 'Pixel clock for 4:2:0', 'text');
    const rate = field(form, id, 'rate-420', 'TMDS rate for 4:2:0', 'text');
    const vic = field(form, id, 'vic-97', 'Where VIC 97 is listed', 'text');
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!seen['444'] || !seen['420']) { setResult(out, 'Open both chroma cards, then check.', 'bad'); return; }
      const msgs = [
        gradeText(clock, ['297', '297 mhz'], 'The pixel-clock box is the rate after the CTA-861 half. Look at half of 594 MHz.', [
          { match: ['594', '594 mhz'], msg: 'The pixel-clock box is the rate after the CTA-861 half. Look at half of 594 MHz.' },
        ]),
        gradeText(rate, ['8.91', '8.91 gbit/s'], 'The rate box is the TMDS rate after the half. Look at 8.91.', [
          { match: ['11.944', '17.82'], msg: 'That box is the visible-pixel payload. Look at the TMDS rate.' },
        ]),
        gradeText(vic, ['4:2:0', '420', 'ycbcr 4:2:0', 'ycbcr 4:2:0 video data block', '4:2:0 video data block', 'the 4:2:0 video data block'], 'The list box is the block that names VIC 97. Look at the YCbCr 4:2:0 video data block, not the ordinary video data block.', [
          { match: ['4:4:4', '444', 'ordinary'], msg: 'The list box is the block that names VIC 97. Look at the YCbCr 4:2:0 video data block, not the ordinary video data block.' },
        ]),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, '4:2:0 uses 297 MHz and 8.91 Gbit/s. VIC 97 is listed only in the 4:2:0 block.', 'ok');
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
      const clock = hz === '60' ? '594000000' : '297000000';
      const rate = hz === '60' ? '17.82' : '8.91';
      ev.textContent = 'Visible frame: 3840 x 2160\nTotals: 4400 x 2250\nRefresh: ' + hz + ' Hz\nPixel clock: ' + clock + ' Hz\nTMDS rate: ' + rate + ' Gbit/s\nVisible-pixel payload: 11.944 Gbit/s, not the cable rate';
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
        gradeText(clock, ['594000000', '594 000 000', '594 mhz', '594'], 'The totals box is 4400 × 2250. Look at the blanking outside the visible frame.', [
          { match: ['497664000', '497664000 hz'], msg: 'The totals box is 4400 × 2250. Look at the blanking outside the visible frame.' },
        ]),
        gradeText(rate, ['17.82', '17.82 gbit/s'], 'The rate box is the TMDS rate. Look at the totals, then at 24-bit colour and 8b/10b encoding.', [
          { match: ['11.944', '11.94'], msg: 'The rate box is the TMDS rate. Look at the totals, then at 24-bit colour and 8b/10b encoding.' },
          { match: ['4k120', '35.64'], msg: 'The 120 Hz box is not a TMDS mode. Look at the sentence that TMDS stops at 18 Gbit/s.' },
        ]),
        gradeText(rate30, ['8.91', '8.91 gbit/s'], 'The 30 Hz box is the TMDS rate of the same totals. Look at the 30 Hz evidence.', [
          { match: ['17.82'], msg: 'The 30 Hz box is the TMDS rate of the same totals. Look at the 30 Hz evidence.' },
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
      ev.textContent = 'Mode: ' + mode + '\nRate: ' + modes[mode].label + '\nCable rating: ' + rates[cable] + ' Gbit/s\nFits: ' + (ok ? 'yes' : 'no');
    }
    V.select(controls, 'Mode', [['4k30', '4K30'], ['4k60', '4K60'], ['4k120', '4K120']], function (v) { mode = v; draw(); }, '4k30');
    V.select(controls, 'Cable', [['standard', 'Standard'], ['high', 'High Speed'], ['premium', 'Premium High Speed'], ['ultra', 'Ultra High Speed'], ['ultra96', 'Ultra96']], function (v) { cable = v; draw(); }, 'high');
    const form = h('div', { class: 'wave-form' });
    const need = field(form, id, 'cable-4k60', 'Lowest cable rating for 4K60', 'text');
    const version = field(form, id, 'version', 'Does HDMI 2.1 promise 4K120', 'text');
    const frl = field(form, id, 'frl-label', 'What 32.076 is', 'text');
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!fit || !refuse) { setResult(out, 'Try a cable that fits the mode and a cable that refuses it, then check.', 'bad'); return; }
      const msgs = [
        gradeText(need, ['premium high speed', 'premium high speed hdmi cable', 'premium'], 'The cable box is the lowest rating that fits. Look at the High Speed card, which stops at 10.2 Gbit/s.', [
          { match: ['high speed', 'any', 'every cable'], msg: 'The cable box is the lowest rating that fits. Look at the High Speed card, which stops at 10.2 Gbit/s.' },
          { match: ['ultra high speed', 'ultra', 'ultra96'], msg: 'Ultra High Speed also fits 4K60. The lowest rating that fits is Premium High Speed.' },
        ]),
        gradeText(version, ['no'], 'The version box is not a feature list. Look at the cable name and at the features the product lists.', [
          { match: ['yes', 'hdmi 2.1'], msg: 'The version box is not a feature list. Look at the cable name and at the features the product lists.' },
        ]),
        gradeText(frl, ['frl', 'frl figure', 'an frl figure'], 'The 4K120 box is an FRL figure. Look at the label on that rate.', [
          { match: ['tmds', 'tmds rate'], msg: 'The 4K120 box is an FRL figure. Look at the label on that rate.' },
        ]),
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
        ? ['Constructed dump, 256 bytes. Checksum bytes are at offset 127 and at the last byte.',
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
      const b = gradeText(base, ['0x36', '36', '36h'], 'The checksum box is the named block. Look at byte 127 for the base block, and at the last byte of the dump for the extension.', []);
      if (b) msgs.push(b);
      const e = gradeText(ext, ['0x77', '77', '77h'], 'The checksum box is the named block. Look at byte 127 for the base block, and at the last byte of the dump for the extension.', []);
      if (e) msgs.push(e);
      const t = gradeText(timing, ['3840x2160 at 30 hz', '3840x2160 30', '3840 x 2160 at 30', '4k30', '4k at 30', '4k at 30 hz', 'preferred 4k30'], 'The preferred timing box is the first detailed timing. Panel A prefers 4K30. Look at the chapter decode of the opened dump.', [
        { match: ['60', '4k60', '3840x2160 at 60 hz'], msg: 'The preferred timing box is panel A. Look at the project dump, not the comparison dump.' },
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
      ev.textContent = 'Range: 24-120 Hz\n' + (list ? 'Ordinary list: VIC 95, VIC 1, VIC 16\n4:2:0 list: VIC 97\nVIC 118: absent' : 'Open the video lists before you treat the range as a mode.');
    }
    V.button(controls, 'Read the video lists', function () { list = true; draw(); });
    const choice = [
      { v: 'hdr', text: 'Yes, because the HDR block names a transfer function', ok: false, msg: 'The HDR box is a transfer function. Look at the video lists for 4K120.' },
      { v: 'no', text: 'No. The range is not a mode list, and VIC 118 is absent', ok: true },
      { v: 'yes', text: 'Yes, because the range includes 120 Hz', ok: false, msg: 'The range box is not a mode list. Look for VIC 118 in the video data blocks.' },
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
      ev.textContent = 'Picture: ' + (picture ? 'sent' : 'not sent') + '\nCEC: ' + (cec ? 'on, optional commands' : 'off') + '\nReturn: ' + (ret || 'none') + '\nUltra cables are designed for eARC. A High Speed cable with Ethernet is not certified for eARC.';
    }
    V.button(controls, 'Send the picture', function () { picture = true; draw(); });
    V.button(controls, 'Turn CEC on or off', function () { cec = !cec; draw(); });
    V.select(controls, 'Return audio', [['', 'none'], ['arc', 'ARC'], ['earc', 'eARC']], function (v) { ret = v; if (v === 'arc') sawArc = true; if (v === 'earc') sawEarc = true; draw(); }, '');
    const form = h('div', { class: 'wave-form' });
    const cecIn = field(form, id, 'cec', 'Is CEC required', 'text');
    const earc = field(form, id, 'earc-cable', 'Cable certified for eARC', 'text');
    const same = field(form, id, 'arc-earc', 'Are ARC and eARC the same', 'text');
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!picture || !sawArc || !sawEarc) { setResult(out, 'Send the picture and choose both return modes, then check.', 'bad'); return; }
      const msgs = [
        gradeText(cecIn, ['optional', 'no'], 'The CEC box is optional. Look at the archived HDMI FAQ sentence.', [
          { match: ['yes', 'required'], msg: 'The CEC box is optional. Look at the archived HDMI FAQ sentence.' },
        ]),
        gradeText(earc, ['ultra', 'ultra high speed', 'ultra96'], 'The eARC box is the cable note. Look at which cables HDMI.org certifies for eARC.', [
          { match: ['any', 'high speed', 'any hdmi cable'], msg: 'The eARC box is the cable note. Look at which cables HDMI.org certifies for eARC.' },
        ]),
        gradeText(same, ['no', 'not backwards compatible', 'not backward compatible'], 'The return-audio box names two features. Look at the sentence that eARC is not defined to be backwards compatible with ARC.', [
          { match: ['yes', 'same'], msg: 'The return-audio box names two features. Look at the sentence that eARC is not defined to be backwards compatible with ARC.' },
        ]),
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
    const root = V.card(a.title || 'The FRL figure', a.about || 'Change the bit depth.');
    root.append(note('Simplified model. The formula leaves out blanking repeat count, FEC, FRL packet overhead, audio and metadata.'));
    let bits = '8';
    const seen = {};
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('FRL figure for the chosen bit depth');
    function draw() {
      seen[bits] = true;
      const fig = bits === '8' ? '32.076' : '40.095';
      ev.textContent = 'Pixel clock: 1188 MHz\nBits: ' + bits + '\nFRL figure: ' + fig + ' Gbit/s\nOmitted: blanking repeat count, FEC, packet overhead, audio, metadata';
    }
    V.select(controls, 'Bits', [['8', '8'], ['10', '10']], function (v) { bits = v; draw(); }, '8');
    const fit = [
      { v: 'tmds', text: 'A TMDS rate decides the fit', ok: false, msg: 'The rate box is an FRL figure. Look at 16/18 encoding, not 8b/10b.' },
      { v: 'no', text: 'The simple formula does not prove the fit', ok: true },
      { v: 'under', text: '40.095 is under 48, so it fits', ok: false, msg: 'The fit box is not decided by the simple formula. Look at the omitted list.' },
    ];
    const form = h('div', { class: 'wave-form' });
    const eight = field(form, id, 'frl-8', 'FRL figure at 8 bits', 'text');
    const ten = field(form, id, 'frl-10', 'FRL figure at 10 bits', 'text');
    const fitIn = field(form, id, 'fit', 'Does 40.095 prove the fit', 'choice', fit);
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!seen['8'] || !seen['10']) { setResult(out, 'Read the figure at 8 bits and at 10 bits, then check.', 'bad'); return; }
      const msgs = [
        gradeText(eight, ['32.076', '32.076 gbit/s'], 'The clock box is the 4K120 pixel clock. Look at 1188 MHz.', [
          { match: ['17.82', '8.91'], msg: 'The rate box is an FRL figure. Look at 16/18 encoding, not 8b/10b.' },
          { match: ['594'], msg: 'The clock box is the 4K120 pixel clock. Look at 1188 MHz.' },
        ]),
        gradeText(ten, ['40.095', '40.095 gbit/s'], 'The 10-bit box is the FRL figure. Look at the 10-bit evidence.', [
          { match: ['32.076'], msg: 'The 10-bit box is the FRL figure. Look at the 10-bit evidence.' },
        ]),
        gradeChoice(fitIn, fit, 'Does 40.095 prove the fit is empty. Choose an answer, then check again.'),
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
    const plus = field(form, id, 'input-signal-plus', 'Input Signal Plus', 'text');
    const miss = field(form, id, 'missing-mode', 'A missing 4K mode', 'choice', missing);
    const dump = field(form, id, 'dumps', 'Do the two dumps prove the setting', 'text');
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!opened) { setResult(out, 'Open the notes, then check.', 'bad'); return; }
      const msgs = [
        gradeText(plus, ['input setting', 'input signal plus'], 'The Input Signal Plus box is an input setting. Look at the Samsung connection note, which names one HDMI port.', [
          { match: ['cable', 'cable rating', 'panel'], msg: 'The Input Signal Plus box is an input setting. Look at the Samsung connection note, which names one HDMI port.' },
        ]),
        gradeChoice(miss, missing, 'A missing 4K mode is empty. Choose an answer, then check again.'),
        gradeText(dump, ['no'], 'The dump box is not a capture of that setting. Look at the note that the two dumps were not shown to be the same port.', [
          { match: ['yes'], msg: 'The dump box is not a capture of that setting. Look at the note that the two dumps were not shown to be the same port.' },
        ]),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'Input Signal Plus is an input setting. A missing mode can be the setting or the software. The dumps do not prove that setting.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };
})();
