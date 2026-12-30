"""Map a small RTF document with a local bold group."""

import json
import os
import re
import sys

from research_model import Sample, outside, require


def make_sample():
    s = Sample("sample.rtf", "rtf")
    s.group("Document header")
    s.add("sig", "Opening brace", "{", "Opens the outer document group.", b"{")
    s.add("hdr", "RTF version", "1", "The control word is rtf with parameter 1.", rb"\rtf1")
    s.add("hdr", "Character set", "ANSI", "Declares the document character set.", rb"\ansi")
    s.add("hdr", "Default font", "Font 0", "Selects the default font table entry.", rb"\deff0")
    s.group("Font table")
    s.add("hdr", "Font table group", "fonttbl", "Starts the font-table destination.", rb"{\fonttbl")
    s.add("hdr", "Font entry", "Font 0, unknown family", "Opens an entry and declares fnil.", rb"{\f0\fnil ")
    s.add("str", "Font name", "Wave", "A semicolon terminates the name.", b"Wave;")
    s.add("hdr", "Font table closing braces", "Two braces", "Close the font entry and then the font table.", b"}}")
    s.group("Paragraph text")
    s.add("hdr", "Select font", "Font 0", "The space terminates the control word.", rb"\f0 ")
    s.add("str", "Ordinary text", "Normal", "The trailing space belongs to the paragraph.", b"Normal ")
    s.add("hdr", "Bold group start", "Bold on", "Opens a local group and enables bold.", rb"{\b ")
    s.add("str", "Bold text", "Bold", "Inherits bold from the group.", b"Bold")
    s.add("hdr", "Bold group end", "One closing brace", "Returns to the surrounding formatting.", b"}")
    s.add("str", "Full stop", "Full stop", "Ordinary punctuation after the bold group.", b".")
    s.add("hdr", "Paragraph end", "par", "Ends the paragraph.", rb"\par")
    s.group("Document end")
    s.add("hdr", "Final brace", "One closing brace", "Closes the outer document group.", b"}")
    s.add("gap", "Line ending", "LF", "Ends the source line.", b"\n")
    s.step("Document header", "Read the root group, RTF version and default font.")
    s.step("Font table", "Find the Wave font name in entry zero.")
    s.step("Paragraph text", "Follow the plain text into the local bold group. The full stop follows the closing brace.")
    s.step("Document end", "Close the outer group.")
    return s


def verify(s):
    depth = 0
    for token in re.findall(rb"\\[a-z]+-?\d* ?|[{}]|[^\\{}]+", s.data):
        if token == b"{":
            depth += 1
        elif token == b"}":
            depth -= 1
        require(depth >= 0, "Closing brace before its group")
    require(depth == 0 and s.data.startswith(rb"{\rtf1"), "Bad RTF envelope")
    result = outside(["pandoc", "-f", "rtf", "-t", "json"], s.data)
    if result is not None:
        [paragraph] = json.loads(result)["blocks"]
        require(paragraph["t"] == "Para" and paragraph["c"] == [
            {"t": "Str", "c": "Normal"}, {"t": "Space"},
            {"t": "Strong", "c": [{"t": "Str", "c": "Bold"}]}, {"t": "Str", "c": "."},
        ], "Pandoc found different text or formatting")
        print("PASS Pandoc RTF parser", file=sys.stderr)
    command = ["unrtf"]
    config = os.environ.get("UNRTF_CONFIG")
    if config:
        command.extend(["-P", config])
    result = outside(command + ["--text", "--nopict"], s.data)
    if result is not None:
        require(result.rstrip().endswith(b"Normal Bold."), "UnRTF extracted different text")
        print("PASS UnRTF text extraction", file=sys.stderr)


if __name__ == "__main__":
    sample = make_sample()
    verify(sample)
    sample.finish(__file__)
