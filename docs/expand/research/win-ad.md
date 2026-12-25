# Research brief: Windows and Active Directory

This file is a research brief for a later coding agent. It is not the finished chapter. The prose uses British spelling. Every command is **UNTESTED**. No Windows command was executed. No event-log export was collected. Any output shape is a sketch, not a captured run.

Access date for sources fetched for this brief: **25 December 2026** (America/New_York).

The reader’s machine is a Mac. The chapter uses supplied exports. A Windows virtual machine is optional, and product names for that path are **LIKELY TO CHANGE**.

---

## 1. Goals, prerequisites and position in the book

### Position

Proposed, not decided: after `#sec-identity`, inside Defensive Security. `#sec-identity` already names Kerberos, Active Directory, a service account, the domain controller, and two attacks. This chapter must not reteach that paragraph and must not add attack steps.

The research file is `win-ad.md`. The chapter ID and the title are questions for Gotti, in section 9.

### After this chapter the reader can

- Say what a security identifier is, and why a renamed account is still the same account.
- Explain an access token, and why an administrator’s desktop process does not hold the full administrator token until elevation.
- Read a discretionary access-control list well enough to tell an empty list from a missing list.
- Read a supplied Security-log export and separate a successful logon from a failed one, and an interactive logon from a network logon.
- Place a user, a computer, an organisational unit and a Group Policy link on one domain sketch.
- Say why a daily account should not sit in Domain Admins, and which machine holds the directory.

### Before this chapter

Proposed needs, at most three: `#sec-identity`, `#files`, `#sec-access`. `#sec-identity` is the home of Kerberos. `#files` is the home of Unix permissions, which this chapter contrasts with once. `#sec-access` is the home of authorisation. Gotti has not confirmed this list.

### Time and level

Intermediate. Planned chapter time: 170 minutes. The project is outside that total. The formula is the one already used in the book: 200 words = 1 minute, 6 lines of code = 1 minute, a runnable example +0.5, an interactive lab 5, a Python exercise 12, a thinking exercise 5, a checkpoint question 1. Command cards and the project count as 0.

### What this chapter is not

It is not a second Kerberos lesson. It is not a guide to credential theft, ticket forgery, or password guessing. `#sec-identity` already names Kerberoasting and the golden ticket in two sentences. This chapter links there and stops. It does not describe tools that extract credentials. It does not ask the reader to join a real organisation’s domain.

---

## 2. What the book already covers, and what is new

### Already covered

- `#sec-identity` teaches Kerberos with the cinema analogy, names Active Directory, a service account and the domain controller, and names two ticket attacks only at that level. Chapter source: `chapters/ch_sec_13_identity.py`.
- `#sec-access` is the authorisation chapter. This brief did not re-read every section. The coding agent checks it before writing a second permission lesson.
- `#files` teaches Unix owners and mode bits. Windows permissions are a contrast, not a replacement.
- `#defend` is “Defending Your Mac and Servers”. It is not a Windows directory chapter. Link it only if the text mentions defending a machine the reader owns.

### What is new

Security identifiers, access tokens, User Account Control, NTFS access-control lists, Security-log events 4624 and 4625, domains, organisational units, Group Policy links, and a least-privilege reading of Domain Admins. The Mac reader does this from supplied files.

---

## 3. Section outline with the time budget

### Mix

| Piece | Count | Minutes |
| --- | ---: | ---: |
| Prose, about 4,400 words | | 22 |
| Runnable examples | 4 | 2 |
| Labs | 6 | 30 |
| Python exercises | 2 | 24 |
| Thinking exercises | 5 | 25 |
| Checkpoint | 8 | 8 |
| Worked reading of one export | | 59 |
| **Total** | | **170** |

The 59 minutes are the sections themselves: reading a SID, a token, an ACL, a log line and a domain sketch, with the labs beside them. Recount after the chapter exists.

### Section budgets

| Section | Minutes |
| --- | ---: |
| Opening and the Mac path | 8 |
| Accounts, SIDs and tokens | 28 |
| UAC and elevation | 22 |
| NTFS lists | 24 |
| Security log | 32 |
| Domain, OU and Group Policy | 32 |
| Least privilege and the domain controller | 16 |
| Practice, apart from the project | included above as exercises |
| **Chapter total** | **170** |

Practice minutes sit inside the section that teaches the idea, except the project.

### Chapter shape

The shape in `docs/restructure/STYLE.md`. See it for real uses the supplied export. It does not assume a Windows machine.

---

