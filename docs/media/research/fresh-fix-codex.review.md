FIX

Check of commit `caccd5a` (`media/wrapup-codex-2`), merged without a commit into `expand/media` at `a400b52`. It was compared with the reader’s report (`fresh-read-codex.md`), the four approved briefs with their reviews, and the rest of each chapter.

All 42 findings of the reader were taken up: 41 with a change and one left alone for a good reason. No number is wrong, and no ID, box, program, table, lab, term or printed output changed. The fault is another one: several passages lost facts and links that the briefs ask for, and some new sentences are harder to read than the old ones. 23 points must be fixed, and 12 are smaller. All of them are in one patch and were tested together.

Every old text below stands exactly once in its chapter after the merge.

## To fix

### 1. Sound · `level`: what full scale is

File: `chapters/ch_sound.py`. The brief defines full scale as the largest number the format holds. The new text calls it “a reference swing” and no longer says which one, although `bits` builds clipping on it. The reader only asked for the sign and for silence. The new text answers both and keeps the definition.

Old:

```text
The format sets a reference swing called **full scale**. A swing of that magnitude is 0 dBFS. Smaller swings give negative readings, and silence has no finite dBFS reading.
```

New:

```text
In a file, 0 dBFS is **full scale**, the largest swing the format can hold. A swing is counted from zero, upwards or downwards. Every smaller one has a negative level, and silence has no level at all.
```

### 2. Sound · `sampling`: `k` and the point of the 4,000 Hz line

File: `chapters/ch_sound.py`. The paragraph stands before the program and uses `k` without saying what it is. It brings in “radians”, which the chapter does not explain. It also lost the point of the example: the word “below” in the theorem, and a tone that turns into a list of zeros. Both are in the brief.

Old:

```text
Each sample comes `k / rate` seconds after the start. The sine goes round 2π radians per cycle. Multiplying by 16,384 sets the tone’s amplitude. At exactly half the rate, the samples can all land on zero crossings.
```

New:

```text
In the program, sample number `k` comes `k / rate` seconds after the start. `2 * math.pi` is one full turn of the sine, so one repeat of the tone. 16,384 is the amplitude, half of full scale in 16 bits. The second line shows why “below” matters. A tone at exactly half the rate can be sampled just as it crosses zero, and the list is all zeros.
```

### 3. Sound · `aliasing`: the link to pictures

File: `chapters/ch_sound.py`. The brief asks for this link, and the paragraph makes sense without following it. It was the only link from this chapter to `#opencv/image-resampling`. The better sentence about the fifth of the amplitude stays.

Old:

```text
filters hard first.'),
    CALLOUT('gotcha', 'Do not thin samples'
```

New:

```text
filters hard first. Pictures suffer the same way when you [keep every second pixel](#opencv/image-resampling).'),
    CALLOUT('gotcha', 'Do not thin samples'
```

### 4. Sound · Project: what the starter does

File: `chapters/ch_sound.py`. A calculation that is not written yet measures nothing. The sentence before is about `afinfo`, which exists only on a Mac, so the reader without one must hear that the starter works everywhere.

Old:

```text
The starter reads the header and estimates the level of each listed tone. The unfinished peak calculation measures the largest sample magnitude across the whole recording. Here is the Linux run for the first file.
```

New:

```text
The starter reads the header on any system, and it measures the level of each listed tone. The peak is still to be written: it is the largest swing in the whole recording, whatever the tones in it. This is what the starter printed on Linux for the first file:
```

### 5. Images · `sensor`: four times the light arrives, not “is collected before clipping”

File: `chapters/ch_images.py`. “Collects four times as much light before clipping” can be read as a higher ceiling. The next paragraph says the opposite: the ceiling is fixed.

Old:

```text
Each pair of lines shows one patch. In the second exposure the shutter stays open four times as long and the sensor collects four times as much light before clipping.
```

New:

```text
Each pair of lines shows one patch. For the second line the shutter stays open four times as long, so four times as much light arrives.
```

### 6. Images · `colour-filter`: bilinear is one method of demosaicing

File: `chapters/ch_images.py`. The text no longer says that this is a way of demosaicing. “Along rows and columns” does not fit the four corners two sentences later. The home of bilinear interpolation is `#opencv/image-resampling`, and the link to it, which the brief asks for, was lost.

Old:

```text
**Bilinear interpolation** combines nearby measurements along rows and columns. In this mosaic the neighbours of each missing colour get equal weight.
```

