# Research brief: TV and HDMI

Note, 28 December 2026: the rule not to write `hardware` is replaced. `docs/media/PLAN.md`, decision 1, lets agents write it.

This file is a research brief for a later coding agent. It is not the finished chapter. The prose uses British spelling. The arithmetic and the EDID decode marked **TESTED** were run on the research machine. No HDMI cable, television or logic analyser was connected. The HDMI specification itself was not downloaded; it is available to adopters. The public overview pages are cited instead.

Access date for sources fetched for this brief: **25 December 2026** (America/New_York).

This is a **new chapter**. A search of the repository found no HDMI chapter and no television chapter. `data/base/` has no `hdmi.json`. `data/base/files.json` is the files chapter, “Files, Folders & Permissions”, and it is not the source for this chapter.

The chapter title is **TV and HDMI**. It covers the television panel and the HDMI link: hardware and software. The reader’s machine is a Mac. The chapter works from supplied EDID dumps and from the arithmetic. A television is optional.

---

## 1. Goals, prerequisites and position in the book

### Position

The curriculum map has no TV and HDMI chapter. `#hardware` (chapter 034) is a placeholder. Its source says “This chapter is being written.” Do not edit that placeholder.

`#machine` (chapter 033) teaches the GPU as many simple cores. It does not teach a panel, a display link, a cable, or EDID.

`#hw-embedded` is a research brief for a different chapter, about pins and buses. This chapter does not depend on it.

Proposed place: in Hardware and Operating Systems, after `#hardware`. The reading-order number is a lead decision. The curriculum map is a lead-only file.

Proposed `needs`: `#machine`. A second need is not required. The chapter explains pixels, refresh and bandwidth from the start, and links `#machine` for the GPU.

Proposed chapter ID: `hdmi`. The lead decides the ID if the title change should also change the ID. This brief keeps the file name `hdmi.md`.

### After this chapter the reader can

- Say that an LCD television lights the picture with a backlight, and that an OLED pixel makes its own light.
- Say what 4:4:4, 4:2:2 and 4:2:0 mean, and that CTA-861 halves the pixel rate for YCbCr 4:2:0.
- Name PQ and HLG as the two HDR methods in ITU-R BT.2100, and read those names from an EDID HDR block.
- Say that HDR10 uses static metadata and 10-bit colour, and that HDR10+ and Dolby Vision use dynamic metadata.
- Compute the pixel clock from the total timing, and the TMDS rate from that clock, 24-bit colour and 8b/10b encoding.
- Say why 4K60 at 8-bit 4:4:4 needs a cable rated for 18 Gbit/s: the totals are 4400 × 2250, the pixel clock is 594 MHz, and the TMDS rate is 17.82 Gbit/s. The same totals at 30 Hz give 8.91 Gbit/s.
- Say that 4K120 is not a TMDS mode. TMDS stops at 600 MHz, or 18 Gbit/s. Compute the FRL bandwidth with 16b/18b encoding.
- Read a cable name as a bandwidth limit, and say that an HDMI version number is not a feature list.
- Name the connector’s data lanes, the DDC, hot plug detect and the CEC pin.
- Decode a real EDID: the header, both checksums in hex, the preferred timing, the short video descriptors, the 4:2:0 list, the maximum TMDS clock, the HDR block and the HDMI Forum block.
- Name CEC, ARC, eARC and VRR, and say what HDCP does, without describing a way around it.
- Say that a smart television runs an operating system and firmware that can be updated, separately from the panel and the cable, and that picture mode, Game Mode and an input setting can change what the set does with an HDMI signal.
- On a Mac, find the display resolution, and say what Apple’s page says to do if a resolution change leaves no picture.

### Before this chapter

Proposed: `#machine`.

### Time and level

New chapter. Planned time: **175 minutes**, inside the 160–180 band. Project: **90 minutes**, outside that total. Level: core. The reader has met the GPU. The reader has not been assumed to own a television.

### What this chapter is not

Not a repair manual for a television. Not a guide to removing copy protection. The chapter explains what HDCP does, from Digital Content Protection’s own pages. It does not teach how to strip HDCP, record a protected stream, or defeat a handshake.

Not a DisplayPort chapter. DisplayPort is named only as a different link a Mac may use.

Not a chapter on one television brand’s menus. Samsung and LG pages are cited as examples of smart-television software updates. The menus differ by model.

---

## 2. What the book already covers, and what is new

### Already covered

- `#machine`, `chapters/ch_found_02_machine.py`. The GPU is many simple cores doing the same calculation on different numbers. The chapter does not describe how those pixels leave the machine, or how a television turns them into light.
- `#hardware` is a placeholder. Nothing about displays is taught there yet.
- `data/base/files.json` teaches files and permissions. It does not teach EDID.
- `data/base/` was checked. It holds `files`, `css`, `http`, `devtools` and the other base chapters. It does not hold `hdmi`, `hardware` or `machine`.

### What is new

The television and the link to it. LCD, OLED and the backlight. Chroma subsampling and HDR10, HDR10+ and Dolby Vision. The pixel clock, blanking, the TMDS rate and the FRL rate. The connector. Cable bandwidth names and HDMI version limits. EDID and the CTA-861 extension, decoded from a real dump, including the HDMI Forum block. CEC, ARC, eARC and VRR. HDCP as link protection. Smart-television software, picture mode, Game Mode and input settings. The Mac’s display settings. Supplied dumps, so the reader does not need a television.

---

## 3. Section outline with the time budget

### Formula

Minutes = words / 200 + lines of code / 6 + 0.5 for each runnable example + 12 for a Python or JavaScript exercise + 5 for a terminal or thinking exercise + 1 for a checkpoint question + 5 for a lab. Command cards, pictures and the project count as 0.

### Mix

| Item | Count | Minutes |
| --- | ---: | ---: |
| Prose | 12,600 words | 12,600 / 200 = **63** |
| Code | 48 lines | 48 / 6 = **8** |
| Runnable examples | 4 | 4 × 0.5 = **2** |
| Labs | 9 | 9 × 5 = **45** |
| Python exercises | 2 | 2 × 12 = **24** |
| Terminal or thinking | 5 | 5 × 5 = **25** |
| Checkpoint questions | 8 | 8 × 1 = **8** |
| **Total** | | **175** |

**63 + 8 + 2 + 45 + 24 + 25 + 8 = 175 minutes.**

### Section budgets (must sum to 175)

