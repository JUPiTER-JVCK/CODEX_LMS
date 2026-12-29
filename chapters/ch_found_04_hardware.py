from lib import *
import base64, hashlib
from pathlib import Path

LABS = Path(__file__).resolve().parents[1] / 'labs/hardware'


def shipped(name):
    data = (LABS / name).read_bytes()
    return {'name': name, 'sha': hashlib.sha256(data).hexdigest(), 'b64': base64.b64encode(data).decode()}


INVENTORY = '''
import json

LANE = {3: 984.6, 4: 1969.2, 5: 3938.5}      # MB/s for one PCIe lane, by generation

def shown(value):
    return "not shown" if value is None else value

with open("practice-pc.json") as f:
    pc = json.load(f)

m = pc["memory"]
one = m["mt_s"] * 8 / 1000                       # GB/s for one channel
used = len(set(m["module_channels"]))
print(f"memory: {one * used:.1f} of {one * m['board_channels']:.1f} GB/s")

d = pc["drive"]
slot = LANE[d["slot_pcie_gen"]] * d["slot_lanes"]
print(f"drive: {min(slot, d['rated_mb_s']):.0f} of {d['rated_mb_s']} MB/s")

x = pc["external_drive"]
bits = x["job_gb"] * 8                           # gigabits
here = bits / min(x["rated_gbit_s"], x["port_gbit_s"])
there = bits / min(x["rated_gbit_s"], x["other_port_gbit_s"])
print(f"external drive: {x['job_gb']} GB in {here:.0f} s here, "
      f"{there:.0f} s at {x['other_port_gbit_s']} Gb/s")

print("graphics memory:", shown(pc["graphics_memory_gb"]))
'''

