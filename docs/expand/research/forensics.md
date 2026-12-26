# Research brief: Memory and Disk Forensics

This file is a research brief for a later coding agent. It is not the finished chapter. The prose uses British spelling. Disk commands marked **TESTED** were run on the research machine. The main recovery check used a public NTFS undelete image. FAT and ext4 images were also checked. None of those images is the book’s image. Volatility was not run. No memory image was opened. Plugin output was not captured.

Access date for sources fetched for this brief: **25 December 2026** (America/New_York).

Decided by Gotti: chapter ID `forensics`; title **Memory and Disk Forensics**; the chapter sits after `#sec-detect`; needs `#files`, `#formats` and `#crypto-hashing`; the project is 90 minutes.

The reader’s machine is a Mac. Real tools are taught. The project has a full offline route. A full memory image is not shipped.

---

## 1. Goals, prerequisites and position in the book

### Position

After `#sec-detect`. That chapter ends by saying that a machine under investigation is disconnected and left running, because memory is evidence. This chapter asks what the disk and a memory capture can still show. It links `#sec-detect` for clocks and for that sentence. It does not repeat the SIEM lesson.

`#itp-intro` and P01 (`#itp-magic`) already teach hashing a received file, working on a copy, and chain of custody. This chapter links those sections and keeps the hashing and working-copy part short.

`#crypto-hashing` is the home of what a hash promises. One link.

`#files` is `data/base/files.json`, “Files, Folders & Permissions”. It teaches paths, `ls -l`, owners, groups, the nine permission bits, and that `Permission denied` can come from an ACL. It does not teach inodes, the MFT, or deletion times. `data/base/` was checked for the other needs. It does not hold `formats` or `crypto-hashing`. Those were read from `chapters/ch_found_formats.py` and `chapters/ch_sec_03_hashing.py`.

`#formats` is the home of signatures and of carving as a way to find a file by its bytes. This chapter links carving and does not reteach it.

### After this chapter the reader can

- Hash an image and work on a copy, by following P01 rather than by a second long lesson.
- Read a partition table with `mmls`, including sectors that belong to no partition.
- Read a file system with `fsstat`.
- Say what an inode holds, and what an MFT entry holds.
- Separate allocated space from unallocated space, at the partition layer and at the file-system layer.
- List files, including deleted names, with `fls`, and copy a file out by inode with `icat`.
- Read file timestamps, including the limits of FAT and NTFS times, and build a timeline with `mactime`.
- Read Volatility output for processes on a Windows or Linux capture, from text captured from the book’s test VM.
- Say what a deleted name does and does not prove.

### Before this chapter

`#files`, `#formats`, `#crypto-hashing`. Decided.

### Time and level

Intermediate. Planned chapter time: 170 minutes, by the formula in section 3. The project is 90 minutes and is outside that total.

### What this chapter is not

It is not legal advice. NIST SP 800-86, August 2006, says the guide is not a step-by-step investigation manual and is not legal advice. https://csrc.nist.gov/pubs/sp/800/86/final, accessed 25 December 2026. The chapter says the same. It does not image a disk the reader does not own. It does not teach wiping, hiding files, or altering timestamps. `SetFileTime` can change times without changing content; the chapter names that limit and does not teach the call as a procedure. The evidence is a book image and captured tool output.

---

## 2. What the book already covers, and what is new

### Already covered

Read for this revision:

- `#itp-intro`, `chapters/ch_itp_00_intro.py`. Hash the received files. Chain of custody is the record of who had the evidence, when, and what they did with it. The checkpoint answer is to record the SHA-256 and work on a copy.
- P01, `#itp-magic`, `chapters/ch_itp_01_magic.py`. Work on copies. Signatures. A `.DS_Store` can list a name that is no longer in the folder; the report says Finder once showed that name, not who deleted it or why. Carving is in that project’s terms.
- `#crypto-hashing`, `chapters/ch_sec_03_hashing.py`. A hash is a fingerprint. A hash proves integrity, not origin. The `shasum -a 256` example is already there.
- `#formats`, `chapters/ch_found_formats.py`. A carver reports signatures anywhere in a buffer. `file` reports the first match.
- `#sec-detect`, `chapters/ch_sec_20_detect.py`. Set the clocks. If two machines disagree, cause and effect swap. Disconnect the machine and leave it running, because memory is evidence.
- `#files`, `data/base/files.json`. Paths, permissions and ACLs. Not inodes or deletion.

### What is new

Partitions; inodes and the MFT; allocated and unallocated space; file timestamps as forensic evidence; The Sleuth Kit tools `mmls`, `fsstat`, `fls`, `icat` and `mactime`; memory analysis with Volatility on Windows and Linux captures. Hashing and the working copy stay short, because P01 already covers them.

---

## 3. Section outline with the time budget

### Formula

Minutes = words / 200 + lines of code / 6 + 0.5 for each runnable example + 12 for a Python or JavaScript exercise + 5 for a terminal or thinking exercise + 1 for a checkpoint question + 5 for a lab. Command cards, pictures and the project count as 0.

### Mix

| Item | Count | Minutes |
| --- | ---: | ---: |
| Prose | 13,400 words | 13,400 / 200 = **67** |
| Code | 30 lines | 30 / 6 = **5** |
| Runnable examples | 2 | 2 × 0.5 = **1** |
| Labs | 8 | 8 × 5 = **40** |
| Python exercises | 2 | 2 × 12 = **24** |
| Terminal or thinking | 5 | 5 × 5 = **25** |
| Checkpoint questions | 8 | 8 × 1 = **8** |
| **Total** | | **170** |