| Section | Words | Code lines | Runnables | Labs | Py | Term | Q | Minutes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening: the television and the link | 1,400 | 0 | 0 | 1 | 0 | 0 | 0 | 12.000 |
| Panels: LCD, backlight and OLED | 1,200 | 0 | 0 | 1 | 0 | 0 | 0 | 11.000 |
| Chroma subsampling and HDR | 1,600 | 12 | 1 | 1 | 0 | 0 | 0 | 15.500 |
| Timing, the pixel clock and 18 Gbit/s | 1,600 | 18 | 2 | 1 | 0 | 0 | 0 | 17.000 |
| Cables and HDMI version limits | 1,200 | 0 | 0 | 1 | 0 | 0 | 0 | 11.000 |
| EDID, CTA-861 and a real dump | 1,800 | 18 | 1 | 2 | 0 | 0 | 0 | 22.500 |
| CEC, ARC, eARC, VRR and HDCP | 1,400 | 0 | 0 | 1 | 0 | 0 | 0 | 12.000 |
| Smart-television software and the Mac | 1,000 | 0 | 0 | 1 | 0 | 0 | 0 | 10.000 |
| Common mistakes, See it for real, terms | 600 | 0 | 0 | 0 | 0 | 0 | 0 | 3.000 |
| Practice | 800 | 0 | 0 | 0 | 2 | 5 | 8 | 61.000 |
| **Sum** | **12,600** | **48** | **4** | **9** | **2** | **5** | **8** | **175** |

Word check: 1400+1200+1600+1600+1200+1800+1400+1000+600+800 = 12,600. Line check: 12+18+18 = 48.

### Chapter shape

The shape in `docs/restructure/STYLE.md`. See it for real uses System Settings and, if a television is connected, the reader’s own resolution. The project uses the supplied dump.

---

## 4. Research notes per section, with sources

### The public HDMI overview

The HDMI 2.2 overview, accessed 25 December 2026, says HDMI 2.2 is the most recent update. It lists support for 8K60 and 4K120. It says FRL replaces TMDS, and that HDMI 2.2 still requires TMDS for backwards compatibility. It says the Ultra High Speed HDMI Cable supports configurations up to 48 Gbit/s, and that those cables are described as supporting 4K at 50, 60, 100 and 120 Hz and 8K at 50 and 60 Hz. It says the Ultra96 HDMI Cable supports up to 96 Gbit/s. It names eARC, VRR and dynamic HDR. It says use of Ultra HDMI cables is necessary to enable 4K120 and 8K60 video with HDR, because of the high bandwidth. It says the specification supports various static and dynamic HDR solutions. It says VRR lets a gaming source deliver frames as fast as it can, which may be slower than a fixed refresh rate. https://www.hdmi.org/spec/hdmi2

The cable page, accessed 25 December 2026, gives these limits:

- Standard HDMI Cable: tested for 1080i or 720p.
- High Speed HDMI Cable: up to 10.2 Gbit/s, including 4K at 30 Hz.
- Premium High Speed HDMI Cable: certified for 4K up to 18 Gbit/s, including 4K60, HDR and BT.2020.
- Ultra High Speed HDMI Cable: up to 48 Gbit/s, and 8K60 and 4K120.
- Ultra96 HDMI Cable: up to 96 Gbit/s.

https://www.hdmi.org/resource/cables

An HDMI.org blog post dated 20 December 2022 says HDMI 1.3 was released with 10.2 Gbit/s and 4K 30 fps, HDMI 2.0 with 18 Gbit/s and 4K at 60 fps, and HDMI 2.1 with 48 Gbit/s and 8K at 60 fps. It says ARC and updated CEC commands were added in the 1.x specifications, and that the Forum later added FRL, static and dynamic HDR, eARC and VRR. https://www.hdmi.org/blog/detail/151

A second HDMI.org post, dated 6 February 2022, says features are optional. A product marketed as HDMI 2.1 must list the HDMI 2.1 features it supports. A version number is not a feature list. https://www.hdmi.org/blog/detail/139

These cable and version figures are ratings. They are not the payload of the visible pixels alone.

### Panels

Corning’s display note, accessed 25 December 2026, says an LCD has a backlight that projects light through a liquid-crystal layer. Voltage lets the light of an individual pixel pass, like a shutter. LCD is transmissive. An OLED picture is generated at the pixel by current that makes an organic layer emit light. OLED is emissive. The same note says a MiniLED backlight can improve an LCD set’s brightness and contrast. https://www.corning.com/worldwide/en/products/display-glass/display-views-blog/What-are-transmissive-and-emissive-displays-and-how-should-we-think-about-them.html

LG’s OLED page, accessed 25 December 2026, says that in most LED televisions the display is an LCD. The liquid crystals block or pass light. The crystals do not create the light. LEDs in the backlight do. OLED removes the backlight, and individual pixels can be switched off. https://www.lg.com/uk/lg-experience/lg-lab/oled-tv-faq/

The chapter uses those two pages. It does not adopt LG’s response-time figures as a general rule.

### Chroma and HDR

CTA-861’s current listing, accessed 25 December 2026, is ANSI/CTA-861-J, published October 2025. The timing table and the HDR block used below were read from the CTA-861-H text on Internet Archive, not from a purchased CTA-861-J file. The coding agent should recheck those rows in CTA-861-J. https://www.cta.tech/standards/a-dtv-profile-for-uncompressed-high-speed-digital-interfaces/

The CTA-861-H text says the interface carries RGB, and may carry YCbCr with chroma subsampling of 4:4:4, 4:2:2 or 4:2:0. For YCbCr 4:2:0, the pixel rate is reduced by half, along with the horizontal totals. https://archive.org/details/CTA-861-G is an older text. The H text read for this brief is https://ia800407.us.archive.org/26/items/ansi-cta-861-h-final/ANSI-CTA-861-H-Final.pdf

The same H text defines an HDR Static Metadata Data Block. TF_2 is Perceptual Quantization (PQ), based on SMPTE ST 2084. TF_3 is Hybrid Log-Gamma (HLG), based on ITU-R BT.2100.

ITU-R BT.2100-3, approved February 2025 and in force, specifies HDR television using PQ and HLG. PQ maps a wide range of brightness for a given bit depth. HLG is closer to earlier television curves. https://www.itu.int/rec/R-REC-BT.2100-3-202502-I/en

HDMI.org’s cable page certifies Premium High Speed for 4K60 and HDR up to 18 Gbit/s. The chapter does not claim that every HDR mode fits in 18 Gbit/s. Bit depth and chroma still change the rate.

