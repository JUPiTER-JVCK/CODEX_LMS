(function () {
  'use strict';
  const W = window.__widgets, D = () => window.__dataviz;
  const { h } = window.__core;

  W.cvkernel = function () {
    const L = window.__v3lab, p = L.panel('Slide a kernel across pixels', 'Edit any matrix value. The two images show the original grid and the computed result.', 'data');
    const presets = {
      Identity: [0,0,0,0,1,0,0,0,0],
      Blur: [1,1,1,1,1,1,1,1,1].map(x => x / 9),
      Sharpen: [0,-1,0,-1,5,-1,0,-1,0],
      'Sobel X': [-1,0,1,-2,0,2,-1,0,1],
      'Sobel Y': [-1,-2,-1,0,0,0,1,2,1]
    };
    const image = Array.from({ length: 9 }, (_, y) => Array.from({ length: 9 }, (_, x) =>
      x >= 3 && x <= 6 && y >= 2 && y <= 6 ? 220 : 36));
    let result = image, transformed = image;
    const preset = L.choose(p.controls, 'Kernel preset', Object.keys(presets), () => {
      presets[preset.value].forEach((weight, i) => { weights[i].value = weight; });
      draw();
    });
    const mode = L.choose(p.controls, 'Output mode', ['Intensity', 'Threshold edges'], draw);
    const threshold = L.field(p.controls, 'Threshold', 'input', { type: 'range', min: '0', max: '255', value: '110' }, draw);
    const matrix = h('div', { class: 'v3-kernel' });
    p.controls.append(matrix);
    const weights = presets.Identity.map((weight, i) => L.field(matrix, 'Weight ' + (i + 1), 'input',
      { type: 'number', value: String(weight), step: '0.1', min: '-10', max: '10' }, draw));
    const view = L.graph(p, 'Input pixels on the left and filtered pixels on the right', (ctx, width, height) => {
      const cell = Math.min((width - 18) / 18, (height - 10) / 9);
      for (const [index, grid] of [image, transformed].entries()) {
        const ox = (width - 18 * cell - 8) / 2 + index * (cell * 9 + 8);
        grid.forEach((row, y) => row.forEach((value, x) => {
          const grey = Math.round(Math.min(255, Math.max(0, value)));
          ctx.fillStyle = 'rgb(' + grey + ',' + grey + ',' + grey + ')';
          ctx.fillRect(ox + x * cell, 4 + y * cell, cell + 0.2, cell + 0.2);
        }));
      }
    });
    function draw() {
      result = D().kernel(image, weights.map(input => Math.max(-10, Math.min(10, +input.value))));
      threshold.disabled = mode.value === 'Intensity';
      transformed = result.map(row => row.map(value => mode.value === 'Intensity' ? value : Math.abs(value) >= +threshold.value ? 255 : 0));
      view.redraw();
      p.show('Input left · Filtered output right · Zero padding at the boundary',
        'At row 5, column 4: input ' + image[4][3] + ' · weighted sum ' + result[4][3].toFixed(1) +
        ' · displayed ' + Math.round(Math.max(0, Math.min(255, transformed[4][3]))));
    }
    draw(); return p.root;
  };

  W.mlgrad = function () {
    const L = window.__v3lab, p = L.panel('Watch a line learn', 'Step down the mean-squared loss. Compare training and held-out loss at different slopes.', 'data');
    const train = [[0,1],[1,3],[2,5],[3,7]], validation = [[0.5,2.6],[2.5,5.5],[3.5,7.5]];
    let slope = 0, intercept = 0, turns = 0;
    const rate = L.choose(p.controls, 'Learning rate', ['0.01', '0.10', '0.40'], draw);
    rate.value = '0.10';
    const fit = L.choose(p.controls, 'Curve', ['Linear', 'Flexible'], draw);
    L.button(p.controls, 'Take gradient step', () => {
      [slope, intercept] = D().gradient(train, slope, intercept, +rate.value);
      turns++; draw();
    });
    L.button(p.controls, 'Reset fit', () => { slope = 0; intercept = 0; turns = 0; draw(); });
    const predict = x => slope * x + intercept + (fit.value === 'Flexible' ? 2 * Math.sin(x * Math.PI) : 0);
    const loss = rows => rows.reduce((sum, [x, y]) => sum + (predict(x) - y) ** 2, 0) / rows.length;
    const view = L.graph(p, 'Training points, held-out points and the chosen prediction curve', (ctx, w, h, color) => {
      const sx = x => 12 + x / 4 * (w - 24), sy = y => h - 12 - (Math.min(12, Math.max(-2, y)) + 2) / 14 * (h - 24);
      ctx.strokeStyle = color('--dim'); ctx.strokeRect(12, 12, w - 24, h - 24);
      ctx.strokeStyle = color('--v3-accent'); ctx.lineWidth = 2; ctx.beginPath();
      for (let i = 0; i <= 48; i++) {
        const x = i / 12;
        if (!i) ctx.moveTo(sx(x), sy(predict(x))); else ctx.lineTo(sx(x), sy(predict(x)));
      }
      ctx.stroke();
      train.forEach(([x, y]) => { ctx.fillStyle = color('--fg'); ctx.fillRect(sx(x)-3, sy(y)-3, 6, 6); });
      validation.forEach(([x, y]) => {
        ctx.strokeStyle = color('--v3-alt'); ctx.beginPath(); ctx.arc(sx(x), sy(y), 4, 0, Math.PI * 2); ctx.stroke();
      });
    });
    function draw() {
      view.redraw();
      p.show('Step ' + turns + ' · Slope ' + slope.toFixed(3) + ' · Intercept ' + intercept.toFixed(3),
        'Train MSE ' + loss(train).toFixed(3) + ' · Held-out MSE ' + loss(validation).toFixed(3),
        'Squares: training · Rings: held-out · Line: prediction');
    }
    draw(); return p.root;
  };

  W.mlconf = function () {
    const L = window.__v3lab, p = L.panel('Move the classifier threshold', 'Compare the prediction counts and the threshold’s position on the ROC curve.', 'data');
    const scores = [[0.94,1],[0.83,0],[0.77,1],[0.68,1],[0.55,0],[0.49,1],[0.22,0],[0.18,0],[0.09,0]];
    const cutoff = L.field(p.controls, 'Score threshold, percent', 'input', { type: 'range', min: '0', max: '100', value: '60' }, draw);
    let result;
    const view = L.graph(p, 'ROC curve with the selected threshold marked', (ctx, w, h, color) => {
      const X = x => 15 + x * (w - 30), Y = y => h - 13 - y * (h - 26);
      const points = [1, ...scores.map(row => row[0]), 0].map(value => D().confusion(scores, value));
      ctx.strokeStyle = color('--dim'); ctx.strokeRect(15, 13, w - 30, h - 26);
      ctx.strokeStyle = color('--v3-accent'); ctx.lineWidth = 2; ctx.beginPath();
      points.forEach((r, i) => {
        if (!i) ctx.moveTo(X(r.falsePositiveRate), Y(r.recall));
        else ctx.lineTo(X(r.falsePositiveRate), Y(r.recall));
      });
      ctx.stroke();
      ctx.fillStyle = color('--v3-alt'); ctx.beginPath(); ctx.arc(X(result.falsePositiveRate), Y(result.recall), 5, 0, Math.PI * 2); ctx.fill();
    });
    function draw() {
      result = D().confusion(scores, +cutoff.value / 100);
      view.redraw();
      p.show('Threshold ' + cutoff.value + '% · ROC X: false-positive rate · ROC Y: recall',
        L.table(['Prediction', 'Actual positive', 'Actual negative'], [['Positive', result.tp, result.fp], ['Negative', result.fn, result.tn]]),
        'Precision ' + result.precision.toFixed(2) + ' · Recall ' + result.recall.toFixed(2) + ' · F1 ' + result.f1.toFixed(2));
    }
    draw(); return p.root;
  };
})();
