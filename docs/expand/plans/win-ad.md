# Build plan: Windows and Active Directory

This plan is for chapter `win-ad`. Gotti approved it on 26 December 2026, with the changes in the approval section. The chapter may now be built. The approval overrides the brief where the two differ.

Brief: `docs/expand/research/win-ad.md`. Checks: `docs/expand/research/win-ad-checks.py`. The brief is unverified in places. Every claim the chapter prints is rechecked against the cited source or a real run on the day of writing. Windows output is taken from the capture workflow, or marked not run. Do not invent command output.

## Identity

| Item | Value |
| --- | --- |
| ID | `win-ad` |
| Title | Windows and Active Directory |
| Part | Defensive Security (`sec`) |
| Place | After `#sec-access`, before `#sec-web` |
| Proposed file number | `1167`, between `1165` and `1170`. The lead chooses the number when placing the chapter. |
| Level | intermediate |
| Planned time | 170 minutes. Recount after the text exists. Stay inside 160–180. |
| Project time | 90 minutes, stated on the project |

`needs`: `#sec-identity`, `#sec-access`, `#files`. Decided.

The lead updates the Next link of `#sec-access`, which now names `#sec-web`, so that it names `#win-ad`. The chapter’s own Next link names `#sec-web`.

## What the reader can do

- Read a PowerShell pipeline as objects, and use `Get-WinEvent` to select Security events.
- Read a user and a group, on a Windows machine or from a supplied export.
- Say what a SID is, what an access token holds, and why an administrator’s desktop uses a filtered token until elevation.
- Step an access check through a DACL, including a deny that must come before an allow.
- Follow a domain logon through Kerberos, and say when NTLM is used instead. Link `#sec-identity/kerberos` for the ticket idea.
- Read events 4624, 4625, 4662, 4672, 4720, 4728, 4732, 4740, 4768, 4769, 4771 and 4776.
- Place Group Policy in local, site, domain and OU order, including enforced links and blocked inheritance.
- For password spraying, Kerberoasting, pass-the-hash, DCSync, a golden ticket, and an account added to an admin group: say what the abuse depends on, which logs can show it, how a defender looks for it, and how to reduce it. No attack tool commands.
- Say that a domain needs a domain controller, and which optional home-lab path is documented for an Intel Mac and for an Apple silicon Mac.

The taught path needs no Windows machine. The supplied exports are enough.

## Sections

| Section ID | Heading | Labs |
| --- | --- | --- |
| `opening` | Who signed in | |
| `powershell` | PowerShell: objects and the pipeline | `lab-winad-pipeline` |
| `tokens` | SIDs, tokens and UAC | `lab-winad-token` |
| `dacl` | Access-control lists and their order | `lab-winad-dacl` |
| `kerberos` | Kerberos in a domain, and NTLM | `lab-winad-logon` |
| `events` | Security events and Get-WinEvent | `lab-winad-filter` |
| `policy` | Group Policy | `lab-winad-policy` |
| `defender` | Six abuses, read by a defender | `lab-winad-spray` |
| `accounts` | Users and groups | `lab-winad-admin` |
| `homelab` | Optional home lab | |
| `mistakes` | Common mistakes | |
| `practice` | Practice | |
| `real` | See it for real | |
| `terms` | Key terms and what comes next | |

Eight labs, matching the brief. Each lab works offline in the page, from the brief’s teaching rules. Keyboard, one column near 390 px, light and dark, state not by colour alone, step buttons when motion is reduced. Each lab shows its simplified-model note once. The explanation of a failure sits after the reader has tried, and captured output stays hidden until the reader checks an answer.

The IDs in this table are proposed. They stay as written only after Gotti approves this plan.

## Practice

| ID | Kind |
| --- | --- |
| `winad-ex-admin` | Python: `admin_path` |
| `winad-ex-spray` | Python: `classify_failures` |
| `winad-ex-pipeline` | Thinking: `Select-Object Id` before a filter on `TimeCreated` |
| `winad-ex-dacl` | Thinking: a deny below an allow |
| `winad-ex-krb` | Thinking: 4768 is not on the workstation |
| `winad-ex-lockout` | Thinking: which pattern a per-account lockout misses |
| `winad-ex-ticket` | Thinking: what this chapter adds for a golden ticket |
| `winad-check` | Checkpoint, the eight questions in the brief |
| `winad-project` | Project: Who logged in, and how did they become an administrator? |

