#!/usr/bin/env python3
"""Parse and verify the two synthetic .DS_Store cut-outs."""

import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fixed_bytes_d as fb  # noqa: E402
from _common import write_doc_table  # noqa: E402


def parse_header(data: bytes) -> dict:
    assert len(data) == 68
    prefix = struct.unpack(">I", data[0:4])[0]
    assert prefix == 1
    magic, off1, sz, off2 = struct.unpack(">4sIII", data[4:20])
    assert magic == b"Bud1"
    assert off1 == off2 == 0x800
    assert sz == 0x800
    root_blk, levels, rec_cnt, node_cnt, page_sz = struct.unpack(">5I", data[36:56])
    assert (root_blk, levels, rec_cnt, node_cnt, page_sz) == (2, 0, 2, 1, 0x1000)
    assert data[56:68] == b"\x00" * 12

    fields = [
        {"o": 0, "n": 4, "k": "sig", "name": "Alignment prefix", "val": "0x00000001", "desc": "Fixed 4-byte prefix; all buddy-allocator offsets are relative to byte 4.", "gi": 0},
        {"o": 4, "n": 4, "k": "sig", "name": "Buddy magic", "val": "Bud1 (42 75 64 31)", "desc": "Buddy-allocator header signature.", "gi": 0},
        {"o": 8, "n": 4, "k": "len", "name": "Bookkeeping offset", "val": "0x00000800 (file 0x0804)", "desc": "Allocator-relative offset to the bookkeeping metadata block.", "gi": 0},
        {"o": 12, "n": 4, "k": "len", "name": "Bookkeeping size", "val": "0x00000800 (2,048 bytes)", "desc": "Size of the bookkeeping metadata block.", "gi": 0},
        {"o": 16, "n": 4, "k": "chk", "name": "Duplicate offset", "val": "0x00000800 (matches)", "desc": "Second copy of the bookkeeping offset; Finder rejects mismatches.", "gi": 0},
        {"o": 20, "n": 16, "k": "hdr", "name": "Header reserved bytes", "val": "16 bytes", "desc": "Allocator-reserved tail of the 32-byte header block.", "gi": 0},
        {"o": 36, "n": 4, "k": "len", "name": "DSDB root block ID", "val": "2 (file 0x2004)", "desc": "Buddy block index of the B-tree root node.", "gi": 1},
        {"o": 40, "n": 4, "k": "hdr", "name": "Internal levels", "val": "0 (height 1)", "desc": "Number of internal B-tree levels; 0 means the root is a leaf.", "gi": 1},
        {"o": 44, "n": 4, "k": "len", "name": "Record count", "val": "2", "desc": "Total number of Finder attribute records in the tree.", "gi": 1},
        {"o": 48, "n": 4, "k": "len", "name": "Node count", "val": "1", "desc": "Number of B-tree nodes excluding this DSDB header block.", "gi": 1},
        {"o": 52, "n": 4, "k": "len", "name": "Page size", "val": "0x00001000 (4,096 bytes)", "desc": "Constant B-tree node page size.", "gi": 1},
        {"o": 56, "n": 12, "k": "pad", "name": "Block padding", "val": "12 zero bytes", "desc": "Unused tail rounding the 20-byte DSDB header to a 32-byte buddy block.", "gi": 1},
    ]
    groups = [
        {"name": "Prefix and Bud1 header (36 bytes)", "o": 0, "n": 36, "fs": [0, 1, 2, 3, 4, 5]},
        {"name": "DSDB B-tree master block (32 bytes)", "o": 36, "n": 32, "fs": [6, 7, 8, 9, 10, 11]},
    ]
    tour = [
        {"o": 0, "n": 36, "say": "Bytes 0–35 hold the 4-byte alignment prefix (1) and the 32-byte Bud1 header with its duplicated 0x800 bookkeeping offset."},
        {"o": 36, "n": 32, "say": "Bytes 36–67 are the 32-byte DSDB B-tree master block: root block 2, 0 internal levels, 2 records, 1 node and 4,096-byte page size."},
    ]
    return {"fmt": "dsstore", "err": "", "fields": fields, "groups": groups, "tour": tour}


