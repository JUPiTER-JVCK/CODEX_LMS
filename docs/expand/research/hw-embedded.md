# Research brief: Embedded hardware

This file is a research brief for a later coding agent. It is not the finished chapter. The prose uses British spelling. Every command is **UNTESTED**. No command was executed. No capture was recorded for this brief. Any output shape is a sketch, not a captured run.

Access date for every source fetched for this brief: **25 December 2026** (America/New_York).

The chapter must work without the reader owning a board, a probe, or a logic analyser. The taught path uses captures and in-page labs. Hardware is optional and never required.

The topic tag is `[hw-embedded]`. The chapter ID and title are questions for Gotti, in section 9.

---

## 1. Goals, prerequisites and position in the book

### Position

This would be a **new chapter**. The current map has no embedded-bus chapter.

- `#machine` (chapter 033) teaches transistors, gates and logic levels as switches. It does not teach pins, buses or probes. Its closing line sends the reader to `#hardware`.
- `#hardware` (chapter 034) is a placeholder. The source says “This chapter is being written.” and “Do not fill it, merge it or remove it.” Do not treat it as a prerequisite until it has content. **Question for Gotti.**
- `#rfdev-nrf` already explains GPIO on the nRF52840. It says a debug probe talks to the chip through debug pins when the bootloader itself is overwritten. It also says a serial port is a stream without packets, and it teaches **SLIP** as a way to mark the end of a message on that stream. It does not name UART, I²C, SPI, JTAG or SWD, and it does not teach voltage limits.
- `#formats` teaches what is inside a file. `#codes` teaches shorter, safer, repairable codes. A capture is a new kind of file only in the sense of samples over time.
- `#hack-physical` is about physical access to a machine: an unlocked session, a USB device, booting from other media. It does not teach buses or debug pins.
- The IPsec chapters use **SPI** for security parameters index. That is a different word.

**Proposed place, for Gotti to accept or move:** in Hardware and Operating Systems, after `#hardware` if that chapter is written first. If the placeholder stays empty, after `#machine`, because high and low are already voltages there. Do not insert this chapter into Wireless. The nRF chapter is later, and this chapter must not depend on owning that dongle. Do not place it inside Ethical Hacking: the aim is to read a pin, not to enter a device.

### After this chapter the reader can

- Say why a pin has a voltage limit, a current limit, and a common ground, and why 5 V on a 3.3 V pin can destroy the chip.
- Read a UART frame: idle high, start bit, data bits, optional parity, stop bit, and a baud rate both ends must already share.
- Read an I²C transaction from a capture: START, 7-bit address, read or write, ACK or NACK, data, STOP. Say why the lines need pull-ups.
- Read an SPI transfer: clock, chip select, and the two data lines, and say that the chip’s datasheet fixes the clock mode.
- Name the JTAG pins and the two SWD wires, and say what a debug port can do. Do not teach an attack on a device the reader does not own.
- Open a supplied capture, choose the decoder settings, and say which wrong setting turns the same edges into different bytes.
- Use the Bytes panel or `#HEX` to look at the raw capture file, with the ordinary hex command beside it.

### Before this chapter

Proposed `needs`, at most three:

1. `#machine` — high and low, a switch, a clock as a repeated edge.
2. `#files` — a file, a path, a folder. The published book lists this chapter. The source file was not in `chapters/` under that name when this brief was written; the curriculum map and the built contents still use the ID.
3. `#formats` — bytes and what is inside a file. **Question for Gotti:** `#formats` or `#codes`.

`#rfdev-nrf` is a link for GPIO, the debug probe and SLIP, not a `needs` slot.

### Time and level

- Planned chapter time: **170 minutes**. The project states its own time.
- Level: **intermediate**. The ideas are concrete. The captures are fiddly.

### What this chapter is not

- Not a soldering course and not a shopping list.
- Not the radio chapters. A logic capture stores high or low. IQ samples are `#sdr-basics`. One sentence of contrast is enough.
- Not a firmware-extraction guide. Debug ports are explained so the reader can recognise them and see why a product may lock them.
- Not a second GPIO lesson. Link `#rfdev-nrf`.
- Not a second SLIP lesson. UART produces the bytes. SLIP, already taught in `#rfdev-nrf`, marks messages once those bytes exist.
- Not `#hack-physical`. Physical access is already a hacking chapter. This chapter stays at pins, voltage and captures.

---

## 2. What the book already covers, and what is new

### Already covered

| Where | What | What this chapter does |
| --- | --- | --- |
| `#machine` | Transistor, gate, high and low | Link. Do not reteach gates. |
| `#hardware` | Placeholder only | Do not cite it as teaching. Do not edit it. |
| `#rfdev-nrf` | GPIO, active-low LED, debug probe as recovery, serial stream, SLIP | Link. This chapter adds pin voltages and the buses. It does not reteach SLIP. |
| `#formats` | Bytes, file identity | Link when the reader opens a capture as bytes. |
| `#codes` | Compression, hashes, repair | Link only if Gotti chooses it as the third `needs`. |
| `#sdr-basics` | IQ samples | One sentence: a logic capture is not a radio waveform. |
| `#hack-physical` | Physical and local access | Do not reteach. One link if the chapter mentions that a debug port is a physical path. |
| `#ipsec` and the VPN chapter | SPI as security parameters index | Say once that the letters differ. Do not link IPsec as a source for the bus. |
| iTERMiNAL 7.3.3, fact sheet checked against source at `108f351` | `#HEX` opens a file. Bytes panel has Hexdump and Hashes & Checksums. | Use only those documented tools. Neither is documented as a bus decoder. |

A search of `chapters/` for UART, I²C, I2C, JTAG, SWD, PulseView and sigrok found no teaching of those buses. GPIO appears in the nRF chapter. SPI appears in the IPsec and VPN chapters with the other meaning.

