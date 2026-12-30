# Reference sections for `file-reference`

Chapter: File Reference: Every Format, Byte by Byte (**new**). Generated from `packages/anatomy` on 29 December 2026.

## Archives and disc images · `#file-reference/archives`

6 formats staged, 3 to write.

| Group | Format | Key | Samples | Questions | The book teaches it in | Posters |
| --- | --- | --- | ---: | ---: | --- | --- |
| Archives | ZIP | `zip` | 6 | 10 | `formats#direction`, `formats#polyglots`, `sec-files#differential`, `sec-files#zipslip` | `zip` |
| Archives | tar | `tar` | 4 | 8 | `formats#everyday`, `files#archives` | `tar` |
| Archives | 7-Zip | `sevenzip` | 6 | 7 | – | `7zip` |
| Archives | RAR | `rar` | 4 | 5 | – | `rar`, `rar14`, `rar4`, `rar5` |
| Disc images | ISO 9660 | `iso` | 3 | 10 | `formats#magic` | – |
| Disc images | UDF | `udf` | 5 | 7 | – | – |

**To write:** CAB, CPIO, ZIM.

<details><summary>What each sheet shows, and where to check it</summary>

**ZIP** · .zip, .jar, .epub, .odt. Archive with a local header before each file and a central directory at the end.

