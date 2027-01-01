/* Breadth-first search (BFS) step-through lab for thinking#structures. */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;

  // Graph with a cycle (A-B-D-C-A), equal-length routes (A->B->D and A->C->D), and disconnected node F.
  const ADJ = {
    A: ['B', 'C'],
    B: ['A', 'D'],
    C: ['A', 'D', 'E'],
    D: ['B', 'C', 'E'],
    E: ['C', 'D'],
    F: []
  };
  const NODES = ['A', 'B', 'C', 'D', 'E', 'F'];

  function buildSteps(start) {
    const queue = [start];
    const visited = new Set([start]);
    const dist = { [start]: 0 };
    const parent = { [start]: null };
    const order = [];
    const steps = [{
      current: null,
      queue: queue.slice(),
      visited: Array.from(visited),
      dist: Object.assign({}, dist),
      parent: Object.assign({}, parent),
      order: order.slice(),
      note: 'Start at ' + start + '. Enqueue ' + start + ' at distance 0.'
    }];
    while (queue.length) {
      const u = queue.shift();
      order.push(u);
      const added = [];
      ADJ[u].forEach(function (v) {
        if (!visited.has(v)) {
          visited.add(v);
          dist[v] = dist[u] + 1;
          parent[v] = u;
          queue.push(v);
          added.push(v);
        }
      });
      steps.push({
        current: u,
        queue: queue.slice(),
        visited: Array.from(visited),
        dist: Object.assign({}, dist),
        parent: Object.assign({}, parent),
        order: order.slice(),
        note: added.length
          ? 'Pop ' + u + ' (distance ' + dist[u] + '). Enqueue unseen neighbours in alphabetical order: ' + added.join(', ') + '.'
          : 'Pop ' + u + ' (distance ' + dist[u] + '). All neighbours were already visited.'
      });
    }
    return steps;
  }

  W['thinking-bfs'] = function () {
    const steps = buildSteps('A');
    let idx = 0;

    let style = document.getElementById('bfs-lab-style');
    if (!style) {
      style = h('style', { id: 'bfs-lab-style' });
      style.textContent = [
        '.bfs-lab{border:1px solid var(--line);border-radius:10px;padding:14px;background:var(--panel);margin:14px 0;}',
        '.bfs-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0;}',
        '.bfs-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:10px 0;}',
        '@media (max-width:460px){.bfs-grid{grid-template-columns:repeat(2,minmax(0,1fr));}}',
        '.bfs-node{border:2px solid var(--line);border-radius:8px;padding:8px;background:var(--panel2);font-family:var(--font-mono);font-size:13px;}',
        '.bfs-node.is-cur{border-color:var(--accent);background:var(--code-bg);}',
        '.bfs-node.is-vis{border-color:var(--ok);}',
        '.bfs-out{font-family:var(--font-mono);font-size:13px;padding:10px;border-radius:6px;background:var(--code-bg);color:var(--code-fg);border:1px solid var(--line);white-space:pre-wrap;overflow-wrap:anywhere;}',
        '.bfs-note{font-size:13px;color:var(--mute);margin:6px 0 0;}'
      ].join('\n');
      document.head.appendChild(style);
    }

    const wrap = h('div', { class: 'bfs-lab', role: 'region', 'aria-label': 'Breadth-first search lab' });
    wrap.appendChild(h('p', { style: 'margin:0 0 6px;font-weight:600;', text: 'Breadth-first search trace (start: A, alphabetical neighbour order)' }));
    wrap.appendChild(h('p', { class: 'bfs-note', text: 'Graph edges: A-B, A-C, B-D, C-D, C-E, D-E. Node F is disconnected.' }));

    const nodesBox = h('div', { class: 'bfs-grid', role: 'group', 'aria-label': 'Graph nodes' });
    const readout = h('div', { class: 'bfs-out' });
    const status = h('p', { class: 'bfs-note', role: 'status', 'aria-live': 'polite' });

    const btnPrev = h('button', { type: 'button', class: 'btn sec', text: 'Previous step' });
    const btnNext = h('button', { type: 'button', class: 'btn', text: 'Next step' });
    const btnReset = h('button', { type: 'button', class: 'btn sec', text: 'Reset' });

    function render() {
      const s = steps[idx];
      btnPrev.disabled = idx === 0;
      btnNext.disabled = idx === steps.length - 1;
      while (nodesBox.firstChild) nodesBox.removeChild(nodesBox.firstChild);
      NODES.forEach(function (n) {
        const cls = 'bfs-node' + (s.current === n ? ' is-cur' : (s.visited.indexOf(n) >= 0 ? ' is-vis' : ''));
        const distTxt = n in s.dist ? String(s.dist[n]) : 'unreached';
        const parTxt = n in s.parent ? (s.parent[n] === null ? 'start' : s.parent[n]) : '-';
        const card = h('div', { class: cls });
        card.appendChild(h('div', { style: 'font-weight:700;', text: 'Node ' + n + ' (' + (s.current === n ? 'active' : s.visited.indexOf(n) >= 0 ? 'seen' : 'unseen') + ')' }));
        card.appendChild(h('div', { text: 'dist: ' + distTxt + ' | parent: ' + parTxt }));
        nodesBox.appendChild(card);
      });
      readout.textContent =
        'Step ' + idx + ' of ' + (steps.length - 1) + '\n' +
        'Queue (front -> back): [' + s.queue.join(', ') + ']\n' +
        'Visited set:           {' + s.visited.join(', ') + '}\n' +
        'Traversal order:       ' + (s.order.length ? s.order.join(' -> ') : '(none yet)');
      status.textContent = s.note + (idx === steps.length - 1 ? ' Done: node F remains unreached because it has no path from A.' : '');
    }

    btnPrev.addEventListener('click', function () { if (idx > 0) { idx--; render(); } });
    btnNext.addEventListener('click', function () { if (idx < steps.length - 1) { idx++; render(); } });
    btnReset.addEventListener('click', function () { idx = 0; render(); });

    const controls = h('div', { class: 'bfs-row' });
    controls.appendChild(btnPrev);
    controls.appendChild(btnNext);
    controls.appendChild(btnReset);

    wrap.appendChild(controls);
    wrap.appendChild(nodesBox);
    wrap.appendChild(readout);
    wrap.appendChild(status);
    render();
    return wrap;
  };
})();
