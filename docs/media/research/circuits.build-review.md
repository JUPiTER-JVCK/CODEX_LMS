FIX

Chapter `circuits` at 072162d9 plus `lead.patch`, compared with the approved brief. Built and tested in a copy (port 8961, since removed).
One thing to fix, eight small ones. All replacement texts below were tried together: the chapter builds, `lint_ascii`, `ui_style` and
`test/circuits.py`, `links`, `sources` and `blocks` have 0 problems, and the formula gives 116.8 minutes, still **115** (116.2 as it stands now).

## To fix (1)

1. **`amplifier`, the new op-amp picture does not fit the chapter's own example.** It ends R1 at `0 V`. The next example and `circ-amp` let the
   output rest at 2.5 V, and the lab draws the input round 2.5 V too. In that circuit the resting level is amplified as well.
   ngspice 42, ideal amplifier between 0 and 5 V, gain 10, input 0.1 V peak:

   | Input rests at | R1 ends at | Output |
   | --- | --- | --- |
   | 2.5 V (the lab) | 0 V (the picture) | stuck at 5.00 V |
   | 0 V | 0 V | 0 to 1.00 V, the lower half is gone |
   | 2.5 V | 2.5 V | 1.50 to 3.50 V, as the lab shows |

   The wiring itself (+, -, feedback through R2) is right. The brief had no such picture, so its review could not see this.
   - In the picture, old last line: `                0 V`; new: `           resting level`
   - Old: "Take a 5 V supply and an output that rests in the middle, at 2.5 V. There are 2.5 V of room each way:"
     New: "Take a 5 V supply. The signal, the foot of R1 and the output all rest in the middle, at 2.5 V, and the gain counts only the swing round
     that level. There are 2.5 V of room each way:"

## Smaller things (not blocking)

1. **R1 and R2 change places.** In `divider` R2 is the lower resistor; in the amplifier's divider it is the upper one. After "gain = 1 + R2 / R1." add:
   "(Here R2 is the resistor on the side of the output, so the numbers are the other way round from the divider above.)"
2. **Summary, last point**, is stronger than the text. Old: "Relays, motors and loudspeakers need more current than a pin can give."
   New: "Relays, motors and loudspeakers usually need more current than a pin can give."
3. **Project, first table, wide screen:** the file names break ("reset.ci / r"). Add to `src/circuits.add.css`:
   `#circ-project td:first-child{white-space:nowrap}`. Tried at 1280 and 390 px: one line each, no sideways scrolling.
4. **`circ-clock`, +30 ppm, 133, 6, 2:** the table prints 133,003,990 Hz and the text says "The chip allows this setting", although the limit named above is 133 MHz.
   Old: `'The chip allows this setting. '`; new: `'The chip allows this setting, counted without the crystal\'s error. '`. (`test/circuits.py` looks for "The chip allows this", which stays.)
5. **"datasheet"** is the book's word (`hw-embedded`), this chapter writes "data sheet" three times (`oscillator`, the source list, the key of `circ-clock`). Use "datasheet".
6. **Sources.** Gain, load capacitance and the 32,768 Hz crystal have no named source. Add to the list:
   `[AN2867, oscillator design guide](https://www.st.com/resource/en/application_note/an2867-oscillator-design-guide-for-stm8afals-and-stm32-microcontrollers-stmicroelectronics.pdf), ST, and [Op amp specifications](https://www.ti.com/lit/an/sloa011b/sloa011b.pdf), Texas Instruments`.
7. **Missing in `lead.patch`, for the lead.** `docs/restructure/BLUEPRINT.md`, row `found`: `circuits` after `hw-embedded` (and the counts, and "The media plan adds `sound`").
   Without it `test/restructure.py` stops with `KeyError: 'circuits'`; with it, 0 problems. As for `sound`: `ITEMS` in `test/navviz.py` 1555 to 1569,
   the chapter count in `CodexCoreTests.swift` 203 to 204, `circuits` in the test list of `ci.yml`, then `add_v3_updates.py`, a build and `sync_docs.py`.
   I tried the BLUEPRINT row and the three tools: `consistency.py` 0 problems, `audit_phase9.py` passes.
8. **390 px, shared by the whole book:** the opening picture and most text pictures scroll sideways inside their frames. The page itself does not.

## Language: the worst five

1. `loop`: "Put 5 V across 1 kΩ and 5 mA flows." No chapter names the ampere, this one does not explain the letters k, m, µ, n and p, and it is the home of the subject. Put before it:
   "Current is counted in amperes (A). Small letters in front of a unit make it smaller or larger: m is a thousandth, µ a millionth, n a billionth, p a millionth of a millionth, and k is a thousand."
