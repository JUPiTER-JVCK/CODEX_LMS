/* Field Projects (iTERMiNAL): the rules and the arithmetic every lab uses (window.__itp).
   Pure functions: bytes or text in, answer out, no DOM and nothing sent anywhere. test/itpviz.py checks each group
   against an independent implementation written in Python (zlib, hashlib, hmac, ipaddress, cryptography, the idna
   codec, lxml, pefile, lief) or against a port of the iTERMiNAL Swift source it models (version 7.3.3, commit 108f351).

   bytes      b64, toB64, hex, unhex, u16, u32, ascii                               small helpers
   magic      SIGS, magic(u8)                                                       which signatures a file's bytes match, and near misses
   shape      entropy, windows, classify, d2xy                                      Shannon entropy and the Hilbert curve (#HEX → Map)
   png        crc32, pngChunks, crcCandidates                                       chunks, their CRCs, and the byte that makes a CRC match again
   dsstore    dsstore(u8)                                                           the records in a Finder .DS_Store
   hashes     sha256, sha1, hmac256, hexOf                                          fingerprints and JWT signatures
   der        der, oidName, x509, chainVerify                                       TLV, certificates, and the five ways a chain fails
   pcap       pcap, dissect, ipCsum                                                 capture files and the IPv4 header checksum
   binaries   macho, elf, pe, sections                                              load commands, imports, sections and their permissions
   codecs     codec, punycode, mixesScripts, urlAnatomy, xorGuesses, layerStats     the phish-kit layers
   jwt        jwtDecode, jwtVerify
   reach      reach, REACH_BINDS, REACH_FROM                                        who can connect to a socket bound to an address
   tunnels    tunnelFlow                                                            -L, -R and -D, hop by hop
   wire       lineBuffer, apiServer                                                 the local API's framing and its limits
   select     parseHTML, css, xpath                                                 the subsets of CSS and XPath that Extract accepts
   crawl      crawlPlan                                                             a polite, bounded crawl (robots rules from window.__hc)
   shell      pathAudit, which, redact, authLog                                     PATH, the secret redactor, and an sshd log */
