# Research brief: Circuits, What Moves the Current

**[TESTED]**: run on Linux (`circuits-checks.py`, ngspice 42); no Mac or hardware. **[SOURCE n]**: section 10.

---

## 1. Identity

- **ID:** `circuits`. **Title:** Circuits: What Moves the Current
- **Part:** `found`. `file='0357-circuits.gm'`, `after='hw-embedded'`, `level='intermediate'`
- **Needs:** `machine`, `hw-embedded`
- **Estimated time:** **115 minutes**, project (75) outside it
- **Coverage rows:** all five of this job

### The time, by the formula in `tools/restructure.py`

Words are those outlined in section 4; code lines its pictures, output and run blocks (written out in `circuits-checks.py`). Project files sit inside the project and count nothing.

Words / code lines by section: `opening` 93/3 · `loop` 168/7 · `series-parallel` 193/4 · `divider` 200/8 · `capacitor` 264/9 · `coil` 144/2 · `active` 170/0 · `amplifier` 200/11 · `oscillator` 154/14 · `clock` 240/6 · `relay` 212/7 · `motion` 204/6 · `mistakes` 50/0 · `practice` 2/0 · `real` 55/3 · `glossary-and-next-steps` 59/0.

Minutes: words 2408 = 12.0 · code lines 80 = 13.3 · run blocks 7 = 3.5 · labs 6 = 30.0 · py exercises 2 = 24.0 · think exercises 4 = 20.0 · questions 10 = 10.0. Total 112.9, in fives **115**.

---

## 2. Already in the book

Linked, not retaught:

- `hw-embedded#voltage` (pin limits, ground, 16 mA) and `#i2c` (pull-ups, with no resistor value).
- `machine#switch` (transistor switch; its lab wires switches in series and parallel), `#remember` and `#bus` (flip-flop, tick).
- `machine#memory` and its labs: a memory bit is one leaking capacitor. `capacitor` starts there.
- `crypto#rng`: ring-oscillator jitter as randomness.
- `sdr-basics#chain`, `#gain`, `#ppm`, `TCXO`, `sdr-basics-ex-ppm` (ppm does not change with frequency); `sdr-decode#drift`, `rf-capstone#timeline` (clock error).
- `rfdev-alfa#port` (volts times amps). `rf-physics#matching` uses ohms for impedance: one sentence keeps them apart. `rf-physics#decibels`, `#noise` (the home of noise).

**No home today** (text and lab sources searched): resistance and Ohm's law, resistor networks, divider, coil, RC time constant, passive against active, diode, supply rail, PLL, relay, motor, loudspeaker. **`circuits` becomes their home.** `hw-embedded#voltage` does **not** state Ohm's law.

### Left to neighbours

- **`sound`:** sampling, converters, clipping. It leaves microphone, loudspeaker and amplifier as parts to `circuits`.
- **`screens`:** finger and capacitance. **`hardware`:** disk parts.

### Safety boxes that exist

`hw-embedded` has no locked box, only a note and prose warnings in `#voltage`. Link to both.

---

## 3. After this chapter the reader can

1. Work out current, voltage and power in a small resistor network.
2. Predict a voltage divider, with and without a load.
3. Compute an RC time constant and say what a coil does.
4. Tell passive from active, and say why an amplifier clips.
5. Explain where a chip's clock comes from and how wrong it can be.
6. Say how relay, motor and loudspeaker turn current into movement.

---

## 4. Sections

### `opening` - One small board

