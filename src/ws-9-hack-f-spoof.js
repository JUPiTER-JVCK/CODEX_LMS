/* Ethical Hacking, chapter 7: spoofing and man-in-the-middle. Three widgets:
   hkarp      ARP on one network segment: normal, poisoned, and two defences, with the ARP caches changing step by step
   hktls      one packet drawn as nested layers: what an on-path observer can read under plain HTTP, HTTPS, encrypted DNS, ECH and a VPN
   hkreflect  a forged source address turning a small request into a large reply, and the one fix at the network edge
   Everything here is a model of data the chapter gives you. Nothing forges a packet. */
(function () {
  'use strict';
  if (!window.__core || !window.__hk) return;
  var K = window.__core, esc = K.esc, h = K.h, HK = window.__hk, W = window.__widgets = window.__widgets || {};
  function pick(root, attr, e) { var b = e.target.closest('[' + attr + ']'); return b && root.contains(b) ? b : null; }

  /* ================= hkarp ================= */
  var MAC = { router: 'a4:2b:b0:5c:11:09', pi: 'dc:a6:32:7e:41:b8', mac: '3c:22:fb:0a:91:6e' };
  function arpScenario(k) {
    var A = [{ label: 'Your Mac', sub: '192.168.1.23' }, { label: 'Router', sub: '192.168.1.1' }, { label: 'pi.lan', sub: '192.168.1.50' }];
    var C = function (v, c) { return ['Mac ARP cache', v, c]; }, R = function (v, c) { return ['Router ARP cache', v, c]; };
    var good = '192.168.1.1 → ' + MAC.router, bad = '192.168.1.1 → ' + MAC.pi, S, V;
    if (k === 'normal') {
      S = [{ f: 0, t: 1, label: 'who has 192.168.1.1?', kind: 'req', note: 'ARP asks a whole network segment a question: "who has this address?" It is a broadcast, so every device hears it.', state: [C('(empty)')] },
        { f: 1, t: 0, label: '192.168.1.1 is at ' + MAC.router.slice(0, 8) + '…', kind: 'ok', note: 'The owner answers. Nothing in the protocol proves the answer is true, but here it is.', state: [C(good, 'ok')] },
        { f: 0, t: 1, label: 'frames for the router', kind: 'data', note: 'Your Mac now addresses every outbound frame to the router\'s MAC. Traffic goes where you think it goes.', state: [C(good, 'ok')] }];
      V = { cls: 'ok', head: 'as designed', text: 'One question, one honest answer. The design assumes everyone on the segment is honest.' };
    } else if (k === 'poison') {
      S = [{ f: 0, t: 1, label: 'who has 192.168.1.1?', kind: 'req', note: 'The same honest start.', state: [C('(empty)')] },
        { f: 1, t: 0, label: '192.168.1.1 is at ' + MAC.router.slice(0, 8) + '…', kind: 'ok', note: 'The real router answers.', state: [C(good, 'ok')] },
        { f: 2, t: 0, label: '192.168.1.1 is at ' + MAC.pi.slice(0, 8) + '… (nobody asked)', kind: 'bad', note: 'A device on the same segment sends a **reply nobody asked for**: a "gratuitous ARP". Most systems accept it and overwrite their cache. One cheap forgery.', state: [C(bad, 'bad')] },
        { f: 2, t: 1, label: '192.168.1.23 is at ' + MAC.pi.slice(0, 8) + '…', kind: 'bad', note: 'Do the same to the router, claiming to be your Mac, and traffic is redirected **in both directions**.', state: [C(bad, 'bad'), R('192.168.1.23 → ' + MAC.pi, 'bad')] },
        { f: 0, t: 2, label: 'frames meant for the router', kind: 'warn', note: 'Your Mac addresses its frames to the cached MAC, which is now the impostor\'s. It reads, and may change, whatever it likes.', state: [C(bad, 'bad')] },
        { f: 2, t: 1, label: 'relayed onwards', kind: 'warn', note: 'The impostor passes everything on, so both sides keep working and nothing *seems* wrong. That is the man in the middle.', state: [R('192.168.1.23 → ' + MAC.pi, 'bad')] },
        { f: 0, t: 0, label: 'one MAC, two identities', kind: 'none', note: 'What a defender sees in `sec/arp.txt`: the same MAC address answers for both `router.lan` and `pi.lan`. One MAC on two names is a lead, not a verdict.', state: [['arp -a', '192.168.1.1 at ' + MAC.pi, 'bad'], ['', '192.168.1.50 at ' + MAC.pi, 'bad']] }];
      V = { cls: 'bad', head: 'on the path', text: 'Not a clever trick: one forged reply moves the attacker onto a path they were never on. Detect it by one MAC answering for two identities, or by the cache changing its mind.' };
    } else if (k === 'static') {
      S = [{ f: 0, t: 0, label: 'static entry pinned', kind: 'none', note: 'On the machines that matter most, the gateway\'s MAC is pinned by hand (`arp -S`).', state: [C(good + ' (static)', 'ok')] },
        { f: 2, t: 0, label: '192.168.1.1 is at ' + MAC.pi.slice(0, 8) + '…', kind: 'bad', note: 'The same forged reply arrives.', state: [C(good + ' (static)', 'ok')] },
        { f: 0, t: 0, label: 'ignored: static entries win', kind: 'none', note: 'A reply cannot overwrite an entry that was not learned. The attack simply does not take.', state: [C(good + ' (static)', 'ok')] }];
      V = { cls: 'ok', head: 'protected, by hand', text: 'Effective, but it does not scale: every host needs an entry that someone must keep correct. Fine for a gateway, hopeless for a building.' };
    } else {
      S = [{ f: 2, t: 0, label: '192.168.1.1 is at ' + MAC.pi.slice(0, 8) + '…', kind: 'bad', note: 'The forged reply leaves the impostor\'s port. It must pass the **switch** first.', state: [['Switch binding table', 'port 1: 192.168.1.1 = ' + MAC.router, 'ok'], ['', 'port 3: 192.168.1.50 = ' + MAC.pi, 'ok']] },
        { f: 2, t: 0, label: 'dropped by the switch (DAI)', kind: 'none', note: '**Dynamic ARP Inspection** compares every ARP packet with a table the switch learned from DHCP: 192.168.1.1 belongs to port 1, and this frame came in on port 3. It is discarded.', state: [['Mac ARP cache', good, 'ok']] },
        { f: 0, t: 0, label: 'logged for the defender', kind: 'none', note: 'The attempt is logged, so you also learn that something on port 3 is misbehaving. 802.1X would have stopped an unauthenticated device from sending anything at all.', state: [['Switch log', 'ARP violation on port 3', 'warn']] }];
      V = { cls: 'ok', head: 'stopped at the switch', text: 'Let the device that sits in a position of trust decide who may say what, instead of trusting every host\'s word for itself.' };
    }
    return { actors: A, steps: S, verdict: V };
  }
  W.hkarp = function () {
    var r = HK.wrap('Who owns this address? ARP on one network segment', 'ARP believes the first answer, and accepts even answers nobody asked for. Choose a situation; the picture shows where traffic goes, and the steps show each device\'s ARP cache changing.');
    var st = { k: 'poison' }, ctl = h('div', { class: 'hk-ctl' }), fig = h('div'), host = h('div');
    r.appendChild(ctl); r.appendChild(fig); r.appendChild(host);
    function draw() {
      var k = st.k, id = HK.uid('ar'), L = function (o) { o.id = id; return HK.link(o); }, B = '';
      ctl.innerHTML = HK.row('Situation', HK.chips([['normal', 'Normal'], ['poison', 'Poisoned'], ['static', 'Static ARP entry'], ['dai', 'Dynamic ARP Inspection']], k, 'data-k'));
      var pois = k === 'poison';
      B += HK.node({ x: 100, y: 78, w: 150, label: 'Your Mac', sub: '192.168.1.23', icon: 'laptop', tone: 'acc' }) + HK.node({ x: 360, y: 78, w: 120, label: 'Switch', sub: k === 'dai' ? 'DAI on' : 'one segment', icon: 'router', tone: k === 'dai' ? 'ok' : 'mute' }) +
        HK.node({ x: 620, y: 78, w: 150, label: 'Router', sub: '192.168.1.1', icon: 'router', tone: 'acc' }) + HK.node({ x: 360, y: 168, w: 170, label: 'pi.lan', sub: pois ? 'claims to be the router' : '192.168.1.50', icon: 'bug', tone: pois ? 'bad' : 'mute' });
      if (pois) B += L({ d: 'M150 100 C 200 160, 250 168, 270 168', tone: 'bad', arrow: true, flow: true }) + L({ d: 'M450 168 C 500 168, 570 150, 600 104', tone: 'bad', arrow: true, flow: true }) + L({ x1: 175, y1: 78, x2: 295, y2: 78, tone: 'mute', dash: true, dim: true }) + L({ x1: 425, y1: 78, x2: 545, y2: 78, tone: 'mute', dash: true, dim: true }) + HK.badge(360, 128, 'traffic goes via the impostor', 'bad', 190);
      else B += L({ x1: 175, y1: 78, x2: 295, y2: 78, tone: 'ok', arrow: true, flow: true }) + L({ x1: 425, y1: 78, x2: 545, y2: 78, tone: 'ok', arrow: true, flow: true }) + L({ x1: 360, y1: 146, x2: 360, y2: 112, tone: k === 'normal' ? 'mute' : 'bad', dash: true, dim: k === 'normal' });
      if (k === 'static') B += HK.badge(100, 118, 'static entry', 'ok') + HK.cross(360, 129);
      if (k === 'dai') B += HK.cross(360, 129);
      fig.innerHTML = HK.svg({ w: 720, h: 168, body: '<g transform="translate(0 -28)">' + B + '</g>', label: 'ARP on one segment: ' + k, id: id, min: 600 });
      HK.stop(host); host.innerHTML = '';
      var S = arpScenario(k);
      host.appendChild(HK.seq({ label: 'ARP: ' + k, actors: S.actors, steps: S.steps, verdict: S.verdict }));
    }
    r.addEventListener('click', function (e) { var b = pick(r, 'data-k', e); if (b) { st.k = b.getAttribute('data-k'); draw(); } });
    draw();
    return r;
  };

  /* ================= hktls ================= */
  var TL = [['http', 'Plain HTTP'], ['https', 'HTTPS'], ['doh', 'HTTPS + encrypted DNS'], ['ech', 'HTTPS + encrypted DNS + ECH'], ['vpn', 'Inside a VPN tunnel']];
  // visibility of each part to someone on the path: 1 readable, 0 hidden, 2 readable only by the VPN provider
  var TF = {
    ip: { http: 1, https: 1, doh: 1, ech: 1, vpn: 2 }, port: { http: 1, https: 1, doh: 1, ech: 1, vpn: 0 }, dns: { http: 1, https: 1, doh: 0, ech: 0, vpn: 0 },
    sni: { http: 1, https: 1, doh: 1, ech: 0, vpn: 0 }, url: { http: 1, https: 0, doh: 0, ech: 0, vpn: 0 }, hdr: { http: 1, https: 0, doh: 0, ech: 0, vpn: 0 }, body: { http: 1, https: 0, doh: 0, ech: 0, vpn: 0 },
    meta: { http: 1, https: 1, doh: 1, ech: 1, vpn: 2 }, tamper: { http: 1, https: 0, doh: 0, ech: 0, vpn: 0 }
  };
  W.hktls = function () {
    var r = HK.wrap('What can someone on the path actually read?', 'One request, drawn as the nested layers it travels in. Red means an on-path observer can read it; green means it is hidden. Choose how the connection is protected. TLS closed most of the gap, but not all of it.');
    var st = { k: 'https' }, ctl = h('div', { class: 'hk-ctl' }), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(out);
    function tag(v, t) { var c = v === 1 ? 'vis' : v === 2 ? 'vpn' : 'hid'; return '<span class="hk-pt2 ' + c + '">' + (v === 1 ? '👁 readable' : v === 2 ? '→ VPN provider sees it' : '🔒 hidden') + '</span>'; }
    function layer(cls, title, sub, v, inner) { return '<div class="hk-pk ' + (v === 1 ? 'vis' : v === 2 ? 'vpn' : 'hid') + '"><div class="hk-pkh"><b>' + title + '</b><small>' + sub + '</small>' + tag(v) + '</div>' + (inner || '') + '</div>'; }
    function draw() {
      var k = st.k, f = function (n) { return TF[n][k]; }, tls = k !== 'http';
      ctl.innerHTML = HK.row('The connection', HK.chips(TL, k, 'data-k'));
      var payload = layer('', 'Application data', 'the HTTP request and response', f('url'),
        '<div class="hk-pkf"><span class="' + (f('url') === 1 ? 'vis' : 'hid') + '">URL path and query</span><span class="' + (f('hdr') === 1 ? 'vis' : 'hid') + '">headers and cookies</span><span class="' + (f('body') === 1 ? 'vis' : 'hid') + '">pages, forms, passwords</span></div>');
      var inner = tls ? layer('', 'TLS', 'the handshake, then encrypted records', f('sni'), '<div class="hk-pkf"><span class="' + (f('sni') === 1 ? 'vis' : 'hid') + '">server name (SNI)</span></div>' + payload) : payload;
      var tcp = layer('', 'TCP', 'ports', f('port'), '<div class="hk-pkf"><span class="' + (f('port') === 1 ? 'vis' : 'hid') + '">port 443 = web</span></div>' + inner), ip = layer('', 'IP', 'addresses', f('ip'), '<div class="hk-pkf"><span class="' + (f('ip') === 1 ? 'vis' : 'hid') + '">you</span><span class="' + (f('ip') === 1 ? 'vis' : 'hid') + '">the server</span></div>' + tcp);
      var dns = layer('', 'A separate DNS query', 'before the connection', f('dns'), '<div class="hk-pkf"><span class="' + (f('dns') === 1 ? 'vis' : 'hid') + '">which site you asked for</span></div>');
      var seen = [];
      if (f('ip') === 1) seen.push('which addresses you talk to'); if (f('dns') === 1) seen.push('every name you look up'); if (f('sni') === 1) seen.push('the server name'); if (f('url') === 1) seen.push('the URL, headers, cookies and body'); if (f('meta') === 1) seen.push('when, how long and roughly how much');
      out.innerHTML = '<div class="hk-pkw"><div>' + ip + '</div><div>' + dns + '</div></div>' +
        '<div class="hk-cols"><div><span>Still visible whatever you do</span>That a connection happened, when, for how long, and roughly how big' + (k === 'vpn' ? ' (to the VPN provider instead)' : '') + '.</div><div><span>Can they change it unnoticed?</span>' + (TF.tamper[k] ? '<b class="hk-bad-t">Yes:</b> plain HTTP can be read and edited by anyone on the path.' : '<b class="hk-ok-t">No:</b> the browser refuses a response it cannot verify.') + '</div></div>' +
        (k === 'http' ? HK.verdict('bad', 'everything exposed', 'This is what a successful ARP spoof handed an attacker fifteen years ago, when most of the web was HTTP. <strong>SSL stripping</strong> tried to push you back to this; HSTS and browser preload lists refuse the downgrade.') :
          k === 'vpn' ? HK.verdict('warn', 'trust moved, not removed', 'The café network sees one encrypted tunnel. The <strong>VPN provider</strong> now sees what the café used to: addresses, DNS and timing. You have chosen whom to trust.') :
            HK.verdict(k === 'ech' ? 'ok' : 'warn', k === 'ech' ? 'metadata and timing only' : 'content hidden, metadata not', 'An on-path attacker mostly sees <strong>metadata</strong>: ' + seen.join(', ') + '. They can still drop or delay packets, which no encryption prevents.' + (k === 'https' ? ' Encrypted DNS and Encrypted Client Hello close two more gaps, and move visibility from your network to the resolver operator.' : '')));
    }
    r.addEventListener('click', function (e) { var b = pick(r, 'data-k', e); if (b) { st.k = b.getAttribute('data-k'); draw(); } });
    draw();
    return r;
  };

  /* ================= hkreflect ================= */
  var RF = { dns: ['DNS (open resolver)', 40, '28 to 54 times'], ntp: ['NTP (monitor command)', 557, 'about 557 times'], mem: ['memcached (UDP)', 20000, '10,000 to 51,000 times'] };
  W.hkreflect = function () {
    var r = HK.wrap('Why a forged source address is an amplifier', 'UDP has no handshake, so a sender can claim any source address. A small request to an open service, with the victim\'s address forged as the source, comes back to the victim as a much larger reply. Defenders have two levers.');
    var st = { s: 'dns', bcp: false, close: false }, ctl = h('div', { class: 'hk-ctl' }), fig = h('div'), out = h('div', { 'aria-live': 'polite' });
    r.appendChild(ctl); r.appendChild(fig); r.appendChild(out);
    function draw() {
      var S = RF[st.s], id = HK.uid('rf'), L = function (o) { o.id = id; return HK.link(o); }, B = '', dead = st.bcp || st.close, wd = 2 + Math.log(S[1]) / Math.LN10 * 3.4;
      ctl.innerHTML = HK.row('The open service', HK.chips(Object.keys(RF).map(function (k) { return [k, RF[k][0]]; }), st.s, 'data-s')) + HK.row('Defences', HK.check('data-b', 'bcp', 'BCP 38: the attacker\'s ISP drops forged sources', st.bcp, 'a network operator\'s fix') + HK.check('data-b', 'close', 'The service is not open to the world', st.close, 'a service operator\'s fix'));
      B += HK.node({ x: 80, y: 92, w: 120, label: 'Attacker', sub: 'src = victim', icon: 'bug', tone: 'bad' }) + HK.node({ x: 240, y: 92, w: 130, label: 'ISP edge', sub: st.bcp ? 'BCP 38 on' : 'no filtering', icon: 'router', tone: st.bcp ? 'ok' : 'mute' }) +
        HK.node({ x: 420, y: 92, w: 150, label: S[0].split(' (')[0], sub: st.close ? 'answers only its users' : 'open to anyone', icon: 'server', tone: st.close ? 'ok' : 'warn' }) + HK.node({ x: 640, y: 92, w: 110, label: 'Victim', sub: 'never asked', icon: 'user', tone: dead ? 'ok' : 'bad' });
      B += L({ x1: 140, y1: 92, x2: 175, y2: 92, tone: 'bad', arrow: true, flow: true }) + HK.text(157, 128, 'small request', 'hk-cap');
      if (st.bcp) B += L({ x1: 305, y1: 92, x2: 340, y2: 92, tone: 'ok', dash: true }) + HK.cross(322, 92);
      else B += L({ x1: 305, y1: 92, x2: 345, y2: 92, tone: 'bad', arrow: true, flow: true });
      if (st.close && !st.bcp) B += HK.cross(345, 92);
      if (dead) B += L({ x1: 495, y1: 92, x2: 585, y2: 92, tone: 'ok', dash: true, dim: true }) + HK.text(540, 114, 'nothing arrives', 'hk-cap');
      else B += '<path d="M495 92H580" class="hk-l hk-l-bad hk-flow" style="stroke-width:' + wd.toFixed(1) + '" marker-end="url(#' + id + '-bad)"/>' + HK.text(540, 72 - wd / 2, '1 : ' + HK.num(S[1]), 'hk-lt-bad hk-ll');
      fig.innerHTML = HK.svg({ w: 720, h: 140, body: '<g transform="translate(0 -8)">' + B + '</g>', label: 'Reflection and amplification through ' + S[0], id: id, min: 600 });
      out.innerHTML = (dead ? HK.verdict('ok', 'the flood never arrives', st.bcp ? 'The forged packet is dropped at the edge of the attacker\'s network because its source address could not legitimately originate there. This is the standard fix, <strong>BCP 38 / source address validation</strong>, and it only works if the ISPs closest to the attacker deploy it.' : 'A service that only answers its own clients cannot be used as a reflector. Close open resolvers, disable the NTP monitor command, never expose memcached to the Internet.') :
        HK.verdict('bad', S[2] + ' bigger', 'Every unit the attacker sends becomes about <strong>' + HK.num(S[1]) + '</strong> at the victim, from a source that looks legitimate. The attacker\'s own bandwidth is almost irrelevant.')) +
        '<p class="hk-hint">Two things matter to a defender. Network operators deploy <strong>BCP 38</strong> so forged sources never leave their network. Anyone running a service on UDP makes sure it is not open to the world. The factors are from the US-CERT/CISA alerts TA14-017A and TA18-057A; this course does not run one. The same idea shows up in your own code: a service that trusts a client\'s <em>claimed</em> address for an allow-list or a rate limit is trusting a field the client can set.</p>';
    }
    r.addEventListener('click', function (e) {
      var b = pick(r, 'data-s', e); if (b) { st.s = b.getAttribute('data-s'); draw(); return; }
      b = pick(r, 'data-b', e); if (b && b.tagName === 'INPUT') { st[b.getAttribute('data-b')] = b.checked; draw(); }
    });
    draw();
    return r;
  };

  window.__hklab = window.__hklab || {};
  window.__hklab.spoof = { arpScenario: arpScenario, TF: TF };
})();