**67 + 5 + 1 + 40 + 24 + 25 + 8 = 170 minutes.**

### Section budgets (must sum to 170)

| Section | Words | Code lines | Runnables | Labs | Py | Term | Q | Minutes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening situation and picture | 600 | 0 | 0 | 0 | 0 | 0 | 0 | 3.000 |
| Hash and working copy, kept short | 500 | 0 | 0 | 0 | 0 | 0 | 0 | 2.500 |
| Partitions, mmls and fsstat | 1,200 | 6 | 1 | 2 | 0 | 0 | 0 | 17.500 |
| Inodes and the MFT | 1,500 | 0 | 0 | 1 | 0 | 0 | 0 | 12.500 |
| Allocated and unallocated space | 1,700 | 8 | 1 | 1 | 0 | 0 | 0 | 15.333 |
| Timestamps and mactime | 1,400 | 8 | 0 | 1 | 0 | 0 | 0 | 13.333 |
| Memory analysis | 1,600 | 8 | 0 | 1 | 0 | 0 | 0 | 14.333 |
| What a deleted name proves | 1,800 | 0 | 0 | 1 | 0 | 0 | 0 | 14.000 |
| The timeline investigation | 1,200 | 0 | 0 | 1 | 0 | 0 | 0 | 11.000 |
| Common mistakes, In short, See it for real, terms | 500 | 0 | 0 | 0 | 0 | 0 | 0 | 2.500 |
| Practice | 1,400 | 0 | 0 | 0 | 2 | 5 | 8 | 64.000 |
| **Sum** | **13,400** | **30** | **2** | **8** | **2** | **5** | **8** | **170** |

Word check: 600+500+1200+1500+1700+1400+1600+1800+1200+500+1400 = 13,400. Line check: 6+8+8+8 = 30.

Allocated versus unallocated space is taught in its own section, practised in Lab 4 and Lab 7, and tested once in Python exercise A. It is not a checkpoint question.

### Chapter shape

The shape in `docs/restructure/STYLE.md`. See it for real runs The Sleuth Kit on the book’s disk image, or reads the captured output. The project works offline. Memory work uses captured plugin text. The full memory image stays off the reader’s download.

---

## 4. Research notes per section, with sources

### Hash and working copy

Short. Link `#itp-intro`, P01 and `#crypto-hashing`. The new point is only that the object being hashed is now a disk image, and later a memory capture. One hash of the image. Work on a copy. Do not repeat the SHA-256 lesson.

### Partitions and file-system details

`mmls` displays the partition layout. It shows sectors that are not allocated to a volume, so those sectors can be searched. `-o` is the offset where the volume starts. If `-b` is not given, the sector size comes from the image or 512 bytes is assumed. https://www.sleuthkit.org/sleuthkit/man/mmls.html, accessed 25 December 2026.

`fsstat` displays file-system details. At a minimum it gives the range of inode numbers and of blocks or clusters. `-o` is the sector where the file system starts. https://www.sleuthkit.org/sleuthkit/man/fsstat.html, accessed 25 December 2026.

Homebrew formula `sleuthkit`, fetched 25 December 2026: stable 4.15.0. Bottles listed for Apple silicon (golden gate, tahoe, sequoia, sonoma) and for Intel sonoma, and for Linux. Licence line: IPL-1.0 AND CPL-1.0 AND GPL-2.0-or-later. Binaries include `mmls`, `fsstat`, `fls`, `icat` and `mactime`. https://formulae.brew.sh/formula/sleuthkit. **LIKELY TO CHANGE.**

**TESTED** on the research machine, 25 December 2026: Homebrew installed Sleuth Kit 4.15.0 on arm64. `mmls -V` was not separately recorded; the formula version is 4.15.0. The partition listing below is from an earlier FAT16 research image. It is not a book fixture. The later FAT deletion check used a separate image made with `hdiutil`. The main recovery check is the NTFS image described below.

`mmls` output from that run:

```
DOS Partition Table
Offset Sector: 0
Units are in 512-byte sectors

      Slot      Start        End          Length       Description
000:  Meta      0000000000   0000000000   0000000001   Primary Table (#0)
001:  -------   0000000000   0000002047   0000002048   Unallocated
002:  000:000   0000002048   0000034815   0000032768   Win95 FAT16 (0x0e)
```

`fsstat -o 2048` reported FAT16, cluster size 2048, and the layout of the reserved area, the two FATs and the data area. The coding agent replaces this research image with the book’s image and captures that image’s own output. Do not paste this research output into the chapter as if it were the book image.

`hdiutil create` failed on this machine with “Operation not permitted”. `newfs_msdos` failed on a plain file. The research image was written by a script. Its create timestamps came back as zero. The book image must be made with a real formatter, so that the timestamps are real.

### Inodes and the MFT

POSIX.1-2024, `sys/stat.h`: a file’s identity is the device and the file serial number, `st_ino`. The inode also holds mode, link count, owner, size, and the access, modification and status-change times. An inode number can be reused after the last link is removed. https://pubs.opengroup.org/onlinepubs/9799919799/basedefs/sys_stat.h.html, accessed 25 December 2026. `#files` owns ordinary permissions. This chapter uses the inode as the place the file system keeps the file’s record.

NTFS has a master file table. There is at least one MFT entry for every file, including the MFT itself. Size, times, permissions and data are stored in the entry or in space the entry describes. When a file is deleted, its MFT entry is marked free and may be reused. https://learn.microsoft.com/en-us/windows/win32/fileio/master-file-table, accessed 25 December 2026.

