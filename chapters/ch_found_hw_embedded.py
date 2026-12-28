from more import *
from pathlib import Path

HWEMB = Path(__file__).with_name('hwemb')
PINS = (HWEMB / 'pins.txt').read_text(encoding='utf-8')
UART_SAMPLES = (HWEMB / 'uart-samples.txt').read_text(encoding='utf-8')
I2C_SAMPLES = (HWEMB / 'i2c-samples.txt').read_text(encoding='utf-8')
EXPAND = (HWEMB / 'expand_captures.py').read_text(encoding='utf-8')

UART_115200 = '''
uart-1: 4F
uart-1: 4B
uart-1: 0A
'''

UART_9600 = '''
uart-1: FF
'''

I2C_OUT = '''
i2c-1: Start
i2c-1: Write
i2c-1: Address write: 50
i2c-1: ACK
i2c-1: Data write: 3C
i2c-1: ACK
i2c-1: Stop
'''

HEX_UART = '''
00000000  72 78 0a 31 0a 31 0a 31  0a 31 0a 31 0a 31 0a 31  |rx.1.1.1.1.1.1.1|
00000010  0a 31 0a 31 0a 31 0a 31  0a 31 0a 31 0a 31 0a 31  |.1.1.1.1.1.1.1.1|
*
'''

HEX_I2C = '''
00000000  73 64 61 2c 73 63 6c 0a  31 2c 31 0a 31 2c 31 0a  |sda,scl.1,1.1,1.|
00000010  31 2c 31 0a 31 2c 31 0a  31 2c 31 0a 31 2c 31 0a  |1,1.1,1.1,1.1,1.|
*
'''

HASHES = '''
e8a6e00ddad04545c5df10065d785ff64dfca079e3a47fe9b0d613f0b4975d43  uart.csv
a3aad34f481b2a90b8b54ebc7f3573385a9b097ae31a5779e7ab153647d38ef2  i2c.csv
'''

