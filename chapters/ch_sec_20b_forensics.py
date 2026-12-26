from more import *

blocks = [
    P('[Detection: Notice in Time](#sec-detect) ended with a machine that is disconnected and left running, because memory is evidence. This chapter asks what that disk, and a memory capture, can still show after the alarm. It is not legal advice. NIST SP 800-86, August 2006, says the same of its own guide: it is not a step-by-step investigation manual. The work here uses a book image and captured tool output. It does not image a disk you do not own. It does not teach wiping, hiding files, or altering timestamps. `SetFileTime` can change times without changing content; that limit is named, and the call is not taught as a procedure.'),
    P('[Field Projects: How They Work](#itp-intro) and [P01: What Is Really on This USB Stick?](#itp-magic) already teach hashing a received file, working on a copy, and chain of custody. [Hashing and MACs](#crypto-hashing) is the home of what a hash promises. [Files, Folders & Permissions](#files) taught paths and permission bits. It did not teach inodes, the MFT, or deletion. [File Formats](#formats) is the home of signatures and of carving. This chapter links those homes and keeps hashing short. The new object is a disk image, and later a memory capture.'),
    CALLOUT('note', 'What this chapter will not do',
            'No second hashing lesson. No full memory image in the download. No password-hash plugin, and no printed password hashes. No claim that a deleted name means the file was recovered. No invented tool output. Windows Volatility plugins are NOT RUN.'),

    H2('What the disk still holds', 'opening'),
    P('A disk is not one pile of files. At the outside is a partition map: which sectors belong to a volume, and which sectors belong to none. Inside a volume is a file system. Unix calls a folder a directory; this chapter uses folder in prose, and keeps directory where a tool, a standard name, or a command does. The file system keeps a record for each file. On Unix that record is an inode. On NTFS it is an MFT entry, a row in the master file table. The record points at the bytes, or holds small bytes itself. A name in a folder is a pointer to that record. The name is not the file.'),
    ASCII('''
      disk
        partition map: allocated volumes, and sectors that belong to none
        volume
          file system
            folder names  ->  inode or MFT entry  ->  clusters, or resident bytes
      the card is not the book
    '''),
    P('The partition table is the map of the disk. The inode or the MFT entry is the library card. The clusters are the shelves. A deleted card can remain after the book has been taken, and a card can remain after the shelves have been reused. Say once that the card is not the book. The rest of the chapter is the habit of reading the map, then the card, then the shelves, and of saying which of those three still agrees.'),
    P('The reader’s machine is a Mac. Real tools are taught: The Sleuth Kit for the disk, and Volatility 3 for a memory capture. The taught path can use captured tool output, because the page works offline. The commands are still the commands. A full memory image is not shipped. Shipping a memory image would be large, and a test machine’s memory can hold secrets. Captured plugin text is the memory evidence, when that text exists.'),
    P('An investigation starts from a question, not from a tool. The question in the project is what happened on this disk before the files were deleted. That question already assumes three limits. The disk is a copy, not the original. The copy has a hash. The times on the disk are useless until the zone is named. A reader who jumps to a deleted name, and stops there, has not answered the question. The name is one fact. The entry, the bytes, the journal and the timeline are other facts. They can disagree. The report has to say which fact came from which source.'),
    P('The opening picture is a disk with a gap before the first partition, a card for each file, and shelves of clusters. The gap is unallocated at the partition layer. A free cluster inside the file system is a different gap. The card can survive after the name is marked deleted. The shelves can be given to a new file while the old card still exists. Those four sentences are the whole map. The sections that follow make each sentence operational: which tool prints which layer, which number is an offset, which number is an inode, and which timestamp is allowed to be called a deletion time.'),
    P('This chapter sits after detection because detection ends with a live machine. Memory holds the process list that a disk listing cannot reconstruct after a shutdown. Disk holds the names, the deleted names, and the times that memory may already have lost. The two sources answer different questions. A process list says what was running. A disk listing says what names the file system still records. Neither source, by itself, names the person who pressed delete. The chapter keeps that limit in view from the first paragraph to the project report.'),
    TABLE(['Layer', 'What it stores', 'What it does not store'], [
        ['Partition map', 'which sectors belong to a volume, and which belong to none', 'file names, file times, file bytes'],
        ['File system', 'names, records, allocation, file times', 'a universal deletion clock on every file system'],
        ['Inode or MFT entry', 'size, times, allocation, pointers or resident bytes', 'who deleted the file, or why'],
        ['Clusters or resident bytes', 'the content the record still describes', 'proof that the content is the old file, if the record was reused'],
        ['Change journal', 'a description of a change, the name, and a UTC timestamp, if the record still exists', 'enough information to reverse the change'],
        ['Memory capture', 'processes and other volatile state, if a capture exists', 'a substitute for the disk, or a licence to print password hashes'],
    ]),
    P('The table is the reading order. Start at the partition map, because every later tool needs the offset. Then read the file-system details, because every later tool needs the cluster size and the root record. Then list names, including deleted names. Then copy bytes by record number. Then build a timeline in one zone. Then read the journal for a deletion time. Memory comes after the disk in this chapter, because a process list answers a different question from a file listing. The order of the evidence in a real case can differ. The order of the reading does not: a later listing is unreadable if the offset was wrong.'),

    H2('Hash and working copy', 'hash'),
    P('P01 already said to hash the received files and to work on a copy. [Field Projects: How They Work](#itp-intro) already said that chain of custody is the record of who had the evidence, when, and what they did with it. [Hashing and MACs](#crypto-hashing) already said that a hash proves integrity, not origin. This chapter adds one change of object. The file being hashed is now a disk image. Later it would be a memory capture. Hash the image with `shasum -a 256`. Write the digest in the case note. Work on a copy of the image. Do not open the original with a tool that writes.'),
    P('That is the whole hashing section. The tools that follow read the copy. If a digest of the copy differs from the case note, stop. A later listing is then a listing of a different disk.'),
    P('A disk image is a file. It can be copied, hashed and renamed like any other file. The difference is size and consequence. A wrong byte in a text file is a wrong sentence. A wrong byte in a disk image can move a partition boundary, change a timestamp, or replace a recovered file. That is why the hash comes first, and why the original stays closed. `shasum -a 256 IMAGE` prints a digest and a file name. The case note stores the digest. The reader stores the same digest after the download. If the two digests differ, the download is not the book image.'),
    P('Working on a copy is not a ritual. The Sleuth Kit tools used here are readers, and a reader can still be pointed at the wrong path. A later command that writes a body file writes a new text file. It should write that text file beside the copy, not onto the image. The project asks for the hash of the shipped image, then for work on a copy. The offline route hashes the downloaded image as well. A report that never names the hash has not shown that the listings belong to the image in the case note.'),
    P('Chain of custody, from the Field Projects introduction, is the record of who had the evidence, when, and what they did with it. For this chapter the record can be short: downloaded at this time, hash matched, copy made, tools run or not run. The short record still matters. A recovered string with no hash is a string from an unnamed file. [Hashing and MACs](#crypto-hashing) remains the home of preimage resistance and of what a digest promises. This section does not repeat that lesson. It only moves the lesson onto the image.'),
    P('The memory capture, when one exists, is hashed by the same rule. This build does not ship a memory image, so there is no memory-image hash to record. The project files include `MEMORY.txt`, which states that the memory image is not included. A report that says the memory image was examined, when only a statement of absence was read, is a false report.'),

    H2('Partitions, mmls and fsstat', 'partitions'),
    P('`mmls` displays the partition layout of a disk image. It shows allocated volumes, metadata such as the partition table itself, and unallocated ranges: sectors that belong to no volume. Those unallocated sectors can be searched. They are not free clusters inside a file system. `-o` is the offset where the volume system starts. If `-b` is not given, the sector size comes from the image, or 512 bytes is assumed. The Sleuth Kit manual for `mmls` is the source of those options. Homebrew’s `sleuthkit` formula, read on 26 December 2026, lists stable 4.15.0. That version is likely to change. A run of `mmls -V` on the writing machine printed `The Sleuth Kit ver 4.15.0`.'),
    P('The file system does not start at sector 0 of a partitioned disk. It starts at the start sector of the partition that holds it. Giving `fsstat` offset 0 asks the tool to treat the partition table as a file system. On the book image that call printed `Cannot determine file system type`. The partition map is the place that tells you the offset. The unallocated range before the first partition is not that offset.'),
    P('`fsstat` displays file-system details. At a minimum it gives the range of inode numbers and of blocks or clusters. `-o` is the sector where the file system starts. On NTFS the listing has a METADATA INFORMATION section and a CONTENT INFORMATION section. The root directory number sits in the metadata section. The cluster size sits in the content section. A sector size is not a cluster size. Using 512 as the cluster size because sectors are 512 bytes is the failure this section is written to prevent.'),
    SH('''
    mmls book-copy.raw
    fsstat -o OFFSET book-copy.raw
    '''),
    P('The first lab asks for the start sector of the file system on the book image. Read the captured rows in the lab. The check stays closed until you answer. Choosing the unallocated range as the file system fails. The second lab asks for the cluster size and the root directory from the captured `fsstat` listing in that lab. Read CONTENT INFORMATION and METADATA INFORMATION. The check stays closed until you answer. The numbers belong to the capture, not to a copied research image.'),
    WIDGET('forenmmls', id='foren-mmls', title='Read the partition map',
           about='Answer with the start sector of the file system. Choosing the unallocated range fails. The check stays closed until you answer.'),
    WIDGET('forenfsstat', id='foren-fsstat', title='Read fsstat',
           about='Take the cluster size from CONTENT INFORMATION and the root directory from METADATA INFORMATION. The captured listing is the evidence. The check stays closed until you answer.'),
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
    P('A cluster of 4096 bytes holds eight 512-byte sectors. That arithmetic is the reason a sector size must not be typed into a cluster field. The book image’s own `fsstat` listing is the capture. The lab is where you read it.'),
    P('Read an `mmls` listing as a table, not as a paragraph. The slot column numbers the rows. The start and end columns are sector numbers. The length column is a count of sectors. The description column says whether the row is metadata, unallocated space, or a volume. A DOS partition table is one volume system that `mmls` can display. The tool can also show other volume systems. The book image uses a DOS partition table. The first data row after the metadata is often unallocated space before the first partition. That row is real disk. It is not the file system. Searching it is a stretch task. Using its start sector as the `fsstat` offset is a mistake.'),
    P('The partition that holds the file system has a type description. On a Windows disk that description often says NTFS. The start sector of that row is the offset every later Sleuth Kit command needs. Write the offset down. `fsstat -o OFFSET`, `fls -o OFFSET`, `icat -o OFFSET` and `fls -o OFFSET -m` all take the same number. A reader who changes the offset between commands is reading two different places on the disk and calling them one file system.'),
    P('`mmls` can also show unallocated space after the last partition. That trailing range is again outside the file system. The book image has such a range. The captured listing is the evidence. The chapter does not paste that listing before the lab, because the lab is where the reader reads the rows. After the lab, the captured file `mmls.txt` is the same listing. A second run of `mmls` on the writing machine, with Sleuth Kit 4.15.0, printed a trailing unallocated row whose end sector differed by one from the stored capture. The stored capture remains the shipped listing. The partition start sector, the unallocated range before the first partition, and the NTFS description matched on both runs.'),
    P('`fsstat` output is file-system specific. On NTFS it prints a volume name, a version string, the first cluster of the MFT, the size of MFT entries, the range of record numbers, and the root directory. Those lines sit under METADATA INFORMATION. It also prints the sector size, the cluster size, and the cluster and sector ranges of the volume. Those lines sit under CONTENT INFORMATION. The lab asks for two numbers from two sections, so that a reader cannot take both numbers from the first screen of figures. The sector size will tempt a hurried reader. The cluster size is the number the file system uses for allocation.'),
    P('If `fsstat` cannot determine the file-system type, the offset is wrong, or the bytes at that offset are not a file system the tool recognises. That failure is useful. It is the result of giving offset 0 on the book image. The fix is not a different guess. The fix is to return to `mmls` and take the start sector of the partition. The Sleuth Kit manual for `fsstat` states that `-o` is the sector offset where the file system starts. The manual for `mmls` states that the tool shows which sectors are not being used, so that those sectors can be searched. Those two sentences are the whole of the partition section. The labs make the reader apply them to the book image.'),
    P('Sector numbers in `mmls` are counted from the start of the image, unless `-o` was given to `mmls` itself. The book image starts at sector 0 of the image. The partition start is therefore also an offset into the image. A split image, or an image taken from the middle of a larger disk, would need the extra offset. The book image is one raw file. The commands in See it for real assume that one file.'),
    P('The volume name printed by `fsstat` is a label, not a proof of origin. A copied image can keep the label of the machine that formatted it. The hash is the proof that the bytes are the shipped bytes. The label is a convenience when two images sit in the same folder. The project report names the hash first and the volume name second, if the volume name is mentioned at all.'),
    P('A partition table can be wrong in ways a file listing will not show. A volume can start later than a hurried reader expects. Unallocated sectors can sit before the first volume, after the last volume, or in a gap between volumes. Hidden data, if it exists, is often looked for in those gaps. This chapter does not hunt for hidden data as a main method. It does insist that the gaps are visible, because `mmls` prints them and a file-system tool does not. A reader who never runs `mmls` never sees the gap, and then treats sector 0 as the start of the files.'),
    P('The length column is useful when a reader extracts a partition with `dd` or a similar copier. This chapter does not require extraction. The later tools can read the whole image with `-o`. Extraction is a convenience for other tools. If a reader extracts, the extracted file is a new exhibit. It needs its own hash. The original image hash stays in the case note. Mixing the two hashes is a custody error.'),
    P('`mmls -V` prints the Sleuth Kit version. Record the version in the notes if the tools were run. A later version can change a printed end sector by one, as the writing machine’s recheck of the trailing unallocated row showed. The shipped capture is the listing the labs use. A reader whose own `mmls` differs in a trailing end sector should say so, and should not silently edit the shipped listing. The partition start sector is the number the rest of the work depends on. That number matched on the stored capture and on the recheck.'),
    P('`fsstat` also prints attribute definitions for NTFS. Those lines name `$STANDARD_INFORMATION`, `$FILE_NAME`, `$DATA` and the other attributes. The reader does not need to memorise the type numbers. The reader does need to know that times, names and data are attributes of one entry. The later `istat` listing is easier to read after that. The lab does not ask for an attribute type number. It asks for the cluster size and the root directory, from the two sections named above.'),
    P('The first two labs keep the check closed until the reader answers. That is deliberate. The listing is the evidence. The answer is a reading of the evidence, not a number copied from the paragraph above the lab. After the check, the reader can see whether the typed number matches the capture. A wrong first answer is useful. It shows which column or which section was misread.'),

    H2('Inodes and the MFT', 'inode'),
    P('POSIX.1-2024, in `sys/stat.h`, identifies a file by the device and the file serial number, `st_ino`. The inode also holds mode, link count, owner, size, and the access, modification and status-change times. An inode number can be reused after the last link is removed. [Files, Folders & Permissions](#files) owns ordinary permission bits. This chapter uses the inode as the place the file system keeps the file’s record.'),
    P('NTFS has a master file table. There is at least one MFT entry for every file, including the MFT itself. Size, times, permissions and data are stored in the entry or in space the entry describes. A small file can be resident: its bytes sit inside the MFT entry, and `istat` then prints `Resident` for `$DATA`. A larger file is non-resident: the entry describes clusters. When a file is deleted, its MFT entry is marked free and may be reused. Microsoft’s MFT page says that. It does not say the old bytes are cleared.'),
    P('`fls` lists file and folder names. If no inode is given, the root inode is used: 5 on NTFS, 2 on Ext3. This image has no POSIX hard-link pair of ordinary user files. The lab uses the captured mapping, so that the name is not treated as enough.'),
    P('The inode lab has three steps: the name, the inode, then the bytes. Opening the name without the inode is not enough when two names share one entry. Looking up bytes by name after the name has been deleted is the other failure. The mapping is the book image’s captured `fls` listing in the lab. The check stays closed until you answer.'),
    WIDGET('foreninode', id='foren-inode', title='From name to inode to bytes',
           about='Choose a name, step to the inode, then to the bytes. Say whether $BadClus and $BadClus:$Bad are one file or two. The check stays closed until you answer.'),
    P('`istat` prints whether an NTFS entry is allocated, the sequence number, and the file times. On the book image, `keep.txt` and `reuse.txt` printed `Allocated File`. `note.txt` printed `Not Allocated File`. Those three user files are resident: `istat` printed `Resident` and a small `$DATA` size. Resident bytes are recovered from the entry. They are not a cluster story. The cluster story still matters for non-resident files, and Lab 7 practises that rule on a simplified map of eight clusters.'),
    P('An inode number is a record number, not a path. Two paths can name one record. One path can later name a different record, if the old record was freed and the number was reused. That is why `icat` takes the number. A path is a convenience for a living file system. After deletion, the path may be gone, marked deleted, or reused. The record number is what the listing still printed beside the name. The lab’s three steps force that distinction: first the name, then the number, then the bytes.'),
    P('POSIX `st_ino` is the file serial number on a Unix file system. NTFS uses MFT entry numbers for the same job in these tools. The Sleuth Kit prints both as the number beside the name. A reader coming from [Files, Folders & Permissions](#files) already knows `ls -l` and the permission bits. Those bits live on the record. This chapter does not reteach `chmod`. It asks the reader to treat the record as the object that `fls`, `istat` and `icat` share.'),
    P('NTFS stores more than one attribute in one MFT entry. `$STANDARD_INFORMATION` holds one set of times. `$FILE_NAME` holds a name and another set of times. `$DATA` holds the content, or describes the clusters that hold the content. A listing from `fls` can show the unnamed `$DATA` stream as the ordinary file name, and can show a named stream as `name:stream`. The book image’s captured `fls` listing includes system names of that form. `$BadClus` and `$BadClus:$Bad` are two of those names, and they share one entry. The inode lab uses that captured pair. It does not invent a hard-link pair that the image does not have.'),
    P('The sequence number on an NTFS entry rises when the entry is reused. `istat` prints Entry and Sequence. A journal record also prints the entry and the sequence. If a later file reuses the entry, the sequence in the journal create record of the new file is higher than the sequence in the delete record of the old file. That is how a reused entry can be recognised even when `fls` no longer lists the old name. The book image shows that pattern for one deleted user name. The journal listing is a project file. The lab for recovery asks the reader to notice that the reused inode now returns a later file.'),
    P('Resident content has a size small enough to sit in the MFT entry. The exact maximum depends on what else the entry holds. The reader does not need that maximum. The reader needs the `Resident` line from `istat`, and the result of `icat`. On the book image, `icat` of the allocated user files and of the deleted user file that `fls` still lists returned short text ending in a Windows line break. Those bytes are project files. The chapter does not paste the recovered text before the recovery lab.'),
    P('A non-resident file would show cluster runs in `istat`. The book image’s three user files do not. A teaching example that pretended they occupied clusters would be false. The cluster rule is still taught, because a real disk is full of non-resident files, and because deletion plus reuse is easiest to see on a cluster map. Lab 7 is labelled as a simplified model of eight clusters. It is not a dump of the book image’s allocation bitmap.'),
    P('The root directory on NTFS is record 5, as the `fls` manual says. The lab for `fsstat` asks the reader to take that number from the captured listing, not from memory of this sentence. The number is a standard default. The capture is still the evidence for this image. `fls` with no inode argument lists that root. A recursive listing walks allocated folders. The captured `fls.txt` is a recursive listing. The captured `fls-deleted.txt` is the deleted-only listing. Both files ship with the project.'),
    P('`$OrphanFiles` is a Sleuth Kit construction, not a folder the user created. It appears so that records with no remaining name can still be listed. The book image’s captured listing includes that virtual name. A report should not treat it as a user folder. System names that begin with `$` are NTFS metadata files. They matter when the question is about the journal, the MFT or the bitmap. They are not the user files in the case question. The project still lists them, because a recursive listing of the root includes them, and a reader who hides them without saying so has edited the evidence.'),
    P('Link count is part of the Unix inode story. A file with two names has a link count of two. Removing one name leaves the file. Removing the last name frees the inode for reuse. NTFS has its own hard links and its own named streams. The Sleuth Kit listing is the practical view: look at the record number, not at the spelling of the name. The inode lab asks the reader to say that two captured names with one record number are one file. A reader who counts names and reports two files has skipped the record.'),
    P('`istat` is not required for the labs, and it is useful for the project. It prints Allocated File or Not Allocated File. It prints the sequence. It prints the four NTFS times. It prints whether `$DATA` is resident. The project files include `istat` listings for the three user records. A report that says a file is allocated, when `istat` says Not Allocated File, has not read the record. A report that says a deleted file’s MFT times are the deletion time has used the wrong clock.'),
    P('The MFT itself is a file. `fsstat` prints the first cluster of the MFT and the size of each entry. Those figures explain why an entry can hold resident bytes: the entry has a fixed size, and small content can fit. They also explain why a deleted entry can remain on disk after the name is marked free. Microsoft’s MFT page says deleted entries are marked free and may be reused, and that the disk space of those entries is not given back in the sense of shrinking the MFT. The old entry can therefore still be read until reuse. That is the recovery window for a resident deleted file.'),
    P('The inode section’s lab is a step-through. Reduced motion uses the Step button. The first step shows the name. The second step is the record number. The third step is the bytes, when the lab has bytes for that name. System stream names stop at the shared entry, because the lab’s job is the shared number, not a dump of `$BadClus`. The captured `fls` listing in the lab is the evidence. The check stays closed until the reader answers.'),

    H2('Allocated and unallocated space', 'space'),
    P('Two layers, and they are different. `mmls` can show sectors that belong to no partition. Those sectors are unallocated at the partition layer. Inside a file system, a cluster is allocated to a file or free. Deleting a file can leave the bytes in place after the folder entry is marked deleted, until the clusters are reused. Unallocated sectors outside every partition are not the same free space as free clusters inside the file system.'),
    P('`fls` lists names, and can show recently deleted names. `-d` shows deleted entries only. `-o` is the file-system offset. Recovery of a deleted entry varies by system. `icat` copies a file to standard output by inode. `-r` uses recovery techniques if the file is deleted. `-o` is the file-system offset. `icat` needs the inode, not the name.'),
    P('On the book image, `fls` and `fls -d` do not tell the same story as the change journal. Read both listings in the recover lab. Then copy bytes by inode. `icat` does not always recover a deleted NTFS file. Recovery depends on whether the entry, or the clusters, still belong to that file.'),
    P('The recover lab asks you to pass an inode to a model of `icat`. Passing a file name fails. Read the captured listings in the lab, then run the model. The check stays closed until you answer. Do not conclude that a deleted name means the bytes are gone, and do not conclude that a deleted name means the bytes are intact.'),
    WIDGET('forenicat', id='foren-icat', title='List and recover',
           about='fls lists names, fls -d lists deleted names, and icat copies bytes by inode. A file name is not an icat argument. The check stays closed until you run the model.'),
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
        39: {"text": "allocated file", "reused": False},
        40: {"text": "later file", "reused": True},
        41: {"text": "deleted entry still present", "reused": False},
    }
    print(recover("note.txt", listing))
    print(recover(41, listing))
    print(recover(40, listing))
    ''', out='''
    icat needs the inode
    deleted entry still present
    entry reused
    '''),
    P('The runnable uses teaching labels, not the captured file text. The lab uses the captured `icat` output. FAT remains a secondary example. On a FAT research image, deletion replaced the first character of the name. That is a FAT fact from that image. It is not a rule for every file system, and it is not the book image.'),
    P('Allocated space is space the current file system has given to a living record. Unallocated space, inside the file system, is space the current file system has not given to a living record. A deleted record can still describe bytes that now sit in unallocated space. Those bytes remain readable until something else is written there. That is the recovery window. It is a window, not a promise. The next allocation can close it. On the book image the more visible reuse is the MFT entry itself: a later file took the record number of an earlier deleted file. `fls` then lists the later name. `fls -d` does not list the earlier name. The journal still lists the earlier name and the delete.'),
    P('`fls` without `-d` lists allocated names and, on this NTFS image, also shows a deleted name that still has a record. The exact set of deleted names that `fls` can still show depends on the file system and on what has been reused. The captured listings are the authority for this image. A reader who runs `fls` on a copy should keep both the ordinary listing and the `-d` listing. The difference between those two listings is part of the report.'),
    P('`icat` writes bytes to standard output. Redirect them to a file if you want to hash them. Do not redirect them onto the image. For a deleted entry, `-r` asks the tool to use recovery techniques. On the book image, `icat` of the deleted entry that `fls` still lists returned the same bytes with and without `-r`. That result is a fact of this image, not a rule that `-r` never matters. A report can say that both calls returned the same text. It should not say that `-r` is unnecessary on every deleted NTFS file.'),
    P('If `icat` returns text that belongs to a different living file, the record number has been reused. The old name may still exist in the journal, or in a deleted listing, or nowhere in `fls`. The bytes now belong to the living file. Calling those bytes a recovery of the old file is the mistake the reuse exercise names. The recover lab includes that reused record number so that the reader can see the later text. The later text is not the old file.'),
    P('A name passed to `icat` is not an inode. The tool expects a number. The lab rejects a name. The same rejection happens at a real terminal, with an error rather than a teaching sentence. The reader who has just used `fls` already has the number. Copying the number is the careful path. Typing the name is the hurried path.'),
    P('Unallocated sectors outside the partition can still hold old bytes from before the disk was partitioned, or from a tool that wrote outside the volume. The stretch task asks whether those sectors contain a file signature. [File Formats](#formats) owns carving. This chapter does not make carving the main method. A signature in a gap is a lead. It is not a recovered file with a name, an inode and a timeline. The project report can mention the stretch result separately from the NTFS recovery result.'),
    P('The two layers of free space also fail in different ways. A partition gap is found by `mmls` and searched as raw sectors. A free cluster is found by the file system’s allocation information and searched as part of the volume. `fsstat` describes the volume. It does not list the partition gaps. `mmls` lists the partition gaps. It does not list free clusters. Thinking exercise `foren-ex-free` asks the reader to keep those two reports apart. Labs 4 and 7 practise the file-system layer. Lab 1 practises the partition layer.'),
    P('Slack space is the unused tail of a cluster after the end of a file. `icat -s` can include slack. This chapter does not make slack the recovery method. The book image’s user files are resident, so they have no cluster slack. A report that talks about slack on those files would be describing a structure the entries do not use. The `istat` listings in the project files show `Resident` and the `$DATA` size. Read those listings before writing a cluster story about these particular files.'),
    P('The recover lab has two listings: the ordinary `fls` listing and the deleted-only listing. The reader can switch between them. The deleted-only listing is short on this image. That shortness is itself evidence. A disk that once held more user names can show only the deleted names whose records still look deleted. A name that was deleted and whose record was reused will not appear there. The journal is then the place that still holds the old name. The recover lab’s reused inode is the practical form of that sentence.'),
    P('Keep recovered bytes in a file and hash them if the report depends on them. The project files already include the captured `icat` output for the allocated user files and for the deleted user file that `fls` still lists. A reader who runs `icat` on a copy should get the same bytes. If the bytes differ, the copy is not the shipped image, or the wrong inode was used. The hash of the image comes first. The hash of a recovered file is a second, smaller check.'),
    P('Do not carve as a substitute for `icat` when `fls` still lists the inode. Carving searches for signatures. It does not know the name, the inode or the times. A carved blob can be the right bytes with none of the metadata. The project’s main path is metadata first: name, inode, `icat`, times, journal. Carving is the stretch task for unallocated sectors outside the partition, and it links to [File Formats](#formats).'),
    P('A reused cluster and a reused MFT entry are two forms of the same idea. Something new now owns the place the old file used. The old name may still be visible, or it may not. The bytes, if they come back at all, belong to the new owner. The recover lab and the reuse lab both fail the reader who stops at the deleted name. The first lab uses the book image’s inodes. The second lab uses a cluster map. Together they cover resident reuse and cluster reuse.'),

    H2('Timestamps and mactime', 'time'),
    P('[Detection: Notice in Time](#sec-detect) already said to set the clocks. If two machines disagree, cause and effect swap. A timeline without a known zone is not an order of events. NTFS stores file times in UTC. FAT stores times in the local time of the computer. Microsoft’s File Times page is the source. A FAT create time has a resolution of 10 milliseconds, a write time 2 seconds, and an access time 1 day, so a FAT access time is really an access date. NTFS can delay a last-access update by up to one hour. The only guarantee is that the time is correct when the handle that made the change is closed.'),
    P('`fls -l` prints modified, accessed, changed and created times, then size, uid and gid. `-z` sets the time zone of the original system. `-s` applies a clock skew. `fls -m` writes the body file that `mactime` reads. `mactime -b` builds the timeline. `-z` is the zone used to print the times. `-y` prints ISO 8601 dates. The Sleuth Kit manual says `-z` does not work with `-y`. A captured `mactime` listing of the book image was printed in UTC. A second captured listing was printed in America/New_York. The same stamps then show a different local hour. Full dates stay on the rows. Wrapping times into one day loses the order.'),
    P('On this NTFS image the MFT times are file times. They are not a deletion clock. `istat` of the deleted entry printed Created, File Modified, MFT Modified and Accessed. It did not print a deletion time. The deletion time comes from the change journal, which the next sections read. If a journal no longer holds the delete, the case note states the deletion window. The MFT times are still not that clock.'),
    P('The timeline lab uses the two captured `mactime` listings. Set the case zone before you order events. Ordering events from two zones without setting the case zone fails. The timeline for the chosen zone appears in the lab. The check stays closed until you answer. Reduced motion uses the Step button.'),
    WIDGET('forenmactime', id='foren-mactime', title='Build the timeline',
           about='Choose the zone, then order two events. An unset zone is refused. The check stays closed until you answer.'),
    SH('''
    fls -o OFFSET -m / book-copy.raw > body.txt
    mactime -b body.txt -d -z UTC
    mactime -b body.txt -d -z America/New_York
    '''),
    P('The commands above are the real tools. The lab displays the captured listings. If you use the offline route, the report says the tools were not run.'),
    P('A body file is an intermediate text file. `fls -m /` writes one line per name, with the inode, the mode, the size and the four times as Unix timestamps. `mactime -b` reads those lines and prints a timeline. The shipped `body.txt` is the captured body file of the book image. The shipped `mactime.txt` is the captured UTC timeline. The shipped `mactime-america-new-york.txt` is the same body file printed in America/New_York. The two timelines describe the same events. The printed hours differ. A reader who copies an hour from one listing into a report written in the other zone has changed the evidence.'),
    P('`fls -l` prints times in a zone as well. On the writing machine, a run of `fls -l` printed Pacific times, because that was the machine’s zone. Those Pacific printings are not the case zone. The case note names UTC. NTFS stores UTC. The captured `mactime.txt` matches UTC. A local `fls -l` run on a Mac in another zone will print other hours for the same NTFS stamps. That is a display choice. It is not a change in the image. The project asks for the case zone, not for the reader’s laptop zone.'),
    P('FAT’s local-time rule matters when a timeline mixes a FAT volume and an NTFS volume. The FAT stamps are local to the computer that wrote them. The NTFS stamps are UTC. Putting both printings into one list without converting them invents an order. The book image is NTFS. The FAT rule is still taught, because the thinking exercise asks about a FAT access date, and because a reader will meet FAT on removable media. The chapter does not ship a FAT image. If a FAT image were shipped, `istat` of a deleted entry would still show no deletion time.'),
    P('NTFS last-access time can lag by up to one hour. A timeline that treats every access stamp as the exact second of a read will over-claim. The Microsoft page’s guarantee is narrower: the time is correctly reflected when the handle that made the change is closed. The book image’s user-file stamps fall within a few seconds of each other. The report can order those stamps. It should still say that NTFS access time is not a precise open clock.'),
    P('`SetFileTime` can change times without changing content. This chapter names that limit and does not teach the call. A timeline is evidence of the times the file system currently stores. It is not proof that nobody altered those times. The case note’s deletion time comes from the journal, which is a different record. If the journal and the MFT disagree, the report says so. It does not silently prefer the MFT modify time as the deletion time.'),
    P('Full dates matter when events cross midnight. Exercise `foren-ex-zone` uses a UTC stamp that becomes the next date after a positive offset. Dropping the date and comparing clock times would reverse some orders. The labs keep full dates on the captured rows. The project report keeps full dates as well. A row that says only `05:49` is not enough when the case spans more than one day, and it is not enough even on a short case, because the zone conversion can move the date.'),
    P('The timeline lab shows a short extract of the captured user-file rows, not the whole system timeline. The full captured files ship with the project. The lab’s job is the zone and the order, not a tour of every `$MFT` row. After the lab, the reader can open `mactime.txt` and see the system files that share the format time of the volume. Those system rows are real. They are not the case question. The case question is about the user files and the deletion.'),
    P('`mactime -z` does not work with `-y`, according to the Sleuth Kit manual. A reader who wants ISO 8601 dates and a named zone has to choose, or convert afterwards. The shipped UTC listing uses the ordinary `mactime` date form, not `-y`. A second run on the writing machine with `-d -y -z UTC` printed ISO dates ending in `Z` for the same user-file rows. Both printings describe UTC. The shipped file is the capture named in the task, `mactime.txt`.'),
    P('The body file’s timestamps are Unix seconds. They are not local printings. `mactime` converts them for display. That is why the same `body.txt` can produce a UTC listing and a New York listing. The image did not change. The display zone changed. The lab’s two zones exist to make that conversion visible. A reader who treats the New York hour as a second event has invented an event.'),
    P('System files on a freshly formatted volume often share one format time. The book image’s timeline shows many system names at the first stamp. Those rows tell you when the volume was populated with metadata. They do not answer the case question. The user-file rows come later, within a few seconds. The report can mention the format stamp as context. It should not bury the user-file order under a list of every `$` name.'),
    P('A deleted name in `mactime` is marked deleted in the file-name column. The times on that row are still file times. The deleted mark is not a deletion time. The note’s modify row and the note’s earlier create row can both appear. The later modify is the last file-time change before the journal’s delete. The case lab asks for that last modify. The timeline section’s lab asks the reader to order the modify before the later new file, in the case zone.'),
    P('Clock skew is a different problem from zone. `fls -s` applies a skew in seconds if the original clock was wrong. The book image’s case note does not describe a skew. The reader should not invent one. If two sources disagree by hours, check the zone first. If they disagree by a few seconds, check whether one source is a journal timestamp with fractions and the other is a rounded file time. The report can keep both, with their sources named.'),

    H2('Memory analysis', 'memory'),
    P('Memory is evidence because a running machine holds processes, open files and network state that a disk listing does not. Volatility 3 reads a memory capture. The Windows tutorial command shape is `python3 vol.py -f IMAGE windows.pslist`. `windows.pslist` lists processes. `windows.pstree` shows parent and child. The Linux tutorial names `linux.pslist`, `linux.pstree` and `linux.bash`. Linux symbol tables are needed for that exact kernel. The Windows tutorial also demonstrates `windows.hashdump`. This chapter does not teach that plugin, and it does not print password hashes.'),
    P('The Volatility 3 2.28.2 macOS tutorial, read on 26 December 2026, warns that macOS analysis support is no longer actively maintained. Existing macOS plugins remain available but may not receive future updates. That warning is about macOS. It does not say Windows captures are unsupported. The parity announcement said Volatility 3 supports Windows and Linux. ARM support for Linux and Windows was described as in development in May 2025. This chapter does not claim that ARM Windows or ARM Linux images work.'),
    P('A process list and a process tree answer different questions. The parent is the PPID in the captured text, not the nearest name above it. A process whose parent is missing from the list is marked as having no listed parent. Two processes can share a name. Looking up a parent by name then fails. The previous row is not the parent.'),
    P('The Linux capture used Volatility 3 Framework 2.28.2. The kernel banner names `6.8.0-149-generic`. The captured `linux.pslist` and `linux.pstree` text is the process evidence. COMM names in that output are truncated, as the plugin printed them. The captured text is used as written. The memory image itself is not included in the download. `MEMORY.txt` in the project files says the same.'),
    P('Installing Volatility on a Mac was not checked for this chapter. The install method stays untested. The version 2.28.2 is likely to change. The taught path is to read the captured plugin text. The in-page lab displays that text after you answer. It is not Volatility.'),
    P('Volatility does not acquire memory. A capture is made by another tool, on a machine the investigator is allowed to examine. The Windows tutorial names WinPmem and FTK Imager as examples. The Linux tutorial names AVML as an example. This chapter does not acquire memory from a machine the reader does not own. The book path was a small Linux virtual machine, a dump of its memory, and plugin text for that exact kernel. Only the plugin text ships.'),
    P('Linux plugins need a symbol table for the kernel that was captured. The Linux tutorial points to pre-generated tables and to a procedure for creating a table. A table for a different kernel is the wrong table. The chapter does not paste a symbol recipe as if the reader had to rebuild one. The shipped text is the successful plugin output for kernel `6.8.0-149-generic`.'),
    P('Windows plugins are NOT RUN. No Windows memory image was captured. The chapter still names `windows.pslist` and `windows.pstree`, because the checkpoint asks which plugin lists Windows processes, and because a reader should know the command shape. Naming a plugin is not a claim that the plugin was run. The project files do not include a Windows process list. Inventing one would be a fabricated capture.'),
    P('A process list answers which processes were present, with PID and PPID. A process tree answers how those processes nest. The tree is easier to scan. The list is easier to search by PID. Both print PPID. The parent of a process is the process whose PID equals that process’s PPID. It is not the row printed immediately above. Process lists are often sorted by PID, and a parent can have a much smaller PID, or can already have exited. If the parent PID is not in the list, including PPID 0, the report says the process has no listed parent. It does not borrow a nearby name.'),
    P('Two processes can share a command name. `svchost.exe` is the usual Windows example in the Volatility tutorial. Finding a parent by name then fails, because several rows share the name. The PPID is the identifier. The memory lab uses that rule on the captured Linux text. The checkpoint still asks for the Windows plugin name. Windows plugins remain NOT RUN.'),
    P('The memory lab asks for two parents from the captured Linux list. The captured process rows stay hidden until you answer. Download the captured text from the lab if you want to read it beside the page. A parent is the PPID, not the previous row. A PPID that is not in the list is marked as having no listed parent. Windows plugins are NOT RUN.'),
    WIDGET('forenmemory', id='foren-memory', title='Read the process list',
           about='Find each parent by PPID, not by the previous row. If the PPID is not in the list, write none. The captured process rows stay hidden until you check. Windows plugins are NOT RUN.'),
    P('The macOS deprecation warning is easy to over-read. The tutorial says macOS analysis support is no longer actively maintained, and that existing macOS plugins remain available. The reader’s own laptop is a Mac. That does not make a Mac memory image the teaching target. The plan teaches Windows and Linux captures. This build has a Linux process list. It has no Windows capture. The honest Windows statement is NOT RUN, not a substitute Mac listing.'),
    P('Do not run a password-hash plugin as part of this chapter. The official Windows tutorial demonstrates `windows.hashdump`. That demonstration is outside the approved plan. The chapter does not teach the plugin, does not print hashes from it, and does not ask the reader to recover credentials. Memory analysis here is process listing and process parentage. It is not credential extraction.'),
    P('A memory capture can contain secrets, tokens and personal files. That is one reason the full image is not shipped. Another reason is size. The disk image is already about 64 MB. A memory image of a live system is often larger. The approved plan publishes plugin text only. This build publishes `linux.pslist.txt`, `linux.pstree.txt`, the kernel banner text, and `MEMORY.txt`. The project rubric says the report must not claim that the memory image was examined.'),
    P('Detection left the machine running so that memory could still be captured. The Linux process list is that second half for this build. A report that fills a missing parent with a guessed name is worse than a report that says the parent is not listed. The project asks the reader to read the captured process list. Windows plugins stay NOT RUN.'),
    P('When a process list does exist, read it as a table. Find the PID. Read the PPID. Find the row whose PID equals that PPID. If two rows share a command name, ignore the name and use the PID. If the parent is missing, say so. Then use the tree to see the same parentage as nesting. The tree’s indentation is a display of PPID, not a second source of parentage. If the list and the tree disagree, the capture or the reading is wrong. Do not average them.'),
    P('Volatility prints a banner and a progress line before the table. Those lines are not processes. A failed run can print a banner and then an unsatisfied-requirement message. Progress lines are not process rows. A reader who greps for a familiar process name in a progress transcript will find nothing useful, or will mistake a status line for evidence. The rule is simple: if the plugin did not produce process rows, there is no process list. This build’s Linux plugins did produce process rows. Those rows are the lab evidence.'),
    P('The Windows tutorial’s sample `pslist` output is from a published CTF image, not from the book. This chapter does not paste that sample as if it were a book capture. Sample output from another image is research, not evidence. The same rule kept the research NTFS image out of the labs. The disk captures ship from the book image. The Linux process text ships from the Linux capture. The memory image itself is not published. No Windows process list is invented.'),
    P('After the lab, the captured list can be read in full. One user process in that list is `busybox` at PID 82 with PPID 1. The previous row is not its parent. PID 1 is `init` with PPID 0. PPID 0 is not a listed process, so `init` has no listed parent. `kthreadd` at PID 2 also has PPID 0, and the same rule applies. Kernel thread names in the capture are truncated. The report copies the COMM field as printed. It does not expand a truncated name from memory.'),

    H2('What a deleted name proves', 'deleted'),
    P('P01 already said that a `.DS_Store` name which is no longer in the folder means Finder once showed that name, not who deleted it or why. The same limit applies here. A deleted folder entry means the name was present and was marked deleted. It does not, by itself, say who deleted it, or that the bytes are gone, or that the bytes are intact. Check the inode or MFT entry, then try `icat`, then say whether the bytes came back.'),
    P('A deletion time is not a universal file-system field. The chapter says which source supplied the time. FAT has no deletion-time field. The Microsoft FAT specification lists the name, attributes, creation time, last access date, last write time and date, first cluster and size. Deletion sets the first byte of the name to `0xE5`. The other fields can remain. A FAT timeline cannot order “the deletion” from a deletion timestamp, because FAT does not store one.'),
    P('ext4 stores `i_dtime`, deletion time in seconds since the epoch. The kernel documentation says `dtime` is one of the timestamps in the inode, that `dtime` was not widened to 64 bits, and that neither `crtime` nor `dtime` is available through `stat()`, though `debugfs` reports them. A `debugfs` removal can leave size and extents in place. A normal kernel `rm` on ext4 clears what `icat` needs. `debugfs` removal does not. The ext4 `rm` is not the recovery case. The main recovery case stays NTFS.'),
    P('On NTFS the MFT entry’s times are the file times. The change journal is the NTFS record that can carry a deletion time. Microsoft says that when a file is deleted, the journal is updated with a description of the change and the name. A journal record has a UTC timestamp. The reason flag `USN_REASON_FILE_DELETE` is `0x00000200`. The journal records the fact and the reason of a change. It does not record enough information to reverse the change. Old records may be deleted to conserve space. Administrators can create, delete and re-create a journal, so a volume may have no journal. If the journal still holds the delete record, that timestamp is the deletion time. If it does not, the case note supplies the deletion window. The file-system times on the MFT entry are not a deletion clock.'),
    P('The book image has a change journal. The captured journal listing holds the deletes of two user names. One of those names is still listed by `fls -d`. The other is not listed by `fls`, because its MFT entry was reused. The text of that reused file is not in the image. The text of the edited note is still in the image. Those sentences are the case. The recover lab is where those listings were read. The check stayed closed until the reader answered.'),
    P('A modern Mac often cannot recover a deleted file by reading leftover clusters. Apple’s APFS FAQ says APFS supports TRIM. TRIM operations are issued asynchronously from when files are deleted or free space is reclaimed, and only after the metadata changes are on stable storage. After TRIM, the drive may no longer return the old bytes. APFS is designed with encryption in mind. It uses copy-on-write metadata and snapshots. A snapshot that still holds the file is a different source from the live volume. This chapter mentions that limit and does not teach snapshot recovery as the main method.'),
    P('FileVault uses AES-XTS. On a Mac with Apple silicon, and on a Mac with a T2 chip, the internal storage is encrypted. After FileVault is turned on, credentials are required at boot. Without valid credentials or the recovery key, the internal APFS volumes stay encrypted even if the storage device is moved to another computer. Data deleted before FileVault was turned on is not encrypted and may still be recoverable. Disk Utility says that with an SSD, secure erase options are not available. The book’s recovery work uses the NTFS image, where a deleted entry can still point at unread bytes. The same expectation often fails on the reader’s own Mac: the volume may be encrypted, and TRIM may already have discarded the blocks. The chapter does not say every deleted Mac file is gone. It says those two facts are why recovery often fails.'),
    P('The reuse lab is a simplified map of eight clusters. If every cluster of the deleted file is still free, the old bytes are recoverable. If a new file has taken any of those clusters, the old file is not intact. The folder entry can still show the deleted name in both cases. Seeing the deleted name and reporting that the file was recovered, without checking the clusters, is the failure. The book image’s user files are resident, so this lab is a model of the cluster rule, not a dump of those resident entries.'),
    P('Write the deletion claim in the form the evidence supports. “`fls -d` lists this name” is a listing fact. “The journal records a delete of this name at this UTC time” is a journal fact. “`icat` returned these bytes” is a recovery fact. “The bytes match the old file” is a further fact, and it needs a hash or a comparison with known content. Skipping from the first sentence to the last is the common false report. The deleted-name section exists to slow that skip down.'),
    P('On the book image the journal is present. That is not guaranteed on every NTFS volume. An administrator can delete and re-create a journal. Old records can be removed to save space. A volume with no remaining delete record needs a deletion window from the case note. The book image does not need that fallback, because the journal still holds the deletes. The case note still says that MFT times are not a deletion clock, so that a reader who never opens the journal does not invent a clock from `istat`.'),
    P('The Microsoft change-journal pages say the journal records the fact and the reason of a change, and the name. They say the journal does not record enough information to reverse the change. A delete record is not a backup of the file. Recovery still depends on the MFT entry and the bytes. The journal can tell you that a name was deleted, and when. It cannot, by itself, give you the old content. The project therefore asks for both the journal time and the `icat` result.'),
    P('FAT deletion marking with `0xE5` is a different mechanism from an NTFS MFT entry marked free. A FAT report should not talk about MFT sequence numbers. An NTFS report should not talk about `0xE5`. The book image is NTFS. The FAT sentences in this chapter are there so that a reader does not carry an NTFS deletion clock onto a FAT stick. The research FAT image is not shipped.'),
    P('ext4 `dtime` is a real deletion-time field. That fact does not make ext4 the book’s recovery case. A normal `rm` on ext4 can clear the size and the extents that `icat` needs. A `debugfs` removal can leave them. The research notes record both results. This chapter mentions them so that a reader does not generalise from one tool. The labs and the project stay on the NTFS image.'),
    P('TRIM is asynchronous. The FAQ says the operation is issued after metadata changes are on stable storage, not necessarily at the instant of deletion. A short window can still exist. The chapter does not promise that window. It says TRIM is why leftover-cluster recovery often fails on APFS. FileVault is why an extracted disk may be unreadable without credentials. Those are two different failures. Encryption hides the volume. TRIM can discard blocks on a readable volume. A modern Mac can present both.'),
    P('A snapshot is not the live volume. If a snapshot still holds a file, that is a different source, with its own time. This chapter does not teach snapshot recovery. It only prevents the false sentence “APFS never keeps old bytes anywhere”. The live volume after TRIM is the usual reason recovery fails. A snapshot, if one exists, is a separate exhibit. The book labs do not use snapshots. They use the NTFS image.'),
    P('Disk Utility’s secure-erase note is about SSDs: secure erase options are not available. That is not a forensic recovery method. It is a reminder that “erase” on an SSD is not the old multi-pass overwrite story. FileVault is the protection Apple’s Disk Utility page points to for more security on an SSD. For this chapter the practical consequence is the same as the FileVault page: a reader should not expect the NTFS recovery lab to describe their own Mac’s internal disk.'),
    P('The reuse lab lets the deleted name show whether the clusters are free or reused. That is the point. The name is not the test. The cluster marks are the test. If any cluster of the deleted file is marked reused, the old bytes are not intact. If every cluster of the deleted file is still free, the old bytes are recoverable in the model. An empty set of clusters is not intact, which is the same rule as exercise `foren-ex-intact`. The exercise uses a free-cluster set. The lab uses toggles. Both reject the deleted name as sufficient proof.'),
    P('The project’s expected evidence is concrete. The report holds the image hash, the partition offset, the deleted names, the `icat` result for each deleted inode that can still be named, the source of each deletion time, and a timeline of full dates in the case zone. A missing hash is a failed collect step. A missing offset is a failed inspect step. A deletion time with no named source is a failed explain step. A claim that a deleted name was recovered, with no `icat` result, is a failed report.'),
    P('The book image’s deleted user file that `fls` still lists can still be copied out. The deleted user file whose entry was reused cannot. Those two results belong in the same report, because they show both halves of the deleted-name rule. A report that mentions only the successful recovery over-claims. A report that mentions only the failed recovery under-claims. The evidence supports both sentences, with the inode and the tool named.'),
    P('Who deleted the file is not in these exhibits. The journal records that a delete happened, and the name, and the time. It does not record the person. The MFT does not record the person either. A process list might show what was running. It would still not, by itself, prove who pressed delete. The report should not invent an actor. The question is what happened on the disk, not who to blame.'),
    P('The case note is part of the evidence pack. It names UTC, the image hash, and the journal as the source of the deletion times. It says MFT times are not a deletion clock. It says the memory image is not included. It says Windows plugins are NOT RUN. A report that contradicts the case note needs a reason from a new run, not a preference. This build’s report should agree with the case note on those points.'),
    WIDGET('forenreuse', id='foren-reuse', title='Deleted, or reused',
           about='Mark each cluster as free, belonging to the deleted file, reused, or belonging to a live file. Every cluster still free means the old bytes are recoverable. Any reused cluster means they are not. The deleted name can show in both cases.'),

    H2('The timeline investigation', 'case'),
    P('The project question is: what happened on this disk before the files were deleted? The short case in the last lab practises that question. The teaching case is the NTFS case. It has a modify, then a delete, then a new file. The deletion time comes from the change-journal record. The lab does not invent a FAT deletion time. The lab asks for the last modify before the deletion, not the newest event on the disk. Events carry full dates. If the zone is unset, the lab refuses to accept an order.'),
    P('The case note names the zone, the hash of the image, and the source of the deletion time. It does not describe MFT times as a deletion clock. Set the zone, then read the captured timeline and the captured journal listing in the lab. The check stays closed until you answer. Accept an order while the zone is unset, and the lab refuses.'),
    WIDGET('forencase', id='foren-case', title='What happened before the deletion',
           about='Set the case zone, mark the last modify before the deletion, and name the source of the deletion time. An unset zone is refused. Project files download from this lab.'),
    P('The download buttons in that lab reuse the packet lab’s method, including the copy fallback. Each downloaded file must match the SHA-256 in `SHA256SUMS`. The disk image is about 64 MB and is shipped. The memory image is not included. The Linux process text is shipped. Windows plugins are NOT RUN.'),
    P('The investigation loop is the project loop. Write the question. Collect the hash and work on a copy. Inspect with the tools or with the captured listings. Explain what was modified before the deletion, where the deletion time came from, which deleted files are still intact, and what the evidence does not show. Report the question, the hash, the timeline, the recovered text or the reason it was not recovered, and the limits. The short lab is the same loop on five events. The project is the loop on the whole image.'),
    P('The last modify before the deletion is a timeline fact. The deletion time is a journal fact. The later new file is a later fact. A reader who sorts the disk by “newest stamp” and reports that newest stamp as the answer has answered a different question. The case lab marks that failure. The project report should mark it too. The newest file on the disk can be the file that reused an entry. It is not, for that reason, the last modify before the deletion.'),
    P('If the zone is unset, the lab refuses. That refusal is the same rule as exercise `foren-ex-zone`. A missing zone is not UTC by default in the exercise, and it is not a usable order in the lab. The case note names UTC. The reader sets UTC. A New York printing of the same stamps is a valid display of another zone. It is not the case zone. Mixing one UTC row with one New York row invents an order of hours.'),
    P('The captured journal listing in the project includes create, extend, truncate, delete and later create records for the user files. The delete records carry the deletion time. The later create record shows the reused entry. The timeline shows the modify of the deleted note and the later new file. The recovery shows which deleted entry still returns its text. Those four exhibits answer the project question together. Any one of them alone is incomplete.'),
    P('The offline route is allowed. The report then says the tools were not run, and that the captured listings were read. The commands are still taught, so that a reader with The Sleuth Kit can repeat the work. A reader without the tools is not blocked. A reader who invents tool output is blocked by the rubric. Invented output is worse than an honest offline report.'),
    P('The project time is 90 minutes. That time is outside the chapter total. The chapter total covers reading, the labs, the exercises and the checkpoint. The project is a separate sitting. The report is the product. Screenshots are optional. Invented listings are not optional to avoid. They are forbidden.'),
    P('iTERMINAL can show bytes. It does not become The Sleuth Kit because it can show bytes. `#HEX` can open a file. It does not parse a partition table. The project names those panels only as ways to look at bytes. The partition offset, the inode and the journal time still come from the tools or from the captured listings.'),

    H2('Common mistakes', 'mistakes'),
    P('Unallocated does not mean one thing. Partition gaps and free clusters are different layers. A deleted name does not mean the file is gone. A deleted name does not mean the file can be recovered, if the entry or the clusters were reused. FAT times are not UTC. Not every file system stores a deletion time. FAT does not. A Volatility warning about macOS does not end Windows or Linux support. The previous process in a list is not the parent. An MFT modify time is not a deletion clock. `fsstat` at offset 0 is not a reading of a file system that starts later. 512 is not a cluster size merely because it is a sector size. `icat` wants an inode. A resident file is recovered from the MFT entry. TRIM and FileVault are why the same recovery often fails on a modern Mac.'),
    P('A further set of mistakes comes from mixing exhibits. Do not paste a research image’s `mmls` listing into a report about the book image. Do not paste a failed Volatility transcript as a process list. Do not treat `$OrphanFiles` as a user folder. Do not treat a volume label as a hash. Do not treat a Pacific `fls -l` printing as the case zone. Do not treat `windows.hashdump` as part of this chapter. Do not say the memory image was examined. Do not take the previous process row as the parent. Do not say Windows plugins were run. Each of those sentences is a false exhibit. The report is only as strong as its weakest exhibit.'),
    P('Another set of mistakes comes from hurry. Hashing after the tools have already written beside the original is late. Working on the original because the copy “looks the same” skips the hash. Giving every Sleuth Kit command a different offset splits one image into several imaginary volumes. Recovering by name after the name is gone skips the inode. Ordering by clock time without the date reverses midnight. Ordering by printed local time without the zone reverses cause and effect. The labs are built so that those hurried paths fail. The project is built so that the report has to show the careful path.'),
    P('A last set of mistakes comes from over-claiming recovery on a Mac. The NTFS lab can recover a resident deleted file whose entry was not reused. That success does not transfer to an internal APFS volume with TRIM and FileVault. The reverse is also an over-claim: “every deleted Mac file is gone” is stronger than the sources. The sources say TRIM is asynchronous, and that data deleted before FileVault was turned on may still be recoverable. The careful sentence is the one the sources support.'),

    H2('Practice', 'practice'),
    P('The practice items use the rules of the chapter. The Python exercises have a starter that fails, a solution that passes, and a hint that does not write the answer. The thinking exercises ask for a short explanation. The checkpoint asks the eight questions from the brief. The project is the disk case. Allocated versus unallocated space is tested in `foren-ex-intact`, not in the checkpoint. The zone exercise keeps full dates and rejects a missing zone.'),
    P('Work the labs before the checkpoint if a question still feels like a slogan. The checkpoint is short on purpose. It asks for tool names, the inode, the MFT, the UTC rule, the FAT rule, the Windows plugin name, and whether a memory image is shipped. It does not ask the reader to paste a process list. The memory lab already asked for parents from the captured Linux text.'),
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
    {"name": "keep.txt", "deleted": False, "clusters": [2]},
    {"name": "gone.txt", "deleted": True, "clusters": [3]},
    {"name": "lost.txt", "deleted": True, "clusters": [4]},
    {"name": "empty.txt", "deleted": True, "clusters": []},
]
assert intact_deleted(entries, {3}) == ["gone.txt"]
try:
    intact_deleted([
        {"name": "a", "deleted": True, "clusters": [1]},
        {"name": "b", "deleted": True, "clusters": [1]},
    ], {1})
    raise AssertionError("expected ValueError")
except ValueError:
    pass
''',
       why='The folder can still show the name after another file has taken the clusters.'),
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
            'windows.pslist lists processes. This chapter does not teach hashdump. Windows plugins were NOT RUN on a book capture.'),
          Q('Is a full memory image shipped to the reader?',
            [('No. The captured plugin text is shipped when it exists', True), ('Yes, the full memory image', False)],
            'The memory image is not included. Captured plugin text is shipped when it exists.')),
    PROJECT('foren-project', 'What happened on this disk before the files were deleted?', 'intermediate', 90,
            ['The Sleuth Kit', 'NTFS', 'timeline', 'change journal'],
            P('Question: what happened on this disk before the files were deleted? Level intermediate. Time 90 minutes. Needs this chapter. The Sleuth Kit is the real tool. The offline route uses the captured listings and the in-page labs. The disk image `book.raw` is shipped. The memory image is not included. The Linux process text is shipped. Windows Volatility plugins are NOT RUN.'),
            H3('Collect'),
            P('Download the project files from the last lab. Hash `book.raw` with `shasum -a 256` and compare the digest with the case note. Work on a copy. If The Sleuth Kit is not installed, read the captured listings and say that the tools were not run.'),
            H3('Inspect'),
            P('Run `mmls`, then `fsstat` at the partition offset, then `fls` and `fls -d`, then `icat` for the deleted inode that `fls` still lists, then `fls -m` and `mactime`. Read the change journal for the deletion time. Do not treat MFT times as a deletion clock. Read the captured Linux process list and process tree. Find parents by PPID. Windows plugins are NOT RUN.'),
            H3('Explain'),
            P('Say what was modified before the deletion, where the deletion time came from, which deleted files are still intact, and what the evidence does not show. If your own Mac is mentioned, say why TRIM, FileVault and APFS often prevent the same recovery.'),
            H3('Report'),
            P('The report holds the question, the hash, the timeline with full dates in the case zone, the recovered text or the reason it was not recovered, and the limits. Pass: the report does not say a deleted name proves the file was recovered; it names the zone; it does not claim the memory image was examined. Stretch: say whether any unallocated sectors outside the partition contain a file signature. Link [File Formats](#formats) for carving. Carving is not the main method. iTERMINAL’s `#HEX` may show image bytes. Do not claim a panel runs The Sleuth Kit or Volatility.')),

    H2('Command reference', 'reference'),
    P('The cards below are for looking a command up. The sections above already said what each tool is for. Options are also called flags; that word appears here once.'),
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
    P('The labs used captured listings so that the page works offline. Here you run The Sleuth Kit on a copy of the book image, or you read the captured output. Homebrew’s formula is `sleuthkit`. The writing machine installed 4.15.0. If the tools are not installed, use the captured files and say so in the report.'),
    SH('''
    brew install sleuthkit
    shasum -a 256 book.raw
    mmls book-copy.raw
    fsstat -o OFFSET book-copy.raw
    fls -o OFFSET book-copy.raw
    fls -o OFFSET -d book-copy.raw
    icat -o OFFSET book-copy.raw INODE
    fls -o OFFSET -m / book-copy.raw > body.txt
    mactime -b body.txt -d -z UTC
    '''),
    P('The offset, the inode and the recovered text come from the image, not from a research listing copied into this chapter. `fsstat` at offset 0 on the book image printed `Cannot determine file system type`. The Linux process list is the captured `linux.pslist` and `linux.pstree` text. Windows plugins are NOT RUN. Do not paste Volatility progress lines as if they were process rows.'),
    P('Keep the copy in a folder of its own. Hash the shipped image, copy it, and hash the copy. Run `mmls` first and write down the partition start sector. Run `fsstat` at that offset and write down the cluster size and the root directory. Run `fls` and `fls -d`. For each deleted inode that `fls` still lists, run `icat` and keep the output. Run `fls -m` and `mactime` in the case zone. Read the journal listing for the delete records. Compare every digest with `SHA256SUMS`.'),
    P('If a command is not installed, do not invent its output. Open the captured file of the same name. Write in the report that the tool was not run. The captured files are real runs. They are not reconstructions. `mmls.txt`, `fsstat.txt`, `fls.txt`, `fls-deleted.txt`, `body.txt`, `mactime.txt` and `icat-keep.txt` are the capture set named for this chapter. The other project files are further real runs on the same image, or case notes written from those runs.'),
    P('The Sleuth Kit formula also installs related tools, including `istat` and `usnjls`. `istat` is useful for allocation, sequence and resident size. `usnjls` prints journal records from the image. The Windows capture also includes `usn-book-files.txt`, a journal extract of the book’s user files. Either listing can show the delete records. The case note names the deletion time from those records. A reader who uses `usnjls` on a copy should still hash the copy first.'),
    P('See it for real does not include a new Volatility run. The shipped Linux process text is the capture. There is no Windows memory image. A reader who installs Volatility and analyses a machine they own is outside the shipped evidence. The project does not require that. The project requires the disk image, the case note, the captured disk listings, the captured Linux process text, and the statement that the memory image is not included.'),

    H2('Key terms and what comes next', 'terms'),
    P('You can now hash a disk image, read a partition map, follow a name to an inode or an MFT entry, recover bytes by inode when the entry still allows it, read a timeline in one named zone, read a captured process list by PPID, and say what a deleted name does not prove. Next: [Defending Your Mac and Servers](#defend) puts detection and response to work on your own machines.'),
]

CHAPTER = chapter('forensics', 'Memory and Disk Forensics',
                  'Hash a disk image, read partitions, inodes and deleted names, and say what a timeline and a memory capture can still show.',
                  'sec-detect', 170,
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
                  part='sec', file='1225',
                  needs=['files', 'formats', 'crypto-hashing'],
                  summary=[
                      'Hash the disk image and work on a copy. P01 already owns that rule; this chapter changes the object to an image.',
                      'mmls reads the partition map, including sectors that belong to no partition. fsstat reads the file system at the partition offset.',
                      'A name points at an inode or an MFT entry. icat copies bytes by inode. A deleted name is not the file.',
                      'NTFS stores file times in UTC. FAT stores local time. A deletion time comes from a change-journal record, or from a stated window. MFT times are not a deletion clock.',
                      'The memory image is not included. The Linux process text is shipped. Windows Volatility plugins are NOT RUN.',
                  ])
