from lib import *
import corkami

# Foundations, after How Computers Work. What is inside a file: numbers, character sets, signatures, chunks, and why one file
# can be several kinds at once. Built on Ange Albertini's corkami work (formats, pocs, pics): the sample files are his
# smallest valid files (data/corkami/mini), and the diagrams redraw ideas from his posters for this book.

PNG_B64 = corkami.b64('mini/png.png')
POLY = corkami.polyglot()

blocks = [
    P('''[How Computers Work](#computers) showed that a file is a numbered row of bytes and that `xxd` lets you read them. This chapter asks the next question: **how does a program know what those bytes mean?** A JPEG, a PDF, a ZIP and an app are all just bytes. What makes each one *that kind* of file
    is a **format**, an agreement about which byte means what, and a reader that follows it. You will see the agreements up close: a picture written as a list of numbers, the same byte meaning six different characters, the "magic" bytes that announce a type, the chunks that most formats are built from, and the
    real, smallest-possible files of a dozen formats, byte by byte. Then you will break the rule that a file has one type, with a single file that is a PNG, a PDF and a ZIP at once.'''),
    P('''Why it matters beyond curiosity: almost every security check that looks at an uploaded file, an email attachment or a download is a **file-format parser** making a decision, and almost every forensic tool is one too. Knowing how parsers read is what lets you see where two of them disagree. Much of this chapter draws on the
    work of **Ange Albertini** ([corkami](https://github.com/corkami)), who has spent years drawing file formats as posters and building files that bend them. The tiny sample files are his; the diagrams are redrawn here.'''),

    H2('An image is a list of numbers', 'numbers'),
    P('''Start with the simplest format there is. A **PPM** (Portable PixMap, 1988) file is plain text: the letters `P3`, the width and height, the largest value a colour can have, then three numbers per pixel, red, green and blue, left to right and top to bottom. There is no compression and nothing hidden, so it shows the idea under every image format:
    **an image is a grid of numbers, and the format says how to lay them out.** Edit the numbers below and watch the picture change.'''),
    WIDGET('ppmlab'),
    P('''The panel under the picture shows the same image in the binary variant, `P6`: the header stays text, but each number becomes one byte, so the file shrinks by about three quarters. Every real image format adds two things on top of this: **structure** (a header that says how big the grid is and how the numbers are stored) and usually **compression**.
    Keep the grid in mind. When a PNG or a JPEG looks complicated, it is still delivering this grid in the end.'''),
    TERM('''
    $ printf 'P3\\n2 1\\n255\\n255 0 0  0 0 255\\n' > two.ppm     # one red pixel, one blue
    $ file two.ppm
    two.ppm: Netpbm image data, size = 2 x 1, pixmap, ASCII text
    '''),

    H2('Text is a choice of character set', 'charsets'),
    P('''Text is numbers too, but *which* character a number means depends on a table, the **character set** (or encoding). [How Computers Work](#computers) introduced ASCII and UTF-8. ASCII only defines 128 values, so for decades every system filled the other 128 values of a byte in its own way, and IBM's mainframes
    never used ASCII at all. The same byte, `0xE9`, is `é` on Windows, `Θ` on an original IBM PC and `È` on a classic Mac. Pick a character set and click a byte:'''),
    WIDGET('charsets', **corkami.charsets()),
    P('''Two things to take away. First, **a text file does not say which character set it uses**; the reader guesses, or is told by a header such as `Content-Type: text/html; charset=utf-8`. When the guess is wrong you get **mojibake**: `café` saved as UTF-8 and read as Windows-1252 becomes `cafÃ©`, because `é` is two bytes in UTF-8 and each byte is
    read as one character. Second, **UTF-8 won** precisely because its first 128 values *are* ASCII, so old files and protocols keep working, and every other character gets a multi-byte sequence that can never be mistaken for ASCII.'''),
    TABLE(['Character set', 'Where you still meet it', 'Byte 0x41', 'Byte 0xE9'], [
        ['ASCII (7-bit)', 'protocols: HTTP headers, SMTP, DNS names', '`A`', 'not defined'],
        ['IBM PC code page 437', 'the BIOS, DOS programs, old ZIP file names, box-drawing art', '`A`', '`Θ`'],
        ['ISO 8859-1 (Latin-1)', 'old Unix files, the first 256 code points of Unicode', '`A`', '`é`'],
        ['Windows-1252', 'old Windows documents; browsers read "ISO-8859-1" pages as this', '`A`', '`é`'],
        ['Mac OS Roman', 'files from classic Mac OS', '`A`', '`È`'],
        ['EBCDIC (code page 037)', 'IBM mainframes: banking, airlines, payroll', 'not a letter (`0x41` is a no-break space)', '`Z`'],
        ['UTF-8', 'everything new: the web, macOS, Linux, JSON, Python source', '`A`', 'the first byte of a 3-byte character'],
    ], 'One byte, seven readings'),
    TERM('''
    $ printf 'caf\\xc3\\xa9\\n' > menu.txt                 # "café" in UTF-8
    $ iconv -f WINDOWS-1252 -t UTF-8 menu.txt               # read with the wrong table
    cafÃ©
    $ printf 'caf\\xe9\\n' | iconv -f MACINTOSH -t UTF-8     # the same byte on a classic Mac
    cafÈ
    '''),

    H2('Magic: how a reader knows the type', 'magic'),
    P('''A file name ends in `.png` because a person or a program chose that name. Nothing stops it being wrong. So readers look at the **bytes**: most formats begin with a fixed **signature**, also called a **magic number**, that is unlikely to appear by chance. `file`, the Finder's Quick Look, browsers, antivirus engines and upload filters all decide
    the type of a file mainly by its first few bytes.'''),
    ASCII('''
      ⟪r:89⟫ ⟪r:50 4E 47⟫ ⟪r:0D 0A⟫ ⟪r:1A⟫ ⟪r:0A⟫        the 8-byte PNG signature, and why each byte is there
      │  └──┬───┘ └─┬─┘ │  │
      │     │       │   │  └─ ⟪c:LF⟫: a Unix line end; a tool that converts line endings breaks it, detectably
      │     │       │   └──── ⟪c:Ctrl-Z⟫: stops the MS-DOS `type` command from printing the binary that follows
      │     │       └──────── ⟪c:CR LF⟫: a Windows line end, for the same reason as LF
      │     └──────────────── ⟪c:"PNG"⟫: readable in any hex dump
      └────────────────────── ⟪c:0x89⟫: not ASCII, so a 7-bit channel that strips the top bit breaks it
    '''),
    P('''The PNG signature is a small masterpiece: every byte detects a different way the file could have been damaged in transit. Most signatures are plainer, but they share the idea. Some sit at offset 0, some do not: `tar` puts `ustar` at offset 257, an ISO disc image puts `CD001` at 32 769, and a PDF only needs `%PDF-` somewhere in its first kilobyte.
    A ZIP's real signature is at the *end* of the file. Hold on to that; it is what makes polyglots possible.'''),
    TABLE(['Format', 'Signature (hex)', 'As text', 'Where'], [
        ['PNG', '`89 50 4E 47 0D 0A 1A 0A`', '`.PNG....`', 'offset 0'],
        ['JPEG', '`FF D8 FF`', '', 'offset 0'],
        ['GIF', '`47 49 46 38 39 61`', '`GIF89a` (or `GIF87a`)', 'offset 0'],
        ['PDF', '`25 50 44 46 2D`', '`%PDF-`', 'anywhere in the first 1024 bytes'],
        ['ZIP (and DOCX, XLSX, JAR, APK, EPUB)', '`50 4B 05 06` (end record)', '`PK..`', 'near the **end**; `50 4B 03 04` at the start is usual but optional'],
        ['gzip', '`1F 8B`', '', 'offset 0'],
        ['ELF (Linux programs)', '`7F 45 4C 46`', '`.ELF`', 'offset 0'],
        ['Mach-O (macOS programs)', '`CF FA ED FE` (64-bit)', '', 'offset 0'],
        ['Windows .exe and .dll', '`4D 5A`', '`MZ` (Mark Zbikowski, who designed it)', 'offset 0, then `PE\\0\\0` where the header points'],
        ['WebAssembly', '`00 61 73 6D`', '`.asm`', 'offset 0'],
        ['pcap capture', '`D4 C3 B2 A1`', '', 'offset 0 (the bytes say which byte order the capture used)'],
        ['SQLite database', '`53 51 4C 69 74 65 20 66 6F 72 6D 61 74 20 33 00`', '`SQLite format 3.`', 'offset 0'],
        ['tar', '`75 73 74 61 72`', '`ustar`', 'offset 257'],
    ], 'Common signatures'),
    WIDGET('magicid', samples=corkami.samples()),
    P('''The widget opens on a **polymock**, a single buffer that carries a dozen signatures, each at the offset its format expects (an idea from corkami). `file` reports the first rule that matches and stops; a **carver** such as `binwalk` or `foremost`, built to recover files from disk images, reports every signature anywhere. Neither is
    "right": they answer different questions. Try a file of your own too; nothing leaves the page.'''),
    CALLOUT('warn', 'The extension is a hint, the bytes are the truth, and the reader decides',
            '''Three different things are easy to confuse: the **name** (`photo.jpg`, chosen by whoever saved it), the **signature** (what the first bytes claim), and what the **reader** actually does with the bytes. An upload filter that checks the extension, a virus scanner that checks the signature and a browser that renders the content
            can each reach a different answer about the same file. Attacks live in those gaps; see [Hacking Web Apps](#hack-web) for file uploads.'''),

    H2('Structure: headers, chunks and length fields', 'chunks'),
    P('''After the signature, almost every binary format is built from one idea: **type, length, value** (TLV). Each piece of the file says what it is and how long it is, followed by that many bytes of content. A reader that meets a type it does not know can simply jump over it, which is how formats grow new features without breaking old readers.
    PNG calls the pieces **chunks**:'''),
    ASCII('''
      ┌──────────────┬──────────────┬─────────────────────────────┬──────────────┐
      │ ⟪b:length⟫       │ ⟪m:type⟫         │ ⟪g:data⟫                        │ ⟪y:CRC-32⟫       │
      │ 4 bytes, big │ 4 letters,   │ "length" bytes              │ 4 bytes over │
      │ endian       │ e.g. IHDR    │                             │ type + data  │
      └──────────────┴──────────────┴─────────────────────────────┴──────────────┘

      signature │ IHDR (size, colour) │ PLTE? │ tEXt? │ IDAT … IDAT (compressed pixels) │ IEND
                └─ ⟪d:critical chunks are UPPERCASE; ancillary ones start lowercase and may be skipped⟫
    '''),
    P('''The case of each letter of a chunk type is a flag (bit 5, the one that separates `A` from `a`). A lowercase **first** letter means **ancillary**: "if you do not understand me, skip me", which is exactly what a reader does with `tEXt` (a comment) or a chunk it has never seen. That rule lets you hide anything inside a valid PNG, and you will use it below.
    A lowercase second letter means private, the third is reserved and must be uppercase, and a lowercase fourth means "safe to copy when editing".'''),
    P('''Other formats use the same pattern with different spellings:'''),
    TABLE(['Format', 'Pieces', 'Type', 'Length', 'Skippable piece'], [
        ['PNG', 'chunks', '4 ASCII letters', '4 bytes, big-endian, before the type', 'any chunk with a lowercase first letter'],
        ['JPEG', 'segments', '`FF` + one marker byte (`FFE0` APP0, `FFDB` tables, `FFDA` start of scan)', '2 bytes, big-endian, counting themselves', '`FFFE` comment, up to 65 533 bytes'],
        ['GIF', 'blocks', '`21` extension, `2C` image, `3B` end', 'sub-blocks of at most 255 bytes, each with a 1-byte length', 'comment and application extensions'],
        ['RIFF (WAV, AVI, WebP)', 'chunks', '4 ASCII letters, *before* the length', '4 bytes, little-endian', 'any chunk the reader does not know'],
        ['MP4, MOV, HEIC', 'boxes (atoms)', '4 ASCII letters, after the length', '4 bytes, big-endian, counting the header', '`free` and `skip` boxes'],
        ['WebAssembly', 'sections', '1 byte id', 'a variable-length LEB128 number', 'custom sections (id 0)'],
        ['TLS, DNS, many protocols', 'records, extensions', '1 or 2 bytes', '1 to 3 bytes', 'unknown extensions are ignored'],
    ], 'Type-length-value everywhere'),
    P('''JPEG has one twist worth knowing: after the "start of scan" marker the compressed image data has **no length**; it runs until the next marker. To stop a data byte `FF` looking like a marker, the encoder writes it as `FF 00`. Formats that mix "length-prefixed" and "scan until a terminator" are where parsers most often disagree.'''),

    H2('Real files, byte by byte', 'anatomy'),
    P('''Here are twelve real files, each the smallest valid one of its kind (from corkami's [`pocs/mini`](https://github.com/corkami/pocs/tree/master/mini)): a 13 × 7 PNG of 84 bytes, a 117-byte ZIP, a 482-byte PDF, a WebAssembly module of 78 bytes, and programs for Linux, macOS and Windows of 112, 192 and 352 bytes.
    Every byte is coloured by its role (signature, length, type, data, checksum, pointer, machine code). Click a byte or a table row to read it, and look at what each file shows when it is read.'''),
    WIDGET('fmtanat', samples=corkami.samples()),
    P('''Things to look for as you click through:'''),
    UL('**PNG**: signature, then three chunks (`IHDR`, `IDAT`, `IEND`), each with its length before it and its CRC after it. `IEND` has length 0 and the same CRC in every PNG ever made.',
       '**GIF and BMP**: numbers are **little-endian** (`19 00` is 25), unlike PNG\'s big-endian lengths. A BMP stores its rows **bottom-up**, padded to a multiple of four bytes.',
       '**JPEG**: a chain of `FF xx` markers, each with a two-byte length, until `FF DA`; then the scan data runs to `FF D9`.',
       '**ZIP**: the same file name appears twice, in the local header at the start and in the central directory near the end. The end record points back at the directory, and the directory points back at each local header.',
       '**PDF**: plain text, mostly. The `xref` table near the end lists the byte offset of every object, and `startxref` gives the offset of the table.',
       '**pcap**: a 24-byte header (the magic number also gives the byte order), then each packet with a 16-byte record header: time, captured length, original length. This is what [Wireshark](#wireshark) reads.'),

    H2('Reading from the start, reading from the end', 'direction'),
    P('''Most readers start at offset 0. Two of the most important formats do not. A **ZIP** reader starts at the **end**: it scans backwards for the 22-byte **end of central directory** record (`PK 05 06`), which says where the central directory is; the directory lists every file and where its data starts. A **PDF** reader also starts at the end, at `startxref`,
    which gives the offset of the cross-reference table, which gives the offset of every object.'''),
    ASCII('''
      ⟪b:ZIP⟫: read from the end
      ┌──────────────┬────────┬──────────────┬────────┬────────────────────┬──────────────┐
      │ local header │  data  │ local header │  data  │ central directory  │ end record   │
      │ PK 03 04     │        │ PK 03 04     │        │ PK 01 02, PK 01 02 │ PK 05 06     │
      └──────────────┴────────┴──────────────┴────────┴────────────────────┴──────────────┘
        read order: ⟪g:①⟫ scan backwards for the end record → ⟪g:②⟫ the central directory it points to
                    → ⟪g:③⟫ each entry's local header and data, at the offsets the directory gives

      ⟪b:PDF⟫: also read from the end
      ┌───────────┬───────────────────────────────────────────┬──────┬─────────┬───────────┐
      │ %PDF-1.7  │ 1 0 obj … endobj   2 0 obj … endobj   …   │ xref │ trailer │ startxref │
      └───────────┴───────────────────────────────────────────┴──────┴─────────┴───────────┘
        read order: ⟪g:①⟫ startxref gives the offset of ⟪g:②⟫ the xref table; the trailer names /Root
                    → ⟪g:③⟫ each object, at the offset the table gives. ⟪d:The header only has to be in the first 1 KB.⟫
    '''),
    P('''Two consequences follow. First, **anything can come before a ZIP**: a self-extracting installer is a Windows program with a ZIP glued to its end, and the program opens itself as an archive. Second, both formats are **forgiving**: if a PDF's offsets are wrong, every major reader quietly rebuilds the table by searching for `obj`; if a ZIP has junk at the start,
    readers adjust. Forgiving readers are friendly to users and wonderful for attackers, because they mean a file can be "wrong" in a way one reader tolerates and another does not.'''),
    P('''A PDF can also be **updated in place**: an edit appends new versions of the changed objects, a new `xref` section and a new trailer to the end of the file, and leaves the old ones behind. A reader follows the last trailer. That is why "deleted" text sometimes survives in a PDF, and why the order of the bytes decides which version you see.'''),

    H2('Programs are files too', 'executables'),
    P('''An executable is a file whose format is read by the operating system's **loader**: it maps parts of the file into memory and jumps to an entry point. The three big formats look different but contain the same things: a header that names the CPU, a list of pieces to load and where, and the address of the first instruction.'''),
    TABLE(['', 'ELF (Linux, Android, BSD)', 'Mach-O (macOS, iOS)', 'PE (Windows)'], [
        ['Signature', '`7F 45 4C 46` (`.ELF`)', '`CF FA ED FE` (64-bit), `CA FE BA BE` for universal', '`MZ` at 0, then `PE\\0\\0` at the offset stored at `0x3C`'],
        ['CPU', '`e_machine`', '`cputype` (x86-64, arm64)', '`Machine` in the COFF header'],
        ['What to load', 'program headers (segments)', 'load commands (`LC_SEGMENT_64`)', 'section table'],
        ['Where to start', '`e_entry`', '`LC_MAIN` (or `LC_UNIXTHREAD`)', '`AddressOfEntryPoint`'],
        ['Inspect with', '`readelf -h`, `objdump`', '`otool -hl`, `vtool`', '`objdump -x`, PE-bear'],
    ], 'Three executable formats'),
    WIDGET('fmtanat', samples=corkami.samples('elf', 'macho', 'pe'), title='Three tiny programs', sub='Three complete programs, for 32-bit Linux, macOS and Windows. Each does almost nothing (they return the exit code 42), so the header is most of the file. Find the signature, the CPU type, the entry point, and the few bytes of real machine code.'),
    P('''Look at the Windows file: it starts with `MZ`, the signature of a 1981 MS-DOS program, because every Windows executable is still, formally, a DOS program whose header has one extra field pointing to the real Windows header. On a Mac, `file /bin/ls` reports a **universal binary**: a small `CA FE BA BE` header listing one complete Mach-O for Intel and one for Apple silicon,
    and the loader picks the one that matches the CPU.'''),
    TERM('''
    $ file /bin/ls
    /bin/ls: Mach-O universal binary with 2 architectures: [x86_64:Mach-O 64-bit executable x86_64] [arm64e:Mach-O 64-bit executable arm64e]
    $ xxd -l 8 /bin/ls
    00000000: cafe babe 0000 0002                      ........
    '''),

    H2('Parse a PNG yourself', 'parse'),
    P('''A parser for a TLV format is a loop: read the length and type, take that many bytes, check the CRC, jump to the next chunk. Here it is for the 84-byte PNG from above. Once the chunks are found, the pixel data is just the `IDAT` contents decompressed with zlib: one filter byte, then one bit per pixel for this black-and-white image. Run it:'''),
    RUN('''
    import base64, struct, zlib

    data = base64.b64decode("%s")
    assert data[:8] == b"\\x89PNG\\r\\n\\x1a\\n", "not a PNG"

    pos, idat = 8, b""
    while pos < len(data):
        length, ctype = struct.unpack(">I4s", data[pos:pos + 8])      # big-endian length, 4-letter type
        body = data[pos + 8:pos + 8 + length]
        crc, = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])
        ok = zlib.crc32(ctype + body) == crc
        print(f"{pos:4}  {ctype.decode()}  length {length:3}  crc {'ok' if ok else 'BAD'}")
        if ctype == b"IHDR":
            w, h, depth, colour = struct.unpack(">IIBB", body[:10])
            print(f"      {w} x {h} pixels, {depth} bit per pixel, colour type {colour}")
        if ctype == b"IDAT":
            idat += body
        pos += 12 + length

    raw = zlib.decompress(idat)
    stride = 1 + (w * depth + 7) // 8                                  # a filter byte, then the packed pixels
    for y in range(h):
        row = raw[y * stride + 1:(y + 1) * stride]
        print("      " + "".join("#" if not row[x // 8] >> (7 - x %% 8) & 1 else "." for x in range(w)))
    ''' % PNG_B64),
    P('''Change one character of the base64 inside a chunk and run it again: the CRC check catches it. That is the whole difference between a **checksum** and a cryptographic hash: a CRC catches accidents, but anyone can recompute it after a deliberate change. [Hash Collisions](#crypto-collisions) shows that even MD5, a cryptographic hash, is now no better.'''),

    H2('One file, many types: polymocks and polyglots', 'polyglots'),
    P('''Put the last few sections together. A PNG reader starts at offset 0 and skips chunks it does not know. A PDF reader accepts `%PDF-` anywhere in the first kilobyte and reads its table from the end. A ZIP reader starts from the very end. So one file can satisfy all three: a PNG with an unknown ancillary chunk holding a PDF, followed after `IEND`
    by a ZIP whose end-record comment holds the PDF\'s trailer. Such a file is a **polyglot**: valid, simultaneously, in several formats.'''),
    ASCII('''
      offset 0                                                                          end
      ┌───────────┬──────┬────────────────────────────┬──────┬──────┬────────────┬──────────────────┐
      │ PNG sig.  │ IHDR │ pdFs chunk: %PDF-1.4 and   │ IDAT │ IEND │ ZIP entry, │ end record whose │
      │           │      │ objects 1 to 5             │      │      │ directory  │ comment is the   │
      │           │      │                            │      │      │            │ PDF xref+trailer │
      └───────────┴──────┴────────────────────────────┴──────┴──────┴────────────┴──────────────────┘
       ⟪g:PNG⟫: starts at offset 0, skips the unknown pdFs chunk, stops at IEND
       ⟪m:PDF⟫: finds %PDF- within the first 1 KB, reads the trailer at the very end, then the objects
       ⟪b:ZIP⟫: starts at the end record, then reads the directory and the entry before it
    '''),
    WIDGET('polyglot', b64=corkami.b64(POLY), name='polyglot.png'),
    P('''Download it and try it in Terminal: `file polyglot.png` says PNG, `unzip -l polyglot.png` lists `hello.txt`, and `open -a Preview polyglot.png` shows the image, while the same bytes renamed `polyglot.pdf` open as a page. A **polymock** (the widget in the magic section) only *looks* like many types to signature checks; a polyglot actually *works* as each.
    Albertini's [corkami/pocs](https://github.com/corkami/pocs) holds far stranger ones, valid in four or five formats at once, including files that are both a program and a document.'''),
    TABLE(['Where polyglots matter', 'What goes wrong'], [
        ['**File uploads**', 'a filter accepts `avatar.png` because it is a valid PNG; the server later serves it as HTML or runs it as a script'],
        ['**Content filters and antivirus**', 'the scanner identifies the file as one harmless type; the program that opens it reads another'],
        ['**Content-Security-Policy bypasses**', 'a file that is both an image and valid JavaScript can be loaded as a script from an allowed origin'],
        ['**Forensics and evidence**', 'a tool reports one type and misses the archive hidden inside or after it'],
        ['**Hash collisions**', 'combined with a weak hash, two files can share one digest yet show different content: [Hash Collisions](#crypto-collisions)'],
    ], 'Why one file with two meanings is a security problem'),
    CALLOUT('tip', 'Defending against format confusion',
            '''Decide a file's type **once**, from its bytes, with one parser; then **re-encode** it (decode the image and write a fresh PNG) so nothing the parser skipped survives, and serve it with an explicit `Content-Type` and `X-Content-Type-Options: nosniff`. Strip or reject what you do not need, such as trailing data after `IEND` or a ZIP end record inside an image.'''),

    H2('See it for real', 'real'),
    P('''Every tool here is on a Mac already. Look at the first bytes of a few files you own, and see what `file` thinks of them:'''),
    SH("xxd -l 16 ~/Desktop/*.png | head"),
    SH("file ~/Downloads/* | head -20"),
    SH("unzip -l ~/Downloads/*.docx 2>/dev/null | head"),
    SH("tail -c 200 some.pdf"),
    P('''A `.docx` is a ZIP of XML files, so `unzip -l` lists its parts. The end of a PDF shows `startxref` and `%%EOF`. Try `xxd` on a `.jpg`: the first bytes are `ffd8 ffe0` or `ffd8 ffe1` (an `APP1` segment, which holds the camera's EXIF data, often including where the photo was taken).'''),
]

