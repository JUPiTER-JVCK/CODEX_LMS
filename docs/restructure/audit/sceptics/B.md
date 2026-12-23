# Sceptic, group B

Report of the agent that tried to refute these proposals (Tasks 1.2 and 1.3). What the blueprint says wins.

**Chapters:** computers, machine, zsh-basics, pipes, py-basics, system

**Tested:**

- B1 C2 with what has to survive. B2 Bit operations: home `py-basics/operators`, from `computers` (U02a), against U05a, which wants `computers/numbers` as home of masks. B3 Terminal and TTY: home `computers/tty`.
- B4 Four Python exercises leave `computers` and `files`: to `py-basics`, `py-flow`; the process tree exercise to `system`. B5 Labs `gates` to `machine/switch`, `float` to `py-basics/numbers`.
- B6 Compiled and interpreted: home `computers/programs`, `thinking/build` shrinks, its diagram moves. B7 What a process is: home `computers/kernel`, `system/procs` shrinks.

**Result:**

**B1** KEEP. Homes and moves as in U02a: `computers/env` to `zsh-basics/env` and `/resolve`, `computers/exit` to `pipes/control`, one paragraph each stays.
Deciding text: both chapters print the same five-step order. `resolve` calls it "looks in this order and uses the first match".
Also only in `computers/env`, not on U02a's list:
- "`env -i` removes `PATH` too, so inside it you must name programs by their full paths"
- the hash table "forgets when `PATH` changes"

Not listed:
- The card `echo $?` links to `#pipes`, which becomes a link to its own chapter.
- `test/labs.py`: `pathlookup` changes chapter.

**B2** CHANGE. Home `py-basics/operators` (U02a wins). `computers/numbers` keeps two's complement, byte order and two sentences on masks. The general "Bit mask lab" must move, not be dropped.
Deciding text: both tables have "`0b1100 & 0b1010` is `0b1000`". U05a's reason, exercises needing `<<` "before Python is taught", falls with B4. Nothing between the two chapters depends on the operators.
Not listed:
- The heading "Signed numbers, byte order and bit operations" becomes false.
- "`n & 0xFF`" stays in `computers`; the mask sentences must stand before it.
- `crypto-classical`: "the Bit mask lab in *How Computers Work*" becomes `py-basics`.
- `test/labs.py`

**B3** KEEP. Home `computers/tty`. `zsh-basics/layers` loses the drawing and the first bullet. It keeps the shell, the prompt, what happens after Return, and the transcript.
Deciding text: `computers` has the goal "Tell a terminal from a shell", and its previous section already uses `/dev/ttys000`. `zsh-basics` starts again with "Three things get confused. They are separate programs with separate jobs", and its own drawing calls one of them "a kernel device".
Not listed:
- That opening sentence has to go.
- The glossary term "terminal emulator" stands only in `zsh-basics` and belongs in `computers`.

**B4** CHANGE. Both `computers` Python exercises to `py-basics/practice`, the process tree to `system/practice`. `files-ex-permissions-in-code` goes to `py-data/practice`, not `py-flow`.
Deciding numbers: `py-flow` takes 172 minutes and a Python exercise counts 12, so 184 breaks rule 6. `py-data` would take 156, `py-basics` about 158 with B2 and B5. `py-data` follows `py-flow`, so "conditional expression" is explained by then.
Not listed:
- `computers` keeps one exercise, "Decode a hex dump". U02a's paper conversions become important for Phase 4.
- Goal 1, "by hand and in code", loses "in code".

**B5** KEEP, with exact places. `gates` to `machine/switch`, directly before the Apex lab. `float` to `py-basics`, under the key `floats-are-binary-fractions`, not `numbers`.
Deciding text: the Apex lab asks to "build AND, OR and XOR using only NAND gates", but nothing before it says what they do; `gates` shows the truth tables. Under `numbers`, `float` would land after the truthiness box, because added labs go to the end of a section.
Not listed:
- `test/labs.py`: `gates`
- `gates` needs one introducing sentence.
- Its "Adders" tab looks ahead to `machine/adding`.

**B6** CHANGE. Home `computers/programs`. `thinking/build` keeps input, process, output and one sentence with a link. The diagram does not move: ledger `merged` into `computers/programs`.
Deciding text: the diagram says "read and executed line by line, every run". The target says "Python first compiles source into a compact **bytecode**", and so does `py-start`. The target is right. The rest of the diagram is in its bullets. `computers` then needs no change.
Not listed:
- Opening of `thinking`: "you will learn how a program is built"
- The heading "How a program gets built"
- `errata.md` has no line on this yet.

**B7** KEEP. Home `computers/kernel`. `system/procs` shrinks as U02b says: tree, PPID, states, threads, exit status and zombie stay, and so does "why the shell can set up redirections between the two steps".
Deciding text: `computers` has "A **process** is a running instance of a program", `system` "A **process** is a running program", and both then explain `fork` and `exec`. No IDs move, no redirects. After B1, `zsh-basics` says that a child cannot change its parent.
Not listed:
- The heading "What a process is"
- The goal "Explain what a process is and read ps, top and lsof output"
