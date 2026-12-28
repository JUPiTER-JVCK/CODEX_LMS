FIX

Review of `circuits.md` (md5 `f7dd5d18…`) and `circuits-checks.py`, 28 December 2026. The checks file exits 0, with ngspice 42. The arithmetic is right. Findings 1 to 10 must be fixed before Gate 1. Findings 11 to 19 are smaller. The brief has 5,982 of 6,000 words, so additions need cuts.

## Must fix

1. **Sections 4 `relay`, 5 `circ-relay` and 6: the coil is compared with a pin that cannot drive it at 5 V.**
   - Quoted: "30 mA … more current than the 16 mA pin of the earlier example" and "coil driven by the pin directly … 5 V, 167 Ω".
   - The pin in `hw-embedded#voltage` is a 3.3 V pin. 3.3 V across 167 Ω is 19.8 mA, not 30 mA. Omron's sheet also says "Must operate 80% max." of 5 V, so the relay is only sure to operate from 4 V.
   - Say that the pin fails twice (too little voltage, too much current), or give the lab a stated 5 V teaching pin. Name the voltage in the project's extra question too.

2. **Section 6, `pullup.cir`: a repair that the chapter calls wrong passes.**
   - Quoted requirement: "rise at most 1,000 ns". Nothing else is asked.
   - Run: R1 = 100 Ω gives a rise of 17 ns and passes in both tools. The low-state current would be 29 mA, against the 3 mA that `capacitor` teaches (at least 967 Ω).
   - Add the lower limit to the requirement and let the reader work out (3.3 − 0.4) / R. `bench.py` prints no current.

3. **Section 6: the stretch figures are wrong for the supplied file, and there are no steps.**
   - Quoted: "show that 10k/15k still passes with every resistor 5 % off (2.88 to 3.12 V)". That range is for a divider without a load. The file has `Rin` = 1 MΩ. Recomputed with all three resistors 5 % off: 2.86 to 3.10 V. It still passes.
   - The section is a table and a list of report items. Write numbered steps: save the files, run each one unchanged, compare with the requirement, change one value, run again, report. Print both commands for every file, because the ngspice command appears only for `pullup.cir`.
   - Give `reset.cir` an upper limit too. With R1 = 1 MΩ, `bench.py` reports 120 ms, which passes, while ngspice prints "out of interval … failed", because the file stops at 50 ms.
   - `bench.py` never ends if a line cannot reach 70 % of the supply (tested: a second 10 kΩ from `rst` to 0). Add a limit and a message.
   - In order: each supplied fault does show in its measurement (4.50 V, 1,695 ns, 1.20 ms), and the fallback needs only `python3`. Mac commands: NOT RUN.

4. **Section 1: 140 minutes is not supported by what is outlined.**
   - Quoted: "5,000 words", "160 non-blank lines", "6 run blocks".
   - Counted in section 4: 2,159 words of draft, plus 162 of analogies, is 2,321. 5,000 is 2.2 times that, and nothing says what the rest is.
   - Seven `run` blocks are described, not six: `loop`, `divider`, `capacitor`, `amplifier`, `oscillator`, `clock`, `motion`.
   - The ASCII pictures and the ngspice output have 40 lines. The other 120 lines are not itemised.
   - By the same formula, with 2,500 words, 7 `run` blocks and 130 code lines: 121.7, so 120. If the four project files (93 lines) are printed in the chapter, it is about 137. The brief does not say whether they are.
   - The chapter stays inside 90 to 200. State about 120, or itemise the rest. Writing up to 5,000 words would be padding. `study_time()` in the checks only adds up the brief's own table.

5. **Section 5: four questions offer settings or answers that the reader already has.**
   - `circ-amp`: "Which is the largest of these gains…" offers 5, 10 and 20, which are the three gains of the control. The right answer is one of them. Example with none of them: input peak 0.22 V on 3.3 V, choices 4, **7**, 8, 15 (7 × 0.22 = 1.54 V, 8 × 0.22 = 1.76 V, room 1.65 V).
   - `circ-loop`: the lab prints 2.5 mA for a 2 kΩ branch on 5 V, and its broken-wire control shows that the other branch does not change. Use a resistor that is not offered, such as 4 kΩ (stays 1.25 mA; wrong: 1.875 mA).
   - `circ-clock`: "gains 2.6 s a day" is the +30 ppm setting, and each choice but one is a control to try. Ask about an error that is not offered, such as 20 ppm slow with a doubled feedback divider (loses 1.7 s a day either way).
   - `circ-relay`: the text above the lab already says that a Zener "lets the voltage rise further, and the current dies sooner". Move that sentence below the lab.
   - Smaller: `circ-rc` offers 4.7 kΩ, which is a control value. 3.3 kΩ (1,118 ns) works as well.
   - Checked: each of the six questions has exactly one right choice.

