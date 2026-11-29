/* Ethical Hacking course: one picture at the top of each chapter (widget hkhero, argument ch).
   Each is the chapter's central idea drawn as a small scene: who talks to whom, and what is trusted without being checked.
   Built from the kit in src/ws-9-hack-a-core.js, so the pictures follow the light and dark themes. */
(function () {
  'use strict';
  if (!window.__core || !window.__hk) return;
  var K = window.__core, esc = K.esc, h = K.h, HK = window.__hk, W = window.__widgets = window.__widgets || {};

  // each scene returns the SVG body; id is the marker prefix. Canvas is 720 by 176.
  var SCENES = {
    rules: function (id) {
      return HK.link({ x1: 360, y1: 56, x2: 170, y2: 104, tone: 'ok', id: id }) + HK.link({ x1: 360, y1: 56, x2: 360, y2: 104, tone: 'ok', id: id }) + HK.link({ x1: 360, y1: 56, x2: 550, y2: 104, tone: 'ok', id: id }) +
        HK.node({ x: 360, y: 34, w: 190, label: 'A lawful test', sub: 'permission is the difference', icon: 'gavel', tone: 'ok' }) +
        HK.node({ x: 170, y: 128, w: 170, label: 'Authorisation', sub: 'written, from the owner', icon: 'file', tone: 'ok' }) +
        HK.node({ x: 360, y: 128, w: 150, label: 'Scope', sub: 'what, when, how', icon: 'pin', tone: 'ok' }) +
        HK.node({ x: 550, y: 128, w: 170, label: 'Proportion', sub: 'least intrusive proof', icon: 'gear', tone: 'ok' }) +
        HK.link({ x1: 640, y1: 128, x2: 700, y2: 128, tone: 'bad', dash: true, id: id }) + HK.cross(664, 128) + HK.text(664, 158, 'not listed', 'hk-cap');
    },
    osint: function (id) {
      var srcs = [['WHOIS', 'search', 40], ['CT logs', 'file', 76], ['Search', 'globe', 112], ['Code hosts', 'box', 148]], o = '';
      srcs.forEach(function (s) { o += HK.link({ x1: 228, y1: s[2], x2: 416, y2: 88, tone: 'ok', flow: true, id: id }) + HK.node({ x: 160, y: s[2], w: 120, h: 30, label: s[0], icon: s[1], tone: 'acc' }); });
      return o + HK.node({ x: 500, y: 88, w: 170, h: 56, label: 'What you learn', sub: 'names, ranges, people', icon: 'eye', tone: 'ok' }) +
        HK.node({ x: 660, y: 88, w: 100, h: 44, label: 'Target', icon: 'server', dim: true }) + HK.link({ x1: 590, y1: 88, x2: 608, y2: 88, tone: 'bad', dash: true, id: id }) +
        HK.text(626, 132, 'no packets reach it', 'hk-cap');
    },
    dns: function (id) {
      var o = HK.link({ x1: 90, y1: 42, x2: 90, y2: 72, id: id }) + HK.link({ x1: 135, y1: 94, x2: 205, y2: 94, id: id });
      o += HK.node({ x: 90, y: 24, w: 90, h: 34, label: '. root', icon: 'tree' }) + HK.node({ x: 90, y: 94, w: 90, h: 34, label: '.test', icon: 'globe' });
      [['www', 'ok'], ['mail', 'ok'], ['db1', 'warn'], ['old-shop', 'bad']].forEach(function (n, i) {
        var y = 24 + i * 42; o += HK.link({ x1: 265, y1: 94, x2: 320, y2: y, tone: n[1], id: id }) + HK.node({ x: 392, y: y, w: 130, h: 32, label: n[0] + '.lab.test', tone: n[1] });
      });
      return o + HK.node({ x: 240, y: 94, w: 90, h: 40, label: 'lab.test', icon: 'server', tone: 'acc' }) +
        HK.link({ x1: 462, y1: 150, x2: 536, y2: 150, tone: 'bad', dash: true, id: id, arrow: true, label: 'CNAME', lx: 499, ly: 140 }) + HK.node({ x: 625, y: 150, w: 170, h: 40, label: 'vendor service', sub: 'cancelled, record stays', icon: 'cloud', tone: 'bad' }) +
        HK.text(625, 112, 'a record that outlived its service', 'hk-cap');
    },
    enum: function (id) {
      var o = HK.node({ x: 110, y: 88, w: 130, h: 56, label: 'You', sub: 'one question each', icon: 'laptop', tone: 'acc' }), ports = [[22, 'SSH', 'ok'], [80, 'HTTP', 'ok'], [445, 'SMB', 'warn'], [161, 'SNMP', 'bad']];
      ports.forEach(function (p, i) {
        var y = 28 + i * 40; o += HK.link({ x1: 180, y1: 88, x2: 318, y2: y, tone: p[2], id: id, arrow: true, flow: true }) + HK.node({ x: 380, y: y, w: 110, h: 30, label: p[0] + ' ' + p[1], tone: p[2] }) + HK.link({ x1: 436, y1: y, x2: 540, y2: 88, tone: p[2], id: id });
      });
      return o + HK.node({ x: 620, y: 88, w: 150, h: 120, label: 'A plan', sub: 'facts, not rumours', icon: 'report', tone: 'ok' });
    },
    physical: function (id) {
      return HK.node({ x: 250, y: 88, w: 150, h: 64, label: 'Laptop', sub: 'powered, unattended', icon: 'laptop', tone: 'acc' }) +
        HK.node({ x: 70, y: 38, w: 100, h: 36, label: 'USB stick', icon: 'usb', tone: 'bad' }) + HK.link({ x1: 124, y1: 48, x2: 186, y2: 70, tone: 'bad', arrow: true, flow: true, id: id }) +
        HK.node({ x: 70, y: 138, w: 100, h: 36, label: 'Boot media', icon: 'disk', tone: 'bad' }) + HK.link({ x1: 128, y1: 128, x2: 186, y2: 106, tone: 'bad', arrow: true, flow: true, id: id }) +
        HK.link({ x1: 336, y1: 88, x2: 380, y2: 88, tone: 'ok', id: id, arrow: true }) +
        HK.node({ x: 480, y: 88, w: 150, h: 56, label: 'Full-disk encryption', icon: 'lock', tone: 'ok' }) +
        HK.link({ x1: 580, y1: 88, x2: 594, y2: 88, tone: 'ok', id: id }) + HK.node({ x: 650, y: 88, w: 90, h: 56, label: 'Data', sub: 'unreadable', icon: 'disk', tone: 'ok' });
    },
    identity: function (id) {
      return HK.node({ x: 70, y: 88, w: 100, h: 50, label: 'Account', icon: 'user', tone: 'acc' }) +
        HK.link({ x1: 122, y1: 78, x2: 280, y2: 46, tone: 'ok', id: id, arrow: true }) + HK.node({ x: 360, y: 44, w: 150, h: 46, label: 'Login', sub: 'password + MFA', icon: 'lock', tone: 'ok' }) +
        HK.link({ x1: 122, y1: 100, x2: 280, y2: 132, tone: 'bad', id: id, arrow: true, dash: true }) + HK.node({ x: 360, y: 132, w: 150, h: 46, label: 'Recovery', sub: 'the door beside it', icon: 'mail', tone: 'bad' }) +
        HK.link({ x1: 436, y1: 44, x2: 560, y2: 80, tone: 'ok', id: id, arrow: true }) + HK.link({ x1: 436, y1: 132, x2: 560, y2: 98, tone: 'bad', id: id, arrow: true, dash: true }) +
        HK.node({ x: 630, y: 88, w: 120, h: 50, label: 'Your data', icon: 'shield', tone: 'warn' }) + HK.text(580, 156, 'only as strong as the weaker door', 'hk-cap');
    },
    ssh: function (id) {
      return HK.node({ x: 80, y: 78, w: 120, h: 50, label: 'You', sub: ':9000', icon: 'laptop', tone: 'acc' }) +
        HK.link({ x1: 142, y1: 78, x2: 300, y2: 78, tone: 'ok', thick: true, flow: true, id: id }) + HK.text(222, 62, 'ssh tunnel', 'hk-cap') +
        HK.node({ x: 360, y: 78, w: 120, h: 50, label: 'Bastion', sub: 'sshd', icon: 'server', tone: 'ok' }) +
        HK.link({ x1: 422, y1: 78, x2: 578, y2: 78, tone: 'warn', dash: true, flow: true, id: id, arrow: true }) + HK.text(500, 62, 'forwarded', 'hk-cap') +
        HK.node({ x: 640, y: 78, w: 120, h: 50, label: 'db.internal', sub: ':5432', icon: 'db', tone: 'warn' }) +
        HK.text(360, 142, 'reachable from the bastion, so reachable from you', 'hk-cap');
    },
    spoof: function (id) {
      return HK.node({ x: 90, y: 40, w: 130, h: 46, label: 'Your Mac', icon: 'laptop', tone: 'acc' }) + HK.node({ x: 630, y: 40, w: 130, h: 46, label: 'Router', icon: 'router', tone: 'acc' }) +
        HK.link({ x1: 156, y1: 40, x2: 564, y2: 40, tone: 'mute', dash: true, id: id, dim: true }) + HK.cross(360, 40) +
        HK.node({ x: 360, y: 134, w: 150, h: 46, label: 'Intruder', sub: '"I am the router"', icon: 'bug', tone: 'bad' }) +
        HK.link({ x1: 130, y1: 64, x2: 300, y2: 118, tone: 'bad', arrow: true, flow: true, id: id }) + HK.link({ x1: 430, y1: 118, x2: 590, y2: 64, tone: 'bad', arrow: true, flow: true, id: id }) +
        HK.text(360, 76, 'the direct path nobody uses any more', 'hk-cap');
    },
    web: function (id) {
      return HK.node({ x: 96, y: 88, w: 150, h: 50, label: 'Client', sub: 'writes every field', icon: 'laptop', tone: 'bad' }) +
        '<line x1="196" y1="14" x2="196" y2="160" class="hk-l dash" stroke-dasharray="5 6"/>' + HK.text(196, 174, 'trust boundary', 'hk-cap') +
        HK.link({ x1: 208, y1: 88, x2: 318, y2: 88, tone: 'warn', arrow: true, flow: true, id: id }) + HK.text(262, 62, 'URL, headers,', 'hk-cap') + HK.text(262, 76, 'cookies, JSON', 'hk-cap') +
        HK.node({ x: 400, y: 88, w: 140, h: 50, label: 'Server', sub: 'must not believe it', icon: 'server', tone: 'ok' }) +
        HK.link({ x1: 486, y1: 88, x2: 570, y2: 88, tone: 'ok', arrow: true, id: id }) + HK.node({ x: 636, y: 88, w: 110, h: 50, label: 'Database', icon: 'db', tone: 'ok' });
    },
    priv: function (id) {
      var o = HK.node({ x: 100, y: 142, w: 130, h: 40, label: 'www-data', sub: 'a foothold', icon: 'user', tone: 'bad' }) + HK.node({ x: 290, y: 100, w: 130, h: 40, label: 'deploy', icon: 'user', tone: 'warn' }) + HK.node({ x: 480, y: 58, w: 130, h: 40, label: 'admin', icon: 'user', tone: 'warn' }) + HK.node({ x: 650, y: 24, w: 100, h: 36, label: 'root', icon: 'key', tone: 'bad' });
      return HK.link({ x1: 150, y1: 128, x2: 245, y2: 112, tone: 'warn', id: id, arrow: true }) + HK.link({ x1: 340, y1: 86, x2: 435, y2: 70, tone: 'warn', id: id, arrow: true }) + HK.link({ x1: 530, y1: 46, x2: 598, y2: 30, tone: 'warn', id: id, arrow: true }) +
        HK.link({ d: 'M165 130 C 330 150, 560 90, 622 36', tone: 'bad', dash: true, flow: true, arrow: true, id: id }) + HK.text(420, 160, 'one over-wide permission is a shortcut', 'hk-cap') + o;
    },
    modern: function (id) {
      return HK.node({ x: 110, y: 40, w: 150, h: 44, label: 'Identity provider', sub: 'one token, many doors', icon: 'key', tone: 'acc' }) + HK.node({ x: 360, y: 40, w: 150, h: 44, label: 'Cloud account', sub: 'roles and policies', icon: 'cloud', tone: 'warn' }) +
        HK.node({ x: 610, y: 40, w: 150, h: 44, label: 'Containers', sub: 'one flag, the host', icon: 'box', tone: 'warn' }) + HK.node({ x: 235, y: 134, w: 170, h: 44, label: 'Build pipeline', sub: 'secrets + dependencies', icon: 'gear', tone: 'bad' }) +
        HK.node({ x: 485, y: 134, w: 170, h: 44, label: 'Other people\'s code', sub: 'packages you trust', icon: 'file', tone: 'bad' }) +
        HK.link({ x1: 186, y1: 40, x2: 284, y2: 40, tone: 'acc', arrow: true, flow: true, id: id }) + HK.link({ x1: 436, y1: 40, x2: 534, y2: 40, tone: 'warn', arrow: true, id: id }) +
        HK.link({ x1: 268, y1: 112, x2: 330, y2: 64, tone: 'bad', arrow: true, id: id }) + HK.link({ x1: 485, y1: 112, x2: 420, y2: 64, tone: 'bad', arrow: true, id: id }) + HK.link({ x1: 320, y1: 134, x2: 400, y2: 134, tone: 'bad', arrow: true, id: id });
    },
    blue: function (id) {
      return HK.node({ x: 90, y: 88, w: 120, h: 50, label: 'Logs', sub: 'what happened', icon: 'file', tone: 'acc' }) + HK.link({ x1: 150, y1: 88, x2: 230, y2: 88, tone: 'ok', arrow: true, flow: true, id: id }) +
        HK.node({ x: 300, y: 88, w: 130, h: 50, label: 'Detection', sub: 'ATT&CK mapped', icon: 'search', tone: 'ok' }) + HK.link({ x1: 366, y1: 88, x2: 440, y2: 88, tone: 'ok', arrow: true, flow: true, id: id }) +
        HK.node({ x: 510, y: 88, w: 130, h: 50, label: 'Ranked finding', sub: 'likelihood x impact', icon: 'shield', tone: 'warn' }) + HK.link({ x1: 576, y1: 88, x2: 626, y2: 88, tone: 'ok', arrow: true, flow: true, id: id }) +
        HK.node({ x: 670, y: 88, w: 90, h: 64, label: 'Report', sub: 'a fix', icon: 'report', tone: 'ok' });
    }
  };
  var META = {
    rules: ['Rules, Law and Your Lab', 'Three things make a test lawful: authorisation, scope and proportion. Everything else in the course sits on top of them.'],
    osint: ['OSINT and passive reconnaissance', 'Everything on this board was learned without sending the target a single packet. Public does not mean harmless.'],
    dns: ['DNS through an attacker\'s eyes', 'A name server answers anyone, so it is at once a map, a tunnel and, when a record outlives its service, a takeover target.'],
    enum: ['Active reconnaissance and enumeration', 'Replace each rumour (an open port) with a fact, one polite question at a time, and keep the answers.'],
    physical: ['Physical and local access', 'The hardware is the trust boundary: once someone controls what boots, only encryption still protects the data.'],
    identity: ['User and identity security', 'An account has two ways in, the login and the recovery flow beside it. It is only as strong as the weaker one.'],
    ssh: ['SSH: attack, pivot, defend', 'One connection can carry many others. The forwarding flag decides what becomes reachable from where.'],
    spoof: ['Spoofing and man-in-the-middle', 'On a local network the first believable answer wins, so whoever answers first sits in the middle.'],
    web: ['Web and API attacks', 'Every field of a request is written by the client. Nearly every web flaw is the server believing one of them.'],
    priv: ['Privilege escalation', 'Escalation is rarely a break-in. It is a permission granted a little too widely, found by reading what is already readable.'],
    modern: ['The modern attack surface', 'Delegated trust: one token, one role or one pipeline can open every door it was scoped to.'],
    blue: ['Defence, reporting and a capstone', 'A finding nobody can act on changes nothing. Detect it, rank it honestly, write it so someone can fix it on Monday.']
  };

  W.hkhero = function (a) {
    var key = a && a.ch, sc = SCENES[key], m = META[key];
    if (!sc) return h('p', { class: 'hk-miss', text: 'Unknown picture.' });
    var id = HK.uid('hh'), fig = h('figure', { class: 'hk hk-hero' });
    // a faint dot grid behind the scene gives every chapter the same "blueprint" look
    var body = '<defs><pattern id="' + id + '-dots" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r="1.1" class="hk-dot"/></pattern></defs><rect x="0" y="0" width="720" height="176" fill="url(#' + id + '-dots)"/>' + sc(id);
    fig.innerHTML = HK.svg({ w: 720, h: 176, body: body, label: m[0] + ': ' + m[1], id: id, min: 600 }) + '<figcaption><b>' + esc(m[0]) + '</b> ' + esc(m[1]) + '</figcaption>';
    return fig;
  };
  window.__hklab = window.__hklab || {};
  window.__hklab.heroes = Object.keys(SCENES);
})();