New:

```text
The plainest method, bilinear, takes the mean of the nearest sites that measured the missing colour. ([Resampling](#opencv/image-resampling) uses the same method between pixels.)
```

### 7. Images · `transfer`: 128 is not half the light

File: `chapters/ch_images.py`. The point of the section, that half the number is not half the light, was lost. The reader asked only for the step from 128 to `c`.

Old:

```text
Set `c = 128 / 255` on the curve to get about 21.6 % of full light. Half the light is stored as 188.
```

New:

```text
Take the stored value 128. Then `c = 128 / 255` is about half, but the light is only 21.6 % of full. Half the light is stored as 188.
```

### 8. Images · `gamut`: what the diagram leaves out

File: `chapters/ch_images.py`. The conclusion is missing: that the diagram has no brightness in it. The later sentence about the triangle needs it.

Old:

```text
Use `x = X/(X+Y+Z)` and `y = Y/(X+Y+Z)` to place a colour on the **chromaticity diagram**. Scaling X, Y and Z together leaves x and y unchanged.
```

New:

```text
Work out `x = X/(X+Y+Z)` and `y = Y/(X+Y+Z)`, and every colour becomes a point on a flat map, the **chromaticity diagram**. More of the same light makes X, Y and Z larger by the same factor, so x and y stay the same. The map shows colour without brightness.
```

### 9. Images · `gamut`: triangle and numbers

File: `chapters/ch_images.py`. “Chromaticity” is not explained as a word, and “a match” has nothing to refer to. The brief’s sentence, that triangle and numbers can disagree, leads to the example of the P3 blue.

Old:

```text
The triangle describes chromaticity. A match at a particular brightness can still require a channel to go above full.
```

New:

```text
The triangle leaves brightness out, so triangle and numbers can disagree: a colour inside it may still need more than full from one channel.
```

### 10. Images · `raw`: the program leaves the matrix out

File: `chapters/ch_images.py`. The table above has a matrix row and the program has none. The text no longer says so, and “either way” stays open. The brief also asks to call the step a shortcut that fits only this file.

Old:

```text
For this grey patch, the toy matrix changes the linear values slightly and the rounded sRGB bytes agree either way. Coloured patches need the matrix. This example assumes the balanced numbers already use D65.
```

New:

```text
The program leaves the matrix out. For this grey patch the matrix changes the linear values by less than a thousandth, and the rounded sRGB values stay the same. Coloured patches need it. The matrix step is a shortcut here: it takes the balanced numbers to be in D65 already, and the file of this chapter is made that way.
```

### 11. Images · Project, `to_srgb`: the steps to take

File: `chapters/ch_images.py`. This is a task, and the text no longer tells the reader to divide the rows. It also lost the last step, applying the matrix to the pixel. The explanation of the two directions stays.

Old:

```text
`times(color_matrix, SRGB_TO_XYZ)` maps linear sRGB through XYZ to raw camera values. Dividing each row by its neutral value makes the destination balanced camera values. `inverse()` gives the direction the pixels need, from balanced camera values to linear sRGB.
```

New:

```text
`times(color_matrix, SRGB_TO_XYZ)` leads from linear sRGB through XYZ to raw camera values. Divide each of its rows by the neutral value of that colour, and it leads to balanced camera values. Your pixels need the opposite direction, and `inverse()` gives it. Each new value is then a row of the result times the pixel, added up.
```

### 12. Screens · `pixels`: the buffer and other scaled sizes

File: `chapters/ch_screens.py`. “Buffer” is not explained here. The statement of the brief that other scaled sizes give more or less room was lost, and “See it for real” needs it.

Old:

```text
At scale 2 the system draws each point as 2 × 2 pixels in a buffer. It can rescale that buffer to fit the panel’s native resolution.
```

New:

```text
At a scale of 2 the system draws each point as 2 × 2 pixels, in a picture held in memory. If that picture has another size than the panel, it is rescaled to fit. So other scaled sizes give more or less room without changing the panel.
```

### 13. Screens · `tv-names`: what scaling cannot do, part 1

File: `chapters/ch_screens.py`. Scaling does not line the picture up: two sentences later the source pixels “cannot land on whole ones”. The old statement was right and is in the brief.

Old:

```text
Scaling lines the picture up with the panel’s native resolution.
```

New:

```text
A panel always shows its native resolution, whatever arrives.
```

