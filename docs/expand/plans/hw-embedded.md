# Build plan: Embedded Hardware

This plan is for chapter `hw-embedded`. Gotti approved it on 25 December 2026, with the additions in the approval section below. The chapter may now be built.

Brief: `docs/expand/research/hw-embedded.md`. Checks: `docs/expand/research/hw-embedded-checks.py`. The brief is unverified in places. Every claim the chapter prints is rechecked against the cited source or a real run on the day of writing.

## Identity

| Item | Value |
| --- | --- |
| ID | `hw-embedded` |
| Title | Embedded Hardware: What the Pins Say |
| Part | Hardware and Operating Systems (`found`) |
| Place | After `#hardware`, before `#os-internals` |
| Level | intermediate |
| Planned time | 170 minutes. Recount after the text exists. Stay inside 160–180. |
| Project time | 75 minutes, stated on the project |

`#hardware` stays the placeholder. Do not edit it, fill it, or list it as a prerequisite.

Note, 28 December 2026: the rule not to write `hardware` is replaced. `docs/media/PLAN.md`, decision 1, lets agents write it.

Proposed `needs`, at most three: `#machine`, `#files`, `#formats`.

`#rfdev-nrf` is a link for GPIO, the debug probe, the serial stream and SLIP. It is not a `needs` slot. Do not reteach SLIP.

## What the reader can do

- Say why a pin has a voltage limit, a current limit and a common ground, and why 5 V on a 3.3 V pin can destroy the chip.
- Read a UART frame and say why both ends must already share a baud rate.
- Read an I²C transaction: START, 7-bit address, read or write, ACK or NACK, data, STOP, and why the lines need pull-ups.
- Read an SPI transfer and say that the datasheet fixes the clock mode and whether the link is one-way or three-wire.
- Name the JTAG pins and the two SWD wires, and say what a debug port can do, without an attack procedure.
- Open a supplied capture with `sigrok-cli`, choose the decoder settings, and say which wrong setting turns the same edges into different bytes.

The taught path needs no board, no probe and no PulseView.

## Sections

| Section ID | Heading | Labs |
| --- | --- | --- |
| `opening` | What the pins said | |
| `voltage` | Voltage, current and ground | `lab-hwemb-voltage` |
| `capture` | Pins and a capture | |
| `uart` | UART | `lab-hwemb-uart` |
| `i2c` | I²C | `lab-hwemb-i2c` |
| `spi` | SPI | `lab-hwemb-spi` |
| `debug` | JTAG and SWD | `lab-hwemb-debug` |
| `analyser` | Logic analysers | `lab-hwemb-sample`, `lab-hwemb-channels` |
| `faults` | Fault finding on a capture | `lab-hwemb-bus` |
| `mistakes` | Common mistakes | |
| `practice` | Practice | |
| `real` | See it for real | |
| `terms` | Key terms and what comes next | |

Eight labs, matching the brief. Each lab works offline in the page, from the brief’s teaching rules. Keyboard, one column near 390 px, light and dark, state not by colour alone, step buttons when motion is reduced.

Lab rules stay those in the brief and in `hw-embedded-checks.py`. A lab does not pretend to have measured a real chip.

## Practice

| ID | Kind |
| --- | --- |
| `hwemb-ex-uart` | Python: `uart_byte` |
| `hwemb-ex-i2c` | Python: `i2c_first_byte` |
| `hwemb-ex-ground` | Thinking: missing ground |
| `hwemb-ex-pullup` | Thinking: floating line or held line |
| `hwemb-ex-spi` | Thinking: two bytes from one capture |
| `hwemb-ex-bus` | Thinking: which bus |
| `hwemb-ex-pulseview` | Thinking: what still works without PulseView |
| `hwemb-check` | Checkpoint, the eight questions in the brief |
| `hwemb-project` | Project: What is this board saying on its pins? |

Each exercise has a starter that fails, a solution that passes, and a hint that does not write the answer. The task does not write the answer either.

Do not add a second UART exercise to buy minutes. UART framing is the lab and the Python exercise. The wrong baud rate is the lab and the project.

## Captures and real output

The project ships:

- one UART capture made for the book, labelled if it is synthetic;
- one shorter I²C capture, labelled the same way;
- a pin note naming the intended channel of each signal;
- a text export of the samples, so the project works when `sigrok-cli` is not installed.

Make each capture, then decode it with `sigrok-cli`. Store that real output. Do not invent decoder text. A synthetic capture that `sigrok-cli` cannot decode is not finished.

The research machine’s earlier run decoded a temporary `0x4B` file, not a project file: `4B` at 115200 and `FF` at 9600. That run does not replace the project decode.

On the day of writing, recheck `sigrok-cli` version. The brief recorded 0.7.2. `brew install sigrok-cli` is the taught install. Do not print a `brew install pulseview` line. Do not print one minimum macOS version for the PulseView DMG until the sigrok pages agree.

`#HEX` and the Bytes Hexdump show bytes. Do not claim that either one decodes a bus. Put `hexdump -C` beside them.

## Sources to recheck

