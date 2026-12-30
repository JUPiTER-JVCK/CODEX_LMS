# Protocol Buffers

**Summary.** [SOURCE 1] Protocol Buffers serialise structured records as compact tag-value pairs using base-128 varints and length-delimited payloads. The wire bytes carry field numbers and wire types only, never field names.

**Extension and MIME type.** `.pb` or `.binpb`, commonly `application/x-protobuf` (generic binary `application/octet-stream`).

**Specification.** [SOURCE 1] Google *Protocol Buffers Encoding* guide.

**Posters.** [TESTED] `protobuf`.

## Matching schema

The encoded bytes do not contain field names or exact declared types. The sample matches this `.proto` definition:

```proto
syntax = "proto3";

message Sample {
  int32 id = 1;
  string label = 2;
  bool active = 3;
}
```

## Structure

[TESTED] The 12-byte proto3 sample encodes `id = 150`, `label = "CODEX"` and `active = true`.

Run `python3 docs/anatomy/research/protobuf-check.py` to emit and check this specimen.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 1 | hdr | Tag 1 | [TESTED] field 1, wire type 0 (VARINT). Low three bits give the wire type; upper bits give field number 1. No field name is stored. |
| 1 | 2 | dat | Value 150 | [TESTED] 150 (base-128 varint). Drop MSB continuation bits and reverse 7-bit groups: (0000001 << 7) | 0010110 = 150. |
| 3 | 1 | hdr | Tag 2 | [TESTED] field 2, wire type 2 (LEN). Wire type 2 means a varint length prefix followed by payload bytes. |
| 4 | 1 | len | String length | [TESTED] 5 bytes. Varint byte length of the UTF-8 string. |
| 5 | 5 | str | String value | [TESTED] CODEX. Five UTF-8 bytes without a terminating NUL. |
| 10 | 1 | hdr | Tag 3 | [TESTED] field 3, wire type 0 (VARINT). Booleans use wire type 0 with value 0 or 1. |
| 11 | 1 | dat | Boolean value | [TESTED] 1 (true). One-byte varint encoding of true. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Tag 0x08 means field 1, wire type 0 (VARINT). Bytes 96 01 decode to 150.
2. [TESTED] Tag 0x12 means field 2, wire type 2 (LEN), followed by length 5 and UTF-8 bytes CODEX.
3. [TESTED] Tag 0x18 means field 3, wire type 0 (VARINT), with value 1 (true).
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] Wire bytes omit field names and distinguish only six wire types (`VARINT`, `I64`, `LEN`, `SGROUP`, `EGROUP`, `I32`). You need the `.proto` file to recover names and distinguish `string` from `bytes` or embedded messages.
- [SOURCE 1] Default serialisation is not canonical: field order is unspecified, and `map` order may vary.
- [TESTED] This sample demonstrates `VARINT` and `LEN` fields only, with no repeated fields, submessages or ZigZag-encoded `sint32`.

## Questions and answers

**Why are field names missing from the bytes?** [SOURCE 1] To keep messages small and allow renaming fields without breaking wire compatibility. Only the numeric tag (`(field_number << 3) | wire_type`) is sent.

**How do base-128 varints work?** [SOURCE 1] Each byte carries seven value bits in the low bits and a continuation flag in the MSB. Groups are stored little-endian, so `96 01` becomes `(1 << 7) | 22 = 150`.

**How can a decoder tell `string` from a nested message?** [SOURCE 1] From the wire bytes alone it cannot: both use wire type 2 (`LEN`). The `.proto` schema tells the decoder how to interpret the payload.

**How are negative `sint32` values encoded?** [SOURCE 1] Using ZigZag encoding (`(n << 1) ^ (n >> 31)`), which maps small negative numbers to small unsigned varints.

**Does Protobuf include a checksum or length header?** [SOURCE 1] No. Framing and integrity checks must be provided by the surrounding file or transport.

## Web references

- [SOURCE 1] [Google Protocol Buffers Encoding guide](https://protobuf.dev/programming-guides/encoding/)
