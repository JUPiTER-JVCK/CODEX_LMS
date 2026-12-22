/* polybuild: put one file inside another and let real parsers open the result.
   The method and the limits of each format follow mitra by Ange Albertini (github.com/corkami/mitra, MIT). Files are made and read in this page.
   args: {files: {png: base64, …}, host, guest, how} */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;
  // One character per byte. TextDecoder('latin1') would not do: it is windows-1252 and changes 0x80 to 0x9f.
  const enc = new TextEncoder(), dec = { decode: b => { let t = ''; for (let i = 0; i < b.length; i += 4096) t += String.fromCharCode(...b.subarray(i, i + 4096)); return t; } }, join = (...parts) => { const out = new Uint8Array(parts.reduce((n, p) => n + p.length, 0)); let at = 0; parts.forEach(p => { out.set(p, at); at += p.length; }); return out; };
  const le = (n, size) => Uint8Array.from({ length: size }, (_, i) => n >>> (8 * i) & 255), be = (n, size) => le(n, size).reverse(), rd = (b, at, size) => { let v = 0; for (let i = size - 1; i >= 0; i--) v = v * 256 + b[at + i]; return v; };
  const TABLE = Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xEDB88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
  const crc32 = b => { let c = 0xFFFFFFFF; for (const x of b) c = TABLE[(c ^ x) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; };

  /** Hosts: where a foreign block can go, how it is wrapped so that the format skips it, and what has to be corrected afterwards. */
  const HOST = {
    png: { name: 'PNG', mime: 'image/png', tail: true, where: () => 33, wrap: d => { const t = enc.encode('prVt'); return [join(be(d.length, 4), t), be(crc32(join(t, d)), 4)]; }, how: 'a private chunk after IHDR. Its lower-case first letter means “you may ignore me”.' },
    gif: { name: 'GIF', mime: 'image/gif', tail: true, where: b => 13 + (b[10] & 128 ? 3 * (2 << (b[10] & 7)) : 0), wrap: d => d.length > 255 ? null : [Uint8Array.of(0x21, 0xFE, d.length), Uint8Array.of(0)], how: 'a comment extension. One comment block holds at most 255 bytes, so larger guests would be cut into pieces.' },
    jpg: { name: 'JPEG', mime: 'image/jpeg', tail: true, where: () => 2, wrap: d => d.length > 65533 ? null : [join(Uint8Array.of(0xFF, 0xFE), be(d.length + 2, 2)), new Uint8Array(0)], how: 'a comment segment right after Start Of Image.' },
    bmp: { name: 'BMP', mime: 'image/bmp', tail: true, where: b => rd(b, 10, 4), wrap: () => [new Uint8Array(0), new Uint8Array(0)], fix: (b, n) => { b.set(le(rd(b, 2, 4) + n, 4), 2); b.set(le(rd(b, 10, 4) + n, 4), 10); }, how: 'a gap between the palette and the pixels. The header says where the pixels start, so the pointer is moved.' },
    gz: { name: 'gzip', mime: 'application/gzip', tail: false, where: () => 10, wrap: d => d.length > 65531 ? null : [join(le(d.length + 4, 2), enc.encode('zz'), le(d.length, 2)), new Uint8Array(0)], fix: b => { b[3] |= 4; }, how: 'the “extra” header field, switched on with a flag bit.' },
    wasm: { name: 'WebAssembly', mime: 'application/wasm', tail: false, where: () => 8, wrap: d => { const leb = n => { const o = []; do { o.push(n & 127 | (n > 127 ? 128 : 0)); n >>>= 7; } while (n); return Uint8Array.from(o); }, name = Uint8Array.of(1, 120); return [join(Uint8Array.of(0), leb(d.length + 2), name), new Uint8Array(0)]; }, how: 'a custom section, which every engine skips.' }
  };
  /** Guests do not have to begin at byte 0. limit: how late they may start; move: correct their own offsets. */
  const GUEST = {
    zip: { name: 'ZIP', limit: Infinity, why: 'A ZIP reader starts at the end of the file and works backwards.', move: (b, n) => { const end = lastIndex(b, 'PK\x05\x06'); let at = rd(b, end + 16, 4); b.set(le(at + n, 4), end + 16); while (dec.decode(b.subarray(at, at + 4)) === 'PK\x01\x02') { b.set(le(rd(b, at + 42, 4) + n, 4), at + 42); at += 46 + rd(b, at + 28, 2) + rd(b, at + 30, 2) + rd(b, at + 32, 2); } } },
    pdf: { name: 'PDF', limit: 1016, why: 'Most PDF readers accept %PDF- anywhere in the first 1,024 bytes.', move: (b, n) => { const t = dec.decode(b), x = t.lastIndexOf('xref\n0 '), s = t.replace(/(\d{10}) 00000 n /g, (_, o) => String(+o + n).padStart(10, '0') + ' 00000 n ').replace(/startxref\n(\d+)/, (_, o) => 'startxref\n' + (+o + n)); return x < 0 ? b : Uint8Array.from(s, c => c.charCodeAt(0)); } },
    html: { name: 'HTML', limit: Infinity, why: 'A browser that has been told “this is HTML” skips everything it cannot use.', move: b => b }
  };
  function lastIndex(b, text) { return dec.decode(b).lastIndexOf(text); }
  /** Build a polyglot. Returns the bytes and which range belongs to whom. */
  function build(files, host, guest, how, fixOffsets) {
    const H = HOST[host], G = GUEST[guest], base = files[host], raw = files[guest];
    if (how === 'after' && !H.tail) return { error: H.name + ' does not allow anything after its end.' };
    let at = base.length, head = new Uint8Array(0), foot = head;
    if (how === 'inside') {
      const w = H.wrap(raw);
      if (!w) return { error: 'The guest is ' + raw.length + ' bytes, too large for one block in ' + H.name + '.' };
      at = H.where(base); [head, foot] = w;
    }
    const start = at + head.length;
    if (start > G.limit) return { error: 'The guest would start at byte ' + start + '. ' + G.why };
    let inner = raw.slice();
    if (fixOffsets) inner = G.move(inner, start) || inner;
    if (how === 'inside') [head, foot] = H.wrap(inner);        // the PNG checksum covers the corrected guest
    const front = base.slice(0, at), out = join(front, head, inner, foot, base.subarray(at));
    if (how === 'inside' && H.fix) H.fix(out, head.length + inner.length + foot.length);
    const map = [['host', 0, at], ['wrap', at, start], ['guest', start, start + inner.length], ['wrap', start + inner.length, start + inner.length + foot.length], ['host', start + inner.length + foot.length, out.length]].filter(r => r[2] > r[1]);
    return { bytes: out, map, start };
  }
  /** A strict ZIP reader: every offset must point at the right signature and the checksum must match. */
  function readZip(b) {
    const end = lastIndex(b, 'PK\x05\x06');
    if (end < 0) return { ok: false, text: 'no end record found' };
    const at = rd(b, end + 16, 4);
    if (dec.decode(b.subarray(at, at + 4)) !== 'PK\x01\x02') return { ok: false, text: 'the end record points to byte ' + at + ', where there is no directory' };
    const local = rd(b, at + 42, 4), size = rd(b, at + 20, 4), n = rd(b, local + 26, 2), x = rd(b, local + 28, 2), data = b.subarray(local + 30 + n + x, local + 30 + n + x + size), name = dec.decode(b.subarray(local + 30, local + 30 + n));
    if (dec.decode(b.subarray(local, local + 4)) !== 'PK\x03\x04') return { ok: false, text: 'the directory points to byte ' + local + ', where there is no file' };
    return crc32(data) === rd(b, at + 16, 4) ? { ok: true, text: name + ': ' + dec.decode(data).trim() } : { ok: false, text: 'checksum mismatch' };
  }
  function readPdf(b) {
    const t = dec.decode(b), p = t.indexOf('%PDF-');
    if (p < 0) return { ok: false, text: 'no %PDF- signature' };
    if (p > 1016) return { ok: false, text: 'the signature is at byte ' + p + ', too late for most readers' };
    const x = +(t.match(/startxref\s+(\d+)\s+%%EOF/) || [])[1], said = (t.match(/\(([^)]*)\) Tj/) || [])[1];
    if (t.slice(x, x + 4) !== 'xref') return { ok: false, text: 'startxref points to byte ' + x + ', where there is no table. Many readers then search the whole file and open it anyway.' };
    const bad = [...t.slice(x).matchAll(/(\d{10}) 00000 n/g)].findIndex((m, i) => !t.slice(+m[1]).startsWith((i + 1) + ' 0 obj'));
    return bad >= 0 ? { ok: false, text: 'object ' + (bad + 1) + ' is not where the table says' } : { ok: true, text: 'one page that says “' + said + '”' };
  }
  function readHtml(b) { const d = new DOMParser().parseFromString(dec.decode(b), 'text/html'), m = d.title === 'HTML' && d.body.textContent.match(/Hello[^\n]*page/); return m ? { ok: true, text: 'a page titled “' + d.title + '” that says “' + m[0] + '”' } : { ok: false, text: 'nothing it recognises' }; }
  async function readHost(kind, b) {
    const H = HOST[kind];
    try {
      if (/^image/.test(H.mime)) { const bmp = await createImageBitmap(new Blob([b], { type: H.mime })), c = h('canvas', { width: bmp.width, height: bmp.height, role: 'img', 'aria-label': 'The decoded picture' }); c.getContext('2d').drawImage(bmp, 0, 0); return { ok: true, text: bmp.width + ' × ' + bmp.height + ' pixels', node: c }; }
      if (kind === 'gz') { const t = await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).text(); return { ok: true, text: '“' + t.trim() + '”' }; }
      const m = await WebAssembly.instantiate(b); return { ok: true, text: 'a module whose function add() returns ' + m.instance.exports.add() };
    } catch (e) { return { ok: false, text: 'refused: ' + (e.message || e) }; }
  }
  const readGuest = (kind, b) => kind === 'zip' ? readZip(b) : kind === 'pdf' ? readPdf(b) : readHtml(b);
  const magic = b => { const t = dec.decode(b.subarray(0, 12)); return t.startsWith('\x89PNG\r\n\x1a\n') ? 'image/png' : /^GIF8[79]a/.test(t) ? 'image/gif' : t.startsWith('\xff\xd8\xff') ? 'image/jpeg' : t.startsWith('BM') ? 'image/bmp' : t.startsWith('\x1f\x8b') ? 'application/gzip' : t.startsWith('\0asm') ? 'application/wasm' : 'unknown'; };
  window.__poly = { build, readZip, readPdf, readHtml, readHost, readGuest, magic, crc32, HOST, GUEST };

  W.polybuild = function (args) {
    const a = args || {}, files = Object.fromEntries(Object.entries(a.files).map(([k, v]) => [k, Uint8Array.from(atob(v), c => c.charCodeAt(0))]));
    const root = V.card(a.title || 'Build a file that is two files', a.about || 'Choose a host and a guest. The lab assembles the bytes, then hands the same file to a real reader of each format.');
    const row = h('div', { class: 'vz-row' });
    root.append(row);
    const host = V.select(row, 'Host (starts at byte 0)', Object.entries(HOST).map(([k, v]) => [k, v.name]), show, a.host || 'png');
    const guest = V.select(row, 'Guest', Object.entries(GUEST).map(([k, v]) => [k, v.name]), show, a.guest || 'zip');
    const how = V.segments(row, 'Where the guest goes', [['inside', 'Inside the host'], ['after', 'After its end']], a.how || 'inside', show);
    const fix = V.check(row, 'Correct the guest’s offsets', true, show);
    const note = h('p', { class: 'vz-note' }), bar = h('div', { class: 'pb-bar', role: 'img' }), readers = h('div', { class: 'pb-readers', 'aria-live': 'polite' }), hex = h('pre', { class: 'pb-hex', tabindex: '0', 'aria-label': 'Hex dump of the file' }), act = h('div', { class: 'vz-row' });
    root.append(note, bar);
    V.legend(root, [['var(--ch-1)', 'read by the host’s parser'], ['var(--dim)', 'wrapper: “skip this many bytes”'], ['var(--ch-2)', 'the guest']]);
    root.append(readers, act, h('h5', { text: 'The bytes' }), hex);
    let made = null, turn = 0;
    V.button(act, 'Download the file', () => { if (!made) return; const url = URL.createObjectURL(new Blob([made.bytes])), link = h('a', { href: url, download: 'polyglot.' + host.value }); link.click(); setTimeout(() => URL.revokeObjectURL(url), 1000); });
    const again = V.button(act, 'Defend: decode and save the picture again', async () => {
      const c = readers.querySelector('canvas'); if (!c) return;
      const blob = await new Promise(r => c.toBlob(r, 'image/png')), b = new Uint8Array(await blob.arrayBuffer());
      made = { bytes: b, map: [['host', 0, b.length]] };
      note.textContent = 'The picture was decoded to pixels and written as a new PNG. Only pixels survive that journey, so the guest is gone. This is why upload services re-encode images.';
      paint('png');
    });
    function paint(kind) {
      const mine = ++turn, b = made.bytes, total = b.length;
      bar.replaceChildren(...made.map.map(([who, s, e]) => { const x = h('span', { class: 'pb-' + who, title: who + ', bytes ' + s + ' to ' + (e - 1) }); x.style.flex = Math.max((e - s) / total, 0.012) + ' 1 0'; return x; }));
      bar.setAttribute('aria-label', made.map.map(([who, s, e]) => who + ' bytes ' + s + ' to ' + (e - 1)).join(', '));
      const of = i => made.map.find(([, s, e]) => i >= s && i < e)[0], rows = [], limit = Math.min(total, 640);
      for (let r = 0; r < limit; r += 16) {
        const line = h('div', {}, [h('i', { text: r.toString(16).padStart(4, '0') + '  ' })]), text = [];
        for (let i = r; i < r + 16; i++) { if (i < total) { line.append(h('span', { class: 'pb-' + of(i), text: b[i].toString(16).padStart(2, '0') }), i % 16 === 7 ? '  ' : ' '); text.push(h('span', { class: 'pb-' + of(i), text: b[i] > 32 && b[i] < 127 ? String.fromCharCode(b[i]) : '·' })); } else line.append('   '); }
        line.append(' ', ...text); rows.push(line);
      }
      if (total > limit) rows.push(h('div', { text: '… ' + (total - limit) + ' more bytes' }));
      hex.replaceChildren(...rows);
      const card = (title, r) => h('div', { class: 'pb-reader ' + (r.ok ? 'ok' : 'no') }, [h('b', { text: title }), h('p', { text: (r.ok ? '✓ ' : '✗ ') + r.text }), r.node || null]);
      readHost(kind, b).then(r => { if (mine !== turn) return; readers.replaceChildren(card('Opened as ' + HOST[kind].name, r), card('Opened as ' + GUEST[guest.value].name, readGuest(guest.value, b)), card('Type guessed from the first bytes', { ok: magic(b) !== 'unknown', text: magic(b) })); again.disabled = !r.node; });
    }
    function show() {
      const r = build(files, host.value, guest.value, how.value, fix.checked);
      fix.disabled = guest.value === 'html';
      if (r.error) { made = null; turn++; note.textContent = r.error; bar.replaceChildren(); readers.replaceChildren(h('div', { class: 'pb-reader no' }, [h('b', { text: 'Not possible this way' }), h('p', { text: r.error })])); hex.textContent = ''; again.disabled = true; return; }
      made = r;
      note.textContent = (how.value === 'inside' ? 'The guest sits in ' + HOST[host.value].how : HOST[host.value].name + ' readers stop at the end marker and ignore what follows.') + ' It starts at byte ' + r.start + '. ' + GUEST[guest.value].why;
      paint(host.value);
    }
    show();
    return root;
  };
})();
