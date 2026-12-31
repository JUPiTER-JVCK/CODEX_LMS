PASS

# Independent Review — Wave D (`anatomy/research-d`)

Reviewer: Brand-new independent reviewer (did not author Wave D files).
Date: 2026-12-30
Repo: `/working_dir/c_4991b17540061b35/codex_lms`
Branch: `anatomy/research-d` (confirmed via `git branch --show-current`; no branch switches, no commits).

## Summary

All Wave D checks passed independent verification. The single defect found on the initial pass (`docs/anatomy/research/vhd.md` line 62 stale checksum `0xFFFFE77E`) has been fixed and re-verified: zero occurrences of `E77E` remain in `vhd.md`, lines 34, 44, and 62 all read `0xFFFFE8AA`, and `vhd-check.py` exits 0 (`PASS qemu-img (info + convert -f vpc)`).

## 1. Check Scripts (All 11 Run with `cpython-3.12 -s`)

Command: `/usr/local/uv/python/cpython-3.12-linux-x86_64-gnu/bin/python3.12 -s docs/anatomy/research/${k}-check.py > /tmp/wave_d_check_${k}.out 2> /tmp/wave_d_check_${k}.err`

| Key | Exit Code | Stderr Summary | Result |
| --- | :---: | --- | :---: |
| `mbr` | 0 | `PASS mmls (Sleuth Kit)` | PASS |
| `fat32` | 0 | `PASS fsck.fat -n` / `PASS fsstat (Sleuth Kit)` | PASS |
| `exfat` | 0 | `PASS fsck.exfat -n` | PASS |
| `ext4` | 0 | `PASS e2fsck -n -f` / `PASS dumpe2fs -h` / `PASS fsstat (Sleuth Kit)` | PASS |
| `ntfs` | 0 | `PASS fsstat (Sleuth Kit)` / `PASS istat (Sleuth Kit)` | PASS |
| `apfs` | 0 | `PASS Fletcher-64 + nx_superblock_t` | PASS |
| `vhd` | 0 | `PASS qemu-img (info + convert -f vpc)` | PASS |
| `evtx` | 0 | `PASS evtxinfo + evtxexport -f xml (libevtx)` | PASS |
| `lnk` | 0 | `PASS lnkinfo (liblnk)` | PASS |
| `dsstore` | 0 | (empty; clean exit 0) | PASS |
| `thumbcache` | 0 | (empty; clean exit 0) | PASS |

## 2. External Tool Decoded Outputs & Format Checks

### EVTX
- `evtxexport -f xml` (`libevtx 20181227`): exit 0, decoded XML:
  `<Event><System><EventID>1000</EventID><Computer>CODEX-HOST</Computer></System></Event>`
- `/tmp/wave_d_venv/bin/python` with `python-evtx` (`Evtx.Evtx`): exit 0, decoded XML:
  `<Event><System><EventID>1000</EventID><Computer>CODEX-HOST</Computer></System></Event>`
- Raw bytes check: `EVTX_HEADER` (128 B) `ElfFile\0`, CRC32 `0xD0FF1810` (match); `EVTX_CHUNK` (772 B) event-records CRC32 `0xC0B0B1EF` (match), chunk-header CRC32 `0x29A73692` (match), FILETIME `2025-01-01 00:00:00+00:00`.

### `thumbcache`
- Compared `read_thumbcache.h` (`thumbcache_viewer`, fetched HTTP 200) against `packages/anatomy/imhex/patterns/thumbcache.hexpat`, `docs/anatomy/research/thumbcache.md`, `docs/anatomy/research/thumbcache-check.py`, and `THUMBCACHE` bytes (184 B):
  - 24-byte header: magic `CMMM`, version `32` (`0x20`, Windows 10), type `1`, unknown `0`, `first_cache_entry = 24`, `available_cache_entry = 184`, no entry count — matches `database_header_entry_info_v3` and `thumbcache.hexpat`.
  - Entry header: `width = 1` at entry bytes 28–31, `height = 1` at entry bytes 32–35, `unknown = 0` at entry bytes 36–39 — matches `database_cache_entry_8` and `thumbcache.hexpat`.
  - CRC-64 (via `libwtcdb_crc.c` polynomial `0x92C64265D32139A4`, init `-1`): data `0xf388080e625a7b3f` (match), header `0x22ec8cdf905aba06` (match).
  - `thumbcache.md` Limits accurately explains both disagreements between `libwtcdb` and `thumbcache_viewer`/`thumbcache.hexpat` (file header bytes 12–23 and entry header bytes 28–39).

