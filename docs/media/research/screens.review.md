FIX

Review of `screens.md` (md5 `9cdffc8c…`) and `screens-checks.py` (`fe8ddd67…`), 28 December 2026, against `hardware.md`, `circuits.md`, `images.md` and `sound.md` as they stood that morning (all still changing). The checks file exits 0 and every number I recomputed is right. Findings 1 to 7 must be fixed before Gate 1. Findings 8 to 18 are smaller. The brief has 5,996 of 6,000 words, so each addition needs a cut.

## Must fix

1. **Section 2, new paragraph for `hdmi#panels`: it drops the words "liquid crystals", which the `hdmi` checkpoint still uses.**
   - Quoted: "an LCD passes or blocks the light of a backlight".
   - Today's paragraph says "The liquid crystals pass or block that light." It is the only place in `hdmi` that says so before the practice. Checkpoint question 1 offers "From each liquid crystal" and explains "The liquid crystals pass or block the backlight."
   - Write: "in an LCD, liquid crystals pass or block the light of a backlight". Everything else a reader of `hdmi` needs survives: backlight, LED sets, MiniLED, self-lit pixel, black switched off, panel type against HDMI mode. `lab-hdmi-panel` needs nothing more.

2. **Section 6, step 5 and Pass: the log cannot show "a tap", and the reader has no way to load it.**
   - Quoted: "log read as a tap, then two fingers spreading".
   - `touch-log.csv` has no times. Finger 41 goes down and up without moving, which fits a tap and a long press equally well. Step 5 does not ask for the word either. Ask for "one finger, no movement; the log has no times, so tap or long press is unknown", or add a constructed time column.
   - `contacts(events)` takes a list of `(code, number)` pairs. The file holds lines of text. Neither the step nor `screen.py` turns one into the other. Give that line of code, or ask for it.