Dolby’s HDR10 and Dolby Vision page, accessed 25 December 2026, says HDR10 is static HDR with 10-bit colour. HDR10 uses static metadata: the settings are based on average values for the content. HDR10+ is 10-bit and uses dynamic metadata, and it defaults to HDR10. Dolby Vision is dynamic HDR, can use up to 12-bit colour, and defaults to HDR10 or SDR. Dolby’s page says dynamic metadata uses different settings for each scene. https://www.dolby.com/experience/home-entertainment/articles/the-difference-between-hdr10-and-dolby-vision/

HDMI.org’s overview says the specification supports various static and dynamic HDR solutions. The supplied dump’s HDR static metadata block lists SMPTE ST 2084 and Hybrid Log-Gamma. edid-decode also printed a Vendor-Specific Video Data Block (HDR10+), OUI `90-84-8B`. That block is not a Dolby Vision decode. This brief did not find a Dolby Vision block in the supplied dump.

### The connector

Altera’s HDMI overview, accessed 25 December 2026, says the cable and connectors carry four differential pairs. In HDMI 1.4 and HDMI 2.0 those pairs are three TMDS data channels and a TMDS clock. In FRL mode the clock channel carries data as well, so the link uses four FRL lanes. The same page says the source uses the Display Data Channel (DDC) to read the sink’s E-EDID. It says Consumer Electronics Control (CEC) is optional, and that Hot-Plug Detect (HPD) is used for link detection. https://docs.altera.com/r/docs/683798/23.4/hdmi-ip-user-guide/hdmi-overview

FeinTech’s connector note says EDID data is exchanged on the DDC, that CEC is a single-pin bidirectional serial bus, and that pin 19 is hot-plug detection. https://feintech.eu/en/blogs/know-how/die-hdmi-verbindung

The HDMI adopter specification’s pin table was not downloaded. The chapter teaches those four parts of the connector: the data lanes, the DDC that carries EDID, hot plug detect, and the CEC pin.

### Timing, pixel clock and the cable rate

**TESTED.** CTA-861-H lists VIC 97, 3840 × 2160 progressive at 60 Hz, with horizontal total 4400, vertical total 2250, and pixel clock 594.000 MHz. VIC 95, the same picture at 30 Hz, has the same totals and pixel clock 297.000 MHz. VIC 118, the same picture at 120 Hz, has the same totals and pixel clock 1188.000 MHz.

The arithmetic run for this brief:

- 4400 × 2250 × 60 = `594000000` Hz, which is 594 MHz.
- 4400 × 2250 × 30 = `297000000` Hz, which is 297 MHz.
- 4400 × 2250 × 120 = `1188000000` Hz, which is 1188 MHz.

Lattice Semiconductor’s HDMI/DVI note says the transmitter encodes 8-bit pixel data into a 10-bit TMDS sequence, and that HDMI and DVI share that encoding for video data. https://www.latticesemi.com/Products/FPGAandCPLD/LatticeECP3

Three channels of 8-bit colour are 24 bits. With 8b/10b encoding, each pixel occupies 30 line bits. The TMDS rate is the pixel clock times 30.

- 4K60: 594000000 × 30 = 17,820,000,000 bits per second, which is **17.82** Gbit/s.
- 4K30: 297000000 × 30 = 8,910,000,000 bits per second, which is **8.91** Gbit/s.

17.82 is under the Premium cable’s 18 Gbit/s and over the High Speed cable’s 10.2 Gbit/s. That is why 4K60 at 8-bit 4:4:4 needs the 18 Gbit/s cable. 8.91 fits in 10.2, which matches the cable page’s statement that High Speed includes 4K at 30 Hz.

4K120 is not a TMDS mode. FeinTech’s note says HDMI 2.0 has a bandwidth of 600 MHz, and that TMDS at 3 × 600 MHz is up to 18 Gbit/s, which is not enough for 4K at 120 Hz. AMD’s PG351 clocking page says a data clock of 1188 MHz exceeds the TMDS bandwidth, so FRL mode is used. VIC 118’s pixel clock is 1188 MHz. Do not write a 4K120 TMDS rate.

AMD PG351, release date 24 July 2026, accessed 25 December 2026, gives the FRL bandwidth as pixel clock × bits per component × 3 × 18/16, because HDMI 2.1 uses 16/18 encoding. The page’s example uses a 1188 MHz pixel clock and 8 bits: `1188 × 8 × 3 × 18/16 = 32.076` Gbit/s. VIC 118 uses that same 1188 MHz pixel clock, so the same arithmetic is the 8-bit 4K120 FRL figure. https://docs.amd.com/r/en-US/pg351-v-hdmi-rxss1/Clocking

**TESTED.** 1188 × 8 × 3 × 18/16 = `32.076` Gbit/s. HDR normally uses 10-bit colour. 1188 × 10 × 3 × 18/16 = `40.095` Gbit/s.

The same page lists FRL totals: 8 Gbit/s on 4 lanes is 32 Gbit/s, and 10 Gbit/s on 4 lanes is 40 Gbit/s. 32.076 is just over 32. 40.095 is just over 40. The simple formula leaves several things out. AMD says section 6.5 of the HDMI specification defines a repeat count that compresses blanking when the blanking carries no auxiliary metadata, and that 8 Gbit/s on 4 lanes is therefore enough for the page’s 32.076 Gbit/s example. The formula counts RGB video only. It does not add audio, HDR metadata, FRL packet overhead or FEC. AMD’s receiver page says the FRL path removes FEC parity and depacketises FRL packets. This brief did not download section 6.5, so it does not claim that 10-bit 4K120 fits in 40 Gbit/s.

CTA-861-H says 4:2:0 halves the pixel rate. Half of 594 MHz is 297 MHz, so 4K60 at 8-bit 4:2:0 has the same TMDS rate as 4K30 at 4:4:4: **8.91** Gbit/s.

The visible-pixel payload leaves the totals out. 3840 × 2160 × 60 × 24 is 11,943,936,000 bits per second, **11.944** Gbit/s. That figure is not the cable rate. The cable rate uses the totals and the 8b/10b encoding.

The HDMI adopter specification’s TMDS chapter was not read. The 8-bit to 10-bit step is taken from the Lattice note, and the rates above were computed from that step and the CTA totals.

### EDID and a real dump

VESA’s free-standards page, accessed 25 December 2026, lists E-EDID among the standards available for free download. https://vesa.org/vesa-standards/

The E-EDID Release A, Revision 2 text read for this brief says the standard defines a data file stored in a display. The file identifies the characteristics, features and video timings the display supports. Base EDID is 128 bytes. The header is `00 FF FF FF FF FF FF 00`. The checksum byte is at address `7Fh`. The host adds all 128 bytes modulo 256, and a result of `00h` means the contents are probably valid. Optional extensions are defined in separate standards. The copy read is https://glenwing.github.io/docs/VESA-EEDID-A2.pdf. VESA’s own download was not saved as a file for this brief.

