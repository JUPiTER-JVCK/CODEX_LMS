"""Build an unsigned RPM v4 with one inert text file and no scriptlets."""

import gzip
import hashlib
from io import BytesIO
import struct
import sys
import zlib

from research_model import Sample, bit, outside, require
from wave_b_checks import sample_file


NAME = b"wave-b"
PATH = b"/usr/share/wave-b/note.txt"
PAYLOAD = b"Wave B\n"
TIME = 1_700_000_000
RPM_HEADER = bytes.fromhex("8e ad e8 01 00 00 00 00")
LEAD = (bytes.fromhex("ed ab ee db 03 00 00 00 00 ff") +
        b"wave-b-1-1".ljust(66, b"\0") + struct.pack(">HH", 1, 5) + bytes(16))


def digest(method, data):
    return hashlib.new(method, data, usedforsecurity=False)


def newc_entry(name, data, *, trailer=False):
    inode, mode, timestamp = (0, 0, 0) if trailer else (1, 0o100644, TIME)
    words = (inode, mode, 0, 0, 1, timestamp, len(data), 0, 0, 0, 0, len(name) + 1, 0)
    record = b"070701" + b"".join(f"{word:08x}".encode() for word in words) + name + b"\0"
    return record + bytes((-len(record)) % 4) + data + bytes((-len(data)) % 4)


def make_header(region_tag, values):
    data = bytearray()
    items = []
    for tag, typ, name, value in values:
        if typ in (3, 4):
            width = 2 if typ == 3 else 4
            data.extend(bytes((-len(data)) % width))
            parts = [value] if isinstance(value, int) else value
            raw = b"".join(part.to_bytes(width, "big") for part in parts)
            count = len(parts)
        elif typ == 7:
            raw, count = value, len(value)
        else:
            parts = [value] if isinstance(value, bytes) else value
            raw = b"".join(part + b"\0" for part in parts)
            count = len(parts)
        offset = len(data)
        data.extend(raw)
        items.append((tag, typ, name, offset, count, raw))
    extent = 16 * (1 + len(items))
    trailer = struct.pack(">IIiI", region_tag, 7, -extent, 16)
    items.insert(0, (region_tag, 7, "Region trailer", len(data), 16, trailer))
    data.extend(trailer)
    head = RPM_HEADER + struct.pack(">II", len(items), len(data))
    index = b"".join(struct.pack(">4I", tag, typ, offset, count)
                     for tag, typ, _, offset, count, _ in items)
    return head + index + data, items


def make_fixture():
    archive = newc_entry(b"." + PATH, PAYLOAD) + newc_entry(b"TRAILER!!!", b"", trailer=True)
    output = BytesIO()
    with gzip.GzipFile(fileobj=output, mode="wb", filename="", mtime=0, compresslevel=9) as gz:
        gz.write(archive)
    stored = output.getvalue()
    # Keep the UNIX OS byte used by the reference RPM issuer.
    stored = stored[:9] + b"\x03" + stored[10:]

    metadata, tags = make_header(63, [
        (100, 8, "Locales", (b"C",)), (1000, 6, "Name", NAME),
        (1001, 6, "Version", b"1"), (1002, 6, "Release", b"1"),
        (1004, 9, "Summary", (b"File anatomy fixture",)),
        (1005, 9, "Description", (b"One text file for the Wave B format map.",)),
        (1006, 4, "Build time", TIME), (1007, 6, "Build host", b"sample.invalid"),
        (1009, 4, "Installed size", len(PAYLOAD)), (1014, 6, "Licence", b"CC0-1.0"),
        (1016, 9, "Group", (b"Unspecified",)), (1021, 6, "OS", b"linux"),
        (1022, 6, "Architecture", b"noarch"), (1028, 4, "File sizes", (len(PAYLOAD),)),
        (1030, 3, "File modes", (0o100644,)), (1033, 3, "Special-file device IDs", (0,)),
        (1034, 4, "File timestamps", (TIME,)),
        (1035, 8, "File SHA-256", (digest("sha256", PAYLOAD).hexdigest().encode(),)),
        (1036, 8, "File link targets", (b"",)), (1037, 4, "File flags", (0,)),
        (1039, 8, "File owners", (b"root",)), (1040, 8, "File groups", (b"root",)),
        (1044, 6, "Source RPM name", b"wave-b-1-1.src.rpm"),
        (1045, 4, "File verify flags", (0xFFFFFFFF,)), (1047, 8, "Provides names", (NAME,)),
        (1048, 4, "Requires flags", (16777226, 16777226, 16777226)),
        (1049, 8, "Requires names", (b"rpmlib(CompressedFileNames)", b"rpmlib(FileDigests)",
                                     b"rpmlib(PayloadFilesHavePrefix)")),
        (1050, 8, "Requires versions", (b"3.0.4-1", b"4.6.0-1", b"4.0-1")),
        (1064, 6, "RPM version", b"4.20.1"), (1095, 4, "Hardlink device IDs", (1,)),
        (1096, 4, "File inode numbers", (1,)), (1097, 8, "File languages", (b"",)),
        (1112, 4, "Provides flags", (8,)), (1113, 8, "Provides versions", (b"1-1",)),
        (1116, 4, "Directory index", (0,)), (1117, 8, "Base names", (b"note.txt",)),
        (1118, 8, "Directory names", (b"/usr/share/wave-b/",)),
        (1122, 6, "Compiler flags", b"-O2 -g"), (1124, 6, "Payload format", b"cpio"),
        (1125, 6, "Payload compressor", b"gzip"), (1126, 6, "Payload compression level", b"9"),
        (1132, 6, "Platform", b"noarch-vendor-linux"), (1140, 4, "File colour", (0,)),
        (1141, 4, "File class index", (0,)), (1142, 8, "File class", (b"ASCII text",)),
        (5011, 4, "File digest algorithm", 8), (5062, 6, "Encoding", b"utf-8"),
        (5092, 8, "Stored payload SHA-256", (digest("sha256", stored).hexdigest().encode(),)),
        (5093, 4, "Payload digest algorithm", 8),
        (5097, 8, "Decoded payload SHA-256", (digest("sha256", archive).hexdigest().encode(),)),
    ])
    signature, sig_tags = make_header(62, [
        (269, 6, "Header SHA-1", digest("sha1", metadata).hexdigest().encode()),
        (273, 6, "Header SHA-256", digest("sha256", metadata).hexdigest().encode()),
        (1000, 4, "Header and payload size", len(metadata) + len(stored)),
        (1004, 7, "Header and payload MD5", digest("md5", metadata + stored).digest()),
        (1007, 4, "Archive size", len(archive)),
        (1008, 7, "Signing reserve", bytes(32)),
    ])
    return signature, sig_tags, metadata, tags, stored, archive


