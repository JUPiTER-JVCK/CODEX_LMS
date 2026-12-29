# Brief: 3D Models, Byte by Byte

Staged from `packages/anatomy/formats.json` on 29 December 2026. The researcher completes it; a checker compares it; Gotti approves it at the gate named in `../PLAN.md`.

| | |
| --- | --- |
| ID | `model-files` |
| Subtitle | The same few triangles, seven ways. |
| Placement | part `algo`, `file='0348-model-files.gm'`, `after='program-files'`, sidebar group "File anatomy" |
| Needs | `file-anatomy` |
| Level and time | intermediate, about 75 minutes by the formula (each sheet counts 5) |
| Sheets | 7 |

## Opening situation

A 3D printer, a game and a film studio each want the same cube. None of them accepts the other's file.

## Sections and their IDs

1. `text`: `obj`
2. `triangles`: `stl`
3. `scene`: `gltf`, `fbx`, `blend`
4. `older`: `max3ds`, `gr2`
5. `compare`: units, up axis, shared corners, what is lost on the way from one to another
6. `mistakes`, `practice`

Every format is an `H3` inside its section, with the format key as its ID, then one or two paragraphs, then `SHEET(key, about, chapter)`.

## Exercise ideas

- Count the triangles of a binary STL from its size alone, then from its header
- Work out the volume of a closed mesh in Python
- Read a glTF accessor: offset, type, count

The builder gives them new IDs that begin with `model-files-`. An answer may not be readable from the sheet.

## Careful

3D is new to the book: explain vertex, face and normal before the first sheet.

## The formats

| Format | Key | Samples | Questions | Already in the book: link, do not repeat | Posters in the gallery |
| --- | --- | ---: | ---: | --- | --- |
| OBJ | `obj` | 5 | 7 | new | – |
| STL | `stl` | 5 | 8 | new | – |
| glTF | `gltf` | 6 | 9 | new | – |
| FBX | `fbx` | 6 | 9 | new | – |
| Blender | `blend` | 4 | 7 | new | – |
| 3DS | `max3ds` | 4 | 7 | new | – |
| Granny 3D | `gr2` | 3 | 4 | new | – |

### What each sheet shows, and where to check it

**OBJ** · `obj` · .obj. Wavefront OBJ: a text model, one statement per line. The map names every line: vertices, texture coordinates, normals and faces (numbered), object and group names, smoothing groups, material library and material uses, comments.

