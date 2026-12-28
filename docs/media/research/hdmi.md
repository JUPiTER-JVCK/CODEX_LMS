# Research brief: DisplayPort, DisplayID and three small additions to `hdmi`

Job R7. Sources read **28 December 2026** (UTC). **[TESTED]** means run by `hdmi-checks.py` on Linux. No Mac, screen, cable or adapter was used. This brief does not replace `docs/expand/research/hdmi.md`.

## 1. Identity

- **ID:** `hdmi` (existing). **Title:** TV and HDMI, unchanged (see section 9). **Part:** `found`. **File:** `chapters/ch_found_hdmi.py`.
- **Needs:** `machine`, unchanged.
- **Estimated minutes:** **175** (135.5 today plus 40.0; table in section 8). The ceiling is 200.

## 2. Already in the book

Link, do not repeat:

- `hdmi#connector`: differential pair, TMDS and FRL lanes, display data channel, hot plug detect, CEC.
- `hdmi#timing`: blanking, pixel clocks 297, 594 and 1188 MHz, 8b/10b, TMDS rates. `#chroma`: 4:2:0 and HDR.
- `hdmi#cables`: a cable name is a limit; a version number is not a feature list.
- `hdmi#edid`: the base block, the CTA extension, VIC numbers, panels A and B. `#control`: CEC, ARC, eARC, VRR, HDCP.
- `hw-embedded#i2c` (later in reading order): the bus that the display data channel uses.
- `hardware#usb`, `#usb-power`, `#plug` (R9, not built yet): USB-C, Power Delivery, plug and play.

Other briefs own edits to this chapter. They are not redrafted here:

- `screens.md` **section 8, item 3**: the paragraph of `hdmi#panels` and a new first sentence for the opening.
- `images.md` **section 8, item 7**: one sentence in `hdmi#chroma`.
- `video.md` **section 8, item 5**: one sentence in `hdmi#timing`.

The R7 builder applies the `screens` changes if `screens` is in the branch. The sentences from `images` and `video` may already be there if those chapters were merged first: do not add them twice.

**Locked warning boxes:** the chapter has none.

## 3. After this chapter the reader can

- Work out whether a DisplayPort link with a given rate and lane count can carry a mode.
- Say what travels on the AUX channel, and what link training does.
- Say when a passive adapter works and when an active one is needed.
- Say why a base-block timing cannot describe 4K120, and what DisplayID is.
- Say what "with Ethernet" on a cable offers, and where CEC came from.

## 4. Sections

Order after the change: `panels`, `connector`, `chroma`, `timing`, `cables`, `edid` (with `what-panel-a-offers`, then **`displayid`**), `control`, `software`, **`displayport`** (with **`dp-aux`** and **`dp-adapters`**), `mistakes`.

The pictures are the `ascii` blocks inside the drafts, built with `ASCII(...)`. Their lines count as study time.

### In `edid`: the name E-EDID

Second paragraph, directly after "The display sends EDID on the display data channel." No new ID.

<!-- draft eedid -->
VESA's standard for its layout, a base block followed by optional extension blocks, is called Enhanced EDID, or E-EDID.
<!-- /draft -->

**Claims:** the name and its expansion [SOURCE 2, 3]; base block and extensions [SOURCE 3].

### `displayid`: H3, follows `what-panel-a-offers` (after the `hdmidumps` picture, before `control`)

<!-- draft displayid -->
### DisplayID: the newer description

A detailed timing in the base block keeps the pixel clock in two bytes, counted in units of 10 kHz. Two bytes reach 65,535, so the clock stops at 655.35 MHz. The 4K120 clock is 1188 MHz: it does not fit. The CTA extension can still name that mode by number, VIC 118, as panel B does. A fast timing with no number needs another place.

VESA's DisplayID is one. It is a newer description of a display, built from data blocks. Each block says what it is and how long it is, and carries one subject: the product's name, the panel's size and own pixel count, or a timing. Version 2.0 appeared in November 2017. EDID has not gone away. DisplayID can travel inside it, as an extension block tagged 70 in hexadecimal, so a source reads it the same way.