## 4. Research notes per section, with sources

### Versions, licences, platforms

| Item | What was read | Source |
| --- | --- | --- |
| AD DS overview | A directory stores users, computers and shared resources. Domain controllers in a domain replicate a copy of that domain’s directory. | https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview |
| SIDs | A SID identifies an account or group. A domain SID is the domain SID plus a relative identifier. SIDs are not reused. An access token holds the user’s SID and group SIDs. | https://learn.microsoft.com/en-us/windows/security/identity-protection/access-control/security-identifiers |
| UAC | An administrator sign-in creates a standard token and an administrator token. The desktop uses the standard token until elevation. | https://learn.microsoft.com/en-us/windows/security/application-security/application-control/user-account-control/how-it-works |
| ACLs | A missing DACL grants full access to everyone. An empty DACL denies all access. A SACL records audit attempts. | https://learn.microsoft.com/en-us/windows/win32/secauthz/access-control-lists |
| NTFS | NTFS is the default file system on modern Windows and uses ACLs. | https://learn.microsoft.com/en-us/windows-server/storage/file-server/ntfs-overview |
| Event 4624 | A successful logon is logged on the computer that was accessed, where the session was created. | https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4624 |
| Event 4625 | A failed logon is logged on the computer where the attempt was made. The same page lists logon types, including 2 Interactive, 3 Network and 10 RemoteInteractive. | https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4625 |
| Group Policy | A GPO has a container in the domain and a template in SYSVOL. Links can be site, domain or OU. Computer policy applies at startup. User policy applies at sign-in. Higher links are inherited by default. | https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview |
| Securing AD | Least privilege, secure administrative hosts, and protection of domain controllers. The page names credential theft as a risk. It does not need to be turned into a procedure here. | https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/best-practices-for-securing-active-directory |
| Autoruns | Version 14.31, published 9 December 2026, Windows tool. Not required. | https://learn.microsoft.com/en-us/sysinternals/downloads/autoruns |

The Autoruns licence text was not fetched. Do not invent it. **LIKELY TO CHANGE:** the version and the download size.

Windows evaluation downloads, virtual-machine products and their prices were not checked. Do not name a free Windows download until someone reads the current Microsoft page.

### Opening situation

A colleague sends a folder: a user list, one ACL export, and a Security-log extract from a lab domain called `LAB`. The names are invented for the book. The reader has to say who signed in, from where, and which account has more rights than its daily work needs.

### SIDs and tokens

People use names. Windows uses SIDs. Renaming an account does not create a new SID. Deleting an account and creating another with the same name creates a new SID, and the old access does not follow. The SID page says this for a domain user who leaves and returns.

The token is built at sign-in. It carries the user SID and the group SIDs. A later permission check uses the token, not the typed name.

Teaching SID for the exercises: `S-1-5-21-100-200-300-1104`. The last number is the relative identifier. Well-known SIDs are a different shape. The chapter says that once and does not make the exercise parse every well-known SID.

### UAC

The UAC page says that, by default, an administrator’s applications run with the standard token, and that elevation asks for consent or credentials. The desktop process is the parent, so ordinary programs inherit the standard token. The chapter may say that. It must not describe how to bypass the prompt.

### NTFS lists

`#files` already taught that a Unix file has an owner and mode bits. One contrast is enough: an NTFS object carries a list of entries, each naming a trustee and allowing, denying or auditing a right.

The ACL page’s two edge cases belong in the chapter, because they surprise a reader who thinks “empty means open”:

- no DACL: full access to everyone;
- empty DACL: no access.

Do not add a full inheritance algorithm. The coding agent may mention that child objects inherit unless inheritance is blocked, and must not invent the order of Deny and Allow. A TechNet Magazine article describes one evaluation order. It was not fetched in full for this brief. Leave the order out until that page, or a current replacement, is read.

### Security log

4624 means a logon session was created on the accessed computer. 4625 means a logon failed on the computer where the attempt was made. Logon type 2 is interactive. Type 3 is network. Type 10 is Remote Desktop. A successful network logon is not a person sitting at that keyboard.

The 4625 page also contains monitoring advice that names attack tools. Do not copy that advice into the chapter. The chapter teaches the fields a reader needs: event ID, time, account, logon type, and the computer that wrote the event.

Supplied exports are labelled as lab fixtures. They are not a recording of a real organisation.

### Domain, OU and Group Policy

A domain is the boundary named on the AD DS page. A domain controller holds the directory and replicates it. An organisational unit is a container inside the domain. The Group Policy page says an OU is the lowest-level container to which Group Policy settings are assigned, and that links on a parent are inherited by default.

