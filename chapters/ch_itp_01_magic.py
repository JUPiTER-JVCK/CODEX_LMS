from lib import *
from itp import *

# Field Projects P01. Chapter file 43p-4-itp-01-magic.gm. Files: labs/itp/p01-usb (tools/make_itp_samples.py).
# Labs: itpkit, itpmagic, itphilbert, itpcrc, itpdsstore (src/ws-9-itp-a.js). Facts: docs/itp-facts.md (#HEX panel).

PJ = 'p01-usb'
HOL, SCAN, DS = meta(PJ, 'holiday.png'), meta(PJ, 'scan.png'), meta(PJ, '.DS_Store')
GONE = ', '.join('`' + g + '`' for g in DS['gone'])

blocks = [
    P('''[Web Studio: Extract, Site Explorer and Host Lookup](#httpclient-explore) ended by asking a service, a site and a name. A file cannot be asked. A colleague hands you a USB stick from a drawer in a shared office: “It’s probably nothing, but nobody knows whose it is. Can you tell me what’s on it?” You have made an image of it already, and copied its files into a folder.
    The names look ordinary: a photo, an invoice, some notes, a backup. This project is about the gap between what files **say** they are and what they **are**, and about the things a folder remembers after files are gone. The lab folder and the report form are the ones from [Field Projects: How They Work](#itp-intro/setup).'''),
    about('#HEX → Structure, Map, Files, Find and the Inspector', 'Overwrite mode and saving with a `.bak` copy', 'the Bytes panel’s Hashes & Checksums tool'),
    danger('**Work on copies.** Never open, repair or save a file from the original medium: copy it first, record the SHA-256 of the original, and work on the copy. Opening a file can change it (a timestamp, a recovered journal), and a repair always does.',
           'Do not run anything from a stick of unknown origin, and do not plug unknown hardware into a computer you care about: a “USB stick” can be a keyboard. In this project the stick is already a folder of files made for the book.'),

    kit(PJ, 'Eleven files, as they were copied from the stick. Unzip them into <code>~/lab/itp/</code>, then record their hashes before you open anything.'),
    toolbox([
        ['See what a file really is', '#HEX → Structure (27 formats); the format name in the panel’s header', '`file`, `xxd -l 32`'],
        ['Find a file hidden inside another', '#HEX → Files (19 carvers, 16 kinds and 15 format IDs)', '`binwalk`, `unzip -l`'],
        ['See the shape of a whole file', '#HEX → Map: Hilbert curve, Byte kinds or Entropy', '`ent`, a plot'],
        ['Read a number at an offset', 'the Inspector (uint8 … float64, Unix time, FILETIME), endianness picker', '`xxd -s 0x10 -l 8`'],
        ['Check a PNG chunk', 'Structure shows “CRC ok” or “CRC wrong” per chunk', '`pngcheck`'],
        ['Repair one byte', 'Overwrite mode; the save keeps the old file as `<name>.bak`', '`printf … | dd conv=notrunc`'],
        ['Fingerprint a file', 'Bytes → Hashes & Checksums; Hash the selection', '`shasum -a 256`'],
    ]),

    H2('File signatures: names lie, bytes rarely do', 'magic'),
    P('''An extension is part of the **name**, and anyone can rename a file. What a program actually needs is in the first bytes: almost every format starts with a fixed **signature** (a “magic number”) so a reader can check it has the right kind of file before it tries to parse it. [File Formats](#formats/magic) is the home of that idea; here it is the eleven files of the stick.
    PNG starts `89 50 4E 47 0D 0A 1A 0A`, PDF starts `%PDF-`, ZIP starts `PK` and two more bytes, SQLite starts with the sixteen bytes `SQLite format 3` and a zero. `file` and #HEX → Structure both read these, and both ignore the name.'''),
    WIDGET('itpmagic', project=PJ, names=['invoice.jpg', 'notes.txt', 'backup.tar', 'contacts.db.bak', 'voice-memo.m4a', 'IMG_0412', 'README', 'holiday.png', 'scan.png', 'vault.bin', '.DS_Store']),
    P('''Five names disagree with the bytes, and `vault.bin` already carries a matching extension. Notice the **near misses** too: `voice-memo.m4a` is a WAV, and a WebP starts with the same four bytes, `RIFF`. A signature can share a prefix with another; read all of it.'''),
    CALLOUT('gotcha', 'A signature is evidence, not proof',
            'It says what a reader will *try* to do with the file, nothing about whether the rest is well formed or harmless. A PDF with the right first bytes can still carry JavaScript (#HEX → Structure lists “N things worth a look” for a PDF, such as **Runs JavaScript** or **Acts when it is opened**). And a missing signature does not mean “safe”: plain text has none.'),
    P('''`backup.tar` is a gzip stream, not a tar. Gzip’s header can keep the file’s original name and time, so it tells you more than its own name does: `gzip -lN backup.tar` shows it was `accounts.csv`. `README` is text, but UTF-16 with a byte-order mark (`FF FE`), so `cat` shows letters separated by gaps; `iconv -f UTF-16 -t UTF-8 README` reads it.'''),

    H2('Polyglots: one file inside another', 'polyglot'),
    P('''`holiday.png` opens as a picture, and it is one. But a PNG ends at its `IEND` chunk, and this file goes on: its image ends at byte ''' + str(HOL['png_end']) + ''' and a ZIP archive starts at byte ''' + str(HOL['zip_at']) + '''. Image viewers stop at `IEND`; ZIP readers start from the **end** of the file, where the central directory is, and do not care what comes first. [File Formats](#formats/polyglots) already showed one file that is a PNG, a PDF and a ZIP at once.
    So the same file is a valid PNG and a valid ZIP: a **polyglot**. It is an old way to slip files past a filter that only looks at the start.'''),
    SH('unzip -l holiday.png'),
    P('''#HEX → Files finds it the other way, by scanning for signatures anywhere in the file, and reports a find that starts after the end of the first one. Note the offsets in your notes: “ZIP at ''' + str(HOL['zip_at']) + ''', two entries under `keys/`”. Then extract to a separate folder and read what is there.'''),
    P("The scanner has 19 patterns for 16 kinds of content. For evidence that has to convince others, #HEX offers a second step: **Evidence…** packs a file into a folder that ends in `.iterminal-evidence`. It holds a read-only copy, the SHA-256 and the file’s own data, and a history in which every entry contains the hash of the one before. Make it from your working copy and leave the original alone. [P11](#itp-site) uses it."),

    H2('Entropy and Hilbert maps: a file as a picture', 'map'),
    P('''Some files have no signature at all. `vault.bin` is ''' + '{:,}'.format(meta(PJ, 'vault.bin')['size']) + ''' bytes of something. Is it text? An image? Encrypted? **Entropy** answers part of that: how evenly the 256 byte values are used, from 0 bits per byte (one value repeated) to 8 (every value equally likely). [Codes](#codes/entropy) is the home of the measure; here it is used on a file.
    Text sits around 4 to 5, machine code around 5 to 6.5, compressed or encrypted data close to 8. Drawing the file along a **Hilbert curve** keeps neighbouring bytes as neighbouring pixels, so a header, a table of zeros or a compressed block each show as a patch you can see.'''),
    WIDGET('itphilbert', project=PJ, names=['vault.bin', 'IMG_0412', 'contacts.db.bak', 'holiday.png', 'README', 'voice-memo.m4a']),
    P('''`vault.bin` is uniform noise from the first byte to the last: no header, no structure. That is what encrypted data (or random data) looks like. You cannot read it, and you should say so plainly: “16 KiB, entropy close to 8, no signature; consistent with encrypted data; not examined further.” Compare `holiday.png`: compressed pixels (high), then a short stretch with lower entropy where the ZIP’s headers and names are.'''),

    H2('Repairing a PNG from its CRC: damaged, not dead', 'crc'),
    P('''`scan.png` will not open, and `file` says it is “64 x 0”. A PNG is a list of **chunks**: length, type, data, then a CRC-32 of the type and data. [File Formats](#formats/chunks) walks that layout. The first chunk, `IHDR`, holds the width and height. Someone (or something) changed one byte of the height to zero after the CRC was written, so the stored CRC still describes the **original** bytes.
    That is a gift. Try each of the 256 values for the changed byte, and exactly one makes the CRC match again.'''),
    WIDGET('itpcrc', project=PJ, file='scan.png', offset=SCAN['bad_offset']),
    P('''In iTERMiNAL: open the copy in #HEX, see `IHDR` marked **CRC wrong** in Structure, select the height field and read it in the Inspector (big-endian, as PNG is). Switch to **Overwrite** mode, type the value at offset `0x''' + '{:02X}'.format(SCAN['bad_offset']) + '''`, and save. The save writes to a temporary file first and replaces the original only if it succeeded; with **Keep the old file as .bak when saving** on (the default), the file you overwrote stays beside it as `scan.png.bak`, the full name plus `.bak`.'''),
    CALLOUT('warn', 'A repair is a change to evidence',
            'Repair a copy, never the original, and record in your notes: the offset, the old value, the new value, and the hashes before and after. If the repaired file matters to anyone else, they need to know exactly what you changed and why you believe it was the original value (here: the only value that matches the CRC).'),

    H2('`.DS_Store`: what the folder remembers', 'dsstore'),
    P('''macOS Finder writes a hidden `.DS_Store` into each folder it shows, to remember icon positions, the view and sometimes sizes. It is keyed by **file name**, and it is only tidied when Finder itself sees a change. Delete files on another computer, or from the command line, and their names can stay.'''),
    WIDGET('itpdsstore', project=PJ),
    P('''This one remembers ''' + str(len(DS['gone'])) + ''' names that are not on the stick: ''' + GONE + '''. That is a **lead**: someone kept files with those names in this folder, and they are gone. It does not tell you when, who deleted them, or what was in them. Write it exactly that carefully. (#HEX → Structure parses `.DS_Store` too; `python3 -m pip install ds_store` gives a reader for the command line.)'''),

    H2('Practice', 'practice'),
    PROJECT('itp-magic-pr', 'What is really on this USB stick?', 'intermediate', 90, ['file signatures', 'polyglots', 'entropy', 'CRC repair', 'metadata', 'reporting'],
            H3('1. Question and scope'),
            P('''Set up the lab folder as in [Set up the lab folder](#itp-intro/setup), and copy the form from [The report](#itp-intro/report). In `report.md`: the question (“What is on the stick, and is anything on it a concern?”) and the scope (“the eleven files in `p01-usb`; nothing is run; repairs on copies only”).'''),
            H3('2. Collect'),
            P('''Record the hashes of what you received (`shasum -a 256 * .DS_Store > ../p01-received.sha256`), then make a working copy: `cp -R ~/lab/itp/p01-usb ~/lab/itp/p01-work`. From now on, open only files in `p01-work`.'''),
            H3('3. Identify every file'),
            P('''For each file, write a row: name, what the name claims, what the bytes say (from #HEX → Structure or `file`), size. Use `xxd -l 16` on any you are unsure of, and read the first bytes yourself. You should have five whose name and bytes disagree, and three that have no extension.'''),
            H3('4. Look inside the containers'),
            P('''List what is inside `notes.txt` (a ZIP), `backup.tar` (gzip) and `contacts.db.bak` (`sqlite3 contacts.db.bak .tables` then `select * from contacts;`). Carve the archive from `holiday.png` with #HEX → Files, or with `unzip -d carved holiday.png`. Note what each contains in one line each.'''),
            H3('5. Map the unknown'),
            P('''Open `vault.bin` in #HEX → Map, Entropy colouring, and compare it with two files you understand. Write your conclusion and the evidence for it in one sentence.'''),
            H3('6. Repair the scan'),
            P('''Find the byte that breaks `scan.png`, find the value that matches the CRC, and repair the copy. Check: `file scan.png` now gives a height, and the picture opens. Record the old and new value and both hashes.'''),
            H3('7. Read the folder’s memory'),
            P('''List the names in `.DS_Store` that are not in the folder. Decide what you can and cannot say about them.'''),
            H3('8. Report'),
            P('''Fill in `report.md`. The answer should fit in three sentences: what is on the stick, which items deserve attention (the hidden archive with “keys”, the deleted names), and what you could not read (`vault.bin`). Order the findings by what the owner should deal with first.''')),

    EX('itp-magic-ex1', 'Signatures from the shell', 'terminal',
       'Without `file`, print the first eight bytes of every file in the folder as hex, one line each, with the name.',
       'for f in * .DS_Store; do printf "%-18s " "$f"; xxd -p -l 8 "$f"; done',
       hints=['`xxd -p` prints plain hex without offsets.', '`-l 8` stops after eight bytes.'],
       why='Reading the bytes yourself is the habit. `file` is a very good guesser, and it is still a guesser.'),
    EX('itp-magic-ex2', 'Where does the PNG end?', 'terminal',
       'Find the offset just after the `IEND` chunk of `holiday.png` from the shell. (`IEND` is followed by its 4-byte CRC.)',
       "grep -obUa 'IEND' holiday.png   # prints OFFSET:IEND; the PNG ends at the printed offset plus 8\n# or: python3 -c \"d=open('holiday.png','rb').read(); print(d.index(b'IEND')+8)\"",
       hints=['The chunk is length (4), type (4), data (0 for IEND), CRC (4). The type is where grep finds it.'],
       why='The answer, ' + str(HOL['png_end']) + ', is where the ZIP starts. Two tools agreeing on an offset is good evidence.'),

    CHECK('itp-magic-check', 'Check your understanding',
          Q('`invoice.jpg` starts with `25 50 44 46 2D`. What should you open it with?',
            [('An image viewer, since it is a .jpg', False), ('A PDF reader, on a copy', True), ('A text editor, since those bytes are printable', False), ('Nothing: a wrong extension means it is malware', False)],
            '`%PDF-` is the PDF signature. A wrong extension is suspicious but not proof of anything; open it with the right reader, on a copy, and look at what Structure says about its contents.'),
          Q('Why does `unzip` find an archive inside `holiday.png` when an image viewer shows only a picture?',
            [('The ZIP is hidden in the PNG’s pixels', False), ('PNG readers stop at IEND, and ZIP readers start from the end of the file', True), ('unzip ignores errors', False), ('The PNG is damaged', False)],
            'Each reader looks where its format says to. Data after IEND is invisible to an image viewer, and ZIP’s central directory is found from the end.'),
          Q('`vault.bin` has an entropy of almost exactly 8 bits per byte and no signature. What can you say?',
            [('It is encrypted', False), ('It is consistent with encrypted or random data; its content cannot be read', True), ('It is compressed with gzip', False), ('It is empty', False)],
            'High entropy is what encrypted, random and some compressed data look like. Compressed formats have signatures and headers; this has none. Say what the evidence supports, and no more.'),
          Q('After the repair, which file holds the bytes as you found them?',
            [('scan.bak', False), ('scan.png.bak, if Keep the old file as .bak was on', True), ('There is no way to get them back', False), ('The Trash', False)],
            'The backup is the full name plus .bak. It is made while that setting is on, which is the default. Your own working copy and the original stick are the better safety net.'),
          Q('The .DS_Store lists `tax-2025.zip`, which is not in the folder. Which sentence belongs in your report?',
            [('The owner deleted tax-2025.zip to hide it', False), ('Finder once showed a file called tax-2025.zip in this folder; it is no longer there', True), ('tax-2025.zip contained tax records', False), ('Nothing: .DS_Store is not evidence', False)],
            'That is exactly what the record shows. Who deleted it, when and why, and what it held, are all beyond it.')),

    H2('See it for real: the same work from the command line', 'real'),
    P('The toolbox at the start of this project names what each of these commands is for. Run them on the working copy.'),
    SH('file -k *'),
    SH('xxd -l 32 invoice.jpg'),
    SH('gzip -lN backup.tar && gzip -dc backup.tar | head'),
    SH('sqlite3 -readonly contacts.db.bak .schema'),
    SH('unzip -l holiday.png'),
    SH("python3 -c \"import zlib,struct;d=open('scan.png','rb').read();print(hex(struct.unpack('>I',d[29:33])[0]),hex(zlib.crc32(d[12:29])))\""),
    SH('iconv -f UTF-16 -t UTF-8 README'),

    H2('Key terms and what comes next', 'next'),
    P('''Next: [P02: Why does this HTTPS connection fail?](#itp-cert) reads another kind of file with structure, a certificate, and asks why a client refuses it. For the formats themselves, [File Formats](#formats) already went deeper into PNG, ZIP and the rest.'''),
]