CTA-861 is the profile that uses E-EDID and defines the CTA extension, the video identification codes, and the HDR block. CTA-861-J is the revision named on CTA’s page. The decode below was checked against edid-decode and against the CTA-861-H timing table.

edid-decode is the open-source parser. Its old repository says the tool moved into v4l-utils. The README in `utils/edid-decode` says new sample EDIDs must be real EDIDs read from real hardware, and that the `data` directory holds those samples. https://git.linuxtv.org/v4l-utils.git/ The copy built for this brief was the GitHub mirror `gjasny/v4l-utils`, directory `utils/edid-decode`. The build needed a local stub fix for a non-Linux compile. The decoder’s own version string was not a release number.

**TESTED.** The dump `samsung-q800t-hdmi2.0` from that data directory is 256 bytes. SHA-256 `194451a8d90a2ed97089cdfc1cfad4259ac4563328e9ddb04750c61dcb5778a4`.

```
00ffffffffffff004c2d3e70000e0001011e010380a55d780aa833ab5045a5270d4848bdef80714f81c0810081809500a9c0b300d1c004740030f2705a80b0588a00501d7400001e565e00a0a0a0295030203500501d7400001a000000fd0018780f871e000a202020202020000000fc0053414d53554e470a20202020200162020350f0545f101f041305142021225d5e6264071603123f402c09070715075057070067540083010000e2004fe30503016e030c004000b83c20008001020304e3060d01e50e60616566e5018b849001011d80d0721c1620102c2580501d7400009e023a801871382d40582c4500501d7400001e000000000000000000000010
```

The supplied dump is 256 bytes. The base checksum byte is `0x62`, the sum of the first 128 bytes is `10240`, and that sum modulo 256 is `0`. The extension checksum byte is `0x10`, the sum of the second 128 bytes is `6656`, and that sum modulo 256 is `0`. edid-decode printed `Checksum: 0x62` and `Checksum: 0x10`.

The supplied dump has no HDMI Forum block. The bytes `d8 5d c4` do not appear. It offers no FRL. Its HDMI vendor block is the older OUI `00-0C-03`, and edid-decode printed `Maximum TMDS clock: 300 MHz`.

edid-decode reported manufacturer `SAM`, product name `SAMSUNG`, made in week 1 of 2020, and one extension block. The preferred timing is `3840x2160` at `30.000000` Hz, pixel clock `297.000000` MHz. The detailed timing bytes give horizontal active 3840 and blanking 560, so the horizontal total is 4400. Vertical active 2160 and blanking 90 give the vertical total 2250.

The ordinary video data block lists VIC `95` and does not list VIC `97` or VIC `118`. The YCbCr 4:2:0 video data block lists VIC `97`. The HDR static metadata block lists SMPTE ST 2084 and Hybrid Log-Gamma. The maximum TMDS clock is `300` MHz. The display range limits say `24-120` Hz. That range is not a list of supported modes. VIC `118` is absent.

A second dump in the same directory, `samsung-q800t-hdmi2.1`, is also 256 bytes. SHA-256 `d0a6ea740d3c21fe015a74821d3fbfc3aa48deda083b692d6c8faa797f0d7b64`. edid-decode printed `Checksum: 0x6e` and `Checksum: 0x67`. It listed VIC `118` at 3840x2160 and 120 Hz, with pixel clock 1188.000000 MHz. It printed `Vendor-Specific Data Block (HDMI Forum), OUI C4-5D-D8` and `Max Fixed Rate Link: 3 and 6 Gbps per lane on 3 lanes, 6, 8 and 10 Gbps on 4 lanes`.

**TESTED.** In that Forum block the byte after the SCDC flags is `0x59`. The high nibble is `5`. A public Linux parser maps Max FRL rate 5 to 4 lanes at 10 Gbit/s. https://lists.freedesktop.org/archives/dri-devel/2020-December/292150.html The HDMI specification’s own table was not downloaded. edid-decode’s printed line matches that mapping: the highest rate it names is 10 Gbps on 4 lanes.

The sample directory names the files `hdmi2.0` and `hdmi2.1`. It does not say they came from two ports. Samsung’s support page says a 4K device needs UHD HDMI Color (Input Signal Plus), and that the setting is turned on for one HDMI port. https://www.samsung.com/us/support/answer/ANS10003978/ That page does not say the EDID changes. A comment on the Intel graphics bug list says the only difference between HDMI UHD Color on and off, on the television that commenter tested, was that the television sent different EDID data. https://lists.freedesktop.org/archives/intel-gfx-bugs/2019-November/121223.html This brief did not capture both settings from one television. The project must not assume the two dumps are two different ports. Input Signal Plus is a setting that can change what a port offers, and whether it rewrote these two dumps was not verified here. The project uses the first dump.

```
00ffffffffffff004c2d4070000e0001011e010380a55d780aa833ab5045a5270d4848bdef80714f81c0810081809500a9c0b300d1c008e80030f2705a80b0588a00501d7400001e6fc200a0a0a0555030203500501d7400001a000000fd0018780fff77000a202020202020000000fc0053414d53554e470a2020202020016e020367f05d61101f041305142021225d5e5f60656662643f407576dadbc2c3c4c6c72c09070715075057070067540083010000e2004fe305c3016e030c004000983c280080010203046dd85dc401788059020000c1340be3060d01e50f01e0f01fe5018b8490016fc200a0a0a0555030203500501d7400001a00000000000067
```

No television was attached to the research machine. These dumps were not captured here. They are the real samples published with edid-decode.

### CEC, ARC, eARC, VRR and HDCP

An archived copy of HDMI.org’s FAQ says HDMI adds audio, a smaller connector, YUV, CEC and CEA-861 InfoFrames to DVI. It says CEC is optional, and that manufacturers use their own names for the CEC command set. The live FAQ URL was not the page that returned. The archive copy is https://web.archive.org/web/20180222200543/https://www.hdmi.org/learningcenter/faq.aspx

HDMI.org’s Type-C page lists Consumer Electronics Control (CEC) among HDMI 1.4b features, and says manufacturers choose which features they support. https://www.hdmi.org/spec/typec

TCL’s support page, accessed 25 December 2026, says CEC lets HDMI-connected devices send and receive commands through the HDMI cable, and that one remote can control compatible devices. It lists brand names including Anynet+, BRAVIA Sync and SimpLink. https://support.tcl.com/en_US/what-is-cec-and-what-does-it-do The chapter uses TCL’s page for what CEC does, and HDMI.org for the fact that CEC is an HDMI feature and is optional.

