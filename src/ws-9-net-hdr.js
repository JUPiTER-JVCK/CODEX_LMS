/* hdrgrid: a packet header drawn the way the RFCs draw it, 32 bits to a row, from the bytes of a real frame.
   Three frames built byte by byte (chapters/samples.py): a TCP SYN, a DNS query over UDP and a ping. Pick a layer
   (Ethernet, IPv4, TCP, UDP or ICMP), click a field to see its bits, and make things happen to the packet: pass it
   through a router (TTL - 1 and a new checksum), flip a bit in transit, flip a flag, recompute the checksum. The
   checksum panel adds up the 16-bit words exactly as a receiver does. Used in How Networks Work, Packet Capture with tcpdump and
   Wireshark. Styles: src/formats.add.css (hg-*). Nothing here makes a network request. */
(function () {
  'use strict';
  if (!window.__core) return;
  var K = window.__core, $ = K.$, $$ = K.$$, esc = K.esc, h = K.h, W = window.__widgets = window.__widgets || {};

  function hx(n, w) { var s = (n >>> 0).toString(16); while (s.length < (w || 2)) s = '0' + s; return s; }
  function bits(u, o, bit, n) { var v = 0, i; for (i = 0; i < n; i++) { var p = bit + i; v = v * 2 + ((u[o + (p >> 3)] >> (7 - (p & 7))) & 1); } return v; }
  function setBits(u, o, bit, n, v) { for (var i = n - 1; i >= 0; i--, v = Math.floor(v / 2)) { var p = bit + i, m = 1 << (7 - (p & 7)); if (v & 1) u[o + (p >> 3)] |= m; else u[o + (p >> 3)] &= ~m; } }
  function ip4(u, o) { return u[o] + '.' + u[o + 1] + '.' + u[o + 2] + '.' + u[o + 3]; }
  function mac(u, o) { var s = [], i; for (i = 0; i < 6; i++) s.push(hx(u[o + i])); return s.join(':'); }
  function words(u, o, n) { var w = [], i; for (i = 0; i < n; i += 2) w.push((u[o + i] << 8) | (i + 1 < n ? u[o + i + 1] : 0)); return w; }
  function fold(s) { while (s > 0xffff) s = (s & 0xffff) + Math.floor(s / 65536); return s; }
  var PROTO = { 1: 'ICMP', 6: 'TCP', 17: 'UDP' }, ICMPT = { 0: 'echo reply', 3: 'destination unreachable', 8: 'echo request', 11: 'time exceeded' };
  var PORTS = { 53: 'DNS', 80: 'HTTP', 443: 'HTTPS', 22: 'SSH' };

  // field: [name, short, bit offset, bit length, format, note]
  function layers(u) {
    var L = {}, et = (u[12] << 8) | u[13];
    L.eth = { name: 'Ethernet', o: 0, n: 14, fields: [
      ['Destination MAC', 'dst MAC', 0, 48, function () { return mac(u, 0); }, 'The next hop on this link: your router, not the web server. Ethernet only ever crosses one link.'],
      ['Source MAC', 'src MAC', 48, 48, function () { return mac(u, 6); }, 'This Mac\'s network card. a4:83:e7 is an Apple prefix (OUI).'],
      ['EtherType', 'type', 96, 16, function (v) { return '0x' + hx(v, 4) + (v === 0x800 ? ' IPv4' : v === 0x86dd ? ' IPv6' : v === 0x806 ? ' ARP' : ''); }, 'Which protocol is inside. The Ethernet header has no length and no checksum of its own here: the card adds a CRC (the FCS) after the data, and capture tools never show it.']] };
    if (et !== 0x800) return L;
    var o = 14, ihl = (u[o] & 15) * 4, proto = u[o + 9];
    L.ipv4 = { name: 'IPv4', o: o, n: ihl, proto: proto, fields: [
      ['Version', 'ver', 0, 4, null, 'Always 4 here. IPv6 has a different header, with a 6 in these bits.'],
      ['Internet Header Length', 'IHL', 4, 4, function (v) { return v + ' = ' + v * 4 + ' B'; }, 'In 4-byte words: 5 means 20 bytes, the usual size without options.'],
      ['DSCP', 'DSCP', 8, 6, null, 'Differentiated services: a priority class. Home networks ignore it.'],
      ['ECN', 'ECN', 14, 2, null, 'Explicit congestion notification: a router can mark a packet instead of dropping it.'],
      ['Total Length', 'total length', 16, 16, function (v) { return v + ' B'; }, 'Header plus everything after it, in bytes: at most 65,535, in practice the 1500-byte MTU.'],
      ['Identification', 'identification', 32, 16, function (v) { return '0x' + hx(v, 4); }, 'Labels the pieces of one packet if it has to be fragmented, so the receiver can put them back together.'],
      ['Reserved flag', '0', 48, 1, null, 'Must be zero. (RFC 3514 jokingly made it the "evil bit".)'],
      ['Don\'t Fragment', 'DF', 49, 1, null, 'Set: a router may not split this packet; if it is too big, the router drops it and says so in an ICMP message. Path MTU discovery depends on it.'],
      ['More Fragments', 'MF', 50, 1, null, 'Set on every fragment but the last.'],
      ['Fragment Offset', 'fragment offset', 51, 13, function (v) { return v * 8 + ' B'; }, 'Where this fragment\'s data goes, in units of 8 bytes.'],
      ['Time To Live', 'TTL', 64, 8, null, 'Every router subtracts 1, and drops the packet at 0 (sending back ICMP "time exceeded"). It stops a packet from looping forever, and traceroute uses it to find each router on the way.'],
      ['Protocol', 'protocol', 72, 8, function (v) { return v + ' ' + (PROTO[v] || ''); }, 'What is inside: 1 ICMP, 6 TCP, 17 UDP. Like EtherType, one layer down.'],
      ['Header Checksum', 'header checksum', 80, 16, function (v) { return '0x' + hx(v, 4); }, 'Covers the header only. Every router changes the TTL, so every router recomputes it.'],
      ['Source Address', 'source address', 96, 32, function () { return ip4(u, o + 12); }, 'This Mac\'s private address. A NAT router rewrites it on the way out, and fixes the checksum.'],
      ['Destination Address', 'destination address', 128, 32, function () { return ip4(u, o + 16); }, 'Where the packet is going. Unlike the MAC addresses, it stays the same all the way.']] };
    var t = o + ihl;
    if (proto === 6) {
      var off = (u[t + 12] >> 4) * 4, tf = [
        ['Source Port', 'source port', 0, 16, null, 'A temporary port the operating system picked for this connection (49152 and up).'],
        ['Destination Port', 'destination port', 16, 16, function (v) { return v + (PORTS[v] ? ' ' + PORTS[v] : ''); }, 'The service: 443 is HTTPS.'],
        ['Sequence Number', 'sequence number', 32, 32, null, 'A SYN carries a random starting number, the ISN. Every byte sent later is numbered from here.'],
        ['Acknowledgment Number', 'acknowledgment number', 64, 32, null, 'The next byte expected from the other side. Zero here: there is nothing to acknowledge yet.'],
        ['Data Offset', 'offset', 96, 4, function (v) { return v + ' = ' + v * 4 + ' B'; }, 'The TCP header length in 4-byte words: 20 bytes plus options.'],
        ['Reserved', 'rsvd', 100, 4, null, 'Unused.']];
      'CWR ECE URG ACK PSH RST SYN FIN'.split(' ').forEach(function (f, i) { tf.push([f + ' flag', f[0], 104 + i, 1, null, { SYN: 'Synchronise: "I want to open a connection". The first packet of every TCP connection has only this flag.', ACK: 'The acknowledgment number is valid: set on every packet after the first.', FIN: 'Finished sending.', RST: 'Reset: abort the connection, or "nothing is listening on that port".', PSH: 'Push: hand the data to the application now.', URG: 'Urgent pointer is valid (almost never used).', ECE: 'ECN echo.', CWR: 'Congestion window reduced.' }[f]]); });
      tf.push(['Window', 'window', 112, 16, null, 'How many bytes this side can receive before the other must wait. Multiplied by 2^(window scale) once the handshake agrees on it.'],
        ['Checksum', 'checksum', 128, 16, function (v) { return '0x' + hx(v, 4); }, 'Covers the TCP header, the data, and a "pseudo-header" taken from IP: both addresses, the protocol and the length. So a packet delivered to the wrong address fails it.'],
        ['Urgent Pointer', 'urgent pointer', 144, 16, null, 'Only meaningful with URG.']);
      if (off > 20) tf.push(['Options', 'options', 160, (off - 20) * 8, function () { return tcpOpts(u.subarray(t + 20, t + off)); }, 'Negotiated in the SYN: maximum segment size, window scale, timestamps, selective acknowledgment.']);
      L.tcp = { name: 'TCP', o: t, n: off, fields: tf, csum: 128 };
    } else if (proto === 17) {
      L.udp = { name: 'UDP', o: t, n: 8, fields: [
        ['Source Port', 'source port', 0, 16, null, 'A temporary port chosen for this query.'], ['Destination Port', 'destination port', 16, 16, function (v) { return v + (PORTS[v] ? ' ' + PORTS[v] : ''); }, '53: DNS.'],
        ['Length', 'length', 32, 16, function (v) { return v + ' B'; }, 'Header (8 bytes) plus data. That is all of UDP\'s header: no sequence numbers, no handshake, no retransmission.'],
        ['Checksum', 'checksum', 48, 16, function (v) { return '0x' + hx(v, 4); }, 'Same pseudo-header rule as TCP. Optional in IPv4 (0 means "not computed"), required in IPv6.']], csum: 48 };
    } else if (proto === 1) {
      L.icmp = { name: 'ICMP', o: t, n: 8, fields: [
        ['Type', 'type', 0, 8, function (v) { return v + ' ' + (ICMPT[v] || ''); }, '8 echo request (ping), 0 echo reply, 11 time exceeded (traceroute), 3 destination unreachable.'],
        ['Code', 'code', 8, 8, null, 'Detail within the type: for type 3, code 3 is "port unreachable".'],
        ['Checksum', 'checksum', 16, 16, function (v) { return '0x' + hx(v, 4); }, 'Covers the ICMP header and data; no pseudo-header.'],
        ['Identifier', 'identifier', 32, 16, function (v) { return '0x' + hx(v, 4); }, 'Lets ping match replies to the process that sent them.'],
        ['Sequence Number', 'sequence number', 48, 16, null, 'icmp_seq in ping\'s output: 0, 1, 2 ...']], csum: 16 };
    }
    var top = L.tcp || L.udp || L.icmp, pay = top ? top.o + top.n : u.length;
    if (pay < u.length) L.payload = { o: pay, n: u.length - pay };
    return L;
  }
  function tcpOpts(o) {
    var out = [], i = 0;
    while (i < o.length) { var k = o[i]; if (k === 0) { out.push('end'); break; } if (k === 1) { out.push('NOP'); i++; continue; } var l = o[i + 1] || 2; out.push(k === 2 ? 'MSS ' + ((o[i + 2] << 8) | o[i + 3]) : k === 3 ? 'window scale ' + o[i + 2] : k === 4 ? 'SACK permitted' : k === 8 ? 'timestamps' : 'option ' + k); i += l; }
    return out.join(', ');
  }
  function payloadText(u, L) {
    var p = L.payload; if (!p) return '';
    if (L.udp && ((u[L.udp.o + 2] << 8) | u[L.udp.o + 3]) === 53) { var q = p.o + 12, name = [], n; while ((n = u[q])) { name.push(String.fromCharCode.apply(null, u.subarray(q + 1, q + 1 + n))); q += n + 1; } return 'a DNS question: ' + name.join('.') + ', type A'; }
    if (L.icmp) return p.n + ' bytes: a timestamp, then counting bytes (08 09 0a ...), sent back unchanged in the reply';
    return p.n + ' bytes of data';
  }

  W.hdrgrid = function (args) {
    var PK = args.packets || [], cur = args.pick || (PK[0] && PK[0].id), lay = args.layer || 'ipv4', sel = -1, u, orig, L, msg = '';
    var r = h('div', { class: 'wg fm hg' });
    r.innerHTML = '<h4>' + esc(args.title || 'A packet, 32 bits to a row') + '</h4><p class="sub">' + (args.sub || 'This is how every RFC draws a header: bit 0 on the left, 32 bits per row, each field as wide as its bits. The bytes are a real frame as it leaves a Mac. Click a field; then send the packet through a router, or damage it, and watch the checksum.') + '</p>';
    var b = h('div', { html: '<div class="fm-chips" data-role="pk"></div><div class="fm-chips" data-role="lay"></div><div class="hg-grid" data-grid></div>' +
      '<div class="fm-two hg-low"><div><div class="hg-frame" data-frame></div><div class="fm-det" data-det aria-live="polite"></div></div><div><div class="fm-chips" data-act></div><div class="hg-sum" data-sum aria-live="polite"></div></div></div>' });
    r.appendChild(b);
    function load() { var p = PK.filter(function (x) { return x.id === cur; })[0]; orig = new Uint8Array(p.hex.match(/../g).map(function (x) { return parseInt(x, 16); })); u = new Uint8Array(orig); msg = ''; }
    function chipsHTML(items, c, attr) { return items.map(function (it) { return '<button type="button" class="chip' + (it[0] === c ? ' on' : '') + '" ' + attr + '="' + it[0] + '" aria-pressed="' + (it[0] === c) + '">' + esc(it[1]) + '</button>'; }).join(''); }
    function draw() {
      L = layers(u);
      if (!L[lay]) lay = 'ipv4';
      var keys = ['eth', 'ipv4', 'tcp', 'udp', 'icmp'].filter(function (k) { return L[k]; });
      $('[data-role=pk]', b).innerHTML = chipsHTML(PK.map(function (p) { return [p.id, p.label]; }), cur, 'data-pk');
      $('[data-role=lay]', b).innerHTML = keys.map(function (k) { return '<button type="button" class="chip hg-l-' + k + (k === lay ? ' on' : '') + '" data-lay="' + k + '" aria-pressed="' + (k === lay) + '">' + L[k].name + ' <span class="fm-dim">' + L[k].n + ' B</span></button>'; }).join('');
      grid(); frame(); detail(); actions(); sum();
    }
    function grid() {
      var Y = L[lay], rows = [], hd = '<div class="hg-row hg-bits" aria-hidden="true">', i;
      for (i = 0; i < 32; i++) hd += '<span style="grid-column:' + (i + 1) + '">' + '<b>' + (i % 10 === 0 ? i / 10 : '&nbsp;') + '</b>' + (i % 10) + '</span>';
      rows.push(hd + '</div>');
      var cells = [];
      Y.fields.forEach(function (f, k) {
        var start = f[2], len = f[3], v = len <= 32 ? bits(u, Y.o, start, len) : null, val = f[4] ? f[4](v) : String(v);
        if (f[0] === 'Options') { cells.push({ r: Math.floor(start / 32), c: 0, span: 32, k: k, lab: 'options, ' + len / 8 + ' bytes (' + len / 32 + ' rows)', val: val }); return; }
        var p = start, first = true;
        while (p < start + len) { var row = Math.floor(p / 32), c = p % 32, span = Math.min(32 - c, start + len - p); cells.push({ r: row, c: c, span: span, k: k, lab: f[1], val: first ? val : '', cont: !first, one: len === 1, on: len === 1 && v }); p += span; first = false; }
      });
      var nrows = Math.ceil(Y.n * 8 / 32);
      for (i = 0; i < nrows; i++) {
        var rc = cells.filter(function (c) { return c.r === i; });
        if (!rc.length) continue;
        rows.push('<div class="hg-row">' + rc.map(function (c) {
          return '<button type="button" class="hg-f hg-l-' + lay + (c.k === sel ? ' sel' : '') + (c.one ? ' one' + (c.on ? ' set' : '') : '') + (c.cont ? ' cont' : '') + '" data-k="' + c.k + '" style="grid-column:' + (c.c + 1) + ' / span ' + c.span + '" title="' + esc(Y.fields[c.k][0]) + '">' + (c.one ? '<b>' + esc(c.lab) + '</b>' : '<b>' + esc(c.lab) + '</b>' + (c.val ? '<i>' + esc(c.val) + '</i>' : c.cont ? '<i>…</i>' : '')) + '</button>';
        }).join('') + '</div>');
      }
      $('[data-grid]', b).innerHTML = '<div class="hg-cap">' + esc(Y.name) + ' header, bytes ' + Y.o + ' to ' + (Y.o + Y.n - 1) + ' of the frame</div>' + rows.join('') + (lay !== 'eth' && L.payload && (lay === 'tcp' || lay === 'udp' || lay === 'icmp') ? '<div class="hg-row"><span class="hg-f hg-pay" style="grid-column:1 / span 32"><b>data</b><i>' + esc(payloadText(u, L)) + '</i></span></div>' : '');
    }
    function frame() {
      var cls = new Array(u.length), sb = sel >= 0 ? L[lay].fields[sel] : null, i;
      ['eth', 'ipv4', 'tcp', 'udp', 'icmp'].forEach(function (k) { if (L[k]) for (i = L[k].o; i < L[k].o + L[k].n; i++) cls[i] = k; });
      if (L.payload) for (i = L.payload.o; i < u.length; i++) cls[i] = 'pay';
      var lo = sb ? L[lay].o + (sb[2] >> 3) : -1, hi = sb ? L[lay].o + ((sb[2] + sb[3] - 1) >> 3) : -2, s = '';
      for (i = 0; i < u.length; i++) s += (i && i % 16 === 0 ? '<br>' : '') + '<i class="hg-l-' + cls[i] + (i >= lo && i <= hi ? ' sel' : '') + (u[i] !== orig[i] ? ' chg' : '') + '">' + hx(u[i]) + '</i>';
      $('[data-frame]', b).innerHTML = '<div class="hg-cap">the whole frame, ' + u.length + ' bytes: <span class="hg-l-eth">Ethernet</span> <span class="hg-l-ipv4">IPv4</span> ' + (L.tcp ? '<span class="hg-l-tcp">TCP</span>' : L.udp ? '<span class="hg-l-udp">UDP</span>' : '<span class="hg-l-icmp">ICMP</span>') + ' <span class="hg-l-pay">data</span></div><code class="hg-hex">' + s + '</code>';
    }
    function detail() {
      var d = $('[data-det]', b), Y = L[lay];
      if (sel < 0) { d.innerHTML = '<p class="fm-dim">Click a field in the grid.</p>'; return; }
      var f = Y.fields[sel], v = f[3] <= 32 ? bits(u, Y.o, f[2], f[3]) : null, bs = '', i;
      if (f[3] <= 32) for (i = 0; i < f[3]; i++) bs += bits(u, Y.o, f[2] + i, 1);
      d.innerHTML = '<div class="fm-fname">' + esc(f[0]) + '</div><table class="fm-kv"><tr><th>where</th><td>bits ' + f[2] + (f[3] > 1 ? ' to ' + (f[2] + f[3] - 1) : '') + ' of the ' + Y.name + ' header (' + f[3] + ' bit' + (f[3] > 1 ? 's' : '') + ')</td></tr>' +
        (bs ? '<tr><th>bits</th><td><code class="hg-b">' + bs.replace(/(.{8})(?=.)/g, '$1 ') + '</code></td></tr>' : '') + '<tr><th>means</th><td>' + esc(f[4] ? f[4](v) : String(v)) + '</td></tr></table><p class="fm-note">' + K.inl(f[5] || '') + '</p>' +
        (f[3] === 1 ? '<button type="button" class="chip" data-flip>flip this bit</button>' : '');
    }
    function actions() {
      var a = [['reset', 'reset']];
      if (lay === 'ipv4') a = [['hop', 'through a router: TTL - 1'], ['dmg', 'flip a random bit in transit'], ['fix', 'recompute the checksum'], ['reset', 'reset']];
      else if (lay !== 'eth') a = [['dmg', 'flip a random bit in transit'], ['fix', 'recompute the checksum'], ['reset', 'reset']];
      $('[data-act]', b).innerHTML = a.map(function (x) { return '<button type="button" class="chip" data-a="' + x[0] + '">' + esc(x[1]) + '</button>'; }).join('');
    }
    function csumOf(k) {   // the words the receiver adds up, and where the checksum field is
      var Y = L[k], ip = L.ipv4, list = [], end;
      if (k === 'ipv4') { list = words(u, Y.o, Y.n).map(function (w, i) { return { w: w, lab: i === 5 ? 'checksum' : 'header word ' + (i + 1) }; }); return { list: list, at: Y.o + 10 }; }
      end = u.length;
      if (k === 'tcp' || k === 'udp') {
        var len = end - Y.o;
        list.push({ w: (u[ip.o + 12] << 8) | u[ip.o + 13], lab: 'pseudo: source address', ps: 1 }, { w: (u[ip.o + 14] << 8) | u[ip.o + 15], lab: 'pseudo: source address', ps: 1 }, { w: (u[ip.o + 16] << 8) | u[ip.o + 17], lab: 'pseudo: destination', ps: 1 }, { w: (u[ip.o + 18] << 8) | u[ip.o + 19], lab: 'pseudo: destination', ps: 1 }, { w: ip.proto, lab: 'pseudo: zero, protocol', ps: 1 }, { w: len, lab: 'pseudo: length', ps: 1 });
      }
      words(u, Y.o, end - Y.o).forEach(function (w, i) { list.push({ w: w, lab: Y.o + 2 * i === Y.o + Y.csum / 8 ? 'checksum' : i < Y.n / 2 ? 'header word ' + (i + 1) : 'data word ' + (i + 1 - Y.n / 2) }); });
      return { list: list, at: Y.o + Y.csum / 8 };
    }
    function verify(k) { var c = csumOf(k), s = 0; c.list.forEach(function (x) { s += x.w; }); return fold(s) === 0xffff; }
    function recompute(k) { var c = csumOf(k), s = 0; u[c.at] = 0; u[c.at + 1] = 0; csumOf(k).list.forEach(function (x) { s += x.w; }); var v = ~fold(s) & 0xffff; u[c.at] = v >> 8; u[c.at + 1] = v & 255; }
    function flipAllowed(at, bit) {
      if (lay !== 'ipv4' || !L.ipv4 || at !== L.ipv4.o) return true;
      return ((u[at] ^ (1 << bit)) & 15) >= 5;
    }
    r.hdrAllowedFlips = function () {
      var Y = L[lay], out = [], at, bit;
      if (!Y || lay === 'eth') return out;
      for (at = 0; at < Y.n; at++) for (bit = 0; bit < 8; bit++) if (flipAllowed(Y.o + at, bit)) out.push([at, bit]);
      return out;
    };
    r.hdrFlip = function (at, bit) {
      var Y = L[lay];
      if (!Y || !flipAllowed(Y.o + at, bit)) return false;
      u[Y.o + at] ^= 1 << bit;
      msg = 'Bit ' + bit + ' of byte ' + (Y.o + at) + ' flipped, as if by electrical noise.';
      draw();
      return true;
    };
    function sum() {
      var el = $('[data-sum]', b), k = lay;
      if (k === 'eth') { el.innerHTML = '<p class="fm-note">Ethernet\'s check is the 4-byte FCS after the data, a CRC-32 the network card computes and checks in hardware. Capture tools receive frames after it has been checked and removed.</p>' + (msg ? '<p class="hg-msg">' + msg + '</p>' : ''); return; }
      var c = csumOf(k), s = 0, rows = c.list.map(function (x) { s += x.w; return '<tr class="' + (x.ps ? 'ps' : '') + (x.lab === 'checksum' ? ' ck' : '') + '"><td><code>' + hx(x.w, 4) + '</code></td><td>' + esc(x.lab) + '</td></tr>'; });
      var ok = fold(s) === 0xffff, n = rows.length, shown = n > 14 ? rows.slice(0, 11).concat(['<tr><td colspan="2" class="fm-dim">… ' + (n - 13) + ' more words …</td></tr>']).concat(rows.slice(n - 2)) : rows;
      el.innerHTML = '<div class="hg-cap">The receiver\'s check: add up ' + n + ' 16-bit words' + (k === 'tcp' || k === 'udp' ? ', starting with the pseudo-header' : '') + '</div><div class="tw"><table class="hg-words"><tbody>' + shown.join('') + '</tbody></table></div>' +
        '<p class="hg-res ' + (ok ? 'ok' : 'bad') + '">sum <code>0x' + hx(s, 5) + '</code>, carries folded back in: <code>0x' + hx(fold(s), 4) + '</code> ' + (ok ? '= FFFF: the packet is intact.' : '≠ FFFF: <b>' + (k === 'ipv4' ? 'a router or the receiver drops this packet, silently' : k === 'tcp' ? 'the receiver drops it; TCP notices the gap and the sender retransmits' : 'the receiver drops it') + '</b>.') + '</p>' +
        '<p class="fm-note">The sender writes the one\'s complement of the sum into the checksum field, so the total always comes to FFFF. It catches any single flipped bit, but not two words swapped.</p>' + (msg ? '<p class="hg-msg">' + msg + '</p>' : '');
    }
    b.addEventListener('click', function (e) {
      var t;
      if ((t = e.target.closest('[data-pk]'))) { cur = t.getAttribute('data-pk'); sel = -1; load(); draw(); return; }
      if ((t = e.target.closest('[data-lay]'))) { lay = t.getAttribute('data-lay'); sel = -1; msg = ''; draw(); return; }
      if ((t = e.target.closest('.hg-f[data-k]'))) { sel = +t.getAttribute('data-k'); grid(); frame(); detail(); return; }
      if (e.target.closest('[data-flip]')) { var f = L[lay].fields[sel]; setBits(u, L[lay].o, f[2], 1, 1 - bits(u, L[lay].o, f[2], 1)); msg = esc(f[0]) + ' flipped. The checksum no longer matches until it is recomputed: a router that changes a field must also fix the checksum.'; draw(); return; }
      if ((t = e.target.closest('[data-a]'))) {
        var a = t.getAttribute('data-a'), ip = L.ipv4;
        if (a === 'reset') { u = new Uint8Array(orig); msg = ''; }
        else if (a === 'hop') {
          if (u[ip.o + 8] === 0) msg = 'TTL is already 0: this packet was dropped at the last router.';
          else { u[ip.o + 8]--; recompute('ipv4'); msg = u[ip.o + 8] === 0 ? '<b>TTL reached 0.</b> The router drops the packet and sends an ICMP "time exceeded" message back to the source. traceroute sends packets with TTL 1, 2, 3 ... on purpose, to make each router on the path answer.' : 'A router decremented the TTL to ' + u[ip.o + 8] + ' and wrote a new header checksum. Only the header checksum changes: TCP\'s does not cover the TTL.'; }
        } else if (a === 'dmg') {
          var Y = L[lay], at = Y.o, bit = 0, tries = 0;
          do {
            at = Y.o + Math.floor(Math.random() * Y.n);
            bit = Math.floor(Math.random() * 8);
            tries++;
          } while (!flipAllowed(at, bit) && tries < 40);
          if (!flipAllowed(at, bit)) { at = Y.o + 1; bit = 0; }
          u[at] ^= 1 << bit;
          msg = 'Bit ' + bit + ' of byte ' + at + ' flipped, as if by electrical noise.';
        }
        else if (a === 'fix') { recompute(lay); msg = 'Checksum recomputed. (An attacker who changes a packet can do the same: a checksum catches accidents, not tampering. Catching tampering takes a MAC, as in TLS or IPsec.)'; }
        draw();
      }
    });
    load(); draw();
    if (args.select) { L[lay].fields.forEach(function (f, k) { if (f[0] === args.select) sel = k; }); grid(); frame(); detail(); }
    return r;
  };
})();
