# Bencode

**Summary.** [SOURCE 1] Bencode (used in BitTorrent `.torrent` metainfo files) encodes byte strings, signed base-10 integers, lists and dictionaries using printable ASCII delimiters with no whitespace.

**Extension and MIME type.** `.bencode` (and `.torrent` for metainfo files, `application/x-bittorrent`).

**Specification.** [SOURCE 1] BitTorrent Enhancement Proposal (BEP) 3, *The BitTorrent Protocol Specification*.

**Posters.** [TESTED] none.

## Structure

[TESTED] The 30-byte sample encodes the dictionary `{"a": 42, "l": [1, 2], "s": "CODEX"}` with keys in sorted raw-byte order.

Run `python3 docs/anatomy/research/bencode-check.py` to emit and check this specimen.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 1 | hdr | Start marker | [TESTED] d. Starts a Bencode dictionary; keys must be raw-byte sorted. |
| 1 | 3 | str | Key a | [TESTED] 1:a. Length-prefixed string key 'a'. |
| 4 | 4 | dat | Integer 42 | [TESTED] i42e. Base-10 signed integer delimited by 'i' and 'e'. |
| 8 | 3 | str | Key l | [TESTED] 1:l. Length-prefixed string key 'l'. |
| 11 | 1 | hdr | List start | [TESTED] l. Starts a Bencode list. |
| 12 | 3 | dat | Element 0 | [TESTED] i1e. Integer 1. |
| 15 | 3 | dat | Element 1 | [TESTED] i2e. Integer 2. |
| 18 | 1 | hdr | List end | [TESTED] e. Closes the list. |
| 19 | 3 | str | Key s | [TESTED] 1:s. Length-prefixed string key 's'. |
| 22 | 2 | len | String prefix | [TESTED] 5:. Decimal byte length followed by colon. |
| 24 | 5 | str | String value | [TESTED] CODEX. Five raw bytes. |
| 29 | 1 | hdr | End marker | [TESTED] e. Closes the top-level dictionary. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] A leading 'd' opens a dictionary whose keys must appear in sorted raw-byte order.
2. [TESTED] Key '1:a' holds integer 'i42e' with no leading zeros.
3. [TESTED] Key '1:l' holds list 'l i1e i2e e'.
4. [TESTED] Key '1:s' holds length-prefixed string '5:CODEX', closed by the outer 'e'.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] Integers forbid leading zeros (`i03e`) and negative zero (`i-0e`). Only `i0e` is valid for zero.
- [SOURCE 1] Dictionary keys must be byte strings sorted strictly as raw bytes.
- [SOURCE 1] Bencode defines no checksum. In `.torrent` files, the SHA-1 `info_hash` covers the exact bencoded bytes of the `info` dictionary.

## Questions and answers

**What are the four Bencode types?** [SOURCE 1] Byte strings (`<len>:<bytes>`), integers (`i<decimal>e`), lists (`l<items>e`) and dictionaries (`d<key><val>...e`).

**Why must dictionary keys be sorted?** [SOURCE 1] So the same dictionary always encodes to one canonical byte sequence, which keeps BitTorrent’s `info_hash` stable.

**Are strings required to be UTF-8?** [SOURCE 1] Raw Bencode strings are arbitrary byte sequences (for example, `pieces` holds concatenated 20-byte SHA-1 hashes). Text fields in `.torrent` files use UTF-8.

**Why is `i-0e` invalid?** [SOURCE 1] BEP 3 forbids negative zero and leading zeros so every integer has one canonical encoding.

**Does Bencode support booleans or floats?** [SOURCE 1] No. Only integers, byte strings, lists and dictionaries exist in Bencode.

## Web references

- [SOURCE 1] [BitTorrent BEP 3, The BitTorrent Protocol Specification](https://www.bittorrent.org/beps/bep_0003.html)
