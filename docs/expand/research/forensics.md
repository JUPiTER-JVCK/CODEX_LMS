# Research brief: Digital forensics

This file is a research brief for a later coding agent. It is not the finished chapter. The prose uses British spelling. Every command is **UNTESTED**. No disk image was opened. No Sleuth Kit command was run. Any output shape is a sketch, not a captured run.

Access date for sources fetched for this brief: **25 December 2026** (America/New_York).

The research file is `forensics.md`. The chapter ID and the title are questions for Gotti.

---

## 1. Goals, prerequisites and position in the book

### Position

Proposed, not decided: after `#itp-intro`, or beside the Field Projects. `#itp-intro` already defines chain of custody. This chapter must link that definition and not write a second one.

### After this chapter the reader can

- Hash a supplied image and stop if the hash does not match the note.
- Examine a copy and leave the original unchanged.
- Tell a directory listing from a claim that deleted bytes are gone.
- Treat a file signature as a candidate, not as a recovered file.
- Refuse to order events when the clock is unknown.
- Write a report that stays inside what the image shows.

### Before this chapter

Proposed needs: `#files`, `#formats`, `#itp-intro`. `#files` is paths and permissions. `#formats` is the home of carving by signature, as the curriculum map’s `#itp-magic` entry also uses that word. `#itp-intro` is chain of custody. Gotti has not confirmed the list. `#crypto-hashing` is linked, not required, unless Gotti wants it as a prerequisite.

### Time and level

Intermediate. Planned chapter time: 170 minutes. The project is outside that total. Use the book’s time formula.

### What this chapter is not

It is not legal advice. NIST SP 800-86 says the guide is not a step-by-step investigation manual and is not legal advice. The chapter says the same. It does not image a disk the reader does not own. It does not teach hiding files, wiping traces, or altering logs. The evidence is a book image.

---

## 2. What the book already covers, and what is new

### Already covered

- `#itp-intro` defines chain of custody as the record of who had the evidence, when, and what they did with it. Source: `chapters/ch_itp_00_intro.py`.
- `#itp-magic` investigates a USB stick and uses carving.
- `#formats` is the home of file formats. `#sec-files` is polyglots.
- `#itp-site` already shows the iTERMiNAL Evidence window and says SHA-256 checks byte integrity, while authenticity and chain of custody need independent evidence.
- `#itp-phone` is a phone investigation. This chapter does not reteach it.
- `#hack-blue` is defence and reporting. Link it for the report habit if the coding agent finds the overlap after reading that chapter. This brief did not re-read it in full.
- `#crypto-hashing` is the home of what a hash is.

### What is new

A disk image as a whole object: hash the image, work on a copy, list the file system, separate deletion from carving, and limit the report. The earlier projects stay the home of their own investigations.

---

## 3. Section outline with the time budget

| Section | Minutes |
| --- | ---: |
| Opening and the limit of the chapter | 12 |
| Custody, linked to `#itp-intro` | 16 |
| Hash the image, examine the copy | 28 |
| File-system listing | 28 |
| Deleted names and carving | 28 |
| Time and clocks | 22 |
| The report | 20 |
| Practice not already counted in those sections | 16 |
| **Total** | **170** |

Recount after the chapter exists.

### Chapter shape

The shape in `docs/restructure/STYLE.md`. See it for real hashes the supplied image. It does not acquire a live disk.

---

## 4. Research notes per section, with sources

### Versions, licences, platforms

| Item | What was read | Source |
| --- | --- | --- |
| NIST SP 800-86 | Published August 2006 on the CSRC page; the PDF text says September 2006. Four phases: collection, examination, analysis, reporting. The guide is from an IT view, not a law-enforcement view, and is not legal advice. It describes chain of custody and bit-stream imaging. | https://csrc.nist.gov/pubs/sp/800/86/final and https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-86.pdf |
| Sleuth Kit release | 4.15.0, published 15 April 2026. | https://github.com/sleuthkit/sleuthkit/releases/tag/sleuthkit-4.15.0 |
| Sleuth Kit site | Command-line tools and a library for disk images. Autopsy 4.23.0 was announced the same day. | https://www.sleuthkit.org/ |
| Homebrew `sleuthkit` | Stable 4.15.0. Licences IPL-1.0, CPL-1.0 and GPL-2.0-or-later. Bottles for Apple silicon and for Intel on Sonoma. Conflicts with `ffind`, because both install `ffind`. Tools include `fls`, `icat`, `fsstat`, `mmls`, `mactime`. | https://formulae.brew.sh/formula/sleuthkit |
| Volatility 3 | Release 2.28.2, 17 September 2026. The release notes add a deprecation warning for macOS analysis support. | https://github.com/volatilityfoundation/volatility3/releases |

