# Fresh read of `hdmi` and `ble`

Read at a400b52, in the book's order, as a student who knows only the chapters before each one. The reader wrote none of the text. Then each stop that is worth it got an exact correction.

**Result:** the figures in the text were worked out again and are right. One exercise solution has a small slip (`hdmi` finding 1), and one part of the Bluetooth capture disagrees with the text beside it (`ble` finding 1). Twelve findings in `hdmi` and eleven in `ble`, ordered by weight in each chapter. No locked box, ID, warning, printed output or picture changes.

- Every old text below stands exactly once in its file (checked by a script).
- All corrections together: `tools/chapters.py` and `tools/build.py` run, `tools/restructure.py check` finds nothing missing, and the study times stay at 175 (`hdmi`) and 145 (`ble`).
- **Watch the length of `hdmi`.** It has room for about 10 counted words before the time jumps to 180. All corrections together add 1. Finding 10 pays with 15 words, and findings 7, 8 and 11 give a few more. Leaving one of these out may push the chapter over the edge. Exercises, hints, checkpoints and the project do not count.
- The new solution of `hdmi-ex-mode` was run against its own check and against an extension with a detailed timing.
- **NOT RUN:** the browser tests (no Playwright here), and no lab was opened in a browser; the texts of the labs were read in their source.
- One point needs a look at a source before it goes in: `ble` finding 2.


## `hdmi` (`chapters/ch_found_hdmi.py`)

| No. | Section | What stopped the reader |
| --- | --- | --- |
| 1 | practice, `hdmi-ex-mode` | The exercise cannot be solved from the book |
| 2 | edid, second and third paragraph | Data blocks, “native marking” and “detailed timing” are not explained |
| 3 | timing, FRL paragraphs | The 40 Gbit/s comes from nowhere, and the figure is already above it |
| 4 | timing, first paragraph | Two steps of the main sum are missing |
| 5 | practice, `hdmi-ex-payload` | The question misses its own point |
| 6 | chroma, first and second paragraph | “Full-sample clock” before any clock is explained, and one sentence twice |
| 7 | cables, last paragraph | “The project dump” as if it had been shown, and a step that the next lab needs |
| 8 | control; chroma | Five abbreviations without their words |
| 9 | edid, first paragraph | Two dumps and a program appear without an introduction |
| 10 | connector; software, fault table | A wire that “rises”, a check nobody can make, and advice in the wrong row |
| 11 | displayid, last paragraph | “The picture” is the wrong word here |
| 12 | practice, hints and project | Hints that point at things the reader has not seen |

### hdmi 1. The exercise cannot be solved from the book

**Section:** practice, `hdmi-ex-mode`

**The words:** “Return `video` if the ordinary CTA video data block lists that VIC, `420` if only the YCbCr 4:2:0 video data block lists it”

**Why:** The function gets 256 raw bytes. Nothing in this chapter or an earlier one says where the data blocks begin and end, how a block header is built, or that the ordinary list has tag 2. The hints give only the tag 0x0E. The new text says what the solution uses, and panel A bears it out: its blocks fill bytes 4 to 25 of the extension, and byte 2 is 0x1a, or 26. The same count shows a slip in the solution: byte 2 is counted from the start of the extension, so `4 +` makes the loop read four bytes too far. With the two dumps it reads zeros there and the answers stay right; with a detailed timing after the blocks it would read that as a block.

Old:
```text
The argument is a 256-byte EDID. Return `video` if
```
New:
```text
The argument is a 256-byte EDID; its second half is the CTA extension. In that half, the data blocks begin at byte 4, and byte 2 gives the position where they end. The first byte of each block is a header: its top three bits are the tag, and its low five bits say how many bytes follow. Tag 2 is the ordinary video data block, and every byte after the header is a short video descriptor. Tag 7 is an extended tag: the next byte names the block, and the rest is its contents. For the 4:2:0 video data block that byte is 0x0E, and the contents are descriptors too. Return `video` if
```

Old:
```text
    end = 4 + (data[2] if data[2] else 127)
```
New:
```text
    end = data[2] or 127
```

Old:
```text
hints=['The extension starts at byte 128.', 'An extended tag is a block type inside the extension. A 4:2:0 video data block is an extended tag, 0x0E.']
```
New:
```text
hints=['The extension starts at byte 128.', '`header >> 5` is the tag, and `header & 0x1F` is the length. The next block starts `1 + length` bytes further on.']
```

### hdmi 2. Data blocks, “native marking” and “detailed timing” are not explained