Each exercise has a starter that fails, a solution that passes, and a hint that does not write the answer. The task does not write the answer either.

The path from a new account to an administrator is taught in the events section and the defender section, practised in `lab-winad-admin`, and tested once in `winad-ex-admin`. It is not a checkpoint question. The spray rule is Lab 7 and `winad-ex-spray`, not a checkpoint.

## Fixtures and real output

The project ships:

- a Security-log export with the twelve event IDs, labelled as a lab fixture;
- a user and group export;
- a short note of which audit policies the fixture assumes;
- recorded SHA-256 hashes of those files.

Capture the local events on a GitHub-hosted Windows runner, from the capture branch. Try 4624, 4625, 4672, 4720, 4732, 4740 and 4776. Publish only those filtered events. Do not publish a full Security log, and do not publish tokens or keys. Domain events 4662, 4728, 4768, 4769 and 4771 need a domain controller. If that runner has no domain controller, mark those events not captured. Do not invent them as if they were exported.

The project log is one consistent file written from Microsoft’s documented fields. The real local events check the format. Label the file, the chapter and the project: `constructed for this book, not exported from a real machine`. That sentence is the approved exception to inventing export rows. It applies only to this labelled project log.

`Get-WinEvent` stays marked untested until a captured run shows it. See it for real uses `Get-WinEvent` when the reader has a Windows machine, and the supplied export otherwise.

The twelve event IDs each appear with the machine that writes them, where the Microsoft page says so. 4768 is on the domain controller. 4728 is cited from the group-management page and Appendix L until the dedicated event page is rechecked. A missing event can mean auditing was off.

The optional home lab stays optional. On an Intel Mac, the Server 2025 evaluation is not called a supported Mac install. On Apple silicon, the documented optional path is Samba on a Linux host, and that path does not produce the Windows Security event IDs.

## Sources to recheck

- Microsoft pages for the twelve event IDs, and the Group Policy processing page.
- The DACL order: explicit denies before explicit allows, explicit ACEs before inherited ACEs, and the case where an earlier allow ends the check.
- The Kerberos and NTLM pages named in the brief. Link `#sec-identity` and do not repeat the cinema paragraph.
- Windows Server 2025 evaluation, the x64 requirement, Apple’s Boot Camp page, and Microsoft’s Mac page. Do not claim M4 or M5.
- Samba’s domain-controller wiki. Do not claim a macOS Samba domain controller.

## What this chapter does not do

- No attack tool commands, password lists, ticket formats to forge, or steps for copying secrets.
- No second Kerberos introduction.
- No claim that one event proves a golden ticket. The brief found no Microsoft page that says so.
- No claim that one `0x17` ticket proves Kerberoasting.
- Do not invent fixture bytes, except the labelled project log described above.
- No lab ships on placeholder data. If a capture fails, report what failed and carry on with the rest.
- No answer before or inside a lab. Captured output stays hidden until the reader answers. No author notes in the text.

## Links

`#sec-identity`, `#sec-access`, `#files`, `#sec-detect`. One sentence of contrast with `#files` for owners and mode bits, and one sentence with `#sec-access` for application authorisation.

## Files the build would touch

The chapter builder writes `chapters/ch_sec_13c_winad.py`, the lab widget in `src/ws-winad.js`, `src/winad.add.css` if the widget needs its own rules, `test/winad.py`, and the project files under `data/win-ad/`. The lead places the chapter in `data/placements.json`, updates the Next link of `#sec-access`, adds `winad` to the CI browser matrix, rebuilds `dist/`, and updates the generated tables.

## Who builds each piece, and the test

The chapter builder writes the chapter, the lab widget, the page test and the project files. The lead places the chapter, rebuilds `dist/`, and updates the generated tables. An independent reviewer compares the finished chapter with this plan and the brief. The builder does not approve the chapter.

