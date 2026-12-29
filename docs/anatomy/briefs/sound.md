# Reference sections for `sound`

Chapter: Sound: From Air to Numbers (exists: only the section below is added). Generated from `packages/anatomy` on 29 December 2026.

## Sound files · `#sound/sound-files`

8 formats staged, 1 to write.

| Group | Format | Key | Samples | Questions | The book teaches it in | Posters |
| --- | --- | --- | ---: | ---: | --- | --- |
| Plain samples | WAV | `wav` | 6 | 8 | `formats#everyday`, `sound#pcm` | `wav`, `wav2`, `wav101` |
| Plain samples | RF64 / BW64 | `rf64` | 5 | 8 | – | – |
| Plain samples | AIFF | `aiff` | 5 | 8 | – | `aiff`, `aiffc` |
| Plain samples | CAF | `caf` | 6 | 8 | – | – |
| Codecs | FLAC | `flac` | 4 | 11 | `sound#smaller` | – |
| Codecs | MP3 | `mp3` | 4 | 8 | `formats#everyday`, `sound#smaller` | – |
| Codecs | AAC | `aac` | 4 | 9 | – | – |
| Codecs | Ogg | `ogg` | 4 | 9 | `sound#smaller` | – |

**To write:** MIDI.

<details><summary>What each sheet shows, and where to check it</summary>

**WAV** · .wav, .wave. Audio in a RIFF container. The fmt chunk describes the encoding, such as PCM or IMA ADPCM, and the data chunk holds the audio. Optional chunks hold metadata.

- Specification: [Microsoft RIFF / WAVE (Multimedia Programming Interface and Data Specifications 1.0)](https://www.mmsp.ece.mcgill.ca/Documents/AudioFormats/WAVE/Docs/riffmci.pdf), [WAVE_FORMAT_EXTENSIBLE](https://learn.microsoft.com/en-us/windows/win32/api/mmreg/ns-mmreg-waveformatextensible), [EBU Tech 3285 (Broadcast Wave Format, bext)](https://tech.ebu.ch/docs/tech/tech3285.pdf)
- Samples: 16-bit PCM + INFO (900 bytes); 8-bit mono (204 bytes); 32-bit float stereo (1,338 bytes); 24-bit 5.1 (EXTENSIBLE) (1,508 bytes); IMA ADPCM (1,084 bytes); Broadcast WAV (bext) (1,490 bytes)

**RF64 / BW64** · .wav, .rf64, .bw64. WAV for recordings over 4 GiB: the file starts with RF64 or BW64 instead of RIFF, and a ds64 chunk right after the header holds the 64-bit sizes that the 32-bit fields point to with FFFFFFFF. The other chunks are those of WAV; bext adds broadcast details, chna and axml describe the tracks with ADM.

- Specification: [EBU Tech 3306 (RF64)](https://tech.ebu.ch/docs/tech/tech3306v1_1.pdf), [ITU-R BS.2088 (BW64)](https://www.itu.int/rec/R-REC-BS.2088), [EBU Tech 3285 (Broadcast Wave Format, bext)](https://tech.ebu.ch/docs/tech/tech3285.pdf)
- Samples: RF64 with bext (1,534 bytes); BW64 with ADM (1,668 bytes); Size table in ds64 (1,520 bytes); µ-law with fact (494 bytes); 24-bit stereo (EXTENSIBLE) (1,544 bytes)

**AIFF** · .aif, .aiff, .aifc. Audio Interchange File Format, Apple’s big-endian container for sound: a FORM header, a COMM chunk with channels, frames, sample size and an 80-bit sample rate, and an SSND chunk with the samples. Markers, loops, comments and names have chunks of their own. AIFF-C (AIFC) adds a compression type such as sowt, fl32, ulaw or ima4.

- Specification: [Audio Interchange File Format 1.3](https://www.mmsp.ece.mcgill.ca/Documents/AudioFormats/AIFF/Docs/AIFF-1.3.pdf), [AIFF-C draft, 26 September 1991](https://www.mmsp.ece.mcgill.ca/Documents/AudioFormats/AIFF/Docs/AIFF-C.9.26.91.pdf)
- Samples: 16-bit PCM + loop (988 bytes); AIFF-C sowt stereo (964 bytes); 32-bit float, 22,254.5 Hz (724 bytes); 24-bit, block-aligned (996 bytes); IMA ADPCM (ima4) (412 bytes)

**CAF** · .caf, .caff. Apple’s Core Audio Format: a chain of chunks with 64-bit sizes that can hold any codec, with the format first, the audio in a data chunk and a packet table when packets differ in size.

- Specification: [Apple Core Audio Format Specification 1.0](https://developer.apple.com/library/archive/documentation/MusicAudio/Reference/CAFSpec/CAF_spec/CAF_spec.html)
- Samples: 16-bit PCM + info (953 bytes); AAC with packet table (965 bytes); IMA ADPCM stereo (604 bytes); 24-bit, size unknown (692 bytes); Float 5.1 surround (1,244 bytes); Markers and instrument (980 bytes)

**FLAC** · .flac. Lossless audio: metadata blocks (STREAMINFO, tags, seek table) followed by frames, each with a CRC-8 header and a CRC-16 trailer.

- Specification: [RFC 9639 – Free Lossless Audio Codec (FLAC)](https://www.rfc-editor.org/rfc/rfc9639)
- Samples: Mono with seek table (1,623 bytes); Stereo (left/side) (778 bytes); 24-bit 96 kHz (434 bytes); Tags + cover picture (1,057 bytes)

**MP3** · .mp3. MPEG Layer III audio frames start with a four-byte header. A frame can use audio data from earlier frames through the bit reservoir. An optional ID3v2 tag can come first and an ID3v1 tag can come last.

- Specification: [ISO/IEC 11172-3 and 13818-3 (MPEG audio)](https://www.iso.org/standard/22412.html), [ID3v2.3](https://id3.org/id3v2.3.0), [ID3v2.4](https://id3.org/id3v2.4.0-structure), [ID3v1](https://id3.org/ID3v1)
- Samples: ID3v2 + Xing + ID3v1 (825 bytes); CBR, bare frames (504 bytes); VBR with Xing (1,584 bytes); MPEG-1 with CRC (576 bytes)

**AAC** · .aac, .adts. Raw AAC audio in ADTS frames: each frame starts with a 7-byte header (sync word, profile, sample rate, channels, frame length) and an optional CRC, followed by the encoded audio. ID3v2 tags may come first or between frames.

- Specification: [ADTS header layout](https://wiki.multimedia.cx/index.php/ADTS)
- Samples: LC mono 22 kHz (766 bytes); LC mono 8 kHz (550 bytes); LC stereo 48 kHz (271 bytes); With ID3v2 tag (443 bytes)

**Ogg** · .ogg, .opus, .oga. Stream of pages, each with a capture pattern, a granule position, a lacing table and a CRC; carries Opus, Vorbis, FLAC or Theora.

- Specification: [RFC 3533 (Ogg encapsulation)](https://www.rfc-editor.org/rfc/rfc3533), [RFC 7845 (Ogg Opus)](https://www.rfc-editor.org/rfc/rfc7845), [RFC 6716 §3.1 (Opus TOC)](https://www.rfc-editor.org/rfc/rfc6716), [Vorbis I spec](https://xiph.org/vorbis/doc/Vorbis_I_spec.html)
- Samples: Opus mono (475 bytes); Opus stereo (467 bytes); Vorbis (4,353 bytes); FLAC in Ogg (372 bytes)

</details>