### What is new

Voltage and current safety; common ground; 3.3 V versus 5 V; UART; I²C; SPI; JTAG; SWD; logic analysers; sample captures; decoder settings; the macOS install problems of PulseView.

---

## 3. Section outline with the time budget

### Formula

Minutes = words / 200 + lines of code / 6 + 0.5 per runnable example + 12 per Python exercise + 5 per terminal or thinking exercise + 1 per checkpoint question + 5 per lab. Command cards and the project count as 0.

### Mix

| Item | Count | Minutes |
| --- | ---: | ---: |
| Prose | 11,100 words | 55.5 |
| Code | 90 lines | 15 |
| Runnable examples | 5 | 2.5 |
| Labs | 8 | 40 |
| Python exercises | 2 | 24 |
| Terminal or thinking | 5 | 25 |
| Checkpoint questions | 8 | 8 |
| **Total** | | **170** |

**55.5 + 15 + 2.5 + 40 + 24 + 25 + 8 = 170.**

What is tested, and how often:

- UART frame layout: Lab 2 and Python exercise A. Not a checkpoint.
- Wrong baud rate: the failure in Lab 2, and the project. Not Lab 8 and not a checkpoint.
- 5 V on a 3.3 V pin: Lab 1 and checkpoint 2.
- Common ground: Lab 1 and thinking exercise 1.
- I²C ACK and pull-ups: Lab 3. Pull-ups also thinking exercise 2. NACK also checkpoint 4.
- SPI clock mode: Lab 4 and thinking exercise 3.
- Debug-port names: Lab 5 and checkpoint 6.
- Sample rate: Lab 6 only.
- Channel assignment: Lab 7 only.
- Identifying the bus from the edges: Lab 8 and thinking exercise 4.

### Section budgets

| Section | Words | Code lines | Runnables | Labs | Py | Term | Q | Minutes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening situation and picture | 450 | 0 | 0 | 0 | 0 | 0 | 0 | 2.25 |
| Voltage, current, ground | 1,100 | 6 | 0 | 1 | 0 | 0 | 0 | 11.50 |
| Pins and a capture | 900 | 12 | 1 | 1 | 0 | 0 | 0 | 12.00 |
| UART | 1,400 | 18 | 1 | 1 | 0 | 0 | 0 | 15.50 |
| I²C | 1,500 | 18 | 1 | 1 | 0 | 0 | 0 | 16.00 |
| SPI | 1,300 | 18 | 1 | 1 | 0 | 0 | 0 | 15.00 |
| JTAG and SWD | 1,100 | 6 | 0 | 1 | 0 | 0 | 0 | 11.50 |
| Logic analysers and PulseView | 1,300 | 12 | 1 | 1 | 0 | 0 | 0 | 14.00 |
| Fault finding on a capture | 800 | 0 | 0 | 1 | 0 | 0 | 0 | 9.00 |
| Common mistakes, In short, See it for real, terms | 550 | 0 | 0 | 0 | 0 | 0 | 0 | 2.75 |
| Practice | 700 | 0 | 0 | 0 | 2 | 5 | 8 | 60.50 |
| **Sum** | **11,100** | **90** | **5** | **8** | **2** | **5** | **8** | **170** |

Word check: 450 + 1,100 + 900 + 1,400 + 1,500 + 1,300 + 1,100 + 1,300 + 800 + 550 + 700 = 11,100.

Minute check: 2.25 + 11.50 + 12.00 + 15.50 + 16.00 + 15.00 + 11.50 + 14.00 + 9.00 + 2.75 + 60.50 = 170.

The coding agent recounts after the text exists. If the measured time falls outside 160–180, adjust worked capture reading. Do not add a second UART exercise to buy minutes.

### Chapter shape

The usual shape from `docs/restructure/STYLE.md`. See it for real uses the supplied capture. It does not assume a probe or PulseView.

---

## 4. Research notes per section, with sources

### Versions, licences, platforms

| Thing | Fact on 25 December 2026 | Source |
| --- | --- | --- |
| PulseView release tarball | **0.4.2**. The downloads page recommends nightly builds. | https://sigrok.org/wiki/Downloads |
| sigrok-cli release tarball | **0.7.2** | same |
| libsigrok release | **0.5.2** | same |
| libsigrokdecode release | **0.5.3** | same |
| macOS downloads, table | “Requires OS X 11 (Big Sur) or higher.” The release row lists PulseView 0.4.2 (64bit) for Mac. | same |
| macOS downloads, Mac section | “Nightly DMG binaries (64 bit x86 only; require OS X 12 Mojave or higher).” Mojave is macOS 10.14. The page’s own words disagree with Apple’s numbering and with the table above. | same |
| Mac OS X wiki | Nightly DMG, “64bit x86 only; require OSX 10.9 Mavericks or higher.” | https://sigrok.org/wiki/Mac_OS_X |
| Apple silicon | No official arm64 DMG on the downloads page. | Downloads page |
| PulseView licence | GNU GPL, version 3 or later | https://sigrok.org/wiki/PulseView |
| libsigrok licence | GNU GPL, version 3 or later | https://sigrok.org/wiki/Libsigrok |
| UART, I²C and SPI decoders | Each decoder page says licence GPLv2+ | https://sigrok.org/wiki/Protocol_decoder:Uart , https://sigrok.org/wiki/Protocol_decoder:I2c , https://sigrok.org/wiki/Protocol_decoder:Spi |
| sigrok-dumps | Public domain unless a file says otherwise | https://sigrok.org/wiki/Example_dumps |
| Homebrew `pulseview` | `https://formulae.brew.sh/formula/pulseview` returned 404 | fetch, 25 December 2026 |
| FreeBSD port | `science/pulseview` 0.4.2_10, deprecated since 25 November 2026, scheduled for removal on 1 January 2027, reason “Depends on unsupported Qt5.” This is a packager decision, not a sigrok release note. **LIKELY TO CHANGE.** | https://portstatus.org/science/pulseview/ |
| I²C specification | UM10204, revision 7.0, 1 October 2021 | https://www.nxp.com/docs/en/user-guide/UM10204.pdf |
| JTAG standard status | IEEE 1149.1-2013, published 13 May 2013, status Inactive-Reserved, inactivated 21 March 2024. P1149.1 is the active revision project. The page lists no active 1149.1 standard. | https://standards.ieee.org/ieee/1149.1/4484/ |
| JTAG pin names | The IEEE page fetched here does not name the pins. Microsemi application note AC160, May 2012, says four pins are required: TMS, TCK, TDI and TDO, and TRST is optional. That note describes particular FPGA families. | https://ww1.microchip.com/downloads/aemdocuments/documents/fpga/ApplicationNotes/ApplicationNotes/sx_sxajtag_an.pdf |
| SWD | Arm Debug Interface Architecture Specification ADIv6.0, issue D, 25 February 2022, document IHI 0074D. SWD uses SWDIO and SWCLK. A transfer has a packet request, an acknowledge, and a data phase when the transfer needs one. The specification says it does not describe physical characteristics such as signal timings. The issue and date are from the document’s own change history. | https://support.arm.com/documentation/ihi0074/latest/ |