### 14. Screens · `tv-names`: what scaling cannot do, part 2

File: `chapters/ch_screens.py`. The brief asks for this fact and for the comparison with paper. Both were lost. The reader asked for one short reminder in place of the repetition, not for none.

Old:

```text
The [resampling step](#opencv/image-resampling) can soften edges because the extra pixels are estimates.
```

New:

```text
This [resampling](#opencv/image-resampling) can soften edges. It cannot put back detail that was never sent: a paper size names the sheet, not what is printed on it.
```

### 15. Screens · `lcd`: the polariser

File: `chapters/ch_screens.py`. “Component of a light wave” is a term of physics that nobody has explained. The link to polarisation, which the brief asks for, was lost.

Old:

```text
In front of it stands a **polariser**, a film that passes the component of a light wave vibrating along one direction.
```

New:

```text
In front of it stands a **polariser**. Light is a wave that vibrates across its path, and this film passes only the part that vibrates in one direction ([radio waves](#rf-physics/polarisation) have such a direction too).
```

### 16. Screens · `pixel-matrix`: a transistor for each pixel

File: `chapters/ch_screens.py`. That each pixel has its own transistor is what makes a matrix active. The glossary, the summary and the checkpoint say it, and the section no longer did. The capacitor, which the reader asked for, stays.

Old:

```text
In an **active matrix** a transistor lets the selected row set the pixel. A small capacitor holds that setting between visits, much as a [memory cell](#machine/memory) keeps a charge.
```

New:

```text
In an **active matrix** each pixel has its own transistor, a switch that lets the value in during the row’s turn. A small capacitor holds the value until the next turn, much as a [memory cell](#machine/memory) keeps a charge.
```

### 17. Screens · `touch-events`: the drawing shows no `SYN`, part 1

File: `chapters/ch_screens.py`. The rows of the drawing did not show the mark that the text promised. The reader asked for the label in the drawing itself. Part 2 puts it there.

Old:

```text
Each row below ends with a sync mark (`SYN`), which tells the program to emit a snapshot.
```

New:

```text
A sync mark (`SYN`) ends a snapshot: now the program can read where every finger is.
```

### 18. Screens · `touch-events`: the drawing shows no `SYN`, part 2

File: `chapters/ch_screens.py`. As part 1.

Old:

```text
     ⟪d:what happens⟫        ⟪d:sent⟫                       ⟪d:slot 0⟫      ⟪d:slot 1⟫
     finger down         slot 0, number 7, 10, 20   ⟪m:7⟫ at 10,20  empty
     second finger down  slot 1, number 8, 50, 60   ⟪m:7⟫ at 10,20  ⟪c:8⟫ at 50,60
     second one moves    x 55                       ⟪m:7⟫ at 10,20  ⟪c:8⟫ at 55,60
     first one lifts     slot 0, number -1          empty       ⟪c:8⟫ at 55,60
```

New:

```text
     ⟪d:what happens⟫        ⟪d:sent⟫                            ⟪d:slot 0⟫      ⟪d:slot 1⟫
     finger down         slot 0, number 7, 10, 20, ⟪w:SYN⟫   ⟪m:7⟫ at 10,20  empty
     second finger down  slot 1, number 8, 50, 60, ⟪w:SYN⟫   ⟪m:7⟫ at 10,20  ⟪c:8⟫ at 50,60
     second one moves    x 55, ⟪w:SYN⟫                       ⟪m:7⟫ at 10,20  ⟪c:8⟫ at 55,60
     first one lifts     slot 0, number -1, ⟪w:SYN⟫          empty       ⟪c:8⟫ at 55,60
```

### 19. Circuits · `loop`: impedance is not a resistor

File: `chapters/ch_circuits.py`. The brief has this sentence only to keep the two apart. The new text ties impedance to the power calculation and drops the warning.

Old:

```text
Later, the same calculation gives a [USB port’s budget](#rfdev-alfa/port), and the 50 ohms of an [antenna cable](#rf-physics/matching) describes its impedance to travelling waves.
```

New:

```text
The same calculation gives a [USB port’s budget](#rfdev-alfa/port). (The 50 ohms of an [antenna cable](#rf-physics/matching) is impedance, which concerns waves. It is not the value of a resistor.)
```

### 20. Circuits · `divider`: what a divider is good for

File: `chapters/ch_circuits.py`. The conclusion was lost. The brief asks for it, and “Common mistakes” builds on it. “Across the same tap and ground” is hard to read. The worked step that the reader asked for stays.