| Piece | Built by | Proved by |
| --- | --- | --- |
| `lab-winad-pipeline` | Chapter builder, in `src/ws-winad.js` | `test/winad.py`: filter `Id -eq 4624` keeps the first and third objects; `Select-Object Id` then a filter on `Id` still works; `Select-Object TimeCreated` before the filter reports that `Id` is gone |
| `lab-winad-token` | Chapter builder | `test/winad.py`: rename keeps SID `S-1-5-21-1-2-3-1104`; an administrator who has not elevated shows the filtered token |
| `lab-winad-dacl` | Chapter builder | `test/winad.py`: allow then deny grants read; deny then allow denies it; an explicit allow before an inherited deny allows the read |
| `lab-winad-logon` | Chapter builder | `test/winad.py`: a domain Kerberos logon shows 4768 then 4769 on the domain controller and 4624 on the target; NTLM shows 4776; a local logon does not show 4768 |
| `lab-winad-filter` | Chapter builder | `test/winad.py`: a 4625 filter inside the spray window shows the failures; a filter that also hides 4728 removes the group add from view |
| `lab-winad-policy` | Chapter builder | `test/winad.py`: the OU value wins when the OU sets one; blocking inheritance changes nothing if the OU already sets the value; an OU with no value of its own takes the domain value, loses it when inheritance is blocked, and keeps it when the domain link is enforced |
| `lab-winad-spray` | Chapter builder | `test/winad.py`: eight accounts with one failure each are a spray at a threshold of five; six failures of one account are a burst; a one-minute window splits the eight and the spray disappears |
| `lab-winad-admin` | Chapter builder | `test/winad.py`: 4720, then 4728 into Domain Admins, then 4624 and 4672, is the path; a 4728 with no later 4624 is “added, not yet seen signing in”; a 4732 into local Administrators is not a Domain Admins change |
| `winad-ex-admin` | Chapter builder | `python3.12 test/blocks.py win-ad`: starter fails, solution passes |
| `winad-ex-spray` | Chapter builder | The same `blocks.py` run |
| `winad-ex-pipeline` | Chapter builder | Independent reviewer, against the brief’s answer. `blocks.py` does not check thinking exercises |
| `winad-ex-dacl` | Chapter builder | The same reviewer check |
| `winad-ex-krb` | Chapter builder | The same reviewer check |
| `winad-ex-lockout` | Chapter builder | The same reviewer check |
| `winad-ex-ticket` | Chapter builder | The same reviewer check |
| `winad-check` | Chapter builder | Independent reviewer, all eight answers against the Microsoft pages cited in the brief |
| `winad-project` | Chapter builder | Independent reviewer, against the labelled project log and the rubric. The project files are checked below |
| Filtered local events | Capture workflow, on its own branch | The published file holds only the event IDs that were captured. It is not a full Security log. Missing IDs are listed as not captured |
| Project Security log | Chapter builder | The file, the chapter and the project say `constructed for this book, not exported from a real machine`. The format matches the captured local events. Its SHA-256 is the recorded hash |
| User and group export | Chapter builder, from the same Windows run where the runner can export local users and groups | The export names the accounts the project asks about. Its SHA-256 is the recorded hash. If the export cannot be taken, report that |
| Audit-policy note | Chapter builder | The note names the policies the capture assumes. The project text does not claim an event the note says was not audited |
| Download of each project file | Chapter builder, reusing the download method in `src/ws-7-pktlab.js`, including the copy fallback | A browser test downloads the file and checks that the bytes match the recorded SHA-256 |
| Recorded hashes | Chapter builder | `shasum -a 256` of each shipped file matches the recorded hash. A sample the reader compiles is not one of these files |
| Optional home lab | Chapter builder | The box is marked optional. Untested install steps stay marked untested |

`python3.12 docs/expand/research/win-ad-checks.py` proves the brief’s Lab 1, Lab 3 and Lab 6 rules, and the two Python solutions against their starters. It does not test a finished lab. After the lead rebuilds, `test/winad.py` proves the eight labs in the page and the project-file downloads. `test/blocks.py win-ad` proves only the Python exercises. An independent reviewer checks every thinking exercise, the checkpoint and the project against the source, and records the result. The builder does not approve that check. Every browser suite is run locally before a push.

## Approval, 26 December 2026

Gotti approved this plan with these changes. The IDs stay as written.

1. Capture on a GitHub-hosted runner. The capture workflow lives on its own branch and is never merged into `expand/v3` or `main`.
2. Try the local event IDs named above. Domain events stay uncaptured unless a domain controller produced them.
3. The project log is constructed from documented fields, checked against the real local events, and labelled `constructed for this book, not exported from a real machine`.
4. The reader downloads each project file by the method in `src/ws-7-pktlab.js`, including the copy fallback. The downloaded bytes must match the recorded hash.
5. `test/blocks.py` proves the Python exercises only. The independent reviewer checks the thinking exercises, the checkpoint and the project.
6. Gate 2 lessons apply: no answer before or inside a lab, captured output hidden until the reader answers, no author notes, and every browser test run locally before pushing.