HDMI.org’s 1.4b page says Audio Return Channel (ARC) lets an HDMI-connected TV send audio upstream to an AVR or soundbar, without a separate audio cable. https://www.hdmi.org/spec/hdmi1_4b

HDMI.org’s eARC page says eARC is an advancement over ARC. It sends TV audio to an AVR or soundbar through the HDMI cable. It supports formats up to 192 kHz, 24-bit, and uncompressed 5.1 and 7.1. Both Ultra HDMI cables are designed to support eARC. eARC with a Standard or High Speed cable that has Ethernet might be possible, but those cables are not certified for eARC. eARC is not defined to be backwards compatible with ARC. https://www.hdmi.org/spec2sub/enhancedaudioreturnchannel

HDMI.org’s 2.2 overview says VRR reduces lag, stutter and frame tearing by letting the source send a frame when it is ready.

Digital Content Protection’s home page says HDCP protects high-value digital motion pictures, television programmes and audio against unauthorised interception and copying between a source device and a digital TV or PC. HDCP is a specification developed by Intel to protect digital entertainment across digital interfaces. https://www.digital-cp.com/

The About page says the HDCP specification provides a method for transmitting and receiving digital entertainment content to compliant displays. https://www.digital-cp.com/about_dcp

The FAQ says HDCP is not DRM. DRM is about the right to view the content. HDCP secures the interface. It does not scramble a broadcast before the signal reaches the set-top box. https://www.digital-cp.com/faqs

The chapter stops there. It does not describe keys, the handshake, or any way to remove the protection.

### Smart-television software and the Mac

Samsung’s support page, accessed 25 December 2026, says a Samsung smart TV receives software updates that add features or fix bugs. The update can arrive over the internet or from a USB flash drive. Settings, Support, Software Update is the path on that page. An app running in the background can make the update option unavailable until the reader leaves the app. https://www.samsung.com/us/support/answer/ANS10002051/

LG’s support page says a software update can add features and improve stability, including support for streaming apps. The update can arrive over the internet or from a USB flash drive. The page tells the reader not to unplug the TV during the update. https://www.lg.com/us/support/help-library/how-to-update-your-lg-tv-software-and-turn-on-automatic-updates--20155444905539

LG’s update page says the reader can check the webOS version by pressing Settings or Mute three times. On 2020 and later televisions the path is All Settings, Support, Software Update, Check for Updates. The page says updates provide security patches and support for new smart features and streaming apps. https://www.lg.com/us/support/help-library/how-to-update-your-lg-tv-software-and-turn-on-automatic-updates--20155444905539

Samsung’s picture page says Picture Mode includes Dynamic, Standard, Eco, Movie and FILMMAKER MODE, and that Expert Settings include Brightness, Sharpness and Color Tone. When Game Mode is enabled, Picture Mode and Sound Mode switch to Game. https://www.samsung.com/sg/support/tv-audio-video/adjust-picture-settings-on-your-samsung-smart-tv/

Samsung’s Game Mode page says Game Mode reduces input lag. If the option is unavailable, the connected device may be on the wrong HDMI port. The page also says outdated television software can stop Game Mode from activating. https://www.samsung.com/au/support/tv-audio-video/game-mode-settings-on-your-samsung-tv/

Input Signal Plus is an input setting, described above. The chapter treats these pages as examples. Menus differ by model. A smart television’s software, apps and input settings are separate from the panel type and from the HDMI cable rating. No television software was updated for this brief.

Apple’s display-connection page, accessed 25 December 2026, says the reader should identify the Mac’s video ports. The table includes USB-C, Thunderbolt, Mini DisplayPort and HDMI. How many displays a Mac supports is in that Mac’s specifications, under Display Support or Video Support. If the display is not recognised, Apple’s checks include that the display is on, the cable is seated in the correct port, and the cable and adapter are the right ones. Detect Displays is behind the Option key in Displays settings. https://support.apple.com/guide/mac-help/connect-an-external-display-mchl7c7ebe08/mac

Apple’s resolution page, accessed 25 December 2026, says the Mac uses the best resolution by default. If a resolution change leaves no picture, wait 15 seconds. If the Mac does not reset the resolution, press Esc. https://support.apple.com/guide/mac-help/change-your-displays-resolution-mchl86d72b76/mac

**TESTED.** On the research machine, `system_profiler SPDisplaysDataType` printed nothing. The machine identified itself as a virtual Mac. That result is not a reader’s Mac.

### What is simplified

The TMDS rate in the labs is the 8-bit 4:4:4 rate, and only for modes that fit in TMDS. The FRL figure is AMD’s simple formula. Repeat count, FEC, audio and metadata are named as things that formula leaves out. The EDID labs use the supplied dumps. No cable was tested. No television software was updated.

---

## 5. Analogy, pictures and lab specifications

### Main analogy

The television is a lamp and a shutter, or a grid of small lamps. The HDMI link is a pipe with three limits: the source, the cable and the television. The narrowest limit wins. The television also sends its description back through EDID.

### Pictures

Original drawings: an LCD with its backlight beside an OLED pixel; a 4:4:4 pixel beside a 4:2:0 group; a frame with the blanking outside 3840 × 2160; the 256-byte dump and its two checksums; picture, CEC and audio-return as three uses of the same cable. Do not copy HDMI logos.

### Accessibility rules for every lab

Offline. Keyboard. One column at about 390 px. Light and dark, state not by colour alone. Reduced motion: step buttons. Say when a number is the visible-pixel payload and when it is the TMDS rate.

### Lab 1 — Which limit is the narrowest (investigation)

- **Teaches:** the picture is limited by the source, the cable and the television.
- **Reader controls:** set each limit; ask for 4K60 at 8-bit 4:4:4.
- **On screen:** which limit refuses the mode.
- **Rules:** the TMDS rate for that mode is `17.82` Gbit/s. A High Speed cable is rated up to `10.2` Gbit/s. A Premium High Speed cable is rated up to `18` Gbit/s. The supplied dump’s maximum TMDS clock is `300` MHz, which is below the `594` MHz pixel clock of 4K60.
- **Failure to discover:** choose the cable from the visible-pixel payload `11.944` Gbit/s and ignore the TMDS rate.
- **Sketch:** three limit cards.
- **Simplified:** one mode, three limits.

### Lab 2 — LCD or OLED (investigation)

