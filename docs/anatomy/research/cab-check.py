"""Generate a CAB 1.3 archive with one uncompressed file and a CFDATA checksum."""

import struct

from research_model import Sample, bit, read_archive, require


PAYLOAD = b"wave A\n"
NAME = b"a.txt"
FILE_OFFSET = 36 + 8
DATA_OFFSET = FILE_OFFSET + 16 + len(NAME) + 1
DATA_SIZES = struct.pack("<HH", len(PAYLOAD), len(PAYLOAD))
CABINET_SIZE = DATA_OFFSET + 8 + len(PAYLOAD)


def xor_words(data):
    value = 0
    full = len(data) & ~3
    for offset in range(0, full, 4):
        value ^= int.from_bytes(data[offset:offset + 4], "little")
    return value ^ int.from_bytes(data[full:], "big")


def make_sample():
    s = Sample("sample.cab", "cab")

    def number(n, k, name, val, desc, value, bits=None):
        s.add(k, name, val, desc, value.to_bytes(n, "little"), bits=bits, le=True)

    s.group("CFHEADER")
    s.add("sig", "Signature", "MSCF", "Identifies a cabinet.", b"MSCF")
    number(4, "hdr", "Reserved 1", "0", "Reserved field.", 0)
    number(4, "len", "Cabinet size", f"{CABINET_SIZE} bytes", "Total size of this cabinet.", CABINET_SIZE)
    number(4, "hdr", "Reserved 2", "0", "Reserved field.", 0)
    number(4, "len", "First file record", f"Byte {FILE_OFFSET}", "Absolute offset of the first CFFILE.", FILE_OFFSET)
    number(4, "hdr", "Reserved 3", "0", "Reserved field.", 0)
    number(1, "hdr", "Minor version", "3", "Minor part of version 1.3.", 3)
    number(1, "hdr", "Major version", "1", "Major part of version 1.3.", 1)
    number(2, "len", "Folder count", "1 folder", "One CFFOLDER follows the header.", 1)
    number(2, "len", "File count", "1 file", "One CFFILE follows the folder record.", 1)
    number(2, "hdr", "Header flags", "0x0000", "The optional header fields are absent.", 0, [
        bit(0, 1, "Previous cabinet", "Indicates previous cabinet and disk names."),
        bit(1, 1, "Next cabinet", "Indicates next cabinet and disk names."),
        bit(2, 1, "Reserve present", "Indicates reserved-area sizes."),
        bit(3, 13, "Reserved", "Reserved header bits."),
    ])
    number(2, "hdr", "Set ID", "0", "Cabinet set identifier.", 0)
    number(2, "hdr", "Cabinet number", "0", "First cabinet in the set.", 0)

    s.group("CFFOLDER")
    number(4, "len", "First data block", f"Byte {DATA_OFFSET}", "Absolute offset of the first CFDATA.", DATA_OFFSET)
    number(2, "len", "Data block count", "1 block", "One CFDATA record belongs to this folder.", 1)
    number(2, "hdr", "Compression", "None", "Block payload is stored directly.", 0)

    s.group("CFFILE")
    number(4, "len", "File size", f"{len(PAYLOAD)} bytes", "Size after decompression.", len(PAYLOAD))
    number(4, "len", "Offset in folder", "0 bytes", "Start of the decoded folder data.", 0)
    number(2, "hdr", "Folder index", "Folder 0", "Selects the sole CFFOLDER entry.", 0)
    number(2, "hdr", "DOS date", "1980-01-01", "Packed year, month and day.", (1 << 5) | 1, [
        bit(9, 7, "Year", "Years since 1980."), bit(5, 4, "Month", "Month of the year."),
        bit(0, 5, "Day", "Day of the month."),
    ])
    number(2, "hdr", "DOS time", "00:00:00", "Packed hours, minutes and two-second units.", 0, [
        bit(11, 5, "Hour", "Hour of the day."), bit(5, 6, "Minute", "Minute of the hour."),
        bit(0, 5, "Seconds divided by two", "Seconds in two-second units."),
    ])
    number(2, "hdr", "Attributes", "0x0020", "Only the archive attribute is set.", 0x20, [
        bit(0, 1, "Read only", "File is read only."), bit(1, 1, "Hidden", "File is hidden."),
        bit(2, 1, "System", "File is a system file."), bit(3, 2, "Reserved", "Reserved bits."),
        bit(5, 1, "Archive", "File modified since last backup.", {1: "Set"}),
        bit(6, 1, "Execute", "Run after extraction attribute."),
        bit(7, 1, "UTF name", "Indicates a UTF-encoded name."),
        bit(8, 8, "Reserved", "Reserved bits."),
    ])
    s.add("str", "File name", NAME.decode(), "ASCII name terminated by NUL.", NAME + b"\0")

    s.group("CFDATA")
    checksum = xor_words(PAYLOAD) ^ xor_words(DATA_SIZES)
    number(4, "chk", "Checksum", f"0x{checksum:08X}", "XOR fold over the payload and size fields.", checksum)
    s.add("len", "Stored size", f"{len(PAYLOAD)} bytes", "Bytes stored in this block.", DATA_SIZES[:2])
    s.add("len", "Decoded size", f"{len(PAYLOAD)} bytes", "Bytes yielded by this block.", DATA_SIZES[2:])
    s.add("dat", "File data", "wave A followed by LF", "The only file's uncompressed bytes.", PAYLOAD)
    s.step("CFHEADER", "Use the cabinet size and file-record pointer. The folder record follows the fixed header.")
    s.step("CFFOLDER", "Follow the folder's data-block pointer. The CFFILE record selects that folder and byte offset zero.", through="CFFILE")
    s.step("CFDATA", "Check both lengths and recompute the checksum. Read the seven bytes directly.")
    return s


if __name__ == "__main__":
    sample = make_sample()
    data = sample.data
    require(struct.unpack_from("<I", data, 8)[0] == len(data), "Wrong CAB file size")
    file_pos = struct.unpack_from("<I", data, 16)[0]
    block_pos = struct.unpack_from("<I", data, 36)[0]
    require(data[file_pos + 16:block_pos] == NAME + b"\0", "Wrong CFFILE or CFDATA offset")
    checksum, stored, decoded = struct.unpack_from("<IHH", data, block_pos)
    body = data[block_pos + 8:]
    require(stored == decoded == len(body) and body == PAYLOAD, "Wrong CFDATA contents")
    require(checksum == xor_words(body) ^ xor_words(data[block_pos + 4:block_pos + 8]),
            "Bad CFDATA checksum")
    read_archive(data, "cab", NAME, PAYLOAD)
    sample.finish(__file__)
