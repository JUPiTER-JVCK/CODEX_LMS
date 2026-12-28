FIX

Review of `images.md` (md5 `8e1ce4d7…`) and `images-checks.py` (`c0b168aa…`), 28 December 2026, against the revised `sound.md` (`4ddd0786…`, still being revised). The checks file exits 0, and every number I recomputed is right. Findings 1 to 7 must be fixed before Gate 1. Findings 8 to 17 are smaller.

## Must fix

1. **Section 5, `lab-images-gamma`: a control setting shows the answer.**
   - Quoted: "mix a fixed pair (0 and 255, or 64 and 192) by numbers or by light" and "✓ 146."
   - 64 and 192 mixed by light give 146. So do 200 and 0. The reader sees the right answer on the screen for another pair and can copy it.
   - Change the pair, for example to 32 and 224 (166 by light, 128 by numbers).

2. **Section 5, `lab-images-gamut`, and section 4, `gamut`: "inside/outside" is not defined, and one offered setting contradicts the text.**
   - Quoted: "diagram, xy, linear and stored values in the target, inside/outside" and "that triangle is the **gamut**".
   - Display P3 blue has the same x, y as sRGB blue (0.150, 0.060), so it sits exactly on the sRGB corner. In linear sRGB it is (0, 0, 1.098): above full. The triangle says inside, the channel values say outside. On the corner, rounding decides.
   - Decide by the channel values (below 0 or above full), and say in one sentence that the triangle leaves out brightness. The Profile question ("a little dimmer") needs that sentence too.
   - Also say which curve makes the stored values when BT.2020 is the target, or leave BT.2020 out of the target list. The brief gives only the sRGB curve, and no check covers a BT.2020 conversion.

3. **Section 4, terms, and section 2: `clipping` gets two homes.**
   - Quoted: "Terms: photosite, black level, clipping, …"
   - `sound.md` makes `sound#bits` the home of clipping, removes the term from `sdr-basics` and lists `clipping` in its own glossary. The same name again in `images` makes `python3.12 tools/restructure.py check --terms` report a term defined twice (`twice_defined`).
   - Take it out of the list, link `#sound/bits` where the word first appears in `sensor`, and add clipping to the `sound` row of section 2.

4. **Sections 2 and 4, `profiles`: the linked home tells the reader to delete the profile.**
   - Quoted: "Stripping [metadata](#formats/metadata) for privacy is good; check that the tool keeps the profile."
   - `formats#metadata` teaches `exiftool -all= photo.jpg`. `hack-osint#leaks` teaches the same, and `hack-osint#practice` uses it. ExifTool's FAQ 32 gives `-all= --icc_profile:all -tagsfromfile @ -colorspacetags` to keep the profile and colour tags. Its manual says that with `-All=` "color space information is removed, so the colors may be affected".
   - Name the safe command in `profiles`, and add a lead change: one sentence with a link to `#images/profiles` in the box "Before you share a file". That box is a `tip`, so it is not locked. List `hack-osint#leaks` in section 2.
   - Source: https://exiftool.org/faq.html

5. **Section 6, steps 4 and 5: the reader is not told where to measure.**
   - Quoted: "Centres must be within 1 of: white …, grey …, red …"
   - No coordinates and no order of the patches are given. There are eight patches and only six are listed. A 16 × 16 patch has no single centre pixel.
   - Print them (x, y): white (8, 8), grey (24, 8), red (8, 24), green (24, 24), blue (40, 24), yellow (56, 24). The other two greys are (40, 8) → (63, 63, 63) and (56, 8) → (40, 38, 39).

