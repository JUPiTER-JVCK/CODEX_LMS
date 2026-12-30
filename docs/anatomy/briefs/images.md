# Reference sections for `images`

Chapter: Digital Images: From Light to Numbers (exists: only the section below is added). Generated from `packages/anatomy` on 29 December 2026.

## Picture files · `#images/picture-files`

23 formats staged, 2 to write. PNG, JPEG and HEIC (with AVIF) are taught in `images#png`, `images#jpeg` and `images#heic`, and `images#which-format` compares them. TIFF also has a byte-explorer lab in `posters#explorer`.

| Group | Format | Key | Samples | Questions | The book teaches it in | Posters |
| --- | --- | --- | ---: | ---: | --- | --- |
| Everyday | PNG | `png` | 5 | 11 | `images#png`, `images#which-format`, `formats#chunks`, `formats#anatomy`, `formats#parse` | `png`, `pngplus` |
| Everyday | JPEG | `jpeg` | 5 | 13 | `images#jpeg`, `images#which-format`, `formats#jpeg`, `formats#metadata`, `codes#lossy` | `jpg`, `exif`, `iptc`, `xmp` |
| Everyday | GIF | `gif` | 5 | 8 | `formats#anatomy` | `gif`, `gif87`, `gif89` |
| Everyday | WebP | `webp` | 6 | 8 | `formats#everyday` | – |
| Everyday | HEIC | `heic` | 6 | 7 | `images#heic`, `images#which-format`, `formats#metadata` | – |
| Everyday | AVIF | `avif` | 5 | 5 | `images#heic`, `images#which-format` | – |
| Everyday | SVG | `svg` | 4 | 5 | `xml#svg`, `images#raster-vector` | – |
| Desktop and print | BMP | `bmp` | 6 | 14 | `formats#anatomy` | `bmp1`, `bmp3`, `bmp5` |
| Desktop and print | ICO | `ico` | 4 | 11 | – | `ico-bmp`, `ico-png` |
| Desktop and print | TIFF | `tiff` | 5 | 6 | `formats#metadata`, `images#raw`, `posters#explorer` | `tiff-le`, `tiff-be` |
| Desktop and print | PSD | `psd` | 6 | 8 | – | `psd` |
| Desktop and print | ICC profile | `icc` | 3 | 5 | `images#profiles` | – |
| Medicine and maps | DICOM | `dicom` | 4 | 6 | `sec-files#layouts` | `dicom` |
| Medicine and maps | NITF | `nitf` | 4 | 5 | – | – |
| Games and graphics cards | DDS | `dds` | 5 | 9 | – | – |
| Games and graphics cards | TGA | `tga` | 6 | 9 | – | – |
| Games and graphics cards | PSX TIM | `tim` | 4 | 5 | – | – |
| From the past | PCX | `pcx` | 4 | 8 | – | `pcx16`, `pcx256` |
| From the past | DCX | `dcx` | 4 | 5 | – | – |
| From the past | PIF | `pif` | 5 | 5 | – | `pif` |
| From the past | WMF | `wmf` | 4 | 6 | – | `wmf`, `wmf2`, `emf` |
| From the past | XWD | `xwd` | 4 | 6 | – | – |
| From the past | GIMP brush | `gbr` | 4 | 5 | – | – |

**To write:** QOI, JPEG 2000.

<details><summary>What each sheet shows, and where to check it</summary>

**PNG** · .png, .apng. Lossless image made of chunks, each with a length, a type and a CRC-32.

