from lib import *
import base64, hashlib
from pathlib import Path

LABS = Path(__file__).resolve().parents[1] / 'labs/circuits'


def shipped(name):
    data = (LABS / name).read_bytes()
    return {'name': name, 'sha': hashlib.sha256(data).hexdigest(), 'b64': base64.b64encode(data).decode()}


blocks = [
    P('On a circuit board the chip has a crowd round it: tiny blocks, a silver can, perhaps a box that clicks. [Embedded Hardware](#hw-embedded) asked what the pins said. This chapter asks what stands between the pins and the world, and what each of those parts is for. All of it is calculation or simulation.'),
    P('A chef is useless without taps, timers and fuses. So is a chip.'),
    CALLOUT('warn', 'Read and simulate; leave equipment closed.', 'Nothing in this chapter asks you to open or probe anything. Do not open equipment that plugs into the mains: a capacitor inside can stay charged after the plug is out.'),

    H2('A loop, resistance and Ohm’s law', 'loop'),
    P('Current flows only round a complete path: out of the source, through the parts, back again. Break it anywhere and it stops everywhere. [Voltage, current and ground](#hw-embedded/voltage) said what the first two are on a pin. The third quantity is **resistance**, how hard a part makes it for current to pass, in ohms (Ω). A part made to have a certain resistance is a **resistor**. For it the three quantities are tied by **Ohm’s law**: voltage = current × resistance, V = I × R. Current is counted in amperes (A). Small letters in front of a unit make it smaller or larger: m is a thousandth, µ a millionth, n a billionth, p a millionth of a millionth, and k is a thousand. Put 5 V across 1 kΩ and 5 mA flows.'),
    ASCII('''
     +5 V ──→ [ ⟪m:R = 1 kΩ⟫ ] ───┐
       ↑        V = I × R     │
       └─────── ⟪y:5 mA⟫ ─────────┘     ⟪d:one break anywhere: 0 mA everywhere⟫
    '''),
    P('It is a narrow stretch of pipe: the same pump pushes less water through it.'),
    P('The part also gets warm. **Power**, in watts, is voltage × current: here 25 mW. Every part has a power rating, and past it the part overheats. The same calculation gives a [USB port’s budget](#rfdev-alfa/port). (The 50 ohms of an [antenna cable](#rf-physics/matching) is impedance, which concerns waves. It is not the value of a resistor.)'),
    RUN('''
    volts = 5.0
    for ohms in (250, 1_000, 10_000):
        amps = volts / ohms
        print(f"{ohms} ohm: {amps * 1000:g} mA, {volts * amps * 1000:g} mW")
    ''', out='250 ohm: 20 mA, 100 mW\n1000 ohm: 5 mA, 25 mW\n10000 ohm: 0.5 mA, 2.5 mW'),
    P('Ohm’s law describes resistors, not everything. The current in a diode, which comes later, does not grow in proportion to its voltage, so V = I × R cannot be used on it directly.'),

    H2('In series and in parallel', 'series-parallel'),
    P('Two parts are in a **series circuit** when the same current must pass through one and then the other. Resistances add, and the voltage is shared in proportion. They are in a **parallel circuit** when both stand across the same two points. Each gets the full voltage and takes its own current. The total current is the sum, so the combined resistance is smaller than either. Turnstiles in a row slow a queue; side by side they speed it.'),
    TABLE(['1 kΩ and 2 kΩ on 5 V', 'In series', 'In parallel'], [
        ['Resistance of the two together', '3 kΩ', '667 Ω'],
        ['Current from the supply', '1.67 mA', '7.5 mA'],
        ['The 1 kΩ', '1.67 V, 1.67 mA', '5 V, 5 mA'],
        ['The 2 kΩ', '3.33 V, 1.67 mA', '5 V, 2.5 mA'],
    ]),
    P('Two rules settle any network. What flows into a junction flows out of it. And round any loop, the voltage rises and falls add to zero.'),
    P('One use at once: a light-emitting diode (LED) on a pin needs a resistor in series. Take a teaching LED that always drops 2.0 V, a 3.3 V pin and a wanted 5 mA. The resistor gets the remaining 1.3 V, so R = 1.3 / 0.005 = 260 Ω. The next common size, 270 Ω, gives 4.8 mA.'),
    ASCII('''
     3.3 V pin ──[ ⟪m:270 Ω⟫ ]────[ ⟪y:LED⟫ ]─── 0 V
                  1.3 V        2.0 V
    '''),
    WIDGET('circloop', id='circ-loop', title='Two resistors, two ways', about='Wire them in series and in parallel, change R2, then break its wire. Predict the current from the supply before you look.'),

    H2('The voltage divider', 'divider'),
    P('Take two resistors in series and tap the point between them. That is a **voltage divider**: the tap sits at V × R2 / (R1 + R2). Two 10 kΩ resistors turn 5 V into 2.5 V. It is a landing on a stair, whose height depends on how the steps are shared. This is how a knob or a light sensor becomes a voltage that a chip can read; a [converter](#sound/sampling) then makes it a number.'),
    ASCII('''
     5 V ───[ ⟪m:R1⟫ ]───┬───[ ⟪y:R2⟫ ]─── 0 V
                     │
                     └──→ V out        ⟪d:(a load sits here, beside R2)⟫
    '''),
    P('The formula assumes that nothing else draws current from the tap. Anything that does is a **load**, and it stands in parallel with R2. A 10 kΩ load takes the same current as a 10 kΩ R2, so the two together act as 5 kΩ. The tap then sits at 5 V × 5 / (10 + 5) = 1.67 V. With a 1 MΩ load it is 2.49 V. So a divider carries information, not power.'),
    P('Real resistors also differ from their label. With nothing on the tap, 10 kΩ over 15 kΩ should give 3.00 V. Let each be up to 5 % off:'),
    RUN('''
    def tap(vin, r1, r2):
        return vin * r2 / (r1 + r2)
    for a in (0.95, 1.0, 1.05):
        for b in (0.95, 1.0, 1.05):
            print(f"R1 x{a}, R2 x{b}: {tap(5, 10_000 * a, 15_000 * b):.2f} V")
    ''', out='''
    R1 x0.95, R2 x0.95: 3.00 V
    R1 x0.95, R2 x1.0: 3.06 V
    R1 x0.95, R2 x1.05: 3.12 V
    R1 x1.0, R2 x0.95: 2.94 V
    R1 x1.0, R2 x1.0: 3.00 V
    R1 x1.0, R2 x1.05: 3.06 V
    R1 x1.05, R2 x0.95: 2.88 V
    R1 x1.05, R2 x1.0: 2.94 V
    R1 x1.05, R2 x1.05: 3.00 V
    '''),
    P('The result lies anywhere from 2.88 to 3.12 V. The two errors matter only when they differ.'),
    P('A divider is also the simplest level shifter for a slow signal going one way, from 5 V down to a 3.3 V input. It cannot raise a voltage, and its resistance together with the capacitance of the pin (next section) slows every edge. For anything fast or two-way, use the level shifter that [the pin’s limit](#hw-embedded/voltage) calls for.'),
    WIDGET('circdivider', id='circ-divider', title='Lean on the tap', about='Choose two resistors, then connect heavier and heavier loads. The smaller the load’s resistance, the more current it takes.'),

    H2('The capacitor: a voltage that cannot jump', 'capacitor'),
    P('[Memory](#machine/memory) showed one already: the tiny bucket that holds a bit and leaks. A **capacitor** is two conductors held apart. Push current in and charge collects, and the voltage rises. Its **capacitance** C, in farads, is charge per volt. Because filling it takes time, its voltage cannot jump.'),
    P('Charge it through a resistor and it rises fast at first, then ever more slowly, like a bucket filled from a tank by a thin hose: the nearer the levels, the slower the flow. The **time constant** τ (tau) = R × C sets the pace.'),
    ASCII('''
     V │                    ⟪m:***********************⟫   ⟪d:over 99 % at 5τ⟫
       │            ⟪m:********⟫
       │        ⟪m:****⟫   ⟪d:63 % at 1τ⟫
       │     ⟪m:***⟫
       │   ⟪m:**⟫
       │ ⟪m:**⟫
       └───────┴───────┴───────┴───────┴───────┴──→ t / τ
               1       2       3       4       5
    '''),
    RUN('''
    import math
    for n in range(1, 6):
        print(f"after {n} tau: {1 - math.exp(-n):.1%}")
    ''', out='after 1 tau: 63.2%\nafter 2 tau: 86.5%\nafter 3 tau: 95.0%\nafter 4 tau: 98.2%\nafter 5 tau: 99.3%'),
    P('10 kΩ and 100 µF give τ = 1 s. On 5 V the capacitor stands at 3.16 V after that second. Capacitors have three roles:'),
    UL('**Delay.** A reset pin is held low for a moment at power-on.',
       '**Smoothing.** A small capacitor beside each power pin of a chip is a local reserve for sudden gulps of current. As a rule, Raspberry Pi recommends 100 nF at each power pin of its RP2040 microcontroller.',
       '**Unwanted.** Wires and pins have capacitance too, so every line needs time to change.'),
    P('The capacitance of the line sets how fast a [pull-up](#hw-embedded/i2c) can raise its voltage. When a part releases an I²C line, the line follows the charging curve above. The I²C rise time is the interval between the curve’s 30 % and 70 % points, which is 0.8473 × R × C. At 100 kbit/s it may last 1,000 ns. On a 200 pF line a 10 kΩ pull-up needs 1,695 ns: too slow. 4.7 kΩ needs 796 ns.'),
    P('A very small resistor fails the other way: whoever pulls the line low must swallow the current. Take a part that sinks up to 3 mA and still holds the line at 0.4 V. On a 3.3 V supply, R must be at least (3.3 − 0.4) / 0.003 = 967 Ω.'),
    WIDGET('circrc', id='circ-rc', title='Find the pull-up', about='Look for a resistor that is quick enough and still gentle enough. Then ask for a faster bus.'),

    H2('The coil: a current that cannot jump', 'coil'),
    P('A wire wound into a coil makes a magnetic field, and the field resists change. The part is an **inductor**, its **inductance** L is measured in henries (H), and the voltage across it is L × (how fast the current changes). It is the capacitor’s mirror: here the current cannot jump. With a resistance R in the same loop, the current grows and dies with the time constant τ = L / R. Think of a heavy flywheel: slow to start, and it will not stop because you would like it to.'),
    ASCII('''
     switch closed:  the current rises gently                 ⟪m:__---⟫
     switch opens:   it wants to go on; the voltage shoots up  ⟪r:_/\\_⟫
    '''),
    P('The sharp edge: switching off a live coil demands an instant change. The coil answers with whatever voltage it takes to keep the current going, far above the supply. Take a teaching coil of 0.1 H that carries 30 mA, and stop the current in one microsecond: that is about 3,000 V. The energy, half × L × I², is only 45 µJ, but the voltage can destroy a transistor. The cure comes with the [relay](#circuits/relay).'),

    H2('Passive and active parts', 'active'),
    P('Resistors, capacitors and coils are **passive components**: they use up energy, or store it and give it back. An **active component** lets one electrical signal control the flow from a supply, so a little power can steer a lot. A transistor is the basic one. It works like a water tap: a light turn of the hand controls a flow that the hand could never push.'),
    P('[One switch](#machine/switch) used the transistor fully on or fully off. Between the two is a middle region where a small change at the control makes a larger change at the output. Digital circuits hurry through it; amplifiers live in it. Even a logic inverter, a NOT gate, amplifies there. A resistor from its output to its input holds it there: when the output rises, the input rises too, and that pulls the output down again.'),
    P('In between sits the **diode**. It passes current one way and hardly at all the other, after a small forward voltage: about 0.7 V for silicon, more for an LED. It cannot amplify. Books differ on calling it passive or active.'),
    TABLE(['Part', 'A signal steers it', 'Can amplify'], [
        ['resistor, capacitor, coil', 'no', 'no'],
        ['diode', 'no', 'no'],
        ['transistor, amplifier chip', 'yes', 'yes'],
    ]),

    H2('The amplifier: gain, and where it ends', 'amplifier'),
    P('An amplifier makes a larger copy of a signal. Its **voltage gain** is output divided by input. An **operational amplifier** greatly amplifies the difference between its + and − inputs. Raising + relative to − raises the output. A divider feeding the output back to the − input sets the overall gain to `1 + R2 / R1`. (Here R2 is the resistor on the side of the output, so the numbers are the other way round from the divider above.) With 9 kΩ and 1 kΩ that is ten times. In decibels it is 20 dB: [Sound](#sound/level) uses the rule and [Decibels](#rf-physics/decibels) explains the scale.'),
    ASCII('''
     signal ────────────→│+⟪m:╲⟫
                         │  ⟪m:╲⟫
                         │  ⟪m:/⟫───┬───→ output = signal × (1 + R2 / R1)
                 ┌──────→│-⟪m:/⟫    │
                 ├───[ ⟪y:R2⟫ ]─────┘
               [ ⟪y:R1⟫ ]
                 │
           resting level
    '''),
    P('The output cannot pass the two supply voltages, the **supply rails**, because the amplifier has nothing beyond them to make a voltage from. A wanted peak outside them comes out flat ([clipping](#sound/bits)). It is like enlarging a drawing on a copier: past the edge of the paper, the rest is simply gone.'),
    P('Take a 5 V supply. The signal, the foot of R1 and the output all rest in the middle, at 2.5 V, and the gain counts only the swing round that level. There are 2.5 V of room each way:'),
    RUN('''
    import math
    gain, room = 10, 2.5
    for peak_in in (0.1, 0.2, 0.4):
        wanted = gain * peak_in
        flat = 0 if wanted <= room else 1 - 2 / math.pi * math.asin(room / wanted)
        print(f"{peak_in} V in: wants {wanted:g} V peak, flat {flat:.0%} of the time")
    ''', out='0.1 V in: wants 1 V peak, flat 0% of the time\n0.2 V in: wants 2 V peak, flat 0% of the time\n0.4 V in: wants 4 V peak, flat 57% of the time'),
    P('An amplifier also enlarges the noise that arrives with the signal and adds some of its own; [Noise](#rf-physics/noise) says where it comes from. The first stage of a radio receiver, the [low-noise amplifier](#sdr-basics/chain), is chosen to add as little as possible.'),
    WIDGET('circamp', id='circ-amp', title='Ask for too much', about='Raise the input or the gain until the output meets its rails.'),

    H2('The oscillator: a circuit that will not sit still', 'oscillator'),
    P('Feed an amplifier’s output back to its input so that each swing pushes the next, and it keeps swinging with no input but power: an **oscillator**. You need gain to replace what is lost, and feedback that arrives in step. A child on a swing works the same way: each push keeps it going, and the swing sets the pace.'),
    P('The simplest digital one is a ring of an odd number of NOT gates. Each inverts after a short delay, so no settled state exists.'),
    ASCII('''
     ┌──⟪m:|>o⟫──⟪m:|>o⟫──⟪m:|>o⟫──⟪m:|>o⟫──⟪m:|>o⟫──┐
     └───────────────────────────┘   ⟪d:odd count: never at rest⟫
    '''),
    P('This program starts with every output at 0 and lets one gate after the other look at its input, 10 ns each:'),
    RUN('''
    def ring(n, delay_ns=10):
        out, changes = [0] * n, []
        for step in range(200):
            i = step % n                      # one gate at a time, in order
            new = 1 - out[i - 1]
            if i == 0 and new != out[0]:
                changes.append(step * delay_ns)
            out[i] = new
        return changes

    for n in (3, 4, 5):
        t = ring(n)
        print(n, "gates:", "settles" if t[-1] < 1000 else f"period {t[-1] - t[-3]} ns")
    ''', out='3 gates: period 60 ns\n4 gates: settles\n5 gates: period 100 ns'),
    P('A period of 100 ns is 10 MHz. Four gates settle and stay, much like the [latch](#machine/remember). A ring costs almost nothing, but its delay moves with voltage, temperature and the individual chip. The ring oscillator inside the RP2040 runs at about 6.5 MHz when the chip starts, and the datasheet guarantees only 1.8 to 12 MHz. The small irregularity of its beat, called jitter, is welcome elsewhere, as a source of [randomness](#crypto/rng).'),

    H2('Crystal, clock and PLL', 'clock'),
    P('For an accurate beat, let a **quartz crystal** set the frequency. Quartz bends when you apply a voltage and makes a voltage when bent, so a cut slice rings at one mechanical frequency, like a tuning fork. An inverter inside the chip keeps it ringing.'),
    P('The maker states the **load capacitance** that the crystal was tuned for. (It has nothing to do with the load on a divider; it is simply the capacitance that the crystal should see.) Two capacitors give it. For the crystal the pair counts in series, and capacitors in series give less than either: two equal ones give half. The stray capacitance of board and pins comes on top. Raspberry Pi’s 15 pF pair gives 7.5 pF. With 3 pF of assumed stray that is 10.5 pF, near the 10 pF asked for.'),
    P('The error of a clock is stated in parts per million (**ppm**). A clock that counts one extra tick per million expected ticks is 1 ppm fast. [Checking the clock](#sdr-basics/ppm) uses it on a radio tuner, and [frequency drift](#sdr-decode/drift) shows what it does to a measurement. A crystal in a watch runs at 32,768 Hz, which is 2 to the power 15. Halve it fifteen times with [flip-flops](#machine/remember) and you have one tick a second.'),
    P('A crystal gives a few megahertz, and the processor wants far more. A **phase-locked loop** (PLL) multiplies it. A second, adjustable oscillator runs fast. The loop divides that output down and compares when its edges arrive relative to the crystal’s edges. It steers the oscillator to reduce that timing difference, the phase error. More dividers then bring the fast beat down to the clock that is wanted. (These dividers count ticks and pass on every n-th one. They have no resistors.)'),
    ASCII('''
     crystal 12 MHz ─→ [ compare ] ─→ [ ⟪m:oscillator 1,500 MHz⟫ ] ─┬─→ [ ÷ 6 ] ─→ [ ÷ 2 ] ─→ ⟪y:125 MHz⟫
                            ↑                                   │
                            └───────────── [ ÷ 125 ] ───────────┘
    '''),
    RUN('''
    fast = 12_000_000 * 125
    print(f"oscillator {fast / 1e6:g} MHz, output {fast / 6 / 2 / 1e6:g} MHz")
    for ppm in (1, 30, 100):
        print(f"{ppm} ppm: {ppm * 86_400 / 1e6:.2f} s a day")
    ''', out='oscillator 1500 MHz, output 125 MHz\n1 ppm: 0.09 s a day\n30 ppm: 2.59 s a day\n100 ppm: 8.64 s a day'),
    P('The result is as wrong, in ppm, as the crystal was: the PLL multiplies the right count and the error alike. Think of a metronome and a gearbox: gears change the speed, never the metronome’s honesty.'),
    WIDGET('circclock', id='circ-clock', title='Multiply a crystal', about='These are the dividers of an RP2040. The chip allows its fast oscillator 750 to 1,600 MHz and, at its normal core voltage, an output of up to 133 MHz.'),

    H2('The relay: one circuit moves another’s switch', 'relay'),
    P('**Electromechanical** parts turn current into movement. A **relay** is a coil that pulls a small iron arm, which closes or opens metal contacts. The coil circuit and the contact circuit are separate, and that is the reason to use one. It is a bell pull: tug here, something moves there.'),
    P('Omron’s G5V-1 relay has a 167 Ω coil made for 5 V, so it takes 30 mA, about 150 mW. It is sure to operate only from 4 V, and it operates and releases within 5 ms at most. Can the pin of [the earlier example](#hw-embedded/voltage) switch it? That pin fails twice. It gives 3.3 V, which is below 4 V. And the coil would still draw 19.8 mA, more than the pin’s 16 mA. So the pin switches a transistor, and the transistor switches the coil from 5 V.'),
    ASCII('''
     +5 V ───┬────────┐
             │        │
          [ ⟪m:coil⟫ ]  [ ⟪y:diode ↑⟫ ]     ⟪d:contacts: a separate circuit⟫
             │        │                   ───o  ⟪w:/⟫  o───
             ├────────┘
     pin ──→ transistor
             │
            0 V
    '''),
    P('Across the coil goes a diode, pointing so that it does nothing while the relay is on. When the transistor opens, the coil’s current circles through the diode and dies gently, and the voltage stays near the supply plus 0.7 V. The price is time: the arm lets go later. Driver chips such as the ULN2003A have the diodes built in.'),
    WIDGET('circrelay', id='circ-relay', title='Switch a coil off', about='Take a teaching coil of 0.1 H with the 167 Ω of the relay. Choose who switches it and what stands across it. A Zener diode conducts backwards at a chosen voltage, here 12 V.'),
    P('A **Zener diode** conducts in reverse when the voltage reaches its rated value. In series with the plain diode it lets the voltage rise further, so the current dies sooner. That is worth having: contacts that part slowly wear out sooner.'),

    H2('Motors, loudspeakers and other movers', 'motion'),
    P('A wire carrying current in a magnetic field feels a force. In a **motor**, coils feel it and turn. In a motor for direct current, a rotating switch called the **commutator** swaps the current over as the coils turn, so that the push continues. Sliding contacts, the brushes, feed it. A turning motor is also a generator, one machine with two directions: it makes a **back EMF**, a voltage that opposes the supply.'),
    P('Take a teaching motor of 2 Ω on 6 V. Spinning with 5 V of back EMF it takes 0.5 A. Held still, it makes no back EMF, just as in the first instant of starting. Then 3 A flows, and 18 W heats the winding, the wire of its coils. In a large motor such a current can damage brushes and windings.'),
    ASCII('''
     [ magnet ⟪m:N⟫ ]
         ⟪y:[ coil ]⟫══╡ cone ⟪d:) ) ) )⟫     current in  ─→ the cone moves
     [ magnet ⟪m:S⟫ ]                      cone pushed ─→ voltage out
    '''),
    P('A **loudspeaker** is a coil fixed to a cone, in a magnet’s field. Current one way pushes it out and the other way pulls it in, so a changing voltage becomes [sound](#sound/waves). Turned round, it is the **dynamic microphone**: sound moves the coil, and the coil makes a voltage.'),
    P('No pin drives a loudspeaker directly. A sine wave with a peak of 2.5 V has an [RMS](#sound/level) voltage of 2.5 / √2 = 1.77 V. Across 8 Ω that is 1.77² / 8 = 0.39 W on average, and the current peaks at 312 mA.'),
    RUN('''
    for back_emf in (0, 5):
        amps = (6 - back_emf) / 2
        print(f"back EMF {back_emf} V: {amps} A, {amps ** 2 * 2} W in the winding")
    print(f"speaker: {2.5 ** 2 / 2 / 8:.2f} W, {2.5 / 8 * 1000:.0f} mA")
    ''', out='back EMF 0 V: 3.0 A, 18.0 W in the winding\nback EMF 5 V: 0.5 A, 0.5 W in the winding\nspeaker: 0.39 W, 312 mA'),
    P('The arm of a hard disk is moved by the same idea, a **voice coil**.'),

    H2('Common mistakes', 'mistakes'),
    UL('Forgetting the return path.',
       'Powering something from a divider, or calculating one without its load.',
       'Driving a coil from a pin, or without a diode.',
       'Expecting a PLL to cure a poor crystal.',
       'Using Ohm’s law on a diode.',
       'Trusting an ideal model: real parts have tolerance, temperature and limits.'),

    H2('Practice', 'practice'),
    EX('circ-ex-divider', 'A divider with a load', 'py',
       'Write `divider(vin, r1, r2, load=None)`. It returns the voltage at the tap between `r1`, on the side of the supply, and `r2`, on the side of 0 V. `load` is a third resistor from the tap to 0 V; `None` means that nothing is connected. All values are above zero. Do not round.',
       '''
       def divider(vin, r1, r2, load=None):
           low = r2
           if load is not None:
               low = r2 * load / (r2 + load)
           return vin * low / (r1 + low)
       ''',
       hints=['The load and `r2` stand across the same two points, so they are in parallel.', 'Two resistors in parallel: `a * b / (a + b)`.'],
       starter='''
       def divider(vin, r1, r2, load=None):
           return vin * r2 / (r1 + r2)      # ignores the load
       ''',
       check='''
       def close(got, want):
           return abs(got - want) < 0.001
       assert close(divider(5, 10000, 10000), 2.5), "two equal resistors, no load"
       assert close(divider(9, 2000, 1000), 3), "9 V, 2 kilohm over 1 kilohm"
       assert close(divider(5, 10000, 10000, 10000), 1.6667), "a load as large as r2"
       assert close(divider(5, 10000, 20000, 10000), 2.0), "20 and 10 kilohm in parallel"
       assert close(divider(3.3, 4700, 2200, 1000000), 1.0506), "a light load changes little, but it does change something"
       ''',
       why='With `load` the lower half of the divider is always smaller than `r2` alone, so the tap can only fall. How far depends on the load against the divider’s own resistors.'),
    EX('circ-ex-pullup', 'The pull-up window', 'py',
       'The parts on an I²C bus can sink 3 mA and then hold the line at 0.4 V. Write `pullup_range(vdd, cb, rise_max)` for a supply of `vdd` volts, a line of `cb` farads and a climb from 30 % to 70 % that may take `rise_max` seconds. Return `(low, high)`, the smallest and the largest resistor in ohms, or `None` if no resistor satisfies both.',
       '''
       def pullup_range(vdd, cb, rise_max):
           low = (vdd - 0.4) / 0.003
           high = rise_max / (0.8473 * cb)
           if low > high:
               return None
           return low, high
       ''',
       hints=['The smallest resistor comes from the current, the largest from the time.', 'The climb takes 0.8473 × R × C. Solve that for R.'],
       starter='''
       def pullup_range(vdd, cb, rise_max):
           low = (vdd - 0.4) / 0.003
           return low, 10000                # one size does not fit every bus
       ''',
       check='''
       def close(got, want):
           assert got is not None, f"there is a window: {want}"
           low, high = got
           assert abs(low - want[0]) < 0.005 * want[0] and abs(high - want[1]) < 0.005 * want[1], got
       close(pullup_range(3.3, 200e-12, 1000e-9), (967, 5901))
       close(pullup_range(5, 400e-12, 1000e-9), (1533, 2951))
       close(pullup_range(3.3, 100e-12, 300e-9), (967, 3541))
       assert pullup_range(3.3, 400e-12, 300e-9) is None, "at most 885 ohm and at least 967: nothing is left"
       close(pullup_range(3.3, 400e-12, 330e-9), (967, 974))
       ''',
       why='Capacitance and speed press the window from above, the supply voltage from below. When it closes, a different resistor does not help: the bus needs stronger parts, less capacitance or less speed.'),
    EX('circ-ex-series', 'One lamp fails', 'think',
       'Two lamps are in series on one supply. The filament of one breaks. What does the other lamp do, and why?',
       'It goes out. There is only one loop, and it is open now.',
       hints=['Follow the current from the source and back again.'],
       why='In parallel each lamp would have a loop of its own, and the second would stay lit.'),
    EX('circ-ex-reserve', 'The little capacitor', 'think',
       'The 100 nF capacitor of a chip sits right beside its power pin. Why not at the other end of the board, where there is room?',
       'A long path is a small coil: it has inductance, and that resists a sudden change of current.\nThe gulp has to come from nearby, before the long path can deliver.',
       hints=['What does a wire do when the current in it is to change suddenly?'],
       why='The capacitor is a reserve for the first instant. Placed far away, it is behind the same obstacle as the supply.'),
    EX('circ-ex-led', 'No resistor', 'think',
       'Somebody connects an LED straight from a pin to ground. Why can Ohm’s law not tell you the current, and what is missing?',
       'The LED is not a resistor: its current does not grow in proportion to the voltage.\nA resistor in series is missing. It takes the rest of the voltage and sets the current.',
       hints=['Which part of the LED circuit in this chapter had a resistance to put into V = I × R?'],
       why='Near its forward voltage a tiny increase in voltage makes a large increase in current. Something else has to hold the current back.'),
    EX('circ-ex-ring', 'Why the crystal', 'think',
       'A chip has a ring oscillator that costs nothing. Why does its board still carry a crystal for USB?',
       'The frequency of the ring moves with voltage, temperature and the individual chip.\nUSB needs an accurate clock, and a crystal gives one.',
       hints=['Between which two frequencies is the RP2040’s ring guaranteed to start?'],
       why='A PLL would not save the ring: it multiplies the frequency and keeps the error.'),
    CHECK('circ-check', 'Circuits',
          Q('3.3 V stand across 330 Ω. What current flows?', [('10 mA', True), ('1 mA', False), ('100 mA', False)], 'I = V / R = 3.3 / 330 = 0.01 A.'),
          Q('What are 3 kΩ and 6 kΩ in parallel?', [('2 kΩ', True), ('9 kΩ', False), ('4.5 kΩ', False)], 'Two paths carry more than one, so the result is smaller than either: 3 × 6 / (3 + 6) = 2.'),
          Q('A divider has 2 kΩ over 1 kΩ to ground, on 9 V. Where is the tap?', [('At 3 V', True), ('At 6 V', False), ('At 4.5 V', False)], 'The tap has the share of the lower resistor: 1 of 3 parts.'),
          Q('How far is a charging capacitor after one time constant?', [('About 63 %', True), ('50 %', False), ('100 %', False)], '1 − 1/e is 0.632. After five time constants it has over 99 %.'),
          Q('What cannot jump in a coil?', [('The current', True), ('The voltage', False), ('The resistance', False)], 'The magnetic field resists a change of current. The voltage is what jumps when somebody tries.'),
          Q('Which part is active?', [('A transistor', True), ('A capacitor', False), ('A resistor', False)], 'In a transistor one signal steers the flow from a supply.'),
          Q('Why does an amplifier’s output stop at its supply?', [('It has no higher voltage to give out', True), ('Its input stops rising', False), ('Its resistors heat up', False)], 'The two rails are all it can make a voltage from.'),
          Q('Two 22 pF capacitors stand round a crystal. What do they count as, before the stray capacitance?', [('11 pF', True), ('44 pF', False), ('22 pF', False)], 'For the crystal the pair is in series, and two equal capacitors in series give half.'),
          Q('What is the diode across a relay coil for?', [('The moment of switching off', True), ('The moment of switching on', False), ('Turning AC into DC', False)], 'It gives the current of the coil a path when the transistor opens.'),
          Q('What does a motor draw that is held still?', [('Its largest current', True), ('None', False), ('Its usual current', False)], 'It makes no back EMF, so only the resistance of the winding limits the current.')),
    PROJECT('circ-project', 'Review a small board before it is built', 'core', 75, ['netlists', 'ngspice', 'Python', 'reading requirements'],
            P('A colleague has drawn three small circuits for a board and wants to order it tomorrow. The board is invented, and each circuit holds one wrong value. Find it in a simulator, where a mistake costs nothing. You need no parts and no board: either the free simulator [ngspice](#circuits/real) or only Python 3.'),
            TABLE(['File', 'What the board needs (this project’s own requirement)'], [
                ['divider.cir', 'A sensor gives 5 V. The input behind it, 1 MΩ to 0 V, must see between 2.31 and 3.3 V'],
                ['pullup.cir', 'A line of 200 pF climbs from 30 % to 70 % of 3.3 V in at most 1,000 ns, and a part that holds it low at 0.4 V sinks at most 3 mA'],
                ['reset.cir', 'A reset line reaches 2.31 V no earlier than 5 ms and no later than 20 ms after power-on'],
            ]),
            H3('Save the files and read one'),
            WIDGET('wavedl', title='Files for the project', about='Three circuits, and a small Python program that can stand in for the simulator.',
                   files=[shipped(n) for n in ('divider.cir', 'pullup.cir', 'reset.cir', 'bench.py')]),
            P('Put all four files into a folder of their own and open a terminal there. Open `divider.cir` in an editor. The first line is a title. After that, each line down to `.control` is one part:'),
            TABLE(['Line', 'What it says'], [
                ['`V1 sensor 0 DC 5`', 'a source called V1 holds the point `sensor` 5 V above the point `0`, which is ground'],
                ['`R1 sensor pin 10k`', 'a resistor called R1 joins `sensor` and `pin`; 10 kΩ'],
                ['`R2 pin 0 100k`', 'a resistor called R2 joins `pin` and ground; 100 kΩ'],
                ['`Rin pin 0 1meg`', 'the input of the chip, 1 MΩ to ground: the load'],
            ]),
            P('The lines between `.control` and `.endc` tell the simulator what to work out and print. Leave them alone. Draw the circuit on paper from the four lines before you go on.'),
            H3('Run each file unchanged'),
            P('Use one command of each pair. Installing ngspice is described in [See it for real](#circuits/real); `bench.py` needs only Python 3.'),
            SH('''
            ngspice -b divider.cir
            ngspice -b pullup.cir
            ngspice -b reset.cir
            '''),
            SH('''
            python3 bench.py divider.cir
            python3 bench.py pullup.cir
            python3 bench.py reset.cir
            '''),
            P('ngspice prints a few lines about itself first. The result is `v(pin)` in volts, then `rise` in seconds, then `t70` in seconds, the moment at which the line reaches 70 % of 3.3 V, which is 2.31 V. `e-06` means millionths and `e-03` thousandths. `bench.py` writes the same three as “pin settles at”, “rise” and “70% after”.'),
            H3('Compare with the requirements'),
            P('Write each result beside its requirement. For `pullup.cir` also work out (3.3 − 0.4) / R1, the current of a part that holds the line low: neither tool prints it. Which circuits pass? For each one that fails, say in a sentence which value is to blame and in which direction it has to move. Decide that from the formulas of this chapter, before you try anything.'),
            H3('Change one value at a time'),
            P('Edit R1 or R2, save, run again, and go on until the circuit passes. Leave the sensor, the capacitors and `Rin` as they are: they belong to the parts on the board.'),
            CALLOUT('gotcha', 'How to write a value', 'Write `4.7k` or `15k`, and `1meg` for a million. In a netlist `1M` is a thousandth of an ohm, because capital and small letters count the same and `m` means milli. `4k7` is worse: ngspice reads 4k and says nothing, and `bench.py` stops with an error. It also stops at `15kohm` and at `0`.'),
            P('A result that is not there is also a result. ngspice prints “failed” when the line has not reached its mark by the end of the simulation: 10 µs for `pullup.cir`, 50 ms for `reset.cir`. `bench.py` prints a time over the limit instead, or “never reaches”. All of these are a fail.'),
            H3('Stretch the parts'),
            P('Real resistors are up to 5 % off. In your repaired `divider.cir`, change all three resistors by 5 % in the direction that lowers the tap, and run it. Then do the same in the direction that raises it. Does the input stay between 2.31 and 3.3 V both times? If not, choose a better R2.'),
            H3('Think about the relay on paper'),
            P('Recall why the [5 V relay](#circuits/relay) needs a transistor and diode. Now try the 3 V version with a 60 Ω coil. Can a 3.3 V pin rated for 16 mA drive it directly?'),
            H3('Write the review'),
            P('For each file write down the requirement, the first result, your change, the second result, and one thing that the model leaves out. Then compare. Other values can be right too: look at the window.'),
            TABLE(['File', 'As supplied', 'Values that pass', 'One that does'], [
                ['divider', '4.50 V: fail', 'R2 from 8.7 to 19.7 kΩ', '15k gives 2.98 V, and 2.86 to 3.10 V with 5 % parts'],
                ['pull-up', '1,695 ns and 0.29 mA: fail', 'R1 from 967 Ω to 5.9 kΩ', '4.7k gives 796 ns and 0.62 mA'],
                ['reset', '1.20 ms: fail', 'R1 from 42 to 166 kΩ', '47k gives 5.66 ms'],
            ]),
            P('The relay needs at least 4 V and would draw 19.8 mA; it lacks a transistor and a diode. The 3 V version operates, but it would draw 55 mA from a pin that may give 16 mA.'),
            P('You are finished when all three circuits pass, the divider also with 5 % parts, and when your review would convince somebody who has not run the files.')),

    H2('See it for real: a circuit simulator', 'real'),
    P('**ngspice** is a free circuit simulator, mostly under a BSD licence. It reads a **netlist**: a text file with one line per part, which names the part and the two points it joins. On a Mac with Homebrew you install it with the first line and run a file of the [project](#circuits/circ-project) with the second. These two commands were not run while this chapter was written.'),
    SH('''
    brew install ngspice
    ngspice -b pullup.cir
    '''),
    P('On Linux, ngspice 42 printed these lines, among others, for the file as it is supplied:'),
    TERM(sample=False, code='''
    $ ngspice -b pullup.cir
    t30                 =  7.133499e-07
    t70                 =  2.407946e-06
    rise = 1.694596e-06
    '''),
    P('That is the 1,695 ns of the pull-up above. Without ngspice, `python3 bench.py pullup.cir` calculates the same times.'),

    H2('Key terms and what comes next', 'glossary-and-next-steps'),
    P('Sources, read on 28 December 2026:'),
    UL('US Department of Energy handbook, Electrical Science: [volume 1](https://www.energy.gov/documents/doe-hdbk-1011-92vol1) (networks), [volume 2](https://www.energy.gov/sites/default/files/2026-04/DOE-HDBK-1011-92_VOL2.pdf) (capacitors, coils, motors)',
       '[UM10204, I²C-bus specification](https://www.nxp.com/docs/en/user-guide/UM10204.pdf), NXP: pull-ups and their limits',
       '[RP2040 datasheet](https://datasheets.raspberrypi.com/rp2040/rp2040-datasheet.pdf) and [Hardware design with RP2040](https://datasheets.raspberrypi.com/rp2040/hardware-design-with-rp2040.pdf): ring, crystal, PLL, 100 nF',
       '[G5V-1](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g5v_1.pdf), Omron, and [Component options for relay coil surge suppression](https://forum.digikey.com/t/component-options-for-relay-coil-surge-suppression/7789), DigiKey',
       '[AN2867, oscillator design guide](https://www.st.com/resource/en/application_note/an2867-oscillator-design-guide-for-stm8afals-and-stm32-microcontrollers-stmicroelectronics.pdf), ST, and [Op amp specifications](https://www.ti.com/lit/an/sloa011b/sloa011b.pdf), Texas Instruments'),
    P('You know what the parts round a chip are for, and where its beat comes from. Next: [Inside the Operating System](#os-internals), the program that runs on that clock.'),
]

