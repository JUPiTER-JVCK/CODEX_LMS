/* Docker in Depth labs and diagrams. Each lab owns its controls. Teaching models, not a daemon. */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;

  function norm(s) {
    return String(s || '').trim().toLowerCase().replace(/,/g, '').replace(/\s+/g, ' ');
  }
  function note(text) {
    return h('p', { class: 'dock-note', text: text });
  }
  function resultBox() {
    const out = h('p', { class: 'dock-result', text: 'Use the controls, then check.', role: 'status' });
    return out;
  }
  function setResult(el, text, kind) {
    el.className = 'dock-result' + (kind ? ' ' + kind : '');
    el.textContent = text;
  }
  function evidence(label) {
    const pre = h('pre', { class: 'dock-evidence', text: '' });
    pre.setAttribute('aria-label', label);
    return pre;
  }
  function button(parent, label, onClick, primary) {
    return V.button(parent, label, onClick, primary);
  }
  function field(form, labId, id, label, kind, options) {
    const row = h('div', { class: 'dock-row' });
    const lab = h('label', { text: label });
    lab.htmlFor = labId + '-' + id;
    row.append(lab);
    let input;
    if (kind === 'choice') {
      input = h('select', { id: labId + '-' + id });
      input.append(h('option', { value: '', text: 'Choose' }));
      options.forEach(function (opt) { input.append(h('option', { value: opt.v, text: opt.text })); });
    } else {
      input = h('input', { id: labId + '-' + id, type: 'text' });
      input.setAttribute('autocomplete', 'off');
    }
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
  function gradeText(input, accept, miss, wrong) {
    const got = norm(input.value);
    if (!got) return miss.replace('Look', 'The box is empty. Look');
    if (accept.some(function (a) { return norm(a) === got; })) return '';
    const hit = (wrong || []).find(function (w) { return w.match.some(function (m) { return norm(m) === got; }); });
    return hit ? hit.msg : miss;
  }

  W.dockdigest = function (args) {
    const a = args || {};
    const id = a.id || 'lab-dock-digest';
    const root = V.card(a.title || 'Name, tag and digest', a.about || 'Pull by tag or by digest, then move the tag. The short labels are not real manifest hashes.');
    root.append(note('Simplified model. D1 and D2 stand in for digests so the two pulls stay readable. A real digest hashes the manifest.'));
    let host = 'arm64', image = 'hello:1', how = 'tag', moved = false, pulled = false;
    let sawDigest = false;
    const controls = h('div', { class: 'dock-controls' });
    V.select(controls, 'Host', [['arm64', 'arm64'], ['amd64', 'amd64']], function (v) { host = v; pulled = false; draw(); }, 'arm64');
    V.select(controls, 'Image', [['hello:1', 'hello:1'], ['legacy:1', 'legacy:1']], function (v) { image = v; pulled = false; draw(); }, 'hello:1');
    V.select(controls, 'Pull by', [['tag', 'tag'], ['digest', 'digest recorded before any move']], function (v) { how = v; pulled = false; draw(); }, 'tag');
    button(controls, 'Pull', function () { pulled = true; draw(); });
    button(controls, 'The publisher moved the tag', function () { moved = true; pulled = false; draw(); });
    const ev = evidence('Asked and got');
    function digestNow() {
      if (image === 'legacy:1') return 'D-legacy';
      if (how === 'digest') return 'D1';
      return moved ? 'D2' : 'D1';
    }
    function draw() {
      const asked = how === 'tag' ? image : (image.split(':')[0] + '@' + (image === 'hello:1' ? 'D1' : 'D-legacy'));
      const got = !pulled ? 'Press Pull.' : digestNow();
      if (pulled && how === 'digest' && image === 'hello:1' && moved && got === 'D1') sawDigest = true;
      const lines = [
        'Host: ' + host,
        'Asked: ' + asked,
        'Got: ' + got,
      ];
      if (moved && image === 'hello:1' && how === 'tag') lines.push('Warning: the publisher moved hello:1. A pull by tag no longer gets the digest from before the move.');
      if (pulled && how === 'digest' && image === 'hello:1' && moved) lines.push('A pull by the earlier digest still gets D1.');
      if (pulled && image === 'legacy:1' && host === 'arm64') lines.push('needs emulation. The command is a script. The pull did not fail.');
      if (pulled && image === 'legacy:1' && host === 'amd64') lines.push('runs natively on this amd64 host.');
      if (pulled && image === 'hello:1') lines.push('hello:1 has a variant for ' + host + '.');
      ev.textContent = lines.join('\n');
    }
    const pullOpts = [
      { v: 'tag', text: 'Pull hello:1 again, because the name is unchanged', ok: false, msg: 'A tag can move. Use the digest from before the move.' },
      { v: 'digest', text: 'Pull the earlier digest', ok: true },
      { v: 'latest', text: 'Pull latest, which is a second moving name', ok: false, msg: 'latest is another tag. It can move as well.' },
    ];
    const whyOpts = [
      { v: 'label', text: 'The digest column is only a label', ok: false, msg: 'The digest names the bytes. The tag does not.' },
      { v: 'deleted', text: 'The warning means the image was deleted', ok: false, msg: 'The moved-tag warning says the bytes behind the tag changed.' },
      { v: 'moves', text: 'A tag can move', ok: true },
    ];
    const legOpts = [
      { v: 'script', text: 'A script runs natively on any host', ok: false, msg: 'The interpreter inside an amd64 image is amd64.' },
      { v: 'emu', text: 'It needs emulation', ok: true },
      { v: 'fail', text: 'The pull fails, so there is nothing to run', ok: false, msg: 'The lab marks needs emulation. It does not mark the pull as failed.' },
    ];
    const form = h('div', { class: 'dock-form' });
    const pullIn = field(form, id, 'what-to-pull', 'What to pull after the move', 'choice', pullOpts);
    const whyIn = field(form, id, 'why-the-tag', 'Why the tag is not enough', 'choice', whyOpts);
    const legIn = field(form, id, 'legacy-on-arm64', 'legacy:1 on arm64', 'choice', legOpts);
    const out = resultBox();
    const row = h('div', { class: 'dock-row' });
    button(row, 'Check', function () {
      if (!moved) { setResult(out, 'Move the tag, then pull hello:1 again and read the warning.', 'bad'); return; }
      if (!sawDigest) { setResult(out, 'Pull hello by the digest recorded before the move, and read what that pull got.', 'bad'); return; }
      if (!pulled || image !== 'legacy:1' || host !== 'arm64') { setResult(out, 'Set the host to arm64, choose legacy:1, and pull. Then read the platform line.', 'bad'); return; }
      const msgs = [
        gradeChoice(pullIn, pullOpts, 'What to pull is empty. Choose an answer, then check again.'),
        gradeChoice(whyIn, whyOpts, 'Why the tag is not enough is empty. Choose an answer, then check again.'),
        gradeChoice(legIn, legOpts, 'legacy:1 on arm64 is empty. Choose an answer, then check again.'),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'The tag moved. The earlier digest is the pull that keeps the bytes. legacy:1 needs emulation on arm64.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.dockorder = function (args) {
    const a = args || {};
    const id = a.id || 'lab-dock-order';
    const root = V.card(a.title || 'Dockerfile order, context and base', a.about || 'Select a line, then Move up or Move down. Teaching units are not megabytes.');
    root.append(note('Simplified model. Context starts at 40 units. Those 40 include .git, which is 30, and .env, which is 1 and is a secret. These units are not megabytes.'));
    let lines = [
      'FROM python:3.13',
      'COPY . .',
      'RUN pip install -r requirements.txt',
      'COPY requirements.txt .',
      'CMD python app.py',
    ];
    let pick = 0, base = 'full', ignoreGit = false, ignoreEnv = false, compiled = false;
    function fromLine() {
      return {
        full: 'FROM python:3.13',
        slim: 'FROM python:3.13-slim',
        alpine: 'FROM python:3.13-alpine',
        distroless: 'FROM gcr.io/distroless/python3-debian13',
      }[base];
    }
    const controls = h('div', { class: 'dock-controls' });
    const cards = h('div', { class: 'dock-cards' });
    V.select(controls, 'Base', [['full', 'full'], ['slim', 'slim'], ['alpine', 'Alpine'], ['distroless', 'distroless']], function (v) {
      base = v;
      const at = lines.findIndex(function (line) { return line.indexOf('FROM ') === 0; });
      if (at >= 0) lines[at] = fromLine();
      draw();
    }, 'full');
    V.select(controls, 'Start command', [['shell', 'shell form'], ['exec', 'exec form']], function (v) {
      lines[lines.length - 1] = v === 'exec' ? 'CMD ["python", "app.py"]' : 'CMD python app.py';
      draw();
    }, 'shell');
    V.check(controls, 'Ignore .git', false, function (on) { ignoreGit = on; draw(); });
    V.check(controls, 'Ignore .env', false, function (on) { ignoreEnv = on; draw(); });
    V.check(controls, 'A dependency must be compiled', false, function (on) { compiled = on; draw(); });
    button(controls, 'Move up', function () {
      if (pick > 0) { const t = lines[pick - 1]; lines[pick - 1] = lines[pick]; lines[pick] = t; pick -= 1; }
      draw();
    });
    button(controls, 'Move down', function () {
      if (pick < lines.length - 1) { const t = lines[pick + 1]; lines[pick + 1] = lines[pick]; lines[pick] = t; pick += 1; }
      draw();
    });
    const ev = evidence('Dockerfile, context and base');
    function added() {
      return { full: 30, slim: 10, alpine: 4, distroless: 2 }[base];
    }
    function trade() {
      if (base === 'full') return compiled ? 'Full already has compilers. A compiled dependency can use them.' : 'Full adds compilers and a second distro Python.';
      if (base === 'slim') return compiled ? 'Slim may need a compiler in a build stage for a compiled dependency.' : 'Slim is smaller and may need a compiler in a build stage.';
      if (base === 'alpine') return compiled ? 'Alpine uses musl. A compiled dependency may find no musl wheel, and a compiler may be needed.' : 'Alpine is small and uses musl.';
      return compiled ? 'Distroless has no compiler. A compiled dependency needs a build stage.' : 'Distroless has no shell. The start command must be exec form.';
    }
    function execForm() {
      return lines[lines.length - 1].indexOf('CMD [') === 0;
    }
    function draw() {
      cards.textContent = '';
      lines.forEach(function (line, i) {
        const b = h('button', { type: 'button', class: 'dock-card' + (i === pick ? ' on' : ''), text: (i + 1) + '. ' + line });
        b.setAttribute('aria-pressed', String(i === pick));
        b.addEventListener('click', function () { pick = i; draw(); });
        cards.append(b);
      });
      const lockAt = lines.indexOf('COPY requirements.txt .');
      const srcAt = lines.indexOf('COPY . .');
      const order = lockAt >= 0 && srcAt >= 0 && lockAt < srcAt ? 'lock file before the source' : 'source copied before the lock file';
      const secret = ignoreEnv ? 'no secret mark' : 'secret mark: .env is in the context';
      const start = lines[lines.length - 1];
      const rejected = base === 'distroless' && !execForm() ? '\nStart rejected: distroless has no shell.' : '';
      const parts = ['app files'];
      if (!ignoreGit) parts.push('.git');
      if (!ignoreEnv) parts.push('.env');
      ev.textContent = lines.join('\n') + '\nOrder: ' + order + '\nContext still sent: ' + parts.join(', ') + '. The note names the units. The listing does not add them.\n' + secret + '\nBase adds ' + added() + '. ' + trade() + '\nStart command: ' + start + rejected;
    }
    const form = h('div', { class: 'dock-form' });
    const startOpts = [
      { v: 'shell', text: 'Shell form', ok: false, msg: 'That box is the start command. Look at the start-command line. The careful start is exec form.' },
      { v: 'exec', text: 'Exec form', ok: true },
      { v: 'cmd', text: 'CMD python app.py', ok: false, msg: 'That box is the start command. Look at the start-command line. The careful start is exec form.' },
    ];
    const baseIn = field(form, id, 'base', 'Base', 'text');
    const ignIn = field(form, id, 'ignore-path', 'Ignore path', 'text');
    const startIn = field(form, id, 'start-command', 'Start command', 'choice', startOpts);
    const sizeIn = field(form, id, 'context-size', 'Context size', 'text');
    const out = resultBox();
    const row = h('div', { class: 'dock-row' });
    button(row, 'Check', function () {
      const fromAt = lines.findIndex(function (line) { return line.indexOf('FROM ') === 0; });
      const lockAt = lines.indexOf('COPY requirements.txt .');
      const pipAt = lines.indexOf('RUN pip install -r requirements.txt');
      const srcAt = lines.indexOf('COPY . .');
      const cmdAt = lines.length - 1;
      if (fromAt !== 0) { setResult(out, 'FROM is not the first line. The base has to be chosen before anything else is copied.', 'bad'); return; }
      if (lines[fromAt] !== fromLine()) { setResult(out, 'The FROM line does not match the chosen base. Look at the first line of the listing.', 'bad'); return; }
      if (pipAt < lockAt) { setResult(out, 'The install runs before its file exists. Copy requirements.txt before RUN pip.', 'bad'); return; }
      if (srcAt < pipAt) { setResult(out, 'A source change reruns the install. Copy requirements, then RUN pip, then COPY . .', 'bad'); return; }
      if (lines[cmdAt].indexOf('CMD') !== 0) { setResult(out, 'The start command is not the last line. Move CMD to the end.', 'bad'); return; }
      if (!ignoreGit || !ignoreEnv || base !== 'slim' || !execForm()) { setResult(out, 'Set the careful Dockerfile with the controls, then add the context units still in the listing. The careful base is slim, both ignores are on, and the start is exec form.', 'bad'); return; }
      const msgs = [];
      const baseMsg = gradeText(baseIn, ['slim', 'python slim', 'python:3.13-slim'], 'The base box is the careful base. Look at the slim line.', [
        { match: ['alpine'], msg: 'That box is the base. Look at the trade-off line. Alpine uses musl.' },
        { match: ['full', 'python:3.13'], msg: 'That box is the base. Look at the trade-off line. The full image adds compilers this app does not need.' },
      ]);
      if (baseMsg) msgs.push(baseMsg.indexOf('empty') >= 0 ? 'The base box is empty. Look at the slim line.' : baseMsg);
      const ignMsg = gradeText(ignIn, ['.env', './.env', '.env*'], 'That box is the ignore list. Look at the secret mark. Name the secret path.', [
        { match: ['.git'], msg: 'That box is the ignore list. Look at the secret mark. That path is not the secret.' },
        { match: ['.git and .env', '.git,.env', '.git .env'], msg: 'That box is the ignore list. Look at the secret mark. This box asks for one path.' },
      ]);
      if (ignMsg) msgs.push(ignIn.value.trim() ? ignMsg : 'The ignore path box is empty. Look at the secret mark.');
      if (base === 'distroless' && !execForm()) msgs.push('That box is the start command. Distroless has no shell. Look at the start-command line.');
      else {
        const st = gradeChoice(startIn, startOpts, 'The start command is empty. Choose an answer, then check again.');
        if (st) msgs.push(st);
      }
      const sizeRaw = norm(sizeIn.value);
      if (!sizeRaw) msgs.push('The context size box is empty. Look at the note under the size.');
      else if (sizeRaw === '40' || sizeRaw === '40 mb' || sizeRaw === '9 mb' || sizeRaw.indexOf('mb') >= 0) msgs.push('That box is the size. These units are a model. Look at the note under the size.');
      else if (sizeRaw !== '9' && sizeRaw !== '9 units') msgs.push('That box is the size. These units are a model. Look at the note under the size.');
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'The careful Dockerfile ignores .git and .env, uses slim, copies the lock file first, and starts in exec form. Context 9 teaching units.', 'ok');
    }, true);
    root.append(controls, cards, ev, form, row, out);
    draw();
    return root;
  };

  W.dockstop = function (args) {
    const a = args || {};
    const id = a.id || 'lab-dock-stop';
    const root = V.card(a.title || 'The stop that still waits', a.about || 'Choose a scenario and send the stop. The result follows the documented rule, not a timed run of this page.');
    root.append(note('Simplified model. The chapter quotes the Ubuntu runner timings beside this lab. This card shows who receives SIGTERM.'));
    const scenes = {
      shell: { line: 'CMD python app.py', pid: 'the shell is process 1', result: 'The program does not receive SIGTERM. The stop waits out the grace period.' },
      nohandler: { line: 'CMD ["python", "app.py"]', pid: 'the program is process 1', result: 'The brackets are already there. Process 1 ignores SIGTERM. The stop waits.' },
      handler: { line: 'CMD ["python", "app.py"]', pid: 'the program is process 1 and handles SIGTERM', result: 'The handler shuts the server down. The stop returns without that wait.' },
      init: { line: 'CMD ["python", "app.py"] with --init', pid: 'docker-init is process 1', result: 'The init receives the signal, forwards it, and reaps children.' },
    };
    let scene = 'shell', sent = false, seen = {};
    const controls = h('div', { class: 'dock-controls' });
    V.select(controls, 'Scenario', [
      ['shell', 'shell form'],
      ['nohandler', 'exec form, no handler'],
      ['handler', 'exec form, with a handler'],
      ['init', 'exec form, with --init'],
    ], function (v) { scene = v; sent = false; draw(); }, 'shell');
    button(controls, 'Send stop', function () { sent = true; seen[scene] = true; draw(); });
    const ev = evidence('Stop scenario');
    function draw() {
      const s = scenes[scene];
      ev.textContent = 'Start: ' + s.line + '\nProcess 1: ' + s.pid + '\n' + (sent ? s.result : 'Press Send stop.');
    }
    const whyOpts = [
      { v: 'shell', text: 'Exec form still starts a shell', ok: false, msg: 'Look at the scenario with exec form and no handler. The brackets are already there.' },
      { v: 'pid1', text: 'PID 1 ignores SIGTERM', ok: true },
      { v: 'always', text: 'docker stop always waits ten seconds', ok: false, msg: 'The handler scenario is the one that can stop without that wait.' },
    ];
    const changeOpts = [
      { v: 'brackets', text: 'Change only the start command to exec form', ok: false, msg: 'The card already names exec form. The wait is still there.' },
      { v: 'copy', text: 'Copy the scenario name and stop', ok: false, msg: 'The card already names the form. Say what to change.' },
      { v: 'handler', text: 'Add a handler, or use --init', ok: true },
    ];
    const form = h('div', { class: 'dock-form' });
    const whyIn = field(form, id, 'why-labapi-waits', 'Why labapi waits', 'choice', whyOpts);
    const changeIn = field(form, id, 'what-to-change', 'What to change', 'choice', changeOpts);
    const out = resultBox();
    const row = h('div', { class: 'dock-row' });
    button(row, 'Check', function () {
      if (!seen.nohandler || !seen.handler) { setResult(out, 'Send the stop on exec form with no handler, and again with a handler. Then compare the two results.', 'bad'); return; }
      const msgs = [
        gradeChoice(whyIn, whyOpts, 'Why labapi waits is empty. Choose an answer, then check again.'),
        gradeChoice(changeIn, changeOpts, 'What to change is empty. Choose an answer, then check again.'),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'Exec form was not enough. Process 1 ignored SIGTERM until a handler or --init received it.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.dockcache = function (args) {
    const a = args || {};
    const id = a.id || 'lab-dock-cache';
    const root = V.card(a.title || 'Cache invalidation', a.about || 'Choose the order, change app.py, then rebuild. The seconds are teaching weights.');
    root.append(note('Simplified model. FROM 0, COPY 1, RUN pip 40, COPY app 1, CMD 0. A cache mount makes a re-run install cost 8. The listing marks each step. It does not add the seconds. These seconds are not a timed build.'));
    let order = 'careless', changed = false, mount = false, built = false;
    const controls = h('div', { class: 'dock-controls' });
    V.select(controls, 'Dockerfile order', [['careless', 'careless: copy the app before the install'], ['careful', 'careful: copy the lock file first']], function (v) { order = v; built = false; draw(); }, 'careless');
    V.check(controls, 'Cache mount on the install', false, function (on) { mount = on; built = false; draw(); });
    button(controls, 'Change app.py', function () { changed = true; built = false; draw(); });
    button(controls, 'Rebuild', function () { built = true; draw(); });
    const ev = evidence('Cache marks');
    function steps() {
      if (order === 'careful') return [['FROM', 0], ['COPY requirements', 1], ['RUN pip', mount && changed ? 8 : 40], ['COPY app', 1], ['CMD', 0]];
      return [['FROM', 0], ['COPY app', 1], ['RUN pip', mount && changed ? 8 : 40], ['CMD', 0]];
    }
    function draw() {
      if (!built) {
        ev.textContent = 'app.py ' + (changed ? 'has changed' : 'is unchanged') + '. Order: ' + order + '. Press Rebuild.';
        return;
      }
      const rows = steps();
      let dirty = !changed ? -1 : (order === 'careful' ? 3 : 1);
      const lines = rows.map(function (step, i) {
        const run = dirty < 0 ? true : i >= dirty;
        const mark = (!changed || run) ? 'RUN' : 'CACHED';
        if (step[0] === 'RUN pip' && mark === 'RUN') return step[0] + ' RUN, install weight ' + step[1];
        return step[0] + ' ' + mark;
      });
      ev.textContent = lines.join('\n') + '\nThe listing marks each step. Add the weights of the steps marked RUN.';
    }
    const form = h('div', { class: 'dock-form' });
    const secIn = field(form, id, 'teaching-seconds', 'Teaching seconds', 'text');
    const stepIn = field(form, id, 'first-changed-step', 'First changed step', 'text');
    const out = resultBox();
    const row = h('div', { class: 'dock-row' });
    button(row, 'Check', function () {
      if (order !== 'careful' || !changed || !built || mount) { setResult(out, 'Choose the careful order, leave the cache mount off, change app.py, and rebuild. Then add the weights of the steps marked RUN.', 'bad'); return; }
      const msgs = [];
      const sec = norm(secIn.value);
      if (!sec) msgs.push('The teaching seconds box is empty. Look at the model note.');
      else if (sec === '40' || sec === '40 seconds') msgs.push('That box is the time. The seconds are teaching weights. Look at the model note.');
      else if (sec !== '1' && sec !== '1 second' && sec !== 'one') msgs.push('That box is the time. The seconds are teaching weights. Look at the model note.');
      const step = norm(stepIn.value);
      if (!step) msgs.push('The first changed step box is empty. Look at the CACHED and RUN marks.');
      else if (step === 'run pip' || step === 'cmd') msgs.push('That box is the first changed step. Look at the CACHED and RUN marks from that step onward.');
      else if (step !== 'copy app' && step !== 'copy app.py' && step !== 'copy the app') msgs.push('That box is the first changed step. Look at the CACHED and RUN marks from that step onward.');
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'After the app copy changed, the earlier steps stayed cached and the teaching seconds were 1.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.dockstage = function (args) {
    const a = args || {};
    const id = a.id || 'lab-dock-stage';
    const root = V.card(a.title || 'Multi-stage size and platform', a.about || 'Move the slider. Sizes 52, 120 and 840 are teaching sizes. A script does not clear emulation.');
    root.append(note('Simplified model. The sizes are not megabytes from a runner.'));
    let stage = 2, host = 'arm64', image = 'arm64', script = false;
    const controls = h('div', { class: 'dock-controls' });
    V.slider(controls, 'What the final image keeps', { min: 0, max: 2, step: 1, value: 2, format: function (v) { return ['binary only', 'binary and sources', 'whole build tree'][v]; } }, function (v) { stage = v; draw(); });
    V.select(controls, 'Host', [['arm64', 'arm64'], ['amd64', 'amd64']], function (v) { host = v; draw(); }, 'arm64');
    V.select(controls, 'Image architecture', [['amd64', 'amd64'], ['arm64', 'arm64']], function (v) { image = v; draw(); }, 'arm64');
    V.check(controls, 'The image command is a Python script', false, function (on) { script = on; draw(); });
    const ev = evidence('Stage size and platform');
    function draw() {
      const size = [52, 120, 840][stage];
      const kept = ['the binary', 'the binary and the sources', 'the whole build tree, including the compiler'][stage];
      const plat = host === image ? 'runs natively' : 'needs emulation';
      ev.textContent = 'Final image keeps ' + kept + '.\nTeaching size: ' + size + '\nHost ' + host + ', image ' + image + ': ' + plat + (script ? '\nThe command is a Python script. The platform line is unchanged.' : '');
    }
    const leftOpts = [
      { v: 'nothing', text: 'Nothing, because 52 is smaller than 840', ok: false, msg: 'The size is already on the card. Say what the small image left out.' },
      { v: 'compiler', text: 'The compiler and the sources', ok: true },
      { v: 'binary', text: 'The binary, and it kept the compiler', ok: false, msg: 'The small image holds the binary. The compiler and the sources stay in the build stage.' },
    ];
    const archOpts = [
      { v: 'script', text: 'A Python script skips emulation', ok: false, msg: 'The script toggle does not change the architecture line.' },
      { v: 'host', text: 'Rebuild the host to match the image', ok: false, msg: 'The host stays as it is. The image architecture is the mismatch.' },
      { v: 'emu', text: 'Run it under emulation', ok: true },
    ];
    const form = h('div', { class: 'dock-form' });
    const leftIn = field(form, id, 'what-was-left-out', 'What the small image left out', 'choice', leftOpts);
    const archIn = field(form, id, 'architecture-mismatch', 'Architecture mismatch', 'choice', archOpts);
    const out = resultBox();
    const row = h('div', { class: 'dock-row' });
    button(row, 'Check', function () {
      if (stage !== 0) { setResult(out, 'Move the slider to binary only and read what the final image kept.', 'bad'); return; }
      if (host === image || !script) { setResult(out, 'Set a host and an image architecture that differ, and turn the script toggle on. Then read the platform line.', 'bad'); return; }
      const msgs = [
        gradeChoice(leftIn, leftOpts, 'What the small image left out is empty. Choose an answer, then check again.'),
        gradeChoice(archIn, archOpts, 'Architecture mismatch is empty. Choose an answer, then check again.'),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'The small image kept the binary. The architecture mismatch still needs emulation when the command is a script.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.dockvolume = function (args) {
    const a = args || {};
    const id = a.id || 'lab-dock-volume';
    const root = V.card(a.title || 'Volume, bind and tmpfs', a.about || 'Store a row, remove the container, and read where the row still is. There is no slowdown number.');
    root.append(note('Simplified model. No real filesystem, and no Mac speed measurement.'));
    let mount = 'layer', stored = false, removed = false, macDb = false;
    let sawVolume = false, sawMacBind = false;
    const controls = h('div', { class: 'dock-controls' });
    V.select(controls, 'Mount', [['layer', 'writable layer'], ['volume', 'named volume'], ['bind', 'bind mount'], ['tmpfs', 'tmpfs']], function (v) { mount = v; stored = false; removed = false; draw(); }, 'layer');
    V.check(controls, 'Mac host and a database', false, function (on) { macDb = on; draw(); });
    button(controls, 'Store a row', function () { stored = true; removed = false; draw(); });
    button(controls, 'Remove the container', function () { removed = true; draw(); });
    const ev = evidence('Where the row is');
    function draw() {
      const names = { layer: 'writable layer', volume: 'named volume', bind: 'bind mount', tmpfs: 'tmpfs' };
      const lines = ['Mount: ' + names[mount]];
      if (mount === 'bind' || mount === 'volume') lines.push('Image files at /data are hidden by this mount.');
      if (!stored) lines.push('No row stored yet.');
      else if (!removed) lines.push('The row is in the container mount.');
      else if (mount === 'volume') lines.push('The container is gone. The named volume still has the row.');
      else if (mount === 'bind') lines.push('The container is gone. The Mac folder still has the row.');
      else if (mount === 'tmpfs') lines.push('The container is gone. The tmpfs row is gone.');
      else lines.push('The container is gone. The writable layer went with it. The row is gone.');
      if (macDb && mount === 'bind') {
        lines.push('Mac note: prefer a volume. The write crosses into the Linux virtual machine.');
        sawMacBind = true;
      }
      if (removed && mount === 'volume' && stored) sawVolume = true;
      ev.textContent = lines.join('\n');
    }
    const dbOpts = [
      { v: 'bind', text: 'A bind mount is the right home', ok: false, msg: 'That box is the mount type. Look at the Mac note. The write crosses into the Linux virtual machine.' },
      { v: 'layer', text: 'The writable layer is enough', ok: false, msg: 'That box is the store. Look at the mount after Remove. The writable layer went with the container.' },
      { v: 'volume', text: 'Prefer a named volume', ok: true },
    ];
    const form = h('div', { class: 'dock-form' });
    const storeOpts = [
      { v: 'volume', text: 'A named volume', ok: true },
      { v: 'layer', text: 'The writable layer of the container', ok: false, msg: 'That box is the store. Look at the mount after Remove. The writable layer went with the container.' },
      { v: 'bind', text: 'A bind mount into a host folder', ok: false, msg: 'That box is the store. A bind keeps the row in the host folder. The question asks what survives with the volume.' },
    ];
    const storeIn = field(form, id, 'store-that-survives', 'Store that survives Remove', 'choice', storeOpts);
    const dbIn = field(form, id, 'database-on-a-mac', 'Database files on a Mac', 'choice', dbOpts);
    const out = resultBox();
    const row = h('div', { class: 'dock-row' });
    button(row, 'Check', function () {
      if (!sawVolume) { setResult(out, 'Store a row on a named volume, remove the container, and read where the row is.', 'bad'); return; }
      if (!sawMacBind) { setResult(out, 'Turn on Mac host and a database, choose the bind mount, and read the Mac note.', 'bad'); return; }
      const msgs = [];
      const st = gradeChoice(storeIn, storeOpts, 'The store choice is empty. Choose an answer, then check again.');
      if (st) msgs.push(st);
      const db = gradeChoice(dbIn, dbOpts, 'Database files on a Mac is empty. Choose an answer, then check again.');
      if (db) msgs.push(db);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'The named volume kept the row. On a Mac, the database belongs in that volume.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.docknet = function (args) {
    const a = args || {};
    const id = a.id || 'lab-dock-net';
    const root = V.card(a.title || 'Names and published ports', a.about || 'Choose the client, the target and the publish, then connect. The AirPlay line is a model of the macOS conflict.');
    root.append(note('Simplified model. Not a live port check. Binding a Mac service to 127.0.0.1 does not by itself stop containers from reaching it, on Docker Desktop.'));
    let client = 'web', target = 'db:5432', dns = true, publish = 'none', tried = false;
    let sawName = false, sawLoop = false, sawAir = false, sawMacPub = false;
    const controls = h('div', { class: 'dock-controls' });
    V.select(controls, 'Client', [['mac', 'Mac browser'], ['web', 'web'], ['db', 'db']], function (v) { client = v; tried = false; draw(); }, 'web');
    V.select(controls, 'Target', [['db:5432', 'db:5432'], ['localhost:5432', 'localhost:5432'], ['registry:5000', 'registry:5000']], function (v) { target = v; tried = false; draw(); }, 'db:5432');
    V.check(controls, 'Compose DNS on', true, function (on) { dns = on; tried = false; draw(); });
    V.select(controls, 'Publish', [
      ['none', 'not published'],
      ['all', '5000:5000'],
      ['mac', '127.0.0.1:5001:5000'],
      ['dball', '5432:5432'],
    ], function (v) { publish = v; tried = false; draw(); }, 'none');
    button(controls, 'Connect', function () { tried = true; draw(); });
    const ev = evidence('Connection result');
    function draw() {
      if (!tried) { ev.textContent = 'Press Connect.'; return; }
      const lines = [];
      if (client === 'web' && target === 'localhost:5432') { lines.push('refused on loopback. Inside web, localhost is web.'); sawLoop = true; }
      else if (client === 'web' && target === 'db:5432' && !dns) lines.push('name not found. Compose DNS is off.');
      else if (client === 'web' && target === 'db:5432' && dns) { lines.push('success. web reached db by name.'); sawName = true; }
      else if (target === 'registry:5000' && publish === 'all') { lines.push('host port 5000 held by AirPlay. The publish failed in this lab.'); sawAir = true; }
      else if (target === 'registry:5000' && publish === 'mac') { lines.push('success. The Mac reached the registry on the publish you chose. The container still listens on 5000.'); sawMacPub = true; }
      else if (publish === 'dball') lines.push('published on all interfaces.');
      else if (target === 'registry:5000' && publish === 'none') lines.push('no route. The registry is not published.');
      else if (client === 'mac' && target === 'db:5432' && publish !== 'dball') lines.push('no route. The database is not published.');
      else if (client === 'mac' && target === 'registry:5000' && publish === 'mac') { lines.push('success. The Mac browser reached the published registry.'); sawMacPub = true; }
      else if (client === 'db' && target === 'localhost:5432') lines.push('refused on loopback. Inside db, localhost is db.');
      else if (client === 'web' && target === 'registry:5000') lines.push('no route from web to the registry on this lab network.');
      else if (target === 'localhost:5432') lines.push('refused on loopback. Inside ' + client + ', localhost is ' + client + '.');
      else lines.push('no route for this client and target. Read the publish and Compose DNS.');
      ev.textContent = lines.join('\n');
    }
    const form = h('div', { class: 'dock-form' });
    const targetIn = field(form, id, 'target-from-web', 'Target from web', 'text');
    const pubIn = field(form, id, 'registry-publish', 'Registry publish', 'text');
    const out = resultBox();
    const row = h('div', { class: 'dock-row' });
    button(row, 'Check', function () {
      if (!sawName || !sawLoop || !sawAir || !sawMacPub) { setResult(out, 'Connect from web to db:5432 and to localhost:5432. Then try the registry on host port 5000 and on 127.0.0.1:5001.', 'bad'); return; }
      const msgs = [];
      const tg = gradeText(targetIn, ['db:5432', 'db', 'the db service'], 'That box is the target. Inside web, localhost is web. Look at the service name.', [
        { match: ['localhost:5432', '127.0.0.1:5432', 'localhost'], msg: 'That box is the target. Inside web, localhost is web. Look at the service name.' },
      ]);
      if (tg) msgs.push(targetIn.value.trim() ? tg : 'The target box is empty. Look at the service name.');
      const pb = gradeText(pubIn, ['127.0.0.1:5001:5000', '5001:5000'], 'That box is the host port. Look at the AirPlay line. Use 5001 on the Mac. The container still listens on 5000.', [
        { match: ['5000', '5000:5000'], msg: 'That box is the host port. Look at the AirPlay line. Use 5001 on the Mac. The container still listens on 5000.' },
      ]);
      if (pb) msgs.push(pubIn.value.trim() ? pb : 'The registry publish box is empty. Look at the AirPlay line.');
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'From web, the database is db. On the Mac, publish the registry on host port 5001.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.dockcompose = function (args) {
    const a = args || {};
    const id = a.id || 'lab-dock-compose';
    const root = V.card(a.title || 'Compose health and secrets', a.about || 'Step the timeline. Health in this lab is a timer, not pg_isready. The command is docker compose.');
    root.append(note('Simplified model. Step the timeline. The listing does not say when the database becomes healthy until that step is on screen.'));
    let dep = 'short', secret = 'environment', step = 0, down = '';
    let sawShort = false, sawHealthy = false, sawSecret = false, sawDown = false, sawDownV = false;
    const controls = h('div', { class: 'dock-controls' });
    V.select(controls, 'depends_on', [['short', 'short depends_on'], ['healthy', 'service_healthy']], function (v) { dep = v; step = 0; draw(); }, 'short');
    V.select(controls, 'Password', [['environment', 'environment'], ['secret', 'secret file']], function (v) { secret = v; if (v === 'secret') sawSecret = true; draw(); }, 'environment');
    button(controls, 'Step', function () { if (step < 4) step += 1; draw(); });
    button(controls, 'docker compose down', function () { down = 'kept'; sawDown = true; draw(); });
    button(controls, 'docker compose down -v', function () { down = 'gone'; sawDownV = true; draw(); });
    const ev = evidence('Compose timeline');
    function draw() {
      const lines = ['Step ' + step + ' of 4.'];
      if (step >= 1) lines.push('db started.');
      if (step >= 2) {
        if (dep === 'short') { lines.push('web started. First connect fails: connection refused.'); sawShort = true; }
        else lines.push('web is waiting for health.');
      }
      if (step >= 3) lines.push('db is healthy.');
      if (step >= 4) {
        if (dep === 'healthy') { lines.push('web started and connected.'); sawHealthy = true; }
        else lines.push('web is up after the early failure.');
      }
      lines.push(secret === 'secret' ? 'Inspect sketch: /run/secrets/db_password' : 'Inspect sketch: the password is in the container environment.');
      if (down === 'kept') lines.push('docker compose down: the named volume is kept.');
      if (down === 'gone') lines.push('docker compose down -v: the named volume is gone.');
      ev.textContent = lines.join('\n');
    }
    const downOpts = [
      { v: 'deletes', text: 'docker compose down deletes the volume', ok: false, msg: 'Look at the volume line. down keeps it. down -v deletes it.' },
      { v: 'keeps', text: 'down keeps the volume', ok: true },
      { v: 'same', text: 'down and down -v do the same thing', ok: false, msg: 'The two buttons leave different volume lines. down keeps the volume.' },
    ];
    const form = h('div', { class: 'dock-form' });
    const depOpts = [
      { v: 'short', text: 'Short depends_on', ok: false, msg: 'That box is depends_on. Look at the timeline. The web service started before the database was healthy.' },
      { v: 'started', text: 'The web service started', ok: false, msg: 'That box is depends_on. Look at the timeline after the database became healthy.' },
      { v: 'healthy', text: 'service_healthy', ok: true },
    ];
    const secOpts = [
      { v: 'environment', text: 'The container environment', ok: false, msg: 'That box is the secret. Look at the inspect sketch. The password is in the container environment.' },
      { v: 'secret', text: 'A secret file', ok: true },
      { v: 'image', text: 'The image layer', ok: false, msg: 'That box is the secret. Look at the inspect sketch.' },
    ];
    const depIn = field(form, id, 'depends-on', 'depends_on', 'choice', depOpts);
    const secIn = field(form, id, 'secret', 'Secret', 'choice', secOpts);
    const downIn = field(form, id, 'what-down-does', 'What down does to the volume', 'choice', downOpts);
    const out = resultBox();
    const row = h('div', { class: 'dock-row' });
    button(row, 'Check', function () {
      if (!sawShort || !sawHealthy || !sawSecret || !sawDown || !sawDownV) { setResult(out, 'Step short depends_on and service_healthy. Set the secret file. Press both down and down -v.', 'bad'); return; }
      const msgs = [];
      const dp = gradeChoice(depIn, depOpts, 'The depends_on choice is empty. Choose an answer, then check again.');
      if (dp) msgs.push(dp);
      const sc = gradeChoice(secIn, secOpts, 'The secret choice is empty. Choose an answer, then check again.');
      if (sc) msgs.push(sc);
      const dn = gradeChoice(downIn, downOpts, 'What down does is empty. Choose an answer, then check again.');
      if (dn) msgs.push(dn);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'service_healthy waits for the database. The password stays in the secret file. down keeps the volume.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.dockscan = function (args) {
    const a = args || {};
    const id = a.id || 'lab-dock-scan';
    const root = V.card(a.title || 'Read a scan', a.about || 'Choose an image, a severity and a scanner version. Finding IDs are FIXTURE labels.');
    root.append(note('Simplified model. The lab does not run Trivy. Choose a scanner version and read whether that version is marked unsafe. The listing does not name the recorded release.'));
    let image = 'fat-root', sev = 'all', review = false, version = '0.69.4';
    let sawSafe = false, sawUnsafe = false;
    const findings = {
      'fat-root': [
        ['FIXTURE-BASE-1', 'high'],
        ['FIXTURE-BASE-2', 'medium'],
        ['FIXTURE-LIB-1', 'critical'],
      ],
      'hello:1': [
        ['FIXTURE-HELLO-1', 'medium'],
      ],
    };
    const controls = h('div', { class: 'dock-controls' });
    V.select(controls, 'Image', [['fat-root', 'fat-root'], ['hello:1', 'hello:1']], function (v) { image = v; draw(); }, 'fat-root');
    V.select(controls, 'Severity', [['all', 'all'], ['critical', 'critical'], ['high', 'high']], function (v) { sev = v; draw(); }, 'all');
    V.check(controls, 'Also check USER and ports', false, function (on) { review = on; draw(); });
    V.select(controls, 'Scanner version', [
      ['0.69.4', '0.69.4'],
      ['0.69.5', '0.69.5'],
      ['0.69.6', '0.69.6'],
      ['0.77.0', '0.77.0'],
    ], function (v) { version = v; draw(); }, '0.69.4');
    const ev = evidence('Scan fixture');
    function draw() {
      const rows = findings[image].filter(function (f) { return sev === 'all' || f[1] === sev; });
      if (version.indexOf('0.69.') === 0) sawUnsafe = true;
      else sawSafe = true;
      const lines = ['Image: ' + image, 'Scanner: ' + (version.indexOf('0.69.') === 0 ? 'this version is marked unsafe' : 'this version is not marked unsafe')];
      rows.forEach(function (f) { lines.push(f[0] + ' ' + f[1]); });
      if (!rows.length) lines.push('The filter hid every finding.');
      if (review && image === 'fat-root') lines.push('USER root. Port published on 0.0.0.0.');
      if (review && image === 'hello:1') lines.push('USER 10001. Publish on 127.0.0.1.');
      if (!review) lines.push('USER and ports are hidden until the review toggle is on.');
      ev.textContent = lines.join('\n');
    }
    const shipOpts = [
      { v: 'count', text: 'Yes, because the finding count is the whole review', ok: false, msg: 'A scan is not a configuration review. Look at USER and the published port.' },
      { v: 'copy', text: 'Yes, if the reader copies USER root and stops', ok: false, msg: 'The card already shows the user. Say whether the image is safe to ship.' },
      { v: 'no', text: 'No. It runs as root', ok: true },
    ];
    const nextOpts = [
      { v: 'user', text: 'USER and the port', ok: true },
      { v: 'filter', text: 'Only the severity filter', ok: false, msg: 'The filter hides findings. It does not show who the process runs as.' },
      { v: 'old', text: 'Install 0.69.4, 0.69.5 or 0.69.6', ok: false, msg: 'Those three scanner versions are unsafe.' },
    ];
    const form = h('div', { class: 'dock-form' });
    const shipIn = field(form, id, 'safe-to-ship', 'Safe to ship', 'choice', shipOpts);
    const nextIn = field(form, id, 'what-to-check-next', 'What to check next', 'choice', nextOpts);
    const verIn = field(form, id, 'safe-scanner-version', 'Safe scanner version', 'text');
    const out = resultBox();
    const row = h('div', { class: 'dock-row' });
    button(row, 'Check', function () {
      if (image !== 'fat-root' || !review) { setResult(out, 'Choose fat-root and turn on the USER and ports review. Then read the card.', 'bad'); return; }
      if (!sawUnsafe || !sawSafe) { setResult(out, 'Choose a version the listing marks unsafe, and a version it does not. Then type the version that was not marked unsafe.', 'bad'); return; }
      const msgs = [
        gradeChoice(shipIn, shipOpts, 'Safe to ship is empty. Choose an answer, then check again.'),
        gradeChoice(nextIn, nextOpts, 'What to check next is empty. Choose an answer, then check again.'),
      ].filter(Boolean);
      const ver = norm(verIn.value).replace(/^v/, '');
      if (!verIn.value.trim()) msgs.push('The safe scanner version box is empty. Look at the version list.');
      else if (ver === '0.69.4' || ver === '0.69.5' || ver === '0.69.6') msgs.push('Those three scanner versions are unsafe.');
      else if (ver !== '0.77.0') msgs.push('The version box is the release the listing did not mark unsafe. Look at the scanner line after you change the version.');
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'fat-root is not safe to ship. The next check is USER and the published port. The recorded scanner is 0.77.0.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  function fig(title, about, label, view, draw) {
    const root = V.card(title, about);
    const box = h('div', { class: 'dock-fig art' });
    box.setAttribute('role', 'img');
    box.setAttribute('aria-label', label);
    const svg = V.s('svg', { viewBox: view, width: '760', height: view.split(' ')[3] });
    draw(svg);
    box.append(svg);
    root.append(box);
    return root;
  }
  function add(svg, name, attrs) {
    svg.append(V.s(name, attrs));
  }
  function label(svg, x, y, text, cls) {
    add(svg, 'text', { x: x, y: y, class: cls || 'tx', text: text });
  }
  function panel(svg, x, y, w, hgt, cls) {
    add(svg, 'rect', { x: x, y: y, width: w, height: hgt, rx: 8, class: cls || 'panel' });
  }

  W.docklayers = function () {
    return fig('Image layers', 'The printed sizes are the layers in poor-history.txt and good-history.txt. Zero-size lines are left out.', 'Layers of the poor image and the corrected image', '0 0 760 310', function (svg) {
      label(svg, 24, 24, 'poor:1  1113.4 MB', 'tb');
      label(svg, 400, 24, 'good:1  118.5 MB', 'tb');
      const poor = [['Debian base', '120 MB', 28, 'a'], ['apt packages', '60.1 MB', 22, 'b'], ['apt packages', '186 MB', 36, 'b'], ['build tools', '658 MB', 64, 'bad'], ['apt packages', '17.9 MB', 18, 'b'], ['Python', '71.4 MB', 24, 'c'], ['COPY . .', '90 B', 16, 'mu3']];
      const good = [['Debian slim', '79.1 MB', 28, 'a'], ['apt packages', '3.66 MB', 16, 'b'], ['Python', '35.7 MB', 22, 'c'], ['user 10001', '3.86 kB', 16, 'ok'], ['COPY app.py', '14 B', 16, 'mu3']];
      let y = 44;
      poor.forEach(function (row) {
        panel(svg, 24, y, 340, row[2], row[3]);
        label(svg, 36, y + row[2] / 2 + 4, row[0] + '  ' + row[1], row[3] === 'bad' || row[3] === 'a' || row[3] === 'b' || row[3] === 'c' ? 'tp' : 'tb');
        y += row[2] + 4;
      });
      y = 44;
      good.forEach(function (row) {
        panel(svg, 400, y, 336, row[2], row[3]);
        label(svg, 412, y + row[2] / 2 + 4, row[0] + '  ' + row[1], row[3] === 'a' || row[3] === 'b' || row[3] === 'c' || row[3] === 'ok' ? 'tp' : 'tb');
        y += row[2] + 4;
      });
      label(svg, 24, 298, 'The 658 MB build-tools layer is the largest part of the difference.', 'tx');
    });
  };
  W.dockstopfig = function () {
    return fig('Stop signal', 'The scale is 0 to 10.2 seconds. A handler returned in 605 ms. With no handler, grace ends and SIGKILL are the same moment.', 'Stop signal drawn to the measured times', '0 0 760 236', function (svg) {
      const x0 = 48, x1 = 712, span = 10200;
      function xAt(ms) { return x0 + (x1 - x0) * (ms / span); }
      add(svg, 'line', { x1: x0, y1: 118, x2: x1, y2: 118, class: 'smu w2' });
      [[0, '0'], [2608, '2.6 s'], [10000, '10 s']].forEach(function (tick) {
        const x = xAt(tick[0] === 10000 ? 10000 : tick[0]);
        add(svg, 'line', { x1: x, y1: 108, x2: x, y2: 128, class: 'sink w2' });
        label(svg, x, 150, tick[1], 'tx mid');
      });
      label(svg, xAt(0), 36, 'SIGTERM', 'tb');
      add(svg, 'circle', { cx: xAt(0), cy: 118, r: 7, class: 'a' });
      label(svg, xAt(116), 64, '--init 116 ms', 'tok');
      add(svg, 'circle', { cx: xAt(116), cy: 118, r: 6, class: 'ok' });
      label(svg, xAt(605) + 8, 88, 'handler 605 ms', 'tok');
      add(svg, 'circle', { cx: xAt(605), cy: 118, r: 6, class: 'ok' });
      label(svg, xAt(10000) - 8, 36, 'grace ends', 'tbad end');
      label(svg, xAt(10000) - 8, 54, 'SIGKILL', 'tbad end');
      add(svg, 'circle', { cx: xAt(10000), cy: 118, r: 8, class: 'bad' });
      label(svg, xAt(10127), 188, 'no handler 10127 ms', 'tbad end');
      label(svg, 48, 196, 'hello with a handler: 2608 ms.', 'tx');
      label(svg, 48, 214, 'The grace still ends at 10 s when nothing handles the signal.', 'tx');
    });
  };
  W.dockports = function () {
    return fig('Published ports', 'Host port 5000 is held by AirPlay. The working publish is 127.0.0.1:5001, and the registry still listens on 5000.', 'Blocked port 5000 and working port 5001', '0 0 760 250', function (svg) {
      panel(svg, 16, 28, 188, 64, 'a');
      label(svg, 110, 56, 'Mac browser', 'tp mid');
      label(svg, 110, 76, 'asks for a port', 'tp mid');
      panel(svg, 250, 20, 230, 78, 'bad');
      label(svg, 365, 48, 'host port 5000', 'tp mid');
      label(svg, 365, 70, 'held by AirPlay', 'tp mid');
      label(svg, 700, 58, 'blocked', 'tbad end');
      add(svg, 'path', { d: 'M204 60 H250', class: 'sbad w3' });
      panel(svg, 250, 140, 230, 78, 'ok');
      label(svg, 365, 168, '127.0.0.1:5001', 'tp mid');
      label(svg, 365, 190, 'this Mac only', 'tp mid');
      panel(svg, 590, 140, 154, 78, 'panel');
      add(svg, 'rect', { x: 590, y: 140, width: 154, height: 78, rx: 8, class: 'sok w2' });
      label(svg, 667, 168, 'registry', 'tb mid');
      label(svg, 667, 190, 'listens on 5000', 'tx mid');
      add(svg, 'path', { d: 'M110 92 C110 179 180 179 250 179', class: 'sok w3' });
      add(svg, 'path', { d: 'M480 179 H590', class: 'sok w3' });
      label(svg, 535, 128, '5001 to 5000', 'tok mid');
    });
  };
})();
