# Research brief: HDMI

This file is a research brief for a later coding agent. It is not the finished chapter. The prose uses British spelling. The arithmetic and the EDID fixture marked **TESTED** were run on the research machine. No HDMI cable, external display or logic analyser was connected. The HDMI specification itself was not downloaded; it is available to adopters. The public overview pages are cited instead.

Access date for sources fetched for this brief: **25 December 2026** (America/New_York).

This is a **new chapter**. A search of the repository found no HDMI chapter. `data/base/` has no `hdmi.json`. `data/base/files.json` is the files chapter, “Files, Folders & Permissions”, and it is not the source for this chapter.

The reader’s machine is a Mac. The chapter works from a supplied EDID fixture and from the arithmetic. An external display is optional.

---

## 1. Goals, prerequisites and position in the book

### Position

The curriculum map has no HDMI chapter. `#hardware` (chapter 034) is a placeholder. Its source says “This chapter is being written.” Do not edit that placeholder.

`#machine` (chapter 033) teaches the GPU as many simple cores. It does not teach a display link, a cable, or EDID.

`#hw-embedded` is a research brief for a different chapter, about pins and buses. This chapter does not depend on it.

Proposed place: in Hardware and Operating Systems, after `#hardware`. The reading-order number is a lead decision. The curriculum map is a lead-only file.

Proposed `needs`: `#machine`. A second need is not required. The chapter explains pixels, refresh and bandwidth from the start, and links `#machine` for the GPU.

### After this chapter the reader can

- Say that HDMI carries pixels, and often audio, from a source to a display, and that the cable, the source and the display each have a limit.
- Compute a pixel-payload rate from width, height, refresh rate and bits per pixel, and say that this rate leaves out blanking.
- Read a cable name as a bandwidth limit: High Speed up to 10.2 Gbit/s, Premium High Speed up to 18 Gbit/s, Ultra High Speed up to 48 Gbit/s, Ultra96 up to 96 Gbit/s.
- Say that FRL is the signalling used for the higher rates, and that HDMI 2.2 still requires TMDS for older devices.
- Read a 128-byte EDID block: the header, and the checksum that makes the sum of the 128 bytes a multiple of 256.
- Say that EDID is how a display describes itself, and that DisplayID is the later, modular form.
- On a Mac, find the display resolution, and say what Apple’s page says to do if a resolution change leaves no picture.
- Say why a black screen can be the cable, the port, the chosen mode, or the display, and which check comes first.

### Before this chapter

Proposed: `#machine`.

### Time and level

New chapter. Planned time: **162 minutes**, inside the 160–180 band. Project: **90 minutes**, outside that total. Level: core. The reader has met the GPU. The reader has not been assumed to own a display.

### What this chapter is not

Not a repair manual for a television. Not a guide to removing copy protection. The chapter may name HDCP as the protection a link can apply. It does not teach how to strip it, record a protected stream, or defeat a handshake. The HDCP pages were not successfully fetched for this brief, so the chapter should not describe HDCP’s steps until a source is read.

Not a DisplayPort chapter. DisplayPort is named only as a different link a Mac may use.

---

## 2. What the book already covers, and what is new

### Already covered

- `#machine`, `chapters/ch_found_02_machine.py`. The GPU is many simple cores doing the same calculation on different numbers. The chapter does not describe how those pixels leave the machine.
- `#hardware` is a placeholder. Nothing about displays is taught there yet.
- `data/base/files.json` teaches files and permissions. It does not teach EDID.
- `data/base/` was checked. It holds `files`, `css`, `http`, `devtools` and the other base chapters. It does not hold `hdmi`, `hardware` or `machine`.

### What is new

The link from the machine to the display. Pixels, refresh and the payload rate. Cable bandwidth names. TMDS and FRL, at the level of the public overview. EDID as the display’s description of itself. The Mac’s display settings and the checks when there is no picture. Supplied fixtures, so the reader does not need a display.

---

## 3. Section outline with the time budget

### Formula

Minutes = words / 200 + lines of code / 6 + 0.5 for each runnable example + 12 for a Python or JavaScript exercise + 5 for a terminal or thinking exercise + 1 for a checkpoint question + 5 for a lab. Command cards, pictures and the project count as 0.