`fls` says that if no inode is given, the root inode is used: 5 on NTFS, 2 on Ext3. https://www.sleuthkit.org/sleuthkit/man/fls.html, accessed 25 December 2026.

The main recovery case is NTFS. The book image is an NTFS volume. This Mac could not format NTFS: `hdiutil create -fs NTFS` failed with “Invalid argument”, and the Homebrew `ntfs-3g` formula requires Linux. The research check used the public Digital Forensics Tool Testing image “NTFS Undelete Image #1”, `7-ntfs-undel.dd`, MD5 `e7dbb96759d9cd62b729463ebfe61dab`, which matched the hash published with the image. The image is a research check. It is not the book fixture, and the chapter does not ship it unless the author decides to.

**TESTED** on that NTFS image:

- `fsstat` reported NTFS, volume name `NTFS_DEL`, root directory 5.
- `fls -d` listed deleted names, including `sing1.dat` as MFT entry 31 and the resident file `res1.dat` as entry 37.
- `istat` of entry 31 printed `Not Allocated File`. It printed Created, File Modified, MFT Modified and Accessed. It did not print a deletion time.
- The `$DATA` attribute was still present, non-resident, size 780. `icat` of `31-128-3` returned 780 bytes. The MD5 was `59b20779f69ff9f0ac5fcd2c38835a79`, the hash published for `sing1.dat`.
- `icat` of resident `res1.dat` returned MD5 `9036637712b491904cd0bfbdbe648453`, the published hash. `icat` of fragmented `dir1/dir2/frag3.dat` returned the published MD5 `21121699487f3fbbdb9a4b3391b6d3e0`.
- `fls -r` did not show a `$UsnJrnl` name. This 2004 image does not demonstrate the change journal. The journal facts below come from the Microsoft pages, not from this image.

The Microsoft MFT page says a deleted file’s entry is marked free and may be reused. It does not say the data runs are cleared. On this image the runs were still there, and `icat` recovered the published bytes. The chapter says recovery worked here because the entry and the clusters had not been reused. It does not say `icat` always recovers a deleted NTFS file.

### Allocated and unallocated space

Two layers, and they are different.

- `mmls` can show sectors that belong to no partition. Those sectors are unallocated at the partition layer.
- Inside a file system, a cluster is allocated to a file or free. Deleting a file can leave the bytes in place after the directory entry is marked deleted, until the clusters are reused.

`fls` lists file and directory names, and can show recently deleted names. `-d` shows deleted entries only. `-o` is the file-system offset. Recovery of a deleted entry varies by system. https://www.sleuthkit.org/sleuthkit/man/fls.html.

`icat` copies a file to standard output by inode. `-r` uses recovery techniques if the file is deleted. `-o` is the file-system offset. https://www.sleuthkit.org/sleuthkit/man/icat.html, accessed 25 December 2026.

FAT is a secondary example, not the main recovery case. A later research run made a FAT image with `hdiutil`. **TESTED** on that FAT image:

- `fls -o 1 -d` listed the deleted name as `_ONE.TXT`, inode 5. Deletion had replaced the first character. The chapter may say that on this test image the deleted FAT name lost its first character. It must not claim every file system does that.
- `icat -o 1` of inode 5 printed `delete this note`, both with and without `-r`. The clusters had not been reused.
- `istat -o 1` of inode 5 printed `Not Allocated`, size 17, Written `2026-12-25 17:59:44 (PST)`, Accessed `2026-12-25 00:00:00 (PST)` and Created `2026-12-25 17:59:45 (PST)`. The research machine’s zone was Pacific. Those are 20:59 Eastern on 25 December 2026. `istat` printed no deletion time.

### Timestamps

`fls -l` prints modified, accessed, changed and created times, then size, uid and gid. `-z` sets the time zone of the original system. `-s` applies a clock skew. https://www.sleuthkit.org/sleuthkit/man/fls.html.

`fls -m` writes the body file that `mactime` reads. `mactime -b` builds the timeline. `-z` is the zone where the data was collected, and does not work with `-y`. `-y` prints ISO 8601 dates. https://www.sleuthkit.org/sleuthkit/man/mactime.html, accessed 25 December 2026.

Microsoft, File Times: a file time counts 100-nanosecond intervals since 1 January 1601 UTC. NTFS stores times in UTC. FAT stores times in the local time of the computer. FAT create-time resolution is 10 milliseconds, write time 2 seconds, and access time 1 day. NTFS can delay a last-access update by up to one hour. The only guarantee is that the time is correct when the handle that made the change is closed. `SetFileTime` can change times without changing content. https://learn.microsoft.com/en-us/windows/win32/sysinfo/file-times, accessed 25 December 2026.

**TESTED** on the research image, whose machine time zone was Pacific:

`fls -o 2048 -l` printed, for `BEFORE.TXT`, modified `2026-12-25 12:00:00 (PST)` and accessed `2026-12-25 00:00:00 (PST)`. Create and change printed as zero, because this hand-built image did not carry those times. `mactime -b body.txt -y -z UTC` printed access at `2026-12-25T08:00:00Z` and modify at `2026-12-25T20:00:00Z`. The chapter uses a properly formatted book image. The lesson from the test is narrower: FAT access time came back as a date, and the zone changed the printed hour.

`#sec-detect` already says to set the clocks. Link that sentence. A timeline without a known zone is not an order of events.

### Memory analysis

Restore memory analysis. The Volatility notice is about macOS. Windows and Linux images are still supported.

GitHub latest release fetched 25 December 2026: Volatility 3, tag `v2.28.2`, published 17 September 2026. The changelog says: “Add deprecation warning for macOS analysis support.” https://github.com/volatilityfoundation/volatility3/releases/latest

