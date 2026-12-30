"""Build and verify a 2,048-byte ext4 boot-padding + superblock cut-out."""

from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile

from fixed_bytes_d import EXT4
from research_model import Sample, require


def make_sample():
    b = EXT4
    s = Sample("sample_ext4_superblock.bin", "ext4")

    s.group("Boot padding (bytes 0–1023)")
    s.add("gap", "Group 0 padding", "1,024 zero bytes",
          "Reserved 1 KiB boot-sector area preceding the primary superblock at byte 1024.", b[0:1024])

    s.group("Superblock geometry (offset 1024)")
    s.add("len", "s_inodes_count", "128 inodes", "Total inode count.", b[1024:1028])
    s.add("len", "s_blocks_count_lo", "512 blocks (2 MiB)", "Lower 32 bits of total block count.", b[1028:1032])
    s.add("len", "s_r_blocks_count_lo", "0 blocks", "Blocks reserved for the super-user.", b[1032:1036])
    s.add("len", "s_free_blocks_count_lo", "499 free blocks", "Lower 32 bits of free block count.", b[1036:1040])
    s.add("len", "s_free_inodes_count", "118 free inodes", "Total free inode count.", b[1040:1044])
    s.add("hdr", "s_first_data_block", "0", "First data block (0 for 4 KiB blocks, 1 for 1 KiB blocks).", b[1044:1048])
    s.add("len", "s_log_block_size", "2 (4,096 bytes)", "Block size is 2^(10 + s_log_block_size) = 4,096 bytes.", b[1048:1052])
    s.add("len", "s_log_cluster_size", "2 (4,096 bytes)", "Cluster size exponent (equals s_log_block_size without bigalloc).", b[1052:1056])
    s.add("len", "s_blocks_per_group", "32,768 blocks", "Blocks per block group.", b[1056:1060])
    s.add("len", "s_clusters_per_group", "32,768 clusters", "Clusters per block group.", b[1060:1064])
    s.add("len", "s_inodes_per_group", "128 inodes", "Inodes per block group.", b[1064:1068])

    s.group("State, magic and revision")
    s.add("hdr", "s_mtime", "0 (never mounted)", "Last mount timestamp (Unix seconds).", b[1068:1072])
    s.add("hdr", "s_wtime", "1735689600 (2025-01-01 UTC)", "Last write timestamp (Unix seconds).", b[1072:1076])
    s.add("hdr", "s_mnt_count / s_max_mnt_count", "0 mounts / mount-count check disabled (raw 0xFFFF)",
          "Mount count and signed max-mount limit (-1 / raw 0xFFFF disables mount-count fsck).", b[1076:1080])
    s.add("sig", "s_magic", "0xEF53 (53 EF)", "Mandatory ext2/ext3/ext4 superblock magic at superblock offset 0x38 (file offset 1080).", b[1080:1082])
    s.add("hdr", "s_state", "1 (cleanly unmounted)", "File system state flags.", b[1082:1084])
    s.add("hdr", "s_errors", "1 (continue)", "Error-handling policy.", b[1084:1086])
    s.add("hdr", "s_minor_rev_level", "0", "Minor revision level.", b[1086:1088])
    s.add("hdr", "s_lastcheck / s_checkinterval", "2025-01-01 UTC / 0", "Last fsck timestamp and interval.", b[1088:1096])
    s.add("hdr", "s_creator_os", "0 (Linux)", "Operating system that created the file system.", b[1096:1100])
    s.add("hdr", "s_rev_level", "1 (EXT4_DYNAMIC_REV)", "Dynamic revision enabling variable inode size and feature flags.", b[1100:1104])
    s.add("hdr", "s_def_resuid / s_def_resgid", "0 / 0", "Default UID and GID for reserved blocks.", b[1104:1108])

    s.group("Features, UUID and label")
    s.add("hdr", "s_first_ino", "11", "First non-reserved inode number (1–10 reserved; 2 is root).", b[1108:1112])
    s.add("len", "s_inode_size", "256 bytes", "Byte size of each inode structure.", b[1112:1114])
    s.add("hdr", "s_block_group_nr", "0", "Block group holding this superblock copy.", b[1114:1116])
    s.add("hdr", "s_feature_compat", "0x00000000", "Compatible feature flags.", b[1116:1120])
    s.add("hdr", "s_feature_incompat", "0x00000042 (FILETYPE | EXTENTS)", "Incompatible feature flags required to mount.", b[1120:1124])
    s.add("hdr", "s_feature_ro_compat", "0x00000002 (LARGE_FILE)", "Read-only compatible feature flags.", b[1124:1128])
    s.add("hdr", "s_uuid", "12345678-9abc-def0-1234-56789abcdef0", "128-bit volume UUID.", b[1128:1144])
    s.add("str", "s_volume_name", "CODEXEXT4", "16-byte NUL-padded volume label.", b[1144:1160])

    s.group("Extended superblock fields")
    s.add("gap", "Last mounted and journal fields", "118 zero bytes",
          "Unused last-mounted path, preallocation hints, journal UUID/inode and HTREE hash seed.", b[1160:1278])
    s.add("len", "s_desc_size", "32 bytes", "Block group descriptor size in bytes.", b[1278:1280])
    s.add("gap", "Mount options and first meta bg", "8 zero bytes", "Default mount options and first meta block group.", b[1280:1288])
    s.add("hdr", "s_mkfs_time", "1735689600 (2025-01-01 UTC)", "File system creation timestamp (Unix seconds).", b[1288:1292])
    s.add("gap", "Journal backup and 64-bit high counts", "80 zero bytes",
          "Journal backup blocks, high 32-bit block counts and 64-bit metadata fields.", b[1292:1372])
    s.add("len", "s_min_extra_isize / s_want_extra_isize", "32 / 32 bytes",
          "Minimum and desired extra inode bytes beyond 128-byte base inode.", b[1372:1376])
    s.add("gap", "Flags, RAID and flex_bg fields", "21 zero bytes",
          "Miscellaneous flags, RAID stride/stripe width and flex_bg log size.", b[1376:1397])
    s.add("hdr", "s_checksum_type", "1 (CRC32C)", "Metadata checksum algorithm identifier (used when METADATA_CSUM is enabled).", b[1397:1398])
    s.add("gap", "Remaining superblock fields and padding", "650 zero bytes",
          "Unused quota, encryption, snapshot fields and trailing reserved padding through offset 2047.", b[1398:2048])

    s.step("Boot padding (bytes 0–1023)",
           "ext4 reserves the first 1,024 bytes for boot code; this sample fills that space with zeroes, and the primary superblock starts at byte 1024.")
    s.step("Superblock geometry (offset 1024)",
           "Bytes 1024–1067 declare 128 inodes, 512 blocks of 4,096 bytes (2 MiB total), 499 free blocks and 118 free inodes.")
    s.step("State, magic and revision",
           "Offset 1080 (superblock +0x38) holds the classic ext2/3/4 magic 0xEF53 (bytes 53 EF), clean state 1 and dynamic revision 1.")
    s.step("Features, UUID and label",
           "Feature bitmasks enable directory filetypes and ext4 extent trees (0x42), followed by the 128-bit UUID and volume label CODEXEXT4.")
    s.step("Extended superblock fields",
           "Bytes 1160–2047 hold descriptor size (32 B), creation time (2025-01-01 UTC), extra inode sizes (32 B) and reserved superblock fields.")
    return s


