# ext4 file system

**Summary.** [SOURCE 1][SOURCE 2] Linux’s fourth extended file system (`ext4`) divides a volume into fixed-size block groups described by a 1,024-byte superblock starting at byte offset `1024`, using magic `0xEF53`, feature bitmasks (`compat`, `incompat`, `ro_compat`) and extent trees (when enabled; individual inodes choose between extents and legacy block maps via inode flags).

**Extension and MIME type.** `.img`, `.ext4` (raw volume image), `application/octet-stream`.

**Specification.** [SOURCE 1] Linux kernel documentation `Documentation/filesystems/ext4/super.rst` (`struct ext4_super_block`) and [SOURCE 2] `Documentation/filesystems/ext4/inodes.rst`.

**Posters.** [TESTED] none.

## Structure

[TESTED] This 2,048-byte sample (`sample_ext4_superblock.bin`) is a **cut-out** of bytes `0–2047` (1,024 bytes of boot padding followed by the 1,024-byte primary superblock at true offset `1024`) taken from a full 2 MiB (`2,097,152`-byte, `512`-block, `4 KiB`/block) synthetic ext4 volume verified cleanly with `e2fsck -n -f` (`1.47.0`, exit 0), `dumpe2fs -h` and The Sleuth Kit `fsstat`. Because the block group descriptor table, bitmaps, inode table and data blocks are omitted, this cut-out cannot be opened as a disk. True offsets (`0–2047`) are preserved.

Commands used to create and verify the full 2 MiB synthetic image in a temporary directory:

```bash
python3.12 docs/anatomy/research/ext4-check.py   # reconstructs the full 2 MiB ext4 image in a temp dir and runs e2fsck -n -f, dumpe2fs -h and fsstat
```

Run `python3 docs/anatomy/research/ext4-check.py` to emit and check this specimen.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 1024 | gap | Group 0 padding | [TESTED] 1,024 zero bytes. Reserved 1 KiB boot-sector area preceding the primary superblock at byte 1024. |
| 1024 | 4 | len | s_inodes_count | [TESTED] 128 inodes. Total inode count. |
| 1028 | 4 | len | s_blocks_count_lo | [TESTED] 512 blocks (2 MiB). Lower 32 bits of total block count. |
| 1032 | 4 | len | s_r_blocks_count_lo | [TESTED] 0 blocks. Blocks reserved for the super-user. |
| 1036 | 4 | len | s_free_blocks_count_lo | [TESTED] 499 free blocks. Lower 32 bits of free block count. |
| 1040 | 4 | len | s_free_inodes_count | [TESTED] 118 free inodes. Total free inode count. |
| 1044 | 4 | hdr | s_first_data_block | [TESTED] 0. First data block (0 for 4 KiB blocks, 1 for 1 KiB blocks). |
| 1048 | 4 | len | s_log_block_size | [TESTED] 2 (4,096 bytes). Block size is 2^(10 + s_log_block_size) = 4,096 bytes. |
| 1052 | 4 | len | s_log_cluster_size | [TESTED] 2 (4,096 bytes). Cluster size exponent (equals s_log_block_size without bigalloc). |
| 1056 | 4 | len | s_blocks_per_group | [TESTED] 32,768 blocks. Blocks per block group. |
| 1060 | 4 | len | s_clusters_per_group | [TESTED] 32,768 clusters. Clusters per block group. |
| 1064 | 4 | len | s_inodes_per_group | [TESTED] 128 inodes. Inodes per block group. |
| 1068 | 4 | hdr | s_mtime | [TESTED] 0 (never mounted). Last mount timestamp (Unix seconds). |
| 1072 | 4 | hdr | s_wtime | [TESTED] 1735689600 (2025-01-01 UTC). Last write timestamp (Unix seconds). |
| 1076 | 4 | hdr | s_mnt_count / s_max_mnt_count | [TESTED] 0 mounts / mount-count check disabled (raw 0xFFFF). Mount count and signed max-mount limit (-1 / raw 0xFFFF disables mount-count fsck). |
| 1080 | 2 | sig | s_magic | [TESTED] 0xEF53 (53 EF). Mandatory ext2/ext3/ext4 superblock magic at superblock offset 0x38 (file offset 1080). |
| 1082 | 2 | hdr | s_state | [TESTED] 1 (cleanly unmounted). File system state flags. |
| 1084 | 2 | hdr | s_errors | [TESTED] 1 (continue). Error-handling policy. |
| 1086 | 2 | hdr | s_minor_rev_level | [TESTED] 0. Minor revision level. |
| 1088 | 8 | hdr | s_lastcheck / s_checkinterval | [TESTED] 2025-01-01 UTC / 0. Last fsck timestamp and interval. |
| 1096 | 4 | hdr | s_creator_os | [TESTED] 0 (Linux). Operating system that created the file system. |
| 1100 | 4 | hdr | s_rev_level | [TESTED] 1 (EXT4_DYNAMIC_REV). Dynamic revision enabling variable inode size and feature flags. |
| 1104 | 4 | hdr | s_def_resuid / s_def_resgid | [TESTED] 0 / 0. Default UID and GID for reserved blocks. |
| 1108 | 4 | hdr | s_first_ino | [TESTED] 11. First non-reserved inode number (1–10 reserved; 2 is root). |
| 1112 | 2 | len | s_inode_size | [TESTED] 256 bytes. Byte size of each inode structure. |
| 1114 | 2 | hdr | s_block_group_nr | [TESTED] 0. Block group holding this superblock copy. |
| 1116 | 4 | hdr | s_feature_compat | [TESTED] 0x00000000. Compatible feature flags. |
| 1120 | 4 | hdr | s_feature_incompat | [TESTED] 0x00000042 (FILETYPE | EXTENTS). Incompatible feature flags required to mount. |
| 1124 | 4 | hdr | s_feature_ro_compat | [TESTED] 0x00000002 (LARGE_FILE). Read-only compatible feature flags. |
| 1128 | 16 | hdr | s_uuid | [TESTED] 12345678-9abc-def0-1234-56789abcdef0. 128-bit volume UUID. |
| 1144 | 16 | str | s_volume_name | [TESTED] CODEXEXT4. 16-byte NUL-padded volume label. |
| 1160 | 118 | gap | Last mounted and journal fields | [TESTED] 118 zero bytes. Unused last-mounted path, preallocation hints, journal UUID/inode and HTREE hash seed. |
| 1278 | 2 | len | s_desc_size | [TESTED] 32 bytes. Block group descriptor size in bytes. |
| 1280 | 8 | gap | Mount options and first meta bg | [TESTED] 8 zero bytes. Default mount options and first meta block group. |
| 1288 | 4 | hdr | s_mkfs_time | [TESTED] 1735689600 (2025-01-01 UTC). File system creation timestamp (Unix seconds). |
| 1292 | 80 | gap | Journal backup and 64-bit high counts | [TESTED] 80 zero bytes. Journal backup blocks, high 32-bit block counts and 64-bit metadata fields. |
| 1372 | 4 | len | s_min_extra_isize / s_want_extra_isize | [TESTED] 32 / 32 bytes. Minimum and desired extra inode bytes beyond 128-byte base inode. |
| 1376 | 21 | gap | Flags, RAID and flex_bg fields | [TESTED] 21 zero bytes. Miscellaneous flags, RAID stride/stripe width and flex_bg log size. |
| 1397 | 1 | hdr | s_checksum_type | [TESTED] 1 (CRC32C). Metadata checksum algorithm identifier (used when METADATA_CSUM is enabled). |
| 1398 | 650 | gap | Remaining superblock fields and padding | [TESTED] 650 zero bytes. Unused quota, encryption, snapshot fields and trailing reserved padding through offset 2047. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] ext4 reserves the first 1,024 bytes for boot code; this sample fills that space with zeroes, and the primary superblock starts at byte 1024.
2. [TESTED] Bytes 1024–1067 declare 128 inodes, 512 blocks of 4,096 bytes (2 MiB total), 499 free blocks and 118 free inodes.
3. [TESTED] Offset 1080 (superblock +0x38) holds the classic ext2/3/4 magic 0xEF53 (bytes 53 EF), clean state 1 and dynamic revision 1.
4. [TESTED] Feature bitmasks enable directory filetypes and ext4 extent trees (0x42), followed by the 128-bit UUID and volume label CODEXEXT4.
5. [TESTED] Bytes 1160–2047 hold descriptor size (32 B), creation time (2025-01-01 UTC), extra inode sizes (32 B) and reserved superblock fields.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] The primary superblock starts at byte `1024` regardless of block size, reserving bytes `0–1023` for boot code (zeroed in this sample).
- [SOURCE 1] Three separate 32-bit feature bitmasks control compatibility: a kernel refuses to mount if an unknown `incompat` bit is set, mounts read-only if an unknown `ro_compat` bit is set, and ignores unknown `compat` bits.
- [SOURCE 1] When `EXT4_FEATURE_RO_COMPAT_METADATA_CSUM` is enabled, `s_checksum` at superblock offset `0x3FC` checks the superblock, while inodes, group descriptors, bitmaps and extent blocks carry their own CRC32C fields; file data is not checksummed. Metadata checksums are disabled in this sample (`s_checksum` is 0).
- [TESTED] This sample is a 2,048-byte cut-out from a 2 MiB volume and cannot be opened as a disk.

