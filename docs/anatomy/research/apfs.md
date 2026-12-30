# Apple File System (APFS)

**Summary.** [SOURCE 1] Apple File System (`APFS`) organises storage as a copy-on-write *container* (`NXSB`) hosting one or more volumes that share a single space pool; most metadata blocks start with a 32-byte `obj_phys_t` header carrying a Fletcher-64 checksum and transaction ID (`o_xid`), except objects marked `OBJ_NOHEADER` such as the space manager’s bitmap.

**Extension and MIME type.** `.img`, `.apfs`, `.dmg` (container image), `application/octet-stream`.

**Specification.** [SOURCE 1] Apple Inc., *Apple File System Reference* (22 June 2020), *Objects* (`obj_phys_t`), *EFI Jumpstart* (Fletcher-64 verification) and *Container* (`nx_superblock_t`).

**Posters.** [TESTED] none.

## Structure

[TESTED] This 4,096-byte sample (`sample_apfs_nxsb.bin`) is a **cut-out** of Block 0 (`nx_superblock_t`, bytes `0–4095`) taken from a full 128 MiB (`134,217,728`-byte, `32,768`-block) synthetic APFS container created with `mkapfs` (`apfsprogs`) and verified cleanly with both `apfsck` (exit 0) and `fsapfsinfo` (`libfsapfs 20201107`, reading container UUID `12345678-9abc-def0-1234-56789abcdef0` and volume `CODEXAPFS`). Because the checkpoint areas, object map and volume blocks are omitted, this cut-out cannot be opened as a disk. True offsets (`0–4095`) and the real Fletcher-64 checksum (`0x7194E02BF9A8DFF4`) are preserved.

Commands used to create and verify the full 128 MiB synthetic image in a temporary directory:

```bash
truncate -s 128M apfs.img
mkapfs -L CODEXAPFS -U 12345678-9abc-def0-1234-56789abcdef0 -u 22345678-9abc-def0-1234-56789abcdef0 apfs.img
apfsck apfs.img
fsapfsinfo apfs.img
```

