/* Cloudflare labs and drawings. Labs are teaching models. Drawings have no controls. */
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

  W.cfcachefig = function () {
    return fig('A cache HIT beside a miss that reaches the origin', 'A HIT stops at the cache. A miss goes on to the origin.',
      'A cache HIT stopping at the cache and a miss continuing to the origin', '0 0 760 230', function (svg) {
        panel(svg, 16, 14, 728, 94, 'panel', 'sok w2');
        label(svg, 32, 36, 'HIT: answered from the copy', 'tok');
        panel(svg, 32, 48, 130, 44, 'a', 'sink w2');
        label(svg, 97, 75, 'visitor', 'tp mid');
        arrow(svg, 166, 70, 230, 70, 'sok');
        panel(svg, 236, 48, 174, 44, 'ok', 'sink w2');
        label(svg, 323, 75, 'cache (HIT)', 'tp mid');
        label(svg, 485, 65, 'stops at cache', 'tok mid');
        label(svg, 485, 85, 'origin not asked', 'tx mid');
        panel(svg, 560, 48, 168, 44, 'mu', 'smu3 w2 dash');
        label(svg, 644, 75, 'origin', 'tb mid');

        panel(svg, 16, 122, 728, 94, 'panel', 'sa w2');
        label(svg, 32, 144, 'miss: goes on to the origin', 'ta');
        panel(svg, 32, 156, 130, 44, 'a', 'sink w2');
        label(svg, 97, 183, 'visitor', 'tp mid');
        arrow(svg, 166, 178, 230, 178, 'sa');
        panel(svg, 236, 156, 174, 44, 'panel', 'smu3 w2');
        label(svg, 323, 183, 'cache (miss)', 'tb mid');
        arrow(svg, 414, 178, 554, 178, 'sa');
        label(svg, 484, 168, 'asks origin', 'ta mid');
        panel(svg, 560, 156, 168, 44, 'panel', 'sa w2');
        label(svg, 644, 183, 'origin', 'tb mid');
      });
  };
  W.cftunnelfig = function () {
    return fig('Tunnel is an outbound line', 'The origin opens the connection outward to Cloudflare, and the visitor comes in to Cloudflare.',
      'A visitor coming in to Cloudflare and an origin opening an outbound Tunnel connection to Cloudflare', '0 0 760 210', function (svg) {
        panel(svg, 20, 42, 184, 126, 'a', 'sink w2');
        label(svg, 112, 84, 'visitor', 'tp mid');
        label(svg, 112, 114, 'comes in to', 'tp mid');
        label(svg, 112, 140, 'Cloudflare', 'tp mid');
        arrow(svg, 208, 105, 280, 105, 'sa');
        label(svg, 244, 92, 'in', 'ta mid');
        panel(svg, 286, 42, 188, 126, 'ok', 'sink w2');
        label(svg, 380, 84, 'Cloudflare', 'tp mid');
        label(svg, 380, 114, 'waits on the', 'tp mid');
        label(svg, 380, 140, 'outbound line', 'tp mid');
        arrow(svg, 550, 105, 480, 105, 'sok');
        label(svg, 515, 92, 'outward', 'tok mid');
        panel(svg, 556, 42, 184, 126, 'panel', 'smu3 w2');
        label(svg, 648, 84, 'origin', 'tb mid');
        label(svg, 648, 114, 'opens outward', 'tx mid');
        label(svg, 648, 140, 'inbound door shut', 'tx mid');
      });
  };

  W.cfns = function (args) {
    const shell = labShell(args, 'Nameserver lookup and address lookup', 'Choose the NS lookup or the A lookup. The selected answer appears at once.', 'Choose a lookup. The recorded answer appears at once.');
    const id = shell.a.id || 'lab-cf-ns';
    let kind = '';
    const controls = h('div', { class: 'wave-controls' });
    V.select(controls, 'Lookup', [['', 'Choose'], ['ns', 'NS example.com'], ['a', 'A example.com']], function (v) { kind = v; draw(); }, '');
    const ev = evidence('Recorded dig answer');
    function draw() {
      if (!kind) { ev.textContent = 'Choose the NS lookup or the A lookup.'; return; }
      ev.textContent = kind === 'ns'
        ? 'NS example.com\nhera.ns.cloudflare.com.\nelliott.ns.cloudflare.com.\nThese nameservers answer for example.com.'
        : 'A example.com\n172.66.147.243\n104.20.23.154\nThe lookup returns addresses. It has no proxy field.';
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'yes', text: 'Yes. Cloudflare nameservers answer for every zone.', ok: false, msg: 'Look at the NS answer. It names the servers for example.com.' },
      { v: 'no', text: 'No. Nameservers answer for their own zone.', ok: true },
      { v: 'a', text: 'Yes, if the second zone uses the same A addresses.', ok: false, msg: 'An A address does not choose the nameserver. Look at the NS lookup.' },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'A second zone has its own nameservers. Do the example.com nameservers answer for that second zone?', function () { return !!kind; }, 'No. Nameservers answer for their own zone.', id);
    draw();
    return shell.root;
  };

  W.cfproxy = function (args) {
    const shell = labShell(args, 'A proxied name and a DNS-only name', 'Choose the proxied name or the DNS-only name. The answer appears at once.', 'Choose a name. The DNS answer appears at once.');
    const id = shell.a.id || 'lab-cf-proxy';
    let kind = '';
    const controls = h('div', { class: 'wave-controls' });
    V.select(controls, 'Name', [['', 'Choose'], ['proxied', 'proxied name'], ['dns', 'DNS-only name']], function (v) { kind = v; draw(); }, '');
    const ev = evidence('DNS answer for the chosen name');
    function draw() {
      if (!kind) { ev.textContent = 'Choose the proxied name or the DNS-only name.'; return; }
      ev.textContent = kind === 'proxied'
        ? 'Proxied name\nDNS answer: Cloudflare anycast addresses\nThe visitor reaches Cloudflare first.'
        : 'DNS-only name\nDNS answer: the origin address\nThe visitor is handed the origin address.';
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'origin', text: 'The origin address.', ok: true },
      { v: 'cf', text: 'Cloudflare first.', ok: false, msg: 'Choose DNS-only name and read the DNS answer lines in the evidence box.' },
      { v: 'both', text: 'Both, because every name is proxied.', ok: false, msg: 'Compare the two options in the Name menu. Only the proxied name sends the visitor to Cloudflare first.' },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'A new name is DNS-only. Does the visitor reach the origin address, or Cloudflare first?', function () { return !!kind; }, 'The visitor reaches the origin address.', id);
    draw();
    return shell.root;
  };

  W.cfrecord = function (args) {
    const shell = labShell(args, 'Which record types can be proxied', 'Choose a record type, or the mixed A-record name. The result appears at once.', 'Choose a record. The proxy result appears at once.');
    const id = shell.a.id || 'lab-cf-record';
    let kind = '';
    const controls = h('div', { class: 'wave-controls' });
    V.select(controls, 'Record', [
      ['', 'Choose'], ['A', 'A'], ['AAAA', 'AAAA'], ['CNAME', 'CNAME'], ['MX', 'MX'], ['TXT', 'TXT'], ['mixed', 'mixed A-record name'],
    ], function (v) { kind = v; draw(); }, '');
    const ev = evidence('Proxy result for the chosen record');
    function draw() {
      const lines = {
        A: 'A can be proxied.',
        AAAA: 'AAAA can be proxied.',
        CNAME: 'CNAME can be proxied.',
        MX: 'MX is always DNS-only.',
        TXT: 'TXT is always DNS-only.',
        mixed: 'Two A records share one name. One is proxied. Both are treated as proxied.',
      };
      ev.textContent = kind ? lines[kind] : 'Choose a record type, or the mixed A-record name.';
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'yes', text: 'Yes. Every record on a proxied name is proxied.', ok: false, msg: 'Look at the MX result. MX stays DNS-only.' },
      { v: 'cname', text: 'Yes, if the name also has a CNAME.', ok: false, msg: 'The question names an A record and an MX record. Look at the MX result.' },
      { v: 'no', text: 'No. MX is always DNS-only.', ok: true },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'A name has one A record and one MX record. The A record is proxied. Is the MX record proxied?', function () { return !!kind; }, 'No. MX is always DNS-only.', id);
    draw();
    return shell.root;
  };

  W.cftls = function (args) {
    const shell = labShell(args, 'TLS mode and the origin certificate', 'Choose the mode and the origin certificate. The cited result appears at once.', 'Choose a mode and a certificate. The result appears at once.');
    const id = shell.a.id || 'lab-cf-tls';
    let mode = 'auto', cert = 'valid';
    const controls = h('div', { class: 'wave-controls' });
    V.select(controls, 'Mode', [['auto', 'Automatic SSL/TLS'], ['flex', 'Flexible'], ['full', 'Full'], ['strict', 'Full (strict)']], function (v) { mode = v; draw(); }, 'auto');
    V.select(controls, 'Origin certificate', [['valid', 'valid'], ['expired', 'expired']], function (v) { cert = v; draw(); }, 'valid');
    const ev = evidence('What the cited mode page says');
    function draw() {
      const text = {
        auto: 'Automatic SSL/TLS is the default. It chooses a mode for the origin.',
        flex: 'Flexible encrypts the visitor hop and uses HTTP to the origin.',
        full: 'Full encrypts the hop to the origin and does not validate the origin certificate.',
        strict: 'Full (strict) validates the certificate, a trusted CA and the hostname.',
      };
      let line = text[mode];
      if (mode === 'full' && cert === 'expired') line += ' An expired origin certificate is not refused by this mode.';
      if (mode === 'strict' && cert === 'expired') line += ' An expired origin certificate fails this check.';
      if (cert === 'valid') line += ' The chosen certificate is valid.';
      else line += ' The chosen certificate is expired.';
      ev.textContent = line;
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'no', text: 'No. Full does not validate the origin certificate.', ok: true },
      { v: 'yes', text: 'Yes. Full refuses an expired certificate.', ok: false, msg: 'Look at the Full result. It says this mode does not validate the origin certificate.' },
      { v: 'strict', text: 'Yes, because every encrypted mode validates the certificate.', ok: false, msg: 'Look at Full and at Full (strict). They do not make the same check.' },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'The mode is Full, and the origin certificate is expired. Does this mode refuse the origin?', function () { return true; }, 'No. Full does not validate the origin certificate.', id);
    draw();
    return shell.root;
  };

  W.cfrate = function (args) {
    const shell = labShell(args, 'A request limit', 'Set the limit, then step the requests. Allow or block appears at once.', 'Set the limit, then step the requests. Each request shows allow or block at once.');
    const id = shell.a.id || 'lab-cf-rate';
    let limit = 2, seen = 0;
    const controls = h('div', { class: 'wave-controls' });
    V.select(controls, 'Limit', [['2', '2'], ['3', '3']], function (v) { limit = Number(v); seen = 0; draw(); }, '2');
    V.button(controls, 'Send the next request', function () { seen += 1; draw(); });
    const ev = evidence('Allow or block for each request');
    function draw() {
      const lines = ['Limit: ' + limit];
      for (let i = 1; i <= seen; i++) lines.push('Request ' + i + ': ' + (i <= limit ? 'allow' : 'block'));
      if (!seen) lines.push('Send a request to see allow or block.');
      ev.textContent = lines.join('\n');
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: '3', text: 'Request 3.', ok: false, msg: 'Look at the stepped requests. The limit counts the requests that are allowed.' },
      { v: '4', text: 'Request 4.', ok: true },
      { v: '1', text: 'Request 1.', ok: false, msg: 'The first request is inside the limit. Look at the allow lines.' },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'The limit is 3. Which request is the first one blocked?', function () { return seen > 0; }, 'Request 4 is the first one blocked when the limit is 3.', id);
    draw();
    return shell.root;
  };

  W.cftunnel = function (args) {
    const shell = labShell(args, 'Which side starts the connection', 'Choose an inbound port or outbound cloudflared. The side that starts appears at once.', 'Choose a path. The side that starts the connection appears at once.');
    const id = shell.a.id || 'lab-cf-tunnel';
    let kind = '';
    const controls = h('div', { class: 'wave-controls' });
    V.select(controls, 'Path', [['', 'Choose'], ['in', 'inbound port'], ['out', 'outbound cloudflared']], function (v) { kind = v; draw(); }, '');
    const ev = evidence('Which side starts the connection');
    function draw() {
      if (!kind) { ev.textContent = 'Choose an inbound port or outbound cloudflared.'; return; }
      ev.textContent = kind === 'in'
        ? 'Inbound port\nThe visitor side starts the connection.\nThe origin must accept that inbound connection.'
        : 'Outbound cloudflared\nThe origin starts the connection outward.\nThe inbound door can stay shut.';
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'yes', text: 'Yes. A shut inbound port is enough.', ok: false, msg: 'Choose outbound cloudflared in the Path menu and read the line that says which side starts the connection.' },
      { v: 'dns', text: 'Yes, if the name is proxied.', ok: false, msg: 'A proxied name does not replace the outbound connection. Choose outbound cloudflared and read the evidence lines.' },
      { v: 'no', text: 'No. Tunnel needs the outbound connection.', ok: true },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'The origin opens no outbound connection, and the inbound port stays shut. Can a visitor reach the origin through Tunnel?', function () { return !!kind; }, 'No. Tunnel needs the outbound connection.', id);
    draw();
    return shell.root;
  };

  W.cfstore = function (args) {
    const shell = labShell(args, 'KV, R2 or D1', 'Choose the need. The product that fits appears at once.', 'Choose a need. The product appears at once.');
    const id = shell.a.id || 'lab-cf-store';
    let need = '';
    const controls = h('div', { class: 'wave-controls' });
    V.select(controls, 'Need', [['', 'Choose'], ['kv', 'a short value'], ['r2', 'an object'], ['d1', 'rows read with SQL']], function (v) { need = v; draw(); }, '');
    const ev = evidence('Product that fits the need');
    function draw() {
      const lines = { kv: 'A short value fits KV.', r2: 'An object fits R2.', d1: 'Rows read with SQL fit D1.' };
      ev.textContent = need ? lines[need] : 'Choose the need.';
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'd1', text: 'D1.', ok: true },
      { v: 'kv', text: 'KV.', ok: false, msg: 'Choose a short value in the Need menu and read its evidence line. SQL rows are a different need.' },
      { v: 'r2', text: 'R2.', ok: false, msg: 'Choose an object in the Need menu and read its evidence line. A table of rows is a different need.' },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'The need is a table of rows read with SQL. Which product fits?', function () { return !!need; }, 'D1 holds relational rows.', id);
    draw();
    return shell.root;
  };

  W.cfcache = function (args) {
    const shell = labShell(args, 'A supplied cache response', 'Choose a supplied response. The headers and the origin log appear at once.', 'Choose a supplied response. The headers appear at once.');
    const id = shell.a.id || 'lab-cf-cache';
    let kind = '';
    const controls = h('div', { class: 'wave-controls' });
    V.select(controls, 'Response', [['', 'Choose'], ['first', 'first /item'], ['second', 'second /item']], function (v) { kind = v; draw(); }, '');
    const ev = evidence('Headers and origin log');
    function draw() {
      if (!kind) { ev.textContent = 'Choose a supplied response.'; return; }
      ev.textContent = kind === 'first'
        ? 'Body: origin body\nCF-Cache-Status: absent\nAge: absent\norigin saw /item'
        : 'Body: origin body\nCF-Cache-Status: HIT\nAge: 0\norigin log: no new line';
    }
    const form = h('div', { class: 'wave-form' });
    const opts = [
      { v: 'origin', text: 'The origin.', ok: false, msg: 'Look at the origin log. A new line would mean the origin was asked.' },
      { v: 'cache', text: 'The cache.', ok: true },
      { v: 'worker', text: 'The Worker, because every local reply comes from the Worker.', ok: false, msg: 'The Worker can return a stored copy. Look at HIT and at the origin log.' },
    ];
    shell.root.append(controls, ev);
    finish(shell.root, form, opts, 'A later response has CF-Cache-Status: HIT and Age, and the origin log has no new line. Where did it come from?', function () { return !!kind; }, 'It came from the cache.', id);
    draw();
    return shell.root;
  };
})();