The lab’s “block inheritance” toggle is a teaching control. The Group Policy Processing page was not fetched. Do not print a full precedence order, and do not describe enforcement, until that page is read.

### Least privilege

The securing-AD page says to protect Enterprise Admins, Domain Admins and Administrators, and not to use highly privileged accounts for everyday work. The chapter uses that recommendation. It does not list ways to obtain those rights.

`#sec-identity` already says a service account should not be used for an interactive login, and that the domain controller should be guarded. Link those sentences. Do not repeat the attack names as a new lesson.

### What is simplified

The labs use short SIDs and a small domain. Real domains have more groups, trusts and policy settings. The chapter says so.

---

## 5. Analogy, pictures and lab specifications

### Main analogy

A SID is the account’s staff number. The name on the badge can change. The number does not. The access token is the badge the door actually reads. Group Policy is a notice pinned on a corridor: everyone whose office is down that corridor sees it, unless the corridor door is marked as not passing notices on. Say once that the analogy is not the directory.

### Pictures

Original drawings only: a SID broken into authority, domain numbers and RID; two tokens for one administrator; a DACL with one allow and one deny; a domain with one OU and one linked GPO. Do not copy Microsoft diagrams.

### Accessibility rules for every lab

Offline. Keyboard. One column at about 390 px. Light and dark, state not by colour alone. Reduced motion: step buttons. Say when the lab is a simplified model.

### Lab 1 — Name and SID (comparison)

- **Teaches:** the SID identifies the account; the name does not.
- **Reader controls:** rename the account; or delete it and create the same name again.
- **On screen:** the SID before and after.
- **Rules:** rename keeps `S-1-5-21-1-2-3-1104`. Delete and recreate issues a new SID. The lab SIDs are teaching values.
- **Failure to discover:** treat the recreated name as the old account.
- **Sketch:** name field, SID line, two buttons.
- **Simplified:** no real directory.

### Lab 2 — Which token (comparison)

- **Teaches:** an administrator’s ordinary program uses the filtered token.
- **Reader controls:** standard user, administrator at the desktop, administrator after elevation.
- **On screen:** which token the program holds.
- **Rules:** administrator and not elevated → filtered token. Administrator and elevated → administrator token. Standard user → standard token.
- **Failure to discover:** say the desktop already holds the full administrator token.
- **Sketch:** three role buttons and one token line.
- **Simplified:** no real elevation prompt.

### Lab 3 — Empty list or missing list (fault to diagnose)

- **Teaches:** a missing DACL and an empty DACL are opposite cases.
- **Reader controls:** missing DACL, empty DACL, or a list with one trustee.
- **On screen:** everyone, nobody, or the listed trustee.
- **Rules:** missing → everyone. Empty → nobody. One trustee → that trustee only.
- **Failure to discover:** read the empty list as “no restrictions”.
- **Sketch:** three list states and one result.
- **Simplified:** one object, no inheritance.

### Lab 4 — Read the logon (fault to diagnose)

- **Teaches:** event ID and logon type answer different questions.
- **Reader controls:** pick a supplied line.
- **On screen:** success or failure, and interactive, network or remote interactive.
- **Rules:** 4624 with type 2 is an interactive success. 4624 with type 3 is a network success. 4625 is a failed logon. The lines are fixtures.
- **Failure to discover:** call a type 3 success a person at the keyboard.
- **Sketch:** log lines and a classification.
- **Simplified:** five fields only.

### Lab 5 — Where the policy applies (step-through)

- **Teaches:** an OU link reaches that OU and, by default, its children.
- **Reader controls:** computer OU; block inheritance on or off.
- **On screen:** applied or not applied.
- **Rules:** link on `Staff` applies to `Staff` and to `Staff/Laptops` unless inheritance is blocked. It does not apply to `Servers`.
- **Failure to discover:** leave inheritance blocked and expect the child OU to receive the link.
- **Sketch:** small tree and one result.
- **Simplified:** one link, no site or domain link, no precedence order.

### Lab 6 — Daily account (fault to diagnose)

- **Teaches:** Domain Admins is not a daily group.
- **Reader controls:** membership of a daily account.
- **On screen:** within the daily role, or too much privilege.
- **Rules:** daily account outside Domain Admins passes. Membership fails.
- **Failure to discover:** accept Domain Admins because the person is an administrator sometimes.
- **Sketch:** account card and group list.
- **Simplified:** one group decides the lab result. Real privilege reviews look at more groups.

