from rf import *

# The physics that the other chapters of Wireless and Radio rely on, and the evidence labels they use. Lab: rflink (src/ws-9-rf-b.js).

blocks = [
    P('''[Defending Your Mac and Servers](#defend) ended with what goes in and out through a socket. Radio goes through the wall. A phone shows full bars and the page will not load. A sensor works on the desk and dies in the garden. A sniffer hears a device in the next room and misses the one beside it. None of these is a protocol problem, and no packet capture will explain them. The explanation is in the layer below the first header: how a radio wave gets from one antenna to another, and what is left of it when it arrives.
    The [Wi-Fi](#wifi), [Bluetooth](#ble), [Zigbee and Thread](#lowpower) and [LoRa](#lora) chapters, later in this part, start at the frame. This one starts underneath and stops where they begin. You need arithmetic with logarithms, which the chapter teaches, and nothing else. The chapters after this one put the same ideas to work, some with those protocols and some with three instruments: a Wi-Fi adapter, a software-defined radio (SDR) and a small Bluetooth and 802.15.4 dongle.'''),
    permission('This chapter only calculates. When you do experiment, a receiver is almost always harmless and a transmitter is always regulated.'),
    no_hardware('Every example is a calculation that you can run and change.'),
    P('''Claims about hardware carry a label in this part of the book. **[DS]** comes from a datasheet or official technical documentation. **[VM]** is vendor marketing. **[CR]** was reported by users, distributors or developers on public lists. **[LD]** depends on your lab: the kernel, firmware, country or room. This chapter needs only the first. The others come up with the instruments. The sources were read in December 2026.'''),

    H2('Waves, frequency and size', 'waves'),
    P('''A transmitter pushes electrons up and down an antenna. That makes an electric and a magnetic field which leave the antenna and travel outward at the speed of light. Another antenna in their path has *its* electrons pushed up and down, a tiny amount. That is the whole link. Everything else in this part of the book is about doing it on purpose and reading the result.
    **Frequency** is how many times a second the push repeats, measured in hertz (Hz). **Wavelength** is how far the wave travels in one repetition. They are two views of one thing, because the speed is fixed:'''),
    ASCII('''
      wavelength  =  speed of light / frequency

      λ (metres)  =  300 / f (MHz)                 ⟪d:close enough for every use in this book⟫

      ⟪b:433.92 MHz⟫  ├──────────────────────────── 69 cm ────────────────────────────┤
      ⟪b:868 MHz⟫     ├──────────── 35 cm ──────────┤
      ⟪b:2.44 GHz⟫    ├── 12 cm ──┤
      ⟪b:5.95 GHz⟫    ├ 5 cm ┤
    '''),
    P('''Wavelength is not trivia. It sets the size of an efficient antenna (a quarter or half of it), what a wave can bend around (things smaller than it) and what it reflects from (things larger than it). A 433 MHz sensor signal bends round furniture that throws a hard shadow at 6 GHz. That one fact explains most of the differences in range that people notice between systems.'''),
    RUN('''
    bands = [("car key, sensor", 433.92), ("LoRa, Z-Wave (EU)", 868.1), ("aircraft ADS-B", 1090.0),
             ("Bluetooth, Zigbee, Wi-Fi", 2440.0), ("Wi-Fi 5 GHz", 5180.0), ("Wi-Fi 6 GHz", 5955.0)]

    for name, mhz in bands:
        wave = 299.792458 / mhz * 100
        print(f"{name:26} {mhz:8.2f} MHz  wave {wave:5.1f} cm  quarter {wave / 4:5.1f} cm")
    '''),
    P('''Look at the quarter wavelengths. The stubby antenna on a Wi-Fi adapter is a few centimetres long because 2.4 and 5 GHz need only that. The wire in a 433 MHz sensor is about 17 cm, often coiled up to fit. If you put a Wi-Fi antenna on an SDR and tune to 433 MHz, it will still hear something, but badly, because it is far too short for the wave.'''),
    TABLE(['Name', 'Range', 'What this part of the book finds there'], [
        ['HF', '3 to 30 MHz', 'shortwave broadcasts and amateur radio; the RTL-SDR reaches it by [direct sampling](#sdr-basics/direct), later in this part'],
        ['VHF', '30 to 300 MHz', 'FM broadcast (88 to 108 MHz), air traffic voice (118 to 137 MHz)'],
        ['UHF', '300 MHz to 3 GHz', '433, 868 and 915 MHz sensors, ADS-B (aircraft identity and position) at 1090 MHz, and the whole 2.4 GHz band'],
        ['SHF', '3 to 30 GHz', 'Wi-Fi at 5 and 6 GHz; beyond the RTL-SDR, which stops at 1766 MHz [DS]'],
    ], 'Band names, from the International Telecommunication Union'),
    CALLOUT('why', 'No single instrument covers all of it', 'The RTL-SDR stops well below 2.4 GHz, so it cannot see Wi-Fi, Bluetooth or Zigbee at all. The Wi-Fi adapter sees 2.4 GHz but only frames that are Wi-Fi. The nRF52840 dongle sees 2.4 GHz but only Bluetooth LE, 802.15.4 and a few relatives. This part needs three instruments because they overlap so little.'),

    H2('Decibels: adding instead of multiplying', 'decibels'),
    P('''Radio power covers an absurd range. An access point sends 100 milliwatts and a phone in the next room works happily with a ten-millionth of a milliwatt. Written out, that is `100` and `0.0000001`. Engineers write `+20 dBm` and `−70 dBm` instead.
    A **decibel** (dB) is a *ratio*, on a logarithmic scale: `10 × log10(P2 / P1)`. **dBm** is a *power*, given as the ratio to one milliwatt. The reward is that multiplying powers becomes adding decibels, so a whole radio link can be worked out by adding and subtracting whole numbers.'''),
    TABLE(['Change in dB', 'Power is multiplied by', 'Say it as'], [
        ['+3', '2 (1.995)', 'double'],
        ['+10', '10', 'ten times'],
        ['+20', '100', 'a hundred times'],
        ['−3', '0.5', 'half'],
        ['−10', '0.1', 'a tenth'],
        ['−30', '0.001', 'a thousandth'],
        ['+6 (= 3 + 3)', '4', 'four times'],
        ['+7 (= 10 − 3)', '5', 'five times'],
    ], 'Two rules, +3 and +10, are enough to work out all the others'),
    RUN('''
    import math

    def dbm(milliwatts): return 10 * math.log10(milliwatts)
    def milliwatts(dbm): return 10 ** (dbm / 10)

    for mw in (1000, 100, 2, 1, 0.5, 0.0000001):
        print(f"{mw:>12.7f} mW = {dbm(mw):+6.1f} dBm")
    print()
    print("-41 dBm is", f"{milliwatts(-41):.2e}", "mW")
    print("-78 dBm is", f"{milliwatts(-78):.2e}", "mW")
    print("ratio     ", round(milliwatts(-41) / milliwatts(-78)))
    '''),
    P('''The last three lines use two readings from a capture you will open in [Capture, Monitor Mode and Injection](#rfdev-wifimon): your own access point at −41 dBm and a neighbour’s at −78 dBm. Thirty-seven decibels does not sound like much. It is a factor of five thousand.'''),
    CALLOUT('gotcha', 'dB and dBm are different things', '“The signal is 20 dB” means nothing: 20 dB more than what? “The signal is −60 dBm” is a power. You may add dB to dBm (a power, changed by a ratio) and get dBm. You may subtract dBm from dBm and get dB. You may never add two dBm values: `20 dBm + 20 dBm` is not 40 dBm. Two equal transmitters give 23 dBm, twice the power.'),
    TABLE(['Unit', 'Relative to', 'Where you meet it'], [
        ['dBm', '1 milliwatt', 'transmit power, receive level, the antenna signal in Radiotap, the capture header a Wi-Fi radio adds'],
        ['dBi', 'an imaginary antenna that radiates equally in all directions', 'antenna gain'],
        ['dBFS', 'the largest number a digital converter can write', 'SDR spectrum displays and sound files; always 0 or less'],
        ['dB', 'nothing: a plain ratio', 'loss, gain, signal-to-noise ratio'],
    ], 'The letters after dB say what is being compared'),

    H2('What an antenna does', 'antennas'),
    P('''An antenna does not add power. It has no battery. When a box says “5 dBi gain”, it means that the antenna takes the energy that would have gone everywhere and sends more of it in some directions and less in others. A torch and a bare bulb can use the same battery.
    A simple stick antenna, a **dipole**, radiates strongly out from its sides and hardly at all from its ends. Seen from outside, the pattern is a ring doughnut with the antenna through the hole:'''),
    ASCII('''
        a low-gain stick (about 2 dBi)          a high-gain stick (5 dBi and more)

                ⟪d:weak⟫                                    ⟪d:weak⟫
              ⟪b:.-~~-.⟫ ⟪y:‖⟫ ⟪b:.-~~-.⟫                                ⟪y:‖⟫
             ⟪b:(      )⟫⟪y:‖⟫⟪b:(      )⟫                    ⟪g:<============⟫⟪y:‖⟫⟪g:============>⟫
              ⟪b:`-..-´⟫ ⟪y:‖⟫ ⟪b:`-..-´⟫                                ⟪y:‖⟫
                ⟪d:weak⟫                                    ⟪d:weak⟫

        ⟪d:a thick ring: forgiving⟫               ⟪d:a thin disc: far, but only sideways⟫
    '''),
    P('''Three practical rules follow. First, **do not point a stick antenna at the thing you want to hear**: its end is its deaf spot. Stand it so that its side faces the target. Second, higher gain means a flatter pattern, so a high-gain stick on the ground floor may hear the building opposite and miss the room upstairs. Third, gain works in both directions: it helps receiving exactly as much as transmitting.'''),
    H3('Polarisation', 'polarisation'),
    P('''The wave leaves with its electric field lined up with the antenna wire. A receiving antenna turned at a right angle to that catches very little of it, in theory nothing and in a real room perhaps 10 to 20 dB less, because reflections twist some of the energy round. If a capture is weak, rotate the antenna by 90 degrees before you buy a bigger one. This is also why access points have several antennas set at different angles.'''),
    H3('Matching, cable and connectors', 'matching'),
    P('''A radio, its cable and its antenna are built for the same **impedance**, 50 ohms in this equipment. Where the impedance changes suddenly, part of the wave is reflected back instead of going on. For a receiver this is a loss. For a transmitter it can mean heat in the wrong place, which is why a transmitter should not be run without an antenna.
    Cable loses signal too, and loses more at higher frequency. A few metres of thin cable can cost several decibels at 6 GHz, more than the better antenna at the end of it gained. For a receiver, a short cable with an ordinary antenna usually wins.'''),
    TABLE(['Connector', 'Outside of the jack', 'Centre of the jack', 'Found on'], [
        ['SMA jack', 'thread on the outside', 'a hole', 'the RTL-SDR Blog V3 [DS]'],
        ['RP-SMA jack', 'thread on the outside', 'a **pin**', 'the Alfa adapter [DS] and most Wi-Fi equipment'],
    ], 'Two connectors that screw together perfectly and do not connect'),
    CALLOUT('gotcha', 'The antenna that fits and does nothing', 'An RP-SMA antenna, the kind that comes with a Wi-Fi adapter, screws neatly on to an SMA jack. Both sides then have a hole in the centre, so no metal touches. Everything looks right, and the SDR hears only the strongest signals, weakly. Look into both centres: exactly one of them must have a pin.'),

    H2('The link budget', 'budget'),
    P('''Now put the numbers together. A **link budget** is a bank statement for radio power. Start with what the transmitter sends, add the gains, subtract the losses, and see whether enough is left for the receiver:'''),
    ASCII('''
      ⟪b:transmit power⟫        +16 dBm
      ⟪g:+ antenna gain⟫         +5 dB
                          ────────
      ⟪y:radiated (EIRP)⟫       +21 dBm      what leaves the antenna in its best direction;
                                      radio rules usually limit this figure
      ⟪r:- free space loss⟫     −67 dB       distance and frequency
      ⟪r:- walls⟫               −12 dB       two light walls, an estimate
      ⟪g:+ antenna gain⟫         +2 dB       at the receiver
                          ────────
      ⟪b:received⟫              −56 dBm
      ⟪d:- sensitivity⟫        −(−82) dB      the weakest level this receiver can decode at this rate
                          ────────
      ⟪g:margin⟫                +26 dB       comfortable
    '''),
    P('''**EIRP** is the effective isotropic radiated power: transmit power plus antenna gain, in the direction the antenna favours. Radio rules usually limit this figure.
    **Free space path loss** is the largest entry. The wave spreads over an ever larger sphere, and the antenna catches a fixed area of it. In decibels, with distance in metres and frequency in megahertz:'''),
    TEXT('''
    loss (dB) = 20 × log10(distance in m) + 20 × log10(frequency in MHz) − 27.55
    '''),
    P('''The `20 × log10` has two consequences worth remembering. **Double the distance and you lose 6 dB.** **Double the frequency and you also lose 6 dB** (strictly, because a matched antenna for the higher frequency is smaller and catches less). At the same power and distance, a 6 GHz signal arrives about 8 dB weaker than a 2.4 GHz one before it has met a single wall.'''),
    RUN('''
    import math

    def path_loss(metres, mhz):
        return 20 * math.log10(metres) + 20 * math.log10(mhz) - 27.55

    print("metres   433 MHz  2437 MHz  5180 MHz  5955 MHz")
    for metres in (1, 2, 5, 10, 20, 50, 100):
        row = [path_loss(metres, f) for f in (433.92, 2437, 5180, 5955)]
        print(f"{metres:6}" + "".join(f"{x:10.1f}" for x in row))
    '''),
    P('''Read down any column: the first metre costs about 40 dB at 2.4 GHz, and the next 99 metres cost another 40. This is why moving a sniffer from ten metres to one metre is worth far more than any antenna: 20 dB, for free.'''),
    WIDGET('rflink'),
    P('''Start with the fastest Wi-Fi rate at 10 m with one wall: it just fails. Remove the wall, and it works with little to spare. Now change to the slowest rate at 2.4 GHz and look at the margin. Move away and add walls until it reaches zero. Most of the difference comes from one line, the level that is **needed**. That is the receiver’s **sensitivity**, and the next section explains where it comes from.'''),
    CALLOUT('why', 'Free space is the best case', 'The formula describes two antennas in empty space. Indoors, distance usually costs more: walls absorb, floors reflect, people move about. Treat the formula as a limit. If a real reading is *stronger* than the formula allows, one of your inputs is wrong: a distance, a gain or the transmitter’s power. If it is weaker, the room is doing what rooms do.'),
    TABLE(['Obstacle', 'Rough loss at 2.4 GHz', 'At 5 to 6 GHz'], [
        ['Plasterboard wall', '3 to 4 dB', 'a little more'],
        ['Wooden door', '3 to 4 dB', '5 to 7 dB'],
        ['Brick wall', '6 to 10 dB', '10 to 20 dB'],
        ['Concrete wall or floor', '10 to 20 dB', '20 to 40 dB'],
        ['Metal, foil-backed insulation, coated glass', 'often a complete block', 'often a complete block'],
        ['A person in the way', '3 to 6 dB', 'more'],
    ], 'Ballpark figures only. Published measurements vary widely with thickness and moisture, so measure your own wall before you rely on one.'),

    H2('Noise and sensitivity: what is weak?', 'noise'),
    P('''Why can a receiver not just amplify a weak signal until it is strong? Because it amplifies the noise with it. Every warm object, the antenna and the receiver’s own first transistor included, produces radio noise. At room temperature the amount is known exactly: **−174 dBm in every hertz of bandwidth**. A receiver that listens to a wider band collects more of it:'''),
    TEXT('''
    noise floor (dBm) = −174 + 10 × log10(bandwidth in Hz) + noise figure of the receiver (dB)
    '''),
    P('''The **noise figure** is the noise that the receiver adds by itself, typically a few decibels. What matters for decoding is the distance between the signal and this floor, the **signal-to-noise ratio** or SNR. Each modulation needs a certain minimum. Add that minimum to the noise floor and you have the **sensitivity** in the last line of the link budget.'''),
    RUN('''
    import math

    def noise_floor(hz, figure=6):
        return -174 + 10 * math.log10(hz) + figure

    systems = [("LoRa, SF12", 125e3, -20), ("802.15.4", 2e6, 0), ("Bluetooth LE 1M", 1e6, 8),
               ("Wi-Fi 20 MHz, slowest", 20e6, 4), ("Wi-Fi 80 MHz, fastest", 80e6, 35)]

    print("system                    noise   needs   sensitivity")
    for name, hz, snr in systems:
        n = noise_floor(hz)
        print(f"{name:24} {n:6.0f} {snr:+6} dB {n + snr:8.0f} dBm")
    '''),
    P('''The figures for “needs” are typical textbook values, not promises, but the pattern is real, and it is the most useful table in this chapter. LoRa can work *below* the noise, because it spreads each **symbol**, one burst of the wave that carries one or more bits, over a long time. The fastest Wi-Fi rate needs a signal several thousand times stronger than the noise, over a band 640 times wider than LoRa’s. **You can buy range with speed, and nothing else in radio is as cheap.** Nordic’s own figures for the nRF52840 show the same trade on a single chip: −95 dBm for Bluetooth LE at 1 Mb/s and −103 dBm at 125 kb/s [DS].'''),
    H3('A hard limit', 'shannon'),
    P('''How fast could a perfect system go? Claude Shannon answered that in 1948. The capacity depends only on bandwidth and SNR:'''),
    RUN('''
    import math

    def capacity_mbps(mhz, snr_db):
        return mhz * math.log2(1 + 10 ** (snr_db / 10))

    for mhz in (20, 80):
        for snr in (0, 10, 20, 30, 40):
            print(f"{mhz} MHz at {snr:2} dB SNR: {capacity_mbps(mhz, snr):7.1f} Mb/s for each stream")
    '''),
    P('''Four times the bandwidth collects four times the noise, so the SNR falls by 6 dB; Shannon’s capacity does not fall, but a real wide channel can still fail at the edge because its slowest rate needs a minimum SNR. That is why access points fall back to 20 MHz, and why “80 MHz” on the box is not automatically better.'''),

    H2('Overload and dynamic range: too strong is also a problem', 'overload'),
    P('''Weak signals are half the story. A receiver also has a largest signal it can handle. Above it, the amplifiers bend the waveform, and a bent waveform contains frequencies that were never transmitted. The spectrum fills with copies and mixtures of the real signals, called **intermodulation**. Everything looks alive, and most of it is false.
    The gap between the weakest and the strongest signal that a receiver can handle *at the same time* is its **dynamic range**. For a digital receiver the number of bits sets an upper limit of about 6 dB per bit. ([Why](#sound/bits).) The RTL-SDR’s 8 bits give about 50 dB before processing. If an FM station arrives 60 dB stronger than your sensor and both are inside the band, there is no gain setting that shows both properly. You need a filter in front of the receiver, or another place to stand.'''),
    ASCII('''
       ⟪d:dBm⟫
       −20 ┤ ⟪r:▓▓▓▓▓▓ overload: false signals appear ▓▓▓▓▓▓⟫
       −30 ┤
           │   ⟪g:▲⟫
           │   ⟪g:│  usable at one gain setting⟫
           │   ⟪g:▼⟫
       −80 ┤ ⟪y:░░░░░░ rounding noise of 8-bit samples ░░░░░░⟫
           │
      −105 ┤ ⟪d:thermal noise for the band⟫
    '''),
    P('''More gain moves the whole usable window down, towards weak signals, and the overload line comes down with it. Less gain moves it up. A reliable test for overload: **lower the gain by 10 dB**. A real signal drops by about 10 dB. A false one, made by overload, drops much faster or vanishes. You will use this in [SDR Fundamentals](#sdr-basics/gain).'''),

    H2('Multipath and fading: rooms full of copies', 'multipath'),
    P('''Indoors a wave arrives by many paths: straight, off the wall, off the filing cabinet, off the floor. Each copy has travelled a different distance, so it is at a different point in its cycle. Where copies agree, they add. Where they are half a wavelength apart, they cancel. This is **multipath**, and the cancelling spots are **fades**.
    Half a wavelength at 2.4 GHz is 6 cm. That is why moving a receiver by the width of a hand can change a reading by 20 dB, and why a single signal reading from one spot is a poor measurement.'''),
    P('''The program below uses Python’s `cmath` module. Each copy of the wave is a **complex number**, a pair that holds both the strength of the wave and its place in the cycle, so that two copies can add or cancel. Python writes the imaginary part with `j`.'''),
    RUN('''
    import cmath

    def level(position_cm, mhz=2437):
        wave = 29979.2458 / mhz                          # centimetres
        direct = 1.0 * cmath.exp(-2j * cmath.pi * position_cm / wave)
        wall = 0.8 * cmath.exp(-2j * cmath.pi * (400 - position_cm) / wave)
        return 20 * cmath.log10(abs(direct + wall)).real

    for cm in range(100, 113):
        db = level(cm)
        print(f"{cm} cm {db:+6.1f} dB", "#" * max(0, round((db + 16) * 1.5)))
    '''),
    P('''One direct wave and one reflection from a wall, and the level swings by more than 15 dB within a few centimetres. Nothing moved except the receiver. Radio designers fight this in three ways, and you will see all three in the coming chapters: **several antennas** (one is usually out of the fade), **many narrow carriers** instead of one wide one (**OFDM**, orthogonal frequency-division multiplexing, used by Wi-Fi) and **frequency hopping** (Bluetooth, because a fade at one frequency is usually not a fade at another).'''),
    CALLOUT('try', 'Measure it without any special equipment', 'Most systems will show the signal level of your own Wi-Fi connection. On macOS hold Option and click the Wi-Fi icon; on Linux run `iw dev wlan0 link`. Write down ten readings while you slide the laptop slowly along one metre of table. Report the median and the spread. After that you will not trust a single number again.'),

    H2('Modulation: putting bits on a wave', 'modulation'),
    P('''An unchanging wave carries no information except “I am here”. To send bits you must change something: the wave’s strength (**amplitude**), its **frequency** or its position in the cycle (**phase**). Each choice has a name, and each name appears in a chapter to come:'''),
    ASCII('''
      bits            1       0       1       1       0

      ⟪b:OOK⟫         ∿∿∿∿∿∿∿∿────────∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿────────     carrier on or off
      ⟪b:FSK⟫         ∿∿∿∿∿∿∿∿~ ~ ~ ~ ∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿~ ~ ~ ~      fast or slow
      ⟪b:PSK⟫         ∿∿∿∿∿∿∿∿∽∽∽∽∽∽∽∽∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∿∽∽∽∽∽∽∽∽     flipped upside down for 0
    '''),
    TABLE(['Modulation', 'What changes', 'Used by', 'Chapter'], [
        ['OOK, on-off keying', 'amplitude: on or off', 'doorbells, many 433 MHz sensors', '[Signals and Line Codes](#sdr-signals), later'],
        ['PPM, pulse position', 'when a short pulse occurs', 'ADS-B aircraft broadcasts', '[RF Decoding](#sdr-decode/adsb), later'],
        ['FM', 'frequency, continuously', 'broadcast radio', '[RF Decoding](#sdr-decode/fm), later'],
        ['FSK, GFSK', 'frequency, in steps; G means smoothed', 'Bluetooth LE, many sensors', '[Bluetooth and Bluetooth Low Energy](#ble/ble-phy), later'],
        ['O-QPSK with spreading', 'phase, and 32 chips for each 4 bits', 'Zigbee, Thread', '[Zigbee, Thread and Matter](#lowpower/wpan-phy), later'],
        ['CSS, chirp spread spectrum', 'a sweep that starts at different points', 'LoRa', '[LoRa and LoRaWAN](#lora), later'],
        ['QAM on OFDM carriers', 'amplitude and phase together, on many carriers at once', 'Wi-Fi', '[Know Your Wi-Fi Adapter](#rfdev-alfa/phy), later'],
    ], 'How each system in this book puts bits on the air'),
    P('''Amplitude and phase together can be drawn as a point on a flat map, with the centre meaning “no signal”. The set of allowed points is a **constellation**. Two points carry one bit. Sixteen points carry four bits. Wi-Fi 6 goes up to 1024 points, ten bits in one symbol. The closer the points, the less noise it takes to confuse one with its neighbour, and that is where the SNR requirements in the table above come from:'''),
    ASCII('''
      BPSK: 1 bit           QPSK: 2 bits          16-QAM: 4 bits

                             ⟪b:●⟫     ⟪b:●⟫               ⟪b:●  ●  ●  ●⟫
                                                   ⟪b:●  ●  ●  ●⟫
        ⟪b:●⟫  ⟪d:+⟫  ⟪b:●⟫                 ⟪d:+⟫                      ⟪d:+⟫
                                                   ⟪b:●  ●  ●  ●⟫
                             ⟪b:●⟫     ⟪b:●⟫               ⟪b:●  ●  ●  ●⟫

      about 4 dB            about 7 dB            about 14 dB of SNR
      ⟪d:+ marks the centre: no signal⟫
    '''),
    P('''The position on that map is a pair of numbers, across and up. SDR people call them **I and Q**, and [SDR Fundamentals](#sdr-basics/iq) starts there.'''),

    H2('Channel access: sharing the air', 'sharing'),
    P('''A cable belongs to its two ends. The air belongs to everybody, so each system needs a rule for whose turn it is. There are only a few ideas, and knowing which one a system uses tells you what its captures will look like:'''),
    TABLE(['Rule', 'How it works', 'Used by', 'What you see in a capture'], [
        ['Listen before talking (CSMA/CA, carrier-sense multiple access with collision avoidance)', 'wait for silence, then a random extra delay', 'Wi-Fi, Zigbee, Thread', 'irregular gaps, retries, acknowledgements'],
        ['A timetable', 'fixed moments agreed at the start', 'Bluetooth LE connections', 'packets at exact intervals'],
        ['Hopping', 'change channel all the time, so that a collision is not repeated', 'Bluetooth', 'one packet here, the next somewhere else'],
        ['Speak rarely', 'just send, and keep messages short and few', 'LoRaWAN, simple sensors', 'the same message sent several times'],
        ['Send and hope', 'random timing', 'ADS-B', 'overlapping frames that fail their CRC, the cyclic redundancy check from [Codes](#codes/checks)'],
    ], 'Whose turn is it?'),
    H3('The hidden station', 'hidden'),
    P('''Listening first only works if you can hear the others. Put an access point in the middle, a laptop at each end of the building, and the laptops may not hear each other at all. Both find the air quiet, both send, and the frames collide at the access point. This is the **hidden node** problem. It matters to you for a second reason: *your sniffer is one more position in the building*. It can hear a laptop that the access point misses, and miss a laptop that the access point hears. A capture is the view from one chair.'''),
    ASCII('''
        ⟪b:laptop A⟫ ))))        ⟪g:access point⟫        (((( ⟪b:laptop B⟫
              └── hears ──▶      hears both      ◀── hears ──┘
              ⟪r:╳ ·············· cannot hear each other ·············· ╳⟫

                     ⟪y:your sniffer, near A: B is missing from the capture⟫
    '''),
    H3('Four systems in one band', 'coexistence'),
    P('''The 2.4 GHz band runs from 2400 to 2483.5 MHz and has no owner. Wi-Fi, Bluetooth, Zigbee, Thread, cordless mice, video senders and microwave ovens all use it. This map shows why some channel choices are better than others:'''),
    ASCII('''
      MHz       2400           2420            2440            2460            2480
      Wi-Fi       ⟪b:├────── 1 ──────┤⟫   ⟪b:├────── 6 ──────┤⟫   ⟪b:├────── 11 ─────┤⟫
      BLE adv.    ⟪g:▲ 37⟫               ⟪g:▲ 38⟫                                       ⟪g:▲ 39⟫
      802.15.4      ⟪y:11⟫  ⟪y:12⟫  ⟪y:13⟫  ⟪y:14⟫  ⟪g:15⟫  ⟪y:16⟫  ⟪y:17⟫  ⟪y:18⟫  ⟪y:19⟫  ⟪g:20⟫  ⟪y:21⟫  ⟪y:22⟫  ⟪y:23⟫  ⟪y:24⟫  ⟪g:25⟫  ⟪g:26⟫
                ⟪d:15, 20, 25 and 26 fall between or beyond Wi-Fi channels 1, 6 and 11⟫
    '''),
    P('''Bluetooth’s three advertising channels sit in the gaps on purpose. Zigbee installers like channels 15, 20, 25 and 26 for the same reason. If your 802.15.4 capture shows many retries, look at which Wi-Fi channel is nearby before you suspect the devices.'''),
    RUN('''
    def overlaps(a_mhz, a_width, b_mhz, b_width):
        return abs(a_mhz - b_mhz) < (a_width + b_width) / 2

    wifi = {1: 2412, 6: 2437, 11: 2462}
    for channel in range(11, 27):
        mhz = 2405 + 5 * (channel - 11)
        hit = [n for n, centre in wifi.items() if overlaps(mhz, 2, centre, 20)]
        print(channel, mhz, "MHz", "clear" if not hit else "under Wi-Fi " + str(hit[0]))
    '''),

    H2('From physics to layers', 'layers'),
    P('''You know the [layer model](#networks). Radio adds detail below its lowest line, and this is where the instruments of this part sit. **PHY** is the physical layer: the job that turns numbers into bits. Read each column as “who does this job on that device”:'''),
    TABLE(['Job', 'Alfa Wi-Fi adapter', 'RTL-SDR V3', 'nRF52840 dongle'], [
        ['Catch the wave', 'two antennas', 'one antenna', 'a printed antenna'],
        ['Shift and amplify', 'inside the chip', 'R860 tuner', 'inside the chip'],
        ['Turn it into numbers', 'inside the chip', 'RTL2832U', 'inside the chip'],
        ['Numbers to bits (PHY)', 'inside the chip', '**your computer**', 'inside the chip'],
        ['Bits to frames, timing (link layer)', 'chip and its firmware, with the kernel’s help', '**your computer**', '**firmware that you choose**'],
        ['Frames to meaning', 'the kernel and your tools', 'your computer', 'your computer'],
        ['Can it transmit?', 'yes', 'no [DS]', 'yes, if the firmware does'],
    ], 'Three devices, one list of jobs'),
    P('''The bold cells are the reason to own more than one. The further down your computer takes over, the more you can see and the more work you must do yourself. The adapter will never show you a damaged signal, because the chip throws it away. The SDR will show you everything and understand nothing.'''),

    H2('When a signal is not there', 'trouble'),
    TABLE(['Observation', 'Physics says', 'Try'], [
        ['Weak at any distance', 'wrong antenna for the frequency, wrong connector, or crossed polarisation', 'compare the quarter wavelength; look for the centre pin; turn the antenna'],
        ['Level jumps while nobody moves the receiver', 'multipath, changed by people or doors', 'take many readings; report the median'],
        ['Good level, poor decoding', 'interference or overload, not weakness', 'lower the gain; change channel; look at the spectrum'],
        ['Signals everywhere, evenly spaced', 'overload or a noisy power supply', 'lower the gain; run from a battery; move the USB cable'],
        ['Fine on the desk, dead in the next room', 'margin too small', 'work out the budget; move closer; slow the link down'],
        ['2.4 GHz gets worse when a USB 3 disk is plugged in', 'USB 3 signalling makes noise around 2.4 GHz', 'use a USB extension cable to move the radio away'],
    ], 'Symptoms that no protocol analyser will explain'),
    P('''The last row surprises people, and you will meet it later in [Know Your Wi-Fi Adapter](#rfdev-alfa/port), because the Alfa adapter is itself a USB 3 device with a 2.4 GHz radio.'''),

    H2('Practice', 'practice'),
    EX('rf-physics-ex-budget', 'Add up a link', 'py',
       '''Write `received_dbm(tx_dbm, tx_gain, rx_gain, metres, mhz, walls_db=0)`. Use the free space formula from this chapter and return the received power in dBm. Print the result for 16 dBm, gains of 5 and 2, 10 m, 5180 MHz and 12 dB of walls, rounded to one decimal.''',
       '''
       import math

       def received_dbm(tx_dbm, tx_gain, rx_gain, metres, mhz, walls_db=0):
           loss = 20 * math.log10(metres) + 20 * math.log10(mhz) - 27.55
           return tx_dbm + tx_gain + rx_gain - loss - walls_db

       print(round(received_dbm(16, 5, 2, 10, 5180, 12), 1))
       ''',
       hints=['Gains are added, losses are subtracted. The path loss formula already gives a positive loss.'],
       why='The whole calculation is one line of additions, which is the point of decibels.',
       starter='import math\n\ndef received_dbm(tx_dbm, tx_gain, rx_gain, metres, mhz, walls_db=0):\n    return tx_dbm',
       check='''
       assert abs(received_dbm(20, 0, 0, 1, 2437) - (-20.19)) < 0.05
       assert abs(received_dbm(20, 0, 0, 2, 2437) - received_dbm(20, 0, 0, 1, 2437) + 6.02) < 0.01, "Doubling the distance costs 6 dB"
       assert abs(received_dbm(0, 3, 4, 10, 433.92, 5) - (3 + 4 - 5 - 45.2)) < 0.05
       assert "-55.7" in out
       '''),
    EX('rf-physics-ex-range', 'How far can it go?', 'py',
       '''Turn the formula round. Write `max_metres(eirp_dbm, rx_gain, sensitivity_dbm, mhz, margin_db=10)`. Return the free space distance at which the received power is still `margin_db` above the sensitivity.''',
       '''
       import math

       def max_metres(eirp_dbm, rx_gain, sensitivity_dbm, mhz, margin_db=10):
           allowed = eirp_dbm + rx_gain - sensitivity_dbm - margin_db
           return 10 ** ((allowed + 27.55 - 20 * math.log10(mhz)) / 20)
       ''',
       hints=['First find the loss you can afford. Then solve `loss = 20·log10(d) + 20·log10(f) − 27.55` for `d`.', 'The opposite of `20 * log10(d)` is `10 ** (x / 20)`.'],
       why='A budget of 10 dB more buys about three times the distance, not ten times, because distance is under a factor of 20.',
       starter='import math\n\ndef max_metres(eirp_dbm, rx_gain, sensitivity_dbm, mhz, margin_db=10):\n    return 100',
       check='''
       import math as _m
       def _rx(d, e, g, f): return e + g - (20 * _m.log10(d) + 20 * _m.log10(f) - 27.55)
       for _e, _g, _s, _f in ((20, 2, -82, 2437), (14, 0, -103, 868.1), (21, 5, -70, 5955)):
           _d = max_metres(_e, _g, _s, _f)
           assert abs(_rx(_d, _e, _g, _f) - (_s + 10)) < 0.01
       assert abs(max_metres(20, 0, -90, 2437, 0) / max_metres(20, 0, -90, 2437, 20) - 10) < 0.01
       '''),
    EX('rf-physics-ex-floor', 'Noise floor and headroom', 'py',
       '''Write `snr_db(signal_dbm, bandwidth_hz, noise_figure=6)`. Return how far the signal stands above the noise floor. Use −174 dBm per hertz.''',
       '''
       import math

       def snr_db(signal_dbm, bandwidth_hz, noise_figure=6):
           return signal_dbm - (-174 + 10 * math.log10(bandwidth_hz) + noise_figure)
       ''',
       hints=['Work out the floor first. Subtracting a negative number adds.'],
       why='The same −85 dBm signal is comfortable in 1 MHz and hopeless for fast Wi-Fi in 80 MHz.',
       starter='import math\n\ndef snr_db(signal_dbm, bandwidth_hz, noise_figure=6):\n    return signal_dbm + 174',
       check='''
       assert abs(snr_db(-85, 1e6) - 23) < 0.01
       assert abs(snr_db(-85, 80e6) - 3.97) < 0.01
       assert abs(snr_db(-100, 1, 0) - 74) < 1e-9
       '''),
    EX('rf-physics-ex-explain', 'Explain the garden sensor', 'think',
       '''A 433 MHz sensor reports happily from a desk two metres from the receiver. In the garden, 25 m away behind one brick wall, about one message in five arrives. Use a link budget to argue whether the sensor is faulty. Assume 10 dBm radiated, 0 dBi at the receiver, 10 dB for the wall, and a receiver that needs −100 dBm.''',
       '''Free space loss at 25 m and 433.92 MHz is 28.0 + 52.7 − 27.6 = about 53 dB. Received: 10 − 53 − 10 = −53 dBm, which is 47 dB above what the receiver needs. Distance and one wall do not explain the loss.
So look for something the budget left out: the sensor’s antenna is probably far less efficient than 0 dBi or badly turned (test: rotate it), its battery may be weak in the cold, or a strong local signal is blocking the receiver (test: look at the spectrum with the sensor switched off). “Faulty” is possible, but “too far” is not supported by the numbers.''',
       hints=['20·log10(25) is about 28, and 20·log10(433.92) is about 52.7.', 'If the margin is large, the cause is not on the list you calculated.'],
       why='A budget is most useful when it rules something out. Forty-seven decibels of margin is a strong statement that distance is not the problem.'),
    CHECK('rf-physics-checkpoint', 'Radio before protocols',
          Q('A signal goes from −50 dBm to −53 dBm. What happened to its power?', [('It fell by 3 per cent', False), ('It halved', True), ('It fell to a third', False)], 'Three decibels is a factor of two.'),
          Q('You double the distance in free space. The received signal…', [('halves', False), ('falls by 6 dB, to a quarter', True), ('falls by 20 dB', False)], 'The energy spreads over four times the area.'),
          Q('Why does a wide channel need a stronger signal?', [('It collects more noise', True), ('Wide channels use more electricity', False), ('The antenna must be longer', False)], 'Noise power grows with bandwidth: 10·log10 of the ratio.'),
          Q('An RP-SMA antenna screws on to your SDR’s SMA jack, and reception is terrible. Why?', [('The SDR needs a driver update', False), ('Neither centre has a pin, so nothing connects', True), ('RP-SMA works only at 5 GHz', False)], 'Look into both centres before you use an unknown antenna.'),
          Q('You lower the gain by 10 dB and a mystery signal drops by 30 dB. What was it?', [('A weak but real station', False), ('Probably a product of overload in the receiver', True), ('An encrypted signal', False)], 'A real signal follows the gain. Intermodulation falls faster.'),
          Q('Your sniffer hears laptop A and never laptop B. What does that show about B?', [('It is switched off', False), ('Only that the sniffer did not hear it from there', True), ('It uses another password', False)], 'A capture is the view from one position.')),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('''You can now estimate whether a signal *should* be there, which turns “I hear nothing” from a mystery into a question with a number in it. To answer it you need an instrument that shows the wave itself. Next: [SDR Fundamentals: RTL-SDR V3 and IQ Samples](#sdr-basics) turns a cheap television receiver into one.'''),
]