The stable macOS tutorial, titled Volatility 3 2.28.2, warns: as of the parity release, macOS analysis support is no longer actively maintained. Existing macOS plugins remain available but may not receive future updates. https://volatility3.readthedocs.io/en/stable/getting-started-mac-tutorial.html, accessed 25 December 2026.

The parity announcement, 16 May 2025, says Volatility 3 aims to support Windows XP through 11 and Server equivalents, 32- and 64-bit Intel, and Linux 2.6.18 onward. It also says ARM support for Linux and Windows was in development, with no timeframe. The same post says Volatility 3 does not support macOS, and gives acquisition as the reason. https://volatilityfoundation.org/announcing-the-official-parity-release-of-volatility-3/, accessed 25 December 2026. The later tutorial is the current notice: macOS plugins remain, and maintenance has stopped. The chapter follows that later notice, and it teaches Windows and Linux captures.

The Windows tutorial command shape is `python3 vol.py -f <path> windows.pslist`. `windows.pslist` lists processes. `windows.pstree` shows parent and child. https://volatility3.readthedocs.io/en/stable/getting-started-windows-tutorial.html, accessed 25 December 2026.

The Linux tutorial names `linux.pslist`, `linux.pstree` and `linux.bash`. Linux symbol tables are needed, and the tutorial points to pre-generated tables. https://volatility3.readthedocs.io/en/stable/getting-started-linux-tutorial.html, accessed 25 December 2026.

The Windows tutorial also demonstrates `windows.hashdump`. This chapter does not teach that plugin, and it does not print password hashes.

**UNTESTED.** Volatility was not installed. `kern.hv_support` on this machine is 0, so a test VM could not be started. No plugin output was captured. Do not invent process lists. The coding agent captures `windows.pslist`, `windows.pstree`, `linux.pslist` and `linux.pstree` from the book’s own test VM, ships that text, and does not ship the full memory image. The in-page model uses the captured text.

Install method for Volatility on a Mac was not checked. Mark install **UNTESTED** and the version **LIKELY TO CHANGE**.

### Where a deletion time comes from

A deletion time is not a universal file-system field. The chapter says which source supplied the time.

**FAT.** The Microsoft FAT directory entry lists the name, attributes, creation time, last access date, last write time and date, first cluster and size. It has no deletion-time field. Deletion sets the first byte of the name to `0xE5`. The other fields can remain. The later FAT research run’s `istat` of the deleted entry printed written, accessed and created times, and no deletion time. https://academy.cba.mit.edu/classes/networking_communications/SD/FAT.pdf, the Microsoft FAT specification dated 30 August 2005, accessed 25 December 2026. A FAT timeline cannot order “the deletion” from a deletion timestamp, because FAT does not store one.

**ext4.** The inode field `i_dtime` is “Deletion Time, in seconds since the epoch.” The kernel documentation says `dtime` is one of the timestamps in the inode, that `dtime` was not widened to 64 bits, and that neither `crtime` nor `dtime` is available through `stat()`, though `debugfs` reports them. https://www.kernel.org/doc/html/latest/filesystems/ext4/inodes.html, accessed 25 December 2026.

**TESTED** on an ext4 image made with `mkfs.ext4` 1.47.4. Two files were written and then removed with `debugfs`, not by a Linux kernel unlink. No Linux virtual machine was available. After `debugfs` removed `small.txt`, inode 13, and `large.txt`, inode 14:

- link count 0
- `dtime` `Fri Dec 25 17:59:27 2026` in the tool’s Pacific output, which is 20:59 Eastern
- size still 22 and 2200000
- extents still `(0):1204` and `(0-2148):1205-3353`
- `icat` returned `small deleted payload` and 2,200,000 bytes

So this `debugfs` deletion did not clear the block pointers `icat` needs.

**Kernel `rm`.** A real kernel delete was tested on ext4. The volume was made with `mkfs.ext4` defaults. The file was removed with `rm`, and the volume was then unmounted. `debugfs` showed `dtime` set, but size 0, block count 0 and no extents. A normal `rm` clears what `icat` needs, while `debugfs` removal does not. This research machine could not repeat that kernel delete: Virtualization.framework reported that virtualization is not available on this hardware. The inode number, the `dtime` clock text and an `icat` dump from that run were not recorded here, and the brief does not invent them. The main recovery case stays NTFS. The chapter must not use this ext4 `rm` as a recovery case.

**NTFS.** The MFT entry’s times are the file times. On the research NTFS image, `istat` of a deleted entry printed created, modified and accessed times, and no deletion time. The change journal is the NTFS record that can carry a deletion time. Microsoft says that when a file is deleted, the journal is updated with a description of the change and the name. A journal record has a UTC `TimeStamp`. The reason flag `USN_REASON_FILE_DELETE` is `0x00000200`. The journal records the fact and the reason of a change. It does not record enough information to reverse the change. Old records may be deleted to conserve space. Administrators can create, delete and re-create a journal, so a volume may have no journal. https://learn.microsoft.com/en-us/windows/win32/fileio/change-journals, https://learn.microsoft.com/en-us/windows/win32/fileio/change-journal-records and https://learn.microsoft.com/en-us/windows/win32/api/winioctl/ns-winioctl-usn_record_v2, accessed 25 December 2026. If the journal still holds the delete record, that timestamp is the deletion time. If it does not, the case note supplies the deletion window, and the chapter says the file system times on the MFT entry are not a deletion clock.

### A modern Mac: TRIM, FileVault and APFS

Deleted files on a modern Mac often cannot be recovered by reading leftover clusters.