def verify(s):
    b = bytes(s.data)
    require(len(b) == 2048, "ext4 cut-out must be 2048 bytes")
    require(b[:1024] == bytes(1024), "Boot padding must be zero")
    sb = b[1024:2048]
    inodes, blocks = struct.unpack_from("<II", sb, 0)
    log_bs, = struct.unpack_from("<I", sb, 0x18)
    magic, = struct.unpack_from("<H", sb, 0x38)
    incompat, = struct.unpack_from("<I", sb, 0x60)
    require((inodes, blocks, log_bs, magic, incompat) == (128, 512, 2, 0xEF53, 0x42), "ext4 superblock mismatch")

    blk = 1024 << log_bs
    ts = 1735689600
    bgd = bytearray(blk)
    struct.pack_into("<IIIHHH", bgd, 0, 2, 3, 4, blocks - 13, inodes - 10, 1)
    bbm = bytearray(blk)
    for i in range(13):
        bbm[i // 8] |= 1 << (i % 8)
    for i in range(blocks, blk * 8):
        bbm[i // 8] |= 1 << (i % 8)
    ibm = bytearray(blk)
    for i in range(10):
        ibm[i // 8] |= 1 << (i % 8)
    for i in range(inodes, blk * 8):
        ibm[i // 8] |= 1 << (i % 8)
    itable = bytearray(8 * blk)
    off = 256  # inode 2 (root)
    struct.pack_into("<HHI", itable, off, 0x41ED, 0, blk)
    struct.pack_into("<IIII", itable, off + 8, ts, ts, ts, 0)
    struct.pack_into("<HHII", itable, off + 0x18, 0, 2, 8, 0x00080000)
    struct.pack_into("<HHHHI", itable, off + 0x28, 0xF30A, 1, 4, 0, 0)
    struct.pack_into("<IHHI", itable, off + 0x28 + 12, 0, 1, 0, 12)
    struct.pack_into("<H", itable, off + 0x80, 32)
    rdir = bytearray(blk)
    struct.pack_into("<IHBB", rdir, 0, 2, 12, 1, 2)
    rdir[8:9] = b"."
    struct.pack_into("<IHBB", rdir, 12, 2, blk - 12, 2, 2)
    rdir[20:22] = b".."

    with tempfile.TemporaryDirectory() as td:
        img = Path(td) / "ext4.img"
        with img.open("wb") as f:
            f.truncate(blocks * blk)
            f.seek(0)
            f.write(b)
            f.seek(1 * blk)
            f.write(bgd)
            f.seek(2 * blk)
            f.write(bbm)
            f.seek(3 * blk)
            f.write(ibm)
            f.seek(4 * blk)
            f.write(itable)
            f.seek(12 * blk)
            f.write(rdir)
        if shutil.which("e2fsck"):
            res = subprocess.run(["e2fsck", "-n", "-f", str(img)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            require("10/128 files" in res.stdout and "13/512 blocks" in res.stdout, f"Unexpected e2fsck output: {res.stdout}")
            print("PASS e2fsck -n -f", file=sys.stderr)
        else:
            print("SKIP e2fsck: command not installed", file=sys.stderr)
        if shutil.which("dumpe2fs"):
            res = subprocess.run(["dumpe2fs", "-h", str(img)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            require("0xEF53" in res.stdout and "CODEXEXT4" in res.stdout, "Unexpected dumpe2fs output")
            print("PASS dumpe2fs -h", file=sys.stderr)
        else:
            print("SKIP dumpe2fs: command not installed", file=sys.stderr)
        if shutil.which("fsstat"):
            res = subprocess.run(["fsstat", str(img)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            require("File System Type: Ext4" in res.stdout and "CODEXEXT4" in res.stdout, "Unexpected fsstat output")
            print("PASS fsstat (Sleuth Kit)", file=sys.stderr)
        else:
            print("SKIP fsstat: command not installed", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
