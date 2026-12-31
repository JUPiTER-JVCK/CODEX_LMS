"""Build and verify a 4,096-byte APFS container superblock (nx_superblock_t) cut-out."""

import struct
import sys

from fixed_bytes_d import APFS
from research_model import Sample, require


def fletcher64(data):
    s1 = s2 = 0
    for i in range(0, len(data), 4):
        w, = struct.unpack_from("<I", data, i)
        s1 = (s1 + w) % 0xFFFFFFFF
        s2 = (s2 + s1) % 0xFFFFFFFF
    c1 = 0xFFFFFFFF - ((s1 + s2) % 0xFFFFFFFF)
    c2 = 0xFFFFFFFF - ((s1 + c1) % 0xFFFFFFFF)
    return (c2 << 32) | c1


def make_sample():
    b = APFS
    s = Sample("sample_apfs_nxsb.bin", "apfs")

    s.group("Object header (obj_phys_t)")
    s.add("chk", "o_cksum", "0x7194E02BF9A8DFF4", "Fletcher-64 checksum over bytes 8–4095 of the block.", b[0:8])
    s.add("hdr", "o_oid", "1", "Object identifier of the container superblock.", b[8:16])
    s.add("hdr", "o_xid", "1", "Transaction identifier (copy-on-write generation).", b[16:24])
    s.add("hdr", "o_type", "0x80000001 (OBJ_EPHEMERAL | OBJECT_TYPE_NX_SUPERBLOCK)",
          "Object flags (0x80000000 = OBJ_EPHEMERAL) and type (1 = OBJECT_TYPE_NX_SUPERBLOCK).", b[24:28])
    s.add("hdr", "o_subtype", "0", "Object subtype (0 for container superblock).", b[28:32])

    s.group("Container identity and geometry")
    s.add("sig", "nx_magic", "NXSB ('BSXN')", "4-byte ASCII magic identifying an APFS container superblock.", b[32:36])
    s.add("len", "nx_block_size", "4,096 bytes", "Container block size in bytes.", b[36:40])
    s.add("len", "nx_block_count", "32,768 blocks (128 MiB)", "Total number of blocks in the full container.", b[40:48])
    s.add("hdr", "nx_features / ro_compat", "0 / 0", "Optional and read-only compatible feature flags.", b[48:64])
    s.add("hdr", "nx_incompatible_features", "0x02 (NX_INCOMPAT_VERSION2)", "Incompatible container feature bitmask.", b[64:72])
    s.add("hdr", "nx_uuid", "12345678-9abc-def0-1234-56789abcdef0", "128-bit container UUID.", b[72:88])
    s.add("hdr", "nx_next_oid / nx_next_xid", "1124 / 2", "Next allocatable object ID and transaction ID.", b[88:104])

    s.group("Checkpoint areas and core OIDs")
    s.add("len", "nx_xp_desc_blocks / data_blocks", "64 / 5,904 blocks", "Sizes of the checkpoint descriptor and checkpoint data areas.", b[104:112])
    s.add("hdr", "nx_xp_desc_base / data_base", "Block 1 / Block 65", "Physical starting block addresses of the checkpoint areas.", b[112:128])
    s.add("hdr", "Checkpoint ring cursors", "desc next=2 idx=0 len=2; data next=4 idx=0 len=4",
          "Active checkpoint descriptor and data ring buffer indices and lengths.", b[128:152])
    s.add("hdr", "nx_spaceman_oid", "1024 (0x400)", "Ephemeral OID of the space manager.", b[152:160])
    s.add("hdr", "nx_omap_oid", "20000 (0x4E20)", "Physical OID of the container object map (omap).", b[160:168])
    s.add("hdr", "nx_reaper_oid", "1025 (0x401)", "Ephemeral OID of the container reaper.", b[168:176])
    s.add("hdr", "nx_test_type / nx_max_file_systems", "0 / 1 volume", "Test type (0) and maximum volume count in this container.", b[176:184])
    s.add("hdr", "nx_fs_oid[0]", "1026 (0x402)",
          "Virtual OID of Volume 1 (the volume name lives in the separate volume superblock, omitted from this cut-out).", b[184:192])

    s.group("Remaining volume slots, counters and block padding")
    s.add("gap", "nx_fs_oid[1..99], counters and zero fields", "1,120 zero bytes",
          "Unused volume OID slots, zero counters, EFI jumpstart, fusion UUID and keylocker fields.", b[192:1312])
    s.add("hdr", "nx_ephemeral_info[0]", "0x000800040001", "Ephemeral object pool parameters.", b[1312:1320])
    s.add("gap", "Trailing superblock fields and padding", "2,776 zero bytes",
          "Remaining zero fields and padding to the 4,096-byte block boundary.", b[1320:4096])

    s.step("Object header (obj_phys_t)",
           "Most APFS metadata blocks begin with a 32-byte obj_phys_t header starting with an 8-byte Fletcher-64 checksum over bytes 8–4095 (except OBJ_NOHEADER objects such as the space manager bitmap).")
    s.step("Container identity and geometry",
           "Offset 32 carries 'NXSB', 4,096-byte block size, 32,768 blocks (128 MiB full container) and the container UUID.")
    s.step("Checkpoint areas and core OIDs",
           "Bytes 104–191 locate the checkpoint descriptor/data rings, space manager (1024), container omap (20000), reaper (1025) and Volume 1 (1026).")
    s.step("Remaining volume slots, counters and block padding",
           "Bytes 192–4095 hold the remaining 99 empty volume slots, ephemeral pool info and zero padding to the 4 KiB block boundary.")
    return s


def verify(s):
    b = bytes(s.data)
    require(len(b) == 4096, "APFS container superblock must be 4096 bytes")
    cksum, oid, xid, otype, osub = struct.unpack_from("<QQQII", b, 0)
    require(fletcher64(b[8:]) == cksum, "APFS Fletcher-64 checksum mismatch")
    require((oid, xid, otype, osub) == (1, 1, 0x80000001, 0), "APFS obj_phys_t mismatch")
    require(b[32:36] == b"NXSB", "Bad NX_MAGIC")
    bs, bcnt = struct.unpack_from("<IQ", b, 36)
    require((bs, bcnt) == (4096, 32768), "APFS block size/count mismatch")
    print("PASS Fletcher-64 + nx_superblock_t", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
