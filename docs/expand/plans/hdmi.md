# Build plan: TV and HDMI

This plan is for a new chapter. Gotti approved it on 26 December 2026, with the changes in that approval. The chapter may now be built from this plan. This file is a build plan. It is not chapter text.

Brief: `docs/expand/research/hdmi.md`. Checks: `docs/expand/research/hdmi-checks.py`. The brief is unverified in places. Every claim the chapter prints is rechecked against the cited source or a real run on the day of writing. Do not invent decoder output, display reports, or cable measurements.

`#hardware` stays the placeholder. Do not edit it, fill it, merge it or remove it. Do not edit `data/base/computers.json` or `chapters/ch_found_04_hardware.py`.

Note, 28 December 2026: the rule not to write `hardware` is replaced. `docs/media/PLAN.md`, decision 1, lets agents write it.

## Identity

| Item | Value |
| --- | --- |
| ID | `hdmi`. Gotti confirmed this ID on 26 December 2026. |
| Title | TV and HDMI |
| Part | Hardware and Operating Systems (`found`) |
| Place | After `#hardware`, before `#hw-embedded`. Hardware is currently followed by `hw-embedded`. |
| Proposed file number | Between `0350` (`hardware`) and `0355` (`hw-embedded`). The lead chooses the number when placing the chapter. |
| Level | core |
| Planned time | 172 minutes. Recount after the text exists. Stay inside 160–180. |
| Project time | 90 minutes, stated on the project, outside the 172. |

Proposed `needs`: `#machine`. `#hardware` is not a `needs` slot. `#hw-embedded` is a later chapter about pins and buses. This chapter does not depend on it.

The lead places the chapter in `data/placements.json`. The lead updates the Next link of `#hardware`, which now names `#hw-embedded`, so that it names `#hdmi`. The chapter’s own Next link names `#hw-embedded`. The reading-order number is a lead decision. The curriculum map, `data/placements.json` and `docs/restructure/BLUEPRINT.md` are lead-only files.

## What the reader can do

- Say that an LCD television lights the picture with a backlight, and that an OLED pixel makes its own light.
- Say what 4:4:4, 4:2:2 and 4:2:0 mean, and that CTA-861 halves the pixel rate for YCbCr 4:2:0.
- Name PQ and HLG as the two HDR methods in ITU-R BT.2100, and read those names from an EDID HDR block.
- Say that HDR10 uses static metadata and 10-bit colour, and that HDR10+ and Dolby Vision use dynamic metadata.
- Compute the pixel clock from the total timing, and the TMDS rate from that clock, 24-bit colour and 8b/10b encoding.
- Say why 4K60 at 8-bit 4:4:4 needs a cable rated for 18 Gbit/s: the totals are 4400 × 2250, the pixel clock is 594 MHz, and the TMDS rate is 17.82 Gbit/s. The same totals at 30 Hz give 8.91 Gbit/s.
- Say that 4K120 is not a TMDS mode. TMDS stops at 600 MHz, or 18 Gbit/s. Compute the FRL figure with AMD’s 16b/18b formula, and name what that formula leaves out.
- Read a cable name as a bandwidth limit, and say that an HDMI version number is not a feature list.
- Name the connector’s data lanes, the DDC, hot plug detect and the CEC pin.
- Decode a supplied EDID: the header, both checksums, the preferred timing, the short video descriptors, the 4:2:0 list, the maximum TMDS clock, the HDR block and the HDMI Forum block.
- Name CEC, ARC, eARC and VRR, and say what HDCP does.
- Say that a smart television runs software that can be updated, separately from the panel and the cable, and that Picture Mode, Game Mode and an input setting can change what the set does with an HDMI signal.
- On a Mac, find the display resolution, and say what Apple’s page says to do if a resolution change leaves no picture.

The taught path needs no HDMI cable and no television. The constructed dumps and the arithmetic are enough. A television is optional.

## What this chapter does not do

- No repair manual for a television.
- DisplayPort gets one sentence and no lesson. That sentence may say a Mac may use DisplayPort as a different link.
- No menus for one television brand. Samsung and LG pages are examples. Menus differ by model.
- HDCP is explained from Digital Content Protection’s pages: what it protects, and that it is copy protection of the link, not DRM. The chapter does not teach a bypass, a handshake to defeat, key extraction, key handling, stripping, or recording a protected stream. A lab, an exercise or the project that asks for any of those fails the plan.
- No claim that the two constructed dumps are two ports of one television, or the same port with Input Signal Plus off and on. The Samsung sample files are not shipped.
- No claim that a measured television, cable or Mac display was tested for this book.
- Do not edit `#hardware`.

## Sections

The shape is the one in `docs/restructure/STYLE.md`. See it for real uses System Settings and, if a television is connected, the reader’s own resolution. The project uses the constructed dump.

| Section ID | Heading | Labs |
| --- | --- | --- |
| `opening` | The television and the link | `lab-hdmi-limit` |
| `panels` | LCD, backlight and OLED | `lab-hdmi-panel` |
| `chroma` | Chroma subsampling and HDR | `lab-hdmi-chroma` |
| `timing` | Timing, the pixel clock and 18 Gbit/s | `lab-hdmi-rate`, `lab-hdmi-frl` |
| `cables` | Cables and HDMI version limits | `lab-hdmi-cable` |
| `edid` | EDID, CTA-861 and a real dump | `lab-hdmi-edid`, `lab-hdmi-range` |
| `control` | CEC, ARC, eARC, VRR and HDCP | `lab-hdmi-return` |
| `software` | Smart-television software and the Mac | `lab-hdmi-settings` |
| `mistakes` | Common mistakes | |
| `practice` | Practice | |
| `real` | See it for real | |
| `terms` | Key terms and what comes next | |

Ten labs. That is above the minimum of seven. The brief specified nine labs and a time table that already counted two labs in the EDID section. This plan keeps the brief’s nine and adds `lab-hdmi-range`, so the 24–120 Hz trap is a checked lab of its own. The IDs in this table are proposed. They stay as written only after Gotti approves this plan.

Each lab works offline in the page. Keyboard, one column near 390 px, light and dark, state not by colour alone, step buttons when motion is reduced. Each lab shows its simplified-model note once. The lab shows the evidence and hides only the answer. No lab box can be answered by copying a line from the evidence. Ask what the evidence means, what caused it, or what to do next. For a why or what-next question, use choices with believable wrong options, and give each option its own message. Use a typed box only for a number, a name, or another short value. The Check result sits directly under the button and is on screen after Check. Long listings scroll in their own box and have their own names. A wrong answer says which box is wrong and where to look. Letter case, a leading `0x`, spaces in a hex byte, and the common unit spellings named below are accepted. The answer is not printed before Check, and it is not printed inside the lab text.

A lab does not pretend to have measured a television, a cable or this machine’s display.

### Lab rules shared by the arithmetic labs

- The visible-pixel payload of 4K60 at 24 bits is 11.944 Gbit/s. It is not the cable rate.
- The TMDS rate uses the totals and 30 line bits per pixel. 4K60 at 8-bit 4:4:4 is 17.82 Gbit/s. 4K30 is 8.91 Gbit/s.
- 4K120 has no TMDS rate in this chapter. A box that asks for a TMDS rate of 4K120 accepts only `not TMDS`.
- The FRL figures are AMD’s simple formula: 32.076 Gbit/s at 8 bits and 40.095 Gbit/s at 10 bits. Say that the formula leaves out blanking repeat count, FEC, FRL packet overhead, audio and metadata.
- Say when a number is the visible-pixel payload, when it is the TMDS rate, and when it is the FRL figure.

## Time

Formula in `tools/restructure.py`: words / 200 + code lines / 6 + 0.5 per runnable + 12 per Python or JavaScript exercise + 5 per terminal or thinking exercise + 1 per checkpoint question + 5 per lab. Command cards, pictures and the project count 0. `art` counts 0. A poster would count 1; this chapter has none.

### Mix

| Item | Count | Minutes |
| --- | ---: | ---: |
| Prose | 11,000 words | 11,000 / 200 = 55 |
| Code | 48 lines | 48 / 6 = 8 |
| Runnable examples | 4 | 4 × 0.5 = 2 |
| Labs | 10 | 10 × 5 = 50 |
| Python exercises | 2 | 2 × 12 = 24 |
| Terminal or thinking | 5 | 5 × 5 = 25 |
| Checkpoint questions | 8 | 8 × 1 = 8 |
| Command cards, pictures, project | | 0 |
| **Total** | | **172** |

55 + 8 + 2 + 50 + 24 + 25 + 8 = 172.

