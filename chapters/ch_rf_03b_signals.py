from rf import *

# Part "RF & Wireless Instruments", chapter 6 of 10: modulation, line codes and an unknown sensor. Fixture: sensor_pulses.json. Lab: rflinecode (src/ws-9-rf-b.js).
REC = data('sensor_pulses.json')['recordings']
SHOW = ', '.join(map(str, REC[0]['us'][:16]))


def raw(lengths):
    """The five bytes of the first repeat."""
    return int(''.join('1' if on < 500 else '0' for on in lengths[0:80:2]), 2).to_bytes(5, 'big')


F = [raw(r['us']) for r in REC]


def rec(n):
    """One repeat (80 lengths) of recording n, for a program on the page."""
    return json.dumps(REC[n]['us'][:80])


blocks = [
    P('''[SDR Fundamentals](#sdr-basics) turned bytes into samples and samples into a spectrum. The next question is what those samples say. In a drawer you find an old wireless thermometer. No name, no manual, a small antenna. Its display unit is broken, but the outdoor part still sends. There is a decoder for hundreds of sensors, and this one is not in the list.
    Could you find out by yourself what it says? Yes, and you need only arithmetic, patience and the thermometer itself. This chapter goes from [samples](#sdr-basics) to **bits**, and from bits to meaning. On the way you will see what the firmware in such a sensor does, how a sender writes ones and zeros on a wave, and why the same few ideas return in Ethernet, infrared remote controls, RFID cards and Bluetooth.'''),
    permission('Analyse devices that you own. **Car keys, garage doors, alarm systems and meters that are not yours are off limits**, even for a “quick look”, and nothing in this chapter transmits.'),
    no_hardware('The recordings of the unknown sensor are synthetic pulse lengths.'),

    H2('Four jobs between a wave and a number', 'jobs'),
    ASCII('''
      ⟪y:samples⟫ ──▶ ⟪b:1 demodulate⟫ ──▶ ⟪b:2 find the timing⟫ ──▶ ⟪b:3 undo the line code⟫ ──▶ ⟪b:4 read the frame⟫ ──▶ ⟪g:21.4 °C⟫

                 strong or weak?       how long is           which pattern          where does it start,
                 high or low?          one symbol?           means 0, and 1?        what does each part mean,
                                                                                    is it intact?
    '''),
    P('''Keep the jobs apart. Beginners see a wrong result and change everything at once. If the pulses look clean but the bits make no sense, the demodulator is fine, and the mistake is in job 2 or 3.
    The sender did the same four jobs in the opposite order, and most of them happened in **firmware**. A cheap sensor contains a microcontroller, a thermometer chip and a tiny transmitter with one data pin. The program sleeps, wakes up, measures, builds a frame of a few bytes, turns every bit into a pattern of on and off, wiggles the pin with exact timing, repeats that a few times and goes back to sleep. Two AA batteries last for years because it is awake for well under one per cent of the time.'''),

    H2('Job 1, demodulation: what changes on the wave?', 'demod'),
    P('''[Radio from the Ground Up](#rf-physics/modulation) introduced the possibilities. Here they are again as a field guide, with the way they look in the I/Q samples and where you meet them:'''),
    TABLE(['Name', 'What carries the bits', 'In the samples', 'Where'], [
        ['**OOK / ASK**', 'carrier on or off, strong or weak (ASK is amplitude-shift keying)', 'the *length* of the pointer jumps', 'cheap sensors, remote controls, ADS-B, RFID'],
        ['**FSK**', 'two frequencies', 'the pointer turns one way, then the other; the length stays the same', 'better sensors, tyre pressure sensors, pagers'],
        ['**GFSK / MSK**', 'the same, with softened transitions', 'as FSK, without sharp corners', 'Bluetooth, Z-Wave, many 868 MHz devices'],
        ['**PSK, DPSK**', 'the angle jumps', 'constant speed, sudden turns', 'satellites, Bluetooth Classic at higher rates, RDS'],
        ['**O-QPSK with chips**', 'four angles; every 4 bits become 32 chips', 'looks like noise with a fixed width', '802.15.4: Zigbee and Thread'],
        ['**Chirp**', 'a sweep that starts at a different place', 'diagonal lines in the waterfall', 'LoRa'],
        ['**OFDM**', 'hundreds of narrow carriers at once', 'a flat block with sharp edges', 'Wi-Fi, mobile networks, digital television'],
    ], 'A field guide to modulation'),
    P('''For OOK, the job is short. Take the length of each I/Q pointer, compare it with a **threshold**, and note how long the signal stays above or below it:'''),
    RUN('''
    import math, random

    random.seed(8)
    RATE = 250_000                                             # samples per second: 4 microseconds each

    def transmit(lengths):                                     # on, off, on, off ... in microseconds
        out, phase = [], 0.0
        for k, us in enumerate(lengths):
            for _ in range(round(us * RATE / 1e6)):
                phase += 0.35                                  # the sender is not exactly on our frequency
                a = 0.6 if k % 2 == 0 else 0.0
                out.append(complex(a * math.cos(phase) + random.gauss(0, .05), a * math.sin(phase) + random.gauss(0, .05)))
        return out

    def lengths(iq):
        size = [abs(s) for s in iq]
        smooth = [sum(size[max(0, n - 4):n + 5]) / len(size[max(0, n - 4):n + 5]) for n in range(len(size))]
        limit = (min(smooth) + max(smooth)) / 2
        runs, state, count = [], smooth[0] > limit, 0
        for v in smooth:
            if (v > limit) == state:
                count += 1
            else:
                runs.append(round(count * 1e6 / RATE)); state, count = v > limit, 1
        return runs + [round(count * 1e6 / RATE)]

    sent = [250, 750, 750, 250, 250, 750]
    print("sent    ", sent)
    print("measured", lengths(transmit(sent)))
    '''),
    P('''Three choices in that program decide whether it works in practice. The **threshold** sits in the middle between quiet and loud, so it must be found again for every recording. The **smoothing** averages nine samples, which removes noise but would erase pulses that are shorter than that. And nothing had to be tuned exactly: the length of the pointer ignores the sender’s frequency error. That robustness is a reason why cheap devices use OOK.'''),
    CALLOUT('gotcha', 'One threshold is not enough near the edge', 'If the signal is weak, noise crosses the threshold many times during one pulse and chops it into pieces. Use two levels: switch to “on” above the higher one and to “off” only below the lower one. This is called **hysteresis**. Your room thermostat uses it for the same reason, so that the heating does not switch on and off every second.'),
    H3('The same for two frequencies', 'fsk'),
    P('''For FSK the length never changes. Look at the turning speed instead, with the operation you met in [I and Q](#sdr-basics/iqmath): multiply each sample by the mirror image of the one before, and take the angle.'''),
    RUN('''
    import cmath, math

    RATE, BAUD, DEVIATION = 250_000, 25_000, 20_000
    bits = "10110010"

    phase, iq = 0.0, []
    for bit in bits:
        for _ in range(RATE // BAUD):
            phase += 2 * math.pi * (DEVIATION if bit == "1" else -DEVIATION) / RATE
            iq.append(cmath.exp(1j * phase))

    hz = [cmath.phase(b * a.conjugate()) * RATE / (2 * math.pi) for a, b in zip(iq, iq[1:])]
    middle = [hz[k * RATE // BAUD + 4] for k in range(len(bits))]          # look at the middle of each symbol
    print([round(v) for v in middle])
    print("".join("1" if v > 0 else "0" for v in middle), "expected", bits)
    '''),
    P('''If the receiver is mistuned by 30 kHz, all eight numbers rise by 30,000, every one of them is positive, and every bit reads 1. So a real FSK receiver first measures the average and subtracts it. That works only if the message contains a balanced number of both, which is one reason for the preamble that comes next.'''),

    H2('Job 2: how long is one symbol?', 'timing'),
    P('''A sender and a receiver have separate clocks. The receiver has to discover the rhythm from the signal itself. That is what a **preamble** is for: a regular pattern at the beginning with no meaning of its own, like a drummer counting in the band.'''),
    ASCII('''
        ⟪y:preamble⟫                        ⟪b:sync word⟫           ⟪g:data⟫
       ┌─┐ ┌─┐ ┌─┐ ┌─┐ ┌─┐ ┌─┐ ┌─┐ ┌───────┐ ┌─┐   ┌─┐ ┌───┐ ┌─┐ ...
       │ │ │ │ │ │ │ │ │ │ │ │ │ │ │       │ │ │   │ │ │   │ │ │
      ─┘ └─┘ └─┘ └─┘ └─┘ └─┘ └─┘ └─┘       └─┘ └───┘ └─┘   └─┘ └─
        ⟪d:"here is my speed"⟫             ⟪d:"the message starts now"⟫
    '''),
    P('''The **sync word** answers the second question: where does the first bit of data begin? Bluetooth calls it the *access address*, 802.15.4 the *start of frame delimiter*, and Ethernet has one as well. In [Bluetooth and Bluetooth Low Energy](#ble/ble-phy) and [Zigbee, Thread and Matter](#lowpower/wpan-phy) you will find the first two again.
    Simple sensors often have no preamble. Then you find the timing by sorting: collect all lengths of a recording and see how they group. Here are the first lengths of our unknown sensor, in microseconds, on and off in turn:'''),
    TEXT(SHOW),
    RUN('''
    lengths = %s

    from collections import Counter
    on, off = lengths[0::2], lengths[1::2]
    for name, values in (("on", on), ("off", off)):
        groups = Counter(round(v / 250) * 250 for v in values)
        print(name)
        for size in sorted(groups):
            print(f"  about {size:5} us  {'#' * groups[size]}")
    ''' % rec(0)),
    P('''Two clear families for “on”, around 250 and 750. The same two for “off”, and one single gap of about 4000. No other lengths exist. Notice also that a short pulse seems to go with a long gap. You have not decoded anything yet, and you already know a lot: the device has two symbols, each symbol lasts about 1000 µs, and something ends after the long gap.'''),
    CALLOUT('why', 'Count the symbols before the long gap', 'There are 40 of them. Forty is 5 × 8. A number that divides by eight is a strong hint that you are looking at whole bytes, and that you have not lost a pulse. With 39 or 41, look at the first and last pulse again before going on.'),

    H2('Job 3: line codes', 'linecodes'),
    P('''Why not simply send “on” for 1 and “off” for 0? Try it with the byte 0. The transmitter is silent for eight bits, and the receiver cannot tell eight zeros from seven or nine, or from a sender that has died. A **line code** solves this by making sure that something changes often enough to keep both clocks together. There are four families, and most devices use one of them:'''),
    ASCII('''
      bits                 1       0       1       1       0

      ⟪b:NRZ⟫              ████████        ████████████████
                       ⟪d:level = bit; long runs lose the clock⟫

      ⟪b:PWM⟫              ██      ██████  ██      ██      ██████
                       ⟪d:every symbol has a pulse; its length is the bit⟫

      ⟪b:PPM⟫, by distance ██      ██  ██      ██      ██  ██
                       ⟪d:every pulse is equal; the gap after it is the bit⟫

      ⟪b:Manchester⟫               ████████        ████    ████████    
                       ⟪d:a change in the middle of every bit; its direction is the bit⟫
    '''),
    WIDGET('rflinecode'),
    P('''Send the same bits in each code and raise the noise. Then set all bits to 0 and watch which codes still give the receiver something to follow.'''),
    TABLE(['Code', 'Seen in', 'Strong point', 'Weak point'], [
        ['NRZ', 'Bluetooth, 868 MHz data radios, serial cables', 'no wasted time', 'needs help against long runs: **whitening** or bit stuffing'],
        ['PWM', 'cheap remote controls and sensors', 'trivial to make in firmware', 'slow; the “on” time depends on the data'],
        ['PPM', 'infrared remotes, many thermometers, ADS-B in a fixed-slot form', 'short pulses save battery', 'message length depends on the data'],
        ['Manchester', 'old Ethernet, RFID, tyre pressure sensors, alarm sensors', 'always balanced, carries its own clock', 'needs twice the bandwidth'],
        ['Differential Manchester', 'some RFID and older networks', 'works even when the signal is inverted', 'an error affects its neighbour'],
    ], 'Line codes and where they live'),
    CALLOUT('gotcha', 'Which one is a 1?', 'Nobody can tell you from the pulses alone. In PWM a short pulse may be 1 or 0. Manchester has two opposite conventions, one used in old Ethernet and the other in an earlier paper, and both are called Manchester. Try one. If all your fields come out strange, invert every bit and look again. `rtl_433` treats a short PWM pulse as 1.'),
    P('''Now decode the sensor. Short “on” is 1 and long “on” is 0, until something proves the opposite:'''),
    RUN('''
    lengths = %s

    bits = "".join("1" if on < 500 else "0" for on in lengths[0::2])
    frame = int(bits, 2).to_bytes(len(bits) // 8, "big")
    print(bits)
    print(frame.hex(" "))
    ''' % rec(0)),

    H3('Whitening: noise on purpose', 'whitening'),
    P('''Radios that use NRZ have to break up long runs in another way. They XOR the data with a fixed sequence that looks random, and the receiver XORs again with the same sequence. This is called **whitening**. It is *not* encryption: the sequence is printed in the standard and has no secret. Many beginners have reported “encrypted” traffic that was only whitened.'''),
    RUN('''
    def whiten(data, seed=0x53):
        reg, out = seed, []
        for byte in data:
            mask = 0
            for i in range(8):                             # x^7 + x^4 + 1, the polynomial that Bluetooth uses
                top = reg >> 6 & 1
                mask |= top << i
                reg = (reg << 1 & 0x7F) ^ (0x11 if top else 0)
            out.append(byte ^ mask)
        return bytes(out)

    quiet = bytes(8)
    print("before:", quiet.hex(" "))
    print("after :", whiten(quiet).hex(" "))
    print("again :", whiten(whiten(quiet)).hex(" "))
    '''),

    H2('Job 4, frame and checksum: from bits to meaning', 'frame'),
    P('''You have five bytes and no manual. The method now is the same as for [an unknown file format](#formats/parse): change one thing in the world and see which bits follow. Our sensor was recorded three times, and somebody wrote down what a second thermometer beside it showed:'''),
    RUN('''
    recordings = [("%s", %s),
                  ("%s", %s),
                  ("%s", %s)]

    for shown, lengths in recordings:
        bits = "".join("1" if on < 500 else "0" for on in lengths[0::2])
        print(f"{int(bits, 2).to_bytes(5, 'big').hex(' ')}   reference: {shown}")
    ''' % tuple(x for n in range(3) for x in (REC[n]['display'], rec(n)))),
    OL('**Byte 0 never changes.** An address or a device type. Call it the ID: `2a`, 42.',
       '**Byte 3 is `30`, `30`, `3d`**, and the humidity was 48, 48 and 61. In hex, 48 is `30` and 61 is `3d`. Found.',
       '**Byte 2 changes with the temperature:** `d6` is 214 and `db` is 219, for 21.4 and 21.9 degrees. So the unit is a tenth of a degree.',
       '**The cold recording** ends in `f dd`. With 12 bits, `fdd` is 4061. Read as a signed number, that is 4061 − 4096 = −35, or −3.5 degrees. So the lower half of byte 1 belongs to the temperature.',
       '**The upper half of byte 1** is `9` every time, `1001`. Perhaps a battery bit and a channel number. To find out, move the channel switch and use an old battery.',
       '**Byte 4** changes whenever anything changes, and follows no value. That is how a checksum behaves.'),
    ANAT('The frame of the unknown sensor', [('2a', 'ID, 42'), ('9', 'battery good, channel 1 (still a guess)'), ('0 d6', '12-bit signed temperature: 214 tenths'), ('30', 'humidity: 48 %'), ('%02x' % F[0][4], 'check value')]),
    H3('Find the checksum', 'checksum'),
    P('''A check value is worth finding, because it turns “the numbers look right” into a test that could have failed. [Codes](#codes/checks) is the home of the cyclic redundancy check. This section uses one, and the full explanation stays there. There are only a few usual suspects. Try them all on all recordings, and accept only a rule that fits **every** one:'''),
    RUN('''
    frames = [bytes.fromhex(h) for h in (%s)]

    def crc8(data, poly, start):
        reg = start
        for byte in data:
            reg ^= byte
            for _ in range(8):
                reg = (reg << 1 ^ poly) & 0xFF if reg & 0x80 else reg << 1
        return reg

    def xor(data):
        out = 0
        for b in data:
            out ^= b
        return out

    rules = {"sum": lambda d: sum(d) & 0xFF, "xor": xor}
    for poly in range(1, 256, 2):
        for start in (0, 0xFF):
            rules[f"crc8 poly {poly:#04x} start {start:#04x}"] = lambda d, p=poly, s=start: crc8(d, p, s)

    fits = [name for name, rule in rules.items() if all(rule(f[:-1]) == f[-1] for f in frames)]
    print(len(rules), "rules tried")
    print(fits)
    ''' % ', '.join('"%s"' % f.hex() for f in F)),
    P('''One rule survives out of 258, and `0x31` is a polynomial that many sensors really use. How sure can you be? A wrong rule fits one frame by luck once in 256 times. For three different frames that is 1 in 16.8 million, and even after 258 attempts the risk of a false match stays around 1 in 65,000. With a single recording, on the other hand, you should *expect* about one rule to fit by accident. **More recordings beat more cleverness.**'''),
    TABLE(['Check', 'Size', 'Finds', 'Misses'], [
        ['Parity', '1 bit', 'any single wrong bit', 'any two'],
        ['Sum of bytes', '8 bits', 'most single errors', 'two bytes swapped; errors that cancel'],
        ['XOR of bytes', '8 bits', 'any single wrong bit', 'the same bit wrong in two bytes'],
        ['CRC-8', '8 bits', 'every burst up to 8 bits long', '1 in 256 of the random rest'],
        ['CRC-24, CRC-32', '24 or 32 bits', 'bursts of that length', 'almost nothing by accident'],
        ['MAC with a key', '32 bits and more', 'accidents **and forgery**', 'replay, unless a counter is included'],
    ], 'What a check value is worth'),
    P('''Only the last row is a security mechanism. [Hashing and MACs](#crypto-hashing/macs) explains why. Our sensor has a CRC, so it can detect noise, and anybody could invent a perfectly valid message for it. For a thermometer that is a sensible choice. For a door sensor in an alarm system it would be a finding.'''),

    H2('Repeats, and what to do with them', 'repeats'),
    P('''The sensor sends everything three times. It has no receiver, so it can never learn whether a message arrived, and repeating is the only help it has. You can use the repeats in two ways. Simply demand that two of them agree. Or, if all are damaged, let them **vote**, bit by bit:'''),
    RUN('''
    import random

    random.seed(12)
    truth = "0010101010010000110101100011000000000000"

    def damage(bits, chance):
        return "".join(b if random.random() > chance else "10"[int(b)] for b in bits)

    def vote(copies):
        return "".join("1" if sum(c[i] == "1" for c in copies) * 2 > len(copies) else "0" for i in range(len(copies[0])))

    trials = 2000
    for chance in (0.01, 0.03, 0.10):
        single = sum(damage(truth, chance) == truth for _ in range(trials)) / trials
        voted = sum(vote([damage(truth, chance) for _ in range(3)]) == truth for _ in range(trials)) / trials
        print(f"{chance:4.0%} of the bits wrong: one copy intact {single:4.0%}, after voting {voted:4.0%}")
    '''),
    P('''Voting is a tiny **error-correcting code**, and an inefficient one: three times the airtime. [Codes](#codes/repair) is the home of error correction. Better codes reach the same with less. Wi-Fi’s coding rate of 5/6 adds one check bit to every five data bits. Bluetooth’s long-range mode uses [eight symbols for a bit](#ble/ble-phy). The bargain is always the same: more airtime, more reach.
    A voted frame that passes the CRC is good evidence. A voted frame without any check is a guess with a nice procedure, so say in your report which one you had.'''),

    H2('`rtl_433 -A` and other analysers: let the tools help', 'tools'),
    P('''You now understand what the automatic tools do, and that makes their output readable. `rtl_433` can analyse unknown pulses and suggest a decoder:'''),
    CMD('rtl_433 -A', 'net-rf', 'brew:rtl_433', 'Analyse the pulses of an unknown sensor: list the lengths, guess the line code and suggest a decoder.', 'rtl_433 -A [-f FREQ] [-r FILE] [-X SPEC]',
        ['For each burst, `-A` prints a histogram of pulse and gap lengths, a guess at the modulation and a decoder specification to try. It works live or on a recording with `-r`. Give the specification back with `-X`, and the messages are printed as hex.', '**Platform.** macOS, Linux and Windows.'],
        flags=[('-A', 'analyse the pulses'), ('-r FILE', 'read a recording such as `sensor_433.92M_250k.cu8`; the name tells it frequency and rate'), ('-X SPEC', 'a decoder of your own'), ('-S unknown', 'save signals that no decoder recognised')],
        examples=[('ex', 'Analyse a recording', 'rtl_433 -A -r sensor_433.92M_250k.cu8'), ('ex', 'Decode this chapter’s sensor', "rtl_433 -X 'n=mystery,m=OOK_PWM,s=250,l=750,r=3000,bits=40' -f 433.92M")],
        gotchas=['The guess is only a guess, above all for short bursts and weak signals.', '`-S unknown` also saves your neighbours’ signals. Work with a weak antenna close to your own sensor, and delete what is not yours.'],
        notes=['Receive only. Use it on your own devices.'], see=['rtl_433', 'rtl_sdr'], tags=['sdr', '433mhz', 'sensor', 'reverse engineering', 'rf']),
    ANAT('A decoder in one line', [('n=mystery', 'a name for the output'), ('m=OOK_PWM', 'modulation and line code: jobs 1 and 3'), ('s=250,l=750', 'short and long pulse in µs: job 2'), ('r=3000', 'a gap longer than this ends the message'), ('bits=40', 'accept only messages of this size')]),
    P('''Each part is one of the four jobs. **Universal Radio Hacker** and **Inspectrum** are two free programs with a graphical view for the same work: you see the waveform, mark a symbol with the mouse and read its length. They are pleasant for a first look. For evidence, keep the recording and the script.'''),
    CALLOUT('try', 'Use the documentation that the device had to publish', 'Radio devices sold in the United States carry an **FCC ID** on the label. Look it up in the FCC’s public database, and you often find the exact frequency, the modulation, test plots and photographs of the inside. Two minutes there can save an evening of guessing. Then compare what the documents say with what you measure.'),

    H2('Security: what a listener learns, and what a sender could do', 'security'),
    P('''Simple one-way devices sit at the bottom of a ladder. Knowing the rungs lets you judge a product from a few recordings, without attacking anything:'''),
    TABLE(['Design', 'What two recordings of the same button show', 'Consequence'], [
        ['**Fixed code**', 'identical bits', 'whoever records it once has all there is to know; a copy would be accepted'],
        ['**Fixed code with a checksum**', 'identical bits', 'the same: a checksum has no secret'],
        ['**Rolling code**', 'a part that is different each time, and an ID that stays', 'a counter is mixed with a secret key; an old recording is refused, because its counter has been used'],
        ['**Challenge and response**', 'traffic in *both* directions, all of it different', 'the lock asks a new question every time; an old answer is worthless'],
        ['**Encrypted and authenticated**', 'a visible counter and random-looking bytes', 'as later in [LoRaWAN](#lora/protect) or [Zigbee](#lowpower/zigbee): judge the key handling'],
    ], 'The ladder from fixed code to authenticated messages'),
    P('''Sending a recorded message again is called **replay**, and doing it to a device that is not yours is an attack, not an experiment. For a written assessment you do not need it. Two recordings of *your own* remote control that turn out identical are enough to write: “The remote uses a fixed code. A recording of one use would contain everything needed to repeat it.”
    A rolling code is not magic either. The receiver must accept a counter that is slightly ahead, in case you pressed the button in your pocket. The quality depends on the cipher, on how large that window is and on how new remotes are taught in. These are questions to ask the manufacturer.'''),
    H3('Privacy without any decoding', 'privacy'),
    P('''Even a fully encrypted device says something. *When* it sends shows when a door opens. *How strong* it is shows roughly where it stands. An unchanging ID lets somebody recognise it tomorrow. Tyre pressure sensors are the well-known example: each wheel announces a fixed number for the benefit of the car, and any receiver at the roadside could count the same car twice. Write such observations down as findings about **metadata**. They are real, and encryption does not remove them.'''),

    H2('A recipe for the unknown device', 'recipe'),
    OL('Confirm that the device is yours, and write down its label and FCC ID or CE marking.',
       'Look at the band. Find its frequency by making it send: warm the sensor, press the button.',
       'Record with fixed gain. Take one file for each state, and name each file after what the device showed.',
       'Decide which modulation it is: does the strength change, or the frequency?',
       'Sort the lengths. Name the symbols.',
       'Decode with the most likely line code. Count the bits: is it a multiple of 8?',
       'Compare the repeats, then the recordings. Mark constant, slow, fast and check bits.',
       'Change one thing at a time. Record again.',
       'Find the check rule, and test it on recordings that you did not use to find it.',
       'Write the format down with its uncertainties, so that somebody else can repeat it.'),
    P('''Step 9 is the scientific one. A rule that explains the data from which it was made has proved little. A rule that predicts *new* data has earned your trust.'''),

    H2('Practice', 'practice'),
    fixture('sensor_pulses.json'),
    EX('sdr-signals-ex-pwm', 'Decode pulse widths', 'py',
       '''Write `decode_pwm(lengths, reset=3000)`. The list holds on and off times in microseconds, starting with on. An on time below 500 is a `1`, any other is a `0`. An off time above `reset` ends a message. Return a list of bit strings.''',
       '''
       def decode_pwm(lengths, reset=3000):
           messages, bits = [], ""
           for k in range(0, len(lengths), 2):
               bits += "1" if lengths[k] < 500 else "0"
               if k + 1 < len(lengths) and lengths[k + 1] > reset:
                   messages.append(bits)
                   bits = ""
           if bits:
               messages.append(bits)
           return messages
       ''',
       hints=['Step through the list in twos: the on time and the off time that follows.', 'Do not forget a last message that has no long gap after it.'],
       why='The three repeats of the sensor come out as three strings, ready to be compared.',
       starter='def decode_pwm(lengths, reset=3000):\n    return ["".join("1" if x < 500 else "0" for x in lengths)]',
       check='''
       assert decode_pwm([250, 750, 750, 250, 260, 4000, 740, 250]) == ["101", "0"]
       assert decode_pwm([250, 750]) == ["1"] and decode_pwm([]) == []
       _r = decode_pwm(%s)
       assert len(_r) == 3 and _r[0] == _r[1] == _r[2] and len(_r[0]) == 40
       ''' % json.dumps(REC[0]['us'])),
    EX('sdr-signals-ex-fields', 'Read the frame', 'py',
       '''Write `read(frame)` for the five bytes of the sensor. Return `None` if the length is not 5 or the CRC-8 (polynomial `0x31`, start 0) over the first four bytes does not match the fifth. Otherwise return `(ident, celsius, humidity)`. The temperature is the low 4 bits of byte 1 and all of byte 2: a signed 12-bit number in tenths.''',
       '''
       def read(frame):
           if len(frame) != 5:
               return None
           reg = 0
           for byte in frame[:4]:
               reg ^= byte
               for _ in range(8):
                   reg = (reg << 1 ^ 0x31) & 0xFF if reg & 0x80 else reg << 1
           if reg != frame[4]:
               return None
           raw = (frame[1] & 15) << 8 | frame[2]
           if raw & 0x800:
               raw -= 0x1000
           return frame[0], raw / 10, frame[3]
       ''',
       hints=['If bit 11 is set, the number is negative: subtract 4096.', 'Check first and interpret afterwards.'],
       why='A thermometer that never saw frost would hide the sign bug until winter. Test the case that you have not seen yet.',
       starter='def read(frame):\n    return frame[0], ((frame[1] & 15) << 8 | frame[2]) / 10, frame[3]',
       check='''
       _f = [%s]
       assert read(bytes.fromhex(_f[0])) == (42, 21.4, 48)
       assert read(bytes.fromhex(_f[2])) == (42, -3.5, 61)
       _bad = bytearray.fromhex(_f[0]); _bad[2] ^= 1
       assert read(bytes(_bad)) is None and read(b"") is None
       ''' % ', '.join('"%s"' % f.hex() for f in F)),
    EX('sdr-signals-ex-manchester', 'Undo Manchester', 'py',
       '''Write `manchester(halves)` for a string of half-bits. `"01"` is 1 and `"10"` is 0, the convention of old Ethernet. Return the bits. Raise `ValueError` for an odd length or for the pairs `"00"` and `"11"`, which never occur in a good signal.''',
       '''
       def manchester(halves):
           if len(halves) % 2:
               raise ValueError("odd number of half-bits")
           table = {"01": "1", "10": "0"}
           out = ""
           for i in range(0, len(halves), 2):
               pair = halves[i:i + 2]
               if pair not in table:
                   raise ValueError("no change in the middle of a bit")
               out += table[pair]
           return out
       ''',
       hints=['Cut the string into pairs and look each one up.'],
       why='The forbidden pairs are useful. If they appear everywhere, you started half a bit too late.',
       starter='def manchester(halves):\n    return halves[::2]',
       check='''
       assert manchester("0110") == "10" and manchester("") == ""
       assert manchester("01" * 4 + "10" * 4) == "11110000"
       for _bad in ("0", "0011", "0100"):
           try:
               manchester(_bad)
           except ValueError:
               continue
           raise AssertionError("Reject " + _bad)
       '''),
    EX('sdr-signals-ex-verdict', 'Judge a remote control', 'think',
       '''You record your own garage remote five times, one press each. All five messages have 24 bits and are identical. The box says “secure digital code”. Write two or three sentences for a report: what you observed, what follows from it, and what you did not test.''',
       '''Observed: five presses of the owner’s remote produced five identical 24-bit messages at 433.92 MHz. No part changed between presses. It follows that the message contains no counter and no answer to a question, so one recording holds everything that the remote sends. This contradicts the usual meaning of “secure”.
Not tested: whether the door accepts a repeated message. No transmission was made. Recommended: ask the maker for a receiver with rolling codes or two-way authentication, and use the mechanical lock meanwhile.''',
       hints=['Separate the observation from the consequence.', 'Is it necessary to send anything in order to reach the conclusion?'],
       why='The conclusion follows from five recordings. A replay would add risk and hardly any information.'),
    CHECK('sdr-signals-checkpoint', 'From wave to meaning',
          Q('The strength of a signal is constant, and the pointer turns one way and then the other. What is it?', [('OOK', False), ('FSK', True), ('Manchester', False)], 'Two directions of rotation are two frequencies.'),
          Q('Why does a line code matter?', [('It keeps the receiver in step when the data contains long runs', True), ('It encrypts the data', False), ('It raises the transmit power', False)], 'Without changes there is no clock.'),
          Q('You counted 39 symbols before the long gap. What now?', [('Add a zero at the end', False), ('Check the first and last pulse: one symbol was probably lost', True), ('The message has 39 bits; carry on', False)], '40 would be five whole bytes.'),
          Q('A CRC rule fits your only recording. How good is that?', [('Proof', False), ('Weak: with a few hundred rules tried, one match by luck is expected', True), ('Impossible', False)], 'Test it on other recordings.'),
          Q('Bytes look random, but the standard says that they are whitened. Are they encrypted?', [('Yes', False), ('No: the sequence is public', True)], 'Whitening has no secret.'),
          Q('Two recordings of your remote differ in 32 bits and share a 28-bit ID. What does that suggest?', [('A rolling code: a counter mixed with a key', True), ('A fixed code', False), ('Interference', False)], 'Something changes at every press while the identity stays.')),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('''You decoded a device without documentation, and you know how much to trust the result. Next: [RF Decoding and Spectrum Measurements](#sdr-decode) applies the same four jobs to signals that *do* have a published standard: FM radio, aircraft and known sensors.'''),
]

