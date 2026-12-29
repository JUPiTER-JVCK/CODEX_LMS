# Brief: Picture Files, Byte by Byte

Staged from `packages/anatomy/formats.json` on 29 December 2026. The researcher completes it; a checker compares it; Gotti approves it at the gate named in `../PLAN.md`.

| | |
| --- | --- |
| ID | `picture-files` |
| Subtitle | The eleven formats a photo, an icon or a drawing arrives in. |
| Placement | part `algo`, `file='0342-picture-files.gm'`, `after='sound-files'`, sidebar group "File anatomy" |
| Needs | `file-anatomy`, `images` |
| Level and time | intermediate, about 110 minutes by the formula (each sheet counts 5) |
| Sheets | 11 |

## Opening situation

The same small picture as PNG, JPEG, GIF, WebP and BMP. One of them stores its last row first.

## Sections and their IDs

1. `everyday`: `png`, `jpeg`, `gif`, `webp`
2. `windows`: `bmp`, `ico`
3. `drawn`: `svg`
4. `workshop`: `tiff`, `psd`
5. `phone`: `heic`, `avif`
6. `compare`: byte order, palette, checksums, animation, where metadata sits
7. `mistakes`, `practice`

Every format is an `H3` inside its section, with the format key as its ID, then one or two paragraphs, then `SHEET(key, about, chapter)`.

## Exercise ideas

- Find the size of a picture without decoding it, in PNG, GIF, BMP and JPEG
- Compute the padding of a BMP row and turn the rows the right way up
- Follow a TIFF IFD and print three tags
- Count the frames of a GIF by walking its blocks

The builder gives them new IDs that begin with `picture-files-`. An answer may not be readable from the sheet.

## Careful

`formats#parse` already has the reader parse a PNG, and `formats#jpeg` explains the coding. Do not repeat either.

## The formats

| Format | Key | Samples | Questions | Already in the book: link, do not repeat | Posters in the gallery |
| --- | --- | ---: | ---: | --- | --- |
| PNG | `png` | 5 | 11 | `formats#chunks`, `formats#anatomy`, `formats#parse` | `png`, `pngplus` |
| JPEG | `jpeg` | 5 | 13 | `formats#jpeg`, `formats#metadata`, `codes#lossy` | `jpg`, `exif`, `iptc`, `xmp` |
| GIF | `gif` | 5 | 8 | `formats#anatomy` | `gif`, `gif87`, `gif89` |
| WebP | `webp` | 6 | 8 | `formats#everyday` | – |
| BMP | `bmp` | 6 | 14 | `formats#anatomy` | `bmp1`, `bmp3`, `bmp5` |
| ICO | `ico` | 4 | 11 | new | `ico-bmp`, `ico-png` |
| SVG | `svg` | 4 | 5 | `xml#svg`, `images#raster-vector` | – |
| TIFF | `tiff` | 5 | 6 | `formats#metadata`, `images#raw` | `tiff-le`, `tiff-be` |
| PSD | `psd` | 6 | 8 | new | `psd` |
| HEIC | `heic` | 6 | 7 | `formats#metadata` | – |
| AVIF | `avif` | 5 | 5 | new | – |

### What each sheet shows, and where to check it

**PNG** · `png` · .png, .apng. Lossless image made of chunks, each with a length, a type and a CRC-32.

