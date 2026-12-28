/* Labs of the chapter `screens`: seven still models. Native controls, nothing moves by itself, and a held key counts once. */
(function () {
  'use strict';
  const { h } = window.__core, V = window.__viz, W = window.__widgets;
  const TURN = 2 * Math.PI, MODEL = 'Simplified model, not a measured panel.';
  const num = (v, digits) => v.toLocaleString('en-GB', { minimumFractionDigits: digits || 0, maximumFractionDigits: digits || 0 });
  const size = (w, t) => num(w) + ' × ' + num(t);
  const some = (n, word) => num(n) + ' ' + word + (n === 1 ? '' : 's');

  /* ---------- controls, questions, pictures ---------- */
  function lab(args, model) {
    const p = window.__v3lab.panel(args.title, args.about, 'screens');
    p.root.insertBefore(h('p', { class: 'scr-model', text: (model ? model + ' ' : '') + MODEL }), p.controls);
    return p;
  }

  function choose(p, label, options, value, listener) {
    const select = window.__v3lab.choose(p.controls, label, options, listener);
    select.setAttribute('aria-label', label);              // without it the name of the field would contain every option
    select.value = value;
    return select;
  }

  function slider(p, label, value, listener) {
    const input = window.__v3lab.field(p.controls, label, 'input', { type: 'range', 'aria-label': label, min: 0, max: 100, step: 10, value });
    const out = h('output'), say = () => { out.textContent = input.value + '%'; input.setAttribute('aria-valuetext', out.textContent); };
    input.previousSibling.append(' ', out);
    input.addEventListener('input', () => { say(); listener(); });
    say();
    return { input, set(v) { input.value = v; say(); } };
  }

  /** A key that is held down repeats. For a button that must be one press. */
  function once(button) {
    button.addEventListener('keydown', e => { if (e.repeat && (e.key === 'Enter' || e.key === ' ')) e.preventDefault(); });
    return button;
  }

  let asked = 0;
  /** options: [label, reply]; the reply of the right one starts with "Right." */
  function question(p, text, options) {
    const name = 'scr-q' + (++asked), said = h('p', { class: 'scr-said', role: 'status' });
    const set = h('fieldset', { class: 'scr-ask' }, [h('legend', { text })]);
    const inputs = options.map(([label], i) => {
      const input = h('input', { type: 'radio', name, value: String(i) });
      input.addEventListener('change', () => { said.textContent = ''; said.className = 'scr-said'; });
      set.append(h('label', {}, [input, h('span', { text: label })]));
      return input;
    });
    once(V.button(set, 'Check', () => {
      const i = inputs.findIndex(input => input.checked), reply = i < 0 ? 'Choose an answer first.' : options[i][1];
      said.textContent = reply;
      said.className = 'scr-said ' + (reply.startsWith('Right.') ? 'ok' : 'no');
    }));
    set.append(said);
    p.root.append(set);
  }

  /** A picture with a text equivalent. paint(kit) draws in CSS pixels; describe() gives the words for a screen reader. */
  function picture(p, height, paint, describe) {
    const g = window.__v3lab.graph(p, 'Picture', (c, width, tall, color) => {
      const font = color('--font-ui') || 'sans-serif';
      // the lighter and the darker one of ink and paper, whichever theme is on
      const [light, dark] = [color('--fg'), color('--bg')].sort((a, b) => V.hex(b)[1] - V.hex(a)[1]);
      const fill = ink => ink === 'light' ? light : ink === 'dark' ? dark : color(ink);
      paint({
        c, width, tall, phone: width < 480,
        line(points, ink, weight, dash) {
          c.beginPath();
          points.forEach(([x, y], i) => { if (i) c.lineTo(x, y); else c.moveTo(x, y); });
          c.strokeStyle = fill(ink); c.lineWidth = weight || 1; c.lineJoin = 'round'; c.setLineDash(dash || []); c.stroke(); c.setLineDash([]);
        },
        text(x, y, words, ink, align, bold) { c.font = (bold ? '700' : '500') + ' 12px ' + font; c.fillStyle = fill(ink || '--mute'); c.textAlign = align || 'left'; c.textBaseline = 'middle'; c.fillText(words, x, y); },
        box(x, y, w, t, ink, alpha) { c.globalAlpha = alpha === undefined ? 1 : alpha; c.fillStyle = fill(ink); c.fillRect(x, y, w, t); c.globalAlpha = 1; },
        frame(x, y, w, t, ink, weight, dash) { c.strokeStyle = fill(ink); c.lineWidth = weight || 1; c.setLineDash(dash || []); c.strokeRect(x, y, w, t); c.setLineDash([]); },
        dot(x, y, r, ink, hollow) { c.beginPath(); c.arc(x, y, r, 0, TURN); if (hollow) { c.strokeStyle = fill(ink); c.lineWidth = 2; c.stroke(); } else { c.fillStyle = fill(ink); c.fill(); } },
        clip(x, y, w, t, draw) { c.save(); c.beginPath(); c.rect(x, y, w, t); c.clip(); draw(); c.restore(); },
      });
    });
    g.canvas.classList.add('scr-' + height);
    return { canvas: g.canvas, redraw() { g.canvas.setAttribute('aria-label', describe()); g.redraw(); } };
  }

  const table = rows => window.__v3lab.table(['What', 'Here'], rows);

  /* ---------- lab-screens-density ---------- */
  const PARTS = [['R', '--bad'], ['G', '--ok'], ['B', '--accent']];
  W.scrdensity = function (args) {
    const p = lab(args);
    const pixels = choose(p, 'Resolution', [['1920', '1920 × 1080'], ['3840', '3840 × 2160']], '1920', draw);
    const inches = choose(p, 'Diagonal', [['13', '13 inches'], ['27', '27 inches']], '27', draw);
    const distance = choose(p, 'Distance', [['30', '30 cm'], ['60', '60 cm'], ['120', '120 cm']], '30', draw);
    function look() {
      const w = +pixels.value, t = w * 9 / 16, ppi = Math.hypot(w, t) / inches.value;
      return { w, t, ppi, pitch: 25.4 / ppi, ppd: 2 * distance.value / 2.54 * Math.tan(Math.PI / 360) * ppi };
    }
    const PART = 0.1;                                      // the piece of the view that is drawn, in degrees
    const pic = picture(p, 'one', k => {
      const s = look(), left = 10, right = k.width - 10, top = 30, bottom = k.tall - 10, side = (right - left) / (s.ppd * PART), third = side / 3;
      k.text(left, 16, 'A tenth of a degree of your view, drawn large');
      k.clip(left, top, right - left, bottom - top, () => {
        k.box(left, top, right - left, bottom - top, 'dark');
        for (let y = top; y < bottom; y += side) {
          for (let x = left; x < right; x += side) {
            PARTS.forEach(([name, ink], i) => {
              k.box(x + i * third + third * 0.08, y + side * 0.05, third * 0.84, side * 0.9, ink);
              if (third > 18) k.text(x + (i + 0.5) * third, Math.min(y + side / 2, bottom - 14), name, '--panel', 'center', true);
            });
          }
        }
      });
    }, () => {
      const s = look();
      return 'A tenth of a degree of your view, magnified. About ' + num(s.ppd * PART, 1) + ' pixels fit across it, each made of a red, a green and a blue stripe.';
    });
    function draw() {
      const s = look();
      p.show(table([
        ['Pixels', num(s.w * s.t)],
        ['Pixels per inch', num(s.ppi, 1)],
        ['From one pixel to the next', num(s.pitch, 3) + ' mm'],
        ['Pixels per degree', num(s.ppd, 1)]]),
      'At ' + distance.value + ' cm, one degree of your view is ' + num(2 * distance.value * Math.tan(Math.PI / 360) * 10, 1) + ' mm of the screen.');
      pic.redraw();
    }
    question(p, 'A 55-inch 4K television is watched from 250 cm, a 32-inch 4K monitor from 75 cm. Which shows more pixels per degree?', [
      ['The monitor', 'It has more pixels per inch. Change only the distance and watch which line moves.'],
      ['The same, both are 4K', 'Same count, but not the same angle for each pixel.'],
      ['The television: its greater distance outweighs its fewer pixels per inch', 'Right. It stands more than three times as far away, and is less than twice as large.'],
      ['The television, because it is bigger', 'At one distance a bigger diagonal gives fewer pixels per degree.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-screens-fit ---------- */
  W.scrfit = function (args) {
    const p = lab(args);
    const screen = choose(p, 'Screen', [['1920', '1920 × 1080'], ['2560', '2560 × 1080']], '1920', draw);
    const shape = choose(p, 'Picture', ['4:3', '16:9', '64:27'], '4:3', draw);
    const mode = choose(p, 'Mode', [['fit', 'fit'], ['fill', 'fill'], ['stretch', 'stretch']], 'fit', draw);
    function look() {
      const sw = +screen.value, sh = 1080, [pw, ph] = shape.value.split(':').map(Number), m = mode.value;
      const scale = m === 'fill' ? Math.max(sw / pw, sh / ph) : Math.min(sw / pw, sh / ph);
      const w = m === 'stretch' ? sw : Math.round(pw * scale), t = m === 'stretch' ? sh : Math.round(ph * scale);
      return { sw, sh, w, t, m, same: pw * sh === ph * sw, squeeze: (w / t) / (pw / ph) };
    }
    const pic = picture(p, 'tall', k => {
      const s = look(), room = 14, scale = Math.min((k.width - 2 * room) / Math.max(s.w, s.sw), (k.tall - 44) / Math.max(s.t, s.sh));
      const cx = k.width / 2, cy = k.tall / 2 + 10, box = (w, t) => [cx - w * scale / 2, cy - t * scale / 2, w * scale, t * scale];
      const frame = box(s.sw, s.sh), inner = box(s.w, s.t), over = s.w > s.sw || s.t > s.sh;
      k.box(...frame, 'dark');
      // the picture: sky, ground and a circle, so that a wrong shape shows
      const paint = alpha => {
        const [x, y, w, t] = inner;
        k.box(x, y, w, t * 0.68, '--v3-accent', alpha * 0.55);
        k.box(x, y + t * 0.68, w, t * 0.32, '--v3-alt', alpha * 0.8);
        k.c.globalAlpha = alpha;
        k.c.beginPath(); k.c.ellipse(cx, cy, 210 * scale * (s.m === 'stretch' ? s.squeeze : 1) * s.t / 1080, 210 * scale * s.t / 1080, 0, 0, TURN);
        k.c.fillStyle = [V.css(p.root, '--panel'), V.css(p.root, '--fg')].sort((a, b) => V.hex(b)[1] - V.hex(a)[1])[0]; k.c.fill(); k.c.globalAlpha = 1;
      };
      if (over) paint(0.25);
      k.clip(...frame, () => { if (over) k.box(...frame, 'dark'); paint(1); });
      if (over) k.frame(...inner, '--bad', 1.5, [5, 4]);
      k.frame(...frame, '--fg', 2);
      k.text(room, 14, over ? 'thick line: the screen, dashed: the picture' : 'thick line: the screen');
    }, () => {
      const s = look();
      return 'A ' + shape.value + ' picture on a screen of ' + size(s.sw, s.sh) + ' pixels, mode ' + s.m + '. The picture is ' + size(s.w, s.t) + ' pixels large. ' + verdict(s);
    });
    function verdict(s) {
      if (s.same) return 'Both have the same shape, so the picture covers the screen exactly in all three modes.';
      if (s.m === 'fit') return s.w < s.sw ? 'Everything is visible, with bars at the sides: a pillarbox.' : 'Everything is visible, with bars above and below: a letterbox.';
      if (s.m === 'fill') return 'The screen is full and the shape is right, but edges are lost.';
      return s.squeeze > 1 ? 'Nothing is lost and nothing is empty, but the circle is now wider than it is tall.' : 'Nothing is lost and nothing is empty, but the circle is now taller than it is wide.';
    }
    function draw() {
      const s = look(), side = (s.sw - s.w) / 2, top = (s.sh - s.t) / 2;
      const bars = side > 0 ? num(side) + ' pixels on the left and on the right' : top > 0 ? num(top) + ' pixels above and below' : 'none';
      const cut = side < 0 || top < 0 ? (side < 0 ? num(-side) + ' pixels left and right' : num(-top) + ' pixels above and below') + ', ' + num(100 * (1 - s.sw * s.sh / (s.w * s.t))) + '% of the picture' : 'none';
      const wide = Math.max(s.squeeze, 1 / s.squeeze);
      p.show(table([
        ['Picture is drawn at', size(s.w, s.t)],
        ['Bars', bars],
        ['Cut off', cut],
        ['Shape', wide < 1.001 ? 'unchanged' : num(wide, 2) + ' times too ' + (s.squeeze > 1 ? 'wide' : 'tall')]]), verdict(s));
      pic.redraw();
    }
    question(p, 'A 16:10 picture is fitted on 3840 × 2160. How wide is each side bar?', [
      ['96 pixels', 'That is for a screen half as wide.'],
      ['384 pixels', 'That is both bars together.'],
      ['480 pixels', 'That is a 4:3 picture.'],
      ['192 pixels', 'Right. 2160 lines leave room for 3,456 columns, and the other 384 are shared by two bars.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-screens-wear ---------- */
  const RULE = 0.01, STRONGER = 3;                         // percent of light lost in an hour at full level; how much stronger the ghost is drawn
  W.scrwear = function (args) {
    const p = lab(args, 'The lab’s own rule, not a real lifetime: an hour at full level costs 0.01% of the light, an hour at half level half of that, and black costs nothing.');
    const kind = choose(p, 'Picture', [['still', 'still logo'], ['moving', 'moving logo']], 'still', draw);
    const hours = choose(p, 'Hours', [['500', '500 hours'], ['1000', '1,000 hours'], ['2000', '2,000 hours']], '1000', draw);
    const level = choose(p, 'Logo level', [['50', '50%'], ['100', '100%']], '100', draw);
    function look() {
      const places = kind.value === 'still' ? 1 : 10, each = hours.value / places;
      return { places, each, left: 100 - each * level.value / 100 * RULE };
    }
    const pic = picture(p, 'one', k => {
      const s = look(), x0 = 10, y0 = 30, w = k.width - 20, t = k.tall - 40;
      k.text(x0, 16, 'All pixels are told to show the same grey');
      k.box(x0, y0, w, t, 'dark');
      k.box(x0, y0, w, t, 'light', 0.8);
      // ten places in two rows of five; a still logo stays in the last one of the first row
      const cw = w / 5, ch = t / 2;
      for (let i = 0; i < 10; i++) {
        const used = s.places === 10 || i === 4, x = x0 + (i % 5) * cw, y = y0 + Math.floor(i / 5) * ch, bw = Math.min(cw * 0.9, 84), bh = ch * 0.62;
        if (!used) continue;
        // whole pixels, or a thin line would give the place away even where nothing has worn
        const bx = Math.round(x + (cw - bw) / 2), by = Math.round(y + (ch - bh) / 2), glow = 0.8 * (1 - STRONGER * (100 - s.left) / 100);
        k.box(bx, by, Math.round(bw), Math.round(bh), 'dark');
        k.box(bx, by, Math.round(bw), Math.round(bh), 'light', glow);
        k.text(bx + bw / 2, by + bh / 2, num(s.left, 2) + '%', glow < 0.45 ? 'light' : 'dark', 'center', true);
      }
      if (s.places === 1) k.text(x0 + w * 0.4, y0 + t * 0.72, 'everywhere else: 100.00%', 'dark', 'center', true);
    }, () => {
      const s = look();
      return 'An even grey test screen. ' + (s.places === 1 ? 'The one place of the logo gives ' : 'Each of the ten places of the logo gives ') + num(s.left, 2) + ' percent of its light, the rest 100 percent.';
    });
    function draw() {
      const s = look();
      p.show(window.__v3lab.table(['Region', 'Lit for', 'Light left'], [
        [s.places === 1 ? 'where the logo stood' : 'each of the 10 places of the logo', num(s.each) + ' hours', num(s.left, 2) + '%'],
        ['everywhere else', '0 hours', '100.00%']]),
      'The picture draws the difference ' + ['', '', 'two', 'three'][STRONGER] + ' times stronger than it is. ' + (s.places === 1 ? 'One place did all the work, and its outline stays.' : 'The same work, shared by ten places, leaves a tenth of the difference.'));
      pic.redraw();
    }
    question(p, 'Panel A shows a still logo for 1,500 hours at 50%, panel B for 500 hours at 100%. Which has the stronger ghost under this rule?', [
      ['Panel B, it was brighter', 'Brightness is only half of it. Multiply level by hours.'],
      ['Panel A', 'Right. 1,500 hours at half level wear like 750 at full level, and B has only 500.'],
      ['The same', '500 hours at 100% equals 1,000 at 50%. A ran longer.'],
      ['Neither, half level does not wear', 'Set 50% and read the logo region.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-screens-matrix ---------- */
  W.scrmatrix = function (args) {
    const p = lab(args, 'Ideal: every pixel must average 100 units of light, one row is selected at a time, and nothing is lost.');
    let turn = 0;
    const panel = choose(p, 'Panel', [['passive', 'passive matrix'], ['active', 'active matrix']], 'passive', draw);
    const rows = choose(p, 'Rows', ['4', '8', '16'], '8', () => { turn = 0; draw(); });
    once(V.button(p.controls, 'Next row', () => { turn = (turn + 1) % rows.value; draw(); }));
    const look = () => ({ n: +rows.value, passive: panel.value === 'passive', now: turn + 1 });
    const pic = picture(p, 'one', k => {
      const s = look(), left = k.phone ? 70 : 96, columns = 12, w = (k.width - left - 12) / columns, t = (k.tall - 24) / s.n;
      for (let r = 0; r < s.n; r++) {
        const y = 12 + r * t, on = r === s.now - 1;
        for (let c = 0; c < columns; c++) {
          const x = left + c * w;
          k.box(x + 1, y + 1, w - 2, t - 2, 'dark');
          k.box(x + 1, y + 1, w - 2, t - 2, 'light', s.passive ? (on ? 1 : 0) : 0.5);
          k.frame(x + 1, y + 1, w - 2, t - 2, '--dim', 0.5);
        }
        if (on) { k.frame(left - 1, y - 0.5, columns * w + 2, t + 1, '--v3-accent', 2.5); k.text(left - 8, y + t / 2, 'row ' + s.now + ' →', '--fg', 'right', true); }
      }
    }, () => {
      const s = look();
      return 'A panel of ' + s.n + ' rows with row ' + s.now + ' selected. ' + (s.passive ? 'Only this row is lit, very brightly. The others are dark.' : 'All rows are lit evenly. The selected row is taking new values.');
    });
    function draw() {
      const s = look();
      p.show(table([
        ['Selected now', 'row ' + s.now + ' of ' + s.n],
        ['The other rows', s.passive ? 'are dark and wait' : 'keep their values and stay lit'],
        ['A pixel is lit', s.passive ? '1/' + s.n + ' of the time' : 'all of the time'],
        ['Light it needs while lit', num(s.passive ? 100 * s.n : 100) + ' units']]),
      s.passive ? 'Double the rows and each has half the time, so its light must double.' : 'The number of rows no longer matters: each pixel has a switch and a store of its own.');
      pic.redraw();
    }
    question(p, 'An ideal passive panel has 64 rows and must average 100 units. What must a lit pixel give during its turn?', [
      ['100 units', 'That is the active answer.'],
      ['164 units', 'Rows share time, so the factor multiplies.'],
      ['6,400 units', 'Right. It is lit for a 64th of the time: 64 × 100.'],
      ['1.6 units', 'Less time on needs more light.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-screens-hold ---------- */
  W.scrhold = function (args) {
    const p = lab(args, 'The picture changes at every refresh, pixels change at once, and your eye follows the object evenly.');
    const rate = choose(p, 'Refresh rate', [['60', '60 Hz'], ['120', '120 Hz'], ['240', '240 Hz']], '60', draw);
    const speed = choose(p, 'Speed', [['480', '480 pixels a second'], ['960', '960 pixels a second'], ['1920', '1,920 pixels a second']], '960', draw);
    const look = () => ({ hz: +rate.value, hold: 1000 / rate.value, step: speed.value / rate.value });
    const SPAN = 50, WIDE = 116;                           // milliseconds from top to bottom, pixels from left to right
    const pic = picture(p, 'tall', k => {
      const s = look(), left = 54, right = k.width - 12, top = 34, bottom = k.tall - 12, v = speed.value / 1000;
      const X = q => left + 10 + (right - left - 20) * q / WIDE, Y = t => top + (bottom - top) * t / SPAN;
      k.text(left, 15, k.phone ? 'position →' : 'position on the screen →');
      k.text(10, top, '0 ms');
      k.text(10, bottom - 4, SPAN + ' ms');
      for (let i = 0; i * s.hold < SPAN - 1e-6; i++) {
        const from = Y(i * s.hold), to = Y((i + 1) * s.hold), x = X(i * s.step);
        k.box(x, from, X((i + 1) * s.step) - x, to - from, '--v3-alt', 0.3);        // how far the eye runs ahead during this hold
        k.box(x - 2.5, from + 1, 5, to - from - 2, '--v3-accent');
      }
      k.line([[X(0), Y(0)], [X(v * SPAN), Y(SPAN)]], '--fg', 2, [6, 4]);
    }, () => {
      const s = look();
      return some(Math.round(SPAN / s.hold), 'refresh').replace('refreshs', 'refreshes') + ' in ' + SPAN + ' milliseconds, one under the other. The object stands still during each, then jumps ' + num(s.step) + ' pixels. The eye moves along a straight line past these steps.';
    });
    p.root.insertBefore(V.legend(p.controls, [['var(--v3-accent)', 'the object, held'], ['var(--fg)', 'where your eye looks', 1], ['var(--v3-alt)', 'the smear']]), p.output);
    function draw() {
      const s = look();
      p.show(table([
        ['One refresh, and so the hold time', num(s.hold, 2) + ' ms'],
        ['The object jumps by', num(s.step) + ' pixels'],
        ['Width of the smear', num(s.step) + ' pixels']]),
      'Smear is speed times hold time: ' + num(+speed.value) + ' / ' + s.hz + '. Twice the refresh rate halves it, but only if the picture really changes that often.');
      pic.redraw();
    }
    question(p, 'How wide is the model’s smear at 90 Hz and 1,800 pixels a second?', [
      ['11.1 pixels', 'That is the hold time in milliseconds.'],
      ['20 pixels', 'Right. 1,800 / 90 is 20.'],
      ['30 pixels', 'That is 60 Hz.'],
      ['90 pixels', 'Smear is how far the object should have moved in one refresh.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-screens-resistive ---------- */
  const SUPPLY = 3.3;
  W.scrresist = function (args) {
    const p = lab(args, 'Even sheets, a supply of 3.3 V and a contact that is a single point.');
    const across = slider(p, 'Press, left to right', 30, draw), up = slider(p, 'Press, bottom to top', 60, draw);
    const drive = choose(p, 'Drive', [['x', 'the X sheet'], ['y', 'the Y sheet']], 'x', draw);
    const pressed = window.__v3lab.field(p.controls, 'Pressed', 'input', { type: 'checkbox' }, draw);
    pressed.checked = true;
    pressed.parentElement.prepend(pressed);
    const area = k => ({ left: 52, top: 30, w: k.width - 52 - 58, t: k.tall - 60 });
    const pic = picture(p, 'one', k => {
      const a = area(k), x = a.left + a.w * across.input.value / 100, y = a.top + a.t * (1 - up.input.value / 100), inX = drive.value === 'x', steps = 10;
      k.box(a.left, a.top, a.w, a.t, '--panel');
      // ten bands: the voltage along the driven sheet
      for (let i = 0; i < steps; i++) {
        const strength = 0.06 + 0.5 * i / (steps - 1);
        if (inX) k.box(a.left + a.w * i / steps, a.top, a.w / steps, a.t, '--warn', strength);
        else k.box(a.left, a.top + a.t * (1 - (i + 1) / steps), a.w, a.t / steps, '--warn', strength);
      }
      k.frame(a.left, a.top, a.w, a.t, '--dim', 1);
      if (inX) {
        k.line([[a.left, a.top], [a.left, a.top + a.t]], '--fg', 4); k.line([[a.left + a.w, a.top], [a.left + a.w, a.top + a.t]], '--fg', 4);
        k.text(a.left - 10, a.top + a.t / 2, '0 V', '--fg', 'right', true); k.text(a.left + a.w + 10, a.top + a.t / 2, '3.3 V', '--fg', 'left', true);
      } else {
        k.line([[a.left, a.top], [a.left + a.w, a.top]], '--fg', 4); k.line([[a.left, a.top + a.t], [a.left + a.w, a.top + a.t]], '--fg', 4);
        k.text(a.left + a.w / 2, a.top - 14, '3.3 V', '--fg', 'center', true); k.text(a.left + a.w / 2, a.top + a.t + 15, '0 V', '--fg', 'center', true);
      }
      if (pressed.checked) { k.dot(x, y, 9, '--panel'); k.dot(x, y, 7, '--v3-accent'); } else k.dot(x, y, 7, '--v3-accent', true);
    }, () => 'The touch area from above. The ' + (drive.value === 'x' ? 'X sheet is driven, 0 volts at the left edge and 3.3 at the right' : 'Y sheet is driven, 0 volts at the bottom edge and 3.3 at the top') + '. ' + (pressed.checked ? 'A press' : 'No press; the marked point is') + ' ' + across.input.value + ' percent from the left and ' + up.input.value + ' percent from the bottom.');
    pic.canvas.classList.add('scr-point');
    pic.canvas.addEventListener('click', e => {
      const a = area({ width: pic.canvas.clientWidth, tall: pic.canvas.clientHeight }), tens = v => 10 * Math.round(10 * Math.max(0, Math.min(1, v)));
      const box = pic.canvas.getBoundingClientRect();
      across.set(tens((e.clientX - box.left - a.left) / a.w)); up.set(tens(1 - (e.clientY - box.top - a.top) / a.t));
      pressed.checked = true;
      draw();
    });
    function draw() {
      const inX = drive.value === 'x', at = inX ? across.input.value : up.input.value, volts = num(SUPPLY * at / 100, 2) + ' V';
      const now = pressed.checked ? volts : 'no contact';
      p.show(table([
        ['X reading', inX ? now : 'not measured'],
        ['Y reading', inX ? 'not measured' : now]]),
      !pressed.checked ? 'The sheets do not touch, so the other sheet has nothing to report.' : inX ? 'The X sheet carries the voltage, and the Y sheet picks it up at the contact. Drive the other one to get the second number.' : 'The Y sheet carries the voltage, and the X sheet picks it up at the contact.');
      pic.redraw();
    }
    question(p, 'X reads 2.475 V and Y reads 0.495 V. Where is the press, from the 0 V edges?', [
      ['15% in X, 75% in Y', 'The readings are swapped. Watch which moves as you press along X.'],
      ['25% in X, 85% in Y', 'That measures from the powered edges.'],
      ['82.5% in X, 16.5% in Y', 'That divides by 3 V. The supply is 3.3 V.'],
      ['75% in X, 15% in Y', 'Right. 2.475 / 3.3 is 0.75, and 0.495 / 3.3 is 0.15.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-screens-grid ---------- */
  const ROWS = 6, COLUMNS = 8;
  W.scrgrid = function (args) {
    const p = lab(args);
    const mode = choose(p, 'Measure', [['self', 'self capacitance'], ['mutual', 'mutual capacitance']], 'self', draw);
    let fingers = [[2, 3], [5, 7]];
    const now = h('p', { class: 'scr-now', role: 'status' });
    once(V.button(p.controls, 'Clear', () => { fingers = []; now.textContent = ''; draw(); }));
    const grid = h('div', { class: 'scr-grid', role: 'group', 'aria-label': 'Touch grid of 6 rows and 8 columns. Arrow keys move, Space puts a finger down or lifts it.' });
    const heads = { row: {}, column: {} }, cells = {}, held = (r, c) => fingers.findIndex(f => f[0] === r && f[1] === c);
    const range = n => Array.from({ length: n }, (_, i) => i + 1);
    const head = (kind, i) => { heads[kind][i] = h('span', { 'aria-hidden': 'true', text: String(i) }); return heads[kind][i]; };
    grid.append(h('span', { 'aria-hidden': 'true' }), ...range(COLUMNS).map(c => head('column', c)));
    for (const r of range(ROWS)) {
      grid.append(head('row', r));
      for (const c of range(COLUMNS)) {
        const cell = once(h('button', { type: 'button', tabindex: r === 1 && c === 1 ? '0' : '-1' }));
        cell.addEventListener('click', () => {
          const i = held(r, c);
          now.textContent = '';
          if (i >= 0) fingers.splice(i, 1);
          else if (fingers.length < 2) fingers.push([r, c]);
          else { now.textContent = 'Two fingers at most. Press a held crossing to lift one.'; return; }
          stop(r, c);
          draw();
        });
        cells[r + ',' + c] = cell;
        grid.append(cell);
      }
    }
    /** One cell at a time can be reached with Tab. */
    function stop(r, c) {
      for (const key in cells) cells[key].tabIndex = key === r + ',' + c ? 0 : -1;
      return cells[r + ',' + c];
    }
    grid.addEventListener('keydown', e => {
      const key = Object.keys(cells).find(k => cells[k] === document.activeElement);
      if (!key) return;
      let [r, c] = key.split(',').map(Number);
      const move = { ArrowLeft: [0, -1], ArrowRight: [0, 1], ArrowUp: [-1, 0], ArrowDown: [1, 0], Home: [0, -COLUMNS], End: [0, COLUMNS] }[e.key];
      if (!move) return;
      e.preventDefault();
      r = Math.max(1, Math.min(ROWS, r + move[0])); c = Math.max(1, Math.min(COLUMNS, c + move[1]));
      stop(r, c).focus();
    });
    p.root.insertBefore(grid, p.output);
    p.root.insertBefore(now, p.output);
    function draw() {
      const self = mode.value === 'self', sorted = list => [...new Set(list)].sort((a, b) => a - b);
      const rows = sorted(fingers.map(f => f[0])), columns = sorted(fingers.map(f => f[1])), list = l => l.join(', ') || 'none';
      const found = self ? rows.flatMap(r => columns.map(c => [r, c])) : fingers.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
      for (const kind in heads) for (const i in heads[kind]) heads[kind][i].className = self && (kind === 'row' ? rows : columns).includes(+i) ? 'hit' : '';
      for (const key in cells) {
        const [r, c] = key.split(',').map(Number), finger = held(r, c) >= 0, hit = found.some(f => f[0] === r && f[1] === c);
        cells[key].className = hit ? (self ? 'maybe' : 'fell') : '';
        cells[key].textContent = finger ? '●' : hit ? '?' : '';
        cells[key].setAttribute('aria-pressed', String(finger));
        cells[key].setAttribute('aria-label', 'Row ' + r + ', column ' + c + (hit ? self ? ', possible touch' : ', coupling fell' : ''));
      }
      const names = found.length ? some(found.length, 'crossing') + ': ' + found.map(([r, c]) => 'row ' + r + ', column ' + c).join('; ') : 'none';
      const ghosts = found.length - fingers.length;
      p.show(table(self ? [
        ['One round takes', num(ROWS + COLUMNS) + ' measurements'],
        ['Rows that changed', list(rows)],
        ['Columns that changed', list(columns)],
        ['Where a finger could be', names]] : [
        ['One round takes', num(ROWS * COLUMNS) + ' measurements'],
        ['Where the coupling fell', names]]),
      !fingers.length ? 'No finger, no change. Press a crossing.' : !self ? 'Each crossing was measured by itself, so there is nothing to guess.'
        : ghosts ? 'Two of these four are ghosts, marked with a question mark. The controller sees only the changed lines, not your fingers.' : 'Here the changed lines leave no doubt.');
    }
    question(p, 'Three fingers rest in three different rows and columns. How many crossings can a self scan not rule out?', [
      ['3', 'The scan reports rows and columns, not pairs.'],
      ['6', 'That counts changed lines. Candidates are rows times columns.'],
      ['9', 'Right. Three rows and three columns cross in 3 × 3 places.'],
      ['48', 'Unchanged lines are ruled out.']]);
    draw();
    return p.root;
  };
})();
