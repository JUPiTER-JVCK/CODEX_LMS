# Phase 4 pilot: changed claims

`files`, `code-hello` and `code-vars`, compared with Phase 3. Changes of wording alone are not listed.

## `files`

| Section | Old | New | Why |
| --- | --- | --- | --- |
| opening | (none) | "a wrong idea about paths or permissions comes back to bite you later" | The opening says why the chapter matters |
| layout, drawing | `usr/bin, sbin` "(ls, grep, ping ...)"; `bin, sbin` "(sh, zsh, cp, mv ...)" | "(grep, awk, ssh ...)"; "(ls, cp, mv, sh, zsh, ping ...)" | E047 |
| paths, table | `/usr/bin/ls` | `/bin/ls` | E047 |
| reference, card `cp` | "the copy gets the new timestamp and your default permissions unless you ask to preserve them" | "a new copy gets a new timestamp and the permissions of the original, less those your `umask` removes [...] A file that was already there keeps its own permissions, unless you use `-p`." | E046 |
| paths, view, space, helpers, archives, owners | (the cards stood here) | A paragraph in each says what the commands do, with the options that the practice needs, and links to their group | 37 cards moved to the new "Command reference" |
| sim | "supports the commands used in the `term sim` examples: ..." | "knows these commands: ..." | `term sim` is a name from the source, not one the reader sees |
| sim, practice | Two closing paragraphs with "Next:" | One, under "Key terms and what comes next" | One closing |
| goals, summary, needs | (no summary, no needs) | Six sentences; `setup` and `zsh-basics` | Task 4.1 |
| time | 73 minutes | 75 minutes | The formula of Task 1.4 |

## `code-hello`

| Section | Old | New | Why |
| --- | --- | --- | --- |
| opening | "This part of the book teaches you to write code" | (left out; the chapter opens from the shell the reader knows) | The part holds far more than these chapters |
| two | "You have now written the same ideas twice" | "Every example and mission so far came in two spellings of the same ideas" | E057: the reader may have picked one language |
| next | Also named the networking chapters, said "you will be ready for the rest of the book" and pointed to Thinking Like a Programmer | None of the three | Networking is three parts later; the closing leads to the next chapter only |
| summary | (none) | Five sentences | Task 4.1 |
| time | 40 minutes | 75 minutes | The formula of Task 1.4 |

## `code-vars`

| Section | Old | New | Why |
| --- | --- | --- | --- |
| box | `let` and `const` were explained only inside the steppers | The text explains both before the first stepper | A term is explained where it first appears |
| kinds | "You can add two numbers but not two sentences. You can shout a piece of text but not a number." | "You can multiply two numbers but not two sentences. You can turn a piece of text into capitals but not a number." | Sentences can be added: `+` joins text |
| kinds | Whole and decimal numbers as two types, also under JavaScript | A sentence says JavaScript has one type, `number` | The table alone misleads |
| kinds | "The four kinds you will use constantly" above five rows | "These are the types you will use constantly" | E059 |
| names | "Avoid words the language already uses (`print`, `class`, `for`, `if`), because shadowing them causes confusing errors." | `class`, `for` and `if` are refused; `print` and `console` are accepted and then the next call fails | E058, tried with Python and Node |
| needs, summary | (none) | `code-hello`; five sentences | Task 4.1 |
| time | 90 minutes | 90 minutes | unchanged by the formula |

## For Gate 4

1. **Folder or directory.** The pilot writes "folder" in prose and tables and says once that Unix calls it a directory. Command cards keep "directory".
2. **Cards.** A card left its section unless the text there teaches it. Six stayed in `files`: `cat`, `stat`, `find`, `mdfind`, `mdls`, `xattr`.
3. **Study times.** The formula counts `code-hello` as 75 minutes, not 40.
4. **Not changed:** E045 (the locked box in `files/perms`) and E048 (`zcat` on a Mac, not tried).

## Corrected in `files` after Gate 4

Gotti allowed these four corrections on 24 December 2026. They came with wave 1.

| Section | Old | New | Why |
| --- | --- | --- | --- |
| find, transcript | `-size +1k` lists two files; the largest are 17397 total, `access.log`, `scan.txt`, `ping.log` | Also `sec/auth.txt`, `sec/dns.txt`, `sec/zone.txt`; 32470 total, `access.log`, `sec/auth.txt`, `sec/dns.txt` | E370, run in zsh 5.9 and in the simulator |
| recipes, transcript | `find . -type f \| wc -l` prints 14 | 21 | E370 |
| project, stretch goals | `ls -t lab-*.tgz \| tail -n +6 \| xargs rm -f` | `ls -t lab-<->-<->-<->.tgz \| tail -n +6 \| xargs rm -f`, with a sentence on `<->` and "Delete nothing until Step 4 has printed `restore matches`, because a broken archive would count as one of the five." | E403, run in zsh 5.9 |
| project, step 1 | `find . -type f ! -name '.DS_Store' \| sort \| head -20` | Without `\| head -20` | E410: the lab has 21 files, and the last one was cut off |
| project, step 4 | `diff -r --exclude backups ...` | `diff -r --exclude backups --exclude .DS_Store ...` | E411: step 2 leaves `.DS_Store` out of the archive, so the comparison has to do the same |
