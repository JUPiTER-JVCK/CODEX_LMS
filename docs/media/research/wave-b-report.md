# CODEX_LMS Wave B build report

[media/wave-b](https://github.com/JUPiTER-JVCK/CODEX_LMS/tree/media/wave-b) was created from Wave A at `d627cf3`. Video was committed and pushed first at `0d1156d`. Merge `68eb77a` brought in `expand/media` at `36c17f1`. Before writing streaming, I verified the titles of RFC 8216 and RFC 3550 in the merged catalogue. Both chapters are on the branch at `14432d0`.

| Chapter | Formula minutes | Stated minutes | Extra project time | Labs |
| --- | ---: | ---: | ---: | ---: |
| Video | 114.72 | 115 | 90 | 5 |
| Streaming | 116.66 | 115 | 90 | 4 |

Streaming rounds down to 115 under the repository’s formula. The HLS second edition was still an unnumbered draft when queried from the IETF Datatracker on 28 December 2026. The HLS project uses the rates measured from the shipped FFmpeg 7.1.5 fixtures. Its middle rendition declares 29,328 bit/s average and measures 30,832 bit/s when the missing segment is excluded. The same three diagnostic faults remain. [HLS draft](https://datatracker.ietf.org/doc/draft-pantos-hls-rfc8216bis/)

## Verification

- The isolated build produces 208 chapters. Both new browser suites passed with Playwright 1.63.0 and Chromium. Both were initially run against the missing labs and failed as expected.
- `test/blocks.py video streaming` passed ten executable examples and six Python exercise solutions. All six starters failed their checks as intended. Both chapter suites rejected wrong solutions, including the video review’s motion-search cases.
- The video project decoded six downloaded clips on Linux. Both edit-list repairs returned the first loud sample to 1.000125 s. The recipe reproduced the archive byte for byte.
- The streaming project checked all three playlists over loopback. The live sequence moved from 0 to 15 in 30 seconds with restart markers. The recipe reproduced all 21 media and playlist files byte for byte. The project was exercised on available loopback ports in the Cloud environment.
- Screenshots cover both themes at desktop and 390 px. Opening art was mounted with the proposed captions for the screenshot tests. See the reproduction commands below.
- The full link suite passed with zero issues. `npm test`, `test/sources.py`, `tools/ui_style.py --check`, `tools/lint_ascii.py` and `git diff --check` passed. The browser showed 1,630 practice items and streaming’s three expected RFC links.
- `tools/consistency.py` reports six integration failures. The Welcome map, README counts and three wiki tables need regeneration. The Phase 9 audit also expects its wiki chapter list to match the built book.
- **NOT RUN** on macOS. Video’s Finder, QuickTime Player, Movie Inspector, `mdls` and `avconvert` checks, plus streaming’s Safari playback and Mac MIME check. The shared `artviz` integration awaits the lead’s caption entries. The independent chapter review is pending the lead’s gate.

## Consistency check output

The six failures below came from `python3.12 tools/consistency.py` on the combined build. Regenerate the Welcome map and book documentation as described under Lead integration for both.

```text
FAIL M11 the map in the Welcome chapter: add_v3_updates: would update Welcome
FAIL M15 README.md: counts or ranges are not those of the book; run tools/sync_docs.py
FAIL M16 docs/wiki/Home.md: its generated table is not that of the book; run tools/sync_docs.py
FAIL M16 docs/wiki/Curriculum-and-Book-Map.md: its generated table is not that of the book; run tools/sync_docs.py
FAIL M16 docs/wiki/Learn-to-Code-and-Interactive-Labs.md: its generated table is not that of the book; run tools/sync_docs.py
FAIL M16 tools/audit_phase9.py: AssertionError
problems: 6
```

## Reproduce screenshots

After building the chapters, start a local server in one terminal. These commands use the default port in `test/served.py`.

```sh
python3.12 -m http.server 8765 --bind 127.0.0.1 --directory dist
```

Run the two browser suites in another terminal from the repository root.

```sh
python3.12 test/video.py --shots /tmp/wave-b-video
python3.12 test/streaming.py --shots /tmp/wave-b-streaming
```

## Changes outside the chapter commits

The upstream merge brought in `data/rfcs.json`, `dist/index.html` and `docs/media/PLAN.md` from `expand/media`. The local build regenerated `data/new/`, `dist/index.html` and `dist/toc.json`. The source commits contain the two chapter files, their lab JavaScript, opening-art JavaScript and CSS, the two `labs/` directories and the two chapter tests. The streaming commit also adds the approved forward link from video’s `containers` section.

Integrate video before streaming. The Claude lead owns the integration steps below, including the Apex correction.

## Lead integration for video

1. In `data/placements.json`, add `"video": {"part": "algo", "file": "0336", "section": ""}` to `move`. Append `video` after `images` in `Representing data`. Set the art caption to `One whole picture, then mostly notes about what moved.`
2. In the closing paragraph of images, replace the sentence beginning “Something did all that arithmetic” and the following link to Inside the Machine with `[Video: Frames and Codecs](#video) puts such pictures one after another and gives them a clock.` Keep the existing “Next” label and use the new destination.
3. In `codes#lossy`, after “The player has to go back to the last complete picture.” insert `A real encoder usually stores a new object as a few blocks coded on their own inside a predicted frame (a P-frame), and starts a fresh complete picture at a cut or at a regular spacing. [Video](#video/key-frames) says which pictures a player can start from.`
4. In `hdmi#timing`, after “The payload is not the cable rate.” insert `[Video](#video/raw) does this sum for any picture and frame rate.` In `networks#performance`, after the sentence defining goodput, insert `One layer down, a link has a [gross and a net bit rate](#video/bit-rate).`
5. In `formats#everyday`, append `[Video](#video/timestamps) reads the times in its index.` to the MP4 bullet. In `screens#tv-names` insert `[Video](#video/interlace) shows what that does to a moving edge.` after “one after the other.” In `screens#refresh` insert `[Video](#video/frames) treats the content's side.` after the sentence ending “120 times a second.”
6. In `packages/apex/build.mjs`, extend the vendor loader’s existing string replacements for the four `interframe` strings. Use the following old line references in `MotionCompSection.tsx` and the approved replacement text. Then run `npm run apex`, commit the regenerated `src/packs/apex.js.gz` and run `test/apexviz.py` after rebuilding.

| Vendor line | Replacement |
| --- | --- |
| 89 and 98 | `A new object has no match, so a real encoder stores those blocks on their own inside the P-frame. At a cut it usually writes a fresh I-frame.` |
| 90 | `A real encoder stores such blocks on their own, inside the P-frame.` |
| 159 | `⚠ no good match: a real encoder stores this block on its own, inside the P-frame` |

The approved video brief’s Matroska citation, RFC 9559, needs a catalogue entry before the number or its URL can appear in the chapter. The chapter links to WebM’s Matroska description. [Video build spec](https://github.com/JUPiTER-JVCK/CODEX_LMS/blob/expand/media/docs/media/research/video.md#8-build-spec) · [Video review](https://github.com/JUPiTER-JVCK/CODEX_LMS/blob/expand/media/docs/media/research/video.review.md#for-the-builder-and-the-lead)

## Lead integration for streaming

1. In `webproto`’s closing paragraph, replace the Packet Capture link with `Next: [Streaming and Live Video](#streaming) puts these protocols to work on sound and pictures.` In its `choose` table use `[WebRTC](#streaming/webrtc), a set of browser protocols for live sound and pictures, sent directly between devices where the network allows`.
2. In the opener of `data/base/capture.json`, change the sentence to `[HTTP/2, QUIC and HTTP/3](#webproto) and [Streaming and Live Video](#streaming) described what travels.`
3. In `routing#one-sender-many-listeners` insert `[Why that matters](#streaming/scale).` after “a copy of their own.” In `reliability#cache` insert `[Streaming video](#streaming/scale) depends on it.` after “in hundreds of cities.” In `net-reach#metrics` insert `A call uses a [smoothed one](#streaming/jitter-buffer).` after the sentence ending “with `awk` in a few lines.”
4. In `formats#everyday` insert `([More](#streaming/play-early).)` after “so a browser can play while downloading.” In `chapters/ch_http_explore.py`, turn “playlist” into `[playlist](#streaming/segments)` in the sentence about saving `.m3u8` files.
5. In `data/placements.json` add `"streaming": {"part": "net", "file": "0455", "section": ""}` to `move`. Insert `streaming` after `webproto` in `Transport, names and the web`. Set the art caption to `A list of short pieces on a server, and a player that keeps a few seconds in hand. While there is something in hand, the picture moves.`
6. In the `net` entry of `data/part_openers.json`, replace “resolve names, capture packets and read them” with “resolve names, follow a video stream from server to screen, capture packets and read them”. In `src/ws-0-paths.js`, insert `streaming` after `webproto` in `networks`.
7. The branch already includes the chapter’s forward link from video and the required catalogue entries for RFC 8216 and RFC 3550. Streaming uses the existing RFC 3551 entry. Additional RFC numbers from the research source list were omitted because the catalogue lacks them. These are 3611, 4259, 7667, 7742, 7874, 8445, 8489, 8656, 8825, 8827, 8834, 8835, 9605 and 9725. [Streaming build spec](https://github.com/JUPiTER-JVCK/CODEX_LMS/blob/expand/media/docs/media/research/streaming.md#8-build-spec)

## Lead integration for both

- During release integration, add the deferred link from `video#codecs` to the Bluetooth video material once that material lands. Update the release ledger and glossary homes as required by Phase 4 of the media plan.
- In `docs/restructure/BLUEPRINT.md`, add the two IDs to its opening summary and rows. Place `video` after `images` and update `algo` to 7 chapters, 14 rounded study hours and 7 projects. Place `streaming` after `webproto` and update `net` to 18 chapters, 35 rounded study hours and 13 projects.
- Raise the exact Apple TOC count in `apple/Tests/CodexCoreTests/CodexCoreTests.swift` from 206 to 208 after both land. Raise `ITEMS` in `test/navviz.py` from 1,598 to 1,630.
- Add `video` and `streaming` to the browser suite matrix row beside `sound circuits images screens` in `.github/workflows/ci.yml`. Update the chapter RFC-list count in `test_rfcs` in `test/uipolish.py` from 37 to 38 and add a check for streaming’s RFCs 3550, 3551 and 8216.
- After the lead entries land, build and run `tools/add_v3_updates.py`. Generate chapters and build again, run `tools/sync_docs.py`, then commit the generated book, Welcome map and documentation counts.
