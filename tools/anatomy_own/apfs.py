#!/usr/bin/env python3
"""Generate packages/anatomy/own/apfs.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "apfs",
        name="APFS",
        category="disks",
        exts=["img", "apfs", "dmg"],
        mime="application/octet-stream",
        summary=(
            "Apple File System (`APFS`) organises storage as a copy-on-write container (`NXSB`) "
            "hosting one or more volumes that share a single space pool; most metadata blocks "
            "start with a 32-byte `obj_phys_t` header carrying a Fletcher-64 checksum and "
            "transaction ID (`o_xid`), except objects marked `OBJ_NOHEADER` such as the space "
            "manager’s bitmap."
        ),
        sample_note=(
            "This sample (`sample_apfs_nxsb.bin`, 4,096 bytes) is a cut-out of Block 0 "
            "(`nx_superblock_t`, bytes 0 to 4095) taken from a full 128 MiB (134,217,728-byte, "
            "32,768-block) synthetic APFS container. Because the checkpoint areas, object map and "
            "volume blocks are omitted, this cut-out cannot be opened as a disk. True offsets "
            "(0 to 4095) and the real Fletcher-64 checksum (`0x7194E02BF9A8DFF4`) are preserved. "
            "Opening a container image of your own shows its raw bytes; this sheet has no "
            "built-in parser for other APFS images."
        ),
        sample_label="Block 0 (NXSB superblock) cut-out from a 128 MiB container (4,096 bytes)",
        spec_intro=[
            "Specification: Apple Inc., Apple File System Reference (22 June 2020), Objects (`obj_phys_t`), EFI Jumpstart (Fletcher-64 verification) and Container (`nx_superblock_t`).",
        ],
        spec_mapped=[
            "32-byte `obj_phys_t` header: 8-byte Fletcher-64 `o_cksum` (`0x7194E02BF9A8DFF4`), `o_oid` (`1`), `o_xid` (`1`), `o_type` (`0x80000001`, `OBJ_EPHEMERAL` | `OBJECT_TYPE_NX_SUPERBLOCK`) and `o_subtype` (`0`).",
            "Container header at offset 32: `nx_magic` (`NXSB`), `nx_block_size` (`4,096`), `nx_block_count` (`32,768` blocks = 128 MiB), `nx_incompatible_features` (`0x02`), 128-bit `nx_uuid` and `nx_next_oid` / `nx_next_xid` (`1124` / `2`).",
            "Checkpoint descriptor and data ring pointers, `nx_spaceman_oid` (`1024`), `nx_omap_oid` (`20000`), `nx_reaper_oid` (`1025`), `nx_fs_oid[0]` (`1026`) and `nx_ephemeral_info[0]`.",
        ],
        spec_limits=[
            "Block 0 holds a container superblock copy used to locate the checkpoint descriptor area (base `nx_xp_desc_base` and block count `nx_xp_desc_blocks` when contiguous); the authoritative superblock is the valid copy with the highest `o_xid`.",
            "Standard APFS metadata objects carry a Fletcher-64 checksum in `o_cksum`, but Apple’s specification defines an exception (`OBJ_NOHEADER`, `0x20000000`) for headerless metadata blocks such as the space manager’s bitmap. Regular user file data blocks are not checksummed by APFS (except sealed system volumes).",
            "This sample is a 4,096-byte Block 0 cut-out from a 128 MiB container and cannot be opened as a disk.",
            "This sheet maps its built-in generated sample only. Opening another container image shows raw bytes.",
        ],
        spec_links=[
            ("Apple File System Reference (PDF, 2020-06-22)", "https://developer.apple.com/support/downloads/Apple-File-System-Reference.pdf"),
        ],
        faq=[
            ("Why is `NXSB` at offset 32 instead of offset 0?",
             "Standard on-disk APFS metadata blocks (excluding `OBJ_NOHEADER` objects such as the space manager’s bitmap) start with the 32-byte `obj_phys_t` header (`o_cksum`, `o_oid`, `o_xid`, `o_type`, `o_subtype`), so format-specific fields begin at byte 32."),
            ("How does APFS verify metadata integrity?",
             "Each metadata block with an `obj_phys_t` header computes a 64-bit Fletcher-64 checksum over bytes 8 through `block_size - 1` and stores it in `o_cksum` (bytes 0 to 7). Objects flagged `OBJ_NOHEADER` (such as the space manager’s bitmap) omit `obj_phys_t` and therefore have no per-block Fletcher-64 header."),
            ("Why can multiple APFS volumes share free space?",
             "Space allocation belongs to the container (`nx_spaceman_oid`), not to individual volumes. Up to `NX_MAX_FILE_SYSTEMS` (100) volume OIDs are listed in `nx_fs_oid[]` and draw blocks from the same pool."),
            ("Does APFS include a checksum?",
             "Yes, for metadata blocks that carry an `obj_phys_t` header: bytes 0 to 7 store an 8-byte Fletcher-64 checksum covering the rest of the block. Headerless `OBJ_NOHEADER` objects (such as the space manager’s bitmap) and user file data blocks are not checksummed by default."),
        ],
        links=[
            ("Apple File System Reference (PDF, 2020-06-22)", "https://developer.apple.com/support/downloads/Apple-File-System-Reference.pdf"),
        ],
        imhex_topic="Disk and file systems/APFS",
        posters=[],
        home=[],
    )
