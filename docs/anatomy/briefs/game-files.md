# Brief: Game Data, Byte by Byte

Staged from `packages/anatomy/formats.json` on 29 December 2026. The researcher completes it; a checker compares it; Gotti approves it at the gate named in `../PLAN.md`.

| | |
| --- | --- |
| ID | `game-files` |
| Subtitle | Eighteen files that games ship, from Doom to Minecraft. |
| Placement | part `algo`, `file='0349-game-files.gm'`, `after='model-files'`, sidebar group "File anatomy" |
| Needs | `file-anatomy`, `archive-files` |
| Level and time | intermediate, about 140 minutes by the formula (each sheet counts 5) |
| Sheets | 18 |

## Opening situation

Games had to load fast from slow disks, so their makers wrote formats of their own. They are small, strict and wonderful to learn from.

## Sections and their IDs

1. `doom`: `wad`
2. `quake`: `quakepak`, `mdl`, `md2`
3. `blocks`: `nbt`, `mca`
4. `maps-and-sprites`: `pud`, `homm2bmp`, `agg`
5. `archives`: `dune2pak`, `fallout1dat`, `fallout2dat`, `ftldat`, `gtvol`, `vpp`
6. `engines`: `rws`, `allegro`, `heapspak`
7. `compare`: no signature at all, and how a reader still recognises the file
8. `mistakes`, `practice`

Every format is an `H3` inside its section, with the format key as its ID, then one or two paragraphs, then `SHEET(key, about, chapter)`.

## Exercise ideas

- List the lumps of a WAD and find the map markers
- Read an NBT tree and print it as JSON
- Tell a Dune II PAK from random bytes by its table alone

The builder gives them new IDs that begin with `game-files-`. An answer may not be readable from the sheet.

## Careful

Every sample was written byte by byte for File Anatomy. No file of a real game is used, and none may be added.

## The formats

| Format | Key | Samples | Questions | Already in the book: link, do not repeat | Posters in the gallery |
| --- | --- | ---: | ---: | --- | --- |
| Doom WAD | `wad` | 4 | 8 | new | – |
| Quake PAK | `quakepak` | 3 | 8 | new | – |
| Quake MDL | `mdl` | 3 | 5 | new | – |
| Quake II MD2 | `md2` | 3 | 6 | new | – |
| Minecraft NBT | `nbt` | 5 | 9 | new | – |
| Minecraft region | `mca` | 4 | 8 | new | – |
| Warcraft II PUD | `pud` | 3 | 5 | new | – |
| Heroes of Might and Magic BMP | `homm2bmp` | 3 | 5 | new | – |
| Heroes of Might and Magic AGG | `agg` | 4 | 5 | new | – |
| Dune II PAK | `dune2pak` | 3 | 5 | new | – |
| Fallout DAT | `fallout1dat` | 3 | 5 | new | – |
| Fallout 2 DAT | `fallout2dat` | 4 | 5 | new | – |
| FTL DAT | `ftldat` | 3 | 8 | new | – |
| Gran Turismo VOL | `gtvol` | 3 | 5 | new | – |
| Saints Row 2 VPP_PC | `vpp` | 3 | 5 | new | – |
| RenderWare binary stream | `rws` | 3 | 5 | new | – |
| Allegro DAT | `allegro` | 4 | 5 | new | – |
| Heaps PAK | `heapspak` | 4 | 5 | new | – |

### What each sheet shows, and where to check it

**Doom WAD** · `wad` · .wad. Doom WAD game data file: a 12-byte header with "IWAD" or "PWAD", the lump count and the directory offset, the lumps as plain blocks, and a directory of 16-byte entries giving each lump's offset, size and 8-byte name, size-0 markers such as MAP01 included.