Do not print a minimum macOS version for PulseView until the three sigrok pages are reconciled. Quote the disagreement, or recheck.

### Opening situation and picture

**Situation:** a board prints nothing useful on USB. Someone has clipped a logic analyser to three pins and saved a capture. The question is what those pins said. No board is required: the capture is in the project folder.

**Picture:** three traces against time, a shared ground, and a note of the voltage the capture was made at. Label which trace is which only after the reader has a reason to care.

### Voltage, current, ground

`#machine` already said a high is a voltage. This section adds the limits.

Raspberry Pi documentation, accessed 25 December 2026, is one public example, not a rule for every chip:

- GPIO pins operate at 3.3 V and are not 5 V tolerant. Never apply 5 V directly to a GPIO pin.
- One GPIO pin can supply up to 16 mA. All GPIO pins together can supply up to 50 mA.
- The header also has 3.3 V and 5 V power pins. Those power pins are not GPIO pins.
- Check header orientation before applying power.
- `GP2` (SDA) and `GP3` (SCL) have fixed 1.8 kΩ pull-up resistors.

Source: https://www.raspberrypi.com/documentation/computers/raspberry-pi.html

The chapter must say: the number that matters is the **datasheet of the chip in front of you**. A 5 V signal and a 3.3 V input must not be joined without a level shifter. A logic analyser input also has a limit.

Saleae’s supported-voltages page, accessed 25 December 2026, shows why one analyser limit must not be copied onto another model. Logic 8 records a low at or below 0.6 V and a high at or above 1.2 V, and its over-voltage protection is stated as ±25 V. The first-generation Logic has over-voltage protection to ±15 V, and the page says that protection is not meant for continuous operation outside −0.5 V to 5.25 V. Logic 4’s page says its ±25 V protection is enough for direct RS-232. The first-generation Logic page says that device is unsuitable for safe direct recording of RS-232. https://www.saleae.com/support/specifications-hardware/electrical-characteristics/supported-voltages **LIKELY TO CHANGE** by model. The chapter uses Saleae only as an example. It does not require a Saleae, and it does not state a price.

**Common ground.** Two boards can agree on high and low only if they share ground. Say this before any bus.

**Safety rules for the chapter.**

- No mains voltage. This chapter stays at logic voltages.
- Power off before moving a clip.
- Do not connect an output to another output.
- The offline path never asks the reader to touch a pin.

### Pins and a capture

A logic analyser samples each input at a fixed rate and stores high or low. If the sample rate is too low, a short pulse can fall between samples. This brief did **not** find “four samples per bit” in a sigrok standard page. Say “several samples per bit”, or label any number as a teaching rule of the lab.

A book capture needs a note: which channel was which pin, the sample rate, and the voltage. The reader opens the supplied file. The project does not require the analyser that made it.

`#HEX` can show the file as bytes. The Bytes panel Hexdump tool can show bytes. Ordinary command beside it: `hexdump -C FILE` or `xxd FILE`. **UNTESTED.** Do not claim either panel decodes UART. The fact sheet lists Structure parsers for other formats. It does not list a sigrok session parser.

`#rfdev-nrf` already said a serial port is a stream without packets. Link that sentence when the reader first sees UART bytes. SLIP stays in the nRF chapter.

### UART

There is no single public UART wire standard comparable to UM10204. The sigrok UART decoder page, accessed 25 December 2026, describes the framing the tools expect:

- idle high; one start bit, always low;
- 5 to 9 data bits, usually least-significant bit first;
- optional parity; one or more stop bits;
- both ends must already share a baud rate; 9600 and 115200 are common;
- UART can be one way; SPI is always full duplex;
- a line may be inverted, so idle is then low;
- a missing stop bit is a frame error; a wrong parity bit is a parity error.

https://sigrok.org/wiki/Protocol_decoder:Uart

The same page calls the decoder “a.k.a. RS232”. The chapter must not copy that. RS-232 is an electrical standard with different voltages. A 3.3 V UART pin is not an RS-232 pin. The Saleae page above shows that some analysers can record RS-232 and some older ones cannot. Name the model if that warning is used.

TX of one side goes to RX of the other. A capture of one wire is one direction.

The decoder page says that a capture started with no pre-trigger can miss the first start bit. That is a tool note, not a protocol rule. Mention it only in the optional PulseView path, and only after someone has seen it. It was not reproduced for this brief.

### I²C

UM10204 revision 7.0, accessed 25 December 2026:

- Revision 7 changed “master/slave” to “controller/target”.
- Two lines, SDA and SCL, each connected to a supply through a pull-up. When the bus is free, both are high. Outputs are open-drain or open-collector.
- Standard-mode up to 100 kbit/s; Fast-mode up to 400 kbit/s; Fast-mode Plus up to 1 Mbit/s; High-speed mode up to 3.4 Mbit/s. The abstract also names Ultra Fast-mode, unidirectional, up to 5 Mbit/s. Mention Ultra Fast-mode in one sentence. Do not build a lab on it.
- Data is transferred most-significant bit first.
- START: SDA falls while SCL is high. STOP: SDA rises while SCL is high. The controller generates START and STOP.
- After every byte, a ninth clock for ACK or NACK. ACK is SDA low. NACK is SDA high.
- The first byte after START is a 7-bit address, most-significant bit first, then a read/write bit. 10-bit addressing exists; mention it and do not build the labs on it.
- Clock stretching: some targets hold SCL low.

The sigrok I²C decoder page still says master and slave, and it cites NXP manual v5. Prefer UM10204 revision 7 for the protocol. Use the decoder page only for tool behaviour. The decoder page includes an example `sigrok-cli` transcript. **Do not copy that transcript.**

Missing pull-ups: the lines cannot rise. The chapter may show that as a fault. Do not invent a resistor value for a generic board. The 1.8 kΩ figure is the Raspberry Pi’s on-board value only.

### SPI

No single standard document was found. The sigrok SPI decoder page, accessed 25 December 2026, says “See Wikipedia for a detailed protocol specification.” It requires CLK. MISO, MOSI and CS# are optional probes. Options include `cs_polarity`, `cpol`, `cpha`, `bitorder` and `wordsize`. https://sigrok.org/wiki/Protocol_decoder:Spi

Do not treat Wikipedia as the source of truth. The chip datasheet defines clock polarity and phase, the sampling edge, bit order, chip-select polarity, and voltage.

Four common wires: clock, controller-out, controller-in, chip select. The decoder page uses MISO and MOSI. **Question for Gotti:** which names the chapter uses. Until then, the brief uses clock, controller-out, controller-in and chip select, and mentions MOSI and MISO once.

### JTAG and SWD

**JTAG.** IEEE 1149.1 defines a test access port and boundary scan. The IEEE SA page, accessed 25 December 2026, says 1149.1-2013 is inactive-reserved as of 21 March 2024, and that no active standard is listed in that family while P1149.1 is open. The 2013 standard text was not read.

Teach the pin names from the Microsemi note, and say they are the names that note gives for IEEE 1149.1: TCK, TMS, TDI, TDO, and optional TRST. Do not invent TAP state-machine details. If the chapter needs the state names, the coding agent must read the standard or a vendor manual that quotes it, and cite that reading. Do not cite an unofficial copy of an older edition as if it were the current standard.

**SWD.** ADIv6.0 issue D:

- one bidirectional data pin, SWDIO, and a clock pin, SWCLK;
- an operation has a packet request, an acknowledge response, and a data phase when the transfer needs one;
- the specification does not describe physical timings.

Arm’s 2009 note “Low Pin-count Debug Interfaces for Multi-device Systems” says SWDIO and SWCLK can be overlaid on JTAG TMS and TCK, and that a Serial Wire/JTAG Debug Port can select either protocol. That note is older than ADIv6. Use it only for the overlay and the two-pin claim, and cite ADIv6 for the protocol. https://developer.arm.com/-/media/Arm%20Developer%20Community/PDF/Low_Pin-Count_Debug_Interfaces_for_Multi-device_Systems.pdf

`#rfdev-nrf` already says a debug probe uses debug pins. Link that sentence. This chapter names SWD and JTAG.

**Scope.** A debug port can halt a processor and read memory. On a device the reader owns, that is how firmware is recovered, as the nRF chapter already says. The chapter does not give a procedure for attaching to a device the reader does not own, and does not discuss bypassing a locked debug port. A search of `#defend` for JTAG found no such section. Do not invent a link.

### Logic analysers and PulseView

PulseView is the viewer. sigrok-cli is the command-line tool. Both are GPL-3.0-or-later. The protocol decoders named above are GPLv2+.

**macOS conflict, recorded 25 December 2026.**

- Official Mac DMGs are x86_64 only.
- The downloads table, the Mac section of the same page, and the Mac OS X wiki disagree about the minimum macOS version. The Mac section says “OS X 12 Mojave”, which is not a real Apple version name.
- GitHub issue 77, “Nightly does not open on macOS 15”, was open. It was updated 22 November 2026. A comment that day says the failure still happens on an Intel Mac running macOS 13.7.6. Earlier comments describe a missing library and a Python path baked in from the build machine. https://github.com/sigrokproject/pulseview/issues/77
- The Mac wiki says Homebrew sigrok formulae are not maintained by the project.
- The Homebrew formula URL for `pulseview` returned 404.
- FreeBSD deprecated its PulseView port on 25 November 2026 because the port depends on Qt5. That does not by itself prove the Mac DMG uses Qt5. Recheck before writing “PulseView requires Qt5” as a Mac fact.

**Taught path:** the reader does not need PulseView to finish the chapter. The in-page labs use the supplied sample tables. If PulseView opens, See it for real says how to open the capture. If it does not open, the chapter says so and points at the lab. Do not tell the reader to patch the app. Those commands were not tested, and they are not a beginner step.

Optional hardware later: a USB serial adapter may need a vendor driver. WCH’s macOS driver page, accessed 25 December 2026, lists file version 2.1, updated 31 August 2026, for CH340 and related chips. https://www.wch.cn/downloads/CH341SER_MAC_ZIP.html The Homebrew cask `wch-ch34x-usb-serial-driver`, version 2.1, says the cask needs a kernel extension and approval in System Settings, and that it is built for Intel and needs Rosetta 2 on Apple silicon. The cask page points at `CH34XSER_MAC_ZIP.html`, a different path from the page that was fetched. **LIKELY TO CHANGE.** The chapter does not require this driver. Recheck both URLs before printing either.

