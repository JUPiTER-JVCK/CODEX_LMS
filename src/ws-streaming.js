/* Offline models of streaming. Changing a control redraws a still picture. */
(function () {
  'use strict';
  const { h } = window.__core, L = window.__v3lab, widgets = window.__widgets;
  const text = value => String(Math.round(value * 100) / 100);

  function choice(p, label, options, change) {
    const input = L.choose(p.controls, label, options, change);
    input.setAttribute('aria-label', label);
    return input;
  }

  function question(p, prompt, answers) {
    const group = h('fieldset', { class: 'streaming-question' }, [h('legend', { text: prompt })]);
    const status = h('p', { class: 'streaming-reply', role: 'status' });
    const order = [...answers];
    for (let i = order.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [order[i], order[j]] = [order[j], order[i]];
    }
    const options = order.map(([answer, reply], i) => {
      const input = h('input', { type: 'radio', name: prompt, value: i });
      input.addEventListener('change', () => { status.textContent = ''; });
      group.append(h('label', {}, [input, h('span', { text: answer })]));
      return { input, reply };
    });
    L.button(group, 'Check', () => {
      const selected = options.find(option => option.input.checked);
      status.textContent = selected ? selected.reply : 'Choose an answer first.';
    });
    group.append(status);
    p.root.append(group);
  }

  function plot(p, paint) {
    const picture = L.graph(p, 'Model', (ctx, width, height, color) => {
      paint({
        width, height,
        box(x, y, w, h, token, alpha = 1) {
          ctx.fillStyle = color(token);
          ctx.globalAlpha = alpha;
          ctx.fillRect(x, y, w, h);
          ctx.globalAlpha = 1;
        },
        label(words, x, y, align = 'left') {
          ctx.font = '12px ' + color('--font-ui');
          ctx.fillStyle = color('--fg');
          ctx.textAlign = align;
          ctx.textBaseline = 'middle';
          ctx.fillText(words, x, y);
        },
        line(points, token = '--line') {
          ctx.strokeStyle = color(token);
          ctx.beginPath();
          points.forEach(([x, y], i) => { if (i) ctx.lineTo(x, y); else ctx.moveTo(x, y); });
          ctx.stroke();
        },
      });
    });
    return description => {
      picture.canvas.setAttribute('aria-label', description);
      picture.redraw();
    };
  }

  function table(headers, rows) {
    return h('div', { class: 'streaming-data' }, [L.table(headers, rows)]);
  }

  function bufferModel(film, link, threshold, dip) {
    const trace = [0];
    let held = 0, began = null, stopped = 0, stalls = 0, playing = false;
    for (let second = 0; second < 60; second++) {
      held += (dip && second >= 10 && second < 20 ? 1 : link) / film;
      if (!playing && held >= threshold - 1e-9) {
        playing = true;
        began ??= second + 1;
      } else if (playing && held < 1 - 1e-9) {
        playing = false;
        stalls++;
      }
      if (playing) held = Math.max(0, held - 1);
      else stopped++;
      trace.push(held);
    }
    return { trace, began, stopped, stalls };
  }

  widgets.strbuffer = args => {
    const p = L.panel(args.title, args.about, 'streaming');
    const rates = values => values.map(n => [n, n + ' Mbit/s']);
    const film = choice(p, 'Film rate', rates([2, 3, 6]), draw);
    const link = choice(p, 'Link rate', rates([2, 4, 8]), draw);
    const threshold = choice(p, 'Play after storing', [2, 5, 10].map(n => [n, n + ' s']), draw);
    const dip = choice(p, 'Ten-second dip', [['off', 'Off'], ['on', 'On']], draw);
    let result;
    const picture = plot(p, kit => {
      const left = 54, right = kit.width - 18, bottom = kit.height - 29, top = 33;
      const max = Math.max(+threshold.value, Math.ceil(Math.max(...result.trace)));
      const x = second => left + (right - left) * second / 60;
      const y = size => bottom - (bottom - top) * size / max;
      if (dip.value === 'on') kit.box(x(10), top, x(20) - x(10), bottom - top, '--warn', 0.14);
      kit.line([[left, top], [left, bottom], [right, bottom]], '--mute');
      kit.line([[left, y(+threshold.value)], [right, y(+threshold.value)]], '--dim');
      kit.line(result.trace.map((size, i) => [x(i), y(size)]), '--accent');
      kit.label('Seconds of film stored', left, 15);
      kit.label(max + ' s', left - 6, top, 'right');
      kit.label('0', left - 6, bottom, 'right');
      kit.label('0 s', left, bottom + 15);
      kit.label('60 s', right, bottom + 15, 'right');
    });
    function draw() {
      result = bufferModel(+film.value, +link.value, +threshold.value, dip.value === 'on');
      const start = result.began === null ? 'Playback never starts in the modelled minute.'
        : 'Playback starts in second ' + result.began + '.';
      const stopped = 'Stalls: ' + result.stalls + '. Seconds without a picture: ' + result.stopped + '.';
      const snapshots = [10, 20, 30, 40, 50, 60].map(second => [second, text(result.trace[second])]);
      picture('Playback buffer over 60 seconds. ' + start + ' ' + stopped +
        ' Store at each ten-second mark: ' + snapshots.map(row => row[1] + ' s').join(', ') + '.');
      p.show(start, stopped, table(['Elapsed (s)', 'Film stored (s)'], snapshots));
    }
    film.value = 3;
    link.value = 4;
    threshold.value = 5;
    dip.value = 'on';
    draw();
    question(p, 'A 5 Mbit/s film plays over a steady 4 Mbit/s link. It starts with 10 s stored. After about how many seconds of play is the store empty?', [
      ['50 s', 'Right. The store loses 0.2 s per second, so 10 ÷ 0.2 = 50.'],
      ['10 s', 'The download goes on while you watch, adding 0.8 s each second.'],
      ['12.5 s', 'You divided by what arrives. Divide by what is lost each second, 0.2.'],
      ['Never', 'The link is slower than the film. It loses ground every second.'],
    ]);
    return p.root;
  };

  const throughputs = [8, 8, 2, 2, 8, 8];
  const renditions = [6, 3, 1];

  function abrModel(mode, value) {
    let store = 0;
    return throughputs.map((speed, i) => {
      const budget = value / 100 * (throughputs[i - 1] ?? 0);
      const rate = mode === 'pin' ? value : renditions.find(n => n <= budget + 1e-9) ?? 1;
      const took = rate * 4 / speed;
      const stall = i ? Math.max(0, took - store) : 0;
      store = i ? Math.max(0, store - took) + 4 : 4;
      return [rate, took, store, stall];
    });
  }

  widgets.strabr = args => {
    const p = L.panel(args.title, args.about, 'streaming');
    const rule = choice(p, 'Rendition rule', [
      ...[50, 80, 150].map(n => ['share:' + n, n + '% of last speed']),
      ...[1, 3, 6].map(n => ['pin:' + n, 'Pin ' + n + ' Mbit/s']),
    ], draw);
    let rows;
    const picture = plot(p, kit => {
      const left = 16, stride = (kit.width - left * 2) / 6, bottom = kit.height - 29;
      const barHeight = value => value / 8 * (bottom - 42);
      kit.label('Link speed and chosen rate (Mbit/s)', left, 16);
      throughputs.forEach((speed, i) => {
        const x = left + i * stride, rate = rows[i][0], bar = Math.min(16, stride / 3);
        kit.box(x + 3, bottom - barHeight(speed), bar, barHeight(speed), '--mute', 0.65);
        kit.box(x + 5 + bar, bottom - barHeight(rate), bar, barHeight(rate), '--accent');
        kit.label('' + (i + 1), x + 4 + bar, bottom + 14, 'center');
      });
    });
    function draw() {
      const [mode, value] = rule.value.split(':');
      rows = abrModel(mode, +value);
      picture('For segments one to six, link rates are ' + throughputs.join(', ') +
        ' and chosen rates are ' + rows.map(row => row[0]).join(', ') + ' Mbit/s.');
      p.show('Grey bars show the speed while each segment downloads. The highlighted bars show the chosen rates.',
        table(['Piece', 'Rate (Mbit/s)', 'Fetch (s)', 'Stored (s)', 'Stall (s)'],
          rows.map((row, i) => [i + 1, ...row.map(text)])));
    }
    draw();
    question(p, 'The last segment arrived at 7 Mbit/s. The player uses 80% of that. Which of 1, 3 and 6 Mbit/s does it ask for next?', [
      ['3', 'Right. The budget is 5.6 Mbit/s, so the highest rendition that fits is 3.'],
      ['6', 'Under the measured 7, but above 80% of it, 5.6.'],
      ['1', 'The budget is 5.6. A rendition of 3 fits under it.'],
      ['5.6', 'Only the listed renditions exist. 5.6 is the budget.'],
    ]);
    return p.root;
  };

  widgets.strlive = args => {
    const p = L.panel(args.title, args.about, 'streaming');
    const segment = choice(p, 'Segment length', [2, 4, 6].map(n => [n, n + ' s']), draw);
    const parts = choice(p, 'Partial segments', [['off', 'Off'], ['on', 'On, 1 s each']], draw);
    const model = () => {
      const piece = parts.value === 'on' ? 1 : +segment.value;
      return { piece, min: 2 + 3 * piece, max: 2 + 4 * piece };
    };
    const picture = plot(p, kit => {
      const { piece, min, max } = model();
      const left = 16, step = (kit.width - 2 * left) / max;
      const ink = ['--accent', '--warn', '--ok', '--dim'];
      kit.label('Smallest delay: ' + min + ' s', left, 24);
      kit.label('Largest delay: ' + max + ' s', left, 95);
      for (const [row, age] of [[0, 0], [1, piece]]) {
        let x = left;
        [1, age, 3 * piece, 1].forEach((n, i) => {
          if (n) {
            kit.box(x, 38 + 70 * row, n * step, 26, ink[i], 0.8);
            x += n * step;
          }
        });
      }
      ['Encoding', 'Age', 'Held back', 'Network'].forEach((name, i) => {
        const x = left + [0, 0.25, 0.45, 0.75][i] * (kit.width - 2 * left);
        kit.box(x, 152, 10, 10, ink[i], 0.8);
        kit.label(name, x + 15, 158);
      });
    });
    function draw() {
      const { piece, min, max } = model();
      picture('Delay breakdown. Encoding and network take one second each, age takes zero to ' + piece +
        ' seconds, and the hold-back takes ' + 3 * piece + ' seconds. Total ' + min + ' to ' + max + ' seconds.');
      p.show(min + ' to ' + max + ' s behind the camera.',
        text(60 / piece) + ' fetches and at least ' + text(60 / +segment.value) + ' key frames per minute.',
        table(['Share of delay', 'Seconds'], [['Encode and package', 1], ['Age of newest piece', '0 to ' + piece],
          ['Three pieces held back', 3 * piece], ['Network', 1]]));
    }
    draw();
    question(p, 'Segments are 10 s, with no parts. By the same model, what is the smallest delay?', [
      ['32 s', 'Right. Two seconds for encoding and delivery, plus three ten-second segments.'],
      ['12 s', 'The player holds back three segments, not one.'],
      ['10 s', 'That is one segment length alone.'],
      ['42 s', 'That is the largest, when the newest segment is already 10 s old.'],
    ]);
    return p.root;
  };

  const travel = [45, 50, 47, 92, 46, 44, 61, 128, 49, 47, 52, 48];
  widgets.strjitter = args => {
    const p = L.panel(args.title, args.about, 'streaming');
    const wait = choice(p, 'Playout delay', [50, 75, 100, 130].map(n => [n, n + ' ms']), draw);
    const picture = plot(p, kit => {
      const left = 38, scale = (kit.width - left - 16) / 350;
      kit.label('Send · Arrive ■ Play │', left, 16);
      travel.forEach((duration, i) => {
        const send = i * 20, y = 36 + i * 12;
        const x = time => left + time * scale;
        kit.label(String(i + 1), left - 7, y, 'right');
        kit.line([[x(send), y], [x(send + Math.max(duration, +wait.value)), y]], '--mute');
        kit.box(x(send) - 1.5, y - 1.5, 3, 3, '--mute');
        kit.box(x(send + duration) - 2.5, y - 2.5, 5, 5, duration > +wait.value ? '--bad' : '--accent');
        kit.box(x(send + +wait.value), y - 5, 1.5, 10, '--fg');
      });
      kit.label('0 ms', left, kit.height - 12);
      kit.label('350 ms', kit.width - 16, kit.height - 12, 'right');
    });
    function draw() {
      const delay = +wait.value, onTime = travel.filter(t => t <= delay);
      const late = travel.length - onTime.length;
      const mean = (onTime.reduce((sum, t) => sum + delay - t, 0) / onTime.length).toFixed(2);
      const summary = 'Late packets: ' + late + '. Mean wait of packets in time: ' + mean + ' ms.';
      picture('Send, arrival and play times on twelve packet lines. ' + summary);
      p.show(summary, table(['Packet', 'Send (ms)', 'Arrive (ms)', 'Play (ms)', 'Result'],
        travel.map((time, i) => [i + 1, 20 * i, 20 * i + time, 20 * i + delay, time > delay ? 'Late' : 'In time'])));
    }
    draw();
    question(p, 'Another call: travel times vary from 30 to 80 ms. What is the smallest delay that makes no packet late?', [
      ['80 ms', 'Right. Play at the sending time plus the longest travel time.'],
      ['50 ms', 'That is the spread, 80 − 30. The delay counts from sending.'],
      ['55 ms', 'That is the middle. Every slower packet would be late.'],
      ['110 ms', 'That works, but is not the smallest: you added the two.'],
    ]);
    return p.root;
  };
})();
