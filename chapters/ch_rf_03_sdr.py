from rf import *

# Wireless and Radio part. Labs: rfiq, rffold (src/ws-9-rf.js). tools/rf_fixtures.py --iq writes a full-size tone.
blocks = [
    P('''[Radio from the Ground Up](#rf-physics) estimated whether a signal should arrive, and what is left of it. The wave itself was still hidden. A Wi-Fi adapter, later in this part, gives you finished frames. If something is wrong with the signal itself, it gives you nothing. A **software-defined radio** (SDR) hands over the raw measurements and leaves the rest to software, so the same small receiver can show an FM station, a weather sensor or an aircraft.
    This chapter explains those measurements with the **RTL-SDR Blog V3**, a receiver only: it has no transmit chain [DS]. You will follow a wave through tuner, sampler, filter and USB, turn bytes into a signal, find a tone in it, set the gain sensibly, and see how a signal can turn up at a frequency where nobody is transmitting. [Radio from the Ground Up](#rf-physics) has the background on decibels, noise and overload.'''),
    permission(),
    no_hardware('You will generate the samples yourself in Python.'),

    H2('What is in the receiver', 'inside'),
    P('Evidence labels such as [DS] and [LD] are explained in [Radio from the Ground Up](#rf-physics).'),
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
    P('''MS/s means million samples a second. The V3 works with the usual `librtlsdr` software. The maker’s own fork adds a tuner fix for use above about 1.5 GHz and switches to direct sampling by itself below 24 MHz [DS]. The later **V4** has a different tuner and an upconverter for shortwave, and needs that fork or an equivalent, so check which model a guide is written for.'''),

    H2('The receiver chain: follow the wave through the box', 'chain'),
    P('''Each stage does one simple thing. The numbers below come from the source code of the driver library, `librtlsdr`, so you can look every one of them up [DS]:'''),
    ASCII('''
      ⟪d:stage⟫                         ⟪d:example: an FM station at 100.1 MHz⟫

      ⟪y:antenna⟫                       everything at once, 500 kHz to 1.7 GHz
        │
      ⟪b:low-noise amplifier⟫           stronger, all of it
        │
      ⟪b:tracking filter⟫               roughly the right region only
        │
      ⟪b:mixer⟫ ◀── ⟪d:oscillator⟫          100.1 MHz becomes ⟪y:3.57 MHz⟫, the intermediate frequency (IF)
        │         ⟪d:at 103.67 MHz⟫
      ⟪b:IF filter and amplifier⟫       a few MHz wide
        │                           ⟪d:─── R860 tuner ends, RTL2832U begins ───⟫
      ⟪g:8-bit converter⟫               28.8 million samples a second, one number each
        │
      ⟪g:digital mixer⟫                 3.57 MHz becomes ⟪y:0 Hz⟫; one number becomes two: I and Q
        │
      ⟪g:32-tap filter, resampler⟫      28.8 MS/s becomes the rate you asked for
        │
      ⟪g:USB⟫                           2 bytes a sample
    '''),
    P('''**Mixing** is the heart of it. Multiply a signal by a steady tone, and you get two copies, one at the sum of the two frequencies and one at the difference. The filter keeps the difference. So every station on the dial can be moved to the same convenient place, 3.57 MHz, and the rest of the receiver needs to be good at only one frequency. The trick is a hundred years old and is called a **superheterodyne**.'''),
    RUN('''
    import math

    station, oscillator = 100.10, 103.67                       # MHz
    print("difference:", round(oscillator - station, 2), "MHz   sum:", round(oscillator + station, 2), "MHz")
    print("image     :", round(oscillator + 3.57, 2), "MHz would land on 3.57 MHz too")

    # the same thing with samples: cos(a) * cos(b) = half of cos(a - b) plus half of cos(a + b)
    for t in (0.1, 0.2, 0.3):
        a, b = 2 * math.pi * station * t, 2 * math.pi * oscillator * t
        print(round(math.cos(a) * math.cos(b), 6), round((math.cos(a - b) + math.cos(a + b)) / 2, 6))
    '''),
    P('''The second line reveals the weakness. A strong transmitter on the *other* side of the oscillator, at 107.24 MHz, also differs by 3.57 MHz and lands on top of your station. That is the **image**. The tracking filter must remove it before the mixer, and it is not perfect. A false station that sits 7.14 MHz away from a strong one is worth suspecting.'''),
    P('''Two consequences of this design are visible every day. The sampler works on an intermediate frequency and makes I and Q digitally, so I and Q match exactly, and this receiver shows almost no spike in the middle of the spectrum. SDRs that convert straight to zero with analogue parts often do show one. And tuner and sampler share **one 28.8 MHz clock**, so a clock error moves everything together, in proportion to the frequency.'''),
    H3('What is not in the box', 'nofirmware'),
    P('''The RTL2832U was designed to receive digital television, and for that it contains a complete demodulator. SDR use switches that part off with a few register settings and takes the samples from just before it. There is **no firmware to load** and nothing to update. The driver `librtlsdr` is an ordinary user-space library that sets registers over USB. Later, [Firmware, Drivers and the Kernel](#rfdev-stack/compare) compares this with the other two instruments.
    One small memory does exist, an **EEPROM** with the USB ID, the maker’s name, the product name and a serial number. If you own two receivers, give them different serial numbers, or your scripts will sooner or later mix them up:'''),
    CMD('rtl_eeprom', 'net-rf', 'brew:librtlsdr', 'Show or change the names and serial number stored in an RTL-SDR.', 'rtl_eeprom [-d INDEX] [-s SERIAL] [-r FILE]',
        ['Without options it prints what is stored. Back up the contents with `-r` before any change, and replug the receiver afterwards. Other tools can then select it with `-d SERIAL`.', '**Platform.** macOS and Linux, part of the `rtl-sdr` tools.'],
        flags=[('-d INDEX', 'which receiver'), ('-r FILE', 'save the memory to a file'), ('-s SERIAL', 'write a new serial number')],
        examples=[('ex', 'Show what is stored', 'rtl_eeprom'), ('ex', 'Back it up first', 'rtl_eeprom -r v3-original.bin'), ('danger', 'Give your second receiver its own serial number', 'rtl_eeprom -d 1 -s LAB00002')],
        gotchas=['The tool itself warns: use at your own risk, above all `-w`. A wrong ID can make the driver ignore the receiver.', 'The rtl-sdr-blog driver recognises its own models by their names, so do not change the maker and product texts.'],
        notes=['Reading is read-only. Writing changes your own device permanently until you write it back.'], see=['rtl_test', 'lsusb'], tags=['sdr', 'rtl-sdr', 'usb', 'rf']),

    H2('I/Q samples: two numbers for every moment', 'iq'),
    P('''Imagine a wheel with one spoke, seen from the front. Its **horizontal** position and its **vertical** position together tell you where the spoke points. Watch only one of them and you cannot tell whether the wheel turns left or right.
    A radio sample works the same way. **I** (in-phase) and **Q** (quadrature) are the two positions. The receiver is tuned to a centre frequency. A signal slightly above it turns the spoke one way, and a signal slightly below turns it the other way. The length of the spoke is the strength of the signal.'''),
    P('''Python stores such a pair as a **complex number**: `complex(I, Q)`. The real part is I and the imaginary part is Q. Python writes the imaginary unit as `j`, so `1+2j` means I is 1 and Q is 2.
    The V3 sends each position as one unsigned byte: I, Q, I, Q and so on. Zero volts is near 127.5, so subtract that and divide:'''),
    RUN('''
    raw = bytes([208, 128, 128, 208, 47, 128, 128, 47])

    def to_iq(data):
        return [complex((data[i] - 127.5) / 127.5, (data[i + 1] - 127.5) / 127.5)
                for i in range(0, len(data) - 1, 2)]

    for sample in to_iq(raw):
        print(f"I {sample.real:+.2f}  Q {sample.imag:+.2f}")
    '''),
    P('''Four samples go right, up, left, down: a quarter turn each time, so one full turn takes four samples. At 1,024,000 samples a second that is a tone 256 kHz above the centre. Swap I and Q in the bytes and the wheel turns backwards: the tone moves to 256 kHz *below*.'''),

    H3('What you can do with I and Q', 'iqmath'),
    P('''Almost every receiver program is built from four small operations on these pairs. Once you see them as arithmetic on a wheel, the block diagrams of radio software stop being mysterious:'''),
    TABLE(['Operation', 'In Python', 'What it gives you'], [
        ['Length of the pointer', '`abs(s)`', 'the strength at this moment: enough for on-off keying and AM'],
        ['Angle of the pointer', '`cmath.phase(s)`', 'the phase'],
        ['Change of angle between two samples', '`cmath.phase(s2 * s1.conjugate())`', 'the frequency at this moment: this *is* an FM receiver'],
        ['Turn every pointer steadily', '`s * cmath.exp(-2j * pi * f * n / rate)`', 'shift the spectrum: retune inside a recording'],
    ], 'Four operations behind most radio software'),
    RUN('''
    import cmath, math

    rate = 48_000
    # an invented FM signal: the frequency swings 3 kHz either side, 1000 times a second
    phase, signal = 0.0, []
    for n in range(48):
        phase += 2 * math.pi * 3000 * math.sin(2 * math.pi * 1000 * n / rate) / rate
        signal.append(cmath.exp(1j * phase))

    for n in range(0, 47, 4):
        hz = cmath.phase(signal[n + 1] * signal[n].conjugate()) * rate / (2 * math.pi)
        print(f"{n:2} {hz:+7.0f} Hz", " " * round(12 + hz / 250) + "o")
    '''),
    P('''The dots draw the original 1000 Hz sound wave, recovered from the wheel’s changing speed with one multiplication for each sample. `rtl_fm` does the same thing with more care.'''),

    H2('Sample rate is the width of the window', 'rate'),
    P('''With complex samples, the visible band is as wide as the sample rate. At 2.4 MS/s, tuned to 100 MHz, you see 98.8 to 101.2 MHz. A signal outside that window should be removed by filters. If it is not, it wraps round to the other side and becomes an **alias**: a real signal in a false place. [Sound](#sound/aliasing) shows why this happens with one number per sample, where the limit is half the rate.'''),
    WIDGET('rfiq'),
    P('''Set 1.024 MS/s and drag the tone past 512 kHz. It disappears on the right and comes back on the left. Now choose 2.048 MS/s without moving the tone. It returns to its proper place. **Changing the sample rate is a practical test**: a real signal keeps its frequency and an alias moves.'''),
    H3('Which rates can you ask for?', 'rates'),
    P('''Not every number works. The resampler divides 28.8 MHz by a ratio that must fit into a register, and the library accepts only two ranges [DS]:'''),
    RUN('''
    CLOCK = 28_800_000

    def allowed(rate):
        return 225_000 < rate <= 300_000 or 900_000 < rate <= 3_200_000

    def actual(rate):
        ratio = CLOCK * 2 ** 22 // rate & 0x0FFFFFFC                # what fits in the register
        ratio |= (ratio & 0x08000000) << 1                          # the chip repeats the top bit
        return CLOCK * 2 ** 22 / ratio

    for rate in (250_000, 500_000, 1_000_000, 1_024_000, 2_048_000, 2_400_000, 3_200_000):
        if not allowed(rate):
            print(f"{rate:9,}  refused")
            continue
        real = actual(rate)
        print(f"{rate:9,}  you get {real:14.3f}  {rate * 2 / 1e6:4.1f} MB/s over USB")
    '''),
    P('''Some rates come out a tiny bit off. For listening that is nothing. For comparing two long recordings it matters, so use a rate that divides 28.8 MHz cleanly, such as 2.4 or 1.92 MS/s.'''),
    TABLE(['Choose', 'When', 'Cost'], [
        ['about 250 kS/s', 'one narrow signal; slow computer; long recording', 'you see only 250 kHz'],
        ['1.024 or 2.048 MS/s', 'general exploring; aircraft at 2 MS/s or more', '2 to 4 MB a second'],
        ['2.4 MS/s', 'the widest view that the datasheet calls stable', '4.8 MB a second, 17 GB an hour'],
        ['3.2 MS/s', 'only when you must see that much at once', 'samples may be lost without a word'],
    ], 'A rate for each purpose'),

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

    H3('Where samples get lost', 'usbpath'),
    P('''The receiver has almost no memory. If the computer does not collect the samples in time, they are overwritten, and nothing marks the hole. `librtlsdr` keeps 15 buffers of 262,144 bytes waiting to be filled [DS]. How much delay does that forgive?'''),
    RUN('''
    BUFFERS, SIZE = 15, 16 * 32 * 512

    for rate in (1_024_000, 2_048_000, 2_400_000, 3_200_000):
        per_second = 2 * rate
        print(f"{rate / 1e6:5.3f} MS/s: a buffer fills in {SIZE / per_second * 1000:5.1f} ms,",
              f"all of them in {BUFFERS * SIZE / per_second:4.2f} s")
    '''),
    P('''Your program normally has most of a second before anything is lost, so occasional pauses are harmless. A program that is *steadily* too slow loses samples whatever the buffers. Losses also happen earlier, inside the USB transfer, on a shared hub or a bad cable. A lost block looks like a sudden jump of the phase, and it destroys the frame that it hits. If a decoder fails at regular intervals, run `rtl_test` at the same rate for five minutes before you blame the signal.'''),
    H3('Put the receiver somewhere better', 'rtltcp'),
    P('''Often the best place for the antenna is not where you want to sit. `rtl_tcp` turns a small computer with a receiver into a network server: samples flow to you, commands flow back. The protocol is so small that you can learn it completely. On connecting, the server sends 12 bytes: the letters `RTL0`, the tuner type and the number of gain steps. After that it sends nothing but I and Q bytes. Every command is 5 bytes, a number and a value with the high byte first [DS]:'''),
    RUN('''
    import struct

    COMMANDS = {1: "frequency", 2: "sample rate", 3: "gain mode", 4: "gain (tenths of a dB)", 5: "ppm correction",
                8: "AGC", 9: "direct sampling", 14: "bias tee"}

    stream = struct.pack(">BI", 2, 2_400_000) + struct.pack(">BI", 1, 100_100_000) + struct.pack(">BI", 4, 280)
    print(stream.hex(" ", 5))
    for pos in range(0, len(stream), 5):
        number, value = struct.unpack_from(">BI", stream, pos)
        print(f"{number:2}  {COMMANDS[number]:22} {value:,}")
    '''),
    CMD('rtl_tcp', 'net-rf', 'brew:librtlsdr', 'Serve the samples of an RTL-SDR to another program or computer over TCP.', 'rtl_tcp [-a ADDRESS] [-p PORT] [-f FREQ] [-s RATE] [-g GAIN]',
        ['Listens on `127.0.0.1` port 1234 unless told otherwise, so by default only this computer can connect. Many SDR programs accept an `rtl_tcp` address as a source. At 2.4 MS/s it needs about 40 Mb/s.', '**Platform.** macOS and Linux.'],
        flags=[('-a ADDRESS', 'listen on this address'), ('-p PORT', 'listen on this port'), ('-s RATE', 'sample rate'), ('-g GAIN', 'gain in dB; 0 means automatic')],
        examples=[('ex', 'Serve programs on this computer', 'rtl_tcp -s 1024000'), ('ex', 'Reach a receiver in the attic through SSH', 'ssh -L 1234:localhost:1234 pi@attic rtl_tcp')],
        gotchas=['There is no password and no encryption. Anybody who can reach the port can retune your receiver and **switch on the bias tee**. Keep it on 127.0.0.1 and use an [SSH tunnel](#ssh).', 'Wi-Fi with short interruptions gives short holes in the samples.'],
        notes=['Receive only. Offer it to your own devices, not to the internet.'], see=['rtl_test', 'rtl_sdr', 'rtl_biast'], tags=['sdr', 'rtl-sdr', 'tcp', 'rf']),

    H2('Fourier transform and waterfall: find the tone', 'fft'),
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

    H3('Windows: stopping the smear', 'window'),
    P('''There is a second effect besides rounding to a bin. A tone that falls between two bins does not only move. It *smears* over the whole spectrum, because the recording starts and stops in the middle of a turn, and that sudden edge contains every frequency. A strong station can bury a weak neighbour under its smear. The cure is to fade the recording in and out, multiplying it by a smooth hill called a **window**:'''),
    RUN('''
    import cmath, math

    n = 64
    strong = [cmath.exp(2j * cmath.pi * 10.5 * k / n) for k in range(n)]                # between two bins
    weak = [0.003 * cmath.exp(2j * cmath.pi * 24 * k / n) for k in range(n)]            # 50 dB weaker
    both = [a + b for a, b in zip(strong, weak)]
    hann = [0.5 - 0.5 * math.cos(2 * math.pi * k / n) for k in range(n)]

    def spectrum(x):
        out = [abs(sum(s * cmath.exp(-2j * cmath.pi * b * k / n) for k, s in enumerate(x))) for b in range(n)]
        top = max(out)
        return [20 * math.log10(v / top + 1e-9) for v in out]

    plain, windowed = spectrum(both), spectrum([s * w for s, w in zip(both, hann)])
    print("bin   plain   window")
    for b in (10, 14, 18, 22, 23, 24, 25, 26, 30):
        print(f"{b:3} {plain[b]:7.1f} {windowed[b]:8.1f}", "  <- the weak signal" if b == 24 else "")
    '''),
    P('''Without the window the weak signal in bin 24 cannot be told from its neighbours. With it, bin 24 stands well above them. The price is a slightly wider peak for the strong one. Spectrum programs offer several windows by name. Hann is a sensible default. Use a plain one (“rectangular”) only when you know exactly why.'''),
    H3('Reading a waterfall', 'waterfall'),
    P('''One spectrum is a photograph. A **waterfall** is a film: spectra stacked line by line, with time running down and colour for strength. People learn to recognise signals from their shapes, as birdwatchers know a silhouette:'''),
    ASCII('''
      frequency ──▶
      ⟪d:time⟫    ⟪b:│⟫              ⟪g:▒▓▓▓▒⟫                                 ⟪y:══⟫
       │      ⟪b:│⟫             ⟪g:▒▓▓▓▓▓▒⟫                    ⟪r:─────⟫
       │      ⟪b:│⟫              ⟪g:▒▓▓▒⟫          ⟪y:══⟫
       ▼      ⟪b:│⟫             ⟪g:▒▓▓▓▓▒⟫                                       ⟪m:╲⟫
              ⟪b:│⟫             ⟪g:▒▓▓▓▓▓▒⟫                    ⟪r:─────⟫             ⟪m:╲⟫
              ⟪b:│⟫              ⟪g:▒▓▒⟫                ⟪y:══⟫                        ⟪m:╲⟫

          steady line      broadcast FM     hopping       short bursts    drifting or
          (carrier,        (width follows   (frequency    in one place    moving source
          or your own      the sound)       changes)      (a sensor)
          computer)
    '''),
    TABLE(['Shape', 'Likely meaning', 'Test'], [
        ['A thin line that never stops', 'an unmodulated carrier, very often noise from your own electronics', 'unplug the antenna: if it stays, it comes from inside'],
        ['A line exactly at the centre', 'an offset in the samples, not a signal', 'retune by 100 kHz: it stays in the centre'],
        ['Lines at equal distances', 'harmonics of a clock or a switching power supply', 'run the computer from its battery'],
        ['Short bursts, always at the same frequency', 'a sensor or remote control', 'note the interval between bursts'],
        ['Everything becomes brighter at once', 'overload, or automatic gain at work', 'fix the gain and lower it'],
    ], 'Shapes and first tests'),

    H2('Setting the gain', 'gain'),
    P('''Gain is the control that beginners set worst. The tuner has three amplifiers in a row: a low-noise amplifier at the antenna, one at the mixer and one after the filter. You give one number in dB, and the driver divides it. The list of possible values is in the source, 29 steps from 0 to 49.6 dB [DS]. If you ask for something else, you get a neighbour.
    The purpose is to use the 8 bits well. If the gain is too low, the signal disappears in the rounding between two whole numbers. If it is too high, the samples hit 0 and 255 and are cut off ([clipping](#sound/bits)), and false signals appear everywhere. You can see both conditions in the bytes, without any decoder:'''),
    RUN('''
    import math, random

    random.seed(3)

    def record(gain_db, signal=0.004, noise=0.0008, count=4000):
        g = 10 ** (gain_db / 20)
        out = []
        for n in range(count):
            v = g * (signal * math.cos(0.3 * n) + random.gauss(0, noise))
            out.append(max(0, min(255, round(127.5 + 127.5 * v))))
        return out

    def judge(raw):
        clipped = sum(v in (0, 255) for v in raw) / len(raw)
        used = max(raw) - min(raw) + 1
        verdict = "too much" if clipped > 0.001 else "too little" if used < 32 else "good"
        return clipped, used, verdict

    for gain in (0, 9.0, 20.7, 28.0, 38.6, 44.5, 49.6):
        clipped, used, verdict = judge(record(gain))
        print(f"{gain:5} dB  levels used {used:3}  cut off {clipped:6.1%}  {verdict}")
    '''),
    OL('Start with the antenna connected and the lowest manual gain, not 0, because 0 turns automatic gain on.', 'Raise it step by step and watch the noise floor in the spectrum. At first nothing changes: you see only rounding noise.', 'At some step the floor begins to rise together with the gain. Now you hear the noise of the band itself, and the receiver is as sensitive as it can be. One or two steps more is a good place.', 'If new signals appear, or the floor jumps, you have gone too far. Go back until they vanish.', '**Write the gain down.** A level without its gain setting means nothing.'),
    CALLOUT('gotcha', 'The 10 dB test', 'Not sure whether a signal is real? Lower the gain by about 10 dB. A real signal and the noise around it fall by about 10 dB. A product of overload falls by 20 or 30 dB, or disappears. The test takes five seconds and prevents embarrassing reports.'),
    P('''Automatic gain (AGC) is fine for listening. For anything you want to compare, it is poison: it changes the level *because* the level changed.'''),
    H3('More bits from more samples', 'decimation'),
    P('''Eight bits give about 50 dB between the largest signal and the rounding noise ([why](#sound/bits)). But the rounding noise is spread over the whole band, and your signal usually fills a small part of it. Filter the rest away, keep fewer samples (**decimation**), and most of the noise goes with it. The gain is `10 × log10(old rate / new bandwidth)`:'''),
    RUN('''
    import math

    ideal = 6.02 * 8 + 1.76
    print(f"8 bits, full band: {ideal:.0f} dB")
    for name, bandwidth in (("FM broadcast", 200_000), ("sensor", 50_000), ("voice", 12_500), ("one carrier", 1_000)):
        extra = 10 * math.log10(2_400_000 / bandwidth)
        print(f"{name:13} {bandwidth / 1000:6.1f} kHz: +{extra:4.1f} dB, about {ideal + extra:.0f} dB = {(ideal + extra - 1.76) / 6.02:.1f} bits")
    '''),
    P('''That is why a cheap 8-bit receiver works so well for narrow signals. The improvement helps only against noise. It does not repair clipping, and it does not help if a strong station is *inside* your sampled band, because that station decides how much gain you can use.'''),

    H2('Shortwave and the fold at 14.4 MHz', 'direct'),
    P('''The tuner does not reach shortwave. Below about 24 MHz the V3 connects the antenna path straight to the sampler, which runs at **28.8 MHz**. These samples are real numbers, one instead of two, so the direction of the wheel is lost. Everything above 14.4 MHz, half the rate, is mirrored below it [DS]. This is [aliasing](#sound/aliasing) again.'''),
    WIDGET('rffold'),
    P('''20 MHz and 8.8 MHz give the same samples. No software can separate them afterwards. A filter before the receiver can. The V3 datasheet gives the upper limit as 24 MHz in one place and about 28.8 MHz in another, so treat 24 MHz as the switching point and check anything above it.'''),

    H2('Bias tee: the switch that puts power on the antenna', 'bias'),
    P('''A **bias tee** sends direct current up the antenna cable to feed a small amplifier near the antenna. Many antennas are a short circuit for direct current, and the datasheet warns against switching the bias tee on into one. The V3 has protection, but protection is not a reason to test it.'''),
    CMD('rtl_biast', 'net-rf', 'brew:librtlsdr', 'Switch the bias tee: 4.5 V on the antenna connector of an RTL-SDR Blog V3.', 'rtl_biast -b 0|1',
        ['Use it only when a powered amplifier that accepts this voltage is connected. Switch it off before you change the antenna.', '**Platform.** macOS and Linux, with a librtlsdr build that includes this tool.'],
        flags=[('-b 1', 'power on'), ('-b 0', 'power off')],
        examples=[('ex', 'Off (the safe state)', 'rtl_biast -b 0'), ('danger', 'On, with a compatible amplifier connected', 'rtl_biast -b 1')],
        gotchas=['Never switch it on into an antenna that is a DC short, unless an amplifier sits between them [DS].', 'The setting can stay on after the command ends. Switch it off explicitly.'],
        notes=['This sends power, not a radio signal. The V3 cannot transmit.'], see=['rtl_test'], tags=['sdr', 'rtl-sdr', 'bias tee', 'rf']),

    H2('Checking the clock', 'ppm'),
    P('''The V3’s oscillator is specified at 1 ppm [DS]. [Circuits](#circuits/clock) explains the crystal behind that figure. Older receivers with a plain crystal can be 50 ppm out or more, and all of them change while they warm up. Because everything derives from one clock, the error in hertz grows with the frequency:'''),
    RUN('''
    for ppm in (1, 20, 60):
        print(f"{ppm:3} ppm:", ", ".join(f"{mhz} MHz -> {mhz * ppm / 1000:.1f} kHz" for mhz in (100, 433.92, 868.1, 1090)))
    '''),
    P('''At 60 ppm a sensor at 868 MHz appears 52 kHz away from its place, outside a narrow filter. To measure your own error, find a transmitter whose frequency is controlled well, such as a broadcast station, note where it *appears*, and divide:'''),
    TEXT('''
    error in ppm = (measured − true) / true × 1 000 000
    '''),
    P('''Do it after twenty minutes of warming up. Use the same receiver, the same day and the same temperature for the measurement that depends on it. [RF Decoding](#sdr-decode/drift) uses exactly this to separate a drifting transmitter from a drifting receiver.'''),

    H2('The V3 and its relatives', 'models'),
    TABLE(['Model', 'Tuner', 'Shortwave', 'Remember'], [
        ['Generic TV stick', 'R820T or others', 'no', 'crystal error of tens of ppm; no metal case; `rtl_test -t` names the tuner'],
        ['**RTL-SDR Blog V3**', 'R860', 'direct sampling; folds at 14.4 MHz', 'works with the standard library [DS]'],
        ['RTL-SDR Blog V4', 'R828D', 'a built-in converter that shifts shortwave up by 28.8 MHz; no fold [DS]', 'needs the maker’s own driver version; production has ended [CR]'],
        ['RTL-SDR Blog V4L', 'R828S', 'see its documentation', 'the successor of the V4 [CR]; not used in this course'],
    ], 'Similar sticks, different habits'),
    P('''Check which driver your programs use. The rtl-sdr-blog version of the library switches to direct sampling by itself below 24 MHz on a V3 [DS]. The standard version expects you to ask for it. The same command can therefore receive shortwave on one computer and silence on another.'''),
    H3('The software above', 'software'),
    P('''Programs reach the receiver through different layers, and it helps to know the names when something does not find your device:'''),
    ASCII('''
      ⟪g:rtl_433, dump1090, rtl_fm⟫        ⟪g:GQRX, SDR++, SDRangel, GNU Radio⟫
                │                                 │
                │                        ⟪b:SoapySDR, gr-osmosdr⟫   ⟪d:one interface for many receivers⟫
                │                                 │
                └────────────────┬────────────────┘
                                 ▼
                             ⟪b:librtlsdr⟫   ⟪d:registers, buffers⟫
                                 │
                              ⟪b:libusb⟫     ⟪d:USB from user space⟫
                                 │
                             ⟪y:RTL2832U⟫
    '''),
    P('''**GNU Radio** deserves a mention because it makes the chain of this chapter visible. You draw blocks, source, shift, filter, demodulator, and connect them with arrows, and a program is generated from the drawing. If you want to go further than this book, begin there, with a recorded file as the source, so that you can repeat every experiment.'''),

    H2('When it does not work', 'trouble'),
    TABLE(['Symptom', 'Layer', 'First check'], [
        ['`No supported devices found`', 'USB', '`lsusb` lists USB devices, as the Wi-Fi adapter chapter will show: is `0bda:2838` listed? Try another port'],
        ['`usb_claim_interface error -6`', 'kernel driver', 'the TV driver has the device: blacklist `dvb_usb_rtl28xxu` (tell the kernel to leave that driver unloaded), then replug [CR]'],
        ['`usb_open error -3`', 'permissions', 'install the udev rules of the package (the Linux files that say who may open the device), then replug'],
        ['Found, but only noise', 'antenna', 'the connector: is there a centre pin? A strong FM station is a good test'],
        ['Everything is slightly off frequency', 'clock', 'measure the ppm error'],
        ['Ghost signals', 'overload or an image', 'the 10 dB test; retune by 1 MHz and see what moves'],
        ['Holes, stutter, failed decodes', 'USB or processor', '`rtl_test -s` with your rate; a lower rate; no hub'],
        ['Shortwave is silent', 'tuner', 'direct sampling is not on; or you need a much longer antenna'],
    ], 'From the plug upwards'),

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
    EX('sdr-basics-ex-gain', 'Judge a recording', 'py',
       '''Write `gain_verdict(raw)` for a `bytes` object of unsigned samples. Return `"empty"` for no data, `"too high"` if more than 1 per cent of the bytes are 0 or 255, `"too low"` if the difference between the largest and smallest byte is below 16, and otherwise `"ok"`. Test clipping first.''',
       '''
       def gain_verdict(raw):
           if not raw:
               return "empty"
           clipped = sum(v in (0, 255) for v in raw)
           if clipped / len(raw) > 0.01:
               return "too high"
           if max(raw) - min(raw) < 16:
               return "too low"
           return "ok"
       ''',
       hints=['`sum(v in (0, 255) for v in raw)` counts the bytes at either end.'],
       why='Run this on a recording before you decode it. No decoder can repair samples that were cut off.',
       starter='def gain_verdict(raw):\n    return "ok"',
       check='''
       assert gain_verdict(b"") == "empty"
       assert gain_verdict(bytes([0, 255] * 50)) == "too high"
       assert gain_verdict(bytes([127, 128, 129] * 50)) == "too low"
       assert gain_verdict(bytes(range(60, 200))) == "ok"
       assert gain_verdict(bytes(range(60, 200)) * 2 + b"\\0") == "ok", "One extreme sample in 281 is acceptable"
       '''),
    EX('sdr-basics-ex-shift', 'Retune inside a recording', 'py',
       '''Write `shift(iq, offset, rate)`. Return the samples moved so that a signal at `offset` hertz ends up at 0. Then print the angle change per sample, in degrees and rounded, of a 100 kHz tone at 1 MS/s before and after shifting it by 100 kHz.''',
       '''
       import cmath, math

       def shift(iq, offset, rate):
           return [s * cmath.exp(-2j * math.pi * offset * n / rate) for n, s in enumerate(iq)]

       def step(iq):
           return round(math.degrees(cmath.phase(iq[1] * iq[0].conjugate())))

       tone = [cmath.exp(2j * math.pi * 100_000 * n / 1_000_000) for n in range(16)]
       print(step(tone), step(shift(tone, 100_000, 1_000_000)))
       ''',
       hints=['Turn every sample backwards by the angle that the unwanted tone would have reached at that moment.', 'The sign in the exponent is negative.'],
       why='This is what a receiver program does when you click on a signal: it does not retune the hardware, it turns the samples.',
       starter='import cmath, math\n\ndef shift(iq, offset, rate):\n    return iq',
       check='''
       import cmath as _c, math as _m
       _t = [_c.exp(2j * _m.pi * -70000 * n / 256000) for n in range(32)]
       assert all(abs(v - 1) < 1e-9 for v in shift(_t, -70000, 256000))
       assert "36 0" in out
       '''),
    EX('sdr-basics-ex-ppm', 'Correct a frequency', 'py',
       '''A receiver shows a known station of `true_hz` at `seen_hz`. Write `ppm(seen_hz, true_hz)`, rounded to one decimal, and `corrected(seen_hz, error_ppm)`, which returns the true frequency as a whole number.''',
       '''
       def ppm(seen_hz, true_hz):
           return round((seen_hz - true_hz) / true_hz * 1e6, 1)

       def corrected(seen_hz, error_ppm):
           return round(seen_hz / (1 + error_ppm / 1e6))
       ''',
       hints=['If the receiver reads 20 ppm high, the reading is the true value multiplied by 1.00002.'],
       why='Measure on one frequency and correct on another: the error in hertz differs, the error in ppm does not.',
       starter='def ppm(seen_hz, true_hz):\n    return 0.0\n\ndef corrected(seen_hz, error_ppm):\n    return seen_hz',
       check='''
       assert ppm(100_102_000, 100_100_000) == 20.0
       assert ppm(100_100_000, 100_100_000) == 0.0
       assert corrected(433_928_678, 20) == 433_920_000
       assert corrected(868_100_000, 0) == 868_100_000
       '''),

    CHECK('sdr-basics-checkpoint', 'Samples and spectrum',
          Q('Why does a sample need both I and Q?', [('To double the volume', False), ('To tell a signal above the centre from one below it', True), ('To correct USB errors', False)], 'Two positions show the direction of rotation.'),
          Q('Which rate do the sources call stable for the V3?', [('2.4 MS/s', True), ('3.2 MS/s', False), ('28.8 MS/s', False)], '3.2 MS/s is the maximum and may drop samples.'),
          Q('A signal moves when you change the sample rate and nothing else. What is it?', [('A drifting transmitter', False), ('An alias', True), ('A stronger signal', False)], 'A real signal keeps its frequency.'),
          Q('In direct sampling on the V3, where does the spectrum fold?', [('At 14.4 MHz', True), ('At 24 MHz', False), ('At 100 MHz', False)], 'Half of the 28.8 MHz sampling rate.'),
          Q('The gain goes down by 10 dB and a signal vanishes completely, although it stood 25 dB above the noise. What was it?', [('A weak station', False), ('Probably a product of overload', True), ('A shortwave signal', False)], 'A real signal would still stand well above the noise.'),
          Q('Why does the tuner move every station to 3.57 MHz?', [('So that the later stages have to work at only one frequency', True), ('Because USB cannot carry higher frequencies', False), ('To remove the need for an antenna', False)], 'That is the idea of an intermediate frequency.'),
          Q('Which statement about `rtl_tcp` is true?', [('It encrypts the samples', False), ('Anybody who can reach the port controls the receiver', True), ('It asks for a password', False)], 'Keep it on 127.0.0.1 and use an SSH tunnel.'),
          Q('What does a window function buy you in a spectrum?', [('More samples each second', False), ('Less smear from strong signals, so weak neighbours become visible', True), ('A higher tuning range', False)], 'The price is a slightly wider peak.'),
          Q('When may you switch the bias tee on?', [('Whenever the signal is weak', False), ('With a compatible powered amplifier connected', True), ('Before you connect any antenna', False)], 'It supplies direct current, and many antennas short it.')),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('''You can turn bytes into samples and samples into a spectrum. Next: [Signals and Line Codes](#sdr-signals) turns samples into bits: how a sender writes ones and zeros on a wave, and how you read them back from a recording of an unknown device.'''),
]

