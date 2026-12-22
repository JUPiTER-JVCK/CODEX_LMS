/* threatlab  a small web shop drawn as a data-flow diagram: choose a part, read what can go wrong there (STRIDE), switch controls on
   detectlab  one day of login events, three attackers hidden in it, and a rule to tune */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, s = V.s, W = window.__widgets;

  /* ---------- threat modelling ---------- */
  const NAMES = { S: 'Spoofing', T: 'Tampering', R: 'Repudiation', I: 'Information disclosure', D: 'Denial of service', E: 'Elevation of privilege' };
  const APPLIES = { person: 'SR', process: 'STRIDE', store: 'TRID', flow: 'TID' };
  const PARTS = {
    customer: { type: 'person', name: 'Customer', x: 70, y: 78 },
    admin: { type: 'person', name: 'Support staff', x: 70, y: 252 },
    web: { type: 'process', name: 'Shop web app', x: 330, y: 78 },
    api: { type: 'process', name: 'Support tool', x: 330, y: 252 },
    db: { type: 'store', name: 'Orders database', x: 590, y: 165 },
    logs: { type: 'store', name: 'Log files', x: 590, y: 290 },
    f1: { type: 'flow', name: 'Customer → web app', from: 'customer', to: 'web' },
    f2: { type: 'flow', name: 'Staff → support tool', from: 'admin', to: 'api' },
    f3: { type: 'flow', name: 'Web app → database', from: 'web', to: 'db' },
    f4: { type: 'flow', name: 'Support tool → database', from: 'api', to: 'db' },
    f5: { type: 'flow', name: 'Support tool → logs', from: 'api', to: 'logs' }
  };
  // part, letter, what could happen, risk 1..9, which control answers it
  const THREATS = [
    ['customer', 'S', 'Somebody logs in with a password leaked from another site.', 9, 'passkeys'],
    ['customer', 'R', 'A customer denies having placed an order, and nothing shows otherwise.', 3, 'audit'],
    ['admin', 'S', 'A phished support password opens every customer’s record.', 9, 'passkeys'],
    ['admin', 'R', 'Someone in support reads a neighbour’s orders, and nobody can say who it was.', 6, 'audit'],
    ['web', 'S', 'A second site on the same server answers as the shop.', 2, 'tls'],
    ['web', 'T', 'A crafted search field changes the SQL query.', 9, 'params'],
    ['web', 'R', 'Failed payments leave no trace.', 4, 'audit'],
    ['web', 'I', 'Changing the order number in the address shows somebody else’s order.', 9, 'owner'],
    ['web', 'D', 'One client asks for a thousand searches a second.', 6, 'limits'],
    ['web', 'E', 'A form field called role is saved without question.', 7, 'owner'],
    ['api', 'S', 'The tool trusts anything that comes from the office network.', 6, 'passkeys'],
    ['api', 'T', 'An export is edited on its way to accounting.', 3, 'audit'],
    ['api', 'R', 'A refund was made and the tool does not record by whom.', 6, 'audit'],
    ['api', 'I', 'Every support account can export the whole customer list.', 8, 'least'],
    ['api', 'D', 'One heavy report locks the tables of the live shop.', 5, 'limits'],
    ['api', 'E', 'The tool connects to the database as its owner.', 8, 'least'],
    ['db', 'T', 'A script changes prices directly in the database.', 5, 'least'],
    ['db', 'R', 'Rows change and there is no record of the old value.', 4, 'audit'],
    ['db', 'I', 'A backup disk is lost, unencrypted.', 8, 'encrypt'],
    ['db', 'D', 'The disk fills up and the shop stops.', 5, 'limits'],
    ['logs', 'T', 'An intruder deletes the lines about the intrusion.', 6, 'audit'],
    ['logs', 'R', 'Clocks differ by minutes, so events cannot be put in order.', 2, 'audit'],
    ['logs', 'I', 'Session tokens are written to the log in full.', 7, 'encrypt'],
    ['logs', 'D', 'Verbose logging fills the disk during an attack.', 4, 'limits'],
    ['f1', 'T', 'Café Wi-Fi adds a script to the page.', 7, 'tls'],
    ['f1', 'I', 'The session cookie is read off the air.', 8, 'tls'],
    ['f1', 'D', 'The line is flooded from outside.', 5, 'limits'],
    ['f2', 'T', 'Requests are altered on the office network.', 4, 'tls'],
    ['f2', 'I', 'A visitor on the office network reads customer data.', 6, 'tls'],
    ['f2', 'D', 'A looped cable takes the office offline.', 2, null],
    ['f3', 'T', 'Someone inside the network rewrites queries.', 4, 'tls'],
    ['f3', 'I', 'Someone inside the network reads order data.', 5, 'tls'],
    ['f3', 'D', 'All database connections are used up.', 5, 'limits'],
    ['f4', 'T', 'Someone inside the network rewrites queries.', 4, 'tls'],
    ['f4', 'I', 'Someone inside the network reads order data.', 5, 'tls'],
    ['f4', 'D', 'A long report keeps every connection busy.', 4, 'limits'],
    ['f5', 'T', 'Log lines are forged with line breaks in a name.', 4, 'params'],
    ['f5', 'I', 'Logs cross the network in plain text.', 4, 'tls'],
    ['f5', 'D', 'The log server is down and events are dropped.', 3, 'limits']
  ];
  const CONTROLS = [['passkeys', 'Passkeys for customers and staff'], ['owner', 'Check on every request that the order belongs to this user'], ['params', 'Parameterised queries and escaped output'], ['least', 'A narrow database account per program, narrow roles for staff'], ['tls', 'TLS on every connection, inside too'], ['encrypt', 'Encrypted disks and backups, no secrets in logs'], ['audit', 'Append-only audit log on another machine'], ['limits', 'Rate limits, quotas and timeouts']];
  window.__threats = { THREATS, PARTS, APPLIES, CONTROLS };

  W.threatlab = function (args) {
    const a = args || {}, root = V.card(a.title || 'Walk round a small shop', a.about || 'Choose any box, circle, store or arrow. For each kind of part only some of the six STRIDE questions make sense, and each has a concrete answer here. Then decide which controls to build first.');
    const on = new Set(a.on || []), svg = s('svg', { viewBox: '0 0 700 340', class: 'vz-svg tm-svg', role: 'group', 'aria-label': 'Data-flow diagram of the shop' });
    const detail = h('div', { class: 'tm-detail', 'aria-live': 'polite' }), controls = h('fieldset', { class: 'tm-controls' }, [h('legend', { text: 'Controls to build' })]);
    let at = a.part || 'web';
    const wrap = h('div', { class: 'tm-wrap' }, [svg]);
    root.append(wrap);
    const tiles = V.tiles(root, [['open', 'Open threats'], ['top', 'Highest open risk'], ['sum', 'Total open risk'], ['next', 'Best next control']]);
    root.append(h('div', { class: 'tm-two' }, [detail, controls]));
    const table = h('div', { class: 'tw' });
    root.append(h('h5', { text: 'The whole model' }), table);
    CONTROLS.forEach(([id, text]) => V.check(controls, text, on.has(id), v => { v ? on.add(id) : on.delete(id); draw(); }));
    const open = t => !on.has(t[4]), of = id => THREATS.filter(t => t[0] === id), risk = list => list.reduce((m, t) => Math.max(m, open(t) ? t[3] : 0), 0);
    const level = n => n >= 7 ? 'high' : n >= 4 ? 'mid' : n ? 'low' : 'none';
    const defs = s('defs', {}, [s('marker', { id: 'tm-a', viewBox: '0 0 10 10', refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: 'auto-start-reverse' }, [s('path', { d: 'M0 0L10 5L0 10z', class: 'tm-head' })])]);
    const nodes = {};
    svg.append(defs, s('path', { d: 'M200 12V330', class: 'tm-bound' }), s('path', { d: 'M465 12V330', class: 'tm-bound' }), s('text', { x: 194, y: 22, 'text-anchor': 'end', text: 'outside' }), s('text', { x: 206, y: 22, text: 'our servers' }), s('text', { x: 471, y: 22, text: 'data' }));
    const edge = (p, q) => { const dx = q.x - p.x, dy = q.y - p.y, d = Math.hypot(dx, dy), out = n => n.type === 'process' ? 52 : n.type === 'person' ? Math.min(58 / Math.abs(dx / d || 1e-6), 30 / Math.abs(dy / d || 1e-6)) : Math.min(66 / Math.abs(dx / d || 1e-6), 26 / Math.abs(dy / d || 1e-6)); return [p.x + dx / d * out(p), p.y + dy / d * out(p), q.x - dx / d * (out(q) + 4), q.y - dy / d * (out(q) + 4)]; };
    for (const [id, p] of Object.entries(PARTS)) {
      const g = s('g', { class: 'tm-part', tabindex: '0', role: 'button' });
      if (p.type === 'flow') { const [x1, y1, x2, y2] = edge(PARTS[p.from], PARTS[p.to]); g.append(s('path', { d: `M${x1} ${y1}L${x2} ${y2}`, class: 'tm-hit' }), s('path', { d: `M${x1} ${y1}L${x2} ${y2}`, class: 'tm-line', 'marker-end': 'url(#tm-a)' })); p.mx = (x1 + x2) / 2; p.my = (y1 + y2) / 2; }
      else {
        if (p.type === 'person') g.append(s('rect', { x: p.x - 58, y: p.y - 28, width: 116, height: 56, class: 'tm-shape' }));
        if (p.type === 'process') g.append(s('circle', { cx: p.x, cy: p.y, r: 52, class: 'tm-shape' }));
        if (p.type === 'store') g.append(s('rect', { x: p.x - 66, y: p.y - 26, width: 132, height: 52, class: 'tm-fill' }), s('path', { d: `M${p.x - 66} ${p.y - 26}H${p.x + 66}M${p.x - 66} ${p.y + 26}H${p.x + 66}`, class: 'tm-shape' }));
        g.append(s('text', { x: p.x, y: p.y + 4, 'text-anchor': 'middle', class: 'ink', text: p.name }));
      }
      const c = s('circle', { r: 10, class: 'tm-badge', cx: p.type === 'flow' ? p.mx : p.x + (p.type === 'process' ? 40 : 58), cy: p.type === 'flow' ? p.my : p.y - (p.type === 'process' ? 36 : 28) }), n = s('text', { class: 'tm-count', 'text-anchor': 'middle', x: +c.getAttribute('cx'), y: +c.getAttribute('cy') + 4 });
      g.append(c, n);
      g.addEventListener('click', () => { at = id; draw(); });
      g.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); at = id; draw(); } });
      nodes[id] = { g, n };
    }
    Object.entries(PARTS).forEach(([id, p]) => p.type === 'flow' ? svg.insertBefore(nodes[id].g, svg.querySelector('.tm-part')) : svg.append(nodes[id].g));
    function draw() {
      for (const [id, p] of Object.entries(PARTS)) {
        const list = of(id), left = list.filter(open).length;
        nodes[id].g.setAttribute('class', 'tm-part ' + level(risk(list)) + (id === at ? ' on' : ''));
        nodes[id].g.setAttribute('aria-label', p.name + ', ' + left + ' open threats'); nodes[id].g.setAttribute('aria-pressed', String(id === at));
        nodes[id].n.textContent = left || '✓';
      }
      const p = PARTS[at], kind = { person: 'a person or outside system', process: 'a running program', store: 'stored data', flow: 'data on its way' }[p.type];
      detail.replaceChildren(h('h5', { text: p.name }), h('p', { class: 'vz-note', text: 'This is ' + kind + ', so ask about ' + [...APPLIES[p.type]].map(l => NAMES[l].toLowerCase()).join(', ') + '.' }), h('ul', { class: 'tm-list' }, of(at).map(t => h('li', { class: open(t) ? level(t[3]) : 'done' }, [h('b', { text: NAMES[t[1]] }), h('span', { text: t[2] }), h('i', { text: open(t) ? 'risk ' + t[3] + ' of 9' : '✓ answered by: ' + CONTROLS.find(c => c[0] === t[4])[1].replace(/^[A-Z](?=[a-z\s-])/, c => c.toLowerCase()) })]))));
      const left = THREATS.filter(open), best = CONTROLS.filter(c => !on.has(c[0])).map(c => [c[1], left.filter(t => t[4] === c[0]).reduce((x, t) => x + t[3], 0)]).sort((x, y) => y[1] - x[1])[0];
      tiles.set({ open: left.length + ' of ' + THREATS.length, top: risk(THREATS) + ' of 9', sum: left.reduce((x, t) => x + t[3], 0), next: best ? best[0].split(/,| and | for | on /)[0] : 'none left' });
      table.replaceChildren(h('table', { class: 'tm-table' }, [h('thead', {}, [h('tr', {}, [h('th', { scope: 'col', text: 'Part' }), ...Object.entries(NAMES).map(([l, t]) => h('th', { scope: 'col', title: t, text: l }))])]), h('tbody', {}, Object.entries(PARTS).map(([id, q]) => h('tr', {}, [h('td', { text: q.name }), ...Object.keys(NAMES).map(l => { const t = of(id).find(x => x[1] === l); return h('td', { class: 'tm-cell ' + (!t ? '' : open(t) ? level(t[3]) : 'done'), text: !t ? '·' : open(t) ? String(t[3]) : '✓' }); })])))]));
    }
    draw();
    return root;
  };

  /* ---------- detection ---------- */
  const DAY = 1440, HOST = '10.0.0.5';
  /** One simulated day: [minute, source, user, succeeded, story]. Story 0 is ordinary life, 1 to 3 are attacks. */
  function day() {
    const r = V.random(21), out = [], users = ['ari', 'dana', 'ingrid', 'leo', 'mina', 'noor', 'sam', 'tom', 'kim', 'olav', 'pia', 'rune'];
    users.forEach((u, i) => { for (let k = 0; k < 5; k++) { let t = 420 + Math.floor(r() * 620); const slips = r() < 0.35 ? 1 + Math.floor(r() * (i === 7 ? 6 : 3)) : 0; for (let j = 0; j < slips; j++) out.push([t += r() < 0.7 ? 0 : 1, '10.0.1.' + (20 + i), u, false, 0]); out.push([t + 1, '10.0.1.' + (20 + i), u, true, 0]); } });
    for (let t = 5; t < DAY; t += 10) out.push([t, HOST, 'monitor', false, 0]);              // a health check with an expired password
    for (let i = 0; i < 160; i++) out.push([192 + i / 40, '198.51.100.7', 'root', false, 1]);   // brute force: 160 tries in four minutes
    const names = [...users, 'admin', 'test', 'backup', 'guest', 'info', 'sales', 'print', 'scan'];
    names.forEach((u, i) => out.push([560 + i * 14, '203.0.113.40', u, false, 2]));              // password spraying: every account once, slowly
    out.push([1322, '192.0.2.88', 'dana', false, 3], [1323, '192.0.2.88', 'dana', true, 3]);     // a stolen password: two events
    return out.sort((x, y) => x[0] - y[0]);
  }
  const RULES = {
    count: { name: 'Failures from one source', key: e => e[1], value: null },
    user: { name: 'Failures for one account', key: e => e[2], value: null },
    spread: { name: 'Different accounts tried by one source', key: e => e[1], value: e => e[2] }
  };
  /** Alerts of a rule: at most one per key until the window has emptied. */
  function detect(events, rule, n, window_, exclude, fresh) {
    const def = RULES[rule], seen = new Map(), quiet = new Map(), alerts = [], known = new Set();
    for (const e of events) {
      if (exclude && e[1] === HOST) continue;
      const k = def.key(e);
      if (!e[3]) {
        const list = (seen.get(k) || []).filter(x => e[0] - x[0] <= window_); list.push(e); seen.set(k, list);
        const size = def.value ? new Set(list.map(def.value)).size : list.length;
        if (size >= n && !(quiet.get(k) > e[0])) { alerts.push({ t: e[0], why: k, story: Math.max(...list.map(x => x[4])) }); quiet.set(k, e[0] + Math.max(window_, 60)); }
      } else if (fresh) {
        const pair = e[2] + '@' + e[1];
        if (!known.has(pair) && !/^10\./.test(e[1])) alerts.push({ t: e[0], why: e[2] + ' from ' + e[1], story: e[4] });
        known.add(pair);
      }
    }
    return alerts;
  }
  window.__detect = { day, detect };

  W.detectlab = function (args) {
    const a = args || {}, root = V.card(a.title || 'Three attackers and one ordinary day', a.about || 'Every dot is a login. Somewhere in this day are a brute-force attack, a slow password spray and one stolen password. Tune the rule until it catches them without crying wolf.');
    const events = day(), row = h('div', { class: 'vz-row' }), row2 = h('div', { class: 'vz-row' });
    root.append(row, row2);
    const rule = V.select(row, 'Count', Object.entries(RULES).map(([k, v]) => [k, v.name]), show, a.rule || 'count');
    const n = V.slider(row, 'Alert at', { min: 1, max: 40, value: a.n || 3, format: v => v + ' or more' }, show);
    const win = V.select(row, 'Within', [['5', '5 minutes'], ['30', '30 minutes'], ['120', '2 hours'], ['720', '12 hours']], show, String(a.window || 30));
    const skip = V.check(row2, 'Ignore the monitoring host ' + HOST, false, show), fresh = V.check(row2, 'Also alert when an account logs in from a new outside address', false, show);
    let truth = false;
    V.check(row2, 'Show me which dots are attacks', false, v => { truth = v; show(); });
    let alerts = [];
    const lanes = ['10.0.0.5', '10.0.1.x', '198.51.100.7', '203.0.113.40', '192.0.2.88'], lane = e => /^10\.0\.1\./.test(e[1]) ? 1 : lanes.indexOf(e[1]);
    const chart = V.canvas(root, 'Logins over the day, one row per source address, with alerts marked above', () => 214, (c, w, ht, colour) => {
      const L = w < 520 ? 92 : 112, X = t => L + t / DAY * (w - L - 10), Y = i => 52 + i * 28;
      c.font = '12px ' + colour('--font-ui'); c.textBaseline = 'middle';
      c.fillStyle = colour('--mute'); c.textAlign = 'right'; c.fillText('alerts', L - 10, 18);
      lanes.forEach((name, i) => { c.fillStyle = colour('--mute'); c.fillText(i === 1 ? 'office' : name, L - 10, Y(i)); c.strokeStyle = colour('--ch-grid'); c.beginPath(); c.moveTo(L, Y(i)); c.lineTo(w - 10, Y(i)); c.stroke(); });
      const r = V.random(4);
      events.forEach(e => { const y = Y(lane(e)) + (r() - 0.5) * 13; c.globalAlpha = 0.75; c.beginPath(); c.arc(X(e[0]), y, truth && e[4] ? 3.6 : 2.6, 0, 7); c.fillStyle = truth && e[4] ? colour('--ch-2') : e[3] ? colour('--ch-3') : colour('--ch-1'); c.fill(); });
      c.globalAlpha = 1;
      alerts.forEach(x => { const px = X(x.t); c.fillStyle = colour(truth ? (x.story ? '--ch-2' : '--dim') : '--fg'); c.beginPath(); c.moveTo(px, 27); c.lineTo(px - 5, 13); c.lineTo(px + 5, 13); c.fill(); });
      c.fillStyle = colour('--mute'); c.textAlign = 'center'; [0, 6, 12, 18, 24].forEach(q => c.fillText(String(q).padStart(2, '0') + ':00', Math.min(w - 22, X(q * 60) + (q ? 0 : 14)), ht - 12));
    });
    V.legend(root, [['var(--ch-1)', 'failed login'], ['var(--ch-3)', 'successful login'], ['var(--ch-2)', 'part of an attack (when shown)']]);
    const tiles = V.tiles(root, [['caught', 'Attacks caught'], ['false', 'False alarms today'], ['first', 'Share of alerts worth reading'], ['year', 'False alarms in a year']]);
    const yaml = h('pre', { class: 'rg-prompt', tabindex: '0', 'aria-label': 'The rule as Sigma' }), note = h('p', { class: 'vz-note', role: 'status' });
    root.append(note, h('h5', { text: 'The same rule written in Sigma' }), yaml);
    function show() {
      alerts = detect(events, rule.value, n.value, +win.value, skip.checked, fresh.checked);
      const caught = [1, 2, 3].filter(k => alerts.some(x => x.story === k)), wrong = alerts.filter(x => !x.story).length;
      chart.draw();
      tiles.set({ caught: caught.length + ' of 3', false: wrong, first: alerts.length ? Math.round((alerts.length - wrong) / alerts.length * 100) + '%' : '–', year: (wrong * 365).toLocaleString('en') });
      const miss = [1, 2, 3].filter(k => !caught.includes(k)).map(k => ['', 'the brute-force attack at night', 'the slow spray across all accounts', 'the stolen password in the evening'][k]);
      note.textContent = !miss.length && !wrong ? 'All three, and nothing else. On another day with other people the numbers would shift, so a rule is retested, not finished.'
        : !miss.length ? 'All three are caught, but an analyst has to open ' + wrong + ' harmless alert' + (wrong === 1 ? '' : 's') + ' to find them.' : 'Missed: ' + miss.join('; ') + '.';
      const by = rule.value === 'user' ? 'user.name' : 'source.ip', w = { 5: '5m', 30: '30m', 120: '2h', 720: '12h' }[win.value];
      yaml.textContent = 'title: Failed logins\nname: failed_login\nlogsource:\n  product: linux\n  service: sshd\ndetection:\n  failed:\n    event.outcome: failure\n' + (skip.checked ? '  monitoring:\n    source.ip: ' + HOST + '\n  condition: failed and not monitoring\n' : '  condition: failed\n')
        + '---\ntitle: ' + RULES[rule.value].name + '\ncorrelation:\n  type: ' + (rule.value === 'spread' ? 'value_count' : 'event_count') + '\n  rules:\n    - failed_login\n  group-by:\n    - ' + by + '\n  timespan: ' + w + '\n  condition:\n    gte: ' + n.value + (rule.value === 'spread' ? '\n    field: user.name' : '') + '\nlevel: medium';
    }
    show();
    return root;
  };
})();
