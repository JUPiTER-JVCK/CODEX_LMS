from more import *

blocks = [
    P('[Detection: Notice in Time](#sec-detect) ended with a machine that is disconnected and left running, because memory is evidence. A disk image and a memory capture can still show names, times and processes after that alarm. NIST SP 800-86, August 2006, says of its own guide that it is not a step-by-step investigation manual. The work here uses a book image and captured tool output. It does not image a disk you do not own. It does not teach wiping, hiding files, or altering timestamps. `SetFileTime` can change times without changing content.'),
    P('[Field Projects: How They Work](#itp-intro) and [P01: What Is Really on This USB Stick?](#itp-magic) already teach hashing a received file, working on a copy, and chain of custody. [Hashing and MACs](#crypto-hashing) is the home of what a hash promises. [Files, Folders & Permissions](#files) taught paths and permission bits. [File Formats](#formats) is the home of signatures and of carving. The new object is a disk image, and later a memory capture.'),
    CALLOUT('note', 'Limits',
            'No second hashing lesson. The memory image is not included. Windows Volatility plugins are NOT RUN. No password-hash plugin, and no printed password hashes. A deleted name is not proof that the file was recovered. Tool output is quoted from the shipped captures.'),

    H2('What the disk still holds', 'opening'),
    P('A disk is not one pile of files. At the outside is a partition map: which sectors belong to a volume, and which sectors belong to none. Inside a volume is a file system. Unix calls a folder a directory; the prose here uses folder, and keeps directory where a tool, a standard name, or a command does. The file system keeps a record for each file. On Unix that record is an inode. On NTFS it is an MFT entry, a row in the master file table. The record points at the bytes, or holds small bytes itself. A name in a folder is a pointer to that record. The name is not the file.'),
    ASCII('''
      disk
        partition map: allocated volumes, and sectors that belong to none
        volume
          file system
            folder names  ->  inode or MFT entry  ->  clusters, or resident bytes
    '''),
    P('The partition table is the map of the disk. The inode or the MFT entry is the record. The clusters are the shelves. A deleted record can remain after the name is marked deleted, and a record can remain after the clusters have been reused. Read the map, then the record, then the clusters, and say which of those three still agrees.'),
    P('The reader’s machine is a Mac. The Sleuth Kit is taught for the disk, and Volatility 3 for a memory capture. The page works offline from captured tool output. The commands are still the commands. Captured plugin text is the memory evidence.'),
    P('The project question is what happened on this disk before the files were deleted. The disk is a copy, not the original. The copy has a hash. The times on the disk are useless until the zone is named. A deleted name is one fact. The entry, the bytes, the journal and the timeline are other facts. They can disagree. The report has to say which fact came from which source.'),
    TABLE(['Layer', 'What it stores', 'What it does not store'], [
        ['Partition map', 'which sectors belong to a volume, and which belong to none', 'file names, file times, file bytes'],
        ['File system', 'names, records, allocation, file times', 'a universal deletion clock on every file system'],
        ['Inode or MFT entry', 'size, times, allocation, pointers or resident bytes', 'who deleted the file, or why'],
        ['Clusters or resident bytes', 'the content the record still describes', 'proof that the content is the old file, if the record was reused'],
        ['Change journal', 'a description of a change, the name, and a UTC timestamp, if the record still exists', 'enough information to reverse the change'],
        ['Memory capture', 'processes and other volatile state, if a capture exists', 'a substitute for the disk'],
    ]),
    P('Start at the partition map, because every later tool needs the offset. Then read the file-system details, because every later tool needs the cluster size and the root record. Then list names, including deleted names. Then copy bytes by record number. Then build a timeline in one zone. Then read the journal for a deletion time. Memory comes after the disk, because a process list answers a different question from a file listing. A later listing is unreadable if the offset was wrong.'),

    H2('Hash and working copy', 'hash'),
    P('P01 already said to hash the received files and to work on a copy. [Field Projects: How They Work](#itp-intro) already said that chain of custody is the record of who had the evidence, when, and what they did with it. [Hashing and MACs](#crypto-hashing) already said that a hash proves integrity, not origin. The file being hashed is now a disk image. Hash the image with `shasum -a 256`. Write the digest in the case note. Work on a copy of the image. Do not open the original with a tool that writes.'),
    P('The shipped image is `book.raw`, 67108864 bytes, SHA-256 `c33d526c165156d745a7ee87e76822c4fa26c8869e6909ceb8ee64681b58a9b0`. The page also ships `book.raw.gz`, SHA-256 `43d5647f79476203f42a3a71a8946fe7034029f3cb8cea2dd7a90492a1b5a271`. Unpacking that gzip file yields the same `book.raw` and the same raw hash. If a digest of the copy differs from the case note, stop. A later listing is then a listing of a different disk.'),
    P('A disk image is a file. It can be copied, hashed and renamed like any other file. A wrong byte in a disk image can move a partition boundary, change a timestamp, or replace a recovered file. `shasum -a 256 IMAGE` prints a digest and a file name. The case note stores the digest. After the download, compute the same digest.'),
    P('The Sleuth Kit tools used here are readers, and a reader can still be pointed at the wrong path. A later command that writes a body file writes a new text file beside the copy, not onto the image. A report that never names the hash has not shown that the listings belong to the image in the case note.'),
    P('Chain of custody can be short: downloaded at this time, hash matched, copy made, tools run or not run. A recovered string with no hash is a string from an unnamed file. `MEMORY.txt` states that the memory image is not included.'),

    H2('Partitions, mmls and fsstat', 'partitions'),
    P('`mmls` displays the partition layout of a disk image. It shows allocated volumes, metadata such as the partition table itself, and unallocated ranges: sectors that belong to no volume. Those unallocated sectors can be searched. They are not free clusters inside a file system. `-o` is the offset where the volume system starts. If `-b` is not given, the sector size comes from the image, or 512 bytes is assumed. Homebrew’s `sleuthkit` formula, read on 26 December 2026, lists stable 4.15.0. `mmls -V` prints the installed Sleuth Kit version. Version 4.15.0 prints `The Sleuth Kit ver 4.15.0`.'),
    P('The file system does not start at sector 0 of a partitioned disk. It starts at the start sector of the partition that holds it. Giving `fsstat` offset 0 asks the tool to treat the partition table as a file system. Read the captured `mmls` rows and take the start sector from those rows.'),
    P('`fsstat` displays file-system details. `-o` is the sector where the file system starts. On NTFS the listing has a METADATA INFORMATION section and a CONTENT INFORMATION section. The root directory number sits in the metadata section. The cluster size sits in the content section. A sector size is not a cluster size.'),
    SH('''
    mmls book-copy.raw
    fsstat -o OFFSET book-copy.raw
    '''),
    P('The captured `mmls` listing of the book image is:'),
    SH('''
    DOS Partition Table
    Offset Sector: 0
    Units are in 512-byte sectors

          Slot      Start        End          Length       Description
    000:  Meta      0000000000   0000000000   0000000001   Primary Table (#0)
    001:  -------   0000000000   0000000127   0000000128   Unallocated
    002:  000:000   0000000128   0000129023   0000128896   NTFS / exFAT (0x07)
    003:  -------   0000129024   0000131071   0000002048   Unallocated
    '''),
    P('Worked example. Slot 000 is the primary table, one sector at the start of the disk. Slot 001 is unallocated from sector 0 to sector 127, length 128. Slot 002 starts at sector 128 and ends at sector 129023, length 128896, description `NTFS / exFAT (0x07)`. That start sector is the offset every later Sleuth Kit command needs. Slot 003 is unallocated from sector 129024 to sector 131071, length 2048. Using either unallocated start as the `fsstat` offset is a mistake. The units line says 512-byte sectors, so sector 128 is byte offset `128 * 512 = 65536`.'),
    WIDGET('forenmmls', id='foren-mmls', title='Read the partition map',
           about='Answer with the start sector of the file system from the captured rows.'),
    WIDGET('forenfsstat', id='foren-fsstat', title='Read fsstat',
           about='Take the cluster size from CONTENT INFORMATION and the root directory from METADATA INFORMATION. The captured listing is the evidence.'),
    P('The captured `fsstat` listing of the book image is:'),
    SH('''
    FILE SYSTEM INFORMATION
    --------------------------------------------
    File System Type: NTFS
    Volume Serial Number: D8CAD45CCAD43888
    OEM Name: NTFS    
    Volume Name: BOOK
    Version: Windows XP

    METADATA INFORMATION
    --------------------------------------------
    First Cluster of MFT: 5370
    First Cluster of MFT Mirror: 2
    Size of MFT Entries: 1024 bytes
    Size of Index Records: 4096 bytes
    Range: 0 - 256
    Root Directory: 5

    CONTENT INFORMATION
    --------------------------------------------
    Sector Size: 512
    Cluster Size: 4096
    Total Cluster Range: 0 - 16110
    Total Sector Range: 0 - 128894
    '''),
    P('Worked example. Volume Name is `BOOK`. Volume Serial Number is `D8CAD45CCAD43888`. Size of MFT Entries is `1024 bytes`. Root Directory is `5`, and that number sits under METADATA INFORMATION. Sector Size is `512`. Cluster Size is `4096`, and that number sits under CONTENT INFORMATION. First Cluster of MFT is 5370. A cluster of 4096 bytes holds eight 512-byte sectors.'),
    RUN('''
    def cluster_or_sector(value, sector, cluster):
        if value == sector:
            return "sector size, not cluster size"
        if value == cluster:
            return "cluster size"
        return "neither"

    print(cluster_or_sector(512, 512, 4096))
    print(cluster_or_sector(4096, 512, 4096))
    print(4096 // 512)
    ''', out='''
    sector size, not cluster size
    cluster size
    8
    '''),
    P('Read an `mmls` listing as a table. The slot column numbers the rows. The start and end columns are sector numbers. The length column is a count of sectors. The description column says whether the row is metadata, unallocated space, or a volume. The book image uses a DOS partition table. The first data row after the metadata is unallocated space before the first partition. That row is real disk. It is not the file system.'),
    P('`fsstat -o OFFSET`, `fls -o OFFSET`, `icat -o OFFSET` and `fls -o OFFSET -m` all take the same number. Changing the offset between commands is reading two different places on the disk and calling them one file system. The captured file `mmls.txt` is the same listing. A later Sleuth Kit version can print a trailing unallocated end sector that differs by one. The shipped capture remains the listing to quote.'),
    P('If `fsstat` cannot determine the file-system type, the offset is wrong, or the bytes at that offset are not a file system the tool recognises. Return to `mmls` and take the start sector of the partition. Sector numbers in `mmls` are counted from the start of the image, unless `-o` was given to `mmls` itself. The book image is one raw file.'),
    P('The volume name printed by `fsstat` is a label, not a proof of origin. A copied image can keep the label of the machine that formatted it. The hash is the proof that the bytes are the shipped bytes. The project report names the hash first and the volume name second, if the volume name is mentioned at all.'),
    P('Unallocated sectors can sit before the first volume, after the last volume, or in a gap between volumes. Hidden data, if it exists, is often looked for in those gaps. The gaps are visible because `mmls` prints them and a file-system tool does not. A reader who never runs `mmls` never sees the gap, and then treats sector 0 as the start of the files. The later tools can read the whole image with `-o`. If a reader extracts a partition, the extracted file is a new exhibit. It needs its own hash.'),
    P('`fsstat` also prints attribute definitions for NTFS. Those lines name `$STANDARD_INFORMATION`, `$FILE_NAME`, `$DATA` and the other attributes. Times, names and data are attributes of one entry. The later `istat` listing is easier to read after that.'),

    H2('Inodes and the MFT', 'inode'),
    P('POSIX.1-2024, in `sys/stat.h`, identifies a file by the device and the file serial number, `st_ino`. The inode also holds mode, link count, owner, size, and the access, modification and status-change times. An inode number can be reused after the last link is removed. [Files, Folders & Permissions](#files) owns ordinary permission bits. The inode is the place the file system keeps the file’s record.'),
    P('NTFS has a master file table. There is at least one MFT entry for every file, including the MFT itself. Size, times, permissions and data are stored in the entry or in space the entry describes. A small file can be resident: its bytes sit inside the MFT entry, and `istat` then prints `Resident` for `$DATA`. A larger file is non-resident: the entry describes clusters. When a file is deleted, its MFT entry is marked free and may be reused. Microsoft’s MFT page says that. It does not say the old bytes are cleared.'),
    P('`fls` lists file and folder names. If no inode is given, the root inode is used: 5 on NTFS, 2 on Ext3. This image has no POSIX hard-link pair of ordinary user files. The three steps are the name, the inode, then the bytes. Opening the name without the inode is not enough when two names share one entry. Looking up bytes by name after the name has been deleted is the other failure.'),
    P('The captured recursive `fls` listing includes these user names:'),
    SH('''
    d/d 39-144-5:	case
    + d/d 42-144-1:	archive
    ++ r/r 53-128-1:	index.txt
    ++ r/r 48-128-3:	old-shift.txt
    + d/d 40-144-1:	docs
    ++ r/r 43-128-1:	agenda.txt
    ++ r/r 51-128-3:	brief.txt
    ++ r/r 45-128-3:	minutes.txt
    ++ r/r 50-128-3:	replacement.txt
    ++ r/r 44-128-3:	staff-roster.txt
    + r/r 55-128-3:	filler.bin
    + d/d 41-144-1:	notes
    ++ r/r 47-128-3:	handover.txt
    ++ r/r 46-128-1:	shift.txt
    ++ r/r 52-128-1:	todo.txt
    + r/r 54-128-1:	readme.txt
    + -/r * 49-128-3:	recover.txt
    '''),
    P('Worked example. `agenda.txt` is inode 43. The captured `istat` of that entry is:'),
    SH('''
    MFT Entry Header Values:
    Entry: 43        Sequence: 1
    $LogFile Sequence Number: 1075989
    Allocated File
    Links: 1

    $STANDARD_INFORMATION Attribute Values:
    Flags: Archive
    Owner ID: 0
    Security ID: 264  ()
    Last User Journal Update Sequence Number: 752
    Created:	2026-12-25 23:50:52.273845000 (PST)
    File Modified:	2026-12-25 23:50:52.273845000 (PST)
    MFT Modified:	2026-12-25 23:50:52.273845000 (PST)
    Accessed:	2026-12-25 23:50:52.273845000 (PST)

    $FILE_NAME Attribute Values:
    Flags: Archive
    Name: agenda.txt
    Parent MFT Entry: 40 	Sequence: 1
    Allocated Size: 0   	Actual Size: 0
    Created:	2026-12-25 23:50:52.273845000 (PST)
    File Modified:	2026-12-25 23:50:52.273845000 (PST)
    MFT Modified:	2026-12-25 23:50:52.273845000 (PST)
    Accessed:	2026-12-25 23:50:52.273845000 (PST)

    Attributes: 
    Type: $STANDARD_INFORMATION (16-0)   Name: N/A   Resident   size: 72
    Type: $FILE_NAME (48-2)   Name: N/A   Resident   size: 86
    Type: $DATA (128-1)   Name: N/A   Resident   size: 296
    '''),
    P('The header prints `Allocated File`. `$DATA` is Resident, size 296, so the bytes sit in the MFT entry and no cluster run is printed. `icat` of inode 43 starts `agenda kept`. This listing prints the times with `(PST)`. The case note names UTC. The captured `mactime` row for that file is `Sat Dec 26 2026 07:50:52,296,macb,r/rrwxrwxrwx,0,0,43-128-1,"/case/docs/agenda.txt"`. `minutes.txt` inode 45, `brief.txt` inode 51, `staff-roster.txt` inode 44, `handover.txt` inode 47, `old-shift.txt` inode 48 and `replacement.txt` inode 50 are non-resident and larger than 20 KB. `filler.bin` inode 55 is 51585024 bytes. `$BadClus` and `$BadClus:$Bad` share entry 8.'),
    WIDGET('foreninode', id='foren-inode', title='From name to inode to bytes',
           about='Choose a name, step to the inode, then to the bytes. Say whether $BadClus and $BadClus:$Bad are one file or two.'),
    P('`istat` prints whether an NTFS entry is allocated, the sequence number, and the file times. Read `Allocated File` or `Not Allocated File` from the listing, not from the name. Resident bytes sit in the MFT entry. Non-resident files show cluster runs. `istat` of `minutes.txt` prints Non-Resident size 25160 and clusters `1525 1526 1527 1528 1529 1530 1531`. `istat` of `staff-roster.txt` prints Non-Resident size 23680 and clusters `1480 1481 1482 1483 1484 1485`.'),
    P('An inode number is a record number, not a path. Two paths can name one record. One path can later name a different record, if the old record was freed and the number was reused. That is why `icat` takes the number. POSIX `st_ino` is the file serial number on a Unix file system. NTFS uses MFT entry numbers for the same job in these tools. The Sleuth Kit prints both as the number beside the name.'),
    P('NTFS stores more than one attribute in one MFT entry. `$STANDARD_INFORMATION` holds one set of times. `$FILE_NAME` holds a name and another set of times. `$DATA` holds the content, or describes the clusters that hold the content. A listing from `fls` can show the unnamed `$DATA` stream as the ordinary file name, and can show a named stream as `name:stream`. Read `$BadClus` and `$BadClus:$Bad` in the captured listing, and compare their record numbers.'),
    P('The sequence number on an NTFS entry rises when the entry is reused. `istat` prints Entry and Sequence. A journal record also prints the entry and the sequence. If a later file reuses the entry, the sequence in the journal create record of the new file is higher than the sequence in the delete record of the old file. `partial.txt` was created as `50-1`. `replacement.txt` was created as `50-2`. Entry 50 now names `replacement.txt`.'),
    P('The root directory on NTFS is record 5, as the `fls` manual says. `fls` with no inode argument lists that root. The captured `fls.txt` is a recursive listing. The captured `fls-deleted.txt` is the deleted-only listing. Both files ship with the project.'),
    P('`$OrphanFiles` is a Sleuth Kit construction, not a folder the user created. It appears so that records with no remaining name can still be listed. The book image’s captured listing includes that virtual name. A report should not treat it as a user folder. System names that begin with `$` are NTFS metadata files. The recursive listing of the root includes them.'),
    P('Link count is part of the Unix inode story. A file with two names has a link count of two. Removing one name leaves the file. Removing the last name frees the inode for reuse. NTFS has its own hard links and its own named streams. Count files by the record number, not by the number of names.'),
    P('The project files include `istat` listings for `agenda.txt`, `minutes.txt`, `staff-roster.txt`, `recover.txt` and `replacement.txt`. A report that says a file is allocated, when `istat` says Not Allocated File, has not read the record. `istat` of `recover.txt` prints `Not Allocated File`, sequence 2, Non-Resident size 26640, and clusters `1504 1505 1506 1507 1508 1509 1510`. Some of those `istat` listings print times with `(PST)` and some print `(UTC)`. The case note names UTC. Quote the listing you read, including the zone the tool printed.'),
    P('The MFT itself is a file. `fsstat` prints the first cluster of the MFT and the size of each entry. Those figures explain why an entry can hold resident bytes: the entry has a fixed size, and small content can fit. They also explain why a deleted entry can remain on disk after the name is marked free. Microsoft’s MFT page says deleted entries are marked free and may be reused, and that the disk space of those entries is not given back in the sense of shrinking the MFT. The old entry can therefore still be read until reuse.'),

    H2('Allocated and unallocated space', 'space'),
    P('Two layers, and they are different. `mmls` can show sectors that belong to no partition. Those sectors are unallocated at the partition layer. Inside a file system, a cluster is allocated to a file or free. Deleting a file can leave the bytes in place after the folder entry is marked deleted, until the clusters are reused. Unallocated sectors outside every partition are not the same free space as free clusters inside the file system.'),
    P('`fls` lists names, and can show recently deleted names. `-d` shows deleted entries only. `-o` is the file-system offset. `icat` copies a file to standard output by inode. `-r` uses recovery techniques if the file is deleted. `icat` needs the inode, not the name. Recovery depends on whether the entry, or the clusters, still belong to that file.'),
    P('On the book image, `fls -d` lists only `recover.txt`:'),
    SH('''
    -/r * 49-128-3:	case/recover.txt
    '''),
    P('`partial.txt` is not in `fls` or in `fls -d`. The change journal still holds `partial.txt` created as `50-1`, then `FILE_DELETE CLOSE` at 2026-12-26 07:53:52 UTC, then `replacement.txt` created as `50-2` at 07:54:32 UTC. `recover.txt` was deleted at 07:55:12 UTC. `icat` of inode 49 returns 26640 bytes starting `recoverable deleted file`. `istat` of `replacement.txt` prints clusters `1511 1512 1513 1514 1515 1516` and size 20720. The leftover-cluster note says bytes that still read `partial deleted file AAA` remain in clusters 1516, 1517 and 1518, and that cluster 1516 also holds the end of `replacement.txt`.'),
    P('Pass an inode to `icat`. Passing a file name fails. A deleted name does not mean the bytes are gone, and it does not mean the bytes are intact. `recover.txt` is fully recoverable. `partial.txt` is gone from the name list because entry 50 was reused, and its clusters were partly overwritten.'),
    WIDGET('forenicat', id='foren-icat', title='List and recover',
           about='fls lists names, fls -d lists deleted names, and icat copies bytes by inode. A file name is not an icat argument.'),
    P('Worked example. The captured `istat` of `recover.txt` ends:'),
    SH('''
    Type: $DATA (128-3)   Name: N/A   Non-Resident   size: 26640  init_size: 26640
    1504 1505 1506 1507 1508 1509 1510 
    '''),
    P('The header prints `Entry: 49`, `Sequence: 2` and `Not Allocated File`. `$DATA` is Non-Resident, size 26640. The cluster run is 1504 to 1510, seven clusters. Seven clusters of 4096 bytes are 28672 bytes, which is larger than 26640, so the last cluster is only partly filled. `icat 49` still returns those 26640 bytes, starting `recoverable deleted file`. The clusters were left alone after the delete at 07:55:12 UTC.'),
    RUN('''
    def recover(inode, listing):
        if not str(inode).isdigit():
            return "icat needs the inode"
        row = listing.get(int(inode))
        if row is None:
            return "no teaching entry"
        if row["reused"]:
            return "entry reused"
        return row["text"]

    listing = {
        43: {"text": "allocated file", "reused": False},
        49: {"text": "recoverable deleted file", "reused": False},
        50: {"text": "later file", "reused": True},
    }
    print(recover("recover.txt", listing))
    print(recover(49, listing))
    print(recover(50, listing))
    ''', out='''
    icat needs the inode
    recoverable deleted file
    entry reused
    '''),
    P('The runnable uses teaching labels. FAT remains a secondary example. On FAT, deletion can replace the first character of the name. That is a FAT fact. It is not a rule for every file system, and it is not the book image.'),
    P('Allocated space is space the current file system has given to a living record. Unallocated space, inside the file system, is space the current file system has not given to a living record. A deleted record can still describe bytes that now sit in unallocated space. Those bytes remain readable until something else is written there. Reuse can take the MFT entry itself. A later file can take the record number of an earlier deleted file. `fls` then lists the later name. `fls -d` may no longer list the earlier name. The journal may still list the earlier name and the delete.'),
    P('`fls` without `-d` lists allocated names and can also show a deleted name that still has a record. The captured listings are the authority for this image. If you run `fls` on a copy, keep both the ordinary listing and the `-d` listing. `icat` writes bytes to standard output. Redirect them to a file if you want to hash them. Do not redirect them onto the image. For a deleted entry, `-r` asks the tool to use recovery techniques. A report can say what each call returned on this image. It should not say that `-r` is unnecessary on every deleted NTFS file.'),
    P('If `icat` returns text that belongs to a different living file, the record number has been reused. The old name may still exist in the journal, or in a deleted listing, or nowhere in `fls`. The bytes now belong to the living file. Calling those bytes a recovery of the old file is the mistake the reuse exercise names. A name passed to `icat` is not an inode. The tool expects a number.'),
    P('Unallocated sectors outside the partition can still hold old bytes from before the disk was partitioned, or from a tool that wrote outside the volume. The stretch task asks whether those sectors contain a file signature. [File Formats](#formats) owns carving. A signature in a gap is a lead. It is not a recovered file with a name, an inode and a timeline. The project report can mention the stretch result separately from the NTFS recovery result.'),
    P('A partition gap is found by `mmls` and searched as raw sectors. A free cluster is found by the file system’s allocation information and searched as part of the volume. `fsstat` describes the volume. It does not list the partition gaps. `mmls` lists the partition gaps. It does not list free clusters. Thinking exercise `foren-ex-free` keeps those two reports apart.'),
    P('Slack space is the unused tail of a cluster after the end of a file. `icat -s` can include slack. Slack is not the recovery method here. `agenda.txt` is resident, size 296. A report that talks about cluster slack on a resident file would be describing a structure the entry does not use. The larger user files are non-resident. Their `istat` listings show cluster runs.'),
    P('A name that was deleted and whose record was reused will not appear in the deleted-only listing. The journal is then the place that still holds the old name. Keep recovered bytes in a file and hash them if the report depends on them. The project files include the captured `icat` output for `agenda.txt`, `minutes.txt`, `staff-roster.txt`, `recover.txt` and `replacement.txt`.'),
    P('Do not carve as a substitute for `icat` when `fls` still lists the inode. Carving searches for signatures. It does not know the name, the inode or the times. The project’s main path is metadata first: name, inode, `icat`, times, journal. Carving is the stretch task for unallocated sectors outside the partition.'),
    P('A reused cluster and a reused MFT entry are not the same event. `replacement.txt` reused MFT entry 50, which had named `partial.txt`. It uses clusters 1511 to 1516. `recover.txt` still uses clusters 1504 to 1510. Saying that `replacement.txt` reused the `recover.txt` clusters would be false. Saying that it reused an MFT entry is what the journal shows.'),

    H2('Timestamps and mactime', 'time'),
    P('[Detection: Notice in Time](#sec-detect) already said to set the clocks. If two machines disagree, cause and effect swap. A timeline without a known zone is not an order of events. NTFS stores file times in UTC. FAT stores times in the local time of the computer. Microsoft’s File Times page is the source. A FAT create time has a resolution of 10 milliseconds, a write time 2 seconds, and an access time 1 day, so a FAT access time is really an access date. NTFS can delay a last-access update by up to one hour. The only guarantee is that the time is correct when the handle that made the change is closed.'),
    P('`fls -l` prints modified, accessed, changed and created times, then size, uid and gid. `-z` sets the time zone of the original system. `-s` applies a clock skew. `fls -m` writes the body file that `mactime` reads. `mactime -b` builds the timeline. `-z` is the zone used to print the times. `-y` prints ISO 8601 dates. The Sleuth Kit manual says `-z` does not work with `-y`. A captured `mactime` listing of the book image was printed in UTC. A second captured listing was printed in America/New_York. The same stamps then show a different local hour. Full dates stay on the rows.'),
    P('On this NTFS image the MFT times are file times. They are not a deletion clock. `istat` of `recover.txt` printed Created, File Modified, MFT Modified and Accessed as `2026-12-26 07:50:52.277625200 (UTC)`. It did not print a deletion time. The deletion time comes from the change journal. If a journal no longer holds the delete, the case note states the deletion window.'),
    P('Set the case zone before you order events. In UTC the captured rows include:'),
    SH('''
    Sat Dec 26 2026 07:51:37,25160,mac.,r/rrwxrwxrwx,0,0,45-128-3,"/case/docs/minutes.txt"
    Sat Dec 26 2026 07:52:22,23680,..c.,r/rrwxrwxrwx,0,0,44-128-3,"/case/docs/staff-roster.txt"
    Sat Dec 26 2026 07:53:07,51585024,macb,r/rrwxrwxrwx,0,0,55-128-3,"/case/filler.bin"
    Sat Dec 26 2026 07:54:32,20720,macb,r/rrwxrwxrwx,0,0,50-128-3,"/case/docs/replacement.txt"
    '''),
    P('Worked example. The `minutes.txt` row is size 25160, type `mac.`, meta `45-128-3`. The `staff-roster.txt` row is size 23680, type `..c.`, meta `44-128-3`. The `replacement.txt` row is size 20720, meta `50-128-3`. The America/New_York listing prints those same stamps as `02:51:37`, `02:52:22` and `02:54:32`. The deleted `recover.txt` row is still stamped `Sat Dec 26 2026 07:50:52`, which is the file time, not the journal delete at `07:55:12`.'),
    WIDGET('forenmactime', id='foren-mactime', title='Build the timeline',
           about='Choose the zone, then order two events. An unset zone is refused. The captured rows are shown.'),
    SH('''
    fls -o OFFSET -m / book-copy.raw > body.txt
    mactime -b body.txt -d -z UTC
    mactime -b body.txt -d -z America/New_York
    '''),
    P('Those commands are the real tools. If you use the offline route, the report says the tools were not run. The workflow `body.txt` from `fls -m` listed only the root. The shipped `body.txt` and both `mactime` files were written from this same `book.raw` with `fls -o 128 -r -m /` and `mactime`.'),
    P('A body file is an intermediate text file. `fls -m /` writes one line per name, with the inode, the mode, the size and the four times as Unix timestamps. `mactime -b` reads those lines and prints a timeline. The shipped `body.txt` is that body file. The two timelines describe the same events. The printed hours differ. Copying an hour from one listing into a report written in the other zone changes the evidence.'),
    P('`fls -l` prints times in a zone as well. A Mac in Pacific time prints Pacific hours for NTFS stamps. Those Pacific printings are not the case zone. The case note names UTC. NTFS stores UTC. The captured `mactime.txt` matches UTC. The project asks for the case zone, not for the reader’s laptop zone.'),
    P('FAT’s local-time rule matters when a timeline mixes a FAT volume and an NTFS volume. The FAT stamps are local to the computer that wrote them. The NTFS stamps are UTC. Putting both printings into one list without converting them invents an order. The book image is NTFS. The FAT rule is still taught, because the thinking exercise asks about a FAT access date. The project files do not include a FAT image.'),
    P('NTFS last-access time can lag by up to one hour. A timeline that treats every access stamp as the exact second of a read will over-claim. The journal records `minutes.txt` Data truncation and Data extend at `12/26/2026 7:51:37`. `roster.txt` was renamed to `staff-roster.txt` on inode 44 at `12/26/2026 7:52:22`. Those journal times match the UTC `mactime` rows.'),
    P('`SetFileTime` can change times without changing content. A timeline is evidence of the times the file system currently stores. It is not proof that nobody altered those times. If the journal and the MFT disagree, the report says so. It does not silently prefer the MFT modify time as the deletion time.'),
    P('Full dates matter when events cross midnight. Exercise `foren-ex-zone` uses a UTC stamp that becomes the next date after a positive offset. Dropping the date and comparing clock times would reverse some orders. The project report keeps full dates as well.'),
    P('System files on a freshly formatted volume often share one format time. The book image’s timeline shows many system names at `07:50:51`. Those rows tell you when the volume was populated with metadata. The user-file rows come later. A deleted name in `mactime` is marked deleted in the file-name column. The times on that row are still file times. The deleted mark is not a deletion time.'),
    P('`mactime -z` does not work with `-y`, according to the Sleuth Kit manual. The shipped UTC listing uses the ordinary `mactime` date form, not `-y`. The body file’s timestamps are Unix seconds. `mactime` converts them for display. That is why the same `body.txt` can produce a UTC listing and a New York listing. The image did not change. The display zone changed.'),
    P('Clock skew is a different problem from zone. `fls -s` applies a skew in seconds if the original clock was wrong. The book image’s case note does not describe a skew. If two sources disagree by hours, check the zone first. If they disagree by a few seconds, check whether one source is a journal timestamp with fractions and the other is a rounded file time.'),

    H2('Memory analysis', 'memory'),
    P('Memory is evidence because a running machine holds processes, open files and network state that a disk listing does not. Volatility 3 reads a memory capture. The Windows tutorial command shape is `python3 vol.py -f IMAGE windows.pslist`. `windows.pslist` lists processes. `windows.pstree` shows parent and child. The Linux tutorial names `linux.pslist`, `linux.pstree` and `linux.bash`. Linux symbol tables are needed for that exact kernel. The Windows tutorial also demonstrates `windows.hashdump`. Do not run that plugin here, and do not print password hashes.'),
    P('The Volatility 3 2.28.2 macOS tutorial, read on 26 December 2026, warns that macOS analysis support is no longer actively maintained. Existing macOS plugins remain available but may not receive future updates. That warning is about macOS. The parity announcement said Volatility 3 supports Windows and Linux. ARM support for Linux and Windows was described as in development in May 2025.'),
    P('A process list and a process tree answer different questions. The parent is the PPID in the captured text, not the nearest name above it. A process whose parent is missing from the list is marked as having no listed parent. Two processes can share a name. Looking up a parent by name then fails. The previous row is not the parent.'),
    P('The Linux capture used Volatility 3 Framework 2.28.2. The kernel banner names `6.8.0-149-generic`. COMM names in the captured output are truncated, as the plugin printed them. User processes in that capture are busybox PIDs 83, 84, 85, 87, 88, 89 and 91. PID 83 is the parent of 87, 88 and 89. Several of those processes share the name busybox. PID 83 has PPID 1. PIDs 84, 85 and 91 also have PPID 1. The captured `linux.pslist` rows around those processes are:'),
    SH('''
    0x8d7882740000	77	77	2	kworker/R-charg	0	0	0	0	2026-12-26 07:52:06.279721 UTC	Disabled
    0x8d78827427c0	83	83	1	busybox	0	0	0	0	2026-12-26 07:52:06.611673 UTC	Disabled
    0x8d7882470000	84	84	1	busybox	0	0	0	0	2026-12-26 07:52:06.613220 UTC	Disabled
    0x8d7882474f80	85	85	1	busybox	0	0	0	0	2026-12-26 07:52:06.613555 UTC	Disabled
    0x8d7882744f80	87	87	83	busybox	0	0	0	0	2026-12-26 07:52:06.621883 UTC	Disabled
    0x8d7882454f80	88	88	83	busybox	0	0	0	0	2026-12-26 07:52:06.624360 UTC	Disabled
    0x8d78824527c0	89	89	83	busybox	0	0	0	0	2026-12-26 07:52:06.624678 UTC	Disabled
    0x8d7882460000	91	91	1	busybox	0	0	0	0	2026-12-26 07:52:06.651187 UTC	Disabled
    '''),
    P('The captured tree prints the same parentage as nesting:'),
    SH('''
    * 0x8d78827427c0	83	83	1	busybox
    ** 0x8d7882744f80	87	87	83	busybox
    ** 0x8d7882454f80	88	88	83	busybox
    ** 0x8d78824527c0	89	89	83	busybox
    * 0x8d7882470000	84	84	1	busybox
    * 0x8d7882474f80	85	85	1	busybox
    * 0x8d7882460000	91	91	1	busybox
    '''),
    P('Worked example. PID 83, COMM `busybox`, has PPID 1. The parent is the row whose PID is 1, `init`. The previous row is PID 77, COMM `kworker/R-charg`, PPID 2. That previous row is not the parent. PIDs 87, 88 and 89 have PPID 83, so they nest under PID 83 in the tree. PIDs 84, 85 and 91 have PPID 1. `init` is PID 1 with PPID 0. PID 0 is not in the list, so `init` has no listed parent. Finding a parent by the name `busybox` fails, because seven user rows share that name.'),
    P('Volatility 3 version 2.28.2 is the version named in the captured banner. If the tools were not run, use those captured listings and say so in the report. Volatility does not acquire memory. Do not acquire memory from a machine you do not own. Linux plugins need a symbol table for the kernel that was captured. The shipped text is the plugin output for kernel `6.8.0-149-generic`.'),
    P('Windows plugins are NOT RUN. No Windows memory image was captured. `windows.pslist` and `windows.pstree` are still the plugin names that list and nest Windows processes. Naming a plugin is not a claim that the plugin was run. Do not invent a Windows process list.'),
    P('A process list answers which processes were present, with PID and PPID. A process tree answers how those processes nest. Both print PPID. The parent of a process is the process whose PID equals that process’s PPID. It is not the row printed immediately above. If the parent PID is not in the list, including PPID 0, the report says the process has no listed parent.'),
    P('Two processes can share a command name. `svchost.exe` is the usual Windows example in the Volatility tutorial. Finding a parent by name then fails, because several rows share the name. The PPID is the identifier.'),
    WIDGET('forenmemory', id='foren-memory', title='Read the process list',
           about='Find each parent by PPID, not by the previous row. If the PPID is not in the list, write none. The captured process rows are shown as evidence. Windows plugins are NOT RUN.'),
    P('The macOS deprecation warning names macOS analysis. Your own laptop is a Mac. That does not make a Mac memory image the teaching target. The teaching targets are Windows and Linux captures. This evidence pack has a Linux process list and no Windows capture.'),
    P('A memory capture can contain secrets, tokens and personal files. That is one reason the full image is not shipped. Another reason is size. The disk image is 67108864 bytes. The project files publish plugin text only: `linux.pslist.txt`, `linux.pstree.txt`, the kernel banner text, and `MEMORY.txt`. A report must not claim that the memory image was examined.'),
    P('When a process list does exist, read it as a table. Find the PID. Read the PPID. Find the row whose PID equals that PPID. If two rows share a command name, ignore the name and use the PID. If the parent is missing, say so. Then use the tree to see the same parentage as nesting. If the list and the tree disagree, the capture or the reading is wrong.'),
    P('Volatility prints a banner and a progress line before the table. Those lines are not processes. Progress lines are not process rows. If the plugin did not produce process rows, there is no process list. The Linux plugins produced process rows. The Windows tutorial’s sample `pslist` output is from a published CTF image, not from the book. Use the book image’s disk captures and the Linux process text.'),

    H2('What a deleted name proves', 'deleted'),
    P('P01 already said that a `.DS_Store` name which is no longer in the folder means Finder once showed that name, not who deleted it or why. A deleted folder entry means the name was present and was marked deleted. It does not, by itself, say who deleted it, or that the bytes are gone, or that the bytes are intact. Check the inode or MFT entry, then try `icat`, then say whether the bytes came back.'),
    P('A deletion time is not a universal file-system field. FAT has no deletion-time field. The Microsoft FAT specification lists the name, attributes, creation time, last access date, last write time and date, first cluster and size. Deletion sets the first byte of the name to `0xE5`. The other fields can remain. A FAT timeline cannot order “the deletion” from a deletion timestamp, because FAT does not store one.'),
    P('ext4 stores `i_dtime`, deletion time in seconds since the epoch. The kernel documentation says `dtime` is one of the timestamps in the inode, that `dtime` was not widened to 64 bits, and that neither `crtime` nor `dtime` is available through `stat()`, though `debugfs` reports them. A `debugfs` removal can leave size and extents in place. A normal kernel `rm` on ext4 clears what `icat` needs. `debugfs` removal does not. The main recovery case stays NTFS.'),
    P('On NTFS the MFT entry’s times are the file times. The change journal is the NTFS record that can carry a deletion time. Microsoft says that when a file is deleted, the journal is updated with a description of the change and the name. A journal record has a UTC timestamp. The reason flag `USN_REASON_FILE_DELETE` is `0x00000200`. The journal records the fact and the reason of a change. It does not record enough information to reverse the change. Old records may be deleted to conserve space. Administrators can create, delete and re-create a journal. If the journal still holds the delete record, that timestamp is the deletion time. If it does not, the case note supplies the deletion window.'),
    P('The captured journal listing holds these later user-file records:'),
    SH('''
    45-1	40-1	1798271497.283479700	DATA_TRUNCATION 	minutes.txt
    44-1	40-1	1798271542.289311200	RENAME_OLD_NAME 	roster.txt
    44-1	40-1	1798271542.289311200	RENAME_NEW_NAME 	staff-roster.txt
    50-1	39-1	1798271632.490405400	FILE_DELETE CLOSE 	partial.txt
    50-2	40-1	1798271672.493146200	FILE_CREATE 	replacement.txt
    49-1	39-1	1798271712.494339600	FILE_DELETE CLOSE 	recover.txt
    '''),
    P('`usn-book-files.txt` prints the same deletes as `12/26/2026 7:53:52` for `partial.txt` and `12/26/2026 7:55:12` for `recover.txt`. A deleted name may still be listed, or the entry may have been reused. `fls -d` still lists `recover.txt`. It does not list `partial.txt`.'),
    P('A modern Mac often cannot recover a deleted file by reading leftover clusters. Apple’s APFS FAQ says APFS supports TRIM. TRIM operations are issued asynchronously from when files are deleted or free space is reclaimed, and only after the metadata changes are on stable storage. After TRIM, the drive may no longer return the old bytes. APFS is designed with encryption in mind. It uses copy-on-write metadata and snapshots. A snapshot that still holds the file is a different source from the live volume.'),
    P('FileVault uses AES-XTS. On a Mac with Apple silicon, and on a Mac with a T2 chip, the internal storage is encrypted. After FileVault is turned on, credentials are required at boot. Without valid credentials or the recovery key, the internal APFS volumes stay encrypted even if the storage device is moved to another computer. Data deleted before FileVault was turned on is not encrypted and may still be recoverable. Disk Utility says that with an SSD, secure erase options are not available. The book’s recovery work uses the NTFS image, where a deleted entry can still point at unread bytes. The same expectation often fails on the reader’s own Mac: the volume may be encrypted, and TRIM may already have discarded the blocks.'),
    P('Worked example, the book-image clusters. `recover.txt` occupies clusters 1504 to 1510. Those clusters were left alone. `partial.txt` is gone from the name list because entry 50 was reused. The leftover-cluster note is:'),
    SH('''
    partial.txt is absent from fls and from fls -d.
    MFT entry 50 now names replacement.txt.
    replacement.txt uses clusters 1511 to 1516.
    Bytes that still read "partial deleted file AAA" remain in clusters 1516, 1517 and 1518.
    Cluster 1516 also holds the end of replacement.txt.
    '''),
    P('The captured `istat` of `replacement.txt` ends:'),
    SH('''
    Type: $DATA (128-3)   Name: N/A   Non-Resident   size: 20720  init_size: 20720
    1511 1512 1513 1514 1515 1516 
    '''),
    P('`replacement.txt` reused an MFT entry. It uses clusters 1511 to 1516. It did not take `recover.txt` clusters 1504 to 1510. Leftover bytes `partial deleted file AAA` remain only in clusters 1516 to 1518. Cluster 1516 also holds the end of `replacement.txt`, so `partial.txt` is not intact. Six clusters of 4096 bytes are 24576 bytes, which is larger than 20720, so cluster 1516 is the tail of `replacement.txt` and still holds leftover `partial.txt` bytes as well.'),
    P('Write the deletion claim in the form the evidence supports. “`fls -d` lists this name” is a listing fact. “The journal records a delete of this name at this UTC time” is a journal fact. “`icat` returned these bytes” is a recovery fact. “The bytes match the old file” is a further fact, and it needs a hash or a comparison with known content.'),
    P('On the book image the journal is present. That is not guaranteed on every NTFS volume. A volume with no remaining delete record needs a deletion window from the case note. The book image does not need that fallback, because the journal still holds the deletes. A delete record is not a backup of the file. Recovery still depends on the MFT entry and the bytes. The journal can tell you that a name was deleted, and when. It cannot, by itself, give you the old content.'),
    P('FAT deletion marking with `0xE5` is a different mechanism from an NTFS MFT entry marked free. A FAT report should not talk about MFT sequence numbers. An NTFS report should not talk about `0xE5`. The book image is NTFS. ext4 `dtime` is a real deletion-time field. That fact does not make ext4 the book’s recovery case.'),
    P('TRIM is asynchronous. A short window can still exist. TRIM is why leftover-cluster recovery often fails on APFS. FileVault is why an extracted disk may be unreadable without credentials. Those are two different failures. Encryption hides the volume. TRIM can discard blocks on a readable volume. A snapshot is not the live volume. If a snapshot still holds a file, that is a different source, with its own time. Disk Utility’s secure-erase note is about SSDs: secure erase options are not available. That is not a forensic recovery method.'),
    P('Seeing a deleted name is not enough. Check the clusters, and check whether the MFT entry was reused. Exercise `foren-ex-intact` uses a free-cluster set taken from this image. The report holds the image hash, the partition offset, the deleted names, the `icat` result for each deleted inode that can still be named, the source of each deletion time, and a timeline of full dates in the case zone.'),
    P('For each deleted name, record the `icat` result. Put every deleted user name in the same report, with the inode and the tool named. Who deleted the file is not in these exhibits. The journal records that a delete happened, and the name, and the time. It does not record the person. The MFT does not record the person either. A process list might show what was running. It would still not, by itself, prove who pressed delete.'),
    P('The case note is part of the evidence pack. It names UTC, the image hash, and the journal as the source of the deletion times. It says MFT times are not a deletion clock. It says the memory image is not included. It says Windows plugins are NOT RUN. It says the workflow body file from `fls -m` listed only the root, and that the shipped `body.txt` and both `mactime` files were written from this same `book.raw` with `fls -o 128 -r -m /` and `mactime`.'),
    WIDGET('forenreuse', id='foren-reuse', title='Deleted, or reused',
           about='Read the book-image clusters for recover.txt and partial.txt. Say whether icat 49 can still return recover.txt, and whether the partial.txt clusters are intact.'),

    H2('The timeline investigation', 'case'),
    P('The project question is: what happened on this disk before the files were deleted? `minutes.txt` was truncated and extended at 07:51:37 UTC. `roster.txt` was renamed to `staff-roster.txt` at 07:52:22 UTC. `partial.txt` was deleted at 07:53:52 UTC. `replacement.txt` was created at 07:54:32 UTC. `recover.txt` was deleted at 07:55:12 UTC. The deletion times come from the change-journal records. Events carry full dates. An unset zone is not an order.'),
    P('The case note names the zone, the hash of the image, and the source of the deletion time. It does not describe MFT times as a deletion clock. Set the zone, then read the captured timeline and the captured journal listing. The last content modify before the deletions is `minutes.txt`. `replacement.txt` is the later new file. It is not the last modify before the deletion.'),
    WIDGET('forencase', id='foren-case', title='What happened before the deletion',
           about='Set the case zone, mark the last modify before the deletion, and name the source of the deletion time. An unset zone is refused. Project files download from here.'),
    P('Worked example. The last content modify before either deletion is the `minutes.txt` row at `Sat Dec 26 2026 07:51:37`. The rename of `roster.txt` to `staff-roster.txt` is at `07:52:22`, which is a name change on inode 44, not a content rewrite of another file. `filler.bin` appears at `07:53:07`. Then `partial.txt` is deleted at `07:53:52`, `replacement.txt` is created at `07:54:32`, and `recover.txt` is deleted at `07:55:12`. The journal records:'),
    SH('''
    50-1	39-1	1798271632.490405400	FILE_DELETE CLOSE 	partial.txt
    50-2	40-1	1798271672.493146200	FILE_CREATE 	replacement.txt
    49-1	39-1	1798271712.494339600	FILE_DELETE CLOSE 	recover.txt
    '''),
    P('Each downloaded file must match the SHA-256 in `SHA256SUMS`. Opening the book as a single offline file still downloads those files, because they are stored in the page. `book.raw` is stored as `book.raw.gz` and unpacked on download. The unpacked bytes must match the raw hash.'),
    P('Write the question. Collect the hash and work on a copy. Inspect with the tools or with the captured listings. Explain what was modified before the deletion, where the deletion time came from, which deleted files are still intact, and what the evidence does not show. Report the question, the hash, the timeline, the recovered text or the reason it was not recovered, and the limits.'),
    P('The last modify before the deletion is a timeline fact. The deletion time is a journal fact. The later new file is a later fact. Sorting the disk by “newest stamp” and reporting that newest stamp answers a different question. The newest file on the disk can be the file that reused an entry. It is not, for that reason, the last modify before the deletion.'),
    P('A missing zone is not UTC by default in the exercise. The case note names UTC. A New York printing of the same stamps is a valid display of another zone. It is not the case zone. Mixing one UTC row with one New York row invents an order of hours.'),
    P('The captured journal listing includes create, extend, truncate, rename, delete and later create records for the user files. The delete records carry the deletion time. Read the later create records with the timeline and the `icat` results. Those exhibits answer the project question together.'),
    P('The offline route is allowed. The report then says the tools were not run, and that the captured listings were read. The commands are still taught, so that a reader with The Sleuth Kit can repeat the work. Invented listings are forbidden.'),
    P('The project time is 90 minutes. iTERMINAL can show bytes. `#HEX` can open a file. The partition offset, the inode and the journal time still come from the tools or from the captured listings.'),

    H2('Common mistakes', 'mistakes'),
    P('Unallocated does not mean one thing. Partition gaps and free clusters are different layers. A deleted name does not mean the file is gone. A deleted name does not mean the file can be recovered, if the entry or the clusters were reused. Reusing an MFT entry is not the same as reusing clusters. FAT times are not UTC. Not every file system stores a deletion time. FAT does not. The previous process in a list is not the parent. An MFT modify time is not a deletion clock. `fsstat` at offset 0 is not a reading of a file system that starts later. 512 is not a cluster size merely because it is a sector size. `icat` wants an inode. A resident file is recovered from the MFT entry. TRIM and FileVault are why the same recovery often fails on a modern Mac.'),
    P('Do not paste a research image’s `mmls` listing into a report about the book image. Do not paste a failed Volatility transcript as a process list. Do not treat `$OrphanFiles` as a user folder. Do not treat a volume label as a hash. Do not treat a Pacific `fls -l` printing as the case zone. Do not say the memory image was examined. Do not say Windows plugins were run. Each of those sentences is a false exhibit.'),
    P('Hashing after the tools have already written beside the original is late. Working on the original because the copy looks the same skips the hash. Giving every Sleuth Kit command a different offset splits one image into several imaginary volumes. Recovering by name after the name is gone skips the inode. Ordering by clock time without the date reverses midnight. Ordering by printed local time without the zone reverses cause and effect.'),
    P('`recover.txt` is recoverable because its clusters were left alone and its MFT entry was not reused. That success does not transfer to an internal APFS volume with TRIM and FileVault. “Every deleted Mac file is gone” is stronger than the sources. The sources say TRIM is asynchronous, and that data deleted before FileVault was turned on may still be recoverable.'),

    H2('Practice', 'practice'),
    EX('foren-ex-intact', 'Which deleted files are still intact', 'py',
       'Write `intact_deleted(entries, free_clusters)`. `entries` is a list of dicts with `name`, `deleted` and `clusters`. `free_clusters` is a set of free cluster numbers. Return the sorted names of deleted entries whose clusters are all still free. A deleted entry with an empty cluster list is not intact. An entry that is not deleted is omitted. Raise `ValueError` if a cluster number appears in two entries.',
       '''
       def intact_deleted(entries, free_clusters):
           seen = set()
           for entry in entries:
               for cluster in entry["clusters"]:
                   if cluster in seen:
                       raise ValueError("cluster reused across entries")
                   seen.add(cluster)
           names = []
           for entry in entries:
               if entry["deleted"] and entry["clusters"] and all(c in free_clusters for c in entry["clusters"]):
                   names.append(entry["name"])
           return sorted(names)
       ''',
       hints=['A deleted name is not enough. Every cluster of that file must still be free.',
              'Reject a repeated cluster before you keep any name.'],
       starter='def intact_deleted(entries, free_clusters):\n    return sorted(entry["name"] for entry in entries if entry["deleted"])',
       check='''
entries = [
    {"name": "agenda.txt", "deleted": False, "clusters": []},
    {"name": "recover.txt", "deleted": True, "clusters": [1504, 1505, 1506, 1507, 1508, 1509, 1510]},
    {"name": "partial.txt", "deleted": True, "clusters": [1516, 1517, 1518]},
    {"name": "empty.txt", "deleted": True, "clusters": []},
]
assert intact_deleted(entries, {1504, 1505, 1506, 1507, 1508, 1509, 1510}) == ["recover.txt"]
try:
    intact_deleted([
        {"name": "replacement.txt", "deleted": False, "clusters": [1511, 1512, 1513, 1514, 1515, 1516]},
        {"name": "partial.txt", "deleted": True, "clusters": [1516, 1517, 1518]},
    ], {1516, 1517, 1518})
    raise AssertionError("expected ValueError")
except ValueError:
    pass
''',
       why='recover.txt clusters 1504 to 1510 were left alone. partial.txt leftover clusters 1516 to 1518 overlap replacement.txt at cluster 1516, so partial.txt is not intact.'),
    EX('foren-ex-zone', 'Order events in one zone', 'py',
       'Write `before_deadline(events, zone_hours, deadline)`. `events` is a list of dicts with `name` and `utc`. `zone_hours` is an integer hour offset. `deadline` is a local timestamp. Each time is a full timestamp, `YYYY-MM-DD HH:MM`. If `zone_hours` is `None`, raise `ValueError`. The local time is the UTC timestamp plus `zone_hours` hours, and the date moves when the addition crosses midnight. Return the sorted names whose local timestamp is strictly before the deadline. The offset may be negative. Do not wrap times into one day.',
       '''
       from datetime import datetime, timedelta

       def before_deadline(events, zone_hours, deadline):
           if zone_hours is None:
               raise ValueError("zone")
           limit = datetime.strptime(deadline, "%Y-%m-%d %H:%M")
           names = []
           for event in events:
               local = datetime.strptime(event["utc"], "%Y-%m-%d %H:%M") + timedelta(hours=zone_hours)
               if local < limit:
                   names.append(event["name"])
           return sorted(names)
       ''',
       hints=['Convert every event to a local timestamp, with its date, before you compare it with the deadline.',
              'A missing zone is an error, not UTC.'],
       starter='''
       from datetime import datetime

       def before_deadline(events, zone_hours, deadline):
           limit = datetime.strptime(deadline, "%Y-%m-%d %H:%M")
           return sorted(event["name"] for event in events if datetime.strptime(event["utc"], "%Y-%m-%d %H:%M") < limit)
       ''',
       check='''
events = [{"name": "late", "utc": "2026-12-25 23:00"}]
assert before_deadline(events, 3, "2026-12-26 01:00") == []
assert before_deadline(events, 3, "2026-12-26 01:30") == []
assert before_deadline(events, 3, "2026-12-26 02:30") == ["late"]
assert before_deadline([
    {"name": "morning", "utc": "2026-12-25 08:00"},
    {"name": "night", "utc": "2026-12-26 00:30"},
], 0, "2026-12-26 00:30") == ["morning"]
try:
    before_deadline(events, None, "2026-12-26 01:30")
    raise AssertionError("expected ValueError")
except ValueError:
    pass
''',
       why='A timeline is an order of events only after the clocks are in one zone and the dates are kept. Detection already makes that point for logs. Event late at 2026-12-25 23:00 UTC is 2026-12-26 02:00 at UTC+3. A deadline of 2026-12-26 01:00 does not include late, because 02:00 is not before 01:00. A deadline of 2026-12-26 01:30 does not include it either. The starter ignores the zone and compares the UTC timestamp with the deadline, so it wrongly includes late. Event morning is 2026-12-25 08:00 UTC. Event night is 2026-12-26 00:30 UTC. With full dates, morning is earlier. If both times are reduced to a clock time on one day, 00:30 sorts before 08:00, and the order is lost.'),
    EX('foren-ex-free', 'Two kinds of free space', 'think',
       '`mmls` shows unallocated sectors before the first partition. `fsstat` describes free clusters inside the file system. Are these the same free space?',
       'No. One is outside every partition. The other is inside the file system and not currently given to a file.',
       hints=['Name the layer each tool describes.', 'A partition gap is not a free cluster.'],
       starter='These two reports …',
       why='The two tools describe different layers.'),
    EX('foren-ex-reuse', 'A deleted name and unrelated bytes', 'think',
       '`fls` shows a deleted name. `icat` of that inode returns unrelated bytes. What happened?',
       'The name is still marked deleted, and the clusters or the MFT entry have been reused. The bytes are not the old file.',
       hints=['Deletion marks the entry. It does not freeze the bytes.', 'Ask what now owns the inode.'],
       starter='The deleted name means …',
       why='Deletion marks the entry. It does not freeze the clusters.'),
    EX('foren-ex-fat', 'A midnight FAT access time', 'think',
       'A FAT access time prints as midnight, and the modify time prints as noon. What does the Microsoft page say about FAT access time?',
       'Its resolution is one day, so it is really an access date.',
       hints=['Read the File Times page for FAT resolution.', 'A date is not a clock time of opening.'],
       starter='The midnight access time means …',
       why='A midnight access time is not evidence that the file was opened at midnight.'),
    EX('foren-ex-vol', 'The Volatility macOS warning', 'think',
       'The Volatility macOS tutorial shows a deprecation warning. Does that warning say Windows captures are unsupported?',
       'No. The warning is about macOS analysis. The parity announcement says Volatility 3 supports Windows and Linux.',
       hints=['Read which operating system the warning names.', 'A narrower notice is not a general shutdown.'],
       starter='The warning means …',
       why='The notice is narrower than “Volatility no longer works”.'),
    EX('foren-ex-copy', 'What this chapter adds after P01', 'think',
       'P01 already says to hash the files and work on a copy. What does this chapter add?',
       'The object is a disk image, and the reader then reads partitions, inodes or MFT entries, deleted names, timestamps and a memory capture. The hash and the copy stay the first two steps, in short.',
       hints=['P01 owns the working-copy rule.', 'Name the new objects, not a second SHA-256 lesson.'],
       starter='This chapter adds …',
       why='P01 owns the working-copy rule. This chapter owns the disk and the memory capture.'),
    CHECK('foren-check', 'Check your understanding',
          Q('Which tool lists partitions?',
            [('mmls', True), ('fsstat', False), ('icat', False)],
            'mmls displays the partition layout, including unallocated sectors.'),
          Q('Which tool describes the file system?',
            [('fsstat', True), ('mmls', False), ('mactime', False)],
            'fsstat displays file-system details at the partition offset.'),
          Q('What does icat need in order to copy a file out?',
            [('The inode number', True), ('The file name', False), ('The partition slot', False)],
            'icat copies by inode.'),
          Q('Where does NTFS keep an entry for every file?',
            [('In the MFT', True), ('In the FAT', False), ('In the change journal only', False)],
            'There is at least one MFT entry for every file, including the MFT itself.'),
          Q('Does NTFS store file times in UTC?',
            [('Yes', True), ('No, it stores local time', False)],
            'Microsoft’s File Times page says NTFS stores time values in UTC.'),
          Q('Does FAT store file times in UTC?',
            [('No. It stores local time', True), ('Yes', False)],
            'FAT stores times based on the local time of the computer.'),
          Q('Which Volatility plugin lists Windows processes?',
            [('windows.pslist', True), ('windows.hashdump', False), ('linux.pslist', False)],
            'windows.pslist lists processes. Windows plugins were NOT RUN on a book capture.'),
          Q('Is a full memory image shipped to the reader?',
            [('No. The captured plugin text is shipped when it exists', True), ('Yes, the full memory image', False)],
            'The memory image is not included. Captured plugin text is shipped when it exists.')),
    PROJECT('foren-project', 'What happened on this disk before the files were deleted?', 'intermediate', 90,
            ['The Sleuth Kit', 'NTFS', 'timeline', 'change journal'],
            P('Question: what happened on this disk before the files were deleted? Level intermediate. Time 90 minutes. Needs this chapter. The Sleuth Kit is the real tool. The offline route uses the captured listings and the in-page labs. The disk image `book.raw` is shipped. Unpack `book.raw.gz` if you downloaded the gzip file. The memory image is not included. The Linux process text is shipped. Windows Volatility plugins are NOT RUN.'),
            H3('Collect'),
            P('Download the project files from the last lab. Hash `book.raw` with `shasum -a 256` and compare the digest with `c33d526c165156d745a7ee87e76822c4fa26c8869e6909ceb8ee64681b58a9b0` in the case note. Work on a copy. If The Sleuth Kit is not installed, read the captured listings and say that the tools were not run.'),
            H3('Inspect'),
            P('Run `mmls`, then `fsstat` at offset 128, then `fls` and `fls -d`, then `icat` for inode 49, then `fls -o 128 -r -m /` and `mactime`. Read the change journal for the deletion times of `partial.txt` and `recover.txt`. Do not treat MFT times as a deletion clock. Read the captured Linux process list and process tree. Find parents by PPID. Windows plugins are NOT RUN.'),
            H3('Explain'),
            P('Say what was modified before the deletion, where the deletion time came from, which deleted files are still intact, and what the evidence does not show. `recover.txt` is fully recoverable. `partial.txt` is gone from the name list because entry 50 was reused, and its clusters were partly overwritten. If your own Mac is mentioned, say why TRIM, FileVault and APFS often prevent the same recovery.'),
            H3('Report'),
            P('The report holds the question, the hash, the timeline with full dates in the case zone, the recovered text or the reason it was not recovered, and the limits. Pass: the report does not say a deleted name proves the file was recovered; it names the zone; it does not claim the memory image was examined. Stretch: say whether any unallocated sectors outside the partition contain a file signature. Link [File Formats](#formats) for carving. Carving is not the main method.')),

    H2('Command reference', 'reference'),
    P('The cards below are for looking a command up. Options are also called flags; that word appears here once.'),
    H3('Read a disk image', 'ref-disk'),
    CMD('mmls', 'sec-forensics', 'mac', 'Display the partition layout of a disk image.', 'mmls IMAGE', [
        '`mmls` shows allocated volumes, metadata volumes, and unallocated sectors that belong to no volume.',
        '`-o` is the offset where the volume system starts. If `-b` is not given, the sector size comes from the image or 512 bytes is assumed.',
    ], flags=[
        ('-o OFFSET', 'sector where the volume system starts'),
        ('-b SIZE', 'device sector size in bytes'),
        ('-V', 'print the Sleuth Kit version'),
    ], examples=[], gotchas=['Unallocated sectors are not free clusters inside a file system.']),
    CMD('fsstat', 'sec-forensics', 'mac', 'Display file-system details.', 'fsstat -o OFFSET IMAGE', [
        '`-o` is the sector where the file system starts. On a partitioned disk that is the partition start sector, not sector 0.',
        'On NTFS, read the cluster size in CONTENT INFORMATION and the root directory in METADATA INFORMATION.',
    ], flags=[
        ('-o OFFSET', 'sector where the file system starts'),
        ('-f TYPE', 'file-system type, if autodetection is not wanted'),
    ], examples=[], gotchas=['A sector size is not a cluster size.']),
    CMD('fls', 'sec-forensics', 'mac', 'List file and folder names in a disk image.', 'fls -o OFFSET IMAGE', [
        'If no inode is given, the root inode is used: 5 on NTFS.',
        '`-d` lists deleted entries only. `-l` adds times. `-m` writes the body file for `mactime`.',
    ], flags=[
        ('-o OFFSET', 'file-system offset in sectors'),
        ('-d', 'deleted entries only'),
        ('-r', 'recurse into folders'),
        ('-l', 'long listing with times'),
        ('-m MOUNT', 'body-file format for mactime'),
    ], examples=[], gotchas=['A deleted name is not the file.']),
    CMD('icat', 'sec-forensics', 'mac', 'Copy a file out by inode.', 'icat -o OFFSET IMAGE INODE', [
        '`icat` needs the inode, not the name. `-r` uses recovery techniques if the file is deleted.',
    ], flags=[
        ('-o OFFSET', 'file-system offset in sectors'),
        ('-r', 'recover a deleted file if the entry still allows it'),
    ], examples=[], gotchas=['A reused entry returns the later file, not the old one.']),
    CMD('mactime', 'sec-forensics', 'mac', 'Build a timeline from a body file.', 'mactime -b body.txt -z ZONE', [
        '`-b` names the body file. `-z` sets the zone used to print times. `-d` writes comma-delimited rows.',
        'Set the case zone before you order events. Full dates stay on the rows.',
    ], flags=[
        ('-b FILE', 'body file from fls -m'),
        ('-z ZONE', 'zone used to print times'),
        ('-d', 'comma-delimited output'),
        ('-y', 'ISO 8601 dates; does not work with -z'),
    ], examples=[], gotchas=['A timeline in an unnamed zone is not an order of events.']),

    H2('See it for real', 'real'),
    P('The page uses captured listings so that it works offline. Here you run The Sleuth Kit on a copy of the book image, or you read the captured output. Homebrew’s formula is `sleuthkit`. The captured runs used Sleuth Kit 4.15.0. If the tools are not installed, use the captured files and say so in the report.'),
    SH('''
    brew install sleuthkit
    shasum -a 256 book.raw
    mmls book-copy.raw
    fsstat -o OFFSET book-copy.raw
    fls -o OFFSET book-copy.raw
    fls -o OFFSET -d book-copy.raw
    icat -o OFFSET book-copy.raw INODE
    fls -o OFFSET -r -m / book-copy.raw > body.txt
    mactime -b body.txt -d -z UTC
    '''),
    P('The offset, the inode and the recovered text come from the image. Take them from a run on a copy, or from the captured listings if the tools were not run. The Linux process list is the captured `linux.pslist` and `linux.pstree` text. COMM names in that text are truncated, as the plugin printed them. Copy the COMM field as printed. Do not paste Volatility progress lines as if they were process rows.'),
    P('Keep the copy in a folder of its own. Hash the shipped image, copy it, and hash the copy. Run `mmls` first and write down the partition start sector. Run `fsstat` at that offset and write down the cluster size and the root directory. Run `fls` and `fls -d`. For each deleted inode that `fls` still lists, run `icat` and keep the output. Run `fls -o 128 -r -m /` and `mactime` in the case zone. Read the journal listing for the delete records. Compare every digest with `SHA256SUMS`.'),
    P('If a command is not installed, do not invent its output. Open the captured file of the same name. Write in the report that the tool was not run. The captured files are real runs. `mmls.txt`, `fsstat.txt`, `fls.txt`, `fls-deleted.txt`, `body.txt`, `mactime.txt` and `icat-recover.txt` are the capture set named for this work. The other project files are further real runs on the same image, or case notes written from those runs.'),
    P('The Sleuth Kit formula also installs related tools, including `istat` and `usnjls`. `istat` is useful for allocation, sequence and resident size. `usnjls` prints journal records from the image. `usn-book-files.txt` is a journal extract of the book’s user files. Either listing can show the delete records. A reader who uses `usnjls` on a copy should still hash the copy first.'),
    P('There is no new Volatility run here. The shipped Linux process text is the capture. Read that text by PPID. COMM names in the capture are truncated. There is no Windows memory image. If you install Volatility and analyse a machine you own, that work is outside the shipped evidence. The project requires the disk image, the case note, the captured disk listings, the captured Linux process text, and the statement that the memory image is not included.'),

    H2('Key terms and what comes next', 'terms'),
    P('You can now hash a disk image, read a partition map, follow a name to an inode or an MFT entry, recover bytes by inode when the entry still allows it, read a timeline in one named zone, read a captured process list by PPID, and say what a deleted name does not prove. Next: [Defending Your Mac and Servers](#defend) puts detection and response to work on your own machines.'),
]

