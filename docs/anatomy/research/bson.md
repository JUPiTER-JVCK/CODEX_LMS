# BSON

**Summary.** [SOURCE 1] Binary JSON (BSON) stores ordered key-value pairs in a length-prefixed document. Every field carries a one-byte type tag, a NUL-terminated key name and a typed little-endian value.

**Extension and MIME type.** `.bson`, commonly `application/bson`.

**Specification.** [SOURCE 1] BSON Specification Version 1.1.

**Posters.** [TESTED] none.

## Structure

[TESTED] The 31-byte BSON 1.1 document encodes `{"a": 42, "hi": "CODEX", "ok": true}` with an `int32`, a UTF-8 `string` and a `boolean`.

Run `python3 docs/anatomy/research/bson-check.py` to emit and check this specimen.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | len | Document size | [TESTED] 31 bytes. Little-endian int32 giving the total document byte length. |
| 4 | 1 | hdr | Type byte | [TESTED] 0x10 (int32). BSON element type 16 selects a 32-bit signed integer. |
| 5 | 2 | str | Key name | [TESTED] a. NUL-terminated C string key. |
| 7 | 4 | dat | int32 value | [TESTED] 42. Little-endian signed 32-bit integer. |
| 11 | 1 | hdr | Type byte | [TESTED] 0x02 (string). BSON element type 2 selects a length-prefixed UTF-8 string. |
| 12 | 3 | str | Key name | [TESTED] hi. NUL-terminated C string key. |
| 15 | 4 | len | String length | [TESTED] 6 bytes. Includes the trailing NUL byte. |
| 19 | 6 | str | String value | [TESTED] CODEX. Five UTF-8 bytes plus a terminating NUL byte. |
| 25 | 1 | hdr | Type byte | [TESTED] 0x08 (boolean). BSON element type 8 selects a one-byte boolean. |
| 26 | 3 | str | Key name | [TESTED] ok. NUL-terminated C string key. |
| 29 | 1 | dat | Boolean value | [TESTED] 0x01 (true). 0x00 is false and 0x01 is true. |
| 30 | 1 | hdr | End byte | [TESTED] 0x00. Marks the end of the BSON element list. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Every BSON document starts with its total little-endian int32 byte size (31).
2. [TESTED] Type 0x10, key 'a\0' and little-endian int32 value 42.
3. [TESTED] Type 0x02, key 'hi\0', length 6 (including the NUL) and 'CODEX\0'.
4. [TESTED] Type 0x08, key 'ok\0' and value 0x01 (true), then the 0x00 document end byte.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] All multi-byte integers are little-endian. String lengths include the trailing `0x00` byte.
- [SOURCE 1] Arrays are encoded as documents whose string keys are sequential decimal indices (`"0"`, `"1"`, …).
- [TESTED] This sample shows `int32`, `string` and `boolean` elements only, with no nested documents, arrays, `ObjectId` or `Decimal128`.

## Questions and answers

**Why does a BSON document start with its total size?** [SOURCE 1] Storing the little-endian `int32` byte length up front lets a reader skip an entire document or embedded subdocument in constant time.

**What does the string length count?** [SOURCE 1] The UTF-8 byte count plus one for the trailing NUL byte (`0x00`). Here `"CODEX"` has length `6`.

**How are keys encoded?** [SOURCE 1] As `cstring` values: UTF-8 bytes without embedded NUL bytes, followed by `0x00`.

**What ends the element list?** [SOURCE 1] A single `0x00` byte at the end of the document, counted inside the document length.

**Does BSON include a checksum?** [SOURCE 1] No. It relies on the surrounding protocol or storage layer for integrity checking.

## Web references

- [SOURCE 1] [BSON Specification Version 1.1](https://bsonspec.org/spec.html)