### Mix

| Item | Count | Minutes |
| --- | ---: | ---: |
| Prose | 11,000 words | 11,000 / 200 = **55** |
| Code | 48 lines | 48 / 6 = **8** |
| Runnable examples | 4 | 4 × 0.5 = **2** |
| Labs | 8 | 8 × 5 = **40** |
| Python exercises | 2 | 2 × 12 = **24** |
| Terminal or thinking | 5 | 5 × 5 = **25** |
| Checkpoint questions | 8 | 8 × 1 = **8** |
| **Total** | | **162** |

**55 + 8 + 2 + 40 + 24 + 25 + 8 = 162 minutes.**

### Section budgets (must sum to 162)

| Section | Words | Code lines | Runnables | Labs | Py | Term | Q | Minutes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening: source, cable and display | 1,200 | 0 | 0 | 1 | 0 | 0 | 0 | 11.000 |
| Pixels, refresh and the payload rate | 1,600 | 18 | 2 | 1 | 0 | 0 | 0 | 17.000 |
| Cable names and bandwidth | 1,300 | 0 | 0 | 1 | 0 | 0 | 0 | 11.500 |
| TMDS, FRL and blanking | 1,200 | 0 | 0 | 1 | 0 | 0 | 0 | 11.000 |
| EDID and DisplayID | 1,500 | 18 | 1 | 1 | 0 | 0 | 0 | 16.000 |
| Audio on the same cable | 800 | 0 | 0 | 1 | 0 | 0 | 0 | 9.000 |
| The Mac: ports, resolution and no picture | 1,200 | 12 | 1 | 1 | 0 | 0 | 0 | 13.500 |
| When the picture is wrong | 900 | 0 | 0 | 1 | 0 | 0 | 0 | 9.500 |
| Common mistakes, See it for real, terms | 500 | 0 | 0 | 0 | 0 | 0 | 0 | 2.500 |
| Practice | 800 | 0 | 0 | 0 | 2 | 5 | 8 | 61.000 |
| **Sum** | **11,000** | **48** | **4** | **8** | **2** | **5** | **8** | **162** |

Word check: 1200+1600+1300+1200+1500+800+1200+900+500+800 = 11,000. Line check: 18+18+12 = 48.

### Chapter shape

The shape in `docs/restructure/STYLE.md`. See it for real uses System Settings and, if a display is connected, the reader’s own resolution. The project uses the supplied fixture.

---

## 4. Research notes per section, with sources

### The public HDMI overview

The URL `https://www.hdmi.org/spec/hdmi2_1` returned the HDMI 2.2 overview on 25 December 2026. That page says HDMI 2.2 is the most recent update. It lists up to 96 Gbit/s bandwidth and Fixed Rate Link. It says FRL is necessary for higher uncompressed resolutions above 4K60, and for bandwidths up to 96 Gbit/s. It says FRL replaces TMDS, and that HDMI 2.2 still requires TMDS for backwards compatibility. It says the Ultra High Speed HDMI Cable supports configurations up to 48 Gbit/s, and the Ultra96 HDMI Cable supports up to 96 Gbit/s. It names eARC, VRR and ALLM. It says the specification incorporates VESA DSC 1.2a, a visually lossless compression method. https://www.hdmi.org/spec/hdmi2_1

The cable page, accessed 25 December 2026, gives these limits:

- Standard HDMI Cable: tested for 1080i or 720p.
- High Speed HDMI Cable: up to 10.2 Gbit/s, including 4K at 30 Hz.
- Premium High Speed HDMI Cable: certified for 4K up to 18 Gbit/s, including 4K60.
- Ultra High Speed HDMI Cable: up to 48 Gbit/s, and 8K60 and 4K120.
- Ultra96 HDMI Cable: up to 96 Gbit/s.

https://www.hdmi.org/resource/cables

These are cable ratings. They are not the payload rates in the next note.

### Payload rates

**TESTED.** The teaching rate is width × height × refresh × bits per pixel. It counts the visible pixels only. It leaves out blanking, so a real link needs more than this rate.

