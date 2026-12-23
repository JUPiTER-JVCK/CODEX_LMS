# Sceptic, group C

Report of the agent that tried to refute these proposals (Tasks 1.2 and 1.3). What the blueprint says wins.

**Chapters:** thinking, github, files, code-vars, code-debug, py-errors, addressing

**Tested:**

- C1 C1 of the plan, with the place of `editors` (`files` after `view`, or `zsh-basics`). C2 C30 of the plan: where does each piece of `thinking/debugging` go, above all the locked box (`code-debug/loop` or `py-errors/loop`)?
- C3 `thinking/blocks` shrinks. C4 `thinking/mistakes` to `github`. C5 Exercise "Fix the host counter" to `addressing/practice`. C6 Within `code-vars`: the locked box "Python refuses; JavaScript guesses" and its lab from `bit` to `use`.
- C7 Is the merged `github` under 180 minutes? If not, where to cut? Look at its whole text, not only at the formula.

**Result:**

**C1** CHANGE. Home `github`, "Git and GitHub": `thinking/git` as opening half, with the conflict exercise, `hello-repo`, two questions and six terms. One paragraph stays in `thinking`. `thinking/editors` goes to `zsh-basics`, after `editing`, not to `files`.
Decides: `zsh-basics` step 1 "Create `zshrc-draft` in PyCharm or with `nano zshrc-draft`"; card `fc` "opens the previous command in `$EDITOR`". `files` asks for no editor: its solution for `hello.zsh` uses `printf`.
New: redirect and `scripting` link to `zsh-basics/editors`; goal and "modal editor" there; PyCharm sentence links to `py-start/pycharm`; in G01 `zsh-basics` replaces `files`, so G03 waits.

**C2 (C30)** CHANGE as U04 lists. Locked box to `code-debug/loop`; "Where bugs live" to `py-errors/loop`; network half and lab `trouble` merged into `troubleshoot`; one paragraph stays in `thinking/algorithms`.
Decides, for the box: `code-debug/loop` step 5 "Change one thing at a time", read first. `py-errors/mistakes` already warns "Change one thing and rerun".
New: box after the "Bug hunt" stepper, because "This is the stepper's whole purpose" continues the list. "Where bugs live" directly after the drawing; "Step 4 is where the tools ..." then opens `breakpoint-and-pdb`. The paragraph must say "isolate": the pipeline exercise names "the isolate step". `py-errors` rises from 173 to 175 minutes, so nothing more fits.

**C3** KEEP. Homes `code-vars/kinds`, `code-funcs`. In `thinking/blocks` stay the table, `classify`, "Trace tables" and one sentence with both links. Three paragraphs go: "A **type** matters", "A **function** is", "That is the whole vocabulary".
Decides: `code-vars` "the kind decides what you can do with it"; `code-funcs/scope` "disappears when the call ends". Both stand a few chapters earlier, in the same part.
Only here: a port number read from a file "is always text until you convert it". `py-files` says it ("every value is a string until you convert it"), so nothing is lost. Needs ledger lines, no redirect.

**C4** KEEP. `thinking/mistakes` goes to `github`, before `practice`, with its ID and five Git points. "Optimizing before measuring" goes to `thinking/algorithms`, beside "Measure rather than guess". "Debugging by random edits" is `merged` into `py-errors/mistakes`.
Decides: five of seven points name Git ("Committing with `git add .` without looking", "Leaving conflict markers in a file"). They need the Git half, which has left `thinking`. `github` has no mistakes section, so no ID collides.
New: nothing beyond U04's redirect `thinking/mistakes`. The two points that do not go to `github` need ledger lines.

**C5** KEEP. "Fix the host counter" goes to `addressing/practice`, after "Ten subnetting problems", ID unchanged. U04 is right against U05b.
Decides: its hint asks "How many bits are in the host part?". Only `addressing/hosts` teaches that: "Usable hosts | 2^(32-p) - 2", with /31 and /32 as "Two special cases". `code-debug` prepares the debugging, not the formula.
It repeats no exercise: "Break it on purpose, then fix it" is about `strict=False`. `thinking` keeps the broken pipeline, `code-debug` its own repairs. `addressing` rises from 141 to 153 minutes. New: the self-link in the task goes, which needs a `changed` line.

**C6** KEEP. The locked box "Python refuses; JavaScript guesses", the lab "Convert on purpose" and the paragraph after it move from `code-vars/bit` to the end of `use`, words unchanged.
Decides: `kinds` raises the question and sends the reader away: "See the "Python refuses; JavaScript guesses" box after the missions". The missions use neither `int()` nor `Number()`. The lab needs only assignment, `+` and `print`, all known by `use`. D13 allows a change of place.
Follows: only that sentence in `kinds` (a `deep` box, not locked): "at the end of the next section". No redirect.

**C7** KEEP whole, no cut. By the formula the merged `github` takes about 110 minutes: 89, plus Git half 12, conflict exercise 5, two questions 2, mistakes 1.
The formula leaves out 16 cards (about 2,500 words, 12 minutes) and two projects (25 and 45 minutes). With them a student needs about 190, but rule 6 counts neither, for any chapter.
U04's cut before `places-and-pointers` would leave a Git half of about 20 minutes, under the 45 of rule 6. The halves also need each other: `github` opens "You changed a file locally and committed it."
Do: three new headings in the Git half, and state both project times.
