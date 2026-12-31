# CPython bytecode cache

**Summary.** [SOURCE 1] A PYC stores a header used for bytecode versioning and cache invalidation, followed by a marshalled code object. [SOURCE 2] The code object format depends on the Python version.

**Extension and MIME type.** [SOURCE 4] `.pyc`, commonly `application/x-python-bytecode`.

**Specification.** [SOURCE 1] PEP 552 for the header. [SOURCE 2] CPython 3.12 marshal documentation for the object stream. [SOURCE 5] The implementation defines the exact magic and marshal type and flag bits. [SOURCE 3] CPython 3.12 disassembly documentation for the instruction names.

**Posters.** [TESTED] `pyc`.

## Structure

[TESTED] This 109-byte fixture was generated with CPython 3.12.14 from the five bytes `pass` followed by LF. The module has no work to perform. CPython's importlib and marshal read the code object, and dis verified its two instructions without executing it.

[TESTED] This fixture is for inspection. Please read it, do not run it.

Run `python3.12 docs/anatomy/research/pyc-check.py` to generate and check this sample.

<!-- BEGIN GENERATED structure -->
| Offset (decimal) | Size (bytes) | Kind | Name | Meaning |
| ---: | ---: | --- | --- | --- |
| 0 | 4 | sig | CPython magic | [TESTED] CB 0D 0D 0A. Identifies this CPython 3.12 bytecode format. |
| 4 | 4 | hdr | Invalidation flags | [TESTED] 0x00000003. Selects a checked source hash. |
| 8 | 8 | chk | Source hash | [TESTED] bb0d2e7e002c99fc. CPython hash of the five source bytes, including LF. |
| 16 | 1 | dat | Marshal type | [TESTED] Code object. The low seven bits hold type code c. The high bit is a reference flag. |
| 17 | 92 | dat | Code object body | [TESTED] 92 bytes. Version-specific object fields and nested values stay together. |
<!-- END GENERATED structure -->

## Reading tour

<!-- BEGIN GENERATED tour -->
1. [TESTED] Check the magic, invalidation flags and hash of the source.
2. [TESTED] Read the code object using CPython 3.12. Disassemble it without evaluating it.
<!-- END GENERATED tour -->

## Limits

- [SOURCE 2] A marshal version does not guarantee that code objects are interchangeable across Python releases. This fixture requires CPython 3.12 with the stated magic number.
- [SOURCE 1] This header's hash checks the source used to make the cache. It does not authenticate the marshalled payload.
- [TESTED] The map leaves the nested marshal values together after the object type byte.

## Questions and answers

**What does the magic identify?** [SOURCE 1] The PYC and bytecode format version. [TESTED] The bytes in this sample are `CB 0D 0D 0A`.

**Why is the flags word 3?** [SOURCE 1] Bit zero chooses a hash header. Bit one asks Python to check the hash against the source before using the cache.

**What is the timestamp alternative?** [SOURCE 1] With flags zero, the next two four-byte words hold the source timestamp and source file size.

**Where does the code start?** [TESTED] The marshalled code object starts at byte 16. The first byte is its type code plus a reference flag.

**What instructions are present?** [TESTED] CPython 3.12 disassembles the code as `RESUME 0` and `RETURN_CONST None`.

**How was the sample inspected safely?** [TESTED] The checker used importlib to obtain the code object, checked it with marshal and dis, and did not execute it.

## Web references

- [SOURCE 1] [PEP 552, Deterministic pycs](https://peps.python.org/pep-0552/)
- [SOURCE 2] [Python 3.12 marshal documentation](https://docs.python.org/3.12/library/marshal.html)
- [SOURCE 3] [Python 3.12 dis documentation](https://docs.python.org/3.12/library/dis.html)
- [SOURCE 4] [Apache Tika media type definitions](https://raw.githubusercontent.com/apache/tika/main/tika-core/src/main/resources/org/apache/tika/mime/tika-mimetypes.xml)
- [SOURCE 5] [CPython 3.12 bytecode header implementation](https://raw.githubusercontent.com/python/cpython/3.12/Lib/importlib/_bootstrap_external.py) and [marshal type codes and reference flag](https://raw.githubusercontent.com/python/cpython/3.12/Python/marshal.c)