**LIKELY TO CHANGE:** Sleuth Kit 4.15.0, Autopsy 4.23.0, Volatility 3 2.28.2.

The date disagreement on SP 800-86 stays visible. Cite the CSRC page’s “August 2006” and do not silently replace it with the PDF’s September date.

Autopsy is a graphical tool. The reader is on a Mac. This brief did not check an Autopsy Mac build. Do not require Autopsy. The command-line path is Sleuth Kit, and it is optional: the labs and a supplied listing can carry the chapter.

Volatility is not required. The release notes deprecate macOS memory analysis. Do not build a Mac memory lab on it. A memory image is out of scope unless Gotti asks for one later.

No Sleuth Kit command was run. `brew install sleuthkit`, `fls` and `mactime` are **UNTESTED**.

### Opening situation

A lab image arrives with a note: who copied it, when, and the SHA-256. The reader’s question is what the image shows about one missing file. The image is a fixture. It is not a disk from a real person.

### Custody

Link `#itp-intro` for the definition. This chapter adds the image habit: the note, the hash, and the copy. SP 800-86 treats preservation of integrity and chain of custody as part of forensic work. The chapter uses that as a reading of the guide, not as a courtroom procedure.

`#itp-site` already warns that a hash is not the whole of custody. Repeat that warning once, with the link.

### Hash and copy

SP 800-86 discusses message digests and says a hash identifies data. The book’s hash home is `#crypto-hashing`. This chapter uses SHA-256. If the current hash differs from the note, examination stops.

Work happens on a copy. The original stays unchanged. The lab makes editing the original the failure.

### Listing

A file-system listing shows names and whether the file system still treats an entry as allocated. The lab model is simplified: a missing name and an unallocated entry mean the name was deleted and the contents may still be recoverable. The chapter must say “may”. It must not promise recovery. The Sleuth Kit tool for a listing is `fls`, **UNTESTED**.

Do not teach the reader to recover files from a disk they do not own.

### Carving

`#itp-magic` and `#formats` already use carving: finding bytes by a signature. This chapter adds the limit. A signature is a candidate. A candidate becomes a file only when the length and the footer, or another stated check, also match. The lab’s failure is calling a signature a recovered file.

### Time

A timestamp is useful only with a clock note. If the note says the clock is unknown, the event cannot be ordered against another machine. The lab uses that failure. Time zones and file-system time formats stay short. `#itp-phone` already deals with phone time formats; link it if the text mentions a phone, and do not reteach that project.

`mactime` builds a timeline from Sleuth Kit output. **UNTESTED.** Do not invent a timeline.

### Report

SP 800-86’s reporting phase includes describing what was done and what else may be needed. The book’s report says what the image shows, what it does not show, and the hashes. “The user sent the file” is not shown by the presence of the file.

### What is simplified

The image is small. Real disks are large, clocks disagree, and tools disagree about damaged file systems. The chapter says so.

---

## 5. Analogy, pictures and lab specifications

### Main analogy

A sealed bag and a photocopy. The seal is checked before anyone reads. The reading is done on the photocopy. A torn corner of a page is not yet the missing letter. Say once that the bag is the image hash, and the photocopy is the working copy.

### Pictures

Original drawings: note, hash, copy; a directory entry marked deleted; a signature with and without a footer. Do not copy vendor screenshots.

### Accessibility rules for every lab

Offline. Keyboard. One column at about 390 px. Light and dark, state not by colour alone. Reduced motion: step buttons. Say when the lab is a simplified model.

### Lab 1 — Hash the image (comparison)

- **Teaches:** a mismatched hash stops the examination.
- **Reader controls:** recorded hash and current hash.
- **On screen:** unchanged, or do not examine yet.
- **Rules:** equal hashes continue. Different hashes stop.
- **Failure to discover:** examine the image after the hash changed.
- **Sketch:** two hash lines.
- **Simplified:** short teaching hashes.

### Lab 2 — Original and copy (fault to diagnose)

- **Teaches:** examination uses the copy.
- **Reader controls:** work on the copy, or work on the original.
- **On screen:** allowed, or stop.
- **Rules:** copy → allowed. Original → stop.
- **Failure to discover:** edit the original.
- **Sketch:** two cards.
- **Simplified:** no real disk.

### Lab 3 — Deleted name (fault to diagnose)

- **Teaches:** a missing name is not proof the bytes are gone.
- **Reader controls:** name present or absent; entry allocated or not.
- **On screen:** present; or deleted, contents may still be recoverable; or inconsistent listing.
- **Rules:** name present and allocated → present. Name absent and unallocated → deleted, and recovery is only possible. Any other pair → inconsistent.
- **Failure to discover:** say the file is gone because the name is gone.
- **Sketch:** directory row and allocation bit.
- **Simplified:** the lab does not scan free space.