## Questions and answers

**Why does the ext4 superblock start at byte 1024 instead of byte 0?** [SOURCE 1] Bytes `0–1023` are reserved for legacy boot-loader code so a volume can remain bootable without colliding with file system metadata.

**How do ext2, ext3 and ext4 share the same `0xEF53` magic?** [SOURCE 1] All three use `0xEF53` at superblock offset `0x38` (file offset `1080`). Readers distinguish them through the `s_feature_compat`, `s_feature_incompat` and `s_feature_ro_compat` bitmasks — for example, `EXTENTS` (`0x40` in `incompat`) marks an ext4 volume that permits extent trees.

**What does `s_log_block_size = 2` mean?** [SOURCE 1] Block size is calculated as 2 to the power of (10 + s_log_block_size) bytes, so `0` gives 1 KiB (2 to the power of 10), `1` gives 2 KiB (2 to the power of 11) and `2` gives 4 KiB (2 to the power of 12).

**Does ext4 include a checksum?** [SOURCE 1] Optionally, for metadata: when `METADATA_CSUM` is set, `s_checksum` at superblock offset `0x3FC` stores a CRC32C checksum for the superblock (`s_checksum_type = 1`), and inodes, group descriptors, bitmaps and extent blocks carry their own CRC32C fields. File data blocks are not checksummed, and metadata checksums are disabled in this sample.

## Web references

- [SOURCE 1] [Linux kernel ext4 Super Block documentation (`super.rst`)](https://raw.githubusercontent.com/torvalds/linux/master/Documentation/filesystems/ext4/super.rst) (opened 2026-12-30; `struct ext4_super_block` layout and feature flags)
- [SOURCE 2] [Linux kernel ext4 Inodes documentation (`inodes.rst`)](https://raw.githubusercontent.com/torvalds/linux/master/Documentation/filesystems/ext4/inodes.rst) (opened 2026-12-30; inode table and extent header structure)
