# Research brief: Hardware

Every Mac command is **NOT RUN**: no Mac was used.

## 1. Identity

- ID `hardware`, title **Hardware**, subtitle "The physical parts of a computer." Existing section ID `next` stays.
- Part `found`, after `machine`. Level core.
- Needs: `computers`, `machine`.
- **130 minutes** by the formula in `tools/restructure.py` (Task 1.4). Planned by section as words/code lines/run blocks/labs; words are the draft plus lab introductions and the one table:

`opening` 80/5/0/0, `board` 120/9/0/0, `package` 185/5/0/0, `modules` 305/8/1/2, `disk` 210/14/1/1, `drives` 235/4/0/1, `graphics` 120/3/0/1, `adapter` 205/12/1/1, `usb` 270/0/0/1, `usb-power` 150/3/0/1, `plug` 210/5/0/1, `specs` 25/7/0/0, `mistakes` 55/0/0/0, `practice` 15/0/0/0, `real` 50/6/0/0, `next` 30/0/0/0.

Sum: 2,265 words, 81 code lines, 3 run blocks, 9 labs; also 2 coding exercises, 5 thinking or terminal exercises, 10 questions. 2,265/200 + 81/6 + 3×0.5 + 9×5 + 2×12 + 5×5 + 10 = **130.3**, rounded to **130** [TESTED]. The project is outside.

## 2. Already in the book

At most two sentences and a link each; after the dash, what `hardware` adds.

- `computers#hardware`: first look, "unified memory" — the physical parts.
- `machine#cycle`, `#speed`, `#bus`, `os-internals#scheduling` — nothing.
- `machine#memory` — modules, channels, ECC.
- `machine#ssd` — SATA, NVMe, M.2.
- `machine#gpu` — integrated against discrete.
- `ai-inference#fit`, `#hardware` — where the peak bandwidth figure comes from.
- `db-engine#pages` — why a disk page costs what it does (`coverage.md` misses that it already has these figures).
- `codes#repair` — memory that uses such a code.
- `networks#mac-addresses`, `net-local#privatemac` — nothing.
- `net-local#ifconfig`, `py-net`, `itp-pcap` — offload, whose home moves here (section 8).
- `rfdev-alfa#usb`, `#enumeration`, `#composite`, `#endpoints`, `#port`; `rfdev-stack#modalias`, `#firmware` — nothing.
- `hack-physical#usb`, `#boot`; `hdmi#connector`, `#edid` — nothing.
- `system#reference`, `#identity`, `#disks`; `hack-physical#real` — what each command's output means for a part.

**USB split.** `hardware` takes connectors, speed names, classes, USB-C and Power Delivery. `rfdev-alfa` keeps descriptor bytes, enumeration, interfaces and endpoints, on which its practice IDs depend. In `chapters/ch_rf_01_alfa.py`, section `port`, after the paragraph "Look at the power column", add `P("The connector shapes and names such as “USB 5Gbps” are explained in [Hardware](#hardware/usb).")`.

**Left to neighbours:** `screens`, `sound` (chips), `circuits` (motors, coils), `ble`, `hdmi` and DisplayPort. Pins stay in `hw-embedded`.

## 3. After this chapter the reader can

1. Name the parts of a computer, and say how an Apple silicon Mac differs from a desktop PC.
2. Work out peak memory bandwidth, and say what ECC catches.
3. Estimate a disk read from seek, rotation and transfer.
4. Tell a drive's shape from its link.
5. Say what a network card takes over, and why a capture then looks odd.
6. Predict USB speed and charging power from the weakest part.
7. Say at which of four steps a new device stopped, and recognise a refused accessory.

## 4. Sections

### `opening`: From drawing to parts

**Draft.** The last chapter built a computer as an idea: gates, a cycle, a cache, a model of an SSD. None of that can be bought. What you can buy, or already own, is parts with shapes, sockets and labels. Each label promises a speed, and the slowest on a path wins. A desktop PC is built from replaceable parts. In a Mac with Apple silicon the processor, graphics and memory arrive as one piece. You need not open either.

**Analogy.** A recipe against a kitchen.

**Picture.**

```text
idea in the last chapter        part in this one
processor cycle          ->     processor chip
memory rows              ->     memory modules, or memory in the chip package
flash model              ->     solid-state drive
devices on a bus         ->     slots, ports and cards
```

**Claims.** M1 [SOURCE 1].

### `board`: The board everything plugs into

**Draft.** The **motherboard** (main or logic board) joins the parts. On a desktop PC it has a socket for the processor, slots for memory, connectors for drives, long **PCI Express** slots for cards, and ports at the back. PCIe is the fast point-to-point link to whatever is plugged in. A laptop's board has fewer removable parts. Around the board are a power supply, which turns mains power into the voltages the parts need (a laptop can also run from its battery), and cooling, a metal **heat sink** and usually a fan. A small memory chip on the board holds the **firmware**, the program that starts the machine; [Physical and Local Access](#hack-physical/boot) takes up its security.

**Analogy.** A town's streets: houses plug into them.

**Picture.**

```text
 [ power ]──▶┌──────────────────────────────────┐
             │  [processor socket]  [mem][mem]  │
             │        │              slots      │
             │  PCIe ═╪══ [graphics card slot]  │
             │        ╞══ [M.2 drive]           │
             │        ╞══ [SATA] [SATA]         │
             │        ╞══ [network] [USB ports] │
             │  [firmware chip]                 │
             └──────────────────────────────────┘
```

**Claims.** [SOURCE 44, 45, 6, 17]; firmware as in `hack-physical#boot`. Layout simplified.