- Specification: [PKWARE APPNOTE.TXT](https://pkware.cachefly.net/webdocs/casestudies/APPNOTE.TXT)
- Samples: Stored + deflated (259 bytes); Encrypted (ZipCrypto) (219 bytes); Streamed (data descriptor) (207 bytes); UTF-8 names + comment (350 bytes); ZIP64 local header (460 bytes); Script in front (176 bytes)

**tar** · .tar. Uncompressed archive of 512-byte blocks: a header per entry with octal fields and a checksum, followed by the file data.

- Specification: [POSIX.1-2017 pax – ustar Interchange Format](https://pubs.opengroup.org/onlinepubs/9699919799/utilities/pax.html#tag_20_92_13_06), [GNU tar header format](https://www.gnu.org/software/tar/manual/html_node/Standard.html)
- Samples: ustar: directory, file, link (4,096 bytes); ustar prefix (long path) (2,048 bytes); GNU long name (3,072 bytes); PAX long name (3,072 bytes)

**7-Zip** · .7z. 7-Zip archive: a 32-byte signature header with the offset, size and CRC of the header at the end, the packed streams, then the header: pack info, folders with their coder chains (LZMA2, LZMA, BCJ, AES...), unpack sizes, substreams and the file list with names, times and attributes.

- Specification: [7zFormat.txt](https://github.com/ip7z/7zip/blob/main/DOC/7zFormat.txt)
- Samples: LZMA2, plain header (236 bytes); Copy (no compression) (254 bytes); BCJ2, four packed streams (488 bytes); Encoded header (default) (368 bytes); AES-256, encrypted header (254 bytes); Folders and an empty file (241 bytes)

**RAR** · .rar. RAR archive: the signature, then blocks, each with a header CRC, size, type and flags. RAR 5 uses variable-length integers: a main header, file headers (flags, sizes, attributes, time, data CRC, compression, host OS, name) followed by the packed data, service headers and an end block. RAR 4 block headers are mapped too.

- Specification: [RAR 5.0 archive format](https://www.rarlab.com/technote.htm)
- Samples: RAR 5: folder and two files (164 bytes); RAR 5, one stored file (82 bytes); RAR 5 with an extra area (90 bytes); RAR 4 (2.9 format) (207 bytes)

**ISO 9660** · .iso, .img. ISO 9660 disc image: 2048-byte sectors. A 32 KiB system area, volume descriptors from sector 16 (primary, Joliet, El Torito boot record, terminator), L and M path tables, directory records with Rock Ridge entries, and file data on sector boundaries.

- Specification: [ECMA-119](https://ecma-international.org/publications-and-standards/standards/ecma-119/), [IEEE P1281 draft (SUSP)](https://web.archive.org/web/20170404132301/http://www.ymi.com/ymi/sites/default/files/pdf/Systems%20Use%20P1281.pdf), [IEEE P1282 draft (Rock Ridge)](https://web.archive.org/web/20160303170142/http://www.ymi.com/ymi/sites/default/files/pdf/Rockridge.pdf), [hybrid images](https://wiki.syslinux.org/wiki/index.php?title=Isohybrid)
- Samples: ISO 9660 + Joliet (59,392 bytes); Plain ISO 9660 (49,152 bytes); Bootable (El Torito) (55,296 bytes)

**UDF** · .udf, .iso, .img. UDF disc image with no ISO 9660 part: the volume recognition sequence (BEA01, NSR02 or NSR03, TEA01), the anchor in sector 256, and the main and reserve volume descriptors with their checksums. From there the partition, the file set, the file entries, directories and file data are mapped by name. Metadata, virtual and sparable partitions are followed through their tables, for sectors of 512 to 4096 bytes.

- Specification: [ECMA-167](https://ecma-international.org/publications-and-standards/standards/ecma-167/), [UDF 2.01](https://ecma-international.org/wp-content/uploads/ECMA_TR-112-4_1st_edition_december_2023.pdf)
- Samples: UDF 2.01, one partition (132,096 bytes); UDF 1.02, file cases (132,096 bytes); UDF 2.50, metadata partition (132,096 bytes); UDF 1.50, virtual partition (137,216 bytes); UDF 2.01, sparable partition (132,096 bytes)

</details>

## Documents · `#file-reference/documents`

4 formats staged, 2 to write.

| Group | Format | Key | Samples | Questions | The book teaches it in | Posters |
| --- | --- | --- | ---: | ---: | --- | --- |
| Pages | PDF | `pdf` | 5 | 8 | `formats#direction`, `formats#anatomy` | `pdf101` |
| Office | DOCX | `docx` | 4 | 4 | `formats#everyday`, `xml#compare` | `docx`, `wordml` |
| Office | XLSX | `xlsx` | 4 | 4 | – | – |
| Office | PPTX | `pptx` | 3 | 4 | – | – |

**To write:** RTF, EPS.

<details><summary>What each sheet shows, and where to check it</summary>

**PDF** · .pdf. PDF document: header and binary marker, indirect objects with dictionaries and streams, cross-reference table entries checked against object offsets, trailer, startxref and %%EOF.

- Specification: [ISO 32000-2 (PDF 2.0)](https://pdfa.org/resource/iso-32000-pdf/), [ISO 32000-1 (PDF 1.7)](https://opensource.adobe.com/dc-acrobat-sdk-docs/pdfstandards/PDF32000_2008.pdf)
- Samples: Classic xref table (822 bytes); Object and xref streams (862 bytes); Linearized (fast web view) (1,442 bytes); AES-256 encrypted (1,746 bytes); Incremental update (1,025 bytes)

**DOCX** · .docx, .docm, .dotx. Word document (Office Open XML): a ZIP package of XML parts. Each local header, name and compressed part is mapped and named: [Content_Types].xml, the relationships, word/document.xml with the body, styles, settings, theme and the core and app properties.

- Specification: [ECMA-376 Office Open XML](https://ecma-international.org/publications-and-standards/standards/ecma-376/), [ZIP APPNOTE](https://pkware.cachefly.net/webdocs/casestudies/APPNOTE.TXT)
- Samples: Document with theme and properties (3,531 bytes); Minimal (3 parts) (996 bytes); Stored (no compression) (1,497 bytes); With a review comment (1,656 bytes)

**XLSX** · .xlsx, .xlsm, .xltx. Excel workbook (Office Open XML): a ZIP package of XML parts. The map names each part: the workbook with its sheet list, one XML part per worksheet, shared strings, styles, theme, relationships and properties.

- Specification: [ECMA-376 Office Open XML](https://ecma-international.org/publications-and-standards/standards/ecma-376/)
- Samples: Workbook with styles and theme (4,889 bytes); Minimal, inline strings (1,637 bytes); Shared strings (1,908 bytes); Two sheets (1,962 bytes)

**PPTX** · .pptx, .pptm, .potx. PowerPoint presentation (Office Open XML): a ZIP package of XML parts. The map names each part: presentation.xml with the slide list, every slide, layout and master, the theme, media, relationships and properties.

- Specification: [ECMA-376 Office Open XML](https://ecma-international.org/publications-and-standards/standards/ecma-376/)
- Samples: Saved by PowerPoint (28,201 bytes); Minimal, one slide (4,425 bytes); Three slides (6,134 bytes)

</details>

## Data, packets, keys and models · `#file-reference/data`

9 formats staged, 9 to write.

| Group | Format | Key | Samples | Questions | The book teaches it in | Posters |
| --- | --- | --- | ---: | ---: | --- | --- |
| Tables | SQLite | `sqlite` | 5 | 12 | `db-engine`, `sql#real` | – |
| Tables | dBASE DBF | `dbf` | 4 | 5 | – | – |
| Tables | Parquet | `parquet` | 5 | 8 | `db-engine#columns` | – |
| Tables | InfluxDB TSM | `tsm` | 3 | 5 | – | – |
| Texts, packets and keys | gettext MO | `mo` | 4 | 6 | – | – |
| Texts, packets and keys | PCAP / pcapng | `pcap` | 5 | 8 | `formats#anatomy`, `wireshark#lab` | – |
| Texts, packets and keys | X.509 / PEM | `x509` | 5 | 7 | `crypto-pki#x509` | `asn1` |
| AI models | GGUF | `gguf` | 5 | 7 | `ai-inference#gguf` | – |
| AI models | Safetensors | `safetensors` | 5 | 7 | `ai-train#lora`, `ai-security#supply` | – |

**To write:** PCAPNG, ASN1, Protocol Buffers, BSON, MSGPACK, BENCODE, Binary plist, PICKLE, OPENSSH.

<details><summary>What each sheet shows, and where to check it</summary>

**SQLite** · .sqlite, .sqlite3, .db. SQLite 3 database: 100-byte header, b-tree pages with cell pointers, cells, records and column values, overflow chains, freelist trunk and leaf pages, pointer-map pages.

- Specification: [Database File Format](https://www.sqlite.org/fileformat.html)
- Samples: Tables with a freelist (4,096 bytes); WAL mode (1,024 bytes); Auto-vacuum (pointer map) (2,048 bytes); UTF-16LE text (1,024 bytes); Index and overflow pages (3,072 bytes)

**dBASE DBF** · .dbf. dBASE and FoxPro DBF table: a 32-byte header with the version, last update date, record count, header and record lengths and language driver, 32-byte column descriptors ended by 0x0D, the Visual FoxPro database backlink, then fixed-length records that each start with a deletion flag and hold typed column values.

- Specification: [dBASE III PLUS / dBASE IV table file structure (Xbase file format description)](https://www.clicketyclick.dk/databases/xbase/format/dbf.html), [Microsoft Visual FoxPro: Table File Structure (.dbc, .dbf, .frx, .lbx, .mnx, .pjx, .scx, .vcx)](https://learn.microsoft.com/en-us/previous-versions/visualstudio/foxpro/st4a0s68(v=vs.80)), [Microsoft Visual FoxPro: RECCOUNT( ) Function](https://learn.microsoft.com/en-us/previous-versions/ctf3dt6d(v=vs.90))
- Samples: dBASE III, 3 records (202 bytes); Visual FoxPro (479 bytes); dBASE IV with memo (252 bytes); Empty table (98 bytes)

**Parquet** · .parquet. Apache Parquet file (.parquet): a table stored column by column, with row groups, compressed pages and a Thrift footer at the end that holds the schema. Every field of the footer, the page headers, column and offset indexes and Bloom filters is named, page checksums are compared, and values are shown for pages that are not compressed. Files with an encrypted footer (PARE) are read as far as they can be without the key.

- Specification: [Apache Parquet format](https://github.com/apache/parquet-format), [parquet.thrift](https://github.com/apache/parquet-format/blob/master/src/main/thrift/parquet.thrift), [Encodings](https://github.com/apache/parquet-format/blob/master/Encodings.md), [Modular encryption](https://github.com/apache/parquet-format/blob/master/Encryption.md), [Thrift compact protocol](https://github.com/apache/thrift/blob/master/doc/specs/thrift-compact-protocol.md)
- Samples: Eight orders (1,667 bytes); Lists, maps and types (3,085 bytes); Encrypted (2,272 bytes); One changed byte (1,667 bytes); Cut short (380 bytes)

**InfluxDB TSM** · .tsm. InfluxDB TSM storage file: magic and version, data blocks with a checked CRC-32, block type and the encoding of each timestamp and value section, the key index with time ranges, and the footer.

- Specification: [InfluxDB storage engine and the Time-Structured Merge Tree](https://docs.influxdata.com/influxdb/v1/concepts/storage_engine/), [tsm1 source (writer.go, encoding.go)](https://github.com/influxdata/influxdb/tree/1.8/tsdb/engine/tsm1)
- Samples: Float + integer series (185 bytes); Boolean + string series (176 bytes); Two blocks, uncompressed (190 bytes)

**gettext MO** · .mo, .gmo. GNU gettext compiled message catalog: a 28-byte header with the magic in either byte order, the string count and the table offsets, two tables of length and offset pairs, a hash table of string indexes, then the NUL-terminated msgids and translations, the PO header among them.

- Specification: [The Format of GNU MO Files](https://www.gnu.org/software/gettext/manual/html_node/MO-Files.html), [msgfmt Invocation](https://www.gnu.org/software/gettext/manual/html_node/msgfmt-Invocation.html)
- Samples: English to Turkish, little-endian (342 bytes); Big-endian (342 bytes); Plural forms (360 bytes); No hash table (322 bytes)

**PCAP / pcapng** · .pcap, .pcapng, .cap. A PCAP file is a recording of network packets, as tcpdump and Wireshark save it: a 24-byte header, then each packet with its time and size. The newer pcapng format is a chain of blocks that also holds interfaces, comments and host names. Both are read here, with the Ethernet, IPv4, IPv6, TCP, UDP, ICMP, ARP and DNS headers inside the packets.

- Specification: [PCAP Capture File Format (draft-ietf-opsawg-pcap)](https://datatracker.ietf.org/doc/draft-ietf-opsawg-pcap/), [pcapng (draft-ietf-opsawg-pcapng)](https://datatracker.ietf.org/doc/draft-ietf-opsawg-pcapng/), [link types (draft-ietf-opsawg-pcaplinktype)](https://datatracker.ietf.org/doc/draft-ietf-opsawg-pcaplinktype/), [tcpdump.org link types](https://www.tcpdump.org/linktypes.html)
- Samples: A web request (1,081 bytes); pcapng, IPv6 (1,000 bytes); Nanoseconds, big-endian (348 bytes); SnapLen 60 (936 bytes); Cut short (700 bytes)

**X.509 / PEM** · .crt, .cer, .pem, .der, .key, .csr, .p8. X.509 certificates and PEM keys: the PEM armour, then every ASN.1 DER element mapped back to its base64 characters; version, serial, issuer, validity, subject, public key, extensions and signature, with the key type and size, the curve, the signature hash and the encryption of private keys (PBES2 or legacy DEK-Info) named.

- Specification: [RFC 5280 – X.509 certificate profile](https://www.rfc-editor.org/rfc/rfc5280), [RFC 7468 – PEM textual encodings](https://www.rfc-editor.org/rfc/rfc7468), [ITU-T X.690 – DER](https://www.itu.int/rec/T-REC-X.690), [RFC 5958 – PKCS#8 private keys](https://www.rfc-editor.org/rfc/rfc5958), [RFC 8017 – PKCS#1 RSAPrivateKey](https://www.rfc-editor.org/rfc/rfc8017)
- Samples: EC certificate (PEM) (802 bytes); RSA certificate (DER) (885 bytes); Chain: leaf and CA (1,376 bytes); Certificate request (CSR) (485 bytes); Ed25519 private key (119 bytes)

**GGUF** · .gguf. GGUF model file (.gguf): the format of llama.cpp, Ollama and LM Studio, with the metadata, the tensor list and the weights, usually quantized, in one file. The page lists every metadata key, names the type of each tensor, such as Q4_K or Q8_0, and checks that its size and offset fit. Versions 1 to 3 and big-endian files are read.

- Specification: [GGUF](https://github.com/ggml-org/ggml/blob/master/docs/gguf.md), [gguf.cpp](https://github.com/ggml-org/llama.cpp/blob/master/ggml/src/gguf.cpp), [ggml.h](https://github.com/ggml-org/llama.cpp/blob/master/ggml/include/ggml.h), [ggml-common.h](https://github.com/ggml-org/llama.cpp/blob/master/ggml/src/ggml-common.h), [llama.h](https://github.com/ggml-org/llama.cpp/blob/master/include/llama.h)
- Samples: Tiny llama model (3,936 bytes); All value types (1,088 bytes); Big-endian (288 bytes); Version 1 (256 bytes); Without the weights (1,216 bytes)

**Safetensors** · .safetensors. Safetensors file (.safetensors): the weights of an AI model as named tensors, with a JSON header that gives the type, shape and offsets of each one. Language models, Stable Diffusion checkpoints and LoRA files use it. The page lists every tensor and the metadata, and checks that sizes match and no bytes are left over.

- Specification: [Safetensors, Format](https://github.com/huggingface/safetensors#format), [tensor.rs](https://github.com/huggingface/safetensors/blob/main/safetensors/src/tensor.rs)
- Samples: Four tensors (1,488 bytes); LoRA names (586 bytes); Other types (436 bytes); Hidden bytes (216 bytes); Cut short (1,000 bytes)

</details>

## Programs and packages · `#file-reference/programs`

11 formats staged, 5 to write.

| Group | Format | Key | Samples | Questions | The book teaches it in | Posters |
| --- | --- | --- | ---: | ---: | --- | --- |
| Programs | ELF | `elf` | 5 | 10 | `formats#executables`, `itp-binary#formats`, `re-malware#opening` | `elf101` |
| Programs | Mach-O | `macho` | 6 | 11 | `formats#executables`, `formats#mac-formats`, `itp-binary#formats` | `macho101`, `macho`, `macho64`, `machoppc`, `machoppc64`, `fatmacho` |
| Programs | PE / EXE | `pe` | 5 | 10 | `formats#executables`, `itp-binary#formats` | `pe101`, `pe102`, `exe`, `exestub`, `te` |
| Before linking | COFF object | `coff` | 6 | 6 | – | – |
| Before linking | ar archive | `ar` | 6 | 7 | – | `ar` |
| Virtual machines | WebAssembly | `wasm` | 5 | 8 | `formats#anatomy`, `codes#framing` | `wasm` |
| Virtual machines | Java class | `class` | 5 | 11 | – | `class`, `class101` |
| Packages | APK | `apk` | 4 | 4 | – | – |
| Packages | Debian package | `deb` | 4 | 6 | – | – |
| Packages | MSI | `msi` | 3 | 5 | – | `cfb` |
| Packages | DMG | `dmg` | 4 | 4 | `system#disks`, `crypto-symmetric#mac` | – |

**To write:** PYC, DEX, RPM, INTEL HEX, UF2.

<details><summary>What each sheet shows, and where to check it</summary>

**ELF** · .elf, .so, .o, .out. Executable and object format of Linux and most Unix systems.

- Specification: [System V ABI / ELF specification](https://refspecs.linuxfoundation.org/elf/gabi4+/contents.html)
- Samples: Static x86-64 executable (344 bytes); Relocatable object (.o) (888 bytes); Shared library (.so) (1,704 bytes); 32-bit big-endian ARM object (908 bytes); AArch64 executable, one RWX segment (752 bytes)

**Mach-O** · .dylib, .bundle, .macho. macOS and iOS binaries, 64- and 32-bit, and universal (fat) files with every slice: Mach-O header, load commands, segments and sections, symbol and string tables, chained fixups and the embedded code signature.

- Specification: [Apple `mach-o/loader.h`](https://github.com/apple-oss-distributions/xnu/blob/main/EXTERNAL_HEADERS/mach-o/loader.h)
- Samples: Signed arm64 executable (16,872 bytes); Object file (.o) (616 bytes); x86-64 dynamic library (8,376 bytes); Static x86-64 executable (8,304 bytes); Universal (fat) file (1,728 bytes); 32-bit x86 executable (4,184 bytes)

**PE / EXE** · .exe, .dll, .sys, .efi, .scr. Windows executables and DLLs: MS-DOS header and stub, Rich header, COFF and optional headers, data directories, section table, imports and the image checksum.

- Specification: [Microsoft PE Format](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format)
- Samples: x64 console program (2,064 bytes); 32-bit (PE32) (3,072 bytes); DLL (2,560 bytes); GUI, fixed base, no ASLR (2,560 bytes); ARM64 (2,560 bytes)

**COFF object** · .obj, .o. COFF object file (.obj): what a compiler for Windows writes before linking, with sections, relocations, a symbol table and a string table. Import records and /bigobj objects are read too, section checksums are compared, and the Disassembly panel shows x86 and ARM64 code. It is not the Wavefront OBJ 3D model, which has the same extension.

- Specification: [PE Format, COFF object files, relocations, symbol table and import library format](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format), [winnt.h](https://learn.microsoft.com/en-us/windows/win32/api/winnt/)
- Samples: C for x64 (777 bytes); C++ for ARM64 (1,428 bytes); 32-bit, with debug info (2,122 bytes); /bigobj (853 bytes); Import record (43 bytes); Cut short (560 bytes)

**ar archive** · .a, .lib, .rlib, .ar. Static library or other Unix ar archive: object files one after another, each behind a 60-byte text header, with a symbol table that says which member defines each symbol. GNU, BSD and macOS, and Windows .lib tables are decoded and every entry is checked against the member headers; thin archives are read too.

- Specification: [ar(5) on FreeBSD](https://man.freebsd.org/cgi/man.cgi?query=ar&sektion=5), [Archive (Library) File Format in the PE specification](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format#archive-library-file-format), [llvm-ar](https://llvm.org/docs/CommandGuide/llvm-ar.html)
- Samples: GNU (Linux) (2,390 bytes); macOS (2,336 bytes); Windows .lib (1,864 bytes); Import library (1,616 bytes); Thin archive (418 bytes); Cut short (1,400 bytes)

**WebAssembly** · .wasm. WebAssembly binary module: the \0asm header, then every section (type, import, function, table, memory, global, export, start, element, datacount, code, data, tag, custom) with its id and LEB128 size, decoded entries, function signatures, typed references, constant init expressions, function bodies and the debug name section.

- Specification: [WebAssembly Core Specification, Binary Format](https://webassembly.github.io/spec/core/binary/index.html)
- Samples: Module with names (170 bytes); Relocatable object (.o) (401 bytes); Imported memory (116 bytes); Shared memory (threads) (203 bytes); 64-bit memory (memory64) (124 bytes)

**Java class** · .class. Java class file: magic, version (mapped to the Java release), every constant pool entry with resolved references, class flags, this/super class and interfaces, each field and method with its access flags and descriptor, and attributes such as Code, ConstantValue, LineNumberTable and SourceFile.

- Specification: [JVM Specification, Chapter 4: The class File Format](https://docs.oracle.com/javase/specs/jvms/se21/html/jvms-4.html)
- Samples: Class with debug info (1,123 bytes); Interface (156 bytes); Enum (780 bytes); Record (1,017 bytes); Abstract class, many modifiers (258 bytes)

**APK** · .apk. Android package: a ZIP archive with AndroidManifest.xml, classes.dex, resources.arsc and the META-INF v1 signature, plus the APK Signing Block before the central directory, mapped pair by pair (v2, v3, padding) with its size and magic.

- Specification: [APK Signature Scheme v2](https://source.android.com/docs/security/features/apksigning/v2), [v3](https://source.android.com/docs/security/features/apksigning/v3)
- Samples: v1 + v2 signed (8,580 bytes); Unsigned (1,333 bytes); v1 (JAR) signature only (2,609 bytes); Stored, not compressed (2,362 bytes)

**Debian package** · .deb, .udeb. Debian package: a Unix ar archive with three members (debian-binary, control.tar, data.tar), each behind a 60-byte text header; the compression of each tar is named and gzip members are split into header, DEFLATE data and trailer. Static libraries (.a) use the same ar container.

- Specification: [deb(5)](https://manpages.debian.org/deb.5), [ar(5) on FreeBSD](https://man.freebsd.org/cgi/man.cgi?query=ar&sektion=5)
- Samples: gzip members (766 bytes); xz members (656 bytes); zstd members (520 bytes); Uncompressed tar members (6,336 bytes)

**MSI** · .msi, .msp, .msm. Windows Installer package: a Compound File Binary with a 512-byte header and DIFAT, FAT and mini FAT sectors, 128-byte directory entries and streams. Table stream names are decoded, and SummaryInformation, the string pool, the table list and the Property table are shown as values.

- Specification: [MS-CFB Compound File Binary](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-cfb/), [Windows Installer database](https://learn.microsoft.com/en-us/windows/win32/msi/installer-database), [Summary Information Stream Property Set](https://learn.microsoft.com/en-us/windows/win32/msi/summary-information-stream-property-set), [Wine dlls/msi/table.c](https://github.com/wine-mirror/wine/blob/master/dlls/msi/table.c)
- Samples: Version 3, 512-byte sectors (3,584 bytes); Version 4, 4096-byte sectors (20,480 bytes); A stream past the mini stream cutoff (8,192 bytes)

**DMG** · .dmg. Apple disk image (UDIF): the data fork of compressed chunks (zlib, bzip2, LZFSE, LZMA, raw), each mapped to the partition and sectors it expands to, the XML property list with the blkx chunk tables, and the 512-byte koly trailer with offsets, checksums and the sector count.

- Specification: [UDIF format notes](https://newosxbook.com/DMG.html), [Keramics UDIF notes](https://keramics.github.io/udif.html)
- Samples: zlib (UDZO) (4,377 bytes); bzip2 (UDBZ) (4,422 bytes); LZFSE (ULFO) (4,492 bytes); LZMA (ULMO) (4,466 bytes)

</details>

## Fonts · `#file-reference/fonts`

0 formats staged, 4 to write.

**To write:** TTF, OTF, WOFF, WOFF2.

## Disks and system files · `#file-reference/disks`

0 formats staged, 11 to write.

**To write:** MBR, FAT32, EXFAT, EXT4, NTFS, APFS, VHD, EVTX, LNK, DSSTORE, THUMBCACHE.

## 3D models · `#file-reference/models`

7 formats staged, 0 to write.

| Group | Format | Key | Samples | Questions | The book teaches it in | Posters |
| --- | --- | --- | ---: | ---: | --- | --- |
| Text and triangles | OBJ | `obj` | 5 | 7 | – | – |
| Text and triangles | STL | `stl` | 5 | 8 | – | – |
| Scenes | glTF | `gltf` | 6 | 9 | – | – |
| Scenes | FBX | `fbx` | 6 | 9 | – | – |
| Scenes | Blender | `blend` | 4 | 7 | – | – |
| Scenes | 3DS | `max3ds` | 4 | 7 | – | – |
| Scenes | Granny 3D | `gr2` | 3 | 4 | – | – |

<details><summary>What each sheet shows, and where to check it</summary>

**OBJ** · .obj. Wavefront OBJ: a text model, one statement per line. The map names every line: vertices, texture coordinates, normals and faces (numbered), object and group names, smoothing groups, material library and material uses, comments.

- Specification: [Wavefront OBJ](https://paulbourke.net/dataformats/obj/)
- Samples: Cube with UVs and normals (914 bytes); Triangles only (389 bytes); Quads with UVs and normals (907 bytes); Two objects with materials (373 bytes); Smoothing group (592 bytes)

**STL** · .stl. STL file for 3D printing: a list of triangles with their normals, in binary or ASCII form, shown byte by byte with triangle count and bounding box. The size is checked against the count and every normal against its vertices, and the colour conventions of Materialise Magics and VisCAM are decoded. STL does not store units.

- Specification: [The StL Format](http://www.fabbers.com/tech/STL_Format), [model/stl at IANA](https://www.iana.org/assignments/media-types/model/stl), [Library of Congress, STL binary](https://www.loc.gov/preservation/digital/formats/fdd/fdd000505.shtml)
- Samples: Binary (484 bytes); ASCII (1,060 bytes); Colour, Magics (484 bytes); Colour, VisCAM; header “solid” (484 bytes); Cut short (300 bytes)

**glTF** · .glb, .gltf. glTF 2.0: in a GLB, the 12-byte header, the JSON chunk with one field per top-level member (asset, scenes, nodes, meshes, materials, accessors, bufferViews, buffers) and the BIN chunk, where every buffer view is named by the mesh attributes that read it. A JSON .gltf maps its members the same way. glTF 1.0 is read too, as JSON and in its older 20-byte container, with its techniques, programs and GLSL shaders.

- Specification: [glTF 2.0](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html), [glTF 1.0](https://github.com/KhronosGroup/glTF/tree/main/specification/1.0), [KHR_binary_glTF](https://github.com/KhronosGroup/glTF/tree/main/extensions/1.0/Khronos/KHR_binary_glTF)
- Samples: Cube with a material (GLB) (1,944 bytes); Plane without material (GLB) (1,020 bytes); JSON .gltf with an embedded buffer (1,261 bytes); Animated (GLB) (2,036 bytes); Binary glTF 1.0 with shaders (3,001 bytes); JSON .gltf 1.0 (3,821 bytes)

**FBX** · .fbx. Binary FBX: the Kaydara header with its byte order and version, then the node tree. Every node record maps its end offset, property count, property list length and name, each typed property (int, float, double, string, raw, and arrays with their zlib sizes) and its child records with the null record that closes them. Versions 7500 and later use 64-bit record fields. Text (ASCII) FBX is mapped statement by statement, with object, connection, vertex and polygon counts.

- Specification: [Blender's description of the binary format](https://code.blender.org/2013/08/fbx-binary-file-format-specification/), [ufbx](https://github.com/ufbx/ufbx)
- Samples: Cube with a material (FBX 7.4) (15,180 bytes); Empty object only (10,204 bytes); Camera (19,228 bytes); FBX 7.5, 64-bit records (640 bytes); Text FBX (7.4) (2,760 bytes); Text FBX (6.1) with a take (1,938 bytes)

**Blender** · .blend. Uncompressed .blend file: the header (old 12-byte or Blender 5.0+ 17-byte), then every file block with its code, SDNA index, old address, length and count. The DNA1 catalogue is decoded, so each block is named by its struct type, and datablocks by their ID name (OB, ME, MA...).

- Specification: [Blender developer docs: blend file](https://developer.blender.org/docs/features/core/blend_file/)
- Samples: Blender 5.2 cube (164,413 bytes); 17-byte header, minimal (493 bytes); Old header, 64-bit pointers (456 bytes); 32-bit, big-endian (416 bytes)

**3DS** · .3ds. 3D Studio mesh: a tree of chunks, each with its ID and length. Materials show their name and colours; objects their triangle mesh with every vertex, texture coordinate and face, face material groups and the local matrix.

- Specification: [3DS chunk reference](https://en.wikipedia.org/wiki/.3ds), [3D Studio File Format Information](https://files.scene.org/view/resources/code/docs/3dsinfo.txt), [3D-Studio File Format](https://www.cis.temple.edu/~latecki/Courses/CIS601-03/Lectures/Matlab/3d/DOC/3ds-fileformat.rtf)
- Samples: Cube with UVs and a material (473 bytes); Textured quad (257 bytes); Mesh, light and camera (219 bytes); With keyframer (182 bytes)

**Granny 3D** · .gr2. Granny 3D (.gr2): the 16-byte signature with its byte order and pointer size, the file header with a checked CRC-32, root type and object references and tags, every 44-byte section header, section data, and the relocation and mixed-marshalling tables; those of compressed sections are shown as one block each.

- Specification: [LSLib](https://github.com/Norbyte/lslib/blob/master/LSLib/Granny/GR2/Format.cs), [opengr2](https://github.com/arves100/opengr2/blob/HEAD/libopengrn/compression.h)
- Samples: Little-endian, version 7 (288 bytes); Version 6 (232 bytes); Big-endian with marshalling (264 bytes)

</details>

## Game data · `#file-reference/games`

18 formats staged, 0 to write.

| Group | Format | Key | Samples | Questions | The book teaches it in | Posters |
| --- | --- | --- | ---: | ---: | --- | --- |
| Doom and Quake | Doom WAD | `wad` | 4 | 8 | – | – |
| Doom and Quake | Quake PAK | `quakepak` | 3 | 8 | – | – |
| Doom and Quake | Quake MDL | `mdl` | 3 | 5 | – | – |
| Doom and Quake | Quake II MD2 | `md2` | 3 | 6 | – | – |
| Minecraft | Minecraft NBT | `nbt` | 5 | 9 | – | – |
| Minecraft | Minecraft region | `mca` | 4 | 8 | – | – |
| Maps and sprites | Warcraft II PUD | `pud` | 3 | 5 | – | – |
| Maps and sprites | Heroes of Might and Magic BMP | `homm2bmp` | 3 | 5 | – | – |
| Maps and sprites | Heroes of Might and Magic AGG | `agg` | 4 | 5 | – | – |
| Archives | Dune II PAK | `dune2pak` | 3 | 5 | – | – |
| Archives | Fallout DAT | `fallout1dat` | 3 | 5 | – | – |
| Archives | Fallout 2 DAT | `fallout2dat` | 4 | 5 | – | – |
| Archives | FTL DAT | `ftldat` | 3 | 8 | – | – |
| Archives | Gran Turismo VOL | `gtvol` | 3 | 5 | – | – |
| Archives | Saints Row 2 VPP_PC | `vpp` | 3 | 5 | – | – |
| Engines | RenderWare binary stream | `rws` | 3 | 5 | – | – |
| Engines | Allegro DAT | `allegro` | 4 | 5 | – | – |
| Engines | Heaps PAK | `heapspak` | 4 | 5 | – | – |

<details><summary>What each sheet shows, and where to check it</summary>

**Doom WAD** · .wad. Doom WAD game data file: a 12-byte header with "IWAD" or "PWAD", the lump count and the directory offset, the lumps as plain blocks, and a directory of 16-byte entries giving each lump's offset, size and 8-byte name, size-0 markers such as MAP01 included.

- Specification: [The Unofficial Doom Specs, v1.666 (Matthew S Fell)](https://www.gamers.org/dhs/helpdocs/dmsp1666.html), [WAD](https://doomwiki.org/wiki/WAD), [Thing](https://doomwiki.org/wiki/Thing), [Linedef](https://doomwiki.org/wiki/Linedef), [PLAYPAL](https://doomwiki.org/wiki/PLAYPAL)
- Samples: PWAD with a one-sector map (346 bytes); IWAD with PLAYPAL (796 bytes); Directory before the lumps (346 bytes); Sprite markers (76 bytes)

**Quake PAK** · .pak. Quake and Quake II PACK archive: the ASCII magic PACK, a little-endian directory offset and length, the files stored uncompressed, then a directory of 64-byte entries, each a 56-byte NUL-padded path, the file offset and its size.

- Specification: [Quake `common.c`](https://github.com/id-Software/Quake/blob/master/WinQuake/common.c), [Quake II `qcommon/files.c`](https://github.com/id-Software/Quake-2/blob/master/qcommon/files.c), [`qfiles.h`](https://github.com/id-Software/Quake-2/blob/master/qcommon/qfiles.h)
- Samples: Directory at the end (325 bytes); Directory after the header (325 bytes); Empty archive (12 bytes)

**Quake MDL** · .mdl. Quake alias model from id Software, the format of its monsters, weapons and pickups: an 84-byte IDPO version 6 header with scale, origin and counts, then palette-indexed skins, texture coordinates, triangles and frames whose vertices are packed into 4 bytes each.

- Specification: [Quake `modelgen.h`](https://github.com/id-Software/Quake/blob/master/WinQuake/modelgen.h), [`model.c`](https://github.com/id-Software/Quake/blob/master/WinQuake/model.c), [`model.h`](https://github.com/id-Software/Quake/blob/master/WinQuake/model.h), [MD2/MDL file format specifications](http://tfc.duke.free.fr/coding/mdl-specs-en.html), [IDST](https://github.com/ValveSoftware/halflife/blob/master/utils/studiomdl/studiomdl.h)
- Samples: Tetrahedron, one frame (308 bytes); Frame group (368 bytes); Skin group (384 bytes)

**Quake II MD2** · .md2. Quake II MD2 model: a 68-byte header with the IDP2 magic, version 8, skin size, counts and lump offsets, then skin names, texture coordinates, triangles, frames of byte-compressed vertices with their scale and translate, and the GL strip and fan command list.

- Specification: [qcommon/qfiles.h](https://github.com/id-Software/Quake-2/blob/master/qcommon/qfiles.h), [ref_gl/gl_model.c](https://github.com/id-Software/Quake-2/blob/master/ref_gl/gl_model.c), [ref_gl/gl_mesh.c](https://github.com/id-Software/Quake-2/blob/master/ref_gl/gl_mesh.c)
- Samples: Tetrahedron, one frame (332 bytes); Two frames (animation) (388 bytes); Triangle fans, no skin (296 bytes)

**Minecraft NBT** · .nbt, .dat, .schematic, .mcstructure. Minecraft Named Binary Tag (NBT): a tree of typed, named tags under a root TAG_Compound, used by level.dat, player data and structure files, big-endian in Java edition and little-endian in Bedrock edition. Each tag is a type byte, a 16-bit name length, the name and its payload, mapped as one group per tag named by its path. Bedrock’s .mcstructure files and its level.dat, with the 8-byte version and length header, are read too.

- Specification: [NBT format on the Minecraft Wiki](https://minecraft.wiki/w/NBT_format), [NBT specification](https://web.archive.org/web/20110723210920/http://www.minecraft.net/docs/NBT.txt)
- Samples: Level-like compound, every tag type (310 bytes); Deeply nested lists (64 bytes); Empty root compound (4 bytes); Bedrock edition structure (.mcstructure) (357 bytes); Bedrock edition level.dat (185 bytes)

**Minecraft region** · .mca, .mcr. Minecraft region file (.mca Anvil, .mcr McRegion): up to 32×32 chunks in 4096-byte sectors, with no magic number. The first sector is a table of 1024 chunk locations, each a 3-byte sector offset and a sector count, the second a table of timestamps. Each chunk is a length, a compression byte and NBT data, most often zlib, padded to the end of its last sector.

- Specification: [Region file format](https://minecraft.wiki/w/Region_file_format), [Anvil file format](https://minecraft.wiki/w/Anvil_file_format)
- Samples: Two zlib chunks and a free sector (20,480 bytes); Every compression type (32,768 bytes); McRegion file, chunks of two sectors (24,576 bytes); An entry past the end, a deleted chunk (24,576 bytes)

**Warcraft II PUD** · .pud. Warcraft II PUD map: a chain of sections, each a 4-character name, a 32-bit little-endian length and its data, from TYPE with the text WAR2 MAP through the version, players, races, map size, tile map and the 8-byte unit records.

- Specification: [PUD file format description](http://web.archive.org/web/20191231002028/http://cade.datamax.bg/war2x/pudspec.html), [Wargus `pud.cpp`](https://github.com/Wargus/wargus/blob/master/pud.cpp)
- Samples: 32x32 forest map (7,512 bytes); Expansion map with the optional ERAX (1,888 bytes); Map with an ALOW section (1,112 bytes)

**Heroes of Might and Magic BMP** · .bmp. Heroes of Might and Magic II BMP image from the HEROES2.AGG archive, not a Windows bitmap: a 6-byte header with the 0x0021 magic, width and height, then one palette index byte per pixel, row by row from the top, with no compression and no palette of its own.

- Specification: [fheroes2](https://github.com/ihhub/fheroes2), [Kaitai Struct format gallery entry](https://formats.kaitai.io/heroes_of_might_and_magic_bmp/)
- Samples: 8×4 cursor-style image (38 bytes); 1×1 pixel (7 bytes); Non-square 3×7 (27 bytes)

**Heroes of Might and Magic AGG** · .agg. Heroes of Might and Magic II AGG resource archive: a 16-bit file count, a table of 12-byte entries with each name's 32-bit hash (checked), offset and size, the files stored uncompressed, and a block of 15-byte DOS 8.3 names at the very end in table order.

- Specification: [fheroes2 engine source: AGG reader and name hash (agg_file.cpp)](https://github.com/ihhub/fheroes2/blob/master/src/engine/agg_file.cpp), [fheroes2 engine source: 15-byte name entry (agg_file.h)](https://github.com/ihhub/fheroes2/blob/master/src/engine/agg_file.h), [fheroes2 notes on the Heroes II and Heroes I data files](https://thaddeus002.github.io/fheroes2-WoT/infos/informations.html)
- Samples: Three files (136 bytes); One file (41 bytes); Empty file and unused bytes (74 bytes); Wrong name hash (64 bytes)

**Dune II PAK** · .pak. Westwood Dune II PAK archive: no magic number, a table of entries that each hold a 32-bit little-endian file offset and a NUL-terminated DOS 8.3 name, ended by a zero offset or the archive size, then the stored files, each running to the next offset.

- Specification: [ModdingWiki: PAK Format (Westwood)](https://moddingwiki.shikadi.net/wiki/PAK_Format_(Westwood)), [OpenDUNE `src/file.c`](https://github.com/OpenDUNE/OpenDUNE/blob/master/src/file.c)
- Samples: Three files, zero terminator (184 bytes); One file (46 bytes); Table ended by the file size (70 bytes)

**Fallout DAT** · .dat. Fallout 1 DAT archive: a big-endian header with the directory count and timestamp, the length-prefixed directory names, then one block per directory with its file count and file entries. Each entry shows its storage mode bits (0x20 plain, 0x40 LZSS), offset, original and packed size, and the file data is mapped per file.

- Specification: [DAT file formats (fodev.net, after Shadowbird's notes)](https://fodev.net/files/fo2/dat.html), [DAT file (The Vault, Fallout Wiki)](https://fallout.fandom.com/wiki/DAT_file)
- Samples: Two directories, three plain files (194 bytes); LZSS-compressed entry (69 bytes); Empty root directory (34 bytes)

**Fallout 2 DAT** · .dat. Fallout 2 DAT archive, little-endian with no magic: file data from byte 0, a directory tree of backslash paths with compressed flag, sizes and offsets, and an 8-byte footer giving the tree size and the file length. Compressed files are zlib streams with their header, deflate data and Adler-32.

- Specification: [DAT file formats (fodev.net, after Shadowbird's notes)](https://fodev.net/files/fo2/dat.html), [Falltergeist DAT2 reader](https://github.com/falltergeist/falltergeist/tree/develop/src/Format/Dat), [RFC 1950: ZLIB Compressed Data Format](https://www.rfc-editor.org/rfc/rfc1950), [DAT file format](https://falloutmods.fandom.com/wiki/DAT_file_format)
- Samples: Stored + zlib files (254 bytes); Stored only (419 bytes); All zlib (250 bytes); Empty archive (12 bytes)

**FTL DAT** · .dat. FTL: Faster Than Light resource archive in its pre-1.6.1 layout, as used by data.dat and resource.dat files. A slot count, an index of 32-bit offsets where 0 marks an empty slot, and one entry per file with its data size, path length, forward-slash path and uncompressed bytes.

- Specification: [Slipstream Mod Manager](https://github.com/Vhati/Slipstream-Mod-Manager), [ftl_dat in the Kaitai Struct format gallery](https://formats.kaitai.io/ftl_dat/)
- Samples: Three files and an empty slot (332 bytes); Every slot used (328 bytes); Mostly empty index (151 bytes)

**Gran Turismo VOL** · .vol. Gran Turismo 2 (PlayStation) GT2.VOL GTFS volume: the "GTFS" magic, offset and entry counts, a table of 32-bit offsets that are 2048-byte block addresses with the padding in their low 11 bits, a directory of 32-byte entries (timestamp, offset index, flags, name) and the stored files.

- Specification: [Kaitai Struct format gallery description of the GTFS volume](https://formats.kaitai.io/gran_turismo_vol/), [GTVolTools](https://github.com/adeyblue/GTVolTools), [Wikidata Q32096599](https://www.wikidata.org/wiki/Q32096599)
- Samples: Root, two files (8,192 bytes); One file (6,144 bytes); Block-sized file, no root entry (6,144 bytes)

**Saints Row 2 VPP_PC** · .vpp_pc. Saints Row 2 VPP_PC package, Volition packfile version 4: a 2048-byte header with the magic, names, flags and block sizes, 28-byte directory entries, pools of file names and extensions, then the stored files, one zlib stream when flag bits 0 and 1 are both set, or one zlib stream per file when only bit 0 is set, each block aligned to 2048 bytes.

- Specification: [ASM and VPP file formats](https://saintsrowmods.com/forum/threads/asm-and-vpp-file-formats.8448), [Saints Row 2 VPP_PC](https://formats.kaitai.io/saints_row_2_vpp_pc/), [Gibbed.Volition PackageFileV4.cs](https://github.com/gibbed/Gibbed.Volition/blob/HEAD/projects/Gibbed.Volition.FileFormats/PackageFileV4.cs), [Volition VPP notes](https://saintsrowmods2.github.io/volition-docs/SRTT/formats/vpp)
- Samples: Two stored files (10,240 bytes); Compressed, condensed (10,240 bytes); Three files, path name (10,240 bytes)

**RenderWare binary stream** · .dff, .txd, .rws. RenderWare binary stream (.dff models, .txd texture dictionaries): nested chunks, each a little-endian type, a body size that excludes the 12-byte header and a library ID stamp holding the RenderWare version and build; Clump, Frame List, Geometry List, Geometry, Material, Atomic and Texture Dictionary chunks hold further chunks, with a Struct child for their own fields.

- Specification: [RenderWare binary stream file](https://gtamods.com/wiki/RenderWare_binary_stream_file), [List of RW sections](https://gtamods.com/wiki/List_of_RW_section_IDs), [Library ID stamp](https://gtamods.com/wiki/RenderWare#Version_Numbers), [Clump](https://gtamods.com/wiki/RpClump), [Frame List](https://gtamods.com/wiki/Frame_List_(RW_Section))
- Samples: Clump with one triangle (464 bytes); Empty texture dictionary (40 bytes); RenderWare 3.1 stamp (468 bytes)

**Allegro DAT** · .dat. Allegro 4 datafile: the packfile magic "slh." or "slh!" (the whole file packed with LZSS), "ALL." and a big-endian object count, then objects that each carry NAME, ORIG and DATE property chunks, a four-character type such as DATA, BMP, FONT or a nested FILE, compressed and uncompressed sizes and the data.

- Specification: [Allegro 4 documentation, "Datafile format"](https://liballeg.org/stabledocs/en/datafile.html), [Allegro 4 datafile API](https://liballeg.org/stabledocs/en/alleg012.html), [Allegro 4.4 source: src/datafile.c and src/lzss.c](https://github.com/liballeg/allegro5/tree/4.4/src)
- Samples: DATA + 8-bit BMP (115 bytes); LZSS-packed file (slh!) (129 bytes); Nested datafile (FILE) (127 bytes); Properties + packed object (161 bytes)

**Heaps PAK** · .pak. Heaps game engine resource pak (hxd.fmt.pak): "PAK", a version byte, header and data sizes, a tree of directory and file entries with names, flags, data positions, sizes and Adler-32 checksums, the DATA marker, then the files’ bytes.

- Specification: [hxd/fmt/pak/Reader.hx](https://github.com/HeapsIO/heaps/blob/master/hxd/fmt/pak/Reader.hx), [hxd/fmt/pak/Writer.hx](https://github.com/HeapsIO/heaps/blob/master/hxd/fmt/pak/Writer.hx), [hxd/fmt/pak/Build.hx](https://github.com/HeapsIO/heaps/blob/master/hxd/fmt/pak/Build.hx)
- Samples: A directory and 2 files (119 bytes); 16-byte alignment (144 bytes); 64-bit data position (114 bytes); Nested and empty directories (157 bytes)

</details>
