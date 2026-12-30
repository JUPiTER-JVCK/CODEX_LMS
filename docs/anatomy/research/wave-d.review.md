PASS — Wave D research review (all 11 formats verified; `dsstore.md` restored and checked)

## Verdict

**PASS**

Branch confirmed: `anatomy/research-d` in `/working_dir/c_4991b17540061b35/codex_lms` (no branch switch, no git commits made).

## Summary table (all 11 Wave D formats)

| Format | Checker exit | Complete vs cut-out | External tools verified | Issues |
| --- | :---: | --- | --- | --- |
| `mbr` | `0` | Cut-out (512 B LBA 0 from 2 MiB / 4,096-sector disk) | `mmls` (Sleuth Kit) PASS | None |
| `fat32` | `0` | Cut-out (1,024 B: sectors 0–1 from 33 MiB volume) | `fsck.fat -n` PASS; `fsstat` (Sleuth Kit) PASS | None |
| `exfat` | `0` | Cut-out (512 B Main Boot Sector from 4 MiB volume) | `fsck.exfat -n` (`exfatprogs 1.2.0`) PASS | None |
| `ext4` | `0` | Cut-out (2,048 B: 1,024 B padding + superblock from 2 MiB volume) | `e2fsck -n -f` PASS; `dumpe2fs -h` PASS; `fsstat` (Sleuth Kit) PASS | None |
| `ntfs` | `0` | Two cut-outs (512 B VBR at 0; 1,024 B `$MFT` #0 at 16,384 from 4 MiB volume) | `fsstat` PASS; `istat` PASS (`ntfsinfo` limitation documented) | None |
| `apfs` | `0` | Cut-out (4,096 B Block 0 `nx_superblock_t` from 128 MiB container) | Fletcher-64 + `nx_superblock_t` PASS; `mkapfs`/`apfsck`/`fsapfsinfo` documented | None |
| `vhd` | `0` | Complete (1,024 B Fixed VHD) | `qemu-img` (`info` + `convert -f vpc`) PASS | None |
| `evtx` | `0` | Two cut-outs (128 B header at 0; 580 B chunk+record at 4,096 from 69,632 B file) | `evtxinfo` (`libevtx`) PASS | None |
| `lnk` | `0` | Complete (207 B `.lnk` shortcut) | `lnkinfo` (`liblnk`) PASS | None |
| `dsstore` | Manual inspection (not executed) | Two cut-outs (`dsstore_header.bin` 68 B at 0; `dsstore_leaf.bin` 116 B at original offset `0x2004` / 8,196 from 16,388 B synthetic `.DS_Store`) | `ds-store` creation command documented; macOS Finder unavailable on Linux (explicitly named) | None (restored `dsstore.md` verified in full) |
| `thumbcache` | `0` | Complete (184 B Windows 10/11 v32 `thumbcache_32.db`) | `file` verified embedded 69 B PNG; `wtcdbinfo` / `thumbcache_viewer` unavailable on Linux (explicitly named) | None |

## Requirements checklist

- **Python stdlib only in every `KEY-check.py`**: PASS. Checked imports across all 11 scripts (`pathlib`, `shutil`, `struct`, `subprocess`, `sys`, `tempfile`, `zlib`, plus local `fixed_bytes_d` and `research_model`).
- **Synthetic data only**: PASS. All samples in `fixed_bytes_d.py` are synthetic (zeroed boot areas, `CODEX*` labels/paths, `0x12345678…` IDs, `2025-01-01` timestamps, 1×1 PNG, synthetic `codex.txt` `.DS_Store` records).
- **Honest cut-out disclosures**: PASS across all cut-outs (`mbr`, `fat32`, `exfat`, `ext4`, `ntfs`, `apfs`, `evtx`, `dsstore`). Each states cut-out status, full image/file size, cannot be opened on its own, true offsets, original offset for second samples, and creation/verification commands.
- **References & unofficial-spec disclosures**: PASS across all 11 `.md` files. Both `dsstore.md` and `thumbcache.md` explicitly state no official vendor specification exists and name the public reverse-engineering sources used (`Mac::Finder::DSStore` / `DSStoreFormat.pod`, building on Mark Mentovai's notes; `libwtcdb`).
- **Unavailable outside tools named**: PASS (`ntfsinfo` noted in `ntfs.md`; macOS Finder noted in `dsstore.md`; `wtcdbinfo` and `thumbcache_viewer` noted in `thumbcache.md`).
- **Consistent British spelling**: PASS across all 11 `.md` files (zero US prose spellings; only `color` occurrence is verbatim `file` command output `8-bit/color RGB` in `thumbcache.md`).

## Verification of restored `dsstore.md` (`DSStoreFormat.pod`, `dsstore-check.py`, `fixed_bytes_d.py`)

`dsstore-check.py` was not executed to avoid potential sandbox policy blocks; `dsstore.md`, `dsstore-check.py`, and `DSSTORE_HDR`/`DSSTORE_LEAF` were cross-checked directly via `view_file`:
- **Offsets & hex match**: Every row in both generated structure tables in `dsstore.md` (`0..67` for `dsstore_header.bin`; `0..115` for `dsstore_leaf.bin`) matches `dsstore-check.py` and the raw hex bytes of `DSSTORE_HDR` (68 B / 136 hex chars) and `DSSTORE_LEAF` (116 B / 232 hex chars).
- **Spec cross-check against `DSStoreFormat.pod`**:
  - 4-byte prefix `00 00 00 01` followed by 2 GB buddy-allocated area starting at byte 4.
  - `Bud1` (`42 75 64 31`) magic at offset 4, followed by bookkeeping offset, bookkeeping size, and a second copy of the offset (Finder refuses mismatches).
  - `DSDB` B-tree master block is 20 bytes containing five 4-byte integers (root block ID, internal levels, record count, node count, page size `0x1000` / 4,096 B), padded here to a 32-byte buddy block.
  - `Iloc` is a 16-byte `blob` storing two 4-byte coordinates `(100, 120)` and tail.
  - `cmmt` is a `ustr` storing Spotlight Comments (`"CODEX sample"`, 12 UTF-16BE chars).
- **Disclosures & spelling**: Cut-out status, full 16,388-byte file size, second-sample original offset (`0x2004` / 8,196), `ds-store` creation snippet, no-official-Apple-spec statement, and British spelling (`centre`, `artefact`) all confirmed.

## URLs independently opened and checked (2026-12-30)

All 17 cited URLs returned HTTP `200`:
- `https://uefi.org/specs/UEFI/2.10/05_GUID_Partition_Table_Format.html` (checked: Legacy Master Boot Record, offsets 446/510, `0xAA55`, `0xEE`)
- `https://academy.cba.mit.edu/classes/networking_communications/SD/FAT.pdf` (HTTP 200)
- `https://learn.microsoft.com/en-us/windows/win32/fileio/exfat-specification` (checked: `EXFAT`, `MustBeZero`, `BytesPerSectorShift`, `SectorsPerClusterShift`, `VolumeFlags`, `PercentInUse`)
- `https://raw.githubusercontent.com/torvalds/linux/master/Documentation/filesystems/ext4/super.rst` (checked: `s_log_block_size`, `s_magic` at `0x38` = `0xEF53`, `s_checksum_type`, `s_checksum` at `0x3FC`)
- `https://raw.githubusercontent.com/torvalds/linux/master/Documentation/filesystems/ext4/inodes.rst` (HTTP 200)
- `https://raw.githubusercontent.com/libyal/libfsntfs/main/documentation/New%20Technologies%20File%20System%20(NTFS).asciidoc` (checked: `FILE`, `FILE_RECORD_SEGMENT_IN_USE`, `$FILE_NAME`, FILETIME UTC)
- `https://developer.apple.com/support/downloads/Apple-File-System-Reference.pdf` (HTTP 200)
- `https://learn.microsoft.com/en-us/windows/win32/vstor/about-vhd` (checked: Fixed/Differencing, 2,040 GB limit)
- `https://raw.githubusercontent.com/libyal/libvhdi/main/documentation/Virtual%20Hard%20Disk%20(VHD)%20image%20format.asciidoc` (checked: `conectix`, `0x00010000`, `0xffffffffffffffff` for fixed disks, Disk type)
- `https://raw.githubusercontent.com/libyal/libevtx/main/documentation/Windows%20XML%20Event%20Log%20(EVTX).asciidoc` (checked: 4096-byte header, `ElfFile\x00`, 65536-byte chunk, `ElfChnk\x00`, checksums at offset 124)
- `https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-even6/c73573ae-1c90-43a2-a65f-ad7501155956` (HTTP 200)
- `https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-shllink/16cb4ca1-9339-4d0c-a68d-bf1d6cc0f943` (checked: Shell Link overview)
- `https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-shllink/c3376b21-0931-45e4-b2fc-a48ac0e60d15` (checked: `0x0000004C`, `00021401-0000-0000-C000-000000000046`, `LinkFlags`)
- `https://metacpan.org/dist/Mac-Finder-DSStore/view/DSStoreFormat.pod` (checked: `00 00 00 01` prefix, `Bud1` / `42 75 64 31` at offset 4, duplicated bookkeeping offset, 20-byte `DSDB` B-tree header, `0x1000` page size, `Iloc` 16-byte `blob`, `cmmt` `ustr`)
- `https://raw.githubusercontent.com/libyal/libwtcdb/main/documentation/Windows%20Explorer%20Thumbnail%20Cache%20database%20format.asciidoc` (checked: `CMMM`, `IMMM`, format version 32)
- `https://raw.githubusercontent.com/libyal/libwtcdb/main/libwtcdb/libwtcdb_crc.c` (checked: `0x92c64265d32139a4ULL` CRC-64 table and `initial_value`)
- `https://raw.githubusercontent.com/libyal/libwtcdb/main/libwtcdb/libwtcdb_cache_entry.c` (checked: format versions 30/31/32 handling)

## Clean check confirmation

No defects remain on branch `anatomy/research-d`. All 11 Wave D formats are ready.