def parse_leaf(data: bytes) -> dict:
    assert len(data) == 116
    p, cnt = struct.unpack(">II", data[0:8])
    assert p == 0 and cnt == 2

    # Record 0: codex.txt / Iloc / blob (16 bytes)
    pos = 8
    nlen0 = struct.unpack(">I", data[pos:pos + 4])[0]
    name0 = data[pos + 4:pos + 4 + 2 * nlen0].decode("utf-16-be")
    code0 = data[pos + 4 + 2 * nlen0:pos + 8 + 2 * nlen0]
    type0 = data[pos + 8 + 2 * nlen0:pos + 12 + 2 * nlen0]
    blen0 = struct.unpack(">I", data[pos + 12 + 2 * nlen0:pos + 16 + 2 * nlen0])[0]
    blob0 = data[pos + 16 + 2 * nlen0:pos + 16 + 2 * nlen0 + blen0]
    x, y = struct.unpack(">II", blob0[0:8])
    assert (name0, code0, type0, blen0, x, y) == ("codex.txt", b"Iloc", b"blob", 16, 100, 120)
    end0 = pos + 16 + 2 * nlen0 + blen0
    assert end0 == 58

    # Record 1: codex.txt / cmmt / ustr ('CODEX sample')
    nlen1 = struct.unpack(">I", data[end0:end0 + 4])[0]
    name1 = data[end0 + 4:end0 + 4 + 2 * nlen1].decode("utf-16-be")
    code1 = data[end0 + 4 + 2 * nlen1:end0 + 8 + 2 * nlen1]
    type1 = data[end0 + 8 + 2 * nlen1:end0 + 12 + 2 * nlen1]
    ulen1 = struct.unpack(">I", data[end0 + 12 + 2 * nlen1:end0 + 16 + 2 * nlen1])[0]
    ustr1 = data[end0 + 16 + 2 * nlen1:end0 + 16 + 2 * nlen1 + 2 * ulen1].decode("utf-16-be")
    assert (name1, code1, type1, ulen1, ustr1) == ("codex.txt", b"cmmt", b"ustr", 12, "CODEX sample")
    assert end0 + 16 + 2 * nlen1 + 2 * ulen1 == 116

    fields = [
        {"o": 0, "n": 4, "k": "hdr", "name": "Rightmost child P", "val": "0 (leaf node)", "desc": "Zero marks a leaf node; non-zero gives the rightmost child block ID.", "gi": 0},
        {"o": 4, "n": 4, "k": "len", "name": "Record count", "val": "2", "desc": "Number of attribute records stored in this node.", "gi": 0},
        {"o": 8, "n": 22, "k": "str", "name": "Record 0 filename", "val": "'codex.txt' (9 UTF-16BE chars)", "desc": "4-byte character count followed by big-endian UTF-16 filename.", "gi": 1},
        {"o": 30, "n": 8, "k": "sig", "name": "Record 0 structure / type", "val": "Iloc / blob", "desc": "FourCharCode structure ID (icon location) and data type.", "gi": 1},
        {"o": 38, "n": 20, "k": "dat", "name": "Record 0 Iloc payload", "val": "len=16, x=100, y=120", "desc": "4-byte blob length plus 16-byte icon centre coordinates and tail.", "gi": 1},
        {"o": 58, "n": 22, "k": "str", "name": "Record 1 filename", "val": "'codex.txt' (9 UTF-16BE chars)", "desc": "4-byte character count followed by big-endian UTF-16 filename.", "gi": 2},
        {"o": 80, "n": 8, "k": "sig", "name": "Record 1 structure / type", "val": "cmmt / ustr", "desc": "FourCharCode structure ID (Spotlight comment) and Unicode string type.", "gi": 2},
        {"o": 88, "n": 28, "k": "str", "name": "Record 1 cmmt payload", "val": "'CODEX sample' (12 UTF-16BE chars)", "desc": "4-byte character count followed by big-endian UTF-16 string.", "gi": 2},
    ]
    groups = [
        {"name": "B-tree node header (8 bytes)", "o": 0, "n": 8, "fs": [0, 1]},
        {"name": "Record 0: Iloc (50 bytes)", "o": 8, "n": 50, "fs": [2, 3, 4]},
        {"name": "Record 1: cmmt (58 bytes)", "o": 58, "n": 58, "fs": [5, 6, 7]},
    ]
    tour = [
        {"o": 0, "n": 8, "say": "Bytes 0–7 (file offset 0x2004) open the leaf node: P=0 confirms a leaf and count=2 lists two records."},
        {"o": 8, "n": 50, "say": "Bytes 8–57 store the Iloc blob for 'codex.txt', placing its icon centre at (100, 120)."},
        {"o": 58, "n": 58, "say": "Bytes 58–115 store the cmmt Unicode string 'CODEX sample' for 'codex.txt'."},
    ]
    return {"fmt": "dsstore", "err": "", "fields": fields, "groups": groups, "tour": tour}


def main() -> None:
    m_hdr = parse_header(fb.DSSTORE_HDR)
    m_leaf = parse_leaf(fb.DSSTORE_LEAF)
    out = {
        "samples": [
            {"id": "header", "file": "dsstore_header.bin", "size": len(fb.DSSTORE_HDR), "hex": fb.DSSTORE_HDR.hex(" "), "model": m_hdr},
            {"id": "leaf", "file": "dsstore_leaf.bin", "size": len(fb.DSSTORE_LEAF), "hex": fb.DSSTORE_LEAF.hex(" "), "model": m_leaf},
        ]
    }
    if "--write-doc" in sys.argv:
        write_doc_table(Path(__file__).with_name("dsstore.md"), [
            ("dsstore_header.bin (68 B cut-out, file offset 0x0000)", fb.DSSTORE_HDR, m_hdr),
            ("dsstore_leaf.bin (116 B cut-out, original file offset 0x2004)", fb.DSSTORE_LEAF, m_leaf),
        ])
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