### `package`: The processor as a part

**Draft.** What you hold is a **chip package**: silicon in a carrier with contacts underneath. Intel describes three ways to attach it. **PGA** has pins on the package. **LGA** has flat pads, and the pins sit in the socket. **BGA** has balls of solder and is fixed to the board, with no socket. A **CPU socket** accepts only its own family: Intel's Core Ultra 200S desktop processors (2024) need the LGA1851 socket. In a Mac with Apple silicon there is nothing to swap: the chip and its memory are part of the machine you bought. Inside are several **cores**, each running its own program, as [scheduling](#os-internals/scheduling) assumed. They need not be alike: M1 has four fast and four economical ones. Some processors also show each core to the system twice (**simultaneous multithreading**; Intel says Hyper-Threading). The two share parts of one core, so two threads are not two cores. Speed is also limited by heat. When a processor reaches its temperature limit it lowers its own clock and voltage. A short test can flatter a thin machine.

**Analogy.** Two workers at one bench get in each other's way.

**Picture.**

```text
 top      [ heat sink ]
          [ lid / silicon ]
 package  [ core core core core | cache | graphics ]
 contacts  . . . . . . . .     LGA: pads · PGA: pins · BGA: solder
 board    ═══════ socket (or none) ═══════
```

**Claims.** [SOURCE 1 to 6].

### `modules`: Memory on the board

**Draft.** On a desktop PC memory is bought as **memory modules**: small boards of chips, usually called **DIMMs**. A laptop that has slots usually takes the shorter **SO-DIMM**. The generation, such as DDR4 (in production by 2013) or DDR5 (on sale since 2021), is cut into the shape: a notch stops a module going into the wrong slot. The processor reaches memory over one or more **channels**, separate paths that work at the same time. A channel is 64 bits, 8 bytes, wide, so its peak is the transfer rate times 8. DDR5-4800 gives 38.4 GB a second on one channel and 76.8 on two. Two modules on two channels help; two on the same channel add room but no speed. A DDR5 module splits its 64 bits into two halves of 32, which is not the same as two channels on the board.

