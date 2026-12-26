/* Memory and Disk Forensics labs. Captured Sleuth Kit output from the book image. Not a live tool. */
(function () {
  'use strict';
  const V = window.__viz, h = V.h, W = window.__widgets;
  const K = window.__core;
  const reduceMotion = () => window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const MMLS = 'DOS Partition Table\nOffset Sector: 0\nUnits are in 512-byte sectors\n\n      Slot      Start        End          Length       Description\n000:  Meta      0000000000   0000000000   0000000001   Primary Table (#0)\n001:  -------   0000000000   0000000127   0000000128   Unallocated\n002:  000:000   0000000128   0000129023   0000128896   NTFS / exFAT (0x07)\n003:  -------   0000129024   0000131071   0000002048   Unallocated\n';
  const FSSTAT = 'FILE SYSTEM INFORMATION\n--------------------------------------------\nFile System Type: NTFS\nVolume Serial Number: 885ED1675ED14F16\nOEM Name: NTFS    \nVolume Name: BOOK\nVersion: Windows XP\n\nMETADATA INFORMATION\n--------------------------------------------\nFirst Cluster of MFT: 5370\nFirst Cluster of MFT Mirror: 2\nSize of MFT Entries: 1024 bytes\nSize of Index Records: 4096 bytes\nRange: 0 - 256\nRoot Directory: 5\n\nCONTENT INFORMATION\n--------------------------------------------\nSector Size: 512\nCluster Size: 4096\nTotal Cluster Range: 0 - 16110\nTotal Sector Range: 0 - 128894\n\n$AttrDef Attribute Values:\n$STANDARD_INFORMATION (16)   Size: 48-72   Flags: Resident\n$ATTRIBUTE_LIST (32)   Size: No Limit   Flags: Non-resident\n$FILE_NAME (48)   Size: 68-578   Flags: Resident,Index\n$OBJECT_ID (64)   Size: 0-256   Flags: Resident\n$SECURITY_DESCRIPTOR (80)   Size: No Limit   Flags: Non-resident\n$VOLUME_NAME (96)   Size: 2-256   Flags: Resident\n$VOLUME_INFORMATION (112)   Size: 12-12   Flags: Resident\n$DATA (128)   Size: No Limit   Flags: \n$INDEX_ROOT (144)   Size: No Limit   Flags: Resident\n$INDEX_ALLOCATION (160)   Size: No Limit   Flags: Non-resident\n$BITMAP (176)   Size: No Limit   Flags: Non-resident\n$REPARSE_POINT (192)   Size: 0-16384   Flags: Non-resident\n$EA_INFORMATION (208)   Size: 8-8   Flags: Resident\n$EA (224)   Size: 0-65536   Flags: \n$LOGGED_UTILITY_STREAM (256)   Size: 0-65536   Flags: Non-resident\n';
  const FLS = 'r/r 4-128-1:\t$AttrDef\nr/r 8-128-2:\t$BadClus\nr/r 8-128-1:\t$BadClus:$Bad\nr/r 6-128-4:\t$Bitmap\nr/r 7-128-1:\t$Boot\nd/d 11-144-4:\t$Extend\n+ d/d 29-144-2:\t$Deleted\n+ r/r 25-144-2:\t$ObjId:$O\n+ r/r 24-144-3:\t$Quota:$O\n+ r/r 24-144-2:\t$Quota:$Q\n+ r/r 26-144-2:\t$Reparse:$R\n+ d/d 27-144-2:\t$RmMetadata\n++ r/r 28-128-4:\t$Repair\n++ r/r 28-128-2:\t$Repair:$Config\n++ d/d 31-144-2:\t$Txf\n++ d/d 30-144-2:\t$TxfLog\n+++ r/r 32-128-2:\t$Tops\n+++ r/r 32-128-4:\t$Tops:$T\n+++ r/r 33-128-1:\t$TxfLog.blf\n+++ r/r 34-128-1:\t$TxfLogContainer00000000000000000001\n+++ r/r 35-128-1:\t$TxfLogContainer00000000000000000002\n+ r/r 38-128-3:\t$UsnJrnl:$J\n+ r/r 38-128-4:\t$UsnJrnl:$Max\nr/r 2-128-1:\t$LogFile\nr/r 0-128-6:\t$MFT\nr/r 1-128-1:\t$MFTMirr\nr/r 9-128-8:\t$Secure:$SDS\nr/r 9-144-11:\t$Secure:$SDH\nr/r 9-144-5:\t$Secure:$SII\nr/r 10-128-1:\t$UpCase\nr/r 10-128-4:\t$UpCase:$Info\nr/r 3-128-3:\t$Volume\nr/r 39-128-1:\tkeep.txt\nr/r 40-128-1:\treuse.txt\nd/d 36-144-1:\tSystem Volume Information\n+ r/r 37-128-1:\tWPSettings.dat\n-/r * 41-128-1:\tnote.txt\nV/V 256:\t$OrphanFiles\n';
  const FLS_D = '-/r * 41-128-1:\tnote.txt\n';
  const ICAT = {
    39: 'kept for the book\r\n',
    40: 'this file reuses clusters\r\n',
    41: 'edited text\r\n'
  };
  const MACTIME_UTC = 'Date,Size,Type,Mode,UID,GID,Meta,File Name\nSat Dec 26 2026 05:49:05,19,macb,r/rrwxrwxrwx,0,0,39-128-1,"/keep.txt"\nSat Dec 26 2026 05:49:07,13,mac.,-/rrwxrwxrwx,0,0,41-128-1,"/note.txt (deleted)"\nSat Dec 26 2026 05:49:11,27,macb,r/rrwxrwxrwx,0,0,40-128-1,"/reuse.txt"\n';
  const MACTIME_NY = 'Date,Size,Type,Mode,UID,GID,Meta,File Name\nSat Dec 26 2026 00:49:05,19,macb,r/rrwxrwxrwx,0,0,39-128-1,"/keep.txt"\nSat Dec 26 2026 00:49:07,13,mac.,-/rrwxrwxrwx,0,0,41-128-1,"/note.txt (deleted)"\nSat Dec 26 2026 00:49:11,27,macb,r/rrwxrwxrwx,0,0,40-128-1,"/reuse.txt"\n';
  const USNJLS = '39-1\t5-5\t1798264145.916060900\tFILE_CREATE \tkeep.txt\n40-1\t5-5\t1798264145.918216400\tFILE_CREATE \tgone.txt\n41-1\t5-5\t1798264145.918216400\tFILE_CREATE \tnote.txt\n41-1\t5-5\t1798264147.924155200\tDATA_EXTEND CLOSE \tnote.txt\n40-1\t5-5\t1798264149.928212900\tFILE_DELETE CLOSE \tgone.txt\n41-1\t5-5\t1798264149.928212900\tFILE_DELETE CLOSE \tnote.txt\n40-2\t5-5\t1798264151.928776000\tFILE_CREATE \treuse.txt\n';

  const MMLS_ROWS = [
    { id: 'meta', slot: '000', start: '0', end: '0', kind: 'metadata', desc: 'Primary Table (#0)' },
    { id: 'gap-before', slot: '001', start: '0', end: '127', kind: 'unallocated', desc: 'Unallocated' },
    { id: 'ntfs', slot: '002', start: '128', end: '129023', kind: 'partition', desc: 'NTFS / exFAT (0x07)' },
    { id: 'gap-after', slot: '003', start: '129024', end: '131071', kind: 'unallocated', desc: 'Unallocated' }
  ];
  const FILES = [
    { name: 'keep.txt', inode: '39', allocated: true, bytes: ICAT[39], resident: true },
    { name: 'reuse.txt', inode: '40', allocated: true, bytes: ICAT[40], resident: true },
    { name: 'note.txt', inode: '41', allocated: false, bytes: ICAT[41], resident: true },
    { name: '$BadClus', inode: '8', allocated: true, bytes: null, resident: false },
    { name: '$BadClus:$Bad', inode: '8', allocated: true, bytes: null, resident: false }
  ];
  const HASHES = {
    'book.raw': '07408fbbd554af036c55a9ad9138868a6c9417c5ec940e5def013e372b67150f',
    'case-note.txt': 'c58e67c3b6ed4cfe1bb1eeab0574365ac4269063fff305e6a48700754524615c',
    'mmls.txt': 'd58eb4b8739809a6465317cd91e08d84cc4769e8f5e8f4d17aa883c936453a84',
    'fsstat.txt': '475263763d67bebef8435a4085d22a58224cc3521f05df1340818df2bdb7ad0d',
    'fls.txt': 'b7dac72610c41450bdab60d3ecc200c24ad8a11cfba89ba5f2c1c53e48bd6d2a',
    'fls-deleted.txt': '732340ca77f512ba901ed33a55c4f66506b9310e83863e373ad72bea84ca523a',
    'fls-deleted-paths.txt': '732340ca77f512ba901ed33a55c4f66506b9310e83863e373ad72bea84ca523a',
    'body.txt': '77d995393f5b546d3a4f07f57e0eae3538da599335a797cbee1d95dccd80bcae',
    'mactime.txt': '25489e8fc677ff980d8bd4c8aae7179af59ed62f7e63d5371f5bf1223e2db26b',
    'mactime-america-new-york.txt': 'ebbf6f3148ed0d20501161ebe4b0972bca19a5e0d3c5e35152783f20cddd4721',
    'icat-keep.txt': '0331f6f5525c9c6dc9f5d3482bacd22551f07009e1c2f463741eab9c6baedfdc',
    'icat-note.txt': '4cda5c7e7cff72b25c938a5d09d7b39ab752365bee2fd70db7984df99fc79492',
    'icat-reuse.txt': '0b73b592aac2cda43fbb4afa5f3da36f9bd8163fedd18516485bb3737817f3e4',
    'istat-keep.txt': '68ebdc23726938980a05d900cce8e064777671b87ef847983d9c35f0d3cfa1e9',
    'istat-reuse.txt': '3395950bad6325c5198eaf71d85a34595fe5ca9ddb228cf6e20e0a052a3e3aa4',
    'istat-note.txt': 'ca7f3c87eaecd0641d1c0fc89e3292b704a0270e4ad2c7a0baa6cbcd3e9e8025',
    'usn-journal.txt': '9e13ccc05680a87a8f4d47933069b125a41224c83957b9785196bd9cf87039ef',
    'usn-book-files.txt': '293902c2121b2af4069d21ebddb5d69f8108e402e9bfa2a7ef2b516edc0d8473',
    'usnjls.txt': '3cb5756035eb1c58116bd5d9acd91078d359d57a7499b08ef22961ff3f4ad540',
    'MEMORY.txt': '8baa50b5137c8533234d05ff7ab15c171e1609d4e9ce0aa0c9b24314721007f6',
    'linux.pslist.txt': '8e9d4145dc18b13de2566d67e13b724fe2064019db44cba952b4717652d6c75a',
    'linux.pstree.txt': '80c61ad1bbb69495a52770d8e4fb4ec468e9a81ba75b1bb016dd643b74d6db9c',
    'banners.txt': 'b7c8278ba74c70a1f20f6603a843fffce0f37c1b67313a6a9b9dd946d0e34a81',
    'kernel-version.txt': '745322ecb27976cfe4135324fc79db65053b370a48b4f81fa648c05997b20394',
    'windows-plugins.txt': 'fa64081fe99b3f95e8b02e8565bb826e13c7a8e7aadf0d98d1498d39e31231a7',
    'SHA256SUMS': '1911686d36915f8d76ff022ce630e4d66f25a871343b62435ec2206ac89182b8'
  };

  const DL = (window.claude && typeof window.claude.use === 'function') ? Promise.resolve(window.claude.use('downloads')).catch(function () { return null; }) : Promise.resolve(null);
  const CRC = (function () { var t = [], c, n, k; for (n = 0; n < 256; n++) { c = n; for (k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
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
  function b64(u8) { var s = ''; for (var i = 0; i < u8.length; i++) s += String.fromCharCode(u8[i]); return btoa(s); }
  function toast(msg) { if (K && K.toast) K.toast(msg); }

  function modelNote(text) {
    return h('p', { class: 'foren-model', text: text || 'Simplified model: captured tool text from the book image, not a live Sleuth Kit run.' });
  }
  function resultBox() {
    return h('p', { class: 'foren-result', role: 'status', text: 'Answer first. The captured output stays hidden until you check.' });
  }
  function captureBox(text) {
    const pre = h('pre', { class: 'foren-capture', hidden: true, 'data-capture': '1' });
    pre.textContent = text;
    return pre;
  }
  function reveal(pre) { pre.hidden = false; }
  function setResult(el, text, kind) {
    el.className = 'foren-result' + (kind ? ' ' + kind : '');
    el.textContent = text;
  }
  function field(parent, label, value) {
    const input = h('input', { type: 'text', spellcheck: 'false', autocomplete: 'off', 'aria-label': label, value: value || '' });
    parent.append(h('label', {}, [h('span', { text: label }), input]));
    return input;
  }

  W.forenmmls = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Read the partition map', a.about || 'Answer with the start sector of the file system from the captured rows.');
    const out = resultBox();
    const capture = captureBox(MMLS);
    const rows = h('div', { class: 'foren-rows' });
    let marked = '';
    const start = field(root, 'File-system start sector', '');
    MMLS_ROWS.forEach(row => {
      const btn = h('button', { type: 'button', class: 'foren-pick', 'aria-pressed': 'false', 'data-row': row.id }, [
        'Slot ' + row.slot + ', start ' + row.start + ', ' + row.desc,
        h('span', { class: 'tag', text: row.kind })
      ]);
      btn.addEventListener('click', () => {
        marked = row.id;
        rows.querySelectorAll('.foren-pick').forEach(b => b.setAttribute('aria-pressed', String(b === btn)));
      });
      rows.append(btn);
    });
    V.button(root, 'Check', () => {
      reveal(capture);
      const typed = start.value.trim();
      const row = MMLS_ROWS.find(r => r.id === marked);
      if (typed === '0' || (row && row.kind === 'unallocated')) {
        setResult(out, 'That start sector belongs to unallocated space or to the start of the disk. The file system starts at the partition start sector.', 'bad');
        return;
      }
      if (typed === '128' && (!row || row.id === 'ntfs')) {
        setResult(out, 'The file system starts at the NTFS partition start sector. The captured mmls listing is now shown.', 'ok');
        return;
      }
      setResult(out, 'Use the start sector of the partition that holds the file system, not an unallocated range.', 'bad');
    }, true);
    root.append(modelNote('Simplified model: one disk and the captured mmls rows of the book image.'), rows, capture, out);
    return root;
  };

  W.forenfsstat = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Read fsstat', a.about || 'Find the cluster size and the root directory in the captured fsstat text.');
    const out = resultBox();
    const capture = captureBox(FSSTAT);
    capture.hidden = false;
    const cluster = field(root, 'Cluster size from CONTENT INFORMATION', '');
    const inode = field(root, 'Root directory from METADATA INFORMATION', '');
    V.button(root, 'Check', () => {
      const c = cluster.value.trim();
      const r = inode.value.trim();
      if (c === '512') {
        setResult(out, '512 is the sector size. The cluster size is a different CONTENT INFORMATION field.', 'bad');
        return;
      }
      if (c === '4096' && r === '5') {
        setResult(out, 'The cluster size comes from CONTENT INFORMATION. The root directory comes from METADATA INFORMATION.', 'ok');
        return;
      }
      setResult(out, 'Read Cluster Size under CONTENT INFORMATION and Root Directory under METADATA INFORMATION.', 'bad');
    }, true);
    root.append(modelNote('Simplified model: one captured fsstat listing of the book image.'), capture, out);
    return root;
  };

  W.foreninode = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'From name to inode to bytes', a.about || 'Choose a name, then step to the inode, then to the bytes.');
    const out = resultBox();
    const capture = captureBox(FLS);
    capture.hidden = false;
    let name = 'keep.txt', step = 0, answered = false;
    const steps = h('div', { class: 'foren-steps' });
    V.select(root, 'File name', FILES.map(f => [f.name, f.name]), v => { name = v; step = 0; draw(); }, 'keep.txt');
    function current() { return FILES.find(f => f.name === name); }
    function draw() {
      const f = current();
      const labels = [
        'Name: ' + f.name,
        'Inode or MFT entry: ' + (answered && step >= 1 ? f.inode : 'not opened yet'),
        'Bytes: ' + (answered && step >= 2 ? (f.bytes ? f.bytes.replace(/\r\n/g, '') : 'this name is a system stream; the lab stops at the shared entry') : 'not opened yet')
      ];
      steps.replaceChildren(...labels.map((text, i) => h('div', { class: 'foren-step' + (i === step ? ' on' : ''), text })));
    }
    function advance() { step = Math.min(2, step + 1); draw(); }
    V.button(root, 'Step', advance);
    const inodeAns = field(root, 'Inode of the chosen name', '');
    const pair = field(root, 'Are $BadClus and $BadClus:$Bad one file or two?', '');
    V.button(root, 'Check', () => {
      answered = true;
      reveal(capture);
      draw();
      const f = current();
      const typed = inodeAns.value.trim();
      const same = pair.value.trim().toLowerCase();
      if (typed !== f.inode) {
        setResult(out, 'Take the inode from the captured listing. The name alone is not the bytes.', 'bad');
        return;
      }
      if (same !== 'one' && same !== 'one file') {
        setResult(out, 'Two names with the same inode are one file. Read the shared entry in the listing.', 'bad');
        return;
      }
      setResult(out, 'The name, the inode and the bytes are three steps. Two names with the same inode are one file.', 'ok');
    }, true);
    root.append(modelNote('Simplified model: a handful of names from the book image listing. This NTFS image has no POSIX hard-link pair.'), steps, capture, out);
    draw();
    return root;
  };

  W.forenicat = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'List and recover', a.about || 'List names, then copy bytes by inode. A file name is not an icat argument.');
    const out = resultBox();
    const capture = captureBox(FLS + '\nDeleted only:\n' + FLS_D);
    capture.hidden = false;
    let deletedOnly = false;
    const listing = h('pre', { class: 'foren-capture' });
    listing.textContent = FLS;
    const inode = field(root, 'Inode for icat', '');
    V.button(root, 'Show deleted names only', () => {
      deletedOnly = !deletedOnly;
      listing.textContent = deletedOnly ? FLS_D : FLS;
    });
    V.button(root, 'Run icat', () => {
      listing.textContent = deletedOnly ? FLS_D : FLS;
      const raw = inode.value.trim();
      if (!/^\d+$/.test(raw)) {
        setResult(out, 'icat needs the inode, not the name.', 'bad');
        return;
      }
      const n = +raw;
      if (n === 41) {
        setResult(out, 'Recovered text: edited text. The deleted MFT entry was not reused.', 'ok');
        return;
      }
      if (n === 40) {
        setResult(out, 'That inode now belongs to a later file. The recovered text is not the old deleted file.', 'bad');
        return;
      }
      if (n === 39) {
        setResult(out, 'That inode is allocated. Recovered text: kept for the book.', 'ok');
        return;
      }
      setResult(out, 'No teaching file uses that inode in this lab.', 'bad');
    }, true);
    root.append(modelNote('Simplified model: captured fls, fls -d and icat text from the book image. The user files on this image are resident in the MFT entry.'), listing, capture, out);
    return root;
  };

  W.forenmactime = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Build the timeline', a.about || 'Set the case zone before you order events.');
    const out = resultBox();
    const capture = captureBox('');
    let zone = '';
    V.select(root, 'Zone', [['', 'unset'], ['UTC', 'UTC'], ['America/New_York', 'America/New_York']], v => {
      zone = v;
      if (!zone) {
        capture.hidden = true;
        capture.textContent = '';
        line.textContent = 'Timeline hidden until a zone is set.';
        return;
      }
      capture.textContent = zone === 'UTC' ? MACTIME_UTC : MACTIME_NY;
      reveal(capture);
      line.textContent = 'Timeline shown in ' + zone + '.';
    }, '');
    const first = field(root, 'Earlier event name', '');
    const second = field(root, 'Later event name', '');
    let step = 0;
    const line = h('p', { class: 'foren-step', text: 'Timeline hidden until a zone is set.' });
    function capturedRows() {
      return capture.textContent.split('\n').filter(row => row && !row.startsWith('Date,'));
    }
    V.button(root, 'Step', () => {
      if (capture.hidden) return;
      const rows = capturedRows();
      if (!rows.length) return;
      step = (step + 1) % rows.length;
      line.textContent = rows[step];
    });
    V.button(root, 'Check', () => {
      if (!zone) {
        setResult(out, 'The zone is unset. Do not order events from two zones until the case zone is set.', 'bad');
        return;
      }
      capture.textContent = zone === 'UTC' ? MACTIME_UTC : MACTIME_NY;
      reveal(capture);
      line.textContent = 'Timeline shown in ' + zone + '.';
      if (zone !== 'UTC') {
        setResult(out, 'Use the case zone. A New York printing of the same stamps is a different local hour.', 'bad');
        return;
      }
      if (first.value.trim() === 'note.txt modify' && second.value.trim() === 'reuse.txt') {
        setResult(out, 'In the case zone, the modify of the deleted note comes before the later new file. Full dates are kept.', 'ok');
        return;
      }
      setResult(out, 'Order the modify of the deleted note before the later new file, in the case zone.', 'bad');
    }, true);
    root.append(modelNote('Simplified model: the book image mactime rows for UTC and for America/New_York.'), line, capture, out);
    if (reduceMotion()) line.textContent = 'Set the zone, then use Step to read the captured rows one at a time.';
    return root;
  };


  const PSLIST = `Volatility 3 Framework 2.28.2

OFFSET (V)	PID	TID	PPID	COMM	UID	GID	EUID	EGID	CREATION TIME	File output

0x8e1d413027c0	1	1	0	init	0	0	0	0	2026-12-26 06:03:15.043366 UTC	Disabled
0x8e1d41300000	2	2	0	kthreadd	0	0	0	0	2026-12-26 06:03:15.046366 UTC	Disabled
0x8e1d41304f80	3	3	2	pool_workqueue_	0	0	0	0	2026-12-26 06:03:15.155366 UTC	Disabled
0x8e1d41394f80	4	4	2	kworker/R-rcu_g	0	0	0	0	2026-12-26 06:03:15.156366 UTC	Disabled
0x8e1d413927c0	5	5	2	kworker/R-rcu_p	0	0	0	0	2026-12-26 06:03:15.158366 UTC	Disabled
0x8e1d41390000	6	6	2	kworker/R-slub_	0	0	0	0	2026-12-26 06:03:15.158366 UTC	Disabled
0x8e1d4139cf80	7	7	2	kworker/R-netns	0	0	0	0	2026-12-26 06:03:15.159366 UTC	Disabled
0x8e1d4139a7c0	8	8	2	kworker/0:0	0	0	0	0	2026-12-26 06:03:15.159366 UTC	Disabled
0x8e1d41398000	9	9	2	kworker/0:0H	0	0	0	0	2026-12-26 06:03:15.160366 UTC	Disabled
0x8e1d413a27c0	10	10	2	kworker/0:1	0	0	0	0	2026-12-26 06:03:15.160366 UTC	Disabled
0x8e1d413a0000	11	11	2	kworker/u2:0	0	0	0	0	2026-12-26 06:03:15.161366 UTC	Disabled
0x8e1d413a4f80	12	12	2	kworker/R-mm_pe	0	0	0	0	2026-12-26 06:03:15.162366 UTC	Disabled
0x8e1d413acf80	13	13	2	rcu_tasks_kthre	0	0	0	0	2026-12-26 06:03:15.162366 UTC	Disabled
0x8e1d413aa7c0	14	14	2	rcu_tasks_rude_	0	0	0	0	2026-12-26 06:03:15.163366 UTC	Disabled
0x8e1d413a8000	15	15	2	rcu_tasks_trace	0	0	0	0	2026-12-26 06:03:15.163366 UTC	Disabled
0x8e1d413b27c0	16	16	2	ksoftirqd/0	0	0	0	0	2026-12-26 06:03:15.166366 UTC	Disabled
0x8e1d413b0000	17	17	2	rcu_preempt	0	0	0	0	2026-12-26 06:03:15.168366 UTC	Disabled
0x8e1d413b4f80	18	18	2	migration/0	0	0	0	0	2026-12-26 06:03:15.170366 UTC	Disabled
0x8e1d413c4f80	19	19	2	idle_inject/0	0	0	0	0	2026-12-26 06:03:15.176366 UTC	Disabled
0x8e1d413c27c0	20	20	2	cpuhp/0	0	0	0	0	2026-12-26 06:03:15.181366 UTC	Disabled
0x8e1d413c0000	21	21	2	kdevtmpfs	0	0	0	0	2026-12-26 06:03:15.195366 UTC	Disabled
0x8e1d413d27c0	22	22	2	kworker/R-inet_	0	0	0	0	2026-12-26 06:03:15.214366 UTC	Disabled
0x8e1d413d0000	23	23	2	kauditd	0	0	0	0	2026-12-26 06:03:15.253366 UTC	Disabled
0x8e1d413d4f80	24	24	2	khungtaskd	0	0	0	0	2026-12-26 06:03:15.273366 UTC	Disabled
0x8e1d41b427c0	25	25	2	oom_reaper	0	0	0	0	2026-12-26 06:03:15.275366 UTC	Disabled
0x8e1d41b40000	26	26	2	kworker/u2:1	0	0	0	0	2026-12-26 06:03:15.275366 UTC	Disabled
0x8e1d41b44f80	27	27	2	kworker/u2:2	0	0	0	0	2026-12-26 06:03:15.388366 UTC	Disabled
0x8e1d41b6cf80	28	28	2	kworker/R-write	0	0	0	0	2026-12-26 06:03:15.388366 UTC	Disabled
0x8e1d41b6a7c0	29	29	2	kcompactd0	0	0	0	0	2026-12-26 06:03:15.402366 UTC	Disabled
0x8e1d41b68000	30	30	2	ksmd	0	0	0	0	2026-12-26 06:03:15.419366 UTC	Disabled
0x8e1d41b727c0	31	31	2	kworker/R-kinte	0	0	0	0	2026-12-26 06:03:15.434366 UTC	Disabled
0x8e1d41b70000	32	32	2	kworker/R-kbloc	0	0	0	0	2026-12-26 06:03:15.438366 UTC	Disabled
0x8e1d41b74f80	33	33	2	kworker/R-blkcg	0	0	0	0	2026-12-26 06:03:15.439366 UTC	Disabled
0x8e1d41baa7c0	34	34	2	irq/9-acpi	0	0	0	0	2026-12-26 06:03:15.482366 UTC	Disabled
0x8e1d41ba8000	35	35	2	kworker/R-tpm_d	0	0	0	0	2026-12-26 06:03:15.615366 UTC	Disabled
0x8e1d41bacf80	36	36	2	kworker/R-ata_s	0	0	0	0	2026-12-26 06:03:15.620366 UTC	Disabled
0x8e1d41bb0000	37	37	2	kworker/R-md	0	0	0	0	2026-12-26 06:03:15.625366 UTC	Disabled
0x8e1d41bb4f80	38	38	2	kworker/R-md_bi	0	0	0	0	2026-12-26 06:03:15.625366 UTC	Disabled
0x8e1d41bb27c0	39	39	2	kworker/R-edac-	0	0	0	0	2026-12-26 06:03:15.626366 UTC	Disabled
0x8e1d41c10000	40	40	2	kworker/R-devfr	0	0	0	0	2026-12-26 06:03:15.628366 UTC	Disabled
0x8e1d41c14f80	41	41	2	watchdogd	0	0	0	0	2026-12-26 06:03:15.650366 UTC	Disabled
0x8e1d41c127c0	42	42	2	kworker/R-quota	0	0	0	0	2026-12-26 06:03:15.676738 UTC	Disabled
0x8e1d41cea7c0	43	43	2	kworker/0:1H	0	0	0	0	2026-12-26 06:03:15.801209 UTC	Disabled
0x8e1d41ce8000	44	44	2	kswapd0	0	0	0	0	2026-12-26 06:03:15.836232 UTC	Disabled
0x8e1d41cecf80	45	45	2	ecryptfs-kthrea	0	0	0	0	2026-12-26 06:03:15.875696 UTC	Disabled
0x8e1d41df4f80	46	46	2	kworker/R-kthro	0	0	0	0	2026-12-26 06:03:16.001847 UTC	Disabled
0x8e1d41df27c0	47	47	2	kworker/R-acpi_	0	0	0	0	2026-12-26 06:03:16.018338 UTC	Disabled
0x8e1d41df0000	48	48	2	scsi_eh_0	0	0	0	0	2026-12-26 06:03:16.115417 UTC	Disabled
0x8e1d41fb8000	49	49	2	kworker/R-scsi_	0	0	0	0	2026-12-26 06:03:16.115853 UTC	Disabled
0x8e1d41fbcf80	50	50	2	scsi_eh_1	0	0	0	0	2026-12-26 06:03:16.118368 UTC	Disabled
0x8e1d41fba7c0	51	51	2	kworker/R-scsi_	0	0	0	0	2026-12-26 06:03:16.118585 UTC	Disabled
0x8e1d41fe0000	52	52	2	kworker/u2:3	0	0	0	0	2026-12-26 06:03:16.120682 UTC	Disabled
0x8e1d41fe4f80	53	53	2	kworker/R-mld	0	0	0	0	2026-12-26 06:03:16.164358 UTC	Disabled
0x8e1d41fe27c0	54	54	2	kworker/R-ipv6_	0	0	0	0	2026-12-26 06:03:16.167662 UTC	Disabled
0x8e1d4252a7c0	56	56	2	kworker/u2:4	0	0	0	0	2026-12-26 06:03:16.179983 UTC	Disabled
0x8e1d4252cf80	62	62	2	kworker/R-kstrp	0	0	0	0	2026-12-26 06:03:16.186675 UTC	Disabled
0x8e1d42528000	64	64	2	kworker/u3:0	0	0	0	0	2026-12-26 06:03:16.284826 UTC	Disabled
0x8e1d42538000	77	77	2	kworker/R-charg	0	0	0	0	2026-12-26 06:03:16.331214 UTC	Disabled
0x8e1d4254a7c0	82	82	1	busybox	0	0	0	0	2026-12-26 06:03:16.907973 UTC	Disabled
`;
  const PSTREE = `Volatility 3 Framework 2.28.2

OFFSET (V)	PID	TID	PPID	COMM

0x8e1d413027c0	1	1	0	init
* 0x8e1d4254a7c0	82	82	1	busybox
0x8e1d41300000	2	2	0	kthreadd
* 0x8e1d41304f80	3	3	2	pool_workqueue_
* 0x8e1d41394f80	4	4	2	kworker/R-rcu_g
* 0x8e1d413927c0	5	5	2	kworker/R-rcu_p
* 0x8e1d41390000	6	6	2	kworker/R-slub_
* 0x8e1d4139cf80	7	7	2	kworker/R-netns
* 0x8e1d4139a7c0	8	8	2	kworker/0:0
* 0x8e1d41398000	9	9	2	kworker/0:0H
* 0x8e1d413a27c0	10	10	2	kworker/0:1
* 0x8e1d413a0000	11	11	2	kworker/u2:0
* 0x8e1d413a4f80	12	12	2	kworker/R-mm_pe
* 0x8e1d413acf80	13	13	2	rcu_tasks_kthre
* 0x8e1d413aa7c0	14	14	2	rcu_tasks_rude_
* 0x8e1d413a8000	15	15	2	rcu_tasks_trace
* 0x8e1d413b27c0	16	16	2	ksoftirqd/0
* 0x8e1d413b0000	17	17	2	rcu_preempt
* 0x8e1d413b4f80	18	18	2	migration/0
* 0x8e1d413c4f80	19	19	2	idle_inject/0
* 0x8e1d413c27c0	20	20	2	cpuhp/0
* 0x8e1d413c0000	21	21	2	kdevtmpfs
* 0x8e1d413d27c0	22	22	2	kworker/R-inet_
* 0x8e1d413d0000	23	23	2	kauditd
* 0x8e1d413d4f80	24	24	2	khungtaskd
* 0x8e1d41b427c0	25	25	2	oom_reaper
* 0x8e1d41b40000	26	26	2	kworker/u2:1
* 0x8e1d41b44f80	27	27	2	kworker/u2:2
* 0x8e1d41b6cf80	28	28	2	kworker/R-write
* 0x8e1d41b6a7c0	29	29	2	kcompactd0
* 0x8e1d41b68000	30	30	2	ksmd
* 0x8e1d41b727c0	31	31	2	kworker/R-kinte
* 0x8e1d41b70000	32	32	2	kworker/R-kbloc
* 0x8e1d41b74f80	33	33	2	kworker/R-blkcg
* 0x8e1d41baa7c0	34	34	2	irq/9-acpi
* 0x8e1d41ba8000	35	35	2	kworker/R-tpm_d
* 0x8e1d41bacf80	36	36	2	kworker/R-ata_s
* 0x8e1d41bb0000	37	37	2	kworker/R-md
* 0x8e1d41bb4f80	38	38	2	kworker/R-md_bi
* 0x8e1d41bb27c0	39	39	2	kworker/R-edac-
* 0x8e1d41c10000	40	40	2	kworker/R-devfr
* 0x8e1d41c14f80	41	41	2	watchdogd
* 0x8e1d41c127c0	42	42	2	kworker/R-quota
* 0x8e1d41cea7c0	43	43	2	kworker/0:1H
* 0x8e1d41ce8000	44	44	2	kswapd0
* 0x8e1d41cecf80	45	45	2	ecryptfs-kthrea
* 0x8e1d41df4f80	46	46	2	kworker/R-kthro
* 0x8e1d41df27c0	47	47	2	kworker/R-acpi_
* 0x8e1d41df0000	48	48	2	scsi_eh_0
* 0x8e1d41fb8000	49	49	2	kworker/R-scsi_
* 0x8e1d41fbcf80	50	50	2	scsi_eh_1
* 0x8e1d41fba7c0	51	51	2	kworker/R-scsi_
* 0x8e1d41fe0000	52	52	2	kworker/u2:3
* 0x8e1d41fe4f80	53	53	2	kworker/R-mld
* 0x8e1d41fe27c0	54	54	2	kworker/R-ipv6_
* 0x8e1d4252a7c0	56	56	2	kworker/u2:4
* 0x8e1d4252cf80	62	62	2	kworker/R-kstrp
* 0x8e1d42528000	64	64	2	kworker/u3:0
* 0x8e1d42538000	77	77	2	kworker/R-charg
`;
  function processRows(text) {
    return text.split('\n').map(line => line.split('\t')).filter(cols => cols.length >= 5 && /^\d+$/.test(cols[1])).map(cols => ({
      pid: cols[1], ppid: cols[3], comm: cols[4]
    }));
  }
  const PSLIST_ROWS = processRows(PSLIST);

  W.forenmemory = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Read the process list', a.about || 'Find each parent by PPID. The captured process rows are the evidence. The parent result stays closed until you check.');
    const out = h('p', { class: 'foren-result', role: 'status', text: 'Answer first. The parent result stays closed until you check.' });
    const capture = captureBox(PSLIST + '\nTree:\n' + PSTREE);
    capture.hidden = false;
    const pidA = field(root, 'Parent PID of PID 82, or none', '');
    const pidB = field(root, 'Parent PID of PID 1, or none', '');
    const dl = h('div', { class: 'foren-dl' });
    V.button(root, 'Check', () => {
      const a82 = pidA.value.trim().toLowerCase();
      const a1 = pidB.value.trim().toLowerCase();
      const idx82 = PSLIST_ROWS.findIndex(r => r.pid === '82');
      const prev = idx82 > 0 ? PSLIST_ROWS[idx82 - 1] : null;
      if (prev && a82 === prev.pid) {
        setResult(out, 'The previous row is not the parent. The parent is the PPID in the captured text.', 'bad');
        return;
      }
      const listed = pid => PSLIST_ROWS.some(r => r.pid === pid);
      function parentAnswer(pid, typed) {
        const row = PSLIST_ROWS.find(r => r.pid === pid);
        if (!row) return false;
        if (!listed(row.ppid)) return typed === 'none' || typed === 'no listed parent';
        return typed === row.ppid;
      }
      if (parentAnswer('82', a82) && parentAnswer('1', a1)) {
        setResult(out, 'The parent is the PPID in the captured text. A PPID that is not in the list, including 0, has no listed parent. Windows plugins are NOT RUN.', 'ok');
        return;
      }
      setResult(out, 'Use the PPID column. If that PPID is not a PID in the list, mark the process as having no listed parent.', 'bad');
    }, true);

    ['linux.pslist.txt', 'linux.pstree.txt'].forEach(name => {
      const item = h('div', { class: 'foren-dl-item' });
      item.append(
        h('span', { text: name }),
        h('button', { type: 'button', class: 'chip', 'data-dl': name, text: 'Download ' + name }),
        h('button', { type: 'button', class: 'chip', 'data-cp': name, text: 'Copy ' + name + ' as base64' })
      );
      dl.append(item);
    });
    async function loadFile(name) {
      const urls = ['forensics/' + name, './forensics/' + name];
      for (const url of urls) {
        try {
          const res = await fetch(url);
          if (res.ok) return new Uint8Array(await res.arrayBuffer());
        } catch (e) { void e; }
      }
      throw new Error('missing ' + name);
    }
    dl.addEventListener('click', async e => {
      const t = e.target.closest('button');
      if (!t) return;
      const name = t.getAttribute('data-dl') || t.getAttribute('data-cp');
      if (!name) return;
      let bytes;
      try { bytes = await loadFile(name); } catch (err) { toast('The file is not beside this page.'); return; }
      if (t.hasAttribute('data-cp')) {
        if (K && K.copyText) K.copyText(b64(bytes));
        toast('Copied. In Terminal: pbpaste | base64 -d > ' + name);
        return;
      }
      DL.then(function (dlcap) {
        if (!dlcap) {
          var a = document.createElement('a');
          a.href = URL.createObjectURL(new Blob([bytes]));
          a.download = name;
          document.body.appendChild(a); a.click();
          setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
          toast('If nothing downloaded, use Copy as base64 instead');
          return;
        }
        dlcap.save({ filename: name + '.zip', data: new Blob([zip(name, bytes)]) }).then(
          function () { toast('Saved. Open the zip to get ' + name); },
          function (err) { if (!err || err.code !== 'declined') toast('Download not available here: use Copy as base64 instead'); }
        );
      });
    });

    root.append(modelNote('Simplified model: captured linux.pslist and linux.pstree text. Not a live Volatility run. Windows plugins are NOT RUN. The memory image is not included.'), capture, out, h('p', { class: 'foren-model', text: 'Windows plugins: NOT RUN. No Windows process list is shown.' }), dl);
    return root;
  };

  W.forenreuse = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'Deleted, or reused', a.about || 'Mark each cluster, then say whether icat can still return the old bytes.');
    const out = resultBox();
    const state = ['deleted', 'deleted', 'free', 'free', 'live', 'live', 'free', 'free'];
    const row = h('div', { class: 'foren-clusters' });
    function draw() {
      row.replaceChildren(...state.map((kind, i) => {
        const btn = h('button', { type: 'button', class: 'foren-cluster ' + kind, 'aria-label': 'Cluster ' + i + ' ' + kind, text: i + ' ' + kind });
        btn.addEventListener('click', () => {
          state[i] = kind === 'free' ? 'deleted' : kind === 'deleted' ? 'reused' : kind === 'reused' ? 'live' : 'free';
          draw();
        });
        return btn;
      }));
    }
    const ask = field(root, 'Can icat still return the old bytes? yes or no', '');
    V.button(root, 'Check', () => {
      const deleted = state.map((k, i) => k === 'deleted' || k === 'reused' ? i : -1).filter(i => i >= 0);
      const reused = state.some(k => k === 'reused');
      const intact = deleted.length > 0 && !reused && deleted.every(i => state[i] === 'deleted');
      const said = ask.value.trim().toLowerCase();
      if (intact && said === 'yes') {
        setResult(out, 'Every cluster of the deleted file is still free. The deleted name still shows, and the old bytes are recoverable.', 'ok');
        return;
      }
      if (!intact && said === 'no') {
        setResult(out, 'A cluster was reused. The deleted name can still show, and the old bytes are not intact.', 'ok');
        return;
      }
      setResult(out, intact ? 'Every marked cluster of the deleted file is still free.' : 'A reused cluster means the old file is not intact. Seeing the deleted name is not recovery.', 'bad');
    }, true);
    root.append(modelNote('Simplified model: eight clusters. This is not the book image cluster map. The user files on the book image are resident.'), row, out);
    draw();
    return root;
  };

  W.forencase = function (args) {
    const a = args || {};
    const root = V.card(a.title || 'What happened before the deletion', a.about || 'Set the case zone, then mark the last modify before the deletion.');
    const out = resultBox();
    const capture = captureBox(MACTIME_UTC + '\nJournal:\n' + USNJLS);
    let zone = '';
    V.select(root, 'Case zone', [['', 'unset'], ['UTC', 'UTC'], ['America/New_York', 'America/New_York']], v => {
      zone = v;
      if (!zone) {
        capture.hidden = true;
        return;
      }
      capture.textContent = (zone === 'UTC' ? MACTIME_UTC : MACTIME_NY) + '\nJournal:\n' + USNJLS;
      reveal(capture);
    }, '');
    const marked = field(root, 'Last modify before the deletion', '');
    const when = field(root, 'Deletion time and its source', '');
    V.button(root, 'Check', () => {
      if (!zone) {
        setResult(out, 'The zone is unset. The lab refuses an order until the case zone is set.', 'bad');
        return;
      }
      reveal(capture);
      if (zone !== 'UTC') {
        setResult(out, 'Use the case zone named in the case note.', 'bad');
        return;
      }
      const event = marked.value.trim();
      const source = when.value.trim().toLowerCase();
      if (event === 'reuse.txt' || event === 'reuse') {
        setResult(out, 'That name is the later new file. It is not the last modify before the deletion.', 'bad');
        return;
      }
      const journal = source.indexOf('journal') >= 0 && source.indexOf('05:49:09') >= 0;
      if (event === 'note.txt' && journal) {
        setResult(out, 'The last modify before the deletion is the deleted note. The deletion time is the change-journal record at 2026-12-26 05:49:09 UTC.', 'ok');
        return;
      }
      setResult(out, 'Name the last modify before the deletion, and take the deletion time from the journal record.', 'bad');
    }, true);

    const dl = h('div', { class: 'foren-dl' });
    Object.keys(HASHES).forEach(name => {
      const item = h('div', { class: 'foren-dl-item' });
      const down = h('button', { type: 'button', class: 'chip', 'data-dl': name, text: 'Download ' + name });
      const copy = h('button', { type: 'button', class: 'chip', 'data-cp': name, text: 'Copy ' + name + ' as base64' });
      item.append(h('span', { text: name }), down, copy);
      dl.append(item);
    });
    async function loadFile(name) {
      const urls = ['forensics/' + name, './forensics/' + name];
      for (const url of urls) {
        try {
          const res = await fetch(url);
          if (res.ok) return new Uint8Array(await res.arrayBuffer());
        } catch (e) { void e; }
      }
      throw new Error('missing ' + name);
    }
    dl.addEventListener('click', async e => {
      const t = e.target.closest('button');
      if (!t) return;
      const name = t.getAttribute('data-dl') || t.getAttribute('data-cp');
      if (!name) return;
      let bytes;
      try { bytes = await loadFile(name); } catch (err) { toast('The file is not beside this page.'); return; }
      if (t.hasAttribute('data-cp')) {
        if (K && K.copyText) K.copyText(b64(bytes));
        toast('Copied. In Terminal: pbpaste | base64 -d > ' + name);
        return;
      }
      DL.then(function (dlcap) {
        if (!dlcap) {
          var a = document.createElement('a');
          a.href = URL.createObjectURL(new Blob([bytes]));
          a.download = name;
          document.body.appendChild(a); a.click();
          setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
          toast('If nothing downloaded, use Copy as base64 instead');
          return;
        }
        dlcap.save({ filename: name + '.zip', data: new Blob([zip(name, bytes)]) }).then(
          function () { toast('Saved. Open the zip to get ' + name); },
          function (err) { if (!err || err.code !== 'declined') toast('Download not available here: use Copy as base64 instead'); }
        );
      });
    });

    root.append(modelNote('Simplified model: five events from the book image timeline and the change journal. The memory image is not included.'), capture, out, h('h5', { text: 'Project files' }), dl);
    return root;
  };
})();