- Specification: [The Unofficial Doom Specs, v1.666 (Matthew S Fell)](https://www.gamers.org/dhs/helpdocs/dmsp1666.html), [WAD](https://doomwiki.org/wiki/WAD), [Thing](https://doomwiki.org/wiki/Thing), [Linedef](https://doomwiki.org/wiki/Linedef), [PLAYPAL](https://doomwiki.org/wiki/PLAYPAL)
- Samples: PWAD with a one-sector map (346 bytes); IWAD with PLAYPAL (796 bytes); Directory before the lumps (346 bytes); Sprite markers (76 bytes)
- Articles: `doom-wad-and-other-game-archives`

**Quake PAK** · `quakepak` · .pak. Quake and Quake II PACK archive: the ASCII magic PACK, a little-endian directory offset and length, the files stored uncompressed, then a directory of 64-byte entries, each a 56-byte NUL-padded path, the file offset and its size.

- Specification: [Quake `common.c`](https://github.com/id-Software/Quake/blob/master/WinQuake/common.c), [Quake II `qcommon/files.c`](https://github.com/id-Software/Quake-2/blob/master/qcommon/files.c), [`qfiles.h`](https://github.com/id-Software/Quake-2/blob/master/qcommon/qfiles.h)
- Samples: Directory at the end (325 bytes); Directory after the header (325 bytes); Empty archive (12 bytes)
- Articles: `doom-wad-and-other-game-archives`

**Quake MDL** · `mdl` · .mdl. Quake alias model from id Software, the format of its monsters, weapons and pickups: an 84-byte IDPO version 6 header with scale, origin and counts, then palette-indexed skins, texture coordinates, triangles and frames whose vertices are packed into 4 bytes each.

- Specification: [Quake `modelgen.h`](https://github.com/id-Software/Quake/blob/master/WinQuake/modelgen.h), [`model.c`](https://github.com/id-Software/Quake/blob/master/WinQuake/model.c), [`model.h`](https://github.com/id-Software/Quake/blob/master/WinQuake/model.h), [MD2/MDL file format specifications](http://tfc.duke.free.fr/coding/mdl-specs-en.html), [IDST](https://github.com/ValveSoftware/halflife/blob/master/utils/studiomdl/studiomdl.h)
- Samples: Tetrahedron, one frame (308 bytes); Frame group (368 bytes); Skin group (384 bytes)
- Articles: `inside-quake-md2-mdl-and-renderware-models`

**Quake II MD2** · `md2` · .md2. Quake II MD2 model: a 68-byte header with the IDP2 magic, version 8, skin size, counts and lump offsets, then skin names, texture coordinates, triangles, frames of byte-compressed vertices with their scale and translate, and the GL strip and fan command list.

- Specification: [qcommon/qfiles.h](https://github.com/id-Software/Quake-2/blob/master/qcommon/qfiles.h), [ref_gl/gl_model.c](https://github.com/id-Software/Quake-2/blob/master/ref_gl/gl_model.c), [ref_gl/gl_mesh.c](https://github.com/id-Software/Quake-2/blob/master/ref_gl/gl_mesh.c)
- Samples: Tetrahedron, one frame (332 bytes); Two frames (animation) (388 bytes); Triangle fans, no skin (296 bytes)
- Articles: `inside-quake-md2-mdl-and-renderware-models`

**Minecraft NBT** · `nbt` · .nbt, .dat, .schematic, .mcstructure. Minecraft Named Binary Tag (NBT): a tree of typed, named tags under a root TAG_Compound, used by level.dat, player data and structure files, big-endian in Java edition and little-endian in Bedrock edition. Each tag is a type byte, a 16-bit name length, the name and its payload, mapped as one group per tag named by its path. Bedrock’s .mcstructure files and its level.dat, with the 8-byte version and length header, are read too.

- Specification: [NBT format on the Minecraft Wiki](https://minecraft.wiki/w/NBT_format), [NBT specification](https://web.archive.org/web/20110723210920/http://www.minecraft.net/docs/NBT.txt)
- Samples: Level-like compound, every tag type (310 bytes); Deeply nested lists (64 bytes); Empty root compound (4 bytes); Bedrock edition structure (.mcstructure) (357 bytes); Bedrock edition level.dat (185 bytes)
- Articles: `inside-a-minecraft-region-file`, `minecraft-nbt-warcraft-pud-and-heroes-bmp`

**Minecraft region** · `mca` · .mca, .mcr. Minecraft region file (.mca Anvil, .mcr McRegion): up to 32×32 chunks in 4096-byte sectors, with no magic number. The first sector is a table of 1024 chunk locations, each a 3-byte sector offset and a sector count, the second a table of timestamps. Each chunk is a length, a compression byte and NBT data, most often zlib, padded to the end of its last sector.

- Specification: [Region file format](https://minecraft.wiki/w/Region_file_format), [Anvil file format](https://minecraft.wiki/w/Anvil_file_format)
- Samples: Two zlib chunks and a free sector (20,480 bytes); Every compression type (32,768 bytes); McRegion file, chunks of two sectors (24,576 bytes); An entry past the end, a deleted chunk (24,576 bytes)
- Articles: `inside-a-minecraft-region-file`

**Warcraft II PUD** · `pud` · .pud. Warcraft II PUD map: a chain of sections, each a 4-character name, a 32-bit little-endian length and its data, from TYPE with the text WAR2 MAP through the version, players, races, map size, tile map and the 8-byte unit records.

- Specification: [PUD file format description](http://web.archive.org/web/20191231002028/http://cade.datamax.bg/war2x/pudspec.html), [Wargus `pud.cpp`](https://github.com/Wargus/wargus/blob/master/pud.cpp)
- Samples: 32x32 forest map (7,512 bytes); Expansion map with the optional ERAX (1,888 bytes); Map with an ALOW section (1,112 bytes)
- Articles: `minecraft-nbt-warcraft-pud-and-heroes-bmp`

**Heroes of Might and Magic BMP** · `homm2bmp` · .bmp. Heroes of Might and Magic II BMP image from the HEROES2.AGG archive, not a Windows bitmap: a 6-byte header with the 0x0021 magic, width and height, then one palette index byte per pixel, row by row from the top, with no compression and no palette of its own.

- Specification: [fheroes2](https://github.com/ihhub/fheroes2), [Kaitai Struct format gallery entry](https://formats.kaitai.io/heroes_of_might_and_magic_bmp/)
- Samples: 8×4 cursor-style image (38 bytes); 1×1 pixel (7 bytes); Non-square 3×7 (27 bytes)
- Articles: `minecraft-nbt-warcraft-pud-and-heroes-bmp`

**Heroes of Might and Magic AGG** · `agg` · .agg. Heroes of Might and Magic II AGG resource archive: a 16-bit file count, a table of 12-byte entries with each name's 32-bit hash (checked), offset and size, the files stored uncompressed, and a block of 15-byte DOS 8.3 names at the very end in table order.

- Specification: [fheroes2 engine source: AGG reader and name hash (agg_file.cpp)](https://github.com/ihhub/fheroes2/blob/master/src/engine/agg_file.cpp), [fheroes2 engine source: 15-byte name entry (agg_file.h)](https://github.com/ihhub/fheroes2/blob/master/src/engine/agg_file.h), [fheroes2 notes on the Heroes II and Heroes I data files](https://thaddeus002.github.io/fheroes2-WoT/infos/informations.html)
- Samples: Three files (136 bytes); One file (41 bytes); Empty file and unused bytes (74 bytes); Wrong name hash (64 bytes)
- Articles: `doom-wad-and-other-game-archives`

**Dune II PAK** · `dune2pak` · .pak. Westwood Dune II PAK archive: no magic number, a table of entries that each hold a 32-bit little-endian file offset and a NUL-terminated DOS 8.3 name, ended by a zero offset or the archive size, then the stored files, each running to the next offset.

- Specification: [ModdingWiki: PAK Format (Westwood)](https://moddingwiki.shikadi.net/wiki/PAK_Format_(Westwood), [OpenDUNE `src/file.c`](https://github.com/OpenDUNE/OpenDUNE/blob/master/src/file.c)
- Samples: Three files, zero terminator (184 bytes); One file (46 bytes); Table ended by the file size (70 bytes)
- Articles: `doom-wad-and-other-game-archives`

**Fallout DAT** · `fallout1dat` · .dat. Fallout 1 DAT archive: a big-endian header with the directory count and timestamp, the length-prefixed directory names, then one block per directory with its file count and file entries. Each entry shows its storage mode bits (0x20 plain, 0x40 LZSS), offset, original and packed size, and the file data is mapped per file.

- Specification: [DAT file formats (fodev.net, after Shadowbird's notes)](https://fodev.net/files/fo2/dat.html), [DAT file (The Vault, Fallout Wiki)](https://fallout.fandom.com/wiki/DAT_file)
- Samples: Two directories, three plain files (194 bytes); LZSS-compressed entry (69 bytes); Empty root directory (34 bytes)
- Articles: `fallout-ftl-and-saints-row-archives`

**Fallout 2 DAT** · `fallout2dat` · .dat. Fallout 2 DAT archive, little-endian with no magic: file data from byte 0, a directory tree of backslash paths with compressed flag, sizes and offsets, and an 8-byte footer giving the tree size and the file length. Compressed files are zlib streams with their header, deflate data and Adler-32.

- Specification: [DAT file formats (fodev.net, after Shadowbird's notes)](https://fodev.net/files/fo2/dat.html), [Falltergeist DAT2 reader](https://github.com/falltergeist/falltergeist/tree/develop/src/Format/Dat), [RFC 1950: ZLIB Compressed Data Format](https://www.rfc-editor.org/rfc/rfc1950), [DAT file format](https://falloutmods.fandom.com/wiki/DAT_file_format)
- Samples: Stored + zlib files (254 bytes); Stored only (419 bytes); All zlib (250 bytes); Empty archive (12 bytes)
- Articles: `fallout-ftl-and-saints-row-archives`

**FTL DAT** · `ftldat` · .dat. FTL: Faster Than Light resource archive in its pre-1.6.1 layout, as used by data.dat and resource.dat files. A slot count, an index of 32-bit offsets where 0 marks an empty slot, and one entry per file with its data size, path length, forward-slash path and uncompressed bytes.

- Specification: [Slipstream Mod Manager](https://github.com/Vhati/Slipstream-Mod-Manager), [ftl_dat in the Kaitai Struct format gallery](https://formats.kaitai.io/ftl_dat/)
- Samples: Three files and an empty slot (332 bytes); Every slot used (328 bytes); Mostly empty index (151 bytes)
- Articles: `fallout-ftl-and-saints-row-archives`

**Gran Turismo VOL** · `gtvol` · .vol. Gran Turismo 2 (PlayStation) GT2.VOL GTFS volume: the "GTFS" magic, offset and entry counts, a table of 32-bit offsets that are 2048-byte block addresses with the padding in their low 11 bits, a directory of 32-byte entries (timestamp, offset index, flags, name) and the stored files.

- Specification: [Kaitai Struct format gallery description of the GTFS volume](https://formats.kaitai.io/gran_turismo_vol/), [GTVolTools](https://github.com/adeyblue/GTVolTools), [Wikidata Q32096599](https://www.wikidata.org/wiki/Q32096599)
- Samples: Root, two files (8,192 bytes); One file (6,144 bytes); Block-sized file, no root entry (6,144 bytes)
- Articles: `engine-packages-heaps-allegro-gran-turismo`

**Saints Row 2 VPP_PC** · `vpp` · .vpp_pc. Saints Row 2 VPP_PC package, Volition packfile version 4: a 2048-byte header with the magic, names, flags and block sizes, 28-byte directory entries, pools of file names and extensions, then the stored files, one zlib stream when flag bits 0 and 1 are both set, or one zlib stream per file when only bit 0 is set, each block aligned to 2048 bytes.

- Specification: [ASM and VPP file formats](https://saintsrowmods.com/forum/threads/asm-and-vpp-file-formats.8448), [Saints Row 2 VPP_PC](https://formats.kaitai.io/saints_row_2_vpp_pc/), [Gibbed.Volition PackageFileV4.cs](https://github.com/gibbed/Gibbed.Volition/blob/HEAD/projects/Gibbed.Volition.FileFormats/PackageFileV4.cs), [Volition VPP notes](https://saintsrowmods2.github.io/volition-docs/SRTT/formats/vpp)
- Samples: Two stored files (10,240 bytes); Compressed, condensed (10,240 bytes); Three files, path name (10,240 bytes)
- Articles: `fallout-ftl-and-saints-row-archives`

**RenderWare binary stream** · `rws` · .dff, .txd, .rws. RenderWare binary stream (.dff models, .txd texture dictionaries): nested chunks, each a little-endian type, a body size that excludes the 12-byte header and a library ID stamp holding the RenderWare version and build; Clump, Frame List, Geometry List, Geometry, Material, Atomic and Texture Dictionary chunks hold further chunks, with a Struct child for their own fields.

- Specification: [RenderWare binary stream file](https://gtamods.com/wiki/RenderWare_binary_stream_file), [List of RW sections](https://gtamods.com/wiki/List_of_RW_section_IDs), [Library ID stamp](https://gtamods.com/wiki/RenderWare#Version_Numbers), [Clump](https://gtamods.com/wiki/RpClump), [Frame List](https://gtamods.com/wiki/Frame_List_(RW_Section)
- Samples: Clump with one triangle (464 bytes); Empty texture dictionary (40 bytes); RenderWare 3.1 stamp (468 bytes)
- Articles: `inside-quake-md2-mdl-and-renderware-models`

**Allegro DAT** · `allegro` · .dat. Allegro 4 datafile: the packfile magic "slh." or "slh!" (the whole file packed with LZSS), "ALL." and a big-endian object count, then objects that each carry NAME, ORIG and DATE property chunks, a four-character type such as DATA, BMP, FONT or a nested FILE, compressed and uncompressed sizes and the data.

- Specification: [Allegro 4 documentation, "Datafile format"](https://liballeg.org/stabledocs/en/datafile.html), [Allegro 4 datafile API](https://liballeg.org/stabledocs/en/alleg012.html), [Allegro 4.4 source: src/datafile.c and src/lzss.c](https://github.com/liballeg/allegro5/tree/4.4/src)
- Samples: DATA + 8-bit BMP (115 bytes); LZSS-packed file (slh!) (129 bytes); Nested datafile (FILE) (127 bytes); Properties + packed object (161 bytes)
- Articles: `engine-packages-heaps-allegro-gran-turismo`

**Heaps PAK** · `heapspak` · .pak. Heaps game engine resource pak (hxd.fmt.pak): "PAK", a version byte, header and data sizes, a tree of directory and file entries with names, flags, data positions, sizes and Adler-32 checksums, the DATA marker, then the files’ bytes.

- Specification: [hxd/fmt/pak/Reader.hx](https://github.com/HeapsIO/heaps/blob/master/hxd/fmt/pak/Reader.hx), [hxd/fmt/pak/Writer.hx](https://github.com/HeapsIO/heaps/blob/master/hxd/fmt/pak/Writer.hx), [hxd/fmt/pak/Build.hx](https://github.com/HeapsIO/heaps/blob/master/hxd/fmt/pak/Build.hx)
- Samples: A directory and 2 files (119 bytes); 16-byte alignment (144 bytes); 64-bit data position (114 bytes); Nested and empty directories (157 bytes)
- Articles: `engine-packages-heaps-allegro-gran-turismo`