Six labs. Kinds: comparison, fault, step-through.

---

## 6. Exercises and checkpoint questions with answers

Hints move one step. Commands **UNTESTED**. The checks below were run against each starter and each solution. See section 8.

### Python exercise A — Read a teaching SID

**Task.** `parse_sid(text)` accepts a string such as `S-1-5-21-100-200-300-1104`. It returns a dict with `authority` 5, `subauthorities` `[21, 100, 200, 300]` and `rid` 1104. Raise `ValueError` if the string does not start with `S-1-` or if a field is not an integer.

**Starter.** Treat the fourth field as the RID. The teaching SID then returns 21, and the check fails.

**Hint.** The RID is the last field, not the first number after `S-1`.

**Solution sketch.** Split on `-`. Check the prefix. Convert the remaining fields. The authority is the first of those. The RID is the last. The middle fields are the subauthorities.

**Why.** The name is not in the SID. The last number is the part that distinguishes this account inside its domain.

### Python exercise B — Classify a logon line

**Task.** `event_kind(event_id, logon_type)` returns `"interactive"`, `"network"` or `"remote-interactive"` for event 4624 with types 2, 3 or 10. Event 4625 returns `"failed"`, whatever the type. Any other event ID raises `ValueError`. An unknown type on 4624 raises `ValueError`.

**Starter.** Return `"interactive"` for both 4624 and 4625. The network check and the failure check fail.

**Hint.** Decide the event ID before the logon type.

**Why.** A failed network logon and a successful network logon are different facts. Neither one is a person at the keyboard.

### Thinking 1

**Task.** An account `alex` was deleted, and a new account `alex` was created. A file still allows the old SID. Can the new `alex` open it?

**Answer.** No. The new account has a new SID. The name matching is not the permission check.

**Why.** The SID page says a SID is not reused.

### Thinking 2

**Task.** An administrator is reading mail. Which token does that mail program hold, before any elevation?

**Answer.** The standard token. Elevation is a separate step.

**Why.** The UAC page says administrator applications run as a standard user until elevation.

### Thinking 3

**Task.** A file has a DACL with no entries. Who can open it?

**Answer.** Nobody. A missing DACL would be the opposite case.

**Why.** The ACL page states both edge cases.

### Thinking 4

**Task.** A 4624 event has logon type 3. What may the reader not conclude?

**Answer.** That a person signed in at that computer’s keyboard. Type 3 is a network logon.

**Why.** The logon-type table on the 4625 page separates type 2 from type 3.

### Thinking 5

**Task.** `#sec-identity` already says a service account should not be used for an interactive login. What does this chapter add?

**Answer.** How to see that account in a directory and a log: its SID, its groups, and whether a logon line is interactive. It does not add an attack procedure.

**Why.** One concept, one home.

### Checkpoint

1. **What does Windows use internally to identify an account?** Its SID.
2. **Does renaming an account change its SID?** No.
3. **What does an access token carry?** The user’s SID and the SIDs of the user’s groups.
4. **Before elevation, which token does an administrator’s desktop program use?** The standard token.
5. **What does an empty DACL grant?** No access.
6. **Where is a successful logon event 4624 written?** On the computer that was accessed, where the session was created.
7. **What is an organisational unit?** A container in the domain, and the lowest-level container to which Group Policy settings are assigned.
8. **Should a daily account be a member of Domain Admins?** No.

Logon type 3 is not a checkpoint. Lab 4 and thinking 4 already test it.

---

## 7. The project

**Question.** Who signed in to this lab domain, and which account has more rights than its work needs?

**Level.** Intermediate.  
**Time.** Proposed 75 minutes. Not decided. Not part of the chapter total.  
**Needs.** This chapter. No Windows machine. The supplied exports.

### Files to ship

- A user list with names, SIDs and groups.
- One ACL export for a folder.
- A Security-log extract with 4624 and 4625 lines.
- A short domain sketch: domain, two OUs, one GPO link.
- A note that every file is a lab fixture.

### Loop

1. **Question.** Write the question above.
2. **Collect.** Hash the shipped files with `shasum -a 256`. **UNTESTED.**
3. **Inspect.** Match names to SIDs. Classify each log line. Read the ACL. Mark any daily account in Domain Admins.
4. **Explain.** Say what each finding does and does not show. A type 3 logon is not a keyboard logon. A renamed account is not a new SID.
5. **Report.** One page: the question, the hashes, the findings, and the limit of the fixtures.

