(function () {
  'use strict';

  function bpe(text, merges, maxSteps) {
    const tokens = Array.from(text), history = [];
    for (let turn = 0; turn < maxSteps; turn++) {
      let rank = merges.length, index = -1;
      for (let i = 0; i < tokens.length - 1; i++) {
        const candidate = merges.findIndex(pair => pair[0] === tokens[i] && pair[1] === tokens[i + 1]);
        if (candidate >= 0 && candidate < rank) { rank = candidate; index = i; }
      }
      if (index < 0) break;
      history.push(tokens.slice(index, index + 2).join(' + '));
      tokens.splice(index, 2, tokens[index] + tokens[index + 1]);
    }
    return { tokens, history };
  }

  function usage(input, output, cached, rates) {
    const read = Math.min(Math.max(0, cached), input);
    return ((input - read) * rates.input + read * rates.cached + output * rates.output) / 1e6;
  }

  function gguf(parameters, bits, layers, context, kvHeads, headWidth, precision) {
    const weights = parameters * bits / 8, kv = layers * context * kvHeads * headWidth * precision * 2;
    return { weights, kv, total: weights + kv };
  }

  function sse(text, provider) {
    const frames = [], messages = [];
    let data = [], event = '', done = false;
    for (const line of text.split('\n')) {
      const clean = line.endsWith('\r') ? line.slice(0, -1) : line;
      if (!clean) {
        if (data.length) {
          const payload = data.join('\n');
          frames.push({ event, data: payload });
          if (payload === '[DONE]') done = true;
          else {
            const obj = JSON.parse(payload);
            if (provider === 'messages') {
              if (obj.type === 'content_block_delta' && obj.delta?.text) messages.push(obj.delta.text);
              if (obj.type === 'message_stop') done = true;
            } else if (obj.choices?.[0]?.delta?.content) messages.push(obj.choices[0].delta.content);
          }
        }
        event = ''; data = [];
      } else if (clean.startsWith('data:')) data.push(clean.slice(5).replace(/^ /, ''));
      else if (clean.startsWith('event:')) event = clean.slice(6).replace(/^ /, '');
    }
    return { frames, text: messages.join(''), done };
  }

  function route(providers, policy) {
    const available = providers.filter(p => p.approved && p.capacity >= policy.tokens && p.latency <= policy.maxLatency);
    available.sort((a, b) => policy.prefer === 'latency' ? a.latency - b.latency : a.rate - b.rate);
    const attempts = [];
    for (const provider of available) {
      attempts.push([provider.name, provider.status]);
      if (provider.status === 200) return { provider, attempts };
      if (provider.status !== 429 && provider.status < 500) break;
    }
    return { provider: null, attempts };
  }

  function compact(messages, budget) {
    const used = messages.reduce((sum, message) => sum + message.tokens, 0);
    if (used <= budget) return { messages, used, compacted: 0 };
    // Preserve the task, then retain as many of the most recent turns as fit beside a checkpoint.
    const [task, ...history] = messages;
    const checkpoint = { name: 'Checkpoint', tokens: 6 };
    const kept = [];
    let tokens = task.tokens + checkpoint.tokens;
    for (const message of history.slice().reverse()) {
      if (tokens + message.tokens > budget) break;
      kept.unshift(message); tokens += message.tokens;
    }
    return { messages: [task, checkpoint, ...kept], used: tokens, compacted: history.length - kept.length };
  }

  function hook(tool, scope, hasSensitiveFields) {
    if (!scope.includes(tool)) return { pre: 'deny', post: 'none' };
    return { pre: 'allow', post: hasSensitiveFields ? 'redact' : 'keep' };
  }

  function orchestrate(tasks, mode) {
    let latest = 0;
    const spans = tasks.map(task => {
      const start = mode === 'sequential' ? latest : 0;
      const end = start + task.duration;
      latest = Math.max(latest, end);
      return { ...task, start, end };
    });
    return { spans, latency: latest, tokens: tasks.reduce((sum, task) => sum + task.tokens, 0) };
  }

  function evaluate(calls, scope, maxTurns) {
    const trace = calls.slice(0, maxTurns).map((call, turn) =>
      ({ turn: turn + 1, tool: call.tool, ...hook(call.tool, scope, call.sensitive) }));
    return { trace, stop: calls.length > maxTurns ? 'max-turns' : 'complete',
      score: trace.filter((row, i) => row.pre === calls[i].expected).length };
  }

  window.__aiviz = { bpe, usage, gguf, sse, route, compact, hook, orchestrate, evaluate };
})();
