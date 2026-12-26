# Build plan: Memory and Disk Forensics

This plan is for chapter `forensics`. Gotti approved it on 26 December 2026, with the changes in the approval section. The chapter may now be built. The approval overrides the brief where the two differ.

Brief: `docs/expand/research/forensics.md`. Checks: `docs/expand/research/forensics-checks.py`. The brief is unverified in places. Every claim the chapter prints is rechecked against the cited source or a real run on the day of writing. Disk commands marked **TESTED** were run on research images, not on the book image. The book image and the Sleuth Kit output come from the capture workflow. Do not invent `mmls`, `fsstat`, `fls`, `icat`, `mactime` or plugin output. Do not paste the research image’s output into the chapter as if it were the book image. Do not publish a memory image.

## Identity

| Item | Value |
| --- | --- |
| ID | `forensics` |
| Title | Memory and Disk Forensics |
| Part | Defensive Security (`sec`) |
| Place | After `#sec-detect`, before `#defend` |
| Proposed file number | `1225`, between `1220` and `1230`. The lead chooses the number when placing the chapter. |
| Level | intermediate |
| Planned time | 170 minutes. Recount after the text exists. Stay inside 160–180. |
| Project time | 90 minutes, stated on the project |

`needs`: `#files`, `#formats`, `#crypto-hashing`. Decided.

The lead updates the Next link of `#sec-detect`, which now names `#defend`, so that it names `#forensics`. The chapter’s own Next link names `#defend`.

## What the reader can do

- Hash a disk image and work on a copy, without repeating the SHA-256 lesson.
- Read `mmls` and say which sectors belong to no partition, then run `fsstat` at the partition offset.
- Follow a name to an inode or an MFT record, and from that record to the bytes.
- List names with `fls`, list deleted names with `fls -d`, and copy bytes with `icat` by inode.
- Say that a deleted name is not the file, and that reused clusters mean the old bytes are not intact.
- Read a timeline in one named zone, with full dates. Say that FAT stores local time and NTFS stores UTC.
- Say where a deletion time comes from on FAT, ext4 and NTFS. FAT has no deletion time. On NTFS the source is a change-journal record, or a stated window if the journal no longer holds the delete. The MFT times are not a deletion clock.
- Read a captured process list and a captured process tree, and find a parent by PPID.
- Say why TRIM, FileVault and APFS often prevent the same recovery on a modern Mac.

The taught path can use captured tool output. The real commands are still taught. A full memory image is not shipped.

## Sections

| Section ID | Heading | Labs |
| --- | --- | --- |
| `opening` | What the disk still holds | |
| `hash` | Hash and working copy | |
| `partitions` | Partitions, mmls and fsstat | `lab-foren-mmls`, `lab-foren-fsstat` |
| `inode` | Inodes and the MFT | `lab-foren-inode` |
| `space` | Allocated and unallocated space | `lab-foren-icat` |
| `time` | Timestamps and mactime | `lab-foren-mactime` |
| `memory` | Memory analysis | `lab-foren-memory` |
| `deleted` | What a deleted name proves | `lab-foren-reuse` |
| `case` | The timeline investigation | `lab-foren-case` |
| `mistakes` | Common mistakes | |
| `practice` | Practice | |
| `real` | See it for real | |
| `terms` | Key terms and what comes next | |

Eight labs, matching the brief. Each lab works offline in the page, from captured output of the book image or the Linux memory capture. Keyboard, one column near 390 px, light and dark, state not by colour alone, step buttons when motion is reduced. Each lab shows its simplified-model note once. Labs 1 to 5 stay unbuilt until the book image’s own capture exists. Lab 6 stays unbuilt until the Linux Volatility text is captured. No lab ships on placeholder data.

The IDs in this table are proposed. They stay as written only after Gotti approves this plan.

## Practice

| ID | Kind |
| --- | --- |
| `foren-ex-intact` | Python: `intact_deleted` |
| `foren-ex-zone` | Python: `before_deadline` |
| `foren-ex-free` | Thinking: unallocated sectors and free clusters are not the same free space |
| `foren-ex-reuse` | Thinking: a deleted name whose clusters were reused |
| `foren-ex-fat` | Thinking: FAT access time is a date |
| `foren-ex-vol` | Thinking: the Volatility macOS warning |
| `foren-ex-copy` | Thinking: what this chapter adds after P01 |
| `foren-check` | Checkpoint, the eight questions in the brief |
| `foren-project` | Project: What happened on this disk before the files were deleted? |

Each exercise has a starter that fails, a solution that passes, and a hint that does not write the answer. The task does not write the answer either.

