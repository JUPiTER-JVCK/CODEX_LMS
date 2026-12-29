from lib import *
import corkami
import samples

# Data Representation and Algorithms, after Algorithms. What is inside a file: numbers, character sets, signatures, chunks, and why one file
# can be several kinds at once. Built on Ange Albertini's corkami work (formats, pocs, pics): the sample files are his
# smallest valid files (data/corkami/mini), and the diagrams redraw ideas from his posters for this book.

PNG_B64 = corkami.b64('mini/png.png')
POLY = corkami.polyglot()

blocks = [
    P('''The last chapter chose methods for data while a program runs. When the program ends, a file remains, and somebody else has to make sense of its bytes. [How Computers Work](#computers) showed that a file is a numbered row of bytes and that `xxd` lets you read them. This chapter asks the next question: **how does a program know what those bytes mean?** A JPEG, a PDF, a ZIP and an app are all just bytes. What makes each one *that kind* of file
    is a **format**, an agreement about which byte means what, and a reader that follows it. You will see the agreements up close: a picture written as a list of numbers, the same byte meaning six different characters, the "magic" bytes that announce a type, the chunks that most formats are built from, and the
    real, smallest-possible files of a dozen formats, byte by byte. Then you will break the rule that a file has one type, with a single file that is a PNG, a PDF and a ZIP at once.'''),
    P('''Why it matters beyond curiosity: almost every security check that looks at an uploaded file, an email attachment or a download is a **file-format parser** making a decision, and almost every forensic tool is one too. Knowing how parsers read is what lets you see where two of them disagree. Much of this chapter draws on the
    work of **Ange Albertini** ([corkami](https://github.com/corkami)), who has spent years drawing file formats as posters and building files that bend them. The tiny sample files are his; the diagrams are redrawn here.'''),

    H2('An image is a list of numbers', 'numbers'),
    P('''Start with the simplest format there is. A **PPM** (Portable PixMap, 1988) file is plain text: the letters `P3`, the width and height, the largest value a colour can have, then three numbers per pixel, red, green and blue, left to right and top to bottom. There is no compression and nothing hidden, so it shows the idea under every image format:
    **an image is a grid of numbers, and the format says how to lay them out.** Edit the numbers below and watch the picture change.'''),
    WIDGET('ppmlab'),
    P('''The panel under the picture shows the same image in the binary variant, `P6`: the header stays text, but each number becomes one byte, so the file shrinks by about three quarters. Every real image format adds two things on top of this: **structure** (a header that says how big the grid is and how the numbers are stored) and usually **compression**.
    Keep the grid in mind. When a PNG or a JPEG looks complicated, it is still delivering this grid in the end. [Digital Images](#images) shows where the numbers come from and which colour they mean.'''),
    TERM('''
    $ printf 'P3\\n2 1\\n255\\n255 0 0  0 0 255\\n' > two.ppm     # one red pixel, one blue
    $ file two.ppm
    two.ppm: Netpbm image data, size = 2 x 1, pixmap, ASCII text
    '''),

    H2('Text is a choice of character set', 'charsets'),
    P('''Text is numbers too, but *which* character a number means depends on a table, the **character set** (or encoding). [How Computers Work](#computers) introduced ASCII and UTF-8. ASCII only defines 128 values, so for decades every system filled the other 128 values of a byte in its own way, and IBM's mainframes
    never used ASCII at all. The same byte, `0xE9`, is `é` on Windows, `Θ` on an original IBM PC and `È` on a classic Mac. Pick a character set and click a byte:'''),
    WIDGET('charsets', **corkami.charsets()),
    P('''Two things to take away. First, **a text file does not say which character set it uses**; the reader guesses, or is told by a header such as `Content-Type: text/html; charset=utf-8`. HTTP is the protocol of the web; an **HTTP header** is a line of that request or reply, and `Content-Type` is the header that names the type and, for text, the character set. When the guess is wrong you get **mojibake**: `café` saved as UTF-8 and read as Windows-1252 becomes `cafÃ©`, because `é` is two bytes in UTF-8 and each byte is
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
            can each reach a different answer about the same file. Attacks live in those gaps; see [Web and API Attacks](#hack-web) for file uploads.'''),

    H2('Structure: headers, chunks and length fields', 'chunks'),
    P('''After the signature, almost every binary format is built from one idea: **type, length, value** (TLV). Each piece of the file says what it is and how long it is, followed by that many bytes of content. A reader that meets a type it does not know can simply jump over it, which is how formats grow new features without breaking old readers.
    PNG stores those lengths **big-endian**: the most significant byte first. PNG calls the pieces **chunks**:'''),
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
    A lowercase second letter means private, the third is reserved and must be uppercase, and a lowercase fourth means "safe to copy when editing". The four bytes after the data are a **CRC-32**, a 32-bit checksum: the remainder of treating those bytes as one large number and dividing by a fixed one. The next chapter builds that idea.'''),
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
       '**GIF and BMP**: numbers are **little-endian** (`19 00` is 25), unlike PNG\'s big-endian lengths. A BMP stores its rows **bottom-up**, padded to a multiple of four bytes. Raymond Chen of Microsoft notes in a personal post (not an official statement) that Windows 2.0 adopted this layout from OS/2 Presentation Manager, whose vertical coordinate rises from the bottom-left corner; a negative height in the header stores rows top-down.',
       '**JPEG**: a chain of `FF xx` markers, each with a two-byte length, until `FF DA`; then the scan data runs to `FF D9`.',
       '**ZIP**: the same file name appears twice, in the local header at the start and in the central directory near the end. The end record points back at the directory, and the directory points back at each local header.',
       '**PDF**: plain text, mostly. The `xref` table near the end lists the byte offset of every object, and `startxref` gives the offset of the table.',
       '**pcap**: a 24-byte header (the magic number also gives the byte order), then each packet with a 16-byte record header: time, captured length, original length. This is what [Wireshark](#wireshark) reads.'),

    H2('Everyday files: sound, video, archives, documents', 'everyday'),
    P('''The same few ideas build the files you open every day. Here are six of the book's own, each small enough to read whole: a quarter of a second of sound as WAV and as MP3, one second of video as MP4, a tiny WebP picture, a tar archive and a Word document. Each shows what its reader makes of it: a waveform you can play, the frames of the MP3, the box tree of the MP4, a `tar -tvf` listing, the text of the document.'''),
    WIDGET('fmtanat', samples=samples.samples('wav', 'mp3', 'mp4', 'webp', 'tar', 'docx'), title='Six everyday files',
           sub='The book\'s own samples, made by tools/make_samples.py. Every byte is coloured by its role; click one to read it, and look under the hex for what the file means to the program that opens it.'),
    TABLE(['Format', 'Built from', 'How a piece gives its size', 'How the reader finds the end'], [
        ['WAV, AVI, WebP (RIFF)', 'chunks: 4-letter id, size, data', '4 bytes, **little-endian**', 'the sizes add up to the RIFF size'],
        ['MP3', 'frames, each with a 4-byte header that starts with 11 set bits', 'not stored: computed from the bit rate and sample rate in the header', 'the next sync word, or the end of the file'],
        ['MP4, MOV, M4A, HEIC', 'boxes inside boxes', '4 bytes, **big-endian**, before the type', 'the box sizes; `moov` is the index, `mdat` the data'],
        ['tar', '512-byte header blocks, each followed by the file', '11 **octal digits in ASCII**', 'two blocks of zeros'],
        ['DOCX, XLSX, PPTX, EPUB, JAR, APK', 'a ZIP of XML and other files', 'ZIP\'s sizes', 'ZIP\'s end record, then the parts it lists'],
    ], 'How everyday formats are built'),
    UL('**WAV** is the simplest sound file there is: a header, then the samples, one number after another. Look at the waveform, then at the 40 dots under it: each dot is two bytes of the `data` chunk.',
       '**MP3** has no header for the whole file. It is a run of independent frames, each beginning with the sync word `FF Fx`, so a player (or a radio receiver) can start anywhere. The title is in an ID3 tag glued to the front, and an older one in the last 128 bytes.',
       '**MP4** nests boxes: `moov` holds the index (how long each frame is and where it starts) and `mdat` only the encoded frames. A phone recording that stops before `moov` is written will not play, and "fast start" moves `moov` to the front so a browser can play while downloading. ([More](#streaming/play-early).) [Video](#video/timestamps) reads the times in its index.',
       '**tar** writes numbers as octal text, a choice from 1979 that let any machine read the archive. It has no index and no compression: `tar -czf` runs the whole stream through gzip.',
       '**.docx** is a ZIP. Unzip it and the text is in `word/document.xml`, and the author is in `docProps/core.xml`.'),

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

    *BLOCKS('formats-mac'),

    H2('Packages and installers', 'packages'),
    P('''The [macOS formats above](#formats/mac-formats) included `.pkg`, a `xar` archive that wraps files alongside an installer script, and a table row for `.dmg` disk images. Android's [APK](#formats/everyday) is a ZIP archive. Linux and Windows solve the same delivery problem with containers of their own.'''),
    P('''A **Debian package** (`.deb`) is a Unix **`ar` archive**, one of the oldest binary wrappers still in daily use. At offset 0 sit eight fixed ASCII bytes: `!<arch>\\n`. After them come the members, each led by a 60-byte header written in space-padded ASCII text. That header holds the name, timestamp, owner and group IDs, octal mode and a 10-digit decimal size (up to 9,999,999,999 bytes, about 9,536.74 MiB), ending with `` `\\n `` (`60 0A`). The lab below shows the exact width of every field. Because every header must start on an even byte offset, an odd-sized member is followed by one newline pad byte (`0x0A`).'''),
    P('''The `deb(5)` specification fixes the order of the three members. First comes `debian-binary`, holding the format version as plain text (`2.0\\n`). Second is `control.tar` (uncompressed, or `.gz`, `.xz` or `.zst`), a [tar archive](#formats/everyday) holding the required `control` metadata file and optional **maintainer scripts** (`preinst`, `postinst`, `prerm`, `postrm`). Third is `data.tar` (uncompressed, or `.gz`, `.xz`, `.zst`, `.bz2` or `.lzma`), another tar archive whose files are unpacked onto the system. The lab below uses [gzip](#formats/anatomy) so you can inspect the compressed wrappers directly.'''),
    P('''A Unix **static library** (`.a`) uses the same `ar` container as a `.deb`, packing compiled **object files** (`.o`, machine code not yet joined into a finished program) alongside a symbol table (`/` in GNU and SVR4 `ar`, `__.SYMDEF` in the BSD variant). The **linker**, the tool that joins object files and libraries into an executable, uses that table to pull in only the pieces a program calls; [C and Memory](#c-memory/compile) shows later how object files become a program.'''),
    P('''A Windows **MSI** installer takes a different path: it is a Microsoft **Compound File Binary** (**CFB**) file, starting with `D0 CF 11 E0 A1 B1 1A E1` from the [signature lab](#formats/magic). Its 512-byte header describes a small file system inside one file, with a file allocation table (FAT) that chains sectors together and a directory of folders (storages) and named files (streams). Inside those streams, Windows Installer stores a relational database of installation tables alongside optional custom actions.'''),
    P('''The `.dmg` row in the [macOS table above](#formats/mac-formats) names Apple's **UDIF** disk image format, which you created earlier with `hdiutil` in [System, Processes & macOS Tools](#system/disks) (and will encrypt later in [Symmetric Encryption](#crypto-symmetric/mac)). Like [ZIP and PDF](#formats/direction), a compressed DMG is read **from the end**. Its final 512 bytes are the big-endian **`koly` trailer**, carrying version `4` and trailer size `512`. That trailer points to the compressed data fork and to an XML property list holding a `blkx` array of base64 `mish` chunk tables, which map compressed runs (zlib, bzip2, LZFSE or LZMA) back to disk sectors. Apple publishes no public binary specification for UDIF; the binary fields come from community documentation (`libyal/libmodi`) alongside Apple's Disk Utility guide.'''),
    P('''Containers decide *where* code hides, not just files. Mounting a read-only DMG lets you copy an app across without running installer scripts. By contrast, `dpkg` runs a `.deb`'s maintainer scripts with root privileges during system installation. On Windows, MSI custom actions run with the user's own privileges by default, but Windows Installer may run deferred custom actions with elevated system privileges when `msidbCustomActionTypeNoImpersonate` is set on a managed install with administrator permission. That is the same risk as package install scripts, which [The Software Supply Chain](#sec-supply/lock) examines later.'''),
    P('''A software package is a flat-pack parcel with three envelopes inside: a version slip (`debian-binary`), an instruction sheet (`control.tar.gz`), and the parts (`data.tar.gz`). With an installer, the instruction sheet can swing the hammer itself while you open the box.'''),
    TABLE(['Format', 'Container', 'Starts reading at', 'Inspect safely with'], [
        ['DEB (`.deb`)', '`ar` archive with `debian-binary`, `control.tar.*`, `data.tar.*`', 'Offset 0 (`!<arch>\\n`)', '`file`, `ar tv`, `ar p ... | tar -tzvf -` (macOS), `dpkg-deb --info` / `--contents` (Linux)'],
        ['MSI (`.msi`)', 'Compound File Binary (FAT, storages, streams)', 'Offset 0 (`D0 CF 11 E0 A1 B1 1A E1`)', '`file` (header signature)'],
        ['DMG (`.dmg`)', 'UDIF disk image with XML `blkx`/`mish` chunk table', 'End of file (512-byte `koly` trailer)', '`hdiutil imageinfo`, `tail -c 512 ... | xxd` (macOS)'],
        ['`.pkg` (macOS)', '`xar` archive (XML TOC + heap)', 'Offset 0 (`xar!`)', '`xar -tf`, `pkgutil --expand` (macOS)'],
        ['APK (Android)', 'ZIP archive ([Everyday formats](#formats/everyday))', 'End of file (`PK 05 06` end record)', '`unzip -l`'],
    ], 'Five package and installer formats'),
    ASCII('''
      DEB (.deb)  from byte 0:
      [!<arch>\\n][60B|debian-binary]
                 [60B|control.tar.gz][pad][60B|data.tar.gz]

      MSI (.msi)  from byte 0:
      [512B CFB header] -> [FAT sectors] -> [128B directory] -> data

      DMG (.dmg)  from the end:
      [data fork (compressed chunks)][XML plist (blkx)] <- [512B koly]
    '''),
    WIDGET('fmtanat', samples=samples.samples('deb'), title='Inside a Debian package',
           sub='A real 576-byte .deb package built by tools/make_samples.py: an 8-byte ar signature followed by three members, debian-binary, control.tar.gz (note its odd length and the pad byte after it) and data.tar.gz. Click a byte or a row to inspect it.'),

    H2('Inside a JPEG', 'jpeg'),
    P('''The JPEG segments above are only the wrapper. The picture itself is not stored as pixels at all. JPEG (1992) is built on two facts about eyes: we see detail in brightness far better than in colour, and we barely notice fine, busy detail. So an encoder makes six moves. Two of them can throw data away: shrinking the colour, and rounding after the division:'''),
    ASCII('''
      RGB pixels
      ──▶ ⟪c:YCbCr⟫                 split brightness (Y) from colour (Cb, Cr)
      ──▶ ⟪c:4:2:0⟫                 keep colour at half width and half height: a quarter of it
      ──▶ ⟪c:8 × 8 blocks⟫          cut each plane into blocks of 64 numbers
      ──▶ ⟪y:DCT⟫                   rewrite each block as 64 pattern weights: nothing lost yet
      ──▶ ⟪r:÷ table, round⟫        divide by the quantisation table and round: the lossy step
      ──▶ ⟪g:zigzag + Huffman⟫      order coarse to fine, code the run of zeros in a few bits
      ──▶ .jpg
    '''),
    P('''The DCT describes each block as a mixture of 64 patterns, from flat to finely chequered, and each weight says how much of one pattern the block holds. The last step in the diagram is [Huffman coding](#codes/huffman): short bit strings for frequent values. The next chapter builds it.'''),
    WIDGET('jpegdct', b64=samples.jpegs()['base']),
    P('''Things to try: drag the quality to 5 and the picture breaks into its 8 × 8 blocks; click a block on the edge of the monitor and see how many coefficients survive. Switch to **what was lost**: the errors sit on edges and text, never on flat areas. Switch to **Cb** or **Cr**, then compare 4:2:0 with 4:4:4: halving the colour removes three quarters of the colour numbers, and you can hardly see it.
    That is also why JPEG is the wrong format for screenshots, diagrams and text: sharp edges are exactly what it discards, and PNG keeps every pixel.'''),
    TABLE(['Picture', 'Use', 'Why'], [
        ['a photograph', 'JPEG, HEIC (iPhone), WebP or AVIF', 'lossy coding hides its losses in natural texture; files are 10 to 20 times smaller than lossless'],
        ['a screenshot, diagram, logo or text', 'PNG (or lossless WebP)', 'lossless: sharp edges and flat colours compress well and stay exact'],
        ['something you will edit again', 'a lossless format', 'every JPEG save rounds again, so the damage builds up'],
        ['an animation', 'a video format, animated WebP or APNG', 'GIF is limited to 256 colours per frame'],
    ], 'Which image format, and why'),
    H3('Baseline and progressive'),
    P('''A **baseline** JPEG stores each block completely, left to right, top to bottom. A **progressive** JPEG stores the picture in several **scans**: first the average colour of every block (the DC coefficient), then the coarsest patterns, then finer ones, then extra bits of precision. On a slow connection it appears blurry at once and sharpens, instead of arriving one strip at a time. Here your browser decodes both files after receiving only part of them:'''),
    WIDGET('jpegscans', prog=samples.jpegs()['prog'], base=samples.jpegs()['base']),

    H2('HEIC and AVIF: a photo as items in boxes', 'heic'),
    P('''Unlike [JPEG](#formats/jpeg), which streams its tables and compressed image from start to finish, a modern phone photo is often a **container of items**. **HEIF** (High Efficiency Image File Format) reuses the same [ISO Base Media File Format boxes](#formats/chunks) as MP4: a 4-byte big-endian size, a 4-letter type, and bytes inside. That lets one file hold a main picture, a thumbnail, a depth map, an alpha layer or a grid of tiles side by side, plus an Exif metadata item as described in the [metadata section below](#formats/metadata).'''),
    P('''The file starts with an `ftyp` box declaring its **brands**, 4-letter codes saying which rules the file follows. A photo encoded with **HEVC** (H.265) uses `heic` (8-bit, 4:2:0) or `heix` (10-bit or wider chroma) and is called **HEIC**. Apple describes HEIC as the default image format for Apple devices, and introduced HEIF/HEVC capture in iOS 11 under **High Efficiency** (choosing **Most Compatible** saves JPEG). A photo encoded with **AV1** uses `avif` and is called **AVIF**. Both list `mif1` among their compatible brands to mark a still-image HEIF container.'''),
    P('''Next comes `meta`, a container box with 4 extra version-and-flags bytes before its children. Inside `meta`, `hdlr` declares handler type `pict` (still picture), not a video track. Then `pitm` names the **primary item** ID to show first, and `iinf` (holding `infe` entries) gives each item's type and name. Properties live in `iprp`: `ipco` lists size (`ispe`), bit depth (`pixi`), codec setup and colour (`colr`), while `ipma` links those properties to item IDs. Finally, `iref` links derived items to their sources, and `iloc` gives each item's byte offset and length inside `mdat` (or, for a small derived item such as a `grid`, inside `idat`).'''),
    P('''A typical iPhone HEIC photo uses those links for tiling: the primary item is normally a **`grid`** item, its separate tiles are **`hvc1`** items, and **`iref`** (`dimg`) links the grid to the tiles. The lab below opens a much simpler single-item **AVIF** file: it has only one coded item (`av01`), so there is no `grid`, `iref` or `idat` box.'''),
    P('''Where HEIC and AVIF differ is the codec layer, licensing and browser support. HEIC stores HEVC video coding (`hvc1`, configuration box `hvcC`), which involves several patent holders and pools. Safari has displayed HEIC since version 17 (WWDC 2023), while Chrome, Edge and Firefox still do not render it natively as of December 2026. AVIF stores AV1 video coding (`av01`, configuration box `av1C`), published under a royalty-free patent licence by the Alliance for Open Media (with conditions) and supported across Chrome, Edge, Firefox and Safari.'''),
    P('''A later chapter introduces the codecs themselves: [Video](#video/codecs) covers H.265/HEVC and AV1, plus patent licensing statements for H.264 and AV1, while [containers](#video/containers) shows how MP4 marks tracks with codes such as `hvc1` and `av01`.'''),
    TABLE(['Feature', 'HEIC', 'AVIF'], [
        ['Container and boxes', 'HEIF / ISOBMFF (`ftyp`, `meta`, `mdat`, optional `idat`)', 'Same HEIF / ISOBMFF (`ftyp`, `meta`, `mdat`, optional `idat`)'],
        ['Primary image pointer', '`pitm`, `iinf`/`infe`, `iprp`, `iref` (`dimg` for grids), `iloc`', 'Same (`pitm`, `iinf`/`infe`, `iprp`, `iref`, `iloc`)'],
        ['Common extensions and brands', '`.heic` / `.hif` (`heic`, `heix`, `mif1`)', '`.avif` (`avif`, `mif1`)'],
        ['Image codec and item type', 'HEVC / H.265 (`hvc1`); typical iPhone primary is `grid` of `hvc1` tiles', 'AV1 (`av01`); our sample has one `av01` item'],
        ['Codec configuration box', '`hvcC`', '`av1C`'],
        ['Extra items (tiles, Exif)', 'Supported (`grid`, `iref`, Exif item)', 'Supported (`grid`, `iref`, Exif item)'],
        ['Patent and browser note', 'Several patent holders and pools; Safari 17+ only (not Chrome, Edge or Firefox as of Dec 2026)', 'Royalty-free AOM patent licence (with conditions); Chrome, Edge, Firefox and Safari'],
    ], 'HEIC and AVIF: what they share and where they differ'),
    P('''A JPEG is a single postcard with the picture on the front and a note on the back. A HEIC or AVIF file is a ring binder: the front cover (`ftyp`) names the edition, the contents pages (`meta`) point to each numbered sheet (and note which tiles belong together), and the plastic sleeves (`mdat`) hold the actual pictures.'''),
    ASCII('''
      [ftyp: avif | heic, mif1]
      [meta: hdlr(pict)]
         |- pitm -> primary item (1 av01 in lab; grid in iPhone HEIC)
         |- iinf -> infe (av01 | grid + hvc1 tiles)
         |- iprp -> ipco(ispe, pixi, av1C|hvcC, colr) + ipma
         |- iref -> dimg (links a grid item to its tile items)
         `- iloc -> offset, length (mdat, or idat for grid data)
      [mdat: compressed frame bytes]
    '''),
    WIDGET('fmtanat', samples=samples.samples('avif'), title='Inside an AVIF image (HEIF boxes)',
           sub='A real 632-byte single-item 48 × 32 AVIF built by tools/make_samples.py with Pillow. It shares the HEIF/ISOBMFF box family with HEIC photos (without a tile grid, iref or idat): follow pitm, iinf, iprp and iloc into mdat. Click a byte or a row to inspect it.'),

    H2('Metadata: what a file says about itself', 'metadata'),
    P('''Most formats carry data **about** their contents: who made the file, when, with what, and sometimes where. In a phone photo it is the **Exif** block: a complete little TIFF file inside the JPEG's `APP1` segment, with its own byte order, its own directories of tags (**IFDs**) and its own offsets. The location is in a separate GPS directory, found through a pointer in the first one; a second, smaller JPEG, the **thumbnail**, hangs off the end of the chain. Next to it, an XMP segment holds the same kind of data as plain XML.'''),
    WIDGET('exifmap', b64=samples.jpegs()['photo']),
    P('''The photo was cropped to the mug, but the editor left the old thumbnail behind, and the thumbnail shows the whole desk, the sticky note included. Software that rebuilds the thumbnail when it edits a photo avoids this; not all software has. The serial number is quieter but worse: it is the same in every picture the camera takes, so it links photos posted under different names. [OSINT](#hack-osint) shows how investigators use exactly these tags.'''),
    TABLE(['Format', 'Where the metadata is', 'What it often holds'], [
        ['JPEG', '`APP1` Exif (TIFF directories), `APP1` XMP, `APP13` IPTC', 'camera, serial number, time, GPS position, thumbnail, author'],
        ['HEIC (iPhone photos)', 'an Exif item inside the ISO boxes, as in MP4', 'the same as JPEG'],
        ['PNG', '`tEXt`, `iTXt`, `zTXt` and `eXIf` chunks', 'software, comments, sometimes a full Exif block'],
        ['PDF', 'the Info dictionary and an XMP stream; old versions left by incremental updates', 'author, producing software, creation and change dates, text you thought you deleted'],
        ['DOCX, XLSX, PPTX', '`docProps/core.xml` and `app.xml`; comments and tracked changes', 'author, last person to save it, company, total editing time'],
        ['MP3', 'ID3v2 at the start, ID3v1 in the last 128 bytes', 'title, artist, cover picture, encoder'],
        ['MP4, MOV', 'times in `mvhd`; `udta` and `meta` boxes', 'creation time and, for phone videos, the place'],
        ['tar, ZIP', 'every header', 'user and group names, times, permissions'],
        ['any file on a Mac', 'extended attributes, outside the file\'s bytes', 'where it was downloaded from, the quarantine flag'],
    ], 'Where metadata hides'),
    CALLOUT('tip', 'Before you share a file',
            '''Look first: `exiftool photo.jpg` (from Homebrew) lists every tag, and `exiftool -all= photo.jpg` removes them, the [colour profile](#images/profiles) included. On an iPhone, the share sheet's **Options** can turn off location for one photo. For documents, Word and Pages can remove personal information when saving, and exporting a PDF afresh drops old versions. Remember that stripping cannot remove what is *in* the picture: a street sign, a reflection, the view from a window.'''),

    H2('Parse a PNG yourself', 'parse'),
    P('''A parser for a TLV format is a loop: read the length and type, take that many bytes, check the CRC, jump to the next chunk. Lengths and checksums are numbers stored as raw bytes, so first you need a way to turn bytes into numbers.'''),
    H3('Numbers and bytes with struct', 'struct'),
    *BLOCKS('formats-struct'),
    H3('Walk the chunks', 'walk-the-chunks'),
    P('''Here is the loop for the 84-byte PNG from above. Once the chunks are found, the pixel data is just the `IDAT` contents decompressed with zlib: one **filter byte** at the start of each row, which says how that row was predicted from the one above, then one bit per pixel for this black-and-white image. Run it:'''),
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
    P('''Where a filter, a scanner or a server takes such a file for one thing and the program that opens it reads another, the check has been fooled. [Strange Files](#sec-files) builds polyglots and shows a check that holds, and [Hash Collisions](#crypto-collisions) combines the trick with a broken hash function.'''),

    H2('Finding files without a directory', 'carving'),
    P('''A [polyglot](#formats/polyglots) works because each reader obeys only its own end of the file. The same habit also leaves room for **trailing data** (an **overlay**): bytes appended after a format's logical end, such as after a PNG's `IEND` chunk or a JPEG's `FF D9` end marker. A viewer stops at the logical end and shows nothing unusual, yet the file is larger than its image requires. The opposite failure is **truncation**, where a file stops before its logical end and leaves a reader without the final chunk or trailer.'''),
    P('''On a healthy disk, the file system tells you where each file begins, how long it is and which blocks belong to it. When that directory is damaged or missing, recovery tools fall back to **file carving**, which searches raw bytes for signatures from the [magic table](#formats/magic). The simplest method is **header-footer carving**: start at a file header signature, copy bytes until the matching end signature, and write out the slice.'''),
    P('''That simple rule breaks in three predictable ways. First, short signatures appear by chance inside random or compressed data, so a naive scan invents files that never existed. Second, some formats nest inside another format: a JPEG with an [Exif thumbnail](#formats/metadata) stores a second JPEG inside its `APP1` segment, before the main image scan begins, so stopping at the first `FF D9` leaves no main image at all. Third, not every format has a unique footer; a WAV file or an `ar` archive knows its length from size fields, not from a closing signature.'''),
    P('''To separate real files from coincidences, a stronger carver uses **object validation**: it walks the format's own rules before keeping a candidate. For a PNG, that means checking that `IHDR` comes first with a length of 13 bytes, walking each chunk by its length field, verifying every chunk's CRC-32, and stopping only at a valid `IEND` chunk of length 0. That stops chance signatures, rejects damaged chunks and skips fake `IEND` bytes sitting inside another chunk's payload. In the exercise below you will write that validator in Python.'''),
    P('''Even a careful validator hits a hard wall: **fragmentation**. When a file system runs short of space, it may split one file across separated blocks. Contiguous carving assumes every byte from the start block to the final block sits in order with nothing in between. As the NIST file carving test plan notes, a fragmented file carved straight through gets mixed with unrelated data from other files, and a later chapter, [Memory and Disk Forensics](#forensics/space), shows why investigators read file-system metadata first and keep carving as a fallback. Later chapters build on the same mechanics: [Strange Files](#sec-files/defence) strips or rejects trailing data after `IEND` as an upload defence, and [P01](#itp-magic/polyglot) finds a ZIP archive appended after a PNG's `IEND` chunk.'''),
    TABLE(['Method', 'How it finds the end', 'Where it works', 'Main failure'], [
        ['Header-footer carving', 'Scans from start signature to end marker', 'Contiguous files with rare footers', 'Stops early on embedded footers or chance bytes'],
        ['Length-walking carving', 'Follows size fields or chunk lengths from the header', 'Formats with length fields (WAV, PNG, `ar`)', 'Stops on corrupt length fields; needs bounds checks'],
        ['Directory or trailer carving', 'Reads an index at the end (ZIP, PDF, DMG)', 'Containers whose end holds the map', 'Overlays after the trailer can hide the end record; bytes before the file can shift offsets'],
        ['Object validation', 'Parses full structure and verifies checksums', 'Validating any carved candidate', 'Cannot reassemble split blocks on its own'],
    ], 'How carving finds a file end'),
    P('''Carving without a file system is like rescuing torn books from a shredder bin by looking for "Chapter 1" and "The End". Finding those two phrases works only when a book is intact in one pile and does not quote another story inside it.'''),
    ASCII('''
      Contiguous file in raw bytes:
      [noise][HDR][valid body][END][overlay]   carve -> OK

      Nested marker (e.g. Exif thumbnail):
      [HDR][thumb HDR..END][body][END]         first END cuts early

      Fragmented file (two blocks apart):
      [HDR][part 1][other file][part 2][END]   mixes two files
    '''),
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
       why='''Every image viewer skips `stEg` without complaint, because its lowercase first letter says it is optional. That is how metadata, [colour profiles](#images/profiles) and, yes, hidden messages and whole other files travel inside valid PNGs. Real tools such as `pngcheck` list chunks exactly like this.''',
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
    EX('fmt-ex-wav', 'Write a WAV file by hand', 'py',
       '''Write `wav(samples, rate)` that returns the bytes of a mono, 16-bit PCM WAV file, using only `struct`: `RIFF`, the size of everything after it, `WAVE`; a `fmt ` chunk of 16 bytes (format 1, channels 1, sample rate, byte rate, block align 2, bits 16); then a `data` chunk holding the samples as signed 16-bit little-endian numbers.
       Make 10 ms of a 440 Hz tone at 8000 samples per second, print the first 44 bytes in hex, then the file's length.''',
       '''
       import math, struct

       def wav(samples, rate):
           data = b"".join(struct.pack("<h", s) for s in samples)
           fmt = struct.pack("<HHIIHH", 1, 1, rate, rate * 2, 2, 16)
           body = b"WAVE" + b"fmt " + struct.pack("<I", len(fmt)) + fmt + b"data" + struct.pack("<I", len(data)) + data
           return b"RIFF" + struct.pack("<I", len(body)) + body

       rate = 8000
       tone = [round(12000 * math.sin(2 * math.pi * 440 * i / rate)) for i in range(rate // 100)]
       w = wav(tone, rate)
       print(w[:44].hex(" "))
       print(len(w))
       ''',
       hints=['`struct.pack("<I", n)` is a 4-byte little-endian number, `"<h"` a signed 2-byte one, and `"<HHIIHH"` packs the whole `fmt ` body in one call.', 'The RIFF size counts everything after its own 8 bytes, so build the body first and measure it.'],
       why='''Forty-four bytes of header and then the numbers themselves: once you have written this, every audio tool is less mysterious. Open the result in QuickTime (`open tone.wav` after writing it to disk) and it plays. The same "id, size, data" chunk pattern is the whole of RIFF, so you could now write an AVI or WebP reader the same way.''',
       starter='''
       import math, struct

       def wav(samples, rate):
           return b""

       rate = 8000
       tone = [round(12000 * math.sin(2 * math.pi * 440 * i / rate)) for i in range(rate // 100)]
       w = wav(tone, rate)
       print(w[:44].hex(" "))
       print(len(w))
       ''',
       check='''
       w = wav([0, 1000, -1000], 8000)
       assert w[:4] == b"RIFF" and w[8:16] == b"WAVEfmt ", "Start with RIFF, the size, then WAVE and the fmt chunk id"
       assert struct.unpack("<I", w[4:8])[0] == len(w) - 8, "The RIFF size counts everything after its own 8 bytes"
       assert struct.unpack("<I", w[16:20])[0] == 16, "The fmt chunk's size is 16"
       assert struct.unpack("<HHIIHH", w[20:36]) == (1, 1, 8000, 16000, 2, 16), "fmt: PCM (1), mono, rate, byte rate, block align, 16 bits"
       assert w[36:40] == b"data" and struct.unpack("<I", w[40:44])[0] == 6, "data chunk: 3 samples of 2 bytes each"
       assert w[44:] == bytes.fromhex("0000e80318fc"), "Samples are signed 16-bit little-endian: 1000 is e8 03"
       assert "204" in out.split(), "Print the length: 44 bytes of header plus 80 samples of 2 bytes"
       '''),
    EX('fmt-ex-carve', 'Carve valid PNGs from raw bytes', 'py',
       '''Write `carve_pngs(blob)` that returns a list of `(start, end)` byte-offset pairs for every valid PNG inside `blob`, where `blob[start:end]` is the exact PNG file. Scan forward for the 8-byte PNG signature. Walk chunks by their 4-byte big-endian length: the first chunk must be `IHDR` with length `13`, every chunk's bounds and CRC-32 must pass, and the file must end at an `IEND` chunk of length `0`. Reject false signatures, truncated files and corrupt chunks, then keep scanning. After a valid PNG, continue scanning from `end`.''',
       '''
       import struct, zlib

       PNG_SIG = b"\\x89PNG\\r\\n\\x1a\\n"

       def _walk_png(blob, start):
           pos = start + 8
           first = True
           while pos + 12 <= len(blob):
               length, ctype = struct.unpack_from(">I4s", blob, pos)
               end = pos + 12 + length
               if end > len(blob):
                   return None
               if first:
                   if ctype != b"IHDR" or length != 13:
                       return None
                   first = False
               body = blob[pos + 8:pos + 8 + length]
               crc, = struct.unpack_from(">I", blob, pos + 8 + length)
               if (zlib.crc32(ctype + body) & 0xffffffff) != crc:
                   return None
               if ctype == b"IEND":
                   return end if length == 0 else None
               pos = end
           return None

       def carve_pngs(blob):
           found, pos = [], 0
           while True:
               start = blob.find(PNG_SIG, pos)
               if start < 0:
                   return found
               end = _walk_png(blob, start)
               if end is not None:
                   found.append((start, end))
                   pos = end
               else:
                   pos = start + 1
       ''',
       hints=['`blob.find(PNG_SIG, pos)` finds the next candidate signature without missing a later valid PNG after a false one.', 'When a candidate fails (bad `IHDR`, out-of-bounds length, bad CRC or missing `IEND`), advance by `start + 1`, not past the whole broken region, in case a real PNG starts inside it.'],
       why='''A real carver cannot trust a start signature alone, nor stop at the first `IEND` text it spots. Walking the length fields and verifying every CRC separates intact images from chance bytes, embedded decoy markers, damaged chunks and truncated files, while resuming at `end` catches files placed back to back or followed by an overlay.''',
       starter='''
       import struct, zlib

       PNG_SIG = b"\\x89PNG\\r\\n\\x1a\\n"

       def carve_pngs(blob):
           return []
       ''',
       check='''
       import struct, zlib

       def _mc(t, body):
           return struct.pack(">I", len(body)) + t + body + struct.pack(">I", zlib.crc32(t + body) & 0xffffffff)

       def _mp(extra=()):
           ihdr = struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)
           idat = zlib.compress(b"\\x00\\xff\\x00\\x00", 9)
           out = [b"\\x89PNG\\r\\n\\x1a\\n", _mc(b"IHDR", ihdr)]
           for t, body in extra:
               out.append(_mc(t, body))
           out.append(_mc(b"IDAT", idat))
           out.append(_mc(b"IEND", b""))
           return b"".join(out)

       png1 = _mp([(b"tEXt", b"Note\\x00fake IEND\\xaeB`\\x82 inside")])
       png2 = _mp()
       corrupt = bytearray(_mp())
       corrupt[-20] ^= 0x01
       truncated = _mp()[:-16]
       fake_sig = b"\\x89PNG\\r\\n\\x1a\\n\\x00\\x00\\x00\\x04bad!"

       no_ihdr = b"\\x89PNG\\r\\n\\x1a\\n" + _mc(b"tEXt", b"thirteenbytes") + _mc(b"IDAT", b"\\x78\\xda") + _mc(b"IEND", b"")
       bad_ihdr_len = b"\\x89PNG\\r\\n\\x1a\\n" + _mc(b"IHDR", b"\\x00" * 12) + _mc(b"IEND", b"")
       bad_iend_len = b"\\x89PNG\\r\\n\\x1a\\n" + _mc(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)) + _mc(b"IEND", b"oops")

       blob = b"".join([b"NOISE", fake_sig, bytes(corrupt), b"GAP", png1, b"OVERLAY", png2, truncated])
       s1 = blob.index(png1)
       e1 = s1 + len(png1)
       s2 = blob.index(png2, e1)
       e2 = s2 + len(png2)

       assert carve_pngs(blob) == [(s1, e1), (s2, e2)], "Expected only the two intact PNGs"
       assert blob[s1:e1] == png1 and blob[s2:e2] == png2, "Returned slices must match the intact PNGs"
       assert carve_pngs(png2 + png2) == [(0, len(png2)), (len(png2), 2 * len(png2))], "Back-to-back PNGs must both be found"
       assert carve_pngs(fake_sig + png2) == [(len(fake_sig), len(fake_sig) + len(png2))], "Advance by 1 after a failed signature"
       assert carve_pngs(no_ihdr) == [], "First chunk must be IHDR"
       assert carve_pngs(bad_ihdr_len) == [], "IHDR length must be 13"
       assert carve_pngs(bad_iend_len) == [], "IEND length must be 0"
       assert carve_pngs(truncated) == [], "Truncated PNG without IEND must be rejected"
       assert carve_pngs(b"no png here") == [] and carve_pngs(b"") == [], "Empty or non-PNG input must return []"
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
          Q('Which step of JPEG compression actually loses information?', [('Converting RGB to YCbCr', False), ('The DCT', False), ('Dividing the DCT coefficients by the quantisation table and rounding', True), ('Huffman coding', False)],
            'The DCT only re-expresses 64 pixels as 64 pattern weights, and Huffman coding is lossless. Rounding after division is where detail goes, most of all for the fine patterns, which have the biggest divisors. (Shrinking the colour planes to 4:2:0 also discards data, but it is optional.)'),
          Q('You crop a photo and post it. What can still show the part you cut off?', [('Nothing: cropping removes those pixels', False), ('The Exif thumbnail, if the editor did not rebuild it', True), ('The quantisation table', False), ('The JPEG comment segment, always', False)],
            'The Exif block can carry its own small JPEG. An editor that changes the picture but copies the old metadata leaves the old thumbnail behind. Strip metadata, or re-export, before sharing.'),
          Q('An MP4 recording stopped when the phone\'s battery died. Why will it not play, although most of its bytes are there?', [('MP4 is encrypted', False), ('The `moov` box, the index of where each frame is, was going to be written at the end', True), ('The last frame is a key frame', False), ('MP4 needs a trailer like ZIP', False)],
            '`mdat` is just frames back to back; only `moov` says where each starts and how long it is. Recovery tools rebuild `moov` from a healthy file made by the same device.')),
    CHECK('fmt-pkg-check', 'Packages and installers check',
          Q('In a `.deb` package, `control.tar.gz`\'s 60-byte header begins at offset 72 and its size field says `305`. At what byte offset does `data.tar.gz`\'s header start?', [('438', True), ('437', False), ('377', False), ('440', False)],
            '72 + 60 + 305 = 437, which is odd, so `ar` adds 1 newline pad byte before the next header: 438. (437 forgets the 1-byte `0x0A` pad; 377 omits the 60-byte `ar` header; 440 aligns to 4-byte offsets instead of 2-byte even offsets.)'),
          Q('Where does macOS look first when opening a compressed `.dmg` disk image?', [('The 512-byte `koly` trailer at the end of the file', True), ('A `koly` header at offset 0', False), ('A 60-byte `ar` member header at offset 512', False), ('The `CD001` signature at offset 32,769', False)],
            'Like ZIP and PDF, a UDIF `.dmg` puts its index pointer at the end; `koly` points to the data fork and the XML property list holding the chunk table. The `ar` header belongs to Unix `ar` archives such as `.deb` and `.a`, and `CD001` at 32,769 identifies ISO 9660.'),
          Q('Why is installing an untrusted `.deb` or `.msi` dangerous even before you open the program it installs?', [('Maintainer scripts in a `.deb` run as root during installation, and an MSI may run deferred custom actions with elevated privileges', True), ('The `ar` format executes `debian-binary` automatically when listed with `ar tv`', False), ('Decompressing gzip runs shell commands embedded in its header', False), ('`dpkg-deb --contents` unpacks and runs every file in `data.tar.gz`', False)],
            'Both formats can carry install-time code: `dpkg` runs maintainer scripts as root during system installation, and Windows Installer, though custom actions default to user privileges, may elevate deferred custom actions on a managed install, before you ever run the installed program. `ar tv`, gzip and `dpkg-deb --contents` execute nothing.')),
    CHECK('fmt-heic-check', 'HEIC and AVIF check',
          Q('In a HEIF or AVIF file, which box tells a decoder the exact byte offset and length of an item\'s data (inside `mdat`, or `idat` for a small derived item)?',
            [('`iloc` (Item Location)', True), ('`pitm` (Primary Item)', False), ('`ispe` (Image Spatial Extents)', False), ('`ftyp` (File Type)', False)],
            '`iloc` holds the byte offset and length of each item\'s extents inside the file. `pitm` only names which item ID to display first, `ispe` stores pixel width and height, and `ftyp` declares format brands.'),
          Q('If you compare a typical iPhone HEIC photo and our single-item AVIF sample inside a box viewer, what differs?',
            [('The brands, codec item type, config box and image bytes', True), ('AVIF uses PNG chunks while HEIC uses ISO boxes', False), ('Only HEIC can store an `Exif` item or tile grid', False), ('HEIC stores pixels uncompressed inside `ipco`', False)],
            'Both use the same HEIF/ISOBMFF box family (`ftyp`, `meta`, `pitm`, `iinf`, `iprp`, `iloc`, `mdat`). The codec layer and tiling differ: a typical iPhone HEIC photo links `hvc1` tiles to a `grid` primary via `iref` (`dimg`) with `hvcC`, while our AVIF sample has one `av01` item with `av1C`.'),
          Q('In `ipma`, an item property link can set its high bit (`0x80`) to mark a property as essential. What does that mean for a reader?',
            [('The reader must understand that property (such as `av1C`) to decode the item safely', True), ('The item is a hidden thumbnail', False), ('The file contains unencrypted camera GPS tags', False), ('The bytes in `mdat` are stored little-endian', False)],
            'Marking a property essential tells decoders not to ignore it, unlike an optional descriptive property. Hidden items are flagged elsewhere, GPS metadata lives in an Exif item, and ISO box sizes are big-endian.')),

    H2('See it for real', 'real'),
    P('''Every tool here is on a Mac already. Look at the first bytes of a few files you own, and see what `file` thinks of them:'''),
    SH("xxd -l 16 ~/Desktop/*.png | head"),
    SH("file ~/Downloads/* | head -20"),
    SH("unzip -l ~/Downloads/*.docx 2>/dev/null | head"),
    SH("tail -c 200 some.pdf"),
    P('''A `.docx` is a ZIP of XML files, so `unzip -l` lists its parts. The end of a PDF shows `startxref` and `%%EOF`. Try `xxd` on a `.jpg`: the first bytes are `ffd8 ffe0` or `ffd8 ffe1` (an `APP1` segment, which holds the camera's EXIF data, often including where the photo was taken).'''),
    SH("ar tv some.deb"),
    SH("ar p some.deb control.tar.gz | tar -tzvf -"),
    SH("hdiutil imageinfo some.dmg | head -20"),
    SH("tail -c 512 some.dmg | xxd -l 32"),
    P('''On a Mac, `tar` is built in and `ar` comes with the Command Line Tools from [the Setup chapter](#setup/clt), so you can inspect a `.deb` package of your own without `dpkg-deb`, and without installing it (substitute `control.tar.xz` if `ar tv` lists an xz-compressed archive). On Linux, `dpkg-deb --info some.deb` and `dpkg-deb --contents some.deb` read the same archives directly. For a `.dmg`, `hdiutil imageinfo` reads the trailer and `tail -c 512` piped to `xxd` shows `koly` at the end.'''),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('''You can now explain a file as numbers plus an agreement, read a character-set table and recognise mojibake, identify a file by its signature and say why the name does not count, walk a chunked format with a parser, find the signature, CPU and entry point in an executable header, inspect package containers, trace a HEIC or AVIF image box tree, explain what a JPEG encoder throws away and where a photo keeps its location, build and explain a polyglot, and carve valid PNGs from raw bytes.'''),
    P('''To identify files for real, see [P01: What Is Really on This USB Stick?](#itp-magic). It sorts a USB stick’s worth of misnamed, truncated and disguised files by their bytes, and repairs one of them on a copy.'''),
    P('''A format says what the bytes mean. It does not say how to make them fewer, or how to notice that one is wrong. Next: [Codes: Shorter, Safer, Repairable](#codes) does both, with compression, check digits and QR codes. Later, [How Networks Work](#networks) moves the same bytes between machines, where every protocol header is another format. [Hash Collisions](#crypto-collisions) combines this chapter with a broken hash function to make two different files share one MD5, and [Wireshark](#wireshark) reads the pcap format you saw here. For much more, Ange Albertini's
    [corkami/formats](https://github.com/corkami/formats) and his posters in [corkami/pics](https://github.com/corkami/pics) (CC BY 4.0) draw dozens of formats byte by byte. Two later chapters come back to files: [OpenCV](#opencv) works on the pixels of a picture, and [Running Models](#ai-inference/gguf) opens the file of a language model (GGUF).'''),
]

