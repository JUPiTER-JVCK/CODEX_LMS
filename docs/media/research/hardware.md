# Research brief: Hardware

No Mac was used: every Mac command is **NOT RUN**. `hardware-checks.py` runs the sums and programs.

## 1. Identity

- ID `hardware`, title **Hardware**, subtitle "The physical parts of a computer." Existing section ID `next` stays.
- Part `found`, after `machine`. Level core.
- Needs: `computers`, `machine`.
- **130 minutes** by the formula in `tools/restructure.py` (Task 1.4). Planned per section as words/code lines/runs/labs; words are the draft below plus lab introductions and the one table:

`opening` 105/5/0/0, `board` 140/9/0/0, `package` 210/5/0/0, `modules` 290/8/1/2, `disk` 210/14/1/1, `drives` 205/4/0/1, `graphics` 120/3/0/1, `adapter` 190/12/1/1, `usb` 255/0/0/1, `usb-power` 145/3/0/1, `plug` 195/4/0/1, `specs` 30/7/0/0, `mistakes` 60/0/0/0, `practice` 15/0/0/0, `real` 30/6/0/0, `next` 50/0/0/0.

Sum: 2,250 words, 80 code lines, 3 runs, 9 labs, plus 2 coding exercises, 5 terminal or thinking exercises and 10 questions. 2,250/200 + 80/6 + 3×0.5 + 9×5 + 2×12 + 5×5 + 10 = **130.1**, rounded to **130** [TESTED]. The project is outside.

## 2. Already in the book

**One home each.** For everything listed here, `hardware` gives at most two sentences and a link, then adds only what follows the dash.

- `computers#hardware`: CPU, RAM, storage, latency ladder, "unified memory" — the physical parts.
- `machine#cycle`, `#speed`, `#bus`: instruction cycle, pipelines, bus, interrupt, DMA — nothing.
- `machine#memory`: rows, row buffer, cache — modules, channels, ECC modules.
- `machine#ssd`: wear, erase blocks, FTL — SATA, NVMe, M.2.
- `machine#gpu`: many cores — integrated against discrete.
- `ai-inference#fit`: memory bandwidth limits a model — where the peak figure comes from.
- `db-engine#pages`: disk page cost — the mechanism that causes it.
- `os-internals#scheduling`: programs sharing cores — nothing.
- `codes#repair`: Hamming code — memory that uses such a code.
- `networks#mac-addresses`, `net-local#privatemac`, `#ifconfig`: MAC address — offload only.
- `itp-pcap`: checksum arithmetic. The home of offload moves here.
- `rfdev-alfa#usb`, `#enumeration`, `#composite`, `#endpoints`, `#port`; `rfdev-stack#modalias`, `#firmware`: descriptor, interfaces, one adapter's power, Linux module loading.
- `hack-physical#usb`, `#boot`: lying devices, accessory approval, firmware security.
- `hdmi#connector`, `#edid`: hot plug detect, EDID.
- `system#reference`: `system_profiler`, `diskutil`, `sysctl`.

**Missed by `coverage.md`:** `db-engine#pages` already has spinning-disk figures.

**The USB decision.** `hardware` is home to connectors, speed names, classes, USB-C and Power Delivery. `rfdev-alfa` keeps descriptor bytes, enumeration, interfaces and endpoints: its practice items with permanent IDs depend on them. Exact change: in `chapters/ch_rf_01_alfa.py`, after the table in `port`, add `P("The connector shapes and names such as “USB 5Gbps” are explained in [Hardware](#hardware/usb).")`.

**Left to neighbours:** `screens`, `sound` (chips), `circuits` (motors and coils), `ble`, `hdmi` (and DisplayPort). Pins stay in `hw-embedded`.

## 3. After this chapter the reader can

1. Name the parts on a main board, and say how an Apple silicon Mac differs from a desktop PC.
2. Work out peak memory bandwidth from the transfer rate and the channels, and say what ECC does and does not catch.
3. Estimate the time of a disk read from seek, rotation and transfer.
4. Tell a drive's shape apart from its link, and find the ceiling the link sets.
5. Say what a network card does for the processor, and why a capture can then look wrong.
6. Predict the speed and charging power of a USB connection from its weakest part.
7. Say at which step a new device stopped: detect, identify, match or load.

## 4. Sections

### `opening`: From drawing to parts

**Draft.** The last chapter built a computer as an idea: gates, a cycle, a cache, a model of an SSD. None of that can be bought. What can be bought, or is already on your desk, is a set of parts with shapes, sockets and labels. Each label is a promise about speed, and the slowest promise on a path wins. A desktop PC is built from parts that can be replaced. A Mac with Apple silicon does the same jobs with very few separate parts: the processor, the graphics and the memory arrive as one piece. You do not need to open either of them.

**Analogy.** A recipe against a kitchen.

**Picture.**