**Section:** edid, second and third paragraph

**The words:** “A CTA-861 extension can list short video descriptors. … The low 7 bits are the VIC. Native marking is defined only for VIC 1 to 64.” / “Checksums are 0x36 and 0x77.” / “The preferred timing is the first detailed timing.”

**Why:** Low 7 bits of what? “Native marking” appears once, is not explained and is not used again. “Video data block”, “HDMI block” and “Forum block” follow without a word on data blocks. The text describes one checksum and then gives two. A detailed timing is not explained, although the DisplayID part builds on it. VESA is named here for the first time.

Old:
```text
The display sends EDID on the display data channel. VESA’s standard for its layout, a base block followed by optional extension blocks, is called Enhanced EDID, or E-EDID. The base block is 128 bytes. The header is `00 FF FF FF FF FF FF 00`. The checksum is the last byte.
```
New:
```text
VESA, a standards body for displays, calls the EDID layout Enhanced EDID, or E-EDID: a base block followed by optional extension blocks. Each block is 128 bytes, and its last byte is a checksum. The base block begins with the header `00 FF FF FF FF FF FF 00`.
```

Old:
```text
A CTA-861 extension can list short video descriptors. A VIC is a video identification code: a number that names one mode. The low 7 bits are the VIC. Native marking is defined only for VIC 1 to 64.
```
New:
```text
A CTA-861 extension holds data blocks. A video data block lists short video descriptors, one byte each. The low 7 bits of that byte are a VIC, a video identification code: a number that names one mode.
```

Old:
```text
Checksums are 0x36 and 0x77.
```
New:
```text
Its blocks have the checksums 0x36 and 0x77.
```

Old:
```text
The preferred timing is the first detailed timing.
```
New:
```text
A detailed timing gives one mode in full, with its clock and blanking. The first is the preferred timing.
```

### hdmi 3. The 40 Gbit/s comes from nowhere, and the figure is already above it

**Section:** timing, FRL paragraphs

**The words:** “The simple figure is not proof that 10-bit 4K120 fits in 40 Gbit/s.” Then: “40.095 is the 10-bit FRL figure.”

**Why:** No earlier sentence mentions a 40 Gbit/s link; the cable list goes from 18 to 48. And 40.095 is more than 40, so a reader takes it as proof that the mode does not fit. The missing step is in the older brief, docs/expand/research/hdmi.md: four lanes at 10 Gbit/s make 40, and the repeat count makes the blanking smaller, while the other parts left out add to the sum. “Blanking repeat count” says nothing to a reader without that.

Old:
```text
HDMI still requires TMDS for backwards compatibility. AMD publishes
```
New:
```text
AMD publishes
```

Old:
```text
The formula leaves out blanking repeat count, FEC (forward error correction), packet overhead, audio and metadata. The simple figure is not proof that 10-bit 4K120 fits in 40 Gbit/s.
```
New:
```text
The formula leaves out a repeat count that compresses the blanking, FEC (forward error correction), packet overhead, audio and metadata. So it cannot show whether 10-bit 4K120 fits in 40 Gbit/s, four lanes at 10.
```

Old:
```text
32.076 is the 8-bit FRL figure. 40.095 is the 10-bit FRL figure.
```
New:
```text
32.076 is the 8-bit FRL figure. 40.095, just over 40, is the 10-bit one.
```

### hdmi 4. Two steps of the main sum are missing

**Section:** timing, first paragraph

**The words:** “8-bit colour sends 24 bits.” / “TMDS stops at 600 MHz, or 18 Gbit/s, so 4K120 is not a TMDS mode.” / “594000000 is the pixel clock at 60 Hz.”

**Why:** 8 bits become 24 without the three colours. The clock of 4K120 has not been given yet, so the “so” does not follow. The program prints 594000000, and the text goes on with 594 MHz. The last sentence about 3840 × 2160 repeats what the first lines of the section say about blanking; without it the added words cost almost nothing.

Old:
```text
8-bit colour sends 24 bits.
```
New:
```text
8-bit colour sends 24 bits a pixel, 8 for each colour.
```

Old:
```text
TMDS stops at 600 MHz, or 18 Gbit/s, so 4K120 is not a TMDS mode.'
```
New:
```text
TMDS stops at 600 MHz, or 18 Gbit/s, so 4K120, with twice the clock of 4K60, is not a TMDS mode.'
```

Old:
```text
594000000 is the pixel clock at 60 Hz.
```
New:
```text
594000000 is the pixel clock at 60 Hz: 594 MHz.
```