Old:

```text
Anything that does is a **load**. A 10 kΩ load and the 10 kΩ lower resistor stand across the same tap and ground. Those parallel paths draw twice the current of one path, so together they act as 5 kΩ. The tap sits at 5 V × 5 / (10 + 5), or 1.67 V. A 1 MΩ load draws much less current and leaves the tap at 2.49 V.
```

New:

```text
Anything that does is a **load**, and it stands in parallel with R2. A 10 kΩ load takes the same current as a 10 kΩ R2, so the two together act as 5 kΩ. The tap then sits at 5 V × 5 / (10 + 5) = 1.67 V. With a 1 MΩ load it is 2.49 V. So a divider carries information, not power.
```

### 21. Circuits · `active`: the inverter as an amplifier

File: `chapters/ch_circuits.py`. The brief’s point, that a NOT gate can amplify, was lost, so the explanation had no purpose. `clock` needs it: an inverter keeps the crystal ringing.

Old:

```text
A resistor can feed a rise at a NOT gate’s output back to its input. That rise makes the inverter pull its output down, which helps hold it near its switching point.
```

New:

```text
Even a logic inverter, a NOT gate, amplifies there. A resistor from its output to its input holds it there: when the output rises, the input rises too, and that pulls the output down again.
```

### 22. Circuits · `clock`: the PLL keeps the error of the crystal

File: `chapters/ch_circuits.py`. The result was lost and only the reason was left. The next sentence, “Common mistakes” and `circ-ex-ring` all rest on the result.

Old:

```text
Multiplying both the expected count and the error by the same factor leaves the error in ppm unchanged.
```

New:

```text
The result is as wrong, in ppm, as the crystal was: the PLL multiplies the right count and the error alike.
```

### 23. Circuits · `motion`: why no pin can drive a loudspeaker

File: `chapters/ch_circuits.py`. The brief’s conclusion about the pin was lost. RMS needs a link to its home, and the step from voltage to power was not shown.

Old:

```text
A loudspeaker needs an amplifier. A sine wave with a peak of 2.5 V has an RMS voltage of 2.5 / √2. Across 8 Ω this gives 0.39 W on average, with a peak current of 312 mA.
```

New:

```text
No pin drives a loudspeaker directly. A sine wave with a peak of 2.5 V has an [RMS](#sound/level) voltage of 2.5 / √2 = 1.77 V. Across 8 Ω that is 1.77² / 8 = 0.39 W on average, and the current peaks at 312 mA.
```

## Smaller points

### 24. Sound · `bits`: why 10 and not 20

File: `chapters/ch_sound.py`. The old hint contrasted 10 with 20. The new text has to do that now.

Old:

```text
The example squares the samples and errors to compare their powers. Power ratios use 10 × log10 because squaring doubles the logarithm.
```

New:

```text
The example compares powers, so it adds up the squares of the samples and of the errors. For squares the rule is 10 × log10 and not 20, because squaring has already doubled the logarithm.
```

### 25. Sound · `pcm`: “interleaves” in plain words

File: `chapters/ch_sound.py`. “Interleaves” is not explained. The reader asked for mono as well.

Old:

```text
A PCM WAV file interleaves their samples in left, right order. Each **frame** has one sample per channel.
```

New:

```text
In a WAV file their samples take turns: left, right, left, right. A **frame** is one sample from each channel, so in mono it is a single sample.
```

### 26. Sound · `path`: say what is being worked out

File: `chapters/ch_sound.py`. The paragraph began with an instruction and gave its purpose only afterwards.

Old:

```text
Divide the frames in a block by the number played per second. At 48,000 frames a second, a block of 512 frames takes 10.7 ms to fill.
```

New:

```text
A block takes time to fill: its frames divided by the frames per second. 512 / 48,000 is 10.7 ms.
```

### 27. Images · `transfer`: greyscale weights and television

File: `chapters/ch_images.py`. “Greyscale code” is unclear. The names PQ and HLG and the fact that the weights differ are in the brief.

Old:

```text
Applying weights to stored RGB gives a greyscale code instead of a measure of light. See [OpenCV](#opencv/light-and-colour) for an example and [TV, HDMI and DisplayPort](#hdmi/chroma) for other transfer curves.
```

New:

```text
[OpenCV’s greyscale weights](#opencv/light-and-colour) are different and are applied to stored values, so their sum is not a measure of light. Television has transfer functions of its own: the HDR curves PQ and HLG are in [TV, HDMI and DisplayPort](#hdmi/chroma).
```

### 28. Images · `profiles`: the order of the PNG chunks

File: `chapters/ch_images.py`. The text gave the order only in passing. “Chromaticities” is not explained in the chapter.

Old:

```text
PNG readers prefer the first of these [chunks](#formats/chunks) present. `cICP` names a standard colour encoding, `iCCP` carries a compressed ICC profile, and `sRGB` selects sRGB. Last comes `cHRM` with `gAMA`, which give chromaticities and gamma.
```

New:

```text
PNG also has short forms, as [chunks](#formats/chunks). If a file has several, the first of this list counts: `cICP`, code numbers for a standard space; `iCCP`, a whole ICC profile, compressed; `sRGB`, which only says that the space is sRGB; then `cHRM` with `gAMA`, the primaries, the white point and the exponent of the curve.
```

### 29. Images · `raw`: the gains in numbers

File: `chapters/ch_images.py`. “Triplet” and “reciprocals” are not needed. The numbers show the link to the gains 2.01, 1 and 1.6 of the section before.

Old:

```text
divide by the neutral value for each filter. In this file the neutral triplet has green scaled to 1, so its reciprocals give the channel gains.
```

New:

```text
divide each number by the neutral value of its own filter, here 0.5, 1 and 0.625. That is the same as multiplying by the gains 2, 1 and 1.6.
```

### 30. Images · `raster-vector`: what the `viewBox` is for

File: `chapters/ch_images.py`. Without “to resize it” the sentence has no link to the one before.

Old:

```text
(The `viewBox` of an [SVG](#xml/svg) declares the coordinate rectangle to fit into the output.)
```

New:

```text
(To resize it, give the [`<svg>`](#xml/svg) around it a `viewBox`, the part of the drawing that is fitted into the output.)
```

### 31. Screens · `tv-names`: p and i

File: `chapters/ch_screens.py`. Checkpoint question 3 asks for exactly this, and “alternating fields of lines” does not say it clearly.

Old:

```text
The p means **progressive**, with whole pictures. The i means **interlaced**, with alternating fields of lines.
```

New:

```text
The p means **progressive**: each picture comes whole. The i means **interlaced**: each picture comes as two fields, one with the even lines and one with the odd ones.
```

### 32. Screens · `lcd`: TN, VA and IPS

File: `chapters/ch_screens.py`. It was not said what kind of thing the three names are, and “starts them upright” needs a direction.

Old:

```text
Twisted nematic (TN) twists the molecules through the layer. Vertical alignment (VA) starts them upright. In-plane switching (IPS) turns them parallel to the glass to reduce colour changes seen from the side.
```

New:

```text
Three names say how the molecules are arranged. With TN (twisted nematic) they form a twist from one sheet of glass to the other. With VA (vertical alignment) they stand upright on the glass until a voltage is applied. With IPS (in-plane switching) they turn parallel to the glass, to reduce the colour change you see from the side.
```

### 33. Screens · `refresh`: which model

File: `chapters/ch_screens.py`. “The model” had not been mentioned before.

Old:

```text
The model starts with sharp video frames and assumes instant pixel response. The smear is speed times hold time.
```

New:

```text
In the simplest model the video frames are sharp and the pixels change at once. Then the smear is speed times hold time.
```

### 34. Circuits · `capacitor`: which “it”

File: `chapters/ch_circuits.py`. “It” could be the part.

Old:

```text
When a part releases an I²C line, it follows the charging curve above.
```

New:

```text
When a part releases an I²C line, the line follows the charging curve above.
```

### 35. Circuits · `coil`: the time constant

File: `chapters/ch_circuits.py`. The old text said what the current does. The new one only named the formula.

Old:

```text
For series resistance R in the current path, τ = L / R is the time constant for the current.
```

New:

```text
With a resistance R in the same loop, the current grows and dies with the time constant τ = L / R.
```

## The reader's findings, one by one

The numbers are those of `fresh-fix-codex.md`. “Loss” means that the finding is answered, but something the brief asks for went with it.