Run `python3 docs/anatomy/research/apfs-check.py` to emit and check this specimen.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 8 | chk | o_cksum | [TESTED] 0x7194E02BF9A8DFF4. Fletcher-64 checksum over bytes 8–4095 of the block. |
| 8 | 8 | hdr | o_oid | [TESTED] 1. Object identifier of the container superblock. |
| 16 | 8 | hdr | o_xid | [TESTED] 1. Transaction identifier (copy-on-write generation). |
| 24 | 4 | hdr | o_type | [TESTED] 0x80000001 (OBJ_EPHEMERAL | OBJECT_TYPE_NX_SUPERBLOCK). Object flags (0x80000000 = OBJ_EPHEMERAL) and type (1 = OBJECT_TYPE_NX_SUPERBLOCK). |
| 28 | 4 | hdr | o_subtype | [TESTED] 0. Object subtype (0 for container superblock). |
| 32 | 4 | sig | nx_magic | [TESTED] NXSB ('BSXN'). 4-byte ASCII magic identifying an APFS container superblock. |
| 36 | 4 | len | nx_block_size | [TESTED] 4,096 bytes. Container block size in bytes. |
| 40 | 8 | len | nx_block_count | [TESTED] 32,768 blocks (128 MiB). Total number of blocks in the full container. |
| 48 | 16 | hdr | nx_features / ro_compat | [TESTED] 0 / 0. Optional and read-only compatible feature flags. |
| 64 | 8 | hdr | nx_incompatible_features | [TESTED] 0x02 (NX_INCOMPAT_VERSION2). Incompatible container feature bitmask. |
| 72 | 16 | hdr | nx_uuid | [TESTED] 12345678-9abc-def0-1234-56789abcdef0. 128-bit container UUID. |
| 88 | 16 | hdr | nx_next_oid / nx_next_xid | [TESTED] 1124 / 2. Next allocatable object ID and transaction ID. |
| 104 | 8 | len | nx_xp_desc_blocks / data_blocks | [TESTED] 64 / 5,904 blocks. Sizes of the checkpoint descriptor and checkpoint data areas. |
| 112 | 16 | hdr | nx_xp_desc_base / data_base | [TESTED] Block 1 / Block 65. Physical starting block addresses of the checkpoint areas. |
| 128 | 24 | hdr | Checkpoint ring cursors | [TESTED] desc next=2 idx=0 len=2; data next=4 idx=0 len=4. Active checkpoint descriptor and data ring buffer indices and lengths. |
| 152 | 8 | hdr | nx_spaceman_oid | [TESTED] 1024 (0x400). Ephemeral OID of the space manager. |
| 160 | 8 | hdr | nx_omap_oid | [TESTED] 20000 (0x4E20). Physical OID of the container object map (omap). |
| 168 | 8 | hdr | nx_reaper_oid | [TESTED] 1025 (0x401). Ephemeral OID of the container reaper. |
| 176 | 8 | hdr | nx_test_type / nx_max_file_systems | [TESTED] 0 / 1 volume. Test type (0) and maximum volume count in this container. |
| 184 | 8 | hdr | nx_fs_oid[0] | [TESTED] 1026 (0x402). Virtual OID of Volume 1 (the volume name lives in the separate volume superblock, omitted from this cut-out). |
| 192 | 1120 | gap | nx_fs_oid[1..99], counters and zero fields | [TESTED] 1,120 zero bytes. Unused volume OID slots, zero counters, EFI jumpstart, fusion UUID and keylocker fields. |
| 1312 | 8 | hdr | nx_ephemeral_info[0] | [TESTED] 0x000800040001. Ephemeral object pool parameters. |
| 1320 | 2776 | gap | Trailing superblock fields and padding | [TESTED] 2,776 zero bytes. Remaining zero fields and padding to the 4,096-byte block boundary. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Most APFS metadata blocks begin with a 32-byte obj_phys_t header starting with an 8-byte Fletcher-64 checksum over bytes 8–4095 (except OBJ_NOHEADER objects such as the space manager bitmap).
2. [TESTED] Offset 32 carries 'NXSB', 4,096-byte block size, 32,768 blocks (128 MiB full container) and the container UUID.
3. [TESTED] Bytes 104–191 locate the checkpoint descriptor/data rings, space manager (1024), container omap (20000), reaper (1025) and Volume 1 (1026).
4. [TESTED] Bytes 192–4095 hold the remaining 99 empty volume slots, ephemeral pool info and zero padding to the 4 KiB block boundary.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] Block 0 holds a container superblock copy used to locate the checkpoint descriptor area (base `nx_xp_desc_base` and block count `nx_xp_desc_blocks` when contiguous); the authoritative superblock is the valid copy with the highest `o_xid`.
- [SOURCE 1] Standard APFS metadata objects carry a Fletcher-64 checksum in `o_cksum`, but Apple’s specification defines an exception (`OBJ_NOHEADER`, `0x20000000`) for headerless metadata blocks such as the space manager’s bitmap. Regular user file data blocks are not checksummed by APFS (except sealed system volumes).
- [TESTED] This sample is a 4,096-byte Block 0 cut-out from a 128 MiB container and cannot be opened as a disk.

## Questions and answers

**Why is `NXSB` at offset 32 instead of offset 0?** [SOURCE 1] Standard on-disk APFS metadata blocks (excluding `OBJ_NOHEADER` objects such as the space manager’s bitmap) start with the 32-byte `obj_phys_t` header (`o_cksum`, `o_oid`, `o_xid`, `o_type`, `o_subtype`), so format-specific fields begin at byte 32.

**How does APFS verify metadata integrity?** [SOURCE 1] Each metadata block with an `obj_phys_t` header computes a 64-bit Fletcher-64 checksum over bytes `8` through `block_size - 1` and stores it in `o_cksum` (bytes `0–7`). Objects flagged `OBJ_NOHEADER` (such as the space manager’s bitmap) omit `obj_phys_t` and therefore have no per-block Fletcher-64 header.

**Why can multiple APFS volumes share free space?** [SOURCE 1] Space allocation belongs to the container (`nx_spaceman_oid`), not to individual volumes. Up to `NX_MAX_FILE_SYSTEMS` (100) volume OIDs are listed in `nx_fs_oid[]` and draw blocks from the same pool.

**Does APFS include a checksum?** [SOURCE 1] Yes, for metadata blocks that carry an `obj_phys_t` header: bytes `0–7` store an 8-byte Fletcher-64 checksum covering the rest of the block. Headerless `OBJ_NOHEADER` objects (such as the space manager’s bitmap) and user file data blocks are not checksummed by default.

## Web references

- [SOURCE 1] [Apple File System Reference (PDF, 2020-06-22)](https://developer.apple.com/support/downloads/Apple-File-System-Reference.pdf) (opened 2026-12-30; *Objects* `obj_phys_t`, *Container* `nx_superblock_t` and Fletcher-64 checksum)