The earlier plan used 12,600 words and 180 minutes, which left no room. Cutting the prose to 11,000 words gives 172 minutes.

### Section budgets

| Section | Words | Code lines | Runnables | Labs | Py | Term | Q | Minutes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening: the television and the link | 1,200 | 0 | 0 | 1 | 0 | 0 | 0 | 11 |
| Panels: LCD, backlight and OLED | 1,000 | 0 | 0 | 1 | 0 | 0 | 0 | 10 |
| Chroma subsampling and HDR | 1,400 | 12 | 1 | 1 | 0 | 0 | 0 | 14.5 |
| Timing, the pixel clock and 18 Gbit/s | 1,400 | 18 | 2 | 2 | 0 | 0 | 0 | 21 |
| Cables and HDMI version limits | 1,000 | 0 | 0 | 1 | 0 | 0 | 0 | 10 |
| EDID, CTA-861 and a constructed dump | 1,600 | 18 | 1 | 2 | 0 | 0 | 0 | 21.5 |
| CEC, ARC, eARC, VRR and HDCP | 1,200 | 0 | 0 | 1 | 0 | 0 | 0 | 11 |
| Smart-television software and the Mac | 900 | 0 | 0 | 1 | 0 | 0 | 0 | 9.5 |
| Common mistakes, See it for real, terms | 500 | 0 | 0 | 0 | 0 | 0 | 0 | 2.5 |
| Practice | 800 | 0 | 0 | 0 | 2 | 5 | 8 | 61 |
| **Sum** | **11,000** | **48** | **4** | **10** | **2** | **5** | **8** | **172** |

Word check: 1200 + 1000 + 1400 + 1400 + 1000 + 1600 + 1200 + 900 + 500 + 800 = 11,000.

Line check: 12 + 18 + 18 = 48.

Row arithmetic:

- Opening: 1200 / 200 + 5 = 6 + 5 = 11.
- Panels: 1000 / 200 + 5 = 5 + 5 = 10.
- Chroma: 1400 / 200 + 12 / 6 + 0.5 + 5 = 7 + 2 + 0.5 + 5 = 14.5.
- Timing: 1400 / 200 + 18 / 6 + 1 + 10 = 7 + 3 + 1 + 10 = 21.
- Cables: 1000 / 200 + 5 = 5 + 5 = 10.
- EDID: 1600 / 200 + 18 / 6 + 0.5 + 10 = 8 + 3 + 0.5 + 10 = 21.5.
- Control: 1200 / 200 + 5 = 6 + 5 = 11.
- Software: 900 / 200 + 5 = 4.5 + 5 = 9.5.
- Mistakes, See it for real, terms: 500 / 200 = 2.5.
- Practice: 800 / 200 + 24 + 25 + 8 = 4 + 24 + 25 + 8 = 61.

11 + 10 + 14.5 + 21 + 10 + 21.5 + 11 + 9.5 + 2.5 + 61 = 172.

`python3.12 docs/expand/research/hdmi-checks.py` printed `all checks passed` on this machine, including the brief’s time table. After the chapter text exists, recount with `tools/restructure.py`. If the recount leaves the 160–180 band, propose a split. Do not add a lab or an exercise only to buy minutes.

The runnables are the TMDS arithmetic, the 30 Hz repeat, the 4:2:0 half-rate, and one checksum walk of the constructed dump. They are examples the reader can run. They are not a substitute for a captured `edid-decode` listing.

## Labs

### Lab 1 — `lab-hdmi-limit` — Which limit is the narrowest

Kind: investigation.

Evidence the reader sees: three limit cards for the source, the cable and the television; the asked mode, 4K60 at 8-bit 4:4:4; the TMDS rate 17.82 Gbit/s; the visible-pixel payload 11.944 Gbit/s, labelled as the payload and not as the cable rate. The cable card shows High Speed, up to 10.2 Gbit/s. The television card shows the constructed dump’s maximum TMDS clock, 300 MHz. The lab also shows the conversion: 300 MHz × 30 bits = 9.0 Gbit/s, because 8-bit 4:4:4 sends 24 bits and 8b/10b encoding sends 30 bits for those 24.

Question: which limit is the narrowest? Both the cable and the television refuse 17.82 Gbit/s. Only the television is the narrowest, because 9.0 Gbit/s is lower than 10.2 Gbit/s. The narrowest limit is a choice. The converted television rate may stay a typed number.

Choices, the narrowest limit. Correct: the television. Wrong: the cable. Message: “The cable stops at 10.2 Gbit/s. The television stops at 9.0 Gbit/s. Both refuse 17.82.” Wrong: both, because both refuse 17.82. Message: “Both refuse the mode. The narrowest limit is the lower one.”

Answer: the television. 300 MHz × 30 = 9,000 Mbit/s, which is 9.0 Gbit/s.

Wrong-answer messages:

- If the reader names the cable as the narrowest: “The narrowest box is the lower limit. The cable stops at 10.2 Gbit/s. The television stops at 9.0 Gbit/s. Both refuse 17.82.”
- If the reader names the visible-pixel payload as the rate: “The payload box is the visible pixels only. Look at the TMDS rate, which uses the totals and the encoding.”
- If the reader treats 300 MHz as 300 Gbit/s: “The television box is a clock, not a cable rating. Multiply 300 MHz by 30 bits.”

Accepts: `television`, `TV`, `the television`, `sink`. `cable`, `High Speed` and `both` fail as the narrowest limit. `9.0`, `9.0 Gbit/s` and `9 Gbit/s` are accepted for the converted television limit. Case does not matter. `11.944` is not accepted as the cable rate.

The page test checks that the narrowest answer is the television, that `cable` and `both` fail, and that the lab shows `300 MHz × 30 bits = 9.0 Gbit/s`.

### Lab 2 — `lab-hdmi-panel` — LCD or OLED

Kind: investigation.

Evidence the reader sees: two panel cards. The LCD card has a backlight and a shutter. The OLED card has pixels that emit. Controls: choose LCD or OLED; turn a pixel black; switch the backlight off.

Answer: on the LCD card a black pixel still depends on the backlight, and switching the backlight off darkens the panel. On the OLED card a black pixel can be switched off, and there is no backlight to switch.

Wrong-answer messages:

- If the reader marks an “LED” television as a panel whose pixels make their own light: “The panel box is the pixel, not the marketing name. Look at whether a backlight is still required.”
- If the reader says an LCD pixel makes its own light: “The LCD box is the shutter. Look at the backlight card.”
- If the reader says an OLED pixel needs the backlight to go black: “The OLED box is the pixel that can be switched off. Look at the OLED card.”

Accepts: `LCD`, `lcd`, `backlight`; `OLED`, `oled`, `emissive` after the chapter has introduced that word; `no` and `yes` for the two yes-or-no boxes. The lab does not ask for a response-time figure. LG’s 1 ms and 10 ms figures stay out of the lab.

### Lab 3 — `lab-hdmi-chroma` — Chroma changes the rate

Kind: adjust.

Evidence the reader sees: 4K60 at 8 bits; a 4:4:4 card and a 4:2:0 card; the pixel clock used for the rate; the TMDS rate. The supplied dump’s lists: the ordinary video data block, and the YCbCr 4:2:0 video data block, which lists VIC 97.

Answer: 4:4:4 uses 594 MHz and 17.82 Gbit/s. 4:2:0 uses 297 MHz and 8.91 Gbit/s. VIC 97 on the supplied dump is listed only in the 4:2:0 block.

Wrong-answer messages:

- If the reader keeps 594 MHz for 4:2:0: “The pixel-clock box is the rate after the CTA-861 half. Look at half of 594 MHz.”
- If the reader reads VIC 97 in the 4:2:0 block as a 4:4:4 mode: “The list box is the block that names VIC 97. Look at the YCbCr 4:2:0 video data block, not the ordinary video data block.”
- If the reader answers with 11.944: “That box is the visible-pixel payload. Look at the TMDS rate.”

Accepts: `594`, `594 MHz`, `594.000`; `297`, `297 MHz`; `17.82`, `17.82 Gbit/s`, `17.82 Gbps`; `8.91`, `8.91 Gbit/s`; `420`, `4:2:0`, `YCbCr 4:2:0`. The lab stays at 8-bit rates.

### Lab 4 — `lab-hdmi-rate` — Why 4K60 needs 18 Gbit/s

Kind: build.

Evidence the reader sees: the visible frame 3840 × 2160; the blanking that makes the totals 4400 × 2250; the refresh; the pixel clock; the TMDS rate. The same steps at 30 Hz. The payload 11.944 Gbit/s stays on screen, labelled as the visible pixels.

