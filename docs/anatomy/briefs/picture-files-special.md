# Brief: Special Pictures: Medicine, Maps, Games and the Past

Staged from `packages/anatomy/formats.json` on 29 December 2026. The researcher completes it; a checker compares it; Gotti approves it at the gate named in `../PLAN.md`.

| | |
| --- | --- |
| ID | `picture-files-special` |
| Subtitle | Twelve formats that exist because somebody needed something the others did not have. |
| Placement | part `algo`, `file='0343-picture-files-special.gm'`, `after='picture-files'`, sidebar group "File anatomy" |
| Needs | `picture-files` |
| Level and time | intermediate, about 110 minutes by the formula (each sheet counts 5) |
| Sheets | 12 |

## Opening situation

A hospital scan, a satellite photo, a texture for a graphics card and a fax of several pages. Each format answers a different demand.

## Sections and their IDs

1. `colour`: `icc`
2. `exact`: `dicom`, `nitf`
3. `graphics-card`: `dds`, `tga`
4. `run-length`: `pcx`, `dcx`, `pif`
5. `machines`: `tim`, `xwd`, `gbr`
6. `recorded-drawing`: `wmf`
7. `compare`, `mistakes`, `practice`

Every format is an `H3` inside its section, with the format key as its ID, then one or two paragraphs, then `SHEET(key, about, chapter)`.

## Exercise ideas

- Undo PCX run-length coding
- Read a 16-bit TIM colour into red, green and blue
- Walk DICOM data elements in explicit VR and print tag, VR and length

The builder gives them new IDs that begin with `picture-files-special-`. An answer may not be readable from the sheet.

## Careful

`images#profiles` is the home of colour profiles. A DICOM file can hold patient data: say so in the text, and use only the supplied samples.

## The formats

| Format | Key | Samples | Questions | Already in the book: link, do not repeat | Posters in the gallery |
| --- | --- | ---: | ---: | --- | --- |
| ICC profile | `icc` | 3 | 5 | `images#profiles` | – |
| DICOM | `dicom` | 4 | 6 | `sec-files#layouts` | `dicom` |
| NITF | `nitf` | 4 | 5 | new | – |
| DDS | `dds` | 5 | 9 | new | – |
| TGA | `tga` | 6 | 9 | new | – |
| PCX | `pcx` | 4 | 8 | new | `pcx16`, `pcx256` |
| DCX | `dcx` | 4 | 5 | new | – |
| PIF | `pif` | 5 | 5 | new | `pif` |
| PSX TIM | `tim` | 4 | 5 | new | – |
| WMF | `wmf` | 4 | 6 | new | `wmf`, `wmf2`, `emf` |
| XWD | `xwd` | 4 | 6 | new | – |
| GIMP brush | `gbr` | 4 | 5 | new | – |

### What each sheet shows, and where to check it

**ICC profile** · `icc` · .icc, .icm. ICC colour profile: a 128-byte header with the profile size, version, device class, colour spaces, rendering intent, D50 illuminant and MD5 profile ID, then a tag table of signature, offset and size entries pointing to typed data elements such as mluc text, XYZ numbers and tone curves.

