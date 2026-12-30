"""Build and validate a byte map, and keep the corresponding Markdown in sync."""

import argparse
import ctypes
import ctypes.util
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def bit(at, w, name, desc, vals=None):
    return {"at": at, "w": w, "name": name, "desc": desc, "vals": vals or {}}


class Sample:
    def __init__(self, filename, fmt):
        self.filename = filename
        self.data = bytearray()
        self.model = {"fmt": fmt, "err": "", "fields": [], "groups": [], "tour": []}

    def group(self, name):
        self.model["groups"].append({"name": name, "o": len(self.data), "n": 0, "fs": []})

    def add(self, k, name, val, desc, encoded, *, bits=None, le=False):
        fields = self.model["fields"]
        gi = len(self.model["groups"]) - 1
        group = self.model["groups"][gi]
        val = "1 zero byte" if val == "1 zero bytes" else val
        field = dict(o=len(self.data), n=len(encoded), k=k, name=name, val=val, desc=desc, gi=gi)
        if bits:
            field["bits"] = bits
            if len(encoded) > 1:
                field["le"] = le
        group["fs"].append(len(fields))
        group["n"] += len(encoded)
        self.data.extend(encoded)
        fields.append(field)

    def step(self, first, say, *, through=None):
        groups = {group["name"]: group for group in self.model["groups"]}
        start = groups[first]["o"]
        end = groups[through or first]
        self.model["tour"].append(dict(o=start, n=end["o"] + end["n"] - start, say=say))

    def check(self):
        fields = self.model["fields"]
        groups = self.model["groups"]
        end = 0
        for field in fields:
            require(field["o"] == end and field["n"] > 0, f"Bad field at byte {end}")
            require(field["k"] in {"sig", "hdr", "len", "dat", "chk", "str", "gap"},
                    f"Unknown kind in {field['name']}")
            require(isinstance(field["val"], str) and field["val"].strip(), "Value must be text")
            end += field["n"]
            used = 0
            for part in field.get("bits", ()):
                at, width = part["at"], part["w"]
                require(at >= 0 and width > 0 and at + width <= 8 * field["n"],
                        f"Out-of-bounds bits in {field['name']}")
                mask = ((1 << width) - 1) << at
                require(not used & mask, f"Overlapping bits in {field['name']}")
                used |= mask
                require(all(0 <= value < 1 << width for value in part["vals"]), "Bad bit value")
        require(end == len(self.data), "Fields do not cover the file")
        covered = []
        end = 0
        for gi, group in enumerate(groups):
            require(group["o"] == end and group["n"] > 0 and group["fs"], "Bad group range")
            for fi in group["fs"]:
                field = fields[fi]
                require(field["gi"] == gi and field["o"] == end, "Wrong group membership")
                covered.append(fi)
                end += field["n"]
            require(end == group["o"] + group["n"], "Group size differs from its fields")
        require(covered == list(range(len(fields))) and end == len(self.data),
                "Groups must cover every field exactly once")
        require(self.model["tour"], "Missing reading tour")
        for step in self.model["tour"]:
            require(step["o"] >= 0 and step["n"] > 0 and step["o"] + step["n"] <= end,
                    "Tour step is outside the sample")

    def record(self):
        return {
            "file": self.filename, "size": len(self.data), "hex": self.data.hex(" "),
            "model": self.model,
        }

    def sections(self):
        rows = [
            "| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |",
            "| ---: | ---: | --- | --- | --- |",
        ]
        for f in self.model["fields"]:
            stop = "" if f["val"].endswith(".") else "."
            rows.append(f"| {f['o']} | {f['n']} | {f['k']} | {f['name']} | "
                        f"[TESTED] {f['val']}{stop} {f['desc']} |")
        tour = [f"{i}. [TESTED] {step['say']}"
                for i, step in enumerate(self.model["tour"], 1)]
        return {"structure": rows, "tour": tour}

    def finish(self, script_file):
        self.check()
        finish_document(script_file, self.sections(), {"samples": [{"id": "sample", **self.record()}]})


def finish_samples(script_file, samples):
    sections = {}
    records = []
    for key, sample in samples:
        sample.check()
        sections.update({f"{key} {name}": lines for name, lines in sample.sections().items()})
        records.append({"id": key, **sample.record()})
    finish_document(script_file, sections, {"samples": records})


def finish_document(script_file, sections, output):
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-doc", action="store_true", help="Update the generated table and tour")
    args = parser.parse_args()
    script = Path(script_file)
    doc = script.with_name(script.name.removesuffix("-check.py") + ".md")
    old = doc.read_text(encoding="utf-8")
    updated = old
    for section, lines in sections.items():
        start = f"<!-- BEGIN GENERATED {section} -->"
        stop = f"<!-- END GENERATED {section} -->"
        updated, count = re.subn(re.escape(start) + r".*?" + re.escape(stop),
                                 lambda _: "\n".join([start, *lines, stop]), updated, flags=re.S)
        require(count == 1, f"Expected one generated {section} in {doc.name}")
    if args.write_doc:
        doc.write_text(updated, encoding="utf-8")
    else:
        require(old == updated, f"{doc.name} table or tour differs from the model")
    print(json.dumps(output, indent=2, ensure_ascii=False))


def outside(argv, data):
    if shutil.which(argv[0]) is None:
        print(f"SKIP {argv[0]}: command not installed", file=sys.stderr)
        return None
    return subprocess.run(argv, input=bytes(data), stdout=subprocess.PIPE,
                          check=True, timeout=20).stdout


def library(name):
    path = ctypes.util.find_library(name)
    if path is None:
        print(f"SKIP lib{name}: library not installed", file=sys.stderr)
        return None
    try:
        return ctypes.CDLL(path)
    except OSError as error:
        print(f"SKIP lib{name}: {error}", file=sys.stderr)
        return None


def bind(lib, name, result, *arguments):
    function = getattr(lib, name)
    function.restype = result
    function.argtypes = arguments
    return function


def read_archive(data, fmt, filename, payload):
    """Check one file with the native libarchive CAB or CPIO reader."""
    lib = library("archive")
    if lib is None:
        return
    ptr, integer, size = ctypes.c_void_p, ctypes.c_int, ctypes.c_size_t
    reader = bind(lib, "archive_read_new", ptr)()
    require(reader, "libarchive could not allocate a reader")
    try:
        support = bind(lib, f"archive_read_support_format_{fmt}", integer, ptr)
        require(support(reader) == 0, f"libarchive could not enable {fmt}")
        raw = bytes(data)
        open_memory = bind(lib, "archive_read_open_memory", integer, ptr, ctypes.c_char_p, size)
        require(open_memory(reader, raw, len(raw)) == 0, f"libarchive could not open {fmt}")
        header = bind(lib, "archive_read_next_header", integer, ptr, ctypes.POINTER(ptr))
        entry = ptr()
        require(header(reader, ctypes.byref(entry)) == 0, "libarchive could not read the entry")
        name = bind(lib, "archive_entry_pathname", ctypes.c_char_p, ptr)
        require(name(entry) == filename, "libarchive found a different file name")
        output = ctypes.create_string_buffer(len(payload) + 1)
        read = bind(lib, "archive_read_data", ctypes.c_ssize_t, ptr, ptr, size)
        require(read(reader, output, len(output)) == len(payload), "libarchive read a different size")
        require(output.raw[:len(payload)] == payload, "libarchive read different file data")
        require(header(reader, ctypes.byref(entry)) == 1, "libarchive expected another entry")
    finally:
        bind(lib, "archive_read_free", integer, ptr)(reader)
    print(f"PASS libarchive ({fmt})", file=sys.stderr)
