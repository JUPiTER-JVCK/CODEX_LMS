# MessagePack

**Summary.** [SOURCE 1] MessagePack is a compact binary serialisation format similar to JSON. It packs small integers, strings, arrays and maps into single-byte tagged headers without end markers or whitespace.

**Extension and MIME type.** `.msgpack` or `.mp`, commonly `application/vnd.msgpack`.

**Specification.** [SOURCE 1] MessagePack specification (`spec.md`).

**Posters.** [TESTED] none.

## Structure

[TESTED] The 13-byte sample encodes the map `{"a": 42, "ok": true, "s": "hi"}` using `fixmap`, `fixstr`, positive `fixint` and `true`.

Run `python3 docs/anatomy/research/msgpack-check.py` to emit and check this specimen.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 1 | hdr | fixmap(3) | [TESTED] 0x83 (3 key-value pairs). High nibble 1000 selects fixmap; low nibble 3 gives the pair count. |
| 1 | 1 | hdr | fixstr(1) | [TESTED] 0xA1 (1-byte string). 101xxxxx marks a short UTF-8 string. |
| 2 | 1 | str | Key | [TESTED] a. UTF-8 key. |
| 3 | 1 | dat | positive fixint | [TESTED] 42 (0x2A). 0xxxxxxx stores integers 0 to 127 in one byte. |
| 4 | 1 | hdr | fixstr(2) | [TESTED] 0xA2 (2-byte string). 101xxxxx with length 2. |
| 5 | 2 | str | Key | [TESTED] ok. UTF-8 key. |
| 7 | 1 | dat | true | [TESTED] 0xC3. Single-byte boolean true. |
| 8 | 1 | hdr | fixstr(1) | [TESTED] 0xA1 (1-byte string). 101xxxxx with length 1. |
| 9 | 1 | str | Key | [TESTED] s. UTF-8 key. |
| 10 | 1 | hdr | fixstr(2) | [TESTED] 0xA2 (2-byte string). 101xxxxx with length 2. |
| 11 | 2 | str | Value | [TESTED] hi. Two-byte UTF-8 string. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] 0x83 opens a fixmap with three key-value pairs.
2. [TESTED] fixstr 'a' is paired with positive fixint 42 (0x2A) in one byte.
3. [TESTED] fixstr 'ok' maps to single-byte true (0xC3).
4. [TESTED] fixstr 's' maps to fixstr 'hi'. No end marker is needed because the map header gave the pair count.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] Multi-byte integers and floating-point values are big-endian.
- [SOURCE 1] Extension types (`0` to `127` for applications, `-128` to `-1` reserved, including timestamp `-1`) are not shown in this sample.
- [TESTED] This sample uses single-byte `fix*` tags and `true` only.

## Questions and answers

**Why is `{"a": 42, "ok": true, "s": "hi"}` only 13 bytes?** [SOURCE 1] Small containers and values embed their type and length or value directly inside the first byte (`0x83` for a 3-pair map, `0xA1` for a 1-byte string, `0x2A` for `42`).

**Does MessagePack use a closing delimiter?** [SOURCE 1] No. Arrays and maps declare their element or pair count in the header.

**How is `0xC1` used?** [SOURCE 1] It is reserved and never used in valid MessagePack data.

**What byte order do larger numbers use?** [SOURCE 1] Big-endian for `uint16`/`32`/`64`, `int16`/`32`/`64`, `float32`/`64` and multi-byte lengths.

**How are binary blobs distinguished from strings?** [SOURCE 1] Strings use the `str` family (`fixstr`, `str 8/16/32`) and raw byte arrays use the `bin` family (`bin 8/16/32`).

## Web references

- [SOURCE 1] [MessagePack specification](https://github.com/msgpack/msgpack/blob/master/spec.md)
