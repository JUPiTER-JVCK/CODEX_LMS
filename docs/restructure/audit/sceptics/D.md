# Sceptic, group D

Report of the agent that tried to refute these proposals (Tasks 1.2 and 1.3). What the blueprint says wins.

**Chapters:** system, scripting, servers, formats, files, computers, text, troubleshoot

**Tested:**

- D1 C11 in the form of U02b (nothing moves, `servers/services` shrinks). D2 `system/mac-formats` to `formats` (length of `formats`!). D3 SIP, TCC and extended attributes: home `files/perms`, `system/protections` shrinks.
- D4 C22 for `xxd`, `pmset`, `ps`, `file`, `netstat` (four cards), `wdutil`, `nettop`, `whois`, `flush DNS cache`, `curl -w`, `ssh-add`, `nc -vz`: home and what has to survive, one line per card (this entry may take 200 words).

**Result:**

**D1 (C11)** KEEP in U02b's form.
- Homes: `scripting/schedule` (job file, loading, unloading), `system/services` (folders, inspecting), `servers/services` (long-running services). No section moves.
- In `servers/launchd`, the agent/daemon/folder paragraph shrinks to two sentences with links. The binary-plist paragraph becomes a link.

Decides: `system/services` says "showed how to *load* your own job. Here is how to *inspect*". It has no server half.

Not listed:
- "Replace `learner` with your account name" and `which python3` stand in the paragraph that shrinks. They must stay.
- "no shell `PATH`" stays: `scripting` says it only for cron.
- All three `launchctl` cards stay.

**D2 (new row)** KEEP. `system/mac-formats` goes to `formats`, after `executables`, with table, lab and poster. `formats` takes 136 minutes, plus 8.

Decides: "both tables of pointers" needs `formats/direction`. The section itself says "[File Formats](#formats) explains the general ideas".

Change to U02b: `files/perms` gets one sentence: `cp` keeps the attributes, `cat a > b` loses them. The `[sh]` block does not go there. `files` already has `ls -l@`, `xattr -l` and `kMDItemWhereFroms` (card `mdls`). The line `file /usr/bin/* | grep -c universal` goes to `formats`.

Not listed:
- `test/formatsviz.py`, line 196
- the sentence "explains the general ideas"

**D3 (new row)** CHANGE, smaller. Home `files/perms`. In `system/protections` only the SIP bullet shrinks, to one sentence with a link: SIP also protects Apple's launchd jobs and processes. TCC, Full Disk Access and the locked box stay.

Decides:
- The quarantine bullet is already one sentence with a link: "see `xattr` in [Files](#files)".
- Only `system` has camera, microphone, automation and "Time Machine metadata". `system/disks` relies on them: "see the protections section below".

The glossary entries stay. Removing one costs a ledger line and gains nothing. Extended attributes are settled in D2.

**D4 (C22)** CHANGE. Homes, and what must survive:
- `xxd`: `computers/tools`. Carriage returns, byte-order mark. Not the faulty `0d0a` example.
- `pmset`: `system/settings`. Add `displaysleep`. `hack-physical/unlocked` keeps the command and "check both settings", because `boot` uses it.
- `ps`: `system/look`, once the process-tree exercise has moved (B4). Add `ps -o pid,ppid,comm -p $$`.
- `file`: `computers/tools`. Add `-I` and the Mach-O example.
- `netstat`: only the `networks` card goes. `addressing` keeps its card, because its exercise asks for `netstat -rn -f inet | head` before `net-local`. The `net-local` and `ports` cards stay.
- `wdutil`: `net-local/hardware`. Add the `grep` line.
- `nettop`: `net-local/hardware`. Add `-n`, `q`.
- `whois`: `dns/tools`. `hack-osint` keeps, as text, "never to the organisation", the private-person warning and the cloud-provider note.
- `flush DNS cache`: `dns/flush`. Add "If the resolver itself is down". `troubleshoot` keeps the command line as a step.
- `curl -w`: `http/timing`. `troubleshoot/timing` must name its five columns.
- `ssh-add`: `ssh/agent`. Add `-c`. U23b is wrong: the home lacks it.
- `nc -vz`: `ports/nc`. Add "Only scan hosts you own or have permission to test". U08 is wrong that nothing is lost.

Not listed: "See also" finds cards by exact title. "file (first look)" must become "file", and `See … netstat -rn` (`networks`, `ports`) and `nc -vz` (`py-net`) need new names. Otherwise these links silently turn into plain text.
Errata: `whois -r` "do not follow referrals (macOS)" looks wrong (from memory: RIPE database; `-Q` is the quick lookup).
