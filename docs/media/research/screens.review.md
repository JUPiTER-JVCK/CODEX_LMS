PASS

Second review of `screens.md`, md5 `57802b5043c2b18dc35b71909e1b30f6`, with `screens-checks.py`, md5 `87ac6b4cab672a725ab91b9b03e51f0f`, 28 December 2026. The checks file exits 0 (104.1 minutes, 5,992 of 6,000 words). All 18 findings of the first review are closed. Nothing new would make the chapter wrong, unsafe, unbuildable or outside the rules. Eight small points for the builder and three for the lead follow.

## The first 18 findings

| # | Finding | State |
| --- | --- | --- |
| 1 | `hdmi#panels` lost "liquid crystals" | closed: "in an LCD, liquid crystals pass or block the light of a backlight" |
| 2 | log could not show a tap; no way to load it | closed: a time column, a stated rule (300 ms) and a loader that runs |
| 3 | `probe.html` underspecified | closed: I built it from the text and it worked (below) |
| 4 | density lab, two right choices | closed: the right choice now carries the reason |
| 5 | wear lab, moving logo without a rule | closed: a tenth of the hours in each of 10 separate places |
| 6 | OLED lab before OLED | closed: the link is at the end of `oled` |
| 7 | `screens-ex-card` not answerable | closed: `led-walls` now says "usually an LCD with an LED backlight" |
| 8 | missing homes | closed: `opencv#image-resampling`, `machine#memory`, `dom#ref-perf` and `pr-game` are named |
| 9 | "one such machine" in the part opener | closed: the sentence now stands after "telling you." |
| 10 | `BLUEPRINT.md` counts, study path | closed: both are decided, with a reason |
| 11 | two last lines for `hardware#next` | closed in this brief; see "For the lead" |
| 12 | opening did not follow on | closed: "One part of the computer is left: the one you look at." |
| 13 | resistive lab, a choice that was no answer | closed: "82.5% and 16.5%", with the right message |
| 14 | pointer lab answered by its own section | closed: the lab is gone |
| 15 | held keys | closed: "Buttons ignore `event.repeat`", and the third finger has a rule |
| 16 | 720p at 50 Hz; ITU pages with titles only | closed: BT.1847 added, PDFs cited |
| 17 | unsupported claims | closed: VESA, "modules" and "saves work" are removed; "Apple tracks"; new LG address |
| 18 | flat word allowance, unused card, empty note | closed |

## What I checked again

**Study time: 105 is right.** I turned the drafts, analogies, headings, tables, run blocks and labs into real blocks and gave them, with the practice items, to `minutes()`: 104.9, shown as 105. The brief says 104.1, because it leaves out the headings and counts words slightly differently. Nothing is padded.

**The pointer lab.** Nothing refers to it any more, except the line that says why there is none. Capacitive sensing is still taught in `capacitive` and `touch-grid`, and touchscreens in those two, `resistive` and `touch-events`. They are practised in `lab-screens-resistive`, `lab-screens-grid`, `screens-ex-contacts`, `screens-ex-glove`, checkpoint questions 9 and 10, and project steps 4 and 5. All twelve coverage rows still have a section.

**`probe.html`, built from the specification and run in headless Chromium on Linux.** NOT RUN on a Mac or in Safari.
- Every part could be written from the text. The screen block, 121 time stamps, median (16.7 ms, 60 frames per second), header, `no event yet`, key row and the stop after 200 rows all worked.
- A mouse press logged pressure 0.5, width 1 and height 1, as `touch-events` says. Two injected touches logged two `pointerId` values with their own widths.
- It made no request except for itself and stored nothing. That page was my own, so test the real one again.
- I did not test the "tab was hidden" message.

**The CSV and `contacts()`.** The pairs come from `touch-log.csv`, not from the probe. The step's five lines turn it into `(code, number)` pairs, and `contacts()` takes them. The probe's CSV has other columns and is only read by eye. The brief does not claim otherwise.

