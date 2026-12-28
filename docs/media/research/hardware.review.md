PASS

Second review of `hardware.md` (md5 `d71a2dafe3f647d8f26a85667b17317f`) and `hardware-checks.py` (`bac74dec6aa2fb61b1836130a4b506fd`), 28 December 2026. The checks file exits 0 (233 checks, 5,996 of 6,000 words, 130 minutes). Of the 23 findings of the first review, 21 are closed and two (11 and 12) are closed in part. What is left has an exact text below and blocks nothing. Points 1 to 4 must go into the chapter; the others are small. Every Mac command is still NOT RUN.

## For the builder

1. **`usb`: the date of the new USB names is wrong, in the text and in the table.** Quoted: "Since January 2024 USB-IF asks for names that give the signalling rate" and the table heading "Since January 2024".
   - January 2024 is the date of the guidelines in source 28, not the start. The names were announced in autumn 2022 (press reports only: https://www.techpowerup.com/299488/, https://www.thurrott.com/hardware/273838/usb-if-simplifies-usb-branding; read as search results).
   - Write: "USB-IF's guidelines of January 2024 ask for names that give the signalling rate", and head the column "Name in the 2024 guidelines".
   - USB4 also has a 20 Gb/s step (USB4 Gen2 in source 30). Make its row "USB 20Gbps, 40Gbps, 80Gbps" and "20, 40, 80 Gb/s".

2. **Project step 2: the reader cannot reach `3938` from the chapter.** It prints only "about 1 GB a second" for a lane and "≈ 3.9 GB/s" for four, but step 2 asks for exactly `drive: 3938 of 7450 MB/s`. Add to step 2: "One lane carries 984.6 MB/s in generation 3: 8 billion transfers a second, and 128 of every 130 bits are data." 4 × 984.6 rounds to 3938.

3. **`hw-ex-access`: the one example given does not test the function.** These wrong solutions all give 12.7: `return 12.7`; the turn fixed at 7,200; the size fixed at 4,096; 2^20 bytes to a megabyte. Two others (transfer left out, a whole turn) are rejected. Add:
   - `access_ms(4, 5400, 1_000_000, 200) == 14.56`
   - `access_ms(0, 10000, 50_000_000, 250) == 203.0`

   Each wrong solution then fails.

4. **`hw-ex-driver`: say what goes in and what comes out, and add three checks.** The brief does not give the form of `drivers`; only the checks file does. Use it: a list such as `[{"name": "any-keyboard", "class": 3}, {"name": "maker", "vendor": 1, "product": 2}]`, and the function returns the `name`. With the three tests of the checks file, "vendor alone is enough", "product alone is enough" and "take the last match" pass. "First match" and "class only" are rejected. Add:
   - vendor 1, product 5, class 3 → `"any-keyboard"`
   - vendor 7, product 2, class 3 → `"any-keyboard"`
   - vendor 1, product 2, class 3 with the list reversed → `"maker"`

5. **`drives`: "An M.2 stick is no substitute." is an inference and is not marked as one.** No Apple page I read mentions M.2. Replace it with what source 21 says: "Apple calls its SSD modules specific to the Mac model" (Mac Studio 2025 page). Also write "Apple's repair pages show how to replace them", not "replace one": in most Mac Studio sizes they go in pairs.

6. **Lead changes, leftover comments.** `tools/consistency.py:33` ends with "# D7: stays empty until Gotti writes it" and `tools/restructure.py:960` with "# the placeholder". Remove both comments with the values. `src/ws-0-paths.js:7` ("Unwritten chapters stay out of every route") may stay.

7. **`hardware-checks.py` is a check before building.** Its line numbers and old wording stop applying once the chapter is written. Do not run it as a test after that.

## The 23 findings

| # | Finding | State |
| --- | --- | --- |
| 1 | Mac Pro as the only exception | **Closed.** Mac mini 2024, Mac Studio and Mac Pro 2023, with Apple's pages; see point 5 |
| 2 | `lab-hw-power` answer on the screen | **Closed.** 45 W; I ran all 96 settings of the controls and none shows 45 |
| 3 | NIC packet without a direction | **Closed.** "your computer sent" |
| 4 | Ten frames not the only answer | **Closed.** "14,600 bytes of data … At 1,460 a frame" |
| 5 | `options` shows what is on | **Closed.** `ifconfig -m` for what the card can do |
| 6 | Charge without data; order of the ladder | **Closed.** See below |
| 7 | Closing line | **Closed.** The same words as in `screens.md` |
| 8 | Part opener missing | **Closed.** Full text given |
| 9 | Old "do not fill" rules | **Closed.** See below |
| 10 | Home of offload | **Closed.** Three exact edits |
| 11 | USB names and dates | **Closed in part.** Table and dates are there; one date is wrong (point 1) |
| 12 | Project not buildable | **Closed in part.** Both files and the output are given; one figure is missing (point 2) |
| 13 | `uipolish` replacement | **Closed.** I ran the exact code against today's `dist/`: on at three sections, off below, off on `#contents`, on again on `dns` |
| 14 | Place of the `rfdev-alfa` sentence | **Closed** |
| 15 | More homes to name | **Closed** |
| 16 | 32 GB with one 16 GB module | **Closed.** 16 GB |
| 17 | Graphics case reachable | **Closed.** New question on a slot half as fast; the controls have no slot. 35.3 and 70.5 by my own sum |
| 18 | USB 20Gbps drive | **Closed.** The text and the message say a matching number is not enough |
| 19 | 125 MB/s is a maximum | **Closed** |
| 20 | `real`: `nd6`, identifiers, speed | **Closed** |
| 21 | SO-DIMM "usually" | **Closed** |
| 22 | Claims without a tag | **Closed.** Sources 41, 44 and 45 added |
| 23 | Second-hand pages | **Closed.** Named in section 10 |

## What was checked again

- **Study time: not padded.** I put the drafts, table, code, labs and practice through the real `minutes()`:

  | Counted | Words | Minutes |
  | --- | ---: | ---: |
  | drafts, headings and table only | 1,994 | 129.1 |
  | with 30 words before each lab | 2,264 | 130.5 |
  | with those and the analogies | 2,379 | 131.1 |

  All round to 130. The time rests on nine labs (45 minutes) and the practice (59). If a lab is dropped, 5 minutes go; the 90-minute floor is far off.
- **Apple storage pages:** Mac mini 2024 and Mac Studio 2022 and 2025 say "you'll need a separate Mac … to restore the Mac". The Mac Pro page asks for "Another Mac computer" with Apple Configurator. The page for the Mac Studio 2023 was not opened; Apple's manual for it lists "SSD Modules" (read as a search result).
- **Plug and play:** text, picture, goal 7 and lab all use detect, identify, match, load. The order is called "the book's simplification", and the accessory question stands beside it as a gate. "Can still charge but gets no access to your data" matches source 37. No question depends on where the gate stands.
- **USB table:** source 40 gives USB 3.0 = 3.1 Gen 1 = 5 Gb/s, 3.1 Gen 2 = 10, 3.2 Gen 2x2 = 20. Source 41 gives 480 Mb/s. Apple's page (source 39) gives 40 for USB4 and 10 for USB 3.2 on the Thunderbolt 4 Pro cable.
- **Dates:** Thunderbolt 4 (2020) and 5 (2023) are in source 31. PCIe 2010, 2017 and 2019 and DDR4 in 2013 agree with other pages in a search; I could not open sources 42 and 43 themselves.
- **Offload edits:** the quoted places exist once each. The `py-net` text stands in a "deep" box and the other two in a table and a paragraph, so no locked box is touched. No lab or exercise uses the removed words. The goal, term and checkpoint of `itp-pcap` stay, and "it" in the new `py-net` sentence still means the checksum. `restructure.py check` stays clean in memory.
- **Part opener:** the full text is today's entry, minus the placeholder sentence, plus one sentence from here and the approved one from `screens.md`, at the place that brief names. `circuits.md` changes nothing there.
- **Old rules:** I searched all of `docs/`, `tools/`, `test/`, `src/`, `chapters/`, `data/`, `.claude/agents` and the root files again. Every file with such a rule is on the list. Further lines (for example `docs/expand/plans/hdmi.md:52`, `docs/expand/plans/hw-embedded.md:109`) are covered by the note in the same file. `docs/restructure/REPORT.md` only records the past.
- **UNVERIFIED:** slot names A1 and B1 are used only as labels on an invented board. The project uses channels A and B. The macOS 26 rename appears only in question 2. No answer needs either.
- **Labs:** no question's case is on the controls, and exactly one choice is right in each.
- **IDs and terms:** no new ID and none of the 20 terms exists in the book, and no other brief lists one of these terms.
- **Sources:** the 45 addresses kept from the first version were opened in the first review. New ones: 39, 40, 41 and the added pages of 21 open and support the text.

## Not opened

- Source 42 (keysight.com): refused, 403. Source 43 (news.samsung.com): the connection closed without an answer. I did not retry.
- Sources 44 and 45 (intel.com): not tried, as instructed. They carry only the short description of PCIe and of the power supply in `board`.
