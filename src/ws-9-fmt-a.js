/* File Formats chapter (and pointers to it from other chapters). Shared byte tools in window.__fmt, and five labs:
   fmtanat    the anatomy of a real file, byte by byte: twelve of the smallest valid files of their type (from corkami/pocs,
              MIT licence), parsed here field by field the way a real reader walks them, with a preview of what the reader makes of them
   magicid    which type do these bytes claim to be? `file` (first signature at a fixed offset wins) against a carver (every
              signature, anywhere); samples, a "polymock" that matches dozens of types, hex you type, or a file from your own disk
   charsets   one byte, many characters: ASCII, IBM PC code page 437, Latin-1, Windows-1252, Mac OS Roman and EBCDIC as 16 x 16 grids
   ppmlab     an image is a list of numbers: edit a Portable PixMap and watch the picture and its binary form change
   polyglot   one file, three parsers: a real PNG that is also a PDF and a ZIP, and which bytes each reader looks at
   The parsers, the PDF page renderer, MD5 and SHA-1 (with the chaining value after every block) live in window.__fmt so the
   Hash Collisions labs (src/ws-9-fmt-b.js) use the same code. Styles: src/formats.add.css. Nothing here makes a network request. */
(function () {
  'use strict';
  if (!window.__core) return;
  var K = window.__core, $ = K.$, $$ = K.$$, esc = K.esc, h = K.h, W = window.__widgets = window.__widgets || {};

  /* ================= byte helpers ================= */
  function b64(s) { var bin = atob(s), u = new Uint8Array(bin.length), i; for (i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i); return u; }
  function toB64(u8) { var s = '', i, CH = 0x8000; for (i = 0; i < u8.length; i += CH) s += String.fromCharCode.apply(null, u8.subarray(i, i + CH)); return btoa(s); }
  function hx(n, w) { var s = (n >>> 0).toString(16); while (s.length < (w || 2)) s = '0' + s; return s; }
  function hexs(u8, o, n) { var out = [], i; for (i = 0; i < n && o + i < u8.length; i++) out.push(hx(u8[o + i])); return out.join(' '); }
  function u16le(u, o) { return u[o] | (u[o + 1] << 8); }
  function u16be(u, o) { return (u[o] << 8) | u[o + 1]; }
  function u32le(u, o) { return (u[o] | (u[o + 1] << 8) | (u[o + 2] << 16) | (u[o + 3] << 24)) >>> 0; }
  function u32be(u, o) { return ((u[o] << 24) | (u[o + 1] << 16) | (u[o + 2] << 8) | u[o + 3]) >>> 0; }
  function ascii(u, o, n) { var s = '', i; for (i = 0; i < n && o + i < u.length; i++) s += String.fromCharCode(u[o + i]); return s; }
  function latin1(u) { var s = '', i, CH = 0x8000; for (i = 0; i < u.length; i += CH) s += String.fromCharCode.apply(null, u.subarray(i, i + CH)); return s; }
  function printable(s) { return s.replace(/[^\x20-\x7e]/g, '.'); }
  function cstr(u, o) { var e = o; while (e < u.length && u[e]) e++; return { s: ascii(u, o, e - o), end: e }; }
  function find(u, pat, from, to) { var i, j; to = Math.min(to === undefined ? u.length : to, u.length - pat.length); for (i = from || 0; i <= to; i++) { for (j = 0; j < pat.length && u[i + j] === pat[j]; j++); if (j === pat.length) return i; } return -1; }
  function rfind(u, pat, lo) { var i, j; for (i = u.length - pat.length; i >= (lo || 0); i--) { for (j = 0; j < pat.length && u[i + j] === pat[j]; j++); if (j === pat.length) return i; } return -1; }
  var CRCT = (function () { var t = [], c, n, k; for (n = 0; n < 256; n++) { c = n; for (k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  function crc32(u, o, n) { var c = 0xffffffff, i; for (i = o; i < o + n; i++) c = CRCT[(c ^ u[i]) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; }
  function inflate(u8, kind) {   // 'deflate-raw', 'deflate' (zlib) or 'gzip'; null when the browser cannot
    if (typeof DecompressionStream === 'undefined') return Promise.resolve(null);
    try {
      var ds = new DecompressionStream(kind), w = ds.writable.getWriter(); w.write(u8); w.close();
      return new Response(ds.readable).arrayBuffer().then(function (b) { return new Uint8Array(b); }, function () { return null; });
    } catch (e) { return Promise.resolve(null); }
  }

  /* ================= MD5 and SHA-1, block by block ================= */
  // Both return the chaining value (the "IHV") after every 64-byte block, so a page can show where two inputs' states meet.
  function pad64(u8, bigEndianLen) {
    var n = u8.length, total = ((n + 8) >> 6) + 1 << 6, m = new Uint8Array(total), bits = n * 8, i;
    m.set(u8); m[n] = 0x80;
    for (i = 0; i < 8; i++) {
      var byte = Math.floor(bits / Math.pow(2, 8 * i)) & 255;
      m[bigEndianLen ? total - 1 - i : total - 8 + i] = byte;
    }
    return m;
  }
  var MD5K = [], MD5S = [7, 12, 17, 22, 7, 12, 17, 22, 7, 12, 17, 22, 7, 12, 17, 22, 5, 9, 14, 20, 5, 9, 14, 20, 5, 9, 14, 20, 5, 9, 14, 20, 4, 11, 16, 23, 4, 11, 16, 23, 4, 11, 16, 23, 4, 11, 16, 23, 6, 10, 15, 21, 6, 10, 15, 21, 6, 10, 15, 21, 6, 10, 15, 21];
  (function () { for (var i = 0; i < 64; i++) MD5K[i] = Math.floor(Math.abs(Math.sin(i + 1)) * 4294967296) | 0; })();
  function md5states(u8) {
    var m = pad64(u8, false), st = [0x67452301, 0xefcdab89 | 0, 0x98badcfe | 0, 0x10325476], out = [], o, i, X = new Array(16);
    for (o = 0; o < m.length; o += 64) {
      for (i = 0; i < 16; i++) X[i] = u32le(m, o + i * 4) | 0;
      var a = st[0], b = st[1], c = st[2], d = st[3], f, g, t;
      for (i = 0; i < 64; i++) {
        if (i < 16) { f = (b & c) | (~b & d); g = i; } else if (i < 32) { f = (d & b) | (~d & c); g = (5 * i + 1) % 16; } else if (i < 48) { f = b ^ c ^ d; g = (3 * i + 5) % 16; } else { f = c ^ (b | ~d); g = (7 * i) % 16; }
        t = d; d = c; c = b; f = (a + f + MD5K[i] + X[g]) | 0; b = (b + ((f << MD5S[i]) | (f >>> (32 - MD5S[i])))) | 0; a = t;
      }
      st = [(st[0] + a) | 0, (st[1] + b) | 0, (st[2] + c) | 0, (st[3] + d) | 0];
      out.push(st.map(function (w) { return hx(((w & 255) << 24 | (w >>> 8 & 255) << 16 | (w >>> 16 & 255) << 8 | (w >>> 24 & 255)) >>> 0, 8); }).join(''));
    }
    return { states: out, digest: out[out.length - 1], blocks: m.length / 64, padded: m };
  }
  function sha1states(u8) {
    var m = pad64(u8, true), H = [0x67452301, 0xefcdab89 | 0, 0x98badcfe | 0, 0x10325476, 0xc3d2e1f0 | 0], out = [], o, i, w = new Array(80);
    for (o = 0; o < m.length; o += 64) {
      for (i = 0; i < 16; i++) w[i] = u32be(m, o + i * 4) | 0;
      for (i = 16; i < 80; i++) { var x = w[i - 3] ^ w[i - 8] ^ w[i - 14] ^ w[i - 16]; w[i] = (x << 1) | (x >>> 31); }
      var a = H[0], b = H[1], c = H[2], d = H[3], e = H[4], f, k, t;
      for (i = 0; i < 80; i++) {
        if (i < 20) { f = (b & c) | (~b & d); k = 0x5a827999; } else if (i < 40) { f = b ^ c ^ d; k = 0x6ed9eba1; } else if (i < 60) { f = (b & c) | (b & d) | (c & d); k = 0x8f1bbcdc | 0; } else { f = b ^ c ^ d; k = 0xca62c1d6 | 0; }
        t = (((a << 5) | (a >>> 27)) + f + e + k + w[i]) | 0; e = d; d = c; c = (b << 30) | (b >>> 2); b = a; a = t;
      }
      H = [(H[0] + a) | 0, (H[1] + b) | 0, (H[2] + c) | 0, (H[3] + d) | 0, (H[4] + e) | 0];
      out.push(H.map(function (v) { return hx(v >>> 0, 8); }).join(''));
    }
    return { states: out, digest: out[out.length - 1], blocks: m.length / 64, padded: m };
  }
  function sha256hex(u8) { var c = window.__cxHash; return c ? c.sha256b(u8) : ''; }

  /* ================= parsers =================
     Each returns { fields: [{o, n, name, val, g, note}], kind, info, blocks? }. g is the colour group:
     mg magic, ln length, ty type or id, da data, ck checksum, pt pointer or offset, me metadata, cd code, pd padding or unused */
  function F(list) { return function (o, n, name, val, g, note) { var f = { o: o, n: n, name: name, val: val === undefined ? '' : String(val), g: g || 'me', note: note || '' }; list.push(f); return f; }; }
  var CT = { 0: 'greyscale', 2: 'RGB', 3: 'indexed (palette)', 4: 'greyscale + alpha', 6: 'RGBA' };
  var P = {};

  P.png = function (u) {
    var fs = [], f = F(fs), blocks = [], o = 8, n, t, k = 0, info = {};
    f(0, 8, 'signature', '\\x89PNG\\r\\n\\x1a\\n', 'mg', 'Fixed 8 bytes at offset 0. The high byte catches 7-bit transfers, \\r\\n and \\n catch line-ending conversion, \\x1a stops the DOS `type` command.');
    blocks.push({ o: 0, n: 8, label: 'PNG signature', read: true });
    while (o + 8 <= u.length) {
      n = u32be(u, o); t = ascii(u, o + 4, 4);
      var crit = t.charCodeAt(0) < 97;
      f(o, 4, t + ' length', n, 'ln', 'Big-endian, counts the data only (not the length, type or CRC).');
      f(o + 4, 4, t + ' type', t, 'ty', crit ? 'Uppercase first letter: critical, a reader must understand it.' : 'Lowercase first letter: ancillary, a reader that does not know it skips it.');
      blocks.push({ o: o, n: 8, label: t + ' header', read: true });
      if (t === 'IHDR' && n >= 13) {
        f(o + 8, 4, 'width', u32be(u, o + 8), 'da'); f(o + 12, 4, 'height', u32be(u, o + 12), 'da');
        f(o + 16, 1, 'bit depth', u[o + 16], 'da'); f(o + 17, 1, 'colour type', u[o + 17] + ' = ' + (CT[u[o + 17]] || '?'), 'da');
        f(o + 18, 1, 'compression', u[o + 18] + ' = deflate', 'me'); f(o + 19, 1, 'filter method', u[o + 19], 'me'); f(o + 20, 1, 'interlace', u[o + 20] ? 'Adam7' : 'none', 'me');
        info.w = u32be(u, o + 8); info.h = u32be(u, o + 12);
        blocks.push({ o: o + 8, n: n, label: 'IHDR: ' + info.w + ' x ' + info.h, read: true });
      } else if (t === 'IDAT' && n > 6) {
        f(o + 8, 2, 'zlib header', hexs(u, o + 8, 2), 'me', 'CMF and FLG: deflate with a 32 KiB window.');
        f(o + 10, n - 6, 'deflate stream', n - 6 + ' bytes of compressed pixel rows', 'da', 'Each row starts with a filter byte, then the pixels.');
        f(o + 4 + n, 4, 'Adler-32', hx(u32be(u, o + 4 + n), 8), 'ck', 'zlib checksum of the uncompressed rows.');
        blocks.push({ o: o + 8, n: n, label: 'IDAT: compressed pixels', read: true });
      } else if (n) {
        var known = crit || /^(tEXt|zTXt|iTXt|gAMA|cHRM|sRGB|iCCP|bKGD|pHYs|tIME|tRNS|sBIT|eXIf)$/.test(t);
        f(o + 8, n, t + ' data', t === 'tEXt' ? printable(ascii(u, o + 8, Math.min(n, 60))) : n + ' bytes', known ? 'da' : 'pd', known ? '' : 'An ancillary chunk no reader knows: every reader jumps straight over these ' + n + ' bytes.');
        blocks.push({ o: o + 8, n: n, label: t + (known ? ' data' : ': skipped, unknown ancillary chunk'), read: known });
      }
      if (o + 12 + n > u.length) break;
      var c = u32be(u, o + 8 + n), good = crc32(u, o + 4, n + 4) === c;
      f(o + 8 + n, 4, t + ' CRC-32', hx(c, 8) + (good ? ' (correct)' : ' (wrong: most readers do not check)'), 'ck', 'CRC-32 of the type and data.');
      blocks.push({ o: o + 8 + n, n: 4, label: t + ' CRC', read: true });
      o += 12 + n; k++;
      if (t === 'IEND') { info.end = o; break; }
    }
    if (o < u.length) { f(o, u.length - o, 'after IEND', u.length - o + ' bytes', 'pd', 'A PNG reader stops at IEND and never looks at these bytes.'); blocks.push({ o: o, n: u.length - o, label: 'after IEND: never read', read: false }); }
    return { kind: 'PNG image', fields: fs, info: info, blocks: blocks, img: 'image/png' };
  };

  P.gif = function (u) {
    var fs = [], f = F(fs), o = 13, pk = u[10], gct = pk & 0x80 ? 3 << ((pk & 7) + 1) : 0;
    f(0, 3, 'signature', 'GIF', 'mg'); f(3, 3, 'version', ascii(u, 3, 3), 'mg', '87a or 89a; 89a added extensions such as comments and animation.');
    f(6, 2, 'width', u16le(u, 6), 'da', 'Little-endian, unlike PNG.'); f(8, 2, 'height', u16le(u, 8), 'da');
    f(10, 1, 'packed flags', '0x' + hx(pk) + (gct ? ': global palette of ' + gct / 3 + ' colours' : ''), 'me'); f(11, 1, 'background colour index', u[11], 'me'); f(12, 1, 'pixel aspect ratio', u[12], 'me');
    if (gct) { f(13, gct, 'global colour table', gct / 3 + ' x RGB: ' + hexs(u, 13, Math.min(gct, 9)), 'da'); o += gct; }
    function subs(o, label) { var s = o; while (o < u.length && u[o]) { f(o, 1, label + ' sub-block length', u[o], 'ln'); f(o + 1, u[o], label + ' sub-block', label === 'comment' ? printable(ascii(u, o + 1, u[o])) : u[o] + ' bytes', label === 'comment' ? 'pd' : 'da'); o += 1 + u[o]; } f(o, 1, 'block terminator', '0', 'ln', 'A zero length ends the chain of sub-blocks.'); return o + 1; }
    while (o < u.length) {
      var b = u[o];
      if (b === 0x21) { var lab = u[o + 1]; f(o, 1, 'extension introducer', '0x21 (!)', 'ty'); f(o + 1, 1, 'extension label', '0x' + hx(lab) + ({ 0xfe: ' comment', 0xf9: ' graphic control', 0xff: ' application', 0x01: ' plain text' }[lab] || ''), 'ty'); o = subs(o + 2, lab === 0xfe ? 'comment' : 'extension'); }
      else if (b === 0x2c) {
        f(o, 1, 'image separator', '0x2c (,)', 'ty'); f(o + 1, 4, 'image position', u16le(u, o + 1) + ', ' + u16le(u, o + 3), 'me'); f(o + 5, 4, 'image size', u16le(u, o + 5) + ' x ' + u16le(u, o + 7), 'da'); f(o + 9, 1, 'image flags', '0x' + hx(u[o + 9]), 'me');
        o += 10; if (u[o - 1] & 0x80) { var l = 3 << ((u[o - 1] & 7) + 1); f(o, l, 'local colour table', l / 3 + ' colours', 'da'); o += l; }
        f(o, 1, 'LZW minimum code size', u[o], 'me'); o = subs(o + 1, 'image data');
      } else if (b === 0x3b) { f(o, 1, 'trailer', '0x3b (;)', 'mg', 'The end of the GIF.'); o++; break; }
      else break;
    }
    if (o < u.length) f(o, u.length - o, 'after the trailer', u.length - o + ' bytes', 'pd');
    return { kind: 'GIF image', fields: fs, info: { w: u16le(u, 6), h: u16le(u, 8) }, img: 'image/gif' };
  };

  var JM = { 0xd8: 'SOI start of image', 0xd9: 'EOI end of image', 0xe0: 'APP0 (JFIF)', 0xe1: 'APP1 (Exif, XMP)', 0xdb: 'DQT quantisation table', 0xc0: 'SOF0 start of frame (baseline)', 0xc2: 'SOF2 start of frame (progressive)', 0xc4: 'DHT Huffman table', 0xda: 'SOS start of scan', 0xfe: 'COM comment', 0xdd: 'DRI restart interval' };
  P.jpg = function (u) {
    var fs = [], f = F(fs), o = 2, info = {};
    f(0, 2, 'SOI marker', 'FF D8', 'mg', 'The real signature is these two bytes. "JFIF" at offset 6 is only the content of an optional APP0 segment.');
    while (o + 4 <= u.length && u[o] === 0xff) {
      var m = u[o + 1], name = JM[m] || ('marker FF ' + hx(m).toUpperCase());
      if (m === 0xd9) { f(o, 2, 'EOI marker', 'FF D9', 'mg', 'End of image: decoders stop here.'); o += 2; break; }
      var len = u16be(u, o + 2);
      f(o, 2, name.split(' ')[0] + ' marker', 'FF ' + hx(m).toUpperCase() + ': ' + name, 'ty');
      f(o + 2, 2, 'segment length', len, 'ln', 'Big-endian, counts itself (2 bytes) but not the marker. So no segment holds more than 65,533 bytes.');
      if (m === 0xc0 || m === 0xc2) { info.h = u16be(u, o + 5); info.w = u16be(u, o + 7); f(o + 4, len - 2, 'frame header', info.w + ' x ' + info.h + ', ' + u[o + 9] + ' component(s), ' + u[o + 4] + '-bit', 'da'); }
      else if (m === 0xe0) f(o + 4, len - 2, 'APP0 data', printable(ascii(u, o + 4, 5)) + ' v' + u[o + 9] + '.' + hx(u[o + 10]), 'me');
      else if (P.jpgApp && P.jpgApp(u, o, m, len, f, info)) { /* an APP segment a later file knows how to take apart (Exif, XMP) */ }
      else if (m === 0xfe) f(o + 4, len - 2, 'comment', printable(ascii(u, o + 4, Math.min(len - 2, 60))), 'pd', 'Readers skip comments: a favourite place to hide data, and the length a collision attack changes.');
      else f(o + 4, len - 2, name.split(' ')[0] + ' data', len - 2 + ' bytes', 'da');
      o += 2 + len;
      if (m === 0xda) {   // entropy-coded data: no length, scan for a marker that is not FF 00 or a restart marker
        var s = o; while (o + 1 < u.length && !(u[o] === 0xff && u[o + 1] !== 0 && (u[o + 1] < 0xd0 || u[o + 1] > 0xd7))) o++;
        f(s, o - s, 'entropy-coded scan data', o - s + ' bytes of compressed pixels', 'da', 'The one part of a JPEG with no length field: a reader finds its end by looking for the next FF xx marker (FF 00 is an escaped data byte).');
      }
    }
    if (o < u.length) f(o, u.length - o, 'after EOI', u.length - o + ' bytes', 'pd');
    fs.sort(function (a, b) { return a.o - b.o; });
    return { kind: 'JPEG image', fields: fs, info: info, img: 'image/jpeg', exif: info.exif, xmp: info.xmp };
  };

  var ZM = { 0: 'stored', 8: 'deflate', 12: 'bzip2', 14: 'LZMA', 93: 'Zstandard', 99: 'AES encrypted' };
  P.zip = function (u) {
    var fs = [], f = F(fs), blocks = [], entries = [], e = rfind(u, [0x50, 0x4b, 5, 6], Math.max(0, u.length - 22 - 65535));
    if (e < 0) return { kind: 'not a ZIP: no end of central directory record', fields: fs, blocks: blocks, entries: entries };
    var nent = u16le(u, e + 10), cdsize = u32le(u, e + 12), cdoff = u32le(u, e + 16), clen = u16le(u, e + 20);
    f(e, 4, 'end of central directory signature', 'PK 05 06', 'mg', 'Step 1. A ZIP reader starts at the END of the file and searches backwards for these four bytes.');
    f(e + 4, 4, 'disk numbers', u16le(u, e + 4) + ', ' + u16le(u, e + 6), 'me', 'From the days of archives split over floppy disks.');
    f(e + 8, 4, 'entries (this disk, total)', u16le(u, e + 8) + ', ' + nent, 'me');
    f(e + 12, 4, 'central directory size', cdsize, 'ln'); f(e + 16, 4, 'central directory offset', '0x' + hx(cdoff, 4), 'pt', 'Step 2: jump here to find the list of files.');
    f(e + 20, 2, 'comment length', clen, 'ln');
    if (clen) f(e + 22, clen, 'archive comment', printable(ascii(u, e + 22, Math.min(clen, 60))), 'pd', 'Free text at the very end of the file, in nothing else\'s way.');
    blocks.push({ o: e, n: 22 + clen, label: 'end of central directory (read first)', read: true, step: 1 });
    var o = cdoff, i;
    for (i = 0; i < nent && o + 46 <= u.length && u32le(u, o) === 0x02014b50; i++) {
      var nl = u16le(u, o + 28), xl = u16le(u, o + 30), cl = u16le(u, o + 32), lh = u32le(u, o + 42), name = ascii(u, o + 46, nl);
      f(o, 4, 'central directory entry signature', 'PK 01 02', 'mg', 'Step 2: one entry per file, the archive\'s table of contents.');
      f(o + 4, 4, 'versions (made by, needed)', u16le(u, o + 4) + ', ' + u16le(u, o + 6), 'me'); f(o + 8, 2, 'flags', '0x' + hx(u16le(u, o + 8), 4), 'me');
      f(o + 10, 2, 'method', u16le(u, o + 10) + ' = ' + (ZM[u16le(u, o + 10)] || '?'), 'me'); f(o + 12, 4, 'modified time and date', 'MS-DOS format', 'me');
      f(o + 16, 4, 'CRC-32', hx(u32le(u, o + 16), 8), 'ck'); f(o + 20, 8, 'sizes (compressed, original)', u32le(u, o + 20) + ', ' + u32le(u, o + 24), 'ln');
      f(o + 28, 6, 'name, extra and comment lengths', nl + ', ' + xl + ', ' + cl, 'ln'); f(o + 34, 8, 'disk and attributes', '', 'me');
      f(o + 42, 4, 'local header offset', '0x' + hx(lh, 4), 'pt', 'Step 3: where this file\'s own header and data are.');
      f(o + 46, nl, 'file name', name, 'da');
      if (xl) f(o + 46 + nl, xl, 'extra field', xl + ' bytes', 'pd'); if (cl) f(o + 46 + nl + xl, cl, 'file comment', printable(ascii(u, o + 46 + nl + xl, cl)), 'pd');
      blocks.push({ o: o, n: 46 + nl + xl + cl, label: 'central directory: ' + name, read: true, step: 2 });
      entries.push({ name: name, lh: lh, method: u16le(u, o + 10), csize: u32le(u, o + 20), usize: u32le(u, o + 24), crc: u32le(u, o + 16) });
      o += 46 + nl + xl + cl;
    }
    entries.forEach(function (en) {
      var p = en.lh; if (p + 30 > u.length || u32le(u, p) !== 0x04034b50) return;
      var nl = u16le(u, p + 26), xl = u16le(u, p + 28);
      f(p, 4, 'local file header signature', 'PK 03 04', 'mg', 'Step 3. This is the familiar "PK" at offset 0 of most ZIPs, but a correct reader only comes here because the central directory pointed here.');
      f(p + 4, 4, 'version needed, flags', u16le(u, p + 4) + ', 0x' + hx(u16le(u, p + 6), 4), 'me'); f(p + 8, 2, 'method', u16le(u, p + 8) + ' = ' + (ZM[u16le(u, p + 8)] || '?'), 'me');
      f(p + 10, 4, 'modified time and date', '', 'me'); f(p + 14, 4, 'CRC-32', hx(u32le(u, p + 14), 8), 'ck', 'Repeated from the central directory.');
      f(p + 18, 8, 'sizes (compressed, original)', u32le(u, p + 18) + ', ' + u32le(u, p + 22), 'ln'); f(p + 26, 4, 'name and extra lengths', nl + ', ' + xl, 'ln');
      if (nl) f(p + 30, nl, 'file name', ascii(u, p + 30, nl), 'da'); if (xl) f(p + 30 + nl, xl, 'extra field', xl + ' bytes', 'pd');
      var d = p + 30 + nl + xl;
      en.data = d;
      if (en.csize) f(d, en.csize, 'file data', en.method ? en.csize + ' compressed bytes' : printable(ascii(u, d, Math.min(en.csize, 60))), 'da', 'Step 4: the contents of ' + en.name + '.');
      blocks.push({ o: p, n: d - p + en.csize, label: 'local header and data: ' + en.name, read: true, step: 3 });
    });
    fs.sort(function (a, b) { return a.o - b.o; });
    return { kind: 'ZIP archive', fields: fs, blocks: blocks, entries: entries, eocd: e };
  };

  P.gz = function (u) {
    var fs = [], f = F(fs), fl = u[3], o = 10, name = '';
    f(0, 2, 'signature', '1F 8B', 'mg'); f(2, 1, 'method', u[2] + ' = deflate', 'me'); f(3, 1, 'flags', '0x' + hx(fl) + (fl & 8 ? ': a file name follows' : '') + (fl & 4 ? ', extra field' : ''), 'me');
    f(4, 4, 'modified time', new Date(u32le(u, 4) * 1000).toISOString().slice(0, 19).replace('T', ' ') + ' UTC', 'me', 'Unix time, little-endian.'); f(8, 1, 'extra flags', u[8], 'me'); f(9, 1, 'operating system', u[9] + (u[9] === 3 ? ' = Unix' : u[9] === 0 ? ' = MS-DOS' : ''), 'me');
    if (fl & 4) { var xl = u16le(u, o); f(o, 2, 'extra field length', xl, 'ln'); f(o + 2, xl, 'extra field', xl + ' bytes', 'pd', 'Readers ignore it: the "parasite host" collision attacks use.'); o += 2 + xl; }
    if (fl & 8) { var c = cstr(u, o); name = c.s; f(o, c.end + 1 - o, 'original file name', name + '\\0', 'da', 'Null-terminated: no length field.'); o = c.end + 1; }
    if (fl & 16) { var cc = cstr(u, o); f(o, cc.end + 1 - o, 'comment', cc.s, 'pd'); o = cc.end + 1; }
    f(o, u.length - 8 - o, 'deflate stream', u.length - 8 - o + ' bytes', 'da');
    f(u.length - 8, 4, 'CRC-32', hx(u32le(u, u.length - 8), 8), 'ck', 'Of the uncompressed data.'); f(u.length - 4, 4, 'original size', u32le(u, u.length - 4), 'ln', 'Modulo 2^32.');
    return { kind: 'gzip stream', fields: fs, info: { name: name } };
  };

  P.pdf = function (u) {
    var fs = [], f = F(fs), s = latin1(u), blocks = [], hdr = s.indexOf('%PDF-'), m, re = /(\d+) (\d+) obj\b([\s\S]*?)endobj/g;
    if (hdr < 0 || hdr > 1024) return { kind: 'not a PDF: no %PDF- in the first 1024 bytes', fields: fs, blocks: blocks };
    var nl = s.indexOf('\n', hdr);
    f(hdr, nl + 1 - hdr, 'header', s.slice(hdr, nl), 'mg', hdr ? 'Readers look for %PDF- anywhere in the first 1024 bytes, so other data may come first: here ' + hdr + ' bytes do.' : 'Must appear in the first 1024 bytes; most files have it at 0.');
    blocks.push({ o: hdr, n: nl + 1 - hdr, label: 'PDF header', read: true });
    if (s.charAt(nl + 1) === '%') { var e2 = s.indexOf('\n', nl + 1); f(nl + 1, e2 - nl, 'binary marker comment', printable(s.slice(nl + 1, e2)), 'me', 'A comment with high bytes, so transfer tools treat the file as binary.'); }
    while ((m = re.exec(s))) {
      var body = m[3], st = body.indexOf('stream'), sum = body.replace(/stream[\s\S]*$/, '').replace(/%[^\n]*/g, '').replace(/\s+/g, ' ').trim();
      var obj = f(m.index, m[0].length, 'object ' + m[1], sum.slice(0, 80) + (st >= 0 ? ' + stream' : ''), 'da', /[\x80-\xff]{8}/.test(body.slice(0, st < 0 ? undefined : st)) ? 'This object holds a line comment full of random-looking bytes: collision blocks, hidden where the PDF syntax ignores them.' : '');
      obj.num = +m[1];
      blocks.push({ o: m.index, n: m[0].length, label: 'object ' + m[1], read: true });
    }
    var x = s.lastIndexOf('xref'), tr = s.lastIndexOf('trailer'), sx = s.lastIndexOf('startxref'), eof = s.lastIndexOf('%%EOF');
    if (x >= 0 && tr > x) { f(x, tr - x, 'cross-reference table', 'byte offset of every object', 'pt', 'Lets a reader jump straight to object N. Readers rebuild it if it is wrong.'); blocks.push({ o: x, n: tr - x, label: 'xref table', read: true }); }
    if (tr >= 0) { var te = sx > tr ? sx : (eof > tr ? eof : s.length); f(tr, te - tr, 'trailer', s.slice(tr, te).replace(/\s+/g, ' ').trim(), 'me', 'Names the Root object: where the document tree starts.'); blocks.push({ o: tr, n: te - tr, label: 'trailer', read: true }); }
    if (sx >= 0) { var se = eof > sx ? eof : s.length; f(sx, se - sx, 'startxref', s.slice(sx, se).replace(/\s+/g, ' ').trim(), 'pt', 'Read first: a PDF reader starts at the END, finds startxref and jumps to the xref table.'); blocks.push({ o: sx, n: se - sx, label: 'startxref (read first)', read: true, step: 1 }); }
    if (eof >= 0) f(eof, 5, 'end marker', '%%EOF', 'mg');
    fs.sort(function (a, b) { return a.o - b.o; });
    return { kind: 'PDF document', fields: fs, blocks: blocks };
  };

  var EM = { 3: 'Intel 386', 0x3e: 'x86-64', 0x28: 'ARM', 0xb7: 'AArch64', 0xf3: 'RISC-V' };
  P.elf = function (u) {
    var fs = [], f = F(fs), le = u[5] === 1, r16 = le ? u16le : u16be, r32 = le ? u32le : u32be;
    f(0, 4, 'magic', '7F "ELF"', 'mg'); f(4, 1, 'class', u[4] === 1 ? '1 = 32-bit' : '2 = 64-bit', 'me', 'Everything after depends on this: field sizes double in 64-bit files.'); f(5, 1, 'data', le ? '1 = little-endian' : '2 = big-endian', 'me', 'Byte order of every later field.');
    f(6, 1, 'version', u[6], 'me'); f(7, 1, 'OS ABI', u[7] + (u[7] ? '' : ' = System V'), 'me'); f(8, 8, 'padding', '', 'pd');
    f(16, 2, 'type', r16(u, 16) + ({ 1: ' = relocatable (.o)', 2: ' = executable', 3: ' = shared object or PIE', 4: ' = core dump' }[r16(u, 16)] || ''), 'ty'); f(18, 2, 'machine', r16(u, 18) + ' = ' + (EM[r16(u, 18)] || '?'), 'ty');
    f(20, 4, 'version', r32(u, 20), 'me'); f(24, 4, 'entry point', '0x' + hx(r32(u, 24), 8), 'pt', 'The virtual address of the first instruction.');
    f(28, 4, 'program header offset', '0x' + hx(r32(u, 28)), 'pt'); f(32, 4, 'section header offset', r32(u, 32) ? '0x' + hx(r32(u, 32)) : '0 = none', 'pt', 'Sections are for linkers and debuggers. The kernel only needs the program headers, so this file has none.');
    f(36, 4, 'flags', r32(u, 36), 'me'); f(40, 2, 'ELF header size', r16(u, 40), 'ln'); f(42, 2, 'program header entry size', r16(u, 42), 'ln'); f(44, 2, 'program header count', r16(u, 44), 'ln');
    f(46, 6, 'section header size, count, name index', r16(u, 46) + ', ' + r16(u, 48) + ', ' + r16(u, 50), 'ln');
    var ph = r32(u, 28), i, entry = r32(u, 24), code = -1;
    for (i = 0; i < r16(u, 44); i++, ph += 32) {
      f(ph, 4, 'segment type', r32(u, ph) + (r32(u, ph) === 1 ? ' = LOAD' : ''), 'ty', 'Program header: "map this part of the file into memory".');
      f(ph + 4, 4, 'file offset', '0x' + hx(r32(u, ph + 4)), 'pt'); f(ph + 8, 8, 'virtual and physical address', '0x' + hx(r32(u, ph + 8), 8), 'pt');
      f(ph + 16, 8, 'size in file, in memory', r32(u, ph + 16) + ', ' + r32(u, ph + 20), 'ln'); f(ph + 24, 4, 'permissions', r32(u, ph + 24) + ' = ' + ['', 'X', 'W', 'WX', 'R', 'RX', 'RW', 'RWX'][r32(u, ph + 24) & 7], 'me'); f(ph + 28, 4, 'alignment', r32(u, ph + 28), 'me');
      if (r32(u, ph) === 1 && entry >= r32(u, ph + 8) && entry < r32(u, ph + 8) + r32(u, ph + 16)) code = entry - r32(u, ph + 8) + r32(u, ph + 4);
    }
    if (code >= 0 && u[code] === 0xbb) { f(code, 5, 'mov ebx, 42', 'BB 2A 00 00 00', 'cd', 'The exit status goes in EBX.'); f(code + 5, 5, 'mov eax, 1', 'B8 01 00 00 00', 'cd', 'System call 1 on 32-bit Linux is exit.'); f(code + 10, 2, 'int 0x80', 'CD 80', 'cd', 'Ask the kernel: exit(42).'); }
    return { kind: 'ELF executable (Linux, the BSDs, Android)', fields: fs, run: 'On 32-bit x86 Linux: `chmod +x mini.elf; ./mini.elf; echo $?` prints 42.' };
  };

  P.macho = function (u) {
    var fs = [], f = F(fs), mg = u32le(u, 0), o = 28, i, eip = -1;
    f(0, 4, 'magic', 'CE FA ED FE = 0xFEEDFACE, little-endian', 'mg', 'FEEDFACE is 32-bit, FEEDFACF 64-bit; a universal ("fat") file starts CAFEBABE, which Java class files also use.');
    f(4, 4, 'CPU type', u32le(u, 4) + (u32le(u, 4) === 7 ? ' = x86' : ''), 'ty'); f(8, 4, 'CPU subtype', u32le(u, 8), 'ty'); f(12, 4, 'file type', u32le(u, 12) + (u32le(u, 12) === 2 ? ' = executable' : ''), 'ty');
    f(16, 4, 'number of load commands', u32le(u, 16), 'ln'); f(20, 4, 'size of load commands', u32le(u, 20), 'ln'); f(24, 4, 'flags', u32le(u, 24), 'me');
    if (mg !== 0xfeedface) return { kind: 'Mach-O', fields: fs };
    for (i = 0; i < u32le(u, 16); i++) {
      var cmd = u32le(u, o), sz = u32le(u, o + 4);
      f(o, 4, 'load command', cmd + ({ 1: ' = LC_SEGMENT', 5: ' = LC_UNIXTHREAD' }[cmd] || ''), 'ty'); f(o + 4, 4, 'command size', sz, 'ln');
      if (cmd === 1) { f(o + 8, 16, 'segment name', '(empty)', 'pd'); f(o + 24, 8, 'memory address and size', '0x' + hx(u32le(u, o + 24)) + ', ' + u32le(u, o + 28), 'pt'); f(o + 32, 8, 'file offset and size', '0x' + hx(u32le(u, o + 32)) + ', ' + u32le(u, o + 36), 'pt'); f(o + 40, 8, 'protection (max, initial)', u32le(u, o + 40) + ', ' + u32le(u, o + 44) + ' = R-X', 'me'); f(o + 48, 8, 'sections, flags', u32le(u, o + 48) + ', ' + u32le(u, o + 52), 'me'); }
      if (cmd === 5) { f(o + 8, 4, 'thread state flavour', u32le(u, o + 8) + ' = x86 32-bit registers', 'me'); f(o + 12, 4, 'register count', u32le(u, o + 12), 'ln'); f(o + 16, 40, 'eax ... eflags', 'all zero', 'pd'); eip = u32le(u, o + 56); f(o + 56, 4, 'eip', '0x' + hx(eip), 'pt', 'The starting instruction pointer: the entry point, given as a whole register set.'); f(o + 60, 20, 'cs ... gs', 'all zero', 'pd'); }
      o += sz;
    }
    if (eip > 0 && u[eip] === 0x6a) { f(eip, 2, 'push 42', '6A 2A', 'cd', 'On macOS the arguments of a 32-bit system call go on the stack.'); f(eip + 2, 5, 'mov eax, 1', 'B8 01 00 00 00', 'cd', 'System call 1: exit.'); f(eip + 7, 3, 'sub esp, 4', '83 EC 04', 'cd', 'The kernel expects one unused slot.'); f(eip + 10, 2, 'int 0x80', 'CD 80', 'cd', 'exit(42).'); }
    fs.sort(function (a, b) { return a.o - b.o; });
    return { kind: 'Mach-O executable (macOS, iOS)', fields: fs, run: 'Only on an old Intel Mac running macOS 10.14 or earlier, the last to run 32-bit programs. Today\'s Macs need arm64 or x86_64 Mach-O files, but the layout is the same.' };
  };

  P.pe = function (u) {
    var fs = [], f = F(fs), pe = u32le(u, 0x3c), oh = pe + 24, ep;
    f(0, 2, 'DOS magic', '"MZ"', 'mg', 'The initials of Mark Zbikowski, who designed the MS-DOS executable format in 1981. Every Windows program still starts with a DOS header.');
    f(2, 0x3a, 'rest of the DOS header', pe > 0x40 ? 'and a DOS stub' : 'all zero here', 'pd', 'Only used by MS-DOS. A normal program puts a stub here that prints "This program cannot be run in DOS mode".');
    f(0x3c, 4, 'e_lfanew', '0x' + hx(pe), 'pt', 'The one DOS field Windows reads: where the real (PE) header is.');
    f(pe, 4, 'PE signature', '"PE\\0\\0"', 'mg'); f(pe + 4, 2, 'machine', '0x' + hx(u16le(u, pe + 4), 4) + (u16le(u, pe + 4) === 0x14c ? ' = Intel 386' : u16le(u, pe + 4) === 0x8664 ? ' = x86-64' : ''), 'ty');
    f(pe + 6, 2, 'number of sections', u16le(u, pe + 6), 'ln', u16le(u, pe + 6) ? '' : 'Zero: legal, if unusual. The headers and code all sit in one block the loader maps as is.');
    f(pe + 8, 12, 'time stamp, symbol table', 'all zero', 'pd'); f(pe + 20, 2, 'optional header size', u16le(u, pe + 20), 'ln'); f(pe + 22, 2, 'characteristics', '0x' + hx(u16le(u, pe + 22), 4) + (u16le(u, pe + 22) & 2 ? ' = executable' : ''), 'me');
    f(oh, 2, 'optional header magic', '0x' + hx(u16le(u, oh), 3) + (u16le(u, oh) === 0x10b ? ' = PE32' : u16le(u, oh) === 0x20b ? ' = PE32+ (64-bit)' : ''), 'mg', 'Not optional at all for an executable, despite the name.');
    ep = u32le(u, oh + 16);
    f(oh + 16, 4, 'entry point (RVA)', '0x' + hx(ep), 'pt', 'Relative to where the image is loaded.'); f(oh + 28, 4, 'image base', '0x' + hx(u32le(u, oh + 28), 8), 'pt', 'Preferred load address.');
    f(oh + 32, 8, 'section and file alignment', u32le(u, oh + 32) + ', ' + u32le(u, oh + 36), 'me'); f(oh + 48, 2, 'subsystem major version', u16le(u, oh + 48), 'me');
    f(oh + 56, 4, 'size of image', '0x' + hx(u32le(u, oh + 56)), 'ln'); f(oh + 60, 4, 'size of headers', '0x' + hx(u32le(u, oh + 60)), 'ln');
    f(oh + 68, 2, 'subsystem', u16le(u, oh + 68) + ({ 2: ' = Windows GUI', 3: ' = Windows console' }[u16le(u, oh + 68)] || ''), 'ty');
    f(oh + 96, 128, 'data directories', 'imports, exports, resources, ... all empty', 'pd', '16 pointer and size pairs. A real program has at least an import table, the list of DLL functions it calls.');
    if (ep < u.length && u[ep] === 0xb8) { f(ep, 5, 'mov eax, 42', 'B8 2A 00 00 00', 'cd', 'On Windows a program may simply return its exit code.'); f(ep + 5, 1, 'ret', 'C3', 'cd', 'Return to the loader: the process exits with 42.'); }
    fs.sort(function (a, b) { return a.o - b.o; });
    return { kind: 'PE executable (Windows)', fields: fs, run: 'On Windows: `mini.exe`, then `echo %errorlevel%` prints 42.' };
  };

  function leb(u, o) { var r = 0, s = 0, b; do { b = u[o++]; r |= (b & 127) << s; s += 7; } while (b & 128); return { v: r >>> 0, end: o }; }
  var WS = { 0: 'custom', 1: 'type', 2: 'import', 3: 'function', 4: 'table', 5: 'memory', 6: 'global', 7: 'export', 8: 'start', 9: 'element', 10: 'code', 11: 'data' };
  P.wasm = function (u) {
    var fs = [], f = F(fs), o = 8, exportsList = [];
    f(0, 4, 'magic', '\\0asm', 'mg'); f(4, 4, 'version', u32le(u, 4), 'me');
    while (o < u.length) {
      var id = u[o], l = leb(u, o + 1), s = l.end, e = s + l.v, d = '';
      f(o, 1, 'section id', id + ' = ' + (WS[id] || '?'), 'ty'); f(o + 1, s - o - 1, 'section size', l.v, 'ln', 'LEB128: 7 bits per byte, the top bit says "more follows".');
      if (id === 7) { var c = leb(u, s), p = c.end, k; for (k = 0; k < c.v; k++) { var nl = leb(u, p), nm = ascii(u, nl.end, nl.v); exportsList.push(nm); p = leb(u, nl.end + nl.v + 1).end; } d = 'exports: ' + exportsList.join(', '); }
      else if (id === 1) d = '1 function type: () -> i32';
      else if (id === 10) d = 'function body: i32.const 16, end (return 16)';
      else if (id === 11) d = 'at address 16: "' + printable(ascii(u, e - 12, 11)) + '"';
      else if (id === 5) d = 'one memory of ' + u[s + 2] + ' page(s) of 64 KiB';
      else d = l.v + ' bytes';
      f(s, l.v, WS[id] + ' section', d, id === 10 ? 'cd' : 'da');
      o = e;
    }
    return { kind: 'WebAssembly module', fields: fs, exports: exportsList, wasm: true };
  };

  P.pcap = function (u) {
    var fs = [], f = F(fs), le = u32le(u, 0) === 0xa1b2c3d4, r32 = le ? u32le : u32be, r16 = le ? u16le : u16be, o = 24;
    f(0, 4, 'magic', hexs(u, 0, 4) + (le ? ' = little-endian, microseconds' : ''), 'mg', 'Also tells the reader the byte order: written A1 B2 C3 D4 by a big-endian machine, D4 C3 B2 A1 by a little-endian one. pcapng files start 0A 0D 0D 0A instead.');
    f(4, 4, 'version', r16(u, 4) + '.' + r16(u, 6), 'me'); f(8, 8, 'time zone, accuracy', 'unused, zero', 'pd'); f(16, 4, 'snapshot length', r32(u, 16), 'ln', 'The most bytes kept per packet (tcpdump -s).');
    f(20, 4, 'link type', r32(u, 20) + (r32(u, 20) === 1 ? ' = Ethernet' : ''), 'ty', 'Says how to decode each packet: 1 Ethernet, 105 Wi-Fi, 127 radiotap.');
    var k = 0;
    while (o + 16 <= u.length) {
      var incl = r32(u, o + 8), p = o + 16; k++;
      f(o, 8, 'packet ' + k + ' time stamp', r32(u, o) + '.' + ('00000' + r32(u, o + 4)).slice(-6) + ' s since 1970', 'me', 'Record header: one per captured packet.');
      f(o + 8, 4, 'captured length', incl, 'ln'); f(o + 12, 4, 'original length', r32(u, o + 12), 'ln', 'Bigger than the captured length when the snapshot length cut the packet.');
      if (r32(u, 20) === 1 && incl >= 14) {
        f(p, 6, 'Ethernet destination', hexs(u, p, 6).replace(/ /g, ':'), 'da'); f(p + 6, 6, 'Ethernet source', hexs(u, p + 6, 6).replace(/ /g, ':'), 'da'); f(p + 12, 2, 'EtherType', '0x' + hx(u16be(u, p + 12), 4) + (u16be(u, p + 12) === 0x800 ? ' = IPv4' : ''), 'ty', 'From here on every number is big-endian ("network order"), whatever the capture file used.');
        var ip = p + 14, ihl = (u[ip] & 15) * 4;
        if (u16be(u, p + 12) === 0x800 && incl >= 34) {
          f(ip, 1, 'IP version, header length', (u[ip] >> 4) + ', ' + ihl + ' bytes', 'me'); f(ip + 1, 5, 'TOS, total length, ID', '', 'me'); f(ip + 6, 2, 'flags and fragment', '0x' + hx(u16be(u, ip + 6), 4), 'me');
          f(ip + 8, 1, 'TTL', u[ip + 8], 'me'); f(ip + 9, 1, 'protocol', u[ip + 9] + (u[ip + 9] === 6 ? ' = TCP' : u[ip + 9] === 17 ? ' = UDP' : ''), 'ty'); f(ip + 10, 2, 'header checksum', '0x' + hx(u16be(u, ip + 10), 4), 'ck');
          f(ip + 12, 4, 'source address', Array.prototype.slice.call(u, ip + 12, ip + 16).join('.'), 'da'); f(ip + 16, 4, 'destination address', Array.prototype.slice.call(u, ip + 16, ip + 20).join('.'), 'da');
          var t = ip + ihl;
          if (u[ip + 9] === 6 && t + 20 <= p + incl) {
            var off = (u[t + 12] >> 4) * 4, fl = u[t + 13];
            f(t, 4, 'TCP ports', u16be(u, t) + ' -> ' + u16be(u, t + 2), 'da'); f(t + 4, 8, 'sequence, acknowledgement', u32be(u, t + 4) + ', ' + u32be(u, t + 8), 'me');
            f(t + 12, 2, 'header length, flags', off + ' bytes, ' + ['FIN', 'SYN', 'RST', 'PSH', 'ACK', 'URG'].filter(function (_, b) { return fl & (1 << b); }).join(' '), 'me'); f(t + 14, 2, 'window', u16be(u, t + 14), 'me'); f(t + 16, 4, 'checksum, urgent pointer', '', 'ck');
            if (t + off < p + incl) f(t + off, p + incl - t - off, 'TCP payload', printable(ascii(u, t + off, p + incl - t - off)), 'cd');
          }
        }
      }
      o = p + incl;
    }
    return { kind: 'pcap capture (libpcap, tcpdump, Wireshark)', fields: fs };
  };

  P.bmp = function (u) {
    var fs = [], f = F(fs), hs = u32le(u, 14), po = u32le(u, 10), w = u32le(u, 18), hh = u32le(u, 22) | 0, bpp = u16le(u, 28);
    f(0, 2, 'signature', '"BM"', 'mg'); f(2, 4, 'file size', u32le(u, 2), 'ln'); f(6, 4, 'reserved', '', 'pd'); f(10, 4, 'pixel data offset', '0x' + hx(po), 'pt');
    f(14, 4, 'info header size', hs + ({ 40: ' = BITMAPINFOHEADER', 108: ' = V4 header', 124: ' = V5 header' }[hs] || ''), 'ln', 'The size names the header version: newer versions only add fields at the end.');
    f(18, 4, 'width', w, 'da'); f(22, 4, 'height', hh + (hh > 0 ? ' (positive: rows stored bottom-up)' : ' (negative: top-down)'), 'da');
    f(26, 2, 'planes', u16le(u, 26), 'me'); f(28, 2, 'bits per pixel', bpp, 'da'); f(30, 4, 'compression', u32le(u, 30) + (u32le(u, 30) === 3 ? ' = bit fields' : u32le(u, 30) ? '' : ' = none'), 'me');
    f(34, 4, 'image size', u32le(u, 34), 'ln'); f(38, 8, 'resolution', u32le(u, 38) + ' x ' + u32le(u, 42) + ' pixels per metre', 'me'); f(46, 8, 'palette colours used, important', '', 'me');
    if (hs >= 52 && u32le(u, 30) === 3) { f(54, 4, 'red mask', '0x' + hx(u32le(u, 54), 8), 'da', '5 bits of red...'); f(58, 4, 'green mask', '0x' + hx(u32le(u, 58), 8), 'da', '6 of green...'); f(62, 4, 'blue mask', '0x' + hx(u32le(u, 62), 8), 'da', '5 of blue: "RGB565", 2 bytes per pixel.'); }
    if (hs >= 108) { f(66, 4, 'alpha mask', '0x' + hx(u32le(u, 66), 8), 'da'); f(70, 4, 'colour space', '"' + ascii(u, 70, 4).split('').reverse().join('') + '"', 'me', 'sRGB, stored as a little-endian number so it reads backwards.'); f(74, 14 + hs - 74, 'rest of the header', 'end points, gamma, intent, profile', 'pd'); }
    var row = Math.ceil(w * bpp / 32) * 4;
    f(po, u.length - po, 'pixel rows', Math.abs(hh) + ' rows of ' + row + ' bytes (' + w * bpp / 8 + ' + padding to a multiple of 4)', 'da', 'The bottom row of the picture comes first.');
    fs.sort(function (a, b) { return a.o - b.o; });
    return { kind: 'BMP image (Windows bitmap)', fields: fs, info: { w: w, h: Math.abs(hh) }, img: 'image/bmp' };
  };

  function detect(u) {
    if (u[0] === 0x89 && u[1] === 0x50 && u[2] === 0x4e) return 'png';
    if (u[0] === 0x47 && u[1] === 0x49 && u[2] === 0x46) return 'gif';
    if (u[0] === 0xff && u[1] === 0xd8) return 'jpg';
    if (u[0] === 0x1f && u[1] === 0x8b) return 'gz';
    if (u[0] === 0x7f && u[1] === 0x45) return 'elf';
    if (u32le(u, 0) === 0xfeedface) return 'macho';
    if (u[0] === 0x4d && u[1] === 0x5a) return 'pe';
    if (u[0] === 0 && u[1] === 0x61 && u[2] === 0x73) return 'wasm';
    if (u32le(u, 0) === 0xa1b2c3d4 || u32be(u, 0) === 0xa1b2c3d4) return 'pcap';
    if (u[0] === 0x42 && u[1] === 0x4d) return 'bmp';
    if (find(u, [0x25, 0x50, 0x44, 0x46, 0x2d], 0, 1024) >= 0) return 'pdf';
    if (rfind(u, [0x50, 0x4b, 5, 6], Math.max(0, u.length - 65600)) >= 0) return 'zip';
    return '';
  }

  /* ================= a small PDF page renderer =================
     Follows trailer -> Root -> Pages -> Kids -> Page -> Contents the way a reader does, and draws the first page's content
     stream as SVG. It knows the handful of operators the book's sample files use (paths, colours, line width, simple text). */
  function pdfObjects(s) {
    var objs = {}, m, re = /(\d+) (\d+) obj\b([\s\S]*?)endobj/g;
    while ((m = re.exec(s))) objs[m[1]] = { body: m[3], at: m.index };
    return objs;
  }
  function pdfWalk(u) {
    var s = latin1(u), objs = pdfObjects(s), steps = [], tr = s.lastIndexOf('trailer'), m;
    if (tr < 0 || !(m = /\/Root\s*(\d+) 0 R/.exec(s.slice(tr)))) return { steps: ['no trailer with a /Root entry'], ok: false };
    var root = m[1]; steps.push({ t: 'trailer', d: '/Root ' + root + ' 0 R', o: tr });
    var cat = objs[root]; if (!cat) return { steps: steps, ok: false };
    var cbody = cat.body.replace(/%[^\r\n]*/g, ''), pg = /\/Pages\s*(\d+) 0 R/.exec(cbody);
    steps.push({ t: 'object ' + root, d: 'Catalog, /Pages ' + (pg ? pg[1] : '?') + ' 0 R', o: cat.at });
    if (!pg || !objs[pg[1]]) return { steps: steps, ok: false };
    var kids = /\/Kids\s*\[\s*(\d+) 0 R/.exec(objs[pg[1]].body);
    steps.push({ t: 'object ' + pg[1], d: 'Pages, /Kids [' + (kids ? kids[1] : '?') + ' 0 R]', o: objs[pg[1]].at });
    if (!kids || !objs[kids[1]]) return { steps: steps, ok: false };
    var page = objs[kids[1]].body, ct = /\/Contents\s*(\d+) 0 R/.exec(page), mb = /\/MediaBox\s*\[\s*([\d.\s-]+)\]/.exec(page) || /\/MediaBox\s*\[\s*([\d.\s-]+)\]/.exec(objs[pg[1]].body);
    steps.push({ t: 'object ' + kids[1], d: 'Page, /Contents ' + (ct ? ct[1] : '?') + ' 0 R', o: objs[kids[1]].at });
    if (!ct || !objs[ct[1]]) return { steps: steps, ok: false };
    var cb = objs[ct[1]].body, sm = /stream\r?\n([\s\S]*?)\r?\n?endstream/.exec(cb);
    steps.push({ t: 'object ' + ct[1], d: 'content stream, ' + (sm ? sm[1].length : 0) + ' bytes of drawing operators', o: objs[ct[1]].at });
    var box = mb ? mb[1].trim().split(/\s+/).map(Number) : [0, 0, 612, 792];
    return { steps: steps, ok: !!sm, content: sm ? sm[1] : '', box: box };
  }
  function pdfSVG(walk) {
    var W0 = walk.box[2] - walk.box[0], H0 = walk.box[3] - walk.box[1];
    var toks = walk.content.match(/\((?:\\.|[^\\)])*\)|\/[^\s\/\[\]()<>]+|-?\d*\.?\d+|[A-Za-z'"*]+|\[|\]/g) || [];
    var st = [], gs = { fill: '#000', stroke: '#000', lw: 1, fs: 12, font: 'Helvetica' }, stack = [], path = '', out = [], tx = 0, ty = 0, i;
    function col(a) { return 'rgb(' + a.map(function (v) { return Math.round(v * 255); }).join(',') + ')'; }
    for (i = 0; i < toks.length; i++) {
      var t = toks[i];
      if (/^-?\d*\.?\d+$/.test(t) || t.charAt(0) === '/' || t.charAt(0) === '(') { st.push(t); continue; }
      var n = st.map(Number);
      switch (t) {
        case 'q': stack.push(JSON.stringify(gs)); break;
        case 'Q': if (stack.length) gs = JSON.parse(stack.pop()); break;
        case 'w': gs.lw = n[0]; break;
        case 'rg': gs.fill = col(n.slice(-3)); break;
        case 'RG': gs.stroke = col(n.slice(-3)); break;
        case 'g': gs.fill = col([n[0], n[0], n[0]]); break;
        case 'm': path += 'M' + n[0] + ' ' + n[1]; break;
        case 'l': path += 'L' + n[0] + ' ' + n[1]; break;
        case 'c': path += 'C' + n.slice(0, 6).join(' '); break;
        case 're': path += 'M' + n[0] + ' ' + n[1] + 'h' + n[2] + 'v' + n[3] + 'h' + (-n[2]) + 'Z'; break;
        case 'h': path += 'Z'; break;
        case 'f': case 'F': case 'f*': out.push('<path d="' + path + '" fill="' + gs.fill + '"/>'); path = ''; break;
        case 'S': out.push('<path d="' + path + '" fill="none" stroke="' + gs.stroke + '" stroke-width="' + gs.lw + '"/>'); path = ''; break;
        case 'B': case 'b': out.push('<path d="' + path + '" fill="' + gs.fill + '" stroke="' + gs.stroke + '" stroke-width="' + gs.lw + '"/>'); path = ''; break;
        case 'n': path = ''; break;
        case 'BT': tx = 0; ty = 0; break;
        case 'Tf': gs.fs = +st[st.length - 1]; break;
        case 'Td': tx += n[0]; ty += n[1]; break;
        case "'": case 'Tj':
          var str = (st[st.length - 1] || '()').slice(1, -1).replace(/\\(.)/g, '$1');
          out.push('<text transform="matrix(1 0 0 -1 ' + tx + ' ' + ty + ')" font-size="' + gs.fs + '" font-family="Arial, Helvetica, sans-serif" fill="' + gs.fill + '">' + esc(str) + '</text>'); break;
      }
      st = [];
    }
    return '<svg class="fm-page" viewBox="0 0 ' + W0 + ' ' + H0 + '" role="img" aria-label="the PDF page as drawn"><rect width="' + W0 + '" height="' + H0 + '" fill="#fff"/><g transform="matrix(1 0 0 -1 0 ' + H0 + ')">' + out.join('') + '</g></svg>';
  }

  /* ================= the hex view ================= */
  var GN = { mg: 'magic / signature', ln: 'length or count', ty: 'type or id', da: 'data', ck: 'checksum', pt: 'pointer or offset', me: 'metadata', cd: 'machine code', pd: 'padding, comment or skipped' };
  function fieldMap(len, fields) { var map = new Int32Array(len).fill(-1); fields.forEach(function (fl, k) { for (var i = fl.o; i < fl.o + fl.n && i < len; i++) if (map[i] < 0) map[i] = k; }); return map; }
  function hexHTML(u, fields, opt) {
    opt = opt || {};
    var cols = opt.cols || 16, from = opt.from || 0, to = Math.min(opt.to === undefined ? u.length : opt.to, u.length), map = fieldMap(u.length, fields), diff = opt.diff || {}, rows = [], r, i;
    var hd = '<div class="fm-r fm-hd" aria-hidden="true"><span class="fm-o"></span><span class="fm-hx">';
    var hda = '';
    for (i = 0; i < cols; i++) { hd += '<i>' + hx(i, 1).toUpperCase() + '</i>'; hda += '<i class="fm-x"> </i>'; }
    rows.push(hd + '</span><span class="fm-as">' + hda + '</span></div>');
    for (r = from - from % cols; r < to; r += cols) {
      var hxs = '', as = '';
      if (opt.blockLines && r % 64 === 0 && r > from) rows.push('<div class="fm-blk">' + (opt.blockLines(r / 64) || '') + '</div>');
      for (i = r; i < r + cols; i++) {
        if (i < from || i >= to) { hxs += '<i class="fm-x"> </i>'; as += '<i class="fm-x"> </i>'; continue; }
        var k = map[i], g = k >= 0 ? fields[k].g : 'un', ch = u[i] >= 32 && u[i] < 127 ? esc(String.fromCharCode(u[i])) : '.', dc = diff[i] !== undefined ? ' fm-diff' : '';
        hxs += '<i class="g-' + g + dc + '" data-o="' + i + '"' + (k >= 0 ? ' data-f="' + k + '"' : '') + (dc ? ' title="the other file has ' + hx(diff[i]) + ' here"' : '') + '>' + hx(u[i]) + '</i>';
        as += '<i class="g-' + g + dc + '" data-o="' + i + '"' + (k >= 0 ? ' data-f="' + k + '"' : '') + '>' + ch + '</i>';
      }
      rows.push('<div class="fm-r"><span class="fm-o">' + hx(r, 4) + '</span><span class="fm-hx">' + hxs + '</span><span class="fm-as">' + as + '</span></div>');
    }
    return '<div class="fm-hex" role="img" aria-label="hex dump">' + rows.join('') + '</div>';
  }
  function narrow() { return window.matchMedia && window.matchMedia('(max-width: 640px)').matches; }
  function legend(fields) {
    var seen = {}; fields.forEach(function (f) { seen[f.g] = 1; });
    return '<div class="fm-leg">' + Object.keys(GN).filter(function (g) { return seen[g]; }).map(function (g) { return '<span><i class="g-' + g + '"></i>' + GN[g] + '</span>'; }).join('') + '</div>';
  }
  function wrap(title, sub, cls) {
    var r = h('div', { class: 'wg fm' + (cls ? ' ' + cls : '') });
    r.innerHTML = '<h4>' + esc(title) + '</h4>' + (sub ? '<p class="sub">' + sub + '</p>' : '');
    return r;
  }
  function chips(items, cur, attr) {
    return items.map(function (it) { return '<button type="button" class="chip' + (it[0] === cur ? ' on' : '') + '" ' + attr + '="' + esc(String(it[0])) + '" aria-pressed="' + (it[0] === cur) + '">' + esc(it[1]) + '</button>'; }).join('');
  }
  function pressChip(box, btn) { $$('.chip', box).forEach(function (x) { var on = x === btn; x.classList.toggle('on', on); x.setAttribute('aria-pressed', on); }); }

  /* which bytes each reader looks at: one row per range, one column per reader (polyglot, collswitch) */
  function lanesHTML(cols, len, from, label, head, rename) {
    var cuts = {}, pts, segs = [], rows = [], i;
    cuts[from] = 1; cuts[len] = 1;
    cols.forEach(function (c) { c.blocks.forEach(function (bl) { if (bl.o + bl.n <= from) return; cuts[Math.max(from, bl.o)] = 1; cuts[Math.min(len, bl.o + bl.n)] = 1; }); });
    pts = Object.keys(cuts).map(Number).filter(function (x) { return x >= from && x <= len; }).sort(function (a, b) { return a - b; });
    for (i = 0; i < pts.length - 1; i++) { if (segs.length && pts[i + 1] - pts[i] < 3) segs[segs.length - 1][1] = pts[i + 1]; else segs.push([pts[i], pts[i + 1]]); }
    segs.forEach(function (sg) {
      var cells = cols.map(function (c) {
        var bl = c.blocks.filter(function (x) { return x.o <= sg[0] && sg[0] < x.o + x.n; })[0], lab = bl ? (rename ? rename(bl.label) : bl.label) : '';
        return '<span role="cell" class="' + (bl ? (bl.read ? 'rd' : 'sk') : 'no') + '">' + (bl ? (bl.step ? '<b class="fm-step">' + bl.step + '</b> ' : '') + esc(lab) : '<span class="fm-dim">not read</span>') + '</span>';
      }).join('');
      var last = rows[rows.length - 1];
      if (last && last.cells === cells) last.z = sg[1]; else rows.push({ a: sg[0], z: sg[1], cells: cells });
    });
    return '<div class="fm-lanes" role="table" aria-label="' + esc(label) + '"><div class="fm-lr fm-lh" role="row"><span role="columnheader">bytes</span>' + cols.map(function (c) { return '<span role="columnheader">' + esc(c.name) + '</span>'; }).join('') + '</div>' + (head || '') +
      rows.map(function (r) { return '<div class="fm-lr" role="row" style="min-height:' + Math.max(24, Math.min(70, Math.round(Math.sqrt(r.z - r.a) * 3))) + 'px"><span role="cell"><code>' + hx(r.a, 4) + '</code> <span class="fm-dim">' + (r.z - r.a) + ' B</span></span>' + r.cells + '</div>'; }).join('') + '</div>';
  }
  window.__fmt = { b64: b64, toB64: toB64, hx: hx, hexs: hexs, u16le: u16le, u16be: u16be, u32le: u32le, u32be: u32be, ascii: ascii, latin1: latin1, printable: printable, crc32: crc32, inflate: inflate,
    F: F, NAMES: null, md5states: md5states, sha1states: sha1states, sha256hex: sha256hex, P: P, detect: detect, pdfWalk: pdfWalk, pdfSVG: pdfSVG, hexHTML: hexHTML, legend: legend, narrow: narrow, wrap: wrap, chips: chips, pressChip: pressChip, find: find, rfind: rfind, lanesHTML: lanesHTML };

  /* ================= fmtanat ================= */
  var NAMES = window.__fmt.NAMES = { png: 'PNG', gif: 'GIF', jpg: 'JPEG', bmp: 'BMP', zip: 'ZIP', gz: 'gzip', pdf: 'PDF', elf: 'ELF', macho: 'Mach-O', pe: 'PE (.exe)', wasm: 'WebAssembly', pcap: 'pcap' };
  W.fmtanat = function (args) {
    var S = args.samples || [], cur = args.pick || (S[0] && S[0].id), sel = -1, data, res;
    var r = wrap(args.title || 'Anatomy of a file, byte by byte', args.sub || 'Real files, each the smallest valid one of its kind (from Ange Albertini\'s corkami collection). Every byte is coloured by what it is. Click a byte or a row of the table to see what that field means; the parser here reads the file the way the real reader does.');
    var b = h('div', { html: (S.length > 1 ? '<div class="fm-chips" data-role="pick">' + chips(S.map(function (s) { return [s.id, s.label || NAMES[s.id] || s.id]; }), cur, 'data-s') + '</div>' : '') +
      '<div class="fm-kind" data-kind aria-live="polite"></div><div class="fm-two"><div class="fm-left"><div data-hex></div><div data-leg></div></div><div class="fm-right"><div class="fm-det" data-det aria-live="polite"></div><div class="fm-prev" data-prev></div></div></div>' +
      '<details class="fm-tbl-wrap"><summary>All fields as a table</summary><div class="tw"><table class="fm-tbl" data-tbl></table></div></details>' });
    r.appendChild(b);
    function scrollHex() {
      if (sel < 0) return;
      var hb = $('.fm-hex', b), first = hb && $('.fm-hx [data-f="' + sel + '"]', hb);   // a long file scrolls inside its box: bring the field into view there, not the page
      if (first && hb.scrollHeight > hb.clientHeight) { var top = first.getBoundingClientRect().top - hb.getBoundingClientRect().top; if (top < 24 || top > hb.clientHeight - 24) hb.scrollTop += top - 40; }
    }
    function detail() {
      var d = $('[data-det]', b);
      if (sel < 0) { d.innerHTML = '<p class="fm-dim">Click any byte.</p>'; return; }
      var f = res.fields[sel];
      d.innerHTML = '<div class="fm-fname"><i class="g-' + f.g + '"></i>' + esc(f.name) + '</div><table class="fm-kv"><tr><th>offset</th><td><code>0x' + hx(f.o, 4) + '</code> (' + f.o + ')</td></tr><tr><th>size</th><td>' + f.n + ' byte' + (f.n === 1 ? '' : 's') + '</td></tr>' +
        '<tr><th>bytes</th><td><code>' + hexs(data, f.o, Math.min(f.n, 12)) + (f.n > 12 ? ' …' : '') + '</code></td></tr>' + (f.val ? '<tr><th>means</th><td data-val>' + esc(f.val) + '</td></tr>' : '') + '</table>' + (f.note ? '<p class="fm-note">' + K.inl(f.note) + '</p>' : '');
      $$('[data-f]', b).forEach(function (x) { x.classList.toggle('on', +x.getAttribute('data-f') === sel); });
      $$('tr[data-row]', b).forEach(function (x) { x.classList.toggle('on', +x.getAttribute('data-row') === sel); });
      scrollHex();
    }
    function preview() {
      var p = $('[data-prev]', b), s = S.filter(function (x) { return x.id === cur; })[0], html = '';
      if (res.render) { p.innerHTML = ''; res.render(p, data, s); return; }
      if (res.img) html = '<figure><img class="fm-pix" alt="the image as the browser decodes it" src="data:' + res.img + ';base64,' + s.b64 + '"><figcaption>What an image reader makes of it' + (res.info && res.info.w ? ': ' + res.info.w + ' x ' + res.info.h + ' pixels, drawn large' : '') + '.</figcaption></figure>';
      else if (cur === 'pdf') { var wk = pdfWalk(data); html = '<figure>' + (wk.ok ? pdfSVG(wk) : '') + '<figcaption>A reader follows ' + wk.steps.map(function (x) { return esc(x.t); }).join(' → ') + ' and draws the page.</figcaption></figure>'; }
      else if (cur === 'zip') html = '<div class="fm-term"><b>$ unzip -l zip.zip</b>' + res.entries.map(function (e) { return '\n' + e.usize + '  ' + esc(e.name); }).join('') + '</div><p class="fm-note">Contents of <code>' + esc(res.entries[0].name) + '</code>: <code>' + esc(printable(ascii(data, res.entries[0].data, res.entries[0].csize))) + '</code> (stored, not compressed).</p>';
      else if (cur === 'gz') { html = '<div class="fm-term" data-gz><b>$ gunzip -c gzip.gz</b>\n…</div>'; inflate(data, 'gzip').then(function (o) { var t = $('[data-gz]', b); if (t) t.innerHTML = '<b>$ gunzip -c gzip.gz</b>\n' + (o ? esc(printable(ascii(o, 0, o.length))) : '(this browser cannot decompress here)'); }); }
      else if (res.wasm) html = '<div class="fm-term" data-wasm>running…</div>';
      else if (res.run) html = '<p class="fm-note">' + K.inl(res.run) + '</p>';
      else if (cur === 'pcap') html = '<p class="fm-note">Open it in Wireshark and the same fields appear in the packet details pane: the file header is what Wireshark shows under <b>Statistics &gt; Capture File Properties</b>.</p>';
      p.innerHTML = html;
      if (res.wasm) runWasm(data, $('[data-wasm]', b));
    }
    function runWasm(u, el) {
      if (!el) return;
      if (typeof WebAssembly === 'undefined') { el.textContent = 'This browser has no WebAssembly.'; return; }
      WebAssembly.instantiate(u).then(function (m) {
        var ex = m.instance.exports, p = ex.hello(), mem = new Uint8Array(ex.memory.buffer), e = p; while (mem[e]) e++;
        el.innerHTML = '<b>&gt; instance.exports.hello()</b>\n' + p + '\n<b>&gt; the bytes at address ' + p + '</b>\n"' + esc(ascii(mem, p, e - p)) + '"';
      }, function (e) { el.textContent = 'WebAssembly refused it: ' + e.message; });
    }
    function draw() {
      var s = S.filter(function (x) { return x.id === cur; })[0]; data = b64(s.b64); res = P[s.kind || cur](data); if (res.data) data = res.data; sel = -1;
      $('[data-kind]', b).innerHTML = '<b>' + esc(res.kind) + '</b> · ' + data.length + ' bytes · ' + res.fields.length + ' fields';
      var hxEl = hexHTML(data, res.fields, { cols: narrow() ? 8 : 16, from: res.hexFrom || 0 });
      if (res.foldNote) hxEl = hxEl.replace('aria-label="hex dump">', 'aria-label="hex dump"><div class="fm-blk">' + esc(res.foldNote) + '</div>');
      $('[data-hex]', b).innerHTML = hxEl;
      $('[data-leg]', b).innerHTML = legend(res.fields);
      $('[data-tbl]', b).innerHTML = '<thead><tr><th>offset</th><th>size</th><th>field</th><th>value</th></tr></thead><tbody>' + res.fields.map(function (f, k) { return '<tr data-row="' + k + '" tabindex="0"><td><code>' + hx(f.o, 4) + '</code></td><td>' + f.n + '</td><td><i class="g-' + f.g + '"></i>' + esc(f.name) + '</td><td>' + esc(f.val) + '</td></tr>'; }).join('') + '</tbody>';
      detail(); preview();
    }
    b.addEventListener('click', function (e) {
      var c = e.target.closest('[data-s]'); if (c) { cur = c.getAttribute('data-s'); pressChip($('[data-role=pick]', b), c); draw(); return; }
      var x = e.target.closest('[data-f]'); if (x) { sel = +x.getAttribute('data-f'); detail(); return; }
      var row = e.target.closest('tr[data-row]'); if (row) { sel = +row.getAttribute('data-row'); detail(); }
    });
    b.addEventListener('keydown', function (e) { var row = e.target.closest('tr[data-row]'); if (row && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); sel = +row.getAttribute('data-row'); detail(); } });
    draw();
    if (args.select) {
      var k = -1; res.fields.forEach(function (f, i) { if (k < 0 && f.name === args.select) k = i; });
      if (k >= 0) {
        sel = k; detail();
        if (window.requestAnimationFrame) requestAnimationFrame(function () { if (sel === k) scrollHex(); });
      }
    }
    return r;
  };

  /* ================= magicid ================= */
  // [name, offset ('end' = searched backwards from the end, a range [a, b] = anywhere in it), signature bytes as hex, note]
  var SIGS = [
    ['PNG image', 0, '89504e470d0a1a0a'], ['JPEG image', 0, 'ffd8ff'], ['GIF image', 0, '474946383761', 'version 87a'], ['GIF image', 0, '474946383961', 'version 89a'],
    ['BMP image', 0, '424d'], ['TIFF image, little-endian', 0, '49492a00'], ['TIFF image, big-endian', 0, '4d4d002a'], ['Photoshop document', 0, '38425053'], ['Windows icon', 0, '00000100'],
    ['WebP image', 8, '57454250', 'after RIFF....'], ['DICOM medical image', 128, '4449434d', 'after a 128-byte preamble'],
    ['PDF document', [0, 1024], '255044462d', 'anywhere in the first 1024 bytes'], ['PostScript', 0, '2521'], ['Rich Text Format', 0, '7b5c727466'], ['XML or SVG', 0, '3c3f786d6c'],
    ['ZIP archive (local header)', 0, '504b0304', 'also DOCX, XLSX, JAR, APK, EPUB'], ['ZIP archive (end record)', 'end', '504b0506', 'what a ZIP reader really looks for'], ['gzip', 0, '1f8b'], ['bzip2', 0, '425a68'], ['xz', 0, 'fd377a585a00'],
    ['7-Zip', 0, '377abcaf271c'], ['RAR v4', 0, '526172211a0700'], ['RAR v5', 0, '526172211a070100'], ['Zstandard', 0, '28b52ffd'], ['LZ4 frame', 0, '04224d18'],
    ['tar archive', 257, '7573746172', '"ustar" at offset 257'], ['ISO 9660 CD image', 32769, '4344303031', '"CD001" at offset 32769'], ['Microsoft OLE (old .doc, .xls, .msi)', 0, 'd0cf11e0a1b11ae1'],
    ['ELF executable', 0, '7f454c46'], ['Mach-O 32-bit', 0, 'cefaedfe'], ['Mach-O 64-bit', 0, 'cffaedfe'], ['Mach-O universal, or Java class', 0, 'cafebabe', 'the same four bytes for two formats: `file` reads the next field to decide'],
    ['MS-DOS or Windows executable (MZ)', 0, '4d5a'], ['WebAssembly', 0, '0061736d'], ['Android DEX', 0, '6465780a'], ['Python bytecode is versioned: no fixed magic', -1, ''],
    ['pcap capture', 0, 'd4c3b2a1', 'little-endian'], ['pcap capture', 0, 'a1b2c3d4', 'big-endian'], ['pcapng capture', 0, '0a0d0d0a'], ['SQLite database', 0, '53514c69746520666f726d6174203300'],
    ['RIFF container (WAV, AVI, WebP)', 0, '52494646'], ['ISO media (MP4, MOV, HEIC)', 4, '66747970', '"ftyp" at offset 4'], ['Matroska or WebM', 0, '1a45dfa3'], ['FLAC audio', 0, '664c6143'], ['MP3 with ID3 tag', 0, '494433'], ['Ogg', 0, '4f676753'], ['MIDI', 0, '4d546864']
  ].filter(function (s) { return s[1] !== -1; }).map(function (s) { var p = [], i; for (i = 0; i < s[2].length; i += 2) p.push(parseInt(s[2].substr(i, 2), 16)); return { name: s[0], at: s[1], pat: p, hex: s[2], note: s[3] || '' }; });
  function magicScan(u) {
    var first = null, all = [];
    SIGS.forEach(function (sg) {
      var at;
      if (sg.at === 'end') at = rfind(u, sg.pat, Math.max(0, u.length - 65600));
      else if (Array.isArray(sg.at)) at = find(u, sg.pat, sg.at[0], sg.at[1]);
      else at = find(u, sg.pat, sg.at, sg.at) === sg.at ? sg.at : -1;
      if (at >= 0) { var m = { sig: sg, at: at }; all.push(m); if (!first && typeof sg.at === 'number') first = m; }
      // a carver looks everywhere
      var o = -1; while ((o = find(u, sg.pat, o + 1)) >= 0) { if (o !== at && sg.pat.length >= 3) all.push({ sig: sg, at: o, carved: true }); if (all.length > 400) break; }
    });
    if (!first) all.forEach(function (m) { if (!first && !m.carved) first = m; });
    all.sort(function (a, b) { return a.at - b.at; });
    return { first: first, all: all };
  }
  function polymock() {   // one buffer that carries many signatures, each at the offset its format expects
    var u = new Uint8Array(32800), put = function (o, hexs) { for (var i = 0; i < hexs.length; i += 2) u[o + i / 2] = parseInt(hexs.substr(i, 2), 16); };
    put(0, '4d5a'); put(4, '66747970'); put(8, '57454250'); put(64, '255044462d312e370a'); put(128, '4449434d'); put(257, '7573746172'); put(32769, '4344303031'); put(32800 - 22, '504b0506');
    return u;
  }
  W.magicid = function (args) {
    var S = args.samples || [], cur = 'poly', data;
    var r = wrap('What type do these bytes claim to be?', 'A file\'s name says nothing reliable about it: readers look at the bytes. <code>file</code> checks known <b>signatures</b> ("magic numbers") at the offsets each format expects and reports the first match. A carver such as <code>binwalk</code> looks for every signature at every offset. Pick a sample, type some hex, or open a file of your own: it is read in this page and goes nowhere.');
    var b = h('div', { html: '<div class="fm-chips" data-role="pick">' + chips(S.map(function (s) { return [s.id, NAMES[s.id] || s.id]; }).concat([['poly', 'a "polymock"']]), cur, 'data-s') + '</div>' +
      '<div class="fm-row"><label class="fm-l">Or type hex bytes<input type="text" data-hexin placeholder="e.g. 89 50 4e 47 0d 0a 1a 0a" spellcheck="false" autocomplete="off"></label><label class="fm-l">Or open a file from your disk<input type="file" data-file></label></div>' +
      '<div data-out aria-live="polite"></div>' });
    r.appendChild(b);
    function show(u, label) {
      data = u; var res = magicScan(u), out = $('[data-out]', b), ext = /\.([a-z0-9]+)$/i.exec(label || '');
      var head = '<div class="fm-hexmini"><code>' + hexs(u, 0, 16) + (u.length > 16 ? ' …' : '') + '</code><span class="fm-dim"> ' + u.length + ' bytes' + (label ? ' · ' + esc(label) : '') + '</span></div>';
      var v1 = res.first ? '<b data-first>' + esc(res.first.sig.name) + '</b> <span class="fm-dim">(signature <code>' + res.first.sig.hex + '</code> at offset ' + res.first.at + ')</span>' : '<b data-first>data</b> <span class="fm-dim">(no known signature: <code>file</code> just says "data")</span>';
      var rows = res.all.slice(0, 60).map(function (m) { return '<tr' + (m.carved ? ' class="fm-dim"' : '') + '><td><code>' + m.at + '</code></td><td>' + esc(m.sig.name) + '</td><td>' + (m.carved ? 'found by scanning: not where this format puts it' : esc(m.sig.note || 'at the expected offset')) + '</td></tr>'; }).join('');
      var warn = ext && res.first && !new RegExp(ext[1].replace('jpeg', 'jpg'), 'i').test(res.first.sig.name.replace('JPEG', 'jpg jpeg').replace('Mach-O', 'macho').replace('MS-DOS or Windows executable (MZ)', 'exe dll')) ? '<p class="fm-warn">The name ends in <code>.' + esc(ext[1]) + '</code>, but the bytes say <b>' + esc(res.first.sig.name) + '</b>. The bytes are what the reader will act on.</p>' : '';
      out.innerHTML = head + '<div class="fm-verdicts"><div><h5>like <code>file</code>: first match wins</h5><p>' + v1 + '</p></div><div><h5>like a carver: every match</h5><p><b data-count>' + res.all.length + '</b> signature' + (res.all.length === 1 ? '' : 's') + ' found</p></div></div>' + warn +
        (rows ? '<div class="tw"><table class="fm-tbl"><thead><tr><th>offset</th><th>looks like</th><th></th></tr></thead><tbody>' + rows + '</tbody></table></div>' : '') +
        (cur === 'poly' && !label ? '<p class="fm-note">This buffer is nothing at all: zeros with a few signatures written in, each where its format expects it. <code>file</code> stops at the first rule that matches (here, <b>' + esc(res.first ? res.first.sig.name : 'none') + '</b>), while a carver reports every one: a PDF, a tar archive, a CD image, a ZIP and more. Corkami\'s real "polymock" header fools <code>file --keep-going</code> into more than 50 answers. A signature is a claim, not a proof.</p>' : '');
    }
    b.addEventListener('click', function (e) {
      var c = e.target.closest('[data-s]'); if (!c) return; cur = c.getAttribute('data-s'); pressChip($('[data-role=pick]', b), c);
      if (cur === 'poly') show(polymock()); else show(b64(S.filter(function (s) { return s.id === cur; })[0].b64), cur === 'macho' ? 'mini.macho' : '');
    });
    $('[data-hexin]', b).addEventListener('input', function (e) { var t = e.target.value.replace(/0x|[^0-9a-f]/gi, ''); if (t.length < 2) return; var u = new Uint8Array(t.length >> 1); for (var i = 0; i < u.length; i++) u[i] = parseInt(t.substr(i * 2, 2), 16); cur = ''; pressChip($('[data-role=pick]', b), null); show(u); });
    $('[data-file]', b).addEventListener('change', function (e) {
      var fl = e.target.files && e.target.files[0]; if (!fl) return;
      var rd = new FileReader(); rd.onload = function () { cur = ''; pressChip($('[data-role=pick]', b), null); var u = new Uint8Array(rd.result); show(u, fl.name); }; rd.readAsArrayBuffer(fl.size > 8 * 1048576 ? fl.slice(0, 8 * 1048576) : fl);
    });
    show(polymock());
    return r;
  };

  /* ================= charsets ================= */
  W.charsets = function (args) {
    var T = args.tables, order = args.order, cur = args.pick || order[0], sel = 0x41;
    var r = wrap('One byte, many characters', 'A text file is only bytes; the <b>character set</b> decides which character each byte stands for. ASCII defines 0 to 127. Everything above 127 was different on every system until Unicode, and IBM mainframes never used ASCII at all. Click a byte to compare.');
    var b = h('div', { html: '<div class="fm-chips" data-role="pick">' + chips(order.map(function (k) { return [k, T[k].name]; }), cur, 'data-cs') + '</div><p class="fm-note" data-about></p><div class="fm-cs-wrap"><div class="fm-cs" data-grid role="grid" aria-label="the 256 byte values"></div></div><div class="fm-det" data-det aria-live="polite"></div>' +
      '<label class="fm-l">Type text: its bytes in this character set<input type="text" data-txt value="café" spellcheck="false"></label><div data-enc class="fm-term"></div>' });
    r.appendChild(b);
    function cls(k, c) {
      if (c === '') return 'u'; if (T[k].ctl && T[k].ctl[c]) return 'c';
      if (/^[0-9]$/.test(c)) return 'd'; if (/^[A-Z]$/.test(c)) return 'A'; if (/^[a-z]$/.test(c)) return 'a'; if (c.length > 1) return 'c';
      return c.charCodeAt(0) > 127 ? 'x' : 'p';
    }
    function grid() {
      var t = T[cur].map, s = '<div class="fm-cs-r fm-cs-h"><span></span>', i, j;
      for (j = 0; j < 16; j++) s += '<span>' + hx(j, 1).toUpperCase() + '</span>';
      s += '</div>';
      for (i = 0; i < 16; i++) {
        s += '<div class="fm-cs-r" role="row"><span class="fm-cs-rh">' + hx(i, 1).toUpperCase() + '_</span>';
        for (j = 0; j < 16; j++) { var n = i * 16 + j, c = t[n]; s += '<button type="button" role="gridcell" class="k-' + cls(cur, c) + (n === sel ? ' on' : '') + '" data-b="' + n + '" aria-label="byte ' + hx(n) + ': ' + esc(c || 'undefined') + '">' + esc(c || '·') + '</button>'; }
        s += '</div>';
      }
      $('[data-grid]', b).innerHTML = s; $('[data-about]', b).innerHTML = K.inl(T[cur].about);
    }
    function detail() {
      var rows = order.map(function (k) { var c = T[k].map[sel]; return '<tr' + (k === cur ? ' class="on"' : '') + '><th>' + esc(T[k].name) + '</th><td>' + (c ? '<b>' + esc(c) + '</b>' + (c.length === 1 ? ' <span class="fm-dim">U+' + hx(c.charCodeAt(0), 4).toUpperCase() + '</span>' : ' <span class="fm-dim">control</span>') : '<span class="fm-dim">not defined</span>') + '</td></tr>'; }).join('');
      var ch = T[cur].map[sel], u8 = ch && ch.length === 1 ? new TextEncoder().encode(ch) : null;
      $('[data-det]', b).innerHTML = '<div class="fm-fname">byte <code>0x' + hx(sel) + '</code> = ' + sel + ' = <code>' + ('0000000' + sel.toString(2)).slice(-8) + '</code></div><table class="fm-kv">' + rows + '</table>' +
        (u8 ? '<p class="fm-note">In UTF-8, the same character <b>' + esc(ch) + '</b> is ' + u8.length + ' byte' + (u8.length > 1 ? 's' : '') + ': <code>' + hexs(u8, 0, u8.length) + '</code>' + (u8.length > 1 ? '. Read those bytes in ' + esc(T[cur].name) + ' and you get <b>' + esc(Array.prototype.map.call(u8, function (x) { return T[cur].map[x] || '?'; }).join('')) + '</b>: that is "mojibake".' : '.') + '</p>' : '');
    }
    function encode() {
      var t = $('[data-txt]', b).value, inv = {}, m = T[cur].map, out = [], bad = [];
      m.forEach(function (c, n) { if (c && c.length === 1 && inv[c] === undefined) inv[c] = n; });
      Array.from(t).forEach(function (c) { if (inv[c] !== undefined) out.push(hx(inv[c])); else { out.push('??'); bad.push(c); } });
      var u8 = new TextEncoder().encode(t);
      $('[data-enc]', b).innerHTML = '<b>' + esc(T[cur].name) + ':</b> ' + out.join(' ') + (bad.length ? '\n<span class="fm-bad">cannot be written in this character set: ' + esc(bad.join(' ')) + '</span>' : '') + '\n<b>UTF-8:</b> ' + hexs(u8, 0, u8.length);
    }
    b.addEventListener('click', function (e) {
      var c = e.target.closest('[data-cs]'); if (c) { cur = c.getAttribute('data-cs'); pressChip($('[data-role=pick]', b), c); grid(); detail(); encode(); return; }
      var x = e.target.closest('[data-b]'); if (x) { sel = +x.getAttribute('data-b'); $$('[data-b]', b).forEach(function (y) { y.classList.toggle('on', y === x); }); detail(); }
    });
    $('[data-txt]', b).addEventListener('input', encode);
    grid(); detail(); encode();
    return r;
  };

  /* ================= ppmlab ================= */
  var PPM = {
    rgb: 'P3\n# 3 x 2 pixels, each "red green blue" from 0 to 255\n3 2\n255\n255 0 0    0 255 0    0 0 255\n255 255 0  255 255 255  0 0 0',
    bit: 'P3\n# Bit, the robot from Programming, 8 x 8\n8 8\n255\n' + (function () {
      var g = ['..####..', '.#....#.', '#.o..o.#', '#......#', '#.====.#', '.#....#.', '..#..#..', '.##..##.'], C = { '.': '255 255 255', '#': '60 70 90', o: '80 200 255', '=': '240 120 60' };
      return g.map(function (row) { return row.split('').map(function (c) { return C[c]; }).join('  '); }).join('\n');
    })(),
    grad: 'P3\n# a grey ramp: 8 x 1\n8 1\n7\n0 0 0  1 1 1  2 2 2  3 3 3  4 4 4  5 5 5  6 6 6  7 7 7'
  };
  function ppmParse(t) {
    var toks = t.replace(/#[^\n]*/g, ' ').trim().split(/\s+/), i;
    if (toks[0] !== 'P3') return { err: 'The first token must be P3 (the plain-text form). ' + (toks[0] ? 'Found "' + toks[0] + '".' : '') };
    var w = +toks[1], hh = +toks[2], mx = +toks[3];
    if (!(w > 0 && hh > 0 && mx > 0) || w * hh > 4096) return { err: 'Then width, height and the maximum value, as positive numbers (at most 4096 pixels here).' };
    var px = toks.slice(4).map(Number), need = w * hh * 3;
    if (px.length < need) return { err: 'A ' + w + ' x ' + hh + ' picture needs ' + need + ' numbers (3 per pixel); there are ' + px.length + '.' };
    for (i = 0; i < need; i++) if (!(px[i] >= 0 && px[i] <= mx && px[i] === Math.floor(px[i]))) return { err: 'Number ' + (i + 1) + ' of the pixel data (' + toks[4 + i] + ') is not a whole number from 0 to ' + mx + '.' };
    return { w: w, h: hh, max: mx, px: px.slice(0, need), extra: px.length - need };
  }
  W.ppmlab = function () {
    var cur = 'bit';
    var r = wrap('An image is a list of numbers', 'The <b>Portable PixMap</b> (1988) is the simplest image format there is: the letters P3, the width, the height, the largest value, then three numbers per pixel, left to right and top to bottom. Change a number and the picture changes.');
    var b = h('div', { html: '<div class="fm-chips" data-role="pick">' + chips([['rgb', '3 × 2 colours'], ['bit', 'Bit the robot'], ['grad', 'grey ramp']], cur, 'data-p') + '</div>' +
      '<div class="fm-two"><label class="fm-l fm-left">The file (plain text)<textarea data-src rows="12" spellcheck="false"></textarea></label><div class="fm-right"><canvas data-cv width="8" height="8" aria-label="the picture"></canvas><div data-info class="fm-note" aria-live="polite"></div></div></div>' +
      '<div data-bin></div>' });
    r.appendChild(b);
    var cv = $('[data-cv]', b), info = $('[data-info]', b), last;
    function draw() {
      var p = ppmParse($('[data-src]', b).value); last = p;
      if (p.err) { info.innerHTML = '<span class="fm-bad">' + esc(p.err) + '</span>'; $('[data-bin]', b).innerHTML = ''; return; }
      cv.width = p.w; cv.height = p.h; var ctx = cv.getContext('2d'), img = ctx.createImageData(p.w, p.h), i, k = 255 / p.max;
      for (i = 0; i < p.w * p.h; i++) { img.data[i * 4] = p.px[i * 3] * k; img.data[i * 4 + 1] = p.px[i * 3 + 1] * k; img.data[i * 4 + 2] = p.px[i * 3 + 2] * k; img.data[i * 4 + 3] = 255; }
      ctx.putImageData(img, 0, 0);
      var scale = Math.max(1, Math.floor(Math.min(240 / p.w, 200 / p.h))); cv.style.width = p.w * scale + 'px'; cv.style.height = p.h * scale + 'px';
      var hdr = 'P6\n' + p.w + ' ' + p.h + '\n' + p.max + '\n', bin = new Uint8Array(hdr.length + p.px.length), j;
      for (j = 0; j < hdr.length; j++) bin[j] = hdr.charCodeAt(j); bin.set(p.px.map(function (v) { return p.max > 255 ? 255 : v; }), hdr.length);
      info.innerHTML = p.w + ' x ' + p.h + ' pixels, ' + p.px.length + ' numbers' + (p.extra ? ' (and ' + p.extra + ' extra, ignored)' : '') + '. Click a pixel.';
      var fields = [{ o: 0, n: 3, name: 'magic', g: 'mg' }, { o: 3, n: hdr.length - 3, name: 'size and max', g: 'ln' }, { o: hdr.length, n: p.px.length, name: 'pixels', g: 'da' }];
      $('[data-bin]', b).innerHTML = '<p class="fm-note">The same picture as a binary <b>P6</b> file: the header stays text, but each number becomes one byte. ' + p.px.length + ' numbers, ' + bin.length + ' bytes in all, against ' + new TextEncoder().encode($('[data-src]', b).value).length + ' bytes of text.</p>' + hexHTML(bin, fields, { cols: narrow() ? 8 : 16, to: Math.min(bin.length, 160) }) + (bin.length > 160 ? '<p class="fm-dim">…</p>' : '');
    }
    cv.addEventListener('click', function (e) {
      if (!last || last.err) return; var rc = cv.getBoundingClientRect(), x = Math.floor((e.clientX - rc.left) / rc.width * last.w), y = Math.floor((e.clientY - rc.top) / rc.height * last.h), n = (y * last.w + x) * 3;
      info.innerHTML = 'Pixel (' + x + ', ' + y + ') is numbers ' + (n + 1) + ' to ' + (n + 3) + ': <code>' + last.px.slice(n, n + 3).join(' ') + '</code>. In the P6 file it is bytes ' + n + ' to ' + (n + 2) + ' after the header.';
    });
    function load() { $('[data-src]', b).value = PPM[cur]; draw(); }
    b.addEventListener('click', function (e) { var c = e.target.closest('[data-p]'); if (c) { cur = c.getAttribute('data-p'); pressChip($('[data-role=pick]', b), c); load(); } });
    $('[data-src]', b).addEventListener('input', draw);
    load();
    return r;
  };

  /* ================= polyglot ================= */
  W.polyglot = function (args) {
    var u = b64(args.b64), pr = [['png', 'PNG viewer', P.png(u)], ['pdf', 'PDF reader', P.pdf(u)], ['zip', 'ZIP tool', P.zip(u)]], view = 'png';
    var r = wrap('One file, three readers', 'This ' + u.length + '-byte file is a valid PNG, a valid PDF and a valid ZIP at once. Each reader starts in a different place and skips what it does not understand, so each sees only its own parts. Each column shows which bytes that reader looks at.');
    var lanes = lanesHTML(pr.map(function (p) { return { name: p[1], blocks: p[2].blocks }; }), u.length, 0, 'which reader reads which bytes');
    var b = h('div', { html: lanes + '<div class="fm-chips" data-role="pick">' + chips(pr.map(function (p) { return [p[0], 'Open it as ' + p[1].split(' ')[0]]; }), view, 'data-v') + '</div><div data-view class="fm-prev"></div>' +
      '<p class="fm-note"><a data-dl download="' + esc(args.name || 'polyglot.png') + '" href="#">Download the file</a>, then try <code>file</code>, <code>unzip -l</code> and <code>open -a Preview</code> on it, and rename it <code>.pdf</code> or <code>.zip</code> to see the Finder change its mind.</p>' });
    r.appendChild(b);
    function show() {
      var el = $('[data-view]', b);
      if (view === 'png') el.innerHTML = '<figure><img alt="the file decoded as a PNG" class="fm-pix" src="data:image/png;base64,' + args.b64 + '"><figcaption>The PNG reader stops at IEND.</figcaption></figure>';
      if (view === 'pdf') { var wk = pdfWalk(u); el.innerHTML = '<figure>' + (wk.ok ? pdfSVG(wk) : '<p class="fm-bad">no page</p>') + '<figcaption>The PDF reader found <code>%PDF-</code> at offset ' + pr[1][2].fields[0].o + ' and followed ' + wk.steps.map(function (x) { return esc(x.t); }).join(' → ') + '.</figcaption></figure>'; }
      if (view === 'zip') { var en = pr[2][2].entries; el.innerHTML = '<div class="fm-term"><b>$ unzip -l ' + esc(args.name || 'polyglot.png') + '</b>' + en.map(function (e) { return '\n' + e.usize + '  ' + esc(e.name); }).join('') + '</div>' + en.map(function (e) { return '<p class="fm-note"><code>' + esc(e.name) + '</code>: ' + (e.method ? 'compressed' : '<code>' + esc(printable(ascii(u, e.data, Math.min(e.csize, 120)))) + '</code>') + '</p>'; }).join(''); }
    }
    b.addEventListener('click', function (e) {
      var c = e.target.closest('[data-v]'); if (c) { view = c.getAttribute('data-v'); pressChip($('[data-role=pick]', b), c); show(); return; }
    });
    try { $('[data-dl]', b).href = URL.createObjectURL(new Blob([u], { type: 'application/octet-stream' })); } catch (e) { }
    show();
    return r;
  };
})();
