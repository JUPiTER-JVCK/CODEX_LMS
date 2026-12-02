/* Wireless chapters: the capture workbench. Packet list, layer and field tree, hex and bit views, questions, and the real .pcap to download.
   Arguments (built by chapters/wl.py from labs/wireless): id, title, desc, linktype, pcap (base64), packets [{t, label, summary, len, layers}], questions.
   A layer is [name, title, off, len, fields]; a field is [off, len, label, wiresharkField, encrypted]. Offsets are inside the frame. */
(function () {
  'use strict';
  if (!window.__core) return;
  var K = window.__core, $ = K.$, $$ = K.$$, esc = K.esc, h = K.h, W = window.__widgets = window.__widgets || {};

  function store(k, v) { try { if (v === undefined) return JSON.parse(localStorage.getItem('wcap:' + k) || 'null'); localStorage.setItem('wcap:' + k, JSON.stringify(v)); } catch (e) { return null; } }
  function unb64(s) { var b = atob(s), u = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }
  function b64(u8) { var s = ''; for (var i = 0; i < u8.length; i++) s += String.fromCharCode(u8[i]); return btoa(s); }
  function hx2(n) { return ('0' + n.toString(16)).slice(-2); }
  function hexOf(u, a, n) { var o = []; for (var i = a; i < a + n; i++) o.push(hx2(u[i])); return o.join(' '); }
  function bits8(n) { return ('0000000' + n.toString(2)).slice(-8); }

  // The classic pcap file: 24-byte header, then 16-byte record headers. Returns the frames.
  function frames(u) {
    var v = new DataView(u.buffer, u.byteOffset, u.length), o = 24, out = [];
    while (o + 16 <= u.length) { var n = v.getUint32(o + 8, true); out.push(u.subarray(o + 16, o + 16 + n)); o += 16 + n; }
    return out;
  }

  // Saving a file from the hosted page goes through the viewer's "downloads" capability; locally a plain link works (same approach as the packet lab).
  var DL = (window.claude && typeof window.claude.use === 'function') ? Promise.resolve(window.claude.use('downloads')).catch(function () { return null; }) : Promise.resolve(null);
  var CRC = (function () { var t = [], c, n, k; for (n = 0; n < 256; n++) { c = n; for (k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  function crc32(u) { var c = 0xFFFFFFFF; for (var i = 0; i < u.length; i++) c = CRC[(c ^ u[i]) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; }
  function zip(name, data) {
    var nm = new TextEncoder().encode(name), crc = crc32(data), n = data.length, lh = 30 + nm.length, ch = 46 + nm.length;
    var out = new Uint8Array(lh + n + ch + 22), v = new DataView(out.buffer), o = 0;
    function hdr(sig, central) {
      v.setUint32(o, sig, true); o += 4; if (central) { v.setUint16(o, 20, true); o += 2; }
      v.setUint16(o, 20, true); v.setUint16(o + 2, 0, true); v.setUint16(o + 4, 0, true); v.setUint16(o + 6, 0, true); v.setUint16(o + 8, 0x5D71, true);
      v.setUint32(o + 10, crc, true); v.setUint32(o + 14, n, true); v.setUint32(o + 18, n, true); v.setUint16(o + 22, nm.length, true); v.setUint16(o + 24, 0, true); o += 26;
      if (central) { v.setUint16(o, 0, true); v.setUint16(o + 2, 0, true); v.setUint16(o + 4, 0, true); v.setUint32(o + 6, 0, true); v.setUint32(o + 10, 0, true); o += 14; }
      out.set(nm, o); o += nm.length;
    }
    hdr(0x04034b50, false); out.set(data, o); o += n;
    var cd = o; hdr(0x02014b50, true);
    v.setUint32(o, 0x06054b50, true); v.setUint16(o + 8, 1, true); v.setUint16(o + 10, 1, true); v.setUint32(o + 12, ch, true); v.setUint32(o + 16, cd, true);
    return out;
  }
  function saveFile(name, bytes, mime) {
    DL.then(function (dl) {
      if (!dl) {
        var a = document.createElement('a');
        a.href = URL.createObjectURL(new Blob([bytes], { type: mime })); a.download = name; document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
        K.toast('If nothing downloaded, use Copy as base64 instead'); return;
      }
      // The hosted page may only offer certain file types, and .pcap is not one: wrap it in a zip.
      dl.save({ filename: name.replace(/\.pcap$/, '') + '.zip', data: new Blob([zip(name, bytes)]) }).then(function () { K.toast('Saved. Double-click the zip to get ' + name + ', then open it in Wireshark'); },
        function (e) { if (e && e.code !== 'declined') K.toast('Download not available here: use Copy as base64 instead'); });
    });
  }

  // Meaning of the selected bytes, for the "what is this" panel.
  function numbers(u, a, n) {
    if (n > 8) return '';
    var le = 0, be = 0, i;
    for (i = 0; i < n; i++) { le += u[a + i] * Math.pow(2, 8 * i); be = be * 256 + u[a + i]; }
    var o = n === 1 ? 'unsigned ' + le : 'big-endian ' + be + ', little-endian ' + le;
    return o;
  }

  W.wcap = function (args) {
    var r = h('div', { class: 'wg wc' }); r.style.setProperty('--dom', 'var(--c-net)');
    var u = unb64(args.pcap), fr = frames(u), pk = args.packets, sel = 0, hl = null, mode = 'hex', done = store('done:' + args.id) || {};
    var name = args.id + '.pcap';
    r.innerHTML = '<h4>Capture workbench</h4><p class="sub"><b>' + esc(args.title) + '</b>. ' + esc(args.desc) + '</p>' +
      '<div class="wc-tools"><button class="chip" id="dl">Download .pcap</button><button class="chip" id="cp">Copy as base64</button><button class="chip" id="cph">Copy packet as hex</button><span class="wc-sp"></span>' +
      '<button class="chip on" data-m="hex">Hex</button><button class="chip" data-m="bin">Bits</button></div>' +
      '<div class="wc-list" id="list" role="listbox" aria-label="Packets"></div>' +
      '<div class="wc-cols"><div class="wc-tree" id="tree" aria-label="Fields of the selected packet"></div><div><div class="wc-hex" id="hex" aria-label="Bytes of the selected packet"></div><div class="wc-info" id="info" aria-live="polite"></div></div></div>' +
      '<div class="wc-q" id="qs"></div>';
    var $l = $('#list', r), $t = $('#tree', r), $h = $('#hex', r), $i = $('#info', r), $q = $('#qs', r);

    function list() {
      var o = '';
      pk.forEach(function (p, i) {
        o += '<button role="option" class="wc-row' + (i === sel ? ' sel' : '') + '" data-n="' + i + '" aria-selected="' + (i === sel) + '"><span class="wc-n">' + (i + 1) + '</span><span class="wc-t">' + (p.t - pk[0].t).toFixed(3) + '</span><span class="wc-l">' + p.len + '</span><span class="wc-s"><b>' + esc(p.label) + '</b> ' + esc(p.summary) + '</span></button>';
      });
      $l.innerHTML = o;
    }
    // which layer a byte belongs to, so the hex view can colour it
    function layerOf(p, k) { for (var i = 0; i < p.layers.length; i++) { var L = p.layers[i]; if (k >= L[2] && k < L[2] + L[3]) return i; } return 0; }
    function tree() {
      var p = pk[sel], o = '';
      p.layers.forEach(function (L, i) {
        o += '<details open class="wc-L c' + (i % 6) + '"><summary>' + esc(L[1]) + ' <span class="wc-b">' + L[3] + ' bytes</span></summary>';
        L[4].forEach(function (f) {
          var on = hl && hl[0] === f[0];
          o += '<button class="wc-f' + (on ? ' on' : '') + (f[4] ? ' enc' : '') + '" data-o="' + f[0] + '" data-n="' + f[1] + '"><span class="wc-fo">' + f[0] + '+' + f[1] + '</span> ' + esc(f[2]) + (f[3] ? ' <code>' + esc(f[3]) + '</code>' : '') + '</button>';
        });
        o += '</details>';
      });
      $t.innerHTML = o;
    }
    function dump() {
      var p = pk[sel], b = fr[sel], o = '', a = hl ? hl[0] : -1, z = hl ? hl[0] + hl[1] : -1, per = mode === 'hex' ? 16 : 4;
      for (var i = 0; i < b.length; i += per) {
        o += '<span class="wc-o">' + ('000' + i.toString(16)).slice(-4) + '</span> ';
        var asc = '';
        for (var j = 0; j < per; j++) {
          var k = i + j;
          if (k < b.length) {
            var cls = 'c' + (layerOf(p, k) % 6) + (k >= a && k < z ? ' on' : ''), t = mode === 'hex' ? hx2(b[k]) : bits8(b[k]);
            o += '<span class="wc-by ' + cls + '" data-k="' + k + '">' + t + '</span>' + (mode === 'hex' && j === 7 ? '  ' : ' ');
            asc += '<span class="' + cls + '">' + esc(b[k] >= 32 && b[k] < 127 ? String.fromCharCode(b[k]) : '.') + '</span>';
          } else o += (mode === 'hex' ? '   ' : '         ') + (mode === 'hex' && j === 7 ? ' ' : '');
        }
        o += ' ' + asc + '\n';
      }
      $h.innerHTML = o;
    }
    function info() {
      if (!hl) { $i.innerHTML = '<p class="wc-hint">Click a field on the left, or a byte above, to see what it is, its bits and its numbers.</p>'; return; }
      var b = fr[sel], a = hl[0], n = hl[1], f = null, p = pk[sel];
      p.layers.forEach(function (L) { L[4].forEach(function (x) { if (x[0] === a && x[1] === n) f = x; }); });
      var bt = '';
      if (n <= 4) { for (var i = 0; i < n; i++) { var s = bits8(b[a + i]); bt += '<span class="wc-bytebits">'; for (var k = 0; k < 8; k++) bt += '<span class="wc-bit"><i>' + (7 - k) + '</i>' + s[k] + '</span>'; bt += '</span>'; } }
      var asc = ''; for (var m = a; m < a + n && m < a + 64; m++) asc += b[m] >= 32 && b[m] < 127 ? String.fromCharCode(b[m]) : '.';
      $i.innerHTML = '<div class="wc-sel"><b>' + (f ? esc(f[2]) : 'Selected bytes') + '</b><br>offset ' + a + ', ' + n + ' byte' + (n === 1 ? '' : 's') + (f && f[3] ? ' &middot; Wireshark field <code>' + esc(f[3]) + '</code>' : '') + (f && f[4] ? ' &middot; <b>encrypted</b>: random-looking on purpose' : '') +
        '<br><code>' + esc(n <= 24 ? hexOf(b, a, n) : hexOf(b, a, 24) + ' ...') + '</code>' + (numbers(b, a, n) ? '<br>' + esc(numbers(b, a, n)) : '') + '<br>text <code>' + esc(asc) + '</code>' + (bt ? '<div class="wc-bits">' + bt + '</div>' : '') + '</div>';
    }
    function show() { list(); tree(); dump(); info(); }

    function questions() {
      var o = '';
      (args.questions || []).forEach(function (q, i) {
        var d = done[i];
        o += '<div class="wc-qi' + (d ? ' ok' : '') + '"><div class="wc-qt">' + (i + 1) + '. ' + esc(q.q) + '</div><div class="wc-qa"><input type="text" data-q="' + i + '" placeholder="your answer" autocomplete="off" spellcheck="false" aria-label="Answer to question ' + (i + 1) + '"' + (d ? ' value="' + esc(d) + '"' : '') + '>' +
          '<button class="chip" data-c="' + i + '">Check</button>' + (q.hint ? '<button class="chip" data-hint="' + i + '">Hint</button>' : '') + '</div><div class="wc-qm" data-m="' + i + '">' + (d ? 'Correct.' : '') + '</div></div>';
      });
      $q.innerHTML = o ? '<h5>Questions about this capture</h5>' + o : '';
    }
    function norm(s) { return String(s).toLowerCase().replace(/[\s:,_-]+/g, ' ').trim(); }
    function check(i) {
      var q = args.questions[i], inp = $('[data-q="' + i + '"]', r), m = $('[data-m="' + i + '"]', r), v = norm(inp.value);
      var ok = q.ok.some(function (x) { return q.contains ? v.indexOf(norm(x)) >= 0 : v === norm(x); });
      if (ok) { done[i] = inp.value; store('done:' + args.id, done); m.textContent = 'Correct.'; m.className = 'wc-qm good'; inp.closest('.wc-qi').classList.add('ok'); }
      else { m.textContent = v ? 'Not yet. Look again at the fields, or use the hint.' : 'Type an answer first.'; m.className = 'wc-qm bad'; }
    }

    r.addEventListener('click', function (e) {
      var t = e.target.closest('button,.wc-by'); if (!t) return;
      if (t.classList.contains('wc-row')) { sel = +t.getAttribute('data-n'); hl = null; show(); t.focus(); return; }
      if (t.classList.contains('wc-f')) { hl = [+t.getAttribute('data-o'), +t.getAttribute('data-n')]; tree(); dump(); info(); return; }
      if (t.classList.contains('wc-by')) {
        var k = +t.getAttribute('data-k'), best = null;
        pk[sel].layers.forEach(function (L) { L[4].forEach(function (f) { if (k >= f[0] && k < f[0] + f[1]) best = f; }); });
        hl = best ? [best[0], best[1]] : [k, 1]; tree(); dump(); info(); return;
      }
      if (t.hasAttribute('data-m')) { mode = t.getAttribute('data-m'); $$('[data-m]', r).forEach(function (x) { if (x.classList.contains('chip')) x.classList.toggle('on', x.getAttribute('data-m') === mode); }); dump(); return; }
      if (t.hasAttribute('data-c')) { check(+t.getAttribute('data-c')); return; }
      if (t.hasAttribute('data-hint')) { var q = args.questions[+t.getAttribute('data-hint')]; $('[data-m="' + t.getAttribute('data-hint') + '"]', r).textContent = 'Hint: ' + q.hint; return; }
      if (t.id === 'dl') saveFile(name, u, 'application/vnd.tcpdump.pcap');
      if (t.id === 'cp') { K.copyText(b64(u)); K.toast('Copied. In Terminal: pbpaste | base64 -d > ' + name); }
      if (t.id === 'cph') { K.copyText(hexOf(fr[sel], 0, fr[sel].length)); K.toast('Copied. In Terminal: pbpaste | xxd -r -p | xxd'); }
    });
    r.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' && e.target.matches && e.target.matches('input[data-q]')) { e.preventDefault(); check(+e.target.getAttribute('data-q')); return; }
      if ((e.key === 'ArrowDown' || e.key === 'ArrowUp') && e.target.classList && e.target.classList.contains('wc-row')) {
        e.preventDefault(); var j = Math.max(0, Math.min(pk.length - 1, sel + (e.key === 'ArrowDown' ? 1 : -1))); sel = j; hl = null; show(); var nb = $('.wc-row.sel', r); if (nb) nb.focus();
      }
    });
    show(); questions();
    return r;
  };
})();
