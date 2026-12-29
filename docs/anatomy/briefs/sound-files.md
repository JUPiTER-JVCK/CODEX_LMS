# Brief: Sound Files, Byte by Byte

Staged from `packages/anatomy/formats.json` on 29 December 2026. The researcher completes it; a checker compares it; Gotti approves it at the gate named in `../PLAN.md`.

| | |
| --- | --- |
| ID | `sound-files` |
| Subtitle | Eight ways to put sound in a file, from plain samples to frames that a player joins halfway. |
| Placement | part `algo`, `file='0341-sound-files.gm'`, `after='file-anatomy'`, sidebar group "File anatomy" |
| Needs | `file-anatomy`, `sound` |
| Level and time | intermediate, about 90 minutes by the formula (each sheet counts 5) |
| Sheets | 8 |

## Opening situation

The same tone, 440 Hz, saved eight ways. Why do the sizes differ so much, and why does one of the files not know how long it is? **This is the pilot, and `aac` is the sheet Gotti chose as the model.**

## Sections and their IDs

1. `plain`: samples behind a header: `wav`, `rf64`, `aiff`, `caf`
2. `frames`: a chain of frames: `flac`, `mp3`, `aac`
3. `pages`: pages with a CRC: `ogg`
4. `compare`: one table: byte order, where the length stands, where the sample rate stands, whether a player can start in the middle, where the title goes
5. `mistakes`, `practice`

Every format is an `H3` inside its section, with the format key as its ID, then one or two paragraphs, then `SHEET(key, about, chapter)`.

## Exercise ideas

- Read the sample rate from byte 2 of an ADTS header: `(b >> 2) & 15`, then the table
- Walk ADTS frames by `aac_frame_length` and work out the duration (on a chain of frames that the builder makes, so that the tour on the sheet does not give the answer)
- Repair a WAV whose `data` size is 0 after a crash
- Decode the 80-bit sample rate of an AIFF

The builder gives them new IDs that begin with `sound-files-`. An answer may not be readable from the sheet.

## Careful

`sound` stays the home of sampling, PCM and lossy coding. This chapter explains only how the bytes are laid out.

## The formats

| Format | Key | Samples | Questions | Already in the book: link, do not repeat | Posters in the gallery |
| --- | --- | ---: | ---: | --- | --- |
| WAV | `wav` | 6 | 8 | `formats#everyday`, `sound#pcm` | `wav`, `wav2`, `wav101` |
| RF64 / BW64 | `rf64` | 5 | 8 | new | – |
| AIFF | `aiff` | 5 | 8 | new | `aiff`, `aiffc` |
| CAF | `caf` | 6 | 8 | new | – |
| FLAC | `flac` | 4 | 11 | `sound#smaller` | – |
| MP3 | `mp3` | 4 | 8 | `formats#everyday`, `sound#smaller` | – |
| AAC | `aac` | 4 | 9 | new | – |
| Ogg | `ogg` | 4 | 9 | `sound#smaller` | – |

### What each sheet shows, and where to check it

**WAV** · `wav` · .wav, .wave. Uncompressed audio in a RIFF container: a fmt chunk describing the samples, then a data chunk, plus optional metadata chunks.

