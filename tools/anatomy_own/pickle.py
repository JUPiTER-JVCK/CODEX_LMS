#!/usr/bin/env python3
"""Generate packages/anatomy/own/pickle.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "pickle",
        name="Pickle",
        category="data",
        exts=["pkl", "pickle"],
        mime="application/octet-stream",
        summary=(
            "Python’s `pickle` format encodes an object graph as a bytecode stream for a small "
            "stack-based virtual machine. Never load an untrusted pickle: unpickling can execute "
            "arbitrary code."
        ),
        sample_note=(
            "A 31-byte protocol 4 pickle stream made for this book encoding "
            "`{\"a\": 1, \"b\": \"hi\"}`. Read it, do not run it or load it: loading a pickle can "
            "execute code. Opening a `.pkl` file of your own shows its raw bytes; this sheet has "
            "no built-in parser for other Pickle files."
        ),
        sample_label="Protocol 4 dict stream (31 bytes, static only)",
        spec_intro=[
            "Specification: Python 3.12 `pickle` module documentation. This sample is inspected statically with `pickletools` only and is never loaded.",
        ],
        spec_mapped=[
            "`PROTO 4` header (`0x80` + `4`) and `FRAME` (`0x95`) declaring 20 buffered bytes.",
            "Stack opcodes `EMPTY_DICT` (`0x7D`), `MEMOIZE` (`0x94`), `MARK` (`0x28`), `SHORT_BINUNICODE` (`a`, `b`, `hi`), `BININT1` (`1`) and `SETITEMS` (`0x75`).",
            "Terminating `STOP` opcode (`0x2E`).",
        ],
        spec_limits=[
            "Loading a pickle runs arbitrary Python callables referenced by opcodes such as `GLOBAL`, `STACK_GLOBAL` and `REDUCE`. Read it, do not run it or load it.",
            "Pickle is Python-specific; other languages cannot reliably reconstruct arbitrary Python objects.",
            "This sample uses only safe data-construction opcodes with no imports or callable invocations.",
            "This sheet maps its built-in generated sample only. Opening another Pickle file shows raw bytes.",
        ],
        spec_links=[
            ("Python 3.12 pickle documentation", "https://docs.python.org/3.12/library/pickle.html"),
        ],
        faq=[
            ("Why is loading a pickle dangerous?",
             "A pickle is a stack program. Opcodes can import modules and call functions during unpickling, so loading an untrusted file can execute arbitrary code."),
            ("How should you inspect an unknown pickle?",
             "Use `pickletools.dis()` or `pickletools.genops()` to disassemble the opcodes without executing anything."),
            ("What does `PROTO 4` do?",
             "Bytes `80 04` declare protocol version 4 (introduced in Python 3.4), enabling framing (`FRAME`) and `MEMOIZE`."),
            ("What is the `FRAME` opcode for?",
             "It declares the byte length of the following buffered chunk (8-byte little-endian) so readers can read ahead efficiently."),
            ("What does `SETITEMS` do?",
             "It pops alternating key-value pairs back to the nearest `MARK` and inserts them into the dictionary below the mark."),
            ("Does Pickle include a checksum?",
             "No. Neither integrity nor authenticity is built into the stream."),
        ],
        links=[
            ("Python 3.12 pickle documentation", "https://docs.python.org/3.12/library/pickle.html"),
        ],
        imhex_topic="Data and serialization/PICKLE",
        posters=[],
        home=[],
    )
