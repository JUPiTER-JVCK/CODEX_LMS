"""Generate a System V CRC cpio archive with one file and TRAILER!!!."""

from research_model import Sample, read_archive, require


MAGIC = b"070702"
NAME = b"a.txt"
PAYLOAD = b"wave A\n"
MASK = 0xFFFFFFFF


def entry(s, name, body, *, trailer=False):
    s.group("Trailer header and name" if trailer else "File header and name")
    s.add("sig", "Magic", "070702", "Identifies the CRC variant.", MAGIC)
    inode, mode, links = (0, 0, 1) if trailer else (1, 0o100644, 1)
    fields = [
        ("hdr", "Inode", f"Inode {inode}", "File identifier within its device.", inode),
        ("hdr", "Mode", f"0o{mode:o}", "File type and permission bits encoded as hexadecimal text.", mode),
        ("hdr", "User ID", "UID 0", "Numeric owner.", 0),
        ("hdr", "Group ID", "GID 0", "Numeric group.", 0),
        ("len", "Link count", f"{links} link", "Number of hard links.", links),
        ("hdr", "Modification time", "Unix time 0", "Seconds since the Unix epoch.", 0),
        ("len", "File size", f"{len(body)} bytes", "Length before alignment padding.", len(body)),
        ("hdr", "Device major", "0", "Major number of the originating device.", 0),
        ("hdr", "Device minor", "0", "Minor number of the originating device.", 0),
        ("hdr", "Special device major", "0", "Device number field for special files.", 0),
        ("hdr", "Special device minor", "0", "Device number field for special files.", 0),
        ("len", "Name size", f"{len(name) + 1} bytes", "Includes the terminating NUL.", len(name) + 1),
        ("chk", "Data sum", f"0x{sum(body) & MASK:08X}", "Unsigned sum of the file bytes modulo 2³².",
         sum(body) & MASK),
    ]
    for k, label, val, desc, value in fields:
        s.add(k, label, val, desc, f"{value:08x}".encode("ascii"))
    s.add("str", "File name", name.decode(), "NUL-terminated name.", name + b"\0")
    padding = (-len(s.data)) % 4
    if padding:
        s.add("gap", "Name padding", f"{padding} zero bytes", "Aligns the next position to four bytes.", bytes(padding))
    if body:
        s.group("File data")
        s.add("dat", "File contents", "wave A followed by LF", "The seven bytes counted by the file header.", body)
        padding = (-len(s.data)) % 4
        if padding:
            s.add("gap", "Data padding", f"{padding} zero byte", "Aligns the next header to four bytes.", bytes(padding))


def verify(data):
    offset = 0
    for name, expected in ((NAME, PAYLOAD), (b"TRAILER!!!", b"")):
        require(data[offset:offset + 6] == MAGIC, "Wrong CRC cpio magic")
        size = int(data[offset + 54:offset + 62], 16)
        name_size = int(data[offset + 94:offset + 102], 16)
        checksum = int(data[offset + 102:offset + 110], 16)
        name_start = offset + 110
        name_end = name_start + name_size
        require(data[name_start:name_end] == name + b"\0", "Wrong cpio entry name")
        data_start = (name_end + 3) & ~3
        body = data[data_start:data_start + size]
        require(body == expected and checksum == sum(body) & MASK, "Wrong cpio body or data sum")
        offset = (data_start + size + 3) & ~3
        require(not any(data[name_end:data_start]) and not any(data[data_start + size:offset]),
                "Non-zero alignment padding")
    require(offset == len(data), "Unexpected bytes after the trailer")


if __name__ == "__main__":
    sample = Sample("sample.cpio", "cpio")
    entry(sample, NAME, PAYLOAD)
    entry(sample, b"TRAILER!!!", b"", trailer=True)
    sample.step("File header and name", "Read 070702 and the ASCII hexadecimal header. Count the NUL as part of the name size.")
    sample.step("File data", "Read seven bytes, compare their sum with c_check and skip the alignment byte.")
    sample.step("Trailer header and name", "Read the TRAILER!!! entry. Its size and data sum are zero.")
    verify(sample.data)
    read_archive(sample.data, "cpio", NAME, PAYLOAD)
    sample.finish(__file__)