Answer: 4400 × 2250 × 60 = 594000000 Hz. The TMDS rate is 17.82 Gbit/s. At 30 Hz the clock is 297000000 Hz and the rate is 8.91 Gbit/s.

Wrong-answer messages:

- If the reader stops at 11.944 and says a 10.2 Gbit/s cable is enough: “The rate box is the TMDS rate. Look at the totals, then at 24-bit colour and 8b/10b encoding.”
- If the reader multiplies 3840 × 2160 × 60: “The totals box is 4400 × 2250. Look at the blanking outside the visible frame.”
- If the reader writes a 4K120 TMDS rate: “The 120 Hz box is not a TMDS mode. Look at the sentence that TMDS stops at 18 Gbit/s.”

Accepts: `594000000`, `594 000 000`, `594 MHz`; `297000000`, `297 MHz`; `17.82`, `17.82 Gbit/s`; `8.91`, `8.91 Gbit/s`. A comma as a thousands separator is accepted. `11.94` is not accepted as the TMDS rate.

### Lab 5 — `lab-hdmi-cable` — Read the cable name and the version limit

Kind: adjust.

Evidence the reader sees: the five cable names and their ratings from the cable page; a mode choice of 4K30, 4K60 or 4K120; the computed rate for that mode; whether the rate fits. 4K120 shows the 8-bit FRL figure 32.076 Gbit/s, labelled as an FRL figure, not as a TMDS rate.

Answer: High Speed is up to 10.2 Gbit/s and includes 4K at 30 Hz. Premium High Speed is up to 18 Gbit/s and includes 4K60. Ultra High Speed is up to 48 Gbit/s and includes 4K120. 32.076 is over 18 and under 48. A version number is not a feature list.

Wrong-answer messages:

- If the reader says every HDMI cable carries 4K60: “The cable box is the rating. Look at the High Speed card, which stops at 10.2 Gbit/s.”
- If the reader treats “HDMI 2.1” as a promise of 4K120: “The version box is not a feature list. Look at the cable name and at the features the product lists.”
- If the reader calls 32.076 a TMDS rate: “The 4K120 box is an FRL figure. Look at the label on that rate.”

Accepts: the five official cable names, with or without “HDMI Cable”; `10.2`, `10.2 Gbit/s`; `18`, `18 Gbit/s`; `48`, `48 Gbit/s`; `96`, `96 Gbit/s` for Ultra96. `4K30` fits High Speed. `4K60` at 8-bit 4:4:4 does not. `4K120` needs Ultra High Speed on this lab’s simplified rule.

### Lab 6 — `lab-hdmi-edid` — Decode the real dump

Kind: investigation.

Evidence the reader sees: the constructed 256-byte project dump, labelled as constructed for this book. The maker and product name are invented. The dump has no serial number. The Samsung sample dumps are not shipped. The reader sees both 128-byte blocks. The decoded field values stay hidden until Check. The captured `edid-decode` lines may be opened after Check.

Question: the bytes are evidence. Ask what a zero checksum remainder means, and what the preferred timing and the video lists mean for 4K60 and 4K120. Do not ask the reader to copy a decoded line that is already on screen. Those meaning questions are choices. Checksum bytes, sizes, clocks and VIC numbers may stay typed short values.

Choices, a zero remainder. Correct: the sum of the 128 bytes, including the checksum byte, is 0 modulo 256. Wrong: the checksum byte must equal the sum of the other 127 bytes, and the checksum byte is left out of the sum. Message: “The sum box is the sum of all 128 bytes, including the checksum byte.” Wrong: a zero remainder means the dump supports 4K120. Message: “The remainder checks the bytes. It does not list a mode.”

Answer: filled from the packaged `edid-decode` run on the Ubuntu 24.04 runner, after that capture exists. Until then the answer values are NOT RUN. The project dump has no HDMI Forum block. VIC 118 is absent. This lab does not decide the Forum block. That decode is the project.

Wrong-answer messages:

- If a checksum box is wrong: “The checksum box is the named block. Look at byte 127 for the base block, and at the last byte of the dump for the extension.”
- If the reader says the sum must equal the checksum byte: “The sum box is the sum of all 128 bytes, including the checksum byte. Look at whether that sum modulo 256 is 0.”
- If the reader says VIC 97 is in the ordinary list: “The VIC 97 box is the 4:2:0 list. Look at the YCbCr 4:2:0 video data block.”

Accepts: `0x62`, `62`, `62h`; `0x10`, `10`, `10h`; `10240`; `6656`; `0`; `3840x2160`, `3840 × 2160`; `30`, `30 Hz`; `297`, `297 MHz`; `95`; `97`; `300`, `300 MHz`; `SMPTE ST 2084`, `ST 2084`, `PQ`; `Hybrid Log-Gamma`, `HLG`. Case does not matter.

### Lab 7 — `lab-hdmi-range` — The range is not a mode list

Kind: investigation. This is the second EDID lab. The brief’s Lab 6 already asks whether VIC 118 is present. This lab isolates the 24–120 Hz trap, so a reader who stops at the range still has a checked question.

Evidence the reader sees: the supplied dump’s display range, `24-120 Hz`, and the video lists from Lab 6. VIC 118 is not in those lists.

Answer: the range does not mean the port supports 4K at 120 Hz. VIC 118 is absent. This why question is a choice.

Choices. Correct: no. The range is not a mode list, and VIC 118 is absent. Wrong: yes, because the range includes 120 Hz. Message: “The range box is not a mode list. Look for VIC 118 in the video data blocks.” Wrong: yes, because the HDR block names a transfer function. Message: “The HDR box is a transfer function. Look at the video lists for 4K120.”

### Lab 8 — `lab-hdmi-return` — Picture, control and return audio

Kind: step-through.

Evidence the reader sees: one cable with three uses: the picture, CEC commands, and return audio. Controls: send the picture; turn CEC on or off; choose ARC or eARC. The eARC cable note stays visible.

Answer: CEC lets devices send commands through the HDMI cable, and CEC is optional. ARC sends television audio upstream. eARC is not defined to be backwards compatible with ARC. Both Ultra cables are designed for eARC. A Standard or High Speed cable with Ethernet is not certified for eARC.

Wrong-answer messages:

- If the reader says any HDMI cable is certified for eARC: “The eARC box is the cable note. Look at which cables HDMI.org certifies for eARC.”
- If the reader says ARC and eARC are the same feature: “The return-audio box names two features. Look at the sentence that eARC is not defined to be backwards compatible with ARC.”
- If the reader says CEC is required on every HDMI product: “The CEC box is optional. Look at the archived HDMI FAQ sentence.”

Accepts: `CEC`, `Consumer Electronics Control`; `optional`; `ARC`, `Audio Return Channel`; `eARC`, `EARC`, `Enhanced Audio Return Channel`; `not backwards compatible`, `not backward compatible`. The lab does not ask for a pin number. If a later sentence names pin 13 for CEC or pin 19 for hot plug, those numbers come from the cited public pages, not from the adopter pin table.

### Lab 9 — `lab-hdmi-frl` — The FRL figure and what the formula leaves out

Kind: build.

Evidence the reader sees: the formula pixel clock × bits × 3 × 18/16; a bits control of 8 and then 10; the omitted list. This lab does not use the supplied dump.

Answer: 1188 × 8 × 3 × 18/16 = 32.076 Gbit/s. 1188 × 10 × 3 × 18/16 = 40.095 Gbit/s. The formula leaves out blanking repeat count, FEC, FRL packet overhead, audio and metadata. The simple formula is not proof that 10-bit 4K120 fits in 40 Gbit/s.

Wrong-answer messages:

- If the reader answers with a TMDS rate: “The rate box is an FRL figure. Look at 16/18 encoding, not 8b/10b.”
- If the reader says 40.095 proves 10-bit 4K120 fits in 40 Gbit/s: “The fit box is not decided by the simple formula. Look at the omitted list.”
- The fit question is a choice. Correct: the simple formula does not prove that 10-bit 4K120 fits in 40 Gbit/s. Wrong: 40.095 is under 48, so it fits an Ultra High Speed cable. Message: “The fit box is not decided by the simple formula. Look at the omitted list.” Wrong: a TMDS rate decides the fit. Message: “The rate box is an FRL figure. Look at 16/18 encoding, not 8b/10b.”
- If the reader uses 594 MHz: “The clock box is the 4K120 pixel clock. Look at 1188 MHz.”

Accepts: `32.076`, `32.076 Gbit/s`; `40.095`, `40.095 Gbit/s`; each omitted item by its common name: `repeat count`, `blanking repeat count`, `FEC`, `packet overhead`, `audio`, `metadata`. A TMDS answer fails.