Allocated versus unallocated space is taught in its own section, practised in Labs 4 and 7, and tested once in `foren-ex-intact`. It is not a checkpoint question. `before_deadline` keeps full dates. It does not wrap times into one day. A missing zone raises `ValueError`.

## Image, captures and real output

The project ships:

- a small NTFS disk image made with a real formatter, so the reader can run the tools. If the image is too large to ship, ship the captured tool output instead, and say so;
- the case note: the time zone, the hash of the image, and where the deletion time comes from;
- captured `mmls`, `fsstat`, `fls`, `fls -d`, `icat`, `fls -m` and `mactime` output for that image;
- captured Volatility output from the Linux VM, `linux.pslist` and `linux.pstree`. Windows plugins are marked `NOT RUN` unless a Windows capture exists;
- a statement that the memory image itself is not included.

On a GitHub-hosted Windows runner, make a small partitioned virtual disk, format it NTFS, and turn on the change journal. Create, edit, delete and overwrite files, then export the image. Run The Sleuth Kit on that image and store the real output. The main recovery case is NTFS, not FAT. The capture workflow lives on its own branch and is never merged into `expand/v3` or `main`. Publish the image only if it is small enough to ship. Otherwise publish the captured tool output and say so.

QEMU runs without hardware virtualisation. Boot a small Linux VM, dump its memory, and run `linux.pslist` and `linux.pstree` with symbols for that exact kernel. Publish only that plugin text. Do not publish the memory image. If Windows memory cannot be captured, Lab 6 uses the Linux output and the Windows plugins are marked `NOT RUN`. Do not invent a Windows process list. Do not teach `windows.hashdump`, and do not print password hashes.

The reader downloads each shipped file by the method in `src/ws-7-pktlab.js`, including the copy fallback. A browser test checks that the downloaded bytes match the recorded hash.

The case note does not describe MFT times as a deletion clock. If the change journal does not hold the delete, the note states the deletion window. Do not claim the research NTFS image showed a journal deletion time.

See it for real runs The Sleuth Kit on the book’s disk image, or reads the captured output. The offline report says the tools were not run if that route was used.

A normal kernel `rm` on ext4 clears what `icat` needs. `debugfs` removal does not. Do not use the ext4 `rm` as the recovery case.

## Sources to recheck

- The Sleuth Kit pages for `mmls`, `fsstat`, `fls`, `icat` and `mactime`. Recheck the Homebrew version on the day of writing.
- The Microsoft FAT specification: no deletion-time field, and access time is a date.
- The NTFS change-journal pages named in the brief. Do not claim a journal the book image does not have.
- Apple’s APFS FAQ for TRIM, and the FileVault page. Do not say every deleted Mac file is gone.
- Volatility 3 release notes and the Windows and Linux tutorials. Follow the later macOS notice. Do not claim ARM Windows or ARM Linux images work unless that is rechecked.

## What this chapter does not do

- No second hashing lesson, and no second working-copy lesson. Link P01, `#itp-intro` and `#crypto-hashing`.
- No full memory image in the reader’s download.
- No `hashdump`.
- No claim that a deleted name means the file was recovered.
- No invented tool output, hashes or deletion times.
- No lab ships on placeholder data. If a capture fails, report what failed and carry on with the rest.
- No answer before or inside a lab. Captured output stays hidden until the reader answers. No author notes in the text.
- Do not publish a memory image.
- Carving is not the main method. The stretch task may link `#formats`.

## Links

`#sec-detect`, `#itp-intro`, `#itp-magic`, `#crypto-hashing`, `#files`, `#formats`.

## Files the build would touch

The chapter builder writes `chapters/ch_sec_20b_forensics.py`, the lab widget in `src/ws-forensics.js`, `src/forensics.add.css` if the widget needs its own rules, `test/forensics.py`, and the project files under `data/forensics/`. The lead places the chapter in `data/placements.json`, updates the Next link of `#sec-detect`, adds `forensics` to the CI browser matrix, rebuilds `dist/`, and updates the generated tables.

## Who builds each piece, and the test

The chapter builder writes the chapter, the lab widget, the page test and the project files. The lead places the chapter, rebuilds `dist/`, and updates the generated tables. An independent reviewer compares the finished chapter with this plan and the brief. The builder does not approve the chapter.