Old:
```text
 does this sum for any picture and frame rate. A clock built from 3840 × 2160 leaves the blanking out.
```
New:
```text
 does this sum for any picture and frame rate.
```

### hdmi 5. The question misses its own point

**Section:** practice, `hdmi-ex-payload`

**The words:** “The visible-pixel payload for 4K60 at 24 bits is 11.944 Gbit/s. Does that prove a High Speed cable, rated up to 10.2 Gbit/s, will carry 4K60?”

**Why:** 11.944 is already more than 10.2, so the payload alone gives the right “No”. The reader need not see that the payload is the wrong number. With a limit between 11.944 and 17.82 the payload misleads, and the question tests what its title says.

Old:
```text
The visible-pixel payload for 4K60 at 24 bits is 11.944 Gbit/s. Does that prove a High Speed cable, rated up to 10.2 Gbit/s, will carry 4K60?
```
New:
```text
The visible-pixel payload for 4K60 at 24 bits is 11.944 Gbit/s. Suppose a cable were rated up to 12 Gbit/s. Would it carry this mode?
```

Old:
```text
hints=['Use the totals and the 30 line bits.'],
```
New:
```text
hints=['Use the totals, and the 30 bits that each pixel takes on the wire.'],
```

### hdmi 6. “Full-sample clock” before any clock is explained, and one sentence twice

**Section:** chroma, first and second paragraph

**The words:** “The timing section works out the clock.” Next paragraph: “… when the full-sample clock is above its limit. The timing section works out that clock.”

**Why:** Pixel clock and totals are explained only in the next section, so “full-sample clock” and “horizontal totals” stop a new reader. The same pointer stands twice in four sentences.

Old:
```text
and the horizontal totals are halved as well. The timing section works out the clock.'),
    P('A television can list a mode as 4:2:0 when the full-sample clock is above its limit. The timing section works out that clock.'),
```
New:
```text
and the horizontal totals are halved as well.'),
    P('A television can list a mode as 4:2:0 when the mode with all its colour samples is too fast for it. The [timing section](#hdmi/timing) explains the totals and works out both clocks.'),
```

### hdmi 7. “The project dump” as if it had been shown, and a step that the next lab needs

**Section:** cables, last paragraph

**The words:** “The next card uses a television whose maximum TMDS clock is 300 MHz. That clock is a teaching limit for the card. The project dump prints its own maximum later.”

**Why:** No dump has been shown yet. “Card” means a command card elsewhere in the book; here a picture and a lab follow. The lab needs the clock turned into Gbit/s, and the text does not say how.

Old:
```text
The next card uses a television whose maximum TMDS clock is 300 MHz. That clock is a teaching limit for the card. The project dump prints its own maximum later.
```
New:
```text
The next picture and lab use an invented television whose maximum TMDS clock is 300 MHz. To compare it with a cable, multiply it by 30 bits.
```

### hdmi 8. Five abbreviations without their words

**Section:** control; chroma

**The words:** “ARC sends television audio upstream”, “VRR lets …”, “HDCP protects …”, “HDCP is not DRM”, “PQ … and HLG”

**Why:** None of them is written out where it is first used, and “upstream” has so far meant the start of a pipe or a Git remote. “CEC was named with the connector” tells nothing, and “CEC is optional” was said there; dropping both pays for some of the words. The transfer function has its home in Digital Images, which comes earlier; one sentence with the link does the work of three.

Old:
```text
CEC was named with the connector. ARC sends television audio upstream, so a soundbar can play the television’s sound without a second audio cable. eARC supports higher-rate audio.
```
New:
```text
ARC (Audio Return Channel) sends sound back from the television, so a soundbar can play it without a second audio cable. eARC supports higher-rate audio.
```

Old:
```text
VRR lets a gaming source deliver frames as fast as it can. CEC is optional, and manufacturers use their own names.'
```
New:
```text
VRR (variable refresh rate) lets a gaming source deliver frames as fast as it can. Manufacturers use their own names for CEC.'
```

Old:
```text
P('HDCP protects digital pictures,
```
New:
```text
P('HDCP (High-bandwidth Digital Content Protection) protects digital pictures,
```

Old:
```text
Digital Content Protection says HDCP is not DRM: DRM is about the right to view the content, and HDCP secures the interface.
```
New:
```text
Its licensing body says it is not DRM (digital rights management): DRM is about the right to view the content, and HDCP secures the interface.
```