| Mode | Bits per second | Gbit/s |
| --- | ---: | ---: |
| 1920 × 1080, 60 Hz, 24 bits | 2,985,984,000 | 2.986 |
| 1920 × 1080, 60 Hz, 30 bits | 3,732,480,000 | 3.732 |
| 3840 × 2160, 60 Hz, 24 bits | 11,943,936,000 | 11.944 |
| 3840 × 2160, 120 Hz, 24 bits | 23,887,872,000 | 23.888 |

1080p60 at 24 bits is 2.986 Gbit/s, which is under the High Speed cable’s 10.2 Gbit/s. That comparison is not a promise that a particular cable will carry a particular mode. Blanking, colour format and the devices’ own limits still apply. The chapter says so.

4K60 at 24 bits is 11.944 Gbit/s, which is over 10.2 and under 18. The High Speed cable page says that cable supports 4K at 30 Hz. The payload figure alone does not decide the cable. The chapter uses the cable page’s own mode statement, not the payload figure, to choose the cable.

### EDID and DisplayID

VESA’s DisplayID 2.0 announcement, accessed 25 December 2026, says DisplayID was launched in 2009 so that EDID could keep up with newer displays. It says EDID remains viable for lower-resolution devices, and that DisplayID can co-exist with EDID. DisplayID uses modular data blocks. https://vesa.org/featured-articles/vesa-rolls-out-displayid-version-2-0-standard-to-optimize-plug-and-play-connectivity-for-leading-edge-displays/

The base EDID block used by the fixture is 128 bytes. The fixture’s first eight bytes are `00ffffffffffff00`. That header is the usual EDID header. The brief did not download the EDID specification, so the chapter should not decode manufacturer bytes, timings or extension blocks until the coding agent reads a primary source. The lab reads the header and the checksum only.

**TESTED.** A 128-byte fixture was built for this brief. Its checksum byte is `141`. The sum of all 128 bytes is `2048`, and `2048` modulo `256` is `0`. Changing byte 56 makes the sum modulo 256 equal to `1`. The fixture is a teaching block, not a capture from a display.

### The Mac

Apple’s display-connection page, accessed 25 December 2026, says the reader should identify the Mac’s video ports. The table includes USB-C, Thunderbolt, Mini DisplayPort and HDMI. How many displays a Mac supports is in that Mac’s specifications, under Display Support or Video Support. https://support.apple.com/guide/mac-help/connect-an-external-display-mchl7c7ebe08/mac

Apple’s resolution page, accessed 25 December 2026, says the Mac uses the best resolution by default. If a resolution change leaves no picture, wait 15 seconds. If the Mac does not reset the resolution, press Esc to return to the previous resolution. https://support.apple.com/guide/mac-help/change-your-displays-resolution-mchl86d72b76/mac

**TESTED.** On the research machine, `system_profiler SPDisplaysDataType` printed nothing. `system_profiler SPThunderboltDataType` reported that no Thunderbolt hardware was found. The machine identified itself as a virtual Mac. Those results are not a reader’s Mac. The chapter does not quote them as a normal display report.

### What is simplified

The payload rate is not the line rate. The EDID lab does not decode a full display description. No cable was tested.

---

## 5. Analogy, pictures and lab specifications

### Main analogy

The display link is a pipe with three limits: the source, the cable and the display. The narrowest limit wins. Say once that the pipe also carries the display’s description back to the source.

### Pictures

Original drawings: the three limits; a frame of pixels with the blanking the payload rate leaves out; the 128-byte block and its checksum; a Mac port beside a cable name. Do not copy HDMI logos.

### Accessibility rules for every lab

Offline. Keyboard. One column at about 390 px. Light and dark, state not by colour alone. Reduced motion: step buttons. Say when a number is a payload estimate.

### Lab 1 — Which limit is the narrowest (investigation)

- **Teaches:** the link is limited by the source, the cable and the display.
- **Reader controls:** set each limit; ask for 4K60.
- **On screen:** which limit refuses the mode.
- **Rules:** if the cable is a High Speed cable, the cable page’s own statement applies: that cable supports 4K at 30 Hz, not 4K60. A Premium High Speed cable is the one the cable page certifies for 4K60 up to 18 Gbit/s.
- **Failure to discover:** choose the cable from the payload figure alone and ignore the cable page.
- **Sketch:** three limit cards.
- **Simplified:** one mode, three limits.

### Lab 2 — Count the payload (build)