### Lab 4 — Signature and footer (comparison)

- **Teaches:** a signature is a candidate.
- **Reader controls:** signature found; footer and length match.
- **On screen:** candidate file, signature only, or no candidate.
- **Rules:** signature and matching footer → candidate file. Signature alone → not yet a file.
- **Failure to discover:** report a signature as a recovered file.
- **Sketch:** byte strip and one result.
- **Simplified:** one signature. Carving as a format skill stays linked to `#formats`.

### Lab 5 — Unknown clock (fault to diagnose)

- **Teaches:** times need a clock note.
- **Reader controls:** clock note known or unknown.
- **On screen:** may be compared, or cannot be ordered against another machine.
- **Rules:** unknown clock → cannot order against another machine.
- **Failure to discover:** sort two machines’ times when one clock is unknown.
- **Sketch:** two timestamps and a clock note.
- **Simplified:** one clock note per machine.

### Lab 6 — Stay inside the image (fault to diagnose)

- **Teaches:** the report claims only what the image shows.
- **Reader controls:** choose a claim.
- **On screen:** supported, or not shown by this image.
- **Rules:** “file notes.txt is present” is supported when the listing shows it. “The user sent the file” is not shown by that listing.
- **Failure to discover:** write the stronger claim.
- **Sketch:** claim list and the listing.
- **Simplified:** two claims.

Six labs.

---

## 6. Exercises and checkpoint questions with answers

Hints move one step. Commands **UNTESTED**. The checks were run against each starter and each solution. See section 8.

### Python exercise A — SHA-256 of an image

**Task.** `sha256_hex(data)` returns the SHA-256 hex digest of `data`.

**Starter.** Return the MD5 hex digest. The length and the value both fail the check.

**Hint.** The chapter’s record is SHA-256, not MD5.

**Solution sketch.** `hashlib.sha256(data).hexdigest()`.

**Why.** The note and the later check have to use the same function. MD5 is not that function. `#crypto-hashing` already says MD5 is broken for security use; this exercise only needs the mismatch.

### Python exercise B — Order a timeline

**Task.** `timeline_order(events)` receives dicts with `id`, `utc` and `clock`. If any `clock` is `"unknown"`, raise `ValueError`. Otherwise return the ids sorted by `utc`.

**Starter.** Return the ids in the order given. The unsorted fixture fails. The starter also fails to reject an unknown clock.

**Hint.** Check every clock before sorting.

**Why.** An unknown clock makes the order a guess. The report must not present a guess as a sequence.

### Thinking 1

**Task.** The image hash matches the note. Does that prove who created the image?

**Answer.** No. The hash checks the bytes. `#itp-site` already says authenticity and custody need independent evidence. The note is part of that record.

**Why.** Integrity and custody are different claims.

### Thinking 2

**Task.** Why examine a copy?

**Answer.** So the original bytes stay as they were when they were hashed.

**Why.** A later hash can then still match the note.

### Thinking 3

**Task.** The directory no longer shows `notes.txt`. Are the bytes gone?

**Answer.** Not necessarily. The lab’s deleted state says the contents may still be recoverable. The chapter does not promise that they are.

**Why.** A name and the contents are different records.

### Thinking 4

**Task.** A carver finds a JPEG signature. Has a photograph been recovered?

**Answer.** Not yet. The signature is a candidate until the length and the end of the file also fit.

**Why.** Signatures occur in ordinary data too. `#formats` is the home of that idea; this chapter uses the limit.

### Thinking 5

**Task.** The listing shows `notes.txt`. May the report say the user sent that file to someone?

**Answer.** No. The listing shows that the name is present. Sending is a different claim, and this image does not show it.

**Why.** The report stays inside the evidence.

### Checkpoint

1. **What should happen if the image hash does not match the note?** Stop and record the mismatch.
2. **Which object is examined?** The copy.
3. **Where is chain of custody defined in this book?** `#itp-intro`.
4. **Does a missing file name prove the bytes are gone?** No.
5. **Is a file signature enough to call a file recovered?** No.
6. **What if a clock is unknown?** Those times cannot be ordered against another machine.
7. **Is this chapter legal advice?** No.
8. **Does the chapter ask the reader to image a disk they do not own?** No.

SHA-256 itself is not a checkpoint. Exercise A tests the function, and `#crypto-hashing` teaches the hash.

---

## 7. The project

**Question.** What does this lab image show about `notes.txt`, and what does it not show?

**Level.** Intermediate.  
**Time.** Proposed 75 minutes. Not decided.  
**Needs.** This chapter. The supplied image. No live disk.