blocks = [
    H2('From drawing to parts', 'opening'),
    P('The last chapter explained how a computer works, from gates and the instruction cycle to caches and flash storage. Here you meet those parts as things with shapes, sockets and labels. The slowest part on a path sets an upper limit on its speed.'),
    P('A desktop PC is built from parts that can be replaced. In a Mac with Apple silicon, Apple’s own chips since the [M1 of 2020](https://www.apple.com/newsroom/2020/11/apple-unleashes-m1/), the processor, the graphics and the memory arrive as one piece. You need not open either: labels, sums and what the system reports are enough for this chapter. Until now you had the recipe. This is the kitchen.'),
    ASCII('''
    ⟪d:idea in the last chapter        part in this one⟫
    processor cycle          ─→     ⟪m:processor chip⟫
    memory rows              ─→     ⟪m:memory modules⟫, or memory in the chip package
    flash model              ─→     ⟪m:solid-state drive⟫
    devices on a bus         ─→     ⟪m:slots, ports and cards⟫
    '''),
    P('Watch one letter on every label. A small b is a bit, a capital B is a byte, and a byte has 8 bits. Links are mostly sold in gigabits a second (Gb/s), memory and drives in gigabytes or megabytes a second (GB/s, MB/s). Here giga is a billion and mega a million. The highest speed that a part can reach is called its **ceiling** in this chapter: like the ceiling of a room, nothing gets above it.'),

    H2('The board everything plugs into', 'board'),
    P('The **motherboard**, also called main board or logic board, joins the parts. On a desktop PC it has a socket for the processor, slots for memory, connectors for drives, long slots for cards, and ports at the back. A card in a long slot gets its own fast **PCI Express** (PCIe) link to the rest of the computer. A laptop’s board has fewer parts that come off.'),
    ASCII('''
     ⟪y:[ power ]⟫──▶┌──────────────────────────────────┐
                 │  ⟪m:[processor socket]⟫  [mem][mem]  │
                 │        │              slots      │
                 │        ⟪c:└──⟫ [PCIe card slot]      │
                 │  [M.2]      [SATA] [SATA]         │
                 │  [network]  [USB ports]          │
                 │  ⟪d:[firmware chip]⟫                 │
                 └──────────────────────────────────┘
    '''),
    P('The drawing is simplified: M.2 and SATA are explained below. Around the board are two helpers. The **power supply** turns mains power into the low voltages that the parts need, and a laptop can also run from its battery. The cooling is a metal **heat sink**, which carries the heat away from the chip, and usually a fan. A small memory chip on the board holds the **firmware**, the program that starts the machine. [Physical and Local Access](#hack-physical/boot) takes up its security.'),

    H2('The processor as a part', 'package'),
    P('What you hold is a **chip package**: the silicon in a carrier with contacts underneath. (Installed software comes in “packages” too. That is another word that happens to look the same.) [Intel’s glossary](https://www.intel.com/pressroom/kits/45nm/leadfree/lf_glossary.pdf) describes three ways to attach it. A **PGA** has pins on the package. An **LGA** has flat pads, and the pins sit in the socket. A **BGA** has balls of solder and is fixed to the board, with no socket.'),
    ASCII('''
     ⟪d:top⟫      [ heat sink ]
              [ lid / silicon ]
     ⟪d:package⟫  [ ⟪m:core core core core⟫ | ⟪c:cache⟫ | ⟪y:graphics⟫ ]
     ⟪d:contacts⟫  . . . . . . . .     LGA: pads · PGA: pins · BGA: solder
     ⟪d:board⟫    ═══════ socket (or none) ═══════
    '''),
    P('A **CPU socket** accepts only its own family. Intel’s Core Ultra 200S desktop processors of 2024 need a motherboard with the LGA1851 socket.'),
    P('Inside are several **cores**, each able to follow its own stream of instructions. The M1 has four fast cores and four economical ones. With **simultaneous multithreading**, also called Hyper-Threading by Intel, one core can keep track of two streams of instructions at once. The system sees two places to run threads. Both share the core’s hardware, like two workers at one bench. [Scheduling](#os-internals/scheduling) shows how the system assigns work to them.'),
    P('Speed is also limited by heat. When a processor reaches its temperature limit, it lowers its own clock and voltage. So a thin computer can do well in a short test and slow down in long work.'),

    H2('Memory on the board', 'modules'),
    P('On a desktop PC memory is bought as **memory modules**: small boards full of chips, usually called **DIMMs**. A laptop that has slots usually takes the shorter **SO-DIMM**. The generation is cut into the shape. DDR4 was in production by 2013, and DDR5 has been on sale since 2021. A notch in the edge stops a module from going into the wrong slot.'),
    P('DDR stands for double data rate, two transfers per clock cycle. DDR5-4800 already counts both, at 4,800 million transfers per second (MT/s). A desktop memory **channel** in this example moves 64 bits, or 8 bytes, per transfer. That gives 4,800 × 8 = 38,400 MB/s, or 38.4 GB/s. Two independent channels can work at the same time, for a combined peak of 76.8 GB/s.'),
    ASCII('''
     processor ⟪m:══ channel A ══⟫ [slot A1] [slot A2]
               ⟪c:══ channel B ══⟫ [slot B1] [slot B2]

     A1 + B1 : two channels      A1 + A2 : one channel, more room
    '''),
    P('The slots on one channel take turns using its path. Check the board’s manual to see which slots share a channel. A desktop DDR5 module also divides its 64 data bits into two 32-bit paths within the module. The calculation above counts the full 64 bits together, as one board channel.'),
    RUN('''
    def peak_gb_s(mt_s, channels):
        return mt_s * 8 * channels / 1000

    for mt in (3200, 4800, 6400):
        print(f"{mt}: one channel {peak_gb_s(mt, 1):5.1f} GB/s, two {peak_gb_s(mt, 2):5.1f} GB/s")
    ''', out='3200: one channel  25.6 GB/s, two  51.2 GB/s\n4800: one channel  38.4 GB/s, two  76.8 GB/s\n6400: one channel  51.2 GB/s, two 102.4 GB/s'),
    WIDGET('hwchannels', id='hw-channels', title='Two modules, one or two paths', about='Put the second module beside the first or on the other channel. Watch which paths carry data, and what happens to capacity and peak.'),
    P('Bits in memory sometimes flip. **ECC** (error-correcting code) memory sends extra check bits along with the data, classically 8 for every 64. The processor’s memory controller can use them to repair one wrong bit or report two and can log corrections. The idea is in [Codes](#codes/repair). **On-die ECC** works inside a DDR5 chip before the data reach those wires. An error introduced on the wires is outside its reach.'),
    WIDGET('hwecc', id='hw-ecc', title='A bit flips. Who notices?', about='Let one or two bits flip, inside a memory chip or on the wires. Then change the kind of memory and see what is repaired, what is reported and what the program gets.'),
    P('In a Mac with Apple silicon the memory sits in the chip package, so you choose the amount when you buy. Apple says that the memory of a Mac mini with an M-series chip [cannot be upgraded](https://support.apple.com/en-us/102328).'),

    H2('Hard disks', 'disk'),
    P('A **hard disk** keeps bits as magnetism on spinning discs, the **platters**. A **head** for each surface rides on an arm, and a [coil motor](#circuits/motion) swings the arm. The surface is divided into rings called **tracks**, and the tracks into **sectors**. It works like a record player: move the arm, then wait for the groove to come round.'),
    ASCII('''
             spindle
          ___   │   ___
        /    \\__│__/    \\     platter: rings are ⟪m:tracks⟫
       |   ((((  o  ))))  |   slices of a ring are ⟪m:sectors⟫
        \\_______________/
              ▲
       head ──┘───── arm ───── pivot and coil motor

     ⟪w:time = seek + half a turn + transfer⟫
    '''),
    P('To read a sector the arm first moves to the track (**seek time**). Then it waits for the sector to come round (**rotational latency**). At 7,200 turns a minute, 60,000 ms divided by 7,200 gives 8.33 ms per turn. If the sector can start anywhere around the track, the average wait is half a turn, or 4.17 ms. The [manual of a desktop disk of 2009](https://www.seagate.com/staticfiles/support/disc/manuals/desktop/Barracuda%207200.12/100529369f.pdf) gives a typical average seek under 8.5 ms. Add those two waits and the brief transfer to get about 12.7 ms per small random read, or around 79 a second.'),
    P('Read in order, the same drive gives up to 125 MB a second at its outer edge. One gigabyte then takes eight seconds at best. In random pieces of 4 KiB (4,096 bytes), it takes about 244,000 separate reads, each paying for movement and waiting. That comes to 52 minutes. A server disk of 2025 can transfer up to 285 MB a second and has the same average wait for a sector to come round.'),
    RUN('''
    seek, wait = 8.5, 60000 / 7200 / 2                 # milliseconds
    rate, size = 125e6, 4096                           # bytes a second, bytes a request
    one = seek + wait + size / rate * 1000
    print(f"one random read {one:.2f} ms, {1000 / one:.0f} a second")
    print(f"1 GB at random: {1e9 / size * one / 60000:.0f} minutes")
    print(f"1 GB in order:  {1e9 / rate:.0f} seconds")
    ''', out='one random read 12.70 ms, 79 a second\n1 GB at random: 52 minutes\n1 GB in order:  8 seconds'),
    P('A solid-state drive has neither arm nor turn to wait for. Choose a hard disk for room more than for speed. Some disks use 4,096-byte sectors on the platter and report 512-byte units to the computer for compatibility.'),
    WIDGET('hwdisk', id='hw-disk', title='Seek, wait, transfer', about='Read the same amount in order and in random pieces. Then change the seek and the speed of the platter, and see which of the three times decides.'),

    H2('Solid-state drives and their links', 'drives'),
    P('[The SSD model](#machine/ssd) explained what flash does. The part you buy adds two separate choices: a **shape** and a **link**. The shapes are a 2.5-inch box with a cable, a small stick called **M.2**, and special forms for servers.'),
    P('**SATA** is the older link, made for disks. Of its 6 Gb/s signalling rate, 8 bits out of every 10 carry data. That gives 4.8 Gb/s, or 600 MB/s after dividing by 8 and changing giga to mega. **NVMe** defines the commands that a computer sends to a drive over PCIe. It can keep commands waiting in many queues. SATA has one queue for up to 32 commands.'),
    P('The speed of PCIe depends on its generation and on its number of **lanes**, paths side by side. One lane carries about 1 GB a second in generation 3 (2010), 2 in generation 4 (2017) and 4 in generation 5 (2019). Later generations exist. A drive commonly uses four lanes, written ×4. Multiply the rate per lane by the number of lanes the drive and slot can use together.'),
    ASCII('''
     2.5-inch box ──cable──▶ SATA port      ⟪y:≤ 600 MB/s⟫
     M.2 stick ──▶ M.2 slot wired for SATA  ⟪y:≤ 600 MB/s⟫
     M.2 stick ──▶ M.2 slot wired for PCIe  ⟪m:gen 3 ×4 ≈ 3.9 GB/s⟫
                                            ⟪m:gen 4 ×4 ≈ 7.9 GB/s⟫
    '''),
    P('An M.2 drive and slot must speak the same link. For a PCIe drive, the usable generation and lane count are limited by both sides.'),
    WIDGET('hwlink', id='hw-link', title='It fits. Does it work, and how fast?', about='Pair three drives with three places to put them. Where both speak the same link, change generation and lanes and find out which side is the limit.'),
    P('On a desktop PC a drive is added by plugging it in. In a Mac, treat the internal storage as chosen at purchase. Some desktop Macs (Mac mini 2024, Mac Studio, Mac Pro 2023) hold Apple’s own storage modules. Apple’s repair pages show how to replace them and then restore the machine from a second Mac. Apple calls its SSD modules [specific to the Mac model](https://support.apple.com/en-us/121989).'),

    H2('Graphics, inside or on a card', 'graphics'),
    P('[Many simple cores](#machine/gpu) can live in two places. **Integrated graphics** is built into the processor and uses the same memory. **Discrete graphics** is a card with a processor and a memory of its own. It sits in a PCIe slot and draws more power.'),
    ASCII('''
     integrated:  [ ⟪m:CPU cores⟫ | ⟪y:GPU cores⟫ ] ══ one memory
     discrete:    [ ⟪m:CPU⟫ ] ══ memory        [ ⟪y:GPU⟫ ] ══ its own memory
                     └────────── PCIe slot ──┘
    '''),
    P('A faster graphics card can save time on arithmetic. To compare it with integrated graphics, add the time to copy the data across PCIe to the card’s calculation time. The saving is more likely to cover that copy when each byte needs a lot of work. Apple silicon calls its shared pool for CPU and graphics **unified memory**. Apple supports external graphics cards [only with Intel Macs](https://support.apple.com/en-us/102363).'),
    WIDGET('hwgraphics', id='hw-graphics', title='Is the trip to the card worth it?', about='Give each byte more or less work and compare the two bars. Find a job that the card loses, and one where the copying no longer matters.'),

    H2('The network card', 'adapter'),
    P('The **network interface controller** (**NIC**), or network card, sends and receives data over a cable or by radio. In this Ethernet example, a **frame** wraps a packet in local address labels and a check for damage. Standard frames are 64 to 1,518 bytes long. (In [Video](#video/frames) a frame was a picture.) The NIC may be a card, a USB stick or part of the main chip. It has a [MAC address](#networks/mac-addresses), and the system can tell it to use another one, as [private Wi-Fi addresses](#net-local/privatemac) do.'),
    P('On a 1 Gb/s Ethernet link, divide a billion bits per second by the bits used for each frame. Count the frame, the 8 bytes that announce it (the preamble) and a gap lasting 12 byte times, as in appendix B of [RFC 2544](https://www.rfc-editor.org/rfc/rfc2544). That gives 81,274 largest frames or 1,488,095 smallest frames per second.'),
    RUN('''
    for frame in (64, 1518):
        per_second = 1e9 / ((frame + 20) * 8)          # 8 bytes of preamble, 12 of gap
        print(f"{frame:4}-byte frames at 1 Gb/s: {per_second:>9,.0f} a second")
    print("frames for one 64,240-byte send:", -(-64240 // 1460))
    ''', out='  64-byte frames at 1 Gb/s: 1,488,095 a second\n1518-byte frames at 1 Gb/s:    81,274 a second\nframes for one 64,240-byte send: 44'),
    P('The card can take over work that repeats for every packet. This is **offload**. With **checksum offload** the card fills in the [checksum](#codes/checks) that helps detect damage. TCP sends a stream of bytes. With **TCP segmentation offload** (TSO), the system hands over one large block of that stream and the card divides it, adding a TCP header and checksum for every piece. Here an Ethernet frame has room for 1,500 bytes. The basic IPv4 and TCP headers take 20 bytes each, leaving 1,460 for data. So the 64,240-byte send below takes 44 frames.'),
    ASCII('''
     program ─▶ kernel: one 64,240-byte send
                      │  ⟪y:◀── a capture on this computer looks here⟫
                      ▼
                ⟪m:network card: cut, add headers and checksums⟫
                      │
     cable:   ⟪m:[1460][1460][1460]⟫ … 44 frames
                      ▲
                      └── ⟪y:a capture elsewhere on the path sees these⟫
    '''),
    P('A **capture** is a recording of network traffic. On the sender it can see the system’s 64,240-byte block with an unfinished checksum before the card divides it. A capture from the cable sees the 44 finished frames. The receiver can also join packets before they reach its capture point. In the lab, TSO needs checksum offload because the card must give each new piece its own checksum. On a Mac, `ifconfig` shows in its `options` line which offloads are switched on, and `ifconfig -m` lists what the card can do.'),
    WIDGET('hwnic', id='hw-nic', title='What the capture sees, what the cable carries', about='Switch the two offloads on and off, and move the capture from your computer to the cable. Look for the setting in which both agree.'),

    H2('USB: plugs, speeds and jobs', 'usb'),
    P('USB answers three questions, and a box often answers only one. They are as different as the shape of a gate, a speed limit and a type of vehicle, which stand on three different signs.'),
    P('**What shape is the plug?** Type-A is the flat rectangle at the computer end. Type-B and Micro-B belong to older devices. **USB-C** is the small oval that goes in either way up.'),
    P('**How fast?** The names have changed several times. The [guidelines of January 2024](https://www.usb.org/sites/default/files/usb_data_performance_language_usage_guidelines_jan_2024.pdf) from USB-IF, the organisation behind USB, ask for names that give the signalling rate. The table sets the older names beside them.'),
    TABLE(['Older names', 'Name in the 2024 guidelines', 'Speed'], [
        ['USB 2.0 “Hi-Speed”', '(not in that list)', '480 Mb/s'],
        ['USB 3.0, 3.1 Gen 1, 3.2 Gen 1, “SuperSpeed”', 'USB 5Gbps', '5 Gb/s'],
        ['USB 3.1 Gen 2, 3.2 Gen 2', 'USB 10Gbps', '10 Gb/s'],
        ['USB 3.2 Gen 2x2', 'USB 20Gbps', '20 Gb/s'],
        ['USB4', 'USB 20Gbps, 40Gbps, 80Gbps', '20, 40, 80 Gb/s'],
    ], title='USB speeds, as signalling rates'),
    P('Find the fastest mode supported by the port, cable and device together. Read the mode as well as its rate. Apple lists its [Thunderbolt 4 Pro cable](https://support.apple.com/en-us/118204) at 40 Gb/s for USB4 and 10 Gb/s for USB 3.2. Some USB-C cables only support USB 2.0.'),
    WIDGET('hwusb', id='hw-usb', title='The slowest of three', about='Set the port, the cable and the device. Improve one of them and see whether the connection gets faster.'),
    P('**What is it?** A device declares a **class**, a hexadecimal number for its job. Code 01 is audio, 03 keyboard and mouse (HID, human interface device), 07 printer, 08 mass storage, 09 hub and 0E video. FF is for a class defined by the maker. A **driver** is software that operates a device. A [USB sound device](#sound/pc-audio) that follows the rules for class 01 can use the system’s audio driver.'),
    P('**Thunderbolt** uses the same USB-C shape for faster links, 40 Gb/s in version 4 (2020) and 80 in version 5 (2023). The socket may also carry a display signal ([TV, HDMI and DisplayPort](#hdmi/displayport)).'),

    H2('USB-C and Power Delivery', 'usb-power'),
    P('A plain USB-C charger stays at 5 volts. It can offer the default USB current ([500 or 900 mA](#rfdev-alfa/port)), 1.5 A or 3 A. With **USB Power Delivery**, the charger advertises the combinations it supports and the device requests one. The standard fixed voltages are 5, 9, 15 and 20 V. [Version 3.1](https://www.usb.org/usb-charger-pd) of May 2021 added 28, 36 and 48 V, with 48 V at 5 A giving 240 W.'),
    ASCII('''
     charger: "I can offer 5, 9, 15, 20 V"  ──▶
                          cable: ⟪y:"3 A"⟫      ── limits ──▶
     device:  "20 V, please"                ◀──   contract: ⟪m:20 V × 3 A = 60 W⟫
    '''),
    P('Watts are volts times amps, and the cable limits the amps. An ordinary USB-C cable is good for 3 A, so for 60 W at 20 V. A cable rated for 5 A carries an electronic marker that says so, and gives 100 W at 20 V. The three higher voltages need a cable made for 240 W. The contract is what charger, cable and device all accept, like an order that is limited by the kitchen, the tray and the appetite.'),
    WIDGET('hwpower', id='hw-power', title='Charger, cable, device: the contract', about='The filled area is volts times amps, so it is the power. Change one of the three partners and see which of them holds the contract back.'),

    H2('Plug and play', 'plug'),
    P('Picture “plug and play” as four steps. This order is the book’s simplification: real systems overlap the steps and add checks.'),
    ASCII('''
     ⟪m:detect ─▶ identify ─▶ match ─▶ load⟫ ─▶ usable
     "something   "vendor aaaa,   "exact driver?     "keyboard
      is there"    product 0001,   else class         types"
                   class 03"       driver? else none"

     ⟪y:gate: may this accessory connect?⟫  charging passes either way
    '''),
    OL('**Detect.** The port notices something has been connected. An HDMI screen signals this on its [hot plug](#hdmi/connector) wire.',
       '**Identify.** The system asks a USB or PCIe device for the numbers that name its maker, model and class.',
       '**Match.** The system looks for a driver. A driver for that exact vendor and product is more specific than one for a whole class.',
       '**Load.** The driver starts and offers the device to programs.'),
    P('If the device is listed with its numbers, detection and identification worked. Check whether a driver matched, then whether it started.'),
    P('The interview itself is [enumeration](#rfdev-alfa/enumeration), and [Firmware, Drivers and the Kernel](#rfdev-stack/modalias) shows how Linux matches drivers. A [Bluetooth](#ble) device introduces itself too, by radio instead of through a plug.'),
    P('The answers are claims, not proof ([USB: a port that trusts whatever it is told](#hack-physical/usb)). So there is also a gate. By default, a Mac laptop with Apple silicon [asks before a new accessory may connect](https://support.apple.com/en-us/102282). Refuse, and the accessory can still charge but gets no access to your data.'),
    WIDGET('hwplug', id='hw-plug', title='How far does the new device get?', about='Plug in five devices, with and without the maker’s driver. Find the one that stops because it has no driver. Then refuse an accessory and compare.'),

    H2('Read a specification', 'specs'),
    P('Read a specification as you read a food label, as a list of parts and ceilings. For each line ask three things: which part is it, can it be changed, and what does it limit?'),
    TEXT('''
    PRACTICE PC (invented)
    Processor   8 cores, 16 threads, socketed
    Memory      2 × 16 GB DDR4-3200, 4 slots
    Graphics    integrated
    Storage     1 TB NVMe in M.2 (PCIe 3.0 ×4) + 4 TB 7,200 rpm disk
    Network     1 Gb/s Ethernet
    Ports       USB 2.0 Type-A, USB 10Gbps Type-C
    '''),
    P('The memory line gives 2 × 16 GB, or 32 GB of capacity. To find how many channels the two modules use, check which slots they occupy and which channel each slot belongs to.'),

    H2('Common mistakes', 'mistakes'),
    UL('Mixing up memory and storage. Memory forgets when the power goes, and storage does not.',
       'Counting a thread as a core.',
       'Reading speed or power from the shape of a USB-C plug.',
       'Thinking that what fits also works.',
       'Buying one fast part. The lowest ceiling on the path decides.',
       'Thinking that ECC inside the memory chip protects the whole path to the processor.',
       'Believing that a capture on your own computer shows what crossed the cable.'),

    H2('Practice', 'practice'),
    EX('hw-ex-access', 'One trip of the arm', 'py',
       'Write `access_ms(seek_ms, rpm, size_bytes, mb_per_s)`. It returns the average time of one read in milliseconds, rounded to two places: the seek, half a turn, and the transfer. `rpm` is turns a minute, and one MB is 1,000,000 bytes. For `(8.5, 7200, 4096, 125)` the answer is 12.7.',
       '''
       def access_ms(seek_ms, rpm, size_bytes, mb_per_s):
           half_turn = 60000 / rpm / 2
           transfer = size_bytes / (mb_per_s * 1_000_000) * 1000
           return round(seek_ms + half_turn + transfer, 2)
       ''',
       hints=['A minute has 60,000 milliseconds. How many of them does one turn take?', 'Bytes divided by bytes a second gives seconds. The answer is in milliseconds.'],
       starter='''
       def access_ms(seek_ms, rpm, size_bytes, mb_per_s):
           return round(seek_ms + 60000 / rpm, 2)       # a whole turn, and no transfer yet
       ''',
       check='''
       def test(args, wanted, about):
           got = access_ms(*args)
           assert got is not None, "access_ms returns nothing"
           assert abs(got - wanted) < 1e-6, f"{about}: {got} instead of {wanted}"
       test((8.5, 7200, 4096, 125), 12.7, "the disk of the chapter")
       test((4, 5400, 1_000_000, 200), 14.56, "a slower platter and a longer read")
       test((0, 10000, 50_000_000, 250), 203.0, "50 MB, where the transfer decides")
       test((10, 7200, 4096, 125), 14.2, "a longer seek")
       test((9, 5400, 4096, 150), 14.58, "rounded once, at the end, and to the nearest hundredth")
       ''',
       why='For small reads the first two terms are nearly everything, and a faster transfer rate changes nothing. For 50 MB it is the other way round.'),
    EX('hw-ex-driver', 'Choose the driver', 'py',
       'Write `choose(device, drivers)`. The device is a dictionary with the numbers `vendor`, `product` and `class`. In `drivers`, each entry names a class or a vendor and product, as in `[{"name": "any-keyboard", "class": 3}, {"name": "maker", "vendor": 1, "product": 2}]`. Assume at most one match of each kind. Return the `name` of the driver for the exact vendor and product if there is one, otherwise the name of the class driver, or `None` if neither matches. The order of the list must not matter.',
       '''
       def choose(device, drivers):
           wanted = (device["vendor"], device["product"])
           for d in drivers:
               if "vendor" in d and (d["vendor"], d["product"]) == wanted:
                   return d["name"]
           for d in drivers:
               if "class" in d and d["class"] == device["class"]:
                   return d["name"]
           return None
       ''',
       hints=['Go through the list twice: once for exact drivers, once for classes.', '`"vendor" in d` asks whether the dictionary has that key.'],
       starter='''
       def choose(device, drivers):
           for d in drivers:
               if d.get("class") == device["class"]:    # the first class driver wins
                   return d["name"]
       ''',
       check='''
       table = [{"name": "any-keyboard", "class": 3}, {"name": "maker", "vendor": 1, "product": 2}]
       def test(vendor, product, cls, drivers, wanted, about):
           got = choose({"vendor": vendor, "product": product, "class": cls}, drivers)
           assert got == wanted, f"{about}: {got!r} instead of {wanted!r}"
       test(1, 2, 3, table, "maker", "an exact driver beats a class driver")
       test(1, 2, 3, table[::-1], "maker", "the same with the list the other way round")
       test(9, 9, 3, table, "any-keyboard", "only the class fits")
       test(9, 9, 255, table, None, "nothing fits")
       test(1, 5, 3, table, "any-keyboard", "the vendor alone is not enough")
       test(7, 2, 3, table, "any-keyboard", "the product alone is not enough")
       test(1, 2, 255, table, "maker", "an exact driver needs no class")
       test(2, 1, 3, table, "any-keyboard", "vendor and product the wrong way round")
       more = [{"name": "any-storage", "class": 8}, {"name": "other", "vendor": 4, "product": 4}, *table]
       test(9, 9, 8, more, "any-storage", "a class that is not 3")
       test(4, 4, 3, more, "other", "another exact driver")
       test(9, 9, 3, [], None, "no drivers at all")
       ''',
       why='Real systems weigh more than two levels, but they follow the same idea: the most specific driver that fits wins.'),
    EX('hw-ex-spec', 'Where is the change made?', 'think',
       'Take the specification of the practice PC. For processor, memory, graphics, both storage drives, network and ports: is a change made at a socket, a slot, a connector for drives or a port? And which of these does Apple say you cannot upgrade in a Mac mini with an M-series chip?',
       'Processor          the socket, and only with its own family\nMemory             the memory slots; two of the four are free\nGraphics           a card in a PCIe slot, if the board has one: the list does not say\nNVMe drive         the M.2 slot\nHard disk          a SATA connector, by cable\nNetwork            a card in a PCIe slot, or an adapter on a USB port\nUSB ports          a card in a PCIe slot adds more\nMac mini           the memory',
       hints=['Look at the drawing of the board. What is each line of the list plugged into?'],
       why='A specification lists what is there. What can be changed depends on how it is attached.'),
    EX('hw-ex-bottleneck', 'Which part is the limit?', 'think',
       'You copy 100 GB from an external SSD, connected at 10 Gb/s, to another computer over Ethernet at 1 Gb/s. Which part is the limit, and how long does the copy take at least?',
       'The network: 1 Gb/s is the lowest ceiling on the path.\n100 GB x 8 = 800 gigabits, and 800 / 1 = 800 s, over 13 minutes.\nFrom the drive alone the same data would come in 80 s.',
       hints=['Write the whole path down, with one ceiling for each part.', 'Bytes or bits?'],
       why='A faster drive would change nothing here. Real copies take longer, because frames and files bring extra bytes with them.'),
    EX('hw-ex-capture', 'One packet or ten?', 'think',
       'A capture made on the sending computer shows one TCP packet with 14,600 bytes of data and an unfinished checksum. At 1,460 bytes of data in a frame, how many frames crossed the cable? Is the unfinished checksum a fault?',
       '14,600 / 1,460 = 10 frames.\nThe checksum is no fault. The card fills in one for every frame,\nafter the point where the capture was made.',
       hints=['Where does the capture look: before or behind the network card?'],
       why='Both signs, a packet that is too large and a checksum that is not finished, point to offload on the computer that made the capture.'),
    EX('hw-ex-cable', 'Two cables that look the same', 'think',
       'Keep the same USB port, external drive and file. The copy runs at 40 MB/s with one USB-C cable and 400 MB/s with another that looks exactly like it. Which link speeds could explain this, and how could you check the cables’ ratings?',
       '40 MB/s fits within USB 2.0’s ceiling of 60 MB/s. It could also be a slow copy on a faster link.\n400 MB/s is 3,200 Mb/s, so the other cable had to support at least USB 5Gbps.\nCheck the marking on the plug or packaging, or the maker’s specification.',
       hints=['Multiply the measured MB/s by 8 and compare with the ceilings in the USB table.'],
       why='The shape says nothing about speed. Put a label on the good one.'),
    EX('hw-ex-inventory', 'Your own machine, part by part', 'terminal',
       'Run the commands of [See it for real](#hardware/real) on your Mac. For each command, write down which part of the computer it describes. Leave out serial numbers, addresses and volume identifiers.',
       'sysctl -n hw.memsize hw.physicalcpu hw.logicalcpu\n    memory in bytes, then cores, then threads\nsystem_profiler ... SPHardwareDataType SPStorageDataType\n    the machine as a whole, then its storage\nsystem_profiler -listDataTypes | grep ...\n    no part: the names of further reports\nioreg -p IOUSB -w0\n    USB: what is connected, by name\nifconfig en0 | grep options\n    a network card: the offloads that are switched on\ndiskutil info /\n    the storage that the system started from',
       hints=['`-n` prints the values alone, in the order in which you asked.', 'Equal numbers of cores and threads mean that no core is shown twice.'],
       starter='sysctl -n hw.memsize hw.physicalcpu hw.logicalcpu\nsystem_profiler -detailLevel mini SPHardwareDataType SPStorageDataType',
       verify='every command has a part beside it, and nothing you wrote down identifies you or your machine',
       why='These commands name parts and settings. What a part can do at most stands in its specification.'),
    CHECK('hw-check', 'Check your understanding',
          Q('Two memory modules sit on the same channel. What do they give?', [('Double the peak', False), ('More room at the same peak', True), ('Error correction', False)], 'Both take turns on one path. Only a second channel adds speed.'),
          Q('Which error can on-die ECC not catch?', [('An error on the wires to the processor', True), ('One flipped cell in the chip', False), ('Any error at all', False)], 'It works inside the memory chip and never sees what happens after that.'),
          Q('What is rotational latency?', [('Moving the arm to the track', False), ('Transferring the data', False), ('Waiting for the sector to come round', True)], 'On average it is half a turn. Moving the arm is the seek.'),
          Q('What does “M.2” name?', [('A speed', False), ('A shape', True), ('The same as NVMe', False)], 'An M.2 stick or slot may speak SATA or PCIe.'),
          Q('About how much does PCIe 4.0 ×4 carry?', [('600 MB/s', False), ('4 Gb/s', False), ('7.9 GB/s', True)], 'Almost 2 GB a second for each of the four lanes. 600 MB/s is SATA.'),
          Q('What do discrete graphics have?', [('Memory of their own', True), ('No processor', False), ('The memory of the main processor', False)], 'That is why the data must first cross the slot.'),
          Q('With TSO switched on, who cuts the data into frames?', [('The program', False), ('The network card', True), ('The router', False)], 'The system hands over one large block, and the card makes frames of it.'),
          Q('What does a USB-C plug promise?', [('10 Gb/s', False), ('100 W', False), ('Only its shape', True)], 'Speed and power depend on the port, the cable and the device.'),
          Q('How much can a USB-C cable without a marker carry at 20 V?', [('60 W', True), ('100 W', False), ('240 W', False)], 'Without a marker a cable counts as good for 3 A, and 20 × 3 is 60.'),
          Q('A device is listed with its numbers. If the next step, match, fails, what could the system not find?', [('Power', False), ('A driver', True), ('A plug', False)], 'Detection and identification worked. The system could not match a driver.')),
    PROJECT('hw-project', 'What limits this computer?', 'core', 60, ['specifications', 'JSON', 'ceilings', 'system_profiler'],
            P('Find out what limits the parts of the practice PC when they work together. Then build an inventory of your own machine. You need Python 3 and a terminal. The inventory of your own hardware uses Mac commands. You can finish the practice PC on any system.'),
            WIDGET('wavedl', title='Files for the project', about='The practice PC, and an empty form for your own machine. Put both into one new folder.', files=[shipped(n) for n in ('practice-pc.json', 'inventory-template.json')]),
            H3('Read the description'),
            P('Open `practice-pc.json` in an editor and say in one sentence what each entry means. `mt_s` is millions of transfers a second. `module_channels` lists the channel occupied by each module, and `board_channels` counts all the channels available. `job_gb` is the size of the copy. `null` marks an unknown value.'),
            H3('Write inventory.py'),
            P('Write a program that reads `practice-pc.json` from the same folder and prints exactly these four lines. It must calculate the numbers from the file. A `null`, which Python reads as `None`, is printed as `not shown`.'),
            TEXT('''
            memory: 25.6 of 51.2 GB/s
            drive: 3938 of 7450 MB/s
            external drive: 100 GB in 1667 s here, 80 s at 10 Gb/s
            graphics memory: not shown
            '''),
            P('For memory, count distinct channel letters to get the number in use. For the drive, one generation 3 lane carries about 984.6 MB/s (8 billion transfers per second × 128/130 data bits per transfer ÷ 8 bits per byte). Each generation up to 5 doubles that rate. For the copy, divide the job size in gigabits by the lower of the drive and port rates. Repeat with the other port.'),
            SH('python3 inventory.py'),
            P('Then change a value in the file, for instance the letter of one module, and see whether the right line follows. Put the old value back afterwards.'),
            H3('Find the limits'),
            P('Three of the four lines show a part that is held back. For each, name what holds it back and give the figure that proves it.'),
            H3('Judge'),
            P('Which of the three can be helped without buying anything? Which needs a new part, and which one?'),
            H3('Your own machine'),
            P('Fill in `inventory-template.json` by hand using [See it for real](#hardware/real). For example, for `memory_gb`, divide the byte count from `sysctl` by one billion. Record the value and the command it came from. Leave `null` where macOS does not show a value. Omit serial numbers, addresses and volume identifiers.'),
            H3('Compare'),
            P('Open this step only when your own answers are written down.'),
            TABLE(['Line', 'What holds it back', 'The figure', 'What helps'], [
                ['memory', 'both modules sit on channel A', '25.6 of 51.2 GB/s', 'move one module to channel B'],
                ['drive', 'the slot has PCIe 3.0', '3,938 of 7,450 MB/s', 'a board with a compatible faster slot'],
                ['external drive', 'the port runs at 480 Mb/s', '1,667 s instead of 80 s', 'use the other port'],
            ]),
            P('The line about graphics memory shows no limit, only a value that nobody found. One way to write the program:'),
            CODE('python', INVENTORY),
            P('You are finished when you have the three limits with their figures and, if you have a Mac, when every value in your own form names the command it came from.')),

    H2('See it for real', 'real'),
    P('All of these only read. They were **not run** while this chapter was written, because no Mac was at hand, so no output is shown.'),
    SH('''
    sysctl -n hw.memsize hw.physicalcpu hw.logicalcpu
    system_profiler -detailLevel mini SPHardwareDataType SPStorageDataType
    system_profiler -listDataTypes | grep -i -e memory -e display -e usb -e nvme
    ioreg -p IOUSB -w0
    ifconfig en0 | grep options
    diskutil info /
    '''),
    P('The output can name serial numbers, addresses and, from `diskutil`, volume identifiers. The option `-detailLevel mini` trims what [system_profiler](#system/cmd-system-profiler) tells about you. Read everything before you share it. In the network command, use your interface name in place of `en0` if it differs. The line starting `options=` lists card features. Here `ioreg` gives USB device names, so leave the speed as `null` in the project.'),

    H2('Key terms and what comes next', 'next'),
    P('Sources, read on 28 December 2026, besides those linked in the text. The standards for PCIe and for memory were not read, because their publishers refused access. Makers’ pages and Linux stand in.'),
    UL('Processor: [Core Ultra 200S](https://download.intel.com/newsroom/2024/client-computing/Intel-Core-Ultra-200S-Series-Presentation.pdf) and a [data sheet](https://www.intel.com/content/dam/www/public/us/en/documents/datasheets/10th-gen-core-families-datasheet-vol-1-datasheet.pdf) on heat and clock, Intel',
       'Memory: [DDR5 overview](https://media.kingston.com/kingston/articles/MKF_954-DDR5-Collateral_us.pdf), Kingston, [DDR4 in 2013](https://news.samsung.com/global/samsung-now-mass-producing-industrys-most-advanced-ddr4-using-20-nanometer-class-process-technology), Samsung, and [EDAC](https://docs.kernel.org/driver-api/edac.html), Linux, for channels and logged errors',
       'Disks: the manual named above, and the [data sheet of a server disk of 2025](https://www.seagate.com/content/dam/seagate/en/content-fragments/products/datasheets/exos-m-v1-2/exos-v1-2-DS2045-4-2511-en_US.pdf), both Seagate; [Advanced Format](https://documents.westerndigital.com/content/dam/doc-library/en_us/assets/public/western-digital/collateral/white-paper/white-paper-advanced-format.pdf), Western Digital',
       'Drives: [Serial ATA Revision 3.0](https://sata-io.org/system/files/specifications/SerialATA_Revision_3_0_Gold.pdf), [M.2](https://sata-io.org/sites/default/files/documents/M2_Webcast_Slides.pdf), [NVMe overview](https://nvmexpress.org/wp-content/uploads/NVMe_Overview.pdf), [Linux](https://raw.githubusercontent.com/torvalds/linux/master/drivers/pci/pci.h) for the rate of a PCIe lane, two data sheets from Samsung for the 560 and the 7,450 MB/s in the lab ([870 EVO](https://download.semiconductor.samsung.com/resources/data-sheet/Samsung_SSD_870_EVO_Data_Sheet_Rev1.1_230509.pdf), [990 PRO](https://download.semiconductor.samsung.com/resources/data-sheet/samsung_nvme_ssd_990_pro_datasheet_rev.2.0.pdf)), and [Keysight](https://www.keysight.com/blogs/en/inds/2020/03/30/pcie-standards-what-you-need-to-know) for the years',
       'Network: [segmentation offloads](https://docs.kernel.org/networking/segmentation-offloads.html) and [checksum offloads](https://raw.githubusercontent.com/torvalds/linux/master/Documentation/networking/checksum-offloads.rst), Linux',
       'USB: [class codes](https://usb.org/defined-class-codes) and the [USB-C specification](https://www.usb.org/usb-type-cr-cable-and-connector-specification), USB-IF, and [Thunderbolt 5](https://www.intel.com/content/dam/www/central-libraries/us/en/documents/2023-09/thunderbolt-5-technology-brief.pdf), Intel',
       'Drivers: [how Windows identifies a new device](https://learn.microsoft.com/en-us/windows-hardware/drivers/install/step-1--the-new-device-is-identified), Microsoft'),
    P('You can now name the parts and the ceiling that each one sets. Next: [Screens and Touch](#screens), which takes apart the panel and the touch layer.'),
]