- Apple’s APFS FAQ says APFS supports TRIM. “TRIM operations are issued asynchronously from when files are deleted or free space is reclaimed,” and only after the metadata changes are on stable storage. https://developer.apple.com/library/archive/documentation/FileManagement/Conceptual/APFS_Guide/FAQ/FAQ.html, accessed 25 December 2026. After TRIM, the drive may no longer return the old bytes.
- APFS is designed with encryption in mind. It uses copy-on-write metadata and snapshots. https://support.apple.com/guide/security/role-of-apple-file-system-seca6147599e/web, accessed 25 December 2026. A snapshot that still holds the file is a different source from the live volume. The chapter mentions that limit and does not teach snapshot recovery as the main method.
- FileVault uses AES-XTS. On a Mac with Apple silicon, and on a Mac with a T2 chip, the internal storage is encrypted. After FileVault is turned on, credentials are required at boot. Without valid credentials or the recovery key, the internal APFS volumes stay encrypted even if the storage device is moved to another computer. Data deleted before FileVault was turned on is not encrypted and may still be recoverable. https://support.apple.com/guide/security/volume-encryption-with-filevault-sec4c6dc1b6e/web, accessed 25 December 2026.
- Disk Utility says that with an SSD, secure erase options are not available. https://support.apple.com/guide/disk-utility/erase-and-reformat-a-storage-device-dskutl14079/mac, accessed 25 December 2026.

The book’s recovery labs use the NTFS image, where a deleted entry can still point at unread clusters. The Mac section says why the same expectation often fails on the reader’s own disk: the volume may be encrypted, and TRIM may already have discarded the blocks. The chapter does not say every deleted Mac file is gone. It says those two facts are why recovery often fails.

### What a deleted name proves

P01 already says a `.DS_Store` name that is no longer in the folder means Finder once showed that name. The same limit applies here. A deleted directory entry means the name was present and was marked deleted. It does not, by itself, say who deleted it, or that the bytes are gone, or that the bytes are intact. The reader checks the inode or MFT entry, then tries `icat`, then says whether the bytes came back.

### What is simplified

The research images are a public NTFS image, a FAT image and an ext4 image. None of them is the book image. A real disk can have several partitions, a different sector size, and a file system whose deleted entries vanish. Memory output depends on the capture and the symbols. The labs use captured output and a model. They say so.

---

## 5. Analogy, pictures and lab specifications

### Main analogy

The partition table is the map of the disk. The inode or the MFT entry is the library card. The clusters are the shelves. A deleted card can remain after the book has been taken, and a card can remain after the shelves have been reused. Say once that the card is not the book.

### Pictures

Original drawings: a disk with two partitions and a gap; an inode pointing at clusters; an MFT entry; a timeline; a process list beside a process tree. Do not copy Sleuth Kit or Volatility screenshots from the web. Captured tool text may be shown as text.

### Accessibility rules for every lab

Offline. Keyboard. One column at about 390 px. Light and dark, state not by colour alone. Reduced motion: step buttons. Say when the lab is a simplified model.

### Lab 1 — Read the partition map (investigation)

- **Teaches:** `mmls` shows partitions and the sectors that belong to none.
- **Reader controls:** step through the `mmls` rows; mark the partition that holds the file system; mark the unallocated range.
- **On screen:** the selected row, its start sector, and whether it is a partition, metadata or unallocated.
- **Rules:** the teaching table, taken from the research run’s shape and replaced by the book image’s captured `mmls` output, has an unallocated range before the first partition. The file system starts at the partition’s start sector. Choosing the unallocated range as the file system fails.
- **Failure to discover:** give `fsstat` offset 0 when the file system starts later.
- **Sketch:** partition rows and a Mark button.
- **Simplified:** one disk, one data partition. The captured text is the real tool output.

### Lab 2 — Read fsstat (investigation)

- **Teaches:** `fsstat` names the file system, the cluster size and the inode range.
- **Reader controls:** open the captured `fsstat` text; find the cluster size; find the root inode; check.
- **On screen:** the lines the reader marked, and a mismatch if the wrong number is chosen.
- **Rules:** the reader must take the cluster size from the CONTENT section and the root inode from the METADATA section. A sector size is not a cluster size.
- **Failure to discover:** use 512, the sector size, as the cluster size.
- **Sketch:** captured text and three answer fields.
- **Simplified:** one file system.

### Lab 3 — From name to inode to bytes (step-through)

- **Teaches:** the name points at an inode or an MFT record, and that record points at the content.
- **Reader controls:** choose a file name; step to the inode; step to the clusters; open the bytes.
- **On screen:** the name, the inode number, the cluster list, and the bytes.
- **Rules:** the teaching file `BEFORE.TXT` is inode 3 in the research image. The book lab uses the book image’s captured mapping. Opening the name without the inode is not enough when two names can share one inode. The lab includes one hard-link pair on the inode-based image, or says the FAT image has no hard links.
- **Failure to discover:** treat two names with the same inode as two different files, or look up the bytes by name after the name has been deleted.
- **Sketch:** three columns, Step.
- **Simplified:** a handful of files.

### Lab 4 — List and recover (investigation)

- **Teaches:** `fls` lists names, `fls -d` lists deleted names, and `icat` copies bytes by inode.
- **Reader controls:** switch between the full list and the deleted list; choose an inode; run the model of `icat`; compare the bytes with the expected text.
- **On screen:** the listing, the inode, and the recovered text or a message that the clusters were reused.
- **Rules:** the deleted file whose clusters were not reused returns its text. The deleted file whose clusters were reused does not. `icat` needs the inode, not the name.
- **Failure to discover:** pass the file name to `icat`, or conclude that a deleted name means the bytes are gone.
- **Sketch:** two listings, an inode field, recovered text.
- **Simplified:** the lab uses captured `fls` and `icat` output from the book image. Until that capture exists, the lab stays unbuilt.

