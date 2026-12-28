PASS

Second review of `video.md` (md5 `cf468ea6c24c6a0ebf4c982fb5229aad`) with `video-checks.py` (`50120d5a7f897c386a9dea618749a96d`), 28 December 2026. The checks file exits 0 with ffmpeg 6.1.1. All 4 findings and all 13 points of the first review are closed. Point 1 below replaces a sentence that I got wrong myself, so it must go in. The rest are small.

## The first findings

| # | Finding | State |
| --- | --- | --- |
| 1 | "three rates divided by 1.001" | closed: "four of them (24, 30, 60 and 120)", and the checks file now tests it |
| 2 | three missing homes | closed: `rf-capstone#timeline`, `codes#repair` and `rfdev-alfa#phy` are in the table and linked in the drafts. All three links exist |
| 3 | project step 3 could not be done with the starter | closed: I did it (below) |
| 4 | the lab `interframe` | closed: change 4 and exact strings are there. Better wording and a better place for them: points 1 and 2 |

## The first points for the builder

| # | Point | State |
| --- | --- | --- |
| 1 | `video-ex-search` | closed: all eight wrong solutions now fail. Three others pass: point 4 |
| 2 | `video-ex-times` | closed: new check, and `timestamps` explains the subtraction |
| 3 | `video-ex-raw` | closed |
| 4 | "One common setting" | closed: "The fastest setting of an 8 MHz channel" |
| 5 | `hvc1` without a source | closed: source 26 lists it |
| 6 | bob ignored the speed control | closed: two stills, and all three methods now change with the speed. "Blend" is explained |
| 7 | 150 bytes never recovers | closed: the lab says why |
| 8 | sentences for the neighbours | closed: `screens` linked twice, one sentence each for streaming and Bluetooth video |
| 9 | the table is the solution | closed: step 7 only. Project steps after the first are drawn closed |
| 10 | clip size | closed: one zip, 83,254 bytes, 111 KB as base64 |
| 11 | second way to repair C | closed |
| 12 | shell block, Via LA address | closed |
| 13 | 112.5 minutes | closed: the sentence is gone |

## For the builder and the lead

1. **Change 4 (`codes#lossy`): the researcher is right, my "only at a cut" was wrong.**
   - Evidence: x264 with its defaults, on 22 seconds without a cut, wrote key frames at 0, 10 and 20 s. That is every 250 frames. Source 17 calls the setting "the maximum distance between key frames". `key-frames` also says "at a fixed spacing or at a cut".
   - **Final sentence:** `A real encoder usually stores a new object as a few blocks coded on their own inside a predicted frame (a P-frame), and starts a fresh complete picture at a cut or at a regular spacing. [Video](#video/key-frames) says which pictures a player can start from.`

2. **The `interframe` strings, only if Gotti says yes.** The old texts stand once each on lines 89, 90, 98 and 159, as quoted. The new ones are correct, and fit: 141 characters for 133, 67 for 54, and 80 for 84 in the drawing. I built them in a copy, and the lab bundle builds. Two corrections to how it is done:
   - **Put them in `packages/apex/build.mjs`, not in `vendor/`.** Its loader already corrects vendored text with `.replace(old, new)` (the colour swatches). Four more lines there gave a byte-identical bundle. `vendor.mjs` deletes and rewrites `vendor/`, so an edit there is lost, and a note in `vendor.mjs` would not prevent that.
   - **The file that changes is `src/packs/apex.js.gz`.** `src/ws-apex.js` holds only the card and stays the same. CI runs `npm run apex` and compares both, so commit the pack, then rebuild `dist/`.
   - **Licence:** MIT allows changes; `vendor/LICENSE` and the notice in the bundle stay. **Tests:** no test names this lab or its strings. `test/apexviz.py` opens it in a browser: run it afterwards (NOT RUN here).

3. **Zip: put the six files in a folder, `clips/original.mov` and so on.** As far as I know, the Mac opens a zip of several loose files into a new folder named after the zip, so "the files appear beside it" may not hold. Apple's page (source 28) only speaks of "the unzipped item". With the folder inside, Finder and `unzip` give the same result. Then tell the reader to `cd` into `clips` and to put `facts.py` there. NOT RUN on a Mac.

4. **`video-ex-search`: one more check.** A solution that forgets the upper end of the list passes, and so do "largest difference instead of the sum" and "squared differences". Add `best_shift([2,6,6,8,5,8], [7,8,4,0,0,5], 3, 3, 2) == 1`: it rejects all three.

5. **`facts.py` starter:** the marked code has no imports. Add `import hashlib, struct` at the top, or the first call stops with a `NameError`.

6. **`bit-rate` picture:** the parts are not to scale. The picture takes 25 of 54 cells but is 67% of the 17.82. Draw it to scale (about 36, 7 and 11 cells) or write "not to scale".

7. **`hdmi`'s new title, "TV, HDMI and DisplayPort":** no link text in this brief uses the old title, so nothing changes. A link that names the chapter must use the new one. `images.md` still has "TV and HDMI" as link text twice, in lines 134 and 267.

8. **Word limit:** 5,997 of 6,000 by the checks file, 5,952 by `wc`. The corrections above belong in the chapter, not in the brief.

## What was checked again

**The project, from the zip alone.** I unpacked it, took only the marked starter code, and wrote the rest myself from the text of step 3, not with `solve()`:

| File | Frames, average | Key frames, decodes for the last | Video bytes | Beep | Index |
| --- | --- | --- | --- | --- | --- |
| original | 72, 24 | 3, 24 | 17,809 | 1.000 s | after the data |
| A | 63, 21; durations 1/24 and 1/12 s | 3, 15 | 17,871 | 1.000 s | after |
| B | 72, 24 | 1, 72 | 11,810 | 1.000 s | after |
| C | 72, 24 | 3, 24; same samples as the original | 17,809 | 0.5 + 1.000 = 1.500 s | after |
| D | 72, 24 | 3, 24 | 3,972 | 1.000 s | after |
| E | 72, 24 | 3, 24; same samples as the original | 17,809 | 1.000 s | before |

Every figure agrees with the brief. Every box named in the step can be read with the starter. Both repairs of C bring the beep back to 1.000 s in ffmpeg. QuickTime Player, `mdls`, `avconvert` and Finder are **NOT RUN**.

**Exercises.** My own wrong solutions, beyond those in the checks file:
- `video-ex-raw`: 4:2:0 counted as 2 samples; frame rate rounded to two decimals. Both rejected.
- `video-ex-search`: unequal pixels counted; one end of the reach missed. Both rejected. Three that pass: point 4.
- `video-ex-times`: sorted into show order; smallest offset used as `start`. Both rejected.

**Study time.** My own count through the real `minutes()`, with the drawn pictures and the five lab introductions: 2,411 words, 114.4 minutes, shown as **115**. The brief says 2,417 and 114.4. Not padded.

**Lines around `images` and `machine`.** `images` closes on `video`, `video` closes on `machine`, and the opening of `machine` in `sound.md`, change 3, stays true. No false "next" is left. The change list still fits the approved briefs, and each quoted sentence occurs once.

**New and changed sources, opened today:** 22 (new address works), 26 (`avc1`, `hvc1`), 27 (Video Distribution Profile 1.1) support their claims; 28 supports double-clicking a zip (point 3). The others were opened for the first review. No request was refused. The barred hosts were not contacted.

**Unchanged and still right:** the labs (one right answer each, none shown by a setting, no flashing, no browser codecs), the IDs, the ten headings and all nine coverage rows.