terms = [
    ('motherboard', 'the main circuit board of a computer, which joins processor, memory, drives, slots and ports'),
    ('chip package', 'the silicon of a chip in its carrier, with the contacts that join it to the board'),
    ('CPU socket', 'the holder on the board for a processor that can be changed; it fits only one family'),
    ('simultaneous multithreading', 'one core shown to the system as two, which share its parts; Intel says Hyper-Threading'),
    ('DIMM', 'a memory module: a small board full of memory chips that goes into a slot'),
    ('memory channel', 'a path of 64 bits between processor and memory; several work at the same time'),
    ('ECC', 'error-correcting code memory: extra check bits repair one wrong bit in a word and report two'),
    ('seek time', 'the time in which the arm of a hard disk moves its head to the right track'),
    ('rotational latency', 'the wait until the sector comes round under the head, half a turn on average'),
    ('SATA', 'the older link for drives, at most 600 MB a second'),
    ('NVMe', 'the way a computer talks to flash storage over PCIe, with many queues of commands'),
    ('PCIe lane', 'one of the parallel paths of a PCI Express link; more lanes carry more data'),
    ('integrated graphics', 'a graphics processor built into the main chip, which uses the same memory'),
    ('discrete graphics', 'a graphics card with a processor and memory of its own'),
    ('NIC', 'network interface controller: the part that puts frames on the network and takes them off'),
    ('TCP segmentation offload', 'the network card cuts one large block into frames, so that the system need not'),
    ('USB device class', 'a number by which a USB device declares its job, so that one driver can serve all of that class'),
    ('USB Power Delivery', 'the negotiation between charger and device about voltage and current'),
    ('driver', 'the program that knows how to work one device or one class of devices'),
    ('plug and play', 'a new device is detected, identified, matched with a driver and made usable without settings by hand'),
]

CHAPTER = chapter('hardware', 'Hardware', 'The physical parts of a computer.', 'machine', 135,
                  ['Name the parts of a computer, and say how a Mac with Apple silicon differs from a desktop PC',
                   'Work out the peak bandwidth of memory, and say what ECC catches',
                   'Estimate a disk read from seek, rotation and transfer',
                   'Tell the shape of a drive from its link',
                   'Say what a network card takes over, and why a capture then looks odd',
                   'Predict USB speed and charging power from the weakest part',
                   'Say at which of four steps a new device stopped, and recognise a refused accessory'],
                  blocks, terms, level='core', part='found', file='020a-hardware.gm', needs=['computers', 'machine'],
                  summary=['A desktop PC joins replaceable parts on a board. A Mac with Apple silicon has processor, graphics and memory in one package.',
                           'Every part sets a ceiling, and the lowest one on the path decides.',
                           'A second memory channel adds speed; a second module on the same channel adds only room.',
                           'A hard disk pays for a seek and half a turn before each random read. A solid-state drive pays for neither.',
                           'A plug or a stick that fits says nothing about link, speed or power.',
                           'A new device is detected, identified, matched and loaded. Without a driver it stops at the match.'])