6. **Section 5, `circ-rc`: "No single resistor" holds only for the figure that the brief chose.**
   - Quoted: "a 400 pF bus … at most 885 Ω and at least 967 Ω".
   - UM10204, characteristics table, note 4: "In order to drive full bus load at 400 kHz, 6 mA IOL is required at 0.6 V VOL. Parts not meeting this specification can still function, but not at 400 kHz and 400 pF." With 6 mA at 0.6 V the lower limit is 450 Ω, and 885 Ω works.
   - Either say in the question that these parts sink only 3 mA at 0.4 V, and mention the stronger parts after the answer, or use a case without this exception.

7. **Section 4 `oscillator`: the `run` block can print the opposite of the text.**
   - Quoted: "simulate 5 and 4 inverters". No method is given.
   - Run: if all gates update at once from 0000, the ring of four flips for ever, and the ring of five has a period of 20 ns instead of 100. Only the gate-by-gate method in `ring()` of the checks file gives 100 ns and a settled ring of four.
   - Put that method, and the starting state, in the brief.

8. **Section 2: "No home today (text search of every chapter)" is not right for every item.** The search did not cover the labs.
   - `machine#memory`: the labs `memorystory` and `dram` teach that a memory bit is one capacitor whose charge leaks away. The text calls it "one tiny bucket of charge". `circuits` can still be the home, but `capacitor` must start from it and link.
   - `crypto#rng` names "ring-oscillator jitter" as a source of randomness.
   - `sdr-decode#drift` and `rf-capstone#timeline` (terms `clock offset` and `clock drift`) already teach the effect of a clock error over time. `sdr-basics` has the term `TCXO`, and its exercise `sdr-basics-ex-ppm` says that the error in ppm stays the same when the frequency changes. That is the point of `circ-clock`.
   - `rfdev-alfa#port` already uses volts × amperes ("900 mA = 4.5 W").
   - `rf-physics#matching` uses ohms for impedance. One sentence should keep the two apart.
   - `rf-physics#noise` opens with the question and the answer of `circ-ex-noise` ("Because it amplifies the noise with it"). Replace the exercise, or link and ask something new.
   - `hdmi` does not mention a crystal or an oscillator. Its only "crystal" is the liquid crystal.
   - Confirmed: `hw-embedded` does not state Ohm's law, a resistance formula or power. No chapter does. `circuits` can be their home.

9. **Sections 3, 4, 9 and 10: claims without an openable source.** I did not open OpenStax. These pages were opened and support the claims:
   - **Passive and active (required row, checkpoint question 6):** Kuphaldt, Lessons In Electric Circuits III, chapter 1, https://ibiblio.org/kuphaldt/electricCircuits/Semi/SEMI_1.html. "An active device is any type of circuit component with the ability to electrically control electron flow". It counts "even diodes" as passive. Panasonic, https://industrial.panasonic.com/ww/ss/technical/b15, says that passive parts consume, store or release energy, but counts diodes as active. Together they support the definition and "Books differ". Remove the UNVERIFIED tag.
   - **Charge after unplugging:** DOE-HDBK-1092-2013, section 13.5.1.1: "Capacitors may store and accumulate a dangerous residual charge after the equipment has been de-energized." https://www.energy.gov/sites/default/files/2026-04/DOE-HDBK-1092-2013.pdf
   - **Sources 3 to 9:** DOE-HDBK-1011/1-92 (power, farad, series and parallel, both Kirchhoff laws), https://www.energy.gov/documents/doe-hdbk-1011-92vol1, and 1011/2-92 (induced voltage opposing the change, L/R and RC time constants, 63.2 %, five time constants), https://www.energy.gov/sites/default/files/2026-04/DOE-HDBK-1011-92_VOL2.pdf
   - **Sources 10 and 11:** 1011/2-92 (force on a conductor, commutator, counter EMF, high starting current). It does not support "overheating".
   - **Source 2:** 1011/1-92 for Ohm's law. For the diode: https://learn.sparkfun.com/tutorials/diodes/real-diode-characteristics (its curve is "entirely non-linear", unlike a resistor's) and Kuphaldt chapter 3, `SEMI_3.html` (0.7 V for silicon).
   - No lab, exercise or project step needs an UNVERIFIED claim. The checkpoint needs one, the definition above. The 2.0 V LED is only in a draft and is called a teaching value there.

