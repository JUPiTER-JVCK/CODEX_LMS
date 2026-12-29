FIX

Chapter `screens` at 69cf517 plus `lead.patch`, compared with the approved brief. Built and tested in a copy (port 8963, since removed).
Two things to fix, both one line or two. Nothing is missing, unsafe or outside the rules.

## To fix (2)

1. **`screens-ex-fit`: the check accepts wrong answers.** The task says "Use whole pixels and round down". No test leaves an odd number of
   pixels over, so `(sw - w) / 2` passes, although `fit(1, 1, 1001, 1000)` then gives a bar of 0.5 pixels. Tried in the browser: "All checks passed."
   Rounding up, `(sw - w + 1) // 2`, passes too. So does treating every tall picture as "touches top and bottom"
   (`if pw <= ph or pw * sh <= sw * ph`), which gives a width of 1800 on a screen 1080 wide.
   **Change:** at the end of `check`, add
   ```
   assert fit(1, 1, 1003, 1000) == (1000, 1000, 1, 0), "half of 3 left-over pixels is 1 whole one"
   assert fit(3, 4, 1080, 2400) == (1080, 1440, 0, 480), "a tall picture on a taller screen"
   ```
   Run: the given solution passes, and all of these variants fail, `round()` included.
2. **`tv-names`: "Television names a picture by its lines."** Not in the brief, and wrong for half of the table below it: 4K and 8K come from the
   3840 and 7680 pixels *across*. A beginner would take 4K for 4,000 lines, in the section that is to teach reading these names.
   Old: `Television names a picture by its lines. High-definition television (HDTV) means the formats with 720 and 1080 lines.`
   New: `Names such as 720p and 1080i count the lines, from top to bottom. 4K and 8K round the pixels across instead. High-definition television (HDTV) means the formats with 720 and 1080 lines.`

## Smaller things (not blocking)

1. **`tv-names`**, stronger than the brief. Old: `so source pixels cannot land on whole ones and must be blended.`
   New: `so source pixels cannot land on whole ones and are usually blended.`
2. **`lcd`**, stronger than the brief ("can escape"). Old: `and some of its light escapes there.` New: `and some of its light can escape there.`
3. **`oled`**: Apple's page is about the iPhone. Old: `Apple tracks how much each pixel has been used and adjusts its brightness.`
   New: `An iPhone tracks how much each pixel has been used and adjusts its brightness.`
4. **`tv-names` table: SD and UHD are never written out**, though UHD is in the goals and in an exercise.
   Old: `'SD'` and `'UHD, “4K”'`. New: `'SD (standard definition)'` and `'UHD (ultra-high definition), “4K”'`.
5. **Project, Collect.** Old: `2.54 cm are an inch.` New: `one inch is 2.54 cm.`
6. **Sources.** The list does not name where these come from: 720p (BT.1543, BT.1847), "21:9", pixel pitch, blue and tandem OLED, response time.
   They are sources 14, 16, 20, 9, 28 and 29 of the brief. One added line would do.

## For the lead

`lead.patch` holds the four files of the brief's section 8, items 1, 2, 3 and 5. Not in it:
- **`BLUEPRINT.md`** (item 4): changed only in the builder's checkout (6 chapters to 7, `screens` after `hardware`). The hours were left at 4,
  though the brief asks to recompute them, and the sentence "The media plan adds `sound`" above the table does not name `screens` yet.
- **Welcome map:** `tools/consistency.py` fails M11 and M16 until `tools/add_v3_updates.py` has run.
- **By the plan, for every new chapter:** `ITEMS` in `test/navviz.py` (1555, the page now says 1568), the count in `CodexCoreTests.swift` (203, now 204), and `screens` in `ci.yml`.

## Language: the worst five

1. `lcd`: "It works like the slats of a blind in front of a lamp, with a tinted film on each pane." "It" is the colour filter here, but the slats are the liquid crystal.
   Better: "Think of a blind in front of a lamp: the liquid crystal is the slats, and the colour filter is a tinted film on each pane."
2. `lcd`: "Its molecules turn when a voltage is applied, and they turn the direction of the light on its way through." Two different turnings.
   Better: "A voltage makes its molecules turn. The way they lie decides how far they twist the light's direction as it passes."
3. `resistive`: "The controller puts a voltage across one sheet" comes three sections before a touch controller is explained.
   Better: "A small chip, the touch controller, puts a voltage across one sheet".
4. `touch-grid`: "so the coupling between the two lines **falls**." "Coupling" is new here, and checkpoint question 9 asks for it.
   Better: "so less of it arrives. The **coupling**, how strongly one line passes its signal to the other, **falls**."
5. `screen-types`: "To sort them, ask where the light comes from: from a torch, from a lamp behind a blind, or from the room, as on a printed page." A display is not lit by a torch.
   Better: "To sort them, ask where the light comes from. A screen can shine like a torch, hold back a lamp like a blind, or be lit by the room like a printed page."

No American spelling found. "Scan" has two meanings and gets its warning.

## What was checked

| # | Result |
| --- | --- |
| 1 Brief | All 15 sections, 7 labs, 6 exercises, 10 questions, project steps and 9 terms are there with the meaning kept; the review's builder points are carried out. Added and all right: frame rate, electrode, bus, picofarad and scan explained; third and fourth exercise tests |
| Departures | All fine. 120 minutes: the formula gives 119.8. Text pictures: the correction in the plan asks for them, and the four without one have a lab that draws it. Sliders plus click: both work. "1 to 10 pF" is what the brief's source 32 says ("adds between 1pF to 10pF"). Answers in "Compare": closed until opened |
| 2 `hdmi` | The paragraph and the opening are word for word those of the brief. No box in the diff. No lab, exercise, project or widget name of this chapter occurs elsewhere |
| 3 Numbers | Recomputed and right: pixel counts, 163.2 and 80.1 per inch, 67 and 135 per degree, areas, bars, wear, 6,400 units, refresh and smear, 2.4 m, voltages, 6.2 and 3.1 pF, 25% and 5%, 21 and 108. Read again at the source: Apple's refresh rate, resolution and OLED pages, TI's capacitive guide. The other sources were not opened again |
| 4 Output | The 5 `run` blocks match (`test/blocks.py`), and so does the `screen.py` output. `system_profiler` is marked as not run, and the Settings paths as taken from Apple's help |
| 5 Labs | Every combination of the menus read, and the slider ends: each control changes the evidence (in the fit lab the mode does nothing when both shapes are equal, and it says so). One right choice each, feedback fits, no setting shows an asked answer. Keys work, a held key counts once, nothing moves by itself, stripes are labelled R, G, B |
| Probe | Chromium, from the download: mouse, two injected touches and a key logged as described, a release outside the pad too; no request but the page itself, nothing stored. NOT RUN: Safari, a real touchscreen, the "tab was hidden" message |
| 6 Exercises | Both solutions pass. `contacts`: 8 of 8 wrong variants rejected. `fit`: 7 clearly wrong ones rejected, those in "To fix" accepted |
| 7 Project | Done from an empty folder with the downloads: six snapshots at 0, 90, 600, 800, 1000 and 1040 ms; half the distance halves the pixels per degree. Mac command NOT RUN |
| 9 Links, looks | Each inner link opens the section its text names; outer links were not all opened. 1440 and 390 px, light and dark: no overlap, the page does not scroll sideways; wide text pictures scroll in their own box |

Also run: `test/screens.py`, `test/links.py`, `test/artviz.py`, `test/blocks.py hdmi`, `npm test`, `ui_style --check`, `restructure.py check --phase 4`: no problems.
