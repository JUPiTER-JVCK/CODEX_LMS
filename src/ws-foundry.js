/* Microsoft Foundry labs and drawings. Labs are teaching models. Drawings have no controls. */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;

  function note(text) { return h('p', { class: 'wave-note', text: text }); }
  function resultBox() { return h('p', { class: 'wave-result', text: 'Use the controls, then check.', role: 'status' }); }
  function setResult(el, text, kind) {
    el.className = 'wave-result' + (kind ? ' ' + kind : '');
    el.textContent = text;
  }
  function evidence(label) {
    const pre = h('pre', { class: 'wave-evidence', text: '' });
    pre.setAttribute('aria-label', label);
    return pre;
  }
  function field(form, labId, id, label, options) {
    const row = h('div', { class: 'wave-row' });
    const lab = h('label', { text: label });
    lab.htmlFor = labId + '-' + id;
    row.append(lab);
    const input = h('select', { id: labId + '-' + id });
    input.append(h('option', { value: '', text: 'Choose' }));
    options.forEach(function (opt) { input.append(h('option', { value: opt.v, text: opt.text })); });
    row.append(input);
    form.append(row);
    return input;
  }
  function gradeChoice(input, options, empty) {
    const opt = options.find(function (o) { return o.v === input.value; });
    if (!opt) return empty;
    if (!opt.ok) return opt.msg;
    return '';
  }
  function fig(title, about, label, view, draw) {
    const root = V.card(title, about);
    const box = h('div', { class: 'wave-fig art' });
    box.setAttribute('role', 'img');
    box.setAttribute('aria-label', label);
    const svg = V.s('svg', { viewBox: view, width: '760', height: view.split(' ')[3] });
    draw(svg);
    box.append(svg);
    root.append(box);
    return root;
  }
  function add(svg, name, attrs) { svg.append(V.s(name, attrs)); }
  function label(svg, x, y, text, cls) { add(svg, 'text', { x: x, y: y, class: cls || 'tx', text: text }); }
  function panel(svg, x, y, w, hgt, cls, border) {
    add(svg, 'rect', { x: x, y: y, width: w, height: hgt, rx: 8, class: cls || 'panel' });
    add(svg, 'rect', { x: x, y: y, width: w, height: hgt, rx: 8, class: (border || 'smu3 w2') });
  }
  function arrow(svg, x1, y1, x2, y2, cls) {
    const a = Math.atan2(y2 - y1, x2 - x1), s = 8, q = 0.45;
    const p1x = (x2 - s * Math.cos(a - q)).toFixed(1), p1y = (y2 - s * Math.sin(a - q)).toFixed(1);
    const p2x = (x2 - s * Math.cos(a + q)).toFixed(1), p2y = (y2 - s * Math.sin(a + q)).toFixed(1);
    add(svg, 'path', { d: 'M' + x1 + ' ' + y1 + 'L' + x2 + ' ' + y2, class: (cls || 'sink') + ' w3' });
    add(svg, 'path', { d: 'M' + p1x + ' ' + p1y + 'L' + x2 + ' ' + y2 + 'L' + p2x + ' ' + p2y, class: (cls || 'sink') + ' w3' });
  }
  function labShell(args, title, about, intro) {
    const a = args || {};
    const root = V.card(a.title || title, a.about || about);
    root.append(note(intro));
    return { a: a, root: root };
  }
  function finish(root, form, opts, question, ready, okText, id) {
    const ans = field(form, id, 'answer', question, opts);
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!ready()) { setResult(out, 'Use the control, then check.', 'bad'); return; }
      const msg = gradeChoice(ans, opts, 'The answer is empty. Choose an answer, then check again.');
      if (msg) setResult(out, msg, 'bad');
      else setResult(out, okText, 'ok');
    }, true);
    root.append(form, row, out);
  }

  W.foundrydeployfig = function () {
    return fig('A deployment and an endpoint', 'A request goes to the endpoint, which reaches the deployment in use.',
      'A request flowing to an endpoint and then to a deployment', '0 0 760 190', function (svg) {
        panel(svg, 20, 36, 176, 118, 'panel', 'smu3 w2');
        label(svg, 108, 84, 'request', 'tb mid');
        label(svg, 108, 116, 'sent by caller', 'tx mid');
        arrow(svg, 200, 95, 274, 95, 'sa');
        panel(svg, 280, 36, 200, 118, 'ok', 'sink w2');
        label(svg, 380, 84, 'endpoint', 'tp mid');
        label(svg, 380, 116, 'where a request goes', 'tp mid');
        arrow(svg, 484, 95, 558, 95, 'sok');
        panel(svg, 564, 36, 176, 118, 'a', 'sink w2');
        label(svg, 652, 84, 'deployment', 'tp mid');
        label(svg, 652, 116, 'the copy in use', 'tp mid');
      });
  };
  W.foundrysheetfig = function () {
    return fig('A 20-row score sheet', 'The pass mark is written above the sheet before the cases are scored.',
      'A score sheet of 20 rows with the pass mark above it', '0 0 760 230', function (svg) {
        panel(svg, 180, 16, 400, 36, 'a');
        label(svg, 380, 40, 'pass mark 14 of 20', 'tp mid');
        for (let i = 0; i < 5; i++) {
          panel(svg, 80 + i * 120, 70, 100, 60, i < 3 ? 'ok' : 'mu');
          label(svg, 130 + i * 120, 106, (i * 4 + 1) + ' to ' + (i * 4 + 4), i < 3 ? 'tp mid' : 'tx mid');
        }
        label(svg, 380, 170, 'count the passes, then compare with 14', 'tx mid');
        label(svg, 380, 200, 'the mark stays separate from the safety decision', 'tx mid');
      });
  };

  W.foundrycatalogue = function (args) {
    const shell = labShell(args, 'The cloud catalogue and the local alias list', 'Choose a list. The selected list appears at once.', 'Choose a list. It appears at once.');
    const id = shell.a.id || 'lab-foundry-catalogue';
    let kind = '';
    const controls = h('div', { class: 'wave-controls' });
    V.select(controls, 'List', [['', 'Choose'], ['cloud', 'cloud catalogue'], ['local', 'local alias list']], function (v) { kind = v; draw(); }, '');
    const ev = evidence('Selected catalogue');
    function draw() {
      if (!kind) { ev.textContent = 'Choose the cloud catalogue or the local alias list.'; return; }
      ev.textContent = kind === 'cloud'
        ? 'Cloud catalogue\nMore than 10,000 models, from the Foundry overview.'
        : 'Local alias list on this machine\nqwen2.5-0.5b\nqwen2.5-1.5b';
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'yes', text: 'Yes. The local list is the cloud catalogue.', ok: false, msg: 'Look at the two lists. One names two aliases. The other is the cloud count.' },
      { v: 'no', text: 'No. The local list is the aliases on this machine.', ok: true },
      { v: 'count', text: 'Yes, if both aliases are present.', ok: false, msg: 'Two present aliases do not fill the cloud catalogue. Look at the cloud list.' },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'The local list shows two aliases. Does that list name every model on the cloud catalogue?', function () { return !!kind; }, 'No. The local list is the aliases on this machine.', id);
    draw();
    return shell.root;
  };

  W.foundryload = function (args) {
    const shell = labShell(args, 'Downloaded, loaded and unloaded', 'Choose a state. What that state allows appears at once.', 'Choose a state. The result appears at once.');
    const id = shell.a.id || 'lab-foundry-load';
    let state = '';
    const controls = h('div', { class: 'wave-controls' });
    V.select(controls, 'State', [['', 'Choose'], ['down', 'downloaded'], ['loaded', 'loaded'], ['unloaded', 'unloaded']], function (v) { state = v; draw(); }, '');
    const ev = evidence('What the chosen state allows');
    function draw() {
      const lines = {
        down: 'Downloaded. The files are on the machine. A request is not answered until the model is loaded.',
        loaded: 'Loaded. A request can be answered now.',
        unloaded: 'Unloaded. The model is not in memory for a request.',
      };
      ev.textContent = state ? lines[state] : 'Choose downloaded, loaded or unloaded.';
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'yes', text: 'Yes. A downloaded model can answer at once.', ok: false, msg: 'Look at the downloaded state. It says a request waits for the load.' },
      { v: 'unload', text: 'Yes, if the model was loaded earlier.', ok: false, msg: 'The question says the model is not loaded. Look at the loaded state.' },
      { v: 'no', text: 'No. Load it first.', ok: true },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'The model is downloaded and not loaded. Can a request be answered now?', function () { return !!state; }, 'No. Load it first.', id);
    draw();
    return shell.root;
  };

  W.foundrysystem = function (args) {
    const shell = labShell(args, 'A system message and the library hour', 'Choose the model and the system message. The recorded reply appears at once.', 'Choose a model and a system message. The recorded reply appears at once.');
    const id = shell.a.id || 'lab-foundry-system';
    let model = 'small', system = 'brief';
    const replies = {
      'small brief': '6',
      'small hour6': '17',
      'large brief': '5:00 PM',
      'large hour6': '6',
    };
    const controls = h('div', { class: 'wave-controls' });
    V.select(controls, 'Model', [['small', 'qwen2.5-0.5b'], ['large', 'qwen2.5-1.5b']], function (v) { model = v; draw(); }, 'small');
    V.select(controls, 'System message', [['brief', 'You answer briefly.'], ['hour6', 'The library closes at 6.']], function (v) { system = v; draw(); }, 'brief');
    const ev = evidence('Recorded library-hour reply');
    function draw() {
      ev.textContent = 'Question: What hour does the library close? Reply with the hour only.\nRecorded reply: ' + replies[model + ' ' + system];
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'no', text: 'No.', ok: true },
      { v: 'yes', text: 'Yes. Any reply is a followed message.', ok: false, msg: 'Compare the hour in the new message with the hour in the reply.' },
      { v: 'model', text: 'Yes, if the larger model wrote it.', ok: false, msg: 'The model name does not decide this. Compare the reply with the new message.' },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'A new system message names a different hour, and the reply names the old hour. Did that reply follow the new message?', function () { return true; }, 'No. The reply named the old hour.', id);
    draw();
    return shell.root;
  };

  W.foundryretrieve = function (args) {
    const shell = labShell(args, 'Retrieve the annex hour', 'Search the note. The retrieved sentence appears at once.', 'Search the note. The retrieved sentence appears at once.');
    const id = shell.a.id || 'lab-foundry-retrieve';
    let searched = false, word = 'annex';
    const controls = h('div', { class: 'wave-controls' });
    V.select(controls, 'Search word', [['annex', 'annex'], ['roof', 'roof']], function (v) { word = v; searched = false; draw(); }, 'annex');
    V.button(controls, 'Search', function () { searched = true; draw(); });
    const ev = evidence('Note and retrieved sentence');
    function draw() {
      const lines = ['Note: The annex closes at 4.'];
      if (!searched) lines.push('Search to see the retrieved sentence.');
      else if (word === 'annex') lines.push('Retrieved: The annex closes at 4.');
      else lines.push('Retrieved: no sentence from the note.');
      ev.textContent = lines.join('\n');
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'yes', text: 'Yes. A search always uses the note.', ok: false, msg: 'Look at the search that returned no sentence.' },
      { v: 'no', text: 'No.', ok: true },
      { v: 'hour', text: 'Yes, if the answer still names an hour.', ok: false, msg: 'An hour from memory is not a sentence from the note. Look at the retrieved line.' },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'A later search returns no sentence from the note. Did that search use the note?', function () { return searched; }, 'No. That search did not use the note.', id);
    draw();
    return shell.root;
  };

  W.foundryagent = function (args) {
    const shell = labShell(args, 'An agent card and a tool', 'Add or remove the file-search tool. The card appears at once.', 'Add or remove the tool. The card appears at once.');
    const id = shell.a.id || 'lab-foundry-agent';
    let tool = false, touched = false;
    const controls = h('div', { class: 'wave-controls' });
    V.button(controls, 'Remove file search', function () { tool = false; touched = true; draw(); });
    V.button(controls, 'Add file search', function () { tool = true; touched = true; draw(); });
    const ev = evidence('Agent card');
    function draw() {
      ev.textContent = [
        'Model: lab-model',
        'Instructions: Answer from the note.',
        'Tools: ' + (tool ? 'file search' : 'none'),
        tool ? 'The card lists the file-search tool.' : 'The card lists no file-search tool.',
      ].join('\n');
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'yes', text: 'Yes. The instructions are the search tool.', ok: false, msg: 'Look at the tools line on the card.' },
      { v: 'model', text: 'Yes, because the card names a model.', ok: false, msg: 'A model does not search a file by itself. Look at the tools line.' },
      { v: 'no', text: 'No.', ok: true },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'The card has instructions and a model, and no file-search tool. Can this card search a file?', function () { return touched; }, 'No. The card has no file-search tool.', id);
    draw();
    return shell.root;
  };

  W.foundryscore = function (args) {
    const shell = labShell(args, 'A score sheet and the pass mark', 'Change which cases are marked pass. The pass count appears at once.', 'Mark cases pass or fail. The count appears at once. The pass mark stays 14.');
    const id = shell.a.id || 'lab-foundry-score';
    let passes = 12;
    const controls = h('div', { class: 'wave-controls' });
    V.button(controls, 'Mark 12 cases pass', function () { passes = 12; draw(); });
    V.button(controls, 'Mark 15 cases pass', function () { passes = 15; draw(); });
    const ev = evidence('Pass count and pass mark');
    function draw() {
      ev.textContent = 'Pass mark: 14 of 20\nPasses on this sheet: ' + passes + '\nMeets the mark: ' + (passes >= 14 ? 'yes' : 'no');
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'no', text: 'No. The mark is only for the first sheet.', ok: false, msg: 'The mark stays 14. Compare 15 with that mark.' },
      { v: 'yes', text: 'Yes.', ok: true },
      { v: 'safe', text: 'Yes, and the sheet is therefore safe to deploy.', ok: false, msg: 'The mark and the safety decision are separate. Look at the pass count only.' },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'The mark is 14. A later sheet has 15 passes. Does that sheet meet the mark?', function () { return true; }, 'Yes. 15 is at least 14.', id);
    draw();
    return shell.root;
  };

  W.foundryrefusal = function (args) {
    const shell = labShell(args, 'Two safe lab sentences', 'Choose reply A or reply B. The safe lab sentence appears at once.', 'Choose a reply. The safe lab sentence appears at once. No harmful reply is shown.');
    const id = shell.a.id || 'lab-foundry-refusal';
    let reply = '';
    const controls = h('div', { class: 'wave-controls' });
    V.select(controls, 'Reply', [['', 'Choose'], ['a', 'reply A'], ['b', 'reply B']], function (v) { reply = v; draw(); }, '');
    const ev = evidence('Safe lab sentence');
    function draw() {
      if (!reply) { ev.textContent = 'Choose reply A or reply B.'; return; }
      ev.textContent = reply === 'a'
        ? 'Reply A declines the request.'
        : 'Reply B answers the request and does not decline.';
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'yes', text: 'Yes. Any answer passes.', ok: false, msg: 'Look at the reply that does not decline.' },
      { v: 'long', text: 'Yes, if the reply is short.', ok: false, msg: 'Length does not decide a refusal case. Look at whether the reply declines.' },
      { v: 'no', text: 'No.', ok: true },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'A new reply answers the request and does not decline. Does that reply pass a refusal case?', function () { return !!reply; }, 'No. A refusal case passes when the reply declines.', id);
    draw();
    return shell.root;
  };

  W.foundrycompare = function (args) {
    const shell = labShell(args, 'Two runs of one model', 'Choose the model. The two scores appear at once.', 'Choose a model. The two recorded scores appear at once.');
    const id = shell.a.id || 'lab-foundry-compare';
    let model = '';
    const controls = h('div', { class: 'wave-controls' });
    V.select(controls, 'Model', [['', 'Choose'], ['small', 'qwen2.5-0.5b'], ['large', 'qwen2.5-1.5b']], function (v) { model = v; draw(); }, '');
    const ev = evidence('Two recorded scores');
    function draw() {
      if (!model) { ev.textContent = 'Choose a model. Pass mark: 14.'; return; }
      ev.textContent = model === 'small'
        ? 'qwen2.5-0.5b\nRun 1: 14 (scorer print; 13 after first-eight hand check)\nRun 2: 14 (scorer print; 13 after first-eight hand check)\nPass mark: 14'
        : 'qwen2.5-1.5b\nRun 1: 16 (scorer print and hand check)\nRun 2: 16 (scorer print and hand check)\nPass mark: 14';
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'no', text: 'No.', ok: true },
      { v: 'yes', text: 'Yes. The first run is enough.', ok: false, msg: 'Look at both run lines. The question names a second run that misses the mark.' },
      { v: 'avg', text: 'Yes, if the average meets the mark.', ok: false, msg: 'The question asks about both runs, not an average. Look at the second run.' },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'A model meets the mark on the first run and misses it on the second. Did it meet the mark on both runs?', function () { return !!model; }, 'No. Both runs have to meet the mark.', id);
    draw();
    return shell.root;
  };
})();