CHAPTER = chapter('rf-physics', 'Radio from the Ground Up: Waves, Decibels and Link Budgets',
                  'Work out whether a signal should be there: wavelength, dBm, antennas, path loss, noise, interference and the ways bits ride on a wave',
                  'defend', 95,
                  ['Convert between frequency, wavelength, milliwatts and dBm', 'Build a link budget and find the margin', 'Explain why speed, range and bandwidth trade against each other', 'Tell weakness, interference, overload and multipath apart', 'Name the modulation and sharing rule behind each wireless system in this book'],
                  blocks, [('wavelength', 'the distance a wave travels in one cycle; about 300 divided by the frequency in MHz, in metres'), ('decibel (dB)', 'a ratio on a logarithmic scale: +10 dB is ten times the power, +3 dB twice'), ('dBm', 'power compared with one milliwatt'), ('dBi', 'antenna gain compared with an antenna that radiates equally in every direction'),
                           ('EIRP', 'effective radiated power in the antenna’s best direction: transmit power plus gain'), ('path loss', 'how much weaker a signal is after crossing a distance'), ('noise floor', 'the noise power in the receiver’s bandwidth, below which most signals cannot be decoded'), 
                           ('sensitivity', 'the weakest signal a receiver can decode at a given data rate'), ('dynamic range', 'the gap between the weakest and strongest signals a receiver can handle at once'), ('intermodulation', 'false signals created when strong ones overload a receiver'), ('multipath', 'copies of a signal arriving by different routes, adding or cancelling'),
                           ('polarisation', 'the direction of the wave’s electric field, set by how the antenna is held'), ('constellation', 'the set of amplitude and phase points a modulation may use'), ('hidden node', 'a station that others cannot hear, so listening before talking fails')],
                  part='rf', file='920-rf-physics.gm', level='core',
                  needs=['networks', 'py-basics', 'py-modules'],
                  summary=[
                      'A radio link is a wave that leaves one antenna and arrives, weaker, at another. Frequency and wavelength are two views of one thing, and wavelength sets the size of an efficient antenna.',
                      'A decibel is a ratio on a logarithmic scale. dBm is a power compared with one milliwatt. A whole link can be worked out by adding and subtracting.',
                      'A link budget starts with the transmitted power, adds the gains, subtracts the losses, and asks whether enough is left for the receiver. Free space path loss is the largest entry: double the distance and you lose 6 dB.',
                      'Noise decides what is weak. The gap between the signal and the noise floor is the signal-to-noise ratio. Too strong a signal overloads the receiver and fills the spectrum with false copies.',
                      'Indoors a wave arrives by many paths. Copies add or cancel, so a single reading from one spot is a poor measurement. Bits ride on a wave by changing its amplitude, frequency or phase, and systems share the air by a few simple rules.',
                  ])