6. **Section 8, items 1 and 9: the change list no longer agrees with `sound.md`.**
   - Quoted: "`ch_found_02_machine.py`, opening: "The last chapter showed how bits…" → …"
   - `sound.md`, section 8, item 3 now makes exactly this change, with the full sentence. `sound` lands first, so item 9 will already be done.
   - `check_repository()` in `images-checks.py` requires the old sentence. It will exit 1 as soon as `sound` is merged.
   - Replace item 9 by "done with `sound`; check that it reads `[Codes](#codes) showed how bits …`", and accept either wording in the checks file.
   - Write item 1 out in full, as `sound.md` does: `"images": {"part": "algo", "file": "0334", "section": ""}`, the group as `["formats", "codes", "sound", "images"]`, and the entry for `art`. Add the usual records (`dist/`, generated tables, counts, the Welcome map).

7. **Section 7, `images-ex-demosaic`: the only check passes a wrong solution.**
   - Quoted: "Check on 0/255 stripes white at even columns: `(2, 2)` → (255, 127.5, 0)."
   - (2, 2) is a red site. A function that treats every pixel as a red site passes.
   - Add a blue site and both kinds of green site: (3, 3) → (255, 127.5, 0), (2, 3) → (255, 0, 0), (3, 2) → (255, 255, 0). [Recomputed; the order is (y, x).]
   - `images-ex-merge` also needs a check for the promised `None`.

## Smaller

8. **Section 10, source 9 (Adobe DNG 1.7.1.0): cannot open.** `helpx.adobe.com` answered 403 "Access Denied". I did not try another route to the file. The `raw` section and the project rest on it. These claims have other support:
   - DNG as a subtype of TIFF 6.0, mosaic data, `BlackLevel`, `WhiteLevel`: Library of Congress, https://www.loc.gov/preservation/digital/formats/fdd/fdd000188.shtml
   - Tag numbers and types, and 32803 "Color Filter Array": https://exiftool.org/TagNames/EXIF.html
   - No other source here for: the order of the processing steps, and the D50 step of a real conversion. Cite the two pages above as well.

9. **Section 6, step 6: "read the red patch" has no method.** The reader's Python writes a PNG but cannot read the one `sips` writes, and the standard library has no PNG reader. Give a way, such as exporting an uncompressed BMP with `sips -s format bmp` and reading its bytes, marked NOT RUN. Print the whole command with `--out`: the card `cmd-sips` warns that `sips` otherwise overwrites the original.

10. **Section 10, source 19 (third-party `sips` page): no required step depends on it.** Only optional step 6 and `real` do.
    - `sips -g` is already in the book (`system`, card `cmd-sips`). Only the key `all` comes from source 19.
    - `sips` matching to a profile is in Apple's TN2313 [SOURCE 25] in its long form, `--matchTo`. Use that form. The short `-m` is only in source 19.
    - The claim "Assign against match [SOURCE 19, 21]" is better cited to source 25. It says that assigning "doesn't change the pixel values in your file" and that a match "actually modifies pixels". Source 21 covers only Assign.

11. **Section 2: more existing homes to list and link.**
    - `system#ref-desktop` (card `cmd-sips`) and `files#find` (card `cmd-mdls`): `real` uses both commands. No second card. `mdls` depends on the Spotlight index, as `system` says.
    - `formats#metadata` and the `formats` term `IFD` ("a list of 12-byte tag entries in TIFF and Exif"): this is what project step 2 parses. The brief lists that section only for Exif, XMP, GPS and thumbnails.
    - `formats#chunks`: home of PNG chunks, needed for `cICP`, `iCCP`, `sRGB`.
    - `pr-poster#draw`: "SVG is a picture made of text … So a program that can print can draw as well."
    - `opencv#image-resampling` also defines **bilinear interpolation**, and `opencv#geometry` has "Nearest-neighbour enlargement creates blocks". Link the word "bilinear" in `colour-filter`.

12. **Section 4, `transfer`: overlap with `sound#pcm`.** `sound` says that G.711 spaces its codes "finely near zero and coarsely near full scale, so that quiet speech keeps detail". This is the same idea. One sentence with a link joins them. `sound.md` now has fixed section IDs, so use `#sound/bits` for rounding and `#sound/aliasing` for aliasing.