Old:
```text
in the EDID decode, and HLG.
```
New:
```text
in the EDID decode, and HLG (Hybrid Log-Gamma).
```

Old:
```text
A transfer function is the curve that maps a stored value to brightness. An HDR block in the EDID names that curve. It does not promise 4K at 120 Hz. Still pictures use [transfer functions](#images/transfer) too.
```
New:
```text
An HDR block in the EDID names a [transfer function](#images/transfer), the curve that maps a stored value to brightness. It does not promise 4K at 120 Hz.
```

### hdmi 9. Two dumps and a program appear without an introduction

**Section:** edid, first paragraph

**The words:** “The dumps were constructed for this book.” … “printed by `edid-decode` 0.1~git…”

**Why:** The section starts with “the dumps”, but the reader has only been told what a dump is. That there are two, and that `edid-decode` is a program that turns the bytes into text, has to be guessed.

Old:
```text
P('The dumps were constructed for this book.
```
New:
```text
P('This section reads two dumps, constructed for this book.
```

Old:
```text
were printed by `edid-decode` 0.1
```
New:
```text
were printed by the decoding program `edid-decode` 0.1
```

### hdmi 10. A wire that “rises”, a check nobody can make, and advice in the wrong row

**Section:** connector; software, fault table

**The words:** “Hot plug detect rises.” / “… and hot plug detect can rise.” / Wrong resolution: “On a Mac, wait 15 seconds after a change that leaves no picture.”

**Why:** What rises is not said until the AUX part much later. In the table “Where to look first”, a person with a dark television has no way to see it. The advice for a missing picture stands in the row for a wrong resolution, and the paragraph above the table has just given it.

Old:
```text
The cable is seated. Hot plug detect rises.
```
New:
```text
The cable is seated. The voltage on hot plug detect rises.
```

Old:
```text
'The cable is seated, the television is on the right input, and hot plug detect can rise. Then read whether
```
New:
```text
'The cable is seated, and the television is on the right input. Then read whether
```

Old:
```text
The source read a mode from EDID, or a setting forced another mode. On a Mac, wait 15 seconds after a change that leaves no picture.
```
New:
```text
The source read a mode from EDID, or a setting forced another mode.
```

### hdmi 11. “The picture” is the wrong word here

**Section:** displayid, last paragraph

**The words:** “The picture comes from a third dump, panel C”

**Why:** Everywhere else in this chapter a picture is what the television shows, so the sentence reads as if panel C sent one. It means the diagram below.

Old:
```text
The picture comes from a third dump, panel C, constructed
```
New:
```text
The diagram shows a third dump, panel C, constructed
```

### hdmi 12. Hints that point at things the reader has not seen

**Section:** practice, hints and project

**The words:** “not 30 line bits” / “Decode the Forum block, or its absence.” / “The eARC page separates the two features.” / “The runner decode lists …” / “Hash the project dump”

**Why:** “Line bits” is not used in the text. An absence cannot be decoded. No eARC page and no “runner decode” is shown. The project never names the file to hash.

Old:
```text
'The FRL figure uses 18/16, not 30 line bits.'
```
New:
```text
'The FRL figure uses 18/16, not the 30 bits of TMDS.'
```

Old:
```text
'Decode the Forum block, or its absence.'
```
New:
```text
'Look for an HDMI Forum block and for VIC 118.'
```

Old:
```text
'The eARC page separates the two features.'
```
New:
```text
'Look for “compatible” in the section on control and return audio.'
```

Old:
```text
'The runner decode lists VIC 97 only as 4:2:0.'
```
New:
```text
'The shipped listing shows VIC 97 only as 4:2:0.'
```

Old:
```text
Hash the project dump with `shasum -a 256`
```
New:
```text
Hash the project dump, `zxq-panel-a.bin`, with `shasum -a 256`
```

### Noticed, left alone

- Samsung's connection page and Apple's resolution page are quoted without a link, and the source list at the end covers only the DisplayPort part and the additions. The addresses are in `docs/expand/research/hdmi.md`. It does not stop a reader.
- “Maximum TMDS character rate” (panel B) is the decoder's wording for what the text calls the TMDS clock. The sentence can be followed without it.
- “0 modulo 256”: `mod` and the remainder were taught in Programming. Short, but known.
- “The answer is … not in the HDR names” in the opening is dense. The section on panel A resolves it.
- TMDS is explained but not written out. The long form would explain nothing.
- “With Ethernet” is used in the first paragraph of Control and explained two paragraphs later. Close enough.
- The DisplayPort sections read well: every new word is explained where it stands, and the analogies help.