### Lab 10 — `lab-hdmi-settings` — Software, picture mode and the input setting

Kind: investigation.

Evidence the reader sees: four supplied support notes, quoted from the cited pages, not from a live television menu. The notes cover a software update, Game Mode, Picture Mode and Input Signal Plus.

Answer: a software update, Game Mode, Picture Mode and Input Signal Plus belong to the television software and its menus, not to the panel type and not to the cable rating. Input Signal Plus is an input setting, turned on for one HDMI port on the cited Samsung page. The lab does not claim that the setting rewrote the supplied EDID.

Wrong-answer messages:

- If the reader marks Input Signal Plus as a cable rating: “The Input Signal Plus box is an input setting. Look at the Samsung connection note, which names one HDMI port.”
- If the reader treats a missing 4K mode as a panel fault: “The missing-mode box can be the input setting or the software. Look at the four notes before you name the panel.”
- If the reader says the two sample dumps prove the setting: “The dump box is not a capture of that setting. Look at the note that the two dumps were not shown to be the same port.”

Accepts: `software`, `television software`, `TV software`; `input setting`, `Input Signal Plus`, `UHD HDMI Color`; `picture mode`, `Picture Mode`; `Game Mode`. `cable` and `panel` fail for Input Signal Plus.

The why question for a missing 4K mode is a choice. Correct: the input setting or the television software can hide the mode. Wrong: the panel type. Message: “Look at the four notes before you name the panel.” Wrong: the cable rating. Message: “The notes name a software update, Game Mode, Picture Mode and Input Signal Plus. They do not name the cable.” Input Signal Plus itself may stay a typed short name.

## Practice

| ID | Kind |
| --- | --- |
| `hdmi-ex-rate` | Python: `tmds_gbps` and `frl_gbps` |
| `hdmi-ex-mode` | Python: `mode_support` |
| `hdmi-ex-payload` | Thinking: the visible-pixel payload does not choose the cable |
| `hdmi-ex-range` | Thinking: 24–120 Hz is not 4K120 |
| `hdmi-ex-hdr` | Thinking: an HDR block is not 4K120 |
| `hdmi-ex-earc` | Thinking: ARC is not eARC |
| `hdmi-ex-mac` | Thinking: no picture after a resolution change |
| `hdmi-check` | Checkpoint, eight questions |
| `hdmi-project` | Project: Why won't this TV show 4K at 120 Hz with HDR? |

Each exercise has a starter that fails, a solution that passes, and a hint that does not write the answer. The task does not write the answer either.

### Python exercise A — `hdmi-ex-rate`

`tmds_gbps(htotal, vtotal, refresh)` returns the 8-bit TMDS rate in Gbit/s, rounded to two decimal places, and only when that rate is at most 18. It multiplies the totals by the refresh rate and by 30, then divides by `1_000_000_000`. If the result would be over 18, it returns `"not TMDS"`. `frl_gbps(pixel_clock_mhz, bits)` returns AMD’s FRL figure, rounded to three decimal places: pixel clock in MHz × bits × 3 × 18/16, divided by 1000.

The starter always uses the TMDS formula. For refresh 120 the starter returns a TMDS rate. That mode is not TMDS. A payload starter that returns 11.94 for refresh 60 also fails.

Check values, recalculated on this machine: `tmds_gbps(4400, 2250, 60)` is `17.82`. `tmds_gbps(4400, 2250, 30)` is `8.91`. `tmds_gbps(4400, 2250, 120)` is `not TMDS`. `frl_gbps(1188, 8)` is `32.076`. `frl_gbps(1188, 10)` is `40.095`.

### Python exercise B — `hdmi-ex-mode`

`mode_support(edid, vic)` reads a 256-byte EDID. It returns `video` if the ordinary CTA video data block lists that VIC, `420` if only the YCbCr 4:2:0 video data block lists it, and `absent` otherwise. The low 7 bits of a short video descriptor are the VIC.

The starter searches only the ordinary video data block. For VIC 97 on the constructed project dump, the starter returns `absent`, not `420`.

Check values are confirmed against the constructed dumps after those files exist. The project dump lists VIC 97 only in the 4:2:0 block, and does not list VIC 118. The comparison dump lists VIC 118. Do not reuse the Samsung sample check values.

### Thinking exercises

1. The visible-pixel payload for 4K60 at 24 bits is 11.944 Gbit/s. Does that prove a High Speed cable, rated up to 10.2 Gbit/s, will carry 4K60? Answer: no. The TMDS rate is 17.82 Gbit/s.
2. The supplied dump’s range limits say 24–120 Hz. Does that mean the port supports 4K at 120 Hz? Answer: no. VIC 118 is absent.
3. The supplied dump’s HDR block lists SMPTE ST 2084. Does that mean the port will show 4K at 120 Hz with HDR? Answer: no. The project still has to decode the HDMI Forum block.
4. A television supports ARC. Does that mean it supports eARC? Answer: no. eARC is not defined to be backwards compatible with ARC.
5. A resolution change leaves the Mac with no picture. What does Apple’s page say to do first? Answer: wait 15 seconds. If the Mac does not reset the resolution, press Esc.

### Checkpoint

1. Where does an LCD get the light for the picture? From the backlight. The liquid crystals pass or block that light.
2. What does CTA-861 say happens to the pixel rate for YCbCr 4:2:0? The pixel rate is reduced by half.
3. What are the total timings and the pixel clock for 4K60 in the CTA table used here? 4400 × 2250, and 594 MHz.
4. What TMDS rate does 4K60 at 8-bit 4:4:4 give, and what does 4K30 give? 17.82 Gbit/s, and 8.91 Gbit/s. 4K120 is not a TMDS mode.
5. Which cable does the cable page certify for 4K60 up to 18 Gbit/s? Premium High Speed HDMI Cable.
6. On the supplied dump, where is VIC 97 listed? Only in the YCbCr 4:2:0 video data block.
7. What does HDCP do, according to Digital Content Protection? It protects digital pictures, programmes and audio against unauthorised interception and copying on the link to the display.
8. If a resolution change leaves no picture, how long does Apple’s page say to wait? 15 seconds.

HDCP stays a “what it does” question. The checkpoint does not ask how a handshake works.

## The project

**Question.** Why won't this TV show 4K at 120 Hz with HDR?

**Level.** Core. **Time.** 90 minutes. **Needs.** This chapter. A television is optional.

### Files to ship

Do not ship `samsung-q800t-hdmi2.0` or `samsung-q800t-hdmi2.1`, now or later. Ship:

- the constructed project dump and the constructed comparison dump, each 256 bytes, each with an invented maker and product name, and with no serial number;
- the SHA-256 of each constructed file, recorded after the file is written;
- a note that 4K120 is not a TMDS mode, and the FRL figures 32.076 Gbit/s for 8-bit and 40.095 Gbit/s for 10-bit, with the list of what that formula leaves out;
- the captured `edid-decode` listing of each constructed dump, from the packaged decoder on an Ubuntu 24.04 runner.

Each download works from `file://` and keeps its exact name and hash. The files are 256 bytes. They are not stored compressed.

### Full offline route

A television is optional. No cable is required. The reader can finish from the supplied files and the arithmetic.

1. **Question.** Write the question above.
2. **Collect.** Hash the project dump. Confirm 256 bytes. Check both checksums. Decode both blocks, from the captured listing or with `edid-decode` if it is installed. Compute the 8-bit and 10-bit FRL figures.
3. **Inspect.** Say whether VIC 118 is listed, what the TMDS clock is, whether an HDMI Forum block is present, and what FRL code that block carries. Do the same decode on the comparison dump.
4. **Explain.** On the constructed project dump, there is no HDMI Forum block, so the dump offers no FRL. The constructed comparison dump has one. The Forum rate and the decoder line come from the Ubuntu 24.04 capture. Until that capture exists, those lines are NOT RUN. Say why HDR support does not answer the question, why the range 24–120 Hz does not either, and why the two dumps must not be assumed to be two ports. Input Signal Plus is a setting that can change a port, and that change was not captured here.
5. **Report.** The question, the decoded fields, the Forum result, the FRL figures, the cable limit, and the limits of the dumps. The report does not claim a measured television test. It does not describe a way around copy protection. It does not treat the comparison dump as the project dump.

If `edid-decode` is not installed, the offline route uses the captured listing shipped with the dump. The chapter still teaches the command. It does not invent a listing.

The constructed comparison dump lists VIC 118 and carries an HDMI Forum block. Its exact clocks and decoder lines come from the Ubuntu 24.04 capture. Until that capture exists, those lines are NOT RUN. The project reads both clocks and does not treat 300 MHz as the whole story once a Forum block is present.