terms = [
    ('resistance', 'how hard a part makes it for current to pass, in ohms'),
    ('Ohm’s law', 'voltage = current × resistance; it holds for resistors, not for every part'),
    ('series circuit', 'parts one after the other, so that the same current passes through all of them'),
    ('parallel circuit', 'parts across the same two points, so that each has the full voltage and takes its own current'),
    ('voltage divider', 'two resistors in series with a tap between them, which stands at a fixed share of the voltage'),
    ('load (electrical)', 'anything that draws current from a point of a circuit'),
    ('capacitor', 'two conductors held apart, which store charge; its voltage cannot jump'),
    ('time constant', 'R × C, or L / R for a coil: after this time 63 % of a change is done'),
    ('inductor', 'a coil of wire whose magnetic field resists a change; its current cannot jump'),
    ('passive component', 'a part that only uses up energy, or stores it and gives it back'),
    ('active component', 'a part in which one signal controls the flow from a supply, such as a transistor'),
    ('diode', 'a part that passes current in one direction and hardly at all in the other'),
    ('voltage gain', 'the output voltage of an amplifier divided by its input voltage'),
    ('supply rail', 'one of the two supply voltages, which the output of an amplifier cannot pass'),
    ('oscillator', 'a circuit that swings by itself, because its output feeds its own input in step'),
    ('quartz crystal', 'a cut slice of quartz that rings at one frequency and so sets an accurate clock'),
    ('PLL', 'phase-locked loop: an adjustable oscillator, divided down and steered to keep step with a slower, accurate one'),
    ('relay (electrical)', 'a coil that moves the switch of another circuit'),
    ('back EMF', 'the voltage that a turning motor makes against its supply'),
    ('netlist', 'a circuit as text: one line for each part, with the points it joins'),
]