### Lab 5 — Build the timeline (adjust)

- **Teaches:** `mactime` orders file activity, and the zone changes the printed time.
- **Reader controls:** choose the zone; step the timeline; mark the modify event and the access event.
- **On screen:** the timeline in the chosen zone.
- **Rules:** the lab uses the book image’s captured `mactime` output for at least two zones. A FAT time printed in the wrong zone is the wrong local hour. The reader must set the zone named in the case notes before ordering two events from different machines.
- **Failure to discover:** order events by the printed local times while the two sources use different zones.
- **Sketch:** zone choice, timeline, Step.
- **Simplified:** a short timeline. The research run’s FAT access time came back as a date; the book image’s captured output decides what the lab shows.

### Lab 6 — Read the memory capture (investigation)

- **Teaches:** a process list and a process tree answer different questions.
- **Reader controls:** open the captured `pslist` text and the captured `pstree` text; find a process by PID; find its parent.
- **On screen:** the matching row, and the parent row.
- **Rules:** the parent is the PPID in the captured text, not the nearest name above it. A process whose parent is missing from the list is marked as having no listed parent. The lab uses only text captured from the book’s VM.
- **Failure to discover:** take the previous row as the parent, or look for the parent by name when two processes share a name.
- **Sketch:** two captured listings and a PID field.
- **Simplified:** the model displays captured text. It is not Volatility. The full memory image is not shipped.

### Lab 7 — Deleted, or reused (adjust)

- **Teaches:** a deleted entry and recoverable bytes are different facts.
- **Reader controls:** mark each cluster as belonging to the deleted file or to a new file; ask whether `icat` can still return the old bytes.
- **On screen:** the cluster map, and recoverable or overwritten.
- **Rules:** if every cluster of the deleted file is still free, the old bytes are recoverable. If a new file has taken any of those clusters, the old file is not intact. The directory entry can still show the deleted name in both cases.
- **Failure to discover:** see the deleted name and report that the file was recovered, without checking the clusters.
- **Sketch:** cluster row, toggles, result.
- **Simplified:** eight clusters.

### Lab 8 — What happened before the deletion (investigation)

- **Teaches:** the project question, practised on a short case.
- **Reader controls:** order the timeline events; mark the last modify before the deletion; write which file that was.
- **On screen:** the ordered events, and whether the marked event is the last modify before the deleted name’s time.
- **Rules:** the teaching case is the NTFS case. It has a modify, then a delete, then a new file that reuses clusters. The deletion time comes from the change-journal record, or from the case note if the lab says the journal has no remaining delete record. The lab does not invent a FAT deletion time. The answer is the modify, not the later new file. Events carry full dates. If the zone is unset, the lab refuses to accept an order.
- **Failure to discover:** pick the newest event on the disk, or accept an order while the zone is unset.
- **Sketch:** event cards, a zone field, Check.
- **Simplified:** five events.

Eight labs. Kinds: investigation, step-through, adjust.

---

## 6. Exercises and checkpoint questions with answers

Hints move one step. Sleuth Kit commands in this section were run on the research NTFS, FAT and ext4 images, not on the book image. Volatility commands are **UNTESTED**. The checks read the exercise B example from this brief. See section 8.

### Python exercise A — Which deleted files are still intact

**Task.** `intact_deleted(entries, free_clusters)` receives a list of dicts with `name`, `deleted` and `clusters`, and a set of free cluster numbers. Return the sorted names of deleted entries whose clusters are all still free. A deleted entry with an empty cluster list is not intact. An entry that is not deleted is omitted. Raise `ValueError` if a cluster number appears in two entries.

**Starter.** Return every deleted name. That reports a file whose clusters were reused, so the check fails.

**Hint.** A deleted name is not enough. Every cluster of that file must still be free.

**Solution sketch.** First reject a repeated cluster. Then keep a deleted entry only if it has at least one cluster and every one of those clusters is in `free_clusters`. Sort the names.

**Why.** The directory can still show the name after another file has taken the clusters.

### Python exercise B — Order events in one zone

**Task.** `before_deadline(events, zone_hours, deadline)` receives events with `name` and `utc`, an integer hour offset, and a local `deadline`. Each time is a full timestamp, `YYYY-MM-DD HH:MM`. If `zone_hours` is `None`, raise `ValueError`. The local time is the UTC timestamp plus `zone_hours` hours, and the date moves when the addition crosses midnight. Return the sorted names whose local timestamp is strictly before the deadline. The offset may be negative. Do not wrap times into one day.

**Example.** Event `late` is `2026-12-25 23:00` UTC. At UTC+3 that is `2026-12-26 02:00`. A deadline of `2026-12-26 01:00` does not include `late`, because 02:00 is not before 01:00. A deadline of `2026-12-26 01:30` does not include it either. The starter ignores the zone and compares the UTC timestamp with the deadline. For deadline `2026-12-26 01:30`, the starter treats `2026-12-25 23:00` as before the deadline and wrongly includes `late`.

**Order.** Event `morning` is `2026-12-25 08:00` UTC. Event `night` is `2026-12-26 00:30` UTC. With full dates, `morning` is earlier. If both times are reduced to a clock time on one day, `00:30` sorts before `08:00`, and the order is lost.

**Hint.** Convert every event to a local timestamp, with its date, before you compare it with the deadline.