10. **Section 8: the lead's change list is incomplete.**
    - `os-internals` opens: "[Embedded Hardware](#hw-embedded) read the voltages and the buses on the pins." Still true, but the chapter before it is now `circuits`, which it does not name. Add for example: "[Circuits](#circuits) showed what drives the clock and the parts round the chip."
    - The opener of part `found` (`data/part_openers.json`) lists what the reader can do afterwards and does not mention pins or circuits. Its "nothing about electronics" stays true as a requirement. Give one sentence to add, or say that none is needed.
    - Change 8 ("Where `sound` names a microphone, loudspeaker or amplifier: one link to `#circuits/motion`") has no exact text. An amplifier belongs at `#circuits/amplifier`.
    - Change 3 ("What limits a current is resistance") stands beside a pin's current limit and can be read as "the pin limits it". Write "How much current flows depends on the resistance in its path".
    - Change 2 matches the source exactly once and is right. The opening of `hw-embedded` and the closing of `hdmi` stay true. No other neighbour becomes false.

## Smaller

11. **Clipping, sampling, ADC and DAC (sections 4, 5 and 9).** The brief teaches no sampling, ADC or DAC. Clipping is in both: `sound#bits` defines the word, and `circuits` defines it again in bold, with a formula, a `run` block, a lab and a checkpoint question. The split works only if `circuits` teaches why the output stops at the rail and links the word at first use, "([clipping](#sound/bits))", without bold. The coverage row asks for "Gain, noise, clipping", so do not remove it. This needs Gotti's answer to question 3.

12. **Section 4 `divider`: wrong link.** "[sound](#sound/bits) and its converter": the converter is defined in `#sound/sampling`. Check all three `sound` links again after that brief is revised.

13. **Section 4 `divider`: "one way to bring a slow 5 V signal down to a 3.3 V input"** has no tag, and the checkpoint of `hw-embedded` answers the same question with "Use a level shifter, or a signal that matches the pin". Say how the two fit together.

14. **Section 4 `opening`, the warning box.**
    - Sentence 1 is true. The mains sentence is now supported (finding 9).
    - "Do not open, puncture or short a lithium cell" is only partly supported. CPSC warns about shorted loose cells, https://www.cpsc.gov/content/cpsc-issues-consumer-safety-warning-serious-injury-or-death-can-occur-if-lithium-ion-battery. I found nothing there on puncturing. No part of this chapter uses a cell, so the sentence can go.
    - No locked box covers mains or capacitors, so nothing is duplicated. `hw-embedded` has only a `note`.

15. **Section 10, sources that I could not open.**
    - 20 (TE): HTTP 403. Replacement: https://forum.digikey.com/t/component-options-for-relay-coil-surge-suppression/7789 supports the slower release with a diode, the Zener in series, and the shorter relay life.
    - 23 (SourceForge): HTTP 403 with the text "follow robots.txt please!". I did not retry. The `copyright` file of the Debian package names BSD-3-clause for `Files: *`, with exceptions.
    - 25 (IEC): not tried, because the brief already reports a refusal. Not needed any more.

16. **Section 4 `motion`: "A stalled motor burns"** is too absolute, and no opened source supports it. Write "can overheat". The loudspeaker needs its own source: https://hyperphysics.gsu.edu/hbase/Audio/spk.html. Source 12 is about microphones.

17. **Section 4 `oscillator`, source 16:** the ST note says that the Barkhausen model "is not fully adequate" for negative-resistance oscillators, which is how it treats its own crystal circuits. Do not carry the model over to `clock`.

18. **Section 5, `circ-clock`:** the evidence shows whether the fast oscillator is within 750 to 1,600 MHz, but every offered divider keeps it inside. That part never changes. Offer one illegal value, such as 50 (600 MHz).

19. **Section 4 `glossary-and-next-steps`: "None clashes" is true for exact names only.** "series", "parallel" and "relay" have other meanings elsewhere (Tor, DHCP and Wi-Fi relays). Qualify them, as with "load (electrical)".

## Checked and in order

- **Numbers, recomputed with separate code:** rise time 1,694.5 ns by step-by-step integration; clipped share 57.0 %; coil decay 1.256 and 0.199 ms; divider 1.67 V with a 10 kΩ load; 2.88 to 3.12 V without a load; 2.59 s a day; 125 MHz.
- **Sources that support their claims:** 1, 12 (microphone), 13, 14, 15, 16 (except finding 17), 17, 18, 19, 21, 22, 24 (version 47). The ngspice output in `real` was reproduced exactly.
- **IDs:** `circuits`, the `circ-` IDs, the widget names and the file number `0357` are unused among the 202 chapters, the practice items, `data/` and `src/`.
- **Coverage:** all five rows are covered: circuits, passive and active, electromechanics, amplifier, oscillator.
- **Limits:** ten headings, 5,982 words by the checks file, under 6,000.
