FIX

Chapter `images` at 7dfbb3b plus `lead.patch`, compared with the approved brief and its review. Built and tested in a copy
(port 8962, since removed). One thing to fix, seven small ones, five sentences.

## To fix (1)

1. **`labs/images/develop.py`: a correct solution crashes in the part marked "finished".** `show()` accepts a pixel only as a tuple.
   A reader who writes `[sum(...) for r in m]`, the most natural form in Python, gets lists, and the program stops with
   `TypeError: unsupported format string passed to list.__format__`, in code that is not theirs. The project text asks for tuples
   only in `read_tags`. I ran the same solution twice: it passes with tuples and crashes with lists.
   **Change:** `if not isinstance(value, tuple):` becomes `if not isinstance(value, (tuple, list)):`
   Tried: the list version then runs to the end with the right values, and the output with tuples stays the same.
   Worth adding the list version to `test/images.py`. The SHA-256 on the page is worked out by the build.

## Smaller things (not blocking)

1. **Opening, a wrong statement that comes from the brief.** `#formats/numbers` is the first section of File Formats, not its end.
   Old: "[File Formats](#formats/numbers) ended with a picture as a grid of numbers"
   New: "[File Formats](#formats/numbers) began with a picture as a grid of numbers"
2. **`images-ex-clip` contradicts itself.** The answer says the sensor clipped. The explanation says that perhaps only the JPEG's curve did.
   Old: "They were never recorded.\nEvery photosite there reached the white level, so all have the same number.\nThe area is now flat grey."
   New: "They are not in this file.\nEvery pixel there has the same number, 255, so all of them become 200.\nThe area is now flat grey."
3. **`hdr-photo`: the black level is forgotten.** `sensor` says that the floor is not zero, but this table has none, and dividing works only without it.
   Old: "measured without noise by a sensor that a light of 1 fills at exposure 1:"
   New: "measured without noise by a sensor that a light of 1 fills at exposure 1. The black level is already subtracted:"
4. **`raster-vector`: too strong, and not in the brief.** Bitmap fonts and some emoji fonts are raster.
   Old: "Fonts are vector pictures too." New: "Most fonts are vector pictures too."
5. **`gamut`, after the lab:** the ring leaves the smaller triangle only for the red of P3, not "both ways".
   Old: "With red the ring leaves the smaller triangle. With blue it stays on the common corner, and only the numbers show that the colour does not fit."
   New: "The red of P3 lies outside the smaller triangle. The blue of P3 lies on the common corner, and only the numbers show that it does not fit."
6. **`hdmi#chroma`, lead edit 7:** it stands where the brief puts it, but the next sentence, "An HDR block in the EDID names that curve",
   now follows a sentence about still pictures. Better: move "Still pictures use [transfer functions](#images/transfer) too." to the end of the
   paragraph, after "It does not promise 4K at 120 Hz." Gotti approved the other place, so this is for the lead to decide.
7. **390 px, shared by the whole book, not by this chapter:** the opening picture (640 px in 356 px), wide tables, drawings and code scroll inside
   their own boxes. The page itself does not scroll sideways.

## Language: the worst five

1. `gamut`: "undo the curve, multiply by a matrix into XYZ, multiply by the other space's matrix backwards, and apply its curve."
   Nothing in the chapter or in its "Before this chapter" list says what multiplying by a matrix is; `ml-linear` comes 60 chapters later.
   Better: "undo the curve, go to XYZ with one matrix, go on to the other space with a second one, and apply its curve. A matrix is here a table of
   nine numbers: each new value is one row times the three old values, added up."
2. `profiles`: "perceptual, media-relative colorimetric, saturation or ICC-absolute colorimetric." Four names without a meaning.
   Better: "There are four. The two you meet most are *perceptual*, which squeezes the whole picture a little, and *media-relative colorimetric*,
   which keeps the colours that fit and moves only the rest. The others are saturation and ICC-absolute colorimetric."