**Security incidents.** Searches on 25 December 2026 found no CVE listed for PulseView on the Gentoo, Open Hub, FreeBSD VuXML and Arch libsigrok pages that were returned. A Fedora bug from September 2026 about invalid escape sequences in libsigrokdecode was a Python warning, closed as a packaging fix, not a published vulnerability. Say “no advisory found on 25 December 2026”, not “the tools are safe”. A capture from a stranger is still untrusted input to a parser. The book ships its own captures.

Saleae’s application is proprietary. The chapter does not require it.

### Fault finding

Order: common ground, voltage, which pin is which, sample rate, decoder settings, then the bytes. A clean-looking decode with the wrong baud rate is a trap. The project includes that trap. The chapter text explains it once, in the UART section.

### What is simplified

Labs draw ideal edges. Real I²C edges rise through the region between low and high. Saleae’s page says a slow I²C edge can sit between the Logic 8 thresholds. The lab may mention that. It must not pretend to have measured a real rise time.

---

## 5. Analogy, pictures and lab specifications

### Main analogy

**A conversation in a corridor, written down by a clerk who only notes whether each wire is high or low.**

- Voltage is how high “high” is. A level the listener cannot take damages the listener.
- Ground is the floor both speakers stand on. Without it, high and low are not the same height.
- UART is two people speaking, each keeping their own count of time, on separate wires.
- I²C is one clock wire and one data wire. A speaker may only pull a wire down. A resistor pulls it back up. Data goes most-significant bit first.
- SPI is a clock and a chip-select, with data able to move both ways on every tick. The chip’s datasheet says which clock edge counts.
- JTAG and SWD are the service hatch, not the conversation the product has with its user.
- The capture is the clerk’s notebook. The decoder is a reading of that notebook. A wrong baud rate is a wrong reading of the same notes.

**Where it breaks.** Wires are not voices: a slow edge is neither high nor low for a moment. The clerk samples, and can miss a pulse between samples. I²C’s “pull down only” is electrical. A debug port can stop the processor. A corridor conversation cannot.

### Pictures

1. Opening picture: three traces, time left to right, ground named.
2. Voltage: a 3.3 V pin, a 5 V source, a level shifter between them.
3. UART frame: idle, start, eight data bits, stop. Mark least-significant bit first.
4. I²C: START, address, ACK, data, STOP, pull-up resistors. Mark most-significant bit first.
5. SPI: chip select, clock, two data lines, one mode labelled from a datasheet card that belongs to the lab.
6. JTAG pins and the SWD two-wire port, side by side.
7. Sample rate: a pulse narrower than the gap between samples, missed.

Original drawings only. Do not copy the sigrok wiki screenshots.

### Accessibility rules for every lab

Offline. Keyboard. One column at about 390 px. Light and dark, state not by colour alone. Reduced motion: step buttons, no required animation. Say when the lab is a simplified model.

### Lab 1 — Voltage and ground (fault to diagnose)

- **Teaches:** 5 V on a 3.3 V input can destroy the pin; without common ground, high and low are undefined.
- **Reader controls:** source voltage 3.3 or 5; target rated 3.3 or 5; ground connected or not.
- **On screen:** “safe to connect”, “will damage the 3.3 V pin”, or “levels are undefined: no common ground”.
- **Rules:** if ground is off, the result is undefined, even when the voltages match. If the source is 5 and the target rating is 3.3, the result is damage. Otherwise the model says safe. The model does not include current.
- **Failure to discover:** 5 V source, 3.3 V target, ground connected.
- **Sketch:** three selectors and one result sentence.
- **Offline:** yes. **Simplified:** no current, no real chip.

### Lab 2 — UART frame (step-through)

- **Teaches:** start bit, eight data bits least-significant bit first, stop bit, baud rate.
- **Reader controls:** Next / Back; wire baud 9600 or 115200; decoder baud 9600 or 115200.
- **On screen:** the frame; the byte in hex; if the two baud rates differ, a wrong byte and a warning.
- **Rules:** idle high. Start low. Eight data bits, least-significant bit first. No parity. One stop bit high. The teaching byte is `0x4B`. The lab computes the bits. It does not load a recorded capture.
- **Failure to discover:** wire at 115200, decoder at 9600.
- **Sketch:** bit ruler, Back, Next, decoded byte.
- **Simplified:** perfect edges, exact baud.

### Lab 3 — I²C transaction (step-through)

- **Teaches:** START, address most-significant bit first, write bit, ACK, one data byte, STOP, pull-ups.
- **Reader controls:** step; “target present”; “pull-ups fitted”.
- **On screen:** SDA and SCL; decoded address; ACK or NACK.
- **Rules:** the lab address is `0x50`, a teaching address, not a claim about a real part. The address byte for a write is `0xA0`. Target present: ACK, SDA low on the ninth clock. Target absent: NACK, SDA high. Pull-ups missing: both lines stay low after the controller releases them, and the step says the capture cannot be read as I²C.
- **Failure to discover:** no pull-ups.
- **Sketch:** two traces and a decode line.
- **Simplified:** ideal edges.

### Lab 4 — SPI mode (comparison)

- **Teaches:** the same edges decode differently under two clock modes.
- **Reader controls:** mode 0 or mode 3; bit order most-significant bit first or least-significant bit first.
- **On screen:** clock, controller-out, controller-in; the decoded byte for the chosen mode.
- **Rules:** a fixed teaching waveform, invented for the lab. The datasheet card says mode 3 and most-significant bit first. The lab states which edge it samples in each mode. Do not claim a real chip uses this waveform.
- **Failure to discover:** leave mode 0 selected.
- **Sketch:** datasheet card, mode selector, two decoded bytes.
- **Simplified:** the datasheet card is part of the lab.

