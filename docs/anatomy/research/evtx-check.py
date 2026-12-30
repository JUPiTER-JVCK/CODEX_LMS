"""Build and verify two EVTX cut-outs: 128-byte file header (offset 0) and 580-byte chunk + event record (offset 4,096)."""

from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

from fixed_bytes_d import EVTX_CHUNK, EVTX_HEADER
from research_model import Sample, finish_samples, require


def make_header():
    b = EVTX_HEADER
    s = Sample("sample_evtx_header.bin", "evtx")

    s.group("EVTX file header (bytes 0–127 of 4,096-byte header block)")
    s.add("sig", "Signature", "ElfFile\\0", "8-byte ASCII signature identifying a Windows XML Event Log.", b[0:8])
    s.add("hdr", "First chunk number", "0", "64-bit index of the oldest active 64 KiB chunk.", b[8:16])
    s.add("hdr", "Last chunk number", "0", "64-bit index of the newest 64 KiB chunk.", b[16:24])
    s.add("hdr", "Next record identifier", "2", "Next event record ID to be assigned.", b[24:32])
    s.add("len", "Header size", "128 bytes", "Active file header size in bytes.", b[32:36])
    s.add("hdr", "Version (minor / major)", "3.1", "Minor version 1, major version 3 (EVTX).", b[36:40])
    s.add("len", "Header block size", "4,096 bytes", "Total size of the file header block before Chunk 0.", b[40:42])
    s.add("len", "Number of chunks", "1 chunk", "Count of 64 KiB chunks in the full file.", b[42:44])
    s.add("gap", "Unused header bytes", "76 zero bytes", "Reserved padding before flags and checksum.", b[44:120])
    s.add("hdr", "File flags", "0x00000000 (clean)", "Bit 0 = dirty, bit 1 = log full.", b[120:124])
    s.add("chk", "Checksum", "0xD0FF1810", "CRC32 over bytes 0–119 of the file header.", b[124:128])

    s.step("EVTX file header (bytes 0–127 of 4,096-byte header block)",
           "The file opens with 'ElfFile\\0', version 3.1, 1 chunk, 4,096-byte header block size and CRC32 0xD0FF1810 over bytes 0–119.")
    return s


def make_chunk():
    b = EVTX_CHUNK
    s = Sample("sample_evtx_chunk.bin", "evtx")

    s.group("Chunk header (original offset 4,096)")
    s.add("sig", "Signature", "ElfChnk\\0", "8-byte ASCII chunk signature.", b[0:8])
    s.add("hdr", "First / last event record numbers", "1 / 1", "64-bit sequential record numbers in this chunk.", b[8:24])
    s.add("hdr", "First / last event record IDs", "1 / 1", "64-bit event record identifiers in this chunk.", b[24:40])
    s.add("len", "Header size", "128 bytes", "Fixed chunk header metadata size.", b[40:44])
    s.add("len", "Last record / free space offsets", "512 / 580", "Chunk-relative byte offsets of last record and free space.", b[44:52])
    s.add("chk", "Event records checksum", "0x98D00F2A", "CRC32 over bytes 512–579 (all event records in the chunk).", b[52:56])
    s.add("gap", "Reserved and flags", "68 zero bytes", "Unused bytes (56–119) and chunk flags (120–123).", b[56:124])
    s.add("chk", "Chunk header checksum", "0xB008DF8C", "CRC32 over chunk bytes 0–119 concatenated with 128–511.", b[124:128])
    s.add("gap", "Common string and template tables", "384 zero bytes", "64 string table offsets (256 B) and 32 template offsets (128 B).", b[128:512])

    s.group("Event record #1 (chunk offset 512)")
    s.add("sig", "Record signature", "**\\0\\0 (0x00002A2A)", "4-byte event record start marker.", b[512:516])
    s.add("len", "Record size", "68 bytes", "Total size of this event record including trailing size copy.", b[516:520])
    s.add("hdr", "Event record ID", "1", "64-bit unique event record identifier.", b[520:528])
    s.add("hdr", "Written timestamp", "2025-01-01 00:00:00 UTC", "Windows FILETIME (100-ns ticks since 1601-01-01).", b[528:536])
    s.add("dat", "BinXML payload", "<Event/> (40 bytes)", "Binary XML fragment header (0F 01 01 00), element 'Event' (UTF-16LE), close and EOF.", b[536:576])
    s.add("len", "Trailing size copy", "68 bytes", "Repeated 32-bit record size enabling reverse traversal.", b[576:580])

    s.step("Chunk header (original offset 4,096)",
           "Chunk 0 starts at file offset 4,096 with 'ElfChnk\\0', record range 1–1, event-records CRC32 0x98D00F2A and header CRC32 0xB008DF8C.")
    s.step("Event record #1 (chunk offset 512)",
           "At chunk offset 512, event record #1 opens with '**\\0\\0', size 68, FILETIME 2025-01-01 UTC, a BinXML <Event/> fragment and trailing size copy 68.")
    return s


def verify(hdr, chnk):
    h, c = bytes(hdr.data), bytes(chnk.data)
    require(len(h) == 128 and h[0:8] == b"ElfFile\x00", "Bad EVTX header")
    require(struct.unpack_from("<I", h, 124)[0] == (zlib.crc32(h[0:120]) & 0xFFFFFFFF), "EVTX header CRC32 mismatch")
    require(len(c) == 580 and c[0:8] == b"ElfChnk\x00" and c[512:516] == b"\x2a\x2a\x00\x00", "Bad EVTX chunk")
    require(struct.unpack_from("<I", c, 52)[0] == (zlib.crc32(c[512:580]) & 0xFFFFFFFF), "EVTX event records CRC32 mismatch")
    require(struct.unpack_from("<I", c, 124)[0] == (zlib.crc32(c[0:120] + c[128:512]) & 0xFFFFFFFF), "EVTX chunk header CRC32 mismatch")

    if shutil.which("evtxinfo"):
        with tempfile.TemporaryDirectory() as td:
            ep = Path(td) / "sample.evtx"
            ep.write_bytes(h.ljust(4096, b"\x00") + c.ljust(65536, b"\x00"))
            res = subprocess.run(["evtxinfo", str(ep)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            require("3.1" in res.stdout and "Number of records\t\t: 1" in res.stdout, f"Unexpected evtxinfo output: {res.stdout}")
            print("PASS evtxinfo (libevtx)", file=sys.stderr)
    else:
        print("SKIP evtxinfo: command not installed", file=sys.stderr)


if __name__ == "__main__":
    hdr = make_header()
    chnk = make_chunk()
    verify(hdr, chnk)
    finish_samples(__file__, [("sample", hdr), ("chunk", chnk)])