**Solution sketch.** If the zone is missing, raise. Parse each UTC timestamp, add the offset, and keep the name when the local timestamp is earlier than the deadline. Sort the names.

**Why.** A timeline is an order of events only after the clocks are in one zone and the dates are kept. `#sec-detect` already makes that point for logs.

### Thinking 1

**Task.** `mmls` shows unallocated sectors before the first partition. `fsstat` describes free clusters inside the file system. Are these the same free space?

**Answer.** No. One is outside every partition. The other is inside the file system and not currently given to a file.

**Why.** The two tools describe different layers.

### Thinking 2

**Task.** `fls` shows a deleted name. `icat` of that inode returns unrelated bytes. What happened?

**Answer.** The name is still marked deleted, and the clusters have been reused. The bytes are not the old file.

**Why.** Deletion marks the entry. It does not freeze the clusters.

### Thinking 3

**Task.** A FAT access time prints as midnight, and the modify time prints as noon. What does the Microsoft page say about FAT access time?

**Answer.** Its resolution is one day, so it is really an access date.

**Why.** A midnight access time is not evidence that the file was opened at midnight.

### Thinking 4

**Task.** The Volatility macOS tutorial shows a deprecation warning. Does that warning say Windows captures are unsupported?

**Answer.** No. The warning is about macOS analysis. The parity announcement says Volatility 3 supports Windows and Linux.

**Why.** The notice is narrower than “Volatility no longer works”.

### Thinking 5

**Task.** P01 already says to hash the files and work on a copy. What does this chapter add?

**Answer.** The object is a disk image, and the reader then reads partitions, inodes or MFT entries, deleted names, timestamps and a memory capture. The hash and the copy stay the first two steps, in short.

**Why.** P01 owns the working-copy rule. This chapter owns the disk and the memory capture.

### Checkpoint

1. **Which tool lists partitions?** `mmls`.
2. **Which tool describes the file system?** `fsstat`.
3. **What does `icat` need in order to copy a file out?** The inode number.
4. **Where does NTFS keep an entry for every file?** In the MFT.
5. **Does NTFS store file times in UTC?** Yes.
6. **Does FAT store file times in UTC?** No. It stores local time.
7. **Which Volatility plugin lists Windows processes?** `windows.pslist`.
8. **Is a full memory image shipped to the reader?** No. The captured plugin text is shipped.

The reused-cluster rule is not a checkpoint. Lab 7 and exercise A already test it.

---

## 7. The project

**Question.** What happened on this disk before the files were deleted?

**Level.** Intermediate.  
**Time.** 90 minutes. Decided. Not part of the chapter total.  
**Needs.** This chapter. The Sleuth Kit is the real tool. The offline route uses captured `mmls`, `fsstat`, `fls`, `icat` and `mactime` output, and the captured memory-plugin text. A small disk image may be shipped if the coding agent builds one. A full memory image is not shipped.

### Files to ship

- An NTFS disk image made with a real formatter, or the captured tool output if the image is too large. Prefer a small NTFS image the reader can run the tools on. The main recovery case is NTFS, not FAT.
- The case note: the time zone, the hash of the image, and where the deletion time comes from. On NTFS that source is a change-journal record with a UTC timestamp, if the journal still holds the delete. If the journal does not hold it, the case note states the deletion window. The MFT times are not described as a deletion clock. A FAT image, if one is also shipped, has no deletion time.
- Captured Volatility output from the book’s test VM, for the process list and the process tree.
- A statement that the memory image itself is not included.

### Loop

1. **Question.** Write the question above.
2. **Collect.** Hash the image with `shasum -a 256`. Work on a copy. **UNTESTED** on the book image.
3. **Inspect.** `mmls`, then `fsstat` at the partition offset, then `fls` and `fls -d`, then `icat` for the deleted inodes, then `fls -m` and `mactime`. Read the captured process list for anything that was running and is relevant to the case note.
4. **Explain.** Say what was modified before the deletion, where the deletion time came from, which deleted files are still intact, and what the evidence does not show. If the reader’s own Mac is mentioned, say why TRIM, FileVault and APFS often prevent the same recovery.
5. **Report.** The question, the hash, the timeline, the recovered text or the reason it was not recovered, and the limits.

### Expected evidence

The image hash, the partition offset, the deleted names, the `icat` result for each, the source of each deletion time, and a timeline of full dates in the case zone.

### Rubric

The report does not say a deleted name proves the file was recovered. It names the zone. It does not claim the memory image was examined if only the captured text was read.

### Stretch

Say whether any unallocated sectors outside the partition contain a file signature. Link `#formats` for carving. Do not make carving the main method.

### Offline route

Captured tool output, and the in-page model. The report says the tools were not run if that route was used. The commands are still taught.

### iTERMiNAL

`#HEX` may show image bytes. Do not claim a panel runs The Sleuth Kit or Volatility unless the fact sheet says so.

---

## 8. Risks, disputed points and anything you could not verify

### Checked on the research machine