- Specification: [Wavefront OBJ](https://paulbourke.net/dataformats/obj/)
- Samples: Cube with UVs and normals (914 bytes); Triangles only (389 bytes); Quads with UVs and normals (907 bytes); Two objects with materials (373 bytes); Smoothing group (592 bytes)
- Articles: `binary-3d-model-formats`, `smallest-valid-files`

**STL** · `stl` · .stl. STL file for 3D printing: a list of triangles with their normals, in binary or ASCII form, shown byte by byte with triangle count and bounding box. The size is checked against the count and every normal against its vertices, and the colour conventions of Materialise Magics and VisCAM are decoded. STL does not store units.

- Specification: [The StL Format](http://www.fabbers.com/tech/STL_Format), [model/stl at IANA](https://www.iana.org/assignments/media-types/model/stl), [Library of Congress, STL binary](https://www.loc.gov/preservation/digital/formats/fdd/fdd000505.shtml)
- Samples: Binary (484 bytes); ASCII (1,060 bytes); Colour, Magics (484 bytes); Colour, VisCAM; header “solid” (484 bytes); Cut short (300 bytes)
- Articles: `inside-an-stl-file`

**glTF** · `gltf` · .glb, .gltf. glTF 2.0: in a GLB, the 12-byte header, the JSON chunk with one field per top-level member (asset, scenes, nodes, meshes, materials, accessors, bufferViews, buffers) and the BIN chunk, where every buffer view is named by the mesh attributes that read it. A JSON .gltf maps its members the same way. glTF 1.0 is read too, as JSON and in its older 20-byte container, with its techniques, programs and GLSL shaders.

- Specification: [glTF 2.0](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html), [glTF 1.0](https://github.com/KhronosGroup/glTF/tree/main/specification/1.0), [KHR_binary_glTF](https://github.com/KhronosGroup/glTF/tree/main/extensions/1.0/Khronos/KHR_binary_glTF)
- Samples: Cube with a material (GLB) (1,944 bytes); Plane without material (GLB) (1,020 bytes); JSON .gltf with an embedded buffer (1,261 bytes); Animated (GLB) (2,036 bytes); Binary glTF 1.0 with shaders (3,001 bytes); JSON .gltf 1.0 (3,821 bytes)
- Articles: `binary-3d-model-formats`, `container-formats-chunks-boxes-atoms`, `file-metadata-and-privacy`, `smallest-valid-files`

**FBX** · `fbx` · .fbx. Binary FBX: the Kaydara header with its byte order and version, then the node tree. Every node record maps its end offset, property count, property list length and name, each typed property (int, float, double, string, raw, and arrays with their zlib sizes) and its child records with the null record that closes them. Versions 7500 and later use 64-bit record fields. Text (ASCII) FBX is mapped statement by statement, with object, connection, vertex and polygon counts.

- Specification: [Blender's description of the binary format](https://code.blender.org/2013/08/fbx-binary-file-format-specification/), [ufbx](https://github.com/ufbx/ufbx)
- Samples: Cube with a material (FBX 7.4) (15,180 bytes); Empty object only (10,204 bytes); Camera (19,228 bytes); FBX 7.5, 64-bit records (640 bytes); Text FBX (7.4) (2,760 bytes); Text FBX (6.1) with a take (1,938 bytes)
- Articles: `binary-3d-model-formats`

**Blender** · `blend` · .blend. Uncompressed .blend file: the header (old 12-byte or Blender 5.0+ 17-byte), then every file block with its code, SDNA index, old address, length and count. The DNA1 catalogue is decoded, so each block is named by its struct type, and datablocks by their ID name (OB, ME, MA...).

- Specification: [Blender developer docs: blend file](https://developer.blender.org/docs/features/core/blend_file/)
- Samples: Blender 5.2 cube (164,413 bytes); 17-byte header, minimal (493 bytes); Old header, 64-bit pointers (456 bytes); 32-bit, big-endian (416 bytes)
- Articles: `compression-inside-files`

**3DS** · `max3ds` · .3ds. 3D Studio mesh: a tree of chunks, each with its ID and length. Materials show their name and colours; objects their triangle mesh with every vertex, texture coordinate and face, face material groups and the local matrix.

- Specification: [3DS chunk reference](https://en.wikipedia.org/wiki/.3ds), [3D Studio File Format Information](https://files.scene.org/view/resources/code/docs/3dsinfo.txt), [3D-Studio File Format](https://www.cis.temple.edu/~latecki/Courses/CIS601-03/Lectures/Matlab/3d/DOC/3ds-fileformat.rtf)
- Samples: Cube with UVs and a material (473 bytes); Textured quad (257 bytes); Mesh, light and camera (219 bytes); With keyframer (182 bytes)
- Articles: `binary-3d-model-formats`

**Granny 3D** · `gr2` · .gr2. Granny 3D (.gr2): the 16-byte signature with its byte order and pointer size, the file header with a checked CRC-32, root type and object references and tags, every 44-byte section header, section data, and the relocation and mixed-marshalling tables; those of compressed sections are shown as one block each.

- Specification: [LSLib](https://github.com/Norbyte/lslib/blob/master/LSLib/Granny/GR2/Format.cs), [opengr2](https://github.com/arves100/opengr2/blob/HEAD/libopengrn/compression.h)
- Samples: Little-endian, version 7 (288 bytes); Version 6 (232 bytes); Big-endian with marshalling (264 bytes)
- Articles: `binary-3d-model-formats`
