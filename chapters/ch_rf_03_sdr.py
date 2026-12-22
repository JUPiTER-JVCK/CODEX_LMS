from rf import *

# Part "RF & Wireless Instruments", chapter 3 of 6. Labs: rfiq, rffold (src/ws-9-rf.js). tools/rf_fixtures.py --iq writes a full-size tone.
blocks = [
    P('''A Wi-Fi adapter gives you finished frames. If something is wrong with the signal itself, it gives you nothing. A **software-defined radio** (SDR) hands over the raw measurements and leaves the rest to software, so the same small receiver can show an FM station, a weather sensor or an aircraft.
    This chapter explains those measurements with the **RTL-SDR Blog V3**, a receiver only: it has no transmit chain [DS]. You will turn bytes into a signal, find a tone in it, and see how a signal can turn up at a frequency where nobody is transmitting.'''),
    permission(),
    no_hardware('You will generate the samples yourself in Python.'),

    H2('What is in the receiver', 'inside'),
    P('Evidence labels such as [DS] and [LD] are explained in [Know Your Wi-Fi Adapter](#rfdev-alfa/evidence).'),
    ASCII('''
     ⟪y:antenna⟫ ─┬─▶ ⟪b:R860 tuner⟫ ─────▶ ⟪g:RTL2832U⟫ ─▶ USB ─▶ ⟪b:librtlsdr⟫ ─▶ your program
              │   ⟪d:shifts a slice⟫   ⟪d:8-bit samples⟫
              │   ⟪d:of spectrum down⟫      ▲
              └─▶ ⟪b:HF direct path⟫ ───────┘
                  ⟪d:below about 24 MHz⟫
    '''),
    TABLE(['Property', 'Value', 'Evidence'], [
        ['Coverage', '500 kHz to 1766 MHz', '[DS]'],
        ['Samples', '8 bits each', '[DS]'],
        ['Sample rate', '2.4 MS/s stable; 3.2 MS/s is the maximum and may drop samples', '[DS], [VM] and [LD]'],
        ['Clock', '1 ppm temperature-compensated oscillator (TCXO)', '[DS]'],
        ['Shortwave', 'direct sampling, built in', '[DS]'],
        ['Bias tee', '4.5 V on the antenna connector, about 180 mA, switched by software', '[DS]'],
        ['Transmit', 'none', '[DS]'],
    ], 'RTL-SDR Blog V3'),
    P('''The V3 works with the usual `librtlsdr` software. The maker’s own fork adds a tuner fix for use above about 1.5 GHz and switches to direct sampling by itself below 24 MHz [DS]. The later **V4** has a different tuner and an upconverter for shortwave, and needs that fork or an equivalent, so check which model a guide is written for.'''),

    H2('Two numbers for every moment', 'iq'),
    P('''Imagine a wheel with one spoke, seen from the front. Its **horizontal** position and its **vertical** position together tell you where the spoke points. Watch only one of them and you cannot tell whether the wheel turns left or right.
    A radio sample works the same way. **I** (in-phase) and **Q** (quadrature) are the two positions. The receiver is tuned to a centre frequency. A signal slightly above it turns the spoke one way, and a signal slightly below turns it the other way. The length of the spoke is the strength of the signal.'''),
    P('''The V3 sends each position as one unsigned byte: I, Q, I, Q and so on. Zero volts is near 127.5, so subtract that and divide:'''),
    RUN('''
    raw = bytes([208, 128, 128, 208, 47, 128, 128, 47])

    def to_iq(data):
        return [complex((data[i] - 127.5) / 127.5, (data[i + 1] - 127.5) / 127.5)
                for i in range(0, len(data) - 1, 2)]

    for sample in to_iq(raw):
        print(f"I {sample.real:+.2f}  Q {sample.imag:+.2f}")
    '''),
    P('''Four samples go right, up, left, down: a quarter turn each time, so one full turn takes four samples. At 1,024,000 samples a second that is a tone 256 kHz above the centre. Swap I and Q in the bytes and the wheel turns backwards: the tone moves to 256 kHz *below*.'''),

    H2('Sample rate is the width of the window', 'rate'),
    P('''With complex samples, the visible band is as wide as the sample rate. At 2.4 MS/s, tuned to 100 MHz, you see 98.8 to 101.2 MHz. A signal outside that window should be removed by filters. If it is not, it wraps round to the other side and becomes an **alias**: a real signal in a false place.'''),
    WIDGET('rfiq'),
    P('''Set 1.024 MS/s and drag the tone past 512 kHz. It disappears on the right and comes back on the left. Now choose 2.048 MS/s without moving the tone. It returns to its proper place. **Changing the sample rate is a practical test**: a real signal keeps its frequency and an alias moves.'''),
    CMD('rtl_test', 'net-rf', 'brew:librtlsdr', 'Check that an RTL-SDR is found, name its tuner, and count lost samples.', 'rtl_test [-t] [-s RATE] [-p]',
        ['Without options it reads continuously and reports lost samples until you press Ctrl-C. `-t` runs a short tuner test and prints the tuner it found. `-p` estimates the clock error; let it run for several minutes.',
         '**Platform.** macOS (`brew install librtlsdr`) and Linux (package `rtl-sdr`). On Linux, `usb_claim_interface error -6` usually means the TV driver took the device: blacklist `dvb_usb_rtl28xxu` and replug it [CR].'],
        flags=[('-t', 'short tuner test'), ('-s RATE', 'sample rate to test'), ('-p', 'estimate the clock error in ppm')],
        examples=[('ex', 'Is it there, and which tuner?', 'rtl_test -t'), ('ex', 'Is 2.4 MS/s clean on this computer?', 'rtl_test -s 2400000')],
        gotchas=['`-t` was written for another tuner, so on a V3 it may finish by saying that no E4000 was found. The line that names your tuner is the useful one.'],
        notes=['Receive only.'], see=['rtl_sdr', 'rtl_biast'], tags=['sdr', 'rtl-sdr', 'rf']),
    CMD('rtl_sdr', 'net-rf', 'brew:librtlsdr', 'Record raw I and Q bytes from an RTL-SDR to a file.', 'rtl_sdr -f FREQ -s RATE [-g GAIN] [-n SAMPLES] FILE',
        ['The file has no header. Frequency, rate and gain are not stored, so write them in the file name or a note. Two bytes a sample means 2.4 MS/s fills 4.8 MB every second.', '**Platform.** macOS and Linux.'],
        flags=[('-f FREQ', 'centre frequency; `100.1M` is accepted'), ('-s RATE', 'samples a second'), ('-g GAIN', 'gain in dB; 0 means automatic'), ('-n SAMPLES', 'stop after this many')],
        examples=[('ex', 'Two seconds of an FM broadcast (9.6 MB)', 'rtl_sdr -f 100.1M -s 2.4M -n 4800000 fm_100M1_2M4.cu8')],
        gotchas=['Set the gain yourself for measurements. Automatic gain changes the level while you compare it.'],
        notes=['Receive only. A raw recording holds everything in the band, so record broadcasts or your own devices.'], see=['rtl_test', 'rtl_fm', 'rtl_power'], tags=['sdr', 'rtl-sdr', 'iq', 'rf']),

    H2('Find the tone', 'fft'),
    P('''To find how fast the wheel turns, compare the samples with test wheels that turn at known speeds. The one that stays in step gives the largest sum. That is a **discrete Fourier transform**. An FFT computes the same answer faster. With `n` samples, the test speeds are `rate / n` apart; one step is a **bin**.'''),
    RUN('''
    import cmath, random

    rate, tone, n = 1_024_000, 100_000, 128
    random.seed(8)
    iq = [cmath.exp(2j * cmath.pi * tone * k / rate) + complex(random.gauss(0, 0.1), random.gauss(0, 0.1))
          for k in range(n)]

    def power(bin):
        return abs(sum(s * cmath.exp(-2j * cmath.pi * bin * k / n) for k, s in enumerate(iq)))

    best = max(range(-n // 2, n // 2), key=power)
    print("bin width:", rate / n, "Hz")
    print("strongest:", best * rate / n, "Hz")
    print("sent     :", tone, "Hz")
    '''),
    P('''The answer is 96 kHz, not 100. It is not wrong: 100 kHz falls between two bins that are 8 kHz apart, and the nearest one won. Change `n` to 256. The bins become narrower and the result improves. A careful report says “96 kHz, plus or minus 4 kHz”.'''),

    H2('Shortwave and the fold at 14.4 MHz', 'direct'),
    P('''The tuner does not reach shortwave. Below about 24 MHz the V3 connects the antenna path straight to the sampler, which runs at **28.8 MHz**. These samples are real numbers, one instead of two, so the direction of the wheel is lost. Everything above 14.4 MHz, half the rate, is mirrored below it [DS].'''),
    WIDGET('rffold'),
    P('''20 MHz and 8.8 MHz give the same samples. No software can separate them afterwards. A filter before the receiver can. The V3 datasheet gives the upper limit as 24 MHz in one place and about 28.8 MHz in another, so treat 24 MHz as the switching point and check anything above it.'''),

    H2('The switch that puts power on the antenna', 'bias'),
    P('''A **bias tee** sends direct current up the antenna cable to feed a small amplifier near the antenna. Many antennas are a short circuit for direct current, and the datasheet warns against switching the bias tee on into one. The V3 has protection, but protection is not a reason to test it.'''),
    CMD('rtl_biast', 'net-rf', 'brew:librtlsdr', 'Switch the bias tee: 4.5 V on the antenna connector of an RTL-SDR Blog V3.', 'rtl_biast -b 0|1',
        ['Use it only when a powered amplifier that accepts this voltage is connected. Switch it off before you change the antenna.', '**Platform.** macOS and Linux, with a librtlsdr build that includes this tool.'],
        flags=[('-b 1', 'power on'), ('-b 0', 'power off')],
        examples=[('ex', 'Off (the safe state)', 'rtl_biast -b 0'), ('danger', 'On, with a compatible amplifier connected', 'rtl_biast -b 1')],
        gotchas=['Never switch it on into an antenna that is a DC short, unless an amplifier sits between them [DS].', 'The setting can stay on after the command ends. Switch it off explicitly.'],
        notes=['This sends power, not a radio signal. The V3 cannot transmit.'], see=['rtl_test'], tags=['sdr', 'rtl-sdr', 'bias tee', 'rf']),

    H2('Practice', 'practice'),
    P('''To write a full-size recording for another program, run `python3 tools/rf_fixtures.py --iq tone_1024k.cu8` in a checkout of this book. It holds 65,536 samples of a 100 kHz tone at 1.024 MS/s, and it is synthetic.'''),
    EX('sdr-basics-ex-cu8', 'Bytes to complex samples', 'py',
       '''Write `cu8_to_complex(data)`. Convert each pair of unsigned bytes to `complex(I, Q)` using `(x - 127.5) / 127.5`. Ignore an odd byte at the end.''',
       '''
       def cu8_to_complex(data):
           out = []
           for i in range(0, len(data) - 1, 2):
               out.append(complex((data[i] - 127.5) / 127.5, (data[i + 1] - 127.5) / 127.5))
           return out
       ''',
       hints=['Step through the data two bytes at a time and stop before the last byte.'],
       why='127.5 is halfway between 0 and 255. Using 128 adds a small constant to every sample, which appears as a false spike at the centre frequency.',
       starter='def cu8_to_complex(data):\n    return [complex(x, 0) for x in data]',
       check='''
       got = cu8_to_complex(bytes([255, 0, 0, 255, 7]))
       assert len(got) == 2, "Ignore the unpaired byte"
       assert abs(got[0] - (1 - 1j)) < 1e-6 and abs(got[1] - (-1 + 1j)) < 1e-6
       assert cu8_to_complex(b"") == []
       '''),
    EX('sdr-basics-ex-tone', 'Measure an offset', 'py',
       '''Write `tone_offset(iq, rate)` that returns the frequency, in Hz, of the strongest bin. Search bins from `-n // 2` up to but not including `n // 2`, where `n = len(iq)`. A signal below the centre must give a negative number.''',
       '''
       import cmath

       def tone_offset(iq, rate):
           n = len(iq)

           def power(b):
               return abs(sum(s * cmath.exp(-2j * cmath.pi * b * k / n) for k, s in enumerate(iq)))

           return max(range(-n // 2, n // 2), key=power) * rate / n
       ''',
       hints=['Multiply by a test wheel turning the other way, add everything up, and compare sizes with `abs`.'],
       why='The result can be wrong by half a bin. That is the resolution of the measurement, not a bug.',
       starter='def tone_offset(iq, rate):\n    return 0',
       check='''
       import cmath as _c
       for _f in (100000, -230000, 0):
           _iq = [_c.exp(2j * _c.pi * _f * k / 1024000) for k in range(64)]
           assert abs(tone_offset(_iq, 1024000) - _f) <= 16000, "Within one bin of " + str(_f)
       '''),
    EX('sdr-basics-ex-fold', 'Where does it land?', 'py',
       '''Write `folded(f, rate)` for real samples: return where a signal at frequency `f` appears between 0 and `rate / 2`. Then print the result for 20 and 8.8 MHz at 28.8 MHz, rounded to one decimal.''',
       '''
       def folded(f, rate):
           f = f % rate
           return rate - f if f > rate / 2 else f

       print(round(folded(20, 28.8), 1), round(folded(8.8, 28.8), 1))
       ''',
       hints=['Remove whole multiples of the rate first, then mirror anything above half of it.'],
       why='Two answers that match mean two inputs that cannot be told apart after sampling.',
       starter='def folded(f, rate):\n    return f',
       check='''
       assert abs(folded(20, 28.8) - 8.8) < 1e-9
       assert abs(folded(8.8, 28.8) - 8.8) < 1e-9
       assert abs(folded(30, 28.8) - 1.2) < 1e-9
       assert abs(folded(14.4, 28.8) - 14.4) < 1e-9
       '''),
    CHECK('sdr-basics-checkpoint', 'Samples and spectrum',
          Q('Why does a sample need both I and Q?', [('To double the volume', False), ('To tell a signal above the centre from one below it', True), ('To correct USB errors', False)], 'Two positions show the direction of rotation.'),
          Q('Which rate do the sources call stable for the V3?', [('2.4 MS/s', True), ('3.2 MS/s', False), ('28.8 MS/s', False)], '3.2 MS/s is the maximum and may drop samples.'),
          Q('A signal moves when you change the sample rate and nothing else. What is it?', [('A drifting transmitter', False), ('An alias', True), ('A stronger signal', False)], 'A real signal keeps its frequency.'),
          Q('In direct sampling on the V3, where does the spectrum fold?', [('At 14.4 MHz', True), ('At 24 MHz', False), ('At 100 MHz', False)], 'Half of the 28.8 MHz sampling rate.'),
          Q('When may you switch the bias tee on?', [('Whenever the signal is weak', False), ('With a compatible powered amplifier connected', True), ('Before you connect any antenna', False)], 'It supplies direct current, and many antennas short it.')),

    H2('Glossary and next steps'),
    P('''You can turn bytes into samples and samples into a spectrum. [RF Decoding](#sdr-decode) turns them into messages, and then asks whether the messages can be believed.'''),
]