**Draft.** On a circuit board the chip has a crowd round it: tiny blocks, a silver can, perhaps a box that clicks. [Embedded Hardware](#hw-embedded) asked what the pins said. This chapter asks what stands between the pins and the world. All of it is calculation or simulation.

**Box** (open question 1):

> **warn: Read and simulate; leave equipment closed.** Nothing in this chapter asks you to open or probe anything. Do not open equipment that plugs into the mains: a capacitor inside can stay charged after the plug is out.

**Analogy.** A chef is useless without taps, timers and fuses.

**Picture.**

```text
 button -> [R][C] ->  CHIP  -> [transistor] -> [relay coil] -> contacts
                      | |
              crystal = = capacitors at every power pin
```

**Claims.** Charge stays after de-energising [SOURCE 4].

### `loop` - A loop, resistance and Ohm's law

**Draft.** Current flows only round a complete path: out of the source, through the parts, back again. Break it anywhere and it stops everywhere. [Voltage, current and ground](#hw-embedded/voltage) said what the first two are on a pin. The third quantity is **resistance**, how hard a part makes it for current to pass, in ohms (Ω). For a resistor the three are tied by **Ohm's law**: voltage = current × resistance, V = I × R. Put 5 V across 1 kΩ and 5 mA flows. (The 50 ohms of [antenna cable](#rf-physics/matching) is impedance, which concerns waves, not a resistor's value.)

The part also gets warm. **Power**, in watts, is voltage × current: here 25 mW. The same sum gave a [USB port's budget](#rfdev-alfa/port). A part has a power rating, and past it, it overheats.

Ohm's law describes resistors, not everything. A diode does not draw a current in proportion to its voltage, so V = IR cannot be used on it directly.

**Analogy.** A narrow stretch of pipe: the same pump pushes less water through it.

**Picture.**

```text
 +5 V ---> [ R = 1 kΩ ] ---+
   ^        V = I × R      |
   +---------- 5 mA -------+      one break anywhere: 0 mA everywhere
```

**Run block:** `loop`, current and power for three resistors.

**Claims.** Units [SOURCE 1]. Ohm's law and power [SOURCE 2]. A diode's curve is not a resistor's [SOURCE 7]. Power rating and overheating [SOURCE 22]. 5 mA, 25 mW [TESTED].

### `series-parallel` - In series and in parallel

**Draft.** Two parts are **in series** when the same current must pass through one and then the other. Resistances add, and the voltage is shared in proportion. They are **in parallel** when both stand across the same two points. Each gets the full voltage and takes its own current; the total current is the sum, so the combined resistance is smaller than either. With 1 kΩ and 2 kΩ on 5 V: in series 3 kΩ and 1.67 mA, with 1.67 V and 3.33 V across them; in parallel 667 Ω and 7.5 mA, 5 mA in one branch and 2.5 mA in the other.

Two rules settle any network: what flows into a junction flows out, and round any loop the voltage rises and falls add to zero.

One use at once: a light-emitting diode (LED) on a pin needs a resistor in series. Take a teaching LED that always drops 2.0 V, a 3.3 V pin and a wanted 5 mA: the resistor gets the remaining 1.3 V, so R = 260 Ω. A 270 Ω part gives 4.8 mA.

**Analogy.** Turnstiles in a row slow a queue; side by side they speed it.

**Picture.**

```text
 series                      parallel
 +--[1k]--[2k]--+            +----+----+
 |   same I     |            |  [1k] [2k]   same V
 +--------------+            +----+----+
```

**Lab** `circ-loop`.

**Claims.** Series, parallel and both Kirchhoff rules [SOURCE 2]. LEDs have a larger forward voltage than other diodes [SOURCE 7]; the fixed 2.0 V is a teaching value. Figures [TESTED].

### `divider` - The voltage divider

**Draft.** Take two resistors in series and tap the point between them. That is a **voltage divider**: the tap sits at V × R2 / (R1 + R2). Two 10 kΩ resistors turn 5 V into 2.5 V. It is how a knob or a light sensor becomes a voltage that a chip can read; a [converter](#sound/sampling) then makes it a number.

The formula assumes nothing else draws current from the tap. Anything that does is a **load**, in parallel with R2. With a 10 kΩ load, the 2.5 V becomes 1.67 V; with 1 MΩ, 2.49 V. So a divider carries information, not power.

Real resistors also differ from their label. With nothing on the tap, 10 kΩ over 15 kΩ, each within 5 %, gives anywhere from 2.88 to 3.12 V instead of 3.00 V.

A divider is also the simplest level shifter for a slow signal going one way, from 5 V down to a 3.3 V input. It cannot raise a voltage, and its resistance with the pin's capacitance slows every edge. For anything fast or two-way, use the level shifter that [the pin's limit](#hw-embedded/voltage) calls for.

**Analogy.** A landing on a stair: its height depends on how the steps are shared.

**Picture.**

```text
 5 V --[R1]--+--[R2]-- 0 V
             |
             +--> V out        (load sits here, beside R2)
```

**Run block:** `divider`, the worst cases of 5 %. **Lab** `circ-divider`.

**Claims.** Divider formula [SOURCE 2], also inside an amplifier [SOURCE 15]. Figures [TESTED].

### `capacitor` - The capacitor: a voltage that cannot jump

**Draft.** [Memory](#machine/memory) showed one already: the tiny bucket that holds a bit and leaks. A **capacitor** is two conductors held apart. Push current in and charge collects, and the voltage rises. Its **capacitance** C, in farads, is charge per volt. Because filling it takes time, its voltage cannot jump.

Charge it through a resistor and it rises fast at first, then ever more slowly. The **time constant** τ = R × C says how slowly. After one τ it has 63 % of the step; after five, over 99 %. 10 kΩ and 100 µF give τ = 1 s, so from 5 V: 3.16 V after one second.

Three uses. **Delay:** a reset pin held low for a moment at power-on. **Smoothing:** a small capacitor beside each power pin of a chip is a local reserve for sudden gulps of current; Raspberry Pi advises 100 nF at each power pin of its RP2040 microcontroller. **Unwanted:** wires and pins have capacitance, so a line released to a [pull-up](#hw-embedded/i2c) climbs along the same curve. The I²C manual measures the climb from 30 % to 70 % of the supply, which takes 0.8473 × R × C. With 200 pF, a 10 kΩ pull-up needs 1,695 ns, over the 1,000 ns that 100 kbit/s I²C allows; 4.7 kΩ needs 796 ns. A very small resistor fails the other way: whoever pulls the line low must swallow the current. For a part that sinks 3 mA at 0.4 V, R must be at least (3.3 − 0.4) / 0.003 = 967 Ω.

**Analogy.** A bucket filled from a tank by a thin hose: the nearer the levels, the slower the flow.

**Picture.**

```text
 V  |          ___-------   5τ: full
    |     _--'
    |   -'  63 % at 1τ
    |  /
    +--+---+---+---+---+--> t / τ
       1   2   3   4   5
```

**Run block:** `capacitor`, the fraction after 1 to 5 τ. **Lab** `circ-rc`.

**Claims.** Capacitor, farad, 63.2 %, five time constants [SOURCE 3]. 100 nF per power pin [SOURCE 12]. 30 % to 70 %, 0.8473, 1,000 ns, 3 mA at 0.4 V [SOURCE 11]. Times [TESTED].

### `coil` - The coil: a current that cannot jump

**Draft.** A wire wound into a coil makes a magnetic field, and the field resists change. The part is an **inductor**, its size L is in henries, and the voltage across it is L × (how fast the current changes). It is the capacitor's mirror: current cannot jump. With resistance R the current grows and dies with τ = L / R.

The sharp edge: switching off a live coil demands an instant change. The coil answers with whatever voltage it takes to keep the current going, far above the supply. For a teaching coil of 0.1 H carrying 30 mA, stopped in one microsecond, that is about 3,000 V. The energy, half × L × I², is only 45 µJ, but the voltage can destroy a transistor. The cure comes in `relay`.

**Analogy.** A heavy flywheel: slow to start, and it will not stop because you would like it to.

**Picture.**

```text
 switch closed: I rises gently   __---
 switch opens:  I wants to go on; V across the gap shoots up  _|\_
```

**Claims.** Induced voltage opposes the change; L/R [SOURCE 3]. The spike can damage parts [SOURCE 18]. Figures [TESTED]; 0.1 H and 1 µs are assumed.

### `active` - Passive and active parts

**Draft.** Resistors, capacitors and coils are **passive**: they use up energy, or store it and give it back. An **active** part lets one electrical signal control the flow from a supply, so a little power can steer a lot. A transistor is the basic one.

[One switch](#machine/switch) used it fully on or fully off. Between the two is a middle region where a small change at the control makes a larger change at the output. Digital circuits hurry through it; amplifiers live in it. Even a logic inverter, biased there with a resistor from output to input, amplifies.

In between sits the **diode**: it passes current one way and hardly at all the other, after a small forward voltage (about 0.7 V for silicon). It cannot amplify. Books differ on calling it passive or active.

**Analogy.** A tap: a light turn of the hand controls a flow the hand could never push.

**Picture.** A table.

| Part | A signal steers it | Can amplify |
| --- | --- | --- |
| resistor, capacitor, coil | no | no |
| diode | no | no |
| transistor, amplifier chip | yes | yes |

**Claims.** Passive and active; books differ on the diode [SOURCE 5, 8]. Inverter as amplifier [SOURCE 14]. 0.7 V [SOURCE 6].

### `amplifier` - Gain, and where it ends

**Draft.** An amplifier makes a larger copy of a signal. **Gain** is output divided by input. A ready-made one, the **operational amplifier**, has two inputs and a very large gain of its own; feed a share of the output back through a divider and two resistors set the result: gain = 1 + R2 / R1. With 9 kΩ and 1 kΩ, ten times. In decibels that voltage ratio is 20 dB; [sound](#sound/level) uses the rule and [Decibels](#rf-physics/decibels) explains the scale.

The output cannot pass the two supply voltages, the **rails**, because the amplifier has nothing beyond them to make a voltage from. A wanted peak outside them therefore comes out flat ([clipping](#sound/bits)).

On 5 V with the resting level at 2.5 V there is 2.5 V of room each way. A 0.1 V input at gain 10 fits; a 0.4 V input asks for 4 V, and is flat 57 % of the time.

An amplifier also enlarges the noise that arrives with the signal and adds some of its own: [noise](#rf-physics/noise). The receiver's first stage, the [low-noise amplifier](#sdr-basics/chain), is chosen to add as little as possible.

**Analogy.** Enlarging a drawing on a copier: past the edge of the paper, the rest is simply gone.

**Picture.**

```text
 5 V  ----________----------- rail
          /      \                flat top
 2.5 V --/--------\--------/---
                   \______/
 0 V  ------------------------ rail
```

**Run block:** `amplifier`, wanted peak and flat share. **Lab** `circ-amp`.

**Claims.** Gain = 1 + R2/R1; swing limited by supply, saturation and load [SOURCE 15]. Figures [TESTED].

### `oscillator` - A circuit that will not sit still

**Draft.** Feed an amplifier's output back to its input so that each swing pushes the next, and it keeps swinging with no input but power: an **oscillator**. You need gain to replace what is lost, and feedback that arrives in step.

The simplest digital one is a ring of an odd number of NOT gates. Each inverts after a short delay, so no settled state exists. Five gates of 10 ns each give a period of 100 ns: 10 MHz. Three give 60 ns. Four settle and stay, much like the [latch](#machine/remember).

A ring costs almost nothing, but its delay moves with voltage, temperature and the individual chip. The ring oscillator inside the RP2040 runs nominally at 6.5 MHz and is guaranteed only between 1.8 and 12 MHz at start. Its jitter is welcome elsewhere, as a source of [randomness](#crypto/rng).

**Analogy.** A child on a swing: each push keeps it going; the swing sets the pace.

**Picture.**

```text
 +--|>o--|>o--|>o--|>o--|>o--+
 +---------------------------+   odd count: never at rest
```

**Method** (run block and any animation): every output starts at 0; **one gate is updated at a time**, in order round the ring, and each update takes one delay. Updating all gates at once gives different, wrong results.

**Run block:** `oscillator`, rings of 3, 4 and 5.

**Claims.** Positive-feedback oscillators [SOURCE 14]. Ring of inverters and the RP2040 figures [SOURCE 13]. Periods [TESTED] by that method.

### `clock` - Crystal, clock and PLL

**Draft.** For an accurate beat, let a **quartz crystal** set the frequency. Quartz bends when you apply a voltage and makes a voltage when bent, so a cut slice rings at one mechanical frequency, like a tuning fork. An inverter inside the chip keeps it ringing. The maker states the **load capacitance** the crystal was tuned for. Two capacitors give it: the pair counts in series, plus the stray capacitance of board and pins. Raspberry Pi's 15 pF pair gives 7.5 pF, plus 3 pF assumed stray: 10.5 pF, near the 10 pF asked for.

Error is stated in parts per million (**ppm**). [Checking the clock](#sdr-basics/ppm) used it on a tuner, and [frequency drift](#sdr-decode/drift) shows what it does to a measurement. 30 ppm is 2.6 seconds a day. A watch-type crystal runs at 32,768 Hz, which is 2 to the power 15: halve it fifteen times with [flip-flops](#machine/remember) and you have one tick a second.

A crystal gives a few megahertz and the processor wants far more. A **phase-locked loop** (PLL) multiplies it: a second, adjustable oscillator runs fast, its output is divided down, compared with the crystal, and steered until the two keep step. Dividers then pick the clock. On the RP2040, 12 MHz × 125 = 1,500 MHz, divided by 6 and by 2, gives 125 MHz. The result is as wrong, in ppm, as the crystal was.

**Analogy.** A metronome and a gearbox: gears change the speed, never the metronome's honesty.

**Picture.**

```text
 crystal 12 MHz -> [compare] -> [oscillator 1500 MHz] -> [/6] -> [/2] -> 125 MHz
                      ^------------[/125]-----------|
```

**Run block:** `clock`, the RP2040 sums and seconds per day. **Lab** `circ-clock`.

**Claims.** Piezoelectric resonator, load capacitance, 32.768 kHz crystals [SOURCE 14]. 15 pF, 3 pF, 10 pF [SOURCE 12]. PLL, its formula and limits [SOURCE 13]. Sums [TESTED].

### `relay` - The relay: one circuit moves another's switch

**Draft.** **Electromechanical** parts turn current into movement. A **relay** is a coil that pulls a small iron arm, which closes or opens metal contacts. The coil circuit and the contact circuit are separate, which is why it is used.

Omron's G5V-1 relay has a 167 Ω coil made for 5 V: 30 mA, about 150 mW. It is sure to operate only from 4 V, and it operates and releases within 5 ms at most. The 3.3 V pin of [the earlier example](#hw-embedded/voltage) fails twice: 3.3 V is below 4 V, and the coil would still draw 19.8 mA, more than the pin's 16 mA. So the pin switches a transistor, and the transistor switches the coil from 5 V.

Across the coil goes a diode, pointing so that it does nothing while the relay is on. When the transistor opens, the coil's current circles through the diode and dies gently, and the voltage stays near the supply plus 0.7 V. The price is time: the arm lets go later. Driver chips such as the ULN2003A include the diodes.

**Analogy.** A bell pull: tug here, something moves there.

**Picture.**

```text
 +5 V ---+--------+
         |        |
       [coil]   [diode ^]   contacts: a separate circuit
         |        |             o/ o
 pin --> transistor
         |
        0 V
```

**Lab** `circ-relay`.

**After the lab.** A Zener diode (one that conducts backwards at a chosen voltage) in series with the diode lets the voltage rise further, so the current dies sooner.

**Claims.** Coil, 80 % must-operate, 5 ms [SOURCE 17]. ULN2003A [SOURCE 16]. Slower release, Zener, shorter relay life [SOURCE 18].

### `motion` - Motors, loudspeakers and other movers

**Draft.** A wire carrying current in a magnetic field feels a force. In a **motor**, coils feel it and turn; in a brushed DC motor a **commutator** swaps the current over as they turn, so the push continues. A turning motor is also a generator, producing a **back EMF** that opposes the supply. Teaching motor: 6 V, 2 Ω. Spinning with 5 V of back EMF it takes 0.5 A. Held still, it is as at the first instant of starting: no back EMF, so 3 A flows and 18 W heats the winding. In a large motor such a current can damage brushes and windings.

A **loudspeaker** is a coil fixed to a cone, in a magnet's field: current one way pushes out, the other way pulls in, so a changing voltage becomes [sound](#sound/waves). Turned round, it is the **dynamic microphone**: sound moves the coil, and the coil makes a voltage. An amplifier limited to 2.5 V peaks gives an 8 Ω speaker at most 0.39 W, and it draws up to 312 mA, so no pin drives it directly.

The arm of a hard disk is moved by the same idea, a **voice coil**.

**Analogy.** A dynamo and a motor: one machine, two directions.

**Picture.**

```text
 [magnet N][coil]==cone ))))   current in  -> cone moves
 [magnet S]                    cone moved  -> voltage out
```

**Run block:** `motion`, motor current and speaker power.

**Claims.** Force on a conductor, commutator, back EMF, starting current [SOURCE 3]. Loudspeaker [SOURCE 9]. Dynamic microphone [SOURCE 10]. Disk voice coil [SOURCE 19, a patent]. Figures [TESTED].

### `mistakes` - Common mistakes

- Forgetting the return path.
- Powering something from a divider, or computing one without its load.
- Driving a coil from a pin, or without a diode.
- Expecting a PLL to cure a poor crystal.
- Using Ohm's law on a diode.
- Trusting an ideal model: real parts have tolerance, temperature and limits.

### `practice`

Section 7.

### `real` - See it for real: a circuit simulator

**Draft.** **ngspice** is a free circuit simulator, mostly under a BSD licence. It reads a **netlist**: one line per part, naming the two points it joins. On a Mac with Homebrew: `brew install ngspice`, then `ngspice -b pullup.cir`. On Linux, ngspice 42 printed for the unrepaired file:

```text
t30                 =  7.133499e-07
t70                 =  2.407946e-06
rise = 1.694596e-06
```

No ngspice? `python3 bench.py pullup.cir` computes the same times.

**Claims.** Licence [SOURCE 20]. Homebrew formula, version 47 on the day read [SOURCE 21]. Linux output [TESTED]. **Every Mac command: NOT RUN.**

### `glossary-and-next-steps`

**Draft.** You know what the parts round a chip are for. Next: [Inside the Operating System](#os-internals), the program that runs on that clock.

**Terms:** resistance, Ohm's law, series circuit, parallel circuit, voltage divider, load (electrical), capacitor, time constant, inductor, passive component, active component, diode, voltage gain, supply rail, oscillator, quartz crystal, PLL, relay (electrical), back EMF, netlist. `ppm` is not redefined.

---

## 5. Labs

Offline, labelled "ideal model".

### `circ-loop` (widget `circloop`, section `series-parallel`)

**Controls:** series or parallel; R2 1 kΩ or 2 kΩ; R2's wire whole or broken. 5 V, R1 = 1 kΩ. **Evidence:** drawing, current in and voltage across each part, supply current. **Leaves out:** wire resistance, tolerance, heat.

**Question:** 3 kΩ stands in series with two 4 kΩ resistors that are in parallel, on 5 V. One 4 kΩ breaks open. What happens to the current in the other?
**Right:** It rises, from 0.50 mA to 0.71 mA.
- Stays 0.50 mA: "That holds for a branch straight across the supply. Here the 3 kΩ takes a share, and the share changes."
- Doubles to 1 mA: "The total current falls too: the resistance rose from 5 to 7 kΩ."
- Falls to zero: "Its own loop is still complete."

### `circ-divider` (widget `circdivider`, section `divider`)

**Controls:** R1/R2 10k/10k or 10k/20k; load none, 1 MΩ, 10 kΩ, 1 kΩ. **Evidence:** output voltage and both currents. **Leaves out:** tolerance, source resistance.

**Question:** 5 V, R1 = 10 kΩ, R2 = 30 kΩ, load 30 kΩ. What is at the tap?
**Right:** 3.0 V.
- 3.75 V: "That is with no load."
- 2.0 V: "That is what is left across R1."
- 2.5 V: "R2 and the load in parallel make 15 kΩ, not 10."

### `circ-rc` (widget `circrc`, section `capacitor`)

**Controls:** R 1 kΩ, 4.7 kΩ, 10 kΩ; C 100 or 200 pF; limit 1,000 ns (100 kbit/s) or 300 ns (400 kbit/s). 3.3 V. **Evidence:** curve with 30 % and 70 % marks, τ, rise time, pass or fail, low-state current against 3 mA. **Formulas:** v = V(1 − e^(−t/RC)); rise = 0.8473 RC; I = 2.9/R. **Leaves out:** the driver's resistance, ringing, leakage.

**Question:** Limit 300 ns, a 400 pF bus, 3.3 V, and parts that sink only 3 mA at 0.4 V. Which pull-up satisfies both?
**Right:** No single resistor: it would have to be at most 885 Ω and at least 967 Ω.
- 885 Ω: "Fast enough, but a part holding the line low must sink 3.3 mA."
- 1.8 kΩ: "Rise time 610 ns, over 300."
- 3.3 kΩ: "1,118 ns, over three times the limit."
**After the right answer:** the manual requires 6 mA at 0.6 V for a full 400 pF bus at 400 kbit/s; then the floor is 450 Ω and 885 Ω works. A current source or switched resistor is another way [SOURCE 11].

### `circ-amp` (widget `circamp`, section `amplifier`)

**Controls:** input peak 0.05, 0.1, 0.2, 0.4 V; R2 4, 9, 19 kΩ with R1 = 1 kΩ (gain 5, 10, 20). 5 V supply. **Evidence:** both waveforms, output peak, share of time flat. **Formula:** out = clamp(2.5 + G × in, 0, 5); flat share = 1 − (2/π) asin(2.5/(G × A)). **Leaves out:** stopping short of the rails, noise, speed limits, the load.

**Question:** Supply 3.3 V, rest at 1.65 V, input peak 0.22 V. Which is the largest of these gains that does not clip: 4, 7, 8 or 15?
**Right:** 7.
- 4: "It does not clip, but a larger one does not either."
- 8: "0.22 × 8 = 1.76 V, past the 1.65 V of room."
- 15: "3.3 V each way needs a 6.6 V supply."

### `circ-clock` (widget `circclock`, section `clock`)

**Controls:** crystal error −30, 0, +30 ppm; feedback divider 50, 100, 125, 133; first post-divider 5 or 6; second 2 or 5. 12 MHz. **Evidence:** fast-oscillator frequency, output in Hz, inside the chip's limits or not (750 to 1,600 MHz; output at most 133 MHz), seconds gained a day. **Formula:** out = 12 MHz × (1 + e/10⁶) × FB/(P1 × P2). **Leaves out:** jitter, lock time, temperature, ageing.

**Question:** A crystal is 20 ppm slow. A clock built on it has its PLL multiplier doubled. How much does it lose a day now?
**Right:** 1.7 s, as before.
- 3.5 s: "Twice the ticks each second, and twice as many make a second. The fraction is unchanged."
- 0.86 s: "Multiplying does not average the error away."
- Nothing: "A PLL follows its crystal; it has nothing better to compare with."

### `circ-relay` (widget `circrelay`, section `relay`)

**Controls:** coil driven straight from a 3.3 V pin, or by a transistor from 5 V; switch-off path none, diode, diode plus 12 V Zener. 167 Ω, teaching L = 0.1 H. **Evidence:** coil voltage against the 4 V needed, pin current against 16 mA, current-time trace, peak voltage across the switch, time to zero. **Formulas:** coil voltage Vc = 3.3 or 5; I0 = Vc/R; no path: V = L × I0 / 1 µs (assumed); otherwise t = (L/R) ln(1 + I0 R/Vd), Vd = 0.7 or 12.7 V, peak Vc + Vd. With the transistor: about 3,000 V; 1.26 ms at 5.7 V; 0.20 ms at 17.7 V. **Leaves out:** the armature's movement, stray capacitance, contact bounce. These times are current decay, not release time.

**Question:** A 24 V Zener replaces the 12 V one. What changes at switch-off?
**Right:** The current dies sooner and the switch sees a higher voltage (0.11 ms, 29.7 V).
- Sooner, with a lower voltage: "The voltage that drains the coil faster also stands across the switch."
- Later: "A larger opposing voltage drains the field faster."
- Nothing: "The Zener carries the whole decay current."

---

## 6. Project: `circ-project` "Review a small board before it is built" (75 minutes)

Three netlists of an invented board each hold one wrong value. Tool: ngspice; fallback: `bench.py`, standard library only. No parts.

| File | Requirement (the project's own) | As supplied | Values that pass | Example |
| --- | --- | --- | --- | --- |
| `divider.cir` | a 5 V sensor holds a 1 MΩ input between 2.31 and 3.3 V | 4.50 V, fail | R2 from 8.7 to 19.7 kΩ | 15k: 2.98 V |
| `pullup.cir` | rise at most 1,000 ns **and** low-state current at most 3 mA | 1,695 ns, fail; 0.29 mA | R1 from 967 Ω to 5.9 kΩ | 4.7k: 796 ns, 0.62 mA |
| `reset.cir` | line reaches 2.31 V after 5 to 20 ms | 1.20 ms, fail | R1 from 42 to 166 kΩ | 47k: 5.66 ms |

**Steps:**

1. Save the four supplied files in one folder and open a terminal there.
2. Run each file unchanged, with one command of each pair:
   - `ngspice -b divider.cir` or `python3 bench.py divider.cir`
   - `ngspice -b pullup.cir` or `python3 bench.py pullup.cir`
   - `ngspice -b reset.cir` or `python3 bench.py reset.cir`
3. Write each result beside its requirement. For `pullup.cir` also work out (3.3 − 0.4) / R1: neither tool prints it.
4. Change one value, save, run again, until it passes. A failed reset measurement in ngspice (not there within its 50 ms) or "never reaches" from `bench.py` is a fail.
5. Stretch: in your repaired `divider.cir`, move all three resistors 5 % the unhelpful way, low end and then high end. With 15k you should see 2.86 and 3.10 V.
6. Report: for each file the requirement, first result, change, second result, and one thing the model leaves out.
7. On paper: the board wires the 5 V G5V-1 coil to a 3.3 V, 16 mA pin. Give both reasons it fails and name the two parts to add. Does the 3 V version (60 Ω) cure it? (No: 55 mA.)

`bench.py` and ngspice agree within 0.5 %. [TESTED] on passing and failing values with both. **Mac: NOT RUN.**

**Supplied files** (`labs/circuits/`): their exact text is the `FILES` dictionary in `circuits-checks.py`; its `--write FOLDER` option leaves copies.

---

## 7. Practice

### Exercises

**`circ-ex-divider` "A divider with a load" (py).** Write `divider(vin, r1, r2, load=None)` returning the tap voltage. Checks: (5, 10000, 10000) is 2.5; with load 10000, 1.667; (5, 10000, 20000, 10000) is 2.0. Starter ignores `load`. Hint: the load and R2 are in parallel.

**`circ-ex-pullup` "The pull-up window" (py).** Parts sink 3 mA at 0.4 V. Write `pullup_range(vdd, cb, rise_max)` returning `(low, high)` in ohms, or `None` if no resistor works. Checks: (3.3, 200e-12, 1000e-9) is about (967, 5901); (3.3, 400e-12, 300e-9) is `None`.

**`circ-ex-series` "One lamp fails" (think).** Two lamps in series, one filament breaks: what does the other do, and why? It goes out: the only loop is open.

**`circ-ex-reserve` "The little capacitor" (think).** Why does it sit beside the power pin and not across the board? A long path has inductance, which resists a sudden change of current [SOURCE 12].

**`circ-ex-led` "No resistor" (think).** An LED goes straight from a pin to ground. Why can Ohm's law not give the current, and what is missing? The LED is not a resistor; a series resistor must take the rest of the voltage and set the current [SOURCE 7].

**`circ-ex-ring` "Why the crystal" (think).** A chip has a free ring oscillator. Why does its board still carry a crystal for USB? The ring's frequency moves too much [SOURCE 13].

### Checkpoint `circ-check` "Circuits"

| Question | Right | Wrong options | Why |
| --- | --- | --- | --- |
| 3.3 V across 330 Ω gives | 10 mA | 1 mA; 100 mA | I = V/R |
| 3 kΩ and 6 kΩ in parallel are | 2 kΩ | 9 kΩ; 4.5 kΩ | two paths |
| 9 V, 2 kΩ over 1 kΩ to ground: the tap is at | 3 V | 6 V; 4.5 V | share of the lower resistor |
| After one time constant a charging capacitor has | about 63 % | 50 %; 100 % | 1 − 1/e |
| What cannot jump in a coil? | current | voltage; resistance | the field resists change |
| Which part is active? | a transistor | a capacitor; a resistor | one signal steers a supply |
| An amplifier's output stops at its supply because | it has no higher voltage to give out | its input stops rising; its resistors heat up | the rails bound it |
| Two 22 pF capacitors round a crystal count, before stray, as | 11 pF | 44 pF; 22 pF | the pair is in series |
| The diode across a relay coil is for | the moment of switching off | switching on; rectifying the supply | it gives the current a path |
| A motor held still draws | its largest current | none; its usual current | no back EMF |

---

## 8. Build spec

**Create:** `chapters/ch_found_circuits.py` (`file='0357-circuits.gm'`), `src/ws-circuits.js`, `src/circuits.add.css`, `src/ws-9-art-circuits.js`, `labs/circuits/`, `test/circuits.py`, `data/blocks/circuits-*.json` if the block test asks. Lab IDs `circ-loop`, `circ-divider`, `circ-rc`, `circ-amp`, `circ-clock`, `circ-relay`; no existing ID starts with `circ` [TESTED]. Run blocks: `RUNS` in `circuits-checks.py`.

**Links out:** those in the drafts, plus `os-internals`. The `sound` IDs are draft; check them after `sound` is built.

**Links to add later:** `screens` (touch); `hardware` (disk arm, mainboard crystal).

**Changes the lead makes:**

1. `data/placements.json`: `move.circuits` = part `found`, file `0357`, section empty; picture caption under `art`.
2. `hw-embedded#terms`: replace "Next: [Inside the Operating System](#os-internals) is the program that shares this hardware among all the others." with "Next: [Circuits: What Moves the Current](#circuits) looks at the parts round the chip. [Inside the Operating System](#os-internals) then shares this hardware among all the programs."
3. `hw-embedded#voltage`, end of paragraph 1: "How much current flows depends on the [resistance in its path](#circuits/loop)."
4. `hw-embedded#i2c`, after "for a generic board.": "[Circuits](#circuits/capacitor) works out the range for a stated bus."
5. `machine#remember`, after the flip-flop paragraph: "[Circuits](#circuits/clock) shows where the tick comes from."
6. `machine#switch`, end of paragraph 1: "A transistor held part-open [amplifies](#circuits/active) instead."
7. `sdr-basics#ppm`, after sentence 1: "[Circuits](#circuits/clock) explains the crystal behind that figure."
8. `sound#waves`, after "that line is all a microphone delivers.": "[Circuits](#circuits/motion) shows what is inside a microphone and a loudspeaker, and [how a signal is made larger](#circuits/amplifier)."
9. `os-internals`, opening, after "read the voltages and the buses on the pins.": "[Circuits](#circuits) showed where the clock comes from, among the parts round the chip."
10. `data/part_openers.json`, `found`: no change; it names no hardware skill.
11. Optional: add `circuits` to the hardware path in `src/ws-0-paths.js`, then run `test/paths.py`.

---

## 9. Open questions for Gotti

1. Approve this new `warn` box in `opening`, with exactly this text? "**Read and simulate; leave equipment closed.** Nothing in this chapter asks you to open or probe anything. Do not open equipment that plugs into the mains: a capacitor inside can stay charged after the plug is out."
2. Is `circuits` the home of resistance, Ohm's law and power, with the added sentences of section 8?

---

## 10. Sources

Read 28 December 2026.

1. BIPM, SI Brochure. https://www.bipm.org/documents/20126/41483022/SI-Brochure-9-EN.pdf
2. DOE-HDBK-1011/1-92. https://www.energy.gov/documents/doe-hdbk-1011-92vol1
3. DOE-HDBK-1011/2-92. https://www.energy.gov/sites/default/files/2026-04/DOE-HDBK-1011-92_VOL2.pdf
4. DOE-HDBK-1092-2013, 13.5.1.1. https://www.energy.gov/sites/default/files/2026-04/DOE-HDBK-1092-2013.pdf
5. Kuphaldt, Semiconductors, ch. 1. https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_1.html
6. Same, ch. 3. https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_3.html
7. SparkFun, Diodes. https://learn.sparkfun.com/tutorials/diodes/real-diode-characteristics
8. Panasonic, Active and passive components. https://industrial.panasonic.com/ww/ss/technical/b15
9. HyperPhysics, Loudspeakers. https://hyperphysics.gsu.edu/hbase/Audio/spk.html
10. Shure, Mic basics: transducers. https://www.shure.com/en-US/insights/mic-basics-transducers
11. NXP UM10204 rev. 7.0. https://www.nxp.com/docs/en/user-guide/UM10204.pdf
12. Hardware design with RP2040. https://datasheets.raspberrypi.com/rp2040/hardware-design-with-rp2040.pdf
13. RP2040 Datasheet. https://datasheets.raspberrypi.com/rp2040/rp2040-datasheet.pdf
14. ST AN2867. https://www.st.com/resource/en/application_note/an2867-oscillator-design-guide-for-stm8afals-and-stm32-microcontrollers-stmicroelectronics.pdf
15. TI, SLOA011B, Op amp specifications. https://www.ti.com/lit/an/sloa011b/sloa011b.pdf
16. TI, ULN2003A, SLRS027T. https://www.ti.com/lit/ds/symlink/uln2003a.pdf
17. Omron, G5V-1, K048-E1-07. https://omronfs.omron.com/en_US/ecb/products/pdf/en-g5v_1.pdf
18. Digi-Key TechForum, Component options for relay coil surge suppression. https://forum.digikey.com/t/component-options-for-relay-coil-surge-suppression/7789
19. US patent 6125016A. https://patents.google.com/patent/US6125016A/en
20. Debian, ngspice copyright file. https://metadata.ftp-master.debian.org/changelogs/main/n/ngspice/unstable_copyright
21. Homebrew formula `ngspice`. https://formulae.brew.sh/api/formula/ngspice.json
22. SparkFun, Resistors: power rating. https://learn.sparkfun.com/tutorials/resistors/power-rating
