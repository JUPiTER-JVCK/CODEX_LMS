PASS

Second review of `images.md` (md5 `8542a16381c805fbb10f525d67a667fa`) and `images-checks.py` (`f998a396ede04df90e1f0567dfea1372`), 28 December 2026. The checks file exits 0, also with LibRaw 0.22.2 and ExifTool 12.76 present. Of the 17 findings, 16 are closed and one (7) is closed in part. What is left has an exact text below and blocks nothing. Points 1 to 3 must go into the chapter; the others are small.

## For the builder

1. **`images-ex-merge`: the checks still accept solutions that miss the point.** With `[1023, 512, 64]`, the exposures 1/8 and 1/64 give exactly the same radiance (512 × 8 = 64 × 64). So "take the last exposure", "take the shortest" and "average all that did not clip" all pass, although the task is to take the longest. Add both of these:
   - `radiance([51, 6, 1], [1, 1/8, 1/64])` → `51/1023` (rejects those three)
   - `radiance([1, 51, 6], [1/64, 1, 1/8])` → `51/1023` (also rejects "the first that did not clip", which only works on a sorted list)

2. **`images-ex-demosaic`: vertical stripes do not vary from row to row, so two wrong solutions pass.** One copies a single neighbour for red and blue instead of the mean. The other returns the four expected triples from a table. Add one uneven mosaic, `m = [[10*y*y + x*x for x in range(8)] for y in range(8)]`, as (y, x): (2, 2) → (44, 49.5, 55), (3, 3) → (110, 104.5, 99), (2, 3) → (50, 49, 59), (3, 2) → (104, 94, 95). Every wrong solution I wrote then fails.

3. **`raw` and project step 3: one sentence is marked [UNVERIFIED] but stands in the reader's text.** Quoted: "It is not how a converter treats a real camera's file." Write instead: "A real camera's file can carry further matrices, which this program ignores." Source 27 lists `ColorMatrix2`, `ForwardMatrix1` and `CameraCalibration1`.

4. **`hack-osint#leaks` (lead change 6): "It" is unclear.** The sentence before ends with "because ExifTool only reads those files", about DOCX and XLSX. Write: "On a photo, `-all=` removes the [colour profile](#images/profiles) too." The words "only reads those files." stand twice in `ch_hack_02_osint.py`; the paragraph before `WIDGET('hkexif')` is the right one.

5. **`profiles`: ExifTool leaves the untouched original beside the result.** Both commands wrote `photo.jpg_original`, with GPS and artist still inside. Add: "Share `photo.jpg`, not the `photo.jpg_original` that ExifTool leaves beside it." The two older places (`formats`, `hack-osint` text) have the same gap; the `hack-osint` card uses `-overwrite_original` on a copy.

6. **`images-ex-light`:** a solution without the straight part of the curve near black passes all four checks. Add `mix(0, 20) == 11` (without it: 13).

7. **`gamut` picture, "three nested labelled triangles":** P3's red corner lies a hair outside the BT.2020 triangle (by less than 0.002). It cannot be seen. Draw from the table, and do not write that BT.2020 contains all of P3.

8. **`images-checks.py` is a check before building.** It looks for sentences that lead changes 4 and 5 replace, so it will exit 1 once `images` is merged. Do not run it as a test after that.

## The 17 findings

| # | Finding | State |
| --- | --- | --- |
| 1 | `lab-images-gamma` showed 146 | **Closed.** The pairs now show 188 and 166 by light, 128 by numbers |
| 2 | "inside/outside" undefined | **Closed.** Decided by linear values, to three decimals. P3 blue (0, 0, 1.098) is outside, white is inside. BT.2020 is out of the lab |
| 3 | `clipping` had two homes | **Closed.** Off the list, linked to `sound#bits` |
| 4 | Linked home deletes the profile | **Closed.** Command, two lead changes, sources |
| 5 | No patch positions | **Closed.** All eight, and the three stripe pixels |
| 6 | Change list against `sound.md` | **Closed.** JSON complete, `machine` left to `sound` |
| 7 | Exercise checks pass wrong solutions | **Closed in part.** The two I described now fail; others pass: see 1 and 2 above |
| 8 | Adobe specification cannot be opened | **Closed.** No longer cited; sources 9 and 27 carry the claims, and the step order is called the chapter's own |
| 9 | No method to read the converted patch | **Closed.** The step now compares the two pictures in Preview |
| 10 | `sips` source | **Closed.** Long form `--matchTo`, TN2313 cited |
| 11 | Missing homes | **Closed** |
| 12 | Overlap with `sound#pcm` | **Closed.** One sentence and a link |
| 13 | Simplified matrix not told | **Closed.** Told twice; wording: see 3 above |
| 14 | What the stripes show | **Closed** |
| 15 | "29 bytes at any size" | **Closed** |
| 16 | Wrong place for "colour profiles" | **Closed** |
| 17 | Source for `kMDItemProfileName` | **Closed.** Source 30 |

## What was checked again

- **Labs:** no setting on a screen shows the answer to a question. In `gamut` the reader sees red and blue, and is asked about green. Each question still has exactly one right choice, and its messages agree with the new definition of "outside".
- **Project, start to finish:** I wrote a developer with the standard library from the text of section 6 alone and ran it on `paper.dng`. The hash matches. All eight patches and three stripe pixels are exact, and off by at most 1 if the reader cuts instead of rounding. The four broken versions give the stated numbers. The stripe average is (253.5, 153.8, 0) over any inner area. The PNG opens in Pillow and carries the `sRGB` chunk. ExifTool's `-validate` finds no fault in the DNG.
- **The `tip` box:** its source is `CALLOUT('tip', 'Before you share a file', …)`, and `LOCKED` holds only `danger`, `warn` and `gotcha`. It is not locked. Only its first sentence changes.
- **The two metadata commands**, run on a JPEG with a real sRGB profile, GPS, artist, serial number, IPTC, XMP, comment and thumbnail:
  - `-all=` removed everything, the profile included, and printed the quoted warning.
  - The second form also removed all the private data. It kept the profile, `ColorSpace` and `InteropIndex`. The picture data did not change.
- **Privacy advice:** intact in both places. Look first, strip, iPhone Options, Word and Pages, export a PDF afresh, and what stripping cannot remove are all still there. The change adds a fact and takes none away.
- **Study time:** the drafts of section 4 went through the real `minutes()`, with 7 labs, 3 Python, 4 thinking and 8 questions: 126.6 with the 1,520 itemised words, shown as 125. Without them it is 119, shown as 120.
- **Lead changes:** each quoted sentence stands in its file. `data/placements.json` has the keys used. The list agrees with `sound.md` (`4ddd0786…`) on the group order, the closing paragraph and the opening of `machine`. No false "last chapter" or "next" remains.
- **The removed sentence** (sight notices steps in the dark more readily): nothing depends on it. The reason now given, fewer codes in the shadows and so banding, is covered by source 8. The 40 words still to write on banding should keep to that.
- **IDs and terms:** no new ID is in use, and no listed term is in another chapter's glossary.
- **Limits and coverage:** 5,930 words by `wc` (5,984 by the checks file), ten headings, all five rows covered. All 30 sources are used in the text. The one [UNVERIFIED] claim is point 3.
- **Not run:** every Mac command, and all labs (not built yet). In this round no Adobe site, `openstax.org`, `ss64.com` or `ccrma.stanford.edu` was contacted.
