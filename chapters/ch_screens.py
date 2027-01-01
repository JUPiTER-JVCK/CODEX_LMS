from lib import *
import base64, hashlib
from pathlib import Path

LABS = Path(__file__).resolve().parents[1] / 'labs/screens'


def shipped(name):
    data = (LABS / name).read_bytes()
    return {'name': name, 'sha': hashlib.sha256(data).hexdigest(), 'b64': base64.b64encode(data).decode()}


blocks = [
    P('One part of the computer is left: the one you look at. On a phone you press its glass and a button moves under your finger. Two machines are stacked there: one puts light into millions of dots, the other notices where you are. This chapter takes them apart in that order.'),

    H2('Pixels, resolution and density', 'pixels'),
    P('A **pixel** is the smallest spot of a picture that the display sets on its own. In a typical colour panel it is split into red, green and blue **subpixels**. **Resolution** is the count across and down: 3840 × 2160 is 8,294,400 pixels, four times as many as 1920 × 1080. The panel’s own count, fixed in the glass, is its **native resolution**. The [graphics processor](#machine/gpu) can rescale pictures to fit that count.'),
    P('**Density** is pixels per inch: the diagonal in pixels divided by the diagonal in inches. In Python, `hypot` gives the diagonal from width and height.'),
    RUN('''
    from math import hypot
    for name, w, h, inches in [("27-inch monitor", 3840, 2160, 27), ("55-inch television", 3840, 2160, 55)]:
        print(name, round(hypot(w, h) / inches, 1))
    ''', out='27-inch monitor 163.2\n55-inch television 80.1'),
    P('Your eye works in angles, though. **Pixels per degree** counts how many pixels fit into a one-degree span at the centre of your view. The span covers more pixels on the same screen as you step back. That 27-inch monitor shows 67 pixels per degree from 60 cm and 135 from 120 cm. Floor tiles seen from further off lose their joints in the same way.'),
    ASCII('''
                                         ⟪w:·······⟫⟪m:■⟫ 8
                                 ⟪w:········⟫       ⟪m:■⟫ 7
                         ⟪w:·······⟫⟪m:■⟫ 4             ⟪m:■⟫ 6
     ⟪d:your eye⟫   ⟪w:<········⟫       ⟪m:■⟫ 3             ⟪m:■⟫ 5
                ⟪w:<········⟫       ⟪m:■⟫ 2             ⟪m:■⟫ 4
                         ⟪w:·······⟫⟪m:■⟫ 1             ⟪m:■⟫ 3
                                 ⟪w:········⟫       ⟪m:■⟫ 2
                                         ⟪w:·······⟫⟪m:■⟫ 1

                            ⟪d:4 pixels       8 pixels at twice the distance⟫
    '''),
    P('Dense screens would make text tiny, so systems draw in units that are not panel pixels. On a Mac they are **points**. At a scale of 2 the system draws each point as 2 × 2 pixels, in a picture held in memory. If that picture has another size than the panel, it is rescaled to fit. So other scaled sizes give more or less room without changing the panel. The web has the [CSS pixel](#css/units), defined by the angle under which you see 1/96 inch at arm’s length.'),
    WIDGET('scrdensity', id='screens-density', title='How fine does it look?', about='Change the resolution, the size and your distance. The picture shows a small piece of your view through a magnifying glass.'),

    H2('Aspect ratio, the shape of the picture', 'shapes'),
    P('**Aspect ratio** is width to height, reduced like a fraction. 1920 by 1080 is 16:9; older television is 4:3. The “21:9” on a monitor box is a rounded name:'),
    RUN('''
    from math import gcd
    for w, h in [(1920, 1080), (2560, 1080), (3440, 1440)]:
        g = gcd(w, h)
        print(f"{w // g}:{h // g}", round(w / h, 3))
    ''', out='16:9 1.778\n64:27 2.37\n43:18 2.389'),
    P('The diagonal alone does not tell you the area. At 27 inches, a 4:3 screen has about 350 square inches and a 16:9 screen 312.'),
    P('A picture of one shape on a screen of another has three choices, like a print in the wrong frame: show the mount, trim it, or distort it. **Fit** keeps the shape and leaves bars, at the sides (pillarbox) or above and below (letterbox). **Fill** keeps the shape and cuts edges off. **Stretch** changes the shape.'),
    WIDGET('scrfit', id='screens-fit', title='Bars, cuts or a wrong shape', about='Put three pictures on two screens in three ways. Read what is drawn, what stays empty and what is lost.'),

    H2('From HD to 8K', 'tv-names'),
    P('Names such as 720p and 1080i count the lines, from top to bottom. 4K and 8K round the pixels across instead. High-definition television (HDTV) means the formats with 720 and 1080 lines.'),
    TABLE(['Label', 'Pixels', 'Scan', 'Defined in'], [
        ['SD (standard definition)', '720 samples a line', 'interlaced', 'ITU-R BT.601'],
        ['720p', '1280 × 720', 'progressive', 'ITU-R BT.1543 (60 Hz), BT.1847 (50 Hz)'],
        ['1080i', '1920 × 1080', 'interlaced', 'ITU-R BT.709'],
        ['1080p', '1920 × 1080', 'progressive', 'ITU-R BT.709'],
        ['UHD (ultra-high definition), “4K”', '3840 × 2160', 'progressive', 'ITU-R BT.2020'],
        ['8K UHD', '7680 × 4320', 'progressive', 'ITU-R BT.2020'],
        ['Cinema 4K', '4096 × 2160', 'progressive', 'DCI, the specification for digital cinemas'],
    ]),
    P('The p means **progressive**: each picture comes whole. The i means **interlaced**: each picture comes as two fields, one with the even lines and one with the odd ones. [Video](#video/interlace) shows what that does to a moving edge.'),
    ASCII('''
     ┌───────────────┬───────┬───────────────────────┐
     │               │       │                       │
     │         ⟪m:1280⟫  │       │                       │
     │       ⟪m:×  720⟫  │       │                       │
     ├───────────────┘       │                       │
     │                 ⟪c:1920⟫  │                       │
     │               ⟪c:× 1080⟫  │                       │
     ├───────────────────────┘                       │
     │                                               │
     │                                               │
     │                                               │
     │                                         ⟪w:3840⟫  │
     │                                       ⟪w:× 2160⟫  │
     │                                               │
     └───────────────────────────────────────────────┘
    '''),
    P('A panel always shows its native resolution, whatever arrives. On a 3840 × 2160 set, one 1920 × 1080 pixel covers exactly 2 × 2 panel pixels. From 720 to 1080 lines the factor is 1.5, so source pixels cannot land on whole ones and are usually blended. This [resampling](#opencv/image-resampling) can soften edges. It cannot put back detail that was never sent: a paper size names the sheet, not what is printed on it. Whether a cable can carry a format is [another matter](#hdmi/timing).'),

    H2('Kinds of screen', 'screen-types'),
    P('A **display device** turns a signal into something you can see. To sort them, ask where the light comes from. A screen can shine like a torch, hold back a lamp like a blind, or be lit by the room like a printed page.'),
    TABLE(['Type', 'Light', 'Examples'], [
        ['Emissive', 'made at the pixel', 'OLED, LED wall, plasma, the cathode-ray tube of old televisions'],
        ['Transmissive', 'a lamp behind, passed or held back', 'most laptop and television LCDs'],
        ['Reflective', 'the room', 'calculator LCD, electronic paper'],
    ]),
    ASCII('''
     ⟪w:emissive⟫           ⟪w:transmissive⟫              ⟪w:reflective⟫

                                                       ⟪y:room⟫
     ⟪m:▓▓⟫⟪y:─────→⟫ eye     ⟪y:lamp ─→⟫ ⟪m:▓▓⟫⟪y:─────→⟫ eye       ⟪m:▓▓⟫⟪y:←────┘⟫
                                                 ⟪m:▓▓⟫⟪y:─────→⟫ eye
    '''),
    P('In electronic paper, coloured charged particles move in a liquid until the right colour lies on top. A projector throws its picture onto a separate surface.'),

    H2('Inside an LCD, a shutter in front of a lamp', 'lcd'),
    P('LCD means liquid-crystal display. At the back is the **backlight**, today usually LEDs (light-emitting diodes). In front of it stands a **polariser**. Light is a wave that vibrates across its path, and this film passes only the part that vibrates in one direction ([radio waves](#rf-physics/polarisation) have such a direction too). Two sheets of glass then hold a thin layer of **liquid crystal**. A voltage makes its molecules turn. The way they lie decides how far they twist the light’s direction as it passes. A second polariser in front lets more or less of that light out. So the voltage on a subpixel sets a brightness, not just on or off.'),
    P('The liquid crystal makes no light and no colour. Colour comes from the **colour filter**, a red, green or blue patch over each subpixel, which takes its share of the white backlight. Think of a blind in front of a lamp: the liquid crystal is the slats, and the colour filter is a tinted film on each pane.'),
    ASCII('''
     ⟪d:back⟫                                               ⟪d:front⟫
     ┌─────┬───────┬───────┬─────────┬────────┬───────┬───────┐
     │⟪y:back-⟫│ polar-│ glass │ liquid  │ colour │ glass │ polar-│
     │⟪y:light⟫│ iser  │ + TFT │ crystal │ filter │       │ iser  │
     ├─────┼───────┼───────┼─────────┼────────┼───────┼───────┤
     │⟪y:█████│████⟫   │ ⟪y:████⟫  │ open    │ ⟪r:R⟫      │ ⟪r:████⟫  │ ⟪r:████⟫  │⟪r:──→⟫ bright red
     │⟪y:█████│████⟫   │ ⟪y:████⟫  │ half    │ ⟪g:G⟫      │ ⟪g:████⟫  │ ⟪g:██⟫    │⟪g:──→⟫ dim green
     │⟪y:█████│████⟫   │ ⟪y:████⟫  │ shut    │ ⟪b:B⟫      │ ⟪b:████⟫  │       │    no blue
     └─────┴───────┴───────┴─────────┴────────┴───────┴───────┘
    '''),
    P('A **thin-film transistor** (TFT) at each subpixel is the [switch](#machine/switch) that applies the voltage. Three names say how the molecules are arranged. With TN (twisted nematic) they form a twist from one sheet of glass to the other. With VA (vertical alignment) they stand upright on the glass until a voltage is applied. With IPS (in-plane switching) they turn parallel to the glass, to reduce the colour change you see from the side.'),
    P('The lamp is on behind dark areas too, and some of its light can escape there. **Local dimming** turns the lamp down in zones. A zone is much larger than a pixel, so a halo can appear around bright shapes.'),

    H2('Inside an OLED, pixels that make light', 'oled'),
    P('OLED means organic light-emitting diode. Thin layers of carbon-based material lie between two **electrodes**, the conductors that bring the current. Electrons enter from one side and **holes**, places where an electron is missing, from the other. Where they meet, light comes out. A transistor sets the current, and so the light. With no backlight, the panel can be thin and can bend.'),
    ASCII('''
                       ⟪y:↑   ↑   ↑⟫   light
     ┌────────────────────────────────────┐
     │ electrode, lets light through  ⟪c:(-)⟫ │
     ├────────────────────────────────────┤
     │ carbon-based   ⟪c:↓⟫ ⟪c:electrons⟫         │
     │ layers         ⟪y:✶⟫ ⟪y:they meet: light⟫  │
     │                ⟪m:↑⟫ ⟪m:holes⟫             │
     ├────────────────────────────────────┤
     │ electrode                      ⟪m:(+)⟫ │
     ├────────────────────────────────────┤
     │ transistors: how much current      │
     └────────────────────────────────────┘
    '''),
    P('Subpixels need not be stripes. Samsung’s “Diamond Pixel” layout has twice as many green dots as red or blue ones, because eyes see green best. So two screens of the same resolution can have different numbers of subpixels.'),
    P('An emitter wears with use. If all of them worked equally, you would only lose a little brightness. A channel logo or a status bar stays put, though, and its shape then shows on an even background. This is **burn-in**, like the path that shows down the middle of a stair carpet. Apple separates it from **image persistence**, a faint leftover that goes after a few minutes of normal use.'),
    P('Blue is the hardest colour to make long-lived, because blue light carries more energy per particle of light. An iPhone tracks how much each pixel has been used and adjusts its brightness. You help by not leaving a bright still image up for long. A **tandem** OLED stacks two emitting layers, which helps efficiency and life.'),
    WIDGET('scrwear', id='screens-wear', title='The logo that stays', about='Let a logo stand still or move around, choose how long and how bright, and read how much light each place has left.'),
    P('The [LCD and OLED lab in the next chapter](#hdmi/panels) puts both panels side by side and turns one pixel black.'),

    H2('Active and passive: how a pixel is told what to do', 'pixel-matrix'),
    P('Two million pixels cannot have two million wires to the edge. A panel has rows and columns instead: select one row, set all the columns, move on to the next row.'),
    P('In a **passive matrix** a pixel is driven only while its row is selected. With 100 rows it has a hundredth of the time, so an ideal OLED must shine 100 times as hard to look as bright on average. That suits small, simple screens. In an **active matrix** each pixel has its own transistor, a switch that lets the value in during the row’s turn. A small capacitor holds the value until the next turn, much as a [memory cell](#machine/memory) keeps a charge. Think of one hose watering many pots in turn: a small tank on each pot keeps the water running while the hose is elsewhere. LCDs are made both ways too.'),
    RUN('''
    for rows in (8, 100, 1080):
        print(rows, "rows need", rows * 100, "during each turn")
    ''', out='8 rows need 800 during each turn\n100 rows need 10000 during each turn\n1080 rows need 108000 during each turn'),
    P('The model is ideal: an average of 100 units of light, one row at a time, no losses.'),
    TABLE(['Name', 'What it is'], [
        ['PMOLED', 'OLED in a passive matrix'],
        ['AMOLED', 'OLED in an active matrix'],
        ['Super AMOLED', 'Samsung’s name for AMOLED with the touch sensors built into the display'],
    ]),
    WIDGET('scrmatrix', id='screens-matrix', title='One row at a time', about='Step through the rows of a passive and an active panel. Watch what the other rows do, and how much light a pixel must give in its turn.'),

    H2('LED walls and MicroLED', 'led-walls'),
    P('A stadium’s giant screen has no liquid crystal. It is a mosaic of ordinary light-emitting diodes, such as one red, one green and one blue for each pixel. **Pixel pitch** is the distance between the centres of two pixels. At 1.25 mm, 1920 pixels make a wall 2.4 m wide, and the finer the pitch, the closer you can stand.'),
    ASCII('''
     ⟪r:●⟫⟪g:●⟫⟪b:●⟫     ⟪r:●⟫⟪g:●⟫⟪b:●⟫     ⟪r:●⟫⟪g:●⟫⟪b:●⟫     ⟪r:●⟫⟪g:●⟫⟪b:●⟫
      ⟪w:|<pitch>|⟫
     ⟪r:●⟫⟪g:●⟫⟪b:●⟫     ⟪r:●⟫⟪g:●⟫⟪b:●⟫     ⟪r:●⟫⟪g:●⟫⟪b:●⟫     ⟪r:●⟫⟪g:●⟫⟪b:●⟫
    '''),
    P('**MicroLED** shrinks the diodes to micrometres, with no backlight or colour filter. Samsung showed a modular one of 146 inches in 2018. The “LED television” in a shop is something else: usually an LCD with an LED backlight ([more in the next chapter](#hdmi/panels)).'),

    H2('Refresh rate: what the panel does between frames', 'refresh'),
    P('**Refresh rate** is how many times a second the panel is updated, in hertz (Hz): every 16.67 ms at 60 Hz, every 8.33 ms at 120 Hz. **Frame rate** is how many new pictures a second the content brings, which can be fewer.'),
    P('The panel does not go dark between two updates. It works down the rows, and each pixel of an active-matrix LCD **holds** its value until its row comes round again. Liquid crystal also needs time to move, so it may still be changing while it is held. That is **response time**, not refresh rate.'),
    P('Holding suits a spreadsheet better than movement. Your eye follows a moving object smoothly, but the screen shows it standing still for one whole refresh, so it smears. It is like a flip-book page that stays put while your finger slides on. In the simplest model the video frames are sharp and the pixels change at once. Then the smear is speed times hold time. Here it is for an object that moves 960 pixels a second; the last column is the smear:'),
    RUN('''
    for hz in (60, 120):
        print(hz, "Hz:", round(1000 / hz, 2), "ms,", round(960 / hz, 1), "px")
    ''', out='60 Hz: 16.67 ms, 16.0 px\n120 Hz: 8.33 ms, 8.0 px'),
    P('That is why 120 Hz looks clearer, if the content also changes 120 times a second. [Video](#video/frames) treats the content’s side.'),
    WIDGET('scrhold', id='screens-hold', title='Stairs under a straight line', about='Time runs downwards. Compare where the object stands with where your eye looks, at three refresh rates and three speeds.'),
    P('A panel can change its rate. Apple’s ProMotion adapts up to 120 Hz, or you pick a fixed rate in the Displays settings. Browsers [draw in step with the screen](#dom/ref-perf). [Variable refresh](#hdmi/control) is the same idea over an HDMI cable.'),

    H2('Resistive touch: two sheets that meet', 'resistive'),
    P('Now the second machine, the one that notices you. A **resistive** touchscreen is two transparent conducting sheets, a flexible one over a rigid one, held apart by tiny spacers. A press makes them touch.'),
    ASCII('''
                      ⟪w:press⟫
                        ⟪w:↓⟫
     ⟪m:────────────────╮     ╭────────────────⟫  flexible sheet
       ⟪d:·     ·     ·⟫ ⟪m:╰──●──╯⟫ ⟪d:·     ·     ·⟫    spacers
     ⟪c:═══════════════════════════════════════⟫  rigid sheet
     ⟪d:0 V⟫              ⟪w:1.65 V⟫           ⟪d:3.3 V⟫
    '''),
    P('A small chip, the touch controller, puts a voltage across one sheet, so that it rises evenly from edge to edge. The other sheet picks up the voltage at the contact. With 3.3 V across, 1.65 V means half way: a ruler that reads its own length in volts. This is a **[voltage divider](#circuits/divider)**, because the contact splits the sheet in two parts that share the voltage. Then the sheets swap roles for the other direction.'),
    P('The reading is a number from an [analogue-to-digital converter](#sound/sampling), so the system must be **calibrated**: touch known targets, then map raw numbers to pixels. Pressure does the work, so a nail, a glove or a plastic stylus will do. The top sheet flexes and wears. Five-wire panels drive only the bottom sheet, so wear on the top matters less than on four-wire ones.'),
    WIDGET('scrresist', id='screens-resistive', title='Find the press in two readings', about='Move the press point with the sliders, or press on the sheet. Drive one sheet, then the other, and read the voltage.'),

    H2('Capacitive sensing: a finger in the circuit', 'capacitive'),
    P('Two conductors with an insulator between them can store charge. How much they store per volt is their **capacitance**. It grows with the area that faces the other side, depends on the insulator, and falls as the gap widens. A finger near an electrode behind glass acts as a second conductor, so the capacitance changes with nothing pressed in.'),
    RUN('''
    for gap_mm in (1, 2):
        c = 7 * 8.854e-12 * 1e-4 / (gap_mm / 1000)
        print(gap_mm, "mm:", round(c * 1e12, 1), "pF")
    ''', out='1 mm: 6.2 pF\n2 mm: 3.1 pF'),
    P('The unit is the picofarad (pF), a millionth of a millionth of a farad. The 8.854e-12 is a constant of nature. The 7 means this glass gives seven times the capacitance of the same gap filled with vacuum. The area of 1 cm² and the gaps are teaching values, and a fingertip is curved.'),
    P('A touch typically adds 1 to 10 pF, and the wiring around it often has much more. With 20 pF already there, a touch of 5 pF is a change of 25%; with 100 pF, 5%. So the controller keeps a **baseline**, the reading without a touch, and reports a touch when a reading leaves it by more than a threshold. It is a kitchen scale that was set to zero with the bowl on it. Thicker glass, or a glove, widens the gap and weakens the signal.'),
    ASCII('''
     ⟪d:reading⟫
     │              ⟪m:╭──────────────╮⟫
     │              ⟪m:│⟫              ⟪m:│⟫
     │ ⟪y:- - - - - - -⟫⟪m:│⟫⟪y:- - - - - - - ⟫⟪m:│⟫⟪y:- - - - - -⟫  threshold
     │              ⟪m:│⟫              ⟪m:│⟫
     │ ⟪m:─────────────╯              ╰───────────⟫   baseline
     └──────────────────────────────────────────→  ⟪d:time⟫
                    ⟪w:finger on⟫      ⟪w:finger off⟫
    '''),

    H2('From one electrode to a grid', 'touch-grid'),
    P('A **projected capacitive** screen lays transparent rows and columns at right angles, insulated from each other. It can measure them in two ways. One round of measurements is called a scan; it has nothing to do with the scan of a television picture.'),
    P('**Self capacitance** measures each line against ground, the zero of the circuit. A finger raises it. Nine rows and twelve columns take 21 measurements. Now put two fingers on rows 2 and 5 and columns 3 and 7. Two rows and two columns have changed, and they cross in four places. Two of the places are real, and two are **ghosts**.'),
    P('**Mutual capacitance** measures between two lines. The controller drives a row and listens on a column. A finger draws some of the signal away, even as capacitance to ground increases. The **coupling**, how strongly one line passes its signal to the other, **falls**. Each crossing is measured by itself, 108 in all, and two fingers are two clear points. A controller can do a quick self scan first, then measure only the crossings where something happened.'),
    P('It is the difference between hearing a cough in row 2 and one in column 3, and asking seat by seat.'),
    WIDGET('scrgrid', id='screens-grid', title='Real fingers and ghosts', about='Put down one or two fingers, then switch between the two ways of measuring. Press a held crossing to lift a finger.'),

    H2('What the software receives', 'touch-events'),
    P('A **touch controller** beside the panel does the measuring. It sends positions, not capacitances, over a bus, a few shared wires for messages, such as [I²C](#hw-embedded/i2c) or USB. Each finger needs an identity, as a cloakroom ticket stays with the coat while it moves along the rail. Linux uses **slots**. Each slot holds the tracking number and the position of one contact, and only changes are sent. The number `-1` means that the finger has gone. A sync mark (`SYN`) ends a snapshot: now the program can read where every finger is.'),
    ASCII('''
     ⟪d:what happens⟫        ⟪d:sent⟫                            ⟪d:slot 0⟫      ⟪d:slot 1⟫
     finger down         slot 0, number 7, 10, 20, ⟪w:SYN⟫   ⟪m:7⟫ at 10,20  empty
     second finger down  slot 1, number 8, 50, 60, ⟪w:SYN⟫   ⟪m:7⟫ at 10,20  ⟪c:8⟫ at 50,60
     second one moves    x 55, ⟪w:SYN⟫                       ⟪m:7⟫ at 10,20  ⟪c:8⟫ at 55,60
     first one lifts     slot 0, number -1, ⟪w:SYN⟫          empty       ⟪c:8⟫ at 55,60
    '''),
    P('In a web page the finger arrives as the **pointer events** that [the DOM chapter](#dom/events) handles for a mouse. A finger adds a few things. Several pointers can be down at once, each with its own `pointerId`. Each has the width and height of its contact, and `pointerType` is `touch`. Some of these values are stand-ins: without pressure sensing, `pressure` is 0.5 while pressed, and without a contact size, width and height are 1. The browser may also take a finger over to scroll the page, and then it sends `pointercancel`. The CSS property `touch-action` says which gestures the page keeps for itself.'),

    H2('Common mistakes', 'mistakes'),
    UL('Comparing screens by inches or resolution without the distance.',
       'Taking an “LED television” for a video wall.',
       'Reading “Super AMOLED” as a new way of making light.',
       'Treating refresh rate, response time and frame rate as one number.',
       'Expecting a capacitive screen to respond to anything that presses.'),

    H2('Practice', 'practice'),
    EX('screens-ex-fit', 'Fit a picture', 'py',
       'Write `fit(pw, ph, sw, sh)` for a picture with the shape `pw`:`ph` on a screen of `sw` × `sh` pixels. Return `(width, height, bar_x, bar_y)`: the size of the picture when it is fitted with its shape kept, then the size of one bar at the side and of one bar at the top. Use whole pixels and round down.',
       '''
       def fit(pw, ph, sw, sh):
           if pw * sh <= sw * ph:
               w, h = sh * pw // ph, sh
           else:
               w, h = sw, sw * ph // pw
           return w, h, (sw - w) // 2, (sh - h) // 2
       ''',
       hints=['The picture is narrower than the screen when `pw * sh` is smaller than `sw * ph`.', 'The side that touches the edge takes the screen’s size. The other one follows from the shape.'],
       starter='''
       def fit(pw, ph, sw, sh):
           return sw, sh, 0, 0        # stretches the picture
       ''',
       check='''
       assert fit(4, 3, 1920, 1080) == (1440, 1080, 240, 0), fit(4, 3, 1920, 1080)
       assert fit(16, 9, 2560, 1080) == (1920, 1080, 320, 0), fit(16, 9, 2560, 1080)
       assert fit(64, 27, 1920, 1080) == (1920, 810, 0, 135), fit(64, 27, 1920, 1080)
       assert fit(16, 9, 3840, 2160) == (3840, 2160, 0, 0), "the same shape needs no bars"
       assert fit(3, 2, 1000, 1000) == (1000, 666, 0, 167), "666.67 lines are 666 whole ones"
       assert fit(2, 3, 1000, 1000) == (666, 1000, 167, 0), "a tall picture on a square screen"
       assert fit(1, 1, 1003, 1000) == (1000, 1000, 1, 0), "half of 3 left-over pixels is 1 whole one"
       assert fit(3, 4, 1080, 2400) == (1080, 1440, 0, 480), "a tall picture on a taller screen"
       ''',
       why='Comparing products instead of quotients keeps everything in whole numbers, so no rounding can tip the decision the wrong way.'),
    EX('screens-ex-contacts', 'Follow the fingers', 'py',
       'Write `contacts(events)`. The argument is a list of pairs `(code, value)` with the codes `SLOT`, `ID`, `X`, `Y` and `SYN`. Return one dictionary for every `SYN`. It maps the tracking number of each finger that is down to its place `(x, y)`. The current slot starts at 0 and stays until `SLOT` changes it. An `ID` of -1 empties the slot. The X and Y of a new contact always arrive before its first `SYN`.',
       '''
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
       ''',
       hints=['Only changes are sent, so keep the slots between two snapshots.', 'A dictionary of slots, each with its own `ID`, `X` and `Y`, holds everything you need. Build a new dictionary for each snapshot.'],
       starter='''
       def contacts(events):
           return []
       ''',
       check='''
       e = [("ID", 7), ("X", 10), ("Y", 20), ("SYN", 0), ("SLOT", 1), ("ID", 8), ("X", 50), ("Y", 60), ("SYN", 0),
            ("X", 55), ("SYN", 0), ("SLOT", 0), ("ID", -1), ("SYN", 0)]
       want = [{7: (10, 20)}, {7: (10, 20), 8: (50, 60)}, {7: (10, 20), 8: (55, 60)}, {8: (55, 60)}]
       assert contacts(e) == want, contacts(e)
       more = e + [("ID", 9), ("X", 1), ("Y", 2), ("SYN", 0), ("ID", -1), ("SLOT", 1), ("ID", -1), ("SYN", 0)]
       assert contacts(more) == want + [{8: (55, 60), 9: (1, 2)}, {}], "a slot is used again, and a snapshot can be empty"
       ''',
       why='The number names the finger and the slot is only its place in the list: slot 0 held finger 7 and later finger 9.'),
    EX('screens-ex-density', 'A phone and a television', 'think',
       'A phone and a television are both 1920 × 1080. Which has more pixels per inch, and why can the television look as sharp?',
       'The phone.\nThe television is watched from further away,\nso each of its pixels covers a small angle too.',
       hints=['Think about the angle, not the inch.'],
       why='Pixels per inch describe the panel. Pixels per degree describe the panel and your seat.'),
    EX('screens-ex-wear', 'The banner', 'think',
       'A news channel keeps a bright banner on an OLED for hours each day. Where will a ghost appear, and on what picture does it show best?',
       'Where the banner stands, on an even picture:\nthose subpixels have worked more than their neighbours.',
       hints=['Which pixels differ in how much they have worked?'],
       why='A busy picture hides small differences in brightness. An even area shows them.'),
    EX('screens-ex-glove', 'The kiosk in winter', 'think',
       'A ticket machine outdoors is used with thick gloves. Which touch type responds, and why may the other not?',
       'Resistive: it needs only pressure.\nCapacitive needs a change of capacitance,\nand the glove widens the gap and weakens it.',
       hints=['What does each type measure?'],
       why='One type measures where two sheets meet, the other how much charge a finger draws.'),
    EX('screens-ex-card', 'Read the shop card', 'think',
       'A shop card reads “LED TV, UHD, 120 Hz”. What does each of the three say, and what does none of them say?',
       'LED TV: most likely an LCD with an LED backlight.\nUHD: 3840 x 2160 pixels.\n120 Hz: up to 120 updates a second.\nNone says what the sockets accept.',
       hints=['One is about light, one is a count, one is about time.'],
       why='What the sockets accept is a question for the cable and for the television’s own description of itself, both in the next chapter.'),
    CHECK('screens-check', 'Check your understanding',
          Q('Which figure best says how fine a screen looks to you?', [('Pixels per degree', True), ('Pixels in total', False), ('Inches', False)], 'It takes your distance into account.'),
          Q('What does 2560 × 1080 reduce to?', [('Exactly 21:9', False), ('64:27', True), ('16:9', False)], '40 divides both numbers. “21:9” is a rounded name.'),
          Q('What does the i in 1080i mean?', [('Internet', False), ('Improved', False), ('Each picture comes as two sets of alternate lines', True)], 'It stands for interlaced.'),
          Q('In an LCD, what gives a subpixel its colour?', [('A colour filter', True), ('The liquid crystal', False), ('The polariser', False)], 'The liquid crystal and the polarisers only set how much light passes.'),
          Q('Why does OLED burn-in show?', [('The backlight ages', False), ('Some subpixels have worked more than their neighbours', True), ('The refresh rate drops', False)], 'An OLED has no backlight. If all subpixels wore equally, there would be no shape to see.'),
          Q('What does an active matrix add?', [('A backlight', False), ('A second panel', False), ('A switch at each pixel that keeps its value', True)], 'So the pixel stays lit while other rows have their turn.'),
          Q('What does Super AMOLED name?', [('An AMOLED with touch sensors built into the display', True), ('A new light-emitting material', False), ('A higher refresh rate', False)], 'It is a maker’s name for where the touch layer is.'),
          Q('At 240 Hz, how long is one refresh?', [('240 ms', False), ('About 4.2 ms', True), ('8.3 ms', False)], '1,000 ms divided by 240. 8.3 ms belongs to 120 Hz.'),
          Q('What does a finger on a mutual-capacitance crossing do to the coupling?', [('It raises it', False), ('It leaves it', False), ('It lowers it', True)], 'The finger draws some of the signal away. A self scan sees the opposite: there a finger raises the reading.'),
          Q('In a slot log, what does the tracking number -1 mean?', [('The contact has gone', True), ('A new contact', False), ('A fault', False)], 'The slot is empty and can be used for another finger.')),
    PROJECT('screens-project', 'What screen is in front of you?', 'core', 60, ['pixel density', 'pointer events', 'touch log'],
            P('How fine is this screen from where you sit, and what did each tool really tell you? You measure one screen, ask the browser about it, and read a recording of a touchscreen. A built-in screen will do. You need Python 3, a browser and a tape measure.'),
            WIDGET('wavedl', title='Files for the project', about='A calculator, a page that asks the browser, a touch recording and a shop card. Put them into one folder.', files=[shipped(n) for n in ('screen.py', 'probe.html', 'touch-log.csv', 'card.txt', 'NOTE.txt')]),
            H3('Collect'),
            P('Note three things: the **native resolution** and the **diagonal in inches**, both from the maker’s specification of your model, and the **distance** from your eyes to the glass in centimetres. Without the specification, measure the diagonal of the lit area with the tape; one inch is 2.54 cm. If you cannot find a native resolution, use the resolution and the diagonal on `card.txt`, and call them “supplied” in your report.'),
            P('On a Mac, [system_profiler](#system/cmd-system-profiler) also describes the displays. On macOS 26.7.5 the report included the resolution and identified the main display. Read what yours prints, and ask of each line whether it is the panel’s own count or a chosen setting.'),
            SH('system_profiler SPDisplaysDataType'),
            H3('Compute'),
            P('`screen.py` takes width, height, diagonal and distance. This is what it printed on Linux for a laptop screen seen from 50 cm:'),
            TERM(sample=False, code='''
            $ python3 screen.py 2560 1600 13.3 50
            pixels: 4096000
            shape: 8:5
            pixels per inch: 227.0
            pixels per degree: 78.0 at 50.0 cm
            '''),
            P('Run it with your own four numbers. Then change only the distance, to half and to double, and say which lines moved.'),
            H3('Ask the browser'),
            P('Open `probe.html` in your browser. It sends nothing and stores nothing. Reset the page zoom first, with ⌘0 on a Mac, because the zoom changes the scale. Press “Measure frames” and leave the window in front until the result appears. Note the size in CSS pixels, the scale and the frames per second.'),
            P('Size times scale need not equal the native resolution: a scaled setting draws a picture of another size first. The frame figure is the browser’s, not the panel’s refresh rate.'),
            P('Now click on the pad and look at the row `pointerdown`. Note pressure, width and height. (The row `pointerup` shows pressure 0, because the button is already up.) Which of the three did your hardware measure, and which are stand-ins? The page was tried in Chromium on Linux, not on a Mac.'),
            H3('Read the touch log'),
            P('`touch-log.csv` holds a constructed recording of a touchscreen, with a time in milliseconds before each code. Save your function `contacts` from the exercise above as `read_log.py` in the same folder, add these lines below it and run it:'),
            CODE('python', '''
            rows = [line.split(",") for line in open("touch-log.csv").read().split()[1:]]
            events = [(code, int(value)) for _, code, value in rows]
            times = [int(t) for t, code, _ in rows if code == "SYN"]
            for t, frame in zip(times, contacts(events)):
                print(t, frame)
            '''),
            SH('python3 read_log.py'),
            P('It prints six snapshots. The program reads only this log; the table in `probe.html` has other columns and is for your eyes.'),
            P('A **gesture** runs from the first finger down until all fingers are up. For this project, a **tap** is one finger that does not move and lifts within 300 ms. For each gesture in the log, write down how many fingers it has and whether it is a tap. If there are two fingers, do they move apart or together, and which lifts first?'),
            H3('Report'),
            P('Write one page. Give every figure with its source: measured by you, claimed by the maker, computed, reported by the browser, or supplied by this book. Keep the native resolution and the browser’s size apart. End with what you did not test.'),
            H3('Compare'),
            P('Open this step only when your report is finished.'),
            UL('The log has two gestures. The first is a tap: number 41 stays in place and lifts after 90 ms.',
               'In the second, two fingers move apart from 600 to 800 ms, and number 42 lifts first, at 1,000 ms.',
               'From half the distance, only the pixels per degree changed: they were halved.',
               'With a mouse, pressure 0.5 and a width and height of 1 are stand-ins.'),
            P('You are finished when your density and pixels per degree fit the numbers you put in, the log is read as above, and no supplied figure is called measured.')),

    H2('See it for real', 'real'),
    P('These paths come from Apple’s help pages; no Mac was at hand while this chapter was written. Choose Apple menu > System Settings, then click Displays in the sidebar. Control-click the pictures of the resolutions and choose Show List to see them as numbers. They are sizes in points, so the chosen one is often smaller than the native resolution.'),
    P('The same page has a Refresh Rate menu on some Macs only: Apple names the 14-inch and 16-inch MacBook Pro, the Studio Display XDR and the Pro Display XDR. If it is there, look which rate is chosen, and move a window quickly at 60 Hz and at the highest rate.'),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Sources, read on 28 December 2026:'),
    UL('ITU-R [BT.601](https://www.itu.int/rec/R-REC-BT.601), [BT.709](https://www.itu.int/rec/R-REC-BT.709) and [BT.2020](https://www.itu.int/rec/R-REC-BT.2020): television formats; [DCI](https://dcss.dcimovies.com/latest/dcss.html): cinema 4K',
       '[Japan Display](https://www.j-display.com/en/product_tech/displaybasic.html): how an LCD works; [Samsung Display](https://global.samsungdisplay.com/29043/): the Diamond Pixel',
       '[Samsung](https://www.samsung.com/in/support/mobile-devices/what-is-the-difference-between-amoled-and-super-amoled/): AMOLED and Super AMOLED; [The Wall](https://www.samsung.com/levant/news/local/samsung-unveils-the-wall-the-worlds-first-modular-microled-146-inch-tv/), 2018',
       'Apple: [OLED and burn-in](https://support.apple.com/en-us/109039), [resolution](https://support.apple.com/guide/mac-help/change-your-displays-resolution-mchl86d72b76/mac) and [refresh rate](https://support.apple.com/en-us/102297)',
       'Texas Instruments: [resistive touchscreens](https://www.ti.com/lit/an/slyt209a/slyt209a.pdf) and [capacitive sensing](https://software-dl.ti.com/msp430/msp430_public_sw/mcu/msp430/CapTIvate_Design_Center/1_83_00_08/exports/docs/users_guide/html/CapTIvate_Technology_Guide_html/markdown/ch_basics.html)',
       '[BT.1543](https://www.itu.int/rec/R-REC-BT.1543) and [BT.1847](https://www.itu.int/rec/R-REC-BT.1847): 720p; [Daktronics](https://www.daktronics.com/en-us/support/kb/000030569): pixel pitch; [LG](https://www.lg.com/uk/monitors/ultrawide/34wq75c-b/): a 21:9 screen; [Universal Display](https://oled.com/blog/unlocking-blue-a-deep-dive-into-phosphorescent-blue-oleds/): blue and tandem OLED; [Texas Instruments](https://www.ti.com/lit/an/snla185/snla185.pdf): response time',
       '[Linux multi-touch protocol](https://www.kernel.org/doc/html/latest/input/multi-touch-protocol.html) and [Pointer Events](https://www.w3.org/TR/pointerevents3/), W3C'),
    P('Next: [TV, HDMI and DisplayPort](#hdmi), which asks how the picture reaches the panel.'),
]

