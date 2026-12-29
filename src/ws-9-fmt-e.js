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
  function tarHint(u, d, size) {
    if (size < 10) return 'a tar archive';
    return '';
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
        var inner = tarHint(u, d, size);
        f(d + 10, size - 18, rawName + ': compressed tar', (size - 18) + ' bytes of DEFLATE data', 'da',
          'DEFLATE-compressed USTAR tar archive containing ' + (inner || tarDesc) + '.');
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
})();