3. `gamut`: "different mixtures of wavelengths can look alike." Wavelength was explained for sound only.
   Better: "different mixtures of light can look alike. (Light is a wave, and each pure colour of the rainbow has its own wavelength.)"
4. `gamut`: "Under a warm lamp a grey card sends out more red than blue". "Grey card" is used from the first drawing on and never explained.
   Better: "Under a warm lamp a grey card, which reflects red, green and blue equally, sends out more red than blue".
5. Project, `to_srgb`: "multiply `color_matrix` by `SRGB_TO_XYZ`, divide each row by its neutral value, and invert."
   Better: "`times(color_matrix, SRGB_TO_XYZ)` leads from linear sRGB to the camera. Divide each of its rows by the neutral value of that colour.
   `inverse()` then gives the way back."

No American spelling in the prose. "White" has three meanings, and the new note deals with that.

## What was checked

| # | Result |
| --- | --- |
| 1 Brief | All sections, 7 labs with their questions, 7 exercises, 8 checkpoint questions, project steps, terms and lead edits are there with the same meaning. All points of the brief's review are carried out. Nothing is missing |
| Departures | 135 minutes: right, the formula gives 132.5. Pictures left out: right, `chapter-builder.md` asks for it; the only loss is the BT.2020 triangle, whose figures are in the table. Four faults to diagnose: right, the pilot's rule, with the brief's numbers. The develop lab shows the same numbers to a reader who plays with it, which does no harm. Extra exercise checks: those of the brief's review and some more. "Three kinds of white": right, a `note`, not a locked kind. Ten more key terms: none is defined elsewhere |
| 2 Neighbours | `formats#metadata` and `hack-osint#leaks` have exactly the approved text, the second in the wording of the brief's review. The other edits match too. No locked box and no ID changed; no ID reused. `paper.dng` has the hash of the brief, names only "CODEX_LMS Paper Camera", holds no profile, and `make_raw.py` writes it byte for byte |
| 3 Numbers | Recomputed from the x, y of the primaries: the matrices, (234, 51, 35), (117, 251, 76), 1.225/-0.042/-0.020, 1.098. Also the curve (21.6 %, 188, 26 and 3 codes, 1/3295), every exposure value, the gains, demosaicing, merging, log average 0.45, 5/38/122/206/248 and the file sizes. All right. Gamut areas are not printed. New claims read in the builder's saved sources: iPhone HDR by default, gain map in a JPEG, ProRAW's curve, PNG order, *Hold for Comparison*, untagged is sRGB. They hold |
| 4 Output | The 6 `run` blocks match. ExifTool 12.76: the four tags, the warning, and the second form (GPS and artist gone, profile kept) match. Mac commands are marked as not run |
| 5 Labs | `test/images.py`: 417 checks, 0 problems. I also read every setting of sensor, gamut, HDR and develop, and a sample of the rest: no odd line, no answer shown. One right choice each, and each wrong one has a fitting reply. Slider, checkbox, button and radio work by keyboard. No animation with reduced motion, no page error, no outside request. Colours are named in words |
| 6 Exercises | The three solutions pass. 27 of my 28 wrong variants are rejected. The one accepted, "take the largest value that did not clip", gives the same result as the longest exposure |
| 7 Project | Done from an empty folder with the page's downloads: hash, 24 tags, the six lines, eleven patches, strip average (253.5, 153.8, 0) and programs A to D all come out. See "To fix". The Mac step was NOT RUN |
| 8 Language | See above |
| 9 Links, looks | Each internal link opens the section its text names, and `test/links.py` has 0 problems. The 14 outside links answer 200. 1280 and 390 px, light and dark: nothing overlaps, everything can be read |

Also run without a problem: `test/blocks.py images`, `test/artviz.py`, `test/sources.py`, `test/offline.py`, `ui_style --check`, `study_times.py`,
`restructure.py check --terms`. NOT RUN by me: `npm test`, `test/a11y.py`, `consistency.py` (the builder's logs were not checked again).