blocks += [
    H2('Practice', 'practice'),
    EX('fmt-ex-sniff', 'Identify a file from its bytes', 'py',
       '''Write `sniff(data)` that returns `"png"`, `"jpeg"`, `"gif"`, `"pdf"`, `"zip"`, `"elf"`, `"exe"` or `"unknown"` for a `bytes` object, by its signature. Rules: PNG, JPEG, GIF, ELF and `MZ` executables at offset 0; PDF when `%PDF-` appears in the first 1024 bytes; ZIP when the end record `PK\\x05\\x06` appears in the last 65 557 bytes
       (22 bytes of record plus a comment of up to 65 535). Check in that order, and print the result for each sample.''',
       '''
       SAMPLES = {
           "a": b"\\x89PNG\\r\\n\\x1a\\n" + b"\\x00" * 20,
           "b": b"\\xff\\xd8\\xff\\xe0" + b"\\x00" * 20,
           "c": b"GIF89a" + b"\\x00" * 10,
           "d": b"junk" * 10 + b"%PDF-1.7\\n...",
           "e": b"MZ" + b"\\x00" * 100 + b"PK\\x05\\x06" + b"\\x00" * 18,
           "f": b"hello" + b"PK\\x05\\x06" + b"\\x00" * 18,
           "g": b"\\x7fELF\\x02\\x01",
           "h": b"plain text",
       }

       def sniff(data):
           if data.startswith(b"\\x89PNG\\r\\n\\x1a\\n"):
               return "png"
           if data.startswith(b"\\xff\\xd8\\xff"):
               return "jpeg"
           if data[:6] in (b"GIF87a", b"GIF89a"):
               return "gif"
           if data.startswith(b"\\x7fELF"):
               return "elf"
           if data.startswith(b"MZ"):
               return "exe"
           if b"%PDF-" in data[:1024]:
               return "pdf"
           if b"PK\\x05\\x06" in data[-65557:]:
               return "zip"
           return "unknown"

       for name, data in SAMPLES.items():
           print(name, sniff(data))
       ''',
       hints=['`bytes.startswith` and slicing (`data[:1024]`, `data[-65557:]`) do all the work.', 'Sample `e` is both an `MZ` program and a ZIP (a self-extracting archive). The order of your checks decides what you report: that is the "first match wins" behaviour of `file`.'],
       why='''This is a miniature of `file` and of every upload filter. Sample `e` is the lesson: it is truly both, and your function reports one. A real system should notice that more than one signature matched, and treat the file with suspicion, instead of trusting the first answer.''',
       starter='''
       SAMPLES = {
           "a": b"\\x89PNG\\r\\n\\x1a\\n" + b"\\x00" * 20,
           "b": b"\\xff\\xd8\\xff\\xe0" + b"\\x00" * 20,
           "c": b"GIF89a" + b"\\x00" * 10,
           "d": b"junk" * 10 + b"%PDF-1.7\\n...",
           "e": b"MZ" + b"\\x00" * 100 + b"PK\\x05\\x06" + b"\\x00" * 18,
           "f": b"hello" + b"PK\\x05\\x06" + b"\\x00" * 18,
           "g": b"\\x7fELF\\x02\\x01",
           "h": b"plain text",
       }

       def sniff(data):
           return "unknown"

       for name, data in SAMPLES.items():
           print(name, sniff(data))
       ''',
       check='''
       assert sniff(SAMPLES["a"]) == "png" and sniff(SAMPLES["b"]) == "jpeg" and sniff(SAMPLES["c"]) == "gif", "Check the image signatures at offset 0"
       assert sniff(SAMPLES["d"]) == "pdf", "%PDF- may appear anywhere in the first 1024 bytes"
       assert sniff(b"x" * 1100 + b"%PDF-") == "unknown", "Only the first 1024 bytes count for PDF"
       assert sniff(SAMPLES["f"]) == "zip", "A ZIP is found by its end record, not its first bytes"
       assert sniff(SAMPLES["e"]) == "exe", "Check MZ before ZIP, in the order given"
       assert sniff(SAMPLES["g"]) == "elf" and sniff(SAMPLES["h"]) == "unknown"
       assert out.split() == ["a", "png", "b", "jpeg", "c", "gif", "d", "pdf", "e", "exe", "f", "zip", "g", "elf", "h", "unknown"], "Print one 'name type' line per sample. Got: " + repr(out)
       '''),
    EX('fmt-ex-png-chunks', 'Find the hidden chunk', 'py',
       '''`DATA` is a PNG with an extra chunk. Write `chunks(data)` that returns a list of `(type, length, crc_ok)` tuples, one per chunk, where `type` is a `str` and `crc_ok` is whether the stored CRC-32 matches `zlib.crc32(type + data)`. Print each tuple, then print the text inside every **ancillary** chunk (lowercase first letter).''',
       '''
       import struct, zlib

       def chunk(t, body):
           return struct.pack(">I", len(body)) + t + body + struct.pack(">I", zlib.crc32(t + body))

       DATA = (b"\\x89PNG\\r\\n\\x1a\\n" + chunk(b"IHDR", bytes.fromhex("0000000d000000070100000000"))
               + chunk(b"stEg", b"meet at the usual place")
               + chunk(b"IDAT", bytes.fromhex("78da63f8ff8361e60986553b1866ad60d805442780220071040ad8")) + chunk(b"IEND", b""))

       def chunks(data):
           out, pos = [], 8
           while pos + 8 <= len(data):
               length, t = struct.unpack(">I4s", data[pos:pos + 8])
               body = data[pos + 8:pos + 8 + length]
               crc, = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])
               out.append((t.decode("latin-1"), length, zlib.crc32(t + body) == crc))
               pos += 12 + length
           return out

       for c in chunks(DATA):
           print(c)
       pos = 8
       for t, length, ok in chunks(DATA):
           if t[0].islower():
               print(t, DATA[pos + 8:pos + 8 + length].decode())
           pos += 12 + length
       ''',
       hints=['Each chunk is 12 bytes of overhead (length, type, CRC) plus its data, so the next chunk starts at `pos + 12 + length`.', '`struct.unpack(">I4s", ...)` reads a big-endian 4-byte length and a 4-byte type in one call.'],
       why='''Every image viewer skips `stEg` without complaint, because its lowercase first letter says it is optional. That is how metadata, colour profiles and, yes, hidden messages and whole other files travel inside valid PNGs. Real tools such as `pngcheck` list chunks exactly like this.''',
       starter='''
       import struct, zlib

       def chunk(t, body):
           return struct.pack(">I", len(body)) + t + body + struct.pack(">I", zlib.crc32(t + body))

       DATA = (b"\\x89PNG\\r\\n\\x1a\\n" + chunk(b"IHDR", bytes.fromhex("0000000d000000070100000000"))
               + chunk(b"stEg", b"meet at the usual place")
               + chunk(b"IDAT", bytes.fromhex("78da63f8ff8361e60986553b1866ad60d805442780220071040ad8")) + chunk(b"IEND", b""))

       def chunks(data):
           return []
       ''',
       check='''
       r = chunks(DATA)
       assert [c[0] for c in r] == ["IHDR", "stEg", "IDAT", "IEND"], "Expected four chunks, got " + repr(r)
       assert [c[1] for c in r] == [13, 23, 27, 0], "Lengths are wrong: " + repr(r)
       assert all(c[2] for c in r), "Every CRC in DATA is correct"
       bad = bytearray(DATA); bad[45] ^= 1
       assert [c[2] for c in chunks(bytes(bad))] == [True, False, True, True], "A changed byte in stEg should fail its CRC"
       assert "meet at the usual place" in out, "Print the text of the ancillary chunk"
       '''),
    CHECK('fmt-checkpoint', 'File formats checkpoint',
          Q('How does `file` decide that `report.pdf` is really a ZIP?', [('From the extension', False), ('From signatures in the bytes, not the name', True), ('From the file\'s size', False), ('By asking the program that created it', False)],
            '`file` ignores the name and matches signatures ("magic") at known offsets. The name is only a hint chosen by whoever saved the file.'),
          Q('Where does a ZIP reader start reading?', [('At the first byte', False), ('At the end: it searches backwards for the end-of-central-directory record', True), ('At offset 512', False), ('At the first `PK 03 04`', False)],
            'The end record says where the central directory is, and the directory says where each file is. That is why anything can be prepended to a ZIP, as self-extracting archives do.'),
          Q('A PNG chunk is named `tEXt`. What does the lowercase `t` tell a reader?', [('The chunk is compressed', False), ('It is ancillary: a reader that does not understand it may skip it', True), ('It is text, so it must be shown', False), ('It is private to one application', False)],
            'Bit 5 of the first letter marks a chunk as ancillary. Critical chunks (`IHDR`, `IDAT`, `IEND`) are uppercase; an unknown critical chunk makes the reader give up.'),
          Q('`café` is saved as UTF-8 and opened as Windows-1252. What do you see?', [('café', False), ('cafÃ©', True), ('caf?', False), ('an error', False)],
            '`é` is two bytes in UTF-8, `C3 A9`; Windows-1252 reads each byte as its own character, `Ã` and `©`. That is mojibake.'),
          Q('What makes a polyglot possible?', [('A bug in one operating system', False), ('Readers that start in different places and skip what they do not understand', True), ('Encryption', False), ('A file larger than 4 GB', False)],
            'PNG skips unknown ancillary chunks, PDF accepts its header anywhere in the first kilobyte, ZIP reads from the end. Each reader sees only its own parts.'),
          Q('What is the safest way to accept an uploaded image?', [('Check that the name ends in .png', False), ('Check the first 8 bytes', False), ('Decode it with one image library and re-encode a fresh file, then serve it with an explicit type and nosniff', True), ('Scan it with two antivirus engines', False)],
            'Re-encoding keeps only the pixels, so anything the decoder skipped (extra chunks, appended archives) is gone; an explicit `Content-Type` with `nosniff` stops the browser guessing.')),

    H2('Glossary and next steps'),
    P('''You can now explain a file as numbers plus an agreement, read a character-set table and recognise mojibake, identify a file by its signature and say why the name does not count, walk a chunked format with a parser, find the signature, CPU and entry point in an executable header, and build and explain a polyglot.'''),
    P('''Next: [How Networks Work](#networks) moves the same bytes between machines, where every protocol header is another format. Later, [Hash Collisions](#crypto-collisions) combines this chapter with a broken hash function to make two different files share one MD5, and [Wireshark](#wireshark) reads the pcap format you saw here. For much more, Ange Albertini's
    [corkami/formats](https://github.com/corkami/formats) and his posters in [corkami/pics](https://github.com/corkami/pics) (CC BY 4.0) draw dozens of formats byte by byte.'''),
]