### VHD
- Timestamp bytes 536–539: `789,004,800` seconds since `2000-01-01 00:00:00 UTC` = `2025-01-01 00:00:00+00:00` (match).
- One's-complement checksum (bytes 576–579): stored `0xFFFFE8AA`, recomputed `0xFFFFE8AA` (match).
- `qemu-img info -f vpc`: exit 0, `file format: vpc`, `virtual size: 512 B (512 bytes)`, `disk size: 4 KiB`.
- `qemu-img convert -f vpc -O raw`: exit 0, output length 512 B, exact match with `VHD[:512]`.
- No unsourced `Connectix`, `PowerPC`, or `2003` history remains in `vhd.md`.
- **FIXED & VERIFIED**: `vhd.md` line 62 now reads `0xFFFFE8AA` (zero occurrences of `E77E` remain; lines 34, 44, and 62 match).

### `.DS_Store`
- `dsstore-check.py`: exit 0.
- `dsstore.md` markers present: `sample structure`, `sample tour`, `leaf structure`, `leaf tour`.
- Raw bytes verified: `DSSTORE_HDR` (68 B) prefix `0x00000001`, magic `Bud1`, duplicated offset `0x800`, size `0x800`, `DSDB` `(2, 0, 2, 1, 0x1000)`; `DSSTORE_LEAF` (116 B) `P = 0`, `count = 2`.

### `exFAT`
- `EXFAT` (512 B): `BootCode` bytes `120..509` are 390 bytes, all `0xF4`.
- Reconstructed 12-sector boot region checksum (sectors 0–10, skipping bytes 106, 107, 112): `0xA29E5924`.
- `fsck.exfat -n`: exit 0, output: `exfatprogs version : 1.2.0` / `clean. directories 1, files 0`.

## 3. Sentence Corrections Check

- **MBR**: no `"0x5A5A"` or `"read-only in some systems"` found in `mbr.md`.
- **APFS**: zero hits for `"every metadata block"` in `apfs.md`. Summary, tour, limits, and Q&A all cite Apple's `OBJ_NOHEADER` (`0x20000000`) exception (space manager's bitmap).
- **NTFS**: `ntfs.md` line 3 states `FILE` records are *usually* 1,024 bytes; the boot sector gives the exact size.
- **FAT32**: `fat32.md` line 91 notes the PDF is a copy of Microsoft's document hosted by MIT.
- **ext4, exFAT, NTFS**: zero `$...$` LaTeX formulas; sheets use `"2 to the power of ..."` (all `$` hits in `ntfs.md` are NTFS metadata names such as `$MFT`, `$AttrDef`, `$FILE_NAME`, `$DATA`).
- **LNK**: `lnk.md` line 50 notes the `lnkinfo 20181227` display quirk. Confirmed live: `lnkinfo` outputs `File size: 1024 bytes`, `Show Window value: 0x00000400`, `Hot Key value: 1024` while raw bytes are `FileSize = 1024`, `ShowCommand = 1`, `HotKey = 0`.

## 4. Independent Raw Byte Calculations (`fixed_bytes_d.py`)

- `MBR` (512 B): disk sig `0x12345678`, reserved `0x0000`, bootable `0x80`, type `0x0C`, start CHS `20 21 00` (C=0, H=32, S=33), end CHS `41 01 00` (C=0, H=65, S=1), start LBA `2048`, size `2048`, entries 2–4 zero, boot code zero, sig `55 aa`. Matches `mbr.md`.
- `FAT32` (1,024 B): OEM `CODEXLMS`, bps `512`, spc `1`, rsvd `32`, fats `2`, totsec32 `67584`, fatsz32 `528`, rootclus `2`, fsinfo `1`, bkboot `6`, volid `0x12345678`, label `CODEXFAT32 `, fstype `FAT32   `, computed data clusters `66,496`, FSInfo `RRaA`/`rrAa`, free `66,495`, nxt `3`, sig `000055aa`. Matches `fat32.md`.
- `exFAT` (512 B): name `EXFAT   `, MustBeZero (53 B) all zero, vol_len `8192`, fat_off `24`, fat_len `8`, heap_off `32`, clus_cnt `1020`, root `4`, serial `0x12345678`, rev `0x0100`, flags `0x0000`, shifts `9`/`3`, nfats `1`, drv `0x80`, pct `0`, BootCode (390 B) all `0xF4`, sig `55aa`. Matches `exfat.md`.
- `ext4` (2,048 B): padding (1,024 B) zero, inodes `128`, blocks `512`, free_blk `499`, free_ino `118`, block size `4096`, magic `0xEF53`, `wtime`/`lastcheck`/`mkfs_time` = `1735689600` (`2025-01-01 00:00:00+00:00`), incompat `0x42`, ro_compat `0x2`, label `CODEXEXT4`, `s_checksum_type = 1`. Matches `ext4.md`.
- `NTFS` (`NTFS_BOOT` 512 B, `NTFS_MFT0` 1,024 B): OEM `NTFS    `, bps `512`, spc `8`, tot_sec `8191`, mft_lcn `4`, mftmirr `512`, cl_per_rec `-10` (`1,024` B); `FILE`, USA offset `48`, count `3`, used `344`, alloc `1024`, `$STANDARD_INFORMATION` FILETIME `133801632000000000` (`2025-01-01 00:00:00+00:00`), fixups `01 00` / `01 00`. Matches `ntfs.md`.
- `APFS` (4,096 B): magic `NXSB`, stored & computed Fletcher-64 `0x7194e02bf9a8dff4` (match), block size `4096`, block count `32768`, `nx_incompat = 0x2`. Matches `apfs.md`.
- `VHD` (1,024 B): cookie `conectix`, timestamp `789,004,800` (`2025-01-01 00:00:00+00:00`), stored & computed checksum `0xFFFFE8AA` (match), orig/curr size `512`, disk type `2`. Matches `vhd.md` (lines 34, 44, and 62).
- `EVTX` (`EVTX_HEADER` 128 B, `EVTX_CHUNK` 772 B): all 3 CRC32 values and FILETIME match `evtx.md`.
- `LNK` (207 B): header size `0x4C`, flags `0x8E`, `FileSize = 1024`, `ShowCommand = 1`, `HotKey = 0`, FILETIME `2025-01-01 00:00:00+00:00`. Matches `lnk.md`.
- `DSSTORE` (`DSSTORE_HDR` 68 B, `DSSTORE_LEAF` 116 B): all header, `DSDB`, and leaf header values match `dsstore.md`.
- `THUMBCACHE` (184 B): all header, entry, dimension, identifier, padding, PNG, and CRC-64 values match `thumbcache.md`.

