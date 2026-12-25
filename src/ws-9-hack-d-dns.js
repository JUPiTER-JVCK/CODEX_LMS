/* Ethical Hacking, chapters 3 and 4: DNS through an attacker's eyes; active reconnaissance and enumeration. Seven widgets:
   hkzone      a record that outlives its service, in four states, from healthy to taken over to fixed
   hkdnslog    the lab's own sec/dns.txt drawn as a scatter plot, with thresholds you can move to find the tunnel
   hkpoison    the 32-bit lock on a DNS answer: what source-port randomisation, DNSSEC and being on the path do to the odds
   hkmail      SPF, DKIM and DMARC as three gates, for four different messages
   hkloop      the enumeration loop (identify, ask, record, decide) filled in for seven services
   hkweblayers web enumeration from quiet to loud, with the log each layer leaves
   hkdoors     "which door is open?" as a map, with the chapter that covers each
   Everything here is a model of data the chapters give you. Nothing sends a packet. */
(function () {
  'use strict';
  if (!window.__core || !window.__hk) return;
  var K = window.__core, esc = K.esc, h = K.h, HK = window.__hk, W = window.__widgets = window.__widgets || {};
  function pick(root, attr, e) { var b = e.target.closest('[' + attr + ']'); return b && root.contains(b) ? b : null; }

  /* ================= hkzone ================= */
  var ZONE = [['www', 'A', '203.0.113.10'], ['old-shop', 'CNAME', 'shops.saasco.test.'], ['portal', 'CNAME', 'lab-portal.cloudapp.test.']];
  var ZS = [
    { k: 'ok', n: '1. Healthy', tone: 'ok', owner: 'Lab', page: 'Lab\'s shop', dig: ['shops.saasco.test.  300 IN A 198.51.100.44', ''], head: 'working as designed', text: 'The record is a promise: "this name is run by that provider". While the company still has the service, the promise is true.' },
    { k: 'dangling', n: '2. Service cancelled, record stays', tone: 'warn', owner: 'nobody', page: '"No such site" page', dig: ['(no answer)', 'status: NXDOMAIN'], head: 'dangling', text: 'The company cancels the shop and forgets the DNS record. The name now points at a resource that **nobody owns**. Nothing has been attacked yet, but the door is unlocked.' },
    { k: 'taken', n: '3. Someone else claims the name', tone: 'bad', owner: 'a stranger', page: 'the stranger\'s page', dig: ['shops.saasco.test.  60 IN A 192.0.2.99', ''], head: 'subdomain takeover', text: 'If the provider lets anyone register that name, a stranger does. `old-shop.lab.test` now serves **their** content under **your** domain: with your cookies in scope, your reputation, and sometimes a valid certificate. Nothing was hacked; a record outlived the thing it described.' },
    { k: 'fixed', n: '4. The fix: remove the record first', tone: 'ok', owner: 'n/a', page: 'nothing to claim', dig: ['(no record)', 'status: NXDOMAIN'], head: 'closed', text: 'Process, not technology: **remove the DNS record before you cancel the service**, keep an inventory of records that point outside your zone, and re-check it on a schedule.' }
  ];
  W.hkzone = function () {
    var r = HK.wrap('A record that outlived its service', 'Step through the life of one alias in the lab.test zone. The same two questions find it before an attacker does: does the target still exist, and does the provider show its "nothing here" page?');
    var st = { s: 'ok' }, ctl = h('div', { class: 'hk-ctl' }), fig = h('div'), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(fig); r.appendChild(out);
    function draw() {
      var S = ZS.filter(function (x) { return x.k === st.s; })[0], i = ZS.indexOf(S), id = HK.uid('zn'), L = function (o) { o.id = id; return HK.link(o); };
      ctl.innerHTML = HK.row('Moment', HK.chips(ZS.map(function (x) { return [x.k, x.n]; }), st.s, 'data-z'));
      var recGone = S.k === 'fixed', B = '';
      B += HK.node({ x: 90, y: 100, w: 130, label: 'A visitor', sub: 'old-shop.lab.test', icon: 'user', tone: 'acc' });
      B += HK.node({ x: 290, y: 100, w: 170, h: 70, label: 'lab.test zone', sub: recGone ? '(record removed)' : 'old-shop CNAME', icon: 'tree', tone: recGone ? 'ok' : S.tone });
      B += L({ x1: 156, y1: 100, x2: 204, y2: 100, tone: 'acc', arrow: true, flow: true });
      if (recGone) B += L({ x1: 378, y1: 100, x2: 470, y2: 100, tone: 'ok', dash: true }) + HK.cross(424, 100);
      else B += L({ x1: 378, y1: 100, x2: 470, y2: 100, tone: S.tone, arrow: true, flow: S.k !== 'dangling', dash: S.k === 'dangling', label: 'CNAME', ly: 88 });
      B += HK.node({ x: 580, y: 100, w: 190, h: 70, label: 'shops.saasco.test', sub: 'owner: ' + S.owner, icon: 'cloud', tone: recGone ? 'mute' : S.tone, dim: recGone });
      B += HK.text(580, 152, 'a visitor gets: ' + S.page, 'hk-cap');
      B += HK.text(290, 152, 'cookies scoped to .lab.test are sent' + (S.k === 'taken' ? ' to the stranger' : ''), S.k === 'taken' ? 'hk-cap-b' : 'hk-cap');
      B += HK.badge(90, 160, 'step ' + (i + 1) + ' of 4', 'mute');
      fig.innerHTML = HK.svg({ w: 720, h: 190, body: B, label: 'Alias lifecycle: ' + S.n, id: id, min: 600 });
      out.innerHTML = '<div class="hk-cols"><div><span>zone file</span><pre class="hk-pre nw">' + ZONE.filter(function (z) { return !(recGone && z[0] === 'old-shop'); }).map(function (z) { return esc(z[0].padEnd(10) + z[1].padEnd(6) + z[2]); }).join('\n') + '</pre></div>' +
        '<div><span>the check</span><pre class="hk-pre nw">$ dig +short A shops.saasco.test\n' + esc(S.dig[0]) + (S.dig[1] ? '\n<span class="m">;; ' + esc(S.dig[1]) + '</span>' : '') + '</pre></div></div>' + HK.verdict(S.tone === 'bad' ? 'bad' : S.tone === 'warn' ? 'warn' : 'ok', S.head, K.inl(S.text));
    }
    r.addEventListener('click', function (e) { var b = pick(r, 'data-z', e); if (b) { st.s = b.getAttribute('data-z'); draw(); } });
    draw();
    return r;
  };

  /* ================= hkdnslog ================= */
  function dnsRows() {
    var raw = (window.__BOOK && window.__BOOK.fixtures && window.__BOOK.fixtures.files && window.__BOOK.fixtures.files['sec/dns.txt']) || '', by = {}, parents = {};
    raw.split('\n').forEach(function (l) {
      var m = /^(\d\d:\d\d:\d\d)\s+(\S+)\s+(\S+)\s+(\S+)$/.exec(l.trim()); if (!m) return;
      var k = m[2] + ' ' + m[4];
      if (!by[k]) { var lab = m[4].split('.'); by[k] = { name: m[4], client: m[2], type: m[3], n: 0, len: m[4].length, ent: HK.entropy(lab[0]), parent: lab.slice(-2).join('.') }; }
      by[k].n++;
    });
    var rows = Object.keys(by).map(function (k) { return by[k]; });
    rows.forEach(function (x) { var key = x.client + ' ' + x.parent; (parents[key] = parents[key] || {})[x.name] = 1; });
    rows.forEach(function (x) { x.distinct = Object.keys(parents[x.client + ' ' + x.parent]).length; x.tunnel = x.parent === 'lab-c2.test'; });
    return rows;
  }
  W.hkdnslog = function () {
    var r = HK.wrap('Find the tunnel in the resolver log', 'Every dot is a name from the practice terminal\'s `sec/dns.txt`. Move the three thresholds and see what each signal catches. One signal alone either misses the tunnel or raises false alarms; two or three together isolate it.');
    var rows = dnsRows(), st = { len: 40, ent: 4, dist: 5, uL: true, uE: false, uD: false, pick: -1 };
    var ctl = h('div', { class: 'hk-ctl' }), fig = h('div'), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(fig); r.appendChild(out);
    if (!rows.length) { out.innerHTML = '<p class="hk-miss">The lab log is not available in this build.</p>'; return r; }
    function flag(x) { return (!st.uL || x.len >= st.len) && (!st.uE || x.ent >= st.ent) && (!st.uD || x.distinct >= st.dist) && (st.uL || st.uE || st.uD); }
    function draw(keep) {
      if (!keep) ctl.innerHTML = HK.row('Signals', HK.check('data-uL', 'L', 'Long name', st.uL) + HK.check('data-uE', 'E', 'High entropy', st.uE) + HK.check('data-uD', 'D', 'Many distinct names under one parent', st.uD)) +
        '<div class="hk-row"><span class="hk-lab">Length at least</span><input type="range" min="20" max="90" step="1" value="' + st.len + '" data-t="len" aria-label="Minimum name length"> <span class="hk-out" data-o="len"></span></div>' +
        '<div class="hk-row"><span class="hk-lab">Entropy at least</span><input type="range" min="2" max="5" step="0.1" value="' + st.ent + '" data-t="ent" aria-label="Minimum entropy of the first label, in bits per character"> <span class="hk-out" data-o="ent"></span></div>' +
        '<div class="hk-row"><span class="hk-lab">Distinct names</span><input type="range" min="1" max="20" step="1" value="' + st.dist + '" data-t="dist" aria-label="Minimum distinct names under one parent domain"> <span class="hk-out" data-o="dist"></span></div>' +
        HK.row('Presets', HK.chips([['len', 'Length alone'], ['ent', 'Entropy alone'], ['all', 'All three']], '-', 'data-ps'));
      ['len', 'ent', 'dist'].forEach(function (k) { var o = r.querySelector('[data-o="' + k + '"]'); if (o) o.textContent = k === 'ent' ? (+st[k]).toFixed(1) + ' bits' : st[k] + (k === 'len' ? ' characters' : ' names'); });
      var X0 = 64, X1 = 700, Y0 = 22, Y1 = 262, xs = function (v) { return X0 + (v / 100) * (X1 - X0); }, ys = function (v) { return Y1 - (v / 5) * (Y1 - Y0); }, B = '', id = HK.uid('dl');
      for (var t = 0; t <= 100; t += 20) B += '<path d="M' + xs(t) + ' ' + Y0 + 'V' + Y1 + '" class="hk-grid"/>' + HK.text(xs(t), Y1 + 16, String(t), 'hk-cap');
      for (t = 0; t <= 5; t++) B += '<path d="M' + X0 + ' ' + ys(t) + 'H' + X1 + '" class="hk-grid"/>' + HK.text(X0 - 8, ys(t) + 4, String(t), 'hk-cap', 'end');
      B += HK.text((X0 + X1) / 2, Y1 + 34, 'length of the whole name (characters)', 'hk-cap') + '<text class="hk-cap" transform="translate(14 ' + (Y0 + Y1) / 2 + ') rotate(-90)" text-anchor="middle">entropy of the first label (bits per character)</text>';
      if (st.uL) B += '<path d="M' + xs(st.len) + ' ' + Y0 + 'V' + Y1 + '" class="hk-thr"/>';
      if (st.uE) B += '<path d="M' + X0 + ' ' + ys(st.ent) + 'H' + X1 + '" class="hk-thr"/>';
      var tp = 0, fp = 0, fn = 0, total = 0;
      rows.forEach(function (x, i) {
        var f = flag(x); if (x.tunnel) { total++; if (f) tp++; else fn++; } else if (f) fp++;
        B += '<circle cx="' + xs(x.len) + '" cy="' + ys(x.ent) + '" r="' + (4 + Math.sqrt(x.n) * 1.5) + '" class="hk-pt' + (f ? ' flag' : '') + (x.tunnel ? ' tun' : '') + (i === st.pick ? ' sel' : '') + '" data-i="' + i + '"><title>' + esc(x.name + ' (' + x.n + ' ' + (x.n === 1 ? 'query' : 'queries') + ')') + '</title></circle>';
      });
      fig.innerHTML = HK.svg({ w: 720, h: 306, body: B, label: 'Scatter of DNS names by length and entropy, with the detection thresholds', id: id, min: 600 });
      var sel = rows[st.pick], none = !(st.uL || st.uE || st.uD);
      out.innerHTML = '<div class="hk-sleg"><span><i class="hk-dot2"></i>flagged by your rule</span><span><i class="hk-dot2 n"></i>not flagged</span><span><i class="hk-dot2 t"></i>ring: really the tunnel (<code>lab-c2.test</code>)</span><span>dot size = how often it was asked</span></div>' +
        HK.verdict(none ? 'mute' : (fn === 0 && fp === 0 ? 'ok' : fn || fp ? 'warn' : 'ok'), none ? 'no signal chosen' : 'caught ' + tp + ' of ' + total + ' tunnel names', none ? 'Turn on at least one signal.' : (fp ? '<b class="hk-bad-t">' + fp + ' false alarm' + (fp > 1 ? 's' : '') + '</b> (ordinary names flagged). ' : 'No false alarms. ') + (fn ? '<b class="hk-bad-t">' + fn + ' missed.</b>' : 'Nothing missed.') + (fp ? ' A rule that cries wolf gets ignored.' : fn ? '' : ' Quiet and complete: this is the shape a good rule has.')) +
        (sel ? '<div class="hk-det"><h5><code>' + esc(sel.name.length > 60 ? sel.name.slice(0, 57) + '...' : sel.name) + '</code></h5><p><b>Asked by</b>' + esc(sel.client) + ' as ' + esc(sel.type) + ', ' + sel.n + ' time' + (sel.n === 1 ? '' : 's') + '.</p><p><b>Length</b>' + sel.len + ' &nbsp; <b>Entropy of the first label</b>' + sel.ent.toFixed(2) + ' bits &nbsp; <b>Distinct names under ' + esc(sel.parent) + '</b>' + sel.distinct + '</p></div>' : '<p class="hk-hint">Select a dot for its details. The one benign long name is a cloud service that asks for the <i>same</i> name every minute, built from hex digits and hyphens; the tunnel asks for many different ones, built from base32.</p>');
    }
    r.addEventListener('input', function (e) {
      var k = e.target.getAttribute && e.target.getAttribute('data-t'); if (!k) return;
      st[k] = +e.target.value; draw(true);
    });
    r.addEventListener('click', function (e) {
      var b = pick(r, 'data-uL', e) || pick(r, 'data-uE', e) || pick(r, 'data-uD', e);
      if (b && b.tagName === 'INPUT') { var key = b.hasAttribute('data-uL') ? 'uL' : b.hasAttribute('data-uE') ? 'uE' : 'uD'; st[key] = b.checked; draw(); return; }
      b = pick(r, 'data-ps', e); if (b) { var p = b.getAttribute('data-ps'); st.uL = p !== 'ent'; st.uE = p !== 'len'; st.uD = p === 'all'; if (p === 'all') { st.len = 40; st.ent = 4; st.dist = 5; } draw(); return; }
      b = e.target.closest('[data-i]'); if (b && r.contains(b) && b.tagName.toLowerCase() === 'circle') { st.pick = +b.getAttribute('data-i'); draw(true); }
    });
    draw();
    return r;
  };

  /* ================= hkpoison ================= */
  function poisonOdds(bits, forged, rate) {
    var p = Math.pow(2, -bits), per = 1 - Math.pow(1 - p, forged), races = per >= 1 ? 1 : Math.log(0.5) / Math.log(1 - per);
    return { per: per, races: races, secs: races / rate };
  }
  W.hkpoison = function () {
    var r = HK.wrap('The 32-bit lock on a DNS answer', 'A resolver accepts a reply if it comes from the right server, to the right port, with the right transaction ID, before the real answer. See what each defence adds to the number the attacker must guess, and how long that takes.');
    var st = { port: 'random', pos: 'off', dnssec: 'off', f: 100, rate: 50 }, ctl = h('div', { class: 'hk-ctl' }), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(out);
    function draw(keep) {
      if (!keep) ctl.innerHTML = HK.row('Source port', HK.chips([['fixed', 'Fixed (before 2008)'], ['random', 'Randomised']], st.port, 'data-po')) + HK.row('The attacker is', HK.chips([['off', 'Off the path (must guess)'], ['on', 'On the path (sees the question)']], st.pos, 'data-ps')) +
        HK.row('DNSSEC', HK.chips([['off', 'Not validated'], ['on', 'Validated by the resolver']], st.dnssec, 'data-dn')) +
        '<div class="hk-row"><span class="hk-lab">Forged per race</span><input type="range" min="1" max="500" step="1" value="' + st.f + '" data-t="f" aria-label="Forged replies per race"> <span class="hk-out" data-o="f"></span></div>' +
        '<div class="hk-row"><span class="hk-lab">Races per second</span><input type="range" min="1" max="500" step="1" value="' + st.rate + '" data-t="rate" aria-label="Races per second"> <span class="hk-out" data-o="rate"></span></div>';
      var fo = r.querySelector('[data-o="f"]'), ro = r.querySelector('[data-o="rate"]'); if (fo) fo.textContent = st.f + ' replies'; if (ro) ro.textContent = st.rate + ' races/s';
      var bits = 16 + (st.port === 'random' ? 16 : 0), o = poisonOdds(bits, st.f, st.rate), cells = '', i;
      for (i = 0; i < 32; i++) cells += '<i class="' + (i < 16 ? 'id' : st.port === 'random' ? 'port' : 'known') + '"></i>';
      var log = Math.max(0, Math.min(10, Math.log(Math.max(o.secs, 1)) / Math.LN10)), v;
      if (st.dnssec === 'on') v = HK.verdict('ok', 'forged data rejected', 'Even a correct guess is thrown away: the answer carries no valid signature from the zone owner, so a validating resolver never caches it. This protects the <strong>data</strong>, whoever delivers it and however many bits they guess.');
      else if (st.pos === 'on') v = HK.verdict('bad', 'the bits do not matter', 'An attacker on the path sees the question, including its ID and port, and simply answers first. Randomisation defeated the <strong>remote</strong> guesser; it does nothing here. That is why <a href="#hack-spoof">spoofing</a> matters, and why DNSSEC does.');
      else v = HK.verdict(o.secs < 3600 ? 'bad' : o.secs < 86400 * 30 ? 'warn' : 'ok', 'about ' + HK.dur(o.secs) + ' to a 50% chance', '<b>' + bits + ' unknown bits</b> means one forged reply matches with probability 1 in ' + HK.num(Math.pow(2, bits)) + '. With ' + st.f + ' forged replies per race the chance per race is ' + (o.per * 100 < 0.001 ? o.per.toExponential(1) : (o.per * 100).toFixed(3) + '%') + ', so about ' + HK.num(o.races) + ' races are needed. The attacker may race as often as they like by asking for names that cannot be cached (<code>r4nd0m.lab.test</code>), which is what Kaminsky showed in 2008.');
      out.innerHTML = '<div class="hk-bits" role="img" aria-label="' + bits + ' of 32 bits are unknown to the attacker"><div class="hk-bitrow">' + cells + '</div><div class="hk-bitlab"><span style="flex:16">16-bit transaction ID</span><span style="flex:16">' + (st.port === 'random' ? '16-bit random source port' : 'source port: fixed, known to the attacker') + '</span></div></div>' +
        '<div class="hk-time" role="img" aria-label="Time to forge: ' + HK.dur(o.secs) + '"><div class="hk-tbar"><u style="left:' + (st.dnssec === 'on' ? 100 : st.pos === 'on' ? 0 : log / 10 * 100) + '%"></u></div><div class="hk-tscale"><span>seconds</span><span>an hour</span><span>a day</span><span>a year</span><span>centuries</span></div></div>' + v;
    }
    r.addEventListener('input', function (e) { var k = e.target.getAttribute && e.target.getAttribute('data-t'); if (k) { st[k] = +e.target.value; draw(true); } });
    r.addEventListener('click', function (e) {
      var b = pick(r, 'data-po', e); if (b) { st.port = b.getAttribute('data-po'); draw(); return; }
      b = pick(r, 'data-ps', e); if (b) { st.pos = b.getAttribute('data-ps'); draw(); return; }
      b = pick(r, 'data-dn', e); if (b) { st.dnssec = b.getAttribute('data-dn'); draw(); }
    });
    draw();
    return r;
  };

  /* ================= hkmail ================= */
  var MAILS = [
    { k: 'spoof', n: 'Forged: From lab.test, sent from the attacker\'s server', from: 'lab.test', env: 'lab.test', ip: false, dkim: 'none', note: 'The classic forgery: the visible sender is lab.test, but the message comes from a server lab.test never listed.' },
    { k: 'own', n: 'Forged From, but valid mail from the attacker\'s own domain', from: 'lab.test', env: 'attacker.example', ip: true, dkim: 'attacker', note: 'The attacker authenticates **their own** domain perfectly (SPF and DKIM pass for attacker.example) while the visible From says lab.test.' },
    { k: 'real', n: 'Genuine: sent by lab.test\'s mail provider', from: 'lab.test', env: 'lab.test', ip: true, dkim: 'lab.test', note: 'A legitimate message from a server lab.test authorised, signed with its key.' },
    { k: 'fwd', n: 'Genuine, but forwarded by a mailing list', from: 'lab.test', env: 'lab.test', ip: false, dkim: 'lab.test', note: 'The forwarder\'s server is not in lab.test\'s SPF list, but the original signature is still intact.' }
  ];
  function mailEval(m, spf, pol) {
    var spfRes = m.env === 'lab.test' ? (m.ip ? 'pass' : spf === '+all' ? 'pass' : spf === '-all' ? 'fail' : 'softfail') : 'pass';
    var spfAl = spfRes === 'pass' && m.env === m.from, dk = m.dkim === 'none' ? 'none' : 'pass', dkAl = dk === 'pass' && m.dkim === m.from;
    var dm = spfAl || dkAl, act = dm ? 'deliver' : pol === 'reject' ? 'reject' : pol === 'quarantine' ? 'spam' : 'deliver';
    return { spf: spfRes, spfAl: spfAl, dkim: dk, dkAl: dkAl, dmarc: dm, act: act };
  }
  W.hkmail = function () {
    var r = HK.wrap('Would this message be delivered?', 'Mail was designed with no check that the From line is genuine. SPF and DKIM prove something about a domain; DMARC asks whether that domain is the one the reader sees. The defaults below are the lab.test zone from the chapter.');
    var st = { m: 'spoof', spf: '~all', pol: 'none' }, ctl = h('div', { class: 'hk-ctl' }), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(out);
    function gate(t, ok, head, sub) { return '<div class="hk-gate ' + (ok === true ? 'ok' : ok === false ? 'bad' : 'warn') + '"><span>' + t + '</span><b>' + (ok === true ? '✓ ' : ok === false ? '✗ ' : '~ ') + esc(head) + '</b><small>' + sub + '</small></div>'; }
    function draw() {
      var m = MAILS.filter(function (x) { return x.k === st.m; })[0], e = mailEval(m, st.spf, st.pol);
      ctl.innerHTML = HK.row('The message', HK.chips(MAILS.map(function (x) { return [x.k, x.n]; }), st.m, 'data-m')) + HK.row('lab.test SPF', HK.chips([['~all', '~all (soft fail)'], ['-all', '-all (hard fail)'], ['+all', '+all (anyone)']], st.spf, 'data-s')) +
        HK.row('lab.test DMARC', HK.chips([['none', 'p=none (report only)'], ['quarantine', 'p=quarantine'], ['reject', 'p=reject']], st.pol, 'data-p'));
      var genuine = m.k === 'real' || m.k === 'fwd', inbox = genuine ? (e.act === 'deliver' ? ['ok', 'Inbox'] : [e.act === 'spam' ? 'warn' : 'bad', e.act === 'spam' ? 'Spam folder' : 'Rejected']) : (e.act === 'deliver' ? ['bad', 'Inbox'] : e.act === 'spam' ? ['warn', 'Spam folder'] : ['ok', 'Rejected']);
      var verdict = genuine ? (e.act === 'deliver' ? HK.verdict('ok', 'delivered, correctly', 'A real message got through.') : HK.verdict('bad', 'a real message was ' + (e.act === 'reject' ? 'rejected' : 'sent to spam'), 'The strict policy caught the genuine message too. Check SPF and DKIM before you tighten DMARC.')) :
        (e.act === 'deliver' ? HK.verdict('bad', 'forgery delivered', 'A stranger can send mail that claims this domain and have it delivered. This is an invitation, not a defence: tighten the policy.') : HK.verdict('ok', e.act === 'reject' ? 'forgery rejected' : 'forgery quarantined', 'The mismatch was caught before the reader saw it.'));
      out.innerHTML = '<p class="hk-hint" style="margin-top:0">' + K.inl(m.note) + '</p><div class="hk-hdr"><span>From: <b>admin@' + esc(m.from) + '</b></span><span>envelope (MAIL FROM): <b>' + esc(m.env) + '</b></span><span>DKIM signature d=<b>' + esc(m.dkim === 'none' ? '(none)' : m.dkim) + '</b></span></div>' +
        '<div class="hk-gates">' + gate('SPF', e.spf === 'pass' ? true : e.spf === 'softfail' ? null : false, e.spf, e.spf === 'pass' ? (e.spfAl ? 'aligned with From' : 'passes for <code>' + esc(m.env) + '</code>, but that is not the From domain') : 'the sending server is not on the list') +
        '<i class="hk-garr">→</i>' + gate('DKIM', e.dkim === 'pass' ? true : null, e.dkim, e.dkim === 'pass' ? (e.dkAl ? 'aligned with From' : 'signed by <code>' + esc(m.dkim) + '</code>, not the From domain') : 'no signature at all') +
        '<i class="hk-garr">→</i>' + gate('DMARC', e.dmarc, e.dmarc ? 'pass' : 'fail', e.dmarc ? 'SPF or DKIM passed <i>and</i> aligned with From' : 'neither aligned: apply <code>p=' + st.pol + '</code>') + '<i class="hk-garr">→</i>' +
        '<div class="hk-gate ' + inbox[0] + '"><span>RESULT</span><b>' + inbox[1] + '</b><small>' + (e.act === 'deliver' && !e.dmarc ? 'p=none only reports it' : '&nbsp;') + '</small></div></div>' + verdict;
    }
    r.addEventListener('click', function (e) {
      var b = pick(r, 'data-m', e); if (b) { st.m = b.getAttribute('data-m'); draw(); return; }
      b = pick(r, 'data-s', e); if (b) { st.spf = b.getAttribute('data-s'); draw(); return; }
      b = pick(r, 'data-p', e); if (b) { st.pol = b.getAttribute('data-p'); draw(); }
    });
    draw();
    return r;
  };

  /* ================= hkloop ================= */
  var LP = ['Identify', 'Ask', 'Record', 'Decide'];
  var LS = {
    ssh: ['SSH', ['`SSH-2.0-OpenSSH_9.2p1 Debian-2+deb12u3` on 22: a version, which is a hypothesis.', 'Which key exchange, ciphers and authentication methods does it offer? (`nmap --script ssh2-enum-algos`)', 'kex: curve25519; auth: publickey, **password**.', 'Password login is on, so the host can be guessed against: read the log side in the SSH chapter. Check the distribution\'s changelog before believing the version.']],
    http: ['HTTP', ['`Server: nginx/1.22.1` and a `PHPSESSID` cookie: a web server running PHP.', 'Headers, `robots.txt`, `/.git/HEAD`, the certificate\'s other names, then (loudly) a directory list.', '`robots.txt` disallows `/admin-backup/`; the certificate also covers `staging`.', 'Look at `/admin-backup/` and the `staging` host before any guessing: quiet first, loud last.']],
    smb: ['SMB', ['Port 445 open and the server answers SMB2.', 'List the shares with no password (`smbclient -L //HOST -N`).', 'Shares: `public` (read), `backup` (access denied).', 'A world-readable share is a finding. Read only enough to prove it; check whether signing is required.']],
    snmp: ['SNMP', ['161/udp is `open|filtered`: UDP silence is ambiguous.', 'Ask with the community string `public` (`snmpwalk -v2c -c public HOST`).', 'It answers: model, interfaces, routes, the ARP table.', 'A default read community is a finding: move to SNMPv3, or restrict by source address.']],
    smtp: ['SMTP', ['`220 mail.lab.test ESMTP` on port 25.', 'What does `EHLO` offer? Does `VRFY root` answer?', '`250 root` for a real user, `550` for a made-up one.', 'The server confirms which accounts exist: a list for phishing and guessing. Disable `VRFY`.']],
    nfs: ['NFS', ['Ports 111 and 2049 open: RPC and NFS.', 'Which directories are exported, and to whom? (`showmount -e HOST`)', '`/srv/share  *(rw)`.', 'Exported to everyone: a finding. Export to named hosts only.']],
    redis: ['Redis', ['6379 open on a host that is not a Redis server by design.', 'Does `PING` get an answer without a password?', '`PONG`. No authentication at all.', 'A datastore open to the network is a finding. Bind to localhost and require a password.']]
  };
  W.hkloop = function () {
    var r = HK.wrap('The enumeration loop', 'A port number is a rumour. Enumeration replaces it with a fact, in a loop: identify the protocol, ask it a polite question, record the answer, decide what to try next. Pick a service and go round.');
    var st = { s: 'ssh', stage: 0 }, ctl = h('div', { class: 'hk-ctl' }), fig = h('div'), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(fig); r.appendChild(out);
    function draw() {
      var S = LS[st.s], id = HK.uid('lp'), B = '', pos = [[360, 28], [600, 100], [360, 172], [120, 100]];
      ctl.innerHTML = HK.row('Service', HK.chips(Object.keys(LS).map(function (k) { return [k, LS[k][0]]; }), st.s, 'data-sv')) + '<div class="hk-row"><span class="hk-lab">Go round</span><button type="button" class="chip" data-next>Next step ▶</button></div>';
      var paths = ['M416 44 C 480 50, 540 70, 560 82', 'M580 124 C 560 150, 500 168, 430 172', 'M300 172 C 240 168, 170 150, 150 124', 'M170 82 C 200 60, 250 40, 304 32'];
      paths.forEach(function (d, i) { B += HK.link({ d: d, tone: i === st.stage ? 'ok' : 'mute', arrow: true, flow: i === st.stage, thick: i === st.stage, id: id }); });
      LP.forEach(function (p, i) { B += HK.node({ x: pos[i][0], y: pos[i][1], w: 150, h: 44, label: (i + 1) + '. ' + p, tone: i === st.stage ? 'ok' : 'acc', on: i === st.stage, id: 'g:' + i }); });
      B += HK.text(360, 104, S[0], 'hk-cap-b') + HK.text(360, 120, 'and round again', 'hk-cap');
      fig.innerHTML = HK.svg({ w: 720, h: 204, body: B, label: 'The enumeration loop for ' + S[0], id: id, min: 560 });
      out.innerHTML = '<div class="hk-loopcards">' + LP.map(function (p, i) { return '<button type="button" class="hk-lc' + (i === st.stage ? ' on' : '') + '" data-g="' + i + '" aria-pressed="' + (i === st.stage) + '"><span>' + (i + 1) + '. ' + p + '</span>' + K.inl(S[1][i]) + '</button>'; }).join('') + '</div>' +
        '<p class="hk-hint">Notice how few of these are attacks. Each is a normal question asked by someone who should not be allowed to, and each answer decides the next question.</p>';
    }
    r.addEventListener('click', function (e) {
      var b = pick(r, 'data-sv', e); if (b) { st.s = b.getAttribute('data-sv'); st.stage = 0; draw(); return; }
      b = pick(r, 'data-next', e); if (b) { st.stage = (st.stage + 1) % 4; draw(); return; }
      b = pick(r, 'data-g', e); if (b) { st.stage = +b.getAttribute('data-g'); draw(); return; }
      b = e.target.closest('[data-id]'); if (b && r.contains(b)) { st.stage = +b.getAttribute('data-id').split(':')[1]; draw(); }
    });
    draw();
    return r;
  };

  /* ================= hkweblayers ================= */
  var WL = [
    { n: 'Read what is already there', req: 8, noise: 0, ex: 'Headers, page source, robots.txt, sitemap.xml, JavaScript files, the TLS certificate.', log: ['203.0.113.50 "GET / HTTP/1.1" 200', '203.0.113.50 "GET /robots.txt HTTP/1.1" 200', '203.0.113.50 "GET /static/app.js HTTP/1.1" 200'], see: 'Looks like one visitor reading the site. Nothing stands out.' },
    { n: 'Recognise the stack', req: 15, noise: 1, ex: 'Cookie names are fingerprints (PHPSESSID, JSESSIONID, connect.sid, laravel_session), and so are error pages, favicons and default files.', log: ['203.0.113.50 "GET /favicon.ico HTTP/1.1" 200', '203.0.113.50 "GET /no-such-page HTTP/1.1" 404', '203.0.113.50 "GET /static/ HTTP/1.1" 403'], see: 'A few odd requests. One or two 404s are normal browsing.' },
    { n: 'Check the usual mistakes by name', req: 30, noise: 2, ex: '/.git/HEAD, /.env, /backup.zip, /server-status, /admin, /phpinfo.php, and the default paths of the framework found.', log: ['203.0.113.50 "GET /.git/HEAD HTTP/1.1" 404', '203.0.113.50 "GET /.env HTTP/1.1" 404', '203.0.113.50 "GET /backup.zip HTTP/1.1" 404', '203.0.113.50 "GET /server-status HTTP/1.1" 403'], see: 'A short run of probes for files no visitor would ask for. Worth an alert on its own: nobody links to /.env.' },
    { n: 'Then guess: directory brute force', req: 4000, noise: 3, ex: 'Thousands of paths from a wordlist, keeping the interesting answers (200, 301, 401, 403). Loud, which is exactly how a defender spots it.', log: ['203.0.113.50 "GET /admin HTTP/1.1" 404', '203.0.113.50 "GET /wp-login.php HTTP/1.1" 404', '203.0.113.50 "GET /backup.zip HTTP/1.1" 404', '203.0.113.50 "GET /old HTTP/1.1" 404', '… 4,000 more in under a minute …'], see: 'A block of 404s from one address in seconds, in alphabetical or wordlist order. Easy to see, easy to rate-limit.' }
  ];
  W.hkweblayers = function () {
    var r = HK.wrap('Web enumeration, from quiet to loud', 'Do it in layers, quietest first. Each layer sends more requests than the one before and leaves a clearer line in the server log. Select a layer to see both sides.');
    var st = { i: 3 }, ctl = h('div', { class: 'hk-ctl' }), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(out);
    function draw() {
      var mx = Math.log(4000), L = WL[st.i];
      out.innerHTML = '<ol class="hk-wl" aria-label="Four layers of web enumeration">' + WL.map(function (w, i) {
        return '<li><button type="button" class="hk-wlb' + (i === st.i ? ' on' : '') + '" data-l="' + i + '" aria-pressed="' + (i === st.i) + '"><span class="hk-wn">' + (i + 1) + '</span><b>' + esc(w.n) + '</b><span class="hk-wbar" role="img" aria-label="about ' + HK.num(w.req) + ' requests"><i class="n' + w.noise + '" style="width:' + Math.round(Math.log(w.req) / mx * 100) + '%"></i></span><em>' + (w.req >= 1000 ? 'thousands' : '~' + w.req) + ' requests</em></button></li>';
      }).join('') + '</ol><div class="hk-det"><h5>' + (st.i + 1) + '. ' + esc(L.n) + '</h5><p><b>What it is</b>' + esc(L.ex) + '</p><p><b>The server log</b></p><pre class="hk-pre">' + L.log.map(function (x) { return esc(x).replace(/ (404|403)$/, ' <span class="w">$1</span>').replace(/ (200)$/, ' <span class="o">$1</span>'); }).join('\n') + '</pre><p><b>The defender sees</b>' + esc(L.see) + '</p></div>';
    }
    r.addEventListener('click', function (e) { var b = pick(r, 'data-l', e); if (b) { st.i = +b.getAttribute('data-l'); draw(); var n = r.querySelector('.hk-wlb.on'); if (n) n.focus(); } });
    draw();
    return r;
  };

  /* ================= hkdoors ================= */
  var DOORS = [
    { id: 'host', n: 'A service on a host', icon: 'server', ex: 'An address that answers on 22, 80, 443...', is: 'a service running on a host', door: 'a network credential or a flaw in that service', ch: [['hack-ssh', 'SSH'], ['hack-web', 'Web and API']], tone: 'acc' },
    { id: 'infra', n: 'Network infrastructure', icon: 'router', ex: 'A gateway or switch answering on 23, 80 or SNMP 161.', is: 'a service on network infrastructure', door: 'the same as a host, but compromising it can expose every host behind it', ch: [['hack-enum', 'Enumeration (SNMP)'], ['hack-spoof', 'Spoofing']], tone: 'acc' },
    { id: 'auth', n: 'A login you cannot pass', icon: 'lock', ex: 'A login prompt, and no credential for it.', is: 'an authentication boundary', door: 'a weak or reused credential, a session flaw or a recovery-flow gap; never a cracked hash in this course', ch: [['sec-identity', 'Authentication'], ['sec-access', 'Authorisation and Sessions']], tone: 'warn' },
    { id: 'phys', n: 'A machine you can touch', icon: 'usb', ex: 'A laptop, or a USB port you can reach.', is: 'not a network question at all', door: 'an unlocked session, an unrestricted port or an unencrypted disk', ch: [['hack-physical', 'Physical and Local Access']], tone: 'bad' },
    { id: 'foot', n: 'A foothold you already have', icon: 'user', ex: 'One account on one host.', is: 'a post-access question', door: 'a misconfigured permission, not a new door', ch: [['hack-priv', 'Privilege Escalation: Machines, Containers and Cloud']], tone: 'ok' }
  ];
  W.hkdoors = function () {
    var r = HK.wrap('Which door is actually open?', 'Every row of the enumeration tables answers one question: given a target, which door is open, and what does opening it take? Pick what you are looking at; the course is organised around this map.');
    var st = { d: 'host' }, fig = h('div'), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(fig); r.appendChild(out);
    function draw() {
      var id = HK.uid('dr'), B = '', cx = 360, cy = 100, pos = [[110, 40], [110, 160], [360, 188], [610, 160], [610, 40]], D = DOORS;
      D.forEach(function (d, i) { B += HK.link({ x1: cx, y1: cy, x2: pos[i][0], y2: pos[i][1], tone: d.id === st.d ? 'ok' : 'mute', thick: d.id === st.d, flow: d.id === st.d, dim: d.id !== st.d, id: id }); });
      B += HK.node({ x: cx, y: cy, w: 120, h: 56, label: 'The target', sub: 'which door?', icon: 'shield', tone: 'warn' });
      D.forEach(function (d, i) { B += HK.node({ x: pos[i][0], y: pos[i][1], w: 190, h: 44, label: d.n, icon: d.icon, tone: d.id === st.d ? d.tone : 'mute', on: d.id === st.d, id: d.id, dim: d.id !== st.d }); });
      fig.innerHTML = HK.svg({ w: 720, h: 214, body: B, label: 'Five doors into a target', id: id, min: 600 });
      var d = D.filter(function (x) { return x.id === st.d; })[0];
      out.innerHTML = '<div class="hk-det"><h5>' + esc(d.n) + '</h5><p><b>You are looking at</b>' + esc(d.ex) + '</p><p><b>It is</b>' + esc(d.is) + '</p><p><b>The door is</b>' + esc(d.door) + '</p><p><b>Covered in</b>' + d.ch.map(function (c) { return '<a href="#' + c[0] + '">' + esc(c[1]) + '</a>'; }).join(', ') + '</p></div>' +
        '<p class="hk-hint">A port open on a router rather than a server changes what compromising it gets you (everything behind it) but not how you reach it: find the service, then find its weakness.</p>';
    }
    r.addEventListener('click', function (e) { var n = e.target.closest('[data-id]'); if (n && r.contains(n)) { st.d = n.getAttribute('data-id'); draw(); } });
    draw();
    return r;
  };

  window.__hklab = window.__hklab || {};
  window.__hklab.dns = { poisonOdds: poisonOdds, mailEval: mailEval, dnsRows: dnsRows };
})();
