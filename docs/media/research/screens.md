# Research brief: Screens and Touch

Sources read **28 December 2026** (UTC). **[TESTED]** means run by `screens-checks.py` on Linux. No Mac, panel or touch hardware was used.

## 1. Identity

- **ID:** `screens`. **Title:** Screens and Touch.
- **Part:** `found`. `file='0351-screens.gm'`, `after='hardware'`, so directly before `hdmi`.
- **Level:** core. **Needs:** `computers`, `machine`, `py-flow`.
- **Estimated time:** **105 minutes** by the formula of Task 1.4 in `tools/restructure.py`. Project: 60 minutes, not counted.

2,058 words / 200 = 10.3; 14 run-block code lines / 6 = 2.3; 5 run blocks = 2.5; 7 labs = 35; 2 Python exercises = 24; 4 thinking exercises = 20; 10 questions = 10; `art` pictures = 0. **104.1**, shown in fives as **105**.

Words are section 4's drafts and analogies, with no allowance. Pictures must be `art` widgets.

Per section, words/code lines/run blocks/labs: `opening` 52/0/0/0; `pixels` 185/3/1/1; `shapes` 99/4/1/1; `tv-names` 169/0/0/0; `screen-types` 80/0/0/0; `lcd` 188/0/0/0; `oled` 212/0/0/1; `pixel-matrix` 169/2/1/1; `led-walls` 92/0/0/0; `refresh` 187/2/1/1; `resistive` 147/0/0/1; `capacitive` 148/3/1/0; `touch-grid` 135/0/0/1; `touch-events` 148/0/0/0; `mistakes` 47/0/0/0. **Sum** 2058/14/5/7.

## 2. Already in the book

Link, do not repeat:

- `hdmi#panels`, `lab-hdmi-panel`: backlight against self-lit pixels, "LED TV", MiniLED.
- `hdmi#timing`, `#chroma`, `#edid`, `#control`: cable, HDR, EDID, variable refresh.
- `formats#numbers` (pixel values); `opencv#image-resampling`; `machine#switch`, `#memory`, `#gpu`; `dom#ref-perf` (`requestAnimationFrame`); `sound#sampling` (analogue-to-digital converter, built first).
- Later: `hw-embedded#voltage`, `#i2c`; `html#document`, `#images`, `css#units`, `#responsive` (viewport, `devicePixelRatio`, CSS pixel, `pointer: coarse`).
- `dom#events`, `devtools` device mode, `pr-game` (`touch-action`): pointer events and touch in a page. `screens` adds only what a finger adds.
- `rf-physics#polarisation`; planned `circuits#divider` and `#capacitor`, homes of those two.

### The line between `screens` and `hdmi`

`screens` is the home of **how each panel works**; `hdmi` keeps the lab, the "LED TV" name, MiniLED, HDR, timing and EDID. R7 replaces the paragraph of `hdmi#panels` with this:

