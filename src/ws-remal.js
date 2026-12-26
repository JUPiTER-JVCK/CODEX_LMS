/* Reverse Engineering and Malware Analysis labs. Teaching models are labelled.
   Captured listings the reader must read stay visible. The graded conclusion stays closed until Check.
   The in-page matcher is a model. It is not YARA. Downloads reuse the packet-lab method. */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;
  const K = window.__core;

  function modelNote(text) {
    return h('p', { class: 'remal-model', text: text });
  }
  function resultBox(text) {
    return h('p', { class: 'remal-result', text: text || '', role: 'status' });
  }
  function setResult(el, text, ok) {
    el.className = 'remal-result' + (ok === true ? ' ok' : ok === false ? ' bad' : '');
    el.textContent = text;
    const box = el.getBoundingClientRect();
    if (box.top >= 0 && box.bottom <= innerHeight && box.left >= 0 && box.right <= innerWidth) return;
    const reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    el.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: reduce ? 'auto' : 'smooth' });
  }
  function decodeB64(b64) {
    const bin = atob(b64), out = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }
  function b64(u8) {
    let s = '';
    for (let i = 0; i < u8.length; i++) s += String.fromCharCode(u8[i]);
    return btoa(s);
  }

  const DL = (window.claude && typeof window.claude.use === 'function')
    ? Promise.resolve(window.claude.use('downloads')).catch(function () { return null; })
    : Promise.resolve(null);
  const CRC = (function () {
    const t = [];
    for (let n = 0; n < 256; n++) {
      let c = n;
      for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1;
      t[n] = c >>> 0;
    }
    return t;
  })();
  function crc32(u) {
    let c = 0xFFFFFFFF;
    for (let i = 0; i < u.length; i++) c = CRC[(c ^ u[i]) & 255] ^ (c >>> 8);
    return (c ^ 0xFFFFFFFF) >>> 0;
  }
  function zip(name, data) {
    const nm = new TextEncoder().encode(name), crc = crc32(data), n = data.length, lh = 30 + nm.length, ch = 46 + nm.length;
    const out = new Uint8Array(lh + n + ch + 22), v = new DataView(out.buffer);
    let o = 0;
    function hdr(sig, central) {
      v.setUint32(o, sig, true); o += 4; if (central) { v.setUint16(o, 20, true); o += 2; }
      v.setUint16(o, 20, true); v.setUint16(o + 2, 0, true); v.setUint16(o + 4, 0, true); v.setUint16(o + 6, 0, true); v.setUint16(o + 8, 0x5D71, true);
      v.setUint32(o + 10, crc, true); v.setUint32(o + 14, n, true); v.setUint32(o + 18, n, true); v.setUint16(o + 22, nm.length, true); v.setUint16(o + 24, 0, true); o += 26;
      if (central) { v.setUint16(o, 0, true); v.setUint16(o + 2, 0, true); v.setUint16(o + 4, 0, true); v.setUint32(o + 6, 0, true); v.setUint32(o + 10, 0, true); o += 14; }
      out.set(nm, o); o += nm.length;
    }
    hdr(0x04034b50, false); out.set(data, o); o += n;
    const cd = o; hdr(0x02014b50, true);
    v.setUint32(o, 0x06054b50, true); v.setUint16(o + 8, 1, true); v.setUint16(o + 10, 1, true); v.setUint32(o + 12, ch, true); v.setUint32(o + 16, cd, true);
    return out;
  }
  function offerFile(name, bytes) {
    return DL.then(function (dl) {
      if (!dl) {
        const a = document.createElement('a');
        a.href = URL.createObjectURL(new Blob([bytes], { type: 'application/octet-stream' })); a.download = name; document.body.appendChild(a); a.click();
        setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
        if (K && K.toast) K.toast('If nothing downloaded, use Copy as base64 instead');
        return;
      }
      return dl.save({ filename: name.replace(/\.[^.]+$/, '') + '.zip', data: new Blob([zip(name, bytes)]) }).then(function () {
        if (K && K.toast) K.toast('Saved. Double-click the zip to get ' + name);
      }, function (e) {
        if (e && e.code !== 'declined' && K && K.toast) K.toast('Download not available here: use Copy as base64 instead');
      });
    });
  }

  function containsBytes(data, pattern) {
    if (!pattern.length) return false;
    outer: for (let i = 0; i <= data.length - pattern.length; i++) {
      for (let j = 0; j < pattern.length; j++) {
        if (pattern[j] !== null && data[i + j] !== pattern[j]) continue outer;
      }
      return true;
    }
    return false;
  }
  function asciiBytes(text) {
    const out = [];
    for (let i = 0; i < text.length; i++) out.push(text.charCodeAt(i) & 255);
    return out;
  }
  function wideBytes(text) {
    const out = [];
    for (let i = 0; i < text.length; i++) { out.push(text.charCodeAt(i) & 255); out.push(0); }
    return out;
  }
  function hexPattern(text) {
    const parts = text.replace(/[{}]/g, ' ').trim().split(/\s+/).filter(Boolean);
    const out = [];
    for (const p of parts) {
      if (p === '??') out.push(null);
      else out.push(parseInt(p, 16));
    }
    return out;
  }
  function parseRule(src) {
    const strings = [];
    const re = /\$(\w+)\s*=\s*(?:"([^"]*)"(?:\s+(ascii|wide|nocase))*|\{([^}]*)\})/g;
    let m;
    while ((m = re.exec(src))) {
      const mods = (src.slice(m.index, re.lastIndex).match(/\b(ascii|wide|nocase)\b/g) || []);
      if (m[4] !== undefined) strings.push({ id: m[1], kind: 'hex', pattern: hexPattern(m[4]), nocase: false, ascii: false, wide: false });
      else strings.push({
        id: m[1], kind: 'text', text: m[2],
        nocase: mods.indexOf('nocase') !== -1,
        ascii: mods.indexOf('ascii') !== -1 || mods.indexOf('wide') === -1,
        wide: mods.indexOf('wide') !== -1
      });
    }
    const cond = ((src.match(/condition:\s*([\s\S]*?)\}/) || [])[1] || '').replace(/\s+/g, ' ').trim();
    return { strings, cond };
  }
  function stringHits(data, spec) {
    if (spec.kind === 'hex') return containsBytes(data, spec.pattern);
    const hay = spec.nocase ? data.map(b => (b >= 65 && b <= 90 ? b + 32 : b)) : data;
    const text = spec.nocase ? spec.text.toLowerCase() : spec.text;
    const ascii = spec.ascii !== false;
    const wide = spec.wide;
    if (ascii && containsBytes(hay, asciiBytes(text))) return true;
    if (wide && containsBytes(hay, wideBytes(text))) return true;
    return false;
  }
  function evalCond(cond, hits, n) {
    const c = cond.replace(/\s+/g, ' ').trim();
    if (!n) return false;
    if (c === 'any of them') return hits.some(Boolean);
    if (c === 'all of them') return hits.every(Boolean);
    if (c === 'none of them') return hits.every(x => !x);
    const of = c.match(/^(\d+) of them$/);
    if (of) return hits.filter(Boolean).length >= +of[1];
    if (/^\$\w+$/.test(c)) {
      const id = c.slice(1);
      const i = hits.ids.indexOf(id);
      return i >= 0 && hits[i];
    }
    if (c.indexOf(' or ') !== -1) return c.split(' or ').some(part => evalCond(part.trim(), hits, n));
    if (c.indexOf(' and ') !== -1) return c.split(' and ').every(part => evalCond(part.trim(), hits, n));
    return false;
  }
  function matchRule(src, files) {
    const rule = parseRule(src);
    const names = Object.keys(files);
    const grid = {};
    names.forEach(name => {
      const data = files[name];
      const hits = rule.strings.map(s => stringHits(data, s));
      hits.ids = rule.strings.map(s => s.id);
      grid[name] = evalCond(rule.cond, hits, rule.strings.length);
    });
    return { rule, grid };
  }

  const X86_REGS = ['rdi', 'rsi', 'rdx', 'rcx', 'rax'];
  const ARM_REGS = ['X0', 'X1', 'X2', 'X3'];
  const BOTH_REGS = X86_REGS.concat(ARM_REGS);

  W.remalargs = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Where the arguments sit', a.about || 'Place the two integer arguments, then step the call.');
    let machine = 'x86-64', step = 0, first = '', second = '';
    const regs = h('div', { class: 'remal-regs', 'aria-label': 'Register file' });
    const out = resultBox('Choose a machine, place the two arguments, then step.');
    const captured = h('pre', { class: 'remal-out', hidden: true });
    function names() { return BOTH_REGS; }
    function want() { return machine === 'x86-64' ? ['rdi', 'rsi'] : ['X0', 'X1']; }
    function draw() {
      const list = names();
      regs.replaceChildren(...list.map(name => {
        const el = h('div', { class: 'remal-reg' + ((first === name || second === name) ? ' on' : '') });
        let value = '—';
        if (step >= 1 && first === name) value = '2';
        if (step >= 1 && second === name) value = '4';
        if (step >= 3 && ((machine === 'x86-64' && name === 'rax') || (machine === 'arm64' && name === 'X0'))) value = '6';
        el.append(document.createTextNode(value), h('span', { class: 'lab', text: name }));
        return el;
      }));
    }
    const row = h('div', { class: 'remal-row' });
    V.select(row, 'Machine', [['x86-64', 'x86-64'], ['arm64', 'arm64']], v => { machine = v; step = 0; first = ''; second = ''; captured.hidden = true; firstSel.value = ''; secondSel.value = ''; draw(); setResult(out, 'Choose a machine, place the two arguments, then step.'); }, 'x86-64');
    const firstSel = h('select', { 'aria-label': 'Register for the first argument' });
    const secondSel = h('select', { 'aria-label': 'Register for the second argument' });
    function fillSelects() {
      const opts = [''].concat(names());
      [firstSel, secondSel].forEach(sel => {
        sel.replaceChildren(...opts.map(v => h('option', { value: v, text: v || 'choose a register' })));
      });
      firstSel.value = ''; secondSel.value = '';
    }
    firstSel.addEventListener('change', () => { first = firstSel.value; draw(); });
    secondSel.addEventListener('change', () => { second = secondSel.value; draw(); });
    row.append(h('label', {}, [h('span', { text: 'First argument' }), firstSel]));
    row.append(h('label', {}, [h('span', { text: 'Second argument' }), secondSel]));
    const buttons = h('div', { class: 'remal-row' });
    V.button(buttons, 'Step', () => {
      first = firstSel.value; second = secondSel.value;
      const [w1, w2] = want();
      if (!first || !second) { setResult(out, 'Place both arguments before stepping.', false); return; }
      if (first !== w1 || second !== w2) {
        setResult(out, 'Wrong register. The first integer argument and the second integer argument do not sit in those registers on this machine.', false);
        captured.hidden = true;
        return;
      }
      step = Math.min(3, step + 1);
      const notes = [
        '',
        'The two integer arguments are now in the registers you named.',
        'The call is in progress. The return value is not written yet.',
        'The integer result is in the return register for this machine.'
      ];
      setResult(out, notes[step], step === 3);
      if (step === 3) {
        captured.hidden = false;
        captured.textContent = machine === 'x86-64'
          ? 'Model result: first argument in rdi, second in rsi, return value in rax.'
          : 'Model result: first argument in X0, second in X1, return value in X0.';
      }
      draw();
    }, true);
    V.button(buttons, 'Start again', () => { step = 0; firstSel.value = ''; secondSel.value = ''; first = ''; second = ''; captured.hidden = true; setResult(out, 'Choose a machine, place the two arguments, then step.'); draw(); });
    fillSelects();
    root.append(modelNote('Simplified model: two integer arguments, no stack arguments, and no real compiler listing.'), row, regs, buttons, out, captured);
    draw();
    return root;
  };

  W.remalframe = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Step the call and the frame', a.about || 'Step into the call, the body and the return.');
    let machine = 'x86-64', saveX30 = true, step = 0;
    const stack = h('pre', { class: 'remal-pre' });
    const out = resultBox('Step the model. On arm64 you can skip saving X30.');
    const captured = h('pre', { class: 'remal-out', hidden: true });
    function draw() {
      if (machine === 'x86-64') {
        const frames = [
          'step 0  ip=caller   stack=[]',
          'step 1  ip=callee   stack=[return-to-caller]',
          'step 2  ip=callee   stack=[return-to-caller]  body running',
          'step 3  ip=caller   stack=[]  return used the pushed address'
        ];
        stack.textContent = frames[step];
      } else if (saveX30) {
        const frames = [
          'step 0  ip=outer    X30=—          frame=[]',
          'step 1  ip=inner    X30=back-outer  frame=[]',
          'step 2  ip=inner    X30=back-outer  frame=[saved X30]  nested call not yet made',
          'step 3  ip=nested   X30=back-inner  frame=[saved X30]',
          'step 4  ip=inner    X30=back-outer  frame=[]  restored saved X30',
          'step 5  ip=outer    X30=—          returned to the outer caller'
        ];
        stack.textContent = frames[Math.min(step, 5)];
      } else {
        const frames = [
          'step 0  ip=outer    X30=—',
          'step 1  ip=inner    X30=back-outer',
          'step 2  ip=inner    X30=back-outer  X30 was not saved',
          'step 3  ip=nested   X30=back-inner  the nested call wrote a new return address',
          'step 4  ip=wrong    X30=back-inner  the outer return used the nested address'
        ];
        stack.textContent = frames[Math.min(step, 4)];
      }
    }
    const row = h('div', { class: 'remal-row' });
    V.select(row, 'Machine', [['x86-64', 'x86-64'], ['arm64', 'arm64']], v => { machine = v; step = 0; captured.hidden = true; setResult(out, 'Step the model. On arm64 you can skip saving X30.'); draw(); }, 'x86-64');
    V.select(row, 'Save X30 before the nested call', [['yes', 'save X30'], ['no', 'do not save X30']], v => { saveX30 = v === 'yes'; step = 0; captured.hidden = true; draw(); }, 'yes');
    const buttons = h('div', { class: 'remal-row' });
    V.button(buttons, 'Step', () => {
      const last = machine === 'x86-64' ? 3 : (saveX30 ? 5 : 4);
      step = Math.min(last, step + 1);
      draw();
      if (step < last) { setResult(out, 'Stepped. Keep going until the return.'); return; }
      captured.hidden = false;
      if (machine === 'x86-64') {
        setResult(out, 'The x86-64 model pushed the return address on the call and popped it on the return.', true);
        captured.textContent = 'Model: call pushed the return address; ret popped it.';
      } else if (saveX30) {
        setResult(out, 'The nested call wrote X30. The saved copy restored the outer return.', true);
        captured.textContent = 'Model: nested call saved X30, then restored it.';
      } else {
        setResult(out, 'The nested call overwrote X30. The return went to the wrong place.', true);
        captured.textContent = 'Model: without a save, the nested call replaced X30 and the outer return missed its caller.';
      }
    }, true);
    V.button(buttons, 'Start again', () => { step = 0; captured.hidden = true; setResult(out, 'Step the model. On arm64 you can skip saving X30.'); draw(); });
    root.append(modelNote('Simplified model: one nested call. This is not a real compiler listing.'), row, stack, buttons, out, captured);
    draw();
    return root;
  };

  W.remalbranch = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Branch and loop', a.about || 'Set the two numbers and the loop count, then step.');
    let left = 2, right = 4, count = 3, step = 0, mode = 'larger', swap = false;
    const listing = h('pre', { class: 'remal-pre' });
    const out = resultBox('Set the inputs, then step the teaching listing.');
    const captured = h('pre', { class: 'remal-out', hidden: true });
    function largerListing() {
      return swap
        ? 'cmp first, second\njg take_second\nmov result, first\njmp done\ntake_second:\nmov result, second\ndone:'
        : 'cmp first, second\njg take_first\nmov result, second\njmp done\ntake_first:\nmov result, first\ndone:';
    }
    function loopListing() {
      return 'counter = 0\ntotal = start\ntest:\ncmp counter, count\njge done\nadd total, counter\nadd counter, 1\njmp test\ndone:';
    }
    function draw() {
      listing.textContent = (mode === 'larger' ? largerListing() : loopListing()) +
        '\n\nfirst=' + left + ' second=' + right + ' count=' + count + ' step=' + step;
    }
    const row = h('div', { class: 'remal-row' });
    V.select(row, 'Listing', [['larger', 'return the larger'], ['loop', 'counted loop']], v => { mode = v; step = 0; captured.hidden = true; draw(); setResult(out, 'Set the inputs, then step the teaching listing.'); }, 'larger');
    const n1 = h('input', { type: 'number', value: '2', 'aria-label': 'First number' });
    const n2 = h('input', { type: 'number', value: '4', 'aria-label': 'Second number' });
    const nc = h('input', { type: 'number', value: '3', min: '0', 'aria-label': 'Loop count' });
    n1.addEventListener('input', () => { left = +n1.value; draw(); });
    n2.addEventListener('input', () => { right = +n2.value; draw(); });
    nc.addEventListener('input', () => { count = +nc.value; draw(); });
    row.append(h('label', {}, [h('span', { text: 'First number' }), n1]));
    row.append(h('label', {}, [h('span', { text: 'Second number' }), n2]));
    row.append(h('label', {}, [h('span', { text: 'Loop count' }), nc]));
    V.select(row, 'Branch sense', [['keep', 'as written'], ['swap', 'swap the branch']], v => { swap = v === 'swap'; step = 0; captured.hidden = true; draw(); }, 'keep');
    const buttons = h('div', { class: 'remal-row' });
    V.button(buttons, 'Step', () => {
      step += 1;
      draw();
      if (mode === 'larger') {
        if (step < 3) { setResult(out, 'The compare has not finished choosing a path yet.'); return; }
        const greaterFirst = left > right;
        const takeFirst = swap ? !greaterFirst : greaterFirst;
        const result = takeFirst ? left : right;
        const expect = Math.max(left, right);
        captured.hidden = false;
        captured.textContent = 'Teaching listing returned ' + result + '.';
        setResult(out, result === expect
          ? 'The listing returned the greater input.'
          : 'The listing returned the smaller input. The branch chose the other path.', result === expect);
      } else {
        if (count === 0) {
          captured.hidden = false;
          captured.textContent = 'Teaching listing: count 0 skipped the body. The total stayed at the start value.';
          setResult(out, 'A count of 0 skips the body.', true);
          return;
        }
        if (step < count + 2) { setResult(out, 'The loop body is still running.'); return; }
        let total = 0;
        for (let i = 0; i < count; i++) total += i;
        captured.hidden = false;
        captured.textContent = 'Teaching listing ran the body ' + count + ' times and added 0 through ' + (count - 1) + '.';
        setResult(out, 'The loop body ran once for each count.', true);
      }
    }, true);
    V.button(buttons, 'Start again', () => { step = 0; captured.hidden = true; setResult(out, 'Set the inputs, then step the teaching listing.'); draw(); });
    root.append(modelNote('Simplified model: the mnemonics are a teaching listing, not the captured objdump output. The captured book listing is in the next section.'), row, listing, buttons, out, captured);
    draw();
    return root;
  };

  const ADD_SRC = [
    'int add(int a, int b) { return a + b; }'
  ];
  const LARGER_SRC = [
    'int larger(int a, int b) {',
    '    if (a > b) return a;',
    '    return b;',
    '}'
  ];
  const ADD_ASM = [
    '    1149:\tf3 0f 1e fa          \tendbr64',
    '    114d:\t55                   \tpush   %rbp',
    '    114e:\t48 89 e5             \tmov    %rsp,%rbp',
    '    1151:\t89 7d fc             \tmov    %edi,-0x4(%rbp)',
    '    1154:\t89 75 f8             \tmov    %esi,-0x8(%rbp)',
    '    1157:\t8b 55 fc             \tmov    -0x4(%rbp),%edx',
    '    115a:\t8b 45 f8             \tmov    -0x8(%rbp),%eax',
    '    115d:\t01 d0                \tadd    %edx,%eax',
    '    115f:\t5d                   \tpop    %rbp',
    '    1160:\tc3                   \tret'
  ];
  const LARGER_ASM = [
    '    1161:\tf3 0f 1e fa          \tendbr64',
    '    1165:\t55                   \tpush   %rbp',
    '    1166:\t48 89 e5             \tmov    %rsp,%rbp',
    '    1169:\t89 7d fc             \tmov    %edi,-0x4(%rbp)',
    '    116c:\t89 75 f8             \tmov    %esi,-0x8(%rbp)',
    '    116f:\t8b 45 fc             \tmov    -0x4(%rbp),%eax',
    '    1172:\t3b 45 f8             \tcmp    -0x8(%rbp),%eax',
    '    1175:\t7e 05                \tjle    117c <larger+0x1b>',
    '    1177:\t8b 45 fc             \tmov    -0x4(%rbp),%eax',
    '    117a:\teb 03                \tjmp    117f <larger+0x1e>',
    '    117c:\t8b 45 f8             \tmov    -0x8(%rbp),%eax',
    '    117f:\t5d                   \tpop    %rbp',
    '    1180:\tc3                   \tret'
  ];

  W.remalmatch = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Match C to assembly', a.about || 'Select a C line, mark the instructions that belong to it, then check.');
    const SRC = ADD_SRC.concat([''], LARGER_SRC);
    const ASM = ADD_ASM.concat(LARGER_ASM);
    let line = 0, marked = {};
    const src = h('div', { class: 'remal-pre' });
    const asm = h('div', { class: 'remal-pre' });
    const out = resultBox('Select a C line, mark instructions, then check.');
    const captured = h('pre', { class: 'remal-out', hidden: true });
    const addLine = 0;
    const ifLine = ADD_SRC.length + 2;
    const returnBLine = ifLine + 1;
    const closeLine = returnBLine + 1;
    function draw() {
      src.replaceChildren(...SRC.map((text, i) => {
        if (!text) return h('div', { text: ' ' });
        const b = h('button', { type: 'button', class: 'remal-line' + (line === i ? ' pick' : ''), text: text });
        b.addEventListener('click', () => { line = i; marked = {}; draw(); setResult(out, 'Mark the instructions that belong to the selected C line, then check.'); captured.hidden = true; });
        return b;
      }));
      asm.replaceChildren(...ASM.map((text, i) => {
        const b = h('button', { type: 'button', class: 'remal-line' + (marked[i] ? ' pick' : ''), text: text });
        b.addEventListener('click', () => { marked[i] = !marked[i]; draw(); });
        return b;
      }));
    }
    const buttons = h('div', { class: 'remal-row' });
    V.button(buttons, 'Check', () => {
      const picked = Object.keys(marked).filter(k => marked[k]).map(i => ASM[i]);
      const markedCompare = picked.some(l => l.indexOf('cmp') !== -1);
      const markedAdd = picked.some(l => /\badd\b/.test(l) && l.indexOf('addl') === -1);
      if (line === addLine && markedCompare) {
        setResult(out, 'The compare belongs to the if, not to the add.', false);
        captured.hidden = true;
        return;
      }
      if (line === ifLine) {
        const ok = markedCompare && picked.some(l => l.indexOf('jle') !== -1) && !markedAdd;
        captured.hidden = ok;
        if (ok) captured.textContent = 'Captured larger listing: cmp at 1172 and jle at 1175 belong to the if.';
        setResult(out, ok ? 'The compare and the branch belong to the if.' : 'Mark the compare and the branch for the if line.', ok);
        return;
      }
      if (line === addLine) {
        const ok = markedAdd && !markedCompare;
        captured.hidden = !ok;
        if (ok) captured.textContent = 'Captured add listing: add at 115d belongs to return a + b.';
        setResult(out, ok ? 'The add instruction belongs to the return line of add.' : 'Mark the add instruction for that C line.', ok);
        return;
      }
      if (line === returnBLine) {
        const ok = picked.length > 0 && picked.every(l => l.indexOf('117c:') !== -1);
        captured.hidden = !ok;
        if (ok) captured.textContent = 'Captured larger listing: mov at 117c loads b for return b.';
        setResult(out, ok ? 'The load at 117c belongs to return b.' : 'Mark the load of b at 117c for return b.', ok);
        return;
      }
      if (line === closeLine) {
        setResult(out, 'The closing brace ends the function. Select a C line that loads or returns a value.', false);
        return;
      }
      setResult(out, 'Select a C line that loads or returns a value, then mark its instructions.', false);
    }, true);
    root.append(
      modelNote('The listing is the captured objdump of the book’s Linux x86-64 build of greet. The full captured listing is among the chapter files.'),
      h('div', { class: 'remal-pair' }, [
        h('div', {}, [h('p', { class: 'remal-note', text: 'C source' }), src]),
        h('div', {}, [h('p', { class: 'remal-note', text: 'Captured listing' }), asm])
      ]),
      buttons, out, captured
    );
    draw();
    return root;
  };

  const LOOP_SRC = 'int loop_total(int start, int count) {\n    int total = start;\n    int i = 0;\n    while (i < count) {\n        total += i;\n        i += 1;\n    }\n    return total;\n}';
  const LOOP_ASM = '0000000000001181 <loop_total>:\n    1181:\tf3 0f 1e fa          \tendbr64\n    1185:\t55                   \tpush   %rbp\n    1186:\t48 89 e5             \tmov    %rsp,%rbp\n    1189:\t89 7d ec             \tmov    %edi,-0x14(%rbp)\n    118c:\t89 75 e8             \tmov    %esi,-0x18(%rbp)\n    118f:\t8b 45 ec             \tmov    -0x14(%rbp),%eax\n    1192:\t89 45 f8             \tmov    %eax,-0x8(%rbp)\n    1195:\tc7 45 fc 00 00 00 00 \tmovl   $0x0,-0x4(%rbp)\n    119c:\teb 0a                \tjmp    11a8 <loop_total+0x27>\n    119e:\t8b 45 fc             \tmov    -0x4(%rbp),%eax\n    11a1:\t01 45 f8             \tadd    %eax,-0x8(%rbp)\n    11a4:\t83 45 fc 01          \taddl   $0x1,-0x4(%rbp)\n    11a8:\t8b 45 fc             \tmov    -0x4(%rbp),%eax\n    11ab:\t3b 45 e8             \tcmp    -0x18(%rbp),%eax\n    11ae:\t7c ee                \tjl     119e <loop_total+0x1d>\n    11b0:\t8b 45 f8             \tmov    -0x8(%rbp),%eax\n    11b3:\t5d                   \tpop    %rbp\n    11b4:\tc3                   \tret';
  const LOOP_DEC = 'FUNCTION loop_total\n\nint loop_total(int start,int count)\n\n{\n  int count_local;\n  int start_local;\n  int total;\n  int i;\n  \n  total = start;\n  for (i = 0; i < count; i = i + 1) {\n    total = total + i;\n  }\n  return total;\n}';
  const LARGER_DEC = 'FUNCTION larger\n\nint larger(int a,int b)\n\n{\n  int b_local;\n  int a_local;\n  \n  if (b < a) {\n    b = a;\n  }\n  return b;\n}';

  W.remalghidra = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Three views in Ghidra', a.about || 'Open the three views. Name the second argument from the decompiled pane, say whether it is the same value as the source argument, and write the decompiled larger comparison.');
    const nameAns = h('input', { type: 'text', 'aria-label': 'Decompiled name of the second argument', spellcheck: 'false' });
    const cond = h('input', { type: 'text', 'aria-label': 'Comparison written in the decompiled larger pane', spellcheck: 'false' });
    const sameVal = h('select', { 'aria-label': 'Source argument and decompiled argument' });
    [['', 'choose'], ['same', 'same value'], ['different', 'different values']].forEach(([v, t]) => sameVal.append(h('option', { value: v, text: t })));
    const out = resultBox('Read the three views, then answer.');
    const captured = h('pre', { class: 'remal-out', hidden: true });
    const buttons = h('div', { class: 'remal-row' });
    V.button(buttons, 'Check', () => {
      const name = nameAns.value.trim();
      let written = cond.value.replace(/\s+/g, '').toLowerCase();
      written = written.replace(/^if\(/, '').replace(/\).*$/, '').replace(/[{};]/g, '');
      if (!name || !written || !sameVal.value) { setResult(out, 'Answer all three questions before checking.', false); return; }
      const nameOk = name === 'count';
      const condOk = written === 'b<a';
      const valOk = sameVal.value === 'same';
      if (nameOk && condOk && valOk) {
        captured.hidden = false;
        captured.textContent = 'This capture kept debug names, so the second argument appears as count. Captured larger uses if (b < a), which is the same test as a > b.';
        setResult(out, 'The decompiled name is the source count. The comparison is the same test, written the other way.', true);
      } else setResult(out, 'Not yet. Name the second argument from the decompiled pane, and write the comparison that pane shows.', false);
    }, true);
    root.append(
      modelNote('Offline route: these three panes hold the shipped source, the captured objdump listing, and the captured Ghidra headless decompile of the Linux x86-64 build of greet. Name the second argument from the decompiled pane.'),
      h('div', { class: 'remal-three' }, [
        h('div', {}, [h('p', { class: 'remal-note', text: 'Source' }), h('pre', { class: 'remal-pre', text: LOOP_SRC })]),
        h('div', {}, [h('p', { class: 'remal-note', text: 'Assembly' }), h('pre', { class: 'remal-pre', text: LOOP_ASM })]),
        h('div', {}, [h('p', { class: 'remal-note', text: 'Decompiled' }), h('pre', { class: 'remal-pre', text: LOOP_DEC })])
      ]),
      h('p', { class: 'remal-note', text: 'Decompiled larger, from the same capture:' }),
      h('pre', { class: 'remal-pre', text: LARGER_DEC }),
      h('div', { class: 'remal-row' }, [
        h('label', {}, [h('span', { text: 'Decompiled name of the second argument' }), nameAns]),
        h('label', {}, [h('span', { text: 'Source argument and decompiled argument' }), sameVal]),
        h('label', {}, [h('span', { text: 'Decompiled larger comparison' }), cond])
      ]),
      buttons, out, captured
    );
    return root;
  };

  W.remalstring = function (args) {
    const a = args || {};
    const files = a.files || {};
    const root = V.card(a.title || 'Why the string disappeared', a.about || 'Search the two builds, then open the source of the changed build.');
    let which = 'greet', query = 'hello from the book', opened = true, answered = false;
    const dump = h('pre', { class: 'remal-pre' });
    const source = h('pre', { class: 'remal-pre', text: a.addoneSource || '' });
    const out = resultBox('Search each build for the greeting. The changed source is on this card.');
    const captured = h('pre', { class: 'remal-out', hidden: true });
    const reason = h('input', { type: 'text', class: 'remal-answer', 'aria-label': 'Why the greeting is missing from the changed build', spellcheck: 'false' });
    function bytesOf(name) { return decodeB64(files[name] || ''); }
    function search() {
      const data = bytesOf(which);
      const q = asciiBytes(query);
      const hit = containsBytes(data, q);
      dump.textContent = which + ': ' + (hit ? 'the search found the bytes' : 'the search did not find those bytes');
    }
    const row = h('div', { class: 'remal-row' });
    V.select(row, 'Build', [['greet', 'plain greet'], ['greet_addone', 'changed greet_addone']], v => { which = v; dump.textContent = 'Press Search to look in this build.'; }, 'greet');
    const q = h('input', { type: 'text', value: query, 'aria-label': 'Search bytes' });
    q.addEventListener('input', () => { query = q.value; });
    row.append(h('label', {}, [h('span', { text: 'Search' }), q]));
    const buttons = h('div', { class: 'remal-row' });
    V.button(buttons, 'Search', search, true);
    V.button(buttons, 'Open changed source', () => { opened = true; source.hidden = false; });
    V.button(buttons, 'Check', () => {
      answered = true;
      const plainHit = containsBytes(bytesOf('greet'), asciiBytes('hello from the book'));
      const changedHit = containsBytes(bytesOf('greet_addone'), asciiBytes('hello from the book'));
      if (!opened) { setResult(out, 'Read the source of the changed build before you decide.', false); return; }
      const said = reason.value.toLowerCase();
      const citesStored = said.indexOf('0x69') !== -1 || said.indexOf('subtract') !== -1 || said.indexOf('stored') !== -1 || said.indexOf('array') !== -1 || said.indexOf('add-one') !== -1 || said.indexOf('add one') !== -1;
      const citesIncrease = (said.indexOf('increas') !== -1 || said.indexOf('plus one') !== -1 || said.indexOf('+ 1') !== -1 || said.indexOf('+1') !== -1)
        && (said.indexOf('byte') !== -1 || said.indexOf('greeting') !== -1);
      const citesMissingPlain = said.indexOf('not in the file') !== -1 || said.indexOf('plain text is not') !== -1 || said.indexOf('plain string') !== -1;
      if ((citesStored || (citesIncrease && citesMissingPlain)) && plainHit && !changedHit) {
        captured.hidden = false;
        captured.textContent = 'The source stores those bytes in a static const array, subtracts 1 from each byte in a loop, and prints the greeting. A missing plain string is explained by those stored bytes and that loop.';
        setResult(out, 'The plain build contains the greeting. The changed build does not. The source stores other bytes.', true);
      } else setResult(out, 'Not yet. Search both builds and read the stored bytes in the changed source.', false);
    });
    dump.textContent = 'Press Search to look in the selected build.';
    root.append(modelNote('The search reads the shipped file bytes. No packer was run. No packed fixture is shipped.'), row, dump, buttons, out, source,
      h('label', {}, [h('span', { text: 'Why the greeting is missing' }), reason]), captured);
    return root;
  };

  function fileMap(args) {
    const files = {};
    Object.keys(args.files || {}).forEach(name => { files[name] = decodeB64(args.files[name]); });
    return files;
  }
  function drawGrid(box, grid) {
    box.replaceChildren(...Object.keys(grid).map(name => h('div', { class: 'remal-file' }, [
      h('span', { text: name }),
      h('span', { class: 'remal-mark', text: grid[name] ? 'match' : 'no match' })
    ])));
  }

  W.remalyara = function (args) {
    const a = args || {};
    const files = fileMap(a);
    const root = V.card(a.title || 'Build a YARA rule', a.about || 'Edit strings and the condition, then run the model matcher.');
    const editor = h('textarea', { class: 'remal-rule', rows: '10', 'aria-label': 'Rule text', spellcheck: 'false' });
    editor.value = a.starter || 'rule lab\n{\n    strings:\n        $a = "hello"\n    condition:\n        $a\n}';
    const cond = h('select', { 'aria-label': 'Condition' });
    [['keep', 'use the condition in the rule'], ['any of them', 'any of them'], ['all of them', 'all of them'], ['2 of them', '2 of them']].forEach(([v, t]) => cond.append(h('option', { value: v, text: t })));
    const grid = h('div', { class: 'remal-grid' });
    const out = resultBox('Run the model matcher on the sample set.');
    const captured = h('pre', { class: 'remal-out', hidden: true, text: a.captured || '' });
    let ran = false;
    function currentRule() {
      let src = editor.value;
      if (cond.value !== 'keep') src = src.replace(/condition:\s*[\s\S]*$/, 'condition:\n        ' + cond.value + '\n}');
      return src;
    }
    const buttons = h('div', { class: 'remal-row' });
    V.button(buttons, 'Add hex string', () => {
      editor.value = editor.value.replace('condition:', '        $hex = { 68 65 6C 6C 6F }\n    condition:');
    });
    V.button(buttons, 'Run model matcher', () => {
      const got = matchRule(currentRule(), files);
      drawGrid(grid, got.grid);
      ran = true;
      setResult(out, 'Model matcher finished. This is not YARA. Compare with the stored scanner results after you have tried a tight rule and a wide rule.');
    }, true);
    V.button(buttons, 'Show stored yara results', () => {
      if (!ran) { setResult(out, 'Run the model matcher before you open the stored scanner results.', false); return; }
      captured.hidden = false;
    });
    root.append(modelNote('The in-page matcher implements the taught subset: text strings, ascii and wide, a hex pattern with ??, and any of them, all of them or 2 of them. It is not YARA. Stored yara results stay hidden until you ask for them after running a rule.'),
      editor, h('label', {}, [h('span', { text: 'Condition' }), cond]), buttons, out, grid, captured);
    return root;
  };

  W.remalversions = function (args) {
    const a = args || {};
    const files = fileMap(a);
    const root = V.card(a.title || 'One rule, several versions', a.about || 'Loosen or tighten the rule, then run it on every version and both clean files.');
    const editor = h('textarea', { class: 'remal-rule', rows: '12', 'aria-label': 'Version rule', spellcheck: 'false' });
    editor.value = a.starter || 'rule versions\n{\n    strings:\n        $plain = "hello from the book"\n    condition:\n        $plain\n}';
    const grid = h('div', { class: 'remal-grid' });
    const out = resultBox('Run the rule. Version A is greet. Version B is greet_utf16.bin. Version C is greet_addone.');
    const captured = h('pre', { class: 'remal-out', hidden: true, text: a.captured || '' });
    let ran = false, lastGrid = null, lastRule = '';
    const buttons = h('div', { class: 'remal-row' });
    V.button(buttons, 'Run model matcher', () => {
      ran = true;
      lastRule = editor.value;
      const got = matchRule(editor.value, files);
      lastGrid = got.grid;
      drawGrid(grid, got.grid);
      setResult(out, 'Read the grid, then report each row.');
    }, true);
    const report = h('div', { class: 'remal-row' });
    const reports = {};
    ['greet', 'greet_utf16.bin', 'greet_addone', 'hello-only.txt', 'notes.txt'].forEach(name => {
      const sel = h('select', { 'aria-label': 'Report for ' + name });
      [['', 'choose'], ['match', 'match'], ['no match', 'no match']].forEach(([v, t]) => sel.append(h('option', { value: v, text: t })));
      reports[name] = sel;
      report.append(h('label', {}, [h('span', { text: name }), sel]));
    });
    V.button(buttons, 'Check', () => {
      if (!ran || !lastGrid) { setResult(out, 'Run the model matcher before you check.', false); return; }
      const good = lastGrid.greet && lastGrid['greet_utf16.bin'] && lastGrid.greet_addone && !lastGrid['hello-only.txt'] && !lastGrid['notes.txt'];
      const reported = Object.keys(reports).every(name => reports[name].value === (lastGrid[name] ? 'match' : 'no match'));
      if (good && reported) {
        setResult(out, 'The report matches the grid. The rule matches A, B and C, and neither clean file.', true);
      } else setResult(out, 'Not yet. Reach a rule that matches A, B and C and neither clean file, then report each row of that grid.', false);
    });
    V.button(buttons, 'Show stored yara results', () => {
      if (!ran) { setResult(out, 'Run the model matcher before you open the stored scanner results.', false); return; }
      captured.hidden = false;
    });
    root.append(modelNote('Three versions and two clean files. The in-page matcher is a model, not YARA. Version B is the UTF-16LE file, not a clang wchar_t build.'),
      editor, buttons, out, grid, report, captured);
    return root;
  };

  W.remalfiles = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Download the book samples', a.about || 'Each file is a book sample. A compile of your own will have a different hash.');
    const list = h('div', { class: 'remal-files' });
    (a.files || []).forEach(file => {
      const bytes = decodeB64(file.b64);
      const row = h('div', { class: 'remal-dl' });
      row.append(h('span', { text: file.name + '  SHA-256 ' + file.sha256 }));
      V.button(row, 'Download ' + file.name, () => { offerFile(file.name, bytes); }, true);
      V.button(row, 'Copy ' + file.name + ' as base64', () => {
        if (K && K.copyText) K.copyText(file.b64);
        if (K && K.toast) K.toast('Copied. Decode the base64 to recover ' + file.name);
      });
      list.append(row);
    });
    root.append(modelNote('These downloads are the book samples. The compiled programs are Linux x86-64 ELF builds. They are not a Mac build. A sample you compile yourself will have a different hash.'), list);
    return root;
  };

  W.remalmatch.filesNote = ADD_SRC;
})();