## `ble` (`chapters/ch_wl_02_ble.py`)

| No. | Section | What stopped the reader |
| --- | --- | --- |
| 1 | ble-seq | The capture contradicts the rule beside it |
| 2 | ble-phy, paragraph after the program | Four numbers in the program have no explanation |
| 3 | a2dp | “The sound a second” reads as “the sound per second” |
| 4 | capture, paragraph before the packet list | “Adds a second time”, and “this list” before the list |
| 5 | adv | “Bonded” is used long before it is explained |
| 6 | pairing; encrypt | LTK, SKDm and SKDs are not tied to their words |
| 7 | gatt | Notify and indicate are not explained |
| 8 | weak, last paragraph | One thing, two names |
| 9 | check, and the end of the chapter | “Next” in the middle of the chapter |
| 10 | pairing; ble-ad | Two idioms |
| 11 | family, table | Inquiry and paging are only names |

### ble 1. The capture contradicts the rule beside it

**Section:** ble-seq

**The words:** “the **peripheral** (the lock) answers after exactly 150 µs” and, in connect, “once per interval the two devices meet on a channel and exchange one or more packets”

**Why:** In the packet list the lock answers 30 ms after the phone, and in the section on hopping every packet, the lock’s too, is on a new channel. The program that makes the file (tools/wireless_caps.py) moves on by 30 ms and one channel after every single packet. The chapter says that the capture is made up, but not this, so a careful reader concludes that one of the two is wrong.

Old:
```text
answers after exactly 150 µs. How do both know
```
New:
```text
answers after exactly 150 µs, on the same channel. (The made-up capture is simpler: it has one data packet for each event, so they stand 30 ms apart, each on a new channel.) How do both know
```

### ble 2. Four numbers in the program have no explanation

**Section:** ble-phy, paragraph after the program

**The words:** `return 80 + 256 + 16 + 24 + (2 + payload + 3) * 8 * s + 3 * s`

**Why:** The two lines above it follow from the picture of the packet. This one does not: 256 can be guessed (4 bytes of 8 bits, 8 symbols each), 80, 16 and 24 cannot. The text mentions “a small field” without saying that it is the 16. The sums stay as they are. The names of the parts are from the layout of the coded packet in the Core Specification, as I know it; I did not look them up, so one look is needed before this goes in.

Old:
```text
In a coded packet the receiver learns from a small field near the beginning whether S=2 or S=8 follows.
```
New:
```text
A coded packet begins with a part that always takes the same time: 80 µs of preamble, 256 of access address, 16 for a small field that says whether S=2 or S=8 follows, and 24 to close this part.
```

### ble 3. “The sound a second” reads as “the sound per second”

**Section:** a2dp

**The words:** “Those messages use one L2CAP channel and the sound a second.”

**Why:** A verb is left out, and “a second” is a unit of time in most of this section.

Old:
```text
Those messages use one L2CAP channel and the sound a second.
```
New:
```text
Those messages use one L2CAP channel, and the sound uses another.
```

### ble 4. “Adds a second time”, and “this list” before the list

**Section:** capture, paragraph before the packet list

**The words:** “On 5.0 the same list adds a second time, prints `Central` and `Peripheral` where this list prints `Master` and `Slave`”

**Why:** It reads as if version 5.0 did a sum twice. What is meant is a second column of times, as the Wi-Fi chapter explains. The list itself comes only after the paragraph.

Old:
```text
On 5.0 the same list adds a second time, prints `Central` and `Peripheral` where this list prints
```
New:
```text
On 5.0 the same list has a second column of times, prints `Central` and `Peripheral` where the list below prints
```

### ble 5. “Bonded” is used long before it is explained

**Section:** adv

**The words:** “A bonded phone recomputes the hash for every address it sees”

**Why:** Pairing comes four sections later, and there “bonding” is only a word in a bracket. Its meaning stands in the glossary alone.

Old:
```text
A bonded phone recomputes the hash
```
New:
```text
A **bonded** phone, one that stored the lock\'s keys when they paired, recomputes the hash
```

### ble 6. LTK, SKDm and SKDs are not tied to their words

**Section:** pairing; encrypt

**The words:** “a **long-term key** to re-encrypt”, later “`SK = AES-128(LTK or STK, SKD)`”; “**SKDs** and **IVs**”