- NXP UM10204 revision 7.0 for I²C. Controller and target. Mention master and slave once.
- sigrok decoder pages only for tool behaviour. Do not copy their transcripts.
- Microsemi AC160 for the JTAG pin names. IEEE 1149.1-2013 is inactive-reserved. Do not invent TAP states.
- Arm ADIv6.0 issue D for SWDIO and SWCLK.
- Raspberry Pi figures are one board, labelled as such. The datasheet of the chip in front of the reader is the limit that matters.
- Saleae voltages are one vendor’s example. Name the model if a limit is quoted.

## What this chapter does not do

- No mains voltage, no shopping list, no soldering course.
- No firmware extraction and no procedure for a device the reader does not own.
- No second GPIO lesson and no second SLIP lesson.
- Do not call a 3.3 V UART pin an RS-232 pin.
- Do not merge the letters SPI with the IPsec meaning. Say once that the letters differ.
- Do not edit `#hardware`.

## Links

`#machine`, `#formats`, `#rfdev-nrf`. One sentence of contrast with `#sdr-basics`. Link `#hack-physical` only if the text mentions physical access.

## Files the build would touch

The coding agent writes `chapters/ch_found_hw_embedded.py`, the lab widget in its own `src/ws-*.js` file, and any capture files the project needs. The lead places the chapter in `data/placements.json` after `#hardware`, rebuilds `dist/`, and updates the generated tables.

## Approval, 25 December 2026

Gotti approved this plan and the names in it. Labelled synthetic captures are allowed when `sigrok-cli` decodes them.

1. Include the brief’s optional “with real hardware” box: finding UART pins, using a multimeter for ground and voltage, a 3.3 V USB serial adapter, and opening `/dev/cu.*` with `screen`. The box stays optional. The taught path still needs no board.
2. Each lab, exercise and project file names who builds it and which test proves it works. That table is below.
3. The IDs in this plan stay as written.

## Who builds each piece, and the test

The chapter builder writes the chapter, the lab widget and the project files. The lead places the chapter, rebuilds `dist/`, and updates the generated tables. An independent reviewer compares the finished chapter with this plan and the brief. The builder does not approve the chapter.

| Piece | Built by | Proved by |
| --- | --- | --- |
| `lab-hwemb-voltage` | Chapter builder, in `src/ws-hwemb.js` | `docs/expand/research/hw-embedded-checks.py` Lab 1 rules, and a page check that the four results appear |
| `lab-hwemb-uart` | Chapter builder | The same checks script, Lab 2: `0x4B` at a matching baud and `0xFF` at 9600 |
| `lab-hwemb-i2c` | Chapter builder | The same checks script, Lab 3: ACK, NACK, floating line, held line |
| `lab-hwemb-spi` | Chapter builder | `test/hwemb.py`: mode 3 reads `0xA5`, mode 2 reads `0x52`, and modes 0 and 1 are checked too |
| `lab-hwemb-debug` | Chapter builder | The same checks script, Lab 5: JTAG, SWD, UART, mixed list |
| `lab-hwemb-sample` | Chapter builder | The same checks script, Lab 6: half-bit pulse missed at 1 sample per bit, seen at 2 |
| `lab-hwemb-channels` | Chapter builder | The same checks script, Lab 7: channel 1 SCL and channel 0 SDA decode; the swap fails |
| `lab-hwemb-bus` | Chapter builder | The same checks script, Lab 8: UART, not SPI |
| `hwemb-ex-uart` | Chapter builder | `python3.12 test/blocks.py hw-embedded`: starter fails, solution passes |
| `hwemb-ex-i2c` | Chapter builder | The same `blocks.py` run |
| `hwemb-ex-ground` | Chapter builder | The same `blocks.py` run |
| `hwemb-ex-pullup` | Chapter builder | The same `blocks.py` run |
| `hwemb-ex-spi` | Chapter builder | The same `blocks.py` run |
| `hwemb-ex-bus` | Chapter builder | The same `blocks.py` run |
| `hwemb-ex-pulseview` | Chapter builder | The same `blocks.py` run |
| `hwemb-check` | Chapter builder | The same `blocks.py` run, eight questions |
| `hwemb-project` | Chapter builder | The same `blocks.py` run, and the project files below |
| UART capture | Chapter builder | `sigrok-cli` decodes the shipped file. Store that real output. A wrong baud rate is decoded too |
| I²C capture | Chapter builder | `sigrok-cli` decodes the shipped file. Store that real output |
| Pin note | Chapter builder | The note names each channel. The project text does not invent a channel the note lacks |
| Text export of the samples | Chapter builder | The export matches the capture samples, so the project works without `sigrok-cli` |
| Optional hardware box | Chapter builder | The box is marked optional and covers UART pins, the multimeter, a 3.3 V adapter, and `screen` on `/dev/cu.*`. Commands that were not run stay marked untested |

`python3.12 docs/expand/research/hw-embedded-checks.py` proves the brief’s rules. It does not replace the page check of the finished labs. After the lead rebuilds, `test/blocks.py hw-embedded` proves the exercises, the checkpoint and the project in the page.