### Files to ship

- A small disk image, labelled as a fixture.
- A note with the SHA-256, the copier, and the time.
- A listing export, so the project works without Sleuth Kit.
- A clock note.

### Loop

1. **Question.** Write the question above.
2. **Collect.** Hash the image and compare it with the note. **UNTESTED.** Work on a copy.
3. **Inspect.** Read the listing. Say whether `notes.txt` is present, deleted, or only a signature candidate. Keep the clock note beside any time.
4. **Explain.** Separate what the image shows from what it does not.
5. **Report.** Hashes, findings, limits. No claim about a real person.

### Rubric

The original hash still matches. The report does not turn a signature into a recovered file. The report does not turn a present file into a sent message.

### Stretch

If Sleuth Kit is installed, run `fls` on the copy and compare that listing with the supplied export. Store the real output. **UNTESTED.**

### Offline route

The whole project works offline from the image note and the listing export. Sleuth Kit is optional. No account.

### iTERMiNAL

`#HEX` Evidence can record a hash of a file. `#itp-site` already teaches that window, including its limit. Ordinary command: `shasum -a 256`. Do not claim the panel lists a file system unless the fact sheet says so.

---

## 8. Risks, disputed points and anything you could not verify

### Checked on the research machine

| Item | What happened | Consequence |
| --- | --- | --- |
| Lab rules and Python exercises | `python3 docs/expand/research/forensics-checks.py` printed `all checks passed`. Each lab’s success case and failure case passed. Both solutions passed. Both starters failed. | The script tests the brief’s rules. It does not test a finished lab. |

### Could not verify

| Item | What happened | Consequence |
| --- | --- | --- |
| Sleuth Kit commands | Not installed and not run. | `fls`, `icat` and `mactime` stay UNTESTED. |
| Autopsy on a Mac | Not checked. | Do not require Autopsy. |
| Image bytes | Not built. | Do not invent file names beyond the teaching name `notes.txt`, and do not invent hashes. |
| SP 800-86 date | CSRC page says August 2006. The PDF text says September 2006. | Print both, or recheck, rather than one silent date. |
| `#hack-blue` overlap | Not re-read in full. | Coding agent checks the reporting section before writing a second report lesson. |
| Volatility for this chapter | Release notes deprecate macOS analysis support. | Keep memory images out of this chapter. |

### Risks

- Forensics text can become a guide to hiding evidence. This brief has no such steps.
- A reader may image a disk they do not own. The chapter forbids that.
- Deleted-file language can over-promise recovery. The verb is “may”.
- SP 800-86 is from 2006. Use it for the process and the custody idea, and do not treat its tool names as current.
- `#itp-magic`, `#itp-phone` and `#itp-site` already investigate. This chapter has to stay on the image, the copy and the limit of the report.

### Easy to oversimplify

- “The hash proves who did it.” False.
- “The name is gone, so the file is gone.” False.
- “A signature is the file.” False.
- “Two timestamps can always be sorted.” False when a clock is unknown.
- “The file is on the disk, so the user sent it.” False.

---

## 9. Handoff to the coding agent

Do not choose file names, lab IDs or widget structure until Gotti has answered the questions below. Do not add acquisition of a live disk, and do not add anti-forensic steps.

### Questions only Gotti can answer

1. Where does the chapter sit? Proposed: after `#itp-intro`.
2. What are the chapter ID and title? The research file is `forensics.md`.
3. Are the prerequisites `#files`, `#formats` and `#itp-intro`?
4. Is the project 75 minutes?
5. Is Sleuth Kit optional, with the supplied listing enough?

### Deliverables, after those answers

1. **Chapter shell** and the opening note.
2. **Custody section.** Link `#itp-intro` and `#itp-site`. Do not write a second definition.
3. **Hash and copy, Lab 1, Lab 2, Python A.**
4. **Listing section and Lab 3.** Finish: a missing name is not proof the bytes are gone.
5. **Carving limit and Lab 4.** Link `#formats` and `#itp-magic`.
6. **Time section, Lab 5, Python B.** Finish: an unknown clock blocks the order.
7. **Report section and Lab 6.** Finish: the stronger claim fails.
8. **Thinking exercises and checkpoint** as section 6.
9. **Project** with a fixture image, a listing export and an offline route.
10. **Time recount** to 160–180.
11. **Links** to `#itp-intro`, `#files`, `#formats`, `#crypto-hashing`, `#itp-magic`, `#itp-site`.

### Dependencies

- Gotti’s answers before the chapter ID is written into the book.
- 3 before the project hash step.
- 4 and 5 before the project inspection.
- 7 before the report.
- 10 last.

---

*End of brief. Digital forensics only.*
