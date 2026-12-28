PASS

Second review of `sound.md` (md5 `4ddd0786…`) and `sound-checks.py` (`40fab7a2…`), 28 December 2026. The checks file exits 0. All 16 findings of the first review are closed. Nothing new blocks the chapter. Seven small points are under "For the builder", and two concern other briefs.

## The 16 findings

| # | Finding | Now |
| --- | --- | --- |
| 1 | Opening of `machine` becomes false | Closed. The new sentence is in the change list, and the old one occurs exactly once in the file |
| 2 | Copy B could not be found | Closed. The new measurement gives 1,024 for B and 1 for the other five files |
| 3 | `clipping` left unexplained in `sdr-basics` | Closed by edit 3 in `#gain` |
| 4 | `#direct` also teaches ordinary folding | Closed. Section 2 says so, and open question 1 asks Gotti for the exception |
| 5 | Four existing homes missing | Closed. Each has a stated home and a link |
| 6 | 150 minutes not supported | Closed: 115, itemised |
| 7 | Unverified claims in use | Closed. DAC, system mixing, MP3 and masking have sources that support them |
| 8 | No level limit when listening | Closed: volume low first, `-v 0.1 -t 0.4`, copy A last |
| 9 | `hw-embedded#sample-rate` does not exist | Closed: `hwemb-sample` in `#analyser` |
| 10 | `lab-sound-bits` misleading, and its question offered as a setting | Closed: span instead of a count; the question uses -36 dBFS, which is not offered; answer 10 |
| 11 | 3,000 Hz choice was already in the evidence | Closed: replaced by 900 Hz and 600 Hz |
| 12 | Wording of the sampling theorem | Closed: "every frequency … is below a limit W" |
| 13 | G.711 source shows only the title | Closed: RFC 3551 added |
| 14 | Intel change notice not needed | Closed: removed; the ICH6 manual is cited |
| 15 | "Successor" and masking went further than their sources | Closed: Microsoft and MIT sources |
| 16 | Size of the WAV files | Closed: 208 KB, or 278 KB as base64 |

## What was checked again

- **Time:** I built the blocks from the drafts, pictures and `run` code and gave them to `minutes()` in `tools/restructure.py`: 115.1, shown as 115. It is within 90 to 200 and not padded.
- **Project, end to end:** I made the six files from the brief's recipe with separate code and followed steps 1 to 3. Every number in the table came out. A, B, C and E can each be told apart, and D is clean. Steps 4 and 5 are NOT RUN (no Mac).
- **Listening:** the order (volume, original, copy A last) keeps the reader safe even if `-v` works differently than expected. The brief says that `-v` has no official description and asks for a check on a Mac.
- **Edits in other chapters:** every quoted passage exists in the named section. All are unique there, except the one in point 1 below. No locked box is changed (rule 3), no ID changes (rule 1), and no text is removed from `sdr-basics` apart from two glossary terms that move under the same names. The IQ difference stays in `#rate`.
- **`machine` opening:** `images.md`, section 8, item 9 proposes the same change with the same words. They do not contradict each other. After `images` lands, `sound` closes on `images` and `images` closes on `machine`, which also fits.
- **dBFS and decibels:** at home in `rf-physics#decibels`. `sound` adds the amplitude rule and links. dBFS is no longer listed as a new term.
- **New sources, all opened:** 1, 2, 3, 10, 13 to 16, 23 to 26 support their claims. 8 supports 8 bits, 8,000 Hz and the two laws. 27 supports `-v` and `-t`, and says that the volume scale is not linear. The other sources are unchanged since the first review. The three barred sites were not fetched, and no request was refused.
- **Labs:** one right choice each, no answer printed in the evidence, all feedback numbers recomputed. Nothing plays before a click; gain is capped at 0.1.
- **Unverified:** only the `afconvert` names `LEI16` and `WAVE`, in optional step 5. No lab, exercise or required step needs them.
- **Limits:** 5,995 of 6,000 words, ten headings, new IDs unused, all three coverage rows covered.

## For the builder

1. **`sdr-basics#decimation`:** "the rounding noise" occurs twice in the paragraph. Put `([why](#sound/bits))` after the first one ("…and the rounding noise").
2. **Copy A reads +0.4 dBFS at 1,000 Hz** in `measure.py`, but `level` says that "every other level is negative". That is true for samples. One sentence in step 3: a heavily clipped wave is almost square, and the tone inside a square wave can be larger than its peak.
3. **`level`:** no earlier chapter uses `log10`, and the link to decibels leads far ahead. Add half a sentence: log10 asks which power of ten a number is.
4. **Project, step 4:** three commands are printed for six files. Say that C, D and E are played the same way, before copy A.
5. **Project, step 3:** say that D has no fault to name, so that "each copy has its fault" does not confuse.
6. **`rf-physics#decibels`:** its dBFS row says "SDR spectrum displays". "And sound files" would help readers sent there from `sound`. This is a change for the lead.
7. **`afplay -v`, `-t`, `afinfo` and `afconvert`:** run them on a Mac, or print them as not run.

## For the other briefs

- **`images.md`** still lists `clipping` as its own term, and its item 9 repeats the `machine` change. `images.review.md` already reports both.
- **`circuits.md`** asks whether clipping is at home in `sound`. This brief says yes, so the two agree.
