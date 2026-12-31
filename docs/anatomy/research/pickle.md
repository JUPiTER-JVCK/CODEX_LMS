# Python Pickle

**Summary.** [SOURCE 1] Python’s `pickle` format encodes an object graph as a bytecode stream for a small stack-based virtual machine. **Never load an untrusted pickle: unpickling can execute arbitrary code.**

**Extension and MIME type.** `.pkl` or `.pickle`, commonly `application/octet-stream` (Python-specific).

**Specification.** [SOURCE 1] Python 3.12 `pickle` module documentation.

**Posters.** [TESTED] none.

## Structure

[TESTED] The 31-byte protocol 4 sample encodes `{"a": 1, "b": "hi"}`. It is inspected **statically with `pickletools.genops()` only** and is **never loaded** (`pickle.load` / `pickle.loads` are never called).

Run `python3 docs/anatomy/research/pickle-check.py` to emit and check this specimen.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 2 | sig | PROTO 4 | [TESTED] Protocol version 4. 0x80 introduces the protocol version byte (4). |
| 2 | 9 | len | FRAME 20 | [TESTED] 20-byte frame. 0x95 plus 8-byte little-endian frame length covering bytes 11–30. |
| 11 | 1 | hdr | EMPTY_DICT | [TESTED] 0x7D ({}). Pushes a new empty dict onto the stack. |
| 12 | 1 | hdr | MEMOIZE | [TESTED] 0x94. Stores the top-of-stack object (the dict) in memo slot 0. |
| 13 | 1 | hdr | MARK | [TESTED] 0x28. Pushes a mark object onto the stack. |
| 14 | 3 | str | SHORT_BINUNICODE a | [TESTED] 'a'. 1-byte length (1) followed by UTF-8 key 'a'. |
| 17 | 1 | hdr | MEMOIZE | [TESTED] 0x94. Stores key 'a' in memo slot 1. |
| 18 | 2 | dat | BININT1 1 | [TESTED] 1. 0x4B followed by unsigned 1-byte integer 1. |
| 20 | 3 | str | SHORT_BINUNICODE b | [TESTED] 'b'. 1-byte length (1) followed by UTF-8 key 'b'. |
| 23 | 1 | hdr | MEMOIZE | [TESTED] 0x94. Stores key 'b' in memo slot 2. |
| 24 | 4 | str | SHORT_BINUNICODE hi | [TESTED] 'hi'. 1-byte length (2) followed by UTF-8 value 'hi'. |
| 28 | 1 | hdr | MEMOIZE | [TESTED] 0x94. Stores value 'hi' in memo slot 3. |
| 29 | 1 | hdr | SETITEMS | [TESTED] 0x75. Pops key/value pairs back to MARK and assigns them into the dict. |
| 30 | 1 | hdr | STOP | [TESTED] 0x2E ('.'). Terminates the pickle VM and returns the top of stack. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] PROTO 4 selects protocol version 4, and FRAME declares 20 buffered bytes ahead.
2. [TESTED] A pickle is a stack program: it creates an empty dict, pushes MARK, keys and values, then runs SETITEMS.
3. [TESTED] STOP (0x2E) ends the stream. Inspect pickles statically with pickletools; never load untrusted ones.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 1] Loading a pickle runs arbitrary Python callables referenced by opcodes such as `GLOBAL`, `STACK_GLOBAL` and `REDUCE`. Read it, do not run it or load it.
- [SOURCE 1] Pickle is Python-specific; other languages cannot reliably reconstruct arbitrary Python objects.
- [TESTED] This sample uses only safe data-construction opcodes (`EMPTY_DICT`, `MARK`, `SHORT_BINUNICODE`, `BININT1`, `SETITEMS`, `MEMOIZE`, `STOP`).

## Questions and answers

**Why is loading a pickle dangerous?** [SOURCE 1] A pickle is a stack program. Opcodes can import modules and call functions during unpickling, so loading an untrusted file can execute arbitrary code.

**How should you inspect an unknown pickle?** [SOURCE 1] Use `pickletools.dis()` or `pickletools.genops()` to disassemble the opcodes without executing anything.

**What does `PROTO 4` do?** [SOURCE 1] Bytes `80 04` declare protocol version 4 (introduced in Python 3.4), enabling framing (`FRAME`) and `MEMOIZE`.

**What is the `FRAME` opcode for?** [SOURCE 1] It declares the byte length of the following buffered chunk (8-byte little-endian) so readers can read ahead efficiently.

**What does `SETITEMS` do?** [SOURCE 1] It pops alternating key-value pairs back to the nearest `MARK` and inserts them into the dictionary below the mark.

**Does Pickle include a checksum?** [SOURCE 1] No. Neither integrity nor authenticity is built into the stream.

## Web references

- [SOURCE 1] [Python 3.12 `pickle` documentation](https://docs.python.org/3.12/library/pickle.html)