### Lab 5 — Which debug port (comparison)

- **Teaches:** JTAG uses more pins; SWD uses clock and data; two UART wires are not SWD.
- **Reader controls:** pick a pin list.
- **On screen:** the port name, and one sentence on what it is for.
- **Rules:** TCK, TMS, TDI, TDO means JTAG. SWCLK and SWDIO means SWD. TX and RX means UART, not a debug port. A mixed list means “not one port”.
- **Failure to discover:** call SWDIO and SWCLK a UART because there are two wires.
- **Sketch:** pin chips and a name.
- **Simplified:** real boards use other names. The lab says so.

### Lab 6 — Sample rate (slider)

- **Teaches:** a sample rate that is too low can miss a short pulse.
- **Reader controls:** slider for samples per UART bit, from 1 to 8.
- **On screen:** the true pulse and the sampled trace.
- **Rules:** the pulse width equals one bit. Samples fall on a fixed grid. If no sample lands inside the low pulse, the lab reports the pulse as missed. That threshold is the lab’s rule. It is not a quoted standard.
- **Failure to discover:** one sample per bit, pulse missed.
- **Sketch:** slider, two traces, “seen” or “missed”.
- **Simplified:** ideal pulse, fixed grid.

### Lab 7 — Build the decode (assignment)

- **Teaches:** channel assignment is part of the decode.
- **Reader controls:** assign channel 0, 1 and 2 to SCL, SDA, or unused; press Decode.
- **On screen:** if SCL and SDA are swapped, the decode fails, and the lab says so.
- **Rules:** in the teaching capture, channel 1 is SCL and channel 0 is SDA. Any other assignment of those two fails. Channel 2 may be unused.
- **Failure to discover:** swap SCL and SDA.
- **Keyboard:** select a channel, then choose the pin from a menu. Dragging is optional.
- **Simplified:** one short capture, invented for the lab.

### Lab 8 — Which bus is this? (fault to diagnose)

- **Teaches:** identify the bus from the edges before trusting a decode.
- **Reader controls:** choose UART, I²C or SPI.
- **On screen:** a short teaching trace. Correct answer: UART, because one line idles high and shows start bits, and no line is a clock.
- **Rules:** the trace has no clock. A third channel is present and never moves. The lab does not ask for a baud rate. Baud rate is Lab 2 and the project.
- **Failure to discover:** pick SPI because three channels are visible.
- **Sketch:** trace and three bus choices.
- **Simplified:** this is not the project file.

Eight labs. Kinds: fault, step-through, comparison, slider, assignment.

---

## 6. Exercises and checkpoint questions with answers

Hints move one step. Commands **UNTESTED**.

### Python exercise A — UART frame

**Task.** Write `uart_byte(bits)`. `bits` is a list of 0 and 1, one sample per bit, in this order: start, eight data bits least-significant bit first, stop. Return the integer byte. Raise `ValueError` if the list is not 10 bits long, if the start bit is not 0, or if the stop bit is not 1.

**Hint.** The first data bit is the least significant bit. `0x4B` is the bits `1,1,0,1,0,0,1,0` in that order, after the start bit.

**Solution sketch.** Check the length, the start bit and the stop bit. Sum `bits[1 + i] << i` for `i` from 0 to 7.

**Why.** Reading the eight data bits as a left-to-right binary number gives a different byte. A missing stop bit is a frame error, not a byte.

**Starter fault.** Treat the eight data bits as most-significant bit first. The check for `0x4B` fails.

### Python exercise B — I²C samples

**Task.** Write `i2c_first_byte(samples)`. `samples` is a list of `(sda, scl)` pairs of 0 and 1. Find the first rising edge of SCL after a START. START is SDA falling while SCL is high. Read eight data bits on the next eight rising edges of SCL, most-significant bit first. The next rising edge is the ACK bit. Return `(byte, ack)` where `ack` is true when that ninth SDA sample is 0. Raise `ValueError` if there is no START or if there are not nine rising edges after it.

**Hint.** I²C sends the most significant bit first. UART, in exercise A, sends the least significant bit first.

**Why.** The same list of highs and lows means different bytes on the two buses. The address is the top seven bits of the first byte. A write to teaching address `0x50` is the byte `0xA0`.

**Starter fault.** Read the bits least-significant bit first, as in exercise A.

This exercise is harder than “return the changed samples”. It has to find START, respect the clock, and keep the ACK bit separate from the data byte.

### Thinking 1

**Task.** Two boards are joined by one signal wire. Their grounds are not joined. What can the receiving pin not know?

**Answer.** Whether the wire is high or low. Those levels are voltages relative to ground.

**Why.** A capture, and a chip, need a common ground.

### Thinking 2

**Task.** An I²C capture shows SDA staying low after the controller releases it. Name the most likely missing part.

**Answer.** The pull-up resistor. Open-drain outputs can only pull the line down. UM10204 revision 7.0.

**Why.** A line that cannot rise is not a mystery byte.

### Thinking 3

**Task.** Why can the same SPI capture yield two different bytes?

**Answer.** The clock mode or the bit order differs from the chip’s datasheet.

**Why.** The decoder settings are part of the reading. There is no single SPI document that overrides the datasheet.

### Thinking 4

**Task.** A capture has one line that idles high and falls for a start bit, and no clock line. Which bus is it?

**Answer.** UART. I²C and SPI both have a clock.

**Why.** The edges name the bus before any decoder setting is trusted.

### Thinking 5

**Task.** The official PulseView download for a Mac is an x86 DMG, and issue 77 says the nightly may fail to open. What can the reader still do?