- Specification: [Microsoft RIFF / WAVE (Multimedia Programming Interface and Data Specifications 1.0)](https://www.mmsp.ece.mcgill.ca/Documents/AudioFormats/WAVE/Docs/riffmci.pdf), [WAVE_FORMAT_EXTENSIBLE](https://learn.microsoft.com/en-us/windows/win32/api/mmreg/ns-mmreg-waveformatextensible), [EBU Tech 3285 (Broadcast Wave Format, bext)](https://tech.ebu.ch/docs/tech/tech3285.pdf)
- Samples: 16-bit PCM + INFO (900 bytes); 8-bit mono (204 bytes); 32-bit float stereo (1,338 bytes); 24-bit 5.1 (EXTENSIBLE) (1,508 bytes); IMA ADPCM (1,084 bytes); Broadcast WAV (bext) (1,490 bytes)
- Articles: `container-formats-chunks-boxes-atoms`, `file-metadata-and-privacy`, `magic-numbers`, `minecraft-nbt-warcraft-pud-and-heroes-bmp`, `smallest-valid-files`

**RF64 / BW64** · `rf64` · .wav, .rf64, .bw64. WAV for recordings over 4 GiB: the file starts with RF64 or BW64 instead of RIFF, and a ds64 chunk right after the header holds the 64-bit sizes that the 32-bit fields point to with FFFFFFFF. The other chunks are those of WAV; bext adds broadcast details, chna and axml describe the tracks with ADM.

- Specification: [EBU Tech 3306 (RF64)](https://tech.ebu.ch/docs/tech/tech3306v1_1.pdf), [ITU-R BS.2088 (BW64)](https://www.itu.int/rec/R-REC-BS.2088), [EBU Tech 3285 (Broadcast Wave Format, bext)](https://tech.ebu.ch/docs/tech/tech3285.pdf)
- Samples: RF64 with bext (1,534 bytes); BW64 with ADM (1,668 bytes); Size table in ds64 (1,520 bytes); µ-law with fact (494 bytes); 24-bit stereo (EXTENSIBLE) (1,544 bytes)
- Articles: `aiff-caf-and-rf64-audio-files`, `container-formats-chunks-boxes-atoms`, `file-metadata-and-privacy`

**AIFF** · `aiff` · .aif, .aiff, .aifc. Audio Interchange File Format, Apple’s big-endian container for sound: a FORM header, a COMM chunk with channels, frames, sample size and an 80-bit sample rate, and an SSND chunk with the samples. Markers, loops, comments and names have chunks of their own. AIFF-C (AIFC) adds a compression type such as sowt, fl32, ulaw or ima4.

- Specification: [Audio Interchange File Format 1.3](https://www.mmsp.ece.mcgill.ca/Documents/AudioFormats/AIFF/Docs/AIFF-1.3.pdf), [AIFF-C draft, 26 September 1991](https://www.mmsp.ece.mcgill.ca/Documents/AudioFormats/AIFF/Docs/AIFF-C.9.26.91.pdf)
- Samples: 16-bit PCM + loop (988 bytes); AIFF-C sowt stereo (964 bytes); 32-bit float, 22,254.5 Hz (724 bytes); 24-bit, block-aligned (996 bytes); IMA ADPCM (ima4) (412 bytes)
- Articles: `aiff-caf-and-rf64-audio-files`, `container-formats-chunks-boxes-atoms`, `file-metadata-and-privacy`

**CAF** · `caf` · .caf, .caff. Apple’s Core Audio Format: a chain of chunks with 64-bit sizes that can hold any codec, with the format first, the audio in a data chunk and a packet table when packets differ in size.

- Specification: [Apple Core Audio Format Specification 1.0](https://developer.apple.com/library/archive/documentation/MusicAudio/Reference/CAFSpec/CAF_spec/CAF_spec.html)
- Samples: 16-bit PCM + info (953 bytes); AAC with packet table (965 bytes); IMA ADPCM stereo (604 bytes); 24-bit, size unknown (692 bytes); Float 5.1 surround (1,244 bytes); Markers and instrument (980 bytes)
- Articles: `aiff-caf-and-rf64-audio-files`, `container-formats-chunks-boxes-atoms`, `file-metadata-and-privacy`

**FLAC** · `flac` · .flac. Lossless audio: metadata blocks (STREAMINFO, tags, seek table) followed by frames, each with a CRC-8 header and a CRC-16 trailer.

- Specification: [RFC 9639 – Free Lossless Audio Codec (FLAC)](https://www.rfc-editor.org/rfc/rfc9639)
- Samples: Mono with seek table (1,623 bytes); Stereo (left/side) (778 bytes); 24-bit 96 kHz (434 bytes); Tags + cover picture (1,057 bytes)
- Articles: `container-formats-chunks-boxes-atoms`, `smallest-valid-files`

**MP3** · `mp3` · .mp3. MPEG audio: an ID3v2 tag with text frames, then self-contained frames, each starting with a 4-byte sync header, and an optional ID3v1 tag at the end.

- Specification: [ISO/IEC 11172-3 and 13818-3 (MPEG audio)](https://www.iso.org/standard/22412.html), [ID3v2.3](https://id3.org/id3v2.3.0), [ID3v2.4](https://id3.org/id3v2.4.0-structure), [ID3v1](https://id3.org/ID3v1)
- Samples: ID3v2 + Xing + ID3v1 (825 bytes); CBR, bare frames (504 bytes); VBR with Xing (1,584 bytes); MPEG-1 with CRC (576 bytes)
- Articles: `inside-an-aac-file`, `smallest-valid-files`

**AAC** · `aac` · .aac, .adts. Raw AAC audio in ADTS frames: each frame starts with a 7-byte header (sync word, profile, sample rate, channels, frame length) and an optional CRC, followed by the encoded audio. ID3v2 tags may come first or between frames.

- Specification: [ADTS header layout](https://wiki.multimedia.cx/index.php/ADTS)
- Samples: LC mono 22 kHz (766 bytes); LC mono 8 kHz (550 bytes); LC stereo 48 kHz (271 bytes); With ID3v2 tag (443 bytes)
- Articles: `inside-an-aac-file`

**Ogg** · `ogg` · .ogg, .opus, .oga. Stream of pages, each with a capture pattern, a granule position, a lacing table and a CRC; carries Opus, Vorbis, FLAC or Theora.

- Specification: [RFC 3533 (Ogg encapsulation)](https://www.rfc-editor.org/rfc/rfc3533), [RFC 7845 (Ogg Opus)](https://www.rfc-editor.org/rfc/rfc7845), [RFC 6716 §3.1 (Opus TOC)](https://www.rfc-editor.org/rfc/rfc6716), [Vorbis I spec](https://xiph.org/vorbis/doc/Vorbis_I_spec.html)
- Samples: Opus mono (475 bytes); Opus stereo (467 bytes); Vorbis (4,353 bytes); FLAC in Ogg (372 bytes)
- Articles: `container-formats-chunks-boxes-atoms`
