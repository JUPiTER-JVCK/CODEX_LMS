from rf import *

# Part "RF & Wireless Instruments", chapter 7 of 10. Fixtures: adsb_frames.json, adsb_position.json, rtl433_lab.jsonl, rtl_power_433.csv. Labs: rfadsb, rfsweep.
FR = data('adsb_frames.json')['frames']
ROWS = lines('rtl433_lab.jsonl')
G, B = FR[0]['frame'], FR[3]['frame']
POS = data('adsb_position.json')

blocks = [
    P('''[Signals and Line Codes](#sdr-signals) decoded a device with no published format, and said how much to trust the result. A decoder prints “LAB101”. Did an aircraft send that, or did noise happen to look like a letter? A decoder will usually print *something*. Your job is to decide what deserves belief.
    You will follow FM radio from the wave to the loudspeaker, take an aircraft frame apart until it gives a position on the map, clean the output of a sensor receiver, and measure whether a transmitter is drifting. [Signals and Line Codes](#sdr-signals) showed how to get from samples to bits; here the formats are published, so every step can be checked against a standard. The method is the same each time: a decoded value becomes evidence only after a check that it could have failed.'''),
    permission('**In this chapter:** aircraft position broadcasts, FM radio and sensors you own. **Not in this chapter:** mobile phones, cordless phones, pagers, police or other private radio, and anybody else’s devices.'),
    no_hardware('Aircraft addresses, callsigns and sensor readings are all invented.'),

    H2('From waves to a claim', 'chain'),
    ASCII('''
      samples ──▶ ⟪b:demodulate⟫ ──▶ bits ──▶ ⟪b:frame⟫ ──▶ ⟪g:check⟫ ──▶ fields ──▶ ⟪y:claim⟫
                  ⟪d:FM, OOK, PPM⟫                       ⟪d:CRC⟫
                                                    │
                                                    └──▶ ⟪r:discard⟫
    '''),
    TABLE(['Signal', 'How bits become radio', 'What can be checked'], [
        ['FM broadcast', 'the frequency follows the sound', 'you can hear whether it is right'],
        ['ADS-B, 1090 MHz', 'PPM: a pulse early or late in each time slot', 'a 24-bit CRC in every frame'],
        ['Small sensors, 433, 868 or 915 MHz', 'often OOK: the carrier is switched on and off; or FSK, which switches between two frequencies', 'depends on the maker: a CRC, a checksum or nothing'],
    ], 'Three kinds of signal'),
    H2('FM radio, from antenna to loudspeaker', 'fm'),
    P('''Start with a signal where your ears are the test equipment. In **frequency modulation**, the sound pushes the carrier up and down in frequency. A loud sound pushes further, and a high note pushes more often. A broadcast station swings up to 75 kHz either way.'''),
    ASCII('''
      ⟪y:I/Q⟫ ──▶ ⟪b:shift to 0 Hz⟫ ──▶ ⟪b:filter 200 kHz⟫ ──▶ ⟪b:angle between samples⟫ ──▶ ⟪b:de-emphasis⟫ ──▶ ⟪b:keep 48 000 a second⟫ ──▶ ⟪g:sound⟫
              ⟪d:the station⟫      ⟪d:only this one⟫      ⟪d:= frequency = sound⟫       ⟪d:less treble⟫      ⟪d:for the sound card⟫
    '''),
    P('''You wrote the central step in [I and Q](#sdr-basics/iqmath). The new one is **de-emphasis**. FM noise grows with the pitch, so high notes suffer most. The transmitter therefore boosts the treble before sending, and the receiver turns it down again by the same amount, noise included. The strength of the boost is given as a time: **75 µs in the Americas and South Korea, 50 µs in most of the rest of the world**. `rtl_fm` has 75 µs built in [DS], so in Europe the sound comes out slightly dull. Nothing is broken.'''),
    H3('What else is hidden in the signal', 'mpx'),
    P('''Do not stop at 15 kHz, where the sound ends. The demodulated signal of a stereo station continues far above what you can hear:'''),
    ASCII('''
      strength
        │ ⟪b:██████████⟫        ⟪y:│⟫      ⟪g:▒▒▒▒▒▒▒▒▒▒⟫ ⟪g:▒▒▒▒▒▒▒▒▒▒⟫
        │ ⟪b:██████████⟫        ⟪y:│⟫      ⟪g:▒▒▒▒▒▒▒▒▒▒⟫ ⟪g:▒▒▒▒▒▒▒▒▒▒⟫      ⟪m:▓▓⟫
        └─────────────────────────────────────────────────────────▶ kHz
          0       15       19      23         38        53       57
          ⟪b:left + right⟫  ⟪y:pilot⟫        ⟪g:left − right⟫           ⟪m:RDS⟫
    '''),
    P('''An old mono radio plays only the first block and needs to know nothing about the rest. A stereo radio looks for the **pilot tone** at 19 kHz, doubles it to 38 kHz, uses that to bring the difference signal down, and adds and subtracts. Whoever designed this in the 1950s solved a problem that every protocol designer has: **extend the system without breaking the old receivers**. You will meet the same idea in the next chapter, [Wi-Fi](#wifi): a WPA3 transition network, and the unknown elements of a beacon that old clients skip.
    At 57 kHz, three times the pilot, sits **RDS**, a small data channel of 1187.5 bits per second with the station name, the traffic flag and the text on the display. It has blocks of 16 data bits and 10 check bits. You will meet that structure, data plus check, in every protocol of this part.'''),
    RUN('''
    import math

    RATE = 200_000
    def composite(n, left, right):                          # what an FM stereo encoder makes
        t = n / RATE
        return (left + right) / 2 + 0.1 * math.sin(2 * math.pi * 19_000 * t) + (left - right) / 2 * math.sin(2 * math.pi * 38_000 * t)

    # left plays 1000 Hz, right plays 3000 Hz
    N = 2000
    L = [math.sin(2 * math.pi * 1000 * n / RATE) for n in range(N)]
    R = [math.sin(2 * math.pi * 3000 * n / RATE) for n in range(N)]
    mpx = [composite(n, L[n], R[n]) for n in range(N)]

    def tone(signal, hz):                                   # how much of one frequency is inside?
        a = sum(v * math.cos(2 * math.pi * hz * n / RATE) for n, v in enumerate(signal))
        b = sum(v * math.sin(2 * math.pi * hz * n / RATE) for n, v in enumerate(signal))
        return 2 * math.hypot(a, b) / len(signal)

    difference = [2 * v * math.sin(2 * math.pi * 38_000 * n / RATE) for n, v in enumerate(mpx)]
    print("in the composite signal:")
    for hz in (1000, 3000, 19_000, 37_000, 41_000):
        print(f"  {hz:6} Hz  {tone(mpx, hz):.2f}")
    print("mono radio        1000 Hz", round(tone(mpx, 1000), 2), "  3000 Hz", round(tone(mpx, 3000), 2))
    left = [a + b for a, b in zip(mpx, difference)]
    print("stereo, left ear  1000 Hz", round(tone(left, 1000), 2), "  3000 Hz", round(tone(left, 3000), 2))
    '''),
    P('''In the mono signal both notes are present. After the sum, the left ear has only its own. The two channels were never sent separately, and arithmetic pulls them apart.'''),

    CMD('rtl_fm', 'net-rf', 'brew:librtlsdr', 'Receive and demodulate FM or AM, and write audio samples.', 'rtl_fm -f FREQ -M MODE [-s RATE] [-r AUDIO_RATE] [-g GAIN] -',
        ['Broadcast FM uses `-M wbfm`. The output is raw 16-bit audio without a header, so the player needs to be told the rate.', '**Platform.** macOS and Linux. The player differs: `aplay` on Linux, `play` from SoX on macOS.'],
        flags=[('-M wbfm', 'broadcast FM'), ('-s RATE', 'sample rate of the demodulator'), ('-r RATE', 'audio rate to write')],
        examples=[('ex', 'Listen on Linux', 'rtl_fm -f 100.1M -M wbfm -s 200k -r 48k - | aplay -r 48k -f S16_LE'), ('ex', 'Listen on macOS with SoX', 'rtl_fm -f 100.1M -M wbfm -s 200k -r 48k - | play -t raw -r 48k -e signed -b 16 -c 1 -')],
        gotchas=['Distortion near a strong station usually means too much gain. Lower it.'],
        notes=['Receive only. Use it for public broadcasts.'], see=['rtl_sdr', 'rtl_test'], tags=['sdr', 'rtl-sdr', 'fm', 'rf']),

    H2('ADS-B: an aircraft frame, digit by digit', 'adsb'),
    P('''Aircraft broadcast their identity and position on 1090 MHz for anybody to receive. The system is **ADS-B**, Automatic Dependent Surveillance–Broadcast, carried in **Mode S** frames from the aircraft transponder. This is an invented identification frame of 112 bits, or 28 hex digits:'''),
    ANAT('A DF17 identification frame', [(G[:2], 'format 17, an ADS-B message, plus the capability'), (G[2:8], 'the 24-bit aircraft address'), (G[8:22], 'the message: type 4, then eight characters of 6 bits, “LAB101”'), (G[22:], 'CRC-24 over everything before it')]),
    WIDGET('rfadsb', frames=[f['frame'] for f in FR]),
    P('''Flip bit 45 of frame 1. The callsign changes to another name that looks fine. Without the CRC you would report an aircraft that does not exist. Now flip a bit in the CRC itself, 100 for example. All the fields are correct and the frame is still rejected, because you cannot know *which* bit is wrong.'''),
    H3('How it looks on the air', 'modes'),
    P('''A frame lasts only 120 µs. It begins with a **preamble** of four pulses, 0.5 µs each, that start 0, 1.0, 3.5 and 4.5 µs after the beginning. The strange spacing is chosen because no data looks like that. Then come 112 bits, one per microsecond. In each microsecond the pulse is in the *first* half for a 1 and in the *second* half for a 0:'''),
    ASCII('''
      µs  0    1    2    3    4    5    6    7    8    9    10   11   12
          ⟪y:█⟫    ⟪y:█⟫            ⟪y:█⟫    ⟪y:█⟫                 ⟪b:█⟫      ⟪b:█⟫    ⟪b:█⟫      ⟪b:█⟫
          ⟪d:└── preamble, 8 µs ────────────────────┘⟫└ ⟪b:1⟫ ─┘└ ⟪b:0⟫ ─┘└ ⟪b:0⟫ ─┘└ ⟪b:0⟫ ─┘ ...

      ⟪d:the first five bits 1 0 0 0 1 are the number 17⟫
    '''),
    P('''You know this as a [line code](#sdr-signals/linecodes) with a change in the middle of every bit, so the receiver always has a clock. It also explains the sample rate. A pulse lasts half a microsecond, so you need at least 2 million samples a second to see it at all, and `dump1090` traditionally uses exactly 2 MS/s. There is no “one bit, many samples” luxury here. That is why a strong, clean signal matters so much for this decoder.'''),
    RUN('''
    PREAMBLE = [1, 0, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0]              # half microseconds

    def to_air(frame):
        half = list(PREAMBLE)
        for bit in f"{int(frame, 16):0112b}":
            half += [1, 0] if bit == "1" else [0, 1]
        return half

    def from_air(strength):
        for start in range(len(strength) - 239):
            window = strength[start:start + 16]
            high = [v for v, p in zip(window, PREAMBLE) if p]
            low = [v for v, p in zip(window, PREAMBLE) if not p]
            if min(high) > 2 * max(low):                                    # looks like a preamble
                data = strength[start + 16:start + 240]
                bits = "".join("1" if a > b else "0" for a, b in zip(data[::2], data[1::2]))
                return start, f"{int(bits, 2):028X}"

    import random
    random.seed(1090)
    air = [abs(random.gauss(0, .05)) for _ in range(37)] + [v * .8 + abs(random.gauss(0, .05)) for v in to_air("%s")]
    print(from_air(air))
    ''' % G),
    H3('What the type code says', 'types'),
    P('''The first five bits of the frame are the **downlink format**. 17 is ADS-B. The first five bits of the *message* are the **type code**, and it decides how to read the other 51:'''),
    TABLE(['Type code', 'Message', 'You learn'], [
        ['1 to 4', 'identification', 'callsign and a rough size class'],
        ['5 to 8', 'position on the ground', 'position, ground speed and direction'],
        ['9 to 18', 'position in the air', 'barometric altitude and position'],
        ['19', 'velocity', 'speed, direction, climb rate'],
        ['20 to 22', 'position in the air', 'satellite altitude and position'],
        ['28, 29, 31', 'status', 'emergency code, target altitude, equipment version'],
    ], 'ADS-B messages by type code'),
    P('''Other downlink formats come from the same transponders but answer the questions of a radar on the ground. DF 4 and 5 carry altitude and squawk code, DF 11 announces the address, and DF 20 and 21 carry longer answers. In several of them the last 24 bits are the check value XORed with the **aircraft’s address**. A receiver cannot verify such a frame alone. It calculates the remainder and gets an address, and then has to ask whether that address has been seen before in a frame of its own. Every random 56-bit pattern produces *some* address, so a list of aircraft built only from such frames contains ghosts. This is another case of “the decoder will always print something”.'''),

    P('''A CRC is the remainder of a long division in which subtraction is XOR. If you divide the **whole** frame, remainder included, a good frame leaves zero:'''),
    RUN('''
    def remainder(frame):
        reg = 0
        for byte in bytes.fromhex(frame):
            reg ^= byte << 16
            for _ in range(8):
                reg <<= 1
                if reg & 0x1000000:
                    reg ^= 0x1FFF409
        return reg

    print(f"{remainder('%s'):06X}")
    print(f"{remainder('%s'):06X}")
    ''' % (G, B)),
    P('''The first is intact and the second has one flipped bit. A CRC finds accidents. It is no protection against a person, because anybody can compute a correct one. ADS-B has no signature, so a good CRC means “arrived as sent”, not “sent by that aircraft”. [Hashing and MACs](#crypto-hashing) explains the difference.'''),
    H3('Where is it? Altitude and position', 'cpr'),
    P('''A position message must fit latitude and longitude into 34 bits. Written plainly, 17 bits for the whole circle of the earth would give steps of about 300 metres, which is too rough. **Compact position reporting** (CPR) uses a trick. It divides the earth into zones and sends only the position *inside* the zone, precisely, without saying which zone. It does that in two slightly different ways, 60 zones and 59 zones around the earth, alternating between an **even** and an **odd** message. Only one place on earth fits both.'''),
    ASCII('''
      even zones   ├────6.00°────┼────6.00°────┼────6.00°────┼────6.00°────┤
                        ⟪y:▲ here,⟫     ⟪d:▲⟫             ⟪d:▲⟫             ⟪d:▲⟫
      odd zones    ├────6.10°─────┼────6.10°─────┼────6.10°─────┼────6.10°─────┤
                        ⟪y:▲ here,⟫      ⟪d:▲⟫              ⟪d:▲⟫              ⟪d:▲⟫

                   ⟪d:the two rows of possible places coincide only once⟫
    '''),
    P('''It is the same idea as an old puzzle: a number leaves remainder 3 when divided by 5 and remainder 5 when divided by 7; which number is it? The lab file holds such a pair from an aircraft that does not exist, over the open Atlantic:'''),
    RUN('''
    import math

    def fields(frame):
        me = int(frame, 16) >> 24 & (1 << 56) - 1
        return me >> 51, me >> 36 & 0xFFF, me >> 34 & 1, (me >> 17 & 0x1FFFF) / 131072, (me & 0x1FFFF) / 131072

    def zones(lat):                                              # longitude zones become fewer towards the poles
        if abs(lat) >= 87:
            return 1
        a = 1 - math.cos(math.pi / 30)
        return math.floor(2 * math.pi / math.acos(1 - a / math.cos(math.radians(lat)) ** 2))

    def altitude(code):
        if not code >> 4 & 1:
            return None                                          # an older coding, not handled here
        return ((code >> 5) << 4 | code & 15) * 25 - 1000

    def position(even, odd):
        _, code, _, y0, x0 = fields(even)
        _, _, _, y1, x1 = fields(odd)
        j = math.floor(59 * y0 - 60 * y1 + 0.5)                  # which latitude zone fits both
        lat0, lat1 = 6 * (j %% 60 + y0), 360 / 59 * (j %% 59 + y1)
        lat0, lat1 = [v - 360 if v >= 270 else v for v in (lat0, lat1)]
        if zones(lat0) != zones(lat1):
            return None                                          # it crossed a zone border: wait for a new pair
        n = zones(lat0)
        m = math.floor(x0 * (n - 1) - x1 * n + 0.5)
        lon = 360 / n * (m %% n + x0)
        return round(lat0, 4), round(lon - 360 if lon >= 180 else lon, 4), altitude(code)

    print("type code", fields("%s")[0])
    print(position("%s", "%s"))
    print(position("8D40621D58C382D690C8AC2863A7", "8D40621D58C386435CC412692AD6"), "a published example")
    ''' % (POS['even'], POS['even'], POS['odd'])),
    P('''The invented aircraft was placed at 45.5 north, 29.25 west, 36,000 feet, and that is what comes back, to about five metres. The second line is a test pair published in the ADS-B literature, so the program is checked against a source outside this book. **Always test a decoder on known data before you believe it on unknown data.**
    The remaining danger is time. Between the two messages the aircraft moves. If they are more than about ten seconds apart, or if you pair messages of *different* aircraft, the arithmetic still returns a position, somewhere absurd. A good program therefore checks the address, the time and whether the jump since the last position is physically possible. That last test is not in any standard. It is common sense in code.'''),

    CMD('dump1090', 'net-rf', 'Linux or macOS build', 'Decode aircraft broadcasts on 1090 MHz from an RTL-SDR.', 'dump1090 [--interactive] [--raw]',
        ['Prints a live table of aircraft, or raw frames. Several versions exist under this name with different options, so write down which one you used.', '**Platform.** macOS and Linux, from a package or a source build.'],
        flags=[('--interactive', 'a live table'), ('--raw', 'only the frames, in hex')],
        examples=[('ex', 'A live table', 'dump1090 --interactive'), ('ex', 'Keep raw frames for your own decoder', 'dump1090 --raw > frames.txt')],
        gotchas=['Some versions repair one or two wrong bits. A repaired frame is weaker evidence: check the options of your version.'],
        notes=['Receive only. Rules on publishing what you receive differ by country.'], see=['rtl_test', 'rtl_sdr'], tags=['sdr', 'ads-b', 'rf']),

    H2('Cleaning `rtl_433` data: your sensor, the neighbour’s and a hot room', 'sensor'),
    P('''`rtl_433` recognises hundreds of small sensors and prints one JSON object for each message. Real output needs cleaning. The lab file contains your own sensor, `Lab-Thermo` number 42, every ten minutes, and three kinds of trouble.'''),
    fixture('rtl433_lab.jsonl'),
    RUN('''
    import json

    log = """
    %s
    """
    seen, kept = set(), []
    for line in log.strip().splitlines():
        row = json.loads(line)
        if (row["model"], row["id"]) != ("Lab-Thermo", 42):
            continue                      # not ours
        if row["time"] in seen:
            continue                      # the same message, decoded twice
        seen.add(row["time"])
        kept.append(row)

    for row in kept:
        print(row["time"][11:16], row["temperature_C"], "?" if row["temperature_C"] > 60 else "")
    ''' % '\n    '.join(json.dumps({k: r[k] for k in ('time', 'model', 'id', 'temperature_C')}) for r in ROWS[4:14])),
    P('''One reading says 85 degrees, between two that say about 21. The program marks it and keeps it. Deleting it silently would hide a fault, and reporting “the room reached 85 °C” would claim too much. 85.0 is also the value some digital thermometers give before their first measurement, which is worth checking in the sensor’s documentation.'''),
    CALLOUT('gotcha', 'What `mic` means here', 'In `rtl_433` output, `mic` names the **kind** of integrity check the decoder used, such as `CRC` or `CHECKSUM`. It is not a pass or fail flag, and messages that fail are normally not printed at all. So you cannot count failures from the JSON alone, and a sensor without `mic` was accepted with less evidence.'),
    H3('Is the sensor still alive?', 'gaps'),
    P('''Values are half of the information. The other half is **when** they arrive. A sensor that should report every ten minutes and is silent for half an hour has a problem, or your receiver has. Compare the times, and look at the battery flag and the signal level if they are given:'''),
    RUN("""
    import json
    from datetime import datetime, timedelta

    rows = [json.loads(line) for line in '''
    %s
    '''.strip().splitlines()]

    EXPECTED = timedelta(minutes=10)
    times = sorted({datetime.fromisoformat(r["time"]) for r in rows if r["id"] == 42})
    due = round((times[-1] - times[0]) / EXPECTED) + 1
    print(f"{len(times)} of {due} expected messages")
    for a, b in zip(times, times[1:]):
        if b - a > 1.5 * EXPECTED:
            print("gap", a.strftime("%%H:%%M"), "to", b.strftime("%%H:%%M"), "missing", round((b - a) / EXPECTED) - 1)
    """ % '\n    '.join(json.dumps({k: r[k] for k in ('time', 'id')}) for i, r in enumerate(ROWS) if not r['time'].endswith(('10:30:00', '10:40:00', '11:20:00')))),
    P('''For this example three of the messages were taken out of the log. A radio log should always contain such a line. “9 of 12 expected messages” tells the reader more about your setup than any adjective.'''),

    CMD('rtl_433', 'net-rf', 'brew:rtl_433', 'Decode small wireless sensors and print one JSON object for each message.', 'rtl_433 [-f FREQ] [-R PROTOCOL] [-F json] [-T SECONDS]',
        ['It listens on 433.92 MHz unless told otherwise; sensors elsewhere use 868 or 915 MHz. Limit it to your own model with `-R` and filter on your device ID straight away.', '**Platform.** macOS (`brew install rtl_433`), Linux and Windows.'],
        flags=[('-f FREQ', 'frequency'), ('-F json', 'one JSON object on each line'), ('-R NUMBER', 'enable only this decoder; `-R help` lists them'), ('-T SECONDS', 'stop after this time')],
        examples=[('pipe', 'Keep only your own sensor', "rtl_433 -f 433.92M -F json -T 600 | jq -c 'select(.model == \"Lab-Thermo\" and .id == 42)' > mine.jsonl")],
        gotchas=['Sensors repeat each message several times, so count distinct messages.', 'Many sensors choose a new ID when the battery is changed.'],
        notes=['Receive only. Neighbours’ sensors can reveal when somebody is at home: store your own IDs and nothing else.'], see=['rtl_power', 'jq'], tags=['sdr', '433mhz', 'sensor', 'json', 'rf']),

    H2('Frequency drift: is it drifting, or are you?', 'drift'),
    P('''Your sensor’s maker says 433.920 MHz. You hold its transmitter on for a test and sweep the band every ten minutes. The peak moves. But the receiver’s own clock is not perfect either. An error of 1 ppm at 433.92 MHz is 434 Hz.'''),
    WIDGET('rfsweep', csv=text('rtl_power_433.csv')),
    P('''The peak moves 8 kHz, about 18 ppm. A constant error in the receiver shifts all five peaks by the same amount, so it cannot explain movement. A receiver that is warming up could. Measure something with a known, steady frequency at the start and the end. If the reference stays and the sensor moves, the sensor is drifting.'''),
    P('''The arithmetic from the five rows, in the form in which you would put it into a report:'''),
    RUN('''
    peaks = [433_920_000, 433_922_000, 433_924_000, 433_926_000, 433_928_000]       # from the sweep
    minutes = [0, 10, 20, 30, 40]

    mean_x, mean_y = sum(minutes) / 5, sum(peaks) / 5
    slope = sum((x - mean_x) * (y - mean_y) for x, y in zip(minutes, peaks)) / sum((x - mean_x) ** 2 for x in minutes)
    print("movement:", peaks[-1] - peaks[0], "Hz =", round((peaks[-1] - peaks[0]) / 433.92, 1), "ppm")
    print("rate    :", round(slope), "Hz each minute")
    print("each peak is only known to", 1000 / 2, "Hz either way, because the step is 1 kHz")

    for ref_start, ref_end in ((0, 0), (0, 15)):               # a reference carrier, in ppm
        own = (peaks[-1] - peaks[0]) / 433.92 - (ref_end - ref_start)
        print(f"reference moved {ref_end - ref_start:2} ppm -> the sensor itself moved {own:.1f} ppm")
    '''),
    P('''In the second case most of the movement came from the receiver. The measurement of the sensor was the same, and the conclusion is the opposite. **A frequency without a reference is a comparison with an unknown clock.**
    The step size also limits the claim. The peak lies somewhere inside a bin of 1 kHz. Report “8 ± 1 kHz” and not “8000 Hz”.'''),

    CMD('rtl_power', 'net-rf', 'brew:librtlsdr', 'Sweep a range of frequencies and write signal levels as CSV.', 'rtl_power -f LOW:HIGH:STEP -i SECONDS [-e DURATION] [-g GAIN] FILE',
        ['Each row holds the date, the time, the lowest and highest frequency, the step, the number of samples and then one level in dB for each step.', '**Platform.** macOS and Linux.'],
        flags=[('-f LOW:HIGH:STEP', 'the range and the step'), ('-i SECONDS', 'average for this long'), ('-e DURATION', 'stop after this time, such as `10m`'), ('-g GAIN', 'fix the gain so that rows can be compared')],
        examples=[('ex', 'Survey a band for ten minutes', 'rtl_power -f 400M:450M:10k -i 10 -e 10m survey.csv'), ('ex', 'Look closely at one carrier', 'rtl_power -f 433.9M:433.96M:1k -g 20 -i 60 -e 1h drift.csv')],
        gotchas=['Levels are relative, not calibrated dBm.', 'A sweep hops from piece to piece, so it can miss a short message completely. Silence in a survey is weak evidence.'],
        notes=['Receive only.'], see=['rtl_test', 'rtl_433'], tags=['sdr', 'rtl-sdr', 'spectrum', 'rf']),

    H2('Levels are not distances', 'levels'),
    P('''Beginners love to turn signal strength into metres. The formula from [the link budget](#rf-physics/budget) can be reversed, and the result is almost always wrong indoors. A person walking past can change the level by 10 dB, and in free space that is a factor of about three in distance, at any frequency. Use levels for *comparison*: the same receiver, gain, antenna and place, before and after one change.
    What you can do is find a direction. With a directional antenna, or simply by holding the receiver close to your body and turning around, a signal has a clear minimum when you stand in its way. Walk, compare, repeat. That works for finding your own lost sensor, and it needs no formula.'''),
    TABLE(['Number', 'Unit', 'Can you compare it with other receivers?'], [
        ['Level in `rtl_power`', 'dB relative to the converter’s full scale', 'no'],
        ['`rssi` and `snr` in `rtl_433 -M level`', 'dB, relative', 'SNR roughly, RSSI no'],
        ['Antenna signal in Radiotap, the capture header a Wi-Fi radio adds', 'dBm by the chip’s own estimate', 'roughly, within several dB'],
        ['A calibrated spectrum analyser', 'dBm', 'yes, with its certificate'],
    ], 'Four numbers that look alike'),

    H2('Three questions for every decoded value', 'questions'),
    P('''This table sums up the chapter. It works for every decoder you will ever use, radio or not:'''),
    TABLE(['Question', 'Aircraft frame', 'Your sensor', 'FM radio'], [
        ['Could the check have failed?', 'yes: CRC-24', 'depends: `mic` names the kind of check', 'your ears'],
        ['Could another sender have made it?', 'yes: no signature', 'yes: a neighbour’s sensor of the same model', 'practically no'],
        ['Is the value possible?', 'compare speed and distance between positions', 'compare with the room and with the previous value', ''],
        ['What did you *not* receive?', 'aircraft below your horizon; frames that collided', 'gaps in the ten-minute rhythm', ''],
    ], 'From “it printed something” to evidence'),
    P('''The second row deserves respect. ADS-B has no authentication, and this has been discussed publicly for many years. Air traffic control therefore does not rely on it alone. It compares with radar and with the time of arrival at several ground stations. When you design a system that uses radio data, ask the same: **what would I notice if one message were invented?**'''),

    H2('Before you write it down', 'method'),
    OL('**Observe** the band first, and look for overload from strong transmitters.', '**Capture** with a fixed rate and gain. Record frequency, rate, gain, ppm and time, and hash the file.', '**Decode** and record the version of the decoder.', '**Interpret** only your own IDs or public broadcasts.', '**Validate** with the CRC, a second capture or a known reference.', '**Report** what you measured, how sure you are and what you could not rule out.'),
    fixture('adsb_frames.json'),
    fixture('rtl_power_433.csv'),

    H2('Practice', 'practice'),
    EX('sdr-decode-ex-crc', 'Accept or reject a frame', 'py',
       '''Write `crc24_ok(frame)`. Return `True` only for a 28-digit hex string whose remainder with the generator `0x1FFF409` is zero. Return `False` for other lengths and for text that is not hex.''',
       '''
       def crc24_ok(frame):
           if len(frame) != 28:
               return False
           try:
               data = bytes.fromhex(frame)
           except ValueError:
               return False
           if len(data) != 14:
               return False
           reg = 0
           for byte in data:
               reg ^= byte << 16
               for _ in range(8):
                   reg <<= 1
                   if reg & 0x1000000:
                       reg ^= 0x1FFF409
           return reg == 0
       ''',
       hints=['The division loop is in the example above.', '`bytes.fromhex` raises `ValueError` for bad digits, and it skips spaces, so check the number of bytes too.'],
       why='Input from a radio is untrusted input. Decide what to do with bad lengths and bad digits before you calculate anything.',
       starter='def crc24_ok(frame):\n    return len(frame) == 28',
       check='''
       assert crc24_ok("%s") and crc24_ok("%s")
       assert not crc24_ok("%s"), "One flipped bit must fail"
       assert not crc24_ok("8D") and not crc24_ok("Z" * 28) and not crc24_ok("00 " * 9 + "0")
       assert crc24_ok("8D4840D6202CC371C32CE0576098"), "A published test frame"
       ''' % (G, FR[1]['frame'], B)),
    EX('sdr-decode-ex-sensor', 'Keep your own, once', 'py',
       '''Write `mine(lines, model, ident)`. Each line is a JSON object. Return the rows whose `model` and `id` match, in order, keeping only the first row for each `time`. Skip lines that are not valid JSON.''',
       '''
       import json

       def mine(lines, model, ident):
           seen, out = set(), []
           for line in lines:
               try:
                   row = json.loads(line)
               except ValueError:
                   continue
               if row.get("model") != model or row.get("id") != ident or row["time"] in seen:
                   continue
               seen.add(row["time"])
               out.append(row)
           return out
       ''',
       hints=['Check the owner before you store anything about a row.', '`json.JSONDecodeError` is a kind of `ValueError`.'],
       why='Foreign IDs are dropped before anything else happens to them. That is a privacy decision as much as a technical one.',
       starter='import json\n\ndef mine(lines, model, ident):\n    return [json.loads(line) for line in lines]',
       check='''
       import json as _j
       _r = lambda t, m, i: _j.dumps({"time": t, "model": m, "id": i})
       _got = mine([_r("1", "A", 42), _r("1", "A", 42), "{broken", _r("2", "B", 42), _r("2", "A", 7), _r("3", "A", 42)], "A", 42)
       assert [x["time"] for x in _got] == ["1", "3"]
       '''),
    EX('sdr-decode-ex-altitude', 'Altitude from twelve bits', 'py',
       '''Write `altitude(frame)` for a 28-digit DF17 frame. Return the altitude in feet for type codes 9 to 18, and `None` for other types or if the Q bit is 0. The altitude field is the 12 bits after the first 8 bits of the message, and the message starts at bit 32. The Q bit is bit 4 of the field, counted from the right. Remove it, multiply the remaining 11-bit number by 25 and subtract 1000.''',
       '''
       def altitude(frame):
           message = int(frame, 16) >> 24 & (1 << 56) - 1
           if not 9 <= message >> 51 <= 18:
               return None
           code = message >> 36 & 0xFFF
           if not code >> 4 & 1:
               return None
           return ((code >> 5) << 4 | code & 15) * 25 - 1000
       ''',
       hints=['Shift the whole frame right by 24 to drop the CRC, then keep 56 bits.', 'Seven bits lie above the Q bit and four below it. Push them together.'],
       why='Bit surgery like this is daily work in protocol analysis. Test it on a frame whose answer you know.',
       starter='def altitude(frame):\n    return int(frame[10:13], 16) * 25 - 1000',
       check='''
       assert altitude("8D40621D58C382D690C8AC2863A7") == 38000, "The published example flies at 38000 feet"
       assert altitude("%s") == 36000
       assert altitude("%s") is None, "An identification frame has no altitude"
       ''' % (POS['even'], G)),
    EX('sdr-decode-ex-jump', 'Is the jump possible?', 'py',
       '''Write `plausible(a, b)`. Each point is `(seconds, latitude, longitude)`. Return `False` if the aircraft would have to fly faster than 400 metres per second between them, or if the time does not increase. One degree of latitude is 111,195 metres; one degree of longitude is that times the cosine of the mean latitude.''',
       '''
       import math

       def plausible(a, b):
           seconds = b[0] - a[0]
           if seconds <= 0:
               return False
           north = (b[1] - a[1]) * 111_195
           east = (b[2] - a[2]) * 111_195 * math.cos(math.radians((a[1] + b[1]) / 2))
           return math.hypot(north, east) / seconds <= 400
       ''',
       hints=['Pythagoras is good enough for a few kilometres.', 'Convert degrees to radians before you use the cosine.'],
       why='A wrong pair of messages gives a precise position in the wrong place. Physics catches what the CRC cannot.',
       starter='def plausible(a, b):\n    return True',
       check='''
       assert plausible((0, 45.5, -29.25), (10, 45.52, -29.25))
       assert not plausible((0, 45.5, -29.25), (10, 45.6, -29.25)), "11 km in 10 seconds"
       assert plausible((0, 60.0, 0.0), (10, 60.0, 0.05)) and not plausible((0, 0.0, 0.0), (10, 0.0, 0.05))
       assert not plausible((5, 45, 0), (5, 45, 0))
       '''),

    EX('sdr-decode-ex-peak', 'Read a sweep', 'py',
       '''Write `peak_hz(row)` for one `rtl_power` line: date, time, low, high, step, samples, then the levels. Return the frequency of the strongest level as a whole number.''',
       '''
       def peak_hz(row):
           cells = [c.strip() for c in row.split(",")]
           low, step = float(cells[2]), float(cells[4])
           levels = [float(c) for c in cells[6:]]
           return round(low + step * levels.index(max(levels)))
       ''',
       hints=['The levels start at the seventh column.', 'They are negative, so the strongest is the one nearest zero.'],
       why='A result can be no finer than the step. With 1 kHz steps, do not report hertz.',
       starter='def peak_hz(row):\n    return 0',
       check='''
       assert peak_hz("2026-12-01, 12:00:00, 433900000, 433904000, 1000.00, 32, -50, -48.5, -12.25, -49") == 433902000
       assert peak_hz("d, t, 100, 103, 1, 1, -1.0, -2.0, -3.0") == 100
       '''),
    CHECK('sdr-decode-checkpoint', 'Decode and doubt',
          Q('A frame has a correct CRC. What does that show?', [('The named aircraft sent it', False), ('It probably arrived without accidental errors', True), ('It is encrypted', False)], 'Anybody can compute a CRC.'),
          Q('In rtl_433 output, what does `"mic": "CRC"` say?', [('The message failed its CRC', False), ('The decoder used a CRC to check this kind of message', True), ('A microphone was on', False)], 'It names the kind of check.'),
          Q('A receiver reads 1 ppm high at 433.92 MHz. How large is the error?', [('About 434 Hz', True), ('About 43 kHz', False), ('1 Hz', False)], '433.92 million divided by one million.'),
          Q('Two correct position messages give a place in the wrong ocean. What went wrong most probably?', [('The CRC', False), ('They came from different aircraft or were too far apart in time', True), ('The altitude was too high', False)], 'CPR arithmetic always returns some position.'),
          Q('Why does an old mono radio still play a stereo station correctly?', [('The sum of both channels stays where mono radios expect the sound', True), ('Stereo stations send two carriers', False), ('It cannot', False)], 'The extension was placed above the audible range.'),
          Q('A frame format mixes the aircraft address into the check value. What can a receiver say about one such frame alone?', [('It is intact', False), ('Very little: any random pattern gives some address', True), ('It is encrypted', False)], 'The address must be confirmed by another frame.'),
          Q('Five peaks move by 8 kHz. Why does a constant receiver error not explain it?', [('It would move all five equally', True), ('Receivers have no error', False), ('8 kHz is too small to see', False)], 'A constant offset cancels when you subtract.')),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('''You have turned samples into fields and fields into cautious claims. Until now you worked out every bit from the signal. From here on a chip does the receiving and hands you finished frames, and the question is what they reveal. Next: [Wi-Fi: 802.11 and Its Security](#wifi) begins with the network you use every day, and asks who may join it and what protects the data in the air.'''),
]

