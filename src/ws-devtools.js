/* Browser DevTools labs and diagrams. Each lab owns its controls. */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;

  function norm(s) { return String(s || '').trim().toLowerCase().replace(/\s+/g, ' '); }
  function note(text) { return h('p', { class: 'wave-note', text: text }); }
  function resultBox() { return h('p', { class: 'wave-result', text: 'Use the controls, then check.', role: 'status' }); }
  function setResult(el, text, kind) { el.className = 'wave-result' + (kind ? ' ' + kind : ''); el.textContent = text; }
  function evidence(label) {
    const pre = h('pre', { class: 'wave-evidence', text: '' });
    pre.setAttribute('aria-label', label);
    return pre;
  }
  function field(form, labId, id, label, kind, options) {
    const row = h('div', { class: 'wave-row' });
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
  function cookieList(input) {
    const got = norm(input.value);
    if (!got) return 'The cookie-list box is empty. Application or Storage lists the HttpOnly cookie as well.';
    if (got === 'both' || (got.indexOf('lab=ok') >= 0 && got.indexOf('session=hidden') >= 0)) return '';
    if (got === 'lab=ok' || got === 'only lab') return 'The cookie-list box is wrong. Application or Storage lists the HttpOnly cookie as well.';
    if (got === 'session=hidden' || got === 'httponly' || got === 'session=hidden httponly') return 'The cookie-list box names only the HttpOnly cookie. The list also shows lab=ok.';
    return 'The cookie-list box is wrong. Application or Storage lists lab=ok and the HttpOnly cookie.';
  }
  function gradeText(input, accept, miss, wrong) {
    const got = norm(input.value);
    if (!got) return miss.replace('Look', 'The box is empty. Look');
    if (accept.some(function (a) { return norm(a) === got; })) return '';
    const hit = (wrong || []).find(function (w) { return w.match.some(function (m) { return norm(m) === got; }); });
    return hit ? hit.msg : miss;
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
  function panel(svg, x, y, w, hgt, cls) { add(svg, 'rect', { x: x, y: y, width: w, height: hgt, rx: 8, class: cls || 'panel' }); }

  W.devpanels = function () {
    return fig('Chrome panel and Safari tab', 'The same question has a Chrome panel and a Safari tab.', 'Chrome and Safari panel names', '0 0 760 250', function (svg) {
      const rows = [['Elements', 'Elements'], ['Console', 'Console'], ['Network', 'Network'], ['Sources', 'Sources'], ['Application', 'Storage'], ['Performance', 'Timelines']];
      label(svg, 220, 28, 'Chrome', 'tb mid');
      label(svg, 540, 28, 'Safari', 'tb mid');
      rows.forEach(function (row, i) {
        const y = 42 + i * 32;
        panel(svg, 40, y, 300, 28, i % 2 ? 'b' : 'a');
        label(svg, 190, y + 19, row[0], 'tp mid');
        panel(svg, 420, y, 300, 28, i % 2 ? 'ok' : 'panel');
        label(svg, 570, y + 19, row[1], i % 2 ? 'tp mid' : 'tb mid');
      });
    });
  };
  W.devcorsfig = function () {
    return fig('The other server answered', 'The other origin returned 200 and a body. The browser hid the body because Access-Control-Allow-Origin was missing.', 'CORS refusal after a 200', '0 0 760 210', function (svg) {
      panel(svg, 20, 40, 200, 110, 'a');
      label(svg, 120, 78, 'this page', 'tp mid');
      label(svg, 120, 106, '127.0.0.1:8777', 'tp mid');
      panel(svg, 280, 40, 200, 110, 'ok');
      label(svg, 380, 78, 'other server', 'tp mid');
      label(svg, 380, 106, '200 and a body', 'tp mid');
      panel(svg, 540, 40, 200, 110, 'bad');
      label(svg, 640, 78, 'browser', 'tp mid');
      label(svg, 640, 106, 'hides the body', 'tp mid');
      add(svg, 'path', { d: 'M220 95 H280', class: 'sok w3' });
      add(svg, 'path', { d: 'M480 95 H540', class: 'sbad w3' });
      label(svg, 20, 186, 'No Access-Control-Allow-Origin. Status 200 is not permission to read the body.', 'tx');
    });
  };
  W.devloop = function () {
    return fig('The summary stays loading', 'Four devices. When i is 4, list[i] is undefined and the summary is still loading....', 'Loop past the last device', '0 0 760 200', function (svg) {
      ['router', 'pi', 'nas', 'printer'].forEach(function (name, i) {
        panel(svg, 24 + i * 140, 36, 128, 56, 'a');
        label(svg, 88 + i * 140, 70, name, 'tp mid');
      });
      panel(svg, 584, 36, 152, 56, 'bad');
      label(svg, 660, 70, 'i = 4 missing', 'tp mid');
      label(svg, 24, 130, 'i <= list.length visits a step that does not exist.', 'tx');
      label(svg, 24, 158, 'The read of online throws. The summary stays loading....', 'tbad');
      label(svg, 24, 186, 'i < list.length writes 3 of 4 online.', 'tok');
    });
  };

  W.devconsoles = function (args) {
    const a = args || {};
    const id = a.id || 'lab-devtools-consoles';
    const root = V.card(a.title || 'The same broken page', a.about || 'Step the loop.');
    root.append(note('Simplified model. The Chrome line is a capture. The book drawer is not Chrome.'));
    let i = 0;
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Loop step and console line');
    const devices = ['router', 'pi', 'nas', 'printer'];
    function draw() {
      const item = i < devices.length ? devices[i] : 'undefined';
      ev.textContent = 'Summary: loading...\ni: ' + i + '\nlist[i]: ' + item + '\nChrome: TypeError: Cannot read properties of undefined (reading \'online\') at app.js:12:17';
    }
    V.button(controls, 'Step the loop', function () { i = Math.min(i + 1, 4); draw(); });
    const cause = [
      { v: 'summary', text: 'render never runs, because the summary starts as loading...', ok: false, msg: 'The summary is written only after countOnline returns. Look at the loop bound.' },
      { v: 'loop', text: 'The loop reads past the last device', ok: true },
      { v: 'line', text: 'The Chrome error line is the cause', ok: false, msg: 'The error line is the evidence. The loop bound is the cause.' },
    ];
    const change = [
      { v: 'bound', text: 'Change i <= list.length to i < list.length', ok: true },
      { v: 'text', text: 'Change only the summary line', ok: false, msg: 'Changing the summary line leaves the loop as it is.' },
      { v: 'copy', text: 'Copy the error line into the change', ok: false, msg: 'Copying the error line does not say what to edit.' },
    ];
    const form = h('div', { class: 'wave-form' });
    const causeIn = field(form, id, 'cause', 'What caused loading...', 'choice', cause);
    const changeIn = field(form, id, 'change', 'What to change', 'choice', change);
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (i < 4) { setResult(out, 'Step the loop to i = 4, then check.', 'bad'); return; }
      const msgs = [
        gradeChoice(causeIn, cause, 'What caused loading... is empty. Choose an answer, then check again.'),
        gradeChoice(changeIn, change, 'What to change is empty. Choose an answer, then check again.'),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'The loop reads past the last device. Change the bound to i < list.length.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.devcors = function (args) {
    const a = args || {};
    const id = a.id || 'lab-devtools-cors';
    const root = V.card(a.title || 'The other server answered', a.about || 'Read the response headers.');
    root.append(note('Simplified model. Both URLs are HTTP.'));
    let headers = false;
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Cross-origin response');
    function draw() {
      ev.textContent = 'Page: http://127.0.0.1:8777\nRequest: http://127.0.0.1:8778/data.json\nOther server: 200 {"ok":true}\nBrowser: the page failed' + (headers ? '\nResponse headers: no Access-Control-Allow-Origin' : '\nOpen the response headers.');
    }
    V.button(controls, 'Show the response headers', function () { headers = true; draw(); });
    const why = [
      { v: 'silent', text: 'The other server did not answer', ok: false, msg: 'The other server’s card shows 200, and this page still failed. Look at the missing header.' },
      { v: 'hidden', text: 'The browser hid the body', ok: true },
      { v: 'read', text: 'Status 200 means this page already read the JSON', ok: false, msg: 'Status 200 is not permission for this page to read the body.' },
    ];
    const send = [
      { v: 'again', text: 'The same 200 and body again', ok: false, msg: 'The other server already sent that body. The page still could not read it.' },
      { v: 'mixed', text: 'A mixed-content warning', ok: false, msg: 'Both URLs in this lab are HTTP. Look at the missing CORS header.' },
      { v: 'header', text: 'Access-Control-Allow-Origin for this page', ok: true },
    ];
    const form = h('div', { class: 'wave-form' });
    const whyIn = field(form, id, 'why', 'Why the page failed', 'choice', why);
    const sendIn = field(form, id, 'must-send', 'What the other server must send', 'choice', send);
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!headers) { setResult(out, 'Show the response headers, then check.', 'bad'); return; }
      const msgs = [
        gradeChoice(whyIn, why, 'Why the page failed is empty. Choose an answer, then check again.'),
        gradeChoice(sendIn, send, 'What the other server must send is empty. Choose an answer, then check again.'),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'The browser hid the body. The other server must send Access-Control-Allow-Origin.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.devedit = function (args) {
    const a = args || {};
    const id = a.id || 'lab-devtools-edit';
    const root = V.card(a.title || 'The edit disappears', a.about || 'Edit the heading, then reload.');
    root.append(note('Simplified model. The heading is the live page. Reload reads the file again.'));
    let heading = 'Router status', edited = false, reloaded = false;
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Heading before and after reload');
    function draw() {
      ev.textContent = 'Heading now: ' + heading + '\nEdited: ' + (edited ? 'yes' : 'no') + '\nReloaded: ' + (reloaded ? 'yes' : 'no');
    }
    V.button(controls, 'Edit the heading', function () { heading = 'Lab router'; edited = true; reloaded = false; draw(); });
    V.button(controls, 'Reload', function () { heading = 'Router status'; reloaded = true; draw(); });
    const form = h('div', { class: 'wave-form' });
    const before = field(form, id, 'before-reload', 'Heading after the edit', 'text');
    const after = field(form, id, 'after-reload', 'Heading after reload', 'text');
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!edited || !reloaded) { setResult(out, 'Edit the heading, then reload, then check.', 'bad'); return; }
      const msgs = [
        gradeText(before, ['lab router'], 'The before-reload box is wrong. The heading card still shows the edit.', []),
        gradeText(after, ['router status', 'gone', 'the original heading', 'the file did not change'], 'The after-reload box is wrong. Reload puts the original heading back.', [
          { match: ['lab router'], msg: 'The after-reload box is wrong. Reload puts the original heading back.' },
        ]),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'The edit is visible before reload and gone after it. The file did not change.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.devsummary = function (args) {
    const a = args || {};
    const id = a.id || 'lab-devtools-summary';
    const root = V.card(a.title || 'Why the summary stays loading', a.about || 'Step the loop, then run the fixed bound.');
    root.append(note('Simplified model. The four devices match the shipped app.js.'));
    let i = 0, fixed = false;
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Loop index and summary');
    function draw() {
      if (fixed) ev.textContent = 'Bound: i < list.length\nrouter online: true\npi online: true\nnas online: false\nprinter online: true';
      else ev.textContent = 'i: ' + i + '\nlist length: 4\nlist[i]: ' + (i < 4 ? 'a device' : 'undefined') + '\nSummary: loading...';
    }
    V.button(controls, 'Step i', function () { fixed = false; i = Math.min(i + 1, 4); draw(); });
    V.button(controls, 'Run i < list.length', function () { fixed = true; draw(); });
    const form = h('div', { class: 'wave-form' });
    const itemOpts = [
      { v: 'printer', text: 'printer', ok: false, msg: 'The list[i] box is wrong. When i is 4 the list has no item 4.' },
      { v: 'undefined', text: 'undefined', ok: true },
      { v: 'device', text: 'a device', ok: false, msg: 'The list[i] box is wrong. Look at the evidence when i is 4.' },
    ];
    const len = field(form, id, 'length', 'List length', 'text');
    const item = field(form, id, 'item', 'list[i] when i is 4', 'choice', itemOpts);
    const summary = field(form, id, 'summary', 'Summary after the fixed loop', 'text');
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (i < 4 || !fixed) { setResult(out, 'Step to the throw, then run the fixed loop, then check.', 'bad'); return; }
      const msgs = [
        gradeText(len, ['4'], 'The length box is wrong. Count the devices in app.js.', [
          { match: ['3', '5'], msg: 'The length box is wrong. Count the devices in app.js.' },
        ]),
        gradeChoice(item, itemOpts, 'The list[i] choice is empty. Choose an answer, then check again.'),
        gradeText(summary, ['3 of 4 online'], 'The summary box is wrong. Count the devices marked online after the fixed loop.', [
          { match: ['3 of 4', '3/4'], msg: 'The summary box is short. Write the count and the word online, as the page does.' },
          { match: ['loading...', 'loading'], msg: 'Changing only the summary line leaves the loop as it is.' },
        ]),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'The list length is 4. When i is 4, list[i] is undefined. The fixed loop writes 3 of 4 online.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.devcache = function (args) {
    const a = args || {};
    const id = a.id || 'lab-devtools-cache';
    const root = V.card(a.title || 'First load and revalidation', a.about || 'Show the first load and the reload.');
    root.append(note('Simplified model of the captured rows for app.js.'));
    let first = false, second = false;
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Two requests for app.js');
    function draw() {
      const lines = [];
      if (first) lines.push('200 text/javascript 675');
      if (second) lines.push('304 0');
      ev.textContent = lines.join('\n') || 'No request shown yet.';
    }
    V.button(controls, 'First load', function () { first = true; draw(); });
    V.button(controls, 'Reload', function () { second = true; draw(); });
    const means = [
      { v: 'fail', text: 'The file failed, because the second size is 0', ok: false, msg: 'A 304 is not a failed download. Read the second row.' },
      { v: 'again', text: 'The server sent the whole file again', ok: false, msg: 'The second row has no body. The browser already had the file.' },
      { v: 'reval', text: 'A revalidation with no body', ok: true },
    ];
    const failed = [
      { v: 'status', text: 'Yes, because the status is not 200', ok: false, msg: 'Read the second row, then say what it means for the download.' },
      { v: 'no', text: 'No', ok: true },
      { v: 'console', text: 'Yes, because the Console is empty', ok: false, msg: 'An empty Console does not mean the download failed.' },
    ];
    const form = h('div', { class: 'wave-form' });
    const meansIn = field(form, id, 'second-response', 'What the second response means', 'choice', means);
    const failIn = field(form, id, 'did-it-fail', 'Did the file fail', 'choice', failed);
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!first || !second) { setResult(out, 'Show the first load and the reload, then check.', 'bad'); return; }
      const msgs = [
        gradeChoice(meansIn, means, 'What the second response means is empty. Choose an answer, then check again.'),
        gradeChoice(failIn, failed, 'Did the file fail is empty. Choose an answer, then check again.'),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'The second response is a revalidation. The file did not fail.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.devhar = function (args) {
    const a = args || {};
    const id = a.id || 'lab-devtools-har';
    const root = V.card(a.title || 'What the HAR leaves out', a.about || 'Open the sanitised note.');
    root.append(note('Simplified model. The export on this card is a labelled example.'));
    let opened = false;
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Sanitised HAR note');
    function draw() {
      ev.textContent = opened
        ? 'A default sanitised HAR leaves out Cookie, Set-Cookie and Authorization.\nURLs and bodies can still be in the file.'
        : 'The sanitised note is closed.';
    }
    V.button(controls, 'Open the sanitised note', function () { opened = true; draw(); });
    const next = [
      { v: 'publish', text: 'Publish it, because those three headers are gone', ok: false, msg: 'A sanitised HAR is still not safe to publish.' },
      { v: 'copy', text: 'Copy the three header names and stop', ok: false, msg: 'Copying the three header names does not say whether the file is safe to share.' },
      { v: 'check', text: 'Do not publish until URLs and bodies are checked', ok: true },
    ];
    const why = [
      { v: 'empty', text: 'The sanitised export holds no page data', ok: false, msg: 'Leaving cookies and Authorization out is not a publish check.' },
      { v: 'secrets', text: 'The export can still hold URLs and bodies', ok: true },
      { v: 'status', text: 'A HAR is only a status list', ok: false, msg: 'The export can still hold bodies. Look at what the sanitised note leaves in.' },
    ];
    const form = h('div', { class: 'wave-form' });
    const nextIn = field(form, id, 'what-next', 'What to do next', 'choice', next);
    const whyIn = field(form, id, 'why-not-enough', 'Why the header list is not enough', 'choice', why);
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!opened) { setResult(out, 'Open the sanitised note, then check.', 'bad'); return; }
      const msgs = [
        gradeChoice(nextIn, next, 'What to do next is empty. Choose an answer, then check again.'),
        gradeChoice(whyIn, why, 'Why the header list is not enough is empty. Choose an answer, then check again.'),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'Do not publish the HAR until the URLs and bodies have been checked.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.devcookie = function (args) {
    const a = args || {};
    const id = a.id || 'lab-devtools-cookie';
    const root = V.card(a.title || 'The cookie the script cannot read', a.about || 'Compare document.cookie with the cookie list.');
    root.append(note('Simplified model of the cookie rule. The names are teaching names.'));
    let view = '';
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Cookie views');
    function draw() {
      if (view === 'script') ev.textContent = 'document.cookie: lab=ok';
      else if (view === 'list') ev.textContent = 'Cookie list: lab=ok\nCookie list: session=hidden HttpOnly';
      else ev.textContent = 'Choose a view.';
    }
    V.button(controls, 'Show document.cookie', function () { view = 'script'; draw(); });
    V.button(controls, 'Show the cookie list', function () { view = 'list'; draw(); });
    let sawScript = false, sawList = false;
    controls.addEventListener('click', function (e) {
      if (e.target && e.target.textContent === 'Show document.cookie') sawScript = true;
      if (e.target && e.target.textContent === 'Show the cookie list') sawList = true;
    });
    const form = h('div', { class: 'wave-form' });
    const missingOpts = [
      { v: 'no', text: 'No. A missing name means the cookie was not stored', ok: false, msg: 'A cookie missing from document.cookie can still be stored.' },
      { v: 'script', text: 'Only if document.cookie shows it', ok: false, msg: 'That choice uses the script view alone. Compare the two views.' },
      { v: 'yes', text: 'Yes. It can still be stored', ok: true },
    ];
    const script = field(form, id, 'document-cookie', 'What document.cookie shows', 'text');
    const list = field(form, id, 'cookie-list', 'What the cookie list shows', 'text');
    const missing = field(form, id, 'missing', 'Was the missing cookie stored', 'choice', missingOpts);
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!sawScript || !sawList) { setResult(out, 'Show document.cookie and the cookie list, then check.', 'bad'); return; }
      const msgs = [
        gradeText(script, ['lab=ok', 'the readable cookie', 'lab'], 'The document.cookie box is wrong. That string shows only cookies scripts can read.', [
          { match: ['session=hidden', 'both', 'httponly'], msg: 'The document.cookie box is wrong. That string shows only cookies scripts can read.' },
        ]),
        cookieList(list),
        gradeChoice(missing, missingOpts, 'Was the missing cookie stored is empty. Choose an answer, then check again.'),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'document.cookie shows the readable cookie. The cookie list shows the HttpOnly cookie as well.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.devstores = function (args) {
    const a = args || {};
    const id = a.id || 'lab-devtools-stores';
    const root = V.card(a.title || 'Three stores, two browsers', a.about || 'Open IndexedDB and the cache.');
    root.append(note('Simplified model. Chrome’s panel is Application. Safari’s tab is Storage.'));
    let view = '';
    let sawDb = false, sawCache = false;
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Store view');
    function draw() {
      const lines = ['Page line: indexedDB pi | cache cached-app'];
      if (view === 'db') lines.push('IndexedDB router: pi');
      if (view === 'cache') lines.push('Cache lab-cache: cached-app');
      if (view === 'local') lines.push('Local Storage: no pi');
      if (view === 'worker') lines.push('Service worker scope: http://127.0.0.1:8790/');
      ev.textContent = lines.join('\n');
    }
    V.button(controls, 'Open IndexedDB', function () { view = 'db'; sawDb = true; draw(); });
    V.button(controls, 'Open the cache', function () { view = 'cache'; sawCache = true; draw(); });
    V.button(controls, 'Open Local Storage', function () { view = 'local'; draw(); });
    V.button(controls, 'Show the worker', function () { view = 'worker'; draw(); });
    const where = [
      { v: 'local', text: 'Local Storage, because the page line mentions storage', ok: false, msg: 'Open IndexedDB, not Local Storage.' },
      { v: 'cache', text: 'Only in the cache named on the page line', ok: false, msg: 'The cache holds cached-app. pi is the database value.' },
      { v: 'idb', text: 'IndexedDB', ok: true },
    ];
    const next = [
      { v: 'leave', text: 'Leave the worker, because the check is finished', ok: false, msg: 'Remove the test service worker after the check.' },
      { v: 'clear', text: 'Clear Local Storage and leave the worker', ok: false, msg: 'The leftover worker is the thing that can serve an old file.' },
      { v: 'unreg', text: 'Unregister the worker', ok: true },
    ];
    const form = h('div', { class: 'wave-form' });
    const whereIn = field(form, id, 'where-pi', 'Where pi is stored', 'choice', where);
    const nextIn = field(form, id, 'what-next', 'What to do with the worker', 'choice', next);
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!sawDb || !sawCache) { setResult(out, 'Open IndexedDB and the cache, then check.', 'bad'); return; }
      const msgs = [
        gradeChoice(whereIn, where, 'Where pi is stored is empty. Choose an answer, then check again.'),
        gradeChoice(nextIn, next, 'What to do with the worker is empty. Choose an answer, then check again.'),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'pi is in IndexedDB. Unregister the worker after the check.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };

  W.devlong = function (args) {
    const a = args || {};
    const id = a.id || 'lab-devtools-longtask';
    const root = V.card(a.title || 'Find the long task', a.about || 'Run the observer.');
    root.append(note('Simplified model. Chrome’s observer line is a capture.'));
    let ran = false;
    const controls = h('div', { class: 'wave-controls' });
    const ev = evidence('Long-task observer');
    function draw() {
      ev.textContent = ran
        ? 'The page blocked the main thread.\nThe observer reported one long task of 80 ms.\nLabelled Safari line: no long task reported'
        : 'The observer has not run.';
    }
    V.button(controls, 'Run the observer', function () { ran = true; draw(); });
    const safari = [
      { v: 'proof', text: 'The labelled Safari line proves there was no long task', ok: false, msg: 'A missing observer report is not proof that the loop was short. Look at what the Safari line actually says.' },
      { v: 'short', text: 'The duration is under the 50 ms line', ok: false, msg: 'That choice treats the task as short. Compare the observer duration with the 50 ms line.' },
      { v: 'notproof', text: 'The Safari line is not proof that Safari has no long tasks', ok: true },
    ];
    const form = h('div', { class: 'wave-form' });
    const dur = field(form, id, 'duration', 'How many milliseconds over the 50 ms line', 'text');
    const safariIn = field(form, id, 'safari-line', 'What the Safari line proves', 'choice', safari);
    const out = resultBox();
    const row = h('div', { class: 'wave-row' });
    V.button(row, 'Check', function () {
      if (!ran) { setResult(out, 'Run the observer, then check.', 'bad'); return; }
      const msgs = [
        gradeText(dur, ['30', '30 ms'], 'That box asks how many milliseconds are over the 50 ms line. Compare the observer duration with that line.', [
          { match: ['80', '80 ms', 'long tasks ms: 80'], msg: 'That figure is the observer duration. The box asks how many milliseconds are over the 50 ms line.' },
          { match: ['50', 'under 50'], msg: '50 ms is the long-task line. The box asks how far the task went past that line.' },
        ]),
        gradeChoice(safariIn, safari, 'What the Safari line proves is empty. Choose an answer, then check again.'),
      ].filter(Boolean);
      if (msgs.length) setResult(out, msgs.join(' '), 'bad');
      else setResult(out, 'The task is 30 ms over the 50 ms line. The Safari line is not proof of a short loop.', 'ok');
    }, true);
    root.append(controls, ev, form, row, out);
    draw();
    return root;
  };
})();