**Answer.** Use the in-page labs and the supplied capture. The chapter does not require the app.

**Why.** The Mac build is an x86 nightly with an open launch report, last confirmed by a comment on 22 November 2026.

### Checkpoint

1. **What does a logic analyser store for each sample?** High or low, not a radio waveform.
2. **May a 5 V signal enter a pin rated 3.3 V?** No. Use a level shifter, or a signal that matches the pin.
3. **Which I²C condition is SDA falling while SCL is high?** START.
4. **SDA high on the ninth clock means?** NACK.
5. **Who decides the SPI clock mode?** The chip’s datasheet.
6. **Name the two SWD signals.** SWCLK and SWDIO.
7. **A UART frame ends without a stop bit. What is that error called?** A frame error.
8. **Does this chapter require a logic analyser?** No. The captures and the labs are enough.

UART start-bit shape is not a checkpoint. Lab 2 and exercise A already test it. Wrong baud rate is not a checkpoint. Lab 2 and the project already test it. Bit order is taught in the UART and I²C sections and used in the two Python exercises. It is not also a checkpoint.

---

## 7. The project

**Question.** What is this board saying on its pins?

**Level.** Intermediate.  
**Time.** 75 minutes, unless Gotti sets another time. Not part of the chapter total.  
**Needs.** This chapter. No board. No analyser. PulseView is optional.

### Files to ship

- One UART capture made for the book, with a note of sample rate, channels and voltage. If no board is available, ship a synthetic capture and label it **synthetic, not recorded from a board**.
- One shorter I²C capture, real or synthetic, labelled the same way.
- A pin note: which channel was meant to be which signal. The reader may disagree with the note and must say why.
- A text export of the samples, so the project works when PulseView does not open.
- No firmware image, no key, and no dump from a device the author does not own.
- Do not invent the bytes of these files in the chapter. The files have to be made, then described from the files.

### Loop

1. **Question.** What did the pins say, and which settings does that reading depend on?
2. **Collect.** Hash the shipped files with `shasum -a 256`. Open the text export. If PulseView or sigrok-cli runs, open the session file as well. **UNTESTED.**
3. **Inspect.** Identify the bus from the edges before decoding. For UART, set the baud rate from the capture note or from the bit width. Look at the raw file in `#HEX` or the Bytes Hexdump, beside `hexdump -C`.
4. **Explain.** The message, the settings used, and one wrong baud rate, with the wrong reading kept in the notes.
5. **Report.** What the board said, the evidence, and what was not checked. If the capture is synthetic, the report says so.

### Expected evidence

- The report names the bus from the edges, not from the file name.
- The baud rate or the I²C address is shown from the capture.
- A wrong baud rate is tried, and the wrong reading stays in the notes.
- The hash of the shipped file is recorded.

### Rubric

| Grade | What is there |
| --- | --- |
| Pass | Bus identified, message or address reported, one wrong baud rate shown, limits stated |
| Strong | Raw bytes checked in a hex viewer; channel note confirmed or corrected; synthetic label respected |
| Fail | A device the reader does not own is probed; a random capture from the internet is treated as the evidence; output is invented |

### Stretch

Decode the I²C capture as well, and say what a NACK looks like if the address is wrong. Any PulseView screenshot is the reader’s own.

### Offline route

The whole project works offline. The text export is enough. PulseView is optional. No account.

### iTERMiNAL

Bytes panel Hexdump, and `#HEX` to open the file. Ordinary commands: `hexdump -C` and `shasum -a 256`. Do not claim a bus decoder in iTERMiNAL. The fact sheet does not document one.

---

## 8. Risks, disputed points and anything you could not verify

### Could not verify

| Item | What happened | Consequence |
| --- | --- | --- |
| IEEE 1149.1-2013 full text | Not read. The standard is not openly fetched here. | No TAP state names until someone reads the standard or a cited vendor manual. Pin names are cited from Microsemi AC160, not from the IEEE page. |
| AMD UG570 TAP page | The page is a JavaScript shell. The fetch did not return the pin table. | Do not cite UG570 until the text is read. |
| “Four samples per bit” | Not found on a sigrok standard page. | Do not print it as a requirement. |
| PulseView on a Mac | Not launched for this brief. | Do not claim the DMG opens or fails on a specific Mac beyond issue 77. |
| Homebrew sigrok packages | Formula URL returned 404. | No `brew install pulseview` line. |
| Minimum macOS for the DMG | Three sigrok pages disagree, and one says “OS X 12 Mojave”. | Do not print one number yet. |
| Whether the Mac DMG uses Qt5 | FreeBSD deprecated its port for Qt5. The DMG was not inspected. | Do not transfer the FreeBSD reason to the Mac download without a check. |
| Saleae prices and current model list | Only the voltage page was read. | Do not state prices. |
| Whether `#defend` discusses locked debug ports | Search found no JTAG section. | Do not link. |
| Real capture contents | None recorded. | Do not invent project bytes. |
| CH340 driver on current macOS | Vendor page and Homebrew cask only. The two pages use different download paths. | Optional note, not a required step. Recheck URLs. |
| sigrok security history | No advisory found in the searches made. | Say none found, with the date. |
| Source file for `#files` | The ID is in the curriculum map and in `dist/toc.json`. A `chapter('files'` call was not found under `chapters/`. | Cite the map. Do not claim a source file that was not found. |
| Arm document page body | https://support.arm.com/documentation/ihi0074/latest/ identifies ADIv6.0 and offers a PDF. The protocol claims come from the issue D text read for this brief, not from that short landing page. | Keep the citation. Recheck the PDF issue when the chapter is written. |

### Risks

