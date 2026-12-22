/* Retrieval you can inspect.
   ragbench   one question, three ways to find the passage that answers it: words (BM25), meaning (MiniLM embeddings), and both
   chunker    how cutting a document into pieces can cut the answer in half
   The passages, questions and vectors are in src/packs/raglab.json.gz (tools/models/embed_handbook.py). */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets, inl = window.__core.inl;
  const STOP = new Set('a an and are as at be by can do does for from how i if in is it its me my of on or our so that the they this to was we what when where who why with you your much many get not'.split(' '));
  const words = s => (s.toLowerCase().match(/[a-z0-9]+/g) || []).filter(w => !STOP.has(w)).map(w => w.length > 3 ? w.replace(/(ies|es|s)$/, '') : w);
  /** BM25 scores of a question against every document: rare words count more, repeats count less and less, long documents are discounted. */
  function bm25(docs) {
    const N = docs.length, avg = docs.reduce((s, d) => s + d.length, 0) / N, df = new Map();
    docs.forEach(d => new Set(d).forEach(w => df.set(w, (df.get(w) || 0) + 1)));
    const counts = docs.map(d => d.reduce((m, w) => m.set(w, (m.get(w) || 0) + 1), new Map()));
    return q => docs.map((d, i) => words(q).reduce((s, w) => { const f = counts[i].get(w); return f ? s + Math.log(1 + (N - df.get(w) + 0.5) / (df.get(w) + 0.5)) * f * 2.2 / (f + 1.2 * (0.25 + 0.75 * d.length / avg)) : s; }, 0));
  }
  function vectors(b64, dim) {
    const raw = Uint8Array.from(atob(b64), c => c.charCodeAt(0)), q = new Int8Array(raw.buffer), out = [];
    for (let i = 0; i < q.length; i += dim) { const v = Float32Array.from(q.subarray(i, i + dim)), n = Math.hypot(...v); out.push(v.map(x => x / n)); }
    return out;
  }
  const order = scores => scores.map((s, i) => [s, i]).sort((a, b) => b[0] - a[0] || a[1] - b[1]).map(r => r[1]);
  /** Reciprocal rank fusion: a passage earns 1 / (60 + its rank) from every list it appears in. */
  function fuse(byWords, byMeaning) {
    const a = order(byWords), b = order(byMeaning);
    return byWords.map((s, i) => (s > 0 ? 1 / (61 + a.indexOf(i)) : 0) + 1 / (61 + b.indexOf(i)));
  }
  let loading;
  const load = () => loading || (loading = window.__pack('raglab').then(t => {
    const d = JSON.parse(t);
    return Object.assign(d, { score: bm25(d.passages.map(p => words(p.join(' ')))), P: vectors(d.passageVectors, d.dim), Q: vectors(d.queryVectors, d.dim) });
  }));
  window.__rag = { load, words, bm25, order, fuse };

  W.ragbench = function (args) {
    const a = args || {}, root = V.card(a.title || 'Find the passage that answers the question', a.about || 'Twenty passages from a staff handbook, ten questions, three ways to search. ✓ marks the passage that holds the answer.');
    const status = h('p', { class: 'vz-note', text: 'Unpacking the handbook…' });
    root.append(status);
    load().then(d => {
      status.remove();
      let at = a.start || 0, own = '';
      const picks = h('div', { class: 'rg-asks', role: 'group', 'aria-label': 'Questions' }), chips = d.queries.map((q, i) => { const b = h('button', { type: 'button', text: q.q }); b.addEventListener('click', () => { at = i; own = ''; free.value = ''; show(); }); picks.append(b); return b; });
      const free = h('input', { type: 'text', class: 'rg-own', placeholder: 'or type your own (word matching only)', 'aria-label': 'Your own question' });
      free.addEventListener('input', () => { own = free.value.trim(); show(); });
      const knobs = h('div', { class: 'vz-row' });
      const k = V.slider(knobs, 'Passages to keep (k)', { min: 1, max: 6, value: a.k || 3 }, show);
      const floor = V.slider(knobs, 'Ignore meaning scores below', { min: 0, max: 0.5, step: 0.05, value: 0, format: v => v.toFixed(2) }, show);
      const cols = h('div', { class: 'rg-cols' }), why = h('p', { class: 'vz-note' }), prompt = h('pre', { class: 'rg-prompt', tabindex: '0', 'aria-label': 'Prompt that would be sent' }), verdict = h('p', { class: 'vz-note', role: 'status' });
      const useRow = h('div', { class: 'vz-row' }), sums = h('div', {});
      const method = V.segments(useRow, 'Method used for the prompt', [['w', 'Words'], ['m', 'Meaning'], ['b', 'Both']], 'b', show);
      root.append(picks, free, knobs, why, cols, h('h5', { text: 'What the model would be given' }), useRow, prompt, verdict, h('h5', { text: 'All ten questions with these settings' }), sums);

      /** The kept passages of each method for one question, best first, as [index, score]. */
      function search(q, vec) {
        const w = d.score(q), m = vec ? d.P.map(p => p.reduce((s, x, i) => s + x * vec[i], 0)) : null, cut = m && m.map(s => s < floor.value ? 0 : s);
        const best = (scores, ok) => order(scores).filter(i => ok(i)).slice(0, k.value).map(i => [i, scores[i]]);
        const byWords = best(w, i => w[i] > 0);
        if (!m) return { w: byWords, m: null, b: null };
        const both = fuse(w, m);
        return { w: byWords, m: best(m, i => cut[i] > 0), b: best(both, i => w[i] > 0 || cut[i] > 0) };
      }
      function show() {
        const q = own || d.queries[at].q, gold = own ? null : d.queries[at].gold, r = search(q, own ? null : d.Q[at]);
        chips.forEach((b, i) => b.setAttribute('aria-pressed', String(!own && i === at)));
        why.textContent = own ? 'Your question is scored by word matching only: the embedding model itself is too large to put in this page.' : d.queries[at].why;
        const col = (title, sub, list, digits) => h('div', {}, [h('h5', { text: title }), h('p', { class: 'vz-note', text: sub }), list === null ? h('p', { class: 'vz-note', text: 'Not available for your own question.' }) : !list.length ? h('p', { class: 'vz-note', text: 'Nothing found.' }) : h('ol', {}, list.map(([i, s]) => {
          const bar = h('i', {}); bar.style.setProperty('--p', Math.min(100, s / (list[0][1] || 1) * 100) + '%');
          return h('li', { class: gold && gold.includes(i) ? 'gold' : '', title: d.passages[i][1] }, [h('span', { text: (gold && gold.includes(i) ? '✓ ' : '') + d.passages[i][0] }), h('b', { text: s.toFixed(digits) }), bar]);
        }))]);
        cols.replaceChildren(col('Words', 'BM25: rare shared words', r.w, 1), col('Meaning', 'cosine similarity of embeddings', r.m, 2), col('Both', 'the two rankings merged', r.b, 3));
        const kept = r[method.value] || r.w;
        prompt.textContent = 'Answer from the passages below and name the one you used.\nIf they do not contain the answer, say that the handbook does not say.\n\n' + (kept.length ? kept.map(([i], n) => '[' + (n + 1) + '] ' + d.passages[i][0] + '. ' + d.passages[i][1]).join('\n\n') : '(no passages passed the threshold)') + '\n\nQuestion: ' + q;
        const found = gold && gold.some(g => kept.some(([i]) => i === g));
        verdict.className = 'vz-note ' + (own ? '' : gold.length ? (found ? 'rg-good' : 'rg-bad') : (kept.length ? 'rg-bad' : 'rg-good'));
        verdict.textContent = own ? '' : gold.length ? (found ? '✓ The answer is in the context. The model can still get it wrong, but it has a chance.' : '✗ The answer is not in the context. No model can fix that; the best it can do is say so.')
          : kept.length ? '✗ The handbook has no answer, yet passages were sent. A model that trusts its context may invent one.' : '✓ Nothing relevant was found, so the application can say “I don’t know” without asking the model.';
        const rows = [['Words', 'w'], ['Meaning', 'm'], ['Both', 'b']].map(([name, key]) => {
          let hits = 0, first = 0, mrr = 0, n = 0, quiet = '';
          d.queries.forEach((x, i) => { const list = search(x.q, d.Q[i])[key]; if (!x.gold.length) { quiet = list.length ? 'no' : 'yes'; return; } n++; const rank = list.findIndex(([j]) => x.gold.includes(j)); if (rank >= 0) { hits++; mrr += 1 / (rank + 1); } if (rank === 0) first++; });
          return [name, hits + ' of ' + n, first + ' of ' + n, (mrr / n).toFixed(2), quiet];
        });
        sums.replaceChildren(h('div', { class: 'tw' }, [h('table', {}, [h('thead', {}, [h('tr', {}, ['Method', 'In the top ' + k.value, 'Ranked first', 'MRR', 'Quiet if no answer'].map(t => h('th', { scope: 'col', text: t })))]), h('tbody', {}, rows.map(r2 => h('tr', {}, r2.map(t => h('td', { text: String(t) })))))])]));
      }
      show();
    }, e => { status.textContent = 'The handbook could not be unpacked: ' + e.message; });
    return root;
  };

  const DOC = [
    'Power failures at the Harbour site. This note covers the first hour and is written for whoever is on duty.',
    'The battery in the server room carries the core switch, the gateway and the door controllers. It does not carry the printers, the access points in the canteen or the crane office. With a fresh battery the load lasts about 25 minutes. After two years in service expect closer to 15, because the cells lose capacity.',
    'Call the facilities manager first. They can start the generator from their phone, and only they may reset the main breaker. The generator needs four minutes to reach a steady voltage. Do not restart servers during those minutes.',
    'When the green lamp on the panel stays lit for a full minute, start the storage server, wait until its disks are listed, and only then start the other machines. Starting them in another order leaves the file shares read-only until somebody notices.'
  ];
  const ANSWER = 'With a fresh battery the load lasts about 25 minutes. After two years in service expect closer to 15';
  /** Cut a text into pieces. Returns [start, end) character ranges. */
  function pieces(text, how, size, overlap) {
    const tokens = [...text.matchAll(/\S+/g)].map(m => [m.index, m.index + m[0].length]);
    if (how === 'words') {
      const out = [], step = Math.max(1, Math.round(size * (1 - overlap)));
      for (let i = 0; i < tokens.length; i += step) { const last = Math.min(tokens.length, i + size) - 1; out.push([tokens[i][0], tokens[last][1]]); if (last === tokens.length - 1) break; }
      return out;
    }
    const units = how === 'sentences' ? [...text.matchAll(/[^.\n]+\.(?=\s|$)/g)].map(m => [m.index + m[0].search(/\S/), m.index + m[0].length]) : [...text.matchAll(/[^\n]+/g)].map(m => [m.index, m.index + m[0].length]);
    if (how === 'paragraphs') return units;
    const count = ([s, e]) => (text.slice(s, e).match(/\S+/g) || []).length, out = [];
    let i = 0;
    while (i < units.length) {
      let j = i, n = 0;
      while (j < units.length && (j === i || n + count(units[j]) <= size)) n += count(units[j++]);
      out.push([units[i][0], units[j - 1][1]]);
      if (j >= units.length) break;
      let back = j, extra = 0;
      while (back - 1 > i && extra + count(units[back - 1]) <= size * overlap) extra += count(units[--back]);
      i = back;
    }
    return out;
  }
  window.__rag.pieces = pieces;
  W.chunker = function (args) {
    const a = args || {}, root = V.card(a.title || 'Where does the knife fall?', a.about || 'A question about battery time needs two neighbouring sentences, which are underlined. Change how the document is cut and see whether one piece still holds both.');
    const row = h('div', { class: 'vz-row' }), page = h('div', { class: 'rg-doc' }), text = DOC.join('\n');
    root.append(row);
    const how = V.segments(row, 'Cut by', [['words', 'Every n words'], ['sentences', 'Whole sentences'], ['paragraphs', 'Paragraphs']], a.how || 'words', show);
    const size = V.slider(row, 'Piece size', { min: 10, max: 120, step: 5, value: a.size || 30, format: v => v + ' words' }, show), overlap = V.slider(row, 'Overlap', { min: 0, max: 0.5, step: 0.1, value: 0, format: v => Math.round(v * 100) + '%' }, show);
    const tiles = V.tiles(root, [['n', 'Pieces'], ['mean', 'Words in a piece'], ['extra', 'Text stored twice'], ['whole', 'Pieces holding the whole answer']]);
    root.append(page);
    const note = h('p', { class: 'vz-note', role: 'status' });
    root.append(note);
    const a0 = text.indexOf(ANSWER), a1 = a0 + ANSWER.length;
    function show() {
      const cuts = pieces(text, how.value, size.value, overlap.value), n = ([s, e]) => (text.slice(s, e).match(/\S+/g) || []).length, total = n([0, text.length]), stored = cuts.reduce((s, c) => s + n(c), 0);
      size.input.disabled = how.value === 'paragraphs'; overlap.input.disabled = how.value === 'paragraphs';
      const marks = new Set([0, text.length, a0, a1]);
      cuts.forEach(([s, e]) => { marks.add(s); marks.add(e); });
      for (let i = 0; i < text.length; i++) if (text[i] === '\n') { marks.add(i); marks.add(i + 1); }
      const edges = [...marks].sort((x, y) => x - y), out = [];
      let para = h('p', {});
      for (let i = 0; i + 1 < edges.length; i++) {
        const [s, e] = [edges[i], edges[i + 1]], bit = text.slice(s, e);
        if (bit === '\n') { out.push(para); para = h('p', {}); continue; }
        const inside = cuts.map((c, k) => c[0] <= s && e <= c[1] ? k : -1).filter(k => k >= 0), start = cuts.findIndex(c => c[0] === s);
        if (start >= 0) para.append(h('b', { class: 'rg-n', text: String(start + 1) }));
        para.append(h('span', { class: (inside.length > 1 ? 'both' : inside.length ? 'c' + inside[0] % 3 : '') + (s >= a0 && e <= a1 ? ' ans' : ''), text: bit }));
      }
      out.push(para);
      page.replaceChildren(...out);
      const whole = cuts.map((c, k) => c[0] <= a0 && a1 <= c[1] ? k + 1 : 0).filter(Boolean);
      tiles.set({ n: cuts.length, mean: Math.round(stored / cuts.length), extra: Math.round((stored / total - 1) * 100) + '%', whole: whole.length ? 'number ' + whole.join(', ') : 'none' });
      note.textContent = whole.length ? 'Piece ' + whole[0] + ' can answer “How long does an old battery last?” on its own.' + (stored / cuts.length > 70 ? ' It also carries a lot of text about other things, which blurs its embedding and fills the prompt.' : '')
        : 'No piece holds both sentences. A search may return the half that says 25 minutes, and the model will answer 25, confidently and wrongly.';
    }
    show();
    return root;
  };
})();
