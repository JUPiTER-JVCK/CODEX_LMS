# JPEG 2000

**Summary.** [SOURCE 1] A JP2 file wraps a JPEG 2000 codestream in named boxes. The image header and colour information sit outside the codestream. Coding parameters and tile data sit inside it.

**Extension and MIME type.** [SOURCE 2] `.jp2` (preferred) or `.jpg2`, with MIME type `image/jp2`.

**Specification.** [SOURCE 1] ITU-T T.800 (August 2002), Annex A for codestream markers and Annex I for JP2.

**Posters.** [TESTED] none.

## Structure

[TESTED] This 175-byte JP2 holds four lossless 8-bit greyscale samples. Run `python3 docs/anatomy/research/jp2-check.py`. The checker builds the boxes and marker segments around the original packet bytes produced by FFmpeg with OpenJPEG. It compares the decoded pixels from ImageMagick and FFmpeg with the original four values.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | len | Box length | [TESTED] 12 bytes. Includes the box header. |
| 4 | 4 | hdr | Box type | [TESTED] jP followed by two spaces. Four-character box identifier. |
| 8 | 4 | sig | Signature bytes | [TESTED] 0D 0A 87 0A. Fixed signature payload. |
| 12 | 4 | len | Box length | [TESTED] 20 bytes. Includes the box header. |
| 16 | 4 | hdr | Box type | [TESTED] ftyp. Four-character box identifier. |
| 20 | 4 | hdr | Brand | [TESTED] jp2 followed by a space. Identifies the JP2 file format. |
| 24 | 4 | hdr | Minor version | [TESTED] 0. JP2 Minor Version field. |
| 28 | 4 | hdr | Compatibility | [TESTED] jp2 followed by a space. Declares JP2 reader compatibility. |
| 32 | 4 | len | Box length | [TESTED] 45 bytes. Includes the box header. |
| 36 | 4 | hdr | Box type | [TESTED] jp2h. Four-character box identifier. |
| 40 | 4 | len | Box length | [TESTED] 22 bytes. Includes the box header. |
| 44 | 4 | hdr | Box type | [TESTED] ihdr. Four-character box identifier. |
| 48 | 4 | len | Height | [TESTED] 2 px. Height of the image. |
| 52 | 4 | len | Width | [TESTED] 2 px. Width of the image. |
| 56 | 2 | len | Component count | [TESTED] 1 component. One greyscale component. |
| 58 | 1 | hdr | Bits per component | [TESTED] 8-bit unsigned. Common precision and signedness. |
| 59 | 1 | hdr | Compression type | [TESTED] 7 (JPEG 2000). Identifies the compression used. |
| 60 | 1 | hdr | Unknown colour space | [TESTED] 0 (known). The colour space is known. |
| 61 | 1 | hdr | IP rights flag | [TESTED] 0 (absent). No Intellectual Property box is declared. |
| 62 | 4 | len | Box length | [TESTED] 15 bytes. Includes the box header. |
| 66 | 4 | hdr | Box type | [TESTED] colr. Four-character box identifier. |
| 70 | 1 | hdr | Colour specification method | [TESTED] 1 (enumerated). An enumerated colour space follows. |
| 71 | 1 | hdr | Precedence | [TESTED] 0. Reserved. Writers set this to zero and readers ignore it. |
| 72 | 1 | hdr | Approximation | [TESTED] 0. Writers set this to zero and readers ignore it. |
| 73 | 4 | hdr | Enumerated colour space | [TESTED] 17 (greyscale). The component is greyscale. |
| 77 | 4 | len | Box length | [TESTED] 98 bytes. Includes the box header. |
| 81 | 4 | hdr | Box type | [TESTED] jp2c. Four-character box identifier. |
| 85 | 2 | sig | SOC marker | [TESTED] 0xFF4F. JPEG 2000 codestream marker. |
| 87 | 2 | sig | SIZ marker | [TESTED] 0xFF51. JPEG 2000 codestream marker. |
| 89 | 2 | len | Marker segment length | [TESTED] 41 bytes. Includes this length field and excludes the marker code. |
| 91 | 2 | hdr | Decoder capabilities | [TESTED] 0. No special capabilities are signalled. |
| 93 | 4 | len | Reference grid X size | [TESTED] 2 grid units. Measured on the codestream reference grid. |
| 97 | 4 | len | Reference grid Y size | [TESTED] 2 grid units. Measured on the codestream reference grid. |
| 101 | 4 | len | Image X origin | [TESTED] 0 grid units. Measured on the codestream reference grid. |
| 105 | 4 | len | Image Y origin | [TESTED] 0 grid units. Measured on the codestream reference grid. |
| 109 | 4 | len | Tile X size | [TESTED] 2 grid units. Measured on the codestream reference grid. |
| 113 | 4 | len | Tile Y size | [TESTED] 2 grid units. Measured on the codestream reference grid. |
| 117 | 4 | len | Tile X origin | [TESTED] 0 grid units. Measured on the codestream reference grid. |
| 121 | 4 | len | Tile Y origin | [TESTED] 0 grid units. Measured on the codestream reference grid. |
| 125 | 2 | len | Codestream component count | [TESTED] 1 component. One SIZ component record follows. |
| 127 | 1 | hdr | Component precision | [TESTED] 8-bit unsigned. Precision and signedness from SIZ. |
| 128 | 1 | len | Horizontal sampling | [TESTED] 1 grid unit. Horizontal separation between component samples. |
| 129 | 1 | len | Vertical sampling | [TESTED] 1 grid unit. Vertical separation between component samples. |
| 130 | 2 | sig | COD marker | [TESTED] 0xFF52. JPEG 2000 codestream marker. |
| 132 | 2 | len | Marker segment length | [TESTED] 12 bytes. Includes this length field and excludes the marker code. |
| 134 | 1 | hdr | Coding style | [TESTED] 0x00. Uses default precincts and omits SOP and EPH markers. |
| 135 | 1 | hdr | Progression order | [TESTED] LRCP. Layer, resolution, component, position. |
| 136 | 2 | len | Quality layers | [TESTED] 1 layer. Number of quality layers. |
| 138 | 1 | hdr | Multiple-component transform | [TESTED] 0 (off). No component transform. |
| 139 | 1 | len | Decomposition levels | [TESTED] 0 levels. One resolution level. |
| 140 | 1 | len | Code-block width | [TESTED] 64 samples. The stored exponent offset is 4. |
| 141 | 1 | len | Code-block height | [TESTED] 64 samples. The stored exponent offset is 4. |
| 142 | 1 | hdr | Code-block style | [TESTED] 0x00. All optional code-block modes are clear. |
| 143 | 1 | hdr | Wavelet transform | [TESTED] 1 (reversible 5/3). Selects the reversible transform. |
| 144 | 2 | sig | QCD marker | [TESTED] 0xFF5C. JPEG 2000 codestream marker. |
| 146 | 2 | len | Marker segment length | [TESTED] 4 bytes. Includes this length field and excludes the marker code. |
| 148 | 1 | hdr | Quantisation style | [TESTED] 2 guard bits, no quantisation. Describes the default quantisation parameters. |
| 149 | 1 | hdr | Sub-band step size | [TESTED] Exponent 8. Single exponent for the only sub-band. |
| 150 | 2 | sig | SOT marker | [TESTED] 0xFF90. JPEG 2000 codestream marker. |
| 152 | 2 | len | Marker segment length | [TESTED] 10 bytes. Includes this length field and excludes the marker code. |
| 154 | 2 | hdr | Tile index | [TESTED] Tile 0. Selects the sole tile. |
| 156 | 4 | len | Tile-part length | [TESTED] 23 bytes. Counts from SOT to the end of the tile-part. |
| 160 | 1 | hdr | Tile-part index | [TESTED] Part 0. First tile-part of this tile. |
| 161 | 1 | len | Tile-part count | [TESTED] 1 part. One part for this tile. |
| 162 | 2 | sig | SOD marker | [TESTED] 0xFF93. JPEG 2000 codestream marker. |
| 164 | 9 | dat | Coded packet | [TESTED] 9 bytes. Encoded packet header and body. This map treats them as one bit-stream region. |
| 173 | 2 | sig | EOC marker | [TESTED] 0xFFD9. JPEG 2000 codestream marker. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Recognise JP2 by its fixed signature box, then read the brand.
2. [TESTED] Read the nested image and colour boxes to find a two-by-two greyscale image.
3. [TESTED] Follow the SOC marker and compare SIZ dimensions with the image header. COD and QCD set the coding defaults.
4. [TESTED] The SOT length ends the tile-part after the coded packet. EOC then closes the codestream.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] The usual `LBox` field counts the entire box. Value 1 introduces an eight-byte `XLBox` length. Value 0 makes the box extend to the end of the file.
- [SOURCE 1] Part 1 specifies reversible and irreversible coding paths. The sample uses the reversible path with one tile-part and one component. [TESTED]
- [TESTED] The map leaves the nine packet bytes together. It does not assign separate byte offsets to their bit-coded packet header and body.
- [SOURCE 1] The mapped JP2 boxes and codestream markers define lengths and fixed signatures. They carry no checksum for the coded packet.

