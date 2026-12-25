/* Field Projects (iTERMiNAL), Web Studio: Requests and Web Studio: Extract, Site Explorer and Host Lookup: the rules the labs apply (window.__hc), and small helpers shared by the lab files.
   Everything here is pure: text in, answer out, nothing is sent anywhere. test/httpclientviz.py checks each function against facts worked out
   independently (a second implementation written in Python from the same Swift source, Python's ipaddress and socket modules for address facts,
   and the worked examples in RFC 9309 for robots.txt matching).

   addresses   parseUrl, hostInfo, typedVerdict, isLocalHost, linkVerdict   which addresses the client sends to, and which a fetched page may point it at
   templates   resolveRequest                                              {{variables}}: where each value comes from, and when a request is stopped
   headers     headerNotes                                                 security headers and cookies read as notes, not a grade
   robots      parseDeclared, parseRobots, robotsDecision                  what a site declares (the map) and what it asks of one crawler (RFC 9309)
   explorer    makeExplorer                                                a command line over what a site publishes (robots.txt, sitemaps, links in a page)

   The rules model iTERMiNAL Web Studio v7.3.3 (108f351), from its Swift source:
   HTTPRequestExecutor, AssistantDestination.isLoopback, DownloadPolicy, HTTPTemplate, HTTPEnvironmentFile, SecurityHeaders, RobotsTxtParser, RobotsRules,
   ExplorerPolicy, SitePathTree, SiteExplorerModel and ExplorerFormat. They are not a copy of its code. */