blocks = [
    P('A board can sit on the desk, powered, and still print nothing useful on USB. Someone has already clipped a logic analyser to three pins and saved a capture. The question is what those pins said. No board is required for the taught path: the captures in this chapter were made for the book, and each one is labelled synthetic, not recorded from a board. The labs draw ideal edges. They do not pretend to have measured a real chip.'),
    P('[Inside the Machine](#machine) treated a high as a voltage and a clock as a repeated edge. [Files, Folders & Permissions](#files) treated a file as a named path. [File Formats](#formats) asked what is inside a file. A capture is a new kind of file only in that sense: it stores samples over time. [Firmware on the nRF52840 Dongle](#rfdev-nrf) already explains GPIO, a debug probe on debug pins, a serial stream without packets, and SLIP as a way to mark the end of a message on that stream. This chapter does not reteach those. It asks what the pins themselves said, and why a wrong reading of the same edges can look like a clean decode.'),
    P('[SDR Fundamentals](#sdr-basics) stores IQ samples of a radio waveform; a logic capture stores high or low. The Hardware chapter after the machine chapter is still being written, and it is not a prerequisite here. The labs work offline. Decoding with `sigrok-cli` belongs in [See it for real](#hw-embedded/real). PulseView is optional.'),
    CALLOUT('note', 'What this chapter will not do',
            'No mains voltage, no shopping list, no soldering course. No firmware extraction, and no procedure for a device you do not own. A 3.3 V UART pin is not an RS-232 pin. The letters SPI in the IPsec chapters mean a security parameters index; that is a different word.'),
    H2('What the pins said', 'opening'),
    ASCII('''
      time left to right
      pin A  HHHHHHLLLLHHHHHHHH
      pin B  HLHLHLHLHLHLHLHLHL
      pin C  HHHHHHHHHHHHHHHHHH
      ground named: both ends stand on the same floor
      voltage named: the capture was made as 3.3 V logic, stored as high or low
    '''),
    P('The opening picture names ground and voltage before it names the buses. A later section will say which trace is which. First the pins need a voltage limit, a current limit and a common ground.'),

    H2('Voltage, current and ground', 'voltage'),
    P('A pin is not an abstract 1 or 0. High is a voltage near the chip’s supply. Low is a voltage near ground. The chip’s datasheet names the highest voltage the pin may see, the current it may source or sink, and the levels it will call high or low. Join a 5 V signal to a pin rated 3.3 V and the pin can be destroyed. The number that matters is the datasheet of the chip in front of you, not a figure copied from another board. How much current flows depends on the [resistance in its path](#circuits/loop).'),
    P('Raspberry Pi documentation, read on 25 December 2026, is one public example. Those GPIO pins operate at 3.3 V and are not 5 V tolerant. The same page says never to apply 5 V directly to a GPIO pin. One GPIO pin on that board can supply up to 16 mA, and all GPIO pins together up to 50 mA. The header also has 3.3 V and 5 V power pins; those power pins are not GPIO pins. The page also says `GP2` (SDA) and `GP3` (SCL) have fixed 1.8 kΩ pull-up resistors. Those figures belong to that board. They are not a rule for every chip, and the 1.8 kΩ value is not a resistor to copy onto a generic design.'),
    P('A logic analyser input has its own limit. Saleae’s supported-voltages page, read on 25 December 2026, shows why one analyser limit must not be copied onto another model. Logic 8 records a low at or below 0.6 V and a high at or above 1.2 V, and its over-voltage protection is stated as ±25 V. The first-generation Logic has over-voltage protection to ±15 V, and the page says that protection is not meant for continuous operation outside −0.5 V to 5.25 V. Logic 4’s page says its ±25 V protection is enough for direct RS-232. The first-generation Logic page says that device is unsuitable for safe direct recording of RS-232. This chapter uses Saleae only as an example. It does not require a Saleae.'),
    P('Two boards can agree on high and low only if they share ground. High and low are voltages relative to that common floor. Without it, a receiving pin cannot know whether a wire is high or low. Join ground before you name a bus. Power off before moving a clip. Do not connect an output to another output. This chapter stays at logic voltages. The offline path never asks you to touch a pin.'),
    ASCII('''
      5 V source ----X---- 3.3 V pin     damage: do not join them
      5 V source --[level shifter]-- 3.3 V pin
      3.3 V source ------ 5 V input      may be safe, and still unread as high
    '''),
    P('A 5 V CMOS input often wants about 0.7 of its supply before it calls a level high. In the lab that threshold is the lab’s own rule: 0.7 of 5 V is 3.5 V, and 3.3 V sits below it. The pin is not damaged, and the high may still not be read. The model does not include current.'),
    WIDGET('hwembvoltage', id='hwemb-voltage', title='Voltage and ground',
           about='Choose source voltage, target rating and whether ground is joined. Read the result the lab prints.'),
    P('Try 3.3 V into a 5 V input with ground connected, as well as the cases that damage a pin. Same voltage and rating, with ground, is safe and readable. If ground is off, the result is undefined even when the voltages match. Checking only for damage misses the unread high: the pin is not destroyed, and 3.3 V may still sit below the level that 5 V input calls high.'),
    RUN('''
    def lab1(source, target, ground):
        if not ground:
            return "undefined"
        if source == 5 and target == 3.3:
            return "damage"
        if source == 3.3 and target == 5:
            return "unread high"
        if source == target:
            return "safe"
        return "unexpected"

    print(lab1(3.3, 3.3, True))
    print(lab1(5, 3.3, True))
    print(lab1(3.3, 5, True))
    print(lab1(3.3, 3.3, False))
    print("3.3 below 0.7 of 5:", 3.3 < 0.7 * 5)
    ''', out='''
    safe
    damage
    unread high
    undefined
    3.3 below 0.7 of 5: True
    '''),
    P('The Python model is the same rule as the lab. It is not a measurement of a named chip. Current still belongs in the datasheet: a pin that can survive the voltage can still be asked for more current than it may give.'),

    H2('Pins and a capture', 'capture'),
    P('A logic analyser samples each input at a fixed rate and stores high or low. If the sample rate is too low, a short pulse can fall between samples. This chapter says “several samples per bit” rather than a quoted minimum. Any number in a lab is a teaching rule of that lab.'),
    P('A book capture needs a note: which channel was which pin, the sample rate, and the voltage. The reader opens the supplied file. The project does not require the analyser that made it. The two captures in this chapter are labelled synthetic, not recorded from a board. They were made, then decoded with `sigrok-cli` 0.7.2.'),
    P('[Firmware on the nRF52840 Dongle](#rfdev-nrf) already said a serial port is a stream without packets. UART produces the bytes. SLIP, already taught there, marks messages once those bytes exist. This chapter does not reteach SLIP.'),
    P('`#HEX` can show a file as bytes. The Bytes panel Hexdump tool can show bytes. The ordinary command beside them is `hexdump -C FILE`. Neither panel is a bus decoder. [File Formats](#formats) already treated bytes as the contents of a file. A capture file begins as bytes like any other file:'),
    TEXT(HEX_UART),
    P('That hexdump is the start of `uart.csv`. The first bytes are the header `rx` and then a run of high samples written as the character `1`. The hex view does not know UART. It only shows the file.'),
    P('The project ships a text export of the samples so the work still proceeds when `sigrok-cli` is not installed. Each export is run-length: a level, then how many consecutive samples held that level. Copy the export, rebuild the CSV with the expander, then decode. Save the exports from the page and rebuild `uart.csv` and `i2c.csv`. The rebuilt files are the captures the decode commands read.'),
    FILE('uart-samples.txt', UART_SAMPLES),
    FILE('i2c-samples.txt', I2C_SAMPLES),
    FILE('pins.txt', PINS),
    FILE('expand_captures.py', EXPAND),
    P('The pin note names the intended channel of each signal. You may disagree with the note and must say why. The project text does not invent a channel the note lacks.'),
    RUN('''
    # Count runs in the UART text export. This is not a decode.
    runs = []
    for line in """1 261
    0 9
    1 34""".splitlines():
        level, count = line.split()
        runs.append((int(level), int(count)))
    print("runs", len(runs), "samples", sum(n for _, n in runs))
    print("first low starts after", runs[0][1], "high samples")
    ''', out='''
    runs 3 samples 304
    first low starts after 261 high samples
    '''),
    P('The first UART start bit in the shipped export begins after 261 high samples. At 1 000 000 samples per second that idle is 261 µs. The next run is `0 9`: nine low samples, about 9 µs. One bit at 115200 baud lasts about 8.68 µs, so nine samples is one bit wide. That is how a reader estimates the baud rate from the export before trusting a decoder. The decoder still needs that baud rate as a setting. The next section says why.'),
    P('The same export ends with `1 3009`: a long idle-high tail. A slow decoder needs that tail. Without it, a 9600 reading of a 115200 frame may print no complete byte. The tail is part of the capture, not a message from the board.'),

    H2('UART', 'uart'),
    P('UART is a serial frame on one wire per direction. There is no single public UART wire standard comparable to the I²C manual. The framing taught here is the framing a decoder expects: idle high; one start bit, always low; usually eight data bits, least-significant bit first; optional parity; one or more stop bits. Both ends must already share a baud rate. 9600 and 115200 are common. UART can be one way. A line may be inverted, so idle is then low. A missing stop bit is a frame error. A wrong parity bit is a parity error.'),
    P('The sigrok UART decoder page also calls the decoder “a.k.a. RS232”. This chapter does not copy that. RS-232 is an electrical standard with different voltages. A 3.3 V UART pin is not an RS-232 pin. TX of one side goes to RX of the other. A capture of one wire is one direction.'),
    ASCII('''
      idle  start  d0 d1 d2 d3 d4 d5 d6 d7  stop  idle
        H     L    LSB ---------------- MSB   H
      teaching byte 0x4B: data bits 1 1 0 1 0 0 1 0
      frame bits: 0 1 1 0 1 0 0 1 0 1
    '''),
    P('Least-significant bit first means the first data bit after the start bit is bit 0 of the byte. Reading those eight bits as a left-to-right binary number gives a different byte. The teaching byte `0x4B` is `K` in ASCII. The shipped UART capture carries the three bytes `4F 4B 0A`, the characters `O`, `K` and a newline, at 115200 baud, 8 data bits, no parity, one stop bit.'),
    WIDGET('hwembuart', id='hwemb-uart', title='UART frame',
           about='Step through the teaching frame for 0x4B. Set the decoder baud to 115200 or 9600.'),
    P('When the decoder baud is 115200, the eight data samples are `1, 1, 0, 1, 0, 0, 1, 0` and the byte is `0x4B`. When the decoder baud is 9600, each decoder bit lasts 12 wire bits. The sample at the middle of decoder bit n falls at `(n + 0.5) × 12` wire-bit times after the start edge. Those samples, for the eight data bits, are all 1, because by then the fast frame has ended and the line is idle high. The byte is `0xFF`. Leave the decoder at 9600 and `0xFF` looks like a message. It is a wrong reading of the same edges.'),
    P('The shipped capture shows the same trap. After the text export was rebuilt to `uart.csv`, this command was run with `sigrok-cli` 0.7.2:'),
    SH('''
    sigrok-cli -i uart.csv -I csv:samplerate=1000000:header=true -P uart:rx=rx:baudrate=115200:format=hex -A uart=rx-data
    '''),
    TEXT(UART_115200),
    P('The same file at baud 9600 printed only this:'),
    TEXT(UART_9600),
    P('A clean-looking `FF` is not evidence that the board sent `0xFF`. The baud rate is part of the reading. The project asks you to keep that wrong reading in the notes. Lab 8 does not ask for a baud rate. This section and Lab 2 do.'),
    RUN('''
    frame = [0, 1, 1, 0, 1, 0, 0, 1, 0, 1]

    def sample(ratio):
        data = 0
        for n in range(1, 9):
            t = (n + 0.5) * ratio
            index = int(t)
            bit = frame[index] if index < len(frame) else 1
            data |= bit << (n - 1)
        return data

    print(hex(sample(1)))
    print(hex(sample(12)))
    ''', out='''
    0x4b
    0xff
    '''),
    P('TX and RX names are from the two ends. A pin labelled TX on the board is the board’s transmit pin. The capturing adapter’s RX listens to that pin. Mixing those names is a common wiring fault, and it is still a UART question, not a voltage question.'),

    H2('I²C', 'i2c'),
    P('I²C uses two lines, SDA and SCL, each connected to a supply through a pull-up. NXP UM10204 revision 7.0, 1 October 2021, is the protocol source here. Revision 7 changed “master/slave” to “controller/target”. Older texts, including some decoder pages, still use the older pair; that mention is the only use of those words in this chapter. A controller starts a transfer and generates the clock. A target is the device addressed at that time. The roles are not permanent labels on the chips.'),
    P('When the bus is free, both lines are high. Outputs are open-drain or open-collector: a device may pull a line down, and the resistor pulls it back up. Standard-mode runs up to 100 kbit/s; Fast-mode up to 400 kbit/s; Fast-mode Plus up to 1 Mbit/s; High-speed mode up to 3.4 Mbit/s. Ultra Fast-mode is unidirectional, up to 5 Mbit/s; this chapter mentions it and does not build a lab on it. Data is transferred most-significant bit first. START is SDA falling while SCL is high. STOP is SDA rising while SCL is high. The controller generates START and STOP.'),
    P('After every byte comes a ninth clock for ACK or NACK. ACK is SDA low. NACK is SDA high. The first byte after START is a 7-bit address, most-significant bit first, then a read/write bit. 10-bit addressing exists; this chapter mentions it and does not build the labs on it. Clock stretching: some targets hold SCL low.'),
    ASCII('''
      SCL  H H L H L H L H ... H L H H
      SDA  H L  bits of address     ACK  data  STOP
           START                         SDA low = ACK
      pull-up resistors hold a released line high
    '''),
    P('Missing pull-ups: a released line cannot rise. The lab draws that as an unsettled level, not as a steady low. A device holding the line low is a different picture: the line stays low on every sample for as long as that device drives it. Call a floating line a driven low and the missing resistor stays hidden. Real I²C edges rise through the region between low and high. Saleae’s Logic 8 page says a slow I²C edge can sit between that model’s thresholds. The lab does not pretend to have measured a real rise time. This chapter does not invent a resistor value for a generic board. [Circuits](#circuits/capacitor) works out the range for a stated bus.'),
    WIDGET('hwembi2c', id='hwemb-i2c', title='I²C transaction',
           about='Step through START, address 0xA0, ACK or NACK, one data byte and STOP. Switch target present, pull-ups, and a held line.'),
    P('The address byte for a write to teaching address `0x50` is `0xA0`. Target present: ACK. Target absent: NACK. The shipped I²C capture is shorter than the UART capture. After it was rebuilt, `sigrok-cli` 0.7.2 printed:'),
    SH('''
    sigrok-cli -i i2c.csv -I csv:samplerate=1000000:header=true -P i2c:scl=scl:sda=sda -A i2c=addr-data
    '''),
    TEXT(I2C_OUT),
    P('The decoder’s default address format is shifted, so it printed address `50` rather than the first byte `A0`. Address write, ACK, data `3C`, ACK, Stop. The pin note names `sda` and `scl`. Swap those names in the decoder and the reading fails; Lab 7 is that fault on a teaching capture of its own.'),
    TEXT(HEX_I2C),
    P('The hexdump of `i2c.csv` starts with the header `sda,scl`. Again, hex shows bytes. It does not decode I²C.'),
    RUN('''
    samples = [(1, 1), (0, 1)]
    byte = 0xA0
    bits = [(byte >> s) & 1 for s in range(7, -1, -1)] + [0]
    for bit in bits:
        samples.append((bit, 0))
        samples.append((bit, 1))

    def first_byte(samples):
        start = None
        for i in range(1, len(samples)):
            sda_prev, scl_prev = samples[i - 1]
            sda, scl = samples[i]
            if scl_prev == 1 and scl == 1 and sda_prev == 1 and sda == 0:
                start = i
                break
        rises = []
        for i in range(start + 1, len(samples)):
            if samples[i - 1][1] == 0 and samples[i][1] == 1:
                rises.append(samples[i][0])
        value = 0
        for bit in rises[:8]:
            value = (value << 1) | bit
        return value, rises[8] == 0

    print(first_byte(samples))
    ''', out='''
    (160, True)
    '''),
    P('160 is `0xA0`. The ACK flag is true because the ninth SDA sample is 0. UART in the previous section sent the least-significant bit first. The same list of highs and lows means different bytes on the two buses.'),

    H2('SPI', 'spi'),
    P('SPI has no single standard document that overrides the chip’s datasheet. The datasheet fixes clock polarity and phase, the sampling edge, bit order, chip-select polarity, and voltage. Four common wires are clock, MOSI, MISO and chip select. Boards and tools print those names. Some newer texts write COPI for MOSI and CIPO for MISO; that sentence is the only use of COPI and CIPO here.'),
    P('SPI is not always full duplex. A capture can have only one data line. A device may only receive, or only send. Three-wire SPI uses clock, chip select and one data line that changes direction. The datasheet says which wires exist and which way the shared line is driven. The letters SPI in this chapter name the serial bus. In the IPsec chapters the same three letters name a security parameters index. The letters differ.'),
    ASCII('''
      CS    H LLLLLLLLLLLLLLL H
      CLK   mode 3 idle high, then clocks
      MOSI  controller to peripheral
      MISO  peripheral to controller, if that wire exists
    '''),
    P('SPI modes name clock idle and the edge that samples the data. Modes 0 and 3 sample on the rising edge. Modes 1 and 2 sample on the falling edge. Mode 3 idles with the clock high. The teaching waveform is invented for the lab and is built for that mode. The lab carries a datasheet card: mode 3, most-significant bit first, four-wire. Compare mode 3 with mode 2. One-way wiring still carries the MOSI byte and has no returned byte. Three-wire wiring uses the shared line in one direction at a time; the return trip is a later turnaround, not a second wire.'),
    WIDGET('hwembspi', id='hwemb-spi', title='SPI mode',
           about='Use the datasheet card: mode 3, most-significant bit first, four-wire. Compare mode 3 with mode 2, and try one-way wiring and three-wire wiring.'),
    P('Mode 3 reads MOSI `0xA5` and MISO `0x5A` from this waveform. Mode 2 samples the falling edge, while the previous bit is still on the line, and reads MOSI `0x52`. Mode 0 also samples the rising edge, so these edges can still yield `0xA5`, but mode 0 expects the clock to idle low and this card’s clock idles high. One-way wiring has no MISO byte. The decoder settings are part of the reading.'),
    RUN('''
    def wave():
        mosi = [1, 0, 1, 0, 0, 1, 0, 1]
        clk, mo, prev = [1], [0], 0
        for bit in mosi:
            clk += [0, 0, 1]
            mo += [prev, bit, bit]
            prev = bit
        clk.append(1)
        mo.append(prev)
        return clk, mo

    def decode(mode, clk, mo):
        rising = mode in (0, 3)
        bits = []
        for i in range(1, len(clk)):
            edge = (clk[i - 1] == 0 and clk[i] == 1) if rising else (clk[i - 1] == 1 and clk[i] == 0)
            if edge:
                bits.append(mo[i])
        value = 0
        for bit in bits[:8]:
            value = (value << 1) | bit
        return value

    clk, mo = wave()
    for mode in (0, 1, 2, 3):
        print("mode", mode, hex(decode(mode, clk, mo)))
    ''', out='''
    mode 0 0xa5
    mode 1 0x52
    mode 2 0x52
    mode 3 0xa5
    '''),
    P('`0xA5` is the teaching MOSI byte under the card’s mode and bit order. It is not a recording of a real chip.'),

    H2('JTAG and SWD', 'debug'),
    P('JTAG and SWD are debug ports. [Firmware on the nRF52840 Dongle](#rfdev-nrf) already said a debug probe talks to the chip through debug pins. This section names the pins. It does not give an attack procedure, and it does not discuss bypassing a locked debug port. On a device you own, a debug port can halt a processor and read memory; that is how firmware is recovered, as the nRF chapter already says. If a debug port is a physical path to a machine, [Physical and Local Access](#hack-physical) is the chapter about physical access. This chapter stays at recognition.'),
    P('IEEE 1149.1-2013, published 13 May 2013, is Inactive-Reserved as of 21 March 2024. The IEEE page lists no active 1149.1 standard while P1149.1 is open. Microsemi application note AC160, May 2012, describes the JTAG pins for the families it covers, and says TRST is optional. Those names are the ones this chapter uses. The note describes particular FPGA families. Real boards print other names. This chapter does not name TAP states, because the 2013 standard text was not the source of a state list here.'),
    P('Arm Debug Interface Architecture Specification ADIv6.0, issue D, 25 February 2022, document IHI 0074D, describes SWD. An operation has a packet request, an acknowledge response, and a data phase when the transfer needs one. The specification says it does not describe physical characteristics such as signal timings. An older Arm note says the SWD pins can be overlaid on two JTAG pins; that overlay is a board fact to check, not a reason to treat any two wires as SWD.'),
    WIDGET('hwembdebug', id='hwemb-debug', title='Which debug port',
           about='Pick a pin list. Name the port from the pin names. Real boards may print other names.'),
    ASCII('''
      JTAG: TCK  TMS  TDI  TDO   (TRST optional)
      SWD:  SWCLK  SWDIO
      UART: TX  RX     not a debug port
    '''),
    P('TCK, TMS, TDI, TDO means JTAG. SWCLK and SWDIO means SWD. TX and RX means UART, not a debug port. A mixed list means “not one port”. Two wires are not enough to call a pair UART: SWCLK and SWDIO are SWD. SWD uses one bidirectional data pin, SWDIO, and a clock pin, SWCLK.'),

    H2('Logic analysers', 'analyser'),
    P('PulseView is the viewer. `sigrok-cli` is the command-line tool. The taught install is `brew install sigrok-cli`. That formula reported `sigrok-cli` 0.7.2, with libsigrok 0.5.2 and libsigrokdecode 0.5.3. The in-page labs still work with no install. PulseView stays optional. The official Mac DMGs are x86 only. The downloads table, the Mac section of the same page, and the Mac OS X wiki disagree about a minimum macOS version, and one of those pages says “OS X 12 Mojave”, which is not a real Apple version name. This chapter does not print one minimum macOS version for PulseView. PulseView is not the required path. GitHub issue 77, about a nightly that may fail to open, is a reason to keep the viewer optional.'),
    P('On 25 December 2026, the PulseView and sigrok pages named no CVE. That is not a promise that the tools are safe. A capture from a stranger is still untrusted input to a parser. The book ships its own captures.'),
    P('The slider sets samples per bit from 1 to 8. The half-bit pulse starts a quarter of a bit after the bit boundary and ends three quarters of the way through the bit. Samples fall at the start of each sample interval.'),
    WIDGET('hwembsample', id='hwemb-sample', title='Sample rate',
           about='Move the slider and watch whether the pulse is seen.'),
    P('At 1 sample per bit the pulse is missed. At 2 samples per bit it is seen. A one-bit pulse is the wrong teaching shape: at 1 sample per bit or more, a pulse that lasts a whole bit is hit by at least one sample on this grid. The half-bit pulse is the lab’s rule, not a quoted standard.'),
    WIDGET('hwembchannels', id='hwemb-channels', title='Build the decode',
           about='Assign channel 0, 1 and 2 to SCL, SDA or unused, then Decode. Keyboard: select a channel, then choose the pin.'),
    P('Channel 1 is the repeating clock, so it is SCL. Channel 0 changes with the data, so it is SDA. Channel 2 stays idle high and is unused. Swapping SCL and SDA does not decode. Dragging is optional. The project files use named channels `rx`, `sda` and `scl`.'),
    RUN('''
    def pulse_seen(samples_per_bit):
        t = 0.0
        step = 1.0 / samples_per_bit
        while t < 1.0:
            if 0.25 <= t < 0.75:
                return True
            t += step
        return False

    print("1 sample per bit", pulse_seen(1))
    print("2 samples per bit", pulse_seen(2))
    ''', out='''
    1 sample per bit False
    2 samples per bit True
    '''),

    H2('Fault finding on a capture', 'faults'),
    P('Order: common ground, voltage, which pin is which, sample rate, decoder settings, then the bytes. A clean-looking decode with the wrong baud rate is a trap. The UART section already showed `4F 4B 0A` at 115200 and `FF` at 9600 on the shipped capture. Identify the bus from the edges before trusting a decode.'),
    WIDGET('hwembbus', id='hwemb-bus', title='Which bus is this?',
           about='Read the teaching trace, then choose UART, I²C or SPI. This is not the project file, and the lab does not ask for a baud rate.'),
    P('UART is the bus on that trace: one line idles high and falls for start bits, and no line is a clock. Three visible channels do not make SPI. I²C and SPI both have a clock.'),

    H2('Common mistakes', 'mistakes'),
    UL(
        'Treating 5 V and 3.3 V as interchangeable because both are “logic”.',
        'Skipping ground because the signal wire is already joined.',
        'Calling a 3.3 V UART pin an RS-232 pin.',
        'Trusting a UART decode without checking the baud rate.',
        'Calling a floating I²C line a device holding the bus low.',
        'Leaving the SPI clock mode at a guess rather than the datasheet.',
        'Calling SWD a UART because both use two wires.',
        'Assigning analyser channels from memory after the clips have moved.',
        'Treating a hex dump as a bus decode.',
        'Installing a viewer and forgetting that the taught decode tool is `sigrok-cli`.',
    ),

    H2('Practice', 'practice'),
    P('The two Python exercises read frames. The thinking exercises stay on ground, pull-ups, SPI settings, bus identity and the optional viewer. The checkpoint and the project close the chapter. Hints move one step. They do not write the answer.'),
    EX('hwemb-ex-uart', 'Read a UART frame', 'py',
       'Write `uart_byte(bits)`. `bits` is a list of 0 and 1, one sample per bit, in this order: start, eight data bits least-significant bit first, stop. Return the integer byte. Raise `ValueError` if the list is not 10 bits long, if the start bit is not 0, or if the stop bit is not 1.',
       '''
       def uart_byte(bits):
           if len(bits) != 10 or bits[0] != 0 or bits[9] != 1:
               raise ValueError("frame")
           value = 0
           for i in range(8):
               value |= bits[1 + i] << i
           return value
       ''',
       hints=['The first data bit after the start bit is the least significant bit.', 'A missing stop bit is a frame error, not a byte.'],
       starter='def uart_byte(bits):\n    if len(bits) != 10:\n        raise ValueError("frame")\n    value = 0\n    for i in range(8):\n        value = (value << 1) | bits[1 + i]\n    return value',
       check='good = [0, 1, 1, 0, 1, 0, 0, 1, 0, 1]\nassert uart_byte(good) == 0x4B\ntry:\n    uart_byte([1, 1, 1, 0, 1, 0, 0, 1, 0, 1])\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError("bad start")\ntry:\n    uart_byte([0, 1, 1, 0, 1, 0, 0, 1, 0, 0])\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError("bad stop")\ntry:\n    uart_byte([0, 1, 1])\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError("short")',
       why='Reading the eight data bits as a left-to-right binary number gives a different byte. The teaching frame for 0x4B is the check.'),
    EX('hwemb-ex-i2c', 'Read the first I²C byte', 'py',
       'Write `i2c_first_byte(samples)`. `samples` is a list of `(sda, scl)` pairs of 0 and 1. Find the first rising edge of SCL after a START. START is SDA falling while SCL is high. Read eight data bits on the next eight rising edges of SCL, most-significant bit first. The next rising edge is the ACK bit. Return `(byte, ack)` where `ack` is true when that ninth SDA sample is 0. Raise `ValueError` if there is no START or if there are not nine rising edges after it.',
       '''
       def i2c_first_byte(samples):
           start = None
           for i in range(1, len(samples)):
               sda_prev, scl_prev = samples[i - 1]
               sda, scl = samples[i]
               if scl_prev == 1 and scl == 1 and sda_prev == 1 and sda == 0:
                   start = i
                   break
           if start is None:
               raise ValueError("no START")
           rises = []
           for i in range(start + 1, len(samples)):
               if samples[i - 1][1] == 0 and samples[i][1] == 1:
                   rises.append(samples[i][0])
           if len(rises) < 9:
               raise ValueError("short")
           byte = 0
           for bit in rises[:8]:
               byte = (byte << 1) | bit
           return byte, rises[8] == 0
       ''',
       hints=['I²C sends the most significant bit first.', 'UART in the previous exercise sent the least significant bit first.'],
       starter='def i2c_first_byte(samples):\n    start = None\n    for i in range(1, len(samples)):\n        sda_prev, scl_prev = samples[i - 1]\n        sda, scl = samples[i]\n        if scl_prev == 1 and scl == 1 and sda_prev == 1 and sda == 0:\n            start = i\n            break\n    if start is None:\n        raise ValueError("no START")\n    rises = []\n    for i in range(start + 1, len(samples)):\n        if samples[i - 1][1] == 0 and samples[i][1] == 1:\n            rises.append(samples[i][0])\n    if len(rises) < 9:\n        raise ValueError("short")\n    byte = 0\n    for i, bit in enumerate(rises[:8]):\n        byte |= bit << i\n    return byte, rises[8] == 0',
       check='def i2c_samples(byte, ack_low):\n    bits = [(byte >> s) & 1 for s in range(7, -1, -1)]\n    bits.append(0 if ack_low else 1)\n    samples = [(1, 1), (0, 1)]\n    for bit in bits:\n        samples.append((bit, 0))\n        samples.append((bit, 1))\n    return samples\nbyte, ack = i2c_first_byte(i2c_samples(0xA0, True))\nassert byte == 0xA0 and ack is True\ntry:\n    i2c_first_byte([(1, 1), (1, 0)])\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError("START expected")',
       why='The address is the top seven bits of the first byte. A write to teaching address 0x50 is the byte 0xA0.'),
    EX('hwemb-ex-ground', 'Missing ground', 'think',
       'Two boards are joined by one signal wire. Their grounds are not joined. What can the receiving pin not know?',
       'Whether the wire is high or low. Those levels are voltages relative to ground.',
       hints=['A voltage is measured against a reference.', 'Lab 1 called the missing-ground result undefined.'],
       starter='The receiving pin cannot know …',
       why='A capture, and a chip, need a common ground.'),
    EX('hwemb-ex-pullup', 'Floating line or held line', 'think',
       'After the controller releases SDA, one capture shows SDA low on every sample. Another shows SDA neither steadily low nor cleanly high. Which capture is a missing pull-up, and which is a device still holding the line?',
       'The steady low is a device holding the line. The unsettled line is the missing pull-up. A released open-drain line with no pull-up floats. It is not reliably low.',
       hints=['UM10204 revision 7.0 says the lines are pulled up, and that a device pulls a line down.', 'Compare whether each capture stays at one level on every sample, or never settles.'],
       starter='The steady low is … The unsettled line is …',
       why='A floating input can be read as either level. Treating it as a driven low hides the missing resistor.'),
    EX('hwemb-ex-spi', 'Two bytes from one capture', 'think',
       'Why can the same SPI capture yield two different bytes?',
       'The clock mode or the bit order differs from the chip’s datasheet.',
       hints=['The datasheet fixes the sampling edge.', 'Lab 4 changes the mode and keeps the waveform.'],
       starter='The same capture can yield two bytes because …',
       why='The decoder settings are part of the reading. There is no single SPI document that overrides the datasheet.'),
    EX('hwemb-ex-bus', 'Which bus', 'think',
       'A capture has one line that idles high and falls for a start bit, and no clock line. Which bus is it?',
       'UART. I²C and SPI both have a clock.',
       hints=['Look for a repeating clock before you name a decoder.', 'Lab 8 uses the same test.'],
       starter='The bus is …',
       why='The edges name the bus before any decoder setting is trusted.'),
    EX('hwemb-ex-pulseview', 'Without PulseView', 'think',
       'The official PulseView download for a Mac is an x86 DMG, and issue 77 says the nightly may fail to open. What can the reader still do?',
       'Use the in-page labs and the supplied capture. If `sigrok-cli` is installed, decode with that. The chapter does not require PulseView.',
       hints=['The taught install is the command-line tool.', 'The text export is the offline fallback.'],
       starter='Without PulseView the reader can …',
       why='The Mac build is an x86 DMG with an open launch report. The labs and `sigrok-cli` do not depend on that viewer.'),
    CHECK('hwemb-check', 'Check your understanding',
          Q('What does a logic analyser store for each sample?',
            [('High or low, not a radio waveform', True), ('An IQ pair', False), ('A decoded UART byte', False)],
            'A logic capture is not a radio waveform.'),
          Q('May a 5 V signal enter a pin rated 3.3 V?',
            [('No. Use a level shifter, or a signal that matches the pin', True), ('Yes, if the grounds are joined', False), ('Yes, if the baud rate matches', False)],
            '5 V on a 3.3 V pin can destroy the chip.'),
          Q('Which I²C condition is SDA falling while SCL is high?',
            [('START', True), ('STOP', False), ('ACK', False)],
            'STOP is SDA rising while SCL is high.'),
          Q('SDA high on the ninth clock means?',
            [('NACK', True), ('ACK', False), ('START', False)],
            'ACK is SDA low on the ninth clock.'),
          Q('Who decides the SPI clock mode?',
            [('The chip’s datasheet', True), ('The logic analyser', False), ('The IPsec chapter', False)],
            'There is no single SPI document that overrides the datasheet.'),
          Q('Name the two SWD signals.',
            [('SWCLK and SWDIO', True), ('TX and RX', False), ('TDI and TDO', False)],
            'SWD uses a clock and a bidirectional data pin.'),
          Q('A UART frame ends without a stop bit. What is that error called?',
            [('A frame error', True), ('A parity error', False), ('A NACK', False)],
            'A wrong parity bit is a parity error.'),
          Q('Does this chapter require a logic analyser?',
            [('No. The captures and the labs are enough', True), ('Yes, and PulseView as well', False), ('Yes, a Saleae Logic 8', False)],
            'The taught path needs no board, no probe and no PulseView.')),
    PROJECT('hwemb-project', 'What is this board saying on its pins?', 'intermediate', 75,
            ['captures', 'sigrok-cli', 'UART', 'I²C'],
            P('Question: what did the pins say, and which settings does that reading depend on? Level intermediate. Time 75 minutes. Needs this chapter. No board. No analyser. `sigrok-cli` is the decode tool. PulseView is optional. Both captures are labelled synthetic, not recorded from a board.'),
            H3('Collect the files'),
            P('Save `uart-samples.txt`, `i2c-samples.txt`, `pins.txt` and `expand_captures.py` from this chapter. Rebuild `uart.csv` and `i2c.csv`. Hash the rebuilt CSV files with `shasum -a 256`. The hashes of the rebuilt files are:'),
            TEXT(HASHES),
            P('If your hashes differ, the rebuild did not reproduce the shipped samples. Stop and compare the exports.'),
            H3('Decode, including one wrong baud rate'),
            P('Identify the bus from the edges, or from the text export, before decoding. For UART, set the baud rate from the capture note or from the bit width. Decode `uart.csv` at 115200, then decode it again at 9600. Keep the wrong reading in the notes. If `sigrok-cli` is not installed, read the text export and the labs. Look at the raw file in `#HEX` or the Bytes Hexdump, beside `hexdump -C`. Do not claim that either panel decodes a bus.'),
            H3('Report'),
            P('Say what the board said, the evidence, and what was not checked. If the capture is synthetic, the report says so. Pass: bus identified, message or address reported, one wrong baud rate shown, limits stated. Strong: raw bytes checked in a hex viewer; channel note confirmed or corrected; synthetic label respected. Fail: a device you do not own is probed; a random capture from the internet is treated as the evidence; output is invented. Stretch: decode the I²C capture as well, and say what a NACK looks like if the address is wrong. Any PulseView screenshot is your own. The optional hardware box is not part of the project.'),
            P('The offline route is the text export if `sigrok-cli` is not installed, or the decoder if it is. No account. iTERMiNAL tools: Bytes panel Hexdump, and `#HEX` to open the file. Ordinary commands: `hexdump -C` and `shasum -a 256`.')),

    H2('Command reference', 'reference'),
    P('The cards below are for looking a command up. The sections above already said what each tool is for. Options are also called flags; that word appears here once. Commands marked untested were not run on a board.'),
    H3('Decode a capture', 'ref-decode'),
    CMD('sigrok-cli', 'found-hwemb', 'mac', 'Decode a saved logic capture.', 'sigrok-cli -i CAPTURE -P uart:baudrate=BAUD', [
        '`-i` names the input file. `-I csv:samplerate=…:header=true` tells the CSV reader the sample rate and that the first line names the channels. `-P` loads a protocol decoder. `-A` limits the annotations.',
        'A run of `sigrok-cli --version` printed `sigrok-cli 0.7.2`.',
    ], flags=[
        ('-i FILE', 'read a saved capture'),
        ('-I csv:samplerate=HZ:header=true', 'CSV input with a sample rate'),
        ('-P uart:rx=rx:baudrate=115200:format=hex', 'UART decoder settings'),
        ('-A uart=rx-data', 'show only RX data bytes'),
        ('-P i2c:scl=scl:sda=sda', 'I²C decoder settings'),
    ], examples=[
        ('sh', 'Decode the UART capture at 115200', 'sigrok-cli -i uart.csv -I csv:samplerate=1000000:header=true -P uart:rx=rx:baudrate=115200:format=hex -A uart=rx-data', UART_115200),
        ('sh', 'The same capture at the wrong baud', 'sigrok-cli -i uart.csv -I csv:samplerate=1000000:header=true -P uart:rx=rx:baudrate=9600:format=hex -A uart=rx-data', UART_9600),
        ('sh', 'Decode the I²C capture', 'sigrok-cli -i i2c.csv -I csv:samplerate=1000000:header=true -P i2c:scl=scl:sda=sda -A i2c=addr-data', I2C_OUT),
    ], gotchas=['A wrong baud rate can still print bytes.', 'CSV needs the sample rate.']),
    P('The taught install is `brew install sigrok-cli`. The existing card is [brew install](#setup/cmd-brew-install). Homebrew’s formula page lists stable 0.7.2. The labs do not need this install.'),
    H3('Look at bytes and hashes', 'ref-bytes'),
    P('`hexdump -C FILE` shows a file as bytes. The existing card is [hexdump](#computers/cmd-hexdump). `#HEX` and the Bytes Hexdump show bytes too. None of the three decodes a bus. The start of the shipped UART capture, from a real `hexdump -C` run:'),
    TEXT(HEX_UART),
    P('`shasum -a 256 FILE` hashes a file. The existing card is [shasum](#files/cmd-shasum). Record the hash of each rebuilt capture in the project notes. The hashes of the rebuilt files are:'),
    TEXT(HASHES),
    H3('Optional serial console', 'ref-screen'),
    P('`screen /dev/cu.NAME 115200` opens a serial device. The existing card is [screen](#ssh/cmd-screen). Leave `screen` with Control-A, then K. The baud rate must match the board. This command was not run against a USB serial adapter. A 5 V adapter TX into a 3.3 V RX is the Lab 1 fault.'),
    P('`ls /dev/cu.*` lists candidate serial devices. The existing card is [ls](#files/cmd-ls). One listing printed `/dev/cu.virtio`. That is not a UART adapter. Opening a board was not done.'),

    H2('See it for real', 'real'),
    P('The labs used simplified models so that the page works offline. Here you rebuild the shipped captures and decode them if `sigrok-cli` is installed. Keep the files in a folder of their own. If the tool is not installed, use the text exports and the labs. PulseView stays optional.'),
    SH('''
    python3 expand_captures.py
    shasum -a 256 uart.csv i2c.csv
    hexdump -C uart.csv | head
    hexdump -C i2c.csv | head
    sigrok-cli --version
    sigrok-cli -i uart.csv -I csv:samplerate=1000000:header=true -P uart:rx=rx:baudrate=115200:format=hex -A uart=rx-data
    sigrok-cli -i uart.csv -I csv:samplerate=1000000:header=true -P uart:rx=rx:baudrate=9600:format=hex -A uart=rx-data
    sigrok-cli -i i2c.csv -I csv:samplerate=1000000:header=true -P i2c:scl=scl:sda=sda -A i2c=addr-data
    '''),
    P('The decode of those files is the output quoted in the UART and I²C sections. A wrong baud rate stays in the notes.'),
    CALLOUT('tip', 'Optional: with real hardware',
            P('This box is optional. The chapter and the project do not require it. It is for a reader who owns a board and chooses to look.'),
            P('Find UART pins from the board’s own pin labels or schematic: usually TX, RX and GND. Do not guess from a photograph.'),
            P('With the board unpowered, a multimeter on continuity can show which pin is ground. With the board powered, and only on that reader’s own board, the meter can show whether a pin sits near 0 V or near the board’s logic voltage. The meter does not decode UART.'),
            P('Use a USB serial adapter that can run at 3.3 V. A 5 V adapter TX into a 3.3 V RX is the Lab 1 fault. A 3.3 V UART pin is not an RS-232 pin.'),
            P('On macOS the adapter appears as a `/dev/cu.*` device. `ls /dev/cu.*` lists candidates. `screen /dev/cu.NAME 115200` opens one. Leave `screen` with Control-A, then K. The baud rate must match the board. `ls /dev/cu.*` printed `/dev/cu.virtio`. `screen` was not run against a serial adapter.'),
            P('No step in this box attaches to a device the reader does not own.')),

    H2('Key terms and what comes next', 'terms'),
    P('You can now say why a pin has limits, read UART, I²C and SPI from edges, name JTAG and SWD pins, and decode a supplied capture with the settings the reading depends on. Next: [Circuits: What Moves the Current](#circuits) looks at the parts round the chip. [Inside the Operating System](#os-internals) then shares this hardware among all the programs. Later, [Firmware on the nRF52840 Dongle](#rfdev-nrf) uses GPIO, a debug probe and a serial stream on one board.'),
]

