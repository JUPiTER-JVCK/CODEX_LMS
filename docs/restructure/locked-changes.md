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
| 097d8cf3f001 | files/perms | [gotcha] Permission denied versus Operation not permitted `Permission denied` means the classic bits, ownership or ACLs refuse you: inspect with `ls -ld`, `id` and fix with `chmod` or `chown`. `Operation not permitted` means something stronger said no: SIP, a file flag, or a privacy rule, and `sudo` will not help. The two messages point at different fixes. | [gotcha] Permission denied versus Operation not permitted `Permission denied` means the classic bits, ownership or ACLs refuse you: inspect with `ls -ld`, `id` and fix with `chmod` or `chown`. `Operation not permitted` can mean that you do not own the file you tried to change with `chmod`. It can also point to System Integrity Protection, a file flag or a privacy rule. Check the owner and the operation first. Running the command with `sudo` does not override every restriction. | E045. The same error has several causes, including ownership. See chmod(2) and unlink(2). | |