- **Teaches:** the payload rate is width × height × refresh × bits per pixel.
- **Reader controls:** enter 1920, 1080, 60 and 24.
- **On screen:** bits per second and Gbit/s.
- **Rules:** the result is `2985984000` bits per second, which is `2.986` Gbit/s. An answer that uses 30 bits gives `3.732` Gbit/s. The lab labels both as payload rates that leave out blanking.
- **Failure to discover:** multiply width by height and forget the refresh rate.
- **Sketch:** four fields and the rate.
- **Simplified:** visible pixels only. The arithmetic was run for this brief.

### Lab 3 — Read the cable name (adjust)

- **Teaches:** the cable name is a bandwidth limit.
- **Reader controls:** pick a cable name; read the limit.
- **On screen:** the limit from the cable page.
- **Rules:** High Speed is up to `10.2` Gbit/s. Premium High Speed is up to `18` Gbit/s. Ultra High Speed is up to `48` Gbit/s. Ultra96 is up to `96` Gbit/s.
- **Failure to discover:** treat every HDMI cable as able to carry 4K60.
- **Sketch:** cable cards.
- **Simplified:** the five names in section 4. Automotive cables are named and not labbed.

### Lab 4 — Why the payload is not the whole link (step-through)

- **Teaches:** blanking means the link carries more than the visible pixels.
- **Reader controls:** step through a frame; add a blanking interval; compare the two rates.
- **On screen:** the payload rate and a higher line rate.
- **Rules:** the payload for 1080p60 at 24 bits stays `2.986` Gbit/s. Any blanking the reader adds makes the line rate higher. The lab does not claim a measured HDMI line rate.
- **Failure to discover:** treat `2.986` Gbit/s as the cable’s required rating.
- **Sketch:** a frame with a blanking band.
- **Simplified:** one blanking amount, chosen by the lab and labelled as a teaching amount.

### Lab 5 — The EDID header and checksum (investigation)

- **Teaches:** a base EDID block is 128 bytes, and the checksum covers the whole block.
- **Reader controls:** open the fixture; change one byte; recompute the sum.
- **On screen:** the header, the length, the checksum byte and the sum modulo 256.
- **Rules:** the fixture is 128 bytes. The header is `00ffffffffffff00`. The checksum byte is `141`. The sum of all 128 bytes is `2048`, and that sum modulo 256 is `0`. Changing byte 56 makes the sum modulo 256 equal to `1`.
- **Failure to discover:** check only the header and accept a block whose sum is not a multiple of 256.
- **Sketch:** byte row and the sum.
- **Simplified:** header and checksum only. The fixture was built for this brief.

### Lab 6 — Audio on the same cable (investigation)

- **Teaches:** HDMI can carry audio with the picture, and eARC is a return path with its own cable note.
- **Reader controls:** send picture only, or picture and audio; choose ARC or eARC.
- **On screen:** what the cable page says the cable is certified for.
- **Rules:** the cable page says both Ultra cables are designed to support eARC. It says eARC with a Standard or High Speed cable that has Ethernet might be possible, and that those cables are not certified for eARC. The overview says eARC is not defined to be backwards compatible with ARC.
- **Failure to discover:** assume any HDMI cable is certified for eARC.
- **Sketch:** picture path and return path.
- **Simplified:** the cable page’s certification sentence. No audio device was tested.

### Lab 7 — The Mac has no picture (step-through)

- **Teaches:** a resolution change can blank the screen, and Apple’s page gives the recovery.
- **Reader controls:** choose an unsupported resolution; wait; press Esc.
- **On screen:** the blank screen and the recovered resolution.
- **Rules:** Apple’s page says to wait 15 seconds. If the Mac does not reset the resolution, press Esc to return to the previous resolution. The lab is a model of that page. It does not change the research machine’s display.
- **Failure to discover:** restart at once and skip the 15-second wait and Esc.
- **Sketch:** display card and a timer.
- **Simplified:** the recovery steps on Apple’s page.

### Lab 8 — No picture, in order (investigation)