The Samsung sample files, including `samsung-q800t-hdmi2.1-game`, are not project files.

### Rubric

Pass: the project dump is hashed, both blocks are decoded, VIC 118 is reported absent on the project dump, the missing Forum block is reported, the comparison dump is decoded and kept separate, the FRL figures are the 8-bit and 10-bit figures, and the report states what was not tested. Fail: a measured television test is claimed; a way around copy protection is described; the comparison dump is treated as the project dump; decoder output is invented.

### iTerminal

`edid-decode` is the command that prints the decode. `system_profiler SPDisplaysDataType` is a command the reader can run. On this virtual Mac, that command printed nothing. That empty report is not the expected result on a reader’s Mac. See it for real stays a reader step.

## Licence check before shipping the sample dumps

Read on 26 December 2026.

### What was read

- v4l-utils repository `COPYING`, from the GitHub mirror `gjasny/v4l-utils` and from `https://git.linuxtv.org/v4l-utils.git/plain/COPYING` through the WebFetch tool. The file is the GNU General Public License, version 2, June 1991. The live `plain` URL returned a bot-check page to `curl`. The WebFetch copy and the mirror copy agree that the repository-wide notice is GPL version 2.
- v4l-utils `README`, through WebFetch of the live tree in an earlier search of the GitHub mirror page. The utilities note says most code is GPL unless otherwise stated, and that `edid-decode` uses the MIT licence. The GitHub mirror page for `gjasny/v4l-utils` shows the same `README` sentences.
- `utils/edid-decode/LICENSE` in the cloned mirror and at `https://raw.githubusercontent.com/gjasny/v4l-utils/master/utils/edid-decode/LICENSE`. The file is the MIT licence. Copyright lines: `Copyright 2006-2012 Red Hat, Inc.` and `Copyright 2018-2024 Cisco Systems, Inc. and/or its affiliates. All rights reserved.` The permission covers “this software and associated documentation files”. The notice must be included in all copies or substantial portions of the Software.
- Source files `edid-decode.cpp`, `parse-base-block.cpp` and `parse-cta-block.cpp` begin with `SPDX-License-Identifier: MIT`.
- `utils/edid-decode/README`. It says new sample EDIDs must be real EDIDs read from real hardware. It describes the naming of files in the `data` directory. It does not state a licence for those files.
- The `data` directory listing. The live tree lists `samsung-q800t-hdmi2.0`, `samsung-q800t-hdmi2.1` and `samsung-q800t-hdmi2.1-game`, each 256 bytes. The directory has no `LICENSE`, no `README` and no `COPYING`. The GitHub contents listing of `utils/edid-decode/data` has 126 files and no licence or readme name.
- The two sample files themselves, downloaded from the GitHub mirror. Each is 256 bytes of EDID. Neither file contains a copyright line or a licence notice. The live `git.linuxtv.org` `plain` download of those two files returned a bot-check page to `curl`. The mirror files match the brief’s SHA-256 values.

### Finding

The v4l-utils repository as a whole carries GPL version 2. The `edid-decode` tool carries MIT, in its own `LICENSE` and in the SPDX lines of its source files.

The sample dumps do not carry a licence of their own. The MIT text covers the software and associated documentation files. A raw EDID read from a television is neither the decoder source nor a documentation file written by the decoder authors. The `data` directory note does not say that the MIT licence, or any other licence, covers the samples. Who captured `samsung-q800t-hdmi2.0` and `samsung-q800t-hdmi2.1`, and under what permission, was not stated in the files read here.

The licence question is open. The dumps are not treated as cleared for this MIT book.

### What the chapter ships

Do not ship `samsung-q800t-hdmi2.0` or `samsung-q800t-hdmi2.1`, now or later.

Ship two 256-byte teaching dumps constructed for this book, labelled in the file note, the lab and the project:

`constructed for this book, not a capture made for this book, and not a copy of the edid-decode sample`

Each constructed dump uses an invented maker and product name, not Samsung’s, and no serial number. Each keeps the teaching fields the labs need: a valid header, both checksums, a preferred timing, the VIC lists the exercise checks, the HDR static metadata names, the maximum TMDS clock of 300 MHz on the project dump, and, on the comparison dump only, an HDMI Forum block with FRL code 5. The bytes are not the published sample bytes. The SHA-256 of each constructed file is recorded after it is written. Decode both files for real with the packaged `edid-decode` on an Ubuntu 24.04 runner. Do not ship the `linuxhw/EDID` collection.

### What could not be confirmed

- A licence file or a licence sentence for the `data` directory.
- A copyright holder for the two Samsung sample files.
- That the live `git.linuxtv.org` `plain` URLs return the same bytes to `curl`. WebFetch of the directory listing succeeded. The mirror bytes match the brief’s hashes.
- That MIT’s “associated documentation files” was meant to cover the binary samples.
- The licence of any other EDID collection.

## HDCP

Digital Content Protection’s home page says HDCP protects high-value digital motion pictures, television programmes and audio against unauthorised interception and copying between a source device and a digital TV or PC. The About page says the specification provides a method for transmitting and receiving digital entertainment content to compliant displays. The FAQ says HDCP is not DRM: DRM is about the right to view the content, and HDCP secures the interface. It also says HDCP does not scramble a broadcast before the signal reaches the set-top box.

The chapter stops there. It explains what HDCP does. It does not describe keys, a handshake, a bypass, key extraction, or stripping. Those steps are forbidden in the chapter, the labs, the exercises, the project and any optional box.

## Arithmetic recalculated

Run on this machine on 26 December 2026 with `python3.12`.

| Figure | Recalculation | Brief |
| --- | --- | --- |
| 4400 × 2250 × 60 | 594000000 Hz | 594000000 Hz |
| 4400 × 2250 × 30 | 297000000 Hz | 297000000 Hz |
| 4400 × 2250 × 120 | 1188000000 Hz | 1188000000 Hz |
| 594000000 × 30 / 1e9 | 17.82 Gbit/s | 17.82 |
| 297000000 × 30 / 1e9 | 8.91 Gbit/s | 8.91 |
| 3840 × 2160 × 60 × 24 / 1e9 | 11.943936, written 11.944 | 11.944 |
| starter payload rounded to 2 places | 11.94 | the check script expects 11.94 |
| 1188 × 8 × 3 × 18/16 | 32.076 Gbit/s | 32.076 |
| 1188 × 10 × 3 × 18/16 | 40.095 Gbit/s | 40.095 |
| half of 594 MHz, then × 30 | 297 MHz and 8.91 Gbit/s | 8.91 |
| supplied dump length | 256 bytes | 256 |
| supplied dump SHA-256 | `194451a8d90a2ed97089cdfc1cfad4259ac4563328e9ddb04750c61dcb5778a4` | same |
| supplied base checksum | byte `0x62`, sum 10240, modulo 256 = 0 | same |
| supplied extension checksum | byte `0x10`, sum 6656, modulo 256 = 0 | same |
| comparison dump SHA-256 | `d0a6ea740d3c21fe015a74821d3fbfc3aa48deda083b692d6c8faa797f0d7b64` | same |
| comparison checksums | byte `0x6e`, sum 10752, modulo 256 = 0; byte `0x67`, sum 9472, modulo 256 = 0 | decoder checksums `0x6e` and `0x67` |
| Forum marker on the supplied dump | absent | absent |
| Forum byte on the comparison dump | `0x59`, high nibble 5 | FRL code 5 |

`python3.12 docs/expand/research/hdmi-checks.py` printed `all checks passed`.

The brief’s check script rejects the figure `35.64`. That figure would be a TMDS-style 1188 × 30. The chapter does not print a 4K120 TMDS rate.

## Fresh decode

`edid-decode` was not installed on this machine. `which edid-decode` found nothing. A temporary build was then made from the GitHub mirror `gjasny/v4l-utils`, directory `utils/edid-decode`, with a local stub for the non-Linux `read_edid` call and a local version string. That build is not a packaged release. Its version line is not a release number. The decode below is the output of that temporary build, run on the mirror copies of the two sample files. Those files matched the brief’s hashes.

The chapter must not paste this temporary version line. On the day of writing, decode the shipped files again and store that output. If the shipped files are the constructed stand-ins, the listing is the listing of those stand-ins.

### `samsung-q800t-hdmi2.0`

The decode confirmed the brief’s fields:

- `Manufacturer: SAM`
- `Display Product Name: 'SAMSUNG'`
- `Made in: week 1 of 2020`
- `Extension blocks: 1`
- preferred timing `DTD 1:  3840x2160   30.000000 Hz` and `297.000000 MHz`
- `Checksum: 0x62`
- `VIC  95` in the ordinary Video Data Block, and no `VIC  97` or `VIC  118` in that block
- `YCbCr 4:2:0 Video Data Block` lists `VIC  97`
- `Maximum TMDS clock: 300 MHz`
- `Vendor-Specific Data Block (HDMI), OUI 00-0C-03`
- no HDMI Forum block
- HDR block lists `SMPTE ST2084` and `Hybrid Log-Gamma`
- `Vendor-Specific Video Data Block (HDR10+), OUI 90-84-8B`
- `Monitor ranges (GTF): 24-120 Hz V, 15-135 kHz H, max dotclock 300 MHz`
- extension `Checksum: 0x10`

No Dolby Vision block was printed. The Dolby OUI bytes were absent from the file.

### `samsung-q800t-hdmi2.1`

- `Checksum: 0x6e` and `Checksum: 0x67`
- preferred timing `3840x2160   60.000000 Hz` and `594.000000 MHz`
- ordinary Video Data Block lists `VIC  97` and `VIC 118`
- `VIC 118:  3840x2160  120.000000 Hz` and `1188.000000 MHz`
- `Vendor-Specific Data Block (HDMI Forum), OUI C4-5D-D8`
- `Maximum TMDS Character Rate: 600 MHz`
- `Max Fixed Rate Link: 3 and 6 Gbps per lane on 3 lanes, 6, 8 and 10 Gbps on 4 lanes`
- `Maximum TMDS clock: 300 MHz` is still printed for the older HDMI vendor block
- range line: `24-120 Hz V, 15-255 kHz H, max dotclock 1190 MHz`
- HDR10+ block present
- no Dolby Vision block printed

The brief’s decode claims for the fields it named match this run. The brief did not claim the comparison dump’s preferred timing, its second TMDS clock, or its range dot clock. Those lines are additions for the project, not corrections of a false brief sentence.

## Claims checked

Access date for the pages fetched for this plan: 26 December 2026. The brief’s own access date was 25 December 2026.

| Claim | Result | Source |
| --- | --- | --- |
| HDMI 2.2 is the most recent update, and it lists 8K60 and 4K120 | Confirmed | https://www.hdmi.org/spec/hdmi2 |
| FRL replaces TMDS, and HDMI 2.2 still requires TMDS for backwards compatibility | Confirmed | same page, FAQ “Does FRL replace TMDS?” |
| Ultra High Speed cable up to 48 Gbit/s, described for 4K 50/60/100/120 and 8K 50/60 | Confirmed | same page, and https://www.hdmi.org/resource/cables |
| Ultra96 cable up to 96 Gbit/s | Confirmed | cable page |
| Standard cable tested for 1080i or 720p; High Speed up to 10.2 Gbit/s including 4K at 30 Hz; Premium High Speed certified for 4K up to 18 Gbit/s including 4K60, HDR and BT.2020 | Confirmed | cable page |
| HDMI 1.3 at 10.2 Gbit/s and 4K 30 fps; HDMI 2.0 at 18 Gbit/s and 4K 60 fps; HDMI 2.1 at 48 Gbit/s and 8K 60 fps; ARC in the 1.x specifications; Forum added FRL, HDR, eARC and VRR | Confirmed | https://www.hdmi.org/blog/detail/151, dated 20 December 2022 |
| Features are optional; a version number is not a feature list | Confirmed | https://www.hdmi.org/blog/detail/139, dated 6 February 2022 |
| VRR lets a gaming source deliver frames as fast as it can, which may be slower than a fixed refresh rate | Confirmed | HDMI 2.2 overview, VRR FAQ |
| Ultra HDMI cables are necessary for 4K120 and 8K60 with HDR because of the bandwidth | Confirmed | HDMI 2.2 overview, Dynamic HDR FAQ |
| The specification supports various static and dynamic HDR solutions | Confirmed | same page |
| LCD uses a backlight and a liquid-crystal shutter; OLED emits at the pixel; MiniLED can improve an LCD backlight | Confirmed | Corning display note |
| Most LED televisions are LCD; the crystals do not create the light; OLED removes the backlight and pixels can be switched off | Confirmed | LG UK OLED FAQ. The response-time figures on that page stay unused. |
| CTA’s current listing is ANSI/CTA-861-J, published October 2025 | Confirmed | CTA standards page |
| CTA-861-H: interface carries RGB and may carry YCbCr 4:4:4, 4:2:2 or 4:2:0; for 4:2:0 the pixel rate is reduced by half, along with the horizontal totals | Confirmed in the CTA-861-H text | Internet Archive copy of CTA-861-H |
| VIC 95, 97 and 118: 3840 × 2160, totals 4400 and 2250, pixel clocks 297, 594 and 1188 MHz | Confirmed in the CTA-861-H timing table | same text. Columns read: H total 4400, V total 2250, pixel clock 297.000, 594.000 and 1188.000. |
| HDR static metadata: TF_2 is PQ based on SMPTE ST 2084; TF_3 is HLG based on ITU-R BT.2100 | Confirmed in CTA-861-H | same text |
| ITU-R BT.2100-3, approved February 2025, in force, specifies HDR using PQ and HLG | Confirmed as the recommendation listing | https://www.itu.int/rec/R-REC-BT.2100-3-202502-I/en. The PDF text of PQ and HLG was not re-read for this plan. |
| HDR10 is static HDR with 10-bit colour; HDR10+ is 10-bit with dynamic metadata and defaults to HDR10; Dolby Vision is dynamic and can use up to 12-bit colour | The Dolby page body did not come through the fetch tool. A search extract of that same Dolby URL contains those sentences. Treat the extract as the check, and re-read the page on the day of writing. | https://www.dolby.com/experience/home-entertainment/articles/the-difference-between-hdr10-and-dolby-vision/ |
| Four differential pairs; TMDS uses three data channels and a clock; FRL uses the clock channel as data; DDC reads E-EDID; CEC is optional; HPD is used for link detection | Confirmed | Altera HDMI overview |
| EDID on the DDC; CEC is a single-pin bidirectional serial bus; pin 19 is hot-plug detection; HDMI 2.0 bandwidth 600 MHz; TMDS at 3 × 600 MHz is up to 18 Gbit/s and is not enough for 4K at 120 Hz | Confirmed | FeinTech connector note |
| 8-bit pixel data encoded into a 10-bit TMDS sequence; HDMI and DVI share that encoding for video data | Confirmed | LatticeECP3 HDMI/DVI reference design FPGA-RD-02139-1.6. The Lattice product page named in the brief does not itself carry that sentence. |
| AMD FRL formula and the 32.076 Gbit/s example; FRL totals 32 Gbit/s and 40 Gbit/s; repeat count in specification section 6.5 | Confirmed | AMD PG351 Clocking, release date 24 July 2026 |
| E-EDID is listed among VESA’s free standards | Confirmed | https://vesa.org/vesa-standards/ |
| Base EDID is 128 bytes; header `00 FF FF FF FF FF FF 00`; checksum at `7Fh`; sum of 128 bytes modulo 256 equal to `00h` means the contents are probably valid | Confirmed in the public copy of E-EDID Release A | https://glenwing.github.io/docs/VESA-EEDID-A2.pdf |
| edid-decode samples must be real EDIDs from real hardware; the data directory holds them | Confirmed | `utils/edid-decode/README` |
| Sample hashes, checksums, VIC lists, TMDS clock, HDR names, missing Forum block, comparison Forum line | Confirmed by byte checks and by the fresh decode | this machine |
| Max FRL rate 5 maps to 4 lanes at 10 Gbit/s | Confirmed in the Linux patch’s table | https://lists.freedesktop.org/archives/dri-devel/2020-December/292150.html. The HDMI specification table was not downloaded. |
| Input Signal Plus is turned on for one HDMI port; the page does not say the EDID changes | Confirmed | Samsung connection page ANS10003978 |
| A commenter said the only difference on the television they tested was different EDID data | Confirmed as that comment, not as a capture for this book | intel-gfx-bugs, November 2019 |
| CEC lets HDMI devices send commands; brand names include Anynet+, BRAVIA Sync and SimpLink | Confirmed | TCL support page. That page also says CEC uses pin 13. |
| Archived HDMI FAQ: CEC is optional; manufacturers use their own names | Confirmed on the archive copy | archive of the HDMI FAQ, 22 February 2018 |
| ARC sends television audio upstream to an AVR or soundbar | Confirmed | HDMI 1.4b page |
| eARC supports up to 192 kHz, 24-bit, uncompressed 5.1 and 7.1; both Ultra cables are designed for eARC; Standard or High Speed with Ethernet is not certified; eARC is not defined to be backwards compatible with ARC | Confirmed | HDMI eARC page |
| HDCP protects the link; HDCP is not DRM | Confirmed | digital-cp.com home, About and FAQ |
| Samsung software update over the internet or USB; an app in the background can grey out the update option | Confirmed | Samsung update page ANS10002051 |
| LG update over the internet or USB; do not unplug during the update; webOS version by pressing Settings or Mute three times; 2020 and later path All Settings, Support, Software Update, Check for Updates | Confirmed | LG update page |
| Picture Mode names, and Game Mode switches Picture Mode and Sound Mode to Game | Confirmed | Samsung picture page |
| Game Mode reduces input lag; the wrong HDMI port can make the option unavailable | Confirmed | Samsung Australia Game Mode page |
| Mac ports include USB-C, Thunderbolt, Mini DisplayPort and HDMI; Detect Displays is behind Option; checks include power, cable seating, cable and adapter | Confirmed | Apple connect-an-external-display page |
| Best resolution by default; if a change leaves no picture, wait 15 seconds, then press Esc | Confirmed | Apple resolution page |
| `system_profiler SPDisplaysDataType` printed nothing on this virtual Mac | Confirmed here. Not a reader’s Mac. | this machine |
| `#machine` teaches the GPU as many simple cores and does not teach a panel or EDID | Confirmed | `chapters/ch_found_02_machine.py` |
| `#hardware` is the placeholder “This chapter is being written.” | Confirmed | `chapters/ch_found_04_hardware.py`. The file was read and not edited. |
| `data/base/` has no `hdmi.json` | Confirmed | this checkout |
| Hardware is currently followed by `hw-embedded` | Confirmed | curriculum map and `data/placements.json` |

