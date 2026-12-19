/* Small, inspectable fixtures for the AI chapters. All values are local. */
(function () {
  'use strict';
  const W = window.__widgets;
  const { h } = window.__core;

  W.aipredict = function () {
    const L = window.__v3lab;
    const p = L.panel('Write with a one-word memory',
      'Edit the training lines, then pick a continuation from the observed counts. Words are separated by spaces. The notebook stops after 12 words.', 'ai');
    const original = 'kite flies over town\nkite turns over hills\nbird flies over sea';
    const source = L.field(p.controls, 'Training sentences', 'textarea', { maxlength: 800, spellcheck: 'false' }, train);
    source.value = original;
    const start = Symbol('start'), end = Symbol('end');
    const model = new Map();
    const sentence = [];
    const options = h('div', { class: 'v3-controls' });
    p.root.append(options);
    const restart = L.button(p.controls, 'Start sentence', reset);
    L.button(p.controls, 'Restore sentences', () => { source.value = original; train(); });
    function reset() {
      sentence.length = 0;
      draw();
    }
    function train() {
      model.clear();
      for (const line of source.value.split('\n')) {
        if (!line.trim()) continue;
        let previous = start;
        for (const word of [...line.trim().split(/\s+/), end]) {
          if (!model.has(previous)) model.set(previous, new Map());
          const counts = model.get(previous);
          counts.set(word, (counts.get(word) || 0) + 1);
          previous = word;
        }
      }
      reset();
    }
    function draw() {
      options.replaceChildren();
      const last = sentence.at(-1) ?? start;
      if (!model.size) {
        p.show('Enter a training sentence to see the first choices.');
        return;
      }
      const words = sentence.map(word => word === end ? '⏹' : word);
      const trail = L.ribbon(words, words.length - 1);
      if (last === end || words.length === 12) {
        p.show(trail, last === end ? 'Reached a recorded line ending.' : 'Stopped at the 12-word limit.');
        return;
      }
      const counts = model.get(last);
      const total = Array.from(counts.values()).reduce((sum, n) => sum + n, 0);
      const bars = [];
      for (const [word, count] of counts) {
        const label = word === end ? 'End line' : word;
        bars.push([label, count, count + '/' + total + ' · ' + (100 * count / total).toFixed(1) + '%']);
        L.button(options, label, () => {
          sentence.push(word);
          draw();
          (options.querySelector('button') || restart).focus({ preventScroll: true });
        });
      }
      p.show(trail, last === start ? 'Choose a starting word.' : 'After “' + last + '”', L.bars(bars, total));
    }
    train();
    return p.root;
  };

  function softmax(scores, temperature = 1) {
    const peak = Math.max(...scores);
    const weights = scores.map(score => Math.exp((score - peak) / temperature));
    const total = weights.reduce((sum, value) => sum + value, 0);
    return weights.map(weight => weight / total);
  }

  W.aiattention = function () {
    const L = window.__v3lab;
    const p = L.panel('Where can a token look?', 'Choose a query row. Each cell shows its share of attention in one invented head. A dash marks a future position.', 'ai');
    const tokens = ['A', 'blue', 'kite', 'flies'];
    const scores = [[0], [1, 1], [0, 2, 1], [0, 1, 3, 1]];
    const values = [0, 10, 4, 2];
    const query = L.choose(p.controls, 'Query token', tokens, () => {
      boost.value = scores[tokens.indexOf(query.value)][1] ?? 0;
      draw();
    });
    query.value = 'kite';
    const boost = L.field(p.controls, 'Score for “blue” in the selected row', 'input',
      { type: 'range', min: '-2', max: '4', value: '2' }, draw);
    function draw() {
      const index = tokens.indexOf(query.value);
      boost.disabled = index === 0;
      if (index > 0) scores[index][1] = +boost.value;
      const rows = scores.map(row => softmax(row));
      const grid = L.table(['Query ↓', ...tokens], rows.map((row, i) =>
        [tokens[i], ...tokens.map((_, j) => j > i ? '—' : (100 * row[j]).toFixed(0) + '%')]));
      grid.classList.add('lesson-matrix');
      Array.from(grid.tBodies[0].rows).forEach((row, i) => {
        row.classList.toggle('lesson-current', i === index);
        rows[i].forEach((weight, j) => row.cells[j + 1].style.setProperty('--tint', weight * 30 + '%'));
      });
      const result = rows[index].reduce((sum, weight, j) => sum + weight * values[j], 0);
      p.show(grid, 'Scores for ' + query.value + ' → [' + scores[index].join(', ') + '] · Allowed values → [' +
        values.slice(0, index + 1).join(', ') + ']',
        L.code(rows[index].map((weight, j) => weight.toFixed(3) + ' × ' + values[j]).join(' + ') + ' ≈ ' + result.toFixed(2)),
        'The weighted value uses full precision. Displayed percentages are rounded.');
    }
    draw();
    return p.root;
  };

  W.aisample = function () {
    const L = window.__v3lab;
    const p = L.panel('Choose the next token', 'The kite flies … Move the draw along the probability strip. Then keep it fixed and change the temperature.', 'ai');
    const words = ['high', 'away', 'home'];
    const scores = [2, 1, 0];
    const temp = L.field(p.controls, 'Temperature', 'input', { type: 'range', min: '0.1', max: '3', step: '0.1', value: '1' }, draw);
    const drawAt = L.field(p.controls, 'Draw (percent)', 'input', { type: 'range', min: '0', max: '99', value: '75' }, draw);
    function draw() {
      const probabilities = softmax(scores, +temp.value);
      let end = 0;
      const ends = probabilities.map(value => end += value);
      const winner = ends.findIndex(value => value > +drawAt.value / 100);
      const strip = h('div', { class: 'lesson-strip', 'aria-hidden': 'true' });
      probabilities.forEach(value => {
        const segment = h('span');
        segment.style.width = value * 100 + '%';
        strip.append(segment);
      });
      const cursor = h('b');
      cursor.style.left = drawAt.value + '%';
      strip.append(cursor);
      const rows = words.map((word, i) => [word, scores[i], (100 * probabilities[i]).toFixed(2) + '%',
        (100 * ends[i]).toFixed(2) + '%']);
      const grid = L.table(['Token', 'Logit', 'Chance', 'Ends at'], rows);
      grid.tBodies[0].rows[winner].className = 'lesson-current';
      p.show('Temperature ' + (+temp.value).toFixed(1) + ' · Draw ' + drawAt.value + '% → The kite flies ' + words[winner],
        strip, grid, 'Read left to right in table order. Greedy decoding would always choose “high” here.');
    }
    draw();
    return p.root;
  };

  W.aibytes = function () {
    const L = window.__v3lab;
    const p = L.panel('Cut the stream between two bytes', 'Step through one UTF-8 event. The last two 0a bytes are line feeds. Watch when text becomes a complete event.', 'ai');
    const bytes = new TextEncoder().encode('data: café\n\n');
    const count = L.field(p.controls, 'Bytes received', 'input', { type: 'range', min: '0', max: String(bytes.length), value: '10' }, draw);
    L.button(p.controls, 'Next byte', () => { count.stepUp(); draw(); });
    L.button(p.controls, 'Rewind', () => { count.value = '0'; draw(); });
    function draw() {
      const received = bytes.slice(0, +count.value);
      const decoder = new TextDecoder();
      const text = decoder.decode(received, { stream: true });
      const pending = received.length - new TextEncoder().encode(text).length;
      const complete = text.endsWith('\n\n');
      p.show(L.ribbon(Array.from(bytes, byte => byte.toString(16).padStart(2, '0')), +count.value - 1),
        received.length + ' of ' + bytes.length + ' bytes · ' + pending + ' waiting for a continuation',
        L.code('Decoded so far  ' + JSON.stringify(text)),
        complete ? 'Dispatched data → ' + text.slice(6, -2) : 'Waiting for the blank line. No event yet.');
    }
    draw();
    return p.root;
  };

  W.aipair = function () {
    const L = window.__v3lab;
    const p = L.panel('Match two tool results', 'Two lookups are in flight. Deliver replies in either order. Try the same reply twice or send an unknown ID.', 'ai');
    const calls = new Map([['c7', 'East'], ['c8', 'West']]);
    const replies = new Map();
    const log = [];
    function deliver(id, count) {
      if (!calls.has(id)) log.push(id + ' unknown → ignored');
      else if (replies.has(id)) log.push(id + ' duplicate → ignored');
      else {
        replies.set(id, count);
        log.push(id + ' accepted → ' + calls.get(id));
      }
      if (log.length > 4) log.shift();
      draw();
    }
    L.button(p.controls, 'Deliver c8', () => deliver('c8', 2));
    L.button(p.controls, 'Deliver c7', () => deliver('c7', 5));
    L.button(p.controls, 'Deliver c9', () => deliver('c9', 8));
    L.button(p.controls, 'Reset replies', () => { replies.clear(); log.length = 0; draw(); });
    function draw() {
      const rows = Array.from(calls, ([id, site]) => [site, id, replies.has(id) ? replies.get(id) : 'Pending']);
      p.show(L.table(['Look up', 'Call ID', 'Count'], rows), L.code(log.join('\n') || 'Sent c7 → East and c8 → West'),
        replies.size === calls.size ? 'Both results matched. Total = ' + (replies.get('c7') + replies.get('c8')) :
          (calls.size - replies.size) + ' outstanding. Hold the final answer.');
    }
    draw();
    return p.root;
  };

  W.aieval = function () {
    const L = window.__v3lab;
    const p = L.panel('Grade a release candidate', 'Compare five recorded trials for each task. A tick means the outcome passed its grader. Choose how many trials to consider.', 'ai');
    const trials = L.field(p.controls, 'Trials per task', 'input', { type: 'range', min: '1', max: '5', value: '3' }, draw);
    const mode = L.choose(p.controls, 'Passing rule', ['At least one', 'Every trial'], draw);
    const fixtures = [['Count', '11111'], ['Resume', '10101'], ['Decline', '01000'], ['Cancel', '00000']];
    function draw() {
      const n = +trials.value;
      let passes = 0;
      const rows = fixtures.map(([task, outcomes]) => {
        const results = outcomes.slice(0, n);
        const pass = mode.value === 'Every trial' ? !results.includes('0') : results.includes('1');
        if (pass) passes++;
        return [task, ...Array.from(results, result => result === '1' ? '✓' : '×'), pass ? 'Pass' : 'Fail'];
      });
      const grid = L.table(['Task', ...Array.from({ length: n }, (_, i) => i + 1), 'Grade'], rows);
      grid.classList.add('lesson-matrix');
      for (const row of grid.tBodies[0].rows) {
        for (const cell of row.cells) {
          if (cell.textContent === '✓') cell.className = 'lesson-pass';
          if (cell.textContent === '×') cell.className = 'lesson-miss';
        }
      }
      p.show(grid, passes + '/4 tasks pass · ' + n + ' trials per task · ' + mode.value,
        'Review Cancel separately. A high average elsewhere cannot establish that cancellation works.');
    }
    draw();
    return p.root;
  };
})();