| Piece | Built by | Proved by |
| --- | --- | --- |
| `lab-foren-mmls` | Chapter builder, in `src/ws-forensics.js` | `test/forensics.py`: the file system starts at the partition’s start sector; choosing the unallocated range as the file system fails. The rows are the book image’s captured `mmls` output |
| `lab-foren-fsstat` | Chapter builder | `test/forensics.py`: the cluster size comes from the CONTENT section and the root inode from the METADATA section; 512 is rejected as the cluster size |
| `lab-foren-inode` | Chapter builder | `test/forensics.py`: the name, the inode and the bytes are three steps; two names with the same inode are one file. The mapping is the book image’s capture |
| `lab-foren-icat` | Chapter builder | `test/forensics.py`: `icat` needs the inode, not the name; the deleted file whose clusters were not reused returns its text; the reused file does not |
| `lab-foren-mactime` | Chapter builder | `test/forensics.py`: the timeline uses the book image’s captured `mactime` output for at least two zones; ordering events from two zones without setting the case zone fails |
| `lab-foren-memory` | Chapter builder | `test/forensics.py`: the parent is the PPID in the captured Linux text, not the previous row; a missing parent is marked as having no listed parent. If Windows memory was not captured, the lab and the chapter mark the Windows plugins `NOT RUN` |
| `lab-foren-reuse` | Chapter builder | `test/forensics.py`: every cluster still free means the old bytes are recoverable; any reused cluster means they are not; the deleted name can show in both cases |
| `lab-foren-case` | Chapter builder | `test/forensics.py`: the answer is the last modify before the deletion, not the later new file; an unset zone is refused; the deletion time is the journal record or the window in the case note |
| `foren-ex-intact` | Chapter builder | `python3.12 test/blocks.py forensics`: starter fails, solution passes |
| `foren-ex-zone` | Chapter builder | The same `blocks.py` run, including the brief’s `late` example and a missing zone |
| `foren-ex-free` | Chapter builder | Independent reviewer, against the Sleuth Kit pages cited in the brief. `blocks.py` does not check thinking exercises |
| `foren-ex-reuse` | Chapter builder | The same reviewer check |
| `foren-ex-fat` | Chapter builder | The same reviewer check |
| `foren-ex-vol` | Chapter builder | The same reviewer check |
| `foren-ex-copy` | Chapter builder | The same reviewer check |
| `foren-check` | Chapter builder | Independent reviewer, all eight answers against the sources cited in the brief |
| `foren-project` | Chapter builder | Independent reviewer, against the book image, the case note and the rubric. The project files are checked below |
| NTFS disk image | Capture workflow, on a Windows runner | The disk is partitioned, formatted NTFS, and the change journal is on. Files are created, edited, deleted and overwritten. `shasum -a 256` matches the case note |
| Case note | Chapter builder | The note names the zone, the image hash, and the source of the deletion time. It does not call MFT times a deletion clock |
| Captured Sleuth Kit output | Capture workflow | Each stored listing is the real run on the book image |
| Captured Volatility output | Capture workflow | The stored text is `linux.pslist` and `linux.pstree` for the captured kernel. Lab 6 reads only that text. Windows plugins are `NOT RUN` unless a Windows capture exists |
| Memory-image statement | Chapter builder | The project says the memory image is not included, and the published files contain no memory image |
| Download of each project file | Chapter builder, reusing the download method in `src/ws-7-pktlab.js`, including the copy fallback | A browser test downloads the file and checks that the bytes match the recorded SHA-256 |
| Optional FAT image | Chapter builder | If shipped, `istat` of a deleted entry shows no deletion time |

`python3.12 docs/expand/research/forensics-checks.py` proves the brief’s exercise rules and the deletion-time statements in the brief. It does not test a finished lab, and it does not read the book image. After the lead rebuilds, `test/forensics.py` proves the eight labs in the page and the project-file downloads. `test/blocks.py forensics` proves only the Python exercises. An independent reviewer checks every thinking exercise, the checkpoint and the project against the source, and records the result. The builder does not approve that check. Every browser suite is run locally before a push.

## Approval, 26 December 2026

Gotti approved this plan with these changes. The IDs stay as written.

1. The NTFS image is made on a Windows runner: partitioned, journal on, files created, edited, deleted and overwritten. The Sleuth Kit then runs on that image.
2. Memory capture uses QEMU without hardware virtualisation, a Linux VM, and symbols for that exact kernel. Only `linux.pslist` and `linux.pstree` text is published. If Windows memory cannot be captured, Lab 6 uses the Linux output and the Windows plugins are marked `NOT RUN`.
3. The capture workflow lives on its own branch and is never merged into `expand/v3` or `main`. No memory image is published.
4. The reader downloads each project file by the method in `src/ws-7-pktlab.js`, including the copy fallback. The downloaded bytes must match the recorded hash.
5. `test/blocks.py` proves the Python exercises only. The independent reviewer checks the thinking exercises, the checkpoint and the project.
6. Gate 2 lessons apply: no answer before or inside a lab, captured output hidden until the reader answers, no author notes, and every browser test run locally before pushing.
7. No lab ships on placeholder data.