terms = [
    ('file format', 'an agreement about what each byte of a file means, followed by every program that reads or writes it'),
    ('magic number', 'a fixed byte sequence, usually at the start of a file, that identifies its format; also called a signature'),
    ('character set', 'a table that maps byte values to characters; also called an encoding or code page'),
    ('mojibake', 'garbled text from decoding bytes with the wrong character set, such as cafÃ© for café'),
    ('EBCDIC', 'IBM\'s mainframe character set, unrelated to ASCII, still used in banking and airline systems'),
    ('TLV', 'type, length, value: the pattern most binary formats are built from, which lets readers skip pieces they do not understand'),
    ('chunk', 'one TLV piece of a PNG (or RIFF) file: length, type, data and checksum'),
    ('ancillary chunk', 'a PNG chunk whose name starts with a lowercase letter; a reader may skip it'),
    ('end of central directory', 'the record at the end of a ZIP file where a reader starts; it points to the list of files'),
    ('xref table', 'the table near the end of a PDF that gives the byte offset of every object'),
    ('ELF', 'the executable format of Linux, Android and the BSDs'),
    ('Mach-O', 'the executable format of macOS and iOS; a universal binary bundles one per CPU'),
    ('PE', 'Portable Executable, the format of Windows .exe and .dll files, which still begin with an MS-DOS header (MZ)'),
    ('polyglot', 'one file that is valid in two or more formats at once'),
    ('polymock', 'a file carrying the signatures of many formats, so it looks like each to tools that check only signatures'),
    ('file carving', 'recovering files from raw data (a disk image, a capture) by searching for their signatures anywhere'),
]

CHAPTER = chapter('formats', 'File Formats',
                  'What is inside a file: numbers, character sets, magic signatures and chunks, a dozen real files byte by byte, and one file that is a PNG, a PDF and a ZIP at once',
                  'computers', 60,
                  ['Explain a file as a grid or list of numbers plus an agreement, and recognise mojibake and its cause',
                   'Identify a file by its signature and explain why the name and extension do not decide its type',
                   'Walk a chunked (type-length-value) format such as PNG by hand and in Python, and say why ZIP and PDF are read from the end',
                   'Find the signature, CPU and entry point in ELF, Mach-O and PE headers',
                   'Build and explain a polyglot, and say how an upload handler should defend against format confusion'],
                  blocks, terms, level='beginner', part='found', file='02a-formats.gm')
