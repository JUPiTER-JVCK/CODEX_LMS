from more import *

blocks = [
    P('Every file format in this book has a reference sheet with an interactive byte map, built-in samples, a reading tour, a specification summary, questions and answers, and ImHex patterns where available. Sound, picture, video and compression formats live at the ends of [Sound](#sound/sound-files), [Digital Images](#images/picture-files), [Video](#video/video-files) and [Codes](#codes/codec-files). This chapter holds the remaining eighty-eight formats across eight shelves, plus an index to jump to any of the 135 formats in the book. For static byte-by-byte posters and thirteen guided explorer labs, see [Poster Gallery](#posters).'),

    H2('Find a format', 'find'),
    P('Filter by name, extension or group to jump straight to any format sheet across the book, or open one of the seven general articles below under Reading for all formats.'),
    INDEX('Search all 135 file formats by name, extension or category, or read the general articles that apply across formats.'),

    H2('Archives and disc images', 'archives'),
    P('Nine formats pack files into a single archive or optical disc image. [File Formats](#formats/direction) explains why ZIP is read from the end and [everyday formats](#formats/everyday) introduces tar; Format Explorer also has interactive labs for [7-Zip](#posters/explorer-sevenzip) and [ISO 9660](#posters/explorer-iso), plus a layout guide for [UDF](#posters/explorer-udf). Pick any format below to inspect its headers, directories and samples.'),
    TABLE(['Group', 'Formats', 'How entries are stored and indexed'], [
        ['Archives', 'ZIP, tar, 7-Zip, RAR, CAB, CPIO, ZIM', 'End central directory (ZIP), 512-byte octal blocks (tar), end-indexed coder chains (7-Zip), varint blocks (RAR), folders of data blocks (CAB), sequential entries with ASCII hex headers (CPIO), or cluster/blob indexes with MD5 (ZIM)'],
        ['Disc images', 'ISO 9660, UDF', '2048-byte sectors with volume descriptors and path tables (ISO 9660), or anchor and partition descriptors (UDF)'],
    ]),
    SHELF('file-reference#archives', about='Open any of the nine archive and disc-image formats to inspect its bytes, samples, reading tour, specification, questions and patterns.'),

    H2('Documents', 'documents'),
    P('Six document formats cover fixed-layout pages, Office Open XML packages and text markup. [File Formats](#formats/anatomy) walks through PDF objects and cross-reference tables, and [XML](#xml/compare) compares Office XML with other markup formats. Pick any format below to inspect its structure byte by byte.'),
    TABLE(['Group', 'Formats', 'Container and structure'], [
        ['Pages', 'PDF, EPS', 'Indirect objects, dictionaries, streams, cross-reference table or stream and %%EOF (PDF), or DSC comments around PostScript drawing commands (EPS)'],
        ['Office', 'DOCX, XLSX, PPTX', 'ZIP packages of XML parts ([Content_Types].xml, relationships, document/workbook/presentation XML and media)'],
        ['Text', 'RTF', 'Nested brace groups with control words, a font table and plain ASCII text'],
    ]),
    SHELF('file-reference#documents', about='Open any of the six document formats to inspect its bytes, samples, reading tour, specification, questions and patterns.'),

    H2('Data, packets, keys and models', 'data'),
    P('Seventeen formats store tables, translations, network captures, keys, serialised data and AI model weights. The book teaches columnar storage in [Database Engine](#db-engine/columns), packet captures in [Wireshark](#wireshark/lab), certificates in [PKI and Certificates](#crypto-pki/x509), and model weights in [AI Inference](#ai-inference/gguf) and [Fine-Tuning and LoRA](#ai-train/lora). Pick any format below to inspect its bytes. For Pickle, **read it, do not run it or load it**; for the throwaway OpenSSH key, **never use it**.'),
    TABLE(['Group', 'Formats', 'Layout and records'], [
        ['Tables', 'SQLite, dBASE DBF, Parquet, InfluxDB TSM', 'B-tree pages (SQLite), 32-byte header and fixed records (DBF), column pages and Thrift footer (Parquet), or CRC-checked time-series blocks (TSM)'],
        ['Texts, packets and keys', 'gettext MO, PCAP / pcapng, X.509 / PEM, ASN.1, OpenSSH key', 'String offset tables (MO), timestamped packet blocks (PCAP/pcapng), PEM-armoured ASN.1 DER trees (X.509), canonical DER TLV records (ASN.1), or openssh-key-v1 public and private blobs (OpenSSH key)'],
        ['Serialisation', 'Protocol Buffers, BSON, MessagePack, Bencode, Binary plist, Pickle', 'Schema-based varint/LEN tags (Protobuf), length-prefixed typed documents (BSON), single-byte fix* tags (MessagePack), ASCII d/i/l/e tokens (Bencode), indexed object table and trailer (Binary plist), or stack VM opcodes (Pickle)'],
        ['AI models', 'GGUF, Safetensors', 'Key-value metadata and quantised tensor table (GGUF), or JSON header with tensor shapes and byte offsets (Safetensors)'],
    ]),
    SHELF('file-reference#data', about='Open any of the seventeen table, packet, key, serialisation or AI model formats to inspect its bytes, samples, reading tour, specification, questions and patterns.'),

    H2('Programs and packages', 'programs'),
    P('Sixteen formats carry compiled code, object files, bytecode, installable packages or firmware images. [File Formats](#formats/executables) and [macOS formats](#formats/mac-formats) introduce ELF, PE and Mach-O, and Format Explorer also has an interactive lab for [Java class](#posters/explorer-class) files. Every program, package and firmware sample here is for inspection only: **read it, do not run it** (and for UF2, **do not flash it**).'),
    TABLE(['Group', 'Formats', 'What the container holds'], [
        ['Programs', 'ELF, Mach-O, PE / EXE', 'Headers, segments or load commands, section tables, symbols, imports and signatures'],
        ['Before linking', 'COFF object, ar archive', 'Unlinked sections, relocations and symbol tables (COFF), or 60-byte text headers around object members (ar)'],
        ['Virtual machines', 'WebAssembly, Java class, PYC, DEX', 'LEB128-sized sections (Wasm), constant pool and bytecode (Java class), CPython header and marshalled code object (PYC), or Dalvik identifier tables and map list (DEX)'],
        ['Packages', 'APK, Debian package, MSI, DMG, RPM', 'Signed ZIP (APK), ar of tar members (deb), Compound File Binary tables (MSI), UDIF trailer (DMG), or lead, digest headers and gzip cpio payload (RPM)'],
        ['Firmware', 'Intel HEX, UF2', 'ASCII hex records with addresses and checksums (Intel HEX), or 512-byte self-contained flashing blocks with family ID (UF2)'],
    ]),
    SHELF('file-reference#programs', about='Open any of the sixteen program, object, bytecode, package or firmware formats to inspect its bytes, samples, reading tour, specification, questions and patterns. Read program samples; do not run them or flash them.'),

    H2('Fonts', 'fonts'),
    P('Four font formats wrap scalable glyph outlines in sfnt table directories for desktop use or compressed delivery on the web. Pick any format below to inspect its directory entries, outlines and compression byte by byte.'),
    TABLE(['Group', 'Formats', 'Outline and wrapper structure'], [
        ['Desktop fonts', 'TrueType, OpenType', 'sfnt directory with quadratic glyf/loca outlines (TrueType), or OTTO directory with CFF charstrings (OpenType)'],
        ['Web fonts', 'WOFF, WOFF2', 'Per-table zlib wrapper with original checksums (WOFF), or compact UIntBase128 directory with one Brotli stream (WOFF2)'],
    ]),
    SHELF('file-reference#fonts', about='Open any of the four font formats to inspect its bytes, samples, reading tour, specification, questions and patterns.'),

    H2('Disks and system files', 'disks'),
    P('Eleven formats describe disk partitions, virtual disks, file-system headers and operating-system artefacts. [Memory and Disk Forensics](#forensics/partitions) teaches partition maps, `mmls` and `fsstat`, [inodes and the MFT](#forensics/inode) explains how Unix inodes and NTFS Master File Table records locate file bytes, [Inside the Operating System](#os-internals/files) covers how names point to files, and [P01: What Is Really on This USB Stick?](#itp-magic/dsstore) inspects `.DS_Store` in a case. Pick any format below to inspect its headers and synthetic samples byte by byte.'),
    TABLE(['Group', 'Formats', 'Headers and structures'], [
        ['Partitions and virtual disks', 'MBR, VHD', '512-byte LBA 0 partition table with 0x55 0xAA (MBR), or big-endian 512-byte conectix footer with one’s-complement checksum (VHD)'],
        ['File systems', 'FAT32, exFAT, ext4, NTFS, APFS', 'BPB and FSInfo sectors (FAT32), 64-bit boot sector with power-of-two shifts (exFAT), superblock at offset 1024 with 0xEF53 (ext4), VBR and USA-protected FILE records in $MFT (NTFS), or NXSB container superblock with Fletcher-64 checksum (APFS)'],
        ['System files', 'EVTX, LNK, .DS_Store, thumbcache', '64 KiB CRC32-checked chunks with BinXML events (EVTX), 76-byte ShellLinkHeader with LinkInfo and UTF-16LE strings (LNK), Bud1 buddy allocator and DSDB B-tree (.DS_Store), or CMMM entries with CRC-64 checksums and embedded thumbnails (thumbcache)'],
    ]),
    SHELF('file-reference#disks', about='Open any of the eleven disk, file-system or system-file formats to inspect its bytes, samples, reading tour, specification, questions and patterns.'),

    H2('3D models', 'models'),
    P('Seven formats represent 3D geometry, materials and scenes, from plain-text triangle lists to binary scene graphs. Pick any format below to inspect its vertices, chunks, nodes or buffer views byte by byte.'),
    TABLE(['Group', 'Formats', 'How geometry and scenes are encoded'], [
        ['Text and triangles', 'OBJ, STL', 'Line-oriented vertex and face statements (OBJ), or binary/ASCII triangle normals and vertices without units (STL)'],
        ['Scenes', 'glTF, FBX, Blender, 3DS, Granny 3D', 'JSON and BIN chunks (glTF), typed node trees (FBX), DNA-described memory blocks (Blender), nested ID/length chunks (3DS), or CRC-checked section tables (Granny 3D)'],
    ]),
    SHELF('file-reference#models', about='Open any of the seven 3D model and scene formats to inspect its bytes, samples, reading tour, specification, questions and patterns.'),

    H2('Game data', 'games'),
    P('Eighteen classic and modern game formats pack levels, sprites, 3D meshes and resource archives. They show the same building blocks: headers, offset tables, hash directories and tagged trees. Each packs them into a compact, real-world design. Pick any format below to inspect its bytes.'),
    TABLE(['Group', 'Formats', 'Structure'], [
        ['Doom and Quake', 'Doom WAD, Quake PAK, Quake MDL, Quake II MD2', 'Lump directories (WAD, PAK) and palette-indexed or byte-compressed frame meshes (MDL, MD2)'],
        ['Minecraft', 'Minecraft NBT, Minecraft region', 'Recursive typed named tags (NBT) stored in 4096-byte sector tables (MCA/MCR)'],
        ['Maps and sprites', 'Warcraft II PUD, Heroes of Might and Magic BMP, Heroes of Might and Magic AGG', 'Four-character map sections (PUD), 6-byte indexed sprites (HoMM2 BMP), and hashed resource tables (AGG)'],
        ['Archives', 'Dune II PAK, Fallout DAT, Fallout 2 DAT, FTL DAT, Gran Turismo VOL, Saints Row 2 VPP_PC', 'Offset tables, directory trees, 2048-byte block indices and zlib or LZSS streams'],
        ['Engines', 'RenderWare binary stream, Allegro DAT, Heaps PAK', 'Version-stamped nested chunks (RenderWare), property-tagged objects (Allegro), or Adler-32 verified resource trees (Heaps)'],
    ]),
    SHELF('file-reference#games', about='Open any of the eighteen game-data formats to inspect its bytes, samples, reading tour, specification, questions and patterns.'),

    CHECK('file-reference-check', 'Check: headers, containers and signatures',
          Q('Why does a ZIP reader start from the end of the file rather than byte 0?',
            [('The End of Central Directory record at the end locates the full directory of entries', True),
             ('Individual local headers omit the compressed size until the end of the archive stream', False),
             ('Checksum trailers stored after the final file carry the only list of member filenames', False)],
            'Reading from the end lets a reader find the central directory even when a stub or script sits in front of the archive.'),
          Q('What do DOCX, XLSX, PPTX and APK files share at the container level?',
            [('All four are ZIP archives containing named parts arranged in a fixed directory layout', True),
             ('All four are tar archives storing 512-byte headers followed by padded member payloads', False),
             ('All four are Compound File Binary files split into sector chains and storage streams', False)],
            'Office Open XML documents and Android packages are structured ZIP archives with specific entry names.'),
          Q('What rule applies to the compiled program samples in this reference?',
            [('Inspect them statically in the byte map; do not execute them', True),
             ('Run them inside a local terminal first to inspect their output', False),
             ('Execute them inside a debugger to verify their entry address', False)],
            'Inspect executable and package samples statically in the viewer: never run unfamiliar binaries.')),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Every format on these shelves is built from the same handful of ideas: magic numbers, length-prefixed records, offset tables, trees and checksums. Continue to [Codes: Shorter, Safer, Repairable](#codes) to see how compression and error detection work inside those payloads, or jump back to [File Formats](#formats) for the lessons behind the layouts.'),
]

CHAPTER = chapter('file-reference', 'File Reference: Every Format, Byte by Byte',
                  'Quick reference to 135 file formats, with interactive byte maps, samples, specifications and reading.', 'formats', 55,
                  ['Locate any of the 135 file formats by name, extension or category',
                   'Compare how archives, documents, tables, serialisation, executables, fonts, disks, 3D models and game data frame their bytes',
                   'Inspect binary samples statically with byte maps, reading tours and specifications'],
                  blocks, [
                      ('central directory', 'the index at the end of a ZIP archive that lists every member, its offset and its metadata'),
                      ('Named Binary Tag (NBT)', 'Minecraft’s recursive tree of typed, named binary tags'),
                  ],
                  part='algo', file='0321-file-reference.gm',
                  needs=['formats'],
                  summary=[
                      'This chapter holds eighty-eight file-format reference sheets across eight shelves (archives, documents, data, programs, fonts, disks, 3D models and game data) and indexes all 135 formats across the book.',
                      'The seven general articles that apply across formats live once under Reading for all formats in the index.',
                      'Program, package, firmware and pickle samples are for static inspection only: read them in the byte map, do not run, load or flash them.',
                  ])
