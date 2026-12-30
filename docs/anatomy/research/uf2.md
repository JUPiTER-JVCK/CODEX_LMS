# UF2

**Summary.** [SOURCE 1] USB Flashing Format uses self-contained 512-byte blocks, each with identifiers, a header and space for a payload. Blocks carry the data needed to place their payloads when a compatible bootloader receives them.

**Extension and MIME type.** [SOURCE 1] `.uf2`. [SOURCE 3] `application/octet-stream` is a generic MIME type for binary transport.

**Specification.** [SOURCE 1] Microsoft UF2 format documentation. [SOURCE 2] The project registry assigns the sample's family ID to RP2040.

**Posters.** [TESTED] `uf2`.

## Structure

[TESTED] The 512-byte fixture has one block with four ASCII bytes. Microsoft's `uf2conv.py` read the header and extracted the expected bytes. This sample is for reading. Do not flash it.

Run `python3.12 docs/anatomy/research/uf2-check.py` to generate and check this sample.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | sig | First magic | [TESTED] 0x0A324655. The bytes spell UF2 followed by LF. |
| 4 | 4 | sig | Second magic | [TESTED] 0x9E5D5157. Second word of the block signature. |
| 8 | 4 | hdr | Flags | [TESTED] 0x00002000. Declares a family ID. |
| 12 | 4 | len | Target address | [TESTED] 0x10000000. Example destination address in the record. |
| 16 | 4 | len | Payload size | [TESTED] 4 bytes. Number of bytes before the padding. |
| 20 | 4 | hdr | Block number | [TESTED] Block 0. Zero-based sequence number. |
| 24 | 4 | len | Total blocks | [TESTED] 1 block. Total number of blocks in this file. |
| 28 | 4 | hdr | Family ID | [TESTED] 0xE48BFF56 (RP2040). Family named by the flag. |
| 32 | 4 | dat | Payload | [TESTED] WAVE. Four illustrative text bytes. |
| 36 | 472 | gap | Padding | [TESTED] 472 zero bytes. Fills the rest of the 476-byte data area. |
| 508 | 4 | sig | End magic | [TESTED] 0x0AB16F30. Required word at the end of the block. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Read both initial magic words, the family flag and the four-byte payload size.
2. [TESTED] Take the four payload bytes and skip the padding.
3. [TESTED] Confirm the final magic word at byte 508.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] A block reserves 476 bytes between the header and final magic. Its payload size says how many data bytes to take. Flagged extensions can use part of the space.
- [SOURCE 1] The family flag makes the final header word a family ID. A bootloader can use it to disregard blocks for other devices.
- [TESTED] There is no MD5 extension in this sample. [SOURCE 1] The format defines a flag for an optional MD5 extension.

## Questions and answers

**How is a block recognised?** [SOURCE 1] It has two magic words at offsets 0 and 4 and a final magic word at offset 508. Each is little-endian.

**Which field gives the destination?** [SOURCE 1] The four-byte target address. The payload length gives the byte count at that address.

**Why are there block numbers?** [SOURCE 1] The block number and total count help a target determine when it has received the complete file, even when the arriving block order differs.

**What follows the payload in this sample?** [TESTED] Zero padding fills the rest of the data area. The final magic sits at byte 508.

**What does the family ID mean here?** [SOURCE 2] The value `0xE48BFF56` names RP2040. [TESTED] The header sets the flag that gives this word its family-ID meaning.

## Web references

- [SOURCE 1] [Microsoft UF2 format and reference tools](https://github.com/microsoft/uf2)
- [SOURCE 2] [Microsoft UF2 family ID registry](https://raw.githubusercontent.com/microsoft/uf2/master/utils/uf2families.json)
- [SOURCE 3] [IANA media type registry](https://www.iana.org/assignments/media-types/media-types.xml)