(function () {
  'use strict';

  function has(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }

  /* ---------------------------------------------------------------- addresses */
  var KIND = {
    unspecified: 'Unspecified (any address)', loopback: 'Loopback — this machine', private: 'Private network', linklocal: 'Link-local',
    cgnat: 'Shared address space (carrier-grade NAT)', multicast: 'Multicast', reserved: 'Reserved', public: 'Public internet',
    localname: 'A .local name (found by multicast DNS on your own network)', single: 'A single-label name (only a private network can answer it)',
    name: 'A name that looks public'
  };
  var NONINTERNET = { unspecified: 1, loopback: 1, private: 1, linklocal: 1, cgnat: 1, multicast: 1, reserved: 1, localname: 1, single: 1 };

  function numPart(s) {            // one part of a dotted address, in decimal, 0x hex or leading-0 octal (what URL parsers accept)
    if (s === '') return NaN;
    var r = 10;
    if (/^0[xX]/.test(s)) { s = s.slice(2); r = 16; }
    else if (s.length > 1 && s.charAt(0) === '0') { s = s.slice(1); r = 8; }
    if (s === '') return 0;
    var ok = r === 16 ? /^[0-9a-fA-F]+$/ : r === 8 ? /^[0-7]+$/ : /^[0-9]+$/;
    return ok.test(s) ? parseInt(s, r) : NaN;
  }
  function parseV4(host) {         // 127.0.0.1, 127.1, 0x7f000001, 2130706433, 0177.0.0.1 -> a number 0..2^32-1, or null
    var p = host.split('.');
    if (p.length > 1 && p[p.length - 1] === '') p.pop();
    if (p.length < 1 || p.length > 4) return null;
    var n = p.map(numPart), i;
    for (i = 0; i < n.length; i++) if (isNaN(n[i])) return null;
    for (i = 0; i < n.length - 1; i++) if (n[i] > 255) return null;
    if (n[n.length - 1] >= Math.pow(256, 5 - n.length)) return null;
    var v = n[n.length - 1];
    for (i = 0; i < n.length - 1; i++) v += n[i] * Math.pow(256, 3 - i);
    return v;
  }
  function dotted(v) { return [v >>> 24, (v >>> 16) & 255, (v >>> 8) & 255, v & 255].join('.'); }
  function strictDotted(s) {
    var m = /^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$/.exec(s);
    if (!m) return null;
    for (var i = 1; i <= 4; i++) if (+m[i] > 255) return null;
    return ((+m[1] * 256 + +m[2]) * 256 + +m[3]) * 256 + +m[4];
  }
  function parseV6(s) {            // the text between the brackets -> eight 16-bit groups, or null
    s = s.split('%')[0];
    var dbl = s.indexOf('::');
    if (dbl !== s.lastIndexOf('::')) return null;
    function groups(str) {
      if (str === '') return [];
      var out = [], p = str.split(':');
      for (var i = 0; i < p.length; i++) {
        if (i === p.length - 1 && p[i].indexOf('.') >= 0) {
          var v4 = strictDotted(p[i]);
          if (v4 === null) return null;
          out.push(Math.floor(v4 / 65536), v4 % 65536);
        } else {
          if (!/^[0-9a-fA-F]{1,4}$/.test(p[i])) return null;
          out.push(parseInt(p[i], 16));
        }
      }
      return out;
    }
    if (dbl >= 0) {
      var a = groups(s.slice(0, dbl)), b = groups(s.slice(dbl + 2));
      if (!a || !b || a.length + b.length > 7) return null;
      var mid = [];
      for (var i = 0; i < 8 - a.length - b.length; i++) mid.push(0);
      return a.concat(mid, b);
    }
    var g = groups(s);
    return g && g.length === 8 ? g : null;
  }
  function kindV4(v) {
    var a = v >>> 24, b = (v >>> 16) & 255, c = (v >>> 8) & 255;
    if (v === 0) return 'unspecified';
    if (a === 127) return 'loopback';
    if (a === 10 || (a === 172 && b >= 16 && b <= 31) || (a === 192 && b === 168)) return 'private';
    if (a === 169 && b === 254) return 'linklocal';
    if (a === 100 && b >= 64 && b <= 127) return 'cgnat';
    if (a >= 224 && a <= 239) return 'multicast';
    if (a === 0 || a >= 240 ||
        (a === 192 && b === 0 && (c === 0 || c === 2)) ||
        (a === 198 && (b === 18 || b === 19 || (b === 51 && c === 100))) ||
        (a === 203 && b === 0 && c === 113)) return 'reserved';
    return 'public';
  }
  function kindV6(g) {
    var head0 = g.slice(0, 7).every(function (part) { return part === 0; });
    if (head0 && g[7] === 0) return 'unspecified';
    if (head0 && g[7] === 1) return 'loopback';
    if ((g[0] & 0xffc0) === 0xfe80) return 'linklocal';
    if ((g[0] & 0xfe00) === 0xfc00) return 'private';
    if ((g[0] & 0xff00) === 0xff00) return 'multicast';
    if (g.slice(0, 5).every(function (part) { return part === 0; }) && (g[5] === 0 || g[5] === 0xffff)) {
      return kindV4(g[6] * 65536 + g[7]);
    }
    if (g[0] === 0x64 && g[1] === 0xff9b) {
      if (g[2] === 1) return 'reserved';
      if (g.slice(2, 6).every(function (part) { return part === 0; })) return kindV4(g[6] * 65536 + g[7]);
    }
    if (g[0] === 0x2002) return kindV4(g[1] * 65536 + g[2]);
    if ((g[0] === 0x2001 && (g[1] === 0xdb8 || (g[1] === 2 && g[2] === 0))) ||
        (g[0] === 0x3fff && (g[1] & 0xf000) === 0)) return 'reserved';
    return 'public';
  }
  function showV6(g) { return g.map(function (x) { return x.toString(16); }).join(':'); }

  // What an address spelling MEANS (numbers decoded, names never resolved). This is for explaining; the client's own rules below do not decode.
  function hostInfo(raw) {
    var host = String(raw || '').trim(), out = { raw: host, host: host, family: 'name', kind: 'name', addr: '', how: '' };
    if (host.charAt(0) === '[' && host.charAt(host.length - 1) === ']') {
      var g = parseV6(host.slice(1, -1));
      if (!g) { out.bad = true; out.how = 'not a valid IPv6 address'; return out; }
      out.family = 'ipv6'; out.kind = kindV6(g); out.addr = showV6(g);
      var mapped = g[0] === 0 && g[1] === 0 && g[2] === 0 && g[3] === 0 && g[4] === 0 && g[5] === 0xffff;
      out.how = mapped ? 'an IPv4 address written as IPv6: ' + dotted(g[6] * 65536 + g[7]) : '';
      return out;
    }
    var lower = host.toLowerCase().replace(/\.$/, '');
    out.host = lower;
    if (lower === '') { out.bad = true; out.how = 'no host'; return out; }
    var v4 = parseV4(lower);
    if (v4 !== null) {
      out.family = 'ipv4'; out.kind = kindV4(v4); out.addr = dotted(v4);
      out.how = dotted(v4) === lower ? '' : 'a number written another way: it means ' + dotted(v4);
      return out;
    }
    if (lower === 'localhost' || /\.localhost$/.test(lower)) { out.kind = 'loopback'; out.how = 'the name localhost, taken as this machine'; return out; }
    if (/\.local$/.test(lower)) { out.kind = 'localname'; return out; }
    if (lower.indexOf('.') < 0) { out.kind = 'single'; return out; }
    out.kind = 'name';
    return out;
  }

  // What the address field does with what you typed (HTTPMessage.normalizedURL): no "://" means https://; the host is whatever sits between the
  // authority's user information and its port. Brackets stay in .host (as typed); urlHost() takes them off, as a URL's host does.
  function parseUrl(text) {
    var s = String(text == null ? '' : text).trim(), r = { input: s, scheme: '', bare: false, host: '', port: '', rest: '', user: '' };
    if (!s) { r.bad = 'empty'; return r; }
    if (/[\s\u0000-\u001f\u007f]/.test(s)) { r.bad = 'space'; return r; }
    var i = s.indexOf('://'), after;
    if (i >= 0) {
      var sch = s.slice(0, i);
      if (!/^[a-zA-Z][a-zA-Z0-9+.\-]*$/.test(sch)) { r.bad = 'scheme'; return r; }
      r.scheme = sch.toLowerCase(); after = s.slice(i + 3);
    } else { r.bare = true; r.scheme = 'https'; after = s; }
    var cut = after.search(/[\/?#]/), auth = cut < 0 ? after : after.slice(0, cut);
    r.rest = cut < 0 ? '' : after.slice(cut);
    var at = auth.lastIndexOf('@');
    if (at >= 0) { r.user = auth.slice(0, at); auth = auth.slice(at + 1); }
    var pm = /^(\[[^\]]*\]|[^:\[\]]*)(?::(\d*))?$/.exec(auth);
    if (!pm) { r.bad = 'host'; return r; }
    r.host = pm[1]; r.port = pm[2] || '';
    if (!r.host) r.bad = 'host';
    return r;
  }
  function urlHost(u) { var h = u.host || ''; return h.charAt(0) === '[' && h.charAt(h.length - 1) === ']' ? h.slice(1, -1) : h; }

  // 1. You typed it in the address field. Plain http goes only to a host written exactly localhost, 127.0.0.1 or ::1
  //    (AssistantDestination.isLoopback: the host, lower-cased, compared with those three strings and nothing else).
  function isThisMacText(host) { host = String(host).toLowerCase(); return host === 'localhost' || host === '127.0.0.1' || host === '::1'; }
  function typedVerdict(text) {
    var u = parseUrl(text);
    if (u.bad) return { ok: false, tone: 'bad', head: 'Not a URL', why: 'That doesn’t look like a URL: ' + (u.input || '(nothing typed)'), u: u };
    if (u.scheme !== 'http' && u.scheme !== 'https')
      return { ok: false, tone: 'bad', head: 'Refused', why: 'This app’s HTTP client only sends http or https requests, not ' + u.scheme + '.', u: u };
    var host = urlHost(u), hi = hostInfo(u.host);
    if (u.scheme === 'http' && !isThisMacText(host)) {
      var extra = hi.kind === 'loopback' ? ' That spelling does mean this machine, but the check compares the text of the host with localhost, 127.0.0.1 and ::1, and nothing else passes.' : '';
      return { ok: false, tone: 'bad', head: 'Refused', why: 'This app’s network policy only allows plain HTTP to this Mac itself. ' + host + ' would need https, or it may not support that.' + extra,
        fix: 'Use https:// instead', fixUrl: 'https://' + text.trim().replace(/^[a-zA-Z][a-zA-Z0-9+.\-]*:\/\//, ''), u: u, hi: hi };
    }
    if (u.scheme === 'http')
      return { ok: true, tone: 'ok', head: 'Sent', why: 'Plain http, and the host is exactly localhost, 127.0.0.1 or ::1, so the request never leaves this Mac.', u: u, hi: hi };
    return { ok: true, tone: 'ok', head: 'Sent', why: (u.bare ? 'A bare address is sent as https://. ' : '') + 'The connection is encrypted and the certificate must be one this Mac trusts: there is no way to click through a bad one.', u: u, hi: hi, assumed: u.bare };
  }

  // 2. A page you fetched links to it, and you ask for a download, a preview or a crawl (DownloadPolicy).
  function ipv4Local(o) {
    var a = o[0], b = o[1];
    if (a === 0 || a === 10 || a === 127) return true;
    if (a === 169 && b === 254) return true;
    if (a === 172 && b >= 16 && b <= 31) return true;
    if (a === 192 && b === 168) return true;
    if (a === 100 && b >= 64 && b <= 127) return true;     // carrier-grade NAT
    return false;
  }
  function ipv6Local(host) {
    var g = parseV6(host.split('%')[0]);
    if (!g) return { local: true, why: 'This does not read as an IPv6 address, so it is refused rather than guessed at.' };
    var b = [], i;
    for (i = 0; i < 8; i++) b.push(g[i] >> 8, g[i] & 255);
    function zeros(a, z) { for (var k = a; k < z; k++) if (b[k] !== 0) return false; return true; }
    function emb(a) { return ipv4Local([b[a], b[a + 1], b[a + 2], b[a + 3]]); }
    var how = 'An IPv6 address is read into its sixteen bytes and judged by those, however it is spelled. ';
    if (zeros(0, 12)) return { local: true, why: how + 'The first 96 bits are zero: that is ::, ::1 or an old IPv4-compatible form, so this machine or nothing.' };
    if (zeros(0, 10) && b[10] === 255 && b[11] === 255) { var l1 = emb(12); return { local: l1, why: how + 'This is IPv4 written inside IPv6 (::ffff:a.b.c.d): the IPv4 address inside is what counts, ' + dotted(b[12] * 16777216 + b[13] * 65536 + b[14] * 256 + b[15]) + '.' }; }
    if (zeros(0, 8) && b[8] === 255 && b[9] === 255 && b[10] === 0 && b[11] === 0) return { local: emb(12), why: how + 'IPv4 written inside IPv6 (::ffff:0:a.b.c.d): the IPv4 address inside counts.' };
    if (b[0] === 0 && b[1] === 0x64 && b[2] === 0xff && b[3] === 0x9b && zeros(4, 12)) return { local: emb(12), why: how + 'NAT64 (64:ff9b::/96) carries an IPv4 address: the one inside counts.' };
    if (b[0] === 0x20 && b[1] === 0x02) return { local: emb(2), why: how + '6to4 (2002::/16) carries an IPv4 address: the one inside counts.' };
    if (b[0] === 0xfe && (b[1] & 0xc0) === 0x80) return { local: true, why: how + 'fe80::/10 is link-local.' };
    if (b[0] === 0xfe && (b[1] & 0xc0) === 0xc0) return { local: true, why: how + 'fec0::/10 is site-local: deprecated, and still routed on some networks.' };
    if ((b[0] & 0xfe) === 0xfc) return { local: true, why: how + 'fc00::/7 is the private range (unique local).' };
    if (b[0] === 0xff) return { local: true, why: how + 'ff00::/8 is multicast.' };
    return { local: false, why: how + 'None of the local ranges match, so it counts as public.' };
  }
  function isLocalHost(raw) {
    var host = String(raw == null ? '' : raw);
    if (host.charAt(0) === '[' && host.charAt(host.length - 1) === ']') host = host.slice(1, -1);
    if (host === '') return { local: false, why: 'There is no host to judge.' };
    if (host.normalize('NFKC') !== host) return { local: true, why: 'The system reads a host through Unicode normalisation, and this one changes (a full-width letter, an ideographic full stop). It could be read as something other than it looks, so it is refused rather than guessed at.' };
    host = host.toLowerCase();
    while (host.charAt(host.length - 1) === '.') host = host.slice(0, -1);
    if (host === '') return { local: true, why: 'A host made only of dots is refused.' };
    if (host.indexOf(':') >= 0) return ipv6Local(host);
    if (/^[0-9a-fx.]+$/.test(host) && /[0-9]/.test(host)) {
      var parts = host.split('.'), oct = [], ok = parts.length === 4;
      parts.forEach(function (p) {
        if (/^[0-9]{1,3}$/.test(p) && (p.charAt(0) !== '0' || p.length === 1) && +p <= 255) oct.push(+p); else ok = false;
      });
      if (!ok || oct.length !== 4) return { local: true, why: 'Anything made only of digits, dots and hex letters is an address in some spelling (127.1, 2130706433, 0x7f000001, 0177.0.0.1), and a browser reads them all. Only four plain decimal parts are judged by their numbers; every other spelling is refused outright, not decoded.' };
      var l = ipv4Local(oct);
      return { local: l, why: 'Four plain decimal parts, judged by the numbers: ' + (l ? 'this one is in a range for this Mac or a private network (0/8, 10/8, 127/8, 169.254/16, 172.16/12, 192.168/16, 100.64/10).' : 'this one is not in any of those ranges, so it counts as public.') };
    }
    if (host === 'localhost') return { local: true, why: 'The name localhost. (A trailing dot is dropped first, so localhost. is the same.)' };
    var sfx = ['.localhost', '.local', '.internal', '.lan', '.home.arpa', '.localdomain', '.intranet', '.corp'];
    for (var i = 0; i < sfx.length; i++) if (host.length >= sfx[i].length && host.slice(-sfx[i].length) === sfx[i]) return { local: true, why: 'The ending ' + sfx[i] + ' is a name that only means something on a local network.' };
    if (host.indexOf('.') < 0) return { local: true, why: 'A name with no dot is a machine on the local network.' };
    return { local: false, why: 'A name with dots and no local ending. Names are judged as written and never looked up.' };
  }
  // text: the address a page named. pageHost: the host of the page it was found on ('' for "a page from the internet").
  function linkVerdict(text, pageHost) {
    var u = parseUrl(text), notes = [], why = null, lh = null;
    function left(r) { return { ok: false, tone: 'warn', head: 'Left out', reasons: [r], notes: notes, u: u, how: lh ? lh.why : '', local: lh ? lh.local : null }; }
    if (u.bad) return left('not an address');
    if (u.scheme !== 'http' && u.scheme !== 'https') return left('only http and https addresses are fetched');
    var host = urlHost(u), hi = hostInfo(u.host);
    if (!host) return left('no host in the address');
    lh = isLocalHost(host);
    var pageLocal = pageHost ? isLocalHost(pageHost).local : false;
    if (u.scheme === 'http' && !isThisMacText(host)) why = 'plain http is only used for this Mac itself, and ' + host + ' would need https';
    else if (lh.local && !pageLocal) why = 'a page from ' + (pageHost || 'the internet') + ' can’t make this app fetch from ' + host + ', which is on this Mac or its network';
    if (u.user) notes.push('The address carries a user name and password. They are not sent, and are masked wherever the address is written down.');
    if (!lh.local && hi.kind === 'name') notes.push('Names are judged as written, not looked up. A public-looking name that someone has pointed at a private address would not be noticed: this is the one gap the design states (compare DNS rebinding in the Web and API Attacks chapter).');
    var out = { ok: !why, tone: why ? 'warn' : 'ok', head: why ? 'Left out' : 'Fetched', reasons: [why || 'Nothing in the address rules it out. It is requested with no cookies, no credentials and none of the headers the page was fetched with.'],
      notes: notes, u: u, hi: hi, how: lh.why, local: lh.local, pageLocal: pageLocal };
    return out;
  }

  /* ---------------------------------------------------------------- {{variables}} in .http files (HTTPTemplate) */
  function jsonPath(obj, path) {   // $.token, $.data.items[0].id, $['a-b']
    var p = String(path).trim();
    if (p.charAt(0) === '$') p = p.slice(1);
    var cur = obj, re = /\.([A-Za-z_][\w\-]*)|\[(\d+)\]|\['([^']*)'\]|\["([^"]*)"\]/g, m, last = 0;
    while ((m = re.exec(p)) !== null) {
      if (m.index !== last) return { missing: true };
      last = re.lastIndex;
      var key = m[1] !== undefined ? m[1] : m[2] !== undefined ? +m[2] : m[3] !== undefined ? m[3] : m[4];
      if (cur === null || typeof cur !== 'object' || !(key in Object(cur))) return { missing: true };
      cur = cur[key];
    }
    if (last !== p.length) return { missing: true };
    return { value: typeof cur === 'object' ? JSON.stringify(cur) : String(cur) };
  }
  function hashOf(s) { var h = 0x811c9dc5 >>> 0; s = String(s); for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; } return h; }
  function fakeUuid(seed) {
    var h = hashOf(seed || 'x');
    function hx(n) { var o = ''; for (var i = 0; i < n; i++) { h = Math.imul(h ^ (h >>> 13), 0x5bd1e995) >>> 0; o += (h >>> 28).toString(16); } return o; }
    return hx(8) + '-' + hx(4) + '-4' + hx(3) + '-a' + hx(3) + '-' + hx(12);
  }
  var CREDENTIAL_HEADERS = /^(authorization|proxy-authorization|cookie|set-cookie)$/i;

  // text: one request in .http syntax (with any @name = value lines above it).
  // ctx: { envName, env: {name: text}, shared: {name: text}, secrets: {name: {value, hosts}}, responses: {login: {body, headers, host}}, seed }
  // A value looks up, in this order: an earlier response, the chosen environment ($shared under its own values; a secret from the Keychain),
  // the file's own @name lines, then the built-ins. A name with no value, or a secret that would go to a host that is not its own, stops the request.
  function resolveRequest(text, ctx) {
    ctx = ctx || {};
    var own = ctx.env || {}, shared = ctx.shared || {}, secrets = ctx.secrets || {}, responses = ctx.responses || {}, envName = ctx.envName || '', seed = ctx.seed || '';
    var fileVars = {}, lines = [], problems = [], used = [];
    String(text).split('\n').forEach(function (l) {
      var m = /^@([A-Za-z0-9_.\-]+)\s*=\s*(.*)$/.exec(l.trim());
      if (m) fileVars[m[1]] = m[2].trim(); else if (!/^\s*(#|\/\/)/.test(l)) lines.push(l);
    });
    var body = lines.join('\n').replace(/^\n+/, '');
    function problem(kind, name, msg, hint) { problems.push({ name: name, kind: kind, text: msg, hint: hint || '' }); }
    function seg(t, from, more) { var s = { text: t, from: from, secret: null, chain: false }; if (more) for (var k in more) s[k] = more[k]; return s; }

    function builtIn(name) {
      var words = name.split(/ +/).filter(Boolean), w = words[0];
      if (w === '$uuid' || w === '$guid' || w === '$random.uuid') return [seg(fakeUuid(name + seed), 'built-in: a new one at every send')];
      if (w === '$timestamp') return [seg('1767225600', 'built-in: the time at send, in whole seconds')];
      if (w === '$isoTimestamp') return [seg('2026-01-01T00:00:00Z', 'built-in: the time at send, in UTC')];
      if (w === '$randomInt') {
        if (words.length === 1) return [seg(String(hashOf(name + seed) % 1001), 'built-in: a random whole number from 0 to 1000')];
        if (words.length !== 3 || !/^-?\d+$/.test(words[1]) || !/^-?\d+$/.test(words[2]) || !(parseInt(words[1], 10) < parseInt(words[2], 10))) {
          problem('refused', name, '{{' + name + '}} is not filled in: $randomInt takes a minimum and a larger maximum.'); return [];
        }
        var lo = parseInt(words[1], 10), hi = parseInt(words[2], 10);
        return [seg(String(lo + hashOf(name + seed) % (hi - lo)), 'built-in: a random whole number from ' + lo + ' up to, but not including, ' + hi)];
      }
      if (w === '$processEnv' || w === '$dotenv') {
        problem('refused', name, '{{' + name + '}} is not filled in: reading this Mac’s environment or .env files is not allowed, so a file from somewhere else cannot send them.'); return [];
      }
      problem('unresolved', name, '{{' + name + '}} has no value here.'); return [];
    }
    function chained(name) {          // login.response.body.$.token  or  login.response.headers.X-Token  (null when the name is not a chain at all)
      var p = name.split('.');
      if (p.length < 4 || p[1] !== 'response' || (p[2] !== 'body' && p[2] !== 'headers')) return null;
      var req = p[0], sel = p.slice(3).join('.'), r = responses[req];
      if (!r) { problem('chain', name, '{{' + name + '}}: send “' + req + '” first: its response is what this reads.'); return []; }
      if (p[2] === 'headers') {
        var hk = Object.keys(r.headers || {}).filter(function (k) { return k.toLowerCase() === sel.toLowerCase(); })[0];
        if (!hk) { problem('chain', name, '{{' + name + '}}: “' + req + '” had no ' + sel + ' header.'); return []; }
        return [seg(String(r.headers[hk]), 'the last response of “' + req + '”, header ' + sel, { chain: true, secret: CREDENTIAL_HEADERS.test(hk) ? { name: name, hosts: [r.host || ''] } : null })];
      }
      if (sel.charAt(0) !== '$') { problem('chain', name, '{{' + name + '}}: a body is read with a JSONPath starting with $, or * for all of it.'); return []; }
      var jp = jsonPath(r.body, sel);
      if (jp.missing) { problem('chain', name, '{{' + name + '}}: nothing in “' + req + '”’s response is at ' + sel + '.'); return []; }
      return [seg(jp.value, 'the last response of “' + req + '”, body ' + sel, { chain: true })];
    }
    function valueOf(name, depth, chain) {
      var r, from;
      if (name.charAt(0) === '$') r = builtIn(name);
      else if ((r = chained(name)) !== null) { /* a chain: done */ }
      else if (has(secrets, name) && secrets[name].value) r = [seg(secrets[name].value, 'the Keychain: a secret' + (envName ? ' of environment “' + envName + '”' : ''), { secret: { name: name, hosts: secrets[name].hosts || [] } })];
      else if (has(own, name)) r = [seg(String(own[name]), 'environment “' + envName + '”')];
      else if (has(shared, name)) r = [seg(String(shared[name]), '“$shared” in the environment file: under every environment')];
      else if (has(fileVars, name)) {
        if (chain.indexOf(name) >= 0 || depth >= 8) { problem('loop', name, '{{' + name + '}} uses itself.'); r = []; }
        else {
          var inner = resolveText(fileVars[name], depth + 1, chain.concat(name));
          r = inner.length ? [seg(inner.map(function (x) { return x.text; }).join(''), 'a @' + name + ' line in this file', { secret: inner.filter(function (x) { return x.secret; }).map(function (x) { return x.secret; })[0] || null, parts: inner })] : [];
        }
      } else {
        problem('unresolved', name, '{{' + name + '}} has no value here.',
          has(secrets, name) ? 'It is marked secret, and nothing is saved in the Keychain for it: a secret with no stored value is left out, so it reads as missing.' : '');
        r = [];
      }
      if (r.length) used.push({ name: name, from: r[0].from, secret: !!r[0].secret, value: r[0].text, chain: !!r[0].chain });
      return r;
    }
    function resolveText(s, depth, chain) {
      var out = [], last = 0, re = /\{\{([\s\S]*?)\}\}/g, m;
      while ((m = re.exec(s)) !== null) {
        if (m.index > last) out.push({ text: s.slice(last, m.index), secret: null });
        var piece = valueOf(m[1].trim(), depth, chain);
        piece.forEach(function (x) { if (x.parts) out = out.concat(x.parts); else out.push(x); });
        last = re.lastIndex;
      }
      if (last < s.length) out.push({ text: s.slice(last), secret: null });
      return out;
    }

    var segs = resolveText(body, 0, []);
    var filled = segs.map(function (x) { return x.text; }).join(''), shown = segs.map(function (x) { return x.secret ? '••••••' : x.text; }).join('');
    var first = (filled.split('\n').filter(function (l) { return l.trim(); })[0] || ''), m = /^([A-Za-z]+)\s+(\S+)/.exec(first) || /^()(\S+)/.exec(first);
    var url = m ? m[2] : '', host = '';
    if (!problems.length && m) {
      var pu = parseUrl(url);
      if (pu.bad) problem('url', '', 'That doesn’t look like a URL: ' + url);
      else host = urlHost(pu).toLowerCase();
    }
    if (!problems.length) {            // a secret goes only to the hosts it was saved for (exactly: the host of the final address)
      var seen = {}, names = [];
      segs.forEach(function (x) { if (x.secret && !seen[x.secret.name]) { seen[x.secret.name] = 1; names.push(x.secret); } });
      names.sort(function (a, b) { return a.name < b.name ? -1 : a.name > b.name ? 1 : 0; }).forEach(function (s) {
        var allowed = (s.hosts || []).map(function (x) { return String(x).toLowerCase(); });
        if (!host || allowed.indexOf(host) < 0)
          problem('host', s.name, '{{' + s.name + '}} is a secret sent only to ' + (allowed.length ? s.hosts.join(', ') : 'no host yet — add one in the environment') + ', and this request goes to ' + (host || 'an address with no host') + '.');
      });
    }
    var shownNames = {}, rows = used.filter(function (u) { if (shownNames[u.name]) return false; shownNames[u.name] = 1; return true; });
    return { ok: !problems.length, stop: problems[0] || null, problems: problems, request: problems.length ? '' : shown, host: host, trace: rows, raw: body };
  }

  /* ---------------------------------------------------------------- security headers, read as notes (SecurityHeaders.notes) */
  function parseHeaders(text) {
    var out = [];
    String(text).split('\n').forEach(function (l) {
      var i = l.indexOf(':');
      if (i > 0 && !/^\s/.test(l)) out.push([l.slice(0, i).trim(), l.slice(i + 1).trim()]);
    });
    return out;
  }
  function directivesOf(value) {       // max-age=31536000; includeSubDomains  ->  lower-cased keys and their values
    var out = {};
    String(value).split(';').forEach(function (part) {
      if (!part) return;
      var i = part.indexOf('='), key = (i < 0 ? part : part.slice(0, i)).trim().toLowerCase();
      if (!key) return;
      out[key] = i < 0 ? '' : part.slice(i + 1).trim().replace(/^"+|"+$/g, '');
    });
    return out;
  }
  function cspDirectives(policy) {     // name -> its sources, as written; the first mention of a name wins
    var out = {};
    String(policy).split(';').forEach(function (part) {
      var w = part.split(/\s+/).filter(Boolean);
      if (!w.length) return;
      var name = w[0].toLowerCase();
      if (!has(out, name)) out[name] = w.slice(1);
    });
    return out;
  }
  function headerNotes(text, scheme) {
    var isHTTPS = (scheme || 'https') !== 'http', hs = parseHeaders(text), out = [];
    function vals(n) { n = n.toLowerCase(); return hs.filter(function (x) { return x[0].toLowerCase() === n; }).map(function (x) { return x[1]; }); }
    function add(header, t, warn) { out.push({ k: warn ? 'warn' : 'info', tag: header, t: t }); }
    var H = 'Strict-Transport-Security', hsts = vals(H)[0];
    if (hsts !== undefined) {
      if (!isHTTPS) add(H, 'Sent over plain HTTP, where browsers ignore it.');
      else {
        var d = directivesOf(hsts), n = has(d, 'max-age') && /^[+-]?\d+$/.test(d['max-age']) ? parseInt(d['max-age'], 10) : null;
        if (n !== null) {
          if (n === 0) add(H, 'max-age=0: tells browsers to forget HSTS for this host.', true);
          else add(H, 'Browsers use HTTPS only, for ' + Math.trunc(n / 86400) + ' days' + (has(d, 'includesubdomains') ? ', subdomains included' : '') + (has(d, 'preload') ? '; asks to be preloaded' : '') + '.');
        } else add(H, 'Has no max-age, so browsers ignore it.', true);
      }
    } else if (isHTTPS) add(H, 'Not sent: a browser may still try plain HTTP first.', true);

    var C = 'Content-Security-Policy', csp = vals(C);
    if (!csp.length) add(C, 'Not sent.');
    else {
      var policy = cspDirectives(csp.join(';')), scripts = has(policy, 'script-src') ? policy['script-src'] : has(policy, 'default-src') ? policy['default-src'] : null, warned = true;
      if (scripts) {
        var ui = scripts.indexOf("'unsafe-inline'") >= 0, ue = scripts.indexOf("'unsafe-eval'") >= 0;
        if (ui) add(C, "Scripts allow 'unsafe-inline': inline scripts run, which is what CSP is usually there to stop.", true);
        if (ue) add(C, "Scripts allow 'unsafe-eval'.", true);
        warned = ui || ue;
      } else add(C, 'Has no script-src or default-src, so scripts are not limited.', true);
      if (!warned) { var cnt = Object.keys(policy).length; add(C, 'Sent, with ' + cnt + ' directive' + (cnt === 1 ? '' : 's') + '.'); }
    }
    if (vals('Content-Security-Policy-Report-Only').length) add('Content-Security-Policy-Report-Only', 'Report-only: violations are reported, not blocked.');

    var fa = csp.length ? cspDirectives(csp.join(';'))['frame-ancestors'] : undefined, xfo = vals('X-Frame-Options')[0];
    if (fa === undefined && xfo === undefined) add('X-Frame-Options', 'Neither it nor CSP frame-ancestors is sent, so any site can show this page in a frame.');
    else if (fa !== undefined && xfo !== undefined) add('X-Frame-Options', 'CSP frame-ancestors is sent too, and browsers that read it use it instead.');
    else if (fa === undefined) add('X-Frame-Options', xfo.trim() + '.');

    var nos = vals('X-Content-Type-Options')[0];
    if (nos !== undefined) { if (nos.trim().toLowerCase() !== 'nosniff') add('X-Content-Type-Options', '"' + nos + '" is not nosniff, the one value it has.', true); }
    else add('X-Content-Type-Options', 'Not sent: a browser may guess a type other than the one declared.');
    var rp = vals('Referrer-Policy')[0];
    if (rp !== undefined) add('Referrer-Policy', rp.trim() + '.');
    if (vals('Permissions-Policy').length) add('Permissions-Policy', 'Sent.');
    ['Cross-Origin-Opener-Policy', 'Cross-Origin-Embedder-Policy', 'Cross-Origin-Resource-Policy'].forEach(function (nm) { var v = vals(nm)[0]; if (v !== undefined) add(nm, v.trim() + '.'); });

    vals('Set-Cookie').forEach(function (line) {            // each cookie: its name and flags, never its value
      var parts = line.split(';').map(function (s) { return s.trim(); }).filter(Boolean), first = parts[0] || '', eq = first.indexOf('=');
      if (eq < 0) return;
      var name = first.slice(0, eq).trim();
      if (!name) return;
      var c = { secure: false, httpOnly: false, sameSite: null, life: null };
      parts.slice(1).forEach(function (a) {
        var i = a.indexOf('='), key = (i < 0 ? a : a.slice(0, i)).trim().toLowerCase(), v = i < 0 ? null : a.slice(i + 1).trim();
        if (key === 'secure') c.secure = true; else if (key === 'httponly') c.httpOnly = true; else if (key === 'samesite') c.sameSite = v;
        else if (key === 'max-age') c.life = v === null ? null : 'Max-Age=' + v; else if (key === 'expires' && c.life === null) c.life = v === null ? null : 'Expires=' + v;
      });
      var flags = [];
      if (c.secure) flags.push('Secure');
      if (c.httpOnly) flags.push('HttpOnly');
      if (c.sameSite !== null) flags.push('SameSite=' + c.sameSite);
      var summary = name + ': ' + (flags.length ? flags.join(', ') : 'no flags') + (c.life === null ? ', for the session' : '');
      if (isHTTPS && !c.secure) add('Set-Cookie', summary + '. Not Secure, so it can go out over plain HTTP too.', true);
      else if (c.sameSite !== null && c.sameSite.toLowerCase() === 'none' && !c.secure) add('Set-Cookie', summary + '. SameSite=None without Secure is refused by browsers.', true);
      else add('Set-Cookie', summary + '.');
    });
    return out;
  }

  /* ---------------------------------------------------------------- robots.txt */
  // The spelling RFC 9309 compares in (RobotsRules.canonicalSpelling): every byte outside ASCII percent-encoded, the escape of a character that needs
  // none written as the character, the hex digits of every other escape in capitals. * and $ are left alone.
  function canonicalSpelling(text) {
    var bytes = new TextEncoder().encode(String(text)), out = '', i = 0, H = '0123456789ABCDEF';
    function hexv(c) { return c >= 48 && c <= 57 ? c - 48 : c >= 97 && c <= 102 ? c - 87 : c >= 65 && c <= 70 ? c - 55 : -1; }
    function plain(v) { return (v >= 97 && v <= 122) || (v >= 65 && v <= 90) || (v >= 48 && v <= 57) || v === 45 || v === 46 || v === 95 || v === 126; }
    while (i < bytes.length) {
      var b = bytes[i];
      if (b === 37 && bytes.length - i >= 3 && hexv(bytes[i + 1]) >= 0 && hexv(bytes[i + 2]) >= 0) {
        var v = hexv(bytes[i + 1]) * 16 + hexv(bytes[i + 2]);
        out += plain(v) ? String.fromCharCode(v) : '%' + H[v >> 4] + H[v & 15];
        i += 3;
      } else if (b >= 128) { out += '%' + H[b >> 4] + H[b & 15]; i += 1; }
      else { out += String.fromCharCode(b); i += 1; }
    }
    return out;
  }
  // What a site DECLARES (RobotsTxtParser, which the explorer uses for its map): every Allow and Disallow path of every group, as written, without repeats.
  // A value with * or $ is a pattern and names nothing; a query or fragment on a path is dropped.
  function parseDeclared(text) {
    var res = { allowed: [], disallowed: [], sitemaps: [], patternsSkipped: 0 }, sa = {}, sd = {}, ss = {};
    String(text).split(/[\n\r\u000b\u000c\u0085\u2028\u2029]/).forEach(function (raw) {
      var line = raw, hash = line.indexOf('#');
      if (hash >= 0) line = line.slice(0, hash);
      line = line.trim();
      var colon = line.indexOf(':');
      if (colon < 0) return;
      var name = line.slice(0, colon).trim().toLowerCase(), value = line.slice(colon + 1).trim();
      if (!value) return;
      if (name === 'allow' || name === 'disallow') {
        var path = null;
        if (value.charAt(0) === '/' && value.indexOf('*') < 0 && value.indexOf('$') < 0) {
          path = value;
          var q = path.indexOf('?'); if (q >= 0) path = path.slice(0, q);
          var f = path.indexOf('#'); if (f >= 0) path = path.slice(0, f);
          if (!path) path = null;
        }
        if (path === null) { if (value.charAt(0) === '/' || value.charAt(0) === '*') res.patternsSkipped += 1; return; }
        if (name === 'allow' && !sa[path]) { sa[path] = 1; res.allowed.push(path); }
        else if (name === 'disallow' && !sd[path]) { sd[path] = 1; res.disallowed.push(path); }
      } else if (name === 'sitemap') { if (!ss[value]) { ss[value] = 1; res.sitemaps.push(value); } }
    });
    return res;
  }
  // What a site ASKS OF ONE CRAWLER (RobotsRules.parse): groups, the one naming the crawler or else *, rules in file order.
  function parseRobots(text) {
    var groups = [], sitemaps = [], cur = null, listing = false, src = String(text);
    if (new TextEncoder().encode(src).length > 512 * 1024) src = new TextDecoder().decode(new TextEncoder().encode(src).slice(0, 512 * 1024));
    if (src.charAt(0) === '﻿') src = src.slice(1);
    src.split(/\r\n|[\n\r\u000b\u000c\u0085\u2028\u2029]/).forEach(function (raw, i) {
      var l = raw, hash = l.indexOf('#');
      if (hash >= 0) l = l.slice(0, hash);
      var c = l.indexOf(':');
      if (c < 0) return;
      var key = l.slice(0, c).trim().toLowerCase(), val = l.slice(c + 1).trim();
      if (key === 'sitemap') { if (val) sitemaps.push(val); return; }
      if (key === 'user-agent') {
        if (!listing) { cur = { agents: [], rules: [], delay: null, line: i + 1 }; groups.push(cur); }
        cur.agents.push(val.toLowerCase()); listing = true; return;
      }
      if (key === 'allow' || key === 'disallow') {
        if (!cur) return;
        listing = false;
        if (val === '') return;
        cur.rules.push({ allow: key === 'allow', path: canonicalSpelling(val), raw: val, line: i + 1 });
      } else if (key === 'crawl-delay') {
        if (!cur) return;
        listing = false;
        if (/^\d+(\.\d+)?$/.test(val)) cur.delay = +val;
      }
    });
    return { groups: groups, sitemaps: sitemaps };
  }
  function ruleRegex(p) {
    var anchored = p.length > 0 && p.charAt(p.length - 1) === '$';
    if (anchored) p = p.slice(0, -1);
    var re = p.split('*').map(function (x) { return x.replace(/[.+?^${}()|[\]\\\/]/g, '\\$&'); }).join('.*');
    return new RegExp('^' + re + (anchored ? '$' : ''));
  }
  // May the crawler whose product token is `agent` fetch `path` (path plus query, such as /search?q=a)? The longest matching rule decides; on a tie Allow wins;
  // nothing matching means allowed; /robots.txt itself is always fetchable.
  function robotsDecision(robots, agent, path) {
    var tok = String(agent).toLowerCase(), use = robots.groups.filter(function (g) { return g.agents.indexOf(tok) >= 0; }), star = false;
    if (!use.length) { use = robots.groups.filter(function (g) { return g.agents.indexOf('*') >= 0; }); star = true; }
    var delay = use.reduce(function (d, g) { return g.delay !== null && (d === null || g.delay > d) ? g.delay : d; }, null);
    var p = canonicalSpelling(String(path).charAt(0) === '/' ? path : '/' + path);
    if (p === '/robots.txt') return { allowed: true, rule: null, group: use.length ? (star ? '*' : agent) : null, delay: delay, always: true };
    var rules = [], best = null;
    use.forEach(function (g) { rules = rules.concat(g.rules); });
    rules.forEach(function (r) {
      if (!ruleRegex(r.path).test(p)) return;
      if (!best || r.path.length > best.path.length || (r.path.length === best.path.length && r.allow && !best.allow)) best = r;
    });
    return { allowed: best ? best.allow : true, rule: best, group: use.length ? (star ? '*' : agent) : null, delay: delay };
  }

  /* ---------------------------------------------------------------- the explorer: a command line over what a site publishes */
  function parseSitemap(xml) {       // SitemapParser: the root must be <urlset> or <sitemapindex>; a <loc> counts only directly inside <url> or <sitemap>
    var doc = new DOMParser().parseFromString(xml, 'application/xml');
    if (doc.getElementsByTagName('parsererror').length) return { error: true, urls: [], sitemaps: [] };
    var root = doc.documentElement, name = root ? root.nodeName : '';
    if (name !== 'urlset' && name !== 'sitemapindex') return { error: true, urls: [], sitemaps: [] };
    var urls = [], maps = [], locs = doc.getElementsByTagName('loc');
    Array.prototype.forEach.call(locs, function (l) {
      var parent = l.parentNode ? l.parentNode.nodeName : '', v = (l.textContent || '').trim();
      if (!v) return;
      if (name === 'sitemapindex' && parent === 'sitemap') maps.push(v);
      else if (name === 'urlset' && parent === 'url') urls.push(v);
    });
    return { urls: urls, sitemaps: maps, index: name === 'sitemapindex' };
  }
  function fmtBytes(n) {             // ByteCountFormatter, file style
    if (n < 1000) return n + (n === 1 ? ' byte' : ' bytes');
    var v = n / 1000, u = 'KB';
    if (v >= 1000) { v = v / 1000; u = 'MB'; }
    return (v < 100 ? (Math.round(v * 10) / 10).toString() : Math.round(v).toString()) + ' ' + u;
  }
  var HELP = [
    'Maps what a site publishes — its robots.txt, the sitemaps that names, and links',
    'in pages you fetch — and lets you walk it like a directory. It never guesses at',
    'paths: `ls` reads the map and asks the site nothing.',
    '',
    '  open <address>    map a site (an address on its own does the same, before one is open;',
    '                    a local server needs its scheme: open http://localhost:3000)',
    '  ls [-l] [path]    list a directory; -l shows where each entry came from',
    '  cd [path]         change directory (.. goes up, / or cd alone goes to the top)',
    '  pwd               where you are',
    '  tree [-L n] [path]  the map below a directory',
    '  find <text>       known paths containing some text',
    '  get [path]        fetch one address and print the response (cat is the same)',
    '  req [path]        load an address into the request builder, without sending',
    '  info              what has been read, and from where',
    '  refresh           read the site’s declarations again',
    '  clear             clear the screen',
    '  Tab completes · ↑ ↓ recall · Esc cancels',
    '',
    'ls -l columns:  S sitemap · A robots Allow · D robots Disallow · L found as a link',
    'robots.txt rules are prefixes and are shown as written; patterns with * are left out.'
  ];
  function splitWords(line) {         // ExplorerCommandParser.split: whitespace, single and double quotes, backslash escapes; null on an unterminated quote
    var words = [], cur = '', inWord = false, quote = null, esc = false;
    for (var i = 0; i < line.length; i++) {
      var ch = line.charAt(i);
      if (esc) { cur += ch; esc = false; inWord = true; }
      else if (ch === '\\' && quote !== "'") { esc = true; inWord = true; }
      else if (quote) { if (ch === quote) quote = null; else cur += ch; }
      else if (ch === '"' || ch === "'") { quote = ch; inWord = true; }
      else if (ch === ' ' || ch === '\t') { if (inWord) { words.push(cur); cur = ''; inWord = false; } }
      else { cur += ch; inWord = true; }
    }
    if (quote) return null;
    if (esc) cur += '\\';
    if (inWord) words.push(cur);
    return words;
  }
  function looksLikeAddress(w) { w = w.toLowerCase(); return w.indexOf('://') >= 0 || w === 'localhost' || w.indexOf('localhost:') === 0 || (w.indexOf('.') >= 0 && w.charAt(0) !== '.' && w.charAt(0) !== '/'); }

  // site: { host, files: {'/robots.txt': text, '/sitemap.xml': xml}, gz: ['/archive.xml.gz'], pages: {'/': {status, type, ms, headers, body: [lines], links: []}} }
  // opts: { links: true }   (Settings → Web Studio → Add links from pages I fetch to the map)
  function makeExplorer(site, opts) {
    opts = opts || { links: true };
    var origin = 'https://' + site.host, tree = null, cwd = [], opened = false, entry = '/', log = [], S = 1, A = 2, D = 4, L = 8;
    function node() { return { kids: Object.create(null), prov: 0, dir: false, qv: 0 }; }
    function newTree() { return { root: node(), declared: 0, foreign: 0, invalid: 0, samples: [] }; }
    function cleanSegs(path) {
      var res = [], parts = path.split('/'), i;
      for (i = 0; i < parts.length; i++) {
        var p = parts[i];
        if (p === '' || p === '.') continue;
        if (p === '..') { if (!res.length) return null; res.pop(); } else res.push(p);
      }
      return res;
    }
    function insertPath(path, prov, hasQuery) {      // 'added' | 'merged' | 'invalid'
      var segs = (path.charAt(0) === '/' || path === '') && path.length <= 2048 ? cleanSegs(path) : null;
      if (!segs || segs.length > 64) { tree.invalid += 1; return 'invalid'; }
      var n = tree.root, i;
      for (i = 0; i < segs.length; i++) { if (!n.kids[segs[i]]) n.kids[segs[i]] = node(); n = n.kids[segs[i]]; }
      var fresh = n.prov === 0;
      n.prov |= prov;
      if (/\/$/.test(path) && segs.length) n.dir = true;
      if (hasQuery) n.qv += 1;
      if (fresh) tree.declared += 1;
      return fresh ? 'added' : 'merged';
    }
    function originOf(m) {            // m: the match of /^(https?):\/\/([^\/?#]+)/ : scheme://host[:port], lower case, a default port left off
      var sch = m[1].toLowerCase(), hp = m[2].toLowerCase();
      if ((sch === 'https' && /:443$/.test(hp)) || (sch === 'http' && /:80$/.test(hp))) hp = hp.replace(/:\d+$/, '');
      return sch + '://' + hp;
    }
    function insertUrl(url, prov) {
      var m = /^(https?):\/\/([^\/?#]+)([^?#]*)(?:\?([^#]*))?/i.exec(url);
      if (!m) { tree.invalid += 1; return 'invalid'; }
      if (originOf(m) !== origin) { tree.foreign += 1; if (tree.samples.length < 3) tree.samples.push(url); return 'foreign'; }
      return insertPath(m[3] || '/', prov, !!(m[4]));
    }
    function nodeAt(segs) { var n = tree.root; for (var i = 0; i < segs.length; i++) { n = n.kids[segs[i]]; if (!n) return null; } return n; }
    function isPlain(t) { return !/[\u0000-\u001f\u007f-\u009f​-‏‪-‮⁠-⁤⁦-⁩﻿]/.test(t); }
    function shown(raw) { if (raw.indexOf('%') < 0) return raw; try { var d = decodeURIComponent(raw); return isPlain(d) ? d : raw; } catch (e) { return raw; } }
    function isDirNode(n) { return !!n && (Object.keys(n.kids).length > 0 || n.dir); }
    function entriesOf(n) {
      return Object.keys(n.kids).map(function (k) { var c = n.kids[k]; return { name: shown(k), raw: k, dir: isDirNode(c), prov: c.prov, kids: Object.keys(c.kids).length, qv: c.qv }; })
        .sort(function (a, b) { if (a.dir !== b.dir) return a.dir ? -1 : 1; var x = a.name.toLowerCase(), y = b.name.toLowerCase(); return x < y ? -1 : x > y ? 1 : a.raw < b.raw ? -1 : a.raw > b.raw ? 1 : 0; });
    }
    function flags(p) { return (p & S ? 'S' : '-') + (p & A ? 'A' : '-') + (p & D ? 'D' : '-') + (p & L ? 'L' : '-'); }
    function display(segs) { return '/' + segs.map(function (s) { return shown(s); }).join('/'); }
    function encSeg(t) { return t.replace(/%(?![0-9a-fA-F]{2})|[^A-Za-z0-9\-._~!$&'()*+,;=:@%]/g, function (c) { return encodeURIComponent(c); }); }
    function rawMatch(input, parentSegs) {
      var p = nodeAt(parentSegs);
      if (!p) return null;
      if (p.kids[input]) return input;
      var ks = Object.keys(p.kids).sort();
      for (var i = 0; i < ks.length; i++) if (shown(ks[i]) === input) return ks[i];
      return null;
    }
    function resolvePath(input, from) {
      var res = input.charAt(0) === '/' || input.charAt(0) === '~' ? [] : from.slice(), body = input.charAt(0) === '~' ? input.slice(1) : input;
      body.split('/').forEach(function (part) {
        if (part === '' || part === '.') return;
        if (part === '..') { if (res.length) res.pop(); return; }
        var raw = rawMatch(part, res);
        res.push(raw !== null ? raw : encSeg(part));
      });
      return res;
    }
    function urlFor(segs, query, asDir) {
      var dir = asDir === undefined || asDir === null ? isDirNode(nodeAt(segs)) : asDir, t = origin + '/' + segs.join('/');
      if (dir && segs.length) t += '/';
      if (query) t += '?' + query;
      return t;
    }
    function fetchFile(path) {
      if (site.gz && site.gz.indexOf(path) >= 0) return { status: 200, gz: true };
      return has(site.files, path) ? { status: 200, text: site.files[path] } : { status: 404 };
    }
    function out(t, k) { return { t: t, k: k || 'out' }; }
    function note(t, res) { log.push(t); if (log.length > 100) log.shift(); res.push(out(t, 'note')); }
    function prompt() { return opened ? site.host + ':' + display(cwd) + ' $' : '$'; }
    function countBy() {
      var c = { s: 0, r: 0, l: 0 };
      (function v(n) { if (n.prov & S) c.s++; if (n.prov & (A | D)) c.r++; if (n.prov & L) c.l++; Object.keys(n.kids).forEach(function (k) { v(n.kids[k]); }); })(tree.root);
      return c;
    }
    function addPageAndLinks(path, page) {
      var added = 0;
      if (insertPath(path, L, false) === 'added') added += 1;
      (page.links || []).forEach(function (l) { var r = /^https?:/i.test(l) ? insertUrl(l, L) : insertPath(l.split(/[?#]/)[0], L, /\?/.test(l)); if (r === 'added') added += 1; });
      return added;
    }

    function open(address, res) {
      var raw = address.trim(), bare = raw.indexOf('://') < 0, text = bare ? 'https://' + raw : raw, m = /^([a-zA-Z][a-zA-Z0-9+.\-]*):\/\/([^\/?#]*)([^?#]*)/.exec(text);
      if (!m || !m[2]) { res.push(out('open: that doesn’t look like an address: ' + raw, 'err')); return res; }
      var scheme = m[1].toLowerCase(), hostPort = m[2].replace(/^.*@/, ''), host = hostPort.replace(/:\d*$/, '').replace(/^\[|\]$/g, '');
      if (scheme !== 'http' && scheme !== 'https') { res.push(out('open: that doesn’t look like an address: ' + raw, 'err')); return res; }
      if (scheme === 'http' && !isThisMacText(host)) { res.push(out('This app’s network policy only allows plain HTTP to this Mac itself. ' + host + ' would need https, or it may not support that.', 'err')); return res; }
      if (host.toLowerCase() !== site.host || scheme !== 'https') { res.push(out('open: this practice site is https://' + site.host + ' and only that (the real client maps any site)', 'err')); return res; }
      tree = newTree(); cwd = []; opened = true; entry = m[3] || '/'; log = [];
      note('mapping ' + site.host + ' — reading what the site publishes', res);
      var robots = fetchFile('/robots.txt'), declared = [];
      if (robots.status === 200) {
        var rb = parseDeclared(robots.text);
        rb.allowed.forEach(function (p) { insertPath(p, A, false); });
        rb.disallowed.forEach(function (p) { insertPath(p, D, false); });
        declared = rb.sitemaps;
        note('robots.txt  200  ' + (rb.allowed.length + rb.disallowed.length) + ' paths, ' + rb.sitemaps.length + ' sitemaps' + (rb.patternsSkipped ? ', ' + rb.patternsSkipped + ' patterns left out' : ''), res);
      } else note('robots.txt  ' + robots.status + '  none published', res);

      var queue = declared.slice(), seen = {}, filesRead = 0, inserted = 0, level = 0, warned = false;
      while (queue.length && level < 3) {
        var foreign = 0, invalid = 0, over = 0, fetch = [];
        queue.forEach(function (v) {
          var t = v.trim(), abs = t.charAt(0) === '/' && t.charAt(1) !== '/' ? origin + t : t, mm = /^(https?):\/\/([^\/?#]+)([^?#]*)/i.exec(abs);
          if (!mm) { if (t) invalid++; return; }
          if (originOf(mm) !== origin) { foreign++; return; }
          if (seen[abs]) return;
          seen[abs] = 1;
          if (fetch.length >= Math.max(0, 40 - filesRead)) { over++; return; }
          fetch.push({ abs: abs, path: mm[3] || '/' });
        });
        if (foreign) note('sitemap  ' + foreign + ' declared on another host or scheme — not requested', res);
        if (invalid) note('sitemap  ' + invalid + ' declared that aren’t addresses — skipped', res);
        if (over) note('sitemap  ' + over + ' more than the 40-file limit — not read', res);
        filesRead += fetch.length;
        var next = [];
        fetch.sort(function (a, b) { return a.abs < b.abs ? -1 : a.abs > b.abs ? 1 : 0; }).forEach(function (f) {
          var r = fetchFile(f.path);
          if (r.status !== 200) { note('sitemap  ' + f.path + '  ' + r.status, res); return; }
          if (r.gz) { note('sitemap  ' + f.path + '  compressed (.gz) — not read', res); return; }
          var sm = parseSitemap(r.text);
          if (sm.error) { note('sitemap  ' + f.path + '  200, but not a sitemap', res); return; }
          sm.urls.forEach(function (u) {
            if (inserted >= 25000) { if (!warned) { note('sitemap  stopped taking paths at 25000 — the site lists more', res); warned = true; } return; }
            insertUrl(u, S); inserted += 1;
          });
          next = next.concat(sm.sitemaps);
          note('sitemap  ' + f.path + '  ' + (sm.sitemaps.length ? 'index of ' + sm.sitemaps.length + ' sitemaps' : sm.urls.length + ' paths'), res);
        });
        queue = next; level += 1;
      }
      if (queue.length && level >= 3) note('sitemap  indexes nested deeper than 3 levels — not followed', res);

      if (opts.links) {
        res.push(out('reading the page you entered for links', 'note'));
        var pg = site.pages[entry];
        if (pg && pg.status >= 200 && pg.status < 300) note('page  ' + pg.status + '  ' + addPageAndLinks(entry, pg) + ' links added', res);
        else if (pg && pg.status >= 300 && pg.status < 400) note('the page  ' + pg.status + '  redirects' + (pg.headers && pg.headers.location ? ' to ' + pg.headers.location : '') + ' — not followed off this site. `open` that address to map it instead.', res);
        else note('page  ' + (pg ? pg.status : 404), res);
      }
      if (tree.declared === 0) {
        res.push(out('Nothing to map: this site publishes no robots.txt paths or sitemap, and the page had no links on this host.', 'note'));
        res.push(out('`get <path>` fetches one address at a time, and the links in what comes back are added.', 'note'));
      } else {
        var c = countBy();
        res.push(out('mapped ' + tree.declared + ' paths — ' + c.s + ' from sitemaps, ' + c.r + ' from robots.txt, ' + c.l + ' from links'));
        if (tree.foreign > 0) res.push(out(tree.foreign + ' entries on another host or scheme were left out (e.g. ' + (tree.samples[0] || '') + ')', 'note'));
        res.push(out('try `ls`, `cd`, `tree`, or `help`', 'note'));
      }
      return res;
    }
    function needSite(res) { res.push(out('no site open — type an address (example.com) or `open <address>`', 'err')); return res; }

    function get(argument, res, verb) {       // ExplorerTarget.resolve: a full address must be on this site (and is used as typed); a path is read against the current directory
      var url, segs, query = null, asDir = null, pathPart = argument || '';
      if (argument && argument.indexOf('://') >= 0) {
        var mm = /^(https?):\/\/([^\/?#]+)([^?#]*)/i.exec(argument);
        if (!mm || originOf(mm) !== origin) { res.push(out(verb + ': that address isn’t on ' + site.host + ' — `open` it to map that site instead', 'err')); return null; }
        url = argument; pathPart = mm[3] || '/';
      } else {
        if (argument) {
          var q = argument.indexOf('?');
          if (q >= 0) { pathPart = argument.slice(0, q); query = argument.slice(q + 1); }
          var hsh = pathPart.indexOf('#'); if (hsh >= 0) pathPart = pathPart.slice(0, hsh);
          segs = resolvePath(pathPart, cwd); asDir = /\/$/.test(pathPart) ? true : null;
        } else segs = cwd.slice();
        url = urlFor(segs, query, asDir);
        pathPart = url.slice(origin.length).replace(/\?.*$/, '') || '/';
      }
      return { url: url, path: pathPart };
    }

    function run(line) {
      var res = [out(prompt() + ' ' + line, 'in')], words = splitWords(line);
      if (words === null) return res.concat(out('unterminated quote', 'err'));
      if (!words.length) return res;
      var first = words[0].toLowerCase(), args = words.slice(1), c;
      if (first === 'help' || first === '?') return res.concat(HELP.map(function (l) { return out(l, 'note'); }));
      if (first === 'clear' || first === 'cls') return [{ clear: true }];
      if (first === 'open') { if (args.length !== 1) return res.concat(out('open: give one address (open example.com)', 'err')); return open(args[0], res); }
      if (first === 'pwd' || first === 'info' || first === 'sources' || first === 'refresh' || first === 'ls' || first === 'dir' || first === 'll' || first === 'cd' || first === 'tree' || first === 'find' || first === 'get' || first === 'cat' || first === 'req' || first === 'request') {
        // syntax first, as the real parser does, then "no site open"
      } else {
        if (!opened && args.length === 0 && looksLikeAddress(words[0])) return open(words[0], res);
        return res.concat(out('command not found: ' + words[0] + '  (try `help`)', 'err'));
      }
      if (first === 'ls' || first === 'dir' || first === 'll') {
        var isLong = first === 'll', paths = [], bad = null;
        args.forEach(function (a) {
          if (a.charAt(0) === '-' && a.length > 1) a.slice(1).split('').forEach(function (f) { if (f === 'l') isLong = true; else if (f !== '1' && f !== 'a' && !bad) bad = f; });
          else paths.push(a);
        });
        if (bad) return res.concat(out('ls: invalid option -- \'' + bad + '\'', 'err'));
        if (paths.length > 1) return res.concat(out('ls: one path at a time', 'err'));
        if (!opened) return needSite(res);
        var target = paths.length ? resolvePath(paths[0], cwd) : cwd, tn = nodeAt(target);
        if (!tn) return res.concat(out('ls: ' + (paths[0] || display(target)) + ': not on the map', 'err'));
        var es = entriesOf(tn);
        if (!es.length) return res.concat(out(isDirNode(tn) ? '(nothing known inside — `get` a page in it and its links are added)' : '(a file — `get` fetches it)', 'note'));
        var labels = es.map(function (e) { return e.name + (e.dir ? '/' : ''); });
        if (!isLong) return res.concat(labels.map(function (t) { return out(t); }));
        var width = Math.min(Math.max.apply(null, labels.map(function (t) { return t.length; })), 48);
        return res.concat(es.map(function (e, i) {
          var t = flags(e.prov) + '  ' + labels[i], notes = [];
          if (e.dir && e.kids > 0) notes.push(e.kids + ' inside');
          if (e.qv > 0) notes.push(e.qv + ' with ?query');
          if (e.prov === 0) notes.push('implied');
          if (notes.length) t += new Array(Math.max(0, width - labels[i].length) + 1).join(' ') + '  ' + notes.join(', ');
          return out(t);
        }));
      }
      if (first === 'cd') {
        if (args.length > 1) return res.concat(out('cd: too many arguments', 'err'));
        if (!opened) return needSite(res);
        var dest = args.length ? resolvePath(args[0], cwd) : [], dn = nodeAt(dest);
        if (!dn) return res.concat(out('cd: ' + (args[0] || '') + ': not on the map', 'err'));
        if (dest.length && !isDirNode(dn)) return res.concat(out('cd: ' + (args[0] || '') + ': a file, not a directory', 'err'));
        cwd = dest; return res;
      }
      if (first === 'pwd') { if (!opened) return needSite(res); return res.concat([out(display(cwd)), out(urlFor(cwd), 'note')]); }
      if (first === 'tree') {
        var depth = 3, tp = null, perr = null;
        for (var i = 0; i < args.length; i++) {
          var a = args[i];
          if (a === '-L') { var dv = i + 1 < args.length && /^-?\d+$/.test(args[i + 1]) ? parseInt(args[i + 1], 10) : NaN; if (!(dv >= 1)) { perr = 'tree: -L needs a depth of 1 or more'; break; } depth = Math.min(dv, 8); i += 1; }
          else if (a.indexOf('-L') === 0 && /^\d+$/.test(a.slice(2)) && parseInt(a.slice(2), 10) >= 1) depth = Math.min(parseInt(a.slice(2), 10), 8);
          else if (a.charAt(0) === '-' && a.length > 1) { perr = 'tree: invalid option ' + a; break; }
          else if (tp !== null) { perr = 'tree: one path at a time'; break; }
          else tp = a;
        }
        if (perr) return res.concat(out(perr, 'err'));
        if (!opened) return needSite(res);
        var tt = tp !== null ? resolvePath(tp, cwd) : cwd, tnode = nodeAt(tt);
        if (!tnode) return res.concat(out('tree: ' + (tp || '') + ': not on the map', 'err'));
        var lines = [], cut = false;
        (function emit(segs, prefix, d) {
          var es2 = entriesOf(nodeAt(segs));
          for (var k = 0; k < es2.length; k++) {
            if (lines.length >= 500) { cut = true; return; }
            var e = es2[k], last = k === es2.length - 1, ln = prefix + (last ? '└── ' : '├── ') + e.name + (e.dir ? '/' : '');
            if (e.dir && d >= depth && e.kids > 0) ln += '  [' + e.kids + ']';
            lines.push(ln);
            if (e.dir && d < depth) { emit(segs.concat([e.raw]), prefix + (last ? '    ' : '│   '), d + 1); if (cut) return; }
          }
        })(tt, '', 1);
        if (cut) lines.push('… more not shown — `tree <dir>` shows one part, `-L n` sets the depth');
        return res.concat(lines.length ? [out(display(tt))].concat(lines.map(function (t) { return out(t); })) : [out('(nothing known here)')]);
      }
      if (first === 'find') {
        var needle = args.join(' ');
        if (!needle) return res.concat(out('find: what are you looking for? (find <text>)', 'err'));
        if (!opened) return needSite(res);
        var found = [], lowered = needle.toLowerCase();
        (function visit(n, trail) {
          Object.keys(n.kids).sort().forEach(function (k) {
            if (found.length >= 200) return;
            var ch = n.kids[k], nx = trail.concat([k]), t = '/' + nx.map(shown).join('/');
            if (ch.prov !== 0 && t.toLowerCase().indexOf(lowered) >= 0) found.push(t + (Object.keys(ch.kids).length === 0 && !ch.dir ? '' : '/'));
            visit(ch, nx);
          });
        })(tree.root, []);
        if (!found.length) return res.concat(out('no known path contains “' + needle + '”', 'note'));
        res = res.concat(found.map(function (t) { return out(t); }));
        if (found.length >= 200) res.push(out('… stopped at 200 matches', 'note'));
        return res;
      }
      if (first === 'info' || first === 'sources') {
        if (!opened) return needSite(res);
        var cn = countBy();
        res.push(out('site       ' + origin, 'note'));
        res.push(out('paths      ' + tree.declared + ' — ' + cn.s + ' from sitemaps, ' + cn.r + ' from robots.txt, ' + cn.l + ' from links', 'note'));
        log.forEach(function (l) { res.push(out('read       ' + l, 'note')); });
        if (tree.foreign > 0) res.push(out('left out   ' + tree.foreign + ' on another host or scheme, e.g. ' + (tree.samples[0] || ''), 'note'));
        if (tree.invalid > 0) res.push(out('left out   ' + tree.invalid + ' that weren’t usable paths', 'note'));
        return res;
      }
      if (first === 'refresh') { if (!opened) return needSite(res); return open(origin + entry, res); }
      if (first === 'req' || first === 'request') {
        if (args.length > 1) return res.concat(out(words[0] + ': one address at a time', 'err'));
        if (!opened) return needSite(res);
        var rq = get(args[0], res, 'req');
        if (rq) res.push(out('loaded ' + rq.url + ' into the request builder — nothing was sent', 'note'));
        return res;
      }
      // get / cat
      if (args.length > 1) return res.concat(out(words[0] + ': one address at a time', 'err'));
      if (!opened) return needSite(res);
      var g = get(args[0], res, 'get');
      if (!g) return res.map(function (x) { return x; });
      res.push(out('GET ' + g.url, 'note'));
      var pg = site.pages[g.path] || { status: 404, type: 'text/html', body: ['404 Not Found'], links: [], ms: 21 };
      var bodyText = pg.body.join('\n'), size = new TextEncoder().encode(bodyText).length;
      res.push(out(pg.status + '  ' + (pg.type || 'no content-type') + '  ' + fmtBytes(size) + '  ' + (pg.ms || 38) + ' ms'));
      ['location', 'server', 'last-modified'].forEach(function (h) { if (pg.headers && pg.headers[h]) res.push(out(h + ': ' + pg.headers[h], 'note')); });
      if (pg.status >= 300 && pg.status < 400) {
        res.push(out('this address  ' + pg.status + '  redirects' + (pg.headers && pg.headers.location ? ' to ' + pg.headers.location : '') + ' — not followed off this site. `open` that address to map it instead.', 'note'));
      } else {
        pg.body.slice(0, 40).forEach(function (l) { res.push(out(l.length > 400 ? l.slice(0, 400) + '…' : l)); });
        if (pg.body.length > 40) res.push(out('… ' + (pg.body.length - 40) + ' more lines — `req` opens this in the request view'));
      }
      if (opts.links && pg.status >= 200 && pg.status < 300) { var added = addPageAndLinks(g.path, pg); if (added > 0) res.push(out('+' + added + ' new paths on the map', 'note')); }
      return res;
    }
    return { run: run, prompt: prompt, open: function () { return open(site.host, []); }, isOpen: function () { return opened; }, tree: function () { return tree; }, counts: function () { return tree ? { declared: tree.declared, by: countBy() } : null; },
      setLinks: function (on) { opts.links = !!on; } };
  }

  /* ---------------------------------------------------------------- shared lab helpers */
  window.__hc = { KIND: KIND, NONINTERNET: NONINTERNET, parseV4: parseV4, parseV6: parseV6, hostInfo: hostInfo, parseUrl: parseUrl, urlHost: urlHost, typedVerdict: typedVerdict, isLocalHost: isLocalHost, linkVerdict: linkVerdict,
    jsonPath: jsonPath, resolveRequest: resolveRequest, parseHeaders: parseHeaders, headerNotes: headerNotes, canonicalSpelling: canonicalSpelling, parseDeclared: parseDeclared, parseRobots: parseRobots,
    robotsDecision: robotsDecision, parseSitemap: parseSitemap, makeExplorer: makeExplorer };
  window.__hcui = {
    wrap: function (title, sub, cls) {
      var K = window.__core, r = K.h('div', { class: 'wg hc ' + (cls || '') });
      r.innerHTML = '<h4>' + K.esc(title) + '</h4>' + (sub ? '<p class="sub">' + sub + '</p>' : '');
      return r;
    },
    chips: function (items, cur, attr) {
      var esc = window.__core.esc;
      return items.map(function (it) {
        return '<button type="button" class="chip' + (it[0] === cur ? ' on' : '') + '" ' + attr + '="' + esc(it[0]) + '" aria-pressed="' + (it[0] === cur ? 'true' : 'false') + '">' + esc(it[1]) + '</button>';
      }).join('');
    },
    pill: function (kind, text) { return '<span class="hc-pill hc-' + kind + '">' + window.__core.esc(text) + '</span>'; }
  };
})();
