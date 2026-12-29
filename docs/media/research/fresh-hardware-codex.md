# Hardware fresh-reader fixes

I read Hardware at `a400b52`, immediately after Inside the Machine in the contents. I treated the earlier chapters, including Codes and Video, as available. I read each exercise and project step after the lesson that introduces it.

| # | Section and words | Decision | Change or reason |
| --- | --- | --- | --- |
| 1 | `opening` · “None of that can be bought” | Fixed | Connected the earlier model to parts with sockets and labels, then introduced the idea of a speed ceiling. |
| 2 | `board` · “point-to-point” and a PCIe line branching to SATA and USB | Fixed | Said that a card gets its own link. The drawing labels the PCIe card slot and shows the other connectors separately. |
| 3 | `package` · “The chip and its memory are part of the machine you bought” | Fixed | Kept the processor socket example here and the Apple silicon memory decision with the memory modules. |
| 4 | `package` · “Each runs its own program” and “show each core … twice” | Fixed | Explained instruction streams and the two places to run threads that share one core. Scheduling stays a link for later. |
| 5 | `modules` · “the number of transfers times 8” | Fixed | Defined MT/s, showed the MB/s step and gave the total for two channels. |
| 6 | `modules` · “two halves of 32” | Fixed | Explained why slots on one channel take turns and why the bandwidth sum counts both halves of a DDR5 module together. |
| 7 | `modules` · “ECC word” ahead of the explanation and “the system can log” | Fixed | Moved the explanation of check bits to the ECC paragraph. Named the memory controller and placed the chip’s own protection before data reach the wires. |
| 8 | `disk` · “4.17 ms” and “52 minutes in random pieces” | Fixed | Showed the time per turn, why the average is half a turn, and how many separate reads make up the gigabyte. |
| 9 | `disk` · “showing the computer the older 512” | Fixed | Named the 512-byte units the computer sees and the 4,096-byte sectors on the platter. |
| 10 | `drives` · “6 Gb/s … at most 600 MB a second” | Fixed | Showed the rate after the line code and the conversion to bytes per second. |
| 11 | `drives` · “It has many queues of commands, where SATA has one queue of 32” | Fixed | Explained what NVMe defines and that 32 is the number of commands the SATA queue can hold. |
| 12 | `drives` · “it can carry SATA or PCIe” | Fixed | Said what must agree on both sides and how to multiply the lane count by the per-lane rate. |
| 13 | `graphics` · “The trip is worth it” | Fixed | Identified the two times to add before comparing the card with integrated graphics. |
| 14 | `adapter` · “one packet with its address label” and “81,274 frames” | Fixed | Scoped the sizes to Ethernet and explained which frame bytes, preamble and gap count towards the rate. |
| 15 | `adapter` · “64,240-byte send” and “64,000 bytes” | Fixed | Used one size throughout and explained what leaves 1,460 bytes of data per frame. |
| 16 | `adapter` · “an unfinished checksum” | Fixed | Connected the two capture points to the lab settings and explained why the model pairs segmentation with checksum offload. |
| 17 | `usb` · “A matching number is not enough” | Fixed | Asked the reader to find a shared mode as well as its rate, using the existing cable example. |
| 18 | `usb` · “01 audio” and the first use of “driver” | Fixed | Marked the class codes as hexadecimal and defined driver beside its first use. |
| 19 | `usb-power` · “Power is agreed” and “up to 240 watts” | Fixed | Named who offers and who requests, then tied the highest fixed voltage to the wattage. |
| 20 | `plug`, `hw-check` · “listed with its numbers but does nothing” | Fixed | Used the device’s numbers as evidence that identification worked. The question now states which step failed. |
| 21 | `specs` · “2 × 16 GB DDR4-3200, 4 slots” | Fixed | Worked out capacity from the label and explained which slot information is needed to count active channels. |
| 22 | `hw-ex-driver` · “The order of the list must not matter” | Fixed | Specified that there is at most one matching driver of each kind, so the task has no unresolved ties. |
| 23 | `hw-ex-cable` · “The slow cable carries only USB 2.0” | Fixed | Held the port, drive and file fixed. Used each observed rate as a lower bound on link capability, with the maker’s rating as a separate check. |
| 24 | `hw-project` · “one letter for each module” and “use the lowest of the two rates” | Fixed | Distinguished channels in use from channels available. Named the two rates and showed which units to use for the copy. |
| 25 | `hw-project` · “only another board, with a faster slot” | Fixed | Named the compatibility requirement for the replacement slot. |
| 26 | `hw-ex-inventory`, `hw-project`, `real` · repeated Mac run notes and the empty inventory form | Fixed | Kept the run note alongside the commands. Made the bytes-to-GB conversion explicit and added volume identifiers to the project’s list of things to omit. |
| 27 | `real` · “`ifconfig en0`” and the two options lines | Fixed | Explained how to substitute an interface name, which options line describes the card, and why the USB speed field stays empty. |
| 28 | `package`, `modules` · PGA, LGA, BGA and DIMM | Skipped | The adjoining drawing and sentences already identify the contact types and the memory module. Expanded names would add vocabulary without helping the reader choose a socket or slot. |
| 29 | `mistakes`, `practice` · returns to link fit, thread count and ECC | Skipped | The mistakes list and questions use those concepts for recall after the explanation. |
| 30 | `disk`, `plug` · coil motor and enumeration links | Skipped | The local lesson already explains what moves the arm and what the device reports. Each link leads to detail the reader can look up later. |

## Study time

The chapter’s calculated time fell from 134.260 to 133.592 minutes, about 40 seconds. The rounded time is 135 minutes in both versions. The project is still stated at 60 minutes.

Compared the generated chapter data with the base. All 41 ID values matched, along with all widget blocks. The base and the edited chapter contain no warning boxes.

## Verification

- Built the book with `tools/chapters.py` and `tools/build.py`. The repository-wide `tools/study_times.py --check` passed.
- `test/hardware.py` passed, including the nine labs at desktop and phone widths, both project downloads, and the sample inventory program.
- `test/blocks.py hardware` passed for three runnable examples and two Python exercises.
- `test/links.py` passed, including 6,085 old addresses and 374 browser redirects.
- **NOT RUN** on macOS. The inventory commands in `real` require a Mac. The browser-based project runs on this Linux build.
