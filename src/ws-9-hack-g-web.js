/* Ethical Hacking, chapters 9 and 10: web and API attacks; privilege escalation. Six widgets and one shared engine:
   hksqli      a query built from text, tokenised: which tokens came from the application and which from the user
   hkidor      "logged in" is not "allowed": invoices, owners and what each server check lets through
   hkssrf      a server asked to fetch a URL: four validators, six URLs, and DNS rebinding
   hkapi       mass assignment: the same JSON body against a server that binds everything and one that allow-lists
   hkpath      an attack-path graph for a Linux box; fix an edge and see which routes to root remain (engine: window.__hk.pathgraph)
   hkbaseline  the SUID baseline diff from the practice terminal, as a picture
   Everything here is a model of data the chapters give you. Nothing is executed against anything: the "query" is only ever text. */
(function () {
  'use strict';
  if (!window.__core || !window.__hk) return;
  var K = window.__core, esc = K.esc, h = K.h, HK = window.__hk, W = window.__widgets = window.__widgets || {};
  function pick(root, attr, e) { var b = e.target.closest('[' + attr + ']'); return b && root.contains(b) ? b : null; }

  /* ================= hksqli ================= */
  var SQL_KW = { SELECT: 1, FROM: 1, WHERE: 1, AND: 1, OR: 1, DROP: 1, TABLE: 1, UNION: 1, INSERT: 1, UPDATE: 1, DELETE: 1, NOT: 1, NULL: 1 };
  // a tiny lexer: enough to show where a string literal ends. It never runs anything.
  function sqlTokens(q) {
    var out = [], i = 0, n = q.length, m;
    while (i < n) {
      var c = q[i];
      if (/\s/.test(c)) { i++; continue; }
      var s = i, type;
      if (c === '\'') {
        i++; type = 'err';
        while (i < n) { if (q[i] === '\'') { if (q[i + 1] === '\'') { i += 2; continue; } i++; type = 'str'; break; } i++; }
      } else if (c === '-' && q[i + 1] === '-') { i = n; type = 'com'; }
      else if ((m = /^[A-Za-z_][A-Za-z_0-9]*/.exec(q.slice(i)))) { i += m[0].length; type = SQL_KW[m[0].toUpperCase()] ? 'kw' : 'id'; }
      else if ((m = /^\d+/.exec(q.slice(i)))) { i += m[0].length; type = 'num'; }
      else if (c === '?') { i++; type = 'ph'; }
      else { i++; type = 'op'; }
      out.push({ s: s, e: i, t: q.slice(s, i), type: type });
    }
    return out;
  }
  function sqlAnalyse(input) {
    var pre = 'SELECT * FROM users WHERE name = \'', post = '\' AND active = 1', q = pre + input + post, a = pre.length, b = a + input.length, toks = sqlTokens(q);
    toks.forEach(function (t) { t.from = t.e <= a || t.s >= b ? 'app' : (t.s >= a && t.e <= b ? 'user' : 'mixed'); t.code = t.from !== 'app' && t.type !== 'str' && t.type !== 'err'; });
    var base = sqlTokens(pre + 'x' + post).map(function (t) { return t.type; }).join(' '), now = toks.map(function (t) { return t.type; }).join(' ');
    return { q: q, a: a, b: b, toks: toks, err: toks.some(function (t) { return t.type === 'err'; }), changed: base !== now, stolen: toks.filter(function (t) { return t.code; }).length };
  }
  var SQL_PRE = ['alice', 'O\'Brien', 'alice\' OR \'1\'=\'1', 'alice\'; DROP TABLE users; --'];
  W.hksqli = function () {
    var r = HK.wrap('Where does the data end and the query begin?', 'The query is only text, and this page never runs it. Type a name and see how it is parsed when it is glued into the query, and when it is sent as a bound value. The same lexer reads both.');
    var st = { v: SQL_PRE[2] }, ctl = h('div', { class: 'hk-ctl' }), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(out);
    function chip(t) { return '<span class="hk-tk ' + t.type + ' ' + t.from + (t.code ? ' code' : '') + '" title="' + esc(t.type + ', from ' + (t.from === 'app' ? 'the application' : t.from === 'user' ? 'the user' : 'both')) + '">' + esc(t.t) + '</span>'; }
    function draw(keep) {
      if (!keep) ctl.innerHTML = '<div class="hk-row"><span class="hk-lab">A user name</span><input type="text" class="hk-in wide" data-in value="' + esc(st.v) + '" aria-label="A user name to put into the query" spellcheck="false" autocomplete="off" autocapitalize="off"></div>' + HK.row('Try', HK.chips(SQL_PRE.map(function (p, i) { return [String(i), p]; }), '-', 'data-p'));
      var A = sqlAnalyse(st.v), ptoks = sqlTokens('SELECT * FROM users WHERE name = ? AND active = 1');
      var ver = A.err ? HK.verdict('bad', 'syntax error', 'The apostrophe closed the string early, and what was left over did not parse. This is an <strong>input-handling bug, not only an attack</strong>: a customer called O\'Brien breaks the query just the same.') :
        A.stolen ? HK.verdict('bad', A.stolen + ' token' + (A.stolen > 1 ? 's' : '') + ' of input became code', 'The quote the user typed closed the string, so what followed is <strong>query logic</strong>, not data. The user\'s text changed the structure of the query: that is the whole vulnerability, and it has nothing to do with any particular database.') :
          HK.verdict('ok', 'structure unchanged', 'Every token of the input stayed inside the string literal. The query means what the programmer meant.');
      out.innerHTML = '<div class="hk-sqlb"><span>The application wrote</span><div class="hk-sqs"><i class="app">SELECT * FROM users WHERE name = \'</i><i class="usr">' + esc(st.v || ' ') + '</i><i class="app">\' AND active = 1</i></div></div>' +
        '<div class="hk-sqlb"><span>The database parses</span><div class="hk-toks" aria-label="Tokens of the built query">' + A.toks.map(chip).join(' ') + '</div></div>' + ver +
        '<div class="hk-sqlb safe"><span>Parameterised: the text never changes</span><div class="hk-toks">' + ptoks.map(function (t) { return '<span class="hk-tk ' + t.type + ' app">' + esc(t.t) + '</span>'; }).join(' ') + '</div><div class="hk-bound">bound separately, never parsed: <code>' + esc(JSON.stringify(st.v)) + '</code></div></div>' +
        '<p class="hk-hint">The parameterised statement is sent to the database <strong>once</strong>, as fixed structure; the value arrives afterwards. There is no quote to close and no clause to inject, whatever the string contains. Looking for input that "looks like" an attack is a safety net, not the fix.</p>';
    }
    r.addEventListener('input', function (e) { if (e.target.hasAttribute('data-in')) { st.v = e.target.value; draw(true); } });
    r.addEventListener('click', function (e) { var b = pick(r, 'data-p', e); if (b) { st.v = SQL_PRE[+b.getAttribute('data-p')]; draw(); } });
    draw();
    return r;
  };

  /* ================= hkidor ================= */
  var INV = [[1038, 'alice', 120], [1039, 'bob', 48], [1040, 'alice', 310], [1041, 'carol', 95], [1042, 'bob', 1800], [1043, 'alice', 72], [1044, 'dave', 560], [1045, 'carol', 33], [1046, 'bob', 210]];
  W.hkidor = function () {
    var r = HK.wrap('Logged in is not the same as allowed', 'You are logged in as alice. Select an invoice to request it, or try every ID in a row. The server must check the first question (who are you?) and the second (may you touch this one?).');
    var st = { pol: 'authn', sel: 1042, all: false }, ctl = h('div', { class: 'hk-ctl' }), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(out);
    function res(inv) { var own = inv[1] === 'alice'; return st.pol === 'authz' && !own ? 403 : 200; }
    function draw() {
      ctl.innerHTML = HK.row('The server checks', HK.chips([['authn', 'that you are logged in'], ['authz', 'that you are logged in and own the invoice']], st.pol, 'data-pol')) + '<div class="hk-row"><span class="hk-lab">Request</span><button type="button" class="chip' + (st.all ? ' on' : '') + '" data-all aria-pressed="' + st.all + '">Try every ID, 1038 to 1046</button></div>';
      var cards = INV.map(function (v) {
        var own = v[1] === 'alice', code = res(v), sel = v[0] === st.sel, shown = st.all || sel, leak = shown && code === 200 && !own;
        return '<button type="button" class="hk-inv ' + (own ? 'mine' : 'theirs') + (sel ? ' sel' : '') + (shown ? (code === 200 ? (leak ? ' leak' : ' okk') : ' denied') : '') + '" data-i="' + v[0] + '" aria-pressed="' + sel + '"><b>#' + v[0] + '</b><span>owner: ' + v[1] + (own ? ' (you)' : '') + '</span><small>' + (shown ? (code === 200 ? '200 · $' + v[2] : '403 forbidden') : 'not requested') + '</small></button>';
      }).join('');
      var S = INV.filter(function (v) { return v[0] === st.sel; })[0], c1 = res(S), own = S[1] === 'alice', leaks = INV.filter(function (v) { return res(v) === 200 && v[1] !== 'alice'; }).length;
      var log = INV.map(function (v) { var c = res(v); return '203.0.113.50 alice "GET /api/invoices/' + v[0] + '" ' + (c === 200 ? '<span class="' + (v[1] !== 'alice' ? 'b' : 'o') + '">200</span>' : '<span class="w">403</span>') + (c === 200 && v[1] !== 'alice' ? '  <span class="b">← ' + v[1] + '\'s data</span>' : ''); }).join('\n');
      out.innerHTML = '<div class="hk-invg">' + cards + '</div>' +
        '<div class="hk-det"><h5><code>GET /api/invoices/' + S[0] + '</code> as alice</h5><p><b>1. Who are you?</b> alice, logged in: <span class="hk-ok-t">yes</span></p><p><b>2. May alice read this invoice?</b> ' + (st.pol === 'authz' ? (own ? '<span class="hk-ok-t">yes, she owns it</span>' : '<span class="hk-bad-t">no, it belongs to ' + S[1] + '</span> → <strong class="hk-ok-t">403</strong>') : '<span class="hk-warn-t">never asked</span>') + '</p><p><b>Result</b> ' + (c1 === 200 && !own ? '<strong class="hk-bad-t">200: ' + S[1] + '\'s invoice, $' + S[2] + ', returned to alice</strong>' : c1 === 200 ? '200: her own invoice' : '403: refused') + '</p></div>' +
        (st.all ? '<pre class="hk-pre">' + log + '</pre>' : '') +
        (leaks ? HK.verdict('bad', 'every invoice is readable', '<strong>' + leaks + ' of 9</strong> invoices belong to somebody else and still answer 200. Changing one number in the URL was enough. The UI only shows alice her own link; that is a suggestion, and the API must still enforce it (OWASP calls this BOLA, broken object-level authorisation).') :
          HK.verdict('ok', 'the second check holds', 'Every request that touches a specific resource checks, on the server, that this caller may touch <em>this</em> one. A sequence of IDs from one session now produces a column of 403s, which is also what a defender looks for in the log.'));
    }
    r.addEventListener('click', function (e) {
      var b = pick(r, 'data-pol', e); if (b) { st.pol = b.getAttribute('data-pol'); draw(); return; }
      b = pick(r, 'data-all', e); if (b) { st.all = !st.all; draw(); return; }
      b = pick(r, 'data-i', e); if (b) { st.sel = +b.getAttribute('data-i'); draw(); }
    });
    draw();
    return r;
  };

  /* ================= hkssrf ================= */
  var SS_RES = { 'example.org': ['93.184.216.34', '93.184.216.34'], localhost: ['127.0.0.1', '127.0.0.1'], 'admin.corp.internal': ['10.0.0.5', '10.0.0.5'], 'rebind.attacker.example': ['203.0.113.9', '127.0.0.1'] };
  var SS_URL = [['https://example.org/logo.png', 'A normal image'], ['http://169.254.169.254/latest/meta-data/', 'Cloud metadata address'], ['http://localhost:6379/', 'localhost'], ['http://2130706433/', '127.0.0.1 written as one number'], ['http://admin.corp.internal/', 'An internal name'], ['http://rebind.attacker.example/', 'A name whose answer changes']];
  var SS_MODE = [['none', 'No check'], ['string', 'Block-list on the host text'], ['resolve', 'Resolve, check, then fetch by name'], ['pin', 'Resolve once, check, connect to that address']];
  function ssrfZone(ip) {
    var n = HK.ip4(ip); if (n === null) return 'unknown';
    if (HK.inCidr(n, '127.0.0.0/8')) return 'local'; if (HK.inCidr(n, '10.0.0.0/8') || HK.inCidr(n, '192.168.0.0/16') || HK.inCidr(n, '172.16.0.0/12')) return 'admin'; if (HK.inCidr(n, '169.254.0.0/16')) return 'meta'; return 'public';
  }
  function ssrfRun(url, mode) {
    var m = /^https?:\/\/([^\/:]+)/i.exec(url), host = m ? m[1].toLowerCase() : '', num = HK.ip4(host), lookup = function (i) { if (num !== null) return HK.ip4s(num); var r = SS_RES[host]; return r ? r[i] : '203.0.113.77'; };
    var ip1 = lookup(0), ip2 = lookup(1), steps = [['Parse the URL', 'host = <code>' + esc(host) + '</code>' + (num !== null && !/\./.test(host) ? ' (a single number: that is ' + HK.ip4s(num) + ')' : ''), 'info']], land = null, blocked = false;
    if (mode === 'none') { steps.push(['Check', 'none', 'warn']); land = ip1; }
    else if (mode === 'string') {
      var bl = /^(localhost|127\.|10\.|192\.168\.|169\.254\.)/.test(host); steps.push(['Check the text', bl ? 'host text matches the block-list: <b class="hk-ok-t">refused</b>' : 'host text <code>' + esc(host) + '</code> is not on the block-list: <b class="hk-warn-t">allowed</b>', bl ? 'ok' : 'warn']);
      if (bl) blocked = true; else { steps.push(['Fetch looks the name up', '<code>' + esc(host) + '</code> → <code>' + ip2 + '</code>', 'warn']); land = ip2; }
    } else {
      var pub = ssrfZone(ip1) === 'public'; steps.push(['Resolve, then check the address', '<code>' + esc(host) + '</code> → <code>' + ip1 + '</code> (' + ssrfZone(ip1) + '): ' + (pub ? '<b class="hk-ok-t">public, allowed</b>' : '<b class="hk-ok-t">not public: refused</b>'), pub ? 'ok' : 'ok']);
      if (!pub) blocked = true;
      else if (mode === 'resolve') { steps.push(['Fetch looks the name up again', '<code>' + esc(host) + '</code> → <code>' + ip2 + '</code>' + (ip2 !== ip1 ? ' <b class="hk-bad-t">a different answer</b>' : ''), ip2 !== ip1 ? 'bad' : 'ok']); land = ip2; }
      else { steps.push(['Connect to the address that was checked', '<code>' + ip1 + '</code>, never the name again', 'ok']); land = ip1; }
    }
    return { steps: steps, land: land, blocked: blocked, zone: land ? ssrfZone(land) : null, host: host };
  }
  W.hkssrf = function () {
    var r = HK.wrap('A server that fetches a URL for you', 'Importers, webhooks and thumbnailers fetch what a user points them at. Choose a URL and a validator; the picture shows where the connection lands. The Internet side is the only place the attacker can reach directly.');
    var st = { u: 1, m: 'string' }, ctl = h('div', { class: 'hk-ctl' }), fig = h('div'), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(fig); r.appendChild(out);
    function draw() {
      var url = SS_URL[st.u][0], R = ssrfRun(url, st.m), id = HK.uid('ss'), L = function (o) { o.id = id; return HK.link(o); }, B = '', z = R.zone;
      ctl.innerHTML = HK.row('The URL', HK.chips(SS_URL.map(function (x, i) { return [i, x[1]]; }), st.u, 'data-u')) + HK.row('The validator', HK.chips(SS_MODE, st.m, 'data-m'));
      B += '<rect x="360" y="14" width="350" height="200" rx="12" class="hk-zone bad"/>' + HK.text(374, 32, 'BEHIND THE FIREWALL', 'hk-cap', 'start');
      B += HK.node({ x: 70, y: 100, w: 110, label: 'User', sub: 'the attacker', icon: 'bug', tone: 'bad' }) + HK.node({ x: 250, y: 100, w: 130, h: 56, label: 'Your app', sub: 'fetches the URL', icon: 'server', tone: 'acc' }) + L({ x1: 125, y1: 100, x2: 185, y2: 100, tone: 'bad', arrow: true });
      var T = [['public', 'example.org', 'the public Internet', 'globe', 60, 'ok'], ['admin', 'Admin panel', '10.0.0.5, no password', 'server', 100, 'warn'], ['meta', 'Cloud metadata', '169.254.169.254', 'key', 140, 'bad'], ['local', 'localhost services', '127.0.0.1:6379', 'db', 180, 'bad']];
      T.forEach(function (t) {
        var on = z === t[0], x = t[0] === 'public' ? 300 : 530, y = t[0] === 'public' ? 30 : t[4];
        if (t[0] === 'public') { B += HK.node({ x: 250, y: 190, w: 160, h: 36, label: t[1], icon: t[3], tone: on ? 'ok' : 'mute', dim: !on }); if (on) B += L({ x1: 250, y1: 128, x2: 250, y2: 172, tone: 'ok', arrow: true, flow: true }); }
        else { B += HK.node({ x: 560, y: t[4], w: 190, h: 34, label: t[1], sub: t[2], icon: t[3], tone: on ? t[5] : 'mute', dim: !on }); if (on) B += L({ x1: 315, y1: 100, x2: 462, y2: t[4], tone: 'bad', arrow: true, flow: true }); }
      });
      if (R.blocked) B += HK.badge(250, 148, 'refused', 'ok');
      fig.innerHTML = HK.svg({ w: 720, h: 226, body: B, label: 'Where the server connects for ' + url + ' with the validator ' + st.m, id: id, min: 600 });
      var safe = R.blocked || z === 'public';
      out.innerHTML = '<ol class="hk-steps">' + R.steps.map(function (s) { return '<li class="' + s[2] + '"><b>' + esc(s[0]) + '</b><span>' + s[1] + '</span></li>'; }).join('') + '<li class="' + (safe ? 'ok' : 'bad') + '"><b>Result</b><span>' + (R.blocked ? 'no connection is made' : 'connects to <code>' + R.land + '</code>: ' + ({ public: 'the public Internet', admin: 'an internal admin panel', meta: 'the cloud metadata service, which can hand back credentials for the server\'s role', local: 'a service on the server itself' }[z] || 'somewhere else')) + '</span></li></ol>' +
        (safe ? HK.verdict('ok', R.blocked ? 'refused' : 'harmless', R.blocked ? 'The destination was judged by <em>where it points</em>, not by how it is spelled.' : 'An ordinary public fetch.') : HK.verdict('bad', 'an internal service reached', st.m === 'resolve' ? 'The validator saw one answer and the fetch saw another: <strong>DNS rebinding</strong>. A gap exactly as wide as a record\'s TTL. Resolve once, validate the result, and connect to <em>that</em> address, never to the name a second time.' : st.m === 'string' ? 'Checking the <em>text</em> of the host tells you nothing about where it points: a number, an internal name or a name that resolves somewhere else all pass. Resolve first, then judge the address.' : 'With no check, the server will fetch anything it can reach, including what the attacker cannot reach directly.'));
    }
    r.addEventListener('click', function (e) { var b = pick(r, 'data-u', e); if (b) { st.u = +b.getAttribute('data-u'); draw(); return; } b = pick(r, 'data-m', e); if (b) { st.m = b.getAttribute('data-m'); draw(); } });
    draw();
    return r;
  };

  /* ================= hkapi ================= */
  var AP_FIELDS = [['isAdmin', 'true', 'isAdmin: true'], ['role', '"owner"', 'role: "owner"'], ['credits', '9999', 'credits: 9999']];
  W.hkapi = function () {
    var r = HK.wrap('Only update what should be updatable', 'An endpoint meant to change a display name receives a JSON body. The client wrote every field of it. Add extra fields to the request and see which server applies them.');
    var st = { extra: { isAdmin: true }, mode: 'all' }, ctl = h('div', { class: 'hk-ctl' }), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(out);
    function draw(keep) {
      if (!keep) ctl.innerHTML = HK.row('The client adds', AP_FIELDS.map(function (f) { return HK.check('data-f', f[0], f[2], !!st.extra[f[0]]); }).join('')) + HK.row('The server', HK.chips([['all', 'binds every field it receives'], ['allow', 'accepts an allow-list: displayName only']], st.mode, 'data-m'));
      var row = { displayName: 'Sam', isAdmin: false, role: 'member', credits: 10 }, body = { displayName: 'Sam R.' }, changed = {};
      AP_FIELDS.forEach(function (f) { if (st.extra[f[0]]) body[f[0]] = f[0] === 'isAdmin' ? true : f[0] === 'role' ? 'owner' : 9999; });
      var after = JSON.parse(JSON.stringify(row));
      Object.keys(body).forEach(function (k) { if (st.mode === 'all' || k === 'displayName') { if (after[k] !== body[k]) { changed[k] = 1; after[k] = body[k]; } } });
      var bad = ['isAdmin', 'role', 'credits'].filter(function (k) { return changed[k]; });
      function json(o, mark) { return '{\n' + Object.keys(o).map(function (k) { var v = typeof o[k] === 'string' ? '"' + o[k] + '"' : String(o[k]); return '  <span class="' + (mark && mark[k] ? (['isAdmin', 'role', 'credits'].indexOf(k) >= 0 ? 'b' : 'o') : '') + '">"' + k + '": ' + v + '</span>'; }).join(',\n') + '\n}'; }
      var sent = {}; Object.keys(body).forEach(function (k) { sent[k] = body[k]; });
      var mk = {}; Object.keys(body).forEach(function (k) { mk[k] = k !== 'displayName'; });
      out.innerHTML = '<div class="hk-cols"><div><span>PATCH /api/me  (the request)</span><pre class="hk-pre nw">' + json(sent, mk) + '</pre></div><div><span>The user row before</span><pre class="hk-pre nw">' + json(row) + '</pre></div><div><span>The user row after</span><pre class="hk-pre nw">' + json(after, changed) + '</pre></div></div>' +
        (bad.length ? HK.verdict('bad', 'privilege granted by a request', 'The endpoint applied <strong>' + bad.join(', ') + '</strong> because it was in the body. The fix is an explicit allow-list of fields the endpoint accepts, applied on the server, never inferred from what the client sent.') :
          Object.keys(body).length > 1 ? HK.verdict('ok', 'extra fields ignored', 'Only <code>displayName</code> was applied. The rest of the body was thrown away, exactly as it should be. Log the attempt: a client sending fields it was never offered is worth noticing.') : HK.verdict('mute', 'a normal request', 'Add a field to the request to see what each server does with it.'));
    }
    r.addEventListener('click', function (e) {
      var b = pick(r, 'data-f', e); if (b && b.tagName === 'INPUT') { st.extra[b.getAttribute('data-f')] = b.checked; draw(true); return; }
      b = pick(r, 'data-m', e); if (b) { st.mode = b.getAttribute('data-m'); draw(); }
    });
    draw();
    return r;
  };

  /* ================= the attack-path graph (shared with chapter 11) ================= */
  // cfg: {title, sub, nodes:[{id,label,sub,icon,x,y,w}], edges:[{id,from,to,label,fix}], starts:[ids], goal, hint}
  HK.pathgraph = function (cfg) {
    var r = HK.wrap(cfg.title, cfg.sub), st = { start: cfg.starts[0], fixed: {} }, ctl = h('div', { class: 'hk-ctl' }), fig = h('div'), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(fig); r.appendChild(out);
    function open(fixed) { return cfg.edges.filter(function (e) { return !fixed[e.id]; }); }
    function routes(from, fixed) {                  // every simple path from `from` to the goal
      var E = open(fixed), res = [];
      (function walk(n, seen, path) {
        if (n === cfg.goal) { res.push(path.slice()); return; }
        E.forEach(function (e) { if (e.from === n && seen.indexOf(e.to) < 0) { path.push(e); walk(e.to, seen.concat(e.to), path); path.pop(); } });
      })(from, [from], []);
      return res;
    }
    function minCut(from) {                         // the smallest set of edges whose repair removes every route
      var ids = cfg.edges.map(function (e) { return e.id; }), best = null;
      for (var k = 1; k <= ids.length && !best; k++) {
        (function comb(start, pick2) {
          if (best) return;
          if (pick2.length === k) { var f = {}; pick2.forEach(function (i) { f[i] = 1; }); if (!routes(from, f).length) best = pick2.slice(); return; }
          for (var i = start; i < ids.length; i++) { pick2.push(ids[i]); comb(i + 1, pick2); pick2.pop(); }
        })(0, []);
      }
      return best || [];
    }
    function draw() {
      var id = HK.uid('pg'), B = '', rt = routes(st.start, st.fixed), used = {}, shortest = rt.slice().sort(function (a, b) { return a.length - b.length; })[0] || [], on = {};
      rt.forEach(function (p) { p.forEach(function (e) { used[e.id] = 1; }); }); shortest.forEach(function (e) { on[e.id] = 1; });
      ctl.innerHTML = HK.row('You start as', HK.chips(cfg.starts.map(function (s) { return [s, cfg.nodes.filter(function (n) { return n.id === s; })[0].label]; }), st.start, 'data-st'));
      var N = {}; cfg.nodes.forEach(function (n) { N[n.id] = n; });
      cfg.edges.forEach(function (e, i) {
        var a = N[e.from], b = N[e.to], fx = !!st.fixed[e.id], cx = (a.x + b.x) / 2 + (e.bend || 0) * 1, cy = (a.y + b.y) / 2 + (e.bend2 || 0);
        var d = 'M' + a.x + ' ' + a.y + ' Q ' + cx + ' ' + cy + ' ' + b.x + ' ' + b.y, tone = fx ? 'ok' : on[e.id] ? 'bad' : used[e.id] ? 'warn' : 'mute';
        B += HK.link({ d: d, tone: tone, dash: fx || !used[e.id], thick: !!on[e.id], flow: !!on[e.id], dim: !fx && !used[e.id], arrow: false, id: id });
        var t = e.t || 0.5, mx = (1 - t) * (1 - t) * a.x + 2 * (1 - t) * t * cx + t * t * b.x, my = (1 - t) * (1 - t) * a.y + 2 * (1 - t) * t * cy + t * t * b.y;
        B += '<g class="hk-eb ' + tone + '" data-e="' + e.id + '" tabindex="0" role="button" aria-label="' + esc('Edge ' + (i + 1) + (fx ? ' (fixed)' : '') + ': ' + e.label) + '"><circle cx="' + mx + '" cy="' + my + '" r="11"/><text x="' + mx + '" y="' + (my + 4) + '" text-anchor="middle">' + (fx ? '✓' : i + 1) + '</text></g>';
      });
      cfg.nodes.forEach(function (n) { B += HK.node({ x: n.x, y: n.y, w: n.w || 130, h: 44, label: n.label, sub: n.sub, icon: n.icon, tone: n.id === cfg.goal ? 'bad' : n.id === st.start ? 'acc' : 'mute', on: n.id === st.start || n.id === cfg.goal }); });
      fig.innerHTML = HK.svg({ w: 720, h: cfg.h || 300, body: B, label: 'Attack paths from ' + st.start + ' to ' + cfg.goal, id: id, min: 600 });
      var list = cfg.edges.map(function (e, i) { var fx = !!st.fixed[e.id]; return '<label class="hk-fx' + (fx ? ' on' : '') + (on[e.id] ? ' path' : '') + '"><input type="checkbox" data-fx="' + e.id + '"' + (fx ? ' checked' : '') + '><b>' + (i + 1) + '</b><span>' + K.inl(e.label) + '<small>' + K.inl(e.fix) + '</small></span></label>'; }).join('');
      var cut = rt.length ? minCut(st.start) : [], nfix = Object.keys(st.fixed).filter(function (k) { return st.fixed[k]; }).length;
      out.innerHTML = '<div class="hk-fxl">' + list + '</div>' +
        (rt.length ? HK.verdict('bad', rt.length + (rt.length === 1 ? ' route' : ' routes') + ' to ' + N[cfg.goal].label, 'The shortest has <strong>' + shortest.length + '</strong> step' + (shortest.length > 1 ? 's' : '') + ' (the thick red line). Tick a fix and the picture redraws. The smallest set that closes <em>every</em> route is <strong>' + cut.length + '</strong> fix' + (cut.length > 1 ? 'es' : '') + ': ' + cut.map(function (c) { return '<b>' + (cfg.edges.map(function (e) { return e.id; }).indexOf(c) + 1) + '</b>'; }).join(', ') + '. ' + (cfg.hint || '')) :
          HK.verdict('ok', 'no route to ' + N[cfg.goal].label, 'Every route from ' + N[st.start].label + ' is closed' + (nfix ? ' with ' + nfix + ' fix' + (nfix > 1 ? 'es' : '') : '') + '. Re-run the checklist on a schedule: the one habit that finds the mistake you have not thought of yet is comparing against a baseline.'));
    }
    r.addEventListener('click', function (e) {
      var b = pick(r, 'data-st', e); if (b) { st.start = b.getAttribute('data-st'); draw(); return; }
      b = e.target.closest('[data-e]'); if (b && r.contains(b)) { var k = b.getAttribute('data-e'); st.fixed[k] = !st.fixed[k]; draw(); return; }
      b = pick(r, 'data-fx', e); if (b && b.tagName === 'INPUT') { st.fixed[b.getAttribute('data-fx')] = b.checked; draw(); }
    });
    r.addEventListener('keydown', function (e) { if ((e.key === 'Enter' || e.key === ' ') && e.target.hasAttribute && e.target.hasAttribute('data-e')) { e.preventDefault(); var k = e.target.getAttribute('data-e'); st.fixed[k] = !st.fixed[k]; draw(); var n = r.querySelector('[data-e="' + k + '"]'); if (n) n.focus(); } });
    draw();
    r.__graph = { routes: routes, minCut: minCut };
    return r;
  };
  var LINUX = {
    title: 'Your audit\'s findings, drawn as a map', h: 290, goal: 'root', starts: ['www', 'deploy'],
    sub: 'Each finding from the read-only checklist is an edge between two accounts. Start as the web server\'s account (the foothold) or as a normal user, and see every route to root. Tick a finding as fixed. The aim is the smallest set of fixes that closes them all.',
    hint: 'Fixing only the most obvious one rarely closes the door: look for the edges every route shares.',
    nodes: [{ id: 'www', label: 'www-data', sub: 'a web foothold', icon: 'user', x: 100, y: 145 }, { id: 'deploy', label: 'deploy', sub: 'a normal user', icon: 'user', x: 330, y: 55 }, { id: 'backup', label: 'backup', sub: 'a service account', icon: 'user', x: 330, y: 235 }, { id: 'root', label: 'root', sub: 'the goal', icon: 'key', x: 600, y: 145, w: 120 }],
    edges: [
      { id: 'cron', from: 'www', to: 'deploy', label: 'A cron job run by `deploy` executes a script in a directory `www-data` can write to', fix: 'Own the script and its directory as `deploy` only.', bend: -20, bend2: -30 },
      { id: 'env', from: 'www', to: 'backup', label: '`/var/www/.env` holds the `backup` account\'s password', fix: 'Remove it; read it from a secrets store the web account cannot open.', bend: -20, bend2: 30 },
      { id: 'suid', from: 'www', to: 'root', label: '`/usr/bin/find` is SUID root (it is not in the baseline)', fix: 'Remove the bit: `chmod u-s /usr/bin/find`.', bend2: 0, t: 0.3 },
      { id: 'sudo', from: 'deploy', to: 'root', label: '`sudo -l`: `(root) NOPASSWD: /usr/bin/python3`', fix: 'Name one exact script, not an interpreter.', bend: 40, bend2: -10 },
      { id: 'key', from: 'deploy', to: 'backup', label: '`backup`\'s SSH key lies in `deploy`\'s home, with no passphrase', fix: 'Passphrase it, or do not keep it there.', bend: -30, t: 0.62 },
      { id: 'path', from: 'backup', to: 'root', label: 'root\'s cron job runs `tar` by name, and a directory writable by `backup` is first in `PATH`', fix: 'Write `/usr/bin/tar` and set `PATH` at the top of the script.', bend: 40, bend2: 10 }
    ]
  };
  W.hkpath = function () { return HK.pathgraph(LINUX); };
  window.__hklab = window.__hklab || {};

  /* ================= hkbaseline ================= */
  function suidSets() {
    var F = (window.__BOOK && window.__BOOK.fixtures && window.__BOOK.fixtures.files) || {}, lines = function (t) { return String(t || '').split('\n').map(function (x) { return x.trim(); }).filter(Boolean); };
    var a = lines(F['sec/suid-baseline.txt']), b = lines(F['sec/suid.txt']), all = a.concat(b.filter(function (x) { return a.indexOf(x) < 0; })).sort();
    return { base: a, now: b, rows: all.map(function (p) { return { p: p, was: a.indexOf(p) >= 0, is: b.indexOf(p) >= 0 }; }) };
  }
  var BL_WHY = { '/usr/bin/find': 'A general-purpose tool that can run other programs (`-exec`). As SUID root it hands out a root shell: GTFOBins lists it.', '/usr/local/bin/backup-tool': 'Not part of the operating system: custom code that runs as root, and it sits in a directory a local administrator controls. Find out who put it there and why.' };
  W.hkbaseline = function () {
    var r = HK.wrap('The same question as a set difference', 'The practice terminal\'s `sec/suid-baseline.txt` (when the server was built) against `sec/suid.txt` (today). A baseline you compare against finds a mistake nobody thought to look for.');
    var S = suidSets(), st = { only: false, sel: '' }, ctl = h('div', { class: 'hk-ctl' }), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(out);
    if (!S.rows.length) { out.innerHTML = '<p class="hk-miss">The lab files are not available in this build.</p>'; return r; }
    function draw() {
      ctl.innerHTML = HK.row('Show', HK.chips([['all', 'every SUID file'], ['diff', 'only what changed']], st.only ? 'diff' : 'all', 'data-v'));
      var rows = S.rows.filter(function (x) { return !st.only || x.was !== x.is; }), added = S.rows.filter(function (x) { return x.is && !x.was; }), gone = S.rows.filter(function (x) { return x.was && !x.is; });
      out.innerHTML = '<div class="hk-bl"><div class="hk-blh"><span>baseline</span><span>today</span><span></span></div>' + rows.map(function (x) {
        var cls = x.is && !x.was ? 'new' : x.was && !x.is ? 'gone' : 'same';
        return '<button type="button" class="hk-blr ' + cls + (x.p === st.sel ? ' sel' : '') + '" data-p="' + esc(x.p) + '"><i>' + (x.was ? '●' : '') + '</i><i>' + (x.is ? '●' : '') + '</i><code>' + esc(x.p) + '</code><em>' + (cls === 'new' ? 'NEW' : cls === 'gone' ? 'REMOVED' : '') + '</em></button>';
      }).join('') + '</div>' +
        '<div class="hk-stats"><span><b>' + S.base.length + '</b>in the baseline</span><span><b>' + S.now.length + '</b>today</span><span><b>' + added.length + '</b>new</span><span><b>' + gone.length + '</b>removed</span></div>' +
        (st.sel && BL_WHY[st.sel] ? '<div class="hk-det"><h5><code>' + esc(st.sel) + '</code></h5><p>' + K.inl(BL_WHY[st.sel]) + '</p></div>' : '<p class="hk-hint">Select a new file to see why it matters.</p>') +
        (added.length ? HK.verdict('bad', added.length + ' new SUID file' + (added.length > 1 ? 's' : ''), 'In code this is one line: <code>today - baseline</code>. Nothing here was exploited; each is simply a place where someone told the kernel to let an ordinary user act as root. Remove the bit, or explain it and add it to the baseline on purpose.') : HK.verdict('ok', 'no change', 'The privileged set matches the baseline.'));
    }
    r.addEventListener('click', function (e) { var b = pick(r, 'data-v', e); if (b) { st.only = b.getAttribute('data-v') === 'diff'; draw(); return; } b = pick(r, 'data-p', e); if (b) { st.sel = b.getAttribute('data-p'); draw(); } });
    draw();
    return r;
  };

  window.__hklab.web = { sqlAnalyse: sqlAnalyse, ssrfRun: ssrfRun, suidSets: suidSets, LINUX: LINUX, INV: INV };
})();
