# Changes to locked warning boxes

Rule 10 and D13: the text of a `danger`, `warn` or `gotcha` box changes only after Gotti has approved it. `tools/restructure.py check` prints the ID of a box whose text has changed. Write the ID here with the old and the new text and wait.

The check accepts a change only if its line here has an answer that starts with "yes", and only if the book then says what stands under "New text". Only Gotti answers.

- "New text" is the whole box in one line, as `check` prints it after NOW. Write `\|` for a `|` in the text.
- One line covers one box. Some boxes stand in several places with the same ID, and each of them needs a line.
- If a box shall go, write `(deleted)` as the new text.
- If an approved text changes again, change its line and clear the answer.

| Box | Chapter | Old text | New text | Why | Answer |
| --- | --- | --- | --- | --- | --- |