| Item | What happened | Consequence |
| --- | --- | --- |
| Earlier check | The previous script passed while exercise B used a deadline the brief did not state. | The current script reads the example from the brief. |
| Lab rules, Python exercises and the time table | The check script reads the exercise B timestamps and the deletion-time statements from this brief, then tests those values. | The script fails if the brief’s example text and the tested values diverge. |
| NTFS recovery | The public image `7-ntfs-undel.dd` matched MD5 `e7dbb96759d9cd62b729463ebfe61dab`. `icat` recovered `sing1.dat`, `res1.dat` and `frag3.dat` with the published MD5 values. `istat` printed no deletion time. No `$UsnJrnl` name was listed. | NTFS is the main recovery case. This image is not the book fixture. |
| FAT deletion | A FAT image made with `hdiutil` listed a deleted name. `icat` returned `delete this note`. `istat` printed written, accessed and created times, and no deletion time. | FAT stores no deletion time. |
| ext4 deletion | `debugfs` removal left link count 0, set `dtime`, and left the size and the extents. `icat` recovered both files. | `debugfs` removal does not clear what `icat` needs. The kernel `rm` result is recorded in section 4. |
| Sleuth Kit | Homebrew Sleuth Kit ran `mmls`, `fsstat`, `fls`, `icat` and `istat` on the research images. | Those commands are TESTED on those images only. The book image still needs its own capture. |
| Image creation | `hdiutil create -fs NTFS` failed with “Invalid argument”. | The NTFS book image must be built on a machine that can format NTFS. |
| Virtualization | `kern.hv_support` is 0. | No test VM, so no Volatility capture. |

### Could not verify

| Item | What happened | Consequence |
| --- | --- | --- |
| Volatility | Not installed. No image opened. | Plugin commands stay UNTESTED. Do not invent plugin output. The coding agent captures it from the book’s VM. |
| NTFS change journal on a live volume | The research NTFS image listed no `$UsnJrnl` name. The journal facts come from the Microsoft pages. | Do not claim the research image showed a journal deletion time. |
| Kernel `rm` inode detail on this machine | A kernel `rm` on an `mkfs.ext4` default volume, after unmount, left `dtime` set, size 0, block count 0 and no extents. The inode number, the `dtime` clock text and an `icat` dump from that run were not recorded. This machine could not repeat the kernel delete, because virtualization is not available. | A normal `rm` clears what `icat` needs, while `debugfs` removal does not. Do not invent the missing inode values. Do not use the ext4 `rm` as the recovery case. NTFS stays the recovery case. |
| Volatility install on macOS | Not checked. | Do not print an install command until the method is checked. |
| ARM support in current Volatility | The May 2025 post said ARM support was in development. Not rechecked beyond that post and the 2.28.2 release note. | Do not claim ARM Windows or ARM Linux images work. |
| `#files` source | Read from `data/base/files.json`. | Cite that file. |
| Book image bytes | Not built. | Do not invent the book image’s hashes or listings. |

### Risks

- The hashing section can grow back into a second P01. The handoff keeps it short.
- A deleted-file lesson can promise recovery. The chapter says recovery depends on the clusters.
- The macOS Volatility notice can be misread as the end of Windows and Linux support. The brief quotes the narrower notice.
- Shipping a memory image would be large and may contain secrets from the test VM. Ship captured plugin text only, and review that text before shipping.
- `windows.hashdump` appears in the official tutorial. The chapter does not teach it.

### Easy to oversimplify

- “Unallocated means one thing.” Partition gaps and free clusters are different.
- “A deleted name means the file is gone.” False.
- “A deleted name means the file can be recovered.” False if the clusters were reused.
- “FAT times are UTC.” False.
- “Every file system stores a deletion time.” False. FAT does not.
- “23:00 UTC at UTC+3 is before 01:00.” False. It is 02:00 on the next date.
- “The Volatility warning ends Windows support.” False.
- “The previous process in the list is the parent.” False.

---

## 9. Handoff to the coding agent

Do not choose file names, lab IDs or widget structure. Chapter ID `forensics`, title, position, prerequisites and project time are decided.

### Decisions already made

1. Title: Memory and Disk Forensics.
2. Position: after `#sec-detect`.
3. Needs: `#files`, `#formats`, `#crypto-hashing`.
4. Project: 90 minutes. Question: “What happened on this disk before the files were deleted?”
5. Memory analysis stays. Windows and Linux captures are in scope. Do not ship a full memory image.
6. Hashing and the working copy stay short, because P01 already covers them.
7. Real tools are taught. The project has a full offline route.

### Still open

None of the identity decisions. The coding agent still recounts the finished chapter.

### Deliverables

1. **Chapter shell** in the book’s shape.
2. **Short hash and copy section.** Link P01, `#itp-intro` and `#crypto-hashing`.
3. **Partition section, Labs 1 and 2.** Finish: captured `mmls` and `fsstat` from the book image.
4. **Inode and MFT section and Lab 3.**
5. **Allocated and unallocated section and Lab 4.** Finish: `fls`, `fls -d` and `icat`.
6. **Timestamp section and Lab 5.** Finish: FAT local time, NTFS UTC, and `mactime`.
7. **Memory section and Lab 6.** Finish: captured Windows and Linux plugin text. No full memory image. No `hashdump`.
8. **Deleted-name section, Labs 7 and 8.** Finish: where a deletion time comes from on FAT, ext4 and NTFS, and why TRIM, FileVault and APFS often prevent recovery on a modern Mac. Lab 8 uses the NTFS case.
9. **Python A and B, five thinking exercises, eight checkpoint questions.**
10. **Project**, 90 minutes, offline route. The main image is NTFS. The report names the source of the deletion time.
11. **Time recount** to 160–180. The plan is 170.
12. **Links** to `#sec-detect`, `#itp-intro`, `#itp-magic`, `#crypto-hashing`, `#files`, `#formats`.

### Dependencies

- Build the book disk image with a real formatter before 3, 4, 5 and 6.
- Capture Volatility output from the test VM before 7. If the VM cannot run, stop and report that. Do not invent the output.
- 10 after 6, 7 and 8.
- 11 last.

---

*End of brief. Memory and Disk Forensics only.*
