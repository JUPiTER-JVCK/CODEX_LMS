/* Ethical Hacking, chapters 1 and 2: rules, law and the lab; OSINT and passive reconnaissance. Eight widgets:
   hkchain    the kill chain as a ladder, with the ATT&CK and PTES equivalents, what the defender can see, and where the chain breaks
   hkscope    a scope list drawn over two address blocks; click an address or type a name and see why it is in or out
   hklab      which network mode keeps a vulnerable VM away from your real network (the four questions of Lab 0)
   hkmap      the course as a route in the order of a test, with your own progress on each stop
   hkosint    public sources joined to the facts they yield; select either side to see the links
   hkct       what a certificate writes into the public log, and what a stranger or a defender can read from it
   hkentropy  how random a string looks, and which known key format it matches
   hkexif     what the metadata in one photo gives away, and how much each decimal place of GPS narrows it
   Everything here is a model of data the chapters give you. Nothing sends a packet. */
(function () {
  'use strict';
  if (!window.__core || !window.__hk) return;
  var K = window.__core, $ = K.$, esc = K.esc, h = K.h, inl = K.inl, HK = window.__hk, W = window.__widgets = window.__widgets || {};
  function pick(root, attr, e) { var b = e.target.closest('[' + attr + ']'); return b && root.contains(b) ? b : null; }

  /* ================= hkchain ================= */
  var KC = [
    { id: 'recon', n: 'Reconnaissance', vis: 1, att: 'Learn who and what the target is: names, address ranges, staff, software. Passive sources cost the target nothing; active probing does not.',
      def: 'Passive reconnaissance leaves nothing at all to see. Active probing (scans, banner grabs, directory guessing) shows in firewall, DNS and web logs.', brk: 'Publish less, watch the certificate logs for your own names, and make sure what answers anyone has no reason to be secret.',
      tac: ['Reconnaissance', 'Resource Development'], ptes: 'Intelligence gathering', ch: [['hack-osint', 'OSINT'], ['hack-dns', 'DNS'], ['hack-enum', 'Enumeration']] },
    { id: 'weapon', n: 'Weaponisation', vis: 0, att: 'Prepare the means: a phishing page, a look-alike domain, a tool aimed at a known flaw. All of it happens on the attacker\'s own machines.',
      def: 'Nothing to see: this stage never touches your network. You can only watch for its results (a new look-alike domain registered, a certificate issued for it).', brk: 'You cannot break this link from the outside, which is why the links on both sides matter so much.',
      tac: ['Resource Development'], ptes: 'Threat modelling and vulnerability analysis', ch: [['hack-dns', 'look-alike domains']] },
    { id: 'deliver', n: 'Delivery', vis: 2, att: 'Put the lure or the request in front of the target: an email, a link, a request to an exposed service, a USB drive, a forged answer on the local network.',
      def: 'Mail-gateway logs, web and proxy logs, USB attach events, and an ARP cache that changes its mind.', brk: 'Mail filtering and SPF, DKIM and DMARC; MFA that resists phishing; device control; switch features that stop forged ARP and DHCP.',
      tac: ['Initial Access'], ptes: 'Exploitation', ch: [['sec-identity/phishing', 'Phishing'], ['hack-physical', 'USB'], ['hack-spoof', 'Spoofing']] },
    { id: 'exploit', n: 'Exploitation', vis: 3, att: 'Use a weakness to act as someone else: a guessed credential, an injection flaw, a missing ownership check, a server tricked into fetching an internal address.',
      def: 'Authentication logs, web logs and error spikes. Brute force, spraying and injection attempts have recognisable shapes.', brk: 'Patching, keys instead of passwords, parameterised queries, an authorisation check on every object, rate limits.',
      tac: ['Initial Access', 'Execution', 'Credential Access'], ptes: 'Exploitation', ch: [['hack-ssh', 'SSH'], ['hack-web', 'Web and API'], ['sec-identity', 'Authentication']] },
    { id: 'install', n: 'Installation', vis: 2, att: 'Make the access survive a reboot or a password change: a new account, a new key in authorized_keys, a scheduled job, a more privileged role.',
      def: 'New accounts and keys, new SUID files, new scheduled tasks. A baseline you compare against on a schedule finds them.', brk: 'Least privilege, alert on any change to the privileged set, and treat a new SSH key as an event.',
      tac: ['Persistence', 'Privilege Escalation', 'Stealth'], ptes: 'Post-exploitation', ch: [['hack-priv', 'Privilege Escalation: Machines, Containers and Cloud']] },
    { id: 'c2', n: 'Command and control', vis: 2, att: 'A channel back to the attacker, usually over something the network already allows: DNS, HTTPS, or an SSH tunnel used to reach further in.',
      def: 'DNS and proxy logs: long random names, a regular beat, one client asking about one rare domain; SSH sessions that open forwards.', brk: 'Force every machine through your own resolver, filter egress, log every query, and forbid forwarding where it is not needed.',
      tac: ['Command and Control', 'Lateral Movement'], ptes: 'Post-exploitation', ch: [['hack-dns', 'DNS tunnelling'], ['hack-ssh', 'Pivoting']] },
    { id: 'act', n: 'Actions on objectives', vis: 3, att: 'What the intrusion was for: read or copy data, change it, encrypt it, or use the access to reach a bigger target.',
      def: 'Unusual volume leaving, access to objects nobody normally opens, and cloud audit logs. This is the loudest stage, and often the first one anyone notices.', brk: 'Segmentation, short-lived credentials, backups that cannot be reached from the same account, and a rehearsed response plan.',
      tac: ['Collection', 'Exfiltration', 'Impact'], ptes: 'Post-exploitation, then reporting', ch: [['hack-priv/iam', 'Cloud'], ['sec-supply', 'Supply chain'], ['hack-blue', 'Reporting']] }
  ];
  var VIS = ['blind spot', 'faint', 'visible', 'loud'], VCLS = ['bad', 'warn', 'ok', 'ok'];
  W.hkchain = function () {
    var r = HK.wrap('One intrusion, three maps', 'The Kill Chain, MITRE ATT&CK and PTES describe the same story at different levels of detail. Choose a stage to see what the attacker does there, what a defender can see, and which chapter of this course covers it.');
    var st = { s: 'recon', view: 'att' }, ctl = h('div', { class: 'hk-ctl' }), body = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(body);
    function draw() {
      ctl.innerHTML = HK.row('Look from', HK.chips([['att', 'the attacker\'s side'], ['def', 'the defender\'s side']], st.view, 'data-v'));
      var cur = KC.filter(function (x) { return x.id === st.s; })[0];
      body.innerHTML = '<ol class="hk-kcs" aria-label="The seven stages of the Cyber Kill Chain">' + KC.map(function (x, i) {
        var tone = st.view === 'def' ? ' hk-kt-' + VCLS[x.vis] : '';
        return '<li><button type="button" class="hk-kb' + tone + (x.id === st.s ? ' on' : '') + '" data-s="' + x.id + '" aria-pressed="' + (x.id === st.s) + '"><span class="hk-kn">' + (i + 1) + '</span><b>' + esc(x.n) + '</b>' +
          '<span class="hk-kd" aria-hidden="true">' + [0, 1, 2].map(function (d) { return '<i class="' + (d < x.vis ? 'f' : '') + '"></i>'; }).join('') + '</span>' +
          '<small>' + (st.view === 'def' ? 'defender: ' + VIS[x.vis] : esc(x.tac[0])) + '</small></button></li>';
      }).join('') + '</ol>';
      var links = cur.ch.map(function (c) { return '<a href="#' + c[0] + '">' + esc(c[1]) + '</a>'; }).join(', ');
      body.innerHTML += '<div class="hk-det"><h5>' + (KC.indexOf(cur) + 1) + '. ' + esc(cur.n) + '</h5>' +
        (st.view === 'att' ? '<p><b>The attacker</b>' + esc(cur.att) + '</p><p><b>You would see</b>' + esc(cur.def) + '</p>' : '<p><b>You would see</b>' + esc(cur.def) + '</p><p><b>Break it by</b>' + esc(cur.brk) + '</p>') +
        '<p><b>ATT&amp;CK tactic</b>' + cur.tac.map(function (t) { return '<code>' + esc(t) + '</code>'; }).join(' ') + ' &nbsp; <b>PTES</b>' + esc(cur.ptes) + '</p><p><b>In this course</b>' + links + '</p></div>' +
        '<p class="hk-hint">The three dots show how much of each stage a defender can normally see. Weaponisation has none, which is why defence concentrates on the stages either side of it.</p>';
    }
    r.addEventListener('click', function (e) {
      var b = pick(r, 'data-s', e); if (b) { st.s = b.getAttribute('data-s'); draw(); var n = body.querySelector('.hk-kb.on'); if (n) n.focus(); return; }
      b = pick(r, 'data-v', e); if (b) { st.view = b.getAttribute('data-v'); draw(); }
    });
    draw();
    return r;
  };

  /* ================= hkscope ================= */
  var SC_ALLOWED = ['192.0.2.0/24', '198.51.100.64/26'], SC_EXCL = ['192.0.2.2/32', '192.0.2.128/25'], SC_DOMAIN = 'lab.test';
  function scopeVerdict(ipText, allowed) {
    var ip = HK.ip4(ipText);
    if (ip === null) return null;
    var ex = SC_EXCL.filter(function (c) { return HK.inCidr(ip, c); })[0], ok = allowed.filter(function (c) { return HK.inCidr(ip, c); })[0];
    if (ex) return { v: 'bad', head: 'OUT: excluded', why: 'It matches the exclusion <code>' + ex + '</code>, and exclusions always win, even when an allowed range also contains it.' };
    if (ok) return { v: 'ok', head: 'in scope', why: 'It matches <code>' + ok + '</code> and no exclusion.' };
    return { v: 'mute', head: 'OUT: not listed', why: 'No allowed range contains it. Anything the document does not name is off limits.' };
  }
  W.hkscope = function () {
    var r = HK.wrap('Is this address in scope?', 'The scope document from the chapter, drawn over the two address blocks it touches. Click any square, or type an address or a name. Exclusions beat inclusions, and a name is matched exactly, not by "contains".');
    var st = { ip: '198.51.100.70', typo: false, name: 'lab.test.evil.example' }, out = h('div', { 'aria-live': 'polite' });
    var ctl = h('div', { class: 'hk-ctl' }), grids = h('div', { class: 'hk-sg' }), nm = h('div');
    r.appendChild(ctl); r.appendChild(grids); r.appendChild(out); r.appendChild(nm);
    function cells(base) {
      var allowed = st.typo ? ['192.0.2.0/24', '198.51.100.64/24'] : SC_ALLOWED, html = '';
      for (var i = 0; i < 256; i++) {
        var ip = base + i, v = scopeVerdict(ip, allowed);
        html += '<i class="hk-sc hk-sc-' + v.v + (ip === st.ip ? ' sel' : '') + '" data-ip="' + ip + '" title="' + ip + '"></i>';
      }
      return html;
    }
    function count() { var n = 0; for (var b = 0; b < 2; b++) for (var i = 0; i < 256; i++) { var v = scopeVerdict((b ? '198.51.100.' : '192.0.2.') + i, st.typo ? ['192.0.2.0/24', '198.51.100.64/24'] : SC_ALLOWED); if (v.v === 'ok') n++; } return n; }
    function naive(n) { return n.indexOf(SC_DOMAIN) >= 0; }
    function exact(n) { n = n.toLowerCase().replace(/\.$/, ''); return n === SC_DOMAIN || n.slice(-(SC_DOMAIN.length + 1)) === '.' + SC_DOMAIN; }
    function draw() {
      ctl.innerHTML = HK.row('Address', '<input type="text" class="hk-in" value="' + esc(st.ip) + '" data-ip-in aria-label="An IPv4 address to check" spellcheck="false" autocomplete="off"> ' + HK.chips([['198.51.100.70', '.70'], ['198.51.100.200', '.200'], ['192.0.2.2', '192.0.2.2'], ['192.0.2.200', '192.0.2.200'], ['203.0.113.9', 'outside']], st.ip, 'data-pre')) +
        HK.row('The paperwork', HK.check('data-typo', 'typo', 'Mistake: write 198.51.100.64/24 instead of /26', st.typo, 'a single character in the prefix length'));
      grids.innerHTML = [['192.0.2.', '192.0.2.0/24'], ['198.51.100.', '198.51.100.0/24']].map(function (g) {
        return '<figure><figcaption><code>' + g[1] + '</code></figcaption><div class="hk-sgrid" aria-hidden="true">' + cells(g[0]) + '</div></figure>';
      }).join('') + '<div class="hk-sleg"><span><i class="hk-sc hk-sc-ok"></i>in scope</span><span><i class="hk-sc hk-sc-bad"></i>excluded</span><span><i class="hk-sc hk-sc-mute"></i>not listed</span><span class="hk-out">' + count() + ' addresses in scope' + (st.typo ? ' (should be 191: 192 too many)' : '') + '</span></div>';
      var v = scopeVerdict(st.ip, st.typo ? ['192.0.2.0/24', '198.51.100.64/24'] : SC_ALLOWED);
      out.innerHTML = v ? HK.verdict(v.v, v.head, '<b>' + esc(st.ip) + '</b>: ' + v.why) : HK.verdict('mute', 'not an address', 'Type four numbers from 0 to 255 separated by dots, for example <code>192.0.2.44</code>.');
      nm.innerHTML = '<div class="hk-det"><h5>Names are matched differently: the domain in scope is <code>' + SC_DOMAIN + '</code></h5><div class="hk-nm">' +
        ['dev.lab.test', 'lab.test', 'notlab.test', 'lab.test.evil.example', 'LAB.TEST.'].map(function (n) {
          var a = naive(n), b = exact(n), bad = a && !b;
          return '<div class="hk-nr' + (bad ? ' bad' : '') + '"><code>' + esc(n) + '</code><span>"contains" says <b class="' + (a ? 'hk-warn-t' : 'hk-mute-t') + '">' + (a ? 'yes' : 'no') + '</b></span><span>exact match says <b class="' + (b ? 'hk-ok-t' : 'hk-bad-t') + '">' + (b ? 'yes' : 'no') + '</b></span>' + (bad ? '<em>someone else\'s name</em>' : '') + '</div>';
        }).join('') + '</div><p class="hk-hint">A name is in scope when it <i>is</i> the domain or ends with a dot plus the domain. The red rows are what a careless <code>"lab.test" in name</code> check would let you attack.</p></div>';
    }
    r.addEventListener('click', function (e) {
      var c = pick(r, 'data-ip', e); if (c && c.tagName === 'I') { st.ip = c.getAttribute('data-ip'); draw(); return; }
      c = pick(r, 'data-pre', e); if (c) { st.ip = c.getAttribute('data-pre'); draw(); return; }
      c = pick(r, 'data-typo', e); if (c && c.tagName === 'INPUT') { st.typo = c.checked; draw(); }
    });
    r.addEventListener('input', function (e) {
      if (e.target.hasAttribute('data-ip-in')) { st.ip = e.target.value; var pos = e.target.selectionStart; draw(); var i = r.querySelector('[data-ip-in]'); i.focus(); i.setSelectionRange(pos, pos); }
    });
    draw();
    return r;
  };

  /* ================= hklab ================= */
  var LAB_MODES = [['host', 'Host-only (isolated)'], ['nat', 'NAT (shared Internet)'], ['bridged', 'Bridged (on your Wi-Fi)']];
  W.hklab = function () {
    var r = HK.wrap('Is my lab really isolated?', 'Choose how the vulnerable VM is networked and how the web target is published. The four questions are the ones Lab 0 asks; all four answers must be "no".');
    var st = { mode: 'host', pub: 'local' }, ctl = h('div', { class: 'hk-ctl' }), fig = h('div'), qs = h('div');
    r.appendChild(ctl); r.appendChild(fig); r.appendChild(qs);
    function reach() {
      var m = st.mode;
      return { net: m !== 'host', lan: m !== 'host', inb: m === 'bridged', web: st.pub === 'all' };
    }
    function draw() {
      ctl.innerHTML = HK.row('VM network', HK.chips(LAB_MODES, st.mode, 'data-m')) + HK.row('Web target', HK.chips([['local', 'published on 127.0.0.1:3000'], ['all', 'published on 0.0.0.0:3000']], st.pub, 'data-p'));
      var q = reach(), id = HK.uid('lb'), L = function (o) { o.id = id; return HK.link(o); }, B = '';
      B += '<rect x="8" y="8" width="372" height="244" rx="14" class="hk-zone ok"/>' + HK.text(22, 28, 'YOUR MAC', 'hk-cap', 'start');
      B += HK.node({ x: 96, y: 78, w: 150, label: 'Kali VM', sub: 'attacker', icon: 'bug', tone: 'acc' }) + HK.node({ x: 292, y: 78, w: 150, label: 'Target VM', sub: 'deliberately weak', icon: 'server', tone: 'bad' }) +
        L({ x1: 170, y1: 78, x2: 216, y2: 78, tone: 'ok', arrow: true, flow: true }) +
        HK.node({ x: 190, y: 196, w: 220, label: 'Juice Shop container', sub: st.pub === 'local' ? '127.0.0.1:3000' : '0.0.0.0:3000', icon: 'box', tone: st.pub === 'local' ? 'ok' : 'bad' });
      B += HK.node({ x: 500, y: 78, w: 120, label: 'Home router', sub: 'your LAN', icon: 'router', tone: 'mute' }) + HK.node({ x: 500, y: 176, w: 120, label: 'Your phone', sub: 'on the Wi-Fi', icon: 'phone', tone: 'mute' }) + HK.node({ x: 640, y: 128, w: 110, label: 'Internet', icon: 'cloud', tone: 'mute' });
      B += L({ x1: 560, y1: 78, x2: 604, y2: 112, tone: 'mute' }) + L({ x1: 560, y1: 170, x2: 604, y2: 142, tone: 'mute' });
      // target to the LAN and Internet (outbound)
      if (st.mode === 'host') B += L({ x1: 372, y1: 78, x2: 436, y2: 78, tone: 'bad', dash: true }) + HK.cross(404, 78);
      else B += L({ x1: 372, y1: 78, x2: 436, y2: 78, tone: st.mode === 'nat' ? 'warn' : 'bad', arrow: true, flow: true, label: st.mode === 'nat' ? 'outbound' : 'both ways', ly: 64 });
      // inbound from the LAN
      if (st.mode === 'bridged') B += L({ d: 'M440 190 C 380 200, 350 140, 330 102', tone: 'bad', arrow: true, flow: true, label: 'phone can reach the VM', lx: 400, ly: 160 });
      // the container
      if (st.pub === 'all') B += L({ d: 'M440 190 C 410 196, 330 200, 300 198', tone: 'bad', arrow: true, flow: true });
      else B += L({ x1: 440, y1: 190, x2: 306, y2: 198, tone: 'ok', dash: true }) + HK.cross(376, 194);
      fig.innerHTML = HK.svg({ w: 720, h: 260, body: B, label: 'Lab network: ' + st.mode + ', web target published on ' + (st.pub === 'local' ? 'loopback only' : 'all addresses'), id: id, min: 600 });
      var rows = [
        ['Can the vulnerable VM reach the Internet?', q.net, st.mode === 'nat' ? 'NAT shares your connection, so it can call home.' : st.mode === 'bridged' ? 'It is a full member of your LAN.' : 'The host-only network has no route out.'],
        ['Can it reach your router and other devices?', q.lan, st.mode === 'host' ? 'Nothing is connected to the lab network but the lab.' : 'It can scan and attack whatever shares your network.'],
        ['Can other devices reach the VM?', q.inb, st.mode === 'bridged' ? 'Your phone sees it: so does anyone on that Wi-Fi.' : 'Inbound connections are not routed to it.'],
        ['Can your phone reach Juice Shop on :3000?', q.web, st.pub === 'all' ? '0.0.0.0 means "every interface", the Wi-Fi included.' : '127.0.0.1 means "this machine only".']
      ];
      var bad = rows.filter(function (x) { return x[1]; }).length;
      qs.innerHTML = '<ul class="hk-qs">' + rows.map(function (x) { return '<li class="' + (x[1] ? 'bad' : 'ok') + '"><b>' + (x[1] ? 'YES' : 'no') + '</b><span>' + esc(x[0]) + '<small>' + esc(x[2]) + '</small></span></li>'; }).join('') + '</ul>' +
        (bad ? HK.verdict('bad', 'Lab 0 fails: ' + bad + ' of 4', 'Fix the red rows before you start a single test. A vulnerable machine that others can reach is a liability, not a lab.') : HK.verdict('ok', 'Lab 0 passes', 'The vulnerable machines can only talk to each other and to your Mac. Take a snapshot and start.'));
    }
    r.addEventListener('click', function (e) {
      var b = pick(r, 'data-m', e); if (b) { st.mode = b.getAttribute('data-m'); draw(); return; }
      b = pick(r, 'data-p', e); if (b) { st.pub = b.getAttribute('data-p'); draw(); }
    });
    draw();
    return r;
  };

  /* ================= hkmap ================= */
  var STOPS = [
    ['hack-rules', 1, 'Rules and lab', 'before'], ['hack-osint', 2, 'OSINT', 'learn'], ['hack-dns', 3, 'DNS', 'learn'], ['hack-enum', 4, 'Enumeration', 'scan'],
    ['hack-physical', 5, 'Physical access', 'door'], ['hack-ssh', 6, 'SSH', 'door'], ['hack-spoof', 7, 'Spoofing', 'door'], ['hack-web', 8, 'Web and API', 'door'],
    ['hack-priv', 9, 'Privilege escalation', 'post'], ['hack-blue', 10, 'Report and capstone', 'end']
  ];
  var PHASE = { before: 'Before you start', learn: 'Intelligence gathering', scan: 'Scanning', door: 'Gaining access', post: 'Post-exploitation', end: 'Detect and report' };
  function chProgress(id) {
    var c = K.BYID && K.BYID[id], ids = [];
    if (!c) return [0, 0];
    (c.blocks || []).forEach(function (b) {
      if (b.t === 'exercise' || b.t === 'checkpoint') ids.push(b.id);
      if (b.t === 'project') { var n = b.blocks.filter(function (x) { return x.t === 'h' && x.level === 3; }).length; for (var i = 0; i < n; i++) ids.push(b.id + '#' + i); }
    });
    var d = ids.filter(function (i) { return K.S.done[i] !== undefined && K.S.done[i] !== false; }).length;
    return [d, ids.length];
  }
  W.hkmap = function (a) {
    var cur = a && a.cur;
    var r = HK.wrap('The course as a route', 'The chapters in the order of a real test. Each stop shows how many of its practice items you have finished. Select a stop to open it.');
    var ol = h('ol', { class: 'hk-route', 'aria-label': 'The ten chapters in order, grouped by phase of a test' }), groups = [];
    STOPS.forEach(function (s) { var g = groups[groups.length - 1]; if (g && g.k === s[3]) g.s.push(s); else groups.push({ k: s[3], s: [s] }); });
    ol.innerHTML = groups.map(function (g) {
      return '<li class="hk-ph"><span class="hk-rp">' + esc(PHASE[g.k]) + '</span><ol>' + g.s.map(function (s) {
        var p = chProgress(s[0]), pct = p[1] ? Math.round(p[0] * 100 / p[1]) : 0;
        return '<li class="' + (s[0] === cur ? 'here' : '') + (p[1] && p[0] === p[1] ? ' done' : '') + '"><a href="#' + s[0] + '"><i style="--p:' + pct + '"><b>' + s[1] + '</b></i><span>' + esc(s[2]) + '<small>' + (s[0] === cur ? 'you are here' : p[1] ? p[0] + ' of ' + p[1] + ' done' : '') + '</small></span></a></li>';
      }).join('') + '</ol></li>';
    }).join('');
    r.appendChild(ol);
    r.appendChild(h('p', { class: 'hk-hint', html: 'Each chapter ends with what the defender saw, so the route finishes where it began: with the owner, and with a report they can act on.' }));
    return r;
  };

  /* ================= hkosint ================= */
  var OS_FACTS = [['names', 'Names and addresses', 'hosts, ranges', 'hosts, address ranges and forgotten servers'], ['soft', 'Software in use', 'products, versions', 'products and versions, so which known flaws to look for'], ['people', 'People and addresses', 'names, email format', 'names, roles and the email convention, so who to phish'], ['leaks', 'Accidental leaks', 'keys, paths, GPS', 'keys, passwords, folder paths and locations'], ['trust', 'Who they trust', 'suppliers, providers', 'providers and suppliers to impersonate or attack instead']];
  var OS_SRC = [
    { id: 'whois', n: 'WHOIS, RDAP, ASN', ask: 'whois, RDAP, a query by AS number', yields: 'Registrar, name servers (the DNS provider), dates, and every address range the organisation announces.', def: 'Use a privacy service for registrant data, and keep the contact role mailbox watched.', f: ['names', 'trust'] },
    { id: 'dns', n: 'DNS records', ask: 'dig NS, MX, TXT, CNAME, SRV', yields: 'Mail provider, SaaS verification strings, the SPF list of everything allowed to send, aliases that show what a host really is.', def: 'Audit what each record reveals, and remove records that point at services you cancelled.', f: ['names', 'trust'] },
    { id: 'ct', n: 'Certificate transparency', ask: 'crt.sh, Cert Spotter', yields: 'Every host that ever held a public certificate, including staging, vpn and hr-portal that were never linked anywhere.', def: 'Watch the logs for your own domains; a certificate you did not order is a same-day alarm.', f: ['names'] },
    { id: 'search', n: 'Search engines, Wayback', ask: 'site:, filetype:, inurl:, intitle:', yields: 'Admin pages, exported spreadsheets, directory listings, old pages and JavaScript that name API endpoints.', def: 'Run the same operators against your own domain, as a free audit.', f: ['names', 'soft', 'leaks'] },
    { id: 'scan', n: 'Internet-wide scanners', ask: 'Shodan, Censys', yields: 'Open ports, banners, versions and certificates that scanners already recorded, without a packet from you.', def: 'Ask what the scanners already recorded about you, not whether someone will scan you.', f: ['soft', 'names'] },
    { id: 'code', n: 'Code hosts', ask: 'GitHub search, gitleaks, trufflehog', yields: 'Passwords and keys (still in history after deletion), internal host names, commit authors.', def: 'Run the same scanners on your own repositories before you push, and revoke anything that leaks.', f: ['leaks', 'names', 'people'] },
    { id: 'docs', n: 'Documents and photos', ask: 'exiftool, mdls', yields: 'Authors, software and versions, folder paths, printers, and GPS coordinates in photographs.', def: 'exiftool -all= can remove metadata from a photo; a PDF keeps the old metadata, so export the PDF afresh, and DOCX or XLSX metadata has to be edited inside the archive because ExifTool only reads those files.', f: ['people', 'leaks', 'soft'] },
    { id: 'people', n: 'Staff, job adverts, talks', ask: 'company site, LinkedIn, conference slides', yields: 'The email convention, the technology stack (a job advert is a software inventory), suppliers.', def: 'Assume the attacker knows all of it, and build controls (MFA, filtering, rate limits) that do not depend on secrecy.', f: ['people', 'soft', 'trust'] }
  ];
  W.hkosint = function () {
    var r = HK.wrap('Evidence board: a company seen without a packet', 'Eight public sources on the left, five kinds of fact on the right. Select a source to see what it yields and where the facts go, or select a fact to see every source that can supply it. Each source sees what the others cannot.');
    var st = { sel: 'ct', kind: 'src', mirror: false }, ctl = h('div', { class: 'hk-ctl' }), fig = h('div'), det = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(fig); r.appendChild(det);
    function draw() {
      ctl.innerHTML = HK.row('Show', HK.chips([['atk', 'what a stranger does'], ['def', 'the defender\'s mirror']], st.mirror ? 'def' : 'atk', 'data-mi'));
      var id = HK.uid('os'), B = '', selSrc = st.kind === 'src' ? OS_SRC.filter(function (s) { return s.id === st.sel; })[0] : null;
      function lit(s, f) { return st.kind === 'src' ? s.id === st.sel : f === st.sel; }
      OS_SRC.forEach(function (s, i) {
        var y = 34 + i * 46;
        s.f.forEach(function (f) {
          var fy = 56 + OS_FACTS.map(function (x) { return x[0]; }).indexOf(f) * 62, on = lit(s, f);
          B += HK.link({ d: 'M236 ' + y + ' C 340 ' + y + ', 380 ' + fy + ', 484 ' + fy, tone: on ? 'ok' : 'mute', thick: on, dim: !on, flow: on });
        });
      });
      OS_SRC.forEach(function (s, i) { B += HK.node({ x: 130, y: 34 + i * 46, w: 212, h: 34, label: s.n, tone: st.kind === 'src' && s.id === st.sel ? 'ok' : (st.kind === 'fact' && s.f.indexOf(st.sel) >= 0 ? 'ok' : 'acc'), id: 's:' + s.id, on: st.kind === 'src' && s.id === st.sel, dim: st.kind === 'fact' && s.f.indexOf(st.sel) < 0 }); });
      OS_FACTS.forEach(function (f, i) { B += HK.node({ x: 590, y: 56 + i * 62, w: 210, h: 46, label: f[1], sub: f[2], tone: st.kind === 'fact' && st.sel === f[0] ? 'ok' : (selSrc && selSrc.f.indexOf(f[0]) >= 0 ? 'ok' : 'warn'), id: 'f:' + f[0], on: st.kind === 'fact' && st.sel === f[0], dim: !!selSrc && selSrc.f.indexOf(f[0]) < 0 }); });
      B += HK.text(130, 12, 'SOURCES (NO PACKET TO THE TARGET)', 'hk-cap') + HK.text(590, 12, 'WHAT YOU END UP KNOWING', 'hk-cap');
      fig.innerHTML = HK.svg({ w: 720, h: 380, body: B, label: 'Public sources joined to the facts they yield', id: id, min: 600 });
      if (st.kind === 'src') {
        det.innerHTML = '<div class="hk-det"><h5>' + esc(selSrc.n) + '</h5><p><b>' + (st.mirror ? 'Your move' : 'The question') + '</b>' + esc(st.mirror ? selSrc.def : selSrc.ask) + '</p><p><b>What it yields</b>' + esc(selSrc.yields) + '</p><p><b>Feeds</b>' + selSrc.f.map(function (f) { return '<code>' + esc(OS_FACTS.filter(function (x) { return x[0] === f; })[0][1]) + '</code>'; }).join(' ') + '</p></div>';
      } else {
        var fa = OS_FACTS.filter(function (x) { return x[0] === st.sel; })[0], from = OS_SRC.filter(function (s) { return s.f.indexOf(st.sel) >= 0; });
        det.innerHTML = '<div class="hk-det"><h5>' + esc(fa[1]) + '</h5><p><b>Why it matters</b>' + esc(fa[3]) + '.</p><p><b>' + from.length + ' sources can supply it</b>' + from.map(function (s) { return '<code>' + esc(s.n) + '</code>'; }).join(' ') + '</p><p class="hk-hint">' + (from.length > 2 ? 'Because so many sources overlap, hiding it from one of them changes little. Plan for the attacker already knowing it.' : 'Few sources reach this, so it is worth protecting at each one.') + '</p></div>';
      }
    }
    r.addEventListener('click', function (e) {
      var n = e.target.closest('[data-id]');
      if (n && r.contains(n)) { var v = n.getAttribute('data-id').split(':'); st.kind = v[0] === 's' ? 'src' : 'fact'; st.sel = v[1]; draw(); return; }
      var b = pick(r, 'data-mi', e); if (b) { st.mirror = b.getAttribute('data-mi') === 'def'; draw(); }
    });
    draw();
    return r;
  };

  /* ================= hkct ================= */
  function ctScenario(kind) {
    var A = [{ label: 'Site owner', sub: 'lab.test' }, { label: 'Certificate authority', sub: 'public CA' }, { label: 'Public CT log', sub: 'append-only' }, { label: 'A stranger', sub: 'or your monitor' }], S, V;
    if (kind === 'public') {
      S = [{ f: 0, t: 1, label: 'order: www, staging, hr-portal', kind: 'req', note: 'The owner asks for one certificate that covers three host names. **Every name goes into the certificate itself**, in the Subject Alternative Name field.' },
        { f: 1, t: 0, label: 'signed certificate', kind: 'ok', note: 'The CA checks the owner controls the names and signs. So far it is private between the two.' },
        { f: 1, t: 2, label: 'write it to the public log', kind: 'data', note: 'Browsers refuse a public certificate that is not in a log, so the CA **must** publish it. This is the security feature: a certificate nobody can hide cannot be forged in secret.' },
        { f: 3, t: 2, label: 'search *.lab.test', kind: 'req', note: 'Anyone can read the log. `crt.sh` is a search box over it, with a JSON mode. No packet goes to lab.test.' },
        { f: 2, t: 3, label: 'staging, hr-portal, www', kind: 'bad', note: 'The answer lists **hosts that no web page links to**. For an attacker that is a scan list; the names `staging` and `hr-portal` also say what each one is for.' },
        { f: 2, t: 0, label: 'monitor: new certificate', kind: 'ok', note: 'The same log is the **defender\'s** tool. Watch it for your own domains (an RSS feed, or Cert Spotter): a certificate you did not order is a same-day alarm.' }];
      V = { cls: 'warn', head: 'names leak, intent is good', text: 'Certificate Transparency exposes a mistaken or malicious certificate and, as a side effect, your inventory. Watch the log yourself.' };
    } else if (kind === 'wild') {
      S = [{ f: 0, t: 1, label: 'order: *.lab.test', kind: 'req', note: 'A **wildcard** certificate covers every one-label subdomain with a single entry.' },
        { f: 1, t: 0, label: 'signed certificate', kind: 'ok', note: 'Signed as usual.' },
        { f: 1, t: 2, label: 'write *.lab.test to the log', kind: 'data', note: 'The log gets one line: the wildcard. The individual host names are **not** written.' },
        { f: 3, t: 2, label: 'search *.lab.test', kind: 'req', note: 'The stranger searches the same way.' },
        { f: 2, t: 3, label: '*.lab.test (no host names)', kind: 'ok', note: 'The search shows that a certificate exists, but not that `staging` or `hr-portal` do.' }];
      V = { cls: 'warn', head: 'hidden, at a price', text: 'A wildcard hides host names, but one stolen private key now speaks for every subdomain at once. Weigh the two.' };
    } else {
      S = [{ f: 0, t: 1, label: 'order for internal hosts', kind: 'req', note: 'Internal hosts get certificates from a **private** certificate authority that you run.' },
        { f: 1, t: 0, label: 'signed certificate', kind: 'ok', note: 'Signed by your own CA, trusted only by machines you configured.' },
        { f: 1, t: 2, label: 'nothing is published', kind: 'none', note: 'A private CA does not write to the public logs: browsers outside your organisation would not trust it anyway.' },
        { f: 3, t: 2, label: 'search lab.test', kind: 'req', note: 'The stranger searches the public log.' },
        { f: 2, t: 3, label: 'no results for these hosts', kind: 'ok', note: 'The internal names are not there.' }];
      V = { cls: 'ok', head: 'names stay private', text: 'Right for internal hosts. The cost is that you must distribute and protect your own root certificate.' };
    }
    return { actors: A, steps: S, verdict: V };
  }
  W.hkct = function () {
    var r = HK.wrap('What a certificate writes into the public log', 'Step through three ways of getting a certificate. The log is public by design, so the question is what you are willing to have listed.');
    var st = { k: 'public' }, ctl = h('div', { class: 'hk-ctl' }), host = h('div');
    r.appendChild(ctl); r.appendChild(host);
    function draw() {
      ctl.innerHTML = HK.row('Certificate', HK.chips([['public', 'Public, one name per host'], ['wild', 'Wildcard'], ['private', 'Private CA']], st.k, 'data-k'));
      HK.stop(host); host.innerHTML = '';
      var S = ctScenario(st.k);
      host.appendChild(HK.seq({ label: 'Certificate transparency: ' + st.k, actors: S.actors, steps: S.steps, verdict: S.verdict }));
    }
    r.addEventListener('click', function (e) { var b = pick(r, 'data-k', e); if (b) { st.k = b.getAttribute('data-k'); draw(); } });
    draw();
    return r;
  };

  /* ================= hkentropy ================= */
  var EN_PRE = [['changeme', 'changeme'], ['password123', 'password123'], ['9fT2kQ7vXb1LmZ8pRw4Yc6NdA3sHjE0u', 'random 32'], ['AKIAIOSFODNN7EXAMPLE', 'AWS key id (docs example)'], ['ghp_' + 'aB3dE5fG7hJ9kL1mN3pQ5rS7tU9vW1xY3zA5', 'GitHub-style token (made up)'], ['3f786850e387550fdab836ed7e6dc881de23001b', 'git commit id'], ['550e8400-e29b-41d4-a716-446655440000', 'UUID']];
  var EN_PAT = [['AWS access key ID', /\bAKIA[0-9A-Z]{16}\b/], ['GitHub token', /\bgh[pousr]_[A-Za-z0-9]{36}\b/], ['Private key header', /-----BEGIN [A-Z ]*PRIVATE KEY-----/], ['Slack token', /\bxox[baprs]-[A-Za-z0-9-]{10,}/], ['JSON Web Token', /\beyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}/]];
  W.hkentropy = function () {
    var r = HK.wrap('How random does this string look?', 'Type or pick a string. Scanners combine two checks: a **pattern** for known formats, and **entropy**, the average surprise per character. Neither is enough alone.');
    var st = { v: EN_PRE[2][0] }, ctl = h('div', { class: 'hk-ctl' }), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(out);
    function draw(keep) {
      if (!keep) ctl.innerHTML = '<div class="hk-row"><input type="text" class="hk-in wide" data-in value="' + esc(st.v) + '" aria-label="A string to measure" spellcheck="false" autocomplete="off" autocapitalize="off"></div>' + HK.row('Try', HK.chips(EN_PRE.map(function (p, i) { return [String(i), p[1]]; }), '-', 'data-pre'));
      var s = st.v, e = HK.entropy(s), distinct = {}, i, hits = EN_PAT.filter(function (p) { return p[1].test(s); });
      for (i = 0; i < s.length; i++) distinct[s[i]] = (distinct[s[i]] || 0) + 1;
      var chars = Object.keys(distinct).sort(function (a, b) { return distinct[b] - distinct[a] || (a < b ? -1 : 1); }), mx = Math.max.apply(null, chars.map(function (c) { return distinct[c]; })) || 1;
      var cap = s.length > 1 ? Math.log(s.length) / Math.LN2 : 0, hex = /^[0-9a-f]{32,64}$/i.test(s) || /^[0-9a-f]{8}-([0-9a-f]{4}-){3}[0-9a-f]{12}$/i.test(s), pos = Math.min(100, e / 6 * 100);
      var verdict;
      if (!s) verdict = HK.verdict('mute', 'empty', 'Type something above.');
      else if (hits.length) verdict = HK.verdict('bad', 'known format: ' + hits[0][0], 'The pattern alone is enough to raise an alert. Verify whether the key still works, then revoke it: anything committed once is in the history for good.');
      else if (hex) verdict = HK.verdict('mute', 'a hash or an identifier', 'Hex strings and UUIDs are random-looking but are almost always commit ids, checksums or record ids, not secrets. This is the classic false alarm of an entropy check.');
      else if (s.length >= 20 && e >= 3.5) verdict = HK.verdict('warn', 'high entropy: look closer', 'At or above 3.5 bits per character and 20+ long: the chapter\'s rule flags this when the name beside it says key, token, secret or password.');
      else if (s.length < 12) verdict = HK.verdict('ok', 'too short to tell', 'A short string cannot score high however random it is: entropy can never exceed log2(length) = ' + cap.toFixed(1) + ' bits here.');
      else verdict = HK.verdict('ok', 'looks like words or a placeholder', 'Few distinct characters, repeated: this is what <code>changeme</code> and <code>your-key-here</code> look like.');
      out.innerHTML = '<div class="hk-ent"><div class="hk-stats"><span><b>' + s.length + '</b>characters</span><span><b>' + chars.length + '</b>distinct</span><span><b>' + e.toFixed(2) + '</b>bits per character</span></div>' +
        '<div class="hk-meter" role="img" aria-label="Entropy ' + e.toFixed(2) + ' of about 6 bits per character"><i class="z1"></i><i class="z2"></i><i class="z3"></i><u style="left:' + pos + '%"></u><span style="left:' + (3.5 / 6 * 100) + '%">3.5 the chapter\'s line</span></div>' +
        '<div class="hk-scale"><span>words, placeholders</span><span>hex, ids</span><span>random base64</span></div>' +
        '<div class="hk-hist" role="img" aria-label="How often each character appears">' + chars.slice(0, 40).map(function (c) { return '<span><i style="height:' + Math.round(distinct[c] / mx * 100) + '%"></i><em>' + esc(c === ' ' ? '␣' : c) + '</em></span>'; }).join('') + '</div></div>' + verdict +
        '<p class="hk-hint">The bars show how often each character appears. A flat, wide spread is high entropy; a few tall bars is low. Entropy measures how the characters are spread, not how the string was made: a counter that issues <code>100001</code>, <code>100002</code> is predictable whatever the number says.</p>';
    }
    r.addEventListener('input', function (e) { if (e.target.hasAttribute('data-in')) { st.v = e.target.value; draw(true); } });
    r.addEventListener('click', function (e) { var b = pick(r, 'data-pre', e); if (b) { st.v = EN_PRE[+b.getAttribute('data-pre')][0]; draw(); } });
    draw();
    return r;
  };

  /* ================= hkexif ================= */
  var DP = [[0, '111 km', 111000], [1, '11 km', 11100], [2, '1.1 km', 1110], [3, '110 m', 111], [4, '11 m', 11.1], [5, '1.1 m', 1.11]];
  W.hkexif = function () {
    var r = HK.wrap('What one photograph gives away', 'The camera\'s metadata sits beside the picture. Turn location tagging on and off, strip the file, and slide the number of decimal places to see how much each one narrows down where you stood.');
    var st = { gps: true, strip: false, dp: 4 }, ctl = h('div', { class: 'hk-ctl' }), body = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(body);
    var LAT = 51.507222, LON = -0.1275;
    function draw(keep) {
      if (!keep) ctl.innerHTML = HK.row('The camera', HK.check('data-g', 'gps', 'Location tagging on', st.gps)) + HK.row('Before sharing', HK.check('data-s', 'strip', 'Strip metadata (exiftool -all=)', st.strip)) +
        '<div class="hk-row"><span class="hk-lab">Decimal places</span><input type="range" min="0" max="5" step="1" value="' + st.dp + '" data-dp aria-label="Decimal places of the GPS coordinates"> <span class="hk-out" data-dpo></span></div>';
      var d = DP[st.dp], has = st.gps && !st.strip, meta = st.strip ? [] : [['Make / model', 'Example Phone 15'], ['Taken', '2026-06-14 18:42:07'], ['Software', 'Example OS 19.2'], ['Lens', '6.8 mm f/1.8']];
      if (has) meta.push(['GPS position', LAT.toFixed(st.dp) + ', ' + LON.toFixed(st.dp)]);
      var rows = meta.length ? meta.map(function (m) { return '<tr><th scope="row">' + esc(m[0]) + '</th><td><code>' + esc(m[1]) + '</code></td></tr>'; }).join('') : '<tr><td colspan="2" class="hk-mute-t">No metadata left in the file.</td></tr>';
      // an abstract street map, 300 m across: 1 px = 1 m. The circle is the area the coordinates could mean.
      var R = Math.min(d[2] / 2, 400) * 1, map = '<rect width="300" height="220" fill="var(--panel2)"/>';
      for (var i = 0; i < 5; i++) map += '<path d="M' + (i * 75) + ' 0V220" class="hk-street"/>';
      for (i = 0; i < 4; i++) map += '<path d="M0 ' + (i * 62 + 20) + 'H300" class="hk-street"/>';
      var bl = [[10, 28, 56, 26], [86, 28, 56, 26], [160, 28, 56, 26], [10, 90, 56, 26], [86, 90, 56, 26], [235, 90, 56, 26], [10, 152, 56, 26], [160, 152, 56, 26], [235, 152, 56, 26], [235, 28, 56, 26], [160, 90, 56, 26], [86, 152, 56, 26]];
      bl.forEach(function (b) { map += '<rect x="' + b[0] + '" y="' + b[1] + '" width="' + b[2] + '" height="' + b[3] + '" rx="3" class="hk-bld"/>'; });
      map += '<rect x="86" y="90" width="56" height="26" rx="3" class="hk-bld home"/>' + HK.text(92, 107, 'home', 'hk-cap', 'start');
      if (has) map += '<circle cx="128" cy="103" r="' + Math.max(R, 3) + '" class="hk-acc"/><circle cx="128" cy="103" r="3" class="hk-pin"/>';
      var lines = has ? ['<strong>Where:</strong> within about ' + d[1] + ' of the pin.', '<strong>When:</strong> a time, to the second.', '<strong>What:</strong> the device and its software version.', '<strong>Pattern:</strong> several photos give a routine: home, work, the school gate.'] : ['Nothing tied to a place or a time.'];
      body.innerHTML = '<div class="hk-ex"><table class="hk-meta" aria-label="Metadata in the file"><tbody>' + rows + '</tbody></table><div><svg viewBox="0 0 300 220" class="hk-mapsvg" role="img" aria-label="' + (has ? 'A map: the coordinates could mean anywhere inside the circle, about ' + d[1] + ' wide' : 'A map with no position') + '">' + map + '</svg><p class="hk-hint">The map is 300 m across. ' + (has ? 'The circle is the area these coordinates could mean.' : 'No position means no pin.') + '</p></div></div>' +
        HK.verdict(has ? (st.dp >= 4 ? 'bad' : 'warn') : 'ok', has ? 'a stranger learns' : 'nothing locational', has ? '<ul class="hk-ul">' + lines.map(function (l) { return '<li>' + l + '</li>'; }).join('') + '</ul>' : lines[0]) +
        '<p class="hk-hint">Four decimal places is about 11 metres. That is the precision the chapter\'s exercise prints, and it is enough to pick out one house.</p>';
      var o = r.querySelector('[data-dpo]'); if (o) o.textContent = st.dp + ' (' + d[1] + ')';
    }
    r.addEventListener('input', function (e) { if (e.target.hasAttribute('data-dp')) { st.dp = +e.target.value; draw(true); } });
    r.addEventListener('click', function (e) {
      var b = pick(r, 'data-g', e); if (b && b.tagName === 'INPUT') { st.gps = b.checked; draw(true); return; }
      b = pick(r, 'data-s', e); if (b && b.tagName === 'INPUT') { st.strip = b.checked; draw(true); }
    });
    draw();
    return r;
  };

  window.__hklab = window.__hklab || {};
  window.__hklab.rules = { scopeVerdict: scopeVerdict, chProgress: chProgress, ctScenario: ctScenario };
})();