- **Teaches:** the first checks are power, cable, port and the Mac’s own display support.
- **Reader controls:** mark the display off, the cable loose, the wrong port, or a Mac that does not support that display count.
- **On screen:** the check that fails.
- **Rules:** Apple’s page lists these checks: the display is on, the cable is seated in the correct port, the cable and adapter are the right ones, and the Mac’s specifications list the display support. Detect Displays is behind the Option key in Displays settings.
- **Failure to discover:** change the resolution first, while the cable is unplugged.
- **Sketch:** four check cards.
- **Simplified:** the checks on Apple’s connection page. No display was connected on the research machine.

Eight labs. Kinds: investigation, build, step-through, adjust.

---

## 6. Exercises and checkpoint questions with answers

### Python exercise A — The payload rate

**Task.** `payload_gbps(width, height, refresh, bits)` returns the payload rate in Gbit/s, rounded to three decimal places. It multiplies the four numbers and divides by `1_000_000_000`.

**Starter.** Return `width * height * bits / 1_000_000_000`. That omits the refresh rate. For 1920, 1080, 60 and 24 it returns `0.050`, not `2.986`.

**Hint.** The refresh rate is a count of frames each second. It belongs in the product.

**Solution sketch.** Return `round(width * height * refresh * bits / 1_000_000_000, 3)`.

**Why.** The rate the labs use is the visible-pixel payload. The rounding matches the table in section 4.

**Check values, written here and tested by the script.** `payload_gbps(1920, 1080, 60, 24)` is `2.986`. `payload_gbps(1920, 1080, 60, 30)` is `3.732`. `payload_gbps(3840, 2160, 60, 24)` is `11.944`. `payload_gbps(3840, 2160, 120, 24)` is `23.888`.

### Python exercise B — The EDID checksum

**Task.** `edid_ok(block)` returns true only if `block` has 128 bytes and the sum of those bytes modulo 256 is 0.

**Starter.** Return true if the first eight bytes are the header. The check fails when byte 56 has been changed and the header is untouched.

**Hint.** The checksum is about the sum of every byte, including the checksum byte.

**Solution sketch.** Return `len(block) == 128 and sum(block) % 256 == 0`.

**Why.** Lab 5’s fixture has sum `2048`. The changed block does not.

**Check values.** The fixture sum is `2048` and `edid_ok` is true. After byte 56 is changed, the sum modulo 256 is `1` and `edid_ok` is false. A 127-byte block is false.

### Thinking 1

**Task.** 1080p60 at 24 bits has a payload of 2.986 Gbit/s. Does that prove a High Speed cable will carry the mode?

**Answer.** No. The payload leaves out blanking, and the cable, the source and the display each have their own limits.

### Thinking 2

**Task.** The cable page says a High Speed cable supports 4K at 30 Hz. A reader wants 4K60. Which cable does that page certify for 4K60?

**Answer.** Premium High Speed HDMI Cable, certified for 4K up to 18 Gbit/s, including 4K60.

### Thinking 3

**Task.** An EDID block has the right header, and the sum of its 128 bytes modulo 256 is 1. Is the block intact?

**Answer.** No. The sum must be a multiple of 256.

### Thinking 4

**Task.** A resolution change leaves the Mac with no picture. What does Apple’s page say to do first?

**Answer.** Wait 15 seconds. If the Mac does not reset the resolution, press Esc.

### Thinking 5

**Task.** The display is dark and the cable is unplugged. Should the first step be a new resolution?

**Answer.** No. Apple’s page starts with the display being on and the cable seated in the correct port.

### Checkpoint

1. **What three parts each limit an HDMI link?** The source, the cable and the display.
2. **What does the payload rate in this chapter leave out?** Blanking.
3. **What is the High Speed HDMI Cable’s bandwidth on the cable page?** Up to 10.2 Gbit/s.
4. **What does FRL replace, and what does HDMI 2.2 still require?** FRL replaces TMDS. HDMI 2.2 still requires TMDS for older devices.
5. **How long is the base EDID block in this chapter’s fixture?** 128 bytes.
6. **What must the sum of those 128 bytes be?** A multiple of 256.
7. **Where does Apple say to look up how many displays a Mac supports?** The Mac’s specifications, under Display Support or Video Support.
8. **If a resolution change leaves no picture, how long does Apple’s page say to wait?** 15 seconds.

---

## 7. The project

**Question.** Can this source, cable and display carry the mode the reader wants, and is the supplied EDID block intact?

