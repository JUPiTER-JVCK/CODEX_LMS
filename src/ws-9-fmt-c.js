/* More formats for the fmtanat lab (src/ws-9-fmt-a.js), each with a preview of what its reader makes of it:
   Exif and XMP inside a JPEG   (the TIFF structure: byte order, IFDs, pointers, the embedded thumbnail)
   RIFF: WAV and WebP           (chunks; a waveform you can play, a picture)
   MP3                          (ID3v2 at the start, frames with their own headers, ID3v1 in the last 128 bytes)
   MP4 / ISO media              (nested boxes; the sample table in moov that points into mdat)
   tar                          (512-byte headers with numbers written in octal text)
   .docx                        (a ZIP of XML parts, unpacked here)
   macOS: binary plist, universal (fat) Mach-O, xar (the container of .pkg installers), .icns icons
   The sample files are the book's own (data/samples/, made by tools/make_samples.py). Nothing here makes a network request. */
(function () {
  'use strict';
  if (!window.__core || !window.__fmt) return;
  var K = window.__core, esc = K.esc, X = window.__fmt, P = X.P, F = X.F, hx = X.hx, hexs = X.hexs, ascii = X.ascii, printable = X.printable;
  var u16le = X.u16le, u16be = X.u16be, u32le = X.u32le, u32be = X.u32be;
  function u64be(u, o) { return u32be(u, o) * 4294967296 + u32be(u, o + 4); }
  function utf8(u, o, n) { try { return new TextDecoder('utf-8').decode(u.subarray(o, o + n)); } catch (e) { return ascii(u, o, n); } }
  function kb(n) { return n < 1024 ? n + ' bytes' : (n / 1024).toFixed(1) + ' KiB'; }
  function dataURI(mime, u) { return 'data:' + mime + ';base64,' + X.toB64(u); }
  function term(cmd, out) { return '<div class="fm-term"><b>$ ' + esc(cmd) + '</b>\n' + esc(out) + '</div>'; }
  var NAMES = X.NAMES;
  NAMES.wav = 'WAV'; NAMES.webp = 'WebP'; NAMES.mp3 = 'MP3'; NAMES.mp4 = 'MP4'; NAMES.tar = 'tar'; NAMES.docx = '.docx';
  NAMES.bplist = 'binary plist'; NAMES.fat = 'universal binary'; NAMES.xar = 'xar (.pkg)'; NAMES.icns = '.icns';

  /* ================= Exif: a TIFF file inside APP1 ================= */
  var TAGS = {
    0x010f: ['Make', 'Who made the camera.'], 0x0110: ['Model', 'Which camera or phone.'], 0x0112: ['Orientation', 'How to rotate the pixels for display: 1 upright, 3 upside down, 6 a quarter turn clockwise, 8 anticlockwise. The sensor always stores the picture the same way; this tag turns it.'],
    0x011a: ['XResolution', ''], 0x011b: ['YResolution', ''], 0x0128: ['ResolutionUnit', '2 = inches.'], 0x0131: ['Software', 'The program that last wrote the file.'],
    0x0132: ['DateTime', 'When the file was last changed.'], 0x013b: ['Artist', ''], 0x8298: ['Copyright', ''], 0x0103: ['Compression', '6 = the thumbnail is a JPEG.'],
    0x8769: ['ExifIFDPointer', 'Not a value: the offset of the Exif sub-IFD, where the camera settings are.'], 0x8825: ['GPSInfoIFDPointer', 'The offset of the GPS sub-IFD. Remove this pointer and readers cannot find the location, even though its bytes are still in the file.'],
    0x0201: ['JPEGInterchangeFormat', 'The offset of the thumbnail: a whole second JPEG, inside this one.'], 0x0202: ['JPEGInterchangeFormatLength', 'The thumbnail\'s size in bytes.'],
    0x829a: ['ExposureTime', 'Seconds the shutter was open.'], 0x829d: ['FNumber', 'Aperture.'], 0x8827: ['ISOSpeedRatings', ''], 0x9000: ['ExifVersion', 'Four ASCII digits, not a number: "0232" is version 2.32.'],
    0x9003: ['DateTimeOriginal', 'When the picture was taken, in the camera\'s local time.'], 0x9004: ['DateTimeDigitized', ''], 0x9011: ['OffsetTimeOriginal', 'The time zone of DateTimeOriginal: together they give the exact moment.'],
    0x920a: ['FocalLength', ''], 0xa002: ['PixelXDimension', ''], 0xa003: ['PixelYDimension', ''], 0xa431: ['BodySerialNumber', 'The camera\'s serial number. It is the same in every photo the camera takes, so it links them, and it may be registered to a buyer.'],
    0xa433: ['LensMake', ''], 0xa434: ['LensModel', ''], 0x927c: ['MakerNote', 'A private block in the maker\'s own format, often with more serial numbers.']
  };
  var GPS = { 0: ['GPSVersionID', ''], 1: ['GPSLatitudeRef', 'N or S.'], 2: ['GPSLatitude', 'Three fractions: degrees, minutes, seconds.'], 3: ['GPSLongitudeRef', 'E or W.'], 4: ['GPSLongitude', ''],
    5: ['GPSAltitudeRef', '0 = above sea level.'], 6: ['GPSAltitude', 'Metres.'], 7: ['GPSTimeStamp', 'UTC.'], 0x1d: ['GPSDateStamp', ''], 0x10: ['GPSImgDirectionRef', ''], 0x11: ['GPSImgDirection', 'Which way the camera was pointing.'] };
  var TSZ = { 1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 7: 1, 9: 4, 10: 8 }, TNAME = { 1: 'BYTE', 2: 'ASCII', 3: 'SHORT', 4: 'LONG', 5: 'RATIONAL', 7: 'UNDEFINED', 9: 'SLONG', 10: 'SRATIONAL' };

  function exif(u, base, f, start) {
    var le = u[base] === 0x49, r16 = le ? u16le : u16be, r32 = le ? u32le : u32be, out = { ifds: [], le: le, base: base };
    f(start, 6, 'Exif identifier', 'Exif\\0\\0', 'mg', 'APP1 is shared: Exif and XMP both use it, and this string says which one this is.');
    f(base, 2, 'TIFF byte order', le ? '"II" = Intel, little-endian' : '"MM" = Motorola, big-endian', 'me', 'Exif is a small TIFF file. These two letters set the byte order of every number after them; iPhones write MM, many cameras II.');
    f(base + 2, 2, 'TIFF magic', '42', 'mg', 'TIFF\'s magic number, in the byte order just announced.');
    f(base + 4, 4, 'offset of IFD0', r32(u, base + 4), 'pt', 'Every offset in Exif counts from the start of the TIFF header (the "MM"), not from the start of the file.');
    function val(t, n, at) {
      var i, v = [];
      if (t === 2) return printable(ascii(u, at, n).replace(/\0+$/, ''));
      if (t === 7) return n === 4 && u[at] >= 0x30 && u[at] < 0x3a ? ascii(u, at, 4) : n + ' bytes';
      for (i = 0; i < Math.min(n, 8); i++) {
        if (t === 1) v.push(u[at + i]); else if (t === 3) v.push(r16(u, at + 2 * i)); else if (t === 4 || t === 9) v.push(r32(u, at + 4 * i));
        else if (t === 5 || t === 10) { var a = r32(u, at + 8 * i), b = r32(u, at + 8 * i + 4); v.push(b === 1 ? a : a + '/' + b); }
      }
      return v.join(', ');
    }
    function walk(off, name, table, seen) {
      var at = base + off, n, i, ifd = { name: name, off: off, entries: [] };
      if (off <= 0 || at + 2 > u.length || seen[off]) return null;
      seen[off] = 1; out.ifds.push(ifd);
      n = r16(u, at);
      f(at, 2, name + ': entry count', n, 'ln', 'An IFD (image file directory) is a list of 12-byte entries: tag, type, count, then the value itself or, if it is longer than 4 bytes, an offset to it.');
      for (i = 0; i < n; i++) {
        var e = at + 2 + 12 * i, tag = r16(u, e), t = r16(u, e + 2), c = r32(u, e + 4), size = (TSZ[t] || 1) * c, vat = size > 4 ? base + r32(u, e + 8) : e + 8;
        var nm = (table[tag] || ['tag 0x' + hx(tag, 4), ''])[0], note = (table[tag] || ['', ''])[1], v = val(t, c, vat);
        var ptr = tag === 0x8769 || tag === 0x8825 || tag === 0x0201;
        var fl = f(e, 12, nm, v, ptr ? 'pt' : 'me', 'Tag 0x' + hx(tag, 4) + ', type ' + (TNAME[t] || t) + ', count ' + c + (size > 4 ? '. The value is ' + size + ' bytes, too long for the entry, so the entry holds its offset (' + r32(u, e + 8) + ') instead.' : '. The value fits in the entry\'s last 4 bytes.') + (note ? ' ' + note : ''));
        if (size > 4 && vat + size <= u.length) f(vat, size, nm + ' value', v, tag === 0xa431 || table === GPS ? 'da' : 'me', 'Pointed to by the ' + nm + ' entry of ' + name + '.');
        ifd.entries.push({ tag: tag, name: nm, val: v, at: e, vat: vat, size: size, type: t, field: fl });
        if (tag === 0x8769) out.exifOff = r32(u, e + 8);
        if (tag === 0x8825) out.gpsOff = r32(u, e + 8);
        if (tag === 0x0201) out.thumbOff = r32(u, e + 8);
        if (tag === 0x0202) out.thumbLen = r32(u, e + 8);
        if (tag === 0x0112) out.orient = { at: e + 8, v: r16(u, e + 8) };
      }
      var nx = r32(u, at + 2 + 12 * n);
      f(at + 2 + 12 * n, 4, name + ': next IFD', nx ? nx + ' = IFD1, the thumbnail' : '0 = end of the chain', 'pt', 'IFD0 links to IFD1, which describes the thumbnail. Sub-IFDs (Exif, GPS) end with 0.');
      ifd.next = nx;
      return ifd;
    }
    var seen = {}, i0 = walk(r32(u, base + 4), 'IFD0', TAGS, seen);
    if (out.exifOff) walk(out.exifOff, 'Exif IFD', TAGS, seen);
    if (out.gpsOff) {
      var g = walk(out.gpsOff, 'GPS IFD', GPS, seen), by = {};
      if (g) g.entries.forEach(function (e) { by[e.tag] = e; });
      if (by[2] && by[4]) {
        var dms = function (e) { var k, s = 0; for (k = 0; k < 3; k++) s += r32(u, e.vat + 8 * k) / r32(u, e.vat + 8 * k + 4) / Math.pow(60, k); return s; };
        out.gps = { lat: dms(by[2]) * (by[1] && by[1].val === 'S' ? -1 : 1), lon: dms(by[4]) * (by[3] && by[3].val === 'W' ? -1 : 1), alt: by[6] ? r32(u, by[6].vat) / r32(u, by[6].vat + 4) : null };
      }
    }
    if (i0 && i0.next) walk(i0.next, 'IFD1', TAGS, seen);
    if (out.thumbOff && out.thumbLen) { out.thumb = { o: base + out.thumbOff, n: out.thumbLen }; f(out.thumb.o, out.thumb.n, 'embedded thumbnail', 'a complete ' + out.thumbLen + '-byte JPEG', 'da', 'A second, smaller JPEG with its own FF D8 ... FF D9, shown by file browsers so they need not decode the big one. Editors that crop or retouch a photo do not always rebuild it.'); }
    var tag = {}; out.ifds.forEach(function (d) { d.entries.forEach(function (e) { tag[e.name] = e.val; }); });
    out.tag = tag;
    return out;
  }
  P.jpgApp = function (u, o, m, len, f, info) {
    if (m !== 0xe1) return false;
    if (ascii(u, o + 4, 6) === 'Exif\0\0') { info.exif = exif(u, o + 10, f, o + 4); info.exif.seg = { o: o, n: len + 2 }; return true; }
    var ns = 'http://ns.adobe.com/xap/1.0/\0';
    if (ascii(u, o + 4, ns.length) === ns) {
      f(o + 4, ns.length, 'XMP namespace', 'http://ns.adobe.com/xap/1.0/\\0', 'mg', 'The other user of APP1: Adobe\'s Extensible Metadata Platform.');
      var x = utf8(u, o + 4 + ns.length, len - 2 - ns.length);
      f(o + 4 + ns.length, len - 2 - ns.length, 'XMP packet', 'XML: ' + (x.match(/<[a-z]+:[A-Za-z]+>[^<]+</g) || []).slice(0, 3).map(function (s) { return s.replace(/<[^>]*>|</g, ' ').trim(); }).join(', '), 'me', 'Plain XML text: anyone can read it with a text editor. Photo apps keep the author, ratings, keywords and edit history here.');
      info.xmp = { o: o, n: len + 2, text: x };
      return true;
    }
    return false;
  };

  /* ================= RIFF: WAV and WebP ================= */
  function riff(u, form) {
    var fs = [], f = F(fs), o = 12, out = { chunks: [] };
    f(0, 4, 'RIFF signature', '"RIFF"', 'mg', 'Microsoft and IBM\'s Resource Interchange File Format (1991): a list of chunks, each a 4-letter id, a 4-byte little-endian size, then data. WAV, AVI and WebP are all RIFF.');
    f(4, 4, 'RIFF size', u32le(u, 4) + ' = file size - 8', 'ln', 'Little-endian, and it counts everything after itself.');
    f(8, 4, 'form type', '"' + ascii(u, 8, 4) + '"', 'mg', 'Which kind of RIFF file: the real type check.');
    while (o + 8 <= u.length) {
      var id = ascii(u, o, 4), n = u32le(u, o + 4), d = o + 8, c = { id: id, o: o, d: d, n: n };
      out.chunks.push(c);
      f(o, 4, '"' + id + '" chunk id', id, 'ty'); f(o + 4, 4, id.trim() + ' chunk size', n, 'ln', 'A reader that does not know a chunk id adds this size and skips it: that is how old players survive new chunks.');
      form(f, id, d, n, c, out);
      o = d + n + (n & 1);
      if (n & 1) f(d + n, 1, 'pad byte', '0', 'pd', 'Chunks start at even offsets, so an odd-sized chunk is followed by one padding byte.');
    }
    return { fields: fs, riff: out };
  }
  P.wav = function (u) {
    var r = riff(u, function (f, id, d, n, c, out) {
      if (id === 'fmt ') {
        f(d, 2, 'audio format', u16le(u, d) + (u16le(u, d) === 1 ? ' = PCM, uncompressed' : ''), 'me'); f(d + 2, 2, 'channels', u16le(u, d + 2) + (u16le(u, d + 2) === 1 ? ' = mono' : ' = stereo'), 'da');
        f(d + 4, 4, 'sample rate', u32le(u, d + 4) + ' samples per second', 'da', 'CDs use 44,100; this tiny file uses ' + u32le(u, d + 4) + ', telephone quality.');
        f(d + 8, 4, 'byte rate', u32le(u, d + 8) + ' bytes per second', 'ln', 'Sample rate x channels x bytes per sample: lets a player seek to a time.'); f(d + 12, 2, 'block align', u16le(u, d + 12) + ' bytes per sample frame', 'ln');
        f(d + 14, 2, 'bits per sample', u16le(u, d + 14), 'da', '16-bit samples are signed, from -32,768 to 32,767. (8-bit WAV samples are unsigned, centred on 128: a classic trap.)');
        out.rate = u32le(u, d + 4); out.ch = u16le(u, d + 2); out.bits = u16le(u, d + 14);
      } else if (id === 'LIST') {
        f(d, 4, 'list type', '"' + ascii(u, d, 4) + '"', 'ty', 'A LIST chunk holds more chunks. INFO is WAV\'s place for metadata.');
        var o = d + 4;
        while (o + 8 <= d + n) { var sid = ascii(u, o, 4), sn = u32le(u, o + 4); f(o, 8, sid + ' id and size', sid + ', ' + sn, 'ty', { INAM: 'INAM: the title.', IART: 'IART: the artist.', ICMT: 'a comment', ISFT: 'the software' }[sid] || ''); f(o + 8, sn, sid + ' text', printable(ascii(u, o + 8, sn).replace(/\0+$/, '')), 'me'); o += 8 + sn + (sn & 1); }
      } else if (id === 'data') {
        f(d, n, 'samples', n / 2 + ' samples, little-endian, one after another', 'da', 'No header, no compression: just the numbers. The first sample is ' + hexs(u, d, 2) + ' = ' + (u16le(u, d) << 16 >> 16) + '.');
        out.data = d; out.n = n;
      } else f(d, n, id + ' data', n + ' bytes', 'pd');
    });
    var R = r.riff;
    return { kind: 'WAV audio (RIFF)', fields: r.fields, render: function (el, data) {
      var n = R.n / 2, i, s = [], W = 600, H = 120, pts = [], zoom = [];
      for (i = 0; i < n; i++) s.push(u16le(data, R.data + 2 * i) << 16 >> 16);
      var step = Math.max(1, Math.floor(n / W));
      for (i = 0; i < n; i += step) { var lo = 0, hi = 0, k; for (k = i; k < i + step && k < n; k++) { lo = Math.min(lo, s[k]); hi = Math.max(hi, s[k]); } pts.push([i / n * W, lo, hi]); }
      var wave = pts.map(function (p) { return '<line x1="' + p[0].toFixed(1) + '" x2="' + p[0].toFixed(1) + '" y1="' + (H / 2 - p[2] / 32768 * H / 2).toFixed(1) + '" y2="' + (H / 2 - p[1] / 32768 * H / 2).toFixed(1) + '"/>'; }).join('');
      var z0 = Math.floor(n / 2), ZN = 40, zs = z0; while (zs < z0 + ZN - 1 && Math.abs(s[zs]) < 3000) zs++;
      for (i = 0; i < ZN; i++) { var x = 10 + i * (W - 20) / (ZN - 1), y = H / 2 - s[z0 + i] / 32768 * H / 2; zoom.push('<line x1="' + x.toFixed(1) + '" x2="' + x.toFixed(1) + '" y1="' + H / 2 + '" y2="' + y.toFixed(1) + '"/><circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="3"/>'); }
      el.innerHTML = '<figure><svg class="fm-wave" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="the whole waveform"><line class="ax" x1="0" x2="' + W + '" y1="' + H / 2 + '" y2="' + H / 2 + '"/><rect class="zm" x="' + (z0 / n * W).toFixed(1) + '" width="3" y="0" height="' + H + '"/>' + wave + '</svg>' +
        '<figcaption>All ' + n + ' samples: ' + (n / R.rate).toFixed(2) + ' s at ' + R.rate + ' per second. The orange mark is the stretch drawn below.</figcaption></figure>' +
        '<figure><svg class="fm-wave fm-stems" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="forty samples, one dot each"><line class="ax" x1="0" x2="' + W + '" y1="' + H / 2 + '" y2="' + H / 2 + '"/>' + zoom.join('') + '</svg>' +
        '<figcaption>' + ZN + ' samples (' + (ZN / R.rate * 1000).toFixed(0) + ' ms), one dot each: sample ' + zs + ' is the 2 bytes at offset 0x' + hx(R.data + 2 * zs, 4) + ', <code>' + hexs(data, R.data + 2 * zs, 2) + '</code> = ' + s[zs] + ' (little-endian)' + '. A speaker cone moves to each position in turn.</figcaption></figure>' +
        '<audio controls preload="none" src="' + dataURI('audio/wav', data) + '"></audio>';
    } };
  };
  P.webp = function (u) {
    var info = {}, r = riff(u, function (f, id, d, n) {
      if (id === 'VP8 ') {
        var key = !(u[d] & 1);
        f(d, 3, 'frame tag', key ? 'key frame, ' + ((u32le(u, d) & 0xffffff) >>> 5) + ' bytes of first partition' : 'inter frame', 'me', 'A WebP picture is one key frame of VP8, Google\'s video codec: lossy WebP is a one-frame video.');
        f(d + 3, 3, 'VP8 start code', '9D 01 2A', 'mg'); info.w = u16le(u, d + 6) & 0x3fff; info.h = u16le(u, d + 8) & 0x3fff;
        f(d + 6, 4, 'width and height', info.w + ' x ' + info.h, 'da', '14 bits each; the top 2 bits are a scaling hint.'); f(d + 10, n - 10, 'compressed picture', n - 10 + ' bytes', 'da', 'Blocks predicted from their neighbours, then a DCT, as in JPEG, but with smarter prediction and arithmetic coding.');
      } else if (id === 'VP8L') { f(d, 1, 'signature', '0x2F', 'mg'); var b = u32le(u, d + 1); info.w = (b & 0x3fff) + 1; info.h = ((b >>> 14) & 0x3fff) + 1; f(d + 1, 4, 'width and height', info.w + ' x ' + info.h, 'da'); f(d + 5, n - 5, 'lossless bitstream', n - 5 + ' bytes', 'da'); }
      else if (id === 'VP8X') { f(d, 4, 'feature flags', '0x' + hx(u[d]), 'me', 'Bits for ICC profile, alpha, Exif, XMP and animation.'); info.w = (u[d + 4] | u[d + 5] << 8 | u[d + 6] << 16) + 1; info.h = (u[d + 7] | u[d + 8] << 8 | u[d + 9] << 16) + 1; f(d + 4, 6, 'canvas size', info.w + ' x ' + info.h, 'da'); }
      else f(d, n, id + ' data', n + ' bytes', id === 'EXIF' || id === 'XMP ' ? 'me' : 'da');
    });
    return { kind: 'WebP image (RIFF)', fields: r.fields, info: info, img: 'image/webp' };
  };

  /* ================= MP3 ================= */
  var BR = { 1: [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320], 2: [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160] };
  var SR = { 3: [44100, 48000, 32000], 2: [22050, 24000, 16000], 0: [11025, 12000, 8000] };
  function syncsafe(u, o) { return (u[o] & 127) << 21 | (u[o + 1] & 127) << 14 | (u[o + 2] & 127) << 7 | (u[o + 3] & 127); }
  P.mp3 = function (u) {
    var fs = [], f = F(fs), o = 0, frames = [], tags = {}, end = u.length;
    if (ascii(u, 0, 3) === 'ID3') {
      var sz = syncsafe(u, 6), e = 10 + sz;
      f(0, 3, 'ID3v2 signature', '"ID3"', 'mg', 'Not part of MP3 at all: a tag stuck on the front. MPEG audio has no place for a title, so ID3 added one.');
      f(3, 2, 'ID3 version', '2.' + u[3] + '.' + u[4], 'me'); f(5, 1, 'flags', '0x' + hx(u[5]), 'me');
      f(6, 4, 'tag size', sz + ' (syncsafe)', 'ln', 'Syncsafe: 7 bits per byte, the top bit always 0, so the size can never look like the FF Ex sync of an audio frame.');
      o = 10;
      while (o + 10 <= e && u[o]) {
        var id = ascii(u, o, 4), n = u32be(u, o + 4), txt = id[0] === 'T' ? printable(utf8(u, o + 11, n - 1).replace(/\0+$/, '')) : n + ' bytes';
        f(o, 10, id + ' frame header', id + ', ' + n + ' bytes', 'ty', { TIT2: 'TIT2: the title.', TPE1: 'TPE1: the artist.', TSSE: 'TSSE: the encoder settings.', TALB: 'TALB: the album.' }[id] || '');
        f(o + 10, n, id + ' text', txt, 'me', id[0] === 'T' ? 'The first byte says how the text is encoded (0 = Latin-1, 1 = UTF-16).' : '');
        tags[id] = txt; o += 10 + n;
      }
      if (o < e) f(o, e - o, 'ID3 padding', e - o + ' zero bytes', 'pd', 'Room to edit tags later without rewriting the whole file.');
      o = e;
    }
    if (u.length >= 128 && ascii(u, u.length - 128, 3) === 'TAG') end = u.length - 128;
    while (o + 4 <= end) {
      if (u[o] !== 0xff || (u[o + 1] & 0xe0) !== 0xe0) { o++; continue; }
      var v = (u[o + 1] >> 3) & 3, lay = (u[o + 1] >> 1) & 3, bi = u[o + 2] >> 4, si = (u[o + 2] >> 2) & 3, pad = (u[o + 2] >> 1) & 1, mode = u[o + 3] >> 6;
      if (lay !== 1 || bi === 0 || bi === 15 || si === 3 || v === 1) { o++; continue; }
      var br = BR[v === 3 ? 1 : 2][bi], sr = SR[v][si], len = Math.floor((v === 3 ? 144 : 72) * br * 1000 / sr) + pad;
      var side = v === 3 ? (mode === 3 ? 17 : 32) : (mode === 3 ? 9 : 17), tagat = o + 4 + side, info = ascii(u, tagat, 4);
      var k = frames.length + 1, isInfo = info === 'Info' || info === 'Xing';
      f(o, 4, 'frame ' + k + ' header', 'MPEG-' + (v === 3 ? '1' : v === 2 ? '2' : '2.5') + ' layer III, ' + br + ' kbit/s, ' + sr + ' Hz, ' + (mode === 3 ? 'mono' : 'stereo') + (pad ? ', padded' : ''), 'mg',
        'Every frame starts with 11 set bits (FF Ex), the sync word, so a player can start anywhere, even mid-stream on a radio, and find the next frame. The rest of the header gives what it needs to compute the frame length: ' + (v === 3 ? 144 : 72) + ' x bit rate / sample rate' + (pad ? ' + 1 padding byte' : '') + ' = ' + len + ' bytes.');
      if (isInfo) f(o + 4, len - 4, 'frame ' + k + ': "' + info + '" tag', 'silent frame carrying the encoder\'s summary', 'me', 'LAME puts a header in the first frame\'s audio space: the number of frames and bytes, and a seek table, so a player can show the length without reading the whole file. A player that does not know it plays a frame of silence.');
      else f(o + 4, len - 4, 'frame ' + k + ' audio', len - 4 + ' bytes: side information, then Huffman-coded frequencies', 'da', 'Each frame holds ' + (v === 3 ? 1152 : 576) + ' samples (' + ((v === 3 ? 1152 : 576) / sr * 1000).toFixed(0) + ' ms), stored as frequencies rather than a waveform: MP3, like JPEG, throws away what people barely notice.');
      frames.push({ o: o, n: len, br: br, sr: sr, info: isInfo });
      o += len;
    }
    if (end < u.length) {
      var t = end;
      f(t, 3, 'ID3v1 signature', '"TAG"', 'mg', 'The older tag, from 1996: the last 128 bytes, fixed fields, found by reading backwards from the end. Tagged at both ends, like this file, is common.');
      f(t + 3, 30, 'ID3v1 title', printable(ascii(u, t + 3, 30).replace(/\0+$/, '')), 'me', '30 bytes, padded with zeros: longer titles are cut.'); f(t + 33, 30, 'ID3v1 artist', printable(ascii(u, t + 33, 30).replace(/\0+$/, '')), 'me');
      f(t + 63, 30, 'ID3v1 album', printable(ascii(u, t + 63, 30).replace(/\0+$/, '')) || '(empty)', 'me'); f(t + 93, 4, 'ID3v1 year', printable(ascii(u, t + 93, 4).replace(/\0+$/, '')) || '(empty)', 'me');
      f(t + 97, 30, 'ID3v1 comment and track', '', 'me'); f(t + 127, 1, 'ID3v1 genre', u[t + 127] + (u[t + 127] === 255 ? ' = none' : ''), 'me', 'An index into a fixed list of 80 (later 192) genres.');
    }
    fs.sort(function (a, b) { return a.o - b.o; });
    return { kind: 'MP3 audio (MPEG-1/2 layer III)', fields: fs, render: function (el, data) {
      var total = data.length, bar = frames.map(function (fr, i) { return '<span class="' + (fr.info ? 'me' : 'da') + '" style="flex:' + fr.n + '" title="frame ' + (i + 1) + ': ' + fr.n + ' bytes">' + (i + 1) + '</span>'; }).join('');
      var head = frames.length ? frames[0].o : 0, tail = total - (end < total ? 128 : 0);
      el.innerHTML = '<div class="fm-strip" role="img" aria-label="the file from start to end"><span class="ti" style="flex:' + head + '">ID3v2</span>' + bar + (end < total ? '<span class="ti" style="flex:128">ID3v1</span>' : '') + '</div>' +
        '<p class="fm-note">' + frames.length + ' frames between ' + kb(head) + ' of tags at the start' + (end < total ? ' and 128 bytes at the end' : '') + '. Each frame is ' + frames[frames.length - 1].n + ' or so bytes and stands alone: cut an MP3 anywhere and it still plays from the next sync word. Bytes ' + head + ' to ' + tail + ' are the audio.</p>' +
        '<audio controls preload="none" src="' + dataURI('audio/mpeg', data) + '"></audio>';
    } };
  };

  /* ================= MP4: boxes ================= */
  var CONTAINERS = { moov: 1, trak: 1, mdia: 1, minf: 1, stbl: 1, dinf: 1, edts: 1, udta: 1, ilst: 1, mvex: 1, moof: 1, traf: 1 };
  var BOXN = { ftyp: 'file type', moov: 'movie: the index', mvhd: 'movie header', trak: 'track', tkhd: 'track header', mdia: 'media', mdhd: 'media header', hdlr: 'handler',
    minf: 'media information', vmhd: 'video media header', dinf: 'data information', dref: 'data references', stbl: 'sample table', stsd: 'sample descriptions', stts: 'time to sample',
    stss: 'sync samples (key frames)', stsc: 'sample to chunk', stsz: 'sample sizes', stco: 'chunk offsets', edts: 'edit list', elst: 'edits', udta: 'user data', meta: 'metadata', ilst: 'item list', mdat: 'media data', free: 'free space' };
  function mac1904(s) { return new Date((s - 2082844800) * 1000).toISOString().slice(0, 19).replace('T', ' ') + ' UTC'; }
  P.mp4 = function (u) {
    var fs = [], f = F(fs), tree = [], samples = { sizes: [], chunks: [], sync: null, perChunk: [] }, info = {};
    function boxes(o, end, depth, list) {
      while (o + 8 <= end) {
        var size = u32be(u, o), type = ascii(u, o + 4, 4), hl = 8;
        if (size === 1) { size = u64be(u, o + 8); hl = 16; } else if (size === 0) size = end - o;
        if (size < hl || o + size > end) break;
        var b = { type: type, o: o, n: size, depth: depth, kids: [] };
        list.push(b);
        f(o, 4, type + ' size', size, 'ln', 'Every box starts with its own size (big-endian, including these 8 bytes) and a 4-letter type: a reader that does not know the type jumps over it.');
        f(o + 4, 4, type + ' type', '"' + type + '"' + (BOXN[type] ? ' = ' + BOXN[type] : ''), 'ty', type === 'ftyp' ? 'Always first: this is what `file` checks, at offset 4.' : '');
        var d = o + hl, n = size - hl;
        if (CONTAINERS[type]) boxes(d, o + size, depth + 1, b.kids);
        else if (type === 'meta') { f(d, 4, 'meta version and flags', '', 'me'); boxes(d + 4, o + size, depth + 1, b.kids); }
        else leaf(type, d, n, b);
        o += size;
      }
    }
    function leaf(t, d, n, b) {
      var v = u[d], i;
      if (t === 'ftyp') { var br = []; for (i = 8; i < n; i += 4) br.push(ascii(u, d + i, 4)); f(d, 4, 'major brand', '"' + ascii(u, d, 4) + '"', 'mg', 'isom is plain ISO media; M4A is iTunes audio, qt   is a QuickTime .mov, heic a HEIC photo: the same box format holds all of them.'); f(d + 4, 4, 'minor version', u32be(u, d + 4), 'me'); f(d + 8, n - 8, 'compatible brands', br.join(', '), 'me', 'Any reader that understands one of these can play the file.'); }
      else if (t === 'mvhd' || t === 'mdhd') {
        var w = v === 1 ? 8 : 4, ct = v === 1 ? u64be(u, d + 4) : u32be(u, d + 4), ts = u32be(u, d + 4 + 2 * w), du = v === 1 ? u64be(u, d + 8 + 2 * w) : u32be(u, d + 8 + 2 * w);
        f(d, 4, t + ' version and flags', v, 'me'); f(d + 4, 2 * w, 'creation and modification time', ct ? mac1904(ct) : '0 (not set)', 'me', 'Seconds since 1 January 1904, the classic Mac OS epoch: MP4 grew out of Apple\'s QuickTime. Phones fill it in; it is one more "when".');
        f(d + 4 + 2 * w, 4, 'time scale', ts + ' units per second', 'me', 'All times in this box count in these units.'); f(d + 8 + 2 * w, w, 'duration', du + ' = ' + (du / ts).toFixed(2) + ' s', 'da');
        if (t === 'mvhd') info.dur = du / ts;
        if (n > 12 + 3 * w) f(d + 12 + 3 * w, n - 12 - 3 * w, t + ' rest', t === 'mvhd' ? 'rate, volume, a 3 x 3 display matrix, next track id' : 'language, quality', 'me');
      } else if (t === 'tkhd') { var w2 = v === 1 ? 8 : 4, off = d + 4 + 2 * w2; f(d, 4, 'tkhd version and flags', v + ', flags ' + (u32be(u, d) & 0xffffff), 'me', 'Flag 1 = enabled.'); f(off, 4, 'track id', u32be(u, off), 'ty'); f(d + n - 8, 8, 'display width and height', (u32be(u, d + n - 8) / 65536) + ' x ' + (u32be(u, d + n - 4) / 65536), 'da', 'Fixed-point 16.16 numbers.'); f(off + 4, d + n - 8 - off - 4, 'tkhd rest', 'duration, layer, volume, matrix', 'me'); }
      else if (t === 'hdlr') { f(d, 8, 'hdlr version, flags, pre-defined', '', 'me'); f(d + 8, 4, 'handler type', '"' + ascii(u, d + 8, 4) + '"', 'ty', 'vide video, soun sound, mdir metadata.'); f(d + 12, n - 12, 'handler name', printable(ascii(u, d + 24, n - 24).replace(/\0+$/, '')) || '(empty)', 'me'); }
      else if (t === 'stsd') { var e = d + 8, ce = ascii(u, e + 4, 4); f(d, 8, 'stsd version and count', u32be(u, d + 4) + ' description', 'ln'); f(e, 8, 'codec entry size and type', '"' + ce + '"' + (ce === 'avc1' ? ' = H.264' : ce === 'hvc1' || ce === 'hev1' ? ' = HEVC' : ce === 'mp4a' ? ' = AAC audio' : ''), 'ty', 'The codec. The box format does not care what is inside the samples.'); if (ce === 'avc1') { info.w = u16be(u, e + 32); info.h = u16be(u, e + 34); f(e + 32, 4, 'coded width and height', info.w + ' x ' + info.h, 'da'); } f(e + 8, d + n - e - 8, 'codec configuration', 'for H.264: the avcC box with the SPS and PPS the decoder needs first', 'me'); }
      else if (t === 'stts') { f(d, 8, 'stts version and entries', u32be(u, d + 4), 'ln'); for (i = 0; i < u32be(u, d + 4); i++) f(d + 8 + 8 * i, 8, 'sample count, duration', u32be(u, d + 8 + 8 * i) + ' samples x ' + u32be(u, d + 12 + 8 * i) + ' units', 'da', 'Run-length coded: every frame here lasts the same time.'); }
      else if (t === 'stss') { var ns = u32be(u, d + 4); samples.sync = []; for (i = 0; i < ns; i++) samples.sync.push(u32be(u, d + 8 + 4 * i)); f(d, 8, 'stss version and entries', ns, 'ln'); f(d + 8, 4 * ns, 'key frame numbers', samples.sync.join(', '), 'da', 'Frames a player can start decoding from. The others only store what changed since the frame before.'); }
      else if (t === 'stsc') { var nc = u32be(u, d + 4); f(d, 8, 'stsc version and entries', nc, 'ln'); for (i = 0; i < nc; i++) { samples.perChunk.push([u32be(u, d + 8 + 12 * i), u32be(u, d + 12 + 12 * i)]); f(d + 8 + 12 * i, 12, 'first chunk, samples per chunk, description', u32be(u, d + 8 + 12 * i) + ', ' + u32be(u, d + 12 + 12 * i) + ', ' + u32be(u, d + 16 + 12 * i), 'da', 'Samples are grouped in chunks; this says how many go in each.'); } }
      else if (t === 'stsz') { var cnt = u32be(u, d + 8), fix = u32be(u, d + 4); f(d, 12, 'stsz version, fixed size, count', (fix || 'varies') + ', ' + cnt + ' samples', 'ln'); for (i = 0; i < cnt; i++) samples.sizes.push(fix || u32be(u, d + 12 + 4 * i)); if (!fix) f(d + 12, 4 * cnt, 'sample sizes', samples.sizes.join(', ') + ' bytes', 'ln', 'One size per frame: the key frame is the big one.'); }
      else if (t === 'stco') { var cc = u32be(u, d + 4); f(d, 8, 'stco version and entries', cc, 'ln'); for (i = 0; i < cc; i++) samples.chunks.push(u32be(u, d + 8 + 4 * i)); f(d + 8, 4 * cc, 'chunk offsets', samples.chunks.map(function (x) { return '0x' + hx(x, 4); }).join(', '), 'pt', 'Absolute file offsets, pointing into mdat. moov is only an index: the frames themselves are in mdat.'); }
      else if (t === 'mdat') { f(d, n, 'media data', n + ' bytes of encoded frames, back to back', 'da', 'No structure of its own: without the sample table in moov a player cannot tell where one frame ends. That is why a recording cut off before moov was written will not play, and why "fast start" moves moov to the front for streaming.'); info.mdat = { o: d, n: n }; }
      else if (t === 'elst') f(d, n, 'edit list', 'play the media from time ' + (v === 1 ? u64be(u, d + 16) : u32be(u, d + 12 + 4)), 'me');
      else if (u32be(u, d - 4) === 0xa96e616d || t === '©nam' || t.charCodeAt(0) === 0xa9) f(d, n, t + ' item', printable(utf8(u, d + 16, n - 16)), 'me', 'iTunes-style metadata: ©nam is the title.');
      else if (n > 0) f(d, n, t + ' data', n + ' bytes', t === 'free' ? 'pd' : 'me');
    }
    boxes(0, u.length, 0, tree);
    // sample offsets: walk chunks with the sample-to-chunk runs
    var offs = [], si = 0;
    samples.chunks.forEach(function (c, ci) {
      var per = 1; samples.perChunk.forEach(function (r) { if (ci + 1 >= r[0]) per = r[1]; });
      for (var k = 0; k < per && si < samples.sizes.length; k++, si++) { offs.push({ o: c, n: samples.sizes[si], key: !samples.sync || samples.sync.indexOf(si + 1) >= 0 }); c += samples.sizes[si]; }
    });
    fs.sort(function (a, b) { return a.o - b.o || b.n - a.n; });
    return { kind: 'MP4 video (ISO base media file)', fields: fs, tree: tree, render: function (el, data) {
      function row(b) { return '<li><code>' + esc(b.type) + '</code> <span class="fm-dim">' + b.n + ' B' + (BOXN[b.type] ? ' · ' + esc(BOXN[b.type]) : '') + '</span>' + (b.kids.length ? '<ul>' + b.kids.map(row).join('') + '</ul>' : '') + '</li>'; }
      var md = info.mdat, frames = md ? offs.map(function (s, i) { return '<span class="' + (s.key ? 'key' : 'da') + '" style="flex:' + s.n + '" title="frame ' + (i + 1) + ': ' + s.n + ' bytes at 0x' + hx(s.o, 4) + (s.key ? ', key frame' : '') + '">' + (i + 1) + '</span>'; }).join('') : '';
      el.innerHTML = '<div class="fm-boxes"><ul class="fm-tree">' + tree.map(row).join('') + '</ul></div>' +
        (md ? '<p class="fm-note">Inside <code>mdat</code>, where <code>stco</code> and <code>stsz</code> say the frames are (green: key frame):</p><div class="fm-strip">' + frames + '</div>' : '') +
        '<video class="fm-vid" controls loop muted playsinline preload="metadata" src="' + dataURI('video/mp4', data) + '"></video><p class="fm-note fm-vidmsg" hidden>This browser cannot decode H.264 (some open-source builds leave it out). Safari, Chrome and Edge play it.</p>';
      var vEl = el.querySelector('video'); vEl.addEventListener('error', function () { el.querySelector('.fm-vidmsg').hidden = false; });
    } };
  };

  /* ================= tar ================= */
  function oct(u, o, n) { var s = ascii(u, o, n).replace(/[\0 ]+$/, '').trim(); return s ? parseInt(s, 8) : 0; }
  P.tar = function (u) {
    var fs = [], f = F(fs), o = 0, list = [], zeros = 0;
    while (o + 512 <= u.length) {
      var blank = true, i; for (i = 0; i < 512; i++) if (u[o + i]) { blank = false; break; }
      if (blank) { f(o, 512, 'end-of-archive block ' + (++zeros), '512 zero bytes', 'pd', 'Two blocks of zeros end the archive. GNU tar also pads the file to a multiple of 10,240 bytes (a "record", from tape drives); this sample does not.'); o += 512; continue; }
      var name = ascii(u, o, 100).replace(/\0.*$/, ''), size = oct(u, o + 124, 12), sum = 0, stored = oct(u, o + 148, 8), mode = oct(u, o + 100, 8), mt = oct(u, o + 136, 12);
      for (i = 0; i < 512; i++) sum += i >= 148 && i < 156 ? 32 : u[o + i];
      var prefix = ascii(u, o + 345, 155).replace(/\0.*$/, ''), full = (prefix ? prefix + '/' : '') + name;
      f(o, 100, 'file name', name, 'da', 'Fixed 100 bytes, padded with zeros. Longer paths spill into the prefix field.');
      f(o + 100, 8, 'mode', ascii(u, o + 100, 7) + ' (octal) = ' + permStr(mode), 'me', 'Numbers in tar are text: octal digits in ASCII, ended by a zero or a space. A design from 1979 that any machine could read.');
      f(o + 108, 16, 'owner and group ids', oct(u, o + 108, 8) + ', ' + oct(u, o + 116, 8), 'me');
      f(o + 124, 12, 'size', ascii(u, o + 124, 11) + ' (octal) = ' + size + ' bytes', 'ln', 'Eleven octal digits: at most 8 GiB. Bigger files need an extension.');
      f(o + 136, 12, 'modification time', ascii(u, o + 136, 11) + ' (octal) = ' + new Date(mt * 1000).toISOString().slice(0, 16).replace('T', ' ') + ' UTC', 'me', 'Unix time in octal.');
      f(o + 148, 8, 'header checksum', ascii(u, o + 148, 6) + ' = ' + stored + (stored === sum ? ' (correct)' : ' (wrong: expected ' + sum + ')'), 'ck', 'The sum of all 512 header bytes, counting these 8 as spaces. Simple, but it catches a misaligned read.');
      f(o + 156, 1, 'type flag', '"' + ascii(u, o + 156, 1) + '"' + ({ '0': ' = regular file', '5': ' = directory', '2': ' = symbolic link' }[ascii(u, o + 156, 1)] || ''), 'ty');
      f(o + 157, 100, 'link target', '(none)', 'pd'); f(o + 257, 6, 'magic', '"ustar\\0"', 'mg', 'At offset 257, not 0: `file` finds tar archives by looking here.'); f(o + 263, 2, 'version', '"00"', 'me');
      f(o + 265, 64, 'owner and group names', ascii(u, o + 265, 32).replace(/\0.*$/, '') + ' / ' + ascii(u, o + 297, 32).replace(/\0.*$/, ''), 'me', 'Names as well as numbers, so another machine can map them to its own users. Archives leak user names this way.');
      f(o + 329, 16, 'device numbers', '', 'pd'); f(o + 345, 155, 'name prefix', prefix || '(empty)', 'pd'); f(o + 500, 12, 'padding to 512', '', 'pd');
      var d = o + 512, pad = (512 - size % 512) % 512;
      if (size) f(d, size, 'contents of ' + full, printable(ascii(u, d, Math.min(size, 60))), 'cd', 'Stored as is: tar does not compress. `tar -czf` pipes this whole stream through gzip.');
      if (pad) f(d + size, pad, 'padding', pad + ' zero bytes, up to the next 512-byte boundary', 'pd');
      list.push(permStr(mode, ascii(u, o + 156, 1)) + ' ' + ascii(u, o + 265, 32).replace(/\0.*$/, '') + '/' + ascii(u, o + 297, 32).replace(/\0.*$/, '') + ' ' + String(size).padStart(5) + ' ' + new Date(mt * 1000).toISOString().slice(0, 16).replace('T', ' ') + ' ' + full);
      o = d + size + pad;
    }
    return { kind: 'tar archive (POSIX ustar)', fields: fs, render: function (el) { el.innerHTML = term('tar -tvf notes.tar', list.join('\n')) + '<p class="fm-note">Header, contents, header, contents: a tar file is the files laid end to end, each behind a 512-byte label. There is no index, so listing a big archive means reading all of it, and a damaged header only loses one file.</p>'; } };
  };
  function permStr(m, t) { var s = t === '5' ? 'd' : '-', k = 'rwxrwxrwx', i; for (i = 0; i < 9; i++) s += m & (1 << (8 - i)) ? k[i] : '-'; return s; }

  /* ================= .docx: a ZIP of XML ================= */
  P.docx = function (u) {
    var r = P.zip(u);
    r.kind = 'Word document (.docx): a ZIP of XML parts';
    r.render = function (el, data) {
      el.innerHTML = term('unzip -l report.docx', r.entries.map(function (e) { return String(e.usize).padStart(6) + '  ' + e.name; }).join('\n')) + '<div data-parts><p class="fm-dim">unpacking…</p></div>';
      Promise.all(r.entries.map(function (e) { return e.method === 8 ? X.inflate(data.subarray(e.data, e.data + e.csize), 'deflate-raw') : Promise.resolve(data.subarray(e.data, e.data + e.csize)); })).then(function (outs) {
        var by = {}; r.entries.forEach(function (e, i) { by[e.name] = outs[i] ? utf8(outs[i], 0, outs[i].length) : null; });
        var doc = by['word/document.xml'], core = by['docProps/core.xml'], box = el.querySelector('[data-parts]');
        if (!doc) { box.innerHTML = '<p class="fm-note">This browser cannot decompress here.</p>'; return; }
        var paras = doc.split('</w:p>').map(function (p) { return (p.match(/<w:t[^>]*>[^<]*<\/w:t>/g) || []).map(function (t) { return t.replace(/<[^>]+>/g, ''); }).join(''); }).filter(Boolean);
        var meta = core ? ['dc:title', 'dc:creator', 'cp:lastModifiedBy', 'dcterms:created'].map(function (k) { var m = new RegExp('<' + k + '[^>]*>([^<]*)<').exec(core); return m ? '<tr><th><code>' + k + '</code></th><td>' + esc(m[1]) + '</td></tr>' : ''; }).join('') : '';
        box.innerHTML = '<p class="fm-note">Inflate <code>word/document.xml</code> and keep the text of the <code>&lt;w:t&gt;</code> elements:</p><div class="fm-docx">' + paras.map(function (p) { return '<p>' + esc(p) + '</p>'; }).join('') + '</div>' +
          (meta ? '<p class="fm-note"><code>docProps/core.xml</code> names the people who wrote and last saved it: </p><table class="fm-kv">' + meta + '</table>' : '');
      });
    };
    return r;
  };

  /* ================= macOS: binary property list ================= */
  P.bplist = function (u) {
    var fs = [], f = F(fs), L = u.length, t = L - 32, osz = u[t + 6], rsz = u[t + 7], nobj = u64be(u, t + 8), top = u64be(u, t + 16), ot = u64be(u, t + 24), offs = [], i, objs = {};
    f(0, 8, 'magic and version', '"bplist00"', 'mg', 'Apple\'s binary property list. `plutil -convert xml1` turns it into the XML you can read; macOS writes this form because it is smaller and faster to load.');
    for (i = 0; i < nobj; i++) offs.push(readN(u, ot + i * osz, osz));
    function readN(u, o, n) { var v = 0, k; for (k = 0; k < n; k++) v = v * 256 + u[o + k]; return v; }
    function obj(k) {
      if (objs[k]) return objs[k];
      var o = offs[k], m = u[o], hi = m >> 4, lo = m & 15, cnt = lo, p = o + 1, ob = { k: k, o: o };
      if (lo === 15 && hi !== 0 && hi !== 1 && hi !== 2 && hi !== 3) { var ib = 1 << (u[p] & 15); cnt = readN(u, p + 1, ib); p += 1 + ib; }
      if (hi === 0) { ob.t = m === 9 ? 'true' : m === 8 ? 'false' : 'null'; ob.n = 1; ob.v = ob.t; }
      else if (hi === 1) { var nb = 1 << lo; ob.t = 'integer'; ob.v = readN(u, p, nb); ob.n = 1 + nb; }
      else if (hi === 5) { ob.t = 'string'; ob.v = ascii(u, p, cnt); ob.n = p - o + cnt; }
      else if (hi === 6) { ob.t = 'string'; ob.v = ''; for (i = 0; i < cnt; i++) ob.v += String.fromCharCode(u16be(u, p + 2 * i)); ob.n = p - o + 2 * cnt; ob.utf16 = 1; }
      else if (hi === 0xa) { ob.t = 'array'; ob.refs = []; for (i = 0; i < cnt; i++) ob.refs.push(readN(u, p + i * rsz, rsz)); ob.n = p - o + cnt * rsz; }
      else if (hi === 0xd) { ob.t = 'dict'; ob.keys = []; ob.refs = []; for (i = 0; i < cnt; i++) { ob.keys.push(readN(u, p + i * rsz, rsz)); ob.refs.push(readN(u, p + (cnt + i) * rsz, rsz)); } ob.n = p - o + 2 * cnt * rsz; }
      else if (hi === 4) { ob.t = 'data'; ob.v = cnt + ' bytes'; ob.n = p - o + cnt; }
      else if (hi === 2) { ob.t = 'real'; ob.n = 1 + (1 << lo); ob.v = '(real)'; }
      else if (hi === 3) { ob.t = 'date'; ob.n = 9; ob.v = '(date)'; }
      else { ob.t = 'marker 0x' + hx(m); ob.n = 1; }
      ob.m = m; ob.cnt = cnt; ob.hdr = p - o;
      objs[k] = ob; return ob;
    }
    for (i = 0; i < nobj; i++) {
      var ob = obj(i), desc = ob.t === 'dict' ? 'dict of ' + ob.cnt + ': keys are objects ' + ob.keys.join(', ') + ', values ' + ob.refs.join(', ') : ob.t === 'array' ? 'array of ' + ob.cnt + ': objects ' + ob.refs.join(', ') : ob.t + ' ' + JSON.stringify(ob.v);
      f(ob.o, ob.hdr || 1, 'object ' + i + ' marker', '0x' + hx(ob.m) + ': ' + ob.t + (ob.cnt !== undefined && /string|array|dict|data/.test(ob.t) ? ', ' + ob.cnt + (ob.t === 'dict' ? ' pairs' : ob.t === 'array' ? ' items' : ' characters') : ''), 'ty', 'One byte: the high 4 bits are the type (5 ASCII string, A array, D dict, 0 booleans), the low 4 bits the length when it is under 15.');
      if (ob.n > (ob.hdr || 1)) f(ob.o + ob.hdr, ob.n - ob.hdr, 'object ' + i + (ob.t === 'dict' || ob.t === 'array' ? ' references' : ' value'), desc, ob.t === 'dict' || ob.t === 'array' ? 'pt' : 'da', ob.t === 'dict' || ob.t === 'array' ? 'Containers hold object numbers, not objects: one byte each here. A string used twice is stored once.' : '');
    }
    f(ot, nobj * osz, 'offset table', nobj + ' offsets, ' + osz + ' byte' + (osz > 1 ? 's' : '') + ' each: ' + offs.map(function (x) { return x; }).join(', '), 'pt', 'Step 2: object number n starts at the n-th offset in this table.');
    f(t, 6, 'trailer: unused', '', 'pd'); f(t + 6, 2, 'trailer: offset and reference sizes', osz + ', ' + rsz + ' bytes', 'ln', 'Step 1. A reader starts here, in the last 32 bytes, like a ZIP reader: the sizes let small files use 1-byte numbers.');
    f(t + 8, 8, 'trailer: number of objects', nobj, 'ln'); f(t + 16, 8, 'trailer: top object', top, 'pt', 'Step 3: decoding starts at this object, usually the root dict.'); f(t + 24, 8, 'trailer: offset table offset', '0x' + hx(ot), 'pt');
    fs.sort(function (a, b) { return a.o - b.o; });
    function xml(k, ind) {
      var ob = obj(k), sp = new Array(ind + 1).join('  ');
      if (ob.t === 'dict') return sp + '<dict>\n' + ob.keys.map(function (kk, j) { return sp + '  <key>' + esc(obj(kk).v) + '</key>\n' + xml(ob.refs[j], ind + 1); }).join('') + sp + '</dict>\n';
      if (ob.t === 'array') return sp + '<array>\n' + ob.refs.map(function (r) { return xml(r, ind + 1); }).join('') + sp + '</array>\n';
      if (ob.t === 'true' || ob.t === 'false') return sp + '<' + ob.t + '/>\n';
      return sp + '<' + ob.t + '>' + esc(String(ob.v)) + '</' + ob.t + '>\n';
    }
    return { kind: 'binary property list (macOS, iOS)', fields: fs, render: function (el) {
      el.innerHTML = '<div class="fm-term"><b>$ plutil -convert xml1 -o - lab.api.plist</b>\n' + esc('<?xml version="1.0" encoding="UTF-8"?>\n<plist version="1.0">\n') + esc(xml(top, 0)) + esc('</plist>') + '</div><p class="fm-note">' + L + ' bytes as binary; the XML above is about four times longer. Same data, so <code>launchd</code> reads either.</p>';
    } };
  };

  /* ================= macOS: universal (fat) Mach-O ================= */
  var CPU = { 7: 'i386 (32-bit Intel)', 0x01000007: 'x86_64 (64-bit Intel)', 12: 'arm (32-bit)', 0x0100000c: 'arm64 (Apple silicon)', 18: 'ppc' };
  P.fat = function (u) {
    var fs = [], f = F(fs), n = u32be(u, 4), i, slices = [];
    f(0, 4, 'magic', 'CA FE BA BE (big-endian, always)', 'mg', 'Java class files start with the same four bytes. Tools tell them apart by the next number: a fat file has a small architecture count, a class file a version of 45 or more.');
    f(4, 4, 'number of architectures', n, 'ln', 'Unlike the slices inside, this header is always big-endian.');
    for (i = 0; i < n; i++) {
      var e = 8 + 20 * i, ct = u32be(u, e) | 0, off = u32be(u, e + 8), sz = u32be(u, e + 12), al = u32be(u, e + 16);
      f(e, 4, 'slice ' + (i + 1) + ' CPU type', '0x' + hx(ct >>> 0, 8) + ' = ' + (CPU[ct >>> 0] || '?'), 'ty', 'The loader picks the slice for the CPU it runs on; a Mac with Apple silicon picks arm64.');
      f(e + 4, 4, 'slice ' + (i + 1) + ' CPU subtype', u32be(u, e + 4), 'ty'); f(e + 8, 4, 'slice ' + (i + 1) + ' offset', '0x' + hx(off), 'pt'); f(e + 12, 4, 'slice ' + (i + 1) + ' size', sz, 'ln');
      f(e + 16, 4, 'slice ' + (i + 1) + ' alignment', '2^' + al + ' = ' + Math.pow(2, al), 'me', 'Real files align slices to 4 KiB or 16 KiB so each can be mapped straight into memory pages; this sample uses 32 bytes to stay small.');
      slices.push({ ct: ct >>> 0, off: off, sz: sz, al: al });
    }
    var last = 8 + 20 * n;
    slices.forEach(function (s, k) {
      if (s.off > last) f(last, s.off - last, 'alignment padding', s.off - last + ' zero bytes', 'pd');
      var sub = u.subarray(s.off, s.off + s.sz);
      if (u32le(sub, 0) === 0xfeedface) { P.macho(sub).fields.forEach(function (x) { var c = {}; for (var key in x) c[key] = x[key]; c.o += s.off; c.name = 'slice ' + (k + 1) + ': ' + c.name; fs.push(c); }); }
      else if (u32le(sub, 0) === 0xfeedfacf) {
        f(s.off, 4, 'slice ' + (k + 1) + ': magic', 'CF FA ED FE = 0xFEEDFACF, 64-bit', 'mg'); f(s.off + 4, 8, 'slice ' + (k + 1) + ': CPU type and subtype', CPU[u32le(sub, 4)] || '?', 'ty');
        f(s.off + 12, 4, 'slice ' + (k + 1) + ': file type', u32le(sub, 12) + ' = executable', 'ty'); f(s.off + 16, 8, 'slice ' + (k + 1) + ': load commands', u32le(sub, 16) + ' commands, ' + u32le(sub, 20) + ' bytes', 'ln', 'None: this slice is a header only, enough for `lipo` and `file` to list it, not a program.');
        f(s.off + 24, 8, 'slice ' + (k + 1) + ': flags and reserved', '0x' + hx(u32le(sub, 24), 8) + ' (PIE)', 'me');
      }
      last = s.off + s.sz;
    });
    fs.sort(function (a, b) { return a.o - b.o; });
    return { kind: 'universal binary (Mach-O fat file)', fields: fs, render: function (el) {
      el.innerHTML = term('lipo -detailed_info universal', 'Fat header in: universal\nfat_magic 0xcafebabe\nnfat_arch ' + n + slices.map(function (s) { return '\narchitecture ' + (s.ct === 7 ? 'i386' : 'arm64') + '\n    offset ' + s.off + '\n    size ' + s.sz + '\n    align 2^' + s.al + ' (' + Math.pow(2, s.al) + ')'; }).join('')) +
        '<p class="fm-note">Two complete programs in one file, one per CPU. <code>lipo -thin arm64</code> cuts one out; <code>file /usr/bin/*</code> shows that Apple\'s own tools ship as universal binaries for Intel and Apple silicon.</p>';
    } };
  };

  /* ================= macOS: xar (flat .pkg installers) ================= */
  P.xar = function (u) {
    var fs = [], f = F(fs), hs = u16be(u, 4), tc = u64be(u, 8), tu = u64be(u, 16), alg = u32be(u, 24), heap = hs + tc;
    f(0, 4, 'magic', '"xar!"', 'mg', 'The eXtensible ARchive format. A macOS installer package (.pkg) is a xar archive holding a Distribution script, a Bom (bill of materials) and a Payload.');
    f(4, 2, 'header size', hs, 'ln'); f(6, 2, 'version', u16be(u, 6), 'me');
    f(8, 8, 'table of contents, compressed', tc + ' bytes', 'ln'); f(16, 8, 'table of contents, uncompressed', tu + ' bytes', 'ln');
    f(24, 4, 'checksum algorithm', alg + ({ 0: ' = none', 1: ' = SHA-1', 2: ' = MD5', 3: ' = other (named in the TOC)' }[alg] || ''), 'me');
    f(hs, 2, 'zlib header', hexs(u, hs, 2), 'me'); f(hs + 2, tc - 2, 'table of contents (zlib)', 'compressed XML: names, sizes, owners, offsets into the heap', 'pt', 'Step 1: inflate this to learn where every file is. All offsets count from the start of the heap, right after it.');
    var sum = X.sha1states(u.subarray(hs, hs + tc)).digest, stored = hexs(u, heap, 20).replace(/ /g, '');
    f(heap, 20, 'heap: TOC checksum', stored + (sum === stored ? ' (matches SHA-1 of the TOC)' : ' (does NOT match: ' + sum + ')'), 'ck', 'The SHA-1 of the compressed table of contents. A signed package signs this checksum, and the TOC holds a checksum of every file: one signature covers everything.');
    f(heap + 20, u.length - heap - 20, 'heap: file data', printable(ascii(u, heap + 20, u.length - heap - 20)), 'cd', 'Step 2: the bytes of hello.txt, at heap offset 20.');
    return { kind: 'xar archive (macOS .pkg container)', fields: fs, render: function (el, data) {
      el.innerHTML = '<div class="fm-term" data-toc><b>$ xar --dump-toc=- -f hello.xar</b>\n…</div>';
      X.inflate(data.subarray(hs, hs + tc), 'deflate').then(function (o) {
        var t = el.querySelector('[data-toc]'); if (!t) return;
        t.innerHTML = '<b>$ xar --dump-toc=- -f hello.xar</b>\n' + (o ? esc(utf8(o, 0, o.length)) : '(this browser cannot decompress here)');
      });
      el.insertAdjacentHTML('beforeend', '<p class="fm-note">To look inside a real installer: <code>pkgutil --expand Some.pkg /tmp/x</code>, or <code>xar -tf Some.pkg</code>. Read its scripts before you run it.</p>');
    } };
  };

  /* ================= macOS: .icns ================= */
  var ICN = { icp4: '16 x 16 PNG', icp5: '32 x 32 PNG', icp6: '64 x 64 PNG', ic07: '128 x 128 PNG', ic08: '256 x 256 PNG', ic09: '512 x 512 PNG', ic10: '1024 x 1024 PNG (512 @2x)', 'TOC ': 'table of contents' };
  P.icns = function (u) {
    var fs = [], f = F(fs), o = 8, icons = [];
    f(0, 4, 'magic', '"icns"', 'mg', 'An Apple icon file: one image per size, so the Finder never has to scale. Big-endian throughout.'); f(4, 4, 'file length', u32be(u, 4), 'ln');
    while (o + 8 <= u.length) {
      var t = ascii(u, o, 4), n = u32be(u, o + 4);
      f(o, 4, '"' + t + '" type', t + (ICN[t] ? ' = ' + ICN[t] : ''), 'ty', 'The type says the size and encoding. Modern sizes are ordinary PNG files; old ones were raw pixels with a separate mask.');
      f(o + 4, 4, t + ' length', n + ' (including these 8 bytes)', 'ln');
      if (ascii(u, o + 9, 3) === 'PNG') { f(o + 8, 8, t + ': PNG signature', '\\x89PNG\\r\\n\\x1a\\n', 'mg', 'A complete PNG file starts here: a file format inside a file format.'); f(o + 16, n - 16, t + ': rest of the PNG', n - 16 + ' bytes: IHDR, IDAT, IEND', 'da'); icons.push({ t: t, o: o + 8, n: n - 8 }); }
      else f(o + 8, n - 8, t + ' data', n - 8 + ' bytes', 'da');
      o += n;
    }
    return { kind: 'Apple icon image (.icns)', fields: fs, render: function (el, data) {
      el.innerHTML = '<div class="fm-icons">' + icons.map(function (ic) { return '<figure><img class="fm-pix" alt="' + esc(ICN[ic.t] || ic.t) + '" src="' + dataURI('image/png', data.subarray(ic.o, ic.o + ic.n)) + '"><figcaption><code>' + ic.t + '</code>: ' + esc(ICN[ic.t] || '') + '</figcaption></figure>'; }).join('') + '</div>' +
        '<p class="fm-note">Each icon here is a PNG cut straight out of the file. <code>iconutil -c iconset app.icns</code> does the same and writes them to a folder.</p>';
    } };
  };

  window.__fmt.exif = exif;
})();
