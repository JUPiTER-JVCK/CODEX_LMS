# Sceptic, group A

Report of the agent that tried to refute these proposals (Tasks 1.2 and 1.3). What the blueprint says wins.

**Chapters:** setup, welcome, zsh-basics, py-start, py-modules

**Tested:**

- A1 C3: does `setup` keep the installation of PyCharm (U05a, U05b) or does all of it go to `py-start` (U01)? Which project folder wins? What of `setup/python` and `py-modules/venv`, `/pycharm` shrinks?
- A2 C24: home `zsh-basics` (plan, U01) or `welcome/man` (U02a)?
- A3 Journal tip from `welcome/needs` to `setup/lab`.
- A4 My Values lab only in `setup/myvalues`, not in `welcome/legend`.
- A5 C22 for `man`, `echo`, `env`.

**Result:**

**A1 (C3)** CHANGE. Home `py-start`. `setup/pycharm` keeps download, the locked box in place, and two sentences: create `~/projects/hello-py`, run `main.py`. The rest moves with the exercise. `setup/python` loses table and PEP 668 subsection; one sentence keeps the `pip` question answerable, so it stays. `py-modules/venv`, `/pycharm` shrink as U05b lists.
Folder: `~/projects/hello-py`. Only `py-start/pycharm` step 2 changes.
Decides: `zsh-basics` "Create `zshrc-draft` in PyCharm or with `nano`"; `nano` is taught later.
New: checklist row stays; redirects for `setup/your-first-project`, `setup/why-pip-install-fails-globally`.

**A2 (C24)** CHANGE: U02a is right. Home `welcome/man`, nothing moves. `zsh-basics/help` loses only the pager-key sentence, for a link; its four steps, `apropos`, `whatis` and `run-help` stay.
Decides: `setup` already prints `echo [-n] [-e] [-E] [string ...]`, and `computers` has eleven cards. Before `zsh-basics`, only `welcome/man` says "anything in `[ ]` is optional". `welcome` needs it itself: the hint in "Provoke and read errors" says "compare the flag you gave to the list in brackets".
No redirect needed; exercise, questions, goal and glossary term stay.

**A3 (new row)** KEEP. The journal tip moves from `welcome/needs` to the end of `setup/lab`, after "Check the result", so that the `ls` output printed there stays true. Words unchanged.
Decides: `setup/lab` "If `~/lab` already exists it prints a message and does nothing". Before the kit, `>> ~/lab/journal.txt` fails with "no such file or directory" (tried in zsh with a missing folder). A student who then creates the folder blocks the kit.
It is a `tip`, so not locked. It has no ID, and nothing else in the sources names the journal.

**A4 (new row)** KEEP. Home `setup/myvalues`. In `welcome/legend` the chip, the `ping` line and one sentence with a link stay.
Decides: `welcome/legend` itself says "Skim it now, and come back after setup". Nothing else in `welcome` needs the values, and "eight labs you can try right away" does not count this one.
New: the lab stands a third time, in `net-local`, where the text beside it names "The `myvalues` widget on this". That one stays. "You will meet it again in [Setting up your lab]" must be reworded, still naming `net-local`.

**A5 (C22: `man`, `echo`, `env`)** CHANGE. One card each:
- `man`: in `welcome/man` (follows A2), ID `cmd-man`, titled "man". Add `-a`, the `col -b` trap and "BSD tools often reject `--help`"; keep `-P` and "Save a page as plain text".
- `echo`: `zsh-basics/output`. Add `-E`, the wildcard example, collapsing spaces.
- `env`: `zsh-basics/env`. Add `env LANG=C date`.

New: redirects for `cmd-man`'s old place, `cmd-man-first`, `cmd-echo-first`, `cmd-env-first`.
Errata, do not carry over: "`env -i` removes `PATH` too, so inside it you must name programs by their full paths". `env -i date` works (tried on Linux, not on a Mac).