- Specification: [PNG specification (W3C, 3rd edition)](https://www.w3.org/TR/png-3/)
- Samples: RGB + text (137 bytes); Palette (PLTE) (98 bytes); RGBA (93 bytes); Interlaced (Adam7) (138 bytes); 16-bit greyscale (82 bytes)

**JPEG** · .jpg, .jpeg, .jfif, .jpe. Marker segments of a JPEG/JFIF file: SOI, APP0 JFIF header, APP1 Exif (TIFF IFDs with tag names and values, thumbnail), comments, quantization and Huffman tables, frame and scan headers, entropy-coded scan data with restart markers, EOI and trailing data.

- Specification: [ITU-T T.81](https://www.w3.org/Graphics/JPEG/itu-t81.pdf), [JFIF 1.02](https://www.w3.org/Graphics/JPEG/jfif3.pdf), [ITU-T T.872 (the Adobe APP14 segment)](https://www.itu.int/rec/T-REC-T.872-201206-I/en), [Exif 2.32 (CIPA DC-008)](https://www.cipa.jp/std/documents/e/DC-008-Translation-2019-E.pdf)
- Samples: Baseline + Exif (810 bytes); Progressive (SOF2) (532 bytes); Greyscale (165 bytes); Restart markers (DRI) (341 bytes); 4:4:4 sampling (311 bytes)

**GIF** · .gif. Blocks of a GIF87a/89a file: header, logical screen descriptor, global and local colour tables, graphic control, comment, plain text and application extensions (NETSCAPE loop count), image descriptors, LZW image data and the trailer.

- Specification: [GIF89a specification (W3C copy)](https://www.w3.org/Graphics/GIF/spec-gif89a.txt)
- Samples: Animated, two frames (166 bytes); Still image (60 bytes); Interlaced (60 bytes); Animated, looping (135 bytes); Transparent (53 bytes)

**WebP** · .webp. Google image format in a RIFF container: VP8 lossy or VP8L lossless data, with optional alpha, animation and metadata chunks.

- Specification: [WebP Container Specification](https://developers.google.com/speed/webp/docs/riff_container)
- Samples: Alpha + XMP (236 bytes); Lossy (VP8) (74 bytes); Lossless (VP8L) (102 bytes); Transparent (ALPH) (238 bytes); Animated (ANIM) (492 bytes); With metadata (EXIF + XMP) (596 bytes)

**HEIC** · .heic, .heif, .heics, .hif. HEIF photo as phones and macOS write it: boxes around images coded with HEVC. meta lists the items (tiles, grid, thumbnail, Exif, XMP), links them and gives each its size, HEVC configuration, colour, rotation and place; mdat holds the coded data. Also covers other HEIF images without an AVIF brand.

- Specification: [ITU-T H.265](https://www.itu.int/rec/T-REC-H.265), [HEIF technical information](https://nokiatech.github.io/heif/technical.html), [image/heic registration](https://www.iana.org/assignments/media-types/image/heic)
- Samples: Grid, like a phone photo (2,080 bytes); One image (661 bytes); With alpha (1,004 bytes); 10-bit HDR (706 bytes); Cropped, turned, mirrored (722 bytes); Exif and XMP (1,388 bytes)

**AVIF** · .avif, .avifs. AV1 Image File Format: HEIF boxes around an AV1-coded image. ftyp carries the avif brand; meta holds the pict handler, the primary item, item locations (iloc), item info, and properties such as size (ispe), bit depth (pixi), AV1 config and colour; mdat holds the AV1 data.

- Specification: [AVIF](https://aomediacodec.github.io/av1-avif/)
- Samples: 8-bit 4:2:0 (302 bytes); 4:4:4 (311 bytes); 10-bit (310 bytes); Monochrome (289 bytes); With alpha (484 bytes)

**SVG** · .svg. Scalable Vector Graphics: XML text with an optional prolog (XML declaration, comments, DOCTYPE) and an <svg> root element whose width, height and viewBox set the drawing size; each top-level element, tag and text run is a field.

- Specification: [SVG 2, Document structure](https://www.w3.org/TR/SVG2/struct.html), [XML 1.0](https://www.w3.org/TR/xml/)
- Samples: Gradient drawing (595 bytes); Minimal (108 bytes); SVG 1.1 with DOCTYPE (314 bytes); BOM, symbol and use (400 bytes)

**BMP** · .bmp, .dib. Windows bitmap: a file header, a DIB header that names its version, an optional colour table and rows of pixels.

- Specification: [Microsoft BITMAPINFOHEADER / BITMAPV5HEADER](https://learn.microsoft.com/en-us/windows/win32/gdi/bitmap-structures), [Windows CE BITMAPINFOHEADER (BI_ALPHABITFIELDS)](https://learn.microsoft.com/en-us/previous-versions/windows/embedded/aa452885(v=msdn.10)), [Mozilla BMPHeaders.h (52 and 56-byte headers)](https://raw.githubusercontent.com/mozilla-firefox/firefox/main/image/BMPHeaders.h)
- Samples: 8-bit palette (94 bytes); 24-bit (246 bytes); 1-bit monochrome (94 bytes); 16-bit RGB565 (266 bytes); 32-bit with alpha (394 bytes); RLE8 compressed (1,118 bytes)

**ICO** · .ico, .cur. Windows icon or cursor: a directory of sizes, each pointing to a BMP-style image or a full PNG.

- Specification: [Microsoft Icons (ICONDIR / ICONDIRENTRY)](https://learn.microsoft.com/en-us/previous-versions/ms997538(v=msdn.10)), [Mozilla ICOFileHeaders.h (cursor hotspot fields)](https://github.com/mozilla-firefox/firefox/blob/main/image/ICOFileHeaders.h)
- Samples: BMP + PNG icon (1,399 bytes); Two BMP sizes (486 bytes); PNG only (115 bytes); Cursor (.cur) (350 bytes)

**TIFF** · .tif, .tiff, .exif. Tagged Image File Format, the same structure Exif metadata uses: an 8-byte header with the byte order (II or MM), the number 42 and the offset of IFD0. Each IFD lists 12-byte tag entries and the next IFD offset; strip offsets and byte counts point to the pixels.

- Specification: [TIFF Revision 6.0](https://www.itu.int/itudoc/itu-t/com16/tiff-fx/docs/tiff6.pdf), [Exif 2.32 (CIPA DC-008)](https://www.cipa.jp/std/documents/e/DC-008-Translation-2019-E.pdf), [TIFF at the Library of Congress](https://www.loc.gov/preservation/digital/formats/fdd/fdd000022.shtml)
- Samples: RGB with Exif and GPS IFDs (496 bytes); Big-endian 16-bit grey (154 bytes); PackBits in 4 strips (372 bytes); Two pages (320 bytes); Raw Exif blob (128 bytes)

**PSD** · .psd, .psb. The PSD file format of Adobe Photoshop keeps every layer, mask and blend mode of an image, with one merged picture at the end. A 26-byte header starts with 8BPS; then come colour mode data, image resources (8BIM blocks such as the ICC profile and XMP), layer records with their channels, and the merged image as raw, PackBits or ZIP data. PSB, the large document format, uses version 2 and 8-byte lengths.

- Specification: [Adobe Photoshop File Formats Specification](https://www.adobe.com/devnet-apps/photoshop/fileformatashtml/), [media type image/vnd.adobe.photoshop (IANA)](https://www.iana.org/assignments/media-types/image/vnd.adobe.photoshop)
- Samples: PSD with layers (2,120 bytes); The same as PSB (2,464 bytes); No real merged image (1,816 bytes); 16 bits per channel (3,116 bytes); Indexed colour, flat (1,316 bytes); Cut short (1,600 bytes)

**ICC profile** · .icc, .icm. ICC colour profile: a 128-byte header with the profile size, version, device class, colour spaces, rendering intent, D50 illuminant and MD5 profile ID, then a tag table of signature, offset and size entries pointing to typed data elements such as mluc text, XYZ numbers and tone curves.

- Specification: [ICC.1:2022, Image technology colour management, profile version 4.4](https://www.color.org/specification/ICC.1-2022-05.pdf), [ICC.1:2001-04, profile version 2.4](https://www.color.org/ICC_Minor_Revision_for_Web.pdf), [ICC specifications index](https://www.color.org/icc_specs2.xalter)
- Samples: v4 sRGB display (584 bytes); v2 greyscale (384 bytes); v4 input with curve tables (700 bytes)

**DICOM** · .dcm, .dicom. DICOM Part 10 medical image file: a 128-byte preamble, the DICM prefix, the File Meta Information group with the transfer syntax, then data elements of tag, VR, length and value, from patient and study attributes to Pixel Data.

- Specification: [DICOM PS3.10 Media Storage and File Format, chapter 7](https://dicom.nema.org/medical/dicom/current/output/html/part10.html#chapter_7), [PS3.5 Data Structures and Encoding, sections 7 and A.4](https://dicom.nema.org/medical/dicom/current/output/html/part05.html#chapter_7), [PS3.6 Data Dictionary](https://dicom.nema.org/medical/dicom/current/output/html/part06.html), [PS3.5 section 6.1.2.5](https://dicom.nema.org/medical/dicom/current/output/html/part05.html#sect_6.1.2.5), [PS3.3 section C.12.1.1.2](https://dicom.nema.org/medical/dicom/current/output/html/part03.html#sect_C.12.1.1.2)
- Samples: Explicit VR, 8-bit greyscale (764 bytes); Implicit VR little endian (758 bytes); Sequence with undefined length (976 bytes); 16-bit pixels (OW) (732 bytes)

**NITF** · .ntf, .nitf, .nsf. National Imagery Transmission Format 2.1 and its NATO twin NSIF 1.0: an ASCII file header of fixed-width fields with the version, complexity level, date, title and a 167-byte security block, then a table of segment lengths. Image, graphic, text and data extension segments follow, each a subheader of named ASCII fields and its data.

- Specification: [Joint BIIF Profile JBP-2024.1 (NSG Standards Registry), the current definition of NITF 2.1](https://nsgreg.nga.mil/doc/view?i=5582), [MIL-STD-2500C, NITF version 2.1 (EverySpec copy)](https://everyspec.com/MIL-STD/MIL-STD-2000-2999/MIL-STD-2500C_2997/), [STANAG 4545 Edition 1, NSIF 1.0 (EverySpec copy)](https://everyspec.com/NATO/NATO-STANAG/STANAG-4545%28EDITION1%29_6294/), [NITF Extensions compendium STDI-0002](https://nsgreg.nga.mil/doc/view?i=5584), [MIL-STD-2500A, NITF version 2.0 (EverySpec copy)](https://everyspec.com/MIL-STD/MIL-STD-2000-2999/MIL-STD-2500A_2996/)
- Samples: 8-bit grey image (907 bytes); RGB, pixel interleaved (917 bytes); Image + text segment (1,240 bytes); NSIF 1.0 with geolocation and DES (1,282 bytes)

**DDS** · .dds. DirectDraw Surface texture: the "DDS " magic, a 124-byte header with the size, mip count and pixel format (FourCC or bit masks), an optional DX10 header with the DXGI format, then every mip level of every face and array slice.

- Specification: [DDS_HEADER](https://learn.microsoft.com/en-us/windows/win32/direct3ddds/dds-header), [DDS_PIXELFORMAT](https://learn.microsoft.com/en-us/windows/win32/direct3ddds/dds-pixelformat), [DDS_HEADER_DXT10](https://learn.microsoft.com/en-us/windows/win32/direct3ddds/dds-header-dxt10), [Textures with alpha channels (DXT2 to DXT5)](https://learn.microsoft.com/en-us/windows/win32/direct3d9/textures-with-alpha-channels)
- Samples: DXT1 with mipmaps (312 bytes); DXT1, one level (160 bytes); DXT5 (BC3) (192 bytes); Uncompressed RGBA (192 bytes); DX10 cube map (532 bytes)

**TGA** · .tga, .icb, .vda, .vst. Truevision TGA: an 18-byte header with the image type, size and pixel depth, an optional image ID and colour map, pixels stored raw or as run-length packets, and the TGA 2.0 extension area and footer at the end.

- Specification: [Truevision TGA File Format Specification, version 2.0 (1989)](https://www.opennet.ru/docs/formats/targa.pdf)
- Samples: RLE + TGA 2.0 footer (592 bytes); Uncompressed true-colour (210 bytes); RLE true-colour (50 bytes); Colour-mapped (91 bytes); Greyscale (82 bytes); 32-bit with alpha (274 bytes)

**PSX TIM** · .tim. PlayStation TIM texture: an 8-byte header with the 0x10 ID and the pixel mode flags, an optional CLUT block of 16-bit colours, and an image block placed at an X, Y position in the console's video memory.

- Specification: [psx-spx: CDROM File Formats, TIM](https://psx-spx.consoledev.net/cdromfileformats/)
- Samples: 4-bit with a CLUT (128 bytes); 8-bit with a 256-colour CLUT (576 bytes); 16-bit direct colour (52 bytes); 24-bit (44 bytes)

**PCX** · .pcx, .pcc. ZSoft PCX image: a 128-byte header with the version, RLE encoding, bit depth, image window, DPI, 16-colour EGA palette, plane count and bytes per line, then run-length encoded scan lines and, in 8-bit files, a 256-colour VGA palette after a 0x0C marker at the end.

- Specification: [ZSoft PCX File Format Technical Reference Manual](https://web.archive.org/web/20100206055706/http://www.qzx.com/pc-gpe/pcx.txt), [Encyclopedia of Graphics File Formats: PCX](https://www.fileformat.info/format/pcx/egff.htm)
- Samples: 8-bit with VGA palette (993 bytes); 24-bit, three planes (400 bytes); 1-bit black and white (144 bytes); 8-bit greyscale (1,057 bytes)

**DCX** · .dcx. Multi-page PCX (DCX): the 0x3ADE68B1 magic, a table of up to 1023 page offsets ended by a zero, then one complete PCX image per page, each with its 128-byte header, RLE scan lines and optional VGA palette.

- Specification: [ZSoft PCX technical reference (DCX section, Encyclopedia of Graphics File Formats copy)](https://www.fileformat.info/format/pcx/egff.htm), [Library of Congress: PCX format description](https://www.loc.gov/preservation/digital/formats/fdd/fdd000585.shtml)
- Samples: Two pages, full table (4,386 bytes); Three pages, short table (438 bytes); One paletted page (5,005 bytes); Pages out of table order (302 bytes)

**PIF** · .pif. Portable Image Format: the "PIF\0" signature, a 12-byte file header with the file size and pixel data offset, a 16-byte information header with the image type, bits per pixel, size and compression, an optional colour table, then raw or run-length encoded pixels.

- Specification: [PIF Format Specification](https://github.com/gfcwfzkm/PIF-Image-Format/tree/main/Specification), [PIF-Image-Format repository](https://github.com/gfcwfzkm/PIF-Image-Format)
- Samples: Indexed RGB888 + RLE (57 bytes); Raw RGB888 (52 bytes); RLE RGB565 (39 bytes); Black and white (36 bytes); 16 fixed colours (36 bytes)

**WMF** · .wmf. Windows Metafile: an optional 22-byte Aldus placeable header with the bounding box, units per inch and an XOR checksum, an 18-byte META_HEADER, then GDI drawing records, each a size in 16-bit words and a function number, up to META_EOF.

- Specification: [Microsoft KB Q66949, Aldus Placeable Metafiles (archived copy)](https://jeffpar.github.io/kbarchive/kb/066/Q66949/)
- Samples: Placeable + drawing records (216 bytes); No placeable header (70 bytes); Polygon, polyline, round rectangle (170 bytes); Embedded bitmap (STRETCHDIB) (140 bytes)

**XWD** · .xwd. X Window Dump: a big-endian header of 25 32-bit fields with the pixmap format, depth, size, byte order and visual class, then the window name, 12-byte colour map entries and the pixels as scan lines or bit planes.

- Specification: [X11 XWDFile.h (XWD_FILE_VERSION 7)](https://gitlab.freedesktop.org/xorg/proto/xorgproto/-/blob/master/include/X11/XWDFile.h), [xwd(1) manual](https://www.x.org/releases/current/doc/man/man1/xwd.1.xhtml), [Xlib image formats (XImage)](https://www.x.org/releases/current/doc/libX11/libX11/libX11.html#Transferring_Images_between_Client_and_Server)
- Samples: 8-bit PseudoColor (193 bytes); 24-bit TrueColor (174 bytes); 1-bit XYBitmap (147 bytes); XYPixmap bit planes (171 bytes)

**GIMP brush** · .gbr. GIMP brush: a big-endian header with the header size, version, width, height and bytes per pixel, the "GIMP" magic and stroke spacing in version 2, a UTF-8 brush name, then raw greyscale or RGBA pixels.

- Specification: [GIMP brush file format (devel-docs/gbr.txt)](https://gitlab.gnome.org/GNOME/gimp/-/blob/master/devel-docs/gbr.txt), [GIMP manual: Brushes](https://docs.gimp.org/en/gimp-concepts-brushes.html)
- Samples: Version 2 greyscale (191 bytes); RGBA colour brush (192 bytes); Version 1, no magic (94 bytes); UTF-8 brush name (64 bytes)

</details>
