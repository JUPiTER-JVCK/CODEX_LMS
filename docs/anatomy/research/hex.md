# Intel HEX

**Summary.** [SOURCE 1] Intel HEX represents addressed bytes as lines of ASCII hexadecimal. Each record starts with a colon and carries a byte count, address, type and checksum.

**Extension and MIME type.** [SOURCE 1] `.hex`. [SOURCE 2] `text/plain` is a generic MIME type for the ASCII text; it identifies no particular record format.

**Specification.** [SOURCE 1] Arm Keil's *Intel HEX File Format*, documenting the Intel record types and worked examples.

**Posters.** [TESTED] `hex`.

## Structure

[TESTED] The 51-byte text fixture sets an extended linear address, places four bytes at `0x00010010` and ends the file. SRecord `srec_cat` validated and decoded it.

Run `python3.12 docs/anatomy/research/hex-check.py` to generate and check this sample.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 1 | sig | Record start | [TESTED] Colon. Introduces a text record. |
| 1 | 2 | len | Byte count | [TESTED] 2 bytes. Counts decoded data bytes. |
| 3 | 4 | len | Address | [TESTED] 0x0000. 16-bit record address. |
| 7 | 2 | hdr | Record type | [TESTED] 04. Selects the record meaning. |
| 9 | 4 | dat | Extended linear address | [TESTED] Upper address 0x0001. Replaces the upper 16 address bits. |
| 13 | 2 | chk | Checksum | [TESTED] 0xF9. Two's complement of the decoded byte sum. |
| 15 | 2 | gap | Line ending | [TESTED] CRLF. Ends this record line. |
| 17 | 1 | sig | Record start | [TESTED] Colon. Introduces a text record. |
| 18 | 2 | len | Byte count | [TESTED] 4 bytes. Counts decoded data bytes. |
| 20 | 4 | len | Address | [TESTED] 0x0010. 16-bit record address. |
| 24 | 2 | hdr | Record type | [TESTED] 00. Selects the record meaning. |
| 26 | 8 | dat | Data | [TESTED] WAVE. Four data bytes at the effective address. |
| 34 | 2 | chk | Checksum | [TESTED] 0xB9. Two's complement of the decoded byte sum. |
| 36 | 2 | gap | Line ending | [TESTED] CRLF. Ends this record line. |
| 38 | 1 | sig | Record start | [TESTED] Colon. Introduces a text record. |
| 39 | 2 | len | Byte count | [TESTED] 0 bytes. Counts decoded data bytes. |
| 41 | 4 | len | Address | [TESTED] 0x0000. 16-bit record address. |
| 45 | 2 | hdr | Record type | [TESTED] 01. Selects the record meaning. |
| 47 | 2 | chk | Checksum | [TESTED] 0xFF. Two's complement of the decoded byte sum. |
| 49 | 2 | gap | Line ending | [TESTED] CRLF. Ends this record line. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Set the upper address bits to 0x0001.
2. [TESTED] Place four bytes at 0x00010010 and check the byte sum.
3. [TESTED] Read the zero-length end-of-file record.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] The byte count is one decoded byte. It can describe up to 255 data bytes in a record.
- [SOURCE 1] Extended linear and extended segment address records use different base calculations. This fixture uses the linear form. [TESTED]
- [TESTED] The sample carries a short text payload. The checker extracts it without programming any device.

## Questions and answers

**What does one byte look like in a record?** [SOURCE 1] It takes two ASCII hexadecimal digits.

**Where does the line's address go?** [SOURCE 1] The two-byte address field is an offset within the current base for a data record.

**How is the base set in this sample?** [TESTED] A type 04 record carries `0001`. Shifting it left by 16 yields base `0x00010000`.

**What does the checksum include?** [SOURCE 1] The byte count, both address bytes, record type and all data bytes. Adding the checksum makes the low eight bits of the total zero.

**What ends the file?** [SOURCE 1] A type 01 record with zero data bytes. [TESTED] The text record is `:00000001FF`.

## Web references

- [SOURCE 1] [Arm Keil, Intel HEX file format](https://www.keil.com/support/docs/1584/_hlp_hexfile.htm)
- [SOURCE 2] [IANA media type registry](https://www.iana.org/assignments/media-types/media-types.xml)