CHAPTER = chapter('sdr-signals', 'Signals and Line Codes: From Samples to Bits',
                  'Demodulate OOK and FSK, find the timing, undo PWM, PPM and Manchester, and work out the frame format and checksum of an unknown sensor',
                  'sdr-basics', 95,
                  ['Recognise OOK, FSK, PSK, chirp and OFDM signals', 'Turn samples into pulse lengths, and pulse lengths into symbols', 'Explain why line codes exist and undo four of them', 'Find fields and a check rule by comparing recordings', 'Tell fixed codes, rolling codes and authenticated messages apart from recordings'],
                  blocks, [('symbol', 'the smallest unit a sender puts on the air; it may carry one bit or several'), ('threshold', 'the level that separates “on” from “off”'), ('hysteresis', 'using two thresholds so that noise cannot switch the result back and forth'), ('line code', 'a rule that turns bits into patterns with regular changes'),
                           ('PWM', 'pulse-width modulation as a line code: the length of the pulse is the bit'), ('Manchester code', 'a line code with a change in the middle of every bit'), ('NRZ', 'non-return to zero: the level is the bit'), ('sync word', 'a fixed pattern that marks the start of the data'),
                           ('whitening', 'XOR with a public pseudo-random sequence to avoid long runs'), ('CRC-8', 'an 8-bit remainder used as a check value'), ('replay', 'sending a recorded message again'), ('rolling code', 'a remote-control design in which every message is different, made from a counter and a key'), ('FCC ID', 'the number that identifies a radio product in the public database of the US regulator')],
                  part='rf', file='92c5-sdr-signals.gm',
                  needs=['sdr-basics', 'codes', 'crypto-hashing'],
                  summary=[
                      'Four jobs sit between a wave and a number: demodulate, find the timing, undo the line code, and read the frame.',
                      'OOK carries the bits in the strength of the wave. FSK carries them in two frequencies. A preamble lets the receiver find the rhythm, and a sync word says where the data begin.',
                      'A line code makes sure that something changes often enough to keep the clocks together. NRZ, PWM, PPM and Manchester are the four families most devices use.',
                      'Fields and a check rule are found by changing one thing and seeing which bits follow. A rule that fits one recording may have fitted by luck. More recordings beat more cleverness.',
                      'Two recordings of the same button show whether a remote uses a fixed code, a rolling code, or authenticated messages. Replay against a device that is not yours is an attack, not an experiment.',
                  ])