### Expected evidence

Hashes, the classified lines, and a sentence that the files are fixtures.

### Rubric

The report separates a fact in the export from a guess. It does not describe an attack.

### Stretch

Say which GPO link applies to a named computer, using the Lab 5 rule, and name the inheritance limit.

### Offline route

The whole project works offline. No account. No domain join.

### iTERMiNAL

`#HEX` or the Bytes panel may show an export as bytes. Ordinary command beside it: `shasum -a 256`. Do not claim a panel parses Windows event logs unless the fact sheet says so. This brief did not find that claim.

---

## 8. Risks, disputed points and anything you could not verify

### Checked on the research machine

| Item | What happened | Consequence |
| --- | --- | --- |
| Lab rules and Python exercises | `python3 docs/expand/research/win-ad-checks.py` printed `all checks passed`. Each lab’s success case and failure case passed. Both solutions passed. Both starters failed. | The script tests the brief’s rules. It does not test a finished lab widget. |

### Could not verify

| Item | What happened | Consequence |
| --- | --- | --- |
| Any Windows command | Not executed. The research machine is a Mac. | Every Windows command stays UNTESTED. The chapter can stay on supplied exports. |
| Group Policy processing order | The overview was read. The processing page was not. | Do not print precedence, enforcement or a block-inheritance command. |
| ACL evaluation order | The ACL overview was read. The detailed Deny and Allow order was not. | Teach missing versus empty. Do not teach the full order yet. |
| Windows download and VM products | Not checked. | No product, price or free-tier claim. |
| Autoruns licence | Download page read. Licence text not read. | Do not state the licence. |
| Real event-log fields on a current Windows build | Documentation examples only. | Fixtures must be built and then read. Do not invent a live export. |
| `#sec-access` overlap | Not re-read line by line. | Coding agent checks before writing permissions. |

### Risks

- The chapter can slide from reading a log into an attack procedure. Stop at the fields and the defence already recommended by Microsoft.
- `#sec-identity` already names two attacks. Repeating them here would give them a second home.
- A Mac reader cannot run Event Viewer. The supplied export is the course.
- Lab fixtures that look like a real company will be mistaken for evidence. Label them.

### Easy to oversimplify

- “The account name is the identity.” False. The SID is.
- “An administrator is always elevated.” False.
- “An empty permission list means everyone.” False.
- “A successful logon means someone sat at the machine.” False for type 3.
- “Child OUs always receive the parent’s policy.” False when the lab blocks inheritance. The real processing rules still need the unread page.

---

## 9. Handoff to the coding agent

Do not choose file names, lab IDs or widget structure until Gotti has answered the questions below. Do not edit `#sec-identity` except to add a link, and only if the lead asks for that link in the same change.

### Questions only Gotti can answer

1. Where does the chapter sit? Proposed: after `#sec-identity`.
2. What are the chapter ID and title? The research file is `win-ad.md`. No ID is decided.
3. Are the three prerequisites `#sec-identity`, `#files` and `#sec-access`?
4. Is the project 75 minutes?
5. May the chapter stay entirely on supplied exports, with a Windows machine optional?

### Deliverables, after those answers

1. **Chapter shell** in the book’s shape. Finish: goals, needs, opening, sections, mistakes, In short, Practice, See it for real, key terms.
2. **SID and token section, Lab 1, Lab 2, Python A.** Finish: rename keeps the SID; the desktop token is filtered.
3. **NTFS section and Lab 3.** Finish: missing DACL and empty DACL give opposite results. Link `#files` once.
4. **Log section, Lab 4, Python B.** Finish: 4624 and 4625; type 3 is not a keyboard logon. No attack-tool list.
5. **Domain and Group Policy section and Lab 5.** Finish: OU link and default inheritance. No precedence order until the processing page is read.
6. **Least-privilege section and Lab 6.** Finish: daily account outside Domain Admins. Link `#sec-identity` for Kerberos. No new attack steps.
7. **Five thinking exercises and eight checkpoint questions** as section 6.
8. **Project** with fixture labels, hashes, and an offline route.
9. **Time recount.** Finish: 160–180. The plan is 170.
10. **Links** to `#sec-identity`, `#files`, and `#sec-access` if that prerequisite is confirmed.

### Dependencies

- The questions in this section come before the chapter ID is written into the book.
- 2 before 4 and 6.
- 3 before the project’s ACL step.
- 5 before the stretch.
- 9 last.

---

*End of brief. Windows and Active Directory only.*