terms = [
    ('pixel', 'the smallest spot of a picture that a display sets on its own'),
    ('subpixel', 'the red, green or blue part of a pixel'),
    ('pixel density', 'pixels per inch: the diagonal in pixels divided by the diagonal in inches'),
    ('aspect ratio', 'the shape of a picture or a screen, width to height, such as 16:9'),
    ('liquid crystal', 'the material in an LCD whose molecules turn with a voltage and so let more or less light through'),
    ('active matrix', 'a panel in which each pixel has its own transistor, which keeps its value until the next update'),
    ('refresh rate', 'how many times a second a panel is updated, in hertz'),
    ('capacitive sensing', 'finding a finger by the change in stored charge that it causes near an electrode'),
    ('touch controller', 'the chip that measures a touchscreen and sends finger positions to the computer'),
]

CHAPTER = chapter('screens', 'Screens and Touch',
                  'Take a panel apart: how it puts light into dots, and how it finds your finger.', 'hardware', 120,
                  ['Work out pixel density and pixels per degree',
                   'Reduce a resolution to an aspect ratio and size the bars',
                   'Read 720p, 1080i, 1080p, 4K and UHD',
                   'Name the layers of an LCD and an OLED pixel, and say what wears an OLED unevenly',
                   'Say what “active matrix” and “Super AMOLED” mean, and what a refresh rate changes',
                   'Say how two kinds of touchscreen find a finger, and read a multi-touch log'],
                  blocks, terms, level='core', part='found', file='0351-screens.gm', needs=['computers', 'machine', 'py-flow'],
                  summary=['Pixels per degree decides how fine a screen looks.',
                           'An LCD filters a backlight. An OLED makes its own light and wears where it works hardest.',
                           'An active matrix gives each pixel a switch that keeps its value.',
                           'A resistive screen reads a voltage where two sheets meet. A capacitive one notices a change that your finger makes.'])
