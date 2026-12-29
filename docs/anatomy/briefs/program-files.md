# Brief: Programs and Packages, Byte by Byte

Staged from `packages/anatomy/formats.json` on 29 December 2026. The researcher completes it; a checker compares it; Gotti approves it at the gate named in `../PLAN.md`.

| | |
| --- | --- |
| ID | `program-files` |
| Subtitle | What a loader, a linker and an installer read before anything runs. |
| Placement | part `algo`, `file='0347-program-files.gm'`, `after='document-files'`, sidebar group "File anatomy" |
| Needs | `file-anatomy` |
| Level and time | intermediate, about 110 minutes by the formula (each sheet counts 5) |
| Sheets | 11 |

## Opening situation

Double-click, and a loader reads a few hundred bytes before your code runs. This chapter reads them too, and runs nothing.

## Sections and their IDs

1. `programs`: `elf`, `macho`, `pe`
2. `before-linking`: `coff`, `ar`
3. `virtual-machines`: `wasm`, `class`
4. `packages`: `apk`, `deb`, `msi`, `dmg`
5. `compare`: extends the table in `formats#executables` with the seven new ones
6. `mistakes`, `practice`

Every format is an `H3` inside its section, with the format key as its ID, then one or two paragraphs, then `SHEET(key, about, chapter)`.

## Exercise ideas

- Find the CPU type and the entry point of an ELF and a PE with `struct`
- Read a LEB128 number and list the sections of a WebAssembly module
- List the members of a static library, long names included

The builder gives them new IDs that begin with `program-files-`. An answer may not be readable from the sheet.

## Careful

Needs a new `warn` box: sample programs are read, not run. Its text goes to Gotti at the gate and is locked afterwards. `itp-binary` and `re-malware` stay the homes of analysis.

## The formats

| Format | Key | Samples | Questions | Already in the book: link, do not repeat | Posters in the gallery |
| --- | --- | ---: | ---: | --- | --- |
| ELF | `elf` | 5 | 10 | `formats#executables`, `itp-binary#formats`, `re-malware#opening` | `elf101` |
| Mach-O | `macho` | 6 | 11 | `formats#executables`, `formats#mac-formats`, `itp-binary#formats` | `macho101`, `macho`, `macho64`, `machoppc`, `machoppc64`, `fatmacho` |
| PE / EXE | `pe` | 5 | 10 | `formats#executables`, `itp-binary#formats` | `pe101`, `pe102`, `exe`, `exestub`, `te` |
| COFF object | `coff` | 6 | 6 | new | – |
| ar archive | `ar` | 6 | 7 | new | `ar` |
| WebAssembly | `wasm` | 5 | 8 | `formats#anatomy`, `codes#framing` | `wasm` |
| Java class | `class` | 5 | 11 | new | `class`, `class101` |
| APK | `apk` | 4 | 4 | new | – |
| Debian package | `deb` | 4 | 6 | new | – |
| MSI | `msi` | 3 | 5 | new | `cfb` |
| DMG | `dmg` | 4 | 4 | `system#disks`, `crypto-symmetric#mac` | – |

### What each sheet shows, and where to check it

**ELF** · `elf` · .elf, .so, .o, .out. Executable and object format of Linux and most Unix systems.