- **Teaches:** an LCD needs a backlight; an OLED pixel emits its own light.
- **Reader controls:** choose LCD or OLED; turn a pixel black; switch the backlight off.
- **On screen:** whether the pixel can go fully dark, and whether the backlight is still required.
- **Rules:** Corning’s note says LCD light comes from a backlight through a liquid-crystal shutter. OLED light is emitted at the pixel. On the LCD card, a black pixel still depends on the backlight. On the OLED card, a black pixel can be switched off.
- **Failure to discover:** treat every television sold as “LED” as a panel whose pixels make their own light.
- **Sketch:** two panel cards.
- **Simplified:** the two descriptions on the cited pages. No panel was measured.

### Lab 3 — Chroma changes the rate (adjust)

- **Teaches:** 4:2:0 halves the pixel rate, and the supplied dump lists 4K60 only as 4:2:0.
- **Reader controls:** choose 4:4:4 or 4:2:0 for 4K60 at 8 bits.
- **On screen:** the pixel clock used for the rate, and the TMDS rate.
- **Rules:** 4:4:4 uses `594` MHz and `17.82` Gbit/s. 4:2:0 uses half the pixel rate, `297` MHz, and `8.91` Gbit/s. The supplied dump lists VIC `97` only in the 4:2:0 block.
- **Failure to discover:** read VIC `97` in the 4:2:0 block as a 4:4:4 mode.
- **Sketch:** two chroma cards and the rate.
- **Simplified:** 8-bit rates only. The halving rule is the CTA-861-H sentence.

### Lab 4 — Why 4K60 needs 18 Gbit/s (build)

- **Teaches:** the cable rate uses the totals, not the visible pixels alone.
- **Reader controls:** step from 3840 × 2160, to the totals 4400 × 2250, to the pixel clock, to the TMDS rate; then repeat at 30 Hz.
- **On screen:** the pixel clock and the TMDS rate.
- **Rules:** 4400 × 2250 × 60 is `594000000` Hz. With 24-bit colour and 8b/10b encoding, the rate is `17.82` Gbit/s. At 30 Hz the clock is `297000000` Hz and the rate is `8.91` Gbit/s. The visible-pixel payload at 4K60 and 24 bits stays `11.944` Gbit/s.
- **Failure to discover:** stop at `11.944` and conclude that a 10.2 Gbit/s cable is enough for 4K60.
- **Sketch:** the frame, the blanking band, and the rate.
- **Simplified:** the CTA totals for these three 4K modes. The arithmetic was run for this brief.

### Lab 5 — Read the cable name and the version limit (adjust)

- **Teaches:** the cable name is a bandwidth limit, and a version number is not a feature list.
- **Reader controls:** pick a cable name; ask for 4K30, 4K60 or 4K120.
- **On screen:** the cable limit and whether the computed rate fits.
- **Rules:** High Speed is up to `10.2` Gbit/s and includes 4K at 30 Hz. Premium High Speed is up to `18` Gbit/s and includes 4K60. Ultra High Speed is up to `48` Gbit/s and includes 4K120. 4K120 is not a TMDS mode. TMDS stops at `18` Gbit/s. The 8-bit FRL figure from AMD’s formula is `32.076` Gbit/s, which is over `18` and under `48`.
- **Failure to discover:** treat every HDMI cable as able to carry 4K60, or treat the words “HDMI 2.1” as a promise of 4K120.
- **Sketch:** cable cards.
- **Simplified:** the five names on the cable page.

### Lab 6 — Decode the real dump (investigation)

- **Teaches:** a real EDID states modes, a TMDS limit and HDR support.
- **Reader controls:** open the supplied dump; check both checksums; read the preferred timing, the video lists, the TMDS clock and the HDR block.
- **On screen:** those fields, and whether VIC 118 is present.
- **Rules:** the supplied dump is 256 bytes. The base checksum byte is `0x62`, the sum of the first 128 bytes is `10240`, and that sum modulo 256 is `0`. The extension checksum byte is `0x10`, the sum of the second 128 bytes is `6656`, and that sum modulo 256 is `0`. The preferred timing is 3840x2160 at 30 Hz and `297` MHz. The ordinary video data block lists VIC `95` and does not list VIC `97` or VIC `118`. The YCbCr 4:2:0 video data block lists VIC `97`. The HDR static metadata block lists SMPTE ST 2084 and Hybrid Log-Gamma. The maximum TMDS clock is `300` MHz. The display range limits say `24-120` Hz, and VIC `118` is still absent. Lab 6 does not decide whether the dump has an HDMI Forum block. That decode is part of the project.
- **Failure to discover:** read the range `24-120` Hz as support for 4K at 120 Hz.
- **Sketch:** the dump and the decoded fields.
- **Simplified:** the fields named above. The dump is a real sample from edid-decode, not a capture from this machine.

### Lab 7 — Picture, control and return audio (step-through)

- **Teaches:** the same cable can carry the picture, CEC commands and return audio, and those are different features.
- **Reader controls:** send the picture; turn CEC on or off; choose ARC or eARC.
- **On screen:** which feature is in use, and the cable note for eARC.
- **Rules:** TCL’s page says CEC lets devices send commands through the HDMI cable. HDMI.org’s archived FAQ says CEC is optional. ARC sends TV audio upstream. eARC is not defined to be backwards compatible with ARC. Ultra cables are designed for eARC. A Standard or High Speed cable with Ethernet is not certified for eARC.
- **Failure to discover:** assume that any HDMI cable is certified for eARC, or that ARC and eARC are the same feature.
- **Sketch:** three paths on one cable.
- **Simplified:** the cited sentences. No soundbar was tested.

### Lab 8 — The FRL figure and what the formula leaves out (build)

- **Teaches:** 4K120 uses FRL, and AMD’s simple formula is not the whole link budget.
- **Reader controls:** enter 8-bit and then 10-bit; read the FRL figure; mark what the formula leaves out.
- **On screen:** `32.076` Gbit/s and `40.095` Gbit/s, and the omitted items.
- **Rules:** `1188 × 8 × 3 × 18/16` is `32.076`. `1188 × 10 × 3 × 18/16` is `40.095`. The formula leaves out blanking repeat count, FEC, FRL packet overhead, audio and metadata. Answering with a TMDS rate fails. This lab does not use the supplied dump.
- **Failure to discover:** treat `32.076` as a TMDS rate, or treat the simple formula as proof that 10-bit 4K120 fits in 40 Gbit/s.
- **Sketch:** the formula and the omitted list.
- **Simplified:** AMD’s published formula. The HDMI specification’s repeat-count section was not downloaded.

### Lab 9 — Software, picture mode and the input setting (investigation)

