# Brief: Video Files, Byte by Byte

Staged from `packages/anatomy/formats.json` on 29 December 2026. The researcher completes it; a checker compares it; Gotti approves it at the gate named in `../PLAN.md`.

| | |
| --- | --- |
| ID | `video-files` |
| Subtitle | Boxes, elements, chunks and tags: where a player finds the next frame. |
| Placement | part `algo`, `file='0344-video-files.gm'`, `after='picture-files-special'`, sidebar group "File anatomy" |
| Needs | `file-anatomy`, `video` |
| Level and time | intermediate, about 80 minutes by the formula (each sheet counts 5) |
| Sheets | 7 |

## Opening situation

A recording stopped when the battery died. The pictures are all in the file and no player opens it. What is missing?

## Sections and their IDs

1. `boxes`: `mp4`, `mov`
2. `elements`: `mkv`, `webm`
3. `chunks`: `avi`
4. `tags`: `flv`, `swf`
5. `compare`: index at the front, at the end or absent; sizes; what a cut file still gives
6. `mistakes`, `practice`

Every format is an `H3` inside its section, with the format key as its ID, then one or two paragraphs, then `SHEET(key, about, chapter)`.

## Exercise ideas

- Walk MP4 boxes, 64-bit sizes included, and say whether the file can start to play before it is complete
- Read an EBML variable-length number
- Rebuild the frame times of an FLV from its tags

The builder gives them new IDs that begin with `video-files-`. An answer may not be readable from the sheet.

## Careful

`video#containers` and `video#timestamps` stay the homes of containers and time. Flash (SWF) is history: say when it ended, with a source.

## The formats

| Format | Key | Samples | Questions | Already in the book: link, do not repeat | Posters in the gallery |
| --- | --- | ---: | ---: | --- | --- |
| MP4 | `mp4` | 4 | 8 | `formats#everyday`, `video#containers`, `video#timestamps`, `streaming#play-early` | `mp4` |
| QuickTime | `mov` | 4 | 4 | `video#containers` | – |
| Matroska | `mkv` | 4 | 5 | `video#containers` | `mkv` |
| WebM | `webm` | 4 | 4 | `video#containers` | – |
| AVI | `avi` | 4 | 5 | new | – |
| FLV | `flv` | 6 | 5 | new | – |
| SWF | `swf` | 6 | 6 | new | `swf`, `rfrk` |

### What each sheet shows, and where to check it

**MP4** · `mp4` · .mp4, .m4a, .m4v, .3gp. ISO base media file: nested boxes (ftyp, moov, mdat), each with a size and a four-character type.

- Specification: [ISO/IEC 14496-12 (ISO base media file format)](https://www.iso.org/standard/83102.html)
- Samples: H.264, fast start (1,451 bytes); Media first (1,451 bytes); Fragmented (1,566 bytes); AAC audio (M4A) (1,227 bytes)
- Articles: `container-formats-chunks-boxes-atoms`, `inside-an-aac-file`, `inside-an-flv-file`, `smallest-valid-files`

**QuickTime** · `mov` · .mov, .qt. QuickTime movie: a tree of atoms (size, type, body). ftyp with the qt brand, a wide placeholder, mdat with the media and moov with tracks, sample descriptions and sample tables.

- Specification: [QuickTime File Format](https://developer.apple.com/documentation/quicktime-file-format)
- Samples: MJPEG, media first (1,414 bytes); Fast start (1,123 bytes); PCM audio only (1,453 bytes); Uncompressed RGB (2,245 bytes)
- Articles: `container-formats-chunks-boxes-atoms`

**Matroska** · `mkv` · .mkv, .mka, .mks, .mk3d. Matroska: an EBML tree of elements, each a variable-length ID, size and data. The EBML header names the document type; one Segment holds SeekHead, Info, Tracks, Clusters of SimpleBlocks, Cues and Tags.

- Specification: [RFC 9559 Matroska](https://www.rfc-editor.org/rfc/rfc9559), [RFC 8794 EBML](https://www.rfc-editor.org/rfc/rfc8794)
- Samples: MJPEG video (1,241 bytes); Video + subtitles (868 bytes); Opus audio (653 bytes); FLAC audio (728 bytes)
- Articles: `container-formats-chunks-boxes-atoms`

**WebM** · `webm` · .webm. WebM: the Matroska EBML layout with DocType "webm" and royalty-free codecs. The map shows the header, SeekHead, Info, the VP8/VP9/AV1 and Opus/Vorbis tracks, each Cluster with its blocks, and Cues.

- Specification: [WebM container guidelines](https://www.webmproject.org/docs/container/), [RFC 9559](https://www.rfc-editor.org/rfc/rfc9559)
- Samples: VP8 + Opus (2,255 bytes); VP9 video (524 bytes); Opus audio only (619 bytes); Cues before clusters (581 bytes)
- Articles: `container-formats-chunks-boxes-atoms`

**AVI** · `avi` · .avi. Audio Video Interleave: a RIFF form of chunks. LIST hdrl holds the main header and one stream list per track (stream header, BITMAPINFOHEADER or WAVEFORMATEX), LIST movi holds the interleaved frames, and idx1 indexes them.

- Specification: [AVI RIFF File Reference](https://learn.microsoft.com/en-us/windows/win32/directshow/avi-riff-file-reference)
- Samples: MJPEG + PCM (18,894 bytes); MJPEG video only (6,192 bytes); Uncompressed RGB (6,160 bytes); PCM audio only (6,452 bytes)
- Articles: `container-formats-chunks-boxes-atoms`

**FLV** · `flv` · .flv. Flash Video: a 9-byte header, then audio, video and script tags one after another. Each tag has a type, a 24-bit size and a time in milliseconds, and its own size follows it. It carried web video for years and is still what RTMP streams are recorded to.

- Specification: [Adobe Flash Video File Format Specification 10.1](https://veovera.org/docs/legacy/video-file-format-v10-1-spec.pdf), [Enhanced RTMP v2](https://veovera.org/docs/enhanced/enhanced-rtmp-v2)
- Samples: H.264 + AAC (3,174 bytes); Sorenson H.263 + MP3 (4,469 bytes); Screen video (863 bytes); VP9 (Enhanced RTMP) (2,113 bytes); Opus audio (Enhanced RTMP) (1,049 bytes); Cut short (1,500 bytes)
- Articles: `inside-a-swf-file`, `inside-an-flv-file`

**SWF** · `swf` · .swf. A Flash movie: an 8-byte header, the stage size, the frame rate and a list of tags that define shapes, images, sounds and ActionScript and place them frame by frame. FWS files are plain, CWS packed with zlib and ZWS with LZMA.

- Specification: [SWF File Format Specification 19](https://open-flash.github.io/mirrors/swf-spec-19.pdf)
- Samples: Uncompressed (FWS) (1,491 bytes); zlib (CWS) (1,379 bytes); ActionScript 3 (282 bytes); LZMA (ZWS) (248 bytes); Embedded video (1,587 bytes); Cut short (700 bytes)
- Articles: `inside-a-swf-file`