**The project, from the supplied files in an empty folder.** `screen.py` prints the four lines shown. `read_log.py`, made as step 5 says, prints snapshots at 0, 90, 600, 800, 1000 and 1040 ms. By the stated rule the first gesture is a tap (90 ms, no movement). In the second, two fingers move apart and 42 lifts first. No step needs an external screen. `system_profiler` stays NOT RUN and is marked so.

**Sources.** Only 25 and 29 were given new pages, and 7 and 15 to 18 new addresses. Every other number still names the page it named before, and each `[SOURCE n]` fits its place. Opened now:

| Source | Claim | Result |
| --- | --- | --- |
| 7 | IPS, parallel to the glass | supported, address correct |
| 15, 16, 17, 18 | television formats | supported in the PDFs |
| 25 | page zoom changes `devicePixelRatio` | supported: "at document's current page zoom" |
| 29 | 720p at 50 Hz is BT.1847 | supported: "in the 50 Hz environment" |

The other sources were opened for the first review and were supported there. vesa.org was not tried again. openstax.org, ss64.com and ccrma.stanford.edu were not opened. Nothing was refused this time.

**`hdmi`.** The new paragraph keeps every claim of today's: backlight, liquid crystals, LED sets, MiniLED, self-lit pixel, black switched off, panel type against HDMI mode. Checkpoint question 1, its explanation, the lab, the goals and the summary all still fit. The new first sentence joins on to "A television picture crosses one HDMI … cable". No permanent ID and no locked box is touched.

**Neighbours.** No contradiction with `sound.md` or `circuits.md`, which have passed. `sound#sampling` explains the converter that `resistive` links to. `circuits` stays the home of the divider and the capacitor, and both briefs define capacitance as charge per volt. `machine` → `hardware` → `screens` → `hdmi` → `hw-embedded` has no false "next".

**IDs.** The seven labs, six exercises, checkpoint, project and seven widget names occur nowhere else in the book.

**Labs.** In all seven, exactly one choice is right and no setting shows the asked answer.

**Style guide.** Nothing in the brief needs a style that `docs/ui/STYLE.md` forbids. `tools/ui_style.py --check` passes today.

## For the builder

1. **Probe, release outside the pad.** With a mouse, a press that ends outside the pad logs no `pointerup`. My version showed this. Call `setPointerCapture` on `pointerdown`.
2. **Probe, numbers.** Round `pressure` to two decimals. Chromium logged `0.4000000059604645`.
3. **Probe, step 4.** Tell the reader to use the `pointerdown` row. The `pointerup` row shows pressure 0.
4. **Probe, `NOTE.txt`.** Say that the probe's CSV and `touch-log.csv` have different columns, so `read_log.py` is only for the log.
5. **Colours.** The pictures and labs need red, green, blue and grey patches. Use the tokens (`--bad`, `--ok`, `--accent`, `--an1` to `--an8`, `--mute`), also inside SVG written by JavaScript, which `ui_style.py` does not read. Label each patch R, G or B, so that colour is not the only sign.
6. **Wear lab.** Print the remaining light as a number beside each region. 99.5% and 100% look the same as greys.
7. **`real`.** The brief names only "your own resolution, scale and refresh rate". Take the paths from sources 23 and 24, and say that the refresh-rate menu is not on every Mac.
8. **Wave order.** `images`, `video` and `circuits` may not be in the branch yet. Leave out the links listed in section 2 under "Links to add later".

## For the lead

1. **`hardware.md` line 331 still says "Next: [TV and HDMI](#hdmi)".** Tell R9 to use the line in section 8, item 2.
2. **Until `hardware` is written,** the opening "One part of the computer is left" follows an empty chapter. It is true again once R9 lands.
3. **`BLUEPRINT.md`:** "make 6 chapters 7" holds only if `screens` is merged before `circuits`. Count when you merge.
