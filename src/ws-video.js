/* Synthetic pictures and clocks for Video: Frames and Codecs. */
(function () {
  'use strict';
  const { h } = window.__core, widgets = window.__widgets, L = window.__v3lab;
  const number = value => String(Math.round(value * 100) / 100);
  const count = (n, word) => n + ' ' + word + (n === 1 ? '' : 's');
  const integers = length => Array.from({ length }, (_, i) => i);

  function choice(panel, label, options, draw) {
    const input = L.choose(panel.controls, label, options, draw);
    input.setAttribute('aria-label', label);
    return input;
  }

  function question(panel, prompt, answers) {
    const group = h('fieldset', { class: 'video-question' }, [h('legend', { text: prompt })]);
    const status = h('p', { class: 'video-reply', role: 'status' });
    const order = [...answers];
    for (let i = order.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [order[i], order[j]] = [order[j], order[i]];
    }
    const options = order.map(([answer, feedback], i) => {
      const input = h('input', { type: 'radio', name: prompt, value: i });
      group.append(h('label', {}, [input, h('span', { text: answer })]));
      input.addEventListener('change', () => { status.textContent = ''; });
      return { input, feedback };
    });
    L.button(group, 'Check', () => {
      const picked = options.find(option => option.input.checked);
      status.textContent = picked ? picked.feedback : 'Choose an answer first.';
    });
    group.append(status);
    panel.root.append(group);
  }

  function graph(panel, paint) {
    const picture = L.graph(panel, 'Model', (ctx, width, height, colour) => {
      paint({
        width, height,
        box(x, y, w, h, ink, alpha = 1) {
          ctx.globalAlpha = alpha;
          ctx.fillStyle = colour(ink);
          ctx.fillRect(x, y, w, h);
          ctx.globalAlpha = 1;
        },
        text(value, x, y, align = 'left') {
          ctx.fillStyle = colour('--fg');
          ctx.font = '12px ' + colour('--font-ui');
          ctx.textBaseline = 'middle';
          ctx.textAlign = align;
          ctx.fillText(value, x, y);
        },
        line(x, y, toX, toY, ink = '--line') {
          ctx.strokeStyle = colour(ink);
          ctx.beginPath();
          ctx.moveTo(x, y);
          ctx.lineTo(toX, toY);
          ctx.stroke();
        },
      });
    });
    return description => {
      picture.canvas.setAttribute('aria-label', description);
      picture.redraw();
    };
  }

  function panel(args) {
    return L.panel(args.title, args.about, 'video');
  }

  widgets.vidmotion = args => {
    const p = panel(args);
    const fps = choice(p, 'Frame rate', [12, 24, 48].map(n => [n, n + ' fps']), draw);
    const speed = choice(p, 'Speed', [[240, '240 px/s'], [960, '960 px/s']], draw);
    const shutter = choice(p, 'Shutter', [[0.5, 'Half a frame'], [1, 'Whole frame']], draw);
    const preference = matchMedia('(prefers-reduced-motion: reduce)');
    let frame = 0, started = null, animation = 0;
    const jump = () => +speed.value / +fps.value;
    const smear = () => jump() * +shutter.value;
    const paint = graph(p, kit => {
      const left = 16, axis = kit.width - 2 * left, scale = axis / 960;
      kit.text('Positions sampled in one second', left, 20);
      for (const i of integers(+fps.value)) {
        const x = left + i * jump() * scale;
        kit.box(x, 43, Math.max(1, smear() * scale), 25, i === frame ? '--accent' : '--dim', i === frame ? 1 : 0.4);
      }
      kit.line(left, 78, left + axis, 78, '--mute');
      kit.text('0 px', left, 98);
      kit.text('960 px', left + axis, 98, 'right');
      kit.text('Two adjacent exposures, enlarged', left, 126);
      const enlarged = Math.min(1.5, axis / (2 * jump()));
      for (const i of [0, 1]) {
        const x = left + i * jump() * enlarged;
        kit.box(x, 145, Math.max(1, smear() * enlarged), 22, '--accent');
        kit.line(x, 168, x, 184, '--mute');
      }
    });
    const play = L.button(p.controls, 'Play', () => {
      if (animation) {
        stop();
        draw();
      } else {
        started = null;
        animation = requestAnimationFrame(tick);
        play.textContent = 'Stop';
      }
    });
    function stop() {
      cancelAnimationFrame(animation);
      animation = 0;
      play.textContent = 'Play';
    }
    function motionPreference() {
      if (preference.matches) {
        stop();
        play.remove();
        draw();
      } else if (!play.isConnected) {
        p.controls.append(play);
      }
    }
    function tick(time) {
      started ??= time;
      frame = Math.min(+fps.value - 1, Math.floor((time - started) * +fps.value / 1000));
      paint(description());
      if (time - started < 1000) animation = requestAnimationFrame(tick);
      else stop();
    }
    function description() {
      return 'Frame ' + frame + ' of the exposure strip. ' + count(+fps.value, 'frame') +
        '. Jump ' + number(jump()) + ' pixels. Smear ' + number(smear()) + ' pixels.';
    }
    function draw() {
      frame = 0;
      paint(description());
      const positions = integers(4).map(i => number(i * jump())).join(', ');
      p.show('Jump ' + number(jump()) + ' px. Smear ' + number(smear()) + ' px.',
        'First four positions: ' + positions + ' px. Shutter open ' + number(1000 * +shutter.value / +fps.value) + ' ms per frame.');
    }
    preference.addEventListener('change', motionPreference);
    window.__onLeave(() => {
      stop();
      preference.removeEventListener('change', motionPreference);
    });
    motionPreference();
    draw();
    question(p, 'An object moves at 600 px/s, filmed at 25 frames a second, shutter open half of each frame. How long is the smear?', [
      ['12 px', 'Right. The exposure lasts 1/50 s, so the object travels 12 px.'],
      ['24 px', 'That is the jump. The shutter was open for half of it.'],
      ['6 px', 'Halve once, not twice.'],
      ['0 px', 'It moves while the shutter is open.'],
    ]);
    return p.root;
  };

  function fields(offset, method) {
    const make = time => integers(16).map(y => integers(32).map(x =>
      Number((x >= 4 + offset * time && x < 10 + offset * time) || y === 11)));
    const a = make(0), b = make(1);
    const woven = a.map((row, y) => y % 2 === 0 ? row : b[y]);
    if (method === 'weave') return [woven];
    if (method === 'blend') {
      return [woven.map((row, y) => row.map((v, x) => (v + woven[Math.min(y + 1, 15)][x]) / 2))];
    }
    return [a, b].map((field, parity) => field.map((row, y) => {
      if (y % 2 === parity) return row;
      const above = field[y === 0 ? 1 : y - 1], below = field[y === 15 ? 14 : y + 1];
      return row.map((_, x) => Math.floor((above[x] + below[x]) / 2));
    }));
  }

  widgets.vidfields = args => {
    const p = panel(args);
    const offset = choice(p, 'Movement', [0, 1, 2, 4].map(n => [n, count(n, 'column') + ' per field']), draw);
    const method = choice(p, 'Method', [['weave', 'Weave'], ['bob', 'Bob'], ['blend', 'Blend']], draw);
    offset.value = '2';
    const paint = graph(p, kit => {
      const pictures = fields(+offset.value, method.value);
      const cell = Math.min(9, (kit.width - 28) / (32 * pictures.length), (kit.height - 38) / 16);
      const stride = 32 * cell + 12;
      pictures.forEach((rows, n) => {
        const left = (kit.width - (stride * pictures.length - 12)) / 2 + n * stride;
        const top = 28;
        kit.text(pictures.length === 2 ? ['Even field', 'Odd field'][n] : method.selectedOptions[0].text, left, 15);
        rows.forEach((row, y) => row.forEach((v, x) => {
          kit.box(left + x * cell, top + y * cell, cell - 0.5, cell - 0.5,
            v ? (y === 11 && (n === 1 || pictures.length === 1) ? '--warn' : '--accent') : '--line', v || 1);
        }));
      });
    });
    function draw() {
      const evidence = {
        weave: 'Weave keeps row 11 and combines the two positions on alternate rows.',
        bob: 'Only the odd field captured row 11. The even still loses the line.',
        blend: 'Blend averages neighbouring rows, spreading row 11 and softening the moving edge.',
      }[method.value];
      const position = 'Even field starts at column 4, odd field at column ' + (4 + +offset.value) + '.' +
        (+offset.value ? '' : ' Nothing moves, so no edge is torn.');
      paint(position + ' ' + evidence);
      p.show(position, evidence);
    }
    draw();
    question(p, 'A car crosses 500 pixels a second in 50-field video. After weaving, how far apart is its edge on one line and the next?', [
      ['10 px', 'Right. The edge moves 500 ÷ 50 = 10 px between fields.'],
      ['20 px', 'Neighbouring lines are one field apart, not one frame.'],
      ['0 px', 'Weave restores place, not time.'],
      ['500 px', 'That is a whole second of travel.'],
    ]);
    return p.root;
  };

  function modelGop(spacing, bidirectional) {
    const frames = integers(24);
    const kinds = frames.map(i => {
      const position = i % spacing;
      if (!position) return 'I';
      return !bidirectional || position % 3 === 0 || position === spacing - 1 ? 'P' : 'B';
    });
    const refs = frames.map(i => {
      if (kinds[i] === 'I') return [];
      const prior = kinds.slice(0, i).findLastIndex(kind => kind !== 'B');
      if (kinds[i] === 'P') return [prior];
      const next = i + 1 + kinds.slice(i + 1).findIndex(kind => kind !== 'B');
      return [prior, next];
    });
    function chain(i, found = new Set()) {
      if (!found.has(i)) {
        refs[i].forEach(ref => chain(ref, found));
        found.add(i);
      }
      return found;
    }
    return { frames, kinds, refs, chain, order: [...new Set(frames.flatMap(i => [...chain(i)]))] };
  }

  widgets.vidgop = args => {
    const p = panel(args);
    const spacing = choice(p, 'Key frame spacing', [4, 12, 24], draw);
    const bframes = choice(p, 'B-frames', [['off', 'Off'], ['on', 'On']], draw);
    const shown = choice(p, 'Frame shown', integers(24), draw);
    const lost = choice(p, 'Frame lost', [['none', 'None'], ...integers(24)], draw);
    let model, needed, spoiled;
    const paint = graph(p, kit => {
      const across = kit.width < 480 ? 8 : 12, step = (kit.width - 24) / across;
      const x = i => 12 + (i % across + 0.5) * step;
      const y = i => 36 + Math.floor(i / across) * 54;
      const selected = +shown.value;
      model.frames.forEach(i => {
        kit.box(x(i) - step / 2 + 2, y(i) - 11, step - 4, 25,
          spoiled.includes(i) ? '--bad' : needed.has(i) ? '--accent' : '--line', 0.3);
        kit.text(i + ' ' + model.kinds[i], x(i), y(i) + 1, 'center');
      });
      for (const ref of model.refs[selected]) {
        const fromX = x(ref), fromY = y(ref) + 16, toX = x(selected), toY = y(selected) + 16;
        const lane = Math.max(fromY, toY) + 10;
        kit.line(fromX, fromY, fromX, lane, '--mute');
        kit.line(fromX, lane, toX, lane, '--mute');
        kit.line(toX, lane, toX, toY, '--mute');
        kit.line(toX, toY, toX - 4, toY + 4, '--mute');
        kit.line(toX, toY, toX + 4, toY + 4, '--mute');
      }
    });
    function draw() {
      model = modelGop(+spacing.value, bframes.value === 'on');
      needed = model.chain(+shown.value);
      spoiled = model.frames.filter(i => model.chain(i).has(+lost.value));
      const bytes = model.kinds.reduce((sum, kind) => sum + { I: 100, P: 30, B: 15 }[kind], 0);
      const direct = model.refs[+shown.value].join(', ') || 'none';
      paint('Frame types in display order. Frame ' + shown.value + ' depends directly on ' + direct +
        '. Its decode chain is ' + [...needed].join(', ') + '.');
      p.show('Invented sizes: I = 100, P = 30, B = 15 bytes. Total ' + bytes + ' bytes.',
        'Frame ' + shown.value + ' references: ' + direct + '. Decode ' + count(needed.size, 'frame') +
        ' in order: ' + [...needed].join(', ') + '.',
        'Stored order: ' + model.order.join(', ') + '.',
        'Spoiled frames: ' + (spoiled.join(', ') || 'none') + '.',
        'Display order: ' + model.kinds.map((kind, i) => i + ' ' + kind).join(', ') + '.');
    }
    draw();
    question(p, 'A file has a key frame every 90 frames from frame 0, and only P-frames between. How many frames are decoded to show frame 250?', [
      ['71', 'Right. Decode frames 180 through 250 inclusive.'],
      ['251', 'Start at the last key frame.'],
      ['70', 'Count both ends.'],
      ['161', 'A later key frame is at 180.'],
    ]);
    return p.root;
  };

  function greyFrame(frame) {
    return integers(768).map(i => {
      const x = i % 32, y = Math.floor(i / 32);
      const left = 2 * (frame - 4) + 4;
      if (frame >= 4 && frame < 8 && y >= 8 && y < 16 && x >= left && x < left + 8) return 250;
      const value = 40 + 4 * x + 2 * y + (x * 7 + y * 13) % 23;
      return frame >= 8 ? 255 - value : value;
    });
  }

  function toyEncode(original, reference, step) {
    const levels = original.map((pixel, i) => {
      const delta = pixel - reference[i];
      return Math.sign(delta) * Math.ceil(Math.abs(delta) / step - 0.5);
    });
    const decoded = levels.map((level, i) => Math.min(255, Math.max(0, reference[i] + level * step)));
    let bits = 0;
    for (let y = 0; y < 24; y += 4) {
      for (let x = 0; x < 32; x += 4) {
        const block = integers(16).map(i => levels[(y + Math.floor(i / 4)) * 32 + x + i % 4]);
        bits++;
        if (block.some(Boolean)) {
          for (const n of block) {
            const signed = n > 0 ? 2 * n - 1 : -2 * n;
            bits += 2 * Math.floor(Math.log2(signed + 1)) + 1;
          }
        }
      }
    }
    const error = decoded.reduce((sum, pixel, i) => sum + Math.abs(pixel - original[i]), 0) / 768;
    return { decoded, bytes: Math.ceil(bits / 8), error, step };
  }

  widgets.vidsize = args => {
    const p = panel(args);
    const rule = choice(p, 'Encoding rule', [
      ...[4, 16, 64].map(n => ['step:' + n, 'Fixed step ' + n]),
      ...[150, 250, 500].map(n => ['budget:' + n, n + ' bytes at most']),
    ], draw);
    const selection = choice(p, 'Frame shown', integers(12), draw);
    const originals = integers(12).map(greyFrame);
    let frames;
    const paint = graph(p, kit => {
      const i = +selection.value, cell = Math.max(1, Math.floor(Math.min(6, (kit.width - 32) / 64, (kit.height - 34) / 24)));
      [originals[i], frames[i].decoded].forEach((pixels, n) => {
        const left = Math.floor((kit.width - 64 * cell - 12) / 2) + n * (32 * cell + 12);
        kit.text(n ? 'Decoded' : 'Original', left, 16);
        pixels.forEach((value, index) => {
          const x = left + index % 32 * cell, y = 30 + Math.floor(index / 32) * cell;
          kit.box(x, y, cell, cell, '--video-pixel-black');
          kit.box(x, y, cell, cell, '--video-pixel-white', value / 255);
        });
      });
    });
    function draw() {
      const [mode, amount] = rule.value.split(':');
      let reference = Array(768).fill(128);
      frames = originals.map(original => {
        let result;
        const choices = mode === 'step' ? [+amount] : [1, 2, 4, 8, 16, 32, 64, 128];
        for (const step of choices) {
          result = toyEncode(original, reference, step);
          if (mode === 'step' || result.bytes <= +amount) break;
        }
        reference = result.decoded;
        return result;
      });
      const i = +selection.value, sample = frames[i];
      const evidence = 'Frame ' + i + ': ' + sample.bytes + ' bytes, mean absolute pixel error ' + sample.error.toFixed(1) + '.';
      paint('Original and decoded grey thumbnails. ' + evidence);
      const rows = frames.map(({ bytes, error, step }, n) => [n, bytes, error.toFixed(1), step]);
      const content = [evidence, h('div', { class: 'video-table' }, [L.table(['Frame', 'Bytes', 'Error', 'Step'], rows)])];
      if (rule.value === 'budget:150') {
        content.push('A finer step for the whole picture costs too much. This toy cannot mend just part of it, so the still frames keep their error.');
      }
      p.show(...content);
    }
    draw();
    question(p, 'Snow starts to fall before a still house. The encoder holds quality constant. What happens?', [
      ['The bit rate rises a lot. Quality stays about the same.', 'Right. The flakes leave more changes to describe at the same fidelity.'],
      ['Same bit rate, worse picture', 'That is what holding the bit rate does.'],
      ['Almost no change', 'Every moving flake is a new difference.'],
      ['The bit rate falls', 'The encoder has to store the flakes.'],
    ]);
    return p.root;
  };

  widgets.vidsync = args => {
    const p = panel(args);
    const start = choice(p, 'Sound at start', [[-200, '200 ms early'], [-100, '100 ms early'], [0, 'In step'],
      [40, '40 ms late'], [100, '100 ms late']], draw);
    const ppm = choice(p, 'Sound clock fast by', [50, 200, 1000].map(n => [n, n + ' ppm']), draw);
    const minutes = choice(p, 'Elapsed time', [1, 10, 60].map(n => [n, count(n, 'minute')]), draw);
    const gap = () => +start.value + +minutes.value * 60 * +ppm.value / 1000;
    const describeGap = () => gap() === 0 ? 'In step' : number(Math.abs(gap())) + ' ms ' + (gap() < 0 ? 'early' : 'late');
    const paint = graph(p, kit => {
      const left = 72, right = kit.width - 16, middle = (left + right) / 2;
      const interval = Math.max(200, Math.abs(gap()) + 40);
      const x = ms => middle + ms * (right - left) / (2 * interval);
      for (const [row, label, delta, ink] of [[0, 'Picture', 0, '--mute'], [1, 'Sound', gap(), '--accent']]) {
        const y = 58 + row * 55;
        kit.text(label, 12, y);
        kit.line(left, y, right, y);
        for (let offset = -interval; offset <= interval; offset += interval / 4) {
          kit.line(x(offset), y - 4, x(offset), y + 4, '--mute');
        }
        kit.box(x(delta) - 2, y - 11, 4, 22, ink);
      }
      kit.text('Early', left, 148);
      kit.text('Late', right, 148, 'right');
      kit.line(middle, 38, middle, 131, '--line');
    });
    function draw() {
      const value = gap(), magnitude = Math.abs(value);
      const noticed = value < 0 ? 45 : 125, limit = value < 0 ? 90 : 185;
      const verdict = magnitude >= limit ? 'too much. Viewers no longer accept it'
        : magnitude >= noticed ? 'viewers notice it, but still accept it' : 'viewers do not notice it';
      paint('Two track ticks on a shared timeline. Sound: ' + describeGap() + '.');
      p.show(describeGap() + ' (' + number(magnitude / 40) + ' frames at 25 fps).',
        'After ' + count(+minutes.value, 'minute') + ' the fast clock has moved the sound ' + number(value - +start.value) + ' ms later than at the start.',
        'By the average limits in ITU-R BT.1359: ' + verdict + '.');
    }
    draw();
    question(p, 'A recorder’s sound clock runs 100 parts in a million fast. It starts in step, and playback uses the nominal rate. After 40 minutes, where is the sound?', [
      ['240 ms late', 'Right. The extra samples take 240 ms to play at the nominal rate.'],
      ['240 ms early', 'Too many samples take longer to play.'],
      ['24 ms late', 'One part in ten thousand of 2,400 s is 0.24 s.'],
      ['Still in step', 'The file trusts the clock that was wrong.'],
    ]);
    return p.root;
  };
})();