def make_sample(signature, sig_tags, metadata, tags, payload):
    s = Sample("sample.rpm", "rpm")
    s.group("Lead")
    for start, end, kind, name, val, desc in [
        (0, 4, "sig", "Lead magic", "ED AB EE DB", "Identifies an RPM package."),
        (4, 5, "hdr", "Lead major version", "3", "Historical lead version."),
        (5, 6, "hdr", "Lead minor version", "0", "Historical lead minor version."),
        (6, 8, "hdr", "Package type", "0 (binary package)", "Binary RPM rather than source RPM."),
        (8, 10, "hdr", "Legacy architecture code", "255", "Legacy field. Use the main header architecture."),
        (10, 76, "str", "Legacy package name", "wave-b-1-1", "NUL-terminated and padded with zeros."),
        (76, 78, "hdr", "Legacy OS code", "1", "Legacy operating-system field."),
        (78, 80, "hdr", "Legacy signature type", "5", "Signature header form."),
        (80, 96, "hdr", "Reserved lead bytes", "16 zero bytes", "Reserved area."),
    ]:
        s.add(kind, name, val, desc, LEAD[start:end])

    def add_header(group, encoded, items):
        s.group(f"{group} prologue")
        s.add("sig", "Header magic and version", "8E AD E8 01", "Identifies an RPM header structure.", encoded[:4])
        s.add("hdr", "Reserved header bytes", "4 zero bytes", "Reserved prologue data.", encoded[4:8])
        s.add("len", "Index count", str(len(items)), "Number of 16-byte index records.", encoded[8:12])
        data_start = 16 + 16 * len(items)
        s.add("len", "Store size", f"{len(encoded) - data_start} bytes", "Number of bytes in the data store.", encoded[12:16])
        s.group(f"{group} index")
        for i, (tag, typ, name, offset, count, _) in enumerate(items):
            start = 16 + i * 16
            for j, (kind, label, val, desc) in enumerate([
                ("hdr", "tag", str(tag), "Numeric tag identifier."),
                ("hdr", "type", str(typ), "Storage type code."),
                ("len", "offset", f"Byte {offset}", "Offset relative to the data store."),
                ("len", "count", str(count), "Count of items in this value."),
            ]):
                pos = start + 4 * j
                s.add(kind, f"{name} {label}", val, desc, encoded[pos:pos + 4])
        s.group(f"{group} store")
        cursor = 0
        for tag, typ, name, offset, count, raw in sorted(items, key=lambda item: item[3]):
            if offset > cursor:
                s.add("gap", "Value alignment", f"{offset - cursor} zero bytes",
                      "Pads the data store before a value.", encoded[data_start + cursor:data_start + offset])
            if name in {"Region trailer", "Signing reserve"}:
                val = f"{len(raw)} bytes"
            elif typ in (6, 8, 9):
                val = ", ".join(part.decode() or "Empty string" for part in raw[:-1].split(b"\0"))
            elif typ == 7:
                val = raw.hex()
            else:
                width = 2 if typ == 3 else 4
                val = ", ".join(str(int.from_bytes(raw[p:p + width], "big")) for p in range(0, len(raw), width))
            kind = "chk" if "SHA-" in name or "MD5" in name else "hdr"
            s.add(kind, name, val, "Value addressed by its header index record.", raw)
            cursor = offset + len(raw)

    add_header("Signature header", signature, sig_tags)
    padding = (-len(s.data)) % 8
    if padding:
        s.add("gap", "Signature alignment", f"{padding} zero bytes",
              "Aligns the main header to an eight-byte boundary.", bytes(padding))
    add_header("Main header", metadata, tags)

    s.group("Gzip payload")
    for a, b, kind, name, val, desc in [
        (0, 2, "sig", "Gzip magic", "1F 8B", "Begins the compressed cpio stream."),
        (2, 3, "hdr", "Compression method", "8 (DEFLATE)", "Gzip compression method."),
        (3, 4, "hdr", "Gzip flags", "0x00", "No optional fields are present."),
        (4, 8, "hdr", "Gzip time", "0", "Timestamp omitted."),
        (8, 9, "hdr", "Gzip extra flags", "2", "Maximum compression setting."),
        (9, 10, "hdr", "Gzip OS", "3 (Unix)", "Originating OS code."),
        (10, -8, "dat", "DEFLATE stream", "Compressed cpio", "The bit-coded stream stays together."),
        (-8, -4, "chk", "Gzip CRC-32", payload[-8:-4][::-1].hex(), "CRC of the decoded cpio bytes."),
        (-4, None, "len", "Gzip decoded size", str(struct.unpack_from("<I", payload, len(payload) - 4)[0]), "Decoded size modulo 2³²."),
    ]:
        flags = [
            bit(0, 1, "FTEXT", "Marks likely text."),
            bit(1, 1, "FHCRC", "A header CRC follows the optional fields."),
            bit(2, 1, "FEXTRA", "An extra field is present."),
            bit(3, 1, "FNAME", "An original file name is present."),
            bit(4, 1, "FCOMMENT", "A comment is present."),
            bit(5, 3, "Reserved", "Reserved flag bits."),
        ] if name == "Gzip flags" else None
        s.add(kind, name, val, desc, payload[a:b], bits=flags)
    s.step("Lead", "Recognise the RPM lead and read its historical package name.")
    s.step("Signature header prologue", "Use the signature index to locate the main-header digests and the combined header and payload MD5.",
           through="Signature header store")
    s.step("Main header prologue", "Find the stored and decoded payload digests in the main header. The file list contains one plain text file.",
           through="Main header store")
    s.step("Gzip payload", "Decode the gzip stream to get a newc archive and recompute its CRC.")
    return s


