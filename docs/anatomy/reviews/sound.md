FIX

# Phase 1 independent sound shelf review

Compared the pilot in `chapters/ch_sound.py`, `src/ws-anatomy.js` and `test/anatomyviz.py` with the sound brief and `SHEET.md`. The section stands once before the chapter's closing section. Its one paragraph links to the PCM and codec homes, and its comparison table remains useful in the terminal reader. In Chromium I opened all eight placed formats in light at 1180 px and dark at 390 px. Neither run reported page errors or made external requests. I used the staged AAC article and sample as the reference because `Audio/AAC/index.html` was unavailable in the checkout and attached files.

## Findings

1. **The print snapshot misses unopened reading text.** In `src/ws-anatomy.js`, the instruction “Printing opens the details and prints the text” opens the details during `beforeprint`, but the reading body is populated by a later `toggle` event. At the end of `beforeprint`, the AAC reading was open with zero text characters and no pattern body. Prepare the article and already-available pattern text synchronously and keep the binary views out of print.
2. **Direct selection leaves the tour describing a different field.** In the AAC byte view, clicking `0x2` sets the inspector to “Profile and sample rate” while the tour remains at “Step 1 of 6” and reads “Read the sync word at 0x0”. The brief calls for a shared field selection. Synchronise the tour when the selected field maps to a tour step and distinguish undirected selections from a selected tour step.
3. **The primary WAV path stopped the browser suite.** The first pilot log shows `FileNotFoundError` for `vendor/samples/wav/sample.wav`; the catalogue names `wav/tone.wav`. The browser test should use the staged file and complete its upload checks.
4. **The cited PNG and ZIP cases need coverage.** The pilot test appends bytes to WAV, truncates WAV and puts the markup string in the upload filename. Those check the sound path, but do not exercise PNG trailing data, ZIP truncation and a hostile member name inside an archive as specified in `SHEET.md`. These can use test-only parser data and leave shelf placement limited to sound.
5. **The MP3 summary overstates frame independence.** “Self-contained frames” in the brief and generated catalogue contradict the primary sample. Its Layer III frame at byte 337 has `main_data_begin = 9` in MPEG-2.5 side information. Earlier frame data is required. Record a local text correction and make ID3v2 optional, as in the staged bare-frames sample.
6. **The WAV summary treats PCM as the only encoding.** “Uncompressed audio in a RIFF container” in the brief and generated catalogue excludes the shelf's IMA ADPCM sample, whose `fmt ` tag is `0x0011`. Record a local text correction that distinguishes the RIFF/WAVE container from the audio encoding.

## Independent byte checks

Read the staged fixtures as binary data without playback or decoder output. The checks used chunk sizes and endianness, packed bit fields, and page or frame lengths directly.

| Format | Facts recovered from the primary sample |
| --- | --- |
| WAV | `tone.wav` starts `RIFF` / `WAVE`. The 16-byte `fmt ` payload declares PCM, one channel, 8,000 Hz and 16 bits. The `LIST` chunk precedes 800 bytes of `data` at byte 100. |
| RF64 / BW64 | `sample.wav` starts `RF64` / `WAVE` and holds `FFFFFFFF` in the 32-bit size slot. The first chunk is `ds64`, with a 28-byte payload and a 64-bit RIFF size of 1,526. Its 64-bit data size is 800 and its sample count is 400. |
| AIFF | `sample.aiff` starts big-endian `FORM` / `AIFF`. The 18-byte `COMM` payload declares one channel, 400 frames, 16 bits and 8,000 Hz from the extended float. `SSND` has a payload of 808 bytes, including the offset and block-size fields. |
| CAF | `sample.caf` begins `caff`. The first chunk has type `desc` and a 64-bit size of 32, declaring `lpcm` at 8,000 Hz, one channel and 16 bits. The 804-byte `data` payload follows the `chan` and `info` chunks. |
| FLAC | `tone.flac` begins `fLaC`. STREAMINFO declares 8,000 Hz, one channel, 16 bits and 1,600 samples. A seek table, Vorbis comment and padding precede the first frame sync at byte 155. |
| MP3 | `tone.mp3` starts with an ID3v2.3 tag, whose sync-safe size puts the first frame at byte 49. Its header identifies MPEG-2.5 Layer III, mono at 8,000 Hz. The final 128 bytes begin with the ID3v1 marker `TAG`. |
| AAC | `sample.aac` starts `FF F1 5C 40 1A 3F FC`. The profile and rate at byte 2 give AAC LC and sample rate index 7, or 22,050 Hz. Frame offsets are 0, 209, 410, 582 and 754, and the last frame ends at byte 766. |
| Ogg | `sample.opus` has `OggS` pages at bytes 0, 47 and 121, as computed from their lacing tables. The first packet is `OpusHead` with one channel and the second is `OpusTags`. The final page reports granule position 5,112. |

## Source access

I attempted each of the 17 distinct specification links in the eight catalogue entries. The cloud proxy denied every HTTPS connection with CONNECT 403, so the linked standards could not be opened in this session.

- WAV, RF64 / BW64 and AIFF compared against the independently read fixtures. External RIFF/WAVE, WAVE_FORMAT_EXTENSIBLE, EBU Tech 3285, EBU Tech 3306, ITU-R BS.2088, AIFF 1.3 and the AIFF-C draft could not be opened.
- CAF, FLAC and AAC compared against the independently read fixtures. Apple's CAF specification, RFC 9639 and the cited ADTS header layout could not be opened.
- MP3 and Ogg compared against the independently read fixtures. The cited ISO MPEG entry, three ID3 pages, RFCs 3533, 7845 and 6716 and the Vorbis I specification could not be opened.
- The chapter descriptions matched the byte structures without taking descriptions from ImHex patterns. ImHex files appear as separate literal pattern text.
