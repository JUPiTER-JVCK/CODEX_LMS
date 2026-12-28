FIX

Chapter `sound` at 3a3ec25 plus `lead.patch`, compared with the approved brief. Built and tested in a copy (port 8931, since removed).
`dist/index.html` came out identical to the builder's. One thing to fix, seven small ones.

## To fix (1)

1. **`sound-ex-shrink`: the check accepts a wrong answer.** The task asks for "the average of every complete group of `n`".
   `range(0, len(samples) - n, n)` drops the last complete group whenever the length is a multiple of n
   (`[1,2,3,4,5,6]`, 3 gives `[2.0]` instead of `[2.0, 5.0]`). The page still says "All checks passed"; tried in the browser.
   It is the very mistake that hint 2 is about. The only exact test uses seven values, where the mistake does not show.
   **Change:** after the existing `average_every` assert in `check`, add
   `assert average_every([1, 2, 3, 4, 5, 6], 3) == [2, 5], "the last group counts too when it is complete"`
   The given solution passes this; the wrong one fails.

## Smaller things (not blocking)

1. **`sound-ex-wave`** accepts `n / 8000` for the length and counts -32767 as a limit. In the check, replace
   `assert got[0] == 44100 and got[2] == -6.0 and got[3] == 0, got` by
   `assert got[0] == 44100 and abs(got[1] - 4 / 44100) < 1e-9 and got[2] == -6.0 and got[3] == 0, got`, and add
   `assert report(recording([-32767, 0], 8000))[3] == 0, "-32767 is not the limit"`.
2. **`lab-sound-bits`**, 3 bits at -24 dBFS, shows "1 steps, which 0.0 bits can count". Write
   `m.empty ? '1 step: always 0' : num(m.steps) + ' steps, which ' + ...`.
3. **"frame" has three meanings** and only "codec" gets a warning: a left/right pair (`pcm`), 256 bits on the link (`pc-audio`), a short
   piece of sound (`smaller`). In `pc-audio`, "the link carries a frame of 256 bits" becomes "the link carries a frame of 256 bits (here a frame
   is one round of the link, not one pair of samples)". In `smaller`, "cuts sound into short frames" becomes "cuts sound into short pieces".
4. **Sources.** RFC 3551 (G.711), 9639 (FLAC) and 6716 (Opus, 6 to 510 kbit/s) support printed figures but are not named.
   Add one line to the source list: `[RFC 3551](https://www.rfc-editor.org/rfc/rfc3551), [RFC 9639](https://www.rfc-editor.org/rfc/rfc9639) and [RFC 6716](https://www.rfc-editor.org/rfc/rfc6716): telephone sound, FLAC and Opus`.
5. **Project table, copy B:** the 33.1 dB cannot be read from `measure.py`. Drop the second sentence; the step of 1,024 is proof enough.
6. **Project, "Name every fault":** "a heavily clipped wave is almost square" names A's fault before the reader has. Move that paragraph to
   "Compare with the recipe". (The brief's review asked for the sentence, not for this place.)
7. **390 px, shared by the whole book, not by this chapter:** the COPY button covers the end of long card lines (`afplay ... FILE`), and the opening
   picture scrolls sideways (640 px in 356 px, the same in `codes`, `machine` and `hdmi`). For the lead, some other time.

## Language: the worst five

1. `sampling`: "If every frequency in a signal is below a limit W, samples taken every 1/(2W) seconds determine it completely."
   Add: "For W = 4,000 Hz that is one sample every 1/8,000 of a second."
2. `level`: "That section counts power." The reader has not been there; the link leads about 100 chapters ahead. Better: "Decibels usually compare powers."
3. `pc-audio`: "The controller drives a 24 MHz clock, still in 48 kHz frames, with 1,000 bits per frame outwards and 500 inwards: 48 and 24 Mbit/s."
   Four figures in one sentence. Split after "frames".
4. `playback`: "The recorded sound is in that staircase, but so are copies of it at frequencies above half the sample rate, which the sharp steps bring with them."
   Better: "The recorded sound is in that staircase. The sharp steps add copies of it, at frequencies above half the sample rate."
5. `bits`: "Radio receivers win some of it back by decimation, filtering and thinning a signal ..." What "it" is stays open. Better: "win some of these decibels back".

No American spelling found. No idea is repeated beyond the summary and the mistakes list.

## What was checked

| # | Result |
| --- | --- |
| 1 Brief | All sections, 5 labs, 7 exercises, 10 questions, project steps, 19 terms, 3 cards and every lead edit are there with the same meaning. The seven points of the brief's review are carried out, except that the Mac commands are marked as not run instead of tried. Nothing is missing. Added and all right: `log10`, RMS, chipset, resampler and register explained; tables in the project; the row "SDR spectrum displays and sound files" in `rf-physics` |
| Departures | "masking (sound)": right, because `ch_pr_13_chat` already defines "masking". RFCs: small point 4. Aliasing picture beside its lab: the brief asks for it, and it shows one fixed case. 120 minutes: the formula gives 119.6 |
| 2 Numbers | All recomputed and right: period, wavelengths, dB, aliases, 14.3 dB, 49.9/98.1 dB, 918.75 Hz, sizes, delays, link rates, mask levels. `-v` "from 0 to 1, not linear" is what the brief's source 27 says. The two WHO figures were read at the source. The other sources were not opened again |
| 3 Output | The 3 `run` blocks and the `measure.py` output are identical when run. All Mac commands are marked as not run |
| 4 Labs | `test/sound.py`: 259 checks, 0 problems. Every control changes the evidence. One right choice each, feedback fits. No setting answers a question; 5.3 ms does appear for 128 and 256 frames at 48,000 Hz, but as the answer to another case. Play and Stop work by keyboard. No AudioContext before a click, never above 0.1. Nothing moves with reduced motion |
| 5 Exercises | The three solutions pass. 17 of my 21 wrong variants are rejected. Accepted: the one to fix, the two in small point 1, and dividing by 32767, which makes no difference after rounding |
| 6 Project | Done from an empty folder with only the page's downloads: every figure in the table comes out, and `make.py` writes the same six files. Steps with Mac commands NOT RUN |
| 7 Language | See above |
| 8 Neighbours | Apart from line numbers, only the edits of the brief differ in the generated chapters. No box changed, no ID changed or reused. Links open the chapters their text names; `test/links.py` 0 problems |
| 9 Looks | 1280 and 390 px, light and dark: no overlap in the chapter's own parts, no unreadable colour, the page does not scroll sideways |

Also run, all without a problem: `test/blocks.py sound`, `test/artviz.py`, `test/rf.py`, `test/sources.py`, `npm test` (I saw only the end of its output: the last suite, 94 of 94),
`lint_ascii`, `ui_style --check`, `consistency.py`, `add_v3_updates --check`, `restructure.py check --phase 4`.
