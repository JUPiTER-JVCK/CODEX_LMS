(function () {
  'use strict';
  const W = window.__widgets, A = () => window.__aiviz;
  const { h } = window.__core;

  W.aitokens = function () {
    const L = window.__v3lab, p = L.panel('Inspect token merges and cost', 'Step through a small illustrative merge list. Real model tokenisers have different vocabularies.', 'ai');
    const prompt = L.field(p.controls, 'Prompt text', 'textarea', { maxlength: '180' }, reset);
    prompt.value = 'banana bandana';
    const budget = L.field(p.controls, 'Context capacity', 'input', { type: 'number', min: '16', max: '256', value: '32' }, draw);
    const reserve = L.field(p.controls, 'Output reserve', 'input', { type: 'number', min: '0', max: '64', value: '8' }, draw);
    let steps = 0;
    const step = L.button(p.controls, 'Merge next pair', () => { steps++; draw(); });
    L.button(p.controls, 'Reset merges', reset);
    const pairs = [['a','n'],['b','an'],['an','a'],['ban','ana']];
    function reset() { steps = 0; draw(); }
    function draw() {
      const { tokens, history } = A().bpe(prompt.value, pairs, steps);
      step.disabled = A().bpe(prompt.value, pairs, steps + 1).history.length === history.length;
      const output = Math.max(0, +reserve.value), total = tokens.length + output;
      p.show(L.code(JSON.stringify(tokens)), 'Merges: ' + (history.join(', ') || 'None'),
        L.bars([['Input', tokens.length, tokens.length + ' tokens'], ['Reserved output', output, output + ' tokens']], +budget.value),
        total + '/' + budget.value + ' context tokens · ' + (total > +budget.value ? 'Over capacity' : 'Fits') +
        ' · Estimate $' + A().usage(tokens.length, output, 0, { input: 2, cached: 0.2, output: 8 }).toFixed(6));
    }
    draw(); return p.root;
  };

  W.aigguf = function () {
    const L = window.__v3lab, p = L.panel('Estimate local model memory', 'Compare the weight estimate with memory for attention keys and values.', 'ai');
    const size = L.choose(p.controls, 'Parameters, billions', ['3', '4', '7', '13'], draw);
    const quant = L.choose(p.controls, 'Bits per weight', ['4', '8', '16'], draw);
    const context = L.choose(p.controls, 'Context tokens', ['2048', '4096', '8192', '16384'], draw);
    const capacity = L.field(p.controls, 'Available RAM or VRAM, GiB', 'input', { type: 'number', value: '8', min: '1', max: '256' }, draw);
    function draw() {
      const bytes = A().gguf(+size.value * 1e9, +quant.value, 32, +context.value, 8, 128, 2);
      const gib = value => value / 2 ** 30;
      const rows = [['Weights', bytes.weights], ['KV cache', bytes.kv], ['Subtotal', bytes.total]];
      p.show(L.bars(rows.map(([label, value]) => [label, gib(value), gib(value).toFixed(2) + ' GiB']), +capacity.value),
        gib(bytes.total) > +capacity.value ? 'Exceeds the stated memory budget' : 'Fits the estimate. Allow for runtime and quantisation overhead.',
        'Cache model: 32 layers · 8 KV heads · width 128 · 2 bytes per value');
    }
    draw(); return p.root;
  };

  W.aissee = function () {
    const L = window.__v3lab, p = L.panel('Assemble a streamed answer', 'Step through recorded SSE frames and compare the two completion signals.', 'ai');
    const messages = [
      ['message_start', { type: 'message_start' }],
      ['content_block_delta', { type: 'content_block_delta', delta: { type: 'text_delta', text: 'Ready' } }],
      ['content_block_delta', { type: 'content_block_delta', delta: { type: 'text_delta', text: ' now' } }],
      ['message_delta', { type: 'message_delta', delta: { stop_reason: 'end_turn' } }],
      ['message_stop', { type: 'message_stop' }]
    ].map(([event, value]) => 'event: ' + event + '\ndata: ' + JSON.stringify(value) + '\n\n');
    const completions = ['Ready',' now'].map(content => 'data: ' + JSON.stringify({ choices: [{ delta: { content } }] }) + '\n\n');
    completions.push('data: {"choices":[{"delta":{},"finish_reason":"stop"}]}\n\n', 'data: [DONE]\n\n');
    let position = 1;
    const provider = L.choose(p.controls, 'Provider format', [['messages', 'Anthropic Messages'], ['completions', 'Chat Completions']], reset);
    const step = L.button(p.controls, 'Read next frame', () => { position++; draw(); });
    L.button(p.controls, 'Restart stream', reset);
    function reset() { position = 1; draw(); }
    function draw() {
      const frames = provider.value === 'messages' ? messages : completions;
      const result = A().sse(frames.slice(0, position).join(''), provider.value);
      step.disabled = position >= frames.length;
      const endpoint = provider.value === 'messages' ? '/v1/messages' : '/v1/chat/completions';
      p.show('POST ' + endpoint + ' · Frame ' + position + ' of ' + frames.length,
        L.code(frames[position - 1].trim()), 'Text: ' + (result.text || 'Waiting for a text delta'),
        result.done ? 'Stream complete' : 'Stream open');
    }
    draw(); return p.root;
  };

  W.aigateway = function () {
    const L = window.__v3lab, p = L.panel('Choose an approved model route', 'Apply a latency cap, context limit and fallback policy to a synthetic request.', 'ai');
    const preference = L.choose(p.controls, 'Prefer', ['cost', 'latency'], draw);
    const primary = L.choose(p.controls, 'Economy provider response', ['200', '429', '503', '403'], draw);
    const tokens = L.choose(p.controls, 'Input tokens', ['1000', '8000', '32000'], draw);
    const cached = L.field(p.controls, 'Cached input prefix', 'input', { type: 'checkbox' }, draw);
    const latency = L.field(p.controls, 'Maximum latency, ms', 'input', { type: 'number', value: '900', min: '100', max: '2000' }, draw);
    function draw() {
      const providers = [
        { name: 'Economy', approved: true, capacity: 8000, latency: 650, rate: 2, status: +primary.value },
        { name: 'Fast', approved: true, capacity: 16000, latency: 290, rate: 4, status: 200 },
        { name: 'Unapproved', approved: false, capacity: 100000, latency: 100, rate: 1, status: 200 }
      ];
      const result = A().route(providers, { prefer: preference.value, tokens: +tokens.value, maxLatency: +latency.value });
      const output = [];
      output.push(L.table(['Approved route attempted', 'Status'], result.attempts));
      if (!result.provider) output.push('No approved route completed the request');
      else {
        const rate = result.provider.rate;
        const cost = A().usage(+tokens.value, 100, cached.checked ? +tokens.value / 2 : 0,
          { input: rate, cached: rate / 10, output: rate * 3 });
        output.push('Selected ' + result.provider.name + ' · Estimated usage $' + cost.toFixed(5));
      }
      p.show(...output);
    }
    draw(); return p.root;
  };
})();
