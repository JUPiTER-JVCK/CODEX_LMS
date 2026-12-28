/* Labs of the chapter `images`. Every number is worked out here from the same formulas that the chapter prints.
   Swatches are real sRGB colours. A colour outside sRGB is drawn clipped, hatched and named. */
(function () {
  'use strict';
  const { h } = window.__core, V = window.__viz, W = window.__widgets;
  const TURN = 2 * Math.PI;

  /* ---------- numbers and colours ---------- */
  const num = (v, digits) => v.toLocaleString('en-GB', { minimumFractionDigits: digits || 0, maximumFractionDigits: digits || 0 });
  const fixed = (v, digits) => v.toFixed(digits).replace(/^-(0\.?0*)$/, '$1');                 // never -0.000
  const triple = (v, digits) => '(' + v.map(x => digits ? fixed(x, digits) : String(x)).join(', ') + ')';
  const limit = v => Math.min(1, Math.max(0, v));
  const decode = c => c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);           // stored value to light, both 0 to 1
  const encode = v => v <= 0.0031308 ? 12.92 * v : 1.055 * Math.pow(v, 1 / 2.4) - 0.055;
  const code = v => Math.round(255 * encode(limit(v)));
  const light = v => decode(v / 255);
  const css = rgb => 'rgb(' + rgb.map(v => Math.round(v)).join(',') + ')';
  const apply = (m, v) => m.map(row => row.reduce((sum, a, i) => sum + a * v[i], 0));
  const times = (a, b) => a.map(row => [0, 1, 2].map(j => row.reduce((sum, v, k) => sum + v * b[k][j], 0)));
  function inverse([[a, b, c], [d, e, f], [g, i, j]]) {
    const det = a * (e * j - f * i) - b * (d * j - f * g) + c * (d * i - e * g);
    return [[e * j - f * i, c * i - b * j, b * f - c * e], [f * g - d * j, a * j - c * g, c * d - a * f], [d * i - e * g, b * g - a * i, a * e - b * d]].map(row => row.map(v => v / det));
  }
  // linear RGB to CIE XYZ, from CSS Color 4
  const SPACES = {
    srgb: { name: 'sRGB', xyz: [[506752 / 1228815, 87881 / 245763, 12673 / 70218], [87098 / 409605, 175762 / 245763, 12673 / 175545], [7918 / 409605, 87881 / 737289, 1001167 / 1053270]] },
    p3: { name: 'Display P3', xyz: [[608311 / 1250200, 189793 / 714400, 198249 / 1000160], [35783 / 156275, 247089 / 357200, 198249 / 2500400], [0, 32229 / 714400, 5220557 / 5000800]] },
  };
  const xy = ([X, Y, Z]) => [X / (X + Y + Z), Y / (X + Y + Z)];
  const move = (rgb, from, to) => apply(inverse(SPACES[to].xyz), apply(SPACES[from].xyz, rgb));   // linear values in, linear values out
  const inside = rgb => rgb.every(v => +v.toFixed(3) >= 0 && +v.toFixed(3) <= 1);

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
    const name = 'images-q' + (++asked), said = h('p', { class: 'images-said', role: 'status' });
    const set = h('fieldset', { class: 'images-ask' }, [h('legend', { text })]);
    const inputs = options.map(([label], i) => {
      const input = h('input', { type: 'radio', name, value: String(i) });
      input.addEventListener('change', () => { said.textContent = ''; said.className = 'images-said'; });
      set.append(h('label', {}, [input, h('span', { text: label })]));
      return input;
    });
    V.button(set, 'Check', () => {
      const i = inputs.findIndex(input => input.checked), reply = i < 0 ? 'Choose an answer first.' : options[i][1];
      said.textContent = reply;
      said.className = 'images-said ' + (reply.startsWith('Right.') ? 'ok' : 'no');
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
        text(x, y, words, ink, align, strong) { c.font = (strong ? '700' : '500') + ' 12px ' + font; c.fillStyle = color(ink || '--mute'); c.textAlign = align || 'left'; c.textBaseline = 'middle'; c.fillText(words, x, y); },
        box(x, y, w, t, ink, alpha) { c.globalAlpha = alpha || 1; c.fillStyle = color(ink); c.fillRect(x, y, w, t); c.globalAlpha = 1; },
        dot(x, y, r, ink) { c.beginPath(); c.arc(x, y, r, 0, TURN); c.fillStyle = color(ink); c.fill(); },
        frame(x, y, w, t, ink, weight) { c.strokeStyle = color(ink); c.lineWidth = weight || 1; c.strokeRect(x, y, w, t); },
        /** A patch of real colour, rgb from 0 to 255. `out` hatches it: the true colour lies outside sRGB. */
        swatch(x, y, w, t, rgb, out) {
          c.fillStyle = css(rgb); c.fillRect(x, y, w, t);
          if (out) {
            c.save(); c.beginPath(); c.rect(x, y, w, t); c.clip();
            for (let q = -t; q < w; q += 9) kit.line([[x + q, y + t], [x + q + t, y]], '--code-bg', 2);
            c.restore();
          }
          kit.frame(x + 0.5, y + 0.5, w - 1, t - 1, '--dim');
        },
      };
      paint(kit);
    });
    g.canvas.classList.add('images-' + size);
    return () => { g.canvas.setAttribute('aria-label', describe()); g.redraw(); };
  }

  function key(p, rows) { p.root.insertBefore(V.legend(p.controls, rows), p.output); }

  /* ---------- lab-images-sensor ---------- */
  const FLOOR = 64, FULL = 1023, PATCHES = [0.03, 0.18, 0.5, 0.9];
  W.imgsensor = function (args) {
    const L = window.__v3lab, p = L.panel(args.title, args.about, 'images');
    const exposure = choose(p, 'Exposure', [['0.25', '1/4'], ['1', '1'], ['2', '2'], ['4', '4']], draw);
    exposure.value = '1';
    const read = l => Math.min(FULL, FLOOR + Math.round(800 * l * exposure.value));
    const redraw = picture(p, 'one', k => {
      const left = 10, right = k.width - 10, top = 34, bottom = k.tall - 50, y = v => bottom - (bottom - top) * v / FULL, wide = (right - left) / PATCHES.length;
      PATCHES.forEach((l, i) => {
        const v = read(l), x = left + wide * i + wide * 0.22, w = wide * 0.56, full = v === FULL;
        k.box(x, y(Math.min(v, FLOOR)), w, bottom - y(Math.min(v, FLOOR)), '--dim', 0.6);
        k.box(x, y(v), w, y(FLOOR) - y(v), full ? '--bad' : '--v3-accent');
        k.text(x + w / 2, y(v) + (full ? 12 : -9), num(v).replace(',', ''), full ? '--panel' : '--fg', 'center', true);
        k.swatch(x, bottom + 8, w, 18, [0, 1, 2].map(() => code((v - FLOOR) / (FULL - FLOOR))));
        k.text(x + w / 2, k.tall - 11, 'light ' + l.toFixed(2), '--mute', 'center');
      });
      k.line([[left, y(FULL)], [right, y(FULL)]], '--bad', 1.5, [6, 4]);
      k.line([[left, y(FLOOR)], [right, y(FLOOR)]], '--v3-alt', 1.5, [2, 4]);
      k.line([[left, bottom], [right, bottom]], '--dim', 1);
      k.text(left, 16, 'white level ' + FULL + ' (dashed), black level ' + FLOOR + ' (dotted)');
    }, () => 'Four bars between the black level 64 and the white level 1023: ' + PATCHES.map(l => 'light ' + l.toFixed(2) + ' reads ' + read(l)).join(', ') + '.');
    function draw() {
      const clipped = PATCHES.filter(l => read(l) === FULL).length, back = l => ((read(l) - FLOOR) / 800 / exposure.value).toFixed(3);
      p.show(L.table(['Light in the scene', 'Number in the file', 'Light worked back from it'], PATCHES.map(l => [l.toFixed(2), read(l), read(l) === FULL ? back(l) + ' or more' : back(l)])),
        clipped > 1 ? 'Two patches read 1023. They differ in the scene and are the same in the file. Working back gives only a lower limit.'
          : clipped ? 'One patch reads 1023: this much light or more. Working back gives only a lower limit.'
            : 'Nothing clips. The darkest patch stands ' + (read(PATCHES[0]) - FLOOR) + ' steps above the floor.');
      redraw();
    }
    question(p, 'A patch of light 0.15 is photographed at exposure 8. Can you tell it from the 0.90 patch?', [
      ['Yes, 0.15 is a sixth of 0.90', 'Only while neither has reached the ceiling. Work out its number.'],
      ['Yes, after dividing by 8', 'Division cannot undo a ceiling.'],
      ['No, both stop at the white level', 'Right. 64 + 960 = 1024 is above the white level, so both read 1023.'],
      ['No, both fall below the black level', 'Both are far above it.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-images-mosaic ---------- */
  const NAMES = ['red', 'green', 'blue'], EDGES = [[0, -1], [-1, 0], [1, 0], [0, 1]], CORNERS = [[-1, -1], [1, -1], [-1, 1], [1, 1]];
  const filter = (x, y) => [[0, 1], [1, 2]][y & 1][x & 1];
  const SCENES = {
    grey: ['Flat grey', () => 118, 'grey'],
    even: ['White stripes on columns 1, 3, 5', x => x & 1 ? 0 : 255, 'orange'],
    odd: ['White stripes on columns 2, 4, 6', x => x & 1 ? 255 : 0, 'azure blue'],
  };
  W.imgmosaic = function (args) {
    const L = window.__v3lab, p = L.panel(args.title, args.about, 'images'), SIDE = 6;
    const scene = choose(p, 'Scene', Object.entries(SCENES).map(([id, [name]]) => [id, name]), draw);
    const method = choose(p, 'Method', [['bilinear', 'bilinear'], ['nearest', 'nearest']], draw);
    const column = slider(p, 'Column', { min: 1, max: SIDE, step: 1, value: 3 }, v => num(v), draw);
    const row = slider(p, 'Row', { min: 1, max: SIDE, step: 1, value: 3 }, v => num(v), draw);
    scene.value = 'even';
    const at = x => SCENES[scene.value][1](x);
    /** One missing or measured colour of a pixel: its value, the values it comes from and where they stand. */
    function guess(x, y, colour) {
      if (filter(x, y) === colour) return { value: at(x), from: 'measured here' };
      if (method.value === 'nearest') {
        // the site of that colour in the same square of four; green is taken from the same row
        const bx = x & ~1, by = y & ~1, [sx, sy] = colour === 0 ? [bx, by] : colour === 2 ? [bx + 1, by + 1] : [bx + 1 - (y & 1), y];
        return { value: at(sx), from: 'copied from column ' + (sx + 1) + ', row ' + (sy + 1) };
      }
      const edge = EDGES.filter(([dx, dy]) => filter(x + dx, y + dy) === colour), used = edge.length ? edge : CORNERS, values = used.map(([dx]) => at(x + dx));
      const where = used === CORNERS ? '4 corners' : edge.length === 4 ? '4 sides' : edge[0][0] ? 'left and right' : 'above and below';
      return { value: values.reduce((a, b) => a + b) / values.length, from: 'mean of ' + where + ': ' + values.join(', ') };
    }
    const pixel = (x, y) => [0, 1, 2].map(colour => guess(x, y, colour).value);
    const redraw = picture(p, 'wide', k => {
      const gap = k.phone ? 10 : 34, cell = Math.floor(Math.min((k.width - 20 - 2 * gap) / 3, k.tall - 40) / SIDE), size = cell * SIDE, left = (k.width - 3 * size - 2 * gap) / 2, top = 30;
      const cx = column.value - 1, cy = row.value - 1;
      ['the scene', 'the sensor', 'the picture'].forEach((name, i) => {
        const x0 = left + i * (size + gap);
        k.text(x0 + size / 2, 15, name, '--mute', 'center');
        for (let y = 0; y < SIDE; y++) for (let x = 0; x < SIDE; x++) {
          const v = at(x), f = filter(x, y);
          k.c.fillStyle = css(i === 0 ? [v, v, v] : i === 1 ? [0, 1, 2].map(c => c === f ? v : 0) : pixel(x, y));
          k.c.fillRect(x0 + x * cell, top + y * cell, cell, cell);
          if (i === 1) {
            k.c.font = '700 11px ' + (k.color('--font-ui') || 'sans-serif'); k.c.textAlign = 'center'; k.c.textBaseline = 'middle';
            k.c.fillStyle = f === 1 && v > 150 ? css([0, 0, 0]) : css([255, 255, 255]);
            k.c.fillText('RGB'[f], x0 + (x + 0.5) * cell, top + (y + 0.5) * cell + 0.5);
          }
        }
        k.frame(x0 - 0.5, top - 0.5, size + 1, size + 1, '--dim');
        k.frame(x0 + cx * cell - 1, top + cy * cell - 1, cell + 2, cell + 2, '--code-bg', 4);
        k.frame(x0 + cx * cell - 1, top + cy * cell - 1, cell + 2, cell + 2, '--v3-alt', 2);
      });
    }, () => 'Six by six pixels three times: the scene (' + SCENES[scene.value][0].toLowerCase() + '), the sensor with one filter letter in each pixel, and the picture worked out from it, on average ' + triple(average()) + '. Column ' + column.value + ', row ' + row.value + ' is marked.');
    function average() {
      const all = [];
      for (let y = 0; y < SIDE; y++) for (let x = 0; x < SIDE; x++) all.push(pixel(x, y));
      return [0, 1, 2].map(c => all.reduce((sum, v) => sum + v[c], 0) / all.length);
    }
    function draw() {
      const x = column.value - 1, y = row.value - 1, name = SCENES[scene.value][2];
      p.show(L.table(['Column ' + column.value + ', row ' + row.value, 'Value', 'From'], NAMES.map((c, i) => { const g = guess(x, y, i); return [c, String(g.value), g.from]; })),
        'The picture is on average ' + triple(average()) + ': ' + name + '. ' + (name === 'grey' ? 'Every neighbour has the same value, so both methods guess right.' : 'The scene is black and white, so this is false colour.'));
      redraw();
    }
    question(p, 'The stripes are turned horizontal, white on the rows that begin with a red filter. What colour do they average after bilinear demosaicing?', [
      ['Grey, the scene has no colour', 'The camera does not see the scene, only the mosaic. Where are the blue sites?'],
      ['Blue', 'Every blue site sits on a black row.'],
      ['Green, there is twice as much of it', 'Green sites are split between white and black.'],
      ['Orange', 'Right. Red is full, blue is zero, and green lies between.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-images-gamma ---------- */
  W.imggamma = function (args) {
    const L = window.__v3lab, p = L.panel(args.title, args.about, 'images');
    const stored = slider(p, 'Stored value', { min: 0, max: 255, step: 1, value: 128 }, v => num(v), draw);
    const pair = choose(p, 'Board of', [['0 255', '0 and 255'], ['32 224', '32 and 224']], draw);
    const method = choose(p, 'Averaged by', [['numbers', 'the numbers'], ['light', 'the light']], draw);
    const percent = v => num(100 * v, v > 0 && v < 0.01 ? 2 : 1) + ' %';
    function mix() {
      const [a, b] = pair.value.split(' ').map(Number), board = (light(a) + light(b)) / 2;
      return { a, b, board, result: method.value === 'light' ? code(board) : Math.round((a + b) / 2) };
    }
    const redrawCurve = picture(p, 'one', k => {
      const left = 48, right = k.width - 14, top = 14, bottom = k.tall - 30, v = +stored.value;
      const x = c => left + (right - left) * c / 255, y = l => bottom - (bottom - top) * l;
      [0, 0.5, 1].forEach(l => { k.line([[left, y(l)], [right, y(l)]], '--line', 1); k.text(left - 8, y(l), 100 * l + ' %', '--mute', 'right'); });
      k.line([[x(0), y(0)], [x(255), y(1)]], '--dim', 1, [4, 4]);
      k.line(Array.from({ length: 256 }, (_, i) => [x(i), y(light(i))]), '--v3-accent', 2.5);
      k.line([[x(v), bottom], [x(v), y(light(v))], [left, y(light(v))]], '--v3-alt', 1.5, [3, 3]);
      k.dot(x(v), y(light(v)), 5, '--v3-alt');
      k.text(left, k.tall - 11, '0');
      k.text(right, k.tall - 11, '255', '--mute', 'right');
      if (v > 14 && v < 236) k.text(x(v), k.tall - 11, String(v), '--fg', 'center', true);
    }, () => 'The sRGB curve from stored value to light. It sags under the straight line: ' + stored.value + ' stands for ' + percent(light(+stored.value)) + ' of full light.');
    const redrawBoard = picture(p, 'low', k => {
      const m = mix(), top = 8, tall = k.tall - 34, third = Math.floor((k.width - 20) / 6) * 2, left = 10, cell = 2;
      for (const x0 of [left, left + 2 * third]) {
        k.c.fillStyle = css([m.a, m.a, m.a]); k.c.fillRect(x0, top, third, tall);
        k.c.fillStyle = css([m.b, m.b, m.b]);
        for (let y = 0; y < tall; y += cell) for (let x = (y / cell) % 2 ? cell : 0; x < third; x += 2 * cell) k.c.fillRect(x0 + x, top + y, cell, cell);
      }
      k.c.fillStyle = css([m.result, m.result, m.result]); k.c.fillRect(left + third, top, third, tall);
      k.frame(left - 0.5, top - 0.5, 3 * third + 1, tall + 1, '--dim');
      k.text(left + third / 2, k.tall - 12, 'board', '--mute', 'center');
      k.text(left + 1.5 * third, k.tall - 12, 'flat ' + m.result, '--fg', 'center', true);
      k.text(left + 2.5 * third, k.tall - 12, 'board', '--mute', 'center');
    }, () => { const m = mix(); return 'A fine chequerboard of ' + m.a + ' and ' + m.b + ' on both sides of a flat patch of ' + m.result + ', which gives ' + percent(light(m.result)) + ' light where the board gives ' + percent(m.board) + '.'; });
    key(p, [['var(--v3-accent)', 'the sRGB curve', 1], ['var(--v3-alt)', 'your value', 1], ['var(--dim)', 'if numbers were light', 1]]);
    function draw() {
      const v = +stored.value, m = mix(), right = method.value === 'light';
      p.show(L.table(['What', 'Here'], [
        ['Light of the stored value ' + v, percent(light(v))],
        ['One number further adds', v < 255 ? (100 * (light(v + 1) - light(v))).toFixed(2) + ' % of full light' : 'nothing: 255 is the last'],
        ['Light of the board', percent(m.board)],
        ['Flat patch, average of ' + (right ? 'the light' : 'the numbers'), m.result + ', which is ' + percent(light(m.result)) + ' light']]),
      right ? 'Board and patch send out the same light. From a distance the seam disappears.' : 'The patch is too dark for its board. Look from a few steps away, or squint.');
      redrawCurve(); redrawBoard();
    }
    question(p, 'A chequerboard of red (200, 0, 0) and black is shrunk to one pixel by averaging light. What is its red value?', [
      ['100', 'That averages the stored values, not the light.'],
      ['200', 'Half the pixels give no light.'],
      ['146', 'Right. 200 is 0.578 of full light, half of that is 0.289, and 0.289 is stored as 146.'],
      ['74', 'That is light 0.289 read directly as a stored value.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-images-gamut ---------- */
  /** The colours of single wavelengths, by the fit of Wyman, Sloan and Shirley (2013) to the CIE 1931 curves. */
  const LOCUS = (() => {
    const bell = (w, middle, a, b) => { const t = (w - middle) * (w < middle ? a : b); return Math.exp(-0.5 * t * t); }, out = [];
    for (let w = 425; w <= 660; w += 5) {
      out.push(xy([0.362 * bell(w, 442.0, 0.0624, 0.0374) + 1.056 * bell(w, 599.8, 0.0264, 0.0323) - 0.065 * bell(w, 501.1, 0.0490, 0.0382),
        0.821 * bell(w, 568.8, 0.0213, 0.0247) + 0.286 * bell(w, 530.9, 0.0613, 0.0322),
        1.217 * bell(w, 437.0, 0.0845, 0.0278) + 0.681 * bell(w, 459.0, 0.0385, 0.0725)]));
    }
    return out;
  })();
  const PURE = { red: [1, 0, 0], blue: [0, 0, 1], white: [1, 1, 1] };
  W.imggamut = function (args) {
    const L = window.__v3lab, p = L.panel(args.title, args.about, 'images'), spaces = Object.entries(SPACES).map(([id, s]) => [id, s.name]);
    const colour = choose(p, 'Colour', [['red', 'pure red'], ['blue', 'pure blue'], ['white', 'white']], draw);
    const from = choose(p, 'The numbers are in', spaces, draw);
    const to = choose(p, 'Convert to', spaces, draw);
    from.value = 'p3';
    function look() {
      const rgb = PURE[colour.value], there = move(rgb, from.value, to.value);
      return { rgb, there, ok: inside(there), at: xy(apply(SPACES[from.value].xyz, rgb)), here: move(rgb, from.value, 'srgb') };
    }
    const redraw = picture(p, 'tall', k => {
      const s = look(), scale = (k.tall - 40) / 0.86, left = k.phone ? 26 : 34, bottom = k.tall - 24, X = v => left + v * scale, Y = v => bottom - v * scale;
      k.line([[X(0), Y(0.86)], [X(0), Y(0)], [X(0.76), Y(0)]], '--line', 1);
      [0.2, 0.4, 0.6].forEach(v => { k.text(X(v), bottom + 12, v.toFixed(1), '--mute', 'center'); k.text(X(0) - 4, Y(v), v.toFixed(1), '--mute', 'right'); });
      k.text(X(0.76), bottom + 12, 'x', '--mute', 'right'); k.text(X(0) - 4, Y(0.84), 'y', '--mute', 'right');
      k.line([...LOCUS, LOCUS[0]].map(([x, y]) => [X(x), Y(y)]), '--dim', 1);
      const corners = id => [[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 0, 0]].map(v => xy(apply(SPACES[id].xyz, v))).map(([x, y]) => [X(x), Y(y)]);
      k.line(corners('p3'), '--v3-alt', 2, [7, 4]);
      k.line(corners('srgb'), '--v3-accent', 2);
      const [wx, wy] = xy(apply(SPACES.srgb.xyz, [1, 1, 1]));
      k.dot(X(wx), Y(wy), 3, '--fg'); k.text(X(wx) + 8, Y(wy) + 1, 'D65', '--fg');
      const [px, py] = s.at;
      k.c.beginPath(); k.c.arc(X(px), Y(py), 8, 0, TURN); k.c.strokeStyle = k.color('--fg'); k.c.lineWidth = 2.5; k.c.stroke();
      // the swatch: what this page can show of the colour
      const w = k.phone ? 70 : 120, sx = k.phone ? k.width - w - 8 : X(0.76) + 40, sy = 24, out = !inside(s.here);
      k.swatch(sx, sy, w, w * 0.8, s.here.map(v => code(v)), out);
      k.text(sx, sy + w * 0.8 + 14, out ? 'clipped:' : 'as it is', out ? '--bad' : '--mute');
      if (out) k.text(sx, sy + w * 0.8 + 30, k.phone ? 'not in sRGB' : 'outside sRGB', '--bad');
    }, () => { const s = look(); return 'Chromaticity diagram with the sRGB triangle inside the Display P3 triangle, sharing the blue corner. A ring marks the chosen colour at x ' + s.at[0].toFixed(3) + ', y ' + s.at[1].toFixed(3) + '.'; });
    key(p, [['var(--v3-accent)', 'sRGB', 1], ['var(--v3-alt)', 'Display P3 (dashed)', 1], ['var(--dim)', 'pure wavelengths', 1]]);
    function draw() {
      const s = look(), name = SPACES[to.value].name;
      const high = s.there.some(v => +v.toFixed(3) > 1), low = s.there.some(v => +v.toFixed(3) < 0);
      const why = [high ? 'more than full' : '', low ? 'less than none' : ''].filter(Boolean).join(' and ');
      p.show(L.table(['What', 'Here'], [
        ['Numbers in ' + SPACES[from.value].name, triple(s.rgb.map(v => 255 * v))],
        ['x, y', s.at.map(v => v.toFixed(3)).join(', ')],
        ['Linear values in ' + name, triple(s.there, 3)],
        ['Stored in ' + name, triple(s.there.map(code)) + (s.ok ? '' : ', clipped')],
        ['The colour lies', (s.ok ? 'inside' : 'outside') + ' the gamut of ' + name]]),
      from.value === to.value ? 'Source and target are the same space, so nothing changes.'
        : s.ok ? 'All three linear values lie from 0 to 1. ' + name + ' can store this colour.'
          : colour.value === 'blue' ? 'The ring sits on the corner of the sRGB triangle, and the colour is still outside: ' + why + '. The diagram does not show brightness.'
            : 'It needs ' + why + '. ' + name + ' has no number for that.');
      redraw();
    }
    question(p, 'You tried red and blue. A Display P3 photo holds pure green. What happens in an sRGB file?', [
      ['It stays (0, 255, 0) and looks the same', 'Same numbers, other primary, other colour.'],
      ['It is clipped or remapped', 'Right. Some channel falls below 0 or above full, so the exact colour cannot be stored.'],
      ['It fits, both spaces have a green', 'Find P3’s green corner against the sRGB triangle.'],
      ['It becomes darker but exact', 'Scaling down does not move a point into the triangle.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-images-profile ---------- */
  W.imgprofile = function (args) {
    const L = window.__v3lab, p = L.panel(args.title, args.about, 'images'), START = { numbers: [255, 0, 0], label: 'srgb' };
    let state = START, said = 'This is where you start: pure red in sRGB.';
    const space = () => state.label || 'srgb';                                                  // no label is read as sRGB
    const linear = () => move(state.numbers.map(light), space(), 'srgb');
    function act(next, words) { state = next; said = words; draw(); }
    const row = h('div', { class: 'images-row' });
    p.controls.append(row);
    V.button(row, 'Assign Display P3', () => act({ numbers: state.numbers, label: 'p3' }, 'Assign: the numbers stayed, and the label is Display P3 now.'));
    V.button(row, 'Convert to Display P3', () => state.label === 'p3' ? act(state, 'Convert: it is in Display P3 already, so nothing had to change.')
      : act({ numbers: move(state.numbers.map(light), space(), 'p3').map(code), label: 'p3' }, 'Convert: numbers and label changed together' + (state.label ? '.' : '. Without a label the converter took them for sRGB.')));
    V.button(row, 'Remove the profile', () => act({ numbers: state.numbers, label: null }, 'Remove: the numbers stayed. A viewer that finds no label takes them for sRGB.'));
    V.button(row, 'Start again', () => act(START, 'Back to pure red in sRGB.'));
    const name = () => state.label ? SPACES[state.label].name : 'none';
    /** How far the colour is from the first one, in linear sRGB. Rounding to 8 bits moves it a little. */
    const kept = () => Math.max(...linear().map((v, i) => Math.abs(v - [1, 0, 0][i]))) < 0.02;
    const redraw = picture(p, 'mid', k => {
      const wide = k.phone ? 108 : 170, left = k.phone ? 8 : 30, tall = 62, top = 18, colour = linear(), out = !inside(colour);
      const middle = top + tall / 2, end = k.phone ? k.width - 96 : left + wide + 210, sw = k.phone ? 88 : 150;
      k.frame(left, top, wide, tall, '--dim', 1.5);
      k.text(left + wide / 2, top + 18, 'numbers', '--mute', 'center');
      k.text(left + wide / 2, top + 40, state.numbers.join(', '), '--fg', 'center', true);
      const ty = top + tall + 14;                                                               // the tag hangs from the box
      k.line([[left + wide / 2, top + tall], [left + wide / 2, ty]], '--dim', 1.5);
      k.c.setLineDash(state.label ? [] : [4, 4]); k.frame(left + 8, ty, wide - 16, 26, state.label ? '--v3-accent' : '--bad', 1.5); k.c.setLineDash([]);
      k.text(left + wide / 2, ty + 13, state.label ? name() : 'no label', state.label ? '--fg' : '--bad', 'center', true);
      const a = left + wide + 10, b = end - 10;
      k.line([[a, middle], [b, middle]], '--mute', 1.5); k.line([[b - 7, middle - 5], [b, middle], [b - 7, middle + 5]], '--mute', 1.5);
      k.text((a + b) / 2, middle - 12, k.phone ? 'read as' : 'a viewer reads it as', '--mute', 'center');
      k.text((a + b) / 2, middle + 14, SPACES[space()].name, '--fg', 'center');
      k.swatch(end, top, sw, tall, colour.map(code), out);
      k.text(end, ty + 13, out ? (k.phone ? 'clipped here' : 'more than sRGB: clipped') : 'fits into sRGB', out ? '--bad' : '--mute');
    }, () => 'A box with the numbers ' + state.numbers.join(', ') + ' and the label ' + name() + '. The viewer reads them as ' + SPACES[space()].name + '.' + (inside(linear()) ? '' : ' The colour lies outside sRGB, so the swatch is clipped and hatched.'));
    function draw() {
      const [x, y] = xy(apply(SPACES[space()].xyz, state.numbers.map(light)));
      p.show(L.table(['What', 'Here'], [['Stored numbers', triple(state.numbers)], ['Label', name()], ['Resulting x, y', x.toFixed(3) + ', ' + y.toFixed(3)], ['Colour', kept() ? 'as at the start' : 'changed']]), said);
      redraw();
    }
    question(p, 'An sRGB blue (0, 0, 255) is converted to Display P3 and stored as (0, 0, 245). Then the profile is removed. What do viewers who assume sRGB see?', [
      ['A greyer blue, as happened with red', 'Compare the two blue primaries in the table.'],
      ['The same blue hue, a little dimmer', 'Right. Both spaces have the same blue primary, so only the brightness is lost.'],
      ['Exactly the intended blue', 'The primary is the same, but 245 is read without the P3 matrix that gave it its brightness.'],
      ['A more saturated blue', 'Nothing moved the point outwards.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-images-develop ---------- */
  /** The few tags this lab needs, and the mosaic, from the bytes of the project's own file. */
  function openRaw(text) {
    const bytes = Uint8Array.from(atob(text), c => c.charCodeAt(0)), d = new DataView(bytes.buffer), first = d.getUint32(4, true), tags = {};
    for (let n = 0; n < d.getUint16(first, true); n++) {
      const at = first + 2 + 12 * n, tag = d.getUint16(at, true), kind = d.getUint16(at + 2, true), count = d.getUint32(at + 4, true);
      if (kind === 3) tags[tag] = d.getUint16(at + 8, true);
      else if (kind === 4) tags[tag] = d.getUint32(at + 8, true);
      else if (kind === 5 || kind === 10) {
        const place = d.getUint32(at + 8, true);
        tags[tag] = Array.from({ length: count }, (_, i) => d.getInt32(place + 8 * i, true) / d.getInt32(place + 8 * i + 4, true));
      }
    }
    const width = tags[256], tall = tags[257], rows = Array.from({ length: tall }, (_, y) => Array.from({ length: width }, (_, x) => d.getUint16(tags[273] + 2 * (y * width + x), true)));
    return { width, tall, rows, black: tags[50714], white: tags[50717], neutral: tags[50728], matrix: [0, 3, 6].map(i => tags[50721].slice(i, i + 3)) };
  }
  W.imgdevelop = function (args) {
    const L = window.__v3lab, p = L.panel(args.title, args.about, 'images'), raw = openRaw(args.raw);
    const back = inverse(times(raw.matrix, SPACES.srgb.xyz).map((row, i) => row.map(v => v / raw.neutral[i])));
    const black = toggle(p, 'Black level', false, draw), balance = toggle(p, 'White balance', false, draw), matrix = toggle(p, 'Matrix', false, draw), curve = toggle(p, 'Curve', false, draw);
    const SPOTS = [['White', 8, 8], ['Grey', 24, 8], ['Red', 8, 24]];
    let stages, developed;
    function develop() {
      const low = black.checked ? raw.black : 0;
      const plane = raw.rows.map(row => row.map(v => Math.max(0, (v - low) / (raw.white - low))));
      const even = plane.map((row, y) => row.map((v, x) => balance.checked ? Math.min(1, v / raw.neutral[filter(x, y)]) : v));
      const there = (x, y) => y >= 0 && y < raw.tall && x >= 0 && x < raw.width;
      const guess = (x, y, c) => {
        if (filter(x, y) === c) return even[y][x];
        for (const places of [EDGES, CORNERS]) {
          const found = places.filter(([dx, dy]) => there(x + dx, y + dy) && filter(x + dx, y + dy) === c).map(([dx, dy]) => even[y + dy][x + dx]);
          if (found.length) return found.reduce((a, b) => a + b) / found.length;
        }
      };
      const full = even.map((row, y) => row.map((_, x) => [0, 1, 2].map(c => guess(x, y, c))));
      const linear = full.map(row => row.map(v => matrix.checked ? apply(back, v) : v));
      developed = linear.map(row => row.map(v => v.map(q => curve.checked ? code(q) : Math.round(255 * limit(q)))));
      const sites = (rows, x, y) => [rows[y][x], rows[y][x + 1], rows[y + 1][x + 1]];             // three neighbours, one under each filter
      stages = [['raw', (x, y) => sites(raw.rows, x, y).join(' ')],
        [black.checked ? 'black level' : 'black level (off)', (x, y) => sites(plane, x, y).map(v => v.toFixed(3)).join(' ')],
        [balance.checked ? 'white balance' : 'white balance (off)', (x, y) => sites(even, x, y).map(v => v.toFixed(3)).join(' ')],
        [matrix.checked ? 'matrix' : 'matrix (off)', (x, y) => linear[y][x].map(v => fixed(v, 3)).join(' ')],
        [curve.checked ? 'curve' : 'curve (off)', (x, y) => developed[y][x].join(' ')]];
    }
    /** Draw rows of colours enlarged, without smoothing the pixels. */
    function enlarge(k, rows, x, y, w, t) {
      const small = document.createElement('canvas'), data = new ImageData(raw.width, raw.tall);
      rows.forEach((row, j) => row.forEach((rgb, i) => data.data.set([...rgb, 255], 4 * (j * raw.width + i))));
      small.width = raw.width; small.height = raw.tall;
      small.getContext('2d').putImageData(data, 0, 0);
      k.c.imageSmoothingEnabled = false;
      k.c.drawImage(small, x, y, w, t);
      k.frame(x - 0.5, y - 0.5, w + 1, t + 1, '--dim');
    }
    const redraw = picture(p, 'wide', k => {
      const gap = 14, w = Math.min((k.width - 20 - gap) / 2, (k.tall - 34) * 4 / 3), t = w * 3 / 4, left = 10, top = 28;
      k.text(left, 14, 'the file, untouched');
      k.text(left + w + gap, 14, k.phone ? 'developed so far' : 'developed as far as the switches say');
      enlarge(k, raw.rows.map((row, y) => row.map((v, x) => [0, 1, 2].map(c => c === filter(x, y) ? 255 * v / raw.white : 0))), left, top, w, t);
      enlarge(k, developed, left + w + gap, top, w, t);
    }, () => 'The mosaic of the raw file, dark and mostly green, and beside it the picture after ' + ([black, balance, matrix, curve].filter(c => c.checked).length || 'none') + ' of four steps. Its grey patch is ' + developed[8][24].join(', ') + '.');
    function draw() {
      develop();
      const [r, g, b] = developed[8][24], cast = Math.max(r, g, b) - Math.min(r, g, b), off = [[black, 'black level'], [balance, 'white balance'], [matrix, 'matrix'], [curve, 'curve']].filter(([c]) => !c.checked).map(([, n]) => n);
      p.show(L.table(['Stage', ...SPOTS.map(([n]) => n)], stages.map(([name, get]) => [name, ...SPOTS.map(([, x, y]) => get(x, y))])),
        !off.length ? 'All steps are on. The grey patch is grey, and the red patch reads (179, 48, 39).'
          : (cast > 8 ? 'The grey patch has a colour cast: its three numbers lie ' + cast + ' apart.' : 'The three numbers of the grey patch agree.') + ' Off: ' + off.join(', ') + '.');
      redraw();
    }
    question(p, 'Under a new lamp the grey card reads R 200, G 240, B 130, and black is 64. Which gains make it grey?', [
      ['R 1.2, G 1, B 1.85', 'Subtract the black level first.'],
      ['R 0.77, G 1, B 0.375', 'Inverted: the weak channels need more, not less.'],
      ['R 1.29, G 1, B 2.67', 'Right. 176 / 136 is 1.29, and 176 / 66 is 2.67.'],
      ['None, raw is already balanced', 'Raw is what the filters caught.']]);
    draw();
    return p.root;
  };

  /* ---------- lab-images-hdr ---------- */
  const ROOM = [['shadow', 0.004], ['wall', 0.05], ['face', 0.6], ['paper', 4], ['window', 40]], SHOTS = [['1', 1], ['1/8', 1 / 8], ['1/64', 1 / 64]];
  W.imghdr = function (args) {
    const L = window.__v3lab, p = L.panel(args.title, args.about, 'images');
    const used = choose(p, 'Exposures', [['0', 'only 1'], ['1', 'only 1/8'], ['2', 'only 1/64'], ['all', 'all three, merged']], draw);
    const tone = choose(p, 'Shown by', [['clip', 'cutting off above 1'], ['max', 'dividing by the largest'], ['reinhard', 'Reinhard’s curve']], draw);
    const read = (l, i) => Math.round(limit(l * SHOTS[i][1]) * FULL);
    function look() {
      const rows = ROOM.map(([name, l]) => {
        const reads = SHOTS.map((_, i) => read(l, i)), clear = reads.findIndex(v => v < FULL), i = used.value !== 'all' ? +used.value : clear < 0 ? 2 : clear;
        return { name, l, reads, i, full: reads[i] === FULL, value: reads[i] / FULL / SHOTS[i][1] };
      });
      const top = Math.max(...rows.map(r => r.value)), seen = rows.filter(r => r.value > 0);          // the logarithm of 0 does not exist
      const middle = Math.exp(seen.reduce((sum, r) => sum + Math.log(r.value), 0) / seen.length);
      rows.forEach(r => { const s = 0.18 / middle * r.value; r.out = code(tone.value === 'clip' ? r.value : tone.value === 'max' ? r.value / top : s / (1 + s)); });
      return rows;
    }
    const redraw = picture(p, 'mid', k => {
      const rows = look(), left = 10, wide = (k.width - 20) / rows.length, top = 46, t = k.tall - top - 28;
      rows.forEach((r, i) => {
        const x = left + i * wide, mid = x + wide / 2;
        k.text(mid, 14, r.name, '--fg', 'center');
        k.text(mid, 32, (k.phone ? '' : 'light ') + r.l, '--mute', 'center');
        k.swatch(x + 3, top, wide - 6, t, [r.out, r.out, r.out]);
        k.text(mid, k.tall - 12, String(r.out), '--fg', 'center', true);
      });
    }, () => 'Five patches from dark to bright and the 8-bit value each is shown with: ' + look().map(r => r.name + ' ' + r.out).join(', ') + '.');
    function draw() {
      const rows = look(), outs = rows.map(r => r.out), full = rows.filter(r => r.full).map(r => r.name);
      const same = [0, 1, 2, 3].filter(i => outs[i] === outs[i + 1]).map(i => rows[i].name + ' and ' + rows[i + 1].name);
      p.show(L.table(['Patch', ...SHOTS.map(([n]) => n), 'Light found', 'Shown'], rows.map(r => [r.name, ...r.reads, (r.value < 1 ? r.value.toFixed(r.value < 0.1 ? 4 : 3) : num(r.value, 1)) + (r.full ? ' or more' : ''), r.out])),
        (full.length ? 'Clipped in this exposure: ' + full.join(' and ') + '. No way of showing brings back what was not measured. ' : used.value === 'all' ? 'Merged: each patch comes from the longest exposure in which it did not clip. ' : 'Nothing clips, but the dark patches rest on very few steps. ')
        + (same.length ? 'Shown alike: ' + same.join(', ') + '.' : 'All five are shown as different values' + (outs[0] === 0 ? ', the shadow as plain black.' : '.')));
      redraw();
    }
    question(p, 'Two lamps of light 80 and 200 join the scene. Which extra exposure measures both?', [
      ['1/128', '200 / 128 is above 1: the brighter lamp still clips.'],
      ['8', 'A longer exposure clips sooner.'],
      ['None, Reinhard’s curve will separate them', 'A curve cannot supply a measurement that was never taken.'],
      ['1/256', 'Right. They read 320 and 799.']]);
    draw();
    return p.root;
  };
})();