terms = [
    ('carving', 'finding and extracting files by their signatures inside a larger file or disk image, ignoring file names'),
    ('Hilbert curve', 'a path through a square that keeps points close along the path close in the square; used to draw a file as a picture'),
    ('CRC-32', 'a 32-bit checksum that detects accidental changes; PNG and ZIP store one per chunk or entry'),
    ('byte-order mark', 'U+FEFF at the start of a text file, showing its encoding and byte order (FF FE for UTF-16 little-endian)'),
    ('.DS_Store', 'a hidden file Finder keeps in each folder it has shown, holding view settings and per-file records by name'),
]

CHAPTER = chapter('itp-magic', 'P01: What Is Really on This USB Stick?',
                  'Identify files by their bytes, not their names; find a file hidden inside another; read a file’s shape as a picture; repair a damaged PNG from its own CRC; and read the names a folder remembers after the files are gone',
                  'httpclient-explore', 90,
                  ['Identify a file from its signature and say when the name and the bytes disagree',
                   'Find and extract an archive appended to an image, and explain why both readers accept the file',
                   'Use entropy and a Hilbert map to tell text, structure, compressed and encrypted data apart',
                   'Locate a damaged byte from a PNG chunk’s CRC, repair a copy, and record the change',
                   'Read a .DS_Store and state carefully what its records do and do not show'],
                  blocks, terms, level='intermediate', part='proj', file='43p-4-itp-01-magic.gm', section=SECTION,
                  needs=['formats', 'codes', 'itp-intro'],
                  summary=[
                      'A file name is a claim. The first bytes are the signature a reader uses. Five names on this stick disagree with the bytes.',
                      'A PNG can hide a ZIP after `IEND`, because each reader starts where its format says to. That file is a polyglot.',
                      'Entropy and a Hilbert map show whether a file looks like text, structure, compressed data or noise. High entropy is consistent with encrypted data; it is not proof.',
                      'A damaged PNG whose CRC still describes the original byte can be repaired on a copy. Record the offset, the old value, the new value and both hashes.',
                      '`.DS_Store` can remember names of files that are gone. Write only what the record shows. Next, P02 reads a certificate.',
                  ])