CHAPTER = chapter('hw-embedded', 'Embedded Hardware: What the Pins Say',
                  'Read pin voltages, UART, I²C, SPI and debug-port names, and decode a supplied capture without owning a board.',
                  'hardware', 165,
                  ['Say why a pin has a voltage limit, a current limit and a common ground, and why 5 V on a 3.3 V pin can destroy the chip',
                   'Read a UART frame and say why both ends must already share a baud rate',
                   'Read an I²C transaction: START, 7-bit address, read or write, ACK or NACK, data, STOP, and why the lines need pull-ups',
                   'Read an SPI transfer and say that the datasheet fixes the clock mode and whether the link is one-way or three-wire',
                   'Name the JTAG pins and the two SWD wires, and say what a debug port can do, without an attack procedure',
                   'Open a supplied capture with sigrok-cli, choose the decoder settings, and say which wrong setting turns the same edges into different bytes'],
                  blocks,
                  [('UART', 'an asynchronous serial frame with a start bit, data bits and a stop bit, at a baud rate both ends already share'),
                   ('baud rate', 'the number of UART bits per second'),
                   ('I²C', 'a two-wire bus with SDA, SCL and pull-up resistors'),
                   ('controller', 'the I²C device that starts a transfer and generates the clock'),
                   ('target', 'the I²C device addressed during a transfer'),
                   ('SPI (bus)', 'a clocked serial bus whose datasheet fixes mode, bit order and which data wires exist'),
                   ('JTAG', 'a debug and test port whose required pins in the cited note are TCK, TMS, TDI and TDO'),
                   ('SWD', 'a two-wire Arm debug port using SWCLK and SWDIO'),
                   ('logic analyser', 'an instrument that samples pins and stores high or low')],
                  level='intermediate', part='found', file='0355-hw-embedded.gm',
                  needs=['machine', 'files', 'formats'],
                  summary=['A pin has a voltage limit, a current limit and a common ground. 5 V on a 3.3 V pin can destroy the chip.',
                           'UART frames idle high, start low, and need a baud rate both ends already share. A wrong baud rate can still print bytes.',
                           'I²C uses START, a 7-bit address, ACK or NACK, data and STOP. Pull-ups let a released line rise. Controller and target are the names in UM10204 revision 7.0.',
                           'SPI mode, bit order and wiring come from the datasheet. A capture may have only one data line.',
                           'JTAG uses more pins; SWD uses SWCLK and SWDIO. A debug port is recognised here, not attacked.',
                           'sigrok-cli decodes a supplied capture. PulseView is optional. A logic capture is high or low, not a radio waveform.'])
