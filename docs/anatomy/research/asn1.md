# ASN.1 DER

**Summary.** [SOURCE 1] Abstract Syntax Notation One (ASN.1) defines data structures independently of a machine’s byte order. Distinguished Encoding Rules (DER) encode every value as a canonical tag, definite length and value (TLV) sequence.

**Extension and MIME type.** `.der`, `application/x-x509-ca-cert` (for certificates) or `application/octet-stream` for generic DER structures.

**Specification.** [SOURCE 1] ITU-T Recommendation X.690 (*ASN.1 encoding rules: BER, CER and DER*). [SOURCE 2] Microsoft Win32 DER encoding reference.

**Posters.** [TESTED] `asn1`.

## Structure

[TESTED] The 21-byte DER sample wraps five primitive values inside a `SEQUENCE`: an `INTEGER` (`42`), a `BOOLEAN` (`TRUE`), an `OCTET STRING` (`CODEX`), a `UTF8String` (`Hi`) and a `NULL`. OpenSSL `asn1parse` parsed all five elements.

Run `python3 docs/anatomy/research/asn1-check.py` to emit and check this specimen.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 1 | hdr | SEQUENCE tag | [TESTED] 0x30 (Universal, constructed, tag 16). Identifies a DER SEQUENCE containing ordered TLV elements. |
| 1 | 1 | len | SEQUENCE length | [TESTED] 19 bytes. Definite short-form length of the nested elements. |
| 2 | 1 | hdr | INTEGER tag | [TESTED] 0x02 (Universal, primitive, tag 2). Starts an INTEGER value. |
| 3 | 1 | len | INTEGER length | [TESTED] 1 byte. Definite length of the integer value. |
| 4 | 1 | dat | INTEGER value | [TESTED] 42. Minimal big-endian two's-complement encoding of 42. |
| 5 | 1 | hdr | BOOLEAN tag | [TESTED] 0x01 (Universal, primitive, tag 1). Starts a BOOLEAN value. |
| 6 | 1 | len | BOOLEAN length | [TESTED] 1 byte. A BOOLEAN always occupies one content byte. |
| 7 | 1 | dat | BOOLEAN value | [TESTED] 0xFF (TRUE). DER requires 0xFF for TRUE; BER allows any non-zero byte. |
| 8 | 1 | hdr | OCTET STRING tag | [TESTED] 0x04 (Universal, primitive, tag 4). Starts a raw byte string. |
| 9 | 1 | len | OCTET STRING length | [TESTED] 5 bytes. Byte length of the octet string. |
| 10 | 5 | dat | OCTET STRING value | [TESTED] CODEX. Five bytes: 43 4F 44 45 58. |
| 15 | 1 | hdr | UTF8String tag | [TESTED] 0x0C (Universal, primitive, tag 12). Starts a UTF-8 text string. |
| 16 | 1 | len | UTF8String length | [TESTED] 2 bytes. Byte count of the UTF-8 string. |
| 17 | 2 | str | UTF8String value | [TESTED] Hi. Two UTF-8 characters. |
| 19 | 1 | hdr | NULL tag | [TESTED] 0x05 (Universal, primitive, tag 5). Starts a NULL value. |
| 20 | 1 | len | NULL length | [TESTED] 0 bytes. NULL always has zero content bytes. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Read the outer constructed SEQUENCE tag (0x30) and its 19-byte definite length.
2. [TESTED] Each element is a tag, definite length and value. 0x02 01 2A encodes INTEGER 42.
3. [TESTED] Raw bytes use OCTET STRING (0x04) and text uses UTF8String (0x0C).
4. [TESTED] NULL (0x05 00) carries no value bytes and closes the SEQUENCE.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] DER requires definite short- or long-form lengths, minimal integer encodings, `0xFF` for `BOOLEAN TRUE` and sorted elements in `SET` / `SET OF`.
- [SOURCE 1] BER (Basic Encoding Rules) is more permissive: it allows indefinite lengths (terminated by `00 00`), non-minimal lengths, constructed strings and any non-zero byte for `BOOLEAN TRUE`.
- [TESTED] This sample uses short-form lengths and single-byte Universal tags only.

## Questions and answers

**How does DER differ from BER?** [SOURCE 1] DER is a strict canonical subset of BER. Every valid value has one unique DER encoding, which makes it suitable for cryptographic signatures, whereas BER allows multiple encodings including indefinite lengths (`80 ... 00 00`).

**What are the bits inside a tag byte?** [SOURCE 1] Bits 7–6 give the class (`00` Universal, `01` Application, `10` Context-specific, `11` Private), bit 5 marks primitive (`0`) or constructed (`1`), and bits 4–0 give the tag number (`0`–`30`, with `31` reserved for multi-byte tags).

**Why is `BOOLEAN TRUE` encoded as `0xFF`?** [SOURCE 1] BER allows any non-zero byte, but DER restricts `TRUE` to `0xFF` so two encoders always produce identical bytes.

**What does `05 00` mean?** [SOURCE 1] Universal primitive tag 5 is `NULL`, which always has a length of zero and no content bytes.

**Does DER include a checksum?** [SOURCE 1] No. Integrity is normally provided by an outer signature or hash.

## Web references

- [SOURCE 1] [ITU-T X.690, ASN.1 encoding rules (BER, CER, DER)](https://www.itu.int/itu-t/recommendations/rec.aspx?rec=x.690)
- [SOURCE 2] [Microsoft Learn, DER encoding of ASN.1 types](https://learn.microsoft.com/en-us/windows/win32/seccertenroll/about-der-encoding-of-asn-1-types)