> [Screens and Touch](#screens/lcd) opened up both panels. In short, in an LCD, liquid crystals pass or block the light of a backlight, and an OLED pixel makes its own light and can be switched off for black. Most televisions sold as LED are LCD sets with an LED backlight. MiniLED is a denser LED backlight. The panel is still an LCD. The panel type decides how the picture is lit. It does not decide which HDMI mode the cable can carry.

**Locked warning boxes touched: none** (neither chapter has one).

### Left to neighbours

`images`: gamut, white point, gamma, sensors. `video`: frame rate, motion, interlaced signals. `circuits`: the capacitor. `hardware`: USB, plug and play.

**Links to add later:** `images` (from `pixels`; it may be built at the same time), `video` (`tv-names`, `refresh`), `circuits#divider` (`resistive`), `circuits#capacitor` (`capacitive`).

## 3. After this chapter the reader can

- Work out pixel density and pixels per degree.
- Reduce a resolution to an aspect ratio and size the bars.
- Read 720p, 1080i, 1080p, 4K and UHD.
- Name the layers of an LCD and an OLED pixel, and say what wears an OLED unevenly.
- Say what "active matrix" and "Super AMOLED" mean.
- Say what a refresh rate changes.
- Say how two kinds of touchscreen find a finger, and read a multi-touch log.

## 4. Sections

### Opening (no heading)

One part of the computer is left: the one you look at. On a phone you press its glass and a button moves under your finger. Two machines are stacked there: one puts light into millions of dots, the other notices where you are. This chapter takes them apart in that order.

**Picture:** finger, glass, electrodes, pixels, pulled apart.

### `pixels`: Pixels, resolution and density

A pixel is the smallest spot of a picture that the display sets on its own. In a typical colour panel it is split into red, green and blue subpixels. Resolution is the count across and down: 3840 × 2160 is 8,294,400 pixels, four times 1920 × 1080. The panel's own count, fixed in the glass, is its native resolution; a picture of another size is [recalculated](#opencv/image-resampling) to fit, which can soften edges. The [graphics processor](#machine/gpu) does the computing.

Density is pixels per inch: the diagonal in pixels over the diagonal in inches. Your eye works in angles, though. Pixels per degree counts the pixels in one degree of your view, and grows as you step back.

Dense screens would make text tiny, so systems draw in units that are not panel pixels. On a Mac they are points; at a scale of 2, one point covers 2 × 2 pixels. Other scaled sizes give more or less room without changing the panel. The web has the [CSS pixel](#css/units), defined by the angle of 1/96 inch at arm's length.

```python run:ppi
from math import hypot
for name, w, h, inches in [("27-inch monitor", 3840, 2160, 27), ("55-inch television", 3840, 2160, 55)]:
    print(name, round(hypot(w, h) / inches, 1))
```
```text out:ppi
27-inch monitor 163.2
55-inch television 80.1
```

**Analogy:** floor tiles seen from further off lose their joints.
**Picture:** three stripes; two viewing distances.
**Claims:** [SOURCE 1, 21, 22, 23]; that monitor gives 67.3 pixels per degree at 60 cm and 134.6 at 120 cm [TESTED].
**Lab:** `lab-screens-density`.

### `shapes`: Aspect ratio, the shape of the picture

Aspect ratio is width to height, reduced. 1920 by 1080 is 16:9; older television is 4:3. "21:9" on a monitor box is a rounded name. At the same diagonal, 4:3 has more area than 16:9: at 27 inches, about 350 square inches against 312.

A picture of one shape on a screen of another has three choices. Fit keeps the shape and leaves bars, at the sides (pillarbox) or above and below (letterbox). Fill keeps the shape and cuts edges off. Stretch changes the shape.

```python run:shape
from math import gcd
for w, h in [(1920, 1080), (2560, 1080), (3440, 1440)]:
    g = gcd(w, h)
    print(f"{w // g}:{h // g}", round(w / h, 3))
```
```text out:shape
16:9 1.778
64:27 2.37
43:18 2.389
```

**Analogy:** a print in the wrong frame: show the mount, trim it, or distort it.
**Picture:** 4:3 fitted, filled, stretched.
**Claims:** television shapes [SOURCE 15]; a 3440 × 1440 product sold as 21:9 [SOURCE 20]; arithmetic [TESTED].
**Lab:** `lab-screens-fit`.

### `tv-names`: From HD to 8K

| Label | Pixels | Scan | Defined in |
| --- | --- | --- | --- |
| SD | 720 samples a line | interlaced | ITU-R BT.601 |
| 720p | 1280 × 720 | progressive | ITU-R BT.1543 (60 Hz), BT.1847 (50 Hz) |
| 1080i | 1920 × 1080 | interlaced | ITU-R BT.709 |
| 1080p | 1920 × 1080 | progressive | ITU-R BT.709 |
| UHD, "4K" | 3840 × 2160 | progressive | ITU-R BT.2020 |
| 8K UHD | 7680 × 4320 | progressive | ITU-R BT.2020 |
| Cinema 4K | 4096 × 2160 | progressive | DCI specification |

High-definition television (HDTV) means the 720 and 1080 line formats. p means progressive: every line in every picture. In 1080i, each 1920 × 1080 picture is carried as two half-pictures, each holding every other line, one after the other. A panel shows its own pixel count whatever arrives. On a 3840 × 2160 set, one 1920 × 1080 pixel covers 2 × 2 panel pixels. From 720 to 1080 lines is a factor of 1.5, so source pixels cannot land on whole ones. Scaling spreads a picture out; it cannot put back detail that was never sent. Whether a cable can carry a format is [another matter](#hdmi/timing).

**Analogy:** paper sizes name the sheet, not what is printed.
**Picture:** nested rectangles to scale.
**Claims:** rows [SOURCE 15, 16, 17, 18, 19, 29]; 1080i [SOURCE 17]; factors [TESTED].

### `screen-types`: Kinds of screen

A display device turns a signal into something you can see. Ask where the light comes from.

| Type | Light | Examples |
| --- | --- | --- |
| Emissive | made at the pixel | OLED, LED wall, cathode-ray tube, plasma |
| Transmissive | a lamp behind, passed or held back | most laptop and television LCDs |
| Reflective | the room | calculator LCD, electronic paper |

In electronic paper, coloured charged particles move in a liquid. A projector throws its picture onto a separate surface.

**Analogy:** a torch, a blind before a lamp, a printed page.
**Picture:** three side views.
**Claims:** [SOURCE 2].

### `lcd`: Inside an LCD, a shutter in front of a lamp

At the back is the **backlight**, today usually LEDs. A **polariser** is a film that passes only light of one orientation ([radio waves](#rf-physics/polarisation) have one too). Two sheets of glass then hold a thin layer of **liquid crystal**, whose molecules turn when a voltage is applied, turning the light's polarisation as it passes. A second polariser in front lets through more or less of it. So the voltage on a subpixel sets a brightness, not just on or off.

The liquid crystal makes no light and no colour. A **colour filter**, a red, green or blue patch over each subpixel, takes its share of the white backlight. A thin-film transistor (TFT) at each subpixel is the [switch](#machine/switch) that applies the voltage. TN, VA and IPS name ways of arranging the molecules. In IPS they turn parallel to the glass, to reduce colour change seen from the side.

The lamp is on behind dark areas too, and some light can escape there. **Local dimming** turns the lamp down in zones, which can leave a halo around bright shapes.

**Analogy:** blind slats before a lamp, with tinted film on each pane.
**Picture:** the stack; subpixels open, half, shut.
**Claims:** [SOURCE 1, 2, 3, 7, 39, 40].

### `oled`: Inside an OLED, pixels that make light

OLED means organic light-emitting diode. Thin layers of carbon-based material lie between two electrodes. Electrons enter from one side and holes (places an electron is missing) from the other; where they meet, light comes out. A transistor sets the current, and so the light. With no backlight, the panel can be thin and can bend.

Subpixels need not be stripes. Samsung's "Diamond Pixel" layout has twice as many green dots as red or blue, because eyes see green best. So two screens of one resolution can differ in subpixels.

An emitter wears with use. If all worked equally you would only lose a little brightness. A channel logo or a status bar stays put, though, and its shape then shows on an even background: **burn-in**. Apple separates it from **image persistence**, a faint leftover that goes after a few minutes of normal use. Blue is the hardest colour to make long-lived, because its photons carry more energy. Apple tracks how much each pixel has worked and adjusts for it; you help by not leaving a bright still image up for long. **Tandem** OLED stacks two emitting layers, which helps efficiency and life. Now try the [LCD and OLED lab in the next chapter](#hdmi/panels).

**Analogy:** a stair carpet: a path down the middle shows.
**Picture:** the layers; a logo ghost.
**Claims:** [SOURCE 4, 5, 6, 8, 9].
**Lab:** `lab-screens-wear`.

### `pixel-matrix`: Active and passive, how a pixel is told what to do

Two million pixels cannot have two million wires to the edge. A panel has rows and columns: select one row, set all the columns, move on.

In a **passive matrix** a pixel is driven only while its row is selected. With 100 rows it has a hundredth of the time, so an ideal OLED must shine about 100 times as hard to look as bright on average. That suits small, simple screens. In an **active matrix** each pixel has its own transistor, which takes the value during the row's turn and keeps it until the next, much as a [memory cell](#machine/memory) keeps a charge. LCDs are made both ways too.

| Name | What it is |
| --- | --- |
| PMOLED | OLED in a passive matrix |
| AMOLED | OLED in an active matrix |
| Super AMOLED | Samsung's name for AMOLED with touch sensors built into the display |

```python run:duty
for rows in (8, 100, 1080):
    print(rows, "rows need", rows * 100, "during each turn")
```
```text out:duty
8 rows need 800 during each turn
100 rows need 10000 during each turn
1080 rows need 108000 during each turn
```

The model is ideal: an average of 100 units, one row at a time, no losses.

**Analogy:** one hose watering pots in turn, with or without a tank on each pot.
**Picture:** two grids, one with stores.
**Claims:** [SOURCE 2, 27]; Super AMOLED "integrates touch-sensors and the actual screen in a single layer" [SOURCE 10]; on-cell touch dates from 2010 [SOURCE 11]. Print none of Samsung's percentages.
**Lab:** `lab-screens-matrix`.

### `led-walls`: LED walls and MicroLED

A stadium's giant screen has no liquid crystal. It is ordinary light-emitting diodes, such as one red, one green and one blue for each pixel. **Pixel pitch** is the distance between pixel centres: 1920 pixels at 1.25 mm make a wall 2.4 m wide, and the finer the pitch, the closer you can stand. **MicroLED** shrinks the diodes to micrometres, with no backlight or colour filter; Samsung showed a 146-inch modular one in 2018. A shop's "LED television" is usually an LCD with an LED backlight ([more](#hdmi/panels)).

**Analogy:** a mosaic of small lamps.
**Picture:** lamps in a grid, pitch marked.
**Claims:** LEDs per pixel [SOURCE 41]; pitch [SOURCE 14]; MicroLED [SOURCE 13]; 2.4 m [TESTED].

### `refresh`: Refresh rate, what the panel does between frames

Refresh rate is how many times a second the panel is updated, in hertz: every 16.67 ms at 60 Hz, every 8.33 ms at 120 Hz. The panel does not wait in the dark. It works down the rows, and each active-matrix LCD pixel **holds** its value until its row comes round again. Liquid crystal needs time to move, so it may still be changing while held. That is **response time**, not refresh rate.

Holding suits a spreadsheet better than movement. Your eye follows a moving object smoothly, but the screen shows it standing still for one refresh, so it smears. In the simplest model the smear is speed times hold time. That is why 120 Hz looks clearer when the content also changes 120 times a second.

A panel can change its rate. Apple's ProMotion adapts up to 120 Hz, or you pick a fixed rate in Displays settings. Browsers [draw in step with it](#dom/ref-perf). [Variable refresh](#hdmi/control) is the same idea over HDMI.

```python run:hold
for hz in (60, 120):
    print(hz, "Hz:", round(1000 / hz, 2), "ms,", round(960 / hz, 1), "px")
```
```text out:hold
60 Hz: 16.67 ms, 16.0 px
120 Hz: 8.33 ms, 8.0 px
```

The last column is the model's smear at 960 pixels a second.

**Analogy:** a flip-book page that stays put while your finger slides on.
**Picture:** slope against stairs.
**Claims:** [SOURCE 24, 26, 27, 28, 42]; smear model [TESTED arithmetic].
**Lab:** `lab-screens-hold`.

### `resistive`: Resistive touch, two sheets that meet

A resistive touchscreen is two transparent conducting sheets, a flexible one over a rigid one, held apart by tiny spacers. A press makes them touch. The controller puts a voltage across one sheet, so that it rises evenly from edge to edge; the other sheet picks up the voltage at the contact. With 3.3 V across, 1.65 V means half way. This is a **voltage divider**. Then the sheets swap roles for the other direction.

The reading is a number from an [analogue-to-digital converter](#sound/sampling), so the system must be **calibrated**: touch known targets and map raw numbers to pixels. Pressure does the work, so a nail, a glove or a plastic stylus will do. The top sheet flexes and wears. Five-wire panels drive only the bottom sheet, so wear on the top matters less than on four-wire ones.

**Analogy:** a ruler that reads its own length in volts.
**Picture:** side view with spacers.
**Claims:** [SOURCE 12, 30, 31].
**Lab:** `lab-screens-resistive`.

### `capacitive`: Capacitive sensing, a finger in the circuit

Two conductors with an insulator between them can store charge; how much per volt is the **capacitance**. It grows with facing area and depends on the insulator, and falls as the gap widens. A finger near an electrode behind glass acts as a second conductor, so capacitance changes with nothing pressed.

The change is around a picofarad or a few, on top of wiring capacitance perhaps a hundred times larger. So the controller keeps a **baseline**, the no-touch reading, and reports a touch when a reading leaves it by more than a threshold. With 20 pF already there, a 5 pF touch is a 25% change; with 100 pF, 5%. Thicker glass, or a glove, widens the gap and weakens the signal.

```python run:cap
for gap_mm in (1, 2):
    c = 7 * 8.854e-12 * 1e-4 / (gap_mm / 1000)
    print(gap_mm, "mm:", round(c * 1e12, 1), "pF")
```
```text out:cap
1 mm: 6.2 pF
2 mm: 3.1 pF
```

The 7, the 1 cm² and the gaps are teaching values. A fingertip is not a flat plate.

**Analogy:** a scale zeroed with the bowl on it.
**Picture:** finger over glass; a signal trace.
**Claims:** [SOURCE 32, 33].

### `touch-grid`: From one electrode to a grid

A **projected capacitive** screen lays transparent rows and columns at right angles, insulated from each other, and can measure them two ways.

**Self capacitance** measures each line against ground; a finger raises it. Nine rows and twelve columns take 21 measurements. Two fingers on rows 2 and 5 and columns 3 and 7 give two rows and two columns, which cross in four places; two are real, two are **ghosts**.

**Mutual capacitance** drives one row and listens on one column. A finger at the crossing diverts signal, so the coupling **falls**. Each crossing is measured, 108 in all, and two fingers are two clear points. A controller can do a quick self scan, then mutual measurements where something happened.

**Analogy:** hearing a cough in row 2 and one in column 3, against asking seat by seat.
**Picture:** two fingers, four crossings, two struck out.
**Claims:** [SOURCE 32, 33, 34]; counts [TESTED].
**Lab:** `lab-screens-grid`.

### `touch-events`: What the software receives

A **touch controller** beside the panel does the scanning and sends positions, not capacitances, over a bus such as [I²C](#hw-embedded/i2c) or USB. Each finger needs an identity. Linux uses **slots**: each holds one contact's tracking number and position; only changes are sent; number −1 means the finger has gone; a sync mark ends a snapshot.

In a web page the finger arrives as the **pointer events** that [the DOM chapter](#dom/events) handles for a mouse. A finger adds several pointers at once, each with its own `pointerId`, a contact width and height, and `pointerType` `touch`. With no pressure sensing, `pressure` is 0.5 while pressed; with no contact size, width and height are 1. These are stand-ins. The browser may take a finger over to scroll and send `pointercancel`; CSS `touch-action` says which gestures the page keeps.

**Analogy:** a cloakroom ticket stays with the coat as it moves along the rail.
**Picture:** snapshots, two slots, numbers appearing and going.
**Claims:** [SOURCE 35, 36, 38].

### `mistakes`: Common mistakes

- Comparing screens by inches or resolution without distance.
- Taking an "LED television" for a video wall.
- Reading "Super AMOLED" as a new way of making light.
- Treating refresh rate, response time and frame rate as one number.
- Expecting a capacitive screen to respond to anything that presses.

**Then:** `practice`, `real` (your own resolution, scale and refresh rate) and `glossary-and-next-steps`, ending "Next: [TV and HDMI](#hdmi), which asks how the picture reaches the panel."

**In short:** Pixels per degree decides how fine a screen looks. An LCD filters a backlight; an OLED makes light and wears where it works hardest. Active matrix gives each pixel a switch. A resistive screen reads a voltage; a capacitive one notices a change.

## 5. Labs

All run offline, with native controls and no animation: nothing flashes [SOURCE 37], so reduced motion needs no second version. Buttons ignore `event.repeat`. Each says "simplified model, not a measured panel".

No pointer lab: `probe.html` records the same events, which `dom#events` teaches.

### `lab-screens-density` (widget `scrdensity`)
- **Evidence:** pixel count, pixels per inch, pitch, pixels per degree.
- **Controls:** resolution (1920 × 1080, 3840 × 2160); diagonal (13, 27 inches); distance (30, 60, 120 cm).
- **Question:** A 55-inch 4K television is watched from 250 cm, a 32-inch 4K monitor from 75 cm. Which shows more pixels per degree?
- **Right:** "The television: its greater distance outweighs its fewer pixels per inch."
- **Wrong:** "The monitor": "It has more pixels per inch. Change only the distance and watch which line moves." / "The same, both are 4K": "Same count, but not the same angle for each pixel." / "The television, because it is bigger": "At one distance a bigger diagonal gives fewer pixels per degree."

### `lab-screens-fit` (`scrfit`)
- **Evidence:** drawing; picture size, bar size, pixels cut.
- **Controls:** screen (1920 × 1080, 2560 × 1080); picture (4:3, 16:9, 64:27); mode (fit, fill, stretch).
- **Question:** A 16:10 picture is fitted on 3840 × 2160. How wide is each side bar?
- **Right:** 192 pixels.
- **Wrong:** 96: "That is for a screen half as wide." / 384: "That is both bars together." / 480: "That is a 4:3 picture."

### `lab-screens-wear` (`scrwear`)
- **Evidence:** grey test screen showing each region's remaining light; black costs nothing. Lab's rule, not a real lifetime: an hour at full level costs 0.01% of light, at half level half that. The moving logo spends a tenth of the hours in each of 10 separate places. Other regions keep 100%.
- **Controls:** picture (still logo, moving logo); hours (500, 1000, 2000); logo level (50%, 100%).
- **Question:** Panel A shows a still logo for 1,500 hours at 50%, panel B for 500 hours at 100%. Which has the stronger ghost under this rule?
- **Right:** A.
- **Wrong:** "B, it was brighter": "Multiply level by hours." / "The same": "500 hours at 100% equals 1,000 at 50%. A ran longer." / "Neither, half level does not wear": "Set 50% and read the logo region."

### `lab-screens-matrix` (`scrmatrix`)
- **Evidence:** still grid with the selected row marked, what each row is doing, and light needed during a turn.
- **Controls:** passive or active; rows (4, 8, 16); "Next row".
- **Question:** An ideal passive panel has 64 rows and must average 100 units. What must a lit pixel give during its turn?
- **Right:** 6,400.
- **Wrong:** 100: "That is the active answer." / 164: "Rows share time, so the factor multiplies." / 1.6: "Less time on needs more light."

### `lab-screens-hold` (`scrhold`)
- **Evidence:** still strip of positions at successive refreshes, hold time, smear width.
- **Controls:** refresh (60, 120, 240 Hz); speed (480, 960, 1920 px/s).
- **Question:** How wide is the model's smear at 90 Hz and 1,800 px/s?
- **Right:** 20 px.
- **Wrong:** 11.1: "That is the hold time in milliseconds." / 30: "That is 60 Hz." / 90: "Smear is how far the object should have moved in one refresh."

### `lab-screens-resistive` (`scrresist`)
- **Evidence:** two sheets, a press point and only the two voltages (3.3 V supply).
- **Controls:** press position (click, touch or arrows, 10% steps); drive X or Y; pressed or lifted.
- **Question:** X reads 2.475 V and Y reads 0.495 V. Where is the press, from the 0 V edges?
- **Right:** 75% in X, 15% in Y.
- **Wrong:** "15% and 75%": "The readings are swapped. Watch which moves as you press along X." / "25% and 85%": "That measures from the powered edges." / "82.5% and 16.5%": "That divides by 3 V. The supply is 3.3 V."

### `lab-screens-grid` (`scrgrid`)
- **Evidence:** self mode: changed rows, columns and candidate crossings; mutual mode: crossings whose coupling fell.
- **Controls:** 6 × 8 grid of buttons (click, touch, or arrows and Space), at most two fingers (pressing a held crossing lifts it; a third press only says "two fingers at most"); mode; clear.
- **Question:** Three fingers rest in three different rows and columns. How many crossings can a self scan not rule out?
- **Right:** 9.
- **Wrong:** 3: "The scan reports rows and columns, not pairs." / 6: "That counts changed lines. Candidates are rows times columns." / 48: "Unchanged lines are ruled out."

## 6. Project

`screens-project`, **What screen is in front of you?** core, 60 minutes; a built-in screen will do. Files in `labs/screens/`: `screen.py`, `probe.html`, `touch-log.csv`, `card.txt`, `NOTE.txt`.

1. **Question:** how fine is this screen from where you sit, and what did each tool tell you?
2. **Collect:** `system_profiler SPDisplaysDataType` (**NOT RUN**; print no sample output, promise no field names); diagonal and native pixels from the maker's specification; your eye distance. Offline, use a tape and, without a native count, `card.txt`.
3. **Compute** with `screen.py`.
4. **Probe:** reset the page zoom (⌘0), which changes the scale [SOURCE 25]. In `probe.html` press "Measure frames"; report CSS size, scale and frames per second. Click the pad; note pressure, width and height. (On a Mac: **NOT RUN**.) CSS size times scale need not equal the native count; the frame figure is the browser's, not the panel's rate.
5. **Read the log:** save your `contacts` function, then these lines, as `read_log.py`, and run it.
6. **Report** each figure with its source (measured, maker's claim, computed, supplied) and what was not tested.

```python step:read-log
rows = [line.split(",") for line in open("touch-log.csv").read().split()[1:]]
events = [(code, int(value)) for _, code, value in rows]
times = [int(t) for t, code, _ in rows if code == "SYN"]
for t, frame in zip(times, contacts(events)):
    print(t, frame)
```

It prints six snapshots at 0, 90, 600, 800, 1000 and 1040 ms [TESTED].

A gesture runs from the first finger down until all are up. The project's rule: a **tap** is one finger that does not move and lifts within 300 ms. For each: how many fingers, a tap or not, apart or together, which lifted first?

**Pass:** correct density and pixels per degree for the stated inputs; native and reported sizes kept apart; the log read as a tap (90 ms), then two fingers spreading, number 42 lifting first; limits stated. **Fail:** invented output or a supplied figure called measured.

```python file:screen.py
import sys
from math import gcd, hypot, radians, tan

def describe(w, h, inches, cm):
    g = gcd(w, h)
    ppi = hypot(w, h) / inches
    per_degree = 2 * (cm / 2.54) * tan(radians(0.5)) * ppi
    print("pixels:", w * h)
    print("shape:", f"{w // g}:{h // g}")
    print("pixels per inch:", round(ppi, 1))
    print("pixels per degree:", round(per_degree, 1), "at", cm, "cm")

if __name__ == "__main__":
    w, h = int(sys.argv[1]), int(sys.argv[2])
    describe(w, h, float(sys.argv[3]), float(sys.argv[4]))
```

`python3 screen.py 2560 1600 13.3 50` printed on Linux [TESTED]:

```text out:screen
pixels: 4096000
shape: 8:5
pixels per inch: 227.0
pixels per degree: 78.0 at 50.0 cm
```

`probe.html` (**to be written; NOT RUN**): one offline page that sends and stores nothing.

- **Screen:** `screen.width` × `screen.height` (CSS px), `devicePixelRatio` (device px per CSS px) and their products (device px), read at the button press.
- **Frames:** "Measure frames" takes 121 `requestAnimationFrame` time stamps and shows the median of the 120 gaps (ms, one decimal) and 1000 ÷ that median (frames per second, whole). If the tab is hidden during the run: "tab was hidden: measure again". Nothing animates.
- **Pad:** focusable, `touch-action: none`. Beside it a read-only text box of CSV with the header `time_ms,type,pointerType,pointerId,x,y,pressure,width,height`, and `no event yet` until the first row.
- **Fields:** `time_ms` is `event.timeStamp`, rounded (ms since the page opened); `x`, `y` are `offsetX`, `offsetY`; `x`, `y`, `width`, `height` are CSS px; `pressure` runs from 0 to 1.
- **Rows:** `pointerdown`, `pointerup`, `pointercancel`, and `pointermove` while pressed. A key press on the pad (not a repeat) adds `time_ms,keydown,keyboard,,,,,,` since a key is not a pointer. After 200 rows: "log full: reload".

`touch-log.csv` (constructed):

```csv file:touch-log.csv
time_ms,code,value
0,SLOT,0
0,ID,41
0,X,540
0,Y,960
0,SYN,0
90,ID,-1
90,SYN,0
600,ID,42
600,X,400
600,Y,900
600,SLOT,1
600,ID,43
600,X,680
600,Y,1020
600,SYN,0
800,SLOT,0
800,X,300
800,Y,840
800,SLOT,1
800,X,780
800,Y,1080
800,SYN,0
1000,SLOT,0
1000,ID,-1
1000,SYN,0
1040,SLOT,1
1040,ID,-1
1040,SYN,0
```

`card.txt` (invented): "ZXQ MONITOR: 27 inch, 3840 × 2160, LCD with LED backlight, 60 Hz".

`NOTE.txt`: "Written for this book. The log and card are constructed. probe.html sends and stores nothing."

## 7. Practice

**`screens-ex-fit`** (py), Fit a picture. Write `fit(pw, ph, sw, sh)` returning `(width, height, bar_x, bar_y)`: the picture fitted with its shape kept, in whole pixels, and the size of one bar at the side and at the top. Hints: compare `pw * sh` with `sw * ph`; the side that touches takes the screen's size.

```python starter:screens-ex-fit
def fit(pw, ph, sw, sh):
    return sw, sh, 0, 0
```
```python solution:screens-ex-fit
def fit(pw, ph, sw, sh):
    if pw * sh <= sw * ph:
        w, h = sh * pw // ph, sh
    else:
        w, h = sw, sw * ph // pw
    return w, h, (sw - w) // 2, (sh - h) // 2
```
```python check:screens-ex-fit
assert fit(4, 3, 1920, 1080) == (1440, 1080, 240, 0)
assert fit(16, 9, 2560, 1080) == (1920, 1080, 320, 0)
assert fit(64, 27, 1920, 1080) == (1920, 810, 0, 135)
assert fit(16, 9, 3840, 2160) == (3840, 2160, 0, 0)
```

**`screens-ex-contacts`** (py), Follow the fingers. `events` is a list of `(code, value)` pairs with codes `SLOT`, `ID`, `X`, `Y`, `SYN`. Write `contacts(events)` returning one dictionary per `SYN`, mapping tracking number to `(x, y)`. The current slot starts at 0 and stays until changed; `ID` of −1 empties it; a new contact's X and Y arrive before its first `SYN`. Hints: keep the slots between snapshots; only changes are sent.

```python starter:screens-ex-contacts
def contacts(events):
    return []
```
```python solution:screens-ex-contacts
def contacts(events):
    slot, slots, frames = 0, {}, []
    for code, value in events:
        if code == "SLOT":
            slot = value
        elif code == "ID" and value == -1:
            del slots[slot]
        elif code == "ID":
            slots[slot] = {"ID": value}
        elif code in ("X", "Y"):
            slots[slot][code] = value
        elif code == "SYN":
            frames.append({s["ID"]: (s["X"], s["Y"]) for s in slots.values()})
    return frames
```
```python check:screens-ex-contacts
e = [("ID", 7), ("X", 10), ("Y", 20), ("SYN", 0), ("SLOT", 1), ("ID", 8), ("X", 50), ("Y", 60), ("SYN", 0),
     ("X", 55), ("SYN", 0), ("SLOT", 0), ("ID", -1), ("SYN", 0)]
assert contacts(e) == [{7: (10, 20)}, {7: (10, 20), 8: (50, 60)}, {7: (10, 20), 8: (55, 60)}, {8: (55, 60)}]
```

**Thinking exercises** (answer in italics; hint last)

- `screens-ex-density`: A phone and a television are both 1920 × 1080. Which has more pixels per inch, and why can the television look as sharp? *The phone. The television is watched from further away, so each pixel covers a small angle.* Think about angle.
- `screens-ex-wear`: A news channel keeps a bright banner on an OLED for hours each day. Where will a ghost appear, and on what picture does it show best? *At the banner, on an even picture: those subpixels worked more than their neighbours.* Which pixels differ in work?
- `screens-ex-glove`: A kiosk is used with thick gloves. Which touch type responds, and why may the other not? *Resistive needs only pressure. Capacitive needs a change of capacitance, which the glove's gap weakens.* What does each measure?
- `screens-ex-card`: A shop card reads "LED TV, UHD, 120 Hz". What does each say, and what does none say? *Most likely LCD with LED backlight; 3840 × 2160; up to 120 updates a second. None says what the sockets accept.* Light, count, time.

**Checkpoint `screens-check`** (correct answer first, in italics)

1. Which figure best says how fine a screen looks to you? *Pixels per degree* / pixels in total / inches.
2. 2560 × 1080 reduces to what? *64:27* / exactly 21:9 / 16:9.
3. What does the i in 1080i mean? *Each picture comes as two sets of alternate lines* / internet / improved.
4. In an LCD, what gives a subpixel its colour? *A colour filter* / the liquid crystal / the polariser.
5. Why does OLED burn-in show? *Some subpixels have worked more than their neighbours* / the backlight ages / the refresh rate drops.
6. What does an active matrix add? *A switch at each pixel that keeps its value* / a backlight / a second panel.
7. What does Super AMOLED name? *An AMOLED with touch sensors built into the display* / a new light-emitting material / a higher refresh rate.
8. At 240 Hz, how long is one refresh? *About 4.2 ms* / 240 ms / 8.3 ms.
9. What does a finger on a mutual-capacitance crossing do to the coupling? *Lowers it* / raises it / leaves it.
10. In a slot log, what does tracking number −1 mean? *The contact has gone* / a new contact / a fault.

**Glossary terms:** pixel; subpixel; pixel density; aspect ratio; liquid crystal; active matrix; refresh rate; capacitive sensing; touch controller.

## 8. Build spec

**Create:** `chapters/ch_screens.py`, `src/ws-screens.js`, `src/ws-9-art-screens.js`, `src/screens.add.css` if needed, `labs/screens/`, `test/screens.py`.

**Changes outside this chapter:**
1. `data/placements.json`: `move` gets `"screens": {"part": "found", "file": "0351", "section": ""}`; `art` gets `"screens": "A screen puts light into dots, and a second layer notices where your finger is."`
2. `hardware#next` (replaces the placeholder's line and `hardware.md`'s draft; tell R9): `Next: [Screens and Touch](#screens), which takes apart the panel and the touch layer.`
3. `hdmi` (R7): the paragraph of section 2; and a new first sentence for its opening: "[Screens and Touch](#screens) took the panel apart. This chapter asks how the picture reaches it."
4. `docs/restructure/BLUEPRINT.md`, `found` row: add `screens` after `hardware` (`tools/restructure.py` reads the order there), make 6 chapters 7 and recompute the hours.
5. `data/part_openers.json`, `found`: after "what a slow or stuck computer is telling you." add "It also takes a screen apart, to see how it makes light and notices a finger." So "one such machine" is still the computer.
6. `src/ws-0-paths.js`: do not add `screens`: nothing on "Systems and hardware" needs it, and `hdmi` is not on that path.

## 9. Open questions for Gotti

1. May R7 make the two `hdmi` changes of section 8, item 3?

## 10. Sources

1. Japan Display, Display Basics. https://www.j-display.com/en/product_tech/displaybasic.html
2. Corning, Display glossary. https://www.corning.com/emea/en/products/display-glass/resources/glossary-page.html
3. Samsung Display, Color Filter. https://global.samsungdisplay.com/28818
4. Samsung Display, Thin Film Transistor. https://global.samsungdisplay.com/29136/
5. Samsung Display, Organic Layers. https://global.samsungdisplay.com/28687/
6. Samsung Display, Diamond Pixel. https://global.samsungdisplay.com/29043/
7. LG, IPS technology. https://www.lg.com/uk/business/commercial-display/resources-guides/technology-solution/ips-technology/
8. Apple, Super Retina display (OLED). https://support.apple.com/en-us/109039
9. Universal Display, Phosphorescent blue OLEDs. https://oled.com/blog/unlocking-blue-a-deep-dive-into-phosphorescent-blue-oleds/
10. Samsung India support, AMOLED and Super AMOLED (dated 15 November 2023). https://www.samsung.com/in/support/mobile-devices/what-is-the-difference-between-amoled-and-super-amoled/
11. Samsung Display, touch-integrated OLED press release. https://global.samsungdisplay.com/31082
12. Samsung Display, Touch Screen Panel. https://global.samsungdisplay.com/29072/
13. Samsung Levant, "The Wall" press release, 2018. https://www.samsung.com/levant/news/local/samsung-unveils-the-wall-the-worlds-first-modular-microled-146-inch-tv/
14. Daktronics, pixel pitch. https://www.daktronics.com/en-us/support/kb/000030569
15. ITU-R BT.601-7. https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.601-7-201103-I!!PDF-E.pdf
16. ITU-R BT.1543-1 (720p at 60 Hz). https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1543-1-201506-I!!PDF-E.pdf
17. ITU-R BT.709-6. https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.709-6-201506-I!!PDF-E.pdf
18. ITU-R BT.2020-2. https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.2020-2-201510-I!!PDF-E.pdf
19. DCI, Digital Cinema System Specification. https://dcss.dcimovies.com/latest/dcss.html
20. LG, 34-inch 21:9 monitor. https://www.lg.com/uk/monitors/ultrawide/34wq75c-b/
21. W3C, CSS Values and Units 4. https://www.w3.org/TR/css-values-4/
22. Apple (archive), High Resolution Explained. https://developer.apple.com/library/archive/documentation/GraphicsAnimation/Conceptual/HighResolutionOSX/Explained/Explained.html
23. Apple, Change your Mac display's resolution. https://support.apple.com/guide/mac-help/change-your-displays-resolution-mchl86d72b76/mac
24. Apple, Change the refresh rate. https://support.apple.com/en-us/102297
25. W3C, CSSOM View (editor's draft), devicePixelRatio. https://drafts.csswg.org/cssom-view/
26. WHATWG HTML, event loop processing model. https://html.spec.whatwg.org/multipage/webappapis.html#event-loop-processing-model
27. TI SNLA191, row delays in an AMLCD. https://www.ti.com/lit/an/snla191/snla191.pdf
28. TI SNLA185, LCD response time compensation. https://www.ti.com/lit/an/snla185/snla185.pdf
29. ITU-R BT.1847-1 (720p at 50 Hz). https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1847-1-201506-I!!PDF-E.pdf
30. Microchip AVR341, resistive touch controller. https://ww1.microchip.com/downloads/en/Appnotes/doc8091.pdf
31. TI SLYT209A, resistive touch screens. https://www.ti.com/lit/an/slyt209a/slyt209a.pdf
32. TI CapTIvate guide, capacitive sensing basics. https://software-dl.ti.com/msp430/msp430_public_sw/mcu/msp430/CapTIvate_Design_Center/1_83_00_08/exports/docs/users_guide/html/CapTIvate_Technology_Guide_html/markdown/ch_basics.html
33. Microchip TB3064, projected capacitive sensing. https://ww1.microchip.com/downloads/cn/DeviceDoc/cn550192.pdf
34. Atmel article, capacitive touchscreens. https://ww1.microchip.com/downloads/en/DeviceDoc/article_enabling_capacitive_touchscreens.pdf
35. Linux kernel, multi-touch protocol. https://www.kernel.org/doc/html/latest/input/multi-touch-protocol.html
36. W3C, Pointer Events 3. https://www.w3.org/TR/pointerevents3/
37. W3C, Understanding 2.3.1 (three flashes). https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html
38. Microsoft, HID over I2C. https://learn.microsoft.com/en-us/windows-hardware/drivers/hid/hid-over-i2c-guide
39. Samsung Display, Polarizer. https://global.samsungdisplay.com/28774/
40. Samsung Display, Halation. https://global.samsungdisplay.com/31148
41. Daktronics, DVXMC scoreboard specification. https://www.daktronics.com/en-us/products/video-displays/outdoor/dvxmc
42. Chen, Chen and Huang, assessing display motion blur (arXiv 1602.07573). https://arxiv.org/pdf/1602.07573
