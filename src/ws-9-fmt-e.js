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
        return { o: o, sz: big, hdr: 16, ty: ty, st: big < 16 ? 'invalid' : (o + big <= limit ? 'ok' : 'truncated') };
      }
      if (sz === 0) return { o: o, sz: limit - o, hdr: 8, ty: ty, st: 'ok' };
      if (sz < 8) return { o: o, sz: sz, hdr: 8, ty: ty, st: 'invalid' };
      return { o: o, sz: sz, hdr: 8, ty: ty, st: o + sz <= limit ? 'ok' : 'truncated' };
    }

    var o = 0, k = 0, ilocOff = null, ilocLen = null, primaryId = null;
    while (o < u.length && k < 64 && !err) {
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
        f(bo, 4, ty + ' box size', sz + ' (invalid)', 'ln',
          'An ISO box size must be at least 8 bytes (16 bytes for a 64-bit size, or 0 for end of file).');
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
        if (sz < hdr + 8) {
          f(bo, sz, 'ftyp (invalid)', sz + ' bytes', 'me', 'ftyp requires at least major brand and minor version.');
          err = 'Invalid ftyp box size (' + sz + ' bytes).';
          errKind = 'invalid';
          break;
        }
        brand = ascii(u, bo + hdr, 4);
        var minor = u32be(u, bo + hdr + 4), compat = [], p;
        for (p = bo + hdr + 8; p + 4 <= bo + sz; p += 4) compat.push(ascii(u, p, 4));
        f(bo, 4, 'ftyp size', sz, 'ln', 'Big-endian 4-byte box size, counting this 8-byte header.');
        f(bo + 4, 4, 'ftyp type', 'ftyp', 'ty', 'File Type box: declares which ISO Base Media File Format brands the file follows.');
        f(bo + hdr, 4, 'major brand', brand, 'mg', 'Primary format brand. HEIC photos use heic or heix here; AVIF uses avif.');
        f(bo + hdr + 4, 4, 'minor version', minor, 'me', 'Informative version number for the major brand (0 here).');
        if (sz > hdr + 8) {
          f(bo + hdr + 8, sz - (hdr + 8), 'compatible brands', compat.join(', '), 'ty', 'List of 4-character brands this file also satisfies (mif1 marks HEIF still images).');
        }
      } else if (ty === 'meta') {
        if (sz < hdr + 4) {
          f(bo, sz, 'meta (invalid)', sz + ' bytes', 'me', 'meta is a FullBox requiring 4 version/flags bytes.');
          err = 'Invalid meta box size (' + sz + ' bytes).';
          errKind = 'invalid';
          break;
        }
        f(bo, 4, 'meta size', sz, 'ln', 'Container box holding all image item metadata.');
        f(bo + 4, 4, 'meta type', 'meta', 'ty', 'Meta box: a FullBox (adds 4 bytes of version and flags before its child boxes).');
        f(bo + hdr, 4, 'meta version and flags', 'v' + u[bo + hdr] + ', flags 0x' + hx(u[bo + hdr + 1], 2) + hx(u[bo + hdr + 2], 2) + hx(u[bo + hdr + 3], 2), 'me',
          'FullBox header before the nested boxes begin.');
        var mo = bo + hdr + 4, mend = bo + sz, mc = 0;
        while (mo < mend && mc < 64) {
          mc++;
          var mh = boxHdr(mo, mend);
          if (!mh || mh.st !== 'ok') { err = 'Invalid child box inside meta.'; errKind = 'invalid'; break; }
          var co = mh.o, csz = mh.sz, chdr = mh.hdr, cty = mh.ty;
          if (cty === 'hdlr') {
            if (csz < chdr + 12) { err = 'Invalid hdlr box size (' + csz + ' bytes).'; errKind = 'invalid'; break; }
            var htype = ascii(u, co + chdr + 8, 4);
            f(co, chdr, 'hdlr header', csz + ' bytes, hdlr', 'ty', 'Handler Reference box: names the kind of content inside meta.');
            f(co + chdr, csz - chdr, 'hdlr handler type', htype + (htype === 'pict' ? ' (still picture)' : ''), 'me', 'pict identifies a HEIF/AVIF still-image collection rather than a video track.');
          } else if (cty === 'pitm') {
            if (csz < chdr + 6) { err = 'Invalid pitm box size (' + csz + ' bytes).'; errKind = 'invalid'; break; }
            var pid = u16be(u, co + chdr + 4);
            primaryId = pid;
            f(co, chdr, 'pitm header', csz + ' bytes, pitm', 'ty', 'Primary Item box: names which item ID is the main photo to display.');
            f(co + chdr, 4, 'pitm version and flags', 'v' + u[co + chdr] + ', flags 0x' + hx(u[co + chdr + 1], 2) + hx(u[co + chdr + 2], 2) + hx(u[co + chdr + 3], 2), 'me', 'Version 0 uses a 16-bit item ID.');
            f(co + chdr + 4, 2, 'primary item ID', pid, 'pt', 'Display item ' + pid + ' first. Other items in a real photo may be thumbnails or Exif metadata.');
          } else if (cty === 'iloc') {
            if (csz < chdr + 22) { err = 'Invalid iloc box size (' + csz + ' bytes).'; errKind = 'invalid'; break; }
            var offSz = u[co + chdr + 4] >> 4, lenSz = u[co + chdr + 4] & 15, baseSz = u[co + chdr + 5] >> 4;
            var icnt = u16be(u, co + chdr + 6), iid = u16be(u, co + chdr + 8), dref = u16be(u, co + chdr + 10), ecnt = u16be(u, co + chdr + 12);
            var eoff = u32be(u, co + chdr + 14), elen = u32be(u, co + chdr + 18);
            ilocOff = eoff; ilocLen = elen;
            f(co, chdr, 'iloc header', csz + ' bytes, iloc', 'ty', 'Item Location box: maps each item ID to its byte offset and length inside the file.');
            f(co + chdr, 8, 'iloc layout', 'v' + u[co + chdr] + ', offset ' + offSz + 'B, length ' + lenSz + 'B, base ' + baseSz + 'B, ' + icnt + ' item', 'me', 'Field sizes for the item location table that follows.');
            f(co + chdr + 8, 6, 'item 1 header', 'item ' + iid + ', dref ' + dref + ', ' + ecnt + ' extent', 'me', 'Data reference 0 means the bytes live in this same file (inside mdat).');
            f(co + chdr + 14, 4, 'item 1 offset', eoff, 'pt', "Absolute byte offset where item 1's coded AV1 frame begins inside mdat.");
            f(co + chdr + 18, 4, 'item 1 length', elen, 'ln', 'Byte length of item 1 (' + eoff + ' + ' + elen + ' = ' + (eoff + elen) + ', end of mdat).');
          } else if (cty === 'iinf') {
            if (csz < chdr + 6) { err = 'Invalid iinf box size (' + csz + ' bytes).'; errKind = 'invalid'; break; }
            var ecnt2 = u16be(u, co + chdr + 4);
            f(co, chdr, 'iinf header', csz + ' bytes, iinf', 'ty', 'Item Information box: lists the type and name of each item.');
            f(co + chdr, 6, 'iinf header data', 'v' + u[co + chdr] + ', ' + ecnt2 + ' entry', 'me', 'Version 0 stores a 16-bit entry count.');
            var ioOff = co + chdr + 6, ih = boxHdr(ioOff, co + csz);
            if (!ih || ih.st !== 'ok') { err = 'Invalid infe box inside iinf.'; errKind = 'invalid'; break; }
            if (ih.ty === 'infe') {
              if (ih.sz < ih.hdr + 12) { err = 'Invalid infe box size (' + ih.sz + ' bytes).'; errKind = 'invalid'; break; }
              itemType = ascii(u, ioOff + ih.hdr + 8, 4);
              var nameLen = ih.sz - (ih.hdr + 12);
              var iname = ascii(u, ioOff + ih.hdr + 12, nameLen).replace(/\0+$/, '');
              f(ioOff, ih.hdr, 'infe header', ih.sz + ' bytes, infe', 'ty', 'Item Info Entry box describing one item.');
              f(ioOff + ih.hdr, 8, 'infe item ID and flags', 'v' + u[ioOff + ih.hdr] + ', item ' + u16be(u, ioOff + ih.hdr + 4) + ', prot ' + u16be(u, ioOff + ih.hdr + 6), 'me', 'Links this entry to item ' + u16be(u, ioOff + ih.hdr + 4) + ' (matching pitm and iloc).');
              f(ioOff + ih.hdr + 8, 4, 'item type', itemType, 'ty', 'av01 means AV1 coded image data. Our sample has only one item; a tiled HEIC photo usually puts a grid item as primary, linked via iref (dimg) to hvc1 tile items.');
              if (nameLen > 0) {
                f(ioOff + ih.hdr + 12, nameLen, 'item name', iname, 'me', 'Null-terminated human-readable label for the item.');
              }
            }
          } else if (cty === 'iprp') {
            f(co, chdr, 'iprp header', csz + ' bytes, iprp', 'ty', 'Item Properties box: holds shared properties (ipco) and links them to items (ipma).');
            var po = co + chdr, pc = 0;
            while (po < co + csz && pc < 64) {
              pc++;
              var ph = boxHdr(po, co + csz);
              if (!ph || ph.st !== 'ok') { err = 'Invalid child box inside iprp.'; errKind = 'invalid'; break; }
              var qo = ph.o, qsz = ph.sz, qhdr = ph.hdr, qty = ph.ty;
              if (qty === 'ipco') {
                f(qo, qhdr, 'ipco header', qsz + ' bytes, ipco', 'ty', 'Item Property Container box: numbered list of properties (1, 2, 3, 4).');
                var xo = qo + qhdr, idx = 0;
                while (xo < qo + qsz && idx < 64) {
                  idx++;
                  var xh = boxHdr(xo, qo + qsz);
                  if (!xh || xh.st !== 'ok') { err = 'Invalid property box inside ipco.'; errKind = 'invalid'; break; }
                  var ro = xh.o, rsz = xh.sz, rhdr = xh.hdr, rty = xh.ty;
                  if (rty === 'ispe') {
                    if (rsz < rhdr + 12) { err = 'Invalid ispe box size (' + rsz + ' bytes).'; errKind = 'invalid'; break; }
                    imgW = u32be(u, ro + rhdr + 4); imgH = u32be(u, ro + rhdr + 8);
                    f(ro, rsz, 'prop ' + idx + ': ispe', imgW + ' x ' + imgH + ' px', 'me', 'Image Spatial Extents: pixel width and height of the decoded picture.');
                  } else if (rty === 'pixi') {
                    if (rsz < rhdr + 5) { err = 'Invalid pixi box size (' + rsz + ' bytes).'; errKind = 'invalid'; break; }
                    var nc = u[ro + rhdr + 4], bits = [], bi;
                    if (rsz < rhdr + 5 + nc) { err = 'Truncated pixi channel list.'; errKind = 'invalid'; break; }
                    for (bi = 0; bi < nc; bi++) bits.push(u[ro + rhdr + 5 + bi]);
                    f(ro, rsz, 'prop ' + idx + ': pixi', nc + ' channels, ' + bits.join(', ') + ' bit', 'me', 'Pixel Information: bit depth per colour channel (here 8-bit Y, Cb, Cr).');
                  } else if (rty === 'av1C') {
                    if (rsz < rhdr + 3) { err = 'Invalid av1C box size (' + rsz + ' bytes).'; errKind = 'invalid'; break; }
                    var b1 = u[ro + rhdr + 1], b2 = u[ro + rhdr + 2];
                    var prof = b1 >> 5, lvl = b1 & 31, sub = ((b2 >> 3) & 1) && ((b2 >> 2) & 1) ? '4:2:0' : 'other';
                    f(ro, rsz, 'prop ' + idx + ': av1C', 'profile ' + prof + ', level ' + lvl + ', ' + sub, 'me', 'AV1 codec configuration box. A HEIC photo stores hvcC here instead.');
                  } else if (rty === 'colr') {
                    if (rsz < rhdr + 11) { err = 'Invalid colr box size (' + rsz + ' bytes).'; errKind = 'invalid'; break; }
                    var colType = ascii(u, ro + rhdr, 4), prim = u16be(u, ro + rhdr + 4), xfer = u16be(u, ro + rhdr + 6), mat = u16be(u, rhdr + 8), full = (u[ro + rhdr + 10] >> 7) & 1;
                    f(ro, rsz, 'prop ' + idx + ': colr', colType + ' (' + prim + '/' + xfer + '/' + mat + ', full ' + full + ')', 'me', 'Colour Information box: nclx codes for primaries, transfer curve, matrix and range.');
                  }
                  if (rsz <= 0) break;
                  xo += rsz;
                }
                if (err) break;
              } else if (qty === 'ipma') {
                if (qsz <= qhdr) { err = 'Invalid ipma box size (' + qsz + ' bytes).'; errKind = 'invalid'; break; }
                f(qo, qhdr, 'ipma header', qsz + ' bytes, ipma', 'ty', 'Item Property Association box: attaches ipco properties to each item ID.');
                var ipText = 'item ' + (primaryId || 1) + ' -> 1, 2, 3 (essential), 4';
                f(qo + qhdr, qsz - qhdr, 'ipma links', ipText, 'pt', 'High bit 0x80 on 3 (av1C) marks it essential: a reader must understand it to decode.');
              }
              if (qsz <= 0) break;
              po += qsz;
            }
            if (err) break;
          }
          if (csz <= 0) break;
          mo += csz;
        }
        if (err) break;
      } else if (ty === 'mdat') {
        f(bo, 4, 'mdat size', sz, 'ln', 'Media Data box size, including this ' + hdr + '-byte header.');
        f(bo + 4, 4, 'mdat type', 'mdat', 'ty', 'Media Data box: raw compressed image bytes pointed to by iloc.');
        if (sz > hdr) {
          var ilocNote = (ilocOff !== null && ilocLen !== null)
            ? 'iloc offset ' + ilocOff + ' and length ' + ilocLen
            : 'offset ' + (bo + hdr) + ' and length ' + (sz - hdr);
          f(bo + hdr, sz - hdr, 'AV1 coded image', (sz - hdr) + ' bytes', 'da', 'Compressed AV1 bitstream for item ' + (primaryId || 1) + ', referenced by ' + ilocNote + '.');
        }
      }
      if (sz <= 0) { err = 'Parser stopped to avoid an infinite loop.'; errKind = 'invalid'; break; }
      o += sz;
    }

    return {
      kind: baseKind + (errKind ? ' (' + errKind + ')' : ''),
      fields: fs,
      img: 'image/avif',
      render: function (el, data) {
        if (err) {
          el.innerHTML = '<p class="fm-bad">' + esc(err) + '</p>';
          return;
        }
        el.innerHTML = '<img class="fm-pix" alt="Decoded AVIF preview" src="data:image/avif;base64,' + X.toB64(data) + '">' +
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
    if (st === 10 || st === 11) return { name: 'reserved', n: 0, reserved: true };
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
      var cellLimit = (i + 1 < uniq.length) ? uniq[i + 1] : u.length;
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
      if (v3.v < v3.n) { err = 'Row ' + v2.v + ' record header length (' + v3.v + ') is shorter than its varint.'; errKind = 'invalid'; break; }
      if (hdrStart + v3.v > cellLimit) { err = 'Row ' + v2.v + ' record header exceeds cell bounds.'; errKind = 'invalid'; break; }
      var stTypes = [];
      while (o < hdrStart + v3.v) {
        var vs = readVarint(u, o);
        if (!vs) { err = 'Truncated serial type varint at offset ' + o + '.'; errKind = 'truncated'; break; }
        o += vs.n;
        stTypes.push(vs.v);
      }
      if (err) break;
      var badSt = null, si;
      for (si = 0; si < stTypes.length; si++) if (serialInfo(stTypes[si]).reserved) { badSt = stTypes[si]; break; }
      if (badSt !== null) {
        err = 'Row ' + v2.v + ' uses reserved serial type ' + badSt + '.';
        errKind = 'invalid';
        break;
      }
      f(off, v1.n, 'row ' + v2.v + ': payload size', v1.v + ' bytes', 'ln', 'Varint byte length of the record (header plus column values).');
      f(off + v1.n, v2.n, 'row ' + v2.v + ': rowid', v2.v, 'ty', 'Varint integer key for this table row.');
      var stDesc = stTypes.map(function (st) { return st + ' (' + serialInfo(st).name + ')'; }).join(', ');
      f(hdrStart, v3.v, 'row ' + v2.v + ': record header', v3.v + ' B: ' + stDesc, 'me', 'Header length varint followed by one serial type varint per column.');
      var vo = hdrStart + v3.v, cols = [], ci;
      for (ci = 0; ci < stTypes.length; ci++) {
        var st = stTypes[ci], info = serialInfo(st);
        if (info.reserved) { err = 'Row ' + v2.v + ' uses reserved serial type ' + st + '.'; errKind = 'invalid'; break; }
        if (vo + info.n > u.length) { err = 'Row ' + v2.v + ' column ' + (ci + 1) + ' exceeds page bounds.'; errKind = 'truncated'; break; }
        if (vo + info.n > cellLimit) { err = 'Row ' + v2.v + ' column ' + (ci + 1) + ' overlaps the next cell at offset ' + cellLimit + '.'; errKind = 'invalid'; break; }
        var disp;
        if (st >= 13 && st % 2 === 1) {
          var txtVal = utf8(u, vo, info.n);
          disp = "'" + txtVal + "'";
          cols.push(txtVal);
        } else if (st >= 1 && st <= 6) {
          var numVal = intBE(u, vo, info.n);
          disp = String(numVal);
          cols.push(String(numVal));
        } else if (st === 0) {
          disp = 'NULL'; cols.push('NULL');
        } else if (st === 8) {
          disp = '0'; cols.push('0');
        } else if (st === 9) {
          disp = '1'; cols.push('1');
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

  /* Lazy loader for the J6a File Anatomy pack (src/packs/anatomy.js.gz).
     Keeps src/ws-9-fmt-a.js untouched: only intercepts fmtanat widgets whose
     samples belong to the pack, unpacks it once on demand, registers the 8
     parsers on window.__fmt.P, and swaps the rendered widget into place. */
  var ANAT_IDS = { flac: 1, ogg: 1, aac: 1, mkv: 1, xz: 1, sevenzip: 1, 'class': 1, tiff: 1, aiff: 1, caf: 1, rf64: 1, iso: 1, dicom: 1 };
  var anatPromise = null;
  function loadAnatomy() {
    if (window.__fmtAnatomy) return Promise.resolve(window.__fmtAnatomy);
    if (!anatPromise) {
      anatPromise = window.__pack('anatomy').then(function (code) {
        var s = document.createElement('script');
        s.textContent = code;
        document.head.append(s);
        s.remove();
        if (!window.__fmtAnatomy) throw new Error('the anatomy pack did not start');
        Object.keys(ANAT_IDS).forEach(function (k) {
          if (window.__fmtAnatomy[k]) P[k] = window.__fmtAnatomy[k];
        });
        return window.__fmtAnatomy;
      });
    }
    return anatPromise;
  }
  if (window.__widgets && typeof window.__widgets.fmtanat === 'function') {
    var origFmtAnat = window.__widgets.fmtanat;
    window.__widgets.fmtanat = function (args) {
      var list = (args && args.samples) || [];
      var needsPack = list.some(function (s) { return ANAT_IDS[s.kind || s.id]; });
      if (!needsPack) return origFmtAnat(args);
      if (window.__fmtAnatomy) {
        Object.keys(ANAT_IDS).forEach(function (k) {
          if (window.__fmtAnatomy[k] && !P[k]) P[k] = window.__fmtAnatomy[k];
        });
        return origFmtAnat(args);
      }
      var holder = document.createElement('div');
      holder.className = 'wg fm';
      holder.innerHTML = '<div class="fm-hd"><h4>' + esc((args && args.title) || 'Format explorer') + '</h4></div><p class="fm-note">Unpacking the offline format parser…</p>';
      loadAnatomy().then(function () {
        var real = origFmtAnat(args);
        if (holder.parentNode) holder.parentNode.replaceChild(real, holder);
      }, function (err) {
        holder.innerHTML = '<div class="fm-hd"><h4>' + esc((args && args.title) || 'Format explorer') + '</h4></div><p class="fm-bad">' + esc('Could not load the format parser: ' + (err && err.message ? err.message : String(err))) + '</p>';
      });
      return holder;
    };
  }
})();