(function () {
  'use strict';

  /* ---------------------------------------------------------------- bytes */
  function b64(s) { var bin = atob(s), u = new Uint8Array(bin.length), i; for (i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i); return u; }
  function toB64(u8) { var s = '', i, CH = 0x8000; for (i = 0; i < u8.length; i += CH) s += String.fromCharCode.apply(null, u8.subarray(i, i + CH)); return btoa(s); }
  function hx(n, w) { var s = (n >>> 0).toString(16); while (s.length < (w || 2)) s = '0' + s; return s; }
  function hex(u8, o, n, sep) { var out = [], i; o = o || 0; n = n === undefined ? u8.length - o : n; for (i = 0; i < n && o + i < u8.length; i++) out.push(hx(u8[o + i])); return out.join(sep === undefined ? ' ' : sep); }
  function unhex(s) { s = String(s).replace(/0x/gi, '').replace(/[^0-9a-fA-F]/g, ''); if (s.length % 2) s = s.slice(0, -1); var u = new Uint8Array(s.length / 2), i; for (i = 0; i < u.length; i++) u[i] = parseInt(s.substr(i * 2, 2), 16); return u; }
  function u16(u, o, le) { return le ? u[o] | (u[o + 1] << 8) : (u[o] << 8) | u[o + 1]; }
  function u32(u, o, le) { return le ? (u[o] | (u[o + 1] << 8) | (u[o + 2] << 16) | (u[o + 3] << 24)) >>> 0 : ((u[o] << 24) | (u[o + 1] << 16) | (u[o + 2] << 8) | u[o + 3]) >>> 0; }
  function u64n(u, o, le) { var a = u32(u, o, le), b = u32(u, o + 4, le); return le ? b * 4294967296 + a : a * 4294967296 + b; }
  function ascii(u8, o, n) { var s = '', i; for (i = o; i < o + n && i < u8.length; i++) s += u8[i] >= 32 && u8[i] < 127 ? String.fromCharCode(u8[i]) : '.'; return s; }
  function cstr(u8, o, max) { var s = '', i; for (i = o; i < u8.length && i < o + (max || 4096) && u8[i]; i++) s += String.fromCharCode(u8[i]); return s; }
  function utf8(u8) { try { return new TextDecoder('utf-8', { fatal: false }).decode(u8); } catch (e) { return ascii(u8, 0, u8.length); } }
  function enc(s) { return new TextEncoder().encode(s); }

  /* ---------------------------------------------------------------- magic numbers */
  // id, name, offset, bytes (?? = any byte), what the reader is, and a teaching note. Order: most specific first.
  var SIGS = [
    ['png', 'PNG image', 0, '89 50 4e 47 0d 0a 1a 0a', 'PNG', 'High bit set, "PNG", then CR LF, Ctrl-Z, LF: built to break if a transfer mangles line endings or the 8th bit.'],
    ['jpeg', 'JPEG image', 0, 'ff d8 ff', 'JPEG', 'SOI (FF D8), then the first marker, which starts FF.'],
    ['gif', 'GIF image', 0, '47 49 46 38 ?? 61', 'GIF', '"GIF87a" or "GIF89a".'],
    ['pdf', 'PDF document', 0, '25 50 44 46 2d', 'PDF', '"%PDF-". Readers also accept it a little later in the file, which is how polyglots are made.'],
    ['zip', 'ZIP archive (also .docx, .xlsx, .jar, .apk)', 0, '50 4b 03 04', 'ZIP', '"PK" and a local file header. Readers actually start from the end of the file, which is why data can be put in front.'],
    ['zipempty', 'ZIP archive with no files', 0, '50 4b 05 06', 'ZIP', '"PK" and the end-of-central-directory record: an empty ZIP is only this record.'],
    ['gzip', 'gzip stream', 0, '1f 8b 08', 'gzip', 'ID1 ID2, then method 8 (deflate). The header can keep the original file name and time.'],
    ['sqlite', 'SQLite 3 database', 0, '53 51 4c 69 74 65 20 66 6f 72 6d 61 74 20 33 00', 'SQLite', '"SQLite format 3" and a NUL: 16 bytes nobody could mistake.'],
    ['wav', 'WAV audio (RIFF)', 0, '52 49 46 46 ?? ?? ?? ?? 57 41 56 45', 'RIFF', '"RIFF", a little-endian size, then the form type "WAVE".'],
    ['webp', 'WebP image (RIFF)', 0, '52 49 46 46 ?? ?? ?? ?? 57 45 42 50', 'RIFF', '"RIFF", size, "WEBP".'],
    ['mp4', 'MP4 / MOV / HEIC (ISO media)', 4, '66 74 79 70', 'ISO media', '"ftyp" at offset 4: the first box is the file type box, and the 4 bytes before it are its size.'],
    ['elf', 'ELF executable or library', 0, '7f 45 4c 46', 'ELF', 'DEL then "ELF". Byte 4 says 32 or 64 bit, byte 5 the byte order.'],
    ['macho64', 'Mach-O, 64-bit, little-endian', 0, 'cf fa ed fe', 'Mach-O', '0xFEEDFACF stored little-endian.'],
    ['fat', 'Mach-O universal binary (or a Java class)', 0, 'ca fe ba be', 'Mach-O', '0xCAFEBABE, big-endian. Java class files share the magic; the next number tells them apart.'],
    ['pe', 'DOS/Windows executable (MZ)', 0, '4d 5a', 'PE', '"MZ" (Mark Zbikowski). A PE file keeps the offset of its "PE\\0\\0" header at 0x3C.'],
    ['pcap', 'pcap capture, little-endian', 0, 'd4 c3 b2 a1', 'pcap', '0xA1B2C3D4 written by a little-endian machine.'],
    ['pcapbe', 'pcap capture, big-endian', 0, 'a1 b2 c3 d4', 'pcap', '0xA1B2C3D4 written big-endian.'],
    ['pcapng', 'pcapng capture', 0, '0a 0d 0d 0a', 'pcapng', 'A Section Header Block: its type mixes CR and LF on purpose, like PNG.'],
    ['dsstore', 'Finder .DS_Store', 0, '00 00 00 01 42 75 64 31', 'DS_Store', 'A 4-byte alignment word, then "Bud1": the buddy allocator the file is built on.'],
    ['bplist', 'binary property list', 0, '62 70 6c 69 73 74 30 30', 'bplist', '"bplist00".'],
    ['der', 'DER-encoded ASN.1 (often a certificate)', 0, '30 82', 'DER', 'A SEQUENCE (0x30) with a two-byte long-form length. Common, but only a hint.'],
    ['pem', 'PEM (Base64 text armour)', 0, '2d 2d 2d 2d 2d 42 45 47 49 4e', 'PEM', '"-----BEGIN": text, so it is a hint about the contents, not the bytes.'],
    ['utf16le', 'text, UTF-16 little-endian with a BOM', 0, 'ff fe', 'text', 'The byte-order mark U+FEFF written little-endian.'],
    ['utf8bom', 'text, UTF-8 with a BOM', 0, 'ef bb bf', 'text', 'U+FEFF in UTF-8. Optional, and often a nuisance to shell scripts.']
  ].map(function (s) { return { id: s[0], name: s[1], offset: s[2], pat: s[3].split(' ').map(function (b) { return b === '??' ? -1 : parseInt(b, 16); }), reader: s[4], note: s[5] }; });

  function matchAt(u8, sig) {
    var n = 0, i;
    for (i = 0; i < sig.pat.length; i++) {
      var o = sig.offset + i;
      if (o >= u8.length) break;
      if (sig.pat[i] !== -1 && u8[o] !== sig.pat[i]) break;
      n++;
    }
    return n;
  }
  // Every signature that matches in full, and the near misses: at least two fixed bytes right, but not all.
  function magic(u8) {
    var full = [], near = [];
    SIGS.forEach(function (s) {
      var n = matchAt(u8, s), fixed = 0, i;
      for (i = 0; i < n; i++) if (s.pat[i] !== -1) fixed++;
      if (n === s.pat.length) full.push({ sig: s, n: n });
      else if (fixed >= 2) near.push({ sig: s, n: n, bad: s.offset + n });
    });
    // a text guess when nothing binary matches
    var printable = 0, i, lim = Math.min(u8.length, 512);
    for (i = 0; i < lim; i++) if ((u8[i] >= 32 && u8[i] < 127) || u8[i] === 9 || u8[i] === 10 || u8[i] === 13) printable++;
    return { full: full, near: near, text: lim > 0 && printable / lim > 0.95, printable: lim ? printable / lim : 0 };
  }

  /* ---------------------------------------------------------------- entropy and the Hilbert curve */
  function entropy(u8, o, n) {
    o = o || 0; n = n === undefined ? u8.length - o : Math.min(n, u8.length - o);
    if (n <= 0) return 0;
    var c = new Array(256).fill(0), i, h = 0;
    for (i = o; i < o + n; i++) c[u8[i]]++;
    for (i = 0; i < 256; i++) if (c[i]) { var p = c[i] / n; h -= p * Math.log2(p); }
    return h;
  }
  function windows(u8, win) { var out = [], o; for (o = 0; o < u8.length; o += win) out.push(entropy(u8, o, win)); return out; }
  // The byte classes the #HEX map colours by (ByteMapRaster "Byte kinds"): zero, printable text, other low, high.
  function classify(b) { return b === 0 ? 'zero' : (b >= 32 && b < 127) || b === 9 || b === 10 || b === 13 ? 'text' : b === 255 ? 'ff' : b < 128 ? 'low' : 'high'; }
  // Hilbert curve: index d (0 .. n*n-1) to (x, y). n is a power of two. Neighbouring offsets stay neighbours on the picture.
  function d2xy(n, d) {
    var rx, ry, s, t = d, x = 0, y = 0;
    for (s = 1; s < n; s *= 2) {
      rx = 1 & (t / 2);
      ry = 1 & (t ^ rx);
      if (ry === 0) { if (rx === 1) { x = s - 1 - x; y = s - 1 - y; } var tmp = x; x = y; y = tmp; }
      x += s * rx; y += s * ry; t = Math.floor(t / 4);
    }
    return [x, y];
  }

  /* ---------------------------------------------------------------- CRC-32 and PNG chunks */
  var CRCT = (function () { var t = [], c, n, k; for (n = 0; n < 256; n++) { c = n; for (k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  function crc32(u, o, n) { o = o || 0; n = n === undefined ? u.length - o : n; var c = 0xFFFFFFFF, i; for (i = o; i < o + n; i++) c = CRCT[(c ^ u[i]) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; }
  function pngChunks(u8) {
    var out = [], o = 8;
    while (o + 12 <= u8.length) {
      var len = u32(u8, o), type = ascii(u8, o + 4, 4);
      if (o + 12 + len > u8.length) { out.push({ off: o, len: len, type: type, cut: true }); break; }
      var stored = u32(u8, o + 8 + len), calc = crc32(u8, o + 4, 4 + len);
      out.push({ off: o, len: len, type: type, data: o + 8, crcOff: o + 8 + len, stored: stored, calc: calc, ok: stored === calc });
      o += 12 + len;
      if (type === 'IEND') break;
    }
    return { chunks: out, end: o, trailing: u8.length - o };
  }
  // Try all 256 values of one byte inside a chunk: which make the computed CRC equal the stored one?
  function crcCandidates(u8, chunk, off) {
    var c = new Uint8Array(u8), hits = [], v;
    for (v = 0; v < 256; v++) { c[off] = v; if (crc32(c, chunk.off + 4, 4 + chunk.len) === chunk.stored) hits.push(v); }
    return hits;
  }

  /* ---------------------------------------------------------------- .DS_Store */
  function dsstore(u8) {
    if (u8.length < 36 || u32(u8, 0) !== 1 || ascii(u8, 4, 4) !== 'Bud1') return null;
    var B = 4, rootOff = u32(u8, 8);
    var r = B + rootOff, count = u32(u8, r), addrs = [], i;
    for (i = 0; i < count; i++) addrs.push(u32(u8, r + 8 + 4 * i));
    var p = r + 8 + 4 * (Math.ceil(count / 256) * 256), toc = {}, nt = u32(u8, p); p += 4;
    for (i = 0; i < nt; i++) { var l = u8[p]; var nm = ascii(u8, p + 1, l); toc[nm] = u32(u8, p + 1 + l); p += 5 + l; }
    function block(n) { var a = addrs[n]; return { off: B + (a & ~31), size: 1 << (a & 31) }; }
    if (toc.DSDB === undefined) return { addrs: addrs, toc: toc, records: [] };
    var db = block(toc.DSDB).off, root = u32(u8, db), recs = [];
    function node(n) {
      var o = block(n).off, P = u32(u8, o), cnt = u32(u8, o + 4), q = o + 8, k;
      for (k = 0; k < cnt; k++) {
        if (P) { node(u32(u8, q)); q += 4; }
        var nlen = u32(u8, q), name = '';
        for (var j = 0; j < nlen; j++) name += String.fromCharCode(u16(u8, q + 4 + 2 * j));
        q += 4 + 2 * nlen;
        var code = ascii(u8, q, 4), type = ascii(u8, q + 4, 4), at = q;
        q += 8;
        var val, sz;
        if (type === 'long' || type === 'shor') { val = u32(u8, q); sz = 4; }
        else if (type === 'bool') { val = !!u8[q]; sz = 1; }
        else if (type === 'blob') { sz = 4 + u32(u8, q); val = u8.subarray(q + 4, q + sz); }
        else if (type === 'ustr') { var ul = u32(u8, q); val = ''; for (j = 0; j < ul; j++) val += String.fromCharCode(u16(u8, q + 4 + 2 * j)); sz = 4 + 2 * ul; }
        else if (type === 'comp' || type === 'dutc') { val = u64n(u8, q); sz = 8; }
        else if (type === 'type') { val = ascii(u8, q, 4); sz = 4; }
        else break;
        q += sz;
        recs.push({ name: name, code: code, type: type, value: val, off: at - 4 - 2 * nlen });
      }
      if (P) node(P);
    }
    node(root);
    return { addrs: addrs, toc: toc, records: recs };
  }

  /* ---------------------------------------------------------------- hashes (synchronous, so labs can redraw as you type) */
  function sha256(m) {
    var K = [0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5, 0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
      0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da, 0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
      0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85, 0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
      0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3, 0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2];
    var H = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19];
    var l = m.length, n = ((l + 9 + 63) >> 6) << 6, b = new Uint8Array(n), w = new Array(64), i, j;
    b.set(m); b[l] = 0x80;
    var bits = l * 8; b[n - 4] = (bits >>> 24) & 255; b[n - 3] = (bits >>> 16) & 255; b[n - 2] = (bits >>> 8) & 255; b[n - 1] = bits & 255;
    b[n - 5] = Math.floor(l / 0x20000000) & 255;
    function rr(x, k) { return (x >>> k) | (x << (32 - k)); }
    for (i = 0; i < n; i += 64) {
      for (j = 0; j < 16; j++) w[j] = u32(b, i + 4 * j);
      for (j = 16; j < 64; j++) { var s0 = rr(w[j - 15], 7) ^ rr(w[j - 15], 18) ^ (w[j - 15] >>> 3), s1 = rr(w[j - 2], 17) ^ rr(w[j - 2], 19) ^ (w[j - 2] >>> 10); w[j] = (w[j - 16] + s0 + w[j - 7] + s1) | 0; }
      var a = H[0], c = H[1], d = H[2], e = H[3], f = H[4], g = H[5], hh = H[6], k = H[7];
      for (j = 0; j < 64; j++) {
        var S1 = rr(f, 6) ^ rr(f, 11) ^ rr(f, 25), ch = (f & g) ^ (~f & hh), t1 = (k + S1 + ch + K[j] + w[j]) | 0;
        var S0 = rr(a, 2) ^ rr(a, 13) ^ rr(a, 22), mj = (a & c) ^ (a & d) ^ (c & d), t2 = (S0 + mj) | 0;
        k = hh; hh = g; g = f; f = (e + t1) | 0; e = d; d = c; c = a; a = (t1 + t2) | 0;
      }
      H[0] = (H[0] + a) | 0; H[1] = (H[1] + c) | 0; H[2] = (H[2] + d) | 0; H[3] = (H[3] + e) | 0; H[4] = (H[4] + f) | 0; H[5] = (H[5] + g) | 0; H[6] = (H[6] + hh) | 0; H[7] = (H[7] + k) | 0;
    }
    var out = new Uint8Array(32);
    for (i = 0; i < 8; i++) { out[4 * i] = H[i] >>> 24; out[4 * i + 1] = (H[i] >>> 16) & 255; out[4 * i + 2] = (H[i] >>> 8) & 255; out[4 * i + 3] = H[i] & 255; }
    return out;
  }
  function sha1(m) {
    var H = [0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0], l = m.length, n = ((l + 9 + 63) >> 6) << 6, b = new Uint8Array(n), w = new Array(80), i, j;
    b.set(m); b[l] = 0x80; var bits = l * 8; b[n - 4] = (bits >>> 24) & 255; b[n - 3] = (bits >>> 16) & 255; b[n - 2] = (bits >>> 8) & 255; b[n - 1] = bits & 255; b[n - 5] = Math.floor(l / 0x20000000) & 255;
    function rl(x, k) { return (x << k) | (x >>> (32 - k)); }
    for (i = 0; i < n; i += 64) {
      for (j = 0; j < 16; j++) w[j] = u32(b, i + 4 * j);
      for (j = 16; j < 80; j++) w[j] = rl(w[j - 3] ^ w[j - 8] ^ w[j - 14] ^ w[j - 16], 1);
      var a = H[0], c = H[1], d = H[2], e = H[3], f = H[4];
      for (j = 0; j < 80; j++) {
        var fn = j < 20 ? (c & d) | (~c & e) : j < 40 ? c ^ d ^ e : j < 60 ? (c & d) | (c & e) | (d & e) : c ^ d ^ e;
        var kk = j < 20 ? 0x5A827999 : j < 40 ? 0x6ED9EBA1 : j < 60 ? 0x8F1BBCDC : 0xCA62C1D6, t = (rl(a, 5) + fn + f + kk + w[j]) | 0;
        f = e; e = d; d = rl(c, 30); c = a; a = t;
      }
      H[0] = (H[0] + a) | 0; H[1] = (H[1] + c) | 0; H[2] = (H[2] + d) | 0; H[3] = (H[3] + e) | 0; H[4] = (H[4] + f) | 0;
    }
    var out = new Uint8Array(20);
    for (i = 0; i < 5; i++) { out[4 * i] = H[i] >>> 24; out[4 * i + 1] = (H[i] >>> 16) & 255; out[4 * i + 2] = (H[i] >>> 8) & 255; out[4 * i + 3] = H[i] & 255; }
    return out;
  }
  function hmac256(key, msg) {
    if (key.length > 64) key = sha256(key);
    var k = new Uint8Array(64), i; k.set(key);
    var ip = new Uint8Array(64 + msg.length), op = new Uint8Array(64 + 32);
    for (i = 0; i < 64; i++) { ip[i] = k[i] ^ 0x36; op[i] = k[i] ^ 0x5c; }
    ip.set(msg, 64); op.set(sha256(ip), 64);
    return sha256(op);
  }
  function hexOf(u8, sep) { return hex(u8, 0, u8.length, sep === undefined ? '' : sep); }

  /* ---------------------------------------------------------------- DER, X.509 and chains */
  var OIDS = {
    '1.2.840.113549.1.1.1': 'rsaEncryption', '1.2.840.113549.1.1.11': 'sha256WithRSAEncryption', '1.2.840.10045.2.1': 'ecPublicKey', '1.2.840.10045.4.3.2': 'ecdsa-with-SHA256',
    '2.5.4.3': 'commonName (CN)', '2.5.4.6': 'countryName (C)', '2.5.4.10': 'organizationName (O)', '2.5.4.11': 'organizationalUnitName (OU)',
    '2.5.29.14': 'subjectKeyIdentifier', '2.5.29.15': 'keyUsage', '2.5.29.17': 'subjectAltName', '2.5.29.19': 'basicConstraints', '2.5.29.31': 'cRLDistributionPoints',
    '2.5.29.32': 'certificatePolicies', '2.5.29.35': 'authorityKeyIdentifier', '2.5.29.37': 'extKeyUsage', '1.3.6.1.5.5.7.1.1': 'authorityInfoAccess',
    '1.3.6.1.5.5.7.3.1': 'serverAuth', '1.3.6.1.5.5.7.3.2': 'clientAuth', '1.3.6.1.5.5.7.48.1': 'ocsp', '1.3.6.1.5.5.7.48.2': 'caIssuers',
    '1.3.6.1.4.1.11129.2.4.2': 'embedded SCT list (Certificate Transparency)'
  };
  var TAGS = { 1: 'BOOLEAN', 2: 'INTEGER', 3: 'BIT STRING', 4: 'OCTET STRING', 5: 'NULL', 6: 'OBJECT IDENTIFIER', 12: 'UTF8String', 16: 'SEQUENCE', 17: 'SET', 19: 'PrintableString', 22: 'IA5String', 23: 'UTCTime', 24: 'GeneralizedTime' };
  function oidName(o) { return OIDS[o] || ''; }
  function oidDecode(u8, o, n) {
    var parts = [], v = 0, i;
    for (i = o; i < o + n; i++) { v = v * 128 + (u8[i] & 0x7f); if (!(u8[i] & 0x80)) { parts.push(v); v = 0; } }
    if (!parts.length) return '';
    var first = parts[0] < 40 ? 0 : parts[0] < 80 ? 1 : 2;
    return [first, parts[0] - 40 * first].concat(parts.slice(1)).join('.');
  }
  // One TLV: tag byte(s), length (short or long form), value. Returns the tree; a constructed value is parsed into children.
  function der(u8, o, end, depth) {
    o = o || 0; end = end === undefined ? u8.length : end; depth = depth || 0;
    var out = [];
    while (o < end) {
      var t = u8[o], cls = t >> 6, cons = !!(t & 0x20), num = t & 0x1f, p = o + 1;
      if (num === 0x1f) { num = 0; while (p < end && u8[p] & 0x80) { num = num * 128 + (u8[p] & 0x7f); p++; } num = num * 128 + (u8[p] & 0x7f); p++; }
      if (p >= end) throw new Error('truncated at 0x' + hx(o, 4));
      var lb = u8[p++], len, lenBytes = [];
      if (lb < 0x80) len = lb;
      else if (lb === 0x80) throw new Error('indefinite length (BER, not DER) at 0x' + hx(o, 4));
      else { var k = lb & 0x7f; len = 0; for (var i = 0; i < k; i++) { lenBytes.push(u8[p]); len = len * 256 + u8[p++]; } }
      var node = { off: o, hlen: p - o, len: len, end: p + len, tag: t, cls: cls, cons: cons, num: num, lenForm: lb < 0x80 ? 'short' : 'long', lenBytes: lenBytes, depth: depth };
      if (node.end > end) throw new Error('length runs past its parent at 0x' + hx(o, 4));
      node.name = cls === 0 ? (TAGS[num] || 'universal ' + num) : cls === 2 ? '[' + num + ']' + (cons ? '' : ' (implicit)') : (['universal', 'application', 'context', 'private'][cls] + ' ' + num);
      if (cons) node.kids = der(u8, p, p + len, depth + 1);
      else if (cls === 0) {
        if (num === 6) { node.oid = oidDecode(u8, p, len); node.value = node.oid + (oidName(node.oid) ? ' ' + oidName(node.oid) : ''); }
        else if (num === 2) node.value = len <= 6 ? String(u64n(new Uint8Array(8 - len).length ? concat(new Uint8Array(8 - len), u8.subarray(p, p + len)) : u8.subarray(p, p + 8), 0)) : '0x' + hex(u8, p, Math.min(len, 12), '') + (len > 12 ? '… (' + len + ' bytes)' : '');
        else if (num === 12 || num === 19 || num === 22) node.value = utf8(u8.subarray(p, p + len));
        else if (num === 23 || num === 24) node.value = ascii(u8, p, len);
        else if (num === 1) node.value = u8[p] ? 'TRUE' : 'FALSE';
        else if (num === 5) node.value = '';
        else if (num === 4 && len && (u8[p] === 0x30 || u8[p] === 0x04 || u8[p] === 0x03)) { try { node.kids = der(u8, p, p + len, depth + 1); node.wrapped = true; } catch (e) { node.value = hex(u8, p, Math.min(len, 16)); } }
        else if (num === 3 && len > 1 && u8[p] === 0 && u8[p + 1] === 0x30) { try { node.kids = der(u8, p + 1, p + len, depth + 1); node.wrapped = true; } catch (e) { node.value = hex(u8, p, Math.min(len, 16)); } }
        else node.value = hex(u8, p, Math.min(len, 16)) + (len > 16 ? ' …' : '');
      } else if (cls === 2 && !cons) node.value = /[\x20-\x7e]/.test(String.fromCharCode(u8[p] || 0)) ? ascii(u8, p, len) : hex(u8, p, Math.min(len, 16));
      out.push(node);
      o = node.end;
    }
    return out;
  }
  function concat(a, b) { var c = new Uint8Array(a.length + b.length); c.set(a); c.set(b, a.length); return c; }
  function derTime(s) {   // UTCTime YYMMDDHHMMSSZ or GeneralizedTime YYYYMMDDHHMMSSZ -> ms
    var y, r;
    if (s.length === 13) { y = +s.slice(0, 2); y += y < 50 ? 2000 : 1900; r = s.slice(2); } else { y = +s.slice(0, 4); r = s.slice(4); }
    return Date.UTC(y, +r.slice(0, 2) - 1, +r.slice(2, 4), +r.slice(4, 6), +r.slice(6, 8), +r.slice(8, 10));
  }
  function nameOf(seq) {
    return (seq.kids || []).map(function (set) { var atv = set.kids[0], o = atv.kids[0].oid, v = atv.kids[1].value; return ({ '2.5.4.3': 'CN', '2.5.4.6': 'C', '2.5.4.10': 'O', '2.5.4.11': 'OU' }[o] || o) + '=' + v; }).join(', ');
  }
  function x509(u8) {
    var t = der(u8)[0], tbs = t.kids[0], k = tbs.kids, i = 0;
    var c = { der: u8, tree: t };
    if (k[0].cls === 2 && k[0].num === 0) i = 1;
    c.serial = k[i].value; c.sigAlg = k[i + 1].kids[0].value; c.issuer = nameOf(k[i + 2]);
    c.notBefore = derTime(k[i + 3].kids[0].value); c.notAfter = derTime(k[i + 3].kids[1].value);
    c.subject = nameOf(k[i + 4]); c.keyAlg = k[i + 5].kids[0].kids[0].value;
    c.cn = (/CN=([^,]+)/.exec(c.subject) || [])[1] || '';
    c.sans = []; c.ca = false; c.ski = ''; c.aki = ''; c.exts = [];
    var ext = k.filter(function (n) { return n.cls === 2 && n.num === 3; })[0];
    if (ext) ext.kids[0].kids.forEach(function (e) {
      var oid = e.kids[0].oid, val = e.kids[e.kids.length - 1], crit = e.kids.length === 3;
      c.exts.push({ oid: oid, name: oidName(oid) || oid, critical: crit, node: e });
      if (oid === '2.5.29.17') val.kids[0].kids.forEach(function (g) { c.sans.push(g.num === 2 ? g.value : g.num === 7 ? (g.len === 4 ? Array.prototype.join.call(u8.subarray(g.off + g.hlen, g.end), '.') : 'IPv6 ' + hex(u8, g.off + g.hlen, g.len, '')) : g.value); });
      if (oid === '2.5.29.19') c.ca = !!(val.kids[0].kids && val.kids[0].kids[0] && val.kids[0].kids[0].num === 1 && val.kids[0].kids[0].value === 'TRUE');
      if (oid === '2.5.29.14') c.ski = hex(u8, val.kids[0].off + val.kids[0].hlen, val.kids[0].len, '');
      if (oid === '2.5.29.35') { var ki = val.kids[0].kids[0]; c.aki = hex(u8, ki.off + ki.hlen, ki.len, ''); }
    });
    c.selfIssued = c.subject === c.issuer;
    return c;
  }
  // RFC 9525: a wildcard stands for exactly one whole left-most label.
  function nameMatches(pattern, host) {
    pattern = pattern.toLowerCase(); host = host.toLowerCase().replace(/\.$/, '');
    if (pattern === host) return true;
    if (pattern.indexOf('*.') !== 0) return false;
    var rest = pattern.slice(2), dot = host.indexOf('.');
    return dot > 0 && host.slice(dot + 1) === rest;
  }
  // A model of path building and checking (not of signature maths: a certificate here is "signed by" the one whose SKI its AKI names).
  // Returns every check in order, like the client would read them, and the first that fails.
  function chainVerify(o) {
    var leaf = o.leaf, pool = (o.inters || []).concat(o.roots || []), roots = o.roots || [], now = o.now, host = o.host;
    var path = [leaf], cur = leaf, steps = [], guard = 0;
    while (!cur.selfIssued && guard++ < 6) {
      var up = pool.filter(function (c) { return c.ski && c.ski === cur.aki && c.subject === cur.issuer; })[0];
      if (!up) break;
      path.push(up); cur = up;
    }
    var top = path[path.length - 1], anchored = roots.some(function (r) { return r.der.length === top.der.length && hexOf(sha256(r.der)) === hexOf(sha256(top.der)); });
    function step(ok, what, fail) { steps.push({ ok: ok, what: what, fail: fail }); return ok; }
    var first = null;
    function check(ok, what, fail, code) { step(ok, what, fail); if (!ok && !first) first = { code: code, message: fail }; }
    check(anchored, 'Build a path to a root you trust: ' + path.map(function (c) { return c.cn || c.subject; }).join(' → '),
      top.selfIssued ? (path.length === 1 ? 'The certificate is self-signed, and nothing you trust vouches for it.' : 'The chain ends at a root that is not in your trust store.')
        : 'The chain stops at “' + (top.cn || top.subject) + '”: its issuer “' + top.issuer.replace(/.*CN=/, '') + '” was not sent and is not in your store (incomplete chain).', top.selfIssued ? (path.length === 1 ? 'self-signed' : 'untrusted-root') : 'incomplete');
    path.forEach(function (c, i) {
      check(now >= c.notBefore, (i ? 'Issuer ' : '') + '“' + (c.cn || c.subject) + '” is valid from ' + new Date(c.notBefore).toISOString().slice(0, 10), 'Not valid yet: “' + (c.cn || c.subject) + '” starts on ' + new Date(c.notBefore).toISOString().slice(0, 10) + '.', 'not-yet-valid');
      check(now <= c.notAfter, '“' + (c.cn || c.subject) + '” is valid until ' + new Date(c.notAfter).toISOString().slice(0, 10), 'Expired: “' + (c.cn || c.subject) + '” ended on ' + new Date(c.notAfter).toISOString().slice(0, 10) + '.', 'expired');
      if (i) check(c.ca, '“' + (c.cn || c.subject) + '” may sign certificates (CA:TRUE)', '“' + (c.cn || c.subject) + '” is not a CA, so it cannot vouch for anything.', 'not-ca');
    });
    var names = leaf.sans.length ? leaf.sans : [leaf.cn];
    check(names.some(function (n) { return nameMatches(n, host); }), 'The name you asked for, ' + host + ', is in the certificate (' + names.join(', ') + ')',
      'Wrong host: the certificate is for ' + names.join(', ') + ', not ' + host + '.', 'hostname');
    return { ok: !first, first: first, steps: steps, path: path };
  }

  /* ---------------------------------------------------------------- pcap and the packets inside */
  function pcap(u8) {
    var m = u32(u8, 0, true), le;
    if (m === 0xa1b2c3d4) le = true; else if (m === 0xd4c3b2a1) le = false; else return null;
    var g = { le: le, magic: hex(u8, 0, 4), major: u16(u8, 4, le), minor: u16(u8, 6, le), snaplen: u32(u8, 16, le), linktype: u32(u8, 20, le), records: [] };
    var o = 24;
    while (o + 16 <= u8.length) {
      var incl = u32(u8, o + 8, le);
      g.records.push({ off: o, sec: u32(u8, o, le), usec: u32(u8, o + 4, le), incl: incl, orig: u32(u8, o + 12, le), frame: o + 16 });
      o += 16 + incl;
    }
    return g;
  }
  function ipStr(u8, o) { return u8[o] + '.' + u8[o + 1] + '.' + u8[o + 2] + '.' + u8[o + 3]; }
  function ipCsum(hdr) {   // one's-complement sum of 16-bit words, with the checksum field (bytes 10-11) counted as zero
    var s = 0, words = [], i;
    for (i = 0; i < hdr.length; i += 2) { var w = i === 10 ? 0 : (hdr[i] << 8) | (hdr[i + 1] || 0); words.push(w); s += w; }
    var folded = s; while (folded >> 16) folded = (folded & 0xffff) + (folded >> 16);
    return { words: words, sum: s, folded: folded, csum: (~folded) & 0xffff };
  }
  var TCPF = ['FIN', 'SYN', 'RST', 'PSH', 'ACK', 'URG', 'ECE', 'CWR'];
  // Fields of one Ethernet frame, each with its offset inside the frame: what #HEX → Structure shows for a packet.
  function dissect(u8, o, n) {
    var f = [], L = [];
    function add(layer, name, off, len, val) { f.push({ layer: layer, name: name, off: off - o, len: len, val: String(val) }); }
    function mac(p) { return hex(u8, p, 6, ':'); }
    add('Ethernet', 'destination', o, 6, mac(o)); add('Ethernet', 'source', o + 6, 6, mac(o + 6));
    var et = u16(u8, o + 12); add('Ethernet', 'type', o + 12, 2, '0x' + hx(et, 4) + (et === 0x0800 ? ' IPv4' : ''));
    L.push('Ethernet');
    if (et !== 0x0800) return { fields: f, layers: L, summary: 'not IPv4' };
    var ip = o + 14, ihl = (u8[ip] & 15) * 4, proto = u8[ip + 9], tot = u16(u8, ip + 2);
    add('IPv4', 'version and header length', ip, 1, 'version ' + (u8[ip] >> 4) + ', ' + ihl + ' bytes');
    add('IPv4', 'total length', ip + 2, 2, tot); add('IPv4', 'identification', ip + 4, 2, '0x' + hx(u16(u8, ip + 4), 4));
    add('IPv4', 'flags and fragment offset', ip + 6, 2, (u8[ip + 6] & 0x40 ? "don't fragment" : '') + ', offset ' + (u16(u8, ip + 6) & 0x1fff));
    add('IPv4', 'TTL', ip + 8, 1, u8[ip + 8]); add('IPv4', 'protocol', ip + 9, 1, proto + ({ 6: ' TCP', 17: ' UDP', 1: ' ICMP' }[proto] || ''));
    var cs = ipCsum(u8.subarray(ip, ip + ihl));
    add('IPv4', 'header checksum', ip + 10, 2, '0x' + hx(u16(u8, ip + 10), 4) + (cs.csum === u16(u8, ip + 10) ? ' (correct)' : ' (should be 0x' + hx(cs.csum, 4) + ')'));
    add('IPv4', 'source', ip + 12, 4, ipStr(u8, ip + 12)); add('IPv4', 'destination', ip + 16, 4, ipStr(u8, ip + 16));
    L.push('IPv4');
    var t = ip + ihl, src = ipStr(u8, ip + 12), dst = ipStr(u8, ip + 16), sum = src + ' → ' + dst;
    if (proto === 17) {
      L.push('UDP');
      var sp = u16(u8, t), dp = u16(u8, t + 2);
      add('UDP', 'source port', t, 2, sp); add('UDP', 'destination port', t + 2, 2, dp); add('UDP', 'length', t + 4, 2, u16(u8, t + 4)); add('UDP', 'checksum', t + 6, 2, '0x' + hx(u16(u8, t + 6), 4));
      if (sp === 53 || dp === 53) {
        var d = t + 8, qd = u16(u8, d + 4), an = u16(u8, d + 6), q = d + 12, labels = [], p = q;
        add('DNS', 'transaction id', d, 2, '0x' + hx(u16(u8, d), 4)); add('DNS', 'flags', d + 2, 2, '0x' + hx(u16(u8, d + 2), 4) + (u8[d + 2] & 0x80 ? ' response' : ' query'));
        add('DNS', 'questions / answers', d + 4, 4, qd + ' / ' + an);
        while (u8[p]) { labels.push(ascii(u8, p + 1, u8[p])); p += 1 + u8[p]; }
        add('DNS', 'query name (length-prefixed labels)', q, p + 1 - q, labels.join('.'));
        add('DNS', 'type, class', p + 1, 4, u16(u8, p + 1) + ' (A), ' + u16(u8, p + 3) + ' (IN)');
        if (an) { var ap = p + 5; add('DNS', 'answer: name pointer', ap, 2, '0x' + hx(u16(u8, ap), 4) + ' → offset ' + (u16(u8, ap) & 0x3fff)); add('DNS', 'answer: TTL', ap + 6, 4, u32(u8, ap + 6)); add('DNS', 'answer: address', ap + 12, 4, ipStr(u8, ap + 12)); }
        L.push('DNS');
        sum += '  DNS ' + (u8[d + 2] & 0x80 ? 'answer ' : 'query ') + labels.join('.') + (an ? ' → ' + ipStr(u8, p + 5 + 12) : '');
      } else sum += '  UDP ' + sp + ' → ' + dp;
    } else if (proto === 6) {
      L.push('TCP');
      var off = (u8[t + 12] >> 4) * 4, fl = u8[t + 13], names = TCPF.filter(function (x, i) { return fl & (1 << i); });
      add('TCP', 'source port', t, 2, u16(u8, t)); add('TCP', 'destination port', t + 2, 2, u16(u8, t + 2));
      add('TCP', 'sequence number', t + 4, 4, u32(u8, t + 4)); add('TCP', 'acknowledgment number', t + 8, 4, u32(u8, t + 8));
      add('TCP', 'header length', t + 12, 1, off + ' bytes'); add('TCP', 'flags', t + 13, 1, '0x' + hx(fl) + ' = ' + (fl.toString(2).padStart(8, '0')) + ' ' + names.join(' '));
      add('TCP', 'window', t + 14, 2, u16(u8, t + 14)); add('TCP', 'checksum', t + 16, 2, '0x' + hx(u16(u8, t + 16), 4));
      if (off > 20) add('TCP', 'options', t + 20, off - 20, hex(u8, t + 20, off - 20));
      var pl = ip + tot - (t + off);
      if (pl > 0) { add('HTTP', 'payload', t + off, pl, ascii(u8, t + off, Math.min(pl, 40)).replace(/\.\./g, ' ')); L.push('payload'); }
      sum += '  TCP ' + u16(u8, t) + ' → ' + u16(u8, t + 2) + ' [' + names.join(', ') + ']' + (pl > 0 ? ' ' + pl + ' bytes: ' + ascii(u8, t + off, Math.min(pl, 26)).split('.')[0] : '');
    }
    return { fields: f, layers: L, summary: sum, ip: ip - o, ihl: ihl };
  }

  /* ---------------------------------------------------------------- executables */
  var CPUS = { 0x01000007: 'x86_64', 0x0100000c: 'arm64', 7: 'i386', 12: 'arm' };
  var LCS = { 0x19: 'LC_SEGMENT_64', 0xC: 'LC_LOAD_DYLIB', 0xE: 'LC_LOAD_DYLINKER', 0x1B: 'LC_UUID', 0x32: 'LC_BUILD_VERSION', 0x80000028: 'LC_MAIN', 0x1D: 'LC_CODE_SIGNATURE',
    0x8000001c: 'LC_RPATH', 0x80000018: 'LC_LOAD_WEAK_DYLIB', 0x2: 'LC_SYMTAB', 0xB: 'LC_DYSYMTAB', 0x80000022: 'LC_DYLD_INFO_ONLY', 0x26: 'LC_FUNCTION_STARTS', 0x2A: 'LC_SOURCE_VERSION' };
  function machoThin(u8, base) {
    if (u32(u8, base, true) !== 0xfeedfacf) return null;
    var cpu = u32(u8, base + 4, true), n = u32(u8, base + 16, true), o = base + 32, cmds = [], dylibs = [], rpaths = [], segs = [], sig = null, i;
    for (i = 0; i < n; i++) {
      var cmd = u32(u8, o, true), sz = u32(u8, o + 4, true), c = { off: o - base, size: sz, cmd: cmd, name: LCS[cmd] || '0x' + hx(cmd, 8), detail: '' };
      if (cmd === 0x19) {
        c.seg = cstr(u8, o + 8, 16); var ns = u32(u8, o + 64, true), prot = u32(u8, o + 60, true);
        c.detail = c.seg + ' ' + ['---', 'r--', '-w-', 'rw-', '--x', 'r-x', '-wx', 'rwx'][prot & 7];
        c.sects = [];
        for (var s = 0; s < ns; s++) { var so = o + 72 + 80 * s; c.sects.push({ name: cstr(u8, so, 16), seg: cstr(u8, so + 16, 16), size: u64n(u8, so + 40, true), off: u32(u8, so + 48, true) }); }
        segs.push({ name: c.seg, fileoff: u64n(u8, o + 40, true), filesize: u64n(u8, o + 48, true), prot: prot, sects: c.sects });
        if (ns) c.detail += ', sections ' + c.sects.map(function (x) { return x.name; }).join(' ');
      } else if (cmd === 0xC || cmd === 0x80000018) { c.path = cstr(u8, o + u32(u8, o + 8, true)); c.detail = c.path; dylibs.push(c.path); }
      else if (cmd === 0xE || cmd === 0x8000001c) { c.path = cstr(u8, o + u32(u8, o + 8, true)); c.detail = c.path; if (cmd === 0x8000001c) rpaths.push(c.path); }
      else if (cmd === 0x1B) c.detail = hex(u8, o + 8, 16, '').toUpperCase().replace(/^(.{8})(.{4})(.{4})(.{4})/, '$1-$2-$3-$4-');
      else if (cmd === 0x32) { var mn = u32(u8, o + 12, true); c.detail = 'platform ' + (u32(u8, o + 8, true) === 1 ? 'macOS' : u32(u8, o + 8, true)) + ', minimum ' + (mn >> 16) + '.' + ((mn >> 8) & 255); }
      else if (cmd === 0x80000028) c.detail = 'entry at file offset 0x' + hx(u64n(u8, o + 8, true), 4);
      else if (cmd === 0x1D) { sig = { off: u32(u8, o + 8, true), size: u32(u8, o + 12, true) }; c.detail = sig.size + ' bytes at 0x' + hx(sig.off, 4); }
      cmds.push(c); o += sz;
    }
    var flags = '';
    if (sig) { var so2 = base + sig.off; if (u32(u8, so2) === 0xfade0cc0) { var cdo = so2 + u32(u8, so2 + 16); if (u32(u8, cdo) === 0xfade0c02) { var fl = u32(u8, cdo + 12); flags = (fl & 2 ? 'adhoc' : '') + (fl & 0x20000 ? ', linker-signed' : ''); sig.ident = cstr(u8, cdo + u32(u8, cdo + 20)); sig.flags = flags; sig.slots = u32(u8, cdo + 28); sig.limit = u32(u8, cdo + 32); sig.hashOff = cdo + u32(u8, cdo + 16); } } }
    var foreign = dylibs.filter(function (p) { return !/^\/usr\/lib\//.test(p) && !/^\/System\/Library\//.test(p); });
    return { arch: CPUS[cpu] || '0x' + hx(cpu, 8), ncmds: n, cmds: cmds, dylibs: dylibs, rpaths: rpaths, segs: segs, sig: sig, foreign: foreign };
  }
  function macho(u8) {
    var m = u32(u8, 0);
    if (m === 0xcafebabe) {
      var n = u32(u8, 4), arches = [], i;
      if (n > 30) return null;   // a Java class file: the "count" is a version number
      for (i = 0; i < n; i++) { var o = 8 + 20 * i, a = { cpu: CPUS[u32(u8, o)] || hx(u32(u8, o), 8), off: u32(u8, o + 8), size: u32(u8, o + 12), align: u32(u8, o + 16) }; a.thin = machoThin(u8, a.off); arches.push(a); }
      return { fat: true, arches: arches };
    }
    var t = machoThin(u8, 0);
    return t ? { fat: false, arches: [{ cpu: t.arch, off: 0, size: u8.length, align: 0, thin: t }] } : null;
  }
  function elf(u8) {
    if (u32(u8, 0) !== 0x7f454c46 || u8[4] !== 2) return null;
    var shoff = u64n(u8, 0x28, true), shn = u16(u8, 0x3c, true), shstr = u16(u8, 0x3e, true), secs = [], i;
    var so = shoff + 64 * shstr, stro = u64n(u8, so + 0x18, true);
    for (i = 1; i < shn; i++) {
      var o = shoff + 64 * i, fl = u64n(u8, o + 8, true), type = u32(u8, o + 4, true);
      secs.push({ name: cstr(u8, stro + u32(u8, o, true)), type: type, off: u64n(u8, o + 0x18, true), size: u64n(u8, o + 0x20, true), r: !!(fl & 2), w: !!(fl & 1), x: !!(fl & 4), nobits: type === 8 });
    }
    var dyn = secs.filter(function (s) { return s.name === '.dynamic'; })[0], dstr = secs.filter(function (s) { return s.name === '.dynstr'; })[0], needed = [];
    if (dyn && dstr) for (i = dyn.off; i + 16 <= dyn.off + dyn.size; i += 16) { var tag = u64n(u8, i, true); if (tag === 1) needed.push(cstr(u8, dstr.off + u64n(u8, i + 8, true))); if (tag === 0) break; }
    return { sections: secs, needed: needed };
  }
  function pe(u8) {
    if (u16(u8, 0, true) !== 0x5a4d) return null;
    var p = u32(u8, 0x3c, true);
    if (u32(u8, p) !== 0x50450000) return null;
    var ns = u16(u8, p + 6, true), osz = u16(u8, p + 20, true), opt = p + 24, plus = u16(u8, opt, true) === 0x20b, sh = opt + osz, secs = [], i;
    for (i = 0; i < ns; i++) {
      var o = sh + 40 * i, ch = u32(u8, o + 36, true);
      secs.push({ name: cstr(u8, o, 8), vsize: u32(u8, o + 8, true), rva: u32(u8, o + 12, true), size: u32(u8, o + 16, true), off: u32(u8, o + 20, true), ch: ch, r: !!(ch & 0x40000000), w: !!(ch & 0x80000000), x: !!(ch & 0x20000000) });
    }
    function rva2off(r) { for (var j = 0; j < secs.length; j++) if (r >= secs[j].rva && r < secs[j].rva + Math.max(secs[j].vsize, secs[j].size)) return r - secs[j].rva + secs[j].off; return -1; }
    var dd = opt + (plus ? 112 : 96), impRva = u32(u8, dd + 8, true), imports = [];
    if (impRva) {
      var d = rva2off(impRva);
      while (d >= 0 && u32(u8, d + 12, true)) {
        var dll = { dll: cstr(u8, rva2off(u32(u8, d + 12, true))), funcs: [] }, ilt = rva2off(u32(u8, d, true) || u32(u8, d + 16, true));
        for (var k = 0; k < 512; k++) { var lo = u32(u8, ilt + (plus ? 8 : 4) * k, true), hi = plus ? u32(u8, ilt + 8 * k + 4, true) : 0; if (!lo && !hi) break; if ((plus ? hi : lo) & 0x80000000) dll.funcs.push('#' + (lo & 0xffff)); else dll.funcs.push(cstr(u8, rva2off(lo) + 2)); }
        imports.push(dll); d += 20;
      }
    }
    return { machine: u16(u8, p + 4, true), plus: plus, time: u32(u8, p + 8, true), sections: secs, imports: imports, wx: secs.filter(function (s) { return s.w && s.x; }).map(function (s) { return s.name; }) };
  }
  // One list of sections for any of the three formats, with permissions and entropy: what the itpsections lab draws.
  function sections(u8) {
    var e = elf(u8), p, m;
    if (e) return { fmt: 'ELF', list: e.sections.filter(function (s) { return !s.nobits && s.size; }).map(function (s) { return { name: s.name, off: s.off, size: s.size, r: s.r || !s.w, w: s.w, x: s.x, H: entropy(u8, s.off, s.size) }; }) };
    p = pe(u8);
    if (p) return { fmt: 'PE', list: p.sections.map(function (s) { return { name: s.name, off: s.off, size: s.size, r: s.r, w: s.w, x: s.x, H: entropy(u8, s.off, s.vsize ? Math.min(s.size, s.vsize) : s.size) }; }) };
    m = macho(u8);
    if (m) { var t = m.arches[m.arches.length - 1], b = t.off, out = []; t.thin.segs.forEach(function (sg) { sg.sects.forEach(function (s) { out.push({ name: sg.name + ',' + s.name, off: b + s.off, size: s.size, r: !!(sg.prot & 1), w: !!(sg.prot & 2), x: !!(sg.prot & 4), H: entropy(u8, b + s.off, s.size) }); }); }); return { fmt: 'Mach-O (' + t.cpu + ' slice)', list: out }; }
    return null;
  }

  /* ---------------------------------------------------------------- codecs */
  var B58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz', B32 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';
  var codec = {
    b64: { name: 'Base64', dec: function (s) { s = s.replace(/\s+/g, ''); if (!/^[A-Za-z0-9+/]*={0,2}$/.test(s) || s.length % 4 === 1) throw new Error('not Base64: only A–Z a–z 0–9 + / and = padding'); return b64(s + '==='.slice((s.length + 3) % 4)); }, enc: function (u) { return toB64(u); } },
    b64url: { name: 'Base64URL', dec: function (s) { s = s.replace(/\s+/g, ''); if (!/^[A-Za-z0-9_-]*=*$/.test(s)) throw new Error('not Base64URL: only A–Z a–z 0–9 - _'); s = s.replace(/=+$/, '').replace(/-/g, '+').replace(/_/g, '/'); return b64(s + '==='.slice((s.length + 3) % 4)); }, enc: function (u) { return toB64(u).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); } },
    b32: { name: 'Base32', dec: function (s) { s = s.replace(/[\s=]+/g, '').toUpperCase(); if (!/^[A-Z2-7]*$/.test(s)) throw new Error('not Base32: only A–Z and 2–7'); var bits = 0, v = 0, out = []; for (var i = 0; i < s.length; i++) { v = (v << 5) | B32.indexOf(s[i]); bits += 5; if (bits >= 8) { out.push((v >>> (bits - 8)) & 255); bits -= 8; } } return new Uint8Array(out); },
      enc: function (u) { var bits = 0, v = 0, out = ''; for (var i = 0; i < u.length; i++) { v = (v << 8) | u[i]; bits += 8; while (bits >= 5) { out += B32[(v >>> (bits - 5)) & 31]; bits -= 5; } } if (bits) out += B32[(v << (5 - bits)) & 31]; while (out.length % 8) out += '='; return out; } },
    b58: { name: 'Base58', dec: function (s) { s = s.trim(); var n = [0], i, j; for (i = 0; i < s.length; i++) { var c = B58.indexOf(s[i]); if (c < 0) throw new Error('not Base58: no 0, O, I or l'); var carry = c; for (j = 0; j < n.length; j++) { carry += n[j] * 58; n[j] = carry & 255; carry >>= 8; } while (carry) { n.push(carry & 255); carry >>= 8; } } var z = 0; while (s[z] === '1') z++; var out = n.reverse(); while (out.length > 1 && out[0] === 0) out.shift(); if (out.length === 1 && out[0] === 0 && s.length) out = []; return new Uint8Array(new Array(z).fill(0).concat(out)); },
      enc: function (u) { var d = [], i, j; for (i = 0; i < u.length; i++) { var carry = u[i]; for (j = 0; j < d.length; j++) { carry += d[j] * 256; d[j] = carry % 58; carry = Math.floor(carry / 58); } while (carry) { d.push(carry % 58); carry = Math.floor(carry / 58); } } var s = ''; for (i = 0; i < u.length && u[i] === 0; i++) s += '1'; for (i = d.length - 1; i >= 0; i--) s += B58[d[i]]; return s; } },
    a85: { name: 'Ascii85', dec: function (s) { s = s.replace(/\s+/g, '').replace(/^<~/, '').replace(/~>$/, ''); var out = [], i = 0; while (i < s.length) { if (s[i] === 'z') { out.push(0, 0, 0, 0); i++; continue; } var chunk = s.substr(i, 5), pad = 5 - chunk.length; chunk += 'uuuuu'.slice(0, pad); var v = 0; for (var k = 0; k < 5; k++) { var c = chunk.charCodeAt(k) - 33; if (c < 0 || c > 84) throw new Error('not Ascii85: characters ! to u'); v = v * 85 + c; } var b = [(v >>> 24) & 255, (v >>> 16) & 255, (v >>> 8) & 255, v & 255]; out.push.apply(out, b.slice(0, 4 - pad)); i += 5; } return new Uint8Array(out); },
      enc: function (u) { var s = '', i; for (i = 0; i < u.length; i += 4) { var n = Math.min(4, u.length - i), v = 0, k; for (k = 0; k < 4; k++) v = v * 256 + (k < n ? u[i + k] : 0); if (v === 0 && n === 4) { s += 'z'; continue; } var c = []; for (k = 0; k < 5; k++) { c.unshift(String.fromCharCode(33 + v % 85)); v = Math.floor(v / 85); } s += c.join('').slice(0, n + 1); } return s; } },
    hex: { name: 'hex', dec: function (s) { if (!/^[\s0-9a-fA-F]*$/.test(s.replace(/0x/g, ''))) throw new Error('not hex: only 0–9 and a–f'); return unhex(s); }, enc: function (u) { return hex(u, 0, u.length, ''); } },
    url: { name: 'URL encoding', dec: function (s) { return enc(decodeURIComponent(s.replace(/\+/g, ' '))); }, enc: function (u) { return encodeURIComponent(utf8(u)); } }
  };
  // RFC 3492 Punycode for one label.
  function punyEncode(input) {
    var base = 36, tmin = 1, tmax = 26, skew = 38, damp = 700, n = 128, delta = 0, bias = 72, out = '', cps = Array.from(input).map(function (c) { return c.codePointAt(0); }), h, b, m, q, k, t, i;
    cps.forEach(function (c) { if (c < 128) out += String.fromCharCode(c); });
    h = b = out.length; if (b) out += '-';
    function adapt(d, num, first) { var kk = 0; d = first ? Math.floor(d / damp) : d >> 1; d += Math.floor(d / num); while (d > ((base - tmin) * tmax) >> 1) { d = Math.floor(d / (base - tmin)); kk += base; } return kk + Math.floor((base - tmin + 1) * d / (d + skew)); }
    function digit(d) { return String.fromCharCode(d + 22 + 75 * (d < 26)); }
    while (h < cps.length) {
      m = Infinity; cps.forEach(function (c) { if (c >= n && c < m) m = c; });
      delta += (m - n) * (h + 1); n = m;
      for (i = 0; i < cps.length; i++) {
        if (cps[i] < n) delta++;
        if (cps[i] === n) {
          for (q = delta, k = base; ; k += base) { t = k <= bias ? tmin : k >= bias + tmax ? tmax : k - bias; if (q < t) break; out += digit(t + (q - t) % (base - t)); q = Math.floor((q - t) / (base - t)); }
          out += digit(q); bias = adapt(delta, h + 1, h === b); delta = 0; h++;
        }
      }
      delta++; n++;
    }
    return out;
  }
  function punyDecode(input) {
    var base = 36, tmin = 1, tmax = 26, skew = 38, damp = 700, n = 128, i = 0, bias = 72, out = [], d = input.lastIndexOf('-'), j;
    function adapt(dd, num, first) { var kk = 0; dd = first ? Math.floor(dd / damp) : dd >> 1; dd += Math.floor(dd / num); while (dd > ((base - tmin) * tmax) >> 1) { dd = Math.floor(dd / (base - tmin)); kk += base; } return kk + Math.floor((base - tmin + 1) * dd / (dd + skew)); }
    for (j = 0; j < Math.max(d, 0); j++) out.push(input.charCodeAt(j));
    for (var p = d > 0 ? d + 1 : 0; p < input.length;) {
      var oldi = i, w = 1, k;
      for (k = base; ; k += base) { var c = input.charCodeAt(p++), dig = c - 48 < 10 ? c - 22 : c - 65 < 26 ? c - 65 : c - 97 < 26 ? c - 97 : base; if (dig >= base) throw new Error('bad Punycode'); i += dig * w; var t = k <= bias ? tmin : k >= bias + tmax ? tmax : k - bias; if (dig < t) break; w *= base - t; }
      bias = adapt(i - oldi, out.length + 1, oldi === 0); n += Math.floor(i / (out.length + 1)); i %= out.length + 1; out.splice(i++, 0, n);
    }
    return String.fromCodePoint.apply(null, out);
  }
  function toASCII(host) { return host.split('.').map(function (l) { return /[^\x00-\x7f]/.test(l) ? 'xn--' + punyEncode(l.toLowerCase()) : l; }).join('.'); }
  function toUnicode(host) { return host.split('.').map(function (l) { return /^xn--/i.test(l) ? punyDecode(l.slice(4).toLowerCase()) : l; }).join('.'); }
  // Port of Punycode.mixesScripts (ByteTools/Punycode.swift): letters from more than one script in one label.
  function mixesScripts(label) {
    var seen = {};
    Array.from(label).forEach(function (ch) {
      if (!/\p{L}/u.test(ch)) return;
      var v = ch.codePointAt(0);
      seen[(v >= 0x41 && v <= 0x5a) || (v >= 0x61 && v <= 0x7a) || (v >= 0xc0 && v <= 0x24f) ? 'Latin' : (v >= 0x370 && v <= 0x3ff) || (v >= 0x1f00 && v <= 0x1fff) ? 'Greek' : v >= 0x400 && v <= 0x52f ? 'Cyrillic' :
        v >= 0x531 && v <= 0x58f ? 'Armenian' : v >= 0x590 && v <= 0x5ff ? 'Hebrew' : v >= 0x600 && v <= 0x6ff ? 'Arabic' : v >= 0x3040 && v <= 0x30ff ? 'Kana' : v >= 0x4e00 && v <= 0x9fff ? 'Han' : v >= 0xac00 && v <= 0xd7af ? 'Hangul' : 'Other'] = 1;
    });
    return Object.keys(seen);
  }
  // URL anatomy with the notes iTERMiNAL's URL Anatomy tool writes (ByteTools/URLAnatomy.swift makeNotes).
  function urlAnatomy(s) {
    var m = /^([A-Za-z][A-Za-z0-9+.-]*):(\/\/)?([^\/?#]*)([^?#]*)(\?[^#]*)?(#.*)?$/.exec(s.trim());
    if (!m) return null;
    var auth = m[3] || '', at = auth.lastIndexOf('@'), user = at >= 0 ? auth.slice(0, at) : null, hp = at >= 0 ? auth.slice(at + 1) : auth;
    var pm = /^(\[[^\]]*\]|[^:]*)(?::(.*))?$/.exec(hp), host = pm[1], port = pm[2] === undefined ? null : pm[2];
    var r = { scheme: m[1], hasAuthority: !!m[2], user: user, host: host, port: port, path: m[4] || '', query: m[5] ? m[5].slice(1) : null, fragment: m[6] ? m[6].slice(1) : null, notes: [], labels: [] };
    if (user !== null) r.notes.push('A username or password in a URL is deprecated and unsafe: it is sent to the server and kept in history.');
    if (port !== null) { if (port === '') r.notes.push('The port is empty, so the scheme\u2019s default is used.'); else if (+port > 65535) r.notes.push('Port ' + (+port) + ' is outside 0\u201365535.'); }
    if (host && /[^\x00-\x7f]/.test(host)) r.notes.push('The host has non-ASCII characters; it is sent as Punycode: ' + toASCII(host) + '.');
    if (host && /xn--/i.test(host)) {
      var uni; try { uni = toUnicode(host); } catch (e) { uni = host; }
      r.notes.push('The host is Punycode for \u201c' + uni + '\u201d. Check it is the name you expect.');
      if (host.split('.').some(function (l) { if (!/^xn--/i.test(l)) return false; try { return mixesScripts(punyDecode(l.slice(4).toLowerCase())).length > 1; } catch (e) { return false; } })) r.notes.push('A label mixes alphabets \u2014 the shape of a look-alike (homograph) domain.');
    }
    if (!r.hasAuthority && /^(https?|ftp|wss?)$/i.test(r.scheme)) r.notes.push(r.scheme + ' URLs normally have // and a host after the colon.');
    if (r.fragment !== null) r.notes.push('The #fragment is for the browser only: it is never sent to the server.');
    r.ascii = host ? toASCII(host) : '';
    try { r.unicode = host ? toUnicode(host) : ''; } catch (e) { r.unicode = host; }
    r.labels = (r.unicode || '').split('.').map(function (l) { return { label: l, scripts: mixesScripts(l), chars: Array.from(l).map(function (ch) { return { ch: ch, cp: ch.codePointAt(0), script: mixesScripts(ch)[0] || '' }; }) }; });
    return r;
  }
  // Port of TextTools.singleByteXORGuesses: score every key by how English the result looks.
  var XW = { ' ': 13, e: 12.7, t: 9.1, a: 8.2, o: 7.5, i: 7.0, n: 6.7, s: 6.3, h: 6.1, r: 6.0, d: 4.3, l: 4.0, u: 2.8, c: 2.8, m: 2.4, w: 2.4, f: 2.2, g: 2.0, y: 2.0, p: 1.9, b: 1.5 };
  function xorGuesses(u8, count) {
    if (!u8.length) return [];
    var out = [], key, i;
    for (key = 0; key < 256; key++) {
      var score = 0;
      for (i = 0; i < u8.length; i++) { var b = u8[i] ^ key; if (b === 10 || b === 13 || b === 9) score += 0.5; else if (b < 32 || b > 126) score -= 15; else { var w = XW[String.fromCharCode(b).toLowerCase()]; score += w === undefined ? 0.3 : w; } }
      out.push({ key: key, score: score / u8.length });
    }
    out.sort(function (a, b) { return b.score - a.score || a.key - b.key; });
    return out.slice(0, count || 5);
  }
  function xor1(u8, key) { var o = new Uint8Array(u8.length), i; for (i = 0; i < u8.length; i++) o[i] = u8[i] ^ key; return o; }
  // What a layer looks like: how much is printable, how random, which alphabet it fits. Drives the "what next?" hint.
  function layerStats(u8) {
    var n = u8.length, pr = 0, i, s = '';
    for (i = 0; i < n; i++) if ((u8[i] >= 32 && u8[i] < 127) || u8[i] === 10 || u8[i] === 13 || u8[i] === 9) pr++;
    var text = n && pr === n ? ascii(u8, 0, Math.min(n, 4096)).trim() : '', guess = [];
    if (n >= 2 && u8[0] === 0x1f && u8[1] === 0x8b) guess.push('gzip');
    if (text) {
      s = text.replace(/\s+/g, '');
      if (/^[{\[]/.test(text)) { try { JSON.parse(utf8(u8)); guess.push('json'); } catch (e) { /* not JSON */ } }
      if (/^eyJ[\w-]*\.[\w-]*\.[\w-]*$/.test(s)) guess.push('jwt');
      if (/^[0-9a-fA-F]+$/.test(s) && s.length % 2 === 0) guess.push('hex');
      if (/^[A-Z2-7]+=*$/.test(s) && s.length % 8 === 0) guess.push('b32');
      if (/^[A-Za-z0-9+/]+={0,2}$/.test(s) && s.length % 4 === 0) guess.push('b64');
      if (/^[A-Za-z0-9_-]+$/.test(s) && /[-_]/.test(s)) guess.push('b64url');
      if (/%[0-9A-Fa-f]{2}/.test(s)) guess.push('url');
    }
    return { size: n, printable: n ? pr / n : 0, entropy: entropy(u8), guess: guess, text: !!text };
  }

  /* ---------------------------------------------------------------- JWT */
  function jwtDecode(tok) {
    var p = String(tok).trim().split('.');
    if (p.length !== 3) throw new Error('a JWT has three parts separated by dots; this has ' + p.length);
    var head = JSON.parse(utf8(codec.b64url.dec(p[0]))), body = JSON.parse(utf8(codec.b64url.dec(p[1])));
    return { parts: p, header: head, payload: body, sig: codec.b64url.dec(p[2]) };
  }
  function jwtVerify(tok, secret) {   // HS256 only, like the lab needs; iTERMiNAL's JWT Decoder also does HS384/HS512
    var d = jwtDecode(tok);
    if (d.header.alg !== 'HS256') return { ok: false, why: 'alg is ' + d.header.alg + ': this check knows HS256 only' };
    var mac = hmac256(enc(secret), enc(d.parts[0] + '.' + d.parts[1]));
    return { ok: hexOf(mac) === hexOf(d.sig), mac: codec.b64url.enc(mac), why: '' };
  }

  /* ---------------------------------------------------------------- reach: bind address × where the client is */
  var REACH_BINDS = [['loopback', '127.0.0.1 (loopback on this machine)'], ['any', '0.0.0.0 / * (all interfaces)'], ['lan', '10.78.0.23 (the LAN address only)'], ['docker', '172.17.0.1 (the Docker bridge)']];
  var REACH_FROM = [['self', 'a program on this Mac'], ['container', 'a container on this Mac'], ['lan', 'another machine on the LAN'], ['internet', 'the internet, through the router'], ['tunnel', 'a colleague through your ssh -L forward']];
  // fw: the host firewall blocks inbound; fwd: the router forwards the port to this Mac; tunnel: an ssh -L on the colleague's side lands on this Mac's loopback.
  function reach(bind, from, o) {
    o = o || {};
    if (from === 'self') return { ok: bind !== 'docker' || true, why: bind === 'docker' ? 'This Mac owns the bridge address, so it can reach it.' : 'Anything on this machine reaches every address the machine owns.' };
    if (from === 'tunnel') return bind === 'loopback' || bind === 'any' ? { ok: true, why: 'The forward ends on this Mac at 127.0.0.1, so a loopback socket is reached: the tunnel is the only way in, and ssh decided who may use it.' } : { ok: false, why: 'The forward arrives at 127.0.0.1, and nothing listens there for this socket.' };
    if (from === 'container') return bind === 'loopback' ? { ok: null, why: 'A connection to 127.0.0.1 stays inside the container. Binding the host service to 127.0.0.1 does not guarantee containers cannot reach it: Docker Desktop may forward host.docker.internal to that service.' } : { ok: true, why: bind === 'docker' ? 'The bridge address is how containers reach the host.' : 'A container reaches the host through the bridge, and an all-interfaces socket answers there too.' };
    if (bind === 'loopback') return { ok: false, why: 'Packets for 127.0.0.1 never leave or enter through a network card.' };
    if (bind === 'docker') return { ok: false, why: 'The bridge exists only inside this Mac.' };
    if (o.fw) return { ok: false, why: 'Listening, but the host firewall drops the connection first.' };
    if (from === 'lan') return { ok: true, why: bind === 'any' ? 'All interfaces includes the LAN card.' : 'It is the LAN address.' };
    if (from === 'internet') return o.fwd ? { ok: true, why: 'The router forwards that port to this Mac: the whole internet can try it.' } : { ok: false, why: 'The router has no forward for this port, so NAT drops unsolicited connections. (IPv6 or UPnP can change that.)' };
    return { ok: false, why: '' };
  }

  /* ---------------------------------------------------------------- tunnels */
  // Who listens where, and which leg is encrypted, for ssh -L / -R / -D through 0, 1 or 2 jump hosts.
  function tunnelFlow(kind, hops) {
    var jumps = ['bastion', 'bastion-2'].slice(0, hops), legs = [], listen, i;
    var chain = ['your Mac'].concat(jumps).concat(kind === 'R' ? ['internal-web'] : ['internal-web']);
    if (kind === 'L') {
      listen = { host: 'your Mac', addr: '127.0.0.1:8088', who: 'ssh on your Mac' };
      legs.push({ from: 'browser', to: 'your Mac', port: '127.0.0.1:8088', enc: false, note: 'plain HTTP, but it never leaves your Mac' });
      chain.slice(0, -1).forEach(function (h, k) { legs.push({ from: h, to: chain[k + 1], port: k + 1 < chain.length - 1 ? '22 (ProxyJump)' : '22', enc: true, note: k + 1 < chain.length - 1 ? 'SSH to the next hop, carried inside the first SSH connection' : 'SSH: the forward rides inside it' }); });
      legs.push({ from: chain[chain.length - 1], to: 'web server', port: '127.0.0.1:80', enc: false, note: 'sshd connects to the target as the last hop; plain HTTP on that host' });
    } else if (kind === 'R') {
      listen = { host: chain[chain.length - 1], addr: '127.0.0.1:9000', who: 'sshd on internal-web (GatewayPorts no)' };
      chain.slice(0, -1).forEach(function (h, k) { legs.push({ from: h, to: chain[k + 1], port: '22', enc: true, note: 'SSH from your Mac, opened by you' }); });
      legs.push({ from: 'a program on internal-web', to: 'internal-web', port: '127.0.0.1:9000', enc: false, note: 'connects to the port sshd opened there' });
      legs.push({ from: 'ssh on your Mac', to: 'your Mac', port: '127.0.0.1:3000', enc: false, note: 'ssh delivers it to the service on your Mac' });
    } else {
      listen = { host: 'your Mac', addr: '127.0.0.1:1080', who: 'ssh on your Mac, speaking SOCKS5' };
      legs.push({ from: 'browser (SOCKS5 proxy set)', to: 'your Mac', port: '127.0.0.1:1080', enc: false, note: 'the browser asks for any host:port' });
      chain.slice(0, -1).forEach(function (h, k) { legs.push({ from: h, to: chain[k + 1], port: '22', enc: true, note: 'SSH' }); });
      legs.push({ from: chain[chain.length - 2] === 'your Mac' ? 'internal-web' : jumps[jumps.length - 1], to: 'whatever you asked for', port: 'any', enc: false, note: 'the last SSH server makes the connection for you' });
    }
    for (i = 0; i < legs.length; i++) legs[i].n = i + 1;
    var sees = jumps.map(function (j) { return { host: j, sees: 'that you connect onward to the next hop, how much and when; not the contents (it is end-to-end SSH from your Mac)' }; });
    return { kind: kind, hops: hops, chain: chain, listen: listen, legs: legs, sees: sees, cli: kind === 'L' ? 'ssh -J ' + (jumps.join(',') || '…') + ' -L 8088:127.0.0.1:80 internal-web' : kind === 'R' ? 'ssh -J ' + (jumps.join(',') || '…') + ' -R 9000:127.0.0.1:3000 internal-web' : 'ssh -J ' + (jumps.join(',') || '…') + ' -D 1080 internal-web' };
  }

  /* ---------------------------------------------------------------- the local API's wire */
  var API_LIMIT = 1 << 20, API_MAXCONN = 32;
  // Port of RequestLineBuffer: split a byte stream into lines; a line longer than the limit is an error, after which nothing else is read.
  function lineBuffer(limit) {
    limit = limit || API_LIMIT;
    var buf = '', dead = false;
    return {
      feed: function (chunk) {
        if (dead) return { lines: [], overflow: true };
        buf += chunk;
        var lines = [], i;
        while ((i = buf.indexOf('\n')) >= 0) {
          var l = buf.slice(0, i);
          if (enc(l).length > limit) { dead = true; buf = ''; return { lines: lines, overflow: true }; }
          lines.push(l.replace(/\r$/, '')); buf = buf.slice(i + 1);
        }
        if (enc(buf).length > limit) { dead = true; buf = ''; return { lines: lines, overflow: true }; }
        return { lines: lines, overflow: false };
      },
      pending: function () { return buf; }
    };
  }
  var API_COMMANDS = ['help', 'ping', 'app.info', 'subscribe', 'unsubscribe', 'connection.list', 'workspace.list', 'workspace.create', 'tab.list', 'tab.create', 'tab.select', 'tab.close', 'pane.list', 'pane.split', 'pane.close',
    'terminal.send', 'terminal.capture', 'terminal.reconnect', 'host.exec', 'browser.open', 'browser.newTab', 'browser.navigate', 'browser.eval', 'browser.click', 'browser.fill', 'browser.text', 'browser.html', 'browser.wait', 'browser.screenshot',
    'files.list', 'automation.list', 'automation.setEnabled', 'data.open'];
  var DISCOVERY_COMMANDS = ['help', 'ping', 'app.info'];
  var GLOBAL_COMMANDS = ['workspace.create', 'connection.list', 'host.exec', 'browser.newTab',
    'files.list', 'automation.list', 'automation.setEnabled', 'data.open'];
  var SCOPED_EVENTS = ['session.started', 'session.exited', 'session.directory', 'session.title',
    'session.activity', 'session.attention', 'session.link', 'tab.created', 'tab.closed', 'tab.selected',
    'workspace.created', 'pane.split', 'pane.closed', 'browser.navigated', 'http.sent', 'session.command.finished'];
  var GLOBAL_EVENTS = ['browser.tab.created', 'browser.tab.closed', 'dock.session.created', 'dock.session.closed',
    'dock.session.moved', 'composer.session.created', 'tool.started', 'tool.stopped', 'host.exec',
    'remote.service.opened', 'automation.fired'];
  // A model of LocalAPIServer and APIAccessPolicy. It never opens a socket.
  function apiServer(o) {
    o = o || {};
    var token = o.token || 'TOKEN', conns = o.connections || 1;
    return function (line) {
      if (o.stopped || conns > API_MAXCONN || o.replySeconds >= 150) return { reply: null, close: true };
      if (enc(line).length > API_LIMIT) return { reply: { id: null, ok: false, error: 'Request line is longer than 1048576 bytes. The connection is closed.' }, close: true };
      var m; try { m = JSON.parse(line); } catch (e) { return { reply: { id: null, ok: false, error: 'Request was not valid JSON.' } }; }
      if (!m || typeof m !== 'object' || Array.isArray(m)) return { reply: { id: null, ok: false, error: 'Request was not valid JSON.' } };
      var id = typeof m.id === 'string' || typeof m.id === 'number' ? String(m.id) : null;
      if (typeof m.command !== 'string' || !m.command) return { reply: { id: null, ok: false, error: 'Request is missing a "command".' } };
      var grant = o.grant && m.token === o.grant.token ? o.grant : null;
      var shared = m.token === token;
      if ((!shared && !grant) || (grant && grant.expired)) {
        return { reply: { id: id, ok: false, error: 'Unauthorized: missing, invalid or expired credential.' } };
      }
      var allowed = grant ? grant.commands : o.sharedControl ? API_COMMANDS : DISCOVERY_COMMANDS;
      if (!API_COMMANDS.includes(m.command) || !allowed.includes(m.command) ||
          (grant && grant.workspace && GLOBAL_COMMANDS.includes(m.command)) ||
          (m.command === 'terminal.send' && !o.input) || (m.command.startsWith('browser.') && !o.browser)) {
        return { reply: { id: id, ok: false, error: 'This credential cannot use that command.' } };
      }
      if (m.command === 'ping') return { reply: { id: id, ok: true, result: { pong: true } } };
      if (m.command === 'tab.list') return { reply: { id: id, ok: true, result: { tabs: [{ id: 'T1', title: 'zsh', selected: true }] } } };
      if (m.command === 'subscribe') {
        var available = grant && grant.workspace ? SCOPED_EVENTS : SCOPED_EVENTS.concat(GLOBAL_EVENTS);
        var requested = m.params && m.params.events;
        if (requested === undefined) requested = [];
        if (!Array.isArray(requested) || requested.some(function (name) { return typeof name !== 'string'; })) {
          return { reply: { id: id, ok: false, error: 'The subscription includes events outside the credential’s scope.' } };
        }
        var all = !requested.length || (requested.length === 1 && requested[0] === '*');
        var names = all ? available : Array.from(new Set(requested));
        if (names.some(function (name) { return !available.includes(name); })) {
          return { reply: { id: id, ok: false, error: 'The subscription includes events outside the credential’s scope.' } };
        }
        return { reply: { id: id, ok: true, result: { subscribed: names.slice().sort(), available: available } }, events: true };
      }
      return { reply: { id: id, ok: true, result: {} } };
    };
  }

  /* ---------------------------------------------------------------- a tiny HTML parser, CSS and XPath (Extract's subsets) */
  var VOID = { br: 1, img: 1, input: 1, meta: 1, link: 1, hr: 1 };
  function parseHTML(src) {
    var root = { tag: '#root', attrs: {}, kids: [], parent: null, text: '' }, cur = root, re = /<!--[\s\S]*?-->|<\/?([a-zA-Z][\w-]*)([^>]*)>|([^<]+)/g, m;
    while ((m = re.exec(src))) {
      if (m[0].indexOf('<!--') === 0) continue;
      if (m[3] !== undefined) { if (m[3].trim()) cur.kids.push({ tag: '#text', text: m[3].replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&pound;/g, '\u00a3'), parent: cur, kids: [], attrs: {} }); continue; }
      var tag = m[1].toLowerCase();
      if (m[0][1] === '/') { var p = cur; while (p && p.tag !== tag) p = p.parent; if (p && p.parent) cur = p.parent; continue; }
      var attrs = {}, am, are = /([\w:-]+)(?:\s*=\s*("([^"]*)"|'([^']*)'|([^\s>]+)))?/g;
      while ((am = are.exec(m[2]))) attrs[am[1].toLowerCase()] = am[3] !== undefined ? am[3] : am[4] !== undefined ? am[4] : am[5] !== undefined ? am[5] : '';
      var el = { tag: tag, attrs: attrs, kids: [], parent: cur };
      cur.kids.push(el);
      if (!VOID[tag] && !/\/\s*$/.test(m[2])) cur = el;
    }
    var n = 0;
    (function number(e) { e.id = n++; e.kids.forEach(number); })(root);
    return root;
  }
  function textOf(e) { return e.tag === '#text' ? e.text : e.kids.map(textOf).join(''); }
  function elements(root) { var out = []; (function walk(e) { e.kids.forEach(function (k) { if (k.tag !== '#text') { out.push(k); walk(k); } }); })(root); return out; }
  function kidsEl(e) { return e.kids.filter(function (k) { return k.tag !== '#text'; }); }
  // CSS: type, .class, #id, [attr], [attr=v], [attr^=v], [attr$=v], [attr*=v], descendant ' ', child '>', :first-child, :last-child, :nth-child(n), :contains("t"); comma lists; ::text and ::attr(x) endings.
  function compound(s) {
    var c = { tag: null, cls: [], id: null, attrs: [], pseudo: [] }, re = /^(\*|[a-zA-Z][\w-]*)|\.([\w-]+)|#([\w-]+)|\[\s*([\w-]+)\s*(?:([~^$*|]?=)\s*(?:"([^"]*)"|'([^']*)'|([^\]\s]+)))?\s*\]|:(first-child|last-child|nth-child\((\d+)\)|contains\((?:"([^"]*)"|'([^']*)')\))/y, i = 0, m, out = '';
    while (i < s.length) {
      re.lastIndex = i; m = re.exec(s);
      if (!m || m[0] === '') throw new Error('this selector is outside the CSS that Extract accepts: “' + s.slice(i) + '”');
      if (m[1]) c.tag = m[1] === '*' ? null : m[1].toLowerCase();
      else if (m[2]) c.cls.push(m[2]); else if (m[3]) c.id = m[3];
      else if (m[4]) c.attrs.push({ name: m[4].toLowerCase(), op: m[5] || '', val: m[6] !== undefined ? m[6] : m[7] !== undefined ? m[7] : m[8] });
      else if (m[9]) c.pseudo.push(m[10] ? { nth: +m[10] } : m[9].indexOf('contains') === 0 ? { contains: m[11] !== undefined ? m[11] : m[12] } : { p: m[9] });
      i = re.lastIndex;
    }
    return c;
  }
  function matchCompound(e, c) {
    if (c.tag && e.tag !== c.tag) return false;
    if (c.id && e.attrs.id !== c.id) return false;
    var cl = (e.attrs['class'] || '').split(/\s+/);
    if (c.cls.some(function (x) { return cl.indexOf(x) < 0; })) return false;
    if (c.attrs.some(function (a) { var v = e.attrs[a.name]; if (v === undefined) return true; if (!a.op) return false; return !(a.op === '=' ? v === a.val : a.op === '^=' ? v.indexOf(a.val) === 0 : a.op === '$=' ? v.slice(-a.val.length) === a.val : a.op === '*=' ? v.indexOf(a.val) >= 0 : a.op === '~=' ? v.split(/\s+/).indexOf(a.val) >= 0 : (v === a.val || v.indexOf(a.val + '-') === 0)); })) return false;
    var sib = e.parent ? kidsEl(e.parent) : [e], idx = sib.indexOf(e);
    return c.pseudo.every(function (p) { return p.nth ? idx + 1 === p.nth : p.contains !== undefined ? textOf(e).indexOf(p.contains) >= 0 : p.p === 'first-child' ? idx === 0 : idx === sib.length - 1; });
  }
  function css(root, sel) {
    var ending = null, mm = /::(text|html|attr\(([\w-]+)\))\s*$/.exec(sel);
    if (mm) { ending = mm[2] ? { attr: mm[2] } : { what: mm[1] }; sel = sel.slice(0, mm.index); }
    var all = elements(root), hit = {};
    sel.split(',').forEach(function (part) {
      var toks = part.trim().replace(/\s*>\s*/g, ' > ').split(/\s+/).filter(Boolean), steps = [], comb = ' ';
      if (!toks.length) throw new Error('empty selector');
      toks.forEach(function (t) { if (t === '>') comb = '>'; else { steps.push({ comb: comb, c: compound(t) }); comb = ' '; } });
      all.forEach(function (e) {
        function ok(el, k) {
          if (!matchCompound(el, steps[k].c)) return false;
          if (k === 0) return true;
          if (steps[k].comb === '>') return !!el.parent && el.parent.tag !== '#root' && ok(el.parent, k - 1);
          for (var p = el.parent; p && p.tag !== '#root'; p = p.parent) if (ok(p, k - 1)) return true;
          return false;
        }
        if (ok(e, steps.length - 1)) hit[e.id] = e;
      });
    });
    var res = all.filter(function (e) { return hit[e.id]; });
    return { nodes: res, values: res.map(function (e) { return ending && ending.attr ? (e.attrs[ending.attr] || '') : textOf(e).replace(/\s+/g, ' ').trim(); }), ending: ending };
  }
  // XPath: /, //, name or *, [@a], [@a="v"], [n], [contains(@a|text(),"v")], [starts-with(...)], ending /text() or /@attr. Child and descendant steps only, like XPathLite.
  function xpath(root, q) {
    q = q.trim();
    if (/\||::|\$|\.\./.test(q)) throw new Error('this XPath is outside what Extract accepts (no unions, axes, variables or ..)');
    var end = null, mm = /\/(text\(\)|@([\w-]+))$/.exec(q);
    if (mm) { end = mm[2] ? { attr: mm[2] } : { text: true }; q = q.slice(0, mm.index); }
    var re = /(\/\/?)(\*|[a-zA-Z][\w-]*)((?:\[[^\]]*\])*)/y, i = 0, cur = [root], m;
    if (q[0] !== '/') q = '//' + q;
    while (i < q.length) {
      re.lastIndex = i; m = re.exec(q);
      if (!m) throw new Error('could not read the XPath at “' + q.slice(i) + '”');
      var desc = m[1] === '//', name = m[2].toLowerCase(), preds = (m[3].match(/\[[^\]]*\]/g) || []).map(function (p) { return p.slice(1, -1).trim(); }), next = [];
      cur.forEach(function (c) {
        var cands = desc ? elements(c) : kidsEl(c), same = cands.filter(function (e) { return name === '*' || e.tag === name; });
        same.forEach(function (e) {
          var pos = desc ? kidsEl(e.parent).filter(function (x) { return name === '*' || x.tag === name; }).indexOf(e) + 1 : same.indexOf(e) + 1;
          var ok = preds.every(function (p) {
            var pm;
            if (/^\d+$/.test(p)) return pos === +p;
            if ((pm = /^@([\w-]+)$/.exec(p))) return e.attrs[pm[1]] !== undefined;
            if ((pm = /^@([\w-]+)\s*=\s*["']([^"']*)["']$/.exec(p))) return e.attrs[pm[1]] === pm[2];
            if ((pm = /^(contains|starts-with)\((@([\w-]+)|text\(\)|\.)\s*,\s*["']([^"']*)["']\)$/.exec(p))) { var v = pm[3] ? e.attrs[pm[3]] || '' : textOf(e); return pm[1] === 'contains' ? v.indexOf(pm[4]) >= 0 : v.indexOf(pm[4]) === 0; }
            throw new Error('predicate [' + p + '] is outside the subset this lab models');
          });
          if (ok && next.indexOf(e) < 0) next.push(e);
        });
      });
      cur = next; i = re.lastIndex;
    }
    var order = elements(root);
    cur.sort(function (a, b) { return order.indexOf(a) - order.indexOf(b); });
    return { nodes: cur, values: cur.map(function (e) { return end && end.attr ? (e.attrs[end.attr] || '') : textOf(e).replace(/\s+/g, ' ').trim(); }), ending: end };
  }

  /* ---------------------------------------------------------------- crawl */
  // A breadth-first crawl of a made-up site, with the iTERMiNAL Crawl… bounds: max pages, max depth, a delay, robots.txt obeyed, one site only.
  function crawlPlan(site, o) {
    var HC = window.__hc, robots = HC && HC.parseRobots ? HC.parseRobots(site.robots || '') : null, agent = o.agent || 'iTERMiNAL';
    var seen = {}, q = [{ path: site.start || '/', depth: 0, from: null }], order = [], skipped = [], t = 0;
    var delay = Math.max(o.delay || 1, robots && o.obey !== false ? (robotsDelay(robots, agent) || 0) : 0);
    seen[q[0].path] = 1;
    while (q.length && order.length < (o.maxPages || 25)) {
      var it = q.shift(), page = site.pages[it.path];
      if (o.obey !== false && robots) { var dcs = HC.robotsDecision(robots, agent, it.path); if (!dcs.allowed) { skipped.push({ path: it.path, why: 'robots.txt: ' + (dcs.rule ? dcs.rule.raw : 'disallowed'), depth: it.depth }); continue; } }
      if (!page) { skipped.push({ path: it.path, why: 'not found (404)', depth: it.depth }); continue; }
      order.push({ path: it.path, depth: it.depth, from: it.from, at: t }); t += delay;
      if (it.depth >= (o.maxDepth || 2)) continue;
      (page.links || []).forEach(function (l) {
        if (/^https?:/.test(l)) { if (!seen[l]) { seen[l] = 1; skipped.push({ path: l, why: 'another site: a crawl stays on one', depth: it.depth + 1 }); } return; }
        if (!seen[l]) { seen[l] = 1; q.push({ path: l, depth: it.depth + 1, from: it.path }); }
      });
    }
    return { order: order, skipped: skipped, left: q.length, seconds: Math.max(0, (order.length - 1) * delay), delay: delay };
  }
  function robotsDelay(robots, agent) { var g = (robots.groups || []).filter(function (x) { return x.agents.indexOf('*') >= 0 || x.agents.some(function (a) { return agent.toLowerCase().indexOf(a.toLowerCase()) >= 0; }); })[0]; return g && g.delay ? Math.min(g.delay, 30) : 0; }

  /* ---------------------------------------------------------------- PATH, which, the redactor, an auth log */
  // Port of EnvironmentInspection.entries / which: fs is { '/dir': { kind:'folder', ow:bool, files:{ name:'exec'|'file' } } }.
  function pathAudit(path, fs, helper) {
    if (!path) return [];
    var first = {};
    return path.split(':').map(function (raw, i) {
      var n = i + 1, folder = raw.replace(/(.)\/+$/, '$1'), notes = [];
      if (raw === '' || raw === '.' || (raw[0] !== '/' && raw[0] !== '~')) notes.push({ k: 'relative', t: 'Relative: wherever the shell is, so a program dropped in a project folder can stand in for a system one' });
      else if (raw[0] === '~') notes.push({ k: 'tilde', t: 'Starts with ~, which PATH does not expand' });
      else {
        var f = fs[folder];
        if (!f) notes.push({ k: 'missing', t: 'No such folder' });
        else if (f.kind !== 'folder') notes.push({ k: 'notfolder', t: 'Not a folder' });
        else if (f.ow) notes.push({ k: 'writable', t: 'Writable by others: anyone with that access could put a program here' });
        if (helper && helper[folder]) notes.push({ k: 'helper', t: 'From ' + helper[folder] + ', added by path_helper' });
      }
      var key = notes.some(function (x) { return x.k === 'relative'; }) ? '.' : folder;
      if (first[key]) notes.unshift({ k: 'dup', t: 'Already #' + first[key] + ': this copy never decides anything' }); else first[key] = n;
      return { n: n, raw: raw, notes: notes, problem: notes.some(function (x) { return x.k !== 'helper'; }) };
    });
  }
  function which(name, path, fs) {
    if (!name || name.indexOf('/') >= 0 || name === '.' || name === '..' || !path) return [];
    var looked = {}, out = [];
    path.split(':').forEach(function (raw) {
      if (!raw || raw[0] !== '/') return;
      var folder = raw.replace(/(.)\/+$/, '$1');
      if (looked[folder]) return; looked[folder] = 1;
      var f = fs[folder];
      if (f && f.kind === 'folder' && f.files && f.files[name] === 'exec') out.push({ path: (folder === '/' ? '' : folder) + '/' + name, runs: !out.length });
    });
    return out;
  }
  // Port of SecretRedactor (AI/SecretRedactor.swift), pattern for pattern and in the same order. \z becomes $(?![\s\S]).
  var REDACT = [
    [/-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z0-9 ]*PRIVATE KEY-----|$(?![\s\S]))/g, '[redacted private key]', 'private key'],
    [/(\b[A-Za-z][A-Za-z0-9+.-]{0,31}:\/\/[^\s/:@]+):[^\s/@]+@/g, '$1:[redacted]@', 'password in a URL'],
    [/(\bauthorization[ \t]*[:=][ \t]*)(?:(?:basic|bearer|token|digest)[ \t]+)?[^\s'"]+/gi, '$1[redacted]', 'Authorization header'],
    [/\b(bearer)[ \t]+[A-Za-z0-9._~+/=-]{8,}/gi, '$1 [redacted]', 'bearer token'],
    [/\b(?:AKIA|ASIA|AGPA|AIDA|AROA|ANPA|ANVA|AIPA)[A-Z0-9]{16}\b/g, '[redacted]', 'AWS access key id'],
    [/\bgh[pousr]_[A-Za-z0-9]{36,}\b/g, '[redacted]', 'GitHub token'],
    [/\bgithub_pat_[A-Za-z0-9_]{22,}\b/g, '[redacted]', 'GitHub fine-grained token'],
    [/\bxox[abprs]-[A-Za-z0-9-]{10,}\b/g, '[redacted]', 'Slack token'],
    [/\bsk-[A-Za-z0-9_-]{20,}/g, '[redacted]', 'sk- API key'],
    [/\bAIza[0-9A-Za-z_-]{35}\b/g, '[redacted]', 'Google API key'],
    [/\b[rs]k_(?:live|test)_[0-9A-Za-z]{16,}\b/g, '[redacted]', 'Stripe key'],
    [/\beyJ[A-Za-z0-9_-]{8,1024}\.[A-Za-z0-9_-]{8,16384}\.[A-Za-z0-9_-]{8,}/g, '[redacted]', 'JWT'],
    [/(--?(?:password|passwd|pass|token|secret|api[-_]?key|apikey|access[-_]?key|auth[-_]?token)(?:=|[ \t]+))(?!-)(?:"[^"]*"|'[^']*'|\S+)/gi, '$1[redacted]', 'secret passed as a flag'],
    [/((?:password|passwd|passphrase|secret|token|api[_-]?key|apikey|access[_-]?key|private[_-]?key|credentials?)[A-Za-z0-9_.-]{0,64}["']?[ \t]*[:=][ \t]*)(?:"[^"]*"|'[^']*'|[^\s,;]+)/gi, '$1[redacted]', 'secret assigned to a name']
  ];
  function redact(text) { var hits = []; REDACT.forEach(function (r) { text = text.replace(r[0], function () { hits.push(r[2]); var a = arguments; return r[1].replace(/\$1/, a[1] === undefined || typeof a[1] === 'number' ? '' : a[1]); }); }); return { text: text, hits: hits }; }
  // An sshd log as events: per source address, users tried, first and last time, and any success.
  function authLog(text) {
    var ev = [], by = {}, ok = [], odd = [];
    text.split('\n').forEach(function (l, i) {
      var m = /^(\w{3}\s+\d+ \d\d:\d\d:\d\d) \S+ sshd\[\d+\]: (.*)$/.exec(l);
      if (!m) return;
      var t = m[1], msg = m[2], mm;
      if ((mm = /^Failed password for (?:invalid user )?(\S+) from (\S+) port/.exec(msg))) ev.push({ line: i + 1, t: t, kind: 'fail', user: mm[1], ip: mm[2] });
      else if ((mm = /^Accepted (\w+) for (\S+) from (\S+) port/.exec(msg))) { var e = { line: i + 1, t: t, kind: 'ok', method: mm[1], user: mm[2], ip: mm[3] }; ev.push(e); ok.push(e); }
      else if ((mm = /^Invalid user (\S+) from (\S+) port/.exec(msg))) { ev.push({ line: i + 1, t: t, kind: 'invalid', user: mm[1], ip: mm[2] }); if (mm[1].length > 32 || /[A-Z]{2,}_/.test(mm[1])) odd.push({ line: i + 1, text: msg }); }
    });
    ev.forEach(function (e) { var b = by[e.ip] = by[e.ip] || { ip: e.ip, fails: 0, invalid: 0, ok: 0, users: {}, first: e.t, last: e.t }; if (e.kind === 'fail') b.fails++; if (e.kind === 'invalid') b.invalid++; if (e.kind === 'ok') b.ok++; b.users[e.user] = 1; b.last = e.t; });
    var ips = Object.keys(by).map(function (k) { var b = by[k]; b.users = Object.keys(b.users).length; return b; }).sort(function (a, b) { return b.fails - a.fails; });
    return { events: ev, ips: ips, success: ok, odd: odd };
  }

  window.__itp = {
    b64: b64, toB64: toB64, hx: hx, hex: hex, unhex: unhex, u16: u16, u32: u32, ascii: ascii, utf8: utf8, enc: enc,
    SIGS: SIGS, magic: magic, entropy: entropy, windows: windows, classify: classify, d2xy: d2xy,
    crc32: crc32, pngChunks: pngChunks, crcCandidates: crcCandidates, dsstore: dsstore,
    sha256: sha256, sha1: sha1, hmac256: hmac256, hexOf: hexOf,
    der: der, oidName: oidName, x509: x509, nameMatches: nameMatches, chainVerify: chainVerify,
    pcap: pcap, dissect: dissect, ipCsum: ipCsum,
    macho: macho, elf: elf, pe: pe, sections: sections,
    codec: codec, punyEncode: punyEncode, punyDecode: punyDecode, toASCII: toASCII, toUnicode: toUnicode, mixesScripts: mixesScripts, urlAnatomy: urlAnatomy, xorGuesses: xorGuesses, xor1: xor1, layerStats: layerStats,
    jwtDecode: jwtDecode, jwtVerify: jwtVerify,
    REACH_BINDS: REACH_BINDS, REACH_FROM: REACH_FROM, reach: reach, tunnelFlow: tunnelFlow,
    API_LIMIT: API_LIMIT, API_COMMANDS: API_COMMANDS, lineBuffer: lineBuffer, apiServer: apiServer,
    parseHTML: parseHTML, css: css, xpath: xpath, textOf: textOf, crawlPlan: crawlPlan,
    pathAudit: pathAudit, which: which, REDACT: REDACT, redact: redact, authLog: authLog
  };
})();