terms = [
    ('file format', 'an agreement about what each byte of a file means, followed by every program that reads or writes it'),
    ('magic number (file signature)', 'a fixed byte sequence, usually at the start of a file, that identifies its format; also called a signature'),
    ('character set', 'a table that maps byte values to characters; also called an encoding or code page'),
    ('mojibake', 'garbled text from decoding bytes with the wrong character set, such as cafÃ© for café'),
    ('EBCDIC', 'IBM\'s mainframe character set, unrelated to ASCII, still used in banking and airline systems'),
    ('TLV', 'type, length, value: the pattern most binary formats are built from, which lets readers skip pieces they do not understand'),
    ('chunk (file format)', 'one TLV piece of a PNG (or RIFF) file: length, type, data and checksum'),
    ('ancillary chunk', 'a PNG chunk whose name starts with a lowercase letter; a reader may skip it'),
    ('end of central directory', 'the record at the end of a ZIP file where a reader starts; it points to the list of files'),
    ('xref table', 'the table near the end of a PDF that gives the byte offset of every object'),
    ('ELF', 'the executable format of Linux, Android and the BSDs'),
    ('Mach-O', 'the executable format of macOS and iOS; a universal binary bundles one per CPU'),
    ('PE', 'Portable Executable, the format of Windows .exe and .dll files, which still begin with an MS-DOS header (MZ)'),
    ('polyglot', 'one file that is valid in two or more formats at once'),
    ('polymock', 'a file carrying the signatures of many formats, so it looks like each to tools that check only signatures'),
    ('file carving', 'recovering files from raw data (a disk image, a capture) by searching for their signatures anywhere'),
    ('RIFF', 'a chunk format (4-letter id, little-endian size, data) used by WAV, AVI and WebP'),
    ('ID3', 'the tag format that adds a title, artist and cover picture to an MP3, at its start (v2) or in its last 128 bytes (v1)'),
    ('box', 'one piece of an MP4, MOV or HEIC file: a size, a 4-letter type and contents, which may be more boxes; also called an atom'),
    ('tar', 'an archive of 512-byte header blocks, each followed by a file\'s bytes, with sizes written as octal text'),
    ('YCbCr', 'brightness (Y) plus two colour differences (Cb, Cr): how JPEG and video store colour, so the colour can be kept at lower resolution'),
    ('chroma subsampling', 'storing colour at lower resolution than brightness; 4:2:0 keeps one colour sample per 2 × 2 pixels'),
    ('DCT', 'discrete cosine transform: rewrites an 8 × 8 block of pixels as the weights of 64 standard patterns'),
    ('quantisation (JPEG)', 'dividing each DCT weight by a number from a table and rounding: the lossy step of JPEG, set by the quality'),
    ('progressive JPEG', 'a JPEG stored in several scans, coarse to fine, so a partial download shows the whole picture blurred'),
    ('Exif', 'camera metadata in a photo (camera, settings, time, GPS, thumbnail), stored as a small TIFF structure in a JPEG\'s APP1 segment'),
    ('IFD', 'image file directory: a list of 12-byte tag entries in TIFF and Exif, linked to other IFDs by offsets'),
    ('XMP', 'Adobe\'s Extensible Metadata Platform: metadata as XML text, embedded in images, PDFs and other files'),
    ('ar archive', 'a Unix archive starting with !<arch>\\n whose members each carry a 60-byte ASCII header and even-offset alignment; used for .deb packages and .a static libraries'),
    ('Debian package', 'a .deb software package built as an ar archive holding debian-binary, a control.tar.* metadata archive and a data.tar.* file archive in that order'),
    ('maintainer script', 'an executable script (preinst, postinst, prerm or postrm) inside a .deb package\'s control archive that dpkg runs during installation, upgrade or removal'),
    ('Compound File Binary', 'Microsoft\'s container format (signature D0 CF 11 E0 A1 B1 1A E1) that stores a sector-based file system of storages and streams inside one file; used by .msi installers and older Office files'),
    ('UDIF', 'Apple\'s Universal Disk Image Format for .dmg files, storing compressed disk chunks mapped by an XML property list referenced from a trailer at the end'),
    ('koly trailer', 'the 512-byte big-endian record at the very end of a compressed .dmg image that points to its data fork and XML property list'),
    ('static library', 'an ar archive (.a) bundling compiled object files (.o) and a symbol table so the linker can copy only the code a program uses'),
    ('overlay', 'extra bytes appended after a format\'s logical end (such as after a PNG\'s IEND chunk or JPEG\'s FF D9), ignored by normal readers'),
    ('header-footer carving', 'recovering a file by copying from a start signature to a matching end signature without checking the internal structure'),
    ('object validation', 'parsing a carved candidate\'s structure and verifying checksums to separate real files from chance signature matches'),
    ('fragmentation', 'storing one file across separated blocks on disk, which breaks contiguous file carving'),
    ('HEIF', 'High Efficiency Image File Format: a still-image container built on ISO Base Media File Format boxes, holding items such as photos, thumbnails, grids and Exif metadata'),
    ('HEIC', 'a HEIF image encoded with HEVC (H.265), using brands such as heic or heix; Apple calls it the default image format for Apple devices'),
    ('AVIF', 'a HEIF image encoded with AV1, using the avif brand and av01 item type'),
    ('ISOBMFF', 'ISO Base Media File Format: the box-based container shared by MP4, MOV, HEIF and AVIF'),
    ('primary item', 'the item ID named in a HEIF or AVIF file\'s pitm box as the main image to display'),
    ('item location', 'the iloc table entry giving each item\'s byte offset and length inside a HEIF or AVIF file'),
]