**Why:** The packet list and the formula say LTK, and the text never writes it beside “long-term key”. The letters m and s come from the old names, and “IVs” looks like the plural of IV, which the next paragraph really uses.

Old:
```text
(a **long-term key** to re-encrypt
```
New:
```text
(a **long-term key (LTK)** to re-encrypt
```

Old:
```text
its halves, **SKDs** and **IVs**. Both sides
```
New:
```text
its halves, **SKDs** and **IVs** (m and s are for master and slave). Both sides
```

### ble 7. Notify and indicate are not explained

**Section:** gatt

**The words:** “(read, write, write without response, notify, indicate)”

**Why:** A notification appears in the table, the program and an exercise. That the device sends it unasked is never said, and “indicate” is never used again.

Old:
```text
(read, write, write without response, notify, indicate)
```
New:
```text
(read, write, write without response, **notify**: the device sends a new value unasked, **indicate**: the same, but the phone confirms it)
```

### ble 8. One thing, two names

**Section:** weak, last paragraph

**The words:** “with the same association models as above”

**Why:** The text, the exercise and the checkpoint say “pairing method”. The other name stands only in a table caption far above.

Old:
```text
with the same association models as above
```
New:
```text
with the same pairing methods as above
```

### ble 9. “Next” in the middle of the chapter

**Section:** check, and the end of the chapter

**The words:** “Next: the low-power mesh protocols that sit in smart homes, [Zigbee, Thread and Matter](#lowpower), which solve the same problems …”

**Why:** The practice, two checkpoints and a project are still to come. A reader who takes “Next” at its word leaves before them. The end of the chapter says “Next” again, without the reason. The reason moves there.

Old:
```text
turns these into a checklist and a method. Next: the low-power mesh protocols that sit in smart homes, [Zigbee, Thread and Matter](#lowpower), which solve the same problems with a different radio, IP networking, and a commissioning step that is even more important, because the devices are meant to stay in a house for ten years.'''
```
New:
```text
turns these into a checklist and a method.'''
```

Old:
```text
Next: [Zigbee, Thread and Matter](#lowpower).'''
```
New:
```text
Next: [Zigbee, Thread and Matter](#lowpower), the low-power mesh protocols that sit in smart homes. They solve the same problems with a different radio, IP networking, and a commissioning step that is even more important, because the devices are meant to stay in a house for ten years.'''
```

### ble 10. Two idioms

**Section:** pairing; ble-ad

**The words:** “Mark it in your head now and see below” / “a second helping”

**Why:** Both have to be translated by a reader whose first language is not English, and the first points “below” without a link.

Old:
```text
Mark it in your head now and see below what *Secure Connections* adds.
```
New:
```text
Remember it: [a later section](#ble/sc) shows what *Secure Connections* adds.
```

Old:
```text
Therefore a device may offer a second helping: a scanner sends
```
New:
```text
Therefore a device may offer 31 bytes more: a scanner sends
```

### ble 11. Inquiry and paging are only names

**Section:** family, table

**The words:** “inquiry and paging”

**Why:** They are never explained, and the Classic checkpoint offers “Inquiry broadcasts it” as an answer.

Old:
```text
A phone contains both. Most of this chapter
```
New:
```text
A phone contains both. Inquiry asks which devices are near, and paging calls one of them. Most of this chapter
```

### Noticed, left alone

- The heading says “four ways to send” and the text says three PHYs. The approved brief keeps the heading and the table, and the bracket “two codings” settles it.
- In `CONNECT_IND`, the transmit window, RxAdd and the sleep clock accuracy get no explanation. The chapter never uses them.
- CSRK and “Bluetooth SIG” are not written out. Each occurs once and nothing depends on it.
- The workbench asks for the I/O capability before the section on pairing. The hint names the field, so the question can be answered.
- The three numbered points after the tampering run, and the paragraph on the nonce, are long. They are right, and a reader who comes from the cryptography chapters can follow them.
- The packet list prints LTK before the key is explained. The list is a preview, and the reader is told how to read it.
- The project can be followed as written. Its figures were worked out again: 47 bytes, five frames, 235 bytes, 129.5 kbit/s.


## What the lead did with it

All corrections went in, with one change and one check:

- `hdmi` 3: the sentence that HDMI still requires TMDS stays, in a shorter form, because the approved text holds that fact. The time stays at 175 minutes.
- `ble` 2: the four parts were looked up in the Core Specification 5.4, Volume 6, Part B, Table 2.1: preamble 80 µs, access address 256, coding indicator 16, TERM1 24. The text is right.
