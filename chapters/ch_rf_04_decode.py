from rf import *

# Part "RF & Wireless Instruments", chapter 4 of 6. Fixtures: adsb_frames.json, rtl433_lab.jsonl, rtl_power_433.csv. Labs: rfadsb, rfsweep.
FR = data('adsb_frames.json')['frames']
ROWS = lines('rtl433_lab.jsonl')
G, B = FR[0]['frame'], FR[3]['frame']

blocks = [
    P('''A decoder prints “LAB101”. Did an aircraft send that, or did noise happen to look like a letter? A decoder will usually print *something*. Your job is to decide what deserves belief.
    You will check aircraft frames with a CRC, clean the output of a sensor receiver, and measure whether a transmitter is drifting. The method is the same each time: a decoded value becomes evidence only after a check that it could have failed.'''),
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
    CMD('rtl_fm', 'net-rf', 'brew:librtlsdr', 'Receive and demodulate FM or AM, and write audio samples.', 'rtl_fm -f FREQ -M MODE [-s RATE] [-r AUDIO_RATE] [-g GAIN] -',
        ['Broadcast FM uses `-M wbfm`. The output is raw 16-bit audio without a header, so the player needs to be told the rate.', '**Platform.** macOS and Linux. The player differs: `aplay` on Linux, `play` from SoX on macOS.'],
        flags=[('-M wbfm', 'broadcast FM'), ('-s RATE', 'sample rate of the demodulator'), ('-r RATE', 'audio rate to write')],
        examples=[('ex', 'Listen on Linux', 'rtl_fm -f 100.1M -M wbfm -s 200k -r 48k - | aplay -r 48k -f S16_LE'), ('ex', 'Listen on macOS with SoX', 'rtl_fm -f 100.1M -M wbfm -s 200k -r 48k - | play -t raw -r 48k -e signed -b 16 -c 1 -')],
        gotchas=['Distortion near a strong station usually means too much gain. Lower it.'],
        notes=['Receive only. Use it for public broadcasts.'], see=['rtl_sdr', 'rtl_test'], tags=['sdr', 'rtl-sdr', 'fm', 'rf']),

    H2('An aircraft frame, digit by digit', 'adsb'),
    P('''Aircraft broadcast their identity and position on 1090 MHz for anybody to receive. This is an invented identification frame of 112 bits, or 28 hex digits:'''),
    ANAT('A DF17 identification frame', [(G[:2], 'format 17, an ADS-B message, plus the capability'), (G[2:8], 'the 24-bit aircraft address'), (G[8:22], 'the message: type 4, then eight characters of 6 bits, “LAB101”'), (G[22:], 'CRC-24 over everything before it')]),
    WIDGET('rfadsb', frames=[f['frame'] for f in FR]),
    P('''Flip bit 45 of frame 1. The callsign changes to another name that looks fine. Without the CRC you would report an aircraft that does not exist. Now flip a bit in the CRC itself, 100 for example. All the fields are correct and the frame is still rejected, because you cannot know *which* bit is wrong.'''),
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
    CMD('dump1090', 'net-rf', 'Linux or macOS build', 'Decode aircraft broadcasts on 1090 MHz from an RTL-SDR.', 'dump1090 [--interactive] [--raw]',
        ['Prints a live table of aircraft, or raw frames. Several versions exist under this name with different options, so write down which one you used.', '**Platform.** macOS and Linux, from a package or a source build.'],
        flags=[('--interactive', 'a live table'), ('--raw', 'only the frames, in hex')],
        examples=[('ex', 'A live table', 'dump1090 --interactive'), ('ex', 'Keep raw frames for your own decoder', 'dump1090 --raw > frames.txt')],
        gotchas=['Some versions repair one or two wrong bits. A repaired frame is weaker evidence: check the options of your version.'],
        notes=['Receive only. Rules on publishing what you receive differ by country.'], see=['rtl_test', 'rtl_sdr'], tags=['sdr', 'ads-b', 'rf']),

    H2('Your sensor, the neighbour’s and a hot room', 'sensor'),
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
    CMD('rtl_433', 'net-rf', 'brew:rtl_433', 'Decode small wireless sensors and print one JSON object for each message.', 'rtl_433 [-f FREQ] [-R PROTOCOL] [-F json] [-T SECONDS]',
        ['It listens on 433.92 MHz unless told otherwise; sensors elsewhere use 868 or 915 MHz. Limit it to your own model with `-R` and filter on your device ID straight away.', '**Platform.** macOS (`brew install rtl_433`), Linux and Windows.'],
        flags=[('-f FREQ', 'frequency'), ('-F json', 'one JSON object on each line'), ('-R NUMBER', 'enable only this decoder; `-R help` lists them'), ('-T SECONDS', 'stop after this time')],
        examples=[('pipe', 'Keep only your own sensor', "rtl_433 -f 433.92M -F json -T 600 | jq -c 'select(.model == \"Lab-Thermo\" and .id == 42)' > mine.jsonl")],
        gotchas=['Sensors repeat each message several times, so count distinct messages.', 'Many sensors choose a new ID when the battery is changed.'],
        notes=['Receive only. Neighbours’ sensors can reveal when somebody is at home: store your own IDs and nothing else.'], see=['rtl_power', 'jq'], tags=['sdr', '433mhz', 'sensor', 'json', 'rf']),

    H2('Is it drifting, or are you?', 'drift'),
    P('''Your sensor’s maker says 433.920 MHz. You hold its transmitter on for a test and sweep the band every ten minutes. The peak moves. But the receiver’s own clock is not perfect either. An error of 1 ppm at 433.92 MHz is 434 Hz.'''),
    WIDGET('rfsweep', csv=text('rtl_power_433.csv')),
    P('''The peak moves 8 kHz, about 18 ppm. A constant error in the receiver shifts all five peaks by the same amount, so it cannot explain movement. A receiver that is warming up could. Measure something with a known, steady frequency at the start and the end. If the reference stays and the sensor moves, the sensor is drifting.'''),
    CMD('rtl_power', 'net-rf', 'brew:librtlsdr', 'Sweep a range of frequencies and write signal levels as CSV.', 'rtl_power -f LOW:HIGH:STEP -i SECONDS [-e DURATION] [-g GAIN] FILE',
        ['Each row holds the date, the time, the lowest and highest frequency, the step, the number of samples and then one level in dB for each step.', '**Platform.** macOS and Linux.'],
        flags=[('-f LOW:HIGH:STEP', 'the range and the step'), ('-i SECONDS', 'average for this long'), ('-e DURATION', 'stop after this time, such as `10m`'), ('-g GAIN', 'fix the gain so that rows can be compared')],
        examples=[('ex', 'Survey a band for ten minutes', 'rtl_power -f 400M:450M:10k -i 10 -e 10m survey.csv'), ('ex', 'Look closely at one carrier', 'rtl_power -f 433.9M:433.96M:1k -g 20 -i 60 -e 1h drift.csv')],
        gotchas=['Levels are relative, not calibrated dBm.', 'A sweep hops from piece to piece, so it can miss a short message completely. Silence in a survey is weak evidence.'],
        notes=['Receive only.'], see=['rtl_test', 'rtl_433'], tags=['sdr', 'rtl-sdr', 'spectrum', 'rf']),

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
          Q('Five peaks move by 8 kHz. Why does a constant receiver error not explain it?', [('It would move all five equally', True), ('Receivers have no error', False), ('8 kHz is too small to see', False)], 'A constant offset cancels when you subtract.')),

    H2('Glossary and next steps'),
    P('''You have turned samples into fields and fields into cautious claims. Next, a small dongle that follows two protocols from the inside: [BLE and 802.15.4 with an nRF52840 Dongle](#rfdev-nrf).'''),
]

CHAPTER = chapter('sdr-decode', 'RF Decoding and Spectrum Measurements',
                  'Check aircraft frames with a CRC, clean sensor data, measure drift against receiver error, and report what the evidence supports',
                  'sdr-basics', 90,
                  ['Follow a signal from samples to a checked field', 'Verify a Mode S frame with CRC-24, and say what a CRC cannot prove', 'Separate your own sensor from repeats, foreign devices and implausible values', 'Tell transmitter drift from receiver error'],
                  blocks, [('demodulate', 'recover the information from a radio signal'), ('PPM (modulation)', 'pulse-position modulation: a bit is shown by when a pulse occurs; not the same as ppm, parts per million'), ('OOK', 'on-off keying: bits are shown by switching the carrier on and off'), ('FSK', 'frequency-shift keying: bits are shown by switching between frequencies'),
                           ('ADS-B', 'the system in which aircraft broadcast identity and position'), ('DF17', 'downlink format 17: the ADS-B message type of Mode S'), ('ICAO address', 'the 24-bit address of an aircraft transponder'), ('CRC-24', 'a 24-bit remainder used to detect accidental errors'), ('drift', 'a slow change in the frequency of a transmitter or receiver')],
                  part='rf', file='92d-sdr-decode.gm')
