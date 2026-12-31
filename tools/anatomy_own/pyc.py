#!/usr/bin/env python3
"""Generate packages/anatomy/own/pyc.json."""

from own_sheet import write_sheet

if __name__ == "__main__":
    write_sheet(
        "pyc",
        name="PYC",
        category="executables",
        exts=["pyc"],
        mime="application/x-python-bytecode",
        summary=(
            "A CPython bytecode cache (PYC) stores a header for bytecode versioning and cache "
            "invalidation, followed by a marshalled code object."
        ),
        sample_note=(
            "A 109-byte CPython 3.12 bytecode cache made for this book from `pass` and LF. "
            "Read it, do not run it. Opening a `.pyc` file of your own shows its raw bytes; this "
            "sheet has no built-in parser for other PYC files."
        ),
        sample_label="CPython 3.12 no-op module (109 bytes)",
        spec_intro=[
            "Specification: PEP 552 for the header, plus the CPython 3.12 `marshal` and `dis` documentation and implementation files for the magic number, type codes and reference flag. This sample is for inspection: read it, do not run it.",
        ],
        spec_mapped=[
            "16-byte header: CPython 3.12 magic (`CB 0D 0D 0A`), invalidation flags (`3`, checked hash-based) and 8-byte SipHash source digest.",
            "Marshal type byte (`0xE3`: code object `c` with the reference flag set) and the remaining marshalled code object body.",
        ],
        spec_limits=[
            "Marshal format versions do not guarantee interchangeability across Python releases; this sample requires CPython 3.12 with matching magic bytes.",
            "The header hash checks the source file used to build the cache. It does not authenticate the marshalled payload.",
            "The map leaves nested marshal values together after the opening type byte.",
            "This sheet maps its built-in generated sample only. Opening another PYC file shows raw bytes.",
        ],
        spec_links=[
            ("PEP 552, Deterministic pycs", "https://peps.python.org/pep-0552/"),
            ("Python 3.12 marshal documentation", "https://docs.python.org/3.12/library/marshal.html"),
            ("Python 3.12 dis documentation", "https://docs.python.org/3.12/library/dis.html"),
        ],
        faq=[
            ("What does the magic identify?",
             "The PYC and bytecode format version. In this sample the bytes are `CB 0D 0D 0A` (CPython 3.12)."),
            ("Why is the flags word 3?",
             "Bit 0 selects a hash-based header. Bit 1 asks Python to verify the hash against the source file before using the cache."),
            ("What is the timestamp alternative?",
             "When flags is zero, bytes 8 to 15 hold the source timestamp and source file size instead of a hash."),
            ("Where does the code object start?",
             "At byte 16. Its first byte holds the marshal type code (`c` for code object) in the low seven bits and a reference flag in bit 7."),
            ("What instructions are inside this sample?",
             "CPython 3.12 disassembles the body as `RESUME 0` and `RETURN_CONST None`, with no external names."),
            ("How should I inspect this sample safely?",
             "Read it, do not run it. Use static inspection tools such as `marshal` and `dis` on trusted bytes instead of executing untrusted bytecode."),
        ],
        links=[
            ("PEP 552, Deterministic pycs", "https://peps.python.org/pep-0552/"),
            ("Python 3.12 marshal documentation", "https://docs.python.org/3.12/library/marshal.html"),
            ("Python 3.12 dis documentation", "https://docs.python.org/3.12/library/dis.html"),
            ("CPython 3.12 bytecode header implementation", "https://raw.githubusercontent.com/python/cpython/3.12/Lib/importlib/_bootstrap_external.py"),
            ("CPython 3.12 marshal implementation", "https://raw.githubusercontent.com/python/cpython/3.12/Python/marshal.c"),
        ],
        imhex_topic="Bytecode and runtimes/PYC",
        posters=["pyc"],
        home=[],
    )
