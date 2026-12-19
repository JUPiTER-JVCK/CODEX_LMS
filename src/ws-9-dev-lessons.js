(function () {
  'use strict';
  const W = window.__widgets;

  W.ghdiff = function () {
    const L = window.__v3lab;
    const p = L.panel('Which lines belong to the pull request?', 'B is the common ancestor. Main changes a colour at C. The topic changes a title at D. Compare the same head against two starting points.', 'dev');
    const diff = L.choose(p.controls, 'Comparison', ['main...topic', 'main..topic'], draw);
    const update = L.field(p.controls, 'Merge main into topic', 'input', { type: 'checkbox' }, draw);
    function draw() {
      const head = update.checked ? 'M' : 'D';
      const base = update.checked || diff.value === 'main..topic' ? 'C' : 'B';
      const before = base === 'C' ? 'blue' : 'grey';
      const after = update.checked ? 'blue' : 'grey';
      const history = update.checked ? 'A ─ B ─ C     main\n     ╲   ╲\n      D ─ M   topic' : 'A ─ B ─ C   main\n     ╲\n      D     topic';
      p.show(L.code(history), 'git diff ' + diff.value + ' compares ' + base + ' → ' + head,
        L.table(['Setting', base, head], [['Title', 'Log', 'Journal'], ['Colour', before, after]]),
        L.code('- title: Log\n+ title: Journal' + (before === after ? '' : '\n- colour: blue\n+ colour: grey')),
        before === after ? 'Only the title differs.' : 'The tips differ in colour. The topic author never edited that line.');
    }
    draw();
    return p.root;
  };

  W.tsboundary = function () {
    const L = window.__v3lab;
    const p = L.panel('Test an unknown value', 'Edit JSON to see which runtime check establishes each fact. The optional flag accepts false. Extra fields are allowed.', 'dev');
    const examples = ['{"id":"r1","online":false}', '{"id":"r1"}', '{"id":3}', '{"id":"r1","online":"false"}', 'null', '[]'];
    const preset = L.choose(p.controls, 'Example input', examples, () => { input.value = preset.value; draw(); });
    const input = L.field(p.controls, 'Incoming JSON', 'textarea', { maxlength: 1000, spellcheck: 'false' }, draw);
    input.value = examples[0];
    function draw() {
      let value;
      try { value = JSON.parse(input.value); }
      catch { p.show('Invalid JSON. Parsing failed before validation.'); return; }
      const checks = [
        ['Non-null object, excluding arrays', () => value !== null && typeof value === 'object' && !Array.isArray(value)],
        ['String id', () => typeof value.id === 'string'],
        ['Absent or boolean online', () => !('online' in value) || typeof value.online === 'boolean']
      ];
      let accepted = true;
      const rows = checks.map(([label, test]) => {
        if (!accepted) return [label, 'Skipped'];
        accepted = test();
        return [label, accepted ? 'Pass' : 'Stop'];
      });
      const grid = L.table(['Guard', 'Decision'], rows);
      Array.from(grid.tBodies[0].rows).forEach((row, i) => {
        if (rows[i][1] === 'Pass') row.className = 'lesson-pass';
        if (rows[i][1] === 'Stop') row.className = 'lesson-miss';
      });
      p.show(grid, accepted ? 'Accepted → ' + value.id + ' · online = ' + (value.online ?? 'unknown') : 'Rejected. Keep this value outside the device list.');
    }
    draw();
    return p.root;
  };

  W.reactqueue = function () {
    const L = window.__v3lab;
    const p = L.panel('Queue updates in one click', 'Model a single event handler. It captured count = 0. Stack replacements and updaters before React renders again.', 'dev');
    const queue = [];
    const replace = L.button(p.controls, 'Set count + 1', () => { queue.push('replace'); draw(); });
    const increment = L.button(p.controls, 'Queue n → n + 1', () => { queue.push('add'); draw(); });
    L.button(p.controls, 'Undo', () => { queue.pop(); draw(); });
    L.button(p.controls, 'Clear queue', () => { queue.length = 0; draw(); });
    function draw() {
      replace.disabled = increment.disabled = queue.length >= 8;
      let pending = 0;
      const rows = queue.map((step, i) => {
        const before = pending;
        pending = step === 'replace' ? 1 : pending + 1;
        return [i + 1, step === 'replace' ? 'Replace with 1' : 'Add 1', before, pending];
      });
      p.show(L.ribbon(['0', ...rows.map(row => '→ ' + row[3])], rows.length),
        L.table(['Step', 'Action', 'In', 'Out'], rows),
        'Snapshot 0 · Next render ' + pending + ' · ' + queue.length + '/8 updates queued');
    }
    draw();
    return p.root;
  };

  W.tfkeys = function () {
    const L = window.__v3lab;
    const p = L.panel('Track an instance through a list edit', 'Compare old and desired names at each resource address. Assume names are unique. Provider rules determine the actual actions.', 'dev');
    const kind = L.choose(p.controls, 'Instance identity', ['count', 'for_each'], draw);
    const edit = L.choose(p.controls, 'List edit', ['Insert first', 'Remove first', 'Reverse'], draw);
    function draw() {
      const original = ['api', 'db', 'web'];
      const next = { 'Insert first': ['cache', ...original], 'Remove first': original.slice(1), Reverse: original.slice().reverse() }[edit.value];
      const instances = names => new Map(names.map((name, i) => [kind.value === 'count' ? i : name, name]));
      const before = instances(original), after = instances(next);
      const keys = new Set([...before.keys(), ...after.keys()]);
      const rows = Array.from(keys, key => {
        const from = before.get(key), to = after.get(key);
        let status = 'Same';
        if (!before.has(key)) status = 'New';
        else if (!after.has(key)) status = 'Removed';
        else if (from !== to) status = 'Changed';
        return ['[' + JSON.stringify(key) + ']', from ?? '—', to ?? '—', status];
      });
      const grid = L.table(['Key', 'Before', 'After', 'Binding'], rows);
      Array.from(grid.tBodies[0].rows).forEach((row, i) => {
        if (rows[i][3] !== 'Same') row.className = 'lesson-miss';
      });
      p.show('Desired order → ' + next.join(' · '), grid,
        rows.filter(row => row[3] === 'Changed').length + ' existing addresses now refer to a different name.');
    }
    draw();
    return p.root;
  };
})();
