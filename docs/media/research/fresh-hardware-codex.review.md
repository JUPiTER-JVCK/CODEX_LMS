FIX

Check of commit `313ecd7` (`media/wrapup-codex-3`), merged without a commit into `lead/wrapup` at `8abfeab`. It was compared with the version before, the approved brief `hardware.md` with its review, and `hardware.build-review.md`.

Most of the added explanations are good: the memory steps, the 244,000 reads, the 1,460 bytes in a frame, the hexadecimal class codes and the channels in the specification. But the same fault as last time came back, and more strongly. Many passages lost a conclusion or a comparison that the brief asks for, and two corrections of the build review were undone. Two new statements are wrong for the reader: the gigabytes in the project, and the solution about the cables. The drawing of the board has a crooked edge. 23 points must be fixed, and 8 are smaller. All of them are in one patch and were tested together.

All changes are in `chapters/ch_found_04_hardware.py`. Every old text below stands exactly once in it after the merge.

## To fix

### 1. `opening`: what the chapter is about

Gates and an instruction cycle are not “those parts”. “You can buy or already own” and “each label promises a speed” were lost, and the paragraph about labels two lines later needs the second. In “its speed” it is open whether the path or the part is meant.

Old:

````text
The last chapter explained how a computer works, from gates and the instruction cycle to caches and flash storage. Here you meet those parts as things with shapes, sockets and labels. The slowest part on a path sets an upper limit on its speed.
````

New:

````text
The last chapter explained how a computer works, from gates and the instruction cycle to caches and flash storage. This one is about the parts that you can buy or already own, with their shapes, sockets and labels. Each label promises a speed, and the slowest part on a path decides.
````

### 2. `board`: the comparison with a town

The brief asks for this comparison. The new sentence about PCI Express is good and stays.

Old:

````text
A laptop’s board has fewer parts that come off.'),
````

New:

````text
A laptop’s board has fewer parts that come off. A board is like a town’s streets, and the parts are the houses along them.'),
````

### 3. `board`: the drawing is crooked

The line is one character too long, so the right edge of the board has a step. `tools/lint_ascii.py` reports it.

Old:

````text
                 │  [M.2]      [SATA] [SATA]         │
````

New:

````text
                 │  [M.2]      [SATA] [SATA]        │
````

### 4. `package`: a Mac has no socket

The brief asks for this, and the first goal of the chapter is the difference between such a Mac and a desktop PC. `modules` says it only about the memory.

Old:

````text
desktop processors of 2024 need a motherboard with the LGA1851 socket.
````

New:

````text
desktop processors of 2024 need a motherboard with the LGA1851 socket. In a Mac with Apple silicon there is nothing to swap: the chip is part of the machine you bought.
````

### 5. `package`: what a thread is, and that two threads are not two cores

The text used “threads” without saying what they are. It lost the conclusion that two threads are not two cores, on which “Common mistakes” and the line “8 cores, 16 threads” rest. “Some processors” was lost, so every processor seems to do it. The hint of `hw-ex-inventory` speaks of a core “shown twice”. The stream of instructions, which answers the reader, stays.

Old:

````text
Inside are several **cores**, each able to follow its own stream of instructions. The M1 has four fast cores and four economical ones. With **simultaneous multithreading**, also called Hyper-Threading by Intel, one core can keep track of two streams of instructions at once. The system sees two places to run threads. Both share the core’s hardware, like two workers at one bench. [Scheduling](#os-internals/scheduling) shows how the system assigns work to them.
````

New:

````text
Inside are several **cores**, and each follows its own stream of instructions. They need not be alike: the M1 has four fast cores and four economical ones. Some processors show each core to the system twice, so that it can follow two streams at once. This is **simultaneous multithreading**, which Intel calls Hyper-Threading, and each of the two is a **thread**. They share the parts of one core, so two threads are not two cores. Two workers at one bench get in each other’s way. [Scheduling](#os-internals/scheduling) shows how the system shares out the work.
````

### 6. `modules`: what a channel is

This section is the home of the memory channel, and the text no longer said what a channel is. The steps of the sum, which the reader asked for, stay.

Old:

````text
DDR stands for double data rate, two transfers per clock cycle. DDR5-4800 already counts both, at 4,800 million transfers per second (MT/s). A desktop memory **channel** in this example moves 64 bits, or 8 bytes, per transfer. That gives 4,800 × 8 = 38,400 MB/s, or 38.4 GB/s. Two independent channels can work at the same time, for a combined peak of 76.8 GB/s.
````

New:

````text
DDR stands for double data rate, two transfers in every clock cycle. The number on the label counts both: DDR5-4800 makes 4,800 million transfers a second (MT/s). The processor reaches memory over one or more **channels**, separate paths that work at the same time. A channel is 64 bits wide, so each transfer carries 8 bytes. For DDR5-4800 the peak is 4,800 × 8 = 38,400 MB/s, or 38.4 GB/s, on one channel and 76.8 GB/s on two.
````

### 7. `modules`: two modules on one channel add no speed

The main conclusion of the section was lost, and so were the comparison from the brief and the note that the slot names are invented. The summary, the first checkpoint question and the project rest on the conclusion.

Old:

````text
The slots on one channel take turns using its path. Check the board’s manual to see which slots share a channel. A desktop DDR5 module also divides its 64 data bits into two 32-bit paths within the module. The calculation above counts the full 64 bits together, as one board channel.
````

New:

````text
Two modules on two channels double the peak. Two on the same channel take turns on one path, so they add room but no speed. It is like checkout lanes: a second lane helps only if the queue is split. The slot names here are invented, so on a real board the manual says which slots share a channel. A DDR5 module also splits its 64 bits into two halves of 32. The sum above counts both halves together, so they are not two channels of the board.
````

### 8. `modules`: ECC

The advice to replace a module that keeps needing corrections was lost. The question of `hw-ecc` asks for exactly this. “Those wires” had not been mentioned, and “memory controller” is a new word without an explanation. The two places of repair, which the reader asked about, stay apart.

Old:

````text
**ECC** (error-correcting code) memory sends extra check bits along with the data, classically 8 for every 64. The processor’s memory controller can use them to repair one wrong bit or report two and can log corrections. The idea is in [Codes](#codes/repair). **On-die ECC** works inside a DDR5 chip before the data reach those wires. An error introduced on the wires is outside its reach.
````

New:

````text
**ECC** (error-correcting code) memory keeps extra check bits beside the data, classically 8 for every 64, and sends them along. With them the processor repairs one wrong bit and reports two. The idea is in [Codes](#codes/repair). The system can log each correction, and a module that keeps needing them gets replaced. DDR5 chips also repair errors inside themselves, which is called **on-die ECC**. They cannot catch an error that happens later, on the wires to the processor.
````

### 9. `disk`: sectors of 4,096 bytes

The brief and its source say that modern disks use the larger sectors. “Some disks” makes the rule an exception.

Old:

````text
Some disks use 4,096-byte sectors on the platter and report 512-byte units to the computer for compatibility.
````

New:

````text
Modern disks use sectors of 4,096 bytes on the platter. Many of them still report the older units of 512 bytes to the computer, so that older systems can work with them.
````

### 10. `drives`: M.2 is a shape, and a stick that fits need not work

The central statement of the section was lost. A goal, the summary, “Common mistakes”, `hw-link` and the checkpoint question about M.2 rest on it. The comparison is a correction of the build review (language, point 2) and must not be undone. The new rule about both sides stays, in plainer words.

Old:

````text
An M.2 drive and slot must speak the same link. For a PCIe drive, the usable generation and lane count are limited by both sides.
````

New:

````text
The trap is M.2. It is a shape, and it can carry SATA or PCIe. A stick can fit and still not work, just as a network socket in the wall can look right and be connected to nothing. Drive and slot must speak the same link. With PCIe, the lower generation and the smaller number of lanes of the two count.
````

### 11. `graphics`: when the card is worth it

The build review put the last sentences into plain words (language, point 1), and they were lost: the small job, the comparison, and that the graphics of Apple silicon are integrated. “The saving is more likely to cover that copy” is harder to read. The two times to add, which the reader asked for, stay. Unified memory has its home in `computers`, so it is not in bold here.

Old:

````text
A faster graphics card can save time on arithmetic. To compare it with integrated graphics, add the time to copy the data across PCIe to the card’s calculation time. The saving is more likely to cover that copy when each byte needs a lot of work. Apple silicon calls its shared pool for CPU and graphics **unified memory**.
````

New:

````text
The card is faster at arithmetic, but the data must cross the slot to reach it. So add two times for the card, the copying and the arithmetic, and compare the sum with integrated graphics. The trip is worth it if there is a lot of work to do on each byte. For a small job it is not. Integrated graphics is like a colleague beside you, and the card is like a specialist on the other side of town. The graphics of Apple silicon are integrated, with unified memory: one pool that all parts of the chip use.
````

### 12. `adapter`: how many frames, and why it matters

The paragraph began with an instruction and no longer said what it is for: the amount of work is the reason for offload. “12 byte times” is harder than “a gap as long as 12”, the wording of the build review (point 6). The division, which the reader missed, stays.

Old:

````text
On a 1 Gb/s Ethernet link, divide a billion bits per second by the bits used for each frame. Count the frame, the 8 bytes that announce it (the preamble) and a gap lasting 12 byte times, as in appendix B of [RFC 2544](https://www.rfc-editor.org/rfc/rfc2544). That gives 81,274 largest frames or 1,488,095 smallest frames per second.
````

New:

````text
A busy link is real work. A full link of 1 Gb/s carries 81,274 frames of the largest size every second, or 1,488,095 of the smallest. The sum divides a billion bits by the bits of one frame. It adds 20 bytes to each frame, 8 that announce it (the preamble) and a gap as long as 12, as [RFC 2544](https://www.rfc-editor.org/rfc/rfc2544) does in its appendix B.
````

### 13. `adapter`: offload

“So” joins the offload to the many frames. The jobs repeat for every frame: with TSO the system hands over one large packet.

Old:

````text
The card can take over work that repeats for every packet. This is **offload**.
````

New:

````text
So the card takes over jobs that repeat for every frame. This is **offload**.
````

### 14. `adapter`: why TSO needs checksum offload, and the mail room

The comparison, which the brief asks for, was lost. The reason why TSO needs checksum offload had moved behind the drawing and was said only about the lab (next point). It is true of real cards.

Old:

````text
the card divides it, adding a TCP header and checksum for every piece. Here an Ethernet frame has room for 1,500 bytes. The basic IPv4 and TCP headers take 20 bytes each, leaving 1,460 for data. So the 64,240-byte send below takes 44 frames.
````

New:

````text
the card cuts it into frames, each with a TCP header and a checksum of its own. That is why TSO needs checksum offload. An Ethernet frame here has room for 1,500 bytes. The basic IPv4 and TCP headers take 20 bytes each, which leaves 1,460 for data. So the 64,240-byte send below takes 44 frames. It is like handing a mail room one pile instead of stuffing 44 envelopes yourself.
````

### 15. `adapter`: the capture

The reason was lost: the kernel makes the capture, before the card acts. The drawing names the kernel, and nothing in the text explained it any more. That such a packet looks impossible is the point of a goal and of `hw-ex-capture`. The single size of 64,240 bytes, which the reader asked for, stays.

Old:

````text
A **capture** is a recording of network traffic. On the sender it can see the system’s 64,240-byte block with an unfinished checksum before the card divides it. A capture from the cable sees the 44 finished frames. The receiver can also join packets before they reach its capture point. In the lab, TSO needs checksum offload because the card must give each new piece its own checksum.
````

New:

````text
This explains a strange sight. A **capture** is a recording of network traffic. On the sending computer it is made by the kernel, the core of the system, before the card acts. So it can show one impossible packet of 64,240 bytes with an unfinished checksum, while the cable carried 44 ordinary frames. A receiving computer can join frames into a large packet in the same way, before its capture sees them.
````

### 16. `usb`: the shape promises nothing

Two conclusions of the brief were lost, and an instruction took their place. The checkpoint asks what a USB-C plug promises, and the message of `hw-usb` says that a matching number is not enough. The shared mode stays.

Old:

````text
Find the fastest mode supported by the port, cable and device together. Read the mode as well as its rate. Apple lists its [Thunderbolt 4 Pro cable](https://support.apple.com/en-us/118204) at 40 Gb/s for USB4 and 10 Gb/s for USB 3.2. Some USB-C cables only support USB 2.0.
````

New:

````text
A connection runs at the fastest mode that the port, the cable and the device all support. A matching number is not enough. Apple lists its [Thunderbolt 4 Pro cable](https://support.apple.com/en-us/118204) at 40 Gb/s for USB4, but at 10 for USB 3.2. The shape of USB-C promises no speed at all: some such cables carry only USB 2.0.
````

### 17. `usb`: one driver for a whole class

What a class is good for was lost. `plug`, `hw-ex-driver` and the glossary build on it. The definition now agrees with the glossary. It stands at the first use, as the reader asked.

Old:

````text
A **driver** is software that operates a device. A [USB sound device](#sound/pc-audio) that follows the rules for class 01 can use the system’s audio driver.
````

New:

````text
A **driver** is the program that knows how to work a device, and one driver can serve every device of a class. So a [USB sound device](#sound/pc-audio) works without its maker’s software if it declares class 01 and keeps to its rules.
````

### 18. `plug`: what a device without a driver looks like

The usual cause and the comparison from the brief were lost. A goal of the chapter is to say at which step a new device stopped.

Old:

````text
If the device is listed with its numbers, detection and identification worked. Check whether a driver matched, then whether it started.
````

New:

````text
Think of a visitor who is noticed, asked for a badge, matched to a host and taken in. If a device is listed with its numbers but does nothing, detection and identification worked. Usually it has no driver. If it has one, check whether the driver started.
````

### 19. `hw-check`: the last question gives its answer away

The new question names the step, so nothing is left to find out, and it is hard to read. The old one is in the brief and was right: it asks what is probable. Only the message changes, by “most likely”.

Old:

````text
Q('A device is listed with its numbers. If the next step, match, fails, what could the system not find?', [('Power', False), ('A driver', True), ('A plug', False)], 'Detection and identification worked. The system could not match a driver.')),
````

New:

````text
Q('A device is listed with its numbers but does nothing. What does it probably lack?', [('Power', False), ('A driver', True), ('A plug', False)], 'It was detected and has answered. The step that failed is most likely the match.')),
````

### 20. `hw-ex-cable`: a question with one answer again

The task began with an instruction, as if the reader had to do it. The brief asks what differs. The fixed port, disk and file, which the reader missed, stay.

Old:

````text
'Keep the same USB port, external drive and file. The copy runs at 40 MB/s with one USB-C cable and 400 MB/s with another that looks exactly like it. Which link speeds could explain this, and how could you check the cables’ ratings?',
````

New:

````text
'An external disk copies a file at 40 MB/s with one USB-C cable. With another that looks exactly like it, the same disk copies the same file at the same port at 400 MB/s. What differs, and how can you tell the cables apart without a measuring instrument?',
````

### 21. `hw-ex-cable`: the solution

With the same port, disk and file, the copy at 400 MB/s shows that neither the disk nor the port was slow. So “a slow copy on a faster link” does not fit the task. The conclusion, and the test that needs no instrument, were lost.

Old:

````text
'40 MB/s fits within USB 2.0’s ceiling of 60 MB/s. It could also be a slow copy on a faster link.\n400 MB/s is 3,200 Mb/s, so the other cable had to support at least USB 5Gbps.\nCheck the marking on the plug or packaging, or the maker’s specification.',
````

New:

````text
'Only the cable changed, so the slow cable is the limit.\n40 MB/s is 320 Mb/s: that cable most likely carries only USB 2.0, at most 60 MB/s.\n400 MB/s is 3,200 Mb/s, so the other one carries at least USB 5Gbps.\nTell them apart by the marking on the plug or packaging, by the maker’s\nspecification, or by copying the same file with both.',
````

### 22. Project: gigabytes of memory

The new instruction gives a wrong figure. A Mac sold with 16 GB has 17,179,869,184 bytes, and divided by a billion that is 17.2. The brief also says that no fault is expected on the reader’s own machine, and that was lost.

Old:

````text
For example, for `memory_gb`, divide the byte count from `sysctl` by one billion. Record the value and the command it came from. Leave `null` where macOS does not show a value. Omit serial numbers, addresses and volume identifiers.
````

New:

````text
For `memory_gb`, divide the bytes that `sysctl` prints by 1,073,741,824, which is 1,024 × 1,024 × 1,024: memory is sold in this larger gigabyte. Write the value and, beside it, the command that showed it. Leave `null` where macOS does not show a value: an honest gap is better than a guess. No fault is expected here. Leave out serial numbers, addresses and volume identifiers.
````

### 23. `real`: two lines with “options”

The warning about the second line came from the review of the brief (finding 20), and the reader of the command will see that line. `adapter` says that `options` shows what is switched on, and `ifconfig -m` what the card can do; “lists card features” mixes the two.

Old:

````text
The line starting `options=` lists card features. Here `ioreg` gives USB device names, so leave the speed as `null` in the project.
````

New:

````text
The line that begins with `options=` shows the offloads that are switched on. `grep options` also finds a line that begins with `nd6 options`, which belongs to the network address and not to the card. `ioreg` gives the names of USB devices here, not their speed, so a USB speed stays `null` in the project.
````

## Smaller points

### 24. `disk`: the third of the three times

The sum adds “the brief transfer”, which had not been mentioned.

Old:

````text
Then it waits for the sector to come round (**rotational latency**). At 7,200
````

New:

````text
Then it waits for the sector to come round (**rotational latency**). Only then does it transfer anything. At 7,200
````

### 25. `disk`: a new disk waits just as long

The reason and the contrast were lost.

Old:

````text
A server disk of 2025 can transfer up to 285 MB a second and has the same average wait for a sector to come round.
````

New:

````text
A server disk of 2025 transfers up to 285 MB a second, but it turns at the same speed and waits just as long.
````

### 26. `drives`: the sum for SATA

Shorter, with the same steps, and “at most” is back.

Old:

````text
Of its 6 Gb/s signalling rate, 8 bits out of every 10 carry data. That gives 4.8 Gb/s, or 600 MB/s after dividing by 8 and changing giga to mega.
````

New:

````text
It signals at 6 Gb/s, but only 8 of every 10 bits are data. That leaves 4.8 Gb/s. Divided by 8 bits, it is at most 600 MB a second.
````

### 27. `adapter`: “in this Ethernet example”

No example has begun yet, and Ethernet had not been introduced in this chapter.

Old:

````text
In this Ethernet example, a **frame** wraps a packet in local address labels and a check for damage. Standard frames are 64 to 1,518 bytes long.
````

New:

````text
On Ethernet, the usual network over a cable, a **frame** is one packet with address labels and a check for damage around it. It is 64 to 1,518 bytes long.
````

### 28. `usb-power`: who decides

“Advertises the combinations” does not say of what. That the two ends agree on the power is in the brief.

Old:

````text
With **USB Power Delivery**, the charger advertises the combinations it supports and the device requests one.
````

New:

````text
With **USB Power Delivery**, the two ends agree on more: the charger says which volts and amps it can offer, and the device asks for one of these offers.
````

### 29. `plug`: the numbers

The drawing, the next step and `hw-ex-driver` say “vendor” and “product”.

Old:

````text
The system asks a USB or PCIe device for the numbers that name its maker, model and class.
````

New:

````text
The system asks, and the device answers with numbers. A USB or PCIe device gives a vendor number, a product number and a class.
````

### 30. `hw-ex-driver`: what the list holds

“A class or a vendor and product” can be read in two ways, and the word “list” was lost. The rest of the new text is right.

Old:

````text
In `drivers`, each entry names a class or a vendor and product, as in `[{"name": "any-keyboard", "class": 3}, {"name": "maker", "vendor": 1, "product": 2}]`.
````

New:

````text
`drivers` is a list such as `[{"name": "any-keyboard", "class": 3}, {"name": "maker", "vendor": 1, "product": 2}]`: a driver names either a class, or a vendor and a product.
````

### 31. Project: the rate of one lane

The formula in brackets is harder than the sentence. The program needs exactly 984.6, not “about”.

Old:

````text
For the drive, one generation 3 lane carries about 984.6 MB/s (8 billion transfers per second × 128/130 data bits per transfer ÷ 8 bits per byte).
````

New:

````text
For the drive, one lane carries 984.6 MB/s in generation 3: 8 billion transfers a second, one bit each, and 128 of every 130 bits are data.
````

## The reader's findings, one by one

The numbers are those of `fresh-hardware-codex.md`. “Loss” means that the finding is answered, but something the brief or the build review asks for went with it.

| Finding | Result |
| --- | --- |
| 1 `opening` | Answered, with a loss (point 1) |
| 2 `board`, PCIe | Answered. The new drawing is more correct: SATA and USB no longer hang on a PCIe line. Its edge is crooked, and the comparison was lost (points 2 and 3) |
| 3 `package`, Mac | Answered, with a loss (point 4) |
| 4 `package`, threads | Answered, with a loss (point 5) |
| 5, 6 `modules`, channels | Answered, with a loss (points 6 and 7) |
| 7 `modules`, ECC | Answered, with a loss (point 8). The small drawing of the ECC word is gone. That is accepted: the text gives the numbers, and `hw-ecc` shows the check bits |
| 8 `disk`, times | Answered well; smaller points 24 and 25 |
| 9 `disk`, sectors | Answered, but “some disks” is weaker than the source (point 9) |
| 10, 11 `drives`, SATA and NVMe | Answered; smaller point 26 |
| 12 `drives`, M.2 | Answered, but the main statement and a correction of the build review were lost (point 10) |
| 13 `graphics` | Answered, but a correction of the build review was lost (point 11) |
| 14 `adapter`, frames | Answered, with a loss (point 12); smaller point 27 |
| 15, 16 `adapter`, offload and capture | Answered, with a loss (points 13 to 15) |
| 17 `usb`, modes | Answered, with a loss (point 16) |
| 18 `usb`, classes | Answered, with a loss (point 17) |
| 19 `usb-power` | Answered; smaller point 28 |
| 20 `plug`, `hw-check` | The text is answered with a loss (point 18). The changed question was not needed and gives its answer away (point 19). Smaller point 29 |
| 21 `specs` | Answered well |
| 22 `hw-ex-driver` | Answered: one match of each kind is a useful promise, and all checks keep it. Smaller point 30 |
| 23 `hw-ex-cable` | The fixed port, disk and file are right. The solution does not follow from them (points 20 and 21) |
| 24 Project, channels and copy | Answered well; smaller point 31 |
| 25 Project, slot | Answered well |
| 26 Project, inventory | The unit is wrong (point 22). One note about the Mac commands, beside them, is enough |
| 27 `real` | The hint about `en0` is good. The warning about the second line was lost (point 23) |
| 28, 29, 30 | Left alone. The reasons are good |

The first sentence of the project, that a computer is as fast as the narrowest place on the path, is gone. That is accepted, because `opening`, “Common mistakes” and the summary say it.

## What was checked

- **Data of the chapter, before and after.** All IDs, the ten widgets, the 20 terms, the three programs and their output, and the program of the project are the same. There are no warning boxes. Changed are: the drawings in `board`, `modules` and `adapter`; the texts of `hw-ex-driver`, `hw-ex-cable` and `hw-ex-inventory`; one checkpoint question; and one cell in the table of answers. The checks of the exercises are the same.
- **The build review.** Its corrections to the checks, the labs, the test, the project and the sources all stand. Undone were the plain sentences for `graphics` and `drives` (language, points 1 and 2), and in part the wording about the preamble (point 6). The patch puts them back.
- **Numbers, worked out again.** 4,800 × 8 = 38,400 MB/s and twice that is 76.8 GB/s; 60,000 / 7,200 = 8.33 ms; 10⁹ / 4,096 = 244,141 reads, which take 51.7 minutes; 6 Gb/s × 8 / 10 / 8 = 600 MB/s; 81,274 and 1,488,095 frames; 64,240 / 1,460 = 44; 48 V × 5 A = 240 W; 8 × 10⁹ × 128 / 130 / 8 = 984.6 MB/s; 800 / 0.48 = 1,667 s. Only the gigabytes of the Mac are wrong: 17,179,869,184 bytes are 16 GB as memory is sold, and 17.2 by the new instruction.
- **Homes.** The definition of a driver now agrees with the glossary. Unified memory has its home in `computers`, so point 11 takes away the bold type. Frames, Ethernet and TCP get one or two sentences each.
- **Language.** British spelling, and no first person. Several instructions had replaced statements (“Find the fastest mode”, “Divide a billion bits”, “Keep the same USB port”). The patch turns the unclear ones back.
- **Text and `test/hardware.py`** agree, before and after the patch.
- **Study time.** By the formula 134.26 minutes before, 133.59 with the commit and 135.50 with the patch. The stated 135 stays. It becomes 140 at 137.5.

## Tests

All were run on Linux after a build, first with the merge alone and then with the patch, with at most two browser suites at once.

| Test | Merge alone | With the patch |
| --- | --- | --- |
| `test/blocks.py hardware` | passed: 3 programs, 2 exercises | passed |
| `test/hardware.py` | passed | passed |
| `test/links.py` | passed | passed |
| `test/sources.py` | passed | passed |
| `test/uipolish.py` | passed | passed |
| `test/navviz.py` | passed | passed |
| `test/artviz.py` | passed | passed |
| `test/restructure.py` | passed | passed |
| `tools/lint_ascii.py` | 1 of 186 drawings reported (point 3) | none reported |
| `tools/ui_style.py --check` | passed | passed |
| `tools/study_times.py --check` | passed | passed |
| `tools/consistency.py` | passed | passed |

## Not run

- The Mac commands. No Mac was at hand.
- `test/a11y.py`, `npm test` and the Mac and iOS app.
- The web sources were not opened again. The commit changed no address, and the new statements rest on the brief, its review and sums.
- The patch holds only the chapter. The lead has to build `dist/` after applying it. The study-time figure and rows 1 to 27 in `fresh-hardware-codex.md` describe the commit before the patch.
