(function () {
  'use strict';
  const W = window.__widgets;

  function mergeDecision({ draft, conflict, requireCheck, status, reviews, required, strategy, commits }) {
    const reasons = [];
    if (draft) reasons.push('Draft');
    if (conflict) reasons.push('Merge conflict');
    if (requireCheck && status !== 'passed') reasons.push('Required check ' + status);
    if (reviews < required) reasons.push('Missing approvals');
    const added = strategy === 'squash' ? 1 : commits + (strategy === 'merge' ? 1 : 0);
    return { eligible: reasons.length === 0, reasons, added };
  }

  function stages(graph) {
    const remaining = new Map(Object.entries(graph).map(([id, deps]) => [id, new Set(deps)]));
    for (const deps of remaining.values()) {
      for (const dep of deps) if (!remaining.has(dep)) throw Error('Unknown dependency: ' + dep);
    }
    const rows = [];
    while (remaining.size) {
      const ready = [...remaining].filter(([, deps]) => !deps.size).map(([id]) => id).sort();
      if (!ready.length) throw Error('Dependency cycle');
      rows.push(ready);
      ready.forEach(id => remaining.delete(id));
      for (const deps of remaining.values()) ready.forEach(id => deps.delete(id));
    }
    return rows;
  }

  function workflow(event, branch, graph) {
    const matched = (event === 'push' || event === 'pull_request') && branch === 'main';
    return matched ? stages(graph) : [];
  }

  function narrow(members, handled, value) {
    const remaining = members.filter(tag => !handled.includes(tag));
    return { remaining, field: value.state === 'ready' ? 'devices' : value.state === 'failed' ? 'reason' : 'attempt' };
  }

  // Deliberately bounded JSX subset: nested elements, quoted attributes, text and simple bindings.
  function parseJSX(source, bindings = {}) {
    let cursor = 0;
    const rest = () => source.slice(cursor);
    function consume(pattern) {
      const match = pattern.exec(rest());
      if (match) cursor += match[0].length;
      return match;
    }
    function element(depth) {
      if (depth > 20) throw Error('Too many nested elements');
      const open = consume(/^<([A-Za-z][\w-]*|)(?=[\s/>])/);
      if (!open) throw Error('Expected an opening element');
      const tag = open[1] || 'Fragment';
      const props = {};
      for (;;) {
        consume(/^\s+/);
        if (consume(/^\/>/)) return { tag, props, children: [] };
        if (consume(/^>/)) break;
        const attr = consume(/^([\w-]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|\{([A-Za-z]\w*)\}))?/);
        if (!attr) throw Error('Use a quoted value or a named binding');
        if (Object.hasOwn(props, attr[1]) || attr[1] === '__proto__') throw Error('Invalid or duplicate property');
        props[attr[1]] = attr[4] ? bindings[attr[4]] ?? null : attr[2] ?? attr[3] ?? true;
      }
      const children = [];
      for (;;) {
        const close = consume(/^<\/([\w-]*)\s*>/);
        if (close) {
          if (close[1] !== open[1]) throw Error('Closing tag does not match ' + tag);
          return { tag, props, children };
        }
        if (!rest()) throw Error('Missing closing tag for ' + tag);
        if (rest()[0] === '<') children.push(element(depth + 1));
        else {
          const binding = consume(/^\{([A-Za-z]\w*)\}/);
          const text = binding ? null : consume(/^[^<{]+/);
          if (!binding && !text) throw Error('Use a named binding in braces');
          children.push(binding ? bindings[binding[1]] ?? null : text[0]);
        }
      }
    }
    consume(/^\s+/);
    const tree = element(0);
    if (rest().trim()) throw Error('Expected one root element');
    return tree;
  }

  function renderTree(items, previous, memo) {
    return items.map(item => ({
      id: item.id,
      status: !previous.some(old => old.id === item.id) ? 'Mounted'
        : memo && previous.find(old => old.id === item.id).name === item.name ? 'Reused' : 'Rendered'
    }));
  }

  function plan(before, after, immutable, createFirst) {
    return [...new Set([...Object.keys(before), ...Object.keys(after)])].sort().map(name => {
      if (!Object.hasOwn(before, name)) return [name, '+'];
      if (!Object.hasOwn(after, name)) return [name, '-'];
      const old = before[name], next = after[name];
      const fields = [...new Set([...Object.keys(old), ...Object.keys(next)])].filter(key => old[key] !== next[key]);
      const replacement = fields.some(field => immutable.includes(field));
      return [name, replacement ? createFirst ? '+/-' : '-/+' : fields.length ? '~' : '='];
    });
  }

  window.__dev = { mergeDecision, stages, workflow, narrow, parseJSX, renderTree, plan };

  W.ghflow = function () {
    const L = window.__v3lab, p = L.panel('Review a pull request', 'Choose repository rules and see whether the topic branch can join main.', 'dev');
    const draft = L.field(p.controls, 'Draft', 'input', { type: 'checkbox', checked: '' }, draw);
    const conflict = L.field(p.controls, 'Merge conflict', 'input', { type: 'checkbox' }, draw);
    const requireCheck = L.field(p.controls, 'Require CI', 'input', { type: 'checkbox', checked: '' }, draw);
    const status = L.choose(p.controls, 'CI result', ['passed', 'pending', 'failed'], draw);
    const reviews = L.field(p.controls, 'Approvals', 'input', { type: 'number', value: '1', min: '0', max: '10' }, draw);
    const required = L.field(p.controls, 'Required approvals', 'input', { type: 'number', value: '1', min: '0', max: '10' }, draw);
    const strategy = L.choose(p.controls, 'Merge strategy', ['merge', 'squash', 'rebase'], draw);
    function draw() {
      const result = mergeDecision({ draft: draft.checked, conflict: conflict.checked, requireCheck: requireCheck.checked,
        status: status.value, reviews: +reviews.value, required: +required.value, strategy: strategy.value, commits: 3 });
      p.show(L.batches([['main: base'], ['topic: 3 commits'], [result.eligible ? 'Eligible for main' : 'Blocked']], 'Ref'),
        result.eligible ? result.added + ' commits added to main' : result.reasons.join(' · '));
    }
    draw(); return p.root;
  };

  W.ghactions = function () {
    const L = window.__v3lab, p = L.panel('Follow a workflow run', 'Advance one dependency batch. Each test matrix entry is its own job.', 'dev');
    const graph = { lint: [], 'test / Node 22': [], 'test / Node 24': [], package: ['lint', 'test / Node 22', 'test / Node 24'] };
    let complete = 0;
    const event = L.choose(p.controls, 'Event', ['push', 'pull_request', 'workflow_dispatch'], reset);
    const branch = L.choose(p.controls, 'Target branch', ['main', 'topic'], reset);
    const step = L.button(p.controls, 'Run next batch', () => { complete++; draw(); });
    function reset() { complete = 0; draw(); }
    function draw() {
      const rows = workflow(event.value, branch.value, graph);
      step.disabled = complete >= rows.length;
      if (!rows.length) { p.show('Workflow filter did not match'); return; }
      p.show(L.batches(rows.map((row, i) => row.map(job => job + (i < complete ? ' ✓' : ' waiting'))), 'Batch'),
        complete + ' of ' + rows.length + ' batches complete');
    }
    draw(); return p.root;
  };

  W.tsnarrow = function () {
    const L = window.__v3lab, p = L.panel('Narrow a discriminated union', 'Compare the selected state with the cases covered by the switch.', 'dev');
    const states = ['ready', 'failed', 'retrying'];
    const value = L.choose(p.controls, 'Result state', states, draw);
    const retry = L.field(p.controls, 'Handle retrying', 'input', { type: 'checkbox' }, draw);
    function draw() {
      const handled = retry.checked ? states : states.slice(0, 2);
      const { remaining, field } = narrow(states, handled, { state: value.value });
      p.show('In the ' + value.value + ' branch you can read ' + field + '.',
        remaining.length ? 'Default can still receive ' + remaining.join(', ') : 'Default is never',
        L.table(['State', 'Case handled'], states.map(state => [state, handled.includes(state) ? 'Yes' : 'No'])));
    }
    draw(); return p.root;
  };

  W.jsxcompile = function () {
    const L = window.__v3lab, p = L.panel('From JSX to an element tree', 'Edit tags, quoted attributes or the name binding. The result is displayed as data.', 'dev');
    const source = L.field(p.controls, 'JSX source', 'textarea', { spellcheck: 'false' }, draw);
    source.value = '<ul><li className="ready">{name}</li></ul>';
    function asCall(node) {
      if (!node || typeof node !== 'object') return JSON.stringify(node);
      return 'createElement(' + [JSON.stringify(node.tag), JSON.stringify(node.props), ...node.children.map(asCall)].join(', ') + ')';
    }
    function draw() {
      try {
        const tree = parseJSX(source.value, { name: 'Gateway' });
        p.show(L.code(asCall(tree)), L.code(JSON.stringify(tree, null, 2)));
      } catch (error) { p.show(error.message); }
    }
    draw(); return p.root;
  };

  W.reacttree = function () {
    const L = window.__v3lab, p = L.panel('Track component identity', 'Change state or reorder the list. Row IDs remain stable.', 'dev');
    let rows = [{ id: 'router', name: 'Router' }, { id: 'switch', name: 'Switch' }], previous = [];
    const memo = L.field(p.controls, 'Memoise unchanged row props', 'input', { type: 'checkbox' }, draw);
    L.button(p.controls, 'Rename router', () => {
      previous = rows;
      rows = rows.map(row => row.id === 'router' ? { ...row, name: row.name === 'Router' ? 'Gateway' : 'Router' } : row);
      draw();
    });
    L.button(p.controls, 'Reverse rows', () => { previous = rows; rows = [...rows].reverse(); draw(); });
    function draw() {
      p.show(L.batches([['Inventory (rendered)'], rows.map(x => x.name)], 'Depth'),
        L.table(['Key', 'Props', 'Reconciliation'], renderTree(rows, previous, memo.checked).map((row, i) => [row.id, rows[i].name, row.status])));
    }
    draw(); return p.root;
  };

  W.tfdag = function () {
    const L = window.__v3lab, p = L.panel('Read an infrastructure dependency graph', 'References create implicit edges. Add an explicit edge or see what a cycle does.', 'dev');
    const explicit = L.field(p.controls, 'Service waits for policy', 'input', { type: 'checkbox' }, draw);
    const cycle = L.field(p.controls, 'Network waits for service', 'input', { type: 'checkbox' }, draw);
    function draw() {
      const graph = { network: cycle.checked ? ['service'] : [], policy: [], service: ['network'], monitor: ['service'] };
      if (explicit.checked) graph.service.push('policy');
      try {
        p.show(L.table(['Resource', 'Dependencies'], Object.entries(graph).map(([id, deps]) => [id, deps.join(', ') || 'None'])),
          L.batches(stages(graph), 'Apply batch'));
      } catch (error) { p.show(error.message); }
    }
    draw(); return p.root;
  };

  W.tfplan = function () {
    const L = window.__v3lab, p = L.panel('Explain a change plan', 'Compare observed objects with desired objects. Name changes require replacement in this model.', 'dev');
    const mode = L.choose(p.controls, 'Desired change', ['Update capacity', 'Replace name', 'Remove cache', 'Add monitor'], draw);
    const first = L.field(p.controls, 'Create before destroy', 'input', { type: 'checkbox' }, draw);
    const symbols = { '+': 'Create', '-': 'Destroy', '~': 'Update', '-/+': 'Destroy then create', '+/-': 'Create then destroy', '=': 'Unchanged' };
    function draw() {
      const current = { app: { name: 'east', capacity: 1 }, cache: { name: 'store' } };
      const desired = structuredClone(current);
      if (mode.value === 'Update capacity') desired.app.capacity++;
      if (mode.value === 'Replace name') desired.app.name = 'west';
      if (mode.value === 'Remove cache') delete desired.cache;
      if (mode.value === 'Add monitor') desired.monitor = { name: 'watch' };
      p.show(L.table(['Address', 'Action', 'Effect'], plan(current, desired, ['name'], first.checked)
        .map(([id, symbol]) => [id, symbol, symbols[symbol]])));
    }
    draw(); return p.root;
  };
})();