- **Teaches:** a smart television’s software and menus can change the picture and the HDMI input, separately from the cable.
- **Reader controls:** open the supplied support notes; mark whether a software update, Game Mode, Picture Mode and Input Signal Plus belong to the panel, the cable or the television software.
- **On screen:** the four settings and the page that describes each one.
- **Rules:** Samsung’s update page says software updates add features or fix bugs, over the internet or from USB. LG’s page says the reader can check the webOS version. Samsung’s picture page says Game Mode switches Picture Mode to Game. Samsung’s connection page says Input Signal Plus is turned on for one HDMI port. Marking Input Signal Plus as a cable rating fails. The lab does not claim that the setting rewrote the supplied EDID.
- **Failure to discover:** treat a missing 4K mode as a panel fault and ignore the input setting and the software version.
- **Sketch:** four setting cards.
- **Simplified:** the cited support pages. No television menu was opened.

Nine labs. Kinds: investigation, build, step-through, adjust.

---

## 6. Exercises and checkpoint questions with answers

### Python exercise A — The TMDS rate and the FRL figure

**Task.** `tmds_gbps(htotal, vtotal, refresh)` returns the 8-bit TMDS rate in Gbit/s, rounded to two decimal places, and only when that rate is at most 18. It multiplies the totals by the refresh rate and by 30, then divides by `1_000_000_000`. If the result would be over 18, it returns `"not TMDS"`. `frl_gbps(pixel_clock_mhz, bits)` returns AMD’s FRL figure, rounded to three decimal places: pixel clock in MHz × bits × 3 × 18/16, divided by 1000.

**Starter.** Always use the TMDS formula. For refresh 120 the starter returns a TMDS rate. That mode is not TMDS.

**Hint.** TMDS stops at 18 Gbit/s. FRL uses 16/18 encoding, not 8b/10b.

**Solution sketch.** Compute the TMDS rate. If it is over 18, return `"not TMDS"`. For FRL, return `round(pixel_clock_mhz * bits * 3 * 18 / 16 / 1000, 3)`.

**Why.** Lab 4’s rates are the TMDS rates. Lab 8’s rates are the FRL figures. 4K120 is not a TMDS mode.

**Check values, written here and tested by the script.** `tmds_gbps(4400, 2250, 60)` is `17.82`. `tmds_gbps(4400, 2250, 30)` is `8.91`. `tmds_gbps(4400, 2250, 120)` is `not TMDS`. `frl_gbps(1188, 8)` is `32.076`. `frl_gbps(1188, 10)` is `40.095`.

### Python exercise B — Where the EDID lists a mode

**Task.** `mode_support(edid, vic)` reads a 256-byte EDID. It returns `video` if the ordinary CTA video data block lists that VIC, `420` if only the YCbCr 4:2:0 video data block lists it, and `absent` otherwise. The low 7 bits of a short video descriptor are the VIC.

**Starter.** Search only the ordinary video data block. For VIC 97 on the supplied dump, the starter returns `absent`, not `420`.

**Hint.** A mode can be listed only for 4:2:0. The range limits are not this list.

**Solution sketch.** Walk the CTA data blocks in the extension. A block whose top bits are `2` is the video data block. An extended block whose second byte is `0x0e` is the 4:2:0 video data block. Compare the low 7 bits with the VIC.

**Why.** Lab 6 and the project both depend on this distinction. The supplied dump lists 4K60 only as 4:2:0, and does not list 4K120.

**Check values.** On the supplied dump, `mode_support(dump, 95)` is `video`. `mode_support(dump, 97)` is `420`. `mode_support(dump, 118)` is `absent`. On the comparison dump, `mode_support(other, 118)` is `video`.

### Thinking 1

**Task.** The visible-pixel payload for 4K60 at 24 bits is 11.944 Gbit/s. Does that prove a High Speed cable, rated up to 10.2 Gbit/s, will carry 4K60?

**Answer.** No. The TMDS rate for that mode is 17.82 Gbit/s, and the cable page says High Speed includes 4K at 30 Hz.

### Thinking 2

**Task.** The supplied dump’s range limits say 24-120 Hz. Does that mean the port supports 4K at 120 Hz?

**Answer.** No. The range is not a mode list. VIC 118 is absent from this dump.

### Thinking 3

**Task.** The supplied dump’s HDR block lists SMPTE ST 2084. Does that mean the port will show 4K at 120 Hz with HDR?

**Answer.** No. HDR support and the 4K120 mode are separate. This dump does not list VIC 118. The project still has to decode the HDMI Forum block before it can say whether the dump offers FRL.

### Thinking 4

**Task.** A television supports ARC. Does that mean it supports eARC?

**Answer.** No. HDMI.org says eARC is not defined to be backwards compatible with ARC.

### Thinking 5

**Task.** A resolution change leaves the Mac with no picture. What does Apple’s page say to do first?

**Answer.** Wait 15 seconds. If the Mac does not reset the resolution, press Esc.

### Checkpoint

1. **Where does an LCD get the light for the picture?** From the backlight. The liquid crystals pass or block that light.
2. **What does CTA-861 say happens to the pixel rate for YCbCr 4:2:0?** The pixel rate is reduced by half.
3. **What are the total timings and the pixel clock for 4K60 in the CTA table used here?** 4400 × 2250, and 594 MHz.
4. **What TMDS rate does 4K60 at 8-bit 4:4:4 give, and what does 4K30 give?** 17.82 Gbit/s, and 8.91 Gbit/s. 4K120 is not a TMDS mode.
5. **Which cable does the cable page certify for 4K60 up to 18 Gbit/s?** Premium High Speed HDMI Cable.
6. **On the supplied dump, where is VIC 97 listed?** Only in the YCbCr 4:2:0 video data block.
7. **What does HDCP do, according to Digital Content Protection?** It protects digital pictures, programmes and audio against unauthorised interception and copying on the link to the display.
8. **If a resolution change leaves no picture, how long does Apple’s page say to wait?** 15 seconds.

---

## 7. The project

**Question.** Why won't this TV show 4K at 120 Hz with HDR?

**Level.** Core.  
**Time.** 90 minutes.  
**Needs.** This chapter. A television is optional.

### Files to ship

- The 256-byte dump `samsung-q800t-hdmi2.0` and its SHA-256.
- The comparison dump, labelled as a second sample, not as a proven different port and not as the project file.
- A note that 4K120 is not a TMDS mode, and the FRL figures `32.076` Gbit/s for 8-bit and `40.095` Gbit/s for 10-bit, with the list of what that formula leaves out.
- The decoded fields from Lab 6, plus the HDMI Forum decode.

### Loop