13. **Section 4, `raw`: the simplification is not told to the reader.** "The supplied file's matrix step is simplified" stands only under Claims, which the reader never sees. Put it in the draft and in project step 3: this D65 shortcut is not how a converter treats a real camera's file.

14. **Section 6, step 4, stripes: say what they show.** The three pixels read orange, red and yellow-green, while the chapter promises "orange". Add that (21, 40) is black in the scene and comes out pure red. The average over the stripes is about (254, 154, 0), which is the orange.

15. **Section 4, `raster-vector`:** "`<circle …/>` is 29 bytes at any size" is true only of the element. It draws at another size only inside an `<svg>` with a `viewBox` ([xml#svg](#xml/svg)). Say so, or count the complete file.

16. **Section 8, item 4:** "(chunk paragraph)" is wrong. The words "colour profiles" stand in the explanation after the exercise `fmt-ex-png-chunks`, not in `#chunks`.

17. **Section 10, source 23:** the page given covers only `kMDItemColorSpace`. `kMDItemProfileName` has its own page: https://developer.apple.com/documentation/coreservices/kmditemprofilename

## Checked and in order

- **Numbers, recomputed with separate code** (own TIFF reader and demosaicing, matrices derived from the primaries): all six patches, the three stripe pixels, the four broken versions, sRGB red (234, 51, 35), blue (0, 0, 245), P3 red (1.225, -0.042, -0.020), (165, 59, 47), 21.6 %, 188, 26 against 3 codes, the exposure table, 5/38/122/206/248, 1/3295, 320 and 799, both byte counts.
- **The DNG:** the hash matches (6,590 bytes). LibRaw 0.22.2 opens it and reads the same black, white, pattern and white balance. It also uses the colour matrix, which the brief does not claim. The file is described truthfully as synthetic. The brief does not promise that macOS opens it: "It may refuse the made-up camera".
- **Project measurements:** each broken version leaves its own trace. Black: raised and pinkish grey. Balance: green grey. Curve: dark grey. Matrix: grey unchanged, red duller. Steps 1 to 5 and 7 need only the supplied file and `python3`.
- **Study time:** `PACE` and `EACH` match the formula used. My count gives the same 34 code lines and 6 run blocks, and 2,151 drafted words with table bars counted (the brief leaves the bars out). With drafted words only the result is 118; with the itemised extra words it is 126. So 125 holds, is inside 90 to 200, and is not padded. Only the opening's extra 76 words repeat what its draft already says.
- **Neighbours:** `formats` ("The next chapter builds it") stays true. `codes` is changed by `sound.md`. The new closing of `sound` leads to `images`, and `images` closes on `machine`. With finding 6 settled, no false "last chapter" or "next" remains.
- **Concepts called new:** demosaicing, white point, tone mapping, bracketing, raster and the photographic use of gamma have no home today. Gamut has one word in `css#colours`, white balance one mention in `opencv#light-and-colour`, and transfer function one defining sentence in `hdmi#chroma`. The brief links all three.
- **IDs:** chapter, sections, labs, widgets, exercises, `images-check` and `images-project` are unused. `containers#images`, `html#images` and `sdr-decode#sensor` are sections in other chapters, so their routes differ.
- **Anchors:** every "after …" phrase in section 8 exists. No locked box is touched.
- **Labs:** each question has exactly one right choice. Apart from finding 1, no answer is offered as a setting. Colour is never the only carrier: swatches have numbers, mosaic sites have letters, triangles have names and line styles.
- **Sources, supported:** 1 to 8, 10 to 18, 20, 22, 24 to 26. **Partly:** 19 (third party), 21 (Assign only), 23 (one of two keys). **Cannot open:** 9.
- **Limits and coverage:** 5,933 of 6,000 words, ten headings. All five rows (Digital imaging, HDR imaging, Color reproduction, Raw image format, Raster graphics) are covered.
- **Not run:** every Mac command, and all labs (not built yet). `openstax.org` was not fetched. No web page tried to give instructions.