| Findings | Result |
| --- | --- |
| 1, 3, 5 to 9 (sound) | Answered. 5 lost a link (point 3). 3, 6 and 7 can be plainer (smaller points) |
| 2, 4, 10 (sound) | Answered, with a loss or a new unclear sentence (points 1, 2 and 4) |
| 11, 12, 13, 15, 18, 21 (images) | Answered, with a loss (points 5 to 11) |
| 14, 16, 17, 20 (images) | Answered. Each has a smaller point |
| 19, 22 (images) | Answered well |
| 23, 25, 29, 30 (screens) | Answered. 25 and 29 have a smaller point |
| 24, 26, 27, 28, 31 (screens) | Answered, with a loss (points 12 to 18). In 31 the text promised a mark that the drawing did not show |
| 32 (screens) | Left alone. The reason is good: the warning about the shop label stands once in the teaching text, in `led-walls`. The table and `lcd` do not repeat it |
| 33, 34, 37, 39, 41 (circuits) | Answered, with a loss (points 19 to 23) |
| 35, 36, 38, 40, 42 (circuits) | Answered. 35 and 36 have a smaller point. The answer to the relay task still fits the shorter question |

Two losses were accepted. “Rice coding” is gone from `smaller`: the reader stopped at the name, and nothing in the book refers to it. The I²C manual is no longer named in `capacitor`, but it is in the list of sources.

## What was checked

- **Everything except the prose.** The generated data of the four chapters was compared before and after the merge. IDs (36, 37, 39 and 37), boxes, programs with their output, labs, tables, commands, checkpoints and terms are the same. The only change outside the running text is one hint in `sound-ex-quantise` and one passage in each of three projects.
- **Sums, worked out again.**
  - Sound: the average of six samples leaves 0.194 of a 10,000 Hz tone, which is -14.3 dB. 24 MHz gives 500 cycles a frame, and 1,000 and 500 bits give 48 and 24 Mbit/s. 512 frames last 10.7 ms. RMS lies 3.01 dB below the peak of a sine.
  - Images: 128 is 21.6 % of full light and 188 is 50.3 %. The gains are 1 / 0.5 = 2 and 1 / 0.625 = 1.6. The average by logarithms is 0.454 and the scale 0.397. The matrix, computed from the tags of `paper.dng`, changes the grey patch by at most 0.0003, and the two directions in `to_srgb` are right.
  - Screens: 67.3 and 134.6 pixels per degree; 6.2 and 3.1 pF.
  - Circuits: 1.67 V and 2.49 V; ln(0.7 / 0.3) = 0.8473; 1,695 and 796 ns; 0.39 W and 312 mA; 55 mA for the 3 V relay.
- **Homes.** The added explanations of voltage, DMA, RMS, fields and phase are short and agree with their home chapters. Bilinear interpolation needed its link back (point 6).
- **Language.** British spelling, no idioms, no first person.
- **Study time.** The stated times stay: 120, 135, 120 and 115 minutes. By the formula the commit gives 120.17, 133.21, 120.20 and 117.30. With the patch it is 120.50, 133.70, 120.71 and 117.39. Circuits becomes 120 from 117.5 on, so any further addition there needs a cut.

## Tests

All were run on Linux after a build, first with the merge alone and then with the patch.

| Test | Merge alone | With the patch |
| --- | --- | --- |
| `test/blocks.py sound images screens circuits` | passed | passed |
| `test/sound.py` | passed | passed |
| `test/images.py` | passed | passed |
| `test/screens.py` | passed | passed |
| `test/circuits.py` | passed | passed |
| `test/links.py` | passed | passed |
| `test/sources.py` | passed | passed |
| `test/restructure.py` | passed | passed |
| `test/navviz.py` | passed | passed on its own; a run beside three others stopped at page-load limits of 5 seconds |
| `test/uipolish.py` | 1 failure, see below | passed on its own; the same failure beside three others |
| `tools/lint_ascii.py` | passed | passed |
| `tools/ui_style.py --check` | passed | passed |
| `tools/study_times.py --check` | passed | passed |
| `tools/consistency.py` | only M11 failed, because the terminal reader’s packages were not installed in this checkout | passed, with the packages |

The failure in `test/uipolish.py` was the contrast of four buttons in the header of `#formats` in the dark theme. The test waits 250 ms for the colours to change, and the machine was busy. This commit does not touch that page or any style.

## Not run

- `test/a11y.py`: WebKit is missing here.
- `npm test` and the Mac and iOS app.
- ngspice and every Mac command. The commit changed none of them.
- The patch holds only `chapters/`. The lead has to build `dist/` after applying it.