CHAPTER = chapter('sdr-basics', 'SDR Fundamentals: RTL-SDR V3 and IQ Samples',
                  'Turn raw receiver bytes into complex samples, find a tone, choose a sample rate, and recognise an alias',
                  'rf-physics', 145,
                  ['Follow a signal through mixer, sampler, filter and USB', 'Explain I and Q, and convert 8-bit samples', 'Relate sample rate to the visible band and the bin width', 'Find a tone and state the uncertainty', 'Recognise aliases, including the 14.4 MHz fold', 'Set the gain from the samples, and test for overload', 'Use the bias tee and rtl_tcp safely'],
                  blocks, [('SDR', 'software-defined radio: a receiver that hands samples to a program'), ('I/Q', 'two values for each moment that give a signal’s position on a circle'), ('baseband', 'a signal shifted down so that the tuned frequency sits at zero'),
                           ('direct sampling', 'sampling the antenna signal without a tuner'), ('bias tee', 'a circuit that puts direct current on the antenna cable to power an amplifier'),
                           ('TCXO', 'a temperature-compensated crystal oscillator, used as a stable clock'), ('ppm', 'parts per million; 1 ppm of 100 MHz is 100 Hz'), ('FFT bin', 'one frequency step in a spectrum: sample rate divided by number of samples'), ('mixer', 'a stage that multiplies a signal by a tone and so shifts its frequency'), ('intermediate frequency (IF)', 'the fixed frequency to which a tuner moves every station'),
                           ('image', 'an unwanted frequency that the mixer moves to the same place as the wanted one'), ('decimation', 'filtering a signal and keeping fewer samples'), ('window', 'a smooth fade applied to samples before a Fourier transform'), ('waterfall (radio)', 'a picture of spectra over time'), ('EEPROM', 'a small permanent memory; here it holds the receiver’s names and serial number')],
                  part='rf', file='92c-sdr-basics.gm',
                  needs=['rf-physics', 'py-basics', 'py-modules'],
                  summary=[
                      'A software-defined radio hands over raw measurements and leaves the rest to software. The RTL-SDR Blog V3 is a receiver only: it has no transmit chain.',
                      'The tuner moves every station to one intermediate frequency. The sampler then makes two numbers for every moment, I and Q, which together give the position of a pointer on a circle.',
                      'The sample rate is the width of the window you can see. A signal outside that window can wrap round and appear as an alias. Changing the sample rate is a practical test: a real signal keeps its frequency and an alias moves.',
                      'A discrete Fourier transform compares the samples with test wheels that turn at known speeds. A waterfall stacks those spectra over time. Gain is set from the samples: too little and the signal hides in rounding, too much and the samples are cut off.',
                      'Below about 24 MHz the V3 samples the antenna signal directly, and the spectrum folds at 14.4 MHz. The bias tee puts power on the antenna cable and is switched on only with a compatible amplifier. A clock error moves every frequency in proportion.',
                  ])