```text
idea in the last chapter        part in this one
processor cycle          ->     processor chip
memory rows              ->     memory modules, or memory in the chip package
flash model              ->     solid-state drive
devices on a bus         ->     slots, ports and cards
```

**Claims.** M1: one chip, memory in the same package [SOURCE 1].

### `board`: The board everything plugs into

**Draft.** The **motherboard** (main board, or logic board) is the circuit board that joins the parts. On a desktop PC it has a socket for the processor, slots for memory, connectors for drives, long **PCI Express** slots for cards, and ports at the back. PCI Express, written PCIe, is the fast point-to-point link between the processor and the things plugged into it. A laptop does the same jobs on a smaller board, with fewer parts you can take out. Around the board are a power supply, which turns mains or battery power into the voltages the parts need, and cooling, a metal **heat sink** and usually a fan. A small memory chip on the board holds the **firmware**, the program that starts the machine; [Physical and Local Access](#hack-physical/boot) takes up its security.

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

**Claims.** M.2 and add-in cards [SOURCE 17]. The layout is simplified; say real boards differ.

### `package`: The processor as a part

**Draft.** What you hold is a **chip package**: the silicon inside a carrier with contacts underneath. Intel describes three ways to attach it. **PGA** has pins on the package. **LGA** has flat pads, and the pins sit in the socket. **BGA** has balls of solder and is fixed to the board, with no socket. A **CPU socket** accepts only its own family: Intel's Core Ultra 200S desktop processors (2024) need the LGA1851 socket. In a Mac with Apple silicon there is nothing to swap: the chip and its memory are part of the machine you bought. Inside one package are several **cores**, each able to run its own program, as [scheduling](#os-internals/scheduling) assumed. They need not be alike: M1 has four fast and four economical ones. Some processors also show each core to the system twice (**simultaneous multithreading**; Intel says Hyper-Threading). The two share parts of one core, so two threads are not two cores. Speed is also limited by heat. When a processor reaches its temperature limit it lowers its own clock and voltage. A short test can therefore flatter a thin machine.

**Analogy.** A workshop with several benches; two people sharing one bench get in each other's way.

**Picture.**

```text
 top      [ heat sink ]
          [ lid / silicon ]
 package  [ core core core core | cache | graphics ]
 contacts  . . . . . . . .     LGA: pads · PGA: pins · BGA: solder
 board    ═══════ socket (or none) ═══════
```

**Claims.** PGA, LGA, BGA [SOURCE 2]; LGA1851 [SOURCE 3]; M1 cores [SOURCE 1]; SMT [SOURCE 4]; `hw.physicalcpu`, `hw.logicalcpu` [SOURCE 5]; throttling [SOURCE 6]. That Apple solders its chips is [UNVERIFIED]; say "nothing to swap".

### `modules`: Memory on the board

**Draft.** On a desktop PC memory is bought as **memory modules**: small boards of chips, usually called **DIMMs**. A laptop that has slots takes the shorter **SO-DIMM**. The generation, such as DDR4 or DDR5 (on sale since 2021), is cut into the shape: a notch stops a module going into the wrong slot. The processor reaches memory over one or more **channels**, separate paths that work at the same time. A channel is 64 bits, 8 bytes, wide, so its peak is the transfer rate times 8. DDR5-4800 gives 38.4 GB a second on one channel and 76.8 on two. Two modules on two channels help; two on the same channel add room but no speed. A DDR5 module splits its 64 bits into two halves of 32, which is not the same as two channels on the board.

Bits sometimes flip. **ECC** (error-correcting code) memory stores extra check bits, classically 8 for every 64, so that one wrong bit is repaired and two are reported. The idea is in [Codes](#codes/repair). DDR5 chips also repair errors inside themselves (**on-die ECC**), but that cannot catch an error on the way to the processor. The system can log each correction, and a module that keeps needing them gets replaced.

In a Mac with Apple silicon the memory sits in the chip package. Choose the amount when you buy. Apple says, for instance, that a Mac mini with an M-series chip cannot have memory added.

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

**Claims.** DIMM 288 pins, SO-DIMM 262 pins, notch, on-die ECC limit, two 32-bit subchannels, 2021 [SOURCE 7]; channel, 72-bit word, single-error correction and double detection, DIMM as replaceable unit [SOURCE 8]; peak formula [SOURCE 9]; Mac mini memory in the chip package [SOURCE 10]; figures [TESTED]. Slot names are [UNVERIFIED]: the lab's board is made up; say to read the manual.

### `disk`: Hard disks

**Draft.** A **hard disk** keeps bits as magnetism on spinning **platters**. A **head** for each surface rides on an arm, moved by a coil motor. The surface is divided into circular **tracks**, and tracks into **sectors**. To read a sector the arm first moves to the track (**seek time**), then waits for the sector to come round (**rotational latency**), and only then transfers. At 7,200 turns a minute one turn takes 8.33 ms, so the average wait is half of that, 4.17 ms. One drive's data sheet adds an average seek of 8.5 ms. A small read at a random place therefore costs about 12.7 ms, and the drive manages some 79 a second. Read in order, the same drive gives 125 MB a second. One gigabyte takes eight seconds in order and 52 minutes in random 4 KiB pieces. A solid-state drive has no arm and no platter to wait for, which is the whole difference. Disks remain common where room matters more than waiting. Modern ones use 4,096-byte sectors inside while often still presenting 512-byte ones.

**Analogy.** A record player: moving the arm and waiting for the groove, against skipping nowhere.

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

**Claims.** Drive figures [SOURCE 11], a 2009 model: say so. A 2025 drive still waits 4.16 ms and reaches 285 MB/s [SOURCE 14]. Arm and coil motor [SOURCE 12]; sector sizes [SOURCE 13]; results [TESTED].

### `drives`: Solid-state drives and their links

**Draft.** [The SSD model](#machine/ssd) explained what flash does. The part you buy adds two separate choices: a **shape** and a **link**. **SATA** is the older link, made for disks: at 6 Gb/s, after its coding, at most 600 MB a second. **NVMe** is a way of talking to flash over PCIe, with many queues of commands where SATA has one queue of 32. PCIe speed depends on its generation and its number of **lanes**: one lane carries about 1 GB a second in generation 3, 2 in generation 4 and 4 in generation 5, and a drive commonly uses four. The shapes are a 2.5-inch box with a cable, the small **M.2** stick, and server forms. The trap is M.2: it is a shape, and it can carry SATA or PCIe. A stick that fits is not yet a stick that works. On a desktop PC a drive is added by plugging it in. In a Mac, treat internal storage as chosen at purchase. The 2023 Mac Pro is an exception: it takes Apple's own modules, which are paired with that machine.

**Analogy.** A plug that fits a socket without the right service behind it.

**Picture.**

```text
 2.5-inch box ──cable──▶ SATA port      ≤ 600 MB/s
 M.2 stick ──▶ M.2 slot wired for SATA  ≤ 600 MB/s
 M.2 stick ──▶ M.2 slot wired for PCIe  gen 3 ×4 ≈ 3.9 GB/s
                                        gen 4 ×4 ≈ 7.9 GB/s
```

**Claims.** SATA 6 Gb/s, 8b/10b [SOURCE 15]; NVMe queues, 64K against one queue of 32 [SOURCE 17]; M.2 carries SATA or PCIe [SOURCE 18]; per-lane rates and coding [SOURCE 19]; ceilings [TESTED]; samples rated 560 and 7,450 MB/s [SOURCE 20]; Mac Pro modules [SOURCE 21]. "Chosen at purchase" rests on finding no Apple procedure except the Mac Pro's, [UNVERIFIED]; no item of practice depends on it; current NVMe base revision 2.4 dated 31 July 2026 [SOURCE 16].

### `graphics`: Graphics, inside or on a card

**Draft.** [Many simple cores](#machine/gpu) can live in two places. **Integrated graphics** is built into the processor and uses the same memory. A **discrete** graphics card has its own processor and its own memory, sits in a PCIe slot and draws more power. The card is faster at arithmetic, but data must cross the slot to reach it. Work that is large for each byte sent repays the trip; small jobs do not. Apple silicon graphics are integrated, with unified memory, and Apple supports external graphics cards only with Intel Macs.

**Analogy.** A colleague at your desk against a faster specialist across town.

**Picture.**

```text
 integrated:  [ CPU cores | GPU cores ] ══ one memory
 discrete:    [ CPU ] ══ memory        [ GPU ] ══ its own memory
                 └────────── PCIe slot ──┘
```

**Claims.** [SOURCE 22]; Intel Mac required for an external card [SOURCE 23]; M1 unified memory [SOURCE 1].

### `adapter`: The network card

**Draft.** The **network interface controller**, **NIC** or network card, puts frames on the wire or the air and takes them off. It may be a card, a USB stick or a corner of the main chip. It comes with a [MAC address](#networks/mac-addresses); the system can tell it to use another, as [private Wi-Fi addresses](#net-local/privatemac) do. A busy link is real work: a full 1 Gb/s link carries 81,274 full-size frames a second, or 1,488,095 of the smallest. So the card takes over repetitive jobs. This is **offload**. With **checksum offload** it fills in the checksum. With **TCP segmentation offload** (TSO) the system hands over one large block, and the card cuts it into frames and numbers them; TSO needs checksum offload. A capture on the sending computer is taken before the card acts, so it can show one impossible 64,000-byte packet with an unfinished checksum. The cable carried 44 ordinary frames. `ifconfig` lists what your card offers in its `options` line.

**Analogy.** Handing a mail room one pile and an address list instead of stuffing 44 envelopes yourself.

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

**Claims.** Address can be set; offload options [SOURCE 26]; TSO and its need for checksum offload [SOURCE 24]; checksum offload [SOURCE 25]; frame rates [SOURCE 27], [TESTED]. The capture picture is a model.

### `usb`: USB plugs, speeds and jobs

**Draft.** USB answers three separate questions, and the box often answers only one. **What shape is the plug?** Type-A is the flat rectangle at the computer end, Type-B and Micro-B belong to older devices, and **USB-C** is the small oval that goes in either way up. **How fast?** The naming guidance of January 2024 asks for names that give the signalling rate: USB 5Gbps, 10Gbps, 20Gbps, 40Gbps, 80Gbps. Older USB 2.0 is 480 Mb/s. A connection runs at what the port, the cable and the device all manage. A USB-C shape promises no speed at all: some such cables carry only USB 2.0. **What is it?** A device declares a **class**: 01 audio, 03 keyboard and mouse (HID), 07 printer, 08 mass storage, 09 hub, 0E video, FF vendor's own. One driver can serve every device of a class. **Thunderbolt** uses the same USB-C shape for faster links, 40 Gb/s in version 4 and 80 in version 5, and the socket may also carry a display signal ([TV and HDMI](#hdmi)).

**Analogy.** A road's gate shape, speed limit and the kind of vehicle are three different signs.

**Picture.** A table: the three questions, their answers and one example each.

**Claims.** Names [SOURCE 28]; classes [SOURCE 29]; either-way plug and Type-A, B, Micro-B [SOURCE 30]; Thunderbolt 4 and 5 [SOURCE 31].

### `usb-power`: USB-C and Power Delivery

**Draft.** Power is agreed, not pushed. A plain USB-C source can offer 5 volts at a default level, 1.5 A or 3 A. **USB Power Delivery** lets the two ends negotiate more: fixed steps of 5, 9, 15 and 20 volts, and, since version 3.1 (May 2021), 28, 36 and 48 volts, up to 240 watts. Watts are volts times amps, and the cable limits the amps. An ordinary USB-C cable is good for 3 A, so 60 W at 20 V. A cable rated for 5 A carries an electronic marker saying so, giving 100 W; the three higher voltages need a cable made for 240 W. The contract is what charger, cable and device all accept.

**Analogy.** A waiter who serves only what the kitchen has, the tray can carry and you ordered.

**Picture.**

```text
 charger: "I can offer 5, 9, 15, 20 V"  ──▶
                      cable: "3 A"      ── limits ──▶
 device:  "20 V, please"                ◀──   contract: 20 V × 3 A = 60 W
```

**Claims.** Current levels, 5 A cables marked [SOURCE 30]; Power Delivery 3.1 steps and 240 W [SOURCE 32]; sums [TESTED].

### `plug`: Plug and play

**Draft.** "Plug and play" is four steps that usually succeed unnoticed. **Detect:** the port notices something, as the HDMI [hot plug](#hdmi/connector) wire does for a screen. **Identify:** the system asks, and the device answers with numbers: a USB or PCIe device gives a vendor number, a product number and a class. **Match:** the system looks for a **driver**, the program that knows how to work the device. A driver written for that exact vendor and product is more specific than one for a whole class. **Load:** the driver starts and offers the device to programs. Each step fails differently. A charge without data often points to a failure to detect. A device listed with its numbers but doing nothing usually has no driver. The interview itself is [enumeration](#rfdev-alfa/enumeration), and Linux's matching is in [Firmware, Drivers and the Kernel](#rfdev-stack/modalias). The answers are claims, not proof ([USB: a port that trusts](#hack-physical/usb)), so a Mac laptop with Apple silicon asks before a new accessory may connect.

**Analogy.** A visitor at reception: noticed, asked for a badge, matched to a host, taken in.

**Picture.**

```text
 detect ─▶ identify ─▶ match ─▶ load ─▶ usable
 "something   "vendor aaaa,   "exact driver?     "keyboard
  is there"    product 0001,   else class         types"
               class 03"       driver? else none"
```

**Claims.** Matching on Windows [SOURCE 33], Linux [SOURCE 34], macOS [SOURCE 35, archived]; class match for keyboards and NVMe [SOURCE 36]; accessory approval [SOURCE 37]. Charge without data as a failed detect is [UNVERIFIED]: write "often points to".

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

**Draft.** All of these only read. A report can name your serial number and addresses: `-detailLevel mini` leaves personal information out, but read it before you share it.

**Picture** (NOT RUN).

```sh
sysctl -n hw.memsize hw.physicalcpu hw.logicalcpu
system_profiler -detailLevel mini SPHardwareDataType SPStorageDataType
system_profiler -listDataTypes | grep -i -e memory -e display -e usb -e nvme
ioreg -p IOUSB -w0
ifconfig en0 | grep options
diskutil info /
```

**Analogy.** None. **Claims.** Options [SOURCE 38]; the two data types are already used in this book. Find other names with `-listDataTypes` and promise no output line.

### `next`: Key terms and what comes next

**Draft.** You can now name the parts and the ceiling each one sets. One part has been left out on purpose, the one you look at. Next: [TV and HDMI](#hdmi), which reads the panel, the timing and the cable that decide the mode.

**Analogy.** None.

**Terms:** motherboard, chip package, CPU socket, simultaneous multithreading, DIMM, memory channel, ECC, seek time, rotational latency, SATA, NVMe, PCIe lane, integrated graphics, discrete graphics, network interface controller, TCP segmentation offload, USB device class, USB Power Delivery, driver, plug and play.

## 5. Labs

All are labelled models; no question's case is offered on the controls.

**`lab-hw-channels`** (widget `hwchannels`). Evidence: a four-slot board with lit channels, capacity, peak GB/s, time to read 32 GB once. Controls: type (DDR4-3200, DDR5-4800, DDR5-6400); one or two 16 GB modules; where (same channel, one each), greyed with one module. Question: a server has eight channels of DDR5-4800, one module each. Peak? Answer **307.2 GB/s**.
- 38.4: "That is one channel. Eight work at once."
- 153.6: "4800 already counts both edges of the clock. Do not halve it."
- 2,457.6: "That is gigabits. A channel moves 8 bytes a transfer."

**`lab-hw-ecc`** (`hwecc`). Evidence: stored bits, arriving bits, what was repaired or reported, error counter, what the program receives. Controls: protection (none, on-die only, ECC module); where the fault is (inside a chip, on the wires); bits flipped (1, 2). Model: on-die promises one bit inside a chip and nothing on the wires; the ECC module repairs one, reports two. Question: one module's log shows 40 corrected errors this week and programs ran correctly. What now? Answer **plan to replace that module**.
- Nothing, they were corrected: "Each was repaired, but a part that keeps failing may next fail by two bits."
- Turn ECC off: "The errors would remain and you would stop seeing them."
- Reinstall the system: "The log points at a part, not at software."

**`lab-hw-disk`** (`hwdisk`). Evidence: arm and platter drawing, seek, wait, transfer, requests a second, total. Controls: 5,400 or 7,200 rpm; average seek 4 to 12 ms; in order or random 4 KiB; amount 1 to 1,000 MB. Question: the same seek of 8.5 ms at 10,000 rpm. One random read, ignoring transfer? Answer **11.5 ms**.
- 14.5: "You waited a whole turn. On average it is half."
- 9.1: "Spinning faster does not move the arm faster."
- 8.5: "The sector still has to come round."

**`lab-hw-link`** (`hwlink`). Evidence: whether it fits, whether it is found, ceiling, time for 100 GB, the limiting part. Controls: drive (2.5-inch SATA 560; M.2 SATA 560; M.2 NVMe 7,450 MB/s); socket (SATA port, M.2 SATA only, M.2 PCIe); PCIe generation 3, 4, 5 and lanes 1, 2, 4, shown only for a PCIe socket. A wrong combination says why. Question: the NVMe drive goes into a USB 10Gbps enclosure. At most how fast? Answer **1,250 MB/s**, before overhead.
- 7,450: "That is the drive's rating; the USB link is slower."
- 10,000: "Bits, not bytes. Divide by 8."
- 600: "That is SATA's ceiling. This path uses USB."

**`lab-hw-graphics`** (`hwgraphics`). Evidence: copy time, arithmetic time, total, for both. Controls: chosen processor (integrated 1,000, discrete 10,000 billion operations a second, invented); data 1 to 8 GB; operations per byte 1 to 1,000; passes over the data (1 or 10). Copy over PCIe 4.0 ×16, 31.5 GB/s. Question: 20 operations a byte in each pass, and the data is copied once and used for 100 passes. Which finishes first? Answer **the card**.
- The integrated one, since 20 is below the break-even: "That holds for one pass. Here one copy is shared by 100."
- The card, by exactly ten times: "The copy is still added once, so a little less than ten."
- It depends on the data size: "Size scales copy and arithmetic alike."

**`lab-hw-nic`** (`hwnic`). Evidence: pieces built by the system, frames on the cable, wire bytes, time, what a capture shows. Controls: send 1,460 or 64,240 bytes; checksum offload; TSO (switched off with a message when checksum offload is off); capture on the sender or on the cable; 100 Mb/s, 1 or 10 Gb/s. Question: your own capture shows one TCP packet of 32,000 bytes on an interface with an MTU of 1500. Best explanation? Answer **the card cuts it up after the capture point**.
- The network allows huge frames: "The MTU on this interface says 1500."
- Wireshark is broken: "It recorded faithfully what the kernel handed over."
- The server ignores the MTU: "This packet is on its way out of your computer."

**`lab-hw-usb`** (`hwusb`). Evidence: the three speeds, the weakest marked, time for 10 GB at that ceiling. Controls: port (480 Mb/s, 5, 10, 40 Gb/s); cable (480 Mb/s, 10, 40 Gb/s); device (480 Mb/s stick, 5 Gb/s disk, 10 Gb/s SSD). Question: port and cable are 40 Gb/s; a drive sold as USB 20Gbps runs at that speed. Shortest time for 25 GB? Answer **10 seconds**.
- 5: "You used the port and cable. The drive is slower."
- 1.25: "25 GB is 200 gigabits, not 25."
- 40: "That is 5 Gb/s. Nothing here is that slow."

**`lab-hw-power`** (`hwpower`). Evidence: the offers, the cable limit, contract in volts, amps and watts, and whether it charges fully, slowly or not at all. Controls: charger (15, 65, 140, 240 W); cable (3 A, 5 A, 240 W); device (5, 30, 96, 180 W); device speaks Power Delivery or not (without it: 5 V at the offered current). Question: a 100 W charger, an unmarked cable, a Power Delivery laptop that wants 90 W. At most? Answer **60 W**.
- 100: "The charger can, the cable cannot: 3 A at 20 V."
- 90: "A device cannot draw more than the contract."
- 15: "That is 5 V at 3 A, without Power Delivery. These two negotiate 20 V."

**`lab-hw-plug`** (`hwplug`). Evidence: a ladder of detect, permission, identify, match, load, with invented numbers and the rule that matched. Controls: device (keyboard, flash drive, webcam with microphone, a maker's own board of class FF, internal NVMe drive); maker's driver installed; accessory allowed (greyed for the internal drive). Question: something shaped like a flash drive declares class 07. What is it treated as, once allowed? Answer **a printer**.
- As storage, because of its shape: "The computer never sees the shape, only the answers."
- A keyboard: "That is class 03. 07 is a printer."
- The system detects the lie: "It has nothing to compare the claim with."

## 6. Project

**`hw-project` "What limits this computer?"** 60 minutes; `python3` and the Terminal. Supplied: `labs/hardware/practice-pc.json`, marked **made up for practice**, and `inventory-template.json`. 

1. `read`: say what each entry is.
2. `write`: `inventory.py` prints each part with its ceiling; a `null` prints as `not shown`.
3. `find`: three limits are planted and each follows from the supplied numbers: both modules on channel A (25.6 instead of 51.2 GB/s); a 7,450 MB/s drive in a PCIe 3.0 ×4 slot (3,938); a 10 Gb/s drive on a 480 Mb/s port (100 GB takes 1,667 s instead of 80). [TESTED]
4. `judge`: for each, say what to move, or that only another board would help (the drive slot).
5. `own`: copy the template and fill it by hand from the `real` commands, naming the command for every value; leave `null` where macOS does not show it. No fault is expected on your own machine.

**Pass:** the supplied report names all three with their figures; the own report, if a Mac is at hand, has a source for every value. Readers without a Mac finish steps 1 to 4. The script reads only the book's JSON, not macOS field names.

## 7. Practice items

| ID | Kind | Task and answer |
| --- | --- | --- |
| `hw-ex-access` | py | `access_ms(seek_ms, rpm, size_bytes, mb_per_s)`, rounded to two places; `(8.5, 7200, 4096, 125)` gives 12.7 |
| `hw-ex-driver` | py | `choose(device, drivers)`: exact vendor and product beats class; else `None` |
| `hw-ex-spec` | think | For each line of the `specs` list, say whether a change uses a socket, slot, drive slot or port. Which of these does Apple say an M-series Mac mini cannot upgrade? Memory |
| `hw-ex-bottleneck` | think | 100 GB from a 10 Gb/s external SSD to another computer over 1 Gb/s Ethernet: the network, at least 800 s |
| `hw-ex-capture` | think | A 14,600-byte packet, checksum unfinished, in a sender's capture: how many frames crossed? Ten |
| `hw-ex-cable` | think | Two cables look alike; one disk copies at 40 MB/s with one and 400 with the other. What differs, and how to tell |
| `hw-ex-inventory` | terminal | Run the `real` commands; write which part each output describes, without serial numbers |

**Checkpoint `hw-check`** (ten; correct answer first, builder shuffles):
1. Two modules in one channel give: more room, same peak / double peak / ECC.
2. On-die ECC cannot catch: an error on the wires / one cell flip / any error.
3. Rotational latency is: waiting for the sector / moving the arm / transfer.
4. M.2 names: a shape / a speed / NVMe.
5. PCIe 4.0 ×4 is about: 7.9 GB/s / 600 MB/s / 4 Gb/s.
6. Discrete graphics have: their own memory / no processor / the processor's memory.
7. With TSO the frames are cut by: the card / the program / the router.
8. A USB-C plug promises: its shape only / 10 Gb/s / 100 W.
9. An unmarked USB-C cable at 20 V carries at most: 60 W / 100 W / 240 W.
10. A device listed with its numbers but unusable probably lacks: a driver / power / a plug.

## 8. Build spec

**Create:** `src/ws-hardware.js`, `src/hardware.add.css`, `src/ws-9-art-hardware.js` (one opening picture), `test/hardware.py`, `labs/hardware/practice-pc.json`, `labs/hardware/inventory-template.json`. **Rewrite** `chapters/ch_found_04_hardware.py`: keep ID, title, subtitle, `after`, `file` and `next`; set the measured time, `needs=['computers','machine']`, goals, terms, summary.

**Labs:** `lab-hw-channels`, `-ecc`, `-disk`, `-link`, `-graphics`, `-nic`, `-usb`, `-power`, `-plug`. None of these IDs exists today [TESTED].

**Neighbours:** `machine` closes with "Next: [Hardware]", still true. `hdmi` opens without referring back.

**Lead: repository rules** (lines at `910636b`):

- `chapters/ch_found_04_hardware.py:3`: delete the placeholder comment.
- `tools/consistency.py:33` (used at 376): `UNWRITTEN = ()`.
- `tools/restructure.py:960` (used at 997): `OUTSIDE = ()`.
- `tools/study_times.py:8` and `:22`: remove the two mentions of the placeholder.
- `test/paths.py:17` (used at 64 and 73): `SKIP = set()`.
- `src/ws-0-paths.js:7-8` and `:39`: `SKIP = {}`, and add `'hardware'` after `'machine'` in "Systems and hardware". Not in section 5 of the plan.
- `test/uipolish.py:248-252`: see below.
- `docs/restructure/BLUEPRINT.md:26` and `:34`: remove ‡; redo the hours of part 5.
- `docs/expand/PLAN.md:28`, `:75`, `:120`: note that `docs/media/PLAN.md` replaces them.
- `docs/wiki/Authoring-Style-Guide.md:9`: delete the two placeholder sentences.
- `README.md:37` (hand-written column): "a Hardware chapter still being written" becomes "the physical parts of a computer".

**Lead: now-false prose** ("still being written"):
- `chapters/ch_srv_02_os.py:4`: "[Hardware](#hardware) named the parts you can touch."
- `chapters/ch_found_c_memory.py:593`: "[Hardware](#hardware) named the memory itself."
- `chapters/ch_found_hw_embedded.py:50`: "[Hardware](#hardware) named the parts, and is not a prerequisite here."

**`test/uipolish.py`.** The rail hides below three sections (`MIN_SECTIONS` in `src/ws-0-rail.js`). Of 202 chapters only `hardware` has fewer than three level-2 headings (`posters` has three); special pages hide the rail anyway. So **nothing else has one section**. Make a case (NOT RUN):

```python
go(page, 'posters')
page.evaluate("() => { document.querySelector('#page h2.s[id]').remove(); document.dispatchEvent(new CustomEvent('codex:page', {detail: {}})); }")
check(not page.evaluate('() => document.querySelector(".rail")?.classList.contains("on")'), 'T5: rail hidden below three sections')
```

No change: `test/restructure.py:549`, the "lost text" list (simulated), `apps/tui`, `apple`.

**Lead: optional links**, one sentence each: `computers#hardware`, `db-engine#pages` (to `hardware/disk`), `codes#repair` (to `modules`), `net-local#ifconfig` and `itp-pcap` (to `adapter`), and the `rfdev-alfa` sentence of section 2. Picture caption in `data/placements.json`.

**Links to add later:** `hardware#next` to `#screens`, which will stand between `hardware` and `hdmi`; `disk` to `#circuits` (coil motor); `usb` to `#sound` (audio class) and to the DisplayPort section of `hdmi`; `plug` to `#screens` and `#ble`.

## 9. Open questions for Gotti

1. Will you run the `real` commands and send the output, without serial numbers and addresses, for the chapter to show?
2. macOS 26 reportedly renamed the USB report of `system_profiler` (community reports only). Rely on `ioreg` for USB? Recommended: yes.
3. Is the USB split in section 2 right: names and power here, descriptor bytes staying in `rfdev-alfa`?
4. Firmware is not on your list: two sentences and a link. Enough?
5. Add `hardware` to the "Systems and hardware" learning path? Recommended: yes.

## 10. Sources

All read 28 December 2026. "Mirror": copied Apple manual pages.

1. Apple unleashes M1: https://www.apple.com/newsroom/2020/11/apple-unleashes-m1/
2. Intel package glossary: https://www.intel.com/pressroom/kits/45nm/leadfree/lf_glossary.pdf
3. Intel Core Ultra 200S briefing: https://download.intel.com/newsroom/2024/client-computing/Intel-Core-Ultra-200S-Series-Presentation.pdf
4. Linux, L1TF (SMT): https://raw.githubusercontent.com/torvalds/linux/master/Documentation/admin-guide/hw-vuln/l1tf.rst
5. sysctl(3), mirror: https://keith.github.io/xcode-man-pages/sysctl.3.html
6. Intel 10th Gen datasheet, vol. 1: https://www.intel.com/content/dam/www/public/us/en/documents/datasheets/10th-gen-core-families-datasheet-vol-1-datasheet.pdf
7. Kingston, DDR5 Memory Standard: https://media.kingston.com/kingston/articles/MKF_954-DDR5-Collateral_us.pdf
8. Linux EDAC: https://docs.kernel.org/driver-api/edac.html
9. Intel, maximum memory bandwidth: https://www.intel.com/content/www/us/en/support/articles/000056722/processors/intel-core-processors.html
10. Apple, Mac mini memory: https://support.apple.com/en-us/102328
11. Seagate Barracuda 7200.12 manual, 2009: https://www.seagate.com/staticfiles/support/disc/manuals/desktop/Barracuda%207200.12/100529369f.pdf
12. WD Ultrastar HC690 manual, 2024: https://documents.westerndigital.com/content/dam/doc-library/en_us/assets/public/western-digital/product/data-center-drives/ultrastar-dc-hc600-series/product-manual-ultrastar-dc-hc690-sata.pdf
13. WD, Advanced Format: https://documents.westerndigital.com/content/dam/doc-library/en_us/assets/public/western-digital/collateral/white-paper/white-paper-advanced-format.pdf
14. Seagate Exos data sheet, 2025: https://www.seagate.com/content/dam/seagate/en/content-fragments/products/datasheets/exos-m-v1-2/exos-v1-2-DS2045-4-2511-en_US.pdf
15. Serial ATA Revision 3.0, 2009: https://sata-io.org/system/files/specifications/SerialATA_Revision_3_0_Gold.pdf
16. NVMe Base Specification 2.4: https://nvmexpress.org/wp-content/uploads/NVM-Express-Base-Specification-Revision-2.4-Ratified-2026.07.31.pdf
17. NVMe overview: https://nvmexpress.org/wp-content/uploads/NVMe_Overview.pdf
18. SATA-IO, M.2 slides: https://sata-io.org/sites/default/files/documents/M2_Webcast_Slides.pdf
19. Linux `pci.h`: https://raw.githubusercontent.com/torvalds/linux/master/drivers/pci/pci.h
20. Samsung 870 EVO and 990 PRO data sheets: https://download.semiconductor.samsung.com/resources/data-sheet/Samsung_SSD_870_EVO_Data_Sheet_Rev1.1_230509.pdf and https://download.semiconductor.samsung.com/resources/data-sheet/samsung_nvme_ssd_990_pro_datasheet_rev.2.0.pdf
21. Apple, Mac Pro SSD modules: https://support.apple.com/en-us/101836
22. Intel, integrated and discrete graphics: https://www.intel.com/content/www/us/en/support/articles/000057824/graphics.html
23. Apple, external graphics: https://support.apple.com/en-us/102363
24. Linux, segmentation offloads: https://docs.kernel.org/networking/segmentation-offloads.html
25. Linux, checksum offloads: https://raw.githubusercontent.com/torvalds/linux/master/Documentation/networking/checksum-offloads.rst
26. ifconfig(8), mirror: https://keith.github.io/xcode-man-pages/ifconfig.8.html
27. RFC 2544, appendix B: https://www.rfc-editor.org/rfc/rfc2544.txt
28. USB-IF naming guidelines, 2024: https://www.usb.org/sites/default/files/usb_data_performance_language_usage_guidelines_jan_2024.pdf
29. USB-IF class codes: https://usb.org/defined-class-codes
30. USB Type-C specification 2.0 and page: https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf and https://www.usb.org/usb-type-cr-cable-and-connector-specification
31. Intel Thunderbolt 5 brief: https://www.intel.com/content/dam/www/central-libraries/us/en/documents/2023-09/thunderbolt-5-technology-brief.pdf
32. USB-IF Power Delivery, page and 3.1 announcement: https://www.usb.org/usb-charger-pd and https://www.usb.org/sites/default/files/2021-05/USB%20PG%20USB%20PD%203.1%20DevUpdate%20Announcement_FINAL.pdf
33. Microsoft device identification: https://learn.microsoft.com/en-us/windows-hardware/drivers/install/step-1--the-new-device-is-identified and https://learn.microsoft.com/en-us/windows-hardware/drivers/install/standard-usb-identifiers
34. Linux USB hotplug and PCI: https://raw.githubusercontent.com/torvalds/linux/master/Documentation/driver-api/usb/hotplug.rst and https://raw.githubusercontent.com/torvalds/linux/master/Documentation/PCI/pci.rst
35. Apple IOKit matching (archived): https://developer.apple.com/library/archive/documentation/DeviceDrivers/Conceptual/IOKitFundamentals/Matching/Matching.html
36. Linux `nvme/host/pci.c` and `hid-core.c`: https://raw.githubusercontent.com/torvalds/linux/master/drivers/nvme/host/pci.c and https://raw.githubusercontent.com/torvalds/linux/master/drivers/hid/usbhid/hid-core.c
37. Apple, accessories: https://support.apple.com/en-us/102282
38. system_profiler(8) and ioreg(8), mirror: https://keith.github.io/xcode-man-pages/system_profiler.8.html and https://keith.github.io/xcode-man-pages/ioreg.8.html
