PASS

Independent review of **Phase 3, Wave D** (11 formats on `file-reference#disks`) and the **OpenSSH long-dash fix** on HEAD `22a9e794`.

Findings: **0 blocking**, **0 non-blocking**.

## Verification summary

### 1. Wave D sheets (11 formats, commit `22a9e794`)
Every sentence of `summary`, `sampleNote`, `samples[].label`, `samples[].note`, `spec.intro`, `spec.mapped`, `spec.limits`, `faq[].q`, `faq[].a`, and `samples[].model` (`groups`, `fields`, `tour`) in `packages/anatomy/own/*.json` was checked independently against the decoded raw bytes in `samples[].b64` (using `/usr/local/uv/python/cpython-3.12-linux-x86_64-gnu/bin/python3.12`) and against `docs/anatomy/research/<key>.md`:

| Key | Type | Bytes | Fields | Raw-byte independent check | ImHex pattern(s) | Notes |
| --- | --- | ---: | ---: | --- | --- | --- |
| `mbr` | cut-out | 512 | 13 | 440 zero bootstrap bytes, `disk_sig=0x12345678`, reserved `0`, entry 1 active `0x80` type `0x0C` LBA `2048` size `2048`, entries 2–4 zero, trailing `0x55 0xAA` verified | `patterns/fs/mbr.hexpat` | States LBA 0 cut-out from a 2 MiB (4,096-sector) image; zero `0x5A5A` claim. |
| `vhd` | complete | 1,024 | 18 | Sector 0 text `CODEX_LMS VHD FIXED SAMPLE SECTOR` + 479 zero bytes; `conectix` footer, `features=0x00000002`, ver `1.0`, `data_off=0xFFFFFFFFFFFFFFFF`, timestamp `789,004,800` (`2025-01-01T00:00:00+00:00`), `codx` / `Wi2k`, sizes `512`, CHS `(1,1,1)`, `Disk Type=2`, one's-complement checksum `0xFFFFE8AA` verified | `patterns/vhd.hexpat` | Complete Fixed VHD file; zero unsourced `Connectix`/`PowerPC`/`2003` history. |
| `fat32` | cut-out | 1,024 | 36 | `eb5890`, `CODEXLMS`, `512` B/sector, `1` sector/cluster, `32` reserved, `2` FATs, zero FAT12/16 counts, `67,584` total sectors, `BPB_FATSz32=528`, root cluster `2`, FSInfo `1`, backup boot `6`, `0x29`, `0x12345678`, `CODEXFAT32 `, `FAT32   `, `0x55 0xAA`; FSInfo `RRaA`, `rrAa`, free `66,495`, next `3`, `000055aa` (`66,496` data clusters) verified | `patterns/DFIR/FAT32.hexpat`, `patterns/fs/fat32.hexpat` | States sectors 0–1 cut-out from a 33 MiB volume; notes MIT-hosted copy of Microsoft's document. |
| `exfat` | cut-out | 512 | 21 | `eb7690`, `EXFAT   `, 53 zero `MustBeZero` bytes, `PartitionOffset=0`, `VolumeLength=8,192`, `FatOffset=24`, `FatLength=8`, `ClusterHeapOffset=32`, `ClusterCount=1,020`, root cluster `4`, serial `0x12345678`, revision `1.0`, shifts `9` (512 B) / `3` (8 sectors), `NumberOfFats=1`, 390 bytes of `0xF4` `BootCode` fill, `0x55 0xAA` verified | `patterns/DFIR/exFAT.hexpat`, `patterns/fs/exfat.hexpat` | States sector 0 cut-out from a 4 MiB volume; `0xF4` BootCode fill verified. |
| `ext4` | cut-out | 2,048 | 40 | 1,024 zero padding bytes; superblock at offset 1024: `128` inodes, `512` blocks, `499` free blocks, `118` free inodes, `s_log_block_size=2` (4,096 B), `s_magic=0xEF53`, `s_state=1`, `s_rev_level=1`, `incompat=0x42`, `ro_compat=0x02`, label `CODEXEXT4`, `s_desc_size=32`, `s_mkfs_time=1735689600` (`2025-01-01T00:00:00+00:00`), `s_checksum_type=1` verified | `patterns/fs/ext4.hexpat` | States bytes 0–2047 cut-out from a 2 MiB volume. |
| `ntfs` | cut-out (x2) | 512 + 1,024 | 36 | Sample 0 (VBR, offset 0): `eb5290`, `NTFS    `, `512` B/sec, `8` sec/clus, `8,191` total sectors, `$MFT` LCN `4`, `$MFTMirr` LCN `512`, `Clusters per MFT record=-10` (`0xF6`, 1,024 B), serial `0x123456789ABCDEF0`, `0x55 0xAA`. Sample 1 (`$MFT` #0, original offset 16,384): `FILE`, USA offset `48` count `3`, `USN=0x0001` matching offsets `510` and `1022`, `IN_USE=0x0001`, attrs `0x10`/`0x30`/`0x80` (run `11 04 04 00`)/`0xB0`, end marker `0xFFFFFFFF` at 336 verified | `patterns/DFIR/NTFS.hexpat`, `patterns/fs/ntfs.hexpat` | States both cut-outs from 4 MiB volume with original offset `16,384` for sample 1; says FILE records are usually 1,024 bytes (boot sector gives exact size); notes no full official Microsoft spec and cites `libfsntfs`. |
| `apfs` | cut-out | 4,096 | 23 | `obj_phys_t` Fletcher-64 `o_cksum=0x7194E02BF9A8DFF4` independently recomputed and matched over bytes `8..4095`; `o_oid=1`, `o_xid=1`, `o_type=0x80000001`, `o_subtype=0`; `NXSB`, `4,096` B block, `32,768` blocks, `incompat=0x2`, `next_oid=1124`, `next_xid=2`, `spaceman=1024`, `omap=20000`, `reaper=1025`, `fs0=1026` verified | `patterns/fs/apfs.hexpat` | States Block 0 cut-out from 128 MiB container; accurately names `OBJ_NOHEADER` (`0x20000000`) exception (e.g. space manager's bitmap) in `summary`, `spec.limits`, `faq`, and `tour`. |
| `evtx` | cut-out (x2) | 128 + 772 | 26 | Sample 0 (offset 0): `ElfFile\0`, chunks `0..0`, next ID `2`, header size `128`, ver `3.1`, block size `4,096`, `1` chunk, flags `0`, CRC32 `0xD0FF1810` verified. Sample 1 (original offset 4,096): `ElfChnk\0`, records `1..1`, last rec `512`, free `772`, event-records CRC32 `0xC0B0B1EF`, chunk header CRC32 `0x29A73692`, event `**\0\0` size `260`/`260` ID `1` FILETIME `2025-01-01T00:00:00+00:00` verified | `patterns/evtx.hexpat` | States both cut-outs from 69,632-byte synthetic file with original offset `4,096` for sample 1; notes `[MS-EVEN6]` omits full binary layout and cites `libevtx`. |
| `lnk` | complete | 207 | 16 | `HeaderSize=0x4C`, CLSID `00021401-0000-0000-C000-000000000046`, `LinkFlags=0x8E`, `FileAttributes=0x20`, `2025-01-01T00:00:00+00:00` FILETIMEs, `FileSize=1,024`, serial `0x12345678`, label `CODEX`, path `C:\CODEX\note.txt`, UTF-16LE `CODEX sample link` (17 chars), `.\note.txt` (10 chars), terminator `0x00000000` verified | `patterns/lnk.hexpat` | Complete synthetic `.lnk` file. |
| `dsstore` | cut-out (x2) | 68 + 116 | 20 | Sample 0 (offset 0): align `1`, `Bud1`, `bk_off=0x800`, `bk_sz=0x800`, `dup_off=0x800`, `DSDB` root `2`, `0` internal levels, `2` records, `1` node, page size `0x1000`. Sample 1 (original offset `8,196` / `0x2004`): `P=0`, count `2`, `codex.txt` `Iloc`/`blob` `(100, 120)`, `codex.txt` `cmmt`/`ustr` `CODEX sample` verified | `patterns/dsstore.hexpat` | States both cut-outs from 16,388-byte synthetic `.DS_Store` with original offset `0x2004`; notes no official Apple spec and cites `Mac::Finder::DSStore` (`DSStoreFormat.pod`) and Mark Mentovai's Mozilla wiki notes. |
| `thumbcache` | complete | 184 | 17 | `CMMM` v32, type `1`, unk `0`, first entry `24`, first avail `184`; entry `CMMM` size `160`, hash `0x123456789ABCDEF0`, id/pad/data `32`/`3`/`69`, `1x1`, unk `0`, data CRC-64 `0xf388080e625a7b3f` and header CRC-64 `0x22ec8cdf905aba06` independently recomputed and matched; UTF-16LE `123456789abcdef0`, 3 zero pad bytes, 69-byte PNG (`89504e470d0a1a0a`) verified | `patterns/thumbcache.hexpat` | Complete synthetic `thumbcache_32.db`; notes no official Microsoft spec; clearly explains both disagreements between `thumbcache_viewer` (`read_thumbcache.h`)/`thumbcache.hexpat` and `libwtcdb` (file header bytes 12–23 and entry header bytes 28–39). |

### 2. Prose, marker, LaTeX, and OpenSSH checks
- **`openssh.json`**: `0` em-dashes (`—`), `0` en-dashes (`–`).
- **Draft markers & word `research`**: `0` occurrences of `[TESTED]`, `[SOURCE`, or `research` across all 11 Wave D JSON sheets.
- **LaTeX `$...$` formulas**: `0` occurrences across all 11 Wave D JSON sheets. In `ntfs.json`, all `$` tokens are literal NTFS names (`$MFT`, `$DATA`, `$BITMAP`, `$STANDARD_INFORMATION`, `$FILE_NAME`, `$LogFile`, `$MFTMirr`).
- **Raw-byte upload notice**: Present in both `sampleNote` and `spec.limits` on all 11 sheets.
- **ImHex patterns**: All referenced pattern files exist under `packages/anatomy/imhex/`.

### 3. Placement & chapter integration
- **`packages/anatomy/placement.json`**: **135** total unique formats, **88** in `file-reference` across **8** shelves, **0** items left in `"later"` across all 12 shelves.
- **`file-reference#disks`**: Contains all 3 required groups (`Partitions and virtual disks`: `mbr`, `vhd`; `File systems`: `fat32`, `exfat`, `ext4`, `ntfs`, `apfs`; `System files`: `evtx`, `lnk`, `dsstore`, `thumbcache`).
- **`chapters/ch_file_reference.py`**: Places `file-reference#disks` between `fonts` (lines 48–54) and `models` (lines 65–71), with the 3 required groups, links to `#forensics/partitions`, `#forensics/inode`, `#os-internals/files`, and `#itp-magic/dsstore`, and accurate counts (`135` total, `eighty-eight` in chapter, `eight` shelves).

### 4. Automated checks
All exited `0`:
- All 11 Wave D + `openssh` `tools/anatomy_own/*.py --check` scripts under `python3.12 -s`.
- `tools/anatomy_formats.py --check` (`135 formats placed; up to date`).
- `tools/consistency.py` (`problems: 0`).
- `tools/restructure.py check --phase 4` (`nothing is missing`).
- `tools/ui_style.py --check` (`ok`).

## Gaps / limits of this check
- External specification URLs were not fetched live during this review.
- No source files or JSON sheets were modified; only this review file was written.