- Specification: [PNG specification (W3C, 3rd edition)](https://www.w3.org/TR/png-3/)
- Samples: RGB + text (137 bytes); Palette (PLTE) (98 bytes); RGBA (93 bytes); Interlaced (Adam7) (138 bytes); 16-bit greyscale (82 bytes)
- Articles: `compression-inside-files`, `container-formats-chunks-boxes-atoms`, `file-forensics-overlays-polyglots-carving`, `file-metadata-and-privacy`, `file-signatures-guide`, `magic-numbers`, `smallest-valid-files`

**JPEG** · `jpeg` · .jpg, .jpeg, .jfif, .jpe. Marker segments of a JPEG/JFIF file: SOI, APP0 JFIF header, APP1 Exif (TIFF IFDs with tag names and values, thumbnail), comments, quantization and Huffman tables, frame and scan headers, entropy-coded scan data with restart markers, EOI and trailing data.

- Specification: [ITU-T T.81](https://www.w3.org/Graphics/JPEG/itu-t81.pdf), [JFIF 1.02](https://www.w3.org/Graphics/JPEG/jfif3.pdf), [ITU-T T.872 (the Adobe APP14 segment)](https://www.itu.int/rec/T-REC-T.872-201206-I/en), [Exif 2.32 (CIPA DC-008)](https://www.cipa.jp/std/documents/e/DC-008-Translation-2019-E.pdf)
- Samples: Baseline + Exif (810 bytes); Progressive (SOF2) (532 bytes); Greyscale (165 bytes); Restart markers (DRI) (341 bytes); 4:4:4 sampling (311 bytes)
- Articles: `file-forensics-overlays-polyglots-carving`, `file-metadata-and-privacy`

**GIF** · `gif` · .gif. Blocks of a GIF87a/89a file: header, logical screen descriptor, global and local colour tables, graphic control, comment, plain text and application extensions (NETSCAPE loop count), image descriptors, LZW image data and the trailer.

- Specification: [GIF89a specification (W3C copy)](https://www.w3.org/Graphics/GIF/spec-gif89a.txt)
- Samples: Animated, two frames (166 bytes); Still image (60 bytes); Interlaced (60 bytes); Animated, looping (135 bytes); Transparent (53 bytes)
- Articles: `file-forensics-overlays-polyglots-carving`, `smallest-valid-files`

**WebP** · `webp` · .webp. Google image format in a RIFF container: VP8 lossy or VP8L lossless data, with optional alpha, animation and metadata chunks.

- Specification: [WebP Container Specification](https://developers.google.com/speed/webp/docs/riff_container)
- Samples: Alpha + XMP (236 bytes); Lossy (VP8) (74 bytes); Lossless (VP8L) (102 bytes); Transparent (ALPH) (238 bytes); Animated (ANIM) (492 bytes); With metadata (EXIF + XMP) (596 bytes)
- Articles: `container-formats-chunks-boxes-atoms`, `file-metadata-and-privacy`

**BMP** · `bmp` · .bmp, .dib. Windows bitmap: a file header, a DIB header that names its version, an optional colour table and rows of pixels.

- Specification: [Microsoft BITMAPINFOHEADER / BITMAPV5HEADER](https://learn.microsoft.com/en-us/windows/win32/gdi/bitmap-structures), [Windows CE BITMAPINFOHEADER (BI_ALPHABITFIELDS)](https://learn.microsoft.com/en-us/previous-versions/windows/embedded/aa452885(v=msdn.10), [Mozilla BMPHeaders.h (52 and 56-byte headers)](https://raw.githubusercontent.com/mozilla-firefox/firefox/main/image/BMPHeaders.h)
- Samples: 8-bit palette (94 bytes); 24-bit (246 bytes); 1-bit monochrome (94 bytes); 16-bit RGB565 (266 bytes); 32-bit with alpha (394 bytes); RLE8 compressed (1,118 bytes)
- Articles: `minecraft-nbt-warcraft-pud-and-heroes-bmp`, `smallest-valid-files`, `why-bmp-images-are-stored-upside-down`

**ICO** · `ico` · .ico, .cur. Windows icon or cursor: a directory of sizes, each pointing to a BMP-style image or a full PNG.

- Specification: [Microsoft Icons (ICONDIR / ICONDIRENTRY)](https://learn.microsoft.com/en-us/previous-versions/ms997538(v=msdn.10), [Mozilla ICOFileHeaders.h (cursor hotspot fields)](https://github.com/mozilla-firefox/firefox/blob/main/image/ICOFileHeaders.h)
- Samples: BMP + PNG icon (1,399 bytes); Two BMP sizes (486 bytes); PNG only (115 bytes); Cursor (.cur) (350 bytes)
- Articles: `smallest-valid-files`, `why-bmp-images-are-stored-upside-down`

**SVG** · `svg` · .svg. Scalable Vector Graphics: XML text with an optional prolog (XML declaration, comments, DOCTYPE) and an <svg> root element whose width, height and viewBox set the drawing size; each top-level element, tag and text run is a field.

- Specification: [SVG 2, Document structure](https://www.w3.org/TR/SVG2/struct.html), [XML 1.0](https://www.w3.org/TR/xml/)
- Samples: Gradient drawing (595 bytes); Minimal (108 bytes); SVG 1.1 with DOCTYPE (314 bytes); BOM, symbol and use (400 bytes)
- Articles: `smallest-valid-files`

**TIFF** · `tiff` · .tif, .tiff, .exif. Tagged Image File Format, the same structure Exif metadata uses: an 8-byte header with the byte order (II or MM), the number 42 and the offset of IFD0. Each IFD lists 12-byte tag entries and the next IFD offset; strip offsets and byte counts point to the pixels.

- Specification: [TIFF Revision 6.0](https://www.itu.int/itudoc/itu-t/com16/tiff-fx/docs/tiff6.pdf), [Exif 2.32 (CIPA DC-008)](https://www.cipa.jp/std/documents/e/DC-008-Translation-2019-E.pdf), [TIFF at the Library of Congress](https://www.loc.gov/preservation/digital/formats/fdd/fdd000022.shtml)
- Samples: RGB with Exif and GPS IFDs (496 bytes); Big-endian 16-bit grey (154 bytes); PackBits in 4 strips (372 bytes); Two pages (320 bytes); Raw Exif blob (128 bytes)
- Articles: `inside-tiff-exif-and-icc-profiles`

**PSD** · `psd` · .psd, .psb. The PSD file format of Adobe Photoshop keeps every layer, mask and blend mode of an image, with one merged picture at the end. A 26-byte header starts with 8BPS; then come colour mode data, image resources (8BIM blocks such as the ICC profile and XMP), layer records with their channels, and the merged image as raw, PackBits or ZIP data. PSB, the large document format, uses version 2 and 8-byte lengths.

- Specification: [Adobe Photoshop File Formats Specification](https://www.adobe.com/devnet-apps/photoshop/fileformatashtml/), [media type image/vnd.adobe.photoshop (IANA)](https://www.iana.org/assignments/media-types/image/vnd.adobe.photoshop)
- Samples: PSD with layers (2,120 bytes); The same as PSB (2,464 bytes); No real merged image (1,816 bytes); 16 bits per channel (3,116 bytes); Indexed colour, flat (1,316 bytes); Cut short (1,600 bytes)
- Articles: `inside-a-psd-file`

**HEIC** · `heic` · .heic, .heif, .heics, .hif. HEIF photo as phones and macOS write it: boxes around images coded with HEVC. meta lists the items (tiles, grid, thumbnail, Exif, XMP), links them and gives each its size, HEVC configuration, colour, rotation and place; mdat holds the coded data. Also covers other HEIF images without an AVIF brand.

- Specification: [ITU-T H.265](https://www.itu.int/rec/T-REC-H.265), [HEIF technical information](https://nokiatech.github.io/heif/technical.html), [image/heic registration](https://www.iana.org/assignments/media-types/image/heic)
- Samples: Grid, like a phone photo (2,080 bytes); One image (661 bytes); With alpha (1,004 bytes); 10-bit HDR (706 bytes); Cropped, turned, mirrored (722 bytes); Exif and XMP (1,388 bytes)
- Articles: `container-formats-chunks-boxes-atoms`, `file-metadata-and-privacy`, `inside-a-heic-photo`

**AVIF** · `avif` · .avif, .avifs. AV1 Image File Format: HEIF boxes around an AV1-coded image. ftyp carries the avif brand; meta holds the pict handler, the primary item, item locations (iloc), item info, and properties such as size (ispe), bit depth (pixi), AV1 config and colour; mdat holds the AV1 data.

- Specification: [AVIF](https://aomediacodec.github.io/av1-avif/)
- Samples: 8-bit 4:2:0 (302 bytes); 4:4:4 (311 bytes); 10-bit (310 bytes); Monochrome (289 bytes); With alpha (484 bytes)
- Articles: `container-formats-chunks-boxes-atoms`