Bits sometimes flip. **ECC** (error-correcting code) memory adds check bits, classically 8 per 64, so one wrong bit is repaired and two are reported. The idea is in [Codes](#codes/repair). DDR5 chips also repair errors internally (**on-die ECC**), but cannot catch one on the way to the processor. The system can log each correction, and a module that keeps needing them gets replaced.

In a Mac with Apple silicon the memory sits in the chip package: choose the amount when you buy, as Apple says an M-series Mac mini cannot have memory added.

**Analogy.** Checkout lanes: a second lane helps only if the queue is split.

**Picture.**

```text
 processor ══ channel A ══ [slot A1] [slot A2]
           ══ channel B ══ [slot B1] [slot B2]

 A1 + B1 : two channels      A1 + A2 : one channel, more room

 ECC word:  [ 64 data bits ][ 8 check bits ]
```

**Run.**

```python
def peak_gb_s(mt_s, channels):
    return mt_s * 8 * channels / 1000

for mt in (3200, 4800, 6400):
    print(f"{mt}: one channel {peak_gb_s(mt, 1):5.1f} GB/s, two {peak_gb_s(mt, 2):5.1f} GB/s")
```

**Claims.** DDR5 [SOURCE 7], DDR4 date [SOURCE 43], neither JEDEC's; channel and ECC [SOURCE 8]; peak [SOURCE 9]; Mac mini [SOURCE 10]; figures [TESTED]. Slot names [UNVERIFIED]: the lab's board is made up; say to read the manual.

### `disk`: Hard disks

**Draft.** A **hard disk** keeps bits as magnetism on spinning **platters**. A **head** per surface rides on an arm moved by a coil motor. The surface is divided into circular **tracks**, and tracks into **sectors**. To read a sector the arm first moves to the track (**seek time**), then waits for the sector to come round (**rotational latency**), and only then transfers. At 7,200 turns a minute one turn takes 8.33 ms, so the average wait is half of that, 4.17 ms. One drive's data sheet gives a typical average seek under 8.5 ms. A small read at a random place therefore costs about 12.7 ms, and the drive manages some 79 a second. Read in order, the same drive gives up to 125 MB a second, at its outer edge. One gigabyte then takes eight seconds at best, against 52 minutes in random 4 KiB pieces. A solid-state drive has neither to wait for. Disks suit room more than speed. Modern ones use 4,096-byte sectors inside while often still presenting 512-byte ones.

**Analogy.** A record player: move the arm, then wait for the groove.

**Picture.**

```text
         spindle
      ___   |   ___
    /    \__|__/    \     platter: rings are tracks
   |   ((((  o  ))))  |   slices of a ring are sectors
    \_______________/
          ▲
   head ──┘───── arm ───── pivot and coil motor

 time = seek + half a turn + transfer
```

**Run.**

```python
seek, wait = 8.5, 60000 / 7200 / 2                 # milliseconds
rate, size = 125e6, 4096                           # bytes a second, bytes a request
one = seek + wait + size / rate * 1000
print(f"one random read {one:.2f} ms, {1000 / one:.0f} a second")
print(f"1 GB at random: {1e9 / size * one / 60000:.0f} minutes")
print(f"1 GB in order:  {1e9 / rate:.0f} seconds")
```

**Claims.** [SOURCE 11], a 2009 model: say so; a 2025 one [SOURCE 14] has the same wait and reaches 285 MB/s. [SOURCE 12, 13]; results [TESTED].

### `drives`: Solid-state drives and their links

**Draft.** [The SSD model](#machine/ssd) explained what flash does. The part you buy adds two separate choices: a **shape** and a **link**. **SATA** is the older link, made for disks: at 6 Gb/s, after its coding, at most 600 MB a second. **NVMe** is a way of talking to flash over PCIe, with many queues of commands where SATA has one queue of 32. PCIe speed depends on its generation and its number of **lanes**: one lane carries about 1 GB a second in generation 3 (2010), 2 in generation 4 (2017) and 4 in generation 5 (2019), later generations exist, and a drive commonly uses four lanes. The shapes are a 2.5-inch box with a cable, the small **M.2** stick, and server forms. The trap is M.2: it is a shape, and it can carry SATA or PCIe. A stick that fits is not yet a stick that works. On a desktop PC a drive is added by plugging it in. In a Mac, treat internal storage as chosen at purchase. Some desktop Macs (Mac mini 2024, Mac Studio, Mac Pro 2023) hold Apple's own modules: Apple's repair pages replace one, then restore the machine from a second Mac. An M.2 stick is no substitute.

**Analogy.** A socket with the wrong service behind it.

**Picture.**

```text
 2.5-inch box ──cable──▶ SATA port      ≤ 600 MB/s
 M.2 stick ──▶ M.2 slot wired for SATA  ≤ 600 MB/s
 M.2 stick ──▶ M.2 slot wired for PCIe  gen 3 ×4 ≈ 3.9 GB/s
                                        gen 4 ×4 ≈ 7.9 GB/s
```

**Claims.** [SOURCE 15, 17, 18, 20, 21]; PCIe rates [SOURCE 19] and years [SOURCE 42], neither PCI-SIG's; NVMe 2.4, July 2026 [SOURCE 16]; ceilings [TESTED].

### `graphics`: Graphics, inside or on a card

**Draft.** [Many simple cores](#machine/gpu) can live in two places. **Integrated graphics** is built into the processor and uses the same memory. A **discrete** graphics card has its own processor and its own memory, sits in a PCIe slot and draws more power. The card is faster at arithmetic, but data must cross the slot to reach it. Work that is large for each byte sent repays the trip; small jobs do not. Apple silicon graphics are integrated, with unified memory, and Apple supports external graphics cards only with Intel Macs.

**Analogy.** A colleague beside you or a specialist across town.

**Picture.**

```text
 integrated:  [ CPU cores | GPU cores ] ══ one memory
 discrete:    [ CPU ] ══ memory        [ GPU ] ══ its own memory
                 └────────── PCIe slot ──┘
```

**Claims.** [SOURCE 1, 22, 23].

### `adapter`: The network card

**Draft.** The **network interface controller**, **NIC** or network card, puts frames on the wire or the air and takes them off. It may be a card, a USB stick or part of the main chip. It has a [MAC address](#networks/mac-addresses); the system can tell it to use another, as [private Wi-Fi addresses](#net-local/privatemac) do. A busy link is real work: a full 1 Gb/s link carries 81,274 full-size frames a second, or 1,488,095 of the smallest. So the card takes over repetitive jobs. This is **offload**. With **checksum offload** it fills in the checksum. With **TCP segmentation offload** (TSO) the system hands over one large block, and the card cuts it into frames and numbers them; TSO needs checksum offload. A capture on the sending computer is taken before the card acts, so it can show one impossible 64,000-byte packet with an unfinished checksum. The cable carried 44 ordinary frames. Received frames can be joined into large ones too. In its `options` line `ifconfig` shows the offloads switched on; `ifconfig -m` lists what the card can do.

**Analogy.** Handing a mail room one pile instead of stuffing 44 envelopes.

**Picture.**

```text
 program ─▶ kernel: one 64,240-byte send
                  │  ◀── a capture on this computer looks here
                  ▼
            network card: cut, number, checksum
                  │
 cable:   [1460][1460][1460] … 44 frames
                  ▲
                  └── a capture elsewhere on the path sees these
```

**Run.**

```python
for frame in (64, 1518):
    per_second = 1e9 / ((frame + 20) * 8)          # 8 bytes of preamble, 12 of gap
    print(f"{frame:4}-byte frames at 1 Gb/s: {per_second:>9,.0f} a second")
print("frames for one 64,240-byte send:", -(-64240 // 1460))
```

**Claims.** [SOURCE 24 to 27]; rates [TESTED]. The capture picture is a model.

### `usb`: USB plugs, speeds and jobs

**Draft.** USB answers three questions; a box often answers one. **What shape is the plug?** Type-A is the flat rectangle at the computer end, Type-B and Micro-B belong to older devices, and **USB-C** is the small oval that goes in either way up. **How fast?** Since January 2024 USB-IF asks for names that give the signalling rate; the table sets the older names beside them. A connection runs at what the port, the cable and the device all manage, and a matching number is not enough: Apple lists its Thunderbolt 4 Pro cable at 40 Gb/s for USB4 but 10 for USB 3.2. A USB-C shape promises no speed at all: some such cables carry only USB 2.0. **What is it?** A device declares a **class**: 01 audio, 03 keyboard and mouse (HID), 07 printer, 08 mass storage, 09 hub, 0E video, FF vendor's own. One driver can serve every device of a class. **Thunderbolt** uses the same USB-C shape for faster links, 40 Gb/s in version 4 (2020) and 80 in version 5 (2023), and the socket may also carry a display signal ([TV and HDMI](#hdmi)).

**Analogy.** A gate's shape, a speed limit and a vehicle type are different signs.

**Picture** (a table, speeds as signalling rates).

| Older names | Since January 2024 | Speed |
| --- | --- | --- |
| USB 2.0 "Hi-Speed" | (not in that list) | 480 Mb/s |
| USB 3.0, 3.1 Gen 1, 3.2 Gen 1, "SuperSpeed" | USB 5Gbps | 5 Gb/s |
| USB 3.1 Gen 2, 3.2 Gen 2 | USB 10Gbps | 10 Gb/s |
| USB 3.2 Gen 2x2 | USB 20Gbps | 20 Gb/s |
| USB4 | USB 40Gbps, 80Gbps | 40, 80 Gb/s |

**Claims.** [SOURCE 28 to 31, 39 to 41].

### `usb-power`: USB-C and Power Delivery

**Draft.** Power is agreed, not pushed. A plain USB-C source can offer 5 volts at a default level ([500 or 900 mA](#rfdev-alfa/port)), 1.5 A or 3 A. **USB Power Delivery** lets the two ends negotiate more: fixed steps of 5, 9, 15 and 20 volts, and, since version 3.1 (May 2021), 28, 36 and 48 volts, up to 240 watts. Watts are volts times amps, and the cable limits the amps. An ordinary USB-C cable is good for 3 A, so 60 W at 20 V. A cable rated for 5 A carries an electronic marker saying so, giving 100 W; the three higher voltages need a cable made for 240 W. The contract is what charger, cable and device all accept.

**Analogy.** An order limited by kitchen, tray and appetite.

**Picture.**

```text
 charger: "I can offer 5, 9, 15, 20 V"  ──▶
                      cable: "3 A"      ── limits ──▶
 device:  "20 V, please"                ◀──   contract: 20 V × 3 A = 60 W
```

**Claims.** [SOURCE 30, 32]; sums [TESTED].

### `plug`: Plug and play

**Draft.** Picture "plug and play" as four steps. This order is the book's simplification: real systems overlap the steps and add checks. **Detect:** the port notices something, as the HDMI [hot plug](#hdmi/connector) wire does for a screen. **Identify:** the system asks, and the device answers with numbers: a USB or PCIe device gives a vendor number, a product number and a class. **Match:** the system looks for a **driver**, the program that knows how to work the device. A driver written for that exact vendor and product is more specific than one for a whole class. **Load:** the driver starts and offers the device to programs. A device listed with its numbers but doing nothing usually has no driver. The interview itself is [enumeration](#rfdev-alfa/enumeration), and Linux's matching is in [Firmware, Drivers and the Kernel](#rfdev-stack/modalias). The answers are claims, not proof ([USB: a port that trusts](#hack-physical/usb)), so there is also a gate: a Mac laptop with Apple silicon asks before a new accessory may connect. Refuse, and the accessory can still charge but gets no access to your data.

**Analogy.** A visitor: noticed, asked for a badge, matched to a host, taken in.

**Picture.**

```text
 detect ─▶ identify ─▶ match ─▶ load ─▶ usable
 "something   "vendor aaaa,   "exact driver?     "keyboard
  is there"    product 0001,   else class         types"
               class 03"       driver? else none"

 gate: may this accessory connect?  charging passes either way
```

**Claims.** [SOURCE 33 to 37]; 35 is archived. The four steps are the book's model, not a standard's.

### `specs`: Read a specification

**Draft.** Read a specification as a list of parts and ceilings. For each line ask: which part, can it be changed, what does it limit?

**Picture** (made up for practice).

```text
PRACTICE PC (invented)
Processor   8 cores, 16 threads, socketed
Memory      2 × 16 GB DDR4-3200, 4 slots
Graphics    integrated
Storage     1 TB NVMe in M.2 (PCIe 3.0 ×4) + 4 TB 7,200 rpm disk
Network     1 Gb/s Ethernet
Ports       USB 2.0 Type-A, USB 10Gbps Type-C
```

**Analogy.** A food label. **Claims.** Invented; no source needed.

### `mistakes`: Common mistakes

**Draft.** Memory is not storage. A thread is not a core. A USB-C shape says nothing about speed or power. "Fits" does not mean "works". The lowest ceiling on the path decides. ECC on the chip is not ECC on the whole path. A capture on your own computer is not what crossed the cable.

**Analogy, picture, claims.** None.

### `practice`: Practice

Section 7.

### `real`: See it for real

**Draft.** All of these only read. Output can name serial numbers, addresses and, from `diskutil`, volume identifiers: `-detailLevel mini` trims `system_profiler`, but read anything before you share it. `grep options` also shows the `nd6 options` line. `ioreg` here gives names, not speed, so a USB speed stays `null`.

**Picture** (NOT RUN).

```sh
sysctl -n hw.memsize hw.physicalcpu hw.logicalcpu
system_profiler -detailLevel mini SPHardwareDataType SPStorageDataType
system_profiler -listDataTypes | grep -i -e memory -e display -e usb -e nvme
ioreg -p IOUSB -w0
ifconfig en0 | grep options
diskutil info /
```

**Analogy.** None. **Claims.** [SOURCE 38]. The two data types are used in this book already; promise no output line.

### `next`: Key terms and what comes next

**Draft.** You can now name the parts and the ceiling each one sets. Next: [Screens and Touch](#screens), which takes apart the panel and the touch layer.

**Analogy.** None. `screens` is built first; were it not, the link would stay `#hdmi` until it is merged.

**Terms:** motherboard, chip package, CPU socket, simultaneous multithreading, DIMM, memory channel, ECC, seek time, rotational latency, SATA, NVMe, PCIe lane, integrated graphics, discrete graphics, NIC, TCP segmentation offload, USB device class, USB Power Delivery, driver, plug and play.

## 5. Labs

All are labelled models; no question's case is on the controls.

**`lab-hw-channels`** (`hwchannels`). Shows a four-slot board, lit channels, capacity, peak GB/s, time to read 16 GB. Controls: DDR4-3200, DDR5-4800 or 6400; one or two 16 GB modules; same channel or one each. Question: eight channels of DDR5-4800, one module each. Peak? **307.2 GB/s**.
- 38.4: "That is one channel of eight."
- 153.6: "4800 already counts both clock edges."
- 2,457.6: "That is gigabits. A channel moves 8 bytes a transfer."

**`lab-hw-ecc`** (`hwecc`). Shows stored and arriving bits, repairs, reports, an error counter. Controls: none, on-die only or ECC module; fault inside a chip or on the wires; 1 or 2 bits. On-die repairs one bit inside a chip; the module repairs one and reports two. Question: a module's log shows 40 corrected errors this week; programs ran correctly. What now? **Plan to replace it.**
- Nothing: "A part that keeps failing may next fail by two bits."
- Turn ECC off: "The errors stay and you stop seeing them."
- Reinstall the system: "The log points at a part, not software."

**`lab-hw-disk`** (`hwdisk`). Shows arm and platter, seek, wait, transfer, requests a second. Controls: 5,400 or 7,200 rpm; seek 4 to 12 ms; in order or random 4 KiB; 1 to 1,000 MB. Question: 8.5 ms seek at 10,000 rpm, one random read, ignoring transfer? **11.5 ms**.
- 14.5: "You waited a whole turn; the average is half."
- 9.1: "Spinning faster does not move the arm faster."
- 8.5: "The sector still has to come round."

**`lab-hw-link`** (`hwlink`). Shows fit, detection, ceiling, time for 100 GB, the limit. Controls: 2.5-inch SATA (560 MB/s), M.2 SATA (560) or M.2 NVMe (7,450); SATA port, M.2 SATA-only or M.2 PCIe; for PCIe, generation 3 to 5 and 1, 2 or 4 lanes. Question: the NVMe drive goes into a USB 10Gbps enclosure. At most? **1,250 MB/s** before overhead.
- 7,450: "That is the drive; USB is slower."
- 10,000: "Bits, not bytes."
- 600: "That is SATA's ceiling."

**`lab-hw-graphics`** (`hwgraphics`). Shows copy, arithmetic and total time for the lab's two processors (integrated 1,000 and discrete 10,000 billion operations a second, invented). Controls: processor; 1 to 8 GB; 1 to 1,000 operations a byte; 1 or 10 passes. Copy over PCIe 4.0 ×16, 31.5 GB/s. Question: at one pass the card starts to win at about 35 operations a byte. In a slot half as fast, where? **About 70.**
- About 18: "Slower copying needs more work per byte to repay it."
- Still 35: "The copy now takes twice as long."
- Never: "With enough work per byte the copy is repaid."

**`lab-hw-nic`** (`hwnic`). Shows what the system builds, frames on the cable, time, the capture. Controls: send 1,460 or 64,240 bytes; checksum offload; TSO (needs it); capture at sender or on the cable; 100 Mb/s, 1 or 10 Gb/s. Question: your capture shows a 32,000-byte TCP packet your computer sent, on an interface with an MTU of 1500. Why? **The card cuts it up after the capture point.**
- The network allows huge frames: "The MTU says 1500."
- Wireshark is broken: "It recorded what the kernel handed over."
- The server ignores the MTU: "Your computer sent this one."

**`lab-hw-usb`** (`hwusb`). Shows three speeds, the weakest marked, time for 10 GB. Controls: port 480 Mb/s, 5, 10 or 40 Gb/s; cable 480 Mb/s, 10 or 40; device 480 Mb/s, 5 or 10. Question: port and cable 40 Gb/s, the drive sold as USB 20Gbps. Least time for 25 GB? **10 seconds**, and the message adds that it may take longer.
- 5: "The drive is slower than port and cable."
- 1.25: "25 GB is 200 gigabits."
- 40: "That is 5 Gb/s."

**`lab-hw-power`** (`hwpower`). Shows offers, cable limit and the contract in volts, amps, watts. Controls: charger 15, 65, 140, 240 W; cable 3 A, 5 A, 240 W; device 5, 30, 96, 180 W; Power Delivery or not. Offers: 15 W gives 5 V 3 A; 65 W adds 9 and 15 V at 3 A and 20 V at 3.25 A; 140 W adds 20 and 28 V at 5 A; 240 W adds 36 and 48 V. Question: a charger offers 5, 9 and 15 V at up to 3 A, the cable is rated 5 A, the laptop wants 60 W. At most? **45 W**.
- 60: "That needs a voltage this charger lacks."
- 75: "The charger stops at 3 A."
- 15: "That is 5 V; a higher voltage is on offer."

**`lab-hw-plug`** (`hwplug`). Shows detect, identify, match, load, with the accessory gate beside them, invented numbers and the matching rule. Controls: keyboard, flash drive, webcam with microphone, a class FF board or an internal NVMe drive; maker's driver installed; accessory allowed (not for the internal drive). Question: something shaped like a flash drive declares class 07. Once allowed, it is treated as? **A printer.**
- Storage, from its shape: "The computer sees answers, not shape."
- A keyboard: "That is class 03."
- The lie is detected: "There is nothing to compare it with."

## 6. Project

**`hw-project` "What limits this computer?"** 60 minutes; `python3` and the Terminal. Supplied, in `labs/hardware/`:

`practice-pc.json`

```json
{"label": "PRACTICE PC (made up for practice)",
 "memory": {"mt_s": 3200, "board_channels": 2, "module_channels": ["A", "A"]},
 "drive": {"rated_mb_s": 7450, "slot_pcie_gen": 3, "slot_lanes": 4},
 "external_drive": {"rated_gbit_s": 10, "port_gbit_s": 0.48, "other_port_gbit_s": 10, "job_gb": 100},
 "graphics_memory_gb": null}
```

`inventory-template.json`

```json
{"memory_gb": {"value": null, "command": ""},
 "cores": {"value": null, "command": ""},
 "storage": {"value": null, "command": ""},
 "offloads": {"value": null, "command": ""},
 "usb_speed": {"value": null, "command": ""}}
```

1. `read`: say what each entry is.
2. `write`: `inventory.py` reads the first file and prints exactly this; a `null` prints as `not shown`.

```text
memory: 25.6 of 51.2 GB/s
drive: 3938 of 7450 MB/s
external drive: 100 GB in 1667 s here, 80 s at 10 Gb/s
graphics memory: not shown
```

3. `find`: name the three limits: one memory channel used; the PCIe 3.0 slot; the 480 Mb/s port.
4. `judge`: move one module to channel B; move the external drive to the other port; only another board helps the internal drive.
5. `own`: fill the template by hand from the `real` commands, naming the command for every value; leave `null` where macOS does not show it. No fault is expected on your own machine.

**Pass:** the three limits with their figures; the own report, if a Mac is at hand, has a source for every value. Readers without a Mac finish steps 1 to 4.

## 7. Practice items

- `hw-ex-access` (py): `access_ms(seek_ms, rpm, size_bytes, mb_per_s)`, two places; `(8.5, 7200, 4096, 125)` gives 12.7.
- `hw-ex-driver` (py): `choose(device, drivers)`: exact vendor and product beats class; else `None`.
- `hw-ex-spec` (think): for each `specs` line, is a change made at a socket, slot, drive slot or port? Which does Apple say an M-series Mac mini cannot upgrade? Memory.
- `hw-ex-bottleneck` (think): 100 GB from a 10 Gb/s external SSD to another computer over 1 Gb/s Ethernet: the network, at least 800 s.
- `hw-ex-capture` (think): a sender's capture shows one packet with 14,600 bytes of data, checksum unfinished. At 1,460 a frame, how many crossed? Ten.
- `hw-ex-cable` (think): one disk copies at 40 MB/s with one cable and 400 with its look-alike. What differs, and how to tell?
- `hw-ex-inventory` (terminal): run the `real` commands; say which part each describes, without serial numbers.

**Checkpoint `hw-check`** (correct answer first; builder shuffles):
1. Two modules in one channel give: more room, same peak / double peak / ECC.
2. On-die ECC cannot catch: an error on the wires / one cell flip / any error.
3. Rotational latency is: waiting for the sector / moving the arm / transfer.
4. M.2 names: a shape / a speed / NVMe.
5. PCIe 4.0 ×4 is about: 7.9 GB/s / 600 MB/s / 4 Gb/s.
6. Discrete graphics have: their own memory / no processor / the processor's memory.
7. With TSO, frames are cut by: the card / the program / the router.
8. A USB-C plug promises: its shape only / 10 Gb/s / 100 W.
9. An unmarked USB-C cable at 20 V carries at most: 60 W / 100 W / 240 W.
10. A device listed with numbers but unusable probably lacks: a driver / power / a plug.

## 8. Build spec

**Create:** `src/ws-hardware.js`, `src/hardware.add.css`, `src/ws-9-art-hardware.js` (opening picture), `test/hardware.py`, the two files of section 6. **Rewrite** `chapters/ch_found_04_hardware.py`, keeping ID, title, subtitle, `after`, `file` and `next`.

**Labs:** the nine of section 5; no new ID exists today [TESTED].

**Neighbours:** `machine` closes with "Next: [Hardware]", still true.

**Lead: old "do not write it" rules.** N is: "Note, 28 December 2026: replaced. `docs/media/PLAN.md`, decision 1, lets agents write `hardware`."
- `chapters/ch_found_04_hardware.py:3`: delete the comment.
- `docs/expand/outlines/hardware.md:3` (and `:166`, `:199`): N under the title.
- `docs/expand/outlines/c-memory.md:62`: N below that table.
- `docs/expand/PLAN.md:28`, `:75`, `:120`: N once, under the title.
- `docs/expand/plans/hdmi.md:7` (and `:578`), `docs/expand/plans/hw-embedded.md:19`: N on the next line.
- `docs/expand/research/hdmi.md:17` (and `:68`), `docs/expand/research/hw-embedded.md:20`: N under each title.
- `docs/restructure/PLAN.md:84` (D7; also `:78`, `:116`, `:124`, `:141`): N above that table. `:464-480`: N above line 464.
- `docs/restructure/BLUEPRINT.md`, which is live: at `:26` delete ", ‡ is the empty chapter that Gotti writes"; at `:34` delete ‡, redo part 5's hours.

**Lead: other repository rules** (lines at `910636b`):
- `tools/consistency.py:33` (used at 376): `UNWRITTEN = ()`.
- `tools/restructure.py:960` (used at 997): `OUTSIDE = ()`.
- `tools/study_times.py:8` and `:22`: remove the two mentions of the placeholder.
- `test/paths.py:17` (used at 64 and 73): `SKIP = set()`.
- `src/ws-0-paths.js:7-8` and `:39`: `SKIP = {}`, and add `'hardware'` after `'machine'` in "Systems and hardware" (`test/paths.py` allows it). Not in section 5 of the plan.
- `test/uipolish.py`: see below.
- `docs/wiki/Authoring-Style-Guide.md:9`: delete the two placeholder sentences.
- `README.md:37` (hand-written column): "a Hardware chapter still being written" becomes "the physical parts of a computer".

**Lead: prose that becomes false** ("still being written"):
- `chapters/ch_srv_02_os.py:4`: "[Hardware](#hardware) named the parts you can touch."
- `chapters/ch_found_c_memory.py:593`: "[Hardware](#hardware) named the memory itself."
- `chapters/ch_found_hw_embedded.py:50`: "[Hardware](#hardware) named the parts, and is not a prerequisite here."
- `data/part_openers.json:6`, `found`. `screens.md` adds a sentence to the same entry. After both, it reads:

> What is under the program? This part builds a computer out of one kind of switch, gives it a few instructions and follows them one at a time, so that registers, memory and clock ticks stop being words from an advertisement. It names the real parts you can buy, and what limits each one. Then it asks how one such machine pretends to be hundreds: how the processor is shared, how memory is lent out, and what a slow or stuck computer is telling you. It also takes a screen apart, to see how it makes light and notices a finger. You need to write short Python programs and to use the shell, and nothing about electronics. Afterwards you can explain why a loop over a large table can be fast in one order and slow in another, say what the operating system does between your program and the disk, and read the signs of a machine that is short of memory or waiting on something.

This chapter drops "The hardware chapter is still being written." and adds the third sentence.

**Lead: offload moves here** (same commit; no locked box or ID; `restructure.py check` stays clean, simulated):
- `data/base/net-local.json:279`, the `options=...` cell: "Offloads switched on: work the [network card](#hardware/adapter) does for the kernel, such as checksums and segmentation."
- `data/base/py-net.json:399`, last sentence: "A capture on the sending host often shows it unfinished, because the [network card](#hardware/adapter) fills it in later."
- `chapters/ch_itp_03_pcap.py:44`, ending: "(the network card fills it in after the capture point: **checksum offload**, more in [Hardware](#hardware/adapter))." Its goal, term, checkpoint, summary line and Wireshark note stay.

**`test/uipolish.py`.** The rail hides below three sections (`MIN_SECTIONS` in `src/ws-0-rail.js`). Of 202 chapters only `hardware` has fewer than three level-2 headings (`posters` has three), and special pages hide the rail anyway, so **nothing else has one section**. Make a case. Replace lines 249 to 253, comment included (NOT RUN):

```python
    # Hidden below three sections, and on #contents (special page)
    page.set_viewport_size({'width': 1440, 'height': 900})
    go(page, 'posters')
    check(page.evaluate('() => document.querySelector(".rail")?.classList.contains("on")'), 'T5: rail on at three sections')
    page.evaluate("() => { document.querySelector('#page h2.s[id]').remove(); document.dispatchEvent(new CustomEvent('codex:page', {detail: {}})); }")
    check(not page.evaluate('() => document.querySelector(".rail")?.classList.contains("on")'), 'T5: rail hidden below three sections')
```

No change: `test/restructure.py:549`, `apps/tui`, `apple`.

**Lead: links**, one sentence each: `computers#hardware`, `db-engine#pages`, `codes#repair`. Picture caption in `data/placements.json`.

**Links to add later:** `disk` to `#circuits`; `usb` to `#sound` and to `hdmi`'s DisplayPort section; `plug` to `#ble`.

## 9. Open questions for Gotti

1. Will you send the output of the `real` commands, without serial numbers or addresses, for the chapter to show?
2. macOS 26 reportedly renamed `system_profiler`'s USB report (community reports only). Rely on `ioreg`? Recommended: yes.
3. Is the USB split of section 2 right?

## 10. Sources

All read 28 December 2026. Not read: PCI-SIG's and JEDEC's specifications (both sites refused); Linux, Keysight, Kingston and Samsung stand in. "Mirror": copied Apple manual pages.

1. Apple, M1: https://www.apple.com/newsroom/2020/11/apple-unleashes-m1/
2. Intel packages: https://www.intel.com/pressroom/kits/45nm/leadfree/lf_glossary.pdf
3. Intel 200S: https://download.intel.com/newsroom/2024/client-computing/Intel-Core-Ultra-200S-Series-Presentation.pdf
4. Linux, L1TF (SMT): https://raw.githubusercontent.com/torvalds/linux/master/Documentation/admin-guide/hw-vuln/l1tf.rst
5. sysctl(3), mirror: https://keith.github.io/xcode-man-pages/sysctl.3.html
6. Intel datasheet: https://www.intel.com/content/dam/www/public/us/en/documents/datasheets/10th-gen-core-families-datasheet-vol-1-datasheet.pdf
7. Kingston, DDR5: https://media.kingston.com/kingston/articles/MKF_954-DDR5-Collateral_us.pdf
8. Linux EDAC: https://docs.kernel.org/driver-api/edac.html
9. Intel bandwidth: https://www.intel.com/content/www/us/en/support/articles/000056722/processors/intel-core-processors.html
10. Apple, Mac mini memory: https://support.apple.com/en-us/102328
11. Seagate manual, 2009: https://www.seagate.com/staticfiles/support/disc/manuals/desktop/Barracuda%207200.12/100529369f.pdf
12. WD manual, 2024: https://documents.westerndigital.com/content/dam/doc-library/en_us/assets/public/western-digital/product/data-center-drives/ultrastar-dc-hc600-series/product-manual-ultrastar-dc-hc690-sata.pdf
13. WD, Advanced Format: https://documents.westerndigital.com/content/dam/doc-library/en_us/assets/public/western-digital/collateral/white-paper/white-paper-advanced-format.pdf
14. Seagate Exos data sheet, 2025: https://www.seagate.com/content/dam/seagate/en/content-fragments/products/datasheets/exos-m-v1-2/exos-v1-2-DS2045-4-2511-en_US.pdf
15. Serial ATA Revision 3.0, 2009: https://sata-io.org/system/files/specifications/SerialATA_Revision_3_0_Gold.pdf
16. NVMe Base Specification 2.4: https://nvmexpress.org/wp-content/uploads/NVM-Express-Base-Specification-Revision-2.4-Ratified-2026.07.31.pdf
17. NVMe overview: https://nvmexpress.org/wp-content/uploads/NVMe_Overview.pdf
18. SATA-IO, M.2 slides: https://sata-io.org/sites/default/files/documents/M2_Webcast_Slides.pdf
19. Linux `pci.h`: https://raw.githubusercontent.com/torvalds/linux/master/drivers/pci/pci.h
20. Samsung 870 EVO and 990 PRO data sheets: https://download.semiconductor.samsung.com/resources/data-sheet/Samsung_SSD_870_EVO_Data_Sheet_Rev1.1_230509.pdf and https://download.semiconductor.samsung.com/resources/data-sheet/samsung_nvme_ssd_990_pro_datasheet_rev.2.0.pdf
21. Apple, SSD modules for Mac Pro, Mac mini and Mac Studio: https://support.apple.com/en-us/101836 , https://support.apple.com/en-us/121003 , https://support.apple.com/en-us/100655 , https://support.apple.com/en-us/121989
22. Intel graphics: https://www.intel.com/content/www/us/en/support/articles/000057824/graphics.html
23. Apple, external graphics: https://support.apple.com/en-us/102363
24. Linux, segmentation offloads: https://docs.kernel.org/networking/segmentation-offloads.html
25. Linux, checksum offloads: https://raw.githubusercontent.com/torvalds/linux/master/Documentation/networking/checksum-offloads.rst
26. ifconfig(8), mirror: https://keith.github.io/xcode-man-pages/ifconfig.8.html
27. RFC 2544, appendix B: https://www.rfc-editor.org/rfc/rfc2544.txt
28. USB-IF naming guidelines, 2024: https://www.usb.org/sites/default/files/usb_data_performance_language_usage_guidelines_jan_2024.pdf
29. USB-IF class codes: https://usb.org/defined-class-codes
30. USB Type-C: https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf and https://www.usb.org/usb-type-cr-cable-and-connector-specification
31. Intel Thunderbolt 5 brief: https://www.intel.com/content/dam/www/central-libraries/us/en/documents/2023-09/thunderbolt-5-technology-brief.pdf
32. USB-IF Power Delivery: https://www.usb.org/usb-charger-pd and https://www.usb.org/sites/default/files/2021-05/USB%20PG%20USB%20PD%203.1%20DevUpdate%20Announcement_FINAL.pdf
33. Microsoft device identification: https://learn.microsoft.com/en-us/windows-hardware/drivers/install/step-1--the-new-device-is-identified and https://learn.microsoft.com/en-us/windows-hardware/drivers/install/standard-usb-identifiers
34. Linux USB hotplug and PCI: https://raw.githubusercontent.com/torvalds/linux/master/Documentation/driver-api/usb/hotplug.rst and https://raw.githubusercontent.com/torvalds/linux/master/Documentation/PCI/pci.rst
35. Apple IOKit matching (archived): https://developer.apple.com/library/archive/documentation/DeviceDrivers/Conceptual/IOKitFundamentals/Matching/Matching.html
36. Linux `nvme/host/pci.c` and `hid-core.c`: https://raw.githubusercontent.com/torvalds/linux/master/drivers/nvme/host/pci.c and https://raw.githubusercontent.com/torvalds/linux/master/drivers/hid/usbhid/hid-core.c
37. Apple, accessories: https://support.apple.com/en-us/102282
38. system_profiler(8) and ioreg(8), mirror: https://keith.github.io/xcode-man-pages/system_profiler.8.html and https://keith.github.io/xcode-man-pages/ioreg.8.html
39. Apple, Thunderbolt cables, 2024: https://support.apple.com/en-us/118204
40. USB-IF naming, 2018: https://www.usb.org/sites/default/files/usb_3_1_language_product_and_packaging_guidelines_final_0.pdf , https://www.usb.org/sites/default/files/usb_3_2_language_product_and_packaging_guidelines_final.pdf
41. USB-IF, 480 Mb/s: https://www.usb.org/node/214
42. Keysight, PCIe standards: https://www.keysight.com/blogs/en/inds/2020/03/30/pcie-standards-what-you-need-to-know
43. Samsung, DDR4, 2013: https://news.samsung.com/global/samsung-now-mass-producing-industrys-most-advanced-ddr4-using-20-nanometer-class-process-technology
44. Intel, PCI Express architecture: https://www.intel.com/content/www/us/en/io/pci-express/pci-express-architecture-general.html
45. Intel, ATX guide, 2024: https://cdrdv2-public.intel.com/613768/613768_2.11.pdf