## Corrections

1. The Lattice sentence is in the HDMI/DVI reference design, not on the LatticeECP3 product page cited by the brief. Cite the reference design.
2. AMD PG351’s 32.076 Gbit/s example is 8Kp30 with a 1188 MHz pixel clock. It is not a 4K120 example. VIC 118 has the same 1188 MHz pixel clock, so the arithmetic can be reused, and the chapter must say that the worked example on AMD’s page is 8K at 30 Hz.
3. Samsung’s United States update page now says Settings, All Settings, Support, Software Update. The brief’s path “Settings, Support, Software Update” is shorter than the page fetched for this plan.
4. The brief says the Australian Game Mode page states that outdated television software can stop Game Mode from activating. That sentence was not on the Australian page fetched for this plan. The Samsung Gulf Game Mode page, updated 23 June 2026, does say the television software may be outdated. Cite the Gulf page for that sentence, or drop the sentence.
5. The comparison dump still prints `Maximum TMDS clock: 300 MHz` in the older HDMI vendor block. The 600 MHz figure is the Forum block’s `Maximum TMDS Character Rate`. The project reads both.
6. The brief’s CTA rows were read from CTA-861-H. This plan rechecked those rows in the same H text. CTA-861-J itself was not obtained. The J recheck stays open.
7. The brief left the chapter ID open for the lead. This plan proposes `hdmi` for Gotti.
8. PLAN.md places the new chapter after `#hardware`. The current next chapter is `#hw-embedded`, so the place is after `#hardware` and before `#hw-embedded`. The `hw-embedded` plan’s “before `#os-internals`” sentence is the old neighbour and is updated by the lead when this chapter is placed.
9. `#hardware` currently ends with a Next link to `#hw-embedded`. The lead changes that link. This plan does not edit the placeholder.
10. `edid-decode` was not installed. A fresh decode was run only after a temporary local build. The packaged install and its version string were not run.

## Real output to capture, and how

No HDMI cable and no television are assumed. Capture on the day of writing. Store the real output. Do not invent a line the run did not print.

| Output | How | Status for this plan |
| --- | --- | --- |
| `python3.12 docs/expand/research/hdmi-checks.py` | Run it in the checkout | Run. `all checks passed`. |
| SHA-256 of each sample file | `shasum -a 256` on the downloaded file | Run on the mirror copies. Hashes match the brief. |
| Byte checksums, VIC lists, Forum byte | The check script and an independent byte walk | Run. |
| `edid-decode` of the project dump | Install or build `edid-decode`, then decode the shipped file | Fresh decode run with a temporary local build. Packaged `edid-decode` was not installed. |
| `edid-decode` of the comparison dump | The same command | Run with the same temporary build. |
| `edid-decode --version` or the banner line | The installed tool | The temporary build printed a local version string. A packaged version was NOT RUN. |
| `system_profiler SPDisplaysDataType` | Run on this machine | Run. The command printed nothing. A reader’s Mac report is NOT RUN. |
| A television EDID captured for this book | Needs a television | NOT RUN. The published samples were not captured here. |
| Input Signal Plus off and on, from one television | Needs a television | NOT RUN. |
| A cable bandwidth measurement | Needs a cable and a link | NOT RUN. |
| A panel measurement | Needs a television | NOT RUN. |
| A television software update | Needs a television | NOT RUN. |
| CTA-861-J timing rows | Needs the J text | NOT RUN. The H rows were rechecked. |
| The HDMI adopter specification, including section 6.5 and the pin table | Adopter access | NOT RUN. |
| VESA’s own E-EDID download | VESA download | NOT RUN. The public copy was rechecked for the header and the checksum rule. |
| ITU-R BT.2100-3 PDF text | Download the free PDF | NOT RUN for this plan. The recommendation listing was read. |
| Dolby HDR10 page body through the fetch tool | Re-read the page | The fetch tool returned the title and the trademark line only. A search extract of the same URL was read. A full-page re-read on the day of writing is still required. |
| Live HDMI FAQ | The brief used an archive copy | The live FAQ was not rechecked. Prefer the current HDMI.org pages already cited for ARC, eARC and VRR. |

Capture the decode of the constructed dumps with the packaged `edid-decode` on an Ubuntu 24.04 runner. The earlier decode of the Samsung samples is plan evidence only. Those sample files are not shipped, now or later.

## Step 3 rules

1. Labs show the evidence and hide only the answer. Text outside a lab is always visible.
2. The Check result sits directly under the button and is on screen after Check. Long listings scroll in their own box and have their own names.
3. Accept reasonable answers: letter case, common names and paths. A wrong answer says which box is wrong and where to look.
4. Every download works from `file://` and keeps its exact name and hash. These dumps are 256 bytes, so they are not stored compressed.
5. Never invent output. Run it, or mark it NOT RUN.
6. No filler. Sources and “read on” dates stand in one place at the end.
7. When the chapter is added, the same commit updates the target order in `BLUEPRINT.md`, the ledger, the chapter count in the Apple test, the item count in `test/navviz.py`, closing links and glossary homes. Those files are lead work where the plan says so.
8. Tests must not depend on random values.
9. Run every step of the classic-site job locally before pushing.
10. No lab box can be answered by copying a line from the evidence. Ask what the evidence means, what caused it, or what to do next. For a why or what-next question, use choices with believable wrong options, and give each option its own message. Use a typed box only for a number, a name, or another short value.

## Links

`#machine` for the GPU. `#hardware` only as the placeholder neighbour, not as teaching. `#hw-embedded` as the next chapter. DisplayPort is one sentence and no lesson.

## Files the build would touch

The chapter builder writes `chapters/ch_found_hdmi.py`, the lab widget in `src/ws-hdmi.js`, `src/hdmi.add.css` if the widget needs its own rules, `test/hdmi.py`, and the project files under `data/hdmi/`. The lead places the chapter in `data/placements.json` after `#hardware` and before `#hw-embedded`, updates the Next link of `#hardware`, rebuilds `dist/`, and updates the generated tables. This plan does not make those edits.

## Who builds each piece, and the test

The chapter builder writes the chapter, the lab widget, the page test and the project files. The lead places the chapter, rebuilds `dist/`, and updates the generated tables. An independent reviewer compares the finished chapter with this plan and the brief. The builder does not approve the chapter.

