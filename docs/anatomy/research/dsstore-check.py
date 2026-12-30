"""Build and verify two cut-outs from a synthetic 16,388-byte .DS_Store file."""

import struct
from fixed_bytes_d import DSSTORE_HDR, DSSTORE_LEAF
from research_model import Sample, finish_samples, require


def make_header():
    b = DSSTORE_HDR
    s = Sample("dsstore_header.bin", "dsstore")

    s.group("Prefix and Bud1 header (36 bytes)")
    s.add("sig", "Alignment prefix", "0x00000001", "Fixed 4-byte prefix; all buddy-allocator offsets are relative to byte 4.", b[0:4])
    s.add("sig", "Buddy magic", "Bud1 (42 75 64 31)", "Buddy-allocator header signature.", b[4:8])
    s.add("len", "Bookkeeping offset", "0x00000800 (file 0x0804)", "Allocator-relative offset to the bookkeeping metadata block.", b[8:12])
    s.add("len", "Bookkeeping size", "0x00000800 (2,048 bytes)", "Size of the bookkeeping metadata block.", b[12:16])
    s.add("chk", "Duplicate offset", "0x00000800 (matches)", "Second copy of the bookkeeping offset; Finder refuses to read the file if they differ.", b[16:20])
    s.add("hdr", "Unknown header tail", "16 bytes", "16-byte unknown tail of the 32-byte header block.", b[20:36])

    s.group("DSDB master record (20 bytes in a 32-byte allocation)")
    s.add("len", "DSDB root block ID", "2 (file 0x2004)", "Buddy block index of the B-tree root node.", b[36:40])
    s.add("hdr", "Internal levels", "0 (height 1)", "Number of internal B-tree levels; 0 means the root is a leaf.", b[40:44])
    s.add("len", "Record count", "2", "Total number of Finder attribute records in the tree.", b[44:48])
    s.add("len", "Node count", "1", "Number of B-tree nodes excluding this DSDB header block.", b[48:52])
    s.add("len", "Page size", "0x00001000 (4,096 bytes)", "Observed value 0x1000, presumed B-tree node page size.", b[52:56])
    s.add("gap", "Block padding", "12 zero bytes", "Unused tail rounding the 20-byte DSDB master record to a 32-byte buddy allocation.", b[56:68])

    s.step("Prefix and Bud1 header (36 bytes)",
           "Bytes 0–35 hold the 4-byte alignment prefix (1) and the 32-byte Bud1 header with its duplicated 0x800 bookkeeping offset.")
    s.step("DSDB master record (20 bytes in a 32-byte allocation)",
           "Bytes 36–67 hold the 20-byte DSDB B-tree master record in a 32-byte allocation: root block 2, 0 internal levels, 2 records, 1 node, observed 0x1000 page size and 12 padding bytes.")
    return s


def make_leaf():
    b = DSSTORE_LEAF
    s = Sample("dsstore_leaf.bin", "dsstore")

    s.group("B-tree node header (8 bytes)")
    s.add("hdr", "Rightmost child P", "0 (leaf node)", "Zero marks a leaf node; non-zero gives the rightmost child block ID.", b[0:4])
    s.add("len", "Record count", "2", "Number of attribute records stored in this node.", b[4:8])

    s.group("Record 0: Iloc (50 bytes)")
    s.add("str", "Record 0 filename", "'codex.txt' (9 UTF-16BE chars)", "4-byte character count followed by big-endian UTF-16 filename.", b[8:30])
    s.add("sig", "Record 0 structure / type", "Iloc / blob", "FourCharCode structure ID (icon location) and data type.", b[30:38])
    s.add("dat", "Record 0 Iloc payload", "len=16, x=100, y=120", "4-byte blob length plus 16-byte icon centre coordinates and tail.", b[38:58])

    s.group("Record 1: cmmt (58 bytes)")
    s.add("str", "Record 1 filename", "'codex.txt' (9 UTF-16BE chars)", "4-byte character count followed by big-endian UTF-16 filename.", b[58:80])
    s.add("sig", "Record 1 structure / type", "cmmt / ustr", "FourCharCode structure ID (Spotlight comment) and Unicode string type.", b[80:88])
    s.add("str", "Record 1 cmmt payload", "'CODEX sample' (12 UTF-16BE chars)", "4-byte character count followed by big-endian UTF-16 string.", b[88:116])

    s.step("B-tree node header (8 bytes)",
           "Bytes 0–7 (file offset 0x2004) open the leaf node: P=0 confirms a leaf and count=2 lists two records.")
    s.step("Record 0: Iloc (50 bytes)",
           "Bytes 8–57 store the Iloc blob for 'codex.txt', placing its icon centre at x=100, y=120.")
    s.step("Record 1: cmmt (58 bytes)",
           "Bytes 58–115 store the cmmt Unicode string 'CODEX sample' for 'codex.txt'.")
    return s


def verify(hdr, leaf):
    h = bytes(hdr.data)
    l = bytes(leaf.data)
    require(len(h) == 68 and len(l) == 116, "Unexpected .DS_Store cut-out length")
    prefix, magic, off1, sz, off2 = struct.unpack_from(">I4sIII", h, 0)
    require(prefix == 1 and magic == b"Bud1", "Bad Bud1 prefix or magic")
    require(off1 == off2 == 0x800 and sz == 0x800, "Bookkeeping offset/size mismatch")
    dsdb = struct.unpack_from(">5I", h, 36)
    require(dsdb == (2, 0, 2, 1, 0x1000), f"Unexpected DSDB master block: {dsdb}")
    p, cnt = struct.unpack_from(">II", l, 0)
    require(p == 0 and cnt == 2, "Leaf node header mismatch")
    require(l[12:30].decode("utf-16-be") == "codex.txt", "Record 0 filename mismatch")
    require(l[30:38] == b"Ilocblob", "Record 0 type mismatch")
    x, y = struct.unpack_from(">II", l, 42)
    require((x, y) == (100, 120), "Iloc coordinates mismatch")
    require(l[62:80].decode("utf-16-be") == "codex.txt", "Record 1 filename mismatch")
    require(l[80:88] == b"cmmtustr", "Record 1 type mismatch")
    require(l[92:116].decode("utf-16-be") == "CODEX sample", "cmmt string mismatch")


if __name__ == "__main__":
    hdr = make_header()
    leaf = make_leaf()
    verify(hdr, leaf)
    finish_samples(__file__, [("sample", hdr), ("leaf", leaf)])