- Specification: [System V ABI / ELF specification](https://refspecs.linuxfoundation.org/elf/gabi4+/contents.html)
- Samples: Static x86-64 executable (344 bytes); Relocatable object (.o) (888 bytes); Shared library (.so) (1,704 bytes); 32-bit big-endian ARM object (908 bytes); AArch64 executable, one RWX segment (752 bytes)
- Articles: `file-signatures-guide`, `inside-a-static-library`, `magic-numbers`, `pe-elf-macho-compared`, `smallest-valid-files`

**Mach-O** · `macho` · .dylib, .bundle, .macho. macOS and iOS binaries, 64- and 32-bit, and universal (fat) files with every slice: Mach-O header, load commands, segments and sections, symbol and string tables, chained fixups and the embedded code signature.

- Specification: [Apple `mach-o/loader.h`](https://github.com/apple-oss-distributions/xnu/blob/main/EXTERNAL_HEADERS/mach-o/loader.h)
- Samples: Signed arm64 executable (16,872 bytes); Object file (.o) (616 bytes); x86-64 dynamic library (8,376 bytes); Static x86-64 executable (8,304 bytes); Universal (fat) file (1,728 bytes); 32-bit x86 executable (4,184 bytes)
- Articles: `file-metadata-and-privacy`, `file-signatures-guide`, `inside-a-static-library`, `pe-elf-macho-compared`, `smallest-valid-files`

**PE / EXE** · `pe` · .exe, .dll, .sys, .efi, .scr. Windows executables and DLLs: MS-DOS header and stub, Rich header, COFF and optional headers, data directories, section table, imports and the image checksum.

- Specification: [Microsoft PE Format](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format)
- Samples: x64 console program (2,064 bytes); 32-bit (PE32) (3,072 bytes); DLL (2,560 bytes); GUI, fixed base, no ASLR (2,560 bytes); ARM64 (2,560 bytes)
- Articles: `file-forensics-overlays-polyglots-carving`, `file-metadata-and-privacy`, `file-signatures-guide`, `memory-fill-patterns`, `pe-elf-macho-compared`, `smallest-valid-files`

**COFF object** · `coff` · .obj, .o. COFF object file (.obj): what a compiler for Windows writes before linking, with sections, relocations, a symbol table and a string table. Import records and /bigobj objects are read too, section checksums are compared, and the Disassembly panel shows x86 and ARM64 code. It is not the Wavefront OBJ 3D model, which has the same extension.

- Specification: [PE Format, COFF object files, relocations, symbol table and import library format](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format), [winnt.h](https://learn.microsoft.com/en-us/windows/win32/api/winnt/)
- Samples: C for x64 (777 bytes); C++ for ARM64 (1,428 bytes); 32-bit, with debug info (2,122 bytes); /bigobj (853 bytes); Import record (43 bytes); Cut short (560 bytes)
- Articles: `inside-a-coff-object-file`, `inside-a-static-library`

**ar archive** · `ar` · .a, .lib, .rlib, .ar. Static library or other Unix ar archive: object files one after another, each behind a 60-byte text header, with a symbol table that says which member defines each symbol. GNU, BSD and macOS, and Windows .lib tables are decoded and every entry is checked against the member headers; thin archives are read too.

- Specification: [ar(5) on FreeBSD](https://man.freebsd.org/cgi/man.cgi?query=ar&sektion=5), [Archive (Library) File Format in the PE specification](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format#archive-library-file-format), [llvm-ar](https://llvm.org/docs/CommandGuide/llvm-ar.html)
- Samples: GNU (Linux) (2,390 bytes); macOS (2,336 bytes); Windows .lib (1,864 bytes); Import library (1,616 bytes); Thin archive (418 bytes); Cut short (1,400 bytes)
- Articles: `inside-a-static-library`

**WebAssembly** · `wasm` · .wasm. WebAssembly binary module: the \0asm header, then every section (type, import, function, table, memory, global, export, start, element, datacount, code, data, tag, custom) with its id and LEB128 size, decoded entries, function signatures, typed references, constant init expressions, function bodies and the debug name section.

- Specification: [WebAssembly Core Specification, Binary Format](https://webassembly.github.io/spec/core/binary/index.html)
- Samples: Module with names (170 bytes); Relocatable object (.o) (401 bytes); Imported memory (116 bytes); Shared memory (threads) (203 bytes); 64-bit memory (memory64) (124 bytes)
- Articles: `file-signatures-guide`, `smallest-valid-files`

**Java class** · `class` · .class. Java class file: magic, version (mapped to the Java release), every constant pool entry with resolved references, class flags, this/super class and interfaces, each field and method with its access flags and descriptor, and attributes such as Code, ConstantValue, LineNumberTable and SourceFile.

- Specification: [JVM Specification, Chapter 4: The class File Format](https://docs.oracle.com/javase/specs/jvms/se21/html/jvms-4.html)
- Samples: Class with debug info (1,123 bytes); Interface (156 bytes); Enum (780 bytes); Record (1,017 bytes); Abstract class, many modifiers (258 bytes)
- Articles: `file-signatures-guide`, `smallest-valid-files`

**APK** · `apk` · .apk. Android package: a ZIP archive with AndroidManifest.xml, classes.dex, resources.arsc and the META-INF v1 signature, plus the APK Signing Block before the central directory, mapped pair by pair (v2, v3, padding) with its size and magic.

- Specification: [APK Signature Scheme v2](https://source.android.com/docs/security/features/apksigning/v2), [v3](https://source.android.com/docs/security/features/apksigning/v3)
- Samples: v1 + v2 signed (8,580 bytes); Unsigned (1,333 bytes); v1 (JAR) signature only (2,609 bytes); Stored, not compressed (2,362 bytes)
- Articles: `office-files-and-apks-are-zip-packages`

**Debian package** · `deb` · .deb, .udeb. Debian package: a Unix ar archive with three members (debian-binary, control.tar, data.tar), each behind a 60-byte text header; the compression of each tar is named and gzip members are split into header, DEFLATE data and trailer. Static libraries (.a) use the same ar container.

- Specification: [deb(5)](https://manpages.debian.org/deb.5), [ar(5) on FreeBSD](https://man.freebsd.org/cgi/man.cgi?query=ar&sektion=5)
- Samples: gzip members (766 bytes); xz members (656 bytes); zstd members (520 bytes); Uncompressed tar members (6,336 bytes)
- Articles: `inside-a-deb-package`

**MSI** · `msi` · .msi, .msp, .msm. Windows Installer package: a Compound File Binary with a 512-byte header and DIFAT, FAT and mini FAT sectors, 128-byte directory entries and streams. Table stream names are decoded, and SummaryInformation, the string pool, the table list and the Property table are shown as values.

- Specification: [MS-CFB Compound File Binary](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-cfb/), [Windows Installer database](https://learn.microsoft.com/en-us/windows/win32/msi/installer-database), [Summary Information Stream Property Set](https://learn.microsoft.com/en-us/windows/win32/msi/summary-information-stream-property-set), [Wine dlls/msi/table.c](https://github.com/wine-mirror/wine/blob/master/dlls/msi/table.c)
- Samples: Version 3, 512-byte sectors (3,584 bytes); Version 4, 4096-byte sectors (20,480 bytes); A stream past the mini stream cutoff (8,192 bytes)
- Articles: `inside-dmg-and-msi-installers`

**DMG** · `dmg` · .dmg. Apple disk image (UDIF): the data fork of compressed chunks (zlib, bzip2, LZFSE, LZMA, raw), each mapped to the partition and sectors it expands to, the XML property list with the blkx chunk tables, and the 512-byte koly trailer with offsets, checksums and the sector count.

- Specification: [UDIF format notes](https://newosxbook.com/DMG.html), [Keramics UDIF notes](https://keramics.github.io/udif.html)
- Samples: zlib (UDZO) (4,377 bytes); bzip2 (UDBZ) (4,422 bytes); LZFSE (ULFO) (4,492 bytes); LZMA (ULMO) (4,466 bytes)
- Articles: `inside-dmg-and-msi-installers`