2. `active`: "It is a tap: a light turn of the hand controls a flow ..." Two sections earlier "tap" became the point between two resistors.
   Better: "It works like a water tap: a light turn of the hand controls a flow that the hand could never push."
3. `capacitor`: "The I²C manual measures the climb from 30 % to 70 % of the supply, which takes 0.8473 × R × C, and allows 1,000 ns at 100 kbit/s." Five figures in one sentence.
   Better: "The I²C manual measures the climb from 30 % to 70 % of the supply. That takes 0.8473 × R × C. At 100 kbit/s it may last 1,000 ns."
4. `motion`: "In a brushed DC motor a **commutator** swaps the current over as they turn, so that the push continues." Brushed, DC and, later, "brushes" are not explained.
   Better: "In a motor for direct current, a rotating switch called the **commutator** swaps the current over as the coils turn, so that the push continues. Sliding contacts, the brushes, feed it."
5. `motion`: "Held still, it is as at the first instant of starting: no back EMF, so 3 A flows and 18 W heats the winding."
   Better: "Held still, it makes no back EMF, just as in the first instant of starting. Then 3 A flows, and 18 W heats the winding, the wire of its coils."

No American spelling found. "Load" and "divider", which each have two meanings, get their warning at the second one.

## What was checked

| # | Result |
| --- | --- |
| 1 Brief | Every section, 6 labs, 6 exercises, 10 questions, 7 project steps, 20 terms and lead edits 1 to 9 and 11 are there with the same meaning (10 asks for no change). The points of the brief's review are carried out, `circ-relay` shows about 1,980 V for the pin. Nothing is missing |
| Added, all right | Table of values in `series-parallel`; warnings at "load capacitance" and at frequency dividers; two notes on reading and writing netlists in the project; more checks in both `py` exercises |
| 470 Ω | Right to add. It gives away nothing: C offers only 100 and 200 pF, the question has 400 pF, and no setting prints 885 or 967. 470 Ω shows "too much current"; with the brief's three values that row always passed |
| Pictures | LED circuit: right, 1.3 V across 270 Ω is 4.8 mA. Op-amp circuit: see "To fix". Opening `art`: right, the diode points to +5 V and the contact is closed while the lamp is lit. Leaving out the two pictures that repeated labs follows the builder's rules |
| 2 Box | `warn`, title and text exactly as approved. The only other new box is a `gotcha` in the project (how to write a value). Without line numbers, every older box is unchanged. No ID lost, changed or reused. Nothing asks for work on real equipment |
| 3 Numbers | All recomputed and right. New or stronger claims checked: capacitors in series, 133 MHz "at its normal core voltage" and 1.8 to 12 MHz (RP2040 datasheet), 100 nF "as a rule" and 7.5 + 3 pF (hardware design guide), slow contacts wear sooner (DigiKey), G5V-1 values (Omron). Too strong: small point 2 |
| 4 Output | All 7 `run` blocks are identical when run. The ngspice 42 lines are identical. The two Mac commands are marked as not run. `test/circuits.py`: 280 checks, 0 problems; also 0 without ngspice, and it says so |
| 5 Labs | Read in all 98 settings: every control changes numbers and picture, no setting answers a question, one right choice each, the reply fits each wrong one. Extremes read sensibly except small point 4. Keyboard works. No lab moves. In the opening picture only the lamp's rays pulse, once in 2.6 s, and nothing moves with reduced motion |
| 6 Exercises | Both solutions pass, both starters fail. My 12 wrong variants (6 each) are all rejected; the Thevenin form and 0.85 for 0.8473 pass, rightly |
| 7 Project | Done from an empty folder with the page's downloads, in both tools: every figure of the table comes out, the edges of all three windows are right, and `4k7`, `15kohm`, `0`, `1M` and "failed" behave as the text says. On Linux; Mac NOT RUN |
| 8 Language | See above |
| 9 Links, looks | `test/links.py` 0 problems; the target of each link carries the heading its text names, and I followed 13 of them in the browser. 1280 and 390 px, light and dark: no overlap, no unreadable colour |

Also run with the patch, without a problem: `blocks.py circuits`, `artviz`, `paths`, `hwemb`, `sound`, `rf`, `sources`, `uipolish`, `phonescroll`, `ui_style --check`,
`lint_ascii`, `restructure.py check --phase 4`, `npm test`. `navviz` fails only on `ITEMS` (small point 7). `a11y.py` not run by me: WebKit is not installed here.