1. **Question.** Write the question above.
2. **Collect.** Hash the dump. Decode both blocks. Compute the 8-bit and 10-bit FRL figures.
3. **Inspect.** Say whether VIC 118 is listed, what the TMDS clock is, whether an HDMI Forum block is present, and what FRL code that block carries. Do the same decode on the comparison dump.
4. **Explain.** The supplied dump has no HDMI Forum block, so it offers no FRL. The comparison dump has one, with FRL code 5, which is 4 lanes at 10 Gbit/s. Say why HDR support does not answer the question, why the range 24-120 Hz does not either, and why the two dumps must not be assumed to be two ports. Input Signal Plus is a setting that can change a port, and that change was not captured here.
5. **Report.** The question, the decoded fields, the Forum result, the FRL figures, the cable limit, and the limits of the dumps.

### Rubric

The report does not claim a measured television test. It does not describe a way around copy protection. It does not treat the comparison dump as the supplied dump.

### Offline route

The supplied dump and the arithmetic. No television required. The Mac steps are still taught.

### iTERMiNAL

`edid-decode` is taught as the command that prints the decode. `system_profiler` is taught as a command the reader can run. The research machine’s empty display report is not the expected result on a reader’s Mac.

---

## 8. Risks, disputed points and anything you could not verify

### Checked on the research machine

| Item | What happened | Consequence |
| --- | --- | --- |
| CTA totals and FRL arithmetic | 4400 × 2250 × 60 gave 594000000 Hz. The 8-bit TMDS rate was 17.82 Gbit/s. At 30 Hz the rate was 8.91 Gbit/s. The 8-bit FRL figure was 32.076 Gbit/s. The 10-bit FRL figure was 40.095 Gbit/s. | Labs 1, 3, 4, 5 and 8, and Python A, use those values. |
| Supplied dump | 256 bytes. Checksums 0x62 and 0x10. edid-decode listed VIC 95, listed VIC 97 only as 4:2:0, did not list VIC 118, reported a 300 MHz TMDS clock, listed SMPTE ST 2084 and HLG, and printed an HDR10+ block. The dump has no HDMI Forum OUI. | Lab 6 and Python B use the mode values. The project uses the missing Forum block. The check script reads the hex from this brief. |
| Comparison dump | Checksums 0x6e and 0x67. edid-decode listed VIC 118 and an HDMI Forum block whose highest FRL rate is 10 Gbps on 4 lanes. The FRL byte is 0x59, so the code is 5. | The project compares this dump with the supplied dump. It is not the supplied dump, and it is not assumed to be a different port. |
| Display profiler | `system_profiler SPDisplaysDataType` printed nothing. | Do not treat this virtual Mac as a display example. |

### Could not verify

| Item | What happened | Consequence |
| --- | --- | --- |
| The HDMI specification | Not downloaded. Adopter access is required. | Cite the public overview, the cable page and the Lattice note. |
| CTA-861-J | The current CTA page names CTA-861-J. The timing rows were read from CTA-861-H. | Recheck the rows in CTA-861-J before the chapter is written. |
| A real cable or television | None was connected. The dumps were taken from edid-decode’s sample directory. | Say that the dumps are published real samples, not captures from this machine. |
| VESA’s own E-EDID download | The free-standards page lists E-EDID. The text read was a public copy of Release A, Revision 2. | Recheck the header and checksum rules against VESA’s file. |
| Live HDMI FAQ | The archived FAQ was read. The live FAQ URL was not confirmed. | Prefer the current HDMI.org pages for ARC, eARC and VRR. |
| Deep Color packing on TMDS | Not calculated from the adopter specification. | Keep TMDS labs at 8-bit. Teach the FRL figure from AMD’s public formula, and say what it leaves out. |
| Input Signal Plus and these two dumps | Samsung’s page does not say the EDID changes. No television was available to capture both settings. | Do not claim these two dumps are the same port with the setting off and on. |
| The HDMI pin table | The adopter specification was not downloaded. | Teach the data lanes, DDC, hot plug detect and CEC from the public pages cited above. Do not invent the other pin numbers. |
| A reader’s Mac display report | Not available on this virtual machine. | See it for real stays a reader step. |

### Risks

- A payload rate can be mistaken for a cable rating. The labs keep 11.944 and 17.82 apart.
- A range limit can be mistaken for a mode list. Lab 6 uses the 24-120 Hz range as the trap.
- HDR support can be mistaken for 4K120 support. The project keeps those fields apart.
- A missing HDMI Forum block can be missed if the reader stops at the HDR block. The project decodes that block.
- The two sample dumps can be assumed to be two ports. The project leaves Input Signal Plus open.
- Copy-protection material can turn into a circumvention guide. The chapter stops at what HDCP does.

### Easy to oversimplify

- “Any HDMI cable carries 4K60.” False. The cable page gives different limits.
- “11.944 Gbit/s is the rate 4K60 needs.” False. The TMDS rate is 17.82 Gbit/s.
- “A 24-120 Hz range means 4K120.” False. The supplied dump does not list VIC 118.
- “HDR in the EDID means 4K120 HDR will work.” False. The mode, the Forum block and the cable still have to allow it.
- “4K120 has a TMDS rate.” False. TMDS stops at 18 Gbit/s. 4K120 uses FRL.
- “LED television means the pixels make their own light.” False for an LCD with an LED backlight.

---

## 9. Handoff to the coding agent

Do not choose file names, lab IDs or widget structure. This is a new chapter. Proposed ID: `hdmi`. The chapter title is TV and HDMI. The lead decides the ID if it should differ.

### Decisions already made

1. New chapter, not an expansion.
2. Title: TV and HDMI. Hardware and software.
3. Proposed place: after `#hardware`. Do not edit the hardware placeholder.
4. Proposed need: `#machine`.
5. Project: 90 minutes. Question: Why won't this TV show 4K at 120 Hz with HDR? Offline route required. The Forum decode is part of the answer.
6. Planned time: 175 minutes.
7. HDCP is explained from Digital Content Protection’s pages. No circumvention.
8. The supplied EDID is the real `samsung-q800t-hdmi2.0` sample.

### Still open

The chapter ID, the reading-order number, and whether the lead wants DisplayPort in the same chapter. This brief covers TV and HDMI only.

### Deliverables

1. **Chapter shell** in the book’s shape, with the sections in the time table.
2. **Labs 1 to 9**, offline, with the rules above.
3. **Python A and B**, five thinking exercises, eight checkpoint questions.
4. **Project**, 90 minutes, using the supplied dump.
5. **Time recount** to 160–180. The plan is 175.
6. **Links** to `#machine` and `#hardware`.

### Dependencies

- 2 after the sections they test.
- 4 after the EDID section and the timing section.
- 5 last.

---

*End of brief. TV and HDMI only.*