**Level.** Core.  
**Time.** 90 minutes.  
**Needs.** This chapter. An external display is optional.

### Files to ship

- The 128-byte EDID fixture and its hash.
- A note of the payload rate for the chosen mode, labelled as a payload that leaves out blanking.
- The cable name and the limit from the cable page.
- If a display is connected, the resolution System Settings shows. If not, a statement that the offline fixture was used.

### Loop

1. **Question.** Write the question above.
2. **Collect.** Hash the fixture. Compute the payload. Read the cable name.
3. **Inspect.** Check the header and the checksum. Say which limit is the narrowest.
4. **Explain.** Say what the payload does not prove, and what the checksum does not prove about the rest of the block.
5. **Report.** The question, the numbers, the cable limit, the checksum, and the limits.

### Rubric

The report does not claim a measured cable test. It does not describe a way around copy protection.

### Offline route

The fixture and the arithmetic. No display required. The Mac steps are still taught.

### iTERMiNAL

`system_profiler` is taught as a command the reader can run. The research machine’s empty display report is not the expected result on a reader’s Mac.

---

## 8. Risks, disputed points and anything you could not verify

### Checked on the research machine

| Item | What happened | Consequence |
| --- | --- | --- |
| Payload rates | 1080p60 at 24 bits gave 2,985,984,000 bits per second, 2.986 Gbit/s. The other three rows of the table were computed the same way. | Lab 2 and Python A use those values. The check script reads them from this brief. |
| EDID fixture | 128 bytes, header `00ffffffffffff00`, checksum byte `141`, sum `2048`. Changing byte 56 made the sum modulo 256 equal to `1`. | Lab 5 and Python B use those values. |
| Display profiler | `system_profiler SPDisplaysDataType` printed nothing. No Thunderbolt hardware was found. | Do not treat this virtual Mac as a display example. |

### Could not verify

| Item | What happened | Consequence |
| --- | --- | --- |
| The HDMI specification | Not downloaded. Adopter access is required. | Cite the public overview only. |
| A real cable or display | None was connected. | Cable limits come from the cable page. |
| EDID field layout beyond the header and checksum | The specification was not read. | Do not decode timings or manufacturer bytes yet. |
| HDCP | The HDCP page fetched for this brief returned 404. | Name HDCP only if the coding agent reads a source. Do not teach removal. |
| A reader’s Mac display report | Not available on this virtual machine. | See it for real stays a reader step. |

### Risks

- A payload rate can be mistaken for a cable rating. The labs keep the two apart.
- EDID decoding can grow into a specification dump. The first chapter reads the header and the checksum.
- Copy-protection material can turn into a circumvention guide. The chapter stops at the name, and only after a source is read.

### Easy to oversimplify

- “Any HDMI cable carries 4K60.” False. The cable page gives different limits.
- “2.986 Gbit/s is the cable rating this mode needs.” False. That number leaves out blanking.
- “A correct header means the EDID is intact.” False without the checksum.
- “A black screen means the display is broken.” False. Apple’s page checks the cable, the port and the resolution first.

---

## 9. Handoff to the coding agent

Do not choose file names, lab IDs or widget structure. This is a new chapter. Proposed ID: `hdmi`. The lead decides the ID if it should differ.

### Decisions already made

1. New chapter, not an expansion.
2. Proposed place: after `#hardware`. Do not edit the hardware placeholder.
3. Proposed need: `#machine`.
4. Project: 90 minutes. Offline route required.
5. Planned time: 162 minutes.
6. No copy-protection circumvention.

### Still open

The chapter ID, the reading-order number, and whether the lead wants DisplayPort in the same chapter. This brief covers HDMI only.

### Deliverables

1. **Chapter shell** in the book’s shape, with the sections in the time table.
2. **Labs 1 to 8**, offline, with the rules above.
3. **Python A and B**, five thinking exercises, eight checkpoint questions.
4. **Project**, 90 minutes, using the fixture.
5. **Time recount** to 160–180. The plan is 162.
6. **Links** to `#machine` and `#hardware`.

### Dependencies

- 2 after the sections they test.
- 4 after EDID and the cable section.
- 5 last.

---

*End of brief. HDMI only.*
