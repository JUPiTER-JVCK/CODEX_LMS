# QOI

**Summary.** [SOURCE 1] The Quite OK Image format stores a lossless raster image. A short header gives the dimensions, then byte-aligned chunks describe the pixels in row order, left to right and top to bottom.

**Extension and MIME type.** [SOURCE 2] `.qoi`. [SOURCE 3] ImageMagick uses `image/qoi`. [SOURCE 4] The IANA media type registry has no QOI entry.

**Specification.** [SOURCE 1] Dominic Szablewski's *Quite OK Image Format*, version 1.0, 5 January 2022.

**Posters.** [TESTED] `qoi`.

## Structure

[TESTED] The sample is a 36-byte, 4 × 2 RGBA image with one chunk of each type. Run `python3 docs/anatomy/research/qoi-check.py` from the checkout root. The checker builds the bytes and field list together and prints them as JSON. ImageMagick 7.1.1-43 opened the sample from standard input and returned the expected dimensions and all eight RGBA pixels. A separate run with FFmpeg 7.1.5 returned the same pixels.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | sig | Magic | [TESTED] qoif. Identifies a QOI image. |
| 4 | 4 | len | Width | [TESTED] 4 px. Pixels per row, big-endian. |
| 8 | 4 | len | Height | [TESTED] 2 px. Number of rows, big-endian. |
| 12 | 1 | hdr | Channels | [TESTED] 4 channels. The image has RGB and alpha channels. |
| 13 | 1 | hdr | Colour space | [TESTED] sRGB with linear alpha. Describes the colour values. |
| 14 | 1 | hdr | QOI_OP_RGBA tag | [TESTED] 0xFF. Introduces four explicit channel values. |
| 15 | 4 | dat | RGBA values | [TESTED] R 40, G 50, B 60, A 128. Sets pixel 1. |
| 19 | 1 | hdr | QOI_OP_RGB tag | [TESTED] 0xFE. Introduces three explicit colour values. |
| 20 | 3 | dat | RGB values | [TESTED] R 20, G 30, B 40. Sets pixel 2 and keeps alpha at 128. |
| 23 | 1 | dat | QOI_OP_DIFF | [TESTED] ΔR +1, ΔG −1, ΔB 0. Makes pixel 3 (21, 29, 40, 128). |
| 24 | 1 | dat | QOI_OP_LUMA tag and dg | [TESTED] ΔG +10. Sets the green difference. |
| 25 | 1 | dat | LUMA relative differences | [TESTED] ΔR − ΔG = −1, ΔB − ΔG = +1. Makes pixel 4 (30, 39, 51, 128). |
| 26 | 1 | dat | QOI_OP_INDEX | [TESTED] Slot 22. Recalls the first RGBA value for pixel 5. |
| 27 | 1 | dat | QOI_OP_RUN | [TESTED] 3 pixels. Repeats pixel 5 to fill the row. |
| 28 | 8 | sig | End marker | [TESTED] 00 00 00 00 00 00 00 01. Closes the chunk stream. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Read the dimensions. Expect two rows of four pixels each.
2. [TESTED] Follow the first row. RGBA sets four channels. RGB, DIFF and LUMA then change the colours while keeping alpha at 128.
3. [TESTED] Recall the first pixel's colour and repeat it three times. The end marker follows the second row.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] A valid encoder never writes two consecutive INDEX chunks for the same index. It uses RUN for repeats.
- [SOURCE 1] The header and end marker have fixed sizes of 14 and 8 bytes. The chunks between them have variable lengths. Decode until the dimensions' pixel count is reached.
- [SOURCE 1] RGB arithmetic for DIFF and LUMA wraps modulo 256. Colour values use straight alpha, with each colour channel stored independently of alpha.
- [SOURCE 1] QOI 1.0 defines no checksum. [TESTED] The checker compares the fixed end marker and verifies the dimensions and decoded pixels.
- [TESTED] The checker maps this single generated image. It does not map other QOI files.

## Questions and answers

**How do I recognise QOI?** [SOURCE 1] Look for ASCII `qoif` at byte 0. The next eight bytes hold the width and height, most significant byte first.

**What do the last two header bytes tell me?** [SOURCE 1] Channels is 3 for RGB or 4 for RGBA. Colour space is 0 for sRGB with linear alpha or 1 for all channels linear. Both fields describe the image. The chunk rules are the same for each value.

**What does a chunk depend on before the first pixel?** [SOURCE 1] The previous pixel starts at (0, 0, 0, 255). The 64-slot colour index starts with all four channels zero in every slot.

**How does the colour index choose a slot?** [SOURCE 1] The slot is `(3r + 5g + 7b + 11a) mod 64`. Seeing a colour replaces the value at its slot. [TESTED] The first pixel in this sample lands at slot 22.

**What is the difference between DIFF and LUMA?** [SOURCE 1] DIFF stores three separate changes, each from −2 to +1. LUMA stores the green change from −32 to +31, then the red and blue changes relative to the green change, each from −8 to +7. Both keep the previous alpha.

**Why does a run stop at 62 pixels?** [SOURCE 1] The low six bits store the repeat count minus one. The codes that would represent 63 and 64 share their complete byte with the RGB and RGBA tags. Those two tags take precedence.

**How do I tell where the pixel stream ends?** [SOURCE 1] Count decoded pixels until width × height is reached. The eight-byte end marker follows the last chunk.

## Web references

- [SOURCE 1] [QOI specification 1.0 (Dominic Szablewski)](https://qoiformat.org/qoi-specification.pdf)
- [SOURCE 2] [QOI reference converter (qoiconv.c)](https://raw.githubusercontent.com/phoboslab/qoi/master/qoiconv.c)
- [SOURCE 3] [ImageMagick QOI coder and MIME declaration](https://raw.githubusercontent.com/ImageMagick/ImageMagick/main/coders/qoi.c)
- [SOURCE 4] [IANA media type registry (XML)](https://www.iana.org/assignments/media-types/media-types.xml)
