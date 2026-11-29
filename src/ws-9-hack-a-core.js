/* Ethical Hacking course: the shared kit behind the pictures and models in src/ws-9-hack-*.js.
   window.__hk gives every widget the same small set of pieces:
     wrap / chips / row / verdict    the widget frame, chip rows and a coloured verdict box
     svg / node / link / badge / icon   a tiny SVG kit for network and flow pictures (icons are drawn here, no image files)
     seq                             the shared step-through sequence diagram (src/ws-9-seq.js), looked up when drawn
     entropy / ip4 / cidr            the same maths the chapters teach, so a picture and its exercise agree
   Colours come from CSS classes in src/hack.add.css, so every picture follows the light and dark themes.
   Everything drawn is a model of data the chapters give you: nothing here sends a packet or runs an attack. */
(function () {
  'use strict';
  if (!window.__core) return;
  var K = window.__core, esc = K.esc, h = K.h;
  var HK = window.__hk = window.__hk || {};
  var uid = 0;
  HK.uid = function (p) { return (p || 'hk') + (++uid); };

  /* ---------- frame and controls ---------- */
  HK.wrap = function (title, sub, cls) {
    var r = h('div', { class: 'wg hk ' + (cls || '') });
    r.innerHTML = '<h4>' + esc(title) + '</h4>' + (sub ? '<p class="sub">' + K.inl(sub) + '</p>' : '');
    return r;
  };
  // items: [[value, label]]; the chosen one gets aria-pressed. attr is the data-attribute the click handler reads.
  HK.chips = function (items, cur, attr) {
    return items.map(function (it) {
      return '<button type="button" class="chip' + (it[0] === cur ? ' on' : '') + '" ' + attr + '="' + esc(String(it[0])) + '" aria-pressed="' + (it[0] === cur ? 'true' : 'false') + '">' + esc(it[1]) + '</button>';
    }).join('');
  };
  HK.row = function (label, html) { return '<div class="hk-row"><span class="hk-lab">' + esc(label) + '</span>' + html + '</div>'; };
  HK.check = function (attr, key, label, on, hint) {
    return '<label class="hk-chk' + (on ? ' on' : '') + '"><input type="checkbox" ' + attr + '="' + esc(key) + '"' + (on ? ' checked' : '') + '> <span>' + esc(label) + '</span>' + (hint ? '<small>' + esc(hint) + '</small>' : '') + '</label>';
  };
  // cls: ok | bad | warn | mute ; text is HTML (already escaped or built with K.inl)
  HK.verdict = function (cls, head, text) { return '<div class="hk-v hk-v-' + cls + '"><b>' + esc(head) + '</b><span>' + text + '</span></div>'; };
  HK.seq = function (cfg) {
    var s = window.__netviz && window.__netviz.seq;
    return s ? s(cfg) : h('p', { class: 'hk-miss', text: 'The step-through diagram is not loaded.' });
  };
  HK.stop = function (host) { var old = host && host.firstChild; if (old && old.__stop) old.__stop(); };
  // follow an in-book link (a chapter or a chapter/section anchor)
  HK.go = function (hash) { location.hash = hash; };

  /* ---------- formatting ---------- */
  HK.num = function (n) { return Math.round(n).toLocaleString('en-US'); };
  HK.dur = function (s) {
    if (!isFinite(s)) return 'never';
    if (s < 1) return 'under a second';
    if (s < 90) return Math.round(s) + ' seconds';
    if (s < 5400) return Math.round(s / 60) + ' minutes';
    if (s < 172800) return (s / 3600).toFixed(1) + ' hours';
    if (s < 86400 * 365 * 2) return Math.round(s / 86400) + ' days';
    if (s < 86400 * 365 * 1e6) return HK.num(s / (86400 * 365)) + ' years';
    return 'longer than the age of the Internet';
  };

  /* ---------- the maths the chapters teach ---------- */
  HK.entropy = function (s) {            // Shannon entropy in bits per character, as in the OSINT chapter
    if (!s) return 0;
    var c = {}, i, n = s.length, e = 0;
    for (i = 0; i < n; i++) c[s[i]] = (c[s[i]] || 0) + 1;
    Object.keys(c).forEach(function (k) { var p = c[k] / n; e -= p * Math.log(p) / Math.LN2; });
    return e;
  };
  HK.ip4 = function (s) {                // dotted quad (or a plain integer) to a 32-bit number; null when it is neither
    s = String(s).trim();
    if (/^\d+$/.test(s)) { var n = +s; return n >= 0 && n <= 4294967295 ? n : null; }
    var m = /^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$/.exec(s);
    if (!m) return null;
    var o = m.slice(1).map(Number);
    if (o.some(function (x) { return x > 255; })) return null;
    return ((o[0] * 256 + o[1]) * 256 + o[2]) * 256 + o[3];
  };
  HK.ip4s = function (n) { return [n >>> 24, (n >>> 16) & 255, (n >>> 8) & 255, n & 255].join('.'); };
  HK.cidr = function (c) {               // "192.0.2.0/24" to {lo, hi}; null when malformed
    var p = String(c).split('/'), a = HK.ip4(p[0]), b = p.length > 1 ? +p[1] : 32;
    if (a === null || !(b >= 0 && b <= 32)) return null;
    var size = Math.pow(2, 32 - b), lo = Math.floor(a / size) * size;
    return { lo: lo, hi: lo + size - 1, bits: b, text: c };
  };
  HK.inCidr = function (ip, c) { var r = typeof c === 'string' ? HK.cidr(c) : c; return !!r && ip >= r.lo && ip <= r.hi; };

  /* ---------- a small SVG kit ---------- */
  // Line icons on a 24 by 24 grid, drawn with strokes only so they take the theme's colours.
  var ICONS = {
    laptop: 'M4 6h16v10H4z M2 19h20', server: 'M4 4h16v6H4z M4 14h16v6H4z M7 7h.01 M7 17h.01',
    db: 'M4 6c0-3 16-3 16 0v12c0 3-16 3-16 0z M4 6c0 3 16 3 16 0 M4 12c0 3 16 3 16 0',
    router: 'M3 14h18v6H3z M7 17h.01 M11 17h.01 M8 14l-2-7 M16 14l2-7', cloud: 'M7 18h10a4 4 0 0 0 .5-8 6 6 0 0 0-11.5 1.5A3.3 3.3 0 0 0 7 18z',
    user: 'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8z M4 21c0-4 4-6 8-6s8 2 8 6', lock: 'M6 11h12v9H6z M8 11V8a4 4 0 0 1 8 0v3',
    bug: 'M9 7a3 3 0 0 1 6 0 M8 9h8v7a4 4 0 0 1-8 0z M4 12h4 M16 12h4 M5 6l3 3 M19 6l-3 3 M5 20l3-4 M19 20l-3-4',
    phone: 'M8 3h8v18H8z M11 18h2', globe: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z M3 12h18 M12 3c4 4 4 14 0 18 M12 3c-4 4-4 14 0 18',
    key: 'M8 15a4 4 0 1 1 3.5-6H21v3h-2v2h-3v-2h-4.5A4 4 0 0 1 8 15z', shield: 'M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6z',
    box: 'M3 8l9-5 9 5v8l-9 5-9-5z M3 8l9 5 9-5 M12 13v8', file: 'M6 3h9l4 4v14H6z M14 3v5h5 M9 13h6 M9 17h6',
    mail: 'M3 6h18v12H3z M3 7l9 6 9-6', usb: 'M9 3h6v6H9z M12 9v6 M8 15h8v6H8z', eye: 'M2 12c3-6 17-6 20 0-3 6-17 6-20 0z M12 9.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5z',
    search: 'M10 4a6 6 0 1 0 0 12 6 6 0 0 0 0-12z M15 15l6 6', gavel: 'M13 4l7 7-3 3-7-7z M11 9l-8 8 4 4 8-8 M3 21h10',
    stairs: 'M3 20h5v-5h5v-5h5V5h3', report: 'M5 3h14v18H5z M8 8h8 M8 12h8 M8 16h5', gear: 'M12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6z M12 3v3 M12 18v3 M3 12h3 M18 12h3 M5.6 5.6l2.1 2.1 M16.3 16.3l2.1 2.1 M5.6 18.4l2.1-2.1 M16.3 7.7l2.1-2.1',
    disk: 'M4 5h16v14H4z M7 15h10 M17 8h.01', tree: 'M12 3v6 M6 9h12 M6 9v6 M18 9v6 M3 15h6v5H3z M15 15h6v5h-6z', pin: 'M12 21s-6-6-6-11a6 6 0 0 1 12 0c0 5-6 11-6 11z M12 7.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5z',
    clock: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z M12 7v5l3 2', tag: 'M3 12l9-9h9v9l-9 9z M16 8h.01'
  };
  HK.icon = function (name, x, y, size) {
    var s = (size || 22) / 24;
    return '<g class="hk-ic" transform="translate(' + x + ' ' + y + ') scale(' + s + ')"><path d="' + (ICONS[name] || ICONS.box) + '"/></g>';
  };
  HK.hasIcon = function (name) { return !!ICONS[name]; };

  // <defs> with an arrowhead for every tone; id keeps two figures on one page from sharing markers
  HK.defs = function (id) {
    return '<defs>' + ['ok', 'bad', 'warn', 'acc', 'mute'].map(function (t) {
      return '<marker id="' + id + '-' + t + '" viewBox="0 0 10 10" refX="8" refY="5" markerUnits="userSpaceOnUse" markerWidth="11" markerHeight="11" orient="auto"><path d="M0 0L10 5L0 10z" class="hk-ah hk-ah-' + t + '"/></marker>';
    }).join('') + '</defs>';
  };
  // o: {w, h, body, label, min, id}; body is the markup from node/link/badge. Wide pictures scroll sideways on a phone instead of shrinking.
  HK.svg = function (o) {
    var id = o.id || HK.uid('hs');
    return '<div class="hk-scroll"><svg class="hk-svg" viewBox="0 0 ' + o.w + ' ' + o.h + '" role="img" aria-label="' + esc(o.label || 'Diagram') + '" style="min-width:' + (o.min || 560) + 'px">' + HK.defs(id) + o.body + '</svg></div>';
  };
  // a box with an icon, a label and an optional mono sub-label. (x, y) is the centre. tone: ok bad warn acc mute
  HK.node = function (n) {
    var ic = n.icon && ICONS[n.icon], need = (ic ? 46 : 20) + Math.max(String(n.label).length * 7.4, n.sub ? String(n.sub).length * 6.5 : 0);
    var w = Math.max(n.w || 120, need), hh = n.h || 46, x = n.x - w / 2, y = n.y - hh / 2;   // a box always grows to fit its words
    var tx = ic ? x + 38 : n.x, anchor = ic ? 'start' : 'middle';
    var ly = n.sub ? y + hh / 2 - 3 : y + hh / 2 + 4.5, sy = y + hh / 2 + 12;
    return '<g class="hk-n hk-t-' + (n.tone || 'mute') + (n.dim ? ' dim' : '') + (n.on ? ' on' : '') + (n.cls ? ' ' + n.cls : '') + '"' + (n.id ? ' data-id="' + esc(n.id) + '" tabindex="0" role="button" aria-label="' + esc(n.label + (n.sub ? ', ' + n.sub : '')) + '"' : '') + (n.tip ? '><title>' + esc(n.tip) + '</title>' : '>') +
      '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + hh + '" rx="10"/>' +
      (ic ? HK.icon(n.icon, x + 10, y + (hh - 22) / 2, 22) : '') +
      '<text class="hk-nl" x="' + tx + '" y="' + ly + '" text-anchor="' + anchor + '">' + esc(n.label) + '</text>' +
      (n.sub ? '<text class="hk-ns" x="' + tx + '" y="' + sy + '" text-anchor="' + anchor + '">' + esc(n.sub) + '</text>' : '') + '</g>';
  };
  // a line (or a path, when d is given) with an optional arrowhead, a travelling-dash "flow" and a label. tone: ok bad warn acc mute
  HK.link = function (l) {
    var tone = l.tone || 'mute', d = l.d || ('M' + l.x1 + ' ' + l.y1 + 'L' + l.x2 + ' ' + l.y2);
    var out = '<path d="' + d + '" class="hk-l hk-l-' + tone + (l.dash ? ' dash' : '') + (l.flow ? ' hk-flow' : '') + (l.thick ? ' thick' : '') + (l.dim ? ' dim' : '') + '"' + (l.arrow ? ' marker-end="url(#' + l.id + '-' + tone + ')"' : '') + '/>';
    if (l.label) out += '<text class="hk-ll hk-lt-' + tone + '" x="' + (l.lx !== undefined ? l.lx : (l.x1 + l.x2) / 2) + '" y="' + (l.ly !== undefined ? l.ly : (l.y1 + l.y2) / 2 - 7) + '" text-anchor="' + (l.anchor || 'middle') + '">' + esc(l.label) + '</text>';
    return out;
  };
  // a small pill of text; x, y is the centre
  HK.badge = function (x, y, text, tone, w) {
    var ww = w || (String(text).length * 6.6 + 16);
    return '<g class="hk-b hk-t-' + (tone || 'mute') + '"><rect x="' + (x - ww / 2) + '" y="' + (y - 10) + '" width="' + ww + '" height="20" rx="10"/><text x="' + x + '" y="' + (y + 4) + '" text-anchor="middle">' + esc(text) + '</text></g>';
  };
  // a red cross drawn over a blocked link
  HK.cross = function (x, y) {
    return '<g class="hk-x"><circle cx="' + x + '" cy="' + y + '" r="10"/><path d="M' + (x - 4) + ' ' + (y - 4) + 'L' + (x + 4) + ' ' + (y + 4) + 'M' + (x + 4) + ' ' + (y - 4) + 'L' + (x - 4) + ' ' + (y + 4) + '"/></g>';
  };
  HK.tick = function (x, y) {
    return '<g class="hk-ok"><circle cx="' + x + '" cy="' + y + '" r="10"/><path d="M' + (x - 4.5) + ' ' + y + 'L' + (x - 1) + ' ' + (y + 3.5) + 'L' + (x + 5) + ' ' + (y - 4) + '"/></g>';
  };
  // a node that can be clicked can also be used from the keyboard; the widget redraws, so focus is put back on the same node
  document.addEventListener('keydown', function (e) {
    if ((e.key !== 'Enter' && e.key !== ' ') || !e.target.matches || !e.target.matches('.hk-n[data-id]')) return;
    e.preventDefault();
    var root = e.target.closest('.hk'), id = e.target.getAttribute('data-id');
    e.target.dispatchEvent(new MouseEvent('click', { bubbles: true }));
    var n = root && root.querySelector('.hk-n[data-id="' + id.replace(/"/g, '\\"') + '"]'); if (n) n.focus();
  });
  // a plain caption inside an svg
  HK.text = function (x, y, text, cls, anchor) {
    return '<text class="' + (cls || 'hk-cap') + '" x="' + x + '" y="' + y + '" text-anchor="' + (anchor || 'middle') + '">' + esc(text) + '</text>';
  };
})();
