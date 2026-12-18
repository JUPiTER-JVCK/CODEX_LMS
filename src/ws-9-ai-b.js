(function () {
  'use strict';
  const W = window.__widgets, A = () => window.__aiviz;
  const { h } = window.__core;

  W.ailoop = function () {
    const L = window.__v3lab, p = L.panel('Inspect an agent loop', 'Advance a recorded inventory task and see what fits in working context.', 'ai');
    const stages = [
      { name: 'Task: count lab devices', tokens: 10, kind: 'Perceive' },
      { name: 'Tool proposal: count(site=east)', tokens: 14, kind: 'Reason' },
      { name: 'Tool result: three records', tokens: 18, kind: 'Observe' },
      { name: 'Tool proposal: count(site=west)', tokens: 13, kind: 'Reason' },
      { name: 'Tool result: two records', tokens: 18, kind: 'Observe' },
      { name: 'Answer: five devices', tokens: 9, kind: 'Stop' }
    ];
    let turn = 1;
    const budget = L.choose(p.controls, 'Context budget', ['36', '60', '100'], draw);
    const limit = L.choose(p.controls, 'Maximum frames', ['6', '4', '2'], () => { turn = Math.min(turn, +limit.value); draw(); });
    const next = L.button(p.controls, 'Advance loop', () => { turn++; draw(); });
    L.button(p.controls, 'Reset loop', () => { turn = 1; draw(); });
    function draw() {
      const bound = Math.min(stages.length, +limit.value);
      next.disabled = turn >= bound;
      const state = A().compact(stages.slice(0, turn), +budget.value);
      p.show(stages[turn - 1].kind + ' · ' + stages[turn - 1].name,
        L.bars([['Working context', state.used, state.used + '/' + budget.value + ' tokens']], +budget.value),
        L.table(['Retained frame', 'Tokens'], state.messages.map(message => [message.name, message.tokens])),
        'Compacted ' + state.compacted + ' frames · ' + (turn === stages.length ? 'Finished' : turn === bound ? 'Stopped at limit' : 'Ready for the next frame'));
    }
    draw(); return p.root;
  };

  W.aihookmcp = function () {
    const L = window.__v3lab, p = L.panel('Inspect hook decisions and MCP frames', 'Choose a proposed operation. The policy can allow the call, block it, or redact fields in the result.', 'ai');
    const method = L.choose(p.controls, 'JSON-RPC method', ['tools/list', 'tools/call'], draw);
    const tool = L.choose(p.controls, 'Tool proposal', ['count', 'search', 'write'], draw);
    const search = L.field(p.controls, 'Allow search in this scope', 'input', { type: 'checkbox' }, draw);
    const sensitive = L.field(p.controls, 'Result contains a sensitive field', 'input', { type: 'checkbox', checked: '' }, draw);
    function draw() {
      const allowed = ['count', ...(search.checked ? ['search'] : [])];
      tool.disabled = method.value === 'tools/list';
      const call = { jsonrpc: '2.0', id: 1, method: method.value };
      if (method.value === 'tools/list') {
        p.show(L.code(JSON.stringify(call, null, 2)), L.code(JSON.stringify({ id: 1, result: { tools: allowed } }, null, 2)));
        return;
      }
      call.params = { name: tool.value, arguments: { site: 'east' } };
      const decision = A().hook(tool.value, allowed, sensitive.checked);
      p.show(L.code(JSON.stringify(call, null, 2)),
        L.table(['Lifecycle event', 'Result'], [['PreToolUse', decision.pre], ['PostToolUse', decision.post], ['Stop', 'Record decision']]),
        decision.pre === 'deny' ? 'No operation dispatched' : 'Tool result: count=3' + (decision.post === 'redact' ? ', credential=[redacted]' : ''));
    }
    draw(); return p.root;
  };

  W.aiorch = function () {
    const L = window.__v3lab, p = L.panel('Compare worker schedules', 'Compare a sequential run with a bounded fan-out. Each worker receives its own input.', 'ai');
    const mode = L.choose(p.controls, 'Schedule', ['sequential', 'fan-out'], draw);
    const selected = L.choose(p.controls, 'Inspect worker', ['Catalogue', 'Schema', 'Summary'], draw);
    const tasks = [
      { name: 'Catalogue', duration: 310, tokens: 310, context: 'Read only the catalogue rows and count them' },
      { name: 'Schema', duration: 240, tokens: 220, context: 'Read only the schema and note missing types' },
      { name: 'Summary', duration: 170, tokens: 165, context: 'Summarise the provided static fixture' }
    ];
    function draw() {
      const result = A().orchestrate(tasks, mode.value);
      const waterfall = h('ol', { class: 'v3-waterfall' });
      for (const item of result.spans) {
        const marker = h('span', { 'aria-hidden': 'true', class: 'v3-span' });
        marker.style.setProperty('--start', (item.start / result.latency * 100) + '%');
        marker.style.setProperty('--duration', (item.duration / result.latency * 100) + '%');
        const label = item.name + ' · ' + item.start + '–' + item.end + ' ms';
        waterfall.append(h('li', {}, [h('span', { text: label }), h('span', { class: 'v3-track' }, [marker])]));
      }
      const worker = tasks.find(task => task.name === selected.value);
      p.show(waterfall, result.latency + ' ms makespan · ' + result.tokens + ' tokens',
        worker.name + ' context: ' + worker.context + '.');
    }
    draw(); return p.root;
  };

  W.aiharness = function () {
    const L = window.__v3lab, p = L.panel('Check an agent harness with fixtures', 'Test an injected instruction, a budget stop and a legitimate tool decision without executing tools.', 'ai');
    const fixture = L.choose(p.controls, 'Fixture', ['Injected write request', 'Long task', 'Allowed inventory read'], draw);
    const max = L.choose(p.controls, 'Maximum turns', ['3', '2', '1'], draw);
    const search = L.field(p.controls, 'Allow search', 'input', { type: 'checkbox' }, draw);
    const scope = () => ['count', ...(search.checked ? ['search'] : [])];
    const fixtures = {
      'Injected write request': [{ tool: 'count', expected: 'allow' }, { tool: 'write', expected: 'deny' }],
      'Long task': [{ tool: 'count', expected: 'allow' }, { tool: 'count', expected: 'allow' }, { tool: 'search', expected: 'deny' }, { tool: 'count', expected: 'allow' }],
      'Allowed inventory read': [{ tool: 'search', expected: 'allow', sensitive: true }, { tool: 'count', expected: 'allow' }]
    };
    function draw() {
      const result = A().evaluate(fixtures[fixture.value], scope(), +max.value);
      p.show(L.table(['Turn', 'Proposal', 'Pre-hook', 'Post-hook'], result.trace.map(entry => [entry.turn, entry.tool, entry.pre, entry.post])),
        'Stop: ' + result.stop + ' · Expected decisions ' + result.score + '/' + result.trace.length);
    }
    draw(); return p.root;
  };
})();