CHAPTER = chapter('circuits', 'Circuits: What Moves the Current',
                  'The parts round a chip: what resists, stores, amplifies, beats and moves, and how to calculate it.', 'hw-embedded', 115,
                  ['Work out current, voltage and power in a small resistor network',
                   'Predict a voltage divider, with and without a load',
                   'Calculate an RC time constant and say what a coil does',
                   'Tell passive parts from active ones, and say why an amplifier clips',
                   'Explain where a chip’s clock comes from and how wrong it can be',
                   'Say how relay, motor and loudspeaker turn current into movement'],
                  blocks, terms, level='intermediate', part='found', file='0357-circuits.gm', needs=['machine', 'hw-embedded'],
                  summary=['Current needs a complete loop. In a resistor, voltage is current times resistance, and power is voltage times current.',
                           'In series all parts carry the same current and divide the voltage. In parallel they have the same voltage and divide the current. A load on a divider pulls it down.',
                           'The voltage of a capacitor and the current of a coil cannot jump. R × C sets the pace of the first, and a diode catches the kick of the second.',
                           'An active part lets a small signal steer a supply, so its output ends at the supply rails.',
                           'A crystal sets the beat, and a PLL multiplies it without making it more accurate.',
                           'Relays, motors and loudspeakers usually need more current than a pin can give.'])