| Piece | Built by | Proved by |
| --- | --- | --- |
| `lab-hdmi-limit` | Chapter builder, in `src/ws-hdmi.js` | `test/hdmi.py`: High Speed refuses 17.82 Gbit/s; 11.944 is rejected as the cable rate; 300 MHz is below 594 MHz |
| `lab-hdmi-panel` | Chapter builder | `test/hdmi.py`: an LCD black pixel still needs the backlight; an OLED black pixel can be switched off; “LED means the pixels emit” fails |
| `lab-hdmi-chroma` | Chapter builder | `test/hdmi.py`: 4:4:4 shows 594 MHz and 17.82; 4:2:0 shows 297 MHz and 8.91; VIC 97 read as 4:4:4 fails |
| `lab-hdmi-rate` | Chapter builder | `test/hdmi.py`: 4400 × 2250 × 60 gives 594000000 and 17.82; 30 Hz gives 8.91; stopping at 11.944 fails |
| `lab-hdmi-cable` | Chapter builder | `test/hdmi.py`: High Speed fits 4K30 and refuses 4K60 at 17.82; Ultra High Speed fits the 32.076 FRL figure; “HDMI 2.1 means 4K120” fails |
| `lab-hdmi-edid` | Chapter builder | `test/hdmi.py`: checksums, preferred timing, VIC 95, VIC 97 only as 4:2:0, VIC 118 absent, 300 MHz, PQ and HLG. The dump bytes are the shipped file |
| `lab-hdmi-range` | Chapter builder | `test/hdmi.py`: the range 24–120 Hz does not mean 4K120; VIC 118 is absent |
| `lab-hdmi-return` | Chapter builder | `test/hdmi.py`: CEC is optional; eARC is not certified on a Standard or High Speed cable with Ethernet; ARC treated as eARC fails |
| `lab-hdmi-frl` | Chapter builder | `test/hdmi.py`: 32.076 and 40.095; a TMDS answer fails; 40.095 treated as proof of a 40 Gbit/s fit fails |
| `lab-hdmi-settings` | Chapter builder | `test/hdmi.py`: Input Signal Plus is an input setting; marking it as a cable rating fails |
| `hdmi-ex-rate` | Chapter builder | `python3.12 test/blocks.py hdmi`: starter fails, solution passes |
| `hdmi-ex-mode` | Chapter builder | The same `blocks.py` run |
| `hdmi-ex-payload` | Chapter builder | Independent reviewer, against the answer in this plan. `blocks.py` does not check thinking exercises |
| `hdmi-ex-range` | Chapter builder | The same reviewer check |
| `hdmi-ex-hdr` | Chapter builder | The same reviewer check |
| `hdmi-ex-earc` | Chapter builder | The same reviewer check |
| `hdmi-ex-mac` | Chapter builder | The same reviewer check |
| `hdmi-check` | Chapter builder | Independent reviewer, eight answers against the sources in this plan |
| `hdmi-project` | Chapter builder | Independent reviewer, against the shipped dump and the rubric |
| Project dump | Chapter builder | SHA-256 matches the recorded hash. Until the licence is cleared, the file is the constructed stand-in and says so |
| Comparison dump | Chapter builder | The same hash check, and the label that it is not the project file |
| Captured `edid-decode` listing | Chapter builder, on the day of writing | The listing is the real decode of the shipped file. A missing tool leaves the listing marked NOT RUN until the decode exists |
| Download of each project file | Chapter builder, reusing the download method in `src/ws-7-pktlab.js` | A browser test checks that the bytes match the recorded hash |

`python3.12 docs/expand/research/hdmi-checks.py` proves the brief’s arithmetic and the brief’s hex. It does not prove a finished lab. After the lead rebuilds, `test/hdmi.py` proves the ten labs in the page. `test/blocks.py hdmi` proves the Python exercises.

## Sources and dates

Read on for this plan: 26 December 2026. The brief’s sources were accessed on 25 December 2026 unless a line below says otherwise.

- HDMI 2.2 overview: https://www.hdmi.org/spec/hdmi2 — 26 December 2026
- HDMI cable overview: https://www.hdmi.org/resource/cables — 26 December 2026
- HDMI 20th anniversary blog, 20 December 2022: https://www.hdmi.org/blog/detail/151 — 26 December 2026
- HDMI 2.1 feature marketing blog, 6 February 2022: https://www.hdmi.org/blog/detail/139 — 26 December 2026
- HDMI 1.4b, ARC: https://www.hdmi.org/spec/hdmi1_4b — 26 December 2026
- HDMI eARC: https://www.hdmi.org/spec2sub/enhancedaudioreturnchannel — 26 December 2026
- HDMI Alt Mode Type-C, CEC named and optional features: https://www.hdmi.org/spec/typec — 26 December 2026
- Archived HDMI FAQ, 22 February 2018: https://web.archive.org/web/20180222200543/https://www.hdmi.org/learningcenter/faq.aspx — 26 December 2026
- Corning, transmissive and emissive displays: https://www.corning.com/worldwide/en/products/display-glass/display-views-blog/What-are-transmissive-and-emissive-displays-and-how-should-we-think-about-them.html — 26 December 2026
- LG UK OLED FAQ: https://www.lg.com/uk/lg-experience/lg-lab/oled-tv-faq/ — 26 December 2026
- CTA-861-J listing, October 2025: https://www.cta.tech/standards/a-dtv-profile-for-uncompressed-high-speed-digital-interfaces/ — 26 December 2026
- CTA-861-H text: https://ia800407.us.archive.org/26/items/ansi-cta-861-h-final/ANSI-CTA-861-H-Final.pdf — 26 December 2026
- ITU-R BT.2100-3: https://www.itu.int/rec/R-REC-BT.2100-3-202502-I/en — 26 December 2026
- Dolby, HDR10 and Dolby Vision: https://www.dolby.com/experience/home-entertainment/articles/the-difference-between-hdr10-and-dolby-vision/ — 26 December 2026, body confirmed from a search extract of that URL
- Altera HDMI overview: https://docs.altera.com/r/docs/683798/23.4/hdmi-ip-user-guide/hdmi-overview — 26 December 2026
- FeinTech, the HDMI connection: https://feintech.eu/en/blogs/know-how/die-hdmi-verbindung — 26 December 2026
- LatticeECP3 HDMI/DVI reference design: https://www.latticesemi.com/api/document/download?id=38351 — 26 December 2026
- AMD PG351 Clocking, release date 24 July 2026: https://docs.amd.com/r/en-US/pg351-v-hdmi-rxss1/Clocking — 26 December 2026
- VESA free standards: https://vesa.org/vesa-standards/ — 26 December 2026
- E-EDID Release A, Revision 2, public copy: https://glenwing.github.io/docs/VESA-EEDID-A2.pdf — 26 December 2026
- v4l-utils: https://git.linuxtv.org/v4l-utils.git/ — directory listing and README read 26 December 2026
- v4l-utils mirror used for the files and the temporary build: https://github.com/gjasny/v4l-utils — 26 December 2026
- `utils/edid-decode/LICENSE`, MIT — 26 December 2026
- `utils/edid-decode/README` — 26 December 2026
- v4l-utils `COPYING`, GPL version 2 — 26 December 2026
- Linux Max FRL patch: https://lists.freedesktop.org/archives/dri-devel/2020-December/292150.html — 26 December 2026
- Samsung Input Signal Plus: https://www.samsung.com/us/support/answer/ANS10003978/ — 26 December 2026
- Intel graphics bug comment: https://lists.freedesktop.org/archives/intel-gfx-bugs/2019-November/121223.html — 26 December 2026
- TCL, CEC: https://support.tcl.com/en_US/what-is-cec-and-what-does-it-do — 26 December 2026
- Digital Content Protection: https://www.digital-cp.com/ — 26 December 2026
- Digital Content Protection, About: https://www.digital-cp.com/about_dcp — 26 December 2026
- Digital Content Protection, FAQ: https://www.digital-cp.com/faqs — 26 December 2026
- Samsung software update: https://www.samsung.com/us/support/answer/ANS10002051/ — 26 December 2026
- LG software update: https://www.lg.com/us/support/help-library/how-to-update-your-lg-tv-software-and-turn-on-automatic-updates--20155444905539 — 26 December 2026
- Samsung picture settings: https://www.samsung.com/sg/support/tv-audio-video/adjust-picture-settings-on-your-samsung-smart-tv/ — 26 December 2026
- Samsung Game Mode, Australia: https://www.samsung.com/au/support/tv-audio-video/game-mode-settings-on-your-samsung-tv/ — 26 December 2026
- Samsung Game Mode, Gulf, updated 23 June 2026: https://www.samsung.com/ae/support/tv-audio-video/game-mode-settings-on-your-samsung-tv/ — 26 December 2026
- Apple, connect an external display: https://support.apple.com/guide/mac-help/connect-an-external-display-mchl7c7ebe08/mac — 26 December 2026
- Apple, change the display resolution: https://support.apple.com/guide/mac-help/change-your-displays-resolution-mchl86d72b76/mac — 26 December 2026

## Still open

- The lead chooses the reading-order number and places the chapter.
- The constructed dumps still need their Ubuntu 24.04 `edid-decode` capture.
- CTA-861-J rows stay unread.
- Whether DisplayPort belongs in this chapter stays a lead decision. This plan covers TV and HDMI only.
