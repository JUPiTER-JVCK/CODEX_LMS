# Changes to locked warning boxes

Rule 10 and D13: the text of a `danger`, `warn` or `gotcha` box changes only after Gotti has approved it. `tools/restructure.py check` prints the ID of a box whose text has changed. Write the ID here with the old and the new text and wait.

The check accepts a change only if its line here has an answer that starts with "yes", and only if the book then says what stands under "New text". Only Gotti answers.

- "New text" is the whole box in one line, as `check` prints it after NOW. Write `\|` for a `|` in the text.
- One line covers one box. Some boxes stand in several places with the same ID, and each of them needs a line.
- If a box shall go, write `(deleted)` as the new text.
- If an approved text changes again, change its line and clear the answer.

| Box | Chapter | Old text | New text | Why | Answer |
| --- | --- | --- | --- | --- | --- |
| 2d4dcacb7084 | wifi | Only test what is yours Everything in these chapters runs on **capture files that come with the book** or on equipment you own. Listening to, joining or interfering with someone else's wireless network is illegal in most places, even if it is "open". [Rules, Law and Your Lab](#hack-rules) explains scope and authorisation; the last chapter of this section shows what a proper wireless assessment looks like. | Only test what is yours Everything in these chapters runs on **capture files that come with the book** or on equipment you own. Listening to, joining or interfering with someone else's wireless network is illegal in most places, even if it is "open". [Rules, Law and Your Lab](#hack-rules) explains scope and authorisation; [Testing Wireless Security](#wltest) shows what a proper wireless assessment looks like. | After the reorder, `wltest` is no longer the last chapter of its part. | |
| aeaedff1288e | hack-priv | Your own systems only Everything here only reads. Run it on your own Mac, your own network or a lab target you built, never on a system you do not have written permission to test. | (deleted) | The same box stands twice in `hack-priv/real` since two chapters became one. Delete one copy. | |
| 2d1c21a88b7f | lowpower | Receive only what you may receive Work with your own devices and networks, equipment you have **written permission** to test, or broadcasts meant for the public. The law on receiving, recording and publishing radio traffic differs by country, and being able to hear a signal does not make it yours to record. The fuller summary is in [the capstone](#rf-capstone/law), and the course rules are in [Rules, Law and Your Lab](#hack-rules). The captures here are synthetic. With live equipment, follow only your own peripherals and your own mesh. | (deleted) | It came from the absorbed chapter; `lowpower` now has two permission boxes in a row. Keep the other one. | |