- The chapter can turn into a hardware shopping list. The offline path is the course.
- A wrong decoder setting can look like a successful decode. The project must include one wrong baud rate.
- Voltage figures copied from the Pi page can be applied to a chip with a different limit. Point at the datasheet.
- Debug-port text can slide into an attack procedure. Keep it at recognition.
- macOS readers may spend the chapter fighting PulseView. The labs must stand alone.
- SPI and IPsec both use the letters SPI.
- SLIP is already taught. A serial-port section that reteaches message framing would overlap `#rfdev-nrf`.

### Disputed or easy to oversimplify

- Master/slave versus controller/target. UM10204 revision 7 uses controller and target. The sigrok decoder page still uses the older pair. Use controller and target, and mention the older pair once.
- MOSI/MISO versus controller-out/controller-in. Ask Gotti.
- The sigrok UART page says “a.k.a. RS232”. The voltages differ. Do not merge them.
- IEEE 1149.1-2013 is inactive-reserved, and the IEEE page lists no active replacement yet. Do not call 1149.1-2013 the current active edition.
- Saleae models disagree about RS-232 and about over-voltage limits. Name the model.

### Review of this brief

Checked on 25 December 2026, before the draft pull request.

**Overlap with existing chapters.** GPIO, the debug probe, the serial byte stream and SLIP stay in `#rfdev-nrf`. Gates and high/low stay in `#machine`. Bytes stay in `#formats`. IQ samples stay in `#sdr-basics`. Physical access stays in `#hack-physical`. IPsec SPI is a different word. `#hardware` is an empty placeholder and is not cited as teaching.

**One idea tested too often.** UART framing is Lab 2 and Python exercise A. Wrong baud rate is Lab 2 and the project. Lab 8 asks only which bus the edges show. Voltage damage is Lab 1 and checkpoint 2. I²C NACK is Lab 3 and checkpoint 4. Bit order is used in the two Python exercises and is not a checkpoint. Checkpoint 7 asks for the name of a frame error, which the UART section teaches and which no lab asks the reader to name.

**Current versions.** Release tarballs on 25 December 2026: PulseView 0.4.2, sigrok-cli 0.7.2, libsigrok 0.5.2, libsigrokdecode 0.5.3. Nightly builds are what the downloads page recommends. The brief does not tell the reader to install them as the required path.

**macOS conflicts.** Official DMGs are x86 only. Issue 77 was still open, with a comment dated 22 November 2026. The three sigrok pages disagree about the minimum macOS version. The Homebrew formula was not found. An optional CH340 driver cask needs a kernel-extension approval and, according to Homebrew, Rosetta on Apple silicon. AirPlay and port 5000 do not arise: this chapter opens local files.

**Known security incidents in the tools it teaches.** No PulseView or sigrok CVE was found on the pages searched on 25 December 2026. The Fedora escape-sequence bug is recorded as a packaging fix, not as a vulnerability. Capture files remain untrusted input. Debug ports are not an exercise in reading another person’s device.

---

## 9. Handoff to the coding agent

Do not choose file names, lab IDs or widget structure. Do not edit `#hardware`.

### Deliverables

1. **Chapter shell** in the book’s shape. Finish: opening, sections, mistakes, practice, See it for real, terms, link onward.
2. **Opening situation and picture.** Finish: a capture is on the desk; no board is required.
3. **Voltage section and Lab 1.** Finish: 5 V into a 3.3 V pin is shown as damage; missing ground is undefined. Pi figures are labelled as one board.
4. **Capture section.** Finish: sample rate, channels, and a hex view with `#HEX` or Bytes beside `hexdump -C`. Link the serial-stream sentence in `#rfdev-nrf`. Do not reteach SLIP.
5. **UART section, Lab 2, runnable model, Python A.** Finish: least-significant bit first; wrong baud gives a wrong byte. No checkpoint repeats the frame layout or the baud-rate trap.
6. **I²C section, Lab 3, Python B.** Finish: START, ACK, NACK, pull-ups, most-significant bit first, controller and target. Cite UM10204 revision 7.0.
7. **SPI section and Lab 4.** Finish: the datasheet decides the mode; MOSI and MISO mentioned once.
8. **JTAG and SWD section and Lab 5.** Finish: pin names cited; no attack procedure; IEEE inactive-reserved status stated; no invented TAP states; ADIv6 cited for SWDIO and SWCLK.
9. **Analyser section, Lab 6 and Lab 7.** Finish: missed pulse; swapped channels. macOS install limits stated. No untested brew line. No printed minimum macOS version until the pages agree.
10. **Lab 8 and fault-finding section.** Finish: bus identified from edges. Lab 8 does not ask for a baud rate.
11. **Five thinking exercises and eight checkpoint questions** as section 6.
12. **Project** with real or clearly synthetic captures, hashes, offline route, and the Bytes or `#HEX` step. The wrong-baud step stays in the project.
13. **Time recount.** Finish: measured time inside 160–180. The plan is 170. Do not pad with a repeated exercise.
14. **Links** to `#machine`, `#rfdev-nrf`, `#formats`, and `#sdr-basics` only for the one-sentence contrast. Link `#hack-physical` only if the text mentions physical access.

### Dependencies

- 1 before the rest.
- 3 before 5, 6 and 7. Voltage and ground come first.
- 4 before 9 and 12.
- 5, 6 and 7 before 10.
- 8 after 4. It does not depend on SPI.
- 11 after the sections they test.
- 12 after 10.
- 13 last.

### Questions only Gotti can answer

1. Where does the chapter sit, given that `#hardware` is still a placeholder and must not be edited?
2. What chapter ID and title? The research file uses the topic tag `hw-embedded`.
3. Is the third prerequisite `#formats` or `#codes`?
4. SPI signal names: MOSI and MISO, or controller-out and controller-in?
5. May the project ship synthetic captures if no board is available to record from?
6. Should PulseView be mentioned as optional only, given the Mac DMG problems?
7. Is 75 minutes right for the project?

---

*End of brief. Embedded hardware only.*
