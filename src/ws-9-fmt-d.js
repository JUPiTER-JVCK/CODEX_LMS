/* Three labs about what is inside a photo (File Formats chapter, and OSINT for the first):
   exifmap    one phone-style JPEG taken apart: its segments, the TIFF structure inside APP1 (IFDs and the pointers between
              them), what a stranger learns from it, the thumbnail that still shows what was cropped out, the Orientation
              tag turning the picture, and what is left after stripping
   jpegdct    how JPEG really stores a picture: YCbCr, 8 x 8 blocks, the DCT and its 64 basis patterns, quantisation at a
              quality you choose, the zigzag run of zeros; recomputed here for the whole picture
   jpegscans  a progressive JPEG decoded by the browser one scan at a time, next to a baseline JPEG cut at the same byte
   The pictures are the book's own (data/samples/, tools/make_samples.py). Nothing here makes a network request. */
(function () {
  'use strict';
  if (!window.__core || !window.__fmt) return;
  var K = window.__core, $ = K.$, $$ = K.$$, esc = K.esc, h = K.h, W = window.__widgets = window.__widgets || {}, X = window.__fmt;
  var hx = X.hx, hexs = X.hexs, u16be = X.u16be;

  function segments(u) {   // [{m, name, o, n}] with the entropy-coded data folded into its SOS
    var out = [{ m: 0xd8, name: 'SOI', o: 0, n: 2 }], o = 2;
    var NM = { 0xe0: 'APP0', 0xe1: 'APP1', 0xdb: 'DQT', 0xc0: 'SOF0', 0xc2: 'SOF2', 0xc4: 'DHT', 0xda: 'SOS', 0xfe: 'COM', 0xdd: 'DRI', 0xed: 'APP13' };
    while (o + 4 <= u.length && u[o] === 0xff) {
      var m = u[o + 1];
      if (m === 0xd9) { out.push({ m: m, name: 'EOI', o: o, n: 2 }); break; }
      var len = u16be(u, o + 2), s = { m: m, name: NM[m] || 'FF' + hx(m).toUpperCase(), o: o, n: 2 + len };
      if (m === 0xe1) s.name += X.ascii(u, o + 4, 4) === 'Exif' ? ' Exif' : ' XMP';
      o += 2 + len;
      if (m === 0xda) { while (o + 1 < u.length && !(u[o] === 0xff && u[o + 1] !== 0 && (u[o + 1] < 0xd0 || u[o + 1] > 0xd7))) o++; s.n = o - s.o; s.name = 'SOS + scan data'; }
      out.push(s);
    }
    return out;
  }
  function stripHTML(segs, total, on) {
    return '<div class="fm-seg" role="img" aria-label="the segments of the file, to scale">' + segs.map(function (s) {
      var meta = /APP|COM/.test(s.name);
      return '<span class="' + (meta ? 'me' : /SOS/.test(s.name) ? 'da' : 'ty') + (on && s.name === on ? ' on' : '') + '" style="flex:' + Math.max(s.n, total / 40) + '" title="' + esc(s.name) + ': ' + s.n + ' bytes at 0x' + hx(s.o, 4) + '"><b>' + esc(s.name) + '</b><i>' + s.n + ' B</i></span>';
    }).join('') + '</div>';
  }
  function img(u, cls, alt) { return '<img class="' + (cls || '') + '" alt="' + esc(alt || '') + '" src="data:image/jpeg;base64,' + X.toB64(u) + '">'; }

  /* ================= exifmap ================= */
  W.exifmap = function (args) {
    var data = X.b64(args.b64), res = X.P.jpg(data), ex = res.exif, xmp = res.xmp, segs = segments(data), sel = null, orient = ex && ex.orient ? ex.orient.v : 1, stripped = false;
    var r = X.wrap(args.title || 'What a photo carries', args.sub || 'A JPEG as a phone writes it: before the picture come two APP1 segments, one holding Exif (a complete little TIFF file of tags) and one holding XMP. Click any tag to see its 12 bytes.');
    var b = h('div');
    r.appendChild(b);
    if (!ex) { b.innerHTML = '<p class="fm-note">This JPEG has no Exif segment.</p>'; return r; }
    var thumb = ex.thumb ? data.subarray(ex.thumb.o, ex.thumb.o + ex.thumb.n) : null, t = ex.tag;
    var lat = ex.gps ? ex.gps.lat.toFixed(5) : '', lon = ex.gps ? ex.gps.lon.toFixed(5) : '';
    var creator = xmp ? (/<dc:creator>[\s\S]*?<rdf:li>([^<]*)</.exec(xmp.text) || [])[1] : '';
    b.innerHTML =
      '<div class="fm-kind"><b>' + data.length + ' bytes</b>: ' + segs.length + ' segments, ' + (ex.seg.n + (xmp ? xmp.n : 0)) + ' bytes of them metadata (' + Math.round((ex.seg.n + (xmp ? xmp.n : 0)) / data.length * 100) + '%), the rest the picture</div>' +
      stripHTML(segs, data.length, 'APP1 Exif') +
      '<div class="fm-two fm-exif"><div class="fm-ifds" data-ifds></div><div class="fm-right"><div class="fm-det" data-det aria-live="polite"><p class="fm-dim">Click a tag.</p></div>' +
      '<table class="fm-kv fm-leak"><caption>What a stranger learns</caption>' +
      '<tr><th>camera</th><td>' + esc(t.Make + ' ' + t.Model) + (t.BodySerialNumber ? ', serial <b>' + esc(t.BodySerialNumber) + '</b>' : '') + '</td></tr>' +
      '<tr><th>when</th><td>' + esc(t.DateTimeOriginal || t.DateTime || '') + (t.OffsetTimeOriginal ? ' (UTC' + esc(t.OffsetTimeOriginal) + ')' : '') + '</td></tr>' +
      (ex.gps ? '<tr><th>where</th><td><b>' + lat + ', ' + lon + '</b>' + (ex.gps.alt !== null ? ', ' + ex.gps.alt + ' m up' : '') + '<br><span class="fm-dim">five decimals: about one metre</span></td></tr>' : '') +
      (creator ? '<tr><th>who</th><td>' + esc(creator) + ' <span class="fm-dim">(XMP)</span></td></tr>' : '') +
      '<tr><th>software</th><td>' + esc(t.Software || '') + '</td></tr></table></div></div>' +
      (thumb ? '<h5>The picture, and the thumbnail inside it</h5><div class="fm-thumbs"><figure>' + img(data, 'fm-photo', 'the photo') + '<figcaption>The photo: cropped to the mug.</figcaption></figure><figure>' + img(thumb, 'fm-photo', 'the embedded thumbnail') + '<figcaption>The Exif thumbnail, ' + thumb.length + ' bytes at 0x' + hx(ex.thumb.o, 4) + ': made before the crop, it still shows the whole desk and the note on the monitor.</figcaption></figure></div>' : '') +
      (ex.orient ? '<h5>Orientation: one tag turns the picture</h5><div class="fm-chips" data-role="or">' + X.chips([[1, '1: as stored'], [6, '6: turn right'], [3, '3: upside down'], [8, '8: turn left']], orient, 'data-or') + '</div><div class="fm-orow"><figure data-oimg></figure><p class="fm-note" data-onote></p></div>' : '') +
      '<h5>Strip it</h5><div class="fm-chips">' + '<button type="button" class="chip" data-strip aria-pressed="false">remove APP1 (Exif and XMP)</button></div><div data-sres></div>';
    function ifdsHTML() {
      return ex.ifds.map(function (d) {
        return '<div class="fm-ifd"><div class="fm-ifdh"><b>' + esc(d.name) + '</b> <span class="fm-dim">at TIFF offset ' + d.off + ' (file 0x' + hx(ex.base + d.off, 4) + ')</span></div><table><tbody>' + d.entries.map(function (e, k) {
          var ptr = e.tag === 0x8769 ? 'Exif IFD' : e.tag === 0x8825 ? 'GPS IFD' : e.tag === 0x0201 ? 'thumbnail' : '';
          return '<tr tabindex="0" data-e="' + esc(d.name) + '|' + k + '"' + (sel && sel.d === d && sel.k === k ? ' class="on"' : '') + '><th>' + esc(e.name) + '</th><td>' + (ptr ? '<span class="fm-ptr">→ ' + ptr + '</span>' : esc(e.val)) + '</td></tr>';
        }).join('') + (d.next ? '<tr class="fm-next"><th>next IFD</th><td><span class="fm-ptr">→ IFD1</span></td></tr>' : '') + '</tbody></table></div>';
      }).join('');
    }
    function detail() {
      var d = $('[data-det]', b);
      if (!sel) return;
      var e = sel.d.entries[sel.k], o = e.at, out = e.size > 4;
      var parts = [['tag', o, 2, '0x' + hx(e.tag, 4) + ' = ' + e.name], ['type', o + 2, 2, ['', 'BYTE', 'ASCII', 'SHORT', 'LONG', 'RATIONAL', '', 'UNDEFINED'][e.type] || e.type], ['count', o + 4, 4, X.u32be(data, o + 4)], [out ? 'offset' : 'value', o + 8, 4, out ? (e.vat - ex.base) + ' (file 0x' + hx(e.vat, 4) + ')' : e.val]];
      d.innerHTML = '<div class="fm-fname"><i class="g-' + e.field.g + '"></i>' + esc(e.name) + ' <span class="fm-dim">in ' + esc(sel.d.name) + '</span></div><table class="fm-kv fm-entry">' + parts.map(function (p) { return '<tr><th>' + p[0] + '</th><td><code>' + hexs(data, p[1], p[2]) + '</code></td><td>' + esc(String(p[3])) + '</td></tr>'; }).join('') + '</table>' +
        (out ? '<p class="fm-note">The value is ' + e.size + ' bytes, so it lives elsewhere: <code>' + hexs(data, e.vat, Math.min(e.size, 12)) + (e.size > 12 ? ' …' : '') + '</code> = ' + esc(e.val) + '</p>' : '') + (e.field.note ? '<p class="fm-note">' + K.inl(e.field.note) + '</p>' : '');
    }
    function orientDraw() {
      var u = new Uint8Array(data); u[ex.orient.at] = 0; u[ex.orient.at + 1] = orient;   // big-endian SHORT
      $('[data-oimg]', b).innerHTML = img(u, 'fm-photo fm-or', 'the photo with Orientation ' + orient);
      $('[data-onote]', b).innerHTML = 'Two bytes at 0x' + hx(ex.orient.at, 4) + ' now read <code>' + hexs(u, ex.orient.at, 2) + '</code>. The pixels have not moved: your browser reads the tag and turns the picture for display. Software that ignores the tag shows it sideways, the classic "my upload came out rotated".';
    }
    function strip() {
      var box = $('[data-sres]', b);
      if (!stripped) { box.innerHTML = ''; return; }
      var keep = segs.filter(function (s) { return s.m !== 0xe1; }), parts = keep.map(function (s) { return data.subarray(s.o, s.o + s.n); }), n = parts.reduce(function (a, p) { return a + p.length; }, 0), u = new Uint8Array(n), at = 0;
      parts.forEach(function (p) { u.set(p, at); at += p.length; });
      var again = X.P.jpg(u);
      box.innerHTML = stripHTML(segments(u), u.length) + '<div class="fm-orow"><figure>' + img(u, 'fm-photo', 'the stripped photo') + '</figure><p class="fm-note">' + data.length + ' → <b>' + u.length + ' bytes</b>. The same picture, ' + (again.exif ? 'but Exif is still there' : 'with no Exif, no XMP, no thumbnail and no location') + '. This is what <code>exiftool -all= photo.jpg</code> does, and what most sites do to uploads, though not all, and not to files sent as attachments. Note what stripping cannot remove: what is <em>in</em> the picture.</p></div>';
    }
    $('[data-ifds]', b).innerHTML = ifdsHTML();
    if (ex.orient) orientDraw();
    function pick(el) { var p = el.getAttribute('data-e').split('|'), d = ex.ifds.filter(function (x) { return x.name === p[0]; })[0]; sel = { d: d, k: +p[1] }; $('[data-ifds]', b).innerHTML = ifdsHTML(); detail(); }
    b.addEventListener('click', function (e) {
      var row = e.target.closest('[data-e]'); if (row) { pick(row); return; }
      var o = e.target.closest('[data-or]'); if (o) { orient = +o.getAttribute('data-or'); X.pressChip($('[data-role=or]', b), o); orientDraw(); return; }
      var s = e.target.closest('[data-strip]'); if (s) { stripped = !stripped; s.classList.toggle('on', stripped); s.setAttribute('aria-pressed', stripped); strip(); }
    });
    b.addEventListener('keydown', function (e) { var row = e.target.closest('[data-e]'); if (row && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); pick(row); } });
    if (args.select) { ex.ifds.forEach(function (d) { d.entries.forEach(function (en, k) { if (en.name === args.select && !sel) sel = { d: d, k: k }; }); }); if (sel) { $('[data-ifds]', b).innerHTML = ifdsHTML(); detail(); } }
    return r;
  };

  /* ================= jpegdct ================= */
  var QY = [16, 11, 10, 16, 24, 40, 51, 61, 12, 12, 14, 19, 26, 58, 60, 55, 14, 13, 16, 24, 40, 57, 69, 56, 14, 17, 22, 29, 51, 87, 80, 62, 18, 22, 37, 56, 68, 109, 103, 77, 24, 35, 55, 64, 81, 104, 113, 92, 49, 64, 78, 87, 103, 121, 120, 101, 72, 92, 95, 98, 112, 100, 103, 99];
  var QC = [17, 18, 24, 47, 99, 99, 99, 99, 18, 21, 26, 66, 99, 99, 99, 99, 24, 26, 56, 99, 99, 99, 99, 99, 47, 66, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99, 99];
  var ZZ = (function () { var o = [], s, i; for (s = 0; s < 15; s++) for (i = 0; i <= s; i++) { var a = s % 2 ? i : s - i, c = s % 2 ? s - i : i; if (a < 8 && c < 8) o.push(a * 8 + c); } return o; })();
  // COS[u*8+x] = c(u) cos((2x+1)u pi/16), c(0) = sqrt(1/8), c(u) = 1/2: the orthonormal 8-point DCT-II, so the inverse is its
  // transpose. In two dimensions c(u)c(v) is JPEG's own 1/4 C(u)C(v), so the standard quantisation tables apply as they are.
  var COS = (function () { var c = [], u, x; for (u = 0; u < 8; u++) for (x = 0; x < 8; x++) c[u * 8 + x] = (u ? 0.5 : Math.sqrt(1 / 8)) * Math.cos((2 * x + 1) * u * Math.PI / 16); return c; })();
  function dct(px) { var t = new Float64Array(64), o = new Float64Array(64), u, v, x, y, s; for (y = 0; y < 8; y++) for (u = 0; u < 8; u++) { s = 0; for (x = 0; x < 8; x++) s += COS[u * 8 + x] * px[y * 8 + x]; t[y * 8 + u] = s; } for (u = 0; u < 8; u++) for (v = 0; v < 8; v++) { s = 0; for (y = 0; y < 8; y++) s += COS[v * 8 + y] * t[y * 8 + u]; o[v * 8 + u] = s; } return o; }
  function idct(co) { var t = new Float64Array(64), o = new Float64Array(64), u, v, x, y, s; for (v = 0; v < 8; v++) for (x = 0; x < 8; x++) { s = 0; for (u = 0; u < 8; u++) s += COS[u * 8 + x] * co[v * 8 + u]; t[v * 8 + x] = s; } for (x = 0; x < 8; x++) for (y = 0; y < 8; y++) { s = 0; for (v = 0; v < 8; v++) s += COS[v * 8 + y] * t[v * 8 + x]; o[y * 8 + x] = s; } return o; }
  function qtable(base, q) { var s = q < 50 ? 5000 / q : 200 - 2 * q; return base.map(function (b) { return Math.max(1, Math.min(255, Math.floor((b * s + 50) / 100))); }); }
  W.jpegdct = function (args) {
    var r = X.wrap(args.title || 'How JPEG stores a picture', args.sub || 'A JPEG does not store pixels. It splits brightness from colour, cuts the picture into 8 x 8 blocks, turns each block into 64 numbers that say how much of each pattern below it contains, and then rounds those numbers off. Move the quality slider: everything here is recomputed in your browser, the way an encoder does it.');
    var b = h('div', { html: '<div class="fm-ctl"><label>quality <input type="range" min="1" max="100" value="' + (args.q || 50) + '" data-q aria-label="JPEG quality"> <b data-qv></b></label>' +
      '<span class="fm-chips" data-role="view">' + X.chips([['res', 'result'], ['y', 'Y brightness'], ['cb', 'Cb blue'], ['cr', 'Cr red'], ['diff', 'what was lost']], 'res', 'data-view') + '</span>' +
      '<span class="fm-chips" data-role="sub">' + X.chips([['420', 'colour at half size (4:2:0)'], ['444', 'full-size colour (4:4:4)']], '420', 'data-sub') + '</span></div>' +
      '<div class="fm-two fm-dct"><figure class="fm-canv"><canvas data-img width="240" height="160" aria-label="the picture after compression; click a block"></canvas><figcaption data-stat></figcaption></figure>' +
      '<div class="fm-blk8" data-blk aria-live="polite"></div></div>' +
      '<h5>The 64 patterns</h5><div class="fm-two fm-basis"><canvas data-basis width="208" height="208" aria-label="the 64 DCT basis patterns"></canvas><p class="fm-note" data-bnote>Every 8 x 8 block is a sum of these 64 patterns, each times its coefficient. Top left is flat (the block\'s average, "DC"); to the right they get finer horizontally, downwards finer vertically. Point at a coefficient in the tables to light up its pattern.</p></div>' });
    r.appendChild(b);
    var cv = $('[data-img]', b), ctx = cv.getContext('2d'), Wd = 240, Ht = 160, Y, Cb, Cr, q = +(args.q || 50), view = 'res', sub = '420', bx = args.bx === undefined ? 25 : args.bx, by = args.by === undefined ? 12 : args.by, out, hl = -1;
    var im = new Image();
    im.onload = function () {
      var c = document.createElement('canvas'); c.width = Wd; c.height = Ht; var g = c.getContext('2d'); g.drawImage(im, 0, 0, Wd, Ht);
      var d = g.getImageData(0, 0, Wd, Ht).data, i; Y = new Float64Array(Wd * Ht); Cb = new Float64Array(Wd * Ht); Cr = new Float64Array(Wd * Ht);
      for (i = 0; i < Wd * Ht; i++) { var R = d[4 * i], G = d[4 * i + 1], B = d[4 * i + 2]; Y[i] = 0.299 * R + 0.587 * G + 0.114 * B; Cb[i] = 128 - 0.168736 * R - 0.331264 * G + 0.5 * B; Cr[i] = 128 + 0.5 * R - 0.418688 * G - 0.081312 * B; }
      run();
    };
    im.src = 'data:image/jpeg;base64,' + args.b64;
    function plane(src, w, ht, tab, keep) {   // compress one plane; keep = block to remember
      var o = new Float64Array(w * ht), nz = 0, bxx, byy, x, y, px = new Float64Array(64), info = null;
      for (byy = 0; byy < ht / 8; byy++) for (bxx = 0; bxx < w / 8; bxx++) {
        for (y = 0; y < 8; y++) for (x = 0; x < 8; x++) px[y * 8 + x] = src[(byy * 8 + y) * w + bxx * 8 + x] - 128;
        var co = dct(px), qz = new Float64Array(64), dq = new Float64Array(64), k;
        for (k = 0; k < 64; k++) { qz[k] = Math.round(co[k] / tab[k]); dq[k] = qz[k] * tab[k]; if (qz[k]) nz++; }
        var rec = idct(dq);
        for (y = 0; y < 8; y++) for (x = 0; x < 8; x++) o[(byy * 8 + y) * w + bxx * 8 + x] = rec[y * 8 + x] + 128;
        if (keep && keep[0] === bxx && keep[1] === byy) info = { px: Array.from(px, function (v) { return v + 128; }), co: co, qz: qz, rec: Array.from(rec, function (v) { return v + 128; }) };
      }
      return { o: o, nz: nz, info: info };
    }
    function half(p) { var o = new Float64Array(Wd * Ht / 4), x, y; for (y = 0; y < Ht / 2; y++) for (x = 0; x < Wd / 2; x++) o[y * Wd / 2 + x] = (p[2 * y * Wd + 2 * x] + p[2 * y * Wd + 2 * x + 1] + p[(2 * y + 1) * Wd + 2 * x] + p[(2 * y + 1) * Wd + 2 * x + 1]) / 4; return o; }
    function dbl(p) { var o = new Float64Array(Wd * Ht), x, y; for (y = 0; y < Ht; y++) for (x = 0; x < Wd; x++) o[y * Wd + x] = p[(y >> 1) * Wd / 2 + (x >> 1)]; return o; }
    function run() {
      if (!Y) return;
      var ty = qtable(QY, q), tc = qtable(QC, q), y = plane(Y, Wd, Ht, ty, [bx, by]), cb, cr;
      if (sub === '420') { cb = plane(half(Cb), Wd / 2, Ht / 2, tc); cr = plane(half(Cr), Wd / 2, Ht / 2, tc); cb.o = dbl(cb.o); cr.o = dbl(cr.o); }
      else { cb = plane(Cb, Wd, Ht, tc); cr = plane(Cr, Wd, Ht, tc); }
      out = { y: y, cb: cb, cr: cr, ty: ty, total: y.nz + cb.nz + cr.nz, all: Wd * Ht + (sub === '420' ? Wd * Ht / 2 : Wd * Ht * 2) };
      draw();
      $('[data-qv]', b).textContent = q;
      $('[data-stat]', b).innerHTML = 'Quality ' + q + ': <b>' + out.total.toLocaleString() + '</b> of ' + out.all.toLocaleString() + ' numbers are not zero (' + (out.total / out.all * 100).toFixed(1) + '%). Zeros cost almost nothing to store, so this is roughly how the file size moves. ' + (sub === '420' ? 'Colour is stored at half width and half height: a quarter of the numbers, and the eye barely notices.' : 'Full-size colour: twice as many numbers as 4:2:0.') + '<span data-bsize></span>';
      var c = document.createElement('canvas'); c.width = Wd; c.height = Ht; c.getContext('2d').drawImage(im, 0, 0);
      if (c.toBlob) c.toBlob(function (bl) { var s = $('[data-bsize]', b); if (s && bl) s.textContent = ' Your browser\'s own encoder at this quality: ' + (bl.size / 1024).toFixed(1) + ' KiB.'; }, 'image/jpeg', q / 100);
      block();
    }
    function draw() {
      var id = ctx.createImageData(Wd, Ht), d = id.data, i;
      for (i = 0; i < Wd * Ht; i++) {
        var yy = out.y.o[i], cb = out.cb.o[i] - 128, cr = out.cr.o[i] - 128, R, G, B;
        if (view === 'y') R = G = B = yy;
        else if (view === 'cb') { R = 128 - 0.0 * cb; G = 128 - 0.344136 * cb; B = 128 + 1.772 * cb; }
        else if (view === 'cr') { R = 128 + 1.402 * cr; G = 128 - 0.714136 * cr; B = 128; }
        else if (view === 'diff') { var o = Y[i]; R = G = B = 128 + (yy - o) * 4; }
        else { R = yy + 1.402 * cr; G = yy - 0.344136 * cb - 0.714136 * cr; B = yy + 1.772 * cb; }
        d[4 * i] = R; d[4 * i + 1] = G; d[4 * i + 2] = B; d[4 * i + 3] = 255;
      }
      ctx.putImageData(id, 0, 0);
      ctx.strokeStyle = '#f0a020'; ctx.lineWidth = 1; ctx.strokeRect(bx * 8 - 0.5, by * 8 - 0.5, 9, 9);
    }
    function grid(vals, cls, fmt, tag) {
      var s = '<table class="fm-q8 ' + cls + '"' + (tag ? ' data-t="' + tag + '"' : '') + '><tbody>', i, j;
      for (i = 0; i < 8; i++) { s += '<tr>'; for (j = 0; j < 8; j++) { var k = i * 8 + j; s += fmt(vals[k], k); } s += '</tr>'; }
      return s + '</tbody></table>';
    }
    // from 119 up black text has the better contrast; both sides stay above 4.5:1
    function grey(v) { v = Math.max(0, Math.min(255, Math.round(v))); return 'background:rgb(' + v + ',' + v + ',' + v + ');color:' + (v > 118 ? '#000' : '#fff'); }
    function block() {
      var I = out.y.info; if (!I) return;
      var mx = 1; I.co.forEach(function (c, k) { if (k) mx = Math.max(mx, Math.abs(c)); });
      var zz = ZZ.map(function (k) { return I.qz[k]; }), last = 63; while (last >= 0 && !zz[last]) last--;
      $('[data-blk]', b).innerHTML = '<p class="fm-note">Block ' + bx + ', ' + by + ' (orange square; click the picture to pick another). Brightness only; colour goes through the same steps.</p><div class="fm-q8s">' +
        '<figure>' + grid(I.px, 'px', function (v) { return '<td style="' + grey(v) + '">' + Math.round(v) + '</td>'; }) + '<figcaption>1. 64 brightness values</figcaption></figure>' +
        '<figure>' + grid(I.co, 'co', function (v, k) { var a = Math.min(1, Math.abs(v) / mx), c = v >= 0 ? '134,201,160' : '230,120,120'; return '<td data-k="' + k + '" style="background:rgba(' + c + ',' + (0.45 * (k ? a : 0.35)).toFixed(3) + ')">' + Math.round(v) + '</td>'; }) + '<figcaption>2. after the DCT: how much of each pattern</figcaption></figure>' +
        '<figure>' + grid(out.ty, 'qt', function (v, k) { return '<td data-k="' + k + '">' + v + '</td>'; }) + '<figcaption>3. quality ' + q + ' quantisation table</figcaption></figure>' +
        '<figure>' + grid(I.qz, 'qz', function (v, k) { return '<td data-k="' + k + '" class="' + (v ? 'nz' : 'z') + '">' + v + '</td>'; }) + '<figcaption>4. divided and rounded: what is stored</figcaption></figure>' +
        '<figure>' + grid(I.rec, 'px', function (v, k) { return '<td style="' + grey(v) + '" title="was ' + Math.round(I.px[k]) + '">' + Math.round(v) + '</td>'; }) + '<figcaption>5. what the decoder rebuilds</figcaption></figure></div>' +
        '<p class="fm-note">Read table 4 in zigzag order, from the coarse patterns to the fine ones: <code>' + zz.slice(0, last + 1).join(' ') + '</code>' + (last < 63 ? ' and then <b>' + (63 - last) + ' zeros</b>, stored as one "end of block" code' : '') + '. The big divisors in the bottom right of table 3 are why the fine detail goes first: people notice it least.</p>';
    }
    // basis patterns
    var bc = $('[data-basis]', b), bg = bc.getContext('2d');
    function basis() {
      var u, v, x, y; bg.clearRect(0, 0, 208, 208);
      for (v = 0; v < 8; v++) for (u = 0; u < 8; u++) {
        for (y = 0; y < 8; y++) for (x = 0; x < 8; x++) { var val = Math.round(128 + 127 * Math.cos((2 * x + 1) * u * Math.PI / 16) * Math.cos((2 * y + 1) * v * Math.PI / 16)); bg.fillStyle = 'rgb(' + val + ',' + val + ',' + val + ')'; bg.fillRect(u * 26 + x * 3 + 1, v * 26 + y * 3 + 1, 3, 3); }
        if (hl === v * 8 + u) { bg.strokeStyle = '#f0a020'; bg.lineWidth = 2; bg.strokeRect(u * 26, v * 26, 26, 26); }
      }
    }
    basis();
    b.addEventListener('input', function (e) { if (e.target.matches('[data-q]')) { q = +e.target.value; run(); } });
    b.addEventListener('click', function (e) {
      var c = e.target.closest('[data-view]'); if (c) { view = c.getAttribute('data-view'); X.pressChip($('[data-role=view]', b), c); draw(); return; }
      var s = e.target.closest('[data-sub]'); if (s) { sub = s.getAttribute('data-sub'); X.pressChip($('[data-role=sub]', b), s); run(); return; }
      if (e.target === cv) { var rc = cv.getBoundingClientRect(); bx = Math.min(Wd / 8 - 1, Math.floor((e.clientX - rc.left) / rc.width * Wd / 8)); by = Math.min(Ht / 8 - 1, Math.floor((e.clientY - rc.top) / rc.height * Ht / 8)); run(); }
    });
    b.addEventListener('mouseover', function (e) { var t = e.target.closest('td[data-k]'); if (t) { hl = +t.getAttribute('data-k'); basis(); $$('td[data-k]', b).forEach(function (x) { x.classList.toggle('hl', +x.getAttribute('data-k') === hl); }); } });
    return r;
  };

  /* ================= jpegscans ================= */
  W.jpegscans = function (args) {
    var P = X.b64(args.prog), B = X.b64(args.base), segs = segments(P), scans = [], k;
    segs.forEach(function (s) {
      if (s.m !== 0xda) return;
      var o = s.o + 4, ns = P[o], comps = [], i; for (i = 0; i < ns; i++) comps.push(['', 'Y', 'Cb', 'Cr'][P[o + 1 + 2 * i]] || '?');
      var p = o + 1 + 2 * ns, ss = P[p], se = P[p + 1], ah = P[p + 2] >> 4, al = P[p + 2] & 15;
      var what = ss === 0 ? 'DC: each block\'s average colour' : 'AC ' + ss + (se > ss ? '–' + se : '') + (ss === 1 && se === 63 ? ': all 63 patterns' : se <= 5 ? ': the coarsest patterns' : ss > 5 ? ': the finer patterns' : ': coarse to middle patterns');
      scans.push({ end: s.o + s.n, comps: comps.join(' '), what: what, pass: ah ? 'adds 1 more bit of precision' : al ? 'first pass, low ' + al + ' bit' + (al > 1 ? 's' : '') + ' left out' : 'full precision' });
    });
    var cur = Math.min(args.pick || 1, scans.length);
    var r = X.wrap(args.title || 'Progressive and baseline JPEG, one scan at a time', args.sub || 'Both files hold the same picture at the same quality. A baseline JPEG stores each block completely, top to bottom; a progressive one stores every block coarsely first, then refines all of them. Drag the slider to feed your browser\'s decoder more of each file.');
    var b = h('div', { html: '<div class="fm-ctl"><label>scans received <input type="range" min="1" max="' + scans.length + '" value="' + cur + '" data-k aria-label="scans received"> <b data-kv></b></label></div>' +
      '<div class="fm-thumbs"><figure data-p></figure><figure data-b></figure></div><div class="tw"><table class="fm-tbl fm-scans"><thead><tr><th>scan</th><th>ends at byte</th><th>components</th><th>coefficients</th><th>pass</th></tr></thead><tbody data-rows></tbody></table></div>' });
    r.appendChild(b);
    $('[data-rows]', b).innerHTML = scans.map(function (s, i) { return '<tr data-row="' + (i + 1) + '" tabindex="0"><td>' + (i + 1) + '</td><td>' + s.end.toLocaleString() + '</td><td>' + s.comps + '</td><td>' + esc(s.what) + '</td><td>' + s.pass + '</td></tr>'; }).join('');
    function cut(u, n) { var o = new Uint8Array(n + 2); o.set(u.subarray(0, n)); o[n] = 0xff; o[n + 1] = 0xd9; return o; }
    function draw() {
      var s = scans[cur - 1], n = Math.min(s.end, B.length - 2), pct = Math.round(s.end / P.length * 100);
      $('[data-kv]', b).textContent = cur + ' of ' + scans.length;
      $('[data-p]', b).innerHTML = img(cut(P, s.end), 'fm-photo', 'progressive JPEG after ' + cur + ' scans') + '<figcaption><b>Progressive</b>, first ' + s.end.toLocaleString() + ' of ' + P.length.toLocaleString() + ' bytes (' + pct + '%): ' + esc(s.what) + ' of ' + s.comps + '.</figcaption>';
      $('[data-b]', b).innerHTML = img(cut(B, n), 'fm-photo', 'baseline JPEG cut at the same byte') + '<figcaption><b>Baseline</b>, the same number of bytes: the blocks it has are finished, the rest is missing.</figcaption>';
      $$('tr[data-row]', b).forEach(function (t) { t.classList.toggle('on', +t.getAttribute('data-row') === cur); });
    }
    b.addEventListener('input', function (e) { if (e.target.matches('[data-k]')) { cur = +e.target.value; draw(); } });
    b.addEventListener('click', function (e) { var t = e.target.closest('tr[data-row]'); if (t) { cur = +t.getAttribute('data-row'); $('[data-k]', b).value = cur; draw(); } });
    b.addEventListener('keydown', function (e) { var t = e.target.closest('tr[data-row]'); if (t && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); cur = +t.getAttribute('data-row'); $('[data-k]', b).value = cur; draw(); } });
    draw();
    return r;
  };
})();
