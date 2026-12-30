# DEX

**Summary.** [SOURCE 1] Dalvik Executable format stores classes and shared identifier tables for strings, types, prototypes, fields and methods. Data sections carry variable-length records such as string data and method code.

**Extension and MIME type.** [SOURCE 2] `.dex`, commonly `application/x-dex`.

**Specification.** [SOURCE 1] Android Open Source Project *Dalvik executable format*. The sample uses version 035.

**Posters.** [TESTED] `dex`.

## Structure

[TESTED] The 272-byte sample defines one abstract class, `Lwave/Empty;`, with no fields, methods or initialisers. Android SDK Build-Tools 35.0.1 dexdump verified its structure and checksum and displayed the class and superclass.

[TESTED] This fixture is for inspection. Please read it, do not run it.

Run `python3.12 docs/anatomy/research/dex-check.py` to generate and check this sample.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 8 | sig | Magic and version | [TESTED] DEX 035. Starts with dex and LF, then 035 and NUL. |
| 8 | 4 | chk | Adler-32 | [TESTED] 0x11192172. Covers the file from byte 12. |
| 12 | 20 | chk | SHA-1 | [TESTED] e05549dda31ad65dacd0795d19400244d7376d61. Covers the file from byte 32. |
| 32 | 4 | len | File size | [TESTED] 272. Byte count. |
| 36 | 4 | len | Header size | [TESTED] 112. Byte count. |
| 40 | 4 | hdr | Endian tag | [TESTED] 0x12345678. The normal little-endian marker. |
| 44 | 4 | len | Link size | [TESTED] 0. Zero because the section is absent. |
| 48 | 4 | len | Link offset | [TESTED] 0. Zero because the section is absent. |
| 52 | 4 | len | Map offset | [TESTED] 196. Absolute byte offset. |
| 56 | 4 | len | String ID count | [TESTED] 2. Item count. |
| 60 | 4 | len | String IDs offset | [TESTED] 112. Absolute byte offset. |
| 64 | 4 | len | Type ID count | [TESTED] 2. Item count. |
| 68 | 4 | len | Type IDs offset | [TESTED] 120. Absolute byte offset. |
| 72 | 4 | len | Prototype count | [TESTED] 0. Zero because the section is absent. |
| 76 | 4 | len | Prototype IDs offset | [TESTED] 0. Zero because the section is absent. |
| 80 | 4 | len | Field ID count | [TESTED] 0. Zero because the section is absent. |
| 84 | 4 | len | Field IDs offset | [TESTED] 0. Zero because the section is absent. |
| 88 | 4 | len | Method ID count | [TESTED] 0. Zero because the section is absent. |
| 92 | 4 | len | Method IDs offset | [TESTED] 0. Zero because the section is absent. |
| 96 | 4 | len | Class definition count | [TESTED] 1. Item count. |
| 100 | 4 | len | Class definitions offset | [TESTED] 128. Absolute byte offset. |
| 104 | 4 | len | Data size | [TESTED] 112. Byte count. |
| 108 | 4 | len | Data offset | [TESTED] 160. Absolute byte offset. |
| 112 | 4 | len | String 0 offset | [TESTED] Byte 160. Points into the string data section. |
| 116 | 4 | len | String 1 offset | [TESTED] Byte 180. Points into the string data section. |
| 120 | 4 | hdr | Type 0 descriptor index | [TESTED] String 0. Selects Ljava/lang/Object; |
| 124 | 4 | hdr | Type 1 descriptor index | [TESTED] String 1. Selects Lwave/Empty; |
| 128 | 4 | hdr | Class index | [TESTED] 1. Selects Lwave/Empty; in the type table. |
| 132 | 4 | hdr | Access flags | [TESTED] 0x00000401. The class is public and abstract. |
| 136 | 4 | hdr | Superclass index | [TESTED] 0. Selects java.lang.Object. |
| 140 | 4 | len | Interfaces offset | [TESTED] 0. Interface list is absent. |
| 144 | 4 | hdr | Source file index | [TESTED] 0xFFFFFFFF. Source file name is absent. |
| 148 | 4 | len | Annotations offset | [TESTED] 0. Annotations are absent. |
| 152 | 4 | len | Class data offset | [TESTED] 0. The class declares no fields or methods. |
| 156 | 4 | len | Static values offset | [TESTED] 0. Static initial values are absent. |
| 160 | 1 | len | String 0 length | [TESTED] 18 UTF-16 units. ULEB128 is one byte for this value. |
| 161 | 19 | str | String 0 data | [TESTED] Ljava/lang/Object followed by semicolon. Modified UTF-8 followed by NUL. |
| 180 | 1 | len | String 1 length | [TESTED] 12 UTF-16 units. ULEB128 is one byte for this value. |
| 181 | 13 | str | String 1 data | [TESTED] Lwave/Empty followed by semicolon. Modified UTF-8 followed by NUL. |
| 194 | 2 | gap | Alignment | [TESTED] 2 zero bytes. Aligns the map list to four bytes. |
| 196 | 4 | len | Map count | [TESTED] 6 entries. Counts map items. |
| 200 | 2 | hdr | Header type | [TESTED] 0x0000. Map item type code. |
| 202 | 2 | hdr | Header reserved | [TESTED] 0. Unused half-word. |
| 204 | 4 | len | Header count | [TESTED] 1. Count of items of this type. |
| 208 | 4 | len | Header offset | [TESTED] Byte 0. File offset of the first item. |
| 212 | 2 | hdr | String IDs type | [TESTED] 0x0001. Map item type code. |
| 214 | 2 | hdr | String IDs reserved | [TESTED] 0. Unused half-word. |
| 216 | 4 | len | String IDs count | [TESTED] 2. Count of items of this type. |
| 220 | 4 | len | String IDs offset | [TESTED] Byte 112. File offset of the first item. |
| 224 | 2 | hdr | Type IDs type | [TESTED] 0x0002. Map item type code. |
| 226 | 2 | hdr | Type IDs reserved | [TESTED] 0. Unused half-word. |
| 228 | 4 | len | Type IDs count | [TESTED] 2. Count of items of this type. |
| 232 | 4 | len | Type IDs offset | [TESTED] Byte 120. File offset of the first item. |
| 236 | 2 | hdr | Class definitions type | [TESTED] 0x0006. Map item type code. |
| 238 | 2 | hdr | Class definitions reserved | [TESTED] 0. Unused half-word. |
| 240 | 4 | len | Class definitions count | [TESTED] 1. Count of items of this type. |
| 244 | 4 | len | Class definitions offset | [TESTED] Byte 128. File offset of the first item. |
| 248 | 2 | hdr | String data type | [TESTED] 0x2002. Map item type code. |
| 250 | 2 | hdr | String data reserved | [TESTED] 0. Unused half-word. |
| 252 | 4 | len | String data count | [TESTED] 2. Count of items of this type. |
| 256 | 4 | len | String data offset | [TESTED] Byte 160. File offset of the first item. |
| 260 | 2 | hdr | Map list type | [TESTED] 0x1000. Map item type code. |
| 262 | 2 | hdr | Map list reserved | [TESTED] 0. Unused half-word. |
| 264 | 4 | len | Map list count | [TESTED] 1. Count of items of this type. |
| 268 | 4 | len | Map list offset | [TESTED] Byte 196. File offset of the first item. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Read version 035 and the offsets of the ID tables, class definition and map.
2. [TESTED] Follow the string and type indexes to the sole class and its superclass.
3. [TESTED] Read the two length-prefixed, NUL-terminated descriptors.
4. [TESTED] Check the listed section types, item counts and offsets.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] Header layout and supported records vary by DEX version. This map covers the 112-byte header and sections present in the 035 sample.
- [SOURCE 1] String data uses modified UTF-8 with a ULEB128 count of UTF-16 code units. [TESTED] Both descriptors here contain ASCII only.
- [TESTED] There are no method code items, annotations or hidden API records in this fixture.

## Questions and answers

**What identifies the file version?** [SOURCE 1] The magic includes `dex`, LF, three version digits and NUL. [TESTED] The digits here are `035`.

**What is the SHA-1 field?** [SOURCE 1] The specification calls it the signature. It is a digest of the bytes from offset 32, rather than a public-key signature.

**What does Adler-32 cover?** [SOURCE 1] The bytes from offset 12. Its input includes the stored SHA-1.

**How does a class find its name?** [SOURCE 1] Its class index selects a type ID, which selects a string ID. The string ID supplies the string data offset.

**What is the map list for?** [SOURCE 1] It describes section types, item counts and file offsets. Reading it in offset order shows the file's layout.

**How is the sample kept inert?** [TESTED] Its only class has no class data, static values or methods. The checker inspects the file without loading or running a class.

## Web references

- [SOURCE 1] [Android Dalvik executable format](https://source.android.com/docs/core/runtime/dex-format)
- [SOURCE 2] [Apache Tika media type definitions](https://raw.githubusercontent.com/apache/tika/main/tika-core/src/main/resources/org/apache/tika/mime/tika-mimetypes.xml)