CHAPTER = chapter('sdr-decode', 'RF Decoding and Spectrum Measurements',
                  'Follow FM stereo, decode and check aircraft positions, clean sensor data, measure drift against receiver error, and report what the evidence supports',
                  'sdr-signals', 130,
                  ['Explain how FM stereo carries sound, a pilot and data', 'Follow a signal from samples to a checked field', 'Decode altitude and position of an ADS-B aircraft, and test whether they are possible', 'Verify a Mode S frame with CRC-24, and say what a CRC cannot prove', 'Separate your own sensor from repeats, foreign devices and implausible values', 'Tell transmitter drift from receiver error'],
                  blocks, [('demodulate', 'recover the information from a radio signal'), ('PPM (modulation)', 'pulse-position modulation: a bit is shown by when a pulse occurs; not the same as ppm, parts per million'), ('OOK', 'on-off keying: bits are shown by switching the carrier on and off'), ('FSK', 'frequency-shift keying: bits are shown by switching between frequencies'),
                           ('ADS-B', 'the system in which aircraft broadcast identity and position'), ('DF17', 'downlink format 17: the ADS-B message type of Mode S'), ('ICAO address', 'the 24-bit address of an aircraft transponder'), ('CRC-24', 'a 24-bit remainder used to detect accidental errors'), ('de-emphasis', 'turning down the treble that an FM transmitter boosted'), ('pilot tone', 'the 19 kHz tone that marks a stereo FM signal'), ('RDS', 'a small data channel inside an FM broadcast'), ('type code', 'the five bits that say what an ADS-B message contains'), ('CPR', 'compact position reporting: a position inside a zone, sent in two ways'), ('drift (radio)', 'a slow change in the frequency of a transmitter or receiver')],
                  part='rf', file='92d-sdr-decode.gm',
                  needs=['sdr-signals', 'sdr-basics', 'codes'],
                  summary=[
                      'A decoder will usually print something. A decoded value becomes evidence only after a check that it could have failed.',
                      'FM radio carries the sound in the frequency of the carrier. Stereo hides a difference signal above what you can hear, and an old mono radio still plays the sum.',
                      'An ADS-B frame carries a 24-bit CRC. Type codes 1 to 4 are identification and give the callsign and a rough size class. Type codes 5 to 18 and 20 to 22 carry position. Type code 19 is velocity, and type codes 28, 29 and 31 are status. A good CRC means the frame arrived as sent, not that the named aircraft sent it. Compact position reporting needs an even message and an odd one, close in time and from the same aircraft.',
                      'rtl_433 prints one JSON object for each message. Keep your own sensor, count repeats once, and treat a gap in the ten-minute rhythm as a finding. A peak that moves may be the transmitter or the receiver: a frequency without a reference is a comparison with an unknown clock.',
                      'Levels are for comparison, not for turning into metres. Ask of every decoded value whether the check could have failed, whether another sender could have made it, and whether the value is possible.',
                  ])