3. **Section 6, `probe.html`: not specified well enough to build.**
   - Quoted: "shows `screen.width` × `height`, `devicePixelRatio`, frames per second from `requestAnimationFrame`, and the last pointer event on a pad."
   - Missing: how the frame figure is made (how many frames, mean or median, start button or continuous, what a hidden tab shows); which fields of the event; what stands there before the first event; how the pad works by keyboard; the unit beside each number; that nothing is sent or stored.
   - The scale is wrong on a zoomed page. The CSSOM View draft computes `devicePixelRatio` "at document's current page zoom" (https://drafts.csswg.org/cssom-view/). Step 4 multiplies size by scale, so tell the reader to reset the zoom first (⌘0).
   - Step 4 does not say what to write down. Name the three figures for the report.

4. **Section 5, `lab-screens-density`: two choices give the right answer.**
   - Quoted: right, "The television."; wrong, "The television, because it is bigger".
   - The question is only "Which shows more pixels per degree?". Both name the television, and the one marked right gives no reason. Put a reason in the right choice, for example "The television: the greater distance outweighs its lower pixels per inch".

5. **Section 5, `lab-screens-wear`: the moving logo has no rule.**
   - Quoted: "picture (still logo, moving logo)".
   - The rule covers a still logo only. Nothing says how many places the moving logo visits, how its hours are shared out, or what the regions beside it do. The builder would have to invent the result. State it, for example "moves over 10 places, a tenth of the hours in each".

6. **Section 4, `lcd`: the reader is sent to the OLED lab before OLED is taught.**
   - Quoted: "Then try the [lab in the next chapter](#hdmi/panels)."
   - `lab-hdmi-panel` refuses to check until both panel cards have been opened, and it asks what an OLED pixel does when black. `oled` is the next section. Move the sentence to the end of `oled`.

7. **Section 7, `screens-ex-card`: this chapter never gives the answer.**
   - Quoted: "Most likely LCD with LED backlight", and in `led-walls`: "A shop's "LED television" is [something else](#hdmi/panels)."
   - "Something else" is all this chapter says, and the explanation is in the chapter after it. Write "is usually an LCD with an LED backlight ([more](#hdmi/panels))". That is within the two sentences rule 5 allows.

## Smaller

8. **Section 2: homes that are missing.**
   - `opencv#image-resampling` teaches how a picture is recalculated for other pixels (interpolation). `pixels` ("recalculated to fit, which can soften edges") and `tv-names` ("Scaling spreads a picture out") touch it.
   - `dom#reference` (card `cmd-requestanimationframe`) already says "usually 60 times a second (more on ProMotion displays)" and "not at all in background tabs". `refresh` and `probe.html` need that link.
   - `pr-game` already uses `touch-action: none`. `machine#memory` shows one transistor and one store of charge per cell, the same idea as the active matrix.
   - No concept called new has a full home today. `hdmi#timing` does not explain what a panel does between frames.

9. **Section 8, item 5: the new sentence breaks the next one.**
   - Quoted: "It then takes a screen apart, to see how it makes light and notices a finger."
   - The opener goes on: "Then it asks how one such machine pretends to be hundreds". "One such machine" would now be the screen. Change that to "how one such computer", or put the new sentence after it.

10. **Section 8, item 4 and one change not listed.**
    - The `found` row of `BLUEPRINT.md` also states 6 chapters and 4 hours. Both change.
    - `src/ws-0-paths.js:39` lists the "Systems and hardware" path. `hardware.md` and `circuits.md` each propose adding their chapter. Say whether `screens` joins it.

11. **Section 8, item 2: two briefs give different last lines for `hardware#next`.**
    - `hardware.md` drafts "Next: [TV and HDMI](#hdmi)…" and lists `#screens` only under "Links to add later". `hardware` is built after `screens`, so a builder who copies its draft would make "Next" false again. The line in this brief must win, and the lead has to tell R9.
    - With that done, no "next" or "last chapter" is false: `machine` → `hardware` → `screens` → `hdmi` → `hw-embedded`. `hdmi` and `hw-embedded` do not say "last chapter".

12. **Section 4, opening: it does not start from where the last chapter ended** (`STYLE.md`).
    - Quoted: "You press a glass rectangle and a button moves under your finger."
    - `hardware.md` ends with "One part has been left out on purpose, the one you look at." Half a sentence can pick that up.

13. **Section 5, `lab-screens-resistive`: one choice does not answer the question.**
    - Quoted: "Where is the press, from the 0 V edges?" with the choice "One step gives both".
    - Replace it with a position, for example "82.5% in X, 16.5% in Y" for a reader who divides by 3 V instead of 3.3 V.

14. **Section 5, `lab-screens-pointer`: the section already states the answer.**
    - `touch-events` says "`pressure` is 0.5 while pressed; with no contact size, width and height are 1. These are stand-ins." The right choice is "these are stand-ins". No reader needs the lab for it. Move that explanation below the lab, or ask about the two-finger sample instead.
    - "A number that never changes is not a reading" is too strong. Write "may not be a reading". This bears on open question 3.

15. **Section 5, "no animation: nothing flashes": true only if held keys are ignored.**
    - A held Enter key repeats the click on "Next row" in `lab-screens-matrix`, so the marked row could jump many times a second. Ask the builder to ignore `event.repeat`.
    - The rest is right: all labs are still, so reduced motion needs no second version, and the touch labs name mouse and keyboard controls. Say what `lab-screens-grid` does when a third finger is placed.

16. **Section 4, `tv-names`: 720p is defined in two places.**
    - Quoted: "720p | 1280 × 720 | progressive | ITU-R BT.1543".
    - BT.1543 is for "the 60 Hz environment". BT.1847 is the one for 50 Hz, which much of the world uses (https://www.itu.int/rec/R-REC-BT.1847). Add it.
    - Sources 15 to 18 link to pages that show only titles. The figures and "interlace" are in the PDF of each. Cite the PDFs.

17. **Sources and claims.**
    - [SOURCE 29] (VESA): cannot open. The site answered 403. "VESA measures the blur itself, not a quoted response time" stays unconfirmed by me. No lab or practice item needs it.
    - `led-walls`: "on modules mounted side by side" is on neither of the pages cited for LED walls (14, 41). Source 13 says "module-based", but of MicroLED.
    - `refresh`: "a lower rate for a still page saves work" has no source.
    - `oled`: "Makers track how much each pixel has worked" rests on Apple alone. Write "Apple tracks", or add a second maker.
    - [SOURCE 7] redirects to https://www.lg.com/uk/business/commercial-display/resources-guides/technology-solution/ips-technology/.

18. **Section 1 and section 6: loose ends.**
    - 950 of the 2,922 words (a third) are a flat allowance, 100 for each lab and 30 for each run block. Say what they hold, or state 110 minutes. The range is not at risk (see below).
    - Card B in `cards.txt` is used in no step, and `NOTE.txt` has no content.

## Checked and right

**Three numbers, recomputed my own way.** 27-inch 4K monitor, from the pixel pitch in millimetres: 67.28 pixels per degree at 60 cm, 134.55 at 120 cm. Density lab: 137.6 (television) against 71.0 (monitor). 16:10 on 3840 × 2160: 3,456 wide, 192 each side. Also right: 312 and 350 square inches; 6.2 pF; 20 px of smear; 75% and 15%; 9 crossings; wear 7.5% against 5%. The touch log, read with my own code: finger 41 alone, then 42 and 43 moving apart, 42 up first. An independent `fit` passes all four checks.

**Study time.** With `PACE` and `EACH`: 113.4, shown as 115. My own count of the drafts is 1,990 words (the brief says 1,972), plus 138 in the analogies, which the brief leaves out. With no allowance at all the result is 109.5, with all of it 114.2. The chapter is inside 90 to 200 and is not padded.

**Coverage.** All twelve rows have a section: Display device `screen-types`; OLED `oled`; LCD `lcd`; LED displays `led-walls`; AMOLED and Super AMOLED `pixel-matrix`; HDTV `tv-names`; Capacitive sensing `capacitive`; Touchscreens `resistive`, `touch-grid`, `touch-events`; Display resolution `pixels`; Aspect ratio `shapes`; Refresh rate `refresh`.

**Super AMOLED.** The source is the maker's own: Samsung's support page for India on samsung.com, "Last Update date: Nov 15. 2023". It says "it integrates touch-sensors and the actual screen in a single layer". Samsung Display's own press release (source 11) supports the date 2010 for touch inside the panel.

**Open question 2, the Mac with touch: verified at apple.com.** Apple Newsroom, 28 October 2026: "Apple unveils groundbreaking MacBook Pro with PROLED XDR Display and Touch for the first time on Mac", "tandem OLED", "the touch sensor is built directly into the display panel — not layered on top of it". If it is named, keep it apart from the Super AMOLED row. That name is Samsung's.

**`hdmi`.** No locked box and no permanent ID is touched. `hdmi` has no `danger`, `warn` or `gotcha` box. No new lab repeats `lab-hdmi-panel`.

**IDs.** `screens`, the eight `lab-screens-…`, the six `screens-ex-…`, `screens-check`, `screens-project` and the eight widget names occur nowhere else in the repository.

**Labs.** No control setting or result shows the asked answer in any of the eight. Exactly one choice is right in all but the density lab (finding 4).

**Project.** It works with no external screen, and every step can be done on a Mac with the supplied files. Pixels per inch and per degree show what they should. The frame figure is rightly called the browser's.

**Links.** Every book link I followed exists: `machine#switch`, `#gpu`; `css#units`, `#responsive`; `html#images`; `dom#events` (it does teach `pointerdown`); `hw-embedded#i2c`, `#voltage`; `rf-physics#polarisation`; `hdmi#panels`, `#timing`, `#control`. `sound#sampling` is in the current `sound.md` and does explain the converter.

## Sources, one by one

| Source | Claim | Result |
| --- | --- | --- |
| 1 | subpixels; LCD layers and voltage | supported |
| 2 | kinds of screen; colour filter; active and passive matrix | supported |
| 3, 4 | colour filter; transistor sets the OLED current | supported |
| 5, 6 | electrons and holes; twice as many green subpixels | supported |
| 7 | IPS, parallel to the glass, less colour change | supported, address moved |
| 8 | persistence goes after minutes; burn-in; per-pixel adjustment | supported, for Apple |
| 9 | blue, photon energy, tandem | supported (vendor) |
| 10, 11, 12 | Super AMOLED; touch in the panel 2010; resistive needs pressure | supported |
| 13, 14 | MicroLED, 146 inches, no backlight or filter; pitch | supported |
| 15, 16, 17, 18 | television formats | supported in the PDFs, not on the linked pages; 16 for 60 Hz only |
| 19, 20 | cinema 4K; 3440 × 1440 sold as 21:9 | supported |
| 21, 22, 23, 24 | CSS pixel; points; scaled sizes; ProMotion up to 120 Hz | supported |
| 25 | MacBook Pro, 28 October 2026 | supported |
| 26, 27, 28 | browser and refresh rate; rows hold; response time | supported |
| 29 | ClearMR | cannot open (403) |
| 30, 31 | resistive sheets, five-wire, calibration, divider | supported |
| 32, 33, 34 | capacitance, 20 and 100 pF, baseline, self and mutual, 9 by 12 | supported |
| 35, 36, 38 | slots and −1; 0.5 and 1 as defaults; touch over I²C | supported |
| 37 | three flashes | supported |
| 39, 40 | polariser; dimming and halo | supported |
| 41 | one red, one green, one blue LED per pixel | supported; nothing on modules |
| 42 | eye tracking and hold | supported |

No page contained instructions aimed at an agent. openstax.org was not opened. The VESA refusal was not worked around.
