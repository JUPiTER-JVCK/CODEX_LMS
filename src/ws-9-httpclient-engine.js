/* Projects part, "The HTTP Client Workbench" chapter: the rules the labs apply (window.__hc), and small helpers shared by the lab files.
   Everything here is pure: text in, answer out, nothing is sent anywhere. test/httpclientviz.py checks each function against facts worked out
   independently (Python's ipaddress module for address kinds, the worked examples in RFC 9309 and Google's robots.txt documentation for matching).

   addresses   parseUrl, hostInfo, typedVerdict, linkVerdict   which addresses the client will send to, and which a fetched page may point it at
   templates   resolveRequest                                    {{variables}}: where each value comes from, and when a request is stopped
   headers     headerNotes                                       security headers and cookies read as notes, not a grade
   robots      parseRobots, robotsDecision                       RFC 9309: groups, longest match wins, allow beats disallow on a tie
   explorer    makeExplorer                                      a command line over what a site publishes (robots.txt, sitemaps, links in a page)
   The rules come from the iTERMiNAL HTTP client brief (commit 32aa510) and are a model of it, not a copy of its code. */
(function () {
  'use strict';

  /* ---------------------------------------------------------------- addresses */
  var KIND = {
    unspecified: 'Unspecified (any address)', loopback: 'Loopback — this machine', private: 'Private network', linklocal: 'Link-local',
    cgnat: 'Shared address space (carrier-grade NAT)', multicast: 'Multicast', public: 'Public internet',
    localname: 'A .local name (found by multicast DNS on your own network)', single: 'A single-label name (only a private network can answer it)',
    name: 'A name that looks public'
  };
  var NONINTERNET = { unspecified: 1, loopback: 1, private: 1, linklocal: 1, cgnat: 1, multicast: 1, localname: 1, single: 1 };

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
    var a = Math.floor(v / 16777216), b = Math.floor(v / 65536) % 256;
    if (v === 0) return 'unspecified';
    if (a === 127) return 'loopback';
    if (a === 10 || (a === 172 && b >= 16 && b <= 31) || (a === 192 && b === 168)) return 'private';
    if (a === 169 && b === 254) return 'linklocal';
    if (a === 100 && b >= 64 && b <= 127) return 'cgnat';
    if (a >= 224 && a <= 239) return 'multicast';
    return 'public';
  }
  function kindV6(g) {
    var i, zero = true;
    for (i = 0; i < 8; i++) if (g[i] !== 0) zero = false;
    if (zero) return 'unspecified';
    var head0 = true;
    for (i = 0; i < 7; i++) if (g[i] !== 0) head0 = false;
    if (head0 && g[7] === 1) return 'loopback';
    var mapped = true;
    for (i = 0; i < 5; i++) if (g[i] !== 0) mapped = false;
    if (mapped && g[5] === 0xffff) return kindV4(g[6] * 65536 + g[7]);   // ::ffff:7f00:1 is 127.0.0.1 wearing an IPv6 coat
    if ((g[0] & 0xffc0) === 0xfe80) return 'linklocal';
    if ((g[0] & 0xfe00) === 0xfc00) return 'private';
    if ((g[0] & 0xff00) === 0xff00) return 'multicast';
    return 'public';
  }
  function showV6(g) { return g.map(function (x) { return x.toString(16); }).join(':'); }

  // What a host is, judged as written: numbers are decoded, names are never resolved.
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

  // scheme://user:pass@host:port/path?query#frag, or a bare address such as example.com or localhost:8080
  function parseUrl(text) {
    var s = String(text || '').trim(), r = { input: s, scheme: '', bare: false, host: '', port: '', rest: '', user: '' };
    if (!s) { r.bad = 'empty'; return r; }
    var m = /^([a-zA-Z][a-zA-Z0-9+.\-]*):\/\/(.*)$/.exec(s), after;
    if (m) { r.scheme = m[1].toLowerCase(); after = m[2]; }
    else {
      var m2 = /^([a-zA-Z][a-zA-Z0-9+.\-]*):(.*)$/.exec(s);
      if (m2 && !/^\d+([\/?#]|$)/.test(m2[2])) { r.scheme = m2[1].toLowerCase(); r.rest = m2[2]; return r; }   // mailto:, data:, javascript:
      r.bare = true; r.scheme = 'https'; after = s;
    }
    var cut = after.search(/[\/?#]/), auth = cut < 0 ? after : after.slice(0, cut);
    r.rest = cut < 0 ? '' : after.slice(cut);
    var at = auth.lastIndexOf('@');
    if (at >= 0) { r.user = auth.slice(0, at); auth = auth.slice(at + 1); }
    var pm = /^(\[[^\]]*\]|[^:]*)(?::(\d*))?$/.exec(auth);
    if (!pm) { r.bad = 'host'; return r; }
    r.host = pm[1]; r.port = pm[2] || '';
    if (!r.host) r.bad = 'host';
    return r;
  }

  // 1. You typed it in the address field.
  function typedVerdict(text) {
    var u = parseUrl(text);
    if (u.bad) return { ok: false, tone: 'bad', head: 'Not a URL', why: 'That does not look like a URL, so nothing is sent.', u: u };
    if (u.scheme !== 'http' && u.scheme !== 'https')
      return { ok: false, tone: 'bad', head: 'Refused', why: 'Only http and https are sent. “' + u.scheme + '” is not one of them.', u: u };
    var hi = hostInfo(u.host);
    if (hi.bad) return { ok: false, tone: 'bad', head: 'Not a URL', why: 'The host “' + u.host + '” is not valid (' + hi.how + ').', u: u, hi: hi };
    if (u.scheme === 'http' && hi.kind !== 'loopback')
      return { ok: false, tone: 'bad', head: 'Refused', why: 'Plain http is only sent to this Mac. This host is not this Mac, so the request would cross a network in clear text.',
        fix: 'Use https:// instead', fixUrl: 'https://' + text.trim().replace(/^[a-zA-Z][a-zA-Z0-9+.\-]*:\/\//, ''), u: u, hi: hi };
    if (u.scheme === 'http')
      return { ok: true, tone: 'ok', head: 'Sent', why: 'Plain http, but the destination is this Mac, so the request never leaves the machine.', u: u, hi: hi };
    return { ok: true, tone: 'ok', head: 'Sent', why: (u.bare ? 'A bare address is sent as https://. ' : '') + 'The connection is encrypted and the certificate must be one this Mac trusts: there is no way to click through a bad one.', u: u, hi: hi, assumed: u.bare };
  }

  // 2. A page you fetched links to it, and you ask for a download, a preview or a crawl.
  //    The page is described as {kind: 'public'|'loopback'|'private'|...}: where the page itself came from.
  function linkVerdict(text, pageKind) {
    var u = parseUrl(text), reasons = [], notes = [];
    if (u.bad) return { ok: false, tone: 'bad', head: 'Left out', reasons: ['That does not look like a URL.'], notes: notes, u: u };
    if (u.scheme !== 'http' && u.scheme !== 'https') return { ok: false, tone: 'bad', head: 'Left out', reasons: ['Only http and https are fetched. “' + u.scheme + '” is not one of them.'], notes: notes, u: u };
    var hi = hostInfo(u.host);
    if (hi.bad) return { ok: false, tone: 'bad', head: 'Left out', reasons: ['The host is not valid (' + hi.how + ').'], notes: notes, u: u, hi: hi };
    if (NONINTERNET[hi.kind] && pageKind !== hi.kind)
      reasons.push('It is not on the public internet (' + KIND[hi.kind].toLowerCase() + ') and the page it was found on did not come from there. A web page may not aim this app at your own machine or network.');
    if (u.scheme === 'http' && hi.kind !== 'loopback') reasons.push('Plain http is only used for this Mac.');
    if (u.user) notes.push('The address carries a user name and password. They are not sent to the page’s site and are masked wherever the address is written down.');
    if (hi.kind === 'name') notes.push('Names are judged as written, not looked up. A public-looking name that someone has pointed at a private address would not be noticed: this is the one gap the design states (compare DNS rebinding in the Web and API Attacks chapter).');
    if (reasons.length) return { ok: false, tone: 'warn', head: 'Left out', reasons: reasons, notes: notes, u: u, hi: hi };
    return { ok: true, tone: 'ok', head: 'Fetched', reasons: ['Nothing in the address rules it out. It is requested with no cookies, no credentials and none of the headers the page was fetched with.'], notes: notes, u: u, hi: hi };
  }

  /* ---------------------------------------------------------------- {{variables}} in .http files */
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
  function fakeUuid(seed) {
    var h = 0x811c9dc5 >>> 0, s = String(seed || 'x');
    for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; }
    function hx(n) { var o = ''; for (var i = 0; i < n; i++) { h = Math.imul(h ^ (h >>> 13), 0x5bd1e995) >>> 0; o += (h >>> 28).toString(16); } return o; }
    return hx(8) + '-' + hx(4) + '-4' + hx(3) + '-a' + hx(3) + '-' + hx(12);
  }

  // text: one request in .http syntax (with any @name = value lines above it).
  // ctx: {env: {name: value}|null, envName, secrets: {name: {value, hosts}}, responses: {login: {body, headers, host}}}
  function resolveRequest(text, ctx) {
    ctx = ctx || {};
    var env = ctx.env || {}, secrets = ctx.secrets || {}, responses = ctx.responses || {}, fileVars = {}, lines = [], trace = [], stop = null;
    String(text).split('\n').forEach(function (l) {
      var m = /^@([A-Za-z_]\w*)\s*=\s*(.*)$/.exec(l.trim());
      if (m) fileVars[m[1]] = m[2]; else if (!/^\s*(#|\/\/)/.test(l)) lines.push(l);
    });
    var body = lines.join('\n').replace(/^\n+/, '');
    var used = [];                  // names in order of first use
    function lookup(name) {
      name = name.trim();
      if (/^\$(processEnv|dotenv)\b/.test(name)) return { stop: 'refused', text: '“' + name.split(/\s/)[0] + '” is refused on purpose: a file that came from somewhere else must not be able to read this Mac’s environment.' };
      if (/^\$(uuid|guid)$/.test(name)) return { value: fakeUuid(name + (ctx.seed || '')), from: 'built-in (a new one every send)' };
      if (name === '$timestamp') return { value: '1767225600', from: 'built-in (the time, in seconds, at send)' };
      if (name === '$isoTimestamp') return { value: '2026-01-01T00:00:00.000Z', from: 'built-in (the time at send)' };
      var ri = /^\$randomInt\s+(-?\d+)\s+(-?\d+)$/.exec(name);
      if (ri) return { value: String(Math.min(+ri[1], +ri[2])), from: 'built-in (a random whole number between ' + ri[1] + ' and ' + ri[2] + ')' };
      if (name.charAt(0) === '$') return { stop: 'unknown', text: 'There is no built-in called “' + name + '”.' };
      var ch = /^([A-Za-z_]\w*)\.response\.(body|headers)\.(.+)$/.exec(name);
      if (ch) {
        var r = responses[ch[1]];
        if (!r) return { stop: 'chain', text: '“' + name + '” needs the response of “' + ch[1] + '”, which has not been run in this pane. Run it first: the client never sends another request for you.' };
        if (ch[2] === 'body') {
          var jp = jsonPath(r.body, ch[3]);
          if (jp.missing) return { stop: 'chain', text: '“' + ch[1] + '” answered, but its body has nothing at ' + ch[3] + '.' };
          return { value: jp.value, from: 'the last response of “' + ch[1] + '” (body ' + ch[3] + ')', chain: true };
        }
        var hk = Object.keys(r.headers || {}).filter(function (k) { return k.toLowerCase() === ch[3].toLowerCase(); })[0];
        if (!hk) return { stop: 'chain', text: '“' + ch[1] + '” answered, but sent no header called ' + ch[3] + '.' };
        return { value: r.headers[hk], from: 'the last response of “' + ch[1] + '” (header ' + ch[3] + ')', chain: true };
      }
      if (secrets[name]) {
        var sv = secrets[name].value;
        if (!sv) return { stop: 'empty', text: '“' + name + '” has no value. It is marked secret, so its value lives in the Keychain, and nothing has been saved there yet.' };
        return { value: sv, from: 'the Keychain (secret' + (ctx.envName ? ', environment “' + ctx.envName + '”' : '') + ')', secret: true };
      }
      if (Object.prototype.hasOwnProperty.call(env, name) && env[name] !== '') return { value: env[name], from: 'environment “' + ctx.envName + '”' };
      if (Object.prototype.hasOwnProperty.call(fileVars, name) && fileVars[name] !== '') return { value: fileVars[name], from: 'a @' + name + ' line in this file' };
      return { stop: 'missing', text: '“' + name + '” has no value: it is not in the chosen environment, not defined in the file, and it is not a built-in.' };
    }
    function fill(s, depth) {
      return s.replace(/\{\{([^}]*)\}\}/g, function (all, raw) {
        var name = raw.trim();
        if (stop) return all;
        var r = lookup(name);
        if (r.stop) { stop = { name: name, kind: r.stop, text: r.text }; return all; }
        used.push({ name: name, from: r.from, secret: !!r.secret, value: r.value, chain: !!r.chain });
        if (depth < 4 && /\{\{/.test(r.value)) return fill(r.value, depth + 1);
        return r.value;
      });
    }
    var filled = fill(body, 0);
    var first = filled.split('\n')[0] || '', m = /^([A-Za-z]+)\s+(\S+)/.exec(first);
    var url = m ? m[2] : '', host = '';
    if (!stop && m) { var pu = parseUrl(url); host = pu.host.toLowerCase(); if (pu.bad) stop = { name: '', kind: 'url', text: 'The address is still not a URL after the variables were filled in: ' + url }; }
    if (!stop) {   // a secret goes only to the hosts it was saved for
      used.forEach(function (u) {
        if (stop || !u.secret) return;
        var hs = (secrets[u.name].hosts || []).map(function (x) { return x.toLowerCase(); });
        if (hs.indexOf(host) < 0) stop = { name: u.name, kind: 'host', text: hs.length ? '“' + u.name + '” is only sent to ' + hs.join(', ') + ', and this request goes to ' + host + '.' : '“' + u.name + '” has no hosts listed, so it is never sent. Add the host it belongs to first.' };
      });
    }
    var seen = {}, rows = used.filter(function (u) { if (seen[u.name]) return false; seen[u.name] = 1; return true; });
    var shown = filled;
    used.forEach(function (u) { if (u.secret && u.value) shown = shown.split(u.value).join('••••••'); });
    return { ok: !stop, stop: stop, request: stop ? '' : shown, host: host, trace: rows, raw: body };
  }

  /* ---------------------------------------------------------------- security headers, read as notes */
  function parseHeaders(text) {
    var out = [];
    String(text).split('\n').forEach(function (l) {
      var i = l.indexOf(':');
      if (i > 0 && !/^\s/.test(l)) out.push([l.slice(0, i).trim(), l.slice(i + 1).trim()]);
    });
    return out;
  }
  function headerNotes(text, scheme) {
    scheme = scheme || 'https';
    var hs = parseHeaders(text), notes = [];
    function get(n) { n = n.toLowerCase(); var r = hs.filter(function (x) { return x[0].toLowerCase() === n; }); return r.length ? r[0][1] : null; }
    function add(k, tag, t) { notes.push({ k: k, tag: tag, t: t }); }
    // HSTS
    var hsts = get('Strict-Transport-Security');
    if (hsts === null) add('warn', 'HSTS', 'Not sent. Browsers will try plain http first on a first visit, and nothing stops a downgrade.');
    else {
      var ma = /max-age\s*=\s*"?(\d+)"?/i.exec(hsts), sub = /includeSubDomains/i.test(hsts), pre = /(^|;)\s*preload\b/i.test(hsts);
      if (scheme === 'http') add('warn', 'HSTS', 'Sent over plain http, where browsers ignore it. It only counts when it arrives over https.');
      else if (!ma) add('warn', 'HSTS', 'Sent without a max-age, so it has no effect.');
      else if (+ma[1] === 0) add('warn', 'HSTS', 'max-age=0 switches HSTS off: browsers that had remembered the site forget it.');
      else add('info', 'HSTS', 'Sent: remembered for ' + Math.round(+ma[1] / 86400) + ' days' + (sub ? ', covers subdomains' : ', this host only') + (pre ? ', asks to be preloaded' : '') + '.');
    }
    // CSP
    var csp = get('Content-Security-Policy'), rep = get('Content-Security-Policy-Report-Only');
    if (csp === null) add('warn', 'CSP', 'No Content-Security-Policy. Nothing limits where scripts and other content may load from.');
    else {
      var dirs = csp.split(';').map(function (x) { return x.trim(); }).filter(Boolean), map = {};
      dirs.forEach(function (d) { var p = d.split(/\s+/); map[p[0].toLowerCase()] = p.slice(1); });
      var sc = map['script-src'] || map['default-src'];
      if (!sc) add('warn', 'CSP', 'No script-src or default-src, so scripts are unrestricted.');
      else {
        var bad = ["'unsafe-inline'", "'unsafe-eval'"].filter(function (x) { return sc.indexOf(x) >= 0; });
        if (bad.length) add('warn', 'CSP', 'Scripts allow ' + bad.join(' and ') + ', which gives back much of what a policy is for.');
        else add('info', 'CSP', 'Sent, with ' + dirs.length + ' directive' + (dirs.length === 1 ? '' : 's') + '.');
      }
    }
    if (rep !== null) add('info', 'CSP', 'A Report-Only policy is also sent: violations are reported, nothing is blocked.');
    // framing
    var xfo = get('X-Frame-Options'), fa = csp !== null && /(^|;)\s*frame-ancestors\b/i.test(csp);
    if (fa) add('info', 'Framing', 'CSP frame-ancestors says who may put this page in a frame.' + (xfo ? ' X-Frame-Options (' + xfo + ') is older and is ignored where frame-ancestors is understood.' : ''));
    else if (xfo !== null) add('info', 'Framing', 'X-Frame-Options: ' + xfo + '.');
    else add('warn', 'Framing', 'Neither X-Frame-Options nor frame-ancestors: any site may put this page in a frame (clickjacking).');
    var xct = get('X-Content-Type-Options');
    if (xct !== null && /nosniff/i.test(xct)) add('info', 'nosniff', 'Sent: the browser must trust the declared Content-Type.');
    else add('warn', 'nosniff', 'Not sent as nosniff: a browser may guess a different type from the content.');
    var rp = get('Referrer-Policy');
    add('info', 'Referrer', rp !== null ? 'Referrer-Policy: ' + rp + '.' : 'No Referrer-Policy: the browser’s default applies.');
    var pp = get('Permissions-Policy');
    add('info', 'Permissions', pp !== null ? 'Permissions-Policy is set.' : 'No Permissions-Policy: powerful features keep the browser’s defaults.');
    [['Cross-Origin-Opener-Policy', 'COOP'], ['Cross-Origin-Embedder-Policy', 'COEP'], ['Cross-Origin-Resource-Policy', 'CORP']].forEach(function (p) {
      var v = get(p[0]);
      add('info', p[1], v !== null ? p[0] + ': ' + v + '.' : p[0] + ' is not set.');
    });
    // cookies: names and flags, never values
    hs.filter(function (x) { return x[0].toLowerCase() === 'set-cookie'; }).forEach(function (x) {
      var parts = x[1].split(';').map(function (s) { return s.trim(); }), nv = parts.shift(), name = nv.split('=')[0];
      var f = { secure: false, httponly: false, samesite: '', domain: '', path: '', life: '' };
      parts.forEach(function (a) {
        var k = a.split('=')[0].toLowerCase(), v = a.indexOf('=') >= 0 ? a.slice(a.indexOf('=') + 1) : '';
        if (k === 'secure') f.secure = true; else if (k === 'httponly') f.httponly = true; else if (k === 'samesite') f.samesite = v;
        else if (k === 'domain') f.domain = v; else if (k === 'path') f.path = v; else if (k === 'max-age' || k === 'expires') f.life = k + '=' + v;
      });
      var flags = [f.secure ? 'Secure' : 'not Secure', f.httponly ? 'HttpOnly' : 'not HttpOnly', 'SameSite=' + (f.samesite || 'unset')];
      if (f.domain) flags.push('Domain=' + f.domain);
      if (f.path) flags.push('Path=' + f.path);
      if (f.life) flags.push(f.life);
      var warn = [];
      if (!f.secure) warn.push('not Secure');
      if (/^none$/i.test(f.samesite) && !f.secure) warn.push('SameSite=None without Secure, which browsers reject');
      add(warn.length ? 'warn' : 'info', 'Cookie', name + ': ' + flags.join(', ') + (warn.length ? '. Look at: ' + warn.join('; ') + '.' : '.'));
    });
    return notes;
  }

  /* ---------------------------------------------------------------- robots.txt (RFC 9309) */
  function normPath(s) {          // non-ASCII becomes %XX (UTF-8), escapes are upper-cased, so a rule and a path compare in the same spelling
    return String(s).replace(/[^\x00-\x7f]+/g, function (c) { return encodeURIComponent(c); }).replace(/%[0-9a-f]{2}/gi, function (m) { return m.toUpperCase(); });
  }
  function parseRobots(text) {
    var groups = [], sitemaps = [], cur = null, lastWasAgent = false;
    String(text).split(/\r?\n/).forEach(function (raw, i) {
      var l = raw.replace(/#.*$/, '').trim(), c = l.indexOf(':');
      if (c < 0) return;
      var key = l.slice(0, c).trim().toLowerCase(), val = l.slice(c + 1).trim();
      if (key === 'user-agent') {
        if (!cur || !lastWasAgent) { cur = { agents: [], rules: [], delay: null, line: i + 1 }; groups.push(cur); }
        cur.agents.push(val.toLowerCase()); lastWasAgent = true; return;
      }
      lastWasAgent = false;
      if (key === 'sitemap') { if (val) sitemaps.push(val); return; }
      if (!cur) return;
      if (key === 'allow' || key === 'disallow') { if (val !== '') cur.rules.push({ allow: key === 'allow', path: normPath(val), raw: val, line: i + 1 }); }
      else if (key === 'crawl-delay' && /^\d+(\.\d+)?$/.test(val)) cur.delay = +val;
    });
    return { groups: groups, sitemaps: sitemaps };
  }
  function ruleRegex(p) {
    var anchored = p.length > 0 && p.charAt(p.length - 1) === '$';
    if (anchored) p = p.slice(0, -1);
    var re = p.split('*').map(function (x) { return x.replace(/[.+?^${}()|[\]\\\/]/g, '\\$&'); }).join('.*');
    return new RegExp('^' + re + (anchored ? '$' : ''));
  }
  // May the crawler whose product token is `agent` fetch `path` (path plus query, such as /search?q=a)?
  function robotsDecision(robots, agent, path) {
    var tok = String(agent).toLowerCase(), use = robots.groups.filter(function (g) { return g.agents.indexOf(tok) >= 0; }), star = false;
    if (!use.length) { use = robots.groups.filter(function (g) { return g.agents.indexOf('*') >= 0; }); star = true; }
    var rules = [];
    use.forEach(function (g) { rules = rules.concat(g.rules); });
    var p = normPath(path), best = null;
    rules.forEach(function (r) {
      if (!ruleRegex(r.path).test(p)) return;
      if (!best || r.path.length > best.path.length || (r.path.length === best.path.length && r.allow && !best.allow)) best = r;
    });
    return { allowed: best ? best.allow : true, rule: best, group: use.length ? (star ? '*' : agent) : null, delay: use.reduce(function (d, g) { return g.delay !== null ? g.delay : d; }, null) };
  }

  /* ---------------------------------------------------------------- the explorer: a command line over what a site publishes */
  function parseSitemap(xml) {
    var doc = new DOMParser().parseFromString(xml, 'application/xml');
    if (doc.getElementsByTagName('parsererror').length) return { error: true, urls: [], sitemaps: [] };
    function locs(tag, wrap) {
      return Array.prototype.map.call(doc.getElementsByTagName(wrap), function (n) { var l = n.getElementsByTagName('loc')[0]; return l ? l.textContent.trim() : ''; }).filter(Boolean);
    }
    return { urls: locs('loc', 'url'), sitemaps: locs('loc', 'sitemap') };
  }
  function pathOf(u, origin) {    // same site only: scheme + host + port must match exactly; returns the path, or null
    var m = /^(https?):\/\/([^\/?#]+)([^?#]*)/i.exec(u);
    if (!m) return u.charAt(0) === '/' ? u.split(/[?#]/)[0] : null;
    return (m[1].toLowerCase() + '://' + m[2].toLowerCase()) === origin ? (m[3] || '/') : null;
  }
  function makeExplorer(site) {
    function mk(name) { return { name: name, kids: Object.create(null), flags: {}, page: false }; }
    var origin = 'https://' + site.host, root = mk(''), cwd = [], opened = false, stats = null;
    var SOURCES = [['S', 'sitemap'], ['A', 'robots Allow'], ['D', 'robots Disallow'], ['L', 'found as a link']];
    function node(parts, create) {
      var n = root;
      for (var i = 0; i < parts.length; i++) {
        if (!n.kids[parts[i]]) { if (!create) return null; n.kids[parts[i]] = mk(parts[i]); }
        n = n.kids[parts[i]];
      }
      return n;
    }
    function split(p) { return p.split('/').filter(Boolean); }
    function add(path, flag) {     // returns 1 when this path now has a source it did not have before, 0 when it already did, false for a pattern
      var p = path.split(/[?#]/)[0];
      if (p.indexOf('*') >= 0 || p.indexOf('$') >= 0) return false;      // a pattern names nothing
      var n = node(split(p), true), fresh = !n.flags[flag];
      n.flags[flag] = true; if (!/\/$/.test(p) || p === '/') n.page = true;
      return fresh ? 1 : 0;
    }
    function allFlags(n) { var f = {}; Object.keys(n.flags).forEach(function (k) { f[k] = 1; }); Object.keys(n.kids).forEach(function (k) { var c = allFlags(n.kids[k]); Object.keys(c).forEach(function (x) { f[x] = 1; }); }); return f; }
    function count(n) { var c = 0; Object.keys(n.kids).forEach(function (k) { c += 1 + count(n.kids[k]); }); return c; }
    function resolve(arg) {
      var parts = arg && arg.charAt(0) === '/' ? [] : cwd.slice();
      (arg || '').split('/').forEach(function (s) { if (s === '..') parts.pop(); else if (s && s !== '.' && s !== '~') parts.push(s); });
      if (arg === '~' || arg === '/') parts = [];
      return parts;
    }
    function sortedKids(n) { return Object.keys(n.kids).sort(function (a, b) { var da = Object.keys(n.kids[a].kids).length > 0, db = Object.keys(n.kids[b].kids).length > 0; return da === db ? (a < b ? -1 : 1) : da ? -1 : 1; }); }
    function flagStr(n) { var f = allFlags(n); return SOURCES.map(function (s) { return f[s[0]] ? s[0] : '-'; }).join(''); }
    function out(t, k) { return { t: t, k: k || 'out' }; }
    function prompt() { return site.host + ':/' + cwd.join('/') + ' $'; }
    function fetchText(path) { return site.files[path] === undefined ? null : site.files[path]; }

    function open() {
      var lines = [], fromRobots = 0, fromSitemaps = 0, fromLinks = 0, other = [];
      root = mk(''); cwd = []; opened = true;
      lines.push(out('mapping ' + site.host + ' — reading what the site publishes', 'note'));
      var robots = fetchText('/robots.txt');
      if (robots === null) { lines.push(out('robots.txt  404  nothing declared', 'note')); }
      var pr = robots === null ? { groups: [], sitemaps: [] } : parseRobots(robots);
      if (robots !== null) {
        pr.groups.forEach(function (g) { g.rules.forEach(function (r) { var k = add(r.raw, r.allow ? 'A' : 'D'); if (k) fromRobots++; }); });
        lines.push(out('robots.txt  200  ' + fromRobots + ' paths, ' + pr.sitemaps.length + ' sitemap' + (pr.sitemaps.length === 1 ? '' : 's')));
      }
      var files = 0, queue = pr.sitemaps.map(function (u) { return [u, 1]; }), seen = {};
      while (queue.length) {
        var it = queue.shift(), u = it[0], depth = it[1];
        if (seen[u]) continue; seen[u] = 1;
        var sp = pathOf(u, origin);
        if (sp === null) { lines.push(out('sitemap  ' + u + '  another site: reported, not requested', 'note')); continue; }
        if (/\.gz$/i.test(sp)) { lines.push(out('sitemap  ' + sp + '  compressed: not read', 'note')); continue; }
        if (files >= 40) { lines.push(out('sitemap  stopped at 40 files', 'note')); break; }
        var xml = fetchText(sp);
        files++;
        if (xml === null) { lines.push(out('sitemap  ' + sp + '  404', 'err')); continue; }
        var sm = parseSitemap(xml);
        if (sm.error) { lines.push(out('sitemap  ' + sp + '  could not be read', 'err')); continue; }
        var n = 0;
        sm.urls.forEach(function (x) { var p = pathOf(x, origin); if (p === null) { other.push(x); return; } if (add(p, 'S')) { n++; fromSitemaps++; } });
        lines.push(out('sitemap  ' + sp + '  ' + (sm.sitemaps.length ? sm.sitemaps.length + ' sitemaps' : n.toLocaleString('en-US') + ' paths')));
        if (depth < 3) sm.sitemaps.forEach(function (x) { queue.push([x, depth + 1]); });
      }
      if (other.length) lines.push(out(other.length + ' path' + (other.length === 1 ? '' : 's') + ' in sitemaps name another host (e.g. ' + other[0] + '): reported, not requested', 'note'));
      if (site.pages['/']) {
        lines.push(out('reading the page you entered for links', 'note'));
        var added = linksOf('/');
        fromLinks = added.n;
        lines.push(out('page  200  ' + added.n + ' links added' + (added.other ? ', ' + added.other + ' to other sites listed only' : '')));
      }
      stats = { robots: fromRobots, sitemaps: fromSitemaps, links: fromLinks, files: files };
      lines.push(out('mapped ' + (fromRobots + fromSitemaps + fromLinks) + ' paths — ' + fromSitemaps + ' from sitemaps, ' + fromRobots + ' from robots.txt, ' + fromLinks + ' from links'));
      return lines;
    }
    function linksOf(path) {
      var page = site.pages[path], n = 0, other = 0;
      if (!page) return { n: 0, other: 0 };
      page.links.forEach(function (l) {
        var p = pathOf(l, origin);
        if (p === null) { other++; return; }
        if (add(p, 'L')) n++;
      });
      return { n: n, other: other };
    }

    function run(line) {
      var res = [out(prompt() + ' ' + line, 'in')], a = line.trim().split(/\s+/).filter(Boolean), c = (a.shift() || '').toLowerCase();
      if (!c) return res;
      if (c === 'clear' || c === 'cls') return [{ clear: true }];
      if (c === 'help' || c === '?') {
        return res.concat([['open <address>', 'map a site'], ['ls [-l] [path]', 'list; -l shows where each entry came from'], ['cd [path] / pwd', 'move / print where you are'], ['tree [-L n] [path]', 'the map below a directory'], ['find <text>', 'known paths containing the text'],
          ['get [path]', 'fetch one address and print it'], ['refresh', 'read the declarations again'], ['info', 'what was read, and from where'], ['clear', 'clear the screen']].map(function (x) { return out('  ' + (x[0] + '                      ').slice(0, 22) + x[1]); }));
      }
      if (c === 'open') {
        var target = (a[0] || '').replace(/^https?:\/\//, '').replace(/\/.*$/, '');
        if (!target) return res.concat(out('open: give an address, such as ' + site.host, 'err'));
        if (target !== site.host) return res.concat(out('open: this practice site only knows ' + site.host + ' (the real client maps any site)', 'err'));
        return res.concat(open());
      }
      if (!opened) return res.concat(out(c + ': no site is open yet. Type  open ' + site.host, 'err'));
      if (c === 'refresh') return res.concat(open());
      if (c === 'pwd') return res.concat(out(site.host + ':/' + cwd.join('/')));
      if (c === 'cd') {
        var dest = resolve(a[0] || '/'), dn = node(dest, false);
        if (!dn) return res.concat(out('cd: ' + (a[0] || '') + ': not in the map', 'err'));
        cwd = dest; return res;
      }
      if (c === 'ls' || c === 'dir' || c === 'll') {
        var long = c === 'll' || a.indexOf('-l') >= 0, arg = a.filter(function (x) { return x.charAt(0) !== '-'; })[0], p = resolve(arg), dn2 = node(p, false);
        if (!dn2) return res.concat(out('ls: ' + (arg || '') + ': not in the map', 'err'));
        var ks = sortedKids(dn2);
        if (!ks.length) return res.concat(out(dn2.page ? '(a page, nothing below it)' : '(empty)', 'note'));
        ks.forEach(function (k) {
          var kn = dn2.kids[k], isDir = Object.keys(kn.kids).length > 0, inside = count(kn);
          res.push(out((long ? flagStr(kn) + '  ' : '') + k + (isDir ? '/' : '') + (long && isDir ? '      ' + inside + ' inside' : '')));
        });
        if (long) res.push(out('S sitemap  A robots Allow  D robots Disallow  L found as a link', 'note'));
        return res;
      }
      if (c === 'tree') {
        var depthMax = 99, args = [];
        for (var i = 0; i < a.length; i++) { if (a[i] === '-L' && a[i + 1]) { depthMax = parseInt(a[++i], 10); } else if (/^-L\d+$/.test(a[i])) depthMax = parseInt(a[i].slice(2), 10); else args.push(a[i]); }
        if (!(depthMax >= 1)) return res.concat(out('tree: -L needs a number of 1 or more', 'err'));
        var tn = node(resolve(args[0]), false);
        if (!tn) return res.concat(out('tree: ' + args[0] + ': not in the map', 'err'));
        var lines = [out('/' + resolve(args[0]).join('/'))];
        (function walk(n, prefix, d) {
          var ks2 = sortedKids(n);
          ks2.forEach(function (k, ix) {
            var last = ix === ks2.length - 1, kn = n.kids[k], isDir = Object.keys(kn.kids).length > 0;
            lines.push(out(prefix + (last ? '└── ' : '├── ') + k + (isDir ? '/' : '')));
            if (isDir && d < depthMax) walk(kn, prefix + (last ? '    ' : '│   '), d + 1);
            else if (isDir) lines.push(out(prefix + (last ? '    ' : '│   ') + '    … ' + count(kn) + ' more (use -L ' + (depthMax + 1) + ')', 'note'));
          });
        })(tn, '', 1);
        return res.concat(lines);
      }
      if (c === 'find') {
        if (!a[0]) return res.concat(out('find: give some text to look for', 'err'));
        var hits = [];
        (function walk(n, path) { Object.keys(n.kids).sort().forEach(function (k) { var pp = path + '/' + k; if (pp.toLowerCase().indexOf(a[0].toLowerCase()) >= 0) hits.push(pp + '  ' + flagStr(n.kids[k])); walk(n.kids[k], pp); }); })(root, '');
        return res.concat(hits.length ? hits.slice(0, 40).map(function (x) { return out(x); }) : [out('nothing in the map contains “' + a[0] + '”', 'note')]);
      }
      if (c === 'get' || c === 'cat') {
        var gp = '/' + resolve(a[0]).join('/'), trailing = a[0] && /\/$/.test(a[0]) && gp !== '/' ? gp + '/' : gp;
        var key = site.pages[trailing] ? trailing : gp, pg = site.pages[key];
        if (!pg) return res.concat([out('GET https://' + site.host + trailing + '  404  not found', 'err')]);
        res.push(out('GET https://' + site.host + key + '  ' + pg.status + '  ' + pg.type, pg.status >= 400 ? 'err' : 'out'));
        pg.body.forEach(function (l) { res.push(out('  ' + l)); });
        if (pg.status < 400) { var ad = linksOf(key); res.push(out(ad.n ? ad.n + ' new link' + (ad.n === 1 ? '' : 's') + ' added to the map' : 'no new links', 'note')); }
        return res;
      }
      if (c === 'info' || c === 'sources') {
        return res.concat([out('robots.txt   ' + stats.robots + ' paths'), out('sitemaps     ' + stats.sitemaps + ' paths from ' + stats.files + ' file' + (stats.files === 1 ? '' : 's')), out('links        ' + stats.links + ' paths from the page you entered, plus any page you fetched with get'),
          out('Nothing was guessed: every entry came from one of those.', 'note')]);
      }
      return res.concat(out(c + ': no such command. Type help.', 'err'));
    }
    return { run: run, prompt: prompt, open: open, isOpen: function () { return opened; }, tree: function () { return root; }, stats: function () { return stats; } };
  }

  /* ---------------------------------------------------------------- shared lab helpers */
  window.__hc = { KIND: KIND, NONINTERNET: NONINTERNET, parseV4: parseV4, parseV6: parseV6, hostInfo: hostInfo, parseUrl: parseUrl, typedVerdict: typedVerdict, linkVerdict: linkVerdict,
    jsonPath: jsonPath, resolveRequest: resolveRequest, parseHeaders: parseHeaders, headerNotes: headerNotes, parseRobots: parseRobots, robotsDecision: robotsDecision, parseSitemap: parseSitemap, makeExplorer: makeExplorer };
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