CHAPTER = chapter('formats', 'File Formats',
                  'What is inside a file: numbers, character sets, magic signatures and chunks, real files byte by byte, the formats macOS is made of, software packages and installers, how a JPEG stores a photo, HEIC and AVIF image boxes, what metadata travels with a photo, one file that is a PNG, a PDF and a ZIP at once, and finding files by carving',
                  'computers', 190,
                  ['Explain a file as a grid or list of numbers plus an agreement, and recognise mojibake and its cause',
                   'Identify a file by its signature and explain why the name and extension do not decide its type',
                   'Walk a chunked (type-length-value) format such as PNG by hand and in Python, and say why ZIP and PDF are read from the end',
                   'Find the signature, CPU and entry point in ELF, Mach-O and PE headers',
                   'Explain how JPEG stores a photo (YCbCr, 8 × 8 blocks, DCT, quantisation) and how WAV, MP3, MP4, tar and .docx are built',
                   'Trace how a HEIF/ISOBMFF photo finds its main picture through pitm, iinf/infe, iprp, iref (for tiled grid photos) and iloc, instead of reading straight from a scan header like JPEG',
                   'Explain what HEIC and AVIF share (the ISO box container and item layout) and where they differ (brands, item type, codec configuration box, patent licensing and browser support)',
                   'Find the metadata in a photo (Exif tags, GPS, thumbnail) and in other formats, and remove it before sharing',
                   'Recognise the file formats macOS is made of and look inside each with the right tool',
                   'Explain how DEB (ar plus two tar archives) and MSI (Compound File Binary) bundle files, metadata and installer actions, how a DMG (UDIF with a koly trailer at the end) wraps a compressed disk image, and compare them with xar (.pkg) and APK',
                   'Read a .deb package\'s ar headers, alignment pad byte and gzip-compressed control and data archives by hand, and explain why an installer\'s scripts can run with elevated privileges',
                   'Build and explain a polyglot',
                   'Explain why header-footer carving produces false positives and misses on embedded markers (such as an Exif thumbnail before the main JPEG scan), and use format structure and checksums to validate a carved file',
                   'Explain why fragmented files defeat contiguous carving, and distinguish an overlay after a format\'s logical end from a file cut short'],
                  blocks, terms, level='intermediate', part='found', file='02a-formats.gm',
                  needs=['computers', 'py-basics', 'py-modules'],
                  summary=['A file is a numbered row of bytes. A format is the agreement that says what those bytes mean, and a reader that follows it.',
                           'A text file does not name its character set. The wrong table turns UTF-8 café into mojibake.',
                           'Readers look at the signature, not the file name. Most binary formats then use type, length and value, so a reader can skip a piece it does not know.',
                           'ZIP and PDF are read from the end. JPEG throws data away when it shrinks the colour and when it rounds after dividing the DCT weights.',
                           'HEIC and AVIF wrap compressed photos as items inside ISO boxes; meta points to the picture through pitm, iinf, iprp, iref (for grids) and iloc.',
                           'DEB and MSI bundle metadata and install-time actions with the payload, while a DMG wraps a compressed disk image; read a package safely before running it.',
                           'One file can be a PNG, a PDF and a ZIP at once, because those readers start in different places and skip what they do not understand.',
                           'Carving searches raw bytes by signature when metadata is missing; walk the format and check CRCs to avoid false matches, and remember that fragmentation defeats contiguous carving.'])