CHAPTER = chapter('forensics', 'Memory and Disk Forensics',
                  'Hash a disk image, read partitions, inodes and deleted names, and say what a timeline and a memory capture can still show.',
                  'sec-detect', 165,
                  ['Hash a disk image and work on a copy, without repeating the SHA-256 lesson',
                   'Read mmls and fsstat, and keep partition gaps separate from free clusters',
                   'Follow a name to an inode or an MFT entry, and copy bytes with icat by inode',
                   'Read a timeline in one named zone, and say where a deletion time comes from',
                   'Read a captured process list and a captured process tree, and find a parent by PPID',
                   'Say what a deleted name does not prove, and why TRIM, FileVault and APFS often prevent recovery on a modern Mac'],
                  blocks,
                  [('partition', 'a range of sectors assigned to a volume, as shown by a partition map'),
                   ('inode', 'the file-system record that holds a Unix file’s identity, size, times and pointers to its bytes'),
                   ('MFT', 'the NTFS master file table, with at least one entry for every file'),
                   ('unallocated', 'sectors that belong to no partition, or clusters inside a file system that are not currently given to a file, depending on the layer'),
                   ('change journal', 'the NTFS USN journal that records a description of a change and the name, including a deletion'),
                   ('resident', 'NTFS file bytes stored inside the MFT entry rather than in clusters'),
                   ('timeline', 'an ordered list of file activity in one named zone, with full dates')],
                  part='sec', file='1235',
                  needs=['files', 'formats', 'crypto-hashing'],
                  summary=[
                      'Hash the disk image and work on a copy. P01 already owns that rule; the object is now an image.',
                      'mmls reads the partition map, including sectors that belong to no partition. fsstat reads the file system at the partition offset.',
                      'A name points at an inode or an MFT entry. icat copies bytes by inode. A deleted name is not the file.',
                      'NTFS stores file times in UTC. FAT stores local time. A deletion time comes from a change-journal record, or from a stated window. MFT times are not a deletion clock.',
                      'The memory image is not included. The Linux process text is shipped. Windows Volatility plugins are NOT RUN.',
                  ])
