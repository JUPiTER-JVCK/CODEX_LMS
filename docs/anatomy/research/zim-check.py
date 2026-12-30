"""Make a ZIM 6.1 archive with one content entry and the required metadata."""

import hashlib
from pathlib import Path
import struct
import sys
import tempfile
import uuid
import zlib

from research_model import Sample, bit, outside, require


FILE_UUID = uuid.UUID("12476789-abcd-4123-8def-0123456789ab")
PATH = b"a.txt"
TITLE = b"Wave A"
PAYLOAD = b"wave A\n"
MIMES = (b"text/plain", b"image/png")
NO_PAGE = 0xFFFFFFFF
PNG_MAGIC = bytes.fromhex("89 50 4e 47 0d 0a 1a 0a")
SCANLINES = bytes(48 * (1 + 48 // 8))


def png_chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def make_illustration():
    header = struct.pack(">IIBBBBB", 48, 48, 1, 0, 0, 0, 0)
    return (PNG_MAGIC + png_chunk(b"IHDR", header)
            + png_chunk(b"IDAT", zlib.compress(SCANLINES, 9)) + png_chunk(b"IEND", b""))


def records():
    metadata = {
        b"Creator": b"Codex", b"Date": b"2026-12-30", b"Description": b"A small text archive.",
        b"Illustration_48x48@1": make_illustration(), b"Language": b"eng",
        b"Name": b"wave_a", b"Publisher": b"CODEX_LMS", b"Title": b"Wave A",
    }
    return [(b"C", PATH, TITLE, 0, PAYLOAD)] + [
        (b"M", name, b"", int(name == b"Illustration_48x48@1"), value)
        for name, value in sorted(metadata.items())
    ]


def make_sample(entries):
    s = Sample("sample.zim", "zim")

    def number(n, k, name, val, desc, value, bits=None):
        s.add(k, name, val, desc, value.to_bytes(n, "little"), bits=bits, le=True)

    count = len(entries)
    mime_list = 80
    path_list = mime_list + sum(len(mime) + 1 for mime in MIMES) + 1
    title_list = path_list + 8 * count
    cluster_list = title_list + 4 * count
    entry_pos = cluster_list + 8
    pointers = []
    for _, path, title, _, _ in entries:
        pointers.append(entry_pos)
        entry_pos += 16 + len(path) + len(title) + 2

    cluster = entry_pos
    blob_offsets = [4 * (count + 1)]
    for _, _, _, _, content in entries:
        blob_offsets.append(blob_offsets[-1] + len(content))
    check_pos = cluster + 1 + blob_offsets[-1]

    s.group("ZIM header")
    s.add("sig", "Magic", "0x044D495A", "Little-endian ZIM signature.", bytes.fromhex("5a 49 4d 04"))
    number(2, "hdr", "Major version", "6", "Format major version.", 6)
    number(2, "hdr", "Minor version", "1", "Format minor version.", 1)
    s.add("hdr", "UUID", str(FILE_UUID), "Fixed identifier for the sample.", FILE_UUID.bytes)
    number(4, "len", "Entry count", f"{count} entries", "Counts the content entry and the metadata.", count)
    number(4, "len", "Cluster count", "1 cluster", "Number of data clusters.", 1)
    number(8, "len", "Path pointer list offset", f"Byte {path_list}", "Points to the path index.", path_list)
    number(8, "len", "Title index offset", f"Byte {title_list}", "Points to the legacy title index used here.", title_list)
    number(8, "len", "Cluster pointer list offset", f"Byte {cluster_list}", "Points to the cluster index.", cluster_list)
    number(8, "len", "MIME list offset", f"Byte {mime_list}", "Begins just after the header.", mime_list)
    number(4, "hdr", "Main page", "Entry 0 (a.txt)", "Selects the main page by path index.", 0)
    number(4, "hdr", "Layout page", "0xFFFFFFFF", "Deprecated field with the absent-page value.", NO_PAGE)
    number(8, "len", "Checksum offset", f"Byte {check_pos}", "Start of the final MD5 checksum.", check_pos)

    s.group("MIME list")
    for i, mime in enumerate(MIMES):
        s.add("str", f"MIME type {i}", mime.decode(), "NUL-terminated MIME type.", mime + b"\0")
    s.add("str", "MIME list terminator", "Empty string", "Marks the end of the MIME list.", b"\0")
    s.group("Path pointer list")
    for i, pointer in enumerate(pointers):
        number(8, "len", f"Directory entry pointer {i}", f"Byte {pointer}", "Absolute offset of the directory entry.", pointer)
    s.group("Title pointer list")
    # The sole C title comes first. The M entries have empty titles, so their paths supply the sort key.
    for i in range(count):
        number(4, "hdr", f"Title entry index {i}", f"Entry {i}", "Index into the path pointer list.", i)
    s.group("Cluster pointer list")
    number(8, "len", "Cluster pointer", f"Byte {cluster}", "Absolute offset of the first data cluster.", cluster)

    for i, (namespace, path, title, mime_index, _) in enumerate(entries):
        s.group(f"Directory entry {path.decode()}")
        number(2, "hdr", "MIME index", f"Type {mime_index} ({MIMES[mime_index].decode()})",
               "Looks up the content type of this entry.", mime_index)
        number(1, "len", "Parameter length", "0 bytes", "No entry parameters follow the strings.", 0)
        s.add("hdr", "Namespace", namespace.decode(), "C is content and M is metadata.", namespace)
        number(4, "hdr", "Revision", "0", "Unused revision field.", 0)
        number(4, "hdr", "Cluster index", "Cluster 0", "Selects the sole cluster.", 0)
        number(4, "hdr", "Blob index", f"Blob {i}", "Selects two consecutive offsets within the cluster.", i)
        s.add("str", "Path", path.decode(), "NUL-terminated UTF-8 path.", path + b"\0")
        s.add("str", "Title", title.decode() or "Empty string", "NUL-terminated UTF-8 title.", title + b"\0")

    s.group("Cluster offset table")
    number(1, "hdr", "Cluster information", "Uncompressed, 4-byte offsets", "Selects the stored form.", 1, [
        bit(0, 4, "Compression", "Type of stored cluster.", {1: "Uncompressed", 4: "XZ", 5: "Zstandard"}),
        bit(4, 1, "Extended offsets", "Selects the offset width.", {0: "4 bytes", 1: "8 bytes"}),
        bit(5, 3, "Upper bits", "Zero in this sample."),
    ])
    for i, offset in enumerate(blob_offsets):
        label = f"Blob {i} offset" if i < count else "End of last blob"
        number(4, "len", label, f"{offset} bytes", "Relative to the byte after the cluster information byte.", offset)
    for i, (_, path, _, mime_index, content) in enumerate(entries):
        s.group(f"Blob {i} ({path.decode()})")
        val = "A 48 × 48 greyscale PNG" if mime_index else content.decode().replace("\n", " followed by LF")
        s.add("dat" if mime_index else "str", f"Blob {i}: {path.decode()}", val,
              f"Stored as {len(content)} bytes.", content)

    s.group("Archive checksum")
    checksum = hashlib.md5(s.data, usedforsecurity=False).digest()
    s.add("chk", "MD5", checksum.hex(), "Computed over all preceding archive bytes.", checksum)

    s.step("ZIM header", "Read the version and pointers. Main page index zero selects a.txt from the path index.")
    s.step("MIME list", "Resolve the MIME types. Follow the first path pointer to the text entry and read its cluster and blob indexes.",
           through="Directory entry a.txt")
    s.step("Cluster offset table", "Read the first two blob offsets. Their difference gives the length of the text.",
           through="Blob 0 (a.txt)")
    s.step("Archive checksum", "Recompute the stored MD5 over the bytes preceding it.")
    return s


def verify_png(content):
    require(content[:8] == PNG_MAGIC, "Bad illustration signature")
    pos = 8
    for name in (b"IHDR", b"IDAT", b"IEND"):
        size, kind = struct.unpack_from(">I4s", content, pos)
        end = pos + 8 + size
        body = content[pos + 8:end]
        require(kind == name and zlib.crc32(kind + body) == struct.unpack_from(">I", content, end)[0],
                "Bad illustration chunk or CRC")
        if name == b"IHDR":
            require(struct.unpack_from(">II", body) == (48, 48), "Wrong illustration dimensions")
        if name == b"IDAT":
            decoded = zlib.decompress(body)
            require(decoded == SCANLINES and zlib.adler32(decoded) == int.from_bytes(body[-4:], "big"),
                    "Bad illustration data or Adler-32")
        pos = end + 4
    require(pos == len(content), "Unexpected data after IEND")


def verify(s, entries):
    b = s.data
    count, clusters, path_list, title_list, cluster_list, mime_list, main_page, _, check_pos = struct.unpack_from(
        "<IIQQQQIIQ", b, 24)
    require(main_page == 0 and entries[main_page][1] == PATH, "Bad main page index")
    require(count == len(entries) and clusters == 1, "Wrong entry or cluster count")
    require(b[mime_list:path_list] == b"\0".join(MIMES) + b"\0\0", "Bad MIME list")
    require(list(struct.unpack_from(f"<{count}I", b, title_list)) == list(range(count)), "Bad title index")
    cluster = struct.unpack_from("<Q", b, cluster_list)[0]
    require(b[cluster] == 1, "Unexpected cluster information byte")
    offsets = struct.unpack_from(f"<{count + 1}I", b, cluster + 1)
    require(cluster + 1 + offsets[-1] == check_pos, "Bad cluster end")
    for i, (ns, path, title, mime, expected) in enumerate(entries):
        pointer = struct.unpack_from("<Q", b, path_list + 8 * i)[0]
        require(struct.unpack_from("<HBcIII", b, pointer) == (mime, 0, ns, 0, 0, i), "Bad content pointer")
        names = path + b"\0" + title + b"\0"
        require(b[pointer + 16:pointer + 16 + len(names)] == names, "Bad entry strings")
        content = bytes(b[cluster + 1 + offsets[i]:cluster + 1 + offsets[i + 1]])
        require(content == expected, "Bad blob range")
        if mime:
            verify_png(content)
    require(check_pos == len(b) - 16 and b[check_pos:] == hashlib.md5(b[:check_pos], usedforsecurity=False).digest(),
            "Bad ZIM checksum")
    try:
        from libzim.reader import Archive
    except (ImportError, OSError) as exc:
        print(f"SKIP libzim: {exc}", file=sys.stderr)
        Archive = None
    with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as folder:
        path = Path(folder) / s.filename
        path.write_bytes(b)
        result = outside(["zimcheck", "-A", str(path)], b"")
        if result is not None:
            print("PASS zimcheck -A", file=sys.stderr)
        if Archive is None:
            return
        archive = Archive(path)
        require(archive.has_main_entry and archive.main_entry.path == PATH.decode(),
                "libzim opened a different main page")
        require(archive.check(), "libzim rejected the checksum")
        item = archive.get_entry_by_path(PATH.decode()).get_item()
        require(item.title == TITLE.decode() and item.mimetype == MIMES[0].decode() and bytes(item.content) == PAYLOAD,
                "libzim opened different content")
        for _, name, _, mime, expected in entries[1:]:
            item = archive.get_metadata_item(name.decode())
            require(bytes(item.content) == expected and item.mimetype == MIMES[mime].decode(),
                    f"libzim opened different metadata for {name!r}")
    print("PASS libzim", file=sys.stderr)


if __name__ == "__main__":
    items = records()
    sample = make_sample(items)
    verify(sample, items)
    sample.finish(__file__)