```python run
print(65535 * 10 / 1000)
```
```text out
655.35
```

The picture comes from a third dump, panel C, constructed like the others. Its base block prefers 4K60. A DisplayID extension adds a 4K timing at 120 Hz, and counts its 1188 MHz clock in kilohertz, in three bytes. `edid-decode --check` passed it.

```ascii
panel C, constructed          pixel clock    clock field
block 0, base       4K60       594.000 MHz   2 bytes x 10 kHz
block 1, tag 0x70   4K120     1188.000 MHz   3 bytes x 1 kHz
```
<!-- /draft -->

**Analogy:** a printed form with a box two digits wide, against a folder of labelled cards.
**Picture:** the `ascii` block.
**Claims:** two bytes, 10 kHz units [SOURCE 5]; kHz and three bytes [SOURCE 5]; data blocks and 2.0 [SOURCE 4]; tag 0x70 [SOURCE 5]; 655.35 and both clocks of panel C [TESTED].

### In `control`: AV.link, then HDMI Ethernet Channel

Two paragraphs between the first paragraph (ends "manufacturers use their own names.") and the HDCP paragraph. No new ID.

<!-- draft avlink -->
The idea behind CEC is older than HDMI. CEC is based on AV.link, the control protocol of SCART, a connector of older televisions. HDMI gives it one pin. It carries short commands, such as turn on or play, and it is very slow: the Linux documentation puts it at no more than 36 bytes a second.
<!-- /draft -->

<!-- draft hec -->
Some cable names end in "with Ethernet". That is HDMI Ethernet Channel (HEC): a network link of up to 100 Mb/s inside the HDMI cable, added in HDMI 1.4 along with those cable names. Both devices must support it; a cable cannot give it to devices that lack it. HDMI Licensing's cable page still listed it on 28 December 2026, for Standard, High Speed and Premium High Speed cables. Its entries for the two Ultra cables do not mention it. Check both devices' specifications before you count on it. eARC, above, uses the two pins that HEC and ARC were given.
<!-- /draft -->

**Analogy:** an empty conduit between two houses is no use if neither has a telephone.
**Picture:** none.
**Claims:** AV.link, SCART, 36 bytes [SOURCE 23]; one pin [SOURCE 23]; commands [SOURCE 22]; HEC, 1.4, 100 Mb/s [SOURCE 20]; both devices and the cable entries [SOURCE 21]; the two pins [SOURCE 24]. Whether HEC and eARC can run at once, and whether Ultra High Speed and Ultra96 cables carry HEC, are [UNVERIFIED] and are not printed.

### In `software`: the sentence about DisplayPort

Replace "DisplayPort is a different link, and a Mac may use it instead of HDMI." with exactly:

> [DisplayPort](#hdmi/displayport), the next section, is a different link, and a Mac may use it instead of HDMI.

### `displayport`: H2, follows `software`

<!-- draft displayport -->
## DisplayPort: the picture in packets

DisplayPort is the other common link to a screen. VESA, which also wrote E-EDID, publishes it. It comes as its own socket, as the smaller Mini DisplayPort, and inside USB-C. A version of it, embedded DisplayPort, connects the panel inside most laptops. Much of this chapter still applies: the screen describes itself with EDID or DisplayID, a hot plug wire announces it, and the link must be fast enough for the mode.

The difference is in how the picture travels. HDMI's TMDS mode sends a clock on its own pair, and pixels in step with it. DisplayPort has no clock pair. The clock is folded into the data, and everything goes in packets: pixels, sound, and a description of the frame's size and blanking. The pairs that carry them are the **main link**. It runs one way, from source to display, on one, two or four **lanes**. A lane is one differential pair.

```ascii
SOURCE ===== main link: 1, 2 or 4 lanes, one way =====> DISPLAY
       <---- AUX: slow, both ways --------------------->
       <---- hot plug: one wire -------------------------
```

A lane runs at one of a few fixed **link rates**, whatever the mode needs. Room that the picture does not use is filled with padding.

| Rate name | Gbit/s per lane | Coding | Data on four lanes, Gbit/s | Arrived with |
| --- | --- | --- | --- | --- |
| RBR | 1.62 | 8b/10b | 5.18 | 1.1a or earlier |
| HBR | 2.7 | 8b/10b | 8.64 | 1.1a or earlier |
| HBR2 | 5.4 | 8b/10b | 17.28 | 1.2, 2010 |
| HBR3 | 8.1 | 8b/10b | 25.92 | 1.3, 2014 |
| UHBR10 | 10 | 128b/132b | 38.68 | 2.0, 2019 |
| UHBR13.5 | 13.5 | 128b/132b | 52.22 | 2.0, 2019 |
| UHBR20 | 20 | 128b/132b | 77.37 | 2.0, 2019 |

Coding costs something, as it does in TMDS. With 8b/10b, 80% of the bits carry data. The ultra-high rates, UHBR, use 128b/132b and lose far less: the last three rows include error correction, so 96.7% of the bits are data.

To see whether a mode fits, multiply the pixel clock by the bits per pixel, and compare that with the data the lanes carry. The clocks are the ones in [the timing section](#hdmi/timing).

```python run
for name, clock, bpp in [("4K60 8-bit", 594, 24), ("4K60 10-bit", 594, 30), ("4K120 8-bit", 1188, 24)]:
    print(name, round(clock * bpp / 1000, 3))
for rate in (5.4, 8.1):
    print(rate, "on 4 lanes:", round(4 * rate * 8 / 10, 2))
```
```text out
4K60 8-bit 14.256
4K60 10-bit 17.82
4K120 8-bit 28.512
5.4 on 4 lanes: 17.28
8.1 on 4 lanes: 25.92
```

4K60 in 10-bit colour needs 17.82, a little more than four lanes of HBR2 give. Four lanes of HBR3 carry it.

Those clocks come from the television list. A computer monitor may ask for **reduced blanking**, which spends less time outside the picture: one such 4K60 timing has a clock of 522.614 MHz instead of 594. A mode can also fit with fewer colour samples ([4:2:0](#hdmi/chroma)), or with **Display Stream Compression** (DSC). DSC squeezes the picture before sending it, by up to about 3 to 1. VESA calls the result visually lossless: a typical viewer would in most cases see no difference. DisplayPort 1.4 added it in 2016.

The newest version that VESA's DisplayPort site named on 28 December 2026 was 2.1b, announced in January 2025. As with HDMI, a version number is not a feature list: a 2.1b device need not offer any UHBR rate. Cables are named by rate. A certified DP40 cable carries up to UHBR10 on four lanes, a DP80 cable up to UHBR20.

Because the link carries packets, one connector can carry more than one picture: with **Multi-Stream Transport** (MST), added in 1.2, several screens share the one link, through a hub or through a monitor that passes streams on. **Adaptive-Sync**, in DisplayPort since 1.2a, does the job of [VRR](#hdmi/control) by stretching the blanking, within limits, until the next frame is ready. [HDCP](#hdmi/control) protects this link as it protects HDMI.
<!-- /draft -->

**Analogy:** a conveyor belt that runs at set speeds, with parcels on it and empty trays where there is nothing to send.
**Picture:** the `ascii` block.
**Claims:** publisher [SOURCE 1, 3]; connectors [SOURCE 14, 15]; embedded use [SOURCE 15]; no clock pair, packets [SOURCE 12, 16]; lanes, one direction, sound and frame description [SOURCE 6]; padding, implied by [SOURCE 6]; rate codes [SOURCE 7]; RBR and HBR in 1.1a or earlier [SOURCE 7]; HBR2 and the date of 1.2 [SOURCE 6]; HBR3 [SOURCE 11]; UHBR and 77.37 [SOURCE 10, 13]; 96.7% with error correction [SOURCE 8]; DSC [SOURCE 10, 12]; 2.1b [SOURCE 10, 15]; cables [SOURCE 14]; MST [SOURCE 6, 10, 12]; Adaptive-Sync [SOURCE 10, 19]; HDCP [SOURCE 10]; arithmetic [TESTED]. Whether macOS uses MST is [UNVERIFIED] and is not printed.

### `dp-aux`: H3, follows `displayport`

<!-- draft dp-aux -->
### AUX, hot plug and link training

Beside the main link runs one more pair, the **AUX channel**. It is slow, about 1 Mbit/s, and it works in both directions, one at a time. The source starts every exchange, and a message carries at most 16 bytes of data. HDMI has a display data channel for EDID; DisplayPort reads the same EDID with messages on AUX.

AUX also reads the **DPCD** (DisplayPort Configuration Data), a table of numbered registers in the display, where it states what its receiver can do. Address 0 holds the table's revision, address 1 the highest link rate and address 2 the highest lane count. For the rate, the byte 06 means 1.62 Gbit/s, 0A means 2.7, 14 means 5.4 and 1E means 8.1, all written in hexadecimal. UHBR rates are listed elsewhere in the table. In the lane byte, the low five bits are the count.

The hot plug wire has two messages. It rises when the display is ready to answer. Later, a short pulse on it means: something changed, read me again.

Before a picture can be shown, the two ends **train** the link.

1. The source reads the EDID and the DPCD.
2. It picks a lane count and a rate that both ends have and that are enough for the mode.
3. It sends known patterns down the lanes.
4. The display reports on each lane over AUX: has it recovered the timing, and can it undo what the cable did to the signal? It can ask for a stronger or differently shaped signal.
5. If a lane still fails, the source can try a lower rate or fewer lanes, and train again.

```ascii
SOURCE                                 DISPLAY
  |---- AUX: read EDID and DPCD --------->|
  |==== lanes: training patterns ========>|
  |<--- AUX: status of each lane ---------|
  |==== lanes: the picture ==============>|
```

So a poor cable may give a smaller mode, or no picture, although the EDID read perfectly. The slow pair and the fast lanes fail separately.
<!-- /draft -->

**Analogy:** two people on a building site agree on a quiet telephone line how loudly to shout across the yard, then try it.
**Picture:** the `ascii` block.
**Claims:** AUX speed, direction, 16 bytes, hot plug and pulse [SOURCE 6]; 16 bytes [SOURCE 7]; EDID over AUX, DPCD [SOURCE 6, 7]; addresses and codes [SOURCE 7]; report and signal adjustment [SOURCE 8]; lower rate or lanes, shown by one Linux driver [SOURCE 9].

### `dp-adapters`: H3, follows `dp-aux`

<!-- draft dp-adapters -->
### Adapters and USB-C

A DisplayPort source often has to drive an HDMI screen. Two kinds of adapter do it.

Many DisplayPort sockets are **dual-mode**, written DP++. Such a socket detects an HDMI adapter and stops speaking DisplayPort. It sends TMDS instead, three lanes as data and one as the clock, and its AUX pins act as the display data channel. The adapter has little to do but change voltage levels. It is called **passive**, although it has electronics, powered from the socket. Its limits are TMDS limits. The first kind, type 1, stops at a 165 MHz TMDS clock: enough for 1080p60, at 148.5 MHz. A type 2 adapter states its own limit in a register. The packaging should name the largest mode.

An **active** adapter receives real DisplayPort and builds a new HDMI signal with its own chip. It does not rely on DP++.

The trick lives in the DisplayPort socket, so a passive adapter works one way: from a DP++ source to an HDMI screen. An HDMI output has no second language to switch to. To feed a DisplayPort monitor from it you need an active converter that takes HDMI in and sends DisplayPort out. A converter is usually built for one direction, and may need power of its own.

```ascii
DP++ socket --TMDS--> passive adapter  --> HDMI screen
DP socket   --DP----> active adapter   --> HDMI screen
HDMI output --TMDS--> active converter --> DisplayPort screen
```

USB-C can carry DisplayPort in **Alternate Mode**. The port hands some or all of its four fast lane pairs to DisplayPort, and other pins carry AUX and hot plug. With four lanes for the picture, USB data falls back to USB 2.0. With two, fast USB data runs alongside, and the picture has half the link; a dock may choose that. A USB-C socket need not offer the mode at all. An adapter from USB-C to HDMI is a converter, so look at the modes it promises. The connector and its power belong to [Hardware](#hardware/usb). Thunderbolt and USB4 carry DisplayPort too, wrapped inside their own link.
<!-- /draft -->

**Analogy:** a bilingual clerk. With one, a visitor needs only a signpost; without, an interpreter.
**Picture:** the `ascii` block.
**Claims:** detection [SOURCE 10]; TMDS lanes, AUX as display data channel, level shifting [SOURCE 18]; power from the plug [SOURCE 10]; type 1 and type 2 [SOURCE 17]; conversion devices [SOURCE 11, 7]; HDMI-to-DisplayPort converter, active, one direction, power, shown by one product [SOURCE 25]; USB-C [SOURCE 16]; USB-C to HDMI adapters are protocol converters [SOURCE 10, 16]; Thunderbolt and USB4 [SOURCE 14, 15]; 148.5 MHz [TESTED]. That an HDMI output cannot send DisplayPort is inferred from [SOURCE 17, 18, 25].

### Additions to `mistakes`, the summary and the goals

<!-- draft mistakes -->
- Comparing a link rate with a mode without taking off the coding.
- Taking a readable EDID as proof that the fast lanes work.
- Expecting a passive adapter to work from an HDMI output to a DisplayPort monitor.
<!-- /draft -->

Summary, a fifth sentence: "DisplayPort sends the picture as packets on up to four lanes, and a passive adapter works only from a DP++ source to HDMI." Goal: "Say whether a DisplayPort link can carry a mode, and what a passive adapter can do".

**Glossary terms:** DisplayID: "VESA's description of a display, made of data blocks". AUX channel: "DisplayPort's slow two-way pair, for EDID and register reads". Link training: "the exchange in which two ends settle a lane count, a rate and a signal shape that work". DP++: "a DisplayPort socket that can also send TMDS to a passive adapter".

## 5. Labs

One lab. It uses the classes of `src/ws-hdmi.js` and needs no new CSS, so `docs/ui/STYLE.md` is met. It shows "Simplified model". "Check" refuses until two controls have been changed.

### `lab-hdmi-dp-link` (widget `hdmidplink`), in `displayport` after the `run` block

**Title:** Which lanes carry this picture?
**Controls:** mode (4K30, 4K60, 4K120); bits per colour (8, 10); lanes (1, 2, 4); rate (HBR, HBR2, HBR3, UHBR10). Start: 4K30, 8, 1, HBR.
**Evidence:** text only, no verdict.

```
Pixel clock: 594 MHz          Bits per pixel: 3 x 8 = 24
Needed: 594 x 24 = 14.256 Gbit/s
Lanes: 4 at 5.4 Gbit/s        Coding: 8b/10b, 80% is data
Carried: 4 x 5.4 x 0.8 = 17.28 Gbit/s
```

(UHBR10 prints "128b/132b with error correction, 96.7% is data".) Every control changes a line.

**Question:** A monitor asks for 4K60 at **12** bits per colour, full colour samples, with the television-list clock. Which of these links carries it uncompressed? (12 bits is not offered.)

- Four lanes of HBR3. **Right.** "594 × 36 is 21.384 Gbit/s; 25.92 is carried."
- Four lanes of HBR2: "Set four lanes of HBR2 and read what they carry. Then work out three colours of 12 bits."
- Two lanes of HBR3: "Halving the lanes halves what is carried. Compare that with 594 × 36."
- Two lanes of UHBR10: "The smaller coding loss helps, but not enough. Work out both figures."

## 6. Project

No new project. `hdmi-project` stays the chapter's one project, unchanged, with its ID and its download widget. The practice for DisplayPort is the lab, the exercises and the checkpoint.

## 7. Practice

**`hdmi-ex-dp-link`** (`py`), "Read the link, then fit the mode". Write `dp_link(dpcd)`, returning (Gbit/s per lane, lanes) from the bytes at addresses 0 to 2, and `dp_fits(dpcd, clock_mhz, bpp)`, returning True when the need is no more than the 8b/10b data of that link.

```python solution
RATES = {0x06: 1.62, 0x0A: 2.7, 0x14: 5.4, 0x1E: 8.1}

def dp_link(dpcd):
    return (RATES[dpcd[1]], dpcd[2] & 0x1F)

def dp_fits(dpcd, clock_mhz, bpp):
    rate, lanes = dp_link(dpcd)
    return clock_mhz * bpp / 1000 <= rate * lanes * 8 / 10
```
```python check
a = bytes([0x14, 0x1E, 0xC4])
b = bytes([0x12, 0x14, 0xC4])
assert dp_link(a) == (8.1, 4)
assert dp_link(b) == (5.4, 4)
assert dp_link(bytes([0x11, 0x0A, 0x82])) == (2.7, 2)
assert dp_link(bytes([0x11, 0x06, 0x81])) == (1.62, 1)
assert dp_fits(a, 594, 30) is True
assert dp_fits(b, 594, 30) is False
assert dp_fits(b, 594, 24) is True
assert dp_fits(a, 1188, 24) is False
assert dp_fits(bytes([0x14, 0x1E, 0xC2]), 594, 24) is False
assert dp_fits(b, 569, 30) is True
assert dp_fits(b, 580, 30) is False
```
```python starter
def dp_link(dpcd):
    return (0, dpcd[2])

def dp_fits(dpcd, clock_mhz, bpp):
    return True
```

Hints: "The lane byte also holds flags. Keep the low five bits." / "8 of every 10 bits are data." Why: "The raw rate overstates what the lanes can carry."

**`hdmi-ex-dp-aux`** (`think`): A Mac shows the monitor's name, but the screen stays black. Does the name prove that the main link trained? *No. The name comes from the EDID, read over AUX, a separate slow pair.* Hint: which wires carried the name?

**`hdmi-check-dp`**, "DisplayPort checkpoint" (a new checkpoint; `hdmi-check` is not touched). Right answer in italics.

1. What does AUX carry? Pixels / *Reads of EDID and DPCD* / The main link's clock / Power for the monitor. "The pixels travel on the lanes."
2. About how much data do four lanes of HBR3 carry? 32.4 / *25.92* / 48 / 18 Gbit/s. "8b/10b takes a fifth of 32.4."
3. When does a passive adapter work? In either direction / *From a DP++ source to an HDMI screen* / From an HDMI output to a DisplayPort monitor / From any DisplayPort socket. "The socket does the switching."
4. Why can a base-block timing not say 4K120 at 1188 MHz? *Its clock field stops at 655.35 MHz* / It cannot count 3840 pixels / HDCP forbids it / Only DisplayPort runs at 120 Hz. "Two bytes of 10 kHz units."
5. Two devices without HEC are joined by a cable "with Ethernet". What network do they get? *None* / 100 Mb/s / 18 Gbit/s / The eARC rate. "Both devices must support it."
6. What is CEC based on? *AV.link* / USB / The AUX channel / TMDS. "A protocol from SCART."

## 8. Build spec

**Edit:** `chapters/ch_found_hdmi.py` (sections, `ASCII` pictures, terms, goals, summary; time 175); `src/ws-hdmi.js` (`hdmidplink`).
**Create:** `test/hdmi.py`; `labs/hdmi/zxq-panel-c.bin` (from `panel_c()` in `hdmi-checks.py`, SHA-256 `5bcdf753ad63ecf87a2488355606f79319f7cb784fe9e6b61541817e69a35816`) and `edid-panel-c-check.txt`, its `edid-decode --check` output. They are the record behind the DisplayID picture, not downloads.
**Lab ID:** `lab-hdmi-dp-link`. **New heading IDs:** `displayid`, `displayport`, `dp-aux`, `dp-adapters`.
**Links out:** `#hdmi/timing`, `#hdmi/chroma`, `#hdmi/control`, `#hdmi/displayport`, `#hardware/usb` (only if `hardware` is in the branch; otherwise plain text until the lead adds it). **Links in:** `hardware.md` asks that `hardware#usb` link to the DisplayPort section: `#hdmi/displayport`.

**Lead changes:** none in `data/parts.json` or `placements.json`. After the build: `tools/study_times.py --write`, rebuild, `tools/add_v3_updates.py`, `tools/sync_docs.py`. `test/wave1.py` lists the chapter's labs; add the new ID there or leave it to `test/hdmi.py`.

`hdmi-checks.py` checks the brief before building. It demands that the new IDs are unused, so it fails once the chapter is built; do not use it as a test after that.

**Study time**, by `minutes()` in `tools/restructure.py` (words/200, code lines/6, 0.5 a run, lab 5, Python 12, thinking 5, question 1). Words and code lines are counted from the drafts above; code lines include the pictures.

| Part | Words | Code | Practice | Minutes |
| --- | --- | --- | --- | --- |
| Chapter today | | | | 135.5 |
| `edid` sentence | 19 | | | 0.1 |
| `displayid` | 188 | 4 lines, 1 run | | 2.1 |
| `control` (two paragraphs) | 157 | | | 0.8 |
| `displayport`, lab | 545 | 7 lines, 1 run | lab 5 | 9.4 |
| `dp-aux` | 302 | 5 lines | | 2.3 |
| `dp-adapters` | 318 | 3 lines | | 2.1 |
| `mistakes` | 37 | | | 0.2 |
| `hdmi-ex-dp-link` | | | 12 | 12.0 |
| `hdmi-ex-dp-aux` | | | 5 | 5.0 |
| Checkpoint, 6 questions | | | 6 | 6.0 |
| **Total** | | | | **175.5** |

The edits owned by `screens.md`, `images.md` and `video.md` add a few words each.

## 9. Open questions for Gotti

**1. Cut further?** You asked for one DisplayPort section with lanes, AUX channel and adapters; the DisplayID, E-EDID, HEC and AV.link items come from your list. The parts below go beyond that. Each can be cut alone.

| Beyond the request | Minutes | Chapter without it |
| --- | --- | --- |
| Lab: which lanes carry the mode | 5 | 170 |
| Python exercise on the same sum | 12 | 165 |
| Thinking question on AUX | 5 | 170 |
| Checkpoint, 6 questions | 6 | 170 |
| Sentences on MST, Adaptive-Sync and HDCP | 0.3 | 175 |
| Text pictures | 2.3 | 175 |
| All six | 30.7 | 145 |

Recommended: keep them. A DisplayPort section with no lab and no practice asks you only to read.

**2. Should the title become "TV, HDMI and DisplayPort"?** The default is to keep "TV and HDMI"; the ID stays `hdmi` either way. These places repeat the title:

- `chapters/ch_found_hdmi.py`: the chapter title, and the subtitle, which should then name DisplayPort. The title of `hdmi-check` may stay.
- `chapters/ch_found_04_hardware.py`: the closing link (R9 replaces it with a link to `screens`).
- `src/ws-hdmi.js`: the first-line comment.
- Generated: `dist/index.html`, `dist/toc.json`, `docs/wiki/Curriculum-and-Book-Map.md`.
- Not yet built: link text in `screens.md`, `images.md` and `hardware.md`; those builders would need the new title.
- `docs/media/PLAN.md`, the row for R4.
- Left as history: `docs/expand/plans/hdmi.md`, `docs/expand/research/hdmi.md` and its checks file.

## 10. Sources

All read 28 December 2026. DisplayPort specifications newer than E-EDID and the free list are for VESA members and were not read.

1. VESA, Free Standards. https://vesa.org/vesa-standards/
2. VESA, Adaptive-Sync Display CTS r1.1a (2023). https://vesa.org/wp-content/uploads/2023/05/Adaptive-Sync-Display-CTS-r1.1.pdf
3. VESA E-EDID Release A, Revision 2 (25 September 2006), public copy, not VESA's host. https://glenwing.github.io/docs/VESA-EEDID-A2.pdf
4. VESA, DisplayID 2.0 announcement (14 November 2017). https://vesa.org/featured-articles/vesa-rolls-out-displayid-version-2-0-standard-to-optimize-plug-and-play-connectivity-for-leading-edge-displays/
5. Linux `drm_edid.c`, `drm_edid.h`, `drm_displayid_internal.h`. https://github.com/torvalds/linux/blob/master/drivers/gpu/drm/drm_edid.c
6. VESA DisplayPort 1.2 developer conference slides (December 2010). https://www.vesa.org/wp-content/uploads/2010/12/DisplayPort-DevCon-Presentation-DP-1.2-Dec-2010-rev-2b.pdf
7. Linux `drm_dp.h`. https://github.com/torvalds/linux/blob/master/include/drm/display/drm_dp.h
8. Linux `drm_dp_helper.c`. https://github.com/torvalds/linux/blob/master/drivers/gpu/drm/display/drm_dp_helper.c
9. Linux `intel_dp_link_training.c`. https://github.com/torvalds/linux/blob/master/drivers/gpu/drm/i915/display/intel_dp_link_training.c
10. DisplayPort FAQ. https://www.displayport.org/faq/
11. VESA, DisplayPort 1.3 release (15 September 2014). https://vesa.org/uncategorized/vesa-releases-displayport-1-3-standard/
12. DisplayPort 1.4 release (1 March 2016). https://www.displayport.org/pr/vesa-publishes-displayport-standard-version-1-4/
13. VESA, DisplayPort 2.0 release (26 June 2019). https://vesa.org/press/vesa-publishes-displayport-2-0-video-standard-enabling-support-for-beyond-8k-resolutions-higher-refresh-rates-for-4k-hdr-and-virtual-reality-applications/
14. VESA, DisplayPort 2.1 release (17 October 2022). https://vesa.org/press/vesa-releases-displayport-2-1-specification/
15. VESA, DP80LL and 2.1b announcement (6 January 2025). https://vesa.org/press/vesa-to-update-displayport-2-1-with-new-active-cable-specification-for-up-to-3x-longer-dp80-cables/
16. VESA, DisplayPort Alt Mode on USB Type-C release (22 September 2014). https://vesa.org/featured-articles/vesa-brings-displayport-to-new-usb-type-c-connector/
17. Linux `drm_dp_dual_mode_helper.c`. https://github.com/torvalds/linux/blob/master/drivers/gpu/drm/display/drm_dp_dual_mode_helper.c
18. Texas Instruments SN75DP139 data sheet (revised July 2017). https://www.ti.com/lit/ds/symlink/sn75dp139.pdf
19. Linux `drm_connector.c`, "Variable refresh properties". https://github.com/torvalds/linux/blob/master/drivers/gpu/drm/drm_connector.c
20. HDMI.org, 2.1b Feature Descriptions Archive. https://www.hdmi.org/download/savefile?bucket=hdmi-web-public&fileKey=Specifications%2F1dot4_feature_archive.pdf
21. HDMI.org, cables. https://www.hdmi.org/resource/cables
22. Linux `cec.h`. https://github.com/torvalds/linux/blob/master/include/uapi/linux/cec.h
23. Linux CEC introduction. https://github.com/torvalds/linux/blob/master/Documentation/userspace-api/media/cec/cec-intro.rst
24. Lattice, HDMI 2.1 eARC. https://www.latticesemi.com/en/Solutions/Solutions/Standards/HDMI21eARC
25. StarTech HDMI2DP product page. https://www.startech.com/en-us/products/hdmi2dp

**Hosts that refused:** `www.diodes.com` (403); `support.apple.com` answered 429 for two pages. Neither was worked around.

**NOT RUN:** the lab, a book build, any Mac command, any display, cable or adapter.