CHAPTER = chapter('sdr-basics', 'SDR Fundamentals: RTL-SDR V3 and IQ Samples',
                  'Turn raw receiver bytes into complex samples, find a tone, choose a sample rate, and recognise an alias',
                  'rfdev-wifimon', 80,
                  ['Explain I and Q, and convert 8-bit samples', 'Relate sample rate to the visible band and the bin width', 'Find a tone and state the uncertainty', 'Recognise aliases, including the 14.4 MHz fold', 'Use the bias tee safely'],
                  blocks, [('SDR', 'software-defined radio: a receiver that hands samples to a program'), ('I/Q', 'two values for each moment that give a signal’s position on a circle'), ('baseband', 'a signal shifted down so that the tuned frequency sits at zero'),
                           ('alias', 'a signal that appears at a false frequency because of sampling'), ('direct sampling', 'sampling the antenna signal without a tuner'), ('bias tee', 'a circuit that puts direct current on the antenna cable to power an amplifier'),
                           ('TCXO', 'a temperature-compensated crystal oscillator, used as a stable clock'), ('ppm', 'parts per million; 1 ppm of 100 MHz is 100 Hz'), ('FFT bin', 'one frequency step in a spectrum: sample rate divided by number of samples')],
                  part='rf', file='92c-sdr-basics.gm')
