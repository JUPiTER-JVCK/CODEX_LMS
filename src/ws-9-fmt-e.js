/* Hand-written parsers for the File Formats expansion (J1 pilot: Debian .deb package).
   Follows the parser model in src/ws-9-fmt-c.js and attaches to window.__fmt.P.
   The sample file is the book's own (data/samples/hello.deb, made by tools/make_samples.py).
   Nothing here makes a network request. */
(function () {
  'use strict';
  if (!window.__core || !window.__fmt) return;
  var K = window.__core, esc = K.esc, X = window.__fmt, P = X.P, F = X.F, hx = X.hx, ascii = X.ascii, u32le = X.u32le;
  var NAMES = X.NAMES;
  NAMES.deb = 'DEB (.deb)';

  function permStr(m) {
    var s = '-', k = 'rwxrwxrwx', i;
    for (i = 0; i < 9; i++) s += m & (1 << (8 - i)) ? k[i] : '-';
    return s;
  }
  function fmtTs(ts) {
    return new Date(ts * 1000).toISOString().slice(0, 16).replace('T', ' ') + ' UTC';
  }
  function utf8(u, o, n) {
    try { return new TextDecoder('utf-8').decode(u.subarray(o, o + n)); } catch (e) { return ascii(u, o, n); }
  }
  function term(cmd, out) {
    return '<div class="fm-term"><b>$ ' + esc(cmd) + '</b>\n' + esc(out) + '</div>';
  }
  function tarOct(u, o, n) {
    var s = ascii(u, o, n).replace(/[\0 ]+$/, '').trim();
    return s && /^[0-7]+$/.test(s) ? parseInt(s, 8) : 0;
  }
  function tarEntries(u) {
    var out = [], o = 0, i, blank;
    while (o + 512 <= u.length) {
      blank = true;
      for (i = 0; i < 512; i++) if (u[o + i]) { blank = false; break; }
      if (blank) break;
      var name = ascii(u, o, 100).replace(/\0.*$/, '');
      var prefix = ascii(u, o + 345, 155).replace(/\0.*$/, '');
      var full = (prefix ? prefix + '/' : '') + name;
      var size = tarOct(u, o + 124, 12);
      var type = ascii(u, o + 156, 1);
      var d = o + 512;
      if (d + size > u.length) break;
      if (type === '0' || type === '\0' || type === '') out.push({ name: full, text: utf8(u, d, size) });
      o = d + size + ((512 - size % 512) % 512);
    }
    return out;
  }

  /* ================= Debian package (.deb, Unix ar archive) ================= */
  P.deb = function (u) {
    var fs = [], f = F(fs), err = null, errKind = '', members = [], list = [];
    var baseKind = 'Debian package (.deb, ar archive)';
    if (!u || u.length < 8 || ascii(u, 0, 8) !== '!<arch>\n') {
      err = 'Not an ar archive: expected !<arch>\\n in the first 8 bytes.';
      errKind = 'invalid';
      return {
        kind: baseKind + ' (' + errKind + ')',
        fields: fs,
        render: function (el) {
          el.innerHTML = '<p class="fm-bad">' + esc(err) + '</p>';
        }
      };
    }

    f(0, 8, 'ar signature', '!<arch>\\n', 'mg',
      'Fixed 8 bytes at offset 0 identifying a Unix ar archive. Both .deb packages and .a static libraries start here.');

    var o = 8, k = 0;
    while (o < u.length && k < 64) {
      k++;
      if (o + 60 > u.length) {
        f(o, u.length - o, 'member ' + k + ': truncated header', (u.length - o) + ' of 60 bytes', 'me',
          'The file ended inside a 60-byte ar member header.');
        err = 'Truncated ar member header.';
        errKind = 'truncated';
        break;
      }

      var rawName = ascii(u, o, 16).replace(/ +$/, '');
      var dateS = ascii(u, o + 16, 12).trim();
      var uidS = ascii(u, o + 28, 6).trim();
      var gidS = ascii(u, o + 34, 6).trim();
      var modeS = ascii(u, o + 40, 8).trim();
      var sizeS = ascii(u, o + 48, 10).trim();
      var fmagOk = u[o + 58] === 0x60 && u[o + 59] === 0x0a;
      var fmagStr = fmagOk ? '`\\n' : (hx(u[o + 58]) + ' ' + hx(u[o + 59])).toUpperCase();

      var nameNotes = {
        'debian-binary': '16 ASCII bytes, padded with spaces. deb(5) puts debian-binary first.',
        'control.tar.gz': 'Metadata archive: holds the control file and optional maintainer scripts (preinst, postinst, prerm, postrm).',
        'data.tar.gz': 'Payload archive: files extracted into the system root during installation.'
      };
      f(o, 16, 'member ' + k + ': name', rawName, 'ty', nameNotes[rawName] || '');

      var tsNum = /^\d+$/.test(dateS) ? parseInt(dateS, 10) : -1;
      var tsVal = tsNum >= 0 ? tsNum + ' = ' + fmtTs(tsNum) : dateS;
      f(o + 16, 12, 'member ' + k + ': timestamp', tsVal, 'me',
        k === 1 ? 'Decimal seconds since 1970-01-01 UTC, space-padded.' : '');

      f(o + 28, 12, 'member ' + k + ': owner and group ids', uidS + ' / ' + gidS, 'me',
        k === 1 ? '6-byte decimal uid followed by 6-byte decimal gid.' : '');

      var modeVal = /^[0-7]+$/.test(modeS) ? parseInt(modeS, 8).toString(8) + ' (octal) = ' + permStr(parseInt(modeS, 8)) : modeS;
      f(o + 40, 8, 'member ' + k + ': mode', modeVal, 'me',
        k === 1 ? 'Octal file type and permission bits, space-padded.' : '');

      if (!/^\d+$/.test(sizeS)) {
        f(o + 48, 10, 'member ' + k + ': size', 'invalid size (non-decimal bytes)', 'ln',
          'ar stores member size as ASCII decimal digits.');
        f(o + 58, 2, 'member ' + k + ': header end', fmagStr, 'mg',
          k === 1 ? 'Fixed bytes 60 0A closing every 60-byte ar member header.' : '');
        err = 'Invalid size field in member ' + k + '.';
        errKind = 'invalid';
        break;
      }

      var size = parseInt(sizeS, 10);
      var d = o + 60;
      var sizeNote = k === 1
        ? 'Decimal byte count of the member data, not counting this 60-byte header or any pad byte.'
        : ((size & 1) && d + size < u.length)
          ? 'Odd length, so one 0x0A pad byte follows at offset ' + (d + size) + ' to keep the next header even-aligned.'
          : (size & 1) === 0 ? 'Even length, so no pad byte follows.' : '';
      f(o + 48, 10, 'member ' + k + ': size', size + ' bytes', 'ln', sizeNote);
      f(o + 58, 2, 'member ' + k + ': header end', fmagStr, 'mg',
        k === 1 ? 'Fixed bytes 60 0A closing every 60-byte ar member header.' : '');

      if (!fmagOk) {
        err = 'Missing header end bytes in member ' + k + '.';
        errKind = 'invalid';
        break;
      }

      var modeBits = /^[0-7]+$/.test(modeS) ? parseInt(modeS, 8) : 0;
      var dateLabel = tsNum >= 0 ? new Date(tsNum * 1000).toUTCString().slice(8, 11) + ' ' + String(new Date(tsNum * 1000).getUTCDate()).padStart(2, ' ') + ' ' + fmtTs(tsNum).slice(11, 16) + ' ' + new Date(tsNum * 1000).getUTCFullYear() : dateS;
      list.push(permStr(modeBits).slice(1) + ' ' + uidS + '/' + gidS + ' ' + String(size).padStart(6, ' ') + ' ' + dateLabel + ' ' + rawName);
      members.push({ name: rawName, d: d, n: size });

      if (d + size > u.length) {
        var avail = Math.max(0, u.length - d);
        if (avail > 0) {
          f(d, avail, rawName + ': data (truncated)', avail + ' of ' + size + ' bytes (file ends early)', 'da',
            'The header promises ' + size + ' bytes, but only ' + avail + ' remain before the end of the file.');
        }
        err = 'Member ' + rawName + ' is truncated (' + avail + ' of ' + size + ' bytes).';
        errKind = 'truncated';
        break;
      }

      if (rawName === 'debian-binary') {
        var ver = ascii(u, d, size).replace(/\n/g, '\\n');
        f(d, size, 'debian-binary: format version', ver, 'da',
          'Plain text version line. dpkg requires the major version to be 2.');
      } else if (rawName.slice(-7) === '.tar.gz' && size >= 18 && u[d] === 0x1f && u[d + 1] === 0x8b) {
        f(d, 2, rawName + ': gzip magic', '1F 8B', 'mg', k === 2 ? 'Fixed gzip signature inside the ar member.' : '');
        f(d + 2, 8, rawName + ': gzip header',
          'method ' + u[d + 2] + ' (deflate), flags 0x' + hx(u[d + 3], 2) + ', mtime ' + u32le(u, d + 4),
          'me', k === 2 ? 'Standard 10-byte gzip header with mtime 0 for deterministic bytes.' : '');
        var tarDesc = rawName.indexOf('control') === 0 ? './control' : './usr/share/doc/hello-codex/README.txt';
        f(d + 10, size - 18, rawName + ': compressed tar', (size - 18) + ' bytes of DEFLATE data', 'da',
          'DEFLATE-compressed USTAR tar archive containing ' + tarDesc + '.');
        var crc = u32le(u, d + size - 8);
        var isz = u32le(u, d + size - 4);
        f(d + size - 8, 4, rawName + ': gzip CRC-32', hx(crc, 8), 'ck',
          'Little-endian CRC-32 of the uncompressed ' + isz + '-byte tar archive.');
        f(d + size - 4, 4, rawName + ': uncompressed size', isz + ' bytes', 'ln',
          'Little-endian original size modulo 2^32 (ISIZE).');
      } else {
        f(d, size, rawName + ': data', size + ' bytes', 'da', '');
      }

      var nxt = d + size;
      if ((size & 1) && nxt < u.length) {
        f(nxt, 1, 'member ' + k + ': pad byte',
          u[nxt] === 10 ? '0x0A (\\n)' : '0x' + hx(u[nxt], 2).toUpperCase(),
          'pd', 'ar aligns member headers to even byte offsets, so an odd-sized member is followed by one newline byte.');
        nxt += 1;
      }
      if (nxt <= o) {
        err = 'Parser stopped to avoid an infinite loop.';
        errKind = 'invalid';
        break;
      }
      o = nxt;
    }

    return {
      kind: baseKind + (errKind ? ' (' + errKind + ')' : ''),
      fields: fs,
      render: function (el, data) {
        var html = '';
        if (err) html += '<p class="fm-bad">' + esc(err) + '</p>';
        if (list.length) html += term('ar tv hello.deb', list.join('\n'));
        var gzMembers = err ? [] : members.filter(function (m) {
          return (m.name === 'control.tar.gz' || m.name === 'data.tar.gz') && m.d + m.n <= data.length;
        });
        if (!gzMembers.length) {
          el.innerHTML = html;
          return;
        }
        el.innerHTML = html + '<div data-deb-parts><p class="fm-dim">unpacking...</p></div>';
        Promise.all(gzMembers.map(function (m) {
          return X.inflate(data.subarray(m.d, m.d + m.n), 'gzip').then(function (raw) {
            return { name: m.name, entries: raw ? tarEntries(raw) : null };
          });
        })).then(function (outs) {
          var box = el.querySelector('[data-deb-parts]');
          if (!box) return;
          var parts = [];
          outs.forEach(function (item) {
            if (!item.entries) {
              parts.push('<p class="fm-note">This browser cannot decompress <code>' + esc(item.name) + '</code> here.</p>');
              return;
            }
            item.entries.forEach(function (en) {
              parts.push('<p class="fm-note"><code>' + esc(item.name) + '</code> holds <code>' + esc(en.name) + '</code>:</p>' +
                '<div class="fm-term">' + esc(en.text.replace(/\n$/, '')) + '</div>');
            });
          });
          box.innerHTML = parts.join('');
        });
      }
    };
  };

  /* ================= AVIF image (HEIF / ISOBMFF boxes) ================= */
  NAMES.avif = 'AVIF (.avif)';
  function u64be(u, o) {
    return X.u32be(u, o) * 4294967296 + X.u32be(u, o + 4);
  }
  P.avif = function (u) {
    var fs = [], f = F(fs), err = null, errKind = '', baseKind = 'AVIF image (HEIF/ISOBMFF boxes)';
    var u16be = X.u16be, u32be = X.u32be, imgW = 0, imgH = 0, brand = '', itemType = '';
    if (!u || u.length < 8) {
      err = 'File is too short to contain an ISO box header (expected at least 8 bytes).';
      errKind = 'invalid';
      return {
        kind: baseKind + ' (' + errKind + ')',
        fields: fs,
        render: function (el) { el.innerHTML = '<p class="fm-bad">' + esc(err) + '</p>'; }
      };
    }

    function boxHdr(o, limit) {
      if (o + 8 > limit) return null;
      var sz = u32be(u, o), ty = ascii(u, o + 4, 4);
      if (sz === 1) {
        if (o + 16 > limit) return { o: o, sz: limit - o, hdr: 8, ty: ty, st: 'truncated' };
        var big = u64be(u, o + 8);
        return { o: o, sz: big, hdr: 16, ty: ty, st: o + big <= limit ? 'ok' : 'truncated' };
      }
      if (sz === 0) return { o: o, sz: limit - o, hdr: 8, ty: ty, st: 'ok' };
      if (sz < 8) return { o: o, sz: sz, hdr: 8, ty: ty, st: 'invalid' };
      return { o: o, sz: sz, hdr: 8, ty: ty, st: o + sz <= limit ? 'ok' : 'truncated' };
    }

    var o = 0, k = 0;
    while (o < u.length && k < 64) {
      k++;
      var h = boxHdr(o, u.length);
      if (!h) {
        f(o, u.length - o, 'truncated box header', (u.length - o) + ' of 8 bytes', 'me',
          'The file ended inside an 8-byte ISO box header.');
        err = 'Truncated ISO box header.';
        errKind = 'truncated';
        break;
      }
      var bo = h.o, sz = h.sz, hdr = h.hdr, ty = h.ty;
      if (h.st === 'invalid') {
        f(bo, 4, ty + ' box size', sz + ' (invalid, less than 8)', 'ln',
          'An ISO box size must be at least 8 bytes (or 0 for end of file, or 1 for a 64-bit size).');
        f(bo + 4, 4, ty + ' box type', ty, 'ty', '');
        err = 'Invalid box size (' + sz + ') in box ' + ty + '.';
        errKind = 'invalid';
        break;
      }
      if (h.st === 'truncated') {
        f(bo, 4, ty + ' box size', sz + ' bytes (exceeds file)', 'ln',
          'The box size reaches past the end of the file.');
        f(bo + 4, 4, ty + ' box type', ty, 'ty', '');
        if (bo + 8 < u.length) {
          f(bo + 8, u.length - (bo + 8), ty + ' body (truncated)',
            (u.length - (bo + 8)) + ' of ' + (sz - hdr) + ' bytes', 'da',
            'The file ended before this box finished.');
        }
        err = 'Box ' + ty + ' is truncated (' + (u.length - bo) + ' of ' + sz + ' bytes).';
        errKind = 'truncated';
        break;
      }
      if (ty === 'ftyp') {
        brand = ascii(u, bo + 8, 4);
        var minor = u32be(u, bo + 12), compat = [], p;
        for (p = bo + 16; p + 4 <= bo + sz; p += 4) compat.push(ascii(u, p, 4));
        f(bo, 4, 'ftyp size', sz, 'ln', 'Big-endian 4-byte box size, counting this 8-byte header.');
        f(bo + 4, 4, 'ftyp type', 'ftyp', 'ty', 'File Type box: declares which ISO Base Media File Format brands the file follows.');
        f(bo + 8, 4, 'major brand', brand, 'mg', 'Primary format brand. HEIC photos use heic or heix here; AVIF uses avif.');
        f(bo + 12, 4, 'minor version', minor, 'me', 'Informative version number for the major brand (0 here).');
        f(bo + 16, sz - 16, 'compatible brands', compat.join(', '), 'ty', 'List of 4-character brands this file also satisfies (mif1 marks HEIF still images).');
      } else if (ty === 'meta') {
        f(bo, 4, 'meta size', sz, 'ln', 'Container box holding all image item metadata.');
        f(bo + 4, 4, 'meta type', 'meta', 'ty', 'Meta box: a FullBox (adds 4 bytes of version and flags before its child boxes).');
        f(bo + 8, 4, 'meta version and flags', 'v' + u[bo + 8] + ', flags 0x' + hx(u[bo + 9], 2) + hx(u[bo + 10], 2) + hx(u[bo + 11], 2), 'me',
          'FullBox header before the nested boxes begin.');
        var mo = bo + 12, mend = bo + sz, mc = 0;
        while (mo < mend && mc < 64) {
          mc++;
          var mh = boxHdr(mo, mend);
          if (!mh || mh.st !== 'ok') { err = 'Invalid child box inside meta.'; errKind = 'invalid'; break; }
          var co = mh.o, csz = mh.sz, cty = mh.ty;
          if (cty === 'hdlr') {
            var htype = ascii(u, co + 16, 4);
            f(co, 8, 'hdlr header', csz + ' bytes, hdlr', 'ty', 'Handler Reference box: names the kind of content inside meta.');
            f(co + 8, csz - 8, 'hdlr handler type', htype + ' (still picture)', 'me', 'pict identifies a HEIF/AVIF still-image collection rather than a video track.');
          } else if (cty === 'pitm') {
            var pid = u16be(u, co + 12);
            f(co, 8, 'pitm header', csz + ' bytes, pitm', 'ty', 'Primary Item box: names which item ID is the main photo to display.');
            f(co + 8, 4, 'pitm version and flags', 'v' + u[co + 8] + ', flags 0x' + hx(u[co + 9], 2) + hx(u[co + 10], 2) + hx(u[co + 11], 2), 'me', 'Version 0 uses a 16-bit item ID.');
            f(co + 12, 2, 'primary item ID', pid, 'pt', 'Display item 1 first. Other items in a real photo may be thumbnails or Exif metadata.');
          } else if (cty === 'iloc') {
            var offSz = u[co + 12] >> 4, lenSz = u[co + 12] & 15, baseSz = u[co + 13] >> 4;
            var icnt = u16be(u, co + 14), iid = u16be(u, co + 16), dref = u16be(u, co + 18), ecnt = u16be(u, co + 20);
            var eoff = u32be(u, co + 22), elen = u32be(u, co + 26);
            f(co, 8, 'iloc header', csz + ' bytes, iloc', 'ty', 'Item Location box: maps each item ID to its byte offset and length inside the file.');
            f(co + 8, 8, 'iloc layout', 'v' + u[co + 8] + ', offset ' + offSz + 'B, length ' + lenSz + 'B, base ' + baseSz + 'B, ' + icnt + ' item', 'me', 'Field sizes for the item location table that follows.');
            f(co + 16, 6, 'item 1 header', 'item ' + iid + ', dref ' + dref + ', ' + ecnt + ' extent', 'me', 'Data reference 0 means the bytes live in this same file (inside mdat).');
            f(co + 22, 4, 'item 1 offset', eoff, 'pt', "Absolute byte offset where item 1's coded AV1 frame begins inside mdat.");
            f(co + 26, 4, 'item 1 length', elen, 'ln', 'Byte length of item 1 (' + eoff + ' + ' + elen + ' = ' + (eoff + elen) + ', end of mdat).');
          } else if (cty === 'iinf') {
            var ecnt2 = u16be(u, co + 12);
            f(co, 8, 'iinf header', csz + ' bytes, iinf', 'ty', 'Item Information box: lists the type and name of each item.');
            f(co + 8, 6, 'iinf header data', 'v' + u[co + 8] + ', ' + ecnt2 + ' entry', 'me', 'Version 0 stores a 16-bit entry count.');
            var ioOff = co + 14, ih = boxHdr(ioOff, co + csz);
            if (ih && ih.st === 'ok' && ih.ty === 'infe') {
              itemType = ascii(u, ioOff + 16, 4);
              var iname = ascii(u, ioOff + 20, ih.sz - 20).replace(/\0+$/, '');
              f(ioOff, 8, 'infe header', ih.sz + ' bytes, infe', 'ty', 'Item Info Entry box describing one item.');
              f(ioOff + 8, 8, 'infe item ID and flags', 'v' + u[ioOff + 8] + ', item ' + u16be(u, ioOff + 12) + ', prot ' + u16be(u, ioOff + 14), 'me', 'Links this entry to item 1 (matching pitm and iloc).');
              f(ioOff + 16, 4, 'item type', itemType, 'ty', 'av01 means AV1 coded image data. Our sample has only one item; a tiled HEIC photo usually puts a grid item as primary, linked via iref (dimg) to hvc1 tile items.');
              f(ioOff + 20, ih.sz - 20, 'item name', iname, 'me', 'Null-terminated human-readable label for the item.');
            }
          } else if (cty === 'iprp') {
            f(co, 8, 'iprp header', csz + ' bytes, iprp', 'ty', 'Item Properties box: holds shared properties (ipco) and links them to items (ipma).');
            var po = co + 8, pc = 0;
            while (po < co + csz && pc < 64) {
              pc++;
              var ph = boxHdr(po, co + csz);
              if (!ph || ph.st !== 'ok') break;
              var qo = ph.o, qsz = ph.sz, qty = ph.ty;
              if (qty === 'ipco') {
                f(qo, 8, 'ipco header', qsz + ' bytes, ipco', 'ty', 'Item Property Container box: numbered list of properties (1, 2, 3, 4).');
                var xo = qo + 8, idx = 0;
                while (xo < qo + qsz && idx < 64) {
                  idx++;
                  var xh = boxHdr(xo, qo + qsz);
                  if (!xh || xh.st !== 'ok') break;
                  var ro = xh.o, rsz = xh.sz, rty = xh.ty;
                  if (rty === 'ispe') {
                    imgW = u32be(u, ro + 12); imgH = u32be(u, ro + 16);
                    f(ro, rsz, 'prop ' + idx + ': ispe', imgW + ' x ' + imgH + ' px', 'me', 'Image Spatial Extents: pixel width and height of the decoded picture.');
                  } else if (rty === 'pixi') {
                    var nc = u[ro + 12], bits = [], bi;
                    for (bi = 0; bi < nc; bi++) bits.push(u[ro + 13 + bi]);
                    f(ro, rsz, 'prop ' + idx + ': pixi', nc + ' channels, ' + bits.join(', ') + ' bit', 'me', 'Pixel Information: bit depth per colour channel (here 8-bit Y, Cb, Cr).');
                  } else if (rty === 'av1C') {
                    var b1 = u[ro + 9], b2 = u[ro + 10];
                    var prof = b1 >> 5, lvl = b1 & 31, sub = ((b2 >> 3) & 1) && ((b2 >> 2) & 1) ? '4:2:0' : 'other';
                    f(ro, rsz, 'prop ' + idx + ': av1C', 'profile ' + prof + ', level ' + lvl + ', ' + sub, 'me', 'AV1 codec configuration box. A HEIC photo stores hvcC here instead.');
                  } else if (rty === 'colr') {
                    var colType = ascii(u, ro + 8, 4), prim = u16be(u, ro + 12), xfer = u16be(u, ro + 14), mat = u16be(u, ro + 16), full = (u[ro + 18] >> 7) & 1;
                    f(ro, rsz, 'prop ' + idx + ': colr', colType + ' (' + prim + '/' + xfer + '/' + mat + ', full ' + full + ')', 'me', 'Colour Information box: nclx codes for primaries, transfer curve, matrix and range.');
                  }
                  if (rsz <= 0) break;
                  xo += rsz;
                }
              } else if (qty === 'ipma') {
                f(qo, 8, 'ipma header', qsz + ' bytes, ipma', 'ty', 'Item Property Association box: attaches ipco properties to each item ID.');
                f(qo + 8, qsz - 8, 'ipma links', 'item 1 -> 1, 2, 3 (essential), 4', 'pt', 'High bit 0x80 on 3 (av1C) marks it essential: a reader must understand it to decode.');
              }
              if (qsz <= 0) break;
              po += qsz;
            }
          }
          if (csz <= 0) break;
          mo += csz;
        }
      } else if (ty === 'mdat') {
        f(bo, 4, 'mdat size', sz, 'ln', 'Media Data box size, including this 8-byte header.');
        f(bo + 4, 4, 'mdat type', 'mdat', 'ty', 'Media Data box: raw compressed image bytes pointed to by iloc.');
        f(bo + 8, sz - 8, 'AV1 coded image', (sz - 8) + ' bytes', 'da', 'Compressed AV1 bitstream for item 1, referenced by iloc offset 275 and length 357.');
      }
      if (sz <= 0) { err = 'Parser stopped to avoid an infinite loop.'; errKind = 'invalid'; break; }
      o += sz;
    }

    return {
      kind: baseKind + (errKind ? ' (' + errKind + ')' : ''),
      fields: fs,
      render: function (el, data) {
        if (err) {
          el.innerHTML = '<p class="fm-bad">' + esc(err) + '</p>';
          return;
        }
        el.innerHTML = '<img class="fm-img" alt="Decoded AVIF preview" src="data:image/avif;base64,' + X.toB64(data) + '">' +
          '<p class="fm-note">' + esc(brand + ' / ' + itemType + ', ' + imgW + ' x ' + imgH + ' px, single item in mdat') + '</p>';
      }
    };
  };

  /* ================= SQLite table leaf page (0x0d, 512 bytes) ================= */
  NAMES.sqlite = 'SQLite page (0x0d)';
  function readVarint(u, o) {
    if (o >= u.length) return null;
    var v = 0, i, b;
    for (i = 0; i < 8; i++) {
      if (o + i >= u.length) return null;
      b = u[o + i];
      v = v * 128 + (b & 0x7f);
      if (!(b & 0x80)) return { v: v, n: i + 1 };
    }
    if (o + 8 >= u.length) return null;
    return { v: v * 256 + u[o + 8], n: 9 };
  }
  function serialInfo(st) {
    if (st === 0) return { name: 'NULL', n: 0 };
    if (st >= 1 && st <= 4) return { name: 'int' + (st * 8), n: st };
    if (st === 5) return { name: 'int48', n: 6 };
    if (st === 6) return { name: 'int64', n: 8 };
    if (st === 7) return { name: 'float64', n: 8 };
    if (st === 8) return { name: 'const 0', n: 0 };
    if (st === 9) return { name: 'const 1', n: 0 };
    if (st >= 12 && st % 2 === 0) return { name: 'BLOB (' + ((st - 12) / 2) + ' B)', n: (st - 12) / 2 };
    return { name: 'TEXT (' + ((st - 13) / 2) + ' B)', n: (st - 13) / 2 };
  }
  function intBE(u, o, n) {
    var v = 0, i;
    for (i = 0; i < n; i++) v = v * 256 + u[o + i];
    if (n > 0 && (u[o] & 0x80)) v -= Math.pow(2, n * 8);
    return v;
  }
  P.sqlite = function (u) {
    var fs = [], f = F(fs), err = null, errKind = '', rows = [];
    var baseKind = 'SQLite table leaf page (0x0d)';
    var u16be = X.u16be;
    if (!u || u.length < 8) {
      err = 'Page is too short to hold an 8-byte SQLite B-tree leaf page header.';
      errKind = 'invalid';
      return {
        kind: baseKind + ' (' + errKind + ')',
        fields: fs,
        render: function (el) { el.innerHTML = '<p class="fm-bad">' + esc(err) + '</p>'; }
      };
    }
    var ptype = u[0];
    if (ptype !== 0x0d) {
      err = 'Expected table B-tree leaf page type 0x0d, got 0x' + hx(ptype, 2) + '.';
      errKind = 'invalid';
      return {
        kind: baseKind + ' (' + errKind + ')',
        fields: fs,
        render: function (el) { el.innerHTML = '<p class="fm-bad">' + esc(err) + '</p>'; }
      };
    }
    var freeblk = u16be(u, 1), ncells = u16be(u, 3), cstart = u16be(u, 5) || 65536, frag = u[7];
    f(0, 1, 'page type', '0x0d (table leaf)', 'mg', 'Marks a B-tree leaf page storing table rows. Other values mean interior or index pages.');
    f(1, 2, 'first freeblock', freeblk, 'pt', 'Offset of the first freeblock on this page, or 0 if no gaps from deleted rows exist.');
    f(3, 2, 'cell count', ncells, 'ln', 'Number of live row pointers in the cell pointer array that starts at offset 8.');
    f(5, 2, 'cell content start', cstart, 'pt', 'Offset where the cell content area begins (cells are added backward toward offset 0).');
    f(7, 1, 'fragmented free bytes', frag, 'me', 'Loose free bytes inside the cell content area too small to form a freeblock.');

    if (8 + ncells * 2 > u.length) {
      f(8, u.length - 8, 'cell pointers (truncated)', (u.length - 8) + ' of ' + (ncells * 2) + ' bytes', 'pt',
        'The page ended inside the cell pointer array.');
      err = 'Cell pointer array truncated (' + ncells + ' cells claimed, only ' + (u.length - 8) + ' bytes left).';
      errKind = 'truncated';
      return {
        kind: baseKind + ' (' + errKind + ')',
        fields: fs,
        render: function (el) { el.innerHTML = '<p class="fm-bad">' + esc(err) + '</p>'; }
      };
    }

    var ptrs = [], i, limit = Math.min(ncells, 256);
    for (i = 0; i < limit; i++) {
      var po = u16be(u, 8 + i * 2);
      ptrs.push(po);
      f(8 + i * 2, 2, 'cell pointer ' + (i + 1), po, 'pt', 'Byte offset on this page to row ' + (i + 1) + ' (sorted in rowid order).');
    }
    var ptrEnd = 8 + ptrs.length * 2;
    var gapEnd = u.length;
    for (i = 0; i < ptrs.length; i++) if (ptrs[i] >= ptrEnd && ptrs[i] < gapEnd) gapEnd = ptrs[i];
    if (gapEnd > ptrEnd) {
      f(ptrEnd, gapEnd - ptrEnd, 'unallocated space', (gapEnd - ptrEnd) + ' zero bytes', 'pd',
        'Empty middle of the slotted page: cell pointers grow toward higher offsets, cells grow toward lower offsets.');
    }

    var uniq = ptrs.slice().sort(function (a, b) { return a - b; }).filter(function (v, idx, arr) { return idx === 0 || v !== arr[idx - 1]; });
    for (i = 0; i < uniq.length; i++) {
      var off = uniq[i];
      if (off < ptrEnd || off >= u.length) {
        err = 'Cell pointer ' + off + ' is outside valid page bounds (' + ptrEnd + '..' + (u.length - 1) + ').';
        errKind = 'truncated';
        break;
      }
      var o = off;
      var v1 = readVarint(u, o); if (!v1) { err = 'Truncated varint at offset ' + o + '.'; errKind = 'truncated'; break; } o += v1.n;
      var v2 = readVarint(u, o); if (!v2) { err = 'Truncated varint at offset ' + o + '.'; errKind = 'truncated'; break; } o += v2.n;
      var hdrStart = o;
      var v3 = readVarint(u, o); if (!v3) { err = 'Truncated varint at offset ' + o + '.'; errKind = 'truncated'; break; } o += v3.n;
      if (hdrStart + v3.v > u.length) { err = 'Row ' + v2.v + ' record header exceeds page bounds.'; errKind = 'truncated'; break; }
      var stTypes = [];
      while (o < hdrStart + v3.v) {
        var vs = readVarint(u, o);
        if (!vs) { err = 'Truncated serial type varint at offset ' + o + '.'; errKind = 'truncated'; break; }
        o += vs.n;
        stTypes.push(vs.v);
      }
      if (err) break;
      f(off, v1.n, 'row ' + v2.v + ': payload size', v1.v + ' bytes', 'ln', 'Varint byte length of the record (header plus column values).');
      f(off + v1.n, v2.n, 'row ' + v2.v + ': rowid', v2.v, 'ty', 'Varint integer key for this table row.');
      var stDesc = stTypes.map(function (st) { return st + ' (' + serialInfo(st).name + ')'; }).join(', ');
      f(hdrStart, v3.v, 'row ' + v2.v + ': record header', v3.v + ' B: ' + stDesc, 'me', 'Header length varint followed by one serial type varint per column.');
      var vo = hdrStart + v3.v, cols = [], ci;
      for (ci = 0; ci < stTypes.length; ci++) {
        var st = stTypes[ci], info = serialInfo(st);
        if (vo + info.n > u.length) { err = 'Row ' + v2.v + ' column ' + (ci + 1) + ' exceeds page bounds.'; errKind = 'truncated'; break; }
        var disp;
        if (st >= 13 && st % 2 === 1) {
          var txtVal = utf8(u, vo, info.n);
          disp = "'" + txtVal + "'";
          cols.push(txtVal);
        } else if (st >= 1 && st <= 6) {
          var numVal = intBE(u, vo, info.n);
          disp = String(numVal);
          cols.push(String(numVal));
        } else {
          disp = ascii(u, vo, info.n);
          cols.push(disp);
        }
        f(vo, info.n, 'row ' + v2.v + ': col ' + (ci + 1), disp, 'da', 'Decoded using serial type ' + st + ' (' + info.name + ').');
        vo += info.n;
      }
      if (err) break;
      rows.push({ rowid: v2.v, cols: cols });
    }

    rows.sort(function (a, b) { return a.rowid - b.rowid; });
    return {
      kind: baseKind + (errKind ? ' (' + errKind + ')' : ''),
      fields: fs,
      render: function (el) {
        var html = '';
        if (err) html += '<p class="fm-bad">' + esc(err) + '</p>';
        if (rows.length) {
          html += term('SELECT rowid, name, qty FROM items;',
            rows.map(function (r) { return r.rowid + '|' + r.cols.join('|'); }).join('\n'));
        }
        el.innerHTML = html;
      }
    };
  };
})();