## 5. Cited Source URLs Opened (`curl -A 'Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)'`)

All 18 URLs returned HTTP `200`:

1. `https://uefi.org/specs/UEFI/2.10/05_GUID_Partition_Table_Format.html` (HTTP 200, 60,448 B)
2. `https://academy.cba.mit.edu/classes/networking_communications/SD/FAT.pdf` (HTTP 200, 481,025 B)
3. `https://learn.microsoft.com/en-us/windows/win32/fileio/exfat-specification` (HTTP 200, 293,858 B)
4. `https://raw.githubusercontent.com/torvalds/linux/master/Documentation/filesystems/ext4/super.rst` (HTTP 200, 23,789 B)
5. `https://raw.githubusercontent.com/torvalds/linux/master/Documentation/filesystems/ext4/inodes.rst` (HTTP 200, 17,582 B)
6. `https://raw.githubusercontent.com/libyal/libfsntfs/main/documentation/New%20Technologies%20File%20System%20(NTFS).asciidoc` (HTTP 200, 136,983 B)
7. `https://developer.apple.com/support/downloads/Apple-File-System-Reference.pdf` (HTTP 200, 532,193 B)
8. `https://learn.microsoft.com/en-us/windows/win32/vstor/about-vhd` (HTTP 200, 52,637 B)
9. `https://raw.githubusercontent.com/libyal/libvhdi/main/documentation/Virtual%20Hard%20Disk%20(VHD)%20image%20format.asciidoc` (HTTP 200, 34,051 B)
10. `https://raw.githubusercontent.com/libyal/libevtx/main/documentation/Windows%20XML%20Event%20Log%20(EVTX).asciidoc` (HTTP 200, 94,752 B)
11. `https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-even6/c73573ae-1c90-43a2-a65f-ad7501155956` (HTTP 200, 52,674 B)
12. `https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-shllink/16cb4ca1-9339-4d0c-a68d-bf1d6cc0f943` (HTTP 200, 52,758 B)
13. `https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-shllink/c3376b21-0931-45e4-b2fc-a48ac0e60d15` (HTTP 200, 42,148 B)
14. `https://metacpan.org/dist/Mac-Finder-DSStore/view/DSStoreFormat.pod` (HTTP 200, 55,333 B)
15. `https://raw.githubusercontent.com/libyal/libwtcdb/main/documentation/Windows%20Explorer%20Thumbnail%20Cache%20database%20format.asciidoc` (HTTP 200, 38,654 B)
16. `https://raw.githubusercontent.com/libyal/libwtcdb/main/libwtcdb/libwtcdb_crc.c` (HTTP 200, 8,320 B)
17. `https://raw.githubusercontent.com/libyal/libwtcdb/main/libwtcdb/libwtcdb_cache_entry.c` (HTTP 200, 21,496 B)
18. `https://raw.githubusercontent.com/thumbcacheviewer/thumbcacheviewer/master/thumbcache_viewer/read_thumbcache.h` (HTTP 200, 3,593 B)