- Specification: [ICC.1:2022, Image technology colour management, profile version 4.4](https://www.color.org/specification/ICC.1-2022-05.pdf), [ICC.1:2001-04, profile version 2.4](https://www.color.org/ICC_Minor_Revision_for_Web.pdf), [ICC specifications index](https://www.color.org/icc_specs2.xalter)
- Samples: v4 sRGB display (584 bytes); v2 greyscale (384 bytes); v4 input with curve tables (700 bytes)
- Articles: `inside-tiff-exif-and-icc-profiles`

**DICOM** · `dicom` · .dcm, .dicom. DICOM Part 10 medical image file: a 128-byte preamble, the DICM prefix, the File Meta Information group with the transfer syntax, then data elements of tag, VR, length and value, from patient and study attributes to Pixel Data.

- Specification: [DICOM PS3.10 Media Storage and File Format, chapter 7](https://dicom.nema.org/medical/dicom/current/output/html/part10.html#chapter_7), [PS3.5 Data Structures and Encoding, sections 7 and A.4](https://dicom.nema.org/medical/dicom/current/output/html/part05.html#chapter_7), [PS3.6 Data Dictionary](https://dicom.nema.org/medical/dicom/current/output/html/part06.html), [PS3.5 section 6.1.2.5](https://dicom.nema.org/medical/dicom/current/output/html/part05.html#sect_6.1.2.5), [PS3.3 section C.12.1.1.2](https://dicom.nema.org/medical/dicom/current/output/html/part03.html#sect_C.12.1.1.2)
- Samples: Explicit VR, 8-bit greyscale (764 bytes); Implicit VR little endian (758 bytes); Sequence with undefined length (976 bytes); 16-bit pixels (OW) (732 bytes)
- Articles: `dicom-and-nitf-imagery-files`

**NITF** · `nitf` · .ntf, .nitf, .nsf. National Imagery Transmission Format 2.1 and its NATO twin NSIF 1.0: an ASCII file header of fixed-width fields with the version, complexity level, date, title and a 167-byte security block, then a table of segment lengths. Image, graphic, text and data extension segments follow, each a subheader of named ASCII fields and its data.

- Specification: [Joint BIIF Profile JBP-2024.1 (NSG Standards Registry), the current definition of NITF 2.1](https://nsgreg.nga.mil/doc/view?i=5582), [MIL-STD-2500C, NITF version 2.1 (EverySpec copy)](https://everyspec.com/MIL-STD/MIL-STD-2000-2999/MIL-STD-2500C_2997/), [STANAG 4545 Edition 1, NSIF 1.0 (EverySpec copy)](https://everyspec.com/NATO/NATO-STANAG/STANAG-4545%28EDITION1%29_6294/), [NITF Extensions compendium STDI-0002](https://nsgreg.nga.mil/doc/view?i=5584), [MIL-STD-2500A, NITF version 2.0 (EverySpec copy)](https://everyspec.com/MIL-STD/MIL-STD-2000-2999/MIL-STD-2500A_2996/)
- Samples: 8-bit grey image (907 bytes); RGB, pixel interleaved (917 bytes); Image + text segment (1,240 bytes); NSIF 1.0 with geolocation and DES (1,282 bytes)
- Articles: `dicom-and-nitf-imagery-files`

**DDS** · `dds` · .dds. DirectDraw Surface texture: the "DDS " magic, a 124-byte header with the size, mip count and pixel format (FourCC or bit masks), an optional DX10 header with the DXGI format, then every mip level of every face and array slice.

- Specification: [DDS_HEADER](https://learn.microsoft.com/en-us/windows/win32/direct3ddds/dds-header), [DDS_PIXELFORMAT](https://learn.microsoft.com/en-us/windows/win32/direct3ddds/dds-pixelformat), [DDS_HEADER_DXT10](https://learn.microsoft.com/en-us/windows/win32/direct3ddds/dds-header-dxt10), [Textures with alpha channels (DXT2 to DXT5)](https://learn.microsoft.com/en-us/windows/win32/direct3d9/textures-with-alpha-channels)
- Samples: DXT1 with mipmaps (312 bytes); DXT1, one level (160 bytes); DXT5 (BC3) (192 bytes); Uncompressed RGBA (192 bytes); DX10 cube map (532 bytes)
- Articles: `smallest-valid-files`

**TGA** · `tga` · .tga, .icb, .vda, .vst. Truevision TGA: an 18-byte header with the image type, size and pixel depth, an optional image ID and colour map, pixels stored raw or as run-length packets, and the TGA 2.0 extension area and footer at the end.

- Specification: [Truevision TGA File Format Specification, version 2.0 (1989)](https://www.opennet.ru/docs/formats/targa.pdf)
- Samples: RLE + TGA 2.0 footer (592 bytes); Uncompressed true-colour (210 bytes); RLE true-colour (50 bytes); Colour-mapped (91 bytes); Greyscale (82 bytes); 32-bit with alpha (274 bytes)
- Articles: `smallest-valid-files`, `why-bmp-images-are-stored-upside-down`

**PCX** · `pcx` · .pcx, .pcc. ZSoft PCX image: a 128-byte header with the version, RLE encoding, bit depth, image window, DPI, 16-colour EGA palette, plane count and bytes per line, then run-length encoded scan lines and, in 8-bit files, a 256-colour VGA palette after a 0x0C marker at the end.

- Specification: [ZSoft PCX File Format Technical Reference Manual](https://web.archive.org/web/20100206055706/http://www.qzx.com/pc-gpe/pcx.txt), [Encyclopedia of Graphics File Formats: PCX](https://www.fileformat.info/format/pcx/egff.htm)
- Samples: 8-bit with VGA palette (993 bytes); 24-bit, three planes (400 bytes); 1-bit black and white (144 bytes); 8-bit greyscale (1,057 bytes)
- Articles: `retro-raster-pcx-dcx-tim-xwd`

**DCX** · `dcx` · .dcx. Multi-page PCX (DCX): the 0x3ADE68B1 magic, a table of up to 1023 page offsets ended by a zero, then one complete PCX image per page, each with its 128-byte header, RLE scan lines and optional VGA palette.

- Specification: [ZSoft PCX technical reference (DCX section, Encyclopedia of Graphics File Formats copy)](https://www.fileformat.info/format/pcx/egff.htm), [Library of Congress: PCX format description](https://www.loc.gov/preservation/digital/formats/fdd/fdd000585.shtml)
- Samples: Two pages, full table (4,386 bytes); Three pages, short table (438 bytes); One paletted page (5,005 bytes); Pages out of table order (302 bytes)
- Articles: `retro-raster-pcx-dcx-tim-xwd`

**PIF** · `pif` · .pif. Portable Image Format: the "PIF\0" signature, a 12-byte file header with the file size and pixel data offset, a 16-byte information header with the image type, bits per pixel, size and compression, an optional colour table, then raw or run-length encoded pixels.

- Specification: [PIF Format Specification](https://github.com/gfcwfzkm/PIF-Image-Format/tree/main/Specification), [PIF-Image-Format repository](https://github.com/gfcwfzkm/PIF-Image-Format)
- Samples: Indexed RGB888 + RLE (57 bytes); Raw RGB888 (52 bytes); RLE RGB565 (39 bytes); Black and white (36 bytes); 16 fixed colours (36 bytes)
- Articles: `small-image-formats-wmf-gbr-pif`

**PSX TIM** · `tim` · .tim. PlayStation TIM texture: an 8-byte header with the 0x10 ID and the pixel mode flags, an optional CLUT block of 16-bit colours, and an image block placed at an X, Y position in the console's video memory.

- Specification: [psx-spx: CDROM File Formats, TIM](https://psx-spx.consoledev.net/cdromfileformats/)
- Samples: 4-bit with a CLUT (128 bytes); 8-bit with a 256-colour CLUT (576 bytes); 16-bit direct colour (52 bytes); 24-bit (44 bytes)
- Articles: `retro-raster-pcx-dcx-tim-xwd`

**WMF** · `wmf` · .wmf. Windows Metafile: an optional 22-byte Aldus placeable header with the bounding box, units per inch and an XOR checksum, an 18-byte META_HEADER, then GDI drawing records, each a size in 16-bit words and a function number, up to META_EOF.

- Specification: [Microsoft KB Q66949, Aldus Placeable Metafiles (archived copy)](https://jeffpar.github.io/kbarchive/kb/066/Q66949/)
- Samples: Placeable + drawing records (216 bytes); No placeable header (70 bytes); Polygon, polyline, round rectangle (170 bytes); Embedded bitmap (STRETCHDIB) (140 bytes)
- Articles: `small-image-formats-wmf-gbr-pif`

**XWD** · `xwd` · .xwd. X Window Dump: a big-endian header of 25 32-bit fields with the pixmap format, depth, size, byte order and visual class, then the window name, 12-byte colour map entries and the pixels as scan lines or bit planes.

- Specification: [X11 XWDFile.h (XWD_FILE_VERSION 7)](https://gitlab.freedesktop.org/xorg/proto/xorgproto/-/blob/master/include/X11/XWDFile.h), [xwd(1) manual](https://www.x.org/releases/current/doc/man/man1/xwd.1.xhtml), [Xlib image formats (XImage)](https://www.x.org/releases/current/doc/libX11/libX11/libX11.html#Transferring_Images_between_Client_and_Server)
- Samples: 8-bit PseudoColor (193 bytes); 24-bit TrueColor (174 bytes); 1-bit XYBitmap (147 bytes); XYPixmap bit planes (171 bytes)
- Articles: `retro-raster-pcx-dcx-tim-xwd`

**GIMP brush** · `gbr` · .gbr. GIMP brush: a big-endian header with the header size, version, width, height and bytes per pixel, the "GIMP" magic and stroke spacing in version 2, a UTF-8 brush name, then raw greyscale or RGBA pixels.

- Specification: [GIMP brush file format (devel-docs/gbr.txt)](https://gitlab.gnome.org/GNOME/gimp/-/blob/master/devel-docs/gbr.txt), [GIMP manual: Brushes](https://docs.gimp.org/en/gimp-concepts-brushes.html)
- Samples: Version 2 greyscale (191 bytes); RGBA colour brush (192 bytes); Version 1, no magic (94 bytes); UTF-8 brush name (64 bytes)
- Articles: `small-image-formats-wmf-gbr-pif`
