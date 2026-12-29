PASS

Second review of `circuits.md` (md5 `b8c20a03…`, in full `b8c20a0346039f71117e9f5d952303d5`) and `circuits-checks.py` (`54f71958…`), 28 December 2026. The checks file exits 0 with ngspice 42. All 19 findings of the first review are closed. Nothing new blocks the chapter. Seven small points are under "For the builder". Every Mac command is still NOT RUN.

## The 19 findings

| # | Subject | State |
| --- | --- | --- |
| 1 | Relay on the 3.3 V pin | Closed. Text, lab and project say 3.3 V, 19.8 mA against 16 mA, and 4 V needed |
| 2 | `pullup.cir` accepted 100 Ω | Closed. The requirement now includes at most 3 mA |
| 3 | Project steps, stretch figures, endless loop | Closed. See "The project" |
| 4 | Study time | Closed. See "Study time" |
| 5 | Labs that offered their answers | Closed. No question uses a complete lab setting. The Zener sentence stands after the lab |
| 6 | `circ-rc` and the 6 mA parts | Closed. The question names parts that sink 3 mA. The 450 Ω case follows the answer |
| 7 | Ring oscillator method | Closed. See "Ring oscillator" |
| 8 | Missed homes | Closed. All are listed and linked. `circ-ex-noise` is replaced by `circ-ex-led` |
| 9 | Sources | Closed. No OpenStax and no UNVERIFIED tag is left |
| 10 | The lead's change list | Closed. See "Change list" |
| 11 | Clipping | Closed. Two sentences and a link to `#sound/bits`, no definition in bold, no glossary term. The 57 %, the lab and the `run` block apply it to the rails, which the coverage row asks for |
| 12 | Link to the converter | Closed. `#sound/sampling` |
| 13 | Divider or level shifter | Closed. The text says when each one fits |
| 14 | Lithium sentence | Closed. Removed |
| 15 | Sources that did not open | Closed. Replaced by Digi-Key and the Debian copyright file |
| 16 | "A stalled motor burns" | Closed. DOE-HDBK-1011/2-92 supports the new sentence: "severe damage to the brushes, commutator, or windings" |
| 17 | Barkhausen model | Closed. Not carried over to `clock` |
| 18 | `circ-clock` had no illegal fast oscillator | Closed. Divider 50 gives 600 MHz |
| 19 | Glossary terms | Closed. "series circuit", "parallel circuit", "relay (electrical)" |

## What was checked again

- **Study time.** I turned the outlined sections into blocks and ran the real `minutes()`: 113.6, so **115**. The brief's own sum is 112.9, also 115. The 80 code lines and 7 `run` blocks are itemised. The project counts nothing in the formula.
- **The project.** I wrote the four files with `--write` and followed the steps on Linux.
  - 39 variants in both tools, right and wrong. For every value that both can read, they agree on pass or fail, and the numbers agree within 0.5 %.
  - The edges of the windows are right: 8.6k fails and 8.7k passes; 19.7k passes and 20k fails; 966 Ω draws 3.002 mA and fails; 5.9k passes and 5.91k fails; 41k fails and 42k passes; 166k passes and 167k fails.
  - `bench.py` ended every time, also with a line that never reaches 70 %, with no R1 and with a supply of 0 V.
  - The 3 V relay (60 Ω) draws 55 mA from the pin, as step 7 says.
- **Ring oscillator.** By the brief's method: three gates 60 ns, four settle, five 100 ns. My own simulation, started with a single travelling edge, gives the same three results.
- **Relay.** 30 mA and 150 mW at 5 V; 19.8 mA at 3.3 V; 1.26 ms and 5.7 V; 0.20 ms and 17.7 V; with the 24 V Zener 0.11 ms and 29.7 V.
- **Labs.** Each of the six questions has exactly one right choice, and the numbers in the messages are right.
- **Sources.** All 22 opened. The replacements (2 to 9, 18, 20, 22) support the claims they are cited for. Nothing was refused. I did not try the sites that you ruled out.
- **Warning box, sentence by sentence.**
  - "Read and simulate; leave equipment closed.": an instruction, in order.
  - "Nothing in this chapter asks you to open or probe anything.": true of every section, lab, exercise and project step.
  - "Do not open equipment that plugs into the mains: a capacitor inside can stay charged after the plug is out.": supported by DOE-HDBK-1092-2013, 13.5.1.1: "Capacitors may store and accumulate a dangerous residual charge after the equipment has been de-energized."
  - No locked box says the same. The box still needs Gotti's yes (question 1).
- **Change list.** Each text to replace or follow (changes 2 to 9) exists exactly once today. With the changes, no neighbour becomes false. "[Hardware](#hardware), before that" in `os-internals` stays true after the new sentence. Leaving the part opener alone is right.
- **IDs, coverage, limits.** The new IDs are unused, also after the merge of #120. All five rows are covered. Ten headings, 6,000 words, exactly the limit: any addition needs a cut.

## For the builder

1. **Tense of forward links.** `rfdev-alfa`, `sdr-basics` and `crypto` come later in the book. "The same sum gave a USB port's budget" and "Checking the clock used it on a tuner" read as if the reader had been there. Write "gives" and "uses it".
2. **How to write a value.** Say in step 4: write `4.7k` or `15k`, and `1meg` for a million.
   - `4k7`: ngspice silently reads 4k, and `bench.py` stops with a Python error.
   - `15kohm` and `0`: only `bench.py` stops with an error.
   - `1M`: both tools read a thousandth of an ohm.
3. **Step 4 names only the reset measurement as one that can fail.** ngspice also prints "failed" for `pullup.cir` above about 41 kΩ, because that file stops at 10 µs. `bench.py` prints a number over the limit. Both are a fail; say so for both files.
4. **Study time is close to an edge.** 113.6 is 1.1 minutes above the point where it becomes 110. State what the formula gives for the finished chapter.
5. **Project files.** Keep them inside the project. Printed in a section, their 93 lines add about 15 minutes.
6. **Links into `sound`.** `#sound/level`, `#sound/bits`, `#sound/sampling` and `#sound/waves` exist in the brief that passed. Check them, and the sentence that change 8 follows, against the built chapter.
7. **`circ-relay`, 3.3 V pin without a switch-off path.** The formula gives about 1,980 V, not 3,000. Compute it from the setting.
