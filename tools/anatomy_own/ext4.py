#!/usr/bin/env python3
"""Generate packages/anatomy/own/ext4.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "ext4",
        name="ext4",
        category="disks",
        exts=["img", "ext4"],
        mime="application/octet-stream",
        summary=(
            "Linux’s fourth extended file system (`ext4`) divides a volume into fixed-size block "
            "groups described by a 1,024-byte superblock starting at byte offset 1024, using "
            "magic `0xEF53`, feature bitmasks (`compat`, `incompat`, `ro_compat`) and extent trees "
            "(when enabled; individual inodes choose between extents and legacy block maps via "
            "inode flags)."
        ),
        sample_note=(
            "This sample (`sample_ext4_superblock.bin`, 2,048 bytes) is a cut-out of bytes 0 to "
            "2047 (1,024 bytes of boot padding followed by the 1,024-byte primary superblock at "
            "true offset 1024) taken from a full 2 MiB (2,097,152-byte, 512-block, 4 KiB/block) "
            "synthetic ext4 volume. Because the block group descriptor table, bitmaps, inode "
            "table and data blocks are omitted, this cut-out cannot be opened as a disk. Opening "
            "a volume image of your own shows its raw bytes; this sheet has no built-in parser "
            "for other ext4 images."
        ),
        sample_label="Bytes 0–2047 (padding and primary superblock) cut-out from a 2 MiB volume (2,048 bytes)",
        spec_intro=[
            "Specification: Linux kernel documentation `Documentation/filesystems/ext4/super.rst` (`struct ext4_super_block`) and `Documentation/filesystems/ext4/inodes.rst`.",
        ],
        spec_mapped=[
            "1,024-byte zero `Group 0 padding` reserving bytes 0 to 1023 for boot code.",
            "Superblock counts and geometry at offset 1024: `s_inodes_count` (`128`), `s_blocks_count_lo` (`512`), `s_log_block_size` (`2`, 4,096 bytes), `s_magic` (`0xEF53` at offset 1080), `s_state` (`1`, clean) and `s_rev_level` (`1`, dynamic).",
            "Feature flags (`s_feature_incompat` `0x00000042` for `FILETYPE` and `EXTENTS`, `s_feature_ro_compat` `0x00000002` for `LARGE_FILE`), 128-bit `s_uuid`, label `CODEXEXT4`, `s_desc_size` (`32`), `s_mkfs_time` (`2025-01-01 UTC`) and `s_checksum_type` (`1`, CRC32C).",
        ],
        spec_limits=[
            "The primary superblock starts at byte 1024 regardless of block size, reserving bytes 0 to 1023 for boot code (zeroed in this sample).",
            "Three separate 32-bit feature bitmasks control compatibility: a kernel refuses to mount if an unknown `incompat` bit is set, mounts read-only if an unknown `ro_compat` bit is set, and ignores unknown `compat` bits.",
            "When `EXT4_FEATURE_RO_COMPAT_METADATA_CSUM` is enabled, `s_checksum` at superblock offset `0x3FC` checks the superblock, while inodes, group descriptors, bitmaps and extent blocks carry their own CRC32C fields; file data is not checksummed. Metadata checksums are disabled in this sample (`s_checksum` is 0).",
            "This sample is a 2,048-byte cut-out from a 2 MiB volume and cannot be opened as a disk.",
            "This sheet maps its built-in generated sample only. Opening another volume image shows raw bytes.",
        ],
        spec_links=[
            ("Linux kernel ext4 Super Block documentation (super.rst)", "https://raw.githubusercontent.com/torvalds/linux/master/Documentation/filesystems/ext4/super.rst"),
            ("Linux kernel ext4 Inodes documentation (inodes.rst)", "https://raw.githubusercontent.com/torvalds/linux/master/Documentation/filesystems/ext4/inodes.rst"),
        ],
        faq=[
            ("Why does the ext4 superblock start at byte 1024 instead of byte 0?",
             "Bytes 0 to 1023 are reserved for legacy boot-loader code so a volume can remain bootable without colliding with file system metadata."),
            ("How do ext2, ext3 and ext4 share the same `0xEF53` magic?",
             "All three use `0xEF53` at superblock offset `0x38` (file offset 1080). Readers distinguish them through the `s_feature_compat`, `s_feature_incompat` and `s_feature_ro_compat` bitmasks; for example, `EXTENTS` (`0x40` in `incompat`) marks an ext4 volume that permits extent trees."),
            ("What does `s_log_block_size = 2` mean?",
             "Block size is calculated as 2 to the power of (10 + s_log_block_size) bytes, so `0` gives 1 KiB (2 to the power of 10), `1` gives 2 KiB (2 to the power of 11) and `2` gives 4 KiB (2 to the power of 12)."),
            ("Does ext4 include a checksum?",
             "Optionally, for metadata: when `METADATA_CSUM` is set, `s_checksum` at superblock offset `0x3FC` stores a CRC32C checksum for the superblock (`s_checksum_type = 1`), and inodes, group descriptors, bitmaps and extent blocks carry their own CRC32C fields. File data blocks are not checksummed, and metadata checksums are disabled in this sample."),
        ],
        links=[
            ("Linux kernel ext4 Super Block documentation (super.rst)", "https://raw.githubusercontent.com/torvalds/linux/master/Documentation/filesystems/ext4/super.rst"),
            ("Linux kernel ext4 Inodes documentation (inodes.rst)", "https://raw.githubusercontent.com/torvalds/linux/master/Documentation/filesystems/ext4/inodes.rst"),
        ],
        imhex_topic="Disk and file systems/EXT4",
        posters=[],
        home=[],
    )