## Questions and answers

**How do I recognise JP2?** [SOURCE 1] The first 12 bytes are `00 00 00 0C 6A 50 20 20 0D 0A 87 0A`. They form a complete signature box.

**What is the difference between JP2 and a raw codestream?** [SOURCE 1] JP2 has a signature box, a file type box and image metadata. The raw codestream begins with the SOC marker `FF 4F` and can be carried inside the `jp2c` box.

**Which box gives the dimensions?** [SOURCE 1] `ihdr`, the first child of `jp2h`. It stores height before width. The SIZ marker segment also supplies image geometry inside the codestream.

**How does this file say it is greyscale?** [TESTED] The `colr` box uses method 1 with enumerated colour space 17. [SOURCE 1] This is the greyscale enumeration.

**What bounds the tile-part?** [SOURCE 1] The SOT field `Psot` counts bytes from the SOT marker through the tile-part data. A zero value has special meaning for the last tile-part. [TESTED] The sample uses a non-zero length of 23 bytes.

**Where does the codestream finish?** [SOURCE 1] The EOC marker `FF D9` marks the end.

## Web references

- [SOURCE 1] [ITU-T T.800 (08/2002), core coding system PDF](https://www.itu.int/rec/dologin_pub.asp?lang=e&id=T-REC-T.800-200208-S!!PDF-E&type=items)
- [SOURCE 2] [RFC 3745, MIME type registrations for JPEG 2000](https://www.rfc-editor.org/rfc/rfc3745)
