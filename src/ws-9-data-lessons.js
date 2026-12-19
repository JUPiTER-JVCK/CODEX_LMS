(function () {
  'use strict';
  const W = window.__widgets;
  const { h } = window.__core;

  W.csvtrace = function () {
    const L = window.__v3lab;
    const p = L.panel('Walk through a quoted record', 'Step over a comma, a pair of quotes and a line feed. A doubled quote is consumed as one unit. ↵ represents a line feed.', 'data');
    const units = ['0', '7', ',', '"', 'A', ',', 'B', '\n', '""', 'C', '""', '"', ',', '0', '\n'];
    const cursor = L.field(p.controls, 'Units read', 'input', { type: 'range', min: '0', max: units.length, value: '6' }, draw);
    L.button(p.controls, 'Read next unit', () => { cursor.stepUp(); draw(); });
    L.button(p.controls, 'Start over', () => { cursor.value = 0; draw(); });
    function draw() {
      const fields = [];
      let field = '', quoted = false, action = 'Waiting for the first character';
      for (const unit of units.slice(0, +cursor.value)) {
        if (unit === '"') {
          quoted = !quoted;
          action = quoted ? 'Enter quoted field' : 'Leave quoted field';
        } else if (!quoted && (unit === ',' || unit === '\n')) {
          fields.push(field);
          field = '';
          action = unit === ',' ? 'Finish field' : 'Finish field and record';
        } else {
          field += unit === '""' ? '"' : unit;
          action = unit === '""' ? 'Append one literal quote' : 'Append to field';
        }
      }
      p.show(L.ribbon(units.map(unit => unit === '\n' ? '↵' : unit), +cursor.value - 1),
        action + ' · ' + (quoted ? 'Inside quotes' : 'Outside quotes'),
        L.code('Buffer   ' + JSON.stringify(field) + '\nFields   ' + JSON.stringify(fields)));
    }
    draw();
    return p.root;
  };

  W.sqlframe = function () {
    const L = window.__v3lab;
    const p = L.panel('Move a window over the readings', 'The outlined row is current. Rows marked + contribute to the sum. Each site starts a new partition.', 'data');
    const readings = [['East', 1, 3], ['East', 2, 5], ['East', 3, 2], ['West', 1, 7], ['West', 2, 4]];
    const focus = L.field(p.controls, 'Current row', 'input', { type: 'range', min: '1', max: '5', value: '3' }, draw);
    const frame = L.choose(p.controls, 'Start of frame', ['1 PRECEDING', 'UNBOUNDED PRECEDING', 'CURRENT ROW'], draw);
    function draw() {
      const current = +focus.value - 1;
      const start = { '1 PRECEDING': current - 1, 'UNBOUNDED PRECEDING': 0, 'CURRENT ROW': current }[frame.value];
      const terms = [];
      const rows = readings.map(([site, day, count], i) => {
        const included = site === readings[current][0] && i >= start && i <= current;
        if (included) terms.push(count);
        return [site, day, count, included ? '+' : '—'];
      });
      const grid = L.table(['Site', 'Day', 'Count', 'In sum'], rows);
      Array.from(grid.tBodies[0].rows).forEach((row, i) => {
        row.classList.toggle('lesson-current', i === current);
        row.classList.toggle('lesson-pass', rows[i][3] === '+');
      });
      p.show(L.code('SUM(n) OVER (PARTITION BY site ORDER BY day\n  ROWS BETWEEN ' + frame.value + ' AND CURRENT ROW)'),
        grid, 'Row ' + focus.value + ' → ' + terms.join(' + ') + ' = ' + terms.reduce((a, b) => a + b));
    }
    draw();
    return p.root;
  };

  W.dsmix = function () {
    const L = window.__v3lab;
    const p = L.panel('Can a faster service have a slower average?', 'Each release handled 100 requests. A has 90 small ones. Vary the workload for B while holding every group mean fixed.', 'data');
    const small = L.field(p.controls, 'Small requests on B', 'input', { type: 'range', min: '1', max: '99', value: '10' }, draw);
    L.button(p.controls, 'Match workloads', () => { small.value = 90; draw(); });
    function draw() {
      const n = +small.value;
      const avg = (n * 10 + (100 - n) * 90) / 100;
      const bars = [['Small · A', 20], ['Small · B', 10], ['Large · A', 100], ['Large · B', 90],
        ['Overall · A', 28], ['Overall · B', avg]];
      p.show(L.bars(bars.map(([label, value]) => [label, value, value.toFixed(1) + ' ms']), 100),
        'B handled ' + n + ' small and ' + (100 - n) + ' large requests. Its overall mean is ' +
        (avg === 28 ? 'equal to' : avg > 28 ? 'higher than' : 'lower than') + ' A’s. Within each size B saves 10 ms.');
    }
    draw();
    return p.root;
  };

  W.dmcosine = function () {
    const L = window.__v3lab;
    const p = L.panel('Turn a document into an arrow', 'Count two words in a log. The fixed document has two mentions of “disk” and one of “slow”. Move the second arrow to compare directions.', 'data');
    const disk = L.field(p.controls, 'Disk mentions', 'input', { type: 'range', min: 0, max: 6, value: 1 }, draw);
    const slow = L.field(p.controls, 'Slow mentions', 'input', { type: 'range', min: 0, max: 6, value: 3 }, draw);
    const view = L.graph(p, 'Word counts from zero to six. Disk increases rightwards and slow upwards. The circle marks the reference, the square the new log.', (ctx, width, height, color) => {
      const step = Math.min(width - 70, height - 48) / 6;
      const x = i => width / 2 + step * (i - 3), y = i => height - 26 - i * step;
      ctx.strokeStyle = color('--line');
      ctx.fillStyle = color('--fg');
      ctx.font = '12px sans-serif';
      for (let i = 0; i <= 6; i++) {
        ctx.beginPath();
        ctx.moveTo(x(i), y(0)); ctx.lineTo(x(i), y(6));
        ctx.moveTo(x(0), y(i)); ctx.lineTo(x(6), y(i));
        ctx.stroke();
        ctx.fillText(i, x(i) - 3, y(0) + 16);
        ctx.fillText(i, x(0) - 16, y(i) + 4);
      }
      ctx.fillText('disk', x(6) + 10, y(0) + 4);
      ctx.fillText('slow', x(0) - 12, y(6) - 9);
      function vector(a, b, ref) {
        ctx.strokeStyle = color(ref ? '--v3-accent' : '--v3-alt');
        ctx.lineWidth = ref ? 3 : 2;
        ctx.setLineDash(ref ? [] : [4, 3]);
        ctx.beginPath(); ctx.moveTo(x(0), y(0)); ctx.lineTo(x(a), y(b)); ctx.stroke();
        ctx.setLineDash([]);
        ctx.beginPath();
        if (ref) ctx.arc(x(a), y(b), 8, 0, 2 * Math.PI);
        else ctx.rect(x(a) - 4, y(b) - 4, 8, 8);
        ctx.stroke();
      }
      vector(2, 1, true);
      vector(+disk.value, +slow.value, false);
    });
    function draw() {
      const a = +disk.value, b = +slow.value;
      const dot = 2 * a + b, product = Math.sqrt(5) * Math.hypot(a, b);
      view.redraw();
      p.show('Circle (2, 1) · Square (' + a + ', ' + b + ') · Dot product ' + dot,
        product ? 'Cosine = ' + dot + ' / ' + product.toFixed(3) + ' ≈ ' + (dot / product).toFixed(3)
          : 'Undefined cosine. A zero vector has no direction.');
    }
    draw();
    return p.root;
  };

  W.cvmask = function () {
    const L = window.__v3lab;
    const p = L.panel('Clean a binary mask', 'Compare a speck and a pinhole under a square 3 × 3 element. Use zero outside the image at each pass. # means foreground.', 'data');
    const mode = L.choose(p.controls, 'Operation', ['Opening', 'Closing', 'Erosion', 'Dilation'], draw);
    const hole = L.field(p.controls, 'Include pinhole', 'input', { type: 'checkbox' }, draw);
    hole.checked = true;
    const grid = Array.from({ length: 11 }, (_, y) => Array.from({ length: 11 }, (_, x) =>
      (x === 1 && y === 1) || (x >= 3 && x <= 7 && y >= 3 && y <= 7)));
    function apply(image, erode) {
      const offsets = [-1, 0, 1];
      return image.map((row, y) => row.map((_, x) => {
        const patch = offsets.flatMap(dy => offsets.map(dx => image[y + dy]?.[x + dx] ?? false));
        return erode ? patch.every(Boolean) : patch.some(Boolean);
      }));
    }
    function draw() {
      grid[5][5] = !hole.checked;
      const passes = { Opening: [true, false], Closing: [false, true], Erosion: [true], Dilation: [false] }[mode.value];
      const stages = h('div', { class: 'lesson-masks' });
      function show(label, image) {
        const figure = h('figure');
        const count = image.flat().filter(Boolean).length;
        const mask = h('div', { class: 'lesson-mask', role: 'img', 'aria-label': image.map(row =>
          row.map(pixel => pixel ? '1' : '0').join('')).join(', ') });
        for (const pixel of image.flat()) mask.append(h('span', { text: pixel ? '#' : '·', class: pixel ? 'on' : '' }));
        figure.append(mask, h('figcaption', { text: label + ' · ' + count + ' px' }));
        stages.append(figure);
      }
      let result = grid;
      show('Input', result);
      for (const erode of passes) {
        result = apply(result, erode);
        show(erode ? 'Erode' : 'Dilate', result);
      }
      p.show(stages, 'After ' + mode.value.toLowerCase() + ' the centre is ' + (result[5][5] ? 'filled' : 'empty') +
        ' and the isolated pixel is ' + (result[1][1] ? 'present.' : 'gone.'));
    }
    draw();
    return p.root;
  };

  W.mlneighbours = function () {
    const L = window.__v3lab;
    const p = L.panel('Which examples get a vote?', 'Predict a fault from one measurement. Order training points by absolute distance, breaking ties by lower temperature.', 'data');
    const x = L.field(p.controls, 'Probe temperature, °C', 'input', { type: 'range', min: 10, max: 50, value: 30 }, draw);
    const k = L.choose(p.controls, 'Neighbours', ['1', '3', '5', '7'], draw);
    const points = [[12,0],[20,0],[26,0],[30,1],[33,0],[42,1],[48,1]];
    function draw() {
      const distance = point => Math.abs(point[0] - +x.value);
      const ranked = points.slice().sort((a, b) => distance(a) - distance(b) || a[0] - b[0]);
      const votes = ranked.slice(0, +k.value);
      const faults = votes.filter(point => point[1]).length;
      const plot = h('div', { class: 'lesson-axis', 'aria-hidden': 'true' });
      for (const point of points) {
        const mark = h('span', { class: votes.includes(point) ? 'voting' : '', text: point[1] ? '×' : '○' });
        mark.style.left = (point[0] - 10) * 2.5 + '%';
        plot.append(mark);
      }
      const probe = h('b', { text: x.value + '°' });
      probe.style.left = (+x.value - 10) * 2.5 + '%';
      plot.append(probe);
      p.show('Probe ' + x.value + ' °C · ' + faults + '/' + k.value + ' votes for fault → ' +
        (2 * faults > +k.value ? 'Fault' : 'Normal'), plot,
        '○ normal · × fault · filled markers vote',
        L.table(['°C', 'Distance', 'Label', 'Votes'], ranked.map(point =>
          [point[0], distance(point), point[1] ? 'Fault' : 'Normal', votes.includes(point) ? 'Yes' : '—'])));
    }
    draw();
    return p.root;
  };
})();