def verify(s, signature, sig_items, metadata, tags, payload, archive):
    def value(items, tag):
        return next(raw for number, _, _, _, _, raw in items if number == tag)

    for method, tag in (("sha1", 269), ("sha256", 273)):
        require(value(sig_items, tag) == digest(method, metadata).hexdigest().encode() + b"\0",
                f"Wrong RPM header {method}")
    require(value(sig_items, 1004) == digest("md5", metadata + payload).digest(), "Wrong RPM MD5")
    for tag, raw in ((1035, PAYLOAD), (5092, payload), (5097, archive)):
        require(value(tags, tag) == digest("sha256", raw).hexdigest().encode() + b"\0",
                f"Wrong RPM SHA-256 for tag {tag}")
    require(gzip.decompress(payload) == archive, "Wrong gzip output")
    require(struct.unpack_from("<II", payload, len(payload) - 8) == (zlib.crc32(archive), len(archive)),
            "Wrong gzip CRC or size")
    require(s.data == LEAD + signature + bytes((-len(signature)) % 8) + metadata + payload,
            "RPM map reconstructs different bytes")
    with sample_file(s) as path:
        database = str(path.parent / "db")
        result = outside(["rpmkeys", "--dbpath", database, "-Kv", str(path)], b"")
        if result is not None:
            require(all(item in result for item in (b"Header SHA256 digest: OK",
                    b"Header SHA1 digest: OK", b"Payload SHA256 digest: OK", b"MD5 digest: OK")),
                    "rpmkeys did not accept the four reported digests")
            print("PASS rpmkeys package digest verification", file=sys.stderr)
        result = outside(["rpm2cpio", str(path)], b"")
        if result is not None:
            require(result.startswith(archive) and not any(result[len(archive):]),
                    "rpm2cpio extracted a different archive")
            print("PASS rpm2cpio payload readback", file=sys.stderr)


if __name__ == "__main__":
    signature, sig_tags, metadata, tags, payload, archive = make_fixture()
    sample = make_sample(signature, sig_tags, metadata, tags, payload)
    verify(sample, signature, sig_tags, metadata, tags, payload, archive)
    sample.finish(__file__)
